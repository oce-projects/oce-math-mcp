"""Materials, level 28 (D137).

Expected values come from methods independent of the code's formulas:
- mass balance for the fibre fraction; the Voigt and Reuss bounds around Halpin-Tsai;
- failure ratios checked by scaling the stresses back onto the failure surface;
- the off-axis modulus formula, the quasi-isotropic invariants, the isotropic plate D = E h^3 / 12(1 - nu^2);
- the tabulated single-edge-crack factors of Tada (from Gross and Srawley) and Tada's centre-crack formula;
- Paris integration by an ODE solver (solve_ivp) instead of the closed form or quad;
- forward evaluation of the strain-life equations, then inversion by the code;
- the worked rainflow example of ASTM E1049-85 (X3);
- a Crank-Nicolson solution of Fick's second law.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp
from scipy.linalg import solve_banded
from scipy.special import erf

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok

ST = {
    "strength_xt": 1500e6,
    "strength_xc": 1200e6,
    "strength_yt": 50e6,
    "strength_yc": 250e6,
    "strength_s": 70e6,
}
CF = {"e1": 140e9, "e2": 10e9, "g12": 5e9, "nu12": 0.3}


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_drawer_and_level_28() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "materials")
    assert d.parent == "eng_calc" and len(d.ops) >= 8
    assert next(x for x in levels.LEVELS if x.number == 28).tools == (
        "materials",
        "printed_gearboxes",
    )


def test_ply_micromechanics() -> None:
    r = run("composite_ply", fibre_modulus=230e9, matrix_modulus=3.5e9, fibre_poisson=0.2, matrix_poisson=0.35,
            weight_fraction=0.65, fibre_density=1800, matrix_density=1200)  # fmt: skip
    vf = r["fibre_fraction"]
    assert 1800 * vf / r["density"] == pytest.approx(0.65)  # mass balance
    assert r["e1"] == pytest.approx(230e9 * vf + 3.5e9 * (1 - vf))
    voigt = 230e9 * vf + 3.5e9 * (1 - vf)
    assert r["e2_inverse_rule"] < r["e2_halpin_tsai"] < voigt
    assert r["e2_inverse_rule"] == pytest.approx(1 / (vf / 230e9 + (1 - vf) / 3.5e9))
    eta = (230 / 3.5 - 1) / (230 / 3.5 + 2)
    assert r["e2_halpin_tsai"] == pytest.approx(3.5e9 * (1 + 2 * eta * vf) / (1 - eta * vf))
    g = run("composite_ply", fibre_modulus=230e9, matrix_modulus=3.5e9, fibre_fraction=0.6)
    gf, gm = 230e9 / 2.4, 3.5e9 / 2.7
    assert g["g12_inverse_rule"] < g["g12_halpin_tsai"] < 0.6 * gf + 0.4 * gm
    assert "between 0 and 1" in bad(
        "composite_ply", fibre_modulus=1e9, matrix_modulus=1e9, fibre_fraction=1.2
    )


def test_failure_ratios_land_on_the_surface() -> None:
    s = {"sigma_1": 400e6, "sigma_2": 20e6, "tau_12": 30e6}
    base = {"fibre_modulus": 230e9, "matrix_modulus": 3.5e9, "fibre_fraction": 0.6} | ST
    r = run("composite_ply", **base, **s)
    rt = r["tsai_wu_ratio"]
    on = run("composite_ply", **base, **{k: v * rt for k, v in s.items()})
    assert on["tsai_wu"] == pytest.approx(1, rel=1e-9)
    rh = r["tsai_hill_ratio"]
    assert run("composite_ply", **base, **{k: v * rh for k, v in s.items()})[
        "tsai_hill"
    ] == pytest.approx(1, rel=1e-9)
    uni = run("composite_ply", **base, sigma_1=-1200e6)
    assert uni["max_stress_index"] == pytest.approx(1) and uni["tsai_hill"] == pytest.approx(1)
    assert "strengths" in bad(
        "composite_ply", fibre_modulus=1e9, matrix_modulus=1e9, fibre_fraction=0.5, sigma_1=1e6
    )


@pytest.mark.parametrize("ang", [0, 15, 30, 45, 60, 90])
def test_off_axis_modulus(ang: int) -> None:
    r = run("laminate_clt", **CF, plies=[[ang, 0.001]])
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    inv = c**4 / 140e9 + (1 / 5e9 - 2 * 0.3 / 140e9) * c * c * s * s + s**4 / 10e9
    assert r["ex"] == pytest.approx(1 / inv, rel=1e-10)


def test_quasi_isotropic_and_coupling() -> None:
    qi = run("laminate_clt", **CF, plies=[[a, 0.000125] for a in (0, 45, -45, 90, 90, -45, 45, 0)])
    d = 1 - 0.3 * 0.3 * 10 / 140
    q11, q22, q12, q66 = 140e9 / d, 10e9 / d, 0.3 * 10e9 / d, 5e9
    u1 = (3 * q11 + 3 * q22 + 2 * q12 + 4 * q66) / 8
    u4 = (q11 + q22 + 6 * q12 - 4 * q66) / 8
    assert qi["ex"] == pytest.approx((u1 * u1 - u4 * u4) / u1, rel=1e-9) and qi[
        "ey"
    ] == pytest.approx(qi["ex"], rel=1e-9)
    assert (
        qi["gxy"] == pytest.approx(qi["ex"] / (2 * (1 + qi["nuxy"])), rel=1e-9)
        and qi["symmetric"] is True
    )
    t = 0.001
    cp = run("laminate_clt", **CF, plies=[[0, t], [90, t]])
    assert cp["symmetric"] is False and cp["b"][0][0] == pytest.approx(0.5 * t * t * (q22 - q11))
    iso = run(
        "laminate_clt", e1=70e9, e2=70e9, g12=70e9 / 2.66, nu12=0.33, plies=[[0, 0.002], [0, 0.002]]
    )
    assert iso["d"][0][0] == pytest.approx(70e9 * 0.004**3 / (12 * (1 - 0.33**2)), rel=1e-12)


def test_laminate_loads_and_first_ply_failure() -> None:
    r = run("laminate_clt", **CF, **ST, plies=[[0, 0.0005], [0, 0.0005]], forces=[1e5, 0, 0])
    assert r["midplane_strain"][0] == pytest.approx(1e5 / (0.001 * 140e9), rel=1e-9)
    assert r["plies"][0]["stress_12_top"][0] == pytest.approx(1e8, rel=1e-9)
    assert r["first_ply_failure_factor"] == pytest.approx(1500e6 * 0.001 / 1e5, rel=1e-9)
    m = run("laminate_clt", **CF, plies=[[0, 0.0005], [0, 0.0005]], moments=[10, 0, 0])
    assert m["curvature"][0] == pytest.approx(
        10 / m["d"][0][0] * (1 / (1 - m["d"][0][1] ** 2 / (m["d"][0][0] * m["d"][1][1]))), rel=1e-9
    )


def _tada_sent(r: float) -> float:
    """Tada's formula for the single edge crack in tension, 0.5 % for any a / W (Handbook, page 2.11)."""
    t = math.pi * r / 2
    return (
        math.sqrt(math.tan(t) / t)
        * (0.752 + 2.02 * r + 0.37 * (1 - math.sin(t)) ** 3)
        / math.cos(t)
    )


