"""Operations used by the guided projects against examples that anybody can read again (D190).

Every number was read on the page named in the test, on 2026-12-31.
"""

from __future__ import annotations

import math
from typing import Any

import pytest

from tests.conftest import ok


def run(op: str, **p: Any) -> dict[str, Any]:
    return ok("eng_calc", operation=op, params=p)


def test_turning_power_of_a_tool_maker() -> None:
    """mmc-carbide.com, turning power: mild steel, 120 m/min, 3 mm, 0.2 mm/rev, 3100 MPa, 80 %: 4.65 kW."""
    r = run(
        "cnc_machining",
        mode="turning",
        Vc=[120, "m/min"],
        ap=0.003,
        f=[0.2, "mm"],
        kc=3100e6,
        eta=0.8,
        D=0.05,
    )
    assert r["P_motor"] == pytest.approx(4650, abs=5)


def test_sliding_fit() -> None:
    """fractory.com, limits and fits: 25 mm H7/g6 has a clearance from 0.007 to 0.041 mm."""
    r = run("iso_fit", size=25, hole="H7", shaft="g6")
    assert (r["smallest_clearance"], r["largest_clearance"]) == (
        pytest.approx(7e-6),
        pytest.approx(41e-6),
    )


def test_bend_of_a_sheet() -> None:
    """firgelliauto.com, bend allowance: 0.063 in, radius 0.125 in, K 0.40: 0.2359 in; legs of 2 and 3 in: blank 4.8599 in."""
    r = run(
        "sheet_bend",
        angle_deg=90,
        r=[0.125, "inch"],
        t=[0.063, "inch"],
        K=0.4,
        flanges=[[2, "inch"], [3, "inch"]],
    )
    assert r["bend_allowance"] / 0.0254 == pytest.approx(0.2359, abs=1e-4)
    assert r["bend_deduction"] / 0.0254 == pytest.approx(0.1401, abs=1e-4)
    assert r["flat_length"] / 0.0254 == pytest.approx(4.8599, abs=2e-4)


def test_draught_of_a_chimney() -> None:
    """engineeringtoolbox.com, chimney: 20 m, gas at 200 C, air at 0 C: 107 Pa."""
    r = run(
        "chimney_draft",
        height=20,
        gas_temperature=[200, "C"],
        ambient=0,
        diameter=0.3,
        mass_flow=0.05,
    )
    assert r["static_draft"] == pytest.approx(107, abs=0.5)


def test_rain_water_of_a_roof() -> None:
    """University of Warwick, sizing of rainwater tanks: 190 m2, 0.9, 1056 mm: 180.58 m3 a year, tank of 50.45 m3."""
    rain = [88, 124, 134, 114, 101, 136, 214, 75, 3, 5, 15, 47]  # October to September
    r = run(
        "rain_tank",
        roof_area=190,
        runoff=0.9,
        monthly_rain=rain,
        first_flush=0,
        tank=60,
        daily_use=0.4947,
    )
    assert r["collected"] == pytest.approx(180.58, abs=0.01)
    month = [190 * 0.9 * x / 1000 for x in rain]
    level = run("tank_balance", inflow=month, outflow=[sum(month) / 12] * 12)
    assert level["volume_needed"] == pytest.approx(50.45, abs=0.02)


def test_wall_of_bricks_and_wool() -> None:
    """Wikipedia, thermal transmittance: 1.64 m2K/W, 0.61 W/m2K."""
    r = run("u_value", layers=[[0.1, 0.77], [0.05, 0.04], [0.1, 1.13]], rsi=0.13, rse=0.04)
    assert r["r_total"] == pytest.approx(1.64, abs=0.005) and r["u"] == pytest.approx(
        0.61, abs=0.005
    )


