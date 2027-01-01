"""The numbers written by hand in the documents follow the code: tools, levels, operations."""

from __future__ import annotations

import json
import re

import pytest

from oce_math_mcp import drawers, levels
from tests.conftest import ROOT

SPEC = "docs/spec/SPEC_OCE_MATH_MCP_V3.md"
DOCS = ("README.md", "CLAUDE.md", "CONTRIBUTING.md", "llms-install.md", SPEC)
N_DRAWERS = len(drawers.DRAWERS)
N_LEVELS = len(levels.LEVELS)


def _text(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def _operations(file: str) -> dict[str, int]:
    """Operations of every tool of a schema file (0 for a tool without `operation`)."""
    tools = json.loads(_text(f"src/oce_math_mcp/{file}"))
    return {
        t["name"]: len(t["parameters"]["properties"].get("operation", {}).get("enum", ()))
        for t in tools
    }


@pytest.mark.parametrize("name", DOCS)
def test_numbers_of_drawers_and_levels(name: str) -> None:
    text = _text(name)
    # "all 42" of the level table and "tools": 42 of the self-check report went stale unseen.
    counts = re.findall(r"\b(?:the|lists the|sees|all) (\d{2,}) drawers", text)
    counts += re.findall(r"\| all (\d+) \|", text)
    counts += re.findall(r'"tools": (\d+)', text)
    counts += re.findall(r"\*\*(\d+) tools\*\*", text)
    counts += re.findall(r'"(\d+) tools"', text)
    assert {int(n) for n in counts} <= {N_DRAWERS}, counts
    found = re.findall(r"(\d+) (?:numbered )?levels\b", text)
    assert {int(n) for n in found} <= {N_LEVELS}, found


def test_readme_operations_of_every_tool() -> None:
    readme = _text("README.md")
    for name, count in _operations("drawers.json").items():
        row = re.search(rf"^\| `{name}` \|.*\| ([^|]+) \|$", readme, re.M)
        assert row, name
        if count:
            assert row[1] == str(count), name


def test_operations_of_the_largest_tools() -> None:
    ops = _operations("tools.json")
    assert f"Lean 4 and {ops['eng_calc']} engineering" in _text("README.md")
    spec = _text(SPEC)
    assert f"engineering formulas ({ops['eng_calc']} operations)" in spec
    for name in ("eng_calc", "math_solve", "number_theory", "geom3d_calc"):
        children = sum(d.parent == name for d in drawers.DRAWERS)
        assert f"| `{name}` | {ops[name]} | {children} |" in spec, name


@pytest.mark.parametrize(
    "name", [*DOCS, "CITATION.cff", "pyproject.toml", "docs/github_about.json"]
)
def test_numbers_of_operations_and_projects(name: str) -> None:
    """D194: 116 projects and 688 operations stayed in five places for eight versions."""
    text = _text(name)
    total = sum(_operations("tools.json").values())
    plans = len(json.loads(_text("src/oce_math_mcp/data/projects.json")))
    found = re.findall(r"\b(\d+) \[?guided projects\b", text)
    assert {int(n) for n in found} <= {plans}, found
    found = re.findall(r"\b(\d+) deterministic operations|any of the (\d+) operations", text)
    assert {int(a or b) for a, b in found} <= {total}, found


def test_security_policy_names_no_old_version() -> None:
    assert not re.search(r"\b0\.\d+\.x\b", _text("SECURITY.md"))


def test_every_drawer_operation_is_implemented_in_the_spec_text() -> None:
    spec = _text(SPEC)
    assert "in phase 2" not in spec
    assert "wait for phase 2" not in spec
