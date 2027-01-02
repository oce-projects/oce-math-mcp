"""Technical drawing and tolerances (D211), each compared with a table, a construction or a brute search."""

from __future__ import annotations

import json
import math
import re
from typing import Any

import numpy as np
import pytest

from oce_math_mcp.tools import eng_drawing as dr
from oce_math_mcp.tools.eng_base import OPS
from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v069.json").read_text(encoding="utf-8"))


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


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples(op: str) -> None:
    for p in EXAMPLES[op]:
        r = full(op, **p)
        assert r["formatted"] and r["formula_used"]
        assert r["result"].get("ok", True) is True, r["formatted"]


# ------------------------------------------------------------------ tolerances


@pytest.mark.parametrize(
    ("kind", "grade", "size", "value"),
    [
        ("linear", "m", 30, 0.2), ("linear", "m", 30.1, 0.3), ("linear", "f", 3, 0.05), ("linear", "c", 1500, 3), ("linear", "v", 5, 0.5), ("radius", "f", 5, 0.5), ("radius", "v", 50, 2),  # noqa: E501
        ("rubber_fixed", "M2", 30, 0.35), ("rubber_closure", "M3", 30, 1.0), ("rubber_fixed", "M1", 200, 0.6), ("rubber_closure", "M4", 200, 3), ("die_cast_aluminium", "precision", 76.2, 0.1), ("die_cast_aluminium", "standard", 10, 0.25),  # noqa: E501
    ],
)  # fmt: skip
def test_general_tolerances(kind: str, grade: str, size: float, value: float) -> None:
    r = run("general_tolerance", kind=kind, size=mm(size), **{"class": grade})
    assert (
        r["plus_minus"] == NEAR(value / 1e3)
        and r["high"] - r["low"] == NEAR(2 * value / 1e3)
        and r["high"] + r["low"] == NEAR(2 * size / 1e3)
    )


def test_general_tolerances_of_form_and_angle() -> None:
    assert run("general_tolerance", kind="angle", size=mm(60), **{"class": "c"})[
        "plus_minus"
    ] == NEAR(math.radians(0.5))
    assert run("general_tolerance", kind="angle", size=mm(900))["plus_minus"] == NEAR(
        math.radians(5 / 60)
    )
    assert run("general_tolerance", kind="straightness", size=mm(100), **{"class": "H"})[
        "zone"
    ] == NEAR(1e-4) and run("general_tolerance", kind="perpendicularity", size=mm(101))[
        "zone"
    ] == NEAR(6e-4)
    assert run("general_tolerance", kind="runout", **{"class": "L"})["zone"] == NEAR(5e-4) and run(
        "general_tolerance", kind="symmetry", size=mm(400)
    )["zone"] == NEAR(8e-4)
    for p, word in (
        ({"size": mm(0.4)}, "Below 0.5"),
        ({"size": 5}, "stops before"),
        ({"kind": "perpendicularity", "size": 2}, "no value"),
        ({"size": mm(2), "class": "v"}, "no value"),
        ({"size": mm(2), "class": "H"}, "one of"),
    ):
        assert word in bad("general_tolerance", **p), p


_TABLE = {
    # read on public charts: outside max min, pitch diameter max min
    ("M4", "6g"): (3.978, 3.838, 3.523, 3.433), ("M5", "6g"): (4.976, 4.826, 4.456, 4.361), ("M6", "6g"): (5.974, 5.794, 5.324, 5.212), ("M8", "6g"): (7.972, 7.760, 7.160, 7.042),  # noqa: E501
    ("M10", "6g"): (9.968, 9.732, 8.994, 8.862), ("M12", "6g"): (11.966, 11.701, 10.829, 10.679), ("M16", "6g"): (15.962, 15.682, 14.663, 14.503), ("M20", "6g"): (19.958, 19.623, 18.334, 18.164), ("M3", "6g"): (2.98, 2.874, 2.655, 2.58), ("M48", "6g"): (47.929, 47.399, 44.681, 44.431),  # noqa: E501
}  # fmt: skip


def test_thread_limits_against_the_charts() -> None:
    for (size, grade), want in _TABLE.items():
        r = run("thread_limits", size=size, **{"class": grade})
        got = [r[k] * 1e3 for k in ("outside_max", "outside_min", "mid_max", "mid_min")]
        assert got == NEAR(list(want), abs=6e-4), (size, got)
    n = run("thread_limits", size="M10", **{"class": "6H"})
    assert [n[k] * 1e3 for k in ("mid_min", "mid_max", "inside_min", "inside_max")] == NEAR(
        [9.026, 9.206, 8.376, 8.676], abs=6e-4
    )
    m4 = run("thread_limits", size="M4", **{"class": "6H"})
    assert [m4[k] * 1e3 for k in ("mid_min", "mid_max", "inside_min", "inside_max")] == NEAR(
        [3.545, 3.663, 3.242, 3.422], abs=6e-4
    )


