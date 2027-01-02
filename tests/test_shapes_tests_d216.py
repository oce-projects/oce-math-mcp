"""Constructions, sections, fatigue tests, encoders, belts, bearings (D216, D217), each compared with points, integrals or a simulation."""  # noqa: E501

from __future__ import annotations

import json
import math
from itertools import pairwise
from typing import Any

import numpy as np
import pytest
from scipy.integrate import quad

from oce_math_mcp.tools import eng_mechanisms as me
from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v072.json").read_text(encoding="utf-8"))


def mm(x: float) -> list[Any]:
    return [x, "mm"]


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


def rpm(x: float) -> list[Any]:
    return [x, "rpm"]


def MPa(x: float) -> list[Any]:
    return [x, "MPa"]


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples(op: str) -> None:
    for p in EXAMPLES[op]:
        r = full(op, **p)
        assert r["formatted"] and r["formula_used"]
        assert r["result"].get("ok", True) is True, r["formatted"]


def test_polygon_oval_ellipse() -> None:
    for n in (3, 5, 6, 12):
        p = run("construct_points", kind="polygon", sides=n, d_in=mm(30), turned_deg=11)
        pts = np.array(p["points"])
        sides = np.linalg.norm(np.roll(pts, -1, axis=0) - pts, axis=1)
        shoelace = 0.5 * abs(
            sum(
                a[0] * b[1] - a[1] * b[0]
                for a, b in zip(pts, np.roll(pts, -1, axis=0), strict=True)
            )
        )
        assert (
            sides == NEAR(p["side"])
            and shoelace == NEAR(p["area"])
            and np.linalg.norm((pts[0] + pts[1]) / 2) == NEAR(0.015)
            and math.atan2(pts[0][1], pts[0][0]) == NEAR(math.radians(11))
        )
    assert (
        run("construct_points", kind="polygon", sides=6, side=mm(10))["d_out"] == NEAR(0.02)
        and run("construct_points", kind="polygon", sides=6, d_out=mm(20))["side"] == NEAR(0.01)
        and run("construct_points", kind="polygon", sides=5, side=1)["angle_deg"] == NEAR(108)
    )
    o = run("construct_points", kind="oval", a=mm(60), b=mm(35))
    x, y = o["centres_small"][0][0], o["centres_large"][1][1]
    j = np.array(o["joints"][0])
    # ends on the axes, one tangent at the joint: centres and joint on one line
    assert (
        x + o["r_small"] == NEAR(0.06)
        and o["r_large"] - y == NEAR(0.035)
        and np.linalg.norm(j - [x, 0]) == NEAR(o["r_small"])
        and np.linalg.norm(j - [0, -y]) == NEAR(o["r_large"])
    )
    assert (j[0] - x) * (j[1] + y) == NEAR((j[1] - 0) * (j[0] - 0)) and o["centres_large"][0][
        1
    ] == NEAR(-y)
    lean = math.atan2(y, x)
    assert o["perimeter"] == NEAR(4 * (o["r_small"] * lean + o["r_large"] * (math.pi / 2 - lean)))
    e = run("construct_points", kind="ellipse", a=mm(60), b=mm(35), count=8)
    length = (
        4 * quad(lambda t: math.hypot(0.06 * math.sin(t), 0.035 * math.cos(t)), 0, math.pi / 2)[0]
    )
    assert (
        e["perimeter"] == NEAR(length)
        and e["focus"] == NEAR(math.sqrt(0.06**2 - 0.035**2))
        and all((a / 0.06) ** 2 + (b / 0.035) ** 2 == NEAR(1) for a, b in e["points"])
        and e["r_end"] == NEAR(0.035**2 / 0.06)
        and e["area"] == NEAR(math.pi * 0.06 * 0.035)
    )


