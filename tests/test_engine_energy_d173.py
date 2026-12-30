"""Energy for a house (D173) and parts of a piston engine (D174)."""

from __future__ import annotations

import json
import math
import re
from typing import Any

import pytest

from tests.conftest import ROOT, call, ok

EXAMPLES = json.loads((ROOT / "tests/examples_v041.json").read_text(encoding="utf-8"))
KWH, BAR = 3.6e6, 1e5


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


# ---------------------------------------------------------------- energy for a house


def test_fuel_generator_forward_and_back() -> None:
    a = run(
        "fuel_generator",
        power=500,
        efficiency=0.2,
        fuel="methane",
        heat_share=0.6,
        stock=10,
        time=[2, "h"],
        fuel_price=1.5,
    )
    assert a["fuel_power"] == pytest.approx(2500) and a["heat"] == pytest.approx(1500)
    assert a["kg_per_kwh"] == pytest.approx(3.6 / 0.2 / 50.01, rel=1e-3)
    assert a["duration"] == pytest.approx(10 / a["consumption"])
    assert a["fuel_mass"] == pytest.approx(a["kg_per_kwh"]) and a["energy"] == pytest.approx(KWH)
    assert a["cost_per_kwh"] == pytest.approx(1.5 * a["kg_per_kwh"])
    b = run("fuel_generator", power=500, consumption=a["consumption"], fuel="methane")
    assert b["efficiency"] == pytest.approx(0.2)
    # model turbine of 6 kW that burns 260 ml of kerosene a minute
    c = run("fuel_generator", power=6000, fuel="kerosene", volume_consumption=[260, "mL/min"])
    assert c["efficiency"] == pytest.approx(0.0403, abs=2e-4)
    assert c["kg_per_h"] == pytest.approx(0.26 * 0.8 * 60)


def test_a_claim_above_the_energy_of_the_fuel_is_refused() -> None:
    refused(
        "fuel_generator",
        "More energy out than in",
        power=3500,
        fuel="hydrogen",
        consumption=[10, "g/h"],
    )
    refused("fuel_generator", "Give one of", power=500)
    refused("fuel_generator", "Give one of", power=500, efficiency=0.2, consumption=1e-5)
    refused("fuel_generator", "density of propane", power=500, volume_consumption=[1, "L/h"])
    refused("fuel_generator", "at most 1", power=500, efficiency=0.5, heat_share=0.6)
    assert warned("fuel_generator", "carbon monoxide", power=500, efficiency=0.2)
    assert not warned(
        "fuel_generator", "carbon monoxide", power=500, efficiency=0.2, fuel="hydrogen"
    )


def test_no_loop_keeps_itself_going() -> None:
    r = run(
        "energy_loop",
        stages=[["generator", 0.2], ["battery", 0.9], ["cell", 0.6]],
        energy=[1, "kWh"],
    )
    assert r["returned_share"] == pytest.approx(0.108) and not r["self_sustaining"]
    assert r["energy_returned"] + r["energy_missing"] == pytest.approx(KWH)
    assert r["weakest_stage"] == "generator" and r["turns_to_one_percent"] == 3
    assert r["stages"][1]["left"] == pytest.approx(0.18)
    ideal = run("energy_loop", stages=[["perfect", 1]])
    assert ideal["energy_missing"] == 0 and not ideal["self_sustaining"]
    refused("energy_loop", "above 1", stages=[["magic", 1.2]])
    refused("energy_loop", "stages", stages=[])


def test_hydrogen_source() -> None:
    m, w = run("hydrogen_source", source="methane"), run("hydrogen_source")
    assert w["least_energy"] / KWH == pytest.approx(39.39, abs=0.01)
    assert m["least_energy"] / KWH == pytest.approx(5.16, abs=0.01)  # 37.4 kJ/mol
    assert m["times_less_than_water"] == pytest.approx(7.64, abs=0.01)
    assert w["feed_mass"] == pytest.approx(8.937, abs=0.002) and m["feed_mass"] == pytest.approx(
        3.979, abs=0.002
    )
    assert w["net_electricity"] < 0 and w["electricity_from_feed"] == 0
    assert (
        m["electricity_from_feed"] > m["electricity_from_hydrogen"]
    )  # better to burn the methane whole
    two = run("hydrogen_source", mass=2, kwh_per_kg=55, generator_efficiency=0.4)
    assert two["net_electricity"] / KWH == pytest.approx(2 * (33.32 * 0.4 - 55), rel=1e-3)
    refused("hydrogen_source", "at least 39.39", kwh_per_kg=30)
    assert warned("hydrogen_source", "never at home", source="hydrogen_sulfide")


def test_cogeneration_by_hand() -> None:
    p: dict[str, Any] = {"power": 1000, "electric_efficiency": 0.25, "heat_efficiency": 0.6, "hours": 1000,
                         "gas_price": 0.1, "electricity_price": 0.3, "boiler_efficiency": 1}  # fmt: skip
    r = run("cogeneration", **p, maintenance=50, cost=1100)
    assert (r["gas"], r["heat"]) == pytest.approx((4000, 2400))
    assert r["yearly_saving"] == pytest.approx(300 + 240 - 400 - 50)
    assert r["electricity_cost"] == pytest.approx((400 + 50 - 240) / 1000)
    assert r["payback_years"] == pytest.approx(1100 / 90)
    assert run("cogeneration", **(p | {"gas_price": r["highest_gas_price"]}), maintenance=50)[
        "yearly_saving"
    ] == pytest.approx(0, abs=1e-6)
    s = run("cogeneration", **p, used_electricity=0.5, sell_price=0.1, used_heat=0)
    assert s["yearly_saving"] == pytest.approx(150 + 50 - 400)
    assert warned("cogeneration", "true in winter", **p) and not warned(
        "cogeneration", "true in winter", **p, used_heat=0.5
    )
    refused("cogeneration", "up to 1.1", **(p | {"heat_efficiency": 0.9}))
    refused("cogeneration", "8784", **(p | {"hours": 9000}))


