"""Drawers (D122): the 4 largest tools are split by subject, at most 12 operations per tool.

Rule from an earlier assistant of the maintainer: 167 flat tools made the local model invent tool
names; 14 drawers took the right choice from 52% to 100%. The median split chosen on
10/12/2026: about 10 operations per drawer, 28 tools in all (8 per drawer gave 32, 12 gave 23).
"""

from __future__ import annotations

import json
import re

import anyio
import pytest

from oce_math_mcp import drawers, schemas
from oce_math_mcp.cli import main
from oce_math_mcp.drawers import DRAWERS, ENV, MAX_OPS
from oce_math_mcp.options import key_text
from oce_math_mcp.server import build_server
from oce_math_mcp.tools import eng_calc  # noqa: F401  (fills OPS)
from oce_math_mcp.tools.eng_base import OPS
from tests.conftest import ROOT, call

SPLIT = {"math_solve", "number_theory", "geom3d_calc", "eng_calc"}
SPEC_MD = (ROOT / "docs" / "spec" / "SPEC_OCE_MATH_MCP_V3.md").read_text(encoding="utf-8")
DOCS_JSON = ROOT / "docs" / "spec" / "oce_math_mcp_drawers.json"
PKG_JSON = ROOT / "src" / "oce_math_mcp" / "drawers.json"
REFERENCE_CHARS = 64_434  # earlier assistant's tools in production: 24 right answers out of 25


def _enum(tool: dict) -> list[str]:
    return tool["parameters"]["properties"].get("operation", {}).get("enum", [])


def test_every_operation_is_in_exactly_one_drawer() -> None:
    for parent in schemas.tool_names():
        enum = _enum(schemas.get_tool(parent))
        got = [op for d in DRAWERS if d.parent == parent for op in (d.ops or enum)]
        assert sorted(got) == sorted(enum), parent


def test_30_tools_and_the_4_split_parents_are_not_listed() -> None:
    names = [d.name for d in DRAWERS]
    assert (
        len(names) == len(set(names)) == 101
    )  # robotics: D124, cnc: D125, control_signals: D127, statistics: D128
    assert set(schemas.tool_names()) - set(names) == SPLIT
    assert {d.parent for d in DRAWERS if d.ops} == SPLIT


def test_no_tool_over_12_operations() -> None:
    assert MAX_OPS == 12
    assert max(len(_enum(t)) for t in drawers.build_all()) == MAX_OPS
    for t in drawers.build_all():
        assert len(_enum(t)) <= MAX_OPS, t["name"]


def test_split_drawers_hold_4_to_12_operations() -> None:
    sizes = sorted(len(d.ops) for d in DRAWERS if d.ops)
    assert (sizes[0], sizes[-1]) == (4, 12)  # the projects are 4 (D154)


def _spec_fields(op: str, props: set[str]) -> set[str]:
    """Fields of the spec rows of an operation: rows such as "| `gcd`, `lcm` | ..." count too."""
    rows = [
        ln
        for ln in SPEC_MD.splitlines()
        if ln.startswith("| `") and op in re.findall(r"`([a-z_0-9]+)`", ln.split("|")[1])
    ]
    assert rows, f"no spec row for {op}"
    found: set[str] = set()
    for row in rows:
        found |= set(re.findall(r"`([a-z_0-9]+)`", row.split("|")[2]))
    return found & props


@pytest.mark.parametrize("d", [d for d in DRAWERS if d.ops and d.parent != "eng_calc"])
def test_every_input_of_the_spec_is_a_field_of_the_drawer(d: drawers.Drawer) -> None:
    props = set(schemas.get_tool(d.parent)["parameters"]["properties"])
    fields = set(drawers.build(d)["parameters"]["properties"])
    for op in d.ops:
        missing = _spec_fields(op, props) - fields
        assert not missing, (d.name, op, missing)


def test_drawer_fields_are_fields_of_the_parent_in_the_same_order() -> None:
    for d in DRAWERS:
        parent = list(schemas.get_tool(d.parent)["parameters"]["properties"])
        mine = list(drawers.build(d)["parameters"]["properties"])
        assert mine == [k for k in parent if k in mine], d.name
        assert mine[0] == parent[0]


