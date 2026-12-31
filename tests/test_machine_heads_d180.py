"""Machines with exchangeable heads, whole-engine checks, coils, frame vibration (D180): exact cases and hand calculations."""

from __future__ import annotations

import json
import math
import re
from typing import Any

import numpy as np
import pytest

from tests.conftest import ROOT, call, ok

EXAMPLES = json.loads((ROOT / "tests/examples_v045.json").read_text(encoding="utf-8"))
STEEL = 205e9


def run(op: str, **p: Any) -> dict[str, Any]:
    return ok("eng_calc", operation=op, params=p)


def refused(op: str, match: str, **p: Any) -> None:
    r = call("eng_calc", operation=op, params=p)
    assert not r["ok"] and re.search(match, r["error"]["message"]), r


def warned(op: str, match: str, **p: Any) -> bool:
    r = call("eng_calc", operation=op, params=p)
    assert r["ok"], r
    return any(re.search(match, w) for w in r["warnings"])


def near(x: float, rel: float = 1e-9) -> Any:
    return pytest.approx(x, rel=rel, abs=0)


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples_answer(op: str) -> None:
    for params in EXAMPLES[op]:
        r = call("eng_calc", operation=op, params=params)
        assert r["ok"] and r["formula_used"] and r["formatted"] and r["warnings"], r


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_every_result_with_a_dimension_has_its_unit(op: str) -> None:
    free = {
        *(
            "ok",
            "Re",
            "Re_critical",
            "Dean",
            "Pr",
            "Nu",
            "regime",
            "friction_factor",
            "friction_ratio",
            "effectiveness",
        ),
        *(
            "turns",
            "share_of_free_flow",
            "length_over_diameter",
            "rod_ratio",
            "compression_ratio",
            "faults",
        ),
        *("knock_integral", "knocks", "octane_needed", "shapes"),
    }
    for params in EXAMPLES[op]:
        r = call("eng_calc", operation=op, params=params)
        assert set(r["result"]) - free <= set(r["units"]), (
            op,
            set(r["result"]) - free - set(r["units"]),
        )


# ---------------------------------------------------------------- round shafts


def test_shaft_with_one_load_in_the_middle_is_the_textbook_beam() -> None:
    i = math.pi * 0.014**4 / 64
    r = run("shaft_guide", force=100, span=0.39, d=0.014, bushings_per_shaft=1)
    assert r["shaft_force"] == near(50)
    assert r["deflection"] == near(50 * 0.39**3 / (48 * STEEL * i)) == near(r["deflection_middle"])
    assert r["bending_stress"] == near(50 * 0.39 / 4 * 32 / (math.pi * 0.014**3))
    assert r["bushing_tilt_deg"] == 0
    assert r["stiffness"] == near(100 / r["deflection"])
    w = 7850 * math.pi / 4 * 0.014**2 * 9.80665
    assert r["own_weight_deflection"] == near(5 * w * 0.39**4 / (384 * STEEL * i))
    c = run("shaft_guide", force=100, span=0.39, d=0.014, bushings_per_shaft=1, ends="clamped")
    assert c["deflection"] == near(r["deflection"] / 4)
    assert c["bending_stress"] == near(r["bending_stress"] / 2)
    assert c["own_weight_deflection"] == near(r["own_weight_deflection"] / 5)


