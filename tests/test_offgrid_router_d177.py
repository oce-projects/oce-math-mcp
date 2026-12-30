"""Strings with tolerance, batteries, shelter, rain water (D177) and machine axes (D178)."""

from __future__ import annotations

import json
import math
import re
from typing import Any

import pytest

from tests.conftest import ROOT, call, ok

EXAMPLES = json.loads((ROOT / "tests/examples_v043.json").read_text(encoding="utf-8"))
KWH = 3.6e6


def run(op: str, **p: Any) -> dict[str, Any]:
    return ok("eng_calc", operation=op, params=p)


def refused(op: str, match: str, **p: Any) -> None:
    r = call("eng_calc", operation=op, params=p)
    assert not r["ok"] and re.search(match, r["error"]["message"]), r


def warned(op: str, match: str, **p: Any) -> bool:
    r = call("eng_calc", operation=op, params=p)
    assert r["ok"], r
    return any(re.search(match, w) for w in r["warnings"])


def mm(x: float) -> list[Any]:
    return [x, "mm"]


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples_answer(op: str) -> None:
    for params in EXAMPLES[op]:
        r = call("eng_calc", operation=op, params=params)
        assert r["ok"] and r["formula_used"] and r["formatted"], r


# ---------------------------------------------------------------- strings

M475: dict[str, Any] = {
    "Voc": 41.24,
    "Vmp": 34.8,
    "Isc": 14.35,
    "beta_voc": -0.0022,
    "beta_vmp": -0.0022,
    "module_power": 475,
}
M410: dict[str, Any] = {
    "Voc": 37.25,
    "Vmp": 31.25,
    "Isc": 13.88,
    "beta_voc": -0.00265,
    "beta_vmp": -0.00265,
    "module_power": 410,
}
ONE: dict[str, Any] = {
    "V_max": 450,
    "V_mppt_min": 120,
    "V_mppt_max": 430,
    "V_start": 160,
    "I_max": 22,
    "pv_power_max": 6000,
}
TWO: dict[str, Any] = {"V_max": 500, "V_mppt_min": 120, "V_mppt_max": 450, "V_start": 160, "I_max": 16, "mppt_count": 2,
                       "mppt_power": 4000, "strings_per_mppt": 1, "pv_power_max": 8000}  # fmt: skip


@pytest.mark.parametrize(
    ("module", "inverter", "top", "total"),
    [(M475, ONE, 9, 9), (M475, TWO, 10, 16), (M410, ONE, 10, 10), (M410, TWO, 11, 18)],
)
def test_strings_as_another_program(module: Any, inverter: Any, top: int, total: int) -> None:
    """Same data sheets and limits in a separate program of the maintainer: same modules for each inverter."""
    r = run("pv_string", **module, **inverter, T_min=-10, T_max=70)
    assert r["max_modules"] == top and r["modules_per_inverter"] == total
    assert (
        r["max_modules"] * r["Voc_worst"]
        <= inverter["V_max"]
        < (r["max_modules"] + 1) * r["Voc_worst"]
        or top == 9
    )
    assert r["power_per_inverter"] == total * module["module_power"]


def test_the_tolerance_was_missing() -> None:
    """Without it the string had 11 modules: 488 V on paper, 503 V with a module at the top of its tolerance."""
    p = {**M475, "V_max": 500, "V_mppt_min": 120, "T_min": -10}
    assert (
        run("pv_string", **p, tolerance=0)["max_modules"] == 11
        and run("pv_string", **p)["max_modules"] == 10
    )
    r = run("pv_string", **p)
    assert (
        r["Voc_worst"] == pytest.approx(41.24 * (1 + 0.0022 * 35) * 1.03)
        and 11 * r["Voc_worst"] > 500
    )
    assert warned("pv_string", "3 % assumed", **p) and not warned(
        "pv_string", "3 % assumed", **p, tolerance=0.03
    )
    assert warned("pv_string", "within 3 %", **(p | {"V_max": 460})) and not warned(
        "pv_string", "within 3 %", **p | {"V_max": 500}
    )


def test_currents_of_the_strings() -> None:
    p = {**M475, "V_max": 500, "V_mppt_min": 120, "T_min": -10, "T_max": 70}
    r = run("pv_string", **p, I_max=31)
    assert r["Isc_worst"] == pytest.approx(14.35 * 1.0225 * 1.03) and r[
        "cable_current"
    ] == pytest.approx(1.25 * 14.35)
    assert (
        r["parallel_strings"] == 2
        and run("pv_string", **p, I_max=31, strings_per_mppt=1)["parallel_strings"] == 1
    )
    assert run("pv_string", **p, I_max=30)["parallel_strings"] == 1
    assert warned("pv_string", "does not suit", **p, I_max=15) and warned(
        "pv_string", "1.25 Isc", **p, I_max=16
    )
    assert not warned("pv_string", "1.25 Isc", **p, I_max=18)
    assert run("pv_string", **p, V_start=300)["min_modules"] == math.ceil(
        300 / (41.24 * (1 - 0.0022 * 45) * 0.97)
    )
    chosen = run("pv_string", **p, I_max=31, mppt_power=5700)
    assert chosen["strings_chosen"] * chosen["modules_in_series"] == 12
    assert warned("pv_string", "passes the power", **p, mppt_power=1000)
    refused("pv_string", "0.03 for 3 %", **p, tolerance=3)


