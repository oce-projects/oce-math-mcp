"""eng_calc: details of hydraulic machines and of their workshop, level 52 (D168), the last two operations of level 51 and
the ISO tolerances of level 40.

Formulas: Walther (ASTM D341) for the viscosity, log log(nu + 0.7) = A - B log T; thin orifice Q = Cd A sqrt(2 dp / rho);
compression of oil and of the air in it for a pressure intensifier; kinetic energy of the oil against the gas of an
accumulator; heat balance and logarithmic mean of a cooler; shear areas of a thread on the ISO 68-1 profile (FED-STD-H28
with nominal sizes); net section, tear-out and bearing of a lug; momentum in a bend; spiral of a wound strip.
ISO 286-1: data/iso286.json, with the rules of the standard for the holes (delta rule for K to ZC).
"""

from __future__ import annotations

import json
import math
import re
from functools import cache
from importlib import resources
from typing import Any, cast

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, from_text, need
from .eng_design import op, share
from .eng_hydraulics import _LPM, _flow, _length, _lines, _pressure, _rows, _tank_surface
from .eng_llm import _bad, _count, _opt

_ATM = 101325.0

# ---------------------------------------------------------------- oil

# Viscosity at 100 C of a mineral oil of index 100, for the grades of ISO 3448
_GRADES = {"32": 5.4, "46": 6.8, "68": 8.7, "100": 11.4}


