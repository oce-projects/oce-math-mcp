"""D141: readings that were wrong in silence, from the bench of levels 3-29 with an 8-bit local model (2026-12-22)."""

from __future__ import annotations

import math

import pytest

from tests.conftest import call, ok


def _eng(operation: str, **params: object) -> dict:
    return ok("eng_calc", operation=operation, params=params)


# ---------------------------------------------------------------- a speed called n

SPEEDS = [
    ("bearing_life", {"C": 35100, "P": 4200, "type": "ball"}, "n"),
    ("belt_drive", {"D": 0.3, "d": 0.1, "C": 0.6}, "n"),
    ("cnc_machining", {"mode": "drilling", "D": 0.008, "f": 0.0001}, "n"),
    ("gear_spur", {"m": 0.002, "z1": 25, "z2": 75}, "n1"),
    ("shaft_torsion_bending", {"P": 5000, "d": 0.03}, "n"),
    ("pump_system", {"mode": "power", "Q": 0.01, "rho": 1000, "eta": 0.7, "H": 20}, "n"),
]


@pytest.mark.parametrize(("operation", "params", "key"), SPEEDS)
@pytest.mark.parametrize("bare", [1450, "1450", [1450, None]])
def test_speed_n_without_a_unit_is_refused(operation: str, params: dict, key: str, bare) -> None:
    """1450 was read as rad/s: a bearing life of 702.6 h instead of 6708.9 h."""
    err = call("eng_calc", operation=operation, params=params | {key: bare})["error"]
    assert err["code"] == "INVALID_ARGUMENT"
    assert "rpm" in err["message"] and "rad/s" in err["message"]
    assert err["example"] == f'{{"{key}": [1450, "rpm"]}}'


@pytest.mark.parametrize(("operation", "params", "key"), SPEEDS)
def test_speed_n_with_a_unit(operation: str, params: dict, key: str) -> None:
    a = _eng(operation, **params, **{key: [1450, "rpm"]})
    b = _eng(operation, **params, **{key: [1450 * 2 * math.pi / 60, "rad/s"]})
    c = _eng(operation, **params, **{key: "1450 rpm"})
    for k, v in a.items():
        if isinstance(v, float):
            assert b[k] == pytest.approx(v, rel=1e-12) and c[k] == pytest.approx(v, rel=1e-12)


def test_bearing_life_of_the_bench() -> None:
    r = _eng("bearing_life", C=[35.1, "kN"], P=[4.2, "kN"], type="ball", n=[1450, "rpm"])
    assert r["L10h"] == pytest.approx((35.1 / 4.2) ** 3 * 1e6 / (60 * 1450), rel=1e-12)


def test_omega_stays_in_si_and_a_speed_ratio_needs_no_unit() -> None:
    assert _eng("kinematics_dynamics", mode="rotation", T=10, omega=100)["P"] == pytest.approx(1000)
    r = _eng("pump_system", mode="affinity", n1=1450, n2=2900, Q1=0.01)
    assert r["Q2"] == pytest.approx(0.02)
    r = _eng("pump_system", mode="affinity", n1=[1450, "rpm"], n2=[2900, "rpm"], Q1=0.01)
    assert r["Q2"] == pytest.approx(0.02)
    err = call(
        "eng_calc",
        operation="pump_system",
        params={"mode": "affinity", "n1": 1450, "n2": [2900, "rpm"], "Q1": 0.01},
    )["error"]
    assert err["code"] == "INVALID_ARGUMENT" and "both" in err["message"]


# ---------------------------------------------------------------- the value at a point


def test_mixed_derivative_at_a_point() -> None:
    want = math.exp(2) * (3 * math.sin(1) + math.cos(1))
    r = ok(
        "math_solve",
        operation="partial_diff",
        expr="exp(x*y)*sin(x)",
        variables=["x", "y"],
        at={"x": 1, "y": 2},
    )
    assert r["value"] == pytest.approx(want, rel=1e-14)
    r = ok(
        "math_solve", operation="diff", expr="sin(x)", variables=["x"], order=2, at={"x": "pi/6"}
    )
    assert r["value"] == pytest.approx(-0.5, rel=1e-14)


