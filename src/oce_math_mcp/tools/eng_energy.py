"""eng_calc: vehicles, batteries and renewable energy, level 22 (D131).

Inputs are SI numbers or [value, "unit"] (for example [100, "km/h"], [60, "kWh"]); results are SI.
Sources: T. D. Gillespie, Fundamentals of Vehicle Dynamics (1992), ch. 4: road load = aerodynamic
drag 1/2 rho Cd A v^2 + rolling resistance Crr m g cos(theta) + grade m g sin(theta) + inertia;
D. Linden, T. Reddy, Handbook of Batteries, 4th ed. (2011): series-parallel packs, C-rate, internal
resistance, Peukert's law; J. A. Duffie, W. A. Beckman, Solar Engineering of Thermal Processes,
4th ed. (2013), ch. 1-2: declination (Cooper), hour angle, solar altitude and azimuth, NOCT cell
temperature, temperature coefficient of power; T. Burton et al., Wind Energy Handbook, 2nd ed.
(2011): P = 1/2 rho A Cp v^3, Betz limit 16/27, tip speed ratio, Weibull mean power density
1/2 rho c^3 Gamma(1 + 3/k); permanent-magnet DC motor line T = T_stall (1 - w / w0) and the
inertia-matching gear ratio sqrt(J_load / J_motor); energy of a flywheel, pumped hydro, a capacitor
bank and isothermal compressed air.
"""

from __future__ import annotations

import math
from typing import Any

from scipy.optimize import brentq

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import celsius, choice, fmt_sig, integer, need, only, op, qty, units_for

G0 = 9.80665  # m/s^2, standard gravity (CGPM 1901)


def _bad(msg: str, example: str | None = None) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _opt(
    p: dict[str, Any], key: str, kind: str | None, default: float, *, positive: bool = True
) -> float:
    if p.get(key) is None:
        return default
    v = qty(p, key, kind, positive=positive)
    assert v is not None
    return v


def _frac(p: dict[str, Any], key: str, default: float) -> float:
    v = _opt(p, key, None, default)
    if not 0 < v <= 1:
        raise _bad(f"params.{key} must be in (0, 1].")
    return v


def _grade(p: dict[str, Any]) -> float:
    v = _opt(p, "grade", None, 0.0, positive=False)
    if abs(v) > 1:  # D142: 6 was a slope of 600 %
        raise _bad(
            f'params.grade is rise over run: write {v / 100:g} or [{v:g}, "%"].',
            f'{{"grade": [{v:g}, "%"]}}',
        )
    return v


def _road(
    m: float, cd_a: float, crr: float, grade: float, rho: float, v: float, a: float
) -> dict[str, float]:
    th = math.atan(grade)
    aero = 0.5 * rho * cd_a * v * v
    roll = crr * m * G0 * math.cos(th)
    climb = m * G0 * math.sin(th)
    inert = m * a
    f = aero + roll + climb + inert
    return {
        "aero": aero,
        "rolling": roll,
        "grade": climb,
        "inertia": inert,
        "total": f,
        "power": f * v,
    }


_VEH = {"mass", "cd", "frontal_area", "crr", "grade", "air_density", "speed", "acceleration",
        "power", "efficiency", "rotational_mass_factor"}  # fmt: skip


