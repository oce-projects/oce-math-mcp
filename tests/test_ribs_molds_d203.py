"""Ribs and housings by finite elements (D203), injection moulds from the part to the press (D204)."""

from __future__ import annotations

import itertools
import json
import math
import os
from typing import Any

import numpy as np
import pytest
import scipy.sparse as sp
from scipy.integrate import quad
from scipy.sparse.linalg import spsolve

from oce_math_mcp.tools import eng_fem
from oce_math_mcp.tools import eng_molds as molds
from oce_math_mcp.tools import eng_ribs as ribs
from oce_math_mcp.tools.eng_fem import _elastic, _Model  # pyright: ignore[reportPrivateUsage]
from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v063.json").read_text(encoding="utf-8"))
PLASTIC = {
    "E": [2000, "MPa"],
    "strength": [40, "MPa"],
    "strength_z": [30, "MPa"],
    "material": "PETG",
}


@pytest.fixture(autouse=True)
def _patient(monkeypatch: pytest.MonkeyPatch) -> None:
    """The searches stop after some seconds: on a busy machine they would stop earlier and give another answer."""
    monkeypatch.setattr(ribs, "_BUDGET_S", 120.0)
    monkeypatch.setattr(eng_fem, "_BUDGET_S", 120.0)


def mm(x: float) -> list[Any]:
    return [x, "mm"]


def full(op: str, **p: Any) -> dict[str, Any]:
    r = call("eng_calc", operation=op, params=p)
    assert r["ok"], r["error"]
    return r


def run(op: str, **p: Any) -> dict[str, Any]:
    return full(op, **p)["result"]


def bad(op: str, **p: Any) -> str:
    r = call("eng_calc", operation=op, params=p)
    assert not r["ok"], r
    return r["error"]["message"]


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples(op: str) -> None:
    for p in EXAMPLES[op]:
        r = full(op, **p)
        assert r["formatted"] and r["formula_used"] and r["warnings"]
        assert r["result"].get("ok", True) is True, r["formatted"]


@pytest.mark.parametrize("name", ["injection_mold", "printed_right_angle_series"])
def test_projects(name: str) -> None:
    values = {
        x["name"]: x["example"]
        for q in json.loads(
            (ROOT / "src/oce_math_mcp/data/projects.json").read_text(encoding="utf-8")
        )
        if q["id"] == name
        for x in q["inputs"]
    }
    text = full("project_run", id=name, values=values)["formatted"]
    assert (
        ("[housing] Housing of" in text)
        if name.startswith("printed")
        else ("[machine] The press needs" in text)
    )
    assert "NOT" not in text


# ------------------------------------------------------------------ solver


def _cantilever(fixed: bool = True) -> _Model:
    c = _elastic(2e9, 0.3, 2e9, 2e9 / 2.6)
    shape = [ribs._box([0, 0, 0], [0.04, 0.008, 0.008])]
    held = [(ribs._box([0, 0, 0], [0, 0.008, 0.008]), (0, 1, 2) if fixed else (0,))]
    load = [(ribs._box([0.04, 0, 0], [0, 0.008, 0.008]), np.array([0.0, 0.0, 10.0]))]
    return _Model(shape, held, load, c, 1000, np.zeros(3), side=0.002)


def test_block_solver_is_the_same_as_the_iterative_one() -> None:
    model = _cantilever()
    u, v = eng_fem.solve(model), model.solve(math.inf)
    assert np.max(np.abs(u - v)) < 2e-5 * np.max(np.abs(v))
    tip = 10 * 0.04**3 / (3 * 2e9 * 0.008**4 / 12) + 1.2 * 10 * 0.04 / (2e9 / 2.6 * 0.008**2)
    assert np.max(u[2::3]) == NEAR(tip, rel=0.03)


def test_block_solver_refuses_a_part_that_moves() -> None:
    with pytest.raises(Exception, match="not held"):
        eng_fem.solve(_cantilever(False))


def test_small_pages_are_asked_to_numpy() -> None:
    assert os.environ["NUMPY_MADVISE_HUGEPAGE"] == "0" and os.environ["OPENBLAS_NUM_THREADS"]


# ------------------------------------------------------------------ one wall


def test_flat_wall_is_the_plate_of_the_handbook() -> None:
    r = run(
        "ribbed_wall",
        a=mm(120),
        b=mm(120),
        q=[10, "kPa"],
        deflection_max=mm(0.5),
        load_type="short",
        ribs_max=1,
        rib_max=mm(4),
        **PLASTIC,
    )
    t = r["plain_wall"]

    def move(h: float) -> float:
        return 0.00126 * 1e4 * 0.12**4 / (2e9 * h**3 / 12 / (1 - 0.38**2))

    assert move(t) < 0.5e-3 < 1.12 * move(t - 0.5e-3)


def test_ribs_save_material_and_hold_in_solid_fem() -> None:
    r = run(
        "ribbed_wall",
        a=mm(80),
        b=mm(80),
        F=300,
        deflection_max=mm(0.2),
        load_type="short",
        **PLASTIC,
    )
    assert r["saved"] > 0.3 and r["deflection"] <= 0.2e-3 and r["safety"] >= 1
    assert r["ribs_along_a"] == r["ribs_along_b"] == 1
    t, h = r["wall"], r["rib_height"]
    wide = round(0.08 / t) * t
    at = round(wide / 2 / t - 0.5) * t
    top = t + h
    shapes = [
        {"at": [0, 0, 0], "size": [wide, wide, t]},
        {"at": [0, at, t], "size": [wide, t, h]},
        {"at": [at, 0, t], "size": [t, wide, h]},
    ]
    edges = [
        ([0, 0, 0], [0, wide, top]),
        ([wide, 0, 0], [0, wide, top]),
        ([0, 0, 0], [wide, 0, top]),
        ([0, wide, 0], [wide, 0, top]),
    ]
    half = wide / 2 - 0.012
    fem = run(
        "solid_fem",
        shapes=shapes,
        fixed=[{"at": a, "size": b} for a, b in edges],
        loads=[{"at": [half, half, 0], "size": [0.024, 0.024, 0], "force": [0, 0, 300]}],
        E=2e9,
        nu=0.38,
        detail="high",
    )
    assert r["deflection"] == NEAR(fem["max_displacement"], rel=0.12)
    assert r["mass"] / 1270 == NEAR(0.08**2 * t + 2 * 0.08 * t * h - t * t * h)


def test_wall_time_and_moulding() -> None:
    p = dict(a=mm(80), b=mm(80), F=300, deflection_max=mm(0.4), **PLASTIC)
    long, short = run("ribbed_wall", **p), run("ribbed_wall", load_type="short", **p)
    assert long["mass"] > short["mass"]
    thin = run("ribbed_wall", rib_share=0.5, **p)
    assert thin["rib_thickness"] == NEAR(thin["wall"] / 2)
    free = run("ribbed_wall", edges="supported", **p)
    assert free["mass"] > long["mass"]
    # the allowed stress rules when the movement does not
    weak = run(
        "ribbed_wall",
        a=mm(40),
        b=mm(40),
        F=300,
        deflection_max=mm(5),
        **{**PLASTIC, "strength": [12, "MPa"]},
    )
    assert weak["stress"] <= 3e6 and weak["safety"] == NEAR(3e6 / weak["stress"])


