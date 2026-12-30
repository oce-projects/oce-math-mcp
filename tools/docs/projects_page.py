"""Writes docs/PROJECTS.md from the guided projects of the package (a test compares the two)."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TRADES = {
    "construction": "Construction and surveying",
    "mechanical": "Mechanical design",
    "electronics": "Electronics",
    "electrical": "Electrical installations",
    "plumbing_heating": "Heating, cooling and water",
    "workshop": "Workshop and manufacturing",
    "automation": "Automation and robotics",
    "vehicles": "Vehicles, boats and aircraft",
    "computing": "Computing and AI",
    "finance": "Finance and property",
}


def page() -> str:
    data = json.loads((ROOT / "src/oce_math_mcp/data/projects.json").read_text(encoding="utf-8"))
    out = [
        "# Guided projects",
        "",
        f"{len(data)} chains of calculations, run by the tool `projects`. This page is written by",
        "`tools/docs/projects_page.py` from the data of the package: do not edit it by hand.",
        "",
        "The projects help and check a design. They do not replace the standards in force or a professional.",
        "",
        "How to run one: `project_guide` with its `id` gives the inputs to ask, `project_run` with `id` and `values`",
        "runs the steps. The examples below are only examples: use the values of your own project.",
        "",
        "The first part is the list by trade; the second part has the details of every project: also the",
        "formulas and the fixed values, such as the class of a steel, that are not asked. If yours are different,",
        "run the same steps with `chain_run`.",
        "",
        f"{sum('checked_against' in x for x in data)} projects are compared with a worked example published by others, in the",
        "steps that it contains; it is named in their details. The others have no such comparison yet.",
    ]
    for key, name in TRADES.items():
        out += ["", f"## {name}", "", "| id | Project | Goal |", "|---|---|---|"]
        for x in data:
            if x["profession"] == key:
                out.append(f"| [`{x['id']}`](#{x['id']}) | {x['title']} | {x['goal']} |")
    out += ["", "## Details"]
    for x in data:
        out += ["", f"### `{x['id']}`", "", f"{x['title']}. {x['goal']}", "", "Inputs:", ""]
        for i in x["inputs"]:
            example = json.dumps(i["example"], ensure_ascii=False)
            out.append(f"- `{i['name']}`: {i['ask']} (example: `{example}`)")
        out += ["", "Steps:", ""]
        for n, s in enumerate(x["steps"], start=1):
            tool = s["operation"] or s["tool"]
            line = f"{n}. `{s['name']}`, with `{tool}`: {s['why']}"
            if s.get("tool") == "math_eval":
                line += f". Formula: `{s['params']['expr']}`"
                names = s["params"].get("variables", {})
                line += "".join(
                    f", {k} = `{str(v).removeprefix('$in.').removeprefix('$').removesuffix('.float')}`"
                    for k, v in names.items()
                )
            else:
                fixed = {k: v for k, v in s["params"].items() if "$" not in json.dumps(v)}
                if fixed:
                    shown = ", ".join(f"{k} = {json.dumps(v)}" for k, v in fixed.items())
                    line += f". Fixed: `{shown}`"
            out.append(line)
        if x.get("design_rules"):
            out += ["", "Rules for the shape:", "", *[f"- {r}" for r in x["design_rules"]]]
        out += ["", f"Not computed: {'; '.join(x['not_covered']) or 'nothing noted'}."]
        for c in x.get("checked_against", []):
            out += ["", f"Checked against a published example: [{c['source']}]({c['url']})."]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    (ROOT / "docs/PROJECTS.md").write_text(page(), encoding="utf-8")
