"""eng_calc: choice and tests of materials (D210): data of metals, plastics, rubbers and pure substances with their
source, indices of merit, names of steels and alloys, chemical resistance, corrosion, wear, tensile and impact tests,
transformation temperatures and hardness of steels.
"""

from __future__ import annotations

import json
import math
import re
from functools import cache
from importlib.resources import files
from typing import Any

import numpy as np
from scipy.optimize import least_squares

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, need
from .eng_design import number, op, sentence, share, table
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt

_FARADAY = 96485.33212
# property -> (factor to SI, unit, how it is written for the reader)
_PROPS: dict[str, tuple[float, str, str]] = {
    "yield_MPa": (1e6, "Pa", "yield {} MPa"),
    "tensile_MPa": (1e6, "Pa", "tensile {} MPa"),
    "tensile_max_MPa": (1e6, "Pa", "at most {} MPa"),
    "yield_max_MPa": (1e6, "Pa", "yield at most {} MPa"),
    "bending_MPa": (1e6, "Pa", "bending strength {} MPa"),
    "compressive_MPa": (1e6, "Pa", "compressive {} MPa"),
    "shear_MPa": (1e6, "Pa", "shear {} MPa"),
    "elongation_pct": (1, "%", "elongation {} %"),
    "impact_J": (1, "J", "impact {} J"),
    "hardness_HB": (1, "HB", "{} HB"),
    "hardness_max_HB": (1, "HB", "at most {} HB"),
    "hardness_HRC": (1, "HRC", "up to {} HRC"),
    "hardness_HRA": (1, "HRA", "{} HRA"),
    "shore_D": (1, "Shore D", "{} Shore D"),
    "shore_A_min": (1, "Shore A", "from {} Shore A"),
    "shore_A_max": (1, "Shore A", "to {} Shore A"),
    "mohs": (1, "Mohs", "Mohs {}"),
    "friction": (1, "1", "friction {}"),
    "E_GPa": (1e9, "Pa", "E {} GPa"),
    "density_kg_m3": (1, "kg/m3", "density {} kg/m3"),
    "expansion_um_mK": (1e-6, "1/K", "expansion {} um/(m K)"),
    "conductivity_W_mK": (1, "W/(m*K)", "conductivity {} W/(m K)"),
    "heat_J_kgK": (1, "J/(kg*K)", "specific heat {} J/(kg K)"),
    "sound_m_s": (1, "m/s", "sound {} m/s"),
    "bar_sound_m_s": (1, "m/s", "along a thin bar {} m/s"),
    "melting_C": (1, "C", "melts at {} C"),
    "liquidus_C": (1, "C", "liquid at {} C"),
    "boiling_C": (1, "C", "boils at {} C"),
    "bath_C": (1, "C", "bath at {} C"),
    "glass_C": (1, "C", "glass transition {} C"),
    "HDT_C": (1, "C", "deflection temperature {} C"),
    "T_min_C": (1, "C", "from {} C"),
    "T_max_C": (1, "C", "in service to {} C"),
    "T_short_C": (1, "C", "short time {} C"),
    "water_pct": (1, "%", "takes {} % of water"),
    "atomic_number": (1, "1", "number {}"),
    "electronegativity": (1, "1", "electronegativity {}"),
    "saturation_T": (1, "T", "saturates at {} T"),
    "coating_g_m2": (1, "g/m2", "{} g/m2 of zinc"),
    "coating_um": (1, "um", "{} um on a side"),
    "PREN": (1, "1", "PREN {}"),
    "C_max_pct": (1, "%", "carbon {} %"),
    "CEV_pct": (1, "%", "carbon equivalent at most {} %"),
    "LHV_MJ_kg": (1e6, "J/kg", "lower heating value {} MJ/kg"),
    "HHV_MJ_kg": (1e6, "J/kg", "higher heating value {} MJ/kg"),
    "shrinkage_min_pct": (1, "%", "shrinkage from {} %"),
    "shrinkage_max_pct": (1, "%", "to {} %"),
}


@cache
def _tables() -> dict[str, Any]:
    at = files("oce_math_mcp").joinpath("data")
    return {
        k: json.loads(at.joinpath(k + ".json").read_text(encoding="utf-8"))
        for k in ("engineering_materials", "chemical_resistance")
    }


@cache
def groups() -> tuple[str, ...]:
    """The families of the table."""
    return tuple(dict.fromkeys(r["group"] for r in _tables()["engineering_materials"]["rows"]))


def _flat(text: str) -> str:
    return re.sub(r"[^a-z0-9.,+]", "", text.lower())


def _words(text: str) -> list[str]:
    return [w for w in re.split(r"[^a-z0-9.,+]+", text.lower()) if w]


def _score(row: dict[str, Any], asked: str) -> int:
    """How well a row answers to a name: 4 the very name, 3 a whole word of it, 2 its beginning, 1 every word inside, 0 no."""
    names = [row["name"], row.get("number", ""), *row.get("also", [])]
    want, words = _flat(asked), _words(asked)
    best = 0
    for n in names:
        parts, whole = _words(n), _flat(n)
        if want == whole:
            best = max(best, 4)
        elif want in parts:
            best = max(best, 3)
        elif whole.startswith(want) and not (want[-1].isdigit() and whole[len(want)].isdigit()):
            best = max(best, 2)
    inside = {w for n in names for w in _words(n)} | set(_words(row.get("condition", "")))
    if not best and all(w in inside for w in words):
        best = 1
    return best


def _holds(row: dict[str, Any], size: float) -> bool:
    return row.get("size_min_mm", 0) <= size * 1e3 + 1e-9 and size * 1e3 <= row.get(
        "size_max_mm", math.inf
    )


def _shown(row: dict[str, Any]) -> str:
    made = [_PROPS[k][2].format(f"{row[k]:g}") for k in _PROPS if k in row]
    low, high = row.get("size_min_mm"), row.get("size_max_mm")
    size = f" ({low or 0:g} to {high:g} mm)" if high else f" (from {low:g} mm)" if low else ""
    return f"{row['name']}{size}: {', '.join(made)}"


def _out(row: dict[str, Any]) -> dict[str, Any]:
    src = row.get("source")
    sources = _tables()["engineering_materials"]["sources"]
    out = {k: row[k] for k in ("name", "group", "number", "condition", "also", "use") if k in row}
    out |= {re.sub(r"_(MPa|GPa|MJ_kg)$", "", k): row[k] * _PROPS[k][0] for k in _PROPS if k in row}
    if row.get("magnetic") is not None:
        out["magnetic"] = row["magnetic"]
    for key, said in (("borrowed", "of_the_same_metal"), ("middle", "middle_of_a_range")):
        if key in row:
            out[said] = [re.sub(r"_(MPa|GPa|MJ_kg)$", "", k) for k in row[key]]
    return out | {
        "least_values": row["guaranteed"],
        "source": None if src is None else sources[src],
    }


# names of every day -> the name in the table
_ALIAS = {
    "ergal": "7075", "anticorodal": "6082", "avional": "2024", "peraluman": "5083", "delrin": "POM-H", "acetal": "POM-C",
    "nylon": "PA6",
    "ertalon": "PA6", "brass": "CuZn37", "bronze": "CuSn8", "viton": "FKM", "silicone": "VMQ", "neoprene": "CR", "buna": "NBR",
    "polycarbonate": "PC", "polypropylene": "PP-H", "polyethylene": "PE-HD", "zamak": "Zamak 3",
    "inconel": "Inconel 625", "invar": "Invar 36",
}  # fmt: skip


