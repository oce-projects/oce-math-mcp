"""eng_calc: technical drawing and tolerances (D211): general tolerances, limits of threads, errors of form from measured
points, virtual condition and envelope, choice of a fit, sheet and scale, symbols, safety signs, developments of sheet
shapes, axonometric and orthographic views, roughness by process.
"""

from __future__ import annotations

import json
import math
import re
from collections.abc import Callable
from functools import cache
from importlib.resources import files
from typing import Any

import numpy as np
from scipy.optimize import linprog
from scipy.spatial import ConvexHull, QhullError

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need
from .eng_design import number, op, sentence
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt


@cache
def _data() -> dict[str, Any]:
    at = files("oce_math_mcp").joinpath("data", "drawing.json")
    return json.loads(at.read_text(encoding="utf-8"))


def _mm(v: float, digits: int = 5) -> str:
    return fmt_sig(v * 1e3, digits)


def _row(rows: list[list[Any]], size: float) -> list[Any] | None:
    """The row whose range holds a size in mm: above the first number, up to the second."""
    return next((r for r in rows if size <= r[0] + 1e-9), None)


# ------------------------------------------------------------------ general tolerances

_CLASSES = {
    "linear": ("f", "m", "c", "v"), "radius": ("f", "m", "c", "v"), "angle": ("f", "m", "c", "v"),
    "straightness": ("H", "K", "L"), "flatness": ("H", "K", "L"), "perpendicularity": ("H", "K", "L"),
    "symmetry": ("H", "K", "L"), "runout": ("H", "K", "L"),
    "rubber_fixed": ("M1", "M2", "M3", "M4"), "rubber_closure": ("M1", "M2", "M3", "M4"),
    "die_cast_aluminium": ("precision", "standard"),
    "casting": tuple(f"CT{i}" for i in range(4, 13)), "weld_linear": ("A", "B", "C", "D"), "weld_flat": ("E", "F", "G", "H"),
}  # fmt: skip


