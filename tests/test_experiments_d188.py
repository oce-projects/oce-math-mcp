"""Design of experiments, distributions, control charts, queues, solids, databases, buy or rent (D188)."""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest

from oce_math_mcp.tools.eng_experiments import range_constants
from tests.conftest import ROOT, call, ok

EXAMPLES = json.loads((ROOT / "tests/examples_v051.json").read_text(encoding="utf-8"))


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


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples_answer(op: str) -> None:
    for params in EXAMPLES[op]:
        r = call("eng_calc", operation=op, params=params)
        assert r["ok"] and r["formula_used"] and r["formatted"], r


# ---------------------------------------------------------------- experiments

ABC = {"a": [0, 1], "b": [10, 20], "c": [-1, 1]}


def test_full_factorial_finds_the_model() -> None:
    plan = run("doe_design", factors=ABC)
    assert (
        plan["runs"] == 8
        and sorted(plan["order"]) == list(range(1, 9))
        and plan["order"] != list(range(1, 9))
    )
    assert len({tuple(r) for r in plan["plan"]}) == 8
    y = [5 + 3 * a + 0.2 * b + 0.5 * a * c for a, b, c in plan["plan"]]
    r = run("doe_design", factors=ABC, results=y)
    assert (
        r["effects"]["a"] == near(3)
        and r["effects"]["b"] == near(2)
        and r["effects"]["a x c"] == near(0.5)
    )
    assert r["effects"]["c"] == near(0.5) and abs(r["effects"]["b x c"]) < 1e-12
    assert (
        r["best_run"] == [1, 20, 1]
        and run("doe_design", factors=ABC, results=y, goal="min")["best_run"][0] == 0
    )


def test_published_filtration_experiment() -> None:
    """Montgomery, pilot plant filtration rate, 2^4: A 21.625, C 9.875, D 14.625, AC -18.125, AD 16.625."""
    y = [45, 71, 48, 65, 68, 60, 80, 65, 43, 100, 45, 104, 75, 86, 70, 96]
    r = run("doe_design", factors={k: [-1, 1] for k in "ABCD"}, results=y)
    e = r["effects"]
    assert (e["A"], e["C"], e["D"], e["A x C"], e["A x D"]) == (
        21.625,
        9.875,
        14.625,
        -18.125,
        16.625,
    )
    assert r["margin"] == near(
        2.571 * 2.625, 1e-3
    )  # the pseudo standard error of the book is 2.625
    assert set(r["significant"]) == {"A", "C", "D", "A x C", "A x D"}


def test_fractions_and_their_aliases() -> None:
    f = {k: [-1, 1] for k in "ABCDEFG"}
    r = run("doe_design", factors=f, kind="fractional", runs=8)
    x = np.array(r["plan"])
    assert (
        r["resolution"] == 3
        and np.array_equal(x.T @ x, 8 * np.eye(7))
        and len(r["defining_words"]) == 15
    )
    half = run(
        "doe_design", factors={k: [-1, 1] for k in "ABCD"}, kind="fractional", generators=["D=ABC"]
    )
    assert (
        half["defining_words"] == ["ABCD"]
        and half["aliases"]["AB"] == ["CD"]
        and "A" not in half["aliases"]
    )
    x = np.array(half["plan"])
    assert np.array_equal(x[:, 3], x[:, 0] * x[:, 1] * x[:, 2])
    six = run("doe_design", factors={k: [-1, 1] for k in "ABCDEF"}, kind="fractional", runs=16)
    assert six["resolution"] == 4 and six["defining_words"] == ["ABCE", "ADEF", "BCDF"]
    assert "power of two" in bad("doe_design", factors=ABC, kind="fractional", runs=6)
    assert "is not like" in bad("doe_design", factors=ABC, kind="fractional", generators=["C=C"])


