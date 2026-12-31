"""Cables, drives, sensors, small power electronics, safety distance, PID (D186)."""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest

from tests.conftest import ROOT, call, ok

EXAMPLES = json.loads((ROOT / "tests/examples_v049.json").read_text(encoding="utf-8"))
AMPACITY = json.loads(
    (ROOT / "src/oce_math_mcp/data/cable_ampacity.json").read_text(encoding="utf-8")
)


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
        "group_factor",
        "soil_factor",
        "temperature_factor",
        "breaking_ok",
        "overload_ratio",
        "overload_selective",
    ),
    *(
        "selectivity",
        "best_load_share",
        "efficiency",
        "load_share",
        "drop_share",
        "fuses_needed",
        "cable_ok_without_filter",
    ),
    *(
        "derating",
        "cable_factor",
        "k_factor",
        "thd",
        "transformer_derating",
        "resonance_order",
        "voltage_dip",
        "counts",
    ),
    *(
        "error_share",
        "gain",
        "duty_at_max",
        "duty_at_min",
        "turns_ratio",
        "turns",
        "window_use",
        "bus_use",
        "load",
    ),
    *("Kp", "K", "gain_margin", "sensitivity_peak"),
}


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples_answer_with_formula_and_units(op: str) -> None:
    for params in EXAMPLES[op]:
        r = call("eng_calc", operation=op, params=params)
        assert r["ok"] and r["formula_used"] and r["formatted"], r
        assert set(r["result"]) - PURE <= set(r["units"] or {}), (
            op,
            set(r["result"]) - PURE - set(r["units"] or {}),
        )


# ---------------------------------------------------------------- cables


def test_table_of_ampacities_is_smooth_and_ordered() -> None:
    """A wrong digit would leave the power law between the two next sizes, or the order of the methods."""
    sizes = np.log(AMPACITY["sizes"])
    for table in AMPACITY["amps"].values():
        assert set(table) == {"A1", "A2", "B1", "B2", "C", "D1", "D2", "E"}
        for amps in table.values():
            y = np.log(amps)
            for i in range(1, 15):
                x = (sizes[i] - sizes[i - 1]) / (sizes[i + 1] - sizes[i - 1])
                assert abs(y[i] - y[i - 1] - x * (y[i + 1] - y[i - 1])) < 0.055
        for low, high in (("A2", "A1"), ("A1", "B1"), ("B2", "B1"), ("B1", "C"), ("C", "E")):
            assert all(a <= b for a, b in zip(table[low], table[high], strict=True))


def test_published_ampacities_and_factors() -> None:
    """IEC 60364-5-52: 24 A for 2.5 mm2 PVC, two wires, B1; 0.87 at 40 C, 0.94 at 35 C; three circuits 0.70."""
    r = run("cable_ampacity", section=2.5, conductors=2, method="B1")
    assert r["ampacity"] == 24
    for insulation, rows in (
        ("pvc", ((20, 1.12), (40, 0.87), (60, 0.50))),
        ("xlpe", ((20, 1.08), (50, 0.82), (80, 0.41))),
    ):
        for t, k in rows:
            got = run("cable_ampacity", section=10, insulation=insulation, ambient=c(t))[
                "temperature_factor"
            ]
            assert got == pytest.approx(k, abs=0.006)
    assert run("cable_ampacity", section=10, circuits=3)["group_factor"] == near(0.7)
    assert run("cable_ampacity", section=10, method="D2", soil_resistivity=1)[
        "soil_factor"
    ] == near(1.5)


def test_smallest_cable_for_a_breaker() -> None:
    r = run("cable_ampacity", current=28, breaker=32, conductors=3, method="C")
    assert r["section_mm2"] == 4 and r["ok"]
    assert not run("cable_ampacity", section=2.5, current=28, breaker=32, method="C")["ok"]
    assert not run("cable_ampacity", section=25, current=40, breaker=32, method="C")["ok"]
    assert "parallel" in bad("cable_ampacity", current=2000)
    assert "Too hot" in bad("cable_ampacity", section=10, ambient=c(65))


