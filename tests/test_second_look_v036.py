"""Second look at the operations of 0.36.0: the outputs that deliberate errors in the formulas showed to be untested.

Every expected number is worked out again here from the physics or by another method (integration, search, balance), with inputs
different from the examples: offsets not zero, defaults written out, branches not used elsewhere.
"""

from __future__ import annotations

import json
import math

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.optimize import root_scalar

from tests.conftest import ROOT, call
from tests.test_projects_d154 import bad, run

G = 9.80665


def brentq(f: object, lo: float, hi: float) -> float:
    return float(root_scalar(f, bracket=(lo, hi), xtol=1e-14).root)


def near(x: float, rel: float = 1e-6) -> object:
    return pytest.approx(x, rel=rel)


# ---------------------------------------------------------------- shared, bearings and drives


def test_shared_outputs() -> None:
    s = run("stiffness_chain", stiffnesses={"a": 4e6}, force=10, mass=2)
    assert s["frequency"] == near(math.sqrt(4e6 / 2) / 6.283185307)
    d = run(
        "duty_cycle", segments=[[10, 6], [2, 18]], capacity=100, usable_fraction=0.5, life_target=48
    )
    assert (
        d["total"],
        d["runtime_hours"],
        d["runtime_days"],
        d["capacity_needed"],
    ) == pytest.approx((96, 12.5, 12.5 / 24, 192))
    t = run(
        "thermal_rise",
        power=100,
        resistance=0.5,
        capacity=1000,
        ambient=20,
        on_time=60,
        off_time=120,
        limit=80,
    )
    assert t["continuous_power"] == near(120) and t["valley_temperature"] < t[
        "peak_temperature"
    ] < t["steady_temperature"] == near(70)
    assert (t["valley_temperature"] - 20) / (t["peak_temperature"] - 20) == near(
        math.exp(-120 / 500)
    )
    m = run(
        "motor_selection",
        segments=[{"time": 1, "speed_start": 0, "speed_end": 20, "torque": 5}],
        load_inertia=1,
        motor_inertia=0.01,
        ratio=4,
    )
    assert (
        m["motor_speed"] == near(80)
        and m["peak_power"] == near((25 / 4 + 0.8) * 80)
        and m["inertia_ratio"] == near(1 / 16 / 0.01)
    )
    assert m["ratio_for_acceleration"] == near(10)


def test_reactions_away_from_the_origin() -> None:
    r = run(
        "shaft_reactions",
        support_a=0.1,
        support_b=0.5,
        forces=[{"x": 0.2, "y": -400, "z": 100, "moment_z": 8}, {"x": 0.7, "z": -50}],
    )
    ya, za = r["a_components"]
    yb, zb = r["b_components"]
    assert yb == near(100) and ya == near(300)
    assert zb * 0.4 + 100 * 0.1 + 8 - 50 * 0.6 == near(0, 1) or zb == near(30)
    assert za + zb + 100 - 50 == pytest.approx(0, abs=1e-9)
    # bending by integrating the shear, everywhere along the shaft
    x = np.linspace(0.1, 0.7, 600_001)
    my = 300 * (x - 0.1) - 400 * np.clip(x - 0.2, 0, None) + 100 * np.clip(x - 0.5, 0, None)
    mz = (
        za * (x - 0.1)
        + 100 * np.clip(x - 0.2, 0, None)
        - 8 * (x > 0.2)
        + zb * np.clip(x - 0.5, 0, None)
        - 0 * x
    )
    assert r["bending_max"] == near(float(np.hypot(my, mz).max()), 1e-4)


def test_bearing_drive_outputs() -> None:
    b = run(
        "bearing_spectrum",
        C=20000,
        C0=9000,
        segments=[[1000, 100, 0.5], [3000, 50, 0.5]],
        life_required=[1000, "h"],
    )
    assert b["static_safety"] == near(3) and run(
        "bearing_spectrum", C0=9000, static_load=4500, segments=[[1000, 100, 1]]
    )["static_safety"] == near(2)
    assert run("bearing_spectrum", C=b["C_required"], segments=[[1000, 100, 0.5], [3000, 50, 0.5]])[
        "life_hours"
    ] == near(1000)
    assert run("linear_motion", kind="guide", type="roller", C=2000, F=1000)["life_km"] == near(
        2 ** (10 / 3) * 100
    )
    g = run("worm_gear", m=0.004, z1=2, z2=40, d1=0.04, mu=0.05, P=500, n1=[1000, "rpm"])
    assert g["center_distance"] == near(0.1) and g["heat"] + g["T2"] * (
        1000 * math.pi / 30
    ) / 20 == near(500)
    assert g["sliding_speed"] == near(
        math.hypot(math.pi * 0.04 * 1000 / 60, 0.008 * math.pi * 1000 / 60)
    )
    v = run("bevel_gear", m=0.002, z1=15, z2=30, b=0.01, T1=5)
    assert (v["d1"], v["d2"]) == pytest.approx((0.03, 0.06)) and v["cone_distance"] == near(
        math.hypot(0.015, 0.03)
    )
    assert v["mean_diameter_1"] == near(0.03 - 0.01 * math.sin(math.atan(0.5))) and v[
        "tangential"
    ] == near(10 / v["mean_diameter_1"])
    r = run(
        "rope_drum",
        load=1000,
        parts=2,
        rope_diameter=0.01,
        drum_diameter=0.2,
        rope_length=20,
        drum_length=0.1,
    )
    assert r["rope_pull"] == near(1000 / (1 + 0.98) * 1.0, 1e-6) or r["rope_pull"] == near(
        1000 / 1.98
    )
    first, second = 10 * math.pi * 0.21, 10 * math.pi * 0.23
    third = 10 * math.pi * 0.25
    assert (
        first + second < 20 < first + second + third
        and r["layers"] == 3
        and r["turns_per_layer"] == 10
    )
    b = run(
        "bushing_wear",
        F=1000,
        d=0.02,
        L=0.01,
        n=[60, "rpm"],
        mu=0.1,
        wear_rate=1e-6,
        life_required=[100, "h"],
    )
    assert b["friction_power"] == near(b["friction_torque"] * 2 * math.pi) and b[
        "wear_at_life"
    ] * 10 == near(b["wear_per_1000_hours"])
    c = run(
        "chain_drive",
        pitch=0.01,
        z1=20,
        z2=40,
        n1=[300, "rpm"],
        P=500,
        service_factor=2,
        breaking_load=5000,
    )
    assert (
        c["speed"] == near(1)
        and c["pull"] == near(1000)
        and c["safety"] == near(5)
        and c["ratio"] == 2
    )
    assert any(
        "below 17" in w
        for w in call(
            "eng_calc", operation="chain_drive", params={"pitch": 0.01, "z1": 11, "z2": 30}
        )["warnings"]
    )
    assert not call(
        "eng_calc", operation="chain_drive", params={"pitch": 0.01, "z1": 19, "z2": 30}
    )["warnings"]


# ---------------------------------------------------------------- constructions


def test_constructions_outputs() -> None:
    b = run(
        "bearing_capacity",
        B=1,
        L=2,
        depth=1,
        gamma=20000,
        gamma_deep=10000,
        phi_deg=25,
        c=5000,
        N=2e5,
        H=3e4,
        gamma_R=2,
    )
    t, p = math.tan(math.radians(25)), math.radians(25)
    nq = math.exp(math.pi * t) * (1 + math.sin(p)) / (1 - math.sin(p))
    nc, ng = (nq - 1) / t, 2 * (nq - 1) * t
    sq, sg = 1 + 0.5 * math.sin(p), 0.85
    m = 2.5 / 1.5
    k = 1 - 3e4 / (2e5 + 2 * 5000 / t)
    iq, ig = k**m, k ** (m + 1)
    q = (
        5000 * nc * (sq * nq - 1) / (nq - 1) * (iq - (1 - iq) / (nc * t))
        + 20000 * nq * sq * iq
        + 0.5 * 10000 * ng * sg * ig
    )
    assert (
        b["bearing_capacity"] == near(q)
        and b["utilisation"] == near(2e5 / (q / 2 * 2))
        and b["capacity_force"] == near(q)
    )
    # a wall with the resultant outside the middle third: the triangle must carry the load
    w = run(
        "retaining_wall",
        weights=[[50000, 1.0]],
        thrust=20000,
        thrust_arm=1.5,
        B=1.6,
        mu=0.5,
        passive=5000,
    )
    x = (50000 - 30000) / 50000
    assert (
        w["resultant_from_toe"] == near(x)
        and w["max_pressure"] * 3 * x / 2 == near(50000)
        and w["sliding_safety"] == near(1.5)
    )
    in_core = run(
        "retaining_wall", weights=[[50000, 1.0]], thrust=5000, thrust_arm=1.5, B=1.6, mu=0.5
    )
    e = 0.8 - (50000 - 7500) / 50000
    assert in_core["max_pressure"] == near(50000 / 1.6 + 50000 * abs(e) / (1.6**2 / 6))
    lo = run(
        "concrete_section", b=1, d=0.2, A_s=1e-4, f_ck=25e6, f_yk=450e6, V=1e4
    )  # little steel: the minimum of the standard
    assert lo["V_Rd_c"] == near(0.035 * 2**1.5 * 5 * 1e6 * 0.2) and lo["shear_utilisation"] == near(
        1e4 / lo["V_Rd_c"]
    )
    assert lo["A_s_min"] == near(0.26 * 0.3 * 25 ** (2 / 3) / 450 * 0.2)
    f = run(
        "timber_beam", b=0.1, h=0.2, L=4, F=1000, f_mk=24e6, f_vk=4e6, k_mod=0.8, E=1e10, k_def=1
    )
    assert f["bending_stress"] == near(1000 / (0.1 * 0.04 / 6)) and f["shear_stress"] == near(
        1.5 * 500 / (0.67 * 0.02)
    )
    assert f["final_deflection"] == near(2 * 1000 * 64 / (48 * 1e10 * 0.1 * 0.008 / 12))
    small = run("timber_beam", b=0.1, h=0.1, L=1, F=1000, f_mk=24e6, f_vk=4e6, k_mod=1, gamma_M=1)
    assert small["f_md"] == near(24e6 * 1.5**0.2)
    a = run(
        "facade_anchors",
        wind_pressure=500,
        anchor_capacity=6000,
        spacing_x=2,
        spacing_y=4,
        height=10,
        width=12,
    )
    assert (a["force_per_anchor"], a["safety"], a["anchors"]) == pytest.approx((4000, 1.5, 15))
    ramp = run("stairs_ramp", height=0.6, run=8)
    assert (
        ramp["slope"] == near(0.075)
        and ramp["ramp_length"] == near(math.hypot(0.6, 8))
        and ramp["angle_deg"] == near(4.289, 1e-3)
    )
    s = run("soil_settlement", q=1e5, B=2, E_s=1e7, nu=0.25)
    assert s["settlement"] == near(1e5 * 2 * (1 - 0.0625) / 1e7 * 0.88)
    slope = run(
        "slope_stability", slope_deg=25, phi_deg=30, c=3000, gamma=20000, z=2, water_ratio=0.5
    )
    n, tau = 20000 * 2 * math.cos(math.radians(25)) ** 2, 20000 * 2 * math.sin(math.radians(50)) / 2
    u = 9810 * 1 * math.cos(math.radians(25)) ** 2
    assert slope["safety"] == near((3000 + (n - u) * math.tan(math.radians(30))) / tau)


