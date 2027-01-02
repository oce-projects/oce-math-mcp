"""Bought parts, mechanisms and processes (D213-D215), each compared with another way to the same number."""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest
from scipy.integrate import quad, solve_bvp

from oce_math_mcp.tools import eng_mechanisms as me
from tests.conftest import ROOT, call

NEAR = pytest.approx
G = 9.80665
EXAMPLES = json.loads((ROOT / "tests/examples_v071.json").read_text(encoding="utf-8"))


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
        assert r["result"].get("ok", True) is True or op == "bearing_clearance", r["formatted"]


# ------------------------------------------------------------------ bought parts


def test_flexure() -> None:
    e, b, t, long = 200e9, 0.02, 5e-4, 0.05
    i = b * t**3 / 12
    g = run(
        "flexure",
        kind="parallel_guide",
        E=e,
        b=b,
        t=t,
        length=long,
        travel=1e-3,
        strips=3,
        stress_allowed=MPa(200),
    )
    # each strip: two cantilevers of half length back to back
    half = (g["force"] / 3) * (long / 2) ** 3 / (3 * e * i)
    assert (
        2 * half == NEAR(1e-3)
        and g["stress"] == NEAR(g["force"] / 3 * long / 2 * t / 2 / i)
        and g["ok"]
        and run(
            "flexure", kind="parallel_guide", E=e, b=b, t=t, length=long, travel=g["travel_allowed"]
        )["stress"]
        == NEAR(200e6)
    )
    # the drop: half the integral of the slope squared of the S shaped strip
    drop = quad(lambda x: 0.5 * (6e-3 * (x / long - (x / long) ** 2) / long) ** 2, 0, long)[0]
    assert (
        g["drop"] == NEAR(drop)
        and g["buckling_load"] == NEAR(3 * math.pi**2 * e * i / long**2)
        and run(
            "flexure", kind="parallel_guide", E=e, b=b, t=t, length=long, force=g["force"], strips=3
        )["travel"]
        == NEAR(1e-3)
    )
    leaf = run("flexure", kind="leaf", E=e, b=b, t=t, length=long, angle_deg=2)
    assert leaf["moment"] == NEAR(e * i * math.radians(2) / long) and leaf["stress"] == NEAR(
        e * t / 2 * math.radians(2) / long
    )
    cross = run(
        "flexure",
        kind="cross_pivot",
        E=e,
        b=b,
        t=t,
        length=long,
        angle_deg=2,
        stress_allowed=MPa(30),
    )
    assert (
        cross["moment"] == NEAR(2 * leaf["moment"])
        and cross["stress"] == NEAR(leaf["stress"])
        and cross["angle_allowed_deg"] == NEAR(2 * 30e6 / cross["stress"])
        and not cross["ok"]
    )
    r, t = 3e-3, 5e-4
    n = run("flexure", kind="notch", E=71e9, b=0.01, t=t, r=r, moment=0.05)
    turn = quad(
        lambda x: 12 * 0.05 / (71e9 * 0.01 * (t + 2 * (r - math.sqrt(r * r - x * x))) ** 3),
        -r,
        r,
        points=[0],
        limit=500,
    )[0]
    assert math.radians(n["angle_deg"]) == NEAR(turn, rel=1e-5) and n["stiffness"] == NEAR(
        2 * 71e9 * 0.01 * t**2.5 / (9 * math.pi * math.sqrt(r)), rel=0.1
    )
    assert n["stress"] == NEAR(
        (0.325 + (2.7 * t + 5.4 * r) / (8 * r + t)) * 6 * 0.05 / (0.01 * t * t)
    )
    for p, word in (
        (dict(kind="leaf", r=1, length=1, angle_deg=1), "radius of a notch"),
        (dict(kind="notch", r=1, length=1), "leave out"),
        (dict(kind="parallel_guide", length=1, angle_deg=1), "straight line"),
        (dict(kind="leaf", length=1, travel=1), "hinge turns"),
        (dict(kind="leaf", length=1), "angle_deg or moment"),
        (dict(kind="parallel_guide", length=1), "travel or force"),
    ):
        assert word in bad("flexure", E=1e9, b=1, t=0.01, **p), p
    assert "10 degrees" in str(
        full("flexure", kind="leaf", E=e, b=b, t=1e-4, length=long, angle_deg=12)["warnings"]
    ) and "travel is large" in str(
        full("flexure", kind="parallel_guide", E=e, b=b, t=1e-4, length=long, travel=0.008)[
            "warnings"
        ]
    )


def test_locking_and_bonding() -> None:
    r = run(
        "locking_assembly",
        d=mm(40),
        D=mm(65),
        length=mm(25),
        p_shaft=MPa(180),
        T=600,
        F_axial=10e3,
        hub_yield=MPa(355),
        hub_D=mm(95),
    )
    hold = 180e6 * math.pi * 0.04 * 0.025 * 0.12
    assert (
        r["T_max"] == NEAR(hold * 0.02)
        and r["safety"] == NEAR(hold / math.hypot(600 / 0.02, 10e3))
        and r["p_hub"] == NEAR(180e6 * 40 / 65)
        and r["ok"]
    )
    # at the least hub the bore just yields by Lame (largest stress difference hoop = Re at the bore)
    a, o, pp = 0.0325, r["hub_D_least"] / 2, r["p_hub"]
    assert pp * (o * o + a * a) / (o * o - a * a) == NEAR(355e6)
    s = run(
        "locking_assembly",
        d=mm(40),
        D=mm(65),
        length=mm(25),
        screws=8,
        screw_force=14e3,
        cone_deg=10,
        cones=2,
    )
    pull = 8 * 14e3
    assert (
        s["p_shaft"]
        == NEAR(2 * pull / math.tan(math.radians(10) + math.atan(0.12)) / (math.pi * 0.04 * 0.025))
        and not s["self_locking"]
        and run(
            "locking_assembly",
            d=mm(40),
            D=mm(65),
            length=mm(25),
            screws=8,
            screw_force=14e3,
            cone_deg=5,
        )["self_locking"]
    )
    assert not run(
        "locking_assembly",
        d=mm(40),
        D=mm(65),
        length=mm(25),
        p_shaft=MPa(180),
        hub_yield=MPa(355),
        hub_D=mm(80),
    )["ok"]
    for p, word in (
        (dict(D=mm(30), p_shaft=1), "larger than the shaft"),
        (dict(D=mm(65), p_shaft=1, screws=3), "Give p_shaft"),
        (dict(D=mm(65), p_shaft=MPa(180), hub_yield=MPa(90)), "above its yield"),
        (dict(D=mm(65), p_shaft=1, hub_D=1), "judged with"),
    ):
        assert word in bad("locking_assembly", d=mm(40), length=mm(25), **p), p
    b = run(
        "bonded_hub",
        d=mm(25),
        length=mm(25),
        shear=MPa(20),
        T=80,
        F_axial=3000,
        gap_factor=0.8,
        T_factor=0.5,
        safety=2,
    )
    f = math.pi * 0.025**2 * 4e6
    assert (
        b["F_allowed"] == NEAR(f)
        and b["T_allowed"] == NEAR(f * 0.0125)
        and b["use"] == NEAR(math.hypot(80 / 0.0125, 3000) / f)
        and b["length_needed"] == NEAR(0.025 * b["use"])
        and b["ok"]
        and b["volume"] == NEAR(math.pi * 0.025**2 * 5e-5)
    )
    assert run("bonded_hub", d=mm(25), length=mm(25), shear=MPa(20), moving="yes")[
        "T_allowed"
    ] == NEAR(run("bonded_hub", d=mm(25), length=mm(25), shear=MPa(20))["T_allowed"] / 4)


def test_freewheel_and_coupling() -> None:
    p = dict(T=50, rollers=8, roller_d=mm(6), roller_length=mm(15), ring_d=mm(60))
    f = run("freewheel", p_allowed=MPa(3500), **p)
    n = 50 / (8 * 0.03) / math.tan(math.radians(3))
    assert f["normal_force"] == NEAR(n) and f["locks"] and f["ok"]
    # the same pressure from the half width of the contact of Hertz: a = sqrt(8 F R / (pi E' L)), p = 2 F / (pi a L)
    for radius, got in (
        (0.003, f["pressure_star"]),
        (1 / (1 / 0.003 - 1 / 0.03), f["pressure_ring"]),
    ):
        stiff = 210e9 / (2 * 0.91)
        half = math.sqrt(4 * n * radius / (math.pi * stiff * 0.015))
        assert got == NEAR(2 * n / (math.pi * half * 0.015))
    again = run("freewheel", **{**p, "T": f["T_allowed"]})
    assert (
        again["pressure_star"] == NEAR(3500e6)
        and not run("freewheel", wedge_deg=12, **p)["ok"]
        and not run("freewheel", p_allowed=MPa(1000), **p)["ok"]
        and "no room" in bad("freewheel", **{**p, "rollers": 40})
    )
    c = run(
        "coupling_choice",
        P=5500,
        n=rpm(1450),
        driver="engine_single",
        driven="moderate_shocks",
        starts_per_hour=150,
        T_ambient=50,
        overload="yes",
        shaft_d=mm(30),
    )
    t = 5500 / (1450 * math.pi / 30)
    assert (
        c["T_nominal"] == NEAR(t)
        and c["service_factor"] == NEAR(2 * 1.2)
        and c["T_coupling_elastomer"] == NEAR(t * 2.4 * 1.4)
        and c["T_slip"] == NEAR(1.3 * 2 * t)
        and c["shaft_stress"] == NEAR(16 * t * 2.4 / (math.pi * 2.7e-5))
    )
    stiff = run("coupling_choice", T=10, backlash="yes", misalignment="none")["kinds"]
    assert (
        "rigid sleeve or flange" in stiff
        and "gear coupling" not in stiff
        and run("coupling_choice", T=10, misalignment="parallel")["kinds"]
        == ["Oldham", "universal joint shaft"]
        and "No kind" in bad("coupling_choice", T=10, misalignment="parallel", backlash="yes")
    )
    assert [
        run("coupling_choice", T=1, T_ambient=x)["T_coupling_elastomer"] for x in (30, 40, 60, 61)
    ] == NEAR([1, 1.2, 1.4, 1.8]) and [
        run("coupling_choice", T=1, starts_per_hour=x)["T_coupling"] for x in (100, 200, 400, 401)
    ] == NEAR([1, 1.2, 1.4, 1.6])