def test_selectivity_of_two_breakers() -> None:
    down = {"In": 16, "curve": "C", "Icu": 6000}
    small = run(
        "breaker_selectivity", upstream={"In": 63, "curve": "C"}, downstream=down, fault_current=300
    )
    assert small["selectivity"] == "total" and small["selectivity_limit"] == 315 and small["ok"]
    assert (
        run(
            "breaker_selectivity",
            upstream={"In": 63, "curve": "C"},
            downstream=down,
            fault_current=2500,
        )["selectivity"]
        == "partial"
    )
    assert (
        run(
            "breaker_selectivity",
            upstream={"In": 20, "curve": "B"},
            downstream=down,
            fault_current=2500,
        )["selectivity"]
        == "none"
    )
    late = run(
        "breaker_selectivity",
        upstream={"In": 63, "Im": 630, "delay": 0.2},
        downstream=down,
        fault_current=5000,
    )
    assert late["selectivity"] == "total" and late["selectivity_limit"] is None
    known = run(
        "breaker_selectivity", upstream={"In": 63, "Is": 4000}, downstream=down, fault_current=3000
    )
    assert known["ok"]
    energy = run(
        "breaker_selectivity",
        upstream={"In": 63, "I2t": 30000},
        downstream={**down, "I2t": 20000},
        fault_current=3000,
    )
    assert energy["energy_selective"] and energy["selectivity"] == "total"
    weak = {"upstream": {"In": 63, "Is": 9000}, "downstream": down, "fault_current": 8000}
    assert not run("breaker_selectivity", **weak)["ok"] and "cannot open" in warned(
        "breaker_selectivity", **weak
    )


def test_transformer_against_its_circuit() -> None:
    q = {"S": 250e3, "V1": 20000, "V2": 400, "uk": 4, "P_cu": 3250, "P_0": 425}
    r = run("transformer_sizing", **q, load=200e3, cos_phi=0.8)
    zb = 400**2 / 250e3
    er = 3250 / 250e3
    z = zb * complex(er, math.sqrt(0.04**2 - er**2))
    i = 200e3 / 400 * complex(0.8, -0.6)
    # load voltage plus the drop in the windings gives back the voltage without load
    assert abs(r["voltage_at_load"] + z * i) == near(400, 1e-5)
    assert r["losses"] == near(425 + 0.64 * 3250) and r["efficiency"] == near(
        160e3 / (160e3 + r["losses"])
    )
    assert r["short_circuit_current"] == near(250e3 / math.sqrt(3) / 400 / 0.04)
    peak = [
        run("transformer_sizing", **q, load=250e3 * x, cos_phi=0.8)["efficiency"]
        for x in (0.9 * r["best_load_share"], r["best_load_share"], 1.1 * r["best_load_share"])
    ]
    assert peak[1] == max(peak)
    lead = run("transformer_sizing", **q, load=250e3, cos_phi=0.5, lagging="no")
    assert lead["voltage_drop_percent"] < 0
    small = {k: v for k, v in q.items() if k != "S"}
    assert run("transformer_sizing", **small, load=190e3)["S_chosen"] == 250e3


def test_direct_current_side_of_panels() -> None:
    two = run("pv_dc_side", Isc=13.9, strings=2, fuse_max=25)
    assert (
        two["reverse_current"] == near(1.25 * 13.9)
        and not two["fuses_needed"]
        and two["fuse"] is None
    )
    three = run("pv_dc_side", Isc=13.9, strings=3, fuse_max=25, length=25, I_mp=13, V_mp=500)
    assert three["fuses_needed"] and three["fuse"] == 25 and three["section_mm2"] == 4
    assert three["drop"] == near(2 * 0.0215 * 25 * 13 / 4)
    assert "No standard fuse" in warned("pv_dc_side", Isc=18, strings=3, fuse_max=25)


# ---------------------------------------------------------------- drives and power


def test_braking_energy_of_a_drive() -> None:
    w = 1450 * math.pi / 30
    r = run(
        "inverter_drive",
        power=7500,
        inertia=0.6,
        n1=[1450, "rpm"],
        stop_time=2,
        efficiency=1,
        cycle_time=30,
    )
    assert r["braking_energy"] == near(0.5 * 0.6 * w * w) and r["braking_peak_power"] == near(
        0.6 * w / 2 * w
    )
    assert r["resistor_max"] == near(780**2 / r["braking_peak_power"]) and r[
        "resistor_mean_power"
    ] == near(r["braking_energy"] / 30)
    assert (
        "no braking resistor"
        in call(
            "eng_calc",
            operation="inverter_drive",
            params={"power": 7500, "inertia": 0.01, "n1": 100, "stop_time": 5, "friction_torque": 3}
            | {"n1": [1000, "rpm"]},
        )["formatted"]
    )
    high = run("inverter_drive", motor_current=10, altitude=2000, ambient=c(50))
    assert high["derating"] == near(0.9 * 0.8) and high["drive_current"] == near(10 / 0.72)
    assert not run(
        "inverter_drive", power=7500, inertia=0.6, n1=[1450, "rpm"], stop_time=0.5, I_chopper=10
    )["ok"]