def test_jacobian_and_the_other_vector_operations_at_a_point() -> None:
    at = {"x": 1, "y": 2, "z": 0.5}
    r = ok(
        "math_solve",
        operation="jacobian",
        expr="x*cos(y); x^2 + y*z; y*exp(z)",
        variables=["x", "y", "z"],
        at=at,
    )
    x, y, z = 1.0, 2.0, 0.5
    m = [
        [math.cos(y), -x * math.sin(y), 0.0],
        [2 * x, z, y],
        [0.0, math.exp(z), y * math.exp(z)],
    ]
    for got, row in zip(r["value"], m, strict=True):
        assert got == pytest.approx(row, rel=1e-14)
    det = m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (
        m[1][0] * m[2][2] - m[1][2] * m[2][0]
    )
    assert r["determinant_value"] == pytest.approx(det, rel=1e-14)
    s = {"operation": "gradient", "expr": "x**2*y + z**3", "variables": ["x", "y", "z"], "at": at}
    assert ok("math_solve", **s)["value"] == pytest.approx([4, 1, 0.75])
    assert ok("math_solve", **s | {"operation": "laplacian"})["value"] == pytest.approx(2 * 2 + 3)
    h = ok(
        "math_solve", operation="hessian", expr="x**2*y", variables=["x", "y"], at={"x": 1, "y": 2}
    )
    assert h["value"] == [[4.0, 2.0], [2.0, 0.0]]
    f = {"vector_field": ["x*y", "y*z", "z*x"], "variables": ["x", "y", "z"], "at": at}
    assert ok("math_solve", operation="divergence", **f)["value"] == pytest.approx(y + z + x)
    assert ok("math_solve", operation="curl", **f)["value"] == pytest.approx([-y, -z, -x])


@pytest.mark.parametrize(
    ("at", "code"),
    [
        ({"x": 1}, "INVALID_ARGUMENT"),
        ({}, "INVALID_ARGUMENT"),
        ({"x": 1, "y": 2, "w": 3}, "INVALID_ARGUMENT"),
        ({"x": 1, "y": "x"}, "INVALID_ARGUMENT"),
        ({"x": 0, "y": 0}, "MATH_ERROR"),
    ],
)
def test_a_point_that_cannot_be_used(at: dict, code: str) -> None:
    r = call(
        "math_solve", operation="partial_diff", expr="log(x)*y**2", variables=["x", "y"], at=at
    )
    assert r["error"]["code"] == code


@pytest.mark.parametrize(
    ("at", "text"), [({}, "is an object"), ({"x": True, "y": 1}, "at.x must be")]
)
def test_a_point_refused_with_its_own_reason(at: dict, text: str) -> None:
    err = call("math_solve", operation="diff", expr="x*y", variables=["x"], at=at)["error"]
    assert err["code"] == "INVALID_ARGUMENT" and text in err["message"]


def test_no_point_no_value_and_diff_says_what_it_leaves_out() -> None:
    r = call("math_solve", operation="diff", expr="exp(x*y)*sin(x)", variables=["x", "y"], order=2)
    assert "value" not in r["result"]
    assert "partial_diff" in r["warnings"][0] and "x only" in r["warnings"][0]
    assert not call("math_solve", operation="diff", expr="a*x**2", variables=["x"])["warnings"]


# ---------------------------------------------------------------- names of the Glaser surfaces


def test_glaser_names_its_surfaces() -> None:
    layers = [[0.02, 0.7, 10], [0.08, 0.035, 1], [0.25, 0.5, 8]]
    r = _eng(
        "glaser_condensation",
        layers=layers,
        inside=20,
        outside=-5,
        inside_rh=0.5,
        outside_rh=0.8,
        rsi=0.25,
        rse=0.04,
    )
    assert r["interface_names"] == [
        "inner surface",
        "between layers 1 and 2",
        "between layers 2 and 3",
        "outer surface",
    ]
    assert len(r["interface_temperatures"]) == len(r["interface_names"])
    t = dict(zip(r["interface_names"], r["interface_temperatures"], strict=True))
    q = 25 / (0.25 + 0.04 + 0.02 / 0.7 + 0.08 / 0.035 + 0.25 / 0.5)
    assert t["between layers 2 and 3"] == pytest.approx(-5 + q * (0.04 + 0.25 / 0.5), rel=1e-12)
