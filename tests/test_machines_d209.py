"""Strength, vibration, machines and processes of the handbooks (D209), each compared with another way to the same number."""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp
from scipy.stats import binom

from oce_math_mcp.tools import eng_shopfloor as shop
from oce_math_mcp.tools.eng_steam import sat_p, solve_T, state_pT
from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v067.json").read_text(encoding="utf-8"))
G = 9.80665


def mm(x: float) -> list[Any]:
    return [x, "mm"]


def rpm(x: float) -> list[Any]:
    return [x, "rpm"]


def deg(x: float) -> list[Any]:
    return [x, "C"]


def full(op: str, **p: Any) -> dict[str, Any]:
    r = call("eng_calc", operation=op, params=p)
    assert r["ok"], r["error"]
    return r


def run(op: str, **p: Any) -> dict[str, Any]:
    return full(op, **p)["result"]


def bad(op: str, **p: Any) -> str:
    r = call("eng_calc", operation=op, params=p)
    assert not r["ok"], r
    return r["error"]["message"]


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples(op: str) -> None:
    for p in EXAMPLES[op]:
        r = full(op, **p)
        assert r["formatted"] and r["formula_used"] and r["warnings"]
        assert r["result"].get("ok", True) is True, r["formatted"]


# ------------------------------------------------------------------ strength


def test_curved_beam_against_elasticity() -> None:
    # exact ring sector under a pure moment (Golovin), rectangle 1 thick
    a, b, m = 0.05, 0.10, 100.0
    k = b / a
    n = (k * k - 1) ** 2 - 4 * k * k * math.log(k) ** 2

    r = run("curved_beam", r_inner=a, h=b - a, b=1.0, M=m)
    rn = 0.05 / math.log(2)
    assert r["r_neutral"] == NEAR(rn) and r["r_centroid"] == NEAR(0.075)
    for where, value in ((a, r["stress_inside"]), (b, r["stress_outside"])):
        assert value == NEAR(m * (rn - where) / (0.05 * (0.075 - rn) * where))
    # at the inner face, where Winkler is within 2 %
    inner = 4 * m / (a * a * n) * (2 * k * k * math.log(k) - (k * k - 1))
    assert abs(inner) == NEAR(abs(r["stress_inside"]), rel=0.02)


def test_curved_sections() -> None:
    round_ = run("curved_beam", shape="circle", r_inner=mm(40), d=mm(20), F=1000)
    rc = 0.05
    assert round_["r_neutral"] == NEAR((rc + math.sqrt(rc**2 - 0.01**2)) / 2) and round_[
        "area"
    ] == NEAR(math.pi * 1e-4)
    # load through the centre of the curve: moment F rc
    e = rc - round_["r_neutral"]
    assert round_["stress_inside"] == NEAR(
        1000 / (math.pi * 1e-4) * (1 + rc * (round_["r_neutral"] - 0.04) / (e * 0.04))
    )
    t = run("curved_beam", shape="T", r_inner=mm(50), h=mm(80), b=mm(60), web=mm(15), flange_h=mm(15), F=8000, arm=mm(300), strength=[355, "MPa"])  # fmt: skip  # noqa: E501
    area = 0.06 * 0.015 + 0.015 * 0.065
    rn = area / (0.06 * math.log(65 / 50) + 0.015 * math.log(130 / 65))
    assert t["area"] == NEAR(area) and t["r_neutral"] == NEAR(rn) and t["safety"] == NEAR(355e6 / max(abs(t["stress_inside"]), abs(t["stress_outside"])))  # fmt: skip  # noqa: E501
    wedge = run(
        "curved_beam", shape="trapezoid", r_inner=mm(40), h=mm(60), b=mm(45), b_outer=mm(20), M=500
    )
    assert wedge["r_centroid"] == NEAR(0.04 + 0.06 / 3 * (0.045 + 0.04) / 0.065) and wedge[
        "area"
    ] == NEAR(0.06 * 0.0325)
    # a large radius is a straight beam
    flat = run("curved_beam", r_inner=50, h=mm(50), b=mm(20), M=500)
    assert flat["stress_inside"] == NEAR(500 / (0.02 * 0.05**2 / 6), rel=1e-3) and flat[
        "curve_factor"
    ] == NEAR(1, abs=1e-3)
    assert "Give M" in bad("curved_beam", r_inner=1, h=1, b=1) and "web not wider" in bad("curved_beam", shape="T", r_inner=1, h=1, b=1, web=2, flange_h=0.1, M=1)  # fmt: skip  # noqa: E501
    assert not run(
        "curved_beam", r_inner=mm(40), h=mm(20), b=mm(20), F=5000, strength=[100, "MPa"]
    )["ok"]


def test_plate_buckling_by_energy() -> None:
    a, b, t, e, nu = 0.6, 0.3, 0.004, 210e9, 0.3
    d = e * t**3 / 12 / (1 - nu**2)
    r = run("plate_buckling", a=a, b=b, t=t, E=e)
    # one sine across, m along: the plate takes the cheapest
    work = min(
        d * math.pi**2 * ((m / a) ** 2 + 1 / b**2) ** 2 / (m / a) ** 2 / t for m in range(1, 9)
    )
    assert r["critical_stress"] == NEAR(work)
    # shear by Ritz with many double sines
    modes = [(m, n) for m in range(1, 13) for n in range(1, 13)]
    stiff = np.diag(
        [d * a * b / 4 * math.pi**4 * ((m / a) ** 2 + (n / b) ** 2) ** 2 for m, n in modes]
    )
    shear = np.zeros((len(modes), len(modes)))
    for i, (m, n) in enumerate(modes):
        for j, (p, q) in enumerate(modes):
            if (m + p) % 2 and (n + q) % 2:
                shear[i, j] = 8 * t * m * n * p * q / ((m * m - p * p) * (q * q - n * n))
    top = np.abs(np.linalg.eigvals(np.linalg.solve(stiff, shear))).max()
    assert r["critical_shear"] == NEAR(1 / top, rel=0.04)
    both = run(
        "plate_buckling",
        a=a,
        b=b,
        t=t,
        E=e,
        stress=60e6,
        shear=30e6,
        bending=100e6,
        **{"yield": 235e6},
    )
    f = both["safety"]
    assert f * 60e6 / r["critical_stress"] + (f * 100e6 / r["critical_bending"]) ** 2 + (f * 30e6 / r["critical_shear"]) ** 2 == NEAR(1)  # fmt: skip  # noqa: E501
    lam = math.sqrt(235e6 / r["critical_stress"])
    assert both["slenderness"] == NEAR(lam) and both["effective_width"] == NEAR(b * (1 - 0.22 / lam) / lam) and both["ultimate_force"] == NEAR(both["effective_width"] * t * 235e6)  # fmt: skip  # noqa: E501
    assert run("plate_buckling", a=3, b=0.3, t=t, E=e, edges="one_free")["k"] == NEAR(0.435) and run("plate_buckling", a=3, b=0.3, t=t, E=e, edges="clamped")["k"] == NEAR(6.97)  # fmt: skip  # noqa: E501
    assert run("plate_buckling", a=0.15, b=0.3, t=t, E=e)["k"] == NEAR(6.25) and not run("plate_buckling", a=a, b=b, t=t, E=e, stress=120e6)["ok"]  # fmt: skip  # noqa: E501
    assert run("plate_buckling", a=a, b=b, t=0.02, E=e, **{"yield": 235e6})[
        "effective_width"
    ] == NEAR(b)


