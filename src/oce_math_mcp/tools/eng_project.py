"""eng_calc: chains of calculations and guided projects, level 1 (D154).

A chain is a list of steps; "$name.field" puts a result of an earlier step into a later one, with its unit, so that a
length cannot end where a pressure is needed. A reference is only a path to a value: no expression is read here (a
formula is a step of math_eval, through its AST parser). A chain stops at the first step that fails. Python, Lean and
the project operations cannot be steps.

A project (data/projects.json) is a chain with its questions: the inputs to ask, the steps, why each one is there, and
what the server does not compute.
"""

from __future__ import annotations

import json
import re
from contextvars import copy_context
from functools import cache
from importlib import resources
from typing import Any

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import _EXTRA, _plain_unit, choice, fmt_sig, from_text, op
from .eng_llm import _bad
from .math_eval import unit_factor

_MAX_STEPS = 40
_REF = re.compile(r"\$([A-Za-z]\w*)((?:\.\w+)+)")
_NAME = re.compile(r"[A-Za-z]\w{0,39}")
_OWN = frozenset({"project_list", "project_guide", "project_run", "chain_run"})
_CLOSED = frozenset({"python_sandbox", "lean_check"})
_STEP = (
    '{"steps": [{"name": "pipe", "operation": "fluid_pipe", "params": {"D": 0.04, "L": 60, "Q": '
    '0.001, "rho": 1000, "mu": 0.001}}, {"name": "pump", "operation": "pump_system", "params": '
    '{"mode": "power", "Q": 0.001, "H": "$pipe.h_friction", "rho": 1000, "eta": 0.55}}]}'
)


_DEGREES = {
    "C": (1.0, 0.0),
    "K": (1.0, -273.15),
    "F": (5 / 9, -160 / 9),
}  # to C: factor and offset
_G = 9.80665


# ------------------------------------------------------------------ the chain


def _known(unit: Any) -> bool:
    if not isinstance(unit, str) or unit in ("", "1", "%", "-"):
        return False
    return (
        unit_factor(unit) is not None or any(unit in t for t in _EXTRA.values()) or unit in _DEGREES
    )


def _lookup(text: str, done: dict[str, dict[str, Any]], step: str) -> tuple[Any, str | None]:
    """Value of "$name.field" (or "$name.field.0") and its unit, when the step declares one."""
    m = _REF.fullmatch(text)
    if m is None:
        raise _bad(f"Step '{step}': '{text}' is not a reference: write \"$step.field\".", _STEP)
    name, path = m[1], m[2][1:].split(".")
    if name not in done:
        have = ", ".join(done) or "none"
        raise _bad(
            f"Step '{step}': '{text}' needs step '{name}', which is not before it (before: {have})."
        )
    v: Any = done[name]["result"]
    for part in path:
        if isinstance(v, dict) and part in v:
            v = v[part]
        elif isinstance(v, list) and part.isdigit() and int(part) < len(v):
            v = v[int(part)]
        else:
            keys = (
                ", ".join(v)
                if isinstance(v, dict)
                else f"0 to {len(v) - 1}"
                if isinstance(v, list)
                else "none"
            )
            raise _bad(f"Step '{step}': '{text}' has no '{part}'. Available: {keys}.")
    unit = done[name]["units"].get(path[0])
    return v, unit if _known(unit) and isinstance(v, int | float) else None


def _fill(
    v: Any, done: dict[str, dict[str, Any]], step: str, *, units: bool, used: list[str]
) -> Any:
    if isinstance(v, str) and v.startswith("$"):
        found, unit = _lookup(v, done, step)
        used.append(v)
        return [found, unit] if units and unit is not None else found
    if isinstance(v, list):
        return [_fill(x, done, step, units=False, used=used) for x in v]
    if isinstance(v, dict):
        return {k: _fill(x, done, step, units=False, used=used) for k, x in v.items()}
    return v