def test_wall_refusals() -> None:
    p = dict(a=mm(80), b=mm(80), **PLASTIC)
    assert "F in the middle" in bad("ribbed_wall", **p)
    assert "F in the middle" in bad("ribbed_wall", F=10, q=10, **p)
    assert "Nothing within" in bad("ribbed_wall", F=1e6, **p)
    assert "rib_share" in bad("ribbed_wall", F=10, rib_share=0.1, **p)
    assert "too wide" in bad("ribbed_wall", F=10, **{**p, "a": [1.5, "m"], "b": [1, "m"]})
    assert "rib_share" in bad("ribbed_wall", F=10, ribs_max=7, **p)
    assert "safety is for" in bad("ribbed_wall", F=10, safety=3, **p)


def test_searches_stop_in_time(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ribs, "_BUDGET_S", 1e-9)
    r = full("ribbed_wall", a=mm(80), b=mm(80), F=300, deflection_max=mm(0.4), **PLASTIC)
    assert (
        "Time was over" in str(r["warnings"])
        and r["result"]["wall"] == NEAR(8e-3)
        and r["result"]["tried"] <= 2
    )
    h = full("housing_ribs", seats=_seats(50, 300), deflection_max=mm(0.2), **BOX)
    assert "Time was over" in str(h["warnings"]) and h["result"]["tried"] == 1


def test_wall_search_against_every_plan() -> None:
    """All the walls, numbers and heights of ribs, one after the other: the search is at most 6 % heavier than the best."""
    c = _elastic(2e9, 0.38, 2e9, 2e9 / 2.76)
    for a, b, force, limit in ((0.08, 0.08, 300.0, 0.3e-3), (0.12, 0.06, 200.0, 0.1e-3)):
        best = math.inf
        for t in np.arange(2e-3, 6.01e-3, 0.5e-3):
            for nx in range(3):
                for ny in range(3):
                    for k in range(1 + 4 * bool(nx + ny)):
                        if nx + ny and (k == 0 or (k + 1) * t > 12.01e-3):
                            continue
                        rise = (k + 1) * t if nx + ny else 0.0
                        weight = a * b * t + t * rise * (nx * a + ny * b) - nx * ny * t * t * rise
                        if weight >= best:
                            continue
                        ga, gb = round(a / t) * t, round(b / t) * t
                        shapes = [ribs._box([0, 0, 0], [ga, gb, t])]
                        shapes += [ribs._box([0, round(gb * (j + 1) / (nx + 1) / t - 0.5) * t, t], [ga, t, rise]) for j in range(nx)]  # fmt: skip  # noqa: E501
                        shapes += [ribs._box([round(ga * (j + 1) / (ny + 1) / t - 0.5) * t, 0, t], [t, gb, rise]) for j in range(ny)]  # fmt: skip  # noqa: E501
                        top = t + rise
                        edges = [([0, 0, 0], [0, gb, top]), ([ga, 0, 0], [0, gb, top]), ([0, 0, 0], [ga, 0, top]), ([0, gb, 0], [ga, 0, top])]  # fmt: skip  # noqa: E501
                        half = 0.15 * min(a, b)
                        area = ribs._box([ga / 2 - half, gb / 2 - half, 0], [2 * half, 2 * half, 0])
                        held = [(ribs._box(x, y), (0, 1, 2)) for x, y in edges]
                        model = _Model(
                            shapes,
                            held,
                            [(area, np.array([0.0, 0.0, force]))],
                            c,
                            1000,
                            np.zeros(3),
                            side=t,
                        )
                        if np.max(np.abs(eng_fem.solve(model)[2::3])) <= limit:
                            best = weight
        p = dict(
            wall_max=mm(6), rib_max=mm(12), ribs_max=2, load_type="short", density=1000, **PLASTIC
        )
        r = run("ribbed_wall", a=a, b=b, F=force, deflection_max=limit, **p)
        assert best * 0.999 <= r["mass"] / 1000 <= 1.06 * best


def test_thickest_wall_is_tried() -> None:
    p = dict(a=mm(80), b=mm(80), F=300, load_type="short", ribs_max=1, rib_max=mm(4), **PLASTIC)
    limit = run("ribbed_wall", deflection_max=mm(0.1), **p)
    again = run("ribbed_wall", deflection_max=mm(0.1), wall_max=[limit["plain_wall"], "m"], **p)
    assert again["plain_wall"] == NEAR(limit["plain_wall"]) and again["mass"] == NEAR(limit["mass"])


def test_wall_numbers() -> None:
    p = dict(a=mm(120), b=mm(80), q=[10, "kPa"], wall_min=mm(2.2), density=1100, **PLASTIC)
    r = run("ribbed_wall", **p)
    assert r["deflection"] <= 80e-3 / 300 and (r["wall"] - 2.2e-3) / 0.5e-3 == NEAR(round((r["wall"] - 2.2e-3) / 0.5e-3), abs=1e-6)  # fmt: skip  # noqa: E501
    assert r["plain_mass"] == NEAR(0.12 * 0.08 * r["plain_wall"] * 1100) and r["saved"] == NEAR(
        1 - r["mass"] / r["plain_mass"]
    )
    # twice the movement in time: the same plan for a short load with half the limit moves half as much
    half = run("ribbed_wall", load_type="short", safety=4, deflection_max=[0.04 / 300, "m"], **p)
    assert (
        half["wall"] == r["wall"]
        and half["deflection"] == NEAR(r["deflection"] / 2)
        and half["safety"] == NEAR(r["safety"])
    )
    only = run("ribbed_wall", ribs_max=1, rib_max=mm(3), **p)
    assert only["ribs_along_a"] + only["ribs_along_b"] == 0 and only["saved"] == 0


def test_ribs_on_a_finer_grid() -> None:
    """Three ribs as thick as the wall, and one of half its thickness, with two cubes in the wall."""
    p = dict(b=mm(80), q=[10, "kPa"], load_type="short", wall_min=mm(2), wall_max=mm(6), **PLASTIC)
    c = _elastic(2e9, 0.38, 2e9, 2e9 / 2.76)
    for a, share, ribs_b in ((0.22, 1.0, 3), (0.12, 0.5, 1)):
        r = run("ribbed_wall", a=a, rib_share=share, **p)
        t, h = r["wall"], r["rib_height"]
        assert (r["ribs_along_a"], r["ribs_along_b"]) == (0, ribs_b)
        assert r["mass"] / 1270 == NEAR(a * 0.08 * t + ribs_b * share * t * h * 0.08)
        top = t + h
        # half of the wall, cut by its plane of symmetry x = a/2
        shapes = [ribs._box([0, 0, 0], [a / 2, 0.08, t])]
        for j in range(ribs_b):
            x = a * (j + 1) / (ribs_b + 1)
            if x < a / 2 + 1e-9:
                shapes.append(
                    ribs._box(
                        [x - share * t / 2, 0, t],
                        [min(share * t, a / 2 - x + share * t / 2), 0.08, h],
                    )
                )
        held = [([0, 0, 0], [0, 0.08, top], (0, 1, 2)), ([0, 0, 0], [a / 2, 0, top], (0, 1, 2)), ([0, 0.08, 0], [a / 2, 0, top], (0, 1, 2)), ([a / 2, 0, 0], [0, 0.08, top], (0,))]  # fmt: skip  # noqa: E501
        load = [(ribs._box([0, 0, 0], [a / 2, 0.08, 0]), np.array([0.0, 0.0, 1e4 * a / 2 * 0.08]))]
        fine = _Model(
            shapes,
            [(ribs._box(x, y), z) for x, y, z in held],
            load,
            c,
            1000,
            np.zeros(3),
            side=t / 2,
        )
        assert r["deflection"] == NEAR(np.max(np.abs(eng_fem.solve(fine)[2::3])), rel=0.12)