def test_cylinder_buckling() -> None:
    p = dict(D=1.0, t=mm(5), length=2.0, E=210e9)
    r = run("cylinder_buckling", p_external=1e5, F=50e3, M=2e4, T=1e4, **p)
    ideal = 210e9 * 0.005 / 0.5 / math.sqrt(3 * 0.91)
    assert r["ideal_stress"] == NEAR(ideal) and r["axial_stress"] / ideal == NEAR(
        1 - 0.901 * (1 - math.exp(-10 / 16))
    )
    assert r["critical_force"] == NEAR(r["axial_stress"] * math.pi * 0.005) and r["critical_moment"] == NEAR(r["bending_stress"] * math.pi * 0.25 * 0.005)  # fmt: skip  # noqa: E501
    # von Mises for outside pressure: least over the lobes, no more than 12 % from Windenburg and Trilling

    def mises(n: int) -> float:
        k = (math.pi * 0.5 / 2.0) ** 2
        thin = 0.005 / 0.5
        return (
            210e9
            * thin
            / (n * n - 1 + k / 2)
            * (1 / (n * n / k + 1) ** 2 + thin**2 / 12 / 0.91 * (n * n - 1 + k) ** 2)
        )

    assert r["critical_pressure"] == NEAR(min(mises(n) for n in range(2, 12)), rel=0.12)
    use = (
        50e3 / r["critical_force"]
        + 2e4 / r["critical_moment"]
        + 1e5 / r["critical_pressure"]
        + (1e4 / r["critical_torque"]) ** 2
    )
    assert r["use"] == NEAR(use) and r["ok"]
    long = run("cylinder_buckling", **{**p, "length": 200})
    assert long["critical_pressure"] == NEAR(2 * 210e9 / 0.91 * 0.005**3)
    z = 4 / (0.5 * 0.005) * math.sqrt(0.91)
    assert r["critical_torque"] == NEAR(0.5695 * z**0.75 * math.pi**2 * 210e9 / (12 * 0.91) * (0.0025) ** 2 * 2 * math.pi * 0.25 * 0.005)  # fmt: skip  # noqa: E501
    assert (
        "below 10 t" in bad("cylinder_buckling", **{**p, "t": 0.1})
        and not run("cylinder_buckling", p_external=4e5, **p)["ok"]
    )
    assert run("cylinder_buckling", **{"yield": 235e6}, **p)["yield_rules"] is True


def test_plastic_beam() -> None:
    fy = {"yield": 235e6}
    i = run("plastic_beam", shape="I", b=mm(100), h=mm(200), web=mm(5.6), flange=mm(8.5), **fy)
    half = quad(lambda y: y * (0.1 if y > 0.0915 else 0.0056), 0, 0.1, points=[0.0915])[0]
    inertia = (
        2 * quad(lambda y: y * y * (0.1 if y > 0.0915 else 0.0056), 0, 0.1, points=[0.0915])[0]
    )
    assert i["plastic_modulus"] == NEAR(2 * half) and i["elastic_modulus"] == NEAR(inertia / 0.1) and i["plastic_moment"] == NEAR(2 * half * 235e6)  # fmt: skip  # noqa: E501
    tube = run("plastic_beam", shape="tube", d=mm(60), d_inner=mm(50), **fy)
    assert tube["plastic_modulus"] == NEAR((0.06**3 - 0.05**3) / 6) and run("plastic_beam", shape="circle", d=mm(60), **fy)["shape_factor"] == NEAR(16 / (3 * math.pi))  # fmt: skip  # noqa: E501
    r = dict(shape="rectangle", b=mm(20), h=mm(40), length=3.0, **fy)
    mp = 0.02 * 0.04**2 / 4 * 235e6
    assert run("plastic_beam", b=mm(20), h=mm(40), **fy)["shape_factor"] == NEAR(1.5)
    for support, known in (("simple", 4), ("fixed", 8), ("propped", 6), ("cantilever", 1)):
        assert run("plastic_beam", support=support, **r)["collapse_load"] == NEAR(known * mp / 3)
    for support, known in (
        ("simple", 8),
        ("fixed", 16),
        ("propped", 6 + 4 * math.sqrt(2)),
        ("cantilever", 2),
    ):
        assert run("plastic_beam", support=support, load="distributed", **r)[
            "collapse_load"
        ] == NEAR(known * mp / 9)
    off = run(
        "plastic_beam", support="propped", a=1.0, F=1000, **r
    )  # fixed end at 1 m: hinges there and under the load
    assert off["collapse_load"] == NEAR(mp * (2 / 1 + 1 / 2)) and off["safety"] == NEAR(
        off["collapse_load"] / 1000
    )
    assert "inside the beam" in bad("plastic_beam", a=4, **r) and "below d" in bad("plastic_beam", shape="tube", d=1, d_inner=2, **fy)  # fmt: skip  # noqa: E501
    assert "web not wider" in bad("plastic_beam", shape="I", b=1, h=1, web=2, flange=0.1, **fy)


def test_weld_fatigue() -> None:
    # EN 1993-1-9: the constant limit is 0.737 of the class and the cut off 0.549 of it
    r = run("weld_fatigue", FAT=71e6, safety=1, cycles=1e7)
    assert r["constant_limit"] / 71e6 == NEAR(0.737, abs=1e-3) and r["cut_off"] / r["constant_limit"] == NEAR(0.549, abs=1e-3) and r["range_allowed"] == NEAR(r["constant_limit"])  # fmt: skip  # noqa: E501
    assert run("weld_fatigue", FAT=71e6, safety=1, cycles=2e6)["range_allowed"] == NEAR(71e6)
    assert run("weld_fatigue", FAT=71e6, safety=1, stress_range=142e6, cycles=1e5)[
        "life_cycles"
    ] == NEAR(2.5e5)
    mixed = run(
        "weld_fatigue", FAT=71e6, safety=1, spectrum=[[142e6, 1e5], [45e6, 2e6], [20e6, 1e9]]
    )
    small = 5e6 * (r["constant_limit"] / 45e6) ** 5
    assert mixed["damage"] == NEAR(1e5 / 2.5e5 + 2e6 / small) and mixed["life_cycles"] == NEAR(1.0021e9 / mixed["damage"], rel=1e-3) and mixed["ok"]  # fmt: skip  # noqa: E501
    assert run("weld_fatigue", FAT=71e6, safety=1, stress_range=50e6, cycles=1e9)["ok"]
    assert run("weld_fatigue", FAT=71e6, safety=1, thickness=mm(50))["design_class"] == NEAR(
        71e6 * 0.5**0.2
    )
    s = run("weld_fatigue", FAT=80e6, safety=1, shear="yes", stress_range=100e6, cycles=1e6)
    assert (
        s["life_cycles"] == NEAR(2e6 * 0.8**5)
        and s["cut_off"] / 80e6 == NEAR(0.457, abs=1e-3)
        and not s["ok"]
    )
    assert "class of the detail" in bad("weld_fatigue", FAT=71) and "params.spectrum" in bad(
        "weld_fatigue", FAT=71e6, spectrum=3
    )


def test_tilting_pad() -> None:
    p = dict(load=100e3, pads=8, length=mm(80), width=mm(80), speed=12, mu=0.025)
    r = run("tilting_pad", **p)
    # a very wide pad has a known answer
    wide = run("tilting_pad", **{**p, "width": 8.0, "load": 1e7})
    k = wide["gap_entry"] / wide["gap"] - 1
    lift = 6 / k**2 * (math.log(1 + k) - 2 * k / (2 + k))
    assert NEAR(lift * 0.025 * 12 * 0.08**2 * 8 / wide["gap"] ** 2, rel=0.04) == 1e7 / 8
    middle = quad(lambda x: x * _film(x, k), 0, 1)[0] / quad(lambda x: _film(x, k), 0, 1)[0]
    assert middle == NEAR(0.6, abs=2e-3)
    drag = (4 * math.log(1 + k) / k - 6 / (2 + k)) * 0.025 * 12 * 0.08 * 8 / wide["gap"] * 8
    assert wide["friction_force"] == NEAR(drag, rel=0.04)
    # a square pad carries less than half of a slice of the wide one: handbooks say about 0.44
    square_k = r["gap_entry"] / r["gap"] - 1
    slice_ = 6 / square_k**2 * (math.log(1 + square_k) - 2 * square_k / (2 + square_k))
    carried = 12_500 * r["gap"] ** 2 / (0.025 * 12 * 0.08**3)
    assert carried / slice_ == NEAR(0.43, abs=0.03)
    assert r["power"] == NEAR(12 * r["friction_force"]) and r["friction_coefficient"] == NEAR(r["friction_force"] / 1e5) and r["mean_pressure"] == NEAR(12_500 / 0.0064)  # fmt: skip  # noqa: E501
    assert r["oil_flow"] == NEAR(8 * 0.08 * 12 * r["gap"] * (1 + square_k) / 2) and r["oil_warming"] == NEAR(r["power"] / r["oil_flow"] / 1.7e6)  # fmt: skip  # noqa: E501
    assert run("tilting_pad", **{**p, "load": r["load_max"]})["gap"] == NEAR(8e-6, rel=1e-3) and not run("tilting_pad", h_min=mm(0.05), **p)["ok"]  # fmt: skip  # noqa: E501
    assert r["tilt_deg"] == NEAR(math.degrees((r["gap_entry"] - r["gap"]) / 0.08)) and "params.pivot" in bad("tilting_pad", pivot=0.5, **p)  # fmt: skip  # noqa: E501