def test_tangents_spiral_and_the_rest() -> None:
    c1, c2 = np.array([0.01, 0.02]), np.array([0.11, -0.03])
    t = run(
        "construct_points",
        kind="tangents",
        centre=c1.tolist(),
        r=mm(20),
        centre2=c2.tolist(),
        r2=mm(40),
    )
    assert [q["kind"] for q in t["lines"]] == ["outer", "outer", "inner", "inner"]
    for q in t["lines"]:
        a, b = np.array(q["from"]), np.array(q["to"])
        assert (
            np.linalg.norm(a - c1) == NEAR(0.02)
            and np.linalg.norm(b - c2) == NEAR(0.04)
            and (a - c1) @ (b - a) == NEAR(0, abs=1e-12)
            and (b - c2) @ (b - a) == NEAR(0, abs=1e-12)
        )
    near = run(
        "construct_points", kind="tangents", centre=[0, 0], r=mm(20), centre2=[mm(30), 0], r2=mm(40)
    )
    assert len(near["lines"]) == 2
    q = run("construct_points", kind="tangents", centre=[0, 0], r=3, point=[5, 0])
    assert (
        q["length"] == NEAR(4)
        and all(
            np.linalg.norm(np.array(x["to"]) - [5, 0]) == NEAR(4)
            and np.linalg.norm(x["to"]) == NEAR(3)
            for x in q["lines"]
        )
        and q["lines"][0]["to"][1] == NEAR(-q["lines"][1]["to"][1])
    )
    g = run("construct_points", kind="golden", a=1)
    assert (
        g["longer"] == NEAR(0.6180339887)
        and g["longer"] ** 2 == NEAR(g["shorter"])
        and g["next"] == NEAR(1.6180339887)
    )
    s = run("construct_points", kind="spiral", r=mm(10), pitch=mm(2), turns=5, count=5001)
    pts = np.array(s["points"])
    assert s["length"] == NEAR(
        float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum()), rel=1e-5
    ) and s["r_end"] == NEAR(0.02)
    d = run("construct_points", kind="divide", point=[0, 0], point2=[3, 4], parts=10)
    assert d["part"] == NEAR(0.5) and d["points"][3] == NEAR([0.9, 1.2]) and len(d["points"]) == 11
    for p, word in (
        (dict(kind="polygon", sides=6, a=1), "does not count"),
        (dict(kind="polygon", sides=6), "Give one of"),
        (dict(kind="oval", a=1, b=2), "long axis"),
        (dict(kind="tangents", centre=[0, 0], r=3, point=[1, 0]), "inside the circle"),
        (dict(kind="tangents", centre=[0, 0], r=3, centre2=[1, 0], r2=1), "lies in the other"),
        (dict(kind="tangents", centre=[0, 0], r=3, centre2=[1, 0], point=[9, 9]), "Give point"),
        (dict(kind="divide", point=1, point2=[1, 1], parts=2), "is a point"),
    ):
        assert word in bad("construct_points", **p), p


