"""Machine elements of the classic handbooks (D207), and the plan of the topics of a handbook."""

from __future__ import annotations

import importlib.util
import json
import math
from typing import Any

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp

from oce_math_mcp.auto import catalogue
from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v065.json").read_text(encoding="utf-8"))
G = 9.80665
MU0 = 4e-7 * math.pi


def mm(x: float) -> list[Any]:
    return [x, "mm"]


def rpm(x: float) -> list[Any]:
    return [x, "rpm"]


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


def test_plan_of_the_handbook() -> None:
    rows = json.loads((ROOT / "docs/handbook_topics.json").read_text(encoding="utf-8"))
    names = set(catalogue()) | {"project_guide"}
    for r in rows:
        assert not [o for o in r["operations"] if o not in names], r
        assert r["status"] in ("covered", "partial", "missing", "other tool")
        assert bool(r["missing"]) == (r["status"] != "covered") or r["status"] == "missing", r
        assert (r["step"] == 0) == (r["status"] in ("covered", "other tool")), r
        assert r["status"] != "covered" or r["operations"], r
    assert len(rows) >= 348 and len({(r["book"], r["section"], r["topic"]) for r in rows}) == len(
        rows
    )
    spec = importlib.util.spec_from_file_location(
        "handbook_page", ROOT / "tools/docs/handbook_page.py"
    )
    assert spec and spec.loader
    page = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(page)
    assert page.page() == (ROOT / "docs/HANDBOOK.md").read_text(encoding="utf-8"), (
        "run tools/docs/handbook_page.py"
    )


# ------------------------------------------------------------------ joints and movements


def test_universal_joint_by_its_vectors() -> None:
    b = math.radians(25)
    r = run("universal_joint", angle_deg=25, n=[100, "rad/s"], T=10, J=0.02)
    a = np.linspace(0, 2 * math.pi, 200_001)
    # the arms of the cross stay square: tan(out) = tan(in) cos(b), so the output follows by its derivative
    out = np.unwrap(np.arctan2(np.sin(a) * math.cos(b), np.cos(a)))
    speed = np.gradient(out, a) * 100
    assert r["speed_max"] == NEAR(speed[5:-5].max(), rel=1e-5) and r["speed_min"] == NEAR(
        speed[5:-5].min(), rel=1e-5
    )
    assert r["acceleration_max"] == NEAR(
        np.abs(np.gradient(speed, a)[10:-10]).max() * 100, rel=1e-4
    )
    assert r["lag_max_deg"] == NEAR(math.degrees(np.abs(out - a).max()), rel=1e-5)
    assert r["ripple"] == NEAR((r["speed_max"] - r["speed_min"]) / 100) and r["inertia_torque"] == NEAR(0.02 * r["acceleration_max"])  # fmt: skip  # noqa: E501
    assert r["torque_max"] == NEAR(10 / math.cos(b)) and r["yoke_moment"] == NEAR(10 * math.tan(b))


def test_two_universal_joints() -> None:
    assert run("universal_joint", angle_deg=20, angle2_deg=20, n=rpm(1000))["ripple"] == NEAR(
        0, abs=1e-12
    )
    assert run("universal_joint", angle_deg=20, angle2_deg=15, n=rpm(1000))[
        "equivalent_angle_deg"
    ] == NEAR(math.sqrt(175))
    crossed = run("universal_joint", angle_deg=20, angle2_deg=15, yokes="crossed", n=rpm(1000))
    assert crossed["equivalent_angle_deg"] == NEAR(25)
    # the sum of two joints with small angles, followed through the middle shaft
    one, two = math.radians(8), math.radians(5)
    a = np.linspace(0, 2 * math.pi, 100_001)
    middle = np.unwrap(np.arctan2(np.sin(a) * math.cos(one), np.cos(a)))
    last = np.unwrap(np.arctan2(np.sin(middle) / math.cos(two), np.cos(middle)))
    speed = np.gradient(last, a)[5:-5]
    r = run("universal_joint", angle_deg=8, angle2_deg=5, n=rpm(1000))
    assert r["ripple"] == NEAR(speed.max() - speed.min(), rel=0.01)
    assert "0 to 60" in bad("universal_joint", angle_deg=70, n=rpm(10)) and "angle2_deg" in bad("universal_joint", angle_deg=7, yokes="aligned", n=rpm(10))  # fmt: skip  # noqa: E501
    assert "0 to 60" in bad("universal_joint", angle_deg=7, angle2_deg=61, n=rpm(10))


