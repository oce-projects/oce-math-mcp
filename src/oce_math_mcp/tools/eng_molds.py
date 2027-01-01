"""eng_calc: injection moulds from the part to the press (D204): part rules, air vents, runners and gates, cooling channels,
plates and side walls, ejector pins, press.

Typical ranges of the plastics are in data/molding_plastics.json with their sources; viscosity, heat and strength at the
temperature of ejection are of the grade and are asked.
"""

from __future__ import annotations

import json
import math
from functools import cache
from pathlib import Path
from typing import Any

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, need
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_systems import _water  # pyright: ignore[reportPrivateUsage]
from .eng_workshop import _capillary  # pyright: ignore[reportPrivateUsage]

_R_AIR = 287.05


@cache
def plastics() -> dict[str, dict[str, Any]]:
    path = Path(__file__).resolve().parents[1] / "data" / "molding_plastics.json"
    return json.loads(path.read_text(encoding="utf-8"))["plastics"]


def _plastic(p: dict[str, Any], what: str, why: str) -> tuple[str, Any]:
    """Row of params.plastic, and the field asked for."""
    rows = plastics()
    raw = p.get("plastic")
    if raw is None:
        raise _bad(f"{why}, or params.plastic: {', '.join(rows)}.", '{"plastic": "ABS"}')
    names = {k.lower().replace(" ", "").replace("-", ""): k for k in rows}
    key = names.get(str(raw).lower().replace(" ", "").replace("-", ""))
    if key is None:
        raise _bad(f"params.plastic: one of {', '.join(rows)}. For another one: {why}.")
    if what and what not in rows[key]:
        raise _bad(f"{key} has no typical {what.split('_')[0]} here: {why}.")
    return key, rows[key].get(what)


def _up(x: float, step: float) -> float:
    return step * math.ceil(x / step - 1e-9)


# ------------------------------------------------------------------ the part


