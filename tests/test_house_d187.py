"""Steel, wind, earthquake, concrete, timber, masonry, piles, roofs, heating, wells, irrigation, curves (D187)."""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest
from scipy.optimize import brentq

from oce_math_mcp.tools.eng_house import row_resistance
from tests.conftest import ROOT, call, ok

EXAMPLES = json.loads((ROOT / "tests/examples_v050.json").read_text(encoding="utf-8"))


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


def c(x: float) -> list[Any]:
    return [x, "C"]


PURE = {
    *(
        "ok",
        "utilisation",
        "section_class",
        "chi_y",
        "chi_z",
        "lambda_LT",
        "chi_LT",
        "section_utilisation",
        "buckling_utilisation",
    ),
    *(
        "force_coefficient",
        "soil_factor",
        "weight_share",
        "cracked",
        "span_over_deflection",
        "mode",
        "effective_in_row",
        "lambda_m",
    ),
    *(
        "k_crit",
        "bending_utilisation",
        "lambda_y",
        "lambda_z",
        "k_c_y",
        "k_c_z",
        "column_utilisation",
        "support_utilisation",
    ),
    *(
        "slenderness",
        "phi_end",
        "phi_middle",
        "shear_utilisation",
        "group_efficiency",
        "tiles",
        "battens",
        "loops",
    ),
    *("critical_path", "u", "emitters", "flow_variation", "wells", "cost", "annual_energy_kwh"),
}


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples_answer_with_formula_and_units(op: str) -> None:
    for params in EXAMPLES[op]:
        r = call("eng_calc", operation=op, params=params)
        assert r["ok"] and r["formula_used"] and r["formatted"], r
        if op != "building_heat_load":
            assert set(r["result"]) - PURE <= set(r["units"] or {}), (
                op,
                set(r["result"]) - PURE - set(r["units"] or {}),
            )


# ---------------------------------------------------------------- steel


def test_lateral_buckling_of_a_published_beam() -> None:
    """Access Steel SX001: IPE 330 S235 over 5.70 m, load on the top flange, M_cr = 113.9 kN m."""
    r = run(
        "steel_member", profile="IPE 330", fy=235e6, L=5.7, M_y=90e3, C1=1.127, C2=0.454, z_g=0.165
    )
    assert r["M_cr"] == near(113.9e3, 0.005) and r["lambda_LT"] == near(1.288, 0.004)
    held = run("steel_member", profile="IPE 330", fy=235e6, L=5.7, M_y=90e3, L_LT=0.5)
    assert held["chi_LT"] > 0.98 and held["M_y_Rd"] == near(804.3e-6 * 235e6, 0.002)


def test_compression_agrees_with_the_column_operation() -> None:
    s = run("steel_profile", profile="HEA 200")
    one = run("steel_member", profile="HEA 200", fy=355e6, L=4, N=400e3)
    col = run("column_resistance", A=s["A"], I=s["Iz"], L=4, fy=355e6, curve="c")
    assert one["N_b_Rd"] == near(col["N_b_Rd"]) and one["utilisation"] == near(
        400e3 / col["N_b_Rd"]
    )


def test_bending_with_compression_by_annex_b() -> None:
    r = run("steel_member", profile="HEA 200", fy=235e6, L=4, N=300e3, M_y=30e3, C_m=0.9)
    a = r["N_Rd"]
    ny, nz = 300e3 / (r["chi_y"] * a), 300e3 / (r["chi_z"] * a)
    lam_z = math.sqrt(a / (math.pi**2 * 210e9 * run("steel_profile", profile="HEA 200")["Iz"] / 16))
    lam_y = math.sqrt(a / (math.pi**2 * 210e9 * run("steel_profile", profile="HEA 200")["Iy"] / 16))
    kyy = 0.9 * (1 + min(lam_y - 0.2, 0.8) * ny)
    kzy = 1 - 0.1 * min(lam_z, 1) / (0.9 - 0.25) * nz
    want = max(ny + kyy * 30e3 / r["M_b_Rd"], nz + kzy * 30e3 / r["M_b_Rd"])
    assert r["buckling_utilisation"] == near(want)
    more = run(
        "steel_member", profile="HEA 200", fy=235e6, L=4, N=300e3, M_y=30e3, M_z=10e3, C_m=0.9
    )
    assert more["buckling_utilisation"] > want
    assert "class 4" in bad("steel_member", profile="IPE 600", fy=355e6, L=4, N=1e5)


def test_shear_eats_the_moment() -> None:
    q = {"profile": "IPE 300", "fy": 235e6, "L": 1, "L_LT": 0.3}
    free, tight = (
        run("steel_member", **q, M_y=1e3, V=100e3),
        run("steel_member", **q, M_y=1e3, V=300e3),
    )
    s = run("steel_profile", profile="IPE 300")
    lost = (2 * 300e3 / tight["V_Rd"] - 1) ** 2 * (0.3 - 2 * 0.0107) ** 2 * 0.0071 / 4 * 235e6
    assert free["M_y_Rd"] == near(s["Wpl_y"] * 235e6) and tight["M_y_Rd"] == near(
        free["M_y_Rd"] - lost
    )
    assert not run("steel_member", **q, V=400e3)["ok"]


