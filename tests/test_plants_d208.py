"""Conveyors, lifts, thermal plants and fire fighting (D208), each compared with another way to the same number."""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.optimize import brentq

from oce_math_mcp.tools.eng_steam import sat_p, sat_T, state_pT
from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v066.json").read_text(encoding="utf-8"))
G = 9.80665
ATM = 101_325.0


def mm(x: float) -> list[Any]:
    return [x, "mm"]


def rpm(x: float) -> list[Any]:
    return [x, "rpm"]


def deg(x: float) -> list[Any]:
    return [x, "C"]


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


# ------------------------------------------------------------------ conveyors


def test_belt_section_drawn_point_by_point() -> None:
    p = dict(flow=100, v=2, length=200, density=1000, width=1.0)
    for tilt, heap in ((30, 15), (20, 10), (0, 15)):
        r = run("belt_conveyor", trough_deg=tilt, surcharge_deg=heap, **p)
        used, mid = 0.85, 0.38
        side = (used - mid) / 2
        half = mid / 2 + side * math.cos(math.radians(tilt))
        top = side * math.sin(math.radians(tilt))

        def belt(x: float, t: float = tilt) -> float:
            return max(0.0, abs(x) - mid / 2) * math.tan(math.radians(t))

        def goods(x: float, h: float = half, z: float = top, a: float = heap) -> float:
            return z + math.tan(math.radians(a)) / (2 * h) * (h * h - x * x)

        drawn = 2 * quad(lambda x, b=belt, g=goods: g(x) - b(x), 0, half, points=[mid / 2])[0]
        assert r["section"] == NEAR(drawn, rel=1e-6) and r["flow_max"] == NEAR(drawn * 2000)
    steep = run("belt_conveyor", lift=40, surcharge_deg=15, **p)
    assert steep["section"] < run("belt_conveyor", surcharge_deg=15, **p)["section"]


def test_belt_forces() -> None:
    p = dict(flow=100, v=2, length=200, lift=12, density=1000, width=1.0, belt_mass=12, roller_mass=18, friction=0.025, resistance_factor=1.4)  # fmt: skip  # noqa: E501
    r = run("belt_conveyor", efficiency=0.9, belt_strength=[500, "N/mm"], **p)
    c = math.sqrt(1 - 0.06**2)
    drive = 1.4 * 0.025 * 200 * G * (18 + (24 + 50) * c) + 50 * G * 12
    assert (
        r["drive_force"] == NEAR(drive)
        and r["power"] == NEAR(2 * drive)
        and r["motor_power"] == NEAR(2 * drive / 0.9)
    )
    grip = math.exp(0.3 * math.radians(200))
    assert r["slack_tension"] == NEAR(max(1.5 * drive / (grip - 1), 1.2 * 62 * G / 0.16)) and r["tight_tension"] == NEAR(drive + r["slack_tension"])  # fmt: skip  # noqa: E501
    # catenary of the belt between two rollers with the tension that the sag asks
    low = run("belt_conveyor", **{**p, "lift": 0, "friction": 0.005, "resistance_factor": 1})
    assert (12 + 50) * G * 1.2**2 / (8 * low["slack_tension"]) == NEAR(0.02 * 1.2)
    assert r["belt_safety"] == NEAR(500e3 / (r["tight_tension"] / 1.0)) and r["axis_force"] == NEAR(r["tight_tension"] + r["slack_tension"])  # fmt: skip  # noqa: E501
    down = full("belt_conveyor", **{**p, "lift": -25})
    assert down["result"]["power"] < 0 and "brake" in down["formatted"] and down["result"]["motor_power"] == NEAR(down["result"]["power"] * 0.9)  # fmt: skip  # noqa: E501
    assert (
        not run("belt_conveyor", **{**p, "lift": 80})["ok"]
        and not run("belt_conveyor", **{**p, "flow": 900})["ok"]
    )
    assert "lift below" in bad("belt_conveyor", **{**p, "lift": 300}) and "0.3 m" in bad(
        "belt_conveyor", **{**p, "width": 0.05}
    )
    short = run("belt_conveyor", **{**p, "length": 20, "lift": 0})
    assert short["drive_force"] == NEAR(1.4 * 0.025 * 20 * G * (18 + 74) + 200)


def test_screw_conveyor() -> None:
    p = dict(density=750, D=mm(250), n=rpm(60), length=6, lift=1)
    r = run("screw_conveyor", **p)
    less = 1 - 0.02 * math.degrees(math.asin(1 / 6))
    flow = 0.3 * math.pi / 4 * 0.0625 * 0.25 * 750 * less
    assert r["flow_max"] == NEAR(flow) and r["goods_speed"] == NEAR(0.25 * less)
    power = flow * G * (2.5 * 6 + 1) + 75
    assert (
        r["power"] == NEAR(power)
        and r["torque"] == NEAR(power / (2 * math.pi))
        and r["motor_power"] == NEAR(power / 0.85)
    )
    assert (
        r["n_max"] == NEAR(90 * 2 * math.pi / 60)
        and not run("screw_conveyor", **{**p, "n": rpm(100)})["ok"]
    )
    assert not run("screw_conveyor", flow=10, **p)["ok"] and "at most length" in bad(
        "screw_conveyor", **{**p, "lift": 7}
    )
    assert r["tip_speed"] == NEAR(math.pi * 0.25)


def test_roller_conveyor() -> None:
    p = dict(
        item_mass=20,
        item_length=mm(400),
        roller_pitch=mm(100),
        roller_d=mm(50),
        roller_mass=0.8,
        axle_d=mm(10),
    )
    r = run("roller_conveyor", slope_deg=4, v=0.5, length=10, spacing=mm(500), efficiency=0.5, **p)
    drag = 20 * G * (1e-3 + 1e-4) / 0.05 + 4 * 0.8 * G * 1e-4 / 0.05
    assert (
        r["drag"] == NEAR(drag) and r["rollers_under"] == 4 and r["roller_load"] == NEAR(20 * G / 3)
    )
    lean = math.radians(r["slope_needed_deg"])
    assert 20 * G * math.sin(lean) == NEAR(drag * math.cos(lean))
    # an item at the final speed gives to each roller as much as it gains between two of them
    v = r["speed_final"]
    assert 0.8 * 0.8 * v * v == NEAR(20 * r["acceleration"] * 0.1)
    assert r["items_per_hour"] == NEAR(3600) and r["drive_force"] == NEAR(20 * 20 * G * 1.1e-3 / 0.05 + 100 * 0.8 * G * 1e-4 / 0.05)  # fmt: skip  # noqa: E501
    assert r["motor_power"] == NEAR(r["drive_force"])
    assert not run("roller_conveyor", slope_deg=0.5, **p)["ok"] and not run("roller_conveyor", **{**p, "roller_pitch": mm(180)})["ok"]  # fmt: skip  # noqa: E501
    assert not run("roller_conveyor", roller_load_max=50, **p)["ok"] and "larger than the item" in bad("roller_conveyor", **{**p, "roller_pitch": mm(500)})  # fmt: skip  # noqa: E501
    assert "not below" in bad("roller_conveyor", v=1, length=5, spacing=mm(200), **p)


