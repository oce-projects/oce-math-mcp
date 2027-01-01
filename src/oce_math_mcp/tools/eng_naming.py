"""eng_calc: names of products, parts and files of a design (D202). The scheme is written in docs/NAMING.md.

Product: FAMILY+size - stages - iRATIO - motor - Sshaft - ends+side - position, as gearbox_interface gives it.
Part: PRODUCT - group+number - WORD [- variant] - MATERIAL - vMAJOR.MINOR. File: the code of the part and its extension.
"""

from __future__ import annotations

import re
from typing import Any

from ..envelope import Ctx
from .eng_base import choice
from .eng_design import op, sentence
from .eng_gearbox import _POSITIONS, _TYPES  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count

GROUPS = {
    "housing": 10,
    "input": 20,
    "gears": 30,
    "output": 40,
    "bearings": 50,
    "seals": 60,
    "fasteners": 70,
    "jigs": 80,
    "documents": 90,
}
_FAMILY = {v: k for k, v in _TYPES.items()} | {
    "B": "belt drive",
    "F": "frame",
    "M": "machine",
    "A": "axis",
}


def clean(raw: Any, longest: int = 14) -> str:
    """Capitals and digits only, so that a name works on every disk, printer and label."""
    out = re.sub(r"[^A-Z0-9.]", "", str(raw).upper().replace("_", ""))
    out = re.sub(r"^BAMBU|^POLYMAKER|^PRUSAMENT", "", out).strip(".")
    return out.replace(".", "P")[:longest]


def _read(code: str) -> dict[str, Any]:
    pieces = code.strip().upper().split("-")
    m = re.fullmatch(r"([A-Z])(\d+(?:\.\d+)?)", pieces[0])
    if not m:
        raise _bad(
            "params.code starts with the family and the size, as R80.",
            '{"code": "R80-1-i3-N17-S12K-DA-B3"}',
        )
    out: dict[str, Any] = {
        "family": _FAMILY.get(m[1], "own family " + m[1]),
        "size_mm": float(m[2]),
    }
    for x in pieces[1:]:
        if re.fullmatch(r"\d", x) and "stages" not in out:
            out["stages"] = int(x)
        elif re.fullmatch(r"I\d+(\.\d+)?", x) and "ratio" not in out:
            out["ratio"] = float(x[1:])
        elif re.fullmatch(r"N\d+", x):
            out["motor"] = f"NEMA {x[1:]}"
        elif m2 := re.fullmatch(r"I(\d+)[SML]?(B5|B14)", x):
            out["motor"] = f"IEC {m2[1]} {m2[2]}"
        elif m2 := re.fullmatch(r"S(\d+(?:\.\d+)?)([KD])", x):
            out["output_shaft"] = f"{m2[1]} mm, " + ("key" if m2[2] == "K" else "flat")
        elif re.fullmatch(r"[SD][AB]", x):
            out["output_ends"] = "one" if x[0] == "S" else "two"
            out["wheel_side"] = x[1]
        elif x in _POSITIONS:
            out["position"] = x
        elif re.fullmatch(r"F[NI]\d+.*", x):
            out["output_flange"] = x[1:]
        elif m2 := re.fullmatch(r"V(\d+)\.(\d+)", x):
            out["version"] = f"{m2[1]}.{m2[2]}"
        elif (m2 := re.fullmatch(r"([1-9])(\d)", x)) and int(m2[1]) * 10 in GROUPS.values():
            out["group"] = next(k for k, v in GROUPS.items() if v == int(m2[1]) * 10)
            out["number"] = int(x)
        else:
            out.setdefault("words", []).append(x)
    return out


@op("design_name", ("code", "family", "size", "product", "parts", "version"))
def _names(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = (
        '{"product": "R80", "parts": [{"group": "gears", "name": "pinion", "ratio": 3, "material": "PA6-CF"}, '
        '{"group": "housing", "name": "case", "material": "PETG"}]}'
    )
    ctx.formula = "FAMILY+size-stages-iRATIO-motor-shaft-ends+side-position; part: PRODUCT-number-NAME[-variant]-MATERIAL-vX.Y"
    if p.get("code") is not None:
        if any(p.get(k) is not None for k in ("family", "size", "product", "parts", "version")):
            raise _bad("params.code alone is read; for new names give product and parts.", example)
        out = _read(str(p["code"]))
        ctx.formatted = sentence(
            [f"{p['code']}: " + ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in out.items())]
        )
        ctx.warn(
            "Meaning by the scheme of docs/NAMING.md: the code of another maker reads in another way."
        )
        return out
    if p.get("product") is not None:
        product = clean(p["product"])
        if p.get("family") is not None or p.get("size") is not None:
            raise _bad("Give product, as R80, or family with size.", example)
    else:
        family = choice(p, "family", (*_TYPES, "belt", "frame", "machine", "axis"), "bevel")
        letter = (
            _TYPES.get(family) or {"belt": "B", "frame": "F", "machine": "M", "axis": "A"}[family]
        )
        product = f"{letter}{_count(p, 'size', 80)}"
    if not re.fullmatch(r"[A-Z][A-Z0-9]*\d", product):
        raise _bad("params.product: a letter for the family and the size in mm, as R80.", example)
    raw = p.get("parts")
    if not isinstance(raw, list) or not raw or len(raw) > 60:
        raise _bad(
            "params.parts: a list of {group, name, material, ratio or variant, quantity}.", example
        )
    version = str(p.get("version", "1.0")).lower().lstrip("v")
    if not re.fullmatch(r"\d+\.\d+", version):
        raise _bad("params.version: two numbers, as 1.0.", example)
    used: dict[tuple[str, str], int] = {}
    last = dict(GROUPS)
    rows = []
    for x in raw:
        if not isinstance(x, dict) or not x.get("name"):
            raise _bad("params.parts: each has at least group and name.", example)
        group = choice(x, "group", tuple(GROUPS), "housing")
        word = clean(x["name"])
        if not word:
            raise _bad("params.parts: a name in letters, as pinion.", example)
        # the same part for another ratio or material keeps its number
        key = (group, word)
        if key not in used:
            used[key] = last[group]
            last[group] += 1
            if last[group] > GROUPS[group] + 10:
                raise _bad(
                    f"params.parts: more than ten different parts in {group}: split the product."
                )
        pieces = [product, str(used[key]), word]
        if x.get("ratio") is not None:
            pieces.append(f"I{clean(x['ratio'])}")
        if x.get("variant") is not None:
            pieces.append(clean(x["variant"]))
        if x.get("material") is not None:
            pieces.append(clean(x["material"]))
        code = "-".join([*pieces, f"v{version}"])
        rows.append(
            {
                "part": code,
                "name": str(x["name"])[:40],
                "group": group,
                "quantity": _count(x, "quantity", 1),
                "files": f"{code}.step / .3mf",
            }
        )
    codes = [r["part"] for r in rows]
    twice = sorted({c for c in codes if codes.count(c) > 1})
    if twice:
        raise _bad(
            f"Two parts with the same name: {twice[0]}. Add a variant, or one row with its quantity."
        )
    ctx.formatted = sentence([f"{len(rows)} parts of {product}: " + "; ".join(codes)])
    ctx.warn(
        "A part that does not change with the ratio carries no ratio: the same file for all the series. "
        "Version: the first number changes when "
        "the new part does not fit in place of the old one, the second when it does. Never write over a "
        "version that has been printed: "
        "emboss code and version on the part. Bought parts keep the name of their standard: 6001, ISO 4762 M4x16."
    )
    return {"product": product, "parts": rows, "count": len(rows)}
