"""eng_calc: thermal plants (D208): analysis of a fuel and losses of a boiler, furnaces, steam and condensate, cold rooms, cooling
towers, absorption chillers, exhaust of dust, condensation and boiling, drying, exergy, fire fighting.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .common import yes_no
from .eng_base import celsius, choice, fmt_sig, need
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_psychro import enthalpy, pws, w_from_pw, w_from_wetbulb
from .eng_steam import sat_p, sat_T, state_pT
from .eng_systems import _water  # pyright: ignore[reportPrivateUsage]

_G = 9.80665
_SIGMA = 5.670374419e-8
_ATM = 101_325.0
_MOL = 22.414e-3  # m3/mol at 0 C and 1 atm


def _say(ok: bool) -> str:
    return "good" if ok else "NOT good"


def _temp(p: dict[str, Any], key: str, usual: float | None = None) -> float:
    return celsius(p, key, usual) if usual is not None else celsius(p, key)


# ------------------------------------------------------------------ combustion


@op(
    "fuel_analysis",
    (
        *(
            "C",
            "H",
            "O",
            "N",
            "S",
            "moisture",
            "ash",
            "LHV",
            "excess_air",
            "O2_dry",
            "T_gas",
            "T_air",
            "CO_ppm",
            "unburnt",
            "shell_loss",
        ),
        "fuel_flow",
    ),
)
def _fuel(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    names = ("C", "H", "O", "N", "S", "moisture", "ash")
    x = {k: _opt(p, k, None, 0.0) for k in names}
    total = sum(x.values())
    if not 0.98 <= total <= 1.02 or x["C"] + x["H"] <= 0:
        raise _bad(
            f"The shares by mass of the fuel as fired add to {fmt_sig(total, 4)}, not to 1.",
            '{"C": 0.40, "H": 0.05, "O": 0.35, "moisture": 0.19, "ash": 0.01}',
        )
    # kmol for a kg of fuel
    c, h, o, n, s = (
        x["C"] / 12.011,
        x["H"] / 1.008,
        x["O"] / 15.999,
        x["N"] / 14.007,
        x["S"] / 32.06,
    )
    wet = x["moisture"] / 18.015
    need_o2 = c + h / 4 + s - o / 2
    if need_o2 <= 0:
        raise _bad("This fuel has more oxygen than it can burn with.")
    if p.get("LHV") is not None:
        low = need(p, "LHV", "specific_energy")
    else:  # Boie
        low = 1e6 * (
            34.8 * x["C"]
            + 93.9 * x["H"]
            + 10.5 * x["S"]
            + 6.3 * x["N"]
            - 10.8 * x["O"]
            - 2.44 * x["moisture"]
        )
    high = low + 2.442e6 * (9 * x["H"] + x["moisture"])
    dry_least = c + s + n / 2 + 3.7619 * need_o2
    if p.get("O2_dry") is not None:
        seen = share(p, "O2_dry", 0.0)
        if seen >= 0.2:
            raise _bad("params.O2_dry is a share of the dry smoke, below 0.2.")
        # extra air e: O2 = e need/(dry_least + 4.7619 e need)
        extra = seen * dry_least / (need_o2 * (1 - 4.7619 * seen))
    else:
        extra = _opt(p, "excess_air", None, 0.3)
    spare = extra * need_o2
    dry = dry_least + 4.7619 * spare
    water = (
        h / 2 + wet + 0.0078 * 4.7619 * need_o2 * (1 + extra)
    )  # air with 0.5 % of moisture by mass
    smoke = dry + water
    hot, cold = _temp(p, "T_gas", 180.0), _temp(p, "T_air", 20.0)
    # mean molar heats between 0 and about 300 C, kJ/(kmol K)
    heat = (
        (
            (c + s) * 41.0
            + (n / 2 + 3.7619 * need_o2 * (1 + extra)) * 29.3
            + spare * 30.0
            + water * 34.2
        )
        * (hot - cold)
        * 1e3
    )
    losses = {"smoke": heat / low}
    losses["carbon_monoxide"] = _opt(p, "CO_ppm", None, 0.0) * 1e-6 * dry * 283.0e6 / low
    losses["unburnt"] = share(p, "unburnt", 1e-12) if p.get("unburnt") is not None else 0.0
    losses["shell"] = share(p, "shell_loss", 0.015)
    eta = 1 - sum(losses.values())
    partial = water / smoke * _ATM
    dew = sat_p(partial / 1e6)[0] - 273.15
    out: dict[str, Any] = {
        "LHV": low,
        "HHV": high,
        "air_least": need_o2 * 4.7619 * _MOL * 1e3,
        "air": need_o2 * (1 + extra) * 4.7619 * _MOL * 1e3,
        "excess_air": extra,
        "smoke_dry": dry * _MOL * 1e3,
        "smoke": smoke * _MOL * 1e3,
        "CO2_dry": c / dry,
        "CO2_max": c / dry_least,
        "O2_dry": spare / dry,
        "CO2_mass": c * 44.009,
        "water_mass": water * 18.015,
        "dew_point": dew,
        "losses": losses,
        "efficiency": eta,
        "efficiency_HHV": eta * low / high,
        "ok": eta > 0,
    }
    words = [
        f"{fmt_sig(low / 1e6, 4)} MJ/kg, {fmt_sig(out['air'], 4)} m3 of air for a kg "
        f"({fmt_sig(100 * extra, 3)} % too much), "
        f"{fmt_sig(out['smoke'], 4)} m3 of smoke at 0 C",
        f"dry smoke: CO2 {fmt_sig(100 * out['CO2_dry'], 3)} %, O2 {fmt_sig(100 * out['O2_dry'], 3)} %; water "
        f"drops below {fmt_sig(dew, 3)} C",
        f"efficiency {fmt_sig(100 * eta, 4)} % on the lower heating value, "
        f"{fmt_sig(100 * losses['smoke'], 3)} % goes up the chimney",
    ]
    if p.get("fuel_flow") is not None:
        flow = need(p, "fuel_flow", "mass_flow_rate")
        out |= {
            "power_in": flow * low,
            "power_out": flow * low * eta,
            "smoke_flow": flow * out["smoke"] * (hot + 273.15) / 273.15,
        }
        words.append(
            f"{fmt_sig(flow * low * eta / 1e3, 4)} kW useful, {fmt_sig(out['smoke_flow'] * 3600, 4)} m3/h of hot smoke"
        )
    _set(
        ctx,
        out,
        {
            "LHV HHV": "J/kg",
            "air_least air smoke_dry smoke": "m3/kg",
            "CO2_mass water_mass": "kg/kg",
            "dew_point": "degC",
            "power_in power_out": "W",
            "smoke_flow": "m3/s",
        },
    )
    ctx.formula = (
        "O2 = C/12 + H/4 + S/32 - O/32 (kmol/kg); Boie for the heating value; losses of smoke, CO, unburnt and shell; "
        "1 - their sum"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Shares by mass of the fuel as it is burnt, with its moisture. Volumes at 0 C and 1 atm. The formula "
        "of the heating value is within 2 to 3 % for "
        "solid and liquid fuels: give LHV when the sheet has it. Sulphur lifts the dew point far above this one."
    )
    return out


@op(
    "furnace_balance",
    (
        *(
            "charge_flow",
            "cp",
            "T_in",
            "T_out",
            "latent",
            "walls",
            "T_inside",
            "T_ambient",
            "h_outside",
            "openings",
            "fuel_efficiency",
        ),
        *("mass", "surface", "h_charge", "lining_start"),
    ),
)
def _furnace(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    flow, cp = need(p, "charge_flow", "mass_flow_rate"), need(p, "cp", "specific_heat")
    start, end, inside, around = (
        _temp(p, "T_in", 20.0),
        _temp(p, "T_out"),
        _temp(p, "T_inside"),
        _temp(p, "T_ambient", 25.0),
    )
    if not start < end < inside + 1e-9:
        raise _bad("params: T_in below T_out, and T_out below T_inside.")
    useful = flow * (cp * (end - start) + _opt(p, "latent", "specific_energy", 0.0))
    raw = p.get("walls")
    example = '{"walls": [{"area": 12, "layers": [[[230,"mm"], 1.4], [[115,"mm"], 0.25]]}]}'
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 20
        or not all(isinstance(w, dict) for w in raw)
    ):
        raise _bad(
            "params.walls: list of {area, layers [[thickness, conductivity], ...] from the inside}.",
            example,
        )
    outside = number(p, "h_outside", "heat_transfer_coefficient", 12.0)
    rows, lost, stored = [], 0.0, 0.0
    for i, w in enumerate(raw, 1):
        layers = w.get("layers")
        if (
            not isinstance(layers, list)
            or not layers
            or not all(isinstance(q, list) and len(q) in (2, 3) for q in layers)
        ):
            raise _bad(
                f"params.walls {i}: layers [[thickness, conductivity], ...], third value volumetric heat in J/(m3 K).",
                example,
            )
        size = [
            (
                need({"layers": q[0]}, "layers", "length"),
                need({"layers": q[1]}, "layers", "thermal_conductivity"),
            )
            for q in layers
        ]
        resist = sum(t / k for t, k in size) + 1 / outside
        flux = (inside - around) / resist
        t_now, faces = inside, [inside]
        for (t, k), q in zip(size, layers, strict=True):
            after = t_now - flux * t / k
            stored += (
                need(w, "area", "area")
                * t
                * number({"layers": q[2]}, "layers", None, 0.0)
                * ((t_now + after) / 2 - around)
                if len(q) == 3
                else 0.0
            )
            t_now = after
            faces.append(after)
        area = need(w, "area", "area")
        lost += flux * area
        rows.append({"flux": flux, "loss": flux * area, "faces": faces})
    holes = _opt(p, "openings", "area", 0.0)
    shine = holes * _SIGMA * ((inside + 273.15) ** 4 - (around + 273.15) ** 4)
    power = useful + lost + shine
    eta = share(p, "fuel_efficiency", 0.6)
    fuel = power / eta
    out: dict[str, Any] = {
        "useful": useful,
        "wall_loss": lost,
        "opening_loss": shine,
        "fuel_power": fuel,
        "efficiency": useful / fuel,
        "energy_per_kg": fuel / flow,
        "walls": rows,
        "shell_temperature": max(r["faces"][-1] for r in rows),
    }
    words = [
        f"{fmt_sig(useful / 1e3, 4)} kW in the goods, {fmt_sig(lost / 1e3, 3)} kW through the walls, "
        f"{fmt_sig(shine / 1e3, 3)} kW from the openings",
        f"burners of {fmt_sig(fuel / 1e3, 4)} kW, {fmt_sig(out['energy_per_kg'] / 3.6e6, 3)} kWh/kg, "
        f"efficiency {fmt_sig(100 * useful / fuel, 3)} %",
        f"outside face at {fmt_sig(out['shell_temperature'], 3)} C",
    ]
    if stored:
        out["lining_heat"] = stored
        words.append(f"{fmt_sig(stored / 3.6e6, 3)} kWh stay in the lining at each start")
        if p.get("lining_start") is not None:
            out["start_power"] = stored / need(p, "lining_start", "time") / eta
    if p.get("mass") is not None:
        # heat from gas and walls together as one coefficient, goods at one temperature
        m, area, h = (
            need(p, "mass", "mass"),
            need(p, "surface", "area"),
            need(p, "h_charge", "heat_transfer_coefficient"),
        )
        if end >= inside:
            raise _bad("params.T_out equals T_inside: it would take forever.")
        out["heating_time"] = m * cp / (h * area) * math.log((inside - start) / (inside - end))
        words.append(
            f"a piece takes {fmt_sig(out['heating_time'] / 60, 3)} min, if it is thin enough to warm as a whole"
        )
    _set(
        ctx,
        out,
        {
            "useful wall_loss opening_loss fuel_power start_power": "W",
            "energy_per_kg": "J/kg",
            "shell_temperature": "degC",
            "lining_heat": "J",
            "heating_time": "s",
        },
    )
    ctx.formula = (
        "walls: q = (Ti - Ta)/(sum t/k + 1/h); openings: sigma A (Ti^4 - Ta^4); "
        "fuel = (goods + losses)/efficiency of the burners"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Steady running. Conductivity of each layer at its mean temperature. walls: flux in W/m2, faces in "
        "C. fuel_efficiency is what the smoke leaves: "
        "fuel_analysis with T_gas at the exit of the furnace gives it, 0.5 to 0.7 at 900 C without recovery. "
        "Thick goods: transient_slab."
    )
    return out


# ------------------------------------------------------------------ steam


@op(
    "steam_line",
    (
        "flow",
        "pressure",
        "T",
        "v",
        "D",
        "length",
        "fittings",
        "roughness",
        "loss",
        "pipe_mass",
        "T_start",
        "warm_time",
    ),
)
def _steam(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    flow, press = need(p, "flow", "mass_flow_rate"), need(p, "pressure", "pressure")
    t_sat, liquid, vapour = sat_p(press / 1e6)
    gas = vapour
    temp = t_sat
    if p.get("T") is not None:
        temp = _temp(p, "T") + 273.15
        if temp < t_sat - 1e-6:
            raise _bad(
                f"At this pressure steam boils at {fmt_sig(t_sat - 273.15, 4)} C: T is above it."
            )
        gas = state_pT(press / 1e6, temp)
    rho = 1 / gas["v"]
    if p.get("D") is not None:
        d = need(p, "D", "length")
    else:
        d = math.sqrt(4 * flow / (math.pi * rho * _opt(p, "v", "velocity", 25.0)))
    speed = 4 * flow / (math.pi * d * d * rho)
    mu = 1.2e-5 * (temp / 373.15) ** 1.15
    re = rho * speed * d / mu
    rough = _opt(p, "roughness", "length", 0.1e-3)
    friction = (
        (-1.8 * math.log10((rough / d / 3.7) ** 1.11 + 6.9 / re)) ** -2 if re > 4000 else 64 / re
    )
    out: dict[str, Any] = {
        "D": d,
        "velocity": speed,
        "density": rho,
        "T_saturation": t_sat - 273.15,
        "heat_of_evaporation": (vapour["h"] - liquid["h"]) * 1e3,
    }
    words = [
        f"pipe of {fmt_sig(d * 1e3, 4)} mm inside, {fmt_sig(speed, 3)} m/s at {fmt_sig(temp - 273.15, 4)} C"
    ]
    fine = speed <= 40
    if p.get("length") is not None:
        long = need(p, "length", "length")
        drop = (
            friction * long / d * rho * speed**2 / 2
            + _opt(p, "fittings", None, 0.0) * rho * speed**2 / 2
        )
        out["pressure_drop"] = drop
        fine &= drop < 0.1 * press
        words.append(f"loses {fmt_sig(drop / 1e5, 3)} bar")
        if p.get("loss") is not None:
            each = need(p, "loss", "power_per_length") * long / out["heat_of_evaporation"]
            out["condensate"] = each
            words.append(f"{fmt_sig(each * 3600, 3)} kg/h of condensate while it runs")
    if p.get("pipe_mass") is not None:
        warm = (
            need(p, "pipe_mass", "mass")
            * 490
            * (temp - 273.15 - _temp(p, "T_start", 20.0))
            / out["heat_of_evaporation"]
        )
        out["condensate_start"] = warm
        words.append(f"{fmt_sig(warm, 3)} kg of water when it warms up")
        if p.get("warm_time") is not None:
            out["trap_flow"] = 2 * warm / need(p, "warm_time", "time")
            words.append(f"traps for {fmt_sig(out['trap_flow'] * 3600, 3)} kg/h in all")
    out["ok"] = fine
    _set(
        ctx,
        out,
        {
            "D": "m",
            "velocity": "m/s",
            "density": "kg/m3",
            "T_saturation": "degC",
            "heat_of_evaporation": "J/kg",
            "pressure_drop": "Pa",
            "condensate trap_flow": "kg/s",
            "condensate_start": "kg",
        },
    )
    ctx.formula = (
        "D = sqrt(4 m/(pi rho v)); dp = (f L/D + K) rho v^2/2; condensate = heat lost/r; warming m c dT/r; "
        "steam by IAPWS-IF97"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "pressure is absolute. Usual speed 25 m/s for saturated steam, 40 for superheated. loss in W/m from "
        "pipe_insulation. Falling 1:100 along the flow, a "
        "trap every 30 to 50 m and before every rise: water in the steam hammers and breaks. Steel pipe, 490 J/(kg K)."
    )
    return out


@op("flash_steam", ("flow", "pressure", "pressure_after", "T", "v", "v_liquid"))
def _flash(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    flow, one, two = (
        need(p, "flow", "mass_flow_rate"),
        need(p, "pressure", "pressure"),
        need(p, "pressure_after", "pressure"),
    )
    if two >= one:
        raise _bad("params.pressure_after is below pressure, both absolute.")
    boil = sat_p(one / 1e6)
    _, liquid, vapour = sat_p(two / 1e6)
    h = (
        boil[1]["h"]
        if p.get("T") is None
        else state_pT(one / 1e6, min(_temp(p, "T") + 273.15, boil[0] - 1e-6))["h"]
    )
    part = max(0.0, (h - liquid["h"]) / (vapour["h"] - liquid["h"]))
    steam = part * flow
    bubble = steam * vapour["v"] + (flow - steam) * liquid["v"]
    d = math.sqrt(4 * bubble / (math.pi * _opt(p, "v", "velocity", 15.0)))
    tank = math.sqrt(4 * steam * vapour["v"] / (math.pi * 3.0)) if steam else 0.0
    out: dict[str, Any] = {
        "flash_share": part,
        "steam": steam,
        "liquid": flow - steam,
        "volume_flow": bubble,
        "steam_volume_share": steam * vapour["v"] / bubble,
        "line_D": d,
        "liquid_D": math.sqrt(
            4 * (flow - steam) * liquid["v"] / (math.pi * _opt(p, "v_liquid", "velocity", 1.0))
        ),
        "separator_D": tank,
        "heat": steam * (vapour["h"] - liquid["h"]) * 1e3,
    }
    words = [
        f"{fmt_sig(100 * part, 3)} % of the condensate turns into steam: {fmt_sig(steam * 3600, 3)} kg/h, "
        f"{fmt_sig(out['heat'] / 1e3, 3)} kW to recover",
        f"condensate line of {fmt_sig(d * 1e3, 3)} mm, {fmt_sig(100 * out['steam_volume_share'], 4)} % of its "
        "room is steam; separator of "
        f"{fmt_sig(tank * 1e3, 3)} mm or more",
    ]
    _set(
        ctx,
        out,
        {
            "steam liquid": "kg/s",
            "volume_flow": "m3/s",
            "line_D liquid_D separator_D": "m",
            "heat": "W",
        },
    )
    ctx.formula = (
        "share = (h1' - h2')/(h2'' - h2'); line by the volume of steam and water together at 15 m/s; "
        "separator at 3 m/s"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Pressures absolute. A line sized for water only is far too small and its back pressure stops the "
        "traps. T when the condensate leaves colder than "
        "it boils."
    )
    return out


# ------------------------------------------------------------------ cold and towers


@op(
    "cold_room",
    (
        *(
            "size",
            "U",
            "T_inside",
            "T_outside",
            "RH_inside",
            "RH_outside",
            "air_changes",
            "goods",
            "goods_time",
            "T_goods",
            "cp_above",
            "cp_below",
        ),
        *("T_freeze", "latent", "respiration", "people", "lights", "fans", "hours", "margin"),
    ),
)
def _cold(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("size")
    if not isinstance(raw, list) or len(raw) != 3:
        raise _bad(
            "params.size: three lengths inside the room.",
            '{"size": [4, 3, 2.5], "U": 0.25, "T_inside": 2, "T_outside": 30}',
        )
    a, b, c = (need({"size": x}, "size", "length") for x in raw)
    cold, warm = _temp(p, "T_inside"), _temp(p, "T_outside")
    if cold >= warm:
        raise _bad("params: T_inside below T_outside.")
    area, room = 2 * (a * b + b * c + c * a), a * b * c
    u = number(p, "U", "heat_transfer_coefficient", 0.25)
    day = 86_400.0
    parts = {"walls": u * area * (warm - cold) * day}
    changes = _opt(p, "air_changes", None, 70 / math.sqrt(room))
    wet = [
        w_from_pw(share(p, k, usual) * pws(t + 273.15), _ATM)
        for k, usual, t in (("RH_inside", 0.85, cold), ("RH_outside", 0.5, warm))
    ]
    parts["air"] = (
        changes
        * room
        * _ATM
        / (287.05 * (cold + 273.15))
        * (enthalpy(warm, wet[1]) - enthalpy(cold, wet[0]))
        * 1e3
    )
    if p.get("goods") is not None:
        mass, arrive = need(p, "goods", "mass"), _temp(p, "T_goods", warm)
        above, freeze = number(p, "cp_above", "specific_heat", 3600.0), _temp(p, "T_freeze", -1.0)
        if cold >= freeze:
            heat = mass * above * max(arrive - cold, 0.0)
        else:
            below, ice = (
                number(p, "cp_below", "specific_heat", 1900.0),
                _opt(p, "latent", "specific_energy", 2.5e5),
            )
            heat = mass * (
                above * max(arrive - freeze, 0.0)
                + (ice if arrive > freeze else 0.0)
                + below * (min(arrive, freeze) - cold)
            )
        parts["goods"] = heat / _opt(p, "goods_time", "time", day) * day
    parts["respiration"] = _opt(p, "respiration", "power", 0.0) * day
    parts["people"] = (
        _opt(p, "people", None, 0.0) * 270 * 3600
    )  # hours of a person in the room in a day
    parts["lights"] = _opt(p, "lights", "power", 0.0) * 8 * 3600
    hours = number(p, "hours", None, 18.0)
    if not 1 <= hours <= 24:
        raise _bad("params.hours: running hours of the machine in a day, 16 to 20 usual.")
    parts["fans"] = _opt(p, "fans", "power", 0.0) * hours * 3600
    total = sum(parts.values()) * number(p, "margin", None, 1.1)
    power = total / (hours * 3600)
    out: dict[str, Any] = {
        "volume": room,
        "heat_per_day": total,
        "parts": parts,
        "power": power,
        "power_per_volume": power / room,
        "evaporation_temperature": cold - 8,
        "air_changes": changes,
    }
    big = max(parts, key=lambda k: parts[k])
    words = [
        f"room of {fmt_sig(room, 4)} m3: {fmt_sig(total / 3.6e6, 4)} kWh a day, machine of "
        f"{fmt_sig(power / 1e3, 3)} kW of cold for {fmt_sig(hours, 3)} hours",
        f"most comes from {big}, {fmt_sig(100 * parts[big] / sum(parts.values()), 3)} %; evaporation near "
        f"{fmt_sig(cold - 8, 3)} C",
    ]
    _set(
        ctx,
        out,
        {
            "volume": "m3",
            "heat_per_day": "J",
            "power": "W",
            "power_per_volume": "W/m3",
            "evaporation_temperature": "degC",
        },
    )
    ctx.formula = (
        "walls U A dT + air changes 70/sqrt(V) a day + goods c dT + latent + people, lights, fans; "
        "over the running hours"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "parts in J a day. people: hours of a person in the room. 70/sqrt(V) air changes a day is a usual "
        "value for doors in normal use. Goods: heats and "
        "freezing point from a table of foods; here 3.6 and 1.9 kJ/(kg K), 250 kJ/kg. Floor below 0 C: heat "
        "it or the ground freezes and lifts."
    )
    return out


@op("cooling_tower", ("flow", "T_hot", "T_cold", "T_wet", "T_dry", "air_ratio", "cycles", "drift"))
def _tower(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    flow, hot, cold, wet = (
        need(p, "flow", "mass_flow_rate"),
        _temp(p, "T_hot"),
        _temp(p, "T_cold"),
        _temp(p, "T_wet"),
    )
    if not wet < cold < hot < 90:
        raise _bad("params in C: T_wet of the air below T_cold, below T_hot of the water.")
    ratio = number(p, "air_ratio", None, 1.0)  # kg of dry air for a kg of water
    dry = _temp(p, "T_dry", wet + 6)
    w1 = w_from_wetbulb(dry, wet, _ATM)
    h1 = enthalpy(dry, w1)
    cw = 4.187

    def full(t: float) -> float:
        return enthalpy(t, w_from_pw(pws(t + 273.15), _ATM))

    span = hot - cold
    air_out = h1 + cw * span / ratio
    merkel, steps = 0.0, 400
    for i in range(steps):
        t = cold + span * (i + 0.5) / steps
        gap = full(t) - (h1 + cw * (t - cold) / ratio)
        if gap <= 0:
            raise _bad("With so little air it cannot cool that far: raise air_ratio or T_cold.")
        merkel += cw * span / steps / gap
    # the air leaves nearly full of water
    low, high = -10.0, 90.0
    for _ in range(60):
        mid = (low + high) / 2
        low, high = (mid, high) if full(mid) < air_out else (low, mid)
    w2 = w_from_pw(pws(low + 273.15), _ATM)
    vapour = flow * ratio * (w2 - w1)
    lost = share(p, "drift", 1e-4) * flow
    turns = number(p, "cycles", None, 4.0)
    if turns <= 1:
        raise _bad(
            "params.cycles, salt of the water in the tower over that of the supply, is above 1."
        )
    purge = max(0.0, vapour / (turns - 1) - lost)
    out: dict[str, Any] = {
        "heat": flow * cw * 1e3 * span,
        "approach": cold - wet,
        "range": span,
        "merkel": merkel,
        "air_flow": flow * ratio,
        "air_volume": flow * ratio * 287.05 * (dry + 273.15) / _ATM * (1 + 1.608 * w1),
        "T_air_out": low,
        "evaporation": vapour,
        "purge": purge,
        "make_up": vapour + purge + lost,
        "ok": cold - wet >= 2.5,
    }
    words = [
        f"{fmt_sig(out['heat'] / 1e3, 4)} kW, from {fmt_sig(hot, 3)} to {fmt_sig(cold, 3)} C, "
        f"{fmt_sig(cold - wet, 3)} K above the wet bulb: {_say(out['ok'])}",
        f"Merkel number {fmt_sig(merkel, 3)} with {fmt_sig(ratio, 3)} kg of air for a kg of water, "
        f"{fmt_sig(out['air_volume'] * 3600, 4)} m3/h",
        f"water to add {fmt_sig(out['make_up'] * 3600, 3)} kg/h: {fmt_sig(vapour * 3600, 3)} evaporate, "
        f"{fmt_sig(purge * 3600, 3)} to the drain",
    ]
    _set(
        ctx,
        out,
        {
            "heat": "W",
            "approach range": "K",
            "air_flow evaporation purge make_up": "kg/s",
            "air_volume": "m3/s",
            "T_air_out": "degC",
        },
    )
    ctx.formula = (
        "Merkel K a V/L = integral cw dT/(hs - ha), ha = h1 + cw (T - Tcold)/ratio; evaporation = air (w2 - w1); "
        "purge = evaporation/(cycles - 1)"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Sea level. The maker gives the Merkel number of his filling for its air ratio: it must be this one "
        "or more. An approach below 3 K asks a huge "
        "tower. Legionella: clean and disinfect by the rules of the country."
    )
    return out


@op(
    "absorption_cooling",
    ("cooling", "T_heat", "T_cold", "T_sink", "share_of_ideal", "COP", "electric"),
)
def _absorption(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    cold_power = need(p, "cooling", "power")
    heat, cold, sink = (_temp(p, k) + 273.15 for k in ("T_heat", "T_cold", "T_sink"))
    if not cold < sink < heat:
        raise _bad(
            "params in C: T_cold (evaporation) below T_sink (condensation) below T_heat (source)."
        )
    ideal = (1 - sink / heat) * cold / (sink - cold)
    cop = (
        number(p, "COP", None, 0.0)
        if p.get("COP") is not None
        else ideal * share(p, "share_of_ideal", 0.5)
    )
    drive = cold_power / cop
    out: dict[str, Any] = {
        "COP_ideal": ideal,
        "COP": cop,
        "heat": drive,
        "rejected": cold_power + drive + _opt(p, "electric", "power", 0.0),
        "ok": cop <= ideal,
    }
    _set(ctx, out, {"heat rejected": "W"})
    ctx.formula = "COP <= (1 - T0/Th) Tc/(T0 - Tc), kelvin; heat = cooling/COP; to reject: both"
    ctx.formatted = sentence(
        [
            f"COP {fmt_sig(cop, 3)}, never above {fmt_sig(ideal, 3)}: {_say(out['ok'])}",
            f"{fmt_sig(drive / 1e3, 4)} kW of heat for {fmt_sig(cold_power / 1e3, 4)} kW of cold, "
            f"{fmt_sig(out['rejected'] / 1e3, 4)} kW to throw away",
        ]
    )
    ctx.warn(
        "Real machines: about 0.7 with one stage (water and lithium bromide, heat at 80 to 100 C), 1.2 with "
        "two (150 to 170 C), 0.5 with ammonia below 0 C. It "
        "throws away more than twice the heat of an electric chiller: cooling_tower."
    )
    return out


# ------------------------------------------------------------------ dust, phase change, drying


@op(
    "dust_exhaust",
    (
        *(
            "distance",
            "opening",
            "capture_velocity",
            "flange",
            "flow",
            "duct_velocity",
            "length",
            "fittings",
            "hood_loss",
            "filter_drop",
        ),
        *("fan_efficiency", "cyclone_d", "particle_density", "particle_d", "turns"),
    ),
)
def _dust(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    words = []
    rho, mu = 1.2, 1.82e-5
    if p.get("flow") is not None:
        q = need(p, "flow", "flow_rate")
    else:
        x, a = need(p, "distance", "length"), need(p, "opening", "area")
        # open end far from walls (Dalla Valle); a flange saves a quarter of the air
        q = (
            _opt(p, "capture_velocity", "velocity", 1.0)
            * (10 * x * x + a)
            * (0.75 if yes_no(p, "flange") else 1.0)
        )
        out["face_velocity"] = q / a
        words.append(
            f"hood: {fmt_sig(q * 3600, 4)} m3/h to catch the dust at {fmt_sig(x * 1e3, 3)} mm"
        )
    out["flow"] = q
    v = _opt(p, "duct_velocity", "velocity", 20.0)
    d = math.sqrt(4 * q / (math.pi * v))
    head = rho * v * v / 2
    friction = 0.0195 if d > 0.1 else 0.023
    drop = (
        _opt(p, "hood_loss", None, 0.5)
        + 1
        + _opt(p, "fittings", None, 0.0)
        + friction * _opt(p, "length", "length", 0.0) / d
    ) * head
    words.append(f"duct of {fmt_sig(d * 1e3, 3)} mm at {fmt_sig(v, 3)} m/s")
    if p.get("cyclone_d") is not None:
        big, rhop = need(p, "cyclone_d", "length"), need(p, "particle_density", "density")
        # Lapple's proportions: inlet D/2 high and D/4 wide
        high, wide = big / 2, big / 4
        inlet = q / (high * wide)
        cut = math.sqrt(
            9 * mu * wide / (2 * math.pi * number(p, "turns", None, 6.0) * inlet * (rhop - rho))
        )
        loss = 8 * rho * inlet**2 / 2
        drop += loss
        out |= {"cyclone_inlet": inlet, "cut_diameter": cut, "cyclone_drop": loss}
        words.append(
            f"cyclone: {fmt_sig(inlet, 3)} m/s at its inlet, half of the grains of {fmt_sig(cut * 1e6, 3)} um "
            f"stay, {fmt_sig(loss, 3)} Pa"
        )
        if p.get("particle_d") is not None:
            kept = 1 / (1 + (cut / need(p, "particle_d", "length")) ** 2)
            out["collected"] = kept
            words.append(f"it keeps {fmt_sig(100 * kept, 3)} % of these grains")
    drop += _opt(p, "filter_drop", "pressure", 0.0)
    out |= {
        "duct_d": d,
        "pressure": drop,
        "fan_power": q * drop / share(p, "fan_efficiency", 0.6),
        "ok": 15 <= v <= 30 and 8 <= out.get("cyclone_inlet", 15) <= 28,
    }
    words.append(f"fan for {fmt_sig(drop, 4)} Pa, {fmt_sig(out['fan_power'] / 1e3, 3)} kW")
    if not 8 <= out.get("cyclone_inlet", 15) <= 28:
        words.append("inlet of the cyclone out of 8 to 28 m/s: another diameter")
    if not 15 <= v <= 30:
        words.append("duct speed out of 15 to 30 m/s: dust settles below, wears above")
    _set(
        ctx,
        out,
        {
            "flow": "m3/s",
            "face_velocity cyclone_inlet": "m/s",
            "duct_d cut_diameter": "m",
            "pressure cyclone_drop": "Pa",
            "fan_power": "W",
        },
    )
    ctx.formula = (
        "Q = vc (10 x^2 + A), 0.75 with a flange; cut d50 = sqrt(9 mu b/(2 pi N v (rhop - rho))) (Lapple); "
        "drop = (K + f L/D) rho v^2/2 + cyclone"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "capture_velocity 0.3 m/s vapours, 0.5 to 1 welding, 1 to 2.5 sawing, 2.5 to 10 grinding. Wood dust, "
        "flour, aluminium explode: ATEX, earthing, filter "
        "outside. Hard wood, quartz and metal fumes harm the lungs: a fine filter after the cyclone, limits of the law."
    )
    return out


@op(
    "phase_change",
    (
        *(
            "mode",
            "T_sat",
            "T_wall",
            "length",
            "d",
            "tubes_deep",
            "rho_l",
            "rho_v",
            "mu",
            "k",
            "cp",
            "h_fg",
            "sigma",
            "surface_constant",
        ),
        *("area", "heat_flux"),
    ),
)
def _phase(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mode = choice(p, "mode", ("plate", "tube", "boiling"))
    sat = _temp(p, "T_sat")
    given = ("rho_l", "rho_v", "mu", "k", "cp", "h_fg")
    if any(p.get(k) is not None for k in given):
        kinds = (
            "density",
            "density",
            "dynamic_viscosity",
            "thermal_conductivity",
            "specific_heat",
            "specific_energy",
        )
        rl, rv, mu, k, cp, latent = (
            need(p, key, kind) for key, kind in zip(given, kinds, strict=True)
        )
    else:
        if not 20 <= sat <= 200:
            raise _bad(
                "Water from 20 to 200 C; for another fluid give rho_l, rho_v, mu, k, cp, h_fg."
            )
        _, liquid, vapour = sat_T(sat + 273.15)
        rl, rv, latent = 1 / liquid["v"], 1 / vapour["v"], (vapour["h"] - liquid["h"]) * 1e3
        _, mu, k, cp = _water(min(sat, 180.0))
        if sat > 100:
            k = 0.5562 + 1.99e-3 * sat - 8.0e-6 * sat * sat
    wall = _temp(p, "T_wall") if p.get("T_wall") is not None else None
    out: dict[str, Any] = {}
    if mode == "boiling":
        sigma = (
            need(p, "sigma", "surface_tension")
            if p.get("sigma") is not None
            else 0.2358
            * (1 - (sat + 273.15) / 647.096) ** 1.256
            * (1 - 0.625 * (1 - (sat + 273.15) / 647.096))
        )
        csf, pr = number(p, "surface_constant", None, 0.013), mu * cp / k
        base = mu * latent * math.sqrt(_G * (rl - rv) / sigma)
        critical = 0.131 * latent * math.sqrt(rv) * (sigma * _G * (rl - rv)) ** 0.25
        if p.get("heat_flux") is not None:
            flux = need(p, "heat_flux", "heat_flux")
            over = (flux / base) ** (1 / 3) * csf * latent * pr / cp
        elif wall is not None and wall > sat:
            over = wall - sat
            flux = base * (cp * over / (csf * latent * pr)) ** 3
        else:
            raise _bad("Boiling: give T_wall above T_sat, or heat_flux.")
        fine = flux <= 0.7 * critical
        out |= {
            "heat_flux": flux,
            "superheat": over,
            "h": flux / over,
            "critical_heat_flux": critical,
            "ok": fine,
        }
        words = [
            f"wall {fmt_sig(over, 3)} K above boiling, {fmt_sig(flux / 1e3, 4)} kW/m2, {fmt_sig(flux / over, 4)} "
            "W/(m2 K)",
            f"the wall dries and burns at {fmt_sig(critical / 1e3, 4)} kW/m2: {_say(fine)}",
        ]
        ctx.formula = (
            "q = mu r (g (rl - rv)/s)^0.5 (cp dT/(Csf r Pr))^3 (Rohsenow); "
            "largest 0.131 r rv^0.5 (s g (rl - rv))^0.25 (Zuber)"
        )
    else:
        if wall is None or wall >= sat:
            raise _bad("Condensation: T_wall below T_sat.")
        under = sat - wall
        full = latent + 0.68 * cp * under
        group = _G * rl * (rl - rv) * k**3 * full / (mu * under)
        if mode == "plate":
            size = need(p, "length", "length")
            h = 0.943 * (group / size) ** 0.25
            film = 4 * h * size * under / (full * mu)
            if film > 30:  # waves and turbulence take more heat than the smooth film
                h = max(h, (film / 30) ** 0.11 * h)
        else:
            size = need(p, "d", "length")
            rows = _count(p, "tubes_deep", 100) if p.get("tubes_deep") is not None else 1
            h = 0.729 * (group / size) ** 0.25 * rows ** (-1 / 6)
            film = 4 * h * math.pi * size * under / (full * mu) / 2 * rows
        flux = h * under
        out |= {
            "h": h,
            "heat_flux": flux,
            "film_reynolds": film,
            "condensate_per_area": flux / full,
        }
        words = [
            f"{fmt_sig(h, 4)} W/(m2 K), {fmt_sig(flux / 1e3, 4)} kW/m2, {fmt_sig(flux / full * 3600, 4)} kg of "
            "water an hour on each m2"
        ]
        ctx.formula = (
            "h = 0.943 (g rl (rl - rv) k^3 r'/(mu dT L))^0.25 on a plate, 0.729 with d on a level tube (Nusselt); "
            "r' = r + 0.68 cp dT"
        )
    if p.get("area") is not None:
        out["power"] = out["heat_flux"] * need(p, "area", "area")
        words.append(f"{fmt_sig(out['power'] / 1e3, 4)} kW in all")
    _set(
        ctx,
        out,
        {
            "h": "W/(m2 K)",
            "heat_flux critical_heat_flux": "W/m2",
            "superheat": "K",
            "condensate_per_area": "kg/(m2 s)",
            "power": "W",
        },
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Clean vapour at rest: 1 % of air in the steam halves the condensation. Properties of the liquid at "
        "the mean of wall and vapour are better for large "
        "differences. Boiling within 25 %: surface_constant 0.013 for water on copper, brass and steel, "
        "0.006 on ground steel."
    )
    return out


@op(
    "drying",
    (
        "area",
        "T_air",
        "RH",
        "v",
        "length",
        "h",
        "water",
        "moisture_critical",
        "moisture_start",
        "moisture_end",
        "moisture_balance",
        "dry_mass",
    ),
)
def _drying(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    area, air, damp = need(p, "area", "area"), _temp(p, "T_air"), share(p, "RH", 0.5)
    w = w_from_pw(damp * pws(air + 273.15), _ATM)
    # the wet surface sits at the wet bulb
    low, high = -5.0, air
    for _ in range(60):
        mid = (low + high) / 2
        low, high = (mid, high) if w_from_wetbulb(air, mid, _ATM) < w else (low, mid)
    wet = (low + high) / 2
    if p.get("h") is not None:
        h = need(p, "h", "heat_transfer_coefficient")
    else:
        v, size = need(p, "v", "velocity"), _opt(p, "length", "length", math.sqrt(area))
        re = v * size / 1.6e-5
        nu = (
            0.664 * re**0.5 * 0.7 ** (1 / 3)
            if re < 5e5
            else (0.037 * re**0.8 - 871) * 0.7 ** (1 / 3)
        )
        h = nu * 0.027 / size
    latent = (2501 - 2.36 * wet) * 1e3
    rate = h * (air - wet) / latent
    out: dict[str, Any] = {
        "T_surface": wet,
        "h": h,
        "rate": rate,
        "evaporation": rate * area,
        "power": rate * area * latent,
    }
    words = [
        f"the wet surface stays at {fmt_sig(wet, 3)} C and loses {fmt_sig(rate * 3600, 3)} kg/h for each m2, "
        f"{fmt_sig(rate * area * 3600, 3)} kg/h in all",
        f"{fmt_sig(out['power'] / 1e3, 3)} kW of heat from the air",
    ]
    if p.get("water") is not None:
        out["time"] = need(p, "water", "mass") / (rate * area)
        words.append(f"{fmt_sig(out['time'] / 3600, 3)} h while it is wet")
    elif p.get("dry_mass") is not None:
        dry = need(p, "dry_mass", "mass")
        one, two, critical = (
            need(p, k, None) for k in ("moisture_start", "moisture_end", "moisture_critical")
        )
        rest = _opt(p, "moisture_balance", None, 0.0)
        if not rest < two < one or critical <= rest:
            raise _bad(
                "params, kg of water for a kg of dry goods: moisture_balance below moisture_end below moisture_start."
            )
        first = max(0.0, one - max(critical, two)) * dry / (rate * area)
        begin = min(one, critical)
        second = (
            (critical - rest) * dry / (rate * area) * math.log((begin - rest) / (two - rest))
            if two < critical
            else 0.0
        )
        out |= {"time_wet": first, "time_falling": second, "time": first + second}
        words.append(
            f"{fmt_sig(first / 3600, 3)} h while the surface is wet and {fmt_sig(second / 3600, 3)} h after: "
            f"{fmt_sig(out['time'] / 3600, 3)} h"
        )
    _set(
        ctx,
        out,
        {
            "T_surface": "degC",
            "h": "W/(m2 K)",
            "rate": "kg/(m2 s)",
            "evaporation": "kg/s",
            "power": "W",
            "time time_wet time_falling": "s",
        },
    )
    ctx.formula = (
        "rate = h (Ta - Twb)/r while it is wet; "
        "then it falls in proportion: t = (Xc - Xe) m/(rate A) ln((Xc - Xe)/(X2 - Xe))"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Heat from the air only, without sun or hot floor. Moistures on the dry mass. The critical and the "
        "balance moisture of the goods come from a trial. "
        "Air that leaves damp dries less: compute with its mean state."
    )
    return out


@op("exergy", ("stream", "flow", "pressure", "T", "T_heat", "power", "T_0", "p_0", "cp", "R", "x"))
def _exergy(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "stream", ("heat", "water", "gas"))
    t0, p0 = _temp(p, "T_0", 20.0) + 273.15, _opt(p, "p_0", "pressure", _ATM)
    out: dict[str, Any] = {}
    if kind == "heat":
        hot, q = _temp(p, "T_heat") + 273.15, need(p, "power", "power")
        out |= {"exergy": q * abs(1 - t0 / hot), "share": abs(1 - t0 / hot)}
        words = [
            f"of {fmt_sig(q / 1e3, 4)} kW at {fmt_sig(hot - 273.15, 4)} C at most "
            f"{fmt_sig(out['exergy'] / 1e3, 4)} kW can become work"
        ]
        ctx.formula = "Ex = Q |1 - T0/T|"
    else:
        press = need(p, "pressure", "pressure")
        if kind == "water":
            if p.get("x") is not None:
                _, liquid, vapour = sat_p(press / 1e6)
                part = need(p, "x", None, positive=False)
                if not 0 <= part <= 1:
                    raise _bad("params.x: 0 to 1.")
                h, s = (liquid[k] + part * (vapour[k] - liquid[k]) for k in ("h", "s"))
            else:
                now = state_pT(press / 1e6, _temp(p, "T") + 273.15)
                h, s = now["h"], now["s"]
            rest = state_pT(p0 / 1e6, t0)
            heat, disorder = (h - rest["h"]) * 1e3, (s - rest["s"]) * 1e3
        else:
            t, cp, r = (
                _temp(p, "T") + 273.15,
                number(p, "cp", "specific_heat", 1005.0),
                number(p, "R", None, 287.05),
            )
            heat, disorder = cp * (t - t0), cp * math.log(t / t0) - r * math.log(press / p0)
        useful = heat - t0 * disorder
        out |= {"enthalpy": heat, "entropy": disorder, "specific_exergy": useful}
        words = [
            f"{fmt_sig(useful / 1e3, 4)} kJ/kg can become work, of {fmt_sig(heat / 1e3, 4)} kJ/kg of enthalpy"
        ]
        if p.get("flow") is not None:
            out["exergy"] = need(p, "flow", "mass_flow_rate") * useful
            words.append(f"{fmt_sig(out['exergy'] / 1e3, 4)} kW")
        ctx.formula = "ex = h - h0 - T0 (s - s0)"
    _set(ctx, out, {"exergy": "W", "enthalpy specific_exergy": "J/kg", "entropy": "J/(kg K)"})
    ctx.formatted = sentence(words)
    ctx.warn(
        "What is lost in a machine is the exergy that enters less the one that leaves: T0 times the entropy "
        "it makes. Speed and height left out."
    )
    return out


# ------------------------------------------------------------------ fire


@op(
    "fire_water",
    (
        *(
            "density",
            "area",
            "head_area",
            "K",
            "pressure_min",
            "duration",
            "hydrants",
            "hydrant_flow",
            "height",
            "pipe_length",
            "pipe_d",
        ),
        *("C", "pump_efficiency"),
    ),
)
def _fire_water(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    words = []
    flow, press = 0.0, 0.0
    if p.get("density") is not None:
        rain = need(
            p, "density", "velocity"
        )  # mm/min is a speed: litres a minute on a square metre
        area, each = need(p, "area", "area"), need(p, "head_area", "area")
        k = number(p, "K", None, 80.0)  # l/(min bar^0.5)
        least = _opt(p, "pressure_min", "pressure", 35e3)
        one = rain * each
        press = max((one * 6e4 / k) ** 2 * 1e5, least)
        one = k * math.sqrt(press / 1e5) / 6e4
        heads = math.ceil(area / each - 1e-9)
        flow = one * heads
        out |= {"heads": heads, "head_flow": one, "head_pressure": press, "sprinkler_flow": flow}
        words.append(
            f"{heads} sprinklers of {fmt_sig(one * 6e4, 3)} l/min at {fmt_sig(press / 1e5, 3)} bar: "
            f"{fmt_sig(flow * 6e4, 4)} l/min"
        )
    if p.get("hydrants") is not None:
        more = _count(p, "hydrants", 50) * _opt(p, "hydrant_flow", "flow_rate", 2e-3)
        flow += more
        press = max(press, 2e5)
        words.append(f"hydrants {fmt_sig(more * 6e4, 4)} l/min")
    if not flow:
        raise _bad(
            "Give density with area and head_area (sprinklers), or hydrants.",
            '{"density": [5, "mm/min"], "area": 144, "head_area": 12}',
        )
    lift = _opt(p, "height", "length", 0.0) * 998 * _G
    lost = 0.0
    if p.get("pipe_length") is not None:
        d = need(p, "pipe_d", "length")
        c = number(p, "C", None, 120.0)
        lost = (
            6.05e5
            * (flow * 6e4) ** 1.85
            / (c**1.85 * (d * 1e3) ** 4.87)
            * need(p, "pipe_length", "length")
            * 1e5
        )
        out |= {"pipe_loss": lost, "pipe_velocity": 4 * flow / (math.pi * d * d)}
    time = _opt(p, "duration", "time", 3600.0)
    head = press + lift + lost
    out |= {
        "flow": flow,
        "tank": flow * time,
        "pump_pressure": head,
        "pump_power": flow * head / share(p, "pump_efficiency", 0.65),
        "ok": out.get("pipe_velocity", 0.0) <= 10,
    }
    words.append(
        f"pump {fmt_sig(flow * 3600, 4)} m3/h at {fmt_sig(head / 1e5, 3)} bar, "
        f"{fmt_sig(out['pump_power'] / 1e3, 3)} kW; tank of {fmt_sig(flow * time, 4)} m3"
    )
    _set(
        ctx,
        out,
        {
            "head_flow sprinkler_flow flow": "m3/s",
            "head_pressure pipe_loss pump_pressure": "Pa",
            "pipe_velocity": "m/s",
            "tank": "m3",
            "pump_power": "W",
        },
    )
    ctx.formula = (
        "q = K sqrt(p); heads = area/area of a head; pipe (Hazen and Williams) 6.05e5 Q^1.85/(C^1.85 d^4.87) bar/m; "
        "tank = flow time"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "For a first size. Density, area, time and hydrants come from the class of risk in the standard of "
        "the country (EN 12845, UNI 10779); a real net is "
        "computed branch by branch by a qualified firm, and accepted by the fire brigade."
    )
    return out


@op("fire_load", ("materials", "area", "risk", "protection", "height", "openings"))
def _fire_load(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("materials")
    example = '{"materials": [{"mass": 800, "LHV": [17.5,"MJ/kg"], "burning": 0.8}], "area": 60}'
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 100
        or not all(isinstance(x, dict) for x in raw)
    ):
        raise _bad(
            "params.materials: list of {mass, LHV, burning (0.8 wood, 1 others), contained (0 to 1)}.",
            example,
        )
    area = need(p, "area", "area")
    total = sum(
        need(x, "mass", "mass")
        * need(x, "LHV", "specific_energy")
        * number(x, "burning", None, 1.0)
        * number(x, "contained", None, 1.0)
        for x in raw
    )
    load = total / area
    design = load * number(p, "risk", None, 1.0) * number(p, "protection", None, 1.0)
    out: dict[str, Any] = {
        "energy": total,
        "fire_load": load,
        "design_load": design,
        "wood_equivalent": design / 17.5e6,
    }
    words = [
        f"{fmt_sig(load / 1e6, 4)} MJ/m2, as {fmt_sig(load / 17.5e6, 3)} kg of wood on each m2",
        f"with risk and protection {fmt_sig(design / 1e6, 4)} MJ/m2",
    ]
    if p.get("openings") is not None:
        # fire fed by the air of the openings: 0.5 A sqrt(H) kg/s of air, 3 MJ for a kg of air
        hole, tall = need(p, "openings", "area"), need(p, "height", "length")
        heat = 1.5e6 * hole * math.sqrt(tall)
        out |= {"power_by_air": heat, "burning_time": total / heat}
        words.append(
            f"the openings feed at most {fmt_sig(heat / 1e6, 3)} MW: it burns "
            f"{fmt_sig(out['burning_time'] / 60, 3)} min or more"
        )
    _set(
        ctx,
        out,
        {
            "energy": "J",
            "fire_load design_load": "J/m2",
            "wood_equivalent": "kg/m2",
            "power_by_air": "W",
            "burning_time": "s",
        },
    )
    ctx.formula = "q = sum m H burning contained/A; design = q risk protection; power with little air 1.5 MW A sqrt(H)"
    ctx.formatted = sentence(words)
    ctx.warn(
        "risk and protection are the coefficients of the rules of the country: a fire engineer chooses them, "
        "and the class of resistance (REI) follows. height "
        "is that of the openings."
    )
    return out
