"""Chains of calculations, guided projects (D154) and the calculations shared by many trades (D155)."""

from __future__ import annotations

import json
import math
import re

import numpy as np
import pytest

from oce_math_mcp.tools.eng_project import projects
from tests.conftest import ROOT, call, ok

EXAMPLES = json.loads((ROOT / "tests" / "examples_v036.json").read_text(encoding="utf-8"))


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"], resp
    return resp["error"]["message"]


@pytest.mark.parametrize("name", sorted(EXAMPLES))
def test_the_example_of_every_new_operation_answers(name: str) -> None:
    for params in EXAMPLES[name]:
        resp = call("eng_calc", operation=name, params=params)
        assert resp["ok"], resp["error"]
        assert (resp["formula_used"] and resp["formatted"]) or name.startswith("project_")


# ---------------------------------------------------------------- the chain

PIPE = {
    "name": "pipe",
    "operation": "fluid_pipe",
    "params": {"D": 0.04, "L": 60, "Q": 0.001, "rho": 1000, "mu": 0.001, "eps": 1e-5},
}


def test_a_result_enters_the_next_step() -> None:
    pump = {"mode": "power", "Q": 0.001, "H": "$pipe.h_friction", "rho": 1000, "eta": 0.5}
    out = run(
        "chain_run", steps=[PIPE, {"name": "pump", "operation": "pump_system", "params": pump}]
    )
    head = run("fluid_pipe", **PIPE["params"])["h_friction"]
    alone = run("pump_system", **{**pump, "H": head})
    assert out["count"] == 2
    assert out["steps"][1]["result"] == alone
    assert out["steps"][1]["received"] == ["$pipe.h_friction"]


def test_the_unit_travels_with_the_result() -> None:
    """A pressure drop cannot be used as a head: the receiving operation sees Pa and refuses."""
    pump = {"mode": "power", "Q": 0.001, "H": "$pipe.dp_friction", "rho": 1000, "eta": 0.5}
    text = bad(
        "chain_run", steps=[PIPE, {"name": "pump", "operation": "pump_system", "params": pump}]
    )
    assert "stopped at step 'pump'" in text and "length" in text
    assert "[pipe] Re = 31,831" in text


def test_other_tools_lists_and_nested_values() -> None:
    steps = [
        {
            "name": "a",
            "tool": "math_eval",
            "params": {"expr": "2*k", "variables": {"k": 3}, "exact_mode": "float"},
        },
        {"name": "b", "operation": "duty_cycle", "params": {"segments": [["$a.float", 1], [0, 1]]}},
        {
            "name": "c",
            "tool": "geom3d_measure",
            "operation": "section_properties",
            "params": {"params": {"shape": "circle", "D": "$b.mean"}},
        },
    ]
    out = run("chain_run", steps=steps)
    assert out["steps"][1]["result"]["mean"] == 3
    assert out["steps"][2]["result"]["area"] == pytest.approx(math.pi * 9 / 4)


@pytest.mark.parametrize(
    ("steps", "words"),
    [
        ([], "1 to 40"),
        ([{"tool": "python_sandbox", "params": {"code": "1"}}], "cannot be a step"),
        ([{"tool": "lean_check", "params": {}}], "cannot be a step"),
        ([{"operation": "chain_run", "params": {"steps": []}}], "cannot be a step"),
        ([{"tool": "projects", "operation": "project_run", "params": {}}], "cannot be a step"),
        ([{"name": "a", "operation": "rlc_filter", "params": {"R": "$b.x"}}], "not before it"),
        ([{"name": "in", "operation": "rlc_filter"}], "reserved"),
        ([PIPE, PIPE], "must be new"),
        (
            [PIPE, {"operation": "duty_cycle", "params": {"segments": "$pipe.nothing"}}],
            "Available: A, v",
        ),
        (
            [PIPE, {"operation": "duty_cycle", "params": {"segments": "$pipe.v+1"}}],
            "not a reference",
        ),
        ([{"tool": "nothing", "operation": "x", "params": {}}], "Unknown tool"),
        ([{"operation": "x", "extra": 1}], "an object with name"),
    ],
)
def test_refusals(steps: list, words: str) -> None:
    assert words in bad("chain_run", steps=steps)


def test_a_reference_is_never_an_expression() -> None:
    for text in ("$pipe.__class__", "$pipe.v.real", "$pipe", "$pipe.v()", "$pipe[0]"):
        steps = [PIPE, {"operation": "duty_cycle", "params": {"segments": text}}]
        assert "eng_calc" not in bad("chain_run", steps=steps)


# ---------------------------------------------------------------- the projects


@pytest.mark.parametrize("key", sorted(projects()))
def test_every_project_reaches_its_end(key: str) -> None:
    resp = call("eng_calc", operation="project_run", params={"id": key, "use_examples": "yes"})
    assert resp["ok"], resp["error"]["message"]
    x = projects()[key]
    assert resp["result"]["count"] == len(x["steps"]) >= 2
    used = json.dumps(x["steps"])
    for i in x["inputs"]:
        assert f"$in.{i['name']}" in used, f"{key}: input {i['name']} is never used"
    assert set(x) <= {
        "id",
        "title",
        "profession",
        "goal",
        "inputs",
        "steps",
        "not_covered",
        "checked_against",
        "design_rules",
    }
    assert all(s.get("why") for s in x["steps"]), key


