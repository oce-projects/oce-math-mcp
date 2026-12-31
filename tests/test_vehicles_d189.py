"""Suspensions, gears, trailers, wings, stability of aircraft, engine and propeller (D189)."""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest

from tests.conftest import ROOT, call, ok

EXAMPLES = json.loads((ROOT / "tests/examples_v052.json").read_text(encoding="utf-8"))


def run(op: str, **p: Any) -> dict[str, Any]:
    return ok("eng_calc", operation=op, params=p)


def bad(op: str, **p: Any) -> str:
    r = call("eng_calc", operation=op, params=p)
    assert not r["ok"], r
    return r["error"]["message"]


def warned(op: str, **p: Any) -> str:
    r = call("eng_calc", operation=op, params=p)
    assert r["ok"], r
    return " ".join(r["warnings"])


def near(x: Any, rel: float = 1e-9) -> Any:
    return pytest.approx(x, rel=rel, abs=0)


PURE = {
    *(
        "ok",
        "sag_share",
        "load_at_stop",
        "steps",
        "top_gear",
        "max_grade",
        "hook_share",
        "aspect_ratio",
        "load_factor",
        "gust_alleviation",
    ),
    *(
        "gust_load_factor",
        "neutral_point_share",
        "tail_volume",
        "downwash_slope",
        "static_margin",
        "fin_volume",
        "load_ratio",
        "over_revs",
    ),
}


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples_answer_with_formula_and_units(op: str) -> None:
    for params in EXAMPLES[op]:
        r = call("eng_calc", operation=op, params=params)
        assert r["ok"] and r["formula_used"] and r["formatted"], r
        assert set(r["result"]) - PURE <= set(r["units"] or {}), (
            set(r["result"]) - PURE - set(r["units"] or {})
        )


# ---------------------------------------------------------------- suspension


def test_spring_from_sag_and_from_frequency() -> None:
    r = run("vehicle_suspension", sprung_mass=80, sag=0.03, motion_ratio=0.5, travel=0.1)
    wheel = 80 * 9.80665 / 0.03
    assert r["wheel_rate"] == near(wheel) and r["k_spring"] == near(4 * wheel)
    assert r["frequency"] == near(math.sqrt(9.80665 / 0.03) / 2 / math.pi) and r[
        "load_at_stop"
    ] == near(0.1 / 0.03)
    back = run("vehicle_suspension", sprung_mass=80, frequency=r["frequency"], motion_ratio=0.5)
    assert back["sag"] == near(0.03) and back["c_damper"] == near(
        4 * 2 * 0.3 * math.sqrt(wheel * 80)
    )
    held = run(
        "vehicle_suspension", sprung_mass=80, k_spring=4 * wheel, motion_ratio=0.5, preload=400
    )
    assert held["sag"] == near((80 * 9.80665 - 200) / wheel)
    stop = run(
        "vehicle_suspension",
        sprung_mass=80,
        k_spring=4 * wheel,
        motion_ratio=0.5,
        preload=400,
        travel=0.1,
    )
    assert stop["load_at_stop"] == near((200 + wheel * 0.1) / 80 / 9.80665)


def test_damping_ratio_by_simulation() -> None:
    r = run("vehicle_suspension", sprung_mass=300, frequency=1.3, damping_ratio=0.25)
    x, v, dt, tops = 0.05, 0.0, 1e-5, []
    for _ in range(400_000):
        a = -(r["wheel_rate"] * x + r["c_wheel"] * v) / 300
        old = v
        v += a * dt
        x += v * dt
        if old > 0 >= v:
            tops.append(x)
    drop = math.log(tops[0] / tops[1])
    assert drop / math.sqrt(4 * math.pi**2 + drop**2) == near(0.25, 1e-3)


def test_dive_and_tyre() -> None:
    q = {
        "sprung_mass": 90,
        "frequency": 2.0,
        "mass": 200,
        "deceleration": 8,
        "cg_height": 0.6,
        "wheelbase": 1.4,
        "wheels": 1,
    }
    r = run("vehicle_suspension", **q, tyre_stiffness=180e3, unsprung_mass=14)
    assert r["load_transfer"] == near(200 * 8 * 0.6 / 1.4) and r["dive"] == near(
        r["load_transfer"] / r["wheel_rate"]
    )
    assert run("vehicle_suspension", **q, anti_dive=0.3)["dive"] == near(0.7 * r["dive"])
    k = r["wheel_rate"]
    # exact frequencies of the two masses bracket the usual estimates
    m = np.array([[k / 90, -k / 90], [-k / 14, (k + 180e3) / 14]])
    f = np.sqrt(np.sort(np.real(np.linalg.eigvals(m)))) / 2 / math.pi
    assert r["ride_frequency"] == near(float(f[0]), 0.01) and r["wheel_hop"] == near(
        float(f[1]), 0.01
    )