# ---------------------------------------------------------------- maps


def test_maps_outputs() -> None:
    # far from the axis of the zone, where the high terms count: area element of the projection against the ellipsoid
    a = run("map_projection", point=[50, 15], zone=32)
    b = run("map_projection", point=[50.0001, 15], zone=32)
    c = run("map_projection", point=[50, 15.0001], zone=32)
    dn = (b["easting"] - a["easting"], b["northing"] - a["northing"])
    de = (c["easting"] - a["easting"], c["northing"] - a["northing"])
    north = run("geodesic", **{"from": [50, 15], "to": [50.0001, 15]})["distance"]
    east = run("geodesic", **{"from": [50, 15], "to": [50, 15.0001]})["distance"]
    assert math.hypot(*dn) / north == near(
        math.hypot(*de) / east, 2e-6
    )  # same scale in every direction
    assert dn[0] * de[0] + dn[1] * de[1] == pytest.approx(0, abs=2e-4)  # and right angles kept
    back = run("map_projection", zone=32, easting=a["easting"], northing=a["northing"])
    assert (back["latitude"], back["longitude"]) == pytest.approx((50, 15), abs=1e-9)
    west = run("map_projection", point=[-10, -179.5])
    assert west["zone"] == 1 and west["epsg"] == 32701
    assert "80 to 84" in bad("map_projection", point=[84.5, 0])
    long_way = run("geodesic", **{"from": [10, 170], "to": [10, -170]})
    assert long_way["distance"] == near(
        run("geodesic", **{"from": [10, 0], "to": [10, 20]})["distance"], 1e-12
    )
    t = run("traverse", legs=[[100, 0], [100, 90]], start=[10, 20], end=[111, 119])
    assert (t["misclosure_east"], t["misclosure_north"]) == pytest.approx((-1, 1)) and t[
        "precision"
    ] == near(200 / math.sqrt(2))
    assert t["points"][1] == pytest.approx([10.5, 119.5]) and t["points"][2] == pytest.approx(
        [111, 119]
    )
    e = run("earthwork", sections=[[0, 10, 0], [10, 20, 4]], swell=1.2, truck_volume=10)
    assert (e["cut"], e["fill"], e["loose_volume"], e["trucks"]) == pytest.approx(
        (150, 20, 180, 16)
    )
    tide = run(
        "tide_height", mean_level=2, constituents=[[1, [12, "h"], 90]], hours=24, time=[1, "h"]
    )
    assert [x[2] for x in tide["turns"]] == ["high", "low", "high", "low"] and tide["turns"][0][
        0
    ] == pytest.approx(2, abs=0.01)
    assert tide["height"] == near(2 + math.cos(math.radians(30 - 90)))


# ---------------------------------------------------------------- boards


def test_boards_outputs() -> None:
    b = run(
        "switching_converter",
        type="boost",
        V_in=5,
        V_out=10,
        I_out=1,
        f=1e5,
        L=2e-5,
        C=1e-4,
        esr=0.01,
        efficiency=0.9,
    )
    # current of the inductor, sampled over a cycle: the capacitor gives the load while the switch is on
    t = np.linspace(0, 1, 2_000_001)[:-1]
    ripple = 5 * 0.5 / (1e5 * 2e-5)
    il = np.where(
        t < 0.5, 2 - ripple / 2 + ripple * t / 0.5, 2 + ripple / 2 - ripple * (t - 0.5) / 0.5
    )
    ic = np.where(t < 0.5, -1, il - 1)
    assert b["capacitor_rms"] == near(float(np.sqrt((ic**2).mean())), 1e-4) and b[
        "inductor_rms"
    ] == near(float(np.sqrt((il**2).mean())), 1e-4)
    assert b["inductor_peak"] == near(float(il.max()), 1e-4) and b["input_current"] == near(
        10 / 5 / 0.9
    )
    assert b["ripple_voltage"] == near(1 * 0.5 / (1e5 * 1e-4) + 0.01 * il.max(), 1e-4)
    assert b["discontinuous_below"] == near(ripple / 2 / 2)
    m = run(
        "mosfet_losses", V=20, I=2, R_ds_on=0.05, f=2e5, Q_g=2e-8, V_gate=10, Q_rr=5e-8, C_oss=1e-10
    )
    assert (m["conduction"], m["gate"], m["recovery"], m["output_capacitance"]) == pytest.approx(
        (0.2, 0.04, 0.2, 0.004)
    )
    assert m["total"] == near(0.444)
    k = run(
        "pcb_track",
        I=3,
        dT=20,
        width=0.001,
        length=0.1,
        via_drill=0.0003,
        layer="inner",
        ambient=20,
    )
    assert run("pcb_track", I=3, dT=k["heating"], layer="inner")["width_needed"] == near(0.001)
    assert k["resistance"] == near(1.72e-8 * (1 + 0.00393 * k["heating"]) * 0.1 / 35e-9) and k[
        "power"
    ] == near(3 * k["voltage_drop"])
    assert run("pcb_track", I=1, dT=10, layer="inner")["area_needed"] == near(
        run("pcb_track", I=2, dT=10)["area_needed"]
    )
    z = run("track_impedance", width=3e-4, height=2e-4, eps_r=4, rise_time=6e-10)
    assert z["capacitance"] * z["inductance"] * z["speed"] ** 2 == near(1) and z[
        "critical_length"
    ] == near(1e-10 * z["speed"])
    listed = {
        "E6": [1.0, 1.5, 2.2, 3.3, 4.7, 6.8],
        "E12": [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2],
    }
    extra = [1.1, 1.3, 1.6, 2.0, 2.4, 3.0, 3.6, 4.3, 5.1, 6.2, 7.5, 9.1]
    listed["E24"] = sorted(listed["E12"] + extra)
    listed["E96"] = [1.02, 2.49, 4.99, 9.76]
    for name, values in listed.items():
        for v in values:
            assert run("preferred_value", value=v * 1000, series=name)["nearest"] == near(
                v * 1000, 1e-9
            ), (name, v)
    n = run(
        "amplifier_noise",
        R_source=2000,
        R_feedback=9000,
        R_ground=1000,
        e_n=4,
        i_n=2,
        bandwidth=100,
        temperature=[290, "K"],
    )
    parts = [
        4 * 1.380649e-23 * 290 * 2000,
        4 * 1.380649e-23 * 290 * 900,
        16e-18,
        4e-24 * (2000**2 + 900**2),
    ]
    assert n["input_density"] == near(math.sqrt(sum(parts))) and n["output_noise"] == near(
        math.sqrt(sum(parts) * 100) * 10
    )
    u = run("digital_line", mode="uart", clock=1e6, baud=9600)
    assert (
        u["register_divider"] == 7
        and u["real_baud"] == near(1e6 / 112)
        and u["error"] == near(1e6 / 112 / 9600 - 1)
    )
    a = run("antenna", f=3e8, R=75, power=1, distance=5)
    assert (
        a["reflection"] == near(0.2)
        and a["return_loss_db"] == near(20 * math.log10(5))
        and a["mismatch_loss_db"] == near(-10 * math.log10(0.96))
    )
    assert a["field"] ** 2 / 376.730313668 * 4 * math.pi * 25 == near(10**0.215)
    s = run("strain_bridge", V_ex=10, rated_output=2, bits=16, V_ref=2.5, gain=100, capacity=1000)
    assert s["counts"] == near(0.02 / (0.025 / 65536)) and s["resolution"] == near(
        1000 / s["counts"]
    )


# ---------------------------------------------------------------- engines


