"""Writes docs/operations/: one page for each level, with every operation, its keys and an example that runs.

Run after `oce-math-mcp --sync-spec`: the text comes from the catalogue the server itself searches, so the pages
cannot say anything else. `tests/test_agent_docs_d220.py` compares them with the code.
"""

from __future__ import annotations

import json
from pathlib import Path

from oce_math_mcp import auto, drawers, levels, schemas

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / "docs" / "operations"


def _call(operation: str, entry: dict) -> str:
    if "example" not in entry:
        return "No example here: it needs Lean 4 (see the README)."
    call = {"operation": operation, "params": entry["example"]}
    return f"```json\n{json.dumps(call, ensure_ascii=False)}\n```"


# two tools have an operation with this name: `calculate` runs the other one
SHARED = {
    (
        "math_calculus",
        "diff",
    ): "Derivative of an expression, of any order. Only with the tool `math_calculus`; with `calculate` use "
    "`partial_diff`, because there `diff` is the difference between two dates."
}


def _shared(tool: str, table: dict[str, dict]) -> list[str]:
    drawer = next(d for d in drawers.DRAWERS if d.name == tool)
    schema = schemas.get_tool(drawer.parent)["parameters"]["properties"]
    names = drawer.ops or schema.get("operation", {}).get("enum", ())
    return [n for n in names if table[n]["subject"] != tool]


def pages() -> dict[str, str]:
    """File name -> text."""
    table = auto.catalogue()
    by_drawer: dict[str, list[str]] = {}
    for name, entry in table.items():
        by_drawer.setdefault(entry["subject"], []).append(name)
    out: dict[str, str] = {}
    index = [
        "# Every operation",
        "",
        "Every calculation of the server, one page for each level. Written by `tools/docs/operations_pages.py`: do not",
        "edit by hand. Each example is the argument of the tool `calculate` (`OCE_MATH_TOOLSET=auto`), and a test runs them all.",
        "With the drawers call the tool of the title with the same `operation`; for the drawers of `eng_calc` the inputs stay in",
        "`params`, for the other tools they go beside `operation`.",
        "",
        "| Level | Subject | Operations |",
        "|---|---|---|",
    ]
    for level in levels.LEVELS:
        file = f"level-{level.number:02d}.md"
        lines = [
            f"# Level {level.number}: {level.title}",
            "",
            "[All the levels](README.md). Generated page.",
        ]
        count = 0
        for tool in level.tools:
            lines += ["", f"## `{tool}`"]
            for name in by_drawer.get(tool, []):
                entry = table[name]
                count += 1
                lines += [
                    "",
                    f"### `{name}`",
                    "",
                    entry["what"][:1].upper() + entry["what"][1:] + ".",
                ]
                if entry["about"] and entry["about"] != entry["what"]:
                    lines += ["", f"In short: {entry['about']}"]
                if entry["keys"]:
                    lines += ["", f"Keys: {entry['keys']}"]
                lines += ["", _call(name, entry)]
            for name in _shared(tool, table):
                count += 1
                lines += ["", f"### `{name}`", "", SHARED[tool, name]]
        out[file] = "\n".join(lines) + "\n"
        index.append(f"| {level.number} | [{level.title}]({file}) | {count} |")
    out["README.md"] = "\n".join(index) + "\n"
    return out


def main() -> None:
    FOLDER.mkdir(exist_ok=True)
    texts = pages()
    for old in FOLDER.glob("*.md"):
        if old.name not in texts:
            old.unlink()
    for name, text in texts.items():
        (FOLDER / name).write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(texts)} pages, {sum(map(len, texts.values())):,} characters")


if __name__ == "__main__":
    main()