def test_energy_cost_by_hand() -> None:
    o = {"name": "a", "cost": 1000, "energy": 500, "life": 2, "upkeep": 10, "fuel_cost": 5, "incentive": 0.5, "used_share": 0.6,
         "sell_price": 0.1, "yearly_loss": 0.1}  # fmt: skip
    r = run("energy_cost", options=[o], rate=0.05, electricity_price=0.8)["options"][0]
    d1, d2 = 1 / 1.05, 1 / 1.05**2
    assert r["net_cost"] == pytest.approx(500)
    assert r["cost_per_kwh"] == pytest.approx((500 + 15 * (d1 + d2)) / (500 * d1 + 450 * d2))
    gain = 0.6 * 0.8 + 0.4 * 0.1
    y1, y2 = 500 * gain - 15, 450 * gain - 15
    assert r["first_year_gain"] == pytest.approx(y1)
    assert r["net_present_value"] == pytest.approx(y1 * d1 + y2 * d2 - 500)
    assert r["payback_years"] is None
    long = run("energy_cost", options=[o | {"life": 10}], rate=0, electricity_price=0.8)["options"][
        0
    ]
    assert long["payback_years"] == pytest.approx(2 + (500 - y1 - y2) / (405 * gain - 15))
    two = run("energy_cost", options=[o, {"name": "b", "energy": 100, "cost": 1, "life": 5}])
    assert two["best"] == "b"
    refused("energy_cost", "unknown key", options=[o | {"price": 3}])
    refused("energy_cost", "whole years", options=[o | {"life": 2.5}])
    refused("energy_cost", "shares", options=[o | {"used_share": 40}])
    refused("energy_cost", "options", options=[])


def test_water_biogas_and_heat() -> None:
    h = run("micro_hydro", Q=[10, "L/s"], H=10, efficiency=0.5, head_loss=0.2, hours=1000)
    assert h["power"] == pytest.approx(998 * 9.80665 * 0.01 * 8 * 0.5) and h[
        "net_head"
    ] == pytest.approx(8)
    assert h["energy_year"] == pytest.approx(h["power"]) and "crossflow" in h["turbine"]
    assert [
        run("micro_hydro", Q=0.01, H=x)["turbine"].split(",")[0].split()[0] for x in (2, 30, 80)
    ] == ["propeller", "Turgo", "Pelton"]
    refused("micro_hydro", "is a river", Q=150, H=2)
    b = run(
        "biogas",
        feed=[["waste", 10, 0.2, 0.4], ["fat", 1, 0.9, 1.0]],
        generator_efficiency=0.3,
        heat_share=0.4,
        retention_days=30,
        dilution=2,
    )
    assert b["methane_per_day"] == pytest.approx(1.7)
    assert b["gas_energy_per_day"] == pytest.approx(1.7 * 9.957, rel=1e-3)
    assert b["mean_power"] == pytest.approx(b["electricity_per_day"] / 24 * 1000)
    assert b["electricity_per_day"] / b["heat_per_day"] == pytest.approx(0.75)
    assert b["digester_volume"] == pytest.approx(11 / 1000 * 3 * 30)
    refused("biogas", "0.2 to 0.5", feed=[["x", 1, 0.5, 40]])
    e = run(
        "heat_to_power", heat=1000, hot=[600, "K"], cold=[300, "K"], share_of_carnot=0.5, hours=10
    )
    assert (e["carnot"], e["power"], e["heat_left"], e["energy"]) == pytest.approx(
        (0.5, 250, 750, 2.5)
    )
    refused("heat_to_power", "above cold", heat=1000, hot=20, cold=30)
    assert warned(
        "heat_to_power", "assumed for thermoelectric", type="thermoelectric", heat=1000, hot=150
    )


def test_year_balance() -> None:
    sun = [10, 20, 30, 40, 50, 60, 60, 50, 40, 30, 20, 10]
    r = run(
        "year_balance",
        sources={"sun": sun, "water": 5},
        consumption=35,
        electricity_price=0.5,
        fuel_kwh_per_kg=10,
        backup_efficiency=0.2,
    )
    lack = [max(35 - s - 5, 0) for s in sun]
    assert (
        r["missing"] == sum(lack) and r["worst_month"] == "Jan" and r["worst_month_missing"] == 20
    )
    assert r["surplus"] == sum(max(s + 5 - 35, 0) for s in sun) and r["produced"] == sum(sun) + 60
    assert r["covered_share"] == pytest.approx(1 - sum(lack) / 420)
    assert r["cost_of_missing"] == pytest.approx(sum(lack) / 2) and r[
        "backup_fuel"
    ] == pytest.approx(sum(lack) / 2)
    assert run("year_balance", sources={"a": 50}, consumption=35)["worst_month"] is None
    refused("year_balance", "12 values", sources={"a": [1, 2]}, consumption=3)
    refused("year_balance", "consumption", sources={"a": 1})


