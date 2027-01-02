"""Writes docs/HANDBOOK.md from docs/handbook_topics.json: the plan of the topics of three mechanical handbooks."""

from __future__ import annotations

import collections
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
STATES = ("covered", "partial", "missing", "other tool")
BOOKS = {
    "tables": "Handbook of tables for designers",
    "draughtsman": "Draughtsman's handbook",
    "engineer": "Mechanical engineer's handbook",
}
STEPS = {
    2: "Materials and physical tables: steels, irons, light alloys, copper, plastics, rubbers, resistance, elements, choice",
    3: "Tolerances and technical drawing: general, geometric, castings, rubber, threads; lines, symbols, views, developments",
    4: "Standard parts and semi-finished products: stainless fasteners, rivets, splines, undercuts, tapers, tubes, sheets, bars",
    5: "Bearings and industrial products: sizes of every kind, clearance, grease, couplings, locking hubs, actuators, flexures",
    6: "What is left of mathematics, gears, belts, chains and strength: units, face and hypoid gears, ribbed belts, hooks",
    7: "Machines, energy, heat, transport, safety: conveyors, lifts, furnaces, steam, turbines, fire fighting, welds",
}
Row = dict[str, Any]


def line(*cells: object) -> str:
    return "| " + " | ".join(str(c) for c in cells) + " |"


def numbers(rows: list[Row], bold: bool = False) -> list[str]:
    count = collections.Counter(r["status"] for r in rows)
    return [f"**{count[s]}**" if bold else str(count[s]) for s in (*STATES,)]


def page() -> str:
    rows: list[Row] = json.loads((ROOT / "docs/handbook_topics.json").read_text(encoding="utf-8"))
    head = [s.capitalize() for s in STATES]
    out = [
        "# Plan: every topic of the mechanical handbooks",
        "",
        "Goal of this server: every topic of three classic handbooks of mechanics, as a calculation or a table with its source.",
        "This page is the full list, with what is done and what is to do. It is written by `tools/docs/handbook_page.py` from",
        "`docs/handbook_topics.json`; a test checks that it is up to date and that the named operations exist.",
        "The chapters are those of the handbooks, the division in topics is ours. Nothing is copied from a handbook:",
        "formulas are written anew, tables come from public sources named in the data files. Shared topics are in both.",
        "",
        "- **covered** `[x]`: the usual question has an answer",
        "- **partial** `[-]`: some of it; the column *To do* says what is lacking",
        "- **missing** `[ ]`: to write",
        "",
        line("Handbook", "Topics", *head),
        line(*["---"] * (len(STATES) + 2)),
        *(
            line(
                name,
                sum(r["book"] == b for r in rows),
                *numbers([r for r in rows if r["book"] == b]),
            )
            for b, name in BOOKS.items()
        ),
        line("**All**", f"**{len(rows)}**", *numbers(rows, True)),
        "",
        "## Steps",
        "",
        "Each step is one or more versions. A topic becomes *covered* only with its tests and, for a table, with its source.",
        "",
        line("Step", "Content", "To complete", "To write"),
        line(*["---"] * 4),
    ]
    for n, text in STEPS.items():
        mine = [r["status"] for r in rows if r["step"] == n]
        out.append(line(n, text, mine.count("partial"), mine.count("missing")))
    for b, name in BOOKS.items():
        out += ["", f"## {name}"]
        for s in dict.fromkeys(r["section"] for r in rows if r["book"] == b):
            out += [
                "",
                f"### {s}",
                "",
                line("", "Topic", "Operations", "To do", "Step"),
                line(*["---"] * 5),
            ]
            for r in rows:
                if (r["book"], r["section"]) == (b, s):
                    mark = {"partial": "-", "missing": " "}.get(r["status"], "x")
                    todo = r["missing"] or ("everything" if r["status"] == "missing" else "")
                    out.append(
                        line(
                            f"[{mark}]",
                            r["topic"],
                            ", ".join(f"`{o}`" for o in r["operations"]),
                            todo,
                            r["step"] or "",
                        )
                    )
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    (ROOT / "docs/HANDBOOK.md").write_text(page(), encoding="utf-8")
