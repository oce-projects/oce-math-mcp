"""Heat of motors and electronics, refrigerants, safety valves, engines and systems (D185)."""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest

from tests.conftest import ROOT, call, ok

EXAMPLES = json.loads((ROOT / "tests/examples_v048.json").read_text(encoding="utf-8"))
# saturation and gas 20 K above it, computed once with CoolProp 8.2.0 (MIT), liquid at 0 C as zero
REFERENCE = json.loads((ROOT / "tests/refrigerants_reference.json").read_text(encoding="utf-8"))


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
        "ok_closed",
        "shuts_down",
        "torque_share",
        "lag_microsteps",
        "fluid",
        "gwp_100",
        "safety_class",
        "phase",
        "critical_ratio",
    ),
    *(
        "flow_state",
        "orifice",
        "best_fins",
        "fins",
        "saving",
        "steel_accepted",
        "pressure_ratio",
        "turbine_expansion",
        "duty_used",
    ),
    *(
        "dwell_share",
        "Re_hot",
        "Re_cold",
        "plates",
        "system_efficiency",
        "efficiency",
        "cop",
        "eer",
        "pitch_ok",
    ),
    *(
        "afr",
        "co2_per_kg_fuel",
        "combustion_efficiency",
        "condensate_per_kg_fuel",
        "dry_co2",
        "dry_o2",
        "efficiency_hhv",
    ),
    *("efficiency_lhv", "fuel_air_ratio", "lambda", "stoichiometric_afr", "water_per_kg_fuel"),
}


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples_answer_with_formula_and_units(op: str) -> None:
    for params in EXAMPLES[op]:
        r = call("eng_calc", operation=op, params=params)
        assert r["ok"] and r["formula_used"] and r["formatted"] and r["warnings"], r
        assert set(r["result"]) - PURE <= set(r["units"] or {}), (
            op,
            set(r["result"]) - PURE - set(r["units"] or {}),
        )


# ---------------------------------------------------------------- stepper drivers


def test_driver_heat_is_that_of_its_data_sheet() -> None:
    """Texas Instruments, DRV8825, 11.3.1: P = 4 R I_rms^2; 0.20 ohm at 25 C, 0.25 at 85 C."""
    q = {"driver": "DRV8825", "voltage": 24, "idle_current": 0, "switch_time": 0, "T_room": c(40)}
    r = run("stepper_driver", current=1.5, **q)
    tj = r["junction_temperature"]
    assert r["loss"] == near(4 * 0.2 * (1 + 0.0042 * (tj - 25)) * 1.5**2 / 2)
    assert tj == near(40 + 31.6 * r["loss"])
    assert near(0.25, 0.002) == 0.2 * (1 + 0.0042 * 60)


def test_safe_current_and_shutdown_are_consistent() -> None:
    q = {"driver": "TMC2209", "voltage": 24, "R_th": 45, "T_room": c(45)}
    r = run("stepper_driver", current=1.4, **q)
    assert run("stepper_driver", current=r["current_safe"], **q)["junction_temperature"] == near(
        125, 1e-6
    )
    at_limit = run("stepper_driver", current=1.001 * r["current_shutdown"], **q)
    assert at_limit["shuts_down"] and not at_limit["ok"]
    assert "steps are lost" in warned("stepper_driver", current=1.001 * r["current_shutdown"], **q)
    between = (r["current_safe"] + r["current_shutdown"]) / 2
    assert "Little margin" in warned("stepper_driver", current=between, **q)
    # with the thermal resistance it asks for, the chip stays at the wanted temperature
    fixed = run(
        "stepper_driver",
        current=between,
        **{**q, "R_th": run("stepper_driver", current=between, **q)["R_th_needed"]},
    )
    assert fixed["junction_temperature"] == near(125, 1e-6)
    runaway = run("stepper_driver", current=20, **q)
    assert runaway["junction_temperature"] is None and runaway["shuts_down"]
    assert "R_th" in bad("stepper_driver", driver="TMC2209", current=1, voltage=24)
    assert "large test board" in warned("stepper_driver", driver="A4988", current=1, voltage=24)