def test_harmonics_against_a_sampled_wave() -> None:
    spectrum = {"3": 60, "5": 30, "9": 10}
    r = run("harmonic_currents", current=100, spectrum=spectrum)
    t = np.arange(20000) / 20000
    phases = [
        sum(
            a * math.sqrt(2) * np.sin(h * (2 * math.pi * t - s))
            for h, a in ((1, 100), (3, 60), (5, 30), (9, 10))
        )
        for s in (0, 2 * math.pi / 3, 4 * math.pi / 3)
    ]
    assert r["rms_current"] == near(float(np.sqrt(np.mean(phases[0] ** 2))), 1e-6)
    assert r["neutral_current"] == near(float(np.sqrt(np.mean(sum(phases) ** 2))), 1e-6)
    assert r["thd"] == near(math.sqrt(0.36 + 0.09 + 0.01)) and r["cable_factor"] == 1
    k = (1 + 0.36 * 9 + 0.09 * 25 + 0.01 * 81) / (1 + 0.46)
    assert r["k_factor"] == near(k)
    assert run("harmonic_currents", current=100, spectrum={"5": 30})["neutral_current"] == 0
    for third, factor, by_neutral in (
        (10, 1, False),
        (30, 0.86, False),
        (45, 0.86, True),
        (70, 1, True),
    ):
        q = run("harmonic_currents", current=100, spectrum={"3": third})
        assert q["cable_factor"] == factor
        assert q["cable_current"] == near(
            (q["neutral_current"] if by_neutral else q["rms_current"]) / factor
        )
    assert "Resonance near order 7" in warned(
        "harmonic_currents",
        current=100,
        spectrum={"5": 30, "7": 12},
        S_short_circuit=7.4e6,
        Q_capacitor=150e3,
    )


def test_generator_for_a_starting_motor() -> None:
    q = {"loads": 6000, "motor_power": 4000, "dip_limit": 0.2, "xd": 0.2}
    r = run("genset_sizing", **q)
    assert r["starting_load"] == near(7 * 4000 / 0.85 / 0.88)
    same = run("genset_sizing", **q, S=r["size_for_start"])
    assert same["voltage_dip"] == near(0.2) and r["S_needed"] == near(r["size_for_start"])
    assert run("genset_sizing", **q, motor_method="inverter")["S_needed"] == near(
        1.1 * (6000 + 4000 / 0.85 / 0.88)
    )
    high = run("genset_sizing", **q, altitude=1500, ambient=c(35), aspiration="natural")
    assert high["derating"] == near((1 - 14 * 0.011) * 0.94)


# ---------------------------------------------------------------- sensors


def test_platinum_sensor_of_the_standard() -> None:
    """IEC 60751: 60.26 ohm at -100 C, 138.51 at 100 C, 175.86 at 200 C."""
    for t, r in ((-100, 60.26), (100, 138.51), (200, 175.86)):
        got = run("temperature_probe", sensor="Pt100", T=c(t))
        assert got["R_sensor"] == pytest.approx(r, abs=0.006)
        assert run("temperature_probe", sensor="Pt100", R=got["R_sensor"])["T"] == near(t, 1e-9)
    assert run("temperature_probe", sensor="Pt1000", T=c(100))["R_sensor"] == pytest.approx(
        1385.1, abs=0.06
    )
    long = run("temperature_probe", sensor="Pt100", T=c(50), wires=2, wire_resistance=0.5)
    assert long["wire_error"] == near(1 / 0.3851, 0.02)
    assert (
        run("temperature_probe", sensor="Pt100", T=c(50), wires=3, wire_resistance=0.5)[
            "wire_error"
        ]
        == 0
    )
    assert run("temperature_probe", sensor="Pt100", T=c(100), tolerance_class="A")[
        "tolerance"
    ] == near(0.35)


