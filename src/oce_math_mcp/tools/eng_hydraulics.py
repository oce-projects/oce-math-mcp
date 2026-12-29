"""eng_calc: oil hydraulics, level 51 (D167): cylinders, cycle, pump, tubes, hoses, tank and heating of a power unit.

Formulas: areas and volumes of a cylinder; balance of the volumes over a cycle, exact between one event and the next;
permissible pressure of a tube, DIN 2413 (editions before 2020) for static load p = 2 K s c / (S D) and for pulsating load
p = 2 K s c / (S (D + s c)), and ASME B31.3 304.1.2, p = 2 t S E / (D - 2 t Y); losses with 64/Re up to Re = 1600 and
Blasius 0.3164 Re^-0.25 above (the change is early, on the safe side); first-order heating of the oil,
m c dT/dt = P - k A (T - T_ambient). Sizes of the tubes: data/hydraulic_lines.json.
"""

from __future__ import annotations

import json
import math
from functools import cache
from importlib import resources
from itertools import pairwise
from typing import Any, cast

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, from_text, need
from .eng_design import op, share
from .eng_llm import _bad, _count, _opt

_LPM = 1 / 60000  # m3/s
_SCHEDULES = ("sch10", "sch40", "sch80", "sch160", "xxs")
_HOSES = ("1SN", "2SN", "4SP", "4SH", "R13")


@cache
def _lines() -> dict[str, Any]:
    text = resources.files("oce_math_mcp").joinpath("data/hydraulic_lines.json")
    return json.loads(text.read_text(encoding="utf-8"))


def _pressure(p: dict[str, Any], key: str = "p") -> float:
    """A hydraulic pressure: a bare 180 is bar written without its unit, not 180 Pa."""
    raw = from_text(p.get(key))
    if isinstance(raw, int | float) and not isinstance(raw, bool) and 0 < raw < 1e4:
        bar = raw / 1e5 if raw >= 1000 else raw  # D170: 5000 is Pa, 180 is bar without its unit
        raise _bad(
            f'params.{key} = {raw:g} without a unit is in Pa, too small here: write [{bar:g}, "bar"].',
            f'{{"{key}": [{bar:g}, "bar"]}}',
        )
    return need(p, key, "pressure")


def _flow(p: dict[str, Any], key: str = "Q") -> float:
    raw = from_text(p.get(key))
    if isinstance(raw, int | float) and not isinstance(raw, bool) and raw > 1:
        raise _bad(
            f'params.{key} = {raw:g} without a unit is in m3/s, too large here: write [{raw:g}, "L/min"].',
            f'{{"{key}": [{raw:g}, "L/min"]}}',
        )
    return need(p, key, "flow_rate")


def _length(p: dict[str, Any], key: str, top: float) -> float:
    """A length of a part; a bare number above `top` metres is in millimetres without its unit."""
    raw = from_text(p.get(key))
    if isinstance(raw, int | float) and not isinstance(raw, bool) and raw > top:
        raise _bad(
            f'params.{key} = {raw:g} without a unit is in m, too large here: write [{raw:g}, "mm"].',
            f'{{"{key}": [{raw:g}, "mm"]}}',
        )
    return need(p, key, "length")


def _rows(p: dict[str, Any], key: str, allowed: set[str], example: str) -> list[dict[str, Any]]:
    raw = p.get(key)
    if not isinstance(raw, list) or not 1 <= len(raw) <= 200:
        raise _bad(f"params.{key}: a list of 1 to 200 objects.", example)
    for i, r in enumerate(raw, 1):
        if not isinstance(r, dict) or set(r) - allowed:
            raise _bad(
                f"params.{key}, row {i}: an object with these keys: {', '.join(sorted(allowed))}.",
                example,
            )
    return raw


_CYL = (
    '{"cylinders": [{"name": "press", "bore": [100, "mm"], "rod": [70, "mm"], "stroke": [240, "mm"], '
    '"count": 2, "time_out": 2.4, "speed_back": [100, "mm/s"]}]}'
)


def _duration(c: dict[str, Any], way: str, stroke: float) -> float | None:
    t, v = c.get(f"time_{way}"), c.get(f"speed_{way}")
    if t is not None and v is not None:
        raise _bad(f"Give time_{way} or speed_{way}, not both.", _CYL)
    if t is not None:
        return need(c, f"time_{way}", "time")
    return None if v is None else stroke / need(c, f"speed_{way}", "velocity")


