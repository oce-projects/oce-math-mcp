"""2D and 3D rigid-jointed frames with the direct stiffness method (D126).

Every expected value comes from a method independent of the stiffness matrix of the code:
- SymPy `Beam` (singularity functions) for beams with point and distributed loads, also
  statically indeterminate ones, and `beam_calc` of this server;
- closed forms of textbooks for cantilevers (P L^3 / 3 E I, w L^4 / 8 E I, T L / G J) and for the
  strain energy (integral of M^2 / 2 E I);
- global equilibrium of forces and moments with the reactions;
- invariance under a rigid rotation of the whole structure (scipy rotations in 3D);
- a plane frame solved in 2D and the same frame embedded in 3D.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy.spatial.transform import Rotation
from sympy import Piecewise, Rational, Symbol, lambdify
from sympy.physics.continuum_mechanics.beam import Beam

from oce_math_mcp import drawers
from tests.conftest import ROOT, call, ok

SPEC_MD = (ROOT / "docs" / "spec" / "SPEC_OCE_MATH_MCP_V3.md").read_text(encoding="utf-8")
E, A, I = 210e9, 5e-3, 8e-6  # noqa: E741 - I is the usual name of the second moment of area


def frame(**params: object) -> dict:
    return ok("eng_calc", operation="frame", params={"E": E, "A": A, "I": I, **params})


def frame3(**params: object) -> dict:
    base = {"E": E, "A": A, "Iy": 6e-6, "Iz": 8e-6, "J": 3e-6, "nu": 0.3}
    return ok("eng_calc", operation="frame", params={**base, **params})


def bad(params: dict) -> str:
    resp = call("eng_calc", operation="frame", params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_frame_is_in_the_structures_drawer_and_the_spec() -> None:
    d = next(d for d in drawers.DRAWERS if d.name == "eng_structures")
    assert "frame" in d.ops and len(d.ops) <= 12
    assert "| `frame` |" in SPEC_MD


# ------------------------------------------------------------------ 2D: closed forms


def test_cantilever_with_a_tip_load() -> None:
    length, p = 3.0, 1000.0
    r = frame(
        nodes=[[0, 0], [length, 0]],
        members=[[1, 2]],
        supports=[[1, 1, 1, 1]],
        loads=[[2, 0, -p, 0]],
    )
    ux, uy, rz = r["displacements"][1]
    assert ux == 0.0
    assert uy == pytest.approx(-p * length**3 / (3 * E * I), rel=1e-10, abs=0)
    assert rz == pytest.approx(-p * length**2 / (2 * E * I), rel=1e-10, abs=0)
    assert r["reactions"] == [
        [1, 0.0, pytest.approx(p, rel=1e-12), pytest.approx(p * length, rel=1e-12)]
    ]
    assert r["moment_max"][0] == pytest.approx(p * length, rel=1e-12, abs=0)
    assert r["degree"] == 0 and r["determinacy"] == "determinate"


def test_cantilever_with_a_uniform_load_and_its_energy() -> None:
    length, w = 2.5, 4000.0
    r = frame(
        nodes=[[0, 0], [length, 0]],
        members=[[1, 2]],
        supports=[[1, 1, 1, 1]],
        member_loads=[[1, 0, -w]],
    )
    assert r["displacements"][1][1] == pytest.approx(-w * length**4 / (8 * E * I), rel=1e-10, abs=0)
    assert r["displacements"][1][2] == pytest.approx(-w * length**3 / (6 * E * I), rel=1e-10, abs=0)
    assert r["reactions"][0][2] == pytest.approx(w * length, rel=1e-12, abs=0)
    assert r["reactions"][0][3] == pytest.approx(w * length**2 / 2, rel=1e-12, abs=0)
    assert r["moment_max"][0] == pytest.approx(w * length**2 / 2, rel=1e-12, abs=0)
    # Integral of M^2 / (2 E I) with M = w (L - x)^2 / 2.
    assert r["strain_energy"] == pytest.approx(w**2 * length**5 / (40 * E * I), rel=1e-10, abs=0)


def _sympy_deflection(
    length: float, supports: list[tuple[float, str]], point: list[tuple[float, float]], w: float
):
    x = Symbol("x")
    b = Beam(Rational(str(length)), Rational(str(E)), Rational(str(I)), variable=x)
    syms = []
    for pos, kind in supports:
        out = b.apply_support(Rational(str(pos)), kind)
        syms += list(out) if isinstance(out, tuple) else [out]
    for pos, f in point:
        b.apply_load(Rational(str(f)), Rational(str(pos)), -1)  # downward force: positive in SymPy
    if w:
        b.apply_load(Rational(str(w)), 0, 0, end=Rational(str(length)))
    b.solve_for_reaction_loads(*syms)
    return b, x


def test_continuous_beam_on_three_supports_against_sympy() -> None:
    # Two spans 4 m and 3 m, uniform load 2 kN/m and a 5 kN load at 5.5 m: statically indeterminate.
    w, f = 2000.0, 5000.0
    xs = [0.0, 2.0, 4.0, 5.5, 7.0]
    r = frame(
        nodes=[[x, 0] for x in xs],
        members=[[k, k + 1] for k in range(1, 5)],
        supports=[[1, 1, 1, 0], [3, 0, 1, 0], [5, 0, 1, 0]],
        loads=[[4, 0, -f, 0]],
        member_loads=[[k, 0, -w] for k in range(1, 5)],
    )
    b, x = _sympy_deflection(7.0, [(0, "pin"), (4, "roller"), (7, "roller")], [(5.5, f)], w)
    defl = b.deflection()
    for node, xv in enumerate(xs):
        want = -float(defl.subs(x, xv))  # SymPy: loads and deflection positive downward
        assert r["displacements"][node][1] == pytest.approx(want, rel=1e-9, abs=1e-15), node
    assert r["degree"] == 1 and r["determinacy"] == "indeterminate"
    m = lambdify(x, b.bending_moment().rewrite(Piecewise), "numpy")
    m_abs = float(np.max(np.abs(m(np.linspace(0, 7, 70_001)))))
    assert max(r["moment_max"]) == pytest.approx(m_abs, rel=1e-6, abs=0)


def test_simply_supported_point_load_against_beam_calc() -> None:
    length, f, a = 6.0, 9000.0, 2.0
    r = frame(
        nodes=[[0, 0], [a, 0], [length, 0]],
        members=[[1, 2], [2, 3]],
        supports=[[1, 1, 1, 0], [3, 0, 1, 0]],
        loads=[[2, 0, -f, 0]],
    )
    ref = ok(
        "eng_calc",
        operation="beam_calc",
        params={
            "support": "simply_supported",
            "load": "point",
            "L": length,
            "E": E,
            "I": I,
            "F": f,
            "a": a,
        },
    )
    assert r["reactions"][0][2] == pytest.approx(ref["R_A"], rel=1e-10)
    assert r["reactions"][1][2] == pytest.approx(ref["R_B"], rel=1e-10)
    assert max(r["moment_max"]) == pytest.approx(ref["M_max"], rel=1e-10)


# ------------------------------------------------------------------ 2D: equilibrium and invariance

PORTAL = {
    "nodes": [[0, 0], [0, 4], [3, 5], [6, 4], [6, 0]],
    "members": [[1, 2], [2, 3], [3, 4], [4, 5]],
    "supports": [[1, 1, 1, 1], [5, 1, 1, 0]],
    "loads": [[2, 8000, 0, 0], [3, 0, -12000, 1500]],
    "member_loads": [[2, 0, -3000], [3, 500, -3000]],
}


def _member_load_totals(nodes: np.ndarray, members: list, rows: list) -> tuple[np.ndarray, float]:
    """Total force and moment about the origin of uniform loads per unit length (global axes)."""
    total, moment = np.zeros(2), 0.0
    for m, wx, wy in rows:
        i, j = members[m - 1]
        pi, pj = nodes[i - 1], nodes[j - 1]
        length = float(np.linalg.norm(pj - pi))
        force = np.array([wx, wy]) * length
        mid = (pi + pj) / 2
        total += force
        moment += mid[0] * force[1] - mid[1] * force[0]
    return total, moment


def test_portal_frame_is_in_equilibrium() -> None:
    r = frame(**PORTAL)
    nodes = np.array(PORTAL["nodes"], dtype=float)
    fx = sum(row[1] for row in PORTAL["loads"]) + sum(row[1] for row in r["reactions"])
    fy = sum(row[2] for row in PORTAL["loads"]) + sum(row[2] for row in r["reactions"])
    mz = sum(
        nodes[row[0] - 1][0] * row[2] - nodes[row[0] - 1][1] * row[1] + row[3]
        for row in [*PORTAL["loads"], *r["reactions"]]
    )
    total, moment = _member_load_totals(nodes, PORTAL["members"], PORTAL["member_loads"])
    assert abs(fx + total[0]) < 1e-6 and abs(fy + total[1]) < 1e-6
    assert abs(mz + moment) < 1e-5
    assert r["degree"] == 2


def test_portal_frame_does_not_change_when_rotated() -> None:
    ang = math.radians(37.0)
    rot = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
    turned = {
        "nodes": [(rot @ np.array(p, dtype=float)).tolist() for p in PORTAL["nodes"]],
        "members": PORTAL["members"],
        # A support fixed in x and y stays fixed in both directions after the rotation.
        "supports": PORTAL["supports"],
        "loads": [
            [n, *(rot @ np.array([fx, fy])).tolist(), mz] for n, fx, fy, mz in PORTAL["loads"]
        ],
        "member_loads": [
            [m, *(rot @ np.array([wx, wy])).tolist()] for m, wx, wy in PORTAL["member_loads"]
        ],
    }
    a, b = frame(**PORTAL), frame(**turned)
    assert np.allclose(a["end_forces"], b["end_forces"], rtol=1e-9, atol=1e-6)
    assert np.allclose(a["moment_max"], b["moment_max"], rtol=1e-9, atol=1e-6)
    for da, db in zip(a["displacements"], b["displacements"], strict=True):
        assert np.allclose(rot @ np.array(da[:2]), db[:2], rtol=1e-9, atol=1e-15)
        assert da[2] == pytest.approx(db[2], rel=1e-9, abs=1e-15)
    assert a["strain_energy"] == pytest.approx(b["strain_energy"], rel=1e-9)


def test_energy_equals_the_work_of_the_nodal_loads() -> None:
    params = {k: v for k, v in PORTAL.items() if k != "member_loads"}
    r = frame(**params)
    work = 0.5 * sum(np.dot(row[1:], r["displacements"][row[0] - 1]) for row in params["loads"])
    assert r["strain_energy"] == pytest.approx(work, rel=1e-10)


def test_axial_force_is_positive_in_tension() -> None:
    r = frame(
        nodes=[[0, 0], [2, 0]], members=[[1, 2]], supports=[[1, 1, 1, 1]], loads=[[2, 5000, 0, 0]]
    )
    assert r["axial"][0] == [pytest.approx(5000.0), pytest.approx(5000.0)]
    assert r["displacements"][1][0] == pytest.approx(5000.0 * 2 / (E * A), rel=1e-12)


# ------------------------------------------------------------------ 3D


def test_3d_cantilever_bends_with_the_right_inertia_and_twists() -> None:
    length, p, t = 2.0, 700.0, 300.0
    g = E / (2 * 1.3)
    base = {
        "nodes": [[0, 0, 0], [length, 0, 0]],
        "members": [[1, 2]],
        "supports": [[1, 1, 1, 1, 1, 1, 1]],
    }
    r = frame3(**base, loads=[[2, 0, p, p, t, 0, 0]])
    _ux, uy, uz, rx, ry, rz = r["displacements"][1]
    assert uy == pytest.approx(p * length**3 / (3 * E * 8e-6), rel=1e-10)  # in the x-y plane: Iz
    assert uz == pytest.approx(p * length**3 / (3 * E * 6e-6), rel=1e-10)  # in the x-z plane: Iy
    assert rx == pytest.approx(t * length / (g * 3e-6), rel=1e-10)
    assert rz == pytest.approx(p * length**2 / (2 * E * 8e-6), rel=1e-10)
    assert ry == pytest.approx(-p * length**2 / (2 * E * 6e-6), rel=1e-10)  # +z load turns -y
    assert r["torsion"][0] == pytest.approx(t, rel=1e-12)
    assert r["local_axes"][0] == [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]


def test_3d_uniform_load_in_z_on_a_cantilever() -> None:
    length, w = 2.0, 1500.0
    r = frame3(
        nodes=[[0, 0, 0], [length, 0, 0]],
        members=[[1, 2]],
        supports=[[1, 1, 1, 1, 1, 1, 1]],
        member_loads=[[1, 0, 0, -w]],
    )
    assert r["displacements"][1][2] == pytest.approx(-w * length**4 / (8 * E * 6e-6), rel=1e-10)
    assert r["moment_max_y"][0] == pytest.approx(w * length**2 / 2, rel=1e-12)
    assert r["moment_max_z"][0] == pytest.approx(0.0, abs=1e-9)
    assert r["strain_energy"] == pytest.approx(w**2 * length**5 / (40 * E * 6e-6), rel=1e-10)


def test_plane_frame_in_3d_gives_the_2d_result() -> None:
    r2 = frame(**PORTAL)
    sup3 = [[n, fx, fy, 1, 1, 1, frz] for n, fx, fy, frz in PORTAL["supports"]]
    # Out-of-plane directions of the other nodes fixed too: the 3D frame stays a plane frame.
    held = {s[0] for s in sup3}
    sup3 += [[n, 0, 0, 1, 1, 1, 0] for n in range(1, 6) if n not in held]
    r3 = frame3(
        nodes=[[x, y, 0] for x, y in PORTAL["nodes"]],
        members=PORTAL["members"],
        supports=sup3,
        loads=[[n, fx, fy, 0, 0, 0, mz] for n, fx, fy, mz in PORTAL["loads"]],
        member_loads=[[m, wx, wy, 0] for m, wx, wy in PORTAL["member_loads"]],
        Iz=I,
    )
    for d2, d3 in zip(r2["displacements"], r3["displacements"], strict=True):
        assert np.allclose([d3[0], d3[1], d3[5]], d2, rtol=1e-9, atol=1e-15)
        assert np.allclose([d3[2], d3[3], d3[4]], 0.0, atol=1e-15)
    assert np.allclose(r3["moment_max_z"], r2["moment_max"], rtol=1e-9, atol=1e-6)


SPACE = {
    "nodes": [[0, 0, 0], [0, 0, 3], [4, 0, 3], [4, 0, 0], [4, 3, 3], [4, 3, 0]],
    "members": [[1, 2], [2, 3], [3, 4], [3, 5], [5, 6]],
    "supports": [[1, 1, 1, 1, 1, 1, 1], [4, 1, 1, 1, 1, 1, 1], [6, 1, 1, 1, 0, 0, 0]],
    "loads": [[2, 2000, 1000, 0, 0, 0, 300], [5, 0, 0, -6000, 400, 0, 0]],
    "member_loads": [[2, 0, 0, -2500], [4, 300, 0, -1000]],
}


def test_space_frame_is_in_equilibrium() -> None:
    r = frame3(**SPACE)
    nodes = np.array(SPACE["nodes"], dtype=float)
    f, m = np.zeros(3), np.zeros(3)
    for row in [*SPACE["loads"], *r["reactions"]]:
        p, force, mom = nodes[row[0] - 1], np.array(row[1:4]), np.array(row[4:7])
        f += force
        m += np.cross(p, force) + mom
    for mi, wx, wy, wz in SPACE["member_loads"]:
        i, j = SPACE["members"][mi - 1]
        pi, pj = nodes[i - 1], nodes[j - 1]
        force = np.array([wx, wy, wz]) * float(np.linalg.norm(pj - pi))
        f += force
        m += np.cross((pi + pj) / 2, force)
    assert np.allclose(f, 0.0, atol=1e-6) and np.allclose(m, 0.0, atol=1e-5)


def test_space_frame_does_not_change_when_rotated() -> None:
    rot = Rotation.from_euler("zyx", [25.0, -40.0, 15.0], degrees=True)
    a = frame3(**SPACE)
    axes = a["local_axes"]
    turned = {
        "nodes": rot.apply(SPACE["nodes"]).tolist(),
        "members": SPACE["members"],
        "supports": [[1, 1, 1, 1, 1, 1, 1], [4, 1, 1, 1, 1, 1, 1], [6, 1, 1, 1, 0, 0, 0]],
        "loads": [[row[0], *rot.apply(row[1:4]), *rot.apply(row[4:7])] for row in SPACE["loads"]],
        "member_loads": [[m, *rot.apply(row).tolist()] for m, *row in SPACE["member_loads"]],
        # The local z axes turn with the structure: give them as orientation vectors.
        "orientation": [[k + 1, *rot.apply(ax[2]).tolist()] for k, ax in enumerate(axes)],
    }
    b = frame3(**turned)
    assert np.allclose(a["end_forces"], b["end_forces"], rtol=1e-8, atol=1e-6)
    for da, db in zip(a["displacements"], b["displacements"], strict=True):
        assert np.allclose(rot.apply(da[:3]), db[:3], rtol=1e-8, atol=1e-14)
        assert np.allclose(rot.apply(da[3:]), db[3:], rtol=1e-8, atol=1e-14)


def test_vertical_member_gets_x_as_local_z() -> None:
    r = frame3(
        nodes=[[0, 0, 0], [0, 0, 2]],
        members=[[1, 2]],
        supports=[[1, 1, 1, 1, 1, 1, 1]],
        loads=[[2, 100, 0, 0, 0, 0, 0]],
    )
    x, y, z = r["local_axes"][0]
    assert x == [0.0, 0.0, 1.0] and z == [1.0, 0.0, 0.0] and y == [0.0, -1.0, 0.0]


# ------------------------------------------------------------------ errors


def test_mechanism_and_missing_data_are_refused() -> None:
    base = {"nodes": [[0, 0], [3, 0]], "members": [[1, 2]], "E": E, "A": A, "I": I}
    assert (
        "mechanism" in bad({**base, "supports": [[1, 1, 1, 0]], "loads": [[2, 0, -1, 0]]}).lower()
    )
    assert "params.I" in bad(
        {k: v for k, v in base.items() if k != "I"} | {"supports": [[1, 1, 1, 1]]}
    )
    three = {
        "nodes": [[0, 0, 0], [3, 0, 0]],
        "members": [[1, 2]],
        "E": E,
        "A": A,
        "Iy": 1e-6,
        "Iz": 1e-6,
        "J": 1e-6,
    }
    assert "G" in bad({**three, "supports": [[1, 1, 1, 1, 1, 1, 1]]})
    assert "orientation" in bad(
        {**three, "nu": 0.3, "supports": [[1, 1, 1, 1, 1, 1, 1]], "orientation": [[1, 1, 0, 0]]}
    )
    assert "member_loads" in bad({**base, "supports": [[1, 1, 1, 1]], "member_loads": [[2, 0, -1]]})


def test_largest_moment_inside_the_span_against_beam_calc() -> None:
    length, w = 5.0, 3000.0
    r = frame(
        nodes=[[0, 0], [length, 0]],
        members=[[1, 2]],
        supports=[[1, 1, 1, 0], [2, 0, 1, 0]],
        member_loads=[[1, 0, -w]],
    )
    ref = ok(
        "eng_calc",
        operation="beam_calc",
        params={
            "support": "simply_supported",
            "load": "uniform",
            "L": length,
            "E": E,
            "I": I,
            "q": w,
        },
    )
    assert r["moment_max"][0] == pytest.approx(ref["M_max"], rel=1e-12)
    assert r["displacements"][0][2] == pytest.approx(-w * length**3 / (24 * E * I), rel=1e-10)


def test_degree_of_indeterminacy_in_3d() -> None:
    fixed = [1, 1, 1, 1, 1, 1]
    one = frame3(
        nodes=[[0, 0, 0], [3, 0, 0]],
        members=[[1, 2]],
        supports=[[1, *fixed]],
        loads=[[2, 0, 0, -1, 0, 0, 0]],
    )
    both = frame3(
        nodes=[[0, 0, 0], [3, 0, 0]], members=[[1, 2]], supports=[[1, *fixed], [2, *fixed]]
    )
    assert (one["degree"], both["degree"]) == (0, 6)