# ---------------------------------------------------------------- wind and earthquake


def test_wind_coefficients_of_the_tables() -> None:
    q = {"q_p": 1000, "h": 6, "b": 12, "d": 9}
    roof = run("wind_pressure", **q, shape="duopitch", pitch_deg=15)["zones"]
    assert [roof[z]["cpe_min"] for z in "FGHIJ"] == [-0.9, -0.8, -0.3, -0.4, -1.0]
    assert [roof[z]["cpe_max"] for z in "FGHIJ"] == [0.2, 0.2, 0.2, 0, 0]
    assert roof["F"]["net_min"] == near(-1100) and roof["F"]["net_max"] == near(500)
    half = run("wind_pressure", **q, shape="monopitch", pitch_deg=22.5, wind_from="high")["zones"]
    assert half["F"]["cpe_min"] == near(-1.8) and half["H"]["cpe_min"] == near(-0.85)
    walls = run("wind_pressure", q_p=1000, h=6, b=12, d=6)
    assert walls["overall_pressure"] == near(0.85 * 1300) and walls["e"] == 12
    tall = run("wind_pressure", q_p=1000, h=30, b=6, d=6)
    assert tall["overall_pressure"] == near(1500)
    assert run("wind_pressure", q_p=1000, h=6, b=12, d=6, inside=0)["suction_max"] == near(-1200)


def test_wind_on_scaffold_and_sign() -> None:
    r = run(
        "wind_pressure",
        q_p=700,
        shape="scaffold",
        solidity=0.5,
        anchor_area=16,
        anchor_resistance=7000,
    )
    assert r["anchor_force"] == near(700 * 0.65 * 16) and not r["ok"]
    assert run("wind_pressure", q_p=700, shape="signboard", area=3)["force"] == near(1.8 * 2100)


def test_design_spectrum_and_floor_forces() -> None:
    q = {"a_g": 0.15, "soil": "C", "q": 2, "masses": [100e3, 100e3, 50e3], "heights": [3, 6, 9]}
    r = run("seismic_load", **q)
    assert r["T1"] == near(0.05 * 9**0.75) and r["design_acceleration"] == near(0.15 * 1.15 * 1.25)
    assert r["base_shear"] == near(r["design_acceleration"] * 9.80665 * 250e3 * 0.85)
    assert sum(r["floor_forces"]) == near(r["base_shear"]) and r["floor_forces"][1] == near(
        2 * r["floor_forces"][0]
    )
    assert r["storey_shears"][0] == near(r["base_shear"])
    assert r["overturning_moment"] == near(
        sum(f * z for f, z in zip(r["floor_forces"], (3, 6, 9), strict=True))
    )
    slow = run("seismic_load", **q, T1=1.0)
    assert slow["design_acceleration"] == near(0.15 * 1.15 * 1.25 * 0.6)
    late = run(
        "seismic_load", a_g=0.3, soil="A", spectrum="type2", q=1, masses=[1e5], heights=[3], T1=0.9
    )
    assert late["design_acceleration"] == near(0.3 * 2.5 * 0.25 / 0.9)
    last = run(
        "seismic_load", a_g=0.3, soil="A", spectrum="type2", q=1, masses=[1e5], heights=[3], T1=1.5
    )
    assert last["design_acceleration"] == near(0.3 * 2.5 * 0.25 * 1.2 / 1.5**2)
    two = run("seismic_load", a_g=0.15, masses=[1e5, 1e5], heights=[3, 6])
    assert two["base_shear"] == near(two["design_acceleration"] * 9.80665 * 2e5)


def test_italian_soil_factors() -> None:
    r = run("seismic_load", a_g=0.2, soil="C", code="ntc", F0=2.5, Tc_star=0.3)
    assert (
        r["soil_factor"] == near(1.4)
        and r["T_C"] == near(1.05 * 0.3**0.67)
        and r["T_D"] == near(2.4)
    )
    assert (
        run("seismic_load", a_g=0.05, soil="B", code="ntc", F0=2.5, Tc_star=0.3)["soil_factor"]
        == 1.2
    )


# ---------------------------------------------------------------- concrete


