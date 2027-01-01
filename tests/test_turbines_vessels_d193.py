"""Turbines, pump wheels, discs, nozzles, vessels, exchangers and small parts (D193).

Published examples: nozzle of the article "Rocket engine nozzle" (Wikipedia), torispherical head of a Berkeley Lab design sheet,
kerosene and gasoline exchanger of an NPTEL course, filter of a Schaffner note, selection example of Harmonic Drive, jet of a
FIRGELLI page, tables of IEC 60664-1 printed by Texas Instruments. The rest against simulations and conservation laws.
"""

from __future__ import annotations

import itertools
import json
import math
from typing import Any

import numpy as np
import pytest

from tests.conftest import ROOT, call, ok

EXAMPLES = json.loads((ROOT / "tests/examples_v053.json").read_text(encoding="utf-8"))
G = 9.80665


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


def mm(x: float) -> list[Any]:
    return [x, "mm"]


PURE = set(
    [
        "loading",
        "flow_coefficient",
        "reaction",
        "reaction_hub",
        "mach_nozzle",
        "mach_rotor",
        "pressure_ratio",
        "hub_tip_ratio",
        "blades",
        "safety_root",
        "specific_speed",
        "slip_factor",
        "relative_speed_ratio",
        "blades_advised",
        "mach_outlet",
        "mach_inlet_tip",
        "safety_yield",
        "burst_speed_ratio",
        "expansion_ratio",
        "exit_mach",
        "thrust_coefficient",
        "factor",
        "ok",
        "tubes",
        "baffles",
        "Re_tube",
        "Re_shell",
        "F",
        "excess_area",
        "regime_tube",
        "turns",
        "leakage_ok",
        "creepage_ok",
        "clearance_ok",
        "Q_tc",
        "compliance_ratio",
        "ratio",
        "lobes",
        "shortening",
        "safety_contact",
        "temperature_factor",
        "group_factor",
        "soil_factor",
        "effective_permittivity",
    ]
)


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples_answer_with_formula_and_units(op: str) -> None:
    for params in EXAMPLES[op]:
        r = call("eng_calc", operation=op, params=params)
        assert r["ok"] and r["formula_used"] and r["formatted"], r
        assert set(r["result"]) - PURE <= set(r["units"] or {}), (
            set(r["result"]) - PURE - set(r["units"] or {})
        )


# ------------------------------------------------------------------ turbine

STAGE: dict[str, Any] = {
    "power": 2e5,
    "mass_flow": 1.2,
    "n": [40000, "rpm"],
    "mean_diameter": 0.18,
    "T0": [900, "C"],
    "p0": [4, "bar"],
}


def triangles(r: dict[str, Any]) -> tuple[float, float, float, float]:
    """Swirl after the nozzles and after the rotor (positive with the blades), relative speeds, from the angles."""
    cx, u = r["axial_speed"], r["blade_speed"]
    s2 = cx * math.tan(math.radians(r["nozzle_exit_angle"]))
    s3 = -cx * math.tan(math.radians(r["exit_swirl_angle"]))
    return s2, s3, math.hypot(cx, s2 - u), math.hypot(cx, s3 - u)


@pytest.mark.parametrize(
    "extra", [{}, {"reaction": 0.5}, {"reaction": 0.2, "flow_coefficient": 0.8}]
)
def test_turbine_triangles_obey_euler_and_the_definition_of_reaction(extra: dict[str, Any]) -> None:
    r = run("turbine_stage", **STAGE, **extra)
    s2, s3, w2, w3 = triangles(r)
    u, work = r["blade_speed"], 2e5 / 1.2
    assert u == near(math.pi * 0.18 * 40000 / 60)
    assert u * (s2 - s3) == near(work, 1e-9)  # Euler
    assert math.tan(math.radians(r["rotor_inlet_angle"])) == near((s2 - u) / r["axial_speed"], 1e-9)
    assert math.tan(math.radians(r["rotor_exit_angle"])) == near((u - s3) / r["axial_speed"], 1e-9)
    assert (w3**2 - w2**2) / 2 / work == near(r["reaction"], 1e-9)  # MIT 16.50, lecture 27
    if not extra:
        assert abs(s3) < 1e-9 and r["reaction"] == near(1 - r["loading"] / 2)


def test_turbine_mass_flow_energy_and_blades() -> None:
    r = run("turbine_stage", **STAGE)
    gas, g = 8.314462618 / 0.02897, 1.33
    cp = g * gas / (g - 1)
    t3 = r["T0_out"] + 273.15 - r["axial_speed"] ** 2 / 2 / cp
    assert 1.2 * cp * (1173.15 - 273.15 - r["T0_out"]) == near(2e5)
    area = math.pi * 0.18 * r["height_rotor"]
    assert r["p3"] / (gas * t3) * area * r["axial_speed"] == near(1.2)
    t2 = 1173.15 - r["c2"] ** 2 / 2 / cp
    assert r["p2"] / (gas * t2) * math.pi * 0.18 * r["height_nozzle"] * r["axial_speed"] == near(
        1.2
    )
    # efficiency: real drop over the isentropic one
    ideal = 1 - (r["p0_out"] / 4e5) ** ((g - 1) / g)
    assert (1173.15 - 273.15 - r["T0_out"]) / (1173.15 * ideal) == near(0.85)
    # pull of a blade of constant section, by slices, times the taper
    w = 40000 * 2 * math.pi / 60
    x = np.linspace(0.09 - r["height_rotor"] / 2, 0.09 + r["height_rotor"] / 2, 20001)
    assert r["root_stress"] == near(8200 * w**2 * float(np.trapezoid(x, x)) * 2 / 3, 1e-6)
    assert r["force_per_blade"] * r["blades"] * 0.09 == near(r["torque"], 1e-9)
    # Zweifel: the pitch that gives 0.8
    pitch, chord = math.pi * 0.18 / r["blades"], r["axial_chord"]
    b2, b3 = (math.radians(r[k]) for k in ("rotor_inlet_angle", "rotor_exit_angle"))
    zw = 2 * pitch / chord * math.cos(b3) ** 2 * (math.tan(b2) + math.tan(b3))
    assert 0.78 < zw <= 0.8 and r["axial_chord"] == near(r["height_rotor"] / 1.5)
    # free vortex: swirl times radius is constant, the work is the same at every radius
    hub = 0.09 - r["height_rotor"] / 2
    s2, _, _, _ = triangles(r)
    swirl, u = s2 * 0.09 / hub, 40000 * 2 * math.pi / 60 * hub
    assert r["reaction_hub"] == near(1 - swirl / (2 * u), 1e-9)


def test_turbine_warnings_and_refusals() -> None:
    assert "more stages" in warned("turbine_stage", **{**STAGE, "power": 4e5})
    assert "Negative reaction" in warned("turbine_stage", **STAGE, reaction=0.05)
    assert "swirl" in warned("turbine_stage", **STAGE, reaction=0.8)
    assert "Below 2" in warned("turbine_stage", **STAGE, strength=[200, "MPa"])
    assert run("turbine_stage", **STAGE, strength=[350, "MPa"])["safety_root"] == near(
        350e6 / run("turbine_stage", **STAGE)["root_stress"]
    )
    assert "does not hold" in bad("turbine_stage", **{**STAGE, "power": 2e6})
    assert "radial turbine" in warned("turbine_stage", **{**STAGE, "mass_flow": 0.5, "power": 9e4})


# ------------------------------------------------------------------ wheel