@pytest.mark.parametrize("slots", [3, 4, 6, 10])
def test_geneva_wheel(slots: int) -> None:
    c, w = 0.1, 2 * math.pi
    r = run("geneva_wheel", slots=slots, centre=mm(100), n=rpm(60), pin_d=mm(8), J=0.01, T_load=0.5)
    crank = r["crank_radius"]
    half = math.pi / slots
    assert math.hypot(crank, r["wheel_radius"]) == NEAR(c) and crank / r["wheel_radius"] == NEAR(
        math.tan(half)
    )
    # angle of the wheel from the place of the pin
    reach = math.pi / 2 - half
    a = np.linspace(-reach, reach, 400_001)
    wheel = np.arctan2(crank * np.sin(a), c - crank * np.cos(a))
    assert math.degrees(wheel[-1] - wheel[0]) == NEAR(r["index_deg"])
    speed = np.gradient(wheel, a)
    turn = np.gradient(speed, a)
    assert r["speed_ratio_max"] == NEAR(speed.max(), rel=1e-6) and r["acceleration_max"] == NEAR(np.abs(turn[3:-3]).max() * w * w, rel=1e-4)  # fmt: skip  # noqa: E501
    assert r["acceleration_start"] == NEAR(abs(turn[3]) * w * w, rel=1e-3)
    assert r["index_time"] == NEAR(2 * reach / w) and r["index_time"] + r["dwell_time"] == NEAR(1)
    assert r["slot_depth"] == NEAR(r["wheel_radius"] - (c - crank) + 0.004 + 0.002) and r["lock_radius_max"] == NEAR(crank - 0.004)  # fmt: skip  # noqa: E501
    assert r["torque_max"] == NEAR(0.01 * r["acceleration_max"] + 0.5) and r["pin_force_max"] == NEAR(r["torque_max"] / (c - crank))  # fmt: skip  # noqa: E501
    quick = run("geneva_wheel", slots=slots, centre=mm(100), n=rpm(240))
    assert quick["index_time"] == NEAR(r["index_time"] / 4) and quick["dwell_time"] == NEAR(
        r["dwell_time"] / 4
    )
    assert quick["lock_radius_max"] == NEAR(crank - 0.006)
    assert "3 or more" in bad("geneva_wheel", slots=2, centre=mm(100), n=rpm(60))


# ------------------------------------------------------------------ dampers and springs


def test_shock_absorber() -> None:
    r = run("shock_absorber", mass=100, v=1.5, force=500, stroke=mm(50), efficiency=1, per_hour=600)
    assert (
        r["energy"] == NEAR(112.5 + 25)
        and r["force_max"] == NEAR(2750)
        and r["deceleration"] == NEAR(22.5)
    )
    assert 1.5**2 / (2 * r["deceleration"]) == NEAR(0.05) and r["effective_mass"] == NEAR(
        2 * 137.5 / 2.25
    )
    assert r["work_of_force"] == NEAR(25)
    assert "too small" in bad("shock_absorber", mass=100, v=1.5, force=500, deceleration_max=5.5)
    assert r["energy_per_hour"] == NEAR(82_500) and r["stop_time"] == NEAR(1.5 / 22.5)
    found = run("shock_absorber", mass=100, v=1.5, force=500, deceleration_max=30)
    assert found["deceleration"] == NEAR(30) and run("shock_absorber", mass=100, v=1.5, force=500, stroke=found["stroke"])["deceleration"] == NEAR(30)  # fmt: skip  # noqa: E501
    fall = run("shock_absorber", mass=10, drop=0.5, stroke=mm(40))
    assert fall["energy"] == NEAR(10 * G * 0.54)
    door = run("shock_absorber", J=20, omega=[1, "rad/s"], radius=0.8, stroke=mm(25))
    assert door["kinetic_energy"] == NEAR(10) and door["stop_time"] == NEAR(0.05 / 0.8)
    assert "efficiency" in bad("shock_absorber", mass=1, v=1, stroke=0.1, efficiency=2)
    assert "too small" in bad("shock_absorber", mass=1, v=1, force=500, deceleration_max=10)