def _film(x: float, k: float) -> float:
    """Pressure under an endless inclined pad."""
    h = 1 + k * (1 - x)
    return 6 * k * (1 - x) * x / ((2 + k) * h * h)


def test_pipe_flexibility() -> None:
    p = dict(D=mm(114.3), t=mm(4), E=200e9, alpha=12e-6, dT=130, length=30)
    r = run("pipe_flexibility", leg=4, **p)
    i = math.pi / 64 * (0.1143**4 - 0.1063**4)
    move = 12e-6 * 130 * 30
    assert r["expansion"] == NEAR(move) and r["anchor_force"] == NEAR(12 * 200e9 * i * move / 64) and r["anchor_moment"] == NEAR(2 * r["anchor_force"])  # fmt: skip  # noqa: E501
    assert r["stress"] == NEAR(r["anchor_moment"] * 0.05715 / i) and r["force_if_blocked"] == NEAR(200e9 * 12e-6 * 130 * math.pi / 4 * (0.1143**2 - 0.1063**2))  # fmt: skip  # noqa: E501
    least = run("pipe_flexibility", **p)
    assert least["stress"] == NEAR(150e6) and least["ok"] and least["leg_needed"] == NEAR(math.sqrt(3 * 200e9 * 0.1143 * move / 150e6))  # fmt: skip  # noqa: E501
    loop = run("pipe_flexibility", shape="U", leg=4, **p)
    assert loop["stress"] == NEAR(r["stress"] / 2) and not run("pipe_flexibility", leg=2, **p)["ok"]


def test_sandwich() -> None:
    p = dict(
        span=1.5, width=0.6, face_t=mm(1), core_t=mm(30), E_face=70e9, E_core=80e6, G_core=25e6
    )
    r = run("sandwich_panel", F=500, **p)
    d = 0.031
    bend = 70e9 * 0.6 * (0.032**3 - 0.03**3) / 12 + 80e6 * 0.6 * 0.03**3 / 12
    assert r["bending_stiffness"] == NEAR(bend) and r["deflection_bending"] == NEAR(
        500 * 1.5**3 / 48 / bend
    )
    assert r["deflection_shear"] == NEAR(500 * 1.5 / 4 / (25e6 * 0.6 * d * d / 0.03)) and r["face_stress"] == NEAR(500 * 1.5 / 4 / (0.6 * 0.001 * d))  # fmt: skip  # noqa: E501
    assert r["core_shear"] == NEAR(250 / (0.6 * d)) and r["wrinkling_stress"] == NEAR(
        0.5 * (70e9 * 80e6 * 25e6) ** (1 / 3)
    )
    assert 70e9 * 0.6 * r["solid_plate_t"] ** 3 / 12 == NEAR(bend)
    q = run("sandwich_panel", load="distributed", q=1000, **p)
    assert q["deflection_bending"] == NEAR(5 * 600 * 1.5**4 / 384 / bend) and q["face_stress"] == NEAR(600 * 1.5**2 / 8 / (0.6 * 0.001 * d))  # fmt: skip  # noqa: E501
    f = run("sandwich_panel", load="distributed", q=1000, support="fixed", **p)
    assert f["deflection_bending"] == NEAR(q["deflection_bending"] / 5) and f[
        "face_stress"
    ] == NEAR(q["face_stress"] / 1.5)
    assert run("sandwich_panel", support="fixed", F=500, **p)["deflection_bending"] == NEAR(
        r["deflection_bending"] / 4
    )
    assert not run("sandwich_panel", F=500, face_strength=20e6, **p)["ok"] and not run("sandwich_panel", F=500, core_shear_strength=2e4, **p)["ok"]  # fmt: skip  # noqa: E501


# ------------------------------------------------------------------ vibration


def test_machine_isolation() -> None:
    p = dict(mass=300, n=rpm(1450), damping=0.1)
    r = run("machine_isolation", isolation=0.9, unbalance=0.02, mounts=6, **p)
    w = 1450 * math.pi / 30
    k, c = 6 * r["stiffness_each"], 2 * 0.1 * math.sqrt(6 * r["stiffness_each"] * 300)
    answer = 0.02 * w * w / complex(k - 300 * w * w, c * w)
    assert r["amplitude"] == NEAR(abs(answer)) and r["force_passed"] == NEAR(abs(answer * complex(k, c * w))) and r["force_passed"] == NEAR(0.1 * r["force"])  # fmt: skip  # noqa: E501
    assert r["static_deflection"] == NEAR(300 * G / k) and r["load_each"] == NEAR(50 * G) and r["natural_frequency"] == NEAR(math.sqrt(k / 300) / 2 / math.pi)  # fmt: skip  # noqa: E501
    own = math.sqrt(k / 300)
    assert r["amplitude_start"] == NEAR(0.02 * own**2 / k / 0.2)
    given = run("machine_isolation", stiffness=r["stiffness_each"], mounts=6, force=100, **p)
    assert given["transmissibility"] == NEAR(0.1) and given["amplitude_start"] == NEAR(
        100 / k / 0.2
    )
    block = run("machine_isolation", stiffness=r["stiffness_each"], mounts=6, block_mass=600, **p)
    assert block["natural_frequency"] == NEAR(r["natural_frequency"] / math.sqrt(3))
    assert "WORSE" in full("machine_isolation", stiffness=1e8, **p)["formatted"] and "params.isolation" in bad("machine_isolation", isolation=1.2, **p)  # fmt: skip  # noqa: E501


def test_mass_chain() -> None:
    r = run(
        "mass_chain",
        masses=[10, 5],
        springs=[1e4, 5e3],
        dampers=[20, 10],
        forces=[0, 10],
        frequency=3,
    )
    b = 1e4 / 10 + 5e3 / 10 + 5e3 / 5
    roots = [
        math.sqrt((b + s * math.sqrt(b * b - 4 * 1e4 * 5e3 / 50)) / 2) / 2 / math.pi
        for s in (-1, 1)
    ]
    assert r["frequencies"] == NEAR(roots)
    w = 6 * math.pi

    def move(t: float, y: np.ndarray) -> list[float]:
        x1, x2, v1, v2 = y
        link = 5e3 * (x2 - x1) + 10 * (v2 - v1)
        return [v1, v2, (-1e4 * x1 - 20 * v1 + link) / 10, (10 * math.cos(w * t) - link) / 5]

    end = solve_ivp(
        move, (0, 40), [0, 0, 0, 0], rtol=1e-9, atol=1e-12, t_eval=np.linspace(39, 40, 4001)
    ).y
    assert r["amplitudes"] == NEAR([np.ptp(end[0]) / 2, np.ptp(end[1]) / 2], rel=2e-3)
    assert r["force_ground"] == NEAR(r["amplitudes"][0] * abs(complex(1e4, 20 * w)))
    free = run("mass_chain", masses=[2, 2], springs=[1e3])
    assert free["frequencies"] == NEAR([0, math.sqrt(1e3) / 2 / math.pi], abs=1e-4) and free["shapes"][1][0] == NEAR(-free["shapes"][1][1])  # fmt: skip  # noqa: E501
    held = run("mass_chain", masses=[1, 1], springs=[100, 100, 100])
    assert held["frequencies"] == NEAR([10 / 2 / math.pi, math.sqrt(300) / 2 / math.pi])
    assert "params.springs" in bad("mass_chain", masses=[1, 1], springs=[1]*4) and "params.forces" in bad("mass_chain", masses=[1], springs=[1], frequency=1, forces=[])  # fmt: skip  # noqa: E501
    assert "one of its own" in bad("mass_chain", masses=[1], springs=[(2 * math.pi) ** 2], forces=[1], frequency=1) and "params.dampers" in bad("mass_chain", masses=[1], springs=[1], dampers=3, forces=[1], frequency=1)  # fmt: skip  # noqa: E501


