"""eng_calc: O-rings, flanges and rings of a hydraulic machine, level 53 (D169).

Tables: data/seals_flanges.json (AS568 and ISO 3601-1 rings, grooves, ISO 6162, ISO 6164, EN 1092-1, DIN 471 and 472,
DIN 580, ASME B16.11). Formulas: a stretched ring keeps its volume, so its section falls with the square root of the
stretch; squeeze = (section - depth) / section; fill = area of the ring / area of the groove; F = p A for the force that
opens a flange; stress area of a screw (ISO 898-1); axial load of the groove of a circlip Re A / 1.2 (DIN 471).
"""

from __future__ import annotations

import json
import math
import re
from functools import cache
from importlib import resources
from itertools import pairwise
from typing import Any, cast

from ..envelope import Ctx
from .common import yes_no
from .eng_base import celsius, choice, fmt_sig, need
from .eng_design import op, share
from .eng_hydraulic_parts import _limits
from .eng_hydraulics import _flow, _length, _lines, _pressure
from .eng_llm import _bad, _count, _opt

_MARGIN = 0.8  # share of the extrusion gap of the charts


@cache
def _table() -> dict[str, Any]:
    text = resources.files("oce_math_mcp").joinpath("data/seals_flanges.json")
    return json.loads(text.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- rings


def _dash(number: int) -> tuple[float, float, float]:
    """Section, inner diameter and its tolerance in mm."""
    for cs, rows in _table()["as568"].items():
        for n, d1, tol in rows:
            if n == number:
                return float(cs), d1, tol
    raise _bad(
        "params.dash: an AS568 size from 001 to 475 that exists, such as 214.", '{"dash": 214}'
    )


def _dash_of(p: dict[str, Any]) -> int:
    text = re.sub(r"^\s*(AS568[ABCF]?)?\s*-?\s*(2-)?", "", str(p["dash"]).strip())
    if not re.fullmatch(r"\d{1,3}", text):
        raise _bad("params.dash: a number such as 214.", '{"dash": 214}')
    return int(text)


def _mm(p: dict[str, Any], key: str, top: float = 5) -> float:
    return _length(p, key, top) * 1000


def _family(cs: float, series: str) -> tuple[str, list[list[float]]]:
    data = _table()[series]
    name = min(data, key=lambda k: abs(float(k) - cs))
    if abs(float(name) - cs) > 0.06:
        raise _bad(f"params.section: one of {', '.join(data)} mm for the series {series}.")
    return name, data[name]


def _ring_name(series: str, row: Any, cs: str) -> dict[str, Any]:
    if series == "as568":
        return {"dash": f"{row[0]:03d}", "d1": row[1] / 1000, "d2": float(cs) / 1000}
    return {"dash": None, "d1": row / 1000, "d2": float(cs) / 1000}


@op("oring_size", ("dash", "d1", "d2", "series", "count"))
def _oring_size(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if (p.get("dash") is None) == (p.get("d1") is None):
        raise _bad("Give dash (the AS568 size) or d1, the inner diameter.", '{"dash": 214}')
    if p.get("dash") is not None:
        number = _dash_of(p)
        cs, d1, tol = _dash(number)
        ctx.units = {"d1": "m", "d2": "m", "d1_tolerance": "m", "outer": "m"}
        ctx.formula = "AS568: d1 inner diameter, d2 section"
        ctx.formatted = (
            f"O-ring {number:03d}: inner diameter {d1:g} +/- {tol:g} mm, section {cs:g} mm."
        )
        return {
            "dash": f"{number:03d}",
            "d1": d1 / 1000,
            "d2": cs / 1000,
            "d1_tolerance": tol / 1000,
            "outer": (d1 + 2 * cs) / 1000,
        }
    d1, count = _mm(p, "d1"), _count(p, "count", 4)
    if count > 20:
        raise _bad("params.count: up to 20.")
    all_series = ("as568", "metric")
    wanted = all_series if p.get("series") is None else (choice(p, "series", all_series),)
    cs = None if p.get("d2") is None else _mm(p, "d2", 0.05)
    rows = []
    for s in wanted:
        found: list[tuple[float, dict[str, Any]]] = []
        for name, sizes in _table()[s].items():
            if cs is not None and abs(float(name) - cs) > 0.11:
                continue
            for r in sizes:
                inner = r[1] if s == "as568" else r
                found.append((abs(inner - d1), {"series": s} | _ring_name(s, r, name)))
        found.sort(key=lambda x: (x[0], x[1]["d2"]))
        rows += [r for _, r in found[:count]]
    if not rows:
        raise _bad("No section like this: 1.78, 2.62, 3.53, 5.33, 6.99 or 1.5 to 5 mm.")
    ctx.units = {"d1": "m", "d2": "m"}
    ctx.formula = "count nearest inner diameters of each table"
    ctx.formatted = (
        f"Nearest to {fmt_sig(d1)} mm: " + "; ".join(_say(r) for r in rows) + " (inner x section)."
    )
    return {"rings": rows}


def _say(r: dict[str, Any]) -> str:
    name = f"{r['dash']} = " if r["dash"] else ""
    return f"{name}{r['d1'] * 1000:g} x {r['d2'] * 1000:g} mm"


def _groove_row(cs: float) -> list[float]:
    """Section, dynamic depth, static depth, width, depth and width of a face seal, radius; between two rows by proportion."""
    rows = _table()["groove"]
    if not rows[0][0] <= cs <= rows[-1][0]:
        raise _bad("O-ring sections from 1 to 12 mm.")
    exact = next((r for r in rows if r[0] == cs), None)
    if exact is not None:
        return exact
    for a, b in pairwise(rows):
        if a[0] < cs < b[0]:
            k = (cs - a[0]) / (b[0] - a[0])
            return [
                cast(float, None) if x is None or y is None else x + k * (y - x)
                for x, y in zip(a, b, strict=True)
            ]
    raise AssertionError


def _backup_width(cs: float) -> float:
    return 1.5 if cs <= 3.6 else 1.8 if cs <= 5.8 else 2.5


_KINDS = ("piston", "rod", "face_internal", "face_external")


def _depth_width(cs: float, kind: str, moving: bool, backup: int) -> tuple[float, float, float]:
    row = _groove_row(cs)
    if kind.startswith("face"):
        return row[4], row[5], row[6]
    if moving and row[1] is None:
        raise _bad("A moving seal needs a section of 1.5 mm or more.")
    depth = row[1] if moving else row[2]
    return depth, row[3] + backup * _backup_width(cs), row[6]


def _squeeze(d1: float, cs: float, seat: float, kind: str) -> tuple[float, float]:
    """Stretch of the ring (negative: pressed together) and its section in the groove."""
    # on the inner diameter of the groove, or against the outer one
    e = (seat if kind in ("piston", "face_external") else seat - 2 * cs) / d1 - 1
    return e, cs / math.sqrt(1 + e)


def _gap_at(curve: str, bar: float) -> float:
    """Largest diametral clearance in mm at a pressure, with the margin."""
    if curve == "backup" and bar < _table()["gap"]["backup"][-1][1]:
        return max(_MARGIN * _table()["gap"]["backup"][-1][0], _gap_at("90", bar))
    rows = _table()["gap"][curve]
    if bar >= rows[0][1]:
        return 0.0
    if bar <= rows[-1][1]:
        return _MARGIN * rows[-1][0]
    for (g1, p1), (g2, p2) in pairwise(rows):
        if p2 <= bar <= p1:
            return _MARGIN * (g1 + (g2 - g1) * math.log(p1 / bar) / math.log(p1 / p2))
    raise AssertionError


def _bar_at(curve: str, gap: float) -> float:
    """Largest pressure in bar for a diametral clearance in mm, with the margin."""
    if curve == "backup":  # beyond its chart the ring still holds like a hard O-ring
        return max(_bar_on("backup", gap), _bar_on("90", gap))
    return _bar_on(curve, gap)


def _bar_on(curve: str, gap: float) -> float:
    rows, g = _table()["gap"][curve], gap / _MARGIN
    if g <= rows[0][0]:
        return rows[0][1]
    for (g1, p1), (g2, p2) in pairwise(rows):
        if g <= g2:
            return p1 * (p2 / p1) ** ((g - g1) / (g2 - g1))
    return 0.0


_CURVES = {"70 Shore A": "70", "90 Shore A": "90", "90 Shore A with a back-up ring": "backup"}


def _hardness(bar: float, gap: float, moving: bool, soft: float) -> tuple[str | None, list[Any]]:
    """First choice that holds, and the pressure held by each."""
    limits = []
    for name, curve in _CURVES.items():
        top = _bar_at(curve, gap / soft)
        if curve == "70":
            top = min(top, 100.0)  # usual limit of the compound, whatever the gap
        if moving and curve != "backup":
            top = min(top, 100.0)  # a moving seal is dragged into the gap
        limits.append([name, top])
    return next((n for n, top in limits if bar <= top * (1 + 1e-9)), None), limits


@op("oring_gap", ("p", "gap", "moving", "silicone"))
def _oring_gap(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("p") is None and p.get("gap") is None:
        raise _bad(
            "Give p, gap (bore minus piston or rod) or both.",
            '{"p": [250, "bar"], "gap": [0.1, "mm"]}',
        )
    soft = 0.4 if yes_no(p, "silicone") else 1.0
    out: dict[str, Any] = {}
    text = []
    bar = 0.0
    if p.get("p") is not None:
        bar = _pressure(p) / 1e5
        out["largest_gap"] = {n: soft * _gap_at(c, bar) / 1000 for n, c in _CURVES.items()}
        text.append(
            f"At {fmt_sig(bar)} bar the clearance on the diameter can be up to "
            + ", ".join(
                f"{fmt_sig(v * 1000, 2)} mm with {n}" for n, v in out["largest_gap"].items()
            )
        )
    if p.get("gap") is not None:
        gap = _length(p, "gap", 0.05) * 1000
        if gap > 2:
            raise _bad("params.gap: the clearance on the diameter, up to 2 mm.")
        pick, limits = _hardness(bar, gap, yes_no(p, "moving"), soft)
        out["largest_pressure"] = {n: v * 1e5 for n, v in limits}
        text.append(
            f"with {fmt_sig(gap)} mm: "
            + ", ".join(f"{n} up to {fmt_sig(v)} bar" for n, v in limits)
        )
        if p.get("p") is not None:
            out["choice"] = pick
            text.append(f"choice: {pick}" if pick else "nothing holds: a closer fit is needed")
            if pick is None:
                ctx.warn("The ring would be pushed into the gap: use a closer fit, such as H7/g6.")
    ctx.units = {"largest_gap": "m", "largest_pressure": "Pa"}
    ctx.formula = "extrusion charts of the makers, with 80 % of the clearance as margin"
    ctx.formatted = "; ".join(text) + "."
    ctx.warn(
        "Clearance = bore minus piston (or rod): the whole gap can lie on one side. Add what the cylinder swells under "
        "pressure. Charts for oil at 70 C or less; back-up ring of hard plastic on the side away from the pressure."
    )
    return out


@op(
    "oring_select",
    ("kind", "D", "p", "moving", "gap", "hole", "shaft", "d2", "series", "both_sides"),
)
def _oring_select(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind, size, bar = choice(p, "kind", _KINDS, "piston"), _mm(p, "D"), _pressure(p) / 1e5
    moving, face = yes_no(p, "moving"), kind.startswith("face")
    rings = 2 if yes_no(p, "both_sides") else 1
    all_series = ("as568", "metric")  # without series: AS568 first, metric when none of them fits
    wanted = all_series if p.get("series") is None else (choice(p, "series", all_series),)
    if face and moving:
        raise _bad("A face seal does not move: kind piston or rod for a moving seal.")
    zones: tuple[str, str] | None = None
    if face:
        gap = 0.0
        pick = "70 Shore A" if bar <= 100 else "90 Shore A" if bar <= 420 else None
        limits: list[Any] = [["70 Shore A", 100.0], ["90 Shore A", 420.0]]
    else:
        if p.get("gap") is not None:
            gap = _length(p, "gap", 0.05) * 1000
        else:
            if size > 500:
                raise _bad("Above 500 mm give gap, the clearance between the two parts.")
            tight = bar > 100
            zones = (
                str(p.get("hole", "H7" if tight else "H8")),
                str(p.get("shaft", "g6" if tight else "f7")),
            )
            ends = []
            for text, hole in zip(zones, (True, False), strict=True):
                m = re.fullmatch(r"\s*([A-Za-z]{1,2})(\d{1,2})\s*", text)
                if m is None or m[1].isupper() != hole or not 1 <= int(m[2]) <= 18:
                    raise _bad(
                        "params.hole and params.shaft: zones such as H7 and g6.",
                        '{"hole": "H7", "shaft": "g6"}',
                    )
                ends.append(_limits(size, m[1].lower(), int(m[2]), hole))
            gap = (ends[0][0] - ends[1][1]) / 1000
            if gap <= 0:
                raise _bad(
                    "These two zones leave no clearance: the parts would not go together freely."
                )
        pick, limits = _hardness(bar, gap, moving, 1.0)
    backup = 0 if pick is not None and "back-up" not in pick else 0 if face else rings
    top_e, low_e = {
        "piston": (0.06, 0.0),
        "rod": (0.01, -0.03),
        "face_internal": (0.01, -0.03),
        "face_external": (0.06, 0.0),
    }[kind]
    best: list[dict[str, Any]] = []
    for series in wanted:
        if best:
            break
        for name, rows in _table()[series].items():
            cs = float(name)
            if cs < 1.5 or (p.get("d2") is not None and abs(cs - _mm(p, "d2", 0.05)) > 0.11):
                continue
            depth, width, radius = _depth_width(cs, kind, moving, backup)
            seat = {
                "piston": size - 2 * depth,
                "rod": size + 2 * depth,
                "face_internal": size,
                "face_external": size,
            }[kind]
            if seat <= 0:
                continue
            fits = []
            for r in rows:
                d1 = r[1] if series == "as568" else r
                if (seat if kind in ("piston", "face_external") else seat - 2 * cs) <= 0:
                    continue
                e, real = _squeeze(d1, cs, seat, kind)
                if low_e - 1e-9 <= e <= top_e + 1e-9 and (moving or real >= depth / 0.85):
                    aim = 0.02 if kind in ("piston", "face_external") else -0.01
                    fits.append((abs(e - aim), e, real, r))
            if not fits:
                continue
            _, e, real, r = min(fits, key=lambda x: x[0])
            best.append(
                {"series": series}
                | _ring_name(series, r, name)
                | {
                    "groove_diameter": seat / 1000,
                    "groove_depth": depth / 1000,
                    "groove_width": width / 1000,
                    "corner_radius": radius / 1000,
                    "stretch": e,
                    "squeeze": (real - depth) / real,
                    "fill": math.pi / 4 * real**2 / ((width - backup * _backup_width(cs)) * depth),
                }
            )
    if not best:
        raise _bad(
            "No ring of the tables fits this diameter: try another series or section, or a cord cut to length."
        )
    # usual sections: a thicker ring for a larger diameter
    usual = 1.78 if size <= 18 else 2.62 if size <= 38 else 3.53 if size <= 114 else 5.33
    usual = 6.99 if size > 200 else usual
    first = min(best, key=lambda r: abs(r["d2"] * 1000 - usual))
    out = first | {
        "choice": pick,
        "clearance": gap / 1000,
        "backup_rings": backup,
        "largest_pressure": {n: v * 1e5 for n, v in limits},
        "other_sections": [
            {k: r[k] for k in ("dash", "d1", "d2", "groove_depth", "groove_width")}
            for r in best
            if r is not first
        ],
    }
    ctx.units = {
        k: "m"
        for k in (
            "d1",
            "d2",
            "groove_diameter",
            "groove_depth",
            "groove_width",
            "corner_radius",
            "clearance",
        )
    } | {"largest_pressure": "Pa"}
    ctx.formula = "stretch = seat / d1 - 1; section falls with sqrt(1 + stretch); squeeze = 1 - depth / section"
    where = (
        f"groove {'outer' if kind in ('rod', 'face_internal') else 'inner'} diameter "
        f"{fmt_sig(first['groove_diameter'] * 1000, 5)} mm"
    )
    ctx.formatted = (
        f"O-ring {_say(first)}, {pick or 'no hardness holds'}; {where}, depth "
        f"{fmt_sig(first['groove_depth'] * 1000, 3)} mm, "
        f"width {fmt_sig(first['groove_width'] * 1000, 3)} mm"
        + (f" with {backup} back-up ring{'s' if backup > 1 else ''}" if backup else "")
        + f"; squeeze {fmt_sig(first['squeeze'] * 100, 3)} %, fill {fmt_sig(first['fill'] * 100, 3)} %"
        + (
            f"; clearance up to {fmt_sig(gap * 1000, 3)} um"
            + (f" with {zones[0]}/{zones[1]}" if zones else "")
            if not face
            else ""
        )
        + "."
    )
    if pick is None:
        ctx.warn(
            "Above the limit of every ring here: the two parts must touch metal on metal, or use a special seal."
            if face
            else "The ring would be pushed into the gap at this pressure: closer fit, or a special seal."
        )
    ctx.warn(
        "groove_depth is measured from the other part (clearance included). D: bore for piston, rod diameter "
        "for rod, outer "
        "diameter of the groove for face_internal, inner for face_external. Compound: oring_material."
    )
    return out


@op("oring_groove", ("d1", "d2", "dash", "kind", "D", "depth", "width", "moving", "swell"))
def _oring_groove(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    """Check of a groove already drawn."""
    kind, moving = choice(p, "kind", _KINDS, "piston"), yes_no(p, "moving")
    if p.get("dash") is not None:
        cs, d1, _ = _dash(_dash_of(p))
    else:
        d1, cs = _mm(p, "d1"), _mm(p, "d2", 0.05)
    size, depth, width = _mm(p, "D"), _mm(p, "depth", 0.05), _mm(p, "width", 0.1)
    seat = {"piston": size - 2 * depth, "rod": size + 2 * depth}.get(kind, size)
    if seat <= 0 or (kind in ("rod", "face_internal") and seat <= 2 * cs):
        raise _bad("The groove is larger than the part: check D, depth and d2.")
    e, real = _squeeze(d1, cs, seat, kind)
    if not -0.2 < e < 1:
        raise _bad(
            f"This ring is {fmt_sig(abs(e) * 100)} % away from its seat: it is the wrong size."
        )
    swell = _opt(p, "swell", None, 0.0)
    if swell > 1:
        raise _bad("params.swell: growth of the volume as a share, 0.1 for 10 %.")
    squeeze = 1 - depth / real
    fill = math.pi / 4 * real**2 * (1 + swell) / (depth * width)
    low, high = (0.08, 0.20) if moving else (0.15, 0.32)
    wrong = []
    if not low <= squeeze <= high:
        wrong.append(
            f"squeeze outside {low * 100:g}-{high * 100:g} % for a {'moving' if moving else 'still'} seal"
        )
    if fill > 0.9:
        wrong.append("groove too full: leave at least 10 % for heat and swelling")
    if fill < 0.55:
        wrong.append("groove too wide: the ring rolls when the pressure turns")
    ends = (0, 0.06) if kind in ("piston", "face_external") else (-0.03, 0.01)
    if not ends[0] - 1e-9 <= e <= ends[1] + 1e-9:
        wrong.append(f"stretch outside {ends[0] * 100:g} to {ends[1] * 100:g} %")
    for w in wrong:
        ctx.warn(w[0].upper() + w[1:] + ".")
    ctx.units = {"seat": "m", "section": "m"}
    ctx.formula = (
        "section' = d2 / sqrt(1 + stretch); squeeze = 1 - depth / section'; fill = pi/4 section'^2 / "
        "(depth width)"
    )
    ctx.formatted = (
        f"Squeeze {fmt_sig(squeeze * 100, 3)} %, fill {fmt_sig(fill * 100, 3)} %, stretch {fmt_sig(e * 100, 2)} %: "
        + ("; ".join(wrong) if wrong else "good")
        + "."
    )
    return {
        "seat": seat / 1000,
        "stretch": e,
        "section": real / 1000,
        "squeeze": squeeze,
        "fill": fill,
        "ok": not wrong,
    }


_FLUIDS = (
    "mineral_oil",
    "water",
    "water_glycol",
    "phosphate_ester",
    "synthetic_ester",
    "vegetable_oil",
    "petrol",
    "brake_fluid",
    "air",
    "steam",
)
# lowest and highest temperature in C, then good (2), fair (1) or bad (0) for each of the fluids
_COMPOUNDS: dict[str, tuple[int, int, tuple[int, ...]]] = {
    "NBR": (-30, 100, (2, 2, 2, 0, 1, 2, 1, 0, 2, 0)),
    "HNBR": (-25, 150, (2, 2, 2, 0, 2, 2, 1, 0, 2, 0)),
    "FKM": (-15, 200, (2, 1, 0, 1, 2, 2, 2, 0, 2, 0)),
    "EPDM": (-45, 150, (0, 2, 2, 2, 0, 0, 0, 2, 2, 2)),
    "VMQ": (-55, 200, (1, 1, 1, 0, 0, 1, 0, 1, 2, 0)),
    "PTFE": (-180, 250, (2, 2, 2, 2, 2, 2, 2, 2, 2, 2)),
}


@op("oring_material", ("fluid", "t_min", "t_max", "moving"))
def _oring_material(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    fluid = choice(p, "fluid", _FLUIDS)
    low, high = celsius(p, "t_min", 0.0), celsius(p, "t_max", 60.0)
    if low > high:
        raise _bad("t_min is above t_max.")
    i, rows = _FLUIDS.index(fluid), []
    for name, (a, b, marks) in _COMPOUNDS.items():
        why = []
        if marks[i] == 0:
            why.append(f"attacked by {fluid.replace('_', ' ')}")
        if low < a:
            why.append(f"stiff below {a} C")
        if high > b:
            why.append(f"too hot above {b} C")
        if yes_no(p, "moving") and name == "VMQ":
            why.append("too weak to move")
        verdict = "no" if why else "good" if marks[i] == 2 else "fair"
        rows.append(
            {
                "compound": name,
                "verdict": verdict,
                "t_low": a,
                "t_high": b,
                "why": "; ".join(why) or None,
            }
        )
    good = [r["compound"] for r in rows if r["verdict"] == "good"]
    fair = [r["compound"] for r in rows if r["verdict"] == "fair"]
    if not good and not fair:
        ctx.warn("No usual compound holds: ask a maker of seals (FFKM or metal seals).")
    ctx.formula = "table of the usual compounds: fluid and range of temperature"
    ctx.formatted = (
        f"{fluid.replace('_', ' ')}, {fmt_sig(low)} to {fmt_sig(high)} C: good {', '.join(good) or 'none'}"
        + (f"; fair {', '.join(fair)}" if fair else "")
        + "."
    )
    ctx.warn(
        "General guide: the maker of the seal has the last word on the compound and on the fluid with its "
        "additives. EPDM "
        "never with mineral oil or grease. PTFE is hard: only with an energised or back-up ring."
    )
    return {"good": good, "fair": fair, "compounds": rows}


# ---------------------------------------------------------------- flanges


def _screw(bolt: str) -> tuple[float, float]:
    """Diameter in m and stress area in m2 (ISO 898-1) of a coarse screw."""
    from .eng_tables import _PITCH  # pyright: ignore[reportPrivateUsage]

    m = re.fullmatch(r"\s*[Mm](\d+(?:\.\d+)?)\s*", str(bolt))
    if m is None or f"{float(m[1]):g}" not in _PITCH:
        raise _bad(
            "params.bolt: a coarse ISO thread such as M16.", '{"bolt": "M16", "n": 8, "class": 8.8}'
        )
    d = float(m[1])
    return d / 1000, math.pi / 4 * (d - 0.938194 * _PITCH[f"{d:g}"]) ** 2 / 1e6


_CLASSES = {"5.6": 300e6, "8.8": 640e6, "10.9": 940e6, "12.9": 1100e6}


def _class(p: dict[str, Any], default: str = "8.8") -> tuple[str, float]:
    name = str(p.get("class", default)).strip()
    if name not in _CLASSES:
        raise _bad(f"params.class: one of {', '.join(_CLASSES)}.", '{"class": "8.8"}')
    return name, _CLASSES[name]


def _joint(
    force: float, bolt: str, n: int, yield_: float, k: float = 0.17, use: float = 0.7
) -> dict[str, float]:
    d, area = _screw(bolt)
    preload = use * yield_ * area
    return {
        "opening_force": force,
        "force_each": force / n,
        "preload_each": preload,
        "torque": k * d * preload,
        "opening_safety": n * preload / force,
    }


_JOINT_UNITS = {"opening_force": "N", "force_each": "N", "preload_each": "N", "torque": "N m"}


@op("flange_bolts", ("p", "D_seal", "bolt", "n", "class", "k", "preload_share", "gasket_force"))
def _flange_bolts(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    seal, n = _length(p, "D_seal", 5), _count(p, "n")
    name, yield_ = _class(p)
    if p.get("bolt") is None:
        raise _bad("Give bolt.", '{"bolt": "M16"}')
    force = _pressure(p) * math.pi / 4 * seal**2 + _opt(p, "gasket_force", "force", 0.0)
    out = _joint(force, p["bolt"], n, yield_, share(p, "k", 0.2), share(p, "preload_share", 0.7))
    ctx.units = dict(_JOINT_UNITS)
    ctx.formula = "F = p pi/4 D^2; preload = share Re As; T = k d F; safety = n preload / F"
    ctx.formatted = (
        f"The pressure opens the flange with {fmt_sig(force / 1000, 4)} kN, {fmt_sig(force / n / 1000, 4)} kN "
        f"on each of {n} "
        f"{p['bolt']} {name}; preload {fmt_sig(out['preload_each'] / 1000, 4)} kN with "
        f"{fmt_sig(out['torque'], 3)} N m: "
        f"{fmt_sig(out['opening_safety'], 3)} times the opening force."
    )
    if out["opening_safety"] < 1.5:
        ctx.warn(
            "Less than 1.5: larger or stronger screws, or more of them. The tightening alone varies by 25-30 %."
        )
    ctx.warn(
        "D_seal: outer diameter reached by the pressure (outside of the O-ring, not the bore). k 0.2 dry, "
        "about 0.14 oiled. "
        "Pulses of pressure: check the fatigue of the screws."
    )
    return out


def _pick(rows: list[list[Any]], p: dict[str, Any], bore: Any) -> tuple[list[Any], float | None]:
    """The row of a size, or the smallest one wide enough for Q at v_max."""
    if (p.get("size") is None) == (p.get("Q") is None):
        raise _bad(
            "Give size (as 1 1/4) or Q with v_max.",
            '{"Q": [200, "L/min"], "v_max": 5, "p": [210, "bar"]}',
        )
    if p.get("size") is not None:
        text = re.sub(r"\s+", " ", str(p["size"]).replace('"', "").strip())
        row = next((r for r in rows if r[0] == text), None)
        if row is None:
            raise _bad(f"params.size: one of {', '.join(r[0] for r in rows)}.")
        return row, None
    q, v = _flow(p), need(p, "v_max", "velocity")
    d = math.sqrt(4 * q / (math.pi * v)) * 1000
    return next((r for r in rows if bore(r) >= d * (1 - 1e-9)), []), d


def _bolt_text(ctx: Ctx, out: dict[str, Any]) -> str:
    if out["opening_safety"] < 1.5:
        ctx.warn("The usual preload is less than 1.5 times the opening force: use class 10.9.")
    return f"opening force {fmt_sig(out['opening_force'] / 1000, 3)} kN, preload {fmt_sig(out['opening_safety'], 3)} times that"


@op("sae_flange", ("size", "Q", "v_max", "p", "series", "class"))
def _sae(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    bar = _pressure(p) / 1e5
    data, options = _table(), {"3000": "sae61", "6000": "sae62"}
    wanted = list(options) if p.get("series") is None else [choice(p, "series", tuple(options))]
    bores = dict(_lines()["ports"]["SAE"])
    found: list[Any] = []
    need_d: float | None = None
    if p.get("series") is None and p.get("size") is not None:
        asked = re.sub(r"\s+", " ", str(p["size"]).replace('"', "").strip())
        wanted = [s for s in wanted if any(r[0] == asked for r in data[options[s]])] or ["3000"]
    for s in wanted:
        rows = data[options[s]]
        if p.get("size") is None:
            rows = [r for r in rows if r[5] >= bar * (1 - 1e-9)]
        row, need_d = _pick(rows, p, lambda r: bores[r[0]])
        if row and row[5] >= bar * (1 - 1e-9):
            found.append((s, row))
    if not found:
        ctx.formatted = (
            f"No SAE flange for {fmt_sig(bar)} bar at this size: series 6000 up to 414 bar and 3 inches; use two "
            "lines, or a "
            "square flange."
        )
        ctx.formula = "table of ISO 6162"
        return {"ok": False, "size": None}
    s, row = min(found, key=lambda x: (x[1][1], x[0]))
    ring = _dash(row[6])
    seat = data["seat"][str(row[6])]
    name, yield_ = _class(p, "10.9")
    joint = _joint(bar * 1e5 * math.pi / 4 * (seat / 1000) ** 2, row[4], 4, yield_)
    bore = bores[row[0]] / 1000
    out: dict[str, Any] = {
        "ok": True,
        "series": s,
        "size": row[0],
        "DN": row[1],
        "bolt_distance_long": row[2] / 1000,
        "bolt_distance_short": row[3] / 1000,
        "bolt": row[4],
        "largest_pressure": row[5] * 1e5,
        "oring": f"{row[6]} ({ring[1]:g} x {ring[0]:g} mm)",
        "groove_outer": seat / 1000,
        "bore": bore,
    } | joint
    if need_d is not None:
        out["velocity"] = _flow(p) / (math.pi / 4 * bore**2)
    ctx.units = {
        "bolt_distance_long": "m",
        "bolt_distance_short": "m",
        "largest_pressure": "Pa",
        "groove_outer": "m",
        "bore": "m",
        "velocity": "m/s",
    } | _JOINT_UNITS
    ctx.formula = (
        "ISO 6162-1 (3000 psi) and 6162-2 (6000 psi); d = sqrt(4 Q / (pi v)); F = p pi/4 "
        "D_seal^2; torque with k 0.17, lightly oiled"
    )
    ctx.formatted = (
        f'SAE {s} psi, {row[0]}" (DN {row[1]}): 4 {row[4]} at {row[2]:g} x {row[3]:g} mm, '
        f"O-ring {out['oring']}, up to {row[5]} bar"
        + (f", {fmt_sig(out['velocity'], 3)} m/s" if need_d is not None else "")
        + f"; {_bolt_text(ctx, joint)} ({name})."
    )
    ctx.warn(
        "The pressure falls with the size in the series 3000: read largest_pressure. Older 6000 flanges of 1 "
        "1/4 have M14 "
        "screws. O-ring of 90 Shore A. The maker of the flange gives the torque."
    )
    return out


@op("square_flange", ("size", "Q", "v_max", "p", "class"))
def _square(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    bar = _pressure(p) / 1e5
    if bar > 400:
        raise _bad("ISO 6164 stops at 400 bar.")
    s = "square250" if bar <= 250 else "square400"
    rows, bores = _table()[s], dict(_lines()["ports"][s])
    bores["3/8"] = 10
    row, need_d = _pick(rows, p, lambda r: bores[r[0]])
    if not row:
        ctx.formula, ctx.formatted = (
            "table of ISO 6164",
            "No square flange is wide enough: use two lines.",
        )
        return {"ok": False, "size": None}
    circle, bolt, torque, ring = row[2], row[3], row[4], row[5]
    side = None if circle is None else circle / math.sqrt(2)
    name = ring if isinstance(ring, str) else "{1:g} x {0:g} mm".format(*_dash(ring))
    cs, d1 = (2.65, 17.0) if isinstance(ring, str) else _dash(ring)[:2]
    cls, yield_ = _class(p)
    joint = _joint(bar * 1e5 * math.pi / 4 * ((d1 + 2 * cs) / 1000) ** 2, bolt, 4, yield_)
    bore = bores[row[0]] / 1000
    out: dict[str, Any] = {
        "ok": True,
        "series": s[-3:],
        "size": row[0],
        "DN": row[1],
        "bolt_circle": None if circle is None else circle / 1000,
        "bolt_side": None if side is None else side / 1000,
        "bolt": bolt,
        "usual_torque": torque,
        "oring": name if isinstance(ring, str) else f"{ring} ({name})",
        "bore": bore,
    } | joint
    if need_d is not None:
        out["velocity"] = _flow(p) / (math.pi / 4 * bore**2)
    ctx.units = {
        "bolt_circle": "m",
        "bolt_side": "m",
        "bore": "m",
        "velocity": "m/s",
        "usual_torque": "N m",
    } | _JOINT_UNITS
    ctx.formula = "ISO 6164; side between screws = circle / sqrt(2); F = p pi/4 D_seal^2; torque with k 0.17, lightly oiled"
    ctx.formatted = (
        f'Square flange {s[-3:]} bar, {row[0]}" (DN {row[1]}): 4 {bolt}'
        + (
            ""
            if side is None
            else f" on a circle of {circle} mm ({fmt_sig(side, 4)} mm between them)"
        )
        + f", O-ring {out['oring']}, {torque} N m; {_bolt_text(ctx, joint)} ({cls})."
    )
    ctx.warn(
        "The torque of the standard is for lubricated 8.8 screws. Larger flanges of the makers (5 to 10 "
        "inches) are not here."
    )
    return out


@op("pn_flange", ("DN", "PN", "p", "bolt_circle", "D"))
def _pn(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    data = _table()["pn"]
    # "DN50" and "PN 16" as they are written on the flange
    p = {
        k: re.sub(rf"^\s*{k}\s*", "", v) if k in ("DN", "PN") and isinstance(v, str) else v
        for k, v in p.items()
    }
    dn = _count(p, "DN")
    if p.get("PN") is not None:
        pn = f"{_count(p, 'PN')}"
        if pn not in data:
            raise _bad(f"params.PN: one of {', '.join(data)}.", '{"DN": 50, "PN": 40}')
        names = [pn]
        if p.get("p") is not None and _pressure(p) > int(pn) * 1e5 * (1 + 1e-9):
            ctx.warn(f"The pressure is above PN {pn}.")
    elif p.get("p") is not None:
        bar = _pressure(p) / 1e5
        names = [k for k in data if int(k) >= bar * (1 - 1e-9)]
        if not names:
            raise _bad("EN 1092-1 stops here at PN 100: use an SAE or a square flange.")
    elif p.get("D") is not None or p.get("bolt_circle") is not None:
        names = list(data)
    else:
        raise _bad(
            "Give PN, p, or a measured D or bolt_circle to recognise a flange.",
            '{"DN": 50, "p": [30, "bar"]}',
        )
    found = []
    for pn in names:
        r = next((r for r in data[pn] if r[0] == dn), None)
        if r is None:
            continue
        if p.get("D") is not None and abs(r[2] - _mm(p, "D", 3)) > 3:
            continue
        if p.get("bolt_circle") is not None and abs(r[3] - _mm(p, "bolt_circle", 3)) > 1.5:
            continue
        found.append((pn, r))
    if not found:
        raise _bad(
            f"No flange like this: DN {', '.join(str(r[0]) for r in data['40'])} (450 not above PN 40)."
        )
    pn, r = found[0]
    ctx.units = {
        k: "m"
        for k in ("pipe_outer", "outer_diameter", "bolt_circle", "hole", "thickness_welding_neck")
    }
    ctx.formula = "table of EN 1092-1"
    same = [k for k, x in found if x[1:7] == r[1:7]]
    ctx.formatted = (
        f"DN {dn} PN {pn}: outer diameter {r[2]} mm, {r[5]} {r[6]} on a circle of {r[3]} mm, holes {r[4]} mm, "
        f"pipe {r[1]:g} mm"
        + (f"; same holes as PN {', '.join(same[1:])}" if len(same) > 1 else "")
        + "."
    )
    if dn == 65 and pn in ("10", "16"):
        ctx.warn("DN 65 PN 10 and 16 are also made with 4 holes: look at the flange on the pipe.")
    ctx.warn(
        "PN is the pressure in bar at room temperature: it falls with the heat and with the steel (tables of "
        "EN 1092-1)."
    )
    return {
        "PN": int(pn),
        "DN": dn,
        "pipe_outer": r[1] / 1000,
        "outer_diameter": r[2] / 1000,
        "bolt_circle": r[3] / 1000,
        "hole": r[4] / 1000,
        "n": r[5],
        "bolt": r[6],
        "thickness_welding_neck": None if r[7] is None else r[7] / 1000,
        "same_dimensions": [int(k) for k in same],
    }


@op("threaded_sleeve", ("size", "class"))
def _sleeve(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    name = choice({"class": str(p.get("class", 3000))}, "class", ("3000", "6000"))
    text = re.sub(r"\s+", " ", str(p.get("size", "")).replace('"', "").strip())
    row = next((r for r in _table()["sleeve"][name] if r[0] == text), None)
    if row is None:
        raise _bad(
            f"params.size: one of {', '.join(r[0] for r in _table()['sleeve'][name])}.",
            '{"size": "1/2", "class": 3000}',
        )
    ctx.units = {"outer": "m", "length": "m"}
    ctx.formula = "table of ASME B16.11"
    ctx.formatted = (
        f'Threaded sleeve {text}" class {name}: outer diameter {row[1]} mm, '
        f"length {row[2]} mm (half: {row[2] / 2:g} mm)."
    )
    ctx.warn("The class is not the pressure in psi: the pipe that screws into it sets the limit.")
    return {
        "size": text,
        "class": int(name),
        "outer": row[1] / 1000,
        "length": row[2] / 1000,
        "half_length": row[2] / 2000,
    }


# ---------------------------------------------------------------- rings and eyes


@op("circlip", ("shaft", "bore", "heavy", "Re", "F", "safety", "edge", "layers"))
def _circlip(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if (p.get("shaft") is None) == (p.get("bore") is None):
        raise _bad("Give shaft or bore, the diameter of the part.", '{"shaft": [30, "mm"]}')
    key = "shaft" if p.get("shaft") is not None else "bore"
    rows = _table()["circlip"][key + ("_heavy" if yes_no(p, "heavy") else "")]
    d = _mm(p, key, 1)
    row = next((r for r in rows if abs(r[0] - d) < 1e-6), None)
    if row is None:
        near = sorted(rows, key=lambda r: abs(r[0] - d))[:4]
        raise _bad(
            f"No circlip for {fmt_sig(d)} mm; the nearest are {', '.join(f'{r[0]:g}' for r in sorted(near))} mm."
        )
    re_, safety = _opt(p, "Re", "pressure", 200e6), _opt(p, "safety", None, 2.0)
    if safety < 1 or not 2e6 <= re_ <= 3e9:
        raise _bad(
            'safety is 1 or more; Re is the yield of the part, as [355, "MPa"]; a printed plastic has 30 to 70 MPa.'
        )
    soft = re_ < 1e8 or p.get("layers") is not None  # layers says that the part is printed
    area = math.pi / 4 * abs(row[0] ** 2 - row[2] ** 2) / 1e6
    load = re_ * area / 1.2 / safety
    # a plastic part also shears off: the collar between the groove and the end, on the circle of the groove
    edge = (
        _opt(p, "edge", "length", 0.0)
        or (max(row[4], 2.0 * abs(row[0] - row[2])) if soft else row[4]) / 1000
    )
    if edge < row[4] / 1000 * (1 - 1e-9):
        raise _bad(
            f"params.edge: at least {row[4]:g} mm between the groove and the end of the part."
        )
    across = choice(p, "layers", ("along_axis", "flat"), "along_axis") == "along_axis"
    if soft:
        # printed with the axis upright the ring pulls the layers apart: half of the strength is left between them
        collar = (
            math.pi * row[2] / 1000 * edge * 0.577 * re_ * (0.5 if across else 1.0) / 2 / safety
        )
        load = min(load, collar)
    name = "DIN 471" if key == "shaft" else "DIN 472"
    out: dict[str, Any] = {
        "standard": name,
        "thickness": row[1] / 1000,
        "groove_diameter": row[2] / 1000,
        "groove_width": row[3] / 1000,
        "edge_distance": row[4] / 1000,
        "groove_load": load,
    }
    if soft:
        out["edge"] = edge
    if p.get("F") is not None:
        out["ok"] = need(p, "F", "force") <= load * (1 + 1e-9)
        if not out["ok"]:
            ctx.warn(
                "The groove would give way: heavy series, a stronger part, a longer edge, or a shoulder."
            )
    ctx.units = {
        "thickness": "m",
        "groove_diameter": "m",
        "groove_width": "m",
        "edge_distance": "m",
        "groove_load": "N",
    }
    if soft:
        ctx.units["edge"] = "m"
        ctx.warn(
            "Plastic part: the smaller of the pressure in the groove and the shear of the collar, with half of "
            "the strength between the "
            "layers (layers flat when the axis lies on the bed) and the shear uneven by 2. For a load that stays "
            "take a quarter of Re. "
            "Put a steel washer under the ring."
        )
    ctx.formula = "table; load of the groove F = Re pi/4 |d1^2 - d2^2| / (1.2 safety); plastic: pi d2 edge 0.577 Re/(2 safety)"
    ctx.formatted = (
        f"{name} for {row[0]:g} mm: thickness {row[1]:g} mm, groove {row[2]:g} mm wide {row[3]:g} mm "
        f"(H13), at least {row[4]:g} mm "
        f"from the edge; the groove holds {fmt_sig(load / 1000, 3)} kN with safety {fmt_sig(safety)}."
    )
    ctx.warn(
        "The load is for a part with a sharp edge: a rounded or chamfered part bends the ring and holds much "
        "less. The ring "
        "itself and the speed limit are in the tables of the maker."
    )
    return out


@op("eye_bolt", ("mass", "n", "angle_deg", "size"))
def _eye(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mass, n = need(p, "mass", "mass"), _count(p, "n", 1)
    angle = _opt(p, "angle_deg", None, 0.0)
    if angle > 45:
        raise _bad(
            "params.angle_deg: angle of the sling from the vertical, up to 45 degrees for an eye bolt."
        )
    if n > 4 or (n == 1 and angle > 0):
        raise _bad(
            "One eye bolt pulls straight up; with 2, 3 or 4 of them give angle_deg from the vertical."
        )
    column = 1 if angle == 0 else 2
    counted = n if n <= 2 else 2 if angle == 0 else 3  # a rigid load can hang from a part of them
    each = mass / counted
    rows = _table()["eye"]
    if p.get("size") is not None:
        text = str(p["size"]).strip().upper()
        row = next((r for r in rows if text == f"M{r[0]}"), None)
        if row is None:
            raise _bad(f"params.size: M{', M'.join(str(r[0]) for r in rows)}.")
    else:
        row = next((r for r in rows if r[column] >= each * (1 - 1e-9)), None)
    if row is None:
        ctx.formula, ctx.formatted = (
            "table of DIN 580",
            "Too heavy for an eye bolt: use a lifting lug.",
        )
        return {"ok": False, "size": None, "share": each}
    limit = row[column]
    ok = each <= limit * (1 + 1e-9)
    ctx.units = {"share": "kg", "allowed_each": "kg", "allowed_mass": "kg"}
    ctx.formula = "table of DIN 580: load of each eye along its axis, or up to 45 degrees"
    ctx.formatted = (
        f"M{row[0]}: each eye carries {fmt_sig(each, 4)} kg of {limit} kg allowed"
        + (f" with slings at {fmt_sig(angle)} degrees" if angle else "")
        + (f"; {counted} of the {n} eyes are counted" if counted < n else "")
        + ("." if ok else ": not enough.")
    )
    if not ok:
        ctx.warn("Overloaded: a larger eye bolt.")
    ctx.warn(
        "Eye bolts DIN 580 of C15E screwed down to the collar, pulled in the plane of the ring, never "
        "sideways. The load table "
        "already holds the safety factor of the standard. Follow the rules on lifting."
    )
    return {
        "ok": ok,
        "size": f"M{row[0]}",
        "share": each,
        "allowed_each": limit,
        "allowed_mass": limit * counted,
    }
