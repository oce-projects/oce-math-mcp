"""Devices outdoors and on leaning vehicles (D206): lean and its sensors, switch, sealed box, sealed cables."""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest

from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v064.json").read_text(encoding="utf-8"))
G = 9.80665


def mm(x: float) -> list[Any]:
    return [x, "mm"]


def kmh(x: float) -> list[Any]:
    return [x, "km/h"]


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


def test_project() -> None:
    q = next(
        x
        for x in json.loads(
            (ROOT / "src/oce_math_mcp/data/projects.json").read_text(encoding="utf-8")
        )
        if x["id"] == "motorcycle_lean_lights"
    )
    text = full("project_run", id=q["id"], values={x["name"]: x["example"] for x in q["inputs"]})[
        "formatted"
    ]
    assert "every part of the ride good" in text and "NOT good" not in text and "WRONG" not in text and "not enough" not in text.lower()  # fmt: skip  # noqa: E501


# ------------------------------------------------------------------ lean


def test_sensors_by_turning_vectors() -> None:
    """Accelerations and turn written in the axes of the road, then turned into those of the motorcycle."""
    v, radius, crown, high = 60 / 3.6, 50.0, 0.09, 0.6
    r = run("lean_sensing", speed=kmh(60), radius=radius, tire_radius=crown, cog_height=high)
    lean = math.radians(r["lean_deg"])
    # road: y to the inside of the curve, z down; the specific force holds the rider up and pushes to the inside
    force, turn = np.array([v * v / radius, -G]), np.array([0.0, v / radius])
    right, down = (
        np.array([math.cos(lean), math.sin(lean)]),
        np.array([-math.sin(lean), math.cos(lean)]),
    )
    assert abs(r["accel_side"]) == NEAR(abs(force @ right)) and r["accel_down"] == NEAR(
        -(force @ down)
    )
    assert r["gyro_pitch_deg"] == NEAR(math.degrees(turn @ right)) and r["gyro_yaw_deg"] == NEAR(
        math.degrees(turn @ down)
    )
    assert r["accel_lean_deg"] == NEAR(
        math.degrees(math.atan2(abs(r["accel_side"]), r["accel_down"]))
    )
    assert r["gyro_lean_deg"] == NEAR(r["lean_deg"]) and r["turn_rate_deg"] == NEAR(
        math.degrees(v / radius)
    )
    # the moments about the point where the round tyre touches are in balance
    contact = np.array([-crown * 0.0, 0.0])
    centre = np.array([(high - crown) * math.sin(lean), -(crown + (high - crown) * math.cos(lean))])
    arm = centre - contact
    assert arm[0] * G - (-arm[1]) * v * v / radius == NEAR(0, abs=1e-9)
    thin = run("lean_sensing", speed=kmh(60), radius=radius)
    assert (
        thin["lean_deg"] == NEAR(math.degrees(math.atan(v * v / G / radius)))
        and abs(thin["accel_side"]) < 1e-12
    )
    back = run(
        "lean_sensing", speed=kmh(60), lean_deg=r["lean_deg"], tire_radius=crown, cog_height=high
    )
    assert back["radius"] == NEAR(radius, rel=1e-6)


def test_zero_of_the_gyroscope() -> None:
    r = run("lean_sensing", speed=kmh(60), lean_deg=20, gyro_bias_deg=0.5)
    q, y = r["gyro_pitch_deg"], r["gyro_yaw_deg"]
    worst = max(
        abs(math.degrees(math.atan2(q + a, y + b)) - 20) for a in (-0.5, 0.5) for b in (-0.5, 0.5)
    )
    assert r["gyro_error_deg"] == NEAR(worst) and worst > 1
    assert "Give radius" in bad("lean_sensing", speed=kmh(60)) and "below 65" in bad(
        "lean_sensing", speed=kmh(60), lean_deg=70
    )
    assert "tire_radius" in bad("lean_sensing", speed=kmh(60), lean_deg=7, tire_radius=0.4)


RIDE = [
    {"time": 5, "speed": kmh(50)},
    {"time": 15, "speed": kmh(50), "lean_deg": 25},
    {"time": 5, "speed": kmh(50)},
    {"time": 10, "speed": kmh(90), "lean_deg": -30},
]
LEVELS: dict[str, Any] = {"on_deg": 12, "off_deg": 8}


