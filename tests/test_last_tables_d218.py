"""Movements and heat of a frame, teeth of clocks, last tables of the handbooks (D218)."""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest

from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v073.json").read_text(encoding="utf-8"))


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


def rpm(x: float) -> list[Any]:
    return [x, "rpm"]


def MPa(x: float) -> list[Any]:
    return [x, "MPa"]


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples(op: str) -> None:
    for p in EXAMPLES[op]:
        r = full(op, **p)
        assert r["formatted"] and r["formula_used"]
        assert r["result"].get("ok", True) is True, r["formatted"]


BAR = {"E": 210e9, "A": 2e-3, "I": 8e-6}


def test_frame_with_a_support_that_settles() -> None:
    # propped cantilever, 4 m: the prop goes down by 5 mm
    p = dict(
        nodes=[[0, 0], [4, 0]],
        members=[[1, 2]],
        supports=[[1, 1, 1, 1], [2, 0, 1, 0]],
        settlements=[[2, 0, -5e-3, 0]],
        **BAR,
    )
    r = run("frame", **p)
    pull = 3 * 210e9 * 8e-6 * 5e-3 / 64
    assert (
        r["reactions"][1][2] == NEAR(-pull)
        and r["moment_max"][0] == NEAR(4 * pull)
        and r["strain_energy"] == NEAR(pull * 5e-3 / 2)
        and r["displacements"][1][1] == NEAR(-5e-3)
    )
    # the same beam with a load gives the sum of the two cases
    load = {k: v for k, v in p.items() if k != "settlements"} | {"member_loads": [[1, 0, -3000]]}
    both = run("frame", settlements=[[2, 0, -5e-3, 0]], **load)
    assert both["reactions"][1][2] == NEAR(run("frame", **load)["reactions"][1][2] - pull) and run(
        "frame", **load
    )["reactions"][1][2] == NEAR(3 / 8 * 12000)
    # a support that turns: 4 E I / L at its foot
    turn = run(
        "frame",
        nodes=[[0, 0], [4, 0]],
        members=[[1, 2]],
        supports=[[1, 1, 1, 1], [2, 1, 1, 1]],
        settlements=[[1, 0, 0, 0.01]],
        **BAR,
    )
    assert turn["reactions"][0][3] == NEAR(4 * 210e9 * 8e-6 / 4 * 0.01) and turn["reactions"][1][
        3
    ] == NEAR(2 * 210e9 * 8e-6 / 4 * 0.01)
    # a structure that is determinate moves without stress
    free = run(
        "frame",
        nodes=[[0, 0], [4, 0]],
        members=[[1, 2]],
        supports=[[1, 1, 1, 0], [2, 0, 1, 0]],
        settlements=[[2, 0, -0.01, 0]],
        **BAR,
    )
    assert free["moment_max"][0] == NEAR(0, abs=1e-3) and free["strain_energy"] == NEAR(0, abs=1e-6)