@pytest.mark.parametrize(
    ("kind", "t", "mv"),
    [("K", 100, 4.096), ("K", 1000, 41.276), ("K", -100, -3.554), ("J", 300, 16.327), ("T", 200, 9.288), ("N", 600, 20.613),
     ("E", 500, 37.005), ("S", 1000, 9.587), ("R", 1000, 10.506), ("B", 1500, 10.099)],
)  # fmt: skip
def test_thermocouples_of_the_nist_tables(kind: str, t: float, mv: float) -> None:
    r = run("temperature_probe", sensor=kind, T=c(t), T_cold=c(0))
    assert r["emf"] * 1e3 == pytest.approx(mv, abs=0.0006)
    back = run("temperature_probe", sensor=kind, emf_mV=r["emf"] * 1e3, T_cold=c(0))
    assert back["T"] == pytest.approx(t, abs=1e-6)


def test_cold_junction_adds_its_voltage() -> None:
    warm = run("temperature_probe", sensor="K", emf_mV=4.096 - 0.798, T_cold=c(20))
    assert warm["T"] == pytest.approx(100, abs=0.03)
    counts = run(
        "temperature_probe", sensor="K", T=c(100), T_cold=c(0), gain=100, V_ref=3.3, bits=12
    )
    assert counts["counts"] == int(0.4096 / 3.3 * 4096)
    assert "above the range" in warned(
        "temperature_probe", sensor="K", T=c(1000), T_cold=c(0), gain=100, V_ref=3.3
    )


def test_shunt_and_its_error() -> None:
    r = run(
        "current_shunt",
        I_max=20,
        V_max=0.05,
        V_adc=3.3,
        bits=12,
        offset=1e-4,
        tolerance=0.01,
        drift=0,
        I_check=1,
    )
    assert r["R"] == near(0.0025) and r["power"] == near(1) and r["gain"] == near(0.95 * 3.3 / 0.05)
    assert r["resolution"] == near(3.3 / 4096 / r["gain"] / 0.0025) and r["error"] == near(
        0.04 + 0.01
    )
    assert run("current_shunt", I_max=20, R=0.0025, V_adc=3.3, bidirectional="yes")["gain"] == near(
        r["gain"] / 2
    )


# ---------------------------------------------------------------- small power supplies


def test_linear_regulator() -> None:
    r = run("linear_regulator", V_in=12, V_out=5, I=0.3, I_q=0.005, R_th=60, ambient=c(40))
    assert (
        r["loss"] == near(7 * 0.3 + 0.06)
        and r["junction_temperature"] == near(40 + 60 * 2.16)
        and not r["ok"]
    )
    fit = run("linear_regulator", V_in=12, V_out=5, I=0.3, I_q=0.005, R_th=r["R_th_allowed"])
    assert fit["junction_temperature"] == near(125) and fit["ok"]
    assert not run("linear_regulator", V_in=5, V_in_min=4.5, V_out=3.3, I=0.1, dropout=1.3)["ok"]


def test_rectifier_ripple_and_charge_balance() -> None:
    q = {"V_ac": 18, "I": 2, "R_source": 0.05}
    r = run("rectifier_filter", **q, C=4.7e-3)
    assert r["ripple"] < r["ripple_rule"] and r["ripple"] == near(r["V_max"] - r["V_min"])
    assert r["V_max"] < 18 * math.sqrt(2) - 2
    # stiff source: between two peaks the capacitor alone feeds the load
    stiff = run("rectifier_filter", V_ac=18, I=2, R_source=0.002, C=0.02)
    top = 18 * math.sqrt(2) - 2
    x = np.linspace(0, 0.01, 200_001)
    fall = top - 2 * x / 0.02
    again = np.nonzero(
        (x > 0.004) & (18 * math.sqrt(2) * np.abs(np.cos(math.pi * 100 * x)) - 2 >= fall)
    )[0][0]
    assert stiff["ripple"] == near(2 * x[again] / 0.02, 0.06)
    sized = run("rectifier_filter", **q, ripple=3)
    assert run("rectifier_filter", **q, C=sized["C_needed"])["ripple"] == near(3, 0.01)
    life = run("rectifier_filter", **q, C=4.7e-3, life_rated=[2000, "h"], T_ambient=c(75))
    assert life["capacitor_life"] == near(2000 * 3600 * 8)
    half = run("rectifier_filter", V_ac=18, I=0.5, R_source=0.05, C=4.7e-3, bridge="no")
    assert (
        half["ripple"]
        > 1.8 * run("rectifier_filter", V_ac=18, I=0.5, R_source=0.05, C=4.7e-3)["ripple"]
    )