@pytest.mark.parametrize("kind", ["box_behnken", "central_composite"])
def test_surface_plans_find_the_top(kind: str) -> None:
    f = {"t": [180, 220], "v": [30, 70], "h": [0.1, 0.3]}
    plan = run("doe_design", factors=f, kind=kind)
    assert plan["runs"] == {"box_behnken": 15, "central_composite": 18}[kind]

    def y(t: float, v: float, h: float) -> float:
        return (
            50
            - ((t - 206) / 20) ** 2
            - 2 * ((v - 44) / 20) ** 2
            - 0.5 * ((h - 0.24) / 0.1) ** 2
            + 0.3 * (t - 206) / 20 * (v - 44) / 20
        )

    r = run("doe_design", factors=f, kind=kind, results=[y(*row) for row in plan["plan"]])
    assert (
        r["r_squared"] == near(1) and r["stationary_kind"] == "maximum" and r["stationary_inside"]
    )
    assert r["stationary_point"] == pytest.approx([206, 44, 0.24], rel=1e-6) and r[
        "best_value"
    ] == near(50, 1e-6)
    low = run(
        "doe_design", factors=f, kind=kind, results=[y(*row) for row in plan["plan"]], goal="min"
    )
    assert low["best_value"] < 47


def test_levels_plan() -> None:
    star = np.array(
        run("doe_design", factors={"a": [-1, 1], "b": [-1, 1]}, kind="central_composite")["plan"]
    )
    assert star.max() == near(math.sqrt(2)) and len(star) == 12
    r = run("doe_design", factors={"a": [1, 2, 3], "b": [5, 6]}, kind="levels")
    assert r["runs"] == 6 and [3, 6] in r["plan"]
    assert "exactly two" in bad("doe_design", factors={"a": [1, 2, 3], "b": [5, 6]})


# ---------------------------------------------------------------- distributions


def test_fit_recognises_its_own_samples() -> None:
    rng = np.random.default_rng(7)
    weibull = run("distribution_fit", data=(1000 * rng.weibull(2.2, 400)).tolist())
    assert weibull["best"] == "weibull" and weibull["p_value"] > 0.05
    assert weibull["fits"]["weibull"]["parameters"]["shape"] == near(2.2, 0.1)
    wrong = run("distribution_fit", data=(1000 * rng.weibull(0.8, 300)).tolist(), kind="normal")
    assert wrong["p_value"] < 0.05 and wrong["normal_p_value"] < 0.01


def test_normal_fit_and_return_value() -> None:
    x = [9.8, 10.1, 10.0, 10.3, 9.9, 10.2, 9.7, 10.0]
    r = run("distribution_fit", data=x, kind="normal", limit=10.5, probability=0.5)
    m, s = float(np.mean(x)), float(np.std(x))
    assert r["fits"]["normal"]["parameters"] == {"mean": near(m), "sigma": near(s)} and r[
        "quantile"
    ] == near(m)
    assert r["share_above"] == near(0.5 * math.erfc((10.5 - m) / s / math.sqrt(2)))
    g = run(
        "distribution_fit",
        data=[40, 52, 47, 61, 38, 55, 49, 70, 44, 58],
        kind="gumbel",
        return_period=50,
    )
    par = g["fits"]["gumbel"]["parameters"]
    assert g["return_value"] == near(par["mode"] - par["scale"] * math.log(-math.log(0.98)))


def test_outlier_of_grubbs() -> None:
    """Table of Grubbs, two sides, 5 %: 2.290 for 10 values."""
    x = [10.1, 10.0, 9.9, 10.2, 10.0, 9.8, 10.1, 9.9, 10.0, 12.0]
    r = run("distribution_fit", data=x, kind="normal")
    assert r["grubbs_limit"] == pytest.approx(2.290, abs=0.001) and r["outlier"] == 12
    assert run("distribution_fit", data=x[:-1], kind="normal")["outlier"] is None


# ---------------------------------------------------------------- control charts


@pytest.mark.parametrize(
    ("n", "d2", "d3"), [(2, 1.128, 0.853), (5, 2.326, 0.864), (10, 3.078, 0.797)]
)
def test_constants_of_the_range(n: int, d2: float, d3: float) -> None:
    assert range_constants(n) == (pytest.approx(d2, abs=0.0006), pytest.approx(d3, abs=0.0012))


