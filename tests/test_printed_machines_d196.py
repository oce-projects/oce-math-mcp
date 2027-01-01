"""Standard parts, printed gearboxes, solid finite elements and filaments (D196).

Compared with: internal gears of the KHK reference (pair 16/24, limits for rings of 50 and 200 teeth); tooth temperatures of
Pogacnik and Tavcar (POM on PA6, VDI 2736 with its own factors); exact
solutions of beams, bars and a plate with a hole; statics and a
contact sampled along its path; tables read on two different pages.
"""

from __future__ import annotations

import json
import math
from itertools import pairwise
from typing import Any

import numpy as np
import pytest

from oce_math_mcp.tools.eng_filaments import families, filaments, softening
from oce_math_mcp.tools.eng_gearbox import _Ring, loss_factor
from oce_math_mcp.tools.eng_standard_parts import key_for, parts
from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v055.json").read_text(encoding="utf-8"))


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
        assert r["formula_used"] and r["formatted"]


# ------------------------------------------------------------------ motors and keys


def test_motor_faces() -> None:
    r = run("motor_frame", frame="NEMA 23", torque=2)
    assert r["bolt_square"] == NEAR(0.04714) and r["pilot"] == NEAR(0.0381)
    assert r["bolt_circle"] == NEAR(
        2.625 * 0.0254, rel=1e-3
    )  # the standard gives the circle in inches
    assert r["bolt_force"] * 4 * r["bolt_circle"] / 2 == NEAR(2)
    for size, circle in (("17", 1.725), ("34", 3.875), ("42", 4.95)):
        assert run("motor_frame", frame="NEMA" + size)["bolt_circle"] == NEAR(
            circle * 0.0254, rel=1e-3
        )
    b5 = run("motor_frame", frame="PAM 90")
    assert (b5["bolt_circle"], b5["pilot"], b5["flange"], b5["shaft"]) == NEAR(
        (0.165, 0.13, 0.2, 0.024)
    )
    assert (b5["key_b"], b5["key_h"], b5["shaft_over_key"]) == NEAR((0.008, 0.007, 0.027))
    b14 = run("motor_frame", frame="IEC 71", mount="B14")
    assert b14["thread"] == "M6" and b14["bolt_circle"] == NEAR(0.085)
    foot = run("motor_frame", frame="90S", mount="B3")
    assert foot["foot_B"] == NEAR(0.1) and run("motor_frame", frame="90L", mount="B3")[
        "foot_B"
    ] == NEAR(0.125)
    assert run("motor_frame", frame="NEMA23", shaft=mm(8))["shaft"] == NEAR(0.008)
    assert "B14" in bad("motor_frame", frame="IEC 200", mount="B14")
    assert "90S" in bad("motor_frame", frame="IEC 90", mount="B3")
    assert "mount" in bad("motor_frame", frame="NEMA23", mount="B5")
    assert "NEMA" in bad("motor_frame", frame="999")


def test_table_of_motors_is_consistent() -> None:
    for name, row in parts()["iec"].items():
        d, _, circle, pilot, outside, hole, _ = row[:7]
        assert d < pilot < circle - hole and circle + hole < outside + 1e-9, name
        assert key_for(d / 1e3) is not None
    for name, (width, side, pilot, shaft, _, hole) in parts()["nema"].items():
        assert shaft < pilot < side * math.sqrt(2) - hole and side + hole < width, name


def test_keys_of_din_6885() -> None:
    edges = parts()["keys"]
    assert all(a[1] == b[0] for a, b in pairwise(edges))
    for _, _, _, h, t1, t2 in edges:
        assert 0 < t1 + t2 - h <= 0.45  # the play above the key
    assert key_for(0.012)["b"] == NEAR(0.004) and key_for(0.0121)["b"] == NEAR(0.005)  # type: ignore[index]
    assert key_for(0.006) is None and key_for(0.111) is None
    r = run("key_joint", d=mm(19), T=10, p_allow=[20, "MPa"])
    assert (
        r["key_length"] in [x / 1e3 for x in parts()["key_lengths"]]
        and r["bearing_pressure"] <= 20e6
    )
    useful = r["key_length"] - 0.006
    assert r["bearing_pressure"] == NEAR(2 * 10 / 0.019 / (0.0025 * useful))
    shorter = max(x for x in parts()["key_lengths"] if x / 1e3 < r["key_length"] - 1e-9) / 1e3
    assert 2 * 10 / 0.019 / (0.0025 * (shorter - 0.006)) > 20e6
    old = run("key_joint", d=0.03, T=120, b=0.008, h=0.007, l=0.04)
    assert (
        old["bearing_pressure"] == NEAR(2 * 120 / 0.03 / (0.0035 * 0.04))
        and "key_length" not in old
    )
    assert "b and h" in bad("key_joint", d=mm(5), T=1) and "b and h" in bad(
        "key_joint", d=mm(20), T=1, h=mm(6)
    )


# ------------------------------------------------------------------ screws