# ---------------------------------------------------------------- gears

BIKE = {
    "torque_curve": [[3000, 8], [6000, 10], [9000, 9], [10500, 6]],
    "ratios": [2.8, 1.8, 1.3, 1.0],
    "final": 3,
    "primary": 3.4,
    "wheel_radius": 0.3,
    "mass": 180,
    "cd_area": 0.5,
}


def test_top_speed_balances_the_road() -> None:
    r = run("gear_ratios", **BIKE)
    g = r["gears"][r["top_gear"] - 1]
    v = r["top_speed"]
    rpm = v / 0.3 * g["ratio"] * 10.2 * 30 / math.pi
    pull = np.interp(rpm, [3000, 6000, 9000, 10500], [8, 10, 9, 6]) * g["ratio"] * 10.2 * 0.9 / 0.3
    assert pull == near(180 * 9.80665 * 0.015 + 0.6 * 0.5 * v * v, 2e-3)
    assert r["gears"][0]["speed_at_redline"] == near(10500 * math.pi / 30 / 28.56 * 0.3) and r[
        "gears"
    ][0]["max_force"] == near(10 * 28.56 * 3)
    assert r["steps"] == [near(2.8 / 1.8), near(1.8 / 1.3), near(1.3)]


def test_change_where_the_next_gear_pulls_the_same() -> None:
    r = run("gear_ratios", **BIKE)
    for s in r["shifts"][:1]:
        now, then = (
            np.interp(x, [3000, 6000, 9000, 10500], [8, 10, 9, 6])
            for x in (s["rpm"], s["rpm_after"])
        )
        assert now * 2.8 == near(then * 1.8, 1e-3) or s["rpm"] == 10500
    close = run("gear_ratios", **(BIKE | {"ratios": [1.3, 1.1]}))["shifts"][0]
    a, b = (
        np.interp(x, [3000, 6000, 9000, 10500], [8, 10, 9, 6])
        for x in (close["rpm"], close["rpm_after"])
    )
    assert close["rpm"] < 10500 and a * 1.3 == near(b * 1.1, 1e-3)


def test_steepest_road_of_the_first_gear() -> None:
    r = run("gear_ratios", **BIKE)
    steep = r["max_grade"]
    a = math.atan(steep)
    v = np.linspace(3000, 10500, 40001) * math.pi / 30 / 28.56 * 0.3
    pull = (
        np.interp(np.linspace(3000, 10500, 40001), [3000, 6000, 9000, 10500], [8, 10, 9, 6])
        * 28.56
        * 3
        - 0.3 * v**2
    )
    assert float(pull.max()) == near(180 * 9.80665 * (math.sin(a) + 0.015 * math.cos(a)), 1e-5)
    assert run("gear_ratios", **BIKE, grade=steep * 0.99)["gears"][0]["top_speed"] is not None
    assert run("gear_ratios", **BIKE, grade=steep * 1.01)["gears"][0]["top_speed"] is None
    assert "In no gear" in warned("gear_ratios", **BIKE, grade=1.5)


def test_ratios_made_from_first_and_last() -> None:
    q = {k: v for k, v in BIKE.items() if k != "ratios"}
    r = run("gear_ratios", **q, gears=5, first=2.8, last=0.9)
    x = [g["ratio"] for g in r["gears"]]
    assert x[0] == near(2.8) and x[-1] == near(0.9)
    assert all(a > b > 1 for a, b in zip(r["steps"], r["steps"][1:], strict=False))
    assert "shortest gear" in bad("gear_ratios", **(BIKE | {"ratios": [1, 2]}))