def test_ball_table_and_rotary_actuator() -> None:
    b = run(
        "ball_transfer",
        mass=300,
        length=0.5,
        width=0.8,
        load_each=900,
        table_length=2,
        table_width=1,
        surface="wood",
    )
    assert (
        b["pitch"] == NEAR(0.5 / 3.5)
        and b["balls_under_load"] == 3 * 5
        and b["load_on_a_ball"] == NEAR(100 * G)
        and not b["ok"]
        and b["balls"] == 14 * 7
        and b["push"] == NEAR(9 * G)
    )
    assert "Fewer than 3" in bad("ball_transfer", mass=1, length=0.3, width=0.3, pitch=0.25)
    r = run(
        "rotary_actuator",
        kind="rack",
        p=6e5,
        D=mm(50),
        pinion_d=mm(40),
        racks=2,
        angle_deg=180,
        time=0.5,
        J=0.05,
        T=5,
        efficiency=0.9,
        energy_allowed=1,
    )
    f = 6e5 * math.pi * 0.025**2 * 2
    assert (
        r["T"] == NEAR(f * 0.02 * 0.9)
        and r["volume"] * 6e5 == NEAR(f * 0.02 * math.pi)
        and r["free_air"] == NEAR(r["volume"] * 701325 / 101325)
        and r["flow"] == NEAR(r["volume"] * 2)
        and r["speed_mean"] == NEAR(2 * math.pi)
    )
    # constant acceleration from rest: angle = a t^2 / 2
    acc = 2 * math.pi / 0.25
    assert (
        r["T_to_accelerate"] == NEAR(0.05 * acc)
        and r["energy_at_the_stop"] == NEAR(0.05 * acc * math.pi)
        and not r["ok"]
    )
    v = run(
        "rotary_actuator",
        kind="vane",
        p=6e5,
        vane_d=mm(80),
        shaft_d=mm(20),
        vane_width=mm(50),
        efficiency=1,
        angle_deg=270,
    )
    assert v["T"] == NEAR(quad(lambda x: 6e5 * 0.05 * x, 0.01, 0.04)[0]) and v["T"] * math.radians(
        270
    ) == NEAR(6e5 * v["volume"])
    assert (
        "One vane"
        in bad(
            "rotary_actuator",
            kind="vane",
            p=6e5,
            vane_d=mm(80),
            shaft_d=mm(20),
            vane_width=mm(50),
            vanes=2,
            angle_deg=120,
        )
        and "smaller"
        in bad("rotary_actuator", kind="vane", p=6e5, vane_d=1, shaft_d=2, vane_width=1)
        and "time of the stroke" in bad("rotary_actuator", kind="rack", p=6e5, D=1, pinion_d=1, J=1)
    )
    assert (
        run("rotary_actuator", kind="rack", p=6e5, D=mm(50), pinion_d=mm(40), T=12)["ok"]
        and not run(
            "rotary_actuator", kind="rack", p=6e5, D=mm(50), pinion_d=mm(40), T=12, J=0.01, time=1
        )["ok"]
    )


def test_positioning_and_trolley() -> None:
    p = run(
        "positioning_error",
        travel=0.6,
        pitch_error=[20, "um"],
        backlash=[5, "um"],
        encoder_step=[1, "um"],
        abbe_offsets=[mm(100), mm(50)],
        angles_urad=[50, 20],
        dT=3,
        expansion=12e-6,
        force=100,
        stiffness=5e7,
        squareness_urad=10,
        travel_y=0.3,
        allowed=[20, "um"],
    )
    parts = [40, 5, 1, 5, 1, 21.6, 2, 3]
    assert (
        p["worst"] == NEAR(sum(parts) * 1e-6)
        and p["likely"] == NEAR(math.sqrt(sum(x * x for x in parts)) * 1e-6)
        and p["first_cause"] == "pitch of the screw"
        and not p["ok"]
        and list(p["parts"].values()) == sorted(p["parts"].values(), reverse=True)
    )
    assert (
        "go together" in bad("positioning_error", travel=1, abbe_offsets=[1])
        and "two lists" in bad("positioning_error", travel=1, abbe_offsets=[1], angles_urad=[1, 2])
        and "at least one" in bad("positioning_error", travel=1)
    )
    q = dict(
        mass=800,
        speed=0.5,
        slope_percent=3,
        acceleration=0.3,
        driven_share=0.6,
        mu=0.2,
        rolling=0.01,
        efficiency=0.8,
        wheel_d=mm(150),
    )
    t = run("trolley_drive", **q)
    a = math.atan(0.03)
    steady = 800 * G * (math.sin(a) + 0.01 * math.cos(a))
    assert (
        t["pull_steady"] == NEAR(steady)
        and t["pull_start"] == NEAR(steady + 240)
        and t["grip"] == NEAR(0.12 * 800 * G * math.cos(a))
        and t["P_start"] == NEAR((steady + 240) * 0.5 / 0.8)
        and t["P_steady"] == NEAR(steady * 0.625)
        and t["wheel_torque"] == NEAR((steady + 240) * 0.075)
        and t["wheel_speed"] == NEAR(0.5 / 0.075)
    )
    most = run("trolley_drive", **{**q, "slope_percent": t["slope_most_percent"]})
    assert (
        most["grip"] == NEAR(1.3 * most["pull_start"], rel=3e-3)
        and run(
            "trolley_drive",
            **{k: v for k, v in q.items() if k != "driven_share"},
            pressed_force=t["pressed_force_needed"] * 1.0001,
        )["ok"]
    )
    assert not run("trolley_drive", **{**q, "mu": 0.05})["ok"] and "Give pressed_force" in bad(
        "trolley_drive", pressed_force=1, **q
    )


def test_bearing_grease_and_clearance() -> None:
    g = dict(d=mm(50), D=mm(90), B=mm(20), n=rpm(1500))
    b = run("bearing_grease", **g)
    hours = 10 * (14e6 / (1500 * math.sqrt(50)) - 200)
    assert (
        b["interval_h"] == NEAR(hours)
        and b["refill"] == NEAR(0.009)
        and b["ndm"] == NEAR(105000)
        and b["ok"]
    )
    assert (
        run("bearing_grease", T=85, vertical="yes", **g)["interval_h"] == NEAR(hours / 4)
        and run("bearing_grease", kind="spherical_roller", **g)["interval_h"] == NEAR(hours / 10)
        and run("bearing_grease", kind="needle", dirty="yes", shocks="yes", **g)["interval_h"]
        == NEAR(hours / 8)
    )
    assert not run("bearing_grease", **{**g, "n": rpm(12000)})["ok"] and b["first_fill"] == NEAR(
        0.3 * 0.9e-6 * math.pi / 4 * (8100 - 2500) * 20
    )
    c = run(
        "bearing_clearance",
        d=mm(50),
        D=mm(90),
        clearance_min=[18, "um"],
        clearance_max=[36, "um"],
        shaft_over_min=[2, "um"],
        shaft_over_max=[18, "um"],
        housing_over_max=[9, "um"],
        dT=10,
    )
    inner, outer = 50 / 60, 80 / 90
    lost = 18 * 50 / 52 * inner + 9 * 90 / 92 * outer + 12e-6 * 10 * 70e3
    assert (
        c["working_min"] == NEAR((18 - lost) * 1e-6)
        and c["working_max"] == NEAR((36 - 2 * 50 / 52 * inner - 8.4) * 1e-6)
        and not c["ok"]
        and c["lost_shaft"][1] == NEAR(18e-6 * 50 / 52 * inner)
    )
    # the ring on a solid shaft of the same steel: growth of its outside by Lame, d / F times the interference
    hollow = run(
        "bearing_clearance",
        d=mm(50),
        D=mm(90),
        clearance_min=[18, "um"],
        clearance_max=[36, "um"],
        shaft_over_max=[18, "um"],
        hollow_d=mm(30),
    )
    a, m, o = 0.015, 0.025, 0.03
    u = 18e-6 * 50 / 52
    press = u / (2 * m) / ((m * m + a * a) / (m * m - a * a) + (o * o + m * m) / (o * o - m * m))
    assert hollow["lost_shaft"][1] == NEAR(2 * o * press * 2 * m * m / (o * o - m * m))
    assert run("bearing_clearance", d=mm(50), D=mm(90), clearance_min=0, clearance_max=[36, "um"])[
        "ok"
    ] and "above clearance_max" in bad(
        "bearing_clearance", d=1, D=2, clearance_min=2, clearance_max=1
    )


