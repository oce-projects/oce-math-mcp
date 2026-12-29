"""Bearings and drives (D156), constructions (D157): methods independent of the code, limit cases, published examples."""

from __future__ import annotations

import math

import numpy as np
import pytest

from tests.conftest import call, ok
from tests.test_projects_d154 import bad, run


def warned(op: str, **params: object) -> str:
    return " ".join(call("eng_calc", operation=op, params=params)["warnings"])


# ---------------------------------------------------------------- bearings and drives


def test_reactions_balance_and_match_the_frame() -> None:
    f = [{"x": 0.08, "y": -1200, "z": 440}, {"x": 0.27, "y": -600, "moment_y": 12}]
    out = run("shaft_reactions", support_a=0, support_b=0.2, forces=f)
    ya, yb = out["a_components"][0], out["b_components"][0]
    assert ya + yb == pytest.approx(1800)
    assert yb * 0.2 + 12 == pytest.approx(1200 * 0.08 + 600 * 0.27)
    frame = ok(
        "eng_calc",
        operation="frame",
        params={
            "nodes": [[0, 0], [0.08, 0], [0.2, 0]],
            "members": [[1, 2], [2, 3]],
            "supports": [[1, 1, 1, 0], [3, 0, 1, 0]],
            "E": 2e11,
            "A": 1e-3,
            "I": 1e-7,
            "loads": [[2, 0, -1200, 0]],
        },
    )
    alone = run("shaft_reactions", support_a=0, support_b=0.2, forces=[{"x": 0.08, "y": -1200}])
    assert alone["bending_max"] == pytest.approx(max(frame["moment_max"]))
    assert alone["bending_at"] == 0.08


def test_critical_speed_limits() -> None:
    d, length, e, rho = 0.03, 0.5, 210e9, 7850
    bare = run("critical_speed", d=d, L=length)
    # eigenvalue of the beam by finite differences
    n = 400
    h = length / n
    k = np.diag([-2.0] * (n - 1)) + np.diag([1.0] * (n - 2), 1) + np.diag([1.0] * (n - 2), -1)
    w2 = (
        np.linalg.eigvalsh(k @ k).min()
        / h**4
        * e
        * (math.pi * d**4 / 64)
        / (rho * math.pi * d * d / 4)
    )
    assert bare["critical_speed"] == pytest.approx(math.sqrt(w2), rel=1e-4)
    heavy = run("critical_speed", d=d, L=length, rho=1e-6, masses=[[4, 0.25]])
    stiff = 48 * e * (math.pi * d**4 / 64) / length**3
    assert heavy["critical_speed"] == pytest.approx(math.sqrt(stiff / 4), rel=1e-6)


def test_bushing_life_is_linear() -> None:
    base = {"F": 400, "d": 0.02, "L": 0.02, "wear_rate": 2e-6, "wear_allowed": 0.0002}
    out = run("bushing_wear", n=[60, "rpm"], **base)
    assert out["pressure"] == pytest.approx(1e6)
    assert out["speed"] == pytest.approx(math.pi * 0.02)
    # depth = volume / area: K F s / (d L) with s the sliding distance
    s = 0.0002 * (0.02 * 0.02) / (2e-6 * 1e-9 * 400)
    assert out["life_hours"] == pytest.approx(s / out["speed"] / 3600)
    swing = run("bushing_wear", swing_deg=180, cycles_per_second=1, **base)
    assert swing["speed"] == pytest.approx(out["speed"])
    assert run("bushing_wear", n=[60, "rpm"], pv_limit=0.05, **base)["suitable"] is False
    assert "wear_rate" in bad("bushing_wear", F=1, d=1, L=1, n=[1, "rpm"], wear_allowed=1e-4)


def test_spectrum_agrees_with_bearing_life_and_miner() -> None:
    one = run("bearing_spectrum", C=14000, segments=[[3000, [1500, "rpm"], 1]])
    assert one["life_hours"] == pytest.approx(
        run("bearing_life", C=14000, P=3000, type="ball", n=[1500, "rpm"])["L10h"]
    )
    seg = [[3000, [1500, "rpm"], 0.3], [1500, [500, "rpm"], 0.7]]
    out = run("bearing_spectrum", C=14000, segments=seg, type="roller")
    damage = sum(s * 3600 * n[0] / 60 / (1e6 * (14000 / f) ** (10 / 3)) for f, n, s in seg)
    assert out["life_hours"] == pytest.approx(1 / damage)