_ROW_UNITS = {re.sub(r"_(MPa|GPa|MJ_kg)$", "", k): u for k, (_, u, _) in _PROPS.items()}


@op("material_data", ("name", "size", "condition", "group", "count", "T"))
def _data(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rows = _tables()["engineering_materials"]["rows"]
    if p.get("group") is not None:
        g = choice(p, "group", groups())
        rows = [r for r in rows if r["group"] == g]
    name = p.get("name")
    if name is None and p.get("group") is None:
        raise _bad(
            f"params.name is the material (S355J2, 1.4301, 42CrMo4, 6082, POM), or params.group: {', '.join(groups())}.",
            '{"name": "42CrMo4", "size": [30, "mm"]}',
        )
    if name is not None:
        if not isinstance(name, str) or not _flat(name):
            raise _bad("params.name is the name of a material in words.", '{"name": "1.4301"}')
        name = _ALIAS.get(name.strip().lower(), name)
        marks = [(_score(r, name), r) for r in rows]
        top = max((m for m, _ in marks), default=0)
        if not top and name.strip().lower() not in groups():
            head = _flat(re.split(r"[\s/]", name.strip())[0])[:4]
            near = sorted(
                {r["name"].split(" ")[0] for r in rows if head and head in _flat(r["name"])}
            )
            raise _bad(
                f"'{name}' is not in the table of {len(rows)} rows"
                + (f"; near names: {', '.join(near[:12])}" if near else "")
                + ". Ask the maker for its data sheet; material_name reads what the name of a steel says.",
            )
        rows = [r for m, r in marks if m == top]
        family = name.strip().lower()
        if (
            not top
            or family == "steel"
            or (family in groups() and not any("density_kg_m3" in r for r in rows))
        ):
            raise _bad(
                f"'{name}' is a family: give the grade, or the family as params.group, one of {', '.join(groups())}."
            )
    if p.get("condition") is not None:
        asked = _words(str(p["condition"]))
        kept = [
            r
            for r in rows
            if all(w in _words(r["name"] + " " + r.get("condition", "")) for w in asked)
        ]
        if not kept:
            raise _bad(
                "params.condition: in the table for it there are "
                + "; ".join(dict.fromkeys(r.get("condition", r["name"]) for r in rows[:12]))
            )
        rows = kept
    left = 0
    if p.get("size") is not None:
        size = need(p, "size", "length")
        kept = [r for r in rows if _holds(r, size)]
        if not kept:
            bands = [
                f"{r.get('size_min_mm', 0):g} to {r['size_max_mm']:g}"
                for r in rows
                if "size_max_mm" in r
            ]
            raise _bad(
                f"params.size: the sizes in the table are, in mm, {', '.join(dict.fromkeys(bands))}."
            )
        left, rows = len(rows) - len(kept), kept
    elif any("size_max_mm" in r for r in rows):
        ctx.warn("The strength changes with the thickness or the diameter: give size.")
    hot = celsius(p, "T") if p.get("T") is not None else None
    if hot is not None:
        rows = [r for r in rows if "hot_yield" in r]
        if not rows:
            raise _bad(
                "The table has the strength with the temperature only for steels for "
                "pressure and white metals: ask the maker, or creep for long times."
            )
        if not rows[0]["hot_yield"][0][0] <= hot <= rows[0]["hot_yield"][-1][0]:
            raise _bad(
                f"params.T: the table goes from {rows[0]['hot_yield'][0][0]} to {rows[0]['hot_yield'][-1][0]} C."
            )
        if hot > 370:
            ctx.warn(
                "Above about 370 C the steel creeps: the life in hours decides, not the yield."
            )
    many = _count(p, "count", 6)
    found, rows = len(rows), rows[:many]
    if any(not r["guaranteed"] for r in rows):
        ctx.warn(
            "The rows with least_values false are typical values of a maker, not values to guarantee."
        )
    ctx.formula = "table of makers and stockists, every row with its source (no computation)"
    ctx.units = {f"rows.{k}": u for k, u in _ROW_UNITS.items() if any(k in _out(r) for r in rows)}
    left_out = [f"{found - len(rows)} more rows: give size, condition or count"]
    shown, out = [_shown(r) for r in rows], [_out(r) for r in rows]
    if hot is not None:
        for i, r in enumerate(rows):
            at = float(np.interp(hot, *np.array(r["hot_yield"]).T))
            out[i]["yield_at_T"] = at * 1e6
            shown[i] += f", yield {fmt_sig(at, 4)} MPa at {hot:g} C"
        ctx.units["rows.yield_at_T"] = "Pa"
    ctx.formatted = sentence(shown + (left_out if found > len(rows) else []))
    return {"rows": out, "found": found, "other_sizes": left}


_NOT_SOLID = (
    "element",
    "fibre",
    "hard metal",
    "bearing metal",
    "brazing alloy",
    "soft magnetic",
    "low melting alloy",
    "zinc coating",
    "cooling bath",
    "pure substance",
    "substance",
    "fuel",
    "casting shrinkage",
    "mineral",
    "rubber",
    "solder",
)
# goal -> (index in words, function of a row in SI, properties needed)
_GOALS: dict[str, tuple[str, str, tuple[str, ...]]] = {
    "light_strong_tie": ("yield / density", "y / rho", ("yield_MPa", "density_kg_m3")),
    "light_strong_beam": ("yield^(2/3) / density", "y ** (2 / 3) / rho", ("yield_MPa", "density_kg_m3")),
    "light_strong_panel": ("yield^(1/2) / density", "y ** 0.5 / rho", ("yield_MPa", "density_kg_m3")),
    "light_stiff_tie": ("E / density", "e / rho", ("E_GPa", "density_kg_m3")),
    "light_stiff_beam": ("E^(1/2) / density", "e ** 0.5 / rho", ("E_GPa", "density_kg_m3")),
    "light_stiff_panel": ("E^(1/3) / density", "e ** (1 / 3) / rho", ("E_GPa", "density_kg_m3")),
    "spring": ("yield^2 / E", "y ** 2 / e", ("yield_MPa", "E_GPa")),
    "flexure": ("yield / E", "y / e", ("yield_MPa", "E_GPa")),
    "heat_sink": ("conductivity / density", "k / rho", ("conductivity_W_mK", "density_kg_m3")),
    "still_with_heat": ("conductivity / expansion", "k / a", ("conductivity_W_mK", "expansion_um_mK")),
    "least_thermal_stress": ("yield / (E expansion)", "y / (e * a)", ("yield_MPa", "E_GPa", "expansion_um_mK")),
}  # fmt: skip


def merit(goal: str, row: dict[str, Any]) -> float:
    """The index of merit of a row, in SI units."""
    y, e = row.get("yield_MPa", 0) * 1e6, row.get("E_GPa", 0) * 1e9
    rho, k, a = (
        row.get("density_kg_m3", 0),
        row.get("conductivity_W_mK", 0),
        row.get("expansion_um_mK", 0) * 1e-6,
    )
    return {
        "light_strong_tie": lambda: y / rho,
        "light_strong_beam": lambda: y ** (2 / 3) / rho,
        "light_strong_panel": lambda: math.sqrt(y) / rho,
        "light_stiff_tie": lambda: e / rho,
        "light_stiff_beam": lambda: math.sqrt(e) / rho,
        "light_stiff_panel": lambda: e ** (1 / 3) / rho,
        "spring": lambda: y * y / e,
        "flexure": lambda: y / e,
        "heat_sink": lambda: k / rho,
        "still_with_heat": lambda: k / a,
        "least_thermal_stress": lambda: y / (e * a),
    }[goal]()


def _family(name: str) -> str:
    """42CrMo4 of '42CrMo4 +QT 16-40', EN AW-7020 of 'EN AW-7020 T6 ...'."""
    m = re.match(r"(EN AW-\S+|Ti-6Al-4V|Ti grade \d+|[A-Z]\w+ \d{2,3}\b|1\.\d{4}|\S+)", name)
    return m[1] if m else name


_LEAST = (
    ("yield_min", "yield_MPa", "pressure", 1e6),
    ("tensile_min", "tensile_MPa", "pressure", 1e6),
    ("E_min", "E_GPa", "pressure", 1e9),
    ("conductivity_min", "conductivity_W_mK", "thermal_conductivity", 1.0),
    ("elongation_min", "elongation_pct", None, 1.0),
)


@op(
    "material_select",
    (
        "goal", "groups", "size", "yield_min", "tensile_min", "E_min", "conductivity_min", "elongation_min", "density_max",
        "T_service", "magnetic", "prices", "count",
    ),
)  # fmt: skip
def _select(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    goal = choice(p, "goal", tuple(_GOALS))
    words, _, wanted = _GOALS[goal]
    chosen = p.get("groups")
    solid = [g for g in groups() if g not in _NOT_SOLID]
    if chosen is not None and (
        not isinstance(chosen, list) or not chosen or any(g not in solid for g in chosen)
    ):
        raise _bad(f"params.groups: a list of {', '.join(solid)}.", '{"groups": ["aluminium"]}')
    rows = [
        r for r in _tables()["engineering_materials"]["rows"] if r["group"] in (chosen or solid)
    ]
    limits = [(c, need(p, k, kind) / f) for k, c, kind, f in _LEAST if p.get(k) is not None]
    heavy = need(p, "density_max", "density") if p.get("density_max") is not None else math.inf
    hot = celsius(p, "T_service") if p.get("T_service") is not None else None
    size = need(p, "size", "length") if p.get("size") is not None else None
    pull = choice(p, "magnetic", ("yes", "no")) if p.get("magnetic") is not None else None
    prices = p.get("prices")
    if prices is not None:
        if not isinstance(prices, dict) or any(k not in solid for k in prices):
            raise _bad(
                f"params.prices: price of a kg by family, of {', '.join(solid)}.",
                '{"prices": {"aluminium": 5}}',
            )
        prices = {k: need(prices, k, None) for k in prices}
        if "density_kg_m3" not in wanted:
            raise _bad("params.prices counts only with a goal where the weight counts.")
    need_it = {*wanted, *(c for c, _ in limits)}
    best: dict[str, tuple[float, dict[str, Any]]] = {}
    blind = tried = 0
    for r in rows:
        if size is not None and not _holds(r, size):
            continue
        tried += 1
        if any(c not in r for c in need_it) or (prices is not None and r["group"] not in prices):
            blind += 1
            continue
        if (
            hot is not None
            and r["group"] == "plastic"
            and ("T_max_C" not in r or hot > r["T_max_C"])
        ):
            continue
        if (
            any(r[c] < least * (1 - 1e-9) for c, least in limits)
            or r.get("density_kg_m3", 0) > heavy
        ):
            continue
        iron = r.get("magnetic")
        if iron is None:
            iron = r["group"] in (
                "structural steel",
                "heat treatable steel",
                "tool steel",
                "cast iron",
            )
        if pull is not None and iron != (pull == "yes"):
            continue
        value = merit(goal, r) / (prices[r["group"]] if prices else 1)
        name = _family(r["name"])
        if name not in best or value > best[name][0]:
            best[name] = (value, r)
    if not best:
        raise _bad(
            f"No material of the table holds all this: {tried} rows tried, {blind} without a datum that is asked. Loosen a limit."
        )
    order = sorted(best.values(), key=lambda x: -x[0])
    shown = order[: _count(p, "count", 6)]
    top = shown[0][0]
    if hot is not None and hot > 100:
        ctx.warn(
            f"The strengths are those at room temperature: at {hot:g} C ask for the curve of the metal. Only plastics were cut."
        )
    if any(not r["guaranteed"] for _, r in shown):
        ctx.warn(
            "Some of these are typical values of a maker: verify them with the least values of the standard."
        )
    ctx.formula = f"index of merit {words}{' / price' if prices else ''}, larger is better"
    ctx.units = {
        f"materials.{k}": u for k, u in _ROW_UNITS.items() if any(k in _out(r) for _, r in shown)
    }
    ctx.formatted = sentence(
        [f"{r['name']} {fmt_sig(v / top * 100, 3)} %" for v, r in shown]
        + [f"{len(order)} materials hold the limits, {blind} rows lacked a datum"]
    )
    return {
        "materials": [_out(r) | {"index": v, "share_of_best": v / top} for v, r in shown],
        "hold": len(order),
        "rows_without_data": blind,
        "index": words,
    }


# ------------------------------------------------------------------ names

_USE = {
    "S": "structural steel", "P": "steel for pressure", "L": "steel for pipelines", "E": "engineering steel",
    "B": "steel for reinforced concrete", "Y": "prestressing steel", "R": "rail steel", "D": "flat product for cold forming",
    "H": "high strength flat product for cold forming",
}  # fmt: skip
_GRADE = {
    "JR": "27 J at 20 C", "J0": "27 J at 0 C", "J2": "27 J at -20 C", "K2": "40 J at -20 C", "NL": "normalised, 27 J at -50 C",
    "ML": "thermomechanical rolling, 27 J at -50 C", "QL1": "quenched and tempered, 30 J at -60 C",
    "QL": "quenched and tempered, 30 J at -40 C",
    "N": "normalised, 40 J at -20 C", "M": "thermomechanical rolling, 40 J at -20 C",
    "Q": "quenched and tempered, 30 J at -20 C", "W": "weather resistant", "H": "hollow section or high temperature",
    "G1": "rimmed", "G2": "not rimmed", "G3": "state of delivery fixed", "G4": "state of delivery fixed",
}  # fmt: skip
_TREAT = {
    "+AR": "as rolled", "+N": "normalised", "+QT": "quenched and tempered", "+A": "soft annealed", "+C": "cold drawn",
    "+SH": "peeled", "+M": "thermomechanical rolling", "+U": "untreated", "+Z": "hot dip galvanized", "+ZE": "electrogalvanized",
    "+AT": "solution annealed", "+S": "fit for cold shearing", "+CR": "cold rolled", "+FP": "ferrite and pearlite",
}  # fmt: skip
_BY = {"Cr": 4, "Co": 4, "Mn": 4, "Ni": 4, "Si": 4, "W": 4, "Ce": 100, "N": 100, "P": 100, "S": 100, "B": 1000} | dict.fromkeys(
    ("Al", "Be", "Cu", "Mo", "Nb", "Pb", "Ta", "Ti", "V", "Zr"), 10
)  # fmt: skip
_SERIES = {
    "1": "aluminium at least 99 %", "2": "with copper, hardens with age", "3": "with manganese, not hardened by heat",
    "4": "with silicon", "5": "with magnesium, not hardened by heat, good in the sea",
    "6": "with magnesium and silicon, hardens with age", "7": "with zinc, hardens with age, the strongest",
    "8": "other elements",
}  # fmt: skip
_TEMPER = {
    "F": "as made", "O": "annealed", "T3": "quenched, cold worked, aged at room temperature",
    "T4": "quenched and aged at room temperature",
    "T5": "cooled from the press and aged in the oven", "T6": "quenched and aged in the oven",
    "T7": "quenched and overaged, better against stress corrosion", "T8": "quenched, cold worked, aged in the oven",
    "H1": "cold worked", "H2": "cold worked and partly annealed", "H3": "cold worked and stabilised", "W": "quenched, unstable",
}  # fmt: skip


def _mix(symbols: str, amounts: str) -> dict[str, float]:
    """CrMo with 4 -> Cr 1 %; the amounts go in the order of the symbols."""
    names = re.findall(r"[A-Z][a-z]?", symbols)
    values = [float(v) for v in re.split(r"-", amounts) if v] if amounts else []
    if any(n not in _BY for n in names) or len(values) > len(names):
        raise _bad(
            f"params.name: '{symbols}{amounts}' is not a list of elements with their amounts."
        )
    return {n: v / _BY[n] for n, v in zip(names, values, strict=False)}


@op("material_name", ("name",))
def _name(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("name")
    if not isinstance(raw, str) or not raw.strip():
        raise _bad("params.name is the name to read, such as S355J2+N.", '{"name": "42CrMo4+QT"}')
    text = re.sub(r"^EN[\s-]+(?=G|AW)", "", raw.strip())
    main, *after = re.split(r"(?=\+)", text.replace(" ", ""))
    out: dict[str, Any] = {"name": raw.strip()}
    said: list[str] = []
    treat = [_TREAT.get(re.sub(r"(?<=Z)\d+$", "", a), a[1:]) for a in after]
    coat = next((int(a[2:]) for a in after if re.fullmatch(r"\+Z\d+", a)), None)
    cast = bool(re.match(r"G(?!J)[A-Z0-9]", main))
    body = main[1:] if cast else main
    if m := re.fullmatch(r"GJ([LSMNV])([WB]?)-?(\d{3,4})(?:-(\d+))?(?:-(LT|RT))?", main):
        kind = {
            "L": "flake (grey) iron",
            "S": "spheroidal (ductile) iron",
            "M": "malleable iron",
            "N": "wear resistant iron",
            "V": "compacted iron",
        }[m[1]]
        out |= {"kind": "cast iron, " + kind, "tensile": float(m[3]) * 1e6}
        said = [out["kind"], f"tensile at least {m[3]} MPa"]
        if m[4]:
            out["elongation_pct"] = float(m[4])
            said.append(f"elongation at least {m[4]} %")
        if m[5]:
            said.append(
                "impact guaranteed at " + ("low" if m[5] == "LT" else "room") + " temperature"
            )
    elif m := re.fullmatch(r"(?:AW-?)?([1-8])(\d{3})[A-Z]?(?:-?([FOW]|[TH]\d{1,4}))?", body):
        out |= {"kind": "aluminium alloy", "series": _SERIES[m[1]]}
        said = [f"wrought aluminium, series {m[1]}000: {_SERIES[m[1]]}"]
        if m[3]:
            out["temper"] = _TEMPER.get(
                m[3][:2], _TEMPER.get(m[3][:1], "see the standard of the product")
            )
            said.append(f"{m[3]}: {out['temper']}")
    elif m := re.fullmatch(r"HS(\d+(?:-\d+){2,3})[A-Z]?", body):
        parts = [float(x) for x in m[1].split("-")]
        out |= {
            "kind": "high speed steel",
            "composition": dict(zip(("W", "Mo", "V", "Co"), parts, strict=False)),
        }
        said = [
            "high speed steel",
            ", ".join(f"{k} {v:g} %" for k, v in out["composition"].items()),
        ]
    elif m := re.fullmatch(r"([SPLEBYRHD])(\d{3,4})(.*)", body):
        value, rest = float(m[2]), m[3]
        strong = m[1] in "YR"
        out |= {"kind": _USE[m[1]], "tensile" if strong else "yield": value * 1e6}
        said = [
            _USE[m[1]],
            f"{'tensile' if strong else 'yield'} at least {m[2]} MPa for the thinnest size",
        ]
        found = []
        while rest:
            key = next(
                (k for k in sorted(_GRADE, key=len, reverse=True) if rest.startswith(k)), None
            )
            if key is None:
                said.append(f"'{rest}' is in the standard of the product")
                break
            found.append(_GRADE[key])
            rest = rest[len(key) :]
        if found:
            out["grade"] = found
            said += found
    elif m := re.fullmatch(r"D([CXD])(\d\d).*", body):
        out["kind"] = {
            "C": "cold rolled",
            "D": "hot rolled for cold forming",
            "X": "either rolling",
        }[m[1]] + " sheet for cold forming"
        said = [out["kind"], f"number {m[2]}: the larger, the deeper it can be drawn"]
    elif m := re.fullmatch(r"X(\d+)([A-Z][A-Za-z]*?)((?:\d+(?:-\d+)*)?)", body):
        names = re.findall(r"[A-Z][a-z]?", m[2])
        values = [float(v) for v in m[3].split("-") if v]
        mix = {"C": float(m[1]) / 100} | dict(zip(names, values, strict=False))
        rust = mix.get("Cr", 0) >= 10.5 and mix["C"] <= 1.2
        out |= {"kind": "stainless steel" if rust else "high alloy steel", "composition": mix}
        said = [out["kind"], ", ".join(f"{k} {v:g} %" for k, v in mix.items())]
        if rust and "Mo" in mix:
            out["PREN"] = mix["Cr"] + 3.3 * mix["Mo"]
            said.append(f"pitting number at least {fmt_sig(out['PREN'], 3)}, nitrogen not counted")
    elif m := re.fullmatch(r"C(\d+)([A-Z]?)", body):
        c = float(m[1]) / 100
        tail = {
            "E": "least sulfur fixed",
            "R": "sulfur within a range, easier to cut",
            "D": "for wire drawing",
            "S": "for springs",
            "U": "for tools",
            "W": "for welding wire",
            "C": "for cold heading",
        }
        out |= {"kind": "carbon steel", "composition": {"C": c}}
        said = [
            "carbon steel, not alloyed",
            f"carbon {c:g} %",
            *([tail[m[2]]] if m[2] in tail else []),
        ]
    elif m := re.fullmatch(r"(\d+)([A-Z][A-Za-z]*?)((?:\d+(?:-\d+)*)?)", body):
        mix = {"C": float(m[1]) / 100} | _mix(m[2], m[3])
        rest = [n for n in re.findall(r"[A-Z][a-z]?", m[2]) if n not in mix]
        out |= {"kind": "low alloy steel", "composition": mix, "also_has": rest}
        said = ["low alloy steel", ", ".join(f"{k} {v:g} %" for k, v in mix.items())]
        if rest:
            said.append(f"some {', '.join(rest)}, without an amount in the name")
    elif m := re.fullmatch(r"(Cu|Ni|Ti|Mg|Zn)((?:[A-Z][a-z]?\d*(?:,\d+)?)+)", body):
        mix = {
            a: float(b.replace(",", "."))
            for a, b in re.findall(r"([A-Z][a-z]?)(\d+(?:,\d+)?)", m[2])
        }
        out |= {
            "kind": {
                "Cu": "copper",
                "Ni": "nickel",
                "Ti": "titanium",
                "Mg": "magnesium",
                "Zn": "zinc",
            }[m[1]]
            + " alloy",
            "composition": mix,
        }
        if m[1] == "Cu" and "Zn" in mix:
            out["kind"] += " (brass)"
        elif m[1] == "Cu" and "Sn" in mix:
            out["kind"] += " (bronze)"
        said = [out["kind"], ", ".join(f"{k} {v:g} %" for k, v in mix.items())]
    else:
        raise _bad(
            f"params.name: '{raw}' is not a name by composition or strength. For a number such as 1.7225 or 304: material_data.",
            '{"name": "X5CrNi18-10"}',
        )
    if cast:
        out["cast"] = True
        said.append("casting")
    if treat:
        out["treatment"] = treat
        said += treat
    if coat:
        out["coating_mass"] = coat / 1e3
        out["coating_side"] = coat / 1e3 / 2 / 7140
        said.append(
            f"{coat} g/m2 of zinc on the two sides, about {fmt_sig(out['coating_side'] * 1e6, 3)} um a side"
        )
    ctx.formula = (
        "EN 10027-1: amounts divided by 4 (Cr Co Mn Ni Si W), 10 (Al Mo Ti V ...), 100 (C N P S), 1000 (B); "
        "after X as written"
    )
    _set(
        ctx,
        out,
        {
            "yield tensile": "Pa",
            "coating_mass": "kg/m2",
            "coating_side": "m",
            "elongation_pct": "%",
        },
    )
    ctx.formatted = sentence(said)
    return out


# ------------------------------------------------------------------ chemicals, corrosion, wear

_RATING = {"A": "good", "B": "little attack", "C": "limited", "D": "not suitable"}


@op("chemical_resistance", ("medium", "material", "T"))
def _chemical(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    media = _tables()["chemical_resistance"]["media"]
    asked = p.get("medium")
    if not isinstance(asked, str) or not _words(asked):
        raise _bad(
            "params.medium is the liquid or the gas, in English.", '{"medium": "acetic acid"}'
        )
    want = _words(asked)
    found = [m for m in media if all(any(w.startswith(a) for w in _words(m)) for a in want)]
    found.sort(key=lambda m: (_words(m) != want, not _flat(m).startswith(_flat(asked)), len(m)))
    if not found:
        near = [m for m in media if any(a[:5] in m.lower() for a in want if len(a) > 3)]
        raise _bad(
            f"'{asked}' is not in the table of {len(media)} media"
            + (f"; near: {'; '.join(near[:10])}" if near else "")
            + ". Ask the maker of the seal or of the pipe, and try a sample."
        )
    hot = celsius(p, "T", 20.0)
    kinds = sorted({k.split(" ")[0] if k.endswith(" C") else k for v in media.values() for k in v})
    only = p.get("material")
    if only is not None:
        alias = {
            "PE": "HDPE",
            "PE-HD": "HDPE",
            "PP": "PP-H",
            "VITON": "FKM",
            "FPM": "FKM",
            "BUNA": "NBR",
            "SILICONE": "VMQ",
            "NEOPRENE": "CR",
            "PVC-U": "PVC",
            "PUR": "AU",
            "PU": "AU",
        }
        named = alias.get(str(only).upper(), str(only))
        only = next((k for k in kinds if k.upper() == named.upper()), None)
        if only is None:
            raise _bad(f"params.material: one of {', '.join(kinds)}.")
    rows = []
    for m in found[:5]:
        marks: dict[str, str] = {}
        for k, v in media[m].items():
            base = k.split(" ")[0] if k.endswith(" C") else k
            if only is not None and base != only:
                continue
            if (k.endswith(" 20 C") and hot > 30) or (k.endswith(" 50 C") and hot <= 30):
                continue
            marks[base] = v
        if marks:
            rows.append(
                {
                    "medium": m,
                    "ratings": marks,
                    "good": sorted(k for k, v in marks.items() if v == "A"),
                }
            )
    if not rows:
        raise _bad(f"The table has '{found[0]}', but no value for {only}.")
    if hot > 50:
        ctx.warn(
            f"At {hot:g} C the table says nothing: it stops at 50 C for the plastics, and the rubbers are at room temperature."
        )
    elif hot > 30:
        ctx.warn("The plastics are at 50 C, the rubbers at room temperature.")
    ctx.warn(
        "A guide, not a proof: concentration, stress and mixtures change the answer. Try a sample in the real liquid."
    )
    first = rows[0]
    said = (
        [f"{first['medium']} with {only}: {_RATING[first['ratings'][only]]}"]
        if only
        else [f"{first['medium']}: good {', '.join(first['good']) or 'none'}"]
        + [
            f"{_RATING[g]} {', '.join(x)}"
            for g in "BCD"
            if (x := sorted(k for k, v in first["ratings"].items() if v == g))
        ]
    )
    if len(found) > 1:
        said.append(f"other rows: {', '.join(found[1:6])}")
    ctx.formula = "guides of two makers; A good, B little attack, C limited, D not suitable"
    ctx.formatted = sentence(said)
    return {
        "rows": rows,
        "found": len(found),
        "sources": _tables()["chemical_resistance"]["sources"],
    }


@op(
    "corrosion_rate",
    (
        "mass_loss",
        "area",
        "time",
        "density",
        "current_density",
        "M",
        "electrons",
        "cathode_ratio",
        "thickness",
        "life",
        "rate",
    ),
)
def _corrosion(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    ways = [k for k in ("mass_loss", "current_density", "rate") if p.get(k) is not None]
    if len(ways) != 1:
        raise _bad(
            "Give one of mass_loss (with area and time), current_density (with M and electrons) or rate.",
            '{"mass_loss": [3, "g"], "area": [0.02, "m2"], "time": [90, "day"], "density": 7850}',
        )
    extra = {
        "mass_loss": ("current_density M electrons cathode_ratio", ("area", "time")),
        "current_density": ("area time", ("M", "electrons")),
        "rate": ("area time density M electrons", ()),
    }[ways[0]]
    if odd := [k for k in extra[0].split() if p.get(k) is not None]:
        raise _bad(f"params.{odd[0]} does not count with {ways[0]}.")
    if ways[0] == "mass_loss":
        speed = need(p, "mass_loss", "mass") / (
            need(p, "density", "density") * need(p, "area", "area") * need(p, "time", "time")
        )
    elif ways[0] == "current_density":
        i = need(p, "current_density", "current_density")
        speed = (
            i
            * need(p, "M", "molar_mass")
            / (_count(p, "electrons") * _FARADAY * need(p, "density", "density"))
        )
    else:
        speed = need(p, "rate", "velocity")
    ratio = number(p, "cathode_ratio", None, 1.0)
    speed *= ratio
    year = 365.25 * 86400
    out: dict[str, Any] = {"rate": speed, "loss_per_year": speed * year}
    said = [f"{fmt_sig(speed * year * 1e3, 4)} mm lost in a year"]
    if ratio != 1:
        said.append(
            f"with a cathode {ratio:g} times the anode, that all the current leaves from the anode"
        )
    if p.get("life") is not None:
        out["allowance"] = speed * need(p, "life", "time")
        said.append(f"allowance {fmt_sig(out['allowance'] * 1e3, 4)} mm for the life asked")
    if p.get("thickness") is not None:
        t = need(p, "thickness", "length")
        out["time_to_hole"] = t / speed
        said.append(f"{fmt_sig(t * 1e3, 4)} mm are eaten in {fmt_sig(t / speed / year, 4)} years")
        if "allowance" in out:
            out["ok"] = out["allowance"] < t
    ctx.warn(
        "An even loss: pits and crevices go deeper, often several times. Chlorides on stainless steel make pits, not this."
    )
    ctx.formula = "rate = m / (density area time) = i M / (z F density), times cathode area / anode area for a couple"
    _set(ctx, out, {"rate": "m/s", "loss_per_year allowance": "m", "time_to_hole": "s"})
    ctx.formatted = sentence(said)
    return out


@op(
    "wear_rate",
    ("F", "hardness", "K", "k", "distance", "speed", "time", "area", "depth_max", "volume", "duty"),
)
def _wear(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f = need(p, "F", "force")
    if p.get("distance") is not None:
        if any(p.get(x) is not None for x in ("speed", "time", "duty")):
            raise _bad("Give distance, or speed with time.")
        s = need(p, "distance", "length")
    else:
        s = need(p, "speed", "velocity") * need(p, "time", "time") * share(p, "duty", 1.0)
    out: dict[str, Any] = {"distance": s}
    if p.get("volume") is not None:
        if p.get("k") is not None or p.get("K") is not None:
            raise _bad("With the volume lost in the test, k is what is found: leave out k and K.")
        lost = need(p, "volume", "volume")
        rate = lost / (f * s)
        if p.get("hardness") is not None:
            out["K"] = rate * need(p, "hardness", "pressure")
    elif p.get("k") is not None:
        if p.get("K") is not None or p.get("hardness") is not None:
            raise _bad("params.k already holds the hardness: leave out K and hardness.")
        rate = need(p, "k", None)
    else:
        rate = need(p, "K", None) / need(p, "hardness", "pressure")
    lost = rate * f * s
    out |= {"wear_factor": rate, "volume": lost}
    said = [
        f"{fmt_sig(lost * 1e9, 4)} mm3 lost in {fmt_sig(s / 1e3, 4)} km",
        f"wear factor {fmt_sig(rate * 1e15, 3)}e-6 mm3/(N m)",
    ]
    if p.get("area") is not None:
        out["depth"] = lost / need(p, "area", "area")
        said.append(f"depth {fmt_sig(out['depth'] * 1e6, 4)} um")
        if p.get("depth_max") is not None:
            most = need(p, "depth_max", "length")
            out["distance_allowed"] = s * most / out["depth"]
            out["ok"] = out["depth"] <= most
            said.append(
                f"{fmt_sig(out['distance_allowed'] / 1e3, 4)} km until {fmt_sig(most * 1e3, 4)} mm are gone"
            )
    elif p.get("depth_max") is not None:
        raise _bad("params.depth_max needs area, the surface that wears.")
    ctx.warn(
        "K changes by 10 times and more with the lubricant and the dust: take it from a test of the same pair."
    )
    ctx.formula = "V = K F s / H = k F s (Archard); depth = V / area"
    _set(
        ctx,
        out,
        {"distance distance_allowed": "m", "volume": "m3", "wear_factor": "m3/(N*m)", "depth": "m"},
    )
    ctx.formatted = sentence(said)
    return out


@op("sliding_material", ("F", "area", "p", "speed", "T", "material", "depth_max"))
def _sliding(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    data = _tables()["engineering_materials"]["sliding"]
    press = (
        need(p, "p", "pressure")
        if p.get("p") is not None
        else need(p, "F", "force") / need(p, "area", "area")
    )
    if p.get("p") is not None and (p.get("F") is not None or p.get("area") is not None):
        raise _bad("Give p, or F with area.")
    v, hot = need(p, "speed", "velocity"), celsius(p, "T", 20.0)
    deep = need(p, "depth_max", "length") if p.get("depth_max") is not None else None
    only = choice(p, "material", tuple(data["rows"])) if p.get("material") is not None else None
    rows = []
    for name, r in data["rows"].items():
        if only is not None and name != only:
            continue
        use = {
            "pressure": press / (r["p_MPa"] * 1e6) if "p_MPa" in r else None,
            "speed": v / r["v"] if "v" in r else None,
            "pv": press * v / (r["pv_MPa_m_s"] * 1e6) if "pv_MPa_m_s" in r else None,
        }
        known = {k: x for k, x in use.items() if x is not None}
        worst = max(known, key=lambda k: known[k])
        missing = [k for k, x in use.items() if x is None] + ([] if "T_C" in r else ["temperature"])
        row = {
            "material": name,
            "use": known[worst],
            "limit": worst,
            "ok": known[worst] <= 1 and hot <= r.get("T_C", math.inf),
            "T_max": r.get("T_C"),
            "not_in_table": missing,
        }
        if "wear_1e-15" in r:
            row["depth_per_km"] = r["wear_1e-15"] * 1e-15 * press * 1e3
            if deep is not None:
                row["distance"] = deep / (r["wear_1e-15"] * 1e-15 * press)
        rows.append(row)
    rows.sort(key=lambda r: (not r["ok"], bool(r["not_in_table"]), r["use"]))
    good = [r for r in rows if r["ok"]]
    out: dict[str, Any] = {"p": press, "pv": press * v, "materials": rows, "ok": bool(good)}
    said = [f"p {fmt_sig(press / 1e6, 4)} MPa", f"pv {fmt_sig(press * v / 1e6, 4)} MPa m/s"]
    said += [
        f"{r['material']}: {fmt_sig(r['use'] * 100, 3)} % of its {r['limit']}"
        + (f", {', '.join(r['not_in_table'])} not known" if r["not_in_table"] else "")
        for r in (good or rows)[:5]
    ]
    if not good:
        said.insert(0, "none holds dry: lubricate, or make the surface larger")
    ctx.warn(
        "Dry on ground steel, with the heat that goes away: near 100 % the wear runs. Stay under half, and ask the maker."
    )
    ctx.formula = "p <= p max, v <= v max, p v <= pv max; depth = k p distance"
    ctx.units = {
        "p": "Pa",
        "pv": "Pa*m/s",
        "materials.T_max": "C",
        "materials.depth_per_km": "m",
        "materials.distance": "m",
    }
    ctx.formatted = sentence(said)
    return out


@op("galvanic_pair", ("metals",))
def _galvanic(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    order: list[str] = _tables()["engineering_materials"]["galvanic"]["order"]
    raw = p.get("metals")
    if (
        not isinstance(raw, list)
        or len(raw) < 2
        or not all(isinstance(m, str) and _words(m) for m in raw)
    ):
        raise _bad(
            "params.metals: two metals or more that touch in the wet.",
            '{"metals": ["steel", "copper"]}',
        )
    places = []
    for m in raw:
        name = m.replace("aluminum", "aluminium")
        fit = [i for i, o in enumerate(order) if _words(o) == _words(name)] or [
            i for i, o in enumerate(order) if set(_words(name)) <= set(_words(o))
        ]
        if not fit:
            raise _bad(f"'{m}' is not in the series: {', '.join(order)}.")
        places.append((fit[0], order[fit[0]]))
        if len(fit) > 1:
            ctx.warn(
                f"'{m}' is in the series as {' and as '.join(order[i] for i in fit)}: the first is used."
            )
    places.sort()
    (top, noble), (last, eaten) = places[0], places[-1]
    out = {
        "corrodes": eaten,
        "protected": noble,
        "steps_apart": last - top,
        "order": [n for _, n in places],
    }
    ctx.warn(
        "The series gives the order in still sea water, not volts nor a rate: with the current of a test use corrosion_rate."
    )
    ctx.formula = "galvanic series in sea water, from the noble to the active metal"
    ctx.formatted = sentence(
        [
            f"{eaten} corrodes, {noble} is protected"
            if last > top
            else "the same place in the series: no couple",
            f"{last - top} steps apart of {len(order) - 1}",
            "a small anode beside a large cathode goes fastest: insulate the joint, or paint the noble metal",
        ]
    )
    return out


# ------------------------------------------------------------------ tests


@op(
    "tensile_test",
    (
        "d",
        "b",
        "t",
        "L0",
        "forces",
        "curve",
        "F_yield",
        "F_max",
        "L_end",
        "d_end",
        "area_end",
        "offset",
        "E",
    ),
)
def _tensile(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("curve") is not None:
        if any(p.get(k) is not None for k in ("forces", "F_yield", "F_max", "d", "b", "t")):
            raise _bad(
                "params.curve is already stress by strain: leave out the sizes and the forces."
            )
        area = None
        rows = table(
            p,
            "curve",
            (None, "pressure"),
            '{"curve": [[0.001, [210, "MPa"]], [0.002, [330, "MPa"]]]}',
            5000,
        )
    else:
        area = (
            math.pi / 4 * need(p, "d", "length") ** 2
            if p.get("d") is not None
            else need(p, "b", "length") * need(p, "t", "length")
        )
        rows = []
        if p.get("forces") is not None:
            l0 = need(p, "L0", "length")
            rows = [
                [x / l0, f / area]
                for x, f in table(
                    p,
                    "forces",
                    ("length", "force"),
                    '{"forces": [[[0.05, "mm"], [16, "kN"]]]}',
                    5000,
                )
            ]
    out: dict[str, Any] = {}
    said: list[str] = []
    if rows:
        x, y = np.array(rows).T
        if len(x) < 5 or (np.diff(x) <= 0).any():
            raise _bad("The curve needs at least 5 points with the extension always growing.")
        top = int(np.argmax(y))
        out["Rm"] = float(y[top])
        if p.get("E") is not None:
            e, zero = need(p, "E", "pressure"), 0.0
        else:
            part = np.arange(len(x)) <= top
            part &= (y >= 0.1 * y[top]) & (y <= 0.4 * y[top])
            if part.sum() < 2:
                raise _bad(
                    "Fewer than 2 points between 10 and 40 % of the largest stress: give E, or more points at the start."
                )
            e, cut = (float(v) for v in np.polyfit(x[part], y[part], 1))
            zero = -cut / e
            out["E"] = e
            said.append(f"E {fmt_sig(e / 1e9, 4)} GPa")
        shift = _opt(p, "offset", None, 0.002)
        gap = y - e * (x - zero - shift)
        after = np.nonzero((gap[1:] <= 0) & (gap[:-1] > 0))[0]
        if len(after):
            i = int(after[0])
            part_x = x[i] + gap[i] / (gap[i] - gap[i + 1]) * (x[i + 1] - x[i])
            out["proof_stress"] = float(np.interp(part_x, x, y))
            said.append(f"Rp{shift * 100:g} {fmt_sig(out['proof_stress'] / 1e6, 4)} MPa")
            out["uniform_strain"] = float(x[top] - zero - y[top] / e)
            strain, stress = np.log1p(x - zero), y * (1 + x - zero)
            plastic = strain - stress / e
            use = (np.arange(len(x)) > i) & (np.arange(len(x)) <= top) & (plastic > 0)
            if use.sum() >= 3:
                n, k = np.polyfit(np.log(plastic[use]), np.log(stress[use]), 1)
                out |= {"hardening_n": float(n), "hardening_K": float(math.exp(k))}
                said.append(
                    f"true stress = {fmt_sig(out['hardening_K'] / 1e6, 4)} MPa x strain^{fmt_sig(out['hardening_n'], 3)}"
                )
        out["energy"] = float(np.trapezoid(y, x))
    else:
        assert area is not None
        out["Rm"] = need(p, "F_max", "force") / area
        if p.get("F_yield") is not None:
            out["yield"] = need(p, "F_yield", "force") / area
            if out["yield"] > out["Rm"]:
                raise _bad("F_yield is above F_max.")
            said.append(f"yield {fmt_sig(out['yield'] / 1e6, 4)} MPa")
    said.insert(0, f"Rm {fmt_sig(out['Rm'] / 1e6, 4)} MPa")
    low = out.get("yield", out.get("proof_stress"))
    if low:
        out["yield_ratio"] = low / out["Rm"]
    if p.get("L_end") is not None:
        l0, end = need(p, "L0", "length"), need(p, "L_end", "length")
        if end <= l0:
            raise _bad("params.L_end, after the break, is longer than L0.")
        out["elongation"] = end / l0 - 1
        said.append(f"elongation {fmt_sig(out['elongation'] * 100, 4)} %")
        if area is not None:
            out["gauge_factor"] = l0 / math.sqrt(area)
            if abs(out["gauge_factor"] - 5.65) > 0.15:
                ctx.warn(
                    f"L0 is {fmt_sig(out['gauge_factor'], 3)} sqrt(S0) and not 5.65: the elongation is not the A5."
                )
    if p.get("d_end") is not None or p.get("area_end") is not None:
        if area is None:
            raise _bad("The reduction of area needs the sizes of the piece and the forces.")
        small = (
            math.pi / 4 * need(p, "d_end", "length") ** 2
            if p.get("d_end") is not None
            else need(p, "area_end", "area")
        )
        if small >= area:
            raise _bad("The section after the break is smaller than at the start.")
        out["reduction"] = 1 - small / area
        said.append(f"reduction of area {fmt_sig(out['reduction'] * 100, 4)} %")
    ctx.formula = (
        "Rm = F_max / S0; Rp on the line with slope E moved by the offset; A = (Lu - L0) / L0; Z = (S0 - Su) / S0; "
        "s = K e^n"
    )
    _set(ctx, out, {"Rm E proof_stress yield hardening_K": "Pa", "energy": "J/m3"})
    ctx.formatted = sentence(said)
    return out


@op("impact_transition", ("points", "energy", "lower", "T_service"))
def _impact(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("points")
    if (
        not isinstance(raw, list)
        or len(raw) < 5
        or not all(isinstance(r, list) and len(r) == 2 for r in raw)
    ):
        raise _bad(
            "params.points: at least 5 rows [temperature in C, energy in J].",
            '{"points": [[-60, 8], [-40, 15], [-20, 45], [0, 95], [20, 120]]}',
        )
    t = np.array([celsius({"points": r[0]}, "points") for r in raw])
    e = np.array([need({"points": r[1]}, "points", "energy") for r in raw])
    low = _opt(p, "lower", "energy", 0.9 * float(e.min()))
    if low >= e.min():
        raise _bad("params.lower is the lower shelf: below every point.")
    asked = _opt(p, "energy", "energy", 27.0)

    def curve(q: np.ndarray, x: Any) -> Any:
        return low + (q[0] - low) / 2 * (1 + np.tanh((x - q[1]) / q[2]))

    wide = max(float(np.ptp(t)), 1.0)
    fits = [
        least_squares(
            lambda q: curve(q, t) - e,
            [1.1 * e.max(), m, wide * w],
            bounds=([e.max() * 0.7, t.min() - wide, 1.0], [e.max() * 3, t.max() + wide, 5 * wide]),
        )
        for m in (float(np.median(t)), float(t.mean()))
        for w in (0.15, 0.4)
    ]
    best = min(fits, key=lambda r: r.cost)
    up, mid, c = (float(v) for v in best.x)
    out: dict[str, Any] = {
        "upper_shelf": up,
        "lower_shelf": low,
        "T_middle": mid,
        "spread": c,
        "rms": float(math.sqrt(2 * best.cost / len(t))),
    }
    said = [f"upper shelf {fmt_sig(up, 4)} J", f"half way at {fmt_sig(mid, 3)} C"]
    if low < asked < up:
        out["T_energy"] = mid + c * math.atanh(2 * (asked - low) / (up - low) - 1)
        said.append(f"{asked:g} J at {fmt_sig(out['T_energy'], 3)} C")
        if not t.min() <= out["T_energy"] <= t.max():
            ctx.warn(
                "That temperature is outside the tests: it is read on a curve drawn beyond them."
            )
    if p.get("T_service") is not None:
        work = celsius(p, "T_service")
        out["energy_service"] = float(curve(best.x, work))
        out["ok"] = out["energy_service"] >= asked
        said.append(
            f"{fmt_sig(out['energy_service'], 4)} J at {work:g} C, {'enough' if out['ok'] else 'NOT enough'}"
        )
    ctx.warn("The middle curve: half of the pieces fall below. Keep a margin on the temperature.")
    ctx.formula = "KV = low + (up - low) / 2 (1 + tanh((T - T_middle) / spread)), least squares"
    _set(
        ctx,
        out,
        {
            "upper_shelf lower_shelf energy_service rms": "J",
            "T_middle T_energy": "C",
            "spread": "K",
        },
    )
    ctx.formatted = sentence(said)
    return out


_ELEMENTS = ("C", "Si", "Mn", "Ni", "Cr", "Mo", "V", "W")


@op("steel_phases", ("composition", "cooling_rate", "T_austenite", "hold"))
def _phases(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("composition")
    if not isinstance(raw, dict) or raw.get("C") is None or any(k not in _ELEMENTS for k in raw):
        raise _bad(
            f"params.composition: percent by weight of {', '.join(_ELEMENTS)}; C is needed.",
            '{"composition": {"C": 0.42, "Mn": 0.75, "Cr": 1.05, "Mo": 0.22}}',
        )
    m = {k: need(raw, k, None, positive=False) for k in raw}
    if min(m.values()) < 0 or m["C"] > 2.1:
        raise _bad(
            "params.composition: amounts from 0, with carbon up to 2.1 %: above it is a cast iron."
        )
    c, si, mn, ni, cr, mo, v, w = (m.get(k, 0.0) for k in _ELEMENTS)
    out: dict[str, Any] = {
        "Ac1": 723 - 10.7 * mn - 16.9 * ni + 29.1 * si + 16.9 * cr + 6.38 * w,
        "Ms": 539 - 423 * c - 30.4 * mn - 17.7 * ni - 12.1 * cr - 7.5 * mo,
        "Bs": 830 - 270 * c - 90 * mn - 37 * ni - 70 * cr - 83 * mo,
    }
    if c <= 0.77:
        out["Ac3"] = (
            910 - 203 * math.sqrt(c) - 15.2 * ni + 44.7 * si + 104 * v + 31.5 * mo + 13.1 * w
        )
        out["T_quench"] = [out["Ac3"] + 30, out["Ac3"] + 50]
        out["pearlite"] = max(0.0, min(1.0, (c - 0.022) / (0.77 - 0.022)))
        out["ferrite_free"] = 1 - out["pearlite"]
    else:
        out["T_quench"] = [out["Ac1"] + 30, out["Ac1"] + 50]
        out["cementite_free"] = (c - 0.77) / (6.67 - 0.77)
        out["pearlite"] = 1 - out["cementite_free"]
    hot = celsius(p, "T_austenite", out["T_quench"][1])
    if hot < out["Ac1"]:
        raise _bad(f"params.T_austenite is below Ac1, {out['Ac1']:.0f} C: nothing would change.")
    hold = number(p, "hold", "time", 3600.0)
    # one number for temperature and time of the austenite, referred to one hour
    kelvin = hot + 273.15
    same = 1 / (1 / kelvin - 4.575 / 110000 * math.log10(hold / 3600)) - 273.15
    out["critical_rate"] = (
        10 ** (9.81 - (4.62 * c + 1.05 * mn + 0.54 * ni + 0.5 * cr + 0.66 * mo + 0.00183 * same))
        / 3600
    )
    said = [
        f"Ac1 {out['Ac1']:.0f} C",
        *([f"Ac3 {out['Ac3']:.0f} C"] if "Ac3" in out else []),
        f"quench from {out['T_quench'][0]:.0f} to {out['T_quench'][1]:.0f} C",
        f"martensite starts at {out['Ms']:.0f} C",
    ]
    said += [
        f"slowly cooled: pearlite {fmt_sig(out['pearlite'] * 100, 3)} %",
        f"all martensite above {fmt_sig(out['critical_rate'], 3)} K/s",
    ]
    if p.get("cooling_rate") is not None:
        rate = need(p, "cooling_rate", None)
        lg = math.log10(rate * 3600)
        out["hardness_martensite"] = 127 + 949 * c + 27 * si + 11 * mn + 8 * ni + 16 * cr + 21 * lg
        out["hardness_ferrite_pearlite"] = (
            42
            + 223 * c
            + 53 * si
            + 30 * mn
            + 12.6 * ni
            + 7 * cr
            + 19 * mo
            + (10 - 19 * si + 4 * ni + 8 * cr + 130 * v) * lg
        )
        out["through"] = rate >= out["critical_rate"]
        said.append(
            f"at {rate:g} K/s: martensite, about {out['hardness_martensite']:.0f} HV"
            if out["through"]
            else f"at {rate:g} K/s not all martensite: "
            f"between {out['hardness_ferrite_pearlite']:.0f} and {out['hardness_martensite']:.0f} HV"
        )
    if not 0.1 <= c <= 0.6 or mn > 2 or ni > 5 or cr > 3 or mo > 1 or si > 1:
        ctx.warn(
            "Outside the steels of these formulas (C 0.1-0.6, Mn to 2, Ni to 5, Cr to 3, Mo to 1, Si to 1 %): a rough value."
        )
    else:
        ctx.warn(
            "Formulas drawn from many steels: expect errors of 15 to 30 K and of 30 HV. The data sheet of the steel comes first."
        )
    ctx.formula = (
        "Ac1, Ac3, Ms of Andrews; Bs of Steven and Haynes; critical rate and hardness of Maynier; "
        "lever rule at 0.022, 0.77 and 6.67 % of carbon"
    )
    _set(
        ctx,
        out,
        {
            "Ac1 Ac3 Ms Bs T_quench": "C",
            "critical_rate": "K/s",
            "hardness_martensite hardness_ferrite_pearlite": "HV",
        },
    )
    ctx.formatted = sentence(said)
    return out
