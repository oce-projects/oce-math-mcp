"""Level 55 (D171): hydrogen from the electrolyser to the sockets of a house."""

from __future__ import annotations

import math
import re
from typing import Any

import pytest

from tests.conftest import call, ok

BAR, KWH, F, R, M = 1e5, 3.6e6, 96485.33212, 8.314462618, 2.01588e-3


def run(op: str, **p: Any) -> dict[str, Any]:
    return ok("eng_calc", operation=op, params=p)


def answer(op: str, **p: Any) -> dict[str, Any]:
    return call("eng_calc", operation=op, params=p)


def refused(op: str, match: str, **p: Any) -> None:
    r = answer(op, **p)
    assert not r["ok"] and re.search(match, r["error"]["message"]), r


def warned(op: str, match: str, **p: Any) -> bool:
    r = answer(op, **p)
    assert r["ok"], r
    return any(re.search(match, w) for w in r["warnings"])


# ---------------------------------------------------------------- gas


@pytest.mark.parametrize(
    ("t", "mpa", "z"),
    [
        (200, 1, 1.00675450),
        (300, 10, 1.05985282),
        (400, 50, 1.24304763),
        (500, 200, 1.74461629),
        (200, 200, 2.85953449),
    ],
)
def test_compressibility_gives_the_check_values_of_the_equation(
    t: float, mpa: float, z: float
) -> None:
    r = run("hydrogen_gas", p=[mpa, "MPa"], temperature=[t, "K"])
    assert r["compressibility"] == pytest.approx(z, abs=6e-9)


def test_density_of_vehicle_tanks_and_energy() -> None:
    """Usual figures: 24 kg/m3 at 350 bar and 40 kg/m3 at 700 bar, 15 C; 33.3 and 39.4 kWh/kg; 0.0899 kg/Nm3."""
    assert run("hydrogen_gas", p=[350, "bar"])["density"] == pytest.approx(24.0, rel=0.005)
    assert run("hydrogen_gas", p=[700, "bar"])["density"] == pytest.approx(40.2, rel=0.005)
    r = run("hydrogen_gas", mass=1)
    assert r["energy_lhv"] / KWH == pytest.approx(33.32, abs=0.01)
    assert r["energy_hhv"] / KWH == pytest.approx(39.39, abs=0.01)
    assert r["normal_volume"] == pytest.approx(1 / 0.08994, rel=1e-3)
    assert run("hydrogen_gas", volume=r["volume"])["mass"] == pytest.approx(1)
    refused("hydrogen_gas", "not both", mass=1, volume=1)
    refused("hydrogen_gas", "from -123 C", temperature=[100, "K"])


# ---------------------------------------------------------------- cells


def test_electrolyzer_agrees_with_faraday_and_with_the_doe_status() -> None:
    """DOE, status 2022: 1.9 V for a cell, 51 kWh/kg the stack, 55 the system, 2.5 % lost by crossover."""
    r = run("electrolyzer", cells=20, I=50, faraday_efficiency=1)
    e = ok(
        "eng_calc",
        operation="electrochemistry",
        params={"mode": "electrolysis", "I": 1000, "t": 3600, "n": 2, "formula": "H2"},
    )
    assert r["hydrogen_mass"] == pytest.approx(e["m"], rel=1e-4)
    d = run("electrolyzer", cells=20, I=50)
    assert d["stack_kwh_per_kg"] == pytest.approx(51, rel=0.02)
    assert d["system_kwh_per_kg"] == pytest.approx(55, rel=0.02)
    assert d["efficiency_lhv"] == pytest.approx(0.61, abs=0.015)
    assert d["water_volume"] * 998 + 0 == pytest.approx(
        d["hydrogen_mass"] + d["oxygen_mass"], rel=1e-4
    )
    assert d["energy"] == pytest.approx(d["system_power"] * 3600)
    assert d["voltage"] == pytest.approx(38)
    assert d["normal_flow"] == pytest.approx(d["hydrogen_rate"] / 0.08994, rel=1e-3)
    # energy balance: electricity = higher heating value of all the gas made in the cell + heat
    made = 20 * 50 * M / (2 * F) * 285830 / M
    assert d["stack_power"] == pytest.approx(made + d["heat"], rel=1e-6)


def test_electrolyzer_sized_from_the_mass() -> None:
    r = run("electrolyzer", cells=40, mass=1.2, time=[6, "h"])
    back = run("electrolyzer", cells=40, I=r["current"], time=[6, "h"])
    assert back["hydrogen_mass"] == pytest.approx(1.2)
    assert r["area_needed"] == pytest.approx(r["current"] / 2e4)
    a = run("electrolyzer", type="alkaline", cells=40, mass=1.2, time=[6, "h"])
    assert a["area_needed"] == pytest.approx(4 * r["area_needed"])
    assert run("electrolyzer", I=50, area=[25, "cm2"])["current_density"] == pytest.approx(2e4)
    assert not warned("electrolyzer", "More current than usual", I=50, area=[25, "cm2"])
    assert warned("electrolyzer", "More current than usual", I=50, area=[15, "cm2"])
    assert warned("electrolyzer", "mixed .HHO", I=50, V_cell=2)
    assert warned("electrolyzer", "V_cell = 1.9 V assumed", I=50)
    assert not warned("electrolyzer", "V_cell = 1.9 V assumed", I=50, V_cell=2)
    refused("electrolyzer", "Give I", cells=4)
    refused("electrolyzer", "Give I", cells=4, I=3, mass=1)
    refused("electrolyzer", "above 1.23 V", I=3, V_cell=1.2)
    refused("electrolyzer", "time must be above", I=3, time=0)