def test_engine_outputs() -> None:
    p = run(
        "engine_power",
        bore=0.08,
        stroke=0.09,
        cylinders=4,
        n=[6000, "rpm"],
        power=80e3,
        volumetric_efficiency=0.9,
        afr=13,
        compression_ratio=11,
    )
    vd = math.pi / 4 * 0.08**2 * 0.09 * 4
    assert (
        p["displacement_cm3"] == near(vd * 1e6)
        and p["piston_speed"] == near(18)
        and p["chamber_volume"] == near(vd / 40)
    )
    air = 0.9 * 1.184 * vd * 50
    assert (
        p["air_flow"] == near(air)
        and p["brake_efficiency"] == near(80e3 / (air / 13 * 43e6))
        and p["specific_consumption"] == near(air / 13 / 80 * 3.6e6)
    )
    assert p["power_per_litre"] == near(80 / (vd * 1000)) and p["torque"] == near(
        80e3 / (200 * math.pi)
    )
    base = {"bore": 0.08, "stroke": 0.09, "rod": 0.15, "compression_ratio": 10, "n": [3000, "rpm"]}
    # the same equation integrated by another solver, without heat loss
    mine = run("cylinder_pressure", heat_loss="no", points=360, **base)
    r, area = 0.045, math.pi / 4 * 0.08**2
    vs = area * 0.09
    vc = vs / 9
    mass = 95e3 * (vs + vc) / (287 * 330)
    heat = mass / 15.7 * 43e6 * 0.9

    def vol(d: float) -> float:
        a = math.radians(d)
        return vc + area * (
            r * (1 - math.cos(a)) + 0.15 - math.sqrt(0.15**2 - (r * math.sin(a)) ** 2)
        )

    def burnt(d: float) -> float:
        x = min(max((d + 20) / 50, 0), 1)
        return heat * (1 - math.exp(-5 * x**3))

    def rate(d: float, y: np.ndarray) -> list[float]:
        dv, dq = (vol(d + 1e-4) - vol(d - 1e-4)) / 2e-4, (burnt(d + 1e-4) - burnt(d - 1e-4)) / 2e-4
        return [(0.32 * dq - 1.32 * y[0] * dv) / vol(d)]

    sol = solve_ivp(rate, (-180, 180), [95e3], max_step=0.25, rtol=1e-9, atol=1, dense_output=True)
    for d, v in mine["curve"][::40]:
        assert v == near(float(sol.sol(d)[0]), 2e-3)
    assert mine["heat_released"] == near(heat) and mine["imep"] == near(mine["indicated_work"] / vs)
    assert (
        mine["indicated_efficiency"] == near(mine["indicated_work"] / (heat / 0.9))
        and mine["heat_to_walls"] == 0
    )
    d = np.linspace(-180, 180, 7201)
    temp = sol.sol(d)[0] * np.array([vol(x) for x in d]) / (mass * 287)
    assert mine["peak_temperature"] == near(float(temp.max()), 2e-3)
    # inertia alone does no work in a cycle, and its torque follows the second difference of the position
    flat = [[-180, 101325], [0, 101325], [180, 101325]]
    q = run(
        "crank_torque",
        bore=0.08,
        stroke=0.09,
        rod=0.15,
        n=[3000, "rpm"],
        curve=flat,
        reciprocating_mass=0.5,
    )
    assert q["mean_torque"] == pytest.approx(0, abs=1e-9) and q["max_gas_force"] == pytest.approx(
        0, abs=1e-9
    )
    w = 100 * math.pi
    a = np.radians(np.arange(0, 720, 0.5))

    def x(z: np.ndarray) -> np.ndarray:
        return 0.045 * (1 - np.cos(z)) + 0.15 - np.sqrt(0.15**2 - (0.045 * np.sin(z)) ** 2)

    e = 1e-4
    vel, acc = (x(a + e) - x(a - e)) / (2 * e), (x(a + e) - 2 * x(a) + x(a - e)) / e**2
    assert q["max_torque"] == near(float((-0.5 * w * w * acc * vel).max()), 1e-5)
    v = run(
        "valve_train",
        lift=0.01,
        duration_deg=250,
        n=[6000, "rpm"],
        valve_diameter=0.035,
        stem_diameter=0.006,
        seat_deg=45,
        bore=0.08,
        stroke=0.09,
    )
    s = np.linspace(0, 1, 200_001)
    passage = np.minimum(
        math.pi * 0.035 * 0.01 * np.sin(math.pi * s) ** 2 * math.sqrt(0.5),
        math.pi / 4 * (0.035**2 - 0.006**2),
    )
    assert v["mean_area"] == near(float(passage.mean()), 1e-4) and v["curtain_area"] == near(
        float(passage.max())
    )
    assert v["inlet_mach_index"] == near((80 / 35) ** 2 * 18 / (0.4 * 343)) and v[
        "open_time"
    ] == near(250 / 360 / 100)
    h = run("pipe_tuning", kind="intake_helmholtz", area=1e-3, length=0.3, volume=3e-4)
    c = math.sqrt(1.4 * 287 * 310)
    assert h["frequency"] == near(c / (2 * math.pi) * math.sqrt(1e-3 / (0.3 * 3e-4))) and h[
        "tuned_rpm"
    ] * 2.1 / 60 == near(h["frequency"])
    i = run("pipe_tuning", kind="intake_wave", n=[6000, "rpm"], harmonic=2)
    assert i["length"] == near(
        c * (0.25 / 100) / 4
    )  # a quarter of a turn, two trips there and back
    f = run(
        "fuel_mixture",
        C=8,
        H=18,
        lhv=44e6,
        exhaust_temperature=[500, "K"],
        ambient=[300, "K"],
        **{"lambda": 1.2},
    )
    n = 12.5 * 1.2 * 79.05 / 20.95
    assert f["dry_co2"] == near(8 / (8 + n + 2.5)) and f["dry_o2"] == near(2.5 / (8 + n + 2.5))
    assert f["water_per_kg_fuel"] == near(9 * 18.015 / 114.23, 1e-4) and f[
        "co2_per_kg_fuel"
    ] == near(8 * 44.009 / 114.23, 1e-4)
    assert f["flue_loss"] == near((1 + f["afr"]) * 1080 * 200 / 44e6) and f[
        "combustion_efficiency"
    ] == near(1 - f["flue_loss"])


# ---------------------------------------------------------------- boats, aircraft


def test_vessel_outputs() -> None:
    h = run(
        "hull_stability",
        mass=2000,
        length=6,
        beam=2,
        draft=0.5,
        KG=0.7,
        moved_mass=100,
        moved_distance=1,
        free_surface_inertia=0.1,
    )
    vol = 2000 / 1025
    gm = 0.275 + 0.75**2 * 6 * 8 / 12 / vol - 0.7 - 0.1 / vol
    assert h["GM"] == near(gm) and math.tan(
        math.radians(h["heel_from_moved_mass_deg"])
    ) * 2000 * gm == near(100)
    r = run(
        "hull_resistance",
        speed=3,
        waterline_length=8,
        wetted_area=15,
        residuary_coefficient=0.001,
        propulsive_efficiency=0.5,
    )
    cf = 0.075 / (math.log10(3 * 8 / 1.19e-6) - 2) ** 2
    assert r["resistance"] == near(0.5 * 1025 * 9 * 15 * (cf + 0.0014)) and r[
        "shaft_power"
    ] == near(r["resistance"] * 6)
    assert (
        r["knots"] == near(3 * 3600 / 1852)
        and r["hull_speed"] == near(0.4 * math.sqrt(8 * G))
        and r["froude"] == near(3 / math.sqrt(8 * G))
    )
    p = run(
        "propeller", mode="coefficients", K_T=0.2, K_Q=0.03, n=[600, "rpm"], D=0.5, v=3, rho=1000
    )
    assert (p["thrust"], p["torque"]) == pytest.approx(
        (0.2 * 1000 * 100 * 0.0625, 0.03 * 1000 * 100 * 0.03125)
    ) and p["efficiency"] == near(0.6 * 0.2 / (2 * math.pi * 0.03))
    assert run("propeller", mode="pitch", pitch=0.4, n=[1500, "rpm"], slip=0.2)["speed"] == near(8)
    a = run(
        "anchor_chain",
        depth=10,
        weight_per_length=20,
        wind_speed=20,
        wind_area=5,
        anchor_mass=20,
        holding_power=10,
    )
    f = 0.5 * 1.225 * 1.1 * 5 * 400
    assert (
        a["horizontal_force"] == near(f)
        and a["tension_at_bow"] == near(f + 200)
        and a["holding_safety"] == near(200 * G / f)
    )
    assert math.hypot(f, 20 * a["chain_length"]) == near(
        a["tension_at_bow"]
    )  # weight of the chain and pull at the bow
    w = {"mass": 1000, "S": 16, "span": 11, "Cd0": 0.03, "oswald": 0.8}
    x = run(
        "flight_performance",
        speed=60,
        power=1e5,
        fuel_mass=100,
        specific_consumption=8e-8,
        propeller_efficiency=0.8,
        **w,
    )
    k, lift = 1 / (math.pi * 121 / 16 * 0.8), 1000 * G / (0.5 * 1.225 * 3600 * 16)
    assert x["drag"] == near(0.5 * 1.225 * 3600 * 16 * (0.03 + k * lift**2)) and x[
        "shaft_power"
    ] == near(x["drag"] * 60 / 0.8)
    v = np.linspace(20, 80, 60001)
    q = 0.5 * 1.225 * v**2
    sink = (q * 16 * 0.03 + k * (1000 * G) ** 2 / (q * 16)) * v
    assert x["min_power"] == near(float(sink.min())) and x["min_sink_speed"] == near(
        float(v[sink.argmin()]), 1e-4
    )
    assert x["climb_rate"] == near((8e4 - float(sink.min())) / (1000 * G))
    # Breguet against the fuel burnt step by step
    m, d = 1000.0, 0.0
    for _ in range(100_000):
        d += 0.001 * 0.8 * x["best_glide"] / (8e-8 * m * G)
        m -= 0.001
    assert x["range"] == near(d, 1e-4)
    assert run("flight_performance", battery_energy=[1e7, "J"], **w)["range"] == near(
        1e7 * 0.75 * x["best_glide"] / (1000 * G)
    )


