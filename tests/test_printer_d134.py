"""Motion of 3D printers and CNC firmware, level 25 (D134).

Expected values come from methods independent of the code's formulas:
- the steps/mm of the maintainer's printer firmware (X 80, Z 400: Configuration.h);
- the trapezoid integrated step by step in time;
- the junction circle built from the geometry of the corner (tangent circle at distance JD);
- input shapers simulated on a damped oscillator with scipy.signal.lsim;
- the Marlin ZV factor against the exact amplitude K / (1 + K);
- delta forward kinematics by scipy.optimize.least_squares on the three rod lengths.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.optimize import brentq, least_squares
from scipy.signal import lsim

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_drawer_and_level_25() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "printer_motion")
    assert d.parent == "eng_calc" and "heated_bed" in d.ops
    assert next(x for x in levels.LEVELS if x.number == 25).tools == (
        "printer_motion",
        "printed_parts",
    )


def test_steps_per_mm_firmware_values() -> None:
    assert run("steps_per_mm", drive="belt", belt_pitch=2, pulley_teeth=20)[
        "steps_per_mm"
    ] == pytest.approx(80)
    z = run("steps_per_mm", drive="leadscrew", lead=8)
    assert z["steps_per_mm"] == pytest.approx(400) and z["resolution_um"] == pytest.approx(2.5)
    e = run("steps_per_mm", drive="extruder", drive_diameter=7.3, gear_ratio=3)
    assert e["steps_per_mm"] == pytest.approx(200 * 16 * 3 / (math.pi * 7.3))
    c = run("steps_per_mm", drive="calibrate", current_steps=93, requested=100, measured=66.9)
    assert c["steps_per_mm"] == pytest.approx(93 * 100 / 66.9) and c[
        "error_percent"
    ] == pytest.approx(-33.1)
    assert run("steps_per_mm", drive="belt", belt_pitch=[2, "mm"], pulley_teeth=16)[
        "steps_per_mm"
    ] == pytest.approx(100)


def _integrate(d: float, vc: float, a: float, v0: float, v1: float) -> tuple[float, float]:
    """Time = integral of dx / v(x), v(x) = the lowest of the feedrate and the two braking parabolas."""

    def v(x: float) -> float:
        return min(
            vc, math.sqrt(v0 * v0 + 2 * a * x), math.sqrt(max(v1 * v1 + 2 * a * (d - x), 0.0))
        )

    xs = np.linspace(0, d, 20001)
    peak = max(v(x) for x in xs)
    t, _ = quad(lambda x: 1 / v(x), 0, d, limit=400, points=[d / 2], epsabs=1e-13, epsrel=1e-11)
    return t, peak


@pytest.mark.parametrize(
    ("d", "vc", "a", "v0", "v1"),
    [(100, 150, 3000, 0, 0), (5, 150, 3000, 0, 0), (20, 100, 1500, 10, 30), (2, 300, 500, 20, 5)],
)
def test_trapezoid_against_time_stepping(
    d: float, vc: float, a: float, v0: float, v1: float
) -> None:
    r = run("trapezoid_move", distance=d, feedrate=vc, acceleration=a, v_start=v0, v_end=v1)
    t, peak = _integrate(d, vc, a, v0, v1)
    assert r["total_time"] == pytest.approx(t, rel=1e-7)
    assert r["peak_speed"] == pytest.approx(peak, rel=1e-4)
    assert r["accel_distance"] + r["cruise_distance"] + r["decel_distance"] == pytest.approx(d)
    assert "too short" in bad(
        "trapezoid_move", distance=0.1, feedrate=100, acceleration=100, v_start=50, v_end=0
    )


def _circle_speed(turn_deg: float, jd: float, a: float) -> float:
    """Radius of the circle tangent to both lines whose nearest point is jd from the corner."""
    u_in = np.array([1.0, 0.0])
    t = math.radians(turn_deg)
    u_out = np.array([math.cos(t), math.sin(t)])
    bis = -u_in + u_out
    bis /= np.linalg.norm(bis)  # from the corner into the inside of the turn

    def gap(r: float) -> float:
        # the center lies on the bisector at distance c where its distance to the incoming line is r
        c = r / abs(u_in[0] * bis[1] - u_in[1] * bis[0])  # r / sin(angle to the line)
        return c - r - jd

    r = brentq(gap, 1e-12, 1e6)
    return math.sqrt(a * r)


@pytest.mark.parametrize("turn", [30.0, 60.0, 90.0, 135.0, 170.0])
def test_junction_speed_against_corner_geometry(turn: float) -> None:
    r = run("junction_speed", angle_deg=turn, acceleration=3000, junction_deviation=0.013)
    assert r["junction_speed"] == pytest.approx(_circle_speed(turn, 0.013, 3000), rel=1e-9)
    t = math.radians(turn)
    v = run(
        "junction_speed",
        direction_in=[1, 0],
        direction_out=[math.cos(t), math.sin(t)],
        acceleration=3000,
    )
    assert v["junction_speed"] == pytest.approx(r["junction_speed"], rel=1e-12)


def test_junction_jerk_conversion_and_limits() -> None:
    r = run("junction_speed", angle_deg=90, acceleration=1000, jerk=10)
    assert r["junction_deviation"] == pytest.approx(0.04) and r["jerk_equivalent"] == pytest.approx(
        10
    )
    assert (
        run("junction_speed", angle_deg=180, acceleration=1000)["junction_speed"] is None
    )  # reversal
    assert (
        run("junction_speed", angle_deg=0, acceleration=1000)["junction_speed"] is None
    )  # straight on


def _residual_sim(imp: list[list[float]], f_ring: float, z: float) -> float:
    wn = 2 * math.pi * f_ring / math.sqrt(1 - z * z)
    t = np.linspace(0, 0.75, 37501)
    u_shaped = sum(a * (t >= ti) for a, ti in imp)
    sys = ([wn * wn], [1, 2 * z * wn, wn * wn])
    y_s = lsim(sys, u_shaped, t)[1]
    y_u = lsim(sys, (t >= 0).astype(float), t)[1]
    tn = imp[-1][1]
    win = (t > tn + 0.2) & (t < tn + 0.6)
    w0 = (t > 0.2) & (t < 0.6)
    # amplitudes with the known decay removed, the shaped one counted from the last input (Singer 1990)
    amp_s = np.max(np.abs(y_s[win] - 1) * np.exp(z * wn * (t[win] - tn)))
    amp_u = np.max(np.abs(y_u[w0] - 1) * np.exp(z * wn * t[w0]))
    return float(amp_s / amp_u)


@pytest.mark.parametrize(
    ("shaper", "z"),
    [("zv", 0.1), ("zvd", 0.1), ("mzv", 0.1), ("ei", 0.1), ("zv", 0.0), ("zvd", 0.05)],
)
def test_input_shapers_against_simulation(shaper: str, z: float) -> None:
    f = 40.0
    for ft in (f, 1.2 * f, 0.8 * f):
        r = run("input_shaper", shaper=shaper, frequency=f, damping=z, test_frequency=ft)
        assert sum(a for a, _ in r["impulses"]) == pytest.approx(1.0)
        sim = _residual_sim(r["impulses"], ft, z)
        assert r["residual_at_test_frequency"] == pytest.approx(sim, abs=4e-3)
    zv = run("input_shaper", shaper="zv", frequency=f, damping=z)
    if shaper in ("zv", "zvd"):
        assert zv["residual_at_frequency"] == pytest.approx(0, abs=1e-12)
    ei = run("input_shaper", shaper="ei", frequency=f, damping=0)
    assert ei["residual_at_frequency"] == pytest.approx(
        0.05, abs=1e-12
    )  # EI undamped: the 5 % tolerance at f


def test_input_shaper_marlin_factor_and_delay() -> None:
    for z in np.linspace(0.01, 0.9, 40):
        r = run("input_shaper", shaper="zv", frequency=35, damping=float(z))
        k = math.exp(-z * math.pi / math.sqrt(1 - z * z))
        assert (
            abs(r["marlin_factor2"] / 128 - k / (1 + k)) < 1.5 / 128
        )  # 7-bit fit of the exact amplitude
        assert r["marlin_factor1"] + r["marlin_factor2"] == 128
    r = run(
        "input_shaper",
        shaper="zv",
        frequency=35,
        damping=0.1,
        max_step_rate=17280,
        min_frequency=20,
    )
    assert r["marlin_delay"] == pytest.approx(1 / 70) and r["marlin_factor2"] == 54
    assert (
        r["marlin_echo_slots"] == 17280 // 20 // 2 + 3
    )  # Marlin SHAPING_MAX_STEPRATE / SHAPING_MIN_FREQ / 2 + 3


def test_linear_advance() -> None:
    r = run("linear_advance", k=0.22, print_speed=60, line_width=0.45, layer_height=0.2, filament_diameter=1.75,
            acceleration=3000, e_steps_per_mm=139, e_jerk=5)  # fmt: skip
    ratio = 0.45 * 0.2 / (math.pi * 1.75**2 / 4)
    assert r["e_d_ratio"] == pytest.approx(ratio)
    assert r["advance_length"] == pytest.approx(0.22 * 60 * ratio)
    assert r["extra_e_rate_steps_s"] == pytest.approx(0.22 * 3000 * ratio * 139)
    assert r["max_acceleration_by_e_jerk"] == pytest.approx(5 / (0.22 * ratio))
    assert "max_acceleration_by_e_jerk" not in run(
        "linear_advance", k=0, print_speed=60, acceleration=1000
    )


def test_delta_inverse_and_forward() -> None:
    radius, rod = 124.0, 250.0
    rng = np.random.default_rng(4)
    tw = [
        (radius * math.cos(math.radians(a)), radius * math.sin(math.radians(a)))
        for a in (210, 330, 90)
    ]
    for _ in range(8):
        pos = [float(rng.uniform(-60, 60)), float(rng.uniform(-60, 60)), float(rng.uniform(0, 200))]
        c = run("delta_kinematics", radius=radius, diagonal_rod=rod, position=pos)["carriages"]
        for (tx, ty), h in zip(tw, c, strict=True):
            assert math.dist((tx, ty, h), pos) == pytest.approx(rod, rel=1e-12)
        back = run("delta_kinematics", radius=radius, diagonal_rod=rod, carriages=c)["position"]
        assert back == pytest.approx(pos, abs=1e-9)
        guess = least_squares(lambda q: [math.dist((tx, ty, h), q) - rod for (tx, ty), h in zip(tw, c, strict=True)],
                              x0=[0, 0, min(c) - rod]).x  # fmt: skip
        assert back == pytest.approx(list(guess), abs=1e-6)
    assert "out of reach" in bad(
        "delta_kinematics", radius=100, diagonal_rod=50, position=[0, 0, 0]
    )


def test_corexy() -> None:
    r = run("corexy", x=30, y=10)
    assert (r["a"], r["b"]) == (40, 20)
    assert run("corexy", a=40, b=20) == {"x": 30, "y": 10}
    d = run("corexy", feed_x=100, feed_y=100, steps_per_mm=80)
    assert d["motor_speed_a"] == 200 and d["motor_speed_b"] == 0
    assert (
        d["motor_speed_a"] == pytest.approx(math.sqrt(2) * d["head_speed"])
        and d["step_rate_a"] == 16000
    )
    assert "not both" in bad("corexy", x=1, a=1)


def test_extrusion_flow() -> None:
    r = run("extrusion_flow", print_speed=100, line_width=0.45, layer_height=0.2, filament_diameter=1.75,
            steps_per_mm=80, e_steps_per_mm=139, max_step_rate=25200, max_flow=15, length=1000)  # fmt: skip
    area = math.pi * 1.75**2 / 4
    assert r["volumetric_flow_mm3_s"] == pytest.approx(9.0) and r[
        "filament_speed"
    ] == pytest.approx(9 / area)
    assert r["axis_step_rate"] == pytest.approx(8000) and r["step_rate_ok"] is True
    assert r["e_step_rate"] == pytest.approx(9 / area * 139)
    assert r["max_speed_for_flow"] == pytest.approx(15 / 0.09) and r[
        "filament_length"
    ] == pytest.approx(90 / area)


def _klipper(kind: str, f: float, z: float) -> list[tuple[float, float]]:
    """Shapers as written in Klipper's shaper_defs.py, with its shaper_freq = f / sqrt(1 - z^2)."""
    df = math.sqrt(1 - z * z)
    t_d = 1 / f  # = 1 / (shaper_freq df)
    k = math.exp(-z * math.pi / df)
    if kind == "zvd":
        a, t = [1, 2 * k, k * k], [0, 0.5 * t_d, t_d]
    elif kind == "mzv":
        k = math.exp(-0.75 * z * math.pi / df)
        a1 = 1 - 1 / math.sqrt(2)
        a, t = [a1, (math.sqrt(2) - 1) * k, a1 * k * k], [0, 0.375 * t_d, 0.75 * t_d]
    else:  # ei
        a, t = [0.25 * 1.05, 0.5 * 0.95 * k, 0.25 * 1.05 * k * k], [0, 0.5 * t_d, t_d]
    s = sum(a)
    return [(x / s, y) for x, y in zip(a, t, strict=True)]