def test_fuel_cell_efficiency_is_the_voltage_over_1253_mv() -> None:
    r = run("fuel_cell", cells=50, I=100, V_cell=0.7, utilization=1, time=3600)
    assert r["efficiency_lhv"] == pytest.approx(0.7 / 1.2532, rel=1e-3)
    assert r["hydrogen_mass"] == pytest.approx(50 * 100 * M / (2 * F) * 3600)
    assert r["power"] + r["heat"] == pytest.approx(r["hydrogen_rate"] / M * 285830, rel=1e-6)
    assert r["air_flow"] / r["hydrogen_rate"] == pytest.approx(2 * 34.3, rel=0.002)
    assert run("fuel_cell", cells=50, power=3500, V_cell=0.7)["current"] == pytest.approx(100)
    half = run("fuel_cell", cells=50, I=100, V_cell=0.7, utilization=0.5)
    assert half["voltage"] == pytest.approx(35)
    assert half["hydrogen_rate"] == pytest.approx(2 * r["hydrogen_rate"])
    refused("fuel_cell", "Give I or power", cells=5)
    refused("fuel_cell", "below 1.23 V", I=5, V_cell=1.3)


def test_drying() -> None:
    """Water at 60 C: 19.95 kPa; ice at -40 C: 12.84 Pa (tables)."""
    r = run("hydrogen_drying", p=[30, "bar"], temperature=60, dew_point=-40, rate=1e-4, time=1000)
    assert r["vapour_share"] * 30 * BAR == pytest.approx(19950, rel=0.002)
    assert r["water_after"] == pytest.approx(8.9367 * 12.84 / (30 * BAR), rel=0.005)
    assert r["water_before"] == pytest.approx(8.9367 * 19950 / (30 * BAR - 19950), rel=0.002)
    assert r["water_removed"] == pytest.approx(r["water_before"] - r["water_after"])
    assert r["water_mass"] == pytest.approx(r["water_removed"] * 0.1)
    refused("hydrogen_drying", "must exceed", p=[0.1, "bar"], temperature=60)
    refused("hydrogen_drying", "must be below", p=[10, "bar"], temperature=20, dew_point=30)
    refused("hydrogen_drying", "from -80", p=[10, "bar"], dew_point=-90)


# ---------------------------------------------------------------- compressor and tank


def test_compression() -> None:
    one = run(
        "hydrogen_compression",
        p1=[1, "bar"],
        p2=[2, "bar"],
        temperature=27,
        stages=1,
        efficiency=1,
        motor_efficiency=1,
        rate=0.001,
    )
    g = 1.405
    ideal = R / M * 300.15 * g / (g - 1) * (2 ** ((g - 1) / g) - 1)
    assert one["work_per_kg"] == pytest.approx(ideal, rel=2e-3)
    assert one["outlet_temperature"] == pytest.approx(300.15 * 2 ** (0.405 / 1.405))
    assert one["power"] == pytest.approx(one["work_per_kg"] / 1000)
    # many stages come down to the isothermal work, never below it
    many = run(
        "hydrogen_compression",
        p1=[1, "bar"], p2=[2, "bar"], temperature=27, stages=50, efficiency=1, motor_efficiency=1,
    )  # fmt: skip
    iso = R / M * 300.15 * math.log(2)
    assert iso < many["work_per_kg"] < 1.004 * iso
    big = run("hydrogen_compression", p1=[30, "bar"], p2=[350, "bar"])
    assert big["stages"] == big["stages_needed"] and big["outlet_temperature"] <= 423.15
    assert big["stage_ratio"] ** big["stages"] == pytest.approx(350 / 30)
    assert 1 < big["kwh_per_kg"] < 3
    assert big["share_of_lhv"] == pytest.approx(big["kwh_per_kg"] / 33.32, rel=1e-3)
    few = {"p1": [30, "bar"], "p2": [350, "bar"], "stages": 1}
    assert warned("hydrogen_compression", "stages are needed", **few)
    assert not warned("hydrogen_compression", "stages are needed", p1=30e5, p2=350e5)
    refused("hydrogen_compression", "must be above p1", p1=2e5, p2=1e5)
    refused("hydrogen_compression", "T_limit", p1=1e5, p2=2e5, T_limit=20)