def test_pump_wheel_near_a_published_size_and_consistent() -> None:
    # lecture example, 300 m3/h, 50 m, 1450 rpm: wheel of about 0.4 m
    r = run("radial_impeller", flow=[300, "m3/h"], head=50, n=[1450, "rpm"])
    assert r["outlet_diameter"] == pytest.approx(0.4, rel=0.08)
    u, q = r["tip_speed"], 300 / 3600 / 0.95
    cm = q / (math.pi * r["outlet_diameter"] * r["outlet_width"] * 0.9)
    assert cm / u == near(0.12)
    b = math.radians(25)
    assert r["slip_factor"] == near(1 - math.sqrt(math.sin(b)) / 6**0.7)
    swirl = u * r["slip_factor"] - cm / math.tan(b)
    assert u * swirl * 0.85 / G == near(50)
    assert r["specific_speed"] == near(1450 * math.sqrt(300 / 3600) / 50**0.75)
    assert r["shaft_power"] == near(998 * G * 300 / 3600 * 50 / 0.75)
    assert r["relative_speed_ratio"] == near(
        math.hypot(cm, u - swirl)
        / math.hypot(r["eye_speed"], math.pi * r["eye_diameter"] * 1450 / 60)
    )


def test_the_eye_has_the_lowest_relative_speed() -> None:
    r = run("radial_impeller", flow=[60, "m3/h"], head=30, n=[2900, "rpm"], hub_diameter=mm(30))
    q, n = 60 / 3600 / 0.95, 2900 / 60

    def w(d: float) -> float:
        return math.hypot(4 * q / math.pi / (d * d - 0.03**2), math.pi * n * d)

    d = r["eye_diameter"]
    assert w(d) < min(w(d * 1.01), w(d * 0.99))
    assert r["inlet_blade_angle"] == near(math.degrees(math.atan2(r["eye_speed"], math.pi * n * d)))


def test_compressor_wheel() -> None:
    p: dict[str, Any] = {
        "machine": "compressor",
        "mass_flow": 0.1,
        "pressure_ratio": 2,
        "n": [90000, "rpm"],
    }
    r = run("radial_impeller", **p, hub_diameter=mm(15))
    cp = 3.5 * 8.314462618 / 0.02897
    work = cp * 288.15 * (2 ** (1 / 3.5) - 1) / 0.75
    assert r["shaft_power"] == near(0.1 * work) and r["T0_out"] == near(15 + work / cp)
    swirl = r["slip_factor"] - 0.28 / math.tan(math.radians(60))
    assert r["tip_speed"] ** 2 * swirl == near(work)
    # mass through the outlet with the density after the wheel
    c2 = r["tip_speed"] * math.hypot(swirl, 0.28)
    t2 = 288.15 + (work - c2**2 / 2) / cp
    p2 = 101325 * (1 + 0.75 * (work - c2**2 / 2) / cp / 288.15) ** 3.5
    area = math.pi * r["outlet_diameter"] * r["outlet_width"] * 0.9
    assert p2 / (8.314462618 / 0.02897 * t2) * area * 0.28 * r["tip_speed"] == near(0.1)
    assert "aluminium" in warned("radial_impeller", **{**p, "pressure_ratio": 4})
    assert "faster than sound" in warned(
        "radial_impeller",
        **{**p, "mass_flow": 0.5, "n": [90000, "rpm"], "pressure_ratio": 4, "hub_diameter": mm(50)},
    )
    assert "for a pump" in bad("radial_impeller", **p, head=3)
    assert "compressor" in bad("radial_impeller", flow=0.01, head=10, n=[2900, "rpm"], T_in=20)
    assert "Specific speed" in warned("radial_impeller", flow=0.001, head=60, n=[1450, "rpm"])


# ------------------------------------------------------------------ disc


def test_disc_against_a_finite_difference_solution() -> None:
    """Radial equilibrium and compatibility integrated by shooting, with rim pull and a hot rim."""
    w, rho, nu, e, al = 3000.0, 8000.0, 0.3, 2e11, 12e-6
    a, b, rise = 0.02, 0.1, 150.0
    n = 4000
    r = np.linspace(a, b, n + 1)
    h = r[1] - r[0]

    def temp(x: float) -> float:
        return rise * (x * x - a * a) / (b * b - a * a)

    def rhs(x: float, y: np.ndarray) -> np.ndarray:
        u, sr = y  # displacement, radial stress
        st = nu * sr + e * (u / x - al * temp(x))
        return np.array(
            [x * 0 + (sr - nu * st) / e + al * temp(x), (st - sr) / x - rho * w * w * x]
        )

    def shoot(u0: float) -> tuple[float, np.ndarray]:
        y = np.array([u0, 0.0])
        for x in r[:-1]:
            k1 = rhs(x, y)
            k2 = rhs(x + h / 2, y + h / 2 * k1)
            k3 = rhs(x + h / 2, y + h / 2 * k2)
            k4 = rhs(x + h, y + h * k3)
            y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        return float(y[1]), y

    m, t, count = 0.01, 0.012, 40
    pull = m * count * w**2 * 0.11 / (2 * math.pi * b * t)
    f0, f1 = shoot(0.0)[0], shoot(1e-4)[0]
    u0 = (pull - f0) / (f1 - f0) * 1e-4
    _, last = shoot(u0)
    got = run(
        "disc_stress",
        n=[w, "rad/s"],
        D=2 * b,
        D_i=2 * a,
        thickness=t,
        rho=rho,
        E=e,
        expansion=al,
        delta_T=rise,
        blade_mass=m,
        blades=count,
        blade_radius=0.11,
    )
    assert got["rim_pull"] == near(pull)
    assert got["stress"] == near(e * u0 / a, 1e-6)
    cold = run(
        "disc_stress",
        n=[w, "rad/s"],
        D=2 * b,
        D_i=2 * a,
        thickness=t,
        rho=rho,
        E=e,
        blade_mass=m,
        blades=count,
        blade_radius=0.11,
    )
    hot_growth = last[0] - cold["rim_growth"]
    assert (
        hot_growth > 0
    )  # heat adds to the growth, which the operation gives for the rotation only


def test_solid_disc_and_burst() -> None:
    p: dict[str, Any] = {"n": [10000, "rpm"], "D": 0.3, "thickness": 0.02}
    r = run("disc_stress", **p, ultimate=[600, "MPa"], **{"yield": [400, "MPa"]})
    w = 10000 * 2 * math.pi / 60
    assert r["stress"] == near(3.3 / 8 * 7850 * (w * 0.15) ** 2)
    # a cut along a diameter: centrifugal force of half the disc over the cut
    x = np.linspace(0, 0.15, 20001)
    assert r["mean_hoop"] == near(7850 * w**2 * float(np.trapezoid(x * x, x)) / 0.15, 1e-6)
    assert r["burst_rpm"] == near(10000 * math.sqrt(600e6 / r["mean_hoop"]))
    pin = run("disc_stress", **p, D_i=1e-5)
    assert pin["stress"] == near(2 * r["stress"], 1e-6)  # a pinhole doubles it
    warm = run("disc_stress", **p, delta_T=100)
    assert warm["stress_heat"] == near(205e9 * 12e-6 * 100 / 4)
    assert "1.5 on yield" in warned("disc_stress", **p, **{"yield": [100, "MPa"]})
    assert "overspeed" in warned("disc_stress", **p, ultimate=[100, "MPa"])


