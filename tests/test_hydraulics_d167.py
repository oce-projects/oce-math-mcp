"""Oil hydraulics (D167): values by hand, simulations step by step and published tables."""

from __future__ import annotations

import json
import math
from itertools import pairwise
from typing import Any

import pytest

from oce_math_mcp.tools.eng_hydraulics import _lines, _loss
from tests.conftest import ROOT, call, ok

LPM, BAR = 1 / 60000, 1e5
EXAMPLES = json.loads((ROOT / "tests" / "examples_v037.json").read_text(encoding="utf-8"))


def run(op: str, **params: Any) -> dict[str, Any]:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: Any) -> str:
    r = call("eng_calc", operation=op, params=params)
    assert not r["ok"], r
    return r["error"]["message"]


def warned(op: str, **params: Any) -> str:
    return " ".join(call("eng_calc", operation=op, params=params)["warnings"])


def close(a: float, b: float, rel: float = 1e-9) -> None:
    assert a == pytest.approx(b, rel=rel, abs=0)


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples_answer(op: str) -> None:
    for params in EXAMPLES[op]:
        r = call("eng_calc", operation=op, params=params)
        assert r["ok"] and r["formula_used"] and r["formatted"], r


# ---------------------------------------------------------------- cylinders


def test_two_equal_cylinders_by_hand() -> None:
    c = {
        "name": "a",
        "bore": 0.1,
        "rod": 0.06,
        "stroke": 0.5,
        "count": 2,
        "time_out": 5,
        "speed_back": 0.2,
        "pipe_cap": 0.02,
        "pipe_rod": 0.016,
    }
    r = run("hydraulic_cylinders", cylinders=[c], p=[100, "bar"])
    a = r["cylinders"][0]
    cap, ring = math.pi * 0.05**2, math.pi * (0.05**2 - 0.03**2)
    close(a["area_cap"], cap)
    close(a["area_rod"], ring)
    close(a["area_ratio"], 1 / 0.64)
    close(a["volume_out"], 2 * cap * 0.5)
    close(a["volume_back"], 2 * ring * 0.5)
    close(a["push"], 2e7 * cap)
    close(a["pull"], 2e7 * ring)
    close(a["flow_in_out"], 2 * cap * 0.1)
    close(a["return_out"], 2 * ring * 0.1)
    close(a["time_back"], 2.5)
    close(a["flow_in_back"], 2 * ring * 0.2)
    close(a["return_back"], 2 * cap * 0.2)
    # one pipe for each cylinder
    close(a["velocity_pipe_cap_out"], 0.1 * (0.1 / 0.02) ** 2)
    close(a["velocity_pipe_cap_back"], 0.2 * (0.1 / 0.02) ** 2)
    close(a["velocity_pipe_rod_out"], 0.1 * 0.64 * (0.1 / 0.016) ** 2)
    close(a["velocity_pipe_rod_back"], 0.2 * 0.64 * (0.1 / 0.016) ** 2)
    # the return at the same flow of the way out
    close(a["same_flow_time_back"], 5 * 0.64)
    close(a["same_flow_speed_back"], 0.1 / 0.64)
    close(ring * a["same_flow_speed_back"], cap * 0.1)
    close(r["tank_swing"], 2 * math.pi * 0.03**2 * 0.5)
    close(r["tank_swing"], a["volume_out"] - a["volume_back"])
    close(r["volume"], a["volume_out"])
    close(r["largest_flow"], a["flow_in_back"])
    close(r["largest_return"], a["return_back"])


def test_double_rod_and_plunger() -> None:
    both = {"bore": 0.08, "rod": 0.04, "rod_2": 0.04, "stroke": 0.3, "time_out": 3, "time_back": 3}
    r = run("hydraulic_cylinders", cylinders=[both])
    assert r["tank_swing"] == 0
    close(r["cylinders"][0]["flow_in_out"], r["cylinders"][0]["return_out"])
    ram = {"name": "ram", "bore": 0.2, "rod": 0.2, "stroke": 1, "time_out": 10, "time_back": 10}
    r = run("hydraulic_cylinders", cylinders=[ram])
    assert r["cylinders"][0]["area_ratio"] is None and r["cylinders"][0]["flow_in_back"] == 0
    close(r["tank_swing"], math.pi * 0.01)
    assert "'ram' is a plunger" in warned("hydraulic_cylinders", cylinders=[ram])
    r = run("hydraulic_cylinders", cylinders=[both, ram])
    close(r["volume"], sum(c["volume_out"] for c in r["cylinders"]))


