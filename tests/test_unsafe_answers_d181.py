"""D181: answers of 0.45.0 that were wrong or silent on the unsafe side."""

from __future__ import annotations

import ast
import math
import re
from typing import Any

import pytest

from oce_math_mcp.tools import eng_calc  # noqa: F401  (fills OPS)
from oce_math_mcp.tools.eng_base import OPS
from tests.conftest import ROOT, call

# IFA Report 2/2017e, chapter 8: category, MTTFd of a channel (years), DCavg, PFHd printed in the report
PUBLISHED = [
    ("1", 100, None, 1.1e-6),
    ("2", 32, 0.61, 1.9e-6),
    ("2", 72.3, 0.60, 7.6e-7),
    ("2", 94, 0.93, 2.5e-7),
    ("2", 100, 0.93, 2.3e-7),
    ("2", 100, 0.60, 5.3e-7),
    ("3", 35, 0.63, 5.2e-7),
    ("3", 64, 0.98, 4.4e-8),
    ("3", 68.9, 0.62, 1.8e-7),
    ("3", 70, 0.662, 1.6e-7),
    ("3", 72, 0.65, 1.5e-7),
    ("3", 75, 0.765, 1.1e-7),
    ("3", 82, 0.95, 4.3e-8),
    ("3", 84, 0.99, 3.0e-8),
    ("3", 88, 0.73, 9.4e-8),
    ("3", 88, 0.86, 6.2e-8),
    ("3", 98.2, 0.698, 8.5e-8),
    ("3", 100, 0.90, 4.3e-8),
    ("4", 31.4, 0.986, 9.7e-8),
    ("4", 41, 0.99, 6.7e-8),
    ("4", 100, 0.99, 2.5e-8),
    ("4", 289, 0.99, 8.1e-9),
]


def full(operation: str, tool: str = "eng_calc", **params: Any) -> dict[str, Any]:
    return call(tool, operation=operation, params=params)


def run(operation: str, **params: Any) -> dict[str, Any]:
    answer = full(operation, **params)
    assert answer["ok"], answer
    return answer["result"]


def warned(operation: str, **params: Any) -> str:
    return " ".join(full(operation, **params)["warnings"])


def bad(operation: str, **params: Any) -> str:
    answer = full(operation, **params)
    assert not answer["ok"], answer
    return answer["error"]["message"]


def near(x: float, rel: float = 1e-9) -> Any:
    return pytest.approx(x, rel=rel, abs=0)


# ---------------------------------------------------------------- safety_function


@pytest.mark.parametrize(("category", "years", "dc", "pfh"), PUBLISHED)
def test_category_against_the_published_examples(
    category: str, years: float, dc: float | None, pfh: float
) -> None:
    more = {} if dc is None else {"dc": dc, "ccf_score": 65}
    got = run("safety_function", category=category, mttf_d=years, **more)["pfh_d"]
    assert 0.98 * pfh < got < 1.08 * pfh  # two printed digits; never clearly below


def test_category_b_and_the_test_channel_of_category_2() -> None:
    b = run("safety_function", category="B", mttf_d=365)
    assert b["mttf_d_used"] == 27 and b["pfh_d"] == near(4.2e-6, 0.01)
    assert b["performance_level"] == "b"
    # 75 years with a test channel of 32.3 years count as 64.5 years: 8.7e-7 in the report
    q = {"category": "2", "mttf_d": 75, "dc": 0.6, "ccf_score": 85}
    assert run("safety_function", mttf_d_test=32.3, **q)["pfh_d"] == near(8.7e-7, 0.02)
    assert run("safety_function", mttf_d_test=60, **q) == run("safety_function", **q)
    assert "half" in warned("safety_function", **q)
    assert "half" not in warned("safety_function", mttf_d_test=60, **q)