def test_pneumatic_conveying() -> None:
    p = dict(
        flow=0.5, D=mm(100), length=40, lift=8, bends=3, particle_d=mm(3), particle_density=900
    )
    r = run("pneumatic_conveying", **p)
    rho, area = ATM / (287.05 * 293.15), math.pi / 400
    v = r["saltation_velocity"]
    # Rizk written with the load and the Froude number
    assert math.log10(0.5 / (rho * area * v)) == NEAR(
        -(1.44 * 3 + 1.96) + (1.1 * 3 + 2.5) * math.log10(v / math.sqrt(G * 0.1))
    )
    assert r["air_velocity"] == NEAR(1.3 * v) and r["load_ratio"] == NEAR(
        0.5 / (rho * area * 1.3 * v)
    )
    fall = r["settling_velocity"]
    assert math.pi / 6 * 0.003**3 * (900 - rho) * G == NEAR(
        0.44 * math.pi / 4 * 0.003**2 * rho * fall**2 / 2
    )
    solid = r["solid_velocity"]
    parts = r["drops"]
    assert solid == NEAR(1.3 * v - fall) and parts["acceleration"] == NEAR(0.5 * solid / area) and parts["lift"] == NEAR((rho + 0.5 / area / solid) * G * 8)  # fmt: skip  # noqa: E501
    head = rho * (1.3 * v) ** 2 / 2
    assert parts["solids"] == NEAR(r["load_ratio"] * 0.005 * 480 * head) and parts["air"] == NEAR(0.316 / (1.3 * v * 0.1 / 1.5e-5) ** 0.25 * 480 * head)  # fmt: skip  # noqa: E501
    assert parts["bends"] == NEAR(3 * (0.3 * head + parts["acceleration"] / 2)) and r["pressure_drop"] == NEAR(sum(parts.values()))  # fmt: skip  # noqa: E501
    assert r["blower_power"] == NEAR(r["air_flow"] * r["pressure_drop"] / 0.6) and r[
        "air_flow"
    ] == NEAR(area * 1.3 * v)
    assert (
        not run("pneumatic_conveying", air_velocity=5, **p)["ok"]
        and not run("pneumatic_conveying", **{**p, "flow": 6})["ok"]
    )
    dust = run("pneumatic_conveying", **{**p, "particle_d": [50, "um"]})
    assert dust["settling_velocity"] == NEAR((50e-6) ** 2 * (900 - rho) * G / (18 * rho * 1.5e-5))


# ------------------------------------------------------------------ lifts, cranes, trains


def test_lift() -> None:
    p = dict(car_mass=900, load=630, v=1, travel=20, rope_mass=1.5)
    r = run("lift_hoist", ropes=5, rope_force=[38, "kN"], sheave_d=mm(400), **p)
    assert r["counterweight"] == NEAR(1215) and r["traction_limit"] == NEAR(
        math.exp(0.2 * math.radians(160))
    )
    ratio = {x["case"].split()[0] + x["case"].split()[1]: x["ratio"] for x in r["cases"]}
    assert ratio["loading125"] == NEAR((900 + 787.5 + 30) / 1215) and ratio["brakingfull,"] == NEAR(1560 * (G + 0.5) / (1215 * (G - 0.5)))  # fmt: skip  # noqa: E501
    assert ratio["brakingempty,"] == NEAR(1245 * (G + 0.5) / (900 * (G - 0.5)))
    assert r["motor_power"] == NEAR(315 * G * 1.05 / 0.8) and r["rope_safety"] == NEAR(
        5 * 38e3 / (1560 * G)
    )
    assert r["power_start"] == NEAR((315 * G + (900 + 630 + 1215 + 30) * 0.5) * 1.05 / 0.8) and r[
        "travel_time"
    ] == NEAR(22)
    assert r["sheave_speed"] == NEAR(5) and r["sheave_torque"] * r["sheave_speed"] == NEAR(
        315 * G * 1.05
    )
    two = run("lift_hoist", roping="2:1", ropes=5, rope_force=[38, "kN"], sheave_d=mm(400), **p)
    assert two["rope_safety"] == NEAR(2 * r["rope_safety"]) and two["sheave_speed"] == NEAR(10) and two["sheave_torque"] == NEAR(r["sheave_torque"] / 2)  # fmt: skip  # noqa: E501
    assert "SLIP" in full("lift_hoist", groove_friction=0.1, **p)["formatted"] and not run("lift_hoist", ropes=2, rope_force=[30, "kN"], **p)["ok"]  # fmt: skip  # noqa: E501


def test_crane() -> None:
    p = dict(load=10_000, hook_mass=300, v_hoist=0.1, falls=4, drum_d=mm(300), efficiency=0.8)
    t = dict(crane_mass=8000, v_travel=0.5, wheels=4, driven=2, wheel_d=mm(300), axle_d=mm(60), rail_width=mm(40), slope=0.001, wind_force=200)  # fmt: skip  # noqa: E501
    r = run("crane_drives", **p, **t)
    weight = 10_300 * G
    assert r["hoist_power"] == NEAR(weight * 0.1 / 0.8) and r["rope_pull"] == NEAR(weight / 4 / 0.95) and r["rope_speed"] == NEAR(0.4)  # fmt: skip  # noqa: E501
    assert r["drum_speed"] == NEAR(0.4 / 0.15) and r["drum_torque"] == NEAR(r["rope_pull"] * 0.15) and r["brake_torque"] == NEAR(1.5 * weight / 4 * 0.15)  # fmt: skip  # noqa: E501
    roll = (0.01 * 0.06 + 1e-3) / 0.3 * 1.5
    steady = 18_300 * G * (roll + 0.001) + 200
    assert r["travel_force"] == NEAR(steady) and r["start_force"] == NEAR(steady + 1830 * 1.15) and r["travel_power"] == NEAR(steady * 0.5 / 0.8)  # fmt: skip  # noqa: E501
    assert r["grip_safety"] == NEAR(0.12 * 4000 * G / (8000 * G * roll + 8000 * 0.1 * 1.15)) and r[
        "start_time"
    ] == NEAR(5)
    assert r["start_power"] == NEAR(r["start_force"] * 0.5 / 0.8)
    most = (2000 + 2 * 10_300 / 4) * G
    # Hertz: cylinder on a plane, both of steel with nu 0.3
    width = math.sqrt(8 * most / 0.04 * 0.15 * (1 - 0.09) / (math.pi * 210e9) * 1)
    assert r["wheel_load"] == NEAR(most) and r["rail_pressure"] == NEAR(
        2 * most / (math.pi * 0.04 * width), rel=0.002
    )
    assert (
        not run("crane_drives", pressure_max=[400, "MPa"], **p, **t)["ok"]
        and not run("crane_drives", a=1.5, **p, **t)["ok"]
    )
    assert "Give v_hoist" in bad("crane_drives", load=1) and "at most wheels" in bad(
        "crane_drives", **p, **{**t, "driven": 5}
    )