def test_linear_motion() -> None:
    g = run("linear_motion", kind="guide", C=20000, F=2000, speed=0.5)
    assert g["life_km"] == pytest.approx(50_000)
    s = run(
        "linear_motion",
        kind="screw",
        C=12000,
        F=1200,
        lead=0.005,
        n=[1500, "rpm"],
        root_diameter=0.017,
        free_length=0.8,
        support="supported_supported",
        efficiency=1,
    )
    assert s["life_km"] == pytest.approx(1000 * 1e6 * 0.005 / 1000)
    assert s["torque"] * 2 * math.pi == pytest.approx(1200 * 0.005)
    euler = run("euler_buckling", E=206e9, I=math.pi * 0.017**4 / 64, L=0.8, end="pinned_pinned")
    assert s["buckling_load"] == pytest.approx(euler["P_cr"])
    assert s["critical_rpm"] == pytest.approx(
        run("critical_speed", d=0.017, L=0.8, E=206e9)["critical_rpm"]
    )
    for name, end in (
        ("fixed_supported", "fixed_pinned"),
        ("fixed_fixed", "fixed_fixed"),
        ("fixed_free", "fixed_free"),
    ):
        b = run(
            "linear_motion",
            kind="screw",
            F=1,
            lead=0.005,
            root_diameter=0.017,
            free_length=0.8,
            support=name,
        )
        assert b["buckling_load"] == pytest.approx(
            run("euler_buckling", E=206e9, I=math.pi * 0.017**4 / 64, L=0.8, end=end)["P_cr"],
            rel=1e-5,
        )


def test_chain() -> None:
    out = run("chain_drive", pitch=0.0127, z1=17, z2=17, center=0.4, n1=[700, "rpm"], P=2000)
    assert out["links"] == pytest.approx(2 * 0.4 / 0.0127 + 17)
    assert out["center_exact"] == pytest.approx((out["links_even"] - 17) / 2 * 0.0127)
    assert out["pull"] * out["speed"] == pytest.approx(2000)
    assert out["d1"] == pytest.approx(0.0127 / math.sin(math.pi / 17))


def test_worm_is_a_screw() -> None:
    w = {"m": 0.004, "z1": 1, "z2": 40, "d1": 0.04, "mu": 0.06}
    out = run("worm_gear", T1=2.5, alpha_deg=1e-6, **w)
    g = math.atan(0.1)
    assert out["efficiency"] == pytest.approx(
        math.tan(g) / math.tan(g + math.atan(0.06))
    )  # square thread
    assert out["T2"] == pytest.approx(2.5 * 40 * out["efficiency"])
    assert run("worm_gear", **{**w, "mu": 0.12})["self_locking"] is True
    assert out["self_locking"] is False
    assert "own brake" in warned("worm_gear", **{**w, "mu": 0.12})


def test_bevel_and_contact() -> None:
    out = run("bevel_gear", m=0.003, z1=20, z2=20, b=0.01, T1=30)
    assert out["cone_angle_1_deg"] == pytest.approx(45)
    assert out["radial_1"] == pytest.approx(out["axial_1"])
    assert run("bevel_gear", m=0.01, z1=20, z2=40, shaft_angle_deg=60)[
        "cone_angle_1_deg"
    ] == pytest.approx(math.degrees(math.atan(math.sin(math.pi / 3) / 2.5)))
    # two cylinders with the radii of curvature of the flanks at the pitch point
    a = math.radians(20)
    d1, d2, ft = 0.036, 0.108, 2 * 10 / 0.036
    hertz = run(
        "contact_hertz",
        geometry="cylinder",
        F=ft / math.cos(a),
        R1=d1 / 2 * math.sin(a),
        R2=d2 / 2 * math.sin(a),
        L=0.02,
        E1=206e9,
        E2=206e9,
        nu1=0.3,
        nu2=0.3,
    )
    gear = run("gear_contact", m=0.002, z1=18, z2=54, b=0.02, T1=10)
    key = next(k for k in hertz if k in ("p_max", "p0", "p_0"))
    assert gear["contact_stress"] == pytest.approx(hertz[key], rel=1e-9)