def test_one_channel_never_reaches_level_e() -> None:
    """The error of 0.45.0: one channel, 500 years, DC 0.99, level e "reached"."""
    q = {"channels": 1, "mttf_d": 500, "dc": 0.99, "required": "e"}
    r = run("safety_function", **q)
    assert r["reached"] is None and r["performance_level"] is None
    assert r["pfh_range"] == "e"
    assert "category" in full("safety_function", **q)["formatted"]
    for category, best in (("B", "b"), ("1", "c"), ("2", "d")):
        more = {"dc": 0.99, "ccf_score": 100} if category == "2" else {}
        out = run("safety_function", category=category, mttf_d=500, required="e", **more)
        assert out["performance_level"] == best and out["reached"] is False
    out = run("safety_function", category="3", mttf_d=500, dc=0.95, ccf_score=65, required="e")
    assert out["reached"] is True and out["mttf_d_used"] == 100
    four = {"category": "4", "dc": 0.99, "ccf_score": 65}
    assert run("safety_function", mttf_d=9000, **four)["mttf_d_used"] == 2500


def test_a_number_that_fails_is_enough_to_say_no() -> None:
    r = run("safety_function", channels=1, mttf_d=20, required="d")
    assert r["reached"] is False and r["performance_level"] is None


def test_two_different_channels_become_one_value() -> None:
    q = {"category": "3", "dc": 0.9, "ccf_score": 65}
    r = run("safety_function", mttf_d=100, mttf_d_2=20, **q)
    assert r["mttf_d_used"] == near(2 / 3 * (120 - 1 / (1 / 100 + 1 / 20)))
    # each channel is cut at 100 years before the mean
    assert run("safety_function", mttf_d=900, mttf_d_2=20, **q) == r


def test_what_a_category_asks_for() -> None:
    assert "0.6" in bad("safety_function", category="3", mttf_d=50, dc=0.5, ccf_score=65)
    assert "0.99" in bad("safety_function", category="4", mttf_d=50, dc=0.9, ccf_score=65)
    assert "30 years" in bad("safety_function", category="1", mttf_d=20)
    assert "30 years" in bad("safety_function", category="4", mttf_d=20, dc=0.99, ccf_score=65)
    assert "3 years" in bad("safety_function", category="3", mttf_d=2, dc=0.9, ccf_score=65)
    assert "channels" in bad(
        "safety_function", category="3", channels=1, mttf_d=50, dc=0.9, ccf_score=65
    )
    assert "channels" in bad("safety_function", category="1", channels=2, mttf_d=50)
    assert "beta" in bad("safety_function", category="1", mttf_d=50, beta=0.05)
    # tolerance of five points on the diagnostic coverage, said in a warning
    near_limit = {"category": "4", "mttf_d": 50, "dc": 0.96, "ccf_score": 65}
    assert run("safety_function", **near_limit)["performance_level"] == "e"
    assert "tolerance" in warned("safety_function", **near_limit)


def test_common_causes_decide_too() -> None:
    q = {"category": "3", "mttf_d": 80, "dc": 0.9, "required": "d"}
    assert run("safety_function", **q)["reached"] is None
    assert "ccf_score" in full("safety_function", **q)["formatted"]
    low = run("safety_function", ccf_score=60, **q)
    assert low["reached"] is False and low["performance_level"] is None
    assert run("safety_function", ccf_score=65, **q)["reached"] is True


def test_mission_time_above_twenty_years() -> None:
    """The report adds 15 % for every five years above 20: the model stays below that."""
    q = {"category": "3", "mttf_d": 60, "dc": 0.6, "ccf_score": 65}
    base = run("safety_function", **q)["pfh_d"]
    assert run("safety_function", mission_time=10, **q)["pfh_d"] == base
    longer = run("safety_function", mission_time=25, **q)["pfh_d"]
    assert longer == near(1.15 * base)
    one = {"category": "1", "mttf_d": 60}
    assert run("safety_function", mission_time=40, **one) == run("safety_function", **one)