def test_train() -> None:
    p = dict(mass=400e3, v=[72, "km/h"])
    r = run("train_run", gradient=12, curve_radius=400, a=0.1, driven_mass=80e3, **p)
    w = 400 * G
    assert r["rolling_force"] == NEAR(w * (1.5 + 0.006 * 72 + 2.5e-4 * 5184)) and r[
        "gradient_force"
    ] == NEAR(400e3 * G * 0.012)
    assert r["curve_force"] == NEAR(w * 650 / 345) and r["force_by_adhesion"] == NEAR(
        (7.5 / 116 + 0.161) * 80e3 * G
    )
    force = r["rolling_force"] + r["gradient_force"] + r["curve_force"] + 44e3
    assert r["tractive_force"] == NEAR(force) and r["power"] == NEAR(force * 20 / 0.85) and r["ok"]
    assert not run("train_run", gradient=40, driven_mass=40e3, **p)["ok"] and run("train_run", gradient=-5, **p)["gradient_force"] < 0  # fmt: skip  # noqa: E501
    assert run("train_run", curve_radius=200, **p)["curve_force"] == NEAR(w * 500 / 170) and "above 60" in bad("train_run", curve_radius=50, **p)  # fmt: skip  # noqa: E501


# ------------------------------------------------------------------ combustion and furnaces


def test_fuel_by_counting_atoms() -> None:
    x = dict(C=0.40, H=0.05, O=0.35, N=0.005, S=0.005, moisture=0.18, ash=0.01)
    r = run("fuel_analysis", excess_air=0.5, T_gas=deg(170), T_air=20, **x)
    c, h, o, n, s = 400 / 12.011, 50 / 1.008, 350 / 15.999, 5 / 14.007, 5 / 32.06  # mol for a kg
    o2 = c + h / 4 + s - o / 2
    assert r["air_least"] == NEAR(o2 / 0.21 * 22.414e-3, rel=1e-3)
    dry = c + s + n / 2 + 1.5 * o2 * 3.7619 + 0.5 * o2
    assert (
        r["CO2_dry"] == NEAR(c / dry)
        and r["O2_dry"] == NEAR(0.5 * o2 / dry)
        and r["smoke_dry"] == NEAR(dry * 22.414e-3)
    )
    assert r["CO2_max"] == NEAR(c / (dry - 0.5 * 4.7619 * o2), rel=1e-4) and r["CO2_mass"] == NEAR(
        c * 44.009e-3
    )
    # the mass that goes in comes out
    air_mass = 1.5 * o2 * (31.998e-3 + 3.7619 * 28.16e-3) + 0.0078 * 4.7619 * 1.5 * o2 * 18.015e-3
    smoke = c * 44.009e-3 + s * 64.06e-3 + 0.5 * o2 * 31.998e-3 + (n / 2 * 28.01e-3 + 1.5 * o2 * 3.7619 * 28.16e-3) + r["water_mass"]  # fmt: skip  # noqa: E501
    assert smoke == NEAR(0.99 + air_mass, rel=1e-3)
    back = run("fuel_analysis", O2_dry=r["O2_dry"], T_gas=deg(170), T_air=20, **x)
    assert back["excess_air"] == NEAR(0.5) and back["efficiency"] == NEAR(r["efficiency"])
    water = r["water_mass"] / 18.015e-3
    assert r["dew_point"] == NEAR(sat_p(water / (water + dry) * ATM / 1e6)[0] - 273.15)
    assert r["HHV"] - r["LHV"] == NEAR(2.442e6 * 0.63) and r["efficiency_HHV"] == NEAR(
        r["efficiency"] * r["LHV"] / r["HHV"]
    )


def test_fuel_heating_values_and_losses() -> None:
    # oil and hard coal: usual sheets say 42.7 and about 30 MJ/kg
    oil = run("fuel_analysis", C=0.86, H=0.13, S=0.01, excess_air=0.2, T_gas=deg(200))
    assert oil["LHV"] / 1e6 == NEAR(42.7, rel=0.02) and oil["CO2_max"] == NEAR(0.155, abs=0.004)
    # Siegert for oil: 0.68/(21 - O2) + 0.007 a degree
    assert oil["losses"]["smoke"] == NEAR(
        180 * (0.68 / (21 - 100 * oil["O2_dry"]) + 0.007) / 100, rel=0.05
    )
    p = dict(C=0.40, H=0.05, O=0.35, moisture=0.19, ash=0.01, LHV=[15, "MJ/kg"], T_gas=deg(170))
    r = run(
        "fuel_analysis", CO_ppm=1000, unburnt=0.01, shell_loss=0.02, fuel_flow=[36, "kg/h"], **p
    )
    dry = r["smoke_dry"] / 22.414e-3
    assert r["losses"]["carbon_monoxide"] == NEAR(1e-3 * dry * 283e3 / 15e6)
    assert r["efficiency"] == NEAR(1 - 0.03 - r["losses"]["carbon_monoxide"] - r["losses"]["smoke"]) and r["power_out"] == NEAR(150e3 * r["efficiency"])  # fmt: skip  # noqa: E501
    assert r["smoke_flow"] == NEAR(0.01 * r["smoke"] * 443.15 / 273.15) and r["power_in"] == NEAR(
        150e3
    )
    assert "not to 1" in bad("fuel_analysis", C=0.5) and "more oxygen" in bad("fuel_analysis", C=0.1, O=0.9) and "below 0.2" in bad("fuel_analysis", O2_dry=0.21, **p)  # fmt: skip  # noqa: E501


