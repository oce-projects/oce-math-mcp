"""eng_calc: 2D and 3D rigid-jointed frames with the direct stiffness method (D126).

Members carry axial force, shear, bending moment and (in 3D) torsion; joints are rigid. Sources:
W. McGuire, R. H. Gallagher, R. D. Ziemian, Matrix Structural Analysis, 2nd ed. (2000): the 6 x 6
plane-frame and 12 x 12 space-frame member matrices in local axes, the rotation T and k = T^T k' T;
fixed-end forces of a uniform load (w L / 2, w L^2 / 12). Strain energy by Clapeyron: half the work
of the nodal and equivalent loads plus the energy of the fixed-end part, w^2 L^5 / (1440 E I) in
bending and w^2 L^3 / (24 E A) in tension. Wikipedia "Direct stiffness
method" for the assembly, as `truss` (D59).

Local axes: x from node i to node j. In 3D the local z axis lies in the plane of x and the
orientation vector (default global Z, global X for members along Z): y = v x x, z = x x y. A plane
frame in the global x-y plane therefore bends about local z with Iz, as in 2D.
Nodes and members are numbered from 1, as in textbooks.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import fmt_sig, only, op, qty, units_for
from .eng_truss import _node, _per_member, _rows  # pyright: ignore[reportPrivateUsage]

_KEYS = {
    "nodes", "members", "supports", "loads", "member_loads", "orientation",
    "E", "A", "I", "Iy", "Iz", "J", "G", "nu", "settlements", "dT", "alpha",
}  # fmt: skip
_UNITS = {
    "forces_unit": "N",
    "reactions": "N, N m",
    "end_forces": "N, N m",
    "axial": "N",
    "moment_max": "N*m",
    "moment_max_y": "N*m",
    "moment_max_z": "N*m",
    "torsion": "N*m",
    "displacements": "m, rad",
    "lengths": "m",
    "strain_energy": "J",
}


def _k2(e: float, a: float, i: float, length: float) -> np.ndarray:
    """Plane-frame member matrix in local axes, dofs (u, v, theta) at i then j."""
    ea, ei = e * a / length, e * i / length**3
    k = np.zeros((6, 6))
    k[np.ix_([0, 3], [0, 3])] = ea * np.array([[1, -1], [-1, 1]])
    lv = length
    b = ei * np.array(
        [
            [12, 6 * lv, -12, 6 * lv],
            [6 * lv, 4 * lv * lv, -6 * lv, 2 * lv * lv],
            [-12, -6 * lv, 12, -6 * lv],
            [6 * lv, 2 * lv * lv, -6 * lv, 4 * lv * lv],
        ]
    )
    k[np.ix_([1, 2, 4, 5], [1, 2, 4, 5])] = b
    return k


def _k3(e: float, g: float, a: float, iy: float, iz: float, j: float, length: float) -> np.ndarray:
    """Space-frame member matrix in local axes, dofs (u, v, w, rx, ry, rz) at i then j."""
    lv = length
    k = np.zeros((12, 12))
    k[np.ix_([0, 6], [0, 6])] = e * a / lv * np.array([[1, -1], [-1, 1]])
    k[np.ix_([3, 9], [3, 9])] = g * j / lv * np.array([[1, -1], [-1, 1]])
    bz = (
        e
        * iz
        / lv**3
        * np.array(
            [
                [12, 6 * lv, -12, 6 * lv],
                [6 * lv, 4 * lv * lv, -6 * lv, 2 * lv * lv],
                [-12, -6 * lv, 12, -6 * lv],
                [6 * lv, 2 * lv * lv, -6 * lv, 4 * lv * lv],
            ]
        )
    )
    k[np.ix_([1, 5, 7, 11], [1, 5, 7, 11])] = bz
    by = (
        e
        * iy
        / lv**3
        * np.array(
            [
                [12, -6 * lv, -12, -6 * lv],
                [-6 * lv, 4 * lv * lv, 6 * lv, 2 * lv * lv],
                [-12, 6 * lv, 12, 6 * lv],
                [-6 * lv, 2 * lv * lv, 6 * lv, 4 * lv * lv],
            ]
        )
    )
    k[np.ix_([2, 4, 8, 10], [2, 4, 8, 10])] = by
    return k


def _axes3(d: np.ndarray, v: np.ndarray | None, k: int) -> np.ndarray:
    x = d / np.linalg.norm(d)
    if v is None:
        v = (
            np.array([0.0, 0.0, 1.0])
            if np.linalg.norm(np.cross(x, [0, 0, 1])) > 1e-9
            else np.array([1.0, 0, 0])
        )
    y = np.cross(v, x)
    ny = float(np.linalg.norm(y))
    if ny < 1e-9 * float(np.linalg.norm(v)):
        raise ToolError(
            "INVALID_ARGUMENT",
            f"params.orientation, member {k}: the vector is parallel to the member; give one in its x-z plane.",
        )
    y /= ny
    return np.array([x, y, np.cross(x, y)])


def _max_abs_moment(m0: float, slope: float, w: float, length: float) -> float:
    """max |M(x)| on [0, L] of M(x) = m0 + slope x + w x^2 / 2."""
    cands = [0.0, length]
    if w != 0:
        xs = -slope / w
        if 0 < xs < length:
            cands.append(xs)
    return max(abs(m0 + slope * x + w * x * x / 2) for x in cands)


@op("frame", tuple(sorted(_KEYS)))
def _frame(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    only(p, "frame", _KEYS, field="operation")
    nodes = _rows(p.get("nodes"), "nodes", (2, 3), "[x, y] or [x, y, z] in m")
    if len(nodes) < 2:
        raise ToolError("INVALID_ARGUMENT", "params.nodes: at least 2 nodes.")
    dim = len(nodes[0])
    if any(len(r) != dim for r in nodes):
        raise ToolError("INVALID_ARGUMENT", "params.nodes: all nodes in 2D or all in 3D.")
    nd = 3 if dim == 2 else 6  # degrees of freedom per node
    n = len(nodes)
    members = _rows(p.get("members"), "members", (2,), "[node i, node j]")
    if not members:
        raise ToolError("INVALID_ARGUMENT", "params.members: at least one member.")
    m = len(members)
    pairs = [
        (_node(i, n, f"Member {k}"), _node(j, n, f"Member {k}"))
        for k, (i, j) in enumerate(members, 1)
    ]
    e_mod = _per_member(p, "E", "pressure", m)
    area = _per_member(p, "A", "area", m)
    inertia: list[float] = []
    iy: list[float] = []
    iz: list[float] = []
    jt: list[float] = []
    g_mod: list[float] = []
    if dim == 2:
        if p.get("I") is None:
            raise ToolError(
                "INVALID_ARGUMENT",
                "Missing params.I (second moment of area, m4), a plane frame needs it.",
            )
        inertia = _per_member(p, "I", "area_moment", m)
    else:
        for key in ("Iy", "Iz", "J"):
            if p.get(key) is None:
                raise ToolError(
                    "INVALID_ARGUMENT",
                    f"Missing params.{key} (m4): a space frame needs Iy, Iz and J.",
                )
        iy = _per_member(p, "Iy", "area_moment", m)
        iz = _per_member(p, "Iz", "area_moment", m)
        jt = _per_member(p, "J", "area_moment", m)
        if p.get("G") is not None:
            g_mod = _per_member(p, "G", "pressure", m)
        elif p.get("nu") is not None:
            nu = qty(p, "nu", None, positive=False)
            assert nu is not None
            if not -1 < nu < 0.5:
                raise ToolError(
                    "INVALID_ARGUMENT", "params.nu (Poisson's ratio) must be between -1 and 0.5."
                )
            g_mod = [e / (2 * (1 + nu)) for e in e_mod]
        else:
            raise ToolError(
                "INVALID_ARGUMENT", "A space frame needs params.G (shear modulus) or params.nu."
            )
    sup_names = (
        "fixed_x, fixed_y, fixed_rz"
        if dim == 2
        else "fixed_x, fixed_y, fixed_z, fixed_rx, fixed_ry, fixed_rz"
    )
    load_names = "Fx, Fy, Mz" if dim == 2 else "Fx, Fy, Fz, Mx, My, Mz"
    supports = _rows(p.get("supports"), "supports", (1 + nd,), f"[node, {sup_names}] with 1 or 0")
    loads = _rows(p.get("loads") or [], "loads", (1 + nd,), f"[node, {load_names}] in N and N m")
    wnames = "wx, wy" if dim == 2 else "wx, wy, wz"
    mloads = _rows(
        p.get("member_loads") or [],
        "member_loads",
        (1 + dim,),
        f"[member, {wnames}] in N/m, global axes",
    )
    orient: dict[int, np.ndarray] = {}
    if p.get("orientation") is not None:
        if dim == 2:
            raise ToolError(
                "INVALID_ARGUMENT", "params.orientation is only for space frames (3D nodes)."
            )
        for row in _rows(p.get("orientation"), "orientation", (4,), "[member, vx, vy, vz]"):
            mi = row[0]
            if not float(mi).is_integer() or not 1 <= mi <= m:
                raise ToolError(
                    "INVALID_ARGUMENT",
                    f"params.orientation: member {fmt_sig(mi, 6)} does not exist.",
                )
            orient[int(mi) - 1] = np.array(row[1:])
    coords = np.array(nodes, dtype=float)
    ndof = nd * n
    kmat = np.zeros((ndof, ndof))
    force = np.zeros(ndof)
    w_local = np.zeros((m, dim))
    for row in mloads:
        mi = row[0]
        if not float(mi).is_integer() or not 1 <= mi <= m:
            raise ToolError(
                "INVALID_ARGUMENT", f"params.member_loads: member {fmt_sig(mi, 6)} does not exist."
            )
    elems = []
    for k, (i, j) in enumerate(pairs):
        d = coords[j] - coords[i]
        length = float(np.linalg.norm(d))
        if length == 0:
            raise ToolError("INVALID_ARGUMENT", f"Member {k + 1}: coincident nodes, zero length.")
        if dim == 2:
            c, s = d / length
            r3 = np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])
            kl = _k2(e_mod[k], area[k], inertia[k], length)
            rot = r3[:2, :2]
        else:
            rot = _axes3(d, orient.get(k), k + 1)
            r3 = rot
            kl = _k3(e_mod[k], g_mod[k], area[k], iy[k], iz[k], jt[k], length)
        t = np.kron(np.eye(2 if dim == 2 else 4), r3)
        idx = [*range(nd * i, nd * i + nd), *range(nd * j, nd * j + nd)]
        kmat[np.ix_(idx, idx)] += t.T @ kl @ t
        elems.append((idx, t, kl, length, rot))
    for row in mloads:
        w_local[int(row[0]) - 1] += elems[int(row[0]) - 1][4] @ np.array(row[1:])
    # D218: free lengthening of each member by heat, as a share of its length
    warm = [0.0] * m
    if p.get("dT") is not None:
        raw = p["dT"] if isinstance(p["dT"], list) else [p["dT"]] * m
        if len(raw) != m or not all(
            isinstance(x, int | float) and not isinstance(x, bool) for x in raw
        ):
            raise ToolError(
                "INVALID_ARGUMENT",
                "params.dT: one rise of temperature in K, or one for each member.",
            )
        alpha = (
            _per_member(p, "alpha", "thermal_expansion", m) if p.get("alpha") is not None else None
        )
        if alpha is None:
            raise ToolError(
                "INVALID_ARGUMENT", "params.dT needs alpha, the thermal expansion: 12e-6 for steel."
            )
        warm = [float(x) * a for x, a in zip(raw, alpha, strict=True)]
    elif p.get("alpha") is not None:
        raise ToolError("INVALID_ARGUMENT", "params.alpha counts with dT.")
    fem = np.zeros((m, 2 * nd))  # fixed-end forces on each member, local axes
    for k in range(m):
        length = elems[k][3]
        wl = w_local[k]
        f = fem[k]
        f[0] = f[nd] = -wl[0] * length / 2
        f[1] = f[nd + 1] = -wl[1] * length / 2
        rz = 2 if dim == 2 else 5
        f[rz] = -wl[1] * length**2 / 12
        f[nd + rz] = wl[1] * length**2 / 12
        if dim == 3:
            f[2] = f[8] = -wl[2] * length / 2
            f[4] = wl[2] * length**2 / 12
            f[10] = -wl[2] * length**2 / 12
        idx, t = elems[k][0], elems[k][1]
        f[0] += e_mod[k] * area[k] * warm[k]
        f[nd] -= e_mod[k] * area[k] * warm[k]
        force[idx] -= t.T @ f
    for row in loads:
        a = _node(row[0], n, "Load")
        force[nd * a : nd * a + nd] += row[1:]
    fixed = np.zeros(ndof, dtype=bool)
    for row in supports:
        a = _node(row[0], n, "Support")
        for c in range(nd):
            if row[1 + c] not in (0.0, 1.0):
                raise ToolError(
                    "INVALID_ARGUMENT", "params.supports: 1 = fixed direction, 0 = free."
                )
            fixed[nd * a + c] |= row[1 + c] == 1.0
    free = ~fixed
    u = np.zeros(ndof)
    moves = "dx, dy, rz" if dim == 2 else "dx, dy, dz, rx, ry, rz"
    for row in _rows(
        p.get("settlements") or [], "settlements", (1 + nd,), f"[node, {moves}] in m and rad"
    ):
        a = _node(row[0], n, "Settlement")
        for c in range(nd):
            if row[1 + c] and not fixed[nd * a + c]:
                raise ToolError(
                    "INVALID_ARGUMENT",
                    "params.settlements: only a direction held by a support can be moved.",
                )
            u[nd * a + c] = row[1 + c]
    kff = kmat[np.ix_(free, free)]
    if kff.size:
        sv = np.linalg.svd(kff, compute_uv=False)
        if sv[-1] <= 1e-12 * sv[0]:
            raise ToolError(
                "INVALID_ARGUMENT",
                "Unstable structure (mechanism): the stiffness matrix is singular. Add members or supports.",
            )
    if kff.size:
        u[free] = np.linalg.solve(kff, force[free] - kmat[np.ix_(free, fixed)] @ u[fixed])
    reac = kmat @ u - force
    end_forces, axial, energy = [], [], 0.0
    mmax, mmy, mmz, tors = [], [], [], []
    for k, (idx, t, kl, length, _rot) in enumerate(elems):
        strain = t @ u[idx]
        f = kl @ strain + fem[k]
        strain[nd] -= warm[k] * length
        energy += 0.5 * float(strain @ kl @ strain)
        end_forces.append([float(x) for x in f])
        axial.append([float(-f[0]), float(f[nd])])
        wl = w_local[k]
        if dim == 2:
            mmax.append(_max_abs_moment(-f[2], f[1], wl[1], length))
            energy += wl[1] ** 2 * length**5 / (1440 * e_mod[k] * inertia[k])
        else:
            mmz.append(_max_abs_moment(-f[5], f[1], wl[1], length))
            mmy.append(_max_abs_moment(-f[4], -f[2], -wl[2], length))
            tors.append(float(-f[3]))
            energy += wl[1] ** 2 * length**5 / (1440 * e_mod[k] * iz[k])
            energy += wl[2] ** 2 * length**5 / (1440 * e_mod[k] * iy[k])
        energy += wl[0] ** 2 * length**3 / (24 * e_mod[k] * area[k])
    sup_nodes = sorted({_node(r[0], n, "Support") for r in supports})
    reactions = [
        [a + 1, *(float(reac[nd * a + c]) if fixed[nd * a + c] else 0.0 for c in range(nd))]
        for a in sup_nodes
    ]
    degree = nd * m + int(fixed.sum()) - ndof
    out: dict[str, Any] = {
        "displacements": [[float(x) for x in u[nd * a : nd * a + nd]] for a in range(n)],
        "reactions": reactions,
        "end_forces": end_forces,
        "axial": axial,
    }
    if dim == 2:
        out["moment_max"] = mmax
    else:
        out.update({"moment_max_y": mmy, "moment_max_z": mmz, "torsion": tors})
        out["local_axes"] = [[[float(x) for x in ax] for ax in e[4]] for e in elems]
    out.update(
        {
            "lengths": [e[3] for e in elems],
            "strain_energy": energy,
            "degree": degree,
            "determinacy": "determinate" if degree == 0 else "indeterminate",
        }
    )
    ctx.formula = (
        "k = T^T k' T per member (axial E A / L, bending 12 E I / L^3 ... , torsion G J / L); K u = F + "
        "equivalent loads of the member loads; end forces f' = k' T u + fixed-end forces; reactions = K u - F"
    )
    ctx.warn(
        "Rigid joints, prismatic members, small displacements, linear elastic material, no shear "
        "deformation (Euler-Bernoulli) and no second-order effects."
    )
    peak = max(mmax) if dim == 2 else max(max(mmy), max(mmz))
    ctx.formatted = f"Frame {out['determinacy']} (degree {degree}); largest bending moment {fmt_sig(peak, 6)} N m."
    ctx.units = units_for(out, _UNITS)
    return out