def test_warnings_of_the_cylinders() -> None:
    c = {"bore": 0.1, "rod": 0.07, "stroke": 0.5, "time_out": 5, "time_back": 5, "pipe_cap": 0.01}
    fast = {**c, "time_back": 2}
    assert "The return line carries" in warned("hydraulic_cylinders", cylinders=[fast])
    slow = {**c, "time_back": 10}
    assert "The return line" not in warned("hydraulic_cylinders", cylinders=[slow])
    # 0.1 m/s in the cylinder are 10 m/s in the pipe
    assert "more than 9" in warned("hydraulic_cylinders", cylinders=[c], pipe_velocity_max=9)
    assert "more than" not in warned(
        "hydraulic_cylinders", cylinders=[{**slow, "pipe_cap": 0.02}], pipe_velocity_max=9
    )


@pytest.mark.parametrize(
    ("change", "words"),
    [
        ({"rod": 0.2}, "larger than the bore"),
        ({"rod_2": 0.1}, "larger than the bore"),
        ({"time_out": 5, "speed_out": 0.1}, "not both"),
        ({"bore": 100}, "[100, "),
        ({"colour": 1}, "these keys"),
        ({"count": 1.5}, "whole number"),
    ],
)
def test_wrong_cylinders(change: dict, words: str) -> None:
    c = {"bore": 0.1, "rod": 0.07, "stroke": 0.5} | change
    assert words in bad("hydraulic_cylinders", cylinders=[c])


# ---------------------------------------------------------------- cycle


def _simulated(moves: list, end: float, pump: float) -> tuple[float, float]:
    """Volume and largest shortage, second by second in small steps, over three cycles."""
    n = 6000
    dt = end / n
    level = worst = volume = 0.0
    for k in range(3 * n):
        t = (k % n + 0.5) * dt
        q = sum(f for a, b, f in moves if a <= t < b)
        volume += q * dt
        level = min(level + (pump - q) * dt, 0.0)
        worst = max(worst, -level)
    return volume / 3, worst


def test_cycle_against_a_simulation() -> None:
    movements = [
        {"name": "a", "flow": [90, "L/min"], "time": 5, "start": 2},
        {"name": "b", "flow": [30, "L/min"], "time": 6, "start": 4},
        {"name": "c", "flow": [100, "L/min"], "time": 4, "after": "b", "delay": 8},
    ]
    r = run("hydraulic_cycle", movements=movements, cycle_time=24, pump_flow=[45, "L/min"])
    moves = [(2, 7, 90 * LPM), (4, 10, 30 * LPM), (18, 22, 100 * LPM)]
    volume, worst = _simulated(moves, 24, 45 * LPM)
    close(r["volume"], volume, 1e-6)
    close(r["accumulator_volume"], worst, 1e-3)
    close(r["mean_flow"], volume / 24, 1e-6)
    close(r["peak_flow"], 120 * LPM)
    close(r["pump_volume"], 18e-3)
    close(r["surplus"], 18e-3 - volume, 1e-6)
    # 45 for 2 s, 75 for 3 s, 55 for 4 s above the pump
    close(r["from_accumulator"], (45 * 2 + 75 * 3 + 55 * 4) * LPM)
    assert r["from_accumulator"] > r["accumulator_volume"]  # it fills again between two peaks
    assert [m["start"] for m in r["movements"]] == [2, 4, 18]


def test_a_shortage_that_goes_on_into_the_next_cycle() -> None:
    movements = [
        {"name": "first", "flow": [60, "L/min"], "time": 3, "start": 0},
        {"name": "last", "flow": [60, "L/min"], "time": 3, "start": 7},
    ]
    r = run("hydraulic_cycle", movements=movements, cycle_time=10, pump_flow=[40, "L/min"])
    close(r["accumulator_volume"], 6 * 20 * LPM)  # 3 s at the end and 3 s at the start