def test_thread_limits_rules() -> None:
    # the formulas, where there is no chart, stay within one step of the charts
    for pitch, (shift, outside, bore) in dr._CHART.items():
        one = 433 * pitch - 190 * pitch**1.22 if pitch <= 0.8 else 230 * pitch**0.7
        assert (
            abs(15 + 11 * pitch - shift) < 2.5
            and outside == NEAR(180 * pitch ** (2 / 3) - 3.15 / math.sqrt(pitch), rel=0.06)
            and bore == NEAR(one, rel=0.06)
        )
    odd = run("thread_limits", size="M12x0.75", **{"class": "6H"})
    assert odd["inside_max"] - odd["inside_min"] == NEAR(190e-6) and odd["mid_max"] - odd[
        "mid_min"
    ] == NEAR(140e-6, abs=1e-7)
    g, h, e = (run("thread_limits", size="M10", **{"class": c}) for c in ("6g", "6h", "6e"))
    assert (
        h["outside_max"] == NEAR(0.010)
        and h["outside_max"] - g["outside_max"] == NEAR(32e-6, abs=1e-6)
        and h["outside_max"] - e["outside_max"] == NEAR(66.5e-6, abs=1e-6)
    )
    four, eight = (run("thread_limits", size="M10", **{"class": c}) for c in ("4h", "8g"))
    assert four["mid_max"] - four["mid_min"] == NEAR(85e-6, abs=1e-7) and eight["mid_max"] - eight[
        "mid_min"
    ] == NEAR(212e-6, abs=1e-7)
    two = run("thread_limits", size="M10", **{"class": "56g"})
    assert (
        two["outside_min"] == g["outside_min"]
        and two["mid_min"] > g["mid_min"]
        and run("thread_limits", size="M10", pitch=mm(1))["pitch"] == NEAR(1e-3)
    )
    assert run("thread_limits", size="M10", **{"class": "6G"})["inside_min"] - run(
        "thread_limits", size="M10", **{"class": "6H"}
    )["inside_min"] == NEAR(32e-6, abs=1e-6)
    assert (
        run("thread_limits", size="M10", measured_mid=mm(8.9))["ok"]
        and not run("thread_limits", size="M10", measured_mid=mm(8.8))["ok"]
    )
    assert g["root_min"] == NEAR(g["mid_min"] - math.sqrt(3) / 4 * 1.5e-3) and g[
        "root_max"
    ] == NEAR(8.376e-3 - 32e-6, abs=1e-6)
    for p, word in (
        ({"size": "10"}, "metric thread"),
        ({"size": "M10", "class": "9z"}, "params.class"),
        ({"size": "M10", "class": "5g"}, "params.class"),
        ({"size": "M10", "class": "3H"}, "params.class"),
        ({"size": "M10x5"}, "does not go"),
        ({"size": "M11.3"}, "coarse pitch"),
        ({"size": "M500"}, "M300"),
    ):
        assert word in bad("thread_limits", **p), p


# ------------------------------------------------------------------ form


def turned(pts: Any, a: float, b: float, shift: tuple[float, float, float]) -> list[list[float]]:
    rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    rz = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]])
    return (np.array(pts) @ (rz @ rx).T + np.array(shift)).tolist()


def test_straightness_and_flatness() -> None:
    bar = [[0, 0], [25, 0.03], [50, 0.01], [75, 0.04], [100, 0.0]]
    brute = min(
        np.ptp(np.array(bar) @ np.array([-math.sin(a), math.cos(a)]))
        for a in np.linspace(-0.002, 0.002, 40001)
    )
    s = run("form_error", kind="straightness", points=bar)
    assert s["zone"] * 1e3 == NEAR(brute, rel=1e-3) and s["least_squares"] >= s["zone"]
    assert run("form_error", kind="straightness", points=[[y, x] for x, y in bar])["zone"] == NEAR(
        s["zone"]
    )
    # a saddle: corners up, down, up, down by h: the zone is 2 h whatever the plane
    saddle = [[0, 0, 0.02], [100, 0, -0.02], [100, 100, 0.02], [0, 100, -0.02], [50, 50, 0]]
    for pts in (saddle, turned(saddle, 0.7, 0.3, (5, 6, 7))):
        r = run("form_error", kind="flatness", points=pts, tolerance=mm(0.05))
        assert r["zone"] == NEAR(4e-5, rel=1e-6) and r["ok"]
    rng = np.random.default_rng(4)
    pts = np.column_stack(
        [rng.uniform(0, 100, 30), rng.uniform(0, 60, 30), rng.normal(0, 0.02, 30)]
    )
    got = run("form_error", kind="flatness", points=pts.tolist())
    brute = min(
        float(np.ptp((pts[:, 2] - a * pts[:, 0] - b * pts[:, 1]) / math.sqrt(1 + a * a + b * b)))
        for a in np.linspace(-1e-3, 1e-3, 201)
        for b in np.linspace(-2e-3, 2e-3, 201)
    )
    assert (
        got["zone"] * 1e3 <= brute * (1 + 1e-9)
        and got["zone"] * 1e3 == NEAR(brute, rel=0.02)
        and got["least_squares"] >= got["zone"]
    )
    assert not run("form_error", kind="flatness", points=pts.tolist(), tolerance=mm(0.01))["ok"]
    assert run("form_error", kind="flatness", points=saddle, unit="um")["zone"] == NEAR(4e-8)