def test_microturbine_from_a_wheel_that_exists() -> None:
    a = run(
        "microturbine", impeller_diameter=mm(60), pressure_ratio=2, recuperator=0, fuel="propane"
    )
    b = run("microturbine", power=a["power"], pressure_ratio=2, recuperator=0, fuel="propane")
    assert b["impeller_diameter"] == pytest.approx(0.06) and b["fuel_flow"] == pytest.approx(
        a["fuel_flow"]
    )
    refused("microturbine", "Give power", pressure_ratio=2)
    refused("microturbine", "Give power", power=500, impeller_diameter=mm(60))


# ---------------------------------------------------------------- engine: worked examples of Khurmi and Gupta, chapter 32


def test_cylinder_head_example_32_1() -> None:
    r = run("cylinder_head", bore=mm(115), p=[3.15, "MPa"], studs=6)
    assert r["head_thickness"] == pytest.approx(0.00996, abs=2e-5)
    assert r["stud_diameter"] == pytest.approx(0.0123, abs=5e-5) and r[
        "gas_force"
    ] == pytest.approx(32702, rel=1e-3)
    assert r["wall_thickness"] == pytest.approx(3.15 * 0.115 / 80 + 0.0015)
    assert r["bolt_circle"] == pytest.approx(0.115 + 3 * r["stud_diameter"])
    assert r["pitch"] == pytest.approx(math.pi * r["bolt_circle"] / 6) and r["pitch_ok"]
    assert r["preload_each"] == pytest.approx(1.5 * r["gas_force"] / 6)
    assert warned("cylinder_head", "far apart", bore=mm(115), p=[3.15, "MPa"], studs=3)
    refused("cylinder_head", "not smaller", bore=mm(115), p=3e6, gasket_d=mm(100))


def test_piston_example_32_2() -> None:
    r = run(
        "piston_design", bore=mm(100), p=[5, "MPa"], material="cast_iron", heat=860, force_ratio=0.1
    )
    assert r["crown_strength"] == pytest.approx(0.0157, abs=5e-5) and r[
        "crown_heat"
    ] == pytest.approx(0.0067, abs=5e-5)
    assert r["side_force"] == pytest.approx(3928, rel=1e-3) and r["skirt_length"] == pytest.approx(
        0.0873, abs=5e-5
    )
    assert r["crown_thickness"] == r["crown_strength"]
    ring = run("piston_rings", bore=mm(100), rings=4)
    assert ring["radial_thickness"] == pytest.approx(0.0034, abs=3e-5) and ring[
        "axial_thickness_min"
    ] == pytest.approx(0.0025)
    assert 0.0002 <= ring["cold_gap"] <= 0.0004  # 0.002 D to 0.004 D
    pin = run("piston_pin", bore=mm(100), p=[5, "MPa"])
    assert pin["d"] == pytest.approx(0.0349, abs=5e-5) and pin["d_i"] == pytest.approx(
        0.6 * pin["d"]
    )
    made = run("piston_pin", bore=mm(100), p=[5, "MPa"], d=mm(35), d_i=mm(21))
    assert made["bending_stress"] / 1e6 == pytest.approx(134, abs=0.5) and made["ok"]


def test_connecting_rod_example_32_3() -> None:
    p: dict[str, Any] = {"bore": mm(100), "p": [3.15, "MPa"], "stroke": mm(190), "rod": mm(380), "n": [1800, "rpm"],
                         "reciprocating_mass": 2.25, "rho": 8000}  # fmt: skip
    r = run("connecting_rod", **p, safety=6)
    assert r["t"] == pytest.approx(0.0069, abs=2e-5) and r["buckling_safety"] == pytest.approx(6)
    assert r["inertia_force"] == pytest.approx(9490, rel=1e-3)
    assert r["bolt_core_diameter"] == pytest.approx(0.01003, abs=1e-5) and r[
        "bolt_diameter"
    ] == pytest.approx(0.01194, abs=2e-5)
    # The book gives 10.7 MPa of whip: it multiplies by the length twice (0.38 m), so the right value is 10.7 / 0.38.
    assert run("connecting_rod", **p, t=mm(7))["whip_stress"] / 1e6 == pytest.approx(
        10.7 / 0.38, rel=0.005
    )


def test_crankshaft_example_32_4() -> None:
    p: dict[str, Any] = {
        "bore": mm(400),
        "p": [2.5, "MPa"],
        "stroke": mm(600),
        "rod": mm(1500),
        "p_torque": [1, "MPa"],
        "angle_deg": 35,
    }
    r = run("crankshaft", **p)
    assert r["pin_d_top"] == pytest.approx(0.20435, abs=2e-4) and r[
        "pin_d_torque"
    ] == pytest.approx(0.149, abs=2e-4)
    assert r["tangential_force"] == pytest.approx(84e3, rel=2e-3) and r[
        "radial_force"
    ] == pytest.approx(94.6e3, rel=2e-3)
    made = run(
        "crankshaft",
        **p,
        pin_d=mm(205),
        pin_length=mm(155),
        web_t=mm(140),
        web_w=mm(245),
        shear_stress=[42, "MPa"],
    )
    assert made["web_stress"] / 1e6 == pytest.approx(54.18, abs=0.1) and made[
        "journal_d"
    ] == pytest.approx(0.1535, abs=2e-4)
    assert made["torque"] == pytest.approx(25200, rel=2e-3) and made["ok"]
    assert made["overlap"] == pytest.approx((0.205 + made["journal_d"]) / 2 - 0.3)
    thin = run("crankshaft", **p, journal_d=mm(100))
    assert not thin["ok"] and warned("crankshaft", "above the allowed", **p, journal_d=mm(100))
    fly = run("crankshaft", **p, flywheel_moment=60000)
    assert fly["journal_moment"] == pytest.approx(math.hypot(60000, fly["torque"]))
    refused("crankshaft", "do not fit", **p, span=mm(300))