def test_disc_of_constant_stress_is_in_equilibrium() -> None:
    s, w = 400e6, 40000 * 2 * math.pi / 60
    r = run(
        "disc_stress",
        n=[w, "rad/s"],
        D=0.15,
        thickness=0.015,
        rho=8200,
        blade_mass=0.006,
        blades=50,
        design_stress=s,
    )
    q = r["profile"]
    assert len(q) == 5 and q[0]["r"] == 0 and q[-1]["r"] == near(0.075)
    for one, two in itertools.pairwise(q):
        step = 8200 * w**2 * (two["r"] ** 2 - one["r"] ** 2) / 2 / s
        assert math.log(one["thickness"] / two["thickness"]) == near(step, 1e-9)
    assert q[-1]["thickness"] * s * 2 * math.pi * 0.075 == near(50 * 0.006 * w**2 * 0.075)
    assert "no bore" in bad(
        "disc_stress", n=[100, "rpm"], D=1, D_i=0.1, thickness=0.01, design_stress=1e6
    )
    assert "pull of the blades" in bad(
        "disc_stress", n=[100, "rpm"], D=1, thickness=0.01, design_stress=1e6
    )
    assert "blade_mass" in bad("disc_stress", n=[100, "rpm"], D=1, thickness=0.01, blades=3)
    assert "delta_T" in bad("disc_stress", n=[100, "rpm"], D=1, thickness=0.01, expansion=1e-5)


# ------------------------------------------------------------------ nozzle

ROCKET: dict[str, Any] = {
    "thrust": 1000,
    "chamber_pressure": [7, "MPa"],
    "chamber_temperature": [3500, "K"],
    "gamma": 1.22,
    "molar_mass": [22, "g/mol"],
}


def test_nozzle_exhaust_speed_of_the_published_example() -> None:
    r = run("rocket_nozzle", **ROCKET, exit_pressure=[0.1, "MPa"])
    assert r["exhaust_speed_ideal"] == pytest.approx(2802, abs=0.6)


def test_nozzle_conserves_mass_and_momentum() -> None:
    one = {"combustion_efficiency": 1, "nozzle_efficiency": 1}
    r = run("rocket_nozzle", **ROCKET, **one, expansion_ratio=12)
    gas, g = 8.314462618 / 0.022, 1.22
    at, ae = math.pi / 4 * r["throat_diameter"] ** 2, math.pi / 4 * r["exit_diameter"] ** 2
    assert ae / at == near(12)
    te = 3500 / (1 + 0.11 * r["exit_mach"] ** 2)
    ve = r["exit_mach"] * math.sqrt(g * gas * te)
    assert ve == near(r["exhaust_speed_ideal"]) and r["exit_pressure"] / (
        gas * te
    ) * ve * ae == near(r["mass_flow"])
    spread = (1 + math.cos(math.radians(15))) / 2
    assert spread * r["mass_flow"] * ve + (r["exit_pressure"] - 101325) * ae == near(1000)
    assert r["isp"] == near(1000 / G / r["mass_flow"])
    assert r["isp_vacuum"] == near((1000 + 101325 * ae) / G / r["mass_flow"])
    assert r["cone_length"] == near(
        (r["exit_diameter"] - r["throat_diameter"]) / 2 / math.tan(math.radians(15))
    )


def test_nozzle_chamber_split_heat_and_limits() -> None:
    r = run("rocket_nozzle", **ROCKET, mixture_ratio=2.5, L_star=1.0, contraction_ratio=5)
    assert r["oxidizer_flow"] == near(2.5 * r["fuel_flow"]) and r["oxidizer_flow"] + r[
        "fuel_flow"
    ] == near(r["mass_flow"])
    at = math.pi / 4 * r["throat_diameter"] ** 2
    assert r["chamber_volume"] == near(at) and math.pi / 4 * r["chamber_diameter"] ** 2 * r[
        "chamber_length"
    ] == near(at)
    big = run("rocket_nozzle", **{**ROCKET, "thrust": 32000})
    assert r["film_coefficient_throat"] / big["film_coefficient_throat"] == near(
        32**0.1, 1e-9
    )  # Dt^-0.2
    # Bartz in the inch and pound units of the original paper
    dt, pc, cs = big["throat_diameter"] / 0.0254, 7e6 / 6894.757293, big["c_star"] / 0.3048
    cp = 1.22 * 8.314462618 / 0.022 / 0.22 / 4186.8
    pr, mu = 4 * 1.22 / (9 * 1.22 - 5), 46.6e-10 * math.sqrt(22) * (3500 * 1.8) ** 0.6
    sig = 1 / ((0.5 * 773.15 / 3500 * 1.11 + 0.5) ** 0.68 * 1.11**0.12)
    old = (
        0.026 / dt**0.2 * mu**0.2 * cp / pr**0.6 * (pc * 32.174 / cs) ** 0.8 * 2**0.1 * sig
    )  # Btu/(in2 s F)
    assert big["film_coefficient_throat"] == near(old * 1055.056 / 0.0254**2 * 1.8, 2e-3)
    assert "separates" in warned("rocket_nozzle", **ROCKET, expansion_ratio=60)
    assert "speed of sound" in bad("rocket_nozzle", **{**ROCKET, "chamber_pressure": [1.5, "bar"]})
    assert "not both" in bad("rocket_nozzle", **ROCKET, expansion_ratio=5, exit_pressure=1e5)
    assert "L_star" in bad("rocket_nozzle", **ROCKET, contraction_ratio=5)
    space = run("rocket_nozzle", **ROCKET, ambient_pressure=0, expansion_ratio=60)
    assert space["isp"] == near(space["isp_vacuum"])


# ------------------------------------------------------------------ vessels


def test_head_of_the_berkeley_sheet() -> None:
    p: dict[str, Any] = {"p": 1.561e6, "D": 1.36, "S": [20000, "psi"], "joint": 1}
    r = run("vessel_head", **p, crown_radius=1.36, knuckle_radius=0.136)
    assert r["factor"] == pytest.approx(1.541, abs=5e-4) and r[
        "thickness_needed"
    ] * 1e3 == pytest.approx(11.871, abs=0.005)
    assert r["thickness_sheet"] == near(r["thickness_needed"] / 0.9)


@pytest.mark.parametrize(
    ("kind", "extra"),
    [
        ("torispherical", {}),
        ("torispherical", {"crown_radius": 0.8, "knuckle_radius": 0.154}),
        ("ellipsoidal", {"depth": 0.3}),
        ("hemispherical", {}),
    ],
)
def test_volume_of_a_head_by_slices(kind: str, extra: dict[str, float]) -> None:
    r = run("vessel_head", type=kind, p=1e6, D=1.0, S=138e6, **extra)
    h = r["depth"]
    z = np.linspace(0, h, 200001)  # from the base to the top
    if kind == "torispherical":
        big, k = extra.get("crown_radius", 1.0), extra.get("knuckle_radius", 0.1)
        arc = 0.5 - k + np.sqrt(np.clip(k * k - z * z, 0, None))
        cap = np.sqrt(np.clip(big * big - (big - h + z) ** 2, 0, None))
        radius = np.where((z <= k) & (arc >= (0.5 - k) * big / (big - k)), arc, cap)
    else:
        radius = 0.5 * np.sqrt(np.clip(1 - (z / h) ** 2, 0, None))
    assert r["volume"] == near(float(np.trapezoid(math.pi * radius**2, z)), 1e-5)


