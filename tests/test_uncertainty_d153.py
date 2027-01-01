"""Measurement uncertainty and tolerances, level 40 (D153).

Expected values come from the worked examples of the GUM (JCGM 100:2008, H.1 and H.2) and of JCGM 101, or from methods independent
of the code's formulas: slopes by finite differences, large random samples with a fixed seed, every corner of a tolerance chain.
"""

from __future__ import annotations

import itertools
import math

import numpy as np
import pytest
from scipy import stats

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] in (
        "INVALID_ARGUMENT",
        "PARSE_ERROR",
        "FORBIDDEN",
    ), resp
    return resp["error"]["message"]


def warned(op: str, **params: object) -> str:
    return " ".join(call("eng_calc", operation=op, params=params).get("warnings") or [])


def test_drawer_and_level_40() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "uncertainty_tolerances")
    assert d.parent == "eng_calc" and len(d.ops) >= 12  # iso_fit (D168)
    assert next(x for x in levels.LEVELS if x.number == 40).tools == (
        "uncertainty_tolerances",
        "molds",
    )


# ---------------------------------------------------------------- the examples of the GUM

GAUGE = {  # H.1, lengths in nm
    "expression": "ls + d - ls*(da*th + a*dt)",
    "inputs": {
        "ls": {"value": 50_000_623, "u": 25, "dof": 18},
        "d": {"value": 215, "u": 9.7, "dof": 25.6},
        "da": {"value": 0, "half_width": 1e-6, "dof": 50},
        "th": [-0.1, 0.41],
        "a": {"value": 11.5e-6, "half_width": 2e-6},
        "dt": {"value": 0, "half_width": 0.05, "dof": 2},
    },
}


def test_end_gauge_h1() -> None:
    r = run("uncertainty_budget", **GAUGE, confidence=0.99)
    assert r["value"] == 50_000_838 and r["u"] == pytest.approx(32, abs=0.5)
    part = r["contributions"]
    assert (part["ls"], part["d"]) == pytest.approx((25, 9.7)) and part["da"] == pytest.approx(
        2.9, abs=0.05
    )
    assert part["dt"] == pytest.approx(16.6, abs=0.05) and part["th"] == part["a"] == 0
    assert r["effective_dof"] == pytest.approx(16.7, abs=0.2)
    k = run(
        "coverage_factor", confidence=0.99, components=[[25, 18], [9.7, 25.6], [2.9, 50], [16.6, 2]]
    )
    assert k["k_whole_dof"] == pytest.approx(2.92, abs=0.005) and k["expanded"] == pytest.approx(
        93, abs=0.6
    )
    second = run("uncertainty_budget", **GAUGE, second_order="yes")
    assert second["u"] == pytest.approx(34, abs=0.5)
    # H.1.7: l u(da) u(th) and l u(a) u(dt), 1.7 nm. For the first the GUM prints 11.7 nm, its own factors give 11.9
    terms = [
        0.050000623e9 * 1e-6 / math.sqrt(3) * 0.41,
        0.050000623e9 * 2e-6 / math.sqrt(3) * 0.05 / math.sqrt(3),
    ]
    assert second["second_order_variance"] == pytest.approx(math.hypot(*terms) ** 2)


SETS = np.array([[5.007, 19.663e-3, 1.0456], [4.994, 19.639e-3, 1.0438], [5.005, 19.640e-3, 1.0468], [4.990, 19.685e-3, 1.0428],
                 [4.999, 19.678e-3, 1.0433]])  # fmt: skip