def test_rocket_with_air_against_another_solver() -> None:
    r = run(
        "rocket_flight",
        dry_mass=1,
        propellant_mass=0.5,
        thrust=100,
        burn_time=5,
        Cd=0.5,
        diameter=0.1,
        ground_altitude=500,
        launch_deg=80,
    )
    area = math.pi * 0.0025

    def f(t: float, y: np.ndarray) -> list[float]:
        v = math.hypot(y[2], y[3])
        rho = 1.225 * ((288.15 - 0.0065 * (y[1] + 500)) / 288.15) ** 4.2559
        m, push = 1 + 0.5 * max(1 - t / 5, 0), 100.0 if t < 5 else 0.0
        c, s = (
            (y[2] / v, y[3] / v)
            if v > 1
            else (math.cos(math.radians(80)), math.sin(math.radians(80)))
        )
        a = (push - 0.5 * rho * v * v * 0.5 * area) / m
        return [y[2], y[3], a * c, a * s - G]

    def top(t: float, y: np.ndarray) -> float:
        return float(y[3]) if t > 1 else 1.0

    top.terminal = True  # type: ignore[attr-defined]
    burn = solve_ivp(f, (0, 5 - 1e-9), [0, 0, 0, 0], max_step=0.005, rtol=1e-8)
    coast = solve_ivp(f, (5 + 1e-9, 200), burn.y[:, -1], events=top, max_step=0.05, rtol=1e-8)
    assert r["apogee"] == near(float(coast.y[1, -1]), 2e-3) and r["time_to_apogee"] == near(
        float(coast.t[-1]), 2e-3
    )
    assert r["downrange"] == near(float(coast.y[0, -1]), 1e-2) and r["max_speed"] == near(
        float(np.hypot(burn.y[2], burn.y[3]).max()), 2e-3
    )
    assert r["isp"] == near(100 * 5 / (0.5 * G)) and r["thrust_to_weight"] == near(100 / (1.5 * G))


# ---------------------------------------------------------------- forming


def test_forming_outputs() -> None:
    b = run("sheet_bend", t=0.001, angle_deg=90, r=0.01, K=0.45, Rm=5e8, length=1, Re=3e8)
    x = 0.01 * 3e8 / (210e9 * 0.001)
    ratio = 4 * x**3 - 3 * x + 1
    assert (
        b["springback_ratio"] == near(ratio)
        and b["final_radius"] == near(0.01 / ratio)
        and b["overbend_deg"] == near(90 / ratio - 90)
    )
    assert b["force"] == near(1.33 * 1e-6 * 5e8 / 0.008) and b["smallest_flange"] == near(0.0056)
    d = run("deep_drawing", d=0.05, D=0.08, t=0.001, Rm=4e8)
    assert d["draws"] == 1 and d["first_force"] == near(
        math.pi * 0.05 * 0.001 * 4e8 * 1.2 * 0.6 / 0.8
    )
    c = run("sheet_blanking", shapes=[[0.2, 1], [0.05, 4]], t=0.001, Rm=4e8, clearance_ratio=0.05)
    assert (
        c["force"],
        c["press_force"],
        c["stripping_force"],
        c["clearance"],
        c["work"],
    ) == pytest.approx((128e3, 166.4e3, 12.8e3, 5e-5, 64))
    i = run(
        "injection_molding",
        projected_area=0.01,
        cavities=4,
        cavity_pressure=3e7,
        safety=1.1,
        wall=0.003,
        melt_temperature=[220, "C"],
        mold_temperature=40,
        eject_temperature=80,
        criterion="mean",
        part_mass=0.02,
        runner_mass=0.01,
        other_time=10,
        coolant_flow=0.1,
    )
    cool = 9e-6 / (math.pi**2 * 1e-7) * math.log(8 / math.pi**2 * 180 / 40)
    heat = 0.09 * 2300 * 140
    assert (
        i["clamp_force"] == near(1.32e6)
        and i["cooling_time"] == near(cool)
        and i["parts_per_hour"] == near(14400 / (cool + 10))
    )
    assert i["heat_per_shot"] == near(heat) and i["coolant_rise"] == near(
        heat / (cool + 10) / 418.6
    )
    s = run(
        "casting",
        volume=0.002,
        surface=0.1,
        density=7200,
        shrinkage=0.05,
        head=0.2,
        gate_time=5,
        chvorinov=2e6,
    )
    assert (
        s["modulus"] == near(0.02)
        and s["riser_diameter"] == near(0.144)
        and s["riser_volume"] == near(math.pi / 4 * 0.144**3)
    )
    assert (
        s["mass"] == near(14.4)
        and s["solidification_time"] == near(800)
        and s["gate_area"] * 0.6 * math.sqrt(0.4 * G) * 5 == near(0.002)
        and s["feed_volume"] == near(1e-4)
    )
    w = run(
        "welding_heat",
        U=20,
        I=150,
        speed=0.005,
        efficiency=0.8,
        thickness=0.005,
        preheat=100,
        composition={"C": 0.1, "Mn": 1.0, "Mo": 0.5, "Cr": 0.4, "Cu": 0.2, "Ni": 0.8, "V": 0.1},
    )
    assert w["CET"] == near(0.1 + 0.15 + 0.03 + 0.02) and w["CE_IIW"] == near(
        0.1 + 1 / 6 + 0.2 + 1 / 15
    )
    assert w["heat_flow"] == "two-dimensional" and w["t8_5"] == near(
        (4300 - 430) * 1e5 * 0.48**2 / 25 * (1 / 400**2 - 1 / 700**2)
    )
    tp = 697 * 0.3 + 160 * math.tanh(5 / 35) + 62 * 5**0.35 + (53 * 0.3 - 32) * 0.48 - 328
    assert w["preheat_needed"] == near(max(tp, 20))
    for hrc, hv in (
        (20, 238),
        (25, 266),
        (30, 302),
        (35, 345),
        (40, 392),
        (45, 446),
        (50, 513),
        (55, 595),
        (60, 697),
        (65, 832),
        (68, 940),
    ):
        assert run("hardness_convert", HRC=hrc)["HV"] == near(hv, 1e-9)  # ASTM E140
    assert run("hardness_convert", Rm=640e6)["HB"] == near(190) and run(
        "hardness_convert", carbon=0.36
    )["max_quenched_HRC"] == near(56)
    t = run(
        "tool_deflection",
        d=0.01,
        overhang=0.05,
        F=100,
        core_ratio=0.8,
        holder_stiffness=2e7,
        tolerance=1e-5,
    )
    ks = 3 * 600e9 * math.pi * 0.008**4 / 64 / 0.05**3
    assert (
        t["stiffness"] == near(1 / (1 / ks + 1 / 2e7))
        and t["bending_stress"] == near(5 * 0.004 / (math.pi * 0.008**4 / 64))
        and t["force_allowed"] == near(1e-5 * t["stiffness"])
    )


# ---------------------------------------------------------------- reliability


def test_reliability_outputs() -> None:
    a = run("availability", mtbf=100, mttr=4, logistic_delay=1, preventive_hours=87.6, target=0.99)
    up = 100 / 105 * 0.99
    assert (
        a["availability"] == near(up)
        and a["downtime_hours_per_year"] == near((1 - up) * 8760)
        and a["failures_per_year"] == near(87.6 * up)
    )
    assert a["mttr_allowed"] == near(100 / 99) and (1 - up) ** a["units_in_parallel"] <= 0.01 < (
        1 - up
    ) ** (a["units_in_parallel"] - 1)
    c = run("component_reliability", shape=2, scale=1000, time=500, target=0.9)
    assert (
        c["failure_rate"] == near(2 / 1000 * 0.5)
        and c["median_life"] == near(1000 * math.sqrt(math.log(2)))
        and math.exp(-((c["time_for_target"] / 1000) ** 2)) == near(0.9)
    )
    s = run("system_reliability", block={"parallel": [0.9, 0.8]})
    assert s["reliability"] == near(0.98) and s["downtime_hours_per_year"] == near(175.2)
    q = run(
        "inventory_lot",
        demand=3650,
        order_cost=50,
        unit_cost=10,
        holding_rate=0.1,
        lead_time=9,
        demand_deviation=4,
        service_level=0.9772498680518208,
    )
    assert (
        q["safety_stock"] == near(24)
        and q["reorder_point"] == near(114)
        and q["orders_per_year"] == near(3650 / q["lot"])
    )
    o = run(
        "line_cycle",
        available_time=100,
        demand=5,
        task_times=[25, 10],
        planned_time=1000,
        downtime=200,
        ideal_cycle=2,
        pieces=300,
        good_pieces=270,
    )
    assert (o["availability"], o["performance"], o["quality"], o["oee"]) == pytest.approx(
        (0.8, 0.75, 0.9, 0.54)
    ) and o["stations_minimum"] == 2
    assert any(
        "longer than the takt" in w
        for w in call(
            "eng_calc",
            operation="line_cycle",
            params={"available_time": 100, "demand": 5, "task_times": [25, 10]},
        )["warnings"]
    )
    assert not call(
        "eng_calc",
        operation="line_cycle",
        params={"available_time": 100, "demand": 5, "task_times": [15, 10]},
    )["warnings"]
    f = run(
        "safety_function",
        channels=2,
        mttf_d=50,
        mttf_d_2=100,
        dc=0.8,
        beta=0.05,
        test_interval=24,
        mission_time=10,
    )
    l1, l2 = 1 / 438000, 1 / 876000
    assert f["pfh_d"] == near(0.95**2 * l1 * l2 * (0.8 * 24 + 0.2 * 87600) + 0.05 * (l1 + l2) / 2)
    assert run("safety_function", channels=1, mttf_d=50, dc=0.6, required="c")["pfh_d"] == near(
        0.4 * l1
    )


# ---------------------------------------------------------------- building services