def test_storage() -> None:
    r = run("hydrogen_storage", mass=1, p=[30, "bar"], p_min=[6, "bar"], consumption=1e-4)
    top = run("hydrogen_gas", p=[30, "bar"], volume=r["volume"])["mass"]
    low = run("hydrogen_gas", p=[6, "bar"], volume=r["volume"])["mass"]
    assert top - low == pytest.approx(1) and r["left_mass"] == pytest.approx(low)
    assert r["total_mass"] == pytest.approx(top) and r["duration"] == pytest.approx(1e4)
    hot = run("hydrogen_gas", p=r["pressure_when_hot"], temperature=50, volume=r["volume"])
    assert hot["mass"] == pytest.approx(top, rel=1e-6)
    v = run("hydrogen_storage", volume=r["volume"], p=[30, "bar"], p_min=[6, "bar"])
    assert v["usable_mass"] == pytest.approx(1)
    assert v["usable_energy"] / KWH == pytest.approx(33.32, abs=0.01)
    refused("hydrogen_storage", "must be below p", mass=1, p=[2, "bar"], p_min=[3, "bar"])
    refused("hydrogen_storage", "Give mass", p=[30, "bar"])


# ---------------------------------------------------------------- engine


def test_mixture_agrees_with_the_doe_course() -> None:
    """DOE: 34.33 kg/kg, 29.6 % of the chamber taken, direct injection 42 % more than a carburettor."""
    base: dict[str, Any] = {"bore": 0.09, "stroke": 0.09, "n": [3000, "rpm"], "lambda": 1}
    port, direct = (
        run("hydrogen_engine", **base),
        run("hydrogen_engine", **base, injection="direct"),
    )
    assert port["afr"] == pytest.approx(34.33, rel=0.002)
    assert port["hydrogen_volume_share"] == pytest.approx(0.296, abs=0.001)
    assert direct["power"] / port["power"] == pytest.approx(1.42, abs=0.005)
    lean = run("hydrogen_engine", **(base | {"lambda": 2}))
    assert lean["afr"] == pytest.approx(2 * port["afr"])
    assert 0.5 < lean["power"] / port["power"] < 0.62  # "about half" with twice the air


def test_engine_sized_from_the_power() -> None:
    r = run("hydrogen_engine", power=[5, "kW"], n=[3000, "rpm"], cylinders=2, brake_efficiency=0.3)
    assert r["bore"] == pytest.approx(r["stroke"])
    assert r["displacement"] == pytest.approx(2 * math.pi / 4 * r["bore"] ** 3)
    assert r["fuel_flow"] * r["lhv"] * 0.3 == pytest.approx(5000)
    assert r["fuel_per_cycle"] * 2 * 25 == pytest.approx(r["fuel_flow"])
    assert r["heat_rejected"] == pytest.approx(5000 / 0.3 - 5000)
    assert r["bmep"] * r["displacement"] * 25 == pytest.approx(5000)
    assert r["torque"] == pytest.approx(5000 / (100 * math.pi))
    assert r["piston_speed"] == pytest.approx(100 * r["stroke"])
    assert r["exhaust_water"] / r["fuel_flow"] == pytest.approx(8.937, rel=1e-3)
    same = run(
        "hydrogen_engine",
        bore=r["bore"], stroke=r["stroke"], n=[3000, "rpm"], cylinders=2, brake_efficiency=0.3,
    )  # fmt: skip
    assert same["power"] == pytest.approx(5000)
    wide = run("hydrogen_engine", power=5000, n=[3000, "rpm"], bore_stroke_ratio=1.25)
    assert wide["bore"] / wide["stroke"] == pytest.approx(1.25)


def test_fuel_drawn_in_from_the_partial_pressure() -> None:
    r = run("hydrogen_engine", bore=0.09, stroke=0.09, n=[3000, "rpm"], volumetric_efficiency=0.9)
    vd = math.pi / 4 * 0.09**3
    mass = 0.9 * 101325 * r["hydrogen_volume_share"] * vd / (R / M * 298.15)
    assert r["fuel_per_cycle"] == pytest.approx(mass)


def test_cylinder_pressure_burns_the_hydrogen_of_the_mixture() -> None:
    """With the gas constant of the mixture the trapped heat is that of hydrogen_engine; with that of air it is too high."""
    n = [3000, "rpm"]
    e = run(
        "hydrogen_engine",
        bore=0.09,
        stroke=0.09,
        n=n,
        p_intake=95e3,
        T_intake=56.85,
        volumetric_efficiency=1,
    )
    base: dict[str, Any] = {
        "bore": 0.09, "stroke": 0.09, "n": n, "compression_ratio": 11, "p_intake": 95e3, "T_intake": 330,
        "afr": e["afr"], "lhv": e["lhv"], "combustion_efficiency": 1,
    }  # fmt: skip
    c = run("cylinder_pressure", **base, gas_constant=e["mixture_gas_constant"])
    want = e["fuel_per_cycle"] * e["lhv"] * 11 / 10  # the cylinder holds the chamber too
    assert c["heat_released"] == pytest.approx(want, rel=1e-3)
    air = run("cylinder_pressure", **base)
    assert air["heat_released"] / c["heat_released"] == pytest.approx(
        e["mixture_gas_constant"] / 287, rel=1e-6
    )