def test_solid_fem_puts_whole_cubes_in_a_thin_wall() -> None:
    """A plate of 2 mm with ribs: before, cubes of 2.4 mm cut it and the movement came out 40 % wrong."""
    shapes = [{"at": [0, 0, 0], "size": [0.22, 0.08, 0.002]}]
    shapes += [{"at": [x, 0, 0.002], "size": [0.002, 0.08, 0.010]} for x in (0.054, 0.108, 0.164)]
    edges = [([0, 0, 0], [0, 0.08, 0.012]), ([0.22, 0, 0], [0, 0.08, 0.012]), ([0, 0, 0], [0.22, 0, 0.012]), ([0, 0.08, 0], [0.22, 0, 0.012])]  # fmt: skip  # noqa: E501
    for detail in ("low", "high"):
        r = run(
            "solid_fem", shapes=shapes, fixed=[{"at": a, "size": b} for a, b in edges], E=2e9, nu=0.38, detail=detail,
            loads=[{"at": [0, 0, 0], "size": [0.22, 0.08, 0], "force": [0, 0, 176]}],
        )  # fmt: skip
        assert r["cube_side"] == NEAR(0.002) and r["max_displacement"] == NEAR(0.1833e-3, rel=0.03)
        assert r["displacement_error"] > 0.01


# ------------------------------------------------------------------ housing


def test_solver_cuts_small_pieces() -> None:
    model = ribs._Housing([0.1] * 3, 0.005, _seats(1, 1)[:0], "z-", _elastic(2e9, 0.3, 2e9, 1e9))
    groups = eng_fem._tree(np.round(_shell().xyz / 0.005).astype(int))
    assert model.n == [20, 20, 20]
    # a plane across a shell of 22 cubes cuts four walls two nodes thick, never a whole wall of 529
    assert max(len(g) for g, _ in groups) <= 180
    assert sorted(np.concatenate([g for g, _ in groups])) == list(range(len(_shell().xyz)))


def _shell() -> _Model:
    c = _elastic(2e9, 0.3, 2e9, 1e9)
    seat = [{"wall": "y-", "at": [0.05, 0.05], "d": 0.02, "force": [1.0, 0.0, 0.0]}]
    return ribs._Housing([0.1] * 3, 0.005, seat, "z-", c).model(1)


def test_ribs_go_where_the_wall_stretches() -> None:
    c = _elastic(2e9, 0.3, 2e9, 1e9)
    seat = [{"wall": "y-", "at": [0.05, 0.05], "d": 0.02, "force": [1.0, 0.0, 0.0]}]
    h = ribs._Housing([0.1] * 3, 0.005, seat, "z-", c)
    model = h.model(1)
    # every line along x stretched by 0.002, more on y+ : the energy of a full line is the square of the strain
    u = np.zeros(3 * len(model.xyz))
    u[0::3] = 0.002 * model.xyz[:, 0] * (1 + model.xyz[:, 1] / 0.11)
    rows = h.worth(model, u)
    assert all(wall != "z-" for _, wall, _, _ in rows)
    top = rows[0]
    assert top[1:3] == ("y+", 0) and top[0] == NEAR(0.004**2, rel=1e-6)
    low = max(v for v, wall, along, _ in rows if wall == "y-" and along == 0)
    assert low == NEAR(0.002**2, rel=1e-6)
    assert all(v < 1e-20 for v, _, along, _ in rows if along != 0 and v != 0) or all(v == 0 for v, _, along, _ in rows if along == 2)  # fmt: skip  # noqa: E501


def test_housing_report() -> None:
    p = dict(seats=_seats(50, 300), deflection_max=mm(0.4), **{**BOX, "load_type": "sustained"})
    r = run("housing_ribs", density=1100, **p)
    t = r["wall"]
    c = _elastic(2e9, 0.38, 2e9, 2e9 / 2.76)
    seats = [{"wall": w, "at": [0.04, 0.04], "d": 0.028, "force": f} for w, f in (("y-", [50.0, 300.0, 0.0]), ("y+", [-12.5, 0.0, 0.0]))]  # fmt: skip  # noqa: E501
    h = ribs._Housing([0.08] * 3, t, seats, "z-", c)
    for x in r["ribs"]:
        across = next(k[-1] for k in x if k.startswith("at_"))
        line = round(x["at_" + across] / t + 0.5)
        assert 0 <= line <= h.n[0] + 1
        h.ribs.append((x["wall"], "xyz".index(x["along"]), line, round(x["height"] / t)))
    model = h.model(max(1, round(8e-3 / t)))
    moves = h.seat_moves(model, eng_fem.solve(model))
    assert r["seat_moves"] == NEAR([2 * float(np.linalg.norm(m)) for m in moves]) and r[
        "mass"
    ] == NEAR(1100 * model.volume)
    side = moves[1] - moves[0]
    assert r["shaft_tilt_deg"] == NEAR(math.degrees(2 * math.hypot(side[0], side[2]) / h.outer[1]))
    assert r["safety"] == NEAR(10e6 / r["stress"]) and r["stress"] <= 10e6
    # first ribs beside the seat, and never one on the other
    for wall in {x["wall"] for x in r["ribs"]}:
        for axis in "xyz":
            places = sorted(
                x[k] for x in r["ribs"] if x["wall"] == wall for k in x if k == "at_" + axis
            )
            assert all(b - a > 2.9 * t for a, b in itertools.pairwise(places))
    first = [next(v for k, v in x.items() if k.startswith("at_")) for x in r["ribs"][:2]]
    assert all(abs(x - 0.04) < 0.014 + 2 * t for x in first)


def test_housing_seat_is_where_it_was_asked() -> None:
    c = _elastic(2e9, 0.3, 2e9, 1e9)
    seat = [{"wall": "x+", "at": [0.03, 0.06], "d": 0.02, "force": [0.0, 0.0, 1.0]}]
    h = ribs._Housing([0.1] * 3, 0.005, seat, "z-", c)
    model = h.model(2)
    where = h.areas[0].inside(model.xyz, 0.0)
    assert model.xyz[where].mean(axis=0)[1:] == NEAR([0.035, 0.065], abs=1.5e-3)
    assert model.xyz[where][:, 0].min() == NEAR(0.105)


def _seats(radial: float, axial: float) -> list[dict[str, Any]]:
    return [
        {"wall": "y-", "at": [mm(40), mm(40)], "d": mm(28), "force": [radial, axial, 0]},
        {"wall": "y+", "at": [mm(40), mm(40)], "d": mm(28), "force": [-radial / 4, 0, 0]},
    ]


BOX: dict[str, Any] = {
    "inside": [mm(80)] * 3,
    "base": "z-",
    **PLASTIC,
    "load_type": "short",
    "wall_min": mm(4),
}


def test_housing_ribs_against_axial_force() -> None:
    r = run("housing_ribs", seats=_seats(50, 300), deflection_max=mm(0.2), **BOX)
    assert r["ribs"] and r["saved"] > 0.05 and r["deflection"] <= 0.2e-3
    assert r["mass"] < r["plain_mass"] and r["wall"] < r["plain_wall"]
    # the loaded wall gets the first ribs, on the two sides of its seat
    first = r["ribs"][:2]
    assert {x["wall"] for x in first} == {"y-"}
    for x in r["ribs"]:
        assert x["height"] == NEAR(3 * r["wall"], rel=1e-9) and x["thickness"] == NEAR(r["wall"])