def test_services_outputs() -> None:
    e = run(
        "heat_emitter",
        power=2000,
        supply=50,
        room=20,
        element_power=100,
        rated_power=5000,
        floor_area=25,
        **{"return": 40},
    )
    dt = 10 / math.log(30 / 20)
    k = (dt / 50) ** 1.3
    assert (
        e["rated_power_needed"] == near(2000 / k)
        and e["elements"] == math.ceil(20 / k)
        and e["power_given"] == near(5000 * k)
    )
    assert e["flow_rate"] == near(2000 / 41860) and 8.92 * (
        e["floor_temperature"] - 20
    ) ** 1.1 == near(80)
    h = run(
        "heat_pump", cop=4, heat=8000, electricity_price=0.3, fuel_price=0.1, fuel_efficiency=0.8
    )
    assert (
        h["electric_power"],
        h["other_side"],
        h["cost_per_kwh_heat"],
        h["fuel_cost_per_kwh_heat"],
        h["break_even_cop"],
    ) == pytest.approx((2000, 6000, 0.075, 0.125, 2.4))
    d = run("air_duct", heat=2414.4, dT=10, D=0.2, L=10, K=2, fan_efficiency=0.4)
    v = 0.2 / (math.pi * 0.01)
    assert (
        d["flow"] == near(0.2)
        and d["velocity"] == near(v)
        and d["pressure_drop"] == near(10 * d["friction_per_metre"] + 1.2 * v * v)
        and d["fan_power"] == near(d["pressure_drop"] * 0.5)
    )
    c = run(
        "cooling_load",
        windows=[[2, 0.5, 600]],
        people=3,
        equipment=100,
        air_flow=0.1,
        outside=36,
        inside=26,
        outside_humidity=0.016,
        inside_humidity=0.01,
        margin=0.1,
    )
    sens, lat = 600 + 225 + 100 + 0.1 * 1.2 * 1006 * 10, 165 + 0.1 * 1.2 * 2.501e6 * 0.006
    assert (
        c["sensible"] == near(sens)
        and c["latent"] == near(lat)
        and c["total"] == near(1.1 * (sens + lat))
        and c["sensible_share"] == near(sens / (sens + lat))
    )
    x = run(
        "expansion_vessel",
        water_volume=1,
        fill_temperature=10,
        max_temperature=60,
        static_height=10,
        safety_valve=3e5,
    )
    p0 = 98100 + 30000
    grow = 999.7 / 983.2 - 1  # densities of water at 10 and 60 C
    assert (
        x["precharge"] == near(p0)
        and x["final_pressure"] == near(2.5e5)
        and x["expansion"] == near(grow, 0.02)
    )
    assert x["vessel_volume"] == near((x["expansion"] + 0.005) * 3.5e5 / (2.5e5 - p0))
    f = run(
        "chimney_draft",
        height=8,
        gas_temperature=180,
        ambient=10,
        diameter=0.12,
        mass_flow=0.01,
        K=2,
        roughness=0.002,
    )
    rho = 101325 / 287.05 / 453.15
    speed = 0.01 / rho / (math.pi * 0.0036)
    mu = 2.49e-5  # air at 180 C, tables
    fr = brentq(
        lambda z: (
            1 / math.sqrt(z)
            + 2 * math.log10(0.002 / 0.12 / 3.7 + 2.51 / (rho * speed * 0.12 / mu) / math.sqrt(z))
        ),
        0.005,
        0.2,
    )
    assert (
        f["velocity"] == near(speed)
        and f["losses"] == near((fr * 8 / 0.12 + 2) * rho * speed**2 / 2, 5e-3)
        and f["net_draft"] == near(f["static_draft"] - f["losses"])
    )
    w = run("simultaneous_demand", flows=[[[0.2, "L/s"], 10]], speed=2)
    q = 0.682 * 2**0.45 - 0.14
    assert (
        w["installed"] == near(2)
        and w["simultaneous"] == near(q)
        and math.pi / 4 * w["diameter"] ** 2 * 2 * 1000 == near(q)
    )
    n = run("simultaneous_demand", powers=[[1000, 4, 0.5], [500, 2, 1]])
    assert (n["installed"], n["simultaneous"], n["factor"]) == pytest.approx((5000, 3000, 0.6))


def test_tilted_sun_vector() -> None:
    """The same integral with the unit vectors of the sun and of the panel, facing south-west."""
    lat, tilt, az, day, h = 42.0, 35.0, 40.0, 60, 3500
    out = run(
        "solar_tilted",
        latitude=lat,
        tilt_deg=tilt,
        azimuth_deg=az,
        day_of_year=day,
        global_horizontal=h,
        albedo=0.3,
        obstacle_height=3,
        panel_length=2,
    )
    dec = math.radians(23.45 * math.sin(math.radians(360 * (284 + day) / 365)))
    w = np.radians(np.linspace(-180, 180, 720_001))
    pole = np.array(
        [0, math.cos(math.radians(lat)), math.sin(math.radians(lat))]
    )  # east, north, up
    zen = np.array([0, -math.sin(math.radians(lat)), math.cos(math.radians(lat))])
    sun = math.sin(dec) * pole[:, None] + math.cos(dec) * (
        np.cos(w) * zen[:, None] - np.sin(w) * np.array([1, 0, 0])[:, None]
    )
    b, a = math.radians(tilt), math.radians(az)
    panel = np.array([-math.sin(b) * math.sin(a), -math.sin(b) * math.cos(a), math.cos(b)])
    up = sun[2] > 0
    flat, slope = (
        np.trapezoid(np.where(up, sun[2], 0), w),
        np.trapezoid(np.where(up, np.clip(panel @ sun, 0, None), 0), w),
    )
    assert out["beam_ratio"] == near(float(slope / flat), 2e-3)
    h0 = 1367 * (1 + 0.033 * math.cos(math.radians(360 * day / 365))) * 12 / math.pi * flat
    kt = h / h0
    share = 1.39 - 4.027 * kt + 5.531 * kt**2 - 3.108 * kt**3
    assert out["extraterrestrial"] == near(float(h0), 1e-3) and out["diffuse_share"] == near(
        float(share), 2e-3
    )
    total = h * (
        (1 - share) * slope / flat + share * (1 + math.cos(b)) / 2 + 0.3 * (1 - math.cos(b)) / 2
    )
    assert out["tilted"] == near(float(total), 2e-3)
    noon = math.radians(90 - lat) + dec
    assert out["noon_height_deg"] == near(math.degrees(noon)) and out["shadow_length"] == near(
        3 / math.tan(noon)
    )
    assert out["row_pitch"] == near(2 * (math.cos(b) + math.sin(b) / math.tan(noon)))
    assert out["day_length_hours"] == near(float(up.mean() * 24), 1e-4)


def test_money_and_heat_of_the_balances() -> None:
    e = run(
        "energy_balance",
        production=[10, 0, 0],
        consumption=[2, 3, 6],
        battery=5,
        efficiency=0.81,
        start_share=0,
        min_share=0,
        buy_price=0.3,
        sell_price=0.1,
    )
    # 5 kWh in the battery take 5/0.9 from the surplus of 8; they give back 4.5
    assert (
        e["to_grid"] == near(8 - 5 / 0.9)
        and e["from_battery"] == near(4.5)
        and e["from_grid"] == near(4.5)
    )
    assert e["cost"] == near(4.5 * 0.3 - (8 - 5 / 0.9) * 0.1) and e["saving"] == near(
        3.3 - e["cost"]
    )
    assert e["self_sufficiency"] == near(1 - 4.5 / 11) and e["self_consumption"] == near(
        1 - (8 - 5 / 0.9) / 10
    )
    slow = run(
        "energy_balance",
        production=[10, 0],
        consumption=[0, 10],
        battery=50,
        power_limit=3,
        efficiency=1,
        start_share=0,
        min_share=0,
    )
    assert slow["to_grid"] == near(7) and slow["from_grid"] == near(7)
    r = run(
        "rain_runoff",
        surfaces=[[1000, 0.9], [1000, 0.1]],
        idf_a=40,
        idf_n=0.3,
        duration=[15, "min"],
        yearly_rain=800,
        filter_efficiency=0.8,
    )
    assert (
        r["intensity"] == near(40 * 0.25**-0.7)
        and r["runoff_coefficient"] == near(0.5)
        and r["yearly_volume"] == near(640)
        and r["peak_flow"] == near(r["intensity"] / 3.6e6 * 1000)
    )
    s = run(
        "solar_collector",
        area=3,
        irradiance=800,
        fluid=60,
        ambient=10,
        eta0=0.8,
        a1=4,
        a2=0.01,
        energy_day=5000,
        tank_volume=0.2,
        start_temperature=20,
    )
    eta = 0.8 - 4 * 50 / 800 - 0.01 * 2500 / 800
    assert s["efficiency"] == near(eta) and s["tank_temperature"] == near(
        20 + eta * 15000 * 3600 / (200 * 4186)
    )
    x = s["stagnation_rise"]
    assert near(4 * x + 0.01 * x * x) == 0.8 * 800


# ---------------------------------------------------------------- operations in the old drawers