# ---------------------------------------------------------------- engine: two strokes


def test_ports_follow_the_crank() -> None:
    b, s, rod = 54.0, 54.5, 105.0
    p: dict[str, Any] = {
        "bore": mm(b),
        "stroke": mm(s),
        "rod": mm(rod),
        "n": [9000, "rpm"],
        "exhaust_deg": 180,
        "transfer_deg": 126,
        "intake_deg": 150,
    }
    r = run("two_stroke_ports", **p, chamber_volume=[10, "cm3"])

    def down(deg: float) -> float:  # law of cosines, another way than the code
        a, q = math.radians(deg), s / 2
        return q + rod - (q * math.cos(a) + math.sqrt(rod**2 - q**2 + (q * math.cos(a)) ** 2))

    ex, tr, inl = (r["ports"][k] for k in ("exhaust", "transfer", "intake"))
    assert ex["height"] * 1e3 == pytest.approx(s - down(90)) and tr[
        "height"
    ] * 1e3 == pytest.approx(s - down(117))
    assert inl["height"] * 1e3 == pytest.approx(down(75))
    assert (
        ex["opens_after_top_deg"] == 90
        and inl["opens_after_top_deg"] == 285
        and r["blowdown_deg"] == 27
    )
    vd = math.pi / 4 * b * b * s / 1e3
    assert r["compression_ratio"] == pytest.approx((vd + 10) / 10)
    assert r["trapped_compression"] == pytest.approx((vd * down(90) / s + 10) / 10)
    back = run("two_stroke_ports", bore=mm(b), stroke=mm(s), rod=mm(rod), n=[9000, "rpm"], exhaust_height=ex["height"],
               transfer_height=tr["height"], intake_height=inl["height"])["ports"]  # fmt: skip
    assert [back[k]["duration_deg"] for k in ("exhaust", "transfer", "intake")] == pytest.approx(
        [180, 126, 150]
    )
    wide = run(
        "two_stroke_ports",
        **p,
        exhaust_width=ex["width_needed"],
        transfer_width=tr["width_needed"],
        intake_width=inl["width_needed"],
    )["ports"]
    assert [wide[k]["time_area"] for k in ("exhaust", "transfer", "intake")] == pytest.approx(
        [0.000145, 0.00009, 0.00015]
    )
    assert all(wide[k]["ok"] for k in wide)


def test_time_area_example_of_jennings() -> None:
    """170 deg at 7000 rpm, mean area 8 cm2, 250 cm3: 0.00013 s cm2/cm3 (he rounds 0.00405 s to 0.004)."""
    s, rod = 64.0, 125.0
    bore = math.sqrt(250e3 / s * 4 / math.pi)
    p: dict[str, Any] = {
        "bore": mm(bore),
        "stroke": mm(s),
        "rod": mm(rod),
        "n": [7000, "rpm"],
        "exhaust_deg": 170,
    }
    one = run("two_stroke_ports", **p, exhaust_width=mm(10))["ports"]["exhaust"]
    area = one["time_area"] * 250 / one["open_time"]
    r = run("two_stroke_ports", **p, exhaust_width=mm(10 * 8 / area))["ports"]["exhaust"]
    assert r["open_time"] == pytest.approx(170 / 42000) and r["time_area"] == pytest.approx(
        0.00013, abs=2e-6
    )
    assert not r["ok"] and r["time_area"] < r["target"][0]
    assert 8 / (r["width"] * r["height"] * 1e4) == pytest.approx(
        0.70, abs=0.05
    )  # "about 70-percent" of the window is open


def test_ports_warnings_and_refusals() -> None:
    p: dict[str, Any] = {"bore": mm(54), "stroke": mm(54.5), "n": [9000, "rpm"]}
    assert warned("two_stroke_ports", "above 62 %", **p, exhaust_width=mm(37)) and not warned(
        "two_stroke_ports", "above 62 %", **p, exhaust_width=mm(33)
    )
    assert warned("two_stroke_ports", "before the exhaust", **p, exhaust_deg=120) and warned(
        "two_stroke_ports", "Short blowdown", **p, exhaust_deg=160
    )
    assert "intake" not in run("two_stroke_ports", **p, intake_type="reed")["ports"]
    refused(
        "two_stroke_ports", "intake_height belongs", **p, intake_type="reed", intake_height=mm(20)
    )
    refused("two_stroke_ports", "not both", **p, exhaust_deg=180, exhaust_height=mm(20))
    refused("two_stroke_ports", "below the stroke", **p, exhaust_height=mm(60))
    refused("two_stroke_ports", "whole angle", **p, exhaust_deg=10)
    refused("two_stroke_ports", "half the stroke", **p, rod=mm(20))
    refused("two_stroke_ports", "mm", bore=54, stroke=mm(54), n=[9000, "rpm"])