def test_engine_warnings_and_refusals() -> None:
    base: dict[str, Any] = {"power": 5000, "n": [3000, "rpm"]}
    assert warned("hydrogen_engine", "nitrogen oxides", **base, **{"lambda": 1.5})
    assert not warned("hydrogen_engine", "nitrogen oxides", **base, **{"lambda": 2})
    assert warned("hydrogen_engine", "ultra-lean", **base, **{"lambda": 3.5})
    assert not warned("hydrogen_engine", "ultra-lean", **base, **{"lambda": 3.3})
    assert warned("hydrogen_engine", "853 K", **base, compression_ratio=14)
    assert not warned("hydrogen_engine", "853 K", **base, compression_ratio=10)
    assert warned("hydrogen_engine", "0.28 assumed", **base)
    assert not warned("hydrogen_engine", "0.28 assumed", **base, brake_efficiency=0.3)
    refused("hydrogen_engine", "air ratio", **base, **{"lambda": 0.8})
    refused("hydrogen_engine", "Give power", n=[3000, "rpm"])
    refused("hydrogen_engine", "Give power", **base, bore=0.08, stroke=0.08)
    refused("hydrogen_engine", "bore with stroke", n=[3000, "rpm"], bore=0.08)
    refused("hydrogen_engine", "above 1", **base, compression_ratio=1)
    refused("hydrogen_engine", "mm", n=[3000, "rpm"], bore=90, stroke=90)


# ---------------------------------------------------------------- nozzles and leaks


def test_injector_and_nozzle() -> None:
    g = 1.405
    r = run(
        "hydrogen_injector",
        fuel_per_cycle=6e-6,
        n=[3000, "rpm"],
        p=5e5,
        window_deg=90,
        Cd=1,
        temperature=20,
    )
    assert r["open_time"] == pytest.approx(0.005) and r["choked"] is True
    flux = 5e5 * math.sqrt(g / (R / M * 293.15)) * (2 / (g + 1)) ** ((g + 1) / (2 * (g - 1)))
    assert r["area"] == pytest.approx(6e-6 / 0.005 / flux)
    assert r["diameter"] == pytest.approx(math.sqrt(4 * r["area"] / math.pi))
    # a very small difference of pressure: Bernoulli
    s = run("hydrogen_leak", d=0.001, p=101325 + 100, Cd=1, temperature=20)
    rho = 101325 * M / (R * 293.15)
    assert s["leak_rate"] == pytest.approx(math.pi / 4e6 * math.sqrt(2 * rho * 100), rel=1e-3)
    assert warned("hydrogen_injector", "not choked", fuel_per_cycle=6e-6, n=[3000, "rpm"], p=1.5e5)
    refused("hydrogen_injector", "above p_back", fuel_per_cycle=6e-6, n=[3000, "rpm"], p=1e5)
    refused(
        "hydrogen_injector",
        "degrees of the crank",
        fuel_per_cycle=6e-6,
        n=[3000, "rpm"],
        p=5e5,
        window_deg=721,
    )


def test_leak_and_ventilation() -> None:
    r = run("hydrogen_leak", rate=1e-5, volume=30, temperature=20)
    q = 1e-5 / (101325 * M / (R * 293.15))
    assert r["leak_flow"] == pytest.approx(q)
    held = run("hydrogen_leak", rate=1e-5, temperature=20, air_flow=r["air_flow_needed"])
    assert held["concentration"] == pytest.approx(0.01)
    assert r["air_changes"] == pytest.approx(r["air_flow_needed"] * 120)
    # the gas pushes mixed air out: c = 1 - exp(-q t / V)
    assert 1 - math.exp(-q * r["time_to_flammable"] / 30) == pytest.approx(0.04)
    assert 1 - math.exp(-q * r["time_to_limit"] / 30) == pytest.approx(0.01)
    half = {"rate": 1e-5, "air_flow": r["air_flow_needed"] / 2}
    assert warned("hydrogen_leak", "Not enough air", **half)
    refused("hydrogen_leak", "at most 0.04", rate=1e-5, limit=0.05)
    refused("hydrogen_leak", "Give d", p=5e5)
    refused("hydrogen_leak", "above p_out", d=0.001, p=1e5)


# ---------------------------------------------------------------- generator and whole chain


def test_generator_set() -> None:
    r = run(
        "generator_set",
        power=3000,
        power_factor=0.9,
        efficiency=0.8,
        starting_power=4000,
        ratio=1.5,
    )
    assert r["rpm"] == pytest.approx(3000) and r["engine_rpm"] == pytest.approx(2000)
    assert r["current"] == pytest.approx(3000 / 0.9 / 230)
    assert r["shaft_power"] == pytest.approx(3750)
    assert r["engine_power_needed"] == pytest.approx(5000)
    assert r["shaft_torque"] == pytest.approx(3750 / (100 * math.pi))
    t = run("generator_set", power=9000, power_factor=1, V=400, phases=3, poles=4)
    assert t["rpm"] == pytest.approx(1500)
    assert t["current"] == pytest.approx(9000 / 400 / math.sqrt(3))
    assert run("generator_set", power=3000, starting_power=10)[
        "engine_power_needed"
    ] == pytest.approx(3000 / 0.85)
    refused("generator_set", "even number", power=3000, poles=3)
    refused("generator_set", "1 or 3", power=3000, phases=2)