def test_furnace() -> None:
    walls = [
        {"area": 12, "layers": [[mm(230), 1.4, 2.0e6], [mm(115), 0.25, 6e5]]},
        {"area": 4, "layers": [[mm(300), 0.2]]},
    ]
    p = dict(
        charge_flow=[500, "kg/h"],
        cp=650,
        T_out=deg(850),
        T_inside=deg(950),
        walls=walls,
        T_ambient=25,
        h_outside=10,
    )
    r = run("furnace_balance", openings=0.05, latent=[100, "kJ/kg"], fuel_efficiency=0.5, **p)
    one = r["walls"][0]
    q = one["flux"]
    hot, mid, out = one["faces"]
    assert hot == NEAR(950) and q == NEAR(1.4 * (hot - mid) / 0.23) and q == NEAR(0.25 * (mid - out) / 0.115) and q == NEAR(10 * (out - 25))  # fmt: skip  # noqa: E501
    useful = 500 / 3600 * (650 * 830 + 1e5)
    shine = 0.05 * 5.670374e-8 * (1223.15**4 - 298.15**4)
    assert r["useful"] == NEAR(useful) and r["opening_loss"] == NEAR(shine, rel=1e-6) and r["wall_loss"] == NEAR(12 * q + 4 * r["walls"][1]["flux"])  # fmt: skip  # noqa: E501
    assert r["fuel_power"] == NEAR((useful + shine + r["wall_loss"]) / 0.5) and r[
        "efficiency"
    ] == NEAR(useful / r["fuel_power"])
    assert r["lining_heat"] == NEAR(
        12 * (0.23 * 2e6 * ((hot + mid) / 2 - 25) + 0.115 * 6e5 * ((mid + out) / 2 - 25))
    )
    assert r["shell_temperature"] == NEAR(max(out, r["walls"][1]["faces"][-1])) and r["energy_per_kg"] == NEAR(r["fuel_power"] * 7.2)  # fmt: skip  # noqa: E501
    piece = run(
        "furnace_balance",
        mass=10,
        surface=0.1,
        h_charge=200,
        lining_start=[5, "h"],
        fuel_efficiency=0.5,
        **p,
    )
    step = 20.0
    dt = piece["heating_time"] / 20_000
    for _ in range(20_000):
        step += dt * 20 * (950 - step) / 6500
    assert step == NEAR(850, abs=0.2) and piece["start_power"] == NEAR(
        piece["lining_heat"] / 18_000 / 0.5
    )
    assert "T_in below" in bad("furnace_balance", **{**p, "T_out": deg(1000)}) and "params.walls" in bad("furnace_balance", **{**p, "walls": 3})  # fmt: skip  # noqa: E501
    assert "forever" in bad("furnace_balance", mass=1, surface=1, h_charge=1, **{**p, "T_out": deg(950)}) and "walls 1" in bad("furnace_balance", **{**p, "walls": [{"area": 1}]})  # fmt: skip  # noqa: E501


# ------------------------------------------------------------------ steam, cold, towers


def test_steam_line() -> None:
    r = run(
        "steam_line",
        flow=0.5,
        pressure=[9, "bar"],
        length=80,
        fittings=8,
        loss=60,
        pipe_mass=900,
        warm_time=1800,
    )
    t, liquid, vapour = sat_p(0.9)
    rho = vapour["rho"]
    assert (
        r["density"] == NEAR(rho)
        and r["velocity"] == NEAR(25)
        and math.pi / 4 * r["D"] ** 2 * 25 * rho == NEAR(0.5)
    )
    latent = (vapour["h"] - liquid["h"]) * 1e3
    assert r["condensate"] == NEAR(4800 / latent) and r["condensate_start"] == NEAR(
        900 * 490 * (t - 293.15) / latent
    )
    assert r["trap_flow"] == NEAR(r["condensate_start"] / 900)
    mu = 1.49e-5  # saturated steam at 175 C
    f = brentq(lambda y: 1 / math.sqrt(y) + 2 * math.log10(1e-4 / r["D"] / 3.7 + 2.51 / (rho * 25 * r["D"] / mu) / math.sqrt(y)), 0.005, 0.1)  # fmt: skip  # noqa: E501
    assert r["pressure_drop"] == NEAR((f * 80 / r["D"] + 8) * rho * 625 / 2, rel=0.02)
    hot = run("steam_line", flow=0.5, pressure=[9, "bar"], T=deg(300), D=mm(80))
    assert hot["density"] == NEAR(state_pT(0.9, 573.15)["rho"]) and hot["velocity"] == NEAR(0.5 / hot["density"] / (math.pi / 4 * 0.0064))  # fmt: skip  # noqa: E501
    assert not run("steam_line", flow=0.5, pressure=[9, "bar"], D=mm(40))["ok"] and "boils at" in bad("steam_line", flow=1, pressure=[9, "bar"], T=deg(150))  # fmt: skip  # noqa: E501


def test_flash_steam() -> None:
    r = run("flash_steam", flow=0.3, pressure=[8, "bar"], pressure_after=[1.5, "bar"])
    before, (_, liquid, vapour) = sat_p(0.8)[1], sat_p(0.15)
    x = r["flash_share"]
    assert before["h"] == NEAR(x * vapour["h"] + (1 - x) * liquid["h"]) and r["steam"] + r[
        "liquid"
    ] == NEAR(0.3)
    volume = 0.3 * (x * vapour["v"] + (1 - x) * liquid["v"])
    assert (
        r["volume_flow"] == NEAR(volume)
        and math.pi / 4 * r["line_D"] ** 2 * 15 == NEAR(volume)
        and r["steam_volume_share"] > 0.99
    )
    assert r["heat"] == NEAR(0.3 * x * (vapour["h"] - liquid["h"]) * 1e3) and math.pi / 4 * r["separator_D"] ** 2 * 3 == NEAR(0.3 * x * vapour["v"])  # fmt: skip  # noqa: E501
    assert math.pi / 4 * r["liquid_D"] ** 2 == NEAR(r["liquid"] * liquid["v"])
    cooler = run(
        "flash_steam", flow=0.3, pressure=[8, "bar"], pressure_after=[1.5, "bar"], T=deg(130)
    )
    assert 0 < cooler["flash_share"] < x and run("flash_steam", flow=1, pressure=[8, "bar"], pressure_after=[1.5, "bar"], T=90)["flash_share"] == 0  # fmt: skip  # noqa: E501
    assert "below pressure" in bad("flash_steam", flow=1, pressure=2e5, pressure_after=3e5)