# ---------------------------------------------------------------- batteries and cables


def test_battery_bank_by_hand() -> None:
    p: dict[str, Any] = {
        "count": 6,
        "energy_each": [5, "kWh"],
        "voltage": 50,
        "V_min": 45,
        "usable_share": 0.9,
    }
    r = run("battery_bank", **p, load_power=9000, efficiency=0.9, I_recommended=80, I_max=100, charge_current=600,
            daily_use=[30, "kWh"],
            daily_sun=[20, "kWh"], I_short_circuit=2500, max_per_group=4)  # fmt: skip
    assert r["usable_energy"] == pytest.approx(27 * KWH) and r["load_current"] == pytest.approx(
        9000 / 0.9 / 45
    )
    assert r["hours_at_load"] == pytest.approx(2.7) and (
        r["least_batteries"],
        r["advised_batteries"],
    ) == (3, 3)
    assert r["charge_current"] == 480 and r["hours_to_charge"] == pytest.approx(27000 / 480 / 50)
    assert r["short_circuit_current"] == 15000 and r["groups"] == 2
    assert r["days_without_sun"] == pytest.approx(0.9) and r["days_with_sun"] == pytest.approx(2.7)
    assert (
        run("battery_bank", **p, daily_use=[10, "kWh"], daily_sun=[20, "kWh"])["days_with_sun"]
        is None
    )
    assert warned(
        "battery_bank",
        "cannot give the full power",
        **(p | {"count": 1}),
        load_power=9000,
        I_max=100,
        I_recommended=80,
    )
    assert warned(
        "battery_bank", "more than the batteries", **p, charge_current=600, I_recommended=80
    )
    refused("battery_bank", "V_min", **(p | {"V_min": 60}))


def test_dc_line_by_hand() -> None:
    p: dict[str, Any] = {"voltage": 48, "length": 3, "limit_percent": 2}
    r = run("dc_line", **p, power=4800, efficiency=0.8, conductor_temperature=20)
    assert r["current"] == pytest.approx(125) and r["section_for_drop"] == pytest.approx(
        2 * 3 * 125 * 1.724e-8 / 0.96
    )
    assert r["standard_section"] == 16 and r["fuse"] == 125
    assert r["drop"] == pytest.approx(2 * 3 * 125 * 1.724e-8 / 16e-6) and r[
        "loss"
    ] == pytest.approx(r["drop"] * 125)
    assert r["longest_length"] == pytest.approx(3 * 0.96 / r["drop"]) and r[
        "drop_percent"
    ] == pytest.approx(100 * r["drop"] / 48)
    hot = run("dc_line", **p, current=125)
    assert hot["section_for_drop"] / r["section_for_drop"] == pytest.approx(1 + 0.00393 * 70)
    assert run("dc_line", **p, current=125, parallel=5)["section_for_drop"] == pytest.approx(
        hot["section_for_drop"] / 5
    )
    assert run("dc_line", **p, current=14.35, factor=1.25)["current"] == pytest.approx(17.9375)
    # a 35 mm2 cable that carries 169 A is not protected by a fuse of 200 A: with 148 A the fuse is 160 A
    assert run("dc_line", **p, current=148.3, ampacity=169, section=[35, "mm2"])["fuse"] == 160
    bad = run("dc_line", **p, current=165, ampacity=169, section=[35, "mm2"])
    assert bad["fuse"] is None and not bad["ok"]
    huge = run("dc_line", voltage=48, length=50, limit_percent=1, current=500)
    assert huge["standard_section"] is None
    refused("dc_line", "Give power", **p)
    assert warned("dc_line", "give ampacity", **p, current=10) and not warned(
        "dc_line", "give ampacity", **p, current=10, ampacity=20
    )


# ---------------------------------------------------------------- shelter


def test_shelter_air_against_the_civil_defence_figures() -> None:
    """Swiss emergency flow, 3 m3/h each; Kearny: 3 cfm each keep the CO2 below 0.5 %."""
    swiss = run("shelter_air", people=10, volume=46, air_per_person=3)
    assert swiss["air_flow"] * 3600 == pytest.approx(30) and swiss["co2_reached"] == pytest.approx(
        0.00043 + 0.018 / 3
    )
    assert swiss["air_changes"] == pytest.approx(30 / 46) and swiss["ok"]
    kearny = run("shelter_air", people=10, volume=46, air_per_person=3 * 0.3048**3 * 60)
    assert 0.0035 < kearny["co2_reached"] < 0.005
    r = run("shelter_air", people=5, volume=40, co2_limit=0.02, oxygen_limit=0.17, air_flow=0)
    assert r["closed_time_co2"] / 3600 == pytest.approx(40 * (0.02 - 0.00043) / (5 * 0.018))
    assert r["closed_time_oxygen"] / 3600 == pytest.approx(40 * (0.2095 - 0.17) / (5 * 0.022))
    assert (
        r["closed_time"] == min(r["closed_time_co2"], r["closed_time_oxygen"])
        and "co2_reached" not in r
    )
    assert (
        r["air_needed_per_person"] == pytest.approx(0.018 / (0.02 - 0.00043))
        and r["volume_per_person"] == 8
    )
    assert run("shelter_air", people=5, volume=40, air_flow=r["air_needed"], co2_limit=0.02)[
        "co2_reached"
    ] == pytest.approx(0.02)
    assert warned("shelter_air", "Not enough air", people=5, volume=40, air_per_person=1)
    assert swiss["oxygen_reached"] == pytest.approx(0.2095 - 0.022 / 3)