def test_riveted_joint() -> None:
    p = dict(d=mm(6), pitch=mm(25), t=mm(3), rivet_shear=200e6, plate_strength=300e6)
    r = run("riveted_joint", F=10e3, rows=2, per_row=4, hole=mm(6.2), **p)
    m = r["modes"]
    assert m["rivets cut"] == NEAR(8 * math.pi / 4 * 36e-6 * 200e6) and m["holes pressed"] == NEAR(
        8 * 18e-6 * 600e6
    )
    assert m["plate torn between holes"] == NEAR(4 * 18.8 * 3e-6 * 300e6) and r["strength"] == NEAR(min(m.values())) and r["safety"] == NEAR(r["strength"] / 1e4)  # fmt: skip  # noqa: E501
    assert r["efficiency"] == NEAR(r["strength"] / (0.1 * 0.003 * 300e6)) and r[
        "load_each"
    ] == NEAR(1250)
    one = run("riveted_joint", rows=1, per_row=4, edge=mm(8), hole=mm(6), **p)
    assert one["modes"]["plate torn to the edge"] == NEAR(4 * 2 * 5e-3 * 3e-3 * 180e6)
    two = run("riveted_joint", rows=2, per_row=4, shear_planes=2, cover_t=mm(1), **p)
    assert two["modes"]["rivets cut"] == NEAR(2 * m["rivets cut"]) and two["modes"][
        "holes pressed"
    ] == NEAR(8 * 12e-6 * 600e6)
    assert "larger than the hole" in bad("riveted_joint", rows=1, per_row=1, **{**p, "pitch": mm(5)}) and not run("riveted_joint", F=40e3, rows=2, per_row=4, **p)["ok"]  # fmt: skip  # noqa: E501


# ------------------------------------------------------------------ machines


def test_compressor() -> None:
    p = dict(flow=[10, "m3/min"], p1=1e5, p2=3.1e6, T1=20)
    r = run("compressor_stages", speed=rpm(900), **p)
    z, ratio = r["stages"], r["ratio"]
    assert (
        z == 3
        and ratio**3 == NEAR(31)
        and r["T_out"] == NEAR(293.15 * ratio ** (0.35 / 1.35) - 273.15)
    )
    # area of the cycle p dV of one stage: compress, push out, draw in
    v1 = 287.05 * 293.15 / 1e5
    v2 = v1 * ratio ** (-1 / 1.35)
    area = quad(lambda v: 1e5 * (v1 / v) ** 1.35, v2, v1)[0] + ratio * 1e5 * v2 - 1e5 * v1
    mass = 1e5 / 6 / (287.05 * 293.15)
    assert r["mass_flow"] == NEAR(mass) and r["power_shaft"] == NEAR(3 * area * mass / 0.85) and r["power_isothermal"] == NEAR(mass * 287.05 * 293.15 * math.log(31))  # fmt: skip  # noqa: E501
    assert r["efficiency_isothermal"] == NEAR(r["power_isothermal"] / r["power_shaft"])
    # clearance: what stays expands before new air enters
    assert r["filling"] == NEAR(1.06 - 0.06 * ratio ** (1 / 1.35)) and r["displacement"] * 15 * r[
        "filling"
    ] == NEAR(1 / 6)
    assert r["rows"][1]["volume_flow"] == NEAR(1 / 6 / ratio) and sum(x["power"] for x in r["rows"]) == NEAR(0.85 * r["power_shaft"])  # fmt: skip  # noqa: E501
    assert r["heat_between"] == NEAR(mass * 1004.675 * 3 * (r["T_out"] - 20))
    warm = run("compressor_stages", T_cooled=40, stages=2, **p)
    assert (
        warm["rows"][1]["T_out_C"] == NEAR(313.15 * 31 ** (0.5 * 0.35 / 1.35) - 273.15)
        and not warm["ok"]
    )
    assert "p2 above" in bad("compressor_stages", **{**p, "p2": 1e4}) and "more stages" in bad("compressor_stages", stages=1, clearance=0.1, **p) and "n_poly" in bad("compressor_stages", n_poly=2, **p)  # fmt: skip  # noqa: E501


def test_fan_laws() -> None:
    p = dict(flow=2, pressure=800, n=rpm(1450), D=mm(500))
    r = run("fan_laws", n2=rpm(2900), D2=mm(250), density2=0.6, **p)
    assert r["flow_2"] == NEAR(2 * 2 / 8) and r["pressure_2"] == NEAR(800 * 4 / 4 / 2) and r["power_2"] == NEAR(r["power"] * 8 / 32 / 2)  # fmt: skip  # noqa: E501
    assert r["power"] == NEAR(1600 / 0.65) and r["air_power"] == NEAR(1600) and r["noise_change_dB"] == NEAR(50 * math.log10(2) - 70 * math.log10(2) - 20 * math.log10(2))  # fmt: skip  # noqa: E501
    # the changed fan, looked at by itself, has the same numbers of shape
    again = run(
        "fan_laws", flow=r["flow_2"], pressure=r["pressure_2"], n=rpm(2900), density=0.6, D=mm(250)
    )
    assert again["speed_number"] == NEAR(r["speed_number"]) and again["pressure_number"] == NEAR(r["pressure_number"]) and again["flow_number"] == NEAR(r["flow_number"])  # fmt: skip  # noqa: E501
    # speed and diameter numbers of Cordier are tied by the other two
    delta = math.sqrt(math.pi) / 2 * 0.5 * (2 * 800 / 1.2) ** 0.25 / math.sqrt(2)
    assert r["speed_number"] * delta == NEAR(1 / math.sqrt(r["pressure_number"]))
    assert (
        r["tip_speed"] == NEAR(1450 * math.pi / 60 * 0.5)
        and run("fan_laws", flow=10, pressure=150, n=rpm(1450))["type"] == "axial"
    )
    assert run("fan_laws", power=3000, **p)["efficiency"] == NEAR(1600 / 3000)


def test_water_turbine() -> None:
    r = run("water_turbine", head=300, flow=0.5, n=rpm(750))
    c = 0.97 * math.sqrt(600 * G)
    assert r["type"] == "Pelton" and r["jets"] * math.pi / 4 * r["jet_d"] ** 2 * c == NEAR(0.5) and r["power"] == NEAR(998 * G * 0.5 * 300 * 0.88)  # fmt: skip  # noqa: E501
    assert r["wheel_d"] / 2 * 750 * math.pi / 30 == NEAR(0.47 * math.sqrt(600 * G)) and r["buckets"] == math.ceil(0.5 * r["ratio"] + 15) and r["specific_speed"] == NEAR(750 * math.sqrt(0.5) / 300**0.75)  # fmt: skip  # noqa: E501
    f = run("water_turbine", head=40, flow=3, n=rpm(500), suction_head=3, T=15, altitude=500)
    ns = 3.65 * 0.86 * 500 * math.sqrt(3) / 40**0.75
    air = 101_325 * (1 - 2.2558e-5 * 500) ** 5.2559
    assert f["type"] == "Francis" and f["thoma"] == NEAR(7.54e-5 * ns**1.41) and f["suction_head_max"] == NEAR((air - 1705.7) / (998 * G) - f["thoma"] * 40, rel=1e-4) and f["ok"]  # fmt: skip  # noqa: E501
    assert f["wheel_d"] == NEAR(2 * (0.31 + 2.5e-3 * ns) * math.sqrt(80 * G) / (500 * math.pi / 30))
    k = run("water_turbine", head=5, flow=10, n=rpm(200), suction_head=3)
    assert k["type"].startswith("Kaplan") and k["runaway_speed"] == NEAR(2.6 * 200 * math.pi / 30) and not run("water_turbine", head=40, flow=3, n=rpm(500), suction_head=9)["ok"]  # fmt: skip  # noqa: E501
    assert (
        "too small for the jet"
        in full("water_turbine", head=300, flow=0.5, n=rpm(1000), jets=1)["formatted"]
    )


