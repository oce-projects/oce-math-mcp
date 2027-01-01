"""Gear units of every family, fasteners, split cases (D197).

Compared with: allowable torques of three plastic worm wheels of a catalogue (KHK, MC901 nylon), stress areas of ISO 898-1, load
factors and load classes of a catalogue of gear motors; and with statics, kinematics and heat balances solved in another way.
"""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest

from oce_math_mcp.tools.eng_cases import rubber_modulus
from oce_math_mcp.tools.eng_fasteners import standard_names, standards, table_words
from oce_math_mcp.tools.eng_filaments import filaments
from oce_math_mcp.tools.eng_standard_parts import parts
from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v056.json").read_text(encoding="utf-8"))
NEW_PROJECTS = (
    "inline_gearmotor",
    "parallel_shaft_gearmotor",
    "bevel_helical_gearmotor",
    "worm_gearmotor",
    "two_stage_planetary",
    "split_ring_gearbox",
    "friction_variator",
    "split_case_sealing",
)


def mm(x: float) -> list[Any]:
    return [x, "mm"]


def rpm(x: float) -> list[Any]:
    return [x, "rpm"]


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


# ------------------------------------------------------------------ fasteners


def test_fastener_tables_agree_between_pages() -> None:
    table = standards()
    assert len(table) >= 70 and sum(len(t["sizes"]) for t in table.values()) > 1000
    for name, row in parts()["screws"].items():  # the table of screw_space was read on other pages
        for std, key, mine in (
            ("ISO 4014", "flats", row["hex"][0]),
            ("ISO 4032", "height", row["nut"][1]),
            ("ISO 7089", "outside", row["washer"][1]),
        ):
            assert table[std]["sizes"][name][key] == mine, (name, std)
    assert table["ISO 4032"]["sizes"]["M24"]["height"] == 21.5
    for std, other in (
        ("DIN 7991", "ISO 10642"),
        ("ISO 14579", "DIN 912"),
        ("ISO 7380-1", "ISO 7380-1"),
    ):
        same = set(table[std]["sizes"]) & set(table[other]["sizes"])
        assert len(same) >= 8
    for size in ("M3", "M5", "M8", "M10"):
        assert table["ISO 14579"]["sizes"][size]["head_d"] in (
            table["DIN 912"]["sizes"][size]["head_d"],
            parts()["screws"][size]["socket"][0],
        )


def test_hexagons_and_squares_are_possible() -> None:
    for name, t in standards().items():
        for size, r in t["sizes"].items():
            a, b = r.get("flats"), r.get("corners")
            if isinstance(a, float) and isinstance(b, float) and a > 3:
                assert 1.02 < b / a < 1.45, (name, size)
            if "torx" in r:
                assert r["torx"] in (6, 8, 10, 15, 20, 25, 30, 40, 45, 50, 55, 60, 70, 80, 90), (
                    name,
                    size,
                )


def test_fastener_lookup() -> None:
    r = run("part_size", standard="DIN EN ISO 14583", size="m4")
    assert (r["head_d"], r["head_h"], r["torx"]) == (NEAR(0.008), NEAR(0.0031), 20)
    assert run("part_size", standard="din985", size="M5")["height"] == NEAR(0.005)
    assert run("part_size", standard="ISO 8752", size=6)["shear_double_kN"] == NEAR(26040)
    assert run("part_size", standard="ISO 8673", size="M10")["flats"] == NEAR(0.016)
    lock = run("part_size", search="self-locking", kind="nut")["standards"]
    assert {"DIN 985", "ISO 7040", "EN 1663"} <= set(lock)
    assert set(run("part_size", search="torx", size="M12")["standards"]) == {"ISO 14579"}
    assert "has M2" in bad("part_size", standard="ISO 14583", size="M30")
    assert run("part_size", standard="UNI 5739", size="M12")["standard"] == "ISO 4017"
    assert run("part_size", standard="DIN 976", size="M10")["kg_m"] == NEAR(0.502)
    assert run("part_size", standard="DIN 981", size="M30")["height"] == NEAR(0.007)
    assert "not in the table" in bad("part_size", standard="DIN 1", size="M3")
    assert "No standard" in bad("part_size", search="zzz")


@pytest.mark.parametrize(
    ("size", "area"),
    [
        ("M8", 36.6),
        ("M10", 58.0),
        ("M12", 84.3),
        ("M24", 353),
        ("M8x1", 39.2),
        ("M10x1.25", 61.2),
        ("M12x1.5", 88.1),
        ("M20x1.5", 272),
    ],
)
def test_stress_areas_of_iso_898(size: str, area: float) -> None:
    assert run("thread_size", size=size)["stress_area"] * 1e6 == NEAR(area, rel=2e-3)


def test_disc_springs_of_the_table_against_the_formula() -> None:
    """Forces of DIN 2093 at 75 % of the cone height, worked out again from the sizes with Almen and Laszlo."""
    table = standards()["DIN 2093"]["sizes"]
    assert len(table) > 80
    for name in ("A 8", "B 25", "C 50", "A 100", "B 160", "C 250"):
        r = run("part_size", standard="DIN 2093", size=name)
        t = r.get("thickness_ground", r["thickness"])
        sizes = {"D_o": r["outside"], "D_i": r["bore"], "t": t, "h0": r["free_height"] - t}
        s = run("disc_spring", **sizes, deflection=0.75 * r["cone_h"], E=206e9)
        assert s["force"] == NEAR(r["force_75_N"], rel=0.05), name