@pytest.mark.parametrize("ends", ["supported", "clamped"])
def test_shaft_with_two_bushings_against_a_numerical_beam(ends: str) -> None:
    span, gap, d, force = 0.5, 0.08, 0.016, 60.0
    ei = STEEL * math.pi * d**4 / 64
    n = 2000
    x = np.linspace(0, span, n + 1)
    a = (span - gap) / 2
    m = np.where(x < a, x, np.where(x > span - a, span - x, a)) * force / 4
    if ends == "clamped":
        m = m - np.trapezoid(m, x) / span
    slope = np.concatenate([[0], np.cumsum((m[1:] + m[:-1]) / 2 * np.diff(x))]) / ei
    y = np.concatenate([[0], np.cumsum((slope[1:] + slope[:-1]) / 2 * np.diff(x))])
    y = y - y[-1] * x / span
    tilt = np.interp(a, x, slope) - (np.trapezoid(slope, x) / span)
    r = run("shaft_guide", force=force, span=span, d=d, bushing_spacing=gap, ends=ends)
    assert r["deflection"] == near(abs(np.interp(a, x, y)), 1e-5)
    assert r["deflection_middle"] == near(abs(y[n // 2]), 1e-5)
    assert math.radians(r["bushing_tilt_deg"]) == near(abs(tilt), 1e-4)
    assert r["bending_stress"] == near(np.abs(m).max() * 32 / (math.pi * d**3), 1e-6)


def test_shaft_life_offset_and_limits() -> None:
    base = {"force": 100, "span": 0.4, "d": 0.014, "shaft_spacing": 0.1}
    r = run("shaft_guide", **base, offset=0.02, C=800, load_factor=1.5, reference_km=100)
    assert r["shaft_force"] == near(100 * (0.5 + 0.2))
    assert r["bushing_force"] == near(35)
    assert r["life_km"] == near((0.81 * 800 / (1.5 * 35)) ** 3 * 100)
    one = run("shaft_guide", force=100, span=0.4, d=0.014, bushings_per_shaft=1, C=800)
    assert one["life_km"] == near((800 / (1.2 * 50)) ** 3 * 50)
    four = run("shaft_guide", force=100, span=0.4, d=0.014, bushings_per_shaft=4, C=800)
    assert four["life_km"] == near((0.66 * 800 / (1.2 * 12.5)) ** 3 * 50)
    short = run("shaft_guide", force=100, span=0.4, d=0.014, limit=[0.01, "mm"])
    assert not short["ok"]
    again = run("shaft_guide", force=100, span=0.4, d=short["d_needed"], limit=[0.01, "mm"])
    assert again["ok"] or again["deflection"] == near(1e-5, 1e-6)
    assert run("shaft_guide", force=100, span=0.4, d=0.014, C=800, distance=1e6)["ok"]
    assert not run("shaft_guide", force=100, span=0.4, d=0.014, C=800, distance=1e9)["ok"]
    thin = {"force": 100, "span": 0.4, "d": 0.005, "bushing_spacing": 0.1}
    assert warned("shaft_guide", "edges", **thin) and not run("shaft_guide", **thin)["ok"]
    assert run("shaft_guide", **thin, tilt_limit_deg=3)["ok"]
    assert warned("shaft_guide", "50 km", **base, C=800) and not warned(
        "shaft_guide", "50 km", **base, C=800, reference_km=100
    )
    refused("shaft_guide", "shorter than the span", force=1, span=0.4, d=0.01, bushing_spacing=0.4)
    refused(
        "shaft_guide",
        "One bushing",
        force=1,
        span=0.4,
        d=0.01,
        bushing_spacing=0.1,
        bushings_per_shaft=1,
    )
    refused("shaft_guide", "2 shafts", force=1, span=0.4, d=0.01, offset=0.1, shafts=3)
    refused("shaft_guide", '"mm"', force=1, span=390, d=14)


# ---------------------------------------------------------------- kinematic coupling


def test_coupling_by_hand() -> None:
    r = run(
        "kinematic_coupling",
        ball_d=0.01,
        radius=0.04,
        preload=300,
        force=30,
        arm=0.05,
        pull=10,
        torque=1.2,
    )
    side = 20 + 1.2 / 0.12
    tilt = 2 * 30 * 0.05 / 0.12
    assert r["preload_needed"] == near(3 * (side + tilt) + 10)
    load = (100 + tilt + side) / math.sqrt(2)
    assert r["contact_force_max"] == near(load)
    star = STEEL / (2 * (1 - 0.29**2))
    a = (3 * load * 0.005 / (4 * star)) ** (1 / 3)
    assert r["contact_radius"] == near(a)
    assert r["contact_pressure"] == near(1.5 * load / (math.pi * a * a))
    assert r["contact_pressure_allowed"] == near(2.4e9)
    rest = 100 / math.sqrt(2)
    sink = (9 * rest**2 / (16 * 0.005 * star**2)) ** (1 / 3)
    assert r["stiffness"] == near(3 * 1.5 * rest / sink)
    same = run(
        "kinematic_coupling",
        ball_d=r["ball_d_min"],
        radius=0.04,
        preload=300,
        force=30,
        arm=0.05,
        pull=10,
        torque=1.2,
    )
    assert same["contact_pressure"] == near(same["contact_pressure_allowed"], 1e-6)


def test_coupling_lifts_and_marks() -> None:
    load = {"ball_d": 0.012, "radius": 0.035, "force": 30, "arm": 0.06, "pull": 40}
    free = run("kinematic_coupling", **load)
    assert free["preload"] == near(1.5 * free["preload_needed"]) and free["ok"]
    assert run("kinematic_coupling", **load, safety=2)["preload"] == near(
        2 * free["preload_needed"]
    )
    assert run("kinematic_coupling", **load, preload=free["preload_needed"] * 1.001)["ok"]
    assert warned("kinematic_coupling", "lifts out", **load, preload=free["preload_needed"] * 0.999)
    assert not run("kinematic_coupling", **load, preload=free["preload_needed"] * 0.999)["ok"]
    assert warned("kinematic_coupling", "marked", **load, yield_stress=[250, "MPa"])
    refused("kinematic_coupling", "preload", ball_d=0.008, radius=0.035)
    assert run("kinematic_coupling", ball_d=0.008, radius=0.035, preload=50)["preload_needed"] == 0
    refused("kinematic_coupling", "0.5", **load, nu=0.5)


# ---------------------------------------------------------------- fan and duct


def test_fan_with_a_straight_curve_is_a_quadratic() -> None:
    area, k = 4e-4, 1.2 / 2 * 1.5 / 4e-4**2
    b = 60 / 0.01
    q = (-b + math.sqrt(b * b + 4 * k * 60)) / (2 * k)
    r = run("fan_duct", p_max=60, Q_max=0.01, outlet_area=area)
    assert r["flow"] == near(q)
    assert r["pressure"] == near(k * q * q)
    assert r["outlet_speed"] == near(q / area)
    assert r["share_of_free_flow"] == near(q / 0.01)
    assert r["air_power"] == near(k * q**3)
    assert r["jet_force"] == near(1.2 * q * q / area)


def test_fan_points_pairs_and_target() -> None:
    curve = [[0.0118, 0], [0, 55], [0.004, 38], [0.008, 24]]
    one = run("fan_duct", curve=curve, outlet_area=3e-4, known_flow=0.005, known_drop=50)
    k = 50 / 0.005**2
    assert one["pressure"] == near(k * one["flow"] ** 2)
    assert np.interp(one["flow"], [0, 0.004, 0.008, 0.0118], [55, 38, 24, 0]) == near(
        one["pressure"], 1e-9
    )
    two = run("fan_duct", curve=curve, fans=2, outlet_area=6e-4, known_flow=0.01, known_drop=50)
    assert two["flow"] == near(2 * one["flow"])
    row = run(
        "fan_duct",
        curve=curve,
        fans=2,
        arrangement="series",
        outlet_area=3e-4,
        known_flow=0.005,
        known_drop=100,
    )
    assert row["flow"] == near(one["flow"]) and row["pressure"] == near(2 * one["pressure"])
    aim = run("fan_duct", curve=curve, outlet_area=9e-4, target_speed=6)
    assert not aim["ok"] or aim["outlet_speed"] >= 6
    sized = run("fan_duct", curve=curve, outlet_area=aim["outlet_area_max"], target_speed=5.999)
    assert sized["outlet_speed"] == near(6, 1e-6) and sized["ok"]
    assert "outlet_area_max" not in run("fan_duct", curve=curve, outlet_area=9e-4, target_speed=60)
    assert warned("fan_duct", "stalls", curve=curve, outlet_area=1e-4)
    assert not warned("fan_duct", "stalls", curve=curve, outlet_area=3e-3)
    assert warned("fan_duct", "straight line", p_max=50, Q_max=0.01, outlet_area=1e-3)
    for wrong in ([[0, 5]], [[0, 5], [1, "a"]], [[0, True], [1, 0]], "x"):
        refused("fan_duct", "rows", curve=wrong, outlet_area=1e-3)
    for wrong in (
        [[1, 5], [2, 0]],
        [[0, 5], [2, 1]],
        [[0, 5], [1, 6], [2, 0]],
        [[0, 5], [0, 3], [2, 0]],
    ):
        refused("fan_duct", "starts at flow 0", curve=wrong, outlet_area=1e-3)
    refused("fan_duct", "go together", curve=curve, outlet_area=1e-3, known_flow=0.1)
    refused(
        "fan_duct",
        "Give loss_coefficient, or",
        curve=curve,
        outlet_area=1e-3,
        known_flow=0.1,
        known_drop=2,
        loss_coefficient=1,
    )


# ---------------------------------------------------------------- hot end and bed


def test_hot_end_against_the_series_of_the_cylinder() -> None:
    r = run(
        "hotend_power",
        material="PLA",
        print_speed=0.06,
        line_width=4.5e-4,
        layer_height=2e-4,
        melt_length=0.02,
    )
    q = 0.06 * 4.5e-4 * 2e-4
    assert r["flow"] == near(q)
    assert r["melt_power"] == near(1240 * q * 2000 * 185)
    assert r["power"] == near(r["melt_power"] + 10) and r["heater_suggested"] == near(
        r["power"] / 0.7
    )
    fo = 0.19 * r["heating_time"] / (1240 * 2000 * (1.75e-3 / 2) ** 2)
    roots = np.array([2.404825557695773, 5.520078110286311, 8.653727912911013])
    from scipy.special import j1

    centre = float(np.sum(2 / (roots * j1(roots)) * np.exp(-(roots**2) * fo)))
    assert centre == near(0.1, 3e-3)
    speed = q / (math.pi / 4 * 1.75e-3**2)
    assert r["filament_speed"] == near(speed) and r["melt_length_needed"] == near(
        speed * r["heating_time"]
    )
    assert r["flow_max"] == near(q * 0.02 / r["melt_length_needed"])
    assert r["ok"] and 5e-9 < r["flow_max"] < 2e-8  # a common hot end melts about 11 mm3/s
    assert not run("hotend_power", flow=[30, "mm3/s"])["ok"]
    assert not run("hotend_power", flow=q, heater_power=12, melt_length=0.02)["ok"]
    assert run("hotend_power", flow=q, heater_power=13, melt_length=0.02)["ok"]
    assert warned("hotend_power", "12 mm", flow=q) and not warned(
        "hotend_power", "12 mm", flow=q, melt_length=0.02
    )
    refused("hotend_power", "above T_room", flow=q, T_nozzle=[20, "C"])
    refused("hotend_power", "below 1", flow=q, core_share=1)


def _losses(t: float, room: float, w: float, le: float, ins: float) -> tuple[float, float]:
    rad = 0.9 * 5.670374419e-8 * (t**4 - room**4) / (t - room)
    conv = ((t - room) / (w * le / (2 * (w + le)))) ** 0.25
    a = w * le * (t - room)
    return (1.32 * conv + rad) * a, a / (1 / (0.59 * conv + rad) + ins / 0.04)


def test_bed_heat_balance() -> None:
    common = {"width": 0.3, "length": 0.4, "T_bed": [100, "C"], "T_room": [25, "C"], "mass": 1.5}
    r = run("heated_bed", **common, power=600, insulation=0.005, voltage=230)
    up, down = _losses(373.15, 298.15, 0.3, 0.4, 0.005)
    assert r["loss_above"] == near(up) and r["loss_below"] == near(down)
    assert r["holding_power"] == near(up + down)
    t, dt, seconds = 298.15 + 1e-6, 0.05, 0.0
    while t < 373.15:
        t += dt * (600 - sum(_losses(t, 298.15, 0.3, 0.4, 0.005))) / (1.5 * 900)
        seconds += dt
    assert r["heating_time"] == near(seconds, 2e-3)
    assert r["power_density"] == near(5000) and r["current"] == near(600 / 230)
    back = run("heated_bed", **common, time=r["heating_time"], insulation=0.005)
    assert back["power"] == near(600, 1e-6)
    weak = run("heated_bed", **common, power=100)
    assert weak["heating_time"] is None and not weak["ok"]
    assert warned("heated_bed", "earth the plate", **common, power=600, voltage=230)
    assert not warned("heated_bed", "earth the plate", **common, power=600, voltage=24)
    refused("heated_bed", "not both", **common)
    refused("heated_bed", "not both", **common, power=600, time=100)
    refused("heated_bed", "above T_room", width=0.3, length=0.3, T_bed=[20, "C"], mass=1, power=100)


# ---------------------------------------------------------------- laser, gripper


def test_laser_focus_depth_and_eye() -> None:
    r = run(
        "laser_spot",
        power=20,
        wavelength=[1064, "nm"],
        beam_d=0.01,
        focal_length=0.1,
        M2=1,
        exposure_limit=50,
    )
    spot = 4 * 1064e-9 * 0.1 / (math.pi * 0.01)
    assert r["spot_d"] == near(spot) and spot == near(13.55e-6, 1e-3)
    assert r["focus_depth"] == near(2 * math.pi * (spot / 2) ** 2 / 1064e-9)
    assert r["irradiance"] == near(20 / (math.pi / 4 * spot**2))
    assert r["divergence_after_focus_mrad"] == near(100)
    assert r["eye_hazard_distance"] == near((math.sqrt(4 * 20 / (math.pi * 50)) - spot) / 0.1)
    c = run("laser_spot", power=10, wavelength=[450, "nm"], spot_d=1e-4, speed=0.01, absorption=0.8, rho=600, cp=2000,
            T_change=300, latent=2e6)  # fmt: skip
    assert c["energy_per_length"] == near(1000) and c["fluence"] == near(1e7)
    assert c["depth_max"] == near(0.8 * 10 / (1e-4 * 0.01 * 600 * (2000 * 300 + 2e6)))
    spread = 4 * 1.3 * 450e-9 / (math.pi * 1e-4)
    assert c["eye_hazard_distance"] == near((math.sqrt(40 / (math.pi * 25.4)) - 1e-4) / spread)
    wide = run("laser_spot", power=10, wavelength=[450, "nm"], spot_d=1e-4, divergence_mrad=2)
    assert wide["eye_hazard_distance"] == near((math.sqrt(40 / (math.pi * 25.4)) - 1e-4) / 0.002)
    assert (
        run("laser_spot", power=1e-9, wavelength=[450, "nm"], spot_d=1e-3)["eye_hazard_distance"]
        == 0
    )
    real = run(
        "laser_spot", power=20, wavelength=[1064, "nm"], beam_d=0.01, focal_length=0.1, M2=1.5
    )
    assert real["spot_d"] == near(1.5 * spot)
    assert real["focus_depth"] == near(1.5 * r["focus_depth"])
    assert warned("laser_spot", "Invisible", power=10, wavelength=[1064, "nm"], spot_d=1e-4)
    assert warned("laser_spot", "Class 4", power=0.6, wavelength=[450, "nm"], spot_d=1e-4)
    assert not warned("laser_spot", "Class 4", power=0.4, wavelength=[450, "nm"], spot_d=1e-4)
    refused("laser_spot", "at least 1", power=1, wavelength=[450, "nm"], spot_d=1e-4, M2=0.9)
    refused("laser_spot", "Give spot_d", power=1, wavelength=[450, "nm"])
    refused(
        "laser_spot",
        "Give spot_d",
        power=1,
        wavelength=[450, "nm"],
        spot_d=1e-4,
        beam_d=0.01,
        focal_length=0.1,
    )


def test_gripper_by_hand() -> None:
    load = 0.5 * (9.80665 + 5)
    r = run("gripper_force", mass=0.5, acceleration=5, friction=0.3, pad_area=[200, "mm2"])
    assert r["load"] == near(load) and r["force_each_jaw"] == near(load * 2 / 0.6)
    assert r["force_total"] == near(2 * r["force_each_jaw"]) and r["pad_pressure"] == near(
        r["force_each_jaw"] / 2e-4
    )
    t = run("gripper_force", mass=0.5, friction=0.3, jaws=3, safety=3, offset=0.02, pad_length=0.03)
    push = 0.5 * 9.80665 * 3 / 0.9
    assert t["force_each_jaw"] == near(math.hypot(push, push * 2 * 0.02 / 0.03))
    v = run("gripper_force", mass=2, kind="vacuum", cups=2, vacuum=5e4)
    assert v["cup_area"] == near(2 * 9.80665 * 2 / 5e4 / 2) and v["cup_d"] == near(
        math.sqrt(4 * v["cup_area"] / math.pi)
    )
    w = run(
        "gripper_force", mass=2, kind="vacuum", cups=2, vacuum=5e4, surface="vertical", friction=0.4
    )
    assert w["force_total"] == near(v["force_total"] / 0.4)
    assert warned("gripper_force", "friction not given", mass=1) and not warned(
        "gripper_force", "friction not given", mass=1, friction=0.2
    )
    assert warned("gripper_force", "friction not given", mass=1, kind="vacuum", surface="vertical")
    assert not warned("gripper_force", "friction not given", mass=1, kind="vacuum")
    refused("gripper_force", "101325", mass=1, kind="vacuum", vacuum=2e5)
    refused("gripper_force", "for kind vacuum", mass=1, cups=2)


# ---------------------------------------------------------------- milled parts, motor


def test_milled_pocket_and_wall() -> None:
    r = run(
        "milled_part",
        tool_d=0.006,
        pocket_depth=0.02,
        corner_radius=0.004,
        force=44,
        limit=1e-5,
        wall_t=0.003,
    )
    i = math.pi * 0.0048**4 / 64
    assert r["tool_deflection"] == near(44 * 0.022**3 / (3 * 6e11 * i))
    assert r["length_over_diameter"] == near(22 / 6) and r["corner_radius_min"] == near(0.0033)
    assert r["tool_d_max"] == near(0.008 / 1.1)
    wall = 44 * 0.02**3 / (3 * 7e10 * 0.04 * 0.003**3 / 12)
    assert r["wall_deflection"] == near(wall)
    fine = run(
        "milled_part",
        tool_d=r["tool_d_min"],
        pocket_depth=0.02,
        force=44,
        limit=1e-5,
        wall_t=r["wall_t_min"],
    )
    assert fine["tool_deflection"] == near(1e-5, 1e-6) and fine["wall_deflection"] == near(
        1e-5, 1e-6
    )
    narrow = run(
        "milled_part",
        tool_d=0.006,
        pocket_depth=0.02,
        force=44,
        wall_t=0.003,
        wall_h=0.01,
        wall_l=0.015,
    )
    assert narrow["wall_deflection"] == near(44 * 0.01**3 / (3 * 7e10 * 0.015 * 0.003**3 / 12))
    assert run("milled_part", pocket_depth=0.02, corner_radius=0.0033)["tool_d"] == near(0.006)
    long = run("milled_part", tool_d=0.006, pocket_depth=0.02, force=44, wall_t=0.003, wall_l=0.5)
    assert long["wall_deflection"] == near(wall)
    big = {"tool_d": 0.01, "pocket_depth": 0.01, "corner_radius": 0.004}
    assert not run("milled_part", **big)["ok"] and warned("milled_part", "does not turn", **big)
    assert run("milled_part", tool_d=0.007, pocket_depth=0.01, corner_radius=0.004)["ok"]
    assert not run("milled_part", tool_d=0.01, pocket_depth=0.01, wall_t=0.0005)["ok"]
    assert warned("milled_part", "4 diameters", tool_d=0.004, pocket_depth=0.015)
    assert not warned("milled_part", "4 diameters", tool_d=0.004, pocket_depth=0.013)
    refused("milled_part", "Give tool_d", pocket_depth=0.01)


def test_stepper_heat_balance() -> None:
    r = run("stepper_heat", current=1.5, resistance=1.6, R_th=6.5, T_room=[30, "C"])
    ohms = 1.6 * (1 + 0.00393 * (r["case_temperature"] - 20))
    assert r["loss"] == near(2 * 1.5**2 / 2 * ohms)
    assert r["case_temperature"] == near(30 + 6.5 * r["loss"]) and r["temperature_rise"] == near(
        6.5 * r["loss"]
    )
    top = run("stepper_heat", current=r["current_max"], resistance=1.6, R_th=6.5, T_room=[30, "C"])
    assert top["case_temperature"] == near(80, 1e-9)
    half = run(
        "stepper_heat", current=3, hold_share=0.5, resistance=1.6, R_th=6.5, T_room=[30, "C"]
    )
    assert half["case_temperature"] == near(r["case_temperature"]) and half["current_max"] == near(
        2 * r["current_max"]
    )
    s = run("stepper_heat", current=2.8, resistance=1.1, size="NEMA23", length=0.076)
    assert s["R_th"] == near(1 / (12 * (4 * 0.0564 * 0.076 + 0.0564**2)))
    assert run("stepper_heat", current=2.8, resistance=1.1, area=0.02, h=10)["R_th"] == near(5)
    wild = run("stepper_heat", current=10, resistance=5, R_th=6)
    assert wild["loss"] is None and not wild["ok"]
    assert not run("stepper_heat", current=3, resistance=1.6, R_th=6.5)["ok"]
    assert run("stepper_heat", current=1.5, resistance=1.6, R_th=6.5)["ok"]
    refused("stepper_heat", "above T_room", current=1, resistance=1, R_th=5, T_limit=[20, "C"])


# ---------------------------------------------------------------- helical coil

WATER = {"rho": 992.0, "mu": 6.55e-4, "cp": 4180.0, "k": 0.63}


def _coil(re: float, **p: Any) -> dict[str, Any]:
    return run("helical_coil", d=0.004, D=0.06, velocity=re * 6.55e-4 / (992 * 0.004), **WATER, **p)


def test_coil_laminar_by_hand() -> None:
    r = _coil(1000, turns=6, pitch=0.02, T_in=[60, "C"], T_wall=[20, "C"])
    curve = 0.06 * (1 + (0.02 / (math.pi * 0.06)) ** 2)
    de, pr = 1000 * math.sqrt(0.004 / curve), 6.55e-4 * 4180 / 0.63
    assert r["Dean"] == near(de) and r["Pr"] == near(pr)
    a = 1 + 957 * curve / 0.004 / (1e6 * pr)
    nu = ((3.66 + 4.343 / a) ** 3 + 1.158 * (de / (1 + 0.477 / pr)) ** 1.5) ** (1 / 3)
    assert r["Nu"] == near(nu) and r["h"] == near(nu * 0.63 / 0.004)
    f = 64 / 1000 / (1 - (1 - (11.6 / de) ** 0.45) ** 2.2)
    length = 6 * math.hypot(math.pi * 0.06, 0.02)
    v = r["velocity"]
    assert r["length"] == near(length) and r["height"] == near(0.124)
    assert r["friction_factor"] == near(f) and r["friction_ratio"] == near(f / 0.064)
    assert r["pressure_drop"] == near(f * length / 0.004 * 992 * v * v / 2)
    ntu = r["h"] * math.pi * 0.004 * length / (992 * v * math.pi / 4 * 0.004**2 * 4180)
    assert r["effectiveness"] == near(1 - math.exp(-ntu)) and r["T_out"] == near(
        20 + 40 * math.exp(-ntu)
    )
    assert r["heat"] == near(992 * v * math.pi / 4 * 0.004**2 * 4180 * (60 - r["T_out"]))
    assert r["turns"] == near(6)
    assert r["regime"] == "laminar" and r["Re_critical"] == near(
        2300 * (1 + 12 * math.sqrt(0.004 / curve))
    )
    # the power law of Incropera for the same friction agrees within 12 %
    assert f == near(27 / 1000**0.725 * (0.004 / curve) ** 0.1375, 0.12)


def test_coil_turbulent_transition_and_inputs() -> None:
    r = _coil(30000, length=1.0)
    ratio = 0.004 / 0.06
    assert r["regime"] == "turbulent"
    assert r["friction_factor"] == near(0.304 * 30000**-0.25 + 0.029 * math.sqrt(ratio))
    pr = r["Pr"]
    g = (0.3164 * 30000**-0.25 + 0.03 * math.sqrt(ratio)) / 8
    assert r["Nu"] == near(g * 30000 * pr / (1 + 12.7 * math.sqrt(g) * (pr ** (2 / 3) - 1)))
    assert r["friction_ratio"] == near(
        r["friction_factor"] * (1.82 * math.log10(30000) - 1.64) ** 2
    )
    low, high = (
        _coil(r["Re_critical"] * (1 - 1e-9), length=1.0)["Nu"],
        _coil(22000, length=1.0)["Nu"],
    )
    mid = _coil((r["Re_critical"] + 22000) / 2, length=1.0)
    assert mid["regime"] == "transition" and mid["Nu"] == near((low + high) / 2, 1e-6)
    sized = _coil(1000, T_in=[60, "C"], T_wall=[20, "C"], T_out=[30, "C"])
    assert sized["T_out"] == near(30) and sized["length"] > 0
    q = {"d": 0.004, "D": 0.06, "turns": 2, **WATER}
    area = math.pi / 4 * 0.004**2
    v = run("helical_coil", **q, velocity=0.5)
    assert (
        run("helical_coil", **q, flow=0.5 * area)["Re"]
        == near(v["Re"])
        == near(run("helical_coil", **q, m_dot=0.5 * area * 992)["Re"])
    )
    slow = run("helical_coil", **q, velocity=0.002)
    assert slow["friction_ratio"] == near(1)
    assert warned("helical_coil", "entrance", d=0.004, D=0.06, length=0.3, velocity=0.1, **WATER)
    assert not warned(
        "helical_coil", "entrance", d=0.004, D=0.06, length=0.5, velocity=0.1, **WATER
    )
    for bad, text in (({"D": 0.003}, "larger than d"), ({"pitch": 0.003}, "overlap"), ({"flow": 1e-6}, "one of flow"),
                      ({"length": 1}, "one of turns"), ({"k": 100}, "Liquid metals")):  # fmt: skip
        refused("helical_coil", text, **{**q, "velocity": 0.5, **bad})
    hot = {k: v for k, v in q.items() if k != "turns"} | {"velocity": 0.5}
    refused("helical_coil", "give T_in", **hot, T_out=[30, "C"])
    refused("helical_coil", "between", **hot, T_out=[70, "C"], T_in=[60, "C"], T_wall=[20, "C"])
    refused("helical_coil", "between", **hot, T_out=[70, "C"], T_in=[60, "C"], T_wall=[60, "C"])


def test_coil_against_a_flow_simulation() -> None:
    """OpenFOAM on refined grids, 0.703 turns of 4 mm on a diameter of 20 mm and 60 mm high, Re 200, Pr 4.3: 42.4 to 42.7 W.

    A short tube: the entrance adds heat, so the formula for long coils must stay below, and above the straight tube (27 W).
    """
    nu, al = 6.6e-7, 6.6e-7 / 4.3
    fluid = {"rho": 992, "mu": 992 * nu, "cp": 4180, "k": al * 992 * 4180}
    r = run(
        "helical_coil",
        d=0.004,
        D=0.02,
        pitch=0.06 / 0.703,
        turns=0.703,
        velocity=200 * nu / 0.004,
        T_in=[60, "C"],
        T_wall=[20, "C"],
        **fluid,
    )
    assert 0.8 * 42.5 < r["heat"] < 42.5


# ---------------------------------------------------------------- frames


def test_cantilever_and_simple_beam_frequencies() -> None:
    e, i, a, rho, le = 70e9, 8e-10, 1e-4, 2700.0, 0.5
    unit = math.sqrt(e * i / (rho * a * le**4)) / (2 * math.pi)
    p = {
        "nodes": [[0, 0], [le, 0]],
        "members": [[1, 2]],
        "E": e,
        "I": i,
        "A": a,
        "rho": rho,
        "divisions": 12,
    }
    r = run("frame_vibration", **p, supports=[[1, 1, 1, 1]], modes=3)
    for f, k in zip(r["frequencies"], (1.8751040687, 4.6940911330, 7.8547574382), strict=True):
        assert f == near(k * k * unit, 3e-4)
    assert r["total_mass"] == near(rho * a * le)
    guided = run(
        "frame_vibration",
        **p,
        supports=[[1, 1, 1, 1], [2, 1, 0, 0]],
        modes=2,
        excitation=r["frequencies"][1] * 0.95,
    )
    assert guided["frequencies"][0] == near(r["frequencies"][0], 1e-6)
    assert guided["nearest"] == near(r["frequencies"][1], 1e-6) and not guided["ok"]
    s = run("frame_vibration", **p, supports=[[1, 1, 1, 0], [2, 0, 1, 0]], modes=2)
    assert s["frequencies"][0] == near(math.pi**2 * unit, 1e-4) and s["frequencies"][1] == near(
        4 * math.pi**2 * unit, 1e-4
    )
    assert s["shapes"][0]["members_only"] and s["shapes"][0]["direction"] == "y"


def test_space_frame_agrees_with_the_plane_one() -> None:
    """The same cantilever along three directions, both bending planes, traction and torsion."""
    e, a, rho, le = 200e9, 4e-4, 7800.0, 0.4
    iy, iz, j, g = 1e-8, 3e-8, 2e-8, 80e9
    for axis in range(3):
        end = [0.0, 0.0, 0.0]
        end[axis] = le
        r = run("frame_vibration", nodes=[[0, 0, 0], end], members=[[1, 2]], supports=[[1, 1, 1, 1, 1, 1, 1]], E=e, G=g, A=a,
                Iy=iy, Iz=iz, J=j, rho=rho, divisions=10, modes=25)  # fmt: skip
        f = r["frequencies"]
        bend = [
            1.8751040687**2 * math.sqrt(e * i / (rho * a * le**4)) / (2 * math.pi) for i in (iy, iz)
        ]
        assert f[0] == near(bend[0], 1e-4) and f[1] == near(bend[1], 1e-4)
        axial = math.sqrt(e / rho) / (4 * le)
        twist = math.sqrt(g * j / (rho * (iy + iz))) / (4 * le)
        assert (
            min(abs(x / axial - 1) for x in f) < 2e-3 and min(abs(x / twist - 1) for x in f) < 2e-3
        )
    nu = run("frame_vibration", nodes=[[0, 0, 0], [le, 0, 0]], members=[[1, 2]], supports=[[1, 1, 1, 1, 1, 1, 1]], E=e,
             nu=0.25, A=a, Iy=iy, Iz=iz, J=j, rho=rho, divisions=10, modes=25)  # fmt: skip
    assert nu["frequencies"] == pytest.approx(f, rel=1e-6)


def test_heavy_mass_on_a_light_post() -> None:
    e, i, le, m = 70e9, 9e-8, 0.6, 5.0
    p = {
        "nodes": [[0, 0], [0, le]],
        "members": [[1, 2]],
        "supports": [[1, 1, 1, 1]],
        "E": e,
        "I": i,
        "A": 6e-4,
        "rho": 1e-3,
    }
    want = math.sqrt(3 * e * i / le**3 / m) / (2 * math.pi)
    r = run("frame_vibration", **p, masses=[[2, m]], modes=1, excitation=want * 1.19)
    assert (
        r["frequencies"][0] == near(want, 1e-4) and not r["ok"] and r["nearest"] == near(want, 1e-4)
    )
    assert r["shapes"][0] == {"direction": "x", "node": 2, "members_only": False}
    assert run("frame_vibration", **p, masses=[[2, m]], modes=1, excitation=want * 1.3)["ok"]
    # masses add up, and a free portal column pair is twice as stiff
    twice = run("frame_vibration", **p, masses=[[2, 2.0], [2, 3.0]], modes=1)
    assert twice["frequencies"][0] == near(r["frequencies"][0], 1e-4)
    moved = run(
        "frame_vibration", **{**p, "nodes": [[2, 1], [2, 1 + le]]}, masses=[[2, m]], modes=1
    )
    assert moved["frequencies"][0] == near(want, 1e-4)
    refused("frame_vibration", "mechanism", **{**p, "supports": [[1, 1, 1, 0]]})
    refused(
        "frame_vibration",
        "Every direction",
        **{**p, "supports": [[1, 1, 1, 1], [2, 1, 1, 1]], "divisions": 1},
    )
    refused("frame_vibration", "1 = fixed", **{**p, "supports": [[1, 2, 1, 1]]})
    refused("frame_vibration", "above 0", **p, masses=[[2, 0]])
    refused("frame_vibration", "zero length", **{**p, "nodes": [[0, 0], [0, 0]]})
    refused("frame_vibration", "900", **p, divisions=400)
    refused("frame_vibration", "at least 2 nodes", **{**p, "nodes": [[0, 0]]})
    refused("frame_vibration", "at least one member", **{**p, "members": []})


# ---------------------------------------------------------------- whole engine

ENGINE = {
    "bore": 0.07,
    "stroke": 0.055,
    "rod": 0.095,
    "compression_height": 0.03,
    "deck_height": 0.1527,
}


def test_layout_by_hand() -> None:
    r = run("engine_layout", **ENGINE, gasket=0.001, skirt_below_pin=0.02, counterweight_radius=0.038, chamber_volume=2.2e-5,
            gasket_bore=0.072, piston_volume=1e-6)  # fmt: skip
    assert r["deck_clearance"] == near(0.0002, 1e-9) and r["squish"] == near(0.0012, 1e-9)
    assert r["skirt_counterweight"] == near(0.0095) and r["ok"]
    assert r["rod_ratio"] == near(95 / 55) and r["rod_angle_max_deg"] == near(
        math.degrees(math.asin(27.5 / 95))
    )
    dead = 2.2e-5 + math.pi / 4 * (0.072**2 * 0.001 + 0.07**2 * 0.0002) - 1e-6
    assert r["clearance_volume"] == near(dead)
    assert r["compression_ratio"] == near(1 + math.pi / 4 * 0.07**2 * 0.055 / dead)
    assert r["deck_height_suggested"] == near(0.1525)
    assert run("engine_layout", **ENGINE)["deck_height_suggested"] == near(0.1535)
    close = run("engine_layout", **ENGINE)
    assert not close["ok"] and "head" in close["faults"][0]
    assert run("engine_layout", **ENGINE, clearance_min=1e-4)["ok"]
    hit = run(
        "engine_layout", **ENGINE, gasket=0.001, skirt_below_pin=0.029, counterweight_radius=0.0370
    )
    assert not hit["ok"] and "counterweights" in hit["faults"][0]
    refused("engine_layout", "half the stroke", **{**ENGINE, "rod": 0.02})
    refused("engine_layout", "No volume", **ENGINE, chamber_volume=1e-6, piston_volume=5e-6)


def test_layout_valves_against_a_search() -> None:
    p = {**ENGINE, "gasket": 0.001, "pocket": 0.0015, "valve_recess": 0.0005, "valve_angle_deg": 20}
    r = run("engine_layout", **p, intake_lift=0.007, open_btdc=20, close_abdc=50, exhaust_lift=0.006, exhaust_open_bbdc=50,
            exhaust_close_atdc=15)  # fmt: skip

    def gap(a: float, first: float, last: float, top: float) -> float:
        t = min(max((a - first) / (last - first), 0), 1)
        x = math.radians(a)
        depth = (
            0.0275 * (1 - math.cos(x)) + 0.095 - math.sqrt(0.095**2 - (0.0275 * math.sin(x)) ** 2)
        )
        return (
            0.0012 + 0.002 + depth - top * math.sin(math.pi * t) ** 2 * math.cos(math.radians(20))
        )

    angles = [x / 10 for x in range(-1800, 1801)]
    intake = min(angles, key=lambda a: gap(a, -20, 230, 0.007))
    exhaust = min(angles, key=lambda a: gap(a, -230, 15, 0.006))
    assert r["intake_clearance"] == near(gap(intake, -20, 230, 0.007), 1e-4) and r[
        "intake_clearance_deg"
    ] == near(intake, 2e-2)
    assert r["exhaust_clearance"] == near(gap(exhaust, -230, 15, 0.006), 1e-4) and r[
        "exhaust_clearance_deg"
    ] == near(exhaust, 2e-2)
    assert intake > 0 > exhaust and r["ok"]
    bad = run("engine_layout", **{**p, "pocket": 0}, intake_lift=0.012, open_btdc=60, close_abdc=60)
    assert not bad["ok"] and "intake" in bad["faults"][0] and "exhaust_clearance" not in bad


def test_knock_with_a_constant_pressure() -> None:
    """At constant pressure the end gas stays at T_intake: the integral is time / delay."""
    curve = [[-180 + 10 * i, 4e6] for i in range(37)]
    r = run("knock_margin", curve=curve, octane=90, n=[1500, "rpm"], T_intake=640)
    delay = 17.68e-3 * 0.9**3.402 * (4e6 / 101325) ** -1.7 * math.exp(3800 / 640)
    end = -20 + 0.7722 * 50
    value = (end + 180) / (360 * 25) / delay
    assert r["knock_integral"] == near(value) and r["end_gas_temperature"] == near(640)
    assert r["octane_needed"] == near(90 * value ** (1 / 3.402))
    assert r["knocks"] and r["knock_deg"] == near(-180 + delay * 360 * 25, 1e-6)
    safe = run("knock_margin", curve=curve, octane=90, n=[1500, "rpm"], T_intake=500)
    assert not safe["knocks"] and safe["knock_deg"] is None
    at = run("knock_margin", curve=curve, octane=r["octane_needed"], n=[1500, "rpm"], T_intake=640)
    assert at["knock_integral"] == near(1)


def test_knock_with_the_curve_of_the_engine() -> None:
    def margin(ratio: float, octane: float = 95) -> dict[str, Any]:
        c = run(
            "cylinder_pressure",
            bore=0.07,
            stroke=0.055,
            rod=0.095,
            n=[3000, "rpm"],
            compression_ratio=ratio,
            points=120,
        )
        return run("knock_margin", curve=c["curve"], octane=octane, n=[3000, "rpm"])

    low, high = margin(8), margin(13)
    assert low["knock_integral"] < 1 < high["knock_integral"]
    assert margin(8, 98)["knock_integral"] == near(low["knock_integral"] * (95 / 98) ** 3.402)
    c = run(
        "cylinder_pressure",
        bore=0.07,
        stroke=0.055,
        rod=0.095,
        n=[3000, "rpm"],
        compression_ratio=8,
        points=120,
    )["curve"]
    # the gas is compressed isentropically up to the pressure at the end of the combustion
    end = -20 + 0.7722 * 50
    peak = max(y for x, y in c if x <= end)
    assert low["end_gas_temperature"] == near(330 * (peak / 95e3) ** (0.32 / 1.32), 5e-3)
    refused("knock_margin", "at least 20", curve=c[:5], octane=95, n=[3000, "rpm"])
    refused("knock_margin", "at least 20", curve=[*c, ["a", 1]], octane=95, n=[3000, "rpm"])
    refused("knock_margin", "every angle once", curve=[*c, c[-1]], octane=95, n=[3000, "rpm"])
    refused("knock_margin", "at most 130", curve=c, octane=950, n=[3000, "rpm"])
    refused("knock_margin", "gamma", curve=c, octane=95, n=[3000, "rpm"], gamma=1)
    refused(
        "knock_margin", "outside the curve", curve=c, octane=95, n=[3000, "rpm"], ignition_deg=170
    )
    assert warned(
        "knock_margin",
        "Little margin",
        curve=c,
        octane=95 * (low["knock_integral"] / 0.85) ** (1 / 3.402),
        n=[3000, "rpm"],
    )
    assert not warned(
        "knock_margin",
        "Little margin",
        curve=c,
        octane=95 * (low["knock_integral"] / 0.6) ** (1 / 3.402),
        n=[3000, "rpm"],
    )


def test_torsion_of_two_and_three_discs() -> None:
    r = run("torsional_vibration", inertias=[0.09, 0.004], d=[0.0255], L=[0.1], G=8e10)
    k = 8e10 * math.pi * 0.0255**4 / 32 / 0.1
    f = math.sqrt(k * (0.09 + 0.004) / (0.09 * 0.004)) / (2 * math.pi)
    assert r["stiffness"] == [near(k)] and r["frequencies"] == [near(f)]
    assert r["shapes"][0] == [near(-0.004 / 0.09, 1e-3), 1]
    three = run("torsional_vibration", inertias=[0.01, 0.02, 0.01], stiffness=[1000, 1000])
    # symmetric system: the middle stands still, then the ends move against the middle
    assert three["frequencies"][0] == near(math.sqrt(1000 / 0.01) / (2 * math.pi))
    assert three["frequencies"][1] == near(math.sqrt(1000 * (1 / 0.01 + 2 / 0.02)) / (2 * math.pi))
    refused("torsional_vibration", "need 1 piece", inertias=[1, 1], stiffness=[1, 2])
    refused("torsional_vibration", "from 2 to 40", inertias=[1], stiffness=[])
    refused(
        "torsional_vibration", "one value for each piece", inertias=[1, 1], d=[0.02], L=[0.1, 0.2]
    )
    refused("torsional_vibration", "is a list", inertias=5, stiffness=[1])


def test_critical_speeds() -> None:
    f = math.sqrt(1000 / 0.01) / (2 * math.pi)
    base = {"inertias": [0.02, 0.02], "stiffness": [1000]}
    r = run("torsional_vibration", **base, n_max=[1000, "rpm"], n_min=[500, "rpm"], orders=24)
    want = sorted(60 * f / (o / 2) for o in range(1, 25) if 425 <= 60 * f / (o / 2) <= 1150)
    assert [c[0] for c in r["critical_speeds"]] == [near(x) for x in want] and not r["ok"]
    assert all(c[0] * c[1] == near(60 * f) and c[2] == 1 for c in r["critical_speeds"])
    first = run("torsional_vibration", **base, n_max=[7000, "rpm"], orders=1)
    assert first["critical_speeds"] == [[near(120 * f), 0.5, 1]]
    two = run(
        "torsional_vibration",
        **base,
        n_max=[1000, "rpm"],
        n_min=[500, "rpm"],
        strokes="2",
        orders=6,
    )
    assert {c[1] for c in two["critical_speeds"]} <= {3, 4, 5, 6} and two["critical_speeds"]
    assert run("torsional_vibration", **base, n_max=[100, "rpm"])["ok"]


def test_oil_by_hand() -> None:
    r = run(
        "engine_oil",
        power=5000,
        efficiency=0.25,
        oil_share=0.05,
        T_rise=20,
        n=[3000, "rpm"],
        pump_ratio=0.5,
        pump_efficiency=0.75,
    )
    flow = 1000 / (850 * 2100 * 20)
    assert r["oil_heat"] == near(1000) and r["flow_cooling"] == near(flow) == near(r["flow"])
    assert r["pump_displacement"] == near(1.5 * flow / (25 * 0.75)) and r["oil_volume"] == near(
        30 * flow
    )
    b = run("engine_oil", power=100, n=[3000, "rpm"], bearings=3, d=0.03, land=0.01, clearance=4e-5, pressure=3e5, mu=0.01,
            eccentricity=0.5)  # fmt: skip
    each = math.pi * 0.03 * 2e-5**3 * 3e5 * (1 + 1.5 * 0.25) / (6 * 0.01 * 0.01)
    assert b["flow_each_bearing"] == near(each) and b["flow_bearings"] == near(3 * each)
    assert b["flow"] == near(max(3 * each, b["flow_cooling"]))
    bearing = {"power": 100, "n": [3000, "rpm"], "bearings": 1, "d": 0.03, "land": 0.01, "mu": 0.01}
    assert warned("engine_oil", "thousandths", **bearing, clearance=7e-5) and warned(
        "engine_oil", "thousandths", **bearing, clearance=1e-5
    )
    assert not warned("engine_oil", "thousandths", **bearing, clearance=3e-5)
    refused("engine_oil", "below 1", **bearing, clearance=3e-5, eccentricity=1)


# ---------------------------------------------------------------- hint of the parser


@pytest.mark.parametrize("text", ["a = 3", "x = 2\ny = 3\nx*y", "2 + 3; 4", "area = pi*3**2"])
def test_several_statements_get_a_useful_hint(text: str) -> None:
    r = call("math_eval", expr=text)
    assert not r["ok"] and "python_sandbox" in r["error"]["message"], r


def test_a_plain_mistake_keeps_its_message() -> None:
    r = call("math_eval", expr="2 + * 3")
    assert not r["ok"] and "Invalid syntax" in r["error"]["message"]