def test_torque_of_a_microstep_and_lag() -> None:
    q = {"driver": "A4988", "current": 1.0, "voltage": 24, "holding_torque": 0.4}
    full = run("stepper_driver", **q, microsteps=1)
    assert full["torque_microstep"] == near(0.4)
    r = run("stepper_driver", **q, microsteps=16, load_torque=0.2, travel=0.04)
    assert r["torque_microstep"] == near(0.4 * math.sin(math.radians(90 / 16)))
    assert r["lag_microsteps"] == near(16 / 3) and r["position_error"] == near(0.04 / 200 / 3)
    half = run("stepper_driver", **q, rated_current=2.0, T_motor=c(70))
    assert half["torque_hot"] == near(0.2 * (1 - 0.0012 * 50))
    assert not run("stepper_driver", **q, load_torque=0.5)["ok"]
    assert "above 80 C" in warned("stepper_driver", **q, T_motor=c(90))


# ---------------------------------------------------------------- refrigerants


@pytest.mark.parametrize("name", sorted(REFERENCE))
def test_refrigerants_against_a_reference_program(name: str) -> None:
    rel = 2e-3 if name == "R410A" else 2e-6  # R410A is a blend treated as one fluid
    for kelvin, (press, h_l, h_v, rho_l, rho_v, h_gas, s_gas) in REFERENCE[name].items():
        t = float(kelvin) - 273.15
        r = run("refrigerant_properties", fluid=name, T=c(t), superheat=20)
        assert (
            r["p"] == near(press, rel)
            and r["rho_liquid"] == near(rho_l, rel)
            and r["rho_vapour"] == near(rho_v, rel)
        )
        assert r["h_liquid"] - 200e3 == pytest.approx(h_l, abs=100) and r[
            "h_vapour"
        ] - 200e3 == near(h_v, rel)
        assert r["h"] - 200e3 == near(h_gas, rel) and r["s"] - 1000 == near(s_gas, 10 * rel)
        back = run("refrigerant_properties", fluid=name, p=r["p"])
        assert back["T"] == pytest.approx(t, abs=1e-6)


def test_dense_carbon_dioxide_and_mixtures() -> None:
    r = run("refrigerant_properties", fluid="CO2", T=c(40), p=9e6)
    assert r["phase"] == "supercritical" and r["rho"] == near(485.5, 1e-4)
    wet = run("refrigerant_properties", fluid="R134a", T=c(0), x=0.25)
    assert wet["h"] == near(200e3 + 0.25 * wet["latent"]) and wet["s"] > 1000
    cool = run("refrigerant_properties", fluid="R134a", T=c(40), subcooling=5)
    assert cool["T_state"] == near(35) and cool["h"] < cool["h_liquid"]
    assert "saturation exists" in bad("refrigerant_properties", fluid="R134a", T=c(120))
    assert "Flammable" in warned("refrigerant_properties", fluid="propane", T=c(0))


def test_cycle_with_a_real_fluid() -> None:
    """Propane -10/40 C, superheat 5, subcooling 3, efficiency 0.7: EER and discharge of the reference program."""
    r = run(
        "refrigeration_cycle",
        fluid="R290",
        T_evaporation=c(-10),
        T_condensation=c(40),
        cooling_power=3000,
        n=[2900, "rpm"],
    )
    assert r["eer"] == near(2.8814943, 1e-6) and r["T_discharge"] == near(64.083463, 1e-6)
    assert r["displacement"] * 2900 / 60 == near(r["displacement_flow"])
    assert r["condenser_power"] == near(r["evaporator_power"] + r["compressor_power"])
    size = run(
        "refrigeration_cycle",
        fluid="R290",
        T_evaporation=c(-10),
        T_condensation=c(40),
        cooling_power=3000,
        U_evaporator=30,
        dT_evaporator=8,
    )
    assert size["evaporator_area"] == near(3000 / 240)
    assert "not both" in bad(
        "refrigeration_cycle", fluid="R290", T_evaporation=c(-10), T_condensation=c(40), h1=4e5
    )
    assert "does not condense" in bad(
        "refrigeration_cycle", fluid="R744", T_evaporation=c(-10), T_condensation=c(40)
    )