def test_fracture_geometry_factors() -> None:
    for r_ in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
        want = _tada_sent(r_)
        got = run(
            "fracture_mechanics",
            stress=1e8,
            crack_length=r_ * 0.1,
            geometry="edge_finite",
            width=0.1,
        )["y"]
        assert got == pytest.approx(
            want, rel=1.1e-2
        )  # both formulas are within 0.5 % of the exact value
    for lam in (0.2, 0.4, 0.6):
        got = run(
            "fracture_mechanics",
            stress=1e8,
            crack_length=lam * 0.05,
            geometry="center_finite",
            width=0.1,
        )["y"]
        tada = (1 - 0.025 * lam**2 + 0.06 * lam**4) * math.sqrt(1 / math.cos(math.pi * lam / 2))
        assert got == pytest.approx(tada, rel=4e-3)
    assert "0.6" in bad(
        "fracture_mechanics", stress=1e8, crack_length=0.07, geometry="edge_finite", width=0.1
    )


def test_fracture_critical_values() -> None:
    r = run("fracture_mechanics", stress=200e6, crack_length=0.002, fracture_toughness=50e6, yield_strength=500e6,
            youngs_modulus=200e9, poisson=0.3)  # fmt: skip
    k = 200e6 * math.sqrt(math.pi * 0.002)
    assert r["k"] == pytest.approx(k) and r["safety_factor"] == pytest.approx(50e6 / k)
    assert r["critical_crack"] == pytest.approx((50e6 / 200e6) ** 2 / math.pi)
    assert r["plastic_zone"] == pytest.approx((k / 500e6) ** 2 / (6 * math.pi))
    assert r["energy_release_rate"] == pytest.approx(k * k * (1 - 0.09) / 200e9)
    assert r["astm_e399_min_size"] == pytest.approx(2.5 * 0.01)
    f = run(
        "fracture_mechanics",
        stress=200e6,
        crack_length=0.005,
        geometry="edge_finite",
        width=0.05,
        fracture_toughness=60e6,
    )
    ac = f["critical_crack"]
    assert run(
        "fracture_mechanics", stress=200e6, crack_length=ac, geometry="edge_finite", width=0.05
    )["k"] == pytest.approx(60e6)


