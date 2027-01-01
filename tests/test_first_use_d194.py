"""What a model met when it used the server alone (D194): flat inputs, units in projects, impossible parts, cancelled calls."""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

import anyio
import pytest

from oce_math_mcp import auto
from oce_math_mcp.pool import Cancel, ComputePool
from oce_math_mcp.server import build_server
from oce_math_mcp.tools import eng_project, lean_check
from tests.conftest import call, ok

NEAR = pytest.approx


def calc(op: str, **params: Any) -> dict[str, Any]:
    r = call("calculate", operation=op, params=params)
    assert r["ok"], r["error"]
    return r["result"]


def project(key: str, **values: Any) -> dict[str, Any]:
    return call(
        "eng_calc",
        operation="project_run",
        params={"id": key, "values": values, "use_examples": "yes"},
    )


def steps(key: str, **values: Any) -> dict[str, Any]:
    r = project(key, **values)
    assert r["ok"], r["error"]
    return {s["name"]: s["result"] for s in r["result"]["steps"]}


# ---------------------------------------------------------------- automatic mode: every input inside params


def test_geometry_takes_flat_inputs() -> None:
    r = calc("section_properties", shape="rectangle", b=0.1, h=0.2)
    assert r["Ix"] == NEAR(0.1 * 0.2**3 / 12)
    assert r == calc("section_properties", params={"shape": "rectangle", "b": 0.1, "h": 0.2})
    direct = ok(
        "geom3d_calc",
        operation="section_properties",
        params={"shape": "rectangle", "b": 0.1, "h": 0.2},
    )
    assert r == direct


@pytest.mark.parametrize(
    ("op", "beside", "inside"),
    [
        ("rotate_point", {"v1": [1, 0, 0], "angles_deg": [90, 0, 0]}, {"sequence": "ZYX"}),
        (
            "point_line_distance",
            {"v1": [0, 3, 0]},
            {"line_point": [0, 0, 0], "line_dir": [1, 0, 0]},
        ),
        (
            "trajectory",
            {},
            {"profile": "cubic", "q0": 0, "q1": 1, "t_f": 2, "v0": 0.1, "v1": 0.2, "n_points": 3},
        ),
        ("pattern", {}, {"kind": "linear", "count": 3, "spacing": 5, "axis": [0, 1, 0]}),
        ("polygon_2d", {}, {"points": [[0, 0], [2, 0], [2, 1], [0, 1]]}),
        ("pcd_holes", {}, {"n": 4, "pcd_diameter": 50}),
        ("vec_ops", {"v1": [1, 2, 3], "v2": [3, 2, 1]}, {}),
    ],
)
def test_flat_and_nested_geometry_agree(op: str, beside: dict, inside: dict) -> None:
    nested = {"params": inside} if inside else {}
    direct = ok("geom3d_calc", operation=op, **beside, **nested)
    assert calc(op, **beside, **inside) == direct == calc(op, **beside, **nested)


def test_the_search_card_shows_the_flat_form() -> None:
    r = call("find_calculation", query="section_properties")["result"]["operations"][0]
    assert "params." not in r["params"] and calc("section_properties", **r["example"]["params"])


@pytest.mark.parametrize(
    "query",
    [
        "unit conversion",
        "convert pressure bar to pascal",
        "tonne-force to newtons",
        "convert units",
        "horsepower in kW",
    ],
)
def test_conversions_are_found(query: str) -> None:
    r = call("find_calculation", query=query)["result"]["operations"][0]
    assert r["operation"] == "math_eval" and "unit_convert" in json.dumps(r["example"])


@pytest.mark.parametrize(
    "query",
    ["hardness conversion HRC to HB", "convert colour RGB to Lab", "bar of steel in bending"],
)
def test_other_conversions_keep_their_operation(query: str) -> None:
    assert (
        call("find_calculation", query=query)["result"]["operations"][0]["operation"] != "math_eval"
    )


