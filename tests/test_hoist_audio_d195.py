"""Crane stability and audio output stage (D195): statics done another way, a sine sampled, the example of a data sheet."""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest

from tests.conftest import ROOT, call, ok

NEAR = pytest.approx
G = 9.80665
EXAMPLES = json.loads((ROOT / "tests/examples_v054.json").read_text(encoding="utf-8"))
CRANE: dict[str, Any] = EXAMPLES["crane_tipping"][0]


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
def test_examples_have_units(op: str) -> None:
    for p in EXAMPLES[op]:
        r = full(op, **p)
        plain = {"safety", "ok", "efficiency", "gain"}
        assert r["formula_used"] and set(r["result"]) - plain == set(r["units"])


# ------------------------------------------------------------------ crane


def reactions(p: dict[str, Any], load: float) -> tuple[float, float]:
    """Front and back reactions from a 2 x 2 system: forces across the ground and moments about the origin."""
    a = math.radians(p.get("slope_deg", 0))
    masses = [[*r, 0.0][:3] for r in p["parts"]]
    masses.append([load, p["radius"], p.get("tip_height", 0.0)])
    down = sum(m * G * math.cos(a) for m, _, _ in masses)
    turn = sum(m * G * (x * math.cos(a) + z * math.sin(a)) for m, x, z in masses)
    turn += p.get("wind_force", 0) * p.get("wind_height", 0)
    front, back = np.linalg.solve([[1, 1], [p["front"], -p["back"]]], [down, turn])
    return float(front), float(back)


@pytest.mark.parametrize("p", EXAMPLES["crane_tipping"])
def test_the_back_lifts_exactly_at_the_tipping_load(p: dict[str, Any]) -> None:
    r = run("crane_tipping", **p)
    assert reactions(p, r["tipping_load"])[1] == NEAR(0, abs=1e-6)
    front, back = reactions(p, p["load"])
    assert r["front_reaction"] == NEAR(front) and r["back_reaction"] == NEAR(back)
    assert r["rated_load"] == NEAR(0.75 * r["tipping_load"])
    assert r["safety"] == NEAR(r["tipping_load"] / p["load"])
    empty = {**p, "wind_force": 0}
    assert r["front_reaction_empty"] == NEAR(reactions(empty, 0)[0])
    # at the largest radius this load is the rated one
    far = run("crane_tipping", **{**p, "radius": r["radius_max"]})
    assert far["rated_load"] == NEAR(p["load"]) and far["ok"] is True
    assert run("crane_tipping", **{**p, "radius": r["radius_max"] * 1.001})["ok"] is False


def test_the_counterweight_to_add_is_just_enough() -> None:
    heavy = {**CRANE, "load": 800}
    r = run("crane_tipping", **heavy)
    assert r["ok"] is False and r["counterweight_more"] > 0
    more = [*CRANE["parts"], [r["counterweight_more"], CRANE["counterweight_x"]]]
    again = run("crane_tipping", **{**heavy, "parts": more})
    assert again["rated_load"] == NEAR(800) and again["counterweight_more"] == NEAR(0, abs=1e-6)
    assert run("crane_tipping", **CRANE)["counterweight_more"] == 0


def test_slope_and_wind_make_it_worse_and_pads_carry_the_corner() -> None:
    p = EXAMPLES["crane_tipping"][1]
    flat = {k: v for k, v in p.items() if k != "slope_deg"}
    calm = {k: v for k, v in flat.items() if not k.startswith("wind")}
    a, b, c = (run("crane_tipping", **x)["tipping_load"] for x in (p, flat, calm))
    assert a < b < c
    r = run("crane_tipping", **CRANE)
    assert r["ground_pressure"] == NEAR(0.85 * (460 + 300) * G / 0.04)


def test_a_crane_that_falls_by_itself() -> None:
    back = full("crane_tipping", parts=[[400, -1.5]], load=50, radius=2, front=0.9, back=0.9)
    assert back["result"]["ok"] is False and any("BACKWARDS" in w for w in back["warnings"])
    light = full("crane_tipping", parts=[[400, -0.8]], load=50, radius=2, front=0.9, back=0.9)
    assert light["result"]["ok"] is True and any("15 %" in w for w in light["warnings"])
    ahead = full("crane_tipping", parts=[[400, 1.5]], load=50, radius=2, front=0.9, back=0.9)
    assert ahead["result"]["ok"] is False and "radius_max" not in ahead["result"]
    assert not any("15 %" in w for w in full("crane_tipping", **CRANE)["warnings"])


def test_crane_refusals() -> None:
    assert "inside the supports" in bad("crane_tipping", **{**CRANE, "radius": 0.9})
    assert "tip_height" in bad("crane_tipping", **CRANE, slope_deg=2)
    assert "[mass, x, height]" in bad("crane_tipping", **CRANE, slope_deg=2, tip_height=2)
    assert "0 to 15" in bad("crane_tipping", **CRANE, slope_deg=20, tip_height=2)
    assert "wind_force" in bad("crane_tipping", **CRANE, wind_height=2)
    assert "behind the front" in bad("crane_tipping", **{**CRANE, "counterweight_x": 1})
    assert "above 0" in bad("crane_tipping", **{**CRANE, "parts": [[0, 1]]})


# ------------------------------------------------------------------ audio


def test_the_40_watt_example_of_the_lm3886_data_sheet() -> None:
    """40 W on 4 ohm: 17.9 V, 4.5 A, +/-21.0 V, +/-26.6 V with 15 % and 10 %, gain 12.6. The page adds 3.1 V, not its own 4."""
    r = run("audio_amplifier", power=40, load=4, dropout=3.1, input_level=1)
    assert round(r["peak_voltage"], 1) == 17.9 and round(r["peak_current"], 1) == 4.5
    assert round(r["rail"], 1) == 21.0 and round(r["rail_max"], 1) == 26.6
    assert round(r["gain"], 1) == 12.6