def test_gas_spring_by_energy() -> None:
    p = dict(mass=12, cog=[mm(300), mm(20)], lid_point=[mm(200), mm(-10)], frame_point=[mm(40), mm(-180)], open_deg=80, handle=mm(600), springs=2)  # fmt: skip  # noqa: E501
    r = run("gas_spring", force=150, progression=1, **p)
    # with a constant force the work of hand, springs and weight is in balance on the whole way
    hand = quad(lambda a: np.interp(a, [x["deg"] for x in many], [x["hand"] for x in many]) * 0.6 * math.pi / 180, 0, 80, limit=400)[0] if (many := _path(p)) else 0  # fmt: skip  # noqa: E501
    lift = 12 * G * (0.3 * math.sin(math.radians(80)) + 0.02 * math.cos(math.radians(80)) - 0.02)
    assert hand + 2 * 150 * (r["length_open"] - r["length_closed"]) == NEAR(lift, rel=2e-3)
    assert r["length_closed"] == NEAR(math.hypot(0.16, 0.17)) and r["force_cold"] == NEAR(
        150 * 263.15 / 293.15
    )
    chosen = run("gas_spring", **p)
    assert chosen["ok"] and all(x["hand"] <= 0 for x in chosen["path"] if x["deg"] >= 40)
    half = run("gas_spring", **{**p, "springs": 1})
    assert half["force"] == NEAR(2 * chosen["force"])
    # a lid hinged on the other side is the mirror of this one
    flip = {
        k: [[-v[0][0], "mm"], v[1]]
        for k, v in p.items()
        if k in ("cog", "lid_point", "frame_point")
    }  # type: ignore[index]
    other = run("gas_spring", **{**p, **flip})
    assert other["force"] == NEAR(chosen["force"]) and other["hand_force_closed"] == NEAR(
        chosen["hand_force_closed"]
    )
    weak = run("gas_spring", force=20, **p)
    assert (
        not weak["stays_open_cold"]
        and weak["self_opens_at_deg"] is None
        and weak["hand_force_max"] > 0
    )


def _path(p: dict[str, Any]) -> list[dict[str, float]]:
    """Hand force every half degree, from rides that end there."""
    out = []
    for a in np.arange(0, 81, 2.0):
        q = {**p, "open_deg": max(float(a), 2.0)}
        r = run("gas_spring", force=150, progression=1, **q)
        out.append({"deg": float(a), "hand": r["path"][0 if a == 0 else -1]["hand"]})
    return out


def test_gas_spring_numbers() -> None:
    p = dict(
        mass=12,
        cog=[mm(300), 0],
        lid_point=[mm(200), 0],
        frame_point=[mm(40), mm(-180)],
        open_deg=90,
        springs=2,
    )
    r = run("gas_spring", force=150, progression=1.4, **p)
    short, long = math.hypot(0.16, 0.18), math.hypot(0.04, 0.38)
    assert (
        r["length_max"] == NEAR(long)
        and r["stroke"] == NEAR(long - short)
        and r["force_hot"] == NEAR(150 * 323.15 / 293.15)
    )
    # closed: springs at their shortest, arm by the area of the triangle; the handle at twice the centre of mass
    arm = 0.2 * 0.18 / short
    assert r["hand_force_closed"] == NEAR((12 * G * 0.3 - 2 * 150 * 1.4 * arm) / 0.6)
    middle = next(x for x in r["path"] if x["deg"] == NEAR(45))
    b = np.array([0.2, 0.2]) / math.sqrt(2)
    u = b - np.array([0.04, -0.18])
    size = float(np.linalg.norm(u))
    push = 150 * (1 + 0.4 * (long - size) / (long - short))
    assert middle["hand"] == NEAR(
        (12 * G * 0.3 / math.sqrt(2) - 2 * push * (b[0] * u[1] - b[1] * u[0]) / size) / 0.6
    )
    chosen = run("gas_spring", hold_from_deg=45, margin=1, **p)
    assert all(x["hand"] <= 1e-9 for x in chosen["path"] if x["deg"] >= 45)
    less = run("gas_spring", force=0.98 * chosen["force"], **p)
    assert any(x["hand"] > 0 for x in less["path"] if x["deg"] >= 45)
    assert (
        "latch" in full("gas_spring", force=400, **p)["formatted"]
        and "latch" not in full("gas_spring", force=50, **p)["formatted"]
    )