def test_fluid_coupling() -> None:
    p = dict(power=45e3, n1=rpm(1470))
    r = run("fluid_coupling", J=12, start_load=150, **p)
    w = 1470 * math.pi / 30
    t = 45e3 / w
    assert 1.7e-3 * 870 * w * w * r["D"] ** 5 == NEAR(t) and r["slip"] == NEAR(0.03) and r["heat"] == NEAR(1350) and r["stall_torque"] == NEAR(2 * t)  # fmt: skip  # noqa: E501
    # start with a constant torque: what the motor gives and the load does not take warms the oil
    time = r["start_time"]
    gone = quad(lambda s: 2 * t * (w - (2 * t - 150) / 12 * s), 0, time)[0]
    assert time == NEAR(12 * w * 0.97 / (2 * t - 150)) and r["start_heat"] == NEAR(gone, rel=1e-6)
    small = run("fluid_coupling", D=r["D"] * 0.8, **p)
    assert small["slip"] == NEAR(0.03 / 0.8**5) and not small["ok"] and "does not start" in bad("fluid_coupling", J=1, start_load=700, **p)  # fmt: skip  # noqa: E501


def test_piston_pump() -> None:
    p = dict(bore=mm(50), stroke=mm(60), n=rpm(200))
    area = math.pi / 4 * 0.0025
    r = run("piston_pump", cylinders=3, pressure=4e6, **p)
    assert r["flow"] == NEAR(3 * area * 0.06 * 200 / 60, rel=1e-4)
    # without the obliquity of the rod the flow is known: pi/3 and pi/3 cos 30
    pure = run("piston_pump", cylinders=3, rod_ratio=1e-9, **p)
    assert pure["flow_max"] / pure["flow"] == NEAR(math.pi / 3, rel=1e-5) and pure["flow_min"] / pure["flow"] == NEAR(math.pi / 3 * math.cos(math.pi / 6), rel=1e-5)  # fmt: skip  # noqa: E501
    assert pure["irregularity"] < r["irregularity"] and r["power"] == NEAR(4e6 * r["flow"] / 0.85) and r["vessel_air"] == NEAR(r["vessel_swing"] / 0.03)  # fmt: skip  # noqa: E501
    single = run("piston_pump", cylinders=1, rod_ratio=1e-9, **p)
    # simplex: the vessel takes 0.55 of a stroke
    assert single["vessel_swing"] / (area * 0.06) == NEAR(0.551, abs=2e-3)
    double = run("piston_pump", cylinders=1, double_acting="yes", rod_d=mm(20), **p)
    assert double["flow"] == NEAR((2 * area - math.pi / 4 * 4e-4) * 0.06 * 200 / 60, rel=1e-4)
    s = run(
        "piston_pump",
        cylinders=1,
        rod_ratio=1e-9,
        suction_length=2,
        suction_d=mm(50),
        suction_height=1,
        **p,
    )
    w = 200 * math.pi / 30
    assert s["suction_acceleration"] == NEAR(998 * 2 * 0.03 * w * w, rel=2e-3) and s["suction_margin"] == NEAR(101_325 - 2339 - 998 * G - s["suction_acceleration"] - 2e4, rel=1e-4)  # fmt: skip  # noqa: E501
    assert not run("piston_pump", cylinders=1, suction_length=8, suction_d=mm(40), **p)["ok"]


def test_steam_cycle_by_hand() -> None:
    r = run("steam_cycle", p_boiler=15e6, T_boiler=deg(540), p_condenser=5e3, p_reheat=3.5e6, p_bleed=5e5, power=100e6, gas_power=200e6)  # fmt: skip  # noqa: E501
    live = state_pT(15, 813.15)

    def drop(a: dict[str, Any], to: float) -> dict[str, Any]:
        return solve_T(to, "h", a["h"] - 0.88 * (a["h"] - solve_T(to, "s", a["s"])["h"]))

    one = drop(live, 3.5)
    two = state_pT(3.5, 813.15)
    side = drop(two, 0.5)
    end = solve_T(0.005, "h", two["h"] - 0.88 * (two["h"] - solve_T(0.005, "s", two["s"])["h"]))
    water, ready = sat_p(0.005)[1], sat_p(0.5)[1]
    cold = water["h"] + water["v"] * 0.495e3 / 0.8
    feed = ready["h"] + ready["v"] * 14.5e3 / 0.8
    y = r["bleed_share"]
    # the heater: what enters leaves; the whole plant: heat in is work and heat out
    assert y * side["h"] + (1 - y) * cold == NEAR(ready["h"])
    heat = live["h"] - feed + two["h"] - one["h"]
    out = (1 - y) * (end["h"] - water["h"])
    assert (
        r["heat"] == NEAR(heat * 1e3)
        and r["work"] == NEAR((heat - out) * 1e3)
        and r["efficiency"] == NEAR(1 - out / heat)
    )
    assert r["steam_rate"] == NEAR(3600 / (heat - out)) and r["steam_flow"] == NEAR(1e5 / (heat - out)) and r["condenser_heat"] == NEAR(r["steam_flow"] * out * 1e3)  # fmt: skip  # noqa: E501
    smoke = 200e6 / 0.36 * 0.64 * 0.8
    assert r["combined_power"] == NEAR(200e6 + smoke * r["efficiency"]) and r["combined_efficiency"] == NEAR(r["combined_power"] * 0.36 / 200e6) and r["fuel_power"] == NEAR(100e6 / r["efficiency"] / 0.9)  # fmt: skip  # noqa: E501
    plain = run(
        "steam_cycle", p_boiler=4e6, T_boiler=deg(400), p_condenser=1e4, eta_turbine=1, eta_pump=1
    )
    # textbook: 3214.5, 191.8, 2143 kJ/kg, 35.3 %
    assert (
        plain["efficiency"] == NEAR(0.353, abs=0.003)
        and plain["dryness_end"] == NEAR(0.8159, abs=0.002)
        and not plain["ok"]
    )
    assert "between condenser" in bad("steam_cycle", p_boiler=4e6, T_boiler=deg(400), p_condenser=1e4, p_bleed=5e6) and "below p_boiler" in bad("steam_cycle", p_boiler=1e4, T_boiler=deg(400), p_condenser=1e5)  # fmt: skip  # noqa: E501
    assert "at or below" in bad(
        "steam_cycle", p_boiler=15e6, T_boiler=deg(540), p_condenser=5e3, p_reheat=1e6, p_bleed=2e6
    )


# ------------------------------------------------------------------ processes


def test_grinding() -> None:
    p = dict(wheel_d=mm(400), wheel_b=mm(50), wheel_n=rpm(1450), work_d=mm(50), work_length=mm(300), work_v=0.3, depth=mm(0.01), stock=mm(0.3))  # fmt: skip  # noqa: E501
    r = run("grinding", type="cylindrical", feed=mm(20), **p)
    vs = 1450 * math.pi / 30 * 0.2
    assert r["wheel_speed"] == NEAR(vs) and r["removal_rate"] == NEAR(1e-5 * 0.02 * 0.3) and r["power"] == NEAR(40e9 * 6e-8) and r["force_tangent"] == NEAR(2400 / vs)  # fmt: skip  # noqa: E501
    # contact: chord of two circles that enter by the depth
    far = 0.2 + 0.025 - 1e-5
    half = math.acos((0.2**2 + far**2 - 0.025**2) / (2 * 0.2 * far)) * 0.2
    assert r["contact_length"] == NEAR(half, rel=0.01) and r["heat_flux"] == NEAR(
        0.6 * 2400 / (r["contact_length"] * 0.02)
    )
    assert r["time"] == NEAR(19 * 0.325 / 0.02 * math.pi * 0.05 / 0.3) and r["speed_ratio"] == NEAR(vs / 0.3) and r["motor_power"] == NEAR(3200)  # fmt: skip  # noqa: E501
    plunge = run("grinding", type="plunge", **{**p, "work_length": mm(40)})
    assert plunge["removal_rate"] == NEAR(1e-5 * 0.04 * 0.3) and plunge["time"] == NEAR(25 * math.pi * 0.05 / 0.3) and plunge["removal_per_width"] == NEAR(3e-6)  # fmt: skip  # noqa: E501
    flat = run("grinding", type="surface", feed=mm(10), **p)
    assert flat["contact_length"] == NEAR(math.sqrt(1e-5 * 0.4)) and flat["time"] == NEAR(34 * 10 * 0.5 / 0.3) and flat["removal_per_width"] == NEAR(3e-6)  # fmt: skip  # noqa: E501
    assert not run("grinding", **{**p, "wheel_n": rpm(2900)})["ok"]