def test_details_pinned_by_mutation() -> None:
    for kind in ("zvd", "mzv", "ei"):
        r = run("input_shaper", shaper=kind, frequency=45, damping=0.12)
        flat = [v for pair in _klipper(kind, 45, 0.12) for v in pair]
        assert [v for pair in r["impulses"] for v in pair] == pytest.approx(flat, rel=1e-12)
    assert run("input_shaper", shaper="zvd", frequency=45, damping=0.12)[
        "residual_at_frequency"
    ] == pytest.approx(0, abs=1e-12)
    assert "too short" in bad(
        "trapezoid_move", distance=1, feedrate=100, acceleration=1000, v_start=50, v_end=0
    )
    t = math.radians(60)
    r = run(
        "junction_speed",
        direction_in=[3, 0],
        direction_out=[2 * math.cos(t), 2 * math.sin(t)],
        acceleration=2000,
    )
    assert r["cos_theta"] == pytest.approx(-0.5) and r["junction_speed"] == pytest.approx(
        _circle_speed(60, 0.013, 2000)
    )
    j = run("junction_speed", angle_deg=90, acceleration=2000, jerk=8)
    assert j["junction_deviation"] == pytest.approx(0.4 * 64 / 2000)
    la = run("linear_advance", k=0.1, print_speed=50, acceleration=2000, e_steps_per_mm=100)
    assert la["extra_e_rate_steps_s"] / la["e_step_rate_cruise"] == pytest.approx(0.1 * 2000 / 50)
    tw = run("delta_kinematics", radius=100, diagonal_rod=200, position=[0, 0, 0])["towers"]
    assert tw[2] == pytest.approx([0, 100], abs=1e-12) and tw[0] == pytest.approx(
        [-50 * math.sqrt(3), -50]
    )
