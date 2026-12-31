"""eng_calc: piston engines, level 46 (D160).

Power from the mean effective pressure and from the air drawn in; pressure in the cylinder degree by degree with a
single zone, the heat release of Wiebe and the heat to the walls with the correlation of Woschni; torque of the crank
from the gas and from the inertia of the reciprocating parts; first and second order shaking forces; harmonic cam and
flow through the valve; tuned lengths of the pipes; mixture and exhaust gas of a fuel CxHyOz.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, integer, need, qty, temperature
from .eng_design import number, op, sentence, share
from .eng_llm import _bad, _opt


def _geometry(p: dict[str, Any]) -> tuple[float, float, float, float]:
    """Bore, crank radius, rod length, displacement of a cylinder."""
    b, s = need(p, "bore", "length"), need(p, "stroke", "length")
    rod = number(p, "rod", "length", 1.8 * s)
    if rod <= s / 2:
        raise _bad("params.rod must be longer than half the stroke.")
    return b, s / 2, rod, math.pi / 4 * b * b * s


def _rev(p: dict[str, Any]) -> float:
    return need(p, "n", "angular_velocity") / (2 * math.pi)


def _slider(a: np.ndarray, r: float, rod: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Distance of the piston from the top, its first and second derivative with the crank angle."""
    q = np.sqrt(rod * rod - (r * np.sin(a)) ** 2)
    x = r * (1 - np.cos(a)) + rod - q
    d1 = r * np.sin(a) + r * r * np.sin(a) * np.cos(a) / q
    d2 = r * np.cos(a) + r * r * (np.cos(2 * a) / q + (r * np.sin(a) * np.cos(a)) ** 2 / q**3)
    return x, d1, d2