def test_chain_never_feeds_itself() -> None:
    r = run("hydrogen_chain", energy_out=[10, "kWh"])
    assert r["round_trip"] == pytest.approx(33.32 * 0.28 * 0.85 / 55, rel=1e-3)
    assert r["energy_in"] == pytest.approx(r["energy_out"] / r["round_trip"])
    assert r["energy_lost"] == pytest.approx(r["energy_in"] - r["energy_out"])
    assert r["hydrogen_mass"] * 55 * KWH == pytest.approx(r["energy_in"])
    assert r["battery_energy_in"] == pytest.approx(10 * KWH / 0.9)
    assert r["times_battery"] == pytest.approx(r["energy_in"] / r["battery_energy_in"])
    back = run("hydrogen_chain", energy_in=r["energy_in"])
    assert back["energy_out"] == pytest.approx(10 * KWH)
    worse = run(
        "hydrogen_chain",
        energy_out=[10, "kWh"],
        compression_kwh_per_kg=3,
        losses=0.1,
        heat_recovery=0.5,
    )
    assert worse["round_trip"] == pytest.approx(r["round_trip"] * 0.9 * 55 / 58)
    assert worse["useful_heat"] == pytest.approx(
        worse["hydrogen_mass"] * 0.9 * 33.32 * KWH * 0.72 * 0.5, rel=1e-3
    )
    best = run(
        "hydrogen_chain",
        energy_out=1,
        electrolyzer_kwh_per_kg=39.5,
        engine_efficiency=1,
        generator_efficiency=1,
    )
    assert best["round_trip"] < 1
    assert warned("hydrogen_chain", "cannot feed its own", energy_out=1)
    refused("hydrogen_chain", "cannot be below 39.4", energy_out=1, electrolyzer_kwh_per_kg=33)
    refused("hydrogen_chain", "Give energy_out", losses=0.1)
    refused("hydrogen_chain", "are shares", energy_out=1, losses=1)


def test_guided_project_closes_its_energy_balance() -> None:
    out = run("project_run", id="hydrogen_generator", use_examples="yes")
    s = {x["name"]: x["result"] for x in out["steps"]}
    assert s["engine"]["power"] == pytest.approx(s["set"]["engine_power_needed"])
    assert s["cell"]["hydrogen_mass"] == pytest.approx(s["chain"]["hydrogen_mass"], rel=1e-6)
    assert s["cell"]["energy"] == pytest.approx(s["chain"]["energy_in"], rel=1e-6)
    assert s["tank"]["usable_mass"] == pytest.approx(s["fuel"]["float"])
    # friction and pumping: the gas gives more than the shaft
    assert s["gas"]["imep"] > s["engine"]["bmep"]
    assert s["crank"]["mean_torque"] > s["engine"]["torque"]


# ---------------------------------------------------------------- numbers written in the text


def said(op: str, params: dict[str, Any], *wanted: tuple[str, float, float]) -> None:
    """Each number of the text, found by the words after it, is the value of the result in the unit of the text."""
    r = answer(op, **params)
    assert r["ok"], r
    for words, value, factor in wanted:
        found = re.findall(r"(-?[\d.]+(?:e[+-]?\d+)?) ?" + words, r["formatted"])
        assert found, (words, r["formatted"])
        assert float(found[0]) == pytest.approx(value * factor, rel=6e-3), (words, r["formatted"])


def test_text_of_gas_cell_and_drying() -> None:
    p: dict[str, Any] = {"p": [30, "bar"], "temperature": 20, "mass": 2}
    r = run("hydrogen_gas", **p)
    said("hydrogen_gas", p, ("bar abs", 30, 1), ("C: ", 20, 1), ("kg/m3", r["density"], 1), ("m3 \\(", r["volume"], 1),
         ("normal m3", r["normal_volume"], 1), ("kWh", r["energy_lhv"], 1 / KWH))  # fmt: skip
    p = {"cells": 4, "I": 50, "time": [2, "h"]}
    r = run("electrolyzer", **p)
    said("electrolyzer", p, ("A at", 50, 1), ("V: ", 7.6, 1), ("g/h", r["hydrogen_rate"], 3.6e6),
         ("normal litres", r["normal_flow"], 3.6e6), ("kW drawn", r["system_power"], 1e-3),
         ("kWh/kg", r["system_kwh_per_kg"], 1), ("h [\\d.]+ kg", 2, 1), ("kg, ", r["hydrogen_mass"], 1),
         ("L of pure", r["water_volume"], 1e3), ("cm2 for each", r["area_needed"], 1e4))  # fmt: skip
    said("electrolyzer", p | {"area": [20, "cm2"]}, ("A/cm2", 2.5, 1))
    assert warned("electrolyzer", "work at about 2 A/cm2", I=50, area=[5, "cm2"])
    p = {"cells": 50, "I": 100, "V_cell": 0.7, "time": 3600}
    r = run("fuel_cell", **p)
    said("fuel_cell", p, ("kW, ", 3.5, 1), ("A at", 100, 1), ("V, ", 35, 1), ("g/h", r["hydrogen_rate"], 3.6e6),
         ("% ", r["efficiency_lhv"], 100), ("kW of heat", r["heat"], 1e-3), ("kg in all", r["hydrogen_mass"], 1))  # fmt: skip
    p = {"p": [2, "bar"], "temperature": 60, "dew_point": 10, "rate": 1e-4}
    r = run("hydrogen_drying", **p)
    said("hydrogen_drying", p, ("g of water", r["water_before"], 1e3), ("g to remove", r["water_removed"], 1e3),
         ("g/h", r["water_rate"], 3.6e6))  # fmt: skip
    assert r["water_after"] == pytest.approx(8.9367 * 1228 / (2 * BAR - 1228), rel=2e-3)