def test_the_ratio_of_the_rates_works_and_the_accelerometer_does_not() -> None:
    good = run("lean_switch", ride=RIDE, **LEVELS)
    assert good["ok"] and good["switches"] == 3 and good["error_deg"] < 3
    assert [x["light"] for x in good["parts"]] == ["none", "right", "none", "left"]
    lost = run("lean_switch", ride=RIDE, method="complementary", **LEVELS)
    assert (
        not lost["ok"]
        and lost["parts"][1]["kept"] < 0.5
        and abs(lost["parts"][1]["estimate_deg"]) < 5
    )
    blind = run("lean_switch", ride=RIDE, method="accelerometer", **LEVELS)
    assert not blind["ok"] and blind["parts"][1]["kept"] == 0 and blind["switches"] == 0
    assert (
        "WRONG in part 2"
        in full("lean_switch", ride=RIDE, method="accelerometer", **LEVELS)["formatted"]
    )


def test_clean_sensors_give_the_exact_lean() -> None:
    clean = dict(gyro_bias_deg=1e-9, gyro_noise_deg=1e-9, vibration=1e-9)
    r = run("lean_switch", ride=RIDE, **clean, **LEVELS)
    assert r["error_deg"] < 0.02
    # from 25 to 8 degrees at 40 a second, then the delay and a little of the filter
    assert 0.425 + 0.15 <= r["parts"][2]["after"] <= 0.425 + 0.15 + 0.9
    assert r["parts"][2]["late"] == NEAR(r["parts"][2]["after"] - 0.425, abs=0.02)
    # 25 degrees at 40 a second: 12 degrees after 0.3 s, then the delay
    slow = run("lean_switch", ride=RIDE, delay=0.4, **clean, **LEVELS)
    assert slow["parts"][1]["late"] - r["parts"][1]["late"] == NEAR(0.25, abs=0.03)
    assert r["parts"][1]["after"] == NEAR(0.3 + 0.15, abs=0.08)
    quick = run("lean_switch", ride=RIDE, roll_rate_deg=80, **clean, **LEVELS)
    assert quick["parts"][1]["after"] == NEAR(0.15 + 0.15, abs=0.08)


def test_no_light_when_it_stands_or_leans_little() -> None:
    stand = run("lean_switch", ride=[{"time": 20, "speed": 0, "lean_deg": -15}], **LEVELS)
    assert (
        stand["ok"]
        and stand["switches"] == 0
        and stand["parts"][0]["estimate_deg"] == NEAR(-15, abs=1)
    )
    little = run(
        "lean_switch",
        ride=[{"time": 5, "speed": kmh(50)}, {"time": 20, "speed": kmh(50), "lean_deg": 5}],
        **LEVELS,
    )
    assert little["ok"] and little["switches"] == 0
    between = run("lean_switch", ride=[{"time": 9, "speed": kmh(50), "lean_deg": 10}], **LEVELS)
    assert between["parts"][0]["light"] == "either" and between["ok"]
    # a motorway curve turns slowly: 2 degrees a second is the limit under which it does not count as a curve
    fast = [{"time": 5, "speed": kmh(130)}, {"time": 10, "speed": kmh(130), "lean_deg": 20}]
    assert (
        run("lean_switch", ride=fast, **LEVELS)["ok"]
        and not run("lean_switch", ride=fast, turn_min_deg=10, **LEVELS)["ok"]
    )
    assert not run("lean_switch", ride=RIDE, late_max=0.1, **LEVELS)["ok"]


def test_switch_refusals() -> None:
    assert "params.ride" in bad("lean_switch", ride=[], **LEVELS) and "flickers" in bad("lean_switch", ride=RIDE, on_deg=8, off_deg=12)  # fmt: skip  # noqa: E501
    assert "ride 1" in bad("lean_switch", ride=[{"time": 5, "lean": 3}], **LEVELS)
    assert "-60 to 60" in bad("lean_switch", ride=[{"time": 5, "lean_deg": 70}], **LEVELS)
    assert "900 s" in bad("lean_switch", ride=[{"time": 1000}], **LEVELS) and "tau" in bad("lean_switch", ride=RIDE, tau=0.001, **LEVELS)  # fmt: skip  # noqa: E501


