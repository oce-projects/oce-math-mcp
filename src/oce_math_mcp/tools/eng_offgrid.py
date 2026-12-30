"""eng_calc: batteries, direct-current lines, air of a closed shelter and rain water, levels 50 and 55 (D177).

Formulas: currents and hours of batteries in parallel; section of a line from the voltage drop with the resistance of copper at
the working temperature; mass balance of carbon dioxide and oxygen of a mixed room; heat of people and machines; orifice for the
over-pressure; equation of Wheeler and Jonas for a bed of activated carbon; rule of seven and ten for fallout; day-by-day
balance of a rain tank; dose of chlorine and contact time; volume of a pressure tank from the law of Boyle.
Air for a person: 18 L/h of CO2 and 22 L/h of oxygen at rest.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import celsius, fmt_sig, integer, need
from .eng_design import number, op, sentence, share
from .eng_llm import _bad, _opt

_KWH = 3.6e6
_ATM = 101325.0
_RHO_CU = 1.724e-8
_SECTIONS = (1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120, 150, 185, 240, 300)
_FUSES = (
    10,
    16,
    20,
    25,
    32,
    40,
    50,
    63,
    80,
    100,
    125,
    160,
    200,
    250,
    315,
    400,
    500,
    630,
    800,
    1000,
    1250,
)
_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


# ------------------------------------------------------------------ batteries and direct current


@op(
    "battery_bank",
    (
        "count",
        "energy_each",
        "voltage",
        "V_min",
        "usable_share",
        "I_recommended",
        "I_max",
        "I_short_circuit",
        "max_per_group",
        "load_power",
        "efficiency",
        "charge_current",
        "daily_use",
        "daily_sun",
    ),
)
def _bank(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n = integer(p, "count")
    each = need(p, "energy_each", "energy")
    v = number(p, "voltage", "voltage", 48.0)
    low = number(p, "V_min", "voltage", 0.9 * v)
    if low > v:
        raise _bad("params.V_min, the voltage at which the discharge stops, is below voltage.")
    use = n * each * share(p, "usable_share", 0.95)
    out: dict[str, Any] = {"energy": n * each, "usable_energy": use}
    ctx.units = {"energy": "J", "usable_energy": "J"}
    parts = [
        f"{n} batteries in parallel at {fmt_sig(v, 4)} V: {fmt_sig(n * each / _KWH, 4)} kWh, "
        f"{fmt_sig(use / _KWH, 4)} kWh to use"
    ]
    safe = need(p, "I_recommended", "current") if p.get("I_recommended") is not None else None
    most = need(p, "I_max", "current") if p.get("I_max") is not None else safe
    if p.get("load_power") is not None:
        eta = share(p, "efficiency", 0.93)
        amps = need(p, "load_power", "power") / eta / low
        out |= {
            "load_current": amps,
            "hours_at_load": use / (need(p, "load_power", "power") / eta) / 3600,
        }
        ctx.units |= {"load_current": "A", "hours_at_load": "h"}
        parts.append(
            f"full load asks for {fmt_sig(amps, 4)} A at {fmt_sig(low, 4)} V and lasts {fmt_sig(out['hours_at_load'], 3)} h"
        )
        if safe is not None and most is not None:
            out |= {
                "least_batteries": math.ceil(amps / most - 1e-9),
                "advised_batteries": math.ceil(amps / safe - 1e-9),
                "enough_current": bool(n * most >= amps),
            }
            parts.append(
                f"at least {out['least_batteries']} batteries for this current, {out['advised_batteries']} at the "
                "recommended one"
            )
            if n * most < amps:
                ctx.warn(
                    "The bank cannot give the full power: the protection of the batteries opens."
                )
    if p.get("charge_current") is not None:
        ask = need(p, "charge_current", "current")
        real = min(ask, n * safe) if safe is not None else ask
        out |= {"charge_current": real, "hours_to_charge": use / (real * v) / 3600}
        ctx.units |= {"charge_current": "A", "hours_to_charge": "h"}
        parts.append(
            f"charge at {fmt_sig(real, 4)} A, {fmt_sig(out['hours_to_charge'], 3)} h from empty to full"
        )
        if real < ask:
            ctx.warn(
                "The chargers can give more than the batteries should take: set the limit in the inverter."
            )
    if p.get("I_short_circuit") is not None:
        out["short_circuit_current"] = n * need(p, "I_short_circuit", "current")
        ctx.units["short_circuit_current"] = "A"
        parts.append(
            f"short circuit up to {fmt_sig(out['short_circuit_current'] / 1e3, 4)} kA: the fuses must be able to cut it"
        )
    if p.get("max_per_group") is not None:
        out["groups"] = math.ceil(n / integer(p, "max_per_group"))
        if out["groups"] > 1:
            parts.append(f"{out['groups']} groups, with the hub of the maker")
    if p.get("daily_use") is not None:
        need_day = need(p, "daily_use", "energy")
        sun = _opt(p, "daily_sun", "energy", 0.0)
        out["days_without_sun"] = use / need_day
        ctx.units["days_without_sun"] = "day"
        parts.append(f"{fmt_sig(out['days_without_sun'], 3)} days without sun")
        if sun:
            out["days_with_sun"] = use / (need_day - sun) if need_day > sun else None
            ctx.units["days_with_sun"] = "day"
            parts.append(
                f"{fmt_sig(use / (need_day - sun), 3)} days with that sun"
                if need_day > sun
                else "with that sun the bank never empties"
            )
    ctx.formula = (
        "I = P / (efficiency V_min); batteries = I / I of one; hours = usable energy / power"
    )
    ctx.formatted = sentence(parts)
    ctx.warn(
        "Cables of the same length to every battery, a fuse on each one and on the bank. A lithium battery that burns gives "
        "toxic gas: not in the room where people sleep or take shelter."
    )
    return out


@op(
    "dc_line",
    (
        "power",
        "current",
        "voltage",
        "efficiency",
        "length",
        "limit_percent",
        "conductor_temperature",
        "ampacity",
        "section",
        "parallel",
        "factor",
    ),
)
def _dc(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    v, length = need(p, "voltage", "voltage"), need(p, "length", "length")
    if (p.get("power") is None) == (p.get("current") is None):
        raise _bad(
            "Give power (with the lowest voltage), or current.",
            '{"power": [6, "kW"], "efficiency": 0.93, "voltage": 43.5, "length": 2, "limit_percent": 1}',
        )
    amps = (
        need(p, "current", "current")
        if p.get("current") is not None
        else need(p, "power", "power") / share(p, "efficiency", 1.0) / v
    ) * number(p, "factor", None, 1.0)
    lines = integer({"parallel": p.get("parallel", 1)}, "parallel")
    rho = _RHO_CU * (1 + 0.00393 * (celsius(p, "conductor_temperature", 90.0) - 20))
    limit = number(p, "limit_percent", None, 1.0)
    exact = 2 * length * amps / lines * rho / (limit / 100 * v)
    size = next((s for s in _SECTIONS if s * 1e-6 >= exact * (1 - 1e-9)), None)
    out: dict[str, Any] = {
        "current": amps,
        "current_each": amps / lines,
        "section_for_drop": exact,
        "standard_section": size,
    }
    ctx.units = {
        "current": "A",
        "current_each": "A",
        "section_for_drop": "m2",
        "standard_section": "mm2",
    }
    parts = [
        f"{fmt_sig(amps, 4)} A"
        + (f" on {lines} pairs of cables, {fmt_sig(amps / lines, 4)} A each" if lines > 1 else ""),
        f"for a drop of {fmt_sig(limit, 3)} % at least {fmt_sig(exact * 1e6, 4)} mm2"
        + (f", that is {size:g} mm2" if size else ": above 300 mm2, more cables in parallel"),
    ]
    used = need(p, "section", "area") if p.get("section") is not None else (size or 0) * 1e-6
    if used:
        drop = 2 * length * amps / lines * rho / used
        out |= {
            "drop": drop,
            "drop_percent": 100 * drop / v,
            "loss": drop * amps,
            "longest_length": limit / 100 * v * used * lines / (2 * amps * rho),
        }
        ctx.units |= {"drop": "V", "loss": "W", "longest_length": "m"}
        parts.append(
            f"with {fmt_sig(used * 1e6, 4)} mm2 the drop is {fmt_sig(drop, 3)} V ({fmt_sig(100 * drop / v, 3)} %), "
            f"{fmt_sig(drop * amps, 3)} W lost"
        )
    fuse = next((f for f in _FUSES if f >= amps / lines * (1 - 1e-9)), None)
    out["fuse"] = fuse
    ctx.units["fuse"] = "A"
    if p.get("ampacity") is not None:
        carry = need(p, "ampacity", "current")
        good = [f for f in _FUSES if amps / lines * (1 - 1e-9) <= f <= carry * (1 + 1e-9)]
        out |= {"fuse": good[0] if good else None, "ok": bool(good)}
        if good:
            parts.append(
                f"fuse of {good[0]} A: above the current and below the {fmt_sig(carry, 4)} A of the cable"
            )
        else:
            parts.append(
                f"NO fuse fits between {fmt_sig(amps / lines, 4)} A and the {fmt_sig(carry, 4)} A of the cable: a larger cable"
            )
    elif fuse:
        parts.append(f"fuse of {fuse} A; the cable must carry at least as much")
    ctx.formula = "I = P / (efficiency V); S = 2 L I rho(T) / dV; current <= fuse <= current that the cable carries"
    ctx.formatted = sentence(parts)
    if p.get("ampacity") is None:
        ctx.warn(
            "The drop does not decide alone: give ampacity, the current that the cable carries in its place (table of the "
            "maker), to check the fuse."
        )
    ctx.warn(
        "Direct current does not go out by itself: only switches and fuses made for direct current."
    )
    return out


# ------------------------------------------------------------------ shelter


@op(
    "shelter_air",
    (
        "people",
        "volume",
        "air_per_person",
        "air_flow",
        "co2_limit",
        "co2_per_person",
        "oxygen_per_person",
        "oxygen_limit",
        "co2_outside",
        "equipment",
        "heat_per_person",
        "outside",
        "inside_limit",
        "wall_loss",
    ),
)
def _shelter(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n, vol = integer(p, "people"), need(p, "volume", "volume")
    limit = number(p, "co2_limit", None, 0.01)
    base = number(p, "co2_outside", None, 0.00043)
    if not base < limit <= 0.05:
        raise _bad(
            "params.co2_limit is a share: 0.01 for 1 % (10,000 ppm), above that of the outside and at most 0.05."
        )
    gas = n * number(p, "co2_per_person", None, 18.0) / 1000 / 3600  # m3/s, from L/h
    burn = n * number(p, "oxygen_per_person", None, 22.0) / 1000 / 3600
    least = number(p, "oxygen_limit", None, 0.18)
    if least >= 0.2095:
        raise _bad("params.oxygen_limit is a share below that of the air: 0.18 for 18 %.")
    flow = (
        _opt(p, "air_flow", "flow_rate", 0.0)
        if p.get("air_flow") is not None
        else n * _opt(p, "air_per_person", None, 3.0) / 3600
    )
    wanted = gas / (limit - base)
    closed_co2 = vol * (limit - base) / gas
    closed_o2 = vol * (0.2095 - least) / burn
    out: dict[str, Any] = {
        "air_needed": wanted,
        "air_needed_per_person": wanted / n * 3600,
        "closed_time_co2": closed_co2,
        "closed_time_oxygen": closed_o2,
        "closed_time": min(closed_co2, closed_o2),
        "volume_per_person": vol / n,
    }
    ctx.units = {
        "air_needed": "m3/s",
        "air_needed_per_person": "m3/h",
        "closed_time_co2": "s",
        "closed_time_oxygen": "s",
        "closed_time": "s",
        "volume_per_person": "m3",
    }
    parts = [
        f"{n} people in {fmt_sig(vol, 4)} m3: to stay below {fmt_sig(100 * limit, 3)} % of CO2 they need "
        f"{fmt_sig(wanted * 3600, 4)} m3/h of outside air, {fmt_sig(wanted / n * 3600, 3)} m3/h each",
        f"without any air the limit comes after {fmt_sig(min(closed_co2, closed_o2) / 3600, 3)} h",
    ]
    if flow:
        level = base + gas / flow
        out |= {
            "air_flow": flow,
            "co2_reached": level,
            "co2_ppm": level * 1e6,
            "oxygen_reached": 0.2095 - burn / flow,
            "air_changes": flow * 3600 / vol,
            "ok": bool(level <= limit * (1 + 1e-9)),
        }
        ctx.units |= {"air_flow": "m3/s", "co2_ppm": "ppm", "air_changes": "1/h"}
        parts.append(
            f"with {fmt_sig(flow * 3600, 4)} m3/h the CO2 settles at {fmt_sig(100 * level, 3)} % ({fmt_sig(level * 1e6, 4)} ppm)"
        )
        if level > limit * (1 + 1e-9):
            ctx.warn(
                "Not enough air for the limit asked: headache and drowsiness come first, then danger."
            )
    heat = n * number(p, "heat_per_person", "power", 100.0) + _opt(p, "equipment", "power", 0.0)
    out["heat"] = heat
    ctx.units["heat"] = "W"
    if p.get("outside") is not None:
        t0 = celsius(p, "outside")
        walls = _opt(p, "wall_loss", "thermal_conductance", 0.0)
        carry = 1.2 * 1006 * flow + walls
        top = celsius(p, "inside_limit", 30.0)
        if not walls:
            ctx.warn(
                "Walls that let no heat out: the temperature is the worst case. Buried walls take a large part of the heat: give "
                "wall_loss in W/K (U x area)."
            )
        if carry:
            out["temperature_reached"] = t0 + heat / carry
            ctx.units["temperature_reached"] = "C"
            parts.append(
                f"{fmt_sig(heat, 4)} W of heat bring the room to {fmt_sig(out['temperature_reached'], 3)} C with "
                f"{fmt_sig(t0, 3)} C outside"
            )
        if top > t0:
            air = max(heat / (top - t0) - walls, 0) / 1.2 / 1006
            out["air_for_heat"] = air
            ctx.units["air_for_heat"] = "m3/s"
            parts.append(
                f"to stay below {fmt_sig(top, 3)} C with air alone {fmt_sig(air * 3600, 4)} m3/h are needed"
            )
        else:
            ctx.warn(
                "The outside air is not cooler than the limit: air alone cannot cool the room."
            )
    ctx.formula = "CO2 = outside + production / flow; closed room t = V (limit - outside) / production; flow = heat / (rho cp dT)"
    ctx.formatted = sentence(parts)
    ctx.warn(
        "People at rest, air well mixed. In summer the heat, not the CO2, decides the flow. Keep a meter of CO2 and of carbon "
        "monoxide in the room: no engine, stove or charging of batteries inside. In a real emergency follow the authorities."
    )
    return out


@op("overpressure_valve", ("flow", "dp", "area", "Cd", "count"))
def _valve(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    cd, z = share(p, "Cd", 0.62), integer({"count": p.get("count", 1)}, "count")
    q = need(p, "flow", "flow_rate")
    if (p.get("dp") is None) == (p.get("area") is None):
        raise _bad(
            "Give dp, the over-pressure wanted, to find the opening; or area, the openings and leaks, to find dp.",
            '{"flow": [150, "m3/h"], "dp": 50}',
        )
    if p.get("dp") is not None:
        dp = need(p, "dp", "pressure")
        area = q / (cd * math.sqrt(2 * dp / 1.2))
    else:
        area = need(p, "area", "area")
        dp = (q / cd / area) ** 2 * 1.2 / 2
    out = {
        "dp": dp,
        "area": area,
        "area_each": area / z,
        "diameter_each": math.sqrt(4 * area / z / math.pi),
        "speed": q / area,
        "force_on_door": dp * 1.8,
    }
    ctx.units = {
        "dp": "Pa",
        "area": "m2",
        "area_each": "m2",
        "diameter_each": "m",
        "speed": "m/s",
        "force_on_door": "N",
    }
    ctx.formula = "Q = Cd A sqrt(2 dp / rho), rho = 1.2 kg/m3"
    ctx.formatted = (
        f"{fmt_sig(q * 3600, 4)} m3/h keep {fmt_sig(dp, 4)} Pa through {fmt_sig(area * 1e4, 4)} cm2 of openings in all: {z} "
        f"opening(s) of {fmt_sig(out['diameter_each'] * 1e3, 4)} mm; a door of 1.8 m2 is pushed with "
        f"{fmt_sig(out['force_on_door'], 3)} N."
    )
    ctx.warn(
        "Every crack counts as an opening: measure the pressure with a manometer. If the cracks are larger than the area found, "
        "the over-pressure is never reached."
    )
    return out


@op(
    "carbon_filter",
    (
        "flow",
        "area",
        "depth",
        "bulk_density",
        "capacity",
        "rate_constant",
        "concentration",
        "breakthrough",
        "residence_time",
    ),
)
def _carbon(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q, rho = need(p, "flow", "flow_rate"), number(p, "bulk_density", "density", 500.0)
    area = need(p, "area", "area")
    if (p.get("depth") is None) == (p.get("residence_time") is None):
        raise _bad(
            "Give depth of the bed, or residence_time wanted (0.1 to 0.5 s).",
            '{"flow": [60, "m3/h"], "area": 0.17, "depth": [50, "mm"]}',
        )
    depth = (
        need(p, "depth", "length")
        if p.get("depth") is not None
        else need(p, "residence_time", "time") * q / area
    )
    mass = area * depth * rho
    speed = q / area
    out: dict[str, Any] = {
        "depth": depth,
        "mass": mass,
        "face_velocity": speed,
        "residence_time": depth / speed,
    }
    ctx.units = {"depth": "m", "mass": "kg", "face_velocity": "m/s", "residence_time": "s"}
    parts = [
        f"{fmt_sig(mass, 4)} kg of carbon in {fmt_sig(depth * 1e3, 4)} mm, air at {fmt_sig(speed, 3)} m/s, "
        f"{fmt_sig(depth / speed, 3)} s of contact"
    ]
    if p.get("concentration") is not None:
        c0 = need(p, "concentration", "density")
        we = share(p, "capacity")
        kv = need(p, "rate_constant", None)  # 1/s
        ratio = number(p, "breakthrough", None, 0.01)
        if ratio >= 1:
            raise _bad("params.breakthrough is the share of the concentration that may pass: 0.01.")
        critical = rho * q / kv * math.log((1 - ratio) / ratio)
        life = max(we / (q * c0) * (mass - critical), 0.0)
        out |= {"critical_mass": critical, "service_time": life, "adsorbed_mass": we * mass}
        ctx.units |= {"critical_mass": "kg", "service_time": "s", "adsorbed_mass": "kg"}
        parts.append(
            f"it holds for {fmt_sig(life / 3600, 3)} h before {fmt_sig(100 * ratio, 3)} % passes"
            if life
            else "the bed is too thin: the gas passes from the start"
        )
    ctx.formula = "t = We / (Q C0) (M - rho Q / kv ln((1 - b) / b)) (Wheeler and Jonas); contact = depth / speed"
    ctx.formatted = sentence(parts)
    if depth / speed < 0.1:
        ctx.warn(
            "Less than 0.1 s of contact: too little for most vapours. A deeper bed or a larger area."
        )
    ctx.warn(
        "A sizing, not a protection: only a certified filter with its test report protects from toxic gas. Plain carbon does not "
        "hold ammonia, carbon monoxide, chlorine cyanide and many others; humidity lowers its capacity. A dust filter "
        "goes before "
        "and one of class H13 or better after."
    )
    return out


@op("filter_train", ("flow", "stages", "duct_loss", "overpressure", "fan_efficiency", "clogging"))
def _train(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q = need(p, "flow", "flow_rate")
    raw = p.get("stages")
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 20
        or not all(isinstance(r, list) and len(r) in (3, 4) for r in raw)
    ):
        raise _bad(
            "params.stages: [[name, pressure drop in Pa, at this flow, exponent], ...]; exponent 1 for HEPA and carbon, 1.5 to 2 "
            "for coarse filters and ducts.",
            '{"flow": [120, "m3/h"], "stages": [["coarse", 50, [500, "m3/h"], 1.5], ["carbon", 200, [150, "m3/h"], 1], ["HEPA", '
            '250, [300, "m3/h"], 1]]}',
        )
    dirty = number(p, "clogging", None, 2.0)
    if dirty < 1:
        raise _bad(
            "params.clogging is how many times the clean pressure drop at the end of life: 2."
        )
    rows, clean = [], 0.0
    for r in raw:
        dp = need({"dp": r[1]}, "dp", "pressure") * (
            q / need({"flow": r[2]}, "flow", "flow_rate")
        ) ** need({"e": r[3] if len(r) == 4 else 1.0}, "e", None)
        rows.append({"stage": str(r[0])[:40], "dp": dp})
        clean += dp
    extra = _opt(p, "duct_loss", "pressure", 0.0) + _opt(p, "overpressure", "pressure", 0.0)
    eta = share(p, "fan_efficiency", 0.35)
    end = clean * dirty + extra
    out = {
        "clean_pressure": clean + extra,
        "end_pressure": end,
        "fan_power_clean": q * (clean + extra) / eta,
        "fan_power": q * end / eta,
        "air_power": q * end,
        "stages": rows,
    }
    ctx.units = {
        "clean_pressure": "Pa",
        "end_pressure": "Pa",
        "fan_power_clean": "W",
        "fan_power": "W",
        "air_power": "W",
    }
    ctx.formula = "dp = dp_nominal (Q / Q_nominal)^e; P = Q dp / efficiency"
    ctx.formatted = (
        f"{fmt_sig(q * 3600, 4)} m3/h: {fmt_sig(clean + extra, 4)} Pa with clean filters, {fmt_sig(end, 4)} Pa at the "
        "end of their "
        f"life; the fan takes {fmt_sig(out['fan_power'], 4)} W "
        f"({', '.join(str(r['stage']) + ' ' + fmt_sig(r['dp'], 3) + ' Pa' for r in rows)})."
    )
    if out["air_power"] > 25:
        ctx.warn(
            "By hand a person keeps about 50 W for long, and a hand crank wastes a half: this flow is too much without power."
        )
    ctx.warn("Choose the fan on its curve at the end pressure, not at zero pressure.")
    return out


@op("fallout_decay", ("rate", "time", "at", "stay_from", "stay_to", "shelter_factor"))
def _fallout(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    r0, t0 = need(p, "rate", None), need(p, "time", "time") / 3600
    e = math.log(10) / math.log(7)

    def at(t: float) -> float:
        return r0 * (t / t0) ** -e

    out: dict[str, Any] = {
        "exponent": e,
        "after_7_times": at(7 * t0),
        "after_49_times": at(49 * t0),
    }
    parts = [
        f"dose rate {fmt_sig(r0, 4)} at {fmt_sig(t0, 3)} h after the explosion: {fmt_sig(at(7 * t0), 3)} at "
        f"{fmt_sig(7 * t0, 3)} h, "
        f"{fmt_sig(at(49 * t0), 3)} at {fmt_sig(49 * t0, 4)} h"
    ]
    if p.get("at") is not None:
        t = need(p, "at", "time") / 3600
        out["rate_at"] = at(t)
        parts.append(f"{fmt_sig(at(t), 4)} at {fmt_sig(t, 4)} h")
    if p.get("stay_to") is not None:
        a = number(p, "stay_from", "time", t0 * 3600) / 3600
        b = need(p, "stay_to", "time") / 3600
        if b <= a:
            raise _bad("params.stay_to must come after stay_from (hours after the explosion).")
        dose = r0 * t0**e / (e - 1) * (a ** (1 - e) - b ** (1 - e))
        pf = number(p, "shelter_factor", None, 1.0)
        if pf < 1:
            raise _bad(
                "params.shelter_factor is how many times the shelter lowers the dose: 10, 40, 1000."
            )
        out |= {"dose_outside": dose, "dose_inside": dose / pf}
        parts.append(
            f"from {fmt_sig(a, 3)} to {fmt_sig(b, 4)} h the dose is {fmt_sig(dose, 4)} outside and {fmt_sig(dose / pf, 3)} inside"
        )
    ctx.units = {}
    ctx.formula = (
        "R = R0 (t / t0)^-1.183: ten times less for each seven times longer; dose = integral of R"
    )
    ctx.formatted = sentence(parts) + " Dose rates and doses in the unit of the rate."
    ctx.warn(
        "Rule of thumb for one explosion, from some hours to about two weeks, when no more fallout arrives. It does not hold for "
        "a nuclear power plant. A meter and the orders of the authorities decide when to go out."
    )
    return out


# ------------------------------------------------------------------ water


@op(
    "rain_tank",
    (
        "roof_area",
        "monthly_rain",
        "rainy_days",
        "runoff",
        "first_flush",
        "tank",
        "daily_use",
        "start_share",
        "dry_days",
    ),
)
def _rain(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    roof, tank = need(p, "roof_area", "area"), need(p, "tank", "volume")
    use = need(p, "daily_use", "volume")
    raw = p.get("monthly_rain")
    if not isinstance(raw, list) or len(raw) != 12:
        raise _bad(
            "params.monthly_rain: 12 values in mm, January first.",
            '{"roof_area": 120, "tank": 15, "daily_use": 0.5, '
            '"monthly_rain": [60, 60, 70, 90, 110, 95, 90, 90, 110, 95, 90, 70]}',
        )
    rain = [_opt({"mm": x}, "mm", None, 0.0) for x in raw]
    days = p.get("rainy_days", 8)
    wet = [
        max(1, min(round(_opt({"d": x}, "d", None, 0.0)), 28))
        for x in (days if isinstance(days, list) and len(days) == 12 else [days] * 12)
    ]
    c = share(p, "runoff", 0.85)
    waste = _opt(p, "first_flush", None, 0.5)  # mm for each rainy day
    level = tank * _opt(p, "start_share", None, 0.5)
    if level > tank:
        raise _bad("params.start_share is a share of the tank, at most 1.")
    caught = spilled = missing = 0.0
    empty = 0
    for year in range(2):  # the second year starts from the level left by the first
        caught = spilled = missing = 0.0
        empty = 0
        for month, n in enumerate(_DAYS):
            drop = rain[month] / wet[month]
            step = n / wet[month]
            falls = {int(step * (k + 0.5)) for k in range(wet[month])}
            for d in range(n):
                got = roof * max(drop - waste, 0) * c / 1000 if d in falls else 0.0
                caught += got
                level += got
                if level > tank:
                    spilled += level - tank
                    level = tank
                if level >= use:
                    level -= use
                else:
                    missing += use - level
                    empty += 1
                    level = 0.0
        del year
    dry = integer({"dry_days": p.get("dry_days", 30)}, "dry_days")
    total = 365 * use
    mean_mm = sum(rain)
    net = sum(max(rain[m] / wet[m] - waste, 0) * wet[m] for m in range(12)) * c / 1000
    out = {
        "collected": caught,
        "spilled": spilled,
        "missing": missing,
        "covered_share": 1 - missing / total,
        "days_without_water": empty,
        "autonomy_days": tank / use,
        "use_to_pass_dry_days": tank / dry,
        "roof_needed": total / net if net else None,
        "yearly_rain": mean_mm,
    }
    ctx.units = {
        "collected": "m3",
        "spilled": "m3",
        "missing": "m3",
        "autonomy_days": "day",
        "use_to_pass_dry_days": "m3",
        "roof_needed": "m2",
        "yearly_rain": "mm",
    }
    ctx.formula = "each rainy day: (rain - first flush) x roof x runoff goes into the tank; each day the use goes out"
    ctx.formatted = (
        f"{fmt_sig(caught, 4)} m3 collected in a year, {fmt_sig(spilled, 4)} lost from the overflow: "
        f"{fmt_sig(100 * out['covered_share'], 3)} % of "
        f"the {fmt_sig(total, 4)} m3 wanted. A full tank lasts {fmt_sig(tank / use, 3)} days; to pass {dry} dry days use at most "
        f"{fmt_sig(tank / dry * 1000, 4)} L a day"
        + (f"; a roof of {fmt_sig(total / net, 4)} m2 collects as much as is used." if net else ".")
    )
    ctx.warn(
        "Rain is spread evenly on the rainy days: a real year has longer dry spells, give dry_days from the local records. Rain "
        "water is not drinking water: no connection with the mains, and treatment and analysis before any use for people."
    )
    return out


@op(
    "water_disinfection",
    (
        "volume",
        "dose",
        "residual",
        "demand",
        "product_share",
        "product_density",
        "contact_time",
        "flow",
        "uv_nominal_flow",
        "uv_power",
        "lamp_hours",
    ),
)
def _water(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    parts: list[str] = []
    ctx.units = {}
    if p.get("volume") is not None:
        v = need(p, "volume", "volume")
        want = number(p, "residual", None, 0.5)
        dose = (
            need(p, "dose", None)
            if p.get("dose") is not None
            else want + _opt(p, "demand", None, 1.0)
        )
        rich = share(p, "product_share", 0.05)
        grams = dose * v  # mg/L = g/m3
        liquid = grams / 1000 / (rich * number(p, "product_density", "density", 1080.0))
        minutes = number(p, "contact_time", "time", 1800.0) / 60
        out |= {"chlorine": grams / 1000, "product_volume": liquid, "contact_value": want * minutes}
        ctx.units |= {"chlorine": "kg", "product_volume": "m3", "contact_value": "mg min/L"}
        parts.append(
            f"{fmt_sig(grams, 4)} g of chlorine for {fmt_sig(v, 4)} m3 at {fmt_sig(dose, 3)} mg/L: "
            f"{fmt_sig(liquid * 1e6, 4)} mL of a "
            f"product with {fmt_sig(100 * rich, 3)} % of active chlorine; wait {fmt_sig(minutes, 3)} minutes, then at least "
            f"{fmt_sig(want, 3)} mg/L must be left"
        )
        if dose > 5:
            ctx.warn(
                "Above 5 mg/L of chlorine the water is not fit to drink (guideline of the WHO)."
            )
        if minutes < 30:
            ctx.warn("At least 30 minutes of contact, longer with cold or cloudy water.")
        ctx.warn(
            "Plain bleach without perfume or detergents, never mixed with acids. Water clear before the chlorine: cloudy water "
            "hides the germs. Chlorine does not stop cryptosporidium and does not remove metals or toxins."
        )
    if p.get("flow") is not None:
        q = need(p, "flow", "flow_rate")
        size = need(p, "uv_nominal_flow", "flow_rate")
        units = math.ceil(q / size - 1e-9)
        power = _opt(p, "uv_power", "power", 0.0) * units
        lamps = 8760 / number(p, "lamp_hours", None, 9000.0) * units
        out |= {
            "uv_units": units,
            "uv_load": q / (units * size),
            "energy_per_day": power * 86400,
            "lamps_per_year": lamps,
        }
        ctx.units |= {"energy_per_day": "J"}
        parts.append(
            f"{units} ultraviolet unit(s) for {fmt_sig(q * 6e4, 4)} L/min at {fmt_sig(100 * q / units / size, 3)} % of "
            "the nominal flow, "
            f"{fmt_sig(power * 24 / 1e3, 3)} kWh a day, {fmt_sig(lamps, 3)} lamp(s) a year"
        )
        ctx.warn(
            "The nominal flow of the unit holds for clear water (transmittance of the data sheet, below 1 NTU) after a filter of "
            "5 um. Ultraviolet leaves nothing in the pipes: water must be used at once."
        )
    if not parts:
        raise _bad(
            "Give volume, for chlorine; or flow with uv_nominal_flow, for ultraviolet light.",
            '{"volume": 1, "residual": 0.5, "demand": 1.5, "product_share": 0.05}',
        )
    ctx.formula = "chlorine = (demand + residual) x volume; product = chlorine / (share x density); units = flow / nominal flow"
    ctx.formatted = sentence(parts)
    return out


@op("pressure_tank", ("flow", "p_on", "p_off", "starts_per_hour", "precharge", "volume"))
def _tank(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q = need(p, "flow", "flow_rate")
    on, off = need(p, "p_on", "pressure"), need(p, "p_off", "pressure")
    if off <= on:
        raise _bad("params.p_off, where the pump stops, must be above p_on (gauge pressures).")
    pre = number(p, "precharge", "pressure", 0.9 * on)
    if pre > on:
        raise _bad("params.precharge, the air pressure of the empty tank, is not above p_on.")
    z = number(p, "starts_per_hour", None, 15.0)
    share_water = (pre + _ATM) / (on + _ATM) - (pre + _ATM) / (off + _ATM)
    useful = q * 3600 / z / 4  # worst case: the use is half of the flow of the pump
    size = useful / share_water
    out = {
        "volume": size,
        "useful_water": useful,
        "water_share": share_water,
        "precharge": pre,
    }
    ctx.units = {"volume": "m3", "useful_water": "m3", "precharge": "Pa"}
    text = (
        f"Tank of at least {fmt_sig(size * 1e3, 4)} L with {fmt_sig(pre / 1e5, 3)} bar of air: "
        f"{fmt_sig(useful * 1e3, 3)} L between "
        f"{fmt_sig(on / 1e5, 3)} and {fmt_sig(off / 1e5, 3)} bar, at most {fmt_sig(z, 3)} starts an hour"
    )
    if p.get("volume") is not None:
        have = need(p, "volume", "volume")
        out |= {"starts_with_volume": q * 3600 / 4 / (have * share_water)}
        ctx.units["starts_with_volume"] = "1/h"
        text += f"; with {fmt_sig(have * 1e3, 4)} L the pump starts {fmt_sig(out['starts_with_volume'], 3)} times an hour"
    ctx.formula = (
        "V = Q / (4 z) / ((p0 + 1) / (p_on + 1) - (p0 + 1) / (p_off + 1)), absolute pressures"
    )
    ctx.formatted = text + "."
    ctx.warn("Pump of constant speed. With an inverter a small tank is enough: see the maker.")
    return out