def test_text_of_compressor_tank_and_engine() -> None:
    p: dict[str, Any] = {
        "p1": [10, "bar"],
        "p2": [90, "bar"],
        "stages": 2,
        "temperature": 20,
        "T_limit": 100,
    }
    r = run("hydrogen_compression", **p)
    t2 = 293.15 * (1 + (3 ** (0.405 / 1.405) - 1) / 0.65)
    assert r["outlet_temperature"] == pytest.approx(t2)
    said("hydrogen_compression", p, ("C, ", t2 - 273.15, 1), ("kWh for each", r["kwh_per_kg"], 1),
         ("% of the energy", r["share_of_lhv"], 100))  # fmt: skip
    assert warned("hydrogen_compression", "Outlet above 100 C", **p)
    p = {"mass": 1, "p": [30, "bar"], "consumption": 1e-4}
    r = run("hydrogen_storage", **p)
    said("hydrogen_storage", p, ("m3 at", r["volume"], 1), ("bar abs", 30, 1), ("kg to use", 1, 1),
         ("kWh", r["usable_energy"], 1 / KWH), ("kg left", r["left_mass"], 1),
         ("bar at 50 C", r["pressure_when_hot"], 1e-5), ("h\\.", r["duration"], 1 / 3600))  # fmt: skip
    p = {"power": 5000, "n": [3000, "rpm"], "cylinders": 2, "bore_stroke_ratio": 1.25}
    r = run("hydrogen_engine", **p)
    assert math.pi / 4 * r["bore"] ** 2 * r["stroke"] * 2 == pytest.approx(r["displacement"])
    said("hydrogen_engine", p, ("cm3", r["displacement"], 1e6), ("mm and", r["bore"], 1e3), ("mm; ", r["stroke"], 1e3),
         ("kW", 5, 1), ("N m", r["torque"], 1), ("rpm", 3000, 1), ("bar", r["bmep"], 1e-5),
         ("g/h", r["fuel_flow"], 3.6e6), ("kg of air", r["afr"], 1))  # fmt: skip


def test_compression_work_uses_the_real_gas_at_the_pressures_of_the_stage() -> None:
    p: dict[str, Any] = {
        "p1": 2e7,
        "p2": 8e7,
        "stages": 2,
        "temperature": 27,
        "efficiency": 1,
        "motor_efficiency": 1,
    }
    t2 = 300.15 * 2 ** (0.405 / 1.405)
    one = R / M * 300.15 * 1.405 / 0.405 * (2 ** (0.405 / 1.405) - 1)
    z = [run("hydrogen_gas", p=q, temperature=[t, "K"])["compressibility"]
         for q, t in ((2e7, 300.15), (4e7, t2), (4e7, 300.15), (8e7, t2))]  # fmt: skip
    assert run("hydrogen_compression", **p)["work_per_kg"] == pytest.approx(one * sum(z) / 2)


def test_text_of_injector_leak_generator_and_chain() -> None:
    p: dict[str, Any] = {"fuel_per_cycle": 6e-6, "n": [3000, "rpm"], "p": 5e5}
    r = run("hydrogen_injector", **p)
    assert r["flow"] * r["open_time"] == pytest.approx(6e-6)
    said("hydrogen_injector", p, ("ms", r["open_time"], 1e3), ("g/s", r["flow"], 1e3), ("mm2", r["area"], 1e6),
         ("mm\\)", r["diameter"], 1e3))  # fmt: skip
    p = {"rate": 1e-5, "volume": 30, "air_flow": 0.02}
    r = run("hydrogen_leak", **p)
    said("hydrogen_leak", p, ("g/h", 36, 1), ("L/min", r["leak_flow"], 6e4), ("m3/h", r["air_flow_needed"], 3600),
         ("%; closed", 1, 1), ("min to", r["time_to_flammable"], 1 / 60), ("air changes", r["air_changes"], 1),
         ("% of hydrogen", r["concentration"], 100))  # fmt: skip
    p = {"power": 3000, "starting_power": 4500, "ratio": 1.5}
    r = run("generator_set", **p)
    assert r["speed"] == pytest.approx(100 * math.pi)
    said("generator_set", p, ("rpm for", 3000, 1), ("Hz", 50, 1), ("kVA", r["apparent_power"], 1e-3),
         ("A at", r["current"], 1), ("V; ", 230, 1), ("kW steady", r["shaft_power"], 1e-3),
         ("kW at the peak", r["engine_power_needed"], 1e-3), ("rpm\\.", 2000, 1))  # fmt: skip
    p = {"energy_out": [10, "kWh"], "compression_kwh_per_kg": 5}
    r = run("hydrogen_chain", **p)
    assert r["hydrogen_mass"] * 60 * KWH == pytest.approx(r["energy_in"])
    assert r["hydrogen_volume_normal"] == pytest.approx(r["hydrogen_mass"] / 0.08994, rel=1e-3)
    said("hydrogen_chain", p, ("kWh go in", r["energy_in"], 1 / KWH), ("kWh come", 10, 1), ("%\\)", r["round_trip"], 100),
         ("kg of", r["hydrogen_mass"], 1), ("kWh\\.", 10 / 0.9, 1))  # fmt: skip