def test_a_pump_that_is_too_small() -> None:
    m = [{"name": "a", "flow": [60, "L/min"], "time": 5, "start": 0}]
    r = run("hydraulic_cycle", movements=m, cycle_time=10, pump_flow=[29, "L/min"])
    assert "accumulator_volume" not in r and r["surplus"] < 0
    assert "less than the mean flow" in warned(
        "hydraulic_cycle", movements=m, cycle_time=10, pump_flow=[29, "L/min"]
    )
    exact = run("hydraulic_cycle", movements=m, cycle_time=10, pump_flow=[30, "L/min"])
    close(exact["accumulator_volume"], 2.5e-3)


@pytest.mark.parametrize(
    ("movements", "words"),
    [
        ([{"flow": 1e-3, "time": 1}], "give start"),
        ([{"flow": 1e-3, "time": 1, "start": 0, "after": "x"}], "give start"),
        ([{"flow": 1e-3, "time": 1, "after": "x"}], "before it"),
        ([{"flow": 1e-3, "time": 11, "start": 0}], "after the cycle"),
        ([{"flow": 90, "time": 1, "start": 0}], "L/min"),
        ([{"name": "a", "flow": 1e-3, "time": 1, "start": 0}] * 2, "Two movements"),
        ([], "1 to 200"),
    ],
)
def test_wrong_cycles(movements: list, words: str) -> None:
    assert words in bad("hydraulic_cycle", movements=movements, cycle_time=10)


# ---------------------------------------------------------------- tubes


@pytest.mark.parametrize(
    ("d", "t", "mpa"),
    [(12, 2, 47.2), (15, 1.5, 28.3), (16, 2, 35.4), (16, 3, 53.1), (14, 2.5, 50.6)],
)
def test_static_pressure_of_a_published_table(d: float, t: float, mpa: float) -> None:
    """steeltube.sk, tubes of E235 with specific testing, DIN 2413-93 (it uses 0.904 for the tolerance)."""
    r = run("tube_pressure", D=[d, "mm"], t=[t, "mm"])
    close(r["p_static"], mpa * 1e6, 0.006)


def test_pressures_by_hand() -> None:
    r = run("tube_pressure", D=[20, "mm"], t=[2, "mm"], p=[200, "bar"])
    close(r["p_static"], 20 * 235 * 2 * 0.9 / (1.5 * 20) * BAR)
    close(r["p_pulsating"], 20 * 226 * 1.8 / (1.5 * 21.8) * BAR)
    close(r["p_asme"], 2 * 1.8 * 138e6 / (20 - 2 * 1.8 * 0.4))
    close(r["bore"], 0.016)
    close(r["utilisation"], 200 * BAR / r["p_pulsating"])
    # tolerance of the thin tubes
    for d, c in ((5, 0.8), (8, 0.85), (8.01, 0.9)):
        close(
            run("tube_pressure", D=[d, "mm"], t=[1, "mm"])["p_static"],
            20 * 235 * c / (1.5 * d) * BAR,
        )
    own = run(
        "tube_pressure",
        D=0.02,
        t=0.002,
        yield_strength=355e6,
        fatigue_strength=300e6,
        safety=2,
        wall_factor=0.875,
        allowable_stress=1e8,
    )
    close(own["p_static"], 2 * 355e6 * 1.75 / 40)
    close(own["p_pulsating"], 2 * 300e6 * 1.75 / (2 * 21.75))
    close(own["p_asme"], 2 * 1.75 * 1e8 / (20 - 2 * 1.75 * 0.4))


def test_thick_wall_of_b31_3() -> None:
    """t >= D/6: Y = (d + 2 c)/(D + d + 2 c), with c the part of the wall that is not counted."""
    r = run("tube_pressure", D=0.02, t=0.005, wall_factor=0.8)
    outer, inner, lost = 20, 10, 1
    y = (inner + 2 * lost) / (outer + inner + 2 * lost)
    close(r["p_asme"], 2 * 4 * 138e6 / (20 - 2 * 4 * y))


def test_tube_warnings_and_errors() -> None:
    assert "thicker wall" in warned("tube_pressure", D=0.02, t=0.002, p=[300, "bar"])
    assert "thicker wall" not in warned("tube_pressure", D=0.02, t=0.002, p=[200, "bar"])
    assert "thinner than half" in bad("tube_pressure", D=0.02, t=0.01)
    assert '[180, "bar"]' in bad("tube_pressure", D=0.02, t=0.002, p=180)
    assert "at least 1" in bad("tube_pressure", D=0.02, t=0.002, safety=0.9)


