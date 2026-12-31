"""Low-voltage electrical installations, level 26 (D135).

Expected values come from methods independent of the code's formulas:
- the exact phasor voltage drop (sending-end voltage minus receiving-end voltage);
- the reactive power that the computed capacitors give back (Q = 3 w C U^2 per connection);
- the published temperature factors of IEC 60364-5-52 table B.52.14 (2 decimals);
- the rod resistance by the average-potential method with the image rod (scipy dblquad);
- hand-built impedances for the short circuit and the transformer rule I"k ~ I_r / u_k.
"""

from __future__ import annotations

import cmath
import math

import pytest
from scipy.integrate import dblquad

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_drawer_and_level_26() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "electrical_installations")
    assert d.parent == "eng_calc" and "cable_losses" in d.ops and "not included" in d.description
    assert next(x for x in levels.LEVELS if x.number == 26).tools == (
        "electrical_installations",
        "electrical_loads",
    )


def test_voltage_drop_annex_g_and_phasor() -> None:
    r = run("voltage_drop", current=63, length=80, section=16, cos_phi=0.85)
    s = math.sqrt(1 - 0.85**2)
    u = (0.0225 * 80 / 16 * 0.85 + 0.08e-3 * 80 * s) * 63
    assert r["drop_v"] == pytest.approx(u) and r["drop_percent"] == pytest.approx(
        100 * u / (400 / math.sqrt(3))
    )
    z = complex(0.0225 * 80 / 16, 0.08e-3 * 80)
    vr = 400 / math.sqrt(3)
    i = 63 * cmath.exp(-1j * math.acos(0.85))
    exact = abs(vr + z * i) - vr
    # Annex G is the first-order drop; the exact phasor adds (I (X cos - R sin))^2 / (2 V) to second order
    second = (63 * (z.imag * 0.85 - z.real * s)) ** 2 / (2 * vr)
    assert r["drop_v"] + second == pytest.approx(exact, rel=3e-4)
    one = run("voltage_drop", system="single_phase", current=16, length=30, section=2.5)
    assert one["drop_v"] == pytest.approx(2 * 0.0225 * 30 / 2.5 * 16) and one["u0"] == 230
    m = run("voltage_drop", current=63, length=80, cos_phi=0.85, limit_percent=3)
    assert m["min_section"] == 16
    assert run("voltage_drop", current=63, length=80, section=16, cos_phi=0.85)["drop_percent"] <= 3
    assert run("voltage_drop", current=63, length=80, section=10, cos_phi=0.85)["drop_percent"] > 3
    al = run("voltage_drop", current=63, length=80, section=16, material="aluminium")
    assert al["drop_v"] == pytest.approx(0.036 * 80 / 16 * 63)


def test_short_circuit_transformer_and_line() -> None:
    r = run("short_circuit", network_power=500e6, transformer_power=630e3, transformer_uk=6,
            transformer_losses=6500, length=50, section=95, pe_section=50, fault_time=0.1)  # fmt: skip
    un, c = 400.0, 1.05
    zq = c * un**2 / 500e6
    zqc = complex(0.0995 * zq, 0.995 * zq)
    zt = 0.06 * un**2 / 630e3
    rt = 6500 * un**2 / 630e3**2
    xt = math.sqrt(zt**2 - rt**2)
    kt = 0.95 * c / (1 + 0.6 * xt / (un**2 / 630e3))
    zl = complex(0.017241 * 50 / 95, 0.08e-3 * 50)
    ztot = zqc + complex(rt, xt) * kt + zl
    assert r["ik3"] == pytest.approx(c * un / (math.sqrt(3) * abs(ztot)), rel=1e-12)
    assert r["kappa"] == pytest.approx(1.02 + 0.98 * math.exp(-3 * ztot.real / ztot.imag))
    assert r["min_section_adiabatic"] == pytest.approx(r["ik3"] * math.sqrt(0.1) / 115)
    assert r["ik1_min"] < r["ik3"]
    t = run("short_circuit", transformer_power=630e3, transformer_uk=6)
    ir = 630e3 / (math.sqrt(3) * 400)
    assert t["ik3"] == pytest.approx(
        ir / 0.06 * 1.05 / t["k_t"], rel=1e-12
    )  # pure reactance: I_r / u_k x c / K_T
    assert t["kappa"] == pytest.approx(2.0)
    assert (
        run("short_circuit", length=10, section=2.5, fault_time=0.4, insulation="xlpe")["k"] == 143
    )