def test_keys_brakes_ropes() -> None:
    k = run("key_joint", d=0.03, T=120, b=0.008, h=0.007, l=0.04, p_allow=1e8)
    assert k["bearing_pressure"] == pytest.approx(8000 / (0.0035 * 0.04))
    assert k["length_for_p_allow"] * 0.0035 * 1e8 == pytest.approx(8000)
    wear = run("brake_clutch", kind="disc", mu=0.35, F=2000, r_o=0.08, r_i=0.05)
    press = run(
        "brake_clutch", kind="disc", mu=0.35, F=2000, r_o=0.08, r_i=0.05, theory="uniform_pressure"
    )
    r = np.linspace(0.05, 0.08, 200_001)
    p = press["pressure_max"]
    assert press["torque"] == pytest.approx(
        2 * 0.35 * p * 2 * math.pi * np.trapezoid(r * r, r), rel=1e-6
    )
    assert wear["torque"] == pytest.approx(
        2 * 0.35 * wear["pressure_max"] * 0.05 * 2 * math.pi * np.trapezoid(r, r), rel=1e-6
    )
    stop = run("brake_clutch", kind="block", mu=0.4, F=1000, r=0.1, inertia=0.5, omega=100)
    assert stop["heat"] == pytest.approx(0.5 * 0.5 * 100**2)
    band = run("brake_clutch", kind="band", mu=0.3, wrap_deg=180, r=0.1, F=100)
    assert band["torque"] == pytest.approx(100 * (math.exp(0.3 * math.pi) - 1) * 0.1)
    rope = run(
        "rope_drum",
        load=10000,
        parts=4,
        sheave_efficiency=1,
        rope_diameter=0.008,
        drum_diameter=0.2,
        speed=0.1,
    )
    assert rope["rope_pull"] == pytest.approx(2500)
    assert rope["power"] == pytest.approx(1000)


# ---------------------------------------------------------------- constructions


def test_column_curves() -> None:
    # Perry-Robertson: the reduced load is where the first fibre yields, with the bow eta = alpha (l - 0.2)
    base = {"A": 4.534e-4, "I": 1.15857e-7, "L": 2, "fy": 235e6}
    for curve, alpha in (("a0", 0.13), ("a", 0.21), ("b", 0.34), ("c", 0.49), ("d", 0.76)):
        out = run("column_resistance", curve=curve, **base)
        x, lam = out["chi"], out["relative_slenderness"]
        assert x + alpha * (lam - 0.2) * x / (1 - x * lam * lam) == pytest.approx(1)
    assert run("column_resistance", **{**base, "L": 0.1})["chi"] == 1
    c = run("column_resistance", N=12000, gamma_M1=1.05, **base)
    assert c["N_b_Rd"] == pytest.approx(38.1e3, rel=2e-3)
    assert c["N_cr"] == pytest.approx(
        run("euler_buckling", E=210e9, I=base["I"], L=2, end="pinned_pinned")["P_cr"]
    )
    assert "perfect" in warned("euler_buckling", E=210e9, I=1e-7, L=2, end="pinned_pinned")


def test_snow_and_wind() -> None:
    for angle, mu in ((0, 0.8), (30, 0.8), (45, 0.4), (60, 0), (75, 0)):
        assert run("snow_wind_load", mode="snow", q_ground=1000, roof_deg=angle)[
            "load"
        ] == pytest.approx(1000 * mu)
    # terrain II at 10 m: c_e = 2.35, the value printed on the curves of the standards
    w = run("snow_wind_load", mode="wind", v_ref=25, terrain="II", z=10, area=2)
    assert w["reference_pressure"] == pytest.approx(390.625)
    assert w["exposure_coefficient"] == pytest.approx(2.35, abs=0.005)
    low = run("snow_wind_load", mode="wind", v_ref=25, terrain="II", z=1)
    assert low["load"] == run("snow_wind_load", mode="wind", v_ref=25, terrain="II", z=4)["load"]