def test_housing_thin_enough_has_no_ribs() -> None:
    r = run("housing_ribs", seats=_seats(20, 0), deflection_max=mm(0.5), **BOX)
    assert r["ribs"] == [] and r["wall"] == NEAR(4e-3) and r["saved"] == 0
    # mass: shell, bosses, holes
    out, inn = 0.088, 0.080
    shell = out**3 - inn**3
    ring = (
        math.pi / 4 * (0.040**2 - 0.028**2) * 0.004
    )  # the boss is 8 mm long, 4 of them in the wall
    hole = math.pi / 4 * 0.028**2 * 0.004
    assert r["mass"] / 1270 == NEAR(shell + 2 * (ring - hole), rel=0.02)
    assert (
        "thinnest wall"
        in full("housing_ribs", seats=_seats(20, 0), deflection_max=mm(0.5), **BOX)["formatted"]
    )


def test_housing_agrees_with_a_finer_grid() -> None:
    c = _elastic(2e9, 0.38, 2e9, 2e9 / 2.76)
    seats = [{"wall": "y-", "at": [0.04, 0.04], "d": 0.028, "force": [50.0, 300.0, 0.0]}]
    h = ribs._Housing([0.08] * 3, 0.005, seats, "z-", c)
    h.ribs = [("y-", 2, 5, 3), ("y-", 2, 12, 3)]
    coarse = h.model(2)
    move = np.linalg.norm(h.seat_moves(coarse, eng_fem.solve(coarse))[0])
    shapes_model = h.model(2)
    assert shapes_model.h == 0.005
    # the same shapes with two cubes in each wall
    outer = h.outer
    shapes = [ribs._box([0, 0, 0], outer)]
    for line in (5, 12):
        shapes.append(ribs._box([line * 0.005, -0.015, 0], [0.005, 0.015, outer[2]]))
    shapes += [
        h._seat(seats[0], 0.015, False, 2),
        ribs._box([0.005] * 3, [x - 0.01 for x in outer], True),
        h._seat(seats[0], 0.0, True, 11),
    ]
    area = h._seat(seats[0], 0.01, False, 2)
    fine = _Model(
        shapes,
        [(ribs._box([0, 0, 0], [outer[0], outer[1], 0]), (0, 1, 2))],
        [(area, np.array([50.0, 300.0, 0.0]))],
        c,
        1000,
        np.zeros(3),
        side=0.0025,
    )
    u = eng_fem.solve(fine)
    again = np.linalg.norm(u.reshape(-1, 3)[area.inside(fine.xyz, 0.51 * 0.0025)].mean(axis=0))
    assert move == NEAR(again, rel=0.15)


def test_housing_seats_and_tilt() -> None:
    p = dict(seats=_seats(100, 50), deflection_max=mm(0.3), **BOX)
    r = run("housing_ribs", **p)
    assert len(r["seat_moves"]) == 2 and max(r["seat_moves"]) == NEAR(r["deflection"])
    assert 0 < r["shaft_tilt_deg"] < math.degrees(2 * 0.3 / 80)
    creep = run("housing_ribs", **{**p, "load_type": "sustained", "deflection_max": mm(0.6)})
    assert creep["wall"] == r["wall"] and creep["deflection"] == NEAR(2 * r["deflection"], rel=1e-6)


def test_housing_refusals() -> None:
    p = dict(seats=_seats(100, 50), **BOX)
    assert "three lengths" in bad("housing_ribs", **{**p, "inside": mm(80)})
    assert "not the base" in bad("housing_ribs", **{**p, "base": "y-"})
    assert "leaves its wall" in bad(
        "housing_ribs", **{**p, "seats": [{**_seats(1, 1)[0], "at": [mm(10), mm(40)]}]}
    )
    assert "leaves its wall" in bad(
        "housing_ribs", **{**p, "seats": [{**_seats(1, 1)[0], "at": [mm(40), mm(70)]}]}
    )
    assert "wall_min" in bad("housing_ribs", **{**p, "wall_max": mm(17)})
    assert "wall_min" in bad("housing_ribs", **{**p, "wall_min": mm(1.1)})
    assert "not zero" in bad("housing_ribs", **{**p, "seats": _seats(0, 0)})
    assert "1 to 8" in bad("housing_ribs", **{**p, "seats": []})
    assert "two places" in bad("housing_ribs", **{**p, "seats": [{**_seats(1, 1)[0], "force": 3}]})
    assert "No housing" in bad("housing_ribs", **{**p, "deflection_max": mm(0.0001)})
    assert "wall_min" in bad("housing_ribs", **{**p, "wall_min": mm(0.5)})


# ------------------------------------------------------------------ the moulded part


def test_part_rules_and_circle() -> None:
    r = run(
        "molded_part",
        plastic="abs",
        wall=mm(2),
        size=mm(100),
        height=mm(50),
        draft_deg=2,
        screw_d=mm(3),
    )
    assert (
        r["rib_thickness"] == NEAR(1e-3)
        and r["rib_height_max"] == NEAR(3e-3)
        and r["rib_spacing_min"] == NEAR(4e-3)
    )
    # circle of diameter D: on the rib axis, tangent to the far face and to the fillet of radius 0.25 mm
    big = r["joint_circle"]
    reach = math.hypot(0.5e-3 + 0.25e-3, 2e-3 + 0.25e-3 - big / 2)
    assert reach == NEAR(big / 2 + 0.25e-3, rel=1e-9)
    assert r["joint_cooling_ratio"] == NEAR((big / 2e-3) ** 2)
    assert r["draft_growth"] == NEAR(2 * 0.05 * math.tan(math.radians(2)))
    assert r["cavity_range"] == NEAR([0.1 / 0.996, 0.1 / 0.992]) and r["boss_d"] == NEAR(6e-3)
    assert r["boss_wall_max"] == NEAR(1.2e-3) and r["ok"]
    assert r["size_spread"] == NEAR(0.1 / 0.992 - 0.1 / 0.996)
    # at the edges of the ranges it is still good
    assert run("molded_part", plastic="ABS", wall=mm(3.56), rib=mm(0.6 * 3.56))["ok"] and run("molded_part", plastic="ABS", wall=mm(1.14))["ok"]  # fmt: skip  # noqa: E501
    assert run("molded_part", plastic="ABS", wall=mm(4), rib=mm(1))["rib_height_max"] == NEAR(3e-3)


def test_part_warnings() -> None:
    assert not run("molded_part", plastic="ABS", wall=mm(6))["ok"]
    assert "SINK" in full("molded_part", plastic="ABS", wall=mm(2), rib=mm(1.5))["formatted"]
    r = run("molded_part", plastic="PC", wall=mm(2), texture_depth=mm(0.0254), draft_deg=2)
    assert r["draft_min_deg"] == NEAR(2.5) and not r["ok"]
    assert "one of PP" in bad("molded_part", plastic="wood", wall=mm(2))
    assert "draft_deg" in bad("molded_part", plastic="PC", wall=mm(2), draft_deg=50)


def test_plastics_table() -> None:
    rows = molds.plastics()
    assert len(rows) == 22
    # Rosti: ABS 0.001 to 0.002 in, 2.5 to 3.5 short tons a square inch; PC 0.5 to 0.7 %
    assert rows["ABS"]["vent_mm"] == NEAR([0.0254, 0.0508]) and rows["ABS"]["cavity_MPa"] == NEAR(
        [34.5, 48.3], abs=0.05
    )
    assert rows["PC"]["shrinkage"] == [0.005, 0.007] and rows["PC"]["eject_C"] == 130
    for name, row in rows.items():
        for key, value in row.items():
            if isinstance(value, list):
                assert value[0] < value[1], (name, key)


