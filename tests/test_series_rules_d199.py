"""Series of gearboxes, direction of printing of the gears, practical rules, pressure under a screw head (D199)."""

from __future__ import annotations

import json
import math
import re
from typing import Any

import pytest

from oce_math_mcp.auto import catalogue
from oce_math_mcp.tools.eng_rules import rules
from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v058.json").read_text(encoding="utf-8"))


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
        assert full(op, **p)["formatted"]


# ------------------------------------------------------------------ direction of printing

PAIR: dict[str, Any] = {
    "T1": 0.3,
    "n1": [300, "rpm"],
    "m": mm(1.5),
    "b": mm(15),
    "z1": 20,
    "z2": 40,
    "hours": 200,
}


def test_upright_teeth_lose_what_the_layers_lose() -> None:
    for name, share in (("bambu_pa6_cf", 48 / 102), ("bambu_petg_basic", 39 / 48), ("PLA", 0.5)):
        flat = run("plastic_gear", **PAIR, material1=name)
        up = full("plastic_gear", **PAIR, material1=name, print_axis="horizontal")
        assert up["result"]["safety"] / flat["safety"] == NEAR(share, rel=2e-3), name
        assert up["result"]["root_stress_1"] == NEAR(flat["root_stress_1"])
        assert any("opens the layers" in w for w in up["warnings"])
    own = run("plastic_gear", **PAIR, material1="PLA", print_axis="horizontal", layer_share=0.8)
    assert own["safety"] == NEAR(0.8 * run("plastic_gear", **PAIR, material1="PLA")["safety"])
    assert "horizontal" in bad("plastic_gear", **PAIR, material1="PLA", layer_share=0.8)


def test_steel_does_not_care_and_the_other_gears_follow() -> None:
    p = {**PAIR, "material1": "steel", "material2": "bambu_pa6_cf"}
    flat, up = run("plastic_gear", **p), run("plastic_gear", **p, print_axis="horizontal")
    assert up["safety"] / flat["safety"] == NEAR(48 / 102, rel=2e-3)  # only the plastic wheel
    worm: dict[str, Any] = {
        "m": mm(2),
        "z1": 2,
        "z2": 40,
        "T2": 1.5,
        "n1": [300, "rpm"],
        "wheel": "bambu_pa6_cf",
    }
    a, b = run("plastic_worm", **worm), run("plastic_worm", **worm, print_axis="horizontal")
    assert b["safety"] / a["safety"] == NEAR(48 / 102, rel=2e-3)
    rack: dict[str, Any] = {
        "F": 20,
        "m": mm(1.5),
        "z": 20,
        "v": 0.1,
        "b": mm(15),
        "material1": "bambu_pa6_cf",
    }
    a, b = run("rack_pinion", **rack), run("rack_pinion", **rack, print_axis="horizontal")
    assert b["safety"] / a["safety"] == NEAR(48 / 102, rel=2e-3)
    pawl: dict[str, Any] = {
        "T": 2,
        "D": mm(60),
        "teeth": 18,
        "b": mm(12),
        "material": "bambu_pa6_cf",
    }
    a, b = run("ratchet_pawl", **pawl), run("ratchet_pawl", **pawl, print_axis="horizontal")
    assert b["allowable"] / a["allowable"] == NEAR(48 / 102, rel=2e-3)
    train: dict[str, Any] = {
        "T1": 0.3,
        "n1": [300, "rpm"],
        "ratio": 6,
        "material1": "bambu_pa6_cf",
        "hours": 200,
    }
    a, b = run("gear_train", **train), run("gear_train", **train, print_axis="horizontal")
    size = [sum(s["b"] * (s["m"] * s["z2"]) ** 2 for s in r["stages"]) for r in (a, b)]
    assert size[1] > size[0]


# ------------------------------------------------------------------ series

SERIES: dict[str, Any] = {
    "a": [mm(55), mm(55)],
    "b": [mm(12), mm(22)],
    "n1": [300, "rpm"],
    "material1": "bambu_pa6_cf",
    "hours": 300,
}


@pytest.mark.parametrize("teeth", ["spur", "herringbone"])
def test_a_series_fits_its_housing_and_holds(teeth: str) -> None:
    r = run("gearbox_series", **SERIES, ratios=[4, 10, 20], motor_torque=0.25, teeth=teeth)
    assert r["ok"] and r["made"] == 3
    for row in r["series"]:
        product, torque, speed = 1.0, row["T1_max"], 300.0
        for s, width in zip(row["stages"], (12, 22), strict=True):
            beta = s.get("beta_deg", 0.0)
            assert s["m"] * (s["z1"] + s["z2"]) / 2 / math.cos(math.radians(beta)) == NEAR(0.055)
            one = run(
                "plastic_gear",
                T1=torque,
                n1=[speed, "rpm"],
                m=s["m"],
                b=mm(width),
                z1=s["z1"],
                z2=s["z2"],
                material1="bambu_pa6_cf",
                hours=300,
                **({"teeth": teeth, "beta_deg": beta} if beta else {}),
            )
            assert one["safety"] >= 1.3 * 0.93, (row["ratio"], s)
            i = s["z2"] / s["z1"]
            product, torque, speed = product * i, torque * i, speed / i
        assert row["ratio"] == NEAR(product) and abs(product / row["ratio_wanted"] - 1) <= 0.04
        assert row["T2_max"] == NEAR(row["T1_max"] * product * 0.98**2)
        assert row["T2"] == NEAR(min(0.25, row["T1_max"]) * product * 0.98**2)
        assert row["limit"] == ("motor" if row["T1_max"] >= 0.25 else "teeth")