# ------------------------------------------------------------------ gears


def test_involute_function() -> None:
    assert run("involute_function", angle_deg=20)["inv"] == NEAR(0.014904383867, rel=1e-9) and run(
        "involute_function", angle_deg=14.5
    )["inv"] == NEAR(0.0055448, rel=1e-5)
    for a in (1.0, 20.0, 45.0, 80.0):
        assert run("involute_function", inv=math.tan(math.radians(a)) - math.radians(a))[
            "angle_deg"
        ] == NEAR(a)
    # thickness at the tip of a standard gear, against points of the two flanks
    m, z = 2.0, 20
    base, d, tip = m * z * math.cos(math.radians(20)), m * z, m * (z + 2)
    r = run(
        "involute_function",
        base_d=mm(base),
        at_d=mm(tip),
        thickness_d=mm(d),
        tooth_thickness=mm(math.pi * m / 2),
    )
    roll = math.sqrt((tip / base) ** 2 - 1)
    start = math.pi / 2 / z + me.inv(math.radians(20))
    assert r["thickness_there"] * 1e3 == NEAR(tip * (start - (roll - math.atan(roll)))) and r[
        "angle_deg"
    ] == NEAR(math.degrees(math.acos(base / tip)))
    for p, word in (
        ({}, "Give angle_deg"),
        (dict(angle_deg=90), "below 90"),
        (dict(angle_deg=5, at_d=1), "count with base_d"),
        (dict(base_d=2, at_d=1), "no involute"),
        (dict(base_d=2, at_d=3, tooth_thickness=1, thickness_d=1), "outside the base"),
    ):
        assert word in bad("involute_function", **p), p


def test_gear_accuracy() -> None:
    # d 50 to 125, m 2 to 3.5, b 20 to 40, grade 5 in the tables of 1995: 6.0, 18, 8.5 (round), 8.5 um
    r = run("gear_accuracy", m=mm(3), z=30, b=mm(30), grade=5)
    assert (
        r["single_pitch"] == NEAR(6.0e-6, rel=0.03)
        and r["total_pitch"] == NEAR(19e-6, rel=0.03)
        and r["helix"] == NEAR(8.5e-6, rel=0.03)
        and r["profile"]
        == NEAR((3.2 * math.sqrt(math.sqrt(7)) + 0.22 * math.sqrt(math.sqrt(6250)) + 0.7) * 1e-6)
    )
    seven = run("gear_accuracy", m=mm(3), z=30, b=mm(30), grade=7)
    assert all(
        seven[k] == NEAR(2 * r[k])
        for k in ("single_pitch", "total_pitch", "profile", "helix", "runout")
    ) and r["runout"] == NEAR(0.8 * r["total_pitch"])
    assert (
        [
            run("gear_accuracy", m=mm(3), z=30, b=mm(30), v=v)["grade"]
            for v in (1, 4, 5, 15, 20, 50, 60)
        ]
        == [10, 9, 8, 7, 6, 5, 4]
        and "1, the finest" in bad("gear_accuracy", m=mm(3), z=30, b=mm(30), grade=13)
        and "grades hold" in bad("gear_accuracy", m=mm(0.1), z=30, b=mm(30))
    )


def test_spiral_bevel_forces_from_vectors() -> None:
    p = dict(z1=11, z2=41, T=200, d_mean=mm(50), spiral_deg=35)
    for hand in ("left", "right"):
        for turns in ("clockwise", "counterclockwise"):
            r = run("spiral_bevel", pinion_hand=hand, pinion_turns=turns, **p)
            # the wheel takes the opposite force: axial of one is radial of the other at 90 degrees
            assert r["F_axial_gear"] == NEAR(r["F_radial_pinion"]) and r["F_radial_gear"] == NEAR(
                r["F_axial_pinion"]
            )
            total = math.sqrt(
                r["F_axial_pinion"] ** 2 + r["F_radial_pinion"] ** 2 + r["F_tangent"] ** 2
            )
            assert total == NEAR(8000 / math.cos(math.radians(20)) / math.cos(math.radians(35)))
    a = run("spiral_bevel", pinion_hand="left", pinion_turns="clockwise", **p)["F_axial_pinion"]
    assert a > 0 > run("spiral_bevel", pinion_hand="right", pinion_turns="clockwise", **p)[
        "F_axial_pinion"
    ] and a == NEAR(
        run("spiral_bevel", pinion_hand="right", pinion_turns="counterclockwise", **p)[
            "F_axial_pinion"
        ]
    )
    straight = run("spiral_bevel", z1=20, z2=20, T=100, d_mean=0.1, spiral_deg=0)
    assert straight["F_axial_pinion"] == NEAR(
        2000 * math.tan(math.radians(20)) * math.sin(math.pi / 4)
    ) and straight["cone_pinion_deg"] == NEAR(45)
    flat = run("spiral_bevel", z1=20, z2=40, T=100, d_mean=0.1, spiral_deg=0, shaft_angle_deg=60)
    assert math.sin(math.radians(flat["cone_gear_deg"])) == NEAR(
        2 * math.sin(math.radians(flat["cone_pinion_deg"]))
    ) and flat["cone_gear_deg"] + flat["cone_pinion_deg"] == NEAR(60)
    h = run("spiral_bevel", gear_spiral_deg=25, n1=rpm(1500), **{**p, "spiral_deg": 50})
    # along the normal of the teeth both wheels go at the same speed
    v1, v2 = 1500 * math.pi / 30 * 0.025, 1500 * math.pi / 30 * 11 / 41 * h["d_gear_mean"] / 2
    assert (
        v1 * math.cos(math.radians(50)) == NEAR(v2 * math.cos(math.radians(25)))
        and h["sliding_speed"]
        == NEAR(v1 * math.sin(math.radians(50)) - v2 * math.sin(math.radians(25)))
        and h["enlarged"] == NEAR(math.cos(math.radians(25)) / math.cos(math.radians(50)))
        and h["pinion_growth"] == NEAR(h["enlarged"])
    )
    assert "larger than that of the wheel" in bad("spiral_bevel", gear_spiral_deg=40, **p)


def test_face_gear_against_the_shape_of_the_cutter() -> None:
    m, z1, z2 = 1.0, 18, 90
    r = run("face_gear", m=mm(m), z1=z1, z2=z2)
    base = m * z1 / 2 * math.cos(math.radians(20))
    assert r["inner_radius_limit"] * 1e3 == NEAR(5 * base) and r["tip_at_pitch"] * 1e3 == NEAR(
        math.pi * m / 2 - 2 * m * math.tan(math.radians(20))
    )
    # at the outer radius: the space of the pinion, cut by straight flanks that touch it, closes at the height of the tip
    roll = r["outer_radius_pointed"] * 1e3 / 5
    a = math.acos(base / roll)
    space = 2 * roll * (math.pi / 2 / z1 - me.inv(math.radians(20)) + me.inv(a))
    assert (
        space == NEAR(2 * (roll - 9 + 1) * math.tan(a))
        and roll > 9
        and run("face_gear", m=mm(m), z1=z1, z2=z2, addendum=0.8)["outer_radius_pointed"]
        > r["outer_radius_pointed"]
    )
    assert r["width_most"] == NEAR(
        r["outer_radius_pointed"] - r["inner_radius_limit"]
    ) and "ratio of about 3" in str(full("face_gear", m=mm(1), z1=20, z2=40)["warnings"])


def test_differential_and_intermittent() -> None:
    p = dict(T=300, ratio=4, n=rpm(1500), track=1.5, radius=10, wheel_r=0.3)
    d = run("gear_differential", grip_left=1000, grip_right=5000, bias=2.5, **p)
    assert (
        d["T_slow_most"] + d["T_fast_least"] == NEAR(1200)
        and d["T_slow_most"] / d["T_fast_least"] == NEAR(2.5)
        and d["w_outer"] / d["w_inner"] == NEAR(10.75 / 9.25)
        and d["w_outer"] + d["w_inner"] == NEAR(2 * 375 * math.pi / 30)
    )
    assert (
        d["pull"] == NEAR(3500)
        and d["pull_open"] == NEAR(2000)
        and d["pull_locked"] == NEAR(4000)
        and run("gear_differential", grip_left=1000, grip_right=1500, lock=1, **p)["pull"]
        == NEAR(2500)
    )
    assert (
        run("gear_differential", grip_left=0, grip_right=5000, bias=3, **p)["pull"] == 0
        and run("gear_differential", grip_left=5000, grip_right=5000, **p)["pull"] == NEAR(4000)
        and run("gear_differential", T=1)["bias"] == 1
    )
    for q, word in (
        (dict(lock=0.5, bias=2), "Give lock"),
        (dict(bias=0.5), "or more"),
        (dict(lock=2), "0, open"),
        (dict(radius=5), "counts with n"),
    ):
        assert word in bad("gear_differential", T=1, **q), q
    i = run("intermittent_gear", teeth_full=40, z2=30, stops=3, n1=rpm(30), J=0.001, sectors=2)
    assert (
        i["teeth_cut"] == 10
        and i["step_deg"] == NEAR(120)
        and i["move_share"] == NEAR(0.5)
        and i["time_step"] + i["time_stop"] == NEAR(1)
        and i["time_step"] == NEAR(0.5)
        and i["energy_of_the_shock"] == NEAR(0.0005 * (math.pi * 4 / 3) ** 2)
        and i["turns_for_one"] == NEAR(1.5)
    )
    assert (
        run("intermittent_gear", teeth_full=40, z2=30, teeth_cut=4)["stops_in_a_turn"] == 15
        and "cannot be divided" in bad("intermittent_gear", teeth_full=40, z2=30, stops=4)
        and "fewer than those" in bad("intermittent_gear", teeth_full=10, z2=30, stops=3)
    )
    assert "0.5 m/s" in str(
        full("intermittent_gear", teeth_full=40, z2=30, stops=3, n1=rpm(300), m=mm(3))["warnings"]
    )