# ------------------------------------------------------------------ vents


def test_vent_flow() -> None:
    w, h, land, p1, p2, t = 6e-3, 2e-5, 2e-3, 121_325.0, 101_325.0, 323.15
    mu = 1.96e-5
    # viscous compressible flow: the same mass through every section
    mass = w * h**3 / (12 * mu * land * 287.05 * t) * quad(lambda p: p, p2, p1)[0]
    assert molds._slot(w, h, land, p1, p2, t) == NEAR(mass * 287.05 * t / p1, rel=0.01)
    # wide open and short: sonic, 0.5787 of the speed of sound
    sonic = w * 2e-4 * 0.5787 * math.sqrt(1.4 * 287.05 * t)
    assert molds._slot(w, 2e-4, 1e-5, 5e5, 1e5, t) == NEAR(sonic, rel=1e-3)


def test_vents_number() -> None:
    p = dict(volume=[30, "cm3"], perimeter=mm(400), plastic="ABS")
    slow = run("mold_vents", time=20, **p)
    assert (
        slow["vents"] == 6
        and slow["depth"] == NEAR(0.0254e-3)
        and slow["relief_depth"] == NEAR(0.5e-3)
    )
    fast = run("mold_vents", time=0.5, **p)
    assert fast["vents"] == math.ceil(60e-6 / fast["flow_per_vent"]) and fast["spacing"] == NEAR(
        0.4 / fast["vents"]
    )
    assert (
        fast["vented_share"] == NEAR(fast["vents"] * 6.35 / 400)
        and run("mold_vents", time=5, depth=mm(0.0508), **p)["ok"]
    )
    assert (
        not run("mold_vents", time=5, width=mm(40), **p)["ok"]
        and run("mold_vents", time=5, width=mm(30), **p)["ok"]
    )
    pins = run("mold_vents", time=0.5, pins=4, pin_d=mm(5), pin_clearance=mm(0.04), **p)
    assert pins["pin_flow"] == NEAR(
        4 * molds._slot(math.pi * 5e-3, 2e-5, 3e-3, 121_325, 101_325, 323.15)
    )
    assert pins["vents"] == math.ceil((60e-6 - pins["pin_flow"]) / fast["flow_per_vent"])
    assert not run("mold_vents", time=0.02, **p)["ok"]
    deep = full("mold_vents", time=5, depth=mm(0.06), **p)
    assert (
        not deep["result"]["ok"]
        and "TOO DEEP" in deep["formatted"]
        and deep["result"]["relief_depth"] == NEAR(0.6e-3)
    )


def test_vents_refusals() -> None:
    p = dict(volume=[30, "cm3"], time=1, perimeter=mm(400))
    assert "params.plastic" in bad("mold_vents", **p)
    assert "no typical vent" in bad("mold_vents", plastic="SAN", **p)
    assert "overpressure" in bad("mold_vents", depth=mm(0.5), **p)


# ------------------------------------------------------------------ runners


def test_balanced_runners() -> None:
    p = dict(
        cavities=8, volume=[5, "cm3"], time=1, K=12_000, n=0.35, pressure=[15, "MPa"], step=mm(0.0001), d_min=mm(0.5),
        levels=[{"branches": 2, "length": mm(80)}, {"branches": 4, "length": mm(30)}],
    )  # fmt: skip
    r = run("mold_runners", density=900, **p)
    assert r["runner_drop"] == NEAR(15e6, rel=1e-3)
    one, two = r["levels"]
    assert (one["runners"], two["runners"]) == (2, 8)
    assert two["d"] == NEAR(one["d"] / 4 ** (1 / 3), rel=1e-3) and one["shear_rate"] == NEAR(
        two["shear_rate"], rel=1e-2
    )
    q, rad = 20e-6, one["d"] / 2
    rate = (3 * 0.35 + 1) / 0.35 * q / (math.pi * rad**3)
    assert one["drop"] == NEAR(2 * 12_000 * rate**0.35 * 0.08 / rad)
    volume = math.pi / 4 * (2 * 0.08 * one["d"] ** 2 + 8 * 0.03 * two["d"] ** 2)
    assert r["runner_volume"] == NEAR(volume) and r["runner_mass"] == NEAR(900 * volume)
    assert r["waste_share"] == NEAR(volume / (volume + 40e-6))


def test_gates() -> None:
    p = dict(
        volume=[10, "cm3"],
        time=1,
        K=12_000,
        n=0.3,
        pressure=[15, "MPa"],
        levels=[{"branches": 1, "length": mm(50)}],
        wall=mm(2),
    )
    edge = run("mold_runners", gate="edge", shear_max=20_000, **p)
    h, w = edge["gate_thickness"], edge["gate_width"]
    assert (
        h == NEAR(1e-3)
        and edge["gate_shear_rate"] == NEAR(20_000)
        and w == NEAR(3.2 / 0.3 * 10e-6 / (20_000 * h * h))
    )
    assert edge["gate_drop"] == NEAR(2 * 12_000 * 20_000**0.3 * 0.75e-3 / h) and edge["ok"]
    assert run("mold_runners", gate="edge", **p)["gate_width"] == NEAR(2e-3)
    slow, quick = (run("mold_runners", gate="edge", **{**p, "time": x}) for x in (2, 0.5))
    assert quick["gate_shear_rate"] == NEAR(4 * slow["gate_shear_rate"])
    assert quick["levels"][0]["shear_rate"] * quick["levels"][0]["d"] ** 3 == NEAR(4 * slow["levels"][0]["shear_rate"] * slow["levels"][0]["d"] ** 3)  # fmt: skip  # noqa: E501
    assert not run("mold_runners", gate="edge", shear_max=5_000, **p)["ok"]
    pin = run("mold_runners", gate="pin", **p)
    assert pin["gate_d"] == NEAR(1e-3) and pin["gate_shear_rate"] == NEAR(
        1.9 / 0.3 * 10e-6 / (math.pi * 0.5e-3**3)
    )
    assert not run("mold_runners", gate="pin", gate_share=0.9, **p)["ok"]
    assert not run("mold_runners", gate="tunnel", shear_max=100, **p)["ok"]
    assert "0.25 to 0.75" in bad("mold_runners", gate="edge", gate_share=0.1, **p)
    assert "0.3 to 0.75" in bad("mold_runners", gate="tunnel", gate_share=0.26, **p)


def test_unequal_paths() -> None:
    paths = [{"length": mm(100), "volume": [10, "cm3"]}, {"length": mm(40), "volume": [4, "cm3"]}]
    r = run("mold_runners", K=12_000, n=0.3, time=1, d_ref=mm(5), paths=paths)
    for d, x in zip(r["diameters"], ((0.1, 10e-6), (0.04, 4e-6)), strict=True):
        rate = 1.9 / 0.3 * x[1] / (math.pi * (d / 2) ** 3)
        assert 2 * 12_000 * rate**0.3 * x[0] / (d / 2) == NEAR(r["drop"])
    late = run("mold_runners", K=12_000, n=0.3, time=2, d_ref=mm(5), paths=paths)
    assert late["drop"] == NEAR(r["drop"] / 2**0.3)
    assert r["diameters"][0] == NEAR(5e-3) and r["unbalance"] == NEAR(2.5 * 2.5**0.3)