def test_plane_section_points_lie_on_the_solid() -> None:
    k = 50 / 150  # cone 100 wide and 150 high
    for cut, curve in (
        (0, "circle"),
        (30, "ellipse"),
        (math.degrees(math.atan(3)), "parabola"),
        (85, "hyperbola"),
        (90, "hyperbola"),
    ):
        r = run(
            "plane_section",
            solid="cone",
            d=mm(100),
            h=mm(150),
            cut_height=mm(60),
            cut_deg=cut,
            count=40,
        )
        assert r["curve"] == curve, cut
        for s, half in r.get("true_shape", []):
            # from the axis down the plane: back to the space
            a = math.radians(cut)
            z, x = 0.09 + s * math.sin(a), -s * math.cos(a)
            assert math.hypot(x, half) == NEAR(k * z, abs=1e-9)
    e = run("plane_section", solid="cone", d=mm(100), h=mm(150), cut_height=mm(60), cut_deg=30)
    a = math.radians(30)
    low, high = 0.09 / (1 - k * math.tan(a)), 0.09 / (1 + k * math.tan(a))
    ends = [(-k * low, 0.15 - low), (k * high, 0.15 - high)]
    assert (
        e["a"] == NEAR(math.dist(*ends) / 2)
        and e["lowest"] == NEAR(0.15 - low)
        and e["highest"] == NEAR(0.15 - high)
    )
    # the area on the plane, seen from above, is that of an ellipse too: integrate the half widths
    area = (
        2
        * quad(
            lambda s: math.sqrt(max(0.0, (k * (0.09 + s * 0.5)) ** 2 - (s * math.cos(a)) ** 2)),
            -(0.09 - high) / 0.5,
            (low - 0.09) / 0.5,
            limit=300,
        )[0]
    )
    assert e["area"] == NEAR(area, rel=1e-5) and e["area"] == NEAR(math.pi * e["a"] * e["b"])
    par = run(
        "plane_section",
        solid="cone",
        d=mm(100),
        h=mm(150),
        cut_height=mm(60),
        cut_deg=math.degrees(math.atan(3)),
        count=40,
    )
    top = par["true_shape"][0]
    first = -(0.09 / 2) / math.sin(math.atan(3))  # the vertex lies half way to the tip
    assert (
        all(
            half**2 == NEAR(2 * par["parameter"] * (s - first), abs=1e-9)
            for s, half in par["true_shape"]
        )
        and top[1] >= 0
    )
    frustum = run(
        "plane_section", solid="cone", d=mm(100), d_top=mm(50), h=mm(75), cut_height=mm(37.5)
    )
    assert (
        frustum["a"] == NEAR(0.0375)
        and frustum["b"] == NEAR(0.0375)
        and "through an end"
        in str(
            full(
                "plane_section", solid="cone", d=mm(100), h=mm(150), cut_height=mm(10), cut_deg=45
            )["warnings"]
        )
        and "through an end"
        not in str(
            full(
                "plane_section", solid="cone", d=mm(100), h=mm(150), cut_height=mm(60), cut_deg=30
            )["warnings"]
        )
    )
    c = run("plane_section", solid="cylinder", d=mm(100), h=mm(100), cut_height=mm(50), cut_deg=45)
    assert (
        c["a"] == NEAR(0.05 * math.sqrt(2))
        and c["highest"] == NEAR(0.1)
        and c["lowest"] == NEAR(0, abs=1e-12)
        and c["area"] == NEAR(math.pi * 0.0025 * math.sqrt(2))
        and run("plane_section", solid="cylinder", d=1, cut_height=1)["curve"] == "circle"
    )
    s = run("plane_section", solid="sphere", d=mm(100), cut_height=mm(-30))
    assert (
        s["a"] == NEAR(0.04)
        and s["cap_volume"] == NEAR(quad(lambda z: math.pi * (0.0025 - z * z), 0.03, 0.05)[0])
        and s["cap_surface"] == NEAR(2 * math.pi * 0.05 * 0.02)
        and run("plane_section", solid="sphere", d=mm(100), cut_height=mm(60), cut_deg=60)["a"]
        == NEAR(0.04)
    )
    for p, word in (
        (dict(solid="sphere", d=1, cut_height=1), "does not touch"),
        (dict(solid="cylinder", d=1, cut_height=1, cut_deg=90), "rectangle"),
        (dict(solid="cone", d=1, h=1, cut_height=2), "above the tip"),
        (dict(solid="cone", d=1, d_top=1, h=1, cut_height=0.5), "smaller than d"),
        (dict(solid="cone", d=1, h=1, cut_height=0.5, cut_deg=100), "0 to 90"),
    ):
        assert word in bad("plane_section", **p), p


