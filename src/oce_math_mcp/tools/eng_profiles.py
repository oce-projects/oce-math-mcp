"""eng_calc: rolled steel profiles by name (D183).

Dimensions of IPE, HEA, HEB, HEM, HEAA, UPN and UPE (EN 10365) are in `data/steel_profiles.json`, compared by a script between
two public lists. Everything else is computed from the dimensions: I sections with their root fillets (torsion constant with
the usual formula of the makers), hollow sections with the corner radii of EN 10210 (hot) or EN 10219 (cold), equal and unequal
angles with the radii of EN 10056-1, UPN with the sloping flanges as a polygon. T sections, bars and sheet bent to U, C, L or Z
are worked out from the sizes in their name (D198).
"""

from __future__ import annotations

import json
import math
import re
from functools import cache
from importlib import resources
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need, qty
from .eng_design import number, op
from .eng_llm import _bad, _opt

_EXAMPLE = '{"profile": "IPE 200"}'
_I_SERIES = ("IPE", "HEA", "HEB", "HEM", "HEAA")
# a fillet of radius 1 is a unit square less a quarter of circle: area, distance of its centroid from the corner that it
# fills, second moment about its own centroid
_FILLET_A = 1 - math.pi / 4
_FILLET_C = 1 - (1 / 6) / _FILLET_A
_FILLET_OWN = 1 / 3 - math.pi / 16 - (1 / 6) ** 2 / _FILLET_A


@cache
def _file() -> dict[str, Any]:
    return json.loads(
        resources.files("oce_math_mcp").joinpath("data/steel_profiles.json").read_text("utf-8")
    )


def _data() -> dict[str, dict[str, list[float]]]:
    return _file()["series"]


def _listed(series: str, cold: bool) -> list[str]:
    """Names of the sizes that are made."""
    if series in _data():
        return [f"{series} {k}" for k in _data()[series]]
    if series == "L":
        return [f"L {k}" for k in _file()["angles"]]
    key = series if series == "CHS" else f"{series} {'cold' if cold else 'hot'}"
    return [f"{series} {k}x{t:g}" for k, walls in _file()["sizes"][key].items() for t in walls]