def test_mean_and_range_chart() -> None:
    """Handbook constants for samples of 5: A2 = 0.577, D4 = 2.114."""
    rng = np.random.default_rng(3)
    rows = rng.normal(20, 0.1, (25, 5))
    r = run("process_capability", chart="xbar_r", data=rows.tolist())
    mean, spread = float(rows.mean()), float(np.ptp(rows, axis=1).mean())
    assert (
        r["upper_limits"] - mean == near(0.577 * spread, 1e-3)
        and r["range_upper"] == near(2.114 * spread, 2e-3)
        and r["range_lower"] == 0
    )
    rows[12] += 0.3
    assert 13 in run("process_capability", chart="xbar_r", data=rows.tolist())["out_of_control"]
    rows[3, 0] += 1
    assert 4 in run("process_capability", chart="xbar_r", data=rows.tolist())["range_out"]


def test_other_charts() -> None:
    x = [10.0, 10.2, 9.9, 10.1, 9.8, 10.0, 10.1, 9.9, 13.0]
    r = run("process_capability", chart="i_mr", data=x)
    assert r["sigma"] == near(float(np.abs(np.diff(x)).mean()) / 1.128379, 1e-4)
    parts = run("process_capability", chart="p", data=[[2, 100], [3, 100], [1, 50], [15, 100]])
    assert parts["centre"] == near(21 / 350) and parts["out_of_control"] == [4]
    assert parts["upper_limits"][2] == near(0.06 + 3 * math.sqrt(0.06 * 0.94 / 50))
    drift = [0.0] * 10 + [1.0] * 12
    c = run("process_capability", chart="cusum", data=drift, target=0, sigma=1)
    assert c["points"][-1] == near(6) and c["out_of_control"] == [21, 22]
    down = run("process_capability", chart="cusum", data=[-v for v in drift], target=0, sigma=1)
    assert down["out_of_control"] == [21, 22]
    e = run("process_capability", chart="ewma", data=[0.0, 1.0, 1.0], target=0, sigma=1)
    assert e["points"][2] == near(0.36) and e["upper_limits"][0] == near(0.6)
    side = run("process_capability", chart="i_mr", data=[0.1] * 9, target=0, sigma=1)
    assert side["long_runs"] == [8, 9] and not side["ok"]


# ---------------------------------------------------------------- choices


def test_pareto_front_and_compromise() -> None:
    options = {"a": [1, 10], "b": [2, 5], "c": [3, 6], "d": [5, 1], "e": [2, 5]}
    r = run("pareto_front", options=options, goals=["min", "min"])
    assert (
        r["front"] == ["a", "b", "d", "e"]
        and r["beaten_by"] == {"c": ["b", "e"]}
        and r["compromise"] in ("b", "e")
    )
    assert run("pareto_front", options=options, goals=["min", "max"])["front"] == ["a"]
    assert (
        run("pareto_front", options=options, goals=["min", "min"], weights=[1, 0])["compromise"]
        == "a"
    )


def test_buying_against_renting() -> None:
    r = run("buy_or_rent", price=10000, residual=2000, upkeep=500, years=5, rate=0.05, rent=2500)
    npv = lambda c: sum(v / 1.05**t for t, v in enumerate(c))  # noqa: E731
    assert r["cost_buy"] == near(npv([10000, 500, 500, 500, 500, -1500])) and r[
        "cost_rent"
    ] == near(npv([0] + [2500] * 5))
    assert (
        run(
            "buy_or_rent",
            price=10000,
            residual=2000,
            upkeep=500,
            years=5,
            rate=0.05,
            rent=r["rent_break_even"],
        )["saving"]
        < 1e-6
    )
    assert r["yearly_cost_buy"] == near(r["cost_buy"] * 0.05 / (1 - 1.05**-5))
    plain = run("buy_or_rent", price=1000, years=4, rent=300)
    assert (
        plain["years_break_even"] == 4
        and plain["better"] == "buy"
        and plain["yearly_cost_buy"] == near(250)
    )
    grown = run("buy_or_rent", price=1000, years=3, rent=300, inflation=0.1)
    assert grown["cost_rent"] == near(300 * (1 + 1.1 + 1.21))


