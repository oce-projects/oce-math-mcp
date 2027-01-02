"""D220: the documents for AI agents and the installation follow the code."""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
from types import ModuleType

import pytest

from oce_math_mcp import auto, drawers, schemas
from oce_math_mcp.cli import main
from oce_math_mcp.dispatch import run_tool
from tests.conftest import ROOT

LEVELS_WITHOUT_EXAMPLE = {"lean_check"}  # it needs Lean 4


def _text(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def _script(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location("page", ROOT / name)
    assert spec and spec.loader
    found = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(found)
    return found


def test_pages_of_the_operations_are_the_generated_ones() -> None:
    pages = _script("tools/docs/operations_pages.py").pages()
    assert {f.name for f in (ROOT / "docs/operations").iterdir()} == set(pages)
    for name, text in pages.items():
        assert _text(f"docs/operations/{name}") == text, "run tools/docs/operations_pages.py"


def test_every_operation_of_every_tool_has_its_entry() -> None:
    text = "".join(f.read_text(encoding="utf-8") for f in (ROOT / "docs/operations").iterdir())
    sections = dict(re.findall(r"(?ms)^## `(\w+)`\n(.*?)(?=^## |\Z)", text))
    for d in drawers.DRAWERS:
        schema = schemas.get_tool(d.parent)["parameters"]["properties"]
        names = d.ops or schema.get("operation", {}).get("enum", (d.name,))
        assert set(re.findall(r"(?m)^### `(\w+)`", sections[d.name])) == set(names), d.name


def test_every_operation_has_an_example_and_its_keys() -> None:
    table = auto.catalogue()
    assert {k for k, e in table.items() if "example" not in e} == LEVELS_WITHOUT_EXAMPLE
    assert not [k for k, e in table.items() if not e["keys"]]


def test_calls_of_the_guide_run() -> None:
    blocks = re.findall(r"```json\n(.*?)\n```", _text("docs/AGENT_GUIDE.md"), re.S)
    assert len(blocks) >= 7
    for b in blocks:
        call = json.loads(b)
        answer = run_tool(call["name"], call["arguments"])
        assert answer["ok"], (b, answer["error"])
        if call["arguments"].get("operation") == "beam_calc":
            assert answer["result"]["M_max"] == pytest.approx(5000 * 2 / 4)


def test_guide_explains_every_field_and_error_code() -> None:
    guide = _text("docs/AGENT_GUIDE.md")
    for field in run_tool("math_eval", {"expr": "1"}):
        assert f"`{field}`" in guide, field
    source = "".join(f.read_text(encoding="utf-8") for f in (ROOT / "src").rglob("*.py"))
    codes = set(re.findall(r'(?:ToolError|build_error)\([^()"]*"([A-Z]+_?[A-Z]+)"', source))
    assert {"INVALID_ARGUMENT", "TIMEOUT"} <= codes
    assert not [c for c in codes if f"`{c}`" not in guide], codes


@pytest.mark.parametrize(
    "name",
    ["README.md", "AGENTS.md", "llms-install.md", "llms.txt", "docs/AGENT_GUIDE.md", "CONTRIBUTING.md", "docs/RELEASING.md"],
)  # fmt: skip
def test_links_and_paths_exist(name: str) -> None:
    text = _text(name)
    base = (ROOT / name).parent
    for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", text):
        assert (base / link).exists(), link
    for path in re.findall(r"oce-math-mcp/main/([^)\s]+)", text):
        assert (ROOT / path).is_file(), path
    for path in re.findall(r"`((?:docs|tools|src|tests)/[\w./-]+)`", text):
        assert "*" in path or (ROOT / path).exists(), path


def test_claude_reads_the_same_instructions() -> None:
    assert "@AGENTS.md" in _text("CLAUDE.md").splitlines()


def test_notice_names_every_data_file() -> None:
    notice = _text("NOTICE")
    for f in (ROOT / "src/oce_math_mcp/data").iterdir():
        assert f.name in notice, f.name


def test_installers_have_the_options_of_the_readme(capsys: pytest.CaptureFixture[str]) -> None:
    shell, power, readme = _text("install.sh"), _text("install.ps1"), _text("README.md")
    rows = re.findall(r"(?m)^\| `(--[\w-]+)[^`]*` \| `-(\w+)[^`]*` \|", readme)
    assert len(rows) == 5
    for a, b in rows:
        assert f"{a})" in shell and re.search(rf"\[(?:string|switch)\]\${b}\b", power), (a, b)
    with pytest.raises(SystemExit):
        main(["--help"])
    options = set(re.findall(r"--[a-z][a-z-]*", capsys.readouterr().out))
    assert {"--self-check", "--version"} <= options
    for text in (shell, power):
        assert set(re.findall(r'(?:\$BIN"|\$bin) (--[a-z-]+)', text)) == {
            "--self-check",
            "--version",
        }


def test_shell_installer_stops_on_a_wrong_option() -> None:
    def sh(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["sh", str(ROOT / "install.sh"), *args], capture_output=True, text=True)  # fmt: skip

    try:
        wrong = sh("--nothing")
    except FileNotFoundError:
        pytest.skip("no sh on this computer")
    assert wrong.returncode == 2 and "unknown option" in wrong.stderr
    assert sh("--ref").returncode == 2
    assert sh("--help").returncode == 0


def test_container_copies_only_files_that_exist() -> None:
    allowed = re.findall(r"(?m)^!(\S+)$", _text(".dockerignore"))
    copied = re.search(r"(?m)^COPY (pyproject.+) \./$", _text("Dockerfile"))
    assert copied and {*copied[1].split(), "src"} == set(allowed)
    assert all((ROOT / n).exists() for n in allowed)


def test_tested_version_has_the_date_of_the_release() -> None:
    day = re.findall(r"(?m)^## \S+ - (\S+)$", _text("CHANGELOG.md"))[0]
    version = _text("VERSION").strip()
    assert re.search(rf"Version {re.escape(version)} was tested on .*\({day}\)", _text("README.md"))