def test_table_of_the_schedules_is_the_one_of_the_standard() -> None:
    """ASME B36.10M in inches (NPS, outer diameter, walls), as in the table of Wikipedia; mm in the data."""
    inch = {
        "1/2": (0.84, 0.083, 0.109, 0.147, 0.188, 0.294),
        "1": (1.315, 0.109, 0.133, 0.179, 0.25, 0.358),
        "2": (2.375, 0.109, 0.154, 0.218, 0.344, 0.436),
        "4": (4.5, 0.12, 0.237, 0.337, 0.531, 0.674),
        "6": (6.625, 0.134, 0.28, 0.432, 0.719, 0.864),
    }
    table = _lines()["schedule"]
    for size, (outer, *walls) in inch.items():
        for name, wall in zip(("sch10", "sch40", "sch80", "sch160", "xxs"), walls, strict=True):
            row = next(r for r in table[name] if r[0] == size)
            assert row[1] == pytest.approx(outer * 25.4, abs=0.06), (size, name)
            assert row[2] == pytest.approx(wall * 25.4, abs=0.012), (size, name)
    eight = next(r for r in table["sch80"] if r[0] == "8")
    fourteen = next(r for r in table["sch40"] if r[0] == "14")
    assert eight[2] == 12.7 and fourteen[1] == 355.6
    for rows in table.values():
        assert all(a[1] < b[1] for a, b in pairwise(rows))


def test_losses_in_the_two_regimes() -> None:
    v, re, dp = _loss(20 * LPM, 0.02, 100e-6, 900)
    close(v, 20 * LPM / (math.pi * 1e-4))
    close(re, v * 0.02 / 100e-6)
    assert re < 1600
    close(dp, 128 * 100e-6 * 900 * 20 * LPM / (math.pi * 0.02**4))  # Hagen-Poiseuille
    v, re, dp = _loss(200 * LPM, 0.02, 30e-6, 850)
    assert re > 1600
    close(dp, 0.3164 / re**0.25 / 0.02 * 850 * v * v / 2)
    # just above the change the loss is higher, never lower
    at = 1600 * 46e-6 * math.pi * 0.02 / 4
    assert _loss(at * 1.0001, 0.02, 46e-6, 900)[2] > _loss(at * 0.9999, 0.02, 46e-6, 900)[2]


def test_choice_of_a_tube() -> None:
    p: dict[str, Any] = {"Q": [60, "L/min"], "v_max": 5, "p": [180, "bar"], "nu": [46, "cSt"]}
    r = run("tube_select", **p, L=4)
    close(r["bore_needed"], math.sqrt(4e-3 / (math.pi * 5)))
    first = r["tubes"][0]
    assert first["line"] == "20 x 1.5" and r["load"] == "pulsating"
    close(first["velocity"], 1e-3 / (math.pi / 4 * 0.017**2))
    close(first["loss"], 4 * _loss(1e-3, 0.017, 46e-6, 900)[2])
    close(
        first["p_allowed"],
        run("tube_pressure", D=[20, "mm"], t=[1.5, "mm"])["p_pulsating"],
    )
    for t in r["tubes"]:
        assert t["velocity"] <= 5 and t["p_allowed"] >= 180 * BAR
    # every tube of the table that is smaller fails one of the two checks
    smaller = [x for x in _lines()["metric"] if x[0] < 20]
    assert all(
        1e-3 / (math.pi / 4 * ((a - 2 * b) / 1000) ** 2) > 5
        or run("tube_pressure", D=[a, "mm"], t=[b, "mm"])["p_pulsating"] < 180 * BAR
        for a, b in smaller
    )
    assert run("tube_select", **p, stock=[[25, 3], [22, 2]])["tubes"][0]["line"] == "22 x 2"
    static = run("tube_select", **p, load="static")
    assert static["count"] >= r["count"]
    pipe = run("tube_select", **p, series="sch80")
    assert pipe["load"] == "asme" and pipe["tubes"][0]["line"] == '1/2" sch80'.replace("1/2", "3/4")