def test_expansion_chamber_of_jennings() -> None:
    r = run("expansion_chamber", exhaust_deg=180, n=[7000, "rpm"], inlet_diameter=[1.5, "in"])
    inch = 0.0254
    assert r["tuned_length"] / inch == pytest.approx(43.7, abs=0.05) and r[
        "belly_diameter"
    ] / inch == pytest.approx(3.75)
    assert r["diffuser_length"] / inch == pytest.approx((3.75 - 1.5) / 2 * 14.3007, rel=1e-4)
    assert r["baffle_length"] / inch == pytest.approx((3.75 - 0.9) / 2 * 7.11537, rel=1e-4)
    assert r["length_to_baffle"] / inch == pytest.approx(43.714 - 3.75 / 4 * 7.11537, rel=1e-4)
    assert r["header_length"] + r["diffuser_length"] + r["belly_length"] == pytest.approx(
        r["length_to_baffle"]
    )
    assert r["stinger_length"] == pytest.approx(12 * r["stinger_diameter"])
    q = run("expansion_chamber", exhaust_deg=180, n=[7000, "rpm"], port_area=[10, "cm2"])
    assert math.pi / 4 * q["inlet_diameter"] ** 2 == pytest.approx(1.125e-3)
    assert warned(
        "expansion_chamber",
        "longer than the tuned",
        exhaust_deg=190,
        n=[14000, "rpm"],
        inlet_diameter=mm(45),
    )
    refused("expansion_chamber", "Give inlet_diameter", exhaust_deg=180, n=[7000, "rpm"])
    refused(
        "expansion_chamber",
        "whole angle",
        exhaust_deg=90 - 1,
        n=[7000, "rpm"],
        inlet_diameter=mm(38),
    )


def test_crankcase() -> None:
    p: dict[str, Any] = {"bore": mm(54), "stroke": mm(54.5), "n": [9000, "rpm"]}
    r = run(
        "crankcase_pump",
        **p,
        ratio=1.4,
        delivery_ratio=0.8,
        transfer_deg=120,
        transfer_area=[10, "cm2"],
    )
    vd = math.pi / 4 * 0.054**2 * 0.0545
    assert r["volume_piston_up"] / r["volume_piston_down"] == pytest.approx(1.4)
    assert r["volume_piston_up"] - r["volume_piston_down"] == pytest.approx(vd)
    assert run("crankcase_pump", **p, volume=r["volume_piston_up"])["ratio"] == pytest.approx(1.4)
    assert r["air_flow"] == pytest.approx(vd * 0.8 * 150) and r["reed_area"] == pytest.approx(
        r["air_flow"] * 2 / 60
    )
    assert r["transfer_velocity"] == pytest.approx(vd * 0.8 / (1 / 3 / 150) / 1e-3)
    assert r["peak_pressure"] == pytest.approx(101325 * 1.4**1.35)
    assert warned("crankcase_pump", "Usual primary", **p, ratio=1.8) and not warned(
        "crankcase_pump", "Usual primary", **p, ratio=1.4
    )
    refused("crankcase_pump", "above 1", **p, ratio=1)
    refused("crankcase_pump", "larger than the displacement", **p, volume=[100, "cm3"])
    refused("crankcase_pump", "Give volume", **p)


# ---------------------------------------------------------------- engine: other checks


def test_piston_play_and_pin_limits() -> None:
    r = run(
        "piston_design",
        bore=mm(54),
        p=[60, "bar"],
        T_piston=220,
        T_cylinder=120,
        running_clearance=mm(0.02),
    )
    assert r["cold_diameter"] * (1 + 21e-6 * 200) == pytest.approx(0.054 * (1 + 11e-6 * 100) - 2e-5)
    assert r["cold_clearance"] == pytest.approx(0.054 - r["cold_diameter"])
    lean = run("piston_design", bore=mm(54), p=[60, "bar"], stroke=mm(54.5), rod=mm(105))
    assert lean["side_force"] / lean["gas_force"] == pytest.approx(
        0.4 * math.tan(math.asin(27.25 / 105))
    )
    pin = run("piston_pin", force=10000, d=mm(12), d_i=mm(6), length=mm(40), small_end=mm(18))
    assert pin["bending_stress"] == pytest.approx(
        10000 * 0.04 / 8 / (math.pi / 32 * (12**4 - 6**4) / 12 * 1e-9)
    )
    assert pin["shear_stress"] == pytest.approx(5000 / (math.pi / 4 * (144 - 36) * 1e-6))
    assert pin["bearing_pressure"] == pytest.approx(10000 / (0.012 * 0.018)) and not pin["ok"]
    assert pin["mass"] == pytest.approx(7850 * math.pi / 4 * 108e-6 * 0.04)
    strong = run(
        "piston_pin", force=10000, length=mm(40), stress=[80, "MPa"], bearing_pressure=[90, "MPa"]
    )
    assert strong["bending_stress"] == pytest.approx(
        80e6
    )  # here the bending decides, not the pressure
    refused("piston_pin", "not both", force=1, p=1e5, bore=mm(54))
    refused("piston_pin", "shorter than the pin", force=100, length=mm(40), small_end=mm(50))
    refused("piston_pin", "smaller than d", force=100, length=mm(40), d=mm(12), d_i=mm(12))