def test_power_factor_correction_gives_back_its_reactive_power() -> None:
    r = run("power_factor_correction", power=[100, "kW"], cos_phi=0.7, target_cos_phi=0.95)
    qc = 100e3 * (math.tan(math.acos(0.7)) - math.tan(math.acos(0.95)))
    assert r["q_capacitor"] == pytest.approx(qc)
    w = 2 * math.pi * 50
    assert 3 * w * r["capacitance_per_unit"] * 400**2 == pytest.approx(
        qc
    )  # delta: each capacitor at 400 V
    st = run(
        "power_factor_correction",
        power=[100, "kW"],
        cos_phi=0.7,
        target_cos_phi=0.95,
        connection="star",
    )
    assert 3 * w * st["capacitance_per_unit"] * (400 / math.sqrt(3)) ** 2 == pytest.approx(qc)
    assert r["s_after"] == pytest.approx(math.hypot(100e3, r["q_after"]))
    assert r["current_ratio"] == pytest.approx(r["s_after"] / r["s_before"])
    h = run("power_factor_correction", power=[100, "kW"], cos_phi=0.7, short_circuit_power=10e6)
    assert h["resonance_harmonic"] == pytest.approx(math.sqrt(10e6 / h["q_capacitor"]))
    assert "at least" in bad("power_factor_correction", power=1000, cos_phi=0.9, target_cos_phi=0.8)


_B5214 = {  # IEC 60364-5-52 table B.52.14, ambient air temperature factors (reference 30 C)
    "pvc": {10: 1.22, 15: 1.17, 20: 1.12, 25: 1.06, 35: 0.94, 40: 0.87, 45: 0.79, 50: 0.71, 55: 0.61, 60: 0.50},
    "xlpe": {10: 1.15, 15: 1.12, 20: 1.08, 25: 1.04, 35: 0.96, 40: 0.91, 45: 0.87, 50: 0.82, 55: 0.76, 60: 0.71,
             65: 0.65, 70: 0.58, 75: 0.50, 80: 0.41},
}  # fmt: skip


@pytest.mark.parametrize("ins", ["pvc", "xlpe"])
def test_overload_temperature_factor_matches_table(ins: str) -> None:
    for t, k in _B5214[ins].items():
        r = run(
            "overload_protection",
            design_current=10,
            rated_current=16,
            tabulated_iz=24,
            ambient=t,
            insulation=ins,
        )
        assert round(r["k_temperature"], 2) == pytest.approx(k, abs=0.011)


def test_overload_coordination() -> None:
    r = run(
        "overload_protection",
        design_current=20,
        rated_current=25,
        tabulated_iz=32,
        ambient=40,
        grouping_factor=0.8,
    )
    iz = 32 * math.sqrt(30 / 40) * 0.8
    assert r["iz"] == pytest.approx(iz) and r["in_le_iz"] is False and r["coordinated"] is False
    g = run("overload_protection", design_current=20, rated_current=20, tabulated_iz=32)
    assert (
        g["coordinated"] is True
        and g["i2"] == pytest.approx(29)
        and g["conductor_temperature_at_ib"] == pytest.approx(30 + 40 * (20 / 32) ** 2)
    )


def _rod_avg_potential(rho: float, ln: float, a: float) -> float:
    """R of a rod: average surface potential of a uniform line current with its image (Howe)."""
    lam = 1 / ln  # A/m on the rod and on the image, total 1 A into the half-space

    def v(z: float, zp: float) -> float:
        return rho * lam / (4 * math.pi) / math.sqrt(a * a + (z - zp) ** 2)

    val, _ = dblquad(lambda zp, z: v(z, zp), 0, ln, -ln, ln, epsabs=1e-10, epsrel=1e-10)
    return val / ln


