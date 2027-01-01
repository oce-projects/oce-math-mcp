"""eng_calc: practical rules of mechanical design by subject, pressure under a screw head with and without a washer (D199).

Rules of data/design_rules.json. Pressure: p = F/(pi/4 (De^2 - hole^2)); the force opens at 45 degrees through the washer, so a
thin wide washer works only near the head: De = min(washer, head + 2 x thickness).
"""

from __future__ import annotations

import json
import math
import re
from functools import cache
from importlib.resources import files
from typing import Any

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need
from .eng_design import number, op, sentence
from .eng_fasteners import standards
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_printed import _stock  # pyright: ignore[reportPrivateUsage]


@cache
def rules() -> list[dict[str, Any]]:
    raw = json.loads(
        files("oce_math_mcp").joinpath("data/design_rules.json").read_text(encoding="utf-8")
    )["rules"]
    keys = ("topics", "rule", "why", "do", "compute")
    return [dict(zip(keys, r, strict=True)) for r in raw]


def _topics() -> list[str]:
    return sorted({t for r in rules() for t in r["topics"]})


@op("design_rules", ("topics", "search"))
def _rules(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    names = _topics()
    raw = p.get("topics")
    wanted = [raw] if isinstance(raw, str) else raw or []
    if not isinstance(wanted, list):
        raise _bad(
            f"params.topics: a list of {', '.join(names)}.", '{"topics": ["gears", "screws"]}'
        )
    pick = {w for t in wanted for w in re.split(r"[\s,;]+", str(t).lower()) if w}
    pick = {next((n for n in names if w.rstrip("s") == n.rstrip("s")), w) for w in pick}
    wrong = pick - set(names)
    if wrong:
        raise _bad(
            f"params.topics: {', '.join(sorted(wrong))[:60]} is not there; {', '.join(names)}.",
            '{"topics": ["gears"]}',
        )
    words = re.findall(r"[a-z]{3,}", str(p.get("search") or "").lower())
    ctx.formula = "list of practical rules"
    if not pick and not words:
        ctx.formatted = sentence([f"{len(rules())} rules on: {', '.join(names)}"])
        ctx.warn(
            "Call again with the topics of the machine, all those that it has, before the drawing and once more "
            "at the end."
        )
        return {
            "topics": {n: sum(n in r["topics"] for r in rules()) for n in names},
            "count": len(rules()),
        }
    found = []
    for r in rules():
        text = f"{r['rule']} {r['why']} {r['do']} {' '.join(r['topics'])}".lower()
        hits = sum(w.rstrip("s") in text for w in words)
        if (not pick or pick & set(r["topics"])) and (not words or hits == len(words)):
            found.append({k: v for k, v in r.items() if v and k != "topics"})
    if not found:
        raise _bad(f"No rule has these words. Topics: {', '.join(names)}.", '{"search": "washer"}')
    ctx.formatted = sentence(
        [f"{len(found)} rules", *(f"{i}) {r['rule'].rstrip('.')}" for i, r in enumerate(found, 1))]
    )
    ctx.warn(
        "Go through them one by one: followed, not needed here and why, or to do. Usual practice, not the "
        "text of a standard."
    )
    return {"rules": found, "count": len(found)}


_WASHERS = {"normal": "ISO 7089", "large": "ISO 7093-1", "none": ""}


@op(
    "seat_pressure",
    (
        *(
            "size",
            "head",
            "washer",
            "count",
            "F",
            "torque",
            "k",
            "hole",
            "material",
            "strength",
            "strength_z",
            "E",
        ),
        *("p_allow", "load_type", "safety"),
    ),
)
def _seat(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    size = str(p.get("size", "")).strip().upper()
    size = size if size.startswith("M") else f"M{size}"
    heads = {
        "hex": ("ISO 4017", "flats", 0.95),
        "socket": ("DIN 912", "head_d", 1.0),
        "button": ("ISO 7380-1", "head_d", 1.0),
    }
    head = choice(p, "head", tuple(heads), "hex")
    std, key, share = heads[head]
    row = standards()[std]["sizes"].get(size)
    plain = standards()["ISO 7089"]["sizes"].get(size)
    if row is None or plain is None:
        raise _bad(
            f"params.size: {', '.join(k for k in standards()['ISO 7089']['sizes'] if k in standards()[std]['sizes'])}.",
            '{"size": "M5"}',
        )
    d = float(size[1:]) / 1e3
    if (p.get("F") is None) == (p.get("torque") is None):
        raise _bad(
            "Give F, the force of the screw, or torque.",
            '{"size": "M5", "F": [1500, "N"], "material": "PETG"}',
        )
    force = (
        need(p, "F", "force")
        if p.get("F") is not None
        else need(p, "torque", "torque") / (number(p, "k", None, 0.2) * d)
    )
    hole = _opt(p, "hole", "length", plain["bore"] / 1e3)
    under = row[key] * share / 1e3
    long = choice(p, "load_type", ("sustained", "short"), "sustained") == "sustained"
    if p.get("p_allow") is not None:
        allow = need(p, "p_allow", "pressure")
        name = "given"
    else:
        stock = _stock(
            {k: p[k] for k in ("material", "strength", "strength_z", "E") if p.get(k) is not None},
            ctx,
        )
        allow, name = stock.strength * (0.25 if long else 0.6), stock.name
    safety = number(p, "safety", None, 1.0)

    def press(kind: str) -> tuple[float, float]:
        outer = under
        if kind != "none":
            w = standards()[_WASHERS[kind]]["sizes"].get(size)
            if w is None:
                return math.nan, math.nan
            outer = min(
                w["outside"] / 1e3, under + 2 * _count(p, "count", 1) * w["thickness"] / 1e3
            )
        if outer <= hole:
            raise _bad("params.hole is as wide as the seat.")
        return force / (math.pi / 4 * (outer**2 - hole**2)), outer

    used = choice(p, "washer", tuple(_WASHERS), "normal")
    all_ = {k: press(k)[0] for k in _WASHERS}
    now, outer = press(used)
    if math.isnan(now):
        raise _bad(f"params.washer: no large washer of {size} in the table.")
    out: dict[str, Any] = {
        "force": force,
        "pressure": now,
        "pressure_without_washer": all_["none"],
        "pressure_large_washer": None if math.isnan(all_["large"]) else all_["large"],
        "allowable": allow,
        "seat_diameter": outer,
        "force_max": force * allow / safety / now,
        "ok": now * safety <= allow,
    }
    out = {k: v for k, v in out.items() if v is not None}
    _set(
        ctx,
        out,
        {
            "force force_max": "N",
            "pressure pressure_without_washer pressure_large_washer allowable": "Pa",
            "seat_diameter": "m",
        },
    )
    ctx.formula = (
        "p = F/(pi/4 (De^2 - hole^2)), De = min(washer, head + 2 x thickness); F = T/(k d)"
    )
    ctx.formatted = sentence(
        [
            f"{size} {head} head, {fmt_sig(force, 4)} N, washer {used}: {fmt_sig(now / 1e6, 3)} MPa on {name}, allowed "
            f"{fmt_sig(allow / 1e6, 3)}; without washer {fmt_sig(all_['none'] / 1e6, 3)} MPa",
            f"at most {fmt_sig(out['force_max'], 3)} N",
            "good"
            if out["ok"]
            else "NOT enough: larger or thicker washer, two washers, less force, or a metal sleeve",
        ]
    )
    ctx.warn(
        "One washer under the head and one under the nut: the same pressure on both sides. A wide thin "
        "washer bends: only the part within "
        "its thickness beyond the head counts. Allowed on plastic: a quarter of the strength for a load that "
        "stays, 0.6 for a short one. "
        "For metals give p_allow, about the yield. Flanged heads and nuts carry their own washer; "
        "countersunk heads take none."
    )
    return out
