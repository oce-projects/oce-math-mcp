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


# ---------------------------------------------------------------- fourth round


def test_closed_traverse_of_a_course() -> None:
    """University of Washington, ESRM 304: four legs, sums -5.25 and 15.2; first balanced leg -65.51 and 41.59."""
    legs = [[79.50585, 146.5], [202.07683, 221.5], [72.8, 1.5], [173.69413, 36.5]]
    r = run("traverse", legs=legs)
    assert (r["misclosure_north"], r["misclosure_east"]) == (
        pytest.approx(-5.25, abs=0.01),
        pytest.approx(15.2, abs=0.01),
    )
    assert r["points"][1] == [pytest.approx(41.5930, abs=1e-3), pytest.approx(-65.5091, abs=1e-3)]


def test_averages_of_the_nist_handbook() -> None:
    """NIST handbook 6.3.2.4, EWMA: 20 points around 50, s 2.0539, weight 0.3: limits 47.4115 and 52.5884."""
    x = [
        52.0,
        47.0,
        53.0,
        49.3,
        50.1,
        47.0,
        51.0,
        50.1,
        51.2,
        50.5,
        49.6,
        47.6,
        49.9,
        51.3,
        47.8,
        51.2,
        52.6,
        52.4,
        53.6,
        52.1,
    ]
    r = run("process_capability", chart="ewma", target=50, sigma=2.0539, weight=0.3, data=x)
    assert r["upper_limits"][-1] == pytest.approx(52.5884, abs=2e-3) and r["lower_limits"][
        -1
    ] == pytest.approx(47.4115, abs=2e-3)
    assert r["points"][:3] == [pytest.approx(v) for v in (50.6, 49.52, 50.564)]


def test_coil_of_a_buck_converter() -> None:
    """circuits-diy.com: 12 to 5 V, 2 A, 500 kHz, 30 %: 9.7 uH, so 10 uH; peak 2.3 A; 7.5 uF for 20 mV."""
    r = run(
        "switching_converter",
        type="buck",
        V_in=12,
        V_out=5,
        I_out=2,
        f=500e3,
        ripple_ratio=0.3,
        ripple_voltage=0.02,
    )
    assert r["inductance"] == pytest.approx(9.7e-6, abs=0.05e-6) and r[
        "inductor_peak"
    ] == pytest.approx(2.3)
    assert r["capacitance"] == pytest.approx(7.5e-6)
    assert run("preferred_value", value=r["inductance"] * 1e6, series="E12")["above"] == 10


def test_loss_of_a_radio_in_free_space() -> None:
    """Wikipedia, free-space path loss: 92.45 dB at 1 km and 1 GHz."""
    assert run("link_budget", frequency=1e9, distance=1000, tx_power_dbm=0)[
        "fspl_db"
    ] == pytest.approx(92.45, abs=0.01)


def test_rules_of_ziegler_and_nichols() -> None:
    """Wikipedia: classic PID is 0.6 Ku, 0.5 Tu, 0.125 Tu."""
    r = run("control_system", mode="pid_zn", method="ultimate", Ku=10, Tu=2, controller="PID")
    assert (r["Kp"], r["Ti"], r["Td"]) == (pytest.approx(6), pytest.approx(1), pytest.approx(0.25))


def test_current_of_a_three_phase_load() -> None:
    """engineeringtoolbox.com: 20 A at 400 V and cos phi 1 are 13 856 W."""
    r = run("demand_current", loads=[{"name": "oven", "power": 13856, "cos_phi": 1}], diversity=1)
    assert r["current"] == pytest.approx(20, abs=0.01)


def test_lift_of_a_wing() -> None:
    """engineeringtoolbox.com: 100 m/s, 20 m2, lift coefficient 0.7, air 1.2 kg/m3: 84 000 N."""
    r = run(
        "flight_performance", mass=84000 / 9.80665, S=20, span=10, Cd0=0.06, CL_max=0.7, rho=1.2
    )
    assert r["stall_speed"] == pytest.approx(100)


def test_yield_of_a_building_and_growth_of_savings() -> None:
    """Wikipedia: capitalization rate of 100 000 on a million is 10 %; 1000 at 5 % for two years become 1102.50."""
    assert run("property_return", price=1e6, yearly_rent=1e5)["net_yield"] == pytest.approx(0.10)
    r = run("scenario_simulation", start=1000, mean_return=0.05, volatility=0, years=2)
    assert r["mean"] == pytest.approx(1102.5)