def test_forging() -> None:
    p = dict(d=mm(100), h=mm(150), h_end=mm(60), flow_stress=80e6)
    r = run("forging", ram_mass=1000, speed=5, **p)
    wide = 0.1 * math.sqrt(2.5)
    assert r["size_end"] == NEAR(wide) and r["force"] == NEAR(80e6 * math.pi / 4 * wide**2 * (1 + 0.25 * wide / 0.18)) and r["strain"] == NEAR(math.log(2.5))  # fmt: skip  # noqa: E501
    heights = np.linspace(0.06, 0.15, 20_001)
    d = 0.1 * np.sqrt(0.15 / heights)
    assert r["work"] == NEAR(
        np.trapezoid(80e6 * math.pi / 4 * d**2 * (1 + 0.25 * d / 3 / heights), heights), rel=1e-6
    )
    assert r["blow_energy"] == NEAR(8750) and r["blows"] == math.ceil(r["work"] / 8750)
    strip = run("forging", type="strip", b=mm(100), h=mm(50), h_end=mm(40), flow_stress=80e6)
    assert strip["size_end"] == NEAR(0.125) and strip["force"] == NEAR(
        80e6 * 1.1547 * 0.125 * (1 + 0.25 * 0.125 / 0.16)
    )
    assert run("forging", type="die", projected_area=0.02, flow_stress=90e6, shape_factor=8)["force"] == NEAR(14.4e6) and "below h" in bad("forging", **{**p, "h_end": mm(200)})  # fmt: skip  # noqa: E501
    assert "BENDS" in full("forging", **{**p, "h": mm(300)})["formatted"]


def test_gear_cutting() -> None:
    r = run(
        "gear_cutting",
        m=mm(3),
        z=40,
        b=mm(30),
        hob_d=mm(80),
        v=[80, "m/min"],
        feed=mm(2),
        helix_deg=20,
        starts=2,
    )
    turns = 80 / 60 / (math.pi * 0.08)
    enter = math.sqrt(0.00675 * (0.08 - 0.00675)) + 0.006
    # the hob goes down by feed for a turn of the table, that is z/2 turns of the hob
    assert r["approach"] == NEAR(enter) and r["time"] == NEAR((0.03 / math.cos(math.radians(20)) + enter) / 0.002 * 20 / turns) and r["table_speed"] == NEAR(r["hob_speed"] / 20)  # fmt: skip  # noqa: E501
    assert run("gear_cutting", m=mm(6), z=40, b=mm(30), hob_d=mm(100), v=1, feed=mm(2))["time"] == NEAR(2 * run("gear_cutting", m=mm(6), z=40, b=mm(30), hob_d=mm(100), v=1, feed=mm(2), passes=1)["time"])  # fmt: skip  # noqa: E501
    s = run("gear_cutting", process="shaping", m=mm(2), z=30, b=mm(20), v=0.5, feed=mm(0.3))
    assert s["strokes_per_second"] == NEAR(10) and s["time"] == NEAR(1.1 * math.pi * 0.06 / 0.003)
    b = run(
        "gear_cutting",
        process="broaching",
        b=mm(8),
        pitch=mm(12),
        rise=mm(0.05),
        teeth_cut=70,
        length=mm(40),
        v=0.1,
    )
    assert b["teeth_inside"] == 4 and b["force"] == NEAR(4 * 8e-3 * 5e-5 * 4e9) and b["stroke"] == NEAR(0.88) and b["time"] == NEAR(8.8) and b["depth"] == NEAR(3.5e-3) and b["power"] == NEAR(640)  # fmt: skip  # noqa: E501
    assert b["pitch_least"] == NEAR(1.75e-3 * math.sqrt(40)) and b["chip_room"] == NEAR(3.5 * 2e-6) and not run("gear_cutting", process="broaching", b=mm(8), pitch=mm(8), rise=mm(0.05), teeth_cut=70, length=mm(40), v=0.1)["ok"]  # fmt: skip  # noqa: E501


# ------------------------------------------------------------------ quality


def test_constants_of_the_range() -> None:
    # printed in every table of control charts
    for n, d2, d3 in (
        (2, 1.128, 0.853),
        (3, 1.693, 0.888),
        (5, 2.326, 0.864),
        (10, 3.078, 0.797),
        (25, 3.931, 0.708),
    ):
        assert shop.spread(n) == NEAR((d2, d3), abs=6e-4)


def test_control_charts() -> None:
    data = [[10.1, 9.9, 10.0], [10.2, 10.0, 9.8], [10.0, 10.1, 9.9], [9.9, 10.0, 10.1]]
    r = run("control_chart", data=data, low=9.5, high=10.4)
    span = (0.2 + 0.4 + 0.2 + 0.2) / 4
    assert r["centre"] == NEAR(10) and r["sigma"] == NEAR(span / 1.6926, rel=1e-4) and r["high"] - 10 == NEAR(1.0233 * span, rel=1e-3) and r["range_high"] == NEAR(2.574 * span, rel=1e-3)  # fmt: skip  # noqa: E501
    assert r["in_control"] and r["range_low"] == 0 and r["Cpk"] == NEAR(0.4 / 3 / r["sigma"])
    out = run("control_chart", data=[*data, [11, 11.1, 10.9], [10, 12, 10]], mean=10, sigma=0.1)
    assert out["outside"] == [5, 6] and out["range_outside"] == [6] and not out["in_control"] and out["range_mean"] == NEAR(0.16926, rel=1e-4)  # fmt: skip  # noqa: E501
    line = [5, 5.1, 4.9, 5.2, 4.8, 5.1, 5.0, 5.1]
    one = run("control_chart", type="individuals", data=line)
    assert one["sigma"] == NEAR(np.abs(np.diff(line)).mean() / 1.12838, rel=1e-5) and one["high"] == NEAR(np.mean(line) + 3 * one["sigma"])  # fmt: skip  # noqa: E501
    rise = run("control_chart", type="individuals", data=[1, 2, 3, 4, 5, 6, 7, 1, 7, 1])
    assert rise["six_in_a_row"] == [6, 7]
    side = run("control_chart", type="individuals", data=[1, 1, *[2, 2.1] * 5, 1, 1, 1, 1, 1])
    assert side["nine_on_one_side"] == [11]
    p = run("control_chart", type="p", data=[3, 5, 30], sizes=[100, 120, 110])
    mean = 38 / 330
    assert (
        p["centre"] == NEAR(mean)
        and p["high"] == NEAR(mean + 3 * math.sqrt(mean * (1 - mean) / 100))
        and p["outside"] == [3]
    )
    c = run("control_chart", type="c", data=[4, 6, 5, 20])
    assert (
        c["centre"] == NEAR(8.75)
        and c["high"] == NEAR(8.75 + 3 * math.sqrt(8.75))
        and c["low"] == 0
        and c["outside"] == [4]
    )
    assert "params.data" in bad("control_chart", data=3) and "same size" in bad("control_chart", data=[[1, 2], [1]]) and "params.sizes" in bad("control_chart", type="p", data=[1, 2])  # fmt: skip  # noqa: E501