def test_gas_spring_refusals() -> None:
    p = dict(
        mass=12,
        cog=[mm(300), 0],
        lid_point=[mm(200), 0],
        frame_point=[mm(40), mm(-180)],
        open_deg=90,
    )
    assert "[x, y] from the hinge" in bad("gas_spring", **{**p, "cog": 3}) and "do not change" in bad("gas_spring", **{**p, "frame_point": [0, 0]})  # fmt: skip  # noqa: E501
    assert "lid shut" in bad("gas_spring", **{**p, "frame_point": [mm(-100), mm(300)]})
    assert "no spring" in bad(
        "gas_spring", **{**p, "hold_from_deg": 90, "open_deg": 100, "cog": [mm(300), mm(200)]}
    )
    assert not run(
        "gas_spring",
        **{**p, "frame_point": [mm(150), mm(-20)], "lid_point": [mm(200), 0], "force": 5000},
    )["fits"]


def test_leaf_spring_by_its_curvature() -> None:
    e, b, t, arm = 206e9, 0.04, 0.004, 0.3
    for leaves, full_ in ((1, 1), (5, 1), (6, 2)):
        r = run("leaf_spring", F=200, length=arm, b=b, t=t, leaves=leaves, full_leaves=full_)

        def inertia(x: float, n: int = leaves, f: int = full_) -> float:
            """Width of the trapezium at x from the free end."""
            return (f + (n - f) * x / arm) * b * t**3 / 12

        bend = quad(lambda x, i=inertia: 200 * x * x / (e * i(x)), 0, arm)[0]
        assert r["deflection"] == NEAR(bend, rel=1e-6) and r["stress"] == NEAR(
            6 * 200 * arm / (leaves * b * t * t)
        )
        assert r["energy"] == NEAR(100 * bend)
    semi = run(
        "leaf_spring", F=400, length=2 * arm, b=b, t=t, type="semi_elliptic", strength=[900, "MPa"]
    )
    one = run("leaf_spring", F=200, length=arm, b=b, t=t, strength=[900, "MPa"])
    assert semi["deflection"] == NEAR(one["deflection"]) and semi["stress"] == NEAR(one["stress"]) and semi["safety"] == NEAR(one["safety"])  # fmt: skip  # noqa: E501
    assert semi["force"] == NEAR(400) and one["safety"] == NEAR(900e6 / one["stress"])
    assert semi["energy"] == NEAR(2 * one["energy"]) and semi["stiffness"] == NEAR(
        2 * one["stiffness"]
    )
    assert run("leaf_spring", deflection=one["deflection"], length=arm, b=b, t=t)["force"] == NEAR(
        200
    )
    assert "Give F" in bad("leaf_spring", length=arm, b=b, t=t) and "full_leaves" in bad("leaf_spring", F=1, length=arm, b=b, t=t, full_leaves=2)  # fmt: skip  # noqa: E501


# ------------------------------------------------------------------ motors and bearings without contact


def test_linear_motor_by_steps() -> None:
    p = dict(
        mass=10,
        stroke=0.5,
        v=2,
        a=20,
        dwell=0.2,
        friction=0.01,
        force=15,
        incline_deg=30,
        attraction=300,
    )
    r = run("linear_motor", k_force=60, R=2, R_th=0.5, ambient=30, **p)
    drag = 0.01 * (10 * G * math.cos(math.radians(30)) + 300)
    climb = 10 * G / 2
    dt = 1e-4
    forces = []
    for way in (1, -1):
        x = v = 0.0
        while x < 0.5 - 1e-9 and len(forces) < 100_000:
            a = 20 if v < 2 - 1e-9 and 0.5 - x > v * v / 40 else -20 if 0.5 - x <= v * v / 40 else 0
            v, x = max(v + a * dt, 1e-3), x + v * dt
            forces.append(10 * a + drag + 15 + way * climb)
        forces += [climb] * 2000
    assert r["force_rms"] == NEAR(math.sqrt(np.mean(np.square(forces))), rel=0.01)
    assert r["force_peak"] == NEAR(200 + drag + 15 + climb) and r["cycle_time"] == NEAR(2 * (0.35 + 0.2)) and r["cycle_time"] == NEAR(len(forces) * dt, rel=0.01)  # fmt: skip  # noqa: E501
    assert r["move_time"] == NEAR(0.35)
    assert r["current_rms"] == NEAR(r["force_rms"] / 60) and r["copper_loss"] == NEAR(
        3 * r["current_rms"] ** 2
    )
    assert r["T_coil"] == NEAR(30 + 0.5 * r["copper_loss"]) and r["current_peak"] == NEAR(
        r["force_peak"] / 60
    )
    short = run("linear_motor", **{**p, "stroke": 0.05})
    assert short["speed"] == NEAR(1.0) and short["move_time"] == NEAR(0.1)