def test_heads_pressure_back_corrosion_and_flat() -> None:
    for kind in ("torispherical", "ellipsoidal", "hemispherical", "flat"):
        p: dict[str, Any] = {"type": kind, "p": 1e6, "D": 0.5, "S": 138e6, "corrosion": 0.001}
        r = run("vessel_head", **p)
        back = run("vessel_head", **p, thickness=r["thickness_sheet"])
        assert back["pressure_max"] == near(1e6, 1e-9)
        assert run("vessel_head", **p, thickness=r["thickness_sheet"] * 0.95)["ok"] is False
        assert run("vessel_head", **p, thickness=r["thickness_sheet"] * 1.01)["ok"] is True
    ball = run("vessel_head", type="hemispherical", p=1e6, D=0.5, S=138e6, joint=1)
    two = run("vessel_head", type="ellipsoidal", p=1e6, D=0.5, S=138e6, joint=1)
    assert two["thickness_needed"] == near(
        2 * ball["thickness_needed"]
    )  # a 2:1 head is as thick as the cylinder, a ball half
    assert two["thickness_needed"] == pytest.approx(two["thickness_shell"], rel=0.01)
    flat = run("vessel_head", type="flat", p=1e6, D=0.5, S=138e6, joint=1)
    assert (
        flat["thickness_needed"] == near(0.5 * math.sqrt(0.33 * 1e6 / 138e6))
        and flat["volume"] == 0
    )
    assert flat["end_force"] == near(1e6 * math.pi / 16)
    assert "buckles" in warned("vessel_head", p=1e4, D=2, S=138e6)
    assert "type torispherical" in bad(
        "vessel_head", type="flat", p=1e6, D=0.5, S=138e6, crown_radius=0.5
    )
    assert "6 %" in bad("vessel_head", p=1e6, D=0.5, S=138e6, knuckle_radius=0.01)


HOLE: dict[str, Any] = {
    "p": 1e6,
    "S": 138e6,
    "D": 0.5,
    "thickness": mm(5),
    "opening": mm(80),
    "neck_thickness": mm(4),
}


def test_opening_areas() -> None:
    r = run("vessel_opening", **HOLE, weld_leg=mm(4))
    tr, trn = 1e6 * 0.25 / (138e6 - 0.6e6), 1e6 * 0.04 / (138e6 - 0.6e6)
    assert r["area_required"] == near(0.08 * tr) and r["area_shell"] == near(0.08 * (0.005 - tr))
    assert r["area_neck"] == near(2 * (0.004 - trn) * 0.01) and r["area_weld"] == near(16e-6)
    assert r["ok"] is True
    weak = {**HOLE, "thickness": mm(2), "neck_thickness": mm(1)}
    lack = run("vessel_opening", **weak)
    assert lack["ok"] is False and lack["area_missing"] == near(
        lack["area_required"] - lack["area_available"]
    )
    width = lack["limit_from_axis"] - 0.04 - 0.001
    cured = run(
        "vessel_opening",
        **weak,
        pad_width=width,
        pad_thickness=lack["pad_thickness_advised"] * 1.0001,
    )
    assert cured["ok"] is True
    assert "beyond the limit" in warned(
        "vessel_opening", **weak, pad_width=3 * width, pad_thickness=mm(5)
    )
    assert run("vessel_opening", **weak, pad_width=3 * width, pad_thickness=mm(5))[
        "area_pad"
    ] == near(2 * width * 0.005)
    soft = run("vessel_opening", **HOLE, neck_S=69e6)
    assert soft["area_required"] == near(0.08 * tr + 2 * 0.004 * tr * 0.5)
    assert soft["area_shell"] == near(0.08 * (0.005 - tr) - 2 * 0.004 * (0.005 - tr) * 0.5)
    assert "half the vessel" in bad("vessel_opening", **{**HOLE, "opening": 0.3})
    assert "neck alone" in bad("vessel_opening", **{**HOLE, "neck_thickness": mm(0.1)})
    assert "pad_width" in bad("vessel_opening", **HOLE, pad_width=mm(20))


# ------------------------------------------------------------------ shell and tube

LB, FT, IN, BTU = 0.45359237, 0.3048, 0.0254, 1055.056


def f2c(x: float) -> float:
    return (x - 32) / 1.8


def test_kerosene_and_gasoline_of_the_nptel_course() -> None:
    """Course values, read from Kern's charts: Re 11571 and 35668, 53.5 Btu/(h ft2 F), 6.54 and 1.4 psi."""
    k = BTU / 3600 / FT * 1.8
    r = run(
        "shell_tube_exchanger",
        tube={
            "flow": 150000 * LB / 3600,
            "T_in": f2c(75),
            "T_out": f2c(120),
            "rho": 800,
            "mu": 1.6e-3,
            "k": 0.083 * k,
            "cp": 0.48 * 4186.8,
            "fouling": 0.001 / 5.678263,
        },
        shell={
            "flow": 142105 * LB / 3600,
            "T_in": f2c(160),
            "rho": 680,
            "mu": 0.2e-3,
            "k": 0.075 * k,
            "cp": 0.57 * 4186.8,
            "fouling": 0.0005 / 5.678263,
        },
        d_o=IN,
        wall=0.083 * IN,
        length=24 * FT,
        tubes=366,
        passes=6,
        pitch=1.25 * IN,
        layout="square",
        shell_diameter=31 * IN,
        baffle_spacing=15.5 * IN,
        k_wall=70 * k,
    )
    assert r["T_out_shell"] == pytest.approx(f2c(120), abs=0.01)
    assert r["Re_tube"] == pytest.approx(11571, rel=0.02) and r["Re_shell"] == pytest.approx(
        35668, rel=0.03
    )
    assert r["h_shell"] / 5.678263 == pytest.approx(155.3, rel=0.06)
    assert r["h_tube"] / 5.678263 * 0.834 == pytest.approx(117.8, rel=0.20)
    assert r["U"] / 5.678263 == pytest.approx(
        59.75, rel=0.12
    )  # the sum of the coefficients of the page; it prints 53.5
    assert r["dp_tube"] / 6894.757 == pytest.approx(6.54, rel=0.15) and r[
        "dp_shell"
    ] / 6894.757 == pytest.approx(1.4, rel=0.12)


OIL: dict[str, Any] = EXAMPLES["shell_tube_exchanger"][0]


def test_exchanger_balance_and_correction() -> None:
    r = run("shell_tube_exchanger", **OIL)
    assert r["heat"] == near(2 * 4180 * 15) and r["T_out_shell"] == near(
        80 - 2 * 4180 * 15 / 2.5 / 2100
    )
    # effectiveness of one shell with even passes, the closed formula, must give the same heat
    c1, c2 = 2 * 4180, 2.5 * 2100
    lo, cr = min(c1, c2), min(c1, c2) / max(c1, c2)
    ntu, s = r["U"] * r["area_needed"] / lo, math.sqrt(1 + cr * cr)
    eps = 2 / (1 + cr + s * (1 + math.exp(-ntu * s)) / (1 - math.exp(-ntu * s)))
    assert eps * lo * 60 == near(r["heat"], 1e-9)
    assert r["ok"] is True and r["tubes"] % 4 == 0
    less = run("shell_tube_exchanger", **{**OIL, "tubes": r["tubes"] - 4})
    assert less["ok"] is False  # the smallest number that is enough
    assert r["area"] == near(r["tubes"] * math.pi * 0.019 * 2.4)
    one = run("shell_tube_exchanger", **{**OIL, "passes": 1, "tubes": 40})
    assert one["F"] == 1
    d1, d2 = 80 - 35, r["T_out_shell"] - 20
    assert one["lmtd"] == near((d1 - d2) / math.log(d1 / d2))


