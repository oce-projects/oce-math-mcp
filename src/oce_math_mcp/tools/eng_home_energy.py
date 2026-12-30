"""eng_calc: energy for a house, level 55 (D173): what it costs, what it gives, and what cannot work.

Formulas: energy balance of a chain of conversions; cost of a unit of energy as the present cost over the present energy;
cogeneration against the grid and a boiler; P = rho g Q H eta; Carnot for heat turned into power; enthalpies of formation
for the least energy that frees hydrogen from a compound. Prices are always those of the caller: the server knows none.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, need
from .eng_design import number, op, sentence, share
from .eng_hydrogen import _FUELS, _HHV, _KWH, _LHV, _M
from .eng_llm import _bad, _opt

_G = 9.80665
_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

# usual density of the liquid fuels, kg/m3
_LIQUID = {"diesel": 835.0, "kerosene": 800.0, "petrol": 745.0, "ethanol": 789.0}
_HEATING = {k: v[0] for k, v in _FUELS.items()} | {
    "kerosene": 43.0e6,
    "petrol": 43.0e6,
    "wood_pellet": 17.0e6,
}


@op(
    "fuel_generator",
    (
        "power",
        "efficiency",
        "fuel",
        "consumption",
        "volume_consumption",
        "stock",
        "time",
        "heat_share",
        "fuel_price",
        "lhv",
        "density",
    ),
)
def _generator(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    fuel = choice(p, "fuel", tuple(_HEATING), "propane")
    lhv = number(p, "lhv", "specific_energy", _HEATING[fuel])
    pw = need(p, "power", "power")
    given = [k for k in ("efficiency", "consumption", "volume_consumption") if p.get(k) is not None]
    if len(given) != 1:
        raise _bad(
            "Give one of efficiency, consumption (kg/s) and volume_consumption (m3/s).",
            '{"power": [6, "kW"], "fuel": "kerosene", "volume_consumption": [15.6, "L/h"]}',
        )
    if given[0] == "efficiency":
        eta = share(p, "efficiency")
        m = pw / eta / lhv
    else:
        if given[0] == "consumption":
            m = need(p, "consumption", "mass_flow_rate")
        else:
            if p.get("density") is None and fuel not in _LIQUID:
                raise _bad(
                    f"params.density of {fuel} is needed with a volume: a gas depends on its pressure."
                )
            m = need(p, "volume_consumption", "flow_rate") * number(
                p, "density", "density", _LIQUID.get(fuel, 0.0)
            )
        eta = pw / (m * lhv)
        if eta > 1:
            raise _bad(
                f"More energy out than in: {fmt_sig(m * lhv, 4)} W of {fuel} cannot give {fmt_sig(pw, 4)} W. Check the "
                "consumption, or the claim of the maker."
            )
    heat = _opt(p, "heat_share", None, 0.0)
    if eta + heat > 1:
        raise _bad(
            "efficiency and heat_share are shares of the same fuel: together they are at most 1."
        )
    out: dict[str, Any] = {
        "efficiency": eta,
        "fuel_power": m * lhv,
        "consumption": m,
        "kg_per_h": m * 3600,
        "kg_per_kwh": _KWH / eta / lhv,
        "heat": heat * m * lhv,
    }
    ctx.units = {
        "fuel_power": "W",
        "consumption": "kg/s",
        "kg_per_h": "kg/h",
        "kg_per_kwh": "kg/kWh",
        "heat": "W",
    }
    parts = [
        f"{fmt_sig(pw, 4)} W from {fmt_sig(m * lhv / 1e3, 4)} kW of {fuel}: efficiency {fmt_sig(100 * eta, 3)} %",
        f"{fmt_sig(m * 3600, 4)} kg/h, {fmt_sig(out['kg_per_kwh'], 4)} kg for each kWh",
    ]
    if heat:
        parts.append(f"{fmt_sig(out['heat'] / 1e3, 4)} kW of useful heat")
    if p.get("stock") is not None:
        out["duration"] = need(p, "stock", "mass") / m
        ctx.units["duration"] = "s"
        parts.append(f"the stock lasts {fmt_sig(out['duration'] / 3600, 4)} h")
    if p.get("time") is not None:
        t = need(p, "time", "time")
        out |= {"fuel_mass": m * t, "energy": pw * t}
        ctx.units |= {"fuel_mass": "kg", "energy": "J"}
        parts.append(f"{fmt_sig(m * t, 4)} kg for {fmt_sig(pw * t / _KWH, 4)} kWh")
    if p.get("fuel_price") is not None:
        out["cost_per_kwh"] = need(p, "fuel_price", None) * out["kg_per_kwh"]
        parts.append(f"{fmt_sig(out['cost_per_kwh'], 4)} of fuel for each kWh")
    ctx.formula = "efficiency = P / (m LHV); kg for each kWh = 3.6 MJ / (efficiency LHV)"
    ctx.formatted = sentence(parts)
    if fuel != "hydrogen":
        ctx.warn(
            "Exhaust gas with carbon monoxide: outdoors, or in a room made for it with a flue and a detector."
        )
    return out


@op(
    "energy_loop",
    ("stages", "energy"),
)
def _loop(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("stages")
    example = '{"stages": [["generator", 0.16], ["electrolyser", 0.60]], "energy": [0.5, "kWh"]}'
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 50
        or not all(isinstance(r, list) and len(r) == 2 for r in raw)
    ):
        raise _bad(
            "params.stages: [[name, efficiency], ...] in the order of the energy, back to the start.",
            example,
        )
    total, rows, worst = 1.0, [], ("", 2.0)
    for name, value in raw:
        e = need({"efficiency": value}, "efficiency", None)
        if e > 1:
            raise _bad(
                f"Stage {str(name)[:40]}: efficiency {fmt_sig(e, 4)} is above 1. No machine gives more energy than it takes; a "
                "heat pump moves heat of the outside air, which cannot run the loop."
            )
        total *= e
        rows.append({"stage": str(name)[:40], "efficiency": e, "left": total})
        if e < worst[1]:
            worst = (str(name)[:40], e)
    start = number(p, "energy", "energy", _KWH)
    out: dict[str, Any] = {
        "returned_share": total,
        "energy_returned": start * total,
        "energy_missing": start * (1 - total),
        "turns_to_one_percent": math.ceil(math.log(0.01) / math.log(total) - 1e-9)
        if total < 1
        else None,
        "weakest_stage": worst[0],
        "self_sustaining": False,
        "stages": rows,
    }
    ctx.units = {"energy_returned": "J", "energy_missing": "J"}
    parts = [
        f"of {fmt_sig(start / _KWH, 4)} kWh that start, {fmt_sig(start * total / _KWH, 4)} kWh come back "
        f"({fmt_sig(100 * total, 3)} %): the loop does not keep itself going",
        f"weakest stage: {worst[0]}, {fmt_sig(100 * worst[1], 3)} %",
    ]
    if total < 1:
        parts.append(
            f"after {out['turns_to_one_percent']} turn(s) at most 1 % of the energy is left"
        )
    ctx.formula = "share that comes back = product of the efficiencies, never above 1 (conservation of energy)"
    ctx.formatted = sentence(parts)
    ctx.warn(
        "A battery in the loop is one more stage: it moves energy in time and loses a part. Only an outside source "
        "(sun, wind, water, fuel) keeps the system going."
    )
    return out


# compound -> (kJ to free 1 mol of H2 at 25 C, kg of the compound for 1 mol of H2, LHV of the compound J/kg)
_SOURCES: dict[str, tuple[float, float, float]] = {
    "water": (285.83, 18.01528e-3, 0.0),
    "methane": (74.87 / 2, 16.0425e-3 / 2, _FUELS["methane"][0]),
    "methane_steam": (252.9 / 4, 16.0425e-3 / 4, _FUELS["methane"][0]),
    "ammonia": (45.94 * 2 / 3, 17.0305e-3 * 2 / 3, 18.6e6),
    "hydrogen_sulfide": (20.6, 34.081e-3, 15.2e6),
}


@op("hydrogen_source", ("source", "mass", "kwh_per_kg", "generator_efficiency"))
def _source(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m = number(p, "mass", "mass", 1.0)
    name = choice(p, "source", tuple(_SOURCES), "water")
    gen = share(p, "generator_efficiency", 0.5)
    rows = []
    for k, (kj, feed, lhv) in _SOURCES.items():
        rows.append(
            {
                "source": k,
                "least_kwh_per_kg": kj * 1e3 / _M / _KWH,
                "feed_kg_per_kg": feed / _M,
                "feed_energy_kwh_per_kg": feed / _M * lhv / _KWH,
            }
        )
    me = next(r for r in rows if r["source"] == name)
    least = me["least_kwh_per_kg"]
    spent = number(p, "kwh_per_kg", None, least)
    if spent < least * (1 - 1e-9):
        raise _bad(
            f"params.kwh_per_kg: hydrogen from {name} takes at least {least:.2f} kWh for each kg."
        )
    back = _LHV / _KWH * gen
    whole = me["feed_energy_kwh_per_kg"] * gen
    out: dict[str, Any] = {
        "least_energy": least * m * _KWH,
        "energy": spent * m * _KWH,
        "feed_mass": me["feed_kg_per_kg"] * m,
        "times_less_than_water": rows[0]["least_kwh_per_kg"] / least,
        "electricity_from_hydrogen": back * m * _KWH,
        "net_electricity": (back - spent) * m * _KWH,
        "electricity_from_feed": whole * m * _KWH,
        "sources": rows,
    }
    ctx.units = dict.fromkeys(
        (
            "least_energy",
            "energy",
            "electricity_from_hydrogen",
            "net_electricity",
            "electricity_from_feed",
        ),
        "J",
    ) | {"feed_mass": "kg"}
    parts = [
        f"{fmt_sig(m, 4)} kg of hydrogen from {name}: at least {fmt_sig(least * m, 4)} kWh and "
        f"{fmt_sig(out['feed_mass'], 4)} kg of {name}",
        f"a generator at {fmt_sig(100 * gen, 3)} % gives back {fmt_sig(back * m, 4)} kWh",
    ]
    if whole:
        parts.append(
            f"the same {name} burnt whole in a generator with that efficiency gives {fmt_sig(whole * m, 4)} kWh"
        )
    ctx.formula = "least energy = enthalpy of formation of the compound for each mol of H2 (285.83 kJ water, 37.4 methane)"
    ctx.formatted = sentence(parts)
    if name == "water":
        ctx.warn(
            "Water is hydrogen already burnt: splitting it takes all the energy that burning gives back, "
            f"{_HHV / _KWH:.1f} kWh for each kg."
        )
    else:
        ctx.warn(
            f"The energy comes from the {name}, which is used up: it is a fuel, not a closed loop. Least energy only: a real "
            "plant takes several times as much."
        )
    if name == "hydrogen_sulfide":
        ctx.warn("Hydrogen sulfide kills at a few hundred parts per million: never at home.")
    return out


@op(
    "cogeneration",
    (
        "power",
        "electric_efficiency",
        "heat_efficiency",
        "hours",
        "gas_price",
        "electricity_price",
        "sell_price",
        "used_electricity",
        "used_heat",
        "boiler_efficiency",
        "cost",
        "maintenance",
    ),
)
def _cogeneration(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kw = need(p, "power", "power") / 1e3
    ee, eh = share(p, "electric_efficiency"), share(p, "heat_efficiency")
    if ee + eh > 1.1:
        raise _bad(
            "electric_efficiency and heat_efficiency are shares of the same gas (lower heating value): together up to 1.1 "
            "with condensation."
        )
    h = need(p, "hours", None)
    if h > 8784:
        raise _bad("params.hours is hours in a year, at most 8784.")
    gas, el = need(p, "gas_price", None), need(p, "electricity_price", None)
    sell = _opt(p, "sell_price", None, 0.0)
    ue, uh = _opt(p, "used_electricity", None, 1.0), _opt(p, "used_heat", None, 1.0)
    if ue > 1 or uh > 1:
        raise _bad("used_electricity and used_heat are shares, at most 1.")
    boiler = need(p, "boiler_efficiency", None) if p.get("boiler_efficiency") is not None else 0.95
    fuel = kw / ee * h
    e, q = kw * h, kw / ee * eh * h
    credit = q * uh / boiler * gas
    care = _opt(p, "maintenance", None, 0.0)
    worth = e * (ue * el + (1 - ue) * sell)
    saving = worth + credit - fuel * gas - care
    out: dict[str, Any] = {
        "electricity": e,
        "heat": q,
        "gas": fuel,
        "gas_cost": fuel * gas,
        "heat_credit": credit,
        "yearly_saving": saving,
        "electricity_cost": (fuel * gas + care - credit) / e,
        "highest_gas_price": (worth - care) / (fuel - q * uh / boiler)
        if fuel > q * uh / boiler
        else None,
    }
    parts = [
        f"in a year {fmt_sig(e, 4)} kWh of electricity and {fmt_sig(q, 4)} kWh of heat from {fmt_sig(fuel, 4)} kWh of gas",
        f"each kWh of electricity costs {fmt_sig(out['electricity_cost'], 4)} once the heat is paid, against {fmt_sig(el, 4)} "
        "from the grid",
        f"saving {fmt_sig(saving, 4)} a year",
    ]
    if p.get("cost") is not None:
        c = need(p, "cost", None)
        out["payback_years"] = c / saving if saving > 0 else None
        parts.append(
            f"the machine pays itself back in {fmt_sig(c / saving, 3)} years"
            if saving > 0
            else "the machine never pays itself back"
        )
    ctx.units = {
        "electricity": "kWh",
        "heat": "kWh",
        "gas": "kWh",
        "payback_years": "year",
    }
    ctx.formula = (
        "saving = electricity x its price + heat / boiler efficiency x price of gas - gas x its price - upkeep; prices for "
        "each kWh of gas (lower heating value) and of electricity"
    )
    ctx.formatted = sentence(parts)
    if uh == 1:
        ctx.warn(
            "All the heat is counted as used: true in winter, false in summer. Give used_heat, or only the hours in which "
            "the heat is needed."
        )
    return out


@op("energy_cost", ("options", "rate", "electricity_price"))
def _cost(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("options")
    example = (
        '{"options": [{"name": "solar", "cost": 9000, "energy": 6600, "used_share": 0.4, "upkeep": 100, "life": 25}], '
        '"electricity_price": 0.30}'
    )
    keys = {"name", "cost", "energy", "used_share", "sell_price", "upkeep", "fuel_cost", "life",
            "incentive", "yearly_loss"}  # fmt: skip
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 30
        or not all(isinstance(o, dict) for o in raw)
    ):
        raise _bad(
            "params.options: a list of {name, cost, energy (kWh a year), used_share, sell_price, upkeep, fuel_cost, life, "
            "incentive, yearly_loss}.",
            example,
        )
    r = _opt(p, "rate", None, 0.03)
    if r > 1:
        raise _bad("params.rate is a share: 0.03 for 3 % a year.")
    price = number(p, "electricity_price", None, 0.0)
    rows: list[dict[str, Any]] = []
    for i, o in enumerate(raw):
        extra = sorted(set(o) - keys)
        if extra:
            raise _bad(
                f"options[{i}]: unknown key {extra[0]}. Keys: {', '.join(sorted(keys))}.", example
            )
        life = need(o, "life", None)
        if life != int(life) or life > 100:
            raise _bad(f"options[{i}].life: whole years, at most 100.")
        inc, fade = _opt(o, "incentive", None, 0.0), _opt(o, "yearly_loss", None, 0.0)
        used = _opt(o, "used_share", None, 1.0)
        if inc > 1 or used > 1 or fade >= 1:
            raise _bad(
                f"options[{i}]: incentive, used_share and yearly_loss are shares, at most 1."
            )
        net = _opt(o, "cost", None, 0.0) * (1 - inc)
        e = need(o, "energy", None)
        run = _opt(o, "upkeep", None, 0.0) + _opt(o, "fuel_cost", None, 0.0)
        gain = used * price + (1 - used) * _opt(o, "sell_price", None, 0.0)
        years = range(1, int(life) + 1)
        d = [(1 + r) ** -y for y in years]
        made = [e * (1 - fade) ** (y - 1) for y in years]
        unit = (net + run * math.fsum(d)) / math.fsum(a * b for a, b in zip(made, d, strict=True))
        flow = [a * gain - run for a in made]
        left, back = net, None
        for y, f in zip(years, flow, strict=True):
            if f > 0 and left <= f:
                back = y - 1 + left / f
                break
            left -= f
        rows.append(
            {
                "name": str(o.get("name", i + 1))[:40],
                "net_cost": net,
                "cost_per_kwh": unit,
                "first_year_gain": flow[0],
                "payback_years": back,
                "net_present_value": math.fsum(a * b for a, b in zip(flow, d, strict=True)) - net,
            }
        )
    rows.sort(key=lambda x: x["cost_per_kwh"] if not price else -x["net_present_value"])
    ctx.units = {}
    ctx.formula = (
        "cost of a kWh = (net cost + present upkeep and fuel) / present energy; gain of a year = energy x (used share x price + "
        "rest x sale price) - upkeep - fuel; simple payback"
    )
    ctx.formatted = sentence(
        [
            f"{x['name']}: {fmt_sig(x['cost_per_kwh'], 3)} for each kWh"
            + (
                f", pays back in {fmt_sig(x['payback_years'], 3)} years, worth {fmt_sig(x['net_present_value'], 4)} over its life"
                if price and x["payback_years"] is not None
                else (", never pays back" if price else "")
            )
            for x in rows
        ]
    )
    if price:
        ctx.warn(
            "A kWh made is worth the full price only when it is used in the house: used_share decides the result."
        )
    return {"options": rows, "best": rows[0]["name"]}


@op("micro_hydro", ("Q", "H", "efficiency", "head_loss", "hours", "speed"))
def _hydro(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q, h = need(p, "Q", "flow_rate"), need(p, "H", "length")
    lost, eta = _opt(p, "head_loss", None, 0.1), share(p, "efficiency", 0.55)
    if lost >= 1:
        raise _bad("params.head_loss is the share of the head lost in the pipe: 0.1 for 10 %.")
    if q > 100:
        raise _bad(f'params.Q = {q:g} m3/s is a river: write [{q:g}, "L/s"] or the right unit.')
    net = h * (1 - lost)
    pw = 998.0 * _G * q * net * eta
    hours = number(p, "hours", None, 8760.0)
    if hours > 8784:
        raise _bad("params.hours is hours in a year, at most 8784.")
    kind = (
        "propeller, screw or water wheel"
        if h < 3
        else "crossflow or pump used as a turbine"
        if h < 20
        else "Turgo, crossflow or Pelton with several jets"
        if h < 50
        else "Pelton"
    )
    out: dict[str, Any] = {
        "net_head": net,
        "power": pw,
        "energy_year": pw * hours / 1e3,
        "energy_day": pw * min(hours / 365, 24) / 1e3,
        "turbine": kind,
        "jet_speed": math.sqrt(2 * _G * net),
    }
    ctx.units = {
        "net_head": "m",
        "power": "W",
        "energy_year": "kWh",
        "energy_day": "kWh",
        "jet_speed": "m/s",
    }
    text = (
        f"{fmt_sig(q * 1e3, 4)} L/s with {fmt_sig(net, 4)} m of net head give {fmt_sig(pw, 4)} W electric, "
        f"{fmt_sig(out['energy_day'], 4)} kWh a day and {fmt_sig(out['energy_year'], 4)} kWh a year; turbine: {kind}"
    )
    if p.get("speed") is not None:
        n = need(p, "speed", "angular_velocity") * 60 / (2 * math.pi)
        out["specific_speed"] = n * math.sqrt(pw / 1e3) / net**1.25
        text += f", specific speed {fmt_sig(out['specific_speed'], 3)}"
    ctx.formula = "P = rho g Q H eta, eta from the water to the socket"
    ctx.formatted = text + "."
    ctx.warn(
        "Measure the flow in the dry season too. Taking water from a stream needs a concession."
    )
    return out


@op("biogas", ("feed", "generator_efficiency", "heat_share", "retention_days", "dilution"))
def _biogas(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("feed")
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 30
        or not all(isinstance(r, list) and len(r) == 4 for r in raw)
    ):
        raise _bad(
            "params.feed: [[name, kg a day as it is, share of volatile solids, m3 of methane for each kg of volatile solids], "
            "...].",
            '{"feed": [["kitchen waste", 2, 0.22, 0.40]], "generator_efficiency": 0.25}',
        )
    gas = mass = 0.0
    rows = []
    for name, kg, vs, y in raw:
        a = need({"kg": kg}, "kg", None)
        b, c = share({"volatile_share": vs}, "volatile_share"), need({"yield": y}, "yield", None)
        if c > 1.1:
            raise _bad(
                "m3 of methane for each kg of volatile solids: 0.2 to 0.5, about 1 for pure fat."
            )
        rows.append({"feed": str(name)[:40], "methane_m3_per_day": a * b * c})
        gas, mass = gas + a * b * c, mass + a
    kwh = gas * 0.7168 * _FUELS["methane"][0] / _KWH  # kg in a normal cubic metre
    eta, heat = share(p, "generator_efficiency", 0.25), _opt(p, "heat_share", None, 0.5)
    if eta + heat > 1:
        raise _bad("generator_efficiency and heat_share together are at most 1.")
    days, dil = number(p, "retention_days", None, 40.0), _opt(p, "dilution", None, 1.0)
    out: dict[str, Any] = {
        "methane_per_day": gas,
        "gas_energy_per_day": kwh,
        "electricity_per_day": kwh * eta,
        "heat_per_day": kwh * heat,
        "mean_power": kwh * eta / 24 * 1e3,
        "digester_volume": mass / 1000 * (1 + dil) * days,
        "feeds": rows,
    }
    ctx.units = {
        "methane_per_day": "m3 at 0 C and 1 atm",
        "gas_energy_per_day": "kWh",
        "electricity_per_day": "kWh",
        "heat_per_day": "kWh",
        "mean_power": "W",
        "digester_volume": "m3",
    }
    ctx.formula = (
        "CH4 = kg x share of volatile solids x yield; digester = kg (1 + water) / 1000 x days"
    )
    ctx.formatted = (
        f"{fmt_sig(gas, 4)} m3 of methane a day, {fmt_sig(kwh, 4)} kWh: {fmt_sig(kwh * eta, 4)} kWh of electricity "
        f"({fmt_sig(out['mean_power'], 4)} W on average) and {fmt_sig(kwh * heat, 4)} kWh of heat; digester of about "
        f"{fmt_sig(out['digester_volume'], 4)} m3."
    )
    ctx.warn(
        "The digester needs about 35 C all year: a part of the heat goes there. Raw gas holds hydrogen sulfide, which is "
        "poisonous, and it explodes with air."
    )
    return out


_SHARE = {"thermoelectric": 0.12, "stirling": 0.40, "orc": 0.40, "steam": 0.35}


@op("heat_to_power", ("type", "heat", "hot", "cold", "share_of_carnot", "hours"))
def _heat_engine(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "type", tuple(_SHARE), "stirling")
    q = need(p, "heat", "power")
    th, tc = celsius(p, "hot") + 273.15, celsius(p, "cold", 30.0) + 273.15
    if th <= tc:
        raise _bad(
            "hot must be above cold: without a difference of temperature heat gives no power."
        )
    s = share(p, "share_of_carnot", _SHARE[kind])
    carnot = 1 - tc / th
    pw = q * carnot * s
    out: dict[str, Any] = {
        "carnot": carnot,
        "efficiency": carnot * s,
        "power": pw,
        "heat_left": q - pw,
    }
    text = (
        f"From {fmt_sig(q / 1e3, 4)} kW of heat at {fmt_sig(th - 273.15, 4)} C at most {fmt_sig(100 * carnot, 3)} % (Carnot); "
        f"{kind}: {fmt_sig(100 * carnot * s, 3)} %, {fmt_sig(pw, 4)} W, and {fmt_sig((q - pw) / 1e3, 4)} kW of heat left"
    )
    if p.get("hours") is not None:
        out["energy"] = pw * need(p, "hours", None) / 1e3
        text += f"; {fmt_sig(out['energy'], 4)} kWh"
    ctx.units = {"power": "W", "heat_left": "W", "energy": "kWh"}
    ctx.formula = "efficiency = share of Carnot x (1 - T_cold / T_hot)"
    ctx.formatted = text + "."
    if p.get("share_of_carnot") is None:
        ctx.warn(
            f"share_of_carnot = {s:g} assumed for {kind}: small machines often do worse; use a measured value."
        )
    return out


@op(
    "year_balance",
    ("sources", "consumption", "electricity_price", "fuel_kwh_per_kg", "backup_efficiency"),
)
def _year(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("sources")
    if not isinstance(raw, dict) or not 1 <= len(raw) <= 20:
        raise _bad(
            "params.sources: {name: 12 values in kWh, January first, or one value for every month}.",
            '{"sources": {"solar": [200, 280, 430, 510, 590, 620, 680, 610, 470, 330, 210, 180]}, "consumption": 300}',
        )

    def months(name: str, v: Any) -> list[float]:
        v = v if isinstance(v, list) else [v] * 12
        if len(v) != 12:
            raise _bad(f"{name[:40]}: 12 values in kWh, or one for every month.")
        return [_opt({"value": x}, "value", None, 0.0) for x in v]

    table = {str(k): months(str(k), v) for k, v in raw.items()}
    if p.get("consumption") is None:
        raise _bad("Missing params.consumption: kWh of every month, or one value.")
    use = months("consumption", p["consumption"])
    make = [math.fsum(v[i] for v in table.values()) for i in range(12)]
    if not math.fsum(use):
        raise _bad("params.consumption must be above 0.")
    lack = [max(u - m, 0.0) for u, m in zip(use, make, strict=True)]
    extra = [max(m - u, 0.0) for u, m in zip(use, make, strict=True)]
    worst = max(range(12), key=lambda i: lack[i])
    out: dict[str, Any] = {
        "produced": math.fsum(make),
        "consumed": math.fsum(use),
        "missing": math.fsum(lack),
        "surplus": math.fsum(extra),
        "covered_share": 1 - math.fsum(lack) / math.fsum(use),
        "worst_month": _MONTHS[worst] if lack[worst] else None,
        "worst_month_missing": lack[worst],
        "months": [
            {"month": n, "produced": m, "consumed": u, "missing": k}
            for n, m, u, k in zip(_MONTHS, make, use, lack, strict=True)
        ],
    }
    ctx.units = dict.fromkeys(
        ("produced", "consumed", "missing", "surplus", "worst_month_missing"), "kWh"
    )
    parts = [
        f"in a year {fmt_sig(out['produced'], 5)} kWh made and {fmt_sig(out['consumed'], 5)} used: at most "
        f"{fmt_sig(100 * out['covered_share'], 3)} % covered, {fmt_sig(out['missing'], 4)} kWh missing and "
        f"{fmt_sig(out['surplus'], 4)} left over",
    ]
    if lack[worst]:
        parts.append(f"worst month {_MONTHS[worst]}, {fmt_sig(lack[worst], 4)} kWh missing")
    if p.get("electricity_price") is not None:
        out["cost_of_missing"] = out["missing"] * need(p, "electricity_price", None)
        parts.append(f"the missing part costs {fmt_sig(out['cost_of_missing'], 4)} from the grid")
    if p.get("fuel_kwh_per_kg") is not None:
        eta = share(p, "backup_efficiency", 0.25)
        out["backup_fuel"] = out["missing"] / eta / need(p, "fuel_kwh_per_kg", None)
        ctx.units["backup_fuel"] = "kg"
        parts.append(f"or {fmt_sig(out['backup_fuel'], 4)} kg of fuel in a generator")
    ctx.formula = "month by month: missing = max(use - production, 0); the surplus of a month does not reach the next"
    ctx.formatted = sentence(parts)
    ctx.warn(
        "Best case: inside a month the battery is taken as large enough. For the hours of a day use energy_balance."
    )
    return out
