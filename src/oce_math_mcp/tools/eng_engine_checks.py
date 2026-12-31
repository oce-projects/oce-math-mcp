"""eng_calc: checks of a whole piston engine, drawer piston_engines (D180): do the parts fit, knock, torsion of the shaft, oil.

Clearances from the exact slider-crank; knock integral of Livengood and Wu with the ignition delay of Douaud and Eyzat
(SAE 780080), tau = 17.68 (ON / 100)^3.402 p^-1.7 exp(3800 / T) in ms and atm, as in Heywood, Internal Combustion
Engine Fundamentals, chapter 9; free torsional vibration of discs on a shaft (eigenvalues); oil flow of a bearing with
a central groove, as in Shigley, chapter 12.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need, qty, temperature
from .eng_design import number, op, sentence, share
from .eng_engines import _rev, _slider  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt

_ATM = 101325.0


def _mm(x: float, digits: int = 3) -> str:
    return f"{fmt_sig(x * 1e3, digits)} mm"


def _lift(theta: np.ndarray, opens: float, closes: float, top: float) -> np.ndarray:
    """Lift L sin^2 between two crank angles (deg from the top dead centre of the overlap)."""
    t = np.clip((theta - opens) / (closes - opens), 0, 1)
    return top * np.sin(math.pi * t) ** 2


@op(
    "engine_layout",
    (
        "bore",
        "stroke",
        "rod",
        "compression_height",
        "deck_height",
        "gasket",
        "skirt_below_pin",
        "counterweight_radius",
        "chamber_volume",
        "gasket_bore",
        "piston_volume",
        "intake_lift",
        "open_btdc",
        "close_abdc",
        "exhaust_lift",
        "exhaust_open_bbdc",
        "exhaust_close_atdc",
        "valve_angle_deg",
        "valve_recess",
        "pocket",
        "clearance_min",
    ),
)
def _layout(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    bore, r, rod = (
        need(p, "bore", "length"),
        need(p, "stroke", "length") / 2,
        need(p, "rod", "length"),
    )
    if rod <= r:
        raise _bad("params.rod must be longer than half the stroke.")
    height, deck = need(p, "compression_height", "length"), need(p, "deck_height", "length")
    gasket = _opt(p, "gasket", "length", 0.0)
    least = number(p, "clearance_min", "length", 1e-3)
    below = deck - (r + rod + height)  # positive: the piston stops below the deck
    out: dict[str, Any] = {
        "deck_clearance": below,
        "squish": below + gasket,
        "rod_ratio": rod / (2 * r),
        "rod_angle_max_deg": math.degrees(math.asin(r / rod)),
        "deck_height_suggested": r + rod + height + max(0.0, least - gasket),
    }
    text = [
        f"at the top the piston is {_mm(abs(below))} {'below' if below >= 0 else 'above'} the deck, "
        f"{_mm(out['squish'])} from the head"
    ]
    faults = []
    if out["squish"] < least:
        faults.append("the piston comes too close to the head")
    if p.get("skirt_below_pin") is not None:
        gap = (
            rod
            - r
            - need(p, "skirt_below_pin", "length")
            - need(p, "counterweight_radius", "length")
        )
        out["skirt_counterweight"] = gap
        text.append(f"at the bottom the skirt is {_mm(gap)} from the counterweights")
        if gap < 2 * least:
            faults.append(
                "the skirt meets the counterweights: longer rod, shorter skirt or smaller counterweights"
            )
    swept = math.pi / 4 * bore**2 * 2 * r
    if p.get("chamber_volume") is not None:
        g = number(p, "gasket_bore", "length", bore)
        dome = qty(p, "piston_volume", "volume", need=False, positive=False) or 0.0
        dead = (
            need(p, "chamber_volume", "volume")
            + math.pi / 4 * (g * g * gasket + bore**2 * below)
            - dome
        )
        if dead <= 0:
            raise _bad(
                "No volume is left at the top dead centre: check chamber_volume and piston_volume."
            )
        out |= {"clearance_volume": dead, "compression_ratio": (swept + dead) / dead}
        text.append(f"compression ratio {fmt_sig(out['compression_ratio'], 4)}")
    angle = math.radians(_opt(p, "valve_angle_deg", None, 0.0))
    room = out["squish"] + _opt(p, "valve_recess", "length", 0.0) + _opt(p, "pocket", "length", 0.0)
    theta = np.linspace(-180, 180, 7201)
    depth, _, _ = _slider(np.radians(theta), r, rod)
    for name, lift, first, second in (
        ("intake", "intake_lift", ("open_btdc", -1.0, 0.0), ("close_abdc", 1.0, 180.0)),
        (
            "exhaust",
            "exhaust_lift",
            ("exhaust_open_bbdc", -1.0, -180.0),
            ("exhaust_close_atdc", 1.0, 0.0),
        ),
    ):
        if p.get(lift) is None:
            continue
        a, b = (s * need(p, k, None, positive=False) + base for k, s, base in (first, second))
        gap = room + depth - _lift(theta, a, b, need(p, lift, "length")) * math.cos(angle)
        i = int(np.argmin(gap))
        out |= {f"{name}_clearance": float(gap[i]), f"{name}_clearance_deg": float(theta[i])}
        text.append(
            f"{name} valve {_mm(float(gap[i]))} from the piston at {fmt_sig(float(theta[i]), 3)} deg"
        )
        if gap[i] < least:
            faults.append(
                f"the {name} valve touches or nearly touches the piston: deeper pocket, less lift or less overlap"
            )
    out["ok"] = not faults
    out["faults"] = faults
    ctx.units = {
        k: "m3" if k == "clearance_volume" else "deg" if k.endswith("_deg") else "m"
        for k in out
        if k not in ("rod_ratio", "compression_ratio", "ok", "faults")
    }
    ctx.formula = (
        "deck clearance = deck height - (stroke / 2 + rod + compression height); skirt = rod - stroke / 2 - skirt - "
        "counterweight; "
        "valve = squish + pockets + piston depth(angle) - lift(angle) cos(angle of the valve)"
    )
    ctx.formatted = sentence(
        [*text, "the parts fit" if not faults else "the parts do not fit: " + ", ".join(faults)]
    )
    ctx.warn(
        "Cold and rigid parts: at speed the rod stretches and the valve can float. Usual clearances: 1 mm to the head, "
        "1.5 mm intake, "
        "2 mm exhaust valve; prove them with clay on the first engine turned by hand."
    )
    return out


@op(
    "knock_margin",
    (
        "curve",
        "octane",
        "n",
        "T_intake",
        "gamma",
        "ignition_deg",
        "duration_deg",
    ),
)
def _knock(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("curve")
    if (
        not isinstance(raw, list)
        or len(raw) < 20
        or any(not isinstance(r, list) or len(r) != 2 or not all(isinstance(x, int | float) for x in r) for r in raw)
    ):  # fmt: skip
        raise _bad(
            "params.curve: at least 20 rows [crank deg, pressure in Pa], the curve of cylinder_pressure with points 120."
        )
    pts = sorted((float(a), float(b)) for a, b in raw)
    ang, pr = np.array([x[0] for x in pts]), np.array([x[1] for x in pts])
    if np.any(pr <= 0) or np.any(np.diff(ang) <= 0):
        raise _bad("params.curve: pressures above 0 and every angle once.")
    octane, n = need(p, "octane", None), _rev(p)
    if octane > 130:
        raise _bad("params.octane: research octane number, 95 or 98 for petrol, at most 130.")
    t1 = temperature(p, "T_intake", need=False) or 330.0
    g = number(p, "gamma", None, 1.32)
    if g <= 1:
        raise _bad("params.gamma is above 1.")
    start = qty(p, "ignition_deg", None, positive=False, default=-20.0) or 0.0
    # with the usual Wiebe law (a = 5, m = 2) 90 % is burnt at 77 % of the duration: after it no gas is left to knock
    end = start + 0.7722 * number(p, "duration_deg", None, 50.0)
    if not ang[0] < end <= ang[-1]:
        raise _bad("The end of the combustion is outside the curve.")
    x = np.linspace(ang[0], end, 4001)
    press = np.exp(np.interp(x, ang, np.log(pr)))
    temp = t1 * (press / pr[0]) ** ((g - 1) / g)
    delay = 17.68e-3 * (octane / 100) ** 3.402 * (press / _ATM) ** -1.7 * np.exp(3800 / temp)
    rate = 1 / (delay * 360 * n)
    total = np.concatenate([[0.0], np.cumsum((rate[1:] + rate[:-1]) / 2 * np.diff(x))])
    value = float(total[-1])
    knocks = value >= 1
    out: dict[str, Any] = {
        "knock_integral": value,
        "knocks": knocks,
        "octane_needed": octane * value ** (1 / 3.402),
        "end_gas_temperature": float(temp.max()),
        "knock_deg": float(np.interp(1, total, x)) if knocks else None,
    }
    ctx.units = {"end_gas_temperature": "K", "knock_deg": "deg"}
    ctx.formula = (
        "integral of dt / tau up to 90 % burnt; tau = 17.68 ms (ON / 100)^3.402 (p / atm)^-1.7 exp(3800 / "
        "T), T = T1 (p / p1)^((g - 1) / g); knock at 1"
    )
    ctx.formatted = sentence(
        [
            f"knock integral {fmt_sig(value, 3)}, {'it knocks' if knocks else 'no knock'} with octane {fmt_sig(octane, 3)}",
            f"octane needed about {fmt_sig(out['octane_needed'], 3)}",
        ]
    )
    if 0.7 < value < 1:
        ctx.warn(
            "Little margin: hot spots, deposits and a warm day are enough. Lower the compression or the advance."
        )
    ctx.warn(
        "Petrol and similar fuels only, not hydrogen or methane. An estimate: the first engine starts rich, with "
        "little advance, and "
        "someone listens for knock."
    )
    return out


def _list(p: dict[str, Any], key: str, kind: str) -> list[float]:
    raw = p.get(key)
    if not isinstance(raw, list) or not raw or any(isinstance(x, str) for x in raw):
        raise _bad(f"params.{key} is a list, one value for each part.")
    return [need({key: x}, key, kind) for x in raw]


@op(
    "torsional_vibration",
    ("inertias", "stiffness", "d", "L", "G", "n_min", "n_max", "strokes", "orders", "margin"),
)
def _torsional(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    j = _list(p, "inertias", "mass_moment")
    if not 2 <= len(j) <= 40:
        raise _bad("params.inertias: from 2 to 40 discs along the shaft.")
    if p.get("stiffness") is not None:
        k = _list(p, "stiffness", "torque")
    else:
        d, le = _list(p, "d", "length"), _list(p, "L", "length")
        if len(d) != len(le):
            raise _bad("params.d and params.L: one value for each piece of shaft.")
        shear = number(p, "G", "pressure", 8e10)
        k = [shear * math.pi * a**4 / 32 / b for a, b in zip(d, le, strict=True)]
    if len(k) != len(j) - 1:
        raise _bad(f"{len(j)} discs need {len(j) - 1} pieces of shaft between them, not {len(k)}.")
    m = np.zeros((len(j), len(j)))
    for i, s in enumerate(k):
        m[i : i + 2, i : i + 2] += s * np.array([[1.0, -1.0], [-1.0, 1.0]])
    root = 1 / np.sqrt(np.array(j))
    w2, vec = np.linalg.eigh(root[:, None] * m * root[None, :])
    freq = [math.sqrt(max(float(x), 0.0)) / (2 * math.pi) for x in w2[1:]]
    shapes = []
    for c in range(1, len(j)):
        v = vec[:, c] * root
        v = v / v[int(np.argmax(np.abs(v)))]
        shapes.append([round(float(x), 6) + 0.0 for x in v])
    out: dict[str, Any] = {"frequencies": freq, "shapes": shapes, "stiffness": k}
    text = [f"natural frequencies {', '.join(fmt_sig(f, 4) for f in freq[:4])} Hz"]
    if p.get("n_max") is not None:
        top = need(p, "n_max", "angular_velocity") * 30 / math.pi
        low = (_opt(p, "n_min", "angular_velocity", 0.0)) * 30 / math.pi
        margin = share(p, "margin", 0.15)
        half = 0.5 if choice(p, "strokes", ("4", "2"), "4") == "4" else 1.0
        orders = [half * i for i in range(1, _count(p, "orders", 12) + 1)]
        crit = sorted(
            [60 * f / o, o, i + 1]
            for i, f in enumerate(freq)
            for o in orders
            if low * (1 - margin) <= 60 * f / o <= top * (1 + margin)
        )  # fmt: skip
        out |= {"critical_speeds": crit, "ok": not crit}
        text.append(
            "critical speeds in the range: "
            + ", ".join(f"{fmt_sig(c[0], 4)} rpm (order {c[1]:g})" for c in crit[:5])
            if crit
            else "no critical speed in the range"
        )
    ctx.units = {"frequencies": "Hz", "stiffness": "N*m/rad"}
    if "critical_speeds" in out:
        ctx.units["critical_speeds"] = "[rpm, order, mode]"
    ctx.formula = "K v = w^2 J v, k = G pi d^4 / (32 L); critical speed = 60 f / order; a four-stroke engine has the half orders"
    ctx.formatted = sentence(text)
    ctx.warn(
        "Without damping, discs rigid. Only strong orders matter (for one cylinder all the low ones): find the stress "
        "with a measurement or a damper."
    )
    return out


@op(
    "engine_oil",
    (
        "power",
        "efficiency",
        "oil_share",
        "T_rise",
        "rho",
        "cp",
        "n",
        "pump_ratio",
        "pump_efficiency",
        "margin",
        "bearings",
        "d",
        "land",
        "clearance",
        "pressure",
        "mu",
        "eccentricity",
    ),
)
def _oil(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    power, eta = need(p, "power", "power"), share(p, "efficiency", 0.28)
    part = share(p, "oil_share", 0.06)
    rise = number(p, "T_rise", None, 25.0)
    rho, cp = number(p, "rho", "density", 850.0), number(p, "cp", "specific_heat", 2100.0)
    heat = power / eta * part
    cooling = heat / (rho * cp * rise)
    out: dict[str, Any] = {"oil_heat": heat, "flow_cooling": cooling}
    flow = cooling
    if p.get("bearings") is not None:
        d, land = need(p, "d", "length"), need(p, "land", "length")
        c, press = need(p, "clearance", "length") / 2, number(p, "pressure", "pressure", 3e5)
        ecc = _opt(p, "eccentricity", None, 0.6)
        if ecc >= 1:
            raise _bad("params.eccentricity is below 1.")
        each = (
            math.pi
            * press
            * (d / 2)
            * c**3
            / (3 * need(p, "mu", "dynamic_viscosity") * land)
            * (1 + 1.5 * ecc**2)
        )
        out |= {"flow_each_bearing": each, "flow_bearings": each * _count(p, "bearings", 1)}
        flow = max(flow, out["flow_bearings"])
        if c * 2 / d > 2e-3 or c * 2 / d < 5e-4:
            ctx.warn("Usual clearance on the diameter: 0.7 to 1.5 thousandths of the diameter.")
    pump = flow * number(p, "margin", None, 1.5)
    turns = _rev(p) * number(p, "pump_ratio", None, 1.0)
    out |= {
        "flow": flow,
        "pump_flow": pump,
        "pump_displacement": pump / (turns * share(p, "pump_efficiency", 0.8)),
        "oil_volume": pump * 20,
    }
    ctx.units = {
        k: "W" if k == "oil_heat" else "m3" if k in ("pump_displacement", "oil_volume") else "m3/s"
        for k in out
    }
    ctx.formula = (
        "heat = power / efficiency x share; flow = heat / (rho cp dT); bearing with a central groove: pi p r c^3 (1 + "
        "1.5 e^2) / (3 mu "
        "l), l = one land, c = radial clearance; oil turning every 20 s"
    )
    ctx.formatted = sentence(
        [
            f"the oil carries {fmt_sig(heat, 3)} W",
            f"pump of {fmt_sig(pump * 6e4, 3)} L/min, {fmt_sig(out['pump_displacement'] * 1e6, 3)} cm3 a turn",
            f"about {fmt_sig(out['oil_volume'] * 1e3, 3)} L of oil",
        ]
    )
    ctx.warn(
        "oil_share 0.04 to 0.08 of the heat of the fuel, more with jets under the pistons. Size the pump at the lowest "
        "speed with hot, "
        "thin oil, and add a relief valve. Splash lubrication does not need a pump."
    )
    return out