def test_cold_room() -> None:
    p = dict(
        size=[4, 3, 2.5],
        U=0.25,
        T_outside=30,
        people=2,
        lights=100,
        fans=150,
        respiration=20,
        hours=18,
        margin=1,
    )
    r = run("cold_room", T_inside=2, goods=500, T_goods=20, air_changes=10, **p)
    q = r["parts"]
    assert (
        q["walls"] == NEAR(0.25 * 59 * 28 * 86_400)
        and q["goods"] == NEAR(500 * 3600 * 18)
        and q["people"] == NEAR(540 * 3600)
    )
    assert (
        q["lights"] == NEAR(800 * 3600)
        and q["fans"] == NEAR(2700 * 3600)
        and q["respiration"] == NEAR(20 * 86_400)
    )
    # air: dry part and the water that freezes or drips
    wet = [
        0.622 * rh * sat_T(t + 273.15)[0] * 1e6 / (ATM - rh * sat_T(t + 273.15)[0] * 1e6)
        for rh, t in ((0.5, 30), (0.85, 2))
    ]
    gain = 1.006 * 28 + wet[0] * (2501 + 1.86 * 30) - wet[1] * (2501 + 1.86 * 2)
    assert q["air"] == NEAR(300 * ATM / (287.05 * 275.15) * gain * 1e3, rel=2e-3)
    assert r["heat_per_day"] == NEAR(sum(q.values())) and r["power"] == NEAR(r["heat_per_day"] / 64_800) and r["power_per_volume"] == NEAR(r["power"] / 30)  # fmt: skip  # noqa: E501
    deep = run("cold_room", T_inside=-20, goods=500, T_goods=20, goods_time=[12, "h"], **p)
    assert deep["parts"]["goods"] == NEAR(2 * 500 * (3600 * 21 + 2.5e5 + 1900 * 19)) and deep["air_changes"] == NEAR(70 / math.sqrt(30))  # fmt: skip  # noqa: E501
    assert run("cold_room", T_inside=-20, goods=500, T_goods=-10, **p)["parts"]["goods"] == NEAR(
        500 * 1900 * 10
    )
    assert "T_inside below" in bad("cold_room", T_inside=40, **p) and "three lengths" in bad("cold_room", T_inside=2, **{**p, "size": 3})  # fmt: skip  # noqa: E501
    assert "params.hours" in bad("cold_room", T_inside=2, **{**p, "hours": 30})


def test_cooling_tower() -> None:
    p = dict(flow=20, T_hot=35, T_cold=28, T_wet=22, T_dry=28, air_ratio=1.1)
    r = run("cooling_tower", cycles=5, drift=0.0005, **p)

    def sat(t: float) -> float:
        pw = sat_T(t + 273.15)[0] * 1e6
        return 1.006 * t + 0.622 * pw / (ATM - pw) * (2501 + 1.86 * t)

    h1 = sat(22)  # the wet bulb is almost a line of constant enthalpy
    merkel = quad(lambda t: 4.187 / (sat(t) - h1 - 4.187 * (t - 28) / 1.1), 28, 35)[0]
    assert r["merkel"] == NEAR(merkel, rel=0.01) and r["heat"] == NEAR(20 * 4187 * 7) and r["approach"] == NEAR(6) and r["air_flow"] == NEAR(22)  # fmt: skip  # noqa: E501
    assert sat(r["T_air_out"]) == NEAR(h1 + 4.187 * 7 / 1.1, rel=0.01)
    # most of the heat leaves as vapour
    assert 0.8 < r["evaporation"] * 2.43e6 / r["heat"] < 1 and r["evaporation"] / 20 == NEAR(
        0.0115, abs=0.001
    )
    assert r["purge"] == NEAR(r["evaporation"] / 4 - 0.01) and r["make_up"] == NEAR(
        r["evaporation"] * 1.25
    )
    assert not run("cooling_tower", **{**p, "T_cold": 23.5})["ok"] and "so little air" in bad("cooling_tower", **{**p, "air_ratio": 0.3})  # fmt: skip  # noqa: E501
    assert "below T_cold" in bad("cooling_tower", **{**p, "T_wet": 30}) and "above 1" in bad(
        "cooling_tower", cycles=1, **p
    )


def test_absorption() -> None:
    p = dict(cooling=200e3, T_heat=90, T_cold=5, T_sink=40)
    r = run("absorption_cooling", electric=[3, "kW"], COP=0.7, **p)
    # a Carnot engine that drives a Carnot refrigerator
    work = 1 - 313.15 / 363.15
    assert r["COP_ideal"] == NEAR(work * 278.15 / 35) and r["heat"] == NEAR(200e3 / 0.7) and r["rejected"] == NEAR(200e3 / 0.7 + 203e3)  # fmt: skip  # noqa: E501
    assert (
        run("absorption_cooling", **p)["COP"] == NEAR(r["COP_ideal"] / 2)
        and not run("absorption_cooling", COP=1.3, **p)["ok"]
    )
    assert "below T_sink" in bad("absorption_cooling", **{**p, "T_sink": 2})


# ------------------------------------------------------------------ dust, phase change, drying, exergy


def test_dust() -> None:
    p = dict(distance=mm(200), opening=0.04, capture_velocity=2, length=10, fittings=1)
    r = run("dust_exhaust", **p)
    q = 2 * (0.4 + 0.04)
    d = math.sqrt(q / 20 * 4 / math.pi)
    assert r["flow"] == NEAR(q) and r["duct_d"] == NEAR(d) and r["pressure"] == NEAR((2.5 + 0.0195 * 10 / d) * 240) and r["face_velocity"] == NEAR(22)  # fmt: skip  # noqa: E501
    assert run("dust_exhaust", flange=True, **p)["flow"] == NEAR(0.75 * q) and r[
        "fan_power"
    ] == NEAR(q * r["pressure"] / 0.6)
    c = run(
        "dust_exhaust",
        flow=0.88,
        cyclone_d=mm(650),
        particle_density=700,
        particle_d=[20, "um"],
        filter_drop=500,
        **p,
    )
    speed = 0.88 / (0.325 * 0.1625)
    # a grain of this size crosses the inlet width while it goes round
    cut = c["cut_diameter"]
    drift = cut**2 * (700 - 1.2) * speed**2 / (18 * 1.82e-5 * 0.325)
    assert drift * (2 * math.pi * 6 * 0.325 / speed) == NEAR(0.1625 / 2)
    assert cut == NEAR(math.sqrt(9 * 1.82e-5 * 0.1625 / (12 * math.pi * speed * 698.8))) and c["collected"] == NEAR(1 / (1 + (cut / 20e-6) ** 2))  # fmt: skip  # noqa: E501
    assert c["cyclone_drop"] == NEAR(8 * 0.6 * speed**2) and c["pressure"] == NEAR(r["pressure"] + c["cyclone_drop"] + 500) and c["ok"]  # fmt: skip  # noqa: E501
    assert not run("dust_exhaust", duct_velocity=8, **p)["ok"] and not run("dust_exhaust", flow=0.88, cyclone_d=mm(300), particle_density=700)["ok"]  # fmt: skip  # noqa: E501