# ---------------------------------------------------------------- safety valves


def test_relief_valve_with_the_constants_of_the_standard() -> None:
    """ISO 4126: Qm (kg/h) = C A (mm2) Kd p0 (bar) sqrt(M/(Z T)), C = 2.70 for gamma 1.4."""
    r = run(
        "relief_valve",
        kind="gas",
        mass_flow=[500, "kg/h"],
        p_set=[10, "bar"],
        T=c(60),
        M=[28.97, "g/mol"],
        discharge=0.75,
    )
    p0 = 10 * 1.1 + 1.01325
    big_c = 3.948 * math.sqrt(1.4 * (2 / 2.4) ** (2.4 / 0.4))
    assert big_c == near(2.70, 0.002)
    assert r["area_needed"] * 1e6 == near(
        500 / (big_c * 0.75 * p0 * math.sqrt(28.97 / 333.15)), 1e-3
    )
    assert r["flow_state"] == "sonic" and r["orifice"] == "D"
    exact = run(
        "relief_valve",
        kind="gas",
        mass_flow=[500, "kg/h"],
        p_set=[10, "bar"],
        T=c(60),
        M=[28.97, "g/mol"],
        discharge=0.75,
        bore=r["bore_needed"],
    )
    assert exact["capacity"] == near(500 / 3600) and exact["ok"]


def test_steam_valve_against_napier() -> None:
    """Napier: W (lb/h) = 51.5 A (in2) P (psia) for dry saturated steam."""
    r = run("relief_valve", kind="steam", p_set=[8, "bar"], area=6.4516e-4, discharge=1)
    psia = (8 * 1.1 + 1.01325) * 14.5038
    assert r["capacity"] * 3600 / 0.45359237 == near(51.5 * psia, 0.03)


def test_liquid_and_slow_jets() -> None:
    r = run(
        "relief_valve",
        kind="liquid",
        flow=[60, "L/min"],
        rho=870,
        p_set=[200, "bar"],
        discharge=0.6,
    )
    dp = 220e5
    assert r["area_needed"] == near(1e-3 / (0.6 * math.sqrt(2 * dp / 870)))
    low = {
        "kind": "gas",
        "p_set": [0.3, "bar"],
        "T": c(20),
        "M": [28.97, "g/mol"],
        "area": 1e-4,
        "discharge": 1,
    }
    slow = run("relief_valve", **low)
    p1 = 0.33e5 + 101325
    m2 = 5 * ((p1 / 101325) ** (0.4 / 1.4) - 1)
    v = math.sqrt(m2 * 1.4 * 287.05 * 293.15 / (1 + 0.2 * m2))
    rho = p1 / (287.05 * 293.15) * (101325 / p1) ** (1 / 1.4)
    assert slow["flow_state"] == "subsonic" and slow["capacity"] == near(rho * v * 1e-4, 1e-4)
    fire = run("relief_valve", kind="steam", heat=1e6, latent=2e6, p_set=[8, "bar"])
    assert fire["mass_flow"] == near(0.5)


# ---------------------------------------------------------------- fins, boxes, insulation


def test_best_spacing_of_natural_fins() -> None:
    """Bar-Cohen and Rohsenow: the best gap is 2.71 (nu a L/(g b dT))^(1/4) for isothermal plates."""
    q = {
        "power": 25,
        "width": 0.3,
        "length": 0.15,
        "fin_height": 0.02,
        "fin_thickness": 5e-4,
        "k": 1e5,
        "emissivity": 1e-9,
    }
    r = run("heatsink_design", **q, T_air=c(25), T_limit=c(100))
    film = (r["base_temperature"] + 25) / 2 + 273.15
    nu = 1.458e-6 * film**1.5 / (film + 110.4) / (101325 / 287.05 / film)
    best = 2.714 * (nu * nu / 0.71 * 0.15 / (9.80665 / film * (r["base_temperature"] - 25))) ** 0.25
    gap = (0.3 - r["best_fins"] * 5e-4) / (r["best_fins"] - 1)
    assert gap == near(best, 0.12)
    assert r["base_temperature"] == near(25 + 25 * r["R_th"], 1e-6)