def _ivp_cycles(c: float, m: float, ds: float, a0: float, af: float, y) -> float:
    def rhs(n, a):
        return [c * (y(a[0]) * ds / 1e6 * math.sqrt(math.pi * a[0])) ** m]

    def hit(n, a):
        return a[0] - af

    hit.terminal = True  # type: ignore[attr-defined]
    sol = solve_ivp(rhs, [0, 1e12], [a0], events=hit, rtol=1e-10, atol=1e-14, method="LSODA")
    return float(sol.t_events[0][0])


def test_paris_against_an_ode_solver() -> None:
    r = run(
        "crack_growth",
        paris_c=1e-11,
        paris_m=3,
        stress_range=100e6,
        initial_crack=0.001,
        final_crack=0.01,
    )
    assert r["cycles"] == pytest.approx(
        _ivp_cycles(1e-11, 3, 100e6, 0.001, 0.01, lambda a: 1.0), rel=1e-6
    )
    two = run(
        "crack_growth",
        paris_c=1e-10,
        paris_m=2,
        stress_range=100e6,
        initial_crack=0.001,
        final_crack=0.01,
    )
    assert two["cycles"] == pytest.approx(
        _ivp_cycles(1e-10, 2, 100e6, 0.001, 0.01, lambda a: 1.0), rel=1e-6
    )
    w = 0.1
    fc = run("crack_growth", paris_c=1e-11, paris_m=3, stress_range=100e6, initial_crack=0.002, final_crack=0.03,
             geometry="center_finite", width=w)  # fmt: skip
    yf = lambda a: math.sqrt(1 / math.cos(math.pi * a / w))  # noqa: E731
    assert fc["cycles"] == pytest.approx(_ivp_cycles(1e-11, 3, 100e6, 0.002, 0.03, yf), rel=1e-6)
    k = run("crack_growth", paris_c=1e-11, paris_m=3, stress_range=100e6, max_stress=110e6, initial_crack=0.001,
            fracture_toughness=40e6)  # fmt: skip
    assert k["final_crack"] == pytest.approx((40 / 110) ** 2 / math.pi)
    assert k["rate_initial"] == pytest.approx(1e-11 * (100 * math.sqrt(math.pi * 0.001)) ** 3)


def test_creep_larson_miller_and_norton() -> None:
    r = run("creep", mode="larson_miller", temperature=900, rupture_time=1000)
    assert r["lmp"] == pytest.approx(900 * 23)
    back = run("creep", mode="larson_miller", lmp=r["lmp"], rupture_time=1000)
    assert back["temperature"] == pytest.approx(900)
    hot = run("creep", mode="larson_miller", temperature=900, rupture_time=1000, temperature_2=950)
    t2 = hot["rupture_time_2"]
    assert 950 * (20 + math.log10(t2)) == pytest.approx(900 * 23)
    assert "two of" in bad("creep", mode="larson_miller", temperature=900)
    n1 = run(
        "creep",
        mode="norton",
        coefficient=1e-5,
        exponent=5,
        activation_energy=300e3,
        stress=100e6,
        temperature=900,
    )
    n2 = run(
        "creep",
        mode="norton",
        coefficient=1e-5,
        exponent=5,
        activation_energy=300e3,
        stress=200e6,
        temperature=950,
    )
    ratio = 2**5 * math.exp(-300e3 / 8.314462618 * (1 / 950 - 1 / 900))
    assert n2["strain_rate"] / n1["strain_rate"] == pytest.approx(ratio)
    mg = run("creep", mode="norton", coefficient=1e-5, exponent=5, stress=100e6, temperature=900, monkman_grant=0.05,
             monkman_grant_m=0.9)  # fmt: skip
    assert mg["rupture_time"] * mg["strain_rate"] ** 0.9 == pytest.approx(0.05)