def test_resistance_and_reactance_h2() -> None:
    m, u, c = SETS.mean(0), SETS.std(0, ddof=1) / math.sqrt(5), np.corrcoef(SETS.T)
    assert c[0, 1] == pytest.approx(-0.36, abs=0.005) and c[1, 2] == pytest.approx(-0.65, abs=0.005)
    p = {
        "inputs": {
            n: [float(a), float(b)] for n, a, b in zip(("V", "I", "phi"), m, u, strict=True)
        },
        "correlations": [
            ["V", "I", float(c[0, 1])],
            ["V", "phi", float(c[0, 2])],
            ["I", "phi", float(c[1, 2])],
        ],
    }
    for text, value, uc in (
        ("V/I*cos(phi)", 127.732, 0.071),
        ("V/I*sin(phi)", 219.847, 0.295),
        ("V/I", 254.260, 0.236),
    ):
        used = (
            p
            if "phi" in text
            else {
                "inputs": {k: p["inputs"][k] for k in "VI"},
                "correlations": p["correlations"][:1],
            }
        )
        r = run("uncertainty_budget", expression=text, **used)
        assert r["value"] == pytest.approx(value, abs=6e-4) and r["u"] == pytest.approx(
            uc, abs=6e-4
        )
        mc = run("uncertainty_monte_carlo", expression=text, **used)
        assert mc["u"] == pytest.approx(r["u"], rel=0.03) and mc["mean"] == pytest.approx(
            value, abs=0.01
        )


def test_four_rectangles_of_jcgm_101() -> None:
    # 9.2.3: four rectangular quantities with u = 1: the 95 % interval is +-3.88, not +-3.92
    p = {
        "expression": "a+b+c+d",
        "inputs": {n: {"value": 0, "half_width": math.sqrt(3)} for n in "abcd"},
    }
    r = run("uncertainty_monte_carlo", **p, trials=100_000)
    assert r["u"] == pytest.approx(2, rel=0.01) and (r["low"], r["high"]) == pytest.approx(
        (-3.88, 3.88), abs=0.05
    )
    assert run("uncertainty_budget", **p)["expanded"] == pytest.approx(3.92, abs=0.001)
    assert run("uncertainty_monte_carlo", **p) == run("uncertainty_monte_carlo", **p)
    assert (
        run("uncertainty_monte_carlo", **p, seed=2)["mean"]
        != run("uncertainty_monte_carlo", **p)["mean"]
    )


# ---------------------------------------------------------------- budget and Monte Carlo


def test_budget_against_finite_differences() -> None:
    def f(x: float, y: float, z: float) -> float:
        return x * math.exp(-y) + math.sqrt(z) / x

    at, u = [2.0, 0.5, 9.0], [0.01, 0.02, 0.3]
    slopes = []
    for i in range(3):
        hi, lo = list(at), list(at)
        hi[i] += 1e-5
        lo[i] -= 1e-5
        slopes.append((f(*hi) - f(*lo)) / 2e-5)
    r = run(
        "uncertainty_budget",
        expression="x*exp(-y) + sqrt(z)/x",
        inputs={n: [a, b] for n, a, b in zip("xyz", at, u, strict=True)},
    )
    part = [s * v for s, v in zip(slopes, u, strict=True)]
    assert list(r["sensitivities"].values()) == pytest.approx(slopes, rel=1e-8) and r[
        "u"
    ] == pytest.approx(math.hypot(*part))
    assert list(r["shares"].values()) == pytest.approx(
        [v**2 / math.hypot(*part) ** 2 for v in part]
    )
    assert r["relative_u"] == pytest.approx(r["u"] / f(*at)) and r["effective_dof"] is None
    assert r["coverage_factor"] == pytest.approx(1.96, abs=1e-3)
    square = run(
        "uncertainty_budget", expression="x**2", inputs={"x": [0, 0.1]}, second_order="yes"
    )
    assert square["u"] == pytest.approx(
        math.sqrt(2) * 0.01
    )  # variance of the square of a normal quantity: 2 u^4


def test_survivors_of_the_first_mutations() -> None:
    # cube of a normal quantity: variance 9 m^4 s^2 + 36 m^2 s^4 + 15 s^6; the second order gives the first two terms
    cube = run("uncertainty_budget", expression="x**3", inputs={"x": [-1, 0.1]}, second_order="yes")
    assert cube["u"] == pytest.approx(math.sqrt(9e-2 + 36e-4)) and cube[
        "relative_u"
    ] == pytest.approx(cube["u"])
    apart = run("compare_results", values=[0, 0.3], uncertainties=[0.1, 0.0001])
    assert abs(apart["en"][0]) == pytest.approx(1.5, rel=1e-3) and apart["agree"] is False
    low = run("conformity", value=1, u=1, lower=0, upper=100)
    assert low["probability_inside"] == pytest.approx(0.841345, abs=1e-6)