# ---------------------------------------------------------------- queues, radio, database


def test_queue_with_constant_service() -> None:
    q = {"arrival_rate": 8, "service_time": 0.1}
    random, steady = run("llm_serving_queue", **q), run("llm_serving_queue", **q, cv=0)
    assert steady["mean_wait"] == near(random["mean_wait"] / 2) and steady["mean_wait"] == near(
        8 * 0.01 / (2 * 0.2)
    )


def test_queue_with_scattered_service() -> None:
    q = {"arrival_rate": 8, "service_time": 0.1}
    assert run("llm_serving_queue", **q, cv=2)["mean_wait"] == near(
        2.5 * run("llm_serving_queue", **q)["mean_wait"]
    )


def test_queue_that_refuses() -> None:
    """No waiting room: formula B of Erlang; one slot, room 3: geometric."""
    r = run("llm_serving_queue", arrival_rate=2, service_time=1, slots=3, room=3)
    assert r["refused_share"] == near((8 / 6) / (1 + 2 + 2 + 8 / 6)) and r["mean_wait"] == 0
    one = run("llm_serving_queue", arrival_rate=2, service_time=1, slots=1, room=3)
    assert one["refused_share"] == near(8 / 15) and one["mean_waiting"] == near(
        (4 * 1 + 8 * 2) / 15
    )
    assert one["mean_wait"] == near(one["mean_waiting"] / (2 * 7 / 15))


def test_radio_in_a_house() -> None:
    q = {"frequency": 2.45e9, "tx_power_dbm": 20, "sensitivity_dbm": -70, "distance": 10}
    free = run("link_budget", **q)
    wall = run("link_budget", **q, walls=[[2, 8], [1, 3]])
    assert wall["rx_power_dbm"] == near(free["rx_power_dbm"] - 19) and wall["obstacles_db"] == 19
    house = run("link_budget", **q, indoor_n=28, floors=1)
    assert house["rx_power_dbm"] == near(free["rx_power_dbm"] - 8 - 15)
    edge = run("link_budget", **(q | {"distance": house["max_range"]}), indoor_n=28, floors=1)
    assert edge["margin_db"] == pytest.approx(0, abs=1e-9)


def test_size_of_a_database() -> None:
    r = run(
        "io_rate",
        rows=1e7,
        row_size=[100, "B"],
        key_size=[8, "B"],
        indexes=2,
        queries=500,
        cache_hit=0.9,
        latency=[100, "us"],
    )
    assert r["rows_in_a_page"] == 63 and r["table_size"] == math.ceil(1e7 / 63) * 8192
    fan = math.floor(8152 * 0.9 / 20)
    leaves = math.ceil(1e7 / fan)
    assert (
        r["index_depth"] == 3 and r["index_size"] == (leaves + math.ceil(leaves / fan) + 1) * 8192
    )
    assert r["total_size"] == r["table_size"] + 2 * r["index_size"] and r[
        "disk_reads_per_second"
    ] == near(200)
    assert r["query_time"] == near(4 * 0.1 * 1e-4) and r["connections_busy"] == near(500 * 4e-5)


# ---------------------------------------------------------------- solids


def solid(shape: str, **p: Any) -> dict[str, Any]:
    return ok(
        "geom3d_measure",
        operation="solid_properties",
        params={"shape": shape, "density": 1000, "length_unit": "m"} | p,
    )