def test_hydrostatic_pad() -> None:
    p = dict(R=mm(60), r=mm(30), supply=[6, "MPa"], mu=0.03)
    r = run("hydrostatic_pad", load=20_000, gap=mm(0.05), n=[30, "rad/s"], **p)
    # the pressure falls as the logarithm of the radius outside the recess
    k = r["recess_pressure"]
    lift = (
        math.pi * 0.03**2 * k
        + quad(lambda x: 2 * math.pi * x * k * math.log(0.06 / x) / math.log(2), 0.03, 0.06)[0]
    )
    assert lift == NEAR(20_000) and r["load_max"] == NEAR(20_000 / r["pressure_ratio"])
    slope = k / math.log(2) / 0.045
    assert r["flow"] == NEAR(2 * math.pi * 0.045 * 5e-5**3 / (12 * 0.03) * slope)
    assert r["friction_power"] == NEAR(
        quad(lambda x: 2 * math.pi * x * 0.03 * (30 * x) ** 2 / 5e-5, 0.03, 0.06)[0]
    )
    # stiffness: a capillary that gives this flow at this gap, then the gap changes a little
    resist = (6e6 - k) / r["flow"]

    def load(h: float) -> float:
        out = k / r["flow"] * (5e-5 / h) ** 3
        return 20_000 / k * 6e6 * out / (out + resist)

    assert r["stiffness"] == NEAR((load(5e-5 - 1e-9) - load(5e-5 + 1e-9)) / 2e-9, rel=1e-5)
    assert r["oil_warming"] == NEAR((r["pump_power"] + r["friction_power"]) / r["flow"] / 1.7e6) and r["pump_power"] == NEAR(6e6 * r["flow"])  # fmt: skip  # noqa: E501
    assert not run("hydrostatic_pad", load=5_000, gap=mm(0.05), **p)["ok"]
    assert "larger pad" in bad("hydrostatic_pad", load=1e6, gap=mm(0.05), **p) and "smaller than R" in bad("hydrostatic_pad", load=1, gap=mm(0.05), **{**p, "r": mm(70)})  # fmt: skip  # noqa: E501


def test_magnetic_bearing() -> None:
    p = dict(turns=200, pole_area=[4, "cm2"], gap=mm(0.5), angle_deg=22.5)
    lean = math.cos(math.radians(22.5))

    def pull(i: float, g: float) -> float:
        field = MU0 * 200 * i / (2 * g)
        return 2 * field**2 * 4e-4 / (2 * MU0) * lean

    one = run("magnetic_bearing", current=3, **p)
    assert (
        one["force"] == NEAR(pull(3, 5e-4)) and one["B"] == NEAR(MU0 * 200 * 3 / 1e-3) and one["ok"]
    )
    assert (
        pull(one["current_max"], 5e-4) == NEAR(one["force_max"])
        and not run("magnetic_bearing", current=10, **p)["ok"]
    )
    two = run("magnetic_bearing", bias=2, load=100, mass=5, **p)

    def both(i: float, x: float) -> float:
        return pull(2 + i, 5e-4 - x) - pull(2 - i, 5e-4 + x)

    assert two["force_per_ampere"] == NEAR(both(1e-4, 0) / 1e-4, rel=1e-6) and two["negative_stiffness"] == NEAR(both(0, 1e-9) / 1e-9, rel=1e-5)  # fmt: skip  # noqa: E501
    assert two["control_current"] == NEAR(100 / two["force_per_ampere"]) and two[
        "bias_force"
    ] == NEAR(pull(2, 5e-4))
    assert (
        two["B_bias"] == NEAR(MU0 * 200 * 2 / 1e-3)
        and not run("magnetic_bearing", bias=4, load=300, **p)["ok"]
    )
    fall = solve_ivp(
        lambda t, y: [y[1], two["negative_stiffness"] * y[0] / 5],
        (0, 0.01),
        [1e-9, 0],
        rtol=1e-10,
        atol=1e-16,
    )
    assert fall.y[0, -1] == NEAR(1e-9 * math.cosh(two["unstable_pole"] * 0.01), rel=1e-5)
    assert not run("magnetic_bearing", bias=2, load=400, **p)["ok"] and "Give current" in bad(
        "magnetic_bearing", **p
    )