def test_screws_and_room_for_the_tool() -> None:
    r = run("screw_space", size="M8")
    assert (r["head_width"], r["hole"], r["tap_hole"]) == NEAR((0.013, 0.009, 0.00675))
    assert r["tool_diameter"] == NEAR(0.0185) and r["wall_distance"] == NEAR(0.0185 / 2 + 0.001)
    assert r["screw_distance"] == NEAR((0.0185 + 0.016) / 2 + 0.001)
    wide = run("screw_space", size="M8", tool="open", gap=mm(2))
    assert wide["wall_distance"] == NEAR(2.2 * 0.013 / 2 + 0.002)
    s = run("screw_space", size="M5", head="socket", material="aluminium", fit="fine")
    assert (s["counterbore"], s["key_size"], s["hole"], s["thread_length"]) == NEAR(
        (0.0095, 0.004, 0.0053, 0.01)
    )
    assert run("screw_space", size="M6", head="countersunk")["countersink"] == NEAR(0.01344)
    assert "key turns" in bad("screw_space", size="M8", tool="key")
    assert "M7" not in bad("screw_space", size="M7") and "no button" in bad(
        "screw_space", size="M20", head="button"
    )


def test_screw_tables_grow_and_fit_together() -> None:
    last: dict[str, list[float]] = {}
    for name, row in parts()["screws"].items():
        d = float(name[1:])
        fine, medium, coarse = row["holes"]
        assert d < fine < medium < coarse
        assert (
            row["hex"][1] >= row["hex"][0] / math.cos(math.pi / 6) * 0.93 and row["washer"][0] > d
        )
        assert row["nut"][0] == row["hex"][0]
        if "counterbore" in row:
            assert row["counterbore"] > row.get("socket", row.get("low_head"))[0]
        for k in ("hex", "nut", "washer", "socket", "button", "countersunk", "low_head"):
            if k in row:
                assert k not in last or row[k][0] > last[k][0], (name, k)
                last[k] = row[k]
    for table in parts()["sockets"].values():
        sizes = [(float(s), d) for s, d in table.items()]
        assert all(d > s * 1.15 for s, d in sizes) and all(a[1] <= b[1] for a, b in pairwise(sizes))


# ------------------------------------------------------------------ bearings, seals, rings


def test_bearings() -> None:
    r = run("bearing_size", designation="6001-2RS")
    assert (r["d"], r["D"], r["width"]) == NEAR((0.012, 0.028, 0.008)) and r["C"] > r["C0"]
    assert run("bearing_size", designation="lm8uu")["D"] == NEAR(0.015)
    assert run("bearing_size", designation=608)["d"] == NEAR(0.008)
    some = run("bearing_size", d=mm(10), D_max=mm(30), C_needed=2000)
    assert some["designation"] == "6000" and set(some["others"]) == {"6200"}
    assert "Bores" in bad("bearing_size", d=mm(11)) and "not in the table" in bad(
        "bearing_size", designation="6999"
    )
    assert "alone" in bad("bearing_size", designation="608", d=mm(8))
    for name, (d, big, w, c, c0) in parts()["bearings"].items():
        assert d < big and w < big and 0 < c0 < c, name
        if len(name) == 4 and int(name[2:]) >= 4:
            assert d == 5 * int(name[2:]), name


def test_lip_seal_friction_and_limits() -> None:
    r = run("lip_seal", d=mm(30), n=[1500, "rpm"], count=2)
    v = math.pi * 0.03 * 25
    assert r["speed"] == NEAR(v) and r["power_loss"] == NEAR(2 * math.pi * 0.03 * 150 * 0.3 * v)
    assert r["D"] == NEAR(0.042) and run("lip_seal", d=mm(30), D=mm(52), n=[10, "rpm"])[
        "D"
    ] == NEAR(0.052)
    hot = full("lip_seal", d=mm(60), n=[4000, "rpm"])
    assert hot["result"]["ok"] is False and any("FKM" in w for w in hot["warnings"])
    assert run("lip_seal", d=mm(60), n=[4000, "rpm"], material="FKM")["ok"] is True
    assert "Shafts" in bad("lip_seal", d=mm(13), n=[10, "rpm"])


def test_circlip_in_printed_plastic() -> None:
    r = run("circlip", bore=mm(21), Re=[45, "MPa"], edge=mm(3))
    area = math.pi / 4 * (0.022**2 - 0.021**2)
    groove, collar = 45e6 * area / 1.2 / 2, math.pi * 0.022 * 0.003 * 0.577 * 45e6 * 0.5 / 2 / 2
    assert r["groove_load"] == NEAR(min(groove, collar))
    thin = run("circlip", bore=mm(21), Re=[45, "MPa"], edge=mm(1.5))
    assert thin["groove_load"] == NEAR(collar / 2)
    assert run("circlip", bore=mm(21), Re=[45, "MPa"], edge=mm(1.5), layers="flat")[
        "groove_load"
    ] == NEAR(min(groove, collar))
    steel = run("circlip", bore=mm(21), Re=[355, "MPa"])
    assert steel["groove_load"] == NEAR(355e6 * area / 1.2 / 2) and "edge" not in steel
    assert "at least 1.5" in bad("circlip", bore=mm(21), Re=[45, "MPa"], edge=mm(1))