# ------------------------------------------------------------------ belts, chains, linkages


def test_ribbed_belt_and_path() -> None:
    p = dict(profile="PJ", P=2000, n1=rpm(3000), d1=mm(60), d2=mm(120), C=mm(300), rib_force=40)
    r = run("ribbed_belt", **p)
    length, wraps, _ = me.belt_path([(0, 0, 0.03, 1), (0.3, 0, 0.06, 1)])
    assert (
        r["length"] == NEAR(length)
        and math.radians(r["wrap_small_deg"]) == NEAR(wraps[0])
        and sum(wraps) == NEAR(2 * math.pi)
    )
    v = 3000 * math.pi / 30 * 0.03
    useful = 2400 / v
    ratio = math.exp(min(2.5, 0.35 / math.sin(math.radians(20)) * wraps[0]))
    tight = useful / (1 - 1 / ratio)
    assert (
        r["pull"] == NEAR(useful)
        and r["ribs_needed"] == math.ceil(tight / 40)
        and r["tension_still"] == NEAR((tight + tight / ratio) / 2)
        and r["shaft_load"] == NEAR((tight + tight / ratio) * math.sin(wraps[0] / 2))
        and r["belt_width"] == NEAR(r["ribs"] * 2.34e-3)
        and r["ok"]
    )
    assert (
        not run("ribbed_belt", ribs=2, **p)["ok"]
        and not run("ribbed_belt", **{**p, "profile": "PL"})["ok"]
        and "only itself" in bad("ribbed_belt", mass_per_rib=1, **p)
        and "larger than the sum" in bad("ribbed_belt", **{**p, "C": mm(80)})
    )
    heavy = run("ribbed_belt", mass_per_rib=0.01, **p)
    assert heavy["ribs_needed"] == math.ceil(tight / (40 - 0.01 * v * v))


def test_belt_path_against_points() -> None:
    tri = run("belt_path", pulleys=[[0, 0, 60], [200, 0, 60], [100, 150, 60]])
    # equal pulleys: perimeter of the centres and one whole circle
    assert tri["length"] * 1e3 == NEAR(200 + 2 * math.hypot(100, 150) + 60 * math.pi) and sum(
        tri["wraps_deg"]
    ) == NEAR(360)
    # with unlike pulleys, all inside: the hull of many points of the circles
    wheels = [(0, 0, 30), (200, 10, 50), (100, 150, 20)]
    t = np.linspace(0, 2 * math.pi, 20001)
    from scipy.spatial import ConvexHull

    hull = ConvexHull(
        np.vstack([np.column_stack([x + r * np.cos(t), y + r * np.sin(t)]) for x, y, r in wheels])
    )
    assert run("belt_path", pulleys=[[x, y, 2 * r] for x, y, r in wheels])["length"] * 1e3 == NEAR(
        hull.area, rel=1e-6
    )
    out = run("belt_path", pulleys=[[0, 0, 60], [200, 0, 60], [100, 20, 40, "outside"]])
    # the back idler pushes the upper side down: tangent lengths and arcs by hand, symmetric
    k = 30 + 20
    far = math.hypot(100, 20)
    span = math.sqrt(far**2 - k**2)
    tilt = math.asin(k / far) - math.atan2(20, 100)
    assert (
        out["spans"][1] * 1e3 == NEAR(span)
        and math.radians(out["wraps_deg"][2]) == NEAR(2 * tilt)
        and out["length"] * 1e3 == NEAR(200 + 2 * span + 2 * 30 * (math.pi + tilt) + 20 * 2 * tilt)
    )
    moved = run(
        "belt_path",
        pulleys=[[0, 0, 60], [200, 0, 60], [100, 150, 60]],
        length_wanted=mm(780),
        move=3,
        direction_deg=90,
    )
    assert run(
        "belt_path", pulleys=[[0, 0, 60], [200, 0, 60], [100, 150 + moved["move_by"] * 1e3, 60]]
    )["length"] == NEAR(0.78)
    for q, word in (
        (dict(pulleys=[[0, 0, 60]]), "2 to 12"),
        (dict(pulleys=[[0, 0, 60], [10, 0, 60]]), "touch"),
        (dict(pulleys=[[0, 0, 60], [100, 150, 60], [200, 0, 60]]), "counterclockwise"),
        (dict(pulleys=[[0, 0, 60], [200, 0, 60, "over"]]), "fourth value"),
        (
            dict(pulleys=[[0, 0, 60], [200, 0, 60]], length_wanted=9, move=2, direction_deg=0),
            "does not give",
        ),
    ):
        assert word in bad("belt_path", **q), q


def test_link_chain() -> None:
    # EN 818-2: working load of grade 8 chain, in t
    for d, tonnes in ((6, 1.12), (8, 2.0), (10, 3.15), (13, 5.3), (16, 8.0), (20, 12.5)):
        assert run("link_chain", d=mm(d))["working_mass"] / 1e3 == NEAR(tonnes, rel=0.04), d
    two = run("link_chain", d=mm(10), load=2000, legs=2, angle_deg=45)
    assert (
        two["force_on_a_leg"] == NEAR(1000 * G * math.sqrt(2))
        and run("link_chain", d=mm(10), load=2000, legs=4, angle_deg=45)["force_on_a_leg"]
        == NEAR(2000 / 3 * G * math.sqrt(2))
        and run("link_chain", d=mm(10), load=2000)["force_on_a_leg"] == NEAR(2000 * G)
    )
    w = run("link_chain", d=mm(10), pockets=6, T=100, length=10)
    # a polygon with sides in turn of pitch + d and pitch - d, as flat and upright links lie
    a, b = 0.03 + 0.01, 0.03 - 0.01
    q = math.pi / 6
    assert (
        w["wheel_d"] == NEAR(math.sqrt(a * a + b * b + 2 * a * b * math.cos(q)) / math.sin(q))
        and w["advance"] == NEAR(0.36)
        and w["pull_of_the_wheel"] == NEAR(200 / w["wheel_d"])
        and w["mass"] == NEAR(22, rel=0.05)
    )
    assert (
        "grade 80, 100 or 120" in str(full("link_chain", d=mm(10), grade=30)["warnings"])
        and not run("link_chain", d=mm(6), load=5000)["ok"]
        and "above 60" in bad("link_chain", d=mm(6), load=5000, legs=2, angle_deg=70)
        and "counts with pockets" in bad("link_chain", d=mm(6), T=1)
    )


def test_toggle_and_pantograph() -> None:
    p = dict(a=mm(100), b=mm(140), angle_deg=6, F=500)
    t = run("toggle_linkage", **p)

    # virtual work: the knee goes down by dy, the end moves by dx
    def span(h: float) -> float:
        return math.sqrt(0.01 - h * h) + math.sqrt(0.0196 - h * h)

    h, e = 0.1 * math.sin(math.radians(6)), 1e-6
    assert (
        t["gain"] == NEAR(2 * e / (span(h - e) - span(h + e)), rel=1e-5)
        and t["stroke_left"] == NEAR(0.24 - span(h))
        and t["thrust_on_an_arm"] == NEAR(t["F_out"] / math.cos(math.radians(6)))
    )
    assert run("toggle_linkage", mu=0.1, pin_d=mm(20), **p)["gain"] < t["gain"] and run(
        "toggle_linkage", mu=0.1, pin_d=mm(20), **p
    )["gain"] == NEAR(
        1
        / (
            math.tan(math.radians(6) + math.asin(0.02))
            + math.tan(math.asin(0.1 * math.sin(math.radians(6)) / 0.14) + math.asin(0.002 / 0.14))
        )
    )
    back = run(
        "toggle_linkage",
        a=mm(100),
        b=mm(140),
        angle_deg=6,
        F_out=t["F_out"],
        area=[200, "mm2"],
        arms=2,
    )
    assert (
        back["F"] == NEAR(500)
        and back["shortening"] == NEAR(t["F_out"] / 2 * 0.24 / (210e9 * 2e-4))
        and "dead point, and stays"
        in str(
            full("toggle_linkage", a=mm(100), b=mm(100), angle_deg=0.5, F=5000, area=[20, "mm2"])[
                "warnings"
            ]
        )
    )
    g = run("toggle_linkage", a=mm(300), ratio=3)
    assert (
        g["arm_to_pivot"] == NEAR(0.1)
        and g["force_ratio"] == NEAR(1 / 3)
        and "pantograph" in bad("toggle_linkage", a=1, ratio=3, F=1)
        and "small, a few degrees" in bad("toggle_linkage", a=mm(200), b=mm(50), angle_deg=30, F=1)
    )