@op("general_tolerance", ("kind", "class", "size"))
def _general(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", tuple(_CLASSES), "linear")
    names = _CLASSES[kind]
    usual = {
        "f": "m",
        "H": "K",
        "M1": "M3",
        "precision": "standard",
        "CT4": "CT9",
        "A": "B",
        "E": "F",
    }[names[0]]
    grade = choice(p, "class", names, usual)
    place = names.index(grade) + 1
    unit = "degrees" if kind == "angle" else "mm"
    if kind == "runout":
        value, zone = {"H": 0.1, "K": 0.2, "L": 0.5}[grade], True
        size = None
    else:
        size = need(p, "size", "length") * 1e3
        zone = kind in ("straightness", "flatness", "perpendicularity", "symmetry", "weld_flat")
        if kind == "die_cast_aluminium":
            value = {"precision": 0.05, "standard": 0.25}[grade] + 0.025 * max(0.0, size / 25.4 - 1)
        else:
            key = "flatness" if kind == "straightness" else kind
            row = _row(_data()["general"][key], size)
            if size < 0.5 and kind in ("linear", "radius"):
                raise _bad(
                    "Below 0.5 mm the general tolerances say nothing: write the limits beside the size."
                )
            if row is None:
                if not kind.startswith("rubber"):
                    raise _bad(
                        f"params.size: the table of {kind} stops before {size:g} mm: write the tolerance beside the size."
                    )
                value = (
                    size
                    / 100
                    * {
                        "rubber_fixed": (0.3, 0.5, 0.8, 1.5),
                        "rubber_closure": (0.4, 0.7, 1.3, 1.5),
                    }[kind][place - 1]
                )
            else:
                value = row[place]
                if kind == "casting" and value is not None:
                    value /= 2  # the table gives the whole band
            if value is None:
                raise _bad(
                    f"params.class {grade} has no value for {size:g} mm: choose the next class, or write the tolerance."
                )
    out: dict[str, Any] = {"class": grade}
    factor = math.pi / 180 if kind == "angle" else 1e-3
    if zone:
        out["zone"] = value * factor
        said = [f"{kind} {grade}: zone {value:g} mm wide"]
    else:
        out["plus_minus"] = value * factor
        said = [f"{kind.replace('_', ' ')} {grade}: +- {fmt_sig(value, 3)} {unit}"]
        if kind != "angle" and size is not None:
            out["low"], out["high"] = (size - value) * 1e-3, (size + value) * 1e-3
            said.append(f"from {size - value:g} to {size + value:g} mm")
    if kind == "angle":
        ctx.warn("params.size is the shorter side of the angle.")
    if kind == "casting":
        ctx.warn(
            "ISO 8062-3 writes the grade as DCTG 9. Sand by hand gives 11 to 13, by machine 8 to 10, gravity die 7 to 9, "
            "lost wax 4 to 6. Add the stock where it is machined."
        )
    elif kind.startswith("weld"):
        ctx.warn(
            "It holds only if the drawing says it: ISO 13920-BF, class of the lengths and class of the flatness."
        )
    elif zone:
        ctx.warn(
            "ISO 2768-2 is withdrawn, ISO 22081 took its place: write the zone you need on a new drawing."
        )
    elif kind in ("linear", "radius", "angle"):
        ctx.warn(
            f"It holds only if the drawing says it: ISO 2768-{grade}. Where a part fits another, write the tolerance."
        )
    else:
        ctx.warn("From the guide of one maker: agree the class with who makes the piece.")
    ctx.formula = "table of the general tolerances, by class and range of size"
    _set(ctx, out, {"zone low high": "m", "plus_minus": "rad" if kind == "angle" else "m"})
    ctx.formatted = sentence(said)
    return out


_R40 = (1, 1.06, 1.12, 1.18, 1.25, 1.32, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2, 2.12, 2.24, 2.36, 2.5, 2.65, 2.8, 3, 3.15, 3.35,
        3.55, 3.75, 4, 4.25, 4.5, 4.75, 5, 5.3, 5.6, 6, 6.3, 6.7, 7.1, 7.5, 8, 8.5, 9, 9.5)  # fmt: skip
# values of the standard for grade 6 as the public charts print them, in um, by pitch: (shift of g, outside d, bore D1)
_CHART = {
    0.35: (19, 85, 100), 0.4: (19, 95, 112), 0.45: (20, 100, 125),
    0.5: (20, 106, 140), 0.6: (21, 125, 160), 0.7: (22, 140, 180), 0.8: (24, 150, 200),
    1: (26, 180, 236), 1.25: (28, 212, 265), 1.5: (32, 236, 300),
    1.75: (34, 265, 335), 2: (38, 280, 375), 2.5: (42, 335, 450), 3: (48, 375, 500),
    3.5: (53, 425, 560), 4: (60, 475, 600), 4.5: (63, 500, 670), 5: (71, 530, 710), 5.5: (75, 560, 750),
}  # fmt: skip
# pitch diameter: two values that the standard does not round to the nearest, by pitch and step of diameter
_ODD = {(0.5, 3): 75.0, (5, 7): 250.0}
_STEPS = (0.99, 1.4, 2.8, 5.6, 11.2, 22.4, 45, 90, 180, 355)


def _round40(v: Any, steps: int = 0) -> float:
    """Nearest number of the R40 series, moved by some steps: 4 steps are one grade of tolerance (1.25 times)."""
    place = min(range(200), key=lambda i: abs(_R40[i % 40] * 10 ** (i // 40) - v)) + steps
    return _R40[place % 40] * 10.0 ** (place // 40)


def thread_limits(
    d: float, pitch: float, grade_mid: int, grade_edge: int, letter: str
) -> dict[str, float]:
    """Limits in mm of a metric thread, ISO 965: capital letter for the nut. Zones from the formulas, rounded to R40."""
    step = next(i for i in range(1, len(_STEPS)) if d <= _STEPS[i])
    mean = math.sqrt(_STEPS[step - 1] * _STEPS[step])
    mid = _ODD.get((pitch, step), 90 * pitch**0.4 * mean**0.1)
    chart = _CHART.get(pitch)
    h = math.sqrt(3) / 2 * pitch
    d2, d1 = d - 0.75 * h, d - 1.25 * h
    small = letter.lower()
    shift = {"h": 0.0, "g": 15 + 11 * pitch, "f": 30 + 11 * pitch, "e": 50 + 11 * pitch}[
        small
    ] / 1e3
    shift = chart[0] / 1e3 if small == "g" and chart else round(shift, 3)
    if letter.isupper():
        t2 = _round40(mid, 5 + 4 * (grade_mid - 6)) / 1e3  # the nut has 1.32 times the screw
        plain = 433 * pitch - 190 * pitch**1.22 if pitch <= 0.8 else 230 * pitch**0.7
        one = float(chart[2] if chart else plain)
        t1 = _round40(one, 4 * (grade_edge - 6)) / 1e3
        return {
            "outside_min": d + shift, "mid_min": d2 + shift, "mid_max": d2 + shift + t2,
            "inside_min": d1 + shift, "inside_max": d1 + shift + t1,
        }  # fmt: skip
    t2 = _round40(mid, 4 * (grade_mid - 6)) / 1e3
    plain = 180 * pitch ** (2 / 3) - 3.15 / math.sqrt(pitch)
    td = _round40(float(chart[1] if chart else plain), 4 * (grade_edge - 6)) / 1e3
    return {
        "outside_max": d - shift, "outside_min": d - shift - td, "mid_max": d2 - shift, "mid_min": d2 - shift - t2,
        "root_max": d1 - shift, "root_min": d2 - shift - t2 - h / 2,
    }  # fmt: skip


@op("thread_limits", ("size", "pitch", "class", "measured_mid"))
def _threads(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    from .eng_fasteners import _pitches  # pyright: ignore[reportPrivateUsage]

    raw = str(p.get("size", ""))
    m = re.fullmatch(r"[Mm] ?(\d+(?:\.\d+)?)(?: ?[xX] ?(\d+(?:\.\d+)?))?", raw.strip())
    if not m:
        raise _bad(
            "params.size is a metric thread, M10 or M10x1.", '{"size": "M10", "class": "6g"}'
        )
    d = float(m[1])
    if not 1 <= d <= 300:
        raise _bad("params.size: threads from M1 to M300.")
    if p.get("pitch") is not None:
        pitch = need(p, "pitch", "length") * 1e3
    elif m[2]:
        pitch = float(m[2])
    elif d in _pitches():
        pitch = _pitches()[d][0]
    else:
        raise _bad(f"M{d:g} has no coarse pitch in the table: write M{d:g}x with its pitch.")
    if pitch > d / 3.2 or pitch < 0.2:
        raise _bad(f"A pitch of {pitch:g} mm does not go with M{d:g}.")
    name = str(p.get("class", "6g")).strip()
    g = re.fullmatch(r"([3-9])(?:([4-9]))?([efghGH])", name)
    if (
        not g
        or (g[3].isupper() and not all(4 <= int(x) <= 8 for x in (g[1], g[2] or g[1])))
        or (g[3].islower() and int(g[2] or g[1]) not in (4, 6, 8))
    ):
        raise _bad(
            "params.class: for a screw 6g, 6h, 6e, 4h, 5g6g as 56g, 8g; for a nut 6H, 5H, 6G, 7H.",
            '{"class": "6H"}',
        )
    one, two = int(g[1]), int(g[2] or g[1])
    v = thread_limits(d, pitch, one, two, g[3])
    out: dict[str, Any] = {"pitch": pitch / 1e3, "class": name} | {k: x / 1e3 for k, x in v.items()}
    f = lambda a: f"{a:.3f}"  # noqa: E731
    if g[3].isupper():
        said = [
            f"nut M{d:g}x{pitch:g} {name}: pitch diameter {f(v['mid_min'])} to {f(v['mid_max'])} mm",
            f"bore {f(v['inside_min'])} to {f(v['inside_max'])} mm",
        ]
        said.append(f"GO plug on {f(v['mid_min'])}, NO GO plug on {f(v['mid_max'])} mm")
    else:
        said = [
            f"screw M{d:g}x{pitch:g} {name}: outside {f(v['outside_min'])} to {f(v['outside_max'])} mm",
            f"pitch diameter {f(v['mid_min'])} to {f(v['mid_max'])} mm",
        ]
        said.append(f"GO ring on {f(v['mid_max'])}, NO GO ring on {f(v['mid_min'])} mm")
    if p.get("measured_mid") is not None:
        seen = need(p, "measured_mid", "length") * 1e3
        out["ok"] = v["mid_min"] - 1e-9 <= seen <= v["mid_max"] + 1e-9
        said.append(f"measured {f(seen)} mm is {'inside' if out['ok'] else 'OUTSIDE'}")
    ctx.warn("Before plating or paint. The gauges have tolerances of their own.")
    ctx.formula = (
        "ISO 965: Td2 = 90 P^0.4 d^0.1, TD2 = 1.32 Td2, Td = 180 P^(2/3) - 3.15/P^0.5 in um for grade 6, rounded to "
        "R40"
    )
    _set(
        ctx,
        out,
        {
            "pitch outside_max outside_min mid_max mid_min root_max root_min inside_min inside_max": "m"
        },
    )
    ctx.formatted = sentence(said)
    return out


# ------------------------------------------------------------------ form from measured points

_KINDS = (
    "straightness",
    "flatness",
    "roundness",
    "cylindricity",
    "parallelism",
    "perpendicularity",
    "runout",
    "total_runout",
)


def minimum_zone(
    dist: Callable[[np.ndarray], np.ndarray], start: np.ndarray, size: float
) -> tuple[float, np.ndarray]:
    """Smallest max - min of the distances over the parameters: a linear program round the last point, step after step."""
    q = start.astype(float)
    best = float(np.ptp(dist(q)))
    reach = size
    for _ in range(200):
        now = dist(q)
        jac = np.column_stack(
            [(dist(q + e) - dist(q - e)) / (2 * 1e-6 * size) for e in np.eye(len(q)) * 1e-6 * size]
        )
        n, k = jac.shape
        # unknown: steps, low, high; low <= now + jac step <= high
        upper = np.hstack([jac, np.zeros((n, 1)), -np.ones((n, 1))])
        lower = np.hstack([-jac, np.ones((n, 1)), np.zeros((n, 1))])
        scale = max(float(np.ptp(now)), 1e-12 * size)
        r = linprog(
            np.r_[np.zeros(k), -1, 1],
            A_ub=np.vstack([upper, lower]) / 1.0,
            b_ub=np.r_[-now, now] / scale,
            bounds=[(-reach / scale, reach / scale)] * k + [(None, None)] * 2,
            method="highs",
        )
        if r.status != 0:
            break
        step = r.x[:k] * scale
        tried = float(np.ptp(dist(q + step)))
        if tried < best - 1e-13 * size:
            gain, best, q = best - tried, tried, q + step
            if gain < 1e-10 * size:
                break
        else:
            reach /= 4
            if reach < 1e-12 * size:
                break
    return best, q


def _axis_distance(pts: np.ndarray, q: np.ndarray) -> np.ndarray:
    """Distance from the line through (q0, q1, 0) with direction (q2, q3, 1)."""
    u = np.array([q[2], q[3], 1.0])
    u /= np.linalg.norm(u)
    rel = pts - np.array([q[0], q[1], 0.0])
    return np.linalg.norm(rel - np.outer(rel @ u, u), axis=1)


def _narrowest(flat: np.ndarray) -> float:
    """Least width of points in a plane: one side of the strip lies on an edge of their hull."""
    try:
        hull = flat[ConvexHull(flat).vertices]
    except QhullError:
        return 0.0
    edge = np.roll(hull, -1, axis=0) - hull
    normal = np.column_stack([-edge[:, 1], edge[:, 0]]) / np.linalg.norm(edge, axis=1)[:, None]
    return float(min(np.ptp(hull @ n) for n in normal))


def _points(p: dict[str, Any], key: str, width: int, least: int) -> np.ndarray:
    rows = p.get(key)
    if (
        not isinstance(rows, list)
        or len(rows) < least
        or not all(isinstance(r, list) and len(r) == width for r in rows)
    ):
        raise _bad(
            f"params.{key}: at least {least} points of {width} coordinates.",
            '{"points": [[0, 0], [10, 0.01], [20, 0.0]], "unit": "mm"}',
        )
    unit = choice(p, "unit", ("mm", "um", "m", "in"), "mm")
    f = {"mm": 1e-3, "um": 1e-6, "m": 1.0, "in": 0.0254}[unit]
    return np.array([[need({key: v}, key, None, positive=False) * f for v in r] for r in rows])


def _turned(normal: np.ndarray) -> np.ndarray:
    """A turn that brings a direction on z."""
    z = normal / np.linalg.norm(normal)
    x = np.cross([0, 1, 0] if abs(z[1]) < 0.9 else [1, 0, 0], z)
    x /= np.linalg.norm(x)
    return np.array([x, np.cross(z, x), z])


@op("form_error", ("kind", "points", "unit", "datum_points", "datum_axis", "tolerance"))
def _form(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", _KINDS)
    flat = kind in ("straightness", "roundness")
    pts = _points(
        p,
        "points",
        2 if flat else 3,
        {"straightness": 3, "roundness": 4, "flatness": 4, "cylindricity": 6}.get(kind, 3),
    )
    size = float(np.ptp(pts, axis=0).max())
    if size == 0:
        raise _bad("params.points are all the same point.")
    fitted = kind in ("straightness", "flatness", "roundness", "cylindricity")
    if fitted and (p.get("datum_points") is not None or p.get("datum_axis") is not None):
        raise _bad(f"{kind} has no datum: leave out datum_points and datum_axis.")
    if p.get("datum_points") is not None and p.get("datum_axis") is not None:
        raise _bad("Give datum_points, a plane, or datum_axis, a line.")
    out: dict[str, Any] = {}
    mid = pts.mean(axis=0)
    if not fitted:
        if p.get("datum_axis") is not None:
            raw = p["datum_axis"]
            if not isinstance(raw, list) or len(raw) != 2:
                raise _bad(
                    "params.datum_axis: two points of the axis.",
                    '{"datum_axis": [[0, 0, 0], [0, 0, 1]]}',
                )
            a, b = _points({**p, "datum_axis": raw}, "datum_axis", 3, 2)
            if np.linalg.norm(b - a) == 0:
                raise _bad("params.datum_axis: two different points.")
            turn, origin = _turned(b - a), a
        elif p.get("datum_points") is not None:
            base = _points(p, "datum_points", 3, 3)
            origin = base.mean(axis=0)
            turn = _turned(np.linalg.svd(base - origin)[2][-1])
        else:
            turn, origin = np.eye(3), np.zeros(3)
            ctx.warn("No datum given: the datum is the plane z = 0, or the axis z.")
        pts = (pts - origin) @ turn.T
    if kind == "straightness":
        zone = _narrowest(pts)
        line = np.linalg.svd(pts - mid)[2][-1]
        mean = float(np.ptp((pts - mid) @ line))
    elif kind == "flatness":
        turn = _turned(np.linalg.svd(pts - mid)[2][-1])
        loc = (pts - mid) @ turn.T
        mean = float(np.ptp(loc[:, 2]))

        def height(q: np.ndarray) -> np.ndarray:
            return (loc[:, 2] - q[0] * loc[:, 0] / size - q[1] * loc[:, 1] / size) / math.sqrt(
                1 + (q[0] ** 2 + q[1] ** 2) / size**2
            )

        zone, _ = minimum_zone(height, np.zeros(2), size)
    elif kind == "roundness":
        a = np.column_stack([2 * (pts - mid), np.ones(len(pts))])
        sol = np.linalg.lstsq(a, ((pts - mid) ** 2).sum(axis=1), rcond=None)[0]
        centre = sol[:2]

        def ring(q: np.ndarray) -> np.ndarray:
            return np.linalg.norm(pts - mid - q, axis=1)

        mean = float(np.ptp(ring(centre)))
        zone, best = minimum_zone(ring, centre, size)
        out["centre"] = (best + mid).tolist()
        out["diameter"] = float(2 * ring(best).mean())
    elif kind == "cylindricity":
        guess = [np.linalg.svd(pts - mid)[2][i] for i in range(3)]

        def tube_for(turn: np.ndarray) -> tuple[float, float, np.ndarray, np.ndarray]:
            loc = (pts - mid) @ turn.T
            a = np.column_stack([2 * loc[:, :2], np.ones(len(loc))])
            c = np.linalg.lstsq(a, (loc[:, :2] ** 2).sum(axis=1), rcond=None)[0][:2]

            def far(q: np.ndarray) -> np.ndarray:
                return _axis_distance(loc, np.array([q[0], q[1], q[2] / size, q[3] / size]))

            q0 = np.array([c[0], c[1], 0.0, 0.0])
            z, q = minimum_zone(far, q0, size)
            return z, float(np.ptp(far(q0))), far(q), q

        zone, mean, radii, _ = min((tube_for(_turned(g)) for g in guess), key=lambda r: r[0])
        out["diameter"] = float(2 * radii.mean())
    elif kind == "parallelism":
        if p.get("datum_axis") is not None:
            raise _bad("parallelism is of a surface to a datum plane here: give datum_points.")
        zone = mean = float(np.ptp(pts[:, 2]))
    elif kind == "perpendicularity":
        if p.get("datum_axis") is not None:
            zone = mean = float(np.ptp(pts[:, 2]))
        else:
            zone = _narrowest(pts[:, :2])
            mean = zone
    else:
        r = np.linalg.norm(pts[:, :2], axis=1)
        if kind == "total_runout":
            zone = mean = float(np.ptp(r))
        else:
            place = np.round(pts[:, 2] / (1e-3 * size)).astype(int)
            zone = mean = max(float(np.ptp(r[place == k])) for k in np.unique(place))
            out["sections"] = len(np.unique(place))
    out["zone"] = zone
    said = [f"{kind.replace('_', ' ')} {fmt_sig(zone * 1e3, 4)} mm"]
    if fitted:
        out["least_squares"] = mean
        said.append(f"with the mean line of least squares {fmt_sig(mean * 1e3, 4)} mm")
    if "diameter" in out:
        said.append(f"mean diameter {fmt_sig(out['diameter'] * 1e3, 6)} mm")
    if p.get("tolerance") is not None:
        most = need(p, "tolerance", "length")
        out["ok"] = zone <= most * (1 + 1e-9)
        said.append(
            f"{'inside' if out['ok'] else 'OUTSIDE'} the {fmt_sig(most * 1e3, 4)} mm allowed"
        )
    ctx.warn(
        "Only the points measured are judged: a peak between two of them is not seen. Few points give a value too good."
    )
    ctx.formula = (
        "smallest distance between two parallel lines, planes, circles or cylinders that hold all the points (ISO "
        "1101)"
    )
    _set(ctx, out, {"zone least_squares centre diameter": "m"})
    ctx.formatted = sentence(said)
    return out


# ------------------------------------------------------------------ material condition, fits


@op(
    "virtual_condition",
    (
        "hole_min",
        "hole_max",
        "hole_tolerance",
        "pin_min",
        "pin_max",
        "pin_tolerance",
        "hole_actual",
        "pin_actual",
        "modifier",
    ),
)
def _virtual(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    free = choice(p, "modifier", ("maximum_material", "none"), "maximum_material")
    out: dict[str, Any] = {}
    said: list[str] = []
    for who, sign in (("hole", -1), ("pin", 1)):
        if p.get(f"{who}_min") is None and p.get(f"{who}_max") is None:
            continue
        low, high = need(p, f"{who}_min", "length"), need(p, f"{who}_max", "length")
        if low > high:
            raise _bad(f"params.{who}_min is above {who}_max.")
        t = 0.0 if p.get(f"{who}_tolerance") in (None, 0) else need(p, f"{who}_tolerance", "length")
        full = low if who == "hole" else high
        out[f"{who}_virtual"] = full + sign * t
        said.append(f"{who}: gauge of {fmt_sig(out[f'{who}_virtual'] * 1e3, 6)} mm")
        if p.get(f"{who}_actual") is not None:
            real = need(p, f"{who}_actual", "length")
            if not low - 1e-12 <= real <= high + 1e-12:
                raise _bad(
                    f"params.{who}_actual is outside its limits: the piece is to be refused for its size."
                )
            bonus = abs(real - full) if free == "maximum_material" else 0.0
            out[f"{who}_allowed"] = t + bonus
            said.append(f"{who} as made may be out by {fmt_sig((t + bonus) * 1e3, 4)} mm")
    if not out:
        raise _bad(
            "Give hole_min and hole_max, pin_min and pin_max, or both.",
            '{"hole_min": [10.2, "mm"], "hole_max": [10.4, "mm"], "hole_tolerance": [0.1, "mm"]}',
        )
    if "hole_virtual" in out and "pin_virtual" in out:
        gap = out["hole_virtual"] - out["pin_virtual"]
        out |= {"worst_clearance": gap, "ok": gap >= -1e-12}
        said.append(
            f"worst clearance {fmt_sig(gap * 1e3, 4)} mm, {'they always go together' if out['ok'] else 'some pairs do NOT'}"
        )
    if free == "none":
        ctx.warn(
            "Without the letter M the worst case stays the same, and the size left over gives nothing to the position."
        )
    ctx.warn(
        "With tolerance 0 it is the envelope rule: a piece at its maximum material must have a perfect form."
    )
    ctx.formula = "hole: min - t; pin: max + t; allowed = t + |actual - maximum material size|"
    _set(ctx, out, {"hole_virtual pin_virtual hole_allowed pin_allowed worst_clearance": "m"})
    ctx.formatted = sentence(said)
    return out


@op("fit_choice", ("use", "search", "clearance_min", "clearance_max", "size", "count"))
def _fit(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    from .eng_hydraulic_parts import _limits  # pyright: ignore[reportPrivateUsage]

    rows = _data()["fits"]
    size = need(p, "size", "length") * 1e3 if p.get("size") is not None else None
    uses = (
        "running",
        "sliding",
        "location",
        "transition",
        "press",
        "bearing_inner",
        "bearing_outer",
    )
    if size is not None and not 1 <= size <= 500:
        raise _bad("params.size: from 1 to 500 mm.")
    use = choice(p, "use", uses) if p.get("use") is not None else None
    words = [w for w in re.findall(r"[a-z]+", str(p.get("search", "")).lower()) if len(w) > 2]
    limits = p.get("clearance_min") is not None or p.get("clearance_max") is not None
    if use is None and not words and not limits:
        raise _bad(
            f"Give use ({', '.join(uses)}), search, or clearance_min and clearance_max with size.",
            '{"use": "sliding", "size": [30, "mm"]}',
        )
    if limits and size is None:
        raise _bad("params.size is needed to know the clearance of a fit.")
    low = (
        need(p, "clearance_min", "length", positive=False)
        if p.get("clearance_min") is not None
        else -math.inf
    )
    high = (
        need(p, "clearance_max", "length", positive=False)
        if p.get("clearance_max") is not None
        else math.inf
    )
    found = []
    for hole, shaft, group, text in rows:
        if use is not None and group != use:
            continue
        if words and not all(w in (text + " " + group).lower() for w in words):
            continue
        row: dict[str, Any] = {
            "fit": f"{hole}/{shaft}" if hole else shaft,
            "use": group,
            "for": text,
        }
        if hole is None and limits:
            continue
        if hole is not None and size is not None:
            # the table keeps only zones that exist up to 500 mm
            top, bottom = _limits(size, hole[0].lower(), int(hole[1:]), True)
            m = re.fullmatch(r"([a-z]+)(\d+)", shaft)
            assert m is not None
            up, down = _limits(size, m[1], int(m[2]), False)
            row["clearance_min"], row["clearance_max"] = (bottom - up) * 1e-6, (top - down) * 1e-6
            if row["clearance_min"] < low - 1e-12 or row["clearance_max"] > high + 1e-12:
                continue
        found.append(row)
    if not found:
        raise _bad(
            "No usual fit answers: widen the limits, or take the limits of a pair from iso_fit."
        )
    if limits:
        found.sort(key=lambda r: r["clearance_min"] - r["clearance_max"])
    found = found[: _count(p, "count", 6)]
    said = [
        f"{r['fit']}: {r['for']}"
        + (
            f", clearance {r['clearance_min'] * 1e6:.0f} to {r['clearance_max'] * 1e6:.0f} um"
            if "clearance_min" in r
            else ""
        )
        for r in found
    ]
    ctx.warn(
        "Usual pairs of the workshop: heat, load and length change the choice. A negative clearance is an interference."
    )
    ctx.formula = "clearance = hole limits - shaft limits, ISO 286"
    if size is not None:
        ctx.units = {"fits.clearance_min": "m", "fits.clearance_max": "m"}
    ctx.formatted = sentence(said)
    return {"fits": found}


# ------------------------------------------------------------------ the sheet

_SHEETS = (
    ("A4", 297, 210),
    ("A3", 420, 297),
    ("A2", 594, 420),
    ("A1", 841, 594),
    ("A0", 1189, 841),
)
_SCALES = (
    50,
    20,
    10,
    5,
    2,
    1,
    1 / 2,
    1 / 5,
    1 / 10,
    1 / 20,
    1 / 50,
    1 / 100,
    1 / 200,
    1 / 500,
    1 / 1000,
)


@op("drawing_sheet", ("length", "width", "height", "views", "scale", "sheet", "gap", "smallest"))
def _sheet(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    size = [need(p, k, "length") * 1e3 for k in ("length", "width", "height")]
    views = (
        choice(p, "views", ("3", "2", "1"), "3")
        if not isinstance(p.get("views"), int)
        else str(p["views"])
    )
    if views not in ("1", "2", "3"):
        raise _bad("params.views: 1, 2 or 3.")
    gap = _opt(p, "gap", "length", 0.03) * 1e3
    wide = size[0] + (size[1] if views == "3" else 0)
    tall = size[2] + (size[1] if views != "1" else 0)
    across, down = (3 if views == "3" else 2), (2 if views == "1" else 3)
    sheets = [s for s in _SHEETS if p.get("sheet") in (None, s[0])]
    if not sheets:
        raise _bad(f"params.sheet: one of {', '.join(s[0] for s in _SHEETS)}.")
    scales = list(_SCALES)
    if p.get("scale") is not None:
        raw = str(p["scale"])
        m = re.fullmatch(r"(\d+(?:\.\d+)?):(\d+(?:\.\d+)?)", raw.replace(" ", ""))
        if not m or float(m[2]) == 0 or float(m[1]) == 0:
            raise _bad('params.scale is written "1:2" or "5:1".')
        scales = [float(m[1]) / float(m[2])]
        if min(abs(s / scales[0] - 1) for s in _SCALES) > 1e-9:
            ctx.warn(
                "That is not a scale of the series 1, 2, 5, 10: a rule cannot be laid on the drawing."
            )

    def best(s: tuple[str, int, int]) -> float | None:
        # margins of 20 mm at the left and 10 elsewhere, 55 mm kept for the title block
        room, high = s[1] - 30 - across * gap, s[2] - 20 - 55 - down * gap
        return next((k for k in scales if wide * k <= room and tall * k <= high), None)

    fits = [(s, k) for s in sheets if (k := best(s)) is not None]
    if not fits:
        raise _bad("It does not fit: take a smaller scale, fewer views or a larger sheet.")
    full = [(s, k) for s, k in fits if k >= 1]
    chosen, scale = (
        full[0]
        if full and p.get("sheet") is None
        else fits[-1]
        if p.get("sheet") is None
        else fits[0]
    )
    text = f"{scale:g}:1" if scale >= 1 else f"1:{1 / scale:g}"
    big = chosen[0] in ("A0", "A1")
    out: dict[str, Any] = {
        "sheet": chosen[0], "sheet_size": [chosen[1] / 1e3, chosen[2] / 1e3], "scale": text,
        "others": {s[0]: (f"{k:g}:1" if k >= 1 else f"1:{1 / k:g}") for s, k in fits if s is not chosen},
        "line_wide": (0.7 if big else 0.5) / 1e3, "line_narrow": (0.35 if big else 0.25) / 1e3,
        "text_height": (5 if big else 3.5) / 1e3,
    }  # fmt: skip
    said = [
        f"{chosen[0]}, scale {text}",
        f"lines of {out['line_wide'] * 1e3:g} and {out['line_narrow'] * 1e3:g} mm, text {out['text_height'] * 1e3:g} mm high",
    ]
    if out["others"]:
        said.append("also " + ", ".join(f"{k} at {v}" for k, v in out["others"].items()))
    if p.get("smallest") is not None:
        least = need(p, "smallest", "length") * 1e3 * scale
        out["smallest_drawn"] = least / 1e3
        if least < 3:
            zoom = next((k for k in reversed(_SCALES) if k * least / scale >= 5), 50)
            said.append(
                f"the smallest detail is {fmt_sig(least, 3)} mm on paper: add a detail view at {zoom:g}:1"
            )
    ctx.warn(
        "The margins and 55 mm for the title block are usual ones: a template of the firm comes first."
    )
    ctx.formula = "views side by side: length + width, height + width, with the gaps, in the frame of the sheet"
    _set(ctx, out, {"sheet_size line_wide line_narrow text_height smallest_drawn": "m"})
    ctx.formatted = sentence(said)
    return out


@op("drawing_symbols", ("group", "search"))
def _symbols(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    data = _data()["symbols"]
    group = choice(p, "group", tuple(data)) if p.get("group") is not None else None
    words = re.findall(r"[a-z0-9]+", str(p.get("search", "")).lower())
    if group is None and not words:
        raise _bad(f"Give group ({', '.join(data)}) or search.", '{"group": "welds"}')
    rows = [
        {"group": g, "symbol": s, "drawn": how, "means": means}
        for g, part in data.items()
        if group in (None, g)
        for s, how, means in part
        if all(w in f"{s} {how} {means}".lower() for w in words)
    ]
    if not rows:
        raise _bad(f"No symbol has these words. Groups: {', '.join(data)}.")
    if len(rows) > 30:
        ctx.warn(f"{len(rows)} symbols: give search or group to have fewer.")
    ctx.formula = "table of symbols in common use (no computation)"
    ctx.formatted = sentence([f"{r['symbol']}: {r['drawn']}, {r['means']}" for r in rows[:12]])
    return {"symbols": rows, "found": len(rows)}


@op("safety_sign", ("distance", "kind", "area", "factor"))
def _sign(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(
        p, "kind", ("prohibition", "warning", "mandatory", "safe_condition", "fire"), "warning"
    )
    shape, colour, means = {
        "prohibition": (
            "circle with a bar from upper left to lower right",
            "red ring and bar, black picture on white",
            "do not do it",
        ),
        "warning": ("triangle, point up", "black edge and picture on yellow", "danger"),
        "mandatory": ("circle", "white picture on blue", "do it"),
        "safe_condition": ("square or rectangle", "white picture on green", "escape, first aid"),
        "fire": ("square or rectangle", "white picture on red", "fire equipment"),
    }[kind]
    far = need(p, "distance", "length")
    area = far * far / 2000
    factor = number(p, "factor", None, 100.0)
    # area of the shape by the square of its side or diameter
    part = {"warning": math.sqrt(3) / 4, "prohibition": math.pi / 4, "mandatory": math.pi / 4}.get(
        kind, 1.0
    )
    out: dict[str, Any] = {
        "area_least": area, "height_by_factor": far / factor, "shape": shape, "colours": colour,
        "side": math.sqrt(area / part),
    }  # fmt: skip
    what = "side" if shape.startswith(("tri", "sq")) else "diameter"
    said = [
        f"{kind.replace('_', ' ')}, {means}: {shape}, {colour}",
        f"seen from {far:g} m: {what} at least {fmt_sig(out['side'] * 1e3, 3)} mm",
    ]
    if p.get("area") is not None:
        have = need(p, "area", "area")
        out["distance_seen"] = math.sqrt(2000 * have)
        out["ok"] = have >= area * (1 - 1e-9)
        said.append(f"the sign you have is seen from {fmt_sig(out['distance_seen'], 3)} m")
    if far > 50:
        ctx.warn("The rule of the area holds up to about 50 m.")
    ctx.warn("The law of the place says which signs are needed and where.")
    ctx.formula = "A >= distance^2 / 2000; height = distance / factor"
    _set(ctx, out, {"area_least": "m2", "height_by_factor side distance_seen": "m"})
    ctx.formatted = sentence(said)
    return out


# ------------------------------------------------------------------ developments

_SHAPES = ("cut_cylinder", "cone", "elbow", "square_to_round", "tee")


def transition(a: float, b: float, d: float, h: float, n: int) -> tuple[np.ndarray, np.ndarray]:
    """Triangles in space and laid flat, one after the other, from a rectangle a x b below to a circle d above."""
    corner = np.array(
        [[a / 2, -b / 2, 0], [a / 2, b / 2, 0], [-a / 2, b / 2, 0], [-a / 2, -b / 2, 0]]
    )
    t = np.linspace(-math.pi / 2, 3 * math.pi / 2, 4 * n + 1)
    ring = np.column_stack([d / 2 * np.cos(t), d / 2 * np.sin(t), np.full(len(t), h)])
    # seam in the middle of the side y = -b/2
    seam = np.array([0.0, -b / 2, 0.0])
    tri: list[list[np.ndarray]] = [[seam, corner[0], ring[0]]]
    for q in range(4):
        tri += [[corner[q], ring[q * n + i], ring[q * n + i + 1]] for i in range(n)]
        end = corner[q + 1] if q < 3 else seam
        tri.append([corner[q], end, ring[(q + 1) * n]])
    space = np.array(tri)
    flat = np.zeros((len(tri), 3, 2))
    where: dict[tuple[float, ...], np.ndarray] = {}
    key = lambda v: tuple(np.round(v, 9))  # noqa: E731
    for i, (x, y, z) in enumerate(tri):
        if i == 0:
            spots = [np.zeros(2), np.array([np.linalg.norm(y - x), 0.0]), np.zeros(2)]
            spots[2] = _third(spots[0], spots[1], x, y, z, 1.0)
        else:
            old = flat[i - 1]
            known = [
                j for j, v in enumerate((x, y, z)) if any(np.allclose(v, u) for u in tri[i - 1])
            ]
            new = ({0, 1, 2} - set(known)).pop()
            pts = (x, y, z)
            spots = [np.zeros(2)] * 3
            for j in known:
                spots[j] = old[next(k for k, u in enumerate(tri[i - 1]) if np.allclose(pts[j], u))]
            j, k = known
            spare = next(
                m
                for m, u in enumerate(tri[i - 1])
                if not any(np.allclose(u, pts[s]) for s in known)
            )
            e, f = spots[k] - spots[j], old[spare] - spots[j]
            side = -math.copysign(1.0, e[0] * f[1] - e[1] * f[0])
            spots[new] = _third(spots[j], spots[k], pts[j], pts[k], pts[new], side)
        flat[i] = spots
        where[key(z)] = flat[i][2]
    return space, flat


def _third(
    p: np.ndarray, q: np.ndarray, x: np.ndarray, y: np.ndarray, z: np.ndarray, side: float
) -> np.ndarray:
    """Third corner of a triangle on the flat, with the lengths that it has in space."""
    base = float(np.linalg.norm(y - x))
    along = float((z - x) @ (y - x)) / base
    up = math.sqrt(max(float((z - x) @ (z - x)) - along**2, 0.0))
    e = (q - p) / base
    return p + along * e + side * up * np.array([-e[1], e[0]])


@op(
    "sheet_development",
    ("shape", "D", "d", "t", "h", "angle_deg", "R", "pieces", "a", "b", "offset", "count"),
)
def _develop(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    shape = choice(p, "shape", _SHAPES)
    used = {
        "cut_cylinder": "D t h angle_deg",
        "cone": "D d t h",
        "elbow": "D t angle_deg R pieces",
        "square_to_round": "a b d t h",
        "tee": "D d t angle_deg offset h",
    }[shape].split()
    if odd := [
        k
        for k in ("D", "d", "h", "angle_deg", "R", "pieces", "a", "b", "offset")
        if p.get(k) is not None and k not in used
    ]:
        raise _bad(f"params.{odd[0]} does not count for {shape}: it uses {', '.join(used)}.")
    t = need(p, "t", "length") if p.get("t") is not None else 0.0
    n = _count(p, "count", 12, lo=4)
    out: dict[str, Any] = {}
    said: list[str] = []

    def mean(key: str) -> float:
        v = need(p, key, "length") - t
        if v <= 0:
            raise _bad(f"params.{key} is the outside diameter: larger than the thickness.")
        return v

    turn = np.linspace(0, 2 * math.pi, n + 1)
    if shape in ("cut_cylinder", "elbow"):
        dm = mean("D")
        angle = need(p, "angle_deg", None)
        if shape == "cut_cylinder":
            if angle >= 85:
                raise _bad("params.angle_deg is the slope of the cut from square: below 85.")
            short = need(p, "h", "length")
            high = short + dm / 2 * (1 - np.cos(turn)) * math.tan(math.radians(angle))
            said.append(
                f"flat {_mm(math.pi * dm, 6)} mm long, from {_mm(short)} to {_mm(float(high.max()))} mm high"
            )
        else:
            r, k = need(p, "R", "length"), _count(p, "pieces", 4, lo=2)
            if angle > 180 or r <= dm / 2:
                raise _bad(
                    "The elbow turns up to 180 degrees with R, at the axis, above half of D."
                )
            mitre = math.radians(angle) / (2 * (k - 1))
            high = (r - dm / 2 * np.cos(turn)) * math.tan(mitre)
            out |= {
                "mitre_deg": math.degrees(mitre),
                "axis_of_an_end": r * math.tan(mitre),
                "pieces": k,
            }
            said += [
                f"{k} pieces, the 2 ends are half of the {k - 2} in the middle",
                f"cut at {fmt_sig(math.degrees(mitre), 4)} degrees",
                f"end piece from {_mm(float(high.min()))} to {_mm(float(high.max()))} mm, double in the middle",
            ]
        out |= {
            "length": math.pi * dm,
            "profile": [[float(s * dm / 2), float(v)] for s, v in zip(turn, high, strict=True)],
        }
        pieces = 2 * (out.get("pieces", 1.5) - 1)
        out["area"] = float(math.pi * dm * np.mean(high[:-1]) * pieces)
    elif shape == "cone":
        big, small, h = (
            mean("D"),
            (mean("d") if p.get("d") is not None else 0.0),
            need(p, "h", "length"),
        )
        if big <= small:
            raise _bad(
                "params.D is the large end and d the small one: for equal ends it is a cylinder."
            )
        side = math.hypot(h, (big - small) / 2)
        outer = side * big / (big - small)
        sector = math.pi * big / outer
        out |= {
            "radius_outer": outer,
            "radius_inner": outer - side,
            "sector_deg": math.degrees(sector),
            "slant": side,
        }
        out["chord"] = 2 * outer * math.sin(sector / 2)
        out["area"] = math.pi * (big + small) / 2 * side
        said += [
            f"sector of {fmt_sig(math.degrees(sector), 5)} degrees, radii {_mm(outer, 6)} and {_mm(outer - side, 6)} mm",
            f"chord {_mm(out['chord'], 6)} mm",
        ]
    elif shape == "square_to_round":
        a, b = need(p, "a", "length"), number(p, "b", "length", need(p, "a", "length"))
        space, flat = transition(a, b, mean("d"), need(p, "h", "length"), max(2, n // 4))
        e1, e2 = space[:, 1] - space[:, 0], space[:, 2] - space[:, 0]
        out["area"] = float(np.linalg.norm(np.cross(e1, e2), axis=1).sum() / 2)
        out["triangles"] = flat.tolist()
        out["rays_from_corner"] = [
            float(np.linalg.norm(t3[1] - t3[0])) for t3 in space[1 : 2 + max(2, n // 4) - 1]
        ] + [float(np.linalg.norm(space[max(2, n // 4)][2] - space[max(2, n // 4)][0]))]
        out["box"] = [float(v) for v in np.ptp(flat.reshape(-1, 2), axis=0)]
        said += [
            f"{len(flat)} triangles in a sheet of {_mm(out['box'][0])} x {_mm(out['box'][1])} mm",
            "rays from a corner " + ", ".join(_mm(v) for v in out["rays_from_corner"]) + " mm",
        ]
        ctx.warn(
            "The seam is in the middle of a side. The round part is made of flat triangles: more count, smoother."
        )
    else:
        big, small = mean("D") / 2, mean("d") / 2
        angle = math.radians(_opt(p, "angle_deg", None, 90.0))
        off = need(p, "offset", "length", positive=False) if p.get("offset") is not None else 0.0
        reach = need(p, "h", "length")
        if small + abs(off) > big + 1e-12 or not math.radians(20) <= angle <= math.pi / 2 + 1e-9:
            raise _bad(
                "The branch d, with its offset, stays inside D, and its axis is at 20 to 90 degrees."
            )
        y = small * np.sin(turn) + off
        deep = np.sqrt(np.maximum(big**2 - y**2, 0))
        along = (deep - small * np.cos(turn) * math.cos(angle)) / math.sin(angle)
        x = along * math.cos(angle) - small * np.cos(turn) * math.sin(angle)
        high = reach - along
        if high.min() <= 0:
            raise _bad(
                "params.h is the length of the branch from the axis of the main tube: longer than the joint."
            )
        out |= {
            "length": 2 * math.pi * small,
            "profile": [[float(s * small), float(v)] for s, v in zip(turn, high, strict=True)],
        }
        out["hole"] = [
            [float(u), float(big * math.asin(max(-1.0, min(1.0, v / big))))]
            for u, v in zip(x, y, strict=True)
        ]
        out["hole_size"] = [float(np.ptp(x)), float(np.ptp([v for _, v in out["hole"]]))]
        out["area"] = float(2 * math.pi * small * np.mean(high[:-1]))
        said += [
            f"branch flat {_mm(2 * math.pi * small, 6)} mm long, {_mm(float(high.min()))} to {_mm(float(high.max()))} mm high",
            f"hole in the flat of the main tube {_mm(out['hole_size'][0])} x {_mm(out['hole_size'][1])} mm",
        ]
    if t:
        out["mass_steel"] = out["area"] * t * 7850
    ctx.warn("Drawn on the mean diameter, without the extra for the seam, the weld or the flange.")
    ctx.formula = (
        "points [length along the sheet, height]; cone: sector = 180 (D - d) / slant; "
        "every triangle keeps its true lengths"
    )
    _set(
        ctx,
        out,
        {
            "length profile axis_of_an_end radius_outer radius_inner slant chord triangles rays_from_corner box": "m",
            "hole hole_size": "m",
            "area": "m2",
            "mass_steel": "kg",
        },
    )
    ctx.formatted = sentence(said)
    return out


_VIEWS = {
    "isometric": (45.0, math.degrees(math.asin(1 / math.sqrt(3)))),
    "dimetric": (math.degrees(math.asin(1 / math.sqrt(8))), math.degrees(math.asin(1 / 3))),
}


def view_matrix(name: str) -> np.ndarray:
    """Two rows that bring x right, y back, z up on the paper."""
    if name in _VIEWS:
        a, b = (math.radians(v) for v in _VIEWS[name])
        return np.array(
            [
                [math.cos(a), math.sin(a), 0],
                [-math.sin(a) * math.sin(b), math.cos(a) * math.sin(b), math.cos(b)],
            ]
        )
    half = math.sqrt(0.5) / 2
    return {
        "front": np.array([[1.0, 0, 0], [0, 0, 1]]), "top": np.array([[1.0, 0, 0], [0, 1, 0]]),
        "left": np.array([[0, -1.0, 0], [0, 0, 1]]),
        "right": np.array([[0, 1.0, 0], [0, 0, 1]]), "back": np.array([[-1.0, 0, 0], [0, 0, 1]]),
        "bottom": np.array([[1.0, 0, 0], [0, -1, 0]]),
        "cavalier": np.array([[1.0, 2 * half, 0], [0, 2 * half, 1]]), "cabinet": np.array([[1.0, half, 0], [0, half, 1]]),
    }[name]  # fmt: skip


@op("projection_views", ("points", "view", "unit", "full_scale"))
def _views(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    names = (
        "isometric",
        "dimetric",
        "cavalier",
        "cabinet",
        "front",
        "top",
        "left",
        "right",
        "back",
        "bottom",
    )
    view = choice(p, "view", names, "isometric")
    pts = _points(p, "points", 3, 1)
    m = view_matrix(view)
    short = np.linalg.norm(m, axis=0)
    if choice(p, "full_scale", ("yes", "no"), "no") == "yes" and view in _VIEWS:
        m = m / short.max()
    flat = pts @ m.T
    out: dict[str, Any] = {
        "points": flat.tolist(),
        "axis_scale": np.linalg.norm(m, axis=0).tolist(),
    }
    out["axis_angle_deg"] = [
        None if np.linalg.norm(m[:, i]) < 1e-12 else math.degrees(math.atan2(m[1, i], m[0, i]))
        for i in range(3)
    ]
    said = [f"{view}: " + ", ".join(f"({_mm(a)}, {_mm(b)})" for a, b in flat[:8]) + " mm"]
    if len(pts) > 1:
        out["true_lengths"] = [float(v) for v in np.linalg.norm(np.diff(pts, axis=0), axis=1)]
        out["drawn_lengths"] = [float(v) for v in np.linalg.norm(np.diff(flat, axis=0), axis=1)]
        said.append(
            "true lengths from point to point "
            + ", ".join(_mm(v) for v in out["true_lengths"][:8])
            + " mm"
        )
    ctx.warn(
        "x goes right, y goes back, z goes up. First angle: the top view goes below the front one, the left view at its right."
    )
    ctx.formula = "drawn = M (x, y, z); isometric: the three axes at 120 degrees, each 0.816 of the true length"
    _set(ctx, out, {"points true_lengths drawn_lengths": "m"})
    ctx.formatted = sentence(said)
    return out


@op("plastic_cutting", ("material", "process", "d", "n_max", "length"))
def _plastic(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rows = _data()["plastics"]["rows"]
    name = choice(p, "material", tuple(rows))
    how = choice(p, "process", ("turning", "milling", "drilling"), "turning")
    short = {"turning": "turn", "milling": "mill", "drilling": "drill"}[how]
    row = rows[name]
    speed, feed = row[f"{short}_speed"], row[f"{short}_feed"]
    if speed is None or feed is None:
        raise _bad(f"The table has no {how} for {name}: ask the maker of the plastic.")
    out: dict[str, Any] = {
        "v_min": speed[0] / 60,
        "v_max": speed[1] / 60,
        "feed_min": feed[0] / 1e3,
        "feed_max": feed[1] / 1e3,
    }
    each = "tooth" if how == "milling" else "turn"
    said = [
        f"{name}, {how}: {speed[0]:g} to {speed[1]:g} m/min, {feed[0]:g} to {feed[1]:g} mm a {each}"
    ]
    if how == "turning":
        out |= {"rake_deg": row["turn_rake"], "clearance_deg": row["turn_clearance"]}
        said.append(
            "rake {:g} to {:g}, clearance {:g} to {:g} degrees".format(
                *row["turn_rake"], *row["turn_clearance"]
            )
        )
    if p.get("d") is not None:
        d = need(p, "d", "length")
        top = need(p, "n_max", "angular_velocity") if p.get("n_max") is not None else math.inf
        turn = [min(2 * v / 60 / d, top) for v in speed]
        out["n"] = turn
        rpm = [w * 30 / math.pi for w in turn]
        said.append(f"{rpm[0]:.0f} to {rpm[1]:.0f} rpm on {_mm(d)} mm")
        if p.get("length") is not None and how != "milling":
            out["time"] = need(p, "length", "length") / (
                sum(feed) / 2e3 * sum(turn) / 2 / (2 * math.pi)
            )
            said.append(f"about {fmt_sig(out['time'], 3)} s")
    elif p.get("n_max") is not None or p.get("length") is not None:
        raise _bad("params.n_max and length need d, the diameter of the piece or of the tool.")
    ctx.warn(
        "Sharp tools never used on metal. The heat stays in the piece: "
        "blow air, take the drill out often, measure when it is cold."
    )
    if name in ("PC", "ABS", "PSU", "PPSU", "PES", "PEI", "PPE"):
        ctx.warn(
            "An amorphous plastic cracks with oily coolants and with stress: cool with air or clean water, and anneal it."
        )
    ctx.formula = "table of a maker of plastic bars; n = v / (pi d)"
    _set(
        ctx,
        out,
        {
            "v_min v_max": "m/s",
            "feed_min feed_max": "m",
            "n": "rad/s",
            "time": "s",
            "rake_deg clearance_deg": "deg",
        },
    )
    ctx.formatted = sentence(said)
    return out


@op("roughness_process", ("Ra", "grade", "process"))
def _rough(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    data = _data()["roughness"]
    if p.get("process") is not None:
        if p.get("Ra") is not None or p.get("grade") is not None:
            raise _bad("Give process, or Ra, or grade.")
        words = re.findall(r"[a-z]+", str(p["process"]).lower())
        hit = [(n, a, b) for n, a, b in data if all(w in n for w in words)]
        if not words or not hit:
            raise _bad(f"params.process: one of {', '.join(n for n, _, _ in data)}.")
        # "grinding" is grinding, before "electrolytic grinding"
        n, a, b = next((r for r in hit if " ".join(words) in r[0].lower().split(", ")), hit[0])
        out: dict[str, Any] = {"process": n, "Ra_min": a * 1e-6, "Ra_max": b * 1e-6}
        said = [f"{n}: Ra {a:g} to {b:g} um"]
    else:
        if p.get("grade") is not None:
            if p.get("Ra") is not None:
                raise _bad("Give Ra or grade.")
            g = (
                _count({"grade": p["grade"]}, "grade")
                if isinstance(p["grade"], int)
                else int(re.sub(r"\D", "", str(p["grade"])) or 0)
            )
            if not 1 <= g <= 12:
                raise _bad("params.grade goes from N1 to N12.")
            ra = data_grade(g)
        else:
            ra = need(p, "Ra", "length") * 1e6
            if ra > 200 or ra < 0.005:
                raise _bad('params.Ra is a roughness: [1.6, "um"].', '{"Ra": [1.6, "um"]}')
        g = min(range(1, 13), key=lambda k: abs(math.log(data_grade(k) / ra)))
        can = [n for n, a, b in data if a <= ra * 1.001 and ra <= b * 1.001]
        finer = [n for n, a, _ in data if a > ra * 1.001]
        out = {
            "Ra": ra * 1e-6,
            "Ra_microinch": ra / 0.0254,
            "grade": f"N{g}",
            "processes": can,
            "too_rough": finer,
        }
        said = [
            f"Ra {fmt_sig(ra, 3)} um, N{g}, {fmt_sig(ra / 0.0254, 3)} microinch",
            "made by " + (", ".join(can) or "none of the table"),
            *([f"not by {', '.join(finer)}"] if finer else []),
        ]
    ctx.warn(
        "Usual ranges: the machine, the tool and the metal count. A finer surface costs more: only where parts slide or seal."
    )
    ctx.formula = "N grade: Ra doubles at every step from N1 = 0.025 um"
    _set(ctx, out, {"Ra Ra_min Ra_max": "m"})
    ctx.formatted = sentence(said)
    return out


def data_grade(k: int) -> float:
    """Ra in um of a grade N1 to N12."""
    return (0.025, 0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2, 6.3, 12.5, 25, 50)[k - 1]