def test_correlation_of_natural_fins_at_its_ends() -> None:
    """One very narrow gap: Nu = Ra/24; very wide gaps: Nu = 0.59 Ra^0.25, a free plate."""
    q = {
        "power": 2,
        "width": 0.1,
        "length": 0.1,
        "fin_height": 0.02,
        "fin_thickness": 1e-3,
        "emissivity": 1e-9,
        "T_limit": c(500),
    }
    for fins, factor, power in ((60, 1 / 24, 1.0), (3, 1 / math.sqrt(2.873), 0.25)):
        r = run("heatsink_design", **q, fins=fins)
        film = (r["base_temperature"] + 25) / 2 + 273.15
        mu = 1.458e-6 * film**1.5 / (film + 110.4)
        nu = mu / (101325 * 0.0289652 / 8.314462618 / film)
        k = 2.6482e-3 * math.sqrt(film) / (1 + 245.4 / film * 10 ** (-12 / film))
        gap = r["gap"]
        ra = (
            9.80665
            / film
            * (r["base_temperature"] - 25)
            * gap**3
            / nu**2
            * mu
            * 1006
            / k
            * gap
            / 0.1
        )
        assert r["film_coefficient"] == near(factor * ra**power * k / gap, 0.03)


def test_forced_fins_and_limits() -> None:
    q = {"power": 80, "width": 0.08, "length": 0.08, "fin_height": 0.025, "fins": 20}
    slow, fast = (run("heatsink_design", **q, speed=v) for v in (1.0, 4.0))
    assert fast["R_th"] < slow["R_th"] and fast["pressure_drop"] > 4 * slow["pressure_drop"]
    assert fast["flow"] == near(4 * 19 * fast["gap"] * 0.025)
    same = run("heatsink_design", **q, flow=fast["flow"])
    assert same["speed"] == near(4) and same["R_th"] == near(fast["R_th"])
    chip = run("heatsink_design", **q, speed=4, R_junction=0.5)
    assert chip["junction_temperature"] - chip["base_temperature"] == near(40)


def test_cabinet_balance() -> None:
    r = run("enclosure_cooling", power=300, height=2, width=0.8, depth=0.4, T_out=c(30), T_in=c(40))
    area = 1.4 * 1.6 + 1.8 * 0.8 + 1.4 * 0.32
    assert r["surface"] == near(area) and r["T_closed"] == near(30 + 300 / 5.5 / area)
    rho = 101325 * 0.0289652 / (8.314462618 * 303.15)
    assert r["air_flow"] * rho * 1006 * 10 + 5.5 * area * 10 == near(300)
    hot = run(
        "enclosure_cooling", power=300, height=2, width=0.8, depth=0.4, T_out=c(45), T_in=c(35)
    )
    assert hot["cooling_power"] == near(300 + 55 * area)
    # rule of the makers of fans: m3/h = 3.1 W/K, without the walls
    fan = run(
        "enclosure_cooling", power=1e5, height=0.1, width=0.1, depth=0.1, T_out=c(30), T_in=c(40)
    )
    assert fan["air_flow"] * 3600 == near(3.1 * 1e4, 0.02)


def test_insulated_pipe() -> None:
    q = {"d": 0.06, "T_fluid": c(80), "T_air": c(20), "k": 0.035, "h_out": 10}
    r = run("pipe_insulation", **q, thickness=0.03)
    path = math.log(0.12 / 0.06) / (2 * math.pi * 0.035) + 1 / (10 * math.pi * 0.12)
    assert r["loss"] == near(60 / path, 1e-9) and r["loss_bare"] == near(10 * math.pi * 0.06 * 60)
    assert r["surface_temperature"] == near(20 + r["loss"] / (10 * math.pi * 0.12), 1e-9)
    need = run("pipe_insulation", **q, loss_max=15)
    assert need["loss"] == near(15, 1e-6)
    skin = run("pipe_insulation", **q, T_surface=c(25))
    assert skin["surface_temperature"] == near(25, 1e-6)
    thin = run("pipe_insulation", d=0.004, T_fluid=c(80), k=0.2, h_out=8, thickness=0.005)
    assert thin["loss"] > thin["loss_bare"] and thin["critical_radius"] == near(0.025)