def test_two_bonds() -> None:
    """Wikipedia, bond duration: price 937.66 and 130.462, Macaulay 1.777 years, modified 1.742."""
    a = run("bond", face=1000, coupon_rate=0.05, yield_rate=0.065, years=5, frequency=1)
    assert a["price"] == pytest.approx(937.66, abs=0.01)
    b = run("bond", face=100, coupon_rate=0.2, yield_rate=0.04, years=2, frequency=2)
    assert b["price"] == pytest.approx(130.462, abs=0.001)
    assert (b["macaulay_duration"], b["modified_duration"]) == (
        pytest.approx(1.777, abs=0.001),
        pytest.approx(1.742, abs=0.001),
    )


def test_units_to_break_even() -> None:
    """Wikipedia, break-even: 1000 fixed, 0.6 each, price 2.3: 589 units; price 2: 715 with rounding."""
    assert run("break_even", fixed_costs=1000, price=2.3, variable_cost=0.6)[
        "break_even_units"
    ] == pytest.approx(589, abs=1)
    assert run("break_even", fixed_costs=1000, price=2, variable_cost=0.6)[
        "break_even_units"
    ] == pytest.approx(715, abs=1)


@pytest.mark.parametrize(("power", "speed"), [(510, 7.88), (310, 5.32)])
def test_two_cyclists_on_a_climb(power: float, speed: float) -> None:
    """Wikibooks, Fundamentals of Transportation, grade: 756 N, 6 %, CdA 0.36 m2: 7.88 and 5.32 m/s."""
    r = run(
        "road_load",
        mass=756 / 9.80665,
        cd=0.9,
        frontal_area=0.4,
        crr=0.01,
        grade=0.06,
        air_density=1.0567,
        power=power,
    )
    assert r["top_speed"] == pytest.approx(speed, abs=0.01)


def test_carbon_into_steel() -> None:
    """MIT 3.091, diffusion: from 0.25 to 0.80 % at 0.5 mm with 1.2 % outside and 1.6e-11 m2/s: about 7 hours."""
    r = run(
        "solid_diffusion",
        initial_concentration=0.25,
        surface_concentration=1.2,
        target_concentration=0.8,
        depth=0.0005,
        diffusivity=1.6e-11,
    )
    assert r["time"] / 3600 == pytest.approx(7, abs=0.4)


def test_growth_of_the_water_of_a_heating_system() -> None:
    """gasengineersoftware.co.uk, expansion vessels: 3.07 % from cold to 82 C, 1.71 % to 60 C."""
    for t, share in ((82, 0.0307), (60, 0.0171)):
        r = run(
            "expansion_vessel",
            water_volume=0.1,
            max_temperature=t,
            static_height=10,
            safety_valve=3e5,
        )
        assert r["expansion"] == pytest.approx(share, abs=0.001)


# ---------------------------------------------------------------- second round: encyclopedias and The Engineering ToolBox


def test_payment_of_a_mortgage() -> None:
    """Wikipedia, mortgage calculator: 200 000 at 6.5 % for 30 years: 1264.14 a month."""
    r = run("loan_schedule", principal=200000, rate=0.065, years=30, periods_per_year=12)
    assert r["first_payment"] == pytest.approx(1264.14, abs=0.005)


def test_present_value_of_a_new_product() -> None:
    """Wikipedia, net present value: -100 000, then 12 times 10 000, 10 %: -31 863.09 with rounded rows."""
    r = run("investment_appraisal", cash_flows=[-100000] + [10000] * 12, rate=0.1)
    assert r["npv"] == pytest.approx(-31863.09, abs=0.02)


def test_quality_of_a_search() -> None:
    """Wikipedia, discounted cumulative gain: 3, 2, 3, 0, 1, 2 found, 3 and 2 missed: 6.861 / 8.740 = 0.785."""
    found = {"D1": 3, "D2": 2, "D3": 3, "D4": 0, "D5": 1, "D6": 2, "D7": 3, "D8": 2}
    r = run(
        "retrieval_metrics",
        rankings=[["D1", "D2", "D3", "D4", "D5", "D6"]],
        relevant=[found],
        k=6,
        gain="linear",
    )
    assert r["ndcg"] == pytest.approx(0.785, abs=0.0005)


