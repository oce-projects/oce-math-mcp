"""Belts chosen from the ratings of the makers (D201), chains and bushes in part_size."""

from __future__ import annotations

import json
import math
from itertools import pairwise
from typing import Any

import numpy as np
import pytest

from oce_math_mcp.tools.eng_belts import belts
from oce_math_mcp.tools.eng_fasteners import standards
from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v061.json").read_text(encoding="utf-8"))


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
        assert full(op, **p)["formatted"]


def test_tables_make_sense() -> None:
    for name, t in belts()["timing"].items():
        if t["kind"] == "tooth":
            assert all(a >= b for a, b in pairwise(t["force"])), name  # less force when faster
            continue
        for row in t["table"]:
            torque = [
                v if t["kind"] == "torque" else v * 1e3 / (n * math.pi / 30)
                for v, n in zip(row, t["rpm"], strict=True)
                if v is not None and n >= 200
            ]
            assert all(b <= a * 1.06 for a, b in pairwise(torque)), name
        assert list(t["widths"].values()) == sorted(t["widths"].values()) and len(t["z"]) >= 10
    for name, t in belts()["v"].items():
        k = t["rpm"].index(1000)
        col = [row[k] for row in t["P"]]
        assert col == sorted(col), name  # larger pulley, more power
        cl = [x[1] for x in t["CL"]]
        assert min(cl) > 0.5 and max(cl) < 1.4 and cl[0] < 1 < cl[-1], name


def test_two_makers_rate_the_same_belts() -> None:
    """Steel cord T5 and AT5 at rest: Conti by tooth and centimetre, Gates by 12 teeth in mesh, 250 N for T5 of 10 mm."""
    t = belts()["timing"]["T5"]
    assert t["force"][0] * 12 == NEAR(250, rel=0.2)
    # 40 teeth of HTD 5M at 1000 rpm, 9 mm: Gates rates 5.2 N m; Fenner 0.53 kW on the same size
    gates = run(
        "timing_belt_select",
        profile="HTD 5M",
        T1=1,
        n1=rpm(1000),
        z1=40,
        z2=40,
        width=mm(9),
        center=mm(250),
    )
    assert gates["length"] >= 0.6
    factor = gates["T_rated"] / 5.0
    assert 0.95 < factor < 1.35


def test_timing_belt_by_hand() -> None:
    r = run(
        "timing_belt_select",
        profile="GT3 2M",
        T1=0.25,
        n1=rpm(300),
        z1=30,
        z2=30,
        center=mm(100),
        width=mm(6),
    )
    t = belts()["timing"]["GT3 2M"]
    factor = next(f for f, start in reversed(t["length_factor"]) if r["length"] * 1e3 >= start)
    assert r["T_rated"] == NEAR(1.39 * factor)  # 1.39 N m in the catalogue for 30 teeth at 300 rpm
    assert r["teeth_in_mesh"] == NEAR(15) and r["belt_teeth"] in t["lengths"]
    assert r["center"] == NEAR((r["length"] - math.pi * r["pitch_d1"]) / 2)
    assert r["pitch_d1"] - r["outside_d1"] == NEAR(0.51e-3) and r["pull"] == NEAR(
        0.5 / r["pitch_d1"]
    )
    assert r["pitch_d1"] * 1e3 == NEAR(19.1, abs=0.01)


def belt_around(d1: float, d2: float, c: float) -> float:
    """Length of the convex hull of two circles drawn with points."""
    a = np.linspace(0, 2 * math.pi, 200001)
    left = np.cos(a) * d1 / 2 + 1j * np.sin(a) * d1 / 2
    right = c + np.cos(a) * d2 / 2 + 1j * np.sin(a) * d2 / 2
    support = np.maximum((left[None].real * 0).ravel(), 0)
    del support
    # Cauchy: the length is the mean width times pi, and the width is the sum of two support functions
    h = np.maximum(d1 / 2, c * np.cos(a) + d2 / 2)
    assert abs(left[0]) > 0 and abs(right[0]) > 0
    return float(np.trapezoid(h, a))