def test_condensation_and_freezing() -> None:
    r = run("pipe_insulation", d=0.028, T_fluid=c(6), T_air=c(26), humidity=0.7)
    assert r["dew_point"] == near(20.1, 0.005) and r["surface_temperature"] == near(
        r["dew_point"], 1e-4
    )
    f = run(
        "pipe_insulation",
        d=0.022,
        thickness=0.02,
        T_fluid=c(10),
        T_air=c(-10),
        h_out=20,
        water="yes",
    )
    path = math.log(0.062 / 0.022) / (2 * math.pi * 0.035) + 1 / (20 * math.pi * 0.062)
    heat = 999.8 * math.pi / 4 * 0.022**2 * 4200
    assert f["time_to_zero"] == near(heat * path * math.log(2), 1e-6)
    assert f["time_to_freeze"] - f["time_to_zero"] == near(
        0.25 * heat / 4200 * 333.6e3 * path / 10, 1e-6
    )
    still = run("pipe_insulation", d=0.022, thickness=0.02, T_fluid=c(10), T_air=c(-10))
    windy = run("pipe_insulation", d=0.022, thickness=0.02, T_fluid=c(10), T_air=c(-10), wind=5)
    assert abs(windy["loss"]) > abs(still["loss"])


# ---------------------------------------------------------------- hydrogen


def test_permeation_with_the_data_of_sandia() -> None:
    r = run("hydrogen_service", p=[350, "bar"], T=300, thickness=0.005, area=2)
    phi = 1.2e-4 * math.exp(-59800 / (8.314462618 * 300))
    p = 350e5 + 101325
    f = p * math.exp(15.84e-6 * p / (8.314462618 * 300))
    assert r["fugacity"] == near(f) and r["flux"] == near(phi * math.sqrt(f / 1e6) / 0.005)
    assert r["time_to_cross"] == near(
        0.005**2 / 6 / (8.9e-7 * math.exp(-53900 / (8.314462618 * 300)))
    )
    assert run("hydrogen_service", p=1e6, Rm=[600, "MPa"], HRC=20)["steel_accepted"]
    assert not run("hydrogen_service", p=1e6, Rm=[1100, "MPa"])["steel_accepted"]
    assert "ten times faster" in warned("hydrogen_service", p=1e6, HRC=20, cycles=5000)


# ---------------------------------------------------------------- engines


def test_turbocharger_balances() -> None:
    q = {"power": 110e3, "displacement": 1.4e-3, "n": [5500, "rpm"], "T_in": 298.15, "ve": 0.9}
    r = run("turbocharger", **q)
    fuel = 110 * 280 / 3.6e6
    assert r["fuel_flow"] == near(fuel) and r["air_flow"] == near(fuel * 14.7 * 0.85)
    inlet = (r["pressure_ratio"] * 99000 - 7000) / (287.05 * (r["T_charge"] + 273.15))
    assert inlet * 1.4e-3 * 5500 / 120 * 0.9 == near(r["air_flow"], 1e-9)
    t2 = 298.15 * (1 + (r["pressure_ratio"] ** (0.4 / 1.4) - 1) / 0.72)
    assert r["T_compressor_out"] == near(t2 - 273.15) and r["compressor_power"] == near(
        r["air_flow"] * 1005 * (t2 - 298.15)
    )
    gas = (
        (r["air_flow"] + r["fuel_flow"])
        * 1150
        * 1173.15
        * 0.68
        * (1 - r["turbine_expansion"] ** (-0.33 / 1.33))
    )
    assert gas * 0.97 == near(r["compressor_power"], 1e-9)
    assert run("turbocharger", **q, intercooler=0)["pressure_ratio"] > r["pressure_ratio"]
    assert "needs no turbocharger" in bad("turbocharger", **{**q, "power": 30e3})