def test_footing() -> None:
    inside = run("footing_pressure", B=2, L=1, N=100e3, M_B=20e3)
    assert inside["max_pressure"] == pytest.approx(100e3 / 2 + 20e3 / (1 * 2**2 / 6))
    out = run("footing_pressure", B=2, L=1, N=100e3, M_B=50e3)
    x = out["contact_share"] * 2
    assert out["max_pressure"] * x / 2 == pytest.approx(100e3)  # the triangle carries the load
    assert x / 3 == pytest.approx(1 - 0.5)  # under its centre of gravity
    assert "overturns" in bad("footing_pressure", B=2, L=1, N=1, M_B=1)


def test_bearing_capacity() -> None:
    # classical values at 30 degrees: Nq 18.4, Nc 30.1, Ng (2 (Nq - 1) tan) 20.1
    s = run("bearing_capacity", B=1, gamma=18000, depth=1, phi_deg=30)
    assert (s["N_q"], s["N_c"], s["N_gamma"]) == pytest.approx((18.40, 30.14, 20.09), abs=0.01)
    assert s["bearing_capacity"] == pytest.approx(18000 * s["N_q"] + 0.5 * 18000 * s["N_gamma"])
    u = run("bearing_capacity", B=1, L=1, gamma=18000, c_u=50e3)
    assert u["bearing_capacity"] == pytest.approx(1.2 * (math.pi + 2) * 50e3)
    tilted = run("bearing_capacity", B=1, gamma=18000, depth=1, phi_deg=30, N=1e5, H=2e4)
    assert tilted["i_q"] == pytest.approx(0.8**2) and tilted["i_gamma"] == pytest.approx(0.8**3)
    assert "slides" in bad("bearing_capacity", B=1, gamma=18000, phi_deg=30, N=1e4, H=2e4)


def test_settlement() -> None:
    wide = run("soil_settlement", q=1e5, B=1e6, L=1e6, layers=[[2, 1e7]])
    assert wide["settlement"] == pytest.approx(1e5 * 2 / 1e7, rel=1e-5)
    out = run("soil_settlement", q=1e5, B=2, L=2, layers=[[4, 1e7]], step=0.01)
    exact = 1e5 * 4 / 1e7 * (1 / 2 - 1 / 6)  # integral of 1 / (2 + z)^2 from 0 to 4
    assert out["settlement"] == pytest.approx(exact, rel=1e-5)


def test_earth_pressure_against_a_wedge_search() -> None:
    g, h, phi, d = 18000.0, 3.0, math.radians(32), math.radians(20)
    best = 0.0
    for t in np.linspace(
        math.radians(33), math.radians(89), 20001
    ):  # Coulomb: the worst sliding wedge
        w = 0.5 * g * h * h / math.tan(t)
        best = max(best, w * math.sin(t - phi) / math.cos(t - phi - d))
    out = run("earth_pressure", H=h, gamma=g, phi_deg=32, delta_deg=20)
    assert out["soil_force"] == pytest.approx(best, rel=1e-6)
    rankine = run("earth_pressure", H=h, gamma=g, phi_deg=30, q=5000)
    assert rankine["coefficient"] == pytest.approx(1 / 3)
    assert rankine["total_force"] == pytest.approx((0.5 * g * 9 + 5000 * 3) / 3)
    assert rankine["arm"] == pytest.approx((27000 * 1 + 5000 * 1.5) / 32000)
    assert run("earth_pressure", H=h, gamma=g, phi_deg=30, state="passive")[
        "coefficient"
    ] == pytest.approx(3)
    wet = run("earth_pressure", H=h, gamma=g, gamma_sat=20000, phi_deg=30, water_depth=0)
    assert wet["water_force"] == pytest.approx(9810 * 4.5)
    assert wet["soil_force"] == pytest.approx((20000 - 9810) * 4.5 / 3)
    crack = run("earth_pressure", H=h, gamma=g, phi_deg=30, c=5000)
    z0 = 2 * 5000 / (g * math.sqrt(1 / 3))
    assert crack["soil_force"] == pytest.approx(0.5 * g / 3 * (3 - z0) ** 2)
    assert "unsafe" in bad(
        "earth_pressure", H=3, gamma=18000, phi_deg=30, state="passive", delta_deg=10
    )