def test_fatigue_line() -> None:
    exact = [[s * 1e6, 1e6 * (300 / s) ** 7] for s in (250, 300, 350, 400, 450)]
    r = run("fatigue_test", points=exact, N=1e6)
    assert (
        r["k"] == NEAR(7)
        and r["stress_mean"] == NEAR(300e6)
        and r["stress_allowed"] == NEAR(300e6, rel=1e-4)
        and r["r2"] == NEAR(1)
    )
    rng = np.random.default_rng(8)
    points = [
        [s * 1e6, float(10 ** (6 - 7 * math.log10(s / 300) + e))]
        for s, e in zip(np.repeat([260, 300, 340, 400], 5), rng.normal(0, 0.15, 20), strict=True)
    ]
    q = run("fatigue_test", points=points, N=1e6, survival=0.9, confidence=0.95)
    from scipy import stats

    fit = stats.linregress([math.log10(s) for s, _ in points], [math.log10(n) for _, n in points])
    assert (
        q["k"] == NEAR(-fit.slope)
        and q["r2"] == NEAR(fit.rvalue**2)
        and q["log_C"] == NEAR(fit.intercept)
    )
    x = np.log10([s for s, _ in points])
    sxx = ((x - x.mean()) ** 2).sum()
    assert (
        q["scatter_log_N"] == NEAR(fit.stderr * math.sqrt(sxx)) and 0.08 < q["scatter_log_N"] < 0.25
    )
    at = math.log10(q["stress_allowed"])
    low = (
        fit.slope * at
        + fit.intercept
        - q["scatter_log_N"]
        * (1.2815515655 + stats.t.ppf(0.95, 18) * math.sqrt(1 / 20 + (at - x.mean()) ** 2 / sxx))
    )
    assert low == NEAR(6, rel=1e-9) and q["stress_allowed"] < q["stress_mean"]
    assert "outside the tests" in str(full("fatigue_test", points=points, N=1e9)["warnings"])
    for p, word in (
        (dict(points=exact[:3]), "at least 4"),
        (dict(points=[[1e6, 10]] * 5), "same stress"),
        (dict(points=[[s, 1 / n * 1e12] for s, n in exact]), "grows with the stress"),
        (dict(points=exact, survival=1), "below 1"),
        (dict(points=exact, staircase=[]), "Give points"),
    ):
        assert word in bad("fatigue_test", **p), p


def test_fatigue_staircase() -> None:
    # many pieces with a known limit: 500 MPa, deviation 20
    rng = np.random.default_rng(3)
    level, rows = 500.0, []
    for strength in rng.normal(500, 20, 400):
        fail = bool(strength < level)
        rows.append([level * 1e6, "fail" if fail else "run"])
        level += -20 if fail else 20
    r = run("fatigue_test", staircase=rows, step=20e6, survival=0.9)
    assert (
        r["mean"] == NEAR(500e6, rel=8e-3)
        and r["deviation"] == NEAR(20e6, rel=0.15)
        and r["allowed"] == NEAR(r["mean"] - 1.2815515655 * r["deviation"])
    )
    # counted by hand: failures at 320, 310, 330 over the lowest 310 with step 10
    hand = [
        [310, "run"],
        [320, "fail"],
        [310, "fail"],
        [300, "run"],
        [310, "run"],
        [320, "run"],
        [330, "fail"],
        [320, "run"],
    ]
    h = run("fatigue_test", staircase=[[s * 1e6, w] for s, w in hand], step=10e6)
    assert (
        h["counted"] == 3
        and h["mean"] == NEAR(310e6 + 10e6 * (3 / 3 - 0.5))
        and h["deviation"] == NEAR(1.62 * 10e6 * ((3 * 5 - 9) / 9 + 0.029))
    )
    other = [[s, "run" if w == "fail" else "fail"] for s, w in [[620 - a, b] for a, b in hand]]
    m = run("fatigue_test", staircase=[[s * 1e6, w] for s, w in other], step=10e6)
    assert m["mean"] == NEAR(620e6 - h["mean"]) and m["deviation"] == NEAR(h["deviation"])
    assert (
        "one step after" in bad("fatigue_test", staircase=[[300e6, "run"]] * 8, step=10e6)
        and "did the same"
        in bad("fatigue_test", staircase=[[300e6 + 10e6 * i, "run"] for i in range(8)], step=10e6)
        and "fewer than 15"
        in str(
            full("fatigue_test", staircase=[[s * 1e6, w] for s, w in hand], step=10e6)["warnings"]
        )
    )