def test_centrifugal_clutch() -> None:
    c = {
        "shoes": 3,
        "shoe_mass": 0.06,
        "cg_radius": 0.045,
        "drum_radius": 0.056,
        "mu": 0.35,
        "spring_force": 200,
    }
    r = run("gear_ratios", **BIKE, clutch=c)
    w = r["clutch_starts_rpm"] * math.pi / 30
    assert 0.06 * 0.045 * w * w == near(200)
    w = r["clutch_locks_rpm"] * math.pi / 30
    hold = 3 * 0.35 * 0.056 * (0.06 * 0.045 * w * w - 200)
    assert hold == near(
        float(np.interp(r["clutch_locks_rpm"], [3000, 6000, 9000, 10500], [8, 10, 9, 6])), 5e-3
    )


# ---------------------------------------------------------------- trailer


def test_trailer_balance() -> None:
    r = run(
        "trailer_load", mass=750, cg_x=2.85, axles=[3.0], tow_mass=1500, grade=0.1, acceleration=0.5
    )
    assert r["hook_mass"] == near(37.5) and r["axle_load"] == near(712.5 * 9.80665)
    # moments about the axle
    assert r["hook_load"] * 3 == near(750 * 9.80665 * 0.15) and r["D_needed"] == near(9.80665 * 500)
    a = math.atan(0.1)
    assert r["drawbar_pull"] == near(750 * (9.80665 * (math.sin(a) + 0.015 * math.cos(a)) + 0.5))
    two = run("trailer_load", mass=2000, cg_x=3.8, axles=[3.6, 4.4], cg_height=1.0)
    assert two["axle_load"] == near(1900 * 9.80665 / 2) and two["hook_load_braking"] == near(
        100 * 9.80665 + 2000 * 9.80665 / 2 / 4
    )
    assert "sways" in warned("trailer_load", mass=750, cg_x=3.1, axles=[3.0])
    assert not run("trailer_load", mass=750, cg_x=2.5, axles=[3.0], hook_mass_max=75)["ok"]
    assert not run("trailer_load", mass=750, cg_x=2.85, axles=[3.0], tow_mass=1500, D_value=4000)[
        "ok"
    ]


# ---------------------------------------------------------------- aircraft


def test_rectangular_wing_by_schrenk() -> None:
    q = {"mass": 10, "span": 3, "root_chord": 0.3, "n_max": 4}
    r = run("wing_spar_loads", **q, safety=1.5, spar_height=0.03, cap_area=2e-5, strength=400e6)
    half = 10 * 9.80665 * 6 / 2
    arm = 1.5 * (0.5 + 4 / (3 * math.pi)) / 2
    assert r["root_shear"] == near(half, 1e-4) and r["root_moment"] == near(half * arm, 1e-4)
    assert r["cap_stress"] == near(r["root_moment"] / 6e-7) and r["cap_area_needed"] == near(
        r["root_moment"] / 0.03 / 400e6
    )
    assert r["stations"][0][2] == near(r["root_moment"], 1e-3) and r["stations"][-1][1:] == [0, 0]
    y0, m0 = r["stations"][2][0], r["stations"][2][2]
    y = (np.arange(200_000) + 0.5) / 200_000 * 1.5
    lift = (1 / 3 + 4 / (3 * math.pi) * np.sqrt(1 - (y / 1.5) ** 2)) / 2 * 10 * 9.80665 * 6
    assert m0 == near(float(np.sum(np.where(y > y0, lift * (y - y0), 0)) * 1.5 / 200_000), 1e-3)
    light = run("wing_spar_loads", **q, safety=1.5, wing_mass=3)
    assert light["root_moment"] == near(half * arm - 0.3 * half * 0.75, 1e-4)
    taper = run("wing_spar_loads", mass=10, span=3, root_chord=0.4, tip_chord=0.2, n_max=4)
    assert taper["root_moment"] < r["root_moment"] and taper["wing_area"] == near(0.9)
    twist = run("wing_spar_loads", **q, Cm=-0.08, speed=30)
    assert twist["root_torsion"] == near(0.5 * 1.225 * 900 * 0.08 * 0.09 * 1.5 * 1.5)