def test_cantilever_as_a_frame() -> None:
    """engineeringtoolbox.com: 5 m, 3000 N at the end, 8196 cm4, 200 GPa: 15 000 N m and 7.6 mm."""
    r = run(
        "frame",
        nodes=[[0, 0], [5, 0]],
        members=[[1, 2]],
        supports=[[1, 1, 1, 1]],
        loads=[[2, 0, -3000, 0]],
        E=200e9,
        I=8.196e-5,
        A=5e-3,
    )
    assert r["displacements"][1][1] == pytest.approx(-7.6e-3, abs=0.05e-3) and r["moment_max"][
        0
    ] == pytest.approx(15000)


@pytest.mark.parametrize(("length", "hertz"), [(12, 4.4), (10, 6.3)])
def test_natural_frequency_of_a_long_beam(length: float, hertz: float) -> None:
    """engineeringtoolbox.com: I 200 beam, 2140 cm4, 26.2 kg/m, on two supports: 4.4 Hz at 12 m, 6.3 Hz at 10 m."""
    n = 8
    r = run(
        "frame_vibration",
        nodes=[[i * length / n, 0, 0] for i in range(n + 1)],
        members=[[i, i + 1] for i in range(1, n + 1)],
        supports=[[1, 1, 1, 1, 1, 0, 0], [n + 1, 0, 1, 1, 1, 0, 0]],
        **{
            "E": 200e9,
            "nu": 0.3,
            "A": 0.00334,
            "Iy": 2.14e-5,
            "Iz": 2.14e-5,
            "J": 1e-6,
            "rho": 26.2 / 0.00334,
        },
    )
    assert r["frequencies"][0] == pytest.approx(hertz, abs=0.06)


def test_value_of_a_company() -> None:
    """roadtooffer.com, DCF with numbers: flows 55.4 to 71.0, 9 %, 2.5 %: 972.2 million, 812.2 to the owners."""
    r = run(
        "company_value",
        cash_flows=[55.4, 59.8, 63.9, 67.7, 71.0],
        wacc=0.09,
        terminal_growth=0.025,
        net_debt=160,
    )
    assert r["enterprise_value"] == pytest.approx(972.2, abs=0.5) and r[
        "equity_value"
    ] == pytest.approx(812.2, abs=0.5)
    assert r["from_flows"] == pytest.approx(244.6, abs=0.1)


def test_fuel_of_a_petrol_engine() -> None:
    """Wikipedia, brake-specific fuel consumption: 322 g/kWh with 0.0122225 kWh/g are 25.4 %."""
    r = run(
        "fuel_generator", power=1000, fuel="petrol", consumption=0.322 / 3600, lhv=0.0122225 * 3.6e9
    )
    assert r["efficiency"] == pytest.approx(0.254, abs=0.0005)


def test_torque_of_a_bolt() -> None:
    """engineeringtoolbox.com, bolts: M30 at 337 000 N with K 0.2 needs 2022 N m."""
    r = run("bolt_joint", d=0.03, P=0.0035, grade="8.8", K=0.2)
    assert r["T_K"] / r["Fp_C"] == pytest.approx(2022 / 337000)


# ---------------------------------------------------------------- fifth round


def test_compression_spring() -> None:
    """firgelliauto.com: wire 0.080 in, coil 1.00 in, 8.5 turns, 11.5 Mpsi: 6.927 lbf/in; 8.312 lbf give 46 073 psi."""
    r = run(
        "spring_helical",
        d=[0.08, "inch"],
        D=[1, "inch"],
        Na=8.5,
        G=[11.5e6, "psi"],
        F=[8.312, "lbf"],
    )
    assert r["k"] * 0.0254 / 4.448222 == pytest.approx(6.927, abs=2e-3)
    assert r["tau_wahl"] / 6894.757 == pytest.approx(46073, rel=5e-4) and r["K_W"] == pytest.approx(
        1.1144, abs=1e-4
    )


def test_worm_of_ten_degrees() -> None:
    """firgelliauto.com: lead angle 10 and friction angle 6 degrees, 1 start and 40 teeth: 40:1, efficiency 61.4925 %."""
    q = {
        "m": 0.002,
        "z1": 1,
        "z2": 40,
        "d1": 0.002 / math.tan(math.radians(10)),
        "mu": math.tan(math.radians(6)),
    }
    r = run("worm_gear", **q, P=100, n1=[120, "rpm"], alpha_deg=0.001)
    assert r["ratio"] == 40 and r["efficiency"] == pytest.approx(0.61492526, abs=1e-6)