def test_roundness_and_cylindricity() -> None:
    t = np.linspace(0, 2 * math.pi, 36, endpoint=False)
    r = 25 + 0.01 * np.cos(3 * t)
    ring = np.column_stack([r * np.cos(t) + 3, r * np.sin(t) - 7])
    got = run("form_error", kind="roundness", points=ring.tolist())
    assert (
        got["zone"] == NEAR(2e-5, rel=1e-6)
        and got["centre"] == NEAR([3e-3, -7e-3], abs=1e-9)
        and got["diameter"] == NEAR(0.05, rel=1e-6)
    )
    rng = np.random.default_rng(5)
    r = 25 + rng.normal(0, 0.01, 36)
    ring = np.column_stack([r * np.cos(t), r * np.sin(t)])
    got = run("form_error", kind="roundness", points=ring.tolist())
    brute = min(
        float(np.ptp(np.hypot(ring[:, 0] - a, ring[:, 1] - b)))
        for a in np.linspace(-0.02, 0.02, 161)
        for b in np.linspace(-0.02, 0.02, 161)
    )
    assert (
        got["zone"] * 1e3 <= brute * (1 + 1e-9)
        and got["zone"] * 1e3 == NEAR(brute, rel=0.02)
        and got["least_squares"] >= got["zone"]
    )
    # a barrel: 0.03 mm larger in the middle, the zone on the radius is 0.015 mm
    tube = [
        [
            (10 + 0.015 * (1 - abs(z - 20) / 20)) * math.cos(a),
            (10 + 0.015 * (1 - abs(z - 20) / 20)) * math.sin(a),
            z,
        ]
        for z in (0, 10, 20, 30, 40)
        for a in t[::3]
    ]
    for pts in (tube, turned(tube, 1.1, 0.4, (30, -20, 10))):
        c = run("form_error", kind="cylindricity", points=pts)
        assert c["zone"] == NEAR(1.5e-5, rel=1e-4) and c["diameter"] == NEAR(0.02, rel=2e-3)


def test_orientation_and_runout() -> None:
    base = [[0, 0, 0], [100, 0, 0], [100, 100, 0], [0, 100, 0]]
    top = [[10, 10, 20.0], [90, 10, 20.03], [90, 90, 20.01], [10, 90, 20.0]]
    for a, b, s in ((0, 0, (0, 0, 0)), (0.6, 1.0, (4, 5, 6))):
        r = run(
            "form_error",
            kind="parallelism",
            points=turned(top, a, b, s),
            datum_points=turned(base, a, b, s),
            tolerance=mm(0.02),
        )
        assert r["zone"] == NEAR(3e-5, rel=1e-6) and not r["ok"]
        wall = [[0.0, 0, 0], [0.04, 0, 50], [0.0, 80, 0], [0.04, 80, 50], [0.02, 40, 25]]
        w = run(
            "form_error",
            kind="perpendicularity",
            points=turned(wall, a, b, s),
            datum_points=turned(base, a, b, s),
        )
        assert w["zone"] == NEAR(4e-5, rel=1e-5)
        face = [[10, 0, 5], [-10, 0, 5.02], [0, 10, 5.01], [0, -10, 5.01]]
        axis = turned([[0, 0, 0], [0, 0, 30]], a, b, s)
        assert run(
            "form_error", kind="perpendicularity", points=turned(face, a, b, s), datum_axis=axis
        )["zone"] == NEAR(2e-5, rel=1e-6)
        t = np.linspace(0, 2 * math.pi, 24, endpoint=False)
        # off centre by 0.05 at z = 10 and round but larger at z = 20
        shaft = [[10 * math.cos(x) + 0.05, 10 * math.sin(x), 10] for x in t] + [
            [10.2 * math.cos(x), 10.2 * math.sin(x), 20] for x in t
        ]
        one = run("form_error", kind="runout", points=turned(shaft, a, b, s), datum_axis=axis)
        whole = run(
            "form_error", kind="total_runout", points=turned(shaft, a, b, s), datum_axis=axis
        )
        assert (
            one["zone"] == NEAR(1e-4, rel=1e-3)
            and one["sections"] == 2
            and whole["zone"] == NEAR(2.5e-4, rel=1e-3)
        )
    assert "No datum" in str(full("form_error", kind="parallelism", points=top)["warnings"])
    for p, word in (
        (dict(kind="flatness", points=top, datum_points=base), "no datum"),
        (dict(kind="parallelism", points=top, datum_axis=[[0, 0, 0], [0, 0, 1]]), "datum plane"),
        (dict(kind="runout", points=top, datum_axis=[[0, 0, 0], [0, 0, 0]]), "different points"),
        (
            dict(kind="runout", points=top, datum_axis=[[0, 0, 0], [0, 0, 1]], datum_points=base),
            "Give datum_points",
        ),
        (dict(kind="flatness", points=top[:2]), "at least 4"),
        (dict(kind="straightness", points=[[1, 1]] * 4), "same point"),
    ):
        assert word in bad("form_error", **p), p