def test_shelter_heat() -> None:
    p: dict[str, Any] = {
        "people": 4,
        "volume": 40,
        "equipment": 600,
        "outside": 15,
        "inside_limit": 25,
    }
    r = run("shelter_air", **p, air_flow=[100, "m3/h"], wall_loss=20)
    assert r["heat"] == 1000
    assert r["temperature_reached"] == pytest.approx(15 + 1000 / (1.2 * 1006 / 36 + 20))
    assert r["air_for_heat"] == pytest.approx((1000 / 10 - 20) / 1.2 / 1006)
    assert run("shelter_air", **p, wall_loss=500)["air_for_heat"] == 0
    assert warned("shelter_air", "no heat out", **p) and not warned(
        "shelter_air", "no heat out", **p, wall_loss=20
    )
    assert warned("shelter_air", "not cooler", **(p | {"outside": 30}))
    refused("shelter_air", "0.01 for 1 %", people=4, volume=40, co2_limit=1)
    refused("shelter_air", "0.18 for 18 %", people=4, volume=40, oxygen_limit=0.21)


def test_overpressure_there_and_back() -> None:
    r = run("overpressure_valve", flow=[150, "m3/h"], dp=50, count=2)
    assert r["speed"] == pytest.approx(0.62 * math.sqrt(100 / 1.2)) and r["area"] == pytest.approx(
        150 / 3600 / r["speed"]
    )
    assert math.pi / 4 * r["diameter_each"] ** 2 * 2 == pytest.approx(r["area"]) and r[
        "force_on_door"
    ] == pytest.approx(90)
    assert run("overpressure_valve", flow=[150, "m3/h"], area=r["area"])["dp"] == pytest.approx(50)
    refused("overpressure_valve", "Give dp", flow=1)


def test_carbon_bed() -> None:
    p: dict[str, Any] = {"flow": 0.02, "area": 0.2}
    r = run("carbon_filter", **p, depth=0.05, bulk_density=480)
    assert (
        r["mass"] == pytest.approx(4.8)
        and r["face_velocity"] == pytest.approx(0.1)
        and r["residence_time"] == pytest.approx(0.5)
    )
    assert run("carbon_filter", **p, residence_time=0.25)["depth"] == pytest.approx(0.025)
    w = run(
        "carbon_filter",
        **p,
        depth=0.05,
        bulk_density=500,
        concentration=0.002,
        capacity=0.2,
        rate_constant=100,
        breakthrough=0.01,
    )
    critical = 500 * 0.02 / 100 * math.log(99)
    assert w["critical_mass"] == pytest.approx(critical) and w["adsorbed_mass"] == pytest.approx(1)
    assert w["service_time"] == pytest.approx(0.2 / (0.02 * 0.002) * (5 - critical))
    thin = run(
        "carbon_filter", **p, depth=0.004, concentration=0.002, capacity=0.2, rate_constant=100
    )
    assert thin["service_time"] == 0
    assert warned("carbon_filter", "Less than 0.1 s", **p, depth=0.009) and not warned(
        "carbon_filter", "Less than 0.1 s", **p, depth=0.011
    )
    assert warned("carbon_filter", "certified filter", **p, depth=0.05)
    refused("carbon_filter", "Give depth", **p)
    refused(
        "carbon_filter",
        "breakthrough",
        **p,
        depth=0.05,
        concentration=0.002,
        capacity=0.2,
        rate_constant=100,
        breakthrough=1,
    )


def test_filters_in_series() -> None:
    stages = [["coarse", 40, [200, "m3/h"], 2], ["HEPA", 200, [200, "m3/h"]]]
    r = run(
        "filter_train",
        flow=[100, "m3/h"],
        stages=stages,
        duct_loss=20,
        overpressure=30,
        fan_efficiency=0.5,
        clogging=3,
    )
    assert [s["dp"] for s in r["stages"]] == pytest.approx([10, 100])
    assert r["clean_pressure"] == pytest.approx(160) and r["end_pressure"] == pytest.approx(380)
    assert r["fan_power"] == pytest.approx(380 / 36 / 0.5) and r[
        "fan_power_clean"
    ] == pytest.approx(160 / 36 / 0.5)
    assert r["air_power"] == pytest.approx(380 / 36)
    assert warned("filter_train", "By hand", flow=[400, "m3/h"], stages=stages) and not warned(
        "filter_train", "By hand", flow=[100, "m3/h"], stages=stages
    )
    refused("filter_train", "stages", flow=1, stages=[["a", 1]])
    refused("filter_train", "clogging", flow=[100, "m3/h"], stages=stages, clogging=0.5)