SL = {"youngs_modulus": 200e9, "fatigue_strength_coefficient": 900e6, "fatigue_strength_exponent": -0.09,
      "fatigue_ductility_coefficient": 0.5, "fatigue_ductility_exponent": -0.6}  # fmt: skip


def test_strain_life_inverts_the_forward_curve() -> None:
    rv = 2e5
    ea = 900e6 / 200e9 * rv**-0.09 + 0.5 * rv**-0.6
    assert run("strain_life", **SL, strain_amplitude=ea)["reversals"] == pytest.approx(rv, rel=1e-9)
    em = (900e6 - 150e6) / 200e9 * rv**-0.09 + 0.5 * rv**-0.6
    assert run("strain_life", **SL, strain_amplitude=em, mean_stress=150e6, correction="morrow")[
        "reversals"
    ] == pytest.approx(rv, rel=1e-9)
    t = run("strain_life", **SL, strain_amplitude=0.01)["transition_reversals"]
    assert 900e6 / 200e9 * t**-0.09 == pytest.approx(
        0.5 * t**-0.6
    )  # elastic = plastic amplitude there
    assert "c < b" in bad(
        "strain_life", **(SL | {"fatigue_ductility_exponent": -0.05}), strain_amplitude=0.01
    )


def test_swt_and_neuber() -> None:
    cyc = {"cyclic_k": 1200e6, "cyclic_n": 0.15}
    r = run("strain_life", **SL, **cyc, strain_amplitude=0.004, mean_stress=100e6, correction="swt")
    sa = r["stress_amplitude"]
    assert sa / 200e9 + (sa / 1200e6) ** (1 / 0.15) == pytest.approx(0.004)
    rv = r["reversals"]
    lhs = (sa + 100e6) * 0.004
    assert 900e6**2 / 200e9 * rv ** (-0.18) + 900e6 * 0.5 * rv ** (-0.69) == pytest.approx(
        lhs, rel=1e-9
    )
    nb = run("strain_life", **SL, **cyc, stress_concentration=2.5, nominal_amplitude=200e6)
    s, e = nb["local_stress_amplitude"], nb["local_strain_amplitude"]
    assert s * e == pytest.approx((2.5 * 200e6) ** 2 / 200e9) and s < 500e6
    assert e == pytest.approx(s / 200e9 + (s / 1200e6) ** (1 / 0.15))
    el = run(
        "strain_life",
        **SL,
        cyclic_k=1e15,
        cyclic_n=0.15,
        stress_concentration=2,
        nominal_amplitude=100e6,
    )
    assert el["local_stress_amplitude"] == pytest.approx(
        200e6, rel=1e-6
    )  # elastic: Neuber gives Kt S


def test_rainflow_astm_e1049_example() -> None:
    r = run("rainflow_count", series=[-2, 1, -3, 5, -1, 3, -4, 4, -2])
    assert dict((rg, n) for rg, n in r["histogram"]) == {9: 0.5, 8: 1.0, 6: 0.5, 4: 1.5, 3: 0.5}
    assert r["total_cycles"] == pytest.approx(4)
    dense = run("rainflow_count", series=[0, 1, 2, 3, 2, 1, -1, -1, 0, 3])
    assert dense["reversals"] == 4  # 0, 3, -1, 3
    rep = run(
        "rainflow_count", series=[0, 10, 0, 10, 0, 10, 0], sn_exponent=3, sn_reference=[10, 1000]
    )
    assert rep["total_cycles"] == pytest.approx(3) and rep["damage"] == pytest.approx(3 / 1000)
    cut = run(
        "rainflow_count",
        series=[0, 10, 0, 5, 0],
        sn_exponent=3,
        sn_reference=[10, 1000],
        endurance_range=6,
    )
    assert cut["damage"] == pytest.approx(1 / 1000)


def _crank_nicolson(d: float, t: float, cs: float, c0: float, length: float, nx: int, nt: int):
    """Crank-Nicolson on [0, length]: surface held at cs, far end at c0; banded solves."""
    x = np.linspace(0, length, nx)
    dx, dt = x[1] - x[0], t / nt
    lam = d * dt / dx**2
    n = nx - 2
    ab = np.zeros((3, n))
    ab[0, 1:] = -lam / 2
    ab[1, :] = 1 + lam
    ab[2, :-1] = -lam / 2
    u = np.full(n, c0)
    for _ in range(nt):
        rhs = (1 - lam) * u
        rhs[1:] += lam / 2 * u[:-1]
        rhs[:-1] += lam / 2 * u[1:]
        rhs[0] += lam * cs
        rhs[-1] += lam * c0
        u = solve_banded((1, 1), ab, rhs)
    return x[1:-1], u


