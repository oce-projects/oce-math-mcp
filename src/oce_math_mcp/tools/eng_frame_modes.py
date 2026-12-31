"""eng_calc: natural frequencies of 2D and 3D frames, drawer eng_structures (D180).

Direct stiffness matrices of `frame` (D126) with the consistent mass matrix of a beam element (J. S. Przemieniecki,
Theory of Matrix Structural Analysis, 1968, chapter 11; torsion with the polar inertia of the section). Each member is
divided in equal elements.
"""

from __future__ import annotations

import math
from itertools import pairwise
from typing import Any

import numpy as np
from scipy.linalg import eigh

from ..envelope import Ctx
from .eng_base import fmt_sig, need
from .eng_design import op, sentence
from .eng_frame import _axes3, _k2, _k3  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count
from .eng_truss import _node, _per_member, _rows  # pyright: ignore[reportPrivateUsage]


def _bend(length: float, sign: float) -> np.ndarray:
    a, b = 22 * length * sign, 13 * length * sign
    s = length * length
    return (
        np.array(
            [[156, a, 54, -b], [a, 4 * s, b, -3 * s], [54, b, 156, -a], [-b, -3 * s, -a, 4 * s]]
        )
        / 420
    )


def _mass(dim: int, linear: float, polar: float, length: float) -> np.ndarray:
    """Consistent mass of an element, local axes; polar = (Iy + Iz) / A."""
    n = 6 if dim == 2 else 12
    m = np.zeros((n, n))
    rod = np.array([[2.0, 1.0], [1.0, 2.0]]) / 6
    if dim == 2:
        m[np.ix_([0, 3], [0, 3])] = rod
        m[np.ix_([1, 2, 4, 5], [1, 2, 4, 5])] = _bend(length, 1.0)
    else:
        m[np.ix_([0, 6], [0, 6])] = rod
        m[np.ix_([3, 9], [3, 9])] = rod * polar
        m[np.ix_([1, 5, 7, 11], [1, 5, 7, 11])] = _bend(length, 1.0)
        m[np.ix_([2, 4, 8, 10], [2, 4, 8, 10])] = _bend(length, -1.0)
    return m * linear * length