def test_exchanger_refusals_and_warnings() -> None:
    hot = {**OIL["shell"], "T_out": 60}
    assert "same heat" in bad("shell_tube_exchanger", **{**OIL, "shell": hot})
    assert "two shells" in bad(
        "shell_tube_exchanger", **{**OIL, "tube": {**OIL["tube"], "flow": 0.5, "T_out": 75}}
    )
    assert "counterflow" in bad(
        "shell_tube_exchanger", **{**OIL, "tube": {**OIL["tube"], "T_out": 90}}
    )
    assert "multiple of passes" in bad("shell_tube_exchanger", **OIL, tubes=7)
    assert "not turbulent" in warned("shell_tube_exchanger", **OIL, tubes=400)
    assert "1 or an even" in bad("shell_tube_exchanger", **{**OIL, "passes": 3})


# ------------------------------------------------------------------ electromagnet


def test_magnet_force_gap_and_coil() -> None:
    p: dict[str, Any] = {"pole_area": [4, "cm2"], "gap": mm(0.5), "core_length": 0.15}
    r = run("electromagnet", **p, turns=500, current=1)
    mu0 = 4e-7 * math.pi
    b = 500 * mu0 / (1e-3 + 0.15 * 1.2 / 1500)
    assert r["B_poles"] == near(b) and r["force"] == near(2 * b * b / (2 * mu0) * 4e-4)
    # force = change of the energy in the two gaps when they close by a little, at constant flux
    assert r["B_core"] == near(1.2 * b)
    back = run("electromagnet", **p, force=r["force"])
    assert back["ampere_turns"] == near(500)
    coil = run(
        "electromagnet",
        **p,
        force=r["force"],
        voltage=12,
        turn_length=0.1,
        window_area=[3, "cm2"],
        coil_temperature=20,
        cooling_area=[80, "cm2"],
    )
    wire = math.pi / 4 * coil["wire_diameter"] ** 2
    assert coil["turns"] * coil["current"] == near(500) and coil["resistance"] == near(
        1.724e-8 * 0.1 * coil["turns"] / wire
    )
    assert coil["turns"] * wire <= 0.5 * 3e-4 and coil["power"] == near(12 * coil["current"])
    assert coil["T_coil"] == near(25 + coil["power"] / (12 * 80e-4))
    assert "saturates" in warned("electromagnet", **p, turns=2000, current=2)
    assert "No gap" in warned(
        "electromagnet", pole_area=[4, "cm2"], core_length=0.15, turns=100, current=1
    )
    assert "only with params.voltage" in bad(
        "electromagnet", **p, turns=500, current=1, window_area=1e-4
    )
    assert "Give force" in bad("electromagnet", **p)


# ------------------------------------------------------------------ filter and distances


def test_filter_of_the_schaffner_note() -> None:
    p: dict[str, Any] = {
        "frequency": 180e3,
        "noise_cm": 108,
        "noise_dm": 101,
        "limit": 65,
        "margin": 3,
    }
    common = {k: v for k, v in p.items() if k != "noise_dm"}
    low = run("mains_filter", **p, L_cm=1e-3, L_dm=6.3e-6)
    assert (low["attenuation_dm"], low["attenuation_cm"]) == (39, 46)
    assert low["corner_dm"] == pytest.approx(19e3, rel=0.01) and low["corner_cm"] == pytest.approx(
        12.7e3, rel=0.01
    )
    assert low["C_x"] == pytest.approx(5.6e-6, rel=0.02) and low["C_y"] == pytest.approx(
        79e-9, rel=0.02
    )
    high = run("mains_filter", **p, L_cm=3e-3, L_dm=22.2e-6)
    assert high["C_x"] == pytest.approx(1.6e-6, rel=0.03) and high["C_y"] == pytest.approx(
        26e-9, rel=0.02
    )
    for cy, amps in ((33e-9, 2.6e-3), (100e-9, 7.9e-3)):
        assert run("mains_filter", **common, L_cm=1e-3, C_y=cy)["leakage_current"] == pytest.approx(
            amps, rel=0.01
        )
    assert low["leakage_ok"] is False and high["leakage_ok"] is True
    cured = run("mains_filter", **common, L_cm=low["L_cm_needed"])
    assert cured["leakage_current"] == near(3.5e-3)
    same = run("mains_filter", **p, L_cm=1e-3, L_dm=6.3e-6, C_x=low["C_x"], C_y=low["C_y"])
    assert same["attenuation_cm_real"] == near(46) and same["attenuation_dm_real"] == near(39)
    r = run(
        "mains_filter", frequency=180e3, attenuation_dm=39, L_dm=6.3e-6, C_x=1e-6, discharge_time=1
    )
    assert 250 * math.exp(-1 / (r["discharge_resistor"] * 1e-6)) == near(250 / math.e)
    assert r["discharge_power"] == near(250**2 / 1e6)
    assert "already below" in bad("mains_filter", frequency=180e3, noise_cm=50, limit=65, L_cm=1e-3)
    assert "L_dm is missing" in bad("mains_filter", **p, L_cm=1e-3)


def test_insulation_distances_of_the_printed_tables() -> None:
    base: dict[str, Any] = {
        "insulation": "basic",
        "mains_voltage": 230,
        "overvoltage_category": "II",
    }
    for group, want in (("I", 2.0), ("II", 2.8), ("III", 4.0)):
        assert run("insulation_distance", voltage=400, material_group=group, **base)[
            "creepage"
        ] == near(want / 1e3)
    both = run(
        "insulation_distance",
        voltage=400,
        material_group="III",
        **{**base, "insulation": "reinforced"},
    )
    assert both["creepage"] == near(8e-3)  # the paper: 8 mm
    assert both["clearance"] == near(3e-3)  # 2.5 kV goes up to 4 kV
    assert run("insulation_distance", voltage=400, **base)["clearance"] == near(1.5e-3)
    assert run("insulation_distance", voltage=800, pollution=1, **base)["creepage"] == near(2.4e-3)
    mid = run("insulation_distance", voltage=250, material_group="I", **base)["creepage"]
    assert 1.25e-3 <= mid <= 1.5e-3  # never below the row of the standard
    least = run(
        "insulation_distance",
        voltage=40,
        material_group="I",
        **{**base, "overvoltage_category": "III"},
    )
    assert least["creepage"] == least["clearance"] == near(3e-3)  # never less than through the air
    for peak, where in ((400, 2.5), (150, 0.6), (4000, 20), (1000, 5)):
        r = run("insulation_distance", voltage=100, peak_voltage=peak, **base)
        assert r["board_external"] == near(where / 1e3)
    assert run("insulation_distance", voltage=230, **base)["board_external"] == near(
        2.5e-3
    )  # 325 V of peak
    assert run("insulation_distance", voltage=100, impulse=1500, insulation="basic")[
        "clearance"
    ] == near(0.5e-3)
    assert run("insulation_distance", voltage=100, impulse=1500)["clearance"] == near(1.5e-3)
    short = run(
        "insulation_distance",
        voltage=250,
        **base,
        available_creepage=mm(2),
        available_clearance=mm(2),
    )
    assert short["creepage_ok"] is False and short["clearance_ok"] is True
    assert "Degree 3" in bad("insulation_distance", voltage=230, pollution=3, **base)
    assert "2000 m" in bad("insulation_distance", voltage=230, altitude=3000, **base)
    assert "needs the table" in bad(
        "insulation_distance", voltage=230, mains_voltage=400, overvoltage_category="IV"
    )