def test_cracked_section_against_fibres() -> None:
    q = {
        "b": 0.6,
        "h": 0.5,
        "d": 0.45,
        "A_s": 1.5e-3,
        "A_s2": 4e-4,
        "d_2": 0.04,
        "b_w": 0.25,
        "h_f": 0.1,
        "M": 150e3,
        "f_ck": 25e6,
    }
    r = run("concrete_service", **q, creep=2)
    ecm = 22e9 * 3.3**0.3
    n = 200e9 / (ecm / 3)
    y = (np.arange(200_000) + 0.5) * 0.5 / 200_000
    w = np.where(y < 0.1, 0.6, 0.25) * 0.5 / 200_000
    x = r["neutral_axis"]
    top = y < x
    force = np.sum(w[top] * (x - y[top])) + (n - 1) * 4e-4 * (x - 0.04) - n * 1.5e-3 * (0.45 - x)
    second = (
        np.sum(w[top] * (x - y[top]) ** 2)
        + (n - 1) * 4e-4 * (x - 0.04) ** 2
        + n * 1.5e-3 * (0.45 - x) ** 2
    )
    assert abs(force) < 1e-7 and r["I_cracked"] == near(second, 1e-4)
    assert r["steel_stress"] == near(n * 150e3 * (0.45 - x) / second, 1e-4)
    # whole section: centroid and inertia by hand
    area = np.sum(w) + (n - 1) * 1.9e-3
    g = (np.sum(w * y) + (n - 1) * (4e-4 * 0.04 + 1.5e-3 * 0.45)) / area
    whole = np.sum(w * (y - g) ** 2) + (n - 1) * (4e-4 * (g - 0.04) ** 2 + 1.5e-3 * (0.45 - g) ** 2)
    assert r["I_uncracked"] == near(whole, 1e-4)
    assert r["cracking_moment"] == near(0.3 * 25 ** (2 / 3) * 1e6 * whole / (0.5 - g), 1e-4)


def test_cracks_deflection_and_anchorage() -> None:
    q = {"b": 1, "h": 0.2, "d": 0.165, "A_s": 785e-6, "M": 28e3, "f_ck": 25e6}
    r = run("concrete_service", **q, bar_d=0.010, cover=0.03, L=4.5, f_yk=450e6)
    deep = min(2.5 * 0.035, (0.2 - r["neutral_axis"]) / 3)
    rho = 785e-6 / deep
    assert r["crack_spacing"] == near(3.4 * 0.03 + 0.17 * 0.010 / rho)
    fct, ae = 0.3 * 25 ** (2 / 3) * 1e6, 200e9 / (22e9 * 3.3**0.3)
    strain = max(
        (r["steel_stress"] - 0.4 * fct / rho * (1 + ae * rho)) / 200e9,
        0.6 * r["steel_stress"] / 200e9,
    )
    assert r["crack_width"] == near(strain * r["crack_spacing"])
    # C25: f_bd 2.7 MPa, 36 diameters for B450C
    assert r["bond_strength"] == near(2.7e6, 0.01) and r["anchorage_length"] == near(
        0.0025 * 450e6 / 1.15 / r["bond_strength"]
    )
    part = 1 - 0.5 * (r["cracking_moment"] / 28e3) ** 2
    curve = 28e3 * 3 / (22e9 * 3.3**0.3) * (part / r["I_cracked"] + (1 - part) / r["I_uncracked"])
    assert r["deflection"] == near(5 / 48 * 4.5**2 * curve)
    stiff = run("concrete_service", **q, L=4.5, creep=0)
    assert stiff["deflection"] < r["deflection"]
    calm = run("concrete_service", **(q | {"M": 5e3}), bar_d=0.01, cover=0.03, L=4.5)
    assert not calm["cracked"] and calm["crack_width"] == 0
    assert calm["deflection"] == near(
        5 / 48 * 4.5**2 * 5e3 * 3 / (22e9 * 3.3**0.3) / calm["I_uncracked"]
    )


def test_punching_of_a_slab_and_of_a_footing() -> None:
    r = run("punching_shear", V=400e3, c1=0.3, d=0.2, rho=0.008, f_ck=25e6)
    assert r["control_perimeter"] == near(1.2 + 0.8 * math.pi) and r["resistance"] == near(
        0.12 * 2 * 20 ** (1 / 3) * 1e6
    )
    assert r["stress"] == near(1.15 * 400e3 / r["control_perimeter"] / 0.2)
    foot = run(
        "punching_shear", V=800e3, c1=0.4, d=0.5, rho=0.003, f_ck=25e6, soil_pressure=200e3, beta=1
    )
    assert foot["control_distance"] < 1.0
    a = foot["control_distance"]
    inside = 0.16 + 1.6 * a + math.pi * a * a
    assert foot["stress"] == near((800e3 - 200e3 * inside) / (1.6 + 2 * math.pi * a) / 0.5)
    corner = run("punching_shear", V=100e3, c1=0.3, d=0.2, rho=0.008, f_ck=25e6, position="corner")
    assert corner["control_perimeter"] == near(0.6 + 0.2 * math.pi)
    edge = run(
        "punching_shear", V=100e3, c1=0.3, c2=0.4, d=0.2, rho=0.008, f_ck=25e6, position="edge"
    )
    assert edge["control_perimeter"] == near(1.0 + 0.4 * math.pi)


# ---------------------------------------------------------------- timber