def test_encoder_and_belts() -> None:
    e = run(
        "encoder",
        resolution=[5, "um"],
        lead=mm(10),
        n_max=rpm(3000),
        f_max=[20, "kHz"],
        sample_time=1e-3,
    )
    assert (
        e["pulses_needed"] == 500
        and e["counts"] == 2000
        and e["step"] == NEAR(5e-6)
        and e["signal_frequency"] == NEAR(25000)
        and not e["ok"]
        and e["counts_in_a_sample"] == NEAR(100)
        and e["speed_step_share"] == NEAR(0.01)
    )
    w = run("encoder", pulses=1000, wheel_d=mm(100), gear_ratio=2, channels=1)
    assert (
        w["step"] == NEAR(math.pi * 0.1 / 2000)
        and run("encoder", bits=12)["step_angle"] == NEAR(2 * math.pi / 4096)
        and run("encoder", resolution=1)["pulses_needed"] == 100
    )
    assert "Give lead" in bad("encoder", pulses=1, lead=1, wheel_d=1) and "Give pulses" in bad(
        "encoder", pulses=1, bits=3
    )
    p = dict(P=5000, n1=rpm(1450), d1=mm(160), d2=mm(400), C=1.2)
    f = run("flat_belt", pull_per_width=[10, "N/mm"], E_belt=MPa(500), thickness=mm(2), **p)
    length, wraps, _ = me.belt_path([(0, 0, 0.08, 1), (1.2, 0, 0.2, 1)])
    v = 1450 * math.pi / 30 * 0.08
    assert (
        f["length"] == NEAR(length)
        and math.radians(f["wrap_small_deg"]) == NEAR(min(wraps))
        and f["pull"] == NEAR(6000 / v)
        and f["width"] == NEAR(6000 / v / 1e4)
        and f["pull_tight"] / f["pull_slack"] == NEAR(math.exp(0.3 * min(wraps)))
        and f["pull_tight"] - f["pull_slack"] == NEAR(6000 / v)
    )
    assert (
        f["stretch_share"] == NEAR(f["tension_still"] / (500e6 * 2e-3 * f["width"]))
        and f["flexes_each_second"] == NEAR(2 * v / length)
        and f["shaft_load"] == NEAR((f["pull_tight"] + f["pull_slack"]) * math.cos(math.asin(0.1)))
    )
    x = run("flat_belt", width=mm(50), crossed="yes", mass_per_area=2, **p)
    lean = math.asin(0.28 / 1.2)
    assert (
        x["length"] == NEAR(2 * 1.2 * math.cos(lean) + 0.28 * (math.pi + 2 * lean))
        and x["pull_tight"] - x["pull_slack"] == NEAR(6000 / v)
        and (x["pull_tight"] - 0.1 * v * v) / (x["pull_slack"] - 0.1 * v * v)
        == NEAR(math.exp(0.3 * (math.pi + 2 * lean)))
    )
    assert (
        not run("flat_belt", width=mm(20), pull_per_width=[10, "N/mm"], **p)["ok"]
        and "catalogue" in bad("flat_belt", **p)
        and "larger than the sum" in bad("flat_belt", width=1, **{**p, "C": 0.2})
    )
    s = run(
        "silent_chain",
        P=30e3,
        n1=rpm(3000),
        z1=23,
        z2=46,
        pitch=mm(12.7),
        C=0.4,
        pull_per_width=[60, "N/mm"],
        width=mm(25),
    )
    speed = 23 * 0.0127 * 50
    assert (
        s["v"] == NEAR(speed)
        and s["pull"] == NEAR(36000 / speed)
        and s["width_needed"] == NEAR(36000 / speed / 6e4)
        and not s["ok"]
        and s["links"] % 2 == 0
        and abs(s["C"] - 0.4) < 0.0127
    )
    assert (
        s["links"] == NEAR(2 * s["C"] / 0.0127 + 34.5 + (23 / 2 / math.pi) ** 2 * 0.0127 / s["C"])
        and s["d1"] == NEAR(0.0127 / math.sin(math.pi / 23))
        and "judged with"
        in bad("silent_chain", P=1, n1=rpm(1), z1=23, z2=23, pitch=mm(12.7), C=1, width=1)
        and "wheels touch"
        in bad("silent_chain", P=1, n1=rpm(1), z1=23, z2=23, pitch=mm(12.7), C=mm(50))
    )


# ------------------------------------------------------------------ data of D217


def test_table_of_bearings_is_sound() -> None:
    from oce_math_mcp.tools.eng_standard_parts import more_bearings

    data = more_bearings()
    assert sum(len(t) for t in data["bearings"].values()) == 586 and all(
        u.startswith("http") for u in data["sources"].values()
    )
    for kind, table in data["bearings"].items():
        for name, (d, big, wide, c, c0, grease, oil) in table.items():
            assert 0 < d < big and wide <= 2 * big and 30 < c < 2e7 and 10 < c0 < 5e7, name
            assert grease is None or oil is None or grease <= oil, name
            # the speed by the mean diameter stays within what a bearing of its kind can do
            if oil:
                assert 20e3 < oil * (d + big) / 2 < 1.3e6, (kind, name)
        for d in {v[0] for v in table.values()}:
            same = sorted((v[1], v[3]) for v in table.values() if v[0] == d)
            assert same[-1][1] >= same[0][1], (kind, d)