def test_old_names_lead_to_a_table() -> None:
    assert set(standard_names().values()) == set(standards())
    assert set(table_words().values()) <= set(standards())


def test_component_tables() -> None:
    """Checks that do not come from the page: geometry, pressure of the thin pipe, moments of the bolt circles."""
    table = standards()
    valve = run("part_size", standard="CETOP 3")["holes"]
    # the two sides of the screw pattern of size 03: 40.5 wide, 31 on the left and 32.5 on the right
    assert valve["F4"]["y"] - valve["F1"]["y"] == NEAR(0.031)
    assert valve["F3"]["y"] - valve["F2"]["y"] == NEAR(0.0325)
    for std in ("ISO 4401-03", "ISO 4401-05", "ISO 4401-07"):
        rows = table[std]["sizes"]
        for a, r in rows.items():  # no port breaks into another hole
            for b, q in rows.items():
                if a < b:
                    radius = [x.get("hole") or float(x["thread"][1:]) for x in (r, q)]
                    assert math.hypot(r["x"] - q["x"], r["y"] - q["y"]) > sum(radius) / 2, (
                        std,
                        a,
                        b,
                    )
    for c in (150, 300, 600):
        for z, r in table[f"ASME B16.5 class {c}"]["sizes"].items():
            assert (
                r["raised_face"]
                < r["bolt_circle"] - r["hole"]
                < r["bolt_circle"] + r["hole"]
                < r["outside"]
            ), z
            assert r["bolts"] % 4 == 0 and r["hole"] - r["bolt_d"] == NEAR(3.2, abs=0.35)
    for z, r in table["ASME B16.9"]["sizes"].items():
        if (
            r["dn"] >= 100
        ):  # a 45 degree bend has its centre at R tan 22.5; the small ones are longer
            assert r["elbow_45"] == NEAR(r["elbow_90"] * math.tan(math.pi / 8), rel=0.03), z
    for r in table["ISO 15552"]["sizes"].values():
        assert r["spigot"] < r["hole_square"] * 1.01 < r["body_max"]
    for r in table["ISO 12240-1 E"]["sizes"].values():
        assert r["ball_d"] < r["outside"] and r["width_out"] < r["width_in"]
        assert r["load_static"] / r["load_dynamic"] == NEAR(5, rel=0.05)
    for name, r in table["SAE J744 shaft"]["sizes"].items():
        if "teeth" in r:
            assert r["pitch_d"] == NEAR(
                25.4 * r["teeth"] / int(r["diametral_pitch"].split("/")[0]), abs=1e-3
            ), name


def test_component_lookup() -> None:
    r = run("part_size", standard="DIN 2353", size="L12")
    assert (r["nut_thread"], r["pressure"]) == ("M18x1.5", NEAR(25e6))
    assert run("part_size", standard="HGR", size=20)["size"] == "20 CA"
    assert run("part_size", standard="ISO 15552", size=50)["hole_square"] == NEAR(0.0465)
    assert run("part_size", standard="GE", size=20)["load_static"] == NEAR(146e3)
    assert run("part_size", standard="ANSI 150", size="2")["bolts"] == 4
    assert "cylinder" in next(
        iter(run("part_size", search="pneumatic cylinder", size="32")["standards"].values())
    )


def test_a_question_that_names_a_standard_finds_its_table() -> None:
    for query, name in (
        ("clamp DIN 3015 distance of the holes", "DIN 3015-1"),
        ("UNI 5739 head", "ISO 4017"),
        ("DIN EN ISO 4762 M8", "DIN 912"),
        ("Tr30x6 root", "DIN 103"),
        ("cable gland M20", "DIN 46320"),
        ("bearing 51104", "ISO 104"),
    ):
        r = call("find_calculation", query=query)
        assert "part_size" in [x["operation"] for x in r["result"]["operations"]][:2], query
        assert f"The sizes of {name} are in part_size" in r["formatted"], (query, r["formatted"])
    assert "part_size" not in call("find_calculation", query="bending of a beam")["formatted"]


def test_trapezoidal_threads_and_seals() -> None:
    for z, r in standards()["DIN 103"]["sizes"].items():
        d = float(z[2:].split("x")[0])
        # 30 degree profile half a pitch deep: pitch and bore follow from it, the clearance is the same at both ends
        assert (r["pitch_d"], r["nut_bore"]) == (NEAR(d - r["pitch"] / 2), NEAR(d - r["pitch"]))
        assert r["nut_bore"] - r["root_d"] == NEAR(r["nut_outside"] - d, abs=0.011), z
    assert run("part_size", standard="DIN 103", size="30x6")["root_d"] == NEAR(0.023)
    outside = {
        "G1/8": 9.728,
        "G1/4": 13.157,
        "G3/8": 16.662,
        "G1/2": 20.955,
        "G3/4": 26.441,
        "G1": 33.249,
    }
    for z, d in outside.items():  # the lip centres on the thread
        assert d < standards()["Bonded seal"]["sizes"][z]["lip_bore"] < d + 1, z