def test_a_chain_is_not_better_than_its_worst_part() -> None:
    parts = {"pfh_parts": [3e-8, 1e-8, 5e-9]}
    r = run("safety_function", required="d", **parts)
    assert r["reached"] is None and r["pfh_range"] == "e"
    r = run("safety_function", pl_parts=["d", "e", "e"], required="e", **parts)
    assert r["performance_level"] == "d" and r["reached"] is False
    assert run("safety_function", pl_parts=["d", "e", "e"], required="d", **parts)["reached"]
    # the number can be worse than every part
    r = run("safety_function", pfh_parts=[9e-7, 9e-7], pl_parts=["d", "d"])
    assert r["performance_level"] == "c"
    assert "one level" in bad("safety_function", pl_parts=["d"], **parts)
    assert "a, b, c, d or e" in bad("safety_function", pfh_parts=[1e-8], pl_parts=["f"])


# ---------------------------------------------------------------- the other answers


def test_hydrogen_of_the_filler_changes_the_preheat() -> None:
    """EN 1011-2 method B: Tp = 697 CET + 160 tanh(d/35) + 62 HD^0.35 + (53 CET - 32) Q - 328."""
    q = {
        "U": 25,
        "I": 200,
        "speed": 0.004,
        "efficiency": 0.8,
        "composition": {"C": 0.18, "Mn": 1.4},
        "thickness": [30, "mm"],
    }
    heat, cet = 1.0, 0.32
    for hd in (3, 5, 15):
        want = 697 * cet + 160 * math.tanh(30 / 35) + 62 * hd**0.35 + (53 * cet - 32) * heat - 328
        assert run("welding_heat", HD=hd, **q)["preheat_needed"] == near(want)
    assert run("welding_heat", **q) == run("welding_heat", HD=5, **q)
    assert "HD" in warned("welding_heat", **q) and "HD" not in warned("welding_heat", HD=5, **q)
    assert "1 to 20" in warned("welding_heat", HD=25, **q)
    assert "10 to 90 mm" in warned("welding_heat", HD=5, **{**q, "thickness": [5, "mm"]})


def test_steel_needed_says_how_deep_the_neutral_axis_is() -> None:
    q = {"b": 0.3, "d": 0.45, "f_ck": 25e6, "f_yk": 450e6}
    for m, deep in ((100e3, False), (260e3, True)):
        r = run("concrete_section", M=m, **q)
        x = r["x_over_d_needed"]
        assert 0.8 * x * 0.3 * 0.45 * r["f_cd"] == near(r["A_s_required"] * r["f_yd"])
        assert (x > 0.45) is deep
        assert ("above 0.45" in warned("concrete_section", M=m, **q)) is deep
    assert run("concrete_section", M=900e3, **q)["x_over_d_needed"] is None


def test_a_ramp_that_is_too_steep_is_said() -> None:
    q = {"height": 0.5, "run": 3, "max_slope": 0.08}
    r = run("stairs_ramp", **q)
    assert r["ramp_length"] == near(math.hypot(0.5, 3)) and r["slope_allowed"] is False
    assert r["ramp_length_needed"] == near(math.hypot(0.5, 6.25))
    assert "steeper" in warned("stairs_ramp", **q)
    fine = {**q, "run": 6.25}
    assert run("stairs_ramp", **fine)["slope_allowed"] is True
    assert "steeper" not in warned("stairs_ramp", **fine)
    alone = run("stairs_ramp", height=0.5, max_slope=0.08)
    assert alone["ramp_length"] == near(math.hypot(0.5, 6.25)) and "slope_allowed" not in alone