def test_conversion_said_in_words_gets_the_right_call() -> None:
    e = call("math_eval", expr="250 bar in Pa")["error"]
    assert ok("math_eval", expr=e["example"])["float"] == 25e6
    weight = call("math_eval", expr="unit_convert(20, 't', 'N')")["error"]
    assert "weight" in weight["message"]
    assert ok("math_eval", expr=weight["example"])["float"] == NEAR(20000 * 9.80665)
    assert call("math_eval", expr="2 apples in Pa")["error"]["example"] != "2"


# ---------------------------------------------------------------- units in the inputs of a project


def test_a_project_reads_units_also_in_its_formulas() -> None:
    plain = steps("hydraulic_press", force=196000, p=25e6, stroke=0.15)
    assert plain == steps("hydraulic_press", force=[196, "kN"], p="250 bar", stroke=[150, "mm"])


def test_every_input_accepts_its_own_unit() -> None:
    """The unit named in each question is understood, and the pair gives the same answer as the bare number."""
    checked = 0
    for key, x in eng_project.projects().items():
        pairs = {
            i["name"]: [i["example"], u]
            for i in x["inputs"]
            if isinstance(i["example"], int | float)
            and (u := eng_project._asked_unit(i)) is not None
        }
        for name, pair in pairs.items():
            i = next(i for i in x["inputs"] if i["name"] == name)
            assert eng_project._read(i, pair) == pair[0], (key, name)
            checked += 1
    assert checked > 700


def test_wrong_quantities_are_named_with_the_weight() -> None:
    e = project("hydraulic_press", force=[20, "t"])["error"]["message"]
    assert "'force'" in e and "wants N" in e and "196133 N" in e
    e = project("crane_beam", load=[14709.975, "N"])["error"]["message"]
    assert "1500 kg" in e
    assert "'force'" in project("hydraulic_press", force=[2, "m"])["error"]["message"]


def test_temperatures_percent_and_plain_numbers() -> None:
    warm = {"name": "T", "ask": "water, C", "example": 20}
    assert eng_project._read(warm, [68, "F"]) == NEAR(20)
    assert eng_project._read(warm, [293.15, "K"]) == NEAR(20)
    share = {"name": "s", "ask": "efficiency", "example": 0.5}
    assert eng_project._read(share, [30, "%"]) == NEAR(0.3)
    with pytest.raises(Exception, match="number alone"):
        eng_project._read(share, [3, "m"])
    with pytest.raises(Exception, match="in K"):
        eng_project._read({"name": "d", "ask": "rise, K", "example": 20}, [20, "C"])
    assert eng_project._read({"name": "b", "ask": "distances, m", "example": [1, 2]}, [3, 4]) == [
        3,
        4,
    ]


def test_flue_gas_in_celsius_is_not_taken_for_kelvin() -> None:
    x = next(
        (k, i)
        for k, p in eng_project.projects().items()
        for i in p["inputs"]
        if i["name"] == "gas" and i["ask"].endswith("C")
    )
    assert project(x[0], gas=220)["ok"]


# ---------------------------------------------------------------- steps that ignored the user


def test_the_battery_of_the_quadcopter_is_the_one_given() -> None:
    s = steps("quadcopter", battery=[120, "Wh"], V=22.2)
    assert s["cell"]["pack_voltage"] == NEAR(22.2) and s["cell"]["pack_energy_kwh"] == NEAR(0.12)
    assert s["cell"]["current"] == NEAR(4 * s["amp"]["float"])


def test_hot_water_follows_the_people_and_the_temperatures() -> None:
    a, b = steps("solar_hot_water"), steps("solar_hot_water", use=100, hot=50, cold=15)
    assert a["need"]["Q"] == NEAR(200 * 4186 * 35) and b["need"]["Q"] == NEAR(100 * 4186 * 35)


def test_other_steps_now_use_the_inputs() -> None:
    assert steps("sheet_box", lot=10)["cost"] != steps("sheet_box")["cost"]
    assert steps("pneumatic_gripper", scan=0.05)["plc"] != steps("pneumatic_gripper")["plc"]
    s = steps("temperature_sensor")
    assert s["source"]["float"] == NEAR(1 / (1 / s["ntc"]["R"] + 1 / 10000))
    bike = steps("electric_bike")
    assert bike["reserve"]["float"] == NEAR(bike["motor"]["point"]["rpm"] / bike["rpm"]["float"])