# ------------------------------------------------------------------ seals, rings, cones


def test_face_seal() -> None:
    p = dict(d_out=mm(60), d_in=mm(50), d_balance=mm(52), pressure=[1, "MPa"], n=[300, "rad/s"])
    r = run("face_seal", pv_max=20e6, flow=[2, "L/min"], **p)
    area = math.pi / 4 * (0.06**2 - 0.05**2)
    closing = math.pi / 4 * (0.06**2 - 0.052**2) * 1e6 + 0.15e6 * area
    assert r["closing_force"] == NEAR(closing) and r["face_pressure"] == NEAR(
        closing / area - 0.5e6
    )
    assert r["speed"] == NEAR(300 * 0.0275) and r["friction_power"] == NEAR(
        0.1 * r["face_pressure"] * area * 8.25
    )
    assert r["pv"] == NEAR(r["face_pressure"] * 8.25) and r["fluid_warming"] == NEAR(r["friction_power"] / (2e-3 / 60 * 4.17e6)) and r["ok"]  # fmt: skip  # noqa: E501
    assert not run("face_seal", pv_max=1e6, **p)["ok"]
    opened = full("face_seal", **{**p, "d_balance": mm(58), "spring_pressure": 1e4})
    assert (
        not opened["result"]["ok"]
        and "OPENS" in opened["formatted"]
        and opened["result"]["friction_power"] == 0
    )
    assert "d_in below" in bad("face_seal", **{**p, "d_in": mm(70)})


def test_slewing_ring() -> None:
    n, d, a = 60, 0.5, math.radians(45)
    r = run(
        "slewing_ring",
        F_axial=5000,
        M=8000,
        d=d,
        balls=n,
        bolts=24,
        bolt_circle=0.56,
        C0=400e3,
        bolt_force=20e3,
    )
    # a stiff ring under a moment: the load goes as the distance from its axis
    places = [2 * math.pi * k / n for k in range(n)]
    share = [
        5000 / n + 8000 * d / 2 * math.cos(x) / sum((d / 2 * math.cos(y)) ** 2 for y in places)
        for x in places
    ]
    assert r["ball_load_max"] == NEAR(max(share) / math.sin(a)) and r["equivalent_axial"] == NEAR(
        5000 + 4.37 * 16_000
    )
    bolts = [2 * math.pi * k / 24 for k in range(24)]
    pull = 8000 * 0.28 / sum((0.28 * math.cos(y)) ** 2 for y in bolts) - 5000 / 24
    assert r["bolt_pull"] == NEAR(pull) and r["bolt_safety"] == NEAR(20e3 / pull) and r["static_safety"] == NEAR(400e3 / r["equivalent_axial"])  # fmt: skip  # noqa: E501
    assert r["friction_torque"] == NEAR(0.003 * (4.4 * 8000 + 2500)) and r["ok"]
    side = run("slewing_ring", F_radial=3000, d=d, balls=n)
    assert (
        side["friction_torque"] == NEAR(0.003 * 2.2 * 1500)
        and run("slewing_ring", M=100, d=d, balls=n)["ok"]
    )
    assert side["ball_load_max"] == NEAR(2.5 * 3000 / n / math.cos(a)) and side[
        "equivalent_axial"
    ] == NEAR(3.44 * 3000)
    assert not run("slewing_ring", F_axial=5000, d=d, balls=n, ball_max=10)["ok"] and not run("slewing_ring", F_axial=5000, d=d, balls=n, C0=7000)["ok"]  # fmt: skip  # noqa: E501
    assert "Give F_axial" in bad("slewing_ring", d=d, balls=n) and "20 to 75" in bad("slewing_ring", F_axial=1, d=d, balls=n, contact_deg=5)  # fmt: skip  # noqa: E501