# ------------------------------------------------------------------ loudspeaker


def response(f: float, fs: float, qts: float, vas: float, vb: float, fb: float, ql: float) -> float:
    """Vented box as two coupled oscillators in air, no formula of the operation: volume speed out of box and port."""
    w, s = 2 * math.pi * f, 2j * math.pi * f
    ws, wb = 2 * math.pi * fs, 2 * math.pi * fb
    # volumes displaced by cone x, port y and leak z push on the same air spring kb; mass of the cone 1
    kb = ws * ws * vas / vb
    cone = s * s + ws / qts * s + ws * ws
    mp = kb / wb**2  # mass of the port, tuned to the box
    loss = ql * kb / wb  # leak of the box: pressure over volume speed
    a = np.array(
        [[cone + kb, kb, kb], [kb, mp * s * s + kb, kb], [kb, kb, loss * s + kb]], dtype=complex
    )
    x, y, z = np.linalg.solve(a, np.array([1, 0, 0], dtype=complex))
    return abs((x + y + z) * w * w)


@pytest.mark.parametrize(("qts", "ql"), [(0.25, 7.0), (0.35, 7.0), (0.4, 7.0), (0.38, 1e6)])
def test_vented_box_against_coupled_oscillators(qts: float, ql: float) -> None:
    r = run("speaker_box", type="vented", f_s=35, Q_ts=qts, V_as=[35, "L"], Q_l=ql)
    args = (35.0, qts, 0.035, r["volume"], r["tuning"], ql)
    far = response(1e5, *args)
    assert response(r["f3"], *args) / far == near(math.sqrt(0.5), 1e-3)
    levels = [response(f, *args) / far for f in np.geomspace(5, 5000, 400)]
    assert max(levels) < 1.0005  # flat
    assert r["peak"] < 0.01


def test_butterworth_box_without_losses() -> None:
    r = run("speaker_box", type="vented", f_s=40, Q_ts=0.38268, V_as=[50, "L"], Q_l=1e9)
    assert (
        r["compliance_ratio"] == near(math.sqrt(2), 1e-3)
        and r["tuning"] == near(40, 1e-3)
        and r["f3"] == near(40, 1e-3)
    )


def test_sealed_box_and_port() -> None:
    r = run("speaker_box", f_s=35, Q_ts=0.38, V_as=[35, "L"])
    assert r["f3"] == near(r["resonance"]) and r["resonance"] == near(35 * math.sqrt(0.5) / 0.38)
    for vb in (0.004, 0.02):
        s = run("speaker_box", f_s=35, Q_ts=0.38, V_as=[35, "L"], volume=vb)
        q = s["Q_tc"]
        assert q == near(0.38 * math.sqrt(1 + 0.035 / vb))

        def level(f: float, q: float = q, s: dict[str, Any] = s) -> float:
            x = f / s["resonance"]
            return x * x / math.hypot(1 - x * x, x / q)

        assert level(s["f3"]) == near(math.sqrt(0.5))
        assert 10 ** (s["peak"] / 20) == near(
            max(1.0, *(level(f) for f in np.linspace(10, 2000, 200001))), 1e-6
        )
    v = run(
        "speaker_box",
        type="vented",
        f_s=35,
        Q_ts=0.35,
        V_as=[35, "L"],
        port_diameter=mm(70),
        S_d=[130, "cm2"],
        x_max=mm(4),
    )
    area = math.pi / 4 * 0.07**2
    tuned = (
        343.2 / (2 * math.pi) * math.sqrt(area / (v["volume"] * (v["port_length"] + 0.732 * 0.07)))
    )
    assert tuned == near(v["tuning"]) and v["port_volume"] == near(area * v["port_length"])
    assert v["port_speed"] == near(2 * math.pi * v["tuning"] * 130e-4 * 4e-3 / area)
    assert "sealed box" in bad("speaker_box", type="vented", f_s=35, Q_ts=0.6, V_as=0.035)
    assert "booming" in warned(
        "speaker_box", type="vented", f_s=35, Q_ts=0.5, V_as=0.035, volume=0.03, tuning=40
    )
    assert "only raises" in bad("speaker_box", f_s=35, Q_ts=0.8, V_as=0.035)
    assert "larger port_diameter" in bad(
        "speaker_box", type="vented", f_s=35, Q_ts=0.35, V_as=0.035, port_diameter=mm(5)
    )


# ------------------------------------------------------------------ carburettor


def test_jet_of_the_published_page() -> None:
    r = run("carburettor_jets", air_flow=0.030, pressure_drop=3000, afr=14.7, lift=0)
    assert r["jet_diameter"] * 1e3 == pytest.approx(1.3273, abs=1e-4)
    assert r["fuel_volume_flow"] * 6e7 == pytest.approx(165.47, abs=0.01)


def test_venturi_by_isentropic_flow() -> None:
    p: dict[str, Any] = {"displacement": [125, "cm3"], "n": [8000, "rpm"], "venturi": mm(22)}
    r = run("carburettor_jets", **p)
    rho = 101325 / 287.05 / 293.15
    assert r["air_flow"] == near(125e-6 * 8000 / 120 * 0.85 * rho)
    assert run("carburettor_jets", **p, strokes=2)["air_flow"] == near(2 * r["air_flow"])
    ratio = 1 - r["pressure_drop"] / 101325
    throat = rho * ratio ** (1 / 1.4) * r["air_speed"] * math.pi / 4 * 0.022**2 * 0.85
    assert throat == near(r["air_flow"], 1e-9)
    t = 293.15 - r["air_speed"] ** 2 / 2 / (3.5 * 287.05)
    assert (t / 293.15) ** 3.5 == near(ratio, 1e-9)
    strong = run("carburettor_jets", **p, signal_gain=4, lift=0)
    plain = run("carburettor_jets", **p, lift=0)
    assert strong["jet_diameter"] == near(plain["jet_diameter"] / math.sqrt(2))
    assert r["jet_number_rule"] == near(4.2 * 22)
    assert "smaller: near" in warned("carburettor_jets", **p)
    thin = run("carburettor_jets", **p, p_air=[0.8, "bar"], lift=0)
    assert thin["jet_diameter"] < plain["jet_diameter"]  # a mountain wants a smaller jet
    assert "speed of sound" in bad("carburettor_jets", **{**p, "venturi": mm(5)})
    assert "only with params.displacement" in bad("carburettor_jets", air_flow=0.01, strokes=4)
    size = run("carburettor_jets", displacement=[125, "cm3"], n=[8000, "rpm"], air_speed=90)
    assert size["air_speed"] == 90 and size["pressure_drop"] == near(rho * 8100 / 2)


# ------------------------------------------------------------------ reducers

CYCLO: dict[str, Any] = {
    "pins": 12,
    "pin_circle": mm(80),
    "pin_diameter": mm(8),
    "eccentricity": mm(2),
    "width": mm(10),
    "torque": 50,
}