# ------------------------------------------------------------------ internal gears and planetary sets


def test_internal_pair_of_the_khk_reference() -> None:
    """Module 3, 16 and 24 teeth, x2 = 0.5: 31.0937 deg, 13.1683 mm, tips 54 and 69 mm, roots 40.5 and 82.5 mm."""
    r = run("internal_gear", m=mm(3), z1=16, z2=24, x2=0.5)
    assert r["working_angle_deg"] == NEAR(31.0937, abs=2e-4) and r["a"] == NEAR(0.0131683, abs=1e-7)
    assert (r["da1"], r["da2"], r["df1"], r["df2"]) == NEAR((0.054, 0.069, 0.0405, 0.0825))
    assert r["ok"] is True


@pytest.mark.parametrize(("z2", "least", "most"), [(50, 22, 41), (200, 18, 192)])
def test_interference_limits_of_the_khk_table(z2: int, least: int, most: int) -> None:
    def good(z1: int, key: str) -> bool:
        return _Ring(1e-3, z1, z2, 0, 0, math.radians(20)).checks()[key]

    assert good(least, "involute_ok") and not good(least - 1, "involute_ok")
    assert good(most, "trochoid_ok") and not good(most + 1, "trochoid_ok")


def test_internal_gear_messages() -> None:
    w = full("internal_gear", m=mm(1), z1=18, z2=54)
    assert w["result"]["ok"] is False and any("INVOLUTE" in x for x in w["warnings"])
    assert run("internal_gear", m=mm(1), z1=18, z2=54, ring_tip=0.8)["ok"] is True
    near = full("internal_gear", m=mm(1), z1=47, z2=50)
    assert near["result"]["trochoid_ok"] is False and any("TROCHOID" in x for x in near["warnings"])
    assert "more teeth" in bad("internal_gear", m=mm(1), z1=30, z2=30)
    assert "base circle" in bad("internal_gear", m=mm(1), z1=12, z2=24)
    assert run("internal_gear", m=mm(1), z1=25, z2=60, backlash=mm(0.2))["thinning_each"] == NEAR(
        1e-4
    )


@pytest.mark.parametrize("ratio", [3, 4, 5, 7, 10])
def test_planetary_sets_can_be_assembled(ratio: float) -> None:
    r = run(
        "planetary_design", ratio=ratio, m=mm(1), planets=3, T_in=2, n=[900, "rpm"], tolerance=0.05
    )
    for s in [r, *r.get("others", [])]:
        zs, zp, zr = s["z_sun"], s["z_planet"], s["z_ring"]
        assert (
            zr == zs + 2 * zp
            and (zs + zr) % 3 == 0
            and abs((1 + zr / zs) / ratio - 1) <= 0.05 + 1e-9
        )
        gap = (zs + zp) * math.sin(math.pi / 3) - (zp + 2)
        assert gap > 0
    # every planet sits in teeth of sun and ring at the same time
    zs, zr = r["z_sun"], r["z_ring"]
    for i in range(3):
        turn = 2 * math.pi * i / 3
        assert math.cos((zs + zr) * turn) == NEAR(1)
    assert r["T_out"] == NEAR(2 * r["ratio"] * r["efficiency"]) and r["T_ring"] == NEAR(
        r["T_out"] - 2
    )
    # power: what enters less what the teeth lose
    w = 900 * math.pi / 30
    assert r["T_out"] * r["carrier_speed"] * math.pi / 30 == NEAR(2 * w * r["efficiency"])
    assert r["planet_speed"] * r["z_planet"] == NEAR((900 - r["carrier_speed"]) * zs)
    assert r["planet_pin_force"] == NEAR(2 * 2 * 1.1 / (3 * zs * 0.5e-3))


def test_planetary_limits() -> None:
    assert "2 stages of about 5" in bad("planetary_design", ratio=25, m=mm(1))
    assert "No set" in bad("planetary_design", ratio=5, m=mm(2), ring_max=mm(40))
    w = full("planetary_design", z_sun=18, z_planet=28, m=mm(1), planets=3)
    assert w["result"]["ok"] is False and any("do not go in" in x for x in w["warnings"])
    w = full("planetary_design", z_sun=18, z_planet=60, m=mm(1), planets=4)
    assert w["result"]["ok"] is False and any("touch" in x for x in w["warnings"])
    assert "ratio" in bad("planetary_design", m=mm(1))


# ------------------------------------------------------------------ plastic gears

TEST_GEAR: dict[str, Any] = {
    "m": mm(1),
    "b": mm(6),
    "z1": 20,
    "z2": 20,
    "material1": "custom",
    "E1": [2.8, "GPa"],
    "strength1": [65, "MPa"],
    "softening1": 150,
    "lubrication": "dry",
    "mu": 0.18,
    "cycles": 1e6,
}