# ---------------------------------------------------------------- microturbine (D172)

# test bench Mk4 of MTT, thesis of W. Visser (TU Delft), table 18.2 and figure 18.9, corrected to ISA
MTT: dict[str, Any] = {
    "power": 2733, "pressure_ratio": 2.69, "turbine_inlet": [1334, "K"], "compressor_efficiency": 0.738,
    "turbine_efficiency": 0.67, "recuperator": 0.85, "pressure_loss": 0.04, "heat_loss": 0.264,
    "mechanical_efficiency": 0.97, "generator_efficiency": 2733 / 2983,
}  # fmt: skip


def test_microturbine_against_the_measured_one() -> None:
    """Measured: 12.28 %, 44.4 g/s, 235,487 rpm, wheel of about 34 mm; the ideal walls make the cycle optimistic."""
    r = run("microturbine", **MTT)
    assert r["electric_efficiency"] == pytest.approx(0.162, abs=0.001)
    assert 0.1228 < r["electric_efficiency"] < 1.35 * 0.1228
    assert r["air_flow"] == pytest.approx(0.0444, rel=0.2)
    assert r["rpm"] == pytest.approx(235487, rel=0.03)
    assert r["impeller_diameter"] == pytest.approx(0.034, rel=0.02)
    simple = run("microturbine", **(MTT | {"recuperator": 0}))
    assert simple["electric_efficiency"] == pytest.approx(0.0628, rel=0.2)
    assert simple["T_combustor_in"] == pytest.approx(simple["T_compressor_out"])
    assert simple["T_exhaust"] == pytest.approx(simple["T_turbine_out"])


@pytest.mark.parametrize(
    ("ratio", "hot", "compressor", "turbine"),
    [(3, 1200, 111.07, 331.43), (8, 1700, 244.35, 800.92)],
)
def test_microturbine_works_of_published_cycles(
    ratio: float, hot: float, compressor: float, turbine: float
) -> None:
    """Ideal cycles from 300 K, kJ/kg: one stage of problem 9-121 of Cengel and Boles (air tables); the Brayton example
    of the ThermoState documentation (real air), with an efficiency of 41.65 %."""
    r = run(
        "microturbine",
        power=1000, pressure_ratio=ratio, ambient=26.85, turbine_inlet=[hot, "K"], compressor_efficiency=1,
        turbine_efficiency=1, pressure_loss=0, recuperator=0, heat_loss=0, combustion_efficiency=1,
        mechanical_efficiency=1, generator_efficiency=1,
    )  # fmt: skip
    assert r["compressor_power"] / r["air_flow"] == pytest.approx(compressor * 1e3, rel=0.01)
    assert r["turbine_power"] / r["air_flow"] == pytest.approx(turbine * 1e3, rel=0.01)
    if ratio == 8:
        assert r["electric_efficiency"] == pytest.approx(0.4165, abs=0.003)


def test_microturbine_energy_balance() -> None:
    ideal = {
        "heat_loss": 0,
        "combustion_efficiency": 1,
        "mechanical_efficiency": 1,
        "generator_efficiency": 1,
    }
    r = run("microturbine", power=500, stack_temperature=15, **ideal)
    assert r["total_efficiency"] == pytest.approx(
        1, rel=1e-6
    )  # nothing is lost when all is given back
    assert r["electric_efficiency"] * r["fuel_power"] == pytest.approx(500)
    assert r["turbine_power"] - r["compressor_power"] == pytest.approx(500)
    assert r["back_work"] == pytest.approx(r["compressor_power"] / r["turbine_power"])
    real = run(
        "microturbine",
        power=500,
        stack_temperature=15,
        **(ideal | {"heat_loss": 0.2, "combustion_efficiency": 0.9}),
    )
    assert real["fuel_power"] == pytest.approx(r["fuel_power"] / 0.72)
    drag = run("microturbine", power=500, mechanical_efficiency=0.9, generator_efficiency=0.8)
    assert 0.8 * (0.9 * drag["turbine_power"] - drag["compressor_power"]) == pytest.approx(500)
    assert drag["back_work"] == pytest.approx(
        drag["compressor_power"] / drag["turbine_power"] / 0.9
    )
    assert run("microturbine", power=1000)["fuel_power"] == pytest.approx(
        2 * run("microturbine", power=500)["fuel_power"]
    )