def test_plants_outputs() -> None:
    c = run(
        "pneumatic_cylinder",
        D=0.04,
        d=0.012,
        stroke=0.1,
        p=5e5,
        load_ratio=0.5,
        cycles_per_minute=30,
        tube_diameter=0.006,
        tube_length=2,
        air_price=0.02,
        valve_flow=0.005,
    )
    a1, a2 = math.pi * 0.0004, math.pi * (0.0004 - 0.000036)
    ratio = (5e5 + 101325) / 101325
    air = ((a1 + a2) * 0.1 + 2 * math.pi * 9e-6 * 2) * ratio
    assert (c["push"], c["pull"], c["usable_push"]) == pytest.approx(
        (a1 * 5e5, a2 * 5e5, a1 * 2.5e5)
    ) and c["free_air_per_cycle"] == near(air)
    assert c["cost_per_hour"] == near(air * 1800 * 0.02) and c["stroke_time"] == near(
        a1 * 0.1 * ratio / 0.005
    )
    size = run("pneumatic_cylinder", F=1000, p=5e5, load_ratio=0.5)["bore_needed"]
    assert math.pi / 4 * size**2 * 5e5 * 0.5 == near(1000)
    q = run("valve_flow", Kv=6, dp=2e5, density=800)["flow"]
    assert run("valve_flow", Q=q, dp=2e5, density=800)["Kv"] == near(6) and run(
        "valve_flow", Kv=6, Q=q, density=800
    )["pressure_drop"] == near(2e5)
    assert run("valve_flow", Cv=10, dp=1e5)["Kv"] == near(8.65)
    g = run("valve_flow", fluid="gas", Kv=2, p1=5e5, p2=4e5, temperature=[293.15, "K"])
    assert g["normal_flow"] * 3600 == near(2 * 514 * math.sqrt(1 * 4 / (1.293 * 293.15))) and run(
        "valve_flow", fluid="gas", Q=g["normal_flow"], p1=5e5, p2=4e5, temperature=[293.15, "K"]
    )["Kv"] == near(2)
    d = run("gas_accumulator", p1=50e5, p2=100e5, volume_needed=0.001)
    pa = 101325
    g0 = (45e5 + pa) ** (1 / 1.4) * d["V0"]
    assert g0 / (50e5 + pa) ** (1 / 1.4) - g0 / (100e5 + pa) ** (1 / 1.4) == near(0.001) and d[
        "precharge"
    ] == near(45e5)
    r = run(
        "refrigeration_cycle",
        h1=400e3,
        h2s=430e3,
        h3=250e3,
        isentropic_efficiency=0.75,
        heating_power=19000,
        v1=0.04,
        volumetric_efficiency=0.8,
    )
    assert (
        r["h2"] == near(440e3)
        and (r["eer"], r["cop"]) == pytest.approx((3.75, 4.75))
        and r["mass_flow"] == near(0.1)
        and r["displacement_flow"] == near(0.005)
    )
    h = run(
        "water_hammer", v=2, L=1000, D=0.2, t_wall=0.01, E=1e11, closing_time=5, static_pressure=1e5
    )
    a = math.sqrt(2.19e6 / (1 + 2.19e9 * 0.2 / 1e9))
    assert (
        h["wave_speed"] == near(a)
        and h["critical_time"] == near(2000 / a)
        and h["peak_pressure"] == near(8e5 + 1e5)
    )
    s = run(
        "transient_slab",
        thickness=0.2,
        k=2,
        rho=2000,
        cp=1000,
        T_initial=10,
        left_temperature=10,
        right_temperature=10,
        source=500,
        time=1e7,
        nodes=200,
    )
    assert (
        s["middle"] == near(10 + 500 * 0.04 / 16)
        and s["mean"] == near(10 + 500 * 0.04 / 24, 1e-3)
        and s["profile"][-1][0] == near(0.2)
    )  # parabola of a heated slab


def test_orbit_in_space_and_vehicles() -> None:
    k = {"a": 1.2e7, "e": 0.3, "i_deg": 50, "node_deg": 70, "periapsis_deg": 25}
    o = run("orbit_position", time_since_periapsis=2000, **k)
    later, before = (
        run("orbit_position", time_since_periapsis=2000.5, **k),
        run("orbit_position", time_since_periapsis=1999.5, **k),
    )
    p, v = np.array(o["position"]), np.array(later["position"]) - np.array(before["position"])
    assert np.linalg.norm(p) == near(o["distance"]) and np.linalg.norm(v) == near(o["speed"], 1e-6)
    h = np.cross(p, v)
    assert math.degrees(math.acos(h[2] / np.linalg.norm(h))) == near(50, 1e-6) and math.degrees(
        math.atan2(h[0], -h[1])
    ) == near(70, 1e-6)
    acc = np.array(later["position"]) + np.array(before["position"]) - 2 * p
    assert np.linalg.norm(acc) / 0.25 == near(
        3.986004418e14 / o["distance"] ** 2, 1e-3
    )  # gravity, from the positions alone
    c = run(
        "vehicle_cornering",
        radius=40,
        mu=0.7,
        bank_deg=10,
        track=1.4,
        cg_height=0.6,
        speed=15,
        wheelbase=2.5,
        mass=1200,
        front_share=0.6,
        stiffness_front=60000,
        stiffness_rear=80000,
    )
    b = math.radians(10)
    for key, m in (("slide_speed", 0.7), ("rollover_speed", 1.4 / 1.2)):
        lat = (
            c[key] ** 2 / 40
        )  # along and across the road: the limit of the grip, or of the outer wheels
        assert (lat * math.cos(b) - G * math.sin(b)) / (
            G * math.cos(b) + lat * math.sin(b)
        ) == near(m)
    assert c["lean_angle_deg"] == near(math.degrees(math.atan(225 / 40 / G))) and c[
        "lateral_load_transfer"
    ] == near(1200 * 5.625 * 0.6 / 1.4)
    grad = 720 / 60000 - 480 / 80000
    assert c["understeer_gradient"] == near(grad) and math.radians(c["steer_angle_deg"]) == near(
        2.5 / 40 + grad * 225 / 40
    )
    over = run(
        "vehicle_cornering",
        radius=40,
        mu=0.7,
        wheelbase=2.5,
        mass=1200,
        front_share=0.4,
        stiffness_front=60000,
        stiffness_rear=60000,
    )
    assert over["behaviour"] == "oversteer" and over["critical_speed"] ** 2 * (
        720 - 480
    ) / 60000 == near(2.5)
    d = run(
        "vehicle_braking",
        speed=20,
        mu=0.7,
        grade=0.05,
        reaction_time=1.5,
        mass=1000,
        disc_mass=5,
        discs=4,
    )
    dec = 0.75 * G
    assert (
        d["braking_distance"] == near(200 / dec)
        and d["stopping_distance"] == near(200 / dec + 30)
        and d["braking_time"] == near(20 / dec)
        and d["disc_temperature_rise"] == near(2e5 / (20 * 460))
    )
    assert run("vehicle_braking", speed=20, mu=0.7)["stopping_distance"] == near(
        200 / (0.7 * G) + 20
    )
    b2 = run(
        "vehicle_braking",
        speed=20,
        mu=0.8,
        wheelbase=2.5,
        cg_height=0.5,
        front_share=0.5,
        brake_front_share=0.6,
    )
    z = b2["deceleration"] / G  # the rear axle is at its limit
    assert b2["locks_first"] == "rear" and 0.4 * z == near(0.8 * (0.5 - z * 0.2))
    y = run(
        "drive_cycle",
        speeds=[0, 10, 20, 10],
        step=2,
        mass=1000,
        cd=0.3,
        frontal_area=2,
        crr=0.01,
        grade=0.02,
        efficiency=0.8,
        regeneration=0.5,
        auxiliary_power=100,
        battery_energy=[1e7, "J"],
        fuel_lhv=4e7,
    )
    used = given = 0.0
    for v0, v1 in ((0, 10), (10, 20), (20, 10)):
        t = np.linspace(0, 2, 20001)
        u = v0 + (v1 - v0) * t / 2
        w = float(np.trapezoid((1050 * (v1 - v0) / 2 + 1000 * G * 0.03 + 0.36 * u * u) * u, t))
        used, given = used + max(w, 0), given + max(-w, 0)
    energy = used / 0.8 - given * 0.8 * 0.5 + 600
    assert (
        y["energy"] == near(energy)
        and y["distance"] == near(70)
        and y["range"] == near(1e7 / energy * 70)
        and y["fuel_kg_per_100_km"] == near(energy / 70 * 1e5 / 4e7)
        and y["kwh_per_100_km"] == near(energy / 70 * 1e5 / 3.6e6)
    )


def test_motors_strings_and_start() -> None:
    m = run(
        "motor_constants",
        Kt=0.02,
        R=0.2,
        V=12,
        I0=0.5,
        I=10,
        turns=10,
        new_Kv=60 / (2 * math.pi * 0.03),
    )
    p = m["point"]
    assert (
        p["torque"] == near(0.19)
        and p["rpm"] == near((12 - 2) / 0.02 * 30 / math.pi)
        and p["power"] + p["heat"] == near(120)
        and p["efficiency"] == near(p["power"] / 120)
    )
    assert (
        m["rewound"]["turns"] == near(15)
        and m["rewound"]["resistance_factor"] == near(2.25)
        and m["stall_torque"] == near(0.02 * 59.5)
    )
    s = run(
        "pv_string",
        Voc=50,
        Vmp=42,
        Isc=10,
        beta_voc=-0.003,
        beta_vmp=-0.004,
        T_min=-15,
        T_max=75,
        V_max=600,
        V_mppt_min=150,
        V_mppt_max=500,
        I_max=30,
        power=5000,
        module_power=400,
        inverter_power=4000,
    )
    assert (
        s["Voc_cold"] == near(56)
        and s["Vmp_hot"] == near(33.6)
        and s["min_modules"] == 5
        and s["max_modules"] == 10
        and s["parallel_strings"] == 2
        and s["modules"] == 13
        and s["dc_ac_ratio"] == near(1.3)
    )
    q = run(
        "motor_starting",
        power=10000,
        efficiency=0.9,
        cos_phi=0.8,
        current_ratio=6,
        method="autotransformer",
        tap=0.5,
        torque_ratio=2,
        load_torque_ratio=0.2,
        inertia=0.5,
        n=[1450, "rpm"],
        source_impedance=0.1,
    )
    rated = 10000 / (math.sqrt(3) * 400 * 0.72)
    zm = 400 / math.sqrt(3) / (1.5 * rated)
    assert (
        q["starting_current"] == near(1.5 * rated)
        and q["starting_torque_ratio"] == near(0.5)
        and q["voltage_dip"] == near(0.1 / (0.1 + zm))
    )
    w = 1450 * math.pi / 30
    assert q["run_up_time"] == near(0.5 * w / (0.3 * 10000 / w)) and q[
        "real_starting_current"
    ] == near(400 / math.sqrt(3) / (0.1 + zm))
    lt = [
        run(
            "lightning_risk",
            length=20,
            width=10,
            height=5,
            ground_flash_density=1,
            tolerable_frequency=f,
        )["protection_level"]
        for f in (1, 1e-3, 3e-4, 1.5e-4, 7e-5, 1e-6)
    ]
    assert lt == ["none", "IV", "III", "II", "I", "I with more measures"]
    n = run(
        "demand_current",
        loads=[{"power": 1000, "number": 3, "cos_phi": 0.8, "use": 0.5, "efficiency": 0.75}],
        phases=1,
        diversity=0.9,
        growth=0.1,
    )
    assert (
        n["active_power"] == near(2000 * 0.99)
        and n["current"] == near(2000 * 0.99 / 0.8 / 230)
        and n["cos_phi"] == near(0.8)
        and n["installed"] == 3000
    )