def test_tubes_that_do_not_exist() -> None:
    p: dict[str, Any] = {"Q": [60, "L/min"], "v_max": 5, "p": [180, "bar"]}
    assert "none is wide enough" in bad("tube_select", **p, stock=[[10, 1]])
    assert "holds the pressure" in bad("tube_select", **p, stock=[[42, 2]])
    assert "half of the diameter" in bad("tube_select", **p, stock=[[10, 5]])
    assert "outer mm" in bad("tube_select", **p, stock=[10])
    assert '"L/min"' in bad("tube_select", Q=60, v_max=5, p=1e7)
    assert '"cSt"' in bad("tube_select", **p, nu=46)


# ---------------------------------------------------------------- hoses


def test_hoses() -> None:
    p: dict[str, Any] = {"Q": [60, "L/min"], "v_max": 5, "p": [200, "bar"]}
    r = run("hose_select", **p)
    lines = [h["line"] for h in r["hoses"]]
    assert lines == ['2SN 5/8"', '4SH 5/8"', '4SP 5/8"', 'R13 3/4"']  # no 1SN holds 200 bar
    one = r["hoses"][0]
    close(one["p_allowed"], 250 * BAR)
    close(one["bend_radius"], 0.2)
    close(one["velocity"], 1e-3 / (math.pi / 4 * 0.016**2))
    close(one["loss"], _loss(1e-3, 0.016, 46e-6, 900)[2])
    close(r["bore_needed"], math.sqrt(4e-3 / (math.pi * 5)))
    assert run("hose_select", **p, types="4SP")["hoses"][0]["bore"] == pytest.approx(0.0164)
    assert "No hose" in bad("hose_select", **p, types=["1SN"])
    assert "types" in bad("hose_select", **p, types=["9XX"])


def test_hose_table_is_ordered() -> None:
    for kind, rows in _lines()["hose"].items():
        assert all(a[1] < b[1] for a, b in pairwise(rows)), kind
        assert all(a[2] >= b[2] for a, b in pairwise(rows)), kind
        assert all(a[3] < b[3] for a, b in pairwise(rows)), kind


# ---------------------------------------------------------------- pump


def test_pump() -> None:
    r = run(
        "hydraulic_pump",
        Q=[55, "L/min"],
        n=[1500, "rpm"],
        p=[200, "bar"],
        volumetric_efficiency=0.96,
        mechanical_efficiency=0.9,
        sizes=[46, 34.1, 37.1, 58.3],
    )
    close(r["displacement_needed"], 55 / 1500 / 0.96 * 1e-3)
    close(r["displacement"], 46e-6)
    close(r["flow"], 46e-6 * 25 * 0.96)
    close(r["flow_difference"], r["flow"] - 55 * LPM)
    close(r["power"], 200 * BAR * 46e-6 * 25 / 0.9)
    close(r["torque"], 200 * BAR * 46e-6 / (2 * math.pi * 0.9))  # p V / (2 pi eta_m)
    close(r["heat_if_relieved"], 200 * BAR * r["flow"])
    assert "No pump of the list" in warned("hydraulic_pump", Q=1e-3, n=[1500, "rpm"], sizes=[10])


def test_curves_of_a_catalogue() -> None:
    curves = {
        "a": [[0, 20], [40, 12]],
        "b": [[0, 30], [20, 27], [100, 11]],
        "c": [[0, 25], [10, 24]],
    }
    r = run("hydraulic_pump", Q=[24, "L/min"], n=[1500, "rpm"], p=[25, "bar"], curves=curves)
    assert [c["name"] for c in r["curves"]] == ["b", "a"]  # c stops at 10 bar
    close(r["curves"][0]["flow"], 26 * LPM)
    close(r["curves"][1]["flow"], 15 * LPM)
    close(r["curves"][1]["difference"], -9 * LPM)
    assert "needs the working pressure" in bad(
        "hydraulic_pump", Q=1e-3, n=[1500, "rpm"], curves=curves
    )
    assert "No curve" in bad(
        "hydraulic_pump", Q=1e-3, n=[1500, "rpm"], p=[300, "bar"], curves=curves
    )
    assert "two or more points" in bad(
        "hydraulic_pump", Q=1e-3, n=[1500, "rpm"], p=[30, "bar"], curves={"a": [[0, 1]]}
    )


# ---------------------------------------------------------------- heating


def _euler(power: float, relief: float, on: float, a: float, b: float) -> float:
    heat, ka, air = 0.5 * 885 * 1890, 10 * 6, 10
    temp, t, dt = a, 0.0, 0.5
    while temp < b:
        w = power + (relief if temp >= on else 0) - ka * (temp - air)
        temp += w * dt / heat
        t += dt
    return t