def test_small_engine_rings_and_bolts() -> None:
    r = run("piston_rings", bore=mm(54), rings=1)
    assert r["axial_thickness_min"] == r["radial_thickness"]
    assert run("piston_rings", bore=mm(54), rings=20)["axial_thickness_min"] == pytest.approx(
        0.7 * r["radial_thickness"]
    )
    p: dict[str, Any] = {"stroke": mm(55), "rod": mm(95), "reciprocating_mass": 0.3, "force": 23000}
    assert warned("connecting_rod", "at least M6", **p, n=[3600, "rpm"]) and not warned(
        "connecting_rod", "at least M6", **p, n=[12000, "rpm"]
    )
    assert not warned("connecting_rod", "at least M6", **p, n=[3600, "rpm"], bolts=0)


def test_rod_fatigue_with_a_given_section() -> None:
    p: dict[str, Any] = {
        "force": 14000,
        "stroke": mm(54.5),
        "rod": mm(105),
        "n": [9000, "rpm"],
        "reciprocating_mass": 0.18,
    }
    r = run("connecting_rod", **p, area=[100, "mm2"], I=[1500, "mm4"], yield_stress=[600, "MPa"], ultimate_stress=[900, "MPa"],
            fatigue_limit=[400, "MPa"], bolts=0)  # fmt: skip
    push, pull = 140.0, r["inertia_force"] / 100
    assert r["fatigue_safety"] == pytest.approx(
        1 / (1.5 * (push + pull) / 2 / 400 + max(pull - push, 0) / 2 / 900)
    )
    assert r["buckling_load"] == pytest.approx(600 * 100 / (1 + 105**2 / 15 / 7500))
    assert "bolt_diameter" not in r and "t" not in r
    fast = p | {"n": [20000, "rpm"]}
    assert warned(
        "connecting_rod", "Fatigue safety below", **fast, area=[60, "mm2"], I=[900, "mm4"]
    )
    assert warned("connecting_rod", "Buckling safety", **p, area=[20, "mm2"], I=[50, "mm4"])
    refused(
        "connecting_rod", "rod", force=1000, stroke=mm(50), n=[9000, "rpm"], reciprocating_mass=0.1
    )


def test_flywheel() -> None:
    w = 100 * math.pi
    r = run("flywheel_size", energy_swing=386, fluctuation=0.02, n=[3000, "rpm"], D=0.3)
    assert r["inertia"] == pytest.approx(386 / 0.02 / w**2) and r["inertia"] == pytest.approx(
        r["mass"] * 0.15**2 / 2
    )
    assert r["stress"] == pytest.approx(3.3 / 8 * 7850 * w**2 * 0.15**2)
    assert run("flywheel_size", inertia=0.1, n=[r["highest_rpm"], "rpm"], D=0.3)[
        "stress"
    ] == pytest.approx(80e6)
    ring = run("flywheel_size", inertia=0.1, n=[3000, "rpm"], D=0.3, D_i=0.2)
    assert ring["mass"] * (0.15**2 + 0.1**2) / 2 == pytest.approx(0.1)
    assert ring["stress"] == pytest.approx(3.3 / 4 * 7850 * w**2 * (0.15**2 + 0.7 / 3.3 * 0.1**2))
    assert ring["energy"] == pytest.approx(0.05 * w**2) and ring["rim_speed"] == pytest.approx(
        w * 0.15
    )
    assert warned("flywheel_size", "can burst", inertia=0.1, n=[12000, "rpm"], D=0.3)
    assert warned("flywheel_size", "Less inertia", inertia=0.1, n=[3000, "rpm"], D=0.3, width=mm(5))
    refused("flywheel_size", "Give inertia", n=[3000, "rpm"], D=0.3)
    refused("flywheel_size", "smaller than D", inertia=1, n=[3000, "rpm"], D=0.3, D_i=0.3)


def test_cooling() -> None:
    w = run("engine_cooling", power=5000, efficiency=0.25, heat_share=0.3)
    assert w["heat"] == pytest.approx(6000) and w["coolant_flow"] == pytest.approx(6000 / 3800 / 8)
    assert w["radiator_area"] == pytest.approx(2) and w["coolant_volume_flow"] == pytest.approx(
        w["coolant_flow"] / 1030
    )
    a = run("engine_cooling", power=5000, efficiency=0.25, heat_share=0.3, type="air", air_speed=10)
    assert a["h"] == pytest.approx(6.47 * 10**0.78) and a["fin_area"] == pytest.approx(
        6000 / (a["h"] * 0.7 * 150)
    )
    slow = run("engine_cooling", power=5000, type="air", air_speed=2)
    assert slow["h"] == pytest.approx(13.3)
    assert run("engine_cooling", power=5000, type="air", h=50)["h"] == 50
    refused("engine_cooling", "at most 1", power=1, efficiency=0.5, heat_share=0.6)
    refused("engine_cooling", "above T_air", power=1, type="air", T_wall=20)


