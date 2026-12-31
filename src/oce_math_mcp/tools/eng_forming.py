"""eng_calc: sheet metal, moulding, casting, welding and heat treatment, level 48 (D162).

Bend allowance with the neutral line at K times the thickness, springback with Gardiner's formula, V-die force;
shearing and drawing forces of the press-shop handbooks; cooling of a plate from the first term of the exact series of
the heat equation (the tests compare it with the whole series); Chvorinov's rule; carbon equivalent CE of the IIW,
heat input and t8/5 of EN 1011-2; deflection of a cutting tool as a cantilever.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, integer, need, qty
from .eng_design import number, op, share, table
from .eng_llm import _bad, _opt


@op(
    "sheet_bend",
    ("t", "angle_deg", "r", "K", "flanges", "length", "Rm", "die_width", "Re", "E", "legs_to"),
)
def _bend(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    t, a, r = need(p, "t", "length"), need(p, "angle_deg", None), need(p, "r", "length")
    if a >= 180:
        raise _bad("params.angle_deg is the angle the sheet turns: 90 for an L, below 180.")
    ratio = r / t
    k = (
        need(p, "K", None)
        if p.get("K") is not None
        else min(0.65 + 0.5 * math.log10(ratio), 1.0) / 2
        if ratio > 0.1
        else 0.075
    )
    if not 0 < k <= 0.5:
        raise _bad("params.K goes from above 0 to 0.5.")
    rad = math.radians(a)
    ba = rad * (r + k * t)
    setback = math.tan(rad / 2) * (r + t)
    out: dict[str, Any] = {"K": k, "bend_allowance": ba, "bend_deduction": 2 * setback - ba}
    text = (
        f"K = {fmt_sig(k, 3)}: bend allowance {fmt_sig(ba * 1e3)} mm, deduction "
        f"{fmt_sig(out['bend_deduction'] * 1e3)} mm"
    )
    if p.get("flanges") is not None:
        raw = p["flanges"]
        if not isinstance(raw, list) or not 2 <= len(raw) <= 50:
            raise _bad(
                "params.flanges: the outer lengths of the flanges, one more than the bends (equal bends)."
            )
        legs = [need({"f": v}, "f", "length") for v in raw]
        n = len(legs) - 1
        outside = (
            choice(p, "legs_to", ("outer_corner", "tangent"), "outer_corner") == "outer_corner"
        )
        out["flat_length"] = math.fsum(legs) + n * (-out["bend_deduction"] if outside else ba)
        text += f"; flat length {fmt_sig(out['flat_length'] * 1e3, 6)} mm"
        if outside and a > 90:
            ctx.warn(
                "Above 90 degrees the outer corner is a virtual point: check how the drawing gives the flanges."
            )
    if p.get("Rm") is not None:
        w = number(p, "die_width", "length", 8 * t)
        out["force"] = 1.33 * need(p, "length", "length") * t * t * need(p, "Rm", "pressure") / w
        out |= {"die_width": w, "smallest_flange": 0.7 * w}
        text += f"; force {fmt_sig(out['force'] / 1e3)} kN with a V of {fmt_sig(w * 1e3)} mm"
    if p.get("Re") is not None:
        x = r * need(p, "Re", "pressure") / (number(p, "E", "pressure", 210e9) * t)
        back = 4 * x**3 - 3 * x + 1
        if x >= 0.5:
            raise _bad("With this radius the sheet stays elastic: it springs back flat.")
        out |= {
            "tool_radius": None,
            "springback_ratio": back,
            "final_radius": r / back,
            "overbend_deg": a * (1 / back - 1),
        }
        out.pop("tool_radius")
        text += (
            f"; springs back to a radius of {fmt_sig(r / back * 1e3)} mm, overbend about "
            f"{fmt_sig(out['overbend_deg'], 3)} deg"
        )
    ctx.units = {
        k2: "m"
        for k2 in (
            "bend_allowance",
            "bend_deduction",
            "flat_length",
            "die_width",
            "smallest_flange",
            "final_radius",
        )
    } | {"force": "N"}
    ctx.formula = (
        "BA = angle (r + K t); BD = 2 tan(angle/2)(r + t) - BA; F = 1.33 L t^2 Rm / V; springback Ri/Rf "
        "= 4 x^3 - 3 x + 1, x = Ri Re / (E t)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Without K, the value of DIN 6935 for that r/t: a trial bend on your own press gives the real one."
    )
    if ratio < 0.5:
        ctx.warn("Radius below half the thickness: many sheets crack on the outside.")
    return out


@op(
    "sheet_blanking",
    ("perimeter", "t", "Rm", "shear_factor", "clearance_ratio", "strip_factor", "shapes"),
)
def _blank(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    t = need(p, "t", "length")
    if p.get("shapes") is not None:
        rows = table(
            p,
            "shapes",
            ("length", None),
            '{"shapes": [[0.12, 1], [0.0251, 6]], "t": 0.002, "Rm": 4e8}',
        )
        per = math.fsum(a * n for a, n in rows)
    else:
        per = need(p, "perimeter", "length")
    f = per * t * need(p, "Rm", "pressure") * number(p, "shear_factor", None, 0.8)
    c = number(p, "clearance_ratio", None, 0.06) * t
    out = {
        "force": f,
        "press_force": 1.3 * f,
        "stripping_force": f * number(p, "strip_factor", None, 0.1),
        "clearance": c,
        "work": 0.5 * f * t,
    }
    ctx.units = {
        "force": "N",
        "press_force": "N",
        "stripping_force": "N",
        "clearance": "m",
        "work": "J",
    }
    ctx.formula = (
        "F = perimeter x t x 0.8 Rm; press 30 % larger; clearance for each side = ratio x t"
    )
    ctx.formatted = (
        f"Cutting force {fmt_sig(f / 1e3)} kN (press of {fmt_sig(1.3 * f / 1e3)} kN), clearance "
        f"{fmt_sig(c * 1e3, 3)} mm a side, stripping {fmt_sig(out['stripping_force'] / 1e3)} kN."
    )
    return out


@op("deep_drawing", ("d", "h", "t", "D", "first_ratio", "next_ratio", "Rm", "flange_trim"))
def _draw(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, t = need(p, "d", "length"), need(p, "t", "length")
    blank = (
        need(p, "D", "length")
        if p.get("D") is not None
        else math.sqrt(
            d * d + 4 * d * (need(p, "h", "length") + _opt(p, "flange_trim", "length", 0.0))
        )
    )
    if blank <= d * (1 + 1e-9):
        raise _bad("The blank must be larger than the cup.")
    b1, b2 = number(p, "first_ratio", None, 1.8), number(p, "next_ratio", None, 1.25)
    if b1 <= 1 or b2 <= 1:
        raise _bad("The drawing ratios are above 1.")
    steps, now = [], blank
    while now > d * (1 + 1e-12) and len(steps) < 30:
        now = max(d, now / (b1 if not steps else b2))
        steps.append(now)
    out: dict[str, Any] = {
        "blank_diameter": blank,
        "total_ratio": blank / d,
        "draws": len(steps),
        "diameters": steps,
    }
    text = (
        f"Blank {fmt_sig(blank * 1e3)} mm, ratio {fmt_sig(blank / d, 4)}: {len(steps)} draw(s), "
        + " -> ".join(fmt_sig(x * 1e3) for x in steps)
        + " mm"
    )
    if p.get("Rm") is not None:
        beta = blank / steps[0]
        out["first_force"] = (
            math.pi
            * steps[0]
            * t
            * need(p, "Rm", "pressure")
            * min(1.2 * (beta - 1) / (b1 - 1), 1.2)
        )
        text += f"; first force {fmt_sig(out['first_force'] / 1e3)} kN"
    ctx.units = {"blank_diameter": "m", "first_force": "N"}
    ctx.formula = (
        "same area: D = sqrt(d^2 + 4 d h); ratio of each draw within its limit; F = pi d t Rm n, n up "
        "to 1.2 at the limit ratio (Siebel, simplified)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Cylindrical cup, thin sheet, sharp corners; the limit ratios depend on the sheet (steel for "
        "drawing about 2, aluminium less)."
    )
    return out


@op(
    "injection_molding",
    (
        "projected_area",
        "cavities",
        "cavity_pressure",
        "safety",
        "wall",
        "melt_temperature",
        "mold_temperature",
        "eject_temperature",
        "diffusivity",
        "part_mass",
        "runner_mass",
        "shrinkage",
        "part_size",
        "cp",
        "coolant_flow",
        "coolant_cp",
        "other_time",
        "criterion",
    ),
)
def _inject(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n = integer({"cavities": p.get("cavities", 1)}, "cavities")
    out: dict[str, Any] = {}
    parts: list[str] = []
    if p.get("projected_area") is not None:
        if p.get("cavity_pressure") is None:
            ctx.warn(
                "cavity_pressure is missing: 40 MPa assumed. Thin walls and long flow paths need more."
            )
        out["clamp_force"] = (
            need(p, "projected_area", "area")
            * n
            * number(p, "cavity_pressure", "pressure", 40e6)
            * number(p, "safety", None, 1.2)
        )
        parts.append(
            f"clamp force {fmt_sig(out['clamp_force'] / 1e3)} kN ({fmt_sig(out['clamp_force'] / 9806.65, 4)} t)"
        )
    if p.get("wall") is not None:
        s, a = need(p, "wall", "length"), number(p, "diffusivity", "diffusivity", 1.0e-7)
        tm, tw, te = (
            celsius(p, "melt_temperature"),
            celsius(p, "mold_temperature"),
            celsius(p, "eject_temperature"),
        )
        if not tw < te < tm:
            raise _bad("Temperatures in this order: mold < ejection < melt.")
        centre = choice(p, "criterion", ("centre", "mean"), "centre") == "centre"
        x = (4 / math.pi if centre else 8 / math.pi**2) * (tm - tw) / (te - tw)
        cool = s * s / (math.pi**2 * a) * math.log(x) if x > 1 else 0.0
        out["cooling_time"] = cool
        parts.append(f"cooling {fmt_sig(cool, 4)} s")
        cycle = cool + _opt(p, "other_time", "time", 0.0)
        if p.get("other_time") is not None:
            out |= {"cycle_time": cycle, "parts_per_hour": 3600 * n / cycle}
            parts.append(
                f"cycle {fmt_sig(cycle, 4)} s, {fmt_sig(out['parts_per_hour'], 4)} parts an hour"
            )
        if p.get("part_mass") is not None and cycle > 0:
            shot = n * need(p, "part_mass", "mass") + _opt(p, "runner_mass", "mass", 0.0)
            heat = shot * number(p, "cp", "specific_heat", 2300.0) * (tm - te)
            out |= {"shot_mass": shot, "heat_per_shot": heat, "cooling_power": heat / cycle}
            parts.append(f"{fmt_sig(heat / cycle)} W to remove from the mold")
            if p.get("coolant_flow") is not None:
                out["coolant_rise"] = (
                    heat
                    / cycle
                    / (
                        need(p, "coolant_flow", "mass_flow_rate")
                        * number(p, "coolant_cp", "specific_heat", 4186.0)
                    )
                )
                parts.append(f"the water warms by {fmt_sig(out['coolant_rise'], 3)} K")
    if p.get("shrinkage") is not None:
        k = need(p, "shrinkage", None)
        if k >= 0.2:
            raise _bad("params.shrinkage is a share: 0.005 for 0.5 %.")
        out["mold_size"] = need(p, "part_size", "length") / (1 - k)
        parts.append(f"cavity {fmt_sig(out['mold_size'] * 1e3, 7)} mm")
    if not parts:
        raise _bad(
            "Give projected_area (clamp), wall with the temperatures (cooling) or shrinkage with part_size."
        )
    text = "; ".join(parts) + "."
    ctx.units = {
        "clamp_force": "N",
        "cooling_time": "s",
        "cycle_time": "s",
        "shot_mass": "kg",
        "heat_per_shot": "J",
        "cooling_power": "W",
        "coolant_rise": "K",
        "mold_size": "m",
    }
    ctx.formula = (
        "F = A p n x safety; t = s^2 / (pi^2 a) ln(4/pi (Tm - Tw)/(Te - Tw)) at the centre, 8/pi^2 for "
        "the mean; cavity = part / (1 - shrinkage)"
    )
    ctx.formatted = text[0].upper() + text[1:]
    ctx.warn(
        "Cavity pressure, diffusivity and shrinkage come from the data sheet of the plastic; the "
        "thickest wall decides the cooling."
    )
    return out


@op(
    "casting",
    (
        "volume",
        "surface",
        "chvorinov",
        "exponent",
        "riser_ratio",
        "shrinkage",
        "density",
        "head",
        "gate_time",
        "discharge",
    ),
)
def _casting(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    v, a = need(p, "volume", "volume"), need(p, "surface", "area")
    m = v / a
    k = number(p, "riser_ratio", None, 1.2)
    d = 6 * m * k  # cylinder with height = diameter: volume / surface = d / 6
    out: dict[str, Any] = {"modulus": m, "riser_diameter": d, "riser_volume": math.pi / 4 * d**3}
    text = f"Modulus {fmt_sig(m * 1e3)} mm; riser {fmt_sig(d * 1e3)} mm wide and high"
    if p.get("chvorinov") is not None:
        out["solidification_time"] = need(p, "chvorinov", None) * m ** number(
            p, "exponent", None, 2.0
        )
        text += f"; solid after {fmt_sig(out['solidification_time'])} s"
    if p.get("shrinkage") is not None:
        out["feed_volume"] = share(p, "shrinkage") * v
        if out["feed_volume"] > 0.14 * out["riser_volume"]:
            ctx.warn(
                "The riser has the right modulus but too little metal: an open cylinder gives about 14 % of its volume."
            )
    if p.get("head") is not None:
        c = share(p, "discharge", 0.6) * math.sqrt(2 * 9.80665 * need(p, "head", "length"))
        out["gate_area"] = v / (need(p, "gate_time", "time") * c)
        text += f"; gates {fmt_sig(out['gate_area'] * 1e6)} mm2 in all"
    if p.get("density") is not None:
        out["mass"] = v * need(p, "density", "density")
    ctx.units = {
        "modulus": "m",
        "riser_diameter": "m",
        "riser_volume": "m3",
        "solidification_time": "s",
        "feed_volume": "m3",
        "gate_area": "m2",
        "mass": "kg",
    }
    ctx.formula = (
        "Chvorinov t = B (V/A)^n (B in s/m^n); riser with a modulus 1.2 times that of the casting, "
        "height = diameter: d = 6 M; gates A = V / (t c sqrt(2 g h))"
    )
    ctx.formatted = text + "."
    return out


@op(
    "welding_heat",
    (
        "U",
        "I",
        "speed",
        "efficiency",
        "composition",
        "thickness",
        "preheat",
        "joint_factor",
        "HD",
    ),
)
def _weld(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    parts: list[str] = []
    if p.get("composition") is not None:
        raw = p["composition"]
        keys = ("C", "Mn", "Cr", "Mo", "V", "Ni", "Cu", "Si")
        if not isinstance(raw, dict) or set(raw) - set(keys) or "C" not in raw:
            raise _bad('params.composition: percent by mass, as {"C": 0.18, "Mn": 1.4, "Cr": 0.1}.')
        c = {k: _opt(raw, k, None, 0.0) for k in keys}
        out["CE_IIW"] = (
            c["C"] + c["Mn"] / 6 + (c["Cr"] + c["Mo"] + c["V"]) / 5 + (c["Ni"] + c["Cu"]) / 15
        )
        out["CET"] = c["C"] + (c["Mn"] + c["Mo"]) / 10 + (c["Cr"] + c["Cu"]) / 20 + c["Ni"] / 40
        parts.append(f"CE = {fmt_sig(out['CE_IIW'], 3)}, CET = {fmt_sig(out['CET'], 3)}")
        if out["CE_IIW"] > 0.45:
            ctx.warn("CE above 0.45: risk of cold cracks, preheat and low-hydrogen filler.")
    if p.get("U") is not None:
        q = (
            share(p, "efficiency", 0.8)
            * need(p, "U", "voltage")
            * need(p, "I", "current")
            / need(p, "speed", "velocity")
        )
        out["heat_input"] = q
        parts.append(f"heat input {fmt_sig(q / 1e6, 4)} kJ/mm")
        if p.get("thickness") is not None:
            t0, d, f = (
                celsius(p, "preheat", 20.0),
                need(p, "thickness", "length") * 1e3,
                number(p, "joint_factor", None, 1.0),
            )
            if t0 >= 450:
                raise _bad("params.preheat is in C, below 450.")
            qq = q / 1e3  # J/mm
            thick = (6700 - 5 * t0) * qq / 1e3 * (1 / (500 - t0) - 1 / (800 - t0)) * f
            thin = (
                (4300 - 4.3 * t0)
                * 1e5
                * (qq / 1e3) ** 2
                / d**2
                * (1 / (500 - t0) ** 2 - 1 / (800 - t0) ** 2)
                * f
            )
            out |= {
                "t8_5": max(thick, thin),
                "heat_flow": "three-dimensional" if thick >= thin else "two-dimensional",
            }
            parts.append(f"from 800 to 500 C in {fmt_sig(out['t8_5'], 3)} s ({out['heat_flow']})")
        if out.get("CET") is not None and p.get("thickness") is not None:
            d = need(p, "thickness", "length") * 1e3
            qk = q / 1e6
            hd = number(p, "HD", None, 5.0)
            if p.get("HD") is None:
                ctx.warn(
                    "HD, the diffusible hydrogen of the filler, is missing: 5 ml for 100 g assumed. Damp or "
                    "cellulosic electrodes have much more and need more preheat."
                )
            out_of = [
                name
                for name, x, lo, hi in (
                    ("CET 0.2 to 0.5 %", out["CET"], 0.2, 0.5),
                    ("thickness 10 to 90 mm", d, 10, 90),
                    ("hydrogen 1 to 20 ml for 100 g", hd, 1, 20),
                    ("heat input 0.5 to 4 kJ/mm", qk, 0.5, 4),
                )
                if not lo * (1 - 1e-9) <= x <= hi * (1 + 1e-9)
            ]
            if out_of:
                ctx.warn("The preheat formula holds for " + ", ".join(out_of) + ".")
            tp = (
                697 * out["CET"]
                + 160 * math.tanh(d / 35)
                + 62 * hd**0.35
                + (53 * out["CET"] - 32) * qk
                - 328
            )
            out["preheat_needed"] = max(tp, 20.0)
            parts.append(
                "no preheat needed"
                if tp <= 20
                else f"preheat about {fmt_sig(tp, 3)} C ({fmt_sig(hd, 3)} ml of hydrogen for 100 g)"
            )
    if not parts:
        raise _bad("Give U, I and speed (heat input) or composition (carbon equivalent).")
    text = "; ".join(parts) + "."
    ctx.units = {"heat_input": "J/m", "t8_5": "s", "preheat_needed": "C"}
    ctx.formula = (
        "Q = eff U I / v; CE = C + Mn/6 + (Cr + Mo + V)/5 + (Ni + Cu)/15; CET = C + (Mn + Mo)/10 + (Cr "
        "+ Cu)/20 + Ni/40; t8/5 and preheat of EN 1011-2, method B"
    )
    ctx.formatted = text[0].upper() + text[1:]
    ctx.warn(
        "Unalloyed and low-alloy steels. A structural weld follows a qualified procedure (WPS) and a qualified welder."
    )
    return out


@op(
    "hardness_convert",
    (
        "HV",
        "HB",
        "HRC",
        "Rm",
        "carbon",
    ),
)
def _hardness(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    # HRC to HV of steels: the table of ASTM E140, points every 5
    hrc = [
        (20, 238),
        (25, 266),
        (30, 302),
        (35, 345),
        (40, 392),
        (45, 446),
        (50, 513),
        (55, 595),
        (60, 697),
        (65, 832),
        (68, 940),
    ]
    out: dict[str, Any] = {}
    if p.get("carbon") is not None:
        c = need(p, "carbon", None)
        if not 0.05 <= c <= 0.8:
            raise _bad("params.carbon: percent by mass, from 0.05 to 0.8.")
        out["max_quenched_HRC"] = 20 + 60 * math.sqrt(c) if c <= 0.6 else 66.0
    given = [k for k in ("HV", "HB", "HRC", "Rm") if p.get(k) is not None]
    if len(given) > 1 or not (given or out):
        raise _bad("Give one of HV, HB, HRC, Rm (or carbon).")
    if given:
        k = given[0]
        if k == "HRC":
            x = need(p, "HRC", None)
            if not 20 <= x <= 68:
                raise _bad("HRC is valid from 20 to 68: softer steels are measured in HB or HV.")
            i = next(j for j in range(len(hrc) - 1) if x <= hrc[j + 1][0])
            (a, va), (b, vb) = hrc[i], hrc[i + 1]
            hv = va * (vb / va) ** ((x - a) / (b - a))
        else:
            hv = (
                need(p, "HV", None)
                if k == "HV"
                else need(p, "HB", None) / 0.95
                if k == "HB"
                else need(p, "Rm", "pressure") / 3.2e6
            )
        out |= {"HV": hv, "Rm": 3.2e6 * hv}
        if hv <= 474:
            out["HB"] = 0.95 * hv
        if 238 <= hv <= 940:
            i = next(j for j in range(len(hrc) - 1) if hv <= hrc[j + 1][1])
            (a, va), (b, vb) = hrc[i], hrc[i + 1]
            out["HRC"] = a + (b - a) * math.log(hv / va) / math.log(vb / va)
        ctx.formatted = (
            ", ".join(f"{x} {fmt_sig(out[x], 4)}" for x in ("HV", "HB", "HRC") if x in out)
            + f", tensile strength about {fmt_sig(out['Rm'] / 1e6, 4)} MPa."
        )
    if "max_quenched_HRC" in out:
        ctx.formatted = (ctx.formatted or "") + (
            f" With {fmt_sig(need(p, 'carbon', None))} % of carbon a full quench reaches about "
            f"{fmt_sig(out['max_quenched_HRC'], 3)} HRC."
        )
    ctx.units = {"Rm": "Pa"}
    ctx.formula = (
        "HB = 0.95 HV, Rm = 3.2 HV (MPa), HRC from the points of ASTM E140; hardness of martensite 20 + "
        "60 sqrt(C)"
    )
    ctx.warn(
        "Conversions for carbon and low-alloy steels, good within about 5 to 10 %: measure in the scale of the drawing."
    )
    return out


@op(
    "tool_deflection",
    (
        "d",
        "overhang",
        "F",
        "E",
        "core_ratio",
        "holder_stiffness",
        "kc",
        "ap",
        "fz",
        "teeth_engaged",
        "tolerance",
        "mc",
        "width",
    ),
)
def _tool(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, ell = need(p, "d", "length"), need(p, "overhang", "length")
    e = number(p, "E", "pressure", 600e9)
    if p.get("F") is not None:
        f = need(p, "F", "force")
    else:
        chip = need(p, "fz", "length")
        if p.get("width") is not None:
            ae = need(p, "width", "length")
            if ae > d:
                raise _bad(
                    "params.width, the width of the cut, is at most the diameter of the tool."
                )
            chip *= math.sin(min(math.acos(1 - 2 * ae / d), math.pi / 2))
        m = qty(p, "mc", None, positive=False, default=0.0) or 0.0
        if not 0 <= m < 1:
            raise _bad("params.mc is from 0 to below 1: 0.25 for most metals.")
        if p.get("mc") is None:
            ctx.warn(
                "kc taken as constant: a thin chip needs a higher one, so the force can be higher. Give mc (0.25 "
                "for most metals) with kc for a chip of 1 mm, or F from milling_force."
            )
        f = (
            need(p, "kc", "pressure")
            * need(p, "ap", "length")
            * chip ** (1 - m)
            * 1e-3**m
            * number(p, "teeth_engaged", None, 1.0)
        )
    core = d * share(p, "core_ratio", 0.8)
    k = 3 * e * math.pi * core**4 / 64 / ell**3
    kh = qty(p, "holder_stiffness", "stiffness", need=False)
    total = k if kh is None else 1 / (1 / k + 1 / kh)
    out: dict[str, Any] = {
        "force": f,
        "stiffness": total,
        "deflection": f / total,
        "overhang_ratio": ell / d,
        "bending_stress": 32 * f * ell / (math.pi * core**3),
    }
    text = (
        f"Deflection {fmt_sig(out['deflection'] * 1e6)} um with {fmt_sig(f)} N, overhang "
        f"{fmt_sig(ell / d, 3)} diameters"
    )
    if p.get("tolerance") is not None:
        out["force_allowed"] = need(p, "tolerance", "length") * total
        text += f"; for the tolerance at most {fmt_sig(out['force_allowed'])} N"
    if ell / d > 4:
        ctx.warn("Overhang above 4 diameters: vibration is likely, less depth or a shorter tool.")
    ctx.units = {
        "force": "N",
        "stiffness": "N/m",
        "deflection": "m",
        "bending_stress": "Pa",
        "force_allowed": "N",
    }
    ctx.formula = (
        "cantilever: x = F L^3 / (3 E I), I with the core diameter (80 % of d for an end mill); "
        "F = kc ap h (1 mm/h)^mc, h = largest chip"
    )
    ctx.formatted = text + "."
    return out