def test_disc_profile_rolls_on_all_the_pins() -> None:
    """The disc turned by any angle touches every pin and enters none."""
    r = run("cycloidal_drive", **CYCLO, points=200)
    assert r["ratio"] == 11 and len(r["profile"]) == 200
    lobe = np.array(r["profile"])
    turn = lambda a: np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])  # noqa: E731
    disc = np.concatenate([lobe @ turn(2 * math.pi * k / 11).T for k in range(11)])
    for angle in (0.0, 0.7, 2.9):
        placed = disc @ turn(-angle / 11).T + 0.002 * np.array([math.cos(angle), math.sin(angle)])
        for i in range(12):
            pin = 0.04 * np.array([math.cos(2 * math.pi * i / 12), math.sin(2 * math.pi * i / 12)])
            gap = np.min(np.hypot(*(placed - pin).T))
            assert 0.004 - 1e-9 <= gap <= 0.004 + 3e-6, (angle, i, gap)


def test_cycloidal_forces_balance() -> None:
    r = run(
        "cycloidal_drive",
        **CYCLO,
        output_pins=6,
        output_circle=mm(45),
        output_pin_diameter=mm(6),
        n=[1500, "rpm"],
    )
    # virtual work: the eccentric carries torque_in = F_t e, the whole ring reaction gives torque (1 + 1/i)
    ideal_in = 50 / 11 / 2  # one disc
    assert r["eccentric_force"] * 0.002 > ideal_in  # its tangential part alone does the work
    # pins all equal and at the largest arm would be the least possible; the worst is above it
    assert r["pin_force"] > 25 / (11 * 0.002) / 6
    # the loads found by minimising the sum of squares under the torque give the same worst pin
    worst = 0.0
    for s in range(24):
        th = 2 * math.pi / 12 * s / 24
        c = 0.002 * np.array([math.cos(th), math.sin(th)])
        arms = []
        for i in range(12):
            pin = 0.04 * np.array([math.cos(2 * math.pi * i / 12), math.sin(2 * math.pi * i / 12)])
            u = (12 * c - pin) / np.hypot(*(12 * c - pin))
            lever = pin - c
            arms.append(lever[0] * u[1] - lever[1] * u[0])
        push = np.clip(arms, 0, None)
        force, *_ = np.linalg.lstsq(push.reshape(1, -1), np.array([25.0]), rcond=None)
        worst = max(worst, float(force.max()))
    assert r["pin_force"] == near(worst, 1e-9)
    assert r["output_pin_force"] == near(4 * 25 / (6 * 0.0225)) and r["output_hole"] == near(0.01)
    assert r["torque_in"] == near(50 / 11 / 0.85) and r["n_out"] == near(1500 / 11)
    wide = run("cycloidal_drive", **{**CYCLO, "width": mm(40)})
    assert wide["contact_pressure"] == near(r["contact_pressure"] / 2)
    assert r["shortening"] == near(0.6)


def test_cycloidal_limits() -> None:
    assert "loops" in bad("cycloidal_drive", **{**CYCLO, "eccentricity": mm(3.4)})
    assert "touch each other" in bad("cycloidal_drive", **{**CYCLO, "pin_diameter": mm(21)})
    assert "cut into the lobes" in bad(
        "cycloidal_drive", **{**CYCLO, "eccentricity": mm(3), "pin_diameter": mm(14)}
    )
    assert "One disc shakes" in warned("cycloidal_drive", **CYCLO, discs=1)
    assert "above what" in warned("cycloidal_drive", **CYCLO, contact_allowable=[300, "MPa"])
    assert "do not fit" in warned(
        "cycloidal_drive", **CYCLO, output_pins=6, output_circle=mm(66), output_pin_diameter=mm(8)
    )
    assert "only with params.output_pins" in bad("cycloidal_drive", **CYCLO, output_circle=mm(40))


def test_strain_wave_selection_example_of_the_maker() -> None:
    p: dict[str, Any] = EXAMPLES["strain_wave_gear"][0]
    r = run("strain_wave_gear", **p)
    assert r["torque_average"] == pytest.approx(319, abs=1)
    assert r["speed_out_average"] == pytest.approx(12.0, abs=0.05) and r[
        "speed_in_average"
    ] == pytest.approx(1440, rel=0.003)
    assert r["speed_in_max"] == near(1680)
    assert r["life_L50"] == pytest.approx(38054, rel=0.01) and r["life_L10"] == near(
        r["life_L50"] / 5
    )
    good = run(
        "strain_wave_gear",
        **p,
        average_limit=451,
        peak_limit=617,
        momentary_limit=1180,
        momentary_torque=500,
        life_wanted=30000,
    )
    assert good["ok"] is True
    for key, value in (("average_limit", 300), ("peak_limit", 390), ("life_wanted", 50000)):
        assert run("strain_wave_gear", **p, **{key: value})["ok"] is False
    assert run("strain_wave_gear", **p, momentary_limit=400, momentary_torque=500)["ok"] is False
    teeth = run(
        "strain_wave_gear", teeth_flex=200, teeth_circular=202, cycle=p["cycle"], rated_torque=294
    )
    assert teeth["ratio"] == 100  # Wikipedia, strain wave gearing
    assert run("strain_wave_gear", **p, stiffness=1e5)["windup"] == near(
        math.degrees(400 / 1e5) * 60
    )
    assert "momentary_torque" in bad("strain_wave_gear", **p, momentary_limit=3)


# ------------------------------------------------------------------ extensions


def test_aluminium_cables() -> None:
    def amps(**p: Any) -> float:
        return run("cable_ampacity", material="aluminium", **p)["ampacity_table"]

    assert amps(section=50, method="B1") == 104 and amps(section=50, method="A2") == 78
    assert amps(section=95, method="D2", insulation="xlpe", conductors=2) == 204
    assert amps(section=300, method="E", insulation="xlpe") == 471
    assert run("cable_ampacity", material="aluminium", current=10, method="C")["section_mm2"] == 16
    assert "one of 16, 25" in bad("cable_ampacity", material="aluminium", section=10)
    assert "only for pvc" in bad(
        "cable_ampacity", material="aluminium", section=50, method="A1", insulation="xlpe"
    )
    assert "terminals" in warned("cable_ampacity", material="aluminium", section=50)
    assert (
        run("cable_ampacity", section=50, method="B1")["ampacity_table"] == 134
    )  # copper as before


def test_pair_of_tracks() -> None:
    p: dict[str, Any] = {"width": mm(0.3), "height": mm(0.2), "eps_r": 4.3}
    z = run("track_impedance", **p)["impedance"]
    r = run("track_impedance", **p, spacing=mm(0.2))
    assert r["Z_diff"] == near(2 * z * (1 - 0.48 * math.exp(-0.96)))
    assert run("track_impedance", **p, Z_diff=r["Z_diff"])["spacing"] == near(2e-4)
    assert "a pair goes from" in bad("track_impedance", **p, Z_diff=200)
    assert "only for microstrip" in bad("track_impedance", type="stripline", **p, spacing=mm(0.2))


# ------------------------------------------------------------------ details found by changing the formulas on purpose


def test_turbine_details() -> None:
    r = run("turbine_stage", **STAGE, reaction=0.7, nozzle_efficiency=0.9)
    cp = 1.33 * 8.314462618 / 0.02897 / 0.33
    fall = 1 - r["c2"] ** 2 / 2 / cp / 0.9 / 1173.15
    assert r["p2"] == near(4e5 * fall ** (1.33 / 0.33))
    s3 = r["axial_speed"] * math.tan(math.radians(r["exit_swirl_angle"]))
    t03 = r["T0_out"] + 273.15
    t3 = t03 - (r["axial_speed"] ** 2 + s3**2) / 2 / cp
    assert r["p3"] == near(r["p0_out"] * (t3 / t03) ** (1.33 / 0.33), 1e-9)