def test_data_outputs() -> None:
    f = run("sensor_fusion", values=[1, 2, 4], deviations=[1, 2, 2])
    assert f["value"] == near((1 + 0.5 + 1) / 1.5) and f["chi_square"] == near(
        (1 - 5 / 3) ** 2 + (2 - 5 / 3) ** 2 / 4 + (4 - 5 / 3) ** 2 / 4
    )
    c = run(
        "sensor_fusion",
        mode="complementary",
        rates=[10, 10],
        references=[0, 1],
        dt=0.1,
        tau=0.4,
        start=5,
    )
    assert c["values"] == pytest.approx([0.8 * 6, 0.8 * 5.8 + 0.2])
    u = run(
        "kalman_filter",
        F=[[1]],
        H=[[1]],
        Q=[[1]],
        R=[[1]],
        x0=[0],
        P0=[[0]],
        B=[[2]],
        u=[3],
        measurements=[None, 14],
    )
    assert u["states"] == [[6], pytest.approx([12 + 2 / 3 * 2])] and u["covariance"][0][0] == near(
        2 / 3
    )
    n = np.arange(64)
    s = run("spectrum", samples=(np.cos(math.pi * n) * 2).tolist(), fs=64, window="rectangular")
    assert s["peaks"][0] == pytest.approx([32, 2])  # the last line has no mirror image
    s = run(
        "spectrum",
        samples=np.sin(2 * math.pi * 10.4 * np.arange(1000) / 100).tolist(),
        fs=100,
        window="flattop",
        peaks=1,
    )
    assert s["peaks"][0][1] == pytest.approx(1, abs=0.01)
    v = run(
        "camera_view",
        sensor_width=0.01,
        pixels=1000,
        focal_length=0.05,
        distance=5,
        f_number=4,
        pixel_size=1e-5,
        smallest_detail=0.01,
        speed=2,
        blur_pixels=0.5,
    )
    hyper = 0.0025 / 4e-5 + 0.05
    assert (
        v["hyperfocal"] == near(hyper)
        and v["angle_deg"] == near(2 * math.degrees(math.atan(0.1)))
        and v["object_pixel"] == near(0.99e-3)
    )
    for lim, side in (
        (v["near_limit"], 1),
        (v["far_limit"], -1),
    ):  # the blur circle of a point there is one pixel
        img, focus = 1 / (1 / 0.05 - 1 / lim), 1 / (1 / 0.05 - 1 / 5)
        assert side * (img - focus) / img * 0.05 / 4 == near(1e-5, 1e-3)
    assert (
        v["pixels_needed"] == 297
        and v["longest_exposure"] == near(0.99e-3 / 4)
        and v["magnification"] == near(0.01 / 0.99)
    )
    import colorsys

    for rgb in (
        [200, 30, 90],
        [20, 180, 60],
        [10, 20, 240],
        [250, 240, 10],
        [128, 0, 200],
        [240, 10, 200],
    ):
        h = run("color_convert", rgb=rgb)
        hue, sat, val = colorsys.rgb_to_hsv(*(x / 255 for x in rgb))
        assert (
            h["hsv"] == pytest.approx([hue * 360, sat, val], abs=1e-3)
            and h["rgb"] == rgb
            and h["in_srgb"] is True
        )
        assert (
            run("color_convert", lab=h["lab"])["rgb"] == rgb
            and run("color_convert", xyz=h["xyz"])["rgb"] == rgb
        )
    assert run("color_convert", lab=[50, 120, 0])["in_srgb"] is False
    assert run("color_convert", lab=[3, 1, -2])["lab"] == pytest.approx(
        [3, 1, -2]
    )  # the dark branch
    for a, b, d in (
        ([50, 2.5, 0], [50, 0, -2.5], 4.3065),
        ([60.2574, -34.0099, 36.2677], [60.4626, -34.1751, 39.4387], 1.2644),
        ([22.7233, 20.0904, -46.694], [23.0331, 14.973, -42.5619], 2.0373),
        ([90.8027, -2.0831, 1.441], [91.1528, -1.6435, 0.0447], 1.4441),
        ([35.0831, -44.1164, 3.7933], [35.0232, -40.0716, 1.5901], 1.8645),
        ([50, 2.49, -0.001], [50, -2.49, 0.0011], 7.2195),
    ):
        assert run("color_convert", lab=a, compare={"lab": b})["delta_e_2000"] == pytest.approx(
            d, abs=1e-4
        )  # Sharma, Wu, Dalal


def test_storage_table_and_delay() -> None:
    for level, disks, groups, use, safe in (
        ("0", 4, 1, 4, 0),
        ("1", 3, 1, 1, 2),
        ("5", 4, 1, 3, 1),
        ("10", 6, 1, 3, 1),
        ("50", 8, 2, 6, 1),
        ("60", 10, 2, 6, 2),
        ("z1", 5, 1, 4, 1),
        ("z2", 6, 1, 4, 2),
        ("z3", 8, 1, 5, 3),
    ):
        r = run(
            "raid_storage",
            level=level,
            disks=disks,
            groups=groups,
            disk_size=[1, "TB"],
            disk_rate=[100, "MB/s"],
        )
        assert (
            r["usable"] == near(use * 1e12)
            and r["failures_survived"] == safe
            and r["sequential_write"] == near(use * 1e8)
        ), level
    r = run(
        "raid_storage",
        level="5",
        disks=5,
        disk_size=[1, "TB"],
        rebuild_rate=[100, "MB/s"],
        afr=0.05,
        ure_bits=1e14,
    )
    lam = -math.log(0.95) / 8760
    hours = 1e4 / 3600
    assert r["read_error_in_rebuild"] == near(1 - math.exp(-0.32)) and r[
        "data_loss_per_year"
    ] == near(-math.expm1(-5 * lam * 4 * lam * hours * 8760))
    assert any(
        "Single parity" in w
        for w in call(
            "eng_calc",
            operation="raid_storage",
            params={"level": "5", "disks": 4, "disk_size": [8, "TB"]},
        )["warnings"]
    )
    d = run(
        "network_delay",
        bandwidth=[1, "GB/s"],
        distance=1e6,
        processing=1e-3,
        hops=3,
        loss=0.01,
        overhead=1,
        size=[1, "MB"],
    )
    rtt = 2 * (1e6 / 2e8 + 3e-3)
    rate = 1460 / rtt * math.sqrt(150)
    assert (
        d["rtt"] == near(rtt)
        and d["throughput"] == near(rate)
        and d["transfer_time"] == near(1e6 / rate + rtt)
        and d["bandwidth_delay"] == near(1e9 * rtt)
    )
    assert run("network_delay", bandwidth=[1, "GB/s"], distance=1e6, processing=1e-3)[
        "rtt"
    ] == near(2 * 6e-3)