@pytest.mark.parametrize(
    ("rpm", "torque", "published"),
    [
        (600, 0.59, 61 - 7),
        (600, 0.82, 80 - 14),
        (840, 0.42, 59 - 12),
        (840, 0.59, 65 - 8),
        (840, 0.82, 87 - 17),
        (1176, 0.42, 60 - 11),
        (1176, 0.59, 78 - 18),
        (1646, 0.30, 61 - 18),
        (1646, 0.42, 73 - 21),
        (1646, 0.59, 89 - 26),
        (2305, 0.30, 76 - 31),
        (2305, 0.42, 87 - 33),
    ],
)
def test_tooth_temperature_of_published_tests(rpm: float, torque: float, published: float) -> None:
    """Measured temperature and difference of the VDI 2736 calculation with friction 0.18 (Pogacnik and Tavcar, table 5)."""
    r = run("plastic_gear", **TEST_GEAR, T1=torque, n1=[rpm, "rpm"])
    assert r["root_temperature_1"] == NEAR(published, abs=5)


def test_root_stress_of_the_same_gears() -> None:
    """17.6 MPa at 0.30 N m in the article, with the factors of DIN 3990; here those of ISO 6336."""
    r = run("plastic_gear", **TEST_GEAR, T1=0.3, n1=[1176, "rpm"], K_A=1)
    assert r["root_stress_1"] / 1.2 / 1e6 == NEAR(17.6, rel=0.15)


def test_loss_factor_against_a_sampled_contact() -> None:
    """Sliding speed times force along the path of contact, the load shared by the pairs that touch."""
    z1, z2, al = 20, 41, math.radians(20)
    rb1, rb2 = z1 / 2 * math.cos(al), z2 / 2 * math.cos(al)
    pb = math.pi * math.cos(al)
    e1 = (math.sqrt((z1 / 2 + 1) ** 2 - rb1**2) - rb1 * math.tan(al)) / pb
    e2 = (math.sqrt((z2 / 2 + 1) ** 2 - rb2**2) - rb2 * math.tan(al)) / pb
    s = np.linspace(-e2, e1, 200001)
    pairs = 1 + (s + 1 <= e1) + (s - 1 >= -e2)
    slide = np.abs(s) * pb * (1 / rb1 + 1 / rb2) * math.cos(al)  # over the pitch speed
    step = (e1 + e2) / 200000
    lost = float(np.sum(slide / pairs) * step) / math.cos(al)
    assert loss_factor(z1, z2, e1, e2) == NEAR(lost, rel=0.02)


def test_losses_in_a_ring_and_efficiency_of_the_set() -> None:
    """Internal contact sampled as above; then the carrier receives the torque of the sun and that of the ring."""
    g = _Ring(1, 25, 67, 0, 0, math.radians(20))
    s = np.linspace(-g.e[1], g.e[0], 200001)
    pairs = 1 + (s + 1 <= g.e[0]) + (s - 1 >= -g.e[1])
    slide = np.abs(s) * g.pb * (1 / g.rb[0] - 1 / g.rb[1]) * math.cos(g.al)
    lost = float(np.sum(slide / pairs) * sum(g.e) / 200000) / math.cos(g.al)
    ring = loss_factor(25, 67, *g.e, internal=True)
    assert ring == NEAR(lost, rel=0.03)
    r = run("planetary_design", z_sun=17, z_planet=25, m=mm(1), planets=3, mu=0.05)
    al, pb = math.radians(20), math.pi * math.cos(math.radians(20))
    e = [
        (math.sqrt((z / 2 + 1) ** 2 - (z / 2 * math.cos(al)) ** 2) - z / 2 * math.sin(al)) / pb
        for z in (17, 25)
    ]
    kept = 1 - 0.05 * (loss_factor(17, 25, e[0], e[1]) + ring)
    assert r["efficiency"] == NEAR((1 + 67 / 17 * kept) / (1 + 67 / 17))


def test_hot_flanks_are_refused_even_with_strong_teeth() -> None:
    p = {"T1": 1.0, "n1": [3000, "rpm"], "m": mm(2), "b": mm(25), "z1": 20, "z2": 40, "cycles": 1e4}
    r = run("plastic_gear", **p, material1="PLA", lubrication="dry", sigma_F_lim=[60, "MPa"])
    assert r["safety"] > 1.3 and r["flank_temperature_1"] > 50 and r["ok"] is False


def test_sizing_finds_the_smallest_pair_that_holds() -> None:
    p = {"T1": 0.5, "n1": [300, "rpm"], "ratio": 3, "material1": "PETG", "hours": 500}
    r = run("plastic_gear", **p)
    assert r["ok"] is True and r["safety"] >= 1.3 and r["z2"] == 3 * r["z1"]
    size = r["a"] ** 2 * r["b"]
    for o in r["others"]:
        assert o["safety"] >= 1.3 and (o["a_mm"] / 1e3) ** 2 * o["b_mm"] / 1e3 >= size * (1 - 1e-9)
    again = run("plastic_gear", **p, m=r["m"], b=r["b"], z1=r["z1"])
    assert again["safety"] == NEAR(r["safety"])
    narrow = run("plastic_gear", **p, m=r["m"], b=r["b"] * 0.6, z1=r["z1"])
    assert narrow["ok"] is False and narrow["safety"] < r["safety"]
    hard = run("plastic_gear", **{**p, "T1": 2})
    assert hard["a"] ** 2 * hard["b"] > size