def test_injector_and_pulse() -> None:
    r = run(
        "fuel_injector", power=60e3, injectors=4, n=[6000, "rpm"], dead_time=0, duty=0.8, dp=4e5
    )
    shot = 60 * 290 / 3.6e6 / 4 * 0.02
    assert r["shot"] == near(shot) and r["pulse"] == near(0.8 * 0.02)
    flow = 60 * 290 / 3.6e6 / 4 / 0.8 / 745
    assert r["injector_flow"] == near(flow * math.sqrt(3 / 4))
    assert flow == near(0.7 * math.pi / 4 * r["hole_d"] ** 2 * math.sqrt(2 * 4e5 / 745))
    big = run(
        "fuel_injector", power=60e3, injectors=4, n=[6000, "rpm"], dead_time=0, flow_rated=2 * flow
    )
    assert big["pulse"] == near(0.4 * 0.02)


def test_coil_against_its_equation() -> None:
    r = run("engine_starting", kind="ignition", L=0.004, R=0.6, I_max=8, voltage=12.5)
    t = np.linspace(0, r["dwell"], 200_001)
    amps, dt = 0.0, t[1]
    for _ in t[1:]:
        amps += dt * (12.5 - 0.6 * amps) / 0.004
    assert amps == near(8, 1e-4) and r["energy"] == near(0.004 * 64 / 2)
    # 1 mm of air at normal conditions breaks down near 4.4 kV, 10 mm near 30 kV
    for gap, volts in ((0.001, 4.36e3), (0.01, 30.3e3)):
        s = run(
            "engine_starting", kind="ignition", L=0.004, R=0.6, I_max=8, gap=gap, p=101325, T=293
        )
        assert s["breakdown_voltage"] == near(volts, 0.01)
    fast = run(
        "engine_starting",
        kind="ignition",
        L=0.004,
        R=0.6,
        dwell=0.004,
        n=[12000, "rpm"],
        cylinders=4,
    )
    assert fast["spark_period"] == near(0.0025) and "No time" in warned(
        "engine_starting",
        kind="ignition",
        L=0.004,
        R=0.6,
        dwell=0.004,
        n=[12000, "rpm"],
        cylinders=4,
    )


def test_starter_and_battery() -> None:
    r = run(
        "engine_starting",
        kind="starter",
        displacement=1.4e-3,
        n=[200, "rpm"],
        R_battery=0.008,
        fmep=2e5,
    )
    assert r["torque"] == near(2e5 * 1.4e-3 / (4 * math.pi))
    assert r["current"] * r["terminal_voltage"] == near(r["electric_power"])
    assert r["terminal_voltage"] == near(12.5 - 0.010 * r["current"])
    assert not run(
        "engine_starting", kind="starter", displacement=1.4e-3, n=[200, "rpm"], R_battery=0.1
    )["ok"]


def test_condensing_boiler() -> None:
    """Methane: dew point 59 C without excess air; higher over lower heating value 1.11."""
    q = {"C": 1, "H": 4, "lhv": 50e6}
    dry = run("fuel_mixture", **q, exhaust_temperature=c(120))
    assert dry["dew_point"] == pytest.approx(59, abs=0.8) and "condensate_per_kg_fuel" not in dry
    assert dry["efficiency_lhv"] / dry["efficiency_hhv"] == near(1.11, 0.003)
    cold = run("fuel_mixture", **q, exhaust_temperature=c(21), ambient=c(20))
    assert (
        cold["condensate_per_kg_fuel"] == near(0.87 * 2.246, 0.05)
        and 1.08 < cold["efficiency_lhv"] < 1.11
    )
    assert (
        run("fuel_mixture", **q, **{"lambda": 1.5}, exhaust_temperature=c(120))["dew_point"]
        < dry["dew_point"] - 5
    )


def test_head_gasket_and_heat() -> None:
    q = {"bore": 0.08, "p": 8e6, "studs": 6}
    r = run("cylinder_head", **q, gasket_width=0.006, gasket_y=25e6, gasket_m=3)
    ring = math.pi * 0.086 * 0.006
    assert r["clamp_seating"] == near(ring * 25e6)
    assert r["clamp_running"] == near(8e6 * math.pi / 4 * 0.092**2 + ring * 3 * 8e6)
    assert r["clamp_each"] == near(max(r["clamp_seating"], r["clamp_running"]) / 6)
    hot = run(
        "cylinder_head",
        **q,
        T_head=c(120),
        T_block=c(95),
        head_length=0.12,
        head_height=0.05,
        T_difference=60,
    )
    assert hot["slide"] == near((23e-6 * 100 - 11e-6 * 75) * 0.06)
    assert hot["bow_free"] == near(23e-6 * 60 * 0.12**2 / 0.4)