def test_fans_tubes_fuses_and_rod_ends() -> None:
    table = standards()
    for z, r in table["Axial fan"]["sizes"].items():
        assert r["hole"] < r["side"] - r["hole_square"] and r["side"] == float(z)
    assert run("part_size", standard="fan", size=60)["hole_square"] == NEAR(0.05)
    for z, r in table["EN ISO 1127"]["sizes"].items():
        # thin tube with 138 MPa, B31.3: 2 S t/(D - 0.8 t); the table takes the thinnest wall of the tolerance, 10 to 15 % less
        ideal = 2 * 138 * r["wall"] / (r["tube_d"] - 0.8 * r["wall"]) * 10
        assert 0.6 * ideal < r["pressure"] <= ideal * 1.01, (z, r["pressure"], ideal)
    fuse = run("part_size", standard="MIDI", size="100")
    assert (fuse["current"], fuse["hole_distance"], fuse["voltage"]) == (100, NEAR(0.03), 32)
    for r in table["ISO 21287"]["sizes"].values():
        assert (
            r["hole_square"] * math.sqrt(2) < r["body_max"] * math.sqrt(2)
            and r["hole_square"] < r["body_max"]
        )
    for z, r in table["ISO 12240-4 E"]["sizes"].items():
        assert (
            r["thread_male"] < r["height_male"]
            and r["eye_d"] > 1.8 * float(z)
            and r["eye_w"] < r["ball_w"]
        )
    for z, r in table["DIN 8140"][
        "sizes"
    ].items():  # one turn of wire thicker than the screw at each side
        d, pitch = (float(x) for x in z[1:].split("x"))
        assert d < r["bore_min"] < r["bore_max"] < r["outside"] and r["outside"] == NEAR(
            d + 1.3 * pitch, rel=0.03
        ), z
    clamp = run("part_size", standard="DIN 3017", size="16-25")
    assert clamp["band"] == NEAR(0.009) and clamp["torque"] == NEAR(3)


def test_large_motors() -> None:
    slow, fast = (run("motor_frame", frame="IEC280M", poles=n) for n in (4, 2))
    assert (slow["shaft"], fast["shaft"], slow["bolts"]) == (NEAR(0.075), NEAR(0.065), 8)
    assert run("motor_frame", frame="IEC250M", mount="B3")["foot_B"] == NEAR(0.349)
    assert run("motor_frame", frame="IEC225", torque=300)["bolt_force"] == NEAR(300 / (8 * 0.2))
    assert "poles" in bad("motor_frame", frame="IEC225", poles=3) and "poles" in bad(
        "motor_frame", frame="NEMA23", poles=2
    )
    assert "B14" in bad("motor_frame", frame="IEC225", mount="B14")


def test_threads() -> None:
    r = run("thread_size", size="M10", grade="8.8", force=[20, "kN"], safety=2)
    assert r["pitches"] == NEAR([0.0015, 0.00125, 0.001]) and r["tap_hole"] == NEAR(0.0085)
    assert r["yield_force"] == NEAR(640e6 * r["stress_area"]) and r["ok"] is False
    assert run("thread_size", size="M10", grade="8.8", force=[20, "kN"], safety=1.5)["ok"] is True
    assert run("thread_size", size="M25", pitch=mm(1.5))["series"] == "fine"
    assert "once" in bad("thread_size", size="M10x1", pitch=mm(1)) and "coarse" in bad(
        "thread_size", size="M25"
    )
    assert "small" in bad("thread_size", size="M10x9") and "grade" in bad(
        "thread_size", size="M10", force=1
    )


def test_set_screws() -> None:
    r = run("set_screw_hold", size="M4", shaft=mm(8), count=2, torque=1.0, seat="flat", safety=1)
    assert r["clamp_force"] == NEAR(1 / (0.2 * 0.004))
    assert r["holding_torque"] == NEAR(2 * 1250 * 0.55 * 0.004) and r["holding_force"] == NEAR(
        2 * 1250 * 0.55
    )
    deep = run(
        "set_screw_hold", size="M4", shaft=mm(8), count=2, torque=1.0, seat="dimple", safety=1
    )
    assert deep["holding_torque"] / r["holding_torque"] == NEAR(0.95 / 0.55)
    assert run("set_screw_hold", size="M4", shaft=mm(8), T_needed=50)["ok"] is False
    assert any(
        "breaks" in w for w in full("set_screw_hold", size="M3", shaft=mm(5), torque=5)["warnings"]
    )
    assert any(
        "strips" in w
        for w in full("set_screw_hold", size="M4", shaft=mm(8), grip=mm(3))["warnings"]
    )


# ------------------------------------------------------------------ split cases


def test_rubber_modulus_and_round_cord() -> None:
    assert rubber_modulus(70) == NEAR(5.52e6, rel=2e-3) and rubber_modulus(50) == NEAR(
        2.47e6, rel=2e-2
    )
    r = run(
        "case_gasket",
        section="round",
        height=mm(3),
        E=[6, "MPa"],
        squeeze=0.2,
        length=0.5,
        flatness=mm(0.05),
    )
    f = 6e6 * 0.003 * (1.25 * 0.2**1.5 + 50 * 0.2**6)
    assert r["force_per_length"] == NEAR(f) and r["total_force"] == NEAR(f * 0.5)
    # Hertz: the force is the integral of the half ellipse of pressure
    assert r["contact_pressure"] * math.pi / 4 * r["contact_width"] == NEAR(f)
    assert r["groove_width"] * r["groove_depth"] * 0.85 == NEAR(math.pi / 4 * 0.003**2)