def test_johansen_modes_against_equilibrium() -> None:
    """Equal members and a rigid bar: 0.414 f_h t d; two plastic hinges: sqrt(2 M_y f_h d)."""
    rigid = run("timber_connection", d=0.020, t1=0.02, t2=0.02, f_u=800e6)
    fh = 0.082 * 0.8 * 350e6
    assert rigid["embedment"] == near(fh) and rigid["mode"] == "c"
    assert rigid["F_v_Rk"] == near((math.sqrt(2) - 1) * fh * 0.02 * 0.02)
    slim = run("timber_connection", d=0.008, t1=0.2, t2=0.2)
    my = 0.3 * 400 * 8**2.6 / 1e3
    fh8 = 0.082 * 0.92 * 350e6
    assert slim["mode"] == "f" and slim["yield_moment"] == near(my)
    assert slim["F_v_Rk"] == near(1.15 * math.sqrt(2 * my * fh8 * 0.008))
    two = run("timber_connection", d=0.008, t1=0.2, t2=0.2, shear="double")
    assert two["F_v_Rk"] == near(2 * slim["F_v_Rk"]) and two["mode"] == "k"


def test_one_hinge_modes_by_searching_the_hinge() -> None:
    """Mode d: the bar turns stiff in member 1 and bends in member 2: balance of the piece from the hinge to the head."""
    r = run("timber_connection", d=0.012, t1=0.05, t2=0.2)
    assert r["mode"] == "d"
    f, t1 = r["embedment"] * 0.012, 0.05  # N/m, the same in both members

    def balance(a: float) -> float:
        x = (
            t1 - 2 * a
        )  # a: end pressed the other way; x: place of the hinge, where the shear is zero
        return (
            f * (t1 - a) * (x + (t1 - a) / 2)
            - f * a * (x + t1 - a / 2)
            - f * x * x / 2
            - r["yield_moment"]
        )

    a: Any = brentq(balance, 0, t1 / 2)
    assert r["F_v_Rk"] == near(1.05 * f * (t1 - 2 * a))


def test_steel_plates_and_rows() -> None:
    q = {"d": 0.012, "t1": 0.06}
    fh, my = 0.082 * 0.88 * 350e6, 0.3 * 400 * 12**2.6 / 1e3
    mid = run("timber_connection", **q, plate="centre")
    base = fh * 0.06 * 0.012
    assert mid["F_v_Rk"] == near(
        2
        * min(
            base,
            base * (math.sqrt(2 + 4 * my / (fh * 0.012 * 0.06**2)) - 1),
            2.3 * math.sqrt(my * fh * 0.012),
        )
    )
    thin = run("timber_connection", **q, plate="thin")
    assert thin["F_v_Rk"] == near(min(0.4 * base, 1.15 * math.sqrt(2 * my * fh * 0.012)))
    row = run(
        "timber_connection", **q, plate="centre", in_row=4, a1=0.084, rows=2, k_mod=0.8, F=20e3
    )
    assert row["effective_in_row"] == near(4**0.9 * (84 / 156) ** 0.25) and row["joint_Rd"] == near(
        row["joint_Rk"] * 0.8 / 1.3
    )
    across = run("timber_connection", **q, plate="centre", in_row=4, a1=0.084, angle1_deg=90)
    assert across["effective_in_row"] == near(4) and across["embedment"] == near(fh / 1.53)
    rope = run("timber_connection", d=0.008, t1=0.2, t2=0.2, F_ax=1e6)
    assert rope["F_v_Rk"] == near(
        1.25 * run("timber_connection", d=0.008, t1=0.2, t2=0.2)["F_v_Rk"]
    )


def test_timber_buckling_support_and_notch() -> None:
    q = {"b": 0.1, "h": 0.3, "k_mod": 0.8, "E_05": 7.4e9}
    beam = run("timber_checks", **q, L_ef=8, f_mk=24e6)
    lam = math.sqrt(24e6 * 0.3 * 8 / (0.78 * 0.01 * 7.4e9))
    assert beam["lambda_m"] == near(lam) and beam["k_crit"] == near(1.56 - 0.75 * lam)
    col = run(
        "timber_checks", b=0.14, h=0.14, k_mod=0.8, E_05=7.4e9, N=50e3, L_y=2.8, L_z=2.8, f_c0k=21e6
    )
    rel = 2.8 / 0.14 * math.sqrt(12) / math.pi * math.sqrt(21 / 7400)
    k = 0.5 * (1 + 0.2 * (rel - 0.3) + rel * rel)
    assert col["k_c_y"] == near(1 / (k + math.sqrt(k * k - rel * rel))) and col["N_Rd"] == near(
        col["k_c_z"] * 0.0196 * 21e6 * 0.8 / 1.3
    )
    foot = run("timber_checks", **q, R=20e3, support=0.1, f_c90k=2.5e6)
    assert foot["support_resistance"] == near(0.1 * 0.13 * 2.5e6 * 0.8 / 1.3)
    cut = run("timber_checks", **q, notch_h=0.2, notch_x=0.05, f_vk=4e6)
    a = 2 / 3
    kv = 5 / (math.sqrt(300) * (math.sqrt(a * (1 - a)) + 0.8 / 6 * math.sqrt(1 / a - a * a)))
    assert cut["k_v"] == near(kv)
    slope = run("timber_checks", **q, notch_h=0.2, notch_x=0.05, notch_slope=3, f_vk=4e6)
    assert slope["k_v"] > cut["k_v"]
    both = run(
        "timber_checks",
        b=0.14,
        h=0.14,
        k_mod=0.8,
        E_05=7.4e9,
        N=50e3,
        L_y=2.8,
        L_z=2.8,
        f_c0k=21e6,
        L_ef=2.5,
        M=2e3,
        f_mk=24e6,
    )
    bend = 6 * 2e3 / 0.14**3 / (24e6 * 0.8 / 1.3)
    assert both["column_utilisation"] == near(col["column_utilisation"] + bend)