def test_condensation() -> None:
    fluid = dict(rho_l=960, rho_v=0.6, mu=2.9e-4, k=0.677, cp=4216, h_fg=[2257, "kJ/kg"])
    r = run("phase_change", mode="plate", T_sat=100, T_wall=95, length=0.1, area=2, **fluid)
    latent = 2.257e6 + 0.68 * 4216 * 5
    # the film grows with the water that condenses above it
    grow = 4 * 2.9e-4 * 0.677 * 5 / (G * 960 * 959.4 * latent)
    mean = quad(lambda x: 0.677 / (grow * x) ** 0.25, 0, 0.1)[0] / 0.1
    assert r["film_reynolds"] < 30 or r["h"] > mean
    assert r["h"] == NEAR(
        mean * max(1, (4 * mean * 0.1 * 5 / latent / 2.9e-4 / 30) ** 0.11), rel=1e-3
    )
    assert r["heat_flux"] == NEAR(5 * r["h"]) and r["power"] == NEAR(2 * r["heat_flux"]) and r["condensate_per_area"] == NEAR(r["heat_flux"] / latent)  # fmt: skip  # noqa: E501
    tube = run("phase_change", mode="tube", T_sat=100, T_wall=95, d=mm(25), **fluid)
    assert tube["h"] == NEAR(
        0.729 * (G * 960 * 959.4 * 0.677**3 * latent / (2.9e-4 * 5 * 0.025)) ** 0.25
    )
    assert run("phase_change", mode="tube", T_sat=100, T_wall=95, d=mm(25), tubes_deep=8, **fluid)["h"] == NEAR(tube["h"] / math.sqrt(2))  # fmt: skip  # noqa: E501
    own = run("phase_change", mode="tube", T_sat=100, T_wall=95, d=mm(25))
    assert own["h"] == NEAR(tube["h"], rel=0.02)
    assert "T_wall below" in bad("phase_change", mode="plate", T_sat=100, length=1) and "20 to 200" in bad("phase_change", mode="plate", T_sat=5, T_wall=1, length=1)  # fmt: skip  # noqa: E501


def test_boiling() -> None:
    r = run("phase_change", mode="boiling", T_sat=100, T_wall=110)
    # handbooks: 1.1 MW/m2 for water at 1 atm, and about 140 kW/m2 at 10 K on a usual surface
    assert (
        r["critical_heat_flux"] == NEAR(1.11e6, rel=0.01)
        and r["heat_flux"] == NEAR(1.4e5, rel=0.05)
        and r["ok"]
    )
    back = run("phase_change", mode="boiling", T_sat=100, heat_flux=r["heat_flux"])
    assert back["superheat"] == NEAR(10) and back["h"] == NEAR(r["heat_flux"] / 10)
    assert run("phase_change", mode="boiling", T_sat=100, T_wall=120)["heat_flux"] == NEAR(8 * r["heat_flux"]) and not run("phase_change", mode="boiling", T_sat=100, T_wall=120)["ok"]  # fmt: skip  # noqa: E501
    given = run("phase_change", mode="boiling", T_sat=100, T_wall=110, sigma=0.0589)
    assert given["heat_flux"] == NEAR(r["heat_flux"], rel=0.005) and "give T_wall" in bad("phase_change", mode="boiling", T_sat=100)  # fmt: skip  # noqa: E501


def test_drying() -> None:
    p = dict(area=10, T_air=60, RH=0.1, h=20)
    r = run("drying", water=5, **p)
    wet = r["T_surface"]
    pw = sat_T(wet + 273.15)[0] * 1e6
    # heat that arrives with the air against the vapour that leaves (Lewis)
    w_air = 0.622 * 0.1 * sat_T(333.15)[0] * 1e6 / (ATM - 0.1 * sat_T(333.15)[0] * 1e6)
    assert 20 / 1030 * (0.622 * pw / (ATM - pw) - w_air) == NEAR(r["rate"], rel=0.06)
    assert r["rate"] == NEAR(20 * (60 - wet) / ((2501 - 2.36 * wet) * 1e3)) and r["time"] == NEAR(5 / (10 * r["rate"])) and r["power"] == NEAR(200 * (60 - wet))  # fmt: skip  # noqa: E501
    goods = dict(
        dry_mass=50,
        moisture_start=0.5,
        moisture_critical=0.2,
        moisture_end=0.08,
        moisture_balance=0.03,
    )
    t = run("drying", **goods, **p)
    x, clock, dt = 0.5, 0.0, 2.0
    while x > 0.08:
        x -= r["rate"] * 10 / 50 * min(1.0, (x - 0.03) / 0.17) * dt
        clock += dt
    assert t["time"] == NEAR(clock, rel=2e-3) and t["time_wet"] == NEAR(0.3 * 50 / (10 * r["rate"])) and t["time"] == NEAR(t["time_wet"] + t["time_falling"])  # fmt: skip  # noqa: E501
    assert run("drying", **{**goods, "moisture_end": 0.3}, **p)["time"] == NEAR(
        0.2 * 50 / (10 * r["rate"])
    )
    wind = run("drying", area=1, T_air=60, RH=0.1, v=2, length=1)
    assert wind["h"] == NEAR(0.664 * math.sqrt(2 / 1.6e-5) * 0.7 ** (1 / 3) * 0.027)
    fast = run("drying", area=1, T_air=60, RH=0.1, v=10, length=2)
    assert fast["h"] == NEAR((0.037 * 1.25e6**0.8 - 871) * 0.7 ** (1 / 3) * 0.0135)
    assert "moisture_balance below" in bad("drying", **{**goods, "moisture_end": 0.01}, **p)


def test_exergy() -> None:
    r = run("exergy", stream="water", pressure=[60, "bar"], T=deg(450), flow=10, T_0=20)
    hot, cold = state_pT(6.0, 723.15), state_pT(0.101325, 293.15)
    assert r["specific_exergy"] == NEAR((hot["h"] - cold["h"] - 293.15 * (hot["s"] - cold["s"])) * 1e3) and r["exergy"] == NEAR(10 * r["specific_exergy"])  # fmt: skip  # noqa: E501
    wet = run("exergy", stream="water", pressure=[10, "bar"], x=0.9)
    _, f, g = sat_p(1.0)
    assert wet["enthalpy"] == NEAR((f["h"] + 0.9 * (g["h"] - f["h"]) - cold["h"]) * 1e3)
    gas = run("exergy", stream="gas", pressure=ATM, T=deg(500), T_0=20)
    # small Carnot engines that cool the gas to the surroundings
    assert gas["specific_exergy"] == NEAR(
        quad(lambda t: 1005 * (1 - 293.15 / t), 293.15, 773.15)[0]
    )
    still = run("exergy", stream="gas", pressure=2 * ATM, T=20, T_0=20)
    assert still["specific_exergy"] == NEAR(287.05 * 293.15 * math.log(2))
    assert run("exergy", stream="heat", T_heat=90, power=100e3, T_0=20)["exergy"] == NEAR(
        100e3 * 70 / 363.15
    )
    assert run("exergy", stream="heat", T_heat=-10, power=1e3, T_0=20)["exergy"] == NEAR(1e3 * 30 / 263.15) and "0 to 1" in bad("exergy", stream="water", pressure=1e6, x=2)  # fmt: skip  # noqa: E501


