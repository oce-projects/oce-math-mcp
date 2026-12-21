"""CNC (D125, level 17): tool life, surface finish, G-code arcs, tool path offset, threads, 5 axes.

Expected values come from an independent method: the inverse of the same law, a geometric
construction done in the test, rotations built with scipy in the test. No expected number is typed
by hand.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation

from oce_math_mcp import drawers
from oce_math_mcp.levels import LEVELS
from oce_math_mcp.tools.eng_tables import _PITCH  # pyright: ignore[reportPrivateUsage]
from tests.conftest import ROOT, err, ok

SPEC_MD = (ROOT / "docs" / "spec" / "SPEC_OCE_MATH_MCP_V3.md").read_text(encoding="utf-8")
OPS = (
    "tool_life",
    "surface_finish",
    "gcode_arc",
    "toolpath_offset",
    "thread_geometry",
    "five_axis",
)


def c(op: str, **params: object) -> dict:
    return ok("cnc", operation=op, params=params)


def cerr(op: str, **params: object) -> str:
    return err("cnc", operation=op, params=params)


def test_cnc_is_a_drawer_of_geom3d_calc_in_level_17() -> None:
    d = next(d for d in drawers.DRAWERS if d.name == "cnc")
    assert d.parent == "geom3d_calc" and d.ops == OPS
    assert LEVELS[16].number == 17 and LEVELS[16].tools == ("cnc",)
    for op in OPS:
        assert f"| `{op}` |" in SPEC_MD, op
    assert c("tool_life", mode="life", C=300.0, n=0.25, Vc=150.0) == ok(
        "geom3d_calc",
        operation="tool_life",
        params={"mode": "life", "C": 300.0, "n": 0.25, "Vc": 150.0},
    )


# ------------------------------------------------------------------ tool_life


def test_taylor_life_and_speed_are_inverse() -> None:
    life = c("tool_life", mode="life", C=300.0, n=0.25, Vc=150.0)["T"]
    assert 150.0 * life**0.25 == pytest.approx(300.0, rel=1e-11, abs=0)  # V T^n = C
    speed = c("tool_life", mode="speed", C=300.0, n=0.25, T=life)["Vc"]
    assert speed == pytest.approx(150.0, rel=1e-11, abs=0)


def test_economic_tool_life_minimises_the_cost_per_part() -> None:
    # Cost per unit length of cut: machine time / V + tool cost per edge spread over the life.
    cn, n, t_ch, c_t, c_m = 400.0, 0.3, 2.0, 6.0, 1.5
    res = c(
        "tool_life",
        mode="economic",
        C=cn,
        n=n,
        tool_change_time=t_ch,
        tool_cost=c_t,
        machine_rate=c_m,
    )

    def cost(v: float) -> float:
        t = (cn / v) ** (1 / n)
        return c_m / v + (c_m * t_ch + c_t) / (v * t)

    grid = np.linspace(50.0, 399.0, 200_001)
    best = grid[int(np.argmin([cost(v) for v in grid]))]
    assert res["Vc_min_cost"] == pytest.approx(best, rel=1e-4, abs=0)
    assert cn / res["Vc_min_cost"] ** 1 == pytest.approx(res["T_min_cost"] ** n, rel=1e-11, abs=0)

    def time(v: float) -> float:
        t = (cn / v) ** (1 / n)
        return 1 / v + t_ch / (v * t)

    best_t = grid[int(np.argmin([time(v) for v in grid]))]
    assert res["Vc_max_production"] == pytest.approx(best_t, rel=1e-4, abs=0)
    assert res["Vc_max_production"] > res["Vc_min_cost"]


def test_tool_life_wrong_data() -> None:
    assert cerr("tool_life", mode="life", C=300.0, n=1.5, Vc=150.0) == "INVALID_ARGUMENT"
    assert (
        cerr(
            "tool_life",
            mode="economic",
            C=300.0,
            n=1.0,
            tool_change_time=2.0,
            tool_cost=6.0,
            machine_rate=1.5,
        )
        == "INVALID_ARGUMENT"
    )
    assert cerr("tool_life", mode="life", C=300.0, n=0.25, Vc=-1.0) == "INVALID_ARGUMENT"
    assert cerr("tool_life", mode="wear", C=300.0, n=0.25) == "INVALID_ARGUMENT"


# ------------------------------------------------------------------ surface_finish


def test_turning_peak_to_valley_is_the_circle_geometry() -> None:
    f, r = 0.2, 0.8
    res = c("surface_finish", mode="turning", f=f, r_nose=r)
    # Two nose circles f apart: their crossing is f/2 from each centre, at height sqrt(r^2 - (f/2)^2).
    # Outputs are rounded to 12 decimals: absolute tolerance 1e-12.
    assert res["Rt"] == pytest.approx(r - math.sqrt(r * r - (f / 2) ** 2), rel=0, abs=1e-12)
    assert res["Rt_approx"] == pytest.approx(f * f / (8 * r), rel=0, abs=1e-12)

    # Ra of the circular profile by adaptive quadrature in the test: mean line, then |y - mean|.
    def y(x: float) -> float:
        return r - math.sqrt(r * r - x * x)

    half = f / 2
    mean = quad(y, 0.0, half, epsabs=0, epsrel=1e-13)[0] / half
    x0 = brentq(lambda x: y(x) - mean, 0.0, half, xtol=1e-15)
    below = quad(lambda x: mean - y(x), 0.0, x0, epsabs=0, epsrel=1e-13)[0]
    above = quad(lambda x: y(x) - mean, x0, half, epsabs=0, epsrel=1e-13)[0]
    assert res["Ra"] == pytest.approx((below + above) / half, rel=1e-9, abs=0)
    # For f << r the profile is the parabola y = x^2 / (2 r), whose Ra is f^2 / (18 sqrt(3) r)
    # (mean line at f^2 / (24 r)). The textbook value f^2 / (32 r) is about 2.6% lower.
    small = c("surface_finish", mode="turning", f=0.01, r_nose=0.8)
    assert small["Ra"] == pytest.approx(0.01**2 / (18 * math.sqrt(3) * 0.8), rel=1e-4, abs=0)
    assert res["Ra_approx"] == pytest.approx(f * f / (32 * r), rel=0, abs=1e-12)


def test_scallop_height_and_stepover_are_inverse() -> None:
    h = c("surface_finish", mode="scallop", R=5.0, stepover=1.2)["h"]
    assert (5.0 - h) ** 2 + 0.6**2 == pytest.approx(25.0, rel=1e-12, abs=0)
    s = c("surface_finish", mode="scallop", R=5.0, h=h)["stepover"]
    assert s == pytest.approx(1.2, rel=1e-11, abs=0)


def test_chip_thinning() -> None:
    res = c("surface_finish", mode="chip_thinning", D=10.0, ae=1.0, fz=0.05)
    # Engagement angle from the circle: the cutter edge enters at depth ae from the tangent.
    phi = math.acos((5.0 - 1.0) / 5.0)
    assert res["engagement_deg"] == pytest.approx(math.degrees(phi), rel=1e-11, abs=0)
    assert res["h_max"] == pytest.approx(0.05 * math.sin(phi), rel=1e-11, abs=0)
    back = c("surface_finish", mode="chip_thinning", D=10.0, ae=1.0, h_target=res["h_max"])
    assert back["fz_adjusted"] == pytest.approx(0.05, rel=1e-11, abs=0)
    half = c("surface_finish", mode="chip_thinning", D=10.0, ae=6.0, fz=0.05)
    assert half["h_max"] == pytest.approx(0.05, rel=1e-12, abs=0)


# ------------------------------------------------------------------ gcode_arc


def _on_circle(res: dict, *points: list[float]) -> None:
    for p in points:
        assert math.dist(p, res["center"]) == pytest.approx(res["radius"], rel=1e-11, abs=1e-12)


def test_arc_from_ij() -> None:
    res = c("gcode_arc", start=[10.0, 0.0], end=[0.0, 10.0], direction="G3", ij=[-10.0, 0.0])
    _on_circle(res, [10.0, 0.0], [0.0, 10.0])
    assert res["center"] == pytest.approx([0.0, 0.0], abs=1e-12)
    assert res["sweep_deg"] == pytest.approx(90.0, rel=1e-12, abs=0)
    assert res["length"] == pytest.approx(res["radius"] * math.pi / 2, rel=1e-12, abs=0)
    cw = c("gcode_arc", start=[10.0, 0.0], end=[0.0, 10.0], direction="G2", ij=[-10.0, 0.0])
    assert cw["sweep_deg"] == pytest.approx(-270.0, rel=1e-12, abs=0)
    full = c("gcode_arc", start=[3.0, 4.0], end=[3.0, 4.0], direction="G2", ij=[-3.0, -4.0])
    assert full["sweep_deg"] == pytest.approx(-360.0, rel=1e-12, abs=0)


def test_arc_from_r_minor_and_major() -> None:
    a, b = [0.0, 0.0], [8.0, 0.0]
    for direction, sign in (("G2", -1.0), ("G3", 1.0)):
        minor = c("gcode_arc", start=a, end=b, direction=direction, R=5.0)
        major = c("gcode_arc", start=a, end=b, direction=direction, R=-5.0)
        _on_circle(minor, a, b)
        _on_circle(major, a, b)
        assert sign * minor["sweep_deg"] <= 180.0 and sign * major["sweep_deg"] >= 180.0
        assert math.copysign(1.0, minor["sweep_deg"]) == sign
        # Chord 8, radius 5: half angle asin(4/5).
        assert abs(minor["sweep_deg"]) == pytest.approx(2 * math.degrees(math.asin(0.8)), rel=1e-11)
        assert abs(minor["sweep_deg"]) + abs(major["sweep_deg"]) == pytest.approx(360.0, rel=1e-12)
    assert cerr("gcode_arc", start=a, end=b, direction="G2", R=3.0) == "MATH_ERROR"


def test_arc_with_a_wrong_end_point_is_reported() -> None:
    res = c("gcode_arc", start=[10.0, 0.0], end=[0.0, 10.02], direction="G3", ij=[-10.0, 0.0])
    assert res["radius_error"] == pytest.approx(0.02, rel=1e-9, abs=0)
    assert res["radius_ok"] is False
    assert c("gcode_arc", start=[10.0, 0.0], end=[0.0, 10.0], direction="G3", ij=[-10.0, 0.0])[
        "radius_ok"
    ]


# ------------------------------------------------------------------ toolpath_offset


def _seg_dist(p: np.ndarray, a: np.ndarray, b: np.ndarray) -> float:
    d = b - a
    t = float(np.dot(p - a, d) / np.dot(d, d))
    return float(np.linalg.norm(p - (a + t * d)))


def test_offset_of_a_rectangle() -> None:
    rect = [[0.0, 0.0], [40.0, 0.0], [40.0, 20.0], [0.0, 20.0]]
    out = c("toolpath_offset", points=rect, offset=3.0, side="outside")
    xs, ys = zip(*out["points"], strict=True)
    assert (max(xs) - min(xs), max(ys) - min(ys)) == pytest.approx((46.0, 26.0), abs=1e-12)
    inside = c("toolpath_offset", points=rect[::-1], offset=3.0, side="inside")
    xs, ys = zip(*inside["points"], strict=True)
    assert (max(xs) - min(xs), max(ys) - min(ys)) == pytest.approx((34.0, 14.0), abs=1e-12)


def test_offset_vertices_are_at_the_offset_from_both_edges() -> None:
    tri = np.array([[0.0, 0.0], [30.0, 0.0], [8.0, 17.0]])
    out = np.array(c("toolpath_offset", points=tri.tolist(), offset=2.0, side="outside")["points"])
    n = len(tri)
    for i in range(n):
        for a, b in ((tri[i - 1], tri[i]), (tri[i], tri[(i + 1) % n])):
            assert _seg_dist(out[i], a, b) == pytest.approx(2.0, rel=1e-11, abs=0)

    def area(p: np.ndarray) -> float:
        q = np.roll(p, -1, axis=0)
        return 0.5 * abs(float(np.sum(p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1])))

    assert area(out) > area(tri)


def test_inside_offset_too_large_is_refused() -> None:
    rect = [[0.0, 0.0], [40.0, 0.0], [40.0, 20.0], [0.0, 20.0]]
    assert cerr("toolpath_offset", points=rect, offset=10.5, side="inside") == "MATH_ERROR"


# ------------------------------------------------------------------ thread_geometry


def test_metric_thread_from_the_fundamental_triangle() -> None:
    res = c("thread_geometry", size="M10")
    p = _PITCH["10"]
    assert res["P"] == p
    h = p * math.sqrt(3) / 2  # height of the triangle with 60 degree flanks and base P
    # Apex of the triangle H/8 above the major radius; the tooth width shrinks by 2 tan 30 per unit.
    apex = 10.0 / 2 + h / 8
    width_half = (p / 2) / (
        2 * math.tan(math.radians(30))
    )  # depth below the apex where width = P/2
    assert res["d2"] == pytest.approx(2 * (apex - width_half), rel=1e-12, abs=0)
    assert res["D1"] == pytest.approx(2 * (apex - h + h / 4), rel=1e-12, abs=0)
    assert res["H"] == pytest.approx(h, rel=1e-12, abs=0)
    assert res["d3"] == pytest.approx(res["D1"] - h / 6, rel=1e-12, abs=0)
    assert res["tap_drill"] == pytest.approx(10.0 - p, rel=1e-12, abs=0)


def test_thread_milling_path() -> None:
    inner = c(
        "thread_geometry", d=20.0, P=1.5, kind="internal", tool_diameter=12.0, feed_edge=400.0
    )
    assert inner["path_radius"] == pytest.approx((20.0 - 12.0) / 2, rel=1e-12, abs=0)
    # Same angular speed: the feed scales with the radius of the point that follows the path.
    assert inner["feed_center"] == pytest.approx(400.0 * 4.0 / 10.0, rel=1e-12, abs=0)
    outer = c(
        "thread_geometry", d=20.0, P=1.5, kind="external", tool_diameter=12.0, feed_edge=400.0
    )
    assert outer["path_radius"] == pytest.approx(16.0, rel=1e-12, abs=0)
    assert outer["feed_center"] == pytest.approx(400.0 * 16.0 / 10.0, rel=1e-12, abs=0)
    assert inner["lead_per_turn"] == 1.5
    assert cerr("thread_geometry", size="M11") == "INVALID_ARGUMENT"
    assert (
        cerr("thread_geometry", d=10.0, P=1.5, kind="internal", tool_diameter=12.0) == "MATH_ERROR"
    )


# ------------------------------------------------------------------ five_axis


@pytest.mark.parametrize("kin", ["AC", "BC"])
def test_five_axis_angles_point_the_tool(kin: str) -> None:
    rng = np.random.default_rng(125)
    for _ in range(20):
        v = rng.normal(size=3)
        v /= np.linalg.norm(v)
        res = c("five_axis", vector=v.tolist(), kinematics=kin)
        assert len(res["solutions"]) == 2
        for tilt, rot in res["solutions"]:
            axis = "x" if kin == "AC" else "y"
            r = Rotation.from_euler("z", rot, degrees=True) * Rotation.from_euler(
                axis, tilt, degrees=True
            )
            assert np.allclose(r.apply([0, 0, 1]), v, rtol=0, atol=1e-11)


def test_five_axis_closest_to_the_previous_angles_and_singular() -> None:
    v = Rotation.from_euler("z", 30, degrees=True).apply(
        Rotation.from_euler("x", 40, degrees=True).apply([0, 0, 1])
    )
    a = c("five_axis", vector=v.tolist(), kinematics="AC", previous=[35.0, 25.0])
    b = c("five_axis", vector=v.tolist(), kinematics="AC", previous=[-35.0, -150.0])
    assert a["angles"] == pytest.approx([40.0, 30.0], abs=1e-9)
    assert b["angles"][0] == pytest.approx(-40.0, abs=1e-9)
    top = c("five_axis", vector=[0.0, 0.0, 1.0], kinematics="BC", previous=[0.0, 77.0])
    assert top["singular"] is True and top["angles"] == pytest.approx([0.0, 77.0], abs=1e-12)
    assert cerr("five_axis", vector=[0.0, 0.0, 0.0], kinematics="AC") == "INVALID_ARGUMENT"
