"""eng_calc: operations added to the drawers of fluids, thermodynamics, heat, dynamics, vehicles and installations
(D165).

Air consumption of pneumatic cylinders; valves with K_v (IEC 60534, water and gas); water hammer of Joukowsky and
Michaud; networks of pipes by the nodal method on Darcy's law; gas-charged accumulators; refrigeration cycle from the
enthalpies; one-dimensional heat conduction in a slab with implicit steps; Kepler's equation; drive cycles, braking
and load transfer; constants of a brushless motor; strings of photovoltaic modules; starting of motors; risk of
lightning, first step of IEC 62305-2.
"""

from __future__ import annotations

import itertools
import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import celsius, choice, fmt_sig, integer, need, qty
from .eng_design import number, op, sentence, share
from .eng_llm import _bad, _opt
from .eng_services import _colebrook

_G = 9.80665


@op(
    "pneumatic_cylinder",
    (
        "D",
        "d",
        "stroke",
        "p",
        "cycles_per_minute",
        "double_acting",
        "F",
        "load_ratio",
        "tube_diameter",
        "tube_length",
        "air_price",
        "valve_flow",
    ),
)
def _pneumatic(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    ps, ratio = need(p, "p", "pressure"), share(p, "load_ratio", 0.7)
    out: dict[str, Any] = {}
    if p.get("D") is None:
        bore = math.sqrt(4 * need(p, "F", "force") / (math.pi * ps * ratio))
        out["bore_needed"] = bore
        parts = [f"bore of at least {fmt_sig(bore * 1e3)} mm"]
    else:
        bore = need(p, "D", "length")
        parts = []
    rod = _opt(p, "d", "length", 0.0)
    if rod >= bore:
        raise _bad("params.d, the rod, must be smaller than the bore.")
    a1, a2 = math.pi / 4 * bore**2, math.pi / 4 * (bore**2 - rod**2)
    out |= {"push": a1 * ps, "pull": a2 * ps, "usable_push": a1 * ps * ratio}
    parts.append(
        f"push {fmt_sig(a1 * ps)} N, pull {fmt_sig(a2 * ps)} N (usable {fmt_sig(100 * ratio, 3)} %)"
    )
    if p.get("stroke") is not None:
        s = need(p, "stroke", "length")
        both = choice(p, "double_acting", ("yes", "no"), "yes") == "yes"
        tube = (
            math.pi
            / 4
            * _opt(p, "tube_diameter", "length", 0.0) ** 2
            * _opt(p, "tube_length", "length", 0.0)
            * (2 if both else 1)
        )
        air = ((a1 + (a2 if both else 0.0)) * s + tube) * (ps + 101325) / 101325
        out["free_air_per_cycle"] = air
        parts.append(f"{fmt_sig(air * 1e3)} L of free air a cycle")
        if p.get("cycles_per_minute") is not None:
            flow = air * need(p, "cycles_per_minute", None) / 60
            out["free_air_flow"] = flow
            parts.append(f"{fmt_sig(flow * 6e4)} L/min")
            if p.get("air_price") is not None:
                out["cost_per_hour"] = flow * 3600 * need(p, "air_price", None)
        if p.get("valve_flow") is not None:  # free air through the valve
            out["stroke_time"] = (
                (a1 * s) * (ps + 101325) / 101325 / need(p, "valve_flow", "flow_rate")
            )
            parts.append(f"stroke in about {fmt_sig(out['stroke_time'], 3)} s")
    ctx.units = {
        "bore_needed": "m",
        "push": "N",
        "pull": "N",
        "usable_push": "N",
        "free_air_per_cycle": "m3",
        "free_air_flow": "m3/s",
        "stroke_time": "s",
    }
    ctx.formula = (
        "F = p A; free air = volume swept (and tubes) x (p + 1 atm) / 1 atm; p is a gauge pressure"
    )
    ctx.formatted = sentence(parts)
    return out


@op(
    "valve_flow",
    (
        "fluid",
        "Kv",
        "Cv",
        "Q",
        "dp",
        "p1",
        "p2",
        "density",
        "gas_density",
        "temperature",
        "vapour_pressure",
        "F_L",
    ),
)
def _valve(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kv = (
        need(p, "Kv", None)
        if p.get("Kv") is not None
        else need(p, "Cv", None) * 0.865
        if p.get("Cv") is not None
        else None
    )
    q = qty(p, "Q", "flow_rate", need=False)
    if choice(p, "fluid", ("liquid", "gas"), "liquid") == "liquid":
        g = number(p, "density", "density", 1000.0) / 1000
        dp = (
            need(p, "dp", "pressure")
            if p.get("dp") is not None
            else need(p, "p1", "pressure") - need(p, "p2", "pressure")
            if p.get("p2") is not None
            else None
        )
        if (kv is None) + (q is None) + (dp is None) != 1:
            raise _bad("For a liquid give two of Kv (or Cv), Q and dp.")
        if p.get("vapour_pressure") is not None and dp is not None:
            top = share(p, "F_L", 0.9) ** 2 * (
                need(p, "p1", "pressure") - 0.96 * need(p, "vapour_pressure", "pressure")
            )
            if dp > top:
                ctx.warn(
                    "The liquid boils in the valve (cavitation): the flow stops growing above dp = "
                    f"{fmt_sig(top / 1e5)} bar."
                )
        if kv is None:
            assert q is not None and dp is not None
            kv = q * 3600 * math.sqrt(g / (dp / 1e5))
        elif q is None:
            assert dp is not None
            q = kv * math.sqrt(dp / 1e5 / g) / 3600
        else:
            dp = (q * 3600 / kv) ** 2 * g * 1e5
        assert dp is not None
        out: dict[str, Any] = {"Kv": kv, "Cv": kv / 0.865, "flow": q, "pressure_drop": dp}
        ctx.formatted = f"Kv {fmt_sig(kv)}: {fmt_sig(q * 3600)} m3/h with {fmt_sig(dp / 1e5)} bar."
        ctx.formula = "Q = Kv sqrt(dp / (rho/1000)), Q in m3/h and dp in bar; Cv = 1.156 Kv"
    else:  # absolute pressures, normal cubic metres
        p1, p2 = need(p, "p1", "pressure") / 1e5, need(p, "p2", "pressure") / 1e5
        if p2 >= p1:
            raise _bad("params.p1 and p2 are absolute pressures, p1 above p2.")
        rn, t = number(p, "gas_density", "density", 1.293), celsius(p, "temperature", 20.0) + 273.15
        choked = p2 < p1 / 2
        unit = (
            257 * p1 / math.sqrt(rn * t) if choked else 514 * math.sqrt((p1 - p2) * p2 / (rn * t))
        )
        if kv is None:
            if q is None:
                raise _bad("Give Kv, or Q in normal m3.")
            kv = q * 3600 / unit
        q = kv * unit / 3600
        out = {"Kv": kv, "Cv": kv / 0.865, "normal_flow": q, "choked": choked}
        ctx.formatted = f"Kv {fmt_sig(kv)}: {fmt_sig(q * 3600)} normal m3/h, {'choked' if choked else 'not choked'}."
        ctx.formula = (
            "Q_N = 514 Kv sqrt(dp p2 / (rho_N T)); choked (p2 < p1/2) Q_N = 257 Kv p1 / sqrt(rho_N T); bar "
            "absolute, K"
        )
    ctx.units = {"flow": "m3/s", "normal_flow": "m3/s", "pressure_drop": "Pa"}
    return out


@op(
    "water_hammer",
    (
        "v",
        "L",
        "D",
        "t_wall",
        "E",
        "bulk_modulus",
        "density",
        "closing_time",
        "static_pressure",
        "pipe_limit",
    ),
)
def _hammer(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    v, length, rho, k = (
        need(p, "v", "velocity"),
        need(p, "L", "length"),
        number(p, "density", "density", 1000.0),
        number(p, "bulk_modulus", "pressure", 2.19e9),
    )
    a = math.sqrt(
        k
        / rho
        / (
            1
            + k * need(p, "D", "length") / (need(p, "E", "pressure") * need(p, "t_wall", "length"))
        )
    )
    tc = 2 * length / a
    t = _opt(p, "closing_time", "time", 0.0)
    fast = t <= tc
    dp = rho * a * v if fast else 2 * rho * length * v / t
    out: dict[str, Any] = {
        "wave_speed": a,
        "critical_time": tc,
        "overpressure": dp,
        "fast_closing": fast,
        "largest_overpressure": rho * a * v,
    }
    text = (
        f"Overpressure {fmt_sig(dp / 1e5)} bar ({'fast' if fast else 'slow'} closing: the wave comes "
        f"back in {fmt_sig(tc)} s at {fmt_sig(a)} m/s)"
    )
    if p.get("static_pressure") is not None:
        top = dp + need(p, "static_pressure", "pressure")
        out["peak_pressure"] = top
        text += f"; peak {fmt_sig(top / 1e5)} bar"
        if p.get("pipe_limit") is not None and top > need(p, "pipe_limit", "pressure"):
            ctx.warn(
                "Peak above the limit of the pipe: slower closing, an air vessel or a relief valve."
            )
    ctx.units = {
        "wave_speed": "m/s",
        "critical_time": "s",
        "overpressure": "Pa",
        "largest_overpressure": "Pa",
        "peak_pressure": "Pa",
    }
    ctx.formula = (
        "a = sqrt((K/rho) / (1 + K D / (E t))); closing within 2 L / a: dp = rho a v (Joukowsky); "
        "slower: dp = 2 rho L v / t (Michaud)"
    )
    ctx.formatted = text + "."
    return out


@op("pipe_network", ("pipes", "nodes", "sources", "viscosity", "roughness"))
def _network(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = (
        '{"sources": {"tank": 30}, "nodes": {"A": 0.002, "B": 0.003}, "pipes": [["tank", "A", 100, '
        '0.08], ["A", "B", 80, 0.06], ["tank", "B", 120, 0.06]]}'
    )
    src, dem, raw = p.get("sources"), p.get("nodes"), p.get("pipes")
    if (
        not isinstance(src, dict)
        or not src
        or not isinstance(dem, dict)
        or not dem
        or not isinstance(raw, list)
        or not all(isinstance(r, list) and len(r) == 4 for r in raw)
        or len(raw) > 500
    ):
        raise _bad(
            (
                "params.sources {node: head in m}, nodes {node: demand in m3/s} and pipes [[from, to, length, "
                "diameter], ...]."
            ),
            example,
        )
    heads = {str(k): need({"h": v}, "h", "length", positive=False) for k, v in src.items()}
    want = {str(k): qty({"q": v}, "q", "flow_rate", positive=False) or 0.0 for k, v in dem.items()}
    if set(heads) & set(want):
        raise _bad("A node is a source or has a demand, not both.", example)
    nu, eps = (
        number(p, "viscosity", "kinematic_viscosity", 1.0e-6),
        number(p, "roughness", "length", 1e-5),
    )
    pipes = []
    for a, b, ln, d in raw:
        a, b = str(a), str(b)
        for x in (a, b):
            if x not in heads and x not in want:
                raise _bad(f"Node '{x}' is in neither sources nor nodes.", example)
        pipes.append((a, b, need({"L": ln}, "L", "length"), need({"D": d}, "D", "length")))
    names = list(want)
    at = {x: i for i, x in enumerate(names)}
    q = np.array([0.5 * math.pi / 4 * d * d for *_, d in pipes])
    h = np.zeros(len(names))
    for step in range(500):
        k = []
        for (_, _, ln, d), f in zip(pipes, q, strict=True):
            re = max(4 * abs(f) / (math.pi * d * nu), 1.0)
            r = _colebrook(re, eps / d) * ln / d / (2 * _G * (math.pi / 4 * d * d) ** 2)
            k.append(1 / max(r * abs(f), 1e-9))
        a_, z = np.zeros((len(names),) * 2), np.array([-want[x] for x in names])
        for (a, b, _, _), c in zip(pipes, k, strict=True):
            for x, y in ((a, b), (b, a)):
                if x in at:
                    a_[at[x], at[x]] += c
                    if y in at:
                        a_[at[x], at[y]] -= c
                    else:
                        z[at[x]] += c * heads[y]
        if np.linalg.matrix_rank(a_) < len(names):
            raise ToolError("MATH_ERROR", "A node is not connected to any source.")
        h = np.linalg.solve(a_, z)
        full = heads | {x: float(h[i]) for x, i in at.items()}
        new = np.array([c * (full[a] - full[b]) for (a, b, _, _), c in zip(pipes, k, strict=True)])
        if step and np.max(np.abs(new - q)) < 1e-12 + 1e-10 * np.max(np.abs(new)):
            q = new
            break
        q = new if step == 0 else (q + new) / 2
    else:
        raise ToolError("MATH_ERROR", "The network did not converge.")
    full = heads | {x: float(h[i]) for x, i in at.items()}
    rows = [
        [a, b, float(f), float(f) / (math.pi / 4 * d * d)]
        for (a, b, _, d), f in zip(pipes, q, strict=True)
    ]
    low = min(names, key=lambda x: full[x])
    ctx.units = {}
    ctx.formula = "at every node the flows add up to the demand; in every pipe h = f (L/D) v^2 / (2 g), f of Colebrook"
    ctx.formatted = (
        f"Lowest head at {low}: {fmt_sig(full[low])} m; largest speed "
        f"{fmt_sig(max(abs(r[3]) for r in rows), 4)} m/s."
    )
    ctx.warn(
        "Heads include the height of the node: the pressure is (head - height) x 9.81 kPa. Local losses "
        "are not included."
    )
    return {
        "heads": {x: full[x] for x in names},
        "flows": rows,
        "supply": {
            s: math.fsum(r[2] if r[0] == s else -r[2] if r[1] == s else 0.0 for r in rows)
            for s in heads
        },
    }


@op("gas_accumulator", ("p0", "p1", "p2", "volume_needed", "V0", "process", "n"))
def _accumulator(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    atm = 101325.0
    p1, p2 = need(p, "p1", "pressure") + atm, need(p, "p2", "pressure") + atm
    if p2 <= p1:
        raise _bad("params.p2, the highest pressure, must be above p1.")
    p0 = number(p, "p0", "pressure", 0.9 * (p1 - atm)) + atm
    if p0 > p1:
        raise _bad("The precharge p0 must be below the lowest working pressure p1.")
    n = number(
        p,
        "n",
        None,
        {"isothermal": 1.0, "adiabatic": 1.4}[
            choice(p, "process", ("isothermal", "adiabatic"), "adiabatic")
        ],
    )
    k = (p0 / p1) ** (1 / n) - (p0 / p2) ** (1 / n)
    if p.get("V0") is not None:
        v0 = need(p, "V0", "volume")
        dv = v0 * k
    else:
        dv = need(p, "volume_needed", "volume")
        v0 = dv / k
    ctx.units = {"V0": "m3", "usable_volume": "m3", "precharge": "Pa"}
    ctx.formula = (
        "dV = V0 ((p0/p1)^(1/n) - (p0/p2)^(1/n)) with absolute pressures; n = 1 slow, 1.4 fast"
    )
    ctx.formatted = (
        f"Accumulator of {fmt_sig(v0 * 1e3)} L gives {fmt_sig(dv * 1e3)} L between "
        f"{fmt_sig((p1 - atm) / 1e5)} and {fmt_sig((p2 - atm) / 1e5)} bar (precharge "
        f"{fmt_sig((p0 - atm) / 1e5)} bar)."
    )
    ctx.warn(
        "Gauge pressures as input. A charged accumulator is dangerous also with the pump off: block and "
        "drain valves are mandatory."
    )
    return {"V0": v0, "usable_volume": dv, "precharge": p0 - atm}


def _pick_name(p: dict[str, Any]) -> str:
    from .eng_refrigerant import _pick  # pyright: ignore[reportPrivateUsage]

    return _pick(p).name


@op(
    "refrigeration_cycle",
    (
        "h1",
        "h2",
        "h3",
        "h2s",
        "isentropic_efficiency",
        "cooling_power",
        "heating_power",
        "v1",
        "volumetric_efficiency",
        "fluid",
        "T_evaporation",
        "T_condensation",
        "superheat",
        "subcooling",
        "U_evaporator",
        "U_condenser",
        "dT_evaporator",
        "dT_condenser",
        "n",
    ),
)
def _refrigeration(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    real: dict[str, float] = {}
    if p.get("fluid") is not None:  # D185: enthalpies from the equation of state
        from .eng_refrigerant import cycle

        if any(p.get(k) is not None for k in ("h1", "h2", "h2s", "h3", "v1")):
            raise _bad(
                "Give fluid with T_evaporation and T_condensation, or the enthalpies: not both."
            )
        real = cycle(p, ctx)
        p = {**p, "h1": real["h1"], "h2s": real["h2s"], "h3": real["h3"], "v1": real["v1"]}
    h1, h3 = need(p, "h1", "specific_energy"), need(p, "h3", "specific_energy")
    if p.get("h2") is not None:
        h2 = need(p, "h2", "specific_energy")
    else:
        h2 = h1 + (need(p, "h2s", "specific_energy") - h1) / share(p, "isentropic_efficiency", 0.7)
    if not h3 < h1 < h2:
        raise _bad("Enthalpies in this order: h3 (liquid) < h1 (suction) < h2 (discharge).")
    out: dict[str, Any] = {
        "h2": h2,
        "cooling_effect": h1 - h3,
        "work": h2 - h1,
        "eer": (h1 - h3) / (h2 - h1),
        "cop": (h2 - h3) / (h2 - h1),
    }
    text = f"EER {fmt_sig(out['eer'], 4)}, COP {fmt_sig(out['cop'], 4)}"
    if real:
        from .eng_refrigerant import discharge

        out |= {k: real[k] for k in ("p_evaporation", "p_condensation", "pressure_ratio", "v1")}
        out["T_discharge"] = discharge(str(_pick_name(p)), real["p_condensation"], h2)
        text += (
            f"; {fmt_sig(real['p_evaporation'] / 1e5, 4)} and {fmt_sig(real['p_condensation'] / 1e5, 4)} bar absolute, gas at "
            f"{fmt_sig(out['T_discharge'], 4)} C after the compressor"
        )
        if out["T_discharge"] > 110:
            ctx.warn(
                "Discharge above 110 C: the oil breaks down. Less superheat, a smaller pressure ratio or another fluid."
            )
    m = (
        need(p, "cooling_power", "power") / (h1 - h3)
        if p.get("cooling_power") is not None
        else need(p, "heating_power", "power") / (h2 - h3)
        if p.get("heating_power") is not None
        else None
    )
    if m is not None:
        out |= {
            "mass_flow": m,
            "compressor_power": m * (h2 - h1),
            "evaporator_power": m * (h1 - h3),
            "condenser_power": m * (h2 - h3),
        }
        text += f"; {fmt_sig(m * 3600)} kg/h of refrigerant, compressor {fmt_sig(out['compressor_power'])} W"
        if p.get("v1") is not None:
            out["displacement_flow"] = (
                m * need(p, "v1", "specific_volume") / share(p, "volumetric_efficiency", 0.8)
            )
            text += f", displacement {fmt_sig(out['displacement_flow'] * 3600)} m3/h"
            if p.get("n") is not None:
                out["displacement"] = out["displacement_flow"] / (
                    need(p, "n", "angular_velocity") / (2 * math.pi)
                )
        for side, name in (("evaporator", "evaporator_power"), ("condenser", "condenser_power")):
            if p.get("U_" + side) is not None:
                gap = need(p, "dT_" + side, None)
                out[side + "_area"] = out[name] / (
                    need(p, "U_" + side, "heat_transfer_coefficient") * gap
                )
                text += f", {side} {fmt_sig(out[side + '_area'], 3)} m2"
    ctx.units = {k: "J/kg" for k in ("h2", "cooling_effect", "work")} | {
        "mass_flow": "kg/s",
        "compressor_power": "W",
        "evaporator_power": "W",
        "condenser_power": "W",
        "displacement_flow": "m3/s",
        "displacement": "m3",
        "p_evaporation": "Pa",
        "p_condensation": "Pa",
        "v1": "m3/kg",
        "T_discharge": "C",
        "evaporator_area": "m2",
        "condenser_area": "m2",
    }
    ctx.units = {k: u for k, u in ctx.units.items() if k in out}
    ctx.formula = "h4 = h3 (throttling); EER = (h1 - h3)/(h2 - h1); COP = EER + 1; h2 = h1 + (h2s - h1)/efficiency"
    ctx.formatted = text + "."
    if real:
        ctx.warn(
            "No losses of pressure in pipes and exchangers: a real machine gives 5 to 15 % less."
        )
    else:
        ctx.warn(
            "Enthalpies given by hand must share one reference state; fluid with T_evaporation and "
            "T_condensation computes them."
        )
    return out


@op(
    "transient_slab",
    (
        "thickness",
        "k",
        "rho",
        "cp",
        "T_initial",
        "left_temperature",
        "right_temperature",
        "left_h",
        "right_h",
        "right_insulated",
        "time",
        "nodes",
        "source",
    ),
)
def _slab(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    length, k, rc = (
        need(p, "thickness", "length"),
        need(p, "k", "thermal_conductivity"),
        need(p, "rho", "density") * need(p, "cp", "specific_heat"),
    )
    n = int(number(p, "nodes", None, 100))
    if not 5 <= n <= 1000:
        raise _bad("params.nodes goes from 5 to 1000.")
    t0, tl, end = celsius(p, "T_initial"), celsius(p, "left_temperature"), need(p, "time", "time")
    tr = (
        None
        if choice(p, "right_insulated", ("yes", "no"), "no") == "yes"
        else celsius(p, "right_temperature")
    )
    dx = length / n
    steps = 1000
    dt = end / steps
    hl, hr = (
        qty(p, "left_h", "heat_transfer_coefficient", need=False),
        qty(p, "right_h", "heat_transfer_coefficient", need=False),
    )
    cap = np.full(n + 1, rc * dx)
    cap[[0, -1]] /= 2
    g = k / dx
    a = np.zeros((n + 1, n + 1))
    for i in range(n):
        a[i, i] += g
        a[i + 1, i + 1] += g
        a[i, i + 1] -= g
        a[i + 1, i] -= g
    b = np.full(n + 1, _opt(p, "source", None, 0.0) * dx)
    b[[0, -1]] /= 2
    big = 1e9 * g
    for i, t, h in ((0, tl, hl), (n, tr, hr)):
        if t is not None:
            a[i, i] += h if h is not None else big
            b[i] += (h if h is not None else big) * t
    u = np.full(n + 1, t0)
    c = np.diag(cap)
    # two Backward Euler quarter steps (Rannacher), then Crank-Nicolson: no ringing from the jump at the surface
    first = np.linalg.inv(c / (dt / 4) + a)
    for _ in range(8):
        u = first @ (cap / (dt / 4) * u + b)
    left = np.linalg.inv(c / dt + a / 2)
    half = c / dt - a / 2
    for _ in range(steps - 2):
        u = left @ (half @ u + b)
    x = np.linspace(0, length, n + 1)
    fo = k / rc * end / length**2
    pick = np.linspace(0, n, min(n, 20) + 1).round().astype(int)
    out = {
        "left": float(u[0]),
        "middle": float(np.interp(length / 2, x, u)),
        "right": float(u[-1]),
        "mean": float(np.sum(cap * u) / cap.sum()),
        "fourier": fo,
        "profile": [[float(x[i]), float(u[i])] for i in pick],
    }
    ctx.units = {k2: "C" for k2 in ("left", "middle", "right", "mean")}
    ctx.formula = (
        "rho cp dT/dt = k d2T/dx2 + source; Crank-Nicolson with 1000 steps after a damped start; "
        "surfaces at a fixed temperature, with convection h, or insulated"
    )
    ctx.formatted = (
        f"After {fmt_sig(end)} s: left {fmt_sig(out['left'], 4)}, middle {fmt_sig(out['middle'], 4)}, "
        f"right {fmt_sig(out['right'], 4)} C (Fourier number {fmt_sig(fo, 3)})."
    )
    return out


@op(
    "orbit_position",
    (
        "a",
        "e",
        "mu",
        "time_since_periapsis",
        "mean_anomaly_deg",
        "i_deg",
        "node_deg",
        "periapsis_deg",
    ),
)
def _kepler(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    a, e, mu = (
        need(p, "a", "length"),
        _opt(p, "e", None, 0.0),
        number(p, "mu", None, 3.986004418e14),
    )
    if e >= 1:
        raise _bad("params.e is below 1: closed orbits only.")
    n = math.sqrt(mu / a**3)
    m = (
        n * need(p, "time_since_periapsis", "time", positive=False)
        if p.get("time_since_periapsis") is not None
        else math.radians(qty(p, "mean_anomaly_deg", None, positive=False) or 0.0)
    )
    m = math.remainder(m, 2 * math.pi)
    lo, hi = -math.pi, math.pi
    for _ in range(200):  # E - e sin(E) grows with E: bisection never fails
        ecc = (lo + hi) / 2
        lo, hi = (ecc, hi) if ecc - e * math.sin(ecc) < m else (lo, ecc)
    ecc = (lo + hi) / 2
    nu = 2 * math.atan2(math.sqrt(1 + e) * math.sin(ecc / 2), math.sqrt(1 - e) * math.cos(ecc / 2))
    r = a * (1 - e * math.cos(ecc))
    v = math.sqrt(mu * (2 / r - 1 / a))
    i, om, w = (
        math.radians(qty(p, k, None, positive=False, default=0.0) or 0.0)
        for k in ("i_deg", "node_deg", "periapsis_deg")
    )
    u = w + nu
    pos = [
        r * (math.cos(om) * math.cos(u) - math.sin(om) * math.sin(u) * math.cos(i)),
        r * (math.sin(om) * math.cos(u) + math.cos(om) * math.sin(u) * math.cos(i)),
        r * math.sin(u) * math.sin(i),
    ]
    out = {
        "period": 2 * math.pi / n,
        "eccentric_anomaly_deg": math.degrees(ecc),
        "true_anomaly_deg": math.degrees(nu),
        "distance": r,
        "speed": v,
        "position": pos,
    }
    ctx.units = {"period": "s", "distance": "m", "speed": "m/s"}
    ctx.formula = (
        "M = sqrt(mu/a^3) t, E - e sin(E) = M, tan(nu/2) = sqrt((1+e)/(1-e)) tan(E/2), r = a (1 - e "
        "cos(E)), v^2 = mu (2/r - 1/a)"
    )
    ctx.formatted = (
        f"True anomaly {fmt_sig(math.degrees(nu), 6)} deg, distance {fmt_sig(r / 1e3, 7)} km, speed "
        f"{fmt_sig(v)} m/s; period {fmt_sig(out['period'], 6)} s."
    )
    ctx.warn(
        "Two bodies alone (mu of the Earth when not given): no drag, no flattening, no other planets."
    )
    return out


@op(
    "drive_cycle",
    (
        "speeds",
        "step",
        "mass",
        "cd",
        "frontal_area",
        "crr",
        "grade",
        "air_density",
        "efficiency",
        "regeneration",
        "auxiliary_power",
        "rotational_mass_factor",
        "battery_energy",
        "fuel_lhv",
    ),
)
def _cycle(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("speeds")
    if not isinstance(raw, list) or not 2 <= len(raw) <= 20_000:
        raise _bad(
            "params.speeds: the speed in m/s at every step, as [0, 3, 6, 6, 0]; step in s (1)."
        )
    v = [_opt({"v": x}, "v", "velocity", 0.0) for x in raw]
    dt, m = number(p, "step", "time", 1.0), need(p, "mass", "mass")
    air = (
        0.5
        * number(p, "air_density", "density", 1.2)
        * need(p, "cd", None)
        * need(p, "frontal_area", "area")
    )
    roll = (
        m
        * _G
        * (need(p, "crr", None) + (qty(p, "grade", None, positive=False, default=0.0) or 0.0))
    )
    eta, back, aux, spin = (
        share(p, "efficiency", 0.85),
        _opt(p, "regeneration", None, 0.0),
        _opt(p, "auxiliary_power", "power", 0.0),
        number(p, "rotational_mass_factor", None, 1.05),
    )
    if back > 1:
        raise _bad("params.regeneration is a share, at most 1.")
    used = given = dist = peak = 0.0
    for a, b in itertools.pairwise(v):
        s = (a + b) / 2 * dt
        # exact work of the drag for a speed that changes in a straight line
        w = (
            m * spin * (b * b - a * a) / 2
            + roll * s
            + air * (a**3 + a * a * b + a * b * b + b**3) / 4 * dt
        )
        dist += s
        peak = max(peak, w / dt)
        used += max(w, 0.0)
        given += max(-w, 0.0)
    if dist <= 0:
        raise _bad("The vehicle does not move in this cycle.")
    time = dt * (len(v) - 1)
    energy = used / eta - given * eta * back + aux * time
    out: dict[str, Any] = {
        "distance": dist,
        "time": time,
        "mean_speed": dist / time,
        "wheel_energy": used,
        "braking_energy": given,
        "energy": energy,
        "consumption": energy / dist,
        "kwh_per_100_km": energy / dist / 36,
        "peak_wheel_power": peak,
    }
    text = (
        f"{fmt_sig(dist / 1e3)} km at {fmt_sig(dist / time * 3.6, 4)} km/h on average: "
        f"{fmt_sig(out['kwh_per_100_km'])} kWh/100 km, peak at the wheels {fmt_sig(peak / 1e3)} kW"
    )
    if p.get("battery_energy") is not None:
        out["range"] = need(p, "battery_energy", "energy") / out["consumption"]
        text += f"; range {fmt_sig(out['range'] / 1e3)} km"
    if p.get("fuel_lhv") is not None:
        out["fuel_kg_per_100_km"] = energy / dist * 1e5 / need(p, "fuel_lhv", "specific_energy")
        text += f"; {fmt_sig(out['fuel_kg_per_100_km'])} kg of fuel for 100 km"
    ctx.units = {
        "distance": "m",
        "time": "s",
        "mean_speed": "m/s",
        "wheel_energy": "J",
        "braking_energy": "J",
        "energy": "J",
        "consumption": "J/m",
        "peak_wheel_power": "W",
        "range": "m",
    }
    ctx.formula = (
        "each step: m k dv^2/2 + m g (crr + grade) s + 0.5 rho Cd A v^3 dt; energy = positive / "
        "efficiency - braking x efficiency x regeneration + auxiliaries"
    )
    ctx.formatted = text + "."
    return out


@op(
    "vehicle_braking",
    (
        "speed",
        "mu",
        "wheelbase",
        "cg_height",
        "front_share",
        "mass",
        "deceleration",
        "reaction_time",
        "grade",
        "brake_front_share",
        "disc_mass",
        "discs",
        "cp",
    ),
)
def _braking(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    v, mu, slope = (
        need(p, "speed", "velocity"),
        need(p, "mu", None),
        qty(p, "grade", None, positive=False, default=0.0) or 0.0,
    )
    out: dict[str, Any] = {}
    limit = mu
    if p.get("wheelbase") is not None:
        ratio = need(p, "cg_height", "length") / need(p, "wheelbase", "length")
        ff = share(p, "front_share", 0.5)
        out["front_load_at_limit"] = ff + mu * ratio
        flip = (1 - ff) / ratio
        if flip < mu:
            limit = flip
            ctx.warn("The rear wheels lift before the tyres slide.")
        out["ideal_front_share"] = min(ff + limit * ratio, 1.0)
        if p.get("brake_front_share") is not None:
            b = share(p, "brake_front_share")
            front = mu * ff / (b - mu * ratio) if b > mu * ratio else math.inf
            rear = mu * (1 - ff) / (1 - b + mu * ratio)
            limit = min(front, rear, limit)
            out["locks_first"] = "front" if front <= rear else "rear"
            if front > rear:
                ctx.warn("The rear axle locks first: the vehicle spins.")
    d = (
        (limit + slope) * _G
        if p.get("deceleration") is None
        else need(p, "deceleration", "acceleration")
    )
    if d <= 0:
        raise _bad("On this slope the vehicle does not stop.")
    out |= {
        "deceleration": d,
        "braking_distance": v * v / (2 * d),
        "stopping_distance": v * v / (2 * d) + v * _opt(p, "reaction_time", "time", 1.0),
        "braking_time": v / d,
    }
    text = (
        f"Deceleration {fmt_sig(d, 4)} m/s2: braking {fmt_sig(out['braking_distance'], 4)} m, stop in "
        f"{fmt_sig(out['stopping_distance'], 4)} m with the reaction"
    )
    if p.get("mass") is not None:
        heat = need(p, "mass", "mass") * v * v / 2
        out["energy"] = heat
        text += f"; {fmt_sig(heat / 1e3)} kJ of heat"
        if p.get("disc_mass") is not None:
            out["disc_temperature_rise"] = heat / (
                need(p, "disc_mass", "mass")
                * number(p, "discs", None, 4.0)
                * number(p, "cp", "specific_heat", 460.0)
            )
            text += f", discs {fmt_sig(out['disc_temperature_rise'], 4)} K hotter"
    ctx.units = {
        "deceleration": "m/s2",
        "braking_distance": "m",
        "stopping_distance": "m",
        "braking_time": "s",
        "energy": "J",
        "disc_temperature_rise": "K",
    }
    ctx.formula = (
        "d = v^2 / (2 a), a = (mu + grade) g; load moved to the front mu h / L; the axle with less grip "
        "for its brake locks first"
    )
    ctx.formatted = text + "."
    return out


@op(
    "vehicle_cornering",
    (
        "radius",
        "mu",
        "track",
        "cg_height",
        "wheelbase",
        "speed",
        "bank_deg",
        "mass",
        "front_share",
        "stiffness_front",
        "stiffness_rear",
    ),
)
def _cornering(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    r, mu = need(p, "radius", "length"), need(p, "mu", None)
    tb = math.tan(math.radians(_opt(p, "bank_deg", None, 0.0)))
    if mu * tb >= 1:
        raise _bad("With this bank and grip the vehicle never slides out.")
    out: dict[str, Any] = {"slide_speed": math.sqrt(_G * r * (mu + tb) / (1 - mu * tb))}
    parts = [
        f"it slides at {fmt_sig(out['slide_speed'], 4)} m/s ({fmt_sig(out['slide_speed'] * 3.6, 4)} km/h)"
    ]
    if p.get("track") is not None:
        s = need(p, "track", "length") / (2 * need(p, "cg_height", "length"))
        if s * tb < 1:
            out["rollover_speed"] = math.sqrt(_G * r * (s + tb) / (1 - s * tb))
            parts.append(f"it rolls over at {fmt_sig(out['rollover_speed'], 4)} m/s")
            if s < mu:
                ctx.warn("It rolls over before it slides.")
    v = qty(p, "speed", "velocity", need=False)
    if v is not None:
        out["lateral_acceleration"] = v * v / r
        out["lean_angle_deg"] = math.degrees(math.atan(v * v / (r * _G)))
        parts.append(
            f"at {fmt_sig(v)} m/s: {fmt_sig(v * v / r / _G, 3)} g, a two-wheeler leans "
            f"{fmt_sig(out['lean_angle_deg'], 3)} deg"
        )
        if p.get("mass") is not None and p.get("track") is not None:
            out["lateral_load_transfer"] = (
                need(p, "mass", "mass")
                * v
                * v
                / r
                * need(p, "cg_height", "length")
                / need(p, "track", "length")
            )
    if p.get("wheelbase") is not None:
        ln = need(p, "wheelbase", "length")
        steer = ln / r
        if p.get("stiffness_front") is not None:
            w, ff = need(p, "mass", "mass"), share(p, "front_share", 0.5)
            k = w * ff / need(p, "stiffness_front", None) - w * (1 - ff) / need(
                p, "stiffness_rear", None
            )
            out["understeer_gradient"] = k
            out["behaviour"] = "understeer" if k > 0 else "oversteer" if k < 0 else "neutral"
            steer += k * (v or 0.0) ** 2 / r
            if k < 0:
                out["critical_speed"] = math.sqrt(-ln / k)
            parts.append(str(out["behaviour"]))
        out["steer_angle_deg"] = math.degrees(steer)
        parts.append(f"steering {fmt_sig(out['steer_angle_deg'], 4)} deg")
    ctx.units = {
        "slide_speed": "m/s",
        "rollover_speed": "m/s",
        "lateral_acceleration": "m/s2",
        "lateral_load_transfer": "N",
        "critical_speed": "m/s",
    }
    ctx.formula = (
        "v = sqrt(g r (mu + tan(b)) / (1 - mu tan(b))); rollover with T/(2 h) in place of mu; steering "
        "L/r + K v^2/r, K = m_f/C_f - m_r/C_r (axle cornering stiffness, N/rad)"
    )
    ctx.formatted = sentence(parts)
    return out


@op(
    "motor_constants",
    ("Kv", "Kt", "R", "V", "I0", "I", "I_max", "n", "turns", "new_turns", "new_Kv"),
)
def _brushless(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kt = (
        need(p, "Kt", None) if p.get("Kt") is not None else 60 / (2 * math.pi * need(p, "Kv", None))
    )
    out: dict[str, Any] = {"Kt": kt, "Kv": 60 / (2 * math.pi * kt)}
    text = f"Kt = {fmt_sig(kt)} N m/A, Kv = {fmt_sig(out['Kv'])} rpm/V"
    if p.get("R") is not None and p.get("V") is not None:
        r, v, i0 = (
            need(p, "R", "electrical_resistance"),
            need(p, "V", "voltage"),
            _opt(p, "I0", "current", 0.0),
        )
        best = math.sqrt(i0 * v / r)
        out |= {
            "no_load_rpm": (v - i0 * r) * out["Kv"],
            "stall_current": v / r,
            "stall_torque": kt * (v / r - i0),
            "best_efficiency": (1 - math.sqrt(i0 * r / v)) ** 2,
            "best_current": best,
        }
        text += (
            f"; no load {fmt_sig(out['no_load_rpm'])} rpm, best efficiency "
            f"{fmt_sig(100 * out['best_efficiency'], 4)} % at {fmt_sig(best)} A"
        )
        i = (
            need(p, "I", "current")
            if p.get("I") is not None
            else (v - need(p, "n", "angular_velocity") * kt) / r
            if p.get("n") is not None
            else None
        )
        if i is not None:
            w = (v - i * r) / kt
            out["point"] = {
                "current": i,
                "rpm": w * 30 / math.pi,
                "torque": kt * (i - i0),
                "power": kt * (i - i0) * w,
                "heat": i * i * r + i0 * kt * w,
                "efficiency": kt * (i - i0) * w / (v * i) if i > 0 else 0.0,
            }
            text += (
                f"; at {fmt_sig(i)} A: {fmt_sig(out['point']['rpm'])} rpm, {fmt_sig(out['point']['torque'])} N "
                f"m, {fmt_sig(out['point']['power'])} W"
            )
            if p.get("I_max") is not None and i > need(p, "I_max", "current"):
                ctx.warn("Current above the limit of the motor.")
    if p.get("turns") is not None:
        t = need(p, "turns", None)
        t2 = (
            need(p, "new_turns", None)
            if p.get("new_turns") is not None
            else t * out["Kv"] / need(p, "new_Kv", None)
        )
        k = t2 / t
        out["rewound"] = {
            "turns": t2,
            "Kv": out["Kv"] / k,
            "Kt": kt * k,
            "resistance_factor": k * k,
            "current_factor": 1 / k,
        }
        text += (
            f"; with {fmt_sig(t2, 4)} turns Kv becomes {fmt_sig(out['Kv'] / k)}, the resistance "
            f"{fmt_sig(k * k, 3)} times (same copper)"
        )
    ctx.formula = (
        "Kt = 60 / (2 pi Kv); V = I R + Kt w; torque Kt (I - I0); eta_max = (1 - sqrt(I0 R / V))^2; Kv "
        "~ 1/turns, R ~ turns^2 with the same copper"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Direct-current model of a brushless motor with its controller; R between two phases, I0 taken "
        "as constant. Iron losses grow with speed."
    )
    return out


@op(
    "pv_string",
    (
        "Voc",
        "Vmp",
        "Isc",
        "beta_voc",
        "beta_vmp",
        "alpha_isc",
        "tolerance",
        "T_min",
        "T_max",
        "V_max",
        "V_mppt_min",
        "V_mppt_max",
        "V_start",
        "I_max",
        "mppt_count",
        "mppt_power",
        "strings_per_mppt",
        "pv_power_max",
        "power",
        "module_power",
        "inverter_power",
    ),
)
def _string(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    voc, vmp = need(p, "Voc", "voltage"), need(p, "Vmp", "voltage")
    b1 = qty(p, "beta_voc", None, positive=False, default=-0.0028) or 0.0
    b2 = qty(p, "beta_vmp", None, positive=False, default=-0.0035) or 0.0
    if min(b1, b2) < -0.02 or max(b1, b2) > 0:
        raise _bad("beta_voc and beta_vmp are shares for each kelvin, as -0.0028 (for -0.28 %/K).")
    tol = _opt(p, "tolerance", None, 0.03)
    if tol > 0.1:
        raise _bad("params.tolerance is the share of the data sheet on Voc and Isc: 0.03 for 3 %.")
    cold, hot = celsius(p, "T_min", -10.0), celsius(p, "T_max", 70.0)
    vc = voc * (1 + b1 * (cold - 25))
    vh, vw = vmp * (1 + b2 * (hot - 25)), vmp * (1 + b2 * (cold - 25))
    worst = vc * (1 + tol)
    top = math.floor(need(p, "V_max", "voltage") / worst + 1e-9)
    if p.get("V_mppt_max") is not None:
        top = min(top, math.floor(need(p, "V_mppt_max", "voltage") / vw + 1e-9))
    low = math.ceil(need(p, "V_mppt_min", "voltage") / vh - 1e-9)
    if p.get("V_start") is not None:
        weak = voc * (1 + b1 * (hot - 25)) * (1 - tol)
        low = max(low, math.ceil(need(p, "V_start", "voltage") / weak - 1e-9))
    out: dict[str, Any] = {
        "min_modules": low,
        "max_modules": top,
        "possible": low <= top,
        "Voc_cold": vc,
        "Voc_worst": worst,
        "Vmp_hot": vh,
    }
    ctx.units = {"Voc_cold": "V", "Voc_worst": "V", "Vmp_hot": "V"}
    text = (
        (
            f"From {low} to {top} modules in series (each {fmt_sig(worst)} V open at {cold:g} C with a tolerance of "
            f"{fmt_sig(100 * tol, 3)} %, {fmt_sig(vh)} V working at {hot:g} C)"
        )
        if low <= top
        else "No string fits this inverter"
    )
    strings = 1
    if p.get("I_max") is not None and p.get("Isc") is not None:
        isc, limit = need(p, "Isc", "current"), need(p, "I_max", "current")
        warm = isc * (1 + _opt(p, "alpha_isc", None, 0.0005) * (hot - 25)) * (1 + tol)
        strings = math.floor(limit / warm + 1e-9)
        if p.get("strings_per_mppt") is not None:
            strings = min(strings, integer(p, "strings_per_mppt"))
        out |= {"Isc_worst": warm, "parallel_strings": strings, "cable_current": 1.25 * isc}
        ctx.units |= {"Isc_worst": "A", "cable_current": "A"}
        text += (
            f"; {strings} string(s) in parallel for each input (at most {fmt_sig(warm, 4)} A each); cable for "
            f"{fmt_sig(1.25 * isc, 4)} A"
        )
        if strings == 0:
            ctx.warn(
                f"One string gives up to {fmt_sig(warm, 4)} A, above the {fmt_sig(limit, 4)} A of the input: this module does "
                "not suit this inverter."
            )
        elif strings * 1.25 * isc > limit:
            ctx.warn(
                "1.25 Isc, the current for the cable, is above the limit of the input: check in the manual if the limit is on "
                "the working current or on the short-circuit current."
            )
    if p.get("module_power") is not None and low <= top and strings:
        each = need(p, "module_power", "power")
        inputs = integer({"mppt_count": p.get("mppt_count", 1)}, "mppt_count")
        room = need(p, "mppt_power", "power") if p.get("mppt_power") is not None else math.inf
        options = [
            (s * n, -s, n)
            for s in range(1, strings + 1)
            for n in range(low, top + 1)
            if s * n * each <= room * (1 + 1e-9)
        ]
        whole = need(p, "pv_power_max", "power") if p.get("pv_power_max") is not None else math.inf
        fit = [o for o in options if inputs * o[0] * each <= whole * (1 + 1e-9)]
        if fit:
            total, s, n = max(fit)
            out |= {
                "strings_chosen": -s,
                "modules_in_series": n,
                "modules_per_inverter": inputs * total,
                "power_per_inverter": inputs * total * each,
            }
            ctx.units["power_per_inverter"] = "W"
            text += (
                f"; best on each of {inputs} input(s): {-s} string(s) of {n}, {inputs * total} modules and "
                f"{fmt_sig(inputs * total * each)} W for each inverter"
            )
        else:
            ctx.warn("Even the shortest string passes the power allowed for the input.")
    if p.get("power") is not None:
        n = math.ceil(need(p, "power", "power") / need(p, "module_power", "power") - 1e-9)
        out["modules"] = n
        text += f"; {n} modules for the wanted power"
        if p.get("inverter_power") is not None:
            out["dc_ac_ratio"] = (
                n * need(p, "module_power", "power") / need(p, "inverter_power", "power")
            )
    ctx.formula = (
        "V(T) = V_stc (1 + beta (T - 25)); N_max = V_max / (Voc(T_min) (1 + tolerance)), N_min = V_mppt,min / "
        "Vmp(T_max); strings = "
        "I_max / (Isc(T_max) (1 + tolerance)); cable 1.25 Isc"
    )
    ctx.formatted = text + "."
    if p.get("tolerance") is None:
        ctx.warn(
            "Tolerance of 3 % assumed on Voc and Isc: take it from the data sheet of the module."
        )
    if low <= top and out["max_modules"] * worst > 0.97 * need(p, "V_max", "voltage"):
        ctx.warn(
            "The longest string is within 3 % of the limit of the inverter: too much voltage breaks it. One module less is safer."
        )
    ctx.warn(
        "T_min and T_max are temperatures of the cells. Direct current up to 1,000 V: work for qualified people only."
    )
    return out


@op(
    "motor_starting",
    (
        "power",
        "voltage",
        "efficiency",
        "cos_phi",
        "current_ratio",
        "method",
        "torque_ratio",
        "load_torque_ratio",
        "source_impedance",
        "inertia",
        "n",
        "tap",
    ),
)
def _starting(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    v, pw = number(p, "voltage", "voltage", 400.0), need(p, "power", "power")
    rated = pw / (math.sqrt(3) * v * share(p, "efficiency", 0.9) * share(p, "cos_phi", 0.85))
    k, tq = number(p, "current_ratio", None, 7.0), number(p, "torque_ratio", None, 2.2)
    method = choice(
        p, "method", ("direct", "star_delta", "autotransformer", "soft_starter"), "direct"
    )
    tap = share(p, "tap", 0.65)
    ki, kt = {
        "direct": (1.0, 1.0),
        "star_delta": (1 / 3, 1 / 3),
        "autotransformer": (tap**2, tap**2),
        "soft_starter": (tap, tap**2),
    }[method]
    out: dict[str, Any] = {
        "rated_current": rated,
        "starting_current": rated * k * ki,
        "starting_torque_ratio": tq * kt,
    }
    text = (
        f"Rated {fmt_sig(rated)} A, starting {fmt_sig(rated * k * ki)} A with {fmt_sig(tq * kt, 3)} "
        "times the rated torque"
    )
    load = _opt(p, "load_torque_ratio", None, 0.0)
    if load and tq * kt <= load:
        ctx.warn("The motor does not start: the load needs more torque than this method gives.")
    if p.get("source_impedance") is not None:
        z = need(p, "source_impedance", "electrical_resistance")
        i = 1 / (z + v / (math.sqrt(3) * rated * k * ki)) * v / math.sqrt(3)
        out |= {
            "voltage_dip": 1 - (v / math.sqrt(3) - i * z) / (v / math.sqrt(3)),
            "real_starting_current": i,
        }
        text += f"; the voltage drops by {fmt_sig(100 * out['voltage_dip'], 3)} %"
        if out["voltage_dip"] > 0.1:
            ctx.warn("Voltage dip above 10 %: lights flicker, contactors can drop out.")
    if p.get("inertia") is not None:
        w = need(p, "n", "angular_velocity")
        rated_t = pw / w
        net = (tq * kt - load) * rated_t
        if net > 0:
            out["run_up_time"] = need(p, "inertia", "mass_moment") * w / net
            text += f"; run-up in about {fmt_sig(out['run_up_time'], 3)} s"
    ctx.units = {
        "rated_current": "A",
        "starting_current": "A",
        "real_starting_current": "A",
        "run_up_time": "s",
    }
    ctx.formula = (
        "I = P / (sqrt(3) V eff cos); star-delta: current and torque 1/3; autotransformer tap^2; soft "
        "starter current tap, torque tap^2; dip = Z / (Z + Z_motor)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "The run-up time takes the starting torque as constant. The protection must let the starting current pass."
    )
    return out


@op(
    "lightning_risk",
    ("length", "width", "height", "ground_flash_density", "location_factor", "tolerable_frequency"),
)
def _lightning(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    ln, w, h = need(p, "length", "length"), need(p, "width", "length"), need(p, "height", "length")
    area = ln * w + 2 * 3 * h * (ln + w) + math.pi * (3 * h) ** 2
    nd = (
        need(p, "ground_flash_density", None)
        * area
        * number(p, "location_factor", None, 1.0)
        * 1e-6
    )
    out: dict[str, Any] = {
        "collection_area": area,
        "strikes_per_year": nd,
        "years_between_strikes": 1 / nd,
    }
    text = (
        f"Collection area {fmt_sig(area)} m2, {fmt_sig(nd)} direct strikes a year (one in "
        f"{fmt_sig(1 / nd, 3)} years)"
    )
    if p.get("tolerable_frequency") is not None:
        nc = need(p, "tolerable_frequency", None)
        e = 1 - nc / nd
        level = (
            "none"
            if e <= 0
            else "IV"
            if e <= 0.8
            else "III"
            if e <= 0.9
            else "II"
            if e <= 0.95
            else "I"
            if e <= 0.98
            else "I with more measures"
        )
        out |= {"efficiency_needed": max(e, 0.0), "protection_level": level}
        text += f"; protection level: {level}"
    ctx.units = {"collection_area": "m2"}
    ctx.formula = (
        "A = L W + 6 H (L + W) + 9 pi H^2; N = N_g A C 1e-6 (C: 0.25 among taller objects, 0.5, 1 "
        "alone, 2 on a hilltop); efficiency 1 - N_c/N"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "First step only: the full risk analysis of IEC 62305-2 counts lines, contents and people and "
        "belongs to a qualified designer."
    )
    return out


@op("demand_current", ("loads", "voltage", "phases", "diversity", "growth", "breakers"))
def _panel(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("loads")
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 300
        or not all(
            isinstance(r, dict)
            and "power" in r
            and not set(r) - {"name", "power", "cos_phi", "use", "number", "efficiency"}
            for r in raw
        )
    ):
        raise _bad(
            "params.loads: name, power, number, cos_phi, use (share of the rated power), efficiency.",
            '{"loads": [{"name": "lathe", "power": 5500, "cos_phi": 0.8, "use": 0.75, "number": 2}]}',
        )
    n = integer({"phases": p.get("phases", 3)}, "phases")
    if n not in (1, 3):
        raise _bad("params.phases is 1 or 3.")
    v = number(p, "voltage", "voltage", 400.0 if n == 3 else 230.0)
    active = reactive = installed = 0.0
    for r in raw:
        w = need(r, "power", "power") * number(r, "number", None, 1.0)
        c = share(r, "cos_phi", 0.9)
        a = w * share(r, "use", 1.0) / share(r, "efficiency", 1.0)
        installed += w
        active += a
        reactive += a * math.sqrt(1 - c * c) / c
    k = share(p, "diversity", 1.0) * (1 + _opt(p, "growth", None, 0.0))
    s = math.hypot(active, reactive) * k
    i = s / (math.sqrt(3) * v if n == 3 else v)
    sizes = p.get("breakers") or [
        6,
        10,
        13,
        16,
        20,
        25,
        32,
        40,
        50,
        63,
        80,
        100,
        125,
        160,
        200,
        250,
        315,
        400,
        500,
        630,
        800,
        1000,
        1250,
        1600,
    ]
    if not isinstance(sizes, list):
        raise _bad("params.breakers: a list of rated currents.")
    fit = next((x for x in sorted(need({"b": b}, "b", None) for b in sizes) if x >= i), None)
    ctx.units = {
        "installed": "W",
        "active_power": "W",
        "apparent_power": "VA",
        "current": "A",
        "breaker": "A",
    }
    ctx.formula = (
        "P = sum(P use / efficiency), Q = sum(P tan(phi)); S = sqrt(P^2 + Q^2) x diversity x (1 + "
        "growth); I = S / (sqrt(3) V)"
    )
    ctx.formatted = (
        f"Installed {fmt_sig(installed / 1e3)} kW, demand {fmt_sig(active * k / 1e3)} kW and "
        f"{fmt_sig(s / 1e3)} kVA: {fmt_sig(i)} A, breaker of {fit or 'more than the list'} A."
    )
    ctx.warn(
        "Cable and short circuit are checked apart (overload_protection, short_circuit). Work on panels "
        "is for qualified electricians."
    )
    return {
        "installed": installed,
        "active_power": active * k,
        "apparent_power": s,
        "cos_phi": active / math.hypot(active, reactive),
        "current": i,
        "breaker": fit,
    }