def test_virtual_condition() -> None:
    v = run(
        "virtual_condition",
        hole_min=mm(10.2),
        hole_max=mm(10.4),
        hole_tolerance=mm(0.1),
        pin_min=mm(9.8),
        pin_max=mm(10),
        pin_tolerance=mm(0.05),
        hole_actual=mm(10.3),
        pin_actual=mm(9.9),
    )
    assert (
        v["hole_virtual"] == NEAR(10.1e-3)
        and v["pin_virtual"] == NEAR(10.05e-3)
        and v["worst_clearance"] == NEAR(5e-5)
        and v["ok"]
        and v["hole_allowed"] == NEAR(2e-4)
        and v["pin_allowed"] == NEAR(1.5e-4)
    )
    f = run(
        "virtual_condition",
        hole_min=mm(10.2),
        hole_max=mm(10.4),
        hole_tolerance=mm(0.1),
        hole_actual=mm(10.3),
        modifier="none",
    )
    assert f["hole_allowed"] == NEAR(1e-4) and "ok" not in f
    assert (
        not run(
            "virtual_condition",
            hole_min=mm(10),
            hole_max=mm(10.1),
            pin_min=mm(9.9),
            pin_max=mm(10.05),
        )["ok"]
        and run(
            "virtual_condition", hole_min=mm(10), hole_max=mm(10.1), pin_min=mm(9.9), pin_max=mm(10)
        )["ok"]
    )
    for p, word in (
        ({}, "Give hole_min"),
        (dict(hole_min=2, hole_max=1), "above"),
        (dict(hole_min=1, hole_max=2, hole_actual=3), "outside its limits"),
    ):
        assert word in bad("virtual_condition", **p), p


def test_fit_choice() -> None:
    s = run("fit_choice", use="sliding", size=mm(30))["fits"]
    assert (
        s[0]["fit"] == "H7/g6"
        and s[0]["clearance_min"] == NEAR(7e-6)
        and s[0]["clearance_max"] == NEAR(41e-6)
    )
    for row in dr._data()["fits"]:
        if row[0]:
            for d in (2, 30, 120, 450):
                a = run("fit_choice", search=row[3], size=mm(d))["fits"]
                i = run("iso_fit", size=d, hole=row[0], shaft=row[1])
                mine = next(x for x in a if x["fit"] == f"{row[0]}/{row[1]}")
                assert mine["clearance_min"] == NEAR(i["smallest_clearance"]) and mine[
                    "clearance_max"
                ] == NEAR(i["largest_clearance"])
    band = run("fit_choice", size=mm(40), clearance_min=mm(0), clearance_max=mm(0.06), count=20)[
        "fits"
    ]
    assert {"H7/g6", "H7/h6"} <= {f["fit"] for f in band} and all(
        f["clearance_min"] >= -1e-12 and f["clearance_max"] <= 6.0001e-5 for f in band
    )
    wide = [f["clearance_max"] - f["clearance_min"] for f in band]
    assert (
        wide == sorted(wide, reverse=True)
        and "clearance_min" not in run("fit_choice", use="bearing_inner", size=mm(40))["fits"][0]
    )
    for p, word in (
        ({}, "Give use"),
        ({"clearance_min": 1}, "size is needed"),
        ({"search": "banana"}, "No usual fit"),
        ({"use": "press", "size": 3}, "500 mm"),
    ):
        assert word in bad("fit_choice", **p), p


# ------------------------------------------------------------------ sheet, symbols, signs


def test_drawing_sheet() -> None:
    p = dict(length=mm(300), width=mm(120), height=mm(80))
    r = run("drawing_sheet", smallest=mm(2), **p)
    dims = {
        "A4": (297, 210),
        "A3": (420, 297),
        "A2": (594, 420),
        "A1": (841, 594),
        "A0": (1189, 841),
    }

    def holds(sheet: str, k: float) -> bool:
        return 420 * k + 90 <= dims[sheet][0] - 30 and 200 * k + 90 <= dims[sheet][1] - 75

    def value(text: str) -> float:
        a, b = text.split(":")
        return float(a) / float(b)

    assert (
        r["sheet"] == "A2"
        and r["scale"] == "1:1"
        and not holds("A3", 1)
        and r["sheet_size"] == NEAR([0.594, 0.42])
        and r["line_wide"] == NEAR(5e-4)
    )
    steps = [50, 20, 10, 5, 2, 1, 0.5, 0.2, 0.1, 0.05, 0.02]
    for sheet, text in [(r["sheet"], r["scale"]), *r["others"].items()]:
        k = value(text)
        assert holds(sheet, k) and not holds(sheet, steps[steps.index(k) - 1]), sheet
    assert (
        r["smallest_drawn"] == NEAR(2e-3)
        and "detail view at 5:1" in full("drawing_sheet", smallest=mm(1), **p)["formatted"]
        and "detail view" not in full("drawing_sheet", smallest=mm(3), **p)["formatted"]
    )
    small = run("drawing_sheet", sheet="A4", **p)
    assert (
        small["sheet"] == "A4"
        and small["scale"] == "1:5"
        and small["line_wide"] == NEAR(5e-4)
        and small["text_height"] == NEAR(3.5e-3)
    )
    assert run("drawing_sheet", scale="1:2", **p)[
        "scale"
    ] == "1:2" and "not a scale of the series" in str(
        full("drawing_sheet", scale="1:3", **p)["warnings"]
    )
    assert (
        run("drawing_sheet", views=1, length=mm(50), width=mm(900), height=mm(30))["scale"] == "2:1"
    )
    for q, word in (
        ({"views": 5}, "1, 2 or 3"),
        ({"sheet": "B7"}, "one of"),
        ({"scale": "half"}, "written"),
        ({"scale": "50:1", "sheet": "A4"}, "does not fit"),
    ):
        assert word in bad("drawing_sheet", **{**p, **q}), q