@pytest.mark.parametrize(("z1", "z2", "c"), [(16, 80, 80), (24, 48, 120)])
def test_length_and_centre(z1: int, z2: int, c: float) -> None:
    r = run("timing_belt_select", profile="GT2", T1=0.1, n1=rpm(300), z1=z1, z2=z2, center=mm(c))
    assert belt_around(r["pitch_d1"], r["pitch_d2"], r["center"]) == NEAR(r["length"], rel=1e-6)
    wrap = math.pi - 2 * math.asin((r["pitch_d2"] - r["pitch_d1"]) / 2 / r["center"])
    assert r["teeth_in_mesh"] == NEAR(z1 * wrap / 2 / math.pi) and r["ratio"] == NEAR(z2 / z1)


def test_few_teeth_in_mesh_and_polyurethane() -> None:
    tight = run(
        "timing_belt_select",
        profile="GT2",
        T1=0.1,
        n1=rpm(300),
        z1=14,
        z2=100,
        center=mm(60),
        width=mm(6),
    )
    assert tight["teeth_in_mesh"] < 6 and tight["ok"] is False
    far = run(
        "timing_belt_select",
        profile="GT2",
        T1=0.1,
        n1=rpm(300),
        z1=14,
        z2=100,
        center=mm(200),
        width=mm(6),
    )
    assert far["T_rated"] > tight["T_rated"]
    t5 = belts()["timing"]["T5"]
    force = t5["force"][t5["rpm"].index(2000)]
    r = run(
        "timing_belt_select",
        profile="T5",
        T1=1,
        n1=rpm(2000),
        z1=40,
        z2=40,
        width=mm(10),
        center=mm(200),
    )
    assert r["T_rated"] == NEAR(
        min(force * 12, 330 / 1.5) * r["pitch_d1"] / 2
    )  # 20 teeth in mesh count as 12
    assert "outside_d1" not in r
    small = full(
        "timing_belt_select", profile="T5", T1=0.1, n1=rpm(600), z1=12, z2=12, back_idler="yes"
    )
    assert small["result"]["ok"] is False and any("cracks" in w for w in small["warnings"])
    assert run("timing_belt_select", profile="T5", T1=0.1, n1=rpm(600), z1=12, z2=12)["ok"] is True


def test_v_belt_by_hand() -> None:
    r = run(
        "v_belt_select",
        profile="SPA",
        P=[5.5, "kW"],
        n1=rpm(1450),
        d1=mm(100),
        d2=mm(200),
        length=mm(1000),
        service=1.2,
    )
    t = belts()["v"]["SPA"]
    row, k = t["P"][t["d"].index(100)], t["rpm"].index(1450)
    c = r["center"]
    arc = 180 - 2 * math.degrees(math.asin(0.05 / c))
    curve = sorted(belts()["arc"])
    grip = float(np.interp(arc, [x[0] for x in curve], [x[1] for x in curve]))
    c_l = dict(map(tuple, t["CL"]))[1000]
    assert r["arc_deg"] == NEAR(arc) and belt_around(0.1, 0.2, c) == NEAR(1.0, rel=1e-6)
    assert r["power_each"] == NEAR(
        (row[k] + t["add"][k][8]) * grip * c_l * 1e3
    )  # ratio 2: from 1.95 to 3.38
    assert r["belts"] == math.ceil(5500 * 1.2 / r["power_each"]) and r["safety"] == NEAR(
        r["belts"] * r["power_each"] / 5500
    )
    v = 1450 * math.pi / 30 * 0.05
    t0 = 500 * (2.5 - grip) / grip * 5.5 * 1.2 / (r["belts"] * v)
    assert r["static_tension"] == NEAR(t0) and r["shaft_force"] == NEAR(
        2 * r["belts"] * t0 * math.sin(math.radians(arc / 2))
    )


