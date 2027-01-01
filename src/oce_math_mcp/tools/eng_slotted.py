"""eng_calc: slotted aluminium profiles of the makers, by name or chosen from the load (D198).

Table of data/slotted_profiles.json. Deflection and stress: beam with its own weight, a force F in the middle (at the tip of a
cantilever) and an even load q; f = F L^3/(k E I) + w L^4/(j E I).
"""

from __future__ import annotations

import json
import re
from functools import cache
from importlib.resources import files
from typing import Any

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need
from .eng_design import number, op, sentence
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _opt

_EXAMPLE = '{"profile": "45x45L", "length": [1, "m"], "F": [500, "N"]}'
# support -> k of F L^3/(k E I), j of w L^4/(j E I), moments of F and of w: F L/a, w L^2/b
_BEAMS = {"cantilever": (3, 8, 1, 2), "simple": (48, 384 / 5, 4, 8), "fixed": (192, 384, 8, 12)}


@cache
def slotted() -> dict[str, dict[str, Any]]:
    path = files("oce_math_mcp").joinpath("data/slotted_profiles.json")
    return json.loads(path.read_text(encoding="utf-8"))["makers"]


def _key(name: str) -> str:
    return re.sub(
        r"[\s_\-]+", "", name.upper().replace("×", "X").replace("°", "DEG").replace(",", ".")
    )


def _find(name: str, maker: str | None) -> list[tuple[str, str]]:
    want = _key(name)
    for m in slotted():
        first = _key(m.split(" ")[0])
        if want.startswith(first):
            maker, want = m, want.removeprefix(_key(m)).removeprefix(first)
    found = [
        (m, k)
        for m, t in slotted().items()
        if maker in (None, m)
        for k in t["rows"]
        if want in (_key(k), _key(k.partition(" ")[2]) if m == "item" else None)
    ]
    if not found:
        near = [
            f"{k} ({m})"
            for m, t in slotted().items()
            if maker in (None, m)
            for k in t["rows"]
            if want[:5] in _key(k)
        ]
        raise _bad(
            f"params.profile: {name[:40]} is not in the table. "
            + (f"Near: {', '.join(near[:12])}." if near else f"Makers: {', '.join(slotted())}."),
            _EXAMPLE,
        )
    return found


def _maker(raw: Any) -> str:
    want = _key(str(raw))
    hit = next((m for m in slotted() if want in _key(m) or _key(m) in want), None)
    if hit is None:
        raise _bad(f"params.maker: {', '.join(slotted())}.")
    return hit