def test_flyback_balances_power_and_volt_seconds() -> None:
    q = {
        "V_in_min": 120,
        "V_in_max": 375,
        "V_out": 12,
        "I_out": 2,
        "f": 65000,
        "V_reflected": 100,
        "efficiency": 1,
        "V_diode": 0,
    }
    r = run("flyback_converter", **q, V_spike=80)
    d, n = r["duty_at_min"], r["turns_ratio"]
    assert 120 * d == near(12 * n * (1 - d)) and n == near(100 / 12)
    low = r["I_primary_peak"] - 120 * d / 65000 / r["L_primary"]
    assert (r["I_primary_peak"] + low) / 2 * d * 120 == near(24)
    assert low / r["I_primary_peak"] == near(
        1 / 3
    )  # ripple ratio 0.5: from 0.5 to 1.5 times the mean
    assert r["V_transistor"] == near(375 + 100 + 80) and r["V_diode_reverse"] == near(12 + 375 / n)
    # mean of the secondary current is the load; rms from the trapezium
    hi, lo = r["I_secondary_peak"], low * n
    assert (hi + lo) / 2 * (1 - d) == near(2) and r["I_secondary_rms"] == near(
        math.sqrt((1 - d) * (hi * hi + hi * lo + lo * lo) / 3)
    )
    top = r["I_primary_peak"]
    assert r["I_primary_rms"] == near(math.sqrt(d * (top * top + top * low + low * low) / 3))
    edge = run("flyback_converter", **q, ripple_ratio=1)
    assert 0.5 * edge["L_primary"] * edge["I_primary_peak"] ** 2 * 65000 == near(24)


def test_core_with_a_gap() -> None:
    q = {"L": 5e-4, "I_peak": 1.2, "I_rms": 0.5, "A_e": 52e-6}
    r = run("magnetic_core", **q, l_e=0.058, mu_r=2300)
    assert r["turns"] == math.ceil(5e-4 * 1.2 / 0.3 / 52e-6)
    reluctance = (r["gap"] + 0.058 / 2300) / (4e-7 * math.pi * 52e-6)
    assert r["turns"] ** 2 / reluctance == near(5e-4) and r["B_peak"] == near(
        r["turns"] * 1.2 / reluctance / 52e-6
    )
    hot = run("magnetic_core", **q, f=100e3, dI=1.2, steinmetz=[1.0, 1.0, 2.0], V_e=1e-6)
    assert hot["core_loss"] == near(1e5 * (hot["B_peak"] / 2) ** 2 * 1e-6)
    assert hot["skin_depth"] == near(0.241e-3, 0.01)
    assert "saturates" in warned("magnetic_core", **q, turns=20)


def test_coil_current_against_steps() -> None:
    r = run("inductive_clamp", L=0.1, R=48, V=24, V_clamp=36, rate=2)
    i, t, heat, dt = 0.5, 0.0, 0.0, 1e-7
    while i > 0:
        heat += 36 * i * dt
        i -= dt * (48 * i + 36) / 0.1
        t += dt
    assert r["release_time_clamp"] == near(t, 1e-3) and r["energy_clamp"] == near(heat, 1e-3)
    assert r["V_transistor"] == 60 and r["clamp_power"] == near(2 * r["energy_clamp"])
    f = run("inductive_clamp", kind="fuse", I_load=1.5, C=470e-6, V=24, R_inrush=0.5, I2t_fuse=2)
    x = np.linspace(0, 0.01, 200_001)
    assert (
        f["I2t_inrush"] == near(float(np.trapezoid((48 * np.exp(-x / 0.5 / 470e-6)) ** 2, x)), 1e-6)
        and f["fuse"] == 2
        and f["ok"]
    )


def test_running_time_of_batteries() -> None:
    q = {
        "capacity": [20, "Ah"],
        "voltage": 24,
        "load": 100,
        "efficiency": 0.8,
        "usable": 0.9,
        "ageing": 1,
    }
    r = run("battery_runtime", **q)
    assert r["time"] == near(480 * 0.9 * 0.8 / 100 * 3600)
    soft = run("battery_runtime", **q, resistance=0.1)
    assert soft["current"] * soft["voltage_under_load"] == near(125) and soft["time"] < r["time"]
    need = run("battery_runtime", **q, time_needed=2 * r["time"])
    assert need["energy_needed"] == near(2 * need["energy_stored"]) and not need["ok"]
    lead = run(
        "battery_runtime",
        capacity=[100, "Ah"],
        voltage=12,
        load=240,
        chemistry="lead",
        efficiency=1,
        ageing=1,
        usable=1,
    )
    assert lead["time"] == near(5 * 3600 * (5 / 20) ** 0.2)
    assert "below 0 C" in warned("battery_runtime", **q, temperature=c(-5))