def test_rectangular_gasket_and_screws() -> None:
    p: dict[str, Any] = {
        "width": mm(3),
        "height": mm(3),
        "E": [5, "MPa"],
        "squeeze": 0.2,
        "length": 0.4,
        "flatness": mm(0.1),
        "screws": 8,
        "flange_width": mm(12),
        "flange_thickness": mm(6),
        "flange_E": [2, "GPa"],
    }
    r = run("case_gasket", **p)
    shape = 1 + 0.25
    assert r["force_per_length"] == NEAR(4 / 3 * 5e6 * shape / 3 * (1 / 0.64 - 0.8) * 0.003)
    # beam built in at both ends under an even load, sampled
    n, pitch = 2001, 0.05
    x = np.linspace(0, pitch, n)
    q, ei = r["force_per_length"], 2e9 * 0.012 * 0.006**3 / 12
    sag = q * x**2 * (pitch - x) ** 2 / (24 * ei)
    assert r["gap_between_screws"] == NEAR(float(np.max(sag)), rel=1e-6)
    assert r["squeeze_least"] == NEAR(0.2 - (1e-4 + r["gap_between_screws"]) / 0.003)
    edge = run("case_gasket", **{**p, "length": 8 * r["screw_distance_max"] * 0.999})
    over = run("case_gasket", **{**p, "length": 8 * r["screw_distance_max"] * 1.01})
    assert edge["ok"] is True and over["ok"] is False
    assert r["force_per_screw"] == NEAR((q + 2e4 * 0.003) * 0.05)
    assert run("case_gasket", **p, screw_force=10)["ok"] is False
    assert (
        run("case_gasket", **p, pressure=[4, "bar"])["ok"] is False
    )  # three times the pressure after it settles
    assert "groove_width" not in run("case_gasket", **p, groove="no")
    assert "only height" in bad("case_gasket", section="round", width=mm(2), height=mm(2), length=1)
    assert "Shore" in bad("case_gasket", width=mm(2), height=mm(2), length=1, hardness=99)


def test_heat_through_the_mount_against_a_linear_system() -> None:
    p = {"P": 9, "R_motor_air": 5, "area": [26, "cm2"], "ambient": 20, "R_case_air": 2}
    layers = [[2, 3, "pad"], [6, 0.2, "PETG"]]
    r = run("motor_mount_heat", **p, layers=layers, T_motor_max=90, softening=[None, 69])
    a = 26e-4
    ra, rb, rj = 0.002 / 3 / a, 0.006 / 0.2 / a, 1e-4 / a
    # nodes: motor, cold side of the pad, case
    k = np.array(
        [
            [1 / 5 + 1 / (ra + rj), -1 / (ra + rj), 0],
            [-1 / (ra + rj), 1 / (ra + rj) + 1 / (rb + rj), -1 / (rb + rj)],
            [0, -1 / (rb + rj), 1 / (rb + rj) + 1 / 2],
        ]
    )
    t = 20 + np.linalg.solve(k, [9, 0, 0])
    assert (r["T_motor"], r["layers"][0]["cold_side"], r["T_case"]) == NEAR(tuple(t))
    assert r["T_motor_alone"] == NEAR(65) and r["layers"][1]["margin"] == NEAR(
        69 - r["layers"][1]["hot_side"]
    )
    metal = run("motor_mount_heat", **p, layers=[[5, 160, "aluminium"]])
    assert (
        metal["T_motor"] < r["T_motor"] and metal["share_through_mount"] > r["share_through_mount"]
    )
    hot = run("motor_mount_heat", **{**p, "P": 30}, layers=layers, softening=[None, 69])
    assert hot["ok"] is False
    assert "layers" in bad("motor_mount_heat", **p, layers=[[1, 0]]) and "softening" in bad(
        "motor_mount_heat", **p, layers=layers, softening=[1]
    )


# ------------------------------------------------------------------ teeth of every kind

LOAD: dict[str, Any] = {"T1": 0.6, "n1": rpm(300), "material1": "PETG", "hours": 300}


def test_helical_teeth_against_gear_strength() -> None:
    p = {"m": mm(2), "b": mm(25), "z1": 20, "z2": 40}
    r = run("plastic_gear", **LOAD, **p, teeth="helical", beta_deg=15, K_A=1)
    s = run("gear_strength", **p, beta_deg=15, T1=0.6, K_A=1, K_V=1, K_beta=1.2, rack_radius=0.25)
    assert r["root_stress_1"] == NEAR(s["sigma_F1"]) and r["root_stress_2"] == NEAR(s["sigma_F2"])
    assert r["axial_force"] == NEAR(r["tangential_force"] * math.tan(math.radians(15)))
    both = run("plastic_gear", **LOAD, **p, teeth="herringbone", beta_deg=15, K_A=1)
    assert both["axial_force"] == 0 and both["root_stress_1"] == NEAR(r["root_stress_1"])
    assert "beta_deg" in bad("plastic_gear", **LOAD, **p, beta_deg=15)


