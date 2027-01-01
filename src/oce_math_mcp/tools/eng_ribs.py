"""eng_calc: lightest wall and lightest housing with ribs (D203).

Finite elements of solid_fem on a grid whose cubes are as large as the wall is thick: with the incompatible modes one cube already
bends well (1 % on a housing against two cubes), so that many shapes are tried in a few seconds. The system is solved once by
factors. A rib goes where the outside of the wall stretches most along it: the energy that the rib would take, e^2 summed on its
length, is its first guess of worth.
"""

from __future__ import annotations

import math
import time
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need
from .eng_design import number, op, sentence
from .eng_fem import (  # pyright: ignore[reportPrivateUsage]
    _elastic,
    _mises,
    _Model,
    _Shape,
    solve,
)
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_printed import _stock  # pyright: ignore[reportPrivateUsage]

_BUDGET_S = 6.5
_KEYS = ("material", "E", "strength", "strength_z")


def _box(at: Any, size: Any, cut: bool = False) -> _Shape:
    return _Shape(
        {"at": [float(x) for x in at], "size": [float(x) for x in size], "cut": cut}, "shape"
    )


def _round(axis: int, at: Any, d: float, length: float, cut: bool = False) -> _Shape:
    return _Shape(
        {
            "shape": "cylinder",
            "axis": "xyz"[axis],
            "at": [float(x) for x in at],
            "d": d,
            "length": length,
            "cut": cut,
        },
        "shape",
    )


def _material(p: dict[str, Any], ctx: Ctx) -> tuple[Any, np.ndarray, float, float]:
    """Stock, elastic matrix, allowed stress and factor of the movement in time."""
    stock = _stock({k: p[k] for k in _KEYS if p.get(k) is not None}, ctx)
    long = choice(p, "load_type", ("sustained", "short"), "sustained") == "sustained"
    share = 0.25 if long else 1 / number(p, "safety", None, 2.0)
    if long and p.get("safety") is not None:
        raise _bad(
            "params.safety is for load_type short: a sustained load is kept at a quarter of the strength."
        )
    grow = number(p, "creep", None, 2.0 if long else 1.0)
    return stock, _elastic(stock.E, 0.38, stock.E, stock.E / 2.76), share * stock.strength, grow


def _peak(model: _Model, u: np.ndarray, skip: list[_Shape]) -> float:
    s, good = model.stress(u)
    far = good.copy()
    for shape in skip:
        far &= ~shape.inside(model.xyz, 1.6 * model.h)
    return float(np.max(np.where(far, _mises(s), 0.0), initial=0.0))


# ------------------------------------------------------------------ one wall


