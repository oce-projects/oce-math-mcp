"""D121: math_numeric.quad with 3 or more variables and at most 15 digits uses scipy nquad.

Nested mpmath.quad at 3 levels makes millions of high-precision evaluations: the field of a charged
sphere as a triple integral in spherical coordinates went over the 5 s limit (RAG doc 62, par. 9).
"""

from __future__ import annotations

import math
import time

from tests.conftest import call, ok

NQUAD_WARNING = "scipy nquad"
SPHERE = "(2 - r*cos(th))/(4 + r**2 - 4*r*cos(th))**(3/2)*r**2*sin(th)"


def _quad(expr: str, bounds: list[list[object]], **extra: object) -> dict[str, object]:
    resp = call("math_numeric", operation="quad", expr=expr, bounds=bounds, **extra)
    assert resp["ok"], resp["error"]
    return resp


def test_field_of_a_charged_sphere_in_spherical_coordinates() -> None:
    # Unit charge density in a sphere of radius 1, field point at distance 2 on the z axis:
    # Gauss gives Q / d^2 = (4/3 pi) / 4 = pi / 3 (constant 1 / (4 pi eps0) left out).
    t0 = time.perf_counter()
    resp = _quad(SPHERE, [["r", 0, 1], ["th", 0, "pi"], ["ph", 0, "2*pi"]])
    elapsed = time.perf_counter() - t0
    value = float(resp["result"]["value"])
    assert math.isclose(value, math.pi / 3, rel_tol=1e-10)
    assert any(NQUAD_WARNING in w for w in resp["warnings"])
    assert elapsed < 30  # nested mpmath took minutes; nquad takes well under a second when idle


def test_bounds_that_depend_on_outer_variables() -> None:
    # Volume of the tetrahedron x, y, z >= 0, x + y + z <= 1; the first bound is the innermost.
    r = ok(
        "math_numeric",
        operation="quad",
        expr="1",
        bounds=[["z", 0, "1 - x - y"], ["y", 0, "1 - x"], ["x", 0, 1]],
    )
    assert math.isclose(float(r["value"]), 1 / 6, rel_tol=1e-12)


def test_order_of_the_bounds_matters() -> None:
    # x**2 over y in [0, x], x in [0, 1], z in [0, 2]: 2 * 1/4 = 1/2.
    r = ok(
        "math_numeric",
        operation="quad",
        expr="x**2",
        bounds=[["y", 0, "x"], ["x", 0, 1], ["z", 0, 2]],
    )
    assert math.isclose(float(r["value"]), 0.5, rel_tol=1e-12)


def test_infinite_bounds() -> None:
    r = ok(
        "math_numeric",
        operation="quad",
        expr="exp(-z)*x*y",
        bounds=[["x", 0, 1], ["y", 0, 2], ["z", 0, "oo"]],
    )
    assert math.isclose(float(r["value"]), 1.0, rel_tol=1e-8)
    assert float(r["error_estimate"]) < 1e-6


def test_more_than_15_digits_keeps_mpmath() -> None:
    resp = _quad("1", [["x", 0, 1], ["y", 0, 1], ["z", 0, 1]], digits=20)
    assert resp["result"]["value"] == "1.0"
    assert not any(NQUAD_WARNING in w for w in resp["warnings"])


def test_two_variables_keep_mpmath() -> None:
    resp = _quad("x*y", [["x", 0, 1], ["y", 0, 2]])
    assert math.isclose(float(resp["result"]["value"]), 1.0, rel_tol=1e-14)
    assert not any(NQUAD_WARNING in w for w in resp["warnings"])


def test_a_divergent_integral_is_an_error() -> None:
    resp = call(
        "math_numeric",
        operation="quad",
        expr="1/(x*y*z)",
        bounds=[["x", 0, 1], ["y", 0, 1], ["z", 0, 1]],
    )
    assert not resp["ok"]
    assert resp["error"]["code"] == "MATH_ERROR"


def test_an_infinite_value_is_an_error() -> None:
    # 1e400 is beyond double precision: the integrand is inf everywhere and QUADPACK gives no warning.
    resp = call(
        "math_numeric",
        operation="quad",
        expr="1e200*1e200*x*y*z",
        bounds=[["x", 0, 1], ["y", 0, 1], ["z", 0, 1]],
    )
    assert not resp["ok"]
    assert resp["error"]["code"] == "MATH_ERROR"
    assert "non-finite" in resp["error"]["message"]
