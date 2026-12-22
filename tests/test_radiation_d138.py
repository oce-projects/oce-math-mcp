"""Reactor physics and radiation protection, level 29 (D138).

Expected values come from methods independent of the code's formulas:
- k_eff = 1 at the critical size; the minimum-volume cylinder by numerical minimisation;
- point kinetics by the matrix exponential (scipy expm) and the inhour root from its late growth;
- shielding checked by the half-value layer and by recomputing the transmission at the solved thickness;
- line and disk sources by integrating point sources (quad, dblquad);
- ICRP 103 continuity of the neutron w_R and the tissue factors summing to 1;
- the logarithmic decrement by integrating over the post-collision energy distribution, and Lamarsh's
  collision counts (2 MeV to 1 eV: H 14, D 20, C 92);
- the paralysable dead-time equation solved back.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy.integrate import dblquad, quad
from scipy.linalg import expm
from scipy.optimize import minimize_scalar

from oce_math_mcp import drawers, levels
from oce_math_mcp.tools.eng_radiation import _W_T, w_r_neutron
from tests.conftest import call, ok

MEV = 1.602176634e-13
GROUPS = [
    [0.000215, 0.0124],
    [0.001424, 0.0305],
    [0.001274, 0.111],
    [0.002568, 0.301],
    [0.000748, 1.14],
    [0.000273, 3.01],
]


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_drawer_and_level_29() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "nuclear_radiation")
    assert d.parent == "eng_calc" and len(d.ops) == 8
    assert next(x for x in levels.LEVELS if x.number == 29).tools == ("nuclear_radiation",)


def test_criticality_sphere_and_six_factors() -> None:
    r = run("reactor_criticality", eta=2.02, thermal_utilisation=0.9, resonance_escape=0.75, fast_fission=1.03,
            diffusion_length=0.03, fermi_age=0.03)  # fmt: skip
    kinf = 2.02 * 0.9 * 0.75 * 1.03
    assert r["k_infinity"] == pytest.approx(kinf) and r["migration_area"] == pytest.approx(
        0.03**2 + 0.03
    )
    rc = r["critical_size"]
    at = run("reactor_criticality", k_infinity=kinf, diffusion_length=0.03, fermi_age=0.03, size=rc)
    assert at["k_eff_modified_one_group"] == pytest.approx(1, rel=1e-12)
    assert at["k_eff"] == pytest.approx(
        kinf * math.exp(-0.03 * (math.pi / rc) ** 2) / (1 + 0.0009 * (math.pi / rc) ** 2)
    )
    cube = run("reactor_criticality", k_infinity=1.2, diffusion_length=0.1, geometry="cube")
    bm2 = 0.2 / 0.01
    assert 3 * (math.pi / cube["critical_size"]) ** 2 == pytest.approx(bm2)
    rho = run(
        "reactor_criticality",
        k_infinity=1.2,
        diffusion_length=0.1,
        size=1,
        geometry="slab",
        beta=0.0065,
    )
    k = 1.2 / (1 + 0.01 * math.pi**2)
    assert rho["reactivity"] == pytest.approx((k - 1) / k) and rho[
        "reactivity_dollars"
    ] == pytest.approx((k - 1) / k / 0.0065)


def test_minimum_volume_cylinder() -> None:
    r = run("reactor_criticality", k_infinity=1.1, diffusion_length=0.05, geometry="cylinder")
    bm2 = 0.1 / 0.0025
    j01 = 2.404825557695773

    def volume(rad: float) -> float:
        rest = bm2 - (j01 / rad) ** 2
        return math.pi * rad * rad * math.pi / math.sqrt(rest) if rest > 0 else math.inf

    best = minimize_scalar(
        volume,
        bounds=(j01 / math.sqrt(bm2) * 1.0001, 10),
        method="bounded",
        options={"xatol": 1e-12},
    )
    assert r["critical_size"] == pytest.approx(best.x, rel=1e-5)
    assert r["critical_height"] / r["critical_size"] == pytest.approx(1.847, abs=1e-3)
    at = run("reactor_criticality", k_infinity=1.1, diffusion_length=0.05, geometry="cylinder", size=r["critical_size"],
             height=r["critical_height"])  # fmt: skip
    assert at["k_eff"] == pytest.approx(1, rel=1e-12)


def _kinetics_expm(rho: float, lam_gen: float, t: float) -> float:
    beta = sum(b for b, _ in GROUPS)
    n = len(GROUPS) + 1
    a = np.zeros((n, n))
    a[0, 0] = (rho - beta) / lam_gen
    y0 = np.zeros(n)
    y0[0] = 1
    for i, (b, lam) in enumerate(GROUPS, start=1):
        a[0, i] = lam
        a[i, 0] = b / lam_gen
        a[i, i] = -lam
        y0[i] = b / (lam * lam_gen)
    return float((expm(a * t) @ y0)[0])


def test_kinetics_against_the_matrix_exponential() -> None:
    lam_gen = 1e-4
    r = run(
        "reactor_kinetics",
        groups=GROUPS,
        generation_time=lam_gen,
        reactivity_dollars=0.2,
        times=[0.5, 5, 20],
    )
    rho = 0.2 * 0.0065020
    for t, pw in r["relative_power"]:
        assert pw == pytest.approx(_kinetics_expm(rho, lam_gen, t), rel=1e-6)
    late = math.log(_kinetics_expm(rho, lam_gen, 400) / _kinetics_expm(rho, lam_gen, 300)) / 100
    assert 1 / r["stable_period"] == pytest.approx(late, rel=1e-6)
    assert r["prompt_jump"] == pytest.approx(1 / 0.8)
    # prompt jump done after 5 time constants Lambda / (beta - rho) = 0.019 s; delayed growth still below 1 %
    assert _kinetics_expm(rho, lam_gen, 0.1) == pytest.approx(r["prompt_jump"], rel=0.01)
    neg = run("reactor_kinetics", groups=GROUPS, generation_time=lam_gen, reactivity=-0.01)
    assert neg["stable_period"] < 0 and neg["prompt_critical"] is False
    pc = run("reactor_kinetics", groups=GROUPS, generation_time=lam_gen, reactivity_dollars=1.2)
    assert pc["prompt_critical"] is True


def test_decay_heat_way_wigner() -> None:
    r = run("decay_heat", power=3e9, operating_time=3.15e7, cooling_time=3600)
    f = 0.0622 * (3600**-0.2 - (3600 + 3.15e7) ** -0.2)
    assert r["fraction"] == pytest.approx(f) and r["decay_heat"] == pytest.approx(3e9 * f)
    many = run("decay_heat", power=1, operating_time=1e8, cooling_time=[10, 100, 1000])
    vals = [row[1] for row in many["decay_heat"]]
    assert vals[0] > vals[1] > vals[2]


def test_shielding() -> None:
    mu = 60.0
    hvl = math.log(2) / mu
    r = run("photon_shielding", layers=[[mu, hvl]])
    assert r["transmission"] == pytest.approx(0.5) and r["half_value_layers"][0] == pytest.approx(
        hvl
    )
    two = run("photon_shielding", layers=[[mu, 0.02], [20.0, 0.1]])
    assert two["transmission"] == pytest.approx(math.exp(-mu * 0.02) * math.exp(-2.0))
    tay = [10.0, -0.1, 0.05]
    t = run("photon_shielding", layers=[[mu, 0.0]], buildup="taylor", taylor=tay, transmission=1e-3)
    x = t["last_layer_thickness_for_target"]
    back = run("photon_shielding", layers=[[mu, x]], buildup="taylor", taylor=tay)
    assert back["transmission"] == pytest.approx(1e-3, rel=1e-9)
    mx = mu * x
    assert back["buildup_factor"] == pytest.approx(
        10 * math.exp(0.1 * mx) - 9 * math.exp(-0.05 * mx)
    )
    lin = run("photon_shielding", layers=[[mu, 0.05]], buildup="linear")
    assert lin["transmission"] == pytest.approx((1 + 3) * math.exp(-3))


def test_line_and_disk_sources_by_integration() -> None:
    a, ln, h = 1e9, 2.0, 1.0
    r = run("gamma_dose", source="line", activity=a, length=ln, offset=0.5, distance=h)
    want, _ = quad(
        lambda s: (a / ln) / (4 * math.pi * (h * h + (s - 0.5) ** 2)), 0, ln, epsrel=1e-12
    )
    assert r["fluence_rate"] == pytest.approx(want, rel=1e-10)
    rad = 0.5
    d = run("gamma_dose", source="disk", activity=a, radius=rad, distance=h)
    sa = a / (math.pi * rad * rad)
    want2, _ = dblquad(
        lambda rr, th: sa * rr / (4 * math.pi * (h * h + rr * rr)),
        0,
        2 * math.pi,
        0,
        rad,
        epsrel=1e-12,
    )
    assert d["fluence_rate"] == pytest.approx(want2, rel=1e-9)


def test_point_source_kerma_and_decay() -> None:
    a = 3.7e10
    r = run(
        "gamma_dose",
        activity=a,
        distance=1,
        energy=[1.25, "MeV"],
        mu_en_rho=0.00267,
        **{"yield": 2},
    )
    phi = 2 * a / (4 * math.pi)
    assert r["fluence_rate"] == pytest.approx(phi) and r["air_kerma_rate"] == pytest.approx(
        phi * 1.25 * MEV * 0.00267
    )
    g = run(
        "gamma_dose",
        activity=a,
        distance=2,
        gamma_constant=1e-17,
        exposure_time=3600,
        half_life=7200,
    )
    rate = 1e-17 * a / 4
    want, _ = quad(lambda t: rate * 0.5 ** (t / 7200), 0, 3600)
    assert g["dose"] == pytest.approx(want, rel=1e-10)
    assert "point source" in bad(
        "gamma_dose", source="disk", activity=1, radius=1, distance=1, gamma_constant=1
    )


def test_icrp_103_weighting() -> None:
    assert sum(_W_T.values()) == pytest.approx(1.0)
    assert w_r_neutron(1 - 1e-12) == pytest.approx(w_r_neutron(1.0), abs=0.02)
    assert w_r_neutron(50.0) == pytest.approx(w_r_neutron(50 + 1e-9), abs=0.01)
    assert max(w_r_neutron(e) for e in np.logspace(-3, 3, 2001)) == pytest.approx(20.7, abs=0.01)
    r = run(
        "dose_weighting", absorbed=[["photon", 0.001], ["alpha", 0.0001], ["neutron", 0.0002, 1.0]]
    )
    assert r["equivalent_dose"] == pytest.approx(
        0.001 + 0.002 + 0.0002 * (5 + 17 * math.exp(-(math.log(2) ** 2) / 6))
    )
    e = run(
        "dose_weighting",
        organ_doses={"lung": 0.01, "thyroid": 0.02},
        intake=1e4,
        dose_coefficient=2e-8,
    )
    assert e["effective_dose"] == pytest.approx(0.12 * 0.01 + 0.04 * 0.02) and e[
        "committed_effective_dose"
    ] == pytest.approx(2e-4)
    assert "energy" in bad("dose_weighting", absorbed=[["neutron", 0.001]])
    assert "Unknown tissues" in bad("dose_weighting", organ_doses={"heart": 1})


@pytest.mark.parametrize(("am", "lamarsh"), [(1, 14), (2, 20), (12, 92)])
def test_moderation_decrement(am: int, lamarsh: int) -> None:
    r = run(
        "neutron_moderation", mass_number=am, initial_energy=[2, "MeV"], final_energy=[1e-6, "MeV"]
    )
    alpha = ((am - 1) / (am + 1)) ** 2
    xi, _ = quad(lambda ep: math.log(1 / ep) / (1 - alpha), alpha, 1)  # uniform E'/E on [alpha, 1]
    assert r["xi"] == pytest.approx(xi, rel=1e-9)
    assert r["collisions"] == pytest.approx(lamarsh, abs=0.6)


def test_macroscopic_cross_sections_and_power() -> None:
    r = run(
        "neutron_moderation",
        mass_number=12,
        density=1600,
        molar_mass=0.012,
        sigma_s=4.8,
        sigma_a=0.0034,
    )
    n = 1600 * 6.02214076e23 / 0.012
    assert r["macroscopic_scattering"] == pytest.approx(n * 4.8e-28)
    assert r["moderating_ratio"] == pytest.approx(r["xi"] * 4.8 / 0.0034)
    f = run(
        "neutron_moderation",
        mass_number=235,
        density=1000,
        molar_mass=0.235,
        sigma_f=585,
        flux=1e17,
        volume=2,
    )
    rr = 1000 * 6.02214076e23 / 0.235 * 585e-28 * 1e17
    assert f["power"] == pytest.approx(rr * 200 * MEV * 2)


def test_counting_statistics() -> None:
    r = run("counting_statistics", gross_counts=1000, gross_time=100, background_counts=400, background_time=200,
            efficiency=0.2, **{"yield": 0.85})  # fmt: skip
    assert r["net_rate"] == pytest.approx(8.0) and r["net_rate_sd"] == pytest.approx(
        math.sqrt(1000 / 1e4 + 400 / 4e4)
    )
    assert r["detection_limit"] == pytest.approx(2.71 + 4.65 * math.sqrt(200)) and r[
        "critical_level"
    ] == pytest.approx(2.33 * math.sqrt(200))
    assert r["activity"] == pytest.approx(8 / 0.17)
    nonp = run("counting_statistics", measured_rate=1e4, dead_time=1e-5)
    assert nonp["true_rate"] == pytest.approx(1e4 / 0.9)
    par = run("counting_statistics", measured_rate=2e4, dead_time=1e-5, model="paralysable")
    for key in ("true_rate", "true_rate_high_branch"):
        n = par[key]
        assert n * math.exp(-n * 1e-5) == pytest.approx(2e4, rel=1e-12)
    assert par["true_rate"] < 1e5 < par["true_rate_high_branch"]
    assert "1 / (e tau)" in bad(
        "counting_statistics", measured_rate=4e4, dead_time=1e-5, model="paralysable"
    )


def test_details_pinned_by_mutation() -> None:
    cube = run("reactor_criticality", k_infinity=1.2, diffusion_length=0.1, geometry="cube")
    at = run(
        "reactor_criticality",
        k_infinity=1.2,
        diffusion_length=0.1,
        geometry="cube",
        size=cube["critical_size"],
    )
    assert at["k_eff"] == pytest.approx(1, rel=1e-12)
    t = run("photon_shielding", layers=[[50.0, 0.02], [20.0, 0.0]], transmission=1e-3)
    x = t["last_layer_thickness_for_target"]
    assert math.exp(-1.0 - 20.0 * x) == pytest.approx(1e-3, rel=1e-9)  # the first layer counts
    p2 = run("gamma_dose", activity=1e9, distance=2)
    assert p2["fluence_rate"] == pytest.approx(1e9 / (4 * math.pi * 4))
    pr = run("dose_weighting", absorbed=[["proton", 0.001]])
    assert pr["equivalent_dose"] == pytest.approx(0.002)
    # ICRP 103 eq. (4.3), branch below 1 MeV, at 0.1 MeV
    assert w_r_neutron(0.1) == pytest.approx(2.5 + 18.2 * math.exp(-(math.log(0.1) ** 2) / 6))