def test_defaults_and_other_numbers_of_the_engine() -> None:
    ch = run("expansion_chamber", exhaust_deg=180, n=[7000, "rpm"], inlet_diameter=mm(38))
    assert ch["header_length"] == pytest.approx(8 * 0.038)
    a = run("two_stroke_ports", bore=mm(54), stroke=mm(50), n=[9000, "rpm"])["ports"]["exhaust"][
        "height"
    ]
    b = run("two_stroke_ports", bore=mm(54), stroke=mm(50), rod=mm(95), n=[9000, "rpm"])["ports"][
        "exhaust"
    ]["height"]
    assert a == pytest.approx(b)
    p = {"bore": mm(80), "p": [60, "bar"]}
    assert run("piston_design", **p)["cold_clearance"] == pytest.approx(
        run("piston_design", **p, running_clearance=mm(0.024))["cold_clearance"]
    )
    ring = run("piston_rings", bore=mm(100))
    assert ring["groove_depth"] == pytest.approx(ring["radial_thickness"] + 0.0004)
    assert ring["cold_gap"] == pytest.approx(0.0005 * 0.1 + math.pi * 0.1 * 11e-6 * 80)


def test_rod_fatigue_when_the_inertia_wins() -> None:
    p: dict[str, Any] = {"force": 5000, "stroke": mm(54.5), "rod": mm(105), "n": [12000, "rpm"], "reciprocating_mass": 0.3,
                         "area": [100, "mm2"], "I": [1500, "mm4"], "yield_stress": [500, "MPa"]}  # fmt: skip
    r = run("connecting_rod", **p)
    push, pull = 50.0, r["inertia_force"] / 100
    assert pull > push  # ultimate 1.6 x 500, fatigue limit 0.4 x 800
    assert r["fatigue_safety"] == pytest.approx(
        1 / (1.5 * (push + pull) / 2 / 320 + (pull - push) / 2 / 800)
    )


def test_crank_stresses_and_webs_by_hand() -> None:
    r = run(
        "crankshaft",
        bore=mm(54),
        p=[60, "bar"],
        stroke=mm(54.5),
        rod=mm(105),
        span=mm(120),
        pin_d=mm(30),
        pin_length=mm(20),
    )
    assert r["web_t"] == pytest.approx(0.65 * 0.03 + 0.00635) and r["web_w"] == pytest.approx(
        1.125 * 0.03 + 0.0127
    )
    assert r["pin_bending_stress"] == pytest.approx(
        r["gas_force"] * 0.12 / 4 * 32 / math.pi / 0.03**3
    )
    twist = math.hypot(r["radial_force"] * 0.12 / 4, r["tangential_force"] / 2 * 0.02725)
    assert r["pin_shear_stress"] == pytest.approx(16 * twist / math.pi / 0.03**3)
    h = run("cylinder_head", bore=mm(54), p=[60, "bar"], studs=5)
    assert h["force_each"] == pytest.approx(h["gas_force"] / 5)
    assert run("engine_cooling", power=5000, efficiency=0.2)["fuel_power"] == pytest.approx(25000)


def test_text_carries_the_results() -> None:
    """The numbers of the sentence are those of the result: a model reads the sentence."""
    r = call("eng_calc", operation="connecting_rod", params=EXAMPLES["connecting_rod"][0])
    x = r["result"]
    for value in (
        x["gas_force"] / 1e3,
        x["inertia_force"] / 1e3,
        x["width"] * 1e3,
        x["height"] * 1e3,
        x["buckling_safety"],
    ):
        assert f"{value:.4g}" in r["formatted"]
    r = call("eng_calc", operation="fuel_generator", params=EXAMPLES["fuel_generator"][1])
    x = r["result"]
    for value in (
        x["fuel_power"] / 1e3,
        x["kg_per_h"],
        x["kg_per_kwh"],
        x["duration"] / 3600,
        x["cost_per_kwh"],
    ):
        assert f"{value:.4g}" in r["formatted"]


def test_every_source_of_hydrogen_by_hand() -> None:
    """kJ for 1 mol of H2: water 285.83, methane 74.87 / 2, with steam 252.9 / 4, ammonia 45.94 / 1.5, H2S 20.6."""
    mol = 2.01588e-3
    rows = {r["source"]: r for r in run("hydrogen_source")["sources"]}
    want = {"water": (285.83, 18.015, 0), "methane": (37.435, 16.0425 / 2, 50.01), "methane_steam": (63.225, 16.0425 / 4, 50.01),
            "ammonia": (45.94 / 1.5, 17.0305 / 1.5, 18.6), "hydrogen_sulfide": (20.6, 34.081, 15.2)}  # fmt: skip
    assert set(rows) == set(want)
    for name, (kj, grams, mj) in want.items():
        assert rows[name]["least_kwh_per_kg"] == pytest.approx(kj / 3600 / mol, rel=1e-4)
        assert rows[name]["feed_kg_per_kg"] == pytest.approx(grams / 1e3 / mol, rel=1e-4)
        assert rows[name]["feed_energy_kwh_per_kg"] == pytest.approx(
            grams / 1e3 / mol * mj / 3.6, rel=1e-3
        )
    r = run("hydrogen_source", source="methane", mass=3, kwh_per_kg=20, generator_efficiency=0.4)
    assert r["energy"] == pytest.approx(60 * KWH) and r["least_energy"] == pytest.approx(
        3 * 5.158 * KWH, rel=1e-3
    )
    assert r["feed_mass"] == pytest.approx(3 * 3.979, rel=1e-3)
    assert r["electricity_from_hydrogen"] == pytest.approx(3 * 33.32 * 0.4 * KWH, rel=1e-3)
    assert r["electricity_from_feed"] == pytest.approx(
        3 * 3.979 * 50.01 / 3.6 * 0.4 * KWH, rel=1e-3
    )
    assert warned("hydrogen_source", "39.4 kWh")


