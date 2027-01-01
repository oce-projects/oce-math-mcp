"""eng_calc: design of parts made by filament 3D printing, level 25 (D179). Valid with any CAD program and any slicer.

Formulas: spacing of the perimeters of a rectangle with round ends; cantilever and annular snap joints of the Bayer (Covestro)
guide "Snap-Fit Joints for Plastics"; self-tapping screws, inserts and press fits of the DuPont "General Design Principles for
Engineering Polymers"; stripping areas of FED-STD-H28; shell and infill as a composite section, with the infill of Gibson and
Ashby (E ~ density^2); fatigue curve of Ezeh and Susmel (10 % of the strength at 2 million cycles, slope 5.5); quadratic
criterion for the bond between the layers.
"""

from __future__ import annotations

import math
from typing import Any, NamedTuple

import numpy as np

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, integer, need, qty, within
from .eng_design import number, op, sentence, share
from .eng_llm import _bad, _opt
from .eng_tables import _PITCH  # pyright: ignore[reportPrivateUsage]


class Plastic(NamedTuple):
    """Printed plastic at 23 C: SI units. Strengths and moduli: data sheets with ISO 527 on printed specimens."""

    E: float
    strength: float
    yield_strain: float
    strain_z: float  # strain that breaks or yields a specimen printed upright
    softening: float  # heat deflection temperature at 0.45 MPa, C
    vicat: float
    shrinkage: float
    alpha: float
    clearance: float  # added to the clearance of parts that must move, m


_PLASTICS = {
    "PLA": Plastic(3.43e9, 52.3e6, 0.029, 0.018, 60, 63, 0.003, 68e-6, 0.0),
    "PETG": Plastic(2.12e9, 50.8e6, 0.051, 0.025, 78, 84, 0.005, 68e-6, 1e-4),
    "ABS": Plastic(2.25e9, 33.4e6, 0.022, 0.022, 100, 104, 0.008, 90e-6, 1e-4),
    "ASA": Plastic(2.38e9, 43.8e6, 0.034, 0.0165, 103, 105, 0.007, 95e-6, 1e-4),
    "PC": Plastic(2.50e9, 69.1e6, 0.045, 0.027, 111, 120, 0.006, 68e-6, 1e-4),
}
_NAMES = (*_PLASTICS, "custom")
_OWN = ("material", "E", "strength", "strength_z")
_LOAD = ("load_type", "cycles", "temperature", "safety")
_NU = 0.35
_LAYER_SHARE = 0.5  # strength between the layers / strength in the layers, when not measured
_ROOM = 23.0


class Stock(NamedTuple):
    name: str
    data: Plastic
    E: float
    strength: float
    strength_z: float


_NEAR = {"PLA": "PLA", "PET": "PETG", "PCT": "PETG", "ABS": "ABS", "ASA": "ASA", "PC": "PC"}


def product(raw: Any) -> tuple[str, Plastic, float | None] | None:
    """A filament of print_material: name, data of the sheet (the rest from the nearest family), strength across the layers."""
    from .eng_filaments import filament, softening

    x = filament(raw) if isinstance(raw, str) and raw not in _NAMES else None
    if x is None:
        return None
    lack = [
        n
        for n, k in (("strength", "tensile_strength_xy_MPa"), ("E", "youngs_modulus_xy_MPa"))
        if x.get(k) is None
    ]
    soft = softening(x)
    if soft is None:
        lack.append("softening temperature")
    if lack or soft is None:
        raise _bad(
            f"The data sheet of {x['id']} does not give: {', '.join(lack)}. Use material custom with measured values.",
            '{"material": "custom", "E": [1.8, "GPa"], "strength": [45, "MPa"], "strength_z": [20, "MPa"]}',
        )
    like = _PLASTICS[next((v for k, v in _NEAR.items() if x["family"].upper().startswith(k)), "PC")]
    e, strength = x["youngs_modulus_xy_MPa"] * 1e6, x["tensile_strength_xy_MPa"] * 1e6
    z = x.get("tensile_strength_z_MPa")
    vicat = max(float(x.get("vicat_C") or 0.0), soft + 5)
    data = like._replace(
        E=e,
        strength=strength,
        yield_strain=min(like.yield_strain, strength / e * 1.2),
        strain_z=min(like.strain_z, (z * 1e6 if z else 0.5 * strength) / e),
        softening=soft,
        vicat=vicat,
    )
    return x["id"], data, None if z is None else z * 1e6


def _stock(p: dict[str, Any], ctx: Ctx, loaded: bool = True) -> Stock:
    known = product(p.get("material"))
    if known is not None:
        name, d, z = known
        s = number(p, "strength", "pressure", d.strength)
        if z is not None and p.get("strength_z") is None:
            p["strength_z"] = (
                z  # so that the operation does not ask for a value that the sheet gives
            )
        sz = _LAYER_SHARE * s if p.get("strength_z") is None else need(p, "strength_z", "pressure")
        return Stock(name, d, number(p, "E", "pressure", d.E), s, min(sz, s))
    name = choice(p, "material", _NAMES, "PLA")
    if name == "custom" and p.get("E") is None:
        raise _bad(
            "material custom: give E, from the data sheet or from a test.", '{"E": [1.8, "GPa"]}'
        )
    if name == "custom" and loaded and p.get("strength") is None:
        raise _bad(
            "material custom: give strength (in the layers), from the data sheet or from a test.",
            '{"material": "custom", "E": [1.8, "GPa"], "strength": [45, "MPa"], "strength_z": [20, "MPa"]}',
        )
    d = _PLASTICS.get(name, _PLASTICS["PLA"])
    s = number(p, "strength", "pressure", d.strength)
    if p.get("strength_z") is None:
        sz = _LAYER_SHARE * s
    else:
        sz = need(p, "strength_z", "pressure")
        if sz > s:
            ctx.warn("strength_z is larger than strength: check that they are not swapped.")
    return Stock(name, d, number(p, "E", "pressure", d.E), s, sz)


def _family(p: dict[str, Any]) -> str:
    """Family whose clearance and shrinkage are used: that of a product of print_material, when it is one of the five."""
    from .eng_filaments import filament

    raw = p.get("material")
    x = filament(raw) if isinstance(raw, str) and raw not in _PLASTICS else None
    if x is not None:
        near = next((v for k, v in _NEAR.items() if x["family"].upper().startswith(k)), None)
        if near is None:
            raise _bad(
                f"Shrinkage and clearance of {x['family']} are not known here: measure a test piece."
            )
        return near
    return choice(p, "material", tuple(_PLASTICS), "PLA")


def _layer_note(p: dict[str, Any], ctx: Ctx) -> None:
    if p.get("strength_z") is None:
        ctx.warn(
            "strength_z not given: half of the strength in the layers. Published values between the layers go from 11 to 43 MPa, "
            "they depend on the printer: break a small upright bar and give the measured value."
        )