# ---------------------------------------------------------------- masonry and piles


def test_masonry_wall() -> None:
    r = run("masonry_wall", f_b=10e6, f_m=5e6, t=0.3, h=2.7, N=150e3, V=15e3)
    assert r["f_k"] == near(0.45e6 * 10**0.7 * 5**0.3) and r["slenderness"] == near(9)
    assert r["phi_end"] == near(0.9)
    assert r["phi_middle"] == near(0.9 * math.exp(-((7 / (23 - 37 * 0.05)) ** 2) / 2))
    assert r["V_Rd"] == near((0.2e6 + 0.4 * 0.5e6) / 2.5 * 0.3)
    held = run("masonry_wall", f_k=4e6, t=0.3, h=2.7, N=150e3, rho_n=0.75)
    assert held["slenderness"] == near(6.75)
    assert "limit is 27" in bad("masonry_wall", f_k=4e6, t=0.1, h=3, N=1e4)
    assert not run("masonry_wall", f_k=4e6, t=0.3, h=2.7, N=100e3, F_c=80e3, area_load=0.03)["ok"]


def test_pile_by_hand() -> None:
    layers = [
        {"h": 6, "gamma": 18000, "c_u": 40000},
        {"h": 8, "gamma": 19000, "phi_deg": 30, "K": 0.8, "delta_deg": 22.5},
    ]
    r = run("pile_capacity", d=0.6, layers=layers, water_depth=6, N_q=20)
    side = math.pi * 0.6
    top, low = 108000, 108000 + 8 * (19000 - 9810)
    assert r["side_by_layer"][0] == near(side * 6 * 40000 * (1 - 0.5 * 15 / 45))
    assert r["side_by_layer"][1] == near(
        side * 8 * 0.8 * math.tan(math.radians(22.5)) * (top + low) / 2
    )
    assert r["tip_pressure"] == near(20 * low) and r["allowed"] == near(r["ultimate"] / 2.5)
    half = run(
        "pile_capacity", d=0.6, layers=[{"h": 6, "gamma": 18000, "phi_deg": 30}], water_depth=3
    )
    s = (0 + 54000) / 2 * 3 + (54000 + 54000 + 3 * 8190) / 2 * 3
    assert half["side_resistance"] == near(side * 0.5 * math.tan(math.radians(22.5)) * s)
    group = run("pile_capacity", d=0.6, layers=layers, rows=2, columns=2, spacing=1.8)
    assert group["group_efficiency"] == near(1 - math.degrees(math.atan(1 / 3)) * 4 / 360)
    assert (
        run("pile_capacity", d=0.6, layers=[{"h": 6, "gamma": 18000, "c_u": 100000}])[
            "tip_pressure"
        ]
        == 900000
    )


# ---------------------------------------------------------------- roof and heating


def test_hip_roof_against_its_faces() -> None:
    r = run("roof_geometry", kind="hip", length=12, width=8, pitch_deg=30)
    z = 4 * math.tan(math.radians(30))
    a, b, e, f = np.array([0, 0, 0]), np.array([12, 0, 0]), np.array([4, 4, z]), np.array([8, 4, z])
    end = np.linalg.norm(np.cross(np.array([0, 8, 0]) - a, e - a)) / 2
    long = (np.linalg.norm(np.cross(b - a, f - a)) + np.linalg.norm(np.cross(f - a, e - a))) / 2
    assert (
        r["area"] == near(2 * (end + long))
        and r["hip_length"] == near(float(np.linalg.norm(e)))
        and r["ridge_length"] == near(4)
    )


def test_roof_counts_and_gutter() -> None:
    r = run(
        "roof_geometry",
        length=10,
        width=8,
        pitch_deg=20,
        overhang=0.5,
        per_m2=14,
        waste=0,
        gauge=0.3,
        rain=180,
        downpipes=1,
    )
    plan = 11 * 9
    assert r["area"] == near(plan / math.cos(math.radians(20))) and r["tiles"] == math.ceil(
        14 * r["area"]
    )
    assert r["battens"] == math.ceil(4.5 / math.cos(math.radians(20)) / 0.3) + 1
    assert r["flow_each_downpipe"] == near(11 * 4.5 * 180 / 3.6e6)
    size = r["gutter_d_needed"] * 1000
    assert 0.9 * 2.78e-5 * (math.pi * size**2 / 8) ** 1.25 == near(r["flow_each_downpipe"] * 1000)
    # table of EN 12056-3: a 100 mm pipe a third full carries 10.7 L/s
    pipe = r["downpipe_d_needed"] * 1000
    assert (100 / pipe) ** (8 / 3) * r["flow_each_downpipe"] * 1000 == near(10.7, 0.01)


