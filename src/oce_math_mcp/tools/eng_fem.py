"""eng_calc: finite elements of a solid part made of simple shapes (D196), for brackets, bearing housings and supports.

Linear elasticity on a grid of equal cubes. Each cube is the 8-node brick with the incompatible modes of Wilson and
Taylor, so that a few cubes in the thickness already bend well. Cubes
cut by a surface count for their filled share. A printed part is
stiffer and stronger in the layers than across them: transversely isotropic material with the layers in the plane x y. The linear
system is solved by factors when the part is thin, by conjugate gradients when
it is a block; the same part on a coarser grid gives an estimate of the error.
"""

from __future__ import annotations

import math
import time
from typing import Any

import numpy as np
import scipy.sparse as sp
from scipy.linalg import solve_triangular

from ..envelope import Ctx
from ..errors import ToolError
from .common import yes_no
from .eng_base import choice, fmt_sig, need
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _opt

_LEAST, _MOST = 400, 24_000  # cubes
_BUDGET_S = 6.5
_AXES = {"x": 0, "y": 1, "z": 2}
_CORNERS = np.array([[i, j, k] for k in (0, 1) for j in (0, 1) for i in (0, 1)], float)
_SHAPE = (
    '{"shape": "box", "at": [0, 0, 0], "size": [0.06, 0.04, 0.008]} or {"shape": "cylinder", "at": [0.03, 0.02, 0], "axis": "z", '
    '"d": 0.022, "length": 0.008, "cut": true}'
)


# ------------------------------------------------------------------ one brick