@op(
    "molded_part",
    ("plastic", "wall", "height", "size", "rib", "fillet", "screw_d", "texture_depth", "draft_deg"),
)
def _part(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    name, _ = _plastic(p, "", "the sheet of the plastic has wall, shrinkage and temperatures")
    row = plastics()[name]
    s = need(p, "wall", "length")
    out: dict[str, Any] = {"plastic": name}
    words = []
    for key, field, scale in (
        ("wall_range", "wall_mm", 1e-3),
        ("shrinkage_range", "shrinkage", 1.0),
        ("cavity_pressure_range", "cavity_MPa", 1e6),
        ("melt_range", "melt_C", 1.0),
        ("mold_range", "mold_C", 1.0),
    ):
        if field in row:
            out[key] = [x * scale for x in row[field]]
    fine = True
    if "wall_range" in out:
        fine = out["wall_range"][0] - 1e-9 <= s <= out["wall_range"][1] + 1e-9
        low, high = (fmt_sig(x * 1e3, 3) for x in out["wall_range"])
        words.append(
            f"wall {fmt_sig(s * 1e3, 3)} mm, usual {low} to {high} mm for {name}: "
            f"{'good' if fine else 'OUT of the range'}"
        )
    rib = _opt(p, "rib", "length", 0.5 * s)
    r = _opt(p, "fillet", "length", 0.25 * rib)
    # largest circle inside the joint of the rib: it touches the other face of the wall and the two fillets
    a, b = rib / 2 + r, s + r
    circle = max(s, (a * a + b * b - r * r) / (b + r))
    out |= {
        "rib_thickness": rib,
        "rib_height_max": 3 * rib,
        "rib_spacing_min": 4 * rib,
        "rib_fillet": r,
        "joint_circle": circle,
        "joint_cooling_ratio": (circle / s) ** 2,
        "boss_wall_max": 0.6 * s,
    }
    good = rib <= 0.6 * s + 1e-12
    fine &= good
    words.append(
        f"ribs {fmt_sig(rib * 1e3, 3)} mm thick, at most {fmt_sig(out['rib_height_max'] * 1e3, 3)} mm high, "
        f"{fmt_sig(out['rib_spacing_min'] * 1e3, 3)} mm apart or more; the joint cools "
        f"{fmt_sig(100 * (out['joint_cooling_ratio'] - 1), 2)} % "
        f"later than the wall{'' if good else ': SINK MARKS, keep the rib within 0.6 of the wall'}"
    )
    if p.get("screw_d") is not None:
        out["boss_d"] = 2 * need(p, "screw_d", "length")
        words.append(
            f"boss {fmt_sig(out['boss_d'] * 1e3, 3)} mm outside, tied to the wall with ribs"
        )
    need_deg = 1.0 + 1.5 * _opt(p, "texture_depth", "length", 0.0) / 0.0254e-3
    out["draft_min_deg"] = need_deg
    words.append(f"draft {fmt_sig(need_deg, 3)} degrees or more")
    if p.get("draft_deg") is not None:
        tilt = need(p, "draft_deg", None)
        if not tilt < 45:
            raise _bad("params.draft_deg: degrees for each side, usually 1 to 5.")
        fine &= tilt >= need_deg
        words[-1] += f": {fmt_sig(tilt, 3)} is {'good' if tilt >= need_deg else 'NOT enough'}"
    else:
        tilt = need_deg
    if p.get("height") is not None:
        out["draft_growth"] = 2 * need(p, "height", "length") * math.tan(math.radians(tilt))
        words.append(f"the far end is {fmt_sig(out['draft_growth'] * 1e3, 3)} mm wider")
    if p.get("size") is not None and "shrinkage" in row:
        size = need(p, "size", "length")
        out["cavity_range"] = [size / (1 - x) for x in row["shrinkage"]]
        out["size_spread"] = out["cavity_range"][1] - out["cavity_range"][0]
        words.append(
            f"cavity {' to '.join(fmt_sig(x * 1e3, 6) for x in out['cavity_range'])} mm: the sheet of the grade decides"
        )
    out["ok"] = fine
    _set(
        ctx,
        out,
        {
            "wall_range rib_thickness rib_height_max rib_spacing_min rib_fillet joint_circle boss_wall_max": "m",
            "boss_d draft_growth": "m",
            "cavity_range size_spread": "m",
            "cavity_pressure_range": "Pa",
            "melt_range mold_range": "degC",
            "draft_min_deg": "deg",
        },
    )
    ctx.formula = (
        "circle D of the joint: (t/2 + r)^2 + (s + r - D/2)^2 = (r + D/2)^2; "
        "cooling as its square; draft 1 + 1.5 a 0.025 mm of texture"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Typical ranges for a first design, from public guides of mould makers: the sheet of the grade comes "
        "first. One wall all over, corners "
        "round (0.5 of the wall inside, 1.5 outside), no undercut across the opening."
    )
    return out


# ------------------------------------------------------------------ vents


def _slot(w: float, h: float, land: float, p1: float, p2: float, t: float) -> float:
    """Air through a slot, m3/s at the pressure p1: viscous (isothermal) or sonic, the smaller."""
    mu = 1.716e-5 * (t / 273.15) ** 1.5 * (273.15 + 110.4) / (t + 110.4)
    thick = w * h**3 * (p1 * p1 - p2 * p2) / (24 * mu * land * p1)
    x = max(p2 / p1, (2 / 2.4) ** 3.5)
    fast = w * h * math.sqrt(2 * 1.4 / 0.4 * _R_AIR * t * (x ** (2 / 1.4) - x ** (2.4 / 1.4)))
    return min(thick, fast)


@op(
    "mold_vents",
    (
        "volume",
        "time",
        "perimeter",
        "plastic",
        "depth",
        "width",
        "land",
        "overpressure",
        "T_mold",
        "pins",
        "pin_d",
        "pin_clearance",
        "pin_land",
    ),
)
def _vents(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    flow = need(p, "volume", "volume") / need(p, "time", "time")
    edge = need(p, "perimeter", "length")
    words = []
    if p.get("depth") is not None:
        h = need(p, "depth", "length")
        limit = (
            _plastic(p, "vent_mm", "give depth")[1][1] * 1e-3
            if p.get("plastic") is not None
            else None
        )
    else:
        _, (low, high) = _plastic(p, "vent_mm", "give depth")
        h, limit = low * 1e-3, high * 1e-3
    w, land = _opt(p, "width", "length", 6.35e-3), _opt(p, "land", "length", 2e-3)
    over = _opt(p, "overpressure", "pressure", 20e3)
    if not 1e3 <= over <= 2e6 or not 1e-6 <= h <= 2e-4 or w >= edge:
        raise _bad(
            "params: overpressure 1 kPa to 2 MPa, depth 0.001 to 0.2 mm, width below the perimeter."
        )
    t = celsius(p, "T_mold", 50.0) + 273.15
    each = _slot(w, h, land, 101_325 + over, 101_325, t)
    through_pins = 0.0
    if p.get("pins") is not None:
        gap = need(p, "pin_clearance", "length") / 2
        through_pins = _count(p, "pins", 200) * _slot(
            math.pi * need(p, "pin_d", "length"),
            gap,
            _opt(p, "pin_land", "length", 3e-3),
            101_325 + over,
            101_325,
            t,
        )
    by_flow = max(0.0, flow - through_pins) / each
    by_edge = edge / 76e-3
    count = max(1, math.ceil(max(by_flow, by_edge) - 1e-9))
    full = count * w >= 0.5 * edge
    out: dict[str, Any] = {
        "vents": count,
        "depth": h,
        "width": w,
        "land": land,
        "relief_depth": max(10 * h, 0.5e-3),
        "spacing": edge / count,
        "air_flow": flow,
        "flow_per_vent": each,
        "vented_share": min(1.0, count * w / edge),
        "ok": not full and (limit is None or h <= limit + 1e-12),
    }
    words.append(
        f"{count} vents {fmt_sig(w * 1e3, 3)} mm wide and {fmt_sig(h * 1e3, 3)} mm deep, "
        f"{fmt_sig(land * 1e3, 3)} mm long, one every "
        f"{fmt_sig(edge / count * 1e3, 3)} mm; then a channel {fmt_sig(out['relief_depth'] * 1e3, 3)} mm deep "
        "to the outside"
    )
    if through_pins:
        out["pin_flow"] = through_pins
        words.append(
            f"the ejector pins let out {fmt_sig(100 * min(1, through_pins / flow), 3)} % of the air"
        )
    if limit is not None and h > limit + 1e-12:
        words.append(f"TOO DEEP: flash above {fmt_sig(limit * 1e3, 3)} mm")
    if full:
        words.append(
            "they take more than half of the edge: a continuous vent, a porous insert or a slower filling"
        )
    _set(
        ctx,
        out,
        {
            "depth width land relief_depth spacing": "m",
            "air_flow flow_per_vent pin_flow": "m3/s",
        },
    )
    ctx.formula = (
        "Q = w h^3 (p1^2 - p2^2)/(24 mu L p1), at most the flow of a nozzle; "
        "one every 76 mm at least; relief 10 h, 0.5 mm or more"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Put them where the melt arrives last, at weld lines and at the bottom of ribs and bosses (a pin or "
        "an insert there). Start with the "
        "shallow depth: steel is easy to take off. 20 kPa of overpressure is a choice of this calculation."
    )
    return out


# ------------------------------------------------------------------ runners and gates


@op(
    "mold_runners",
    (
        *(
            "cavities",
            "volume",
            "time",
            "K",
            "n",
            "levels",
            "pressure",
            "density",
            "d_min",
            "step",
            "wall",
            "gate",
            "gate_share",
            "gate_land",
        ),
        *("shear_max", "paths", "d_ref"),
    ),
)
def _runners(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    k, n = need(p, "K", None), need(p, "n", None)
    if not 0.1 <= n <= 1:
        raise _bad(
            "params.n, the exponent of the melt, is 0.2 to 0.5 for most plastics, at most 1."
        )
    step = _opt(p, "step", "length", 0.5e-3)
    out: dict[str, Any] = {}
    words = []
    if p.get("paths") is not None:
        raw = p["paths"]
        if (
            not isinstance(raw, list)
            or not 2 <= len(raw) <= 40
            or not all(isinstance(x, dict) for x in raw)
        ):
            raise _bad(
                "params.paths: 2 to 40 of {length, volume}, one for each cavity.",
                '{"paths": [{"length": 0.05, "volume": 1e-5}]}',
            )
        ell = [need(x, "length", "length") for x in raw]
        vol = [need(x, "volume", "volume") for x in raw]
        time, ref = need(p, "time", "time"), need(p, "d_ref", "length")
        q = [v / time for v in vol]
        drops = [_capillary(a, ref / 2, b, k, n)[0] for a, b in zip(q, ell, strict=True)]
        worst = max(drops)
        sizes = [ref * (x / worst) ** (1 / (3 * n + 1)) for x in drops]
        out |= {"diameters": sizes, "drop": worst, "unbalance": worst / min(drops)}
        words.append(
            "diameters for equal filling "
            + ", ".join(fmt_sig(x * 1e3, 3) for x in sizes)
            + f" mm, {fmt_sig(worst / 1e6, 3)} MPa each; "
            f"with one diameter the pressures differ {fmt_sig(out['unbalance'], 3)} times"
        )
        _set(ctx, out, {"diameters": "m", "drop": "Pa"})
        ctx.formula = (
            "dp = 2 K L/r ((3n + 1)/n Q/(pi r^3))^n equal in every path: d ~ (L Q^n)^(1/(3n + 1))"
        )
        ctx.formatted = sentence(words)
        ctx.warn(
            "Balanced at one speed and one temperature: a layout with equal lengths stays balanced always, prefer it."
        )
        return out
    cavities = _count(p, "cavities", 256) if p.get("cavities") is not None else 1
    volume, time = need(p, "volume", "volume"), need(p, "time", "time")
    raw = p.get("levels")
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 8
        or not all(isinstance(x, dict) for x in raw)
    ):
        raise _bad(
            "params.levels: from the sprue to the gates, {branches, length}: branches is in how many the melt "
            "parts there.",
            '{"levels": [{"branches": 2, "length": [60, "mm"]}, {"branches": 2, "length": [30, "mm"]}]}',
        )
    parts = [_count(x, "branches", 64) for x in raw]
    ell = [need(x, "length", "length") for x in raw]
    if math.prod(parts) != cavities:
        raise _bad(
            f"params.levels: the branches give {math.prod(parts)} gates, cavities are {cavities}."
        )
    goal = need(p, "pressure", "pressure")
    # same shear rate everywhere: each branch is narrower by the cube root of the parting
    rows, many = [], 1
    for b, length in zip(parts, ell, strict=True):
        many *= b
        rows.append((many, length, many ** (-1 / 3)))
    total = cavities * volume / time
    at_one = sum(_capillary(total / m, x * 0.5e-3, length, k, n)[0] for m, length, x in rows)
    d0 = 1e-3 * (at_one / goal) ** (1 / (3 * n + 1))
    low = _opt(p, "d_min", "length", 3e-3)
    levels = []
    drop = waste = 0.0
    for m, length, x in rows:
        d = max(low, _up(d0 * x, step))
        dp, rate = _capillary(total / m, d / 2, length, k, n)
        drop += dp
        waste += m * length * math.pi * d * d / 4
        levels.append({"runners": m, "d": d, "length": length, "drop": dp, "shear_rate": rate})
    out |= {
        "levels": levels,
        "runner_drop": drop,
        "runner_volume": waste,
        "waste_share": waste / (waste + cavities * volume),
    }
    words.append(
        "runners "
        + ", ".join(f"{r['runners']} of {fmt_sig(r['d'] * 1e3, 3)} mm" for r in levels)
        + f": {fmt_sig(drop / 1e6, 3)} MPa, {fmt_sig(100 * out['waste_share'], 3)} % of the shot is runner"
    )
    if p.get("density") is not None:
        out["runner_mass"] = waste * need(p, "density", "density")
    if p.get("gate") is not None:
        kind = choice(p, "gate", ("edge", "tunnel", "pin"))
        wall = need(p, "wall", "length")
        if kind == "pin":
            part, limits = _opt(p, "gate_share", None, 0.5), (0.0, 1.0)
        else:
            part = _opt(p, "gate_share", None, 0.5)
            limits = (0.25, 0.75) if kind == "edge" else (0.3, 0.75)
        if not limits[0] <= part <= limits[1] or not part:
            raise _bad(
                f"params.gate_share: thickness of the gate over the wall, {limits[0]} to {limits[1]} for this gate."
            )
        each, land = volume / time, _opt(p, "gate_land", "length", 0.75e-3)
        cap = number(p, "shear_max", None, math.inf)
        if kind == "edge":
            h = part * wall
            w = max(2 * h, (4 * n + 2) / n * each / (cap * h * h))
            rate = (4 * n + 2) / n * each / (w * h * h)
            loss = 2 * k * rate**n * land / h
            out |= {"gate_thickness": h, "gate_width": w}
            fine = w <= 10 * h
            size = f"{fmt_sig(w * 1e3, 3)} x {fmt_sig(h * 1e3, 3)} mm"
        else:
            d = part * wall
            loss, rate = _capillary(each, d / 2, land, k, n)
            out["gate_d"] = d
            fine = rate <= cap and (kind == "tunnel" or 0.2e-3 <= d <= 1.5e-3)
            size = f"{fmt_sig(d * 1e3, 3)} mm"
        out |= {"gate_shear_rate": rate, "gate_drop": loss, "ok": fine}
        words.append(
            f"{kind} gate {size}, {fmt_sig(rate, 3)} 1/s and {fmt_sig(loss / 1e6, 3)} MPa"
            + ("" if fine else ": TOO SMALL for this flow, more gates or a slower filling")
        )
        if cap == math.inf:
            ctx.warn(
                "shear_max, 1/s, from the sheet of the plastic, checks that the gate does not burn it."
            )
    _set(
        ctx,
        out,
        {
            "runner_drop gate_drop": "Pa",
            "runner_volume": "m3",
            "runner_mass": "kg",
            "gate_thickness gate_width gate_d": "m",
            "gate_shear_rate": "1/s",
        },
    )
    ctx.formula = (
        "dp = 2 K L/r ((3n + 1)/n Q/(pi r^3))^n; each parting in N: d / N^(1/3), same shear rate"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Equal lengths to every cavity. levels: d, length and drop in SI. The runner has to freeze after the "
        "gate: not thinner than the wall of "
        "the part. K (Pa s^n) and n at the temperature of the melt. A cold slug well at every parting, as "
        "long as 1.5 d."
    )
    return out


# ------------------------------------------------------------------ cooling


@op(
    "mold_cooling",
    (
        *(
            "power",
            "area",
            "channel_d",
            "pitch",
            "depth",
            "k_mold",
            "T_water",
            "flow",
            "circuits",
            "rise_max",
            "Re_min",
            "T_wall_max",
        ),
        "spread_max",
    ),
)
def _cooling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    power, area = need(p, "power", "power"), need(p, "area", "area")
    d = need(p, "channel_d", "length")
    pitch, deep = _opt(p, "pitch", "length", 3 * d), _opt(p, "depth", "length", 2.5 * d)
    if pitch <= d or deep <= 0.6 * d:
        raise _bad(
            "params: pitch above the diameter; depth, from the cavity to the axis of the channel, above 0.6 of it."
        )
    k, t = need(p, "k_mold", "thermal_conductivity"), celsius(p, "T_water")
    if not 0 < t < 95:
        raise _bad(
            "params.T_water: 1 to 95 C; above it is pressurized water or oil, out of this calculation."
        )
    rho, mu, kw, cp = _water(t)
    circuits = _count(p, "circuits", 40) if p.get("circuits") is not None else 1
    length = area / pitch / circuits
    rise, goal = _opt(p, "rise_max", None, 3.0), _opt(p, "Re_min", None, 10_000.0)
    by_re = goal * math.pi * d * mu / (4 * rho)
    by_heat = power / circuits / (rho * cp * rise)
    flow = need(p, "flow", "flow_rate") if p.get("flow") is not None else max(by_re, by_heat)
    v = flow / (math.pi * d * d / 4)
    re, pr = rho * v * d / mu, mu * cp / kw
    if re < 4000:
        friction, nu = 64 / re, 3.66
        ctx.warn(
            "Flow not turbulent: the water takes away little heat. More flow, or circuits in series."
        )
        friction = friction if re < 2300 else 0.04
    else:
        friction = (0.79 * math.log(re) - 1.64) ** -2
        nu = (
            friction
            / 8
            * (re - 1000)
            * pr
            / (1 + 12.7 * math.sqrt(friction / 8) * (pr ** (2 / 3) - 1))
        )
    h = nu * kw / d
    warm = power / circuits / (rho * cp * flow)
    flux = power / area
    film = flux * pitch / (math.pi * d * h)
    # row of sinks below a face with an even heat flux, no heat behind them; the heat comes from one side, so the sink of a round
    # channel sits above its axis by pi r^2/s
    a = 2 * math.pi / pitch
    unit = flux * pitch / (2 * math.pi * k)
    sink = deep - math.pi * (d / 2) ** 2 / pitch
    at_hole = -flux * deep / k + unit / 2 * (
        2 * math.log(a * d / 2) + math.log(2 * (math.cosh(a * (deep + sink)) - 1))
    )
    face = [unit * math.log(2 * (math.cosh(a * sink) - c)) - at_hole for c in (1.0, -1.0)]
    mean = unit * a * sink - at_hole
    surface = t + warm / 2 + film + mean
    spread = face[1] - face[0]
    out: dict[str, Any] = {
        "flow": flow,
        "reynolds": re,
        "water_rise": warm,
        "h": h,
        "T_surface": surface,
        "T_spread": spread,
        "channel_length": length,
        "pressure_drop": friction * length / d * rho * v * v / 2,
        "heat_flux": flux,
    }
    limit, even = (
        _opt(p, "T_wall_max", None, math.inf) if p.get("T_wall_max") is not None else math.inf,
        _opt(p, "spread_max", None, 5.0),
    )
    if p.get("T_wall_max") is not None:
        limit = celsius(p, "T_wall_max")
    out["ok"] = surface <= limit and spread <= even and warm <= rise * 1.0001 and re >= 4000
    words = [
        f"{circuits} circuits of {fmt_sig(length, 3)} m, {fmt_sig(d * 1e3, 3)} mm every "
        f"{fmt_sig(pitch * 1e3, 3)} mm, axis "
        f"{fmt_sig(deep * 1e3, 3)} mm from the cavity",
        f"{fmt_sig(flow * 6e4, 3)} l/min each, Re {fmt_sig(re, 3)}, the water warms by {fmt_sig(warm, 3)} K and loses "
        f"{fmt_sig(out['pressure_drop'] / 1e5, 3)} bar",
        f"cavity at {fmt_sig(surface, 3)} C on average, {fmt_sig(spread, 2)} K between above and beside a channel: "
        + ("good" if out["ok"] else "NOT good"),
    ]
    _set(
        ctx,
        out,
        {
            "flow": "m3/s",
            "water_rise T_spread": "K",
            "T_surface": "degC",
            "h": "W/(m2 K)",
            "channel_length": "m",
            "pressure_drop": "Pa",
            "heat_flux": "W/m2",
        },
    )
    ctx.formula = (
        "row of sinks with its mirror image: T = q s/(2 pi k) ln(2(cosh(2 pi H/s) - cos(2 pi x/s))), "
        "H less pi r^2/s; Gnielinski; f = (0.79 ln Re - 1.64)^-2"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Mean over the cycle, straight channels: bends and couplings add pressure. Usual: axis 2 to 2.5 d "
        "from the cavity, pitch 3 to 5 d. "
        "A core takes half of the heat in less room: baffles, bubblers or a copper alloy. 3 K of rise and 5 "
        "K of spread are choices."
    )
    return out


# ------------------------------------------------------------------ plates


def _beam(
    load: float, span: float, wide: float, e: float, g: float, width: float, t: float
) -> tuple[float, float]:
    """Deflection and bending stress of a simply supported plate strip with the load in the middle part `wide` of the span."""
    i, m = width * t**3 / 12, load * (2 * span - wide) / 8
    bend = load * (8 * span**3 - 4 * span * wide**2 + wide**3) / (384 * e * i)
    return bend + 1.2 * load / (g * width * t) * (span / 4 - wide / 8), m * t / 2 / i


def _side(
    press: float, high: float, long: float, short: float, e: float, g: float, t: float
) -> tuple[float, float]:
    """Side wall of a pocket in one piece with its bottom: a strip fixed below, which also turns the bottom (O'Donnell, doubled),
    and the closed frame of the four walls share the pressure as two springs. Against finite elements on ten pockets the opening
    is 0.96 to 1.6 times."""
    i, z = t**3 / 12, t * t / 6
    foot = press * high**2 / 2
    turn = 16.67 * foot * 0.91 / (math.pi * e * t * t) * high + 0.7 * press * high**2 / (e * t)
    up = press * high**4 / (8 * e * i) + 0.6 * press * high**2 / (g * t) + 2 * turn
    a, b = long + t, short + t
    # the corners of the frame carry at least as much as the middle, whatever the sides
    corner = press * (a**3 + b**3) / (12 * (a + b))
    frame = (
        (5 * press * a**4 / 384 - corner * a * a / 8) / (e * i)
        + 0.15 * press * a * a / (g * t)
        + press * short * long / (4 * e * t)
    )
    move = 1 / (1 / up + 1 / frame)
    return move, max(move / up * foot, move / frame * corner) / z


@op(
    "mold_plates",
    (
        *(
            "pressure",
            "length",
            "width",
            "depth",
            "deflection_max",
            "plastic",
            "E",
            "nu",
            "yield",
            "safety",
            "side_wall",
            "support",
            "span",
        ),
        *(
            "plate_width",
            "pillar_rows",
            "pillars",
            "pillar_d",
            "spacer",
            "clamp_force",
            "contact_area",
            "step",
        ),
    ),
)
def _plates(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    press = need(p, "pressure", "pressure")
    a, b, deep = need(p, "length", "length"), need(p, "width", "length"), need(p, "depth", "length")
    e = need(p, "E", "pressure")
    g = e / (2 * (1 + number(p, "nu", None, 0.3)))
    allowed = need(p, "yield", "pressure") / number(p, "safety", None, 2.0)
    if p.get("deflection_max") is not None:
        limit = need(p, "deflection_max", "length")
    else:
        limit = _plastic(p, "vent_mm", "give deflection_max")[1][0] * 1e-3
    step = _opt(p, "step", "length", 1e-3)
    out: dict[str, Any] = {"deflection_max": limit}
    words, fine = [], True

    def thin(work: Any, key: str, room: float) -> tuple[float, float, float]:
        """The thickness given, or the least one in steps that holds."""
        if p.get(key) is not None:
            t = need(p, key, "length")
            return (t, *work(t))
        for i in range(1, 1001):
            t = i * step
            move, stress = work(t)
            if move <= room and stress <= allowed:
                return t, move, stress
        raise _bad(
            f"No {key} up to {fmt_sig(1e6 * step)} mm holds: pillars, a stiffer steel or a larger deflection_max."
        )

    t, move, stress = thin(
        lambda x: _side(press, deep, max(a, b), min(a, b), e, g, x), "side_wall", limit
    )
    good = move <= limit and stress <= allowed
    fine &= good
    out |= {
        "side_wall": t,
        "side_deflection": move,
        "side_stress": stress,
        "insert_length": a + 2 * t,
        "insert_width": b + 2 * t,
    }
    words.append(
        f"side wall {fmt_sig(t * 1e3, 4)} mm: opens {fmt_sig(move * 1e3, 3)} mm (limit "
        f"{fmt_sig(limit * 1e3, 3)}), {fmt_sig(stress / 1e6, 3)} MPa"
        f"{'' if good else ': NOT enough'}"
    )
    if p.get("span") is not None:
        rows = _count(p, "pillar_rows", 12) if p.get("pillar_rows") is not None else 0
        span = need(p, "span", "length") / (rows + 1)
        across = (
            max(need(p, "plate_width", "length"), 1e-9) if p.get("plate_width") is not None else a
        )
        wide = min(b, span)
        load = press * a * wide
        short = 0.0
        if rows:
            many, d, tall = (
                _count(p, "pillars", 60),
                need(p, "pillar_d", "length"),
                need(p, "spacer", "length"),
            )
            each = press * a * b / many
            out |= {"pillar_force": each, "pillar_stress": each / (math.pi * d * d / 4)}
            short = out["pillar_stress"] * tall / e
            out["pillar_shortening"] = short
            fine &= out["pillar_stress"] <= allowed
            if short >= 0.8 * limit and p.get("support") is None:
                raise _bad(
                    f"The pillars alone shorten {fmt_sig(short * 1e3, 2)} mm of {fmt_sig(limit * 1e3, 3)}: more or thicker ones."
                )
        t, move, stress = thin(
            lambda x: _beam(load, span, wide, e, g, across, x), "support", limit - short
        )
        good = move + short <= limit and stress <= allowed
        fine &= good
        out |= {"support": t, "support_deflection": move + short, "support_stress": stress}
        words.append(
            f"support plate {fmt_sig(t * 1e3, 4)} mm on {fmt_sig(span * 1e3, 4)} mm: bends "
            f"{fmt_sig((move + short) * 1e3, 3)} mm, "
            f"{fmt_sig(stress / 1e6, 3)} MPa{'' if good else ': NOT enough'}"
        )
        if rows:
            words.append(
                f"pillars at {fmt_sig(out['pillar_stress'] / 1e6, 3)} MPa, {fmt_sig(short * 1e3, 2)} mm shorter under "
                "load"
            )
    if p.get("clamp_force") is not None:
        clamp, area = need(p, "clamp_force", "force"), need(p, "contact_area", "area")
        out |= {"contact_pressure": clamp / area, "opening_force": press * a * b}
        out["closed"] = clamp > out["opening_force"]
        fine &= out["closed"] and out["contact_pressure"] <= allowed
        words.append(
            f"parting face pressed at {fmt_sig(out['contact_pressure'] / 1e6, 3)} MPa; the plastic pushes "
            f"{fmt_sig(out['opening_force'] / 1e3, 3)} kN"
            f"{'' if out['closed'] else ': the mould OPENS'}"
        )
    out["ok"] = fine
    _set(
        ctx,
        out,
        {
            "deflection_max side_wall side_deflection insert_length insert_width": "m",
            "support support_deflection pillar_shortening": "m",
            "side_stress support_stress pillar_stress contact_pressure": "Pa",
            "pillar_force opening_force": "N",
        },
    )
    ctx.formula = (
        "side wall: strip fixed below, with the turn of its foot, and frame of the four walls as two springs; "
        "plate: W (8 L^3 - 4 L b^2 + b^3)/(384 E I) + shear"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "On the safe side: strips without the help of their neighbours, spans between pillars without "
        "continuity. Largest cavity pressure, not the "
        "mean. The limit is the depth of the vents: beyond it the mould flashes. Several cavities in one "
        "plate: length and width of all of them."
    )
    return out


# ------------------------------------------------------------------ ejectors


@op(
    "mold_ejectors",
    (
        *(
            "force",
            "pins",
            "pin_d",
            "pin_length",
            "E",
            "yield",
            "strength_hot",
            "wall",
            "safety",
            "cavity_pressure",
            "height",
            "clearance",
        ),
        *("ends", "step"),
    ),
)
def _ejectors(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    force, count = need(p, "force", "force"), _count(p, "pins", 200)
    length, e, fy = (
        need(p, "pin_length", "length"),
        need(p, "E", "pressure"),
        need(p, "yield", "pressure"),
    )
    hot, wall, safe = (
        need(p, "strength_hot", "pressure"),
        need(p, "wall", "length"),
        number(p, "safety", None, 3.0),
    )
    press = _opt(p, "cavity_pressure", "pressure", 0.0)
    factor = {"guided": 0.7, "pinned": 1.0}[choice(p, "ends", ("guided", "pinned"), "guided")]

    def check(d: float) -> dict[str, float]:
        area = math.pi * d * d / 4
        push = force / count
        slender = factor * length / (d / 4)
        edge = math.pi * math.sqrt(2 * e / fy)
        holds = (
            math.pi**2 * e / slender**2 if slender > edge else fy * (1 - (slender / edge) ** 2 / 2)
        )
        return {
            "push": push,
            "contact_pressure": push / area,
            "punching_stress": push / (math.pi * d * wall),
            "buckling_force": holds * area,
            "buckling_safety": holds * area / max(push, press * area),
        }

    def good(r: dict[str, float]) -> bool:
        return (
            r["contact_pressure"] <= hot
            and r["punching_stress"] <= hot / math.sqrt(3)
            and r["buckling_safety"] >= safe
        )

    if p.get("pin_d") is not None:
        d = need(p, "pin_d", "length")
    else:
        step = _opt(p, "step", "length", 0.5e-3)
        d = next((i * step for i in range(2, 101) if good(check(i * step))), 0.0)
        if not d:
            raise _bad("No pin within 100 steps holds: more pins, a sleeve or a stripper plate.")
    found = check(d)
    out: dict[str, Any] = {"pin_d": d, **found, "ok": good(found)}
    words = [
        f"{count} pins of {fmt_sig(d * 1e3, 3)} mm, {fmt_sig(found['push'], 3)} N each: "
        f"{fmt_sig(found['contact_pressure'] / 1e6, 3)} MPa on the "
        f"plastic, {fmt_sig(found['punching_stress'] / 1e6, 3)} MPa of shear in the wall, of "
        f"{fmt_sig(hot / 1e6, 3)} that it bears ({fmt_sig(hot / math.sqrt(3) / 1e6, 3)} in shear)",
        f"buckling safety {fmt_sig(found['buckling_safety'], 3)}: "
        + ("good" if out["ok"] else "NOT good"),
    ]
    if p.get("height") is not None:
        out["stroke"] = need(p, "height", "length") + _opt(p, "clearance", "length", 5e-3)
        words.append(f"stroke {fmt_sig(out['stroke'] * 1e3, 4)} mm")
    _set(
        ctx,
        out,
        {
            "pin_d stroke": "m",
            "push buckling_force": "N",
            "contact_pressure punching_stress": "Pa",
        },
    )
    ctx.formula = (
        "F/(n A) <= strength when hot; F/(n pi d s) <= strength/sqrt 3; "
        "Euler or Johnson with 0.7 L (guided) against the push or p A"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Pins near corners, ribs and bosses, where the part holds, and in balance around its middle. "
        "strength_hot: yield of the plastic at the "
        "temperature of ejection, from its curve; a fifth to a third of the cold one. Choose a diameter of "
        "the catalogue of pins."
    )
    return out


# ------------------------------------------------------------------ press


@op(
    "mold_press",
    (
        *(
            "clamp_force",
            "shot_volume",
            "mold_width",
            "mold_height",
            "mold_thickness",
            "part_height",
            "runner_height",
            "plates",
            "gap",
        ),
        *("presses", "cycle", "clamp_share", "shot_range"),
    ),
)
def _press(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = (
        '{"presses": [{"name": "A", "clamp": [500, "kN"], "shot_volume": [80, "cm3"], "tie_bars": [[370, "mm"], [370, "mm"]], '
        '"mold_thickness": [[200, "mm"], [450, "mm"]], "opening": [400, "mm"]}]}'
    )
    clamp, shot = need(p, "clamp_force", "force"), need(p, "shot_volume", "volume")
    size = sorted(need(p, k, "length") for k in ("mold_width", "mold_height"))
    thick, tall = need(p, "mold_thickness", "length"), need(p, "part_height", "length")
    three = choice(p, "plates", ("two", "three"), "two") == "three"
    runner = _opt(p, "runner_height", "length", 0.0)
    opening = (
        2 * tall + runner + _opt(p, "gap", "length", 50e-3) + (runner + 10e-3 if three else 0.0)
    )
    top = share(p, "clamp_share", 0.9)
    raw_range = p.get("shot_range", [0.2, 0.8])
    if not isinstance(raw_range, list) or len(raw_range) != 2:
        raise _bad("params.shot_range: two shares, [0.2, 0.8].")
    low, high = (need({"shot_range": x}, "shot_range", None) for x in raw_range)
    out: dict[str, Any] = {"opening_needed": opening, "clamp_needed": clamp / top}
    words = [
        f"the press needs {fmt_sig(clamp / top / 1e3, 4)} kN and opens {fmt_sig(opening * 1e3, 4)} mm or more"
    ]
    if p.get("presses") is not None:
        raw = p["presses"]
        if (
            not isinstance(raw, list)
            or not 1 <= len(raw) <= 60
            or not all(isinstance(x, dict) for x in raw)
        ):
            raise _bad("params.presses: 1 to 60 presses from the catalogue.", example)
        rows = []
        for i, x in enumerate(raw, 1):
            unknown = set(x) - {
                "name",
                "clamp",
                "shot_volume",
                "tie_bars",
                "mold_thickness",
                "opening",
                "barrel_volume",
            }
            if unknown:
                raise _bad(f"params.presses {i}: unknown {', '.join(sorted(unknown))}.", example)
            reasons = []
            force, part = need(x, "clamp", "force"), shot / need(x, "shot_volume", "volume")
            if clamp > top * force:
                reasons.append("clamp force")
            if not low <= part <= high:
                reasons.append("shot too small" if part < low else "shot too large")
            if x.get("tie_bars") is not None:
                bars = sorted(need({"tie_bars": v}, "tie_bars", "length") for v in x["tie_bars"])
                # the mould goes down between the bars: its short side is enough in one direction
                if size[0] > bars[-1]:
                    reasons.append("tie bars")
            if x.get("mold_thickness") is not None:
                least, most = (
                    need({"mold_thickness": v}, "mold_thickness", "length")
                    for v in x["mold_thickness"]
                )
                if not least <= thick <= most:
                    reasons.append("mould thickness")
            if x.get("opening") is not None and need(x, "opening", "length") < opening:
                reasons.append("opening")
            row: dict[str, Any] = {
                "name": str(x.get("name", i)),
                "clamp": force,
                "shot_share": part,
                "ok": not reasons,
                "why_not": reasons,
            }
            if x.get("barrel_volume") is not None and p.get("cycle") is not None:
                row["residence_time"] = (
                    need(x, "barrel_volume", "volume") / shot * need(p, "cycle", "time")
                )
            rows.append(row)
        good = [r for r in rows if r["ok"]]
        out |= {"presses": rows, "ok": bool(good)}
        if good:
            best = min(good, key=lambda r: r["clamp"])
            out["press"] = best["name"]
            words.append(
                f"press {best['name']}: {fmt_sig(best['clamp'] / 1e3, 4)} kN, the shot is "
                f"{fmt_sig(100 * best['shot_share'], 3)} % of the largest"
            )
        else:
            words.append(
                "none fits: "
                + "; ".join(f"{r['name']} {', '.join(r['why_not'])}" for r in rows[:5])
            )
    else:
        out["shot_volume_range"] = [shot / high, shot / low]
        words.append(
            f"largest shot between {' and '.join(fmt_sig(v * 1e6, 3) for v in out['shot_volume_range'])} cm3"
        )
    _set(ctx, out, {"opening_needed": "m", "clamp_needed": "N", "shot_volume_range": "m3"})
    ctx.formula = (
        "clamp / 0.9; opening = 2 part + runner + gap, with the plate of the runner in a three-plate mould; "
        "shot 20 to 80 % of the largest"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Shares and gap are usual choices: clamp_share, shot_range, gap. Tie bars, opening and thickness "
        "come from the sheet of the press."
    )
    return out