def _heat(p: dict[str, Any], m: Stock, ctx: Ctx) -> float:
    t = p.get("temperature")
    if t is None:
        return 1.0
    temp = need(p, "temperature", None, positive=False)
    if m.name == "custom":
        raise _bad("material custom: give strength at the temperature of use, without temperature.")
    if temp >= m.data.softening:
        raise _bad(
            f"{m.name} softens at {m.data.softening:g} C: it cannot carry a load at {temp:g} C. "
            "Use a plastic that softens at least 20 C above the temperature of use."
        )
    if temp > m.data.softening - 20:
        ctx.warn(
            f"Less than 20 C from the softening of {m.name} ({m.data.softening:g} C): it creeps, choose another plastic."
        )
    if temp < 0:
        ctx.warn("Below 0 C plastics become brittle: no sharp corners, test an impact.")
    return min(1.0, (m.data.vicat - temp) / (m.data.vicat - _ROOM))


def _allowed(p: dict[str, Any], m: Stock, across: bool, ctx: Ctx) -> tuple[float, float]:
    """Allowable stress and safety factor used."""
    kind = choice(p, "load_type", ("short", "sustained", "cyclic"), "short")
    if (kind == "cyclic") != (p.get("cycles") is not None):
        raise _bad("load_type cyclic needs cycles, and cycles needs load_type cyclic.")
    if kind == "short":
        k = 1.0
    elif kind == "sustained":
        k = 0.25
        ctx.warn("Sustained load: 25 % of the short-time strength, a usual limit against creep.")
    else:
        n = need(p, "cycles", None)
        k = min(1.0, 0.1 * (2e6 / n) ** (1 / 5.5))
        ctx.warn(
            "Cyclic load: reference curve measured on PLA (10 % of the strength at 2 million cycles); test other plastics."
        )
    safety = number(p, "safety", None, 3.0 if across else 2.0)
    if safety < 1:
        raise _bad("params.safety must be at least 1.")
    base = m.strength_z if across else m.strength
    if across:
        _layer_note(p, ctx)
    return base * k * _heat(p, m, ctx) / safety, safety


def _mm(x: float, digits: int = 4) -> str:
    return f"{fmt_sig(x * 1e3, digits)} mm"


def _mpa(x: float) -> str:
    return f"{fmt_sig(x / 1e6, 3)} MPa"


def _force(x: float) -> str:
    return f"{x:.0f} N" if x >= 100 else f"{fmt_sig(x, 3)} N"


def _easy(force: float | None, ctx: Ctx) -> None:
    if force is not None and force > 100:
        ctx.warn(
            "More than about 100 N is hard to close by hand: smaller undercut, thinner or longer arm, smaller lead angle."
        )


def _set_units(ctx: Ctx, out: dict[str, Any], table: dict[Any, str]) -> None:
    ctx.units = {k: u for k, u in table.items() if out.get(k) is not None}


# ------------------------------------------------------------------ walls and layers

_USE = {"visual": 2, "functional": 3, "structural": 4, "impact": 5, "watertight": 5}


def _line(p: dict[str, Any]) -> tuple[float, float, float]:
    nozzle = number(p, "nozzle", "length", 4e-4)
    width = number(p, "line_width", "length", 1.125 * nozzle)
    layer = number(p, "layer_height", "length", 0.5 * nozzle)
    if layer > 0.8 * nozzle:
        raise _bad(
            f"A layer of {_mm(layer)} is too high for a nozzle of {_mm(nozzle)}: at most 75-80 % of the nozzle."
        )
    if not 0.6 * nozzle <= width <= 2 * nozzle or width <= layer:
        raise _bad(
            f"A line of {_mm(width)} is not possible with a nozzle of {_mm(nozzle)}: usual 1 to 1.5 times the nozzle."
        )
    return nozzle, width, layer