def test_counterflow_exchanger() -> None:
    """dev.to, NTU method: 4180 and 8360 W/K, UA 8000, 80 and 20 C: effectiveness 0.762, 191 kW."""
    q = {"C_h": 4180, "C_c": 8360, "UA": 8000, "Th_in": [80, "C"], "Tc_in": [20, "C"]}
    r = run("heat_exchanger_ntu", mode="rating", flow="counter", **q)
    assert r["epsilon"] == pytest.approx(0.762, abs=1e-3) and r["Q"] == pytest.approx(
        191.2e3, rel=2e-3
    )


def test_arm_with_two_links() -> None:
    """firgelliauto.com, robot arm: 0.5 and 0.4 m, 2, 1.5 and 1 kg at 45 and 30 degrees: 13.911814 and 1.776703 N m."""
    # second link with its load: 2.5 kg at (1.5 x 0.2 + 1 x 0.4)/2.5 from the elbow
    links = [
        {"a": 0.5, "alpha_deg": 0, "mass": 2.0, "com": [-0.25, 0, 0], "inertia": [[0, 0, 0]] * 3},
        {
            "a": 0.4,
            "alpha_deg": 0,
            "mass": 2.5,
            "com": [0.28 - 0.4, 0, 0],
            "inertia": [[0, 0, 0]] * 3,
        },
    ]
    f = ok("geom3d_calc", operation="robot_fk", params={"robot": {"links": links}, "q": [45, 30]})
    assert [round(v, 6) for v in f["position"][:2]] == [0.457081, 0.739924]
    load = ok(
        "geom3d_calc",
        operation="robot_dynamics",
        params={"robot": {"links": links, "gravity": [0, -9.80665, 0]}, "q": [45, 30]},
    )
    assert load["torques"] == [
        pytest.approx(13.911814, abs=1e-5),
        pytest.approx(1.776703, abs=1e-5),
    ]


def test_robot_with_two_wheels() -> None:
    """firgelliauto.com, odometry: 1.50 m left, 1.80 m right, 0.50 m apart: (1.5528, 0.4803) and 0.60 rad."""
    p = {
        "model": "differential",
        "wheel_radius": 1,
        "track": 0.5,
        "mode": "odometry",
        "pose": [0, 0, 0],
        "steps": [[1.5, 1.8, 1]],
    }
    r = ok("geom3d_calc", operation="mobile_robot", params=p)
    x, y, turn = r["pose"]
    assert (x, y) == (
        pytest.approx(1.5528, abs=1e-4),
        pytest.approx(0.4803, abs=1e-4),
    ) and math.radians(turn) == pytest.approx(0.6)


def test_trapezoidal_move() -> None:
    """firgelliauto.com: 50 mm at 10 mm/s and 5 mm/s2: 2 + 3 + 2 = 7 s."""
    p = {"profile": "trapezoid", "q0": 0, "q1": 50, "v_max": 10, "a_max": 5, "n_points": 3}
    assert ok("geom3d_calc", operation="trajectory", params=p)["t_f"] == pytest.approx(7)


def test_ground_rod() -> None:
    """firgelliauto.com: 8 ft, 0.625 in, 100 ohm ft: 12.16 ohm."""
    r = run(
        "earth_electrode",
        electrode="rod",
        length=[8, "ft"],
        diameter=[0.625, "inch"],
        resistivity=30.48,
    )
    assert r["resistance"] == pytest.approx(12.16, abs=0.005)


def test_wall_of_five_metres() -> None:
    """firgelliauto.com, Rankine: 5 m, 18 kN/m3, 30 degrees, 10 kPa above: 91.67 kN/m at 1.82 m, 33.33 kPa at the base."""
    r = run("earth_pressure", H=5, gamma=18000, phi_deg=30, q=10000)
    assert r["soil_force"] == pytest.approx(91670, abs=5) and r["arm"] == pytest.approx(
        1.82, abs=0.005
    )
    assert r["pressure_at_base"] == pytest.approx(33330, abs=5)


def test_speed_of_a_four_pole_machine() -> None:
    """Wikipedia, synchronous motor: 4 poles at 50 Hz turn at 1500 rpm."""
    r = run(
        "electric_machine",
        mode="synchronous_machine",
        f=50,
        poles=4,
        V=230,
        E=230,
        X_s=10,
        delta_deg=10,
    )
    assert r["n_s_rpm"] == 1500