def test_heat_life_and_materials_of_plastic_gears() -> None:
    p = {
        "T1": 0.5,
        "n1": [600, "rpm"],
        "m": mm(2),
        "b": mm(20),
        "z1": 20,
        "z2": 40,
        "material1": "PLA",
        "hours": 100,
    }
    cold, hot = run("plastic_gear", **p), run("plastic_gear", **p, ambient=45)
    assert hot["root_temperature_1"] - cold["root_temperature_1"] == NEAR(22)
    left = (63 - hot["root_temperature_1"]) / (63 - cold["root_temperature_1"])
    assert hot["allowable_1"] / cold["allowable_1"] == NEAR(left)
    long = run("plastic_gear", **{**p, "hours": 3200})
    assert long["allowable_1"] / cold["allowable_1"] == NEAR(32 ** (-1 / 5.5))
    assert run("plastic_gear", **p, reversing="yes")["allowable_1"] == NEAR(
        0.7 * cold["allowable_1"]
    )
    box = run("plastic_gear", **p, housing="closed", housing_area=0.02)
    assert box["root_temperature_1"] - cold["root_temperature_1"] == NEAR(box["heat"] * 0.06 / 0.02)
    steel = run("plastic_gear", **p, material2="steel")
    assert "allowable_2" not in steel and steel["tooth_deflection"] < cold["tooth_deflection"]
    dry = full("plastic_gear", **{**p, "T1": 2}, lubrication="dry")
    assert dry["result"]["ok"] is False and any("melt" in w for w in dry["warnings"])
    shared = run("plastic_gear", **p, duty=0.25)
    assert shared["root_temperature_1"] - 23 == NEAR((cold["root_temperature_1"] - 23) * 0.25**0.64)
    wear = run("plastic_gear", **p, wear_rate=1e-6)
    turns = 600 * 60 * 100
    flank = 2.25 * 2 / math.cos(math.radians(20))
    hv = cold["heat"] / (0.5 * 600 * math.pi / 30 * 0.09)
    assert wear["wear_1"] * 1e3 == NEAR(0.5 * 2 * math.pi * turns * hv * 1e-6 / (20 * 20 * flank))
    assert full("plastic_gear", **p, wear_rate=1)["result"]["ok"] is False


def test_plastic_gear_refusals() -> None:
    p = {"T1": 0.5, "n1": [300, "rpm"], "ratio": 3}
    assert "P or T1" in bad("plastic_gear", n1=[300, "rpm"], ratio=3)
    assert "softening1" in bad(
        "plastic_gear", **p, material1="custom", E1=[2, "GPa"], strength1=[40, "MPa"]
    )
    assert "steel" in bad("plastic_gear", **p, material1="steel", material2="steel")
    assert "housing_area" in bad("plastic_gear", **p, housing="closed")
    assert "No pair" in bad("plastic_gear", **{**p, "T1": 500})
    assert "z2 or ratio" in bad("plastic_gear", **p, z2=40)
    assert "to check a pair" in bad("plastic_gear", **p, m=mm(1)).lower()
    assert run("plastic_gear", P=0.5 * 300 * math.pi / 30, n1=[300, "rpm"], ratio=3)["T1"] == NEAR(
        0.5
    )


# ------------------------------------------------------------------ heat and interfaces


def test_heat_of_a_gearbox() -> None:
    p = {"P_in": 60, "efficiency": 0.9, "area": 0.02, "wall": mm(5), "ambient": 25}
    r = run("gearbox_heat", **p)
    assert r["T_inside"] == NEAR(25 + 6 * (1 / (12 * 0.02) + 0.005 / (0.2 * 0.02)))
    edge = run("gearbox_heat", **{**p, "P_in": r["power_allowed"]})
    assert edge["T_inside"] == NEAR(60) and edge["ok"] is True
    assert run("gearbox_heat", **{**p, "P_in": r["power_allowed"] * 1.01})["ok"] is False
    metal = run("gearbox_heat", **p, k_wall=160)
    assert metal["T_inside"] < r["T_inside"] and metal["T_surface"] == NEAR(r["T_surface"])
    half = run("gearbox_heat", **p, duty=0.5, extra_loss=2)
    assert half["heat"] == NEAR(4)
    s = run(
        "gearbox_heat", **p, inner_volume=[200, "cm3"], parts_volume=[80, "cm3"], lubricant="oil"
    )
    oil, room = 0.4 * 120e-6, 120e-6
    hot = s["T_inside"] + 273.15
    air = room - oil * (1 + 7e-4 * (s["T_inside"] - 20))
    assert s["lubricant_volume"] == NEAR(oil)
    assert s["pressure_rise"] == NEAR(101325 * (hot / 293.15 * (room - oil) / air - 1))
    assert "whole box" in bad(
        "gearbox_heat", **p, inner_volume=[50, "cm3"], parts_volume=[60, "cm3"]
    )
    assert run("gearbox_heat", **p, inner_volume=[50, "cm3"], fill=0.99)["ok"] is False