def test_runners_refusals() -> None:
    p = dict(
        volume=[10, "cm3"],
        time=1,
        K=12_000,
        pressure=[15, "MPa"],
        levels=[{"branches": 2, "length": mm(50)}],
    )
    assert "give 2 gates" in bad("mold_runners", n=0.3, cavities=4, **p)
    assert "params.n" in bad("mold_runners", n=3, cavities=2, **p)
    assert "params.levels" in bad("mold_runners", n=0.3, **{**p, "levels": 3})
    assert "params.paths" in bad("mold_runners", n=0.3, paths=[{}], **p)


# ------------------------------------------------------------------ cooling


def _grid(q: float, s: float, deep: float, d: float, k: float, n: int = 90) -> tuple[float, float]:
    """Finite differences on half a pitch: even flux above, insulated behind, the channel at 0. Mean and spread of the face."""
    h = s / 2 / n
    nx, nz = n + 1, round(3 * deep / h) + 1
    x, z = np.meshgrid(np.arange(nx) * h, np.arange(nz) * h, indexing="ij")
    hole = x**2 + (z - deep) ** 2 <= (d / 2) ** 2
    rows, cols, vals, b = [], [], [], np.zeros(nx * nz)
    for i in range(nx):
        for j in range(nz):
            a = i * nz + j
            if hole[i, j]:
                rows.append(a), cols.append(a), vals.append(1.0)
                continue
            wx, wz = (0.5 if i in (0, nx - 1) else 1.0), (0.5 if j in (0, nz - 1) else 1.0)
            total = 0.0
            for u, v, w in ((i - 1, j, wz), (i + 1, j, wz), (i, j - 1, wx), (i, j + 1, wx)):
                if 0 <= u < nx and 0 <= v < nz:
                    rows.append(a), cols.append(u * nz + v), vals.append(-w * k)
                    total += w * k
            rows.append(a), cols.append(a), vals.append(total)
            if j == 0:
                b[a] = q * h * wx
    face = spsolve(sp.csr_matrix((vals, (rows, cols))), b).reshape(nx, nz)[:, 0]
    return float(np.trapezoid(face) / (nx - 1)), float(face[-1] - face[0])


@pytest.mark.parametrize(("d", "s", "deep"), [(8, 24, 20), (10, 50, 20), (8, 40, 12)])
def test_cavity_temperature_against_a_grid(d: float, s: float, deep: float) -> None:
    r = run(
        "mold_cooling",
        power=1500,
        area=[200, "cm2"],
        channel_d=mm(d),
        pitch=mm(s),
        depth=mm(deep),
        k_mold=29,
        T_water=20,
    )
    film = r["heat_flux"] * s * 1e-3 / (math.pi * d * 1e-3 * r["h"])
    mean, spread = _grid(75_000, s * 1e-3, deep * 1e-3, d * 1e-3, 29)
    assert r["T_surface"] - 20 - r["water_rise"] / 2 - film == NEAR(mean, rel=0.03)
    assert r["T_spread"] == NEAR(spread, rel=0.15)


def test_cooling_water() -> None:
    p = dict(area=[200, "cm2"], channel_d=mm(10), k_mold=29, T_water=20)
    r = run("mold_cooling", power=500, **p)
    assert r["reynolds"] == NEAR(10_000) and r["channel_length"] == NEAR(0.02 / 0.03)
    assert r["water_rise"] == NEAR(500 / (998.2 * 4180 * r["flow"]), rel=1e-3)
    # Gnielinski at Re 10000, Pr 7.0: Nu 80 to 82
    assert r["h"] * 0.01 / 0.598 == NEAR(80.5, rel=0.03)
    much = run("mold_cooling", power=20_000, **p)
    assert much["water_rise"] == NEAR(3.0) and not much["ok"]
    half = run("mold_cooling", power=500, circuits=2, **p)
    assert half["channel_length"] == NEAR(r["channel_length"] / 2)
    v = r["flow"] / (math.pi / 4 * 1e-4)
    assert r["pressure_drop"] == NEAR(
        0.0315 * r["channel_length"] / 0.01 * 998.2 * v * v / 2, rel=0.02
    )
    slow = full("mold_cooling", power=500, flow=[1, "L/min"], **p)
    assert not slow["result"]["ok"] and any("turbulent" in w for w in slow["warnings"])
    two = run("mold_cooling", power=20_000, circuits=2, **p)
    assert two["flow"] == NEAR(10_000 / (998.2 * 4180 * 3), rel=1e-3) and two["reynolds"] > 10_000
    small = run("mold_cooling", power=500, **{**p, "channel_d": mm(6)})
    speed = small["flow"] / (math.pi / 4 * 36e-6)
    assert small["pressure_drop"] == NEAR(
        0.0315 * small["channel_length"] / 0.006 * 998.2 * speed**2 / 2, rel=0.02
    )
    calm = run("mold_cooling", power=50, flow=[0.5, "L/min"], **p)
    speed = calm["flow"] / (math.pi / 4 * 1e-4)
    assert calm["pressure_drop"] == NEAR(
        32 * 1.0016e-3 * speed * calm["channel_length"] / 1e-4, rel=0.01
    )
    assert calm["h"] == NEAR(3.66 * 0.5928 / 0.01, rel=0.01)
    hot = r["T_surface"]
    assert run("mold_cooling", power=500, T_wall_max=hot + 1, **p)["ok"]
    assert not run("mold_cooling", power=500, T_wall_max=hot - 1, **p)["ok"]
    assert not run("mold_cooling", power=500, spread_max=0.9 * r["T_spread"], **p)["ok"]
    assert "pitch above" in bad("mold_cooling", power=500, pitch=mm(9), **p)
    assert "T_water" in bad("mold_cooling", power=500, **{**p, "T_water": 120})


# ------------------------------------------------------------------ plates, ejectors, press

STEEL: dict[str, Any] = {"E": [205, "GPa"], "yield": [900, "MPa"]}
POCKET: dict[str, Any] = {
    "pressure": [40, "MPa"],
    "length": mm(100),
    "width": mm(64),
    "depth": mm(40),
    **STEEL,
}


@pytest.mark.parametrize(
    ("a", "b", "h", "t", "opening"),
    [
        (100, 64, 40, 20, 109.8),
        (60, 60, 40, 20, 33.4),
        (150, 80, 25, 25, 44.9),
        (80, 40, 60, 20, 117.9),
        (250, 150, 60, 50, 103.8),
    ],
)
def test_side_wall_against_solid_fem(
    a: float, b: float, h: float, t: float, opening: float
) -> None:
    """Openings in micrometres computed with solid_fem, detail high, on a quarter of the pocket."""
    r = run(
        "mold_plates",
        deflection_max=mm(1),
        side_wall=mm(t),
        **{**POCKET, "length": mm(a), "width": mm(b), "depth": mm(h)},
    )
    assert 0.94 < r["side_deflection"] * 1e6 / opening < 1.62
    assert r["insert_length"] == NEAR((a + 2 * t) * 1e-3) and r["insert_width"] == NEAR(
        (b + 2 * t) * 1e-3
    )