def test_rule_of_seven_and_ten() -> None:
    """Example of the civil defence manual V-727: 80 R/h at 3 h, 8 R/h at 21 h; 3.01 at 48 h."""
    r = run(
        "fallout_decay",
        rate=80,
        time=[3, "h"],
        at=[48, "h"],
        stay_from=[4, "h"],
        stay_to=[40, "h"],
        shelter_factor=50,
    )
    assert r["after_7_times"] == pytest.approx(8) and r["after_49_times"] == pytest.approx(0.8)
    assert r["rate_at"] == pytest.approx(3.01, abs=0.005) and r["exponent"] == pytest.approx(
        1.1833, abs=1e-4
    )
    n = 100000
    dose = sum(80 * ((4 + 36 * (k + 0.5) / n) / 3) ** -1.18329467 for k in range(n)) * 36 / n
    assert r["dose_outside"] == pytest.approx(dose, rel=1e-6) and r["dose_inside"] == pytest.approx(
        dose / 50, rel=1e-6
    )
    assert warned("fallout_decay", "nuclear power plant", rate=1, time=3600)
    refused("fallout_decay", "after stay_from", rate=1, time=3600, stay_to=1800)
    refused("fallout_decay", "how many times", rate=1, time=3600, stay_to=7200, shelter_factor=0.5)


# ---------------------------------------------------------------- water

RAIN = [60, 60, 70, 90, 110, 90, 80, 90, 110, 100, 90, 70]


def test_rain_tank_balance() -> None:
    p: dict[str, Any] = {
        "roof_area": 100,
        "monthly_rain": RAIN,
        "tank": 15,
        "runoff": 0.8,
        "first_flush": 1,
        "rainy_days": 6,
    }
    r = run("rain_tank", **p, daily_use=0.15, dry_days=30)
    want = sum((m / 6 - 1) * 6 for m in RAIN) * 100 * 0.8 / 1000
    assert r["collected"] == pytest.approx(want) and r["yearly_rain"] == sum(RAIN)
    assert r["collected"] - r["spilled"] == pytest.approx(365 * 0.15 - r["missing"], abs=15)
    assert r["roof_needed"] == pytest.approx(100 * 365 * 0.15 / want) and r[
        "autonomy_days"
    ] == pytest.approx(100)
    assert r["use_to_pass_dry_days"] == pytest.approx(15 / 30) and r["covered_share"] == 1
    big = run("rain_tank", **p, daily_use=1.0)
    assert (
        big["covered_share"] == pytest.approx(want / 365, abs=0.03)
        and big["days_without_water"] > 200
    )
    assert big["missing"] == pytest.approx(365 - big["collected"] + big["spilled"], abs=1.0)
    dry = run("rain_tank", **(p | {"monthly_rain": [0] * 12}), daily_use=0.5)
    assert dry["covered_share"] == 0 and dry["roof_needed"] is None
    drizzle = run("rain_tank", **(p | {"monthly_rain": [5] * 12}), daily_use=0.5)
    assert drizzle["collected"] == 0  # the first flush takes it all
    small = run("rain_tank", **(p | {"tank": 1}), daily_use=0.15)
    assert small["spilled"] > 0 and small["covered_share"] < 1
    refused("rain_tank", "12 values", **(p | {"monthly_rain": [1]}), daily_use=1)


def test_chlorine_and_ultraviolet() -> None:
    r = run(
        "water_disinfection",
        volume=2,
        residual=0.5,
        demand=1.5,
        product_share=0.1,
        product_density=1200,
    )
    assert r["chlorine"] == pytest.approx(0.004) and r["product_volume"] == pytest.approx(
        0.004 / 0.12 / 1000
    )
    assert r["contact_value"] == pytest.approx(15)
    # emergency advice of the CDC: 8 drops of 5-9 % bleach for a gallon, about 0.1 mL for 1 L: 5 mg/L or a little less
    drops = run(
        "water_disinfection",
        volume=[3.785, "L"],
        dose=8 * 0.05 / 3.785 * 1.08 * 0.05 * 1000,
        product_share=0.05,
    )
    assert drops["product_volume"] == pytest.approx(8 * 0.05e-6)
    assert run("water_disinfection", volume=1, dose=3)["chlorine"] == pytest.approx(0.003)
    assert warned("water_disinfection", "Above 5 mg/L", volume=1, dose=6) and warned(
        "water_disinfection", "At least 30 minutes", volume=1, contact_time=600
    )
    u = run(
        "water_disinfection",
        flow=[50, "L/min"],
        uv_nominal_flow=[38, "L/min"],
        uv_power=60,
        lamp_hours=8760,
    )
    assert (
        u["uv_units"] == 2
        and u["energy_per_day"] == pytest.approx(2.88 * KWH)
        and u["lamps_per_year"] == pytest.approx(2)
    )
    assert u["uv_load"] == pytest.approx(50 / 76)
    refused("water_disinfection", "Give volume")