def test_drawing_symbols_and_rules() -> None:
    data = dr._data()["symbols"]
    assert {g: run("drawing_symbols", group=g)["found"] for g in data} == {
        g: len(v) for g, v in data.items()
    } and sum(len(v) for v in data.values()) > 110
    assert (
        run("drawing_symbols", search="flatness")["symbols"][0]["drawn"] == "a parallelogram"
        and "throat" in full("drawing_symbols", group="welds", search="fillet")["formatted"]
    )
    assert (
        "give search" in str(full("drawing_symbols", search="a")["warnings"])
        and "Give group" in bad("drawing_symbols")
        and "No symbol" in bad("drawing_symbols", search="banana")
    )
    rules = json.loads(
        (ROOT / "src/oce_math_mcp/data/design_rules.json").read_text(encoding="utf-8")
    )["rules"]
    for r in rules:
        assert all(o in OPS for o in re.sub(r" \([^)]*\)", "", r[4]).split(", ") if o), r[4]
    for topic in ("drawing", "tolerances", "casting", "stainless"):
        assert run("design_rules", topics=[topic])


def test_safety_sign() -> None:
    w = run("safety_sign", kind="warning", distance=20)
    assert (
        w["area_least"] == NEAR(0.2)
        and math.sqrt(3) / 4 * w["side"] ** 2 == NEAR(0.2)
        and w["height_by_factor"] == NEAR(0.2)
    )
    c = run("safety_sign", kind="mandatory", distance=10, area=0.04, factor=50)
    assert (
        math.pi / 4 * c["side"] ** 2 == NEAR(0.05)
        and not c["ok"]
        and c["distance_seen"] == NEAR(math.sqrt(80))
        and c["height_by_factor"] == NEAR(0.2)
    )
    assert (
        run("safety_sign", kind="fire", distance=10)["side"] == NEAR(math.sqrt(0.05))
        and run("safety_sign", kind="prohibition", distance=10, area=0.05)["ok"]
    )
    assert "50 m" in str(full("safety_sign", distance=60)["warnings"]) and "50 m" not in str(
        full("safety_sign", distance=50)["warnings"]
    )


# ------------------------------------------------------------------ developments and views


def test_cut_cylinder_and_elbow() -> None:
    c = run(
        "sheet_development",
        shape="cut_cylinder",
        D=mm(201),
        t=mm(1),
        h=mm(50),
        angle_deg=30,
        count=48,
    )
    x, y = np.array(c["profile"]).T
    assert (
        c["length"] == NEAR(0.2 * math.pi)
        and y.min() == NEAR(0.05)
        and y.max() == NEAR(0.05 + 0.2 * math.tan(math.pi / 6))
        and c["area"] == NEAR(0.2 * math.pi * (y.min() + y.max()) / 2)
    )
    # rolled up, the edge lies on a plane
    edge = np.column_stack([0.1 * np.cos(x / 0.1), 0.1 * np.sin(x / 0.1), y])
    assert np.ptp(edge[:, 2] + edge[:, 0] * math.tan(math.pi / 6)) < 1e-12 and c[
        "mass_steel"
    ] == NEAR(c["area"] * 7.85)
    e = run(
        "sheet_development", shape="elbow", D=mm(300), R=mm(450), angle_deg=90, pieces=5, count=24
    )
    y = np.array(e["profile"])[:, 1]
    assert (
        e["mitre_deg"] == NEAR(11.25)
        and y.min() == NEAR(0.3 * math.tan(math.radians(11.25)))
        and y.max() == NEAR(0.6 * math.tan(math.radians(11.25)))
        and e["axis_of_an_end"] == NEAR(0.45 * math.tan(math.radians(11.25)))
    )
    # with many pieces the surface is that of a torus: angle R pi D
    many = run("sheet_development", shape="elbow", D=mm(300), R=mm(450), angle_deg=90, pieces=60)
    assert many["area"] == NEAR(math.pi / 2 * 0.45 * math.pi * 0.3, rel=1e-3)


