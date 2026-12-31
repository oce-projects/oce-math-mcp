"""Workshop and 3D printer (D184): simulations, exact cases, published values."""

from __future__ import annotations

import itertools
import json
import math
from typing import Any

import numpy as np
import pytest

from tests.conftest import ROOT, call, ok

EXAMPLES = json.loads((ROOT / "tests/examples_v047.json").read_text(encoding="utf-8"))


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


PURE = {
    *(
        "ok",
        "cost_per_part",
        "tool_changes",
        "pecks",
        "safety",
        "stable",
        "shares",
        "belt_teeth",
        "ratio",
        "teeth_in_mesh",
    ),
    *(
        "cost",
        "patterns",
        "proven_least",
        "stock_needed",
        "used",
        "waste_share",
        "layout",
        "peak_ratio",
        "hardness",
    ),
    *(
        "flow_ratio",
        "margin",
        "layers",
        "solid_share",
        "categories",
        "grr",
        "part_variation",
        "repeatability",
    ),
    *("reproducibility", "share_of_tolerance", "share_of_variation", "verdict", "inertia_ratio"),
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


# ---------------------------------------------------------------- time


def test_time_of_a_turned_and_milled_part() -> None:
    turn = {
        "kind": "turn",
        "length": 0.1,
        "D": 0.04,
        "speed": 150,
        "f": 0.0002,
        "stock": 0.004,
        "depth": 0.002,
    }
    r = run("machining_time", cuts=[turn], rapid=1e9)
    rpm = 150 / (math.pi * 0.04)
    assert r["cuts"][0]["rpm"] == near(rpm) and r["cuts"][0]["passes"] == 2
    assert r["cutting_time"] == near(2 * 0.102 / (0.0002 * rpm / 60))
    face = {
        "kind": "mill",
        "length": 0.2,
        "width": 0.1,
        "D": 0.05,
        "n": [1000, "rpm"],
        "fz": 0.0001,
        "teeth": 5,
    }
    m = run("machining_time", cuts=[face], rapid=1e9)
    assert m["cuts"][0]["passes"] == 1 + math.ceil(0.05 / 0.03)
    assert m["cutting_time"] == near(3 * (0.2 + 0.05 + 0.004) / (0.0001 * 5 * 1000 / 60))
    wide = {**face, "width": 0.078}
    assert run("machining_time", cuts=[wide])["cuts"][0]["passes"] == 2
    many = run(
        "machining_time",
        cuts=[turn, {**face, "tool": "a"}, {**face, "tool": "a"}],
        batch=10,
        setup=600,
        load_time=30,
    )
    assert many["tool_changes"] == 2 and many["time_per_part"] == near(many["time_each"] + 60)
    holes = {
        "kind": "drill",
        "length": 0.03,
        "D": 0.01,
        "n": [1000, "rpm"],
        "f": 0.00015,
        "holes": 4,
    }
    assert run("machining_time", cuts=[holes])["cuts"][0]["passes"] == 4
    assert "unknown" in bad("machining_time", cuts=[{"kind": "turn", "diameter": 1}])


# ---------------------------------------------------------------- holding, drills, taps


def test_clamping_forces() -> None:
    v = run("workholding_force", kind="vise", force=300, lift=400, mu=0.2, safety=2)
    assert v["force_total"] == near(2 * 500 / 0.4)
    c = run(
        "workholding_force",
        kind="clamps",
        force=300,
        lift=100,
        mu=0.2,
        mu_base=0.1,
        safety=2,
        clamps=4,
    )
    assert c["force_each"] == near(2 * (1000 + 100) / 4)
    tall = run("workholding_force", kind="clamps", force=300, height=0.5, arm=0.05, safety=2)
    assert tall["force_total"] == near(6000)
    w = 2000 * math.pi / 30
    chuck = run(
        "workholding_force",
        kind="chuck",
        torque=40,
        radius=0.03,
        mu=0.2,
        safety=2,
        jaw_mass=0.5,
        n=[2000, "rpm"],
    )
    assert chuck["force_each"] == near(2 * 40 / 0.03 / 0.6 + 0.5 * 0.03 * w * w)
    assert "crush" in warned("workholding_force", force=3000, contact_area=1e-5, pressure_limit=1e8)


def test_drill_torque_is_the_integral_along_the_lips() -> None:
    r = run("drilling_tapping", d=0.01, f=0.00015, kc11=1.7e9, mc=0.25, pilot_d=0.004)
    chip = 0.075 * math.sin(math.radians(59))
    kc = 1.7e9 * chip**-0.25
    x = np.linspace(0.002, 0.005, 1001)
    assert r["torque"] == near(2 * np.trapezoid(kc * 0.000075 * x, x), 1e-6)
    whole = run("drilling_tapping", d=0.01, f=0.00015, kc11=1.7e9)
    assert whole["thrust"] > r["thrust"] and whole["torque"] == near(kc * 0.00015 * 1e-4 / 8)
    deep = run(
        "drilling_tapping", d=0.01, f=0.00015, kc11=1.7e9, n=[1000, "rpm"], depth=0.06, peck=0.02
    )
    assert deep["pecks"] == 3
    assert "clear the chips" in warned(
        "drilling_tapping", d=0.01, f=0.00015, kc11=1.7e9, n=[1000, "rpm"], depth=0.06
    )


def test_tap_of_the_makers_formula() -> None:
    """Makers of taps: T = P^2 D kc / 8000 with mm and N/mm2; M8 needs a hole of 6.8 mm."""
    r = run("drilling_tapping", kind="tap", size="M8", kc11=3e9)
    assert r["torque"] == near(1.25**2 * 8 * 3000 / 8000) and r["hole_d"] == near(6.8e-3, 0.004)
    assert "against breaking" in warned(
        "drilling_tapping", kind="tap", size="M8", kc11=3e9, breaking_torque=6
    )


# ---------------------------------------------------------------- chatter


def _cut(rpm: float, depth: float, milling: bool, zeta: float, turns: int = 90) -> bool:
    """A tool on a spring that cuts the wave of the tooth before: true if a small kick grows."""
    f0, k, kt, kr, teeth, d, ae = 300.0, 2e7, 7e8, 0.3, 3, 0.012, 0.004
    w0 = 2 * math.pi * f0
    m = k / w0**2
    c = 2 * zeta * m * w0
    period = 60 / rpm / (teeth if milling else 1)
    steps = max(60, int(period * f0 * 60))
    dt = period / steps
    angles = np.arange(steps) * 2 * math.pi / teeth / steps
    start = math.pi - math.acos(1 - 2 * ae / d)
    x, v = np.array([1e-9, 1e-9]), np.zeros(2)
    old = np.zeros((steps, 2))
    size = []
    for _ in range(turns if milling else turns // 2):
        top = 0.0
        for i in range(steps):
            force = np.zeros(2)
            if milling:
                for j in range(teeth):
                    a = (angles[i] + 2 * math.pi * j / teeth) % (2 * math.pi)
                    if start <= a <= math.pi:
                        s, co = math.sin(a), math.cos(a)
                        h = (x[0] - old[i, 0]) * s + (x[1] - old[i, 1]) * co
                        force += kt * depth * h * np.array([-co - kr * s, s - kr * co])
            else:
                force[0] = -2e9 * depth * (x[0] - old[i, 0])
            old[i] = x
            v = v + dt * (force - c * v - k * x) / m
            x = x + dt * v
            top = max(top, float(np.abs(x).max()))
        size.append(top)
    return size[-1] > size[len(size) // 3]


@pytest.mark.parametrize("rpm", [6100.0, 9000.0, 17500.0])
def test_turning_lobes_against_a_simulation(rpm: float) -> None:
    q = {"process": "turning", "frequency": 300, "stiffness": 2e7, "kt": 2e9, "damping": 0.04}
    limit = run("chatter_lobes", **q, n=[rpm, "rpm"], n_max=[30000, "rpm"])["depth_limit"]
    assert not _cut(rpm, 0.88 * limit, False, 0.04) and _cut(rpm, 1.12 * limit, False, 0.04)


def test_least_depth_of_turning_is_the_closed_form() -> None:
    r = run("chatter_lobes", process="turning", frequency=300, stiffness=2e7, kt=2e9, damping=0.04)
    assert r["depth_always_stable"] == near(2 * 2e7 * 0.04 * 1.04 / 2e9, 1e-4)
    assert r["chatter_frequency"] == near(300 * math.sqrt(1.08), 1e-3)


@pytest.mark.parametrize("rpm", [2500.0, 4000.0, 5800.0])
def test_milling_lobes_against_a_simulation(rpm: float) -> None:
    q = {
        "frequency": 300,
        "stiffness": 2e7,
        "damping": 0.04,
        "kt": 7e8,
        "kr": 0.3,
        "teeth": 3,
        "d": 0.012,
        "width": 0.004,
    }
    r = run("chatter_lobes", **q, n=[rpm, "rpm"], depth=0.001)
    limit = r["depth_limit"]
    assert limit >= r["depth_always_stable"] * (1 - 1e-6)
    assert not _cut(rpm, 0.8 * limit, True, 0.04) and _cut(rpm, 1.25 * limit, True, 0.04)
    assert r["stable"] is (limit > 0.001)


# ---------------------------------------------------------------- spindle and belt


def test_spindle_against_springs_and_beams() -> None:
    q = {"d": 0.03, "span": 0.12, "overhang": 0.05, "k_front": 2e8, "k_rear": 1e8}
    r = run("spindle_stiffness", **q, force=200)
    ei = 206e9 * math.pi / 64 * 0.03**4
    front, rear = 200 * (0.17 / 0.12), 200 * (0.05 / 0.12)
    # energy of the springs and of the bending moment
    energy = front**2 / 2 / 2e8 + rear**2 / 2 / 1e8 + 200**2 * 0.05**2 * (0.12 + 0.05) / (6 * ei)
    assert r["deflection"] == near(2 * energy / 200) and sum(r["shares"].values()) == near(1)
    best = r["best_span"]
    stiff = [
        run("spindle_stiffness", **{**q, "span": s})["stiffness"]
        for s in (0.97 * best, best, 1.03 * best)
    ]
    assert stiff[1] == max(stiff)


def test_belt_length_around_two_pulleys() -> None:
    r = run("timing_belt", pitch=0.002, z1=20, z2=60, center=0.15, torque=0.4)
    c, r1, r2 = r["center"], 0.02 / math.pi, 0.06 / math.pi
    lean = math.asin((r2 - r1) / c)
    assert 2 * c * math.cos(lean) + r1 * (math.pi - 2 * lean) + r2 * (math.pi + 2 * lean) == near(
        r["belt_length"]
    )
    assert r["belt_length"] == near(0.002 * r["belt_teeth"]) and 0.15 <= c < 0.152
    assert r["force"] == near(0.4 / r1) and r["teeth_in_mesh"] == near(
        20 * (math.pi - 2 * lean) / (2 * math.pi)
    )
    loop = {
        "pitch": 0.002,
        "z1": 20,
        "belt_teeth": 400,
        "force": 40,
        "strand_stiffness": 12000,
        "span": 0.3,
    }
    a = run("timing_belt", **loop, mass_per_length=0.009)
    assert a["stiffness"] == near(12000 / 0.3 + 12000 / (0.8 - 0.3 - 0.04))
    assert a["pluck_frequency"] == near(math.sqrt(40 / 0.009) / 0.6) and a["tight_side"] == near(60)
    slack = run("timing_belt", **loop, pretension=10)
    assert slack["stiffness"] == near(12000 / 0.3) and slack["tight_side"] == near(40)
    assert "jump" in warned("timing_belt", **loop, pretension=10)


# ---------------------------------------------------------------- cut lists


def _least_bars(sizes: list[float], stock: float) -> int:
    """Exact answer for a few pieces: every way to put them in bars."""
    best = len(sizes)
    for owner in itertools.product(range(len(sizes)), repeat=len(sizes) - 1):
        load: dict[int, float] = {0: sizes[0]}
        for s, o in zip(sizes[1:], owner, strict=True):
            load[o] = load.get(o, 0.0) + s
        if max(load.values()) <= stock + 1e-9:
            best = min(best, len(load))
    return best


def test_bars_are_the_least_possible() -> None:
    rng = np.random.default_rng(1)
    for _ in range(6):
        sizes = [float(x) for x in rng.integers(15, 60, 6) / 10]
        r = run("cutting_stock", pieces=[[s, 1] for s in sizes], stock=6)
        assert r["stock_needed"] == _least_bars(sizes, 6) and r["proven_least"]
    r = run("cutting_stock", pieces=[[1.2, 4], [0.75, 6], [2.1, 3]], stock=6, kerf=0.003, price=28)
    made = np.sum([x["times"] * np.array(x["pieces"]) for x in r["patterns"]], axis=0)
    assert list(made) == [4, 6, 3] and r["cost"] == 28 * r["stock_needed"]
    for x in r["patterns"]:
        n = sum(x["pieces"])
        assert np.dot(x["pieces"], [1.2, 0.75, 2.1]) + 0.003 * (n - 1) <= 6 + 1e-9
    # three pieces of 2 m fit in 6 m only without the saw cut
    assert run("cutting_stock", pieces=[[2, 3]], stock=6)["stock_needed"] == 1
    assert run("cutting_stock", pieces=[[2, 3]], stock=6, kerf=0.003)["stock_needed"] == 2
    assert "longer" in bad("cutting_stock", pieces=[[7, 1]], stock=6)


@pytest.mark.parametrize("turn", ["yes", "no"])
def test_pieces_on_sheets_do_not_overlap(turn: str) -> None:
    want = [[0.6, 0.4, 9], [0.3, 0.2, 14], [1.1, 0.35, 5]]
    r = run("cutting_stock", pieces=want, stock=[2.5, 1.25], kerf=0.003, rotate=turn)
    seen = [0, 0, 0]
    for sheet in r["layout"]:
        for i, x, y, a, b in sheet:
            seen[int(i) - 1] += 1
            size = want[int(i) - 1][:2]
            assert sorted((a, b)) == near(sorted(size)) and (
                turn == "yes" or (a, b) == (near(size[0]), near(size[1]))
            )
            assert x >= -1e-9 and y >= -1e-9 and x + a <= 2.5 + 1e-9 and y + b <= 1.25 + 1e-9
        for (_, x, y, a, b), (_, u, v, c, d) in itertools.combinations(sheet, 2):
            assert (
                x + a + 0.003 <= u + 1e-9
                or u + c + 0.003 <= x + 1e-9
                or y + b + 0.003 <= v + 1e-9
                or v + d + 0.003 <= y + 1e-9
            )
    assert seen == [9, 14, 5]


# ---------------------------------------------------------------- glue, coatings, tempering


def test_lap_joint_against_the_differential_equation() -> None:
    """Two bars in tension joined by springs in shear."""
    f, b, ell, g, tg = 2000.0, 0.025, 0.02, 0.9e9, 0.2e-3
    k1, k2 = 70e9 * 0.002, 205e9 * 0.0015
    n = 4000
    dx = ell / n
    # stretch s of the glue: s'' = G/tg (1/k1 + 1/k2) s; at the ends one bar carries everything
    a = np.zeros((n + 1, n + 1))
    rhs = np.zeros(n + 1)
    lam2 = g / tg * (1 / k1 + 1 / k2)
    for i in range(1, n):
        a[i, i - 1 : i + 2] = [1, -2 - lam2 * dx * dx, 1]
    a[0, :3], rhs[0] = [-1.5, 2, -0.5], -f / b / k1 * dx
    a[n, n - 2 :], rhs[n] = [0.5, -2, 1.5], f / b / k2 * dx
    tau = g / tg * np.linalg.solve(a, rhs)
    r = run(
        "adhesive_joint",
        force=f,
        width=b,
        overlap=ell,
        t1=0.002,
        t2=0.0015,
        E1=70e9,
        E2=205e9,
        G=g,
        bond=tg,
        strength=25e6,
    )
    assert r["peak_stress"] == near(float(np.abs(tau).max()), 2e-3) and r["mean_stress"] == near(
        f / b / ell
    )
    again = run(
        "adhesive_joint",
        force=r["force_allowed"],
        width=b,
        overlap=ell,
        t1=0.002,
        t2=0.0015,
        E1=70e9,
        E2=205e9,
        G=g,
        bond=tg,
    )
    assert again["peak_stress"] == near(25e6 / 3)


def test_faraday_law() -> None:
    """One ampere for an hour puts down 1.186 g of copper and 1.22 g of zinc."""
    for metal, grams in (("copper_acid", 1.186), ("zinc", 1.22), ("silver", 4.025)):
        r = run(
            "coating_thickness",
            metal=metal,
            current_density=100,
            area=0.01,
            time=3600,
            efficiency=1,
        )
        assert r["current"] == near(1) and r["mass"] == near(grams / 1000, 0.002)
        back = run(
            "coating_thickness",
            metal=metal,
            current_density=100,
            thickness=r["thickness"],
            efficiency=1,
        )
        assert back["time"] == near(3600) and back["growth_diameter"] == near(2 * r["thickness"])
    film = run("coating_thickness", kind="anodizing", current_density=150, thickness=15e-6, d=0.02)
    assert film["d_after"] == near(0.02 + 15e-6)
    # rule of the trade: minutes = 720 x thousandths of an inch / (A per square foot)
    assert film["time"] / 60 == near(720 * 15 / 25.4 / (150 / 10.7639), 0.03)


def test_tempering_equivalence() -> None:
    r = run(
        "temper_equivalent",
        T=[550, "C"],
        time=3600,
        T_new=[500, "C"],
        curve=[[400, 48], [500, 42], [600, 35]],
    )
    assert r["parameter"] == near(823.15 * 20)
    assert 773.15 * (20 + math.log10(r["time_equal"] / 3600)) == near(r["parameter"])
    assert r["hardness"] == near(38.5)
    back = run("temper_equivalent", hardness=38.5, curve=[[400, 48], [500, 42], [600, 35]])
    assert back["T_equal"] == near(550) and back["parameter"] == near(r["parameter"])
    assert run("temper_equivalent", T=[550, "C"], time_new=7200)["T_equal"] < 550


# ---------------------------------------------------------------- molten plastic


def test_slot_and_tube_become_newtonian() -> None:
    q = {"volume": 2e-5, "time": 1, "wall": 0.002, "flow_length": 0.1, "flow_width": 0.08, "n": 1}
    r = run("mold_filling", **q, K=200, runner_d=0.005, runner_length=0.08)
    assert r["cavity_drop"] == near(12 * 200 * 0.1 * 2e-5 / (0.08 * 0.002**3))
    assert r["runner_drop"] == near(8 * 200 * 0.08 * 2e-5 / (math.pi * 0.0025**4))
    core = run(
        "mold_filling",
        wall=0.002,
        core_d=0.04,
        core_length=0.05,
        E_hot=1e9,
        shrinkage=0.006,
        draft_deg=0,
        mu=0.4,
    )
    assert core["ejection_force"] == near(
        1e9 * 0.006 * 0.004 / (0.04 * 0.8) * math.pi * 0.04 * 0.05 * 0.4
    )
    free = run(
        "mold_filling",
        wall=0.002,
        core_d=0.04,
        core_length=0.05,
        E_hot=1e9,
        shrinkage=0.006,
        draft_deg=core["draft_free_deg"] + 0.1,
    )
    assert free["ejection_force"] == 0


def test_power_law_in_a_slot_against_its_profile() -> None:
    k, n, h, w, q = 10000.0, 0.35, 0.002, 0.08, 2e-5
    r = run("mold_filling", volume=q, time=1, wall=h, flow_length=0.1, flow_width=w, K=k, n=n)
    y = np.linspace(0, h / 2, 100_001)
    shear = (r["cavity_drop"] / 0.1 * y / k) ** (1 / n)
    speed = np.concatenate([[0], np.cumsum((shear[1:] + shear[:-1]) / 2 * np.diff(y))])
    speed = speed[-1] - speed
    assert 2 * w * np.trapezoid(speed, y) == near(q, 1e-5)


def test_extruder_push_and_limits() -> None:
    q = {
        "nozzle_d": 0.0004,
        "K": 200,
        "n": 1,
        "melt_length": 0.01,
        "melt_d": 0.002,
        "nozzle_length": 0.0006,
    }
    r = run("extruder_push", flow=1e-8, **q)
    tube = 8 * 200 * 1e-8 / math.pi
    r1, r2 = 0.0002, 0.001
    cone = tube / math.tan(math.radians(30)) / 3 * (r1**-3 - r2**-3)
    assert r["pressure"] == near(tube * (0.0006 / r1**4 + 0.01 / r2**4) + cone, 1e-4)
    assert r["force"] == near(r["pressure"] * math.pi / 4 * 0.00175**2)
    m = run("extruder_push", flow=1e-8, **q, motor_torque=0.1, ratio=3, gear_d=0.011, grip=30)
    assert m["push_of_motor"] == near(0.1 * 3 * 0.85 * 2 / 0.011) and m["push_available"] == 30
    assert run("extruder_push", flow=m["flow_limit"], **q)["force"] == near(30, 1e-6)
    assert "grinds" in warned("extruder_push", flow=1.1 * m["flow_limit"], **q, grip=30)


def test_print_of_a_solid_cube() -> None:
    q = {
        "volume": 1e-6,
        "area": 6e-4,
        "height": 0.01,
        "horizontal_area": 2e-4,
        "speed": 0.1,
        "acceleration": 1e9,
        "waste": 0,
    }
    r = run("print_job", **q, infill=1, travel_share=0, layer_change=0, warm_up=0)
    assert r["plastic_volume"] == near(1e-6) and r["time"] == near(
        1e-6 / (0.45e-3 * 0.2e-3 * 0.1), 1e-6
    )
    assert r["mass"] == near(1.24e-3) and r["layers"] == 50
    shell = run("print_job", **q, infill=0, walls=2, top_bottom=3)
    assert shell["plastic_volume"] == near(4e-4 * 0.9e-3 + 2e-4 * 0.6e-3)
    slow = run("print_job", **{**q, "acceleration": 1}, segment=0.02)
    assert slow["mean_speed"] == near(0.02 / (0.02 / 0.1 + 0.1))
    tiny = run("print_job", **{**q, "acceleration": 1}, segment=0.001)
    assert tiny["mean_speed"] == near(0.001 / (2 * math.sqrt(0.001)))
    hot = run("print_job", **q, max_flow=4.5e-9)
    assert hot["flow"] == near(4.5e-9, 1e-6)


# ---------------------------------------------------------------- supply, gauge, measures


def test_supply_fuses_and_wires() -> None:
    loads = [
        {"name": "bed", "power": 300, "duty": 0.6},
        {"power": 60, "peak": 2},
        {"current": 0.5, "voltage": 12},
    ]
    r = run("power_budget", voltage=24, loads=loads, length=1)
    assert r["peak_power"] == near(300 + 120 + 6) and r["mean_power"] == near(180 + 60 + 6)
    assert r["supply_power"] == near(1.25 * 426)
    bed = r["branches"][0]
    assert (
        bed["fuse"] == 20
        and bed["wire_mm2"] == 2.5
        and bed["drop"] == near(2 * 0.0225 * 12.5 / 2.5)
    )
    far = run("power_budget", voltage=24, loads=[loads[0]], length=10)["branches"][0]
    assert far["drop"] <= 0.03 * 24 and far["wire_mm2"] == 10
    assert "too large" in warned("power_budget", voltage=12, loads=[{"power": 5000}])


def test_gauge_study_finds_the_spread_put_in() -> None:
    rng = np.random.default_rng(5)
    o, k, r = 40, 60, 6
    x = (
        rng.normal(0, 0.3, (o, 1, 1))
        + rng.normal(0, 1.0, (1, k, 1))
        + rng.normal(0, 0.2, (o, k, r))
    )
    a = run("gauge_rr", data=(10 + x).tolist(), tolerance=6)
    assert a["repeatability"] == near(0.2, 0.02) and a["reproducibility"] == near(0.3, 0.25)
    assert a["part_variation"] == near(1.0, 0.2)
    assert a["grr"] == near(math.hypot(a["repeatability"], a["reproducibility"]))
    assert a["share_of_tolerance"] == near(a["grr"]) and a["verdict"] == "not acceptable"
    assert a["categories"] == int(1.41 * a["part_variation"] / a["grr"])
    assert "at least 2" in bad("gauge_rr", data=[[1, 2], [3, 4]])


def test_corrected_measures() -> None:
    r = run(
        "length_measurement", length=0.25, T_part=[27, "C"], T_scale=[20, "C"], alpha_part=23e-6
    )
    assert r["length_20"] == near(0.25 / (1 + 23e-6 * 7))
    same = run("length_measurement", length=0.25, T_part=[30, "C"])
    assert same["length_20"] == near(0.25)
    # wires touch the flanks: distance from the centre of a circle in a 60 degree groove
    t = run("length_measurement", thread_d=0.02, P=0.0025, wire_d=0.0016)
    groove = (0.02 - 0.649519 * 0.0025) / 2 - 0.0025 / 4 / math.tan(math.radians(30))
    assert t["over_wires"] == near(
        2 * (groove + 0.0008 / math.sin(math.radians(30)) + 0.0008), 1e-6
    )
    s = run("length_measurement", sine_bar=0.1, angle_deg=30)
    assert s["blocks"] == near(0.05) and run("length_measurement", sine_bar=0.1, blocks=0.05)[
        "angle_deg"
    ] == near(30)


# ---------------------------------------------------------------- operations that grew


def test_resonance_growth_and_cutting_speed() -> None:
    q = {
        "type": "screw",
        "mass": 5,
        "speed": 0.05,
        "acceleration": 1,
        "lead": 0.008,
        "holding_torque": 1.2,
        "motor_inertia": 3e-5,
    }
    r = run("axis_drive", **q)
    seen = 3e-5 + 5 * (0.008 / (2 * math.pi)) ** 2
    assert r["resonance"] == near(math.sqrt(50 * 1.2 / seen) / (2 * math.pi)) and r[
        "resonance_rpm"
    ] == near(r["resonance"] * 0.3)
    bed = run(
        "heated_bed",
        width=0.3,
        length=0.3,
        T_bed=[100, "C"],
        mass=1.0,
        power=500,
        thickness=0.004,
        supports_span=0.25,
    )
    assert bed["growth"] == near(23e-6 * 75 * 0.3)
    load = 1.0 * 9.80665 / 0.09
    assert bed["sag"] == near(0.0256 * load * 0.25**4 / (70e9 * 0.004**3 / (12 * (1 - 0.33**2))))
    cut = {
        "power": 1000,
        "wavelength": 1.07e-6,
        "spot_d": 1e-4,
        "absorption": 0.4,
        "rho": 7850,
        "cp": 600,
        "T_change": 1500,
    }
    v = run("laser_spot", **cut, thickness=0.003, contour=2)
    assert run("laser_spot", **cut, speed=v["speed_max"])["depth_max"] == near(0.003) and v[
        "cut_time"
    ] == near(2 / v["speed_max"])