def test_a_hundred_projects_in_ten_trades() -> None:
    out = run("project_list")
    assert out["count"] >= 100 and len(out["professions"]) == 10
    for trade in out["professions"]:
        assert run("project_list", profession=trade)["count"] >= 10
    assert "engine_50cc" in [x["id"] for x in run("project_list", search="engine")["projects"]]


def test_the_engine_is_consistent_along_the_chain() -> None:
    """The mean torque of the crank gives back the work of the gas: a result crossed three steps unchanged."""
    out = run("project_run", id="engine_50cc", use_examples="yes")
    step = {s["name"]: s["result"] for s in out["steps"]}
    assert step["crank"]["mean_torque"] * 4 * math.pi == pytest.approx(
        step["gas"]["indicated_work"], rel=0.01
    )
    assert step["power"]["torque"] < step["crank"]["mean_torque"]  # friction and pumping
    small = run("project_run", id="engine_50cc", use_examples="yes", values={"stroke": 0.03})
    assert small["steps"][1]["result"]["displacement"] < step["power"]["displacement"]


def test_search_finds_words_not_pieces_of_words() -> None:
    """Seen with a local model: "muro di sostegno" matched the "di" of audio and radio and hid the retaining wall."""
    first = run("project_list", search="retaining wall")["projects"][0]["id"]
    assert first == "retaining_wall"
    assert run("project_list", search="a pump for my well")["projects"][0]["id"] == "well_pump"
    resp = call("eng_calc", operation="project_list", params={"search": "muro di sostegno"})
    assert resp["result"]["count"] == len(projects()) and "whole list" in resp["warnings"][0]


def test_missing_inputs_are_asked_not_guessed() -> None:
    text = bad("project_run", id="well_pump", values={"Q": 0.001})
    assert "do not guess" in text and "D: inner diameter" in text and " Q:" not in text
    assert "Unknown inputs: flow" in bad("project_run", id="well_pump", values={"flow": 1})
    assert "well_pump" in bad("project_guide", id="pump")


def test_examples_are_declared() -> None:
    resp = call(
        "eng_calc", operation="project_run", params={"id": "well_pump", "use_examples": "yes"}
    )
    assert any("EXAMPLE values" in w for w in resp["warnings"])


# ---------------------------------------------------------------- shared calculations


def test_operating_point() -> None:
    out = run(
        "operating_point",
        curve_1={"coefficients": [40, 0, -2]},
        curve_2={"coefficients": [10, 0, 1]},
        x_max=10,
    )
    assert out["x"] == pytest.approx(math.sqrt(10), rel=1e-12)
    assert out["y"] == pytest.approx(20, rel=1e-12)
    two = run(
        "operating_point",
        curve_1={"points": [[0, 0], [1, 2], [2, 0]]},
        curve_2={"coefficients": [1]},
    )
    assert [p[0] for p in two["points"]] == pytest.approx([0.5, 1.5])
    assert "do not meet" in bad(
        "operating_point", curve_1={"coefficients": [5]}, curve_2={"coefficients": [1]}, x_max=3
    )
    assert "x_max" in bad(
        "operating_point", curve_1={"coefficients": [5]}, curve_2={"coefficients": [1]}
    )


def test_duty_cycle_against_a_sampled_signal() -> None:
    seg = [[3.0, 2], [1.0, 5], [0.0, 3]]
    x = np.repeat([3.0, 1.0, 0.0], [2000, 5000, 3000])
    out = run("duty_cycle", segments=seg, exponent=10 / 3, capacity=22)
    assert out["mean"] == pytest.approx(x.mean())
    assert out["rms"] == pytest.approx(np.sqrt((x**2).mean()))
    assert out["equivalent"] == pytest.approx((x ** (10 / 3)).mean() ** 0.3)
    assert out["runtime_hours"] == pytest.approx(20)


def test_load_combinations_by_hand() -> None:
    acts = [
        {"value": 8, "psi0": 0.7, "psi1": 0.5, "psi2": 0.3},
        {"value": 3, "psi0": 0.5, "psi1": 0.2, "psi2": 0},
    ]
    out = run("load_combinations", permanent=12, variable=acts, accidental=5)
    assert out["ultimate_max"] == pytest.approx(1.35 * 12 + 1.5 * (8 + 0.5 * 3))
    assert out["ultimate_min"] == pytest.approx(12)
    assert out["characteristic"] == pytest.approx(12 + 8 + 1.5)
    assert out["frequent"] == pytest.approx(12 + 4)
    assert out["quasi_permanent"] == pytest.approx(14.4)
    assert out["accidental"] == pytest.approx(19.4)
    up = run(
        "load_combinations",
        permanent=10,
        variable=[{"value": -20, "psi0": 0.6, "psi1": 0.2, "psi2": 0}],
    )
    assert up["ultimate_min"] == pytest.approx(10 - 30)
    assert up["ultimate_max"] == pytest.approx(13.5)