def _clean_steps(raw: Any) -> list[dict[str, Any]]:
    if not isinstance(raw, list) or not 1 <= len(raw) <= _MAX_STEPS:
        raise _bad(f"params.steps: a list of 1 to {_MAX_STEPS} steps.", _STEP)
    out: list[dict[str, Any]] = []
    seen = {"in"}
    for i, s in enumerate(raw, 1):
        if not isinstance(s, dict) or set(s) - {"name", "tool", "operation", "params", "why"}:
            raise _bad(
                f"Step {i}: an object with name, operation, params and, if needed, tool.", _STEP
            )
        name = s.get("name", f"s{i}")
        if not isinstance(name, str) or not _NAME.fullmatch(name) or name in seen:
            raise _bad(
                f"Step {i}: the name must be new, with letters, digits and _ ('in' is reserved)."
            )
        seen.add(name)
        tool, operation = s.get("tool", "eng_calc"), s.get("operation")
        if tool in _CLOSED or operation in _OWN:
            raise _bad(
                f"Step '{name}': {tool if tool in _CLOSED else operation} cannot be a step of a chain."
            )
        if not isinstance(tool, str) or not isinstance(s.get("params", {}), dict):
            raise _bad(f"Step '{name}': tool is a text and params an object.", _STEP)
        out.append(
            {"name": name, "tool": tool, "operation": operation, "params": s.get("params", {})}
        )
    return out


def _call(step: dict[str, Any], params: dict[str, Any]) -> dict[str, Any]:
    from .. import drawers
    from ..dispatch import run_tool

    args: dict[str, Any] = {} if step["operation"] is None else {"operation": step["operation"]}
    if drawers.parent_of(step["tool"]) in ("eng_calc", "geom3d_calc"):
        args["params"] = params
    else:
        args |= params
    if drawers.parent_of(step["tool"]) == "geom3d_calc":  # fields beside params are allowed too
        inner = params.get("params")
        if isinstance(inner, dict):
            args = {**args, **{k: v for k, v in params.items() if k != "params"}, "params": inner}
    return copy_context().run(run_tool, step["tool"], args)


def _bare(params: dict[str, Any], message: str) -> dict[str, Any] | None:
    """The input is a pure number for the operation: the same call without the unit of that key."""
    m = re.match(r"params\.(\w+) is a pure number, without units", message)
    if m is None or not isinstance(params.get(m[1]), list):
        return None
    return {**params, m[1]: params[m[1]][0]}


def _run(
    steps: list[dict[str, Any]],
    ctx: Ctx,
    given: dict[str, Any] | None = None,
    units: dict[str, str] | None = None,
) -> dict[str, Any]:
    from .. import drawers

    done: dict[str, dict[str, Any]] = (
        {} if given is None else {"in": {"result": given, "units": units or {}}}
    )
    rows: list[dict[str, Any]] = []
    for s in steps:
        used: list[str] = []
        drawers.parent_of(s["tool"])
        eng = drawers.parent_of(s["tool"]) == "eng_calc"
        params = {
            k: _fill(v, done, s["name"], units=eng, used=used) for k, v in s["params"].items()
        }
        resp = _call(s, params)
        while not resp["ok"]:
            again = _bare(params, resp["error"]["message"])
            if again is None:
                break
            params = again
            resp = _call(s, params)
        if not resp["ok"]:
            before = " ".join(f"[{r['name']}] {r['text']}" for r in rows) or "none"
            raise ToolError(
                resp["error"]["code"],
                f"The chain stopped at step '{s['name']}' ({s['operation'] or s['tool']}): "
                f"{resp['error']['message']} Steps already done: {before}",
            )
        done[s["name"]] = {"result": resp["result"], "units": resp["units"] or {}}
        text = resp["formatted"]
        if s["tool"] == "math_eval" and isinstance(resp["result"].get("float"), int | float):
            text = f"= {fmt_sig(float(resp['result']['float']), 7)}"  # without the exact fraction
        rows.append(
            {
                "name": s["name"],
                "operation": s["operation"] or s["tool"],
                "received": used,
                "text": text,
                "result": resp["result"],
                "units": resp["units"] or {},
            }
        )
        for w in resp["warnings"]:
            ctx.warn(f"[{s['name']}] {w}")
    ctx.formula = "every step is a call of the server; $step.field carries a result, with its unit, to a later step"
    ctx.formatted = " ".join(f"[{r['name']}] {r['text']}" for r in rows)
    return {"steps": rows, "count": len(rows)}