def test_the_two_forces_of_a_cutter_agree() -> None:
    cut = {"depth": [2, "mm"], "width": [2, "mm"], "feed_per_tooth": [0.02, "mm"]}
    force = run(
        "milling_force",
        material="aluminium",
        tool_d=[6, "mm"],
        teeth=1,
        n=[18000, "rpm"],
        kc11=700,
        mc=0.25,
        **cut,
    )["force_peak"]
    q = {"d": [6, "mm"], "overhang": [20, "mm"], "ap": [2, "mm"], "fz": [0.02, "mm"]}
    assert run("tool_deflection", kc=[700, "MPa"], mc=0.25, width=[2, "mm"], **q)["force"] == near(
        force
    )
    # without the width the chip is as thick as the feed: more force, safe side
    slot = run("tool_deflection", kc=[700, "MPa"], mc=0.25, **q)["force"]
    assert slot == near(700 * 2 * 0.02**0.75) and slot > force
    # beyond half the diameter the thickest chip is the whole feed
    assert run("tool_deflection", kc=[700, "MPa"], mc=0.25, width=[5, "mm"], **q)["force"] == near(
        slot
    )
    assert "thin chip" in warned("tool_deflection", kc=[700, "MPa"], **q)
    assert "thin chip" not in warned("tool_deflection", kc=[700, "MPa"], mc=0.25, **q)
    assert "thin chip" not in warned("tool_deflection", d=0.006, overhang=0.02, F=50)
    assert "diameter" in bad("tool_deflection", kc=7e8, mc=0.25, width=[7, "mm"], **q)
    assert "mc" in bad("tool_deflection", kc=7e8, mc=1.0, **q)


def test_assumed_pressure_of_a_mold_is_said() -> None:
    assert "40 MPa" in warned("injection_molding", projected_area=[100, "cm2"])
    known = {"projected_area": [100, "cm2"], "cavity_pressure": [40, "MPa"]}
    assert "40 MPa" not in warned("injection_molding", **known)


def test_life_factor_of_a_bearing_is_at_most_one() -> None:
    q = {"C": 30000, "P": 3000, "type": "ball"}
    assert "90 %" in bad("bearing_life", a1=5, **q)
    assert run("bearing_life", a1=1, **q)["L10"] == near(1e9)
    assert run("bearing_life", a1=0.64, **q)["L_na"] == near(0.64e9)


def solid(**params: Any) -> dict[str, Any]:
    answer = full("composite_properties", "geom3d_calc", **params)
    assert answer["ok"], answer
    return answer["result"]


def test_inertia_of_joined_solids() -> None:
    """Two halves make the whole box; a hole takes away its own inertia."""
    whole = solid(parts=[{"shape": "box", "size": [4, 2, 6]}])
    halves = solid(
        parts=[
            {"shape": "box", "size": [1, 2, 6]},
            {"shape": "box", "size": [3, 2, 6], "position": [1, 0, 0]},
        ]
    )
    v = 48
    want = [v * (4 + 36) / 12, v * (16 + 36) / 12, v * (16 + 4) / 12]
    for got in (whole["inertia"], halves["inertia"]):
        for i in range(3):
            for j in range(3):
                assert got[i][j] == pytest.approx(want[i] if i == j else 0, abs=1e-9)
    tube = solid(
        parts=[
            {"shape": "cylinder", "radius": 5, "height": 8},
            {"shape": "cylinder", "radius": 3, "height": 8, "op": "subtract"},
        ],
        density=7850,
        length_unit="mm",
    )
    mass = 7850 * math.pi * 16 * 8e-9
    assert tube["mass"] == near(mass)
    assert tube["inertia"][2][2] == near(mass * (25 + 9) / 2 * 1e-6)


def test_products_of_inertia_have_the_sign_of_the_tensor() -> None:
    """Two spheres on the diagonal of x and y: Ixy = -sum(V x y)."""
    a = {"shape": "sphere", "radius": 1}
    got = solid(parts=[{**a, "position": [3, 3, 0]}, {**a, "position": [-3, -3, 0]}])
    v = 4 / 3 * math.pi
    assert got["inertia"][0][1] == near(-2 * v * 9) and got["inertia"][1][0] == near(-2 * v * 9)
    assert got["inertia"][2][2] == near(2 * v * (0.4 + 18))


def test_small_solids_keep_their_inertia() -> None:
    """A steel ball of 1 mm had an inertia of 0.0 kg m2: rounded to 12 decimals."""
    q = {"shape": "sphere", "radius": 0.5, "density": 7850, "length_unit": "mm"}
    r = full("solid_properties", "geom3d_calc", **q)["result"]
    mass = 7850 * 4 / 3 * math.pi * 0.5**3 * 1e-9
    assert r["mass"] == near(mass)
    assert r["inertia"][0][0] == near(0.4 * mass * 0.25e-6) and r["inertia"][0][1] == 0
    square = full("section_properties", "geom3d_calc", shape="rectangle", b=1e-3, h=2e-3)["result"]
    assert square["Ix"] == near(1e-3 * 8e-9 / 12) and square["area"] == near(2e-6)
    flat = full("polygon_2d", "geom3d_calc", points=[[0, 0], [1e-3, 0], [1e-3, 1e-3], [0, 1e-3]])[
        "result"
    ]
    assert flat["area"] == near(1e-6)