def test_earth_and_mixing() -> None:
    assert (
        run("earth_data", latitude_deg=0)["g"] == NEAR(9.7803253359)
        and run("earth_data", latitude_deg=90)["g"] == NEAR(9.8321849378)
        and run("earth_data")["g"] == NEAR(9.80620, abs=2e-5)
    )
    up = run("earth_data", latitude_deg=45, altitude=1000)
    assert up["g"] == NEAR(9.80620 - 3.0833e-3, abs=3e-5)
    e = run("earth_data", latitude_deg=-90)
    assert (
        e["surface"] == NEAR(510.0656e12, rel=1e-5)
        and e["volume"] == NEAR(1083.207e18, rel=1e-5)
        and e["mass"] == NEAR(5.972e24, rel=1e-3)
        and e["density"] == NEAR(5513, rel=1e-3)
        and e["day_of_the_stars"] == NEAR(86164.1, abs=0.1)
        and e["degree_of_longitude"] == NEAR(0, abs=1e-6)
    )
    assert (
        run("earth_data", latitude_deg=45)["degree_of_latitude"] == NEAR(111131.8, abs=1)
        and run("earth_data", latitude_deg=60)["degree_of_longitude"] == NEAR(55800.3, abs=1)
        and run("earth_data", latitude_deg=0)["speed_of_the_ground"] == NEAR(465.1, abs=0.1)
    )
    m = run("mixing", contents=[90, 30], wanted=50, amount=60)
    assert m["amounts"] == NEAR([20, 40]) and run(
        "mixing", contents=[90, 30], amounts=m["amounts"]
    )["content"] == NEAR(50)
    three = run("mixing", contents=[90, 60, 20], wanted=50, amount=100)
    assert sum(three["amounts"]) == NEAR(100) and sum(
        a * c for a, c in zip(three["amounts"], (90, 60, 20), strict=True)
    ) == NEAR(5000)
    cheap = run("mixing", contents=[90, 60, 20, 50], wanted=50, amount=100, prices=[9, 3, 1, 5])
    brute = min(
        9 * a + 3 * b + c + 5 * (100 - a - b - c)
        for a in range(0, 101)
        for b in range(0, 101 - a)
        for c in range(0, 101 - a - b)
        if 90 * a + 60 * b + 20 * c + 50 * (100 - a - b - c) == 5000
    )
    assert (
        cheap["cost"] == NEAR(250)
        and cheap["cost"] <= brute + 1e-9
        and run("mixing", contents=[90, 20, 50], wanted=50, prices=[9, 9, 1])["amounts"]
        == NEAR([0, 0, 100])
    )
    add = run("mixing", contents=[100, 20], amounts=[0, 50], wanted=40)
    assert add["add_of_the_first"] == NEAR(50 * 20 / 60) and run(
        "mixing", contents=[30, 30], wanted=30
    )["amounts"] == NEAR([100, 0])
    for q, word in (
        (dict(contents=[1]), "content of each part"),
        (dict(contents=[1, 2], wanted=5), "not between"),
        (dict(contents=[1, 2], amounts=[1]), "one for each"),
        (dict(contents=[10, 20], amounts=[1, 1], wanted=18), "wrong side"),
    ):
        assert word in bad("mixing", **q), q


# ------------------------------------------------------------------ processes


def test_brazing_and_jet() -> None:
    b = run(
        "brazing",
        t=mm(1),
        d=mm(18),
        braze_strength=MPa(70),
        sheet_strength=MPa(220),
        tension=0.9,
        rho=9000,
        contact_deg=0,
    )
    area = math.pi / 4 * (0.018**2 - 0.016**2)
    assert (
        b["overlap_needed"] * math.pi * 0.018 * 70e6 == NEAR(area * 220e6)
        and b["efficiency"] == NEAR(1)
        and b["rise"] * 9000 * G * 1e-4 == NEAR(1.8)
        and b["ok"]
        and b["filler_volume"] == NEAR(1.25 * math.pi * 0.018 * b["overlap"] * 1e-4)
    )
    f = run(
        "brazing", t=mm(2), width=mm(30), braze_strength=MPa(60), F=5000, safety=3, overlap=mm(5)
    )
    assert (
        f["overlap_needed"] == NEAR(15000 / (60e6 * 0.03))
        and not f["ok"]
        and f["breaks_at"] == NEAR(9000)
        and "Give width" in bad("brazing", t=1, d=5, width=1, braze_strength=1)
        and "Give F" in bad("brazing", t=1, width=1, braze_strength=1)
    )
    p = dict(
        p=MPa(380),
        orifice_d=mm(0.33),
        t=mm(20),
        abrasive=[450, "g/min"],
        nozzle_d=mm(1),
        material="stainless_steel",
    )
    j = run("water_jet", length=2, abrasive_price=0.3, **p)
    # Bernoulli with the density that grows: the work of the pressure on a kilogram
    work = quad(lambda x: 1 / (1000 * (1 + x / 300e6) ** 0.1368), 0, 380e6)[0]
    assert (
        j["v"] == NEAR(math.sqrt(2 * work))
        and j["jet_power"] == NEAR(500 * j["flow"] * j["v"] ** 2)
        and j["recoil"] * j["v"] / 2 == NEAR(j["jet_power"])
        and j["pump_power"] == NEAR(380e6 * j["flow"] / 0.75)
    )
    want = (83.4 * 380**1.594 * 0.33**1.374 * 450**0.343 / (788 * 3 * 20)) ** 1.15
    assert (
        j["cutting_speed"] * 6e4 == NEAR(want)
        and j["time"] == NEAR(2 / j["cutting_speed"])
        and j["abrasive_cost"] == NEAR(j["time"] * 0.0075 * 0.3)
        and j["abrasive_per_metre"] == NEAR(0.0075 / j["cutting_speed"])
    )
    assert (
        run("water_jet", machinability=83.4, **{k: v for k, v in p.items() if k != "material"})[
            "cutting_speed"
        ]
        == NEAR(j["cutting_speed"])
        and "50 to 700" in bad("water_jet", p=1e6, orifice_d=mm(0.3))
        and "needs t" in bad("water_jet", p=MPa(300), orifice_d=mm(0.3), material="glass")
        and "quality" in bad("water_jet", quality=9, **p)
    )


def test_spark_and_rolling() -> None:
    s = run(
        "spark_erosion", current=10, T_melt=[1500, "C"], area=[4, "cm2"], depth=mm(5), wear_ratio=5
    )
    assert (
        s["removal_rate"] * 6e10 == NEAR(4e5 / 1500**1.23)
        and s["time"] == NEAR(2e-6 / s["removal_rate"])
        and s["electrode_worn"] == NEAR(4e-7)
        and s["current_density"] == NEAR(25000)
    )
    w = run(
        "spark_erosion",
        kind="wire",
        wire_d=mm(0.25),
        t=mm(40),
        area_speed=2e-6,
        length=mm(300),
        wire_speed=0.15,
        spark_gap=mm(0.03),
    )
    assert (
        w["feed"] == NEAR(5e-5)
        and w["time"] == NEAR(6000)
        and w["offset"] == NEAR(0.155e-3)
        and w["wire_used"] == NEAR(900)
        and "m2/s"
        in bad("spark_erosion", kind="wire", wire_d=mm(0.25), t=mm(40), area_speed=200, length=1)
    )
    assert "10 A/cm2" in str(
        full("spark_erosion", current=100, T_melt=[1500, "C"], area=[4, "cm2"], depth=mm(5))[
            "warnings"
        ]
    )
    r = run(
        "rolling_force",
        width=0.5,
        h1=mm(4),
        h2=mm(3),
        R=0.2,
        flow_stress=MPa(300),
        mu=0.1,
        n=rpm(60),
        efficiency=1,
    )
    arc = math.sqrt(0.2 * 1e-3 - 0.25e-6)
    f = 0.5 * arc * 1.155 * 300e6 * (1 + 0.1 * arc / 7e-3)
    assert (
        r["force"] == NEAR(f)
        and r["torque"] == NEAR(f * arc)
        and r["power"] == NEAR(f * arc * 2 * math.pi)
        and r["draft_most"] == NEAR(2e-3)
        and r["ok"]
        and r["passes_least"] == 1
        and r["strip_speed"] == NEAR(0.4 * math.pi)
    )
    # the arc is the true chord height of the roll
    assert 0.2 - math.sqrt(0.04 - arc**2) == NEAR(0.5e-3, rel=1e-2)
    many = run(
        "rolling_force",
        width=0.5,
        h1=mm(10),
        h2=mm(2),
        R=0.2,
        flow_stress=MPa(300),
        mu=0.1,
        passes=4,
    )
    assert (
        [x["reduction"] for x in many["passes"]] == NEAR([1 - 0.2**0.25] * 4)
        and not many["ok"]
        and many["passes"][-1]["h"] == NEAR(2e-3)
    )
    least = many["passes_least"]
    assert (
        run(
            "rolling_force",
            width=0.5,
            h1=mm(10),
            h2=mm(2),
            R=0.2,
            flow_stress=MPa(300),
            mu=0.1,
            passes=least,
        )["ok"]
        and not run(
            "rolling_force",
            width=0.5,
            h1=mm(10),
            h2=mm(2),
            R=0.2,
            flow_stress=MPa(300),
            mu=0.1,
            passes=least - 1,
        )["ok"]
    )