@op(
    "slotted_profile",
    (
        *(
            "profile",
            "maker",
            "slot",
            "I_needed",
            "W_needed",
            "length",
            "F",
            "q",
            "support",
            "axis",
        ),
        *("deflection_max", "safety", "pull"),
    ),
)
def _slotted(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    maker = _maker(p["maker"]) if p.get("maker") is not None else None
    weak = choice(p, "axis", ("strong", "weak"), "strong") == "weak"
    safety = number(p, "safety", None, 2.0)
    support = choice(p, "support", tuple(_BEAMS), "simple")
    k, j, a, b = _BEAMS[support]
    loaded = p.get("length") is not None
    span = need(p, "length", "length") if loaded else 0.0
    force, even = _opt(p, "F", "force", 0.0), _opt(p, "q", "line_load", 0.0)
    if not loaded and any(p.get(x) is not None for x in ("F", "q", "deflection_max")):
        raise _bad("params.length: the span, for F, q or deflection_max.", _EXAMPLE)
    sag_max = _opt(p, "deflection_max", "length", span / 500)
    pull = _opt(p, "pull", "force", 0.0)
    i_min, w_min = _opt(p, "I_needed", "area_moment", 0.0), _opt(p, "W_needed", "volume", 0.0)

    def work(m: str, name: str) -> tuple[dict[str, Any], bool]:
        t = slotted()[m]
        slot, area, ix, iy, wx, wy, it, mass, part, slots = t["rows"][name]
        strong = ix >= iy
        inertia, modulus = (ix, wx) if strong != weak else (iy, wy)
        out: dict[str, Any] = {
            "maker": m,
            "profile": name,
            "slot": slot,
            "A": area / 1e4,
            "I": inertia / 1e8,
            "W": modulus / 1e6,
            "I_other": (iy if strong != weak else ix) / 1e8,
            "mass_per_length": mass,
        }
        if it is not None:
            out["It"] = it / 1e8
        if part:
            out["part_number"] = part
        good = [out["I"] >= i_min, out["W"] >= w_min]
        if slots:
            out["slot_force_nut"], out["slot_force_block"] = (float(x) for x in slots)
        if pull:
            if not slots:
                good.append(False)
            else:
                good.append(slots[0] >= safety * pull)
        if loaded:
            e, w = t["E"] * 1e6, mass * 9.80665 + even
            sag = force * span**3 / (k * e * out["I"]) + w * span**4 / (j * e * out["I"])
            stress = (force * span / a + w * span**2 / b) / out["W"]
            out |= {"deflection": sag, "stress": stress, "mass": mass * span}
            out["safety"] = t["Rp02"] * 1e6 / stress
            good += [sag <= sag_max, out["safety"] >= safety]
        return out, all(good)

    if p.get("profile") is not None:
        rows = [work(m, n) for m, n in _find(str(p["profile"]), maker)]
        if p.get("slot") is not None:
            rows = [r for r in rows if str(p["slot"]).strip() in str(r[0]["slot"]).split("/")]
            if not rows:
                raise _bad("params.slot: this profile has another slot.", _EXAMPLE)
        if len(rows) > 1:
            ctx.warn(
                "The same name is sold by "
                + ", ".join(r[0]["maker"] for r in rows)
                + ": shown the first; give maker."
            )
        out, fine = rows[0]
    else:
        if not (loaded or i_min or w_min or pull):
            raise _bad(
                "Give profile, or what it must hold: length with F or q, I_needed, W_needed or pull.",
                _EXAMPLE,
            )
        want = str(p["slot"]).strip() if p.get("slot") is not None else None
        fits = [
            r[0]
            for m, t in slotted().items()
            if maker in (None, m)
            for n, v in t["rows"].items()
            if want is None or want in str(v[0]).split("/")
            for r in (work(m, n),)
            if r[1]
        ]
        if not fits:
            raise _bad(
                "No profile of the table holds this: shorter span, more supports, or steel_profile."
            )
        out, fine = min(fits, key=lambda r: r["mass_per_length"]), True
    if p.get("profile") is None or loaded or i_min or w_min or pull:
        out["ok"] = fine
    ctx.formula = "f = F L^3/(k E I) + w L^4/(j E I), k and j 3, 8 (cantilever), 48, 76.8 (simple), 192, 384 (fixed); M/W"
    _set(
        ctx,
        out,
        {
            "A": "m^2",
            "I I_other It": "m^4",
            "W": "m^3",
            "mass_per_length": "kg/m",
            "mass": "kg",
            "deflection": "m",
            "stress": "Pa",
            "slot_force_nut slot_force_block": "N",
        },
    )
    words = [
        f"{out['maker']} {out['profile']}, slot {out['slot']}: {fmt_sig(out['mass_per_length'], 3)} kg/m, "
        f"I {fmt_sig(out['I'] * 1e8, 4)} cm4, W {fmt_sig(out['W'] * 1e6, 4)} cm3"
    ]
    if loaded:
        words.append(
            f"over {fmt_sig(span, 4)} m ({support}) it bends {fmt_sig(out['deflection'] * 1e3, 3)} mm "
            f"(limit {fmt_sig(sag_max * 1e3, 3)}), {fmt_sig(out['stress'] / 1e6, 3)} MPa, safety "
            f"{fmt_sig(out['safety'], 3)}"
        )
    if "ok" in out:
        words.append("good" if out["ok"] else "NOT enough")
    ctx.formatted = sentence(words)
    ctx.warn(
        "Own weight included. Slot forces are limits where the slot begins to yield: use half, or safety. "
        "The joints are usually "
        "weaker and softer than the profile: part_size gives the brackets and connectors. Long posts: "
        "euler_buckling with I of the "
        "weak axis. Without deflection_max the limit is the span over 500."
    )
    return out