def test_bevel_teeth() -> None:
    p = {"m": mm(3), "b": mm(15), "z1": 20, "z2": 40}
    r = run("plastic_gear", **LOAD, **p, teeth="bevel", K_A=1)
    cone = 0.003 / 2 * math.hypot(20, 40)
    middle = 0.003 * (1 - 0.0075 / cone)
    assert r["cone_distance"] == NEAR(cone) and r["cone_angle_1"] == NEAR(
        math.degrees(math.atan(0.5))
    )
    ft = 2 * 0.6 / (middle * 20)
    assert r["tangential_force"] == NEAR(ft)
    # the two parts of the separating force add up to Ft tan 20, and turn with the cone
    assert math.hypot(r["radial_force"], r["axial_force"]) == NEAR(ft * math.tan(math.radians(20)))
    spur = run(
        "bevel_gear", **{"m": mm(3), "z1": 20, "z2": 40, "b": mm(15), "T1": 0.6, "n1": rpm(300)}
    )
    assert any(NEAR(ft, rel=1e-6) == v for v in spur.values() if isinstance(v, float))
    assert "third" in bad("plastic_gear", **LOAD, **{**p, "b": mm(30)}, teeth="bevel")


@pytest.mark.parametrize(
    ("layout", "ratio"),
    [("parallel", 6), ("parallel", 20), ("parallel", 60), ("inline", 12), ("right_angle", 15)],
)
def test_trains(layout: str, ratio: float) -> None:
    r = run(
        "gear_train",
        T1=0.7,
        n1=rpm(300),
        material1="bambu_pa6_cf",
        hours=300,
        ratio=ratio,
        layout=layout,
    )
    product = math.prod(s["z2"] / s["z1"] for s in r["stages"])
    assert r["ratio"] == NEAR(product) and abs(product / ratio - 1) <= 0.05
    # power out is power in less the losses
    assert (
        r["T_out"] * r["n_out"] == NEAR(0.7 * 300 * r["efficiency"]) and 0.85 < r["efficiency"] < 1
    )
    torque = 0.7
    for s in r["stages"]:
        assert s["T1"] == NEAR(torque) and s["safety"] >= 1.3
        alone = run(
            "plastic_gear",
            T1=s["T1"],
            n1=rpm(s["n1_rpm"]),
            m=s["m"],
            b=s["b"],
            z1=s["z1"],
            z2=s["z2"],
            material1="bambu_pa6_cf",
            hours=300,
            teeth="bevel" if s["teeth"] == "bevel" else "spur",
        )
        assert (
            s["safety"] <= alone["safety"] * 1.000001 <= s["safety"] * 1.08
        )  # sized before the losses
        torque *= (
            s["z2"] / s["z1"] * (1 - alone["heat"] / (s["T1"] * s["n1_rpm"] * math.pi / 30)) * 0.99
        )
    if layout == "inline":
        assert r["stages"][-1]["a"] == NEAR(r["stages"][-2]["a"])
    assert (r["stages"][0]["teeth"] == "bevel") is (layout == "right_angle")


def test_play_of_a_train_and_refusals() -> None:
    r = run("gear_train", T1=0.5, n1=rpm(300), material1="PETG", hours=100, ratio=12, play=mm(0.2))
    loose = 0.0
    for k, s in enumerate(r["stages"]):
        later = math.prod(t["z2"] / t["z1"] for t in r["stages"][k + 1 :])
        loose += 0.2e-3 / (s["m"] * s["z2"] / 2) / later
    assert r["backlash_deg"] == NEAR(math.degrees(loose))
    assert "2 to 4" in bad("gear_train", **LOAD, ratio=5, stages=1, layout="inline")
    assert "No train" in bad("gear_train", **{**LOAD, "T1": 200}, ratio=10)
    assert "cylindrical" in bad("gear_train", **LOAD, ratio=10, layout="right_angle", teeth="bevel")


# ------------------------------------------------------------------ worm


def test_plastic_worm_wheels_of_a_catalogue() -> None:
    """Allowable torque in bending of MC901 wheels, 20 teeth: 4.78, 8.46 and 13.7 N m for modules 2, 2.5 and 3."""
    stress = []
    for m, d1, b, t in ((2, 31, 22, 4.78), (2.5, 37, 22, 8.46), (3, 44, 28, 13.7)):
        r = run(
            "plastic_worm",
            m=mm(m),
            z1=1,
            z2=20,
            d1=mm(d1),
            b2=mm(b),
            T2=t,
            n1=rpm(100),
            K_A=1,
            wheel="PETG",
        )
        stress.append(r["root_stress"])
        assert r["ratio"] == 20
    assert stress[0] == NEAR(stress[2], rel=0.01) and stress[1] == NEAR(stress[0], rel=0.15)
    assert 10e6 < stress[0] < 25e6


def test_worm_forces_and_heat() -> None:
    p: dict[str, Any] = {
        "m": mm(2),
        "z1": 2,
        "z2": 40,
        "d1": mm(20),
        "T2": 3,
        "n1": rpm(300),
        "wheel": "PETG",
        "mu": 0.1,
    }
    r = run("plastic_worm", **p)
    # a wedge pushed along: the same forces from the equilibrium of the thread
    g, mu_n = math.radians(r["lead_angle_deg"]), 0.1 / math.cos(math.radians(20))
    fa = r["worm_axial_force"]
    assert r["worm_tangential_force"] == NEAR(
        fa * (math.sin(g) + mu_n * math.cos(g)) / (math.cos(g) - mu_n * math.sin(g))
    )
    assert r["P1"] == NEAR(3 * 300 * math.pi / 30 / 20 + r["heat"]) and r["a"] == NEAR(0.05)
    assert r["self_locking"] is False
    assert run("plastic_worm", **{**p, "z1": 1, "d1": mm(40)})["self_locking"] is True
    fast = full("plastic_worm", **{**p, "n1": rpm(3000)}, lubrication="dry")
    assert fast["result"]["ok"] is False and any("melts" in w for w in fast["warnings"])
    short = run("plastic_worm", **p, duty=0.25)
    assert short["temperature"] - 23 == NEAR((r["temperature"] - 23) / 4)
    assert "plastic" in bad("plastic_worm", **{**p, "wheel": "steel"})