def test_torque_converter() -> None:
    curve = [[0, 2.2, 150], [0.5, 1.6, 155], [0.85, 1, 180], [0.97, 1, 350]]
    flat = run("torque_converter", curve=curve, T_engine=225)
    assert (
        flat["stall_speed"] == NEAR(150 * 15 * math.pi / 30)
        and flat["T_stall"] == NEAR(495)
        and flat["coupling_point"] == 0.85
    )
    for row in flat["points"]:
        given = row["T_engine"] * row["engine_speed"]
        assert given == NEAR(row["T_output"] * row["output_speed"] + row["heat"]) and row[
            "efficiency"
        ] * given == NEAR(row["T_output"] * row["output_speed"], abs=1e-9)
    r = run(
        "torque_converter",
        curve=curve,
        engine=[[rpm(800), 150], [rpm(2500), 260], [rpm(5500), 220]],
        output_speed=rpm(1500),
        lockup="yes",
    )
    k = np.interp(r["speed_ratio"], [0, 0.5, 0.85, 0.97], [150, 155, 180, 350])
    n = r["engine_speed"] * 30 / math.pi
    assert (
        n * r["speed_ratio"] == NEAR(1500)
        and (n / k) ** 2 == NEAR(np.interp(n, [800, 2500, 5500], [150, 260, 220]))
        and r["T_locked"] == NEAR(np.interp(1500, [800, 2500], [150, 260]))
    )
    for q, word in (
        (dict(curve=[[0.1, 2, 150], [0.5, 1, 150]]), "from 0 growing"),
        (dict(curve=curve, output_speed=rpm(9000)), "beyond the last row"),
        (
            dict(
                curve=[[0, 2, 15000], [0.9, 1, 15000]], engine=[[rpm(800), 150], [rpm(1500), 150]]
            ),
            "never meets",
        ),
    ):
        assert word in bad(
            "torque_converter", **({"T_engine": 225} if "engine" not in q else {}), **q
        ), q


def test_bucket_conveyor() -> None:
    b = run(
        "bucket_conveyor",
        kind="bucket",
        rho=750,
        height=20,
        speed=1.8,
        bucket_volume=[3, "L"],
        bucket_pitch=0.25,
        flow=10,
        head_d=0.6,
        chain_mass=5,
        efficiency=0.8,
    )
    assert (
        b["flow_most"] == NEAR(0.003 * 0.75 / 0.25 * 1.8 * 750)
        and b["power"] == NEAR(10 * G * 20 * 1.2 / 0.8)
        and b["centrifugal"] == NEAR(1.8**2 / 0.3 / G)
        and b["discharge"] == "by throwing"
        and b["pull_on_top"] == NEAR((10 / 1.8 * 1.2 + 5) * G * 20)
    )
    d = run(
        "bucket_conveyor",
        kind="drag",
        rho=750,
        speed=0.3,
        width=0.3,
        depth=0.2,
        length=15,
        slope_deg=10,
        chain_mass=10,
    )
    flow = 0.06 * 0.65 * 0.3 * 750
    load, a = flow / 0.3, math.radians(10)
    resist = (load * (math.sin(a) + 0.45 * math.cos(a)) + 20 * 0.25 * math.cos(a)) * G * 15
    assert (
        d["flow"] == NEAR(flow)
        and d["power"] == NEAR(resist * 0.3 / 0.85)
        and d["pull_on_top"] == NEAR(resist + 10 * G * 15 * math.sin(a))
    )
    assert (
        not run(
            "bucket_conveyor",
            kind="drag",
            rho=750,
            speed=0.3,
            width=0.3,
            depth=0.2,
            length=15,
            flow=20,
        )["ok"]
        and "does not count" in bad("bucket_conveyor", kind="drag", rho=1, speed=1, height=1)
        and "slide back"
        in bad(
            "bucket_conveyor", kind="drag", rho=1, speed=1, width=1, depth=1, length=1, slope_deg=50
        )
    )


def test_smoke_and_escape() -> None:
    s = run("smoke_layer", Q=[2, "MW"], clear_height=4, height=7, area=400, extraction=20)
    m = 0.071 * 1400 ** (1 / 3) * 4 ** (5 / 3) + 0.0018 * 1400
    rise = 1400 / (m * 1.005)
    hot = 293.15 + rise
    assert (
        s["smoke_mass"] == NEAR(m)
        and s["T_smoke"] == NEAR(20 + rise)
        and s["smoke_volume"] == NEAR(m * hot / 353)
        and s["flame_height"] == NEAR(0.166 * 1400**0.4)
        and s["ok"]
    )
    # the vent: Bernoulli through two equal openings with the lift of 3 m of hot gas
    cold, warm = 353 / 293.15, 353 / hot
    speed2 = 2 * (cold - warm) * G * 3
    area = m / 0.6 * math.sqrt((1 / cold + 1 / warm) / speed2)
    assert s["vent_area"] == NEAR(area, rel=1e-6)
    from scipy.integrate import solve_ivp

    low = solve_ivp(
        lambda t, z: -(0.071 * 1400 ** (1 / 3) * z ** (5 / 3) / cold + 2000 / 355) / 400,
        (0, 300),
        [7],
        max_step=0.5,
        dense_output=True,
    )
    assert low.sol(s["time_to_fill"])[0] == NEAR(4, abs=0.02)
    slow = run("smoke_layer", Q=[2, "MW"], clear_height=4, height=7, area=400, growth=0.012)
    assert slow["time_to_fill"] > 2 * s["time_to_fill"] and run(
        "smoke_layer", Q=[5, "MW"], clear_height=2
    )["smoke_mass"] == NEAR(0.032 * 3500**0.6 * 2)
    e = run(
        "escape_time",
        people=200,
        exits=[1.2, 0.9, 0.9],
        distance=30,
        stairs_height=3,
        time_available=600,
    )
    walk = 25 + 3 / math.sin(math.radians(32)) / 0.7
    assert (
        e["walk"] == NEAR(walk)
        and e["through_the_doors"] == NEAR(200 / (1.3 * 2.1))
        and e["total"] == NEAR(180 + 200 / 2.73)
        and e["total_one_exit_lost"] == NEAR(180 + 200 / (1.3 * 1.2))
        and e["ok"]
    )
    assert (
        "Only one exit" in str(full("escape_time", people=20, exits=[1], distance=3)["warnings"])
        and not run("escape_time", people=20, exits=[1], distance=3, time_available=200)["ok"]
        and "not an exit" in bad("escape_time", people=1, exits=[0.5], distance=1)
    )


def test_lubrication_and_anodes() -> None:
    points = [
        dict(kind="slide", length=0.4, width=0.05, count=4),
        dict(kind="rolling", d=mm(40), rows=2, count=3),
        dict(kind="plain", d=mm(30), length=mm(40)),
        dict(kind="screw", d=mm(32), length=0.5),
        dict(kind="gear", d=mm(100), width=mm(30)),
    ]
    r = run(
        "lubrication_system",
        points=points,
        interval=1200,
        reservoir=[2, "L"],
        pump_stroke=[1, "cm3"],
        line_d=mm(4),
        line_length=10,
        viscosity=0.1,
    )
    hour = 4 * 0.02 * 2.5e-5 + 3 * 80e-9 + math.pi * (0.0012 + 0.016 / 3 + 0.003) * 2.5e-5
    assert (
        r["use_an_hour"] == NEAR(hour)
        and r["pulse"] == NEAR(hour / 3)
        and r["lasts"] == NEAR(2e-3 / hour * 3600)
        and r["outlets"] == 10
        and r["ok"]
        and r["line_loss"] == NEAR(128 * 0.1 * 10 * hour / 30 / (math.pi * 256e-12))
    )
    assert not run("lubrication_system", points=points, interval=7200, pump_stroke=[1, "cm3"])[
        "ok"
    ] and "Give interval" in bad("lubrication_system", points=points, pump_stroke=1)
    c = run(
        "cathodic_protection",
        area=50,
        current_density=0.1,
        bare_share=0.1,
        life=[10, "year"],
        anode="zinc",
        anode_mass=5,
        anode_length=0.4,
        resistivity=0.25,
    )
    assert (
        c["current"] == NEAR(0.5)
        and c["mass"] == NEAR(0.5 * 87660 / (780 * 0.85))
        and c["anodes"] == 14
        and c["mass_mounted"] == 70
    )
    radius = math.sqrt(5 / 7130 / (math.pi * 0.4))
    assert c["resistance"] == NEAR(0.25 / (0.8 * math.pi) * (math.log(1.6 / radius) - 1)) and c[
        "current_of_an_anode"
    ] == NEAR(0.25 / c["resistance"])
    poor = run(
        "cathodic_protection",
        area=50,
        current_density=0.1,
        bare_share=0.1,
        life=[1, "year"],
        anode="magnesium",
        anode_mass=5,
        anode_length=0.4,
        resistivity=50,
    )
    assert (
        poor["anodes"] == math.ceil(0.5 / poor["current_of_an_anode"]) > math.ceil(poor["mass"] / 5)
    )


def _shell(r: float, t: float, p: float, left: Any) -> tuple[float, float]:
    """Edge moment and shear of a long shell by solving the beam on elastic ground: D w4 + E t w / r^2 = p (1 - nu / 2)."""
    e = 210e9
    d, k = e * t**3 / 12 / 0.91, e * t / r**2
    long = 6 * math.sqrt(r * t) * 1.5
    x = np.linspace(0, long, 400)
    free = p * 0.85 / k
    sol = solve_bvp(
        lambda x, y: np.vstack([y[1], y[2], y[3], (p * 0.85 - k * y[0]) / d]),
        lambda a, b: np.array([*left(a, d), b[0] - free, b[1]]),
        x,
        np.vstack([np.full(400, free), np.zeros((3, 400))]),
        tol=1e-8,
        max_nodes=50000,
    )
    return float(d * sol.y[2, 0]), float(d * sol.y[3, 0])