def test_row_of_pipes_against_finite_differences() -> None:
    pitch, d, up, down = 0.15, 0.02, 0.09, 0.02
    n = 2  # mm
    nx, ny = int(75 / n) + 1, int(110 / n) + 1
    t = np.zeros((ny, nx))
    xs, ys = np.meshgrid(np.arange(nx) * n, np.arange(ny) * n)  # y from the cold plane
    pipe = xs**2 + (ys - 90) ** 2 <= 10.0**2 + 1
    for k in range(12000):
        for colour in (0, 1):
            pad = np.pad(t, 1, mode="reflect")
            new = (pad[:-2, 1:-1] + pad[2:, 1:-1] + pad[1:-1, :-2] + pad[1:-1, 2:]) / 4
            mask = ((xs // n + ys // n) % 2 == colour) & ~pipe
            t[mask] += 1.9 * (new - t)[mask]
            t[pipe], t[0] = 1.0, 0.0
        if k > 2000:
            break
    flux = 2 * (np.sum(t[1, 1:-1]) + (t[1, 0] + t[1, -1]) / 2)
    assert 1 / flux == near(row_resistance(pitch, d, up, down), 0.05)


def test_floor_heating() -> None:
    r = run("floor_heating", area=24, heat=1300, pitch=0.15)
    assert 8.92 * (r["floor_temperature"] - 20) ** 1.1 == near(1300 / 24)
    assert r["pipe_length"] == near(160 + 10 * r["loops"]) and r["loop_length"] <= 100
    wide = run("floor_heating", area=24, heat=1300, pitch=0.30)
    wood = run("floor_heating", area=24, heat=1300, pitch=0.15, R_cover=0.10)
    assert wide["mean_water_temperature"] > r["mean_water_temperature"]
    assert wood["mean_water_temperature"] - r["mean_water_temperature"] == near(
        0.05 * 1300 / 24, 0.02
    )
    assert not run("floor_heating", area=10, heat=1200)["ok"]


def test_store_of_hot_water_by_simulation() -> None:
    draws = [[7, 80], [7.5, 60], [13, 30], [20, 90]]
    r = run("dhw_storage", draws=draws, power=1500, usable=1)
    size = r["volume_needed"] * 1000 * 4186 * 50
    level, low = size, size
    for minute in range(3 * 1440):
        level = min(size, level + 1500 * 60)
        for h, litres in draws:
            if minute % 1440 == h * 60:
                level -= 4186 * litres * 30
        low = min(low, level)
    assert low == pytest.approx(0, abs=2 * 1500 * 60) and r["daily_energy"] == near(4186 * 260 * 30)
    assert r["reheat_time"] == near(size / 1500)
    assert "legionella" in warned("dhw_storage", people=3, power=1500, T_store=c(50))
    assert "cannot heat" in bad("dhw_storage", people=10, power=100)


def test_wood_and_its_water() -> None:
    dry, wet = (
        run("wood_stove", power=8000, moisture=0.15),
        run("wood_stove", power=8000, moisture=0.4),
    )
    assert (
        dry["heating_value"] == near(19e6 * 0.85 - 2.44e6 * 0.15)
        and wet["wood_per_hour"] > 1.4 * dry["wood_per_hour"]
    )
    r = run(
        "wood_stove", power=8000, moisture=0.2, heat_need=[9000, "kWh"], efficiency=0.75, price=0.2
    )
    assert r["wood_mass"] == near(9000 * 3.6e6 / 0.75 / (19e6 * 0.8 - 2.44e6 * 0.2)) and r[
        "cost"
    ] == near(0.2 * r["wood_mass"])
    assert r["stacked_volume"] == near(r["wood_mass"] * 0.8 / 650 / 0.7)


def test_greenhouse_balance() -> None:
    q = {"floor": 50, "cover_area": 110, "volume": 130, "U": 3}
    r = run(
        "greenhouse_heat", **q, inside=c(8), outside=c(-5), solar=800, dT_max=4, evaporation=0.4
    )
    loss = 330 + 0.34 * 130
    assert r["heating_power"] == near(13 * loss)
    heat = 800 * 0.75 * 50 * 0.6
    assert r["ventilation"] * 1.2 * 1006 * 4 + 330 * 4 == near(heat) and r[
        "rise_when_closed"
    ] == near(heat / loss)


def test_heat_load_with_ground_and_recovery() -> None:
    q = {"elements": [[120, 0.25]], "volume": 300, "air_changes": 0.5}
    plain = run("building_heat_load", **q)
    good = run("building_heat_load", **q, recovery=0.8)
    assert good["h_ventilation"] == near(0.2 * plain["h_ventilation"])
    r = run("building_heat_load", **q, ground={"area": 80, "perimeter": 36, "R": 2.5, "wall": 0.3})
    dt, b = 0.3 + 2 * (0.17 + 2.5 + 0.04), 80 / 18
    assert r["U_ground"] == near(2 / (0.457 * b + dt))
    cold = run(
        "building_heat_load", **q, ground={"area": 400, "perimeter": 80, "R": 0.2, "wall": 0.3}
    )
    dt2 = 0.3 + 2 * 0.41
    assert cold["U_ground"] == near(4 / (math.pi * 10 + dt2) * math.log(math.pi * 10 / dt2 + 1))
    assert cold["h_transmission"] == near(30 + 400 * cold["U_ground"])


def test_duct_network_balances() -> None:
    sections = [
        {"id": "main", "D": 0.25, "L": 6},
        {"id": "a", "after": "main", "D": 0.16, "L": 4, "K": 1.5, "Q": 0.05, "dp": 20},
        {"id": "b", "after": "main", "D": 0.16, "L": 9, "K": 2, "Q": 0.06, "dp": 20},
    ]
    r = run("duct_network", sections=sections)
    one = run("air_duct", Q=0.11, D=0.25, L=6)["pressure_drop"]
    b = run("air_duct", Q=0.06, D=0.16, L=9, K=2)["pressure_drop"] + 20
    a = run("air_duct", Q=0.05, D=0.16, L=4, K=1.5)["pressure_drop"] + 20
    assert r["critical_path"] == ["main", "b"] and r["fan_pressure"] == near(one + b, 1e-6)
    assert r["damper_drop"]["a"] == near(b - a, 1e-6) and r["fan_flow"] == near(0.11)
    assert "without loops" in bad(
        "duct_network",
        sections=[{"id": "a", "after": "b", "D": 0.1}, {"id": "b", "after": "a", "D": 0.1}],
    )


# ---------------------------------------------------------------- water


def test_well_of_theis_and_thiem() -> None:
    """W(1e-4) = 8.6332 in every table of the well function."""
    t = 0.08**2 * 2e-4 / (4 * 8e-4 * 1e-4)
    r = run(
        "well_drawdown", Q=1.5e-3, T=8e-4, S=2e-4, r_well=0.08, time=t, static_level=12, available=1
    )
    assert r["drawdown"] == near(1.5e-3 / (4 * math.pi * 8e-4) * 8.6332, 1e-5) and r[
        "dynamic_level"
    ] == near(12 + r["drawdown"])
    assert not r["ok"] and r["max_flow"] == near(1.5e-3 / r["drawdown"])
    still = run("well_drawdown", Q=1.5e-3, k=8e-5, aquifer=10, r_well=0.1, R=100)
    assert still["drawdown"] == near(1.5e-3 / (2 * math.pi * 8e-4) * math.log(1000))
    lossy = run("well_drawdown", Q=1.5e-3, T=8e-4, R=100, r_well=0.1, loss_C=1e5, available=5)
    assert run("well_drawdown", Q=lossy["max_flow"], T=8e-4, R=100, r_well=0.1, loss_C=1e5)[
        "drawdown"
    ] == near(5)


def test_pumping_test_gives_the_aquifer_back() -> None:
    times = [1200, 2400, 4800, 9600, 19200]
    falls = [
        run("well_drawdown", Q=2e-3, T=1e-3, S=3e-4, r_well=10, time=t)["drawdown"] for t in times
    ]
    r = run("well_drawdown", Q=2e-3, test_times=times, test_drawdowns=falls, r=10)
    assert r["T"] == near(1e-3, 0.01) and r["S"] == near(3e-4, 0.03)


def test_evapotranspiration_of_fao() -> None:
    """FAO-56, example 8: 20 degrees south on 3 September, 32.2 MJ/m2 a day."""
    r = run(
        "irrigation_design",
        T_min=c(19),
        T_max=c(33),
        latitude_deg=-20,
        day=246,
        Kc=1.1,
        rain=1,
        area=100,
        efficiency=0.8,
    )
    assert r["sky_radiation"] == near(32.2e6, 0.002)
    assert r["ET0"] == near(0.0023 * 0.408 * r["sky_radiation"] / 1e6 * 43.8 * math.sqrt(14))
    assert r["irrigation"] == near((1.1 * r["ET0"] - 1) / 0.8) and r["daily_volume"] == near(
        r["irrigation"] / 10
    )
    soil = run("irrigation_design", ET0=5, water_capacity=150, roots=0.4, depletion=0.5)
    assert soil["interval_days"] == near(6)


def test_drip_line_against_the_rule_of_christiansen() -> None:
    q = {"emitter_flow": [2, "L/h"], "spacing": 0.3, "line_d": 0.0136, "emitter_x": 0}
    r = run("irrigation_design", **q, line_length=60)
    n, flow = 200, 200 * 2 / 3.6e6
    share = 1 / 2.852 + 1 / (2 * n) + math.sqrt(0.852) / (6 * n * n)
    loss = 10.67 * 60 * (flow / 140) ** 1.852 / 0.0136**4.8704 * share
    assert 1e5 - r["end_pressure"] == near(loss * 9806.65, 1e-3) and r["emitters"] == n
    half = run("irrigation_design", **(q | {"emitter_x": 0.5}), line_length=120)
    assert not half["ok"] and half["emitter_min"] < half["emitter_max"]
    down = run("irrigation_design", **q, line_length=60, slope=0.02)
    assert down["end_pressure"] - r["end_pressure"] == near(0.02 * 60 * 9806.65, 1e-3)


def test_storm_tank_and_trench() -> None:
    r = run("stormwater_storage", area=300, runoff=0.9, idf_a=45, idf_n=0.35, outflow=1e-3)
    # maximum of A a t^n - 3600 q t by its derivative
    t = (270 * 0.045 * 0.35 / 3.6) ** (1 / 0.65)
    assert r["volume"] == near(270 * 0.045 * t**0.35 - 3.6 * t, 1e-4) and r[
        "critical_duration"
    ] == near(3600 * t, 0.01)
    q = {"area": 150, "idf_a": 45, "idf_n": 0.35, "permeability": 5e-5, "width": 1, "depth": 1.5}
    trench = run("stormwater_storage", **q)
    size = trench["length"]
    assert trench["soaking_flow"] == near(2.5e-5 * (size + (1 + size) * 1.5)) and trench[
        "volume"
    ] == near(0.45 * size)
    assert (
        run("stormwater_storage", **q, length=size * 1.01)["ok"]
        and not run("stormwater_storage", **q, length=size * 0.95)["ok"]
    )
    t = np.geomspace(0.05, 48, 5000)
    lack = 150 * 0.9 * 0.045 * t**0.35 - trench["soaking_flow"] * 3600 * t
    assert trench["volume"] == near(float(lack.max()), 1e-3)
    wells = run("stormwater_storage", **(q | {"width": 2, "depth": 3}), kind="well", void=1)
    assert isinstance(wells["wells"], int) and wells["volume"] == near(3 * math.pi * wells["wells"])


# ---------------------------------------------------------------- levelling and curves


def test_levelling_and_its_error() -> None:
    r = run("levelling", readings=[[1.52, 0.83, 100], [1.61, 1.12, 300]], start=100, end=101.17)
    assert r["difference"] == near(1.18) and r["closing_error"] == near(0.01, 1e-6) and not r["ok"]
    assert r["allowed_error"] == near(0.012 * math.sqrt(0.4))
    assert r["corrected_levels"][0] == near(100.69 - 0.0025) and r["corrected_levels"][1] == near(
        101.17
    )


def test_circle_with_transitions_closes() -> None:
    q = {"R": 80, "angle_deg": 50, "transition": 30, "stake": 10}
    r = run("curve_setting_out", **q)
    turn = math.radians(50)
    n = 200_000
    total = 60 + r["arc_length"]
    s = (np.arange(n) + 0.5) * total / n
    bend = np.minimum(np.minimum(s / 30, (total - s) / 30), 1) / 80
    way = np.cumsum(bend) * total / n - bend * total / n / 2
    x, y = float(np.sum(np.cos(way)) * total / n), float(np.sum(np.sin(way)) * total / n)
    assert way[-1] == near(turn, 1e-4)
    assert (x, y) == (
        near(r["tangent"] * (1 + math.cos(turn)), 1e-5),
        near(r["tangent"] * math.sin(turn), 1e-5),
    )
    assert r["clothoid_A"] == near(math.sqrt(2400))


def test_plain_circle_and_vertical_curve() -> None:
    r = run("curve_setting_out", R=50, angle_deg=40, stake=5, speed=[60, "km/h"])
    assert r["tangent"] == near(50 * math.tan(math.radians(20))) and r["external"] == near(
        50 / math.cos(math.radians(20)) - 50
    )
    assert r["min_radius"] == near((60 / 3.6) ** 2 / 9.80665 / 0.15) and not r["ok"]
    arc, turn, chord, x, y = r["stakes"][3]
    assert (
        arc == near(20)
        and x**2 + (50 - y) ** 2 == near(2500)
        and math.hypot(x, y) == near(chord)
        and math.degrees(math.atan2(y, x)) == near(turn)
    )
    v = run("curve_setting_out", kind="vertical", g1=0.05, g2=-0.03, L=60, stake=10)
    assert v["turning_point"] == near(37.5) and v["stakes"][-1][1] == near(
        0.05 * 60 - 0.08 * 60 / 2
    )
    assert v["R"] == near(750) and v["middle_offset"] == near(0.6)


def test_snow_in_a_valley_and_against_a_wall() -> None:
    plain = run("snow_wind_load", mode="snow", q_ground=1500, roof_deg=20)
    valley = run("snow_wind_load", mode="snow", q_ground=1500, roof_deg=20, valley=True)
    assert valley["load"] == near(1500 * (0.8 + 0.8 * 20 / 30)) and valley["load"] > plain["load"]
    low = run("snow_wind_load", mode="snow", q_ground=1500, drop=1.5, b_upper=10, b_lower=6)
    assert (
        low["drift_coefficient"] == near(min(16 / 3, 2000 * 1.5 / 1500))
        and low["drift_length"] == 5
    )