# ---------------------------------------------------------------- air, plates, oil


def test_compressed_air_plant() -> None:
    r = run(
        "compressed_air",
        p=6e5,
        users=[[0.0012, 20], [0.0004, 60]],
        leaks=0.2,
        duty=0.6,
        pipe_length=40,
        tank=0.2,
    )
    used = (0.0012 * 20 + 0.0004 * 60) / 60
    assert r["air_used"] == near(used) and r["compressor_flow"] == near(used * 1.2 / 0.6)
    assert r["fill_time"] == near(0.2 * 6e5 / 101325 / r["compressor_flow"])
    # a tank of that size: the compressor starts ten times an hour
    on = 1e5 / 101325 * r["tank"] / (r["compressor_flow"] - used * 1.2)
    off = 1e5 / 101325 * r["tank"] / (used * 1.2)
    assert on + off == near(360)
    again = run(
        "compressed_air",
        p=6e5,
        users=[[0.0012, 20], [0.0004, 60]],
        leaks=0.2,
        duty=0.6,
        pipe_length=40,
        pipe_d=r["pipe_needed"],
    )
    assert again["pipe_drop"] == near(1e4)
    assert 300e3 < r["energy_per_m3"] < 460e3  # 5 to 7.5 kW for 1 m3/min at 6 to 7 bar


def test_vacuum_time_against_steps() -> None:
    r = run("compressed_air", kind="vacuum", volume=5e-5, pump_flow=5e-4, vacuum=6e4, leak=2e-5)
    p, dt, t = 101325.0, 1e-6, 0.0
    floor = 101325 * 0.1
    while p > 101325 - 6e4:
        p += dt * (-(p - floor) * 5e-4 + 2e-5 * 101325) / 5e-5
        t += dt
    assert r["time"] == near(t, 1e-3) and r["vacuum_reached"] == near(
        101325 * 0.9 - 2e-5 * 101325 / 5e-4
    )
    assert not run(
        "compressed_air", kind="vacuum", volume=5e-5, pump_flow=5e-4, vacuum=6e4, leak=3e-4
    )["ok"]


def test_plate_exchanger_carries_its_heat() -> None:
    q = {
        "power": 35e3,
        "T_hot_in": c(65),
        "T_hot_out": c(45),
        "T_cold_in": c(15),
        "T_cold_out": c(50),
    }
    r = run("plate_exchanger", **q)
    mean = (15 - 30) / math.log(0.5)
    assert r["mean_difference"] == near(mean) and r["power_available"] == near(
        r["U"] * r["area"] * mean
    )
    assert r["ok"] and r["power_available"] >= 1.1 * 35e3
    fewer = run("plate_exchanger", **q, plates=r["plates"] - 1)
    assert fewer["power_available"] < 1.1 * 35e3
    assert r["flow_hot"] == near(35e3 / 4180 / 20)
    # water at 55 C from the tables: 985.7 kg/m3, 0.504 mPa s, 0.649 W/(m K)
    from oce_math_mcp.tools.eng_systems import _water  # pyright: ignore[reportPrivateUsage]

    assert _water(55)[:3] == (near(985.7, 1e-3), near(0.504e-3, 0.01), near(0.649, 0.02))
    dh = 2 * 2.4e-3 / 1.17
    _rho, mu, k, cp = _water(55)
    n = r["plates"]
    re = r["flow_hot"] / ((n - 1) / 2 * 2.4e-3 * 0.11) * dh / mu
    assert r["Re_hot"] == near(re)
    c_n = (0.306, 0.529) if re <= 400 else (0.108, 0.703)
    assert r["h_hot"] == near(c_n[0] * re ** c_n[1] * (mu * cp / k) ** (1 / 3) * k / dh)
    assert "Counterflow" in bad("plate_exchanger", **{**q, "T_cold_out": c(70)})


