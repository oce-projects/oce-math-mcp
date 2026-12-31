"""eng_calc: roof, heating, hot water, wells, irrigation, levelling and curves (D187).

Formulas: gutters of EN 12056-3; heated floor as a row of line sources with images; storage of hot water by its energy; lower
heating value of moist wood; wells of Thiem, Theis and Cooper-Jacob; evapotranspiration of Hargreaves with the radiation of
FAO-56; drip lines outlet by outlet with Hazen-Williams; levelling with its closing error; circular, vertical and transition
curves of roads.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

import numpy as np
from scipy.optimize import brentq
from scipy.special import exp1

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, integer, need, qty
from .eng_constructions import _angle  # pyright: ignore[reportPrivateUsage]
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_services import _colebrook  # pyright: ignore[reportPrivateUsage]
from .eng_structures import _values  # pyright: ignore[reportPrivateUsage]

_G = 9.80665


def _root(f: Callable[[float], float], lo: float, hi: float) -> float:
    x: Any = brentq(f, lo, hi)
    return float(x)


# ------------------------------------------------------------------ roof


@op(
    "roof_geometry",
    (
        "kind",
        "length",
        "width",
        "pitch_deg",
        "overhang",
        "gauge",
        "per_m2",
        "waste",
        "rain",
        "gutter_d",
        "downpipes",
    ),
)
def _roof(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", ("gable", "hip", "shed"), "gable")
    out_ = _opt(p, "overhang", "length", 0.0)
    a, b = need(p, "length", "length") + 2 * out_, need(p, "width", "length") + 2 * out_
    pitch = math.radians(_angle(p, "pitch_deg", 75))
    if pitch <= 0:
        raise _bad("params.pitch_deg is above 0.")
    if kind == "hip" and a < b:
        raise _bad("params.length is the longer side.")
    run = b if kind == "shed" else b / 2
    rafter, rise = run / math.cos(pitch), run * math.tan(pitch)
    area = a * b / math.cos(pitch)
    out: dict[str, Any] = {
        "area": area,
        "plan_area": a * b,
        "rafter_length": rafter,
        "rise": rise,
        "slope_percent": 100 * math.tan(pitch),
    }
    if kind == "hip":
        out |= {
            "ridge_length": a - b,
            "hip_length": math.sqrt(2 * run**2 + rise**2),
            "eaves_length": 2 * (a + b),
        }
    else:
        out |= {"ridge_length": a, "eaves_length": a * (1 if kind == "shed" else 2)}
    text = [
        f"{fmt_sig(area, 4)} m2 of roof, rafters of {fmt_sig(rafter, 4)} m, ridge {fmt_sig(rise, 3)} m above the eaves"
    ]
    if p.get("per_m2") is not None:
        out["tiles"] = math.ceil(
            area * need(p, "per_m2", None) * (1 + _opt(p, "waste", None, 0.07)) - 1e-9
        )
        text.append(f"{out['tiles']} tiles with the waste")
    if p.get("gauge") is not None:
        gap = need(p, "gauge", "length")
        out["battens"] = math.ceil(rafter / gap - 1e-9) + 1
        out["batten_length"] = area / gap + a * (1 if kind == "shed" else 2)
        text.append(f"{out['battens']} battens on each side")
    if p.get("rain") is not None:
        # half-round gutter, EN 12056-3: Q = 0.9 x 2.78e-5 A^1.25 (l/s, mm2); pipe a third full (Wyly-Eaton)
        side = a * run  # plan area of the largest slope
        flow = need(p, "rain", None) / 3600 * side  # L/s
        pipes = _count(p, "downpipes", 1)
        each = flow / pipes
        size = math.sqrt(8 * (each / (0.9 * 2.78e-5)) ** 0.8 / math.pi)
        pipe = (each / (2.5e-4 * 0.25 ** (-1 / 6) * 0.33 ** (5 / 3))) ** 0.375
        out |= {
            "flow_each_downpipe": each / 1000,
            "gutter_d_needed": size / 1000,
            "downpipe_d_needed": pipe / 1000,
        }
        text.append(
            f"for each downpipe {fmt_sig(each, 3)} L/s: half-round gutter of {fmt_sig(size, 3)} mm, pipe of "
            f"{fmt_sig(pipe, 3)} mm"
        )
        if p.get("gutter_d") is not None:
            out["ok"] = need(p, "gutter_d", "length") * 1000 >= size
    _set(
        ctx,
        out,
        {
            "area plan_area": "m2",
            "rafter_length rise ridge_length hip_length eaves_length batten_length "
            "gutter_d_needed downpipe_d_needed": "m",
            "flow_each_downpipe": "m3/s",
            "slope_percent": "%",
        },
    )
    ctx.formula = (
        "area = plan/cos; rafter = run/cos; hip = sqrt(2 run^2 + rise^2); gutter Q = 0.9 x 2.78e-5 A^1.25, "
        "pipe Q = 2.5e-4 kb^(-1/6) d^(8/3) f^(5/3), f = 0.33 (EN 12056-3)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Same pitch on every side. The smallest pitch depends on the covering: read it on the product. rain in "
        "mm/h, a strong shower of the place (often 100 to 200). Working on a roof needs protection from falls."
    )
    return out


# ------------------------------------------------------------------ heating of a house


def row_resistance(pitch: float, d: float, up: float, down: float) -> float:
    """Resistance times k for a row of pipes, for each metre: plane at a fixed temperature at `up`, insulated plane at `down`."""

    def log_term(x: float, y: float) -> float:
        a = 2 * math.pi * abs(y) / pitch
        if a > 40:
            return a - math.log(2)
        return math.log(math.cosh(a) - math.cos(2 * math.pi * x / pitch))

    period, total = 2 * (up + down), 0.0
    for n in range(-60, 61):
        far = n * period
        sign = -1.0 if n % 2 else 1.0
        x = d / 2 if n == 0 else 0.0
        total += sign * (log_term(x, far) - log_term(0.0, far + 2 * up))
    return -total / (4 * math.pi)


@op(
    "floor_heating",
    (
        "area",
        "heat",
        "pitch",
        "d",
        "wall",
        "k_pipe",
        "cover",
        "k_screed",
        "R_cover",
        "inside",
        "dT",
        "R_down",
        "loop_max",
        "supply_line",
        "bathroom",
    ),
)
def _floor(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    area, heat = need(p, "area", "area"), need(p, "heat", "power")
    gap, d, wall = (
        number(p, "pitch", "length", 0.15),
        number(p, "d", "length", 0.016),
        number(p, "wall", "length", 0.002),
    )
    if d >= gap or 2 * wall >= d:
        raise _bad("params.pitch > d > 2 wall.")
    k, cover = (
        number(p, "k_screed", "thermal_conductivity", 1.2),
        number(p, "cover", "length", 0.045),
    )
    room = celsius(p, "inside", 20.0)
    q = heat / area
    surface = room + (q / 8.92) ** (1 / 1.1)
    limit = (33.0 if choice(p, "bathroom", ("yes", "no"), "no") == "yes" else 29.0) + (
        room - 20 if room > 20 else 0
    )
    film = q / (surface - room)
    up = cover + d / 2 + k * (_opt(p, "R_cover", "thermal_insulance", 0.05) + 1 / film)
    spread = row_resistance(gap, d, up, d / 2) / k
    shell = math.log(d / (d - 2 * wall)) / (
        2 * math.pi * number(p, "k_pipe", "thermal_conductivity", 0.35)
    )
    water = room + q * gap * (spread + shell)
    fall = number(p, "dT", None, 5.0)
    lost = (water - 10) / number(p, "R_down", "thermal_insulance", 2.0)
    total = area / gap
    line = _opt(p, "supply_line", "length", 5.0)
    loops = max(1, math.ceil(total / (number(p, "loop_max", "length", 100.0) - 2 * line) - 1e-9))
    each = total / loops + 2 * line
    flow = (q + lost) * area / loops / (4180 * fall)  # kg/s
    bore = d - 2 * wall
    v = flow / 995 / (math.pi * bore**2 / 4)
    drop = _colebrook(995 * v * bore / 7.5e-4, 7e-6 / bore) * each / bore * 995 * v * v / 2
    out: dict[str, Any] = {
        "heat_flux": q,
        "floor_temperature": surface,
        "supply_temperature": water + fall / 2,
        "mean_water_temperature": water,
        "pipe_length": total + 2 * line * loops,
        "loops": loops,
        "loop_length": each,
        "flow_each_loop": flow / 995,
        "velocity": v,
        "pressure_drop": drop,
        "heat_down": lost * area,
        "ok": surface <= limit and drop <= 25e3,
    }
    if surface > limit:
        ctx.warn(
            f"The floor would be hotter than {limit:g} C: not healthy. More area, more insulation of the house, "
            f"or another emitter."
        )
    if drop > 25e3:
        ctx.warn("More than 25 kPa in a loop: shorter loops or a larger pipe.")
    _set(
        ctx,
        out,
        {
            "heat_flux": "W/m2",
            "floor_temperature supply_temperature mean_water_temperature": "C",
            "pipe_length loop_length": "m",
            "flow_each_loop": "m3/s",
            "velocity": "m/s",
            "pressure_drop": "Pa",
            "heat_down": "W",
        },
    )
    ctx.formula = (
        "q = 8.92 (T_floor - T_room)^1.1 (EN 1264); water from the row of pipes above an insulated plane "
        "(images); loop drop by Colebrook"
    )
    ctx.formatted = sentence(
        [
            f"floor at {fmt_sig(surface, 3)} C, water in at {fmt_sig(water + fall / 2, 3)} C",
            f"{loops} loop{'s' if loops > 1 else ''} of {fmt_sig(each, 3)} m, {fmt_sig(flow * 60, 3)} L/min and "
            f"{fmt_sig(drop / 1e3, 3)} kPa each",
        ]
    )
    ctx.warn(
        "Free floor only: no heat under fixed furniture. R_cover: tiles 0.01, wood 0.05 to 0.10, carpet 0.15 "
        "m2K/W. A mixing valve and a safety thermostat protect the screed (55 C at most)."
    )
    return out


@op(
    "dhw_storage",
    (
        "draws",
        "people",
        "litres_each",
        "T_use",
        "T_store",
        "T_cold",
        "peak_share",
        "peak_time",
        "power",
        "usable",
        "volume",
        "loss",
        "loop_length",
        "loop_loss",
    ),
)
def _hot_water(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    use, store, cold = (
        celsius(p, "T_use", 40.0),
        celsius(p, "T_store", 60.0),
        celsius(p, "T_cold", 10.0),
    )
    if not cold < use <= store:
        raise _bad("T_cold < T_use <= T_store.")
    if p.get("draws") is not None:
        rows = p["draws"]
        if not isinstance(rows, list) or any(not isinstance(r, list) or len(r) != 2 for r in rows):
            raise _bad(
                "params.draws: rows [hour, litres at T_use].",
                '{"draws": [[7, 60], [7.5, 60], [20, 80]], "power": 2000}',
            )
        draws = sorted(
            (
                need({"draws": [r[0], "h"]}, "draws", "time", positive=False),
                need({"draws": r[1]}, "draws", None),
            )
            for r in rows
        )
    else:
        day = _count(p, "people") * number(p, "litres_each", None, 50.0)
        burst = share(p, "peak_share", 0.5) * day
        draws = [
            (7 * 3600.0, burst),
            (7 * 3600.0 + number(p, "peak_time", "time", 3600.0), day - burst),
        ]
        if burst >= day:
            draws = draws[:1]
    energy = [4186 * litres * (use - cold) for _, litres in draws]
    power, full = need(p, "power", "power"), 4186 * (store - cold)  # J per litre
    # largest lack of heat between a full store and any later moment; the day repeats
    worst = lack = 0.0
    for i in range(2 * len(draws)):
        t, e = draws[i % len(draws)][0] + 86400 * (i // len(draws)), energy[i % len(draws)]
        before = draws[(i - 1) % len(draws)][0] + 86400 * ((i - 1) // len(draws)) if i else t
        lack = max(0.0, lack - power * (t - before)) + e
        worst = max(worst, lack)
    if sum(energy) > power * 86400:
        raise _bad("This power cannot heat the water of a day.")
    volume = worst / full / share(p, "usable", 0.8)
    out: dict[str, Any] = {
        "daily_volume_at_use": sum(r[1] for r in draws) / 1000,
        "daily_energy": sum(energy),
        "volume_needed": volume / 1000,
    }
    size = need(p, "volume", "volume") * 1000 if p.get("volume") is not None else volume
    out["reheat_time"] = size * full / power
    lost = _opt(p, "loss", "power", 0.0) + _opt(p, "loop_length", "length", 0.0) * number(
        p, "loop_loss", None, 8.0
    )
    out["standing_loss_a_day"] = lost * 86400
    text = [
        f"store of at least {fmt_sig(volume, 3)} L at {fmt_sig(store, 3)} C",
        f"{fmt_sig(sum(energy) / 3.6e6, 3)} kWh a day, from cold in {fmt_sig(out['reheat_time'] / 3600, 3)} h",
    ]
    if lost:
        text.append(f"{fmt_sig(lost * 86400 / 3.6e6, 3)} kWh a day are lost standing")
    if p.get("volume") is not None:
        out["ok"] = size >= volume * (1 - 1e-9)
    if store < 60:
        ctx.warn(
            "Below 60 C legionella may grow: heat the whole store above 60 C at least once a week, and flush the far taps."
        )
    if store > 50:
        ctx.warn("Water above 50 C burns: a thermostatic mixing valve before the taps.")
    _set(
        ctx,
        out,
        {
            "daily_volume_at_use volume_needed": "m3",
            "daily_energy standing_loss_a_day": "J",
            "reheat_time": "s",
        },
    )
    ctx.formula = "litres at T_use x (T_use - T_cold)/(T_store - T_cold); store = largest lack of heat along the day/usable share"
    ctx.formatted = sentence(text)
    ctx.warn(
        "litres_each: 40 to 60 L a day at 40 C for each person; loop_loss in W/m, about 8 for an insulated pipe. "
        "The store needs its safety valve and expansion vessel."
    )
    return out


@op(
    "wood_stove",
    (
        "heat_need",
        "power",
        "moisture",
        "efficiency",
        "density",
        "stack",
        "hours",
        "air_ratio",
        "gas_temperature",
        "gas_speed",
        "price",
        "species",
    ),
)
def _stove(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    u = share(p, "moisture", 0.18)  # on the wet mass
    if u > 0.6:
        raise _bad("params.moisture, water over the total mass: 0.15 to 0.20 for dry wood.")
    lhv = 19.0e6 * (1 - u) - 2.44e6 * u
    eff = share(p, "efficiency", 0.75)
    power = need(p, "power", "power")
    burn = power / (lhv * eff)
    dry = number(
        p,
        "density",
        "density",
        {"beech_oak": 650.0, "birch": 580.0, "spruce_fir": 400.0, "poplar": 400.0}[
            choice(p, "species", ("beech_oak", "birch", "spruce_fir", "poplar"), "beech_oak")
        ],
    )
    air_ratio = number(p, "air_ratio", None, 2.0)
    if air_ratio < 1:
        raise _bad("params.air_ratio is at least 1; a stove works with about 2.")
    air = 6.0 * (1 - u) * air_ratio * burn  # kg of air for a kg of dry wood: 6.0
    gas = air + burn
    hot = celsius(p, "gas_temperature", 220.0) + 273.15
    flow = gas * 287 * hot / 101325
    out: dict[str, Any] = {
        "heating_value": lhv,
        "wood_per_hour": burn * 3600,
        "combustion_air": air / 1.2,
        "flue_gas_flow": gas,
        "flue_diameter": math.sqrt(4 * flow / math.pi / number(p, "gas_speed", "velocity", 2.0)),
    }
    text = [
        f"wood with {fmt_sig(100 * u, 3)} % of water gives {fmt_sig(lhv / 3.6e6, 3)} kWh/kg",
        f"{fmt_sig(burn * 3600, 3)} kg/h at {fmt_sig(power / 1e3, 3)} kW, "
        f"{fmt_sig(air / 1.2 * 3600, 3)} m3/h of air, flue of about "
        f"{fmt_sig(out['flue_diameter'] * 1e3, 3)} mm",
    ]
    if p.get("heat_need") is not None or p.get("hours") is not None:
        heat = (
            need(p, "heat_need", "energy")
            if p.get("heat_need") is not None
            else power * need(p, "hours", None) * 3600
        )
        mass = heat / (lhv * eff)
        solid = mass * (1 - u) / dry
        piled = solid / share(p, "stack", 0.7)
        out |= {"wood_mass": mass, "solid_volume": solid, "stacked_volume": piled}
        text.append(f"for the season {fmt_sig(mass, 4)} kg, {fmt_sig(piled, 3)} m3 stacked")
        if p.get("price") is not None:
            out["cost"] = mass * need(p, "price", None)
    if u > 0.25:
        ctx.warn(
            "Wet wood: tar in the flue and risk of a chimney fire. Below 20 % after one or two summers under a roof."
        )
    _set(
        ctx,
        out,
        {
            "heating_value": "J/kg",
            "wood_per_hour": "kg/h",
            "combustion_air": "m3/s",
            "flue_gas_flow": "kg/s",
            "flue_diameter": "m",
            "wood_mass": "kg",
            "solid_volume stacked_volume": "m3",
        },
    )
    ctx.formula = (
        "LHV = 19 (1 - u) - 2.44 u MJ/kg; mass = heat/(LHV eff); air 6 kg for each kg of dry wood x air "
        "ratio; flue from the speed of the gas"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Check the draught with chimney_draft. Its own air from outside and a carbon monoxide alarm: this gas "
        "kills without smell. Distances from wood and the flue as in the manual and in the local rules."
    )
    return out


@op(
    "greenhouse_heat",
    (
        "floor",
        "cover_area",
        "volume",
        "cover",
        "U",
        "inside",
        "outside",
        "wind_leak",
        "solar",
        "transmittance",
        "shade",
        "evaporation",
        "dT_max",
        "degree_hours",
        "efficiency",
    ),
)
def _greenhouse(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    floor, skin, vol = (
        need(p, "floor", "area"),
        need(p, "cover_area", "area"),
        need(p, "volume", "volume"),
    )
    if skin < floor:
        raise _bad("params.cover_area, walls and roof, is larger than the floor.")
    known = {
        "single_film": 6.8,
        "double_film": 4.0,
        "single_glass": 6.2,
        "double_glass": 3.2,
        "polycarbonate": 3.3,
    }
    u = number(
        p, "U", "heat_transfer_coefficient", known[choice(p, "cover", tuple(known), "single_film")]
    )
    leak = number(p, "wind_leak", None, 1.0)
    loss = u * skin + 0.34 * leak * vol
    out: dict[str, Any] = {"loss_coefficient": loss}
    text: list[str] = []
    if p.get("inside") is not None:
        cold = celsius(p, "inside") - celsius(p, "outside")
        if cold <= 0:
            raise _bad("params.outside is the coldest night, below inside.")
        out["heating_power"] = loss * cold
        text.append(
            f"heating of {fmt_sig(loss * cold / 1e3, 4)} kW for {fmt_sig(cold, 3)} C of difference"
        )
    if p.get("degree_hours") is not None:
        out["heating_energy"] = (
            loss * need(p, "degree_hours", None) * 3600 / share(p, "efficiency", 0.9)
        )
        text.append(f"{fmt_sig(out['heating_energy'] / 3.6e6, 4)} kWh in the season")
    if p.get("solar") is not None:
        gain = (
            need(p, "solar", "irradiance")
            * share(p, "transmittance", 0.75)
            * (1 - _opt(p, "shade", None, 0.0))
            * floor
        )
        warm = gain * (1 - _opt(p, "evaporation", None, 0.4))
        rise = number(p, "dT_max", None, 5.0)
        air = max(0.0, (warm / rise - u * skin) / (1.2 * 1006))
        out |= {
            "solar_heat": gain,
            "ventilation": air,
            "air_changes": air * 3600 / vol,
            "rise_when_closed": warm / loss,
        }
        text.append(
            f"in the sun {fmt_sig(air * 3600, 4)} m3/h of air ({fmt_sig(air * 3600 / vol, 3)} changes an "
            f"hour) to stay within {fmt_sig(rise, 3)} C of the outside"
        )
        ctx.warn(
            f"Closed in the sun it would be {fmt_sig(warm / loss, 3)} C hotter than outside: the plants die. "
            f"Vents of 15 to 25 % of the floor, at the ridge and at the sides."
        )
    if not text:
        raise _bad("Give inside and outside (heating), degree_hours, or solar (ventilation).")
    _set(
        ctx,
        out,
        {
            "loss_coefficient": "W/K",
            "heating_power solar_heat": "W",
            "heating_energy": "J",
            "ventilation": "m3/s",
            "air_changes": "1/h",
            "rise_when_closed": "K",
        },
    )
    ctx.formula = (
        "Q = (U A + 0.34 n V) dT; ventilation = (sun x transmittance x (1 - shade) x (1 - evaporation) - U "
        "A dT)/(rho c dT)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Usual U values with wind, unless U is given: film 6.8, double film 4.0, glass 6.2, polycarbonate 3.3 "
        "W/m2K. A thermal screen at night saves about a third."
    )
    return out


@op(
    "duct_network",
    (
        "sections",
        "density",
        "roughness",
        "fan_efficiency",
        "outlet",
        "K_throw",
        "v_terminal",
        "wall_distance",
    ),
)
def _network(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = (
        '{"sections": [{"id": "main", "D": 0.25, "L": 6}, {"id": "room1", "after": "main", "D": 0.16, "L": 4, '
        '"K": 1.5, "Q": 0.05, "dp": 20}, {"id": "room2", "after": "main", "D": 0.16, "L": 9, "K": 2, "Q": 0.06, '
        '"dp": 20}]}'
    )
    raw = p.get("sections")
    keys = {"id", "after", "D", "L", "K", "Q", "dp"}
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 200
        or any(not isinstance(r, dict) or set(r) - keys or "id" not in r for r in raw)
    ):
        raise _bad(
            "params.sections: id, after (the section before), D, L, K; at the end of a branch Q and dp of the "
            "grille.",
            example,
        )
    parts = {str(r["id"]): r for r in raw}
    if len(parts) < len(raw):
        raise _bad("params.sections: every id once.")
    paths: dict[str, list[str]] = {}
    for name in parts:
        way, at = [name], name
        while parts[at].get("after") is not None:
            at = str(parts[at]["after"])
            if at not in parts or at in way:
                raise _bad(
                    f"params.sections: 'after' of {way[-1]} must be another section, without loops."
                )
            way.append(at)
        paths[name] = way[::-1]
    before = {str(r["after"]) for r in raw if r.get("after") is not None}
    ends = [n for n in parts if n not in before]
    flow = dict.fromkeys(parts, 0.0)
    for name, r in parts.items():
        if r.get("Q") is None:
            if name in ends:
                raise _bad(f"params.sections: the end {name} needs its flow Q.")
            continue
        for x in paths[name]:
            flow[x] += need(r, "Q", "flow_rate")
    rho, eps = number(p, "density", "density", 1.2), number(p, "roughness", "length", 9e-5)
    rows = {}
    for name, r in parts.items():
        d = need(r, "D", "length")
        v = 4 * flow[name] / (math.pi * d * d)
        dyn = rho * v * v / 2
        lost = (
            _colebrook(rho * v * d / 1.82e-5, eps / d) * _opt(r, "L", "length", 0.0) / d
            + _opt(r, "K", None, 0.0)
        ) * dyn + _opt(r, "dp", "pressure", 0.0)
        rows[name] = {"flow": flow[name], "velocity": v, "drop": lost}
        if v > (6 if name not in ends else 4):
            ctx.warn(
                f"{name}: {fmt_sig(v, 3)} m/s, it will be heard in a house (4 m/s near the rooms, 6 in the main duct)."
            )
    total = {e: math.fsum(rows[x]["drop"] for x in paths[e]) for e in ends}
    worst = max(total, key=lambda e: total[e])
    whole = math.fsum(need(r, "Q", "flow_rate") for r in raw if r.get("Q") is not None)
    out: dict[str, Any] = {
        "sections": rows,
        "critical_path": paths[worst],
        "fan_pressure": total[worst],
        "fan_flow": whole,
        "fan_power": total[worst] * whole / share(p, "fan_efficiency", 0.5),
        "damper_drop": {e: total[worst] - v for e, v in total.items()},
    }
    text = [
        f"fan of {fmt_sig(whole * 3600, 4)} m3/h at {fmt_sig(total[worst], 4)} Pa, path {' > '.join(paths[worst])}"
    ]
    if len(ends) > 1:
        other = max(ends, key=lambda e: total[worst] - total[e])
        text.append(f"dampers up to {fmt_sig(total[worst] - total[other], 3)} Pa, at {other}")
    if p.get("outlet") is not None:
        a, q = need(p, "outlet", "area"), max(need(parts[e], "Q", "flow_rate") for e in ends)
        far = (
            number(p, "K_throw", None, 4.0)
            * q
            / (math.sqrt(a) * number(p, "v_terminal", "velocity", 0.25))
        )
        out["throw"] = far
        text.append(f"the grille throws the air {fmt_sig(far, 3)} m")
        if (
            p.get("wall_distance") is not None
            and not 0.7 <= far / need(p, "wall_distance", "length") <= 1.3
        ):
            ctx.warn(
                "The throw should be about the distance to the opposite wall: longer makes draughts, shorter "
                "leaves still air."
            )
    _set(ctx, out, {"fan_pressure": "Pa", "fan_flow": "m3/s", "fan_power": "W", "throw": "m"})
    ctx.units = {**(ctx.units or {}), "sections": "m3/s, m/s, Pa", "damper_drop": "Pa"}
    ctx.formula = (
        "flow of each section = sum of its ends; dp = (f L/D + K) rho v^2/2; fan = worst path; dampers = "
        "the rest; throw = K Q/(sqrt(A) v)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Bends and branches: K from 0.2 to 1.5 each. Filters and heat exchangers go in dp of the section where they are."
    )
    return out


# ------------------------------------------------------------------ water of the land


@op(
    "well_drawdown",
    (
        "Q",
        "T",
        "S",
        "k",
        "aquifer",
        "r_well",
        "time",
        "r",
        "R",
        "test_times",
        "test_drawdowns",
        "loss_C",
        "static_level",
        "available",
    ),
)
def _well(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    flow = need(p, "Q", "flow_rate")
    out: dict[str, Any] = {}
    text: list[str] = []
    if p.get("test_times") is not None:
        t, s = _values(p, "test_times", "time"), _values(p, "test_drawdowns", "length")
        if len(t) != len(s) or len(t) < 3:
            raise _bad(
                "params.test_times and test_drawdowns: at least 3 readings, the same number."
            )
        slope, start = np.polyfit(np.log(t), s, 1)
        if slope <= 0:
            raise _bad("The drawdown does not grow with time: not a pumping test at constant flow.")
        big = flow / (4 * math.pi * float(slope))
        out["T"] = big
        store = None
        if p.get("r") is not None:  # an observation well
            zero = math.exp(-float(start) / float(slope))
            store = 2.25 * big * zero / need(p, "r", "length") ** 2
            out["S"] = store
            late = need(p, "r", "length") ** 2 * store / (4 * big * min(t))
            if late > 0.05:
                ctx.warn(
                    "The first readings are too early for the straight line of Cooper-Jacob: leave them out."
                )
        text.append(f"transmissivity {fmt_sig(big, 3)} m2/s")
    else:
        big = (
            need(p, "T", None)
            if p.get("T") is not None
            else need(p, "k", None) * need(p, "aquifer", "length")
        )
        store = None
    if p.get("r_well") is not None:
        rw = need(p, "r_well", "length")
        loss = _opt(p, "loss_C", None, 0.0)
        if p.get("time") is not None:
            sto = need(p, "S", None) if p.get("S") is not None else store
            if sto is None:
                raise _bad(
                    "The drawdown in time needs the storage S (1e-4 confined, 0.1 to 0.2 free water table)."
                )
            u = rw**2 * sto / (4 * big * need(p, "time", "time"))
            unit = float(exp1(u)) / (4 * math.pi * big)
            out["u"] = u
        else:
            far = need(p, "R", "length")
            if far <= rw:
                raise _bad("params.R, the radius of influence, is larger than the well.")
            unit = math.log(far / rw) / (2 * math.pi * big)
        fall = unit * flow + loss * flow**2
        out |= {"drawdown": fall, "specific_capacity": flow / fall}
        text.append(f"the level falls by {fmt_sig(fall, 4)} m at {fmt_sig(flow * 1000, 3)} L/s")
        if p.get("static_level") is not None:
            out["dynamic_level"] = need(p, "static_level", "length") + fall
            text.append(
                f"water at {fmt_sig(out['dynamic_level'], 4)} m below the ground while it pumps"
            )
        if p.get("available") is not None:
            room = need(p, "available", "length")
            best = (
                room / unit
                if loss == 0
                else (-unit + math.sqrt(unit**2 + 4 * loss * room)) / (2 * loss)
            )
            out |= {"max_flow": best, "ok": fall <= room}
            text.append(f"at most {fmt_sig(best * 1000, 3)} L/s")
            if fall > room:
                ctx.warn(
                    "The pump would run dry: less flow, a deeper pump, or shorter runs into a tank."
                )
    if not text:
        raise _bad("Give test_times with test_drawdowns, or r_well with time and S or with R.")
    _set(
        ctx,
        out,
        {
            "T": "m2/s",
            "drawdown dynamic_level": "m",
            "specific_capacity": "m2/s",
            "max_flow": "m3/s",
        },
    )
    ctx.formula = (
        "Theis s = Q W(u)/(4 pi T), u = r^2 S/(4 T t); Thiem s = Q ln(R/r)/(2 pi T); test: s = 2.303 Q/(4 "
        "pi T) log10(2.25 T t/(r^2 S)); well loss C Q^2"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Confined and even aquifer; for a free water table the drawdown should stay below a tenth of the water "
        "depth. T in m2/s, k in m/s. Drilling and pumping need the permits of the place."
    )
    return out


def _sky(lat: float, day: int) -> float:
    """Radiation above the atmosphere, MJ/m2 a day (FAO-56, 21)."""
    phi, turn = math.radians(lat), 2 * math.pi * day / 365
    dist, decl = 1 + 0.033 * math.cos(turn), 0.409 * math.sin(turn - 1.39)
    w = math.acos(max(-1.0, min(1.0, -math.tan(phi) * math.tan(decl))))
    return (
        24
        * 60
        / math.pi
        * 0.0820
        * dist
        * (w * math.sin(phi) * math.sin(decl) + math.cos(phi) * math.cos(decl) * math.sin(w))
    )


@op(
    "irrigation_design",
    (
        "T_min",
        "T_max",
        "latitude_deg",
        "day",
        "ET0",
        "Kc",
        "rain",
        "area",
        "efficiency",
        "hours",
        "water_capacity",
        "roots",
        "depletion",
        "emitter_flow",
        "emitter_pressure",
        "emitter_x",
        "spacing",
        "line_length",
        "line_d",
        "slope",
        "C",
    ),
)
def _irrigation(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    text: list[str] = []
    if p.get("ET0") is not None or p.get("T_max") is not None:
        if p.get("ET0") is not None:
            et0 = need(p, "ET0", None)
        else:
            lo, hi = celsius(p, "T_min"), celsius(p, "T_max")
            if hi <= lo:
                raise _bad("params.T_max is above T_min.")
            lat = qty(p, "latitude_deg", None, positive=False)
            day = integer(p, "day")
            assert lat is not None
            if not -66 <= lat <= 66 or not 1 <= day <= 366:
                raise _bad("latitude_deg from -66 to 66, day of the year from 1 to 366.")
            ra = _sky(lat, day)
            et0 = max(0.0, 0.0023 * 0.408 * ra * ((lo + hi) / 2 + 17.8) * math.sqrt(hi - lo))
            out["sky_radiation"] = ra * 1e6
        crop = et0 * number(p, "Kc", None, 1.0)
        net = max(0.0, crop - _opt(p, "rain", None, 0.0))
        gross = net / share(p, "efficiency", 0.9)
        out |= {"ET0": et0, "crop_need": crop, "irrigation": gross}
        text.append(
            f"evapotranspiration {fmt_sig(et0, 3)} mm a day, irrigation {fmt_sig(gross, 3)} mm a day"
        )
        if p.get("area") is not None:
            volume = gross / 1000 * need(p, "area", "area")
            out["daily_volume"] = volume
            text.append(f"{fmt_sig(volume, 3)} m3 a day")
            if p.get("hours") is not None:
                out["flow"] = volume / (need(p, "hours", None) * 3600)
        if p.get("water_capacity") is not None:
            ready = (
                need(p, "water_capacity", None)
                * need(p, "roots", "length")
                * share(p, "depletion", 0.5)
            )  # mm/m x m
            out |= {"ready_water": ready, "interval_days": ready / net if net else None}
            if net:
                text.append(f"water again after {fmt_sig(ready / net, 3)} days at most")
    if p.get("emitter_flow") is not None:
        q0, h0, x = (
            need(p, "emitter_flow", "flow_rate"),
            number(p, "emitter_pressure", "pressure", 1e5) / 9806.65,
            _opt(p, "emitter_x", None, 0.5),
        )
        gap, length, d = (
            need(p, "spacing", "length"),
            need(p, "line_length", "length"),
            need(p, "line_d", "length"),
        )
        c, fall = number(p, "C", None, 140.0), _signed_slope(p)
        n = int(length / gap + 1e-9)
        if not 2 <= n <= 5000:
            raise _bad("2 to 5000 emitters on a line.")

        def walk(end: float) -> tuple[float, float, float, float]:
            """From the far end back to the inlet: head at the inlet, flow, largest and smallest emitter flow."""
            head, total, top, low = end, 0.0, 0.0, math.inf
            for _ in range(n):
                one = q0 * (max(head, 1e-9) / h0) ** x
                total, top, low = total + one, max(top, one), min(low, one)
                head += 10.67 * gap * (total / c) ** 1.852 / d**4.8704 - fall * gap
            return head, total, top, low

        inlet = h0
        end = _root(lambda e: walk(e)[0] - inlet, 1e-6 * h0, 5 * h0 + abs(fall) * length * 2)
        _, total, top, low = walk(float(end))
        spread = (top - low) / top
        out |= {
            "emitters": n,
            "line_flow": total,
            "emitter_min": low,
            "emitter_max": top,
            "flow_variation": spread,
            "end_pressure": float(end) * 9806.65,
            "ok": spread <= 0.10 + 1e-9,
        }
        text.append(
            f"{n} emitters, {fmt_sig(total * 3.6e6, 4)} L/h, the flow varies by {fmt_sig(100 * spread, 3)} % "
            f"along the line"
        )
        if spread > 0.10:
            ctx.warn(
                "More than 10 % between the emitters: a shorter line, a larger pipe, or pressure-compensated emitters."
            )
    if not text:
        raise _bad(
            "Give T_min, T_max, latitude_deg and day (or ET0), or a line with emitter_flow, spacing, "
            "line_length and line_d."
        )
    _set(
        ctx,
        out,
        {
            "sky_radiation": "J/m2",
            "ET0 crop_need irrigation": "mm/day",
            "daily_volume": "m3",
            "flow line_flow emitter_min emitter_max": "m3/s",
            "ready_water": "mm",
            "interval_days": "day",
            "end_pressure": "Pa",
        },
    )
    ctx.formula = (
        "ET0 = 0.0023 x 0.408 Ra (Tmean + 17.8) sqrt(Tmax - Tmin) (Hargreaves, FAO-56); need = Kc ET0 - "
        "rain; line: q = q0 (h/h0)^x and Hazen-Williams from outlet to outlet"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Kc about 0.3 to 0.5 for young plants, 1.0 to 1.2 at full growth. water_capacity in mm for each m of "
        "soil: sand 70, loam 150, clay 170. A filter before every drip line."
    )
    return out


def _signed_slope(p: dict[str, Any]) -> float:
    """Fall of the line for each metre, positive downhill."""
    v = qty(p, "slope", None, positive=False, default=0.0)
    assert v is not None
    if abs(v) > 0.3:
        raise _bad("params.slope is the fall for each metre: 0.02 for 2 %, positive downhill.")
    return v


@op(
    "stormwater_storage",
    (
        "area",
        "runoff",
        "idf_a",
        "idf_n",
        "outflow",
        "permeability",
        "kind",
        "width",
        "depth",
        "length",
        "void",
        "safety",
        "duration_max",
    ),
)
def _storm(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    hard = need(p, "area", "area") * share(p, "runoff", 0.9)
    a, n = need(p, "idf_a", None) / 1000, need(p, "idf_n", None)  # h = a t^n, mm and hours
    if not 0 < n < 1:
        raise _bad("params.idf_n is between 0 and 1.")
    top = need(p, "duration_max", None) if p.get("duration_max") is not None else 48.0
    hours = np.geomspace(1 / 12, top, 4000)
    out: dict[str, Any] = {}
    fixed = _opt(p, "outflow", "flow_rate", 0.0)
    if p.get("permeability") is None:
        if not fixed:
            raise _bad(
                "Give outflow (what may leave) or permeability with width and depth (it soaks into the ground)."
            )
        lack = hard * a * hours**n - fixed * 3600 * hours
        i = int(np.argmax(lack))
        volume = float(lack[i])
        out |= {
            "volume": volume,
            "critical_duration": float(hours[i]) * 3600,
            "emptying_time": volume / fixed,
        }
        text = [f"tank of {fmt_sig(volume, 4)} m3, worst rain of {fmt_sig(float(hours[i]), 3)} h"]
    else:
        k = need(p, "permeability", None) / number(p, "safety", None, 2.0)
        deep, wide = need(p, "depth", "length"), need(p, "width", "length")
        hole = share(p, "void", 0.3)
        round_ = choice(p, "kind", ("trench", "well"), "trench") == "well"

        def need_length(at: float) -> tuple[float, float]:
            """Largest lack of volume, and its duration, for a trench of this length (or this number of wells)."""
            soak = (
                (math.pi * wide * wide / 4 + math.pi * wide * deep / 2) * at
                if round_
                else wide * at + (wide + at) * deep
            )  # base and half of the walls
            keep = (math.pi * wide * wide / 4 * deep if round_ else wide * deep) * at * hole
            lack = hard * a * hours**n - k * soak * 3600 * hours - fixed * 3600 * hours
            j = int(np.argmax(lack))
            return float(lack[j]) - keep, float(hours[j])

        if p.get("length") is not None:
            size = need(p, "length", "length")
            out["ok"] = need_length(size)[0] <= 0
        else:
            size = float(_root(lambda x: need_length(x)[0], 1e-6, 1e6))
            if round_:
                size = math.ceil(size - 1e-9)
        soak = (
            (math.pi * wide * wide / 4 + math.pi * wide * deep / 2) * size
            if round_
            else wide * size + (wide + size) * deep
        )
        keep = (math.pi * wide * wide / 4 * deep if round_ else wide * deep) * size * hole
        out |= {
            "wells" if round_ else "length": size,
            "volume": keep,
            "critical_duration": need_length(size)[1] * 3600,
            "soaking_flow": k * soak,
            "emptying_time": keep / (k * soak + fixed),
        }
        text = [
            f"{int(size)} well{'s' if size > 1 else ''}"
            if round_
            else f"trench {fmt_sig(size, 3)} m long",
            f"it holds {fmt_sig(keep, 3)} m3 and soaks {fmt_sig(k * soak * 1000, 3)} L/s, empty in "
            f"{fmt_sig(out['emptying_time'] / 3600, 3)} h",
        ]
        if need(p, "permeability", None) < 1e-6:
            ctx.warn("Below 1e-6 m/s the ground hardly drinks: a tank with a slow outlet instead.")
        ctx.warn(
            "Bottom at least 1 m above the highest water table, 5 m or more from buildings. Measure the "
            "permeability with a test in the hole. Waste water needs its own rules and permits."
        )
    if out["emptying_time"] > 48 * 3600:
        ctx.warn("More than 48 h to empty: the next rain finds it full.")
    if float(out["critical_duration"]) > 0.99 * top * 3600:
        ctx.warn(
            "The worst rain is the longest one considered: a larger outlet, or give duration_max."
        )
    _set(
        ctx,
        out,
        {
            "volume": "m3",
            "critical_duration emptying_time": "s",
            "length": "m",
            "soaking_flow": "m3/s",
        },
    )
    ctx.formula = (
        "largest value over the durations of runoff x area x a t^n - (outflow + k (base + half of the "
        "walls)) t; the hole keeps void x its volume"
    )
    ctx.formatted = sentence(text)
    ctx.warn("Rain curve h = a t^n, mm and hours, of the place, usually for 10 to 30 years.")
    return out


# ------------------------------------------------------------------ levelling and curves


@op("levelling", ("readings", "start", "end", "length", "tolerance"))
def _level(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("readings")
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 500
        or any(not isinstance(r, list) or len(r) not in (2, 3) for r in raw)
    ):
        raise _bad(
            "params.readings: rows [back, fore] or [back, fore, distance], one for each station.",
            '{"readings": [[1.52, 0.83], [1.61, 1.12]], "start": 100, "end": 101.2, "length": 400}',
        )
    begin = qty(p, "start", "length", positive=False, default=0.0)
    assert begin is not None

    def read(v: Any) -> float:
        x = qty({"readings": v}, "readings", "length", positive=False)
        assert x is not None
        return x

    steps = [read(r[0]) - read(r[1]) for r in raw]
    parts = [need({"readings": r[2]}, "readings", "length") if len(r) == 3 else 1.0 for r in raw]
    if len({len(r) for r in raw}) > 1:
        raise _bad("params.readings: the distance in every row or in none.")
    levels = [begin + math.fsum(steps[: i + 1]) for i in range(len(steps))]
    out: dict[str, Any] = {"difference": math.fsum(steps), "levels": levels}
    text = [f"height difference {fmt_sig(out['difference'], 5)} m"]
    if p.get("end") is not None:
        known = qty(p, "end", "length", positive=False)
        assert known is not None
        error = levels[-1] - known
        whole = math.fsum(parts)
        if p.get("length") is not None:
            km = need(p, "length", "length") / 1000
        elif len(raw[0]) == 3:
            km = whole / 1000
        else:
            raise _bad("Give length, the way levelled, to judge the closing error.")
        allow = number(p, "tolerance", "length", 0.012) * math.sqrt(km)
        done = 0.0
        fixed = []
        for level, part in zip(levels, parts, strict=True):
            done += part
            fixed.append(level - error * done / whole)
        out |= {
            "closing_error": error,
            "allowed_error": allow,
            "ok": abs(error) <= allow,
            "corrected_levels": fixed,
        }
        text.append(
            f"closing error {fmt_sig(error * 1e3, 3)} mm, allowed "
            f"{fmt_sig(allow * 1e3, 3)} mm" + ("" if out["ok"] else ": measure again")
        )
        if not out["ok"]:
            ctx.warn("The error is too large to be spread: look for a wrong reading.")
    _set(ctx, out, {"difference levels closing_error allowed_error corrected_levels": "m"})
    ctx.formula = (
        "dh = sum(back) - sum(fore); error spread along the distance; allowed 12 mm sqrt(km)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Same distance to the back and fore staff: it cancels the tilt of the level and the curve of the Earth."
    )
    return out


@op(
    "curve_setting_out",
    (
        "kind",
        "R",
        "angle_deg",
        "stake",
        "speed",
        "friction",
        "bank",
        "g1",
        "g2",
        "K",
        "L",
        "transition",
    ),
)
def _curve(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if choice(p, "kind", ("circle", "vertical"), "circle") == "circle":
        r, turn = need(p, "R", "length"), math.radians(_angle(p, "angle_deg", 179))
        if turn <= 0:
            raise _bad("params.angle_deg, the change of direction, is above 0.")
        gap = number(p, "stake", "length", r * turn / 8)
        shift = along = 0.0
        body = turn
        if p.get("transition") is not None:  # clothoid at both ends
            ls = need(p, "transition", "length")
            theta = ls / (2 * r)
            if 2 * theta >= turn:
                raise _bad("The transitions are longer than the curve: shorter ones.")
            xs = ls * math.fsum(
                (-1) ** i * theta ** (2 * i) / ((4 * i + 1) * math.factorial(2 * i))
                for i in range(8)
            )
            ys = ls * math.fsum(
                (-1) ** i * theta ** (2 * i + 1) / ((4 * i + 3) * math.factorial(2 * i + 1))
                for i in range(8)
            )
            shift, along = ys - r * (1 - math.cos(theta)), xs - r * math.sin(theta)
            body = turn - 2 * theta
            out |= {"clothoid_A": math.sqrt(r * ls), "shift": shift, "transition_end": [xs, ys]}
        tangent = (r + shift) * math.tan(turn / 2) + along
        out |= {
            "tangent": tangent,
            "arc_length": r * body,
            "external": (r + shift) / math.cos(turn / 2) - r,
            "middle": r * (1 - math.cos(body / 2)),
            "chord": 2 * r * math.sin(body / 2),
        }
        count = int(r * body / gap + 1e-9)
        if count > 1000:
            raise _bad("params.stake: too many stakes.")
        marks = [gap * (i + 1) for i in range(count)]
        out["stakes"] = [
            [
                s,
                math.degrees(s / (2 * r)),
                2 * r * math.sin(s / (2 * r)),
                r * math.sin(s / r),
                r * (1 - math.cos(s / r)),
            ]
            for s in marks
        ]
        text = [
            f"tangents of {fmt_sig(tangent, 4)} m, arc of {fmt_sig(r * body, 4)} m, {count} stakes"
        ]
        if p.get("speed") is not None:
            v = need(p, "speed", "velocity")
            grip = number(p, "friction", None, 0.15) + _opt(p, "bank", None, 0.0)
            out["min_radius"] = v * v / (_G * grip)
            out["ok"] = r >= out["min_radius"]
            text.append(
                f"at this speed the radius must be at least {fmt_sig(out['min_radius'], 4)} m"
            )
        _set(
            ctx,
            out,
            {
                "tangent arc_length external middle chord min_radius shift transition_end clothoid_A": "m"
            },
        )
        ctx.units = {**(ctx.units or {}), "stakes": "arc m, deflection deg, chord m, x m, y m"}
        ctx.formula = (
            "T = R tan(a/2), arc R a, deflection s/(2R), chord 2 R sin(s/2R), x = R sin(s/R), y = R (1 - "
            "cos(s/R)); clothoid A^2 = R L; R >= v^2/(g (f + bank))"
        )
        ctx.warn(
            "Stakes from the start of the circle: the deflection is the angle from the tangent there, x along "
            "it, y towards the centre."
        )
    else:
        g1, g2 = (qty(p, k, None, positive=False) for k in ("g1", "g2"))
        assert g1 is not None and g2 is not None
        if max(abs(g1), abs(g2)) > 0.5 or g1 == g2:
            raise _bad(
                "params.g1 and g2, the slopes before and after, are shares (0.04 for 4 %) and differ."
            )
        length = (
            need(p, "L", "length")
            if p.get("L") is not None
            else need(p, "K", "length") * abs(g2 - g1) * 100
        )
        gap = number(p, "stake", "length", length / 8)
        count = int(length / gap + 1e-9)
        if count > 1000:
            raise _bad("params.stake: too many stakes.")
        top = -g1 * length / (g2 - g1)
        out |= {
            "length": length,
            "R": length / abs(g2 - g1),
            "middle_offset": abs(g2 - g1) * length / 8,
            "turning_point": top if 0 < top < length else None,
            "stakes": [
                [gap * i, g1 * gap * i + (g2 - g1) * (gap * i) ** 2 / (2 * length)]
                for i in range(count + 1)
            ],
        }
        text = [
            f"vertical curve of {fmt_sig(length, 4)} m, radius {fmt_sig(out['R'], 4)} m, "
            f"{fmt_sig(out['middle_offset'], 3)} m from the corner"
        ]
        if out["turning_point"] is not None:
            text.append(
                f"{'highest' if g2 < g1 else 'lowest'} point {fmt_sig(top, 4)} m after its start"
            )
        _set(ctx, out, {"length R middle_offset turning_point": "m"})
        ctx.units = {**(ctx.units or {}), "stakes": "distance m, height above the start m"}
        ctx.formula = "y = g1 x + (g2 - g1) x^2/(2 L); R = L/|g2 - g1|; offset |g2 - g1| L/8"
    ctx.formatted = sentence(text)
    return out