def test_steps_with_typical_values_are_declared() -> None:
    w = " ".join(project("home_energy_plan")["warnings"])
    assert "typical values, not the user's: stream, stove" in w
    assert "typical values" not in " ".join(project("quadcopter")["warnings"])


def test_a_standing_propeller_has_no_efficiency() -> None:
    p = {"mode": "coefficients", "K_T": 0.1, "K_Q": 0.01, "n": [5000, "rpm"], "D": 0.25, "rho": 1.2}
    assert "0 %" not in call("eng_calc", operation="propeller", params=p)["formatted"]
    assert (
        "efficiency" in call("eng_calc", operation="propeller", params={**p, "v": 5})["formatted"]
    )


# ---------------------------------------------------------------- parts that cannot be made

COOLER: dict[str, Any] = json.loads(
    (Path(__file__).parent / "examples_v053.json").read_text(encoding="utf-8")
)["shell_tube_exchanger"][0]


def eng(op: str, params: dict[str, Any]) -> dict[str, Any]:
    return call("eng_calc", operation=op, params=params)


def test_tubes_must_fit_in_the_shell() -> None:
    e = eng("shell_tube_exchanger", {**COOLER, "tubes": 5000, "shell_diameter": 0.1})["error"]
    assert "do not fit" in e["message"]
    free = eng("shell_tube_exchanger", {**COOLER, "tubes": 400})["result"]
    same = {**COOLER, "tubes": 400, "shell_diameter": free["shell_diameter"]}
    assert eng("shell_tube_exchanger", same)["ok"]  # the shell that the operation itself proposes
    tight = eng("shell_tube_exchanger", {**same, "shell_diameter": free["shell_diameter"] * 0.96})
    assert tight["ok"]  # tables of tube counts differ by a few per cent
    assert not eng(
        "shell_tube_exchanger", {**same, "shell_diameter": free["shell_diameter"] * 0.9}
    )["ok"]
    wide = eng("shell_tube_exchanger", {**COOLER, "tubes": 8, "shell_diameter": 2.0})
    assert any("pass" in w and "smaller shell" in w for w in wide["warnings"])
    assert not any("smaller shell" in w for w in eng("shell_tube_exchanger", same)["warnings"])
    assert (
        "longer than the tubes"
        in eng("shell_tube_exchanger", {**COOLER, "baffle_spacing": 10})["error"]["message"]
    )


def test_a_saturated_magnet_is_not_ok() -> None:
    p = {"pole_area": 4e-4, "gap": 1e-4, "core_length": 0.1}
    r = eng("electromagnet", {**p, "force": 5000})
    assert r["result"]["ok"] is False and r["formatted"].startswith("NOT possible")
    top = r["result"]["force_at_B_max"]
    assert top == NEAR((1.5 / 1.2) ** 2 * 4e-4 / (4e-7 * math.pi))
    edge = eng("electromagnet", {**p, "force": top * 0.999})["result"]
    assert edge["ok"] is True and edge["B_core"] < 1.5
    assert eng("electromagnet", {**p, "force": top * 1.001})["result"]["ok"] is False


def test_the_collar_enters_the_efficiency_of_a_screw() -> None:
    p = {"mode": "leadscrew", "F": 1000, "d_m": 0.02, "l": 0.004, "mu": 0.15}
    alone = eng("friction", p)
    both = eng("friction", {**p, "mu_c": 0.1, "d_c": 0.03})
    r = both["result"]
    assert "efficiency_total" not in alone["result"]
    assert r["efficiency"] == alone["result"]["efficiency"]
    # work out over work in, for one turn
    assert r["efficiency_total"] == NEAR(1000 * 0.004 / (2 * math.pi * r["T_raise_total"]))
    assert "collar" in both["formatted"] and "collar" not in alone["formatted"]


# ---------------------------------------------------------------- safety and processes