# ------------------------------------------------------------------ fire


def test_fire_water() -> None:
    p = dict(density=[5, "mm/min"], area=144, head_area=12)
    r = run("fire_water", height=8, pipe_length=60, pipe_d=mm(80), duration=[30, "min"], **p)
    assert r["heads"] == 12 and r["head_flow"] * 6e4 == NEAR(60) and r["head_pressure"] == NEAR(0.5625e5) and r["flow"] * 6e4 == NEAR(720)  # fmt: skip  # noqa: E501
    # Hazen and Williams in SI
    lost = 10.67 * 0.012**1.852 / (120**1.852 * 0.08**4.8704) * 60 * 998 * G
    assert r["pipe_loss"] == NEAR(lost, rel=0.02) and r["tank"] == NEAR(21.6) and r["pump_pressure"] == NEAR(56_250 + 8 * 998 * G + r["pipe_loss"])  # fmt: skip  # noqa: E501
    assert r["pump_power"] == NEAR(0.012 * r["pump_pressure"] / 0.65) and r["pipe_velocity"] == NEAR(0.012 / (math.pi / 4 * 0.0064))  # fmt: skip  # noqa: E501
    weak = run("fire_water", **{**p, "density": [2, "mm/min"]})
    assert weak["head_pressure"] == NEAR(35e3) and weak["head_flow"] * 6e4 == NEAR(
        80 * math.sqrt(0.35)
    )
    both = run("fire_water", hydrants=3, hydrant_flow=[120, "L/min"], **p)
    assert (
        both["flow"] * 6e4 == NEAR(1080)
        and both["pump_pressure"] == NEAR(2e5)
        and "sprinklers" in bad("fire_water", height=3)
    )
    assert not run("fire_water", pipe_length=10, pipe_d=mm(32), **p)["ok"]


def test_fire_load() -> None:
    goods = [
        {"mass": 800, "LHV": [17.5, "MJ/kg"], "burning": 0.8},
        {"mass": 100, "LHV": [40, "MJ/kg"], "contained": 0.5},
    ]
    r = run("fire_load", materials=goods, area=60, risk=1.2, protection=0.9, openings=4, height=2)
    assert (
        r["energy"] == NEAR(11.2e9 + 2e9)
        and r["fire_load"] == NEAR(220e6)
        and r["design_load"] == NEAR(220e6 * 1.08)
    )
    assert r["wood_equivalent"] == NEAR(220 * 1.08 / 17.5) and r["power_by_air"] == NEAR(6e6 * math.sqrt(2)) and r["burning_time"] == NEAR(13.2e9 / r["power_by_air"])  # fmt: skip  # noqa: E501
    assert "params.materials" in bad("fire_load", materials=3, area=1) and np.isfinite(
        r["burning_time"]
    )


# ------------------------------------------------------------------ usual values and smaller results


def test_every_quantity_has_its_units() -> None:
    """A name of quantity without a table gave an internal error as soon as the unit was written."""
    import re

    from oce_math_mcp.tools import eng_base

    known = {k for v in vars(eng_base).values() if isinstance(v, dict) and "length" in v for k in v}
    known |= set(eng_base._EXTRA) | {"angle"}
    wrong = [
        (f.name, m[1], m[2])
        for f in (ROOT / "src/oce_math_mcp/tools").glob("eng_*.py")
        for m in re.finditer(
            r'(?:need|number|_opt)\(\s*[^()]*?,\s*"([^"]*)",\s*"([a-z_]+)"',
            f.read_text(encoding="utf-8"),
        )
        if m[2] not in known
    ]
    assert not wrong


def test_conveyors_usual_values() -> None:
    p = dict(flow=100, v=2, length=200, density=1000, width=1.0)
    r = run("belt_conveyor", lift=12, **p)
    same = run("belt_conveyor", lift=12, belt_mass=12, roller_mass=18, roller_length=0.38, resistance_factor=1.45, friction=0.02, **p)  # fmt: skip  # noqa: E501
    assert r["drive_force"] == NEAR(same["drive_force"]) and r["section"] == NEAR(same["section"])
    assert r["horizontal_length"] == NEAR(math.sqrt(200**2 - 144)) and r["filling"] == NEAR(
        100 / r["flow_max"]
    )
    thin = run("belt_conveyor", belt_strength=[30, "N/mm"], **{**p, "width": 0.8})
    assert thin["belt_pull_per_width"] == NEAR(thin["tight_tension"] / 0.8) and thin["belt_safety"] == NEAR(30e3 / thin["belt_pull_per_width"]) and not thin["ok"]  # fmt: skip  # noqa: E501
    assert run(
        "belt_conveyor",
        belt_strength=[30, "N/mm"],
        safety=thin["belt_safety"] * 0.99,
        **{**p, "width": 0.8},
    )["ok"]
    s = run("screw_conveyor", density=750, D=mm(250), pitch=mm(200), n=rpm(30), length=6)
    assert (
        s["goods_speed"] == NEAR(0.1)
        and s["tip_speed"] == NEAR(math.pi * 0.125)
        and s["torque"] == NEAR(s["power"] / math.pi)
    )
    steep = dict(density=750, D=mm(250), n=rpm(30), length=6)
    assert (
        run("screw_conveyor", lift=1.9, **steep)["ok"]
        and not run("screw_conveyor", lift=2.5, **steep)["ok"]
    )
    q = dict(
        item_mass=20, item_length=mm(400), roller_pitch=mm(100), roller_d=mm(50), roller_mass=0.8
    )
    assert run("roller_conveyor", **q)["drag"] == NEAR(
        run("roller_conveyor", axle_d=mm(12.5), **q)["drag"]
    )
    slope = run("roller_conveyor", slope_deg=4, **q)
    lean = math.radians(4)
    assert slope["acceleration"] == NEAR(G * math.sin(lean) - slope["drag"] / 20 * math.cos(lean))