def test_bearing_sizes_known() -> None:
    for name, size in (
        ("NU210", (50, 90, 20)),
        ("22210", (50, 90, 23)),
        ("1206", (30, 62, 16)),
        ("NA4905", (25, 42, 17)),
        ("HK2020", (20, 26, 20)),
        ("61805", (25, 37, 7)),
        ("RB5013", (50, 80, 13)),
        ("C2210", (50, 90, 23)),
        ("688", (8, 16, 4)),
    ):
        r = run("bearing_size", designation=name)
        assert [r["d"], r["D"], r["width"]] == NEAR([v / 1e3 for v in size]) and r[
            "designation"
        ].startswith(name), name
    n = run("bearing_size", type="cylindrical_roller", d=mm(50), C_needed=100e3)
    assert (
        n["C"] >= 100e3
        and all(v[3] >= 100e3 and v[0] == 50 for v in n["others"].values())
        and [n["D"] * 1e3, *(v[1] for v in n["others"].values())]
        == sorted([n["D"] * 1e3, *(v[1] for v in n["others"].values())])
    )
    assert (
        run("bearing_size", designation="6204")["C"] == 12700
        and "Bores in mm" in bad("bearing_size", type="needle", d=mm(21))
        and "not in the table" in bad("bearing_size", designation="NU999")
    )
    assert run("bearing_size", type="needle", d=mm(20), D_max=mm(40))[
        "D"
    ] <= 0.04 and "No axial load" in str(full("bearing_size", designation="NU210")["warnings"])


def test_clearance_by_class() -> None:
    r = run("bearing_clearance", d=mm(50), D=mm(90), **{"class": "C3"})
    assert [r["working_min"], r["working_max"]] == NEAR([18e-6, 36e-6]) and run(
        "bearing_clearance", d=mm(50), D=mm(90), kind="cylindrical_roller", **{"class": "CN"}
    )["working_max"] > r["working_min"]
    assert (
        "Give class" in bad("bearing_clearance", d=1, D=2, clearance_min=1, **{"class": "C3"})
        and "counts with class"
        in bad("bearing_clearance", d=1, D=2, clearance_min=0, clearance_max=1, kind="ball")
        and "no C5" in bad("bearing_clearance", d=mm(2), D=mm(6), **{"class": "C5"})
        and "no C3" in bad("bearing_clearance", d=3, D=6, **{"class": "C3"})
    )


