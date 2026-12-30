"""eng_calc: hydrogen from the cell to the socket, level 55 (D171).

Formulas: Faraday's law and the voltages of water splitting from the enthalpies of formation (285.83 and 241.826 kJ/mol);
density of hydrogen with the equation of Lemmon, Huber and Leachman (2008, NIST); isentropic compression in stages;
isentropic nozzle, choked or not; volume taken by the hydrogen in the mixture; energy of the mixture for the power of a
four-stroke engine; Buck for the water vapour. Usual figures of electrolysers: US DOE technical targets, status 2022.
Rules for the engine: US DOE course on hydrogen engines (2001) and Goyal et al., Int. J. Hydrogen Energy 86 (2024).
Microturbine: air with cp(T) (polynomial of the thermodynamics tables), compared with the measurements of the 3 kW
turbine of MTT in the thesis of W. Visser (TU Delft, chapter 18).
Pressures are absolute, except where the name says otherwise.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, integer, need
from .eng_design import number, op, sentence, share
from .eng_llm import _bad, _opt

_F = 96485.33212
_R = 8.314462618
_M = 2.01588e-3
_M_AIR = 28.9647e-3
_LHV = 241826.0 / _M
_HHV = 285830.0 / _M
_U_TN = 285830.0 / (2 * _F)
_ATM = 101325.0
_NM3 = _ATM * _M / (_R * 273.15)  # kg in a normal cubic metre
_KWH = 3.6e6
_AIR_PER_H2 = 0.5 / 0.2095  # volumes of air for one of hydrogen, stoichiometric
_AFR = _AIR_PER_H2 * _M_AIR / _M
_GAMMA = 1.405
_AUTOIGNITION = 853.0
_Z = (
    (0.05888460, 1.325, 1.0),
    (-0.06136111, 1.87, 1.0),
    (-0.002650473, 2.5, 2.0),
    (0.002731125, 2.8, 2.0),
    (0.001802374, 2.938, 2.42),
    (-0.001150707, 3.14, 2.63),
    (0.9588528e-4, 3.37, 3.0),
    (-0.1109040e-6, 3.75, 4.0),
    (0.1264403e-9, 4.0, 5.0),
)


def _compressibility(p: float, t: float) -> float:
    if not (150 <= t <= 1000 and p <= 200e6):
        raise _bad("Hydrogen as a gas: from -123 C to 727 C, up to 2000 bar.")
    return 1 + math.fsum(a * (100 / t) ** b * (p / 1e6) ** c for a, b, c in _Z)


def _density(p: float, t: float) -> float:
    return p * _M / (_compressibility(p, t) * _R * t)


def _kelvin(p: dict[str, Any], key: str, default: float) -> float:
    return celsius(p, key, default) + 273.15


def _saturation(t: float) -> float:
    """Vapour pressure of water in Pa, t in C, over water or over ice (Buck)."""
    if not -80 <= t <= 100:
        raise _bad("Water vapour: from -80 to 100 C.")
    if t >= 0:
        return 611.21 * math.exp((18.678 - t / 234.5) * t / (257.14 + t))
    return 611.15 * math.exp((23.036 - t / 333.7) * t / (279.82 + t))


@op("hydrogen_gas", ("p", "temperature", "mass", "volume"))
def _gas(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pr, t = number(p, "p", "pressure", _ATM), _kelvin(p, "temperature", 15.0)
    rho = _density(pr, t)
    out: dict[str, Any] = {"density": rho, "compressibility": _compressibility(pr, t)}
    parts = [
        f"hydrogen at {fmt_sig(pr / 1e5, 4)} bar absolute, {fmt_sig(t - 273.15, 4)} C: {fmt_sig(rho, 4)} kg/m3, "
        f"Z = {fmt_sig(out['compressibility'], 4)}"
    ]
    if p.get("mass") is not None and p.get("volume") is not None:
        raise _bad("Give mass or volume, not both.")
    m = need(p, "mass", "mass") if p.get("mass") is not None else None
    if p.get("volume") is not None:
        m = rho * need(p, "volume", "volume")
    if m is not None:
        out |= {
            "mass": m,
            "volume": m / rho,
            "normal_volume": m / _NM3,
            "energy_lhv": m * _LHV,
            "energy_hhv": m * _HHV,
        }
        parts.append(
            f"{fmt_sig(m, 4)} kg fill {fmt_sig(m / rho, 4)} m3 ({fmt_sig(m / _NM3, 4)} normal m3) and hold "
            f"{fmt_sig(m * _LHV / _KWH, 4)} kWh (lower heating value)"
        )
    ctx.units = {
        "density": "kg/m3",
        "mass": "kg",
        "volume": "m3",
        "normal_volume": "m3 at 0 C and 1 atm",
        "energy_lhv": "J",
        "energy_hhv": "J",
    }
    ctx.formula = "rho = p M / (Z R T), Z of Lemmon et al. (2008); lower heating value 241.826 kJ/mol, higher 285.83"
    ctx.formatted = sentence(parts)
    return out


@op(
    "electrolyzer",
    (
        "type",
        "cells",
        "I",
        "area",
        "V_cell",
        "mass",
        "time",
        "faraday_efficiency",
        "auxiliary",
    ),
)
def _electrolyzer(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "type", ("pem", "alkaline"), "pem")
    v = number(p, "V_cell", "voltage", 1.9)
    if not 1.23 < v < 4:
        raise _bad(
            "params.V_cell is the voltage of one cell: above 1.23 V, about 1.7 to 2.2 V in use."
        )
    eta = share(p, "faraday_efficiency", 0.975)
    aux = _opt(p, "auxiliary", None, 4.0)
    cells = integer({"cells": p.get("cells", 1)}, "cells")
    t = _opt(p, "time", "time", 3600.0)
    if t == 0:
        raise _bad("params.time must be above 0.")
    if (p.get("I") is None) == (p.get("mass") is None):
        raise _bad(
            "Give I, the current, or mass with time, the hydrogen wanted.",
            '{"cells": 20, "mass": 0.5, "time": [6, "hour"]}',
        )
    if p.get("I") is not None:
        i = need(p, "I", "current")
        rate = eta * cells * i * _M / (2 * _F)
    else:
        rate = need(p, "mass", "mass") / t
        i = rate * 2 * _F / (_M * eta * cells)
    stack = cells * v * i
    spec = stack / rate / _KWH
    j = {"pem": 2.0, "alkaline": 0.5}[kind] * 1e4
    out: dict[str, Any] = {
        "current": i,
        "voltage": cells * v,
        "stack_power": stack,
        "hydrogen_rate": rate,
        "hydrogen_mass": rate * t,
        "normal_flow": rate / _NM3,
        "oxygen_mass": rate * t * 15.9994e-3 / _M,
        "water_volume": rate * t * 18.01528e-3 / _M / 998.0,
        "stack_kwh_per_kg": spec,
        "system_kwh_per_kg": spec + aux,
        "system_power": (spec + aux) * _KWH * rate,
        "energy": (spec + aux) * _KWH * rate * t,
        "efficiency_lhv": _LHV / _KWH / (spec + aux),
        "heat": cells * i * (v - _U_TN),
        "area_needed": i / j,
    }
    parts = [
        f"{cells} cells in series, {fmt_sig(i, 4)} A at {fmt_sig(cells * v, 4)} V: "
        f"{fmt_sig(rate * 3.6e6, 4)} g/h of hydrogen ({fmt_sig(rate / _NM3 * 3.6e6, 4)} normal litres an hour)",
        f"{fmt_sig(out['system_power'] / 1e3, 4)} kW drawn, {fmt_sig(spec + aux, 4)} kWh/kg with the auxiliaries",
        f"in {fmt_sig(t / 3600, 4)} h {fmt_sig(rate * t, 4)} kg, {fmt_sig(out['water_volume'] * 1e3, 4)} L of pure water",
    ]
    if p.get("area") is not None:
        out["current_density"] = i / need(p, "area", "area")
        parts.append(f"{fmt_sig(out['current_density'] / 1e4, 4)} A/cm2")
        if out["current_density"] > 1.5 * j:
            ctx.warn(
                f"More current than usual for the area: products of the {kind} type work at about "
                f"{j / 1e4:g} A/cm2; the voltage of the cell will be higher than {v:g} V."
            )
    else:
        parts.append(f"about {fmt_sig(i / j * 1e4, 4)} cm2 for each cell")
    ctx.units = {
        "current": "A",
        "voltage": "V",
        "stack_power": "W",
        "hydrogen_rate": "kg/s",
        "hydrogen_mass": "kg",
        "normal_flow": "m3/s at 0 C and 1 atm",
        "oxygen_mass": "kg",
        "water_volume": "m3",
        "stack_kwh_per_kg": "kWh/kg",
        "system_kwh_per_kg": "kWh/kg",
        "system_power": "W",
        "energy": "J",
        "heat": "W",
        "area_needed": "m2",
        "current_density": "A/m2",
    }
    ctx.formula = "m = eta N I t M / (2 F); P = N V I; heat = N I (V - 1.481 V)"
    ctx.formatted = sentence(parts)
    if p.get("V_cell") is None:
        ctx.warn(
            "V_cell = 1.9 V assumed (DOE status 2022): use the curve of the maker of the cell."
        )
    ctx.warn(
        "Hydrogen and oxygen must leave by separate pipes. A cell that gives them mixed (HHO, brown gas) makes an "
        "explosive that must not be stored or compressed."
    )
    return out


@op("fuel_cell", ("cells", "I", "V_cell", "power", "utilization", "time"))
def _fuel_cell(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    v = number(p, "V_cell", "voltage", 0.65)
    if not 0 < v < 1.23:
        raise _bad("params.V_cell is the voltage of one cell: below 1.23 V, about 0.6 to 0.75 V.")
    cells, use = (
        integer({"cells": p.get("cells", 1)}, "cells"),
        share(p, "utilization", 0.95),
    )
    if (p.get("I") is None) == (p.get("power") is None):
        raise _bad("Give I or power.")
    i = need(p, "I", "current") if p.get("I") is not None else need(p, "power", "power") / cells / v
    rate = cells * i * _M / (2 * _F) / use
    pw = cells * v * i
    out: dict[str, Any] = {
        "power": pw,
        "current": i,
        "voltage": cells * v,
        "hydrogen_rate": rate,
        "efficiency_lhv": pw / (rate * _LHV),
        "heat": cells * i * (_U_TN - v),
        "air_flow": cells * i / (4 * _F) / 0.2095 * 2 * _M_AIR,
    }
    text = (
        f"Fuel cell: {fmt_sig(pw / 1e3, 4)} kW, {fmt_sig(i, 4)} A at {fmt_sig(cells * v, 4)} V, "
        f"{fmt_sig(rate * 3.6e6, 4)} g/h of hydrogen, efficiency {fmt_sig(100 * out['efficiency_lhv'], 3)} % "
        f"(lower heating value), {fmt_sig(out['heat'] / 1e3, 4)} kW of heat"
    )
    if p.get("time") is not None:
        out["hydrogen_mass"] = rate * need(p, "time", "time")
        text += f"; {fmt_sig(out['hydrogen_mass'], 4)} kg in all"
    ctx.units = {
        "power": "W",
        "current": "A",
        "voltage": "V",
        "hydrogen_rate": "kg/s",
        "heat": "W",
        "air_flow": "kg/s",
        "hydrogen_mass": "kg",
    }
    ctx.formula = "H2 = N I M / (2 F u); efficiency = P / (H2 LHV); heat = N I (1.481 V - V); air twice the need"
    ctx.formatted = text + "."
    ctx.warn("Power of the stack: the air blower and the inverter take a part of it.")
    return out


@op("hydrogen_drying", ("p", "temperature", "dew_point", "rate", "time"))
def _drying(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pr, t = need(p, "p", "pressure"), celsius(p, "temperature", 60.0)
    dew = celsius(p, "dew_point", -40.0)
    wet, dry = _saturation(t), _saturation(dew)
    if wet >= pr or dew > t:
        raise _bad(
            "The pressure must exceed that of the vapour, and dew_point must be below temperature."
        )
    k = 18.01528e-3 / _M
    before, after = k * wet / (pr - wet), k * dry / (pr - dry)
    out: dict[str, Any] = {
        "water_before": before,
        "water_after": after,
        "water_removed": before - after,
        "vapour_share": wet / pr,
    }
    text = (
        f"Hydrogen leaves the cell with {fmt_sig(before * 1e3, 4)} g of water for each kg of hydrogen; "
        f"{fmt_sig((before - after) * 1e3, 4)} g to remove for a dew point of {fmt_sig(dew, 3)} C at this pressure"
    )
    if p.get("rate") is not None:
        out["water_rate"] = (before - after) * need(p, "rate", "mass_flow_rate")
        text += f", {fmt_sig(out['water_rate'] * 3.6e6, 4)} g/h"
        if p.get("time") is not None:
            out["water_mass"] = out["water_rate"] * need(p, "time", "time")
            text += f", {fmt_sig(out['water_mass'], 4)} kg between two regenerations"
    ctx.units = {
        "water_before": "kg/kg",
        "water_after": "kg/kg",
        "water_removed": "kg/kg",
        "water_rate": "kg/s",
        "water_mass": "kg",
    }
    ctx.formula = "w = 8.937 pv / (p - pv), pv of saturated water (Buck)"
    ctx.formatted = text + "."
    return out


@op(
    "hydrogen_compression",
    ("p1", "p2", "temperature", "rate", "stages", "efficiency", "motor_efficiency", "T_limit"),
)
def _compression(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    p1, p2 = need(p, "p1", "pressure"), need(p, "p2", "pressure")
    if p2 <= p1:
        raise _bad("p2, the delivery, must be above p1 (absolute pressures).")
    t1 = _kelvin(p, "temperature", 30.0)
    eta, mot = share(p, "efficiency", 0.65), share(p, "motor_efficiency", 0.9)
    limit = _kelvin(p, "T_limit", 150.0)
    if limit <= t1:
        raise _bad("T_limit must be above the inlet temperature.")
    e = (_GAMMA - 1) / _GAMMA

    def outlet(n: int) -> float:
        return t1 * (1 + ((p2 / p1) ** (e / n) - 1) / eta)

    least = next(n for n in range(1, 60) if outlet(n) <= limit or n == 59)
    n = integer({"stages": p.get("stages", least)}, "stages")
    ratio = (p2 / p1) ** (1 / n)
    # the mean Z of the stage makes the work of a real gas from that of an ideal one
    work = 0.0
    for i in range(n):
        a, b = p1 * ratio**i, p1 * ratio ** (i + 1)
        z = (_compressibility(a, t1) + _compressibility(b, min(outlet(n), 900.0))) / 2
        work += z * _R / _M * t1 / e * (ratio**e - 1) / eta
    work /= mot
    out: dict[str, Any] = {
        "stages": n,
        "stages_needed": least,
        "stage_ratio": ratio,
        "outlet_temperature": outlet(n),
        "work_per_kg": work,
        "kwh_per_kg": work / _KWH,
        "share_of_lhv": work / _LHV,
    }
    text = (
        f"{n} stage(s) with cooling between them, ratio {fmt_sig(ratio, 4)} each, outlet "
        f"{fmt_sig(outlet(n) - 273.15, 4)} C, {fmt_sig(work / _KWH, 4)} kWh for each kg "
        f"({fmt_sig(100 * work / _LHV, 3)} % of the energy of the hydrogen)"
    )
    if p.get("rate") is not None:
        out["power"] = work * need(p, "rate", "mass_flow_rate")
        text += f", {fmt_sig(out['power'], 4)} W"
    ctx.units = {
        "outlet_temperature": "K",
        "work_per_kg": "J/kg",
        "kwh_per_kg": "kWh/kg",
        "power": "W",
    }
    ctx.formula = "w = Z R T1 g/(g-1) (r^((g-1)/g) - 1) / eta for each stage, g = 1.405"
    ctx.formatted = text + "."
    if outlet(n) > limit:
        ctx.warn(
            f"Outlet above {fmt_sig(limit - 273.15, 4)} C: at least {least} stages are needed."
        )
    ctx.warn(
        "Only compressors made for hydrogen: one for air draws air in, sparks and leaks at the seals."
    )
    return out


@op("hydrogen_storage", ("mass", "volume", "p", "p_min", "temperature", "consumption", "T_max"))
def _storage(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    top, low = need(p, "p", "pressure"), number(p, "p_min", "pressure", 2e5)
    if low >= top:
        raise _bad("p_min, the pressure of the empty tank, must be below p (absolute pressures).")
    t = _kelvin(p, "temperature", 15.0)
    hot = _kelvin(p, "T_max", 50.0)
    a, b = _density(top, t), _density(low, t)
    if (p.get("mass") is None) == (p.get("volume") is None):
        raise _bad("Give mass, the hydrogen to use, or volume of the tank.")
    v = (
        need(p, "volume", "volume")
        if p.get("volume") is not None
        else need(p, "mass", "mass") / (a - b)
    )
    lo, hi = top, 3 * top
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _density(mid, hot) < a else (lo, mid)
    use = (a - b) * v
    out: dict[str, Any] = {
        "volume": v,
        "usable_mass": use,
        "total_mass": a * v,
        "left_mass": b * v,
        "usable_energy": use * _LHV,
        "pressure_when_hot": lo,
    }
    text = (
        f"Tank of {fmt_sig(v, 4)} m3 at {fmt_sig(top / 1e5, 4)} bar absolute: {fmt_sig(use, 4)} kg to use, "
        f"{fmt_sig(use * _LHV / _KWH, 4)} kWh, {fmt_sig(b * v, 3)} kg left inside; "
        f"{fmt_sig(lo / 1e5, 4)} bar at {fmt_sig(hot - 273.15, 3)} C"
    )
    if p.get("consumption") is not None:
        out["duration"] = use / need(p, "consumption", "mass_flow_rate")
        text += f"; it lasts {fmt_sig(out['duration'] / 3600, 4)} h"
    ctx.units = {
        "volume": "m3",
        "usable_mass": "kg",
        "total_mass": "kg",
        "left_mass": "kg",
        "usable_energy": "J",
        "pressure_when_hot": "Pa",
        "duration": "s",
    }
    ctx.formula = "m = V (rho(p) - rho(p_min)), rho of Lemmon et al. (2008)"
    ctx.formatted = text + "."
    ctx.warn(
        "Buy a certified tank for hydrogen with its relief valve: hydrogen makes many strong steels brittle, and "
        "a home-made tank cannot be checked by a calculation of volume."
    )
    return out


@op(
    "hydrogen_engine",
    (
        "power",
        "bore",
        "stroke",
        "cylinders",
        "n",
        "lambda",
        "injection",
        "volumetric_efficiency",
        "brake_efficiency",
        "compression_ratio",
        "p_intake",
        "T_intake",
        "bore_stroke_ratio",
    ),
)
def _engine(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n = need(p, "n", "angular_velocity") / (2 * math.pi)
    lam = number(p, "lambda", None, 2.2)
    if not 1 <= lam <= 5:
        raise _bad(
            "params.lambda is the air ratio: 1 (all the air is used) to 5, about 2 to 2.5 in use."
        )
    direct = choice(p, "injection", ("port", "direct"), "port") == "direct"
    ve, eta = share(p, "volumetric_efficiency", 0.85), share(p, "brake_efficiency", 0.28)
    cr = number(p, "compression_ratio", None, 11.0)
    if cr <= 1:
        raise _bad("params.compression_ratio is above 1.")
    pi, ti = number(p, "p_intake", "pressure", _ATM), _kelvin(p, "T_intake", 25.0)
    z = integer({"cylinders": p.get("cylinders", 1)}, "cylinders")
    air = lam * _AIR_PER_H2
    x = 1 / (1 + air)
    moles = ve * pi / (_R * ti)  # drawn in for each m3 of displacement
    h2 = moles / air if direct else moles * x
    heat = h2 * _M * _LHV
    bmep = eta * heat
    out: dict[str, Any] = {}
    if (p.get("bore") is None) != (p.get("stroke") is None):
        raise _bad("Give bore with stroke.")
    if (p.get("power") is None) == (p.get("bore") is None):
        raise _bad(
            "Give power, to size the engine, or bore and stroke, to know its power.",
            '{"power": [4, "kW"], "n": [3000, "rpm"], "lambda": 2.2}',
        )
    if p.get("power") is not None:
        pw = need(p, "power", "power")
        vd = pw * 2 / (bmep * n)
        shape = number(p, "bore_stroke_ratio", None, 1.0)
        b = (4 * vd / z * shape / math.pi) ** (1 / 3)
        s = b / shape
    else:
        b, s = need(p, "bore", "length"), need(p, "stroke", "length")
        vd = math.pi / 4 * b * b * s * z
        pw = bmep * vd * n / 2
    fuel = h2 * _M * vd * n / 2
    end = (ti + 30) * cr**0.36
    m_mix = x * _M + (1 - x) * _M_AIR
    out |= {
        "power": pw,
        "torque": pw / (2 * math.pi * n),
        "displacement": vd,
        "bore": b,
        "stroke": s,
        "bmep": bmep,
        "piston_speed": 2 * s * n,
        "fuel_flow": fuel,
        "fuel_per_cycle": fuel * 2 / n / z,
        "afr": lam * _AFR,
        "hydrogen_volume_share": x,
        "mixture_gas_constant": _R / m_mix,
        "lhv": _LHV,
        "heat_rejected": pw * (1 / eta - 1),
        "exhaust_water": fuel * 18.01528e-3 / _M,
        "compression_temperature": end,
    }
    ctx.units = {
        "power": "W",
        "torque": "N*m",
        "displacement": "m3",
        "bore": "m",
        "stroke": "m",
        "bmep": "Pa",
        "piston_speed": "m/s",
        "fuel_flow": "kg/s",
        "fuel_per_cycle": "kg",
        "mixture_gas_constant": "J/(kg K)",
        "lhv": "J/kg",
        "heat_rejected": "W",
        "exhaust_water": "kg/s",
        "compression_temperature": "K",
    }
    ctx.formula = (
        "stoichiometric air 2.387 volumes, 34.3 kg/kg; share of hydrogen x = 1 / (1 + 2.387 lambda); bmep = eta ve p / (R "
        "T) x LHV (port), without the volume taken by the hydrogen (direct); P = bmep Vd n / 2"
    )
    ctx.formatted = sentence(
        [
            f"four-stroke hydrogen engine, {fmt_sig(vd * 1e6, 4)} cm3 in {z} cylinder(s), bore {fmt_sig(b * 1e3, 4)} mm and "
            f"stroke {fmt_sig(s * 1e3, 4)} mm",
            f"{fmt_sig(pw / 1e3, 4)} kW and {fmt_sig(out['torque'], 4)} N m at {fmt_sig(n * 60, 5)} rpm, mean pressure "
            f"{fmt_sig(bmep / 1e5, 4)} bar",
            f"{fmt_sig(fuel * 3.6e6, 4)} g/h of hydrogen, {fmt_sig(lam * _AFR, 4)} kg of air for each kg",
        ]
    )
    if lam < 2:
        ctx.warn(
            "lambda below 2: nitrogen oxides rise fast (peak near 1.3), and so do backfire and pre-ignition."
        )
    if lam > 3.3:
        ctx.warn(
            "lambda above 3.3: ultra-lean, slow flame; two spark plugs or a pre-chamber are needed."
        )
    if end > 0.9 * _AUTOIGNITION:
        ctx.warn(
            f"End of compression about {fmt_sig(end, 4)} K, near the 853 K at which hydrogen lights by itself: lower "
            "the compression ratio."
        )
    if p.get("brake_efficiency") is None:
        ctx.warn(
            "brake_efficiency = 0.28 assumed for a small engine: a measured value decides power and consumption."
        )
    ctx.warn(
        "Cold spark plugs without platinum, no wasted spark, hydrogen injected after the inlet valve opens, ventilated "
        "crankcase with a relief valve, flame arrester and automatic shut-off valve on the line."
    )
    return out


@op("hydrogen_injector", ("fuel_per_cycle", "n", "p", "p_back", "temperature", "window_deg", "Cd"))
def _injector(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, n = need(p, "fuel_per_cycle", "mass"), need(p, "n", "angular_velocity") / (2 * math.pi)
    p0, pb = need(p, "p", "pressure"), number(p, "p_back", "pressure", _ATM)
    deg = number(p, "window_deg", None, 120.0)
    if deg > 720:
        raise _bad("params.window_deg: degrees of the crank in which the injector is open.")
    if pb >= p0:
        raise _bad("p, before the injector, must be above p_back (absolute pressures).")
    t = deg / 360 / n
    flux, choked = _nozzle(p0, pb, _kelvin(p, "temperature", 25.0))
    area = m / t / (share(p, "Cd", 0.8) * flux)
    out = {
        "open_time": t,
        "flow": m / t,
        "area": area,
        "diameter": math.sqrt(4 * area / math.pi),
        "choked": choked,
    }
    ctx.units = {"open_time": "s", "flow": "kg/s", "area": "m2", "diameter": "m"}
    ctx.formula = "m = Cd A G t, G of the isentropic nozzle (choked when p_back / p < 0.527)"
    ctx.formatted = (
        f"Injector open {fmt_sig(t * 1e3, 4)} ms, {fmt_sig(m / t * 1e3, 4)} g/s, passage of {fmt_sig(area * 1e6, 4)} mm2 "
        f"(hole of {fmt_sig(out['diameter'] * 1e3, 4)} mm)."
    )
    if not choked:
        ctx.warn(
            "The flow is not choked: it changes with the pressure of the manifold. Raise p to about twice p_back."
        )
    return out


def _nozzle(p0: float, pb: float, t: float) -> tuple[float, bool]:
    """Mass flow for a square metre of an isentropic nozzle, and whether it is choked."""
    g, r = _GAMMA, _R / _M
    crit = (2 / (g + 1)) ** (g / (g - 1))
    q = max(pb / p0, crit)
    mach2 = 2 / (g - 1) * (q ** (-(g - 1) / g) - 1)
    return p0 * math.sqrt(g / (r * t) * mach2) * q ** ((g + 1) / (2 * g)), pb / p0 <= crit


@op(
    "hydrogen_leak",
    ("p", "p_out", "d", "Cd", "temperature", "rate", "volume", "limit", "air_flow"),
)
def _leak(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    t = _kelvin(p, "temperature", 20.0)
    limit = number(p, "limit", None, 0.01)
    if limit > 0.04:
        raise _bad(
            "params.limit: share of hydrogen allowed in the air, at most 0.04 where it can burn; 0.01 is a quarter of it."
        )
    if (p.get("rate") is None) == (p.get("d") is None):
        raise _bad("Give d, the hole, with p; or rate, the hydrogen that escapes.")
    if p.get("rate") is not None:
        m = need(p, "rate", "mass_flow_rate")
    else:
        p0, pb = need(p, "p", "pressure"), number(p, "p_out", "pressure", _ATM)
        if pb >= p0:
            raise _bad("p, inside, must be above p_out (absolute pressures).")
        m = share(p, "Cd", 0.8) * math.pi / 4 * need(p, "d", "length") ** 2 * _nozzle(p0, pb, t)[0]
    q = m / (_ATM * _M / (_R * t))
    fresh = q * (1 - limit) / limit
    out: dict[str, Any] = {"leak_rate": m, "leak_flow": q, "air_flow_needed": fresh}
    parts = [
        f"{fmt_sig(m * 3.6e6, 4)} g/h of hydrogen escape ({fmt_sig(q * 6e4, 4)} L/min)",
        f"{fmt_sig(fresh * 3600, 4)} m3/h of fresh air keep it below {fmt_sig(100 * limit, 3)} %",
    ]
    if p.get("volume") is not None:
        v = need(p, "volume", "volume")
        out |= {
            "time_to_limit": -v / q * math.log(1 - limit),
            "time_to_flammable": -v / q * math.log(0.96),
            "air_changes": fresh * 3600 / v,
        }
        parts.append(
            f"closed room: {fmt_sig(out['time_to_flammable'] / 60, 4)} min to the 4 % at which it burns; "
            f"{fmt_sig(out['air_changes'], 4)} air changes an hour are needed"
        )
    if p.get("air_flow") is not None:
        have = need(p, "air_flow", "flow_rate")
        out["concentration"] = q / (q + have)
        parts.append(f"with the air given, {fmt_sig(100 * out['concentration'], 4)} % of hydrogen")
        if out["concentration"] > limit:
            ctx.warn("Not enough air: the limit is passed.")
    ctx.units = {
        "leak_rate": "kg/s",
        "leak_flow": "m3/s",
        "air_flow_needed": "m3/s",
        "time_to_limit": "s",
        "time_to_flammable": "s",
        "air_changes": "1/h",
    }
    ctx.formula = (
        "isentropic nozzle, choked when p_out / p < 0.527; Q_air = Q_H2 (1 - c) / c; well mixed air"
    )
    ctx.formatted = sentence(parts)
    ctx.warn(
        "Hydrogen gathers under the ceiling, where the share is far above the mean: open the top of the room, put the "
        "detector there, and keep tank and compressor outdoors. The rules for the site come from a qualified designer."
    )
    return out


@op(
    "generator_set",
    ("power", "power_factor", "V", "f", "poles", "phases", "efficiency", "starting_power", "ratio"),
)
def _genset(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pw, pf = need(p, "power", "power"), share(p, "power_factor", 0.8)
    v, f = number(p, "V", "voltage", 230.0), number(p, "f", "frequency", 50.0)
    poles = integer({"poles": p.get("poles", 2)}, "poles", 2)
    if poles % 2:
        raise _bad("params.poles is an even number: 2 or 4.")
    phases = integer({"phases": p.get("phases", 1)}, "phases")
    if phases not in (1, 3):
        raise _bad("params.phases is 1 or 3.")
    eta = share(p, "efficiency", 0.85)
    ratio = number(p, "ratio", None, 1.0)
    peak = max(pw, _opt(p, "starting_power", "power", pw))
    rev = 2 * f / poles
    s = pw / pf
    shaft = pw / eta
    out: dict[str, Any] = {
        "speed": 2 * math.pi * rev,
        "rpm": rev * 60,
        "engine_rpm": rev * 60 / ratio,
        "apparent_power": s,
        "current": s / (v * (math.sqrt(3) if phases == 3 else 1)),
        "shaft_power": shaft,
        "shaft_torque": shaft / (2 * math.pi * rev),
        "engine_power_needed": peak / eta,
    }
    ctx.units = {
        "speed": "rad/s",
        "rpm": "rpm",
        "engine_rpm": "rpm",
        "apparent_power": "VA",
        "current": "A",
        "shaft_power": "W",
        "shaft_torque": "N*m",
        "engine_power_needed": "W",
    }
    ctx.formula = "n = 120 f / poles; S = P / cos(phi); I = S / V (sqrt(3) V in three phases); shaft = P / eta"
    ctx.formatted = (
        f"Alternator with {poles} poles at {fmt_sig(rev * 60, 5)} rpm for {fmt_sig(f, 4)} Hz: "
        f"{fmt_sig(s / 1e3, 4)} kVA, {fmt_sig(out['current'], 4)} A at {fmt_sig(v, 4)} V; the engine gives "
        f"{fmt_sig(shaft / 1e3, 4)} kW steady, {fmt_sig(peak / eta / 1e3, 4)} kW at the peak"
        + (f", at {fmt_sig(out['engine_rpm'], 5)} rpm." if ratio != 1 else ".")
    )
    ctx.warn(
        "A house needs an alternator with a voltage regulator, not a dynamo (direct current). Never join it to the grid "
        "without a change-over switch that cuts the grid off: it kills those who work on the line."
    )
    return out


@op(
    "hydrogen_chain",
    (
        "energy_out",
        "energy_in",
        "electrolyzer_kwh_per_kg",
        "compression_kwh_per_kg",
        "engine_efficiency",
        "generator_efficiency",
        "heat_recovery",
        "losses",
        "battery_efficiency",
    ),
)
def _chain(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if (p.get("energy_out") is None) == (p.get("energy_in") is None):
        raise _bad(
            "Give energy_out, wanted at the sockets, or energy_in, given to the electrolyser.",
            '{"energy_out": [10, "kWh"]}',
        )
    make, press = (
        number(p, "electrolyzer_kwh_per_kg", None, 55.0),
        _opt(p, "compression_kwh_per_kg", None, 0.0),
    )
    if make < _HHV / _KWH:
        raise _bad(
            f"params.electrolyzer_kwh_per_kg cannot be below {_HHV / _KWH:.1f}, the energy of the hydrogen itself."
        )
    engine, gen = share(p, "engine_efficiency", 0.28), share(p, "generator_efficiency", 0.85)
    lost = _opt(p, "losses", None, 0.0)
    rec = _opt(p, "heat_recovery", None, 0.0)
    if lost >= 1 or rec > 1:
        raise _bad("losses and heat_recovery are shares: 0.02 for 2 %.")
    battery = share(p, "battery_efficiency", 0.9)
    lhv = _LHV / _KWH
    per_kg = (1 - lost) * lhv * engine * gen
    trip = per_kg / (make + press)
    if p.get("energy_out") is not None:
        e_out = need(p, "energy_out", "energy")
        e_in = e_out / trip
    else:
        e_in = need(p, "energy_in", "energy")
        e_out = e_in * trip
    m = e_in / _KWH / (make + press)
    out: dict[str, Any] = {
        "round_trip": trip,
        "energy_in": e_in,
        "energy_out": e_out,
        "energy_lost": e_in - e_out,
        "hydrogen_mass": m,
        "hydrogen_volume_normal": m / _NM3,
        "electricity_per_kg": per_kg,
        "useful_heat": m * (1 - lost) * _LHV * (1 - engine) * rec,
        "battery_energy_in": e_out / battery,
        "times_battery": battery / trip,
    }
    ctx.units = {
        "energy_in": "J",
        "energy_out": "J",
        "energy_lost": "J",
        "hydrogen_mass": "kg",
        "hydrogen_volume_normal": "m3 at 0 C and 1 atm",
        "electricity_per_kg": "kWh/kg",
        "useful_heat": "J",
        "battery_energy_in": "J",
    }
    ctx.formula = "round trip = (1 - losses) LHV eta_engine eta_generator / (kWh/kg electrolyser + kWh/kg compressor)"
    ctx.formatted = (
        f"{fmt_sig(e_in / _KWH, 4)} kWh go in and {fmt_sig(e_out / _KWH, 4)} kWh come out at the sockets "
        f"({fmt_sig(100 * trip, 3)} %), through {fmt_sig(m, 4)} kg of hydrogen; a battery would need "
        f"{fmt_sig(e_out / battery / _KWH, 4)} kWh."
    )
    ctx.warn(
        "The set cannot feed its own electrolyser: it gives back only this share. The energy must come from "
        "outside, for example from solar panels: hydrogen is a store, not a source."
    )
    return out


# fuel -> lower heating value J/kg, kg of CO2 for 1 kg
_FUELS: dict[str, tuple[float, float]] = {
    "hydrogen": (_LHV, 0.0),
    "methane": (50.01e6, 2.743),
    "propane": (46.35e6, 2.994),
    "diesel": (42.8e6, 3.16),
    "ethanol": (26.8e6, 1.911),
}
# cp of air in J/(mol K) as a polynomial of T, 273 to 1800 K (Kyle 1984, in the tables of Cengel and Boles)
_CP = (28.11, 0.1967e-2, 0.4802e-5, -1.966e-9)


def _enthalpy(t: float) -> float:
    """Enthalpy of air in J/kg, from 0 K along the polynomial: only differences have a meaning."""
    return math.fsum(c * t ** (i + 1) / (i + 1) for i, c in enumerate(_CP)) / _M_AIR


def _entropy(t: float) -> float:
    """Entropy of air at constant pressure, J/(mol K)."""
    return _CP[0] * math.log(t) + math.fsum(c * t**i / i for i, c in enumerate(_CP) if i)


def _solve(f: Callable[[float], float], value: float) -> float:
    """Temperature at which a rising function has a value."""
    lo, hi = 150.0, 2500.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < value else (lo, mid)
    return (lo + hi) / 2


def _isentropic(t: float, ratio: float) -> float:
    return _solve(_entropy, _entropy(t) + _R * math.log(ratio))


@op(
    "microturbine",
    (
        "power",
        "pressure_ratio",
        "turbine_inlet",
        "compressor_efficiency",
        "turbine_efficiency",
        "recuperator",
        "generator_efficiency",
        "mechanical_efficiency",
        "combustion_efficiency",
        "pressure_loss",
        "heat_loss",
        "fuel",
        "ambient",
        "stack_temperature",
        "time",
        "work_coefficient",
        "flow_coefficient",
        "impeller_diameter",
    ),
)
def _microturbine(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if (p.get("power") is None) == (p.get("impeller_diameter") is None):
        raise _bad(
            "Give power, to size the turbine, or impeller_diameter, the wheel of a turbocharger that you have.",
            '{"impeller_diameter": [60, "mm"], "pressure_ratio": 2, "recuperator": 0, "fuel": "propane"}',
        )
    r = number(p, "pressure_ratio", None, 3.0)
    t1, t4 = _kelvin(p, "ambient", 15.0), _kelvin(p, "turbine_inlet", 900.0)
    if r <= 1:
        raise _bad("params.pressure_ratio is above 1, about 3 for a small turbine.")
    ec, et = share(p, "compressor_efficiency", 0.70), share(p, "turbine_efficiency", 0.70)
    gen, mech = share(p, "generator_efficiency", 0.85), share(p, "mechanical_efficiency", 0.95)
    burn, loss = share(p, "combustion_efficiency", 0.98), _opt(p, "pressure_loss", None, 0.06)
    rec, lost = _opt(p, "recuperator", None, 0.85), _opt(p, "heat_loss", None, 0.25)
    if rec >= 1 or loss >= 1 or lost >= 1:
        raise _bad(
            "recuperator, pressure_loss and heat_loss are shares below 1: 0.85 for 85 %, 0 without a recuperator."
        )
    fuel = choice(p, "fuel", tuple(_FUELS), "hydrogen")
    h1, h4 = _enthalpy(t1), _enthalpy(t4)
    if t4 > 1800:
        raise _bad("params.turbine_inlet: up to 1526 C (1800 K), about 900 C for a small turbine.")
    wc = (_enthalpy(_isentropic(t1, r)) - h1) / ec
    h2 = h1 + wc
    expand = r * (1 - loss)
    if expand <= 1:
        raise _bad("The pressure losses leave nothing to the turbine: raise pressure_ratio.")
    wt = et * (h4 - _enthalpy(_isentropic(t4, 1 / expand)))
    h5 = h4 - wt
    back = rec * max(h5 - h2, 0.0)
    h3, h6 = h2 + back, h5 - back
    net = wt * mech - wc
    if net <= 0:
        raise _bad(
            f"The turbine gives {wt * mech / 1e3:.0f} kJ for each kg of air and its compressor takes {wc / 1e3:.0f}: it does "
            "not even keep itself turning. Better efficiencies or a higher turbine_inlet are needed."
        )
    heat = (h4 - h3) / burn / (1 - lost)
    psi, phi = number(p, "work_coefficient", None, 0.7), number(p, "flow_coefficient", None, 0.06)
    tip = math.sqrt(wc / psi)
    per_area = _ATM * _M_AIR / (_R * t1) * tip * phi  # air in kg/s for D^2 = 1 m2
    if p.get("power") is not None:
        pw = need(p, "power", "power")
        air = pw / (gen * net)
        d = math.sqrt(air / per_area)
    else:
        d = need(p, "impeller_diameter", "length")
        air = per_area * d * d
        pw = air * net * gen
    eta = net * gen / heat
    t2, t3, t5, t6 = (_solve(_enthalpy, h) for h in (h2, h3, h5, h6))
    stack = _kelvin(p, "stack_temperature", 70.0)
    water = air * max(h6 - _enthalpy(stack), 0.0)
    q = air * heat
    out: dict[str, Any] = {
        "power": pw,
        "electric_efficiency": eta,
        "fuel_power": q,
        "fuel_flow": q / _FUELS[fuel][0],
        "air_flow": air,
        "compressor_power": air * wc,
        "turbine_power": air * wt,
        "back_work": wc / (wt * mech),
        "T_compressor_out": t2,
        "T_combustor_in": t3,
        "T_turbine_out": t5,
        "T_exhaust": t6,
        "heat_recovered": water,
        "total_efficiency": eta + water / q,
        "tip_speed": tip,
        "impeller_diameter": d,
        "rpm": tip / (math.pi * d) * 60,
        "fuels": [
            {"fuel": k, "kg_per_h": q / h * 3600, "co2_kg_per_h": q / h * 3600 * c}
            for k, (h, c) in _FUELS.items()
        ],
    }
    ctx.units = {
        "power": "W",
        "fuel_power": "W",
        "fuel_flow": "kg/s",
        "air_flow": "kg/s",
        "compressor_power": "W",
        "turbine_power": "W",
        "T_compressor_out": "K",
        "T_combustor_in": "K",
        "T_turbine_out": "K",
        "T_exhaust": "K",
        "heat_recovered": "W",
        "tip_speed": "m/s",
        "impeller_diameter": "m",
        "rpm": "rpm",
    }
    parts = [
        f"{fmt_sig(pw, 4)} W electric with an efficiency of {fmt_sig(100 * eta, 3)} %: {fmt_sig(q / 1e3, 4)} kW of fuel, "
        f"{fmt_sig(out['fuel_flow'] * 3.6e6, 4)} g/h of {fuel}",
        f"air {fmt_sig(air * 1e3, 4)} g/s; the compressor takes {fmt_sig(100 * out['back_work'], 3)} % of the turbine work",
        f"{fmt_sig(water / 1e3, 4)} kW of hot water, {fmt_sig(100 * out['total_efficiency'], 3)} % in all",
        f"impeller of about {fmt_sig(d * 1e3, 3)} mm at {fmt_sig(out['rpm'], 3)} rpm, tip speed {fmt_sig(tip, 3)} m/s",
    ]
    if p.get("time") is not None:
        out["fuel_mass"] = out["fuel_flow"] * need(p, "time", "time")
        ctx.units["fuel_mass"] = "kg"
        parts.append(f"{fmt_sig(out['fuel_mass'], 4)} kg of fuel in all")
    ctx.formula = (
        "Brayton cycle with a recuperator, air with cp(T): w_c = dh_s / eta_c, w_t = eta_t dh_s, h3 = h2 + e (h5 - h2); "
        "efficiency = (w_t eta_m - w_c) eta_g eta_b (1 - heat_loss) / (h4 - h3); U^2 = w_c / psi, D^2 = m / (rho U phi)"
    )
    ctx.formatted = sentence(parts)
    if t5 > 1023.15 and rec > 0:
        ctx.warn(
            f"Gas at {fmt_sig(t5 - 273.15, 4)} C enters the recuperator: common stainless steel stops near 750 C."
        )
    if t4 > 1223.15:
        ctx.warn(
            "Above about 950 C a small turbine wheel without cooling needs special alloys or ceramic."
        )
    if d < 0.03:
        ctx.warn(
            "Impeller below 30 mm: clearances of a tenth of a millimetre and heat passing to the compressor lower the "
            "efficiencies a lot. Values of 0.70 are then optimistic: use measured ones."
        )
    ctx.warn(
        "The cycle is optimistic: for a turbine of 2.7 kW measured at 12.3 % it gives 16 %, because heat also leaves the "
        "turbine wheel. Below 1 kW no complete measurement was found."
    )
    ctx.warn(
        "One burner does not take every fuel: hydrogen burns much faster than methane and can flash back. Nozzles, "
        "control and flame detector are made for each fuel. The rotor stores energy and can burst: it needs a "
        "containment ring."
    )
    return out