@op("print_wall", ("nozzle", "line_width", "layer_height", "thickness", "use"))
def _wall(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    nozzle, width, layer = _line(p)
    use = choice(p, "use", tuple(_USE), "functional")
    step = width - layer * (1 - math.pi / 4)
    wanted = _opt(p, "thickness", "length", 0.0)
    least = max(wanted, 2e-3 if use == "watertight" else 0.0)
    n = max(_USE[use], 1 + math.ceil((least - width) / step - 1e-9))
    if n > 1000:
        raise _bad("params.thickness is too large for a wall made of perimeters: use infill.")

    def thick(k: int) -> float:
        return width + (k - 1) * step

    out: dict[str, Any] = {
        "perimeters": n,
        "wall": thick(n),
        "line_width": width,
        "line_spacing": step,
        "layer_height": layer,
        "walls": [[k, thick(k)] for k in range(1, max(n, 6) + 1)],
        "solid_layers": math.ceil(thick(n) / layer - 1e-9),
        "pin_min": 4 * width,
        "hole_min": 5 * nozzle,
        "raised_detail_min": 2 * width,
    }
    _set_units(
        ctx,
        out,
        dict.fromkeys(
            (
                "wall",
                "line_width",
                "line_spacing",
                "layer_height",
                "pin_min",
                "hole_min",
                "raised_detail_min",
            ),
            "m",
        )
        | {"walls": "[perimeters, m]"},
    )
    ctx.formula = "spacing = line width - layer (1 - pi/4); wall of n perimeters = line width + (n - 1) spacing"
    ctx.formatted = sentence(
        [
            f"draw the wall {_mm(thick(n), 3)} thick, {n} full perimeters",
            f"closed top and bottom with {out['solid_layers']} layers of {_mm(layer)}",
            f"pins from {_mm(out['pin_min'], 2)}, holes from {_mm(out['hole_min'], 2)}",
        ]
    )
    if wanted and thick(n) - wanted > 0.25 * step:
        ctx.warn(
            f"{_mm(wanted)} is not a whole number of perimeters: it would leave a gap or a weak thin line. Use a value of walls."
        )
    if use == "watertight":
        ctx.warn(
            "Watertight: print slowly and hot, test with water for a day; a seal goes on a printed face, not on the layer lines."
        )
    ctx.warn(
        "For strength add perimeters before infill: the material far from the centre carries the load."
    )
    return out


# ------------------------------------------------------------------ holes and fits

_FIT = {"press": -8e-5, "snug": 1e-4, "sliding": 2.5e-4, "free": 4e-4, "print_in_place": 6e-4}
_MOVING = ("sliding", "free", "print_in_place")


@op(
    "print_hole",
    (
        "d",
        "fit",
        "material",
        "clearance",
        "hole_error",
        "shaft",
        "shaft_error",
        "axis",
        "layer_height",
        "scatter",
    ),
)
def _hole(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d = need(p, "d", "length")
    fit = choice(p, "fit", tuple(_FIT), "sliding")
    m = _family(p)
    extra = _PLASTICS[m].clearance if fit in _MOVING else 0.0
    gap = qty(p, "clearance", "length", need=False, positive=False)
    gap = _FIT[fit] + extra if gap is None else gap
    err = qty(p, "hole_error", "length", need=False, positive=False)
    small = 2e-4 if err is None else err
    printed = choice(p, "shaft", ("bought", "printed"), "bought") == "printed"
    if not printed and p.get("shaft_error") is not None:
        raise _bad("shaft_error is for shaft printed.")
    big = qty(p, "shaft_error", "length", need=False, positive=False) or 0.0
    axis = choice(p, "axis", ("vertical", "horizontal"), "vertical")
    layer = number(p, "layer_height", "length", 2e-4)
    scatter = _opt(p, "scatter", "length", 1e-4)
    cad = d + gap + small
    if cad <= 0:
        raise _bad("The hole disappears: check clearance and hole_error.")
    out: dict[str, Any] = {
        "hole_cad": cad,
        "clearance": gap,
        "clearance_min": gap - scatter,
        "clearance_max": gap + scatter,
        "hole_error": small,
        "test_holes": [cad + k * 4e-5 for k in range(-3, 4)],
    }
    text = [f"draw the hole {_mm(cad)}", f"expected clearance {_mm(gap, 3)} on the diameter"]
    if printed:
        out["shaft_cad"] = d - big
        text.append(f"draw the shaft {_mm(d - big)}")
    if axis == "horizontal":
        # tangents at 45 degrees meet at r sqrt(2); the flat roof is one layer above the circle
        out |= {
            "teardrop_top": cad / math.sqrt(2),
            "flat_roof": cad / 2 + layer,
            "flat_roof_width": 2 * (cad / math.sqrt(2) - cad / 2 - layer),
        }
        if out["flat_roof_width"] <= 0:
            out["flat_roof_width"] = 0.0
        text.append(
            f"horizontal axis: teardrop with the tip {_mm(out['teardrop_top'], 3)} above the centre, cut flat at "
            f"{_mm(out['flat_roof'], 3)}"
        )
    _set_units(ctx, out, dict.fromkeys(out, "m"))
    ctx.formula = "drawn hole = nominal diameter + clearance + error of the printed hole (all on the diameter)"
    ctx.formatted = sentence(text)
    if err is None:
        ctx.warn(
            "hole_error not given: 0.2 mm. Printed holes come out 0.1 to 0.4 mm small: print the test_holes, measure them and "
            "give the real value."
        )
    if fit in _MOVING and gap - scatter <= 0:
        ctx.warn(
            "With the scatter of the printer the parts can seize: more clearance or a measured hole_error."
        )
    if fit == "print_in_place" and gap / 2 < 2 * layer:
        ctx.warn("Printed in place: leave at least two layers on each side, or the parts weld.")
    if d < 2e-3:
        ctx.warn("Below 2 mm print a smaller hole and drill it.")
    return out


# ------------------------------------------------------------------ screws, inserts and nuts

# d mm: (hole, length, wall around) of common knurled inserts pressed with heat; finished hole
_INSERT = {
    2.0: (3.2, 3.0, 1.3),
    2.5: (4.0, 4.0, 1.6),
    3.0: (4.0, 5.7, 1.6),
    4.0: (5.6, 8.1, 2.1),
    5.0: (6.4, 9.5, 2.6),
    6.0: (8.0, 12.7, 3.3),
}
# d mm: across flats and height of the nut (ISO 4032), clearance hole (ISO 273 medium), washer (ISO 7089)
_NUT = {
    2.0: (4.0, 1.6, 2.4, 5.0),
    2.5: (5.0, 2.0, 2.9, 6.0),
    3.0: (5.5, 2.4, 3.4, 7.0),
    4.0: (7.0, 3.2, 4.5, 9.0),
    5.0: (8.0, 4.7, 5.5, 10.0),
    6.0: (10.0, 5.2, 6.6, 12.0),
    8.0: (13.0, 6.8, 9.0, 16.0),
    10.0: (16.0, 8.4, 11.0, 20.0),
    12.0: (18.0, 10.8, 13.5, 24.0),
}


def _size(p: dict[str, Any]) -> tuple[float, float]:
    """Diameter and coarse pitch in m of "M4"."""
    raw = p.get("size")
    text = raw.strip().upper().removeprefix("M") if isinstance(raw, str) else ""
    pitch = _PITCH.get(text.removesuffix(".0"))
    if pitch is None:
        raise _bad('params.size: a coarse ISO thread, "M4".', '{"size": "M4"}')
    return float(text) * 1e-3, pitch * 1e-3


@op(
    "print_screw",
    (
        "size",
        "method",
        "engagement",
        "force",
        "axis",
        "hole_error",
        "friction",
        "insert_diameter",
        "insert_length",
        *_OWN,
        *_LOAD,
    ),
)
def _screw(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, pitch = _size(p)
    size = f"M{d * 1e3:g}"
    how = choice(p, "method", ("self_tapping", "insert", "nut", "through"), "self_tapping")
    m = _stock(p, ctx)
    across = choice(p, "axis", ("vertical", "horizontal"), "vertical") == "horizontal"
    err = _opt(p, "hole_error", "length", 2e-4)
    allow, safety = _allowed(p, m, across, ctx)
    ultimate = m.strength_z if across else m.strength
    if how != "insert" and (p.get("insert_diameter") or p.get("insert_length")):
        raise _bad("insert_diameter and insert_length are for method insert.")
    out: dict[str, Any] = {}
    if how in ("nut", "through") and d * 1e3 not in _NUT:
        raise _bad(f"method {how}: sizes from M2 to M12.")
    if how == "self_tapping":
        dp = d - 0.649519 * pitch
        L = number(p, "engagement", "length", 2.5 * dp)
        area = math.pi * dp * L
        hole, depth, boss = dp, L + 2 * pitch, 2.5 * d
        f = number(p, "friction", None, 0.3)
        # friction in the thread, friction under the head on a steel washer (0.2), slope of the thread
        arm = dp / 2 * (f + 0.2 + pitch / (math.pi * dp))
        strip = ultimate / 2 * area * arm
        out |= {"stripping_torque": strip, "tightening_torque": strip / 2}
        if L / dp > 2.5025:
            ctx.warn(
                "Beyond 2.5 diameters of engagement the first threads carry the load: little is gained."
            )
        if L / d < 1.5:
            ctx.warn("Short engagement: use 2 to 2.5 diameters.")
        ctx.warn(
            "For a joint opened often use an insert or a nut: the thread in the plastic wears."
        )
    elif how == "insert":
        row = _INSERT.get(d * 1e3)
        if row is None and (p.get("insert_diameter") is None or p.get("insert_length") is None):
            raise _bad(
                "This size is not in the table (M2 to M6): give insert_diameter (its hole) and insert_length."
            )
        a, b, wall = row or (0.0, 0.0, 0.0)
        hole = number(p, "insert_diameter", "length", a * 1e-3)
        L = number(p, "insert_length", "length", b * 1e-3)
        wall = wall * 1e-3 or 0.4 * hole
        area = 0.5 * math.pi * hole * L
        depth, boss = L + 1e-3, hole + 2 * wall
        ctx.warn(
            "Inserts of another maker have another hole: read their sheet. Press them straight, 10-20 C above the printing "
            "temperature."
        )
    elif how == "nut":
        flats, height, clear, _ = (x * 1e-3 for x in _NUT[d * 1e3])
        L = number(p, "engagement", "length", 2 * height)
        hole, depth = clear, height
        face = math.sqrt(3) / 2 * flats**2 - math.pi / 4 * clear**2
        area = min(
            2 * math.sqrt(3) * flats * L, 2 * face
        )  # shear at half the strength, or crushing
        pocket = flats + err
        boss = pocket * 2 / math.sqrt(3) + 4e-3
        out |= {"pocket_flats": pocket, "pocket_corners": pocket * 2 / math.sqrt(3)}
        out["limited_by"] = "crushing" if area == 2 * face else "shear"
    else:
        _, _, clear, washer = (x * 1e-3 for x in _NUT[d * 1e3])
        hole, depth, boss = clear, None, washer + 2e-3
        area = 2 * math.pi / 4 * (washer**2 - clear**2)
        out |= {"washer": washer, "tightening_torque": 0.2 * allow / 2 * area * d}
        if p.get("load_type") != "sustained":
            ctx.warn(
                "A tightened screw presses for years: use load_type sustained, a wide washer, or a metal sleeve "
                "that takes the force."
            )
    out = {
        "hole": hole,
        "hole_cad": hole + err,
        "depth": depth,
        "boss_diameter": boss,
        "force_ultimate": ultimate / 2 * area,
        "force_allowed": allow / 2 * area,
        "safety": safety,
        **out,
    }
    if depth is None:
        del out["depth"]
    text = [
        f"{size} {how.replace('_', ' ')}: draw the hole {_mm(out['hole_cad'])}",
        f"boss at least {_mm(boss, 3)}",
        f"allowed force {_force(out['force_allowed'])}, failure about {_force(out['force_ultimate'])}",
    ]
    if "tightening_torque" in out:
        text.append(f"tighten to at most {fmt_sig(out['tightening_torque'], 2)} Nm")
    if p.get("force") is not None:
        out["utilisation"] = need(p, "force", "force") / out["force_allowed"]
        ok = out["utilisation"] <= 1
        out["ok"] = ok
        text.append(
            f"use {fmt_sig(100 * out['utilisation'], 3)} % of the allowed force: {'ok' if ok else 'NOT enough'}"
        )
    _set_units(
        ctx,
        out,
        dict.fromkeys(
            ("hole", "hole_cad", "depth", "boss_diameter", "pocket_flats", "pocket_corners", "washer"), "m"
        )
        | dict.fromkeys(("force_ultimate", "force_allowed"), "N")
        | dict.fromkeys(("stripping_torque", "tightening_torque"), "Nm"),
    )  # fmt: skip
    ctx.formula = {
        "self_tapping": "F = tau pi Dp L, tau = strength / 2; T = F Dp/2 (f_thread + f_head + pitch / (pi Dp)); tighten to T / 2",
        "insert": "F = tau pi D (0.5 L), tau = strength / 2",
        "nut": "F = the smaller of tau x hexagon perimeter x cover and strength x face of the nut",
        "through": "F = strength x area under the washer; T = 0.2 F d",
    }[how]
    ctx.formatted = sentence(text)
    if across:
        ctx.warn(
            "Hole with a horizontal axis: the screw opens the layers. Better vertical, or a nut."
        )
    return out


@op(
    "print_thread",
    ("size", "clearance", "engagement", "force", "print", "layer_height", *_OWN, *_LOAD),
)
def _thread(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, pitch = _size(p)
    m = _stock(p, ctx)
    upright = choice(p, "print", ("upright", "lying"), "upright") == "upright"
    layer = number(p, "layer_height", "length", 2e-4)
    c = _opt(p, "clearance", "length", 3e-4 + m.data.clearance / 2)
    d2, d1, d3 = d - 0.649519 * pitch, d - 1.082532 * pitch, d - 1.226869 * pitch
    L = number(p, "engagement", "length", d)
    flank = 1 / math.sqrt(3)
    bolt_width = pitch / 2 + flank * (d2 - d1 - c)
    nut_width = pitch / 2 + flank * (d - d2 - c)
    core = d3 - c / 2
    if min(bolt_width, nut_width) <= 0 or core <= 0:
        raise _bad("The clearance is larger than the thread: a coarser thread, or less clearance.")
    side, safety = _allowed(p, m, False, ctx)
    pull = _allowed(p, m, True, ctx)[0] if upright else side
    ultimate = m.strength_z if upright else m.strength
    tension = math.pi / 4 * core**2
    bolt = math.pi * d1 * L / pitch * bolt_width
    nut = math.pi * d * L / pitch * nut_width
    limits = {
        "force_core": pull * tension,
        "force_bolt_thread": side / 2 * bolt,
        "force_nut_thread": side / 2 * nut,
    }
    weak = min(limits, key=lambda k: limits[k])
    out: dict[str, Any] = {
        "external_diameter": d - c,
        "internal_minor_diameter": d1,
        "core_diameter": core,
        **limits,
        "force_allowed": limits[weak],
        "limited_by": weak.removeprefix("force_").replace("_", " "),
        "core_break_force": ultimate * tension,
        "core_twist_torque": ultimate / 2 * math.pi * core**3 / 16,
        "layers_per_pitch": pitch / layer,
        "safety": safety,
    }
    text = [
        f"draw the screw {_mm(d - c)} outside with the clearance taken from the whole profile, the nut nominal",
        f"allowed pull {_force(limits[weak])}, limited by {out['limited_by']}",
    ]
    if p.get("force") is not None:
        out["utilisation"] = need(p, "force", "force") / limits[weak]
        out["ok"] = out["utilisation"] <= 1
        text.append("ok" if out["ok"] else "NOT enough")
    _set_units(
        ctx,
        out,
        dict.fromkeys(("external_diameter", "internal_minor_diameter", "core_diameter"), "m")
        | dict.fromkeys((*limits, "force_allowed", "core_break_force"), "N")
        | {"core_twist_torque": "Nm"},
    )
    ctx.formula = (
        "core F = strength pi/4 d_core^2 (between the layers when upright); threads F = strength/2 x stripping area of "
        "FED-STD-H28 with the clearance; twist T = strength/2 pi d_core^3 / 16"
    )
    ctx.formatted = sentence(text)
    if d < 8e-3:
        ctx.warn(
            "Printed threads below M8 are weak and rough: a metal insert, a nut, or a tapped hole."
        )
    if upright and pitch < 4 * layer:
        ctx.warn("Fewer than 4 layers for each turn: a thinner layer or a coarser thread.")
    if upright:
        ctx.warn(
            "Upright screws break between two layers: print the screw lying on a flat cut on its side."
        )
    return out


# ------------------------------------------------------------------ snap fits

_TAPER = {"none": 0.67, "half_thickness": 1.09, "quarter_width": 0.86}


def _strain_limit(p: dict[str, Any], m: Stock, upright: bool) -> float:
    if p.get("strain_limit") is not None:
        return within(p, "strain_limit", 0.0, 1.0)
    if m.name == "custom":
        raise _bad(
            "material custom: give strain_limit (0.7 of the yield strain, 0.42 when opened often)."
        )
    top = m.data.strain_z if upright else m.data.yield_strain
    often = choice(p, "use", ("once", "often"), "often") == "often"
    return top * 0.7 * (0.6 if often else 1.0)


def _push(force: float, angle: float, friction: float) -> float | None:
    """Axial force on a slope; None when it locks."""
    t = math.tan(math.radians(angle))
    return None if angle >= 90 or friction * t >= 1 else force * (friction + t) / (1 - friction * t)


def _angles(p: dict[str, Any]) -> tuple[float, float, float]:
    lead = within(p, "lead_angle_deg", 0.0, 80.0, 30.0)
    back = within(p, "return_angle_deg", 0.0, 90.0, 45.0)
    return lead, back, _opt(p, "friction", None, 0.4)


_SNAP = ("lead_angle_deg", "return_angle_deg", "friction", "use", "strain_limit", "print")


@op(
    "snap_arm",
    ("length", "thickness", "undercut", "width", "arms", "taper", *_SNAP, "material", "E"),
)
def _arm(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m = _stock(p, ctx, False)
    upright = choice(p, "print", ("lying", "upright"), "lying") == "upright"
    limit = _strain_limit(p, m, upright)
    taper = choice(p, "taper", tuple(_TAPER), "none")
    c = _TAPER[taper]
    L, h, y = (qty(p, k, "length", need=False) for k in ("length", "thickness", "undercut"))
    missing = [k for k, v in (("length", L), ("thickness", h), ("undercut", y)) if v is None]
    if len(missing) > 1:
        raise _bad(
            "Give at least two of length, thickness and undercut: the third is found (thickness at most 1/8 of the length).",
            '{"material": "PETG", "length": [20, "mm"], "undercut": [1, "mm"], "width": [8, "mm"]}',
        )
    if L is None:
        assert h is not None and y is not None
        L = max(5 * h, math.sqrt(y * h / (c * limit)))
    elif h is None:
        assert y is not None
        h = min(L / 8, c * limit * L**2 / y)
    elif y is None:
        y = c * limit * L**2 / h
    b = number(p, "width", "length", 4 * h)
    n = integer(p, "arms") if p.get("arms") is not None else 1
    strain = y * h / (c * L**2)
    force = b * h**2 / 6 * m.E * strain / L
    lead, back, mu = _angles(p)
    close, open_ = _push(force, lead, mu), _push(force, back, mu)
    out: dict[str, Any] = {
        "length": L,
        "thickness": h,
        "undercut": y,
        "width": b,
        "strain": strain,
        "strain_limit": limit,
        "undercut_max": c * limit * L**2 / h,
        "thickness_max": c * limit * L**2 / y,
        "length_min": math.sqrt(y * h / (c * limit)),
        "bending_force": force,
        "closing_force": None if close is None else n * close,
        "opening_force": None if open_ is None else n * open_,
        "root_fillet": h / 2,
        "ok": strain <= limit * (1 + 1e-9),
    }
    _set_units(
        ctx,
        out,
        dict.fromkeys(
            ("length", "thickness", "undercut", "width", "undercut_max", "thickness_max", "length_min", "root_fillet"), "m"
        )
        | dict.fromkeys(("bending_force", "closing_force", "opening_force"), "N"),
    )  # fmt: skip
    ctx.formula = (
        f"strain = undercut x thickness / ({c:g} length^2); P = width thickness^2 / 6 x E strain / length; closing and opening "
        "force = P (f + tan a) / (1 - f tan a), for all the arms"
    )
    ctx.formatted = sentence(
        [
            f"arm {_mm(L, 3)} long, {_mm(h, 3)} thick at the root, {_mm(b, 3)} wide, undercut {_mm(y, 3)}",
            f"strain {fmt_sig(100 * strain, 3)} % of {fmt_sig(100 * limit, 3)} % allowed: "
            + ("ok" if out["ok"] else f"it breaks, make it at least {_mm(out['length_min'], 3)} long"),
            "it does not close: smaller lead_angle_deg"
            if close is None
            else f"it closes with {_force(n * close)}",
            "it does not open by pulling" if open_ is None else f"opens with {_force(n * open_)}",
        ]
    )  # fmt: skip
    if upright:
        ctx.warn(
            "Arm printed upright: bending opens the layers, the worst case. Print it lying, or use another plastic."
        )
    if L / h < 5:
        ctx.warn(
            "Arm shorter than 5 times its thickness: the wall bends too and the formula is only approximate."
        )
    if m.name == "PLA" and p.get("use", "often") == "often":
        ctx.warn("PLA is brittle and creeps: for a snap opened often prefer PETG, ABS or ASA.")
    _easy(out["closing_force"], ctx)
    ctx.warn(
        "The arm must be free of stress when closed, and must be solid: only perimeters, no infill."
    )
    return out


@op(
    "snap_ring",
    ("d", "wall", "undercut", "elastic", "distance_from_end", *_SNAP, "material", "E"),
)
def _ring(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m = _stock(p, ctx, False)
    d, t = need(p, "d", "length"), need(p, "wall", "length")
    upright = choice(p, "print", ("lying", "upright"), "lying") == "upright"
    limit = _strain_limit(p, m, upright)
    y = number(p, "undercut", "length", limit * d)
    outer = choice(p, "elastic", ("outer", "inner"), "outer") == "outer"
    if not outer and 2 * t >= d:
        raise _bad("params.wall of the inner ring must be less than half of d.")
    ratio = (d + 2 * t) / d if outer else d / (d - 2 * t)
    w = (ratio**2 + 1) / (ratio**2 - 1)
    x = 0.62 * math.sqrt((ratio - 1) / (ratio + 1)) / (w + _NU if outer else w - _NU)
    far = 1.8 * math.sqrt(d * t)
    place = 1 + 2 * min(1.0, _opt(p, "distance_from_end", "length", 0.0) / far)
    force = y * d * m.E * x * place
    lead, back, mu = _angles(p)
    close, open_ = _push(force, lead, mu), _push(force, back, mu)
    strain = y / d
    out: dict[str, Any] = {
        "undercut": y,
        "undercut_max": limit * d,
        "strain": strain,
        "strain_limit": limit,
        "geometry_factor": x,
        "position_factor": place,
        "radial_force": force,
        "closing_force": close,
        "opening_force": open_,
        "ok": strain <= limit * (1 + 1e-9),
    }
    _set_units(
        ctx,
        out,
        {"undercut": "m", "undercut_max": "m"}
        | dict.fromkeys(("radial_force", "closing_force", "opening_force"), "N"),
    )
    ctx.formula = (
        "strain = undercut / d (undercut on the diameter); P = undercut d E X, 3 times more far from the end; closing and "
        "opening force = P (f + tan a) / (1 - f tan a)"
    )
    ctx.formatted = sentence(
        [
            f"undercut {_mm(y, 3)} on the diameter, at most {_mm(limit * d, 3)}: "
            + ("ok" if out["ok"] else "it breaks"),
            "it does not close: smaller lead_angle_deg"
            if close is None
            else f"pushed straight it closes with {_force(close)}",
            "it does not open by pulling" if open_ is None else f"opens with {_force(open_)}",
        ]
    )
    _easy(close, ctx)
    ctx.warn(
        "Pushed on one side first, a lid closes with much less force. Slots in the ring make it softer: then use snap_arm."
    )
    if upright:
        ctx.warn(
            "print upright means that the axis of the ring is horizontal: the ring opens the layers. Print it with "
            "the axis vertical."
        )
    if y < 2e-4:
        ctx.warn("Undercut below 0.2 mm: smaller than the error of the printer, it will not hold.")
    return out


# ------------------------------------------------------------------ strength


def _properties(b: float, h: float, wall: float, density: float, round_: bool) -> list[float]:
    """Area and second moment of the perimeters plus the infill, reduced to the solid plastic."""

    def one(bb: float, hh: float) -> tuple[float, float]:
        if round_:
            return math.pi / 4 * bb**2, math.pi / 64 * bb**4
        return bb * hh, bb * hh**3 / 12

    a, i = one(b, h)
    if 2 * wall >= min(b, h):
        return [a, i]
    ac, ic = one(b - 2 * wall, h - 2 * wall)
    k = density**2
    return [a - ac + k * ac, i - ic + k * ic]


@op(
    "print_strength",
    (
        "load",
        "force",
        "arm",
        "support",
        "b",
        "h",
        "d",
        "wall",
        "infill",
        "layers",
        "stress_concentration",
        *_OWN,
        *_LOAD,
    ),
)
def _strength(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "load", ("bending", "tension"), "bending")
    F = need(p, "force", "force")
    m = _stock(p, ctx)
    round_ = p.get("d") is not None
    if round_ == (p.get("b") is not None or p.get("h") is not None):
        raise _bad("Section: b and h (height, in the direction of the force), or d if round.")
    b = need(p, "d" if round_ else "b", "length")
    h = b if round_ else need(p, "h", "length")
    wall = number(p, "wall", "length", max(b, h))
    density = share(p, "infill", 1.0)
    if (density < 1) and p.get("wall") is None:
        raise _bad("With infill below 1 give wall, the thickness of the perimeters.")
    across = choice(p, "layers", ("along", "across"), "along") == "across"
    kt = number(p, "stress_concentration", None, 1.0)
    if kt < 1:
        raise _bad("params.stress_concentration is at least 1.")
    allow, safety = _allowed(p, m, across, ctx)
    A, inertia = _properties(b, h, wall, density, round_)
    out: dict[str, Any] = {}
    E = m.E * (0.5 if p.get("load_type") == "sustained" else 1.0)
    if kind == "bending":
        L = need(p, "arm", "length")
        ends = choice(p, "support", ("cantilever", "two_ends"), "cantilever")
        M, coeff = (F * L, 3) if ends == "cantilever" else (F * L / 4, 48)
        stress = kt * M * h / 2 / inertia
        out["deflection"] = F * L**3 / (coeff * E * inertia)
        if not round_:
            out["height_if_solid"] = math.sqrt(6 * kt * M / (b * allow))
    else:
        if p.get("arm") is not None or p.get("support") is not None:
            raise _bad("arm and support are for load bending.")
        stress = kt * F / A
    full = _properties(b, h, max(b, h), 1.0, round_)
    out = {
        "stress": stress,
        "allowable_stress": allow,
        "utilisation": stress / allow,
        "force_max": F * allow / stress,
        "safety": safety,
        "stiffness_share": (inertia / full[1]) if kind == "bending" else A / full[0],
        "ok": stress <= allow * (1 + 1e-9),
        **out,
    }
    _set_units(
        ctx,
        out,
        {
            "stress": "Pa",
            "allowable_stress": "Pa",
            "force_max": "N",
            "deflection": "m",
            "height_if_solid": "m",
        },
    )
    ctx.formula = (
        "section = perimeters + infill x density^2 (Gibson-Ashby); stress = K M (h/2) / I or K F / A; allowable = strength in or "
        "across the layers x duration x temperature / safety"
    )
    ctx.formatted = sentence(
        [
            f"stress {_mpa(stress)} of {_mpa(allow)} allowed ({'across' if across else 'along'} the layers): "
            + ("ok" if out["ok"] else "NOT enough"),
            f"largest force {_force(out['force_max'])} with safety {fmt_sig(safety, 3)}",
            *([f"deflection {_mm(out['deflection'], 3)}"] if kind == "bending" else []),
        ]
    )
    if kt == 1:
        ctx.warn(
            "stress_concentration is 1: a corner without a fillet at the root doubles the stress or worse. Fillet of at least "
            "half the thickness, or give the factor."
        )
    if across:
        ctx.warn(
            "The load opens the layers: turn the part so that they run along the load, or put a screw through it."
        )
    return out


@op(
    "print_orientation",
    ("sigma_x", "sigma_y", "sigma_z", "tau_xy", "tau_yz", "tau_xz", *_OWN, *_LOAD),
)
def _orientation(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m = _stock(p, ctx)
    v = [
        qty(p, k, "pressure", need=False, positive=False) or 0.0
        for k in ("sigma_x", "sigma_y", "sigma_z", "tau_xy", "tau_yz", "tau_xz")
    ]
    if not any(v):
        raise _bad(
            "Give the stresses at the most loaded point: sigma_x, sigma_y, sigma_z, tau_xy, tau_yz, tau_xz.",
            '{"sigma_x": [12, "MPa"], "tau_xy": [3, "MPa"], "material": "PETG"}',
        )
    s = np.array([[v[0], v[3], v[5]], [v[3], v[1], v[4]], [v[5], v[4], v[2]]])
    own = {**p, "safety": number(p, "safety", None, 2.0)}
    inside = _allowed(own, m, False, ctx)[0]
    between = _allowed({**p, "safety": number(p, "safety", None, 3.0)}, m, True, ctx)[0]
    dev = s - np.trace(s) / 3 * np.eye(3)
    mises = math.sqrt(1.5 * float((dev * dev).sum()))

    def use(n: Any) -> dict[str, float]:
        t = s @ n
        opening = float(n @ t)
        shear = math.sqrt(max(0.0, float(t @ t) - opening**2))
        layers = math.hypot(max(opening, 0.0) / between, shear / (between / 2))
        return {
            "opening_stress": opening,
            "sliding_stress": shear,
            "utilisation": max(layers, mises / inside),
        }

    axes = {name: use(np.eye(3)[i]) for i, name in enumerate("xyz")}
    best = min(axes, key=lambda k: axes[k]["utilisation"])
    vals, vec = np.linalg.eigh(s)
    ideal = vec[:, int(np.argmin(vals))]
    ideal = ideal * (1 if ideal[int(np.argmax(np.abs(ideal)))] > 0 else -1)
    out: dict[str, Any] = {
        "best_vertical_axis": best,
        "axes": axes,
        "ideal_vertical_direction": [float(x) for x in ideal],
        "ideal_utilisation": use(ideal)["utilisation"],
        "von_mises": mises,
        "ok": axes[best]["utilisation"] <= 1,
    }
    ctx.units = {"von_mises": "Pa", "axes": "stresses in Pa"}
    ctx.formula = (
        "stress on the layers with normal n: opening = n S n, sliding = |S n| without it; "
        "sqrt((opening / allowed)^2 + (sliding / (allowed / 2))^2), pressed layers do not open; in the layers von Mises"
    )
    ctx.formatted = sentence(
        [
            f"print with the {best} axis vertical: use {fmt_sig(100 * axes[best]['utilisation'], 3)} % of the allowed stress",
            "others: "
            + ", ".join(
                f"{k} {fmt_sig(100 * a['utilisation'], 3)} %" for k, a in axes.items() if k != best
            ),
        ]
    )
    ctx.warn(
        "Only strength: check also supports, overhangs and which face must be smooth (print_overhang)."
    )
    return out


# ------------------------------------------------------------------ press fits


@op(
    "print_press_fit",
    (
        "d",
        "D_o",
        "L",
        "interference",
        "axis",
        "friction",
        "E_shaft",
        "retained",
        "scatter",
        *_OWN,
        "temperature",
        "safety",
    ),
)
def _press(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, Do, L = (need(p, k, "length") for k in ("d", "D_o", "L"))
    if Do <= d:
        raise _bad("D_o (outside of the hub) must be larger than d.")
    m = _stock(p, ctx)
    across = choice(p, "axis", ("vertical", "horizontal"), "vertical") == "horizontal"
    allow, safety = _allowed(p, m, across, ctx)
    Es = number(p, "E_shaft", "pressure", 200e9)
    nus = 0.3 if Es > 20e9 else _NU
    w = (Do**2 + d**2) / (Do**2 - d**2)
    soft = (w + _NU) / m.E + (1 - nus) / Es
    top = allow / w * d * soft
    i = number(p, "interference", "length", top)
    pressure = i / (d * soft)
    f = _opt(p, "friction", None, 0.2)
    keep = share(p, "retained", 0.5)
    scatter = _opt(p, "scatter", "length", 1e-4)
    axial = f * pressure * math.pi * d * L
    out: dict[str, Any] = {
        "interference": i,
        "interference_max": top,
        "pressure": pressure,
        "hoop_stress": pressure * w,
        "allowable_stress": allow,
        "push_in_force": axial,
        "holding_force": keep * axial,
        "holding_torque": keep * axial * d / 2,
        "safety": safety,
        "ok": i <= top * (1 + 1e-9),
        "printable": top >= scatter,
    }
    _set_units(
        ctx,
        out,
        {"interference": "m", "interference_max": "m", "holding_torque": "Nm"}
        | dict.fromkeys(("pressure", "hoop_stress", "allowable_stress"), "Pa")
        | dict.fromkeys(("push_in_force", "holding_force"), "N"),
    )
    ctx.formula = (
        "W = (D_o^2 + d^2) / (D_o^2 - d^2); interference = d hoop / W x ((W + nu) / E + (1 - nu_s) / E_s); "
        "F = f p pi d L; T = F d / 2, times the share left after creep"
    )
    ctx.formatted = sentence(
        [
            f"interference {_mm(i, 3)} on the diameter, at most {_mm(top, 3)}: "
            + ("ok" if out["ok"] else "the hub cracks"),
            f"after creep it holds {_force(out['holding_force'])} and {fmt_sig(out['holding_torque'], 3)} Nm",
        ]
    )
    if not out["printable"]:
        ctx.warn(
            f"The allowed interference is smaller than the scatter of the printer ({_mm(scatter)}): use thin ribs that crush, a "
            "flat on the shaft with a screw, or glue."
        )
    ctx.warn(
        f"Plastic relaxes: {fmt_sig(100 * keep, 3)} % of the force is left in time (retained). For a torque use a flat, "
        "a key or a screw."
    )
    if across:
        ctx.warn(
            "Hole with a horizontal axis: the hub splits between the layers. Print it with the axis vertical."
        )
    return out


# ------------------------------------------------------------------ size and temperature


@op(
    "print_size",
    (
        "size",
        "material",
        "shrinkage",
        "drawn",
        "measured",
        "T_min",
        "T_max",
        "T_assembly",
        "alpha",
        "alpha_other",
    ),
)
def _dimension(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    size = need(p, "size", "length")
    data = _PLASTICS[_family(p)]
    if (p.get("drawn") is None) != (p.get("measured") is None):
        raise _bad("drawn and measured go together: a test piece of at least 100 mm.")
    if p.get("drawn") is not None:
        if p.get("shrinkage") is not None:
            raise _bad("Give shrinkage, or drawn and measured.")
        drawn = need(p, "drawn", "length")
        shrink = 1 - need(p, "measured", "length") / drawn
        if abs(shrink) > 0.05:
            raise _bad("The test piece differs by more than 5 %: check the measures.")
        if drawn < 0.08:
            ctx.warn("Short test piece: use at least 100 mm, or the error of the edges counts.")
    else:
        shrink = _opt(p, "shrinkage", None, data.shrinkage)
        if shrink >= 0.05:
            raise _bad("params.shrinkage is a share: 0.005 for 0.5 %.")
        if p.get("shrinkage") is None:
            ctx.warn(
                "Shrinkage of the table: usual values PLA 0.2-0.5 %, PETG 0.3-0.8 %, ABS and ASA 0.4-2 %. "
                "Measure a piece of 100 mm."
            )
    out: dict[str, Any] = {
        "shrinkage": shrink,
        "scale": 1 / (1 - shrink),
        "cad_size": size / (1 - shrink),
        "correction": size / (1 - shrink) - size,
    }
    text = [
        f"draw or scale to {_mm(out['cad_size'], 6)} (factor {fmt_sig(out['scale'], 6)}) for {_mm(size, 6)}"
    ]
    temps = [p.get(k) is not None for k in ("T_min", "T_max")]
    if any(temps):
        if not all(temps):
            raise _bad("Give T_min and T_max together, in C.")
        lo, hi = (need(p, k, None, positive=False) for k in ("T_min", "T_max"))
        at = 20.0 if p.get("T_assembly") is None else need(p, "T_assembly", None, positive=False)
        if hi < lo:
            raise _bad("T_max must be at least T_min.")
        a = number(p, "alpha", "thermal_expansion", data.alpha)
        da = a - _opt(p, "alpha_other", "thermal_expansion", 0.0)
        grow, less = size * da * (hi - at), size * da * (at - lo)
        out |= {
            "movement_hot": grow,
            "movement_cold": -less,
            "slot_length_extra": abs(size * da) * (hi - lo),
        }
        text.append(
            f"against the other part it moves {_mm(grow, 3)} hot and {_mm(-less, 3)} cold: slots "
            f"{_mm(out['slot_length_extra'], 3)} longer than the screw"
        )
        if hi >= data.softening:
            ctx.warn(f"At {hi:g} C this plastic softens ({data.softening:g} C).")
    elif any(p.get(k) is not None for k in ("T_assembly", "alpha", "alpha_other")):
        raise _bad("alpha, alpha_other and T_assembly need T_min and T_max.")
    _set_units(
        ctx,
        out,
        dict.fromkeys(
            ("cad_size", "correction", "movement_hot", "movement_cold", "slot_length_extra"), "m"
        ),
    )
    ctx.formula = "drawn = wanted / (1 - shrinkage), shrinkage = 1 - measured / drawn; movement = size (alpha - alpha_other) dT"
    ctx.formatted = sentence(text)
    ctx.warn(
        "Correct in one place only: in the drawing or in the slicer. Holes need also hole_error (print_hole)."
    )
    return out


# ------------------------------------------------------------------ overhangs and bridges

_BRIDGE = {"PLA": (0.025, 0.06), "PETG": (0.01, 0.02), "ABS": (0.01, 0.03), "ASA": (0.01, 0.03), "PC": (0.01, 0.02)}  # fmt: skip


@op(
    "print_overhang",
    ("angle_deg", "bridge", "material", "nozzle", "line_width", "layer_height", "limit_deg"),
)
def _overhang(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    name = choice(p, "material", tuple(_BRIDGE), "PLA")
    _, width, layer = _line(p)
    base = within(p, "limit_deg", 0.0, 80.0, 50.0 if name == "PLA" else 45.0)
    # the limits are known for a layer of 0.2 mm and a line of 0.45 mm: the same share of the line may hang
    hang = 0.2 / 0.45 * math.tan(math.radians(base))
    top = min(75.0, math.degrees(math.atan(hang * width / layer)))
    clean, longest = _BRIDGE[name]
    out: dict[str, Any] = {
        "angle_max_deg": top,
        "bridge_clean": clean,
        "bridge_max": longest,
        "foot_chamfer": max(3e-4, 1.5 * layer),
    }
    text = []
    if p.get("angle_deg") is not None:
        a = within(p, "angle_deg", -1e-12, 90.0)
        slope = math.tan(math.radians(a))
        flat = a > 89.999
        out |= {
            "step_per_layer": None if flat else layer * slope,
            "hanging_share": 1.0 if flat else min(1.0, layer * slope / width),
            "needs_support": a > top + 1e-9,
        }
        text.append(
            f"overhang of {a:g} degrees from the vertical: "
            + ("support or another shape" if out["needs_support"] else "it prints without support")
        )
    if p.get("bridge") is not None:
        span = need(p, "bridge", "length")
        out["bridge_result"] = (
            "clean" if span <= clean else "sags" if span <= longest else "needs support"
        )
        text.append(f"bridge of {_mm(span, 3)}: {out['bridge_result']}")
    if not text:
        text.append(
            f"overhangs to {fmt_sig(top, 3)} degrees from the vertical, clean bridges to {_mm(clean, 3)}"
        )
    _set_units(
        ctx,
        out,
        dict.fromkeys(("bridge_clean", "bridge_max", "foot_chamfer", "step_per_layer"), "m"),
    )
    ctx.formula = (
        "step of each layer = layer tan(angle from the vertical); hanging share = step / line width"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Limits of a common printer with good cooling: a test piece gives yours (limit_deg). On lower edges use a chamfer of 45 "
        "degrees, not a fillet."
    )
    return out


# ------------------------------------------------------------------ living hinges


@op(
    "living_hinge",
    (
        "thickness",
        "length",
        "angle_deg",
        "width",
        "layer_height",
        "use",
        "strain_limit",
        "material",
        "E",
    ),
)
def _hinge(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m = _stock(p, ctx, False)
    layer = number(p, "layer_height", "length", 2e-4)
    t = number(p, "thickness", "length", 2 * layer)
    angle = math.radians(within(p, "angle_deg", 0.0, 360.0, 180.0))
    limit = _strain_limit(p, m, False)
    least = t * angle / (2 * limit)
    L = number(p, "length", "length", least)
    b = number(p, "width", "length", 0.02)
    strain = t * angle / (2 * L)
    layers = t / layer
    out: dict[str, Any] = {
        "thickness": t,
        "length": L,
        "length_min": least,
        "bend_radius": L / angle,
        "strain": strain,
        "strain_limit": limit,
        "layers": layers,
        "closing_moment": m.E * b * t**3 / 12 * angle / L,
        "ok": strain <= limit * (1 + 1e-9),
    }
    _set_units(
        ctx,
        out,
        dict.fromkeys(("thickness", "length", "length_min", "bend_radius"), "m")
        | {"closing_moment": "Nm"},
    )
    ctx.formula = "strain = thickness angle / (2 length), radius = length / angle; moment = E width thickness^3 / 12 / radius"
    ctx.formatted = sentence(
        [
            f"hinge {_mm(t, 3)} thick and {_mm(L, 3)} long: strain {fmt_sig(100 * strain, 3)} % of {fmt_sig(100 * limit, 3)} %, "
            + ("ok" if out["ok"] else f"too short, at least {_mm(least, 3)}"),
        ]
    )
    if abs(layers - round(layers)) > 0.02 or layers < 1.5:
        ctx.warn(
            "Make the thickness a whole number of layers, at least 2, printed flat on the bed."
        )
    if m.name in ("PLA", "ABS", "ASA", "PC"):
        ctx.warn(
            f"{m.name} is a poor living hinge: PETG for a few hundred closings, polypropylene or TPU for many, a pin for years."
        )
    ctx.warn(
        "Lay the lines along the bend from one part to the other, never parallel to the axis of the hinge. The number of cycles "
        "is not calculated: published values disagree."
    )
    return out