def test_the_series_keeps_the_strongest_teeth() -> None:
    """One stage: every other pair on the same centre distance carries less."""
    p = {
        "a": [mm(60)],
        "b": [mm(15)],
        "ratios": [3],
        "n1": [300, "rpm"],
        "material1": "PETG",
        "hours": 300,
    }
    best = run("gearbox_series", **p)["series"][0]
    for m, z1, z2 in ((1, 30, 90), (1.25, 24, 72), (1.5, 20, 60), (2, 15, 45)):
        one = run(
            "plastic_gear",
            T1=best["T1_max"] * 1.05,
            n1=[300, "rpm"],
            m=mm(m),
            b=mm(15),
            z1=z1,
            z2=z2,
            material1="PETG",
            hours=300,
        )
        assert one["safety"] < 1.3, (m, z1)
    assert (
        run("gearbox_series", **p, print_axis="horizontal")["series"][0]["T1_max"] < best["T1_max"]
    )


def test_series_refuses_and_says_what_is_missing() -> None:
    assert (
        run("gearbox_series", **{**SERIES, "a": [mm(60)], "b": [mm(15)]}, ratios=[3, 40])["ok"]
        is False
    )
    assert "No ratio" in bad(
        "gearbox_series", **{**SERIES, "a": [mm(60)], "b": [mm(15)]}, ratios=[50]
    )
    assert "centre distance" in bad(
        "gearbox_series", **{**SERIES, "a": [mm(61.3)], "b": [mm(15)]}, ratios=[3]
    )
    assert "width" in bad("gearbox_series", **{**SERIES, "b": [mm(12)]}, ratios=[10])
    assert "list" in bad("gearbox_series", **SERIES, ratios=10) and "1 to 60" in bad(
        "gearbox_series", **SERIES, ratios=[90]
    )


# ------------------------------------------------------------------ rules


def test_every_rule_is_complete_and_its_operations_exist() -> None:
    names = set(catalogue())
    for r in rules():
        assert r["topics"] and r["rule"].endswith(".") and (r["why"] or r["do"]), r["rule"]
        for w in re.findall(r"[a-z0-9]+_[a-z0-9_]+", r["compute"]):
            assert w in names, (r["rule"], w)


def test_the_rules_asked_for_are_there() -> None:
    def text(**p: Any) -> str:
        return json.dumps(run("design_rules", **p)["rules"]).lower()

    washers = text(search="washer")
    assert (
        "under the head of the screw and under the nut" in washers
        and "flanged" in washers
        and "countersunk" in washers
    )
    gears = text(topics=["gears"])
    assert "never rubs its side on a plastic housing" in gears and "din 988" in gears
    both = run("design_rules", topics="gears, screws")["count"]
    assert both > run("design_rules", topics=["gear"])["count"] > 5
    assert run("design_rules")["count"] == len(rules()) >= 70
    assert "is not there" in bad("design_rules", topics=["cheese"]) and "No rule" in bad(
        "design_rules", search="zzzz"
    )
    job = full("project_run", id="inline_gearmotor", use_examples="yes")
    assert any("design_rules" in w for w in job["warnings"])


# ------------------------------------------------------------------ washers


def test_pressure_under_a_head() -> None:
    p: dict[str, Any] = {"size": "M5", "F": 800, "material": "PETG"}
    bare, one, large = (run("seat_pressure", **p, washer=w) for w in ("none", "normal", "large"))
    hole = 5.3
    assert bare["pressure"] == NEAR(800 / (math.pi / 4 * ((8 * 0.95) ** 2 - hole**2)) * 1e6)
    # washer 10 x 1: 45 degrees from a head of 7.6 mm reach 9.6 mm
    assert one["pressure"] == NEAR(800 / (math.pi / 4 * (9.6**2 - hole**2)) * 1e6)
    assert one["pressure"] < bare["pressure"] / 2 and large["pressure"] <= one["pressure"]
    two = run("seat_pressure", **p, washer="large", count=3)
    assert (
        two["seat_diameter"] > large["seat_diameter"] and two["ok"] is True and one["ok"] is False
    )
    assert run("seat_pressure", **{**p, "F": one["force_max"]})["pressure"] == NEAR(
        one["allowable"]
    )
    short = run("seat_pressure", **p, load_type="short")
    assert short["allowable"] / one["allowable"] == NEAR(0.6 / 0.25)
    t = run("seat_pressure", size="M8", torque=25, p_allow=[235, "MPa"], head="socket", safety=1.5)
    assert t["force"] == NEAR(25 / (0.2 * 0.008)) and t["ok"] is True
    assert "F, the force" in bad("seat_pressure", size="M5", material="PETG") and "size" in bad(
        "seat_pressure", size="M7.5", F=1
    )