def _keys_never_read() -> list[str]:
    """Keys that an operation declares and that neither its function nor what it calls reads."""
    trees = [ast.parse(f.read_text(encoding="utf-8")) for f in (ROOT / "src").rglob("eng_*.py")]
    functions: dict[str, list[ast.FunctionDef | ast.ClassDef]] = {}
    for tree in trees:
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef | ast.ClassDef):
                functions.setdefault(node.name, []).append(node)
    constants = {
        target.id: node.value
        for tree in trees
        for node in tree.body
        if isinstance(node, ast.Assign | ast.AnnAssign) and node.value is not None
        for target in (node.targets if isinstance(node, ast.Assign) else [node.target])
        if isinstance(target, ast.Name)
    }

    def patterns(start: ast.FunctionDef | ast.ClassDef) -> tuple[set[str], list[str]]:
        seen: set[str] = set()
        words: set[str] = set()
        shapes: list[str] = []
        todo: list[ast.AST] = list(start.body)
        while todo:
            for node in ast.walk(todo.pop()):
                if isinstance(node, ast.Constant) and isinstance(node.value, str):
                    words.add(node.value)
                elif isinstance(node, ast.JoinedStr):
                    shape = "".join(
                        re.escape(str(v.value)) if isinstance(v, ast.Constant) else ".+"
                        for v in node.values
                    )
                    if len(shape) > 2 and len(shape) < 30:
                        shapes.append(shape)
                elif (
                    isinstance(node, ast.BinOp)
                    and isinstance(node.op, ast.Add)
                    and isinstance(node.left, ast.Constant)
                    and isinstance(node.left.value, str)
                ):  # "C_" + name
                    shapes.append(re.escape(node.left.value) + ".+")
                elif isinstance(node, ast.Name) and node.id not in seen:
                    seen.add(node.id)
                    todo += functions.get(node.id, [])
                    todo += [constants[node.id]] if node.id in constants else []
        return words, shapes

    lost = []
    for nodes in functions.values():
        for fn in nodes:
            for deco in fn.decorator_list:
                if not (isinstance(deco, ast.Call) and getattr(deco.func, "id", "") == "op"):
                    continue
                name = ast.literal_eval(deco.args[0])
                if name not in OPS:
                    continue
                words, shapes = patterns(fn)
                lost += [
                    f"{name}.{key}"
                    for key in sorted(OPS[name][1])
                    if key not in words and not any(re.fullmatch(s, key) for s in shapes)
                ]
    return sorted(lost)


def test_every_accepted_key_is_used() -> None:
    """A key that is accepted and ignored makes the reader believe that it counts."""
    built = {"distribution_distance.p", "distribution_distance.q"}  # read as f"{k}" or in a loop
    left = [k for k in _keys_never_read() if k not in built and "psychrometrics." not in k]
    assert left == []


@pytest.mark.parametrize(
    ("operation", "key", "params"),
    [
        ("concrete_section", "N", {"b": 0.3, "d": 0.45, "f_ck": 25e6, "f_yk": 450e6, "M": 1e5}),
        ("welding_heat", "max_hardness", {"composition": {"C": 0.2}}),
        ("rain_runoff", "roof_area", {"surfaces": [[250, 0.95]], "intensity": 120}),
        ("vehicle_cornering", "lean", {"radius": 50, "mu": 0.9}),
    ],
)
def test_data_that_would_be_ignored_are_refused(
    operation: str, key: str, params: dict[str, Any]
) -> None:
    run(operation, **params)
    assert key in bad(operation, **{key: 5}, **params)