def test_the_largest_heat_is_the_formula_of_the_data_sheet() -> None:
    r = run("audio_amplifier", rail=28, load=4, regulation=0, idle_current=1e-12)
    assert r["heat_max"] == NEAR(56**2 / (2 * math.pi**2 * 4))
    # with much voltage lost in the output the peak of the curve is out of reach: the heat is that of full power
    low = run("audio_amplifier", rail=28, load=4, regulation=0, idle_current=1e-12, dropout=14)
    swing = 14
    assert low["heat_max"] == NEAR(2 * 28 * swing / (math.pi * 4) - swing**2 / 8)


@pytest.mark.parametrize("supply", ["split", "bridge"])
def test_power_against_a_sampled_sine(supply: str) -> None:
    halves = 2 if supply == "bridge" else 1
    r = run("audio_amplifier", power=60, load=8, supply=supply, regulation=0, idle_current=1e-12)
    t = (np.arange(200000) + 0.5) / 200000 * 2 * math.pi
    v = r["peak_voltage"] * np.sin(t)
    i = np.abs(v / 8)
    assert float(np.mean(v * v / 8)) == NEAR(60, rel=1e-6)
    drawn = halves * float(np.mean(r["rail"] * i))  # each half takes the load current from one side
    assert r["supply_power"] == NEAR(drawn, rel=1e-6) and r["efficiency"] == NEAR(
        60 / drawn, rel=1e-6
    )
    assert r["rail_current"] == NEAR(halves * float(np.mean(i)) / 2, rel=1e-6)
    loss = max(
        halves * float(np.mean(r["rail"] * i * k)) - float(np.mean((v * k) ** 2 / 8))
        for k in np.linspace(0.01, 1, 2000)
    )
    assert r["heat_max"] == NEAR(loss, rel=1e-5)
    eighth = 1 / math.sqrt(8)
    soft = halves * float(np.mean(r["rail"] * i * eighth)) - 60 / 8
    assert r["heat_music"] == NEAR(soft, rel=1e-6)
    assert r["supply_power_music"] == NEAR(soft + 60 / 8, rel=1e-6)


def test_the_heat_sink_brings_the_chip_to_its_limit() -> None:
    p = {"power": 50, "load": 8, "channels": 2, "R_jc": 1.5, "R_cs": 0.5, "T_j": 130, "ambient": 35}
    for n in (1, 2):
        r = run("audio_amplifier", **p, packages=n)
        chip = 35 + r["heat_max"] * r["heatsink_needed"] + r["heat_max"] / 2 / n * 2.0
        assert chip == NEAR(130)
    hot = full("audio_amplifier", power=300, load=2)
    assert hot["result"]["ok"] is False and "NO heat sink" in hot["formatted"]


def test_idle_current_single_supply_and_channels() -> None:
    a = run("audio_amplifier", power=20, load=8, idle_current=0.1)
    b = run("audio_amplifier", power=20, load=8, idle_current=1e-12)
    assert a["supply_power"] - b["supply_power"] == NEAR(2 * a["rail"] * 0.1)
    assert a["heat_max"] - b["heat_max"] == NEAR(2 * a["rail_idle"] * 0.1)
    one = full("audio_amplifier", power=20, load=8, supply="single")
    assert one["result"]["rail"] == NEAR(2 * a["rail"]) and "series" in " ".join(one["warnings"])
    assert run("audio_amplifier", rail=one["result"]["rail"], load=8, supply="single")[
        "power"
    ] == NEAR(20)
    two = run("audio_amplifier", power=20, load=8, channels=2)
    one_ = run("audio_amplifier", power=20, load=8)
    for k in ("supply_power", "heat_max", "heat_music", "rail_current", "supply_power_music"):
        assert two[k] == NEAR(2 * one_[k]), k


def test_a_bridge_shares_the_swing_and_the_heat_between_its_halves() -> None:
    r = run("audio_amplifier", power=40, load=8, supply="bridge", dropout=3)
    assert r["rail"] == NEAR(math.sqrt(2 * 40 * 8) / 2 + 3)
    assert run("audio_amplifier", rail=r["rail"], load=8, supply="bridge", dropout=3)[
        "power"
    ] == NEAR(40)
    assert r["heatsink_needed"] == NEAR((85 - r["heat_max"] / 2 * 1.2) / r["heat_max"])


def test_audio_refusals() -> None:
    assert "power" in bad("audio_amplifier", load=8)
    assert "rail" in bad("audio_amplifier", load=8, power=10, rail=20)
    assert "above params.dropout" in bad("audio_amplifier", load=8, rail=3)
    assert "0.15 for 15" in bad("audio_amplifier", load=8, power=10, regulation=15)


# ------------------------------------------------------------------ projects


def test_projects_follow_the_two_operations() -> None:
    def steps(key: str, **v: Any) -> dict[str, Any]:
        r = ok(
            "eng_calc",
            operation="project_run",
            params={"id": key, "values": v, "use_examples": "yes"},
        )
        return {s["name"]: s["result"] for s in r["steps"]}

    crane = steps("mobile_yard_crane")
    assert crane["tip"]["ok"] is True
    assert crane["stress"]["float"] == NEAR(250 * G * 1.3 * 1.5 / crane["tube"]["Wel_y"] / 235e6)
    assert steps("mobile_yard_crane", load=[600, "kg"])["tip"]["counterweight_more"] > 50
    amp = steps("audio_power_amplifier")
    assert amp["spare"]["float"] > 1 and amp["sink"]["junction_temperature"] < 125