@op(
    "engine_power",
    (
        "bore",
        "stroke",
        "cylinders",
        "n",
        "strokes",
        "bmep",
        "power",
        "torque",
        "volumetric_efficiency",
        "air_density",
        "afr",
        "lhv",
        "brake_efficiency",
        "compression_ratio",
    ),
)
def _power(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    _, r, _, v1 = _geometry(p)
    z, n = integer({"cylinders": p.get("cylinders", 1)}, "cylinders"), _rev(p)
    turns = integer({"strokes": p.get("strokes", 4)}, "strokes") / 2
    if turns not in (1, 2):
        raise _bad("params.strokes is 2 or 4.")
    vd = v1 * z
    out: dict[str, Any] = {
        "displacement": vd,
        "displacement_cm3": vd * 1e6,
        "piston_speed": 4 * r * n,
    }
    parts = [f"displacement {fmt_sig(vd * 1e6)} cm3, mean piston speed {fmt_sig(4 * r * n)} m/s"]
    if p.get("compression_ratio") is not None:
        cr = need(p, "compression_ratio", None)
        if cr <= 1:
            raise _bad("params.compression_ratio is above 1.")
        out["chamber_volume"] = v1 / (cr - 1)
        parts.append(
            f"combustion chamber {fmt_sig(out['chamber_volume'] * 1e6)} cm3 for each cylinder"
        )
    pw = None
    if p.get("power") is not None:
        pw = need(p, "power", "power")
    elif p.get("torque") is not None:
        pw = need(p, "torque", "torque") * 2 * math.pi * n
    elif p.get("bmep") is not None:
        pw = need(p, "bmep", "pressure") * vd * n / turns
    if p.get("volumetric_efficiency") is not None:
        ve = need(p, "volumetric_efficiency", None)
        air = ve * number(p, "air_density", "density", 1.184) * vd * n / turns
        fuel = air / number(p, "afr", None, 14.7)
        heat = fuel * number(p, "lhv", "specific_energy", 43e6)
        out |= {"air_flow": air, "fuel_flow": fuel}
        if pw is None:
            pw = heat * share(p, "brake_efficiency", 0.25)
        else:
            out["brake_efficiency"] = pw / heat
        out["specific_consumption"] = fuel / pw * 3.6e9  # kg/J -> g/kWh
        parts.append(
            f"air {fmt_sig(air * 3600)} kg/h, fuel {fmt_sig(fuel * 3600)} kg/h, "
            f"{fmt_sig(out['specific_consumption'], 4)} g/kWh"
        )
    if pw is None:
        raise _bad("Give bmep, power, torque or volumetric_efficiency.")
    out |= {
        "power": pw,
        "torque": pw / (2 * math.pi * n),
        "bmep": pw * turns / (vd * n),
        "power_per_litre": pw / vd / 1e6,
    }
    parts.insert(
        1,
        (
            f"power {fmt_sig(pw / 1e3)} kW ({fmt_sig(pw / 735.49875)} metric hp), torque "
            f"{fmt_sig(out['torque'])} N m, mean effective pressure {fmt_sig(out['bmep'] / 1e5)} bar"
        ),
    )
    ctx.units = {
        "displacement": "m3",
        "displacement_cm3": "cm3",
        "chamber_volume": "m3",
        "piston_speed": "m/s",
        "air_flow": "kg/s",
        "fuel_flow": "kg/s",
        "power": "W",
        "torque": "N*m",
        "bmep": "Pa",
        "specific_consumption": "g/kWh",
        "power_per_litre": "kW/L",
    }
    ctx.formula = (
        "P = bmep Vd n / k (k = 2 turns a cycle in a 4-stroke, 1 in a 2-stroke); air = ve rho Vd n / k, "
        "fuel = air / AFR, P = fuel LHV efficiency"
    )
    ctx.formatted = sentence(parts)
    if out["piston_speed"] > 20:
        ctx.warn("Mean piston speed above 20 m/s: racing engines only.")
    return out


@op(
    "cylinder_pressure",
    (
        "bore",
        "stroke",
        "rod",
        "compression_ratio",
        "n",
        "p_intake",
        "T_intake",
        "afr",
        "lhv",
        "combustion_efficiency",
        "ignition_deg",
        "duration_deg",
        "wiebe_a",
        "wiebe_m",
        "gamma",
        "gas_constant",
        "T_wall",
        "heat_loss",
        "points",
    ),
)
def _pressure(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b, r, rod, vd = _geometry(p)
    cr, n = need(p, "compression_ratio", None), _rev(p)
    if cr <= 1:
        raise _bad("params.compression_ratio is above 1.")
    p1 = number(p, "p_intake", "pressure", 95e3)
    t1 = temperature(p, "T_intake", need=False) or 330.0
    tw = temperature(p, "T_wall", need=False) or 450.0
    g, gas = number(p, "gamma", None, 1.32), number(p, "gas_constant", "specific_heat", 287.0)
    if g <= 1:
        raise _bad("params.gamma is above 1.")
    vc = vd / (cr - 1)
    area = math.pi / 4 * b * b
    mass = p1 * (vd + vc) / (gas * t1)
    afr = number(p, "afr", None, 14.7)
    heat = (
        mass
        / (1 + afr)
        * number(p, "lhv", "specific_energy", 43e6)
        * share(p, "combustion_efficiency", 0.9)
    )
    start = qty(p, "ignition_deg", None, positive=False, default=-20.0) or 0.0
    span = number(p, "duration_deg", None, 50.0)
    wa, wm = number(p, "wiebe_a", None, 5.0), number(p, "wiebe_m", None, 2.0)
    if not -180 < start < 180 or start + span > 180:
        raise _bad("The combustion must lie between -180 and 180 degrees from the top dead centre.")
    lose = choice(p, "heat_loss", ("yes", "no"), "yes") == "yes"
    up = 4 * r * n
    steps = 3600
    h = 2 * math.pi / steps
    ang = -math.pi + h / 2 * np.arange(2 * steps + 1)
    x, d1, _ = _slider(ang, r, rod)
    vol, dv = vc + area * x, area * d1
    c = np.clip((np.degrees(ang) - start) / span, 0, 1)
    dq = np.where(
        (c > 0) & (c < 1),
        heat * wa * (wm + 1) * c**wm * np.exp(-wa * c ** (wm + 1)) / math.radians(span),
        0.0,
    )
    wall = 2 * area + math.pi * b * x
    motored = p1 * ((vd + vc) / vol) ** g

    def slope(k: int, pr: float) -> tuple[float, float]:
        out_heat = 0.0
        if lose:
            t = pr * vol[k] / (mass * gas)
            w = 2.28 * up + (
                3.24e-3 * vd * t1 / (p1 * (vd + vc)) * max(pr - motored[k], 0.0)
                if np.degrees(ang[k]) > start
                else 0.0
            )
            hc = 3.26 * b**-0.2 * (pr / 1000) ** 0.8 * t**-0.55 * w**0.8
            out_heat = hc * wall[k] * (t - tw) / (2 * math.pi * n)
        return ((g - 1) * (dq[k] - out_heat) - g * pr * dv[k]) / vol[k], out_heat

    pr = np.empty(steps + 1)
    pr[0] = p1
    lost = 0.0
    for i in range(steps):
        k = 2 * i
        k1, q1 = slope(k, pr[i])
        k2, _ = slope(k + 1, pr[i] + h / 2 * k1)
        k3, _ = slope(k + 1, pr[i] + h / 2 * k2)
        k4, q4 = slope(k + 2, pr[i] + h * k3)
        pr[i + 1] = pr[i] + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        lost += h * (q1 + q4) / 2
    deg, vv = np.degrees(ang[::2]), vol[::2]
    work = float(np.sum((pr[1:] + pr[:-1]) / 2 * np.diff(vv)))
    top = int(np.argmax(pr))
    temp = pr * vv / (mass * gas)
    every = steps // max(2, min(integer({"points": p.get("points", 36)}, "points"), 360))
    out = {
        "peak_pressure": float(pr[top]),
        "peak_angle_deg": float(deg[top]),
        "peak_temperature": float(temp.max()),
        "indicated_work": work,
        "imep": work / vd,
        "indicated_efficiency": work / (heat / share(p, "combustion_efficiency", 0.9)),
        "heat_released": heat,
        "heat_to_walls": lost,
        "curve": [[round(float(deg[i]), 3), float(pr[i])] for i in range(0, steps + 1, every)],
    }
    ctx.units = {
        "peak_pressure": "Pa",
        "peak_temperature": "K",
        "indicated_work": "J",
        "imep": "Pa",
        "heat_released": "J",
        "heat_to_walls": "J",
    }
    ctx.formula = (
        "dp/da = ((g - 1)(dQ/da - dQ_wall/da) - g p dV/da) / V; heat release of Wiebe x = 1 - exp(-a "
        "c^(m+1)); walls with Woschni; compression and expansion strokes, one zone"
    )
    ctx.formatted = (
        f"Peak {fmt_sig(out['peak_pressure'] / 1e5, 4)} bar at {fmt_sig(out['peak_angle_deg'], 3)} deg "
        f"after top dead centre, indicated mean pressure {fmt_sig(out['imep'] / 1e5, 4)} bar, indicated "
        f"efficiency {fmt_sig(100 * out['indicated_efficiency'], 4)} %, {fmt_sig(100 * lost / heat, 3)} "
        "% of the heat to the walls."
    )
    ctx.warn(
        "Closed cycle: pumping and friction are not included, so the brake mean pressure is lower. The "
        "model does not see knock. The result depends on the assumed combustion: calibrate it with a "
        "measured pressure."
    )
    return out


@op(
    "crank_torque",
    (
        "bore",
        "stroke",
        "rod",
        "n",
        "reciprocating_mass",
        "curve",
        "p_crankcase",
        "cylinders",
        "firing_angles",
        "speed_fluctuation",
    ),
)
def _torque(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b, r, rod, _ = _geometry(p)
    w = 2 * math.pi * _rev(p)
    m = _opt(p, "reciprocating_mass", "mass", 0.0)
    raw = p.get("curve")
    if (
        not isinstance(raw, list)
        or len(raw) < 3
        or not all(isinstance(q, list) and len(q) == 2 for q in raw)
    ):
        raise _bad(
            "params.curve: [[crank angle in degrees from the firing top dead centre, pressure in Pa], ...], "
            "as the curve of cylinder_pressure."
        )
    pts = sorted(
        (need({"a": a}, "a", None, positive=False), need({"p": v}, "p", "pressure", positive=False))
        for a, v in raw
    )
    outside = number(p, "p_crankcase", "pressure", 101325.0)
    deg = np.arange(0.0, 720.0, 0.5)
    a = np.radians(deg)
    _, d1, d2 = _slider(a, r, rod)
    here = (deg + 360) % 720 - 360
    gas = (
        np.interp(here, [q[0] for q in pts], [q[1] for q in pts], left=outside, right=outside)
        - outside
    )
    fg, fi = gas * math.pi / 4 * b * b, -m * w * w * d2
    one = (fg + fi) * d1
    z = integer({"cylinders": p.get("cylinders", 1)}, "cylinders")
    fire = p.get("firing_angles") or [720.0 * i / z for i in range(z)]
    if not isinstance(fire, list) or len(fire) != z:
        raise _bad("params.firing_angles: one angle in degrees for each cylinder.")
    ext_d, ext_t = np.concatenate([deg, [720.0]]), np.concatenate([one, one[:1]])
    total = np.zeros_like(one)
    for f0 in fire:
        total += np.interp((deg - need({"f": f0}, "f", None, positive=False)) % 720, ext_d, ext_t)
    mean = float(total.mean())
    step = math.radians(0.5)
    energy = np.cumsum(total - mean) * step
    swing = float(energy.max() - energy.min())
    out: dict[str, Any] = {
        "mean_torque": mean,
        "max_torque": float(total.max()),
        "min_torque": float(total.min()),
        "energy_swing": swing,
        "max_gas_force": float(fg.max()),
        "max_inertia_force": float(np.abs(fi).max()),
        "max_rod_force": float(np.max(np.abs(fg + fi) / np.sqrt(1 - (r / rod * np.sin(a)) ** 2))),
        "torque": [[float(deg[i]), float(total[i])] for i in range(0, len(deg), 40)],
    }
    text = (
        f"Mean torque {fmt_sig(mean)} N m, from {fmt_sig(out['min_torque'])} to "
        f"{fmt_sig(out['max_torque'])} N m; energy swing {fmt_sig(swing)} J; largest rod force "
        f"{fmt_sig(out['max_rod_force'])} N"
    )
    if p.get("speed_fluctuation") is not None:
        cs = need(p, "speed_fluctuation", None)
        out["flywheel_inertia"] = swing / (cs * w * w)
        text += f"; flywheel {fmt_sig(out['flywheel_inertia'])} kg m2 for a fluctuation of {fmt_sig(100 * cs, 3)} %"
    ctx.units = (
        {k: "N*m" for k in ("mean_torque", "max_torque", "min_torque")}
        | {k: "N" for k in ("max_gas_force", "max_inertia_force", "max_rod_force")}
        | {"energy_swing": "J", "flywheel_inertia": "kg*m2"}
    )
    ctx.formula = "T = (F_gas - m w^2 x'') x' over 720 degrees; J = dE / (Cs w^2)"
    ctx.formatted = text + "."
    ctx.warn(
        "Reciprocating mass = piston, pin, rings and about a third of the rod. No friction; outside the "
        "curve the pressure is that of the crankcase. A 2-stroke fires every 360 degrees: give it as "
        "two cylinders at 0 and 360."
    )
    return out


@op(
    "engine_balance",
    (
        "stroke",
        "rod",
        "n",
        "reciprocating_mass",
        "crank_angles",
        "cylinder_spacing",
        "balance_share",
    ),
)
def _balance(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    s, w, m = (
        need(p, "stroke", "length"),
        2 * math.pi * _rev(p),
        need(p, "reciprocating_mass", "mass"),
    )
    r = s / 2
    lam = r / number(p, "rod", "length", 1.8 * s)
    raw = p.get("crank_angles", [0])
    if not isinstance(raw, list) or not 1 <= len(raw) <= 24:
        raise _bad("params.crank_angles: the angle of each crank in degrees, as [0, 180, 180, 0].")
    ang = [math.radians(need({"a": v}, "a", None, positive=False)) for v in raw]
    f = m * r * w * w
    gap = _opt(p, "cylinder_spacing", "length", 0.0)
    z = [gap * (i - (len(ang) - 1) / 2) for i in range(len(ang))]

    def total(k: int, arms: list[float]) -> float:
        return math.hypot(
            math.fsum(a * math.cos(k * q) for a, q in zip(arms, ang, strict=True)),
            math.fsum(a * math.sin(k * q) for a, q in zip(arms, ang, strict=True)),
        )

    ones = [1.0] * len(ang)
    out: dict[str, Any] = {
        "first_order_force": f * total(1, ones),
        "second_order_force": f * lam * total(2, ones),
        "first_order_couple": f * total(1, z),
        "second_order_couple": f * lam * total(2, z),
    }
    for k in out:
        if out[k] < 1e-9 * f:
            out[k] = 0.0
    text = (
        f"First order: {fmt_sig(out['first_order_force'])} N, second order: "
        f"{fmt_sig(out['second_order_force'])} N; couples {fmt_sig(out['first_order_couple'])} and "
        f"{fmt_sig(out['second_order_couple'])} N m"
    )
    if p.get("balance_share") is not None:
        b = need(p, "balance_share", None)
        out["counterweight"] = b * m * r
        out |= {
            "along_cylinder": abs(1 - b) * out["first_order_force"],
            "across_cylinder": b * out["first_order_force"],
        }
        text += (
            f"; with {fmt_sig(100 * b, 3)} % balanced on the crank: {fmt_sig(out['along_cylinder'])} N along "
            f"and {fmt_sig(out['across_cylinder'])} N across"
        )
    ctx.units = {
        "first_order_force": "N",
        "second_order_force": "N",
        "first_order_couple": "N*m",
        "second_order_couple": "N*m",
        "counterweight": "kg*m",
        "along_cylinder": "N",
        "across_cylinder": "N",
    }
    ctx.formula = (
        "F1 = m r w^2 |sum(e^(i a))|, F2 = (r/l) m r w^2 |sum(e^(2 i a))|; couples with the distance "
        "from the middle; in-line cylinders"
    )
    ctx.formatted = text + "."
    return out


@op(
    "valve_train",
    (
        "lift",
        "duration_deg",
        "n",
        "valve_diameter",
        "seat_deg",
        "stem_diameter",
        "moving_mass",
        "spring_rate",
        "spring_preload",
        "flow_coefficient",
        "bore",
        "stroke",
        "open_btdc",
        "close_abdc",
        "exhaust_open_bbdc",
        "exhaust_close_atdc",
    ),
)
def _valve(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    lift, n = need(p, "lift", "length"), _rev(p)
    dur = qty(p, "duration_deg", None, need=False)
    timing = [qty(p, k, None, need=False, positive=False) for k in ("open_btdc", "close_abdc")]
    if dur is None:
        if None in timing:
            raise _bad("Give duration_deg (in crank degrees), or open_btdc and close_abdc.")
        dur = 180 + (timing[0] or 0.0) + (timing[1] or 0.0)
    cam = math.radians(dur) / 2  # the camshaft turns at half speed
    wc = math.pi * n
    # cycloidal-like lift: y = L sin^2(pi t / T), smooth at both ends
    k = 2 * math.pi / cam
    acc = lift / 2 * (k * wc) ** 2
    out: dict[str, Any] = {
        "duration_deg": dur,
        "open_time": dur / 360 / n,
        "max_velocity": lift / 2 * k * wc,
        "max_acceleration": acc,
    }
    parts = [
        (
            f"open for {fmt_sig(dur, 4)} crank degrees, {fmt_sig(out['open_time'] * 1e3)} ms; largest "
            f"acceleration {fmt_sig(acc)} m/s2"
        )
    ]
    ex = [
        qty(p, x, None, need=False, positive=False)
        for x in ("exhaust_open_bbdc", "exhaust_close_atdc")
    ]
    if timing[0] is not None and ex[1] is not None:
        out["overlap_deg"] = timing[0] + ex[1]
        parts.append(f"overlap {fmt_sig(out['overlap_deg'], 4)} deg")
    if p.get("moving_mass") is not None:
        out["spring_force_needed"] = need(p, "moving_mass", "mass") * acc
        parts.append(f"the spring must give {fmt_sig(out['spring_force_needed'])} N at full lift")
        if p.get("spring_rate") is not None:
            have = (
                _opt(p, "spring_preload", "force", 0.0) + need(p, "spring_rate", "stiffness") * lift
            )
            out |= {
                "spring_force": have,
                "float_rpm": n * 60 * math.sqrt(have / out["spring_force_needed"]),
            }
            parts.append(
                f"it gives {fmt_sig(have)} N: the valve floats from {fmt_sig(out['float_rpm'])} rpm"
            )
    if p.get("valve_diameter") is not None:
        d, seat = (
            need(p, "valve_diameter", "length"),
            math.radians(number(p, "seat_deg", None, 45.0)),
        )
        stem = _opt(p, "stem_diameter", "length", 0.0)
        port = math.pi / 4 * (d * d - stem * stem)
        t = np.linspace(0, 1, 2001)
        y = lift * np.sin(math.pi * t) ** 2
        curtain = np.minimum(math.pi * d * y * math.cos(seat), port)
        out |= {
            "curtain_area": float(curtain.max()),
            "mean_area": float(np.trapezoid(curtain, t)),
            "lift_over_diameter": lift / d,
        }
        parts.append(
            f"largest passage {fmt_sig(out['curtain_area'] * 1e6)} mm2, mean {fmt_sig(out['mean_area'] * 1e6)} mm2"
        )
        if p.get("bore") is not None:
            b, s = need(p, "bore", "length"), need(p, "stroke", "length")
            mach = (b / d) ** 2 * 2 * s * n / (share(p, "flow_coefficient", 0.4) * 343.0)
            out["inlet_mach_index"] = mach
            parts.append(f"inlet Mach index {fmt_sig(mach, 3)}")
            if mach > 0.6:
                ctx.warn(
                    "Inlet Mach index above 0.6: the filling falls, a larger valve or fewer rpm."
                )
    ctx.units = {
        "open_time": "s",
        "max_velocity": "m/s",
        "max_acceleration": "m/s2",
        "spring_force_needed": "N",
        "spring_force": "N",
        "curtain_area": "m2",
        "mean_area": "m2",
    }
    ctx.formula = (
        "lift y = L sin^2(pi t / T); a_max = (L/2)(2 pi / T)^2; passage = min(pi d y cos(seat), port); "
        "Mach index Z = (B/d)^2 mean piston speed / (C a)"
    )
    ctx.formatted = sentence(parts)
    ctx.warn("Regular lift law, single valve; a real cam with a flat top has higher accelerations.")
    return out


@op(
    "pipe_tuning",
    (
        "kind",
        "n",
        "exhaust_open_deg",
        "harmonic",
        "gas_temperature",
        "gamma",
        "length",
        "volume",
        "area",
        "delta_deg",
    ),
)
def _tuning(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", ("exhaust", "intake_wave", "intake_helmholtz"))
    n = qty(p, "n", "angular_velocity", need=False)
    t = temperature(p, "gas_temperature", need=False) or (800.0 if kind == "exhaust" else 310.0)
    a = math.sqrt(number(p, "gamma", None, 1.33 if kind == "exhaust" else 1.4) * 287 * t)
    out: dict[str, Any] = {"sound_speed": a}
    if kind == "intake_helmholtz":
        f = (
            a
            / (2 * math.pi)
            * math.sqrt(
                need(p, "area", "area")
                / (need(p, "length", "length") * need(p, "volume", "volume"))
            )
        )
        out |= {"frequency": f, "tuned_rpm": f * 60 / 2.1}
        ctx.formula = (
            "Helmholtz f = a/(2 pi) sqrt(A / (L V)), V = half the displacement plus the chamber; tuned when "
            "f is 2.1 times the speed (Engelman)"
        )
        ctx.formatted = (
            f"Resonance {fmt_sig(f)} Hz: tuned at about {fmt_sig(out['tuned_rpm'])} rpm."
        )
    else:
        turn = (
            need(p, "delta_deg", None)
            if p.get("delta_deg") is not None
            else number(p, "exhaust_open_deg", None, 60.0) + 180
            if kind == "exhaust"
            else 90.0
        )
        h = number(p, "harmonic", None, 1.0)
        # the wave goes and comes back, h times, while the crank turns by this angle
        if n is not None:
            out["length"] = a * math.radians(turn) / n / (2 * h)
            ctx.formatted = (
                f"Pipe of {fmt_sig(out['length'] * 1e3)} mm (sound at {fmt_sig(a)} m/s, wave back after "
                f"{fmt_sig(turn, 4)} crank degrees)."
            )
        else:
            out["tuned_rpm"] = (
                a * math.radians(turn) / (2 * h * need(p, "length", "length")) * 30 / math.pi
            )
            ctx.formatted = f"Tuned at {fmt_sig(out['tuned_rpm'])} rpm."
        ctx.formula = (
            "2 h L = a t, t = angle / w, a = sqrt(gamma R T); exhaust angle: from its opening to the top "
            "dead centre of the overlap"
        )
    ctx.units = {"sound_speed": "m/s", "length": "m", "frequency": "Hz"}
    ctx.warn(
        "A starting length, from the valve: bends, cones and the real gas temperature move it. Test "
        "with pipes of different length."
    )
    return out


@op(
    "fuel_mixture",
    ("C", "H", "O", "lambda", "lhv", "dry_o2", "exhaust_temperature", "ambient", "p"),
)
def _mixture(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    c, h, o = _opt(p, "C", None, 0.0), _opt(p, "H", None, 0.0), _opt(p, "O", None, 0.0)
    need_o2 = c + h / 4 - o / 2
    if need_o2 <= 0:
        raise _bad(
            "params: atoms of C, H and O in the fuel (methane C 1, H 4; petrol about C 8, H 15)."
        )
    ratio = 79.05 / 20.95
    mf = 12.011 * c + 1.008 * h + 15.999 * o
    afr = need_o2 * (31.998 + ratio * 28.15) / mf  # nitrogen with the argon of the air
    lam = number(p, "lambda", None, 1.0)
    if p.get("dry_o2") is not None:
        x = need(p, "dry_o2", None)
        dry = c + ratio * need_o2
        lam = 1 + x * dry / (need_o2 * (1 - x * (1 + ratio)))
        if x >= 1 / (1 + ratio):
            raise _bad("params.dry_o2 is a share below that of the air (0.05 for 5 %).")
    out: dict[str, Any] = {
        "stoichiometric_afr": afr,
        "lambda": lam,
        "afr": afr * lam,
        "fuel_air_ratio": 1 / (afr * lam),
    }
    text = (
        f"Stoichiometric air/fuel {fmt_sig(afr, 4)} kg/kg; lambda {fmt_sig(lam, 4)}: "
        f"{fmt_sig(afr * lam, 4)} kg of air for 1 kg of fuel"
    )
    if lam >= 1:
        n2, o2 = ratio * need_o2 * lam, need_o2 * (lam - 1)
        dry = c + n2 + o2
        out |= {
            "dry_co2": c / dry,
            "dry_o2": o2 / dry,
            "water_per_kg_fuel": h / 2 * 18.015 / mf,
            "co2_per_kg_fuel": c * 44.009 / mf,
        }
        text += (
            f"; dry gas {fmt_sig(100 * c / dry, 4)} % CO2, {fmt_sig(100 * o2 / dry, 4)} % O2; "
            f"{fmt_sig(out['co2_per_kg_fuel'], 4)} kg of CO2 for 1 kg of fuel"
        )
        if p.get("exhaust_temperature") is not None:
            t = (temperature(p, "exhaust_temperature") or 0.0) - (
                temperature(p, "ambient", need=False) or 293.15
            )
            loss = (1 + afr * lam) * 1080 * t / need(p, "lhv", "specific_energy")
            out |= {"flue_loss": loss, "combustion_efficiency": 1 - loss}
            text += f"; flue loss {fmt_sig(100 * loss, 4)} %"
            # D185: water that condenses when the gas leaves below its dew point
            wet = (h / 2) / (dry + h / 2)
            leave = (temperature(p, "exhaust_temperature") or 0.0) - 273.15
            share_p = wet * number(p, "p", "pressure", 101325.0)
            x = math.log(share_p / 611.2)
            dew = 243.12 * x / (17.62 - x)
            out["dew_point"] = dew
            hhv = need(p, "lhv", "specific_energy") + out["water_per_kg_fuel"] * 2.442e6
            taken = 0.0
            if leave < dew:
                press = 611.2 * math.exp(17.62 * leave / (243.12 + leave))
                kept = dry * press / (number(p, "p", "pressure", 101325.0) - press) * 18.015 / mf
                taken = max(0.0, out["water_per_kg_fuel"] - kept)
                out["condensate_per_kg_fuel"] = taken
                text += f"; {fmt_sig(taken, 3)} kg of water condense for 1 kg of fuel"
                ctx.warn("The condensate is acid: stainless steel or plastic flue, and a drain.")
            out["efficiency_lhv"] = 1 - loss + taken * 2.442e6 / need(p, "lhv", "specific_energy")
            out["efficiency_hhv"] = out["efficiency_lhv"] * need(p, "lhv", "specific_energy") / hhv
            text += (
                f"; dew point {fmt_sig(dew, 3)} C, efficiency {fmt_sig(100 * out['efficiency_lhv'], 4)} % on the "
                f"lower heating value"
            )
            ctx.units = {"flue_loss": "1", "dew_point": "C"}
    else:
        ctx.warn("Rich mixture: carbon monoxide forms; the exhaust gas is not computed.")
    ctx.formula = (
        "O2 = C + H/4 - O/2 for each molecule, air = O2 (1 + 79.05/20.95); lambda = air / "
        "stoichiometric air; flue loss (1 + AFR) 1.08 kJ/(kg K) dT / LHV"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Carbon monoxide kills without a smell: burners and flues are installed and checked by qualified people."
    )
    return out