def test_eng_drawers_list_the_keys_of_every_operation() -> None:
    for t in drawers.build_all():
        if t["name"].startswith("eng_"):
            for op in _enum(t):
                assert f"{op}: {key_text(op, sorted(OPS[op][1]))}" in t["description"], op
                plain = re.sub(r" \([^()]*(?:\([^()]*\)[^()]*)*\)", "", t["description"])
                assert f"{op}: {', '.join(sorted(OPS[op][1]))}" in plain, op
            assert list(t["parameters"]["properties"]) == ["operation", "params"]


def test_whole_tools_keep_the_schema_of_the_contract() -> None:
    for d in DRAWERS:
        if not d.ops:
            assert drawers.build(d) == schemas.get_tool(d.name)


def test_drawers_json_is_the_build_byte_for_byte() -> None:
    text = drawers.dumps(drawers.build_all())
    assert PKG_JSON.read_text(encoding="utf-8") == text
    assert DOCS_JSON.read_bytes() == PKG_JSON.read_bytes()


def test_spec_markdown_has_the_drawer_table() -> None:
    start = SPEC_MD.index("<!-- DRAWERS-START -->")
    block = SPEC_MD[start : SPEC_MD.index("<!-- DRAWERS-END -->")]
    assert block == drawers.markdown_table()
    for d in DRAWERS:
        assert f"| `{d.name}` | `{d.parent}` |" in block


def test_levels_1_to_17_stay_below_the_reference_production_size() -> None:
    # The reference is the `tools` field of the real requests: OpenAI functions, compact JSON.
    # Measured on 10/12/2026: 48,658 characters for all drawers; 29,229 for the 10 classic tools.
    # D132: from level 18 on all drawers together go beyond it; the guard keeps levels 1-17 below,
    # and every level small, so that a client can list the levels it needs.
    from oce_math_mcp import levels

    names = levels.tool_names(tuple(range(1, 18)))
    assert names is not None
    tools = [{"type": "function", "function": t} for t in drawers.build_all() if t["name"] in names]
    assert len(json.dumps(tools, ensure_ascii=False)) <= REFERENCE_CHARS
    for lv in levels.LEVELS:
        assert levels.size((lv.number,)) <= 9_500, lv.number


def test_toolset_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(ENV, raising=False)
    assert drawers.toolset() == "drawers"
    assert drawers.listed_names() == [d.name for d in DRAWERS]
    monkeypatch.setenv(ENV, "classic")
    assert drawers.listed_names() == schemas.tool_names()
    monkeypatch.setenv(ENV, " drawers ")
    assert drawers.toolset() == "drawers"
    monkeypatch.setenv(ENV, "flat")
    with pytest.raises(ValueError, match="classic"):
        drawers.toolset()


@pytest.mark.parametrize("which", ["drawers", "classic"])
def test_server_lists_the_chosen_set(monkeypatch: pytest.MonkeyPatch, which: str) -> None:
    monkeypatch.setenv(ENV, which)
    tools = anyio.run(build_server(pool=None).list_tools)
    expected = drawers.listed_tools(which)
    assert [t.name for t in tools] == [t["name"] for t in expected]
    for got, want in zip(tools, expected, strict=True):
        assert got.input_schema == want["parameters"]
        assert got.description == want["description"]