def test_grooves_to_draw_the_pulley() -> None:
    r = run(
        "v_belt_select", profile="A", P=[1.5, "kW"], n1=rpm(1400), d1=mm(90), d2=mm(180), belts=3
    )
    g, big = r["groove_small"], r["groove_large"]
    assert (g["angle_deg"], big["angle_deg"]) == (34, 38)
    # the width at the rim follows from the datum width and the angle
    for x in (g, big):
        assert x["width_at_rim"] == NEAR(
            x["width_at_datum"] + 2 * x["above_datum"] * math.tan(math.radians(x["angle_deg"] / 2)),
            rel=5e-3,
        )
    assert g["outside_d"] == NEAR(0.0955) and g["pulley_width"] == NEAR(2 * 0.015 + 2 * 0.010)
    assert (
        run("v_belt_select", profile="SPZ", P=[300, "kW"], n1=rpm(1400), d1=mm(90), d2=mm(180))[
            "ok"
        ]
        is False
    )


def test_refusals() -> None:
    p: dict[str, Any] = {"T1": 1, "n1": rpm(600), "z1": 20}
    assert "one of" in bad("timing_belt_select", profile="ZZ", **p) and "rated in" in bad(
        "timing_belt_select", profile="T5", **p, width=mm(7)
    )
    assert "P or T1" in bad("timing_belt_select", profile="T5", n1=rpm(600), z1=20)
    assert "z2 or ratio" in bad("timing_belt_select", profile="T5", **p, z2=40, ratio=2)
    assert "touch" in bad(
        "timing_belt_select", profile="T5", **p, center=mm(5)
    ) and "small pulley" in bad("timing_belt_select", profile="T5", **p, z2=10)
    assert "goes from" in bad("timing_belt_select", profile="GT2", T1=1, n1=rpm(300), z1=9)
    assert "back_idler" in bad("timing_belt_select", profile="GT2", **p, back_idler="yes")
    v: dict[str, Any] = {"profile": "SPA", "P": [5, "kW"], "n1": rpm(1450)}
    assert "d2 or ratio" in bad("v_belt_select", **v, d1=mm(100)) and "goes from" in bad(
        "v_belt_select", **v, d1=mm(40), ratio=2
    )


def test_chains_and_bushes() -> None:
    table = standards()
    for std in ("ISO 606 B", "ISO 606 A"):
        for name, r in table[std]["sizes"].items():
            assert r["roller_d"] < r["pitch"] * 0.72 and r["pin_d"] < r["roller_d"], name
            if name.endswith("-2") and name[:-1] + "1" in table[std]["sizes"]:
                assert (
                    1.6 < r["breaking"] / table[std]["sizes"][name[:-1] + "1"]["breaking"] <= 2.05
                ), name
    c = run("part_size", standard="DIN 8187", size="08B-1")
    assert (c["pitch"], c["breaking"]) == (NEAR(0.0127), NEAR(17800))
    b = run("part_size", standard="Taper bush", size="1210")
    assert b["outside"] == NEAR(0.0475) and b["bore_max"] == NEAR(0.032)


def test_factor_of_few_teeth_and_limit_of_the_cord() -> None:
    t = belts()["timing"]["GT3 2M"]
    r = run(
        "timing_belt_select",
        profile="GT2",
        T1=0.1,
        n1=rpm(300),
        z1=14,
        z2=100,
        center=mm(60),
        width=mm(6),
    )
    k = t["rpm"].index(300)
    length = next(f for f, start in reversed(t["length_factor"]) if r["length"] * 1e3 >= start)
    whole = int(r["teeth_in_mesh"])
    assert whole < 6 and r["T_rated"] == NEAR(
        t["table"][t["z"].index(14)][k] * length * (1 - 0.2 * (6 - whole))
    )
    # T2.5 of 4 mm at rest: the cord, 39 N, gives way before the teeth
    cord = run(
        "timing_belt_select",
        profile="T2.5",
        T1=0.05,
        n1=rpm(20),
        z1=40,
        z2=40,
        width=mm(4),
        center=mm(100),
    )
    assert belts()["timing"]["T2.5"]["widths"]["4"] == 39
    teeth = belts()["timing"]["T2.5"]["force"][1] * 0.4 * 12
    assert cord["T_rated"] == NEAR(min(teeth, 39 / 1.5) * cord["pitch_d1"] / 2) and teeth > 39 / 1.5