def test_more_numbers_of_the_house() -> None:
    p: dict[str, Any] = {
        "power": 2000,
        "electric_efficiency": 0.25,
        "heat_efficiency": 0.6,
        "hours": 1000,
        "gas_price": 0.1,
        "electricity_price": 0.3,
    }
    r = run("cogeneration", **p, boiler_efficiency=0.8, used_heat=0.5, maintenance=40)
    assert r["gas_cost"] == pytest.approx(800) and r["heat_credit"] == pytest.approx(
        4800 * 0.5 / 0.8 * 0.1
    )
    assert r["highest_gas_price"] == pytest.approx((600 - 40) / (8000 - 3000))
    said = call("eng_calc", operation="cogeneration", params=p | {"cost": 1000, "gas_price": 0.9})
    assert "never pays itself back" in said["formatted"] and said["result"]["payback_years"] is None
    assert (
        "years"
        in call("eng_calc", operation="cogeneration", params=p | {"cost": 1000})["formatted"]
    )
    h = run("micro_hydro", Q=[10, "L/s"], H=10, head_loss=0, efficiency=0.6, speed=[1500, "rpm"])
    kw = 998 * 9.80665 * 0.01 * 10 * 0.6 / 1000
    assert h["energy_day"] == pytest.approx(kw * 24) and h["jet_speed"] == pytest.approx(
        math.sqrt(2 * 9.80665 * 10)
    )
    assert h["specific_speed"] == pytest.approx(1500 * math.sqrt(kw) / 10**1.25)
    assert run("micro_hydro", Q=[10, "L/s"], H=10, head_loss=0, efficiency=0.6, hours=730)[
        "energy_day"
    ] == pytest.approx(kw * 2)
    b = run("biogas", feed=[["waste", 10, 0.2, 0.4]])
    assert b["feeds"][0]["methane_m3_per_day"] == pytest.approx(0.8)
    refused(
        "biogas",
        "at most 1",
        feed=[["waste", 10, 0.2, 0.4]],
        generator_efficiency=0.6,
        heat_share=0.5,
    )
    e = run("heat_to_power", heat=1000, hot=[600, "K"], cold=[300, "K"], share_of_carnot=0.4)
    assert e["efficiency"] == pytest.approx(0.2)
    names = [
        o["name"]
        for o in run(
            "energy_cost",
            options=[{"cost": 1, "energy": 10, "life": 2}, {"cost": 9, "energy": 10, "life": 2}],
        )["options"]
    ]
    assert names == ["1", "2"]
    loop = call("eng_calc", operation="energy_loop", params={"stages": [["a", 0.1]]})
    assert loop["result"]["turns_to_one_percent"] == 2 and "after 2 turn" in loop["formatted"]


def test_port_opening_uses_the_right_half_angle() -> None:
    """Height open at half of the opening angle, by the law of cosines, for the port at the bottom and the one at the top."""
    b, s, rod, n = 60.0, 60.0, 115.0, 6000.0
    p: dict[str, Any] = {"bore": mm(b), "stroke": mm(s), "rod": mm(rod), "n": [n, "rpm"]}
    r = run(
        "two_stroke_ports",
        **p,
        exhaust_deg=170,
        intake_deg=140,
        exhaust_width=mm(30),
        intake_width=mm(25),
        shape=0.9,
    )["ports"]

    def down(deg: float) -> float:
        a, q = math.radians(deg), s / 2
        return q + rod - (q * math.cos(a) + math.sqrt(rod**2 - q**2 + (q * math.cos(a)) ** 2))

    vd = math.pi / 4 * b * b * s / 1e3
    ex = 3.0 * (down(180 - 42.5) - down(95)) / 10 * 0.9 / vd * 170 / 6 / n
    inl = 2.5 * (down(70) - down(35)) / 10 * 0.9 / vd * 140 / 6 / n
    assert r["exhaust"]["time_area"] == pytest.approx(ex) and r["intake"][
        "time_area"
    ] == pytest.approx(inl)
    assert r["exhaust"]["width_needed"] == pytest.approx(0.03 * 0.000145 / ex)
    q = run("crankshaft", bore=mm(60), p=[50, "bar"], stroke=mm(60), rod=mm(115), span=mm(130))
    given = run(
        "crankshaft",
        bore=mm(60),
        p=[50, "bar"],
        stroke=mm(60),
        rod=mm(115),
        span=mm(130),
        p_torque=[22.5, "bar"],
    )
    assert q["torque"] == pytest.approx(given["torque"])  # 45 % of the peak when it is not given
    m = call("eng_calc", operation="connecting_rod", params=EXAMPLES["connecting_rod"][0])
    assert m["result"]["width"] == pytest.approx(4 * m["result"]["t"]) and m["result"][
        "height"
    ] == pytest.approx(5 * m["result"]["t"])
    assert f"M{math.ceil(m['result']['bolt_diameter'] * 1e3 - 0.05)}" in m["formatted"]


def test_the_text_says_if_a_port_is_small_or_large() -> None:
    p: dict[str, Any] = {
        "bore": mm(54),
        "stroke": mm(54.5),
        "n": [9000, "rpm"],
        "intake_type": "reed",
    }
    said = [
        call("eng_calc", operation="two_stroke_ports", params=p | {"exhaust_width": mm(w)})[
            "formatted"
        ]
        for w in (15, 45)
    ]
    assert "(too small, usual" in said[0] and "(large, usual" in said[1]