def test_heating_against_a_simulation() -> None:
    base: dict[str, Any] = {"volume": [500, "L"], "surface": 6, "ambient": 10, "start": 5}
    r = run("oil_heating", **base, end=40, heater_power=4000)
    close(r["time"], _euler(4000, 0, 99, 5, 40), 1e-3)
    close(r["heat"], 0.5 * 885 * 1890 * 35)
    close(r["loss_at_end"], 60 * 30)
    close(r["balance_temperature"], 10 + 4000 / 60)
    assert r["reached"] is True
    both = run(
        "oil_heating",
        **base,
        end=40,
        heater_power=2500,
        relief_pressure=[60, "bar"],
        relief_flow=[20, "L/min"],
        relief_from=20,
    )
    close(both["relief_power"], 2000)
    close(both["time"], _euler(2500, 2000, 20, 5, 40), 1e-3)
    # the pumps run from the start when nothing is said
    now = run("oil_heating", **base, end=40, relief_pressure=60 * BAR, relief_flow=20 * LPM)
    close(now["time"], _euler(0, 2000, 0, 5, 40), 1e-3)


def test_power_for_a_wanted_time() -> None:
    base: dict[str, Any] = {"volume": [500, "L"], "surface": 6, "ambient": 10, "start": 5}
    p = run("oil_heating", **base, end=40, time=[2, "h"])["power_needed"]
    close(run("oil_heating", **base, end=40, heater_power=p)["time"], 7200, 1e-6)
    help_: dict[str, Any] = {"relief_pressure": 60 * BAR, "relief_flow": 20 * LPM}
    p = run("oil_heating", **base, end=40, time=[2, "h"], **help_, relief_from=15)["power_needed"]
    t = run("oil_heating", **base, end=40, heater_power=p, **help_, relief_from=15)["time"]
    close(t, 7200, 1e-6)
    assert run("oil_heating", **base, end=20, time=[9, "h"], **help_)["power_needed"] == 0


def test_heating_that_never_ends() -> None:
    base: dict[str, Any] = {"volume": 0.5, "surface": 10, "ambient": 0, "start": 10, "end": 50}
    r = run("oil_heating", **base, heater_power=5000)
    assert r["reached"] is False and r["time"] is None
    assert "more power" in warned("oil_heating", **base, heater_power=5000)
    assert run("oil_heating", **base, heater_power=5100)["reached"] is True
    windy = run("oil_heating", **base, heater_power=5100, k=20)
    assert windy["reached"] is False and windy["loss_at_end"] == 10000
    assert "end must be above" in bad("oil_heating", **{**base, "end": 10})
    assert "together" in bad("oil_heating", **base, relief_flow=1e-3)


def test_load_on_the_elements() -> None:
    p: dict[str, Any] = {
        "volume": 0.5,
        "surface": 6,
        "ambient": 10,
        "start": 10,
        "end": 30,
        "element_diameter": [50, "mm"],
        "element_length": [500, "mm"],
    }
    r = run("oil_heating", **p, heater_power=6000, elements=3)
    close(r["surface_load"], 2000 / (math.pi * 0.05 * 0.5))
    assert r["elements_least"] == 11  # 6000 W at 0.7 W/cm2 on 785.4 cm2
    close(r["power_each"], 2000)
    assert "burns the oil" in warned("oil_heating", **p, heater_power=6000, elements=10)
    free = run("oil_heating", **p, heater_power=6000)
    assert free["elements"] == 11 and free["surface_load"] < 7000
    assert "burns the oil" not in warned("oil_heating", **p, heater_power=6000)
    assert run("oil_heating", **p, heater_power=6000, oil_moves="yes")["elements"] == 4
    timed = run("oil_heating", **p, time=[2, "h"])
    close(timed["power_each"] * timed["elements"], timed["power_needed"])
    assert timed["elements"] == math.ceil(timed["power_needed"] / (7000 * math.pi * 0.025))


# ---------------------------------------------------------------- tank, pilot oil, terminals