def test_pressure_tank_with_boyle() -> None:
    r = run(
        "pressure_tank",
        flow=[40, "L/min"],
        p_on=[2, "bar"],
        p_off=[4, "bar"],
        starts_per_hour=12,
        volume=[200, "L"],
    )
    air = 1.8e5 + 101325  # gas law: volume of the air at the two pressures
    v_on, v_off = r["volume"] * air / (2e5 + 101325), r["volume"] * air / (4e5 + 101325)
    assert v_on - v_off == pytest.approx(r["useful_water"]) and r["useful_water"] == pytest.approx(
        2.4 / 12 / 4
    )
    # with a use of half the flow, filling and emptying take the same time
    assert 2 * r["useful_water"] / (0.02 / 60) == pytest.approx(3600 / 12)
    assert r["starts_with_volume"] == pytest.approx(12 * r["volume"] / 0.2)
    refused("pressure_tank", "above p_on", flow=1, p_on=2e5, p_off=2e5)
    refused("pressure_tank", "precharge", flow=1, p_on=2e5, p_off=3e5, precharge=3e5)


# ---------------------------------------------------------------- machine axes


def test_milling_force_by_integration() -> None:
    """Mean chip and force against a plain sum of the chip along the arc; power against kc x removal rate."""
    d, z, n, ap, ae, feed = 6.0, 2, 300.0, 2.0, 3.0, 20.0
    r = run(
        "milling_force",
        material="aluminium",
        tool_d=mm(d),
        teeth=z,
        n=[18000, "rpm"],
        feed=[1200, "mm/min"],
        depth=mm(ap),
        width=mm(ae),
    )
    fz, arc = feed / n / z, math.acos(1 - 2 * ae / d)
    k = 20000
    chip = sum(fz * math.sin(arc * (i + 0.5) / k) for i in range(k)) / k
    assert r["feed_per_tooth"] * 1e3 == pytest.approx(fz) and r[
        "chip_thickness"
    ] * 1e3 == pytest.approx(chip, rel=1e-6)
    assert r["power"] == pytest.approx(700 * chip**-0.25 * ap * ae * feed * 1e-3, rel=1e-6)
    assert r["removal_rate"] == pytest.approx(ap * ae * feed * 1e-9) and r[
        "spindle_power"
    ] == pytest.approx(r["power"] / 0.8)
    assert r["torque"] * 2 * math.pi * n == pytest.approx(r["power"]) and r[
        "cutting_speed"
    ] == pytest.approx(math.pi * 0.006 * n)
    assert (
        r["force_peak"] == pytest.approx(700 * ap * fz**0.75) and r["force_mean"] < r["force_peak"]
    )
    same = run(
        "milling_force",
        tool_d=mm(d),
        teeth=z,
        n=[18000, "rpm"],
        feed_per_tooth=r["feed_per_tooth"],
        depth=mm(ap),
        width=mm(ae),
    )
    assert same["force_mean"] == pytest.approx(r["force_mean"]) and same["feed"] == pytest.approx(
        0.02
    )
    slot = run(
        "milling_force",
        tool_d=mm(d),
        teeth=4,
        n=[18000, "rpm"],
        feed_per_tooth=mm(0.05),
        depth=mm(ap),
        width=mm(d),
    )
    assert slot["force_peak"] == pytest.approx(2 * 700 * ap * 0.05**0.75)
    q: dict[str, Any] = {
        "tool_d": mm(6),
        "teeth": 2,
        "n": [18000, "rpm"],
        "depth": mm(1),
        "width": mm(3),
    }
    assert warned("milling_force", "rubs", **q, feed_per_tooth=mm(0.005)) and warned(
        "milling_force", "runout", **q, feed_per_tooth=mm(0.02), runout=mm(0.02)
    )
    assert not warned("milling_force", "runout is", **q, feed_per_tooth=mm(0.05), runout=mm(0.02))
    refused(
        "milling_force", "at most the diameter", **(q | {"width": mm(7)}), feed_per_tooth=mm(0.02)
    )
    refused("milling_force", "Give feed", **q)


def test_gantry() -> None:
    p: dict[str, Any] = {"force": 100, "span": 0.5, "E": [70, "GPa"], "I": [50, "cm4"]}
    r = run(
        "gantry_stiffness",
        **p,
        offset=0.1,
        J=[40, "cm4"],
        rail_stiffness=[50, "N/um"],
        column_stiffness=[20, "N/um"],
        limit=mm(0.02),
    )
    bend = ok(
        "eng_calc",
        operation="beam_calc",
        params={
            "support": "simply_supported",
            "load": "point",
            "L": 0.5,
            "E": 70e9,
            "I": 50e-8,
            "F": 100,
        },
    )
    assert r["parts"]["bending"] == pytest.approx(abs(bend["f_max"]))
    twist = (100 * 0.1 / 2) * 0.25 / (70e9 / 2.6 * 40e-8)  # each half takes half of the torque
    assert r["parts"]["torsion"] == pytest.approx(twist * 0.1)
    assert r["parts"]["rails"] == pytest.approx(2e-6) and r["parts"]["columns"] == pytest.approx(
        5e-6
    )
    assert r["deflection"] == pytest.approx(sum(r["parts"].values())) and r[
        "stiffness"
    ] == pytest.approx(100 / r["deflection"])
    assert r["largest_force"] == pytest.approx(100 * 2e-5 / r["deflection"]) and r[
        "weakest"
    ] == max(r["parts"], key=lambda k: r["parts"][k])
    fixed = run("gantry_stiffness", **p, ends="fixed")
    assert fixed["parts"]["bending"] == pytest.approx(r["parts"]["bending"] / 4)
    assert warned("gantry_stiffness", "Too soft", **p, limit=mm(0.001)) and fixed["ok"]
    refused("gantry_stiffness", "torsion constant", **p, offset=0.1)


