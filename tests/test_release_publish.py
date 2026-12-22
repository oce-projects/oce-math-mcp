"""The About box, the topics and the release notes (tools/release/publish_github.py).

The About box of GitHub is easy to forget: it lives in docs/github_about.json and these tests fail
when its numbers drift from the code.
"""

from __future__ import annotations

import importlib.util
import json
import re
import tomllib
from pathlib import Path

import pytest

from oce_math_mcp import levels

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "publish_github", ROOT / "tools" / "release" / "publish_github.py"
)
assert _spec is not None and _spec.loader is not None
pub = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pub)


def _operations() -> int:
    contract = json.loads(
        (ROOT / "docs" / "spec" / "oce_math_mcp_tools.json").read_text(encoding="utf-8")
    )
    tools = contract["tools"] if isinstance(contract, dict) else contract
    return sum(
        len(t["parameters"]["properties"].get("operation", {}).get("enum", [])) for t in tools
    )


def test_about_box_is_valid_and_current() -> None:
    about = pub.load_about(ROOT / "docs" / "github_about.json")
    assert (
        f"{_operations()} deterministic operations in {len(levels.LEVELS)} levels"
        in about["description"]
    )


def test_package_keywords_are_topics() -> None:
    meta = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    topics = set(
        json.loads((ROOT / "docs" / "github_about.json").read_text(encoding="utf-8"))["topics"]
    )
    assert set(meta["keywords"]) <= topics


@pytest.mark.parametrize(
    ("about", "msg"),
    [
        ({"description": "x" * 351, "topics": []}, "350"),
        ({"description": "ok", "topics": ["Bad_Topic"]}, "not valid"),
        ({"description": "ok", "topics": [f"t{i}" for i in range(21)]}, "at most 20"),
        ({"description": "ok", "topics": ["a", "a"]}, "no repeats"),
    ],
)
def test_about_box_limits(tmp_path: Path, about: dict, msg: str) -> None:
    f = tmp_path / "about.json"
    f.write_text(json.dumps(about), encoding="utf-8")
    with pytest.raises(ValueError, match=msg):
        pub.load_about(f)


def test_release_notes_take_the_new_sections_only() -> None:
    version = (ROOT / "VERSION").read_text().strip()
    notes = pub.release_notes(ROOT, version, "0.5.0")
    heads = re.findall(r"(?m)^### (\d+\.\d+\.\d+)", notes)
    assert heads[0] == version and heads[-1] == "0.6.0" and "0.5.0" not in heads
    assert notes.startswith(
        f"# oce-math-mcp {version}"
    )  # the intro of docs/releases/<version>.md comes first
    assert len(notes) < 125_000  # GitHub limit of a release body


def test_tags_and_plan() -> None:
    tags = pub.tags_to_push(
        ["v0.4.0", "v0.5.0", "v0.6.0", "v0.10.0", "v0.9.0", "old-main-0.2.0", "v0.21.0"],
        "0.5.0",
        "0.20.2",
    )
    assert tags == ["v0.6.0", "v0.9.0", "v0.10.0"]
    about = {"description": "d", "homepage": "", "topics": ["mcp"]}
    cmds = pub.plan("0.20.2", "0.5.0", tags, about, "o/r", "origin", "notes.md")
    assert cmds[0][-3:] == ["push", "origin", "main"] and cmds[1][-3:] == tags
    assert ["gh", "api", "-X", "PUT", "repos/o/r/topics", "--input", "-"] in cmds
    assert cmds[-1][:4] == ["gh", "release", "create", "v0.20.2"] and "--latest" in cmds[-1]
    assert all(
        "--tags" not in c and "--force" not in c for c in cmds
    )  # never push every tag or rewrite history