def test_side_wall_formula() -> None:
    press, h, a, b, t, e, g = 40e6, 0.04, 0.12, 0.08, 0.025, 205e9, 79e9
    ei = e * t**3 / 12
    # strip fixed below: bending, shear, and the turn of its foot (O'Donnell), twice
    foot = press * h * h / 2
    strip = press * h**4 / 8 / ei + 1.2 * press * h * h / 2 / (g * t)
    strip += 2 * (
        16.67 * foot * (1 - 0.09) / (math.pi * e * t**2) * h + 0.7 * press * h / (e * t) * h
    )
    # closed frame: the corners turn by the same angle on both sides
    la, lb = a + t, b + t
    corner = float(np.linalg.solve([[la / 2 + lb / 2]], [press * (la**3 + lb**3) / 24])[0])
    frame = (
        (5 * press * la**4 / 384 - corner * la**2 / 8) / ei
        + 1.2 * press * la**2 / 8 / (g * t)
        + press * b / 2 / (e * t) * a / 2
    )
    move, stress = molds._side(press, h, a, b, e, g, t)
    assert move == NEAR(strip * frame / (strip + frame)) and corner >= press * la**2 / 8 - corner
    assert stress == NEAR(6 / t**2 * max(foot * frame, corner * strip) / (strip + frame))


def test_least_side_wall() -> None:
    r = run("mold_plates", plastic="ABS", **POCKET)
    t = r["side_wall"]
    assert r["side_deflection"] <= 0.0254e-3 == r["deflection_max"] and r["ok"]
    assert not run("mold_plates", plastic="ABS", side_wall=[t - 1e-3, "m"], **POCKET)["ok"]
    assert (
        run("mold_plates", plastic="ABS", **{**POCKET, "length": mm(64), "width": mm(100)})[
            "side_wall"
        ]
        == t
    )


def test_support_plate_beam() -> None:
    r = run(
        "mold_plates",
        deflection_max=mm(0.05),
        span=mm(140),
        plate_width=mm(200),
        support=mm(60),
        **POCKET,
    )
    i, load, e = 0.2 * 0.06**3 / 12, 40e6 * 0.1, 205e9

    def moment(x: float) -> float:
        inside = max(0.0, x - 0.038)
        return load * 0.064 / 2 * x - load * inside**2 / 2

    bend = 2 * quad(lambda x: moment(x) * x / 2 / (e * i), 0, 0.07, points=[0.038])[0]
    shear = 1.2 / (e / 2.6 * 0.2 * 0.06) * moment(0.07)
    assert r["support_deflection"] == NEAR(bend + shear, rel=1e-6)
    assert r["support_stress"] == NEAR(moment(0.07) * 0.03 / i)


def test_pillars_and_parting_face() -> None:
    p = dict(
        deflection_max=mm(0.05),
        span=mm(140),
        plate_width=mm(200),
        spacer=mm(70),
        pillar_rows=1,
        pillars=2,
        **POCKET,
    )
    r = run("mold_plates", pillar_d=mm(50), **p)
    stress = 128e3 / (math.pi / 4 * 0.05**2)
    assert (
        r["pillar_force"] == NEAR(128e3)
        and r["pillar_stress"] == NEAR(stress)
        and r["pillar_shortening"] == NEAR(stress * 0.07 / 205e9)
    )
    assert r["pillar_shortening"] < r["support_deflection"] <= 0.05e-3
    assert (
        r["support"]
        < run("mold_plates", deflection_max=mm(0.05), span=mm(140), plate_width=mm(200), **POCKET)[
            "support"
        ]
    )
    assert not run("mold_plates", pillar_d=mm(50), support=[r["support"] - 1e-3, "m"], **p)["ok"]
    weak_steel = {**POCKET, "yield": [200, "MPa"]}
    strong = run("mold_plates", deflection_max=mm(1), **weak_steel)
    assert (
        strong["side_stress"]
        <= 100e6
        < run("mold_plates", deflection_max=mm(1), safety=1, **weak_steel)["side_stress"]
        <= 200e6
    )
    assert "pillars alone" in bad("mold_plates", pillar_d=mm(25), **p)
    face = run(
        "mold_plates", plastic="ABS", clamp_force=[300, "kN"], contact_area=[60, "cm2"], **POCKET
    )
    assert (
        face["contact_pressure"] == NEAR(50e6)
        and face["opening_force"] == NEAR(256e3)
        and face["ok"]
    )
    weak = full(
        "mold_plates", plastic="ABS", clamp_force=[200, "kN"], contact_area=[60, "cm2"], **POCKET
    )
    assert not weak["result"]["ok"] and "OPENS" in weak["formatted"]
    assert "give deflection_max" in bad("mold_plates", **POCKET)
    assert "No side_wall" in bad("mold_plates", deflection_max=mm(0.0000001), **POCKET)


def test_ejector_pins() -> None:
    p = dict(
        force=2000, pins=6, pin_length=mm(120), strength_hot=[10, "MPa"], wall=mm(2.5), **STEEL
    )
    r = run("mold_ejectors", height=mm(40), **p)
    d, push = r["pin_d"], 2000 / 6
    assert r["ok"] and r["stroke"] == NEAR(0.045) and r["push"] == NEAR(push)
    assert r["contact_pressure"] == NEAR(push / (math.pi / 4 * d * d)) and r[
        "punching_stress"
    ] == NEAR(push / (math.pi * d * 2.5e-3))
    thin_wall = {**p, "wall": mm(0.5)}
    assert run("mold_ejectors", **thin_wall)["punching_stress"] <= 10e6 / math.sqrt(3) * (1 + 1e-9)
    assert not run("mold_ejectors", pin_d=mm(30), **{**thin_wall, "force": 2000 * 30 / 12})["ok"]
    smaller = run("mold_ejectors", pin_d=[d - 0.5e-3, "m"], **p)
    assert not smaller["ok"]
    # Euler for a thin pin, Johnson for a thick one
    thin = run("mold_ejectors", pin_d=mm(3), ends="pinned", **p)
    assert thin["buckling_force"] == NEAR(math.pi**2 * 205e9 * math.pi / 64 * 0.003**4 / 0.12**2)
    thick = run("mold_ejectors", pin_d=mm(12), ends="pinned", **p)
    lam = 0.12 / 0.003
    assert thick["buckling_force"] == NEAR(
        900e6 * (1 - 900e6 * lam**2 / (4 * math.pi**2 * 205e9)) * math.pi / 4 * 0.012**2
    )
    loaded = run("mold_ejectors", pin_d=mm(3), cavity_pressure=[100, "MPa"], **p)
    assert loaded["buckling_safety"] == NEAR(
        loaded["buckling_force"] / (100e6 * math.pi / 4 * 0.003**2)
    )
    assert "No pin within" in bad("mold_ejectors", **{**p, "force": 1e7})


def test_press_choice() -> None:
    p = dict(
        clamp_force=[300, "kN"],
        shot_volume=[45, "cm3"],
        mold_width=mm(200),
        mold_height=mm(250),
        mold_thickness=mm(250),
        part_height=mm(40),
    )
    need = run("mold_press", **p)
    assert need["clamp_needed"] == NEAR(300e3 / 0.9) and need["opening_needed"] == NEAR(0.13)
    assert need["shot_volume_range"] == NEAR([45e-6 / 0.8, 45e-6 / 0.2])
    assert run("mold_press", plates="three", runner_height=mm(50), **p)["opening_needed"] == NEAR(
        0.24
    )
    good = {
        "name": "B",
        "clamp": [400, "kN"],
        "shot_volume": [100, "cm3"],
        "barrel_volume": [180, "cm3"],
    }
    rows = [
        {**good, "name": "C", "clamp": [900, "kN"]},
        good,
        {**good, "name": "1", "clamp": [320, "kN"]},
        {**good, "name": "2", "shot_volume": [50, "cm3"]},
        {**good, "name": "3", "shot_volume": [500, "cm3"]},
        {**good, "name": "4", "tie_bars": [mm(150), mm(180)]},
        {**good, "name": "5", "mold_thickness": [mm(100), mm(200)]},
        {**good, "name": "6", "opening": mm(100)},
    ]
    r = run("mold_press", presses=rows, cycle=20, **p)
    assert (
        r["press"] == "B"
        and r["presses"][1]["residence_time"] == NEAR(80)
        and r["presses"][1]["shot_share"] == NEAR(0.45)
    )
    reasons = [x["why_not"] for x in r["presses"][2:]]
    assert reasons == [
        ["clamp force"],
        ["shot too large"],
        ["shot too small"],
        ["tie bars"],
        ["mould thickness"],
        ["opening"],
    ]
    assert "none fits" in full("mold_press", presses=rows[2:], **p)["formatted"]
    assert "unknown" in bad("mold_press", presses=[{"size": 3}], **p)
    assert "shot_range" in bad("mold_press", shot_range=0.5, **p)