def test_tank() -> None:
    p: dict[str, Any] = {
        "height": 0.9,
        "width": 1.5,
        "depth": 1.0,
        "wall": [5, "mm"],
        "free_top": 0.1,
        "free_side": [40, "mm"],
        "levels": [["min", 450], ["max", 750], ["nominal", 700]],
    }
    r = run("oil_tank", **p, nominal="nominal", swing=[100, "L"], pump_flow=[200, "L/min"])
    area = 1.45 * 0.95
    close(r["base_area"], area)
    close(r["volume"], area * 0.79)
    assert [x["name"] for x in r["levels"]] == ["max", "nominal", "min"]
    close(r["levels"][1]["volume"], area * 0.7)
    close(r["levels"][1]["below_previous"], area * 0.05)
    close(r["levels"][1]["share"], 0.7 / 0.79)
    assert r["levels"][0]["below_previous"] is None
    close(r["level_drop"], 0.1 / area)
    close(r["level_after"], 0.7 - 0.1 / area)
    close(r["rest_time"], area * 0.7 / (0.2 / 60))
    close(r["times_flow"], area * 700 / 200)
    close(r["outer_surface"], 2 * (0.9 * 2.5 + 1.5))
    first = run("oil_tank", **p, swing=[100, "L"])
    close(first["level_after"], 0.75 - 0.1 / area)
    assert "a larger tank" in warned("oil_tank", **p, nominal="nominal", swing=[350, "L"])
    assert "a larger tank" not in warned("oil_tank", **p, nominal="nominal", swing=[340, "L"])
    # the level max holds 1033 L: 5 times 206 L/min
    assert "For 5 times: 1050 L" in warned("oil_tank", **p, pump_flow=[210, "L/min"])
    assert "5-6 times" not in warned("oil_tank", **p, pump_flow=[205, "L/min"])
    plain = {k: v for k, v in p.items() if k != "levels"}
    close(run("oil_tank", **plain, pump_flow=[100, "L/min"])["times_flow"], area * 7.9)
    high = {**p, "levels": [["max", 800]]}
    assert "above the useful height" in warned("oil_tank", **high)
    assert "one of the levels" in bad("oil_tank", **p, nominal="x", swing=0.1)
    assert "Nothing is left" in bad("oil_tank", **{**p, "free_top": 1})


def test_swing_of_the_cylinders_enters_the_tank_with_its_unit() -> None:
    steps = [
        {
            "name": "cyl",
            "operation": "hydraulic_cylinders",
            "params": {"cylinders": [{"bore": 0.2, "rod": 0.14, "stroke": 1, "count": 2}]},
        },
        {
            "name": "tank",
            "operation": "oil_tank",
            "params": {"height": 1, "width": 1, "depth": 1, "swing": "$cyl.tank_swing"},
        },
    ]
    r = run("chain_run", steps=steps)
    close(r["steps"][1]["result"]["level_drop"], 2 * math.pi * 0.07**2)


def test_pilot_and_terminals() -> None:
    r = run("pilot_flow", volume=[6, "cm3"], time=[60, "ms"], valves=3)
    close(r["flow"], 18e-6 / 0.06)
    close(r["volume"], 18e-6)
    assert '"cm3"' in bad("pilot_flow", volume=6, time=0.05)
    devices = [["valve", 4, 6, 1], ["switch", 3, 2], ["probe", 2, 4, 1, 1]]
    r = run("terminal_strip", devices=devices)
    assert [d["terminals"] for d in r["devices"]] == [28, 6, 12]
    assert r["terminals"] == 46
    close(r["length"], 46 * 0.0051)
    close(r["devices"][0]["length"], 28 * 0.0051)
    r = run("terminal_strip", devices=devices, spare=0.25, pitch=[6, "mm"])
    assert r["terminals"] == 58  # 57.5
    close(r["length"], 0.348)
    assert "quantity" in bad("terminal_strip", devices=[["valve", 4]])