def test_interface_code_and_torque() -> None:
    p = {
        "size": mm(60),
        "ratios": [5, 4],
        "motor": "NEMA17",
        "output_shaft": mm(14),
        "output_frame": "NEMA23",
    }
    r = run("gearbox_interface", **p, motor_torque=0.4, T_rated=12)
    assert r["code"] == "P60-2-i20-N17-S14K-FN23" and r["output_length"] == NEAR(0.03)
    assert r["T_out"] == NEAR(0.4 * 20 * 0.9) and r["T_needed"] == NEAR(0.4 * 20 * 0.9 * 1.5)
    assert r["shaft_stress"] == NEAR(16 * r["T_needed"] / (math.pi * 0.011**3)) and r["ok"] is True
    assert r["T_motor_max"] * 20 * 0.9 * 1.5 == NEAR(12)
    assert run("gearbox_interface", **p, motor_torque=0.5, T_rated=12)["ok"] is False
    assert (
        run("gearbox_interface", **p, motor_torque=0.4, T_rated=12, tau_allow=[40, "MPa"])["ok"]
        is False
    )
    iec = run(
        "gearbox_interface",
        size=mm(90),
        ratios=[7],
        motor="IEC 71",
        output_shaft=mm(24),
        type="helical",
    )
    assert iec["code"] == "C90-1-i7-I71B14-S24K" and iec["input_pilot"] == NEAR(0.07)
    flat = run("gearbox_interface", size=mm(40), ratios=[5], motor="NEMA17", output_shaft=mm(6))
    assert flat["code"].endswith("S6D") and "output_key_b" not in flat
    assert "ratios" in bad(
        "gearbox_interface", size=mm(60), ratios=[], motor="NEMA17", output_shaft=mm(8)
    )
    assert "pass through" in bad(
        "gearbox_interface", **{**p, "output_frame": "NEMA17", "output_shaft": mm(24)}
    )


# ------------------------------------------------------------------ finite elements

STEEL: dict[str, Any] = {"E": 210e9, "nu": 0.3}


def beam(detail: str = "medium", **more: Any) -> dict[str, Any]:
    return full(
        "solid_fem",
        shapes=[{"at": [0, 0, 0], "size": [0.1, 0.01, 0.01]}],
        fixed=[{"at": [0, 0, 0], "size": [0, 0.01, 0.01]}],
        loads=[{"at": [0.1, 0, 0], "size": [0, 0.01, 0.01], "force": [0, 0, -100]}],
        detail=detail,
        **{**STEEL, **more},
    )


def test_fem_cantilever() -> None:
    r = beam()["result"]
    i, g = 0.01**4 / 12, 210e9 / 2.6
    exact = 100 * 0.1**3 / (3 * 210e9 * i) + 100 * 0.1 / (5 / 6 * 1e-4 * g)
    assert r["max_displacement"] == NEAR(exact, rel=0.01)
    x = r["max_stress_at"][0]
    assert r["max_stress"] == NEAR(100 * (0.1 - x) * 0.005 / i, rel=0.02)
    assert r["volume"] == NEAR(1e-5) and r["stiffness"] == NEAR(100 / r["max_displacement"])
    assert r["displacement_error"] < 0.02


def test_fem_bar_is_exact() -> None:
    side = [0.05, 0.01, 0.01]
    r = full(
        "solid_fem",
        shapes=[{"at": [0, 0, 0], "size": side}],
        fixed=[
            {"at": [0, 0, 0], "size": [0, 0.01, 0.01], "axes": "x"},
            {"at": [0, 0, 0], "size": [0.05, 0, 0.01], "axes": "y"},
            {"at": [0, 0, 0], "size": [0.05, 0.01, 0], "axes": "z"},
        ],
        loads=[{"at": [0.05, 0, 0], "size": [0, 0.01, 0.01], "force": [1000, 0, 0]}],
        detail="low",
        **STEEL,
    )["result"]
    dx, dy, dz = r["displacement"]
    assert dx == NEAR(1e7 * 0.05 / 210e9, rel=1e-5)
    assert (dy, dz) == NEAR((-0.3 * 1e7 * 0.01 / 210e9,) * 2, rel=1e-4)
    assert r["max_stress"] == NEAR(1e7, rel=1e-4)


def test_fem_plate_with_a_hole() -> None:
    """Stress concentration of Heywood and Howland for a hole of a fifth of the width, a quarter of the plate."""
    width, d, t, long = 0.1, 0.02, 0.005, 0.15
    r = full(
        "solid_fem",
        shapes=[
            {"at": [0, 0, 0], "size": [long / 2, width / 2, t]},
            {"shape": "cylinder", "at": [0, 0, 0], "axis": "z", "d": d, "length": t, "cut": True},
        ],
        fixed=[
            {"at": [0, 0, 0], "size": [0, width / 2, t], "axes": "x"},
            {"at": [0, 0, 0], "size": [long / 2, 0, t], "axes": "y"},
            {"at": [0, 0, 0], "size": [long / 2, width / 2, 0], "axes": "z"},
        ],
        loads=[{"at": [long / 2, 0, 0], "size": [0, width / 2, t], "force": [5000, 0, 0]}],
        **STEEL,
    )["result"]
    a = d / width
    kt = 3 - 3.14 * a + 3.667 * a * a - 1.527 * a**3
    assert r["max_stress"] == NEAR(5000 / ((width - d) / 2 * t) * kt, rel=0.06)


