"""eng_calc: split cases of machines (D197): printed or bought gasket around the joint, heat through a motor mount.

Formulas: modulus of a rubber from its hardness (Gent); squeeze of a long strip with its edges free to bulge, E' = 4/3 E (1 + s^2)
with the shape factor s (Gent and Lindley); of a round cord, F/L = E d (1.25 c^1.5 + 50 c^6) (Lindley); flange between screws as
a beam built in at its ends.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .common import yes_no
from .eng_base import celsius, choice, fmt_sig, need
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt


def rubber_modulus(shore_a: float) -> float:
    """Young modulus in Pa of a rubber of a given Shore A hardness (Gent)."""
    return 0.0981 * (56 + 7.62336 * shore_a) / (0.137505 * (254 - 2.54 * shore_a)) * 1e6


def _round(c: float, e: float, d: float) -> tuple[float, float, float]:
    """Force for a metre of cord, width of the contact, highest pressure (Lindley)."""
    f = e * d * (1.25 * c**1.5 + 50 * c**6)
    width = 2.4 * d * c
    return f, width, 4 * f / (math.pi * width)


def _flat(c: float, e: float, w: float, h: float) -> tuple[float, float, float]:
    s = w / (2 * h)
    stretch = 1 - c
    f = 4 / 3 * e * (1 + s * s) * (1 / stretch**2 - stretch) / 3 * w
    return f, w, f / w


@op(
    "case_gasket",
    (
        "section",
        "width",
        "height",
        "hardness",
        "E",
        "squeeze",
        "length",
        "pressure",
        "screws",
        "screw_force",
        "flange_width",
        "flange_thickness",
        "flange_E",
        "set_share",
        "flatness",
        "printed",
        "groove",
        "lip",
    ),
)
def _gasket(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "section", ("round", "rectangular"), "rectangular")
    h = need(p, "height", "length")
    if kind == "round" and p.get("width") is not None:
        raise _bad("params.width: a round cord has only height, its diameter.")
    w = h if kind == "round" else need(p, "width", "length")
    if p.get("E") is not None:
        e = need(p, "E", "pressure")
    else:
        shore = number(p, "hardness", None, 85.0)
        if not 20 <= shore <= 95:
            raise _bad("params.hardness in Shore A, 20 to 95. Above, give E from the data sheet.")
        e = rubber_modulus(shore)
    c = share(p, "squeeze", 0.2)
    if not 0.05 <= c <= 0.5:
        raise _bad("params.squeeze: 0.15 to 0.30 of the height, 0.5 at most.")
    printed = yes_no(p, "printed", default=True)
    length = need(p, "length", "length")
    f, touch, peak = _round(c, e, h) if kind == "round" else _flat(c, e, w, h)
    lost = share(p, "set_share", 0.5 if printed else 0.3)  # of the force, after months
    pressure = _opt(p, "pressure", "pressure", 2e4)
    need_peak = max(1.5 if not printed else 3.0, 1.0) * pressure
    flat = _opt(p, "flatness", "length", 2e-4 if printed else 5e-5)
    # where the faces are farthest apart the squeeze is less
    least = c - flat / h
    deep = h * (1 - c)
    area = math.pi * h * h / 4 if kind == "round" else w * h
    grooved = yes_no(p, "groove", default=True)
    wide = max(area / (0.85 * deep), w * 1.1) if grooved else 0.0
    out: dict[str, Any] = {
        "modulus": e,
        "force_per_length": f,
        "total_force": f * length,
        "contact_pressure": peak,
        "contact_pressure_later": peak * (1 - lost),
        "contact_width": touch,
        "compressed_height": h * (1 - c),
        "squeeze_least": least,
        "stop_height": h * (1 - c),
    }
    good = [least >= 0.08, peak * (1 - lost) >= need_peak]
    words = [
        f"{'round' if kind == 'round' else 'rectangular'} gasket squeezed by {fmt_sig(100 * c, 3)} %: "
        f"{fmt_sig(f / 1e3, 3)} N for each "
        f"mm, {fmt_sig(f * length, 4)} N in all, {fmt_sig(peak / 1e6, 3)} MPa on the faces"
    ]
    if wide:
        out |= {"groove_width": wide, "groove_depth": deep, "groove_fill": area / (wide * deep)}
        words.append(
            f"groove {fmt_sig(wide * 1e3, 4)} mm wide and {fmt_sig(deep * 1e3, 4)} mm deep"
        )
        lip = _opt(p, "lip", "length", 1.2e-3)
        out["flange_width_min"] = wide + 2 * lip
        words.append(f"flange at least {fmt_sig(out['flange_width_min'] * 1e3, 4)} mm wide")
        if p.get("flange_width") is not None:
            out["groove_lip"] = side = (need(p, "flange_width", "length") - wide) / 2
            good.append(side >= lip * (1 - 1e-9))
            if not good[-1]:
                ctx.warn(
                    f"The groove leaves {fmt_sig(side * 1e3, 2)} mm of material on each side, {fmt_sig(lip * 1e3, 2)} "
                    "are needed: widen the flange around the opening, or use a thinner cord."
                )
    elif p.get("lip") is not None:
        raise _bad("params.lip is the material beside the groove: it needs the groove.")
    if p.get("screws") is not None or p.get("flange_thickness") is not None:
        n = _count(p, "screws", 4)
        pitch = length / n
        out |= {"screw_distance": pitch, "force_per_screw": (f + pressure * touch) * length / n}
        words.append(
            f"{n} screws every {fmt_sig(pitch * 1e3, 4)} mm, {fmt_sig(out['force_per_screw'], 4)} N each"
        )
        if p.get("screw_force") is not None:
            good.append(need(p, "screw_force", "force") >= out["force_per_screw"])
        if p.get("flange_thickness") is not None:
            t, b = need(p, "flange_thickness", "length"), need(p, "flange_width", "length")
            ef = number(p, "flange_E", "pressure", 2e9)
            inertia = b * t**3 / 12
            open_ = f * pitch**4 / (384 * ef * inertia)
            out["gap_between_screws"] = open_
            out["squeeze_least"] = least = c - (flat + open_) / h
            good[0] = least >= 0.08
            allowed = (c - 0.08) * h - flat
            if allowed > 0:
                out["screw_distance_max"] = (allowed * 384 * ef * inertia / f) ** 0.25
                words.append(
                    f"screws at most {fmt_sig(out['screw_distance_max'] * 1e3, 3)} mm apart"
                )
    elif p.get("screw_force") is not None:
        raise _bad("params.screw_force needs screws.")
    out["ok"] = all(good)
    words.append("good" if out["ok"] else "NOT enough")
    if least < 0.08:
        ctx.warn(
            "Somewhere the squeeze falls below 8 %: it leaks. Nearer screws, a thicker flange, a flatter face or "
            "a higher gasket."
        )
    if peak * (1 - lost) < need_peak:
        ctx.warn(
            "After it has settled the gasket presses too little for this pressure: more squeeze or a harder rubber."
        )
    if kind == "rectangular" and w / h > 4:
        ctx.warn(
            "Wide and thin: it takes a lot of force and seals no better. Width 1 to 2 times the height."
        )
    _set(
        ctx,
        out,
        {
            "modulus contact_pressure contact_pressure_later": "Pa",
            "force_per_length": "N/m",
            "total_force force_per_screw": "N",
            "contact_width compressed_height stop_height groove_width groove_depth "
            "flange_width_min groove_lip screw_distance gap_between_screws "
            "screw_distance_max": "m",
        },
    )
    ctx.formula = (
        "E from Shore A (Gent); round: F/L = E d (1.25 c^1.5 + 50 c^6); rectangular: E (1 + s^2) 4/3 with s "
        "= w/(2 h); gap = q l^4/(384 "
        "E I); groove filled to 85 % at most"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Put the gasket in a groove so that the faces touch and stop the squeeze: screws tightened on rubber "
        "loosen. Corners with a "
        "radius of 3 times the width or more, the groove inside the line of the screws."
        + (
            " Printed gasket: TPU of 85 to 95 Shore A, flat on the bed, 100 % filled, two or three closed "
            "perimeters, the seam on the "
            "outside, faces smooth; the round one is printed as an octagon or with flat top and bottom. It holds "
            "splashes, grease and "
            "oil without pressure; for a real pressure buy a cord. Typical loss of force 50 % in time; test it "
            "with soapy water and air."
            if printed
            else ""
        )
    )
    return out


# ------------------------------------------------------------------ heat through a joint


@op(
    "motor_mount_heat",
    (
        "P",
        "R_motor_air",
        "ambient",
        "area",
        "layers",
        "R_case_air",
        "T_motor_max",
        "softening",
    ),
)
def _mount(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    power, air = need(p, "P", "power"), celsius(p, "ambient", 25.0)
    free, area = need(p, "R_motor_air", "thermal_resistance"), need(p, "area", "area")
    raw = p.get("layers")
    example = '{"layers": [[1, 3.0, "pad"], [6, 0.2, "PETG"]]}'
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 8
        or any(
            not isinstance(r, list)
            or len(r) not in (2, 3)
            or any(isinstance(x, bool) or not isinstance(x, int | float) or x <= 0 for x in r[:2])
            for r in raw
        )
    ):
        raise _bad(
            "params.layers from the motor to the case: [thickness mm, conductivity W/(m K), name].",
            example,
        )
    case_air = need(p, "R_case_air", "thermal_resistance")
    each = [float(r[0]) / 1e3 / float(r[1]) / area for r in raw]
    joint = len(raw) * 1e-4 / area  # dry contact of two flat faces, about 1e-4 m2 K/W
    path = sum(each) + joint + case_air
    total = 1 / (1 / free + 1 / path)
    motor = air + power * total
    through = (motor - air) / path
    temps, t = [], motor
    rows = []
    for r, res in zip(raw, each, strict=True):
        t -= through * 1e-4 / area
        rows.append(
            {
                "name": str(r[2]) if len(r) == 3 else f"layer {len(rows) + 1}",
                "hot_side": t,
                "cold_side": t - through * res,
            }
        )
        temps.append(t)
        t -= through * res
    alone = air + power * free
    out: dict[str, Any] = {
        "T_motor": motor,
        "T_motor_alone": alone,
        "heat_through_mount": through,
        "share_through_mount": through / power,
        "T_case": air + through * case_air,
        "layers": rows,
        "R_mount": sum(each) + joint,
    }
    good = []
    if p.get("T_motor_max") is not None:
        good.append(motor <= celsius(p, "T_motor_max"))
    if p.get("softening") is not None:
        soft = p["softening"]
        if not isinstance(soft, list) or len(soft) != len(raw):
            raise _bad(
                "params.softening: one temperature in C for each layer, null for metals and pads."
            )
        for row, s in zip(rows, soft, strict=True):
            if s is not None:
                row["margin"] = float(s) - row["hot_side"]
                good.append(row["margin"] >= 20)
    if good:
        out["ok"] = all(good)
    words = [
        f"motor at {fmt_sig(motor, 3)} C ({fmt_sig(alone, 3)} C by itself), {fmt_sig(through, 3)} W of "
        f"{fmt_sig(power, 3)} W go through the "
        f"mount, case at {fmt_sig(out['T_case'], 3)} C",
        "; ".join(f"{r['name']} {fmt_sig(r['hot_side'], 3)} C on the hot side" for r in rows),
    ]
    if good:
        words.append(
            "good"
            if out["ok"]
            else "NOT good: less than 20 C below the softening, or the motor is too hot"
        )
    _set(
        ctx, out, {"T_motor T_motor_alone T_case": "C", "heat_through_mount": "W", "R_mount": "K/W"}
    )
    ctx.formula = (
        "motor to air directly and through the mount in parallel; layer t/(k A), dry joint 1e-4/A"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Two ways: lead the heat into a metal case (pads of 1 to 6 W/(m K), aluminium 160), or keep it out "
        "of a plastic one (an air gap, "
        "a thin ring) and let the motor cool by itself. Filaments sold as conductive give 1 to 10 W/(m K) in "
        "the layers and much less "
        "across them: read the value across. Some conduct electricity: keep them away from wires."
    )
    return out