# ------------------------------------------------------------------ printing (D205)


def test_housing_infill_is_two_skins_and_a_core() -> None:
    q = dict(seats=_seats(20, 20), deflection_max=mm(1), **{**BOX, "wall_min": mm(5)})
    full_, light = run("housing_ribs", **q), run("housing_ribs", fill=0.3, shell=mm(1), **q)
    assert full_["wall"] == light["wall"] == NEAR(5e-3)
    assert light["mass"] == NEAR(full_["mass"] * (0.4 + 0.6 * 0.3))
    assert light["deflection"] == NEAR(full_["deflection"] / (0.4 + 0.6 * 0.09)) and light["stress"] == NEAR(full_["stress"] / 0.454)  # fmt: skip  # noqa: E501
    # skins that fill the wall: solid
    assert run("housing_ribs", fill=0.3, shell=mm(2.5), **q)["mass"] == NEAR(full_["mass"])


def test_wall_infill_counts_the_mass() -> None:
    p = dict(a=mm(80), b=mm(80), F=300, deflection_max=mm(0.3), load_type="short", **PLASTIC)
    solid, light = run("ribbed_wall", **p), run("ribbed_wall", fill=0.2, shell=mm(1.2), **p)
    t = light["plain_wall"]
    assert t >= solid["plain_wall"]
    assert light["plain_mass"] == NEAR(0.0064 * 1270 * (2.4e-3 + 0.2 * (t - 2.4e-3)))
    assert light["deflection"] <= 0.3e-3 and light["mass"] <= light["plain_mass"]


def test_ribs_without_supports() -> None:
    p = dict(seats=_seats(50, 300), deflection_max=mm(0.2), **BOX)
    r = run("housing_ribs", print_axis="z", **p)
    assert r["ribs"] and all(x["along"] == "z" or x["wall"] == "z+" for x in r["ribs"])
    side = run("housing_ribs", print_axis="-y", **p)
    assert all(x["along"] == "y" or x["wall"] == "y-" for x in side["ribs"])
    free = run("housing_ribs", print_axis="z", supports=True, **p)
    assert any(x["along"] != "z" and x["wall"] != "z+" for x in free["ribs"])
    assert "without supports" in str(full("housing_ribs", print_axis="z", **p)["warnings"])


def test_layers_turned_with_the_part() -> None:
    """The same box printed along y, and turned so that the same side grows along z: same movements, same pull on the layers."""
    a = {"inside": [mm(60), mm(100), mm(80)], "base": "x-", "wall_min": mm(5), "load_type": "short", "deflection_max": mm(1), "E_z": [1000, "MPa"]}  # fmt: skip  # noqa: E501
    one = run("housing_ribs", print_axis="y", seats=[{"wall": "x+", "at": [mm(40), mm(30)], "d": mm(20), "force": [70, 50, 20]}], **a, **PLASTIC)  # fmt: skip  # noqa: E501
    b = {**a, "inside": [mm(60), mm(80), mm(100)]}
    two = run("housing_ribs", print_axis="z", seats=[{"wall": "x+", "at": [mm(30), mm(40)], "d": mm(20), "force": [70, 20, 50]}], **b, **PLASTIC)  # fmt: skip  # noqa: E501
    for key in ("deflection", "stress", "layer_tension", "mass"):
        assert one[key] == NEAR(two[key], rel=1e-6), key
    assert one["layer_safety"] == NEAR(15e6 / one["layer_tension"])
    other = run("housing_ribs", print_axis="x", seats=[{"wall": "x+", "at": [mm(40), mm(30)], "d": mm(20), "force": [70, 50, 20]}], **a, **PLASTIC)  # fmt: skip  # noqa: E501
    assert abs(other["deflection"] / one["deflection"] - 1) > 0.02


def test_layers_square_to_x() -> None:
    a = {
        "wall_min": mm(5),
        "load_type": "short",
        "deflection_max": mm(1),
        "E_z": [1000, "MPa"],
        **PLASTIC,
    }
    seat = {"d": mm(20), "force": [20, 50, 70]}
    one = run("housing_ribs", print_axis="x", inside=[mm(100), mm(80), mm(60)], base="z-", seats=[{"wall": "z+", "at": [mm(30), mm(40)], **seat}], **a)  # fmt: skip  # noqa: E501
    turned = [{"wall": "x+", "at": [mm(40), mm(30)], "d": mm(20), "force": [70, 50, 20]}]
    two = run(
        "housing_ribs",
        print_axis="z",
        inside=[mm(60), mm(80), mm(100)],
        base="x-",
        seats=turned,
        **a,
    )
    for key in ("deflection", "stress", "layer_tension", "mass"):
        assert one[key] == NEAR(two[key], rel=1e-6), key


def test_weak_layers_ask_for_more() -> None:
    p = dict(
        seats=_seats(50, 300), deflection_max=mm(3), ribs_max=1, **{**BOX, "strength_z": [2, "MPa"]}
    )
    weak = run("housing_ribs", print_axis="z", **p)
    strong = run("housing_ribs", print_axis="z", **{**p, "strength_z": [30, "MPa"]})
    assert weak["mass"] > strong["mass"] and weak["layer_tension"] <= 1e6 < strong["layer_tension"]


def test_softness_across_the_layers() -> None:
    p = dict(seats=_seats(100, 50), deflection_max=mm(1), **BOX)
    usual = run("housing_ribs", print_axis="z", **p)
    assert usual["deflection"] == NEAR(
        run("housing_ribs", print_axis="z", E_z=[1640, "MPa"], **p)["deflection"]
    )
    same = run("housing_ribs", print_axis="z", E_z=[2000, "MPa"], **p)
    assert same["deflection"] == NEAR(run("housing_ribs", **p)["deflection"], rel=1e-9) and usual["deflection"] > same["deflection"]  # fmt: skip  # noqa: E501
    assert "needs print_axis" in bad("housing_ribs", E_z=[1, "GPa"], **p) and "needs print_axis" in bad("housing_ribs", supports=True, **p)  # fmt: skip  # noqa: E501
    assert "0.2 to 1.5" in bad("housing_ribs", print_axis="z", E_z=[100, "MPa"], **p) and "fill" in bad("housing_ribs", fill=0.01, **p)  # fmt: skip  # noqa: E501
    sheet = dict(material="bambu_petg_basic", inside=[mm(80)] * 3, base="z-", seats=_seats(50, 20), deflection_max=mm(1), wall_min=mm(4))  # fmt: skip  # noqa: E501
    assert run("housing_ribs", print_axis="z", **sheet)["layer_safety"] > 0