def test_distributions_of_the_draws() -> None:
    for shape, a in (
        ("rectangular", math.sqrt(3)),
        ("triangular", math.sqrt(6)),
        ("u_shaped", math.sqrt(2)),
    ):
        r = run(
            "uncertainty_monte_carlo",
            expression="x",
            inputs={"x": {"value": 5, "half_width": a, "distribution": shape}},
            confidence=0.5,
        )
        assert (
            r["u"] == pytest.approx(1, rel=0.02)
            and r["mean"] == pytest.approx(5, abs=0.03)
            and r["median"] == pytest.approx(5, abs=0.05)
        )
        half = {
            "rectangular": a / 2,
            "triangular": a * (1 - math.sqrt(0.5)),
            "u_shaped": a * math.sin(math.pi / 4),
        }[shape]
        assert r["high"] - 5 == pytest.approx(half, rel=0.05)
    t = run(
        "uncertainty_monte_carlo",
        expression="x",
        inputs={"x": {"value": 0, "u": 1, "dof": 4}},
        trials=50_000,
    )
    assert t["high"] == pytest.approx(stats.t.ppf(0.975, 4), rel=0.05)
    e = run("uncertainty_monte_carlo", expression="exp(x)", inputs={"x": [0, 1]}, trials=50_000)
    lo, hi = e["shortest_interval"]
    assert hi - lo < e["high"] - e["low"] and lo < e["low"] and e["trials"] == 50_000
    assert e["u_of_the_mean"] == pytest.approx(e["u"] / math.sqrt(50_000))


def test_budget_inputs() -> None:
    assert "no value for y" in bad("uncertainty_budget", expression="x*y", inputs={"x": [1, 1]})
    assert "different inputs" in bad(
        "uncertainty_budget", expression="x", inputs={"x": [1, 1]}, correlations=[["x", "x", 1]]
    )
    assert "between -1 and 1" in bad(
        "uncertainty_budget",
        expression="x+y",
        inputs={"x": [1, 1], "y": [1, 1]},
        correlations=[["x", "y", 2]],
    )
    three = {n: [1, 1] for n in "xyz"}
    off = [["x", "y", -0.9], ["y", "z", -0.9], ["x", "z", -0.9]]
    assert "hold together" in bad(
        "uncertainty_budget", expression="x+y+z", inputs=three, correlations=off
    )
    assert "half_width goes" in bad(
        "uncertainty_budget", expression="x", inputs={"x": {"value": 1, "u": 1, "half_width": 1}}
    )
    assert "fields value" in bad(
        "uncertainty_budget", expression="x", inputs={"x": {"value": 1, "sigma": 1}}
    )
    assert "without correlations" in bad(
        "uncertainty_budget",
        expression="x+y",
        inputs={"x": [1, 1], "y": [1, 1]},
        correlations=[["x", "y", 0.5]],
        second_order="yes",
    )
    assert "must be normal" in bad(
        "uncertainty_monte_carlo",
        expression="x+y",
        inputs={"x": [1, 1], "y": {"value": 1, "half_width": 1}},
        correlations=[["x", "y", 0.5]],
    )
    assert "no finite value" in bad("uncertainty_budget", expression="1/x", inputs={"x": [0, 1]})
    bad("uncertainty_budget", expression="__import__('os').system('ls')", inputs={"x": [1, 1]})


# ---------------------------------------------------------------- standard_uncertainty and coverage_factor