def points_in(box: list[float], inside: Any, n: int = 120) -> tuple[float, np.ndarray, np.ndarray]:
    """Volume, centroid and moments of a solid cut in small cubes, one slice at a time."""
    x, y, z = (
        (np.arange(n) + 0.5) / n * (b - a) + a for a, b in zip(box[::2], box[1::2], strict=True)
    )
    cell = math.prod((b - a) / n for a, b in zip(box[::2], box[1::2], strict=True))
    xs, ys = np.meshgrid(x, y, indexing="ij")
    count, first, second = 0, np.zeros(3), np.zeros(3)
    for h in z:
        keep = inside(xs, ys, h)
        q = np.array([xs[keep], ys[keep], np.full(int(keep.sum()), h)])
        count, first, second = (
            count + q.shape[1],
            first + q.sum(axis=1),
            second + (q**2).sum(axis=1),
        )
    g = first / count
    s = (second - count * g**2) * cell
    return count * cell, g, np.array([s[1] + s[2], s[0] + s[2], s[0] + s[1]])


TRIANGLE = [[0, 0], [2, 0], [1, 1.5]]


SOLIDS: dict[str, tuple[dict[str, Any], list[float], Any]] = {
    "frustum": (
        {"radius": 1.0, "top_radius": 0.5, "height": 2.0},
        [-1, 1, -1, 1, 0, 2],
        lambda x, y, z: x**2 + y**2 < (1 - z / 4) ** 2,
    ),
    "torus": (
        {"ring_radius": 1.0, "radius": 0.4},
        [-1.4, 1.4, -1.4, 1.4, -0.4, 0.4],
        lambda x, y, z: (np.hypot(x, y) - 1) ** 2 + z**2 < 0.16,
    ),
    "ellipsoid": (
        {"a": 1.0, "b": 0.7, "c": 0.4},
        [-1, 1, -0.7, 0.7, -0.4, 0.4],
        lambda x, y, z: x**2 + (y / 0.7) ** 2 + (z / 0.4) ** 2 < 1,
    ),
    "half_cylinder": (
        {"radius": 1.0, "height": 0.8},
        [-1, 1, 0, 1, 0, 0.8],
        lambda x, y, z: x**2 + y**2 < 1,
    ),
    "hollow_box": (
        {"a": 1.0, "b": 0.8, "c": 0.6, "thickness": 0.1},
        [0, 1, 0, 0.8, 0, 0.6],
        lambda x, y, z: ~((abs(x - 0.5) < 0.4) & (abs(y - 0.4) < 0.3) & (abs(z - 0.3) < 0.2)),
    ),
    "prism": (
        {"points": TRIANGLE, "height": 0.7},
        [0, 2, 0, 1.5, 0, 0.7],
        lambda x, y, z: (y < 1.5 * x) & (y < 1.5 * (2 - x)),
    ),
}


@pytest.mark.parametrize("shape", sorted(SOLIDS))
def test_new_solids_against_small_cubes(shape: str) -> None:
    params, box, inside = SOLIDS[shape]
    r = solid(shape, **params)
    v, g, i = points_in(box, inside)
    assert r["volume"] == near(v, 0.004)
    assert r["centroid"] == pytest.approx(g.tolist(), abs=0.004)
    assert np.diag(np.array(r["inertia"])) == pytest.approx(1000 * i, rel=0.006)


def test_surfaces_of_the_new_solids() -> None:
    assert solid("ellipsoid", a=2, b=2, c=2)["surface_area"] == near(16 * math.pi)
    flat = math.sqrt(1 - 0.25)
    oblate = 2 * math.pi * (1 + 0.25 / flat * math.atanh(flat))
    assert solid("ellipsoid", a=1, b=1, c=0.5)["surface_area"] == near(oblate, 1e-8)
    assert solid("frustum", radius=1, top_radius=1, height=2)["surface_area"] == near(6 * math.pi)
    side = 2 + 2 * math.hypot(1, 1.5)
    assert solid("prism", points=TRIANGLE, height=0.7)["surface_area"] == near(3 + 0.7 * side)
    bent = call(
        "geom3d_measure",
        operation="solid_properties",
        params={"shape": "prism", "points": [[0, 0], [2, 0], [0, 1]], "height": 1},
    )
    assert not bent["ok"] and "principal axes" in bent["error"]["message"]