@pytest.mark.parametrize(
    "code",
    [
        'example : (include_str "/etc/hostname").length = 3 := by decide',
        "example : Nat := by_elab return .lit (.natVal 1)",
        "example : Nat := eval% 1 + 1",
        "simproc_decl boom (_) := fun _ => pure .continue",
        "dsimproc_decl boom (_) := fun _ => pure .continue",
    ],
)
def test_lean_cannot_read_files_or_run_code(code: str) -> None:
    with pytest.raises(Exception, match="forbidden"):
        lean_check.check_source(code)


def test_huge_integers_are_refused_at_once() -> None:
    for expr in ("factorial(10**6)", "fibonacci(10**7)"):
        t0 = time.perf_counter()
        r = call("math_eval", expr=expr)
        assert r["error"]["code"] == "LIMIT_EXCEEDED" and time.perf_counter() - t0 < 1
    assert ok("math_eval", expr="factorial(50000)/factorial(49999)")["float"] == 50000
    assert ok("math_eval", expr="fibonacci(90)")["value"].replace(",", "") == "2880067194370816120"


# The sandbox stops it by itself after about 10 s: the tests below must see the end well before.
LOOP = {"code": "x = 0\nwhile True:\n    x += 1"}


def test_a_cancelled_call_frees_its_process() -> None:
    pool = ComputePool(size=1, timeout_s=30)
    try:
        assert pool.call("math_eval", {"expr": "1+1"})["ok"]
        stop = Cancel()
        t = threading.Thread(target=pool.call, args=("python_sandbox", LOOP, stop))
        t.start()
        time.sleep(1)
        t0 = time.perf_counter()
        stop.cancel()
        t.join(4)
        assert not t.is_alive()
        assert pool.call("math_eval", {"expr": "2+2"})["ok"] and time.perf_counter() - t0 < 20
        assert pool.call("math_eval", {"expr": "2+2"}, stop)["error"]["code"] == "UNAVAILABLE"
        assert pool.call("math_eval", {"expr": "3+3"})["ok"]  # the free process went back
    finally:
        pool.close()


def test_the_server_passes_the_cancellation_on() -> None:
    pool = ComputePool(size=1, timeout_s=30)
    try:
        assert pool.call("math_eval", {"expr": "1+1"})["ok"]
        server = build_server(pool)
        busy = list(pool._all)

        async def go() -> float:
            with anyio.move_on_after(1):
                await server.call_tool("python_sandbox", LOOP)
            t0 = time.perf_counter()
            while any(w.proc.poll() is None for w in busy) and time.perf_counter() - t0 < 6:
                await anyio.sleep(0.05)
            spent = time.perf_counter() - t0
            assert not (await server.call_tool("math_eval", {"expr": "2+2"})).is_error
            return spent

        assert anyio.run(go) < 4
    finally:
        pool.close()


@pytest.mark.skipif(
    sys.platform == "win32", reason="Windows ends the processes with the Job Object"
)
def test_a_busy_process_does_not_outlive_the_server() -> None:
    code = (
        "import threading, time\n"
        "from oce_math_mcp.pool import ComputePool\n"
        "p = ComputePool(size=1, timeout_s=60)\n"
        "p.call('math_eval', {'expr': '1'})\n"
        "print(next(iter(p._all)).proc.pid, flush=True)\n"
        f"threading.Thread(target=p.call, args=('python_sandbox', {LOOP!r})).start()\n"
        "time.sleep(60)\n"
    )
    server = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True)
    assert server.stdout is not None
    worker = int(server.stdout.readline())
    time.sleep(1)
    assert Path(f"/proc/{worker}").exists() or os.name != "posix"
    server.kill()
    server.wait(5)
    end = time.time() + 4

    def alive() -> bool:
        try:
            os.kill(worker, 0)
        except ProcessLookupError:
            return False
        stat = Path(f"/proc/{worker}/stat")
        return not (stat.exists() and stat.read_text().rsplit(")", 1)[1].split()[0] == "Z")

    while alive() and time.time() < end:
        time.sleep(0.2)
    assert not alive()


def test_every_geometry_operation_has_a_known_form() -> None:
    table = auto.catalogue()
    assert sum(e["tool"] == "geom3d_calc" for e in table.values()) >= 30