def test_standard_uncertainty() -> None:
    x = [10.1, 10.3, 9.9, 10.2, 10.0]
    r = run("standard_uncertainty", readings=x)
    s = math.sqrt(sum((v - 10.1) ** 2 for v in x) / 4)
    assert (
        r["mean"] == pytest.approx(10.1)
        and r["standard_deviation"] == pytest.approx(s)
        and r["u"] == pytest.approx(s / math.sqrt(5))
    )
    assert r["effective_dof"] == 4 and r["coverage_factor"] == pytest.approx(
        2.776, abs=1e-3
    )  # GUM, table G.2: 2.78
    a = run("standard_uncertainty", readings=x, half_width=0.1, resolution=0.01, expanded=0.06)
    parts = [s / math.sqrt(5), 0.1 / math.sqrt(3), 0.01 / math.sqrt(12), 0.03]
    assert a["u"] == pytest.approx(math.hypot(*parts)) and a["effective_dof"] == pytest.approx(
        4 * (a["u"] / parts[0]) ** 4
    )
    assert a["expanded_uncertainty"] == pytest.approx(
        a["u"] * stats.t.ppf(0.975, a["effective_dof"])
    )
    rng = np.random.default_rng(0)
    for shape, draw in (("rectangular", rng.uniform(-1, 1, 400_000)), ("triangular", rng.triangular(-1, 0, 1, 400_000)),
                        ("u_shaped", np.sin(rng.uniform(0, 7 * math.pi * 2, 400_000)))):  # fmt: skip
        assert run("standard_uncertainty", half_width=1, distribution=shape)["u"] == pytest.approx(
            draw.std(), rel=0.01
        )
    assert run("standard_uncertainty", expanded=3, k=3)["effective_dof"] is None
    assert "two or more" in bad("standard_uncertainty", readings=[1])
    assert "goes with" in bad("standard_uncertainty", readings=[1, 2], distribution="triangular")
    assert "Give params.readings" in bad("standard_uncertainty")


def test_coverage_factor() -> None:
    # GUM, table G.2: t95(19) = 2.09, t99(16) = 2.92, t95.45 with infinite degrees of freedom = 2.00
    assert run("coverage_factor", dof=19, u=2)["expanded"] == pytest.approx(4.18, abs=0.01)
    assert run("coverage_factor", dof=16, confidence=0.99)["k"] == pytest.approx(2.92, abs=0.005)
    c = run("coverage_factor", components=[[1, None], [2, None]], confidence=0.9545)
    assert (
        c["k"] == pytest.approx(2, abs=1e-3)
        and c["dof"] is None
        and c["u"] == pytest.approx(math.sqrt(5))
    )
    assert run("coverage_factor", dof=16.9)["k_whole_dof"] == run("coverage_factor", dof=16)["k"]


# ---------------------------------------------------------------- round_uncertainty and compare_results


@pytest.mark.parametrize(
    ("v", "u", "digits", "how", "text", "short"),
    [
        (50.000838123, 0.0000324, 2, "nearest", "50.000838 +- 0.000032", "50.000838(32)"),
        (100.02147, 0.00035, 2, "nearest", "100.02147 +- 0.00035", "100.02147(35)"),
        (10.0473, 0.0996, 2, "nearest", "10.05 +- 0.10", "10.05(10)"),
        (1234.5, 23.4, 1, "up", "1230 +- 30", "1230 +- 30"),
        (1.23456, 0.0231, 1, "up", "1.23 +- 0.03", "1.23(3)"),
        (-7.777, 0.95, 1, "nearest", "-8 +- 1", "-8(1)"),
    ],
)
def test_rounding(v: float, u: float, digits: int, how: str, text: str, short: str) -> None:
    r = run("round_uncertainty", value=v, u=u, digits=digits, rounding=how)
    assert r["text"] == text and r["short"] == short


def test_rounding_of_very_large_and_small_numbers() -> None:
    assert (
        run("round_uncertainty", value=2.99792458e20, u=5.4e18, digits=1)["text"]
        == "(3.00 +- 0.05)e+20"
    )
    small = run("round_uncertainty", value=6.62607015e-34, u=1.23e-36)
    assert small["text"] == small["short"] == "(6.626 +- 0.012)e-34"
    assert run("round_uncertainty", value=0, u=1e-300)["text"] == "(0.0 +- 1.0)e-300"
    assert run("coverage_factor", dof=1e30)["k_whole_dof"] == pytest.approx(1.96, abs=1e-3)