def test_frame_with_heat() -> None:
    hot = dict(nodes=[[0, 0], [3, 4]], members=[[1, 2]], dT=50, alpha=12e-6, **BAR)
    held = run("frame", supports=[[1, 1, 1, 1], [2, 1, 1, 1]], **hot)
    force = 210e9 * 2e-3 * 12e-6 * 50
    assert (
        held["axial"][0] == NEAR([-force, -force])
        and held["strain_energy"] == NEAR(force**2 * 5 / (2 * 210e9 * 2e-3))
        and held["reactions"][0][1:3] == NEAR([0.6 * force, 0.8 * force])
    )
    loose = run("frame", supports=[[1, 1, 1, 1]], **hot)
    assert (
        loose["displacements"][1][:2] == NEAR([3 * 6e-4, 4 * 6e-4])
        and loose["axial"][0] == NEAR([0, 0], abs=1e-4)
        and loose["strain_energy"] == NEAR(0, abs=1e-6)
    )
    # portal with hinged feet, heated beam: thrust from the flexibility of the half frame
    h, span, e, i = 3.0, 6.0, 210e9, 8e-6
    portal = run(
        "frame",
        nodes=[[0, 0], [0, h], [span, h], [span, 0]],
        members=[[1, 2], [2, 3], [3, 4]],
        supports=[[1, 1, 1, 0], [4, 1, 1, 0]],
        dT=[0, 40, 0],
        alpha=12e-6,
        E=e,
        A=10.0,
        I=i,
    )
    thrust = 12e-6 * 40 * span / (2 * h**3 / (3 * e * i) + h**2 * span / (e * i))
    assert abs(portal["reactions"][0][1]) == NEAR(thrust, rel=1e-4) and portal["moment_max"][
        1
    ] == NEAR(thrust * h, rel=1e-4)
    space = run(
        "frame",
        nodes=[[0, 0, 0], [0, 0, 2]],
        members=[[1, 2]],
        supports=[[1, 1, 1, 1, 1, 1, 1], [2, 1, 1, 1, 1, 1, 1]],
        dT=50,
        alpha=12e-6,
        E=210e9,
        A=2e-3,
        Iy=8e-6,
        Iz=8e-6,
        J=1e-6,
        nu=0.3,
        settlements=[[2, 0, 0, 1e-3, 0, 0, 0]],
    )
    assert space["axial"][0][0] == NEAR(210e9 * 2e-3 * (5e-4 - 6e-4))
    for q, word in (
        (dict(dT=5, alpha=None), "needs alpha"),
        (dict(dT=None, alpha=1e-5), "counts with dT"),
        (dict(dT=[1, 2], alpha=1e-5), "one for each member"),
        (dict(dT=None, alpha=None, settlements=[[2, 0, 0.1, 0]]), "held by a support"),
    ):
        assert word in bad(
            "frame",
            supports=[[1, 1, 1, 1]],
            **{k: v for k, v in {**hot, **q}.items() if v is not None},
        ), q


def test_clock_teeth() -> None:
    r = run("cycloidal_teeth", m=mm(1), z_wheel=60, z_pinion=10, count=15)
    big, small = 30.0, 5.0
    face = np.array(r["face"]) * 1e3
    assert (
        np.linalg.norm(face[0]) == NEAR(big)
        and abs(math.atan2(face[0][1], face[0][0])) * 2 * big == NEAR(r["wheel_tooth"] * 1e3)
        and r["wheel_outside"] * 500 == NEAR(float(np.linalg.norm(face[-1])))
    )
    assert (
        r["C"] == NEAR(0.035)
        and r["ratio"] == 6
        and r["wheel_tooth"] + r["pinion_leaf"] + r["play"] == NEAR(math.pi * 1e-3)
    )
    # law of the teeth: the normal at each point of the face, turned until it passes through the pitch point, touches there a radius of the pinion  # noqa: E501
    fine = (
        np.array(run("cycloidal_teeth", m=mm(1), z_wheel=60, z_pinion=10, count=400)["face"]) * 1e3
    )
    for k in (50, 150, 300):
        tangent = fine[k + 1] - fine[k - 1]
        normal = np.array([tangent[1], -tangent[0]]) / np.linalg.norm(tangent)
        # where the normal line cuts the pitch circle of the wheel
        b = float(fine[k] @ normal)
        cuts = [
            fine[k] + s * normal
            for s in np.roots([1, 2 * b, float(fine[k] @ fine[k]) - big**2]).real
        ]
        pitch = min(cuts, key=lambda q: np.linalg.norm(q - fine[k]))
        # put the pitch point on the line of the axes, the axis of the pinion at 35 mm
        a = -math.atan2(pitch[1], pitch[0])
        turn = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        touch, line = turn @ fine[k], turn @ tangent
        arm = touch - [big + small, 0]
        assert (
            abs(arm[0] * line[1] - arm[1] * line[0]) / np.linalg.norm(arm) / np.linalg.norm(line)
            < 2e-3
        ), k
    assert (
        "fewer than 10" in str(full("cycloidal_teeth", m=1, z_wheel=60, z_pinion=8)["warnings"])
        and "no room" in bad("cycloidal_teeth", m=1, z_wheel=60, z_pinion=10, pinion_thickness=2.7)
        and "radial only"
        in str(full("cycloidal_teeth", m=1, z_wheel=60, z_pinion=12, rolling_share=0.4)["warnings"])
    )
    assert run("drawing_symbols", group="cnc", search="G83")["symbols"][0]["means"].startswith(
        "Q is the peck"
    ) and run("design_rules", topics=["treatments"])