# ------------------------------------------------------------------ compound planetary


def kinematics(zs: int, zp: int, z1: int, z2: int, zq: int) -> float:
    """Speed of the output ring for 1 of the sun: pitch speeds of each mesh as a linear system (sun, carrier, planet, ring)."""
    # unknown: carrier, planet, output ring; radii in half modules
    a = np.array(
        [
            [zs + zp, -zp, 0.0],  # sun-planet: zs ws = (zs + zp) wc - zp wp
            [z1 - zp, zp, 0.0],  # planet-fixed ring: (z1 - zp) wc + zp wp = 0
            [z2 - zq, zq, -z2],  # planet-output ring
        ],
        float,
    )
    return float(np.linalg.solve(a, [zs, 0, 0])[2])


@pytest.mark.parametrize(
    ("teeth"),
    [(12, 18, 48, 51, 18), (18, 18, 54, 57, 18), (15, 15, 45, 42, 15), (12, 18, 48, 42, 15)],
)
def test_compound_planetary(teeth: tuple[int, int, int, int, int]) -> None:
    zs, zp, z1, z2, zq = teeth
    p = {
        "z_sun": zs,
        "z_planet": zp,
        "z_ring_fixed": z1,
        "z_ring_out": z2,
        "z_planet_out": zq,
        "planets": 3,
    }
    r = run("compound_planetary", **p, mu=1e-9, T_in=1, n=rpm(100))
    assert 1 / r["ratio"] == NEAR(kinematics(zs, zp, z1, z2, zq))
    assert r["efficiency"] == NEAR(1, rel=1e-5) and r["efficiency_back"] == NEAR(1, rel=1e-5)
    assert r["T_out"] == NEAR(abs(r["ratio"]), rel=1e-5) and r["output_speed"] == NEAR(
        100 / r["ratio"]
    )
    low, high = (run("compound_planetary", **p, mu=mu) for mu in (0.05, 0.1))
    assert high["efficiency"] < low["efficiency"] < 1 and low["efficiency_back"] < low["efficiency"]
    lost = (1 - high["efficiency"]) / (1 - low["efficiency"])
    assert 1.5 < lost < 2.2  # nearly twice the friction, twice the loss


def test_compound_assembly_by_trying() -> None:
    """Three planets, each turned until it fits in the fixed ring: does it fit in the sun and in the second ring too?"""

    def fits(zs: int, zp: int, z1: int, z2: int, n: int) -> bool:
        for i in range(n):
            place = i / n
            good = False
            for k in range(zp):
                spin = (
                    k - place * (z1 - zp)
                ) / zp  # turns of the planet, meshing with the fixed ring
                second = (place * (z2 - zp) + spin * zp) % 1
                sun = (place * (zs + zp) - spin * zp) % 1
                if min(second, 1 - second) < 1e-9 and min(sun, 1 - sun) < 1e-9:
                    good = True
            if not good:
                return False
        return True

    for z2 in range(46, 56):
        if z2 == 48:
            continue
        r = run(
            "compound_planetary", z_sun=12, z_planet=18, z_ring_fixed=48, z_ring_out=z2, planets=3
        )
        assert r["assembles"] is fits(12, 18, 48, z2, 3), z2
    assert "stands still" in bad(
        "compound_planetary", z_sun=12, z_planet=18, z_ring_fixed=48, z_ring_out=48
    )
    assert "z_sun + 2" in bad(
        "compound_planetary", z_sun=12, z_planet=18, z_ring_fixed=60, z_ring_out=48
    )


def test_locked_from_the_output() -> None:
    r = run("compound_planetary", z_sun=12, z_planet=18, z_ring_fixed=48, z_ring_out=51, mu=0.45)
    assert r["efficiency"] < 0.5 and r["efficiency_back"] < 0.05


# ------------------------------------------------------------------ around the gearbox


def test_overhung_load_of_a_catalogue() -> None:
    for kind, factor in (("gear", 1.1), ("chain", 1.4), ("v_belt", 1.7), ("flat_belt", 2.5)):
        r = run("overhung_load", T=10, D=mm(50), element=kind, x=mm(20), span=mm(40))
        assert r["radial_load"] == NEAR(2 * 10 * factor / 0.05)
        near, far = np.linalg.solve(
            [[1, -1], [0, 0.04]], [r["radial_load"], r["radial_load"] * 0.02]
        )
        assert (r["near_bearing"], r["far_bearing"]) == NEAR((near, far))
    r = run(
        "overhung_load",
        T=10,
        D=mm(50),
        x=mm(20),
        span=mm(40),
        C=5000,
        n=rpm(100),
        shaft=mm(15),
        weight=10,
    )
    assert r["radial_load"] == NEAR(570) and r["bearing_hours"] == NEAR(
        (5000 / r["near_bearing"]) ** 3 * 1e6 / 6000
    )
    bend, twist = 32 * 570 * 0.02 / (math.pi * 0.015**3), 16 * 10 / (math.pi * 0.015**3)
    assert r["shaft_stress"] == NEAR(math.sqrt(bend**2 + 3 * twist**2))
    far = run(
        "overhung_load", T=10, D=mm(50), x=mm(40), span=mm(40), load_allowed=600, x_allowed=mm(20)
    )
    assert far["load_allowed_here"] == NEAR(600 * 60 / 80) and far["ok"] is False
    assert (
        run("overhung_load", T=10, D=mm(50), element="coupling", x=mm(20), span=mm(40))[
            "radial_load"
        ]
        == 0
    )