def test_earth_rod_and_tt() -> None:
    r = run("earth_electrode", resistivity=100, length=3, diameter=0.016, rcd_current=0.03)
    dw = 100 / (2 * math.pi * 3) * (math.log(4 * 3 / 0.008) - 1)
    assert r["resistance"] == pytest.approx(dw)
    assert r["resistance"] == pytest.approx(_rod_avg_potential(100, 3, 0.008), rel=0.02)
    assert r["tt_ok"] is True and r["max_resistance"] == pytest.approx(50 / 0.03)
    two = run("earth_electrode", resistivity=100, length=3, diameter=0.016, count=2, spacing=6)
    assert two["resistance"] == pytest.approx((dw + 100 / (2 * math.pi * 6)) / 2)
    h = run("earth_electrode", electrode="hemisphere", resistivity=100, radius=1)
    assert h["resistance"] == pytest.approx(100 / (2 * math.pi))
    pl = run("earth_electrode", electrode="plate", resistivity=100, area=1)
    assert pl["resistance"] == pytest.approx(100 / (4 * math.sqrt(1 / math.pi)))


def test_disconnection_tn_max_length() -> None:
    r = run("disconnection_tn", rated_current=16, curve="C", section=2.5, length=50)
    zmax = 0.95 * 230 / 160
    per_m = 0.0225 * (1 / 2.5 + 1 / 2.5)
    assert r["ia"] == 160 and r["max_zs"] == pytest.approx(zmax)
    assert r["max_length"] == pytest.approx(zmax / per_m) and r["disconnects"] is True
    b = run(
        "disconnection_tn",
        rated_current=16,
        curve="B",
        section=2.5,
        pe_section=1.5,
        source_impedance=0.2,
    )
    assert b["max_length"] == pytest.approx(
        (0.95 * 230 / 80 - 0.2) / (0.0225 * (1 / 2.5 + 1 / 1.5))
    )
    far = run("disconnection_tn", rated_current=32, curve="D", section=1.5, length=200)
    assert far["disconnects"] is False and far["max_length"] == pytest.approx(
        0.95 * 230 / 640 / (0.0225 * 2 / 1.5)
    )
    none = run("disconnection_tn", rated_current=32, curve="D", section=1.5, source_impedance=0.5)
    assert none["max_length"] == 0.0  # the source alone exceeds Z_s max


def test_cable_losses_and_lighting() -> None:
    r = run(
        "cable_losses", current=100, length=50, section=35, temperature=70, hours=4000, price=0.25
    )
    rc = 0.017241 * (1 + 0.00393 * 50) * 50 / 35
    assert r["power_loss"] == pytest.approx(3 * 100**2 * rc) and r["cost"] == pytest.approx(
        3 * 100**2 * rc * 4 * 0.25
    )
    li = run("lighting_lumen", illuminance=500, room_length=10, room_width=8, mounting_height=2.2,
             lumens_per_luminaire=4000, utilisation_factor=0.6, maintenance_factor=0.8, luminaire_power=32)  # fmt: skip
    assert (
        li["luminaires_exact"] == pytest.approx(500 * 80 / (4000 * 0.48)) and li["luminaires"] == 21
    )
    assert li["room_index"] == pytest.approx(80 / (2.2 * 18)) and li[
        "maintained_illuminance"
    ] == pytest.approx(21 * 1920 / 80)
    assert li["power_density_w_m2"] == pytest.approx(21 * 32 / 80)


def test_details_pinned_by_mutation() -> None:
    bad_tt = run("earth_electrode", resistivity=1000, length=1, diameter=0.016, rcd_current=0.3)
    assert bad_tt["tt_ok"] is False and bad_tt["touch_voltage"] > 50
    one = run("cable_losses", system="single_phase", current=10, length=20, section=2.5)
    assert one["power_loss"] == pytest.approx(2 * 100 * 0.017241 * 20 / 2.5)
    li = run("lighting_lumen", illuminance=300, room_length=5, room_width=4, mounting_height=2,
             lumens_per_luminaire=3000, utilisation_factor=0.5, maintenance_factor=0.8)  # fmt: skip
    assert li["luminaires_exact"] == pytest.approx(5.0) and li["luminaires"] == 5
    li2 = run("lighting_lumen", illuminance=310, room_length=5, room_width=4, mounting_height=2,
              lumens_per_luminaire=3000, utilisation_factor=0.5, maintenance_factor=0.8)  # fmt: skip
    assert li2["luminaires"] == 6  # 5.17 rounds up, never down