def test_part_cost_balances() -> None:
    out = run(
        "part_cost",
        cycle_time=360,
        setup_time=3600,
        lot=10,
        machine_rate=50,
        material_mass=2,
        material_price=3,
        scrap_rate=0.2,
        margin=0.5,
    )
    assert out["unit_cost"] == pytest.approx((6 + 5) / 0.8 + 5)
    assert out["price"] == pytest.approx(2 * out["unit_cost"])
    assert out["material"] + out["machining"] + out["setup"] + out["scrap"] == pytest.approx(
        out["unit_cost"]
    )


def test_thermal_rise_against_a_simulation() -> None:
    p, r, c, dt = 60.0, 1.2, 900.0, 0.05
    out = run(
        "thermal_rise",
        power=p,
        resistance=r,
        capacity=c,
        ambient=20,
        time=600,
        on_time=120,
        off_time=240,
        limit=80,
    )
    t = 0.0
    for _ in range(int(600 / dt)):
        t += dt * (p - t / r) / c
    assert out["temperature"] == pytest.approx(20 + t, abs=0.01)
    t, high = 0.0, 0.0
    for k in range(int(20 * 360 / dt)):
        on = (k * dt) % 360 < 120
        t += dt * ((p if on else 0.0) - t / r) / c
        high = max(high, t) if k * dt > 19 * 360 else 0.0
    assert out["peak_temperature"] == pytest.approx(20 + high, abs=0.05)
    assert run(
        "thermal_rise",
        power=60,
        resistance=1.2,
        capacity=900,
        ambient=20,
        time=out["time_to_limit"],
    )["temperature"] == pytest.approx(80)
    assert (
        run("thermal_rise", power=10, resistance=1, capacity=9, limit=80)["time_to_limit"] is None
    )


def test_stiffness_and_motor() -> None:
    out = run(
        "stiffness_chain",
        stiffnesses={"a": 2e6, "b": [2, "N/um"]},
        springs_parallel={"c": 5e5, "d": 5e5},
        force=100,
        mass=1,
    )
    assert out["stiffness"] == pytest.approx(5e5)
    assert out["weakest"] == "parallel" and out["shares"]["parallel"] == pytest.approx(0.5)
    assert out["deflection"] == pytest.approx(2e-4)
    seg = [
        {"time": 1, "speed_start": 0, "speed_end": 10, "torque": 1},
        {"time": 1, "speed_start": 10, "speed_end": 0, "torque": 1},
    ]
    m = run(
        "motor_selection",
        segments=seg,
        load_inertia=0.5,
        motor_inertia=0.01,
        ratio=2,
        efficiency=0.8,
        rated_torque=2,
    )
    # accelerating 6 N m at the load, braking -4 N m: the friction of the gear helps the motor
    assert m["torques"] == pytest.approx([6 / 2 / 0.8 + 0.2, -4 / 2 * 0.8 - 0.2])
    assert m["rms_torque"] == pytest.approx(math.sqrt((3.95**2 + 1.8**2) / 2))
    assert m["checks"] == {"rated_torque": False}


def test_cost_estimate() -> None:
    out = run("cost_estimate", items=[["a", 10, 5], ["b", 1, 100]], contingency=0.1, vat=0.22)
    assert out["total"] == pytest.approx(150 * 1.1 * 1.22)
    assert out["largest"] == "b"


def test_the_page_of_the_projects_is_up_to_date() -> None:
    import runpy

    page = runpy.run_path(str(ROOT / "tools/docs/projects_page.py"))["page"]
    text = page()
    assert (ROOT / "docs/PROJECTS.md").read_text(encoding="utf-8") == text
    assert text.count("\n### `") == text.count("\n| [`") == len(projects())


def _readme_calls() -> list[dict]:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    blocks = [json.loads(b) for b in re.findall(r"```json\n(.*?)```", text, re.S)]
    return [b for b in blocks if "operation" in b]


def test_the_examples_of_the_readme_run() -> None:
    """A call copied from the README must work, and the numbers printed under it must be its results."""
    assert all(call("projects", **c)["ok"] for c in _readme_calls())
    calls = {c["operation"]: call("projects", **c) for c in _readme_calls()}
    assert set(calls) == {"project_run", "chain_run"}
    assert all(r["ok"] for r in calls.values()), calls
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    text = calls["project_run"]["formatted"]
    for number in ("810 Nm", "168.856 MPa", "38.102 kN", "31.49 %", "60.032 kN", "22 anchors"):
        assert number in readme and number in text, number
    assert "1146.3 N/m2" in readme and "1146.3 N/m2" in text


def test_the_params_of_the_projects_in_the_readme() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for op, keys in (("project_guide", ["id"]), ("project_run", ["id", "values"])):
        row = re.search(rf"^\| `{op}` \| ([^|]+) \|", readme, re.M)
        assert row and re.findall(r"`(\w+)`", row[1]) == keys
        assert all(f"`{k}`" in row[1] for k in keys)