def test_castings_welds_plastics_and_details() -> None:
    c = run("general_tolerance", kind="casting", size=mm(100), **{"class": "CT8"})
    assert (
        c["plus_minus"] == NEAR(0.8e-3)
        and c["high"] - c["low"] == NEAR(1.6e-3)
        and "DCTG" in str(full("general_tolerance", kind="casting", size=mm(100))["warnings"])
    )
    # each grade is the one before by about 1.4
    grades = [
        run("general_tolerance", kind="casting", size=mm(100), **{"class": f"CT{i}"})["plus_minus"]
        for i in range(4, 13)
    ]
    assert all(1.3 < b / a < 1.5 for a, b in pairwise(grades))
    assert (
        run("general_tolerance", kind="weld_linear", size=1.5, **{"class": "B"})["plus_minus"]
        == NEAR(4e-3)
        and run("general_tolerance", kind="weld_flat", size=1.5)["zone"] == NEAR(4.5e-3)
        and "ISO 13920" in str(full("general_tolerance", kind="weld_flat", size=1.5)["warnings"])
        and "stops before" in bad("general_tolerance", kind="weld_linear", size=9)
    )
    p = run("plastic_cutting", material="POM", d=mm(40), length=mm(100))
    assert (
        p["v_max"] == NEAR(10)
        and p["n"][1] == NEAR(500)
        and p["rake_deg"] == [0, 5]
        and p["time"] == NEAR(0.1 / (0.25e-3 * 375 / (2 * math.pi)))
    )
    slow = run("plastic_cutting", material="PA", process="drilling", d=mm(10), n_max=rpm(3000))
    assert (
        slow["n"][1] == NEAR(100 * math.pi)
        and "amorphous" in str(full("plastic_cutting", material="PC")["warnings"])
        and "amorphous" not in str(full("plastic_cutting", material="POM")["warnings"])
        and "need d" in bad("plastic_cutting", material="POM", length=1)
    )
    assert (
        run("part_size", standard="UCP", size="UCP205")["bore"] == NEAR(0.025)
        and run("part_size", standard="DIN 332", size="4")["cone_B"] == NEAR(0.0125)
        and run("part_size", standard="DIN 509", size="1x0.4")["width"] == NEAR(4e-3)
        and run("part_size", standard="ISO 7388-1", size="SK40")["gauge_d"] == NEAR(0.04445)
    )
    for size in ("SK30", "SK40", "SK50"):
        r = run("part_size", standard="ISO 7388-1", size=size)
        assert 0 < r["gauge_d"] - r["length"] * 7 / 24 < r["gauge_d"]
    hole = run("part_size", standard="ISO 1478", size="ST3.9")
    assert hole["core"] - 1e-4 <= hole["hole_min"] + 1e-4 < hole["hole_max"] < hole["outside"]
    cast = run("material_data", name="EN AC-42100", group="cast aluminium")["rows"]
    assert len(cast) >= 1 and cast[0]["tensile"] >= 200e6
    assert (
        run("chemical_resistance", medium="acetone", material="316")["rows"][0]["ratings"]
        == {"316": "A"}
        and run("chemical_resistance", medium="acetone", material="PEEK")["rows"][0]["ratings"][
            "PEEK"
        ]
        in "AB"
    )


def test_shapes_smaller_results() -> None:
    low = dict(solid="cylinder", d=mm(100), h=mm(100), cut_deg=45)
    assert (
        "through an end" in str(full("plane_section", cut_height=mm(51), **low)["warnings"])
        and "through an end" in str(full("plane_section", cut_height=mm(49), **low)["warnings"])
        and "through an end"
        not in str(full("plane_section", cut_height=mm(50), **{**low, "cut_deg": 44})["warnings"])
    )
    assert run("plane_section", solid="sphere", d=mm(100), cut_height=mm(30))["area"] == NEAR(
        math.pi * 0.0016
    ) and run("construct_points", kind="ellipse", a=2, b=1)["r_side"] == NEAR(4)
    tight = [[300e6, "run"], [310e6, "fail"]] * 4
    t = full("fatigue_test", staircase=tight, step=10e6)
    assert t["result"]["deviation"] == NEAR(5.3e6) and "step is too large" in t["formatted"] + str(
        t["warnings"]
    )
    p = dict(P=5000, n1=rpm(1450), d1=mm(160), d2=mm(400), width=mm(50))
    assert (
        "20 times the width" in str(full("flat_belt", C=0.9, crossed="yes", **p)["warnings"])
        and "20 times the width"
        not in str(full("flat_belt", C=1.1, crossed="yes", **p)["warnings"])
        and run("flat_belt", C=1.1, **p)["crown"] == NEAR(5e-4)
    )
    c = dict(P=30e3, z2=46, pitch=mm(12.7), C=0.4)
    assert (
        "17 teeth" in str(full("silent_chain", n1=rpm(3000), z1=16, **c)["warnings"])
        and "17 teeth" not in str(full("silent_chain", n1=rpm(3000), z1=17, **c)["warnings"])
        and "35 m/s" in str(full("silent_chain", n1=rpm(9000), z1=23, **c)["warnings"])
        and "35 m/s" not in str(full("silent_chain", n1=rpm(3000), z1=23, **c)["warnings"])
    )
    assert run("silent_chain", n1=rpm(3000), z1=23, **c)["ripple"] == NEAR(
        1 - math.cos(math.pi / 23)
    ) and run("encoder", pulses=100, gear_ratio=3, n_max=rpm(60))["signal_frequency"] == NEAR(300)