@op("oil_viscosity", ("grade", "points", "temperatures", "nu_min", "nu_max", "rho"))
def _viscosity(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if (p.get("grade") is None) == (p.get("points") is None):
        raise _bad(
            "Give grade (an ISO VG) or points, two pairs [temperature C, viscosity cSt] of the data sheet.",
            '{"points": [[40, 46], [100, 6.8]], "temperatures": [10, 50]}',
        )
    if p.get("grade") is not None:
        grade = re.sub(r"[^0-9]", "", str(p["grade"]))
        if grade not in _GRADES:
            raise _bad(f"params.grade: one of {', '.join(_GRADES)}, or give points.")
        pts = [(40.0, float(grade)), (100.0, _GRADES[grade])]
    else:
        raw = p["points"]
        if (
            not isinstance(raw, list)
            or len(raw) != 2
            or any(not isinstance(r, list) or len(r) != 2 for r in raw)
        ):
            raise _bad("params.points: two pairs [temperature C, viscosity cSt].")
        pts = sorted((celsius({"t": a}, "t"), need({"v": b}, "v", None)) for a, b in raw)
    (t1, n1), (t2, n2) = pts
    if t1 == t2 or n2 >= n1:
        raise _bad("The viscosity must fall when the temperature rises.")
    if n2 <= 0.35:
        raise _bad("The equation holds above about 2 cSt.")
    kelvin = 273.15

    def w(nu: float) -> float:
        return math.log10(math.log10(nu + 0.7))

    b = (w(n1) - w(n2)) / (math.log10(t2 + kelvin) - math.log10(t1 + kelvin))
    a = w(n1) + b * math.log10(t1 + kelvin)

    def nu_at(t: float) -> float:
        return 10 ** (10 ** (a - b * math.log10(t + kelvin))) - 0.7

    def t_at(nu: float) -> float:
        return 10 ** ((a - w(nu)) / b) - kelvin

    temps = p.get("temperatures", [0, 20, 40, 60, 80])
    if not isinstance(temps, list):
        temps = [temps]
    if not 1 <= len(temps) <= 100:
        raise _bad("params.temperatures: 1 to 100 temperatures in C.")
    rows = []
    for t in (celsius({"t": x}, "t") for x in temps):
        if not -60 <= t <= 200:
            raise _bad("Temperatures from -60 to 200 C.")
        rows.append([t, nu_at(t)])
    out: dict[str, Any] = {"A": a, "B": b, "table": rows}
    text = ", ".join(f"{fmt_sig(n, 4)} cSt at {fmt_sig(t)} C" for t, n in rows)
    for key, name in (("nu_max", "coldest"), ("nu_min", "hottest")):
        if p.get(key) is None:
            continue
        limit = need(p, key, "kinematic_viscosity") * 1e6
        if limit <= 0.5:
            raise _bad(
                f'params.{key}: write its unit, for example [{limit * 1e-6:g}, "cSt"].'
                if limit > 0
                else f"params.{key} must be > 0."
            )
        out[name] = t_at(limit)
        text += f"; {name} temperature {fmt_sig(out[name], 4)} C for {fmt_sig(limit, 4)} cSt"
    if p.get("rho") is not None:
        rho = need(p, "rho", "density")
        out["dynamic"] = [[t, n * 1e-6 * rho] for t, n in rows]
    ctx.units = {"coldest": "C", "hottest": "C"}
    ctx.formula = "log10 log10(nu + 0.7) = A - B log10 T (T in K), through two points"
    ctx.formatted = text + "."
    ctx.warn(
        "table: [C, cSt]; dynamic: [C, Pa s]. Not below the pour point of the oil. Pumps usually want 10-16 cSt at least, "
        "and 800-1000 cSt at most at the start: see their data sheet."
    )
    return out


@op("orifice_flow", ("Q", "d", "dp", "Cd", "rho", "holes"))
def _orifice(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    given = [k for k in ("Q", "d", "dp") if p.get(k) is not None]
    if len(given) != 2:
        raise _bad(
            "Give two of Q (all the holes), d and dp.", '{"d": [1.2, "mm"], "dp": [290, "bar"]}'
        )
    cd, n = share(p, "Cd", 0.7), _count(p, "holes", 1)
    rho = 860.0 if p.get("rho") is None else need(p, "rho", "density")
    q = _flow(p) / n if "Q" in given else 0.0
    d = _length(p, "d", 0.5) if "d" in given else 0.0
    dp = _pressure(p, "dp") if "dp" in given else 0.0
    if not dp:
        dp = rho / 2 * (q / (cd * math.pi / 4 * d * d)) ** 2
    v = math.sqrt(2 * dp / rho)
    if not d:
        d = math.sqrt(4 * q / (math.pi * cd * v))
    if not q:
        q = cd * math.pi / 4 * d * d * v
    ctx.units = {
        "Q": "m3/s",
        "Q_each": "m3/s",
        "d": "m",
        "dp": "Pa",
        "jet_velocity": "m/s",
        "heat": "W",
    }
    ctx.formula = "Q = n Cd (pi/4) d^2 sqrt(2 dp / rho)"
    ctx.formatted = (
        f"{fmt_sig(n * q / _LPM)} L/min through {n} hole{'s' if n > 1 else ''} of {fmt_sig(d * 1000, 4)} mm "
        f"with {fmt_sig(dp / 1e5, 4)} bar; {fmt_sig(n * q * dp / 1000, 4)} kW become heat."
    )
    ctx.warn(
        "A short hole with sharp edges: Cd 0.6-0.75. A long hole (more than about 3 diameters) or a cold oil gives less flow."
    )
    return {"Q": n * q, "Q_each": q, "d": d, "dp": dp, "jet_velocity": v, "heat": n * q * dp}


# ---------------------------------------------------------------- level 52


@op(
    "pressure_intensifier",
    ("D", "d", "stroke", "p_out", "volume", "air", "bulk_modulus", "time", "efficiency"),
)
def _intensifier(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    big, small, stroke = _length(p, "D", 3), _length(p, "d", 3), _length(p, "stroke", 30)
    if small >= big:
        raise _bad("The plunger d must be smaller than the piston D.")
    high = _pressure(p, "p_out")
    air = _opt(p, "air", None, 0.01)
    if air >= 0.5:
        raise _bad("params.air is a share of the volume at rest: 0.01 is 1 %.")
    bulk = 1.5e9 if p.get("bulk_modulus") is None else need(p, "bulk_modulus", "pressure")
    eta = share(p, "efficiency", 0.95)
    area = math.pi / 4 * small * small
    ratio = (big / small) ** 2
    volume = need(p, "volume", "volume") + area * stroke
    oil = volume * (1 - air) * high / bulk
    gas = volume * air * (1 - (_ATM / (_ATM + high)) ** (1 / 1.4))
    run = (oil + gas) / area
    out: dict[str, Any] = {
        "ratio": ratio,
        "p_in": high / (ratio * eta),
        "compressed_volume": oil + gas,
        "from_oil": oil,
        "from_air": gas,
        "stroke_needed": run,
        "margin": 1 - run / stroke,
        "enough": run <= stroke,
    }
    text = (
        f"Ratio {fmt_sig(ratio, 4)}: {fmt_sig(out['p_in'] / 1e5, 4)} bar in for {fmt_sig(high / 1e5, 4)} bar out; "
        f"stroke needed {fmt_sig(run * 1000, 4)} mm of {fmt_sig(stroke * 1000, 4)}"
    )
    if p.get("time") is not None:
        t = need(p, "time", "time")
        out |= {"flow_out": (oil + gas) / t, "flow_in": (oil + gas) * ratio / t}
        text += f"; {fmt_sig(out['flow_in'] / _LPM, 4)} L/min on the large side to do it in {fmt_sig(t)} s"
    if run > stroke:
        ctx.warn("One stroke is not enough: a longer or wider plunger, less volume, or less air.")
    ctx.units = {
        "p_in": "Pa",
        "compressed_volume": "m3",
        "from_oil": "m3",
        "from_air": "m3",
        "stroke_needed": "m",
        "flow_out": "m3/s",
        "flow_in": "m3/s",
    }
    ctx.formula = "r = (D/d)^2; dV = V (1 - x) p / K + V x (1 - (p_a / (p_a + p))^(1/1.4)); stroke = dV / (pi d^2 / 4)"
    ctx.formatted = text + "."
    ctx.warn(
        "volume: the oil to press outside the intensifier (pipes, part under test); the one in front of the plunger is added. "
        "The oil gets stiffer with the pressure and the pipes swell: neither is counted. High pressure stores energy: "
        "shields, and air bled before."
    )
    return out


@op(
    "accumulator_damper",
    ("Q", "D", "L", "p1", "p2", "p0", "rho", "source"),
)
def _damper(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q, d, length = _flow(p), _length(p, "D", 5), need(p, "L", "length")
    low, high = _pressure(p, "p1") + _ATM, _pressure(p, "p2") + _ATM
    if high <= low:
        raise _bad("p2, the largest pressure allowed, must be above the working pressure p1.")
    pre = 0.9 * low if p.get("p0") is None else _pressure(p, "p0") + _ATM
    if pre > low:
        raise _bad("The precharge p0 must be below the working pressure p1.")
    rho = 870.0 if p.get("rho") is None else need(p, "rho", "density")
    source = choice(p, "source", ("open", "closed"), "open")
    v = q / (math.pi / 4 * d * d)
    energy = 0.5 * rho * q * length * v
    n = 1.4
    # work on the gas for each m3 of it at p1, less the work of the source that goes on pushing at p1
    work = low / (n - 1) * ((high / low) ** ((n - 1) / n) - 1)
    if source == "open":
        work -= low * (1 - (low / high) ** (1 / n))
    gas = energy / work
    size = gas * (low / pre) ** (1 / n)
    ctx.units = {"velocity": "m/s", "energy": "J", "V0": "m3", "oil_taken": "m3", "precharge": "Pa"}
    ctx.formula = (
        "E = rho A L v^2 / 2 = integral (p - p1) dV of the gas, adiabatic; V0 = V1 (p1/p0)^(1/1.4)"
    )
    ctx.formatted = (
        f"{fmt_sig(v, 4)} m/s, {fmt_sig(energy, 4)} J of moving oil: accumulator of at least {fmt_sig(size * 1000, 4)} L, "
        f"precharge {fmt_sig((pre - _ATM) / 1e5, 4)} bar."
    )
    ctx.warn(
        "The valve is taken as closing at once and the friction is left out: on the safe side. Put it next to the valve. "
        "source open: the pump or the tank behind goes on pushing, the usual case; with closed the size is much smaller."
    )
    return {
        "velocity": v,
        "energy": energy,
        "V0": size,
        "oil_taken": gas * (1 - (low / high) ** (1 / n)),
        "precharge": pre - _ATM,
    }


@op(
    "oil_cooler",
    (
        "power",
        "pump_power",
        "heat_share",
        "oil_flow",
        "oil_in",
        "water_flow",
        "water_in",
        "U",
        "rho",
        "c",
    ),
)
def _cooler(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if (p.get("power") is None) == (p.get("pump_power") is None):
        raise _bad("Give power, the heat to take away, or pump_power with heat_share.")
    if p.get("power") is not None:
        heat = need(p, "power", "power")
    else:
        heat = need(p, "pump_power", "power") * share(p, "heat_share", 0.3)
    rho = 870.0 if p.get("rho") is None else need(p, "rho", "density")
    c = 1950.0 if p.get("c") is None else need(p, "c", "specific_heat")
    hot = celsius(p, "oil_in")
    oil = _flow(p, "oil_flow") * rho * c
    oil_out = hot - heat / oil
    out: dict[str, Any] = {"heat": heat, "oil_out": oil_out}
    text = f"{fmt_sig(heat / 1000, 4)} kW: oil from {fmt_sig(hot, 4)} to {fmt_sig(oil_out, 4)} C"
    if p.get("water_flow") is not None:
        cold = celsius(p, "water_in")
        water = _flow(p, "water_flow") * 998 * 4186
        warm = cold + heat / water
        out["water_out"] = warm
        text += f", water from {fmt_sig(cold, 4)} to {fmt_sig(warm, 4)} C"
        a, b = hot - warm, oil_out - cold
        if min(a, b) <= 0:
            raise _bad(
                "The two temperatures cross: more water, colder water, more oil or a hotter oil."
            )
        mean = a if math.isclose(a, b, rel_tol=1e-9) else (a - b) / math.log(a / b)
        out |= {"mean_difference": mean, "UA": heat / mean}
        text += f"; UA of {fmt_sig(heat / mean, 4)} W/K"
        if p.get("U") is not None:
            out["area"] = heat / mean / need(p, "U", "heat_transfer_coefficient")
            text += f", {fmt_sig(out['area'], 4)} m2 in counterflow"
        if warm > 45:
            ctx.warn("Water above about 45 C leaves scale.")
    ctx.units = {
        "heat": "W",
        "oil_out": "C",
        "water_out": "C",
        "mean_difference": "K",
        "UA": "W/K",
        "area": "m2",
    }
    ctx.formula = "P = rho Q c dT for the oil and for the water; P = U A dT_lm"
    ctx.formatted = text + "."
    ctx.warn(
        "Heat of a power unit, as a share of the pump power, at a first estimate: 0.2-0.35 with variable pumps, 0.4-0.5 with "
        "fixed pumps. The real one comes from the cycle: every pressure drop that does no work is heat."
    )
    return out


@op("port_select", ("Q", "v_max", "kinds"))
def _ports(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    table = _lines()["ports"]
    kinds = p.get("kinds", list(table))
    if isinstance(kinds, str):
        kinds = [kinds]
    if not isinstance(kinds, list) or not kinds or any(k not in table for k in kinds):
        raise _bad(f"params.kinds: some of {', '.join(table)}.", '{"kinds": ["G", "SAE"]}')
    q, v_max = _flow(p), need(p, "v_max", "velocity")
    bore = math.sqrt(4 * q / (math.pi * v_max)) * 1000
    rows = []
    for k in kinds:
        size = next((r for r in table[k] if r[1] >= bore * (1 - 1e-9)), None)
        if size is not None:
            rows.append(
                {
                    "kind": k,
                    "size": size[0],
                    "bore": size[1] / 1000,
                    "velocity": q / (math.pi / 4 * (size[1] / 1000) ** 2),
                }
            )
    ctx.units = {"bore_needed": "m"}
    ctx.formula = "d = sqrt(4 Q / (pi v))"
    ctx.formatted = f"Hole of at least {fmt_sig(bore, 4)} mm. " + (
        "; ".join(
            f'{r["kind"]} {r["size"]}" (hole {fmt_sig(r["bore"] * 1000)} mm, {fmt_sig(r["velocity"], 3)} m/s)'
            for r in rows
        )
        + "."
        if rows
        else "None of these connections is wide enough: use two."
    )
    ctx.warn(
        "G: threaded port or plug of ISO 228; SAE: split flange of ISO 6162; square250 and square400: square flange of ISO 6164. "
        "The hole is the largest usual one: check the pressure of that size in the standard."
    )
    return {"bore_needed": bore / 1000, "ports": rows}


def _thread(p: dict[str, Any]) -> tuple[str, float, float]:
    """Name, major diameter and pitch in mm of an ISO metric coarse thread or of a G thread (ISO 228)."""
    from .eng_tables import _PITCH  # pyright: ignore[reportPrivateUsage]

    raw = str(p.get("size", "")).strip().upper().replace('"', "")
    if raw.startswith("G"):
        name = re.sub(r"\s+", " ", raw[1:].strip())
        for n, pitch, major, _ in _lines()["bspp"]:
            if n == name:
                return f'G {n}"', major, pitch
        raise _bad(
            "params.size: G threads from G 1/8 to G 4, written as G 1 1/4.", '{"size": "G 1/2"}'
        )
    m = re.fullmatch(r"M(\d+(?:\.\d+)?)(?:\s*X\s*(\d+(?:\.\d+)?))?", raw)
    if m is None:
        raise _bad(
            'params.size: "M10", "M10x1" or "G 1/2".', '{"size": "M10", "length": [15, "mm"]}'
        )
    d = float(m[1])
    if m[2]:
        pitch = float(m[2])
        if not 0 < pitch < d / 2:
            raise _bad("The pitch is too large for this diameter.")
        return f"M{m[1]}x{m[2]}", d, pitch
    coarse = _PITCH.get(f"{d:g}")
    if coarse is None:
        raise _bad(f"No coarse pitch for M{m[1]}: write it, M{m[1]}x1.5.")
    return f"M{m[1]}", d, coarse


@op("blind_hole", ("size", "length", "point_deg", "runout_pitches", "thickness"))
def _hole(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    name, d, pitch = _thread(p)
    drill = d - pitch * (1.0 if name.startswith("M") else 1.6 * 0.640327)  # 80 % of the G tooth
    length = 1.5 * d if p.get("length") is None else _length(p, "length", 1) * 1000
    angle = _opt(p, "point_deg", None, 118.0)
    if not 60 <= angle <= 180:
        raise _bad("params.point_deg: the angle of the drill point, 118 or 140 degrees.")
    run = _opt(p, "runout_pitches", None, 5.0) * pitch
    tip = drill / 2 / math.tan(math.radians(angle) / 2)
    full, whole = length + run, length + run + tip
    out: dict[str, Any] = {
        "thread": name,
        "major": d / 1000,
        "pitch": pitch / 1000,
        "drill": drill / 1000,
        "thread_length": length / 1000,
        "hole_depth": full / 1000,
        "point_depth": whole / 1000,
    }
    text = (
        f"{name}: drill {fmt_sig(drill, 4)} mm, thread {fmt_sig(length, 4)} mm deep, straight hole {fmt_sig(full, 4)} mm, "
        f"point at {fmt_sig(whole, 4)} mm"
    )
    if p.get("thickness") is not None:
        left = _length(p, "thickness", 10) * 1000 - whole
        out["left"] = left / 1000
        text += f"; {fmt_sig(left, 4)} mm left under the point"
        if left <= 0:
            ctx.warn("The point comes out on the other side.")
    ctx.units = dict.fromkeys(
        ("major", "pitch", "drill", "thread_length", "hole_depth", "point_depth", "left"), "m"
    )
    ctx.formula = "hole = thread + run-out of the tap; point = hole + (drill / 2) / tan(angle / 2)"
    ctx.formatted = text + "."
    ctx.warn(
        "Default run-out of 5 pitches, for a taper tap; a bottoming tap needs 2-3. In shop drawings the drill is rounded to "
        "the next size of the catalogue."
    )
    return out


@op("thread_shear", ("size", "length", "F", "Rm_screw", "Rm_hole", "shear_ratio", "safety"))
def _shear(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    name, d, pitch = _thread(p)
    length = _length(p, "length", 1) * 1000
    screw, hole = need(p, "Rm_screw", "pressure") / 1e6, need(p, "Rm_hole", "pressure") / 1e6
    if min(screw, hole) < 1:
        raise _bad('Rm_screw and Rm_hole are strengths: write [800, "MPa"].')
    k = share(p, "shear_ratio", 0.58)
    height = math.sqrt(3) / 2 * pitch
    mid, inner = d - 0.75 * height, d - 1.25 * height
    root = d - 17 / 12 * height
    if name.startswith("G"):  # Whitworth form: 55 degrees, height 0.640327 P
        inner = d - 2 * 0.640327 * pitch
        mid = d - 0.640327 * pitch
        root = inner
    slope = math.tan(math.radians(27.5 if name.startswith("G") else 30))
    # teeth of the screw cut at the minor diameter of the hole; teeth of the hole cut at the major diameter of the screw
    a_screw = math.pi * inner * length / pitch * (pitch / 2 + (mid - inner) * slope)
    a_hole = math.pi * d * length / pitch * (pitch / 2 + (d - mid) * slope)
    stress = math.pi / 4 * ((mid + root) / 2) ** 2
    f_screw, f_hole, f_bolt = k * screw * a_screw, k * hole * a_hole, screw * stress
    weakest = min((f_screw, "teeth of the screw"), (f_hole, "teeth of the hole"), (f_bolt, "screw"))
    out: dict[str, Any] = {
        "area_screw_teeth": a_screw * 1e-6,
        "area_hole_teeth": a_hole * 1e-6,
        "stress_area": stress * 1e-6,
        "force_screw_teeth": f_screw,
        "force_hole_teeth": f_hole,
        "force_screw": f_bolt,
        "weakest": weakest[1],
        "length_for_full_strength": length * f_bolt / min(f_screw, f_hole) / 1000,
    }
    text = (
        f"{name}, {fmt_sig(length, 4)} mm of thread: teeth of the hole {fmt_sig(f_hole / 1000, 4)} kN, teeth of the screw "
        f"{fmt_sig(f_screw / 1000, 4)} kN, screw {fmt_sig(f_bolt / 1000, 4)} kN; weakest: {weakest[1]}"
    )
    if p.get("F") is not None:
        out["safety"] = weakest[0] / need(p, "F", "force")
        text += f", safety {fmt_sig(out['safety'], 4)}"
        wanted = 2.0 if p.get("safety") is None else need(p, "safety", None)
        if out["safety"] < wanted:
            ctx.warn(f"The safety against breaking is below {wanted:g}.")
    if weakest[1] != "screw":
        ctx.warn(
            "The thread strips before the screw breaks, and it gives no sign: at least "
            f"{fmt_sig(out['length_for_full_strength'] * 1000, 4)} mm of thread for the full strength of the screw."
        )
    if length > 1.5 * d:
        ctx.warn(
            "Beyond about 1.5 diameters the first turns carry the load: more length helps little."
        )
    ctx.units = {
        "area_screw_teeth": "m2",
        "area_hole_teeth": "m2",
        "stress_area": "m2",
        "force_screw_teeth": "N",
        "force_hole_teeth": "N",
        "force_screw": "N",
        "length_for_full_strength": "m",
    }
    ctx.formula = "A_screw = pi D1 (L/P) (P/2 + (d2 - D1) tan 30); A_hole = pi d (L/P) (P/2 + (d - D2) tan 30); F = 0.58 Rm A"
    ctx.formatted = text + "."
    ctx.warn(
        "Forces at breaking, with nominal sizes and an even load: real threads carry 10-30 % less (tolerances, chamfers, "
        "opening of a thin nut). Count only the complete turns."
    )
    return out


@op(
    "lifting_lug",
    (
        "F",
        "t",
        "width",
        "hole",
        "edge",
        "pin",
        "Rm",
        "safety",
        "height",
        "angle_in",
        "angle_out",
        "weld",
    ),
)
def _lug(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f = need(p, "F", "force")
    t, w, hole = _length(p, "t", 0.5), _length(p, "width", 5), _length(p, "hole", 2)
    edge, pin = _length(p, "edge", 5), _length(p, "pin", 2)
    rm = need(p, "Rm", "pressure")
    if rm < 1e6:
        raise _bad('params.Rm is a strength: write [360, "MPa"].')
    if hole >= w or edge <= hole / 2:
        raise _bad(
            "The hole does not fit: width > hole and edge > hole / 2 (edge from its centre)."
        )
    if pin > hole:
        raise _bad("The pin is larger than the hole.")
    wanted = 5.0 if p.get("safety") is None else need(p, "safety", None)
    loads = {
        "net_section": rm * (w - hole) * t,
        "tear_out": 0.58 * rm * 2 * (edge - hole / 2) * t,
        "bearing": 1.5 * rm * pin * t,
    }
    out: dict[str, Any] = {f"break_{k}": v for k, v in loads.items()}
    inside = math.radians(_opt(p, "angle_in", None, 0.0))
    aside = math.radians(_opt(p, "angle_out", None, 0.0))
    if max(inside, aside) > math.pi / 2:
        raise _bad("Angles from 0 (straight away from the base) to 90 degrees.")
    if p.get("height") is not None:
        h = _length(p, "height", 5)
        n, along, across = (
            f * math.cos(inside) * math.cos(aside),
            f * math.sin(inside) * math.cos(aside),
            f * math.sin(aside),
        )
        sigma = n / (w * t) + 6 * along * h / (t * w * w) + 6 * across * h / (w * t * t)
        tau = 1.5 * math.hypot(along, across) / (w * t)
        out["stress_base"] = math.sqrt(sigma**2 + 3 * tau**2)
        loads["base"] = f * rm / out["stress_base"]
        if p.get("weld") is not None:
            a = _length(p, "weld", 0.1)
            # two fillets of throat a along the width, one on each side
            normal = n / (2 * a * w) + 3 * along * h / (a * w * w) + across * h / ((t + a) * a * w)
            cut = math.hypot(along, across) / (2 * a * w)
            out["stress_weld"] = math.sqrt(normal**2 + 3 * cut**2)
            loads["weld"] = f * rm / out["stress_weld"]
    elif inside or aside or p.get("weld") is not None:
        raise _bad("With an angle or a weld give height, from the base to the centre of the hole.")
    worst = min(loads, key=lambda k: loads[k])
    out |= {
        "safety": loads[worst] / f,
        "weakest": worst.replace("_", " "),
        "allowed_load": loads[worst] / wanted,
        "ok": loads[worst] >= wanted * f,
    }
    ctx.units = {
        "break_net_section": "N",
        "break_tear_out": "N",
        "break_bearing": "N",
        "stress_base": "Pa",
        "stress_weld": "Pa",
        "allowed_load": "N",
    }
    ctx.formula = (
        "net section Rm (w - D) t; tear-out 0.58 Rm 2 (e - D/2) t; bearing 1.5 Rm d t; "
        "base and weld sqrt(sigma^2 + 3 tau^2)"
    )
    ctx.formatted = (
        f"Weakest: {out['weakest']}, breaks at {fmt_sig(out['safety'], 4)} times the load; allowed "
        f"{fmt_sig(out['allowed_load'] / 1000, 4)} kN with a safety of {fmt_sig(wanted)}."
    )
    if not out["ok"]:
        ctx.warn("NOT ENOUGH for the wanted safety.")
    ctx.warn(
        "F is the load on ONE lug, with the angle of the sling and the dynamic factor already in it: with 4 slings count on 2. "
        "A lifting point must be designed, tested and marked under the law by a qualified person; the plate behind the lug and "
        "the quality of the weld are not checked here."
    )
    return out


@op("bend_thrust", ("p", "D", "angle_deg", "Q", "rho"))
def _bend(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    press, d = _pressure(p), _length(p, "D", 10)
    angle = need(p, "angle_deg", None)
    if angle > 180:
        raise _bad("params.angle_deg: how much the pipe turns, up to 180 degrees.")
    rho = 870.0 if p.get("rho") is None else need(p, "rho", "density")
    area = math.pi / 4 * d * d
    moving = 0.0 if p.get("Q") is None else rho * _flow(p) ** 2 / area
    turn = math.radians(angle)
    force = 2 * (press * area + moving) * math.sin(turn / 2)
    ctx.units = {
        "force": "N",
        "along_first": "N",
        "across_first": "N",
        "end_force": "N",
        "from_flow": "N",
    }
    ctx.formula = "F = 2 (p A + rho Q v) sin(angle / 2), outwards along the bisector"
    ctx.formatted = (
        f"{fmt_sig(force, 4)} N outwards on a bend of {fmt_sig(angle)} degrees; "
        f"{fmt_sig(press * area, 4)} N on a closed end."
    )
    ctx.warn(
        "A pipe or a hose fixed at both ends carries this force itself, as a pull along its wall; joints that can slide, and "
        "hoses that jump off, give it to the supports. Use the test pressure."
    )
    return {
        "force": force,
        "along_first": (press * area + moving) * (1 - math.cos(turn)),
        "across_first": (press * area + moving) * math.sin(turn),
        "end_force": press * area,
        "from_flow": 2 * moving * math.sin(turn / 2),
    }


@op("wound_roll", ("core", "thickness", "turns", "outer", "length"))
def _roll(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, t = _opt(p, "core", "length", 0.0), _length(p, "thickness", 0.5)
    given = [k for k in ("turns", "outer", "length") if p.get(k) is not None]
    if len(given) != 1:
        raise _bad(
            "Give one of turns, outer (diameter) and length.",
            '{"thickness": [3, "mm"], "turns": 10}',
        )
    if given == ["turns"]:
        n = need(p, "turns", None)
    elif given == ["outer"]:
        n = (_length(p, "outer", 50) - d) / (2 * t)
    else:
        area = need(p, "length", "length") * t
        n = (math.sqrt(d * d + 4 * area / math.pi) - d) / (2 * t)
    if n <= 0:
        raise _bad("The outer diameter must be larger than the core.")
    out = d + 2 * n * t
    # centre line of the strip: radius from d/2 + t/2, growing by t at every turn, minus the half turn at the ends
    length = math.pi * (out * out - d * d) / (4 * t)
    ctx.units = {"outer": "m", "length": "m"}
    ctx.formula = "D = d + 2 n t; L = pi (D^2 - d^2) / (4 t)"
    ctx.formatted = f"{fmt_sig(n)} turns: outer diameter {fmt_sig(out * 1000)} mm, {fmt_sig(length)} m of strip."
    ctx.warn("Turns that touch each other; thickness includes the gap between two turns.")
    return {"turns": n, "outer": out, "length": length}


_UNIT = (
    '{"pumps": [{"name": "main", "flow": [100, "L/min"], "p": [180, "bar"], "kind": "variable"}], "ambient": 30, '
    '"swing": [40, "L"], "start": 5, "end": 25, "time": [3, "h"]}'
)


def _pipe(q: float, v: float) -> tuple[float, str | None]:
    """Bore needed and the smallest schedule 40 pipe that has it."""
    bore = math.sqrt(4 * q / (math.pi * v))
    row = next((r for r in _lines()["schedule"]["sch40"] if (r[1] - 2 * r[2]) / 1000 >= bore), None)
    return bore, None if row is None else row[0]


@op(
    "power_unit",
    (
        "pumps",
        "times_flow",
        "swing",
        "tank",
        "level",
        "ambient",
        "oil_temperature",
        "k",
        "start",
        "end",
        "time",
        "element_diameter",
        "element_length",
    ),
)
def _unit(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pumps = _rows(p, "pumps", {"name", "flow", "p", "kind", "heat_share", "efficiency"}, _UNIT)
    rows: list[dict[str, Any]] = []
    total = power = heat = 0.0
    for i, x in enumerate(pumps, 1):
        q, press = _flow(x, "flow"), _pressure(x)
        kind = choice(x, "kind", ("variable", "fixed"), "variable")
        shaft = q * press / share(x, "efficiency", 0.87)
        lost = shaft * share(x, "heat_share", 0.5 if kind == "fixed" else 0.35)
        suction, pipe = _pipe(q, 0.7)
        rows.append(
            {
                "name": str(x.get("name", f"pump {i}")),
                "power": shaft,
                "heat": lost,
                "suction_bore": suction,
                "suction_pipe": pipe,
                "pressure_bore": _pipe(q, 5.0)[0],
            }
        )
        total, power, heat = total + q, power + shaft, heat + lost
    times = 6.0 if p.get("times_flow") is None else need(p, "times_flow", None)
    oil = times * total * 60
    out: dict[str, Any] = {
        "pumps": rows,
        "suction_flow": total,
        "power": power,
        "oil_volume": oil,
        "oil_least": 5 * total * 60,
        "tank_volume": oil / 0.87,
        "return_bore": _pipe(total, 2.5)[0],
    }
    text = (
        f"{fmt_sig(total / _LPM, 4)} L/min sucked: {fmt_sig(oil * 1000, 4)} L of oil ({fmt_sig(times)} times), tank of "
        f"{fmt_sig(out['tank_volume'] * 1000, 4)} L with the air on top"
    )
    if times < 3:
        ctx.warn(
            "Less than 3 times the flow of a minute: the oil goes round with its air and its heat."
        )
    if p.get("swing") is not None:
        left = oil - need(p, "swing", "volume")
        out["oil_with_rods_out"] = left
        text += f", {fmt_sig(left * 1000, 4)} L with the rods out"
        if left < 3 * total * 60:
            ctx.warn(
                "With all the rods out less than 3 minutes of flow are left: a larger tank, and check that the suction stays "
                "covered."
            )
    if p.get("tank") is not None:
        surface = _tank_surface(p["tank"], p)
    else:
        side = (oil / 1.5) ** (1 / 3)  # a box of 1.5 x 1 x 1
        surface = 2 * side * 2.5 * side + 1.5 * side * side
        out["estimated_surface"] = True
    k = 12.0 if p.get("k") is None else need(p, "k", "heat_transfer_coefficient")
    hot, air = celsius(p, "oil_temperature", 50.0), celsius(p, "ambient", 30.0)
    away = max(k * surface * (hot - air), 0.0)
    cooler = max(heat - away, 0.0)
    out |= {"surface": surface, "heat": heat, "heat_from_tank": away, "cooler": cooler}
    text += (
        f"; heat {fmt_sig(heat / 1000, 4)} kW, {fmt_sig(away / 1000, 3)} kW leave from {fmt_sig(surface, 3)} m2 of tank, "
        f"cooler of {fmt_sig(cooler / 1000, 4)} kW"
    )
    if any(p.get(x) is not None for x in ("start", "end", "time")):
        cold, warm, t = celsius(p, "start"), celsius(p, "end"), need(p, "time", "time")
        if warm <= cold:
            raise _bad("The oil is heated: end must be above start.")
        ka, mass = k * surface, oil * 885 * 1890
        # steady power P: T(t) = Ta + P / kA (1 - exp(-kA t / mc)), from T = Ta: at a cold start the air is as cold as the oil
        heater = ka * (warm - cold) / -math.expm1(-ka * t / mass)
        out |= {"heater_power": heater, "heater_per_m3": heater / oil}
        text += f"; heaters of {fmt_sig(heater / 1000, 4)} kW ({fmt_sig(heater / oil / 1000, 3)} kW for each m3)"
        if p.get("element_diameter") is not None:
            each = (
                7e3 * math.pi * _length(p, "element_diameter", 1) * _length(p, "element_length", 10)
            )
            n = math.ceil(heater / each - 1e-9)
            out |= {"elements": n, "element_power": heater / n}
            text += f", {n} elements of at most {fmt_sig(each / 1000, 3)} kW"
    ctx.units = {
        "suction_flow": "m3/s",
        "power": "W",
        "oil_volume": "m3",
        "oil_least": "m3",
        "tank_volume": "m3",
        "return_bore": "m",
        "oil_with_rods_out": "m3",
        "surface": "m2",
        "heat": "W",
        "heat_from_tank": "W",
        "cooler": "W",
        "heater_power": "W",
        "heater_per_m3": "W/m3",
        "element_power": "W",
    }
    ctx.formula = (
        "oil = times x flow of a minute (5-6 usual); heat = share x p Q / eta; tank k A dT on the wetted surface; heater "
        "k A dT / (1 - exp(-k A t / (m c)))"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "First sizing. Rules used: oil 5-6 times the flow of a minute (10-15 for heavy duty, 3-5 in other sources), 13 % of air, "
        "suction at 0.7 m/s, pressure 5, return 2.5; heat 50 % of the power with fixed pumps, 35 % with variable ones; at most "
        "0.7 W/cm2 on the heaters. suction_pipe is the smallest schedule 40 size, in inches; bores in m, powers in W."
    )
    return out


@op("hydraulic_motor", ("V", "Q", "p", "n", "volumetric_efficiency", "mechanical_efficiency"))
def _motor(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if (p.get("Q") is None) == (p.get("n") is None):
        raise _bad(
            "Give Q, the flow, or n, the speed wanted.", '{"V": [100, "cm3"], "Q": [60, "L/min"]}'
        )
    raw = from_text(p.get("V"))
    if isinstance(raw, int | float) and not isinstance(raw, bool) and raw > 0.1:
        raise _bad(f'params.V = {raw:g} without a unit is in m3: write [{raw:g}, "cm3"].')
    size = need(p, "V", "volume")
    ev, em = share(p, "volumetric_efficiency", 0.95), share(p, "mechanical_efficiency", 0.9)
    if p.get("Q") is not None:
        q = _flow(p)
        turns = q * ev / size
    else:
        turns = need(p, "n", "angular_velocity") / (2 * math.pi)
        q = turns * size / ev
    out: dict[str, Any] = {"rpm": turns * 60, "Q": q}
    text = f"{fmt_sig(turns * 60, 4)} rpm with {fmt_sig(q / _LPM, 4)} L/min"
    if p.get("p") is not None:
        press = _pressure(p)
        torque = press * size / (2 * math.pi) * em
        out |= {"torque": torque, "power": torque * 2 * math.pi * turns}
        text += f", {fmt_sig(torque, 4)} N m, {fmt_sig(out['power'] / 1000, 4)} kW at the shaft"
    ctx.units = {"Q": "m3/s", "torque": "N m", "power": "W"}
    ctx.formula = "n = Q eta_v / V; M = p V eta_m / (2 pi), p the drop across the motor"
    ctx.formatted = text + "."
    ctx.warn(
        "p is the difference between inlet and outlet. At the start the torque is lower: see the data sheet."
    )
    return out


@op("hand_pump", ("volume", "displacement", "strokes_per_minute", "p"))
def _hand(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = from_text(p.get("displacement"))
    if isinstance(raw, int | float) and not isinstance(raw, bool) and raw > 0.01:
        raise _bad(
            f'params.displacement = {raw:g} without a unit is in m3: write [{raw:g}, "cm3"].'
        )
    one = need(p, "displacement", "volume")
    rate = 60.0 if p.get("strokes_per_minute") is None else need(p, "strokes_per_minute", None)
    n = math.ceil(need(p, "volume", "volume") / one - 1e-9)
    out: dict[str, Any] = {"strokes": n, "time": n / rate * 60, "flow": one * rate / 60}
    text = f"{n} strokes, {fmt_sig(n / rate, 3)} min at {fmt_sig(rate)} a minute"
    if p.get("p") is not None:
        out["work"] = _pressure(p) * one
        text += f"; {fmt_sig(out['work'], 4)} J of work for each stroke"
    ctx.units = {"time": "s", "flow": "m3/s", "work": "J"}
    ctx.formula = "strokes = volume / displacement (there and back); work = p V"
    ctx.formatted = text + "."
    ctx.warn(
        "displacement: oil of one whole stroke, there and back. A person keeps up about 75 W for long: slower at high "
        "pressure."
    )
    return out


# ---------------------------------------------------------------- ISO 286


@cache
def _iso() -> dict[str, Any]:
    text = resources.files("oce_math_mcp").joinpath("data/iso286.json")
    return json.loads(text.read_text(encoding="utf-8"))


# ES of J6, J7 and J8, one value for each range of sizes
_J = {
    6: (2, 5, 5, 6, 8, 10, 13, 16, 18, 22, 25, 29, 33),
    7: (4, 6, 8, 10, 12, 14, 18, 22, 26, 30, 36, 39, 43),
    8: (6, 10, 12, 15, 20, 24, 28, 34, 41, 47, 55, 60, 66),
}


def _zone(text: Any, key: str) -> tuple[str, int]:
    m = re.fullmatch(r"\s*([A-Za-z]{1,2})\s*(\d{1,2})\s*", str(text))
    right = m is not None and (m[1][0].isupper() if key == "hole" else m[1].islower())
    if m is None or not right or not 1 <= int(m[2]) <= 18:
        raise _bad(
            f"params.{key}: a zone such as {'H7 (capital letter)' if key == 'hole' else 'g6 (small letter)'}.",
            '{"size": 40, "hole": "H7", "shaft": "g6"}',
        )
    return m[1].lower(), int(m[2])


def _limits(size: float, letter: str, grade: int, hole: bool) -> tuple[float, float]:
    """Upper and lower deviation in micrometres."""
    data = _iso()
    index = next(i for i, r in enumerate(data["grades"]) if r[0] < size <= r[1])
    it = data["grades"][index][1 + grade]
    dev = next(r[2] for r in data["deviations"] if r[0] < size <= r[1])
    name = letter.upper() if hole else letter
    missing = _bad(f"ISO 286 has no {name}{grade} for {size:g} mm.")
    if letter == "js":
        return it / 2, -it / 2
    if letter in ("a", "b", "c", "cd", "d", "e", "ef", "f", "fg", "g", "h"):
        if letter not in dev:
            raise missing
        return (it - dev[letter], -dev[letter]) if hole else (dev[letter], dev[letter] - it)
    if letter == "j":
        if hole:
            if grade not in _J:
                raise missing
            return _J[grade][index], _J[grade][index] - it
        key = {5: "j5", 6: "j5", 7: "j7", 8: "j8"}.get(grade, "")
    elif letter == "k":
        key = "k4-7" if hole or 4 <= grade <= 7 else "k"
    else:
        key = letter
    if key not in dev:
        raise missing
    low = dev[key]
    if not hole:
        return low + it, low
    small = size <= 3
    last = 8 if letter in ("k", "m", "n") else 7
    delta = it - data["grades"][index][grade] if not small and 3 <= grade <= last else 0
    top = delta - low
    if letter == "k" and grade > 8 and not small:
        raise missing
    if letter == "m" and grade == 6 and 250 < size <= 315:
        top = -9  # exception of the standard
    if letter == "n" and grade > 8:
        top = -4 if small else 0
    return top, top - it


@op("iso_fit", ("size", "hole", "shaft"))
def _iso_fit(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = from_text(p.get("size"))
    bare = isinstance(raw, int | float) and not isinstance(raw, bool)
    # the nominal size is written in mm in every drawing
    size = float(cast(float, raw)) if bare else need(p, "size", "length") * 1000
    if not 0 < size <= 500:
        raise _bad("params.size: up to 500 mm.", '{"size": 40, "hole": "H7", "shaft": "g6"}')
    if p.get("hole") is None and p.get("shaft") is None:
        raise _bad("Give hole, shaft or both.", '{"size": 40, "hole": "H7", "shaft": "g6"}')
    out: dict[str, Any] = {}
    text = []
    for key in ("hole", "shaft"):
        if p.get(key) is None:
            continue
        letter, grade = _zone(p[key], key)
        up, low = _limits(size, letter, grade, key == "hole")
        out |= {
            f"{key}_upper": up / 1e6,
            f"{key}_lower": low / 1e6,
            f"{key}_max": (size + up / 1000) / 1000,
            f"{key}_min": (size + low / 1000) / 1000,
        }
        text.append(
            f"{str(p[key]).strip()} {up:+g} / {low:+g} um ({size + low / 1000:.4f} to {size + up / 1000:.4f} mm)"
        )
    if "hole_upper" in out and "shaft_upper" in out:
        most = out["hole_upper"] - out["shaft_lower"]
        least = out["hole_lower"] - out["shaft_upper"]
        kind = "clearance" if least >= 0 else "interference" if most <= 0 else "transition"
        out |= {"largest_clearance": most, "smallest_clearance": least, "kind": kind}
        text.append(f"{kind}: from {least * 1e6:+g} to {most * 1e6:+g} um of clearance")
    ctx.units = {k: "m" for k in out if k != "kind"}
    ctx.formula = "ISO 286-1: IT grade and fundamental deviation; holes K to ZC with the delta rule"
    ctx.formatted = f"{fmt_sig(size)} mm: " + "; ".join(text) + "."
    ctx.warn("At 20 C. A negative clearance is an interference. A bare size is in mm.")
    return out
