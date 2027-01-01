"""eng_calc: sizes of fasteners by their standard, threads with coarse and fine pitch, set screws (D197).

Tables of data/fasteners.json. Thread: ISO 68-1 and ISO 898-1 (d2 = d - 0.6495 P, d3 = d - 1.2269 P, stress area on their mean).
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
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt


def _read(name: str) -> dict[str, Any]:
    return json.loads(files("oce_math_mcp").joinpath("data", name).read_text(encoding="utf-8"))


@cache
def standards() -> dict[str, dict[str, Any]]:
    """Fasteners and components by their standard."""
    return _read("fasteners.json")["standards"] | _read("components.json")["standards"]


def _clean(name: str) -> str:
    return re.sub(r"[^A-Z0-9-]", "", name.split("(")[0].upper())


@cache
def standard_names() -> dict[str, str]:
    """Every way to write a standard, old names included -> its name in the table."""
    also: dict[str, str] = _read("fasteners.json")["also"] | _read("components.json")["also"]
    return {_clean(k): v for k, v in also.items()} | {_clean(k): k for k in standards()}


@cache
def table_words() -> dict[str, str]:
    """Words of a question -> the table they ask for."""
    return _read("components.json")["words"]


def _size(raw: Any) -> str:
    text = str(raw).strip().upper().replace(" ", "").replace(",", ".").replace("X", "x")
    return text.removesuffix(".0")


def _pick(sizes: dict[str, Any], raw: Any) -> str | None:
    """Name of a size as the table writes it: spaces, capitals and a missing M or fine pitch do not matter."""
    want = _size(raw)
    plain = {_size(k): k for k in sizes}
    if want in plain:
        return plain[want]
    for k, name in plain.items():
        if (
            want in (k.split("x")[0], _size(name.split(" ")[0]))
            or k.lstrip("MSTDNGR#") == want.lstrip("MSTDNGR#") != ""
        ):
            return name
    return None


def _few(names: list[str]) -> str:
    return ", ".join(names if len(names) <= 40 else [*names[:20], "...", *names[-10:]])


_UNITS = {
    "torx": "",
    "cross": "",
    "shear_double_kN": "kN",
    "flat_load": "N",
    "force_25_N": "N",
    "force_50_N": "N",
    "force_75_N": "N",
    "kg_m": "kg/m",
}
_SI = {
    "mm": (1e-3, "m"),
    "": (1.0, ""),
    "N": (1.0, "N"),
    "kN": (1e3, "N"),
    "kg/m": (1.0, "kg/m"),
    "kg": (1.0, "kg"),
    "bar": (1e5, "Pa"),
    "MPa": (1e6, "Pa"),
    "N m": (1.0, "N*m"),
    "l/min": (1 / 60000, "m^3/s"),
    "A": (1.0, "A"),
    "V": (1.0, "V"),
    "cm4": (1e-8, "m^4"),
    "cm3": (1e-6, "m^3"),
    "mm2": (1e-6, "m^2"),
    "N/mm": (1e3, "N/m"),
    "deg": (1.0, ""),
    "turns": (1.0, ""),
    "W": (1.0, "W"),
}


@op("part_size", ("standard", "size", "kind", "search"))
def _part(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    table = standards()
    if p.get("standard") is None:
        words = re.findall(r"[a-z0-9]+", str(p.get("search") or "").lower())
        kind = (
            choice(p, "kind", tuple(sorted({t["kind"] for t in table.values()})))
            if p.get("kind")
            else None
        )
        rows = [
            (sum(w in f"{k} {t['title']}".lower() for w in words), k, t)
            for k, t in table.items()
            if kind in (None, t["kind"])
        ]
        best = max((r[0] for r in rows), default=0)
        rows = [r for r in rows if not words or (best and r[0] == best)]
        if p.get("size") is not None:
            want = _size(p["size"])
            rows = [
                r
                for r in rows
                if want in r[2]["sizes"] or any(n.split("x")[0] == want for n in r[2]["sizes"])
            ]
        if not rows:
            raise _bad(
                "No standard of the table matches. Words as torx, flange, self-locking, square, slotted, cross, set, "
                "washer, pin.",
                '{"search": "torx countersunk"}',
            )
        found = {
            k: f"{t['title']}, {next(iter(t['sizes']))} to {next(reversed(t['sizes']))}"
            for _, k, t in rows
        }
        ctx.formula = "list of the table"
        ctx.formatted = sentence(
            [
                f"{len(found)} standards: "
                + "; ".join(f"{k} {v}" for k, v in list(found.items())[:12])
            ]
        )
        ctx.warn("Call again with standard and size for the dimensions.")
        return {"standards": found, "count": len(found)}
    want = (
        re.sub(r"[^A-Z0-9-]", "", str(p["standard"]).upper())
        .removeprefix("DINENISO")
        .removeprefix("DINEN")
    )
    names = standard_names()
    name = (
        names.get(want)
        or names.get("ISO" + want)
        or names.get("EN" + want)
        or names.get("DIN" + want)
        or names.get("UNI" + want)
        or names.get(want + "-1")
    )
    if name is None:
        raise _bad(
            f"params.standard: {str(p['standard'])[:30]} is not in the table. Look for it with search, in words.",
            '{"search": "torx pan head"}',
        )
    t = table[name]
    sizes = t["sizes"]
    if p.get("size") is None and t["kind"] == "valve":
        holes = {
            k: {c: v if isinstance(v, str) else float(f"{v / 1e3:.9g}") for c, v in r.items()}
            for k, r in sizes.items()
        }
        ctx.formula = f"table of {name}"
        ctx.units = {"holes": "m"}
        ctx.formatted = sentence(
            [
                f"{name}, {t['title']}: "
                + "; ".join(
                    f"{k} at {r['x']:g}, {r['y']:g} "
                    + (r["thread"] if "thread" in r else f"d {r['hole']:g}")
                    for k, r in sizes.items()
                )
                + " (mm)"
            ]
        )
        ctx.warn(t["note"])
        return {
            "standard": name,
            "title": t["title"],
            "kind": "valve",
            "holes": holes,
            "meaning": t["columns"],
        }
    size = _pick(sizes, p.get("size", ""))
    if size is None:
        raise _bad(
            f"params.size: {name} has {_few(list(sizes))}.",
            json.dumps({"standard": name, "size": next(iter(sizes))}),
        )
    row = sizes[size]
    out: dict[str, Any] = {"standard": name, "title": t["title"], "kind": t["kind"], "size": size}
    units: dict[str, str] = t.get("units", {})
    si: dict[str, list[str]] = {}
    shown = []
    for k, v in row.items():
        unit = units.get(k, _UNITS.get(k, "mm"))
        label = k.replace("_", " ")
        if isinstance(v, str):
            out[k] = v
            shown.append(f"{label} {v}")
            continue
        factor, name_si = _SI[unit]
        many = v if isinstance(v, list) else [v]
        value = [int(x) if unit == "" and x == int(x) else float(f"{x * factor:.9g}") for x in many]
        out[k] = value if isinstance(v, list) else value[0]
        if name_si:
            si.setdefault(name_si, []).append(k)
        shown.append(
            f"{label} {'/'.join(f'{x:g}' for x in many)}"
            + (f" {unit}" if unit not in ("", "mm") else "")
        )
    _set(ctx, out, {" ".join(v): k for k, v in si.items()})
    if t.get("columns"):
        out["meaning"] = {k: t["columns"][k] for k in row if k in t["columns"]}
    ctx.formula = f"table of {name}"
    ctx.formatted = sentence([f"{name} {size}, {t['title']}: {', '.join(shown)}; lengths in mm"])
    ctx.warn(
        t.get("note")
        or "Largest sizes of the tolerance. Withdrawn DIN norms are still sold: some heads have other flats than the ISO ones."
    )
    return out


# ------------------------------------------------------------------ threads


@cache
def _pitches() -> dict[float, tuple[float, list[float]]]:
    """Diameter -> coarse pitch and the fine ones of hexagon screws and nuts."""
    coarse = {float(k[1:]): r["pitch"] for k, r in standards()["ISO 4014"]["sizes"].items()}
    fine: dict[float, set[float]] = {d: set() for d in coarse}
    for name, key in (("ISO 8676", "pitch"), ("DIN 934", "fine_pitch")):
        for k, r in standards()[name]["sizes"].items():
            d = float(k[1:].split("x")[0])
            v = r.get(key, [])
            if d in fine:
                fine[d] |= set(v if isinstance(v, list) else [v])
    for k in (*standards()["ISO 8673"]["sizes"],):
        d, _, rest = k[1:].partition("x")
        if float(d) in fine:
            fine[float(d)] |= {float(x) for x in rest.split("-")}
    return {d: (c, sorted(x for x in fine[d] if x < c)) for d, c in coarse.items()}


def thread(d: float, pitch: float) -> dict[str, float]:
    """Diameters (mm) and stress area (mm2) of an ISO metric thread."""
    d2, d3 = d - 0.649519 * pitch, d - 1.226869 * pitch
    return {
        "d2": d2,
        "d3": d3,
        "D1": d - 1.082532 * pitch,
        "area": math.pi / 4 * ((d2 + d3) / 2) ** 2,
    }


@op("thread_size", ("size", "pitch", "grade", "safety", "force"))
def _thread(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    text = _size(p.get("size", ""))
    m = re.fullmatch(r"M?(\d+(?:\.\d+)?)(?:x(\d+(?:\.\d+)?))?", text)
    if m is None:
        raise _bad(
            "params.size: M10, or M10x1 with its pitch.", '{"size": "M10x1.25", "grade": "8.8"}'
        )
    d = float(m[1])
    known = _pitches().get(d)
    if m[2] and p.get("pitch") is not None:
        raise _bad("Give the pitch once: in size or in pitch.")
    given = (
        float(m[2])
        if m[2]
        else need(p, "pitch", "length") * 1e3
        if p.get("pitch") is not None
        else None
    )
    if given is None and known is None:
        raise _bad(f"M{d:g} has no coarse pitch in the table: give it, as M{d:g}x1.")
    pitch = given if given is not None else known[0]  # type: ignore[index]
    if not 0.1 <= pitch <= 0.3 * d:
        raise _bad("params.pitch is small beside the diameter: 1.5 mm for M10.")
    t = thread(d, pitch)
    lead = math.degrees(math.atan(pitch / (math.pi * t["d2"])))
    series = "coarse" if known and pitch == known[0] else "fine"
    out: dict[str, Any] = {
        "size": f"M{d:g}" + ("" if series == "coarse" else f"x{pitch:g}"),
        "series": series,
        "pitch": pitch / 1e3,
        "pitch_diameter": t["d2"] / 1e3,
        "root_diameter": t["d3"] / 1e3,
        "nut_minor_diameter": t["D1"] / 1e3,
        "tap_hole": (d - pitch) / 1e3,
        "stress_area": t["area"] / 1e6,
        "lead_angle_deg": lead,
    }
    if known:
        out["pitches"] = [x / 1e3 for x in (known[0], *reversed(known[1]))]
    words = [
        f"{out['size']} ({series}): pitch {pitch:g} mm, drill {d - pitch:.4g} mm, stress area {t['area']:.4g} mm2"
    ]
    if known and known[1]:
        words.append(
            f"pitches of M{d:g}: {known[0]:g} coarse, {', '.join(f'{x:g}' for x in reversed(known[1]))} fine"
        )
    if p.get("grade") is not None:
        grade = choice(p, "grade", ("4.6", "4.8", "5.6", "5.8", "6.8", "8.8", "10.9", "12.9"))
        ultimate = float(grade.split(".")[0]) * 100
        yield_ = ultimate * float(grade.split(".")[1]) / 10
        out["yield_force"] = yield_ * t["area"]
        out["tensile_force"] = ultimate * t["area"]
        words.append(f"class {grade} yields at {fmt_sig(out['yield_force'] / 1e3, 4)} kN")
        if p.get("force") is not None:
            safety = number(p, "safety", None, 1.5)
            out["ok"] = need(p, "force", "force") * safety <= out["yield_force"]
            words.append("good" if out["ok"] else "NOT enough")
    elif p.get("force") is not None or p.get("safety") is not None:
        raise _bad("params.force and safety need grade.")
    _set(
        ctx,
        out,
        {
            "pitch pitch_diameter root_diameter nut_minor_diameter tap_hole pitches": "m",
            "stress_area": "m2",
            "lead_angle_deg": "deg",
            "yield_force tensile_force": "N",
        },
    )
    ctx.formula = "d2 = d - 0.6495 P; d3 = d - 1.2269 P; As = pi/4 ((d2 + d3)/2)^2; drill d - P"
    ctx.formatted = sentence(words)
    ctx.warn(
        "A fine pitch holds 5 to 15 % more, loosens less and suits thin walls; it strips sooner in soft "
        "metals and is hard to print: in "
        "plastic use coarse threads, inserts or nuts."
    )
    return out


# ------------------------------------------------------------------ set screws


@op(
    "set_screw_hold",
    ("size", "shaft", "count", "torque", "mu_point", "T_needed", "grip", "safety", "seat"),
)
def _hold(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    name = _size(p.get("size", ""))
    rows = standards()["ISO 4029"]["sizes"]
    if name not in rows:
        raise _bad(
            f"params.size: {', '.join(rows)}.", '{"size": "M4", "shaft": [8, "mm"], "count": 2}'
        )
    d, row = float(name[1:]), rows[name]
    shaft = need(p, "shaft", "length")
    # the key gives way first: torque of a hexagon key of hardened steel, 0.8 of its plastic torque at 800 MPa in shear
    s = row["key"] / 1e3
    limit = 0.8 * 0.185 * 1.3 * 800e6 * s**3
    torque = number(p, "torque", "torque", limit)
    if torque > limit * 1.0001:
        ctx.warn(
            f"More than {fmt_sig(limit, 3)} N m breaks the {row['key']:g} mm key or its socket."
        )
    push = torque / (0.2 * d / 1e3)
    seat = choice(p, "seat", ("round", "flat", "dimple"), "flat")
    mu = number(p, "mu_point", None, {"round": 0.25, "flat": 0.4, "dimple": 0.8}[seat])
    n = _count(p, "count", 1)
    safety = number(p, "safety", None, 2.0)
    # friction under the point and on the other side of the bore
    hold = n * push * (mu + 0.15) * shaft / 2 / safety
    slide = n * push * (mu + 0.15) / safety
    out: dict[str, Any] = {
        "tightening_torque": torque,
        "clamp_force": push,
        "holding_torque": hold,
        "holding_force": slide,
        "key": row["key"] / 1e3,
        "point_pressure": push / (math.pi / 4 * (row["point_d"] / 1e3) ** 2),
    }
    words = [
        f"{n} x {name} tightened with {fmt_sig(torque, 3)} N m: {fmt_sig(push, 3)} N on the shaft, hold "
        f"{fmt_sig(hold, 3)} N m and "
        f"{fmt_sig(slide, 3)} N along it"
    ]
    if p.get("T_needed") is not None:
        out["ok"] = hold >= need(p, "T_needed", "torque")
        words.append("good" if out["ok"] else "NOT enough: a clamp hub or a key")
    grip = _opt(p, "grip", "length", 0.0)
    if grip and grip < 1.2 * d / 1e3:
        ctx.warn("The thread in the hub is shorter than 1.2 diameters: it strips.")
    _set(
        ctx,
        out,
        {
            "tightening_torque holding_torque": "N*m",
            "clamp_force holding_force": "N",
            "key": "m",
            "point_pressure": "Pa",
        },
    )
    ctx.formula = "F = M/(0.2 d); T = n F (mu_point + 0.15) D/2/safety"
    ctx.formatted = sentence(words)
    ctx.warn(
        "An estimate by friction: round, flat or drilled seat 0.25, 0.4, 0.8. Two screws at 90 degrees hold "
        "better than at 180. In a "
        "printed hub put a nut or an insert behind the screw, and retighten after a day."
    )
    return out