def test_acceptance_sampling() -> None:
    r = run("acceptance_sampling", AQL=0.01, LTPD=0.05, p_defective=0.02)
    n, c = r["n"], r["c"]
    assert (n, c) == (132, 3) and r["accept_good"] == NEAR(binom.cdf(3, 132, 0.01)) and r["accept"] == NEAR(sum(math.comb(132, k) * 0.02**k * 0.98 ** (132 - k) for k in range(4)))  # fmt: skip  # noqa: E501
    # one piece less, or one fault less allowed, and a risk is lost
    assert binom.cdf(3, 131, 0.05) > 0.10 and all(binom.cdf(2, m, 0.05) > 0.10 or binom.cdf(2, m, 0.01) < 0.95 for m in range(3, 400))  # fmt: skip  # noqa: E501
    lot = run("acceptance_sampling", AQL=0.01, LTPD=0.05, lot=500)
    assert lot["n"] < 132 and lot["ok"]
    faulty, good = 25, 475
    assert lot["accept_poor"] == NEAR(sum(math.comb(faulty, k) * math.comb(good, lot["n"] - k) for k in range(lot["c"] + 1)) / math.comb(500, lot["n"]))  # fmt: skip  # noqa: E501
    own = run("acceptance_sampling", AQL=0.01, LTPD=0.05, n=50, c=1)
    assert not own["ok"] and own["AOQL"] == NEAR(
        max(binom.cdf(1, 50, q) * q for q in np.linspace(0.001, 0.15, 3000)), rel=1e-4
    )
    assert "below LTPD" in bad("acceptance_sampling", AQL=0.1, LTPD=0.05) and "c below n" in bad("acceptance_sampling", n=3, c=3) and "every piece" in bad("acceptance_sampling", AQL=0.0499, LTPD=0.05)  # fmt: skip  # noqa: E501


# ------------------------------------------------------------------ smaller results


def test_strength_smaller_results() -> None:
    t = run(
        "curved_beam",
        shape="T",
        r_inner=mm(50),
        h=mm(80),
        b=mm(60),
        web=mm(15),
        flange_h=mm(15),
        F=8000,
        arm=mm(300),
    )
    area = 0.06 * 0.015 + 0.015 * 0.065
    y = (0.06 * 0.015 * 0.0075 + 0.015 * 0.065 * 0.0475) / area
    inertia = (
        0.06 * 0.015**3 / 12
        + 9e-4 * (y - 0.0075) ** 2
        + 0.015 * 0.065**3 / 12
        + 9.75e-4 * (y - 0.0475) ** 2
    )
    assert t["stress_straight"] == NEAR(8000 / area + 2400 * y / inertia) and t["curve_factor"] == NEAR(t["stress_inside"] / t["stress_straight"])  # fmt: skip  # noqa: E501
    p = dict(b=0.3, t=mm(4), E=210e9)
    short = run("plate_buckling", a=0.18, **p)
    unit = math.pi**2 * 210e9 / (12 * 0.91) * (0.004 / 0.3) ** 2
    # the two shear formulas are one, read from the long or from the short side
    assert short["critical_shear"] == NEAR((4 + 5.34 / 0.36) * unit) and short["critical_bending"] == NEAR((15.87 + 1.87 / 0.36 + 8.6 * 0.36) * unit)  # fmt: skip  # noqa: E501
    assert run("plate_buckling", a=0.2, **p)["critical_bending"] == NEAR(23.9 * unit, rel=2e-3) and run("plate_buckling", a=0.15, edges="clamped", **p)["k"] == NEAR(6.97 * 1.96)  # fmt: skip  # noqa: E501
    free = run("plate_buckling", a=3, edges="one_free", **{"yield": 235e6}, **p)
    lam = free["slenderness"]
    assert free["effective_width"] == NEAR(0.3 * (lam - 0.188) / lam**2) and run("plate_buckling", a=3, b=0.05, t=mm(4), E=210e9, edges="one_free", **{"yield": 235e6})["effective_width"] == NEAR(0.05)  # fmt: skip  # noqa: E501
    c = run("cylinder_buckling", D=1.5, t=mm(5), length=2.0, E=210e9, **{"yield": 900e6})
    thin = math.exp(-math.sqrt(150) / 16)
    assert c["bending_stress"] / c["ideal_stress"] == NEAR(1 - 0.731 * (1 - thin)) and c["critical_force"] == NEAR(c["axial_stress"] * math.pi * 1.5 * 0.005)  # fmt: skip  # noqa: E501
    ratio = 0.005 / 1.5
    assert (
        c["critical_pressure"]
        == NEAR(2.42 * 210e9 * ratio**2.5 / (0.91**0.75 * (2 / 1.5 - 0.45 * math.sqrt(ratio))))
        and "yield_rules" not in c
    )
    ring = run("cylinder_buckling", D=1.0, t=mm(5), length=mm(10), E=210e9)
    assert ring["critical_pressure"] == NEAR(2.42 * 210e9 * 0.005**2.5 / (0.91**0.75 * 0.05))
    tube = run(
        "plastic_beam", shape="tube", d=mm(60), d_inner=mm(50), length=2, F=5000, **{"yield": 235e6}
    )
    w = math.pi * (0.06**4 - 0.05**4) / 32 / 0.06
    assert tube["elastic_modulus"] == NEAR(w) and tube["yield_moment"] == NEAR(w * 235e6) and tube["ok"] == (tube["safety"] >= 1.5)  # fmt: skip  # noqa: E501
    f = run("weld_fatigue", FAT=90e6, safety=1.2, cycles=5e5)
    assert f["design_class"] == NEAR(75e6) and f["range_allowed"] == NEAR(75e6 * 4 ** (1 / 3)) and run("weld_fatigue", FAT=90e6, safety=1, shear="yes", cycles=5e5)["range_allowed"] == NEAR(90e6 * 4**0.2)  # fmt: skip  # noqa: E501


def test_panels_pipes_and_chains_smaller_results() -> None:
    q = dict(D=mm(114.3), t=mm(4), E=200e9, alpha=12e-6, dT=130, length=30, shape="U")
    u = run("pipe_flexibility", **q)
    i = math.pi / 64 * (0.1143**4 - 0.1063**4)
    move = 12e-6 * 130 * 15
    assert u["leg_needed"] == NEAR(math.sqrt(3 * 200e9 * 0.1143 * move / 150e6)) and u["anchor_force"] == NEAR(12 * 200e9 * i * move / u["leg_needed"] ** 3) and u["stress"] == NEAR(150e6)  # fmt: skip  # noqa: E501
    p = dict(
        span=1.5, width=0.6, face_t=mm(1), core_t=mm(30), E_face=70e9, E_core=80e6, G_core=25e6
    )
    s = 25e6 * 0.6 * 0.031**2 / 0.03
    for load, held, shear, moment in (
        ("point", "simple", 0.25, 0.25),
        ("point", "fixed", 0.25, 0.125),
        ("distributed", "simple", 0.125, 0.125),
        ("distributed", "fixed", 0.125, 1 / 12),
    ):
        r = run(
            "sandwich_panel",
            load=load,
            support=held,
            **({"F": 900} if load == "point" else {"q": 1000}),
            **p,
        )
        assert r["deflection_shear"] == NEAR(shear * 900 * 1.5 / s) and r["face_stress"] == NEAR(moment * 900 * 1.5 / (0.6 * 0.001 * 0.031)) and r["deflection"] == NEAR(r["deflection_bending"] + r["deflection_shear"])  # fmt: skip  # noqa: E501
    weak = {**p, "E_core": 1e6, "G_core": 4e5}
    assert not run("sandwich_panel", F=5000, **weak)["ok"]
    m = run("machine_isolation", mass=300, n=rpm(1450), isolation=0.9)
    assert (
        m["isolation"] == NEAR(0.9)
        and m["ok"]
        and not run("machine_isolation", mass=300, n=rpm(1450), stiffness=1e8)["ok"]
    )
    chain = run("mass_chain", masses=[3, 2], springs=[1e3], dampers=[8], forces=[5, 0], frequency=2)
    w = 4 * math.pi
    link = complex(1e3, 8 * w)
    x2 = 5 * link / ((link - 3 * w * w) * (link - 2 * w * w) - link**2)
    assert (
        chain["amplitudes"][1] == NEAR(abs(x2))
        and max(abs(v) for v in chain["shapes"][1]) == NEAR(1)
        and "force_ground" not in chain
    )
    two = run(
        "mass_chain",
        masses=[10, 5],
        springs=[1e4, 5e3],
        dampers=[20, 10],
        forces=[0, 10],
        frequency=3,
    )
    assert two["force_ground"] == NEAR(two["amplitudes"][0] * abs(complex(1e4, 20 * 6 * math.pi)))
    edge = run("riveted_joint", rows=1, per_row=2, d=mm(6), hole=mm(6), pitch=mm(25), t=mm(3), rivet_shear=2e8, plate_strength=3e8)  # fmt: skip  # noqa: E501
    assert edge["modes"]["plate torn to the edge"] == NEAR(2 * 2 * 9e-3 * 3e-3 * 180e6)