def test_shell_edge_against_the_equation() -> None:
    r, t, p = 0.5, 8e-3, 1e6
    a = {"r": r, "t": t, "p": p}
    fixed = run("shell_edge", head="fixed", **a)
    m, v = _shell(r, t, p, lambda y, d: (y[0], y[1]))
    assert (
        fixed["moment_edge"] == NEAR(abs(m), rel=1e-4)
        and fixed["shear_edge"] == NEAR(abs(v), rel=1e-4)
        and fixed["bending"] == NEAR(6 * abs(m) / t**2, rel=1e-4)
        and fixed["where"] == 0
    )
    beta = (3 * 0.91) ** 0.25 / math.sqrt(r * t)
    assert (
        fixed["moment_edge"] == NEAR(p * 0.85 / (2 * beta**2))
        and fixed["axial_most"] == NEAR(p * r / 2 / t + fixed["bending"])
        and fixed["hoop_far"] == NEAR(62.5e6)
    )
    ball = run("shell_edge", head="hemisphere", **a)
    # Timoshenko: with a hemisphere V = p / (8 beta) and the bending is largest at beta x = pi / 4
    assert (
        ball["shear_edge"] == NEAR(p / (8 * beta))
        and ball["where"] == NEAR(math.pi / 4 / beta, rel=2e-3)
        and ball["moment_most"]
        == NEAR(p / (8 * beta**2) * math.exp(-math.pi / 4) * math.sin(math.pi / 4), rel=1e-4)
    )
    h = 0.03
    plate = 210e9 * h**3 / 12 / 0.91
    flat = run("shell_edge", head="flat_plate", head_t=h, **a)
    # w = 0 and the turn of the shell is that of the plate under p and under the moment
    m, v = _shell(
        r,
        t,
        p,
        lambda y, d: (y[0], y[1] + p * r**3 / (8 * plate * 1.3) - r / (plate * 1.3) * d * y[2]),
    )
    assert flat["moment_edge"] == NEAR(abs(m), rel=1e-3) and flat["shear_edge"] == NEAR(
        abs(v), rel=1e-3
    )
    assert run("shell_edge", head="flat_plate", head_t=2.0, **a)["moment_edge"] == NEAR(
        fixed["moment_edge"], rel=1e-3
    )
    tank = run("shell_edge", r=5, t=mm(10), head="tank_bottom", wall_height=6)
    b = (3 * 0.91) ** 0.25 / math.sqrt(0.05)
    # Timoshenko, foot of a tank: M = (1 - 1 / (beta d)) gamma a d h / sqrt(12 (1 - nu^2))
    assert (
        tank["moment_edge"]
        == NEAR((1 - 1 / (b * 6)) * 1000 * G * 5 * 6 * 0.01 / math.sqrt(12 * 0.91))
        and tank["axial_far"] == 0
    )
    assert (
        not run("shell_edge", head="fixed", **{**a, "yield": MPa(80)})["ok"]
        and "pressure_vessel" in bad("shell_edge", r=0.05, t=0.01, p=1)
        and "finite element" in bad("shell_edge", r=5, t=0.01, head="tank_bottom", wall_height=0.3)
    )


def test_heat_plate() -> None:
    # one direction: wall with air on one side
    r = run(
        "heat_plate",
        width=0.1,
        height=0.05,
        k=50,
        left={"T": 100},
        right={"h": 250, "T": 20},
        points=[[0.05, 0.02]],
        depth=2,
    )
    flow = 80 / (0.1 / 50 + 1 / 250)
    assert (
        r["heat_in"]["left"] == NEAR(flow * 0.1)
        and r["heat_in"]["right"] == NEAR(-flow * 0.1)
        and r["T_points"][0] == NEAR(100 - flow * 0.05 / 50, rel=1e-6)
    )
    # square with three cold sides and one hot: the centre is at a quarter, and the series of Fourier elsewhere
    s = run(
        "heat_plate",
        width=1,
        height=1,
        k=1,
        left={"T": 0},
        right={"T": 0},
        bottom={"T": 0},
        top={"T": 100},
        points=[[0.5, 0.5], [0.25, 0.75]],
        cells=80,
    )
    series = sum(
        400
        / (n * math.pi)
        * math.sin(n * math.pi * 0.25)
        * math.sinh(n * math.pi * 0.75)
        / math.sinh(n * math.pi)
        for n in range(1, 60, 2)
    )
    assert s["T_points"] == NEAR([25, series], rel=2e-3)
    # heat made inside, all four sides held: Poisson on a square, 0.0737 q a^2 / k at the centre
    q = run(
        "heat_plate",
        width=0.2,
        height=0.2,
        k=10,
        left={"T": 0},
        right={"T": 0},
        bottom={"T": 0},
        top={"T": 0},
        q_volume=1e5,
        cells=81,
    )
    assert (
        q["T_max"] == NEAR(0.07367 * 1e5 * 0.04 / 10, rel=1e-3)
        and sum(q["heat_in"].values()) == NEAR(-1e5 * 0.04)
        and q["hottest_at"] == NEAR([0.1, 0.1])
    )
    flux = run("heat_plate", width=0.1, height=0.1, k=5, left={"q": 1000}, right={"T": 30})
    assert flux["heat_in"]["left"] == NEAR(100) and flux["T_max"] == NEAR(
        30 + 1000 * 0.1 / 5, rel=0.02
    )
    # square channel: shape factor of a square pipe 2 in 1, 2 pi / (0.93 ln 2 ... ) measured between two grids
    hole = dict(
        width=0.2,
        height=0.2,
        k=1,
        left={"T": 0},
        right={"T": 0},
        bottom={"T": 0},
        top={"T": 0},
        hole={"x": 0.05, "y": 0.05, "width": 0.1, "height": 0.1, "T": 100},
    )
    fine = run("heat_plate", cells=120, **hole)
    assert (
        fine["heat_from_hole"] / 100 == NEAR(2 * math.pi / (0.785 * math.log(2)), rel=0.13)
        and fine["heat_from_hole"]
        == NEAR(run("heat_plate", cells=60, **hole)["heat_from_hole"], rel=0.02)
        and fine["heat_from_hole"] == NEAR(-sum(fine["heat_in"].values()))
    )
    for p, word in (
        (dict(left={"q": 1}), "nowhere to go"),
        (dict(left={"x": 1}), "insulated"),
        (dict(left={"T": 1}, hole={"x": 1}), "lower left corner"),
        (dict(left={"T": 1}, cells=500), "8 to 150"),
        (dict(left={"T": 1}, points=[[5, 0]]), "inside the plate"),
        (
            dict(left={"T": 1}, hole={"x": 5, "y": 5, "width": 1, "height": 1, "T": 1}),
            "outside the plate",
        ),
    ):
        assert word in bad("heat_plate", width=0.1, height=0.1, k=1, **p), p


# ------------------------------------------------------------------ smaller results


def said(op: str, **p: Any) -> str:
    r = full(op, **p)
    return r["formatted"] + " ".join(r["warnings"])


def test_parts_smaller_results() -> None:
    g = dict(kind="leaf", E=200e9, b=mm(20), t=mm(0.5), length=mm(50), angle_deg=2)
    exact = run("flexure", **g)["stress"]
    assert (
        run("flexure", stress_allowed=exact, **g)["ok"]
        and not run("flexure", stress_allowed=exact * 0.999, **g)["ok"]
    )
    assert "about 1.5 d" in said(
        "bonded_hub", d=mm(20), length=mm(31), shear=MPa(20)
    ) and "about 1.5 d" not in said("bonded_hub", d=mm(20), length=mm(30), shear=MPa(20))
    f = dict(T=50, roller_d=mm(6), roller_length=mm(15), ring_d=mm(60))
    assert run("freewheel", rollers=28, **f)["friction_needed"] == NEAR(
        math.tan(math.radians(3))
    ) and "no room" in bad("freewheel", rollers=29, **f)
    assert "above its yield" in bad(
        "locking_assembly",
        d=mm(40),
        D=mm(80),
        length=mm(25),
        p_shaft=MPa(200),
        hub_yield=MPa(150),
        hub_factor=1.6,
    ) and run(
        "locking_assembly",
        d=mm(40),
        D=mm(80),
        length=mm(25),
        p_shaft=MPa(200),
        hub_yield=MPa(150),
        hub_factor=1.4,
    )
    assert (
        run("ball_transfer", mass=10, length=0.6, width=0.3, pitch=0.1)["balls_under_load"] == 18
        and "1.5 m/s" in said("ball_transfer", mass=10, length=0.6, width=0.3, speed=2)
        and "1.5 m/s" not in said("ball_transfer", mass=10, length=0.6, width=0.3, speed=1)
    )
    b = dict(d=mm(50), D=mm(90), B=mm(20))
    assert (
        "30,000 h" in said("bearing_grease", n=rpm(300), **b)
        and "30,000 h" not in said("bearing_grease", n=rpm(1500), **b)
        and "Above 110 C" in said("bearing_grease", n=rpm(1500), T=[120, "C"], **b)
        and "Above 110 C" not in said("bearing_grease", n=rpm(1500), T=110, **b)
    )
    c = dict(d=mm(50), D=mm(90), clearance_min=[20, "um"], clearance_max=[40, "um"])
    both = run("bearing_clearance", housing_over_min=[4, "um"], housing_over_max=[8, "um"], **c)
    assert (
        both["working_max"] == NEAR(40e-6 - 4e-6 * 90 / 92 * 8 / 9)
        and "runs in preload" not in said("bearing_clearance", **c)
        and "runs in preload" in said("bearing_clearance", shaft_over_max=[40, "um"], **c)
    )