@op("chain_run", ("steps",))
def _chain(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    return _run(_clean_steps(p.get("steps")), ctx)


# ------------------------------------------------------------------ the projects


@cache
def projects() -> dict[str, dict[str, Any]]:
    text = (
        resources.files("oce_math_mcp").joinpath("data/projects.json").read_text(encoding="utf-8")
    )
    return {x["id"]: x for x in json.loads(text)}


def _project(p: dict[str, Any]) -> dict[str, Any]:
    key = p.get("id")
    found = projects().get(key) if isinstance(key, str) else None
    if found is None:
        words = set(re.findall(r"[a-z0-9]+", str(key).lower()))
        near = [k for k in projects() if words & set(k.split("_"))][:6]
        hint = f" Similar: {', '.join(near)}." if near else " project_list gives the ids."
        raise _bad(f"params.id: unknown project {key!r}.{hint}", '{"id": "well_pump"}')
    return found


@op("project_list", ("profession", "search"))
def _list(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rows = list(projects().values())
    trades = sorted({x["profession"] for x in rows})
    if p.get("profession") is not None:
        trade = choice(p, "profession", tuple(trades))
        rows = [x for x in rows if x["profession"] == trade]
    if p.get("search") is not None:
        words = {w for w in re.findall(r"[a-z0-9]+", str(p["search"]).lower()) if len(w) > 2}

        def hits(x: dict[str, Any]) -> int:
            """Words of the search that begin a word of the project; twice in the title."""
            title = set(
                re.findall(r"[a-z0-9]+", f"{x['id'].replace('_', ' ')} {x['title']}".lower())
            )
            rest = set(re.findall(r"[a-z0-9]+", x["goal"].lower()))
            return sum(
                2 * any(t.startswith(w) for t in title) + any(t.startswith(w) for t in rest)
                for w in words
            )

        found = sorted((x for x in rows if hits(x)), key=lambda x: -hits(x))
        if found:
            rows = found
        else:
            ctx.warn(
                "No project has these words. The titles are in English: this is the whole list, read it."
            )
    ctx.formatted = (
        f"{len(rows)} projects: "
        + "; ".join(x["title"] for x in rows[:12])
        + ("..." if len(rows) > 12 else ".")
    )
    return {
        "projects": [
            {"id": x["id"], "title": x["title"], "profession": x["profession"]} for x in rows
        ],
        "count": len(rows),
        "professions": trades,
    }


def _is_fixed(v: Any) -> bool:
    return "$" not in json.dumps(v)


def _guide_step(s: dict[str, Any]) -> dict[str, Any]:
    """What the user must be able to judge: the formula, and the values that are not asked."""
    out = {"name": s["name"], "operation": s["operation"], "why": s.get("why", "")}
    if s.get("tool") == "math_eval":
        return {
            **out,
            "formula": s["params"]["expr"],
            "variables": s["params"].get("variables", {}),
        }
    fixed = {k: v for k, v in s["params"].items() if _is_fixed(v)}
    return {**out, "fixed": fixed} if fixed else out


@op("project_guide", ("id",))
def _guide(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x = _project(p)
    asks = [f"{i['name']} ({i['ask']}, e.g. {json.dumps(i['example'])})" for i in x["inputs"]]
    ctx.formatted = f"{x['title']}: {x['goal']} Ask for: {'; '.join(asks)}. Steps: " + " -> ".join(
        s["name"] for s in x["steps"]
    )
    ctx.warn(
        "Ask the user for the inputs: an example is not a value of their project. A value "
        'may carry its unit: [196, "kN"].'
    )
    return {
        "id": x["id"],
        "title": x["title"],
        "goal": x["goal"],
        "inputs": x["inputs"],
        "steps": [_guide_step(s) for s in x["steps"]],
        **({"design_rules": x["design_rules"]} if x.get("design_rules") else {}),
        "not_covered": x.get("not_covered", []),
        **({"checked_against": x["checked_against"]} if x.get("checked_against") else {}),
    }


def _scales(unit: str) -> dict[str, float]:
    """Kinds of quantity that a unit measures, with its factor: "W" is a power and an apparent power."""
    for u in (unit, _plain_unit(unit), unit.strip().replace(" ", "*")):
        found = {k: t[u] for k, t in _EXTRA.items() if u in t}
        plain = unit_factor(u)
        if plain is not None:
            found[plain[0]] = plain[1]
        if found:
            return found
    return {}


def _asked_unit(i: dict[str, Any]) -> str | None:
    """Unit in which a project asks an input: "speed, m/s" is m/s. None for a pure number or a text."""
    if "unit" in i:
        return i["unit"]
    for part in i["ask"].split(",")[1:]:
        unit = re.split(r" ?\(|:| (?:an?|rms|peak|each|below|of|at|with|for) ", part.strip() + " ")[
            0
        ]
        unit = unit.strip()
        if unit in _DEGREES or _scales(unit):
            return unit
    return None


def _read(i: dict[str, Any], value: Any) -> Any:
    """One input in the unit in which the steps expect it: [196, "kN"] and "196 kN" are 196000 for "force, N"."""
    if isinstance(i["example"], str) and isinstance(value, str):
        return value  # a name, as "626" of a bearing
    pair = from_text(value)
    if isinstance(i["example"], list | str) or not isinstance(pair, list) or len(pair) != 2:
        return pair if isinstance(pair, int | float) and not isinstance(pair, bool) else value
    number, unit = from_text(pair[0]), pair[1]
    if not isinstance(unit, str) or isinstance(number, bool) or not isinstance(number, int | float):
        return value
    asked, what = _asked_unit(i), f"Input '{i['name']}' ({i['ask']})"
    if unit == asked or any(
        part.strip().startswith(unit) for part in i["ask"].split(",")[1:] if asked is None
    ):
        return number
    if unit == "%" and asked is None:
        return number if "%" in i["ask"] or "percent" in i["ask"] else number / 100
    if asked is None:
        raise _bad(f"{what}: give a number alone, as the question says, not {number:g} {unit}.")
    if asked in _DEGREES and unit in _DEGREES:
        if asked == "K":  # a difference, a constant or an absolute temperature: only the user knows
            raise _bad(f"{what}: give the number in K.")
        (f1, o1), (f2, o2) = _DEGREES[unit], _DEGREES[asked]
        return (number * f1 + o1 - o2) / f2
    have, want = _scales(unit), _scales(asked)
    both = [k for k in want if k in have]
    if both:
        ratio = have[both[0]] / want[both[0]]
        return float(f"{number * ratio:.15g}")
    help_ = f"{what} wants {asked}, not {unit}."
    if "mass" in have and "force" in want:
        help_ += f" A mass of {number:g} {unit} weighs {fmt_sig(number * have['mass'] * _G / want['force'], 6)} {asked}."
    if "force" in have and "mass" in want:
        help_ += f" {number:g} {unit} is the weight of {fmt_sig(number * have['force'] / _G / want['mass'], 6)} {asked}."
    raise _bad(help_, json.dumps({i["name"]: i["example"]}))


@op("project_run", ("id", "values", "use_examples"))
def _project_run(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x = _project(p)
    values = p.get("values") or {}
    if not isinstance(values, dict):
        raise _bad("params.values: an object with the inputs of the project.")
    names = [i["name"] for i in x["inputs"]]
    extra = sorted(set(values) - set(names))
    if extra:
        raise _bad(
            f"Unknown inputs: {', '.join(extra)}. Inputs of '{x['id']}': {', '.join(names)}."
        )
    lack = [i for i in x["inputs"] if values.get(i["name"]) is None]
    if lack and choice(p, "use_examples", ("no", "yes"), "no") == "no":
        asks = "; ".join(f"{i['name']}: {i['ask']} (e.g. {json.dumps(i['example'])})" for i in lack)
        raise _bad(f"Ask the user for the missing inputs, do not guess them. {asks}.")
    given = {
        i["name"]: i["example"] if values.get(i["name"]) is None else _read(i, values[i["name"]])
        for i in x["inputs"]
    }
    units = {
        i["name"]: u
        for i in x["inputs"]
        if (u := i.get("unit") or ("C" if _asked_unit(i) == "C" else None))
    }
    if lack:
        ctx.warn(f"EXAMPLE values, not the user's: {', '.join(i['name'] for i in lack)}.")
    out = _run(_clean_steps(x["steps"]), ctx, given, units)
    alone = [r["name"] for r in out["steps"] if not r["received"]]
    if alone:
        ctx.warn(
            f"Steps with typical values, not the user's: {', '.join(alone)}. project_guide shows the values; "
            "run the operation again with the real ones."
        )
    if x["profession"] == "mechanical":
        ctx.warn(
            "Before drawing and at the end: design_rules with the topics of this machine (gears, screws, bearings, housing, "
            "printing...): washers, spacers, what holds each part and how it is assembled."
        )
    if x.get("not_covered"):
        ctx.warn("Not computed here: " + "; ".join(x["not_covered"]) + ".")
    ctx.warn(
        "Calculations to help and check a design; they do not replace the standards in force or a professional."
    )
    rules = {"design_rules": x["design_rules"]} if x.get("design_rules") else {}
    return {"id": x["id"], "title": x["title"], "inputs": given, **out, **rules}