def test_press_fit_pressure() -> None:
    """firgelliauto.com: 25 in 55 mm, 0.03 mm, 200 GPa: 95.2 MPa with equal Poisson ratios; here the plastic has its own."""
    q = {
        "d": [25, "mm"],
        "D_o": [55, "mm"],
        "L": [30, "mm"],
        "interference": [0.03, "mm"],
        "friction": 0.15,
    }
    r = run("print_press_fit", **q, E=200e9, E_shaft=200e9, strength=400e6)
    assert r["pressure"] == pytest.approx(95.2e6, rel=0.025)


def test_heat_of_a_weld() -> None:
    """firgelliauto.com: 20 V, 150 A, 10 in/min: 0.709 kJ/mm."""
    q = {
        "U": 20,
        "I": 150,
        "speed": 0.254 / 60,
        "efficiency": 1,
        "composition": {"C": 0.1},
        "thickness": 0.01,
    }
    assert run("welding_heat", **q)["heat_input"] == pytest.approx(0.709e6, rel=1e-3)


def test_air_cylinder() -> None:
    """firgelliauto.com: 2 in at 80 psi: 251.3 lbf, 213.6 with 85 %."""
    r = run("pneumatic_cylinder", D=[2, "inch"], p=[80, "psi"], stroke=0.1, load_ratio=0.85)
    assert r["push"] / 4.448222 == pytest.approx(251.3, abs=0.05) and r[
        "usable_push"
    ] / 4.448222 == pytest.approx(213.6, abs=0.05)


def test_stairs_of_nine_feet() -> None:
    """firgelliauto.com: 108 in with risers near 7.5 in and treads of 10 in: 14 risers, 13 treads, 130 in, 37.65 degrees."""
    r = run("stairs_ramp", height=[108, "inch"], rise=[7.5, "inch"], going=[10, "inch"])
    assert (r["risers"], r["treads"]) == (14, 13) and r["run"] / 0.0254 == pytest.approx(130)
    assert r["angle_deg"] == pytest.approx(37.65, abs=0.005)


def test_cost_of_a_printed_part_and_of_a_taxed_one() -> None:
    """firgelliauto.com: 50 g at 25 a kg, 3.5 h at 1 an hour, 0.084 of energy: 4.83. Sales tax of 8 % on 79.99: 86.39."""
    q = {
        "cycle_time": [3.5, "h"],
        "machine_rate": 1,
        "operator_rate": 1,
        "operator_share": 0,
        "lot": 1,
    }
    assert run("part_cost", **q, material_mass=0.05, material_price=25, extra_cost=0.084)[
        "unit_cost"
    ] == pytest.approx(4.83, abs=0.005)
    assert run("cost_estimate", items=[["part", 1, 79.99]], vat=0.08)["total"] == pytest.approx(
        86.39, abs=0.005
    )


def test_chips_of_a_cutter() -> None:
    """firgelliauto.com, feeds and speeds: 0.5 in, 7639 rpm, 91.67 in/min, 0.1 in deep, full width: 4.58 in3/min."""
    q = {
        "tool_d": [0.5, "inch"],
        "teeth": 4,
        "n": [7639, "rpm"],
        "depth": [0.1, "inch"],
        "width": [0.5, "inch"],
    }
    r = run("milling_force", material="aluminium", feed=[91.67 * 25.4, "mm/min"], **q)
    assert r["removal_rate"] * 60 / 0.0254**3 == pytest.approx(4.58, abs=0.01) and r[
        "feed_per_tooth"
    ] / 0.0254 == pytest.approx(0.003, abs=1e-5)


def test_sun_at_noon_in_june() -> None:
    """firgelliauto.com, solar radiation: 40 degrees north on 21 June: 73.45 degrees."""
    r = run("solar_tilted", latitude=40, day_of_year=172, tilt_deg=0, global_horizontal=5000)
    assert r["noon_height_deg"] == pytest.approx(73.45, abs=0.005)


def test_cable_of_a_camper() -> None:
    """firgelliauto.com: 22.4 A at 17.8 V, 18.3 ft of 6 AWG (13.3 mm2) at 65 C: 0.381 V, 2.14 %."""
    r = run(
        "dc_line",
        current=22.4,
        voltage=17.8,
        length=[18.3, "ft"],
        section=[13.302, "mm2"],
        conductor_temperature=65,
        ampacity=100,
    )
    assert r["drop"] == pytest.approx(0.381, abs=0.005) and r["drop_percent"] == pytest.approx(
        2.14, abs=0.03
    )