def test_diffusion_against_crank_nicolson() -> None:
    d, t = 1e-11, 3600.0 * 4
    x, u = _crank_nicolson(d, t, 1.0, 0.2, length=0.002, nx=801, nt=800)
    for depth in (1e-4, 3e-4, 6e-4):
        r = run(
            "solid_diffusion",
            diffusivity=d,
            surface_concentration=1.0,
            initial_concentration=0.2,
            time=t,
            depth=depth,
        )
        assert r["concentration"] == pytest.approx(float(np.interp(depth, x, u)), abs=5e-4)
    r = run(
        "solid_diffusion",
        diffusivity=d,
        surface_concentration=1.0,
        initial_concentration=0.2,
        time=t,
    )
    up, _ = quad(lambda z: 0.8 * (1 - erf(z / (2 * math.sqrt(d * t)))), 0, 0.01)
    assert r["uptake_per_area"] == pytest.approx(up, rel=1e-9)
    dd = run(
        "solid_diffusion",
        diffusivity=d,
        surface_concentration=1.0,
        initial_concentration=0.2,
        time=t,
        target_concentration=0.5,
    )
    back = run(
        "solid_diffusion",
        diffusivity=d,
        surface_concentration=1.0,
        initial_concentration=0.2,
        time=t,
        depth=dd["depth"],
    )
    assert back["concentration"] == pytest.approx(0.5)
    tt = run("solid_diffusion", diffusivity=d, surface_concentration=1.0, initial_concentration=0.2, depth=dd["depth"],
             target_concentration=0.5)  # fmt: skip
    assert tt["time"] == pytest.approx(t)
    arr = run("solid_diffusion", d0=2.3e-5, activation_energy=148e3, temperature=1173)
    assert arr["diffusivity"] == pytest.approx(2.3e-5 * math.exp(-148e3 / (8.314462618 * 1173)))


def test_details_pinned_by_mutation() -> None:
    base = {"fibre_modulus": 230e9, "matrix_modulus": 3.5e9, "fibre_fraction": 0.6} | ST
    s1, s2, t = 300e6, 40e6, 20e6
    r = run("composite_ply", **base, sigma_1=s1, sigma_2=s2, tau_12=t)
    xt, xc, yt, yc, ss = ST.values()
    th = (s1 / xt) ** 2 - s1 * s2 / xt**2 + (s2 / yt) ** 2 + (t / ss) ** 2  # Tsai-Hill as published
    assert r["tsai_hill"] == pytest.approx(th)
    f11, f22 = 1 / (xt * xc), 1 / (yt * yc)
    tw = (1 / xt - 1 / xc) * s1 + (1 / yt - 1 / yc) * s2 + f11 * s1**2 + f22 * s2**2 + t**2 / ss**2
    tw += 2 * (-0.5 * math.sqrt(f11 * f22)) * s1 * s2  # Tsai-Wu with F12 = -1/2 sqrt(F11 F22)
    assert r["tsai_wu"] == pytest.approx(tw)
    h = 0.004
    iso = run(
        "laminate_clt",
        e1=70e9,
        e2=70e9,
        g12=70e9 / 2.66,
        nu12=0.33,
        plies=[[0, h / 2], [0, h / 2]],
        moments=[10, 0, 0],
    )
    assert iso["plies"][1]["stress_12_top"][0] == pytest.approx(
        6 * 10 / h**2, rel=1e-9
    )  # beam formula 6 M / h^2
    assert iso["plies"][0]["stress_12_bottom"][0] == pytest.approx(-6 * 10 / h**2, rel=1e-9)
    e = run("fracture_mechanics", stress=1e8, crack_length=0.001, geometry="edge_semi_infinite")
    assert e["y"] == pytest.approx(1.1215)
    lm = run("creep", mode="larson_miller", temperature=900, lmp=900 * 23)
    assert lm["rupture_time"] == pytest.approx(1000)
    eq = run("rainflow_count", series=[4, 0, 2, 0])  # X >= Y closes the cycle (ASTM E1049 5.4.4)
    assert sorted(eq["cycles"]) == [[2, 1.0, 1.0], [4, 2.0, 0.5]]  # one full cycle, not two halves