def test_carriages_are_in_equilibrium() -> None:
    f, at = (100.0, 60.0, -80.0), (0.03, -0.02, -0.1)
    p: dict[str, Any] = {
        "force_x": f[0],
        "force_y": f[1],
        "force_z": f[2],
        "point": list(at),
        "rail_spacing": 0.15,
        "carriage_spacing": 0.12,
    }
    r = run("rail_load", **p, weight=50, shock=1, C=8000, C0=12000, distance=[2, "m/min"])
    c = r["carriages"]
    up, side = [q["vertical"] for q in c], [q["side"] for q in c]
    assert sum(up) == pytest.approx(-130) and sum(side) == pytest.approx(60)
    # moments about the axes through the centre: load of the carriages = force at the point (the weight is at the centre)
    assert sum(q["y"] * q["vertical"] for q in c) == pytest.approx(at[1] * f[2] - at[2] * f[1])
    assert sum(-q["x"] * q["vertical"] for q in c) == pytest.approx(at[2] * f[0] - at[0] * f[2])
    assert sum(q["x"] * q["side"] for q in c) == pytest.approx(at[0] * f[1] - at[1] * f[0])
    worst = max(abs(u) + abs(s) for u, s in zip(up, side, strict=True))
    assert r["largest_load"] == pytest.approx(worst) and r["static_safety"] == pytest.approx(
        12000 / worst
    )
    assert r["life_km"] == pytest.approx(50 * (8000 / worst) ** 3) and r[
        "life_hours"
    ] == pytest.approx(r["life_km"] * 1000 / 120)
    assert run("rail_load", **p, weight=50)["largest_load"] == pytest.approx(1.2 * worst)
    assert warned("rail_load", "below 3", **p, C0=200)
    refused("rail_load", "point", **(p | {"point": [1, 2]}))


def test_axis_with_a_screw_and_with_a_belt() -> None:
    p: dict[str, Any] = {
        "mass": 10,
        "force": 100,
        "friction": 5,
        "speed": 0.05,
        "acceleration": 1,
        "motor_inertia": 4e-5,
    }
    r = run("axis_drive", **p, lead=mm(5), efficiency=0.9)
    turn = 0.005 / 2 / math.pi
    assert r["torque_cutting"] == pytest.approx(105 * turn / 0.9)
    assert r["torque"] == pytest.approx(115 * turn / 0.9 + 4e-5 / turn) and r[
        "motor_rpm"
    ] == pytest.approx(600)
    assert r["full_step"] == pytest.approx(0.005 / 200) and r["resolution"] == pytest.approx(
        0.005 / 3200
    )
    assert r["step_rate"] == pytest.approx(32000) and r["inertia_ratio"] == pytest.approx(
        10 * turn**2 / 4e-5
    )
    assert r["power"] == pytest.approx(r["torque"] * 20 * math.pi)
    long = run("axis_drive", **p, lead=mm(5), efficiency=0.9, screw_d=mm(16), screw_length=0.5)
    j = math.pi / 32 * 7850 * 0.016**4 * 0.5
    assert long["torque"] - r["torque"] == pytest.approx(j / turn)
    up = run("axis_drive", **p, lead=mm(5), efficiency=0.9, vertical="yes")
    assert up["torque"] - r["torque"] == pytest.approx(98.0665 * turn / 0.9)
    belt = run("axis_drive", **p, type="belt", pulley_d=mm(12.73), ratio=2)
    assert belt["motor_rpm"] == pytest.approx(0.05 / (math.pi * 0.01273) * 60 * 2) and belt[
        "full_step"
    ] == pytest.approx(math.pi * 0.01273 / 400)
    assert warned(
        "axis_drive", "falls when the power", **p, type="belt", pulley_d=mm(12), vertical=True
    )


def test_stepper_loses_torque_with_speed() -> None:
    p: dict[str, Any] = {"mass": 10, "force": 100, "acceleration": 0.5, "lead": mm(5), "holding_torque": 1.8, "motor_current": 3,
                         "inductance": 3e-3,
                         "resistance": 1, "supply_voltage": 36}  # fmt: skip
    slow, fast = run("axis_drive", **p, speed=0.01), run("axis_drive", **p, speed=0.2)
    corner = (
        (36 - 3) / (3e-3 * 3) / 50 * 30 / math.pi
    )  # volts / (L I) in electrical rad/s, 50 pole pairs
    assert slow["corner_rpm"] == pytest.approx(corner) and slow[
        "available_torque"
    ] == pytest.approx(1.26)
    assert (
        fast["available_torque"] == pytest.approx(1.26 * corner / 2400)
        and fast["margin"] < slow["margin"]
    )
    assert slow["ok"] and warned(
        "axis_drive", "lose steps", **(p | {"holding_torque": 0.2}), speed=0.2
    )
    refused("axis_drive", "supply voltage", **(p | {"supply_voltage": 2}), speed=0.1)


# ---------------------------------------------------------------- defaults, parallel cables, reductions