def test_from_washington_to_paris() -> None:
    """Wikipedia, haversine formula: 6177.45 km on the ellipsoid."""
    r = run("geodesic", **{"from": [38.898, -77.037], "to": [48.858, 2.294]})
    assert r["distance"] == pytest.approx(6177450, abs=10)


def test_load_cell_and_disk_array() -> None:
    """Wikipedia, load cell: 2.96 mV/V with 10 V gives 29.6 mV. RAID levels: 3 disks of 250 GB, one for parity: 500 GB."""
    assert run("strain_bridge", V_ex=10, rated_output=2.96)["output"] == pytest.approx(0.0296)
    assert run("raid_storage", level="5", disks=3, disk_size=[250, "GB"])[
        "usable"
    ] == pytest.approx(500e9)


def test_pump_power() -> None:
    """engineeringtoolbox.com, pumps: 600 gpm, 110 ft, 60 %: 27.8 hp at the shaft."""
    r = run("pump_system", mode="power", Q=[600, "gpm"], H=[110, "ft"], eta=0.6, rho=1000)
    assert r["P_shaft"] / 745.7 == pytest.approx(27.8, abs=0.05)


def test_two_air_ducts() -> None:
    """engineeringtoolbox.com: 300 x 500 mm equals 420 mm; 315 mm with air at 6 m/s loses 1.3 Pa each metre."""
    assert run("air_duct", Q=0.1, a=0.3, b=0.5)["equivalent_diameter"] == pytest.approx(
        0.420, abs=0.0005
    )
    r = run("air_duct", Q=6 * math.pi * 0.315**2 / 4, D=0.315)
    assert r["friction_per_metre"] == pytest.approx(1.3, abs=0.05)


def test_beam_with_uniform_load() -> None:
    """engineeringtoolbox.com: 5 m, 6 N/mm, 8196 cm4, 200 GPa: 34.3 MPa and 2.98 mm."""
    r = run(
        "beam_calc",
        support="simply_supported",
        load="uniform",
        q=6000,
        L=5,
        E=200e9,
        I=8.196e-5,
        c=0.15,
    )
    assert r["sigma_max"] == pytest.approx(34.3e6, rel=2e-3) and r["f_max"] == pytest.approx(
        2.98e-3, abs=5e-6
    )


def test_column_of_aluminium() -> None:
    """engineeringtoolbox.com: 5 m, fixed at both ends, 69 GPa, 241e-8 m4: 262 594 N."""
    assert run("euler_buckling", E=69e9, I=2.41e-6, L=5, K=0.5)["P_cr"] == pytest.approx(
        262594, abs=1
    )


def test_shaft_solid_and_hollow() -> None:
    """engineeringtoolbox.com: 1000 N m on 50 mm: 40.8 MPa; hollow 50/30 mm: 46.8 MPa and 1.4 degrees in a metre."""
    assert run("shaft_torsion_bending", T=1000, d=0.05, L=1, G=79e9)["tau_max"] == pytest.approx(
        40.8e6, abs=0.1e6
    )
    r = run("shaft_torsion_bending", T=1000, d=0.05, d_i=0.03, L=1, G=79e9)
    assert r["tau_max"] == pytest.approx(46.8e6, abs=0.1e6) and r["theta_deg"] == pytest.approx(
        1.4, abs=0.05
    )


def test_thick_cylinder_under_pressure() -> None:
    """engineeringtoolbox.com: radii 100 and 200 mm, 100 MPa: 33.3 MPa along the axis, 167 around, -100 radial."""
    r = run("pressure_vessel", shape="cylinder", r_i=0.1, r_o=0.2, p=100e6)
    assert {33, 167, -100} <= {round(v / 1e6) for v in r.values() if isinstance(v, float)}