def test_default_values_and_ends_of_the_ranges() -> None:
    r = run("tube_select", Q=1e-3, v_max=5, p=1.8e7)
    close(r["tubes"][0]["bore"], 0.017)
    r = run("hydraulic_pump", Q=1e-3, n=[1500, "rpm"], p=[100, "bar"])
    close(r["displacement_needed"], 1e-3 / 25 / 0.95)
    close(r["power"], 1e4 / (0.95 * 0.92))
    r = run(
        "hydraulic_pump", Q=1e-3, n=[1500, "rpm"], p=[40, "bar"], curves={"a": [[0, 9], [40, 6]]}
    )
    close(r["curves"][0]["flow"], 6 * LPM)  # the last point of a curve is still good
    base: dict[str, Any] = {"volume": 0.5, "surface": 6, "ambient": 10, "start": 10, "end": 30}
    r = run("oil_heating", **base, heater_power=1200, relief_pressure=6e6, relief_flow=20 * LPM)
    close(r["balance_temperature"], 10 + 3200 / 60)
    one = {"element_diameter": 0.05, "element_length": 0.5}
    close(
        run("oil_heating", **base, heater_power=1200, elements=1, **one)["surface_load"],
        1200 / (math.pi * 0.025),
    )
    close(run("pilot_flow", volume=6e-6, time=0.06)["flow"], 1e-4)
    tank: dict[str, Any] = {"height": 0.5, "width": 1, "depth": 1}
    assert "above the useful" not in warned("oil_tank", **tank, levels=[["full", 500]])
    assert "above the useful" in warned("oil_tank", **tank, levels=[["full", 501]])


def test_messages_give_the_needed_bore() -> None:
    text = bad("tube_select", Q=1e-3, v_max=5, p=1.8e7, stock=[[10, 1]])
    assert "15.96 mm" in text and "180 bar" in text
    text = bad("hose_select", Q=1e-3, v_max=5, p=2e7, types=["1SN"])
    assert "15.96 mm" in text and "200 bar" in text


@pytest.mark.parametrize("hours", [0.5, 2, 8])
@pytest.mark.parametrize("air", [-10, 25, 60])
@pytest.mark.parametrize("on", [0, 20, 99])
def test_power_for_a_wanted_time_everywhere(hours: float, air: float, on: float) -> None:
    p: dict[str, Any] = {"volume": 0.3, "surface": 5, "ambient": air, "start": 5, "end": 45}
    p |= {"relief_pressure": 4e6, "relief_flow": 1e-4, "relief_from": on}
    power = run("oil_heating", **p, time=[hours, "h"])["power_needed"]
    if power:
        close(run("oil_heating", **p, heater_power=power)["time"], hours * 3600, 1e-6)
    else:
        assert run("oil_heating", **p)["time"] <= hours * 3600


def test_surface_from_the_sizes_of_the_tank_and_insulation() -> None:
    base: dict[str, Any] = {
        "volume": 0.5,
        "ambient": 10,
        "start": 10,
        "end": 40,
        "heater_power": 5e3,
    }
    size = [[800, "mm"], [1200, "mm"], [900, "mm"]]
    r = run("oil_heating", **base, tank=size, level=[500, "mm"])
    wet = 2 * 0.5 * 2.1 + 1.2 * 0.9
    close(r["surface"], wet)
    close(r["loss_at_end"], 10 * wet * 30)
    close(run("oil_heating", **base, tank=size)["surface"], 2 * 0.8 * 2.1 + 1.2 * 0.9)
    r = run("oil_heating", **base, tank=size, insulation=[19, "mm"], **{"lambda": 0.04})
    close(r["k"], 1 / (0.1 + 0.019 / 0.04))
    assert r["time"] < run("oil_heating", **base, tank=size)["time"]
    close(run("oil_heating", **base, tank=size, insulation=0.019)["k"], 1 / (0.1 + 0.019 / 0.038))
    assert "Give surface" in bad("oil_heating", **base)
    assert "Give surface" in bad("oil_heating", **base, tank=size, surface=3)
    assert "above the tank" in bad("oil_heating", **base, tank=size, level=0.9)
    assert "[height, width, depth]" in bad("oil_heating", **base, tank=[1, 2])


@pytest.mark.parametrize(
    ("area", "at_20", "at_30", "at_40"),
    [(0.89, 0.21, 0.32, 0.42), (2.12, 0.51, 0.76, 1.02), (5.4, 1.30, 1.94, 2.60)],
)
def test_heat_that_leaves_a_standard_tank(
    area: float, at_20: float, at_30: float, at_40: float
) -> None:
    """Table of the tanks of DIN 24336 in a hydraulics handbook, with 12 W/(m2 K)."""
    for rise, kw in ((20, at_20), (30, at_30), (40, at_40)):
        r = run("oil_heating", volume=0.1, surface=area, k=12, ambient=20, start=0, end=20 + rise)
        assert r["loss_at_end"] / 1000 == pytest.approx(kw, abs=0.011)