# ------------------------------------------------------------------ box

BOX: dict[str, Any] = {
    "inside": [mm(90), mm(60), mm(30)],
    "material": "PETG",
    "E": [2000, "MPa"],
    "strength": [40, "MPa"],
}


def test_plate_of_the_box() -> None:
    from oce_math_mcp.tools.eng_outdoor import _plate

    # Roark, plate on its edges, nu 0.3: square and sides 1.4 to 1
    for a, beta, alpha in ((1.0, 0.2874, 0.0444), (1.4, 0.4530, 0.0770)):
        move, stress = _plate(1e4, a, 1.0, 2e9, 0.02, 0.3)
        assert move == NEAR(alpha * 1e4 / (2e9 * 0.02**3), rel=0.01) and stress == NEAR(
            beta * 1e4 / 0.02**2, rel=0.01
        )
        assert _plate(1e4, 1.0, a, 2e9, 0.02, 0.3) == NEAR((move, stress))


def test_sealed_box_pressures_and_heat() -> None:
    r = run("sealed_box", wall=mm(4), depth=1.5, power=0.8, T_ambient=50, T_seal=20, T_cold=5, screws=6, parts_volume=[40, "cm3"], **BOX)  # fmt: skip  # noqa: E501
    water = 998 * G * 1.5
    assert r["crush_pressure"] == NEAR(water + 101_325 * 15 / 293.15)
    outer, inner = (
        2 * (98 * 68 + 68 * 38 + 38 * 98) * 1e-6,
        2 * (90 * 60 + 60 * 30 + 30 * 90) * 1e-6,
    )
    hot = 50 + 0.8 / (8 * outer) + 0.8 * 0.004 / (0.2 * math.sqrt(outer * inner))
    assert r["T_inside"] == NEAR(hot) and r["burst_pressure"] == NEAR(101_325 * (hot - 20) / 293.15)
    assert r["lid_force"] == NEAR(r["burst_pressure"] * 0.0054) and r["force_per_screw"] == NEAR(
        r["lid_force"] / 6
    )
    assert r["water_sucked"] == NEAR((162e-6 - 40e-6) * (hot - 5) / (hot + 273.15)) and r["outside"] == NEAR([0.098, 0.068, 0.038])  # fmt: skip  # noqa: E501
    assert r["gasket_length"] == NEAR(0.3 + 2 * math.pi * 0.004)
    # the lid is the largest plate; twice its movement for creep
    d = 2e9 * 0.004**3 / 12 / (1 - 0.38**2)
    one = sum(
        16
        * r["crush_pressure"]
        / (math.pi**6 * d)
        * (-1) ** ((m + n) // 2 - 1)
        / (m * n * ((m / 0.09) ** 2 + (n / 0.06) ** 2) ** 2)
        for m in range(1, 30, 2)
        for n in range(1, 30, 2)
    )
    assert r["deflection"] == NEAR(2 * one, rel=1e-4)


def test_sealed_box_choices() -> None:
    p = dict(depth=1.5, power=0.8, T_ambient=50, **BOX)
    closed, open_ = run("sealed_box", **p), run("sealed_box", vent=True, **p)
    assert (
        closed["ok"] and open_["ok"] and open_["wall"] <= closed["wall"] and open_["lid_force"] == 0
    )
    assert open_["crush_pressure"] == NEAR(998 * G * 1.5) and closed["wall"] / 0.4e-3 == NEAR(
        round(closed["wall"] / 0.4e-3)
    )
    assert not run("sealed_box", **{**p, "wall": [closed["wall"] - 0.4e-3, "m"]})["ok"]
    assert not run(
        "sealed_box",
        wall=mm(1.2),
        deflection_max=mm(50),
        **{**p, "depth": 0.01, "strength": [900, "MPa"]},
    )["ok"]
    assert (
        not run("sealed_box", **{**p, "power": 5})["ok"]
        and run("sealed_box", T_max=100, **{**p, "power": 5})["ok"]
    )
    weak = run("sealed_box", deflection_max=mm(20), **{**p, "strength": [12, "MPa"]})
    assert (
        weak["stress"] <= 3e6
        and weak["wall"] > run("sealed_box", deflection_max=mm(20), **p)["wall"]
    )
    # in the sun the pressure from inside can be the larger one
    sun = run("sealed_box", wall=mm(4), **{**p, "depth": 0.1, "T_ambient": 80, "T_cold": 20})
    assert sun["burst_pressure"] > sun["crush_pressure"]
    assert (
        sun["deflection"]
        > run("sealed_box", wall=mm(4), **{**p, "depth": 0.1, "T_ambient": 40, "T_cold": 20})[
            "deflection"
        ]
    )
    assert "three lengths" in bad("sealed_box", **{**p, "inside": 3}) and "in this order" in bad(
        "sealed_box", T_cold=30, **p
    )
    assert "larger than the box" in bad("sealed_box", parts_volume=[200, "cm3"], **p)
    assert "No wall" in bad("sealed_box", **{**p, "depth": 5000})


# ------------------------------------------------------------------ cables


def test_cable_seal() -> None:
    p = dict(bond=[0.5, "MPa"], pull=15, pressure=[20, "kPa"])
    r = run("cable_seal", cables=[mm(2.4)] * 5, density=1100, **p)
    hole, free = r["hole"], math.pi / 4 * (r["hole"] ** 2 - 5 * 0.0024**2)
    # five cables on a ring, 2 mm from each other and from the hole
    ring = (hole - 0.0024 - 0.004) / 2
    assert 2 * ring * math.sin(math.pi / 5) == NEAR(0.0024 + 0.002)
    assert r["length"] == NEAR(1e-3 * math.ceil(4 * 15 / (math.pi * 2.4 * 0.5)))
    assert r["compound"] == NEAR(free * r["length"]) and r["compound_mass"] == NEAR(
        1100 * r["compound"]
    )
    assert r["pull_safety"] == NEAR(math.pi * 0.0024 * r["length"] * 5e5 / 15)
    assert r["push_safety"] == NEAR(math.pi * hole * r["length"] * 5e5 / (2e4 * free)) and r["ok"]
    one = run("cable_seal", cables=[mm(6)], **p)
    assert one["hole"] == NEAR(0.010) and one["length"] == NEAR(0.018)
    assert run("cable_seal", cables=[mm(2)], **{**p, "pull": 1})["length"] == NEAR(0.008)
    deep = run(
        "cable_seal",
        cables=[mm(10)],
        hole=mm(60),
        bond=[0.05, "MPa"],
        pull=0.1,
        pressure=[1, "MPa"],
    )
    assert deep["push_safety"] == NEAR(4, rel=0.01)
    assert not run("cable_seal", cables=[mm(6)], length=mm(10), **p)["ok"]
    assert "too small" in bad("cable_seal", cables=[mm(6)], hole=mm(7), **p) and "params.cables" in bad("cable_seal", cables=3, **p)  # fmt: skip  # noqa: E501


@pytest.mark.parametrize("count", [2, 3, 6, 7, 12, 20])
def test_cables_fit_in_the_hole(count: int) -> None:
    r = run("cable_seal", cables=[mm(3)] * count, bond=1e6)
    wide = 5.0  # cable and gap
    room = (r["hole"] * 1e3 - 3 - 4) / 2  # largest radius of a centre
    if count < 7:
        places = [
            (room * math.cos(2 * math.pi * k / count), room * math.sin(2 * math.pi * k / count))
            for k in range(count)
        ]
    else:  # hexagonal rows, the best of some shifts
        best: list[tuple[float, float]] = []
        for dx in np.linspace(0, wide, 11):
            for dy in np.linspace(0, wide, 11):
                grid = [(wide * (i + 0.5 * (j % 2)) + dx, wide * math.sqrt(3) / 2 * j + dy) for i in range(-9, 9) for j in range(-9, 9)]  # fmt: skip  # noqa: E501
                inside = [q for q in grid if math.hypot(*q) <= room + 1e-9]
                best = max(best, inside, key=len)
        places = best
    assert len(places) >= count
    gaps = [math.dist(a, b) for i, a in enumerate(places) for b in places[:i]]
    assert min(gaps) >= wide - 1e-6