@op(
    "frame_vibration",
    (
        "nodes",
        "members",
        "supports",
        "masses",
        "E",
        "A",
        "I",
        "Iy",
        "Iz",
        "J",
        "G",
        "nu",
        "rho",
        "modes",
        "divisions",
        "excitation",
    ),
)
def _modes(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    nodes = _rows(p.get("nodes"), "nodes", (2, 3), "[x, y] or [x, y, z] in m")
    dim = len(nodes[0]) if nodes else 0
    if len(nodes) < 2 or any(len(r) != dim for r in nodes):
        raise _bad("params.nodes: at least 2 nodes, all in 2D or all in 3D.")
    nd = 3 if dim == 2 else 6
    members = _rows(p.get("members"), "members", (2,), "[node i, node j]")
    if not members:
        raise _bad("params.members: at least one member.")
    count = len(members)
    e, area, rho = (
        _per_member(p, k, u, count)
        for k, u in (("E", "pressure"), ("A", "area"), ("rho", "density"))
    )
    flat = dim == 2
    first = _per_member(p, "I" if flat else "Iy", "area_moment", count)
    second = first if flat else _per_member(p, "Iz", "area_moment", count)
    twist = first if flat else _per_member(p, "J", "area_moment", count)
    if flat:
        shear = e
    elif p.get("G") is not None:
        shear = _per_member(p, "G", "pressure", count)
    else:
        nu = need(p, "nu", None)
        if nu >= 0.5:
            raise _bad("params.nu is below 0.5.")
        shear = [x / (2 * (1 + nu)) for x in e]
    parts = _count(p, "divisions", 4)
    total = len(nodes) + count * (parts - 1)
    if total * nd > 900:
        raise _bad(
            "Too many points: at most 900 degrees of freedom. Fewer members or fewer divisions."
        )
    stiff, mass = np.zeros((total * nd, total * nd)), np.zeros((total * nd, total * nd))
    xyz = np.array(nodes, dtype=float)
    weight, free_id = 0.0, len(nodes)
    for c, (i, j) in enumerate(members):
        a, b = _node(i, len(nodes), f"Member {c + 1}"), _node(j, len(nodes), f"Member {c + 1}")
        d = xyz[b] - xyz[a]
        le = float(np.linalg.norm(d)) / parts
        if le == 0:
            raise _bad(f"Member {c + 1}: coincident nodes, zero length.")
        if flat:
            cs, sn = d / (le * parts)
            r = np.array([[cs, sn, 0.0], [-sn, cs, 0.0], [0.0, 0.0, 1.0]])
            kl = _k2(e[c], area[c], first[c], le)
        else:
            r = _axes3(d, None, c + 1)
            kl = _k3(e[c], shear[c], area[c], first[c], second[c], twist[c], le)
        t = np.kron(np.eye(2 if flat else 4), r)
        ml = _mass(dim, rho[c] * area[c], (first[c] + second[c]) / area[c], le)
        kg, mg = t.T @ kl @ t, t.T @ ml @ t
        weight += rho[c] * area[c] * le * parts
        chain = [a, *range(free_id, free_id + parts - 1), b]
        free_id += parts - 1
        for u, v in pairwise(chain):
            idx = [*range(nd * u, nd * u + nd), *range(nd * v, nd * v + nd)]
            stiff[np.ix_(idx, idx)] += kg
            mass[np.ix_(idx, idx)] += mg
    for node, extra in _rows(p.get("masses") or [], "masses", (2,), "[node, mass in kg]"):
        a = _node(node, len(nodes), "Mass")
        if extra <= 0:
            raise _bad("params.masses: masses above 0.")
        weight += extra
        for q in range(dim):
            mass[nd * a + q, nd * a + q] += extra
    keep = np.ones(total * nd, dtype=bool)
    for row in _rows(
        p.get("supports"), "supports", (1 + nd,), f"[node, then {nd} values: 1 fixed, 0 free]"
    ):
        a = _node(row[0], len(nodes), "Support")
        if any(x not in (0.0, 1.0) for x in row[1:]):
            raise _bad("params.supports: 1 = fixed direction, 0 = free.")
        for q in range(nd):
            keep[nd * a + q] &= row[1 + q] == 0.0
    if not keep.any():
        raise _bad("Every direction is fixed: nothing vibrates.")
    ks, ms = stiff[np.ix_(keep, keep)], mass[np.ix_(keep, keep)]
    ask = min(_count(p, "modes", 6), int(keep.sum()))
    own = np.linalg.eigvalsh(ks)
    if own[0] <= 1e-12 * own[-1]:
        raise _bad("The structure can move as a mechanism: add members or supports.")
    w2, vec = eigh(ks, ms, subset_by_index=[0, ask - 1])
    freq = [math.sqrt(float(x)) / (2 * math.pi) for x in w2]
    names, moving = "xyz"[:dim], []
    for m in range(ask):
        full = np.zeros(total * nd)
        full[keep] = vec[:, m]
        shift = full.reshape(total, nd)[: len(nodes), :dim]
        inside = full.reshape(total, nd)[:, :dim]
        at = int(np.argmax(np.linalg.norm(shift, axis=1)))
        energy = (inside**2).sum(axis=0)
        local = float(np.linalg.norm(shift[at])) < 0.2 * float(np.linalg.norm(inside, axis=1).max())
        moving.append(
            {
                "direction": names[int(np.argmax(energy))],
                "node": None if local else at + 1,
                "members_only": local,
            }
        )
    out: dict[str, Any] = {"frequencies": freq, "shapes": moving, "total_mass": weight}
    text = [
        f"lowest natural frequency {fmt_sig(freq[0], 4)} Hz, along {moving[0]['direction']}",
        f"then {', '.join(fmt_sig(f, 4) for f in freq[1:4])} Hz"
        if ask > 1
        else "only one mode asked",
        f"moving mass and structure {fmt_sig(weight, 4)} kg",
    ]
    if p.get("excitation") is not None:
        f0 = need(p, "excitation", "frequency")
        near = min(freq, key=lambda f: abs(f / f0 - 1))
        out |= {"nearest": near, "ok": abs(near / f0 - 1) > 0.2}
        text.append(
            f"the excitation of {fmt_sig(f0, 4)} Hz is {'far enough from' if out['ok'] else 'too near'} {fmt_sig(near, 4)} Hz"
        )
    ctx.units = {"frequencies": "Hz", "total_mass": "kg"}
    if "nearest" in out:
        ctx.units["nearest"] = "Hz"
    ctx.formula = "K v = (2 pi f)^2 M v, with stiffness and consistent mass of beam elements"
    ctx.formatted = sentence(text)
    ctx.warn(
        "Rigid joints and no damping: bolted corners, feet and guides are softer, so the real frequencies are lower. "
        "Measure with an "
        "accelerometer, then use input_shaper."
    )
    return out