def _stiffness(c: np.ndarray, h: float) -> tuple[np.ndarray, np.ndarray]:
    """Stiffness (24 x 24) of a cube of side h and the matrix that gives the stress at its 8 corners from the displacements."""
    s = 2 * _CORNERS - 1
    g = 1 / math.sqrt(3)

    def strain(r: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        dn = np.empty((8, 3))
        for a in range(3):
            b, d = (a + 1) % 3, (a + 2) % 3
            dn[:, a] = s[:, a] * (1 + s[:, b] * r[b]) * (1 + s[:, d] * r[d]) / 8 * 2 / h
        modes = np.diag(-2 * r) * 2 / h  # derivatives of 1 - r^2

        def matrix(d_: np.ndarray) -> np.ndarray:
            m = np.zeros((6, 3 * len(d_)))
            m[0, 0::3] = d_[:, 0]
            m[1, 1::3] = d_[:, 1]
            m[2, 2::3] = d_[:, 2]
            m[3, 0::3], m[3, 1::3] = d_[:, 1], d_[:, 0]
            m[4, 1::3], m[4, 2::3] = d_[:, 2], d_[:, 1]
            m[5, 0::3], m[5, 2::3] = d_[:, 2], d_[:, 0]
            return m

        return matrix(dn), matrix(modes)

    kuu, kua, kaa = np.zeros((24, 24)), np.zeros((24, 9)), np.zeros((9, 9))
    w = (h / 2) ** 3
    for r in s * g:
        b, m = strain(r)
        kuu += b.T @ c @ b * w
        kua += b.T @ c @ m * w
        kaa += m.T @ c @ m * w
    back = -np.linalg.solve(kaa, kua.T)
    k = kuu + kua @ back
    # stress at the Gauss points, carried to the corners
    at = np.array([c @ (b + m @ back) for b, m in (strain(r) for r in s * g)])
    grow = np.array([[np.prod((1 + math.sqrt(3) * p * q) / 2) for q in s] for p in s])
    corners = np.einsum("pq,qij->pij", grow, at)
    return (k + k.T) / 2, corners


def _elastic(e: float, nu: float, ez: float, gz: float) -> np.ndarray:
    """Elastic matrix, order xx yy zz xy yz xz; the layers are in x y. The Poisson ratio nu_zx is nu Ez/E."""
    f = np.zeros((6, 6))
    f[0, 0] = f[1, 1] = 1 / e
    f[2, 2] = 1 / ez
    f[0, 1] = f[1, 0] = -nu / e
    f[0, 2] = f[2, 0] = f[1, 2] = f[2, 1] = -nu / e
    f[3, 3] = 2 * (1 + nu) / e
    f[4, 4] = f[5, 5] = 1 / gz
    return np.linalg.inv(f)


# ------------------------------------------------------------------ shapes


def _vector(p: dict[str, Any], key: str, kind: str, example: str = _SHAPE) -> np.ndarray:
    raw = p.get(key)
    if not isinstance(raw, list) or len(raw) != 3:
        raise _bad(f"{key}: three values [x, y, z].", example)
    return np.array([need({key: v}, key, kind, positive=False) for v in raw])


class _Shape:
    """A box or a cylinder: who is inside, and its bounds."""

    def __init__(self, raw: Any, what: str) -> None:
        keys = {"shape", "at", "size", "axis", "d", "length", "cut"}
        if not isinstance(raw, dict) or set(raw) - keys:
            raise _bad(f"{what}: an object with {', '.join(sorted(keys))}.", _SHAPE)
        self.kind = choice(raw, "shape", ("box", "cylinder"), "box")
        self.cut = yes_no(raw, "cut", where=what)
        self.at = _vector(raw, "at", "length")
        if self.kind == "box":
            if raw.get("d") is not None or raw.get("length") is not None:
                raise _bad(f"{what}: a box has at and size.", _SHAPE)
            self.size = _vector(raw, "size", "length")
            if np.any(self.size < 0):
                raise _bad(f"{what}: size is not negative.", _SHAPE)
            self.low, self.high = self.at, self.at + self.size
        else:
            if raw.get("size") is not None:
                raise _bad(f"{what}: a cylinder has at, axis, d and length.", _SHAPE)
            self.axis = _AXES[choice(raw, "axis", ("x", "y", "z"), "z")]
            self.r, self.length = need(raw, "d", "length") / 2, need(raw, "length", "length")
            reach = np.full(3, self.r)
            reach[self.axis] = 0
            self.low, self.high = self.at - reach, self.at + reach
            self.high = self.high.copy()
            self.high[self.axis] += self.length

    def inside(self, x: np.ndarray, skin: float = 0.0) -> np.ndarray:
        if self.kind == "box":
            return np.all((x >= self.low - skin) & (x <= self.high + skin), axis=-1)
        d = x - self.at
        along = d[..., self.axis]
        other = [a for a in range(3) if a != self.axis]
        r2 = d[..., other[0]] ** 2 + d[..., other[1]] ** 2
        return (r2 <= (self.r + skin) ** 2) & (along >= -skin) & (along <= self.length + skin)


def _list(p: dict[str, Any], key: str, most: int) -> list[Any]:
    raw = p.get(key)
    if not isinstance(raw, list) or not 1 <= len(raw) <= most:
        raise _bad(f"params.{key}: a list of 1 to {most} objects.", _SHAPE)
    return raw


# ------------------------------------------------------------------ the grid


class _Model:
    def __init__(
        self,
        shapes: list[_Shape],
        fixed: list[tuple[_Shape, tuple[int, ...]]],
        loads: list[tuple[_Shape, np.ndarray]],
        c: np.ndarray,
        cubes: int,
        weight: np.ndarray,
        side: float | None = None,
    ) -> None:
        solid = [s for s in shapes if not s.cut]
        low, high = np.min([s.low for s in solid], axis=0), np.max([s.high for s in solid], axis=0)
        span = high - low
        # side of the cubes: the filled ones are about `cubes`, and the thinnest direction has whole cubes
        h = (np.prod(span) / cubes) ** (1 / 3)
        for _ in range(4 if side is None else 0):
            n = np.maximum(1, np.ceil(span / h - 1e-9)).astype(int)
            share_ = self._fill(shapes, low, h, np.minimum(n, 400), 2)
            h *= (max(np.count_nonzero(share_ > 0.05), 1) / cubes) ** (1 / 3)
        if side is None:
            # whole cubes in the thinnest box, if it takes few more of them; otherwise in the thinnest direction of the part
            wall = min(
                (float(np.min(s.high - s.low)) for s in solid if s.kind == "box"), default=0.0
            )
            whole = math.floor(wall / h + 0.1)
            few = h <= 1.2 * wall or (
                cubes > _LEAST and cubes * (h / max(wall, 1e-9)) ** 3 <= 10_000
            )
            if wall > 0 and (whole >= 1 or few):
                h = wall / max(1, whole)
            else:
                thin = float(np.min(span))
                h = thin / max(1, round(thin / h))
        else:  # the faces of the shapes lie on the grid, so that one cube is a whole wall
            h = side
        n = np.maximum(1, np.round(np.ceil(span / h - 0.02))).astype(int)
        if np.prod(n) > 4_000_000:
            raise _bad("The part is too thin for its size: compute a piece of it.")
        self.h, self.n, self.low = h, n, low
        fill = self._fill(shapes, low, h, n, 3)
        self.cells = np.argwhere(fill > 0.15)
        if len(self.cells) < 8:
            raise _bad("Nothing solid is left: check at, size and cut.")
        self.rho = fill[tuple(self.cells.T)]
        m = n + 1
        corner = self.cells[:, None, :] + _CORNERS[None].astype(int)
        ids = corner[..., 0] + m[0] * (corner[..., 1] + m[1] * corner[..., 2])
        nodes, local = np.unique(ids, return_inverse=True)
        self.link = local.reshape(-1, 8)
        self.xyz = low + h * np.stack(
            [nodes % m[0], nodes // m[0] % m[1], nodes // (m[0] * m[1])], axis=1
        )
        k, self.corner_stress = _stiffness(c, h)
        dof = (3 * self.link[:, :, None] + np.arange(3)).reshape(-1, 24)
        self.dof = dof
        size = 3 * len(nodes)
        self.brick = k
        self.f = np.zeros(size)
        self.volume = float(self.rho.sum()) * h**3
        if np.any(weight):
            each = np.repeat(self.rho * h**3 / 8, 8)
            for a in range(3):
                np.add.at(self.f, 3 * self.link.ravel() + a, each * weight[a])
        for i, (s, force) in enumerate(loads, 1):
            where = self._near(s)
            if not where.any():
                raise _bad(
                    f"params.loads {i}: no material there. at and size are in the same axes as the shapes."
                )
            # the share of each node is the material around it, so that the force acts in the middle of the area
            around = np.zeros(len(nodes))
            np.add.at(around, self.link.ravel(), np.repeat(self.rho, 8))
            part = np.where(where, around, 0.0)
            part /= part.sum()
            for a in range(3):
                self.f[a::3] += part * force[a]
        held = np.zeros(size, bool)
        for i, (s, axes) in enumerate(fixed, 1):
            where = self._near(s)
            if not where.any():
                raise _bad(
                    f"params.fixed {i}: no material there. at and size are in the same axes as the shapes."
                )
            for a in axes:
                held[3 * np.flatnonzero(where) + a] = True
        self.free = ~held

    @staticmethod
    def _fill(
        shapes: list[_Shape], low: np.ndarray, h: float, n: np.ndarray, parts: int
    ) -> np.ndarray:
        """Share of every cube that is solid, from parts^3 points."""
        t = (np.arange(parts) + 0.5) / parts
        out = np.zeros(tuple(n))
        grid = [low[a] + h * np.arange(n[a]) for a in range(3)]
        for i in t:
            for j in t:
                for k in t:
                    x = np.stack(
                        np.meshgrid(
                            grid[0] + i * h, grid[1] + j * h, grid[2] + k * h, indexing="ij"
                        ),
                        axis=-1,
                    )
                    state = np.zeros(tuple(n), bool)
                    for s in shapes:
                        state = state & ~s.inside(x) if s.cut else state | s.inside(x)
                    out += state
        return out / parts**3

    def _near(self, s: _Shape) -> np.ndarray:
        return s.inside(self.xyz, 0.51 * self.h)

    def solve(self, until: float) -> np.ndarray:
        """Conjugate gradients, diagonal preconditioner; the matrix is never assembled, only the brick is stored."""
        b = np.where(self.free, self.f, 0.0)
        index, size, rho = self.dof.ravel(), len(b), self.rho[:, None]
        spread = (rho * np.diag(self.brick)).ravel()
        diagonal = np.bincount(index, weights=spread, minlength=size)
        u, r = np.zeros(size), b.copy()
        z = r / diagonal
        d, rz = z.copy(), float(r @ z)
        goal = 1e-7 * math.sqrt(float(b @ b))
        for step in range(20_000):
            q = np.bincount(
                index, weights=((d[self.dof] @ self.brick) * rho).ravel(), minlength=size
            )
            q[~self.free] = 0.0
            bend = float(d @ q)
            if bend <= 0:
                break
            alpha = rz / bend
            u += alpha * d
            r -= alpha * q
            if step % 10 == 0:
                if math.sqrt(float(r @ r)) <= goal:
                    break
                if time.perf_counter() > until:
                    raise ToolError("TIMEOUT", "Too slow on this grid.")
            z = r / diagonal
            new = float(r @ z)
            d = z + new / rz * d
            rz = new
        if not np.all(np.isfinite(u)) or np.max(np.abs(u)) > 10 * np.max(self.n) * self.h:
            raise _bad(
                "The part is not held: it moves as a whole. Fix areas that stop it in x, y and z and against turning."
            )
        return u

    def stress(self, u: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Stress at the nodes, the mean of the cubes around weighted with their material, and which nodes have one."""
        at = np.einsum("pij,ej->epi", self.corner_stress, u[self.dof])
        total, weight = np.zeros((len(self.xyz), 6)), np.zeros(len(self.xyz))
        full = np.where(self.rho > 0.5, self.rho, 0.0)
        for i in range(6):
            np.add.at(total[:, i], self.link.ravel(), (at[:, :, i] * full[:, None]).ravel())
        np.add.at(weight, self.link.ravel(), np.repeat(full, 8))
        good = weight > 0
        total[good] /= weight[good][:, None]
        return total, good


def _grid(model: _Model) -> np.ndarray:
    return np.round((model.xyz - model.low) / model.h).astype(int)


def _tree(at: np.ndarray) -> list[tuple[np.ndarray, list[int]]]:
    """Nested dissection: a plane across the longest side comes after its two halves. Groups of nodes with their children."""
    groups: list[tuple[np.ndarray, list[int]]] = []

    def cut(part: np.ndarray) -> int:
        span = np.ptp(at[part], axis=0)
        axis = int(np.argmax(span))
        kids: list[int] = []
        if len(part) > 40 and span[axis] >= 2:
            x = at[part, axis]
            # the emptiest plane with at least a fifth of the nodes on each side: never along a whole wall
            many = np.bincount(x - x.min())
            before = np.cumsum(many) - many
            after = len(part) - before - many
            even = np.minimum(before, after)
            even[[0, -1]] = -1
            fair = even >= 0.2 * len(part)
            mid = int(
                np.argmin(np.where(fair, many, len(part) + 1)) if fair.any() else np.argmax(even)
            ) + int(x.min())
            kids = [cut(side) for side in (part[x < mid], part[x > mid]) if len(side)]
            part = part[x == mid]
        groups.append((part, kids))
        return len(groups) - 1

    cut(np.arange(len(at)))
    return groups


def solve(model: _Model, tree: list[tuple[np.ndarray, list[int]]] | None = None) -> np.ndarray:
    """Displacements by Cholesky factors in dense blocks (multifrontal), in the order of the nested dissection."""
    size = len(model.f)
    rows = np.repeat(model.dof, 24, axis=1).ravel()
    cols = np.tile(model.dof, (1, 24)).ravel()
    data = (model.rho[:, None, None] * model.brick[None]).ravel()
    k = sp.csr_matrix((data, (rows, cols)), shape=(size, size))
    groups = tree if tree is not None else _tree(_grid(model))
    own: list[np.ndarray] = []
    for nodes, _ in groups:
        dofs = (3 * nodes[:, None] + np.arange(3)).ravel()
        dofs = dofs[model.free[dofs]]
        own.append(dofs)
    back = np.concatenate(own)
    k = k[back][:, back].tocsr()
    rhs = model.f[back].copy()
    left: dict[int, tuple[np.ndarray, np.ndarray]] = {}
    factors: list[tuple[int, int, np.ndarray, np.ndarray, np.ndarray]] = []
    start = 0
    for i, (_, kids) in enumerate(groups):
        n = len(own[i])
        end = start + n
        block = k[start:end].tocoo()
        later = block.col >= start
        r, c, v = block.row[later], block.col[later], block.data[later]
        beyond = [c[c >= end], *(left[j][0][left[j][0] >= end] for j in kids)]
        edge = np.unique(np.concatenate(beyond))
        index = np.concatenate([np.arange(start, end), edge])
        front = np.zeros((len(index), len(index)))
        spot = np.searchsorted(index, c)
        front[spot, r] = v
        for j in kids:
            at, update = left.pop(j)
            where = np.searchsorted(index, at)
            front[np.ix_(where, where)] += update
        try:
            low = np.linalg.cholesky(front[:n, :n]) if n else np.zeros((0, 0))
        except np.linalg.LinAlgError as exc:
            raise _bad("The part is not held: it moves as a whole.") from exc
        side = (
            solve_triangular(low, front[n:, :n].T, lower=True, check_finite=False).T
            if n and len(edge)
            else np.zeros((len(edge), n))
        )
        left[i] = (edge, front[n:, n:] - side @ side.T)
        if n:
            rhs[start:end] = solve_triangular(low, rhs[start:end], lower=True, check_finite=False)
            rhs[edge] -= side @ rhs[start:end]
        factors.append((start, end, low, side, edge))
        start = end
    for start, end, low, side, edge in reversed(factors):
        if end > start:
            rhs[start:end] = solve_triangular(
                low.T, rhs[start:end] - side.T @ rhs[edge], lower=False, check_finite=False
            )
    u = np.zeros(size)
    u[back] = rhs
    if not np.all(np.isfinite(u)) or np.max(np.abs(u)) > 10 * np.max(model.n) * model.h:
        raise _bad("The part is not held: it moves as a whole.")
    return u


def _displacements(model: _Model, until: float) -> np.ndarray:
    """Thin parts: factors, fast and sure; the conjugate gradients need thousands of steps there. Blocks: the other way round."""
    tree = _tree(_grid(model))
    if max(len(nodes) for nodes, _ in tree) <= 500:
        return solve(model, tree)
    return model.solve(until)


def _mises(s: np.ndarray) -> np.ndarray:
    return np.sqrt(
        0.5 * ((s[:, 0] - s[:, 1]) ** 2 + (s[:, 1] - s[:, 2]) ** 2 + (s[:, 2] - s[:, 0]) ** 2)
        + 3 * (s[:, 3] ** 2 + s[:, 4] ** 2 + s[:, 5] ** 2)
    )


@op(
    "solid_fem",
    (
        "shapes",
        "fixed",
        "loads",
        "E",
        "nu",
        "E_z",
        "strength",
        "strength_z",
        "density",
        "gravity",
        "detail",
        "safety",
        "deflection_max",
        "fill",
    ),
)
def _solid(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    start = time.perf_counter()
    shapes = [_Shape(s, f"params.shapes {i}") for i, s in enumerate(_list(p, "shapes", 40), 1)]
    if shapes[0].cut:
        raise _bad("params.shapes: the first one is solid; the cuts come after.", _SHAPE)
    fixed: list[tuple[_Shape, tuple[int, ...]]] = []
    for i, raw in enumerate(_list(p, "fixed", 20), 1):
        raw = dict(raw) if isinstance(raw, dict) else {}
        axes = raw.pop("axes", "xyz")
        if not isinstance(axes, str) or not axes or set(axes) - set("xyz"):
            raise _bad(
                f"params.fixed {i}: axes is a text with the blocked directions, as xyz or z."
            )
        fixed.append((_Shape(raw, f"params.fixed {i}"), tuple(_AXES[a] for a in sorted(set(axes)))))
    loads: list[tuple[_Shape, np.ndarray]] = []
    for i, raw in enumerate(_list(p, "loads", 20) if p.get("loads") is not None else [], 1):
        raw = dict(raw) if isinstance(raw, dict) else {}
        force = _vector(
            {"force": raw.pop("force", None)}, "force", "force", '{"force": [0, 0, -100]}'
        )
        loads.append((_Shape(raw, f"params.loads {i}"), force))
    density = _opt(p, "density", "density", 0.0)
    weight = np.zeros(3)
    if p.get("gravity") is not None:
        if not density:
            raise _bad("params.gravity needs density.")
        weight[_AXES[choice(p, "gravity", ("x", "y", "z"))]] = -9.80665 * density
    if not loads and not np.any(weight):
        raise _bad(
            "Give loads, or density with gravity.",
            '{"loads": [{"at": [0.05, 0, 0], "size": [0.01, 0.04, 0.008], "force": [0, 0, -100]}]}',
        )
    solid = share(p, "fill", 1.0)  # stiffness of an infill, Gibson and Ashby
    e, nu = need(p, "E", "pressure") * solid**2, number(p, "nu", None, 0.35)
    ez = number(p, "E_z", "pressure", need(p, "E", "pressure")) * solid**2
    if not 0.1 * e <= ez <= 10 * e:
        raise _bad("params.E_z, across the layers, is near E: 0.5 to 1 times for prints.")
    if nu >= 0.49 or nu * nu * ez / e >= (1 - nu) / 2:
        raise _bad("params.nu: 0.3 for metals, 0.35 to 0.4 for plastics, below 0.49.")
    c = _elastic(e, nu, ez, ez / (2 * (1 + nu)))
    cubes = {"low": 3000, "medium": 9000, "high": 20_000}[
        choice(p, "detail", ("low", "medium", "high"), "medium")
    ]
    until = start + _BUDGET_S
    runs: list[tuple[_Model, np.ndarray, np.ndarray, np.ndarray]] = []
    for count in (_LEAST, max(_LEAST, cubes // 4), min(cubes, _MOST)):
        try:
            model = _Model(shapes, fixed, loads, c, count, weight)
            if runs and abs(runs[-1][0].h - model.h) < 1e-9 * model.h:
                continue  # the same grid again says nothing about the error
            u = _displacements(model, until)
        except ToolError as exc:
            if exc.code == "TIMEOUT" and runs:
                ctx.warn("The finer grid took too long: the result is that of a coarser one.")
                break
            raise
        runs.append((model, u, *model.stress(u)))
    model, u, s, good = runs[-1]
    move = np.linalg.norm(u.reshape(-1, 3), axis=1)
    # the cubes at the supports and under the forces have stresses that grow with the grid: they are reported apart
    apart = np.zeros(len(model.xyz), bool)
    # a plane of symmetry (one direction blocked) is not a support: its stress is real
    clamps = [shape for shape, axes in fixed if len(axes) == 3] + [shape for shape, _ in loads]
    for shape in clamps:
        apart |= shape.inside(model.xyz, 1.6 * model.h)
    mises = np.where(good, _mises(s), 0.0)
    peel = np.where(good, s[:, 2], 0.0)
    body = np.where(apart, 0.0, mises)
    top = int(np.argmax(body)) if np.any(body > 0) else int(np.argmax(mises))
    worst = float(body[top] if np.any(body > 0) else mises[top])
    layer = float(np.max(np.where(apart, 0.0, peel), initial=0.0))
    far = int(np.argmax(move))
    out: dict[str, Any] = {
        "max_stress": worst,
        "max_stress_at": [round(float(x), 6) for x in model.xyz[top]],
        "max_stress_supports": float(np.max(mises)),
        "max_layer_tension": max(layer, 0.0),
        "max_displacement": float(move[far]),
        "displacement_at": [round(float(x), 6) for x in model.xyz[far]],
        "displacement": [float(x) for x in u.reshape(-1, 3)[far]],
        "volume": model.volume,
        "cubes": len(model.cells),
        "cube_side": model.h,
    }
    if loads:
        total = np.sum([f for _, f in loads], axis=0)
        norm = float(np.linalg.norm(total))
        if norm > 0:
            out["stiffness"] = norm / float(move[far])
    if density:
        out["mass"] = density * model.volume * solid
    words = [
        f"largest stress {fmt_sig(worst / 1e6, 4)} MPa at "
        f"({', '.join(fmt_sig(x * 1e3, 4) for x in out['max_stress_at'])}) mm, "
        f"{fmt_sig(out['max_layer_tension'] / 1e6, 3)} MPa pulling the layers apart",
        f"it moves {fmt_sig(out['max_displacement'] * 1e3, 4)} mm",
    ]
    if len(runs) > 1:
        old, ou, os_, og = runs[-2]
        before = float(np.max(np.linalg.norm(ou.reshape(-1, 3), axis=1)))
        # first order on the stress, second on the displacement
        out["displacement_error"] = abs(out["max_displacement"] - before) / out["max_displacement"]
        skip = np.zeros(len(old.xyz), bool)
        for shape in clamps:
            skip |= shape.inside(old.xyz, 1.6 * old.h)
        coarse = float(np.max(np.where(og & ~skip, _mises(os_), 0.0)))
        out["stress_error"] = abs(worst - coarse) / worst if worst else 0.0
        words.append(
            f"a coarser grid changes the stress by {fmt_sig(100 * out['stress_error'], 2)} % and the movement by "
            f"{fmt_sig(100 * out['displacement_error'], 2)} %"
        )
        if out["stress_error"] > 0.25:
            ctx.warn(
                "The stress still changes with the grid: a sharp corner or too few cubes. Round the corner (add a "
                "cylinder) or detail high."
            )
    thin = min(float(np.min(x.high - x.low)) for x in shapes if not x.cut)
    if thin < 2.5 * model.h:
        ctx.warn(
            f"The thinnest shape has {fmt_sig(thin / model.h, 2)} cubes in its thickness: detail high, or compute "
            "a smaller piece."
        )
    limit = number(p, "safety", None, 2.0)
    fine = []
    if p.get("strength") is not None:
        out["safety"] = need(p, "strength", "pressure") * solid**1.5 / worst if worst else math.inf
        fine.append(out["safety"] >= limit)
    if p.get("strength_z") is not None and layer > 0:
        out["safety_layers"] = need(p, "strength_z", "pressure") * solid**1.5 / layer
        fine.append(out["safety_layers"] >= limit)
    if p.get("deflection_max") is not None:
        fine.append(out["max_displacement"] <= need(p, "deflection_max", "length"))
    if fine:
        out["ok"] = all(fine)
        least = min([out[k] for k in ("safety", "safety_layers") if k in out], default=None)
        words.append(
            (f"safety {fmt_sig(least, 3)}: " if least is not None else "")
            + ("good" if out["ok"] else "NOT enough")
        )
    _set(
        ctx,
        out,
        {
            "max_stress max_stress_supports max_layer_tension": "Pa",
            "max_displacement cube_side": "m",
            "max_stress_at displacement_at displacement": "m",
            "volume": "m3",
            "stiffness": "N/m",
            "mass": "kg",
        },
    )
    ctx.formula = "K u = f, 8-node bricks with incompatible modes on a grid of cubes; von Mises stress at the nodes"
    ctx.formatted = sentence(words)
    ctx.warn(
        "Small displacements, elastic material, short-time load: for a load that stays use a quarter of the "
        "strength, for one that "
        "repeats the fatigue of print_strength. max_stress leaves out the supports and the areas of the "
        "forces, where the model is "
        "sharper than reality (max_stress_supports). z is the direction of printing. Contact, screws and "
        "threads are other checks."
    )
    return out