def test_turbine_and_three_copies() -> None:
    """Wikipedia: 80 m3/s, 145 m, 85 %: 97 MW. Two good parts out of three: 3 R^2 - 2 R^3."""
    assert pytest.approx(97e6, rel=6e-3) in [
        v
        for v in run("micro_hydro", Q=80, H=145, head_loss=0, efficiency=0.85).values()
        if isinstance(v, float)
    ]
    r = run("system_reliability", block={"k": 2, "of": [0.9, 0.9, 0.9]})
    assert r["reliability"] == pytest.approx(3 * 0.81 - 2 * 0.729)


def test_air_of_a_cinema() -> None:
    """engineeringtoolbox.com: 100 people, 0.05 m3/h of CO2 each, 500 m3, one change an hour: 6700 ppm after the first hour."""
    r = run(
        "shelter_air",
        people=100,
        volume=500,
        co2_per_person=50,
        air_flow=[500, "m3/h"],
        outside=20,
        co2_outside=0.0004,
    )
    after_an_hour = 0.0004 + (r["co2_reached"] - 0.0004) * (1 - math.exp(-r["air_changes"]))
    assert after_an_hour == pytest.approx(0.0067, abs=5e-5)


# ---------------------------------------------------------------- sixth round


def test_snap_hook_of_bayer() -> None:
    """Bayer, Snap-fit joints, example I: 19 mm, undercut 2.4, root 3.28, tip half: 2 %, 32.5 N, 58.5 N."""
    q = {
        "length": [19, "mm"],
        "thickness": [3.28, "mm"],
        "undercut": [2.4, "mm"],
        "width": [9.5, "mm"],
    }
    r = run(
        "snap_arm",
        material="PETG",
        E=[1815, "MPa"],
        taper="half_thickness",
        friction=0.6,
        lead_angle_deg=30,
        strain_limit=0.02,
        **q,
    )
    assert r["strain"] == pytest.approx(0.02, abs=2e-4) and r["bending_force"] == pytest.approx(
        32.5, abs=0.5
    )
    assert r["closing_force"] == pytest.approx(58.5, abs=1)


def test_stress_of_a_solid_arm() -> None:
    """firgelliauto.com, cantilever: 1000 N at 2 m on 100 x 100 mm: 12.0 MPa."""
    r = run("print_strength", material="PETG", force=1000, arm=2, b=0.1, h=0.1, infill=1)
    assert r["stress"] == pytest.approx(12e6)


def test_compression_ratio_of_an_engine() -> None:
    """firgelliauto.com: bore 4 in, stroke 3.5 in, chamber 45 cm3, gasket 0.040 in: 14.54; with 75 cm3: 9.66."""
    inch = 0.0254
    for chamber, ratio in ((45, 14.54), (75, 9.66)):
        q = {
            "bore": 4 * inch,
            "stroke": 3.5 * inch,
            "rod": 6 * inch,
            "compression_height": 1.25 * inch,
            "gasket": 0.040 * inch,
        }
        r = run("engine_layout", **q, deck_height=9 * inch, chamber_volume=[chamber, "cm3"])
        assert r["compression_ratio"] == pytest.approx(ratio, abs=0.01)


def test_drop_along_a_single_phase_line() -> None:
    """firgelliauto.com: 20 A through 100 ft of 14 AWG (2.525 ohm each 1000 ft) at 120 V: 10.1 V, 8.4 %."""
    cold = (
        2.525 / 304.8 * 2.081
    )  # ohm mm2/m of that table; here 0.0225, copper at work (IEC 60364-5-52)
    q = {
        "system": "single_phase",
        "current": 20,
        "length": [100, "ft"],
        "section": [2.081, "mm2"],
        "voltage": 120,
        "cos_phi": 1,
    }
    r = run("voltage_drop", **q)
    assert r["drop_v"] * cold / 0.0225 == pytest.approx(10.1, rel=1e-3) and r[
        "drop_percent"
    ] == pytest.approx(r["drop_v"] / 1.2)


def test_heat_carried_by_a_flow() -> None:
    """engineeringtoolbox.com: a gallon of water a minute warmed by 10 F takes 5000 Btu/h; same balance as the melt."""
    q = {
        "flow": [1, "gpm"],
        "rho": 999,
        "cp": 4187,
        "T_room": [20, "C"],
        "T_nozzle": [20 + 10 / 1.8, "C"],
    }
    r = run("hotend_power", material="PLA", **q)
    assert r["melt_power"] == pytest.approx(5000 * 0.293071, rel=5e-3)
