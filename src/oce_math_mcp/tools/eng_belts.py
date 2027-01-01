"""eng_calc: choice of timing belts and V belts from the ratings of the makers (D201).

Data of data/belts.json. Timing: rated torque of the base width x width factor x length factor x teeth in mesh, 1 - 0.2 (6 - zm)
below 6; polyurethane belts: force for each cm of width and tooth in mesh, 12 at most. V belts: P = (P0 + dP) G CL for each belt;
force on the shafts from the static tension T0 = 500 (2.5 - G)/G P/(z v), 2 z T0 sin(arc/2).
"""

from __future__ import annotations

import bisect
import json
import math
from functools import cache
from importlib.resources import files
from typing import Any

from ..envelope import Ctx
from .eng_base import fmt_sig, need
from .eng_design import number, op, sentence
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt

_RPM = 30 / math.pi


@cache
def belts() -> dict[str, Any]:
    return json.loads(files("oce_math_mcp").joinpath("data/belts.json").read_text(encoding="utf-8"))


def _line(xs: list[float], ys: list[float | None], x: float) -> float | None:
    """Straight line between two points of a table; None outside or beside an empty cell."""
    if not xs[0] <= x <= xs[-1]:
        return None
    i = min(bisect.bisect_right(xs, x), len(xs) - 1)
    a, b = ys[i - 1], ys[i]
    if x == xs[i - 1]:
        return a
    if x == xs[i]:
        return b
    if a is None or b is None:
        return None
    return a + (b - a) * (x - xs[i - 1]) / (xs[i] - xs[i - 1])


def _surface(
    rows: list[float], cols: list[float], table: list[list[float | None]], r: float, c: float
) -> float | None:
    return _line(rows, [_line(cols, t, c) for t in table], r)


def _name(raw: Any, table: dict[str, Any]) -> str:
    want = "".join(ch for ch in str(raw).upper() if ch.isalnum())
    keys = {"".join(ch for ch in k.upper() if ch.isalnum()): k for k in table}
    alias = {
        "GT22M": "GT32M",
        "2GT": "GT32M",
        "GT2": "GT32M",
        "GT3": "GT33M",
        "3M": "HTD3M",
        "5M": "HTD5M",
        "8M": "HTD8M",
        "14M": "HTD14M",
    }
    hit = keys.get(want) or keys.get(alias.get(want, ""))
    if hit is None:
        raise _bad(
            f"params.profile: one of {', '.join(table)}.",
            '{"profile": "HTD 5M", "T1": 2, "n1": [1000, "rpm"], "z1": 24, "ratio": 2}',
        )
    return hit


def _torque(p: dict[str, Any], w: float) -> float:
    if (p.get("P") is None) == (p.get("T1") is None):
        raise _bad("Give P or T1, on the small pulley.")
    return need(p, "T1", "torque") if p.get("T1") is not None else need(p, "P", "power") / w


def _centre(length: float, d1: float, d2: float) -> float | None:
    """Centre distance of an open belt of this length, by bisection on the exact length."""

    def long(c: float) -> float:
        g = math.asin((d2 - d1) / (2 * c))
        return 2 * c * math.cos(g) + math.pi / 2 * (d1 + d2) + g * (d2 - d1)

    lo, hi = (d2 - d1) / 2 * 1.0001 + 1e-6, length
    if long(lo) > length:
        return None
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if long(mid) < length else (lo, mid)
    return lo


def _length(c: float, d1: float, d2: float) -> float:
    g = math.asin((d2 - d1) / (2 * c))
    return 2 * c * math.cos(g) + math.pi / 2 * (d1 + d2) + g * (d2 - d1)


# ------------------------------------------------------------------ timing belts