def test_cones() -> None:
    r = run(
        "cone_taper",
        taper="7/24",
        D=mm(44.45),
        length=mm(65.4),
        F=10_000,
        sine_bar=mm(100),
        friction=0.2,
    )
    assert r["angle_deg"] == NEAR(16 + 35 / 60 + 39.4 / 3600, abs=2e-5) and r["d"] == NEAR(
        0.04445 - 0.0654 * 7 / 24
    )
    half = math.radians(r["half_angle_deg"])
    assert r["sine_blocks"] == NEAR(0.1 * math.sin(2 * half)) and r["self_locking"]
    press = 10_000 / (math.sin(half) + 0.2 * math.cos(half))
    assert r["torque"] == NEAR(0.2 * press * (r["D"] + r["d"]) / 4) and r["release_force"] == NEAR(press * (0.2 * math.cos(half) - math.sin(half)))  # fmt: skip  # noqa: E501
    assert (
        not run("cone_taper", taper="7/24")["self_locking"]
        and run("cone_taper", taper="1:20")["self_locking"]
    )
    three = run("cone_taper", D=mm(20), d=mm(18), length=mm(40), tolerance_deg=0.01)
    assert three["taper_1_to"] == NEAR(20) and three["diameter_error"] == NEAR(0.04 * math.radians(0.01) / math.cos(math.radians(three["half_angle_deg"])) ** 2, rel=1e-3)  # fmt: skip  # noqa: E501
    assert run("cone_taper", taper=20, D=mm(20), d=mm(18))["length"] == NEAR(0.04) and run("cone_taper", taper=20, d=mm(18), length=mm(40))["D"] == NEAR(0.02)  # fmt: skip  # noqa: E501
    assert run("cone_taper", angle_deg=90, D=mm(20), d=mm(10))["length"] == NEAR(0.005) and run("cone_taper", taper="1:16")["taper_1_to"] == NEAR(16)  # fmt: skip  # noqa: E501
    for wrong, p in (
        ("not both", dict(taper=20, angle_deg=3)),
        ("Give taper", dict(D=mm(3))),
        ("above d", dict(D=mm(3), d=mm(4), length=mm(5))),
        ("closes before", dict(taper=1, D=mm(3), length=mm(50))),
        ("Too many", dict(taper=20, D=mm(3), d=mm(2), length=mm(5))),
        ("needs the length", dict(taper=20, tolerance_deg=1)),
        ("20 for 1:20", dict(taper="1:x")),
    ):
        assert wrong in bad("cone_taper", **p)


def test_compound_angle_by_planes() -> None:
    r = run("cone_taper", tilt1_deg=10, tilt2_deg=20, sine_bar=mm(100))
    # the face that rises by 10 degrees along x and 20 along y
    n = np.array([-math.tan(math.radians(10)), -math.tan(math.radians(20)), 1])
    n /= np.linalg.norm(n)
    assert r["true_angle_deg"] == NEAR(math.degrees(math.acos(n[2]))) and r["direction_deg"] == NEAR(math.degrees(math.atan2(-n[1], -n[0])))  # fmt: skip  # noqa: E501
    # turned back about y by the first angle and about x by the second, the face is level
    a, b = math.radians(10), -math.radians(r["second_turn_deg"])
    about_y = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    about_x = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    assert abs((about_x @ about_y @ n)[2]) == NEAR(1, abs=1e-12)
    assert r["sine_blocks"] == NEAR(0.1 * math.sin(math.radians(r["true_angle_deg"])))


def test_renard_numbers() -> None:
    from oce_math_mcp.tools.eng_boards import _R40

    # each rounded number is within 1.3 % of the exact one
    assert len(_R40) == 40 and all(abs(x / 10 ** (k / 40) - 1) < 0.0127 for k, x in enumerate(_R40))
    r = run("preferred_value", value=33, series="R10")
    assert (r["nearest"], r["below"], r["above"]) == NEAR((31.5, 31.5, 40))
    assert run("preferred_value", value=650, series="R5")["nearest"] == NEAR(630) and run("preferred_value", value=92, series="R40")["nearest"] == NEAR(90)  # fmt: skip  # noqa: E501