def test_service_factors() -> None:
    p = {"T_load": 10, "ratio": 10, "J_motor": 1e-4}
    for fa, name in ((0.2, "uniform"), (2, "moderate"), (8, "heavy"), (20, "extreme")):
        r = run("gearbox_selection", **p, J_load=fa * 1e-4 * 100, hours_per_day=8)
        assert r["load_class"] == name and r["inertia_ratio"] == NEAR(fa)
    assert (
        run("gearbox_selection", T_load=10, ratio=10, load="uniform", hours_per_day=24)[
            "service_factor"
        ]
        == 1.25
    )
    assert (
        run("gearbox_selection", T_load=10, ratio=10, load="heavy", hours_per_day=2)[
            "service_factor"
        ]
        == 1.25
    )
    often = run("gearbox_selection", T_load=10, ratio=10, load="moderate", starts_per_hour=60)
    assert often["load_class"] == "heavy" and often["T_needed"] == NEAR(15)
    r = run(
        "gearbox_selection",
        T_load=10,
        ratio=10,
        load="uniform",
        T_rated=12,
        n_out=rpm(30),
        efficiency=0.8,
    )
    assert (
        r["P_motor"] == NEAR(10 * math.pi / 0.8) and r["T_motor"] == NEAR(1.25) and r["ok"] is True
    )
    assert run("gearbox_selection", T_load=10, ratio=10, load="heavy", T_rated=12)["ok"] is False


def test_shaft_mounted() -> None:
    p = {"T": 30, "arm": 0.15, "d": mm(20), "D": mm(35), "length": mm(40)}
    r = run("shaft_mounted", **p, weight=50)
    assert r["arm_force"] == NEAR(200) and r["shaft_radial_load"] == NEAR(250)
    assert r["key_pressure"] == NEAR(3000 / (0.0025 * 0.034))
    bore = 0.02 + 2 * 0.0028
    assert r["hollow_shaft_stress"] == NEAR(16 * 30 * 0.035 / (math.pi * (0.035**4 - bore**4)))
    c = run("shaft_mounted", **p, mount="shrink_disc", safety=1, mu=0.1)
    assert 0.1 * c["clamp_force"] * 0.01 == NEAR(30)
    assert run("shaft_mounted", **p, p_allow=[10, "MPa"])["ok"] is False
    assert "larger than its bore" in bad("shaft_mounted", **{**p, "D": mm(20)})


def test_variator_ratchet_and_rack() -> None:
    v = run(
        "friction_drive",
        T_out=0.5,
        r_out=mm(25),
        r_min=mm(10),
        r_max=mm(40),
        mu=0.4,
        width=mm(5),
        safety=2,
        n1=rpm(100),
    )
    assert v["normal_force"] * 0.4 == NEAR(2 * 20) and v["range"] == NEAR(4)
    assert v["n_fast"] == NEAR(160) and v["n_slow"] == NEAR(40)
    assert (
        run(
            "friction_drive",
            T_out=0.5,
            r_out=mm(25),
            r_min=mm(10),
            r_max=mm(40),
            mu=0.4,
            width=mm(5),
            line_load_max=1000,
        )["ok"]
        is False
    )
    p = {
        "T": 2,
        "D": mm(60),
        "teeth": 20,
        "b": mm(10),
        "height": mm(3),
        "root": mm(5),
        "K_A": 1,
        "material": "PETG",
    }
    r = run("ratchet_pawl", **p)
    f = 4 / 0.057
    assert r["tooth_force"] == NEAR(f)
    assert r["root_stress"] == NEAR(
        math.hypot(6 * f * 0.003 / (0.01 * 0.005**2), math.sqrt(3) * 1.5 * f / (0.01 * 0.005))
    )
    assert run("ratchet_pawl", **p, pawls=2)["tooth_force"] == NEAR(f / 2) and r["step_deg"] == 18
    assert run("ratchet_pawl", **{**p, "T": 60})["ok"] is False
    k = run(
        "rack_pinion",
        mass=10,
        acceleration=2,
        vertical="yes",
        m=mm(2),
        z=20,
        v=0.5,
        b=mm(20),
        efficiency=0.9,
        material1="PETG",
    )
    assert k["force"] == NEAR(10 * (9.80665 + 2)) and k["torque"] == NEAR(k["force"] * 0.02 / 0.9)
    assert k["torque"] * k["speed"] * math.pi / 30 == NEAR(k["power"]) and k[
        "travel_per_turn"
    ] == NEAR(math.pi * 0.04)
    assert "material1" in bad("rack_pinion", F=10, m=mm(2), z=20, v=0.1, hours=10)


# ------------------------------------------------------------------ filaments and projects


def test_conductive_filaments_and_the_maker_without_sheets() -> None:
    r = run("print_material", conductive="yes")
    assert {"tcpoly_ice9_petg", "spectrum_pa6_cf15"} <= {m["id"] for m in r["materials"]}
    one = run("print_material", id="tcpoly_ice9_petg")
    assert one["conductivity_across_layers"] == NEAR(0.8) and one["conductivity_in_layers"] == NEAR(
        3
    )
    assert "SUNLU" in bad("print_material", maker="sunlu")
    assert len(filaments()) >= 116
    assert run("print_material", id="azurefilm_abs_plus")["softening"] == 94