def test_mechanisms_smaller_results() -> None:
    assert "pointed there" in said(
        "involute_function",
        base_d=mm(37.588),
        at_d=mm(52),
        thickness_d=mm(40),
        tooth_thickness=mm(math.pi),
    ) and "thick there" in said(
        "involute_function",
        base_d=mm(37.588),
        at_d=mm(44),
        thickness_d=mm(40),
        tooth_thickness=mm(math.pi),
    )
    texts = [said("gear_accuracy", m=mm(3), z=30, b=mm(30), grade=g) for g in (10, 8, 9, 6)]
    assert (
        "cast or moulded" in texts[0]
        and "usually hobbed." in texts[1]
        and "usually hobbed." in texts[2]
        and "ground" in texts[3]
        and run("gear_accuracy", m=mm(3), z=30, b=mm(30), grade=6)["d"] == NEAR(0.09)
    )
    s = dict(z1=11, z2=41, T=200, d_mean=mm(50))
    assert (
        "pulled towards" in said("spiral_bevel", pinion_hand="right", **s)
        and "pulled towards" not in said("spiral_bevel", **s)
        and run("spiral_bevel", n1=[100, "rad/s"], **s)["v"] == NEAR(2.5)
    )
    assert (
        run("gear_differential", T=1, lock=0.5)["bias"] == NEAR(3)
        and "wheel in the air"
        in said("gear_differential", T=1, grip_left=0, grip_right=5, wheel_r=1)
        and "wheel in the air"
        not in said("gear_differential", T=1, grip_left=1, grip_right=5, wheel_r=1)
    )
    assert "fewer than those" in bad(
        "intermittent_gear", teeth_full=12, z2=30, teeth_cut=4, sectors=3
    ) and run("intermittent_gear", teeth_full=13, z2=30, teeth_cut=4, sectors=3)
    p = dict(profile="PJ", P=2000, n1=rpm(3000), d1=mm(60), d2=mm(120), C=mm(300), rib_force=40)
    need_ribs = run("ribbed_belt", **p)["ribs_needed"]
    assert (
        "too few" not in said("ribbed_belt", ribs=need_ribs, **p)
        and "too few" in said("ribbed_belt", ribs=need_ribs - 1, **p)
        and "TOO SMALL" in said("ribbed_belt", **{**p, "profile": "PL"})
        and "TOO SMALL" not in said("ribbed_belt", **p)
    )
    light, heavy = (
        run("ribbed_belt", ribs=9, **p),
        run("ribbed_belt", ribs=9, mass_per_rib=0.01, **p),
    )
    assert heavy["tension_still"] - light["tension_still"] == NEAR(9 * 0.01 * light["v"] ** 2)
    assert "60 degrees" in said(
        "belt_path", pulleys=[[0, 0, 60], [200, 0, 60], [100, 20, 40, "outside"]]
    ) and "60 degrees" not in said("belt_path", pulleys=[[0, 0, 60], [200, 0, 60]])
    assert run("link_chain", d=mm(10), pockets=6)["ripple"] == NEAR(
        1 - math.cos(math.pi / 12)
    ) and run("toggle_linkage", a=mm(100), b=mm(140), angle_deg=6, F=500, arms=2)[
        "thrust_on_an_arm"
    ] == NEAR(
        run("toggle_linkage", a=mm(100), b=mm(140), angle_deg=6, F=500)["thrust_on_an_arm"] / 2
    )
    e = run("earth_data", latitude_deg=0, altitude=10000)
    # at the equator: attraction of the ellipsoid less the turning, both followed upwards
    gm, a, j2, w = 3.986004418e14, 6378137.0, 1.08262982e-3, 7.292115e-5
    r = a + 10000
    assert (
        e["g"]
        == NEAR(gm / r**2 * (1 + 1.5 * j2 * (a / r) ** 2 + 15 / 8 * 2.37e-6) - w * w * r, rel=2e-6)
        and e["radius_mean"] == NEAR(6371008.77)
        and e["speed_of_the_ground"] == NEAR(w * r)
    )
    assert "20 km" in said("earth_data", altitude=30000) and "20 km" not in said(
        "earth_data", altitude=20000
    )


def test_processes_smaller_results() -> None:
    b = run(
        "brazing",
        t=mm(2),
        width=mm(30),
        braze_strength=MPa(60),
        sheet_strength=MPa(200),
        overlap=mm(4),
        tension=0.5,
        rho=8000,
    )
    assert (
        b["efficiency"] == NEAR(60 * 4 / (200 * 2))
        and b["rise"] == NEAR(2 * 0.5 * math.cos(math.radians(20)) / (8000 * G * 1e-4))
        and "4 to 5 times"
        in said("brazing", t=mm(1), width=1, braze_strength=1, F=1, overlap=mm(5.1))
        and "4 to 5 times"
        not in said("brazing", t=mm(1), width=1, braze_strength=1, F=1, overlap=mm(5))
    )
    j = run("water_jet", p=MPa(300), orifice_d=mm(0.3), Cd=0.7)
    assert j["flow"] == NEAR(0.7 * math.pi * 0.15e-3**2 * j["v"])
    two = run(
        "water_jet",
        p=MPa(300),
        orifice_d=mm(0.3),
        t=mm(10),
        abrasive=[300, "g/min"],
        nozzle_d=mm(0.8),
        material="aluminium",
        quality=2,
    )
    assert two["cutting_speed"] * 6e4 == NEAR(
        (213 * 300**1.594 * 0.3**1.374 * 300**0.343 / (788 * 2 * 10 * 0.8**0.618)) ** 1.15
    )
    assert run("spark_erosion", kind="wire", wire_d=mm(0.25), t=mm(40), area_speed=2e-6, length=1)[
        "inner_radius_least"
    ] == NEAR(0.15e-3)
    c = run(
        "torque_converter",
        curve=[[0, 2.2, 150], [0.8, 1.2, 170], [0.97, 1, 350]],
        T_engine=200,
        output_speed=rpm(1200),
    )
    given = 200 * c["engine_speed"]
    assert (
        c["efficiency"] * given == NEAR(c["T_output"] * 1200 * math.pi / 30)
        and c["heat"] == NEAR(given * (1 - c["efficiency"]))
        and c["T_output"] == NEAR(200 * np.interp(c["speed_ratio"], [0, 0.8, 0.97], [2.2, 1.2, 1]))
    )
    d = dict(kind="drag", rho=750, speed=0.3, width=0.3, depth=0.2, length=15)
    most = run("bucket_conveyor", **d)["flow_most"]
    assert run("bucket_conveyor", flow=most, **d)["ok"]
    from scipy.integrate import solve_ivp

    f = run("smoke_layer", Q=[1, "MW"], clear_height=4, height=7, area=400, growth=0.05)
    heat = lambda t: min(1000.0, 0.05 * t * t)  # noqa: E731
    low = solve_ivp(
        lambda t, z: (
            -(0.071 * (0.7 * heat(t)) ** (1 / 3) * z ** (5 / 3) / (353 / 293.15) + heat(t) / 355)
            / 400
        ),
        (0, 400),
        [7],
        max_step=0.5,
        dense_output=True,
    )
    assert low.sol(f["time_to_fill"])[0] == NEAR(4, abs=0.02)
    beta = (3 * 0.91) ** 0.25 / math.sqrt(0.05)
    tank = run("shell_edge", r=5, t=mm(10), head="tank_bottom", wall_height=6)
    assert (
        tank["decay_length"] == NEAR(1 / beta)
        and tank["distance_to_forget"] == NEAR(math.pi / beta)
        and tank["shear_edge"] == NEAR(1000 * G * (6 / beta - 1 / (2 * beta**2)))
    )
    h = run(
        "heat_plate",
        width=0.2,
        height=0.2,
        k=1,
        left={"T": 0},
        right={"T": 0},
        bottom={"T": 0},
        top={"T": 0},
        hole={"x": 0.05, "y": 0.05, "width": 0.1, "height": 0.1, "T": 100},
        q_volume=1000,
        depth=0.5,
    )
    none = run(
        "heat_plate",
        width=0.2,
        height=0.2,
        k=1,
        left={"T": 0},
        right={"T": 0},
        bottom={"T": 0},
        top={"T": 0},
        hole={"x": 0.05, "y": 0.05, "width": 0.1, "height": 0.1, "T": 100},
        depth=0.5,
    )
    made = 1000 * (0.04 - 0.01) * 0.5
    assert (
        h["heat_from_hole"] + made == NEAR(-sum(h["heat_in"].values()))
        and h["heat_from_hole"] < none["heat_from_hole"]
    )
    a = dict(area=10, current_density=0.1, bare_share=1, life=[1, "year"], anode="zinc", use=1)
    mass = run("cathodic_protection", **a)["mass"]
    assert run("cathodic_protection", anode_mass=mass / 4, **a)["anodes"] == 4
    r = dict(h1=mm(4), h2=mm(2), R=0.2, flow_stress=MPa(300), mu=0.2)
    assert (
        "narrow bar" in said("rolling_force", width=mm(14), **r)
        and "narrow bar" not in said("rolling_force", width=mm(16), **r)
        and run("rolling_force", width=0.1, n=rpm(60), efficiency=0.5, **r)["power"]
        == NEAR(2 * run("rolling_force", width=0.1, n=rpm(60), efficiency=1, **r)["power"])
    )