def test_buses() -> None:
    r = run("field_bus", baud=19200, nodes=8, registers=10, turnaround=0, length=1300)
    assert (
        r["poll_time"] == near((8 + 25) * 11 / 19200 + 7 * 11 / 19200)
        and r["cycle_time"] == near(8 * r["poll_time"])
        and not r["ok"]
    )
    assert run("field_bus", bus="can", baud=1e6)["length_max"] == near(40, 0.05)
    can = run("field_bus", bus="can", baud=500000, messages=[[8, 1000]])
    assert can["load"] == near(135 / 500)  # 111 bits and 24 of stuffing in the worst case


# ---------------------------------------------------------------- safety distance and PID


def test_distances_of_iso_13855() -> None:
    q = {"t_device": 0.02, "t_machine": 0.18, "margin": 0}
    r = run("safety_distance", **q, resolution=0.014)
    assert r["distance_min"] == near(0.4) and r["speed"] == 2
    assert run("safety_distance", **q, resolution=0.030)["distance_min"] == pytest.approx(
        0.5
    )  # 528 mm at 2 m/s, 448 at 1.6: 500
    slow = run("safety_distance", t_device=0.02, t_machine=0.38, margin=0, resolution=0.03)
    assert slow["distance_min"] == near(1.6 * 0.4 + 0.128) and slow["speed"] == 1.6
    assert run("safety_distance", **q, device="beams")["distance_min"] == near(1.6 * 0.2 + 0.85)
    assert run("safety_distance", **q, device="two_hand")["distance_min"] == near(0.57)
    assert run("safety_distance", **q, device="mat", height=0)["distance_min"] == near(1.52)
    close = run("safety_distance", **q, resolution=0.014, distance=0.3)
    assert not close["ok"] and close["time_allowed"] == near(0.15)


def _loop(k: float, lag: float, dead: float, pid: dict[str, Any]) -> np.ndarray:
    dt = 0.01
    delay = int(dead / dt)
    u_old = np.zeros(delay + 1)
    y, acc, last, out = 0.0, 0.0, 0.0, []
    for n in range(int(20 * (lag + dead) / dt)):
        e = 1 - y
        acc += e * dt / pid["Ti"]
        u = pid["Kp"] * (e + acc + pid["Td"] * (e - last) / dt * (n > 0))
        last = e
        u_old = np.roll(u_old, 1)
        u_old[0] = u
        y += dt * (k * u_old[-1] - y) / lag
        out.append(y)
    return np.array(out)


def test_step_test_gives_the_process_back() -> None:
    t = np.arange(0, 120, 0.5)
    y = 20 + 2 * 10 * np.where(t > 6, 1 - np.exp(-np.maximum(t - 6, 0) / 12), 0)
    r = run("pid_tuning", times=t.tolist(), values=y.tolist(), step=10)
    assert r["K"] == near(2, 2e-3) and r["T"] == near(12, 0.01) and r["L"] == near(6, 0.02)


@pytest.mark.parametrize("method", ["simc", "imc", "cohen_coon", "ziegler_nichols"])
@pytest.mark.parametrize("controller", ["PI", "PID"])
def test_tuned_loops_settle(method: str, controller: str) -> None:
    r = run("pid_tuning", K=2, T=10, L=3, method=method, controller=controller)
    y = _loop(2, 10, 3, r)
    assert abs(y[-200:] - 1).max() < 0.02
    if method in ("simc", "imc"):
        assert y.max() < 1.3 and r["sensitivity_peak"] < 2 and r["phase_margin"] > 45


def test_rules_of_the_books() -> None:
    zn = run("pid_tuning", K=2, T=10, L=2, method="ziegler_nichols", controller="PID")
    assert (zn["Kp"], zn["Ti"], zn["Td"]) == (near(3), near(4), near(1))
    simc = run("pid_tuning", K=2, T=10, L=1)
    assert simc["Kp"] == near(2.5) and simc["Ti"] == near(8)
    cc = run("pid_tuning", K=1, T=10, L=2, method="cohen_coon")
    assert cc["Kp"] == near(5 * (0.9 + 0.2 / 12)) and cc["Ti"] == near(2 * 30.6 / 13)
    assert "sensitivity above 2" in warned("pid_tuning", K=2, T=10, L=2, method="ziegler_nichols")
    fast = run("pid_tuning", K=2, T=10, L=0, **{"lambda": 1})
    assert fast["Kp"] == near(5) and fast["Ti"] == near(4)