@op("road_load", tuple(sorted(_VEH)))
def _road_load(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m = need(p, "mass", "mass")
    cd, area = need(p, "cd", None), need(p, "frontal_area", "area")
    crr = _opt(p, "crr", None, 0.01, positive=False)
    grade = _grade(p)
    rho = _opt(p, "air_density", "density", 1.225)
    eta = _frac(p, "efficiency", 1.0)
    rot = _opt(p, "rotational_mass_factor", None, 1.0)
    if rot < 1:
        raise _bad("params.rotational_mass_factor must be >= 1.")
    out: dict[str, Any] = {}
    if p.get("speed") is not None:
        v = need(p, "speed", "velocity", positive=False)
        a = _opt(p, "acceleration", "acceleration", 0.0, positive=False)
        r = _road(m, cd * area, crr, grade, rho, v, 0.0)
        r["inertia"] = rot * m * a
        r["total"] += r["inertia"]
        r["power"] = r["total"] * v
        out |= {f"force_{k}": val for k, val in r.items() if k != "power"} | {
            "power_wheels": r["power"],
            "power_source": r["power"] / eta if r["power"] > 0 else r["power"] * eta,
        }
    if p.get("power") is not None:
        pw = need(p, "power", "power") * eta

        def gap(v: float) -> float:
            return _road(m, cd * area, crr, grade, rho, v, 0.0)["power"] - pw

        hi = 1.0
        while gap(hi) < 0:
            hi *= 2
        out["top_speed"] = float(brentq(gap, 0.0, hi, xtol=1e-12))  # pyright: ignore[reportArgumentType]
    if not out:
        raise _bad("Give params.speed (forces and power) or params.power (top speed), or both.")
    ctx.formula = (
        "F = 1/2 rho Cd A v^2 + Crr m g cos(atan grade) + m g sin(atan grade) + k_rot m a; P = F v; "
        "source power P / efficiency; top speed: F(v) v = P efficiency with a = 0"
    )
    table = {k: "N" for k in out if k.startswith("force")}
    ctx.units = units_for(
        out, table | {"power_wheels": "W", "power_source": "W", "top_speed": "m/s"}
    )
    ctx.formatted = "; ".join(f"{k} = {fmt_sig(v, 6)}" for k, v in out.items()) + "."
    return out


@op("ev_range", ("battery_energy", "usable_fraction", "mass", "cd", "frontal_area", "crr", "speed", "grade",
                 "air_density", "drivetrain_efficiency", "auxiliary_power", "consumption"))  # fmt: skip
def _ev_range(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    e = need(p, "battery_energy", "energy") * _frac(p, "usable_fraction", 1.0)
    if p.get("consumption") is not None:
        cons = need(p, "consumption", None)  # J/m (1 Wh/km = 3.6 J/m)
        ctx.formula = "range = usable energy / consumption"
        v = None
    else:
        m, cd, area = need(p, "mass", "mass"), need(p, "cd", None), need(p, "frontal_area", "area")
        v = need(p, "speed", "velocity")
        r = _road(m, cd * area, _opt(p, "crr", None, 0.01, positive=False), _grade(p),
                  _opt(p, "air_density", "density", 1.225), v, 0.0)  # fmt: skip
        eta = _frac(p, "drivetrain_efficiency", 0.9)
        aux = _opt(p, "auxiliary_power", "power", 0.0, positive=False)
        if r["total"] <= 0 and aux <= 0:
            raise _bad("No energy is used at this speed and grade: the range is not limited.")
        cons = max(r["total"], 0.0) / eta + aux / v
        ctx.formula = "consumption = F_road / efficiency + P_aux / v (J/m); range = usable energy / consumption; time = range / v"
    rng = e / cons
    out: dict[str, Any] = {
        "range": rng,
        "consumption": cons,
        "consumption_wh_per_km": cons / 3.6,
        "usable_energy": e,
    }
    if v:
        out["driving_time"] = rng / v
    table = {
        "range": "m",
        "consumption": "J/m",
        "consumption_wh_per_km": "Wh/km",
        "usable_energy": "J",
        "driving_time": "s",
    }
    ctx.units = units_for(out, table)
    ctx.formatted = f"Range {fmt_sig(rng / 1000, 6)} km."
    return out


@op("battery_pack", ("cell_voltage", "cell_capacity", "series", "parallel", "cell_mass", "cell_resistance",
                     "c_rate", "current", "peukert", "rated_hours"))  # fmt: skip
def _battery(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    vc = need(p, "cell_voltage", "voltage")
    q_ah = need(p, "cell_capacity", None)  # Ah
    s, par = integer(p, "series"), integer(p, "parallel")
    v = vc * s
    cap = q_ah * par
    e = v * cap * 3600
    out: dict[str, Any] = {"pack_voltage": v, "pack_capacity_ah": cap, "pack_energy": e}
    out |= {"pack_energy_kwh": e / 3.6e6, "cells": s * par}
    if p.get("cell_mass") is not None:
        mass = need(p, "cell_mass", "mass") * s * par
        out |= {"cells_mass": mass, "specific_energy_wh_per_kg": e / 3600 / mass}
    if p.get("c_rate") is not None and p.get("current") is not None:
        raise _bad("Give c_rate or current, not both.")
    i = None
    if p.get("c_rate") is not None:
        i = need(p, "c_rate", None) * cap
    elif p.get("current") is not None:
        i = need(p, "current", "current")
    if i is not None:
        out |= {"current": i, "c_rate": i / cap, "ideal_time": cap / i * 3600}
        if p.get("cell_resistance") is not None:
            rp = need(p, "cell_resistance", "electrical_resistance") * s / par
            vl = v - i * rp
            out |= {
                "pack_resistance": rp,
                "voltage_under_load": vl,
                "loss_power": i * i * rp,
                "output_power": vl * i,
            }
        if p.get("peukert") is not None:
            k = need(p, "peukert", None)
            h = _opt(p, "rated_hours", None, 20.0)
            # Peukert: t = H (C / (I H))^k, C rated at H hours
            out["peukert_time"] = h * (cap / (i * h)) ** k * 3600
    ctx.formula = (
        "V = n_s V_cell, Q = n_p Q_cell, E = V Q; C-rate = I / Q; R_pack = n_s R_cell / n_p; V_load = V - I R; "
        "loss I^2 R; Peukert t = H (C / (I H))^k"
    )
    ctx.units = units_for(out, {"pack_voltage": "V", "pack_capacity_ah": "A*h", "pack_energy": "J", "pack_energy_kwh": "kW*h",
                                "cells_mass": "kg", "specific_energy_wh_per_kg": "Wh/kg", "current": "A", "c_rate": "1/h",
                                "ideal_time": "s", "pack_resistance": "ohm", "voltage_under_load": "V", "loss_power": "W",
                                "output_power": "W", "peukert_time": "s"})  # fmt: skip
    ctx.formatted = f"{s}S{par}P: {fmt_sig(v, 6)} V, {fmt_sig(e / 3.6e6, 6)} kWh."
    return out


_PV_MODES = {
    "sun_position": {"latitude", "day_of_year", "solar_time"},
    "module": {"p_stc", "gamma", "noct", "irradiance", "ambient", "area"},
    "daily_energy": {"p_stc", "peak_sun_hours", "performance_ratio"},
}


@op("solar_pv", set().union(*_PV_MODES.values()) | {"mode"})
def _solar(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mode = choice(p, "mode", tuple(_PV_MODES))
    only(p, mode, _PV_MODES[mode])
    if mode == "sun_position":
        lat = math.radians(need(p, "latitude", None, positive=False))
        n = integer(p, "day_of_year")
        if n > 366:
            raise _bad("params.day_of_year: 1 to 366.")
        st = need(p, "solar_time", None, positive=False)
        dec = math.radians(23.45) * math.sin(2 * math.pi * (284 + n) / 365)
        w = math.radians(15 * (st - 12))
        sin_alt = math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(w)
        alt = math.asin(max(-1.0, min(1.0, sin_alt)))
        az = math.degrees(
            math.atan2(
                math.cos(dec) * math.sin(w),
                math.cos(dec) * math.cos(w) * math.sin(lat) - math.sin(dec) * math.cos(lat),
            )
        )
        ws = math.acos(max(-1.0, min(1.0, -math.tan(lat) * math.tan(dec))))
        out: dict[str, Any] = {
            "declination_deg": math.degrees(dec),
            "hour_angle_deg": math.degrees(w),
            "altitude_deg": math.degrees(alt),
            "zenith_deg": 90 - math.degrees(alt),
            "azimuth_deg": az,
            "day_length_h": 2 * math.degrees(ws) / 15,
            "sunrise_solar_time": 12 - math.degrees(ws) / 15,
        }
        ctx.formula = (
            "Cooper: delta = 23.45 sin(360 (284 + n) / 365); w = 15 (t - 12); sin(alt) = sin(phi) sin(delta) + "
            "cos(phi) cos(delta) cos(w); azimuth from south, negative in the morning (Duffie-Beckman); day length "
            "2 acos(-tan(phi) tan(delta)) / 15"
        )
        ctx.formatted = (
            f"Altitude {fmt_sig(out['altitude_deg'], 6)} deg, azimuth {fmt_sig(az, 6)} deg."
        )
        return out
    if mode == "module":
        pst = need(p, "p_stc", "power")
        gam = _opt(p, "gamma", None, -0.004, positive=False)  # 1/K
        noct = celsius(p, "noct", 45.0)
        g = need(p, "irradiance", "irradiance", positive=False)
        ta = celsius(p, "ambient", 25.0)
        tc = ta + (noct - 20) / 800 * g
        pw = pst * g / 1000 * (1 + gam * (tc - 25))
        out = {"cell_temperature_c": tc, "power": max(pw, 0.0)}
        if p.get("area") is not None and g > 0:
            out["efficiency"] = out["power"] / (g * need(p, "area", "area"))
        ctx.formula = (
            "T_cell = T_amb + (NOCT - 20) G / 800; P = P_STC (G / 1000) (1 + gamma (T_cell - 25))"
        )
        ctx.formatted = f"{fmt_sig(out['power'], 6)} W at {fmt_sig(tc, 4)} C."
        return out
    pst = need(p, "p_stc", "power")
    psh = need(p, "peak_sun_hours", None)
    pr = _frac(p, "performance_ratio", 0.8)
    e = pst * psh * pr * 3600
    out = {"energy": e, "energy_kwh": e / 3.6e6, "annual_energy_kwh": e / 3.6e6 * 365}
    ctx.formula = "E = P_STC x peak sun hours x performance ratio"
    ctx.formatted = f"{fmt_sig(e / 3.6e6, 6)} kWh per day."
    return out


@op(
    "wind_turbine",
    (
        "diameter",
        "wind_speed",
        "cp",
        "air_density",
        "rpm",
        "weibull_k",
        "weibull_c",
        "altitude",
        "temperature",
    ),
)
def _wind(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d = need(p, "diameter", "length")
    area = math.pi * d * d / 4
    if p.get("air_density") is not None:
        rho = need(p, "air_density", "density")
    elif p.get("altitude") is not None:
        h = need(p, "altitude", "length", positive=False)
        t0 = celsius(p, "temperature", 15.0) + 273.15
        # ISA troposphere: lapse 0.0065 K/m from the temperature at the site level
        tsea = t0 + 0.0065 * h
        pr = 101325 * (1 - 0.0065 * h / tsea) ** 5.25588
        rho = pr / (287.05 * t0)
    else:
        rho = 1.225
    cp = _opt(p, "cp", None, 16 / 27)
    if cp > 16 / 27 + 1e-12:
        raise _bad(f"params.cp cannot exceed the Betz limit 16/27 = {16 / 27:.6f}.")
    out: dict[str, Any] = {"swept_area": area, "air_density": rho, "betz_limit": 16 / 27}
    if p.get("wind_speed") is not None:
        v = need(p, "wind_speed", "velocity")
        pw = 0.5 * rho * area * v**3
        out |= {"wind_power": pw, "power": cp * pw, "power_density": 0.5 * rho * v**3}
        if p.get("rpm") is not None:
            w = need(p, "rpm", None) * 2 * math.pi / 60
            out |= {"tip_speed_ratio": w * d / 2 / v, "torque": cp * pw / w}
    if p.get("weibull_k") is not None:
        k, c = need(p, "weibull_k", None), need(p, "weibull_c", "velocity")
        mean_v = c * math.gamma(1 + 1 / k)
        dens = 0.5 * rho * c**3 * math.gamma(1 + 3 / k)
        out |= {"mean_wind_speed": mean_v, "mean_power_density": dens, "mean_power": cp * dens * area,
                "annual_energy_kwh": cp * dens * area * 8766 / 1000}  # fmt: skip
    ctx.formula = (
        "P = Cp 1/2 rho A v^3, Cp <= 16/27; lambda = w R / v; Weibull mean power density 1/2 rho c^3 Gamma(1 + 3/k); "
        "air density from the ISA lapse rate when an altitude is given"
    )
    ctx.formatted = "; ".join(f"{k} = {fmt_sig(v, 6)}" for k, v in out.items()) + "."
    return out


@op(
    "gear_motor",
    (
        "stall_torque",
        "no_load_speed",
        "ratio",
        "efficiency",
        "load_torque",
        "motor_inertia",
        "load_inertia",
    ),
)
def _gear_motor(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if p.get("motor_inertia") is not None or p.get("load_inertia") is not None:
        jm, jl = need(p, "motor_inertia", "mass_moment"), need(p, "load_inertia", "mass_moment")
        out["inertia_matched_ratio"] = math.sqrt(jl / jm)
    if p.get("stall_torque") is not None:
        ts, w0 = need(p, "stall_torque", "torque"), need(p, "no_load_speed", "angular_velocity")
        n = _opt(p, "ratio", None, 1.0)
        eta = _frac(p, "efficiency", 1.0)
        out |= {"max_power_motor": ts * w0 / 4, "speed_at_max_power": w0 / 2}
        if p.get("load_torque") is not None:
            tl = need(p, "load_torque", "torque", positive=False)
            tm = tl / (n * eta)  # motor torque needed
            if tm >= ts:
                raise _bad("The load needs more than the stall torque: the motor stalls.")
            wm = w0 * (1 - tm / ts)
            out |= {"motor_torque": tm, "motor_speed": wm, "output_speed": wm / n, "output_power": tl * wm / n,
                    "input_power_mech": tm * wm, "ratio_for_max_power": 2 * tl / (eta * ts) if tl > 0 else None}  # fmt: skip
    if not out:
        raise _bad(
            "Give stall_torque and no_load_speed (operating point), or motor_inertia and load_inertia."
        )
    ctx.formula = (
        "DC motor line T = T_s (1 - w / w0); max power T_s w0 / 4 at w0 / 2; load through ratio n and efficiency: "
        "T_m = T_L / (n eta), output w_m / n; best ratio for power: T_m = T_s / 2; inertia match n = sqrt(J_L / J_m)"
    )
    ctx.formatted = (
        "; ".join(f"{k} = {fmt_sig(v, 6)}" for k, v in out.items() if isinstance(v, float)) + "."
    )
    return out


_ES_KINDS = {
    "flywheel": {"inertia", "speed_max", "speed_min", "mass", "radius", "shape"},
    "pumped_hydro": {"volume", "head", "efficiency", "density"},
    "capacitor": {"capacitance", "voltage_max", "voltage_min"},
    "compressed_air": {"volume", "pressure", "pressure_min"},
}


@op("energy_storage", set().union(*_ES_KINDS.values()) | {"kind"})
def _storage(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", tuple(_ES_KINDS))
    only(p, kind, _ES_KINDS[kind], "kind")
    if kind == "flywheel":
        if p.get("inertia") is not None:
            j = need(p, "inertia", "mass_moment")
        else:
            m, r = need(p, "mass", "mass"), need(p, "radius", "length")
            shape = choice(p, "shape", ("disc", "ring"), "disc")
            j = (0.5 if shape == "disc" else 1.0) * m * r * r
        w1 = need(p, "speed_max", "angular_velocity")
        w0 = _opt(p, "speed_min", "angular_velocity", 0.0, positive=False)
        if w0 >= w1:
            raise _bad("speed_min must be below speed_max.")
        e = 0.5 * j * (w1 * w1 - w0 * w0)
        out: dict[str, Any] = {"energy": e, "inertia": j, "depth_of_discharge": 1 - (w0 / w1) ** 2}
        ctx.formula = "E = 1/2 J (w_max^2 - w_min^2); disc J = m r^2 / 2, ring m r^2"
    elif kind == "pumped_hydro":
        vol, h = need(p, "volume", "volume"), need(p, "head", "length")
        rho = _opt(p, "density", "density", 1000.0)
        eta = _frac(p, "efficiency", 1.0)
        e = rho * vol * G0 * h * eta
        out = {"energy": e}
        ctx.formula = "E = rho V g h eta"
    elif kind == "capacitor":
        c, v1 = need(p, "capacitance", "capacitance"), need(p, "voltage_max", "voltage")
        v0 = _opt(p, "voltage_min", "voltage", 0.0, positive=False)
        if v0 >= v1:
            raise _bad("voltage_min must be below voltage_max.")
        e = 0.5 * c * (v1 * v1 - v0 * v0)
        out = {"energy": e, "usable_fraction": 1 - (v0 / v1) ** 2}
        ctx.formula = "E = 1/2 C (V_max^2 - V_min^2)"
    else:
        vol, p1 = need(p, "volume", "volume"), need(p, "pressure", "pressure")
        p0 = _opt(p, "pressure_min", "pressure", 101325.0)
        if p0 >= p1:
            raise _bad("pressure_min must be below pressure.")
        e = p1 * vol * math.log(p1 / p0)
        out = {"energy": e}
        ctx.formula = (
            "isothermal expansion to pressure_min: E = p V ln(p / p_min) (upper bound of the work)"
        )
    out["energy_kwh"] = out["energy"] / 3.6e6
    ctx.formatted = f"{fmt_sig(out['energy'], 8)} J ({fmt_sig(out['energy_kwh'], 6)} kWh)."
    return out


@op("charging", ("energy", "power", "efficiency", "price", "soc_start", "soc_end"))
def _charging(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    cap = need(p, "energy", "energy")
    s0, s1 = _opt(p, "soc_start", None, 0.0, positive=False), _opt(p, "soc_end", None, 1.0)
    if not 0 <= s0 < s1 <= 1:
        raise _bad("0 <= soc_start < soc_end <= 1.")
    eta = _frac(p, "efficiency", 0.9)
    stored = cap * (s1 - s0)
    grid = stored / eta
    out: dict[str, Any] = {
        "energy_stored": stored,
        "energy_from_grid": grid,
        "losses": grid - stored,
    }
    if p.get("power") is not None:
        out["time"] = grid / need(p, "power", "power")
    if p.get("price") is not None:
        out["cost"] = grid / 3.6e6 * need(p, "price", None, positive=False)  # price per kWh
    ctx.formula = (
        "stored = E (SoC_end - SoC_start); from the grid stored / efficiency; time = grid energy / power "
        "(constant power); cost per kWh"
    )
    ctx.formatted = f"{fmt_sig(grid / 3.6e6, 6)} kWh from the grid."
    return out