def row(**p: Any) -> dict[str, Any]:
    return run("material_data", **p)["rows"][0]


def test_steel_for_pressure_with_the_temperature() -> None:
    p = dict(name="P265GH", size=mm(10))
    cold, hot = row(**p), row(T=[300, "C"], **p)
    assert (
        cold["yield"] == 265e6
        and hot["yield_at_T"] == NEAR(173e6)
        and row(T=[275, "C"], **p)["yield_at_T"] == NEAR((188 + 173) / 2 * 1e6)
    )
    assert (
        row(name="P265GH", size=mm(30))["yield"] == 255e6
        and "173 MPa at 300 C" in full("material_data", T=[300, "C"], **p)["formatted"]
    )
    assert (
        "creeps" in str(full("material_data", T=[380, "C"], **p)["warnings"])
        and "creeps" not in str(full("material_data", T=[370, "C"], **p)["warnings"])
        and "table goes from" in bad("material_data", T=[800, "C"], **p)
        and "only for steels" in bad("material_data", name="POM", T=50)
    )
    assert 18e6 < row(name="white metal ASTM B23 grade 1", T=90)["yield_at_T"] < 30.3e6


def test_last_rows_of_the_catalogue() -> None:
    w = row(name="Tungsten")
    assert (
        w["density_kg_m3"] == NEAR(19300, rel=5e-3)
        and w["boiling_C"] > 5000
        and row(name="Zinc")["boiling_C"] == NEAR(907, abs=2)
        and row(name="Oganesson")["atomic_number"] == 118
    )
    data = json.loads(
        (ROOT / "src/oce_math_mcp/data/engineering_materials.json").read_text(encoding="utf-8")
    )["rows"]
    numbers = {r["atomic_number"]: r["name"] for r in data if "atomic_number" in r}
    assert (
        sorted(numbers) == list(range(1, 119))
        and numbers[26] == "Iron"
        and numbers[29] == "Copper"
        and numbers[13] == "Aluminium"
    )
    for r in data:
        assert r.get("melting_C", -300) <= r.get("boiling_C", 1e9) + 0.5 or r["name"] in (
            "Arsenic",
            "Helium",
        ), r["name"]
        assert r.get("melting_C", -300) <= r.get("liquidus_C", 1e9), r["name"]
        if r["group"] == "zinc coating":
            # the mass on two sides and the micrometres on one agree: 7.14 g for each m2 and um
            assert r["coating_g_m2"] / 2 / 7.14 == NEAR(r["coating_um"], rel=0.05), r["name"]
    co = [
        (r["condition"], r["density_kg_m3"])
        for r in data
        if r["group"] == "hard metal"
        and "cobalt" in r.get("condition", "")
        and "density_kg_m3" in r
    ]
    assert (
        all(13e3 < d < 15.7e3 for _, d in co)
        and len(co) >= 8
        and row(name="DX51D")["tensile"] == 270e6
        and row(group="fibre")["tensile"] > 3e9
    )
    assert run("material_select", goal="light_stiff_beam", count=50)["hold"] and not any(
        m["group"] in ("fibre", "hard metal", "element")
        for m in run("material_select", goal="light_stiff_tie", count=99)["materials"]
    )


def test_last_tables_of_parts() -> None:
    r = run("part_size", standard="ISO 15973", size="4.8x10 Al")
    assert r["hole"] == NEAR(4.9e-3) and r["grip_min"] < r["grip_max"] and r["shear"] == 2230
    u = run("part_size", standard="DIN 76", size="M10")
    assert u["outside_d"] < 0.01 < u["inside_d"] and u["width"] == NEAR(3.5 * u["pitch"], rel=0.05)
    ba = run("part_size", standard="BA", size="4BA")
    assert ba["pitch"] == NEAR(0.9**4 * 1e-3, rel=0.01) and ba["outside"] == NEAR(
        6 * (0.9**4) ** 1.2 * 1e-3, rel=0.01
    )
    assert (
        run("part_size", standard="DIN 34810", size="M5")["torque"] == NEAR(0.5)
        and run("part_size", standard="Spindle preload", size="7010C")["light_preload"]
        < run("part_size", standard="Spindle preload", size="7010C")["heavy_preload"]
    )