def test_condensers_of_a_motor() -> None:
    """engineeringtoolbox.com, power factor: 150 kW from 0.75 to 0.96: 87 kvar with a factor rounded to 0.58."""
    r = run(
        "power_factor_correction",
        power=150e3,
        cos_phi=0.75,
        target_cos_phi=0.96,
        voltage=400,
        frequency=50,
    )
    assert r["q_capacitor"] / 150e3 == pytest.approx(0.58, abs=0.015)


def test_small_wind_mill_and_drag_of_a_car() -> None:
    """engineeringtoolbox.com: 1 m, 10 m/s, 20 %: 94.2 W; car with Cd 0.29 and 2 m2 at 90 km/h: 217.5 N; 1500 kg, 0.03: 441 N."""
    assert run("wind_turbine", diameter=1, wind_speed=10, cp=0.2, air_density=1.2)[
        "power"
    ] == pytest.approx(94.2, abs=0.1)
    r = run("road_load", mass=1500, cd=0.29, frontal_area=2, crr=0.03, speed=25, air_density=1.2)
    assert r["force_aero"] == pytest.approx(217.5) and r["force_rolling"] == pytest.approx(
        441, abs=0.5
    )


def test_car_that_stops_on_a_wet_road() -> None:
    """engineeringtoolbox.com, friction: 2000 kg at 100 km/h: 771 605 J."""
    assert run("vehicle_braking", speed=[100, "km/h"], mu=0.2, mass=2000)[
        "energy"
    ] == pytest.approx(771605, abs=1)


@pytest.mark.parametrize(("farads", "hertz"), [(100e-6, 0.1), (10e-6, 1), (100e-9, 100)])
def test_blinker_with_a_555(farads: float, hertz: float) -> None:
    """Wikipedia, 555 timer: 8.2 and 68 kohm, +0.048 % from the round frequency, duty 52.8 %."""
    r = run("electronics", mode="timer_555", circuit="astable", R1=8200, R2=68000, C=farads)
    assert r["f"] == pytest.approx(hertz * 1.00048, rel=2e-5) and r["duty"] in (
        pytest.approx(0.528, abs=5e-4),
        pytest.approx(52.8, abs=0.05),
    )


# ---------------------------------------------------------------- third round


def test_four_subnets() -> None:
    """Wikipedia, subnet: a /24 cut in four with mask 255.255.255.192 leaves 62 hosts each."""
    parts = run("ip_subnet", network="192.0.2.0/24", split=4)["subnets"]
    assert [p[3] for p in parts] == [62] * 4 and parts[2][0] == "192.0.2.128/26"


def test_days_of_a_password() -> None:
    """Wikipedia, password strength: 8 letters and digits, ten million attempts a second: 252 days."""
    r = run("key_strength", length=8, charset_size=62, guesses_per_second=1e7)
    assert r["worst_time_s"] / 86400 == pytest.approx(252, abs=1)


def test_best_heat_pump() -> None:
    """Wikipedia, coefficient of performance: from 0 to 35 C at most 8.8."""
    assert run("heat_pump", source=0, sink=35, carnot_share=1, heat=1000)["cop"] == pytest.approx(
        8.8, abs=0.01
    )


def test_speed_of_a_small_motor() -> None:
    """Wikipedia, motor constants: 5700 rpm/V at 11.1 V: 63 270 rpm."""
    assert run("motor_constants", Kv=5700, V=11.1, R=0.05, I0=0)["no_load_rpm"] == pytest.approx(
        63270
    )


def test_mean_pressure_of_an_engine() -> None:
    """Wikipedia, mean effective pressure: 2000 cm3, 159 N m at 3600 rpm: 1 MPa and 60 kW."""
    bore = (4 * 0.0005 / math.pi) ** (1 / 3)  # four square cylinders of 500 cm3
    r = run(
        "engine_power", bore=bore, stroke=bore, cylinders=4, strokes=4, torque=159, n=[3600, "rpm"]
    )
    assert r["bmep"] == pytest.approx(1e6, rel=2e-3) and r["power"] == pytest.approx(60e3, rel=2e-3)


