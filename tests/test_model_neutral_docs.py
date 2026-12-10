"""The server is for any language model that can call tools (D120).

The current documentation names no target model. A model name may appear only as an example
("for example", "such as") or as the model of a measured benchmark. DECISIONS.md and CHANGELOG.md
are history and are not checked.
"""

from __future__ import annotations

import re
import tomllib

import pytest

import oce_math_mcp
from tests.conftest import ROOT

MODEL_NAMES = re.compile(r"\b(qwen|llama|mistral|gemma|deepseek|gpt|claude)", re.IGNORECASE)
ALLOWED_CONTEXT = ("for example", "such as", "benchmark")
CURRENT_DOCS = ("README.md", "CLAUDE.md", "docs/spec/SPEC_OCE_MATH_MCP_V3.md")


def test_package_description_names_no_model() -> None:
    meta = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    description = meta["project"]["description"]
    assert not MODEL_NAMES.search(description), description
    assert "any" in description.lower()


def test_package_docstring_names_no_model() -> None:
    doc = oce_math_mcp.__doc__ or ""
    assert doc
    assert not MODEL_NAMES.search(doc), doc


@pytest.mark.parametrize("name", CURRENT_DOCS)
def test_qwen_only_as_example_or_benchmark(name: str) -> None:
    lines = (ROOT / name).read_text(encoding="utf-8").splitlines()
    bad = [
        f"{i}: {line}"
        for i, line in enumerate(lines, start=1)
        if "qwen" in line.lower() and not any(c in line.lower() for c in ALLOWED_CONTEXT)
    ]
    assert not bad, "\n".join(bad)


def test_readme_opening_is_for_any_model() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    opening = readme.split("## Why", 1)[0]
    assert "any language model" in opening
    assert "qwen" not in opening.lower()


def test_readme_says_cloud_assistants_can_use_it() -> None:
    # Not only local models: any AI with MCP access, cloud assistants included.
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    opening = readme.split("## Why", 1)[0]
    assert "any ai with mcp access" in opening.lower()
    for client in ("Claude Code", "Codex", "Gemini CLI"):
        assert client in opening, client


@pytest.mark.parametrize("name", ["README.md", "llms-install.md"])
def test_install_docs_cover_codex_and_gemini(name: str) -> None:
    text = (ROOT / name).read_text(encoding="utf-8")
    assert "[mcp_servers.oce-math]" in text  # Codex: ~/.codex/config.toml
    assert "~/.gemini/settings.json" in text  # Gemini CLI: mcpServers file