@op("hydraulic_cylinders", ("cylinders", "p", "pipe_velocity_max"))
def _cylinders(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    allowed = {"name", "bore", "rod", "rod_2", "stroke", "count", "time_out", "time_back"}
    allowed |= {"speed_out", "speed_back", "pipe_cap", "pipe_rod"}
    rows = _rows(p, "cylinders", allowed, _CYL)
    press = None if p.get("p") is None else _pressure(p)
    v_max = None
    if p.get("pipe_velocity_max") is not None:
        v_max = need(p, "pipe_velocity_max", "velocity")
    out: list[dict[str, Any]] = []
    text = []
    for i, c in enumerate(rows, 1):
        name = str(c.get("name", f"cylinder {i}"))
        bore, stroke = _length(c, "bore", 3), _length(c, "stroke", 30)
        rod = _length(c, "rod", 3)
        rod_2 = _length(c, "rod_2", 3) if c.get("rod_2") is not None else 0.0
        if rod > bore or rod_2 >= bore:
            raise _bad(f"'{name}': a rod cannot be larger than the bore.", _CYL)
        n = _count(c, "count", 1)
        full, a1, a2 = (math.pi / 4 * d * d for d in (bore, rod, rod_2))
        cap, ring = full - a2, full - a1
        r: dict[str, Any] = {
            "name": name,
            "area_cap": cap,
            "area_rod": ring,
            "volume_out": n * cap * stroke,
            "volume_back": n * ring * stroke,
            "tank_swing": n * (a1 - a2) * stroke,
            "area_ratio": cap / ring if ring else None,
        }
        if press is not None:
            r |= {"push": n * press * cap, "pull": n * press * ring}
        for way, into, back in (("out", cap, ring), ("back", ring, cap)):
            t = _duration(c, way, stroke)
            if t is None:
                continue
            q_in, q_ret = n * into * stroke / t, n * back * stroke / t
            r |= {
                f"time_{way}": t,
                f"speed_{way}": stroke / t,
                f"flow_in_{way}": q_in,
                f"return_{way}": q_ret,
            }
            text.append(
                f"{name} {way}: {fmt_sig(stroke / t * 1000, 4)} mm/s, {fmt_sig(q_in / _LPM)} L/min in, "
                f"{fmt_sig(q_ret / _LPM)} L/min back"
            )
            for key, q in (("pipe_cap", (q_in, q_ret)), ("pipe_rod", (q_ret, q_in))):
                if c.get(key) is None:
                    continue
                d = _length(c, key, 1)
                v = q[0 if way == "out" else 1] / n / (math.pi / 4 * d * d)
                r[f"velocity_{key}_{way}"] = v
                if v_max is not None and v > v_max:
                    ctx.warn(
                        f"'{name}', {key}, {way}: {fmt_sig(v, 3)} m/s, more than {fmt_sig(v_max, 3)}."
                    )
        if "time_out" in r and ring:
            r["same_flow_time_back"] = r["time_out"] * ring / cap
            r["same_flow_speed_back"] = r["speed_out"] * cap / ring
        if not ring and _duration(c, "back", stroke) is not None:
            ctx.warn(f"'{name}' is a plunger: it goes back by its load, without oil from the pump.")
        out.append(r)
    flows = [r[k] for r in out for k in ("flow_in_out", "flow_in_back") if k in r]
    returns = [r[k] for r in out for k in ("return_out", "return_back") if k in r]
    swing = math.fsum(r["tank_swing"] for r in out)
    total = {
        "tank_swing": swing,
        "volume": math.fsum(r["volume_out"] for r in out),
        "largest_flow": max(flows, default=None),
        "largest_return": max(returns, default=None),
    }
    ctx.units = {
        "largest_flow": "m3/s",
        "largest_return": "m3/s",
        "tank_swing": "m3",
        "volume": "m3",
    }
    ctx.formula = (
        "cap side pi/4 (D^2 - d2^2), rod side pi/4 (D^2 - d^2); Q = n A s / t; tank swing = "
        "n pi/4 (d^2 - d2^2) s; same flow back: t A_rod / A_cap"
    )
    ctx.formatted = (
        "; ".join(text) + ". " if text else ""
    ) + f"The level of the tank moves by {fmt_sig(swing * 1000)} L with all the rods."
    if returns and flows and max(returns) > 1.01 * max(flows):
        ctx.warn(
            f"The return line carries up to {fmt_sig(max(returns) / _LPM, 4)} L/min, more than the pump gives: "
            "size the return line, the filter and the valves on it."
        )
    ctx.warn(
        "In every row: areas in m2, volumes in m3, flows in m3/s for all the equal cylinders, velocities in the pipe of "
        "one cylinder in m/s, forces in N without friction."
    )
    return {"cylinders": out, **total}


_CYCLE = (
    '{"cycle_time": 30, "pump_flow": [60, "L/min"], "movements": [{"name": "close", "flow": [90, "L/min"], '
    '"time": 5, "start": 0}, {"name": "press", "flow": [40, "L/min"], "time": 10, "after": "close"}]}'
)


@op("hydraulic_cycle", ("movements", "cycle_time", "pump_flow"))
def _cycle(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rows = _rows(p, "movements", {"name", "flow", "time", "start", "after", "delay"}, _CYCLE)
    end = need(p, "cycle_time", "time")
    done: dict[str, float] = {}
    bars: list[dict[str, Any]] = []
    for i, m in enumerate(rows, 1):
        name = str(m.get("name", f"m{i}"))
        if name in done:
            raise _bad(f"Two movements are called '{name}'.", _CYCLE)
        if (m.get("start") is None) == (m.get("after") is None):
            raise _bad(f"'{name}': give start (s) or after (an earlier movement).", _CYCLE)
        if m.get("after") is not None:
            if m["after"] not in done:
                raise _bad(f"'{name}': after must be a movement written before it.", _CYCLE)
            start = done[m["after"]]
        else:
            start = _opt(m, "start", "time", 0.0)
        start += _opt(m, "delay", "time", 0.0)
        stop = start + need(m, "time", "time")
        if stop > end * (1 + 1e-9):
            raise _bad(f"'{name}' ends at {stop:g} s, after the cycle of {end:g} s.")
        done[name] = stop
        bars.append({"name": name, "start": start, "end": stop, "flow": _flow(m, "flow")})
    times = sorted({0.0, end, *(b["start"] for b in bars), *(min(b["end"], end) for b in bars)})
    profile = []
    for a, b in pairwise(times):
        mid = (a + b) / 2
        profile.append([a, b, math.fsum(x["flow"] for x in bars if x["start"] <= mid < x["end"])])
    volume = math.fsum((b - a) * q for a, b, q in profile)
    peak, mean = max(q for *_, q in profile), volume / end
    out: dict[str, Any] = {
        "movements": bars,
        "profile": profile,
        "volume": volume,
        "mean_flow": mean,
        "peak_flow": peak,
    }
    text = (
        f"{fmt_sig(volume * 1000)} L in {fmt_sig(end)} s: mean {fmt_sig(mean / _LPM)} L/min, "
        f"peak {fmt_sig(peak / _LPM)} L/min"
    )
    if p.get("pump_flow") is not None:
        pump = _flow(p, "pump_flow")
        steps = [(b - a) * (q - pump) for a, b, q in profile]
        out |= {
            "pump_volume": pump * end,
            "surplus": pump * end - volume,
            "from_accumulator": math.fsum(max(x, 0.0) for x in steps),
        }
        text += f"; the pump gives {fmt_sig(pump * end * 1000)} L"
        if pump < mean * (1 - 1e-9):
            ctx.warn("The pump gives less than the mean flow: no accumulator is enough.")
        else:
            run = low = 0.0
            for x in steps + steps:  # twice: a shortage can go on into the next cycle
                run = max(run + x, 0.0)
                low = max(low, run)
            out["accumulator_volume"] = low
            text += f"; an accumulator must give {fmt_sig(low * 1000)} L"
    ctx.units = {
        "volume": "m3",
        "mean_flow": "m3/s",
        "peak_flow": "m3/s",
        "pump_volume": "m3",
        "surplus": "m3",
        "from_accumulator": "m3",
        "accumulator_volume": "m3",
    }
    ctx.formula = (
        "V = sum(Q t) between the events; accumulator = largest running shortage of Q - Q_pump, over two "
        "cycles; from_accumulator = all the oil it gives in a cycle"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "profile: [start s, end s, flow m3/s]. The size of the bottle comes from the volume and the pressures: gas_accumulator."
    )
    return out


def _tolerance(d: float) -> float:
    """Share of the wall left by the tolerance of a drawn tube, for its outer diameter."""
    return 0.8 if d <= 0.005 else 0.85 if d <= 0.008 else 0.9


def _allowed(p: dict[str, Any], d: float, t: float) -> dict[str, float]:
    ks, kd = (
        need(p, k, "pressure") if p.get(k) is not None else v
        for k, v in (("yield_strength", 235e6), ("fatigue_strength", 226e6))
    )
    s = 1.5 if p.get("safety") is None else need(p, "safety", None)
    if s < 1:
        raise _bad("params.safety must be at least 1.")
    c = share(p, "wall_factor", _tolerance(d))
    stress = 138e6 if p.get("allowable_stress") is None else need(p, "allowable_stress", "pressure")
    w = t * c
    # B31.3: the wall without its mill tolerance; Y = 0.4 for a thin wall of ductile steel below 482 C
    y = 0.4 if w < d / 6 else (d - 2 * w) / (2 * d - 2 * w)
    return {
        "static": 2 * ks * w / (s * d),
        "pulsating": 2 * kd * w / (s * (d + w)),
        "asme": 2 * w * stress / (d - 2 * w * y),
    }


_STRENGTH = ("yield_strength", "fatigue_strength", "safety", "wall_factor", "allowable_stress")


@op("tube_pressure", ("D", "t", "p", *_STRENGTH))
def _tube(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, t = _length(p, "D", 2), _length(p, "t", 0.1)
    if not 2 * t < d:
        raise _bad("The wall must be thinner than half of the diameter.")
    ok = _allowed(p, d, t)
    out: dict[str, Any] = {
        "bore": d - 2 * t,
        "p_static": ok["static"],
        "p_pulsating": ok["pulsating"],
        "p_asme": ok["asme"],
    }
    text = ", ".join(
        f"{n} {fmt_sig(ok[k] / 1e5, 4)} bar"
        for n, k in (("static", "static"), ("pulsating", "pulsating"), ("ASME B31.3", "asme"))
    )
    if p.get("p") is not None:
        out["utilisation"] = _pressure(p) / ok["pulsating"]
        text += f"; used at {fmt_sig(100 * out['utilisation'], 4)} % with pulsating load"
        if out["utilisation"] > 1:
            ctx.warn("The working pressure is above the one for pulsating load: a thicker wall.")
    ctx.units = {"bore": "m", "p_static": "Pa", "p_pulsating": "Pa", "p_asme": "Pa"}
    ctx.formula = (
        "DIN 2413: static 2 K s c / (S D), pulsating 2 K s c / (S (D + s c)); B31.3: "
        "2 s c S_a / (D - 2 s c Y)"
    )
    ctx.formatted = f"Tube {fmt_sig(d * 1000)} x {fmt_sig(t * 1000)} mm: {text}."
    ctx.warn(
        "Default values: steel E235, K 235 MPa static and 226 MPa pulsating, S 1.5; for B31.3 the ALLOWABLE stress of A106 "
        "grade B, 138 MPa, not its yield of 241 MPa. The formulas are those of DIN 2413 before 2020; bends, threads and "
        "fittings can be weaker."
    )
    return out


def _loss(q: float, d: float, nu: float, rho: float) -> tuple[float, float, float]:
    """Velocity, Reynolds number, loss in Pa for a metre."""
    v = q / (math.pi / 4 * d * d)
    re = v * d / nu
    lam = 64 / re if re < 1600 else 0.3164 * re**-0.25
    return v, re, lam * rho * v * v / (2 * d)


def _line_inputs(p: dict[str, Any], ctx: Ctx) -> tuple[float, float, float, float, float]:
    q, v_max = _flow(p), need(p, "v_max", "velocity")
    nu = 46e-6
    if p.get("nu") is not None:
        raw = from_text(p["nu"])
        if isinstance(raw, int | float) and not isinstance(raw, bool) and raw > 0.1:
            raise _bad(
                f'params.nu = {raw:g} without a unit is in m2/s: write [{raw:g}, "cSt"].',
                f'{{"nu": [{raw:g}, "cSt"]}}',
            )
        nu = need(p, "nu", "kinematic_viscosity")
    rho = 900.0 if p.get("rho") is None else need(p, "rho", "density")
    length = 1.0 if p.get("L") is None else need(p, "L", "length")
    ctx.units = {"bore_needed": "m"}
    ctx.formula = (
        "d = sqrt(4 Q / (pi v)); dp/L = lambda rho v^2 / (2 d), lambda = 64/Re up to 1600, then "
        "0.3164 Re^-0.25"
    )
    return q, v_max, nu, rho, length


def _describe(rows: list[dict[str, Any]]) -> str:
    return "; ".join(
        f"{r['line']} (bore {fmt_sig(r['bore'] * 1000, 4)} mm, {fmt_sig(r['velocity'], 3)} m/s, "
        f"{fmt_sig(r['p_allowed'] / 1e5, 4)} bar, loss {fmt_sig(r['loss'] / 1e5, 3)} bar)"
        for r in rows
    )


_LINE = ("Q", "v_max", "p", "nu", "rho", "L")


@op("tube_select", (*_LINE, "series", "stock", "load", *_STRENGTH))
def _select(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    series = choice(p, "series", ("metric", *_SCHEDULES), "metric")
    load = choice(
        p, "load", ("pulsating", "static", "asme"), "pulsating" if series == "metric" else "asme"
    )
    work = _pressure(p)
    q, v_max, nu, rho, length = _line_inputs(p, ctx)
    if p.get("stock") is not None:
        raw = p["stock"]
        if (
            not isinstance(raw, list)
            or not 1 <= len(raw) <= 500
            or any(not isinstance(r, list) or len(r) != 2 for r in raw)
        ):
            raise _bad(
                "params.stock: your tubes, [[outer mm, wall mm], ...].", '{"stock": [[16, 2]]}'
            )
        sizes = [
            (f"{a:g} x {b:g}", a, b)
            for a, b in ([need({"v": v}, "v", None) for v in r] for r in raw)
        ]
        if any(2 * b >= a for _, a, b in sizes):
            raise _bad("params.stock: a wall must be thinner than half of the diameter.")
    elif series == "metric":
        sizes = [(f"{a:g} x {b:g}", a, b) for a, b in _lines()["metric"]]
    else:
        sizes = [(f'{n}" {series}', a, b) for n, a, b in _lines()["schedule"][series]]
    good = []
    fast = 0
    for name, a, b in sizes:
        d, t = a / 1000, b / 1000
        v, re, loss = _loss(q, d - 2 * t, nu, rho)
        limit = _allowed(p, d, t)[load]
        if v > v_max * (1 + 1e-9):
            continue
        fast += 1
        if limit >= work:
            good.append(
                {
                    "line": name,
                    "outer": d,
                    "wall": t,
                    "bore": d - 2 * t,
                    "velocity": v,
                    "reynolds": re,
                    "p_allowed": limit,
                    "loss": loss * length,
                }
            )
    bore = math.sqrt(4 * q / (math.pi * v_max))
    if not good:
        why = "none is wide enough" if not fast else "none that is wide enough holds the pressure"
        raise _bad(
            f"No tube of this list: {why} (bore of at least {bore * 1000:.4g} mm, {work / 1e5:g} bar). "
            "Another series, a higher v_max, or two lines."
        )
    good.sort(key=lambda r: (r["outer"], r["wall"]))
    ctx.formatted = (
        f"Bore of at least {fmt_sig(bore * 1000, 4)} mm. Smallest tubes: {_describe(good[:3])}."
    )
    ctx.warn(
        f"Pressure for the {load} case, losses for {fmt_sig(length)} m. The table has usual sizes: check that your supplier "
        "has them. Usual velocities: suction 0.5-1.2 m/s, return 2-3, pressure 3-6."
    )
    return {"bore_needed": bore, "load": load, "count": len(good), "tubes": good[:8]}


@op("hose_select", (*_LINE, "types"))
def _hose(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kinds = p.get("types", list(_HOSES))
    if isinstance(kinds, str):
        kinds = [kinds]
    if not isinstance(kinds, list) or not kinds or any(k not in _HOSES for k in kinds):
        raise _bad(f"params.types: some of {', '.join(_HOSES)}.", '{"types": ["2SN", "4SP"]}')
    work = _pressure(p)
    q, v_max, nu, rho, length = _line_inputs(p, ctx)
    found = []
    for kind in kinds:
        for size, bore, limit, radius in _lines()["hose"][kind]:
            v, re, loss = _loss(q, bore / 1000, nu, rho)
            if v <= v_max * (1 + 1e-9) and limit * 1e5 >= work:
                found.append(
                    {
                        "line": f'{kind} {size}"',
                        "bore": bore / 1000,
                        "velocity": v,
                        "reynolds": re,
                        "p_allowed": limit * 1e5,
                        "loss": loss * length,
                        "bend_radius": radius / 1000,
                    }
                )
                break  # the smallest of this kind
    need_d = math.sqrt(4 * q / (math.pi * v_max))
    if not found:
        raise _bad(
            f"No hose of these types: bore of at least {need_d * 1000:.4g} mm at {work / 1e5:g} bar. "
            "Another type, a higher v_max, or two hoses."
        )
    found.sort(key=lambda r: (r["bore"], r["p_allowed"]))
    ctx.formatted = f"Bore of at least {fmt_sig(need_d * 1000, 4)} mm. {_describe(found)}."
    ctx.warn(
        "Usual catalogue values: the catalogue of the maker rules. Pressure peaks count as working pressure. bend_radius is "
        "the least one, in m; the hose must not twist, and it gets up to 4 % shorter under pressure."
    )
    return {"bore_needed": need_d, "hoses": found}


@op(
    "hydraulic_pump",
    ("Q", "n", "p", "volumetric_efficiency", "mechanical_efficiency", "sizes", "curves"),
)
def _pump(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q, n = _flow(p), need(p, "n", "angular_velocity")
    ev, em = share(p, "volumetric_efficiency", 0.95), share(p, "mechanical_efficiency", 0.92)
    turns = n / (2 * math.pi)
    size = q / (turns * ev)
    out: dict[str, Any] = {"displacement_needed": size}
    text = f"At least {fmt_sig(size * 1e6)} cm3 a turn"
    give = q
    if p.get("sizes") is not None:
        raw = p["sizes"]
        if not isinstance(raw, list) or not 1 <= len(raw) <= 200:
            raise _bad(
                "params.sizes: displacements of the catalogue in cm3.", '{"sizes": [16, 22.5, 28]}'
            )
        sizes = sorted(need({"v": v}, "v", None) for v in raw)
        fit = next((s for s in sizes if s * 1e-6 >= size * (1 - 1e-9)), None)
        if fit is None:
            ctx.warn("No pump of the list is large enough: a larger one, or two pumps.")
        else:
            give, size = fit * 1e-6 * turns * ev, fit * 1e-6
            out |= {"displacement": size, "flow": give, "flow_difference": give - q}
            text += f"; {fmt_sig(fit)} cm3 gives {fmt_sig(give / _LPM)} L/min"
    if p.get("p") is not None:
        work = _pressure(p)
        shaft = work * give / (ev * em)
        out |= {
            "power": shaft,
            "torque": shaft / n,
            "heat_if_relieved": work * give,
        }
        text += f"; {fmt_sig(shaft / 1000)} kW and {fmt_sig(shaft / n)} N m at the shaft"
        if p.get("curves") is not None:
            out["curves"] = _curves(p["curves"], work, q)
            best = out["curves"][0]
            text += f"; closest curve: {best['name']}, {fmt_sig(best['flow'] / _LPM)} L/min"
    elif p.get("curves") is not None:
        raise _bad("params.curves needs the working pressure p.")
    ctx.units = {
        "displacement_needed": "m3",
        "displacement": "m3",
        "flow": "m3/s",
        "flow_difference": "m3/s",
        "power": "W",
        "torque": "N m",
        "heat_if_relieved": "W",
    }
    ctx.formula = "V = Q / (n eta_v); P = p Q / (eta_v eta_m); all the power p Q becomes heat across a relief valve"
    ctx.formatted = text + "."
    ctx.warn(
        "The volumetric efficiency falls with the pressure and with thin oil: take it from the catalogue at your pressure and "
        "viscosity. Check the largest speed and the pressure at the suction."
    )
    return out


def _curves(raw: Any, work: float, q: float) -> list[dict[str, Any]]:
    """Flow of each pump at the working pressure, on the straight line between two points of its curve."""
    example = '{"curves": {"size 20": [[0, 12.5], [40, 9.5]]}}'
    if not isinstance(raw, dict) or not 1 <= len(raw) <= 500:
        raise _bad("params.curves: {name: [[pressure bar, flow L/min], ...]}.", example)
    out = []
    for name, points in raw.items():
        if (
            not isinstance(points, list)
            or len(points) < 2
            or any(not isinstance(r, list) or len(r) != 2 for r in points)
        ):
            raise _bad(
                f"params.curves, '{name}': two or more points [pressure bar, flow L/min].", example
            )
        pts = sorted(tuple(_opt({"v": v}, "v", None, 0.0) for v in r) for r in points)
        for (a, qa), (b, qb) in pairwise(pts):
            if a <= work / 1e5 <= b and a < b:
                f = (qa + (qb - qa) * (work / 1e5 - a) / (b - a)) * _LPM
                out.append({"name": name, "flow": f, "difference": f - q})
                break
    if not out:
        raise _bad("No curve reaches the working pressure.")
    return sorted(out, key=lambda r: abs(r["difference"]))


def _tank_surface(raw: Any, p: dict[str, Any]) -> float:
    """Surface wetted by the oil: the sides up to the level and the bottom, with air under it."""
    if not isinstance(raw, list) or len(raw) != 3:
        raise _bad(
            "params.tank: [height, width, depth].",
            '{"tank": [[800, "mm"], [1200, "mm"], [900, "mm"]]}',
        )
    h, w, d = (_length({"tank": v}, "tank", 30) for v in raw)
    level = h if p.get("level") is None else _length(p, "level", 30)
    if level > h * (1 + 1e-9):
        raise _bad("params.level: the height of the oil cannot be above the tank.")
    return 2 * level * (w + d) + w * d


@op(
    "oil_heating",
    (
        "volume",
        "surface",
        "ambient",
        "start",
        "end",
        "heater_power",
        "relief_pressure",
        "relief_flow",
        "relief_from",
        "time",
        "k",
        "rho",
        "c",
        "element_diameter",
        "element_length",
        "elements",
        "tank",
        "level",
        "insulation",
        "lambda",
        "oil_moves",
    ),
)
def _heating(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rho = 885.0 if p.get("rho") is None else need(p, "rho", "density")
    c = 1890.0 if p.get("c") is None else need(p, "c", "specific_heat")
    k = 10.0 if p.get("k") is None else need(p, "k", "heat_transfer_coefficient")
    heat = need(p, "volume", "volume") * rho * c
    if (p.get("surface") is None) == (p.get("tank") is None):
        raise _bad(
            "Give surface, or tank [height, width, depth] and, if it is not full, level.",
            '{"tank": [[800, "mm"], [1200, "mm"], [900, "mm"]], "level": [650, "mm"]}',
        )
    box = p.get("tank")
    surface = need(p, "surface", "area") if box is None else _tank_surface(box, p)
    if p.get("insulation") is not None:
        layer = _length(p, "insulation", 0.5)
        lam = 0.038 if p.get("lambda") is None else need(p, "lambda", "thermal_conductivity")
        k = 1 / (1 / k + layer / lam)
    ka = k * surface
    air, a, b = celsius(p, "ambient"), celsius(p, "start"), celsius(p, "end")
    if not a < b:
        raise _bad("The oil is heated: end must be above start.")
    heater = _opt(p, "heater_power", "power", 0.0)
    relief = 0.0
    if (p.get("relief_pressure") is None) != (p.get("relief_flow") is None):
        raise _bad("Give relief_pressure and relief_flow together.")
    if p.get("relief_pressure") is not None:
        relief = _pressure(p, "relief_pressure") * _flow(p, "relief_flow")
    on = celsius(p, "relief_from", a)

    def spend(power: float) -> float:
        """Seconds from a to b with this heater; infinite when the losses win first."""
        total = 0.0
        for lo, hi, w in (
            (a, min(max(on, a), b), power),
            (min(max(on, a), b), b, power + relief),
        ):
            if hi <= lo:
                continue
            left = w - ka * (hi - air)
            if left <= 0:
                return math.inf
            # (P - kA(lo - air)) / (P - kA(hi - air)), written to stay exact when the losses are small
            total += heat / ka * math.log1p(ka * (hi - lo) / left)
        return total

    out: dict[str, Any] = {
        "surface": surface,
        "k": k,
        "heat": heat * (b - a),
        "loss_at_end": ka * (b - air),
        "relief_power": relief,
        "balance_temperature": air + (heater + relief) / ka,
    }
    text = f"Losses at {fmt_sig(b)} C: {fmt_sig(ka * (b - air) / 1000, 4)} kW"
    if heater or relief:
        t = spend(heater)
        out |= {"reached": math.isfinite(t), "time": t if math.isfinite(t) else None}
        if math.isfinite(t):
            text += f"; from {fmt_sig(a)} to {fmt_sig(b)} C in {fmt_sig(t / 60, 4)} min"
        else:
            text += "; the oil never gets there"
            ctx.warn("The losses are larger than the heating power before the end: more power.")
    if p.get("time") is not None:
        from scipy.optimize import brentq

        goal = need(p, "time", "time")
        base = max(ka * (b - air) - relief, ka * (min(max(on, a), b) - air) if on > a else 0.0, 0.0)
        top = base + heat * (b - a) / goal + ka * abs(b - air) + relief + 1.0
        low = base * (1 + 1e-12) + 1e-9
        power = 0.0
        if spend(0.0) > goal:
            power = float(cast(Any, brentq(lambda w: 1 / spend(w) - 1 / goal, low, top, xtol=1e-9)))
        out["power_needed"] = power
        text += f"; for {fmt_sig(goal / 60, 4)} min: heaters of {fmt_sig(power / 1000, 4)} kW"
    if p.get("element_diameter") is not None:
        d, long = _length(p, "element_diameter", 1), _length(p, "element_length", 10)
        limit = 2e4 if choice(p, "oil_moves", ("no", "yes"), "no") == "yes" else 7e3
        power = heater or out.get("power_needed", 0.0)
        least = max(1, math.ceil(power / (limit * math.pi * d * long) - 1e-9))
        n = _count(p, "elements", least)
        load = power / n / (math.pi * d * long)
        out |= {
            "elements": n,
            "elements_least": least,
            "power_each": power / n,
            "surface_load": load,
        }
        text += (
            f"; {n} element{'s' if n > 1 else ''} of {fmt_sig(power / n / 1000, 4)} kW, {fmt_sig(load / 1e4, 3)} W/cm2 "
            f"(at most {limit / 1e4:g})"
        )
        if load > limit * (1 + 1e-9):
            ctx.warn(
                f"{fmt_sig(load / 1e4, 3)} W/cm2 burns the oil on the element: at least {least} elements of this size, or "
                "longer ones."
            )
    ctx.units = {
        "heat": "J",
        "loss_at_end": "W",
        "relief_power": "W",
        "balance_temperature": "C",
        "time": "s",
        "power_needed": "W",
        "surface_load": "W/m2",
        "power_each": "W",
        "surface": "m2",
        "k": "W/(m2*K)",
    }
    ctx.formula = "t = m c / (k A) ln((P - k A (T1 - Ta)) / (P - k A (T2 - Ta))); relief P = p Q"
    ctx.formatted = text + "."
    ctx.warn(
        "k: about 10-12 W/(m2 K) in still air, 20 with moving air. Load on the sheath: at most 0.7 W/cm2 in still oil, 2 with a "
        "pump that always moves it (oil_moves yes). Without the heat of the steel of the tank and of the pipes: "
        "the real time is longer."
    )
    return out


_TANK = (
    '{"height": [1140, "mm"], "width": [2000, "mm"], "depth": [1500, "mm"], "wall": [10, "mm"], '
    '"levels": [["max", 980], ["nominal", 950], ["min", 760]], "swing": [200, "L"]}'
)


@op(
    "oil_tank",
    (
        "height",
        "width",
        "depth",
        "wall",
        "free_top",
        "free_side",
        "levels",
        "nominal",
        "swing",
        "pump_flow",
    ),
)
def _oil_tank(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    wall = _length(p, "wall", 0.1) if p.get("wall") is not None else 0.0
    h, w, d = (_length(p, k, 30) - 2 * wall for k in ("height", "width", "depth"))
    h -= _length(p, "free_top", 5) if p.get("free_top") is not None else 0.0
    side = _length(p, "free_side", 5) if p.get("free_side") is not None else 0.0
    w, d = w - side, d - side
    if min(h, w, d) <= 0:
        raise _bad("Nothing is left inside: check wall, free_top and free_side.", _TANK)
    area = w * d
    out: dict[str, Any] = {"base_area": area, "volume": area * h}
    sides = [_length(p, k, 30) for k in ("height", "width", "depth")]
    out["outer_surface"] = 2 * (sides[0] * (sides[1] + sides[2]) + sides[1] * sides[2])
    text = f"{fmt_sig(area * h * 1000)} L inside, {fmt_sig(area * 10)} L for each cm of level"
    raw = p.get("levels")
    rows: list[dict[str, Any]] = []
    if raw is not None:
        if (
            not isinstance(raw, list)
            or not 1 <= len(raw) <= 30
            or any(not isinstance(r, list) or len(r) != 2 or not isinstance(r[0], str) for r in raw)
        ):
            raise _bad("params.levels: [[name, height above the floor in mm], ...].", _TANK)
        last = None
        for name, mm in sorted(
            ((r[0], need({"v": r[1]}, "v", None)) for r in raw), key=lambda r: -r[1]
        ):
            v = area * mm / 1000
            rows.append(
                {
                    "name": name,
                    "height": mm / 1000,
                    "volume": v,
                    "share": v / (area * h),
                    "below_previous": None if last is None else last - v,
                }
            )
            last = v
            if mm / 1000 > h * (1 + 1e-9):
                ctx.warn(f"Level '{name}' is above the useful height of {fmt_sig(h * 1000)} mm.")
        out["levels"] = rows
        text += "; " + ", ".join(f"{r['name']} {fmt_sig(r['volume'] * 1000)} L" for r in rows)
    if p.get("swing") is not None:
        swing = need(p, "swing", "volume")
        out["level_drop"] = swing / area
        text += f"; the cylinders move the level by {fmt_sig(swing / area * 1000)} mm"
        if rows:
            key = p.get("nominal", rows[0]["name"])
            start = next((r for r in rows if r["name"] == key), None)
            if start is None:
                raise _bad("params.nominal: the name of one of the levels.", _TANK)
            low = start["height"] - swing / area
            out["level_after"] = low
            text += f", from {start['name']} down to {fmt_sig(low * 1000)} mm"
            if low <= rows[-1]["height"] and rows[-1] is not start:
                ctx.warn(
                    f"With all the rods out the level goes to '{rows[-1]['name']}' or below: a larger tank."
                )
    if p.get("pump_flow") is not None:
        flow = _flow(p, "pump_flow")
        oil = area * h
        if rows:
            key = p.get("nominal", rows[0]["name"])
            oil = next((r["volume"] for r in rows if r["name"] == key), oil)
        times = oil / (flow * 60)
        out |= {"rest_time": oil / flow, "times_flow": times}
        text += f"; the oil is {fmt_sig(times, 3)} times the flow of a minute"
        if times < 5:
            ctx.warn(
                "Usual rule: oil for 5-6 times what the pumps suck in a minute (some sources 3-5), so that it can lose air and "
                f"heat before it goes round again. For 5 times: {fmt_sig(flow * 300 * 1000, 4)} L."
            )
    ctx.units = {
        "base_area": "m2",
        "outer_surface": "m2",
        "volume": "m3",
        "level_drop": "m",
        "level_after": "m",
        "rest_time": "s",
    }
    ctx.formula = "V = (B - 2 s - free_side)(P - 2 s - free_side) h; drop = swing / area"
    ctx.formatted = text + "."
    ctx.warn(
        "height without the feet; partitions and parts inside the tank are not taken away. In levels: height in m, volume and "
        "below_previous in m3."
    )
    return out


@op("pilot_flow", ("volume", "time", "valves"))
def _pilot(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = from_text(p.get("volume"))
    if isinstance(raw, int | float) and not isinstance(raw, bool) and raw > 0.05:
        raise _bad(
            f'params.volume = {raw:g} without a unit is in m3: write [{raw:g}, "cm3"].',
            f'{{"volume": [{raw:g}, "cm3"]}}',
        )
    v = need(p, "volume", "volume") * _count(p, "valves", 1)
    q = v / need(p, "time", "time")
    ctx.units = {"volume": "m3", "flow": "m3/s"}
    ctx.formula = "Q = n V / t"
    ctx.formatted = (
        f"{fmt_sig(v * 1e6)} cm3 of pilot oil: {fmt_sig(q / _LPM)} L/min while they shift."
    )
    ctx.warn(
        "The pilot volume of a valve is in its data sheet; a two-position spool can need twice that of a three-position one."
    )
    return {"volume": v, "flow": q}


@op("terminal_strip", ("devices", "pitch", "spare"))
def _strip(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("devices")
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 200
        or any(not isinstance(r, list) or not 3 <= len(r) <= 5 for r in raw)
    ):
        raise _bad(
            "params.devices: [[name, quantity, wires, shields, earths], ...]; shields and earths may be left out.",
            '{"devices": [["solenoid", 7, 2], ["pressure transducer", 3, 4, 1]]}',
        )
    pitch = _length(p, "pitch", 0.1) if p.get("pitch") is not None else 0.0051
    spare = _opt(p, "spare", None, 0.0)
    rows, total = [], 0
    for r in raw:
        count, *each = (_count({"v": v}, "v", lo=0) for v in r[1:])
        n = count * sum(each)
        total += n
        rows.append({"name": str(r[0]), "terminals": n, "length": n * pitch})
    every = math.ceil(total * (1 + spare) - 1e-9)
    ctx.units = {"length": "m"}
    ctx.formula = "terminals = quantity (wires + shields + earths); length = terminals x pitch"
    ctx.formatted = (
        f"{every} terminals"
        + (f" with {fmt_sig(100 * spare)} % spare" if spare else "")
        + f": {fmt_sig(every * pitch * 1000)} mm of rail, without end plates and stops."
    )
    return {"devices": rows, "terminals": every, "length": every * pitch}