def test_bank_defaults_limits_and_text() -> None:
    p: dict[str, Any] = {"count": 4, "energy_each": [5, "kWh"], "voltage": 50}
    r = run("battery_bank", **p, load_power=9000, efficiency=1, I_max=100, I_recommended=50)
    assert r["energy"] == pytest.approx(20 * KWH) and r["load_current"] == pytest.approx(
        200
    )  # V_min 45 V
    assert r["enough_current"] and (r["least_batteries"], r["advised_batteries"]) == (2, 4)
    weak = run("battery_bank", **p, load_power=9000, efficiency=1, I_max=40, I_recommended=40)
    assert not weak["enough_current"] and weak["least_batteries"] == 5
    assert not warned(
        "battery_bank",
        "cannot give the full power",
        **p,
        load_power=9000,
        efficiency=1,
        I_max=60,
        I_recommended=50,
    )
    one = call("eng_calc", operation="battery_bank", params=p | {"max_per_group": 16})
    two = call("eng_calc", operation="battery_bank", params=p | {"max_per_group": 2})
    assert "groups" not in one["formatted"] and "2 groups" in two["formatted"]
    use = p | {"daily_use": [30, "kWh"]}
    said = [
        call("eng_calc", operation="battery_bank", params=use | {"daily_sun": [s, "kWh"]})[
            "formatted"
        ]
        for s in (20, 40)
    ]
    assert "1.9 days with that sun" in said[0] and "never empties" in said[1]


def test_cables_in_parallel_by_hand() -> None:
    r = run(
        "dc_line",
        voltage=48,
        length=3,
        limit_percent=2,
        current=400,
        parallel=4,
        section=[25, "mm2"],
        conductor_temperature=20,
        ampacity=110,
    )
    assert r["current_each"] == 100 and r["fuse"] == 100 and r["ok"]
    ohm = 1.724e-8 * 6 / 25e-6 / 4  # there and back, four pairs together
    assert r["drop"] == pytest.approx(400 * ohm) and r["loss"] == pytest.approx(400**2 * ohm)
    assert r["longest_length"] == pytest.approx(3 * 0.96 / r["drop"])
    assert run("dc_line", voltage=48, length=3, current=400, parallel=4)["fuse"] == 100
    assert (
        run("dc_line", voltage=48, length=3, current=400, parallel=4, ampacity=99)["fuse"] is None
    )


def test_shelter_verdict_and_openings() -> None:
    p: dict[str, Any] = {"people": 5, "volume": 40, "co2_limit": 0.01}
    good, poor = (
        run("shelter_air", **p, air_per_person=3),
        run("shelter_air", **p, air_per_person=1.5),
    )
    assert (
        good["ok"]
        and not poor["ok"]
        and good["co2_ppm"] == pytest.approx(1e6 * good["co2_reached"])
    )
    assert not warned("shelter_air", "Not enough air", **p, air_per_person=3)
    v = run("overpressure_valve", flow=0.05, dp=40, count=5)
    assert v["area_each"] * 5 == pytest.approx(v["area"])
    assert (
        run("water_disinfection", flow=[38, "L/min"], uv_nominal_flow=[38, "L/min"])["uv_units"]
        == 1
    )


def test_axis_with_a_reduction_and_other_accelerations() -> None:
    p: dict[str, Any] = {"mass": 8, "force": 50, "speed": 0.1, "acceleration": 4, "motor_inertia": 5e-5, "lead": mm(10),
                         "ratio": 2, "efficiency": 0.8, "screw_d": mm(20), "screw_length": 0.6}  # fmt: skip
    r = run("axis_drive", **p)
    per_rad = 0.010 / 2 / math.pi / 2
    j = 5e-5 + math.pi / 32 * 7850 * 0.02**4 * 0.6 / 4
    friction = 0.02 * 8 * 9.80665
    assert r["torque_cutting"] == pytest.approx((50 + friction) * per_rad / 0.8)
    assert r["torque"] == pytest.approx((50 + friction + 8 * 4) * per_rad / 0.8 + j * 4 / per_rad)
    assert r["resolution"] == pytest.approx(0.010 / 2 / 3200) and r["motor_rpm"] == pytest.approx(
        1200
    )
    assert r["inertia_ratio"] == pytest.approx(8 * per_rad**2 / j) and r["inertia_ratio"] < 10
    assert not warned("axis_drive", "more than ten times", **p)
    heavy = p | {"mass": 800, "motor_inertia": 1e-5, "screw_length": 0.01}
    assert warned("axis_drive", "more than ten times", **heavy)
    room = run("axis_drive", **p, holding_torque=2)
    assert room["margin"] == pytest.approx(1.4 / r["torque"]) and room[
        "available_torque"
    ] == pytest.approx(1.4)
    just = r["torque"] * 1.5 / 0.7
    assert (
        run("axis_drive", **p, holding_torque=1.01 * just)["ok"]
        and not run("axis_drive", **p, holding_torque=0.99 * just)["ok"]
    )
    assert warned("axis_drive", "lose steps", **p, holding_torque=0.99 * just) and not warned(
        "axis_drive", "lose steps", **p, holding_torque=1.01 * just
    )


def test_stepper_with_the_voltage_of_the_winding() -> None:
    r = run(
        "axis_drive",
        mass=1,
        speed=0.01,
        acceleration=1,
        lead=mm(5),
        holding_torque=1,
        motor_current=4,
        inductance=2e-3,
        resistance=1.5,
        supply_voltage=24,
    )
    assert r["corner_rpm"] == pytest.approx((24 - 6) / (2e-3 * 4) / 50 * 30 / math.pi)