@op(
    "timing_belt_select",
    (
        "profile",
        "P",
        "T1",
        "n1",
        "z1",
        "z2",
        "ratio",
        "center",
        "belt_teeth",
        "width",
        "service",
        "back_idler",
    ),
)
def _timing(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    table = belts()["timing"]
    name = _name(p.get("profile", "GT3 2M"), table)
    t = table[name]
    w = need(p, "n1", "angular_velocity")
    n, torque = w * _RPM, _torque(p, w)
    z1 = _count(p, "z1", 20)
    if (p.get("z2") is not None) and (p.get("ratio") is not None):
        raise _bad("Give z2 or ratio, not both.")
    z2 = (
        _count(p, "z2", z1)
        if p.get("z2") is not None
        else max(1, round(z1 * number(p, "ratio", None, 1.0)))
    )
    if z2 < z1:
        raise _bad("params.z1 is the small pulley, the faster one: z2 is not less.")
    pitch = t["pitch"] / 1e3
    d1, d2 = z1 * pitch / math.pi, z2 * pitch / math.pi
    guess = _opt(p, "center", "length", 1.5 * d2 if d2 > d1 else 3 * d1)
    if guess <= (d1 + d2) / 2:
        raise _bad("params.center: the pulleys touch.")
    if p.get("belt_teeth") is not None:
        teeth = _count(p, "belt_teeth", 100)
    else:
        ideal = _length(guess, d1, d2) / pitch
        teeth = min(t["lengths"], key=lambda q: abs(q - ideal)) if t["lengths"] else round(ideal)
    centre = _centre(teeth * pitch, d1, d2)
    if centre is None or centre <= (d1 + d2) / 2:
        raise _bad("params.belt_teeth: too short for these pulleys.")
    wrap = math.pi - 2 * math.asin((d2 - d1) / (2 * centre))
    mesh = z1 * wrap / (2 * math.pi)
    service = number(p, "service", None, 1.5)
    need_torque = torque * service
    length = teeth * pitch * 1e3
    small = False
    if t["kind"] == "tooth":
        force = _line(t["rpm"], t["force"], n)
        if force is None:
            raise _bad(f"params.n1: the table of {name} ends at {t['rpm'][-1]} rpm.")
        least = (
            t["z_min_back"]
            if str(p.get("back_idler", "no")).lower() in ("yes", "true")
            else t["z_min"]
        )
        small = z1 < least

        def holds(width: str) -> float:
            by_teeth = force * float(width) / 10 * min(math.floor(mesh), 12) * d1 / 2
            return min(
                by_teeth, t["widths"][width] * d1 / 2 / 1.5
            )  # the strand carries its tension besides the load

    else:
        if p.get("back_idler") is not None:
            raise _bad("params.back_idler is for the polyurethane belts T and AT.")
        value = _surface(t["z"], t["rpm"], t["table"], z1, n)
        if value is None:
            raise _bad(
                f"The table of {name} goes from {t['z'][0]} to {t['z'][-1]} teeth and from {t['rpm'][0]} to "
                f"{t['rpm'][-1]} rpm."
            )
        base = value * 1e3 / w if t["kind"] == "power" else value
        factor = next(
            (f for f, start in reversed(t["length_factor"]) if length >= start),
            t["length_factor"][0][0] if t["length_factor"] else 1.0,
        )
        grip = 1.0 if mesh >= 6 else max(0.2, 1 - 0.2 * (6 - math.floor(mesh)))

        def holds(width: str) -> float:
            return base * t["widths"][width] * factor * grip

    widths = list(t["widths"])
    if p.get("width") is not None:
        want = need(p, "width", "length") * 1e3
        pick = next((x for x in widths if abs(float(x) - want) < 1e-6), None)
        if pick is None:
            raise _bad(f"params.width: {name} is rated in {', '.join(widths)} mm.")
    else:
        pick = next((x for x in widths if holds(x) >= need_torque), widths[-1])
    limit = holds(pick)
    pull = 2 * torque / d1
    ok = limit >= need_torque and mesh >= 6 and not small
    out: dict[str, Any] = {
        "profile": name,
        "pitch": pitch,
        "width": float(pick) / 1e3,
        "z1": z1,
        "z2": z2,
        "ratio": z2 / z1,
        "belt_teeth": teeth,
        "length": teeth * pitch,
        "center": centre,
        "teeth_in_mesh": mesh,
        "pitch_d1": d1,
        "pitch_d2": d2,
        "speed": w * d1 / 2,
        "pull": pull,
        "T_rated": limit,
        "safety": limit / torque,
        "ok": ok,
    }
    if t.get("pd_od"):
        out |= {"outside_d1": d1 - t["pd_od"] / 1e3, "outside_d2": d2 - t["pd_od"] / 1e3}
    _set(
        ctx,
        out,
        {
            "pitch width length center pitch_d1 pitch_d2 outside_d1 outside_d2": "m",
            "speed": "m/s",
            "pull": "N",
            "T_rated": "N*m",
        },
    )
    ctx.formula = "T = rating x width x length x mesh factor, or F b min(zm, 12) d/2; zm = z1 wrap/2 pi; d = z p/pi"
    ctx.formatted = sentence(
        [
            f"{name}, {pick} mm wide, {teeth} teeth ({fmt_sig(length, 5)} mm): pulleys {z1}/{z2}, pitch diameters "
            f"{fmt_sig(d1 * 1e3, 5)} "
            f"and {fmt_sig(d2 * 1e3, 5)} mm, axes at {fmt_sig(centre * 1e3, 5)} mm, {fmt_sig(mesh, 3)} teeth in mesh",
            f"rated {fmt_sig(limit, 3)} N m against {fmt_sig(torque, 3)}: safety {fmt_sig(limit / torque, 3)}, "
            f"asked {fmt_sig(service, 3)}",
            "good" if ok else "NOT enough: wider belt, larger pulley or larger pitch",
        ]
    )
    if name == "GT3 2M":
        ctx.warn(
            "GT2 or 2GT of printers has the same pitch; these ratings are of Gates GT3 belts, cheap copies hold less."
        )
    if small:
        ctx.warn(f"{name}: a pulley below the least number of teeth cracks the belt.")
    ctx.warn(
        "Ratings of one maker, other belts of the same name differ. outside_d: where the maker prints the "
        "distance from the pitch line; "
        "without it ask for the drawing of the pulley. Groove shapes are not in the table: copy those of a "
        "bought pulley. Printed pulleys: flat, "
        "flanges on the small one, metal hub or cross_pin; they wear, check after 100 h. Service 1.3 to 2 by "
        "shocks and hours. Tighten with "
        "timing_belt (frequency)."
    )
    return out


# ------------------------------------------------------------------ V belts


@op(
    "v_belt_select",
    ("profile", "P", "T1", "n1", "d1", "d2", "ratio", "center", "length", "belts", "service"),
)
def _vbelt(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    table = belts()["v"]
    name = _name(p.get("profile", "SPZ"), table)
    t = table[name]
    w = need(p, "n1", "angular_velocity")
    n = w * _RPM
    power = _torque(p, w) * w
    d1 = need(p, "d1", "length")
    if (p.get("d2") is None) == (p.get("ratio") is None):
        raise _bad(
            "Give d2 or ratio.",
            '{"profile": "SPA", "P": [5.5, "kW"], "n1": [1450, "rpm"], "d1": [100, "mm"], "ratio": 2}',
        )
    d2 = need(p, "d2", "length") if p.get("d2") is not None else d1 * number(p, "ratio", None, 1.0)
    if d2 < d1 * (1 - 1e-9):
        raise _bad("params.d1 is the small pulley, the faster one: d2 is not less.")
    d2 = max(d2, d1)
    ratio = d2 / d1
    p0 = _surface(t["d"], t["rpm"], t["P"], d1 * 1e3, n)
    if p0 is None:
        raise _bad(
            f"The table of {name} goes from {t['d'][0]:g} to {t['d'][-1]:g} mm and from {t['rpm'][0]} to "
            f"{t['rpm'][-1]} rpm "
            "(less for the large pulleys)."
        )
    step = max(i for i, x in enumerate(t["ratio"]) if ratio >= x - 1e-9)
    adds = [row[step] if row else None for row in t["add"]]
    extra = _line(t["rpm"], adds, n) or 0.0
    guess = _opt(p, "center", "length", max(1.5 * d2, 0.75 * (d1 + d2)))
    if guess <= (d1 + d2) / 2:
        raise _bad("params.center: the pulleys touch.")
    lengths = [x[0] for x in t["CL"]]
    ideal = (
        need(p, "length", "length") * 1e3
        if p.get("length") is not None
        else _length(guess, d1, d2) * 1e3
    )
    long = ideal if p.get("length") is not None else min(lengths, key=lambda q: abs(q - ideal))
    centre = _centre(long / 1e3, d1, d2)
    if centre is None or centre <= (d1 + d2) / 2:
        raise _bad("The belt is too short for these pulleys.")
    arc = math.degrees(math.pi - 2 * math.asin((d2 - d1) / (2 * centre)))
    curve = sorted(belts()["arc"])
    grip = _line([x[0] for x in curve], [x[1] for x in curve], max(arc, curve[0][0])) or curve[0][1]
    c_l = _line(lengths, [x[1] for x in t["CL"]], min(max(long, lengths[0]), lengths[-1])) or 1.0
    each = (p0 + extra) * grip * c_l * 1e3
    service = number(p, "service", None, 1.3)
    count = (
        _count(p, "belts", 1)
        if p.get("belts") is not None
        else max(1, math.ceil(power * service / each - 1e-9))
    )
    speed = w * d1 / 2
    # the formula of the makers, in kW and m/s
    static = 500 * (2.5 - grip) / grip * power * service / 1e3 / (count * speed)
    out: dict[str, Any] = {
        "profile": name,
        "belts": count,
        "power_each": each,
        "ratio": ratio,
        "length": long / 1e3,
        "center": centre,
        "arc_deg": arc,
        "speed": speed,
        "static_tension": static,
        "shaft_force": 2 * count * static * math.sin(math.radians(arc / 2)),
        "safety": count * each / power,
        "ok": count * each >= power * service * (1 - 1e-9)
        and count <= 12
        and speed <= 35
        and arc >= 90,
    }
    for side, d in (("small", d1), ("large", d2)):
        row = next(
            (
                g
                for g in t["grooves"]
                if d * 1e3 >= g[0] - 1e-6 and (g[1] is None or d * 1e3 <= g[1] + 1e-6)
            ),
            None,
        )
        row = row or next((g for g in reversed(t["grooves"]) if d * 1e3 >= g[0]), None)
        if row:
            out[f"groove_{side}"] = {
                "angle_deg": row[2],
                "width_at_datum": row[3] / 1e3,
                "width_at_rim": row[4] / 1e3,
                "above_datum": row[5] / 1e3,
                "below_datum": row[6] / 1e3,
                "pitch": row[7] / 1e3,
                "edge": row[8] / 1e3,
                "outside_d": d + 2 * row[5] / 1e3,
                "pulley_width": ((count - 1) * row[7] + 2 * row[8]) / 1e3,
            }
    _set(
        ctx,
        out,
        {
            "power_each": "W",
            "length center": "m",
            "arc_deg": "deg",
            "speed": "m/s",
            "static_tension shaft_force": "N",
        },
    )
    ctx.formula = "P = (P0 + dP) G CL; z = P c/P_each; T0 = 500 (2.5 - G)/G P c/(z v); shaft 2 z T0 sin(arc/2)"
    ctx.formatted = sentence(
        [
            f"{count} belt{'s' if count > 1 else ''} {name} {fmt_sig(long, 5)}: pulleys {fmt_sig(d1 * 1e3, 4)} "
            f"and {fmt_sig(d2 * 1e3, 4)} mm, axes at "
            f"{fmt_sig(centre * 1e3, 4)} mm, {fmt_sig(each / 1e3, 3)} kW each, {fmt_sig(speed, 3)} m/s, arc "
            f"{fmt_sig(arc, 3)} deg",
            f"safety {fmt_sig(out['safety'], 3)}, {fmt_sig(out['shaft_force'], 3)} N on the shafts at rest",
            "good" if out["ok"] else "NOT enough: more belts, larger pulleys, other profile",
        ]
    )
    ctx.warn(
        "Ratings of one maker. The pull of the speed (mass x v^2) is not in the static tension: above 15 m/s "
        "take the value of the maker. Leave "
        "travel to fit and to tighten: minus 2 %, plus 3 % of the length. Groove numbers of ISO 4183, datum "
        "diameters; the lengths are datum "
        "lengths. Service 1.0 to 2.0 by machine and hours. Printed V pulleys wear fast at the flanks: only for tests."
    )
    return out