def test_compare_results() -> None:
    r = run("compare_results", values=[10.1, 10.3], uncertainties=[0.05, 0.1])
    assert r["weighted_mean"] == pytest.approx((10.1 * 400 + 10.3 * 100) / 500) and r[
        "u_of_the_mean"
    ] == pytest.approx(1 / math.sqrt(500))
    assert (
        r["en"]
        == pytest.approx([-0.2 / 2 / math.hypot(0.05, 0.1), 0.2 / 2 / math.hypot(0.05, 0.1)])
        and r["agree"] is True
    )
    assert r["chi_square"] == pytest.approx((0.2 / math.hypot(0.05, 0.1)) ** 2)
    assert r["probability"] == pytest.approx(math.erfc(math.sqrt(r["chi_square"] / 2)))
    three = run("compare_results", values=[1, 1.1, 2], uncertainties=[0.1, 0.1, 0.1])
    mean = 4.1 / 3
    assert (
        three["birge_ratio"]
        == pytest.approx(math.sqrt(sum((v - mean) ** 2 for v in (1, 1.1, 2)) / 0.01 / 2))
        and three["agree"] is False
    )
    others = 1.05  # the third against the mean of the other two is the same test
    assert three["en"][2] == pytest.approx((2 - others) / (2 * math.sqrt(0.01 + 0.005)))
    ref = run(
        "compare_results",
        values=[10.1],
        uncertainties=[0.05],
        reference=10,
        reference_uncertainty=0.12,
        k=3,
    )
    assert ref["en"] == pytest.approx([0.1 / 3 / 0.13])
    assert "Two values" in bad("compare_results", values=[1], uncertainties=[1])


# ---------------------------------------------------------------- conformity and process_capability


def test_conformity() -> None:
    draws = np.random.default_rng(1).normal(10.02, 0.02, 400_000)
    r = run("conformity", value=10.02, u=0.02, lower=9.95, upper=10.05)
    assert r["probability_inside"] == pytest.approx(
        np.mean((draws > 9.95) & (draws < 10.05)), abs=2e-3
    )
    assert (
        r["decision"] == "undecided"
        and r["value_inside"] is True
        and r["capability_ratio"] == pytest.approx(0.1 / 0.08)
    )
    assert r["acceptance_limits"] == pytest.approx(
        [9.95 + 1.6449 * 0.02, 10.05 - 1.6449 * 0.02], abs=1e-5
    )
    one = run("conformity", value=5, u=0.1, upper=5.3)
    assert one["decision"] == "conforms" and one["acceptance_limits"][0] is None
    edge = run("conformity", value=one["acceptance_limits"][1], u=0.1, upper=5.3)
    assert edge["probability_inside"] == pytest.approx(0.95)
    assert run("conformity", value=5.6, u=0.1, upper=5.3)["decision"] == "does_not_conform"
    assert run("conformity", value=5, u=1, lower=4.9, upper=5.1)["acceptance_limits"] is None
    assert "lower below upper" in bad("conformity", value=5, u=1, lower=6, upper=5)


def test_capability() -> None:
    r = run("process_capability", mean=10.01, sigma=0.01, lower=9.97, upper=10.03, target=10)
    assert (
        r["cp"] == pytest.approx(1)
        and r["cpk"] == pytest.approx(2 / 3)
        and r["cpm"] == pytest.approx(0.06 / 6 / math.sqrt(2e-4))
    )
    assert (
        r["ppm_above"] == pytest.approx(22750, abs=1)
        and r["ppm_outside"] == pytest.approx(22750 + 31.7, abs=1)
        and r["sigma_level"] == pytest.approx(2)
    )
    # a centred process with Cp = 1: 2,700 parts per million outside
    assert run("process_capability", mean=0, sigma=1, lower=-3, upper=3)[
        "ppm_outside"
    ] == pytest.approx(2700, abs=0.3)
    x = [1.0, 2.0, 3.0, 4.0, 9.0]
    d = run("process_capability", data=x, upper=8)
    assert (
        d["outside_seen"] == 1
        and d["sigma"] == pytest.approx(np.std(x, ddof=1))
        and d["cpk"] == pytest.approx((8 - 3.8) / 3 / np.std(x, ddof=1))
    )
    assert "cp" not in d and "all equal" in bad("process_capability", data=[1, 1], upper=2)