def test_microturbine_fuels_and_wheel() -> None:
    r = run("microturbine", power=500, fuel="methane", time=7200)
    table = {x["fuel"]: x for x in r["fuels"]}
    assert table["methane"]["kg_per_h"] == pytest.approx(r["fuel_flow"] * 3600)
    assert r["fuel_mass"] == pytest.approx(r["fuel_flow"] * 7200)
    for name, lhv in (
        ("hydrogen", 119.96e6),
        ("methane", 50.0e6),
        ("propane", 46.35e6),
        ("diesel", 42.8e6),
        ("ethanol", 26.8e6),
    ):
        assert table[name]["kg_per_h"] * lhv / 3600 == pytest.approx(r["fuel_power"], rel=1e-3)
    assert table["methane"]["co2_kg_per_h"] / table["methane"]["kg_per_h"] == pytest.approx(
        44.01 / 16.04, rel=1e-3
    )
    assert table["propane"]["co2_kg_per_h"] / table["propane"]["kg_per_h"] == pytest.approx(
        3 * 44.01 / 44.1, rel=1e-3
    )
    assert table["ethanol"]["co2_kg_per_h"] / table["ethanol"]["kg_per_h"] == pytest.approx(
        2 * 44.01 / 46.07, rel=1e-3
    )
    assert table["hydrogen"]["co2_kg_per_h"] == 0
    assert r["tip_speed"] == pytest.approx(math.pi * r["impeller_diameter"] * r["rpm"] / 60)
    assert r["tip_speed"] ** 2 * 0.7 == pytest.approx(r["compressor_power"] / r["air_flow"])
    rho = 101325 * 28.9647e-3 / (R * 288.15)
    assert r["air_flow"] == pytest.approx(0.06 * rho * r["tip_speed"] * r["impeller_diameter"] ** 2)


def test_microturbine_text_warnings_refusals() -> None:
    p: dict[str, Any] = {"power": 1200, "time": 7200, "fuel": "propane"}
    r = run("microturbine", **p)
    said("microturbine", p, ("W electric", 1200, 1), ("%: ", r["electric_efficiency"], 100),
         ("kW of fuel", r["fuel_power"], 1e-3),
         ("g/h of propane", r["fuel_flow"], 3.6e6), ("g/s", r["air_flow"], 1e3), ("% of the turbine", r["back_work"], 100),
         ("kW of hot", r["heat_recovered"], 1e-3), ("% in all", r["total_efficiency"], 100),
         ("mm at", r["impeller_diameter"], 1e3),
         ("rpm", r["rpm"], 1), ("m/s", r["tip_speed"], 1), ("kg of fuel in all", r["fuel_mass"], 1))  # fmt: skip
    assert warned("microturbine", "12.3 %", power=500)
    assert warned("microturbine", "below 30 mm", power=500) and not warned(
        "microturbine", "below 30 mm", power=3000
    )
    hot = [1000, "C"]
    assert warned("microturbine", "recuperator: common", power=500, turbine_inlet=hot)
    assert warned(
        "microturbine",
        "Gas at 8[0-9.]+ C",
        power=500,
        turbine_inlet=hot,
        turbine_efficiency=0.6,
        compressor_efficiency=0.75,
    )
    assert not warned(
        "microturbine", "recuperator: common", power=500, turbine_inlet=hot, recuperator=0
    )
    assert not warned("microturbine", "recuperator: common", power=500)
    assert warned("microturbine", "special alloys", power=500, turbine_inlet=[960, "C"])
    assert not warned("microturbine", "special alloys", power=500, turbine_inlet=[940, "C"])
    weak = {"compressor_efficiency": 0.55, "turbine_efficiency": 0.6}
    # the work of each wheel is in proportion to its efficiency: found from a turbine that does run
    good = run("microturbine", power=500, turbine_efficiency=0.7, compressor_efficiency=0.7)
    turbine = good["turbine_power"] / good["air_flow"] / 1e3 * 0.6 / 0.7 * 0.95
    compressor = good["compressor_power"] / good["air_flow"] / 1e3 * 0.7 / 0.55
    text = f"gives {turbine:.0f} kJ .* takes {compressor:.0f}: .*keep itself turning"
    refused("microturbine", text, power=500, **weak)
    refused("microturbine", "above 1", power=500, pressure_ratio=1)
    refused("microturbine", "nothing to the turbine", power=500, pressure_ratio=1.05)
    refused("microturbine", "shares below 1", power=500, recuperator=1)
    refused("microturbine", "shares below 1", power=500, heat_loss=1)
    refused("microturbine", "up to 1526 C", power=500, turbine_inlet=[1600, "C"])
