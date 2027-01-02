"""Vehicles, batteries and renewable energy, level 22 (D131).

Expected values come from methods independent of the code's formulas:
- the top speed as a root of the power cubic by numpy.roots;
- the sun position from a rotation of the sun vector (equatorial to horizon frame);
- the Weibull mean power by numerical integration of 1/2 rho v^3 f(v);
- the best gear ratio by a scan of the output power;
- the compressed-air work by integrating p dV;
- hand-computed textbook figures.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.stats import weibull_min

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok

G0 = 9.80665


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_drawer_and_level_22() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "vehicle_energy")
    assert d.parent == "eng_calc" and len(d.ops) >= 12
    assert next(x for x in levels.LEVELS if x.number == 22).tools == (
        "vehicle_energy",
        "conveying_lifting",
    )


def test_road_load_forces_and_top_speed() -> None:
    r = run("road_load", mass=1500, cd=0.3, frontal_area=2.2, crr=0.012, grade=0.05, speed=[90, "km/h"],
            acceleration=0.5, rotational_mass_factor=1.05)  # fmt: skip
    v, th = 25.0, math.atan(0.05)
    assert r["force_aero"] == pytest.approx(0.5 * 1.225 * 0.3 * 2.2 * v * v)
    assert r["force_rolling"] == pytest.approx(0.012 * 1500 * G0 * math.cos(th))
    assert r["force_grade"] == pytest.approx(1500 * G0 * math.sin(th))
    assert r["force_inertia"] == pytest.approx(1.05 * 1500 * 0.5)
    total = r["force_aero"] + r["force_rolling"] + r["force_grade"] + r["force_inertia"]
    assert r["force_total"] == pytest.approx(total) and r["power_wheels"] == pytest.approx(
        total * v
    )
    t = run(
        "road_load",
        mass=1500,
        cd=0.3,
        frontal_area=2.2,
        crr=0.012,
        power=[100, "kW"],
        efficiency=0.9,
    )
    k3 = 0.5 * 1.225 * 0.3 * 2.2
    roots = np.roots([k3, 0, 0.012 * 1500 * G0, -90000])
    vr = max(x.real for x in roots if abs(x.imag) < 1e-9)
    assert t["top_speed"] == pytest.approx(vr, rel=1e-10)
    steep = run("road_load", mass=1000, cd=0.3, frontal_area=2, crr=0.01, grade=0.3, power=1000)
    th = math.atan(0.3)
    roots = np.roots(
        [0.5 * 1.225 * 0.6, 0, 1000 * G0 * (0.01 * math.cos(th) + math.sin(th)), -1000]
    )
    assert steep["top_speed"] == pytest.approx(
        max(x.real for x in roots if abs(x.imag) < 1e-9), rel=1e-10
    )
    dn = run("road_load", mass=1000, cd=0.3, frontal_area=2, grade=-0.1, speed=10, efficiency=0.8)
    assert dn["power_wheels"] < 0 and dn["power_source"] == pytest.approx(
        dn["power_wheels"] * 0.8
    )  # regeneration


def test_ev_range() -> None:
    r = run("ev_range", battery_energy=[60, "kWh"], usable_fraction=0.9, mass=1800, cd=0.25, frontal_area=2.3,
            crr=0.009, speed=[100, "km/h"], drivetrain_efficiency=0.88, auxiliary_power=[500, "W"])  # fmt: skip
    v = 100 / 3.6
    f = 0.5 * 1.225 * 0.25 * 2.3 * v * v + 0.009 * 1800 * G0
    cons = f / 0.88 + 500 / v
    assert r["consumption"] == pytest.approx(cons)
    assert r["range"] == pytest.approx(60 * 3.6e6 * 0.9 / cons) and r[
        "driving_time"
    ] == pytest.approx(r["range"] / v)
    c = run("ev_range", battery_energy=[50, "kWh"], consumption=0.15 * 3600)  # 150 Wh/km
    assert c["range"] == pytest.approx(50 / 0.15 * 1000) and c[
        "consumption_wh_per_km"
    ] == pytest.approx(150)


def test_battery_pack() -> None:
    r = run("battery_pack", cell_voltage=3.6, cell_capacity=5, series=96, parallel=4, cell_mass=[70, "g"],
            cell_resistance=[20, "mohm"], c_rate=2, peukert=1.1, rated_hours=20)  # fmt: skip
    assert (
        r["pack_voltage"] == pytest.approx(345.6)
        and r["pack_capacity_ah"] == 20
        and r["cells"] == 384
    )
    assert r["pack_energy_kwh"] == pytest.approx(345.6 * 20 / 1000)
    assert r["specific_energy_wh_per_kg"] == pytest.approx(3.6 * 5 / 0.07)
    assert r["current"] == pytest.approx(40) and r["ideal_time"] == pytest.approx(1800)
    rp = 0.02 * 96 / 4
    assert r["pack_resistance"] == pytest.approx(rp) and r["voltage_under_load"] == pytest.approx(
        345.6 - 40 * rp
    )
    assert r["loss_power"] == pytest.approx(40 * 40 * rp)
    assert r["peukert_time"] == pytest.approx(20 * (20 / (40 * 20)) ** 1.1 * 3600)
    i = run(
        "battery_pack",
        cell_voltage=3.6,
        cell_capacity=5,
        series=1,
        parallel=1,
        current=1,
        peukert=1.0,
    )
    assert i["peukert_time"] == pytest.approx(i["ideal_time"])  # k = 1: no loss
    assert "not both" in bad(
        "battery_pack", cell_voltage=3, cell_capacity=1, series=1, parallel=1, c_rate=1, current=1
    )


def _sun(lat: float, n: int, t: float) -> tuple[float, float]:
    dec = math.radians(23.45) * math.sin(2 * math.pi * (284 + n) / 365)
    h = math.radians(15 * (t - 12))
    s_eq = np.array(
        [math.cos(dec) * math.cos(h), -math.cos(dec) * math.sin(h), math.sin(dec)]
    )  # x to meridian, y east, z pole
    phi = math.radians(lat)
    # rotate about the east axis by (90 - phi): pole -> zenith
    up = math.sin(phi) * s_eq[2] + math.cos(phi) * s_eq[0]
    south = math.sin(phi) * s_eq[0] - math.cos(phi) * s_eq[2]
    east = s_eq[1]
    return math.degrees(math.asin(up)), math.degrees(math.atan2(-east, south))


@pytest.mark.parametrize(
    ("lat", "n", "t"),
    [(45.0, 172, 9.5), (45.0, 355, 15.25), (-33.9, 15, 7.0), (60, 80, 12.0), (10, 200, 17)],
)
def test_sun_position_against_vector_rotation(lat: float, n: int, t: float) -> None:
    r = run("solar_pv", mode="sun_position", latitude=lat, day_of_year=n, solar_time=t)
    alt, az = _sun(lat, n, t)
    assert r["altitude_deg"] == pytest.approx(alt, abs=1e-9)
    assert r["azimuth_deg"] == pytest.approx(az, abs=1e-8)


def test_sun_noon_and_day_length() -> None:
    r = run("solar_pv", mode="sun_position", latitude=45, day_of_year=172, solar_time=12)
    assert r["altitude_deg"] == pytest.approx(90 - 45 + r["declination_deg"], abs=1e-9)
    sr = r["sunrise_solar_time"]
    at = run("solar_pv", mode="sun_position", latitude=45, day_of_year=172, solar_time=sr)
    assert at["altitude_deg"] == pytest.approx(0, abs=1e-9) and r["day_length_h"] == pytest.approx(
        2 * (12 - sr)
    )


def test_pv_module_and_daily_energy() -> None:
    m = run(
        "solar_pv",
        mode="module",
        p_stc=400,
        gamma=-0.0035,
        noct=44,
        irradiance=800,
        ambient=30,
        area=1.9,
    )
    tc = 30 + (44 - 20) / 800 * 800
    assert m["cell_temperature_c"] == pytest.approx(tc)
    assert m["power"] == pytest.approx(400 * 0.8 * (1 - 0.0035 * (tc - 25)))
    assert m["efficiency"] == pytest.approx(m["power"] / (800 * 1.9))
    d = run(
        "solar_pv", mode="daily_energy", p_stc=[6, "kW"], peak_sun_hours=4.2, performance_ratio=0.78
    )
    assert d["energy_kwh"] == pytest.approx(6 * 4.2 * 0.78) and d[
        "annual_energy_kwh"
    ] == pytest.approx(6 * 4.2 * 0.78 * 365)


def test_wind_turbine() -> None:
    r = run("wind_turbine", diameter=100, wind_speed=10, cp=0.45, rpm=15)
    a = math.pi * 2500
    assert r["wind_power"] == pytest.approx(0.5 * 1.225 * a * 1000) and r["power"] == pytest.approx(
        0.45 * r["wind_power"]
    )
    w = 15 * 2 * math.pi / 60
    assert r["tip_speed_ratio"] == pytest.approx(w * 50 / 10) and r["torque"] == pytest.approx(
        r["power"] / w
    )
    k, c = 2.0, 8.0
    wb = run("wind_turbine", diameter=100, weibull_k=k, weibull_c=c, cp=0.4)
    dens, _ = quad(lambda v: 0.5 * 1.225 * v**3 * weibull_min.pdf(v, k, scale=c), 0, np.inf)
    assert wb["mean_power_density"] == pytest.approx(dens, rel=1e-8)
    assert wb["mean_wind_speed"] == pytest.approx(weibull_min.mean(k, scale=c))
    sea = run("wind_turbine", diameter=1, altitude=0, temperature=15)
    assert sea["air_density"] == pytest.approx(1.225, abs=2e-4)  # ISA sea level 1.2250 kg/m^3
    hi = run("wind_turbine", diameter=1, altitude=1000, temperature=8.5)
    assert hi["air_density"] == pytest.approx(
        1.1117, abs=2e-4
    )  # ISA at 1000 m: 1.1117 kg/m^3, 8.50 C
    assert "Betz" in bad("wind_turbine", diameter=10, wind_speed=5, cp=0.6)


def test_gear_motor() -> None:
    r = run(
        "gear_motor", stall_torque=2.0, no_load_speed=300, ratio=10, efficiency=0.9, load_torque=6
    )
    tm = 6 / 9
    wm = 300 * (1 - tm / 2)
    assert r["motor_torque"] == pytest.approx(tm) and r["output_speed"] == pytest.approx(wm / 10)
    assert r["output_power"] == pytest.approx(6 * wm / 10)
    ratios = np.linspace(3.5, 40, 200001)
    pw = 6 * 300 * (1 - 6 / (ratios * 0.9) / 2) / ratios
    assert r["ratio_for_max_power"] == pytest.approx(ratios[int(np.argmax(pw))], abs=2e-4)
    assert r["max_power_motor"] == pytest.approx(2 * 300 / 4)
    j = run("gear_motor", motor_inertia=1e-4, load_inertia=0.04)
    assert j["inertia_matched_ratio"] == pytest.approx(20.0)
    assert "stalls" in bad("gear_motor", stall_torque=1, no_load_speed=100, ratio=2, load_torque=3)


def test_energy_storage() -> None:
    f = run(
        "energy_storage",
        kind="flywheel",
        mass=100,
        radius=0.5,
        speed_max=[6000, "rpm"],
        speed_min=[3000, "rpm"],
    )
    w1, w0 = 6000 * 2 * math.pi / 60, 3000 * 2 * math.pi / 60
    assert f["inertia"] == pytest.approx(12.5) and f["energy"] == pytest.approx(
        0.5 * 12.5 * (w1 * w1 - w0 * w0)
    )
    assert f["depth_of_discharge"] == pytest.approx(0.75)
    ring = run("energy_storage", kind="flywheel", mass=100, radius=0.5, shape="ring", speed_max=100)
    assert ring["inertia"] == pytest.approx(25.0)
    h = run("energy_storage", kind="pumped_hydro", volume=1e6, head=300, efficiency=0.8)
    assert h["energy_kwh"] == pytest.approx(1000 * 1e6 * G0 * 300 * 0.8 / 3.6e6)
    c = run("energy_storage", kind="capacitor", capacitance=3000, voltage_max=2.7, voltage_min=1.35)
    assert c["energy"] == pytest.approx(0.5 * 3000 * (2.7**2 - 1.35**2)) and c[
        "usable_fraction"
    ] == pytest.approx(0.75)
    a = run("energy_storage", kind="compressed_air", volume=1, pressure=[200, "bar"])
    v_end = 200e5 / 101325
    work, _ = quad(lambda v: 200e5 * 1 / v, 1, v_end)  # isothermal p = p1 V1 / V
    assert a["energy"] == pytest.approx(work, rel=1e-10)
    assert "speed_min" in bad(
        "energy_storage", kind="flywheel", inertia=1, speed_max=10, speed_min=20
    )


def test_charging() -> None:
    r = run(
        "charging",
        energy=[75, "kWh"],
        power=[11, "kW"],
        efficiency=0.92,
        soc_start=0.2,
        soc_end=0.8,
        price=0.3,
    )
    stored = 75 * 0.6
    grid = stored / 0.92
    assert r["energy_stored"] == pytest.approx(stored * 3.6e6) and r[
        "energy_from_grid"
    ] == pytest.approx(grid * 3.6e6)
    assert r["time"] == pytest.approx(grid / 11 * 3600) and r["cost"] == pytest.approx(grid * 0.3)
    assert "soc_start" in bad("charging", energy=1, soc_start=0.9, soc_end=0.5)