def test_finance_and_chemistry_outputs() -> None:
    p = run(
        "portfolio_risk",
        weights=[0.3, 0.7],
        returns=[0.1, 0.04],
        volatilities=[0.2, 0.1],
        correlations=[[1, 0.5], [0.5, 1]],
        risk_free=0.02,
        value=100,
        days=63,
        confidence=0.99,
    )
    s = math.sqrt(0.06**2 + 0.07**2 + 2 * 0.5 * 0.06 * 0.07)
    assert (
        p["volatility"] == near(s)
        and p["return"] == near(0.058)
        and p["sharpe"] == near(0.038 / s)
        and sum(p["risk_shares"]) == near(1)
    )
    assert p["diversification"] == near(1 - s / 0.13) and p["value_at_risk"] == near(
        100 * (2.3263478740 * s / 2 - 0.058 / 4)
    )
    best = run(
        "portfolio_risk",
        optimise="best_ratio",
        returns=[0.1, 0.04],
        volatilities=[0.2, 0.1],
        correlations=[[1, 0.5], [0.5, 1]],
        risk_free=0.02,
    )
    grid = [
        (
            (
                (0.08 * w + 0.02 * (1 - w))
                / math.sqrt((0.2 * w) ** 2 + (0.1 * (1 - w)) ** 2 + 0.02 * w * (1 - w))
            ),
            w,
        )
        for w in np.linspace(0, 1, 10001)
    ]
    assert best["weights"][0] == pytest.approx(max(grid)[1], abs=2e-3)
    c = run(
        "company_value",
        cash_flows=[10, 20],
        wacc=0.1,
        exit_multiple=5,
        last_ebitda=30,
        net_debt=40,
        shares=7,
    )
    value = 10 / 1.1 + 20 / 1.21 + 150 / 1.21
    assert (
        c["enterprise_value"] == near(value)
        and c["equity_value"] == near(value - 40)
        and c["per_share"] == near((value - 40) / 7)
        and c["terminal_share"] == near(150 / 1.21 / value)
    )
    h = run(
        "property_return",
        price=100,
        purchase_costs=10,
        works=5,
        yearly_rent=10,
        vacancy=0.1,
        yearly_costs=2,
        tax_rate=0.2,
        years=3,
        growth=0.02,
        sale_costs=0.05,
    )
    assert (
        h["net_yield"] == near((9 - 2 - 1.8) / 115)
        and h["gross_yield"] == near(10 / 115)
        and h["sale_value"] == near(100 * 1.02**3 * 0.95)
    )
    w = run(
        "scenario_simulation",
        start=1000,
        mean_return=0,
        volatility=0,
        years=5,
        withdrawal=300,
        inflation=0.1,
    )
    assert w["probability_of_ruin"] == 1 and w["percentiles"]["p50"] == 0
    assert run(
        "scenario_simulation", start=1100, mean_return=0.1, volatility=0, years=1, inflation=0.1
    )["mean"] == near(1100)
    # distillation: minimum reflux from the crossing of the feed line, by a search; stages counted one by one
    for q in (1.3, 0.5, 0.0, -0.2):
        d = run(
            "distillation_stages",
            alpha=2.2,
            x_feed=0.4,
            x_distillate=0.9,
            x_bottom=0.1,
            q=q,
            reflux=6,
            feed=50,
        )
        x = np.linspace(1e-6, 1 - 1e-6, 2_000_001)
        y = 2.2 * x / (1 + 1.2 * x)
        i = int(np.argmin(np.abs((q - 1) * y - (q * x - 0.4))))
        assert d["minimum_reflux"] == near((0.9 - y[i]) / (y[i] - x[i]), 1e-4), q
        assert (
            d["distillate"] * 0.9 + d["bottom"] * 0.1,
            d["distillate"] + d["bottom"],
        ) == pytest.approx((20, 50))
        # operating lines: they meet on the feed line, and the balance of the bottom section closes
        xi = brentq(lambda z, q=q: (6 / 7 * z + 0.9 / 7) * (q - 1) - (q * z - 0.4), 0, 1)
        yy, count, last = 0.9, 0, 0.9
        yi = 6 / 7 * xi + 0.9 / 7
        z = 0.9
        while z > 0.1:
            last, z = z, yy / (2.2 - 1.2 * yy)
            count += 1
            yy = 6 / 7 * z + 0.9 / 7 if z >= xi else 0.1 + (yi - 0.1) / (xi - 0.1) * (z - 0.1)
        assert d["stages"] == near(count - 1 + (last - 0.1) / (last - z), 1e-6), q
    t = run(
        "titration",
        c_analyte=0.1,
        V_analyte=[20, "mL"],
        c_titrant=0.2,
        pKa=[2.15, 7.2, 12.35],
        volumes=[1e-5],
    )
    assert t["equivalence_volumes"] == pytest.approx([1e-5, 2e-5, 3e-5]) and t["equivalence_pH"][
        0
    ] == pytest.approx((2.15 + 7.2) / 2, abs=0.05)
    r = run("chemical_reactor", type="plug_flow", order=0.5, k=0.01, c0=4, V=1, Q=0.01)
    assert r["concentration"] == near((2 - 0.5) ** 2) and r["time"] == near(100)
    assert run("chemical_reactor", type="stirred", order=2, k=1, c0=2, time=1)[
        "concentration"
    ] == near(1)
    e = run(
        "chemical_equilibrium",
        coefficients={"A": -1, "B": -1, "C": 1, "D": 1},
        start={"A": 1, "B": 2, "C": 0.5},
        K=4,
    )["concentrations"]
    assert e["C"] * e["D"] / (e["A"] * e["B"]) == near(4) and e["A"] + e["C"] == near(1.5)


def test_tables_defaults_and_branches() -> None:
    for name, (kr, z0, zmin) in {
        "I": (0.17, 0.01, 2),
        "II": (0.19, 0.05, 4),
        "III": (0.20, 0.10, 5),
        "IV": (0.22, 0.30, 8),
        "V": (0.23, 0.70, 12),
    }.items():
        ln = math.log(20 / z0)
        ce = kr**2 * ln * (7 + ln)
        assert run("snow_wind_load", mode="wind", v_ref=20, terrain=name, z=20)[
            "exposure_coefficient"
        ] == near(ce)
        low = run("snow_wind_load", mode="wind", v_ref=20, terrain=name, z=0.5)["load"]
        assert low == near(
            run("snow_wind_load", mode="wind", v_ref=20, k_r=kr, z_0=z0, z_min=0.1, z=zmin)["load"]
        )
    d = run(
        "concrete_section", b=0.3, d=0.45, A_s=3e-3, A_s2=1.5e-3, d_2=0.05, f_ck=30e6, f_yk=450e6
    )
    x, fyd = d["neutral_axis"], 450e6 / 1.15
    top = min(200e9 * 0.0035 * (x - 0.05) / x, fyd)
    push = 0.8 * 0.3 * x * 17e6
    assert push + 1.5e-3 * top == near(3e-3 * fyd) and d["M_Rd"] == near(
        push * (0.45 - 0.4 * x) + 1.5e-3 * top * 0.4
    )
    w = run(
        "retaining_wall",
        weights=[[50000, 1]],
        thrust=10000,
        thrust_arm=1,
        B=2,
        mu=0.5,
        vertical_thrust=5000,
    )
    assert (
        w["vertical_load"] == 55000
        and w["overturning_safety"] == near(6)
        and w["sliding_safety"] == near(2.75)
    )
    by_torque = run("engine_power", bore=0.1, stroke=0.1, n=[3000, "rpm"], torque=100)
    assert by_torque["power"] == near(100 * 100 * math.pi)
    assert run("chain_drive", pitch=0.01, z1=20, z2=20)["speed_variation"] == near(
        1 - math.cos(math.pi / 20)
    )
    duct = run("air_duct", Q=0.1)
    assert duct["velocity"] == near(4) and math.pi / 4 * duct["diameter"] ** 2 * 4 == near(0.1)
    assert run("strain_bridge", V_ex=1, gauge_factor=2, strain=1e-4, bridge="full_poisson")[
        "linear_output"
    ] == near(2 * 1e-4 * 2.6 / 4)
    flows = {
        "level": "10",
        "disks": 6,
        "disk_size": [1, "TB"],
        "rebuild_rate": [100, "MB/s"],
        "afr": 0.05,
    }
    lam = -math.log(0.95) / 8760
    assert run("raid_storage", **flows)["data_loss_per_year"] == near(
        -math.expm1(-3 * 2 * lam * lam * 1e4 / 3600 * 8760)
    )
    assert run(
        "raid_storage", level="10", disks=4, disk_size=[1, "TB"], disk_iops=100, read_share=0.5
    )["iops"] == near(400 / 1.5)
    q = run("geodesic", **{"from": [40, 0], "to": [39, -10]})
    assert 180 < q["rhumb_bearing_deg"] < 270 and 0 <= q["initial_bearing_deg"] < 360
    vals = run(
        "spectrum",
        samples=(3 * np.cos(2 * math.pi * 5 * np.arange(200) / 100)).tolist(),
        fs=100,
        window="flattop",
    )
    assert vals["peaks"][0] == pytest.approx([5, 3], rel=1e-6)


def test_strange_inputs_are_explained() -> None:
    assert "at most 1000" in bad(
        "chemical_reactor", type="stirred_series", tanks=10**9, k=1, c0=1, conversion=0.5
    )
    assert "a list of 2 names" in bad("markov_chain", P=[[1, 0], [0, 1]], states=3)
    assert "300 s" in bad("rocket_flight", dry_mass=1, propellant_mass=1, thrust=100, burn_time=1e6)
    assert "larger than the cup" in bad("deep_drawing", d=0.1, h=1e-14, t=0.001)
    assert "ZeroDivision" not in bad("critical_speed", d=0.03, L=1e300)


def test_published_example_of_a_two_channel_safety_function() -> None:
    """CS Engineering case study, IEC 62061 architecture D: 8.0129E-10 from 8.0E-9, DC 0.99, beta 0.1, T1 2.5E6 h, T2 0.5 h."""
    year = 8760
    f = run(
        "safety_function",
        channels=2,
        mttf_d=1 / (8e-9 * year),
        dc=0.99,
        beta=0.1,
        test_interval=0.5,
        mission_time=2.5e6 / year,
    )
    assert f["pfh_d"] == near(8.0129e-10, 1e-5)


def test_bare_numbers_that_cannot_be_si_are_refused() -> None:
    """Seen with a local model: 74 for a battery in Wh, 0.2 for a wear in mm, 0.035 for a copper layer in mm."""
    assert '[74, "Wh"]' in bad("multirotor_hover", mass=1.5, rotors=4, D=0.254, battery_energy=74)
    wear = {"F": 400, "d": 0.02, "L": 0.02, "n": [60, "rpm"], "wear_rate": 2e-6}
    assert '[0.2, "mm"]' in bad("bushing_wear", wear_allowed=0.2, **wear)
    assert run("bushing_wear", wear_allowed=[0.2, "mm"], **wear)["life_hours"] == near(
        run("bushing_wear", wear_allowed=2e-4, **wear)["life_hours"]
    )
    assert '"um"' in bad("pcb_track", I=2, thickness=0.035)
    assert "too large" in bad("column_resistance", A=453.4, I=1.15857e-7, L=2, fy=235e6)
    assert run("raid_storage", level=6, disks=8, disk_size=[16, "TB"])["usable"] == near(96e12)


def test_results_stay_the_same() -> None:
    """Every output of every example, as checked for 0.36.0: a change must be wanted and explained in the changelog."""
    saved = json.loads((ROOT / "tests/results_v036.json").read_text(encoding="utf-8"))
    examples = json.loads((ROOT / "tests/examples_v036.json").read_text(encoding="utf-8"))
    assert set(saved) == {k for k in examples if not k.startswith(("project_", "chain_"))}

    def same(a: object, b: object, path: str) -> None:
        if isinstance(a, dict) and isinstance(b, dict):
            assert set(a) == set(b), path
            for k in a:
                same(a[k], b[k], f"{path}.{k}")
        elif isinstance(a, list) and isinstance(b, list):
            assert len(a) == len(b), path
            for i, (x, y) in enumerate(zip(a, b, strict=True)):
                same(x, y, f"{path}[{i}]")
        elif isinstance(a, float | int) and isinstance(b, float | int) and not isinstance(a, bool):
            assert a == pytest.approx(b, rel=1e-6, abs=1e-9), path
        else:
            assert a == b, path

    for name, rows in saved.items():
        for i, row in enumerate(rows):
            same(run(name, **examples[name][i]), row, f"{name}[{i}]")