def test_cone_development() -> None:
    c = run("sheet_development", shape="cone", D=mm(400), d=mm(200), h=mm(250))
    a, r, q = math.radians(c["sector_deg"]), c["radius_outer"], c["radius_inner"]
    assert (
        a * r == NEAR(0.4 * math.pi)
        and a * q == NEAR(0.2 * math.pi)
        and r - q == NEAR(math.hypot(0.25, 0.1))
        and a / 2 * (r * r - q * q) == NEAR(c["area"])
    )
    assert c["chord"] == NEAR(2 * r * math.sin(a / 2))
    full_cone = run("sheet_development", shape="cone", D=0.6, h=0.4)
    assert (
        full_cone["radius_inner"] == NEAR(0)
        and full_cone["sector_deg"] == NEAR(216)
        and full_cone["area"] == NEAR(math.pi * 0.3 * 0.5)
    )


def test_square_to_round() -> None:
    space, flat = dr.transition(0.4, 0.3, 0.25, 0.3, 6)
    for s, f in zip(space, flat, strict=True):
        for i, j in ((0, 1), (1, 2), (2, 0)):
            assert np.linalg.norm(s[i] - s[j]) == NEAR(np.linalg.norm(f[i] - f[j]))
    # next triangles share an edge and lie on its two sides
    for k in range(1, len(flat)):
        shared = [v for v in flat[k] if any(np.allclose(v, u) for u in flat[k - 1])]
        assert len(shared) == 2, k
        here = next(v for v in flat[k] if not any(np.allclose(v, u) for u in shared))
        before = next(v for v in flat[k - 1] if not any(np.allclose(v, u) for u in shared))
        e = shared[1] - shared[0]
        side = [e[0] * (v - shared[0])[1] - e[1] * (v - shared[0])[0] for v in (here, before)]
        assert side[0] * side[1] < 0, k
    r = run(
        "sheet_development",
        shape="square_to_round",
        a=mm(400),
        b=mm(300),
        d=mm(250),
        h=mm(300),
        count=24,
    )
    assert r["area"] == NEAR(
        sum(
            abs((f[1] - f[0])[0] * (f[2] - f[0])[1] - (f[1] - f[0])[1] * (f[2] - f[0])[0]) / 2
            for f in flat
        )
    ) and np.array(r["triangles"]) == NEAR(flat)
    assert (
        r["rays_from_corner"][0] == NEAR(math.sqrt(0.2**2 + (0.15 - 0.125) ** 2 + 0.3**2))
        and r["rays_from_corner"][-1] == NEAR(math.sqrt((0.2 - 0.125) ** 2 + 0.15**2 + 0.3**2))
        and len(r["rays_from_corner"]) == 7
    )
    # a tall one with a square as wide as the circle is close to a tube
    tall = run("sheet_development", shape="square_to_round", a=0.2, d=0.2, h=50, count=96)
    assert (math.pi * 0.2 * 50) < tall["area"] < 0.8 * 50 and np.ptp(
        flat.reshape(-1, 2), axis=0
    ) == NEAR(r["box"])


@pytest.mark.parametrize(("angle", "off"), [(90, 0.0), (45, 0.0), (60, 0.03)])
def test_tee_lies_on_both_tubes(angle: float, off: float) -> None:
    r = run(
        "sheet_development", shape="tee", D=0.2, d=0.1, h=0.4, angle_deg=angle, offset=off, count=36
    )
    b = math.radians(angle)
    for (s, high), (x, arc) in zip(r["profile"], r["hole"], strict=True):
        t = s / 0.05
        along = 0.4 - high
        spot = (
            along * np.array([math.cos(b), 0, math.sin(b)])
            + 0.05 * math.cos(t) * np.array([-math.sin(b), 0, math.cos(b)])
            + np.array([0, 0.05 * math.sin(t) + off, 0])
        )
        assert (
            math.hypot(spot[1], spot[2]) == NEAR(0.1)
            and spot[0] == NEAR(x, abs=1e-12)
            and 0.1 * math.asin(spot[1] / 0.1) == NEAR(arc, abs=1e-12)
        )
    hole = np.array(r["hole"])
    assert r["hole_size"] == NEAR(np.ptp(hole, axis=0)) and r["length"] == NEAR(0.1 * math.pi)


def test_development_refusals() -> None:
    for p, word in (
        (dict(shape="cone", D=1, d=1, h=1), "large end"), (dict(shape="cone", D=1, R=1, h=1), "does not count"), (dict(shape="elbow", D=1, R=0.4, angle_deg=90), "above half"), (dict(shape="cut_cylinder", D=1, h=1, angle_deg=88), "below 85"),  # noqa: E501
        (dict(shape="tee", D=1, d=2, h=3), "stays inside"), (dict(shape="tee", D=1, d=0.5, h=0.4), "longer than"), (dict(shape="tee", D=1, d=0.5, h=4, angle_deg=10), "20 to 90"), (dict(shape="cone", D=0.001, t=0.002, h=1), "outside diameter"),  # noqa: E501
    ):  # fmt: skip
        assert word in bad("sheet_development", **p), p


