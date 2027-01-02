"""Writes in the documents the numbers that follow from the code: tools, operations, levels, projects, characters.

Run after `oce-math-mcp --sync-spec`. The words stay by hand; `tests/test_doc_numbers.py` checks the result.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from oce_math_mcp import drawers, levels, schemas

ROOT = Path(__file__).resolve().parents[2]
SPEC = "docs/spec/SPEC_OCE_MATH_MCP_V3.md"
DOCS = (
    "README.md",
    "AGENTS.md",
    "CONTRIBUTING.md",
    "llms-install.md",
    "llms.txt",
    "CITATION.cff",
    "pyproject.toml",
    SPEC,
)


def main() -> None:
    tools = len(drawers.DRAWERS)
    sizes = {n: len(schemas.get_tool(n)["parameters"]["properties"].get("operation", {}).get("enum", ()))
             for n in schemas.tool_names()}  # fmt: skip
    saved = json.loads((ROOT / "src/oce_math_mcp/drawers.json").read_text(encoding="utf-8"))
    enum = {
        t["name"]: len(t["parameters"]["properties"].get("operation", {}).get("enum", ()))
        for t in saved
    }
    projects = len(json.loads((ROOT / "src/oce_math_mcp/data/projects.json").read_text("utf-8")))
    chars = f"{levels.size(tuple(lv.number for lv in levels.LEVELS)):,}"
    operations = sum(sizes.values())
    auto_chars = f"{sum(len(json.dumps(t, ensure_ascii=False)) for t in drawers.listed_tools('auto', None)):,}"
    texts = {name: (ROOT / name).read_text(encoding="utf-8") for name in DOCS}
    for name, text in texts.items():
        for pattern, value in (
            (r"(\b(?:the|lists the|sees|all|a model sees) )\d{2,}(?= drawers)", tools),
            (r"(\| all )\d+(?= \|)", tools),
            (r"(\"tools\": )\d+", tools),
            (r"(\*\*)\d+(?= tools\*\*)", tools),
            (r"(\")\d+(?= tools\")", tools),
            (r"(\bAll )\d{2,}(?= tools)", tools),
            (r"(sees all )\d+(?= tools)", tools),
            (r"(instead of )[\d,]+(?=, and an answer)", chars),
            (r"(schemas take )\S+(?= characters instead)", auto_chars),
            (r"(contract defines )\d+", operations),
            (r"(operations and all )\d+(?= are implemented)", operations),
            (r"(Lean 4 and )\d+(?= engineering)", sizes["eng_calc"]),
            (r"(engineering formulas \()\d+(?= operations)", sizes["eng_calc"]),
            (r"(drawers take )[\d,]+", chars),
            (r"(formal proofs in Lean 4 and )\d+", sizes["eng_calc"]),
            (r"(any of the )\d+(?= operations)", operations),
            (r"()\b\d+(?= deterministic operations)", operations),
            (r"()\b\d+(?= (?:\[)?guided projects\b)", projects),
        ):
            text = re.sub(pattern, rf"\g<1>{value}", text)
        texts[name] = text
    readme = texts["README.md"]
    for name, count in enum.items():
        if count:
            readme, found = re.subn(
                rf"(?m)^(\| `{name}` \|.*\| )[^|]+ \|$", rf"\g<1>{count} |", readme
            )
            if not found:
                print(f"README.md: write the row of the tool {name}")
    for lv in levels.LEVELS:
        row = f"| {lv.number} | {lv.title} | {', '.join(f'`{t}`' for t in lv.tools)} |"
        readme = re.sub(rf"(?m)^\| {lv.number} \| .*\| `.*` \|$", lambda _, r=row: r, readme)
    texts["README.md"] = readme
    for name in ("eng_calc", "math_solve", "number_theory", "geom3d_calc"):
        children = sum(d.parent == name for d in drawers.DRAWERS)
        texts[SPEC] = re.sub(
            rf"\| `{name}` \| \d+ \| \d+ \|",
            f"| `{name}` | {sizes[name]} | {children} |",
            texts[SPEC],
        )
    for name, text in texts.items():
        (ROOT / name).write_text(text, encoding="utf-8")
    about = ROOT / "docs/github_about.json"
    text = about.read_text(encoding="utf-8")
    text = re.sub(r"\d+(?= deterministic operations)", str(operations), text)
    text = re.sub(r"\d+(?= levels)", str(len(levels.LEVELS)), text)
    text = re.sub(r"\d+(?= guided projects)", str(projects), text)
    about.write_text(text, encoding="utf-8")
    print(
        f"{operations} operations, {len(levels.LEVELS)} levels, {tools} tools, {projects} guided projects, {chars} characters"
    )


if __name__ == "__main__":
    main()