def test_fem_round_bar_and_weight() -> None:
    r = full(
        "solid_fem",
        shapes=[{"shape": "cylinder", "axis": "x", "at": [0, 0, 0], "d": 0.02, "length": 0.15}],
        fixed=[{"at": [0, -0.01, -0.01], "size": [0, 0.02, 0.02]}],
        density=7850,
        gravity="z",
        detail="high",
        **STEEL,
    )["result"]
    area, i = math.pi * 1e-4, math.pi * 0.02**4 / 64
    q = 7850 * 9.80665 * area
    assert r["volume"] == NEAR(area * 0.15, rel=0.02) and r["mass"] == NEAR(7850 * r["volume"])
    bend = q * 0.15**4 / (8 * 210e9 * i) + q * 0.15**2 / (2 * 0.9 * area * 210e9 / 2.6)
    assert r["max_displacement"] == NEAR(bend, rel=0.04)


def test_fem_layers() -> None:
    """A bar pulled across its layers stretches with E_z and only the layers are in danger."""
    p: dict[str, Any] = {
        "shapes": [{"at": [0, 0, 0], "size": [0.01, 0.01, 0.06]}],
        "fixed": [
            {"at": [0, 0, 0], "size": [0.01, 0.01, 0], "axes": "z"},
            {"at": [0, 0, 0], "size": [0, 0.01, 0.06], "axes": "x"},
            {"at": [0, 0, 0], "size": [0.01, 0, 0.06], "axes": "y"},
        ],
        "loads": [{"at": [0, 0, 0.06], "size": [0.01, 0.01, 0], "force": [0, 0, 500]}],
        "E": [2, "GPa"],
        "E_z": [1.5, "GPa"],
        "detail": "low",
    }
    r = run("solid_fem", **p, strength=[40, "MPa"], strength_z=[15, "MPa"])
    assert r["displacement"][2] == NEAR(5e6 * 0.06 / 1.5e9, rel=1e-3)
    assert r["max_layer_tension"] == NEAR(5e6, rel=1e-3)
    assert (
        r["safety"] == NEAR(8, rel=1e-3)
        and r["safety_layers"] == NEAR(3, rel=1e-3)
        and r["ok"] is True
    )
    assert run("solid_fem", **p, strength=[40, "MPa"], strength_z=[9, "MPa"])["ok"] is False
    assert run("solid_fem", **p, deflection_max=mm(0.1))["ok"] is False
    open_ = run("solid_fem", **p, fill=0.5, strength=[40, "MPa"])
    assert open_["displacement"][2] == NEAR(4 * r["displacement"][2], rel=1e-3)
    assert open_["safety"] == NEAR(8 * 0.5**1.5, rel=1e-3)


def test_fem_refusals() -> None:
    box = {"at": [0, 0, 0], "size": [0.02, 0.01, 0.01]}
    end = {"at": [0.02, 0, 0], "size": [0, 0.01, 0.01], "force": [0, 0, -10]}
    p: dict[str, Any] = {"shapes": [box], "loads": [end], "detail": "low", **STEEL}
    assert "no material there" in bad(
        "solid_fem", **p, fixed=[{"at": [1, 1, 1], "size": [0, 0.01, 0.01]}]
    )
    assert "not held" in bad(
        "solid_fem", **p, fixed=[{"at": [0, 0, 0], "size": [0, 0.01, 0.01], "axes": "x"}]
    )
    fixed = [{"at": [0, 0, 0], "size": [0, 0.01, 0.01]}]
    assert "first one is solid" in bad(
        "solid_fem", **{**p, "shapes": [{**box, "cut": True}]}, fixed=fixed
    )
    assert "Give loads" in bad("solid_fem", shapes=[box], fixed=fixed, **STEEL)
    assert "nu" in bad("solid_fem", **{**p, "nu": 0.5}, fixed=fixed)
    assert "needs density" in bad("solid_fem", **p, fixed=fixed, gravity="z")


# ------------------------------------------------------------------ filaments


def test_every_filament_has_a_source_and_possible_values() -> None:
    table = filaments()
    assert len(table) >= 90 and len({x["maker"] for x in table.values()}) >= 10
    for name, x in table.items():
        assert x["source"].startswith("https://") and x["family"] in families(), name
        assert x.get("specimen") in ("printed", "moulded", "unspecified"), name
        for key, low, high in (
            ("density_g_cm3", 0.8, 2.0),
            ("tensile_strength_xy_MPa", 1, 250),
            ("youngs_modulus_xy_MPa", 5, 25000),
            ("hdt_0_45_C", 35, 350),
        ):
            assert key not in x or low <= x[key] <= high, (name, key)
        if "nozzle_C" in x:
            assert 150 <= x["nozzle_C"][0] <= x["nozzle_C"][1] <= 500, name


