"""Operations used by the guided projects against examples that anybody can read again (D190).

Every number was read on the page named in the test, on 2026-12-31.
"""

from __future__ import annotations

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