def test_projection_views() -> None:
    cube = [[0, 0, 0], [100, 0, 0], [0, 100, 0], [0, 0, 100]]
    i = run("projection_views", points=cube)
    assert (
        i["axis_scale"] == NEAR([math.sqrt(2 / 3)] * 3)
        and i["axis_angle_deg"] == NEAR([-30, 30, 90])
        and i["points"][1]
        == NEAR([0.1 * math.sqrt(2 / 3) * math.cos(math.pi / 6), -0.1 * math.sqrt(2 / 3) / 2])
    )
    assert run("projection_views", points=cube, full_scale="yes")["axis_scale"] == NEAR([1, 1, 1])
    d = run("projection_views", points=cube, view="dimetric", full_scale="yes")
    assert sorted(d["axis_scale"]) == NEAR([0.5, 1, 1]) and d["axis_scale"][1] == NEAR(0.5)
    assert (
        run("projection_views", points=cube, view="cabinet")["axis_scale"] == NEAR([1, 0.5, 1])
        and run("projection_views", points=cube, view="cavalier")["axis_scale"] == NEAR([1, 1, 1])
        and run("projection_views", points=cube, view="cavalier")["axis_angle_deg"][1] == NEAR(45)
    )
    seen = {
        "front": [1, 3],
        "top": [1, 2],
        "left": [-2, 3],
        "right": [2, 3],
        "back": [-1, 3],
        "bottom": [1, -2],
    }
    for view, (a, b) in seen.items():
        got = run("projection_views", points=[[1, 2, 3]], view=view)["points"][0]
        assert got == NEAR([a / 1e3, b / 1e3]), view
    line = run("projection_views", points=[[0, 0, 0], [30, 40, 120]], view="front")
    assert (
        line["true_lengths"] == NEAR([0.13])
        and line["drawn_lengths"] == NEAR([math.hypot(0.03, 0.12)])
        and line["axis_angle_deg"][1] is None
    )
    for view in ("isometric", "dimetric"):
        m = dr.view_matrix(view)
        assert m @ m.T == NEAR(np.eye(2), abs=1e-12)


def test_roughness_process() -> None:
    r = run("roughness_process", Ra=[1.6, "um"])
    assert (
        r["grade"] == "N7"
        and r["Ra_microinch"] == NEAR(63, rel=1e-3)
        and any("turning" in p for p in r["processes"])
        and any("sand" in p for p in r["too_rough"])
    )
    for g, ra in enumerate((0.025, 0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2, 6.3, 12.5, 25, 50), 1):
        assert (
            run("roughness_process", grade=f"N{g}")["Ra"] == NEAR(ra * 1e-6)
            and run("roughness_process", Ra=[ra * 1.1, "um"])["grade"] == f"N{g}"
        )
    assert (
        run("roughness_process", process="grinding")["Ra_min"] == NEAR(1e-7)
        and run("roughness_process", grade=7)["grade"] == "N7"
    )
    for p, word in (
        ({"process": "magic"}, "one of"),
        ({"process": "turning", "grade": 3}, "Give process"),
        ({"Ra": [1, "um"], "grade": 3}, "Ra or grade"),
        ({"grade": "N15"}, "N12"),
        ({"Ra": 1.6}, "is a roughness"),
    ):
        assert word in bad("roughness_process", **p), p


# ------------------------------------------------------------------ smaller results


def test_tolerances_smaller_results() -> None:
    assert "from 29.8 to 30.2 mm" in full("general_tolerance", size=mm(30))["formatted"]
    f = run("thread_limits", size="M10", **{"class": "6f"})
    assert f["outside_max"] == NEAR(0.010 - 46.5e-6, abs=1e-6)
    wide = run("thread_limits", size="M60x1.1", **{"class": "7G"})
    shift = round(15 + 11 * 1.1) / 1e6
    basic = 0.060 - 0.75 * math.sqrt(3) / 2 * 1.1e-3
    assert wide["outside_min"] == NEAR(0.060 + shift, abs=6e-7) and wide["mid_min"] == NEAR(basic + shift, abs=6e-7) and wide["inside_min"] == NEAR(0.060 - 1.25 * math.sqrt(3) / 2 * 1.1e-3 + shift, abs=6e-7)  # fmt: skip  # noqa: E501
    assert wide["mid_max"] - wide["mid_min"] == NEAR(1.32 * 1.25 * 90 * 1.1**0.4 * (45 * 90) ** 0.05 * 1e-6, rel=0.04) and wide["inside_max"] - wide["inside_min"] == NEAR(1.25 * 230 * 1.1**0.7 * 1e-6, rel=0.04)  # fmt: skip  # noqa: E501
    edge = run("thread_limits", size="M10")
    assert run("thread_limits", size="M10", measured_mid=edge["mid_min"])["ok"] and run("thread_limits", size="M10", measured_mid=edge["mid_max"])["ok"]  # fmt: skip  # noqa: E501