def test_material_card_and_search() -> None:
    r = run("print_material", id="bambu_pla_dynamic")
    assert (r["strength"], r["strength_z"], r["E"], r["density"], r["softening"]) == NEAR(
        (34e6, 27e6, 2.12e9, 1260, 55)
    )
    assert r["good"] and r["bad"] and r["source"].startswith("https://")
    assert run("print_material", id="Polymaker ABS Pro")["id"] == "polymaker_abs_pro"
    hot = run("print_material", temperature=80, sort="strength_z", count=50)
    for m in hot["materials"]:
        assert softening(filaments()[m["id"]]) >= 100  # type: ignore[operator]
    z = [m["strength_z_MPa"] for m in hot["materials"] if "strength_z_MPa" in m]
    assert z == sorted(z, reverse=True)
    soft = run("print_material", family="TPU", count=20)
    assert {m["family"] for m in soft["materials"]} == {"TPU"}
    assert all(
        x["fibre"] == "glass"
        for x in (filaments()[m["id"]] for m in run("print_material", fibre="glass")["materials"])
    )
    assert "Similar" in bad("print_material", id="no such plastic") and "family" in bad(
        "print_material", family="wood"
    )
    assert "No filament" in bad("print_material", strength_min=[900, "MPa"])
    none = full("print_material", id="bambu_pva")
    assert any("Nothing was guessed" in w for w in none["warnings"])


def test_printed_parts_take_a_filament_by_name() -> None:
    p = {"force": 50, "arm": mm(40), "b": mm(20), "h": mm(8)}
    own = full("print_strength", **p, material="bambu_pla_dynamic")
    same = run("print_strength", **p, material="custom", E=2.12e9, strength=34e6, strength_z=27e6)
    assert own["result"]["stress"] == NEAR(same["stress"]) and own["result"]["force_max"] == NEAR(
        same["force_max"]
    )
    assert not any("strength_z not given" in w for w in own["warnings"])
    assert "softens at 55" in bad(
        "print_strength", **p, material="bambu_pla_dynamic", temperature=60
    )
    gear = {"T1": 0.3, "n1": [200, "rpm"], "ratio": 2, "hours": 50}
    a = run("plastic_gear", **gear, material1="bambu_pla_dynamic")
    b = run("plastic_gear", **gear, material1="custom", E1=2.12e9, strength1=34e6, softening1=55)
    assert (a["m"], a["b"], a["z1"]) == (b["m"], b["b"], b["z1"])
    assert "does not give" in bad("print_strength", **p, material="bambu_pva")
    assert run("print_hole", d=mm(8), fit="snug", material="polymaker_abs_pro") == run(
        "print_hole", d=mm(8), fit="snug", material="ABS"
    )


# ------------------------------------------------------------------ the three projects


def steps(key: str, **v: Any) -> dict[str, Any]:
    r = full("project_run", id=key, values=v, use_examples="yes")
    return {s["name"]: s["result"] for s in r["result"]["steps"]}


def test_the_printer_goes_from_the_mass_to_the_printed_support() -> None:
    s = steps("printed_motion_printer")
    assert s["rod"]["ok"] and s["ring"]["ok"] and s["fem"]["ok"] and s["insert"]["ok"]
    assert s["long"]["float"] > s["bearing"]["width"] + 2 * s["ring"]["thickness"]
    assert s["mount"]["float"] == NEAR(s["plastic"]["softening"] - s["heat"]["case_temperature"])
    heavy = steps("printed_motion_printer", mx=5, a=8)
    assert (
        heavy["fem"]["max_stress"] > s["fem"]["max_stress"]
        and heavy["rod"]["deflection"] > s["rod"]["deflection"]
    )


def test_the_gearbox_goes_from_the_motor_to_the_code() -> None:
    s = steps("printed_planetary_gearbox")
    assert (
        s["teeth"]["ok"]
        and s["ring"]["ok"]
        and s["sun"]["ok"]
        and s["code"]["ok"]
        and s["warm"]["ok"]
    )
    assert s["code"]["T_out"] == NEAR(s["teeth"]["T_out"]) and s["hold_box"]["ok"]
    assert s["reactions"]["reaction_a"] == NEAR(s["reactions"]["reaction_b"] + 150)
    weak = steps("printed_planetary_gearbox", Tm=2.5)
    assert weak["sun"]["ok"] is False
    seventeen = steps("printed_planetary_gearbox", motor="NEMA17", Tm=0.3, m=1, b=20)
    assert "N17" in seventeen["code"]["code"]


def test_the_gear_pair_for_a_power() -> None:
    s = steps("plastic_gear_pair", P=[10, "W"], plastic="polymaker_abs_pro")
    assert s["choice"]["ok"] and s["sizes"]["backlash"] > 1e-4
