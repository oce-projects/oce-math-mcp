"""Automatic choice of the tools (D175): find_calculation and calculate."""

from __future__ import annotations

import json
from typing import Any

import pytest

from oce_math_mcp import auto, drawers, schemas
from oce_math_mcp.tools import eng_calc  # noqa: F401  (fills OPS)
from oce_math_mcp.tools.eng_base import OPS
from tests.conftest import ROOT, call

QUERIES = json.loads((ROOT / "tests/search_queries.json").read_text(encoding="utf-8"))


def find(query: str, **more: Any) -> dict[str, Any]:
    r = call("find_calculation", query=query, **more)
    assert r["ok"], r
    return r


def names(query: str, **more: Any) -> list[str]:
    return [o["operation"] for o in find(query, **more)["result"]["operations"]]


def test_auto_lists_three_tools_in_few_characters(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OCE_MATH_TOOLSET", "auto")
    monkeypatch.delenv("OCE_MATH_LEVELS", raising=False)
    listed = drawers.listed_tools()
    assert [t["name"] for t in listed] == ["find_calculation", "calculate", "math_eval"]
    small = len(json.dumps(listed, ensure_ascii=False))
    assert small < 6000 < len(json.dumps(drawers.listed_tools("drawers"), ensure_ascii=False)) / 30


def test_the_catalogue_has_every_operation_with_a_plain_text() -> None:
    table = auto.catalogue()
    assert set(OPS) <= set(table)
    for d in drawers.DRAWERS:
        ops = d.ops or schemas.get_tool(d.parent)["parameters"]["properties"].get(
            "operation", {}
        ).get("enum", [d.name])
        assert set(ops) <= set(table), d.name
    assert all(len(e["what"]) > 10 for e in table.values())


def test_the_catalogue_is_the_generated_one() -> None:
    examples: dict[str, Any] = {}
    for f in sorted((ROOT / "tests").glob("examples_v*.json")):
        examples |= json.loads(f.read_text(encoding="utf-8"))
    spec = (ROOT / "docs/spec/SPEC_OCE_MATH_MCP_V3.md").read_text(encoding="utf-8")
    assert auto.dumps(auto.build(spec, examples)) == (
        ROOT / "src/oce_math_mcp/catalogue.json"
    ).read_text(encoding="utf-8")


@pytest.mark.parametrize("group", ["tuned", "held_out"])
def test_search_finds_the_operation_among_the_first_four(group: str) -> None:
    """At the first run, before any word was added for them, 38 of the 40 held-out queries were found (33 in the first place)."""
    hits = [want in names(q) for q, want in QUERIES[group]]
    assert sum(hits) >= len(hits) - 2, [
        q for (q, _), h in zip(QUERIES[group], hits, strict=True) if not h
    ]


def test_every_example_runs_through_calculate_with_the_same_answer() -> None:
    n = 0
    for op, e in auto.catalogue().items():
        if "example" not in e or op in {"project_run", "chain_run"}:
            continue
        r = call("calculate", operation=op, params=e["example"])
        assert r["ok"] and r["tool"] == "calculate" and r["operation"] == op, r
        if e["tool"] != "eng_calc":
            continue
        same = call("eng_calc", operation=op, params=e["example"])
        assert r["result"] == same["result"] and r["units"] == same["units"]
        n += 1
    assert n > 200


def test_calculate_reaches_the_other_tools() -> None:
    assert "2" in json.dumps(
        call("calculate", operation="solve", params={"expr": "x**2 - 4 = 0"})["result"]
    )
    assert (
        call("calculate", operation="gcd", params={"a": 12, "b": 18})["ok"]
        or call("calculate", operation="factorint", params={"n": 12})["ok"]
    )
    assert (
        call(
            "calculate",
            operation="age",
            params={"birth_date": "2000-01-01", "ref_date": "2020-01-01"},
        )["result"]["years"]
        == 20
    )
    assert call("calculate", operation="math_eval", params={"expr": "2+2"})["result"][
        "value"
    ].startswith("4")
    text = '{"bore": [54, "mm"], "p": [60, "bar"]}'
    assert call("calculate", operation="piston_pin", params=text)["ok"]  # an object sent as text


def test_errors_teach_the_next_call() -> None:
    r = call("calculate", operation="piston_pim", params={})
    assert (
        not r["ok"]
        and "Unknown operation" in r["error"]["message"]
        and "find_calculation" in r["error"]["message"]
    )
    r = call("calculate", operation="connecting_rods", params={})
    assert "connecting_rod" in r["error"]["message"]
    r = call("calculate", operation="piston_pin", bore=54)
    assert "inside params: move bore" in r["error"]["message"]
    r = call("calculate", operation="piston_pin", params={})
    assert not r["ok"] and json.loads(r["error"]["example"])["operation"] == "piston_pin"
    assert "params" in json.loads(r["error"]["example"])
    assert (
        not call("calculate", params={})["ok"]
        and not call("calculate", operation="solve", params=[1])["ok"]
    )
    for bad in (
        {},
        {"query": "  "},
        {"query": 5},
        {"query": "beam", "count": 0},
        {"query": "beam", "count": 11},
        {"query": "beam", "count": True},
    ):
        assert not call("find_calculation", **bad)["ok"], bad


def test_find_gives_what_is_needed_to_call() -> None:
    r = find("rod of a two-stroke engine")["result"]
    card = next(o for o in r["operations"] if o["operation"] == "connecting_rod")
    assert "reciprocating_mass" in card["params"] and card["example"]["params"]["rod"] == [
        105,
        "mm",
    ]
    assert call("calculate", **card["example"])["ok"]
    assert len(names("beam", count=2)) == 2 and names("piston_pin", count=1) == [
        "piston_pin"
    ] == names("Piston pin", count=1)
    assert len(json.dumps(find("deflection of a beam")["result"])) < 8000


def test_a_whole_machine_gets_a_guided_project() -> None:
    r = find("photovoltaic system for a house")
    assert (
        "home_solar" in [p["id"] for p in r["result"]["projects"]]
        and "project_guide" in r["formatted"]
    )
    guide = call("calculate", operation="project_guide", params={"id": "home_solar"})
    assert guide["ok"] and guide["result"]


def test_subjects_open_like_a_level() -> None:
    r = call("find_calculation", subject="engine_design")["result"]
    assert set(r["operations"]) == set(
        next(d.ops for d in drawers.DRAWERS if d.name == "engine_design")
    )
    bad = call("find_calculation", subject="cooking")
    assert not bad["ok"] and "engine_design" in bad["error"]["message"]
    none = call("find_calculation", query="zzzz qqqq")
    assert (
        none["ok"]
        and none["result"]["operations"] == []
        and "engine_design" in none["result"]["subjects"]
        and none["warnings"]
    )


def test_the_search_reads_english_and_says_so() -> None:
    """The repo has no other language: a query in another language finds nothing, and the answer tells to translate it."""
    r = call("find_calculation", query="kolbenring")
    assert r["ok"] and r["result"]["operations"] == [] and "translate" in r["warnings"][0]
    assert "English" in json.dumps(auto.TOOLS[0]) and "English" in auto.INSTRUCTIONS


def test_the_server_speaks_the_automatic_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    import anyio

    from oce_math_mcp.server import build_server

    monkeypatch.setenv("OCE_MATH_TOOLSET", "auto")
    server = build_server(None)
    listed = anyio.run(server.list_tools)
    assert [t.name for t in listed] == ["find_calculation", "calculate", "math_eval"]
    assert "never compute in your head" in (server.instructions or "")
    answer = anyio.run(
        server.call_tool, "calculate", {"operation": "piston_rings", "params": {"bore": [54, "mm"]}}
    )
    assert not answer.is_error and answer.structured_content and answer.structured_content["ok"]


def test_without_the_mode_nothing_changes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OCE_MATH_TOOLSET", raising=False)
    monkeypatch.delenv("OCE_MATH_LEVELS", raising=False)
    assert "calculate" not in drawers.listed_names() and len(drawers.listed_names()) == len(
        drawers.DRAWERS
    )