def test_wheel_details() -> None:
    r = run(
        "radial_impeller", machine="compressor", mass_flow=0.1, pressure_ratio=2, n=[90000, "rpm"]
    )
    rho = 101325 / (8.314462618 / 0.02897 * 288.15)
    area = math.pi / 4 * r["eye_diameter"] ** 2
    assert r["eye_speed"] * area * 0.9 * rho == near(0.1)
    p = run("radial_impeller", flow=[60, "m3/h"], head=30, n=[2900, "rpm"])
    w1 = math.hypot(p["eye_speed"], math.pi * p["eye_diameter"] * 2900 / 60)
    assert p["npsh_required"] == near((1.1 * p["eye_speed"] ** 2 + 0.25 * w1**2) / 2 / G)
    d2, d1 = p["outlet_diameter"], p["eye_diameter"]
    want = 6.5 * (d2 + d1) / (d2 - d1) * math.sin(math.radians((p["inlet_blade_angle"] + 25) / 2))
    assert p["blades_advised"] == near(want)


def test_growth_and_burst_of_a_disc_with_a_bore() -> None:
    w = 3000.0
    p: dict[str, Any] = {
        "n": [w, "rad/s"],
        "D": 0.2,
        "D_i": 0.04,
        "thickness": 0.012,
        "rho": 8000,
        "E": 2e11,
    }
    r = run("disc_stress", **p, blade_mass=0.01, blades=40)
    a, b, q, c, nu = 0.02, 0.1, r["rim_pull"], 8000 * w * w, 0.3
    # Lame constants from the two edges: s_r = A - B/r^2 - (3 + v)/8 c r^2
    k = (3 + nu) / 8 * c
    big = (q + k * b * b - k * a * a) / (1 / a**2 - 1 / b**2)
    const = big / a**2 + k * a * a
    hoop = const + big / b**2 - (1 + 3 * nu) / 8 * c * b * b
    assert r["rim_hoop"] == near(hoop, 1e-9) and r["rim_growth"] == near(
        b * (hoop - nu * q) / 2e11, 1e-9
    )
    x = np.linspace(a, b, 200001)
    mean = float(np.trapezoid(const + big / x**2 - (1 + 3 * nu) / 8 * c * x * x, x)) / (b - a)
    assert r["mean_hoop"] == near(mean, 1e-8)


def test_nozzle_losses_of_combustion() -> None:
    full = run("rocket_nozzle", **ROCKET, combustion_efficiency=1)
    part = run("rocket_nozzle", **ROCKET, combustion_efficiency=0.9)
    assert part["isp"] == near(0.9 * full["isp"]) and part["throat_diameter"] == near(
        full["throat_diameter"]
    )


def test_vessel_details() -> None:
    worn = run("vessel_head", p=1e6, D=0.5, S=138e6, joint=1, corrosion=0.002)
    as_new = run("vessel_head", p=1e6, D=0.504, S=138e6, joint=1)
    assert worn["thickness_needed"] == near(as_new["thickness_needed"])
    assert worn["thickness_shell"] == near(as_new["thickness_shell"] + 0.002)
    tight = {**HOLE, "opening": mm(15), "neck_thickness": mm(10)}
    r = run("vessel_opening", **tight)
    tr = r["thickness_needed"]
    assert r["area_shell"] == near(
        2 * (0.005 + 0.010) * (0.005 - tr)
    )  # a thick neck on a small hole
    assert r["limit_height"] == near(2.5 * 0.005) and r["limit_from_axis"] == near(0.0075 + 0.015)


def test_exchanger_details() -> None:
    from oce_math_mcp.tools.eng_vessel_parts import _tube_nusselt  # pyright: ignore[reportPrivateUsage]

    assert _tube_nusselt(2300, 5)[0] == 3.66
    for re in (2300.0, 4000.0):  # no jump between the three laws
        assert _tube_nusselt(re - 1e-6, 5)[0] == near(_tube_nusselt(re + 1e-6, 5)[0], 1e-6)
    r = run("shell_tube_exchanger", **OIL, tubes=40, pitch=mm(25), k_wall=16)
    deq = 2 * math.sqrt(3) * 0.025**2 / (math.pi * 0.019) - 0.019
    assert r["Re_shell"] == near(r["speed_shell"] * 840 * deq / 0.006)
    di = 0.019 - 0.0033
    parts = (
        0.019 / di / r["h_tube"]
        + 2e-4 * 0.019 / di
        + 0.019 * math.log(0.019 / di) / 32
        + 2e-4
        + 1 / r["h_shell"]
    )
    assert r["U"] == near(1 / parts)


def test_contact_pressure_of_the_cycloidal_disc() -> None:
    """Highest Hertz pressure with the radius of the lobe measured on the profile, where each pin touches."""
    r = run("cycloidal_drive", **CYCLO)
    a = np.linspace(0, 2 * math.pi, 400001)
    x, y = 0.04 * np.cos(a) - 0.002 * np.cos(12 * a), 0.04 * np.sin(a) - 0.002 * np.sin(12 * a)
    dx, dy = np.gradient(x, a), np.gradient(y, a)
    size = np.hypot(dx, dy)
    px, py = x - 0.004 * dy / size, y + 0.004 * dx / size  # the disc
    gx, gy = np.gradient(px, a), np.gradient(py, a)
    radius = np.hypot(gx, gy) ** 3 / (gx * np.gradient(gy, a) - gy * np.gradient(gx, a))
    top = 0.0
    for s in range(24):
        th = 2 * math.pi / 12 * s / 24
        c = 0.002 * np.array([math.cos(th), math.sin(th)])
        back = th / 11
        m = np.array([[math.cos(back), -math.sin(back)], [math.sin(back), math.cos(back)]])
        rows = []
        for i in range(12):
            pin = 0.04 * np.array([math.cos(2 * math.pi * i / 12), math.sin(2 * math.pi * i / 12)])
            u = (12 * c - pin) / np.hypot(*(12 * c - pin))
            lever = pin - c
            arm = lever[0] * u[1] - lever[1] * u[0]
            if arm > 0:
                seen = m @ lever  # the pin in the frame of the disc
                k = int(np.argmin(np.hypot(px - seen[0], py - seen[1])))
                assert abs(float(np.hypot(px[k] - seen[0], py[k] - seen[1])) - 0.004) < 1e-7
                rows.append((arm, float(radius[k])))
        total = sum(q[0] ** 2 for q in rows)
        for arm, lobe in rows:
            force = 25 * arm / total
            top = max(
                top,
                math.sqrt(force * 206e9 / (2 * 0.91) * (1 / 0.004 + 1 / lobe) / (math.pi * 0.01)),
            )
    assert r["contact_pressure"] == near(top, 2e-3)


def test_duty_of_the_coil_and_long_port() -> None:
    p: dict[str, Any] = {**EXAMPLES["electromagnet"][0], "duty": 0.25}
    half = run("electromagnet", **p)
    full = run("electromagnet", **{**p, "duty": 1})
    assert half["T_coil"] - 25 == near((full["T_coil"] - 25) / 4)
    box: dict[str, Any] = {"type": "vented", "f_s": 35, "Q_ts": 0.35, "V_as": [35, "L"]}
    assert "as long as the box" in warned("speaker_box", **box, port_diameter=mm(80))
    assert "as long as the box" not in warned("speaker_box", **box, port_diameter=mm(50))
