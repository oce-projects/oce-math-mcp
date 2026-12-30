"""Surveying, boards, engines, vessels, forming, reliability, services and the operations added to old drawers (D158-D165).

Expected values: numerical integrals, simulations, exact limit cases, published examples; never the formula of the code again.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from tests.conftest import call
from tests.test_projects_d154 import bad, run


def warned(op: str, **params: object) -> str:
    return " ".join(call("eng_calc", operation=op, params=params)["warnings"])


# ---------------------------------------------------------------- surveying

A, F = 6378137.0, 1 / 298.257223563
E2 = F * (2 - F)


def _meridian(lat: float) -> float:
    t = np.linspace(0, math.radians(lat), 200_001)
    return float(np.trapezoid(A * (1 - E2) / (1 - E2 * np.sin(t) ** 2) ** 1.5, t))


def test_geodesic() -> None:
    north = run("geodesic", **{"from": [10, 20], "to": [55, 20]})
    assert north["distance"] == pytest.approx(_meridian(55) - _meridian(10), rel=1e-9)
    assert north["rhumb_distance"] == pytest.approx(north["distance"], rel=1e-9)
    equator = run("geodesic", **{"from": [0, 0], "to": [0, 30]})
    assert equator["distance"] == pytest.approx(A * math.radians(30), rel=1e-11)
    # Vincenty's own test: Flinders Peak to Buninyong, here on WGS84 (54,972.271 m, 306 52' 05.37")
    v = run(
        "geodesic",
        **{
            "from": [-37.95103341666667, 144.42486788888888],
            "to": [-37.65282113888889, 143.92649552777777],
        },
    )
    assert v["distance"] == pytest.approx(54972.271, abs=0.002)
    assert v["initial_bearing_deg"] == pytest.approx(306 + 52 / 60 + 5.37 / 3600, abs=1e-5)
    flat = run("geodesic", **{"from": [60, 0], "to": [60, 90]})
    assert flat["rhumb_distance"] == pytest.approx(
        A * 0.5 / math.sqrt(1 - E2 * 0.75) * math.pi / 2, rel=1e-9
    )
    assert flat["distance"] < flat["rhumb_distance"]


def test_utm() -> None:
    axis = run("map_projection", point=[45, 9])
    assert axis["zone"] == 32 and axis["easting"] == pytest.approx(500000, abs=1e-6)
    assert axis["northing"] == pytest.approx(0.9996 * _meridian(45), abs=1e-3)
    for lat, lon in ((45.4642, 9.19), (-33.9, 151.2), (70, -2.5)):
        u = run("map_projection", point=[lat, lon])
        back = run(
            "map_projection",
            zone=u["zone"],
            easting=u["easting"],
            northing=u["northing"],
            hemisphere=u["hemisphere"],
        )
        assert (back["latitude"], back["longitude"]) == pytest.approx((lat, lon), abs=1e-10)
    # scale of the projection against the geodesic, near the central meridian
    a, b = run("map_projection", point=[45, 9.0]), run("map_projection", point=[45.01, 9.0])
    assert (b["northing"] - a["northing"]) / 0.9996 == pytest.approx(
        run("geodesic", **{"from": [45, 9], "to": [45.01, 9]})["distance"], rel=1e-8
    )


def test_traverse_earthwork_area_air_tide() -> None:
    t = run("traverse", legs=[[100, 0], [80, 90], [100, 180], [80.4, 270]])
    assert t["misclosure_east"] == pytest.approx(-0.4) and t["points"][-1] == pytest.approx(
        [0, 0], abs=1e-12
    )
    assert run("traverse", legs=[[100, 0], [80, 100], [100, 200], [80, 300]], angle_unit="gon")[
        "area"
    ] == pytest.approx(8000)
    grid = run("earthwork", grid=[[12, 12, 12], [12, 12, 12]], cell_x=10, cell_y=5, level=10)
    assert grid["cut"] == pytest.approx(200) and grid["fill"] == 0
    mixed = run("earthwork", grid=[[11, 9], [11, 9]], cell_x=10, cell_y=10, level=10)
    assert mixed["cut"] == pytest.approx(25) == mixed["fill"]  # two wedges 5 m long
    assert run("weighted_area", rooms=[["a", 50, 1], ["b", 10, 0.3]])[
        "weighted_area"
    ] == pytest.approx(53)
    isa = run("standard_atmosphere", altitude=5000)
    assert isa["pressure"] == pytest.approx(54020, abs=5) and isa["density"] == pytest.approx(
        0.7361, abs=1e-4
    )
    assert run("standard_atmosphere", pressure=isa["pressure"])["altitude"] == pytest.approx(5000)
    tide = run(
        "tide_height",
        mean_level=2,
        constituents=[[1.5, [12, "h"], 0]],
        hours=24,
        depth_needed=2.5,
        chart_depth=0.5,
    )
    assert (tide["highest"], tide["lowest"]) == pytest.approx((3.5, 0.5))
    assert tide["share_of_time_passable"] == pytest.approx(0.5, abs=1e-3)


# ---------------------------------------------------------------- boards


def test_converters_balance_volt_seconds() -> None:
    for kind, vi, vo in (("buck", 12, 5), ("boost", 5, 12), ("buck_boost", 5, 12)):
        out = run("switching_converter", type=kind, V_in=vi, V_out=vo, I_out=1, f=1e5)
        d = out["duty"]
        on, off = {"buck": (vi - vo, vo), "boost": (vi, vo - vi), "buck_boost": (vi, vo)}[kind]
        assert on * d == pytest.approx(off * (1 - d))
        assert out["ripple_current"] == pytest.approx(0.3 * out["inductor_mean"])
        assert out["inductor_mean"] * (d if kind != "boost" else 1) * vi == pytest.approx(
            vo * 1 if kind != "buck" else vi * 1 * d
        )
    b = run(
        "switching_converter", type="buck", V_in=12, V_out=5, I_out=2, f=3e5, ripple_voltage=0.03
    )
    assert run(
        "switching_converter", type="buck", V_in=12, V_out=5, I_out=2, f=3e5, C=b["capacitance"]
    )["ripple_voltage"] == pytest.approx(0.03)
    assert "continuous conduction" in warned(
        "switching_converter", type="buck", V_in=12, V_out=5, I_out=0.01, f=1e5, L=1e-5
    )


def test_mosfet_track_and_impedance() -> None:
    m = run(
        "mosfet_losses",
        V=10,
        I=3,
        R_ds_on=0.1,
        duty=0.5,
        f=1e5,
        t_rise=1e-7,
        t_fall=1e-7,
        R_th=20,
        ambient=30,
    )
    assert (m["conduction"], m["switching"]) == pytest.approx((0.45, 0.3)) and m[
        "junction_temperature"
    ] == pytest.approx(45)
    t = run("pcb_track", I=2, dT=10, width=0.002, length=0.1)
    back = run("pcb_track", I=t["capacity"], dT=10)
    assert back["width_needed"] == pytest.approx(0.002)
    # IPC-2221 chart: 1 A, 10 K, outside, 1 oz: about 0.30 mm (11.8 mil)
    assert run("pcb_track", I=1, dT=10, thickness=34.8e-6)["width_needed"] == pytest.approx(
        0.30e-3, abs=0.005e-3
    )
    # a very wide line is a parallel-plate capacitor; in air any line runs at the speed of light
    wide = run("track_impedance", width=[1, "m"], height=0.001, eps_r=1)
    assert wide["impedance"] == pytest.approx(376.73 / 1000, rel=0.01) and wide[
        "speed"
    ] == pytest.approx(299792458)
    # classical table for alumina and FR4 lines: w/h = 1.9 with er 4.4 is close to 50 ohm
    assert run("track_impedance", width=1.9e-3, height=1e-3, eps_r=4.4)[
        "impedance"
    ] == pytest.approx(50, abs=1)
    z = run("track_impedance", height=2e-4, eps_r=4.3, Z0=50, thickness=35e-6)
    assert run("track_impedance", height=2e-4, eps_r=4.3, width=z["width"], thickness=35e-6)[
        "impedance"
    ] == pytest.approx(50)
    s = run("track_impedance", type="stripline", height=1e-3, width=1e-2, eps_r=4)
    assert s["impedance"] == pytest.approx(
        376.73 / 2 / (4 * (10 + 2 * math.log(2) / math.pi)), rel=1e-4
    )  # wide strip with fringing


def test_preferred_values_and_filter() -> None:
    assert run("preferred_value", value=0.0492)["nearest"] == pytest.approx(
        0.051 if abs(math.log(0.051 / 0.0492)) < abs(math.log(0.0492 / 0.047)) else 0.047
    )
    assert run("preferred_value", value=990, series="E12")["above"] == pytest.approx(1000)
    assert run("preferred_value", ratio=0.01)["error"] == pytest.approx(0, abs=1e-12)
    f = run("active_filter", f_cut=1000, C_2=1e-8, C_1=4.7e-8, Q=0.9)
    el = [
        {"type": "V", "nodes": ["in", "0"], "value": 1},
        {"type": "R", "nodes": ["in", "m"], "value": f["R1"]},
        {"type": "R", "nodes": ["m", "p"], "value": f["R2"]},
        {"type": "C", "nodes": ["m", "out"], "value": f["C_1"]},
        {"type": "C", "nodes": ["p", "0"], "value": f["C_2"]},
        {"type": "opamp", "nodes": ["p", "out", "out"]},
    ]
    gain, phase = run("circuit_solve", elements=el, f=1000)["voltages"]["out"]
    assert gain == pytest.approx(0.9) and phase == pytest.approx(-90)  # at the cutoff |H| = Q


def test_circuit_against_known_answers() -> None:
    bridge = [{"type": "V", "name": "V", "nodes": ["a", "0"], "value": 10}]
    for x, y, r in (
        ("a", "b", 100),
        ("a", "c", 200),
        ("b", "0", 200),
        ("c", "0", 100),
        ("b", "c", 50),
    ):
        bridge.append({"type": "R", "name": x + y, "nodes": [x, y], "value": r})
    out = run("circuit_solve", elements=bridge)
    v, i = out["voltages"], out["currents"]
    assert i["ab"] == pytest.approx(i["b0"] + i["bc"]) and i["ac"] + i["bc"] == pytest.approx(
        i["c0"]
    )
    assert v["b"] + v["c"] == pytest.approx(10)  # symmetry
    assert i["V"] == pytest.approx(-(i["ab"] + i["ac"]))
    src = run(
        "circuit_solve",
        elements=[
            {"type": "I", "nodes": ["0", "x"], "value": 0.002},
            {"type": "R", "nodes": ["x", "0"], "value": 1000},
        ],
    )
    assert src["voltages"]["x"] == pytest.approx(2)
    coil = [
        {"type": "V", "nodes": ["a", "0"], "value": 5},
        {"type": "L", "name": "L", "nodes": ["a", "b"], "value": 1},
        {"type": "R", "nodes": ["b", "0"], "value": 10},
    ]
    assert run("circuit_solve", elements=coil)["currents"]["L"] == pytest.approx(0.5)
    amp = [
        {"type": "V", "nodes": ["i", "0"], "value": 1},
        {"type": "vcvs", "nodes": ["o", "0", "i", "0"], "value": -3},
        {"type": "R", "nodes": ["o", "0"], "value": 1},
    ]
    assert run("circuit_solve", elements=amp)["voltages"]["o"] == pytest.approx(-3)
    assert "floats" in bad(
        "circuit_solve",
        elements=[
            {"type": "V", "nodes": ["a", "0"], "value": 1},
            {"type": "C", "nodes": ["b", "c"], "value": 1e-6},
        ],
    )
    assert "ground" in bad(
        "circuit_solve", elements=[{"type": "R", "nodes": ["b", "c"], "value": 1}]
    )


def test_noise_lines_antenna_bridge() -> None:
    n = run("amplifier_noise", R_source=1000, bandwidth=1, temperature=[300, "K"])
    assert n["input_density"] == pytest.approx(4.07e-9, rel=1e-3)
    pull = run("digital_line", mode="i2c_pullup", V=3.3, bus_capacitance=2e-10, rise_time=3e-7)
    rc = pull["r_max"] * 2e-10
    assert -rc * math.log(0.3) - -rc * math.log(0.7) == pytest.approx(3e-7)  # from 30 % to 70 %
    a = run("antenna", f=868e6, R=36, X=0)
    q = 2 * math.pi * 868e6
    z = 1 / (1j * q * a["match"]["shunt_C"] + 1 / (36 + 1j * q * a["match"]["series_L"]))
    assert z.real == pytest.approx(50) and z.imag == pytest.approx(0, abs=1e-9)
    assert run("antenna", f=1e8, R=100)["swr"] == pytest.approx(2)
    assert run("strain_bridge", V_ex=5, gauge_factor=2, strain=5e-4, bridge="full_bending")[
        "output"
    ] == pytest.approx(5e-3)
    assert run("strain_bridge", V_ex=5, gauge_factor=2, strain=5e-4)["output"] == pytest.approx(
        5 * 2 * 5e-4 / 4, rel=1e-3
    )


# ---------------------------------------------------------------- engines

ENGINE = {"bore": 0.039, "stroke": 0.0414, "rod": 0.078, "n": [7500, "rpm"]}


def test_engine_power_agrees_with_itself() -> None:
    a = run(
        "engine_power",
        bore=0.039,
        stroke=0.0414,
        n=[7500, "rpm"],
        volumetric_efficiency=0.8,
        brake_efficiency=0.24,
    )
    b = run("engine_power", bore=0.039, stroke=0.0414, n=[7500, "rpm"], bmep=a["bmep"])
    assert b["power"] == pytest.approx(a["power"])
    assert a["bmep"] * a["displacement"] / (4 * math.pi) == pytest.approx(a["torque"])
    assert a["fuel_flow"] * 43e6 * 0.24 == pytest.approx(a["power"])
    two = run("engine_power", bore=0.039, stroke=0.0414, n=[7500, "rpm"], bmep=5e5, strokes=2)
    assert two["power"] == pytest.approx(
        2 * run("engine_power", bore=0.039, stroke=0.0414, n=[7500, "rpm"], bmep=5e5)["power"]
    )


def test_cylinder_pressure_limits() -> None:
    """Almost instant combustion at the top and no heat loss: the Otto cycle."""
    out = run(
        "cylinder_pressure",
        **ENGINE,
        compression_ratio=10,
        ignition_deg=-0.5,
        duration_deg=1,
        heat_loss="no",
        wiebe_a=10,
    )
    otto = 1 - 10 ** (1 - 1.32)
    assert out["indicated_work"] / out["heat_released"] == pytest.approx(otto, rel=2e-3)
    p2 = 95e3 * 10**1.32
    vc = math.pi / 4 * 0.039**2 * 0.0414 / 9
    assert out["peak_pressure"] == pytest.approx(p2 + 0.32 * out["heat_released"] / vc, rel=5e-3)
    real = run("cylinder_pressure", **ENGINE, compression_ratio=10)
    assert (
        real["indicated_work"] < out["indicated_work"]
        and 0 < real["heat_to_walls"] < 0.4 * real["heat_released"]
    )


def test_crank_torque_gives_the_work_back() -> None:
    p = run("cylinder_pressure", **ENGINE, compression_ratio=10, points=360)
    t = run(
        "crank_torque", **ENGINE, curve=p["curve"], reciprocating_mass=0.11, speed_fluctuation=0.05
    )
    assert t["mean_torque"] * 4 * math.pi == pytest.approx(p["indicated_work"], rel=3e-3)
    w = 7500 * math.pi / 30
    assert t["flywheel_inertia"] * w * w * 0.05 == pytest.approx(t["energy_swing"])
    slider = run("linkage", mode="slider_crank", r=0.0207, l=0.078, angle_deg=0, rpm=7500)
    assert t["max_inertia_force"] == pytest.approx(0.11 * abs(slider["a"]), rel=1e-6)
    four = run("crank_torque", **ENGINE, curve=p["curve"], cylinders=4)
    assert four["mean_torque"] == pytest.approx(4 * t["mean_torque"], rel=1e-6)


def test_balance_of_known_engines() -> None:
    base = {
        "stroke": 0.08,
        "rod": 0.14,
        "n": [3000, "rpm"],
        "reciprocating_mass": 0.5,
        "cylinder_spacing": 0.09,
    }
    four = run("engine_balance", crank_angles=[0, 180, 180, 0], **base)
    assert four["first_order_force"] == 0 and four["first_order_couple"] == 0
    one = run("engine_balance", crank_angles=[0], **base)
    assert four["second_order_force"] == pytest.approx(4 * one["second_order_force"])
    six = run("engine_balance", crank_angles=[0, 120, 240, 240, 120, 0], **base)
    assert max(six[k] for k in six) == 0  # the straight six is perfectly balanced
    twin = run("engine_balance", crank_angles=[0, 180], **base)
    assert twin["first_order_force"] == 0 and twin["first_order_couple"] == pytest.approx(
        one["first_order_force"] * 0.09
    )


def test_valves_pipes_mixture() -> None:
    v = run("valve_train", lift=0.005, duration_deg=240, n=[6000, "rpm"], moving_mass=0.04)
    t = np.linspace(0, v["open_time"], 200_001)
    y = 0.005 * np.sin(math.pi * t / v["open_time"]) ** 2
    assert v["max_acceleration"] == pytest.approx(
        float(np.abs(np.gradient(np.gradient(y, t), t)[5:-5]).max()), rel=1e-3
    )
    f = run(
        "valve_train",
        lift=0.005,
        duration_deg=240,
        n=[6000, "rpm"],
        moving_mass=0.04,
        spring_rate=2e4,
    )
    at = run(
        "valve_train", lift=0.005, duration_deg=240, n=[f["float_rpm"], "rpm"], moving_mass=0.04
    )
    assert at["spring_force_needed"] == pytest.approx(f["spring_force"])
    pipe = run("pipe_tuning", kind="exhaust", n=[7500, "rpm"], exhaust_open_deg=50)
    assert run("pipe_tuning", kind="exhaust", length=pipe["length"], exhaust_open_deg=50)[
        "tuned_rpm"
    ] == pytest.approx(7500)
    # published stoichiometric ratios: methane 17.2, ethanol 9.0, octane 15.1
    for atoms, afr in (
        ({"C": 1, "H": 4}, 17.2),
        ({"C": 2, "H": 6, "O": 1}, 9.0),
        ({"C": 8, "H": 18}, 15.1),
    ):
        assert run("fuel_mixture", **atoms)["stoichiometric_afr"] == pytest.approx(afr, abs=0.06)
    lean = run("fuel_mixture", C=1, H=4, **{"lambda": 1.3})
    assert run("fuel_mixture", C=1, H=4, dry_o2=lean["dry_o2"])["lambda"] == pytest.approx(1.3)
    assert run("fuel_mixture", C=1, H=4)["dry_co2"] == pytest.approx(0.117, abs=0.001)


# ---------------------------------------------------------------- boats, aircraft, rockets


def test_box_barge() -> None:
    length, b, d, rho = 10.0, 3.0, 0.8, 1000.0
    out = run(
        "hull_stability",
        mass=rho * length * b * d,
        rho=rho,
        waterplane_inertia=length * b**3 / 12,
        KB=d / 2,
        KG=0.9,
        heel_deg=8,
    )
    # exact centre of buoyancy of a tilted box with vertical sides
    a = math.radians(8)
    y = np.linspace(-b / 2, b / 2, 200_001)
    h = d + y * math.tan(a)
    cy, cz = (
        np.trapezoid(y * h, y) / np.trapezoid(h, y),
        np.trapezoid(h * h / 2, y) / np.trapezoid(h, y),
    )
    assert out["GZ"] == pytest.approx(cy * math.cos(a) + (cz - 0.9) * math.sin(a), rel=1e-6)
    assert "unstable" in warned(
        "hull_stability", mass=24000, rho=1000, waterplane_inertia=22.5, KB=0.4, KG=2
    )


def test_resistance_propeller_anchor() -> None:
    r = run(
        "hull_resistance",
        speed=5,
        waterline_length=10,
        wetted_area=20,
        roughness_allowance=0,
        nu=1e-6,
    )
    assert r["friction_coefficient"] == pytest.approx(0.075 / (math.log10(5e7) - 2) ** 2)
    p = run("hull_resistance", mode="planing", mass=1800, power=85e3)
    assert run("hull_resistance", mode="planing", mass=1800, speed=p["speed"])[
        "power"
    ] == pytest.approx(85e3)
    d = run("propeller", mode="disc", thrust=900, D=0.33, v=4, rho=1025)
    assert run("propeller", mode="disc", power=d["ideal_power"], D=0.33, v=4, rho=1025)[
        "thrust"
    ] == pytest.approx(900)
    w, area = d["induced_speed"], math.pi / 4 * 0.33**2
    assert d["ideal_power"] == pytest.approx(
        0.5 * 1025 * area * (4 + w) * ((4 + 2 * w) ** 2 - 16)
    )  # kinetic energy given
    a = run("anchor_chain", depth=6, weight_per_length=12, horizontal_force=900)
    c = run("cable_catenary", mode="span_sag", H=2 * a["horizontal_distance"], sag=6, w=12)
    assert next(v for k, v in c.items() if k in ("T0",)) == pytest.approx(900, rel=1e-6)


def test_flight_optimum_is_an_optimum() -> None:
    base = {"mass": 450, "S": 12, "span": 9, "Cd0": 0.03}
    f = run("flight_performance", **base)
    drag = {
        v: run("flight_performance", speed=v, **base)["drag"]
        for v in (f["best_glide_speed"] * k for k in (0.98, 1, 1.02))
    }
    assert min(drag, key=lambda v: drag[v]) == pytest.approx(f["best_glide_speed"])
    assert min(drag.values()) == pytest.approx(f["min_drag"])
    level = run("flight_performance", CL_max=1.7, bank_deg=0, **base)["stall_speed"]
    assert run("flight_performance", CL_max=1.7, bank_deg=60, **base)[
        "stall_speed"
    ] == pytest.approx(level * math.sqrt(2))
    h = run("multirotor_hover", mass=2, rotors=4, D=0.25, figure_of_merit=1, drive_efficiency=1)
    one = run("propeller", mode="disc", thrust=h["thrust_per_rotor"], D=0.25, v=0, rho=1.225)
    assert h["electric_power"] == pytest.approx(4 * one["ideal_power"])


def test_rocket_without_air() -> None:
    m, p, thrust, tb = 1.0, 0.3, 60.0, 4.0
    r = run("rocket_flight", dry_mass=m, propellant_mass=p, thrust=thrust, burn_time=tb)
    c = thrust * tb / p
    vb = c * math.log((m + p) / m) - 9.80665 * tb
    s = m * tb / p  # height at burnout, integral of the rocket equation
    hb = c * tb * (1 - m / p * math.log((m + p) / m)) - 9.80665 * tb**2 / 2
    assert s > 0 and r["delta_v"] == pytest.approx(c * math.log(1.3))
    assert r["max_speed"] == pytest.approx(vb, rel=1e-3)
    assert r["apogee"] == pytest.approx(hb + vb**2 / (2 * 9.80665), rel=2e-3)
    assert (
        run(
            "rocket_flight",
            dry_mass=m,
            propellant_mass=p,
            thrust=thrust,
            burn_time=tb,
            Cd=0.5,
            diameter=0.08,
        )["apogee"]
        < r["apogee"]
    )
    assert "does not leave" in bad(
        "rocket_flight", dry_mass=1, propellant_mass=1, thrust=10, burn_time=1
    )


# ---------------------------------------------------------------- forming


def test_bend_is_the_length_of_the_neutral_line() -> None:
    b = run("sheet_bend", t=0.002, angle_deg=90, r=0.003, K=0.4, flanges=[0.05, 0.08])
    straight = 0.05 + 0.08 - 2 * 0.005
    assert b["flat_length"] == pytest.approx(straight + math.pi / 2 * (0.003 + 0.4 * 0.002))
    tangent = run(
        "sheet_bend",
        t=0.002,
        angle_deg=90,
        r=0.003,
        K=0.4,
        flanges=[0.045, 0.075],
        legs_to="tangent",
    )
    assert tangent["flat_length"] == pytest.approx(b["flat_length"])
    assert 0.3 < run("sheet_bend", t=0.002, angle_deg=90, r=0.002)["K"] < 0.35


def test_drawing_keeps_the_area() -> None:
    d = run("deep_drawing", d=0.06, h=0.08, t=0.001)
    assert math.pi / 4 * d["blank_diameter"] ** 2 == pytest.approx(
        math.pi / 4 * 0.06**2 + math.pi * 0.06 * 0.08
    )
    assert d["diameters"][-1] == 0.06 and d["draws"] == 3
    assert run("sheet_blanking", perimeter=0.1, t=0.002, Rm=4e8)["force"] == pytest.approx(64e3)


def test_cooling_time_against_the_whole_series() -> None:
    q = {
        "wall": 0.002,
        "melt_temperature": [230, "C"],
        "mold_temperature": 50,
        "eject_temperature": 90,
        "diffusivity": 9e-8,
    }
    t = run("injection_molding", **q)["cooling_time"]
    fo = 9e-8 * t / 0.002**2
    n = np.arange(200)
    centre = float(
        np.sum(
            4 / math.pi * (-1.0) ** n / (2 * n + 1) * np.exp(-((2 * n + 1) ** 2) * math.pi**2 * fo)
        )
    )
    assert 50 + 180 * centre == pytest.approx(90, abs=0.01)
    slab = run(
        "transient_slab",
        thickness=0.002,
        k=0.2,
        rho=1000,
        cp=0.2 / 1000 / 9e-8,
        T_initial=[230, "C"],
        left_temperature=50,
        right_temperature=50,
        time=t,
    )
    assert slab["middle"] == pytest.approx(90, abs=0.05)


def test_casting_welding_hardness_tool() -> None:
    c = run("casting", volume=0.001, surface=0.08, chvorinov=1.5e6)
    d = c["riser_diameter"]
    assert (math.pi / 4 * d**3) / (1.5 * math.pi * d**2) == pytest.approx(1.2 * c["modulus"])
    w = run(
        "welding_heat",
        U=25,
        I=200,
        speed=0.005,
        efficiency=1,
        composition={"C": 0.2, "Mn": 1.2, "Cr": 0.5, "Ni": 0.3},
    )
    assert w["heat_input"] == pytest.approx(1e6) and w["CE_IIW"] == pytest.approx(
        0.2 + 0.2 + 0.1 + 0.02
    )
    # thick plate against Rosenthal's solution: t8/5 = Q / (2 pi k) (1/(500 - T0) - 1/(800 - T0))
    t85 = run("welding_heat", U=25, I=200, speed=0.005, efficiency=1, thickness=0.1)["t8_5"]
    k = 1e6 / (2 * math.pi * t85) * (1 / 480 - 1 / 780)
    assert 20 < k < 45  # the conductivity of hot steel hidden in the formula, W/(m K)
    assert run("hardness_convert", HRC=50)["HV"] == pytest.approx(513)
    assert run("hardness_convert", HV=run("hardness_convert", HRC=43)["HV"])[
        "HRC"
    ] == pytest.approx(43)
    t = run("tool_deflection", d=0.01, overhang=0.04, F=100, core_ratio=1)
    beam = run(
        "beam_calc",
        support="cantilever",
        load="point",
        L=0.04,
        F=100,
        E=600e9,
        I=math.pi * 0.01**4 / 64,
    )
    assert t["deflection"] == pytest.approx(beam["f_max"])


# ---------------------------------------------------------------- reliability


def test_system_against_every_combination() -> None:
    r = [0.9, 0.8, 0.7]
    exact = sum(
        math.prod(x if k >> i & 1 else 1 - x for i, x in enumerate(r))
        for k in range(8)
        if bin(k).count("1") >= 2
    )
    assert run("system_reliability", block={"k": 2, "of": r})["reliability"] == pytest.approx(exact)
    nested = run(
        "system_reliability", block={"series": [0.99, {"parallel": [0.9, 0.9]}]}, common_cause=0.01
    )
    assert nested["reliability"] == pytest.approx(0.99 * 0.99 * 0.99)
    assert "larger" in bad("system_reliability", block={"k": 4, "of": r})


def test_component_and_availability() -> None:
    rng = np.random.default_rng(1)
    life = 12000 * rng.weibull(2.5, 400_000)
    out = run("component_reliability", shape=2.5, scale=12000, time=5000)
    assert out["mean_life"] == pytest.approx(life.mean(), rel=5e-3) and out[
        "reliability"
    ] == pytest.approx((life > 5000).mean(), abs=3e-3)
    zero = run("component_reliability", hours=1000, failures=0, confidence=0.9)["mtbf_lower"]
    assert math.exp(-1000 / zero) == pytest.approx(
        0.1
    )  # a worse part would have failed 9 times out of 10
    a = run("availability", mtbf=900, mttr=100, target=0.999)
    assert a["availability"] == pytest.approx(0.9) and a["units_in_parallel"] == 3


def test_spares_replacement_lot_line() -> None:
    s = run("spare_parts", mtbf=1000, units=1, period=3000, service_level=0.95)
    draws = np.random.default_rng(2).poisson(3, 400_000)
    assert (draws <= s["spares"]).mean() == pytest.approx(s["probability_enough"], abs=2e-3) and (
        draws <= s["spares"] - 1
    ).mean() < 0.95
    r = run("replacement_age", shape=3, scale=10000, cost_planned=200, cost_failure=1800)
    rng = np.random.default_rng(3)
    life = 10000 * rng.weibull(3, 400_000)
    cost = {
        t: (np.where(life < t, 1800, 200).mean()) / np.minimum(life, t).mean()
        for t in (0.7 * r["replace_at"], r["replace_at"], 1.4 * r["replace_at"])
    }
    assert min(cost, key=lambda t: cost[t]) == r["replace_at"] and cost[
        r["replace_at"]
    ] == pytest.approx(r["cost_rate"], rel=0.02)
    assert (
        run("replacement_age", shape=1, scale=100, cost_planned=1, cost_failure=10)["replace_at"]
        is None
    )
    q = run("inventory_lot", demand=12000, order_cost=60, unit_cost=8, holding_rate=0.2)
    total = lambda x: 12000 / x * 60 + x / 2 * 1.6  # noqa: E731
    assert total(q["lot"]) == pytest.approx(q["yearly_cost"]) and total(q["lot"] * 1.1) > q[
        "yearly_cost"
    ] < total(q["lot"] * 0.9)
    ln = run("line_cycle", available_time=27000, demand=450, task_times=[25, 40, 18, 32, 12])
    assert (
        ln["takt_time"] == 60
        and all(sum(x) <= 60 for x in ln["stations"])
        and sum(map(sum, ln["stations"])) == 127
    )


def test_two_channels_against_a_simulation() -> None:
    """Rates made large to see the failures: two channels, no diagnosis, no common cause."""
    out = run("safety_function", channels=2, mttf_d=100, dc=0, beta=0, mission_time=20)
    rng = np.random.default_rng(4)
    a, b = rng.exponential(100, (2, 4_000_000))
    both = (np.maximum(a, b) < 20).mean() / (20 * 8760)
    assert out["pfh_d"] == pytest.approx(
        both, rel=0.25
    )  # first order: a little above the exact value
    assert out["pfh_d"] > both
    assert [
        run("safety_function", pfh_parts=[x])["performance_level"]
        for x in (5e-5, 5e-6, 2e-6, 5e-7, 5e-8)
    ] == list("abcde")
    assert "never by this number alone" in warned("safety_function", pfh_parts=[1e-7])
    k = run(
        "backup_plan",
        data=[1, "TB"],
        daily_change=0.1,
        keep_fulls=2,
        daily_kept=10,
        rate=[100, "MB/s"],
        window=[1, "h"],
    )
    assert (
        k["space"] == pytest.approx(3e12)
        and k["full_hours"] == pytest.approx(1e4 / 3600)
        and k["fits_window"] is False
    )


# ---------------------------------------------------------------- building services


def test_heating() -> None:
    e = run("heat_emitter", power=1000, supply=75, **{"return": 65}, room=20)
    assert e["correction"] == pytest.approx((49.83 / 50) ** 1.3, rel=1e-4)
    h = run("heat_pump", source=0, sink=50, carnot_share=1)
    assert h["cop"] == pytest.approx(323.15 / 50)
    c = run("heat_pump", source=0, sink=50, carnot_share=1, mode="cooling")
    assert h["cop"] - c["cop"] == pytest.approx(1)
    s = run("heat_pump", bins=[[0, 100, 40], [10, 300, 40]], carnot_share=0.5)
    w = 100 / (0.5 * 313.15 / 40) + 300 / (0.5 * 313.15 / 30)
    assert s["electricity"] == pytest.approx(w)


def test_ducts_flues_vessel() -> None:
    d = run("air_duct", Q=0.2, D=0.25, L=10)
    pipe = run("fluid_pipe", D=0.25, L=10, Q=0.2, rho=1.2, mu=1.82e-5, eps=9e-5)
    assert d["pressure_drop"] == pytest.approx(pipe["dp_friction"], rel=5e-3)
    sized = run("air_duct", Q=0.2, friction=0.8)
    assert run("air_duct", Q=0.2, D=sized["diameter"])["friction_per_metre"] == pytest.approx(0.8)
    assert run("air_duct", Q=0.2, a=0.3, b=0.3)["equivalent_diameter"] == pytest.approx(
        1.093 * 0.3, rel=1e-3
    )
    f = run("chimney_draft", height=10, gas_temperature=[200, "C"], ambient=0)
    assert f["static_draft"] == pytest.approx(
        9.80665 * 10 * 101325 / 287.05 * (1 / 273.15 - 1 / 473.15)
    )
    v = run(
        "expansion_vessel",
        water_volume=0.2,
        fill_temperature=10,
        max_temperature=90,
        safety_valve=3e5,
    )
    assert v["expansion"] == pytest.approx(0.0355, abs=5e-4)  # EN 12828: 3.55 % at 90 C
    c = run("cooling_load", surfaces=[[100, 0.5]], outside=36, inside=26, people=2)
    assert c["total"] == pytest.approx(500 + 2 * 130)


def test_sun_on_a_tilted_plane() -> None:
    # tilted as much as the latitude, at the equinox: the sun crosses along the normal
    eq = run("solar_tilted", latitude=45, tilt_deg=45, day_of_year=81)
    assert eq["beam_ratio"] == pytest.approx(1 / math.cos(math.radians(45)), rel=2e-3)
    assert eq["day_length_hours"] == pytest.approx(12, abs=0.05)
    assert run("solar_tilted", latitude=45, tilt_deg=0, day_of_year=100)[
        "beam_ratio"
    ] == pytest.approx(1)
    south, north = (
        run("solar_tilted", latitude=-30, tilt_deg=30, day_of_year=172),
        run("solar_tilted", latitude=30, tilt_deg=30, day_of_year=354),
    )
    assert south["beam_ratio"] == pytest.approx(north["beam_ratio"], rel=5e-3)
    # H0 at 40 N on 21 June: about 11.6 kWh/m2 (published tables: 41.8 MJ/m2)
    assert run("solar_tilted", latitude=40, day_of_year=172)["extraterrestrial"] == pytest.approx(
        41.8e6 / 3600, rel=0.01
    )


def test_balances_conserve() -> None:
    rng = np.random.default_rng(5)
    a, b = rng.random(200).tolist(), rng.random(200).tolist()
    out = run(
        "energy_balance",
        production=a,
        consumption=b,
        battery=2,
        efficiency=1,
        start_share=0.5,
        min_share=0,
    )
    assert sum(a) + out["from_grid"] + 1 == pytest.approx(
        sum(b) + out["to_grid"] + out["battery_level"][-1]
    )
    assert min(out["battery_level"]) >= 0 and max(out["battery_level"]) <= 2
    none = run("energy_balance", production=a, consumption=b)
    assert none["from_grid"] == pytest.approx(sum(max(y - x, 0) for x, y in zip(a, b, strict=True)))
    t = run("tank_balance", inflow=a, outflow=b, capacity=1, start=0.5)
    assert 0.5 + sum(a) - t["overflow"] == pytest.approx(sum(b) - t["shortage"] + t["levels"][-1])
    enough = run("tank_balance", inflow=[5, 5, 5, 5], outflow=[0, 12, 6, 2])
    sized = run(
        "tank_balance",
        inflow=[5, 5, 5, 5],
        outflow=[0, 12, 6, 2],
        capacity=enough["volume_needed"],
        start=enough["start_needed"],
    )
    assert sized["shortage"] == 0 == sized["overflow"]
    r = run("rain_runoff", surfaces=[[1000, 1]], intensity=36, pipe_slope=0.01)
    assert r["peak_flow"] == pytest.approx(0.01)
    full = run(
        "open_channel",
        shape="circular",
        D=r["pipe_diameter"],
        n=0.011,
        S=0.01,
        y=r["pipe_diameter"] * 0.999999,
    )
    assert full["Q"] == pytest.approx(0.01, rel=1e-2)
    sc = run("solar_collector", area=2, irradiance=1000, fluid=15, ambient=15)
    assert sc["power"] == pytest.approx(0.78 * 2000)


# ---------------------------------------------------------------- operations added to old drawers


def test_pneumatics_valves_hammer() -> None:
    c = run("pneumatic_cylinder", D=0.05, d=0.02, stroke=0.2, p=101325 * 5)
    assert c["free_air_per_cycle"] == pytest.approx(6 * 0.2 * math.pi / 4 * (2 * 0.05**2 - 0.02**2))
    v = run("valve_flow", Kv=10, dp=4e5)
    assert v["flow"] * 3600 == pytest.approx(20)
    g1 = run("valve_flow", fluid="gas", Kv=1, p1=4e5, p2=2e5)["normal_flow"]
    g2 = run("valve_flow", fluid="gas", Kv=1, p1=4e5, p2=1e5)["normal_flow"]
    assert g1 == pytest.approx(g2, rel=1e-3)  # choked from half the pressure
    h = run("water_hammer", v=1, L=100, D=0.1, t_wall=[1, "m"], E=1e15)
    assert h["wave_speed"] == pytest.approx(math.sqrt(2.19e9 / 1000)) and h[
        "overpressure"
    ] == pytest.approx(1000 * h["wave_speed"])
    slow = run(
        "water_hammer",
        v=1,
        L=100,
        D=0.1,
        t_wall=[1, "m"],
        E=1e15,
        closing_time=h["critical_time"] * (1 + 1e-9),
    )
    assert slow["overpressure"] == pytest.approx(h["overpressure"])  # the two formulas meet


def test_pipe_network() -> None:
    n = run(
        "pipe_network",
        sources={"t": 30},
        nodes={"A": 0.002, "B": 0.003},
        pipes=[["t", "A", 100, 0.08], ["A", "B", 80, 0.06], ["t", "B", 120, 0.06]],
    )
    q = {(a, b): f for a, b, f, _ in n["flows"]}
    assert q["t", "A"] - q["A", "B"] == pytest.approx(0.002) and q["t", "B"] + q[
        "A", "B"
    ] == pytest.approx(0.003)
    for (a, b), ln, d in ((("t", "A"), 100, 0.08), (("t", "B"), 120, 0.06)):
        one = run("fluid_pipe", D=d, L=ln, Q=q[a, b], rho=1000, mu=1e-3, eps=1e-5)
        assert 30 - n["heads"][b] == pytest.approx(one["h_friction"], rel=5e-3)
    assert "not connected" in bad(
        "pipe_network", sources={"t": 30}, nodes={"A": 0, "B": 0}, pipes=[["A", "B", 1, 1]]
    )


def test_accumulator_cycle_slab_orbit() -> None:
    a = run("gas_accumulator", p1=100e5, p2=200e5, V0=0.01, process="isothermal", p0=90e5)
    k = (90e5 + 101325) * 0.01
    assert a["usable_volume"] == pytest.approx(k / (100e5 + 101325) - k / (200e5 + 101325))
    r = run("refrigeration_cycle", h1=400e3, h2=440e3, h3=240e3, cooling_power=5000)
    assert r["condenser_power"] == pytest.approx(r["evaporator_power"] + r["compressor_power"])
    wall = {
        "thickness": 0.1,
        "k": 1.5,
        "rho": 2200,
        "cp": 900,
        "T_initial": 20,
        "left_temperature": 100,
    }
    late = run("transient_slab", right_temperature=20, right_h=10, time=1e7, **wall)
    flux = 80 / (0.1 / 1.5 + 1 / 10)
    assert late["right"] == pytest.approx(20 + flux / 10, rel=1e-5)
    from scipy.special import erfc

    early = run("transient_slab", right_insulated="yes", time=300, nodes=400, **wall)
    x, t = next(q for q in early["profile"] if q[0] > 0.01)
    assert t == pytest.approx(20 + 80 * erfc(x / (2 * math.sqrt(1.5 / 2200 / 900 * 300))), abs=0.02)
    o = run("orbit_position", a=2.66e7, e=0.74, time_since_periapsis=7200)
    # areas: Kepler's second law, integrated from the anomaly found
    nu = np.linspace(0, math.radians(o["true_anomaly_deg"]), 400_001)
    p = 2.66e7 * (1 - 0.74**2)
    area = float(np.trapezoid((p / (1 + 0.74 * np.cos(nu))) ** 2 / 2, nu))
    assert area / (math.pi * 2.66e7**2 * math.sqrt(1 - 0.74**2)) == pytest.approx(
        7200 / o["period"], rel=1e-7
    )


def test_vehicles() -> None:
    car = {"mass": 1400, "cd": 0.3, "frontal_area": 2.2, "crr": 0.01}
    c = run("drive_cycle", speeds=[20] * 101, efficiency=1, air_density=1.2, **car)
    road = run("road_load", speed=20, air_density=1.2, **car)
    power = next(v for k, v in road.items() if "power" in k)
    assert c["wheel_energy"] / 100 == pytest.approx(power, rel=1e-3)
    stop = run(
        "drive_cycle",
        speeds=[0, 10, 0],
        mass=1000,
        cd=1e-9,
        frontal_area=1,
        crr=1e-9,
        efficiency=1,
        regeneration=1,
        rotational_mass_factor=1,
    )
    assert stop["energy"] == pytest.approx(0, abs=0.1)  # all the kinetic energy comes back
    b = run("vehicle_braking", speed=25, mu=0.8)
    assert b["braking_distance"] == pytest.approx(625 / (2 * 0.8 * 9.80665))
    geo = {"speed": 25, "mu": 0.8, "wheelbase": 2.6, "cg_height": 0.55, "front_share": 0.55}
    ideal = run("vehicle_braking", **geo)["ideal_front_share"]
    assert run("vehicle_braking", brake_front_share=ideal, **geo)["deceleration"] == pytest.approx(
        0.8 * 9.80665
    )
    assert "spins" in warned("vehicle_braking", brake_front_share=0.5, **geo)
    s = run("vehicle_cornering", radius=50, mu=0.8, track=1.5, cg_height=1)
    assert (
        s["slide_speed"] == pytest.approx(math.sqrt(0.8 * 9.80665 * 50))
        and s["rollover_speed"] < s["slide_speed"]
    )


def test_motors_and_installations() -> None:
    m = run("motor_constants", Kv=900, R=0.1, V=14.8, I0=0.6)
    best = m["best_current"]
    eff = [
        run("motor_constants", Kv=900, R=0.1, V=14.8, I0=0.6, I=best * k)["point"]["efficiency"]
        for k in (0.9, 1, 1.1)
    ]
    assert max(eff) == eff[1] == pytest.approx(m["best_efficiency"])
    dc = run("electric_machine", mode="dc_motor", V_m=14.8, R_m=0.1, k=m["Kt"], T_load=0)
    speed = next(v for k, v in dc.items() if "rpm" in k)
    assert run("motor_constants", Kv=900, R=0.1, V=14.8)["no_load_rpm"] == pytest.approx(speed)
    s = run(
        "pv_string", Voc=50, Vmp=40, V_max=1000, V_mppt_min=200, T_min=25, T_max=25, tolerance=0
    )
    assert (s["min_modules"], s["max_modules"]) == (5, 20)
    d = run("motor_starting", power=15000)
    y = run("motor_starting", power=15000, method="star_delta")
    assert d["starting_current"] == pytest.approx(3 * y["starting_current"])
    lt = run("lightning_risk", length=20, width=12, height=9, ground_flash_density=4)
    rng = np.random.default_rng(6)
    p = rng.uniform(-60, 60, (2, 1_000_000))
    gap = np.hypot(np.maximum(np.abs(p[0]) - 10, 0), np.maximum(np.abs(p[1]) - 6, 0))
    assert lt["collection_area"] == pytest.approx((gap < 27).mean() * 120**2, rel=5e-3)
    n = run(
        "demand_current", loads=[{"power": 3000, "cos_phi": 0.6}, {"power": 4000, "cos_phi": 1}]
    )
    assert n["apparent_power"] == pytest.approx(math.hypot(7000, 4000)) and n["breaker"] == 13


def test_kalman_fusion_spectrum() -> None:
    z = [2.1, 1.7, 2.4, 1.9, 2.2]
    k = run(
        "kalman_filter", F=[[1]], H=[[1]], Q=[[0]], R=[[4]], x0=[0], P0=[[1e12]], measurements=z
    )
    assert k["state"][0] == pytest.approx(np.mean(z)) and k["covariance"][0][0] == pytest.approx(
        4 / 5
    )
    line = [3 + 2 * t for t in range(1, 11)]
    fit = run(
        "kalman_filter",
        F=[[1, 1], [0, 1]],
        H=[[1, 0]],
        Q=[[0, 0], [0, 0]],
        R=[[1]],
        P0=[[1e9, 0], [0, 1e9]],
        measurements=line,
    )
    assert fit["state"] == pytest.approx([23, 2], abs=1e-4)
    x = np.arange(10.0)
    var = np.linalg.inv(np.array([[10, (x - 9).sum()], [(x - 9).sum(), ((x - 9) ** 2).sum()]]))
    assert np.array(fit["covariance"]) == pytest.approx(var, rel=1e-4)  # least squares
    f = run("sensor_fusion", values=[10, 12], deviations=[1, 1])
    assert f["value"] == 11 and f["deviation"] == pytest.approx(math.sqrt(0.5))
    n = np.arange(1000)
    s = run(
        "spectrum",
        samples=(
            5 + 3 * np.sin(2 * math.pi * 50 * n / 1000) + 0.5 * np.cos(2 * math.pi * 120 * n / 1000)
        ).tolist(),
        fs=1000,
        peaks=2,
    )
    assert (
        s["peaks"][0] == pytest.approx([50, 3])
        and s["peaks"][1] == pytest.approx([120, 0.5])
        and s["mean"] == pytest.approx(5)
    )


def test_cameras_and_colours() -> None:
    v = run("camera_view", sensor_width=0.01, pixels=1000, focal_length=0.02, distance=1)
    assert v["field_width"] == pytest.approx(0.49)  # similar triangles behind a thin lens
    k = {
        "fx": 1200,
        "cx": 640,
        "cy": 360,
        "k1": -0.1,
        "k2": 0.01,
        "rotation": [[0, -1, 0], [1, 0, 0], [0, 0, 1]],
        "translation": [0.1, 0, 2],
    }
    px = run("camera_project", points=[[0.3, -0.2, 1]], **k)
    assert run("camera_project", pixels=px["pixels"], depth=px["depths"][0], **k)["points"][
        0
    ] == pytest.approx([0.3, -0.2, 1])
    s = run("stereo_depth", focal_pixels=1000, baseline=0.1, disparity=20, disparity_error=0.01)
    assert s["depth"] == pytest.approx(5) and s["depth_error"] == pytest.approx(
        1000 * 0.1 / 19.99 - 5, rel=1e-3
    )
    red = run("color_convert", hex="#FF0000")
    assert red["lab"] == pytest.approx([53.24, 80.09, 67.20], abs=0.02) and red[
        "hsv"
    ] == pytest.approx([0, 1, 1])
    assert run("color_convert", lab=red["lab"])["hex"] == "#FF0000"
    assert run("color_convert", hex="000000", compare={"hex": "FFFFFF"})[
        "contrast_ratio"
    ] == pytest.approx(21)
    # pairs of the test data of Sharma, Wu and Dalal (2005)
    for a, b, d in (
        ([50, 2.6772, -79.7751], [50, 0, -82.7485], 2.0425),
        ([50, 2.5, 0], [73, 25, -18], 27.1492),
        ([50, -0.001, 2.49], [50, 0.0011, -2.49], 4.7461),
        ([2.0776, 0.0795, -1.135], [0.9033, -0.0636, -0.5514], 0.9082),
    ):
        assert run("color_convert", lab=a, compare={"lab": b})["delta_e_2000"] == pytest.approx(
            d, abs=1e-4
        )


def test_storage_networks_logic() -> None:
    r = run("raid_storage", level="6", disks=8, disk_size=[10, "TB"], disk_iops=100, read_share=0.5)
    assert r["usable"] == pytest.approx(60e12) and r["iops"] == pytest.approx(800 / 3.5)
    rng = np.random.default_rng(
        7
    )  # mirror with exaggerated rates: 2 disks, 10 % a year, rebuild 200 h
    lam = -math.log(0.9) / 8760
    first = rng.exponential(1 / (2 * lam), 3_000_000)
    lost = ((first < 8760) & (rng.exponential(1 / lam, 3_000_000) < 200)).mean()
    lost *= 2 * lam * 8760 / -math.expm1(-2 * lam * 8760)  # after a good rebuild it can start again
    got = run(
        "raid_storage",
        level="1",
        disks=2,
        disk_size=[7.2, "TB"],
        rebuild_rate=[10, "MB/s"],
        afr=0.1,
    )
    assert got["rebuild_hours"] == pytest.approx(200) and got[
        "data_loss_per_year"
    ] == pytest.approx(lost, rel=0.1)
    n = run("ip_subnet", network="198.18.2.77/20", hosts=[500, 100, 2], split=4)
    assert n["network"] == "198.18.0.0/20" and n["hosts"] == 4094 and len(n["subnets"]) == 4
    assert [x[1] for x in n["plan"]] == ["198.18.0.0/23", "198.18.2.0/25", "198.18.2.128/30"]
    assert "do not fit" in bad("ip_subnet", network="198.18.0.0/25", hosts=[100, 100])
    d = run("network_delay", bandwidth=[1, "Gbit/s"], rtt=0.08, window=[1, "MB"])
    assert d["throughput"] == pytest.approx(1e6 / 0.08) and d["limited_by"] == "the window"
    g = run("boolean_logic", expression="NOT (A AND B) XOR C", equals="(NOT A OR NOT B) XOR C")
    assert g["equivalent"] is True
    # the classic example of Quine-McCluskey: 4 variables, minterms 4 8 10 11 12 15, free 9 14
    q = run(
        "boolean_logic",
        variables=["A", "B", "C", "D"],
        minterms=[4, 8, 10, 11, 12, 15],
        dont_care=[9, 14],
    )
    back = run("boolean_logic", expression=q["simplified"])["minterms"]
    assert {4, 8, 10, 11, 12, 15} <= set(back) <= {4, 8, 9, 10, 11, 12, 14, 15} and q[
        "simplified"
    ].count("OR") == 2
    assert run("boolean_logic", expression="A OR NOT A")["always_true"] is True
    assert "not closed" in bad("boolean_logic", expression="(A AND B")
    assert "Unexpected" in bad("boolean_logic", expression="A.__class__")


def test_chains_interpolation_games() -> None:
    p = [[0.95, 0.04, 0.01], [0.3, 0.6, 0.1], [0.5, 0, 0.5]]
    m = run("markov_chain", P=p, start="s0", steps=500, target="s2")
    assert list(m["distribution"].values()) == pytest.approx(list(m["stationary"].values()))
    t = m["mean_steps_to_target"]
    assert t["s0"] == pytest.approx(1 + 0.95 * t["s0"] + 0.04 * t["s1"])
    walls = run("markov_chain", P=[[1, 0], [0, 1]])
    assert "stationary" not in walls and walls["absorbing"] == ["s0", "s1"]
    x = [0, 1, 2.5, 4, 5]
    cube = run(
        "interpolate",
        x=x,
        y=[a**3 - a for a in x],
        at=[0.5, 3.3],
        method="polynomial",
        derivative="yes",
    )
    assert cube["values"] == pytest.approx([-0.375, 3.3**3 - 3.3]) and cube[
        "derivatives"
    ] == pytest.approx([-0.25, 3 * 3.3**2 - 1])
    assert (
        max(run("interpolate", x=[0, 1, 2, 3], y=[0, 0, 1, 1], at=[0.5, 1.5, 2.5])["values"]) <= 1
    )
    assert "does not extrapolate" in bad("interpolate", x=[0, 1], y=[0, 1], at=2)
    g = run("game_matrix", payoff=[[3, -1], [-2, 1]])
    assert g["value"] == pytest.approx(1 / 7) and g["row_strategy"]["r1"] == pytest.approx(3 / 7)
    sexes = run("game_matrix", payoff=[[2, 0], [0, 1]], payoff_column=[[1, 0], [0, 2]])
    assert len(sexes["pure_equilibria"]) == 2 and sexes["mixed_equilibrium"]["rows"][
        0
    ] == pytest.approx(2 / 3)


def test_finance() -> None:
    p = run(
        "portfolio_risk",
        weights=[0.5, 0.5],
        returns=[0, 0],
        volatilities=[0.2, 0.2],
        correlations=[[1, -1], [-1, 1]],
    )
    assert p["volatility"] == pytest.approx(0, abs=1e-9)
    least = run(
        "portfolio_risk", optimise="least_risk", returns=[0.05, 0.05], volatilities=[0.1, 0.2]
    )
    assert least["weights"] == pytest.approx([0.8, 0.2], abs=1e-4)  # inverse variance
    v = run("portfolio_risk", weights=[1], returns=[0.1], volatilities=[0.2], value=1000)
    draws = -1000 * np.random.default_rng(8).normal(0.1, 0.2, 2_000_000)
    q = np.quantile(draws, 0.95)
    assert v["value_at_risk"] == pytest.approx(q, rel=5e-3) and v[
        "expected_shortfall"
    ] == pytest.approx(draws[draws > q].mean(), rel=5e-3)
    s = run(
        "scenario_simulation",
        start=1000,
        mean_return=0.05,
        volatility=0,
        years=10,
        contribution=100,
    )
    exact = 1000 * 1.05**10 + 100 * (1.05**10 - 1) / 0.05
    assert s["percentiles"]["p50"] == pytest.approx(exact) == s["mean"]
    r = run("scenario_simulation", start=1000, mean_return=0.05, volatility=0.15, years=10)
    assert r["mean"] == pytest.approx(1000 * 1.05**10, rel=0.02)
    h = run(
        "property_return",
        price=100000,
        yearly_rent=6000,
        loan=50000,
        loan_rate=0.04,
        loan_years=20,
        years=5,
    )
    assert h["monthly_payment"] == pytest.approx(302.99, abs=0.01)
    pay = 12 * h["monthly_payment"]
    npv = (
        -50000
        + sum((6000 - pay) / (1 + h["irr"]) ** k for k in range(1, 6))
        + (100000 - h["loan_left"]) / (1 + h["irr"]) ** 5
    )
    assert npv == pytest.approx(0, abs=1e-3)
    c = run("company_value", cash_flows=[100], wacc=0.1, terminal_growth=0.02)
    assert c["enterprise_value"] == pytest.approx(
        100 / 0.08
    )  # growing perpetuity from the first year


def test_chemistry() -> None:
    t = run(
        "titration",
        c_analyte=0.1,
        V_analyte=[25, "mL"],
        c_titrant=0.1,
        pKa=4.76,
        volumes=[[12.5, "mL"][0] * 1e-6],
    )
    assert t["half_way_pH"] == pytest.approx(4.76, abs=0.01) and t["equivalence_pH"][
        0
    ] == pytest.approx(8.73, abs=0.01)
    s = run(
        "titration", c_analyte=0.1, V_analyte=[25, "mL"], c_titrant=0.1, volumes=[0, 25e-6, 50e-6]
    )
    assert [x[1] for x in s["curve"]] == pytest.approx([1, 7, 14 + math.log10(0.1 / 3)], abs=1e-6)
    b = run("titration", kind="base", c_analyte=0.1, V_analyte=[25, "mL"], c_titrant=0.1, pKa=4.75)
    assert b["equivalence_pH"][0] == pytest.approx(5.28, abs=0.01)
    assert "unit" in bad("titration", c_analyte=0.1, V_analyte=25, c_titrant=0.1)
    d = {"alpha": 2.5, "x_feed": 0.5, "x_distillate": 0.95, "x_bottom": 0.05}
    many = run("distillation_stages", reflux=1e6, **d)
    assert many["stages"] == pytest.approx(many["minimum_stages"], abs=0.3)
    assert many["minimum_reflux"] == pytest.approx(
        (0.95 / 0.5 - 2.5 * 0.05 / 0.5) / 1.5
    )  # Underwood, boiling feed
    assert run("distillation_stages", reflux=1.12, **d)["stages"] > 20
    r = {"k": 0.002, "c0": 1000, "conversion": 0.9}
    one, plug = (
        run("chemical_reactor", type="stirred", **r)["time"],
        run("chemical_reactor", type="plug_flow", **r)["time"],
    )
    assert one == pytest.approx(9 / 0.002) and plug == pytest.approx(math.log(10) / 0.002)
    assert run("chemical_reactor", type="stirred_series", tanks=200, **r)["time"] == pytest.approx(
        plug, rel=0.01
    )
    second = run("chemical_reactor", type="batch", order=2, k=1e-5, c0=1000, time=300)[
        "concentration"
    ]
    assert second == pytest.approx(1 / (1 / 1000 + 1e-5 * 300))
    e = run(
        "chemical_equilibrium", coefficients={"N2O4": -1, "NO2": 2}, start={"N2O4": 0.1}, K=0.0046
    )["concentrations"]
    assert e["NO2"] ** 2 / e["N2O4"] == pytest.approx(0.0046) and 2 * e["N2O4"] + e[
        "NO2"
    ] == pytest.approx(0.2)