def test_load_sensing_balance() -> None:
    users = [{"Q": 6e-4, "p": 180e5}, {"Q": 4e-4, "p": 60e5}]
    r = run("load_sensing", users=users, margin=20e5, efficiency=0.8)
    assert r["pump_pressure"] == near(200e5) and r["shaft_power"] == near(1e-3 * 200e5 / 0.8)
    assert r["heat"] == near(r["shaft_power"] - (6e-4 * 180e5 + 4e-4 * 60e5))
    assert [x["loss"] for x in r["losses"]] == [near(1200), near(5600)]
    assert r["power_saved"] == near(1e-3 * 0.15 * 200e5 / 0.8)


def test_hydrostatic_loop() -> None:
    q = {
        "V_pump": [45, "cm3"],
        "V_motor": [90, "cm3"],
        "n_pump": [2200, "rpm"],
        "p": 280e5,
        "flushing": 0.0,
    }
    one = {"ev_pump": 1, "ev_motor": 1, "em_pump": 1, "em_motor": 1}
    r = run("hydrostatic_drive", **q, **one)
    assert (
        r["motor_rpm"] == near(1100)
        and r["efficiency"] == near(1)
        and r["charge_flow"] == near(0, 1)
    ) or r["charge_flow"] < 1e-12
    assert r["motor_torque"] == near(260e5 * 90e-6 / (2 * math.pi))
    real = run("hydrostatic_drive", **q, gear=20, wheel_r=0.4, torque_needed=5000)
    assert (
        real["heat"] == near(real["power_in"] - real["power_out"])
        and 0.7 < real["efficiency"] < 0.79
    )
    assert real["vehicle_speed"] * real["pull"] == near(real["power_out"])
    assert run("hydrostatic_drive", **{**q, "p": real["pressure_needed"]}, gear=20)[
        "output_torque"
    ] == near(5000)


def test_walls_of_a_drilled_block() -> None:
    def channel(name: str, a: list[float], b: list[float], **more: Any) -> dict[str, Any]:
        return {"name": name, "from": a, "to": b, "d": 0.01, "p": 250e5, **more}

    q = {"size": [0.1, 0.1, 0.1], "Re": 355e6}
    cross = [
        channel("P", [0, 0.05, 0.03], [0.1, 0.05, 0.03]),
        channel("A", [0.05, 0, 0.06], [0.05, 0.1, 0.06]),
    ]
    r = run("manifold_block", **q, channels=cross)
    assert r["walls"][0]["wall"] == near(0.02) and r["ok"]
    assert r["channels"][0]["wall_to_faces"] == near(0.025)
    # Lame: the largest shear stress at the bore is half of the allowed one
    t = r["channels"][0]["wall_needed"]
    k2 = ((0.005 + t) / 0.005) ** 2
    assert 250e5 * k2 / (k2 - 1) == near(355e6 / 4 / 2)
    skew = [
        channel("P", [0, 0, 0.03], [0.04, 0, 0.03]),
        channel("A", [0.07, 0.04, 0.03], [0.07, 0.1, 0.03]),
    ]
    assert run("manifold_block", **q, channels=skew)["walls"][0]["wall"] == near(0.05 - 0.01)
    hit = [
        channel("P", [0, 0.05, 0.03], [0.1, 0.05, 0.03]),
        channel("A", [0.05, 0, 0.03], [0.05, 0.1, 0.03]),
    ]
    assert not run("manifold_block", **q, channels=hit)["ok"] and "cross" in warned(
        "manifold_block", **q, channels=hit
    )
    joined = [{**x, "line": "P"} for x in hit]
    assert run("manifold_block", **q, channels=joined)["walls"] == []
    fast = run(
        "manifold_block", **q, channels=[channel("P", [0, 0.05, 0.05], [0.1, 0.05, 0.05], Q=1e-3)]
    )
    assert fast["channels"][0]["speed"] == near(1e-3 / (math.pi / 4 * 1e-4)) and not fast["ok"]