@pytest.mark.parametrize("which", ["drawers", "classic"])
def test_dump_schemas_prints_the_chosen_set(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], which: str
) -> None:
    monkeypatch.setenv(ENV, which)
    assert main(["--dump-schemas", "--format", "openai"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert [t["function"]["name"] for t in out] == drawers.listed_names(which)
    assert out[0]["type"] == "function"


SAME = [
    ("number_primes", "number_theory", {"operation": "factorint", "n": 360}),
    ("number_integers", "number_theory", {"operation": "gcd", "values": [12, 18]}),
    ("math_calculus", "math_solve", {"operation": "diff", "expr": "x**3", "variables": ["x"]}),
    ("math_algebra", "math_solve", {"operation": "solve", "expr": "x**2 - 5*x + 6 = 0"}),
    (
        "geom3d_transforms",
        "geom3d_calc",
        {"operation": "angle_between", "v1": [1, 0, 0], "v2": [0, 1, 0]},
    ),
    (
        "eng_optics_waves",
        "eng_calc",
        {"operation": "geometric_optics", "params": {"mode": "mirror", "f": 0.1, "d_o": 0.3}},
    ),
]


@pytest.mark.parametrize(("drawer", "parent", "args"), SAME)
def test_a_drawer_gives_the_result_of_its_parent(drawer: str, parent: str, args: dict) -> None:
    a = call(drawer, **args)
    b = call(parent, **args)
    assert a["ok"] and b["ok"], (a["error"], b["error"])
    assert a["result"] == b["result"]
    assert a["tool"] == drawer and b["tool"] == parent
    assert a["operation"] == args["operation"]


def test_defaults_of_the_parent_still_apply() -> None:
    resp = call("math_calculus", operation="diff", expr="x**3", variables=["x"], show_steps=True)
    assert resp["ok"] and "steps" in resp["result"]


def test_operation_of_another_drawer_gets_the_name_of_that_drawer() -> None:
    resp = call("eng_fluids", operation="beam_calc", params={})
    assert resp["error"]["code"] == "INVALID_ARGUMENT"
    msg = resp["error"]["message"]
    assert "call tool 'eng_structures' with operation 'beam_calc'" in msg
    assert "Operations of 'eng_fluids': fluid_pipe, local_loss" in msg
    assert json.loads(resp["error"]["example"])["operation"] in drawers._BY_NAME["eng_fluids"].ops


def test_operation_of_a_whole_tool_gets_its_name() -> None:
    msg = call("math_calculus", operation="quad", expr="x")["error"]["message"]
    assert "call tool 'math_numeric' with operation 'quad'" in msg


def test_operation_in_two_tools_gets_both_names() -> None:
    msg = call("math_algebra", operation="diff", expr="x")["error"]["message"]
    assert "call tool 'math_calculus' or 'date_calc' with operation 'diff'" in msg


def test_unknown_operation_lists_only_the_operations_of_the_drawer() -> None:
    msg = call("math_calculus", operation="differentiate", expr="x")["error"]["message"]
    assert "Allowed values: diff, partial_diff, integrate" in msg
    assert "solve" not in msg


def test_field_of_the_parent_that_the_drawer_has_not_is_refused() -> None:
    resp = call("math_algebra", operation="solve", expr="x - 1", orbit="r")
    assert resp["error"]["code"] == "INVALID_ARGUMENT"
    msg = resp["error"]["message"]
    assert "Unknown field 'orbit'" in msg
    assert "Valid fields: operation, expr, variables" in msg
    assert "orbit" not in msg.split("Valid fields:")[1]


def test_missing_operation_and_wrong_type_are_refused_by_the_drawer() -> None:
    assert "Missing required field 'operation'" in call("number_primes", n=7)["error"]["message"]
    msg = call("number_modular", operation="crt", values=12, moduli=[3, 5])["error"]["message"]
    assert "The field 'values' must be of type array, not int." in msg


def test_unknown_tool_lists_the_listed_tools(monkeypatch: pytest.MonkeyPatch) -> None:
    from oce_math_mcp.dispatch import run_tool

    monkeypatch.delenv(ENV, raising=False)
    msg = run_tool("compute_it", {"expr": "1"})["error"]["message"]
    assert "Unknown tool 'compute_it'" in msg and "eng_structures" in msg
    assert "eng_calc" not in msg
    monkeypatch.setenv(ENV, "classic")
    msg = run_tool("compute_it", {"expr": "1"})["error"]["message"]
    assert "eng_calc" in msg and "eng_structures" not in msg


def test_classic_names_work_with_the_drawers_listed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(ENV, raising=False)
    resp = call(
        "eng_calc", operation="geometric_optics", params={"mode": "mirror", "f": 0.1, "d_o": 0.3}
    )
    assert resp["ok"] and abs(resp["result"]["d_i"] - 0.15) <= 1e-12


def test_examples_of_the_drawers_are_calls_of_the_drawer() -> None:
    for d in DRAWERS:
        ex = json.loads(drawers.example(d.name))
        if d.ops:
            assert ex["operation"] in d.ops, d.name
            assert ("params" in ex) == (d.parent == "eng_calc"), d.name
        else:
            assert drawers.example(d.name) == schemas.EXAMPLES[d.name]
