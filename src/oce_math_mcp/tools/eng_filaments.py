"""eng_calc: filaments for 3D printing (D196): properties from the data sheets of the makers, search by what the part needs.

data/filaments.json holds only what a data sheet states, with its address; a missing value stays missing. The notes of the
families (what they are good and bad at) are common workshop knowledge, not data of a maker.
"""

from __future__ import annotations

import json
import math
import re
from functools import cache
from importlib.resources import files
from typing import Any

from ..envelope import Ctx
from .common import yes_no
from .eng_base import choice, fmt_sig, need
from .eng_design import op, sentence
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt


@cache
def filaments() -> dict[str, dict[str, Any]]:
    path = files("oce_math_mcp").joinpath("data/filaments.json")
    return {x["id"]: x for x in json.loads(path.read_text(encoding="utf-8"))["products"]}


@cache
def families() -> dict[str, dict[str, str]]:
    path = files("oce_math_mcp").joinpath("data/filaments.json")
    return json.loads(path.read_text(encoding="utf-8"))["families"]


def _plain(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def filament(name: Any) -> dict[str, Any] | None:
    """A product by its id, or by maker and name."""
    if not isinstance(name, str):
        return None
    key = _plain(name)
    table = filaments()
    if key in table:
        return table[key]
    return next((x for x in table.values() if _plain(f"{x['maker']} {x['product']}") == key), None)


def softening(x: dict[str, Any]) -> float | None:
    """Temperature at which it bends under a light load: HDT at 0.45 MPa, else the glass transition of an amorphous plastic."""
    for key in ("hdt_0_45_C", "hdt_1_8_C", "hdt_unstated_C"):
        if x.get(key) is not None:
            return float(x[key])
    return None


_NUMBERS = {
    "density_g_cm3": ("density", 1e3, "kg/m3"),
    "tensile_strength_xy_MPa": ("strength", 1e6, "Pa"),
    "tensile_strength_z_MPa": ("strength_z", 1e6, "Pa"),
    "youngs_modulus_xy_MPa": ("E", 1e6, "Pa"),
    "youngs_modulus_z_MPa": ("E_z", 1e6, "Pa"),
    "flexural_strength_xy_MPa": ("flexural_strength", 1e6, "Pa"),
    "flexural_strength_z_MPa": ("flexural_strength_z", 1e6, "Pa"),
    "flexural_modulus_xy_MPa": ("flexural_modulus", 1e6, "Pa"),
    "flexural_modulus_z_MPa": ("flexural_modulus_z", 1e6, "Pa"),
    "elongation_break_xy_pct": ("elongation", 0.01, ""),
    "elongation_break_z_pct": ("elongation_z", 0.01, ""),
    "impact_xy_kJ_m2": ("impact", 1e3, "J/m2"),
    "impact_z_kJ_m2": ("impact_z", 1e3, "J/m2"),
    "hdt_0_45_C": ("hdt_0_45", 1.0, "C"),
    "hdt_1_8_C": ("hdt_1_8", 1.0, "C"),
    "hdt_unstated_C": ("hdt_load_not_stated", 1.0, "C"),
    "thermal_conductivity_W_mK": ("conductivity_across_layers", 1.0, "W/(m*K)"),
    "thermal_conductivity_in_plane_W_mK": ("conductivity_in_layers", 1.0, "W/(m*K)"),
    "vicat_C": ("vicat", 1.0, "C"),
    "glass_transition_C": ("glass_transition", 1.0, "C"),
    "melting_C": ("melting", 1.0, "C"),
    "water_uptake_pct": ("water_uptake", 0.01, ""),
    "drying_C": ("drying_temperature", 1.0, "C"),
    "drying_h": ("drying_time", 3600.0, "s"),
    "max_speed_mm_s": ("print_speed_max", 1e-3, "m/s"),
}
_TEXTS = (
    "maker",
    "product",
    "family",
    "fibre",
    "hardness",
    "strength_kind",
    "impact_method",
    "specimen",
    "specimen_note",
    "water_uptake_condition",
    "hardened_nozzle",
    "enclosure",
    "note",
    "source",
)


def _card(x: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {"id": x["id"]}
    for key in _TEXTS:
        if x.get(key) not in (None, ""):
            out[key] = x[key]
    for key, (name, scale, _) in _NUMBERS.items():
        if x.get(key) is not None:
            out[name] = float(f"{x[key] * scale:.12g}")
    for key, name in (
        ("nozzle_C", "nozzle"),
        ("bed_C", "bed"),
        ("chamber_C", "chamber"),
        ("fan_pct", "fan_percent"),
    ):
        if x.get(key):
            out[name] = x[key]
    return out


@op(
    "print_material",
    (
        "id",
        "family",
        "maker",
        "fibre",
        "temperature",
        "strength_min",
        "strength_z_min",
        "E_min",
        "elongation_min",
        "density_max",
        "no_enclosure",
        "conductive",
        "sort",
        "count",
    ),
)
def _material(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    table = filaments()
    notes = families()
    if p.get("id") is not None:
        x = filament(p["id"])
        if x is None:
            words = set(_plain(str(p["id"])).split("_"))
            near = sorted(table, key=lambda k: -len(words & set(k.split("_"))))[:6]
            raise _bad(
                f"params.id: {str(p['id'])[:40]!r} is not in the table. Similar: {', '.join(near)}.",
                '{"family": "PETG"}',
            )
        if len([k for k in p if p[k] is not None]) > 1:
            raise _bad("Give id alone, or the limits of a search.")
        out = _card(x)
        about = notes.get(x["family"])
        if about:
            out |= {"good": about["good"], "bad": about["bad"], "printing": about["printing"]}
        soft = softening(x)
        use = {k: out[k] for k in ("E", "strength", "strength_z") if k in out}
        if soft is not None:
            out["softening"] = soft
            use["softening"] = soft
        out["use_in"] = {"material": x["id"]}
        bits = [
            f"{fmt_sig(v / 1e6, 4)} MPa {t}"
            for k, t in (
                ("strength", "in the layers"),
                ("strength_z", "across them"),
                ("E", "modulus"),
            )
            if (v := use.get(k)) is not None
        ]
        text = [
            f"{x['maker']} {x['product']} ({x['family']}): "
            + (", ".join(bits) or "the sheet gives no strength by direction, see note")
        ]
        if soft is not None:
            text.append(f"softens at {soft:g} C")
        if "nozzle" in out:
            text.append(f"nozzle {out['nozzle'][0]:g} to {out['nozzle'][1]:g} C")
        _set(
            ctx,
            out,
            {name: unit for name, _, unit in _NUMBERS.values() if unit} | {"softening": "C"},
        )
        ctx.formula = "values of the data sheet of the maker"
        ctx.formatted = sentence(text)
        missing = [
            n
            for n, k in (
                ("strength across the layers", "tensile_strength_z_MPa"),
                ("modulus", "youngs_modulus_xy_MPa"),
                ("heat deflection temperature", "hdt_0_45_C"),
            )
            if x.get(k) is None
        ]
        if missing:
            ctx.warn(
                f"Not in the data sheet: {', '.join(missing)}. Nothing was guessed: measure it, or ask the maker."
            )
        if x.get("specimen") != "printed":
            ctx.warn(
                "The data sheet does not say that the specimens were printed: a printed part may have half of the "
                "strength."
            )
        ctx.warn(
            "Values of a data sheet, on good specimens: printer, speed, moisture and colour change them by 10 to "
            "30 %. Use them in the "
            "print_ operations and in plastic_gear with material = this id."
        )
        return out
    rows = list(table.values())
    if p.get("family") is not None:
        names = sorted({x["family"] for x in rows})
        want = _plain(str(p["family"]))
        found = [n for n in names if _plain(n) == want] or [n for n in names if want in _plain(n)]
        if not found:
            raise _bad(f"params.family: {', '.join(names)}.")
        rows = [x for x in rows if x["family"] in found]
    if p.get("maker") is not None:
        want = _plain(str(p["maker"]))
        if want == "sunlu":
            raise _bad(
                "SUNLU publishes no data sheet with values that could be read: its filaments are not in the table. "
                "Take the family "
                "(PLA, PETG, ...) of another maker as a guide and test a piece, or give measured values with "
                "material custom.",
                '{"family": "PETG"}',
            )
        makers = sorted({x["maker"] for x in table.values()})
        rows = [x for x in rows if want in _plain(x["maker"])]
        if not any(want in _plain(m) for m in makers):
            raise _bad(f"params.maker: {', '.join(makers)}.")
    if p.get("fibre") is not None:
        kind = choice(p, "fibre", ("none", "carbon", "glass", "other"))
        rows = [
            x
            for x in rows
            if (x.get("fibre") or "none") == kind
            or (kind == "other" and (x.get("fibre") or "none") not in ("none", "carbon", "glass"))
        ]
    if yes_no(p, "conductive"):
        rows = [
            x
            for x in rows
            if x.get("thermal_conductivity_W_mK") is not None
            or x.get("thermal_conductivity_in_plane_W_mK") is not None
        ]
    if yes_no(p, "no_enclosure"):
        rows = [x for x in rows if x.get("enclosure") in (False,)]
    if p.get("temperature") is not None:
        t = need(p, "temperature", None, positive=False)
        rows = [x for x in rows if (s := softening(x)) is not None and s >= t + 20]
    for key, name, kind in (
        ("strength_min", "tensile_strength_xy_MPa", "pressure"),
        ("strength_z_min", "tensile_strength_z_MPa", "pressure"),
        ("E_min", "youngs_modulus_xy_MPa", "pressure"),
        ("elongation_min", "elongation_break_xy_pct", None),
    ):
        if p.get(key) is not None:
            least = need(p, key, kind) / (1e6 if kind else 0.01)
            rows = [x for x in rows if x.get(name) is not None and x[name] >= least * (1 - 1e-9)]
    if p.get("density_max") is not None:
        most = _opt(p, "density_max", "density", math.inf) / 1e3
        rows = [
            x for x in rows if x.get("density_g_cm3") is not None and x["density_g_cm3"] <= most
        ]
    if not rows:
        raise _bad(
            "No filament of the table has all of this (a value missing in a data sheet excludes it): relax a limit."
        )
    by = choice(
        p,
        "sort",
        ("strength", "strength_z", "E", "temperature", "elongation", "impact"),
        "strength",
    )
    field = {
        "strength": "tensile_strength_xy_MPa",
        "strength_z": "tensile_strength_z_MPa",
        "E": "youngs_modulus_xy_MPa",
        "elongation": "elongation_break_xy_pct",
        "impact": "impact_xy_kJ_m2",
    }.get(by)
    value = (lambda x: softening(x)) if field is None else (lambda x: x.get(field))
    rows.sort(key=lambda x: (value(x) is None, -(value(x) or 0.0), x["id"]))
    most_rows = _count(p, "count", 8)
    short = [
        {
            k: v
            for k, v in {
                "id": x["id"],
                "family": x["family"],
                "strength_MPa": x.get("tensile_strength_xy_MPa"),
                "strength_z_MPa": x.get("tensile_strength_z_MPa"),
                "E_MPa": x.get("youngs_modulus_xy_MPa"),
                "softening_C": softening(x),
                "elongation_pct": x.get("elongation_break_xy_pct"),
                "density_g_cm3": x.get("density_g_cm3"),
                "conductivity_across": x.get("thermal_conductivity_W_mK"),
                "conductivity_in_layers": x.get("thermal_conductivity_in_plane_W_mK"),
                "enclosure": x.get("enclosure"),
            }.items()
            if v is not None
        }
        for x in rows[:most_rows]
    ]
    out = {"found": len(rows), "materials": short}
    seen = list(dict.fromkeys(x["family"] for x in rows[:most_rows]))
    out["families"] = {f: notes[f] for f in seen[:4] if f in notes}
    ctx.formula = "search in the data sheets of the makers"
    ctx.formatted = sentence(
        [f"{len(rows)} filaments, by {by}: " + ", ".join(f"{x['id']}" for x in short)]
    )
    ctx.warn(
        "temperature keeps the filaments that soften at least 20 C above it. Call again with id for every "
        "property and the source."
    )
    return out