def test_lifts_usual_values() -> None:
    p = dict(car_mass=900, load=630, v=2, travel=20, a=0.8)
    r = run("lift_hoist", sheave_d=mm(500), **p)
    assert r["travel_time"] == NEAR(10 + 2.5) and r["sheave_speed"] == NEAR(8) and r["motor_power"] == NEAR(2 * 315 * G * 1.05 / 0.8)  # fmt: skip  # noqa: E501
    assert r["power_start"] == NEAR(2 * (315 * G + 2745 * 0.8) * 1.05 / 0.8) and all(x["ok"] == (x["ratio"] <= r["traction_limit"]) for x in r["cases"])  # fmt: skip  # noqa: E501
    assert not run("lift_hoist", ropes=1, rope_force=1e9, **p)["ok"]
    t = dict(load=10_000, crane_mass=8000, v_travel=0.5, wheels=4, driven=2, wheel_d=mm(300))
    assert run("crane_drives", **t)["travel_force"] == NEAR(run("crane_drives", axle_d=mm(60), rolling_arm=mm(0.5), **t)["travel_force"])  # fmt: skip  # noqa: E501
    heavy = run(
        "pneumatic_conveying",
        flow=0.5,
        D=mm(100),
        length=40,
        particle_d=mm(3),
        particle_density=90_000,
        air_velocity=20,
    )
    assert heavy["solid_velocity"] == NEAR(4)


def test_heating_value_by_terms() -> None:
    base = dict(C=0.8, ash=0.2)
    low = run("fuel_analysis", **base)["LHV"]
    assert low == NEAR(0.8 * 34.8e6)
    for key, gain in (("H", 93.9), ("S", 10.5), ("N", 6.3), ("O", -10.8), ("moisture", -2.44)):
        assert run("fuel_analysis", **{**base, "ash": 0.1, key: 0.1})["LHV"] - low == NEAR(
            gain * 1e5
        )
    r = run("fuel_analysis", excess_air=0.5, T_gas=deg(200), T_air=20, **base)
    o2 = 800 / 12.011
    assert r["air"] == NEAR(1.5 * o2 * 4.7619 * 22.414e-3) and r["air"] == NEAR(
        1.5 * r["air_least"]
    )
    water = 0.0078 * 4.7619 * 1.5 * o2
    assert r["smoke"] - r["smoke_dry"] == NEAR(water * 22.414e-3)
    assert r["losses"]["smoke"] * r["LHV"] == NEAR(
        180 * (o2 * 41.0 + 3.7619 * 1.5 * o2 * 29.3 + 0.5 * o2 * 30 + water * 34.2)
    )
    assert (
        "not to 1" in bad("fuel_analysis", C=0.8, ash=0.15)
        and run("fuel_analysis", C=0.8, ash=0.19)["ok"]
    )


def test_steam_usual_values() -> None:
    hot = run("steam_line", flow=0.5, pressure=[9, "bar"], T=deg(300), D=mm(90), length=50)
    assert hot["T_saturation"] == NEAR(175.35, abs=0.02)
    rho, v = hot["density"], hot["velocity"]
    mu = 1.2e-5 * (573.15 / 373.15) ** 1.15
    f = (-1.8 * math.log10((1e-4 / 0.09 / 3.7) ** 1.11 + 6.9 * mu / (rho * v * 0.09))) ** -2
    assert hot["pressure_drop"] == NEAR(f * 50 / 0.09 * rho * v * v / 2)
    slow = run("steam_line", flow=1e-5, pressure=[2, "bar"], D=mm(50), length=10)
    mu = 1.2e-5 * ((slow["T_saturation"] + 273.15) / 373.15) ** 1.15
    assert slow["pressure_drop"] == NEAR(
        128 * mu * 10 * 1e-5 / slow["density"] / (math.pi * 0.05**4)
    )
    assert not run("steam_line", flow=0.5, pressure=[9, "bar"], D=mm(75), length=400)["ok"] and run("steam_line", flow=0.5, pressure=[9, "bar"], D=mm(75), length=40)["ok"]  # fmt: skip  # noqa: E501
    r = run("flash_steam", flow=0.3, pressure=[8, "bar"], pressure_after=[1.5, "bar"], v_liquid=0.5)
    assert math.pi / 4 * r["liquid_D"] ** 2 * 0.5 == NEAR(r["liquid"] * sat_p(0.15)[1]["v"])


def test_cold_usual_values() -> None:
    p = dict(size=[4, 3, 2.5], T_inside=2, T_outside=30)
    assert run("cold_room", **p)["heat_per_day"] == NEAR(1.1 * run("cold_room", margin=1, **p)["heat_per_day"]) and run("cold_room", **p)["evaporation_temperature"] == NEAR(-6)  # fmt: skip  # noqa: E501
    t = dict(flow=20, T_hot=35, T_cold=28, T_wet=22)
    r = run("cooling_tower", T_dry=30, **t)
    pw = sat_T(295.15)[0] * 1e6
    w = ((2501 - 2.326 * 22) * 0.622 * pw / (ATM - pw) - 1.006 * 8) / (
        2501 + 1.86 * 30 - 4.186 * 22
    )
    assert r["air_volume"] == NEAR(20 * 287.05 * 303.15 / ATM * (1 + 1.608 * w), rel=1e-3)
    assert run("cooling_tower", **t)["air_volume"] == NEAR(
        run("cooling_tower", T_dry=28, **t)["air_volume"]
    )
    fluid = dict(rho_l=900, rho_v=4, mu=1.6e-4, k=0.68, cp=4400, h_fg=[2048, "kJ/kg"])
    given = run("phase_change", mode="tube", T_sat=170, T_wall=160, d=mm(25), **fluid)
    own = run("phase_change", mode="tube", T_sat=170, T_wall=160, d=mm(25), tubes_deep=4)
    latent = 2.048e6 + 0.68 * 44_000
    assert given["film_reynolds"] == NEAR(2 * given["h"] * math.pi * 0.025 * 10 / (latent * 1.6e-4))
    assert own["h"] * 4 ** (1 / 6) == NEAR(given["h"], rel=0.03) and own["film_reynolds"] == NEAR(4 ** (5 / 6) * given["film_reynolds"], rel=0.04)  # fmt: skip  # noqa: E501
    sigma = 0.0424  # water at 170 C
    boil = run("phase_change", mode="boiling", T_sat=170, T_wall=178, sigma=sigma, **fluid)
    base = 1.6e-4 * 2.048e6 * math.sqrt(G * 896 / sigma)
    assert boil["heat_flux"] == NEAR(
        base * (4400 * 8 / (0.013 * 2.048e6 * 1.6e-4 * 4400 / 0.68)) ** 3
    )
    assert boil["critical_heat_flux"] == NEAR(0.131 * 2.048e6 * 2 * (sigma * G * 896) ** 0.25)
    d = run("drying", area=3, T_air=60, RH=0.1, h=20)
    assert d["evaporation"] == NEAR(3 * d["rate"]) and run("exergy", stream="heat", T_heat=90, power=1e5, T_0=20)["share"] == NEAR(70 / 363.15)  # fmt: skip  # noqa: E501