def test_peak_of_a_shallow_cut() -> None:
    """With a width of a quarter of the tool the thickest chip is fz sin(phi), not the whole feed."""
    r = run(
        "milling_force",
        tool_d=mm(8),
        teeth=2,
        n=[12000, "rpm"],
        feed_per_tooth=mm(0.04),
        depth=mm(2),
        width=mm(2),
    )
    arc = math.acos(0.5)
    assert r["force_peak"] == pytest.approx(700 * 2 * (0.04 * math.sin(arc)) ** 0.75)


# ---------------------------------------------------------------- every limit of a string, one at a time


def by_trial(p: dict[str, Any]) -> tuple[int, int]:
    """Shortest and longest string found by trying every length, with the voltages written out again."""
    cold, hot = p["T_min"] - 25, p["T_max"] - 25
    good = []
    for n in range(1, 60):
        open_cold = n * p["Voc"] * (1 + p["beta_voc"] * cold) * (1 + p["tolerance"])
        work_cold, work_hot = (
            n * p["Vmp"] * (1 + p["beta_vmp"] * cold),
            n * p["Vmp"] * (1 + p["beta_vmp"] * hot),
        )
        start = n * p["Voc"] * (1 + p["beta_voc"] * hot) * (1 - p["tolerance"])
        if (
            open_cold <= p["V_max"]
            and work_cold <= p["V_mppt_max"]
            and work_hot >= p["V_mppt_min"]
            and start >= p.get("V_start", 0)
        ):
            good.append(n)
    return good[0], good[-1]


@pytest.mark.parametrize(
    "change",
    [
        {},
        {"V_max": 400},  # the open voltage decides
        {"V_mppt_max": 300},  # the working voltage in the cold decides
        {"V_mppt_min": 250},  # the working voltage in the heat decides
        {"V_start": 260},  # the start of the inverter decides
        {"beta_vmp": -0.006, "V_mppt_min": 170, "V_mppt_max": 380},
        {"beta_voc": -0.004, "T_min": -30, "V_max": 420},
        {"T_max": 85, "V_mppt_min": 200},
    ],
)
def test_string_limits_by_trial(change: dict[str, Any]) -> None:
    p = {"Voc": 41.0, "Vmp": 34.0, "beta_voc": -0.0025, "beta_vmp": -0.0035, "tolerance": 0.03, "T_min": -10, "T_max": 70,
         "V_max": 1000, "V_mppt_min": 120, "V_mppt_max": 800} | change  # fmt: skip
    r = run("pv_string", **p)
    assert (r["min_modules"], r["max_modules"]) == by_trial(p) and r["possible"]
    assert r["Vmp_hot"] == pytest.approx(34 * (1 + p["beta_vmp"] * (p["T_max"] - 25)))
    assert "modules in series" in call("eng_calc", operation="pv_string", params=p)["formatted"]


def test_strings_that_do_not_exist_and_exact_limits() -> None:
    p: dict[str, Any] = {
        "Voc": 40,
        "Vmp": 32,
        "beta_voc": 0,
        "beta_vmp": 0,
        "tolerance": 0,
        "V_mppt_min": 320,
        "V_max": 400,
    }
    exact = run(
        "pv_string",
        **p,
        V_mppt_max=320,
        V_start=400,
        Isc=10,
        I_max=20,
        alpha_isc=0,
        module_power=400,
        power=4000,
        inverter_power=5000,
    )
    assert (exact["min_modules"], exact["max_modules"], exact["parallel_strings"]) == (
        10,
        10,
        2,
    )  # limits just reached are allowed
    assert exact["modules"] == 10 and exact["dc_ac_ratio"] == pytest.approx(0.8)
    assert run("pv_string", **p, module_power=400, power=4100)["modules"] == 11
    none = call("eng_calc", operation="pv_string", params=p | {"V_max": 390})
    assert not none["result"]["possible"] and none["formatted"].startswith("No string fits")


def test_power_of_the_inputs_and_of_the_inverter() -> None:
    p: dict[str, Any] = {"Voc": 40, "Vmp": 32, "beta_voc": 0, "beta_vmp": 0, "tolerance": 0, "V_mppt_min": 160, "V_max": 480,
                         "Isc": 10, "I_max": 20, "alpha_isc": 0, "module_power": 400, "mppt_count": 2}  # fmt: skip
    free = call("eng_calc", operation="pv_string", params=p)
    assert (
        free["result"]["modules_per_inverter"] == 48
        and "2 string(s) of 12, 48 modules" in free["formatted"]
    )
    whole = run("pv_string", **p, pv_power_max=8000)  # ten modules for each of the two inputs
    assert whole["modules_per_inverter"] == 20 and whole["power_per_inverter"] == 8000
    assert run("pv_string", **p, pv_power_max=7999)["modules_per_inverter"] == 18
    assert run("pv_string", **p, mppt_power=4400)["modules_per_inverter"] == 22
    assert (
        run("pv_string", **p, pv_power_max=8000)["strings_chosen"] == 1
    )  # one long string before two short ones