def test_form_smaller_results() -> None:
    bar = np.array([[0, 0], [25, 0.03], [50, 0.01], [75, 0.04], [100, 0.0]])
    c = bar - bar.mean(axis=0)
    a = 0.5 * math.atan2(2 * (c[:, 0] @ c[:, 1]), c[:, 0] @ c[:, 0] - c[:, 1] @ c[:, 1])
    assert run("form_error", kind="straightness", points=bar.tolist())["least_squares"] * 1e3 == NEAR(float(np.ptp(c @ [-math.sin(a), math.cos(a)])))  # fmt: skip  # noqa: E501
    plate = [
        [0, 0, 0.0],
        [100, 0, 0.01],
        [100, 60, 0.05],
        [0, 60, 0.02],
        [40, 30, -0.02],
        [70, 10, 0.03],
    ]
    far = [[x + 500, y - 300, z + 90] for x, y, z in plate]
    one, two = (run("form_error", kind="flatness", points=q) for q in (plate, far))
    assert one["zone"] == NEAR(two["zone"], rel=1e-6) and one["least_squares"] == NEAR(
        two["least_squares"], rel=1e-6
    )
    arr = np.array(plate)
    fit = np.linalg.lstsq(np.column_stack([arr[:, :2], np.ones(6)]), arr[:, 2], rcond=None)[0]
    assert one["least_squares"] * 1e3 == NEAR(
        float(np.ptp(arr[:, 2] - arr[:, :2] @ fit[:2])), rel=1e-4
    )
    # a few points far from a full circle still give the best ring, whatever the place
    ring = [
        [30 * math.cos(x) + 0.02 * math.sin(5 * x), 30 * math.sin(x)]
        for x in (0, 0.9, 1.8, 2.9, 3.7, 4.4, 5.5)
    ]
    here, there = (
        run("form_error", kind="roundness", points=[[x + s, y - s] for x, y in ring])
        for s in (0, 400)
    )
    assert here["zone"] == NEAR(there["zone"], rel=1e-5) and here["least_squares"] == NEAR(there["least_squares"], rel=1e-5) and here["least_squares"] >= here["zone"]  # fmt: skip  # noqa: E501
    exact = run(
        "form_error",
        kind="parallelism",
        points=[[0, 0, 0], [1, 0, 0.02], [0, 1, 0]],
        tolerance=mm(0.02),
    )
    assert exact["ok"]
    low, high = (
        run("virtual_condition", hole_min=mm(10), hole_max=mm(10.1), hole_actual=mm(v))
        for v in (10, 10.1)
    )
    assert low["hole_allowed"] == NEAR(0, abs=1e-12) and high["hole_allowed"] == NEAR(1e-4)


def test_sheet_smaller_results() -> None:
    # the frame: 30 mm less on the long side, 75 on the short one, gaps of 30 mm between and round the views
    just = dict(
        length=mm(420 - 30 - 60), width=mm(10), height=mm(297 - 75 - 60), views=1, sheet="A3"
    )
    assert run("drawing_sheet", **just)["scale"] == "1:1" and run("drawing_sheet", **{**just, "length": mm(331)})["scale"] == "1:2" and run("drawing_sheet", **{**just, "height": mm(163)})["scale"] == "1:2"  # fmt: skip  # noqa: E501
    assert run("drawing_sheet", gap=mm(10), **{**just, "length": mm(370)})["scale"] == "1:1" and run("drawing_sheet", views=2, sheet="A3", length=mm(330), width=mm(100), height=mm(32))["scale"] == "1:1"  # fmt: skip  # noqa: E501
    assert (
        run("drawing_sheet", views=2, sheet="A3", length=mm(330), width=mm(100), height=mm(33))[
            "scale"
        ]
        == "1:2"
    )
    text = full(
        "drawing_sheet", length=mm(20), width=mm(10), height=mm(10), sheet="A4", smallest=mm(0.1)
    )["formatted"]
    assert "scale 2:1" in text and "lines of 0.5 and 0.25 mm, text 3.5 mm" in text and "detail view at 50:1" in text and "A3 at" not in text  # fmt: skip  # noqa: E501
    others = run("drawing_sheet", length=mm(20), width=mm(10), height=mm(10))
    assert others["sheet"] == "A4" and others["others"]["A3"] == "5:1" and "not a scale" not in str(full("drawing_sheet", length=mm(20), width=mm(10), height=mm(10), scale="2:1")["warnings"])  # fmt: skip  # noqa: E501
    assert "clearance 7 to 41 um" in full("fit_choice", use="sliding", size=mm(30))["formatted"] and "2 ends are half of the 3" in full("sheet_development", shape="elbow", D=mm(300), R=mm(450), angle_deg=90, pieces=5)["formatted"]  # fmt: skip  # noqa: E501
    edge = run("fit_choice", size=mm(30), clearance_min=mm(0.007), clearance_max=mm(0.041))["fits"]
    assert edge[0]["fit"] == "H7/g6"
    t = run("sheet_development", shape="tee", D=mm(100), d=mm(100), h=mm(200), count=180)
    # two equal tubes at right angles: mean height = h - 2 R / pi
    assert t["area"] == NEAR(0.1 * math.pi * (0.2 - 0.1 / math.pi), rel=1e-4) and run("sheet_development", shape="tee", D=mm(100), d=mm(50), h=mm(300), angle_deg=20)  # fmt: skip  # noqa: E501
    g = run("roughness_process", process="forging")
    assert g["Ra_max"] == NEAR(12.5e-6) and any("forging" in x for x in run("roughness_process", Ra=[12.5, "um"])["processes"]) and any(x == "forging" for x in run("roughness_process", Ra=[3.2, "um"])["processes"])  # fmt: skip  # noqa: E501