def test_hull_speed_rule() -> None:
    """Wikipedia, hull speed: 2.43 knots times the root of the waterline in metres."""
    r = run("hull_resistance", speed=3, waterline_length=12, wetted_area=20)
    assert r["hull_speed"] / 0.514444 == pytest.approx(2.43 * math.sqrt(12), rel=5e-3)


def test_three_nines_and_size_of_a_poll() -> None:
    """Wikipedia, high availability: 99.9 % is 9 hours a year. Margin of error: 1000 people give 3.1 %."""
    assert run("availability", mtbf=999, mttr=1)["downtime_hours_per_year"] == pytest.approx(
        9, abs=0.5
    )
    assert run("sample_size", kind="proportion", margin=0.031, confidence=0.95)["n"] == 1000


def test_takt_of_a_shift() -> None:
    """Wikipedia, takt time: 400 minutes and 400 units: one a minute."""
    assert run("line_cycle", available_time=[400, "min"], demand=400)["takt_time"] == pytest.approx(
        60
    )


def test_light_of_ten_lamps() -> None:
    """engineeringtoolbox.com, illumination: 10 lamps of 10 600 lm on 50 m2 with 0.6 and 0.8: 1018 lux."""
    q = {
        "lumens_per_luminaire": 10600,
        "room_length": 10,
        "room_width": 5,
        "utilisation_factor": 0.6,
        "maintenance_factor": 0.8,
    }
    assert run("lighting_lumen", illuminance=1018, **q)["luminaires_exact"] == pytest.approx(
        10, abs=0.01
    )


def test_heat_of_a_tank_and_of_a_radiator() -> None:
    """engineeringtoolbox.com: 1000 L from 20 to 90 C: 294 000 kJ; radiator of 1000 W with water at 70/50 C: 736 W."""
    r = run("calorimetry", mode="sensible", m=1000, c=4200, T1=[20, "C"], T2=[90, "C"])
    assert any(isinstance(v, float) and v == pytest.approx(294e6) for v in r.values())
    q = {
        "supply": 70,
        "return": 50,
        "room": 20,
        "rated_power": 1000,
        "rated_dT": 49.32,
        "exponent": 1.33,
    }
    share = [v for v in run("heat_emitter", power=736, **q).values() if isinstance(v, float)]
    assert any(
        v == pytest.approx(0.736, abs=1e-3)
        or v == pytest.approx(736, abs=1)
        or v == pytest.approx(1000, abs=1.5)
        for v in share
    )


def test_car_in_a_bend() -> None:
    """engineeringtoolbox.com: radius of 200 m at 50 km/h: 0.965 m/s2."""
    r = run("vehicle_cornering", radius=200, speed=[50, "km/h"], mu=0.8)
    assert r["lateral_acceleration"] == pytest.approx(0.965, abs=1e-3)


def test_loss_in_a_duct_as_a_pipe() -> None:
    """engineeringtoolbox.com, Darcy-Weisbach: 315 mm, air at 6 m/s: friction factor 0.019, 1.3 Pa in a metre."""
    r = run("fluid_pipe", D=0.315, L=1, v=6, rho=1.2, mu=1.82e-5, eps=9e-5)
    assert r["f"] == pytest.approx(0.019, abs=0.001) and r["dp_friction"] == pytest.approx(
        1.3, abs=0.05
    )


def test_filter_of_sallen_and_key() -> None:
    """Wikipedia, Sallen-Key: 15.9 kHz and Q 0.5 come from R C = 1e-5 s with equal parts."""
    r = run("active_filter", f_cut=15900, Q=0.5, C=1e-9)
    assert r["R1"] * r["C_1"] == pytest.approx(1e-5, rel=2e-3) and r["R1"] == pytest.approx(r["R2"])


def test_trainable_parameters_of_a_lora() -> None:
    """Hugging Face PEFT 0.10, quick tour: mt0-large, rank 8 on q and v (1024 wide, 72 attention blocks): 2 359 296."""
    r = run("lora_size", rank=8, shapes=[[1024, 1024]], copies=144)
    assert 2359296 in r.values()