# ---------------------------------------------------------------- tolerance_stack and fit_limits


def test_chain_of_tolerances() -> None:
    parts = [
        {"nominal": 50, "plus": 0.1, "minus": 0.05},
        {"nominal": 20, "tolerance": 0.1, "direction": -1},
        {"nominal": 5, "tolerance": 0.02, "count": 3, "direction": -1},
    ]
    sides = [(49.95, 50.1), (19.9, 20.1), *[(4.98, 5.02)] * 3]
    gaps = [c[0] - sum(c[1:]) for c in itertools.product(*sides)]
    r = run("tolerance_stack", parts=parts, lower=14.8, upper=15.3)
    assert (
        (r["smallest"], r["largest"]) == pytest.approx((min(gaps), max(gaps)))
        and r["nominal"] == 15
        and r["middle"] == pytest.approx(15.025)
    )
    assert r["root_sum_square"] == pytest.approx(
        math.sqrt(0.075**2 + 0.1**2 + 3 * 0.02**2)
    ) and sum(r["shares"]) == pytest.approx(1)
    assert r["statistical_range"] == pytest.approx(
        [15.025 - r["root_sum_square"], 15.025 + r["root_sum_square"]]
    )
    assert r["always_inside"] is False
    rng = np.random.default_rng(3)
    n = 400_000
    x = (
        rng.normal(50.025, 0.025, n)
        - rng.normal(20, 0.1 / 3, n)
        - rng.normal(5, 0.02 / 3, (3, n)).sum(0)
    )
    tight = run("tolerance_stack", parts=parts, lower=14.95, upper=15.1)
    assert tight["ppm_outside"] == pytest.approx(1e6 * np.mean((x < 14.95) | (x > 15.1)), rel=0.02)
    assert run("tolerance_stack", parts=parts, lower=14.7, upper=15.4)["always_inside"] is True
    assert "tolerance" in bad("tolerance_stack", parts=[{"nominal": 5, "tolerance": 1, "plus": 1}])
    assert "fields" in bad("tolerance_stack", parts=[{"size": 5}])
    assert "sigma_level" in bad("tolerance_stack", parts=parts, sigma_level=4)


def test_fits() -> None:
    # 25 H7/g6: hole +0.021 / 0, shaft -0.007 / -0.020
    g = run(
        "fit_limits",
        nominal=25,
        hole_upper=0.021,
        hole_lower=0,
        shaft_upper=-0.007,
        shaft_lower=-0.020,
    )
    assert (
        g["kind"] == "clearance"
        and g["largest_clearance"] == pytest.approx(0.041)
        and g["smallest_clearance"] == pytest.approx(0.007)
    )
    assert (
        g["hole"] == [25, 25.021]
        and g["shaft"] == pytest.approx([24.98, 24.993])
        and g["fit_tolerance"] == pytest.approx(0.034)
    )
    # 25 H7/k6: shaft +0.015 / +0.002: transition; the chance of interference against random pairs
    k = run(
        "fit_limits",
        nominal=25,
        hole_upper=0.021,
        hole_lower=0,
        shaft_upper=0.015,
        shaft_lower=0.002,
    )
    rng = np.random.default_rng(4)
    gap = rng.normal(0.0105, 0.021 / 6, 400_000) - rng.normal(0.0085, 0.013 / 6, 400_000)
    assert k["kind"] == "transition" and k["interference_probability"] == pytest.approx(
        np.mean(gap < 0), abs=3e-3
    )
    s = run(
        "fit_limits",
        nominal=25,
        hole_upper=0.021,
        hole_lower=0,
        shaft_upper=0.048,
        shaft_lower=0.035,
    )
    assert (
        s["kind"] == "interference"
        and s["interference_probability"] == pytest.approx(1)
        and s["mean_clearance"] == pytest.approx(-0.031)
    )
    assert "same unit" in bad(
        "fit_limits", nominal=25, hole_upper=21, hole_lower=0, shaft_upper=-7, shaft_lower=-20
    )
    assert "at least the lower" in bad(
        "fit_limits", nominal=25, hole_upper=0, hole_lower=0.021, shaft_upper=0, shaft_lower=0
    )