@pytest.mark.parametrize("key", NEW_PROJECTS)
def test_every_family_of_gearboxes_reaches_its_end(key: str) -> None:
    r = full("project_run", id=key, use_examples="yes")
    for s in r["result"]["steps"]:
        assert s["result"].get("ok", True) is True, (key, s["name"], s["text"])


def test_projects_follow_their_inputs() -> None:
    def out(key: str, **v: Any) -> dict[str, Any]:
        r = full("project_run", id=key, use_examples="yes", values=v)["result"]
        return {s["name"]: s["result"] for s in r["steps"]}

    a, b = out("inline_gearmotor"), out("inline_gearmotor", Tm=0.35, motor="NEMA17")
    assert b["train"]["T_out"] < a["train"]["T_out"] and b["face"]["frame"] == "NEMA 17"
    two = out("two_stage_planetary")
    assert two["code"]["T_out"] == NEAR(two["second"]["T_out"]) and "-2-" in two["code"]["code"]
    worm = out("worm_gearmotor", n=900, duty=1)
    assert worm["pair"]["temperature"] > out("worm_gearmotor")["pair"]["temperature"]


# ------------------------------------------------------------------ second look, by another way


def test_worm_by_vectors_and_life() -> None:
    p: dict[str, Any] = {
        "m": mm(2),
        "z1": 2,
        "z2": 40,
        "d1": mm(20),
        "T2": 3,
        "n1": rpm(300),
        "wheel": "PETG",
        "mu": 1e-9,
    }
    r = run("plastic_worm", **p)
    w = 10 * math.pi
    assert r["sliding_speed"] == NEAR(
        math.hypot(w * 0.01, w * 0.01 * 2 * 2 / 20)
    )  # around and along the thread
    # without friction the tooth force is normal to the flank: 20 degrees in the section normal to the thread
    in_plane = math.hypot(r["worm_axial_force"], r["worm_tangential_force"])
    assert r["radial_force"] == NEAR(in_plane * math.tan(math.radians(20)))
    # stress on the normal module and the width that touches: same factors, so only the sizes count
    thin = run("plastic_worm", **p, b2=mm(10))
    assert thin["root_stress"] / r["root_stress"] == NEAR(r["b2"] / 0.01)
    wide = [run("plastic_worm", **p, b2=mm(b))["root_stress"] for b in (18, 30)]
    assert wide[0] == NEAR(wide[1])  # beyond 0.9 d1 the face does not touch
    lead = run("plastic_worm", **{**p, "z1": 4})
    cosines = math.cos(math.atan(0.4)) / math.cos(math.atan(0.2))
    assert r["root_stress"] / lead["root_stress"] == NEAR(cosines)
    # life: the allowable falls with the turns to the power 1/5.5, at the same temperature
    short, long = (run("plastic_worm", **p, hours=h) for h in (1000, 10000))
    assert short["allowable"] / long["allowable"] == NEAR(10 ** (1 / 5.5))


def test_split_ring_balance_and_even_planets() -> None:
    p = {"z_sun": 12, "z_planet": 18, "z_ring_fixed": 48, "z_ring_out": 51, "m": mm(1), "T_in": 1.0}
    r = run("compound_planetary", **p, planets=3)
    assert r["T_fixed"] == NEAR(r["T_out"] - 1)  # the three torques add up to zero
    assert r["tooth_force_out"] * 3 / 1.15 * 0.0255 == NEAR(
        r["T_out"]
    )  # 15 % more on the worst planet
    # two rings that suit 7 planets, a sun and a ring that do not: (12 + 48)/7
    assert run("compound_planetary", **{**p, "z_ring_out": 55}, planets=7)["assembles"] is False


def test_wheel_on_a_disc_by_slices() -> None:
    r = run(
        "friction_drive", T_out=0.5, r_out=mm(25), r_min=mm(10), r_max=mm(40), mu=0.4, width=mm(6)
    )
    x = np.linspace(-0.003, 0.003, 200001)
    slip = np.abs(x) / 0.01  # speed of the disc beside that of the wheel, as a share
    assert r["slip_edge"] == NEAR(float(slip.max()))
    assert 1 / r["efficiency_slow"] - 1 == NEAR(float(slip.mean()), rel=1e-4)


def test_gasket_shapes_and_thread_core() -> None:
    cord = run("case_gasket", section="round", height=mm(3), E=[6, "MPa"], squeeze=0.2, length=0.5)
    assert cord["contact_width"] == NEAR(2.4 * 0.003 * 0.2)
    flat = full("case_gasket", width=mm(15), height=mm(3), E=[6, "MPa"], squeeze=0.2, length=0.5)
    assert any("Wide and thin" in w for w in flat["warnings"])
    # the groove leaves room at the sides also where the rubber would fill it
    tight = run(
        "case_gasket", section="round", height=mm(3), E=[6, "MPa"], squeeze=0.06, length=0.5
    )
    assert tight["groove_width"] >= 0.0033
    assert run("thread_size", size="M10")["nut_minor_diameter"] == NEAR(
        0.010 - 5 / 8 * math.sqrt(3) * 0.0015, rel=1e-6
    )