def test_wall_and_slope() -> None:
    out = run(
        "retaining_wall",
        weights=[[60000, 1.4], [25000, 0.4]],
        thrust=30000,
        thrust_arm=1,
        B=2.2,
        mu=0.5,
    )
    assert out["overturning_safety"] == pytest.approx(94000 / 30000)
    assert out["sliding_safety"] == pytest.approx(85000 * 0.5 / 30000)
    assert out["resultant_from_toe"] == pytest.approx(64000 / 85000)
    assert "below 1.5" in warned(
        "retaining_wall",
        weights=[[60000, 1.4], [25000, 0.4]],
        thrust=30000,
        thrust_arm=1,
        B=2.2,
        mu=0.5,
    )
    dry = run("slope_stability", slope_deg=20, phi_deg=20, gamma=19000, z=3)
    assert dry["safety"] == pytest.approx(1)


def test_concrete_section() -> None:
    base = {"b": 0.3, "h": 0.5, "d": 0.45, "f_ck": 25e6, "f_yk": 450e6}
    out = run("concrete_section", A_s=942e-6, M=100e3, **base)
    fcd, fyd = 0.85 * 25e6 / 1.5, 450e6 / 1.15
    x = 942e-6 * fyd / (0.8 * 0.3 * fcd)
    assert out["neutral_axis"] == pytest.approx(x)
    assert out["M_Rd"] == pytest.approx(942e-6 * fyd * (0.45 - 0.4 * x))
    back = run("concrete_section", A_s=out["A_s_required"], **base)
    assert back["M_Rd"] == pytest.approx(100e3)
    k = 1 + math.sqrt(200 / 450)
    assert out["V_Rd_c"] == pytest.approx(
        0.12 * k * (100 * 942 / (300 * 450) * 25) ** (1 / 3) * 300 * 450
    )
    double = run("concrete_section", A_s=2500e-6, A_s2=1000e-6, d_2=0.04, **base)
    assert double["M_Rd"] > run("concrete_section", A_s=2500e-6, **base)["M_Rd"]
    assert "brittle" in warned("concrete_section", A_s=6000e-6, **base)
    assert run("concrete_section", M=900e3, **base)["A_s_required"] is None


def test_timber_stairs_anchors() -> None:
    t = run(
        "timber_beam",
        b=0.12,
        h=0.24,
        L=4,
        q=4000,
        f_mk=24e6,
        f_vk=4e6,
        k_mod=0.8,
        E=11e9,
        q_service=2800,
        k_def=0.6,
    )
    beam = run(
        "beam_calc",
        support="simply_supported",
        load="uniform",
        L=4,
        q=2800,
        E=11e9,
        I=0.12 * 0.24**3 / 12,
    )
    deflection = next(
        v
        for k, v in beam.items()
        if k in ("f_max", "w_max", "y_max", "delta_max", "v_max", "deflection_max")
    )
    assert t["deflection"] == pytest.approx(abs(deflection))
    assert t["bending_stress"] == pytest.approx(8000 / (0.12 * 0.24**2 / 6))
    assert t["bending_utilisation"] == pytest.approx(t["bending_stress"] / (24e6 * 0.8 / 1.3))
    s = run("stairs_ramp", height=2.9)
    assert (
        s["risers"] == 17
        and s["rise"] * 17 == pytest.approx(2.9)
        and s["blondel"] == pytest.approx(0.63)
    )
    assert run("stairs_ramp", height=0.5, max_slope=0.08)["run_needed"] == pytest.approx(6.25)
    a = run("facade_anchors", wind_pressure=1000, anchor_capacity=12000, area=100)
    assert a["area_per_anchor"] == pytest.approx(8) and a["anchors"] == 13
