"""Room and building acoustics, building physics, level 27 (D136).

Expected values come from methods independent of the code's formulas:
- the Sabine constant 0.161 s/m and Eyring tending to Sabine for small absorption;
- the normal-incidence mass law 10 lg(1 + (w m / 2 rho c)^2) minus about 5 dB for field incidence;
- the coincidence as the frequency where the bending-wave speed equals c (brentq);
- the A-weighting values of IEC 61672-1 table 3 (0.1 dB);
- I = W / (4 pi r^2) for the free field; Weyl's asymptotic mode count for the room modes;
- a finite-difference solution of 1-D conduction for the U-value;
- saturation pressures of ISO 13788 (2337 Pa at 20 C) and hand-built Glaser lines.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy.optimize import brentq

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_drawer_and_level_27() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "acoustics_building")
    assert d.parent == "eng_calc" and len(d.ops) >= 8
    assert next(x for x in levels.LEVELS if x.number == 27).tools == (
        "acoustics_building",
        "thermal_plants",
    )


def test_reverberation_sabine_eyring() -> None:
    r = run(
        "reverberation_time",
        volume=200,
        surfaces=[[100, 0.05], [80, 0.3], [40, 0.6]],
        speed_of_sound=343,
    )
    a = 100 * 0.05 + 80 * 0.3 + 40 * 0.6
    assert r["sabine_constant"] == pytest.approx(0.161, rel=2e-3)
    assert r["t_sabine"] == pytest.approx(r["sabine_constant"] * 200 / a)
    assert r["t_eyring"] < r["t_sabine"]
    small = run("reverberation_time", volume=200, surfaces=[[220, 0.01]], speed_of_sound=343)
    assert small["t_eyring"] == pytest.approx(small["t_sabine"], rel=6e-3)  # -ln(1 - a) ~ a
    am = a / 220
    rc = 220 * am / (1 - am)
    assert r["room_constant"] == pytest.approx(rc) and r["critical_distance"] == pytest.approx(
        math.sqrt(rc / (16 * math.pi))
    )
    lv = run(
        "reverberation_time",
        volume=200,
        surfaces=[[220, 0.24]],
        sound_power_level=90,
        distance=2,
        directivity=2,
    )
    rc2 = 220 * 0.24 / 0.76
    assert lv["spl_at_distance"] == pytest.approx(
        90 + 10 * math.log10(2 / (4 * math.pi * 4) + 4 / rc2)
    )
    air = run("reverberation_time", volume=200, surfaces=[[220, 0.24]], air_absorption=0.001)
    assert air["absorption_area"] == pytest.approx(220 * 0.24 + 0.8)
    assert "absorption" in bad("reverberation_time", volume=10, surfaces=[[10, 1.5]])


def test_mass_law_and_double_wall() -> None:
    r = run("sound_insulation", surface_mass=100, frequency=500)
    r0 = 10 * math.log10(1 + (2 * math.pi * 500 * 100 / (2 * 1.204 * 343.2)) ** 2)
    assert r["mass_law_r"] == pytest.approx(r0 - 5, abs=0.6)
    r2 = run("sound_insulation", surface_mass=200, frequency=500)
    assert r2["mass_law_r"] - r["mass_law_r"] == pytest.approx(20 * math.log10(2))
    dw = run("sound_insulation", surface_mass=10, mass_2=10, cavity=0.1)
    k = 2 * 1.204 * 343.2**2 / 0.1  # spring of the air per area, two equal masses: w^2 = 2 k / m
    assert dw["mass_air_mass_f0"] == pytest.approx(math.sqrt(k / 10) / (2 * math.pi))


def test_coincidence_from_the_bending_wave_speed() -> None:
    h, e, rho, nu = 0.012, 70e9, 2700.0, 0.33
    r = run(
        "sound_insulation",
        thickness=h,
        youngs_modulus=e,
        density=rho,
        poisson=nu,
        speed_of_sound=343,
    )
    b = e * h**3 / (12 * (1 - nu * nu))
    fc = brentq(lambda f: (b * (2 * math.pi * f) ** 2 / (rho * h)) ** 0.25 - 343, 1, 1e5)
    assert r["coincidence_frequency"] == pytest.approx(fc, rel=1e-9)
    assert 900 < fc < 1100  # aluminium 12 mm: f_c ~ 12 000 / h[mm] Hz


def test_composite_and_standardised_difference() -> None:
    same = run("sound_insulation", elements=[[5, 40], [5, 40]])
    assert same["composite_r"] == pytest.approx(40)
    r = run("sound_insulation", elements=[[9, 50], [1, 20]], partition_area=10, receiving_volume=50, receiving_t=0.5,
            source_level=90, speed_of_sound=343)  # fmt: skip
    tau = (9e-5 + 1e-2) / 10
    assert r["composite_r"] == pytest.approx(-10 * math.log10(tau))
    a2 = 0.161 * 50 / 0.5
    assert r["level_difference"] == pytest.approx(
        r["composite_r"] - 10 * math.log10(10 / a2), abs=0.02
    )
    assert r["d_nt"] == pytest.approx(r["level_difference"]) and r[
        "receiving_level"
    ] == pytest.approx(90 - r["level_difference"])


_IEC_A = {
    31.5: -39.4,
    63: -26.2,
    125: -16.1,
    250: -8.6,
    500: -3.2,
    1000: 0.0,
    2000: 1.2,
    4000: 1.0,
    8000: -1.1,
    16000: -6.6,
}


def test_a_weighting_matches_iec_61672_table() -> None:
    r = run("noise_levels", mode="a_weighting", band_levels=[80] * 10)
    for got, want in zip(r["a_corrections"], _IEC_A.values(), strict=True):
        assert got == pytest.approx(want, abs=0.06)
    assert r["lz"] == pytest.approx(90)
    one = run("noise_levels", mode="a_weighting", band_levels=[70], bands=[1000])
    assert one["la"] == pytest.approx(70, abs=1e-3)


def test_leq_and_lex() -> None:
    r = run("noise_levels", mode="leq", segments=[[88, 4]])
    assert r["leq"] == pytest.approx(88) and r["lex_8h"] == pytest.approx(88 - 10 * math.log10(2))
    m = run("noise_levels", mode="leq", segments=[[90, 1], [80, 7]])
    assert m["leq"] == pytest.approx(10 * math.log10((1e9 + 7e8) / 8))


def test_free_field_and_barrier() -> None:
    r = run("noise_levels", mode="free_field", sound_power_level=100, distance=1)
    assert r["spl"] == pytest.approx(10 * math.log10(1e-2 / (4 * math.pi) / 1e-12), abs=0.02)
    far = run("noise_levels", mode="free_field", sound_power_level=100, distance=2)
    assert r["spl"] - far["spl"] == pytest.approx(20 * math.log10(2))
    g = run(
        "noise_levels",
        mode="free_field",
        sound_power_level=100,
        distance=1,
        source="point_on_ground",
    )
    assert g["spl"] - r["spl"] == pytest.approx(3)
    ln = run("noise_levels", mode="free_field", sound_power_level=80, distance=10, source="line")
    assert ln["spl"] == pytest.approx(80 - 10 - 8)
    b = run(
        "noise_levels", mode="barrier", path_difference=0.343, frequency=500, speed_of_sound=343
    )
    assert b["fresnel_number"] == pytest.approx(1) and b["attenuation"] == pytest.approx(
        10 * math.log10(23)
    )


def test_room_modes_against_enumeration_and_weyl() -> None:
    lx, ly, lz, c = 5.0, 4.0, 2.8, 343.0
    r = run(
        "room_modes",
        length=lx,
        width=ly,
        height=lz,
        max_frequency=300,
        speed_of_sound=c,
        reverberation=0.5,
    )
    n = np.arange(0, 12)
    nx, ny, nz = np.meshgrid(n, n, n, indexing="ij")
    f = c / 2 * np.sqrt((nx / lx) ** 2 + (ny / ly) ** 2 + (nz / lz) ** 2)
    want = np.sort(f[(f > 0) & (f <= 300)])
    assert r["count"] == want.size and [m[0] for m in r["modes"]] == pytest.approx(want.tolist())
    assert r["lowest"] == pytest.approx(c / (2 * lx)) and r["modes"][0][4] == "axial"
    v, s, ll = lx * ly * lz, 2 * (lx * ly + lx * lz + ly * lz), 4 * (lx + ly + lz)
    weyl = (
        4 * math.pi * v * 300**3 / (3 * c**3)
        + math.pi * s * 300**2 / (4 * c**2)
        + ll * 300 / (8 * c)
    )
    assert r["count"] == pytest.approx(weyl, rel=0.1)
    assert r["schroeder_frequency"] == pytest.approx(2000 * math.sqrt(0.5 / v))


def test_resonant_absorbers() -> None:
    r = run(
        "resonant_absorber",
        kind="helmholtz",
        neck_radius=0.01,
        neck_length=0.05,
        cavity_volume=1e-3,
        speed_of_sound=343,
    )
    s, leff = math.pi * 1e-4, 0.05 + 2 * 0.85 * 0.01
    rho = 1.2
    k, m = rho * 343**2 * s * s / 1e-3, rho * s * leff  # lumped spring and mass
    assert r["frequency"] == pytest.approx(math.sqrt(k / m) / (2 * math.pi))
    un = run(
        "resonant_absorber",
        kind="helmholtz",
        neck_radius=0.01,
        neck_length=0.05,
        cavity_volume=1e-3,
        flanged=False,
    )
    assert un["effective_length"] == pytest.approx(0.05 + (0.85 + 0.61) * 0.01)
    p = run("resonant_absorber", kind="panel", panel_mass=5, air_gap=0.05)
    assert p["frequency"] == pytest.approx(p["rule_60"], rel=0.02)
    pf = run(
        "resonant_absorber",
        kind="perforated",
        porosity=0.1,
        plate_thickness=0.005,
        hole_diameter=0.005,
        air_gap=0.05,
    )
    assert pf["frequency"] == pytest.approx(343 / (2 * math.pi) * math.sqrt(0.1 / (0.009 * 0.05)))


def _fd_flux(
    layers: list[list[float]], rsi: float, rse: float, ti: float, te: float, per: int = 50
) -> float:
    """Steady 1-D conduction by finite differences; the surface films as conductances."""
    gs = [1 / rsi]
    for d, lam in layers:
        gs += [lam / (d / per)] * per
    gs.append(1 / rse)
    n = len(gs) - 1  # unknown node temperatures
    a = np.zeros((n, n))
    rhs = np.zeros(n)
    for i in range(n):
        a[i, i] = gs[i] + gs[i + 1]
        if i > 0:
            a[i, i - 1] = -gs[i]
        else:
            rhs[i] += gs[0] * ti
        if i < n - 1:
            a[i, i + 1] = -gs[i + 1]
        else:
            rhs[i] += gs[-1] * te
    t = np.linalg.solve(a, rhs)
    return gs[0] * (ti - t[0])


def test_u_value_against_finite_differences() -> None:
    layers = [[0.015, 0.7], [0.3, 0.25], [0.1, 0.035]]
    r = run("u_value", layers=layers, inside=20, outside=-5, area=10)
    q = _fd_flux(layers, 0.13, 0.04, 20, -5)
    assert r["heat_flux"] == pytest.approx(q, rel=1e-9) and r["u"] == pytest.approx(
        q / 25, rel=1e-9
    )
    assert r["interface_temperatures"][-1] == pytest.approx(-5 + q * 0.04)
    assert r["heat_loss"] == pytest.approx(10 * q, rel=1e-9)
    up = run("u_value", layers=layers, heat_flow="upward")
    assert up["r_total"] == pytest.approx(0.10 + 0.015 / 0.7 + 0.3 / 0.25 + 0.1 / 0.035 + 0.04)


def test_saturation_pressure_iso_13788() -> None:
    r = run(
        "glaser_condensation",
        layers=[[0.2, 1.0, 10]],
        inside=20,
        outside=-10,
        inside_rh=0.5,
        outside_rh=0.8,
    )
    # ISO 13788 values: 2337 Pa at 20 C, 259.9 Pa at -10 C (over ice)
    assert r["vapour_pressures"][0] == pytest.approx(0.5 * 2337, rel=2e-3)
    assert r["vapour_pressures"][-1] == pytest.approx(0.8 * 259.9, rel=3e-3)


def test_glaser_no_condensation_is_a_straight_line() -> None:
    layers = [[0.1, 0.035, 50], [0.2, 0.5, 5]]  # vapour-tight insulation inside, open layer outside
    r = run(
        "glaser_condensation", layers=layers, inside=20, outside=0, inside_rh=0.5, outside_rh=0.8
    )
    assert r["condensation"] is False and r["planes"] == []
    pi_, pe = r["vapour_pressures"][0], r["vapour_pressures"][-1]
    assert r["vapour_pressures"][1] == pytest.approx(pi_ + (pe - pi_) * 5 / 6)


def test_glaser_condensation_plane_and_rate() -> None:
    layers = [[0.1, 0.035, 1], [0.01, 0.2, 1000]]  # open insulation inside, tight skin outside
    r = run(
        "glaser_condensation", layers=layers, inside=20, outside=-5, inside_rh=0.6, outside_rh=0.8
    )
    assert r["condensation"] is True and r["planes"][0]["interface"] == 1
    t = r["interface_temperatures"][1]
    pc = (
        610.5 * math.exp(21.875 * t / (265.5 + t))
        if t < 0
        else 610.5 * math.exp(17.269 * t / (237.3 + t))
    )
    pi_, pe = r["vapour_pressures"][0], r["vapour_pressures"][-1]
    g = 2e-10 * ((pi_ - pc) / 0.1 - (pc - pe) / 10)
    assert r["planes"][0]["rate_g_m2_h"] == pytest.approx(g * 3600e3, rel=1e-9)
    assert r["vapour_pressures"][1] == pytest.approx(pc)
    assert "rows" in bad("glaser_condensation", layers=[[0.1, 0.035]], inside=20, outside=0)


def test_building_heat_load() -> None:
    r = run("building_heat_load", elements=[[120, 0.25], [20, 1.3]], bridges=[[40, 0.1]], air_changes=0.5, volume=300,
            inside=20, outside=-5, degree_days=2500)  # fmt: skip
    ht, hv = 30 + 26 + 4, 0.34 * 0.5 * 300
    assert r["h_transmission"] == pytest.approx(ht) and r["h_ventilation"] == pytest.approx(hv)
    assert r["design_load"] == pytest.approx((ht + hv) * 25) and r[
        "annual_energy_kwh"
    ] == pytest.approx(60 * (ht + hv))


def test_glaser_uses_the_iso_13788_surface_resistance() -> None:
    r = run("glaser_condensation", layers=[[0.2, 1.0, 10]], inside=20, outside=0)
    q = 20 / (0.25 + 0.2 + 0.04)  # ISO 13788 condensation check: R_si 0.25, R_se 0.04
    assert r["interface_temperatures"][0] == pytest.approx(20 - 0.25 * q)