@op(
    "ribbed_wall",
    (
        *(
            "a",
            "b",
            "F",
            "patch",
            "q",
            "edges",
            "deflection_max",
            "wall_min",
            "wall_max",
            "rib_share",
            "rib_max",
            "ribs_max",
        ),
        *("load_type", "safety", "creep", "density", *_KEYS),
    ),
)
def _wall(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    start = time.perf_counter()
    a, b = need(p, "a", "length"), need(p, "b", "length")
    if (p.get("F") is None) == (p.get("q") is None):
        raise _bad(
            "Give F in the middle with patch, or q over the whole wall.",
            '{"a": [80, "mm"], "b": [80, "mm"], "F": 300, "material": "PETG", "deflection_max": [0.2, "mm"]}',
        )
    force = need(p, "F", "force") if p.get("F") is not None else need(p, "q", "pressure") * a * b
    patch = _opt(p, "patch", "length", 0.3 * min(a, b))
    stock, c, allowed, grow = _material(p, ctx)
    limit = _opt(p, "deflection_max", "length", min(a, b) / 300)
    edges = choice(p, "edges", ("clamped", "supported"), "clamped")
    low = _opt(p, "wall_min", "length", 2e-3)
    high = _opt(p, "wall_max", "length", max(low, min(8e-3, min(a, b) / 6)))
    share = number(p, "rib_share", None, 1.0)
    tall = _opt(p, "rib_max", "length", 15e-3)
    most = _count(p, "ribs_max", 4) if p.get("ribs_max") is not None else 3
    if not 0.3 <= share <= 1 or not 0 < low <= high <= min(a, b) / 6 or most > 6:
        raise _bad(
            "params: rib_share from 0.3 to 1, wall_min below wall_max and a sixth of the side, ribs_max up to 6."
        )
    if a * b / high**2 > 10_000:
        raise _bad(
            "The wall is too wide for wall_max: compute the field between two frames or posts, or a larger wall_max."
        )
    density = number(p, "density", "density", 1270.0)
    steps = [low + 5e-4 * i for i in range(round((high - low) / 5e-4) + 1)]

    def plans(t: float) -> list[tuple[float, int, int, int]]:
        out = []
        for nx in range(most + 1):
            for ny in range(most + 1):
                for k in range(2, min(5, math.floor(tall / t + 1e-9)) + 1):
                    if nx + ny:
                        rib = (
                            share * t * k * t * (nx * a + ny * b)
                            - nx * ny * (share * t) ** 2 * k * t
                        )
                        out.append((a * b * t + rib, nx, ny, k))
        return sorted(out)

    def guess(t: float, nx: int, ny: int, k: int) -> float:
        """Stiffness of a strip with its ribs, only to skip what is far too weak."""
        total = 0.0
        for n, side, across in ((nx, b, a), (ny, a, b)):
            area_r, area_p = n * share * t * k * t, side * t
            arm = (k * t + t) / 2
            i = (
                side * t**3 / 12
                + n * share * t * (k * t) ** 3 / 12
                + area_r * area_p / (area_r + area_p) * arm**2
            )
            total += i / across**3
        return total

    def run(t: float, nx: int, ny: int, k: int) -> tuple[float, float]:
        ga, gb = round(a / t) * t, round(b / t) * t
        rise = k * t
        shapes = [_box([0, 0, 0], [ga, gb, t])]
        # ribs along x, then along y, at equal distances, on lines of the grid
        places: list[tuple[int, float]] = []
        for n, axis, wide in ((nx, 0, gb), (ny, 1, ga)):
            for j in range(n):
                places.append((axis, round(wide * (j + 1) / (n + 1) / t - 0.5) * t))
        for axis, at in places:
            shapes.append(
                _box([0, at, t], [ga, t, rise]) if axis == 0 else _box([at, 0, t], [t, gb, rise])
            )
        fixed = []
        top = t + rise if places else t
        for at, size in (
            ([0, 0, 0], [0, gb, top]),
            ([ga, 0, 0], [0, gb, top]),
            ([0, 0, 0], [ga, 0, top]),
            ([0, gb, 0], [ga, 0, top]),
        ):
            if edges == "supported":
                size = [*size[:2], 0]
            fixed.append((_box(at, size), (0, 1, 2)))
        half = patch / 2
        area = (
            _box([ga / 2 - half, gb / 2 - half, 0], [patch, patch, 0])
            if p.get("F") is not None
            else _box([0, 0, 0], [ga, gb, 0])
        )
        model = _Model(
            shapes, fixed, [(area, np.array([0.0, 0.0, force]))], c, 1000, np.zeros(3), side=t
        )
        if share < 1:
            model.rho[model.cells[:, 2] > 0] *= share
        u = solve(model)
        move = float(np.max(np.abs(u[2::3]))) * grow
        return move, _peak(model, u, [s for s, _ in fixed])

    found: dict[str, tuple[float, float, int, int, int, float, float]] = {}
    tried, full = 0, True

    clock, thick = 0.0, high  # time of the last run and its wall

    def late(t: float) -> bool:
        """A run takes about as the cube of the cubes along a side: whether the next one is over in time."""
        return time.perf_counter() - start + clock * (thick / t) ** 3 > _BUDGET_S

    def test(t: float, nx: int, ny: int, k: int, volume: float) -> float:
        """Runs a plan, keeps it when it holds and is the lightest; how far it is from the limits."""
        nonlocal tried, clock, thick
        begin = time.perf_counter()
        move, stress = run(t, nx, ny, k)
        clock, thick = time.perf_counter() - begin, t
        tried += 1
        kind = "ribs" if nx + ny else "plain"
        worst = max(move / limit, stress / allowed)
        if worst <= 1 and (kind not in found or volume < found[kind][0]):
            found[kind] = (volume, t, nx, ny, k, move, stress)
        return worst

    # the flat wall by halving, then ribs on thinner walls, from the thick ones, which are fast
    left, right = 0, len(steps) - 1
    if test(steps[right], 0, 0, 0, a * b * steps[right]) <= 1:
        while left < right:
            mid = (left + right) // 2
            if late(steps[mid]):
                full = False
                break
            if test(steps[mid], 0, 0, 0, a * b * steps[mid]) <= 1:
                right = mid
            else:
                left = mid + 1
    far = test(steps[right], 0, 0, 0, a * b * steps[right])
    least = guess(steps[right], 0, 0, 0) * far**0.8
    for t in reversed(steps[: right + 1]):
        wanted, done = 0.7 * least, False
        for volume, nx, ny, k in plans(t):
            if late(t):
                full = False
                break
            if volume >= min((v[0] for v in found.values()), default=math.inf):
                break
            weight = guess(t, nx, ny, k)
            if weight < wanted:
                continue
            far = test(t, nx, ny, k, volume)
            if far <= 1:
                done = True
                break
            wanted = weight * max(1.05, far**0.8)
        if not full or (not done and "ribs" in found):
            break
    if not found:
        raise _bad(
            "Nothing within wall_max and rib_max holds: thicker, taller ribs, a stronger plastic or a larger "
            "deflection_max."
        )
    best = min(found.values())
    volume, t, nx, ny, k, move, stress = best
    out: dict[str, Any] = {
        "wall": t,
        "ribs_along_a": nx,
        "ribs_along_b": ny,
        "rib_height": k * t,
        "rib_thickness": share * t if nx + ny else 0.0,
        "mass": volume * density,
        "deflection": move,
        "stress": stress,
        "safety": allowed / stress,
        "tried": tried,
        "ok": True,
    }
    words = [
        f"wall {fmt_sig(a * 1e3)} x {fmt_sig(b * 1e3)} mm in {stock.name}: {fmt_sig(t * 1e3)} mm"
        + (
            f" with {nx} ribs along a and {ny} along b, {fmt_sig(out['rib_thickness'] * 1e3)} mm thick and "
            f"{fmt_sig(k * t * 1e3)} mm high"
            if nx + ny
            else ", no ribs"
        )
        + f", {fmt_sig(out['mass'] * 1e3, 3)} g; it bends {fmt_sig(move * 1e3, 3)} mm (limit {fmt_sig(limit * 1e3, 3)}), "
        f"{fmt_sig(stress / 1e6, 3)} MPa"
    ]
    if "plain" in found:
        out["plain_wall"] = found["plain"][1]
        out["plain_mass"] = found["plain"][0] * density
        out["saved"] = 1 - out["mass"] / out["plain_mass"]
        words.append(
            f"a flat wall needs {fmt_sig(out['plain_wall'] * 1e3)} mm and {fmt_sig(out['plain_mass'] * 1e3, 3)} "
            f"g: {fmt_sig(100 * out['saved'], 2)} % saved"
        )
    if not full:
        ctx.warn(
            "Time was over before every plan was tried: a lighter one may exist. Narrower limits make the search "
            "shorter."
        )
    _set(
        ctx,
        out,
        {
            "wall rib_height rib_thickness deflection plain_wall": "m",
            "mass plain_mass": "kg",
            "stress": "Pa",
        },
    )
    ctx.formula = "lightest plan with the wall in steps of 0.5 mm that keeps movement and stress; bricks as large as the wall"
    ctx.formatted = sentence(words)
    ctx.warn(
        "Ribs on the side that is not seen, with a radius at the foot of a quarter of the wall. Printed: "
        "flat on the bed, ribs upwards, walls in "
        "multiples of the nozzle. Moulded: rib_share 0.5 to 0.6, or the sink marks show. Sustained load: a "
        "quarter of the strength and twice the "
        "movement (creep), typical; check the best one with solid_fem."
    )
    return out


# ------------------------------------------------------------------ a housing

_WALLS = {"x-": (0, 0), "x+": (0, 1), "y-": (1, 0), "y+": (1, 1), "z-": (2, 0), "z+": (2, 1)}


class _Housing:
    """A closed box held at one wall, with seats for bearings; everything on a grid of the wall thickness."""

    def __init__(
        self, inside: list[float], t: float, seats: list[dict[str, Any]], base: str, c: np.ndarray
    ) -> None:
        self.t, self.c, self.base = t, c, base
        self.n = [max(4, math.ceil(x / t - 1e-9)) for x in inside]
        self.outer = [(k + 2) * t for k in self.n]
        self.seats = seats
        self.ribs: list[
            tuple[str, int, int, int]
        ] = []  # wall, axis along the wall, grid line, height in cubes

    def _seat(self, s: dict[str, Any], grow: float, cut: bool, boss: int) -> _Shape:
        axis, end = _WALLS[s["wall"]]
        at = [0.0, 0.0, 0.0]
        others = [i for i in range(3) if i != axis]
        for i, v in zip(others, s["at"], strict=True):
            at[i] = v + self.t
        long = boss * self.t
        at[axis] = self.t - long if end == 0 else self.outer[axis] - self.t
        return _round(axis, at, s["d"] + grow, long, cut)

    def model(self, boss: int) -> _Model:
        t, outer = self.t, self.outer
        shapes = [_box([0, 0, 0], outer)]
        for wall, along, line, high in self.ribs:
            axis, end = _WALLS[wall]
            across = next(i for i in range(3) if i not in (axis, along))
            at, size = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
            size[along], size[across], size[axis] = outer[along], t, high * t
            at[across] = line * t
            at[axis] = -high * t if end == 0 else outer[axis]
            shapes.append(_box(at, size))
        shapes += [self._seat(s, 3 * t, False, boss) for s in self.seats]
        shapes.append(_box([t] * 3, [x - 2 * t for x in outer], True))
        shapes += [self._seat(s, 0.0, True, boss + 9) for s in self.seats]
        axis, end = _WALLS[self.base]
        at, size = [0.0, 0.0, 0.0], list(outer)
        at[axis], size[axis] = (0.0 if end == 0 else outer[axis]), 0.0
        held = [(_box(at, size), (0, 1, 2))]
        self.areas = [self._seat(s, 2 * t, False, boss) for s in self.seats]
        loads = [(a, np.array(s["force"])) for a, s in zip(self.areas, self.seats, strict=True)]
        self.skip = [held[0][0], *self.areas]
        return _Model(shapes, held, loads, self.c, 1000, np.zeros(3), side=t)

    def seat_moves(self, model: _Model, u: np.ndarray) -> list[np.ndarray]:
        out = []
        for a in self.areas:
            where = a.inside(model.xyz, 0.51 * model.h)
            out.append(u.reshape(-1, 3)[where].mean(axis=0))
        return out

    def worth(self, model: _Model, u: np.ndarray) -> list[tuple[float, str, int, int]]:
        """Energy that a rib would take on each line of each outside face, from the strain along the line."""
        t = self.t
        key = {tuple(k): i for i, k in enumerate(np.round(model.xyz / t).astype(int))}
        v = u.reshape(-1, 3)
        out = []
        for wall, (axis, end) in _WALLS.items():
            if wall == self.base:
                continue
            face = 0 if end == 0 else self.n[axis] + 2
            for along in (i for i in range(3) if i != axis):
                across = next(i for i in range(3) if i not in (axis, along))
                long, wide = self.n[along] + 2, self.n[across] + 2
                for place in range(wide):
                    total = 0.0
                    for j in range(long):
                        ends = []
                        for step in (j, j + 1):
                            k = [0, 0, 0]
                            k[axis], k[along], k[across] = face, step, place
                            ends.append(key.get(tuple(k)))
                        if None not in ends:
                            total += ((v[ends[1]][along] - v[ends[0]][along]) / t) ** 2
                    out.append((total / long, wall, along, place))
        out.sort(reverse=True)
        return out


@op(
    "housing_ribs",
    (
        *(
            "inside",
            "seats",
            "base",
            "deflection_max",
            "wall_min",
            "wall_max",
            "rib_height",
            "ribs_max",
            "load_type",
            "safety",
        ),
        *("creep", "density", *_KEYS),
    ),
)
def _housing(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    start = time.perf_counter()
    example = (
        '{"inside": [[80,"mm"],[80,"mm"],[80,"mm"]], "base": "z-", "material": "PETG", '
        '"seats": [{"wall": "y-", "at": [[40,"mm"],[40,"mm"]], '
        '"d": [28,"mm"], "force": [400,0,0]}, {"wall": "y+", "at": [[40,"mm"],[40,"mm"]], "d": [28,"mm"], "force": [-100,0,0]}]}'
    )
    raw = p.get("inside")
    if not isinstance(raw, list) or len(raw) != 3:
        raise _bad("params.inside: three lengths, the free room of the housing.", example)
    inside = [need({"inside": x}, "inside", "length") for x in raw]
    base = choice(p, "base", tuple(_WALLS), "z-")
    listed = p.get("seats")
    if not isinstance(listed, list) or not 1 <= len(listed) <= 8:
        raise _bad("params.seats: 1 to 8 of {wall, at [u, v], d, force [x, y, z]}.", example)
    seats: list[dict[str, Any]] = []
    for s in listed:
        if not isinstance(s, dict) or s.get("wall") not in _WALLS or s["wall"] == base:
            raise _bad(f"params.seats: wall is one of {', '.join(_WALLS)}, not the base.", example)
        at, force = s.get("at"), s.get("force")
        if (
            not isinstance(at, list)
            or len(at) != 2
            or not isinstance(force, list)
            or len(force) != 3
        ):
            raise _bad(
                "params.seats: at has the two places from the inside corner, in the order x y z; force has three "
                "values.",
                example,
            )
        axis = _WALLS[s["wall"]][0]
        place = [need({"at": v}, "at", "length") for v in at]
        d = need(s, "d", "length")
        room = [inside[i] for i in range(3) if i != axis]
        if any(v - d / 2 < 0 or v + d / 2 > r for v, r in zip(place, room, strict=True)):
            raise _bad("params.seats: a seat leaves its wall.", example)
        seats.append(
            {
                "wall": s["wall"],
                "at": place,
                "d": d,
                "force": [need({"force": f}, "force", "force", positive=False) for f in force],
            }
        )
    if not any(any(s["force"]) for s in seats):
        raise _bad("params.seats: at least one force is not zero.", example)
    stock, c, allowed, grow = _material(p, ctx)
    limit = _opt(p, "deflection_max", "length", 1e-4)
    low, high = _opt(p, "wall_min", "length", 3e-3), _opt(p, "wall_max", "length", 8e-3)
    if not 1e-3 <= low <= high <= min(inside) / 5 or max(inside) / low > 70:
        raise _bad(
            "params: wall_min below wall_max, at most a fifth of the room, and not below a seventieth of the "
            "longest side."
        )
    tall = _opt(p, "rib_height", "length", 0.0)
    most = _count(p, "ribs_max", 12) if p.get("ribs_max") is not None else 12
    density = number(p, "density", "density", 1270.0)

    def check(h: _Housing) -> tuple[bool, float, float, _Model, np.ndarray, list[np.ndarray]]:
        boss = max(1, round(8e-3 / h.t))
        model = h.model(boss)
        u = solve(model)
        moves = h.seat_moves(model, u)
        far = max(float(np.linalg.norm(x)) for x in moves) * grow
        stress = _peak(model, u, h.skip)
        return far <= limit and stress <= allowed, far, stress, model, u, moves

    def late(t: float) -> bool:
        return time.perf_counter() - start + clock * (thick / t) ** 3 > _BUDGET_S

    steps = [low + 5e-4 * i for i in range(round((high - low) / 5e-4) + 1)]
    clock, thick = 0.0, high
    tried = 0

    def run(h: _Housing) -> tuple[bool, float, float, _Model, np.ndarray, list[np.ndarray]]:
        nonlocal clock, thick, tried
        begin = time.perf_counter()
        out = check(h)
        clock, thick = time.perf_counter() - begin, h.t
        tried += 1
        return out

    # the thinnest flat wall by halving, from the thick side, which is the fast one
    plain: tuple[float, float, float, float, _Housing, list[np.ndarray]] | None = None
    first, last = 0, len(steps) - 1
    place = last
    complete = True
    while first <= last:
        if tried and late(steps[place]):
            complete = False
            break
        h = _Housing(inside, steps[place], seats, base, c)
        fine, far, stress, model, _, moves = run(h)
        if fine:
            plain = (model.volume, steps[place], far, stress, h, moves)
            last = place - 1
        elif plain is None:
            break
        else:
            first = place + 1
        place = (first + last) // 2
    # ribs on thinner walls, two at a time, as long as the housing stays lighter than the best one
    best = plain
    top = steps.index(plain[1]) if plain is not None else len(steps)
    for t in reversed(steps[:top]):
        h = _Housing(inside, t, seats, base, c)
        rise = max(2, round((tall or 3 * t) / t))
        good = False
        while True:
            if late(t):
                complete = False
                break
            fine, far, stress, model, u, moves = run(h)
            if best is not None and model.volume >= best[0]:
                break
            if fine:
                best, good = (model.volume, t, far, stress, h, moves), True
                break
            added = 0
            for _, wall, along, line in h.worth(model, u):
                near = any(w == wall and a == along and abs(k - line) < 3 for w, a, k, _ in h.ribs)
                if not near and added < 2 and len(h.ribs) < most:
                    h.ribs.append((wall, along, line, rise))
                    added += 1
            if not added:
                break
        if not complete or (not good and best is not plain):
            break
    if best is None:
        raise _bad(
            "No housing within wall_max holds these loads: larger wall_max, stronger plastic, larger deflection_max."
        )
    volume, t, far, stress, h, moves = best
    ribs = []
    for wall, along, line, rise in h.ribs:
        axis = _WALLS[wall][0]
        across = next(i for i in range(3) if i not in (axis, along))
        ribs.append(
            {
                "wall": wall,
                "along": "xyz"[along],
                "at_" + "xyz"[across]: (line - 0.5) * t,
                "height": rise * t,
                "thickness": t,
            }
        )
    out: dict[str, Any] = {
        "wall": t,
        "ribs": ribs,
        "mass": volume * density,
        "tried": tried,
        "seat_moves": [float(np.linalg.norm(m)) * grow for m in moves],
        "deflection": far,
        "stress": stress,
        "safety": allowed / stress if stress else math.inf,
        "ok": True,
    }
    words = [
        f"housing of {fmt_sig(t * 1e3)} mm in {stock.name} with {len(ribs)} ribs outside"
        + (f", {fmt_sig(ribs[0]['height'] * 1e3)} mm high" if ribs else "")
        + f": {fmt_sig(out['mass'] * 1e3, 3)} g, the seats move {fmt_sig(far * 1e3, 3)} mm (limit {fmt_sig(limit * 1e3, 3)}), "
        f"{fmt_sig(stress / 1e6, 3)} MPa of {fmt_sig(allowed / 1e6, 3)} allowed"
    ]
    if plain is not None:
        out["plain_wall"], out["plain_mass"] = plain[1], plain[0] * density
        out["saved"] = 1 - out["mass"] / out["plain_mass"]
        if ribs:
            words.append(
                f"without ribs {fmt_sig(plain[1] * 1e3)} mm and {fmt_sig(out['plain_mass'] * 1e3, 3)} g: "
                f"{fmt_sig(100 * out['saved'], 2)} % saved"
            )
        else:
            words.append(
                "ribs do not make it lighter: the thinnest wall is enough"
                if plain[1] <= low + 1e-9
                else "ribs do not make it lighter"
            )
    for i, s in enumerate(seats):
        for j in range(i):
            if seats[j]["wall"][0] == s["wall"][0]:
                axis = _WALLS[s["wall"]][0]
                tilt = (moves[i] - moves[j]) * grow
                tilt[axis] = 0
                out["shaft_tilt_deg"] = math.degrees(float(np.linalg.norm(tilt)) / h.outer[axis])
    if not complete:
        ctx.warn(
            "Time was over before every plan was tried: a lighter housing may exist. Larger wall_min makes the "
            "search shorter."
        )
    _set(
        ctx,
        out,
        {
            "wall deflection plain_wall": "m",
            "seat_moves": "m",
            "mass plain_mass": "kg",
            "stress": "Pa",
            "shaft_tilt_deg": "deg",
        },
    )
    ctx.formula = "bricks as large as the wall; ribs two at a time where the outside stretches most: the lightest that holds"
    ctx.formatted = sentence(words)
    ctx.warn(
        "The box counts as closed and glued: a cover on few screws is softer, so let the joint run in the "
        "plane of the shafts with a screw beside "
        "each seat. Base held all over. Places of the ribs from the inside corner; stop them at the seats "
        "and round their feet. Bosses 8 mm long are "
        "counted in the mass. Sustained load: a quarter of the strength, twice the movement for creep, "
        "typical. Printed: no wall below 4 lines."
    )
    return out