def test_gust_of_the_rules() -> None:
    r = run(
        "wing_spar_loads",
        mass=600,
        span=9,
        root_chord=1.2,
        gust=15.24,
        speed=50,
        cl_alpha=5,
        CL_max=1.6,
    )
    load = 600 * 9.80665 / 10.8
    mu = 2 * load / (1.225 * 1.2 * 5 * 9.80665)
    kg = 0.88 * mu / (5.3 + mu)
    assert r["gust_load_factor"] == near(1 + kg * 1.225 * 15.24 * 50 * 5 / (2 * load))
    assert r["load_factor"] == max(3.8, r["gust_load_factor"])
    assert r["stall_speed"] == near(math.sqrt(2 * load / 1.225 / 1.6)) and r[
        "manoeuvre_speed"
    ] == near(r["stall_speed"] * math.sqrt(3.8))


PLANE = {
    "wing_area": 0.45,
    "chord": 0.25,
    "span": 1.8,
    "tail_area": 0.09,
    "tail_span": 0.6,
    "tail_arm": 0.75,
}


def test_neutral_point_by_moments() -> None:
    """At the neutral point the moment of wing and tail does not change with the angle."""
    r = run("aircraft_stability", **PLANE)
    a, down = r["lift_slope_wing"], r["downwash_slope"]
    tail_ar = 4.0
    at = 2 * math.pi * tail_ar / (2 + math.sqrt(tail_ar**2 + 4))
    wing, tail = 0.45 * a, 0.9 * 0.09 * at * (1 - down)
    x = r["neutral_point"]
    assert wing * (x - 0.0625) == near(tail * (0.0625 + 0.75 - x))
    assert a == near(2 * math.pi * 7.2 / (2 + math.sqrt(7.2**2 + 4))) and down == near(
        2 * a / math.pi / 7.2
    )
    assert r["tail_volume"] == near(0.6)
    assert r["cg_rear_limit"] == near(x - 0.0125) and r["cg_front_limit"] == near(x - 0.05)


def test_weights_of_the_parts() -> None:
    q = {"parts": [["motor", 0.2, -0.1], ["battery", 0.3, 0.05], ["structure", 0.9, 0.15]]}
    r = run("aircraft_stability", **PLANE, **q)
    assert r["mass"] == near(1.4) and r["cg"] == near((-0.02 + 0.015 + 0.135) / 1.4)
    assert r["static_margin"] == near((r["neutral_point"] - r["cg"]) / 0.25)
    assert "Unstable" in warned("aircraft_stability", **PLANE, cg=0.2)
    assert run("aircraft_stability", **PLANE, cg=0.1, body_shift=0.05)["static_margin"] == near(
        run("aircraft_stability", **PLANE, cg=0.1)["static_margin"] - 0.05
    )


# ---------------------------------------------------------------- propeller

CURVE = [[2000, 12000], [3500, 24000], [4500, 29000], [5500, 30000]]


def test_propeller_meets_the_engine() -> None:
    r = run(
        "propeller_match",
        power_curve=CURVE,
        propeller_power=30000,
        propeller_rpm=5000,
        rated_rpm=5500,
        pitch=0.4,
        slip=0.1,
    )
    n = r["rpm_full_throttle"]
    assert 30000 * (n / 5000) ** 3 == near(
        float(np.interp(n, [c[0] for c in CURVE], [c[1] for c in CURVE])), 1e-3
    )
    assert (
        not r["ok"]
        and r["pitch_advised"] == near(0.4 / 1.1**3)
        and r["speed"] == near(0.4 * n / 60 * 0.9)
    )
    assert r["cruise_power"] == near(r["power"] * 0.512) and r["fuel_mass_flow"] == near(
        r["power"] * 8.3e-8
    )
    fit = run("propeller_match", power_curve=CURVE, propeller_power=30000, propeller_rpm=5500)
    assert fit["ok"] and fit["rpm_full_throttle"] == near(5500, 1e-3)
    assert run("propeller_match", power_curve=CURVE, propeller_power=20000, propeller_rpm=5500)[
        "over_revs"
    ]


def test_propeller_from_its_coefficients() -> None:
    r = run("propeller_match", power_curve=CURVE, D=0.33, K_Q=0.035, reduction=2)
    one = run(
        "propeller",
        mode="coefficients",
        D=0.33,
        v=5,
        rho=1025,
        n=[r["shaft_rpm"], "rpm"],
        K_T=0.2,
        K_Q=0.035,
    )
    assert one["power"] == near(r["power"], 1e-3) and r["shaft_rpm"] == near(
        r["rpm_full_throttle"] / 2
    )