def test_machines_smaller_results() -> None:
    edge = run(
        "compressor_stages",
        flow=0.1,
        p1=1e5,
        p2=3.1e6,
        T1=20,
        T_max=[293.15 * 31 ** (0.5 * 0.35 / 1.35) + 1e-3, "K"],
    )
    assert edge["stages"] == 2 and edge["ok"]
    f = run("fan_laws", flow=2, pressure=800, n=rpm(1450), D=mm(500))
    tip = 1450 * math.pi / 30 * 0.25
    assert f["flow_number"] == NEAR(2 / (math.pi / 4 * 0.25 * tip)) and f[
        "pressure_number"
    ] == NEAR(800 / (0.6 * tip * tip))
    t = run("water_turbine", head=200, flow=1, n=rpm(750))
    nq = 750 / 200**0.75
    assert t["jets"] == math.ceil((nq / 10) ** 2) == 2 and t["bucket_width"] == NEAR(3.1 * t["jet_d"]) and t["ratio"] == NEAR(t["wheel_d"] / t["jet_d"])  # fmt: skip  # noqa: E501
    k = run("water_turbine", head=5, flow=10, n=rpm(200))
    ns = 3.65 * 0.86 * 200 * math.sqrt(10) / 5**0.75
    assert k["thoma"] == NEAR(6.4e-5 * ns**1.46) and k["wheel_d"] == NEAR(2 * (0.79 + 1.61e-3 * ns) * math.sqrt(10 * G) / (200 * math.pi / 30))  # fmt: skip  # noqa: E501
    assert ("below it" in full("water_turbine", head=5, flow=10, n=rpm(200))["formatted"]) == (
        k["suction_head_max"] < 0
    )
    c = run("fluid_coupling", power=45e3, n1=[100, "rad/s"], D=0.5)
    assert c["output_speed"] == NEAR(100 * (1 - c["slip"])) and c["efficiency"] == NEAR(
        1 - c["slip"]
    )
    # the speed of a piston with a rod, by its place
    r = run("piston_pump", cylinders=1, bore=mm(50), stroke=mm(60), n=rpm(200), rod_ratio=0.3)
    a = np.linspace(0, math.pi, 200_001)
    place = 0.03 * (1 - np.cos(a)) + 0.1 * (1 - np.sqrt(1 - (0.3 * np.sin(a)) ** 2))
    top = np.gradient(place, a).max() * 200 * math.pi / 30 * math.pi / 4 * 0.0025
    assert r["flow_max"] == NEAR(top, rel=1e-5) and r["irregularity"] == NEAR(
        (r["flow_max"] - r["flow_min"]) / r["flow"]
    )
    g = dict(type="cylindrical", wheel_d=mm(400), wheel_b=mm(60), wheel_n=rpm(1450), work_d=mm(50), work_length=mm(300), work_v=0.3, depth=mm(0.01), stock=mm(0.3))  # fmt: skip  # noqa: E501
    one = run("grinding", **g)
    assert one["removal_rate"] == NEAR(1e-5 * 0.02 * 0.3) and one["force_normal"] == NEAR(2.5 * one["force_tangent"]) and one["ok"]  # fmt: skip  # noqa: E501
    assert run("grinding", **{**g, "type": "surface"})["removal_rate"] == NEAR(6e-8) and not run("grinding", **{**g, "work_v": 2})["ok"] and not run("grinding", **{**g, "work_v": 0.1})["ok"]  # fmt: skip  # noqa: E501
    assert run("forging", d=mm(100), h=mm(150), h_end=mm(60), flow_stress=80e6)[
        "slenderness"
    ] == NEAR(1.5)
    b = dict(process="broaching", b=mm(8), rise=mm(0.05), teeth_cut=70, length=mm(40), v=0.1)
    assert run("gear_cutting", pitch=mm(10.8), **b)["ok"] and not run("gear_cutting", pitch=mm(10), **b)["ok"] and not run("gear_cutting", **{**b, "length": mm(5)}, pitch=mm(20))["ok"]  # fmt: skip  # noqa: E501


def test_quality_smaller_results() -> None:
    many = np.random.default_rng(3).normal(10, 0.1, (12, 8)).round(3).tolist()
    r = run("control_chart", data=many, low=9.6)
    d2, d3 = shop.spread(8)
    assert r["range_low"] == NEAR((d2 - 3 * d3) * r["sigma"]) and r["range_low"] > 0 and r["range_high"] == NEAR((d2 + 3 * d3) * r["sigma"]) and r["Cpk"] == NEAR((r["centre"] - 9.6) / 3 / r["sigma"])  # fmt: skip  # noqa: E501
    flat = run("control_chart", data=[*many, [10.0] * 8])
    assert flat["range_outside"] == [13]
    one = run("control_chart", type="individuals", data=[5, 5.1, 4.9, 5.2])
    assert one["low"] == NEAR(one["centre"] - 3 * one["sigma"])
    down = run("control_chart", type="individuals", data=[7, 6, 5, 4, 3, 2, 9, 1])
    assert down["six_in_a_row"] == [6]
    big = run("control_chart", type="p", data=[30, 50], sizes=[100, 120])
    assert big["low"] == NEAR(80 / 220 - 3 * math.sqrt(80 / 220 * 140 / 220 / 100))
    s = run("acceptance_sampling", AQL=0.01, LTPD=0.05)
    assert [q for q, _ in s["curve"]] == NEAR([0.005, 0.01, 0.03, 0.05, 0.075]) and s["curve"][2][1] == NEAR(binom.cdf(3, 132, 0.03))  # fmt: skip  # noqa: E501
    lot = run("acceptance_sampling", AQL=0.01, LTPD=0.05, lot=1000, n=132, c=3)
    assert lot["AOQL"] == NEAR(s["AOQL"] * (1 - 0.132)) and "not above the lot" in bad(
        "acceptance_sampling", lot=100, n=132, c=3
    )
    c = run("steam_cycle", p_boiler=15e6, T_boiler=deg(540), p_condenser=5e3, p_reheat=3.5e6, T_reheat=deg(500), p_bleed=5e5, gas_power=1e8)  # fmt: skip  # noqa: E501
    pts = {x["point"]: x for x in c["points"]}
    assert [pts[k]["p"] for k in ("live steam", "to reheat", "reheated", "bled", "to condenser")] == NEAR([15e6, 3.5e6, 3.5e6, 5e5, 5e3])  # fmt: skip  # noqa: E501
    assert pts["live steam"]["T_C"] == NEAR(540) and pts["reheated"]["T_C"] == NEAR(500) and pts["to condenser"]["T_C"] == NEAR(32.9, abs=0.1)  # fmt: skip  # noqa: E501
    for x in c["points"][:4]:
        assert state_pT(x["p"] / 1e6, x["T_C"] + 273.15)["h"] * 1e3 == NEAR(x["h"], rel=1e-6)
    assert c["steam_power"] == NEAR(1e8 / 0.36 * 0.64 * 0.8 * c["efficiency"])
    plain = run(
        "steam_cycle", p_boiler=4e6, T_boiler=deg(400), p_condenser=1e4, eta_turbine=1, eta_pump=1
    )
    water = sat_p(0.01)[1]
    pump = water["v"] * 3.99e3
    assert plain["work"] / 1e3 == NEAR(3214.5 - plain["points"][-1]["h"] / 1e3 - pump, rel=3e-4)