def polygon(points: np.ndarray) -> tuple[float, float, float, float, float, float]:
    """Area, centroid and second moments about the centroid (Ix, Iy, Ixy) of a closed polygon."""
    x, y = points[:, 0], points[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cross = x * y1 - x1 * y
    area = float(cross.sum()) / 2
    cx, cy = (float(((a + b) * cross).sum()) / (6 * area) for a, b in ((x, x1), (y, y1)))
    ix = float(((y * y + y * y1 + y1 * y1) * cross).sum()) / 12 - area * cy * cy
    iy = float(((x * x + x * x1 + x1 * x1) * cross).sum()) / 12 - area * cx * cx
    ixy = float(((x * y1 + 2 * x * y + 2 * x1 * y1 + x1 * y) * cross).sum()) / 24 - area * cx * cy
    s = 1 if area > 0 else -1
    return s * area, cx, cy, s * ix, s * iy, s * ixy


def _fillets(r: float, dy: float, dz: float) -> tuple[float, float, float]:
    """Area and second moments of four root fillets whose inner corners are dy and dz from the axes."""
    a, inset = _FILLET_A * r * r, _FILLET_C * r
    own = _FILLET_OWN * r**4
    return 4 * a, 4 * (own + a * (dy - inset) ** 2), 4 * (own + a * (dz + inset) ** 2)


def _i_section(h: float, b: float, tw: float, tf: float, r: float) -> dict[str, float]:
    hi = h - 2 * tf
    af, iyf, izf = _fillets(r, hi / 2, tw / 2)
    iz = (2 * tf * b**3 + hi * tw**3) / 12 + izf
    iy = (b * h**3 - (b - tw) * hi**3) / 12 + iyf
    root = ((r + tw / 2) ** 2 + (r + tf) ** 2 - r * r) / (2 * r + tf)
    area = 2 * b * tf + hi * tw + af
    return {
        "A": area,
        "Iy": iy,
        "Iz": iz,
        "Wel_y": 2 * iy / h,
        "Wel_z": 2 * iz / b,
        "Wpl_y": tw * h * h / 4
        + (b - tw) * (h - tf) * tf
        + (4 - math.pi) / 2 * r * r * hi
        + (3 * math.pi - 10) / 3 * r**3,
        "Wpl_z": b * b * tf / 2
        + hi * tw * tw / 4
        + r**3 * (10 / 3 - math.pi)
        + (2 - math.pi / 2) * tw * r * r,
        "It": 2 / 3 * (b - 0.63 * tf) * tf**3
        + hi * tw**3 / 3
        + 2 * tw / tf * (0.145 + 0.1 * r / tf) * root**4,
        "Iw": tf * b**3 * (h - tf) ** 2 / 24,
        "Av_z": max(area - 2 * b * tf + (tw + 2 * r) * tf, 1.0 * (h - 2 * tf) * tw),
    }


def _arc(cx: float, cy: float, r: float, a0: float, a1: float, n: int = 24) -> list[list[float]]:
    return [
        [
            cx + r * math.cos(a0 + (a1 - a0) * i / n),
            cy + r * math.sin(a0 + (a1 - a0) * i / n),
        ]
        for i in range(n + 1)
    ]


def _channel_points(h: float, b: float, tw: float, tf: float) -> np.ndarray:
    """UPN: flange slope 8 % up to 300 mm (thickness at b/2), 5 % above (thickness at (b - tw)/2 from the tip)."""
    slope = 0.08 if h <= 0.3 + 1e-9 else 0.05
    at = b / 2 if h <= 0.3 + 1e-9 else (b + tw) / 2
    r1, r2, tilt = tf, tf / 2, math.atan(slope)
    c = math.cos(tilt)

    def inner(z: float) -> float:  # half height of the inside at z from the back of the web
        return h / 2 - tf + slope * (z - at)

    # toe: circle r2 inside the flange, tangent to the tip z = b and to the sloping face
    zt = b - r2
    yt = inner(zt) + r2 / c
    # root: circle r1 in the opening, tangent to the web z = tw and to the sloping face
    zr = tw + r1
    yr = inner(zr) - r1 / c
    half = [[0.0, h / 2], [b, h / 2]]
    half += [[z, y] for z, y in _arc(zt, yt, r2, 0.0, -(math.pi / 2 - tilt))]
    half += [[z, y] for z, y in _arc(zr, yr, r1, math.pi / 2 + tilt, math.pi)]
    top = np.array(half)
    return np.vstack([top, (top * [1, -1])[::-1]])


def half_moment(loops: list[tuple[float, np.ndarray]], axis: int) -> float:
    """Plastic modulus of an outline (1) with holes (-1) for bending that varies along `axis`: neutral line at half the area."""
    every = np.vstack([q for _, q in loops])
    lo, hi = float(every[:, axis].min()), float(every[:, axis].max())

    def part(points: np.ndarray, level: float) -> np.ndarray:
        out = []
        for p, q in zip(points, np.roll(points, -1, axis=0), strict=True):
            a, b = p[axis] - level, q[axis] - level
            if a >= 0:
                out.append(p)
            if a * b < 0:
                out.append(p + (q - p) * (a / (a - b)))
        return np.array(out)

    def above(level: float) -> tuple[float, float]:
        """Area over the level and its first moment about the origin."""
        area = first = 0.0
        for sign, loop in loops:
            piece = part(loop, level)
            if len(piece) >= 3:
                a, *centre = polygon(piece)[:3]
                if a > 0:
                    area, first = area + sign * a, first + sign * a * centre[axis]
        return area, first

    whole, total = above(lo - 1)
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if above(mid)[0] > whole / 2 else (lo, mid)
    area, first = above((lo + hi) / 2)
    return 2 * (first - area * total / whole)


def _channel(h: float, b: float, tw: float, tf: float) -> dict[str, float]:
    pts = _channel_points(h, b, tw, tf)
    area, zs, _, iy, iz, _ = polygon(pts)
    return {
        "A": area,
        "Iy": iy,
        "Iz": iz,
        "Wel_y": 2 * iy / h,
        "Wel_z": iz / max(zs, b - zs),
        "Wpl_y": half_moment([(1.0, pts)], 1),
        "Wpl_z": half_moment([(1.0, pts)], 0),
        "It": (2 * (b - tw / 2) * tf**3 + (h - tf) * tw**3) / 3,
        "centroid_z": zs,
        "Av_z": area - 2 * b * tf + (tw + tf) * tf,
    }


def _hollow(h: float, b: float, t: float, ro: float, ri: float) -> dict[str, float]:
    def rounded(x: float, y: float, r: float) -> tuple[float, float, float]:
        """Area, second moment about the axis along x, plastic moment of area, all with corners of radius r."""
        a = _FILLET_A * r * r
        arm = y / 2 - _FILLET_C * r
        return (
            x * y - 4 * a,
            x * y**3 / 12 - 4 * (_FILLET_OWN * r**4 + a * arm * arm),
            x * y * y / 4 - 4 * a * arm,
        )

    ay, iy, wy = (
        o - i for o, i in zip(rounded(b, h, ro), rounded(b - 2 * t, h - 2 * t, ri), strict=True)
    )
    _, iz, wz = (
        o - i for o, i in zip(rounded(h, b, ro), rounded(h - 2 * t, b - 2 * t, ri), strict=True)
    )
    rc = (ro + ri) / 2
    line = 2 * (b - t + h - t) - 2 * rc * (4 - math.pi)
    inside = (b - t) * (h - t) - rc * rc * (4 - math.pi)
    return {
        "A": ay,
        "Iy": iy,
        "Iz": iz,
        "Wel_y": 2 * iy / h,
        "Wel_z": 2 * iz / b,
        "Wpl_y": wy,
        "Wpl_z": wz,
        "It": t**3 * line / 3 + 4 * inside**2 * t / line,
        "Av_z": ay * h / (b + h),
    }


def _round_tube(d: float, t: float) -> dict[str, float]:
    i = d - 2 * t
    inertia = math.pi / 64 * (d**4 - i**4)
    w, wp = 2 * inertia / d, (d**3 - i**3) / 6
    area = math.pi / 4 * (d * d - i * i)
    return {
        "A": area,
        "Iy": inertia,
        "Iz": inertia,
        "Wel_y": w,
        "Wel_z": w,
        "Wpl_y": wp,
        "Wpl_z": wp,
        "It": 2 * inertia,
        "Av_z": 2 * area / math.pi,
    }


def outline(points: list[tuple[float, float, float]], n: int = 24) -> np.ndarray:
    """Closed polygon with a round corner of radius r at each point (z, y, r)."""
    out: list[np.ndarray] = []
    for i, (z, y, r) in enumerate(points):
        here = np.array([z, y])
        if r <= 0:
            out.append(here)
            continue
        back, ahead = (np.array(points[(i + k) % len(points)][:2]) - here for k in (-1, 1))
        back, ahead = back / np.linalg.norm(back), ahead / np.linalg.norm(ahead)
        half = math.acos(float(np.clip(back @ ahead, -1, 1))) / 2
        start, stop = here + back * r / math.tan(half), here + ahead * r / math.tan(half)
        centre = here + (back + ahead) / np.linalg.norm(back + ahead) * r / math.sin(half)
        a0, a1 = (math.atan2(*(q - centre)[::-1]) for q in (start, stop))
        turn = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [
            centre + r * np.array([math.cos(a), math.sin(a)])
            for a in a0 + turn * np.linspace(0, 1, n + 1)
        ]
    return np.array(out)


def _solid(pts: np.ndarray, torsion: float) -> dict[str, float]:
    """Properties of any outline; the torsion constant comes from its parts."""
    area, zs, ys, iy, iz, iyz = polygon(pts)
    low, high = pts.min(axis=0), pts.max(axis=0)
    out = {
        "A": area,
        "Iy": iy,
        "Iz": iz,
        "Wel_y": iy / max(ys - low[1], high[1] - ys),
        "Wel_z": iz / max(zs - low[0], high[0] - zs),
        "Wpl_y": half_moment([(1.0, pts)], 1),
        "Wpl_z": half_moment([(1.0, pts)], 0),
        "It": torsion,
    }
    if abs(iyz) > 1e-9 * max(iy, iz):
        mean, half = (iy + iz) / 2, math.hypot((iy - iz) / 2, iyz)
        out |= {"I_max": mean + half, "I_min": mean - half}
    if abs(zs - (low[0] + high[0]) / 2) > 1e-9:
        out["centroid_z"] = float(zs - low[0])
    if abs(ys - (low[1] + high[1]) / 2) > 1e-9:
        out["centroid_y"] = float(ys - low[1])
    return {k: float(v) for k, v in out.items()}


def _upe(h: float, b: float, tw: float, tf: float, r: float) -> dict[str, float]:
    pts = outline(
        [
            (0, 0, 0),
            (b, 0, 0),
            (b, tf, 0),
            (tw, tf, r),
            (tw, h - tf, r),
            (b, h - tf, 0),
            (b, h, 0),
            (0, h, 0),
        ]
    )
    f, w = b - tw / 2, h - tf  # middle lines
    # the two corners: circle D inside the joint, factor of El Darwish and Johnston; the free ends take away 0.21 tf^4 each
    ring = 2 * (3 * r + tw + tf - math.sqrt(2 * (2 * r + tw) * (2 * r + tf)))
    joint = (
        -0.0908
        + 0.2621 * tw / tf
        + 0.1231 * r / tf
        - 0.0752 * tw * r / tf**2
        - 0.0945 * (tw / tf) ** 2
    )
    out = _solid(
        pts, (2 * b * tf**3 + (h - 2 * tf) * tw**3) / 3 + 2 * joint * ring**4 - 0.42 * tf**4
    )
    down = 6 * f * tf + w * tw
    return out | {
        "Iw": tf * f**3 * w * w / 12 * (3 * f * tf + 2 * w * tw) / down,
        "shear_centre": 3 * f * f * tf / down - tw / 2,
        "Av_z": out["A"] - 2 * b * tf + (tw + r) * tf,
    }


def _bent(kind: str, sizes: list[float], r: float) -> tuple[dict[str, float], dict[str, float]]:
    """Sheet bent to U (height, flange), C (height, flange, lip), L or Z; r is the inside radius of the bends."""
    t = sizes[-1]
    if kind == "C":
        h, b, lip = sizes[:3]
        line = [(b, lip), (b, 0), (0, 0), (0, h), (b, h), (b, h - lip)]
    elif kind == "Z":
        h, b = sizes[:2]
        line = [(b, 0), (0, 0), (0, h - t), (-b + t, h - t)]
    elif kind == "U":
        h, b = sizes[:2]
        line = [(b, 0), (0, 0), (0, h), (b, h)]
    else:
        h, b = sizes[:2]
        line = [(b, 0), (0, 0), (0, h)]
    # the line is the outside face, except in the second bend of a Z where it is the inside one
    least = min(sizes[:-1]) if kind != "C" else min(h - 2 * t, b - t, sizes[2])
    if t <= 0 or least <= t + r or h <= 2 * (t + r) * (kind != "L"):
        raise _bad(
            "params.profile: the bends do not fit in these sizes: thinner sheet or smaller bend_radius."
        )
    one = np.array(line, float)
    side = []
    for i in range(len(one)):  # the other face: each straight piece moved by t to its left or right
        cuts = []
        for j in (i - 1, i):
            if 0 <= j < len(one) - 1:
                u = one[j + 1] - one[j]
                u = u / np.linalg.norm(u)
                cuts.append((one[j] + t * np.array([u[1], -u[0]]), u))
        if len(cuts) == 1:
            p0, u = cuts[0]
            side.append(p0 + u * float(u @ (one[i] - p0)))
        else:
            (p0, u), (p1, v) = cuts
            k = np.linalg.solve(np.array([u, -v]).T, p1 - p0)
            side.append(p0 + k[0] * u)
    other = np.array(side)
    corners: list[tuple[float, float, float]] = []
    for face, back in ((one, other), (other[::-1], one[::-1])):
        for i, q in enumerate(face):
            inner = 0 < i < len(face) - 1
            # the face on the outside of the bend is farther from the middle of the two neighbours
            mid = (face[i - 1] + face[(i + 1) % len(face)]) / 2
            far = np.linalg.norm(q - mid) > np.linalg.norm(
                back[i] - (back[i - 1] + back[(i + 1) % len(back)]) / 2
            )
            corners.append((float(q[0]), float(q[1]), (r + t if far else r) if inner else 0.0))
    pts = outline(corners)
    length = polygon(pts)[0] / t
    return {"h": h, "b": b, "t": t, "bend_radius": r}, _solid(pts, length * t**3 / 3)


def _tee(h: float, b: float, t: float, r: float = 0.0) -> dict[str, float]:
    w = t / 2
    pts = outline(
        [
            (-b / 2, h, 0),
            (-b / 2, h - t, 0),
            (-w, h - t, r),
            (-w, 0, 0),
            (w, 0, 0),
            (w, h - t, r),
            (b / 2, h - t, 0),
            (b / 2, h, 0),
        ]
    )
    return _solid(pts, (b + h - t) * t**3 / 3)


def _bar(h: float, b: float) -> dict[str, float]:
    a, c = max(h, b), min(h, b)
    torsion = a * c**3 * (1 / 3 - 0.21 * c / a * (1 - (c / a) ** 4 / 12))
    return _solid(np.array([[0, 0], [b, 0], [b, h], [0, h]], float), torsion) | {
        "Av_z": h * b * 5 / 6
    }


def _angle(h: float, b: float, t: float, r1: float = 0.0, r2: float = 0.0) -> dict[str, float]:
    pts = outline([(0, 0, 0), (b, 0, 0), (b, t, r2), (t, t, r1), (t, h, r2), (0, h, 0)])
    area, zs, ys, iy, iz, iyz = polygon(pts)
    mean, half = (iy + iz) / 2, math.hypot((iy - iz) / 2, iyz)
    return {
        "A": area,
        "Iy": iy,
        "Iz": iz,
        "I_max": mean + half,
        "I_min": mean - half,
        "Wel_y": iy / max(ys, h - ys),
        "Wel_z": iz / max(zs, b - zs),
        "Wpl_y": half_moment([(1.0, pts)], 1),
        "Wpl_z": half_moment([(1.0, pts)], 0),
        "It": (h + b - t) * t**3 / 3,
        "centroid_z": zs,
        "centroid_y": ys,
    }


def _sizes(names: tuple[str, ...], values: list[float]) -> dict[str, float]:
    return dict(zip(names, values, strict=True))


def _by_name(
    name: str, cold: bool, bend: float | None = None
) -> tuple[str, dict[str, float], dict[str, float]]:
    text = (
        re.sub(r"[\s\-_]+", "", name.upper()).replace("×", "X").replace("*", "X").replace("MM", "")
    )
    text = re.sub(r"^HE(\d+)(AA|A|B|M)$", r"HE\2\1", text)
    text = re.sub(r"^UNP", "UPN", text)
    m = re.fullmatch(r"([A-Z]+?)(\d.*)", text)
    if not m:
        raise _bad("params.profile: a name such as IPE 200, HEA 160, UPN 100, SHS 60x4, RHS 100x50x4, CHS 60.3x3.2, "
                   "L 50x5.", _EXAMPLE)  # fmt: skip
    kind, rest = m[1], m[2]
    table = _data()
    if kind in table:
        row = table[kind].get(rest)
        if row is None:
            raise _bad(f"params.profile: {kind} exists in the sizes {', '.join(table[kind])}.")
        v = [x / 1000 for x in row]
        if kind == "UPN":
            return f"{kind} {rest}", _sizes(("h", "b", "tw", "tf"), v), _channel(*v)
        make = _upe if kind == "UPE" else _i_section
        return f"{kind} {rest}", _sizes(("h", "b", "tw", "tf", "r"), v), make(*v)
    try:
        nums = [float(x) / 1000 for x in rest.split("X")]
    except ValueError:
        nums = []
    if kind in ("SQ", "RD", "ROUND", "HEX", "BAR", "FL", "FLAT") and len(nums) in (1, 2):
        return _by_bar(kind, rest, nums)
    kind = {"RO": "CHS", "TUBE": "CHS", "SQ": "SHS", "RHS": "RHS", "LNP": "L"}.get(kind, kind)
    if kind in ("U", "C", "Z", "LB") and len(nums) == (4 if kind == "C" else 3):
        size, found = _bent(kind, nums, nums[-1] if bend is None else bend)
        return f"{kind} {rest}", size, found
    if kind == "T" and len(nums) in (2, 3):
        h, b, t = (nums[0], nums[0], nums[1]) if len(nums) == 2 else nums
        if 0 < t < min(h, b):
            return f"T {rest}", {"h": h, "b": b, "t": t}, _tee(h, b, t)
    if kind == "SHS" and len(nums) == 2:
        nums = [nums[0], *nums]
    if kind in ("RHS", "SHS") and len(nums) == 3:
        h, b, t = max(nums[:2]), min(nums[:2]), nums[2]
        if not 0 < 2 * t < b:
            raise _bad("params.profile: the wall is too thick for this tube.")
        ro, ri = 1.5 * t, t
        if cold:
            k = 1.0 if t <= 0.006 + 1e-9 else 1.5 if t <= 0.010 + 1e-9 else 2.0
            ro, ri = (k + 1) * t, k * t
        if 2 * ro > b:
            raise _bad("params.profile: the corners of this tube do not fit; a thinner wall.")
        return f"{kind} {rest}", {"h": h, "b": b, "t": t}, _hollow(h, b, t, ro, ri)
    if kind == "CHS" and len(nums) == 2 and 0 < 2 * nums[1] < nums[0]:
        return f"{kind} {rest}", {"d": nums[0], "t": nums[1]}, _round_tube(*nums)
    if kind == "L" and len(nums) in (2, 3):
        h, b, t = (nums[0], nums[0], nums[1]) if len(nums) == 2 else nums
        if 0 < t < min(h, b):
            legs = sorted((h, b), reverse=True)
            key = "x".join(f"{x * 1e3:g}" for x in ([h, t] if h == b else [*legs, t]))
            row = _file()["angles"].get(key)
            size = {"h": h, "b": b, "t": t}
            if row:
                size |= {"r": row[3] / 1e3, "r2": row[4] / 1e3}
                return f"{kind} {rest}", size, _angle(h, b, t, row[3] / 1e3, row[4] / 1e3)
            return f"{kind} {rest}", size, _angle(h, b, t)
    raise _bad(f"params.profile: {name!r} is not a known profile.", _EXAMPLE)


def _by_bar(
    kind: str, rest: str, nums: list[float]
) -> tuple[str, dict[str, float], dict[str, float]]:
    """Solid bars: FL 50x5, SQ 20, RD 20, HEX 17."""
    if min(nums) <= 0:
        raise _bad("params.profile: sizes of a bar are positive.", _EXAMPLE)
    if kind in ("FL", "FLAT", "BAR") and len(nums) == 2:
        h, b = max(nums), min(nums)
        return f"FL {rest}", {"h": h, "b": b}, _bar(h, b)
    if len(nums) == 2:
        if kind == "SQ":  # a square tube written SQ 40x3
            return _by_name(f"SHS{rest}", False)
        raise _bad("params.profile: RD 20, SQ 20 and HEX 17 have one size.", _EXAMPLE)
    d = nums[0]
    if kind == "SQ":
        return f"SQ {rest}", {"h": d, "b": d}, _bar(d, d)
    if kind in ("RD", "ROUND"):
        i = math.pi * d**4 / 64
        w = {"Wel_y": 2 * i / d, "Wel_z": 2 * i / d, "Wpl_y": d**3 / 6, "Wpl_z": d**3 / 6}
        return (
            f"RD {rest}",
            {"d": d},
            {"A": math.pi * d * d / 4, "Iy": i, "Iz": i, **w, "It": 2 * i},
        )
    if kind == "HEX":
        side = d / math.sqrt(3)
        pts = np.array(
            [[side * math.cos(k * math.pi / 3), side * math.sin(k * math.pi / 3)] for k in range(6)]
        )
        return f"HEX {rest}", {"h": d}, _solid(pts, 0.1154 * d**4)
    raise _bad("params.profile: a flat bar has two sizes, FL 50x5.", _EXAMPLE)


def _class(size: dict[str, float], kind: str, fy: float) -> tuple[int, int]:
    """Class in bending about y and in compression (EN 1993-1-1 table 5.2)."""
    eps = math.sqrt(235e6 / fy)

    def rank(ratio: float, limits: tuple[float, float, float]) -> int:
        return next((i + 1 for i, k in enumerate(limits) if ratio <= k * eps * (1 + 1e-9)), 4)

    bend, press, tip = (72.0, 83.0, 124.0), (33.0, 38.0, 42.0), (9.0, 10.0, 14.0)
    if kind == "CHS":
        c = next(
            (i + 1 for i, k in enumerate((50, 70, 90)) if size["d"] / size["t"] <= k * eps**2), 4
        )
        return c, c
    if kind in ("RHS", "SHS"):
        web, flange = size["h"] / size["t"] - 3, size["b"] / size["t"] - 3
        return max(rank(web, bend), rank(flange, press)), rank(web, press)
    r = size.get("r", size["tf"])
    web = (size["h"] - 2 * size["tf"] - 2 * r) / size["tw"]
    out = (size["b"] - size["tw"] - 2 * r) / 2 if kind != "UPN" else size["b"] - size["tw"] - r
    flange = rank(out / size["tf"], tip)
    return max(rank(web, bend), flange), max(rank(web, press), flange)


@op(
    "steel_profile",
    ("profile", "series", "W_needed", "I_needed", "A_needed", "plastic", "fy", "rho", "forming", "length", "bend_radius"),
)  # fmt: skip
def _profile(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    cold = choice(p, "forming", ("hot", "cold"), "hot") == "cold"
    rho = number(p, "rho", "density", 7850.0)
    ctx.formula = (
        "geometry of the rolled section with its fillets; It = sum(b t^3)/3 with the root term (I), Bredt "
        "(tubes); Iw = tf "
        "b^3 (h - tf)^2 / 24; class of EN 1993-1-1 table 5.2"
    )
    if p.get("profile") is None:
        series = choice(p, "series", (*_I_SERIES, "UPN", "UPE", "SHS", "RHS", "CHS", "L"))
        plastic = choice(p, "plastic", ("yes", "no"), "no") == "yes"
        wanted = {
            ("Wpl_y" if plastic else "Wel_y"): qty(p, "W_needed", "volume", need=False),
            "Iy": qty(p, "I_needed", "area_moment", need=False),
            "A": qty(p, "A_needed", "area", need=False),
        }
        wanted = {k: v for k, v in wanted.items() if v is not None}
        if not wanted:
            raise _bad("Give profile, or series with W_needed, I_needed or A_needed.", _EXAMPLE)
        fits = []
        for size in _listed(series, cold):
            found = _by_name(size, cold)
            if all(found[2][k] >= v for k, v in wanted.items()):
                fits.append((found[2]["A"], found[0]))
        if not fits:
            raise _bad(f"No {series} is large enough: another series, or two beams.")
        name = min(fits)[1]
    else:
        if not isinstance(p["profile"], str):
            raise _bad("params.profile is a name.", _EXAMPLE)
        if any(p.get(k) is not None for k in ("series", "W_needed", "I_needed", "A_needed")):
            raise _bad("Give the name of the profile, or series with what is needed: not both.")
        name = p["profile"]
    bend = _opt(p, "bend_radius", "length", -1.0)
    name, size, s = _by_name(name, cold, bend if p.get("bend_radius") is not None else None)
    kind = name.split()[0]
    if p.get("bend_radius") is not None and kind not in ("U", "C", "Z", "LB"):
        raise _bad(
            "params.bend_radius is for bent sheet: U 40x40x3, C 60x30x10x2, Z 50x30x3, LB 40x40x3."
        )
    out: dict[str, Any] = {"name": name, **size, **s}
    out |= {
        "i_y": math.sqrt(s["Iy"] / s["A"]),
        "i_z": math.sqrt(s["Iz"] / s["A"]),
        "mass_per_length": rho * s["A"],
    }
    if p.get("length") is not None:
        out["mass"] = out["mass_per_length"] * need(p, "length", "length")
    if p.get("fy") is not None:
        if kind not in (*_data(), "SHS", "RHS", "CHS"):
            raise _bad("params.fy: the class is computed for I, U and hollow sections.")
        out["class_bending"], out["class_compression"] = _class(
            size, kind, need(p, "fy", "pressure")
        )
        if out["class_bending"] == 4:
            ctx.warn(
                "Class 4: a wall buckles before the steel yields, the full section does not count."
            )
    if kind in ("UPN", "UPE", "U", "C"):
        ctx.warn(
            "A channel loaded through its centroid twists: load it at the shear centre, or use two."
        )
    if kind == "L":
        ctx.warn(
            ("" if "r" in size else "Not a listed size: worked out with sharp corners. ")
            + "It bends about its inclined axes: I_min decides the buckling."
        )
    if kind in ("SHS", "RHS", "CHS") and name.replace("X", "x") not in _listed(kind, cold):
        ctx.warn(
            "This size is not in the usual range: ask the seller. series lists the sizes that are made."
        )
    if kind in ("U", "C", "Z", "LB"):
        ctx.warn(
            "Bent sheet, outside sizes, inside radius equal to the thickness unless bend_radius says otherwise; "
            "thin walls may buckle."
        )
    if kind == "T":
        ctx.warn(
            "Sharp corners: a rolled T of EN 10055 has round roots and slopes of 2 %, a few percent apart."
        )
    if kind in ("RHS", "SHS") and not cold:
        ctx.warn(
            "Corners of a hot-finished tube (EN 10210); give forming cold for EN 10219: 2 to 8 % less."
        )
    ctx.warn(
        "y is the strong axis, z the weak one. Nominal sizes: the rolling tolerances are not subtracted."
    )
    ctx.units = {
        k: "m"
        for k in (
            *("h", "b", "tw", "tf", "r", "r2", "t", "d", "i_y", "i_z", "centroid_z", "centroid_y"),
            *("bend_radius", "shear_centre"),
        )
    }
    ctx.units |= {"A": "m2", "Av_z": "m2", "Iw": "m6", "mass_per_length": "kg/m", "mass": "kg"}
    ctx.units |= {k: "m4" for k in ("Iy", "Iz", "It", "I_max", "I_min")}
    ctx.units |= {k: "m3" for k in ("Wel_y", "Wel_z", "Wpl_y", "Wpl_z")}
    ctx.units = {k: u for k, u in ctx.units.items() if k in out}
    ctx.formatted = (
        f"{name}: {fmt_sig(out['mass_per_length'], 4)} kg/m, A {fmt_sig(s['A'] * 1e4, 4)} cm2, Iy "
        f"{fmt_sig(s['Iy'] * 1e8, 4)} "
        f"cm4, Wel,y {fmt_sig(s['Wel_y'] * 1e6, 4)} cm3, Wpl,y {fmt_sig(s['Wpl_y'] * 1e6, 4)} cm3, Iz "
        f"{fmt_sig(s['Iz'] * 1e8, 4)} cm4."
    )
    return out
