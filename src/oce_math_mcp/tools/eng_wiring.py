"""eng_calc: cables, protection, drives, sensors and small power electronics (D186).

Data: ampacities of IEC 60364-5-52 (`data/cable_ampacity.json`), thermocouples of NIST SRD 60 (`data/thermocouples.json`),
platinum sensors of IEC 60751. Formulas: temperature factor sqrt((Tc - T)/(Tc - Tref)); transformer with its short-circuit
voltage; braking energy of a drive; harmonics, K factor and resonance; generating sets with a starting motor; rectifier with a
capacitor, simulated; flyback converter; inductor with an air gap and Steinmetz losses; CAN and RS-485 timing; safety distance of
ISO 13855; tuning rules of Ziegler-Nichols, Cohen-Coon, IMC and SIMC on a step response.
"""

from __future__ import annotations

import json
import math
from functools import cache
from importlib import resources
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, need
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt

_MU0 = 4e-7 * math.pi


@cache
def _json(name: str) -> dict[str, Any]:
    return json.loads(
        resources.files("oce_math_mcp").joinpath(f"data/{name}.json").read_text("utf-8")
    )


def _between(rows: list[list[float]], x: float) -> float:
    """Straight line between the rows, the last value beyond them."""
    return float(np.interp(x, [r[0] for r in rows], [r[1] for r in rows]))


# ------------------------------------------------------------------ cables and their protection

_METHODS = ("A1", "A2", "B1", "B2", "C", "D1", "D2", "E")


@op(
    "cable_ampacity",
    (
        "section",
        "current",
        "method",
        "insulation",
        "conductors",
        "ambient",
        "circuits",
        "arrangement",
        "soil_resistivity",
        "breaker",
        "material",
    ),
)
def _ampacity(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    data = _json("cable_ampacity")
    method = choice(p, "method", _METHODS, "B1")
    ins = choice(p, "insulation", ("pvc", "xlpe", "epr"), "pvc").replace("epr", "xlpe")
    loaded = _count(p, "conductors", 3)
    if loaded not in (2, 3):
        raise _bad(
            "params.conductors, those that carry current: 2 (single phase) or 3 (three phase)."
        )
    ground = method in ("D1", "D2")
    ref, top = 20.0 if ground else 30.0, 70.0 if ins == "pvc" else 90.0
    air = celsius(p, "ambient", ref)
    if air > top - 10:
        raise _bad(f"Too hot for this insulation, which stands {top:g} C at the conductor.")
    heat = math.sqrt((top - air) / (top - ref))
    many = _count(p, "circuits", 1)
    kinds = tuple(data["group"])
    group = _between(data["group"][choice(p, "arrangement", kinds, "bunched")], many)
    if many > 9 and choice(p, "arrangement", kinds, "bunched") == "bunched":
        group = min(group, _between(data["group"]["bunched"], many))
    soil = (
        _between(data["soil"][method], number(p, "soil_resistivity", None, 2.5)) if ground else 1.0
    )
    k = heat * group * soil
    metal = choice(p, "material", ("copper", "aluminium"), "copper")
    suffix = "" if metal == "copper" else "_aluminium"
    sizes, amps = data["sizes" + suffix], data["amps" + suffix][f"{ins}_{loaded}"].get(method)
    if amps is None:
        raise _bad(
            "Aluminium in an insulated wall (A1, A2): the table is here only for pvc with 3 conductors. Ask "
            "the maker, or use copper."
        )
    out: dict[str, Any] = {"temperature_factor": heat, "group_factor": group, "soil_factor": soil}
    if p.get("section") is not None:
        size = need(p, "section", None)  # mm2
        if size not in sizes:
            raise _bad(f"params.section in mm2, one of {', '.join(f'{s:g}' for s in sizes)}.")
        i = sizes.index(size)
    else:
        want = (
            need(p, "breaker", "current")
            if p.get("breaker") is not None
            else need(p, "current", "current")
        )
        i = next((j for j, a in enumerate(amps) if a * k >= want), -1)
        if i < 0:
            raise _bad("More than 300 mm2: cables in parallel.")
    real = amps[i] * k
    out |= {"section_mm2": sizes[i], "ampacity_table": amps[i], "ampacity": real}
    text = [
        f"{sizes[i]:g} mm2 of {metal} carries {fmt_sig(real, 4)} A ({amps[i]:g} A in the table, factor {fmt_sig(k, 3)})"
    ]
    if p.get("current") is not None:
        load = need(p, "current", "current")
        out["ok"] = load <= real
        if p.get("breaker") is not None:
            size = need(p, "breaker", "current")
            out["ok"] = load <= size <= real
            text.append(
                f"load {fmt_sig(load, 4)} A, breaker "
                f"{fmt_sig(size, 4)} A: "
                + ("good" if out["ok"] else "NOT good, it must be Ib <= In <= Iz")
            )
        elif not out["ok"]:
            ctx.warn("The load is more than the cable carries.")
    _set(ctx, out, {"section_mm2": "mm2", "ampacity_table ampacity": "A"})
    ctx.formula = (
        "Iz = table (IEC 60364-5-52) x sqrt((Tc - T)/(Tc - Tref)) x group x soil; Ib <= In <= Iz"
    )
    ctx.formatted = sentence(text)
    if metal == "aluminium":
        ctx.warn(
            "Aluminium from 16 mm2: lugs and terminals marked for aluminium, brushed and greased, tightened to "
            "the torque of the maker. On a copper "
            "terminal it loosens and burns."
        )
    ctx.warn(
        "A1 and A2 inside an insulated wall, B1 wires in conduit on a wall, B2 cable in conduit, C cable on a "
        "wall, D1 duct and D2 cable in the ground, E cable "
        "in free air. Check voltage_drop and the disconnection too; the national table and a qualified "
        "electrician rule."
    )
    return out


@op("breaker_selectivity", ("upstream", "downstream", "fault_current"))
def _selective(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = (
        '{"upstream": {"In": 63, "curve": "C"}, "downstream": {"In": 16, "curve": "C", "Icu": 6000}, '
        '"fault_current": 2500}'
    )
    rows = []
    for name in ("upstream", "downstream"):
        raw = p.get(name)
        if not isinstance(raw, dict) or set(raw) - {
            "In",
            "curve",
            "Im",
            "delay",
            "I2t",
            "Icu",
            "Is",
        }:
            raise _bad(
                f"params.{name}: In with curve B, C or D, or Im (magnetic threshold); delay, I2t, Icu, Is "
                f"if known.",
                example,
            )
        rated = need(raw, "In", "current")
        if raw.get("Im") is not None:
            low = high = need(raw, "Im", "current")
        else:
            a, b = {"B": (3, 5), "C": (5, 10), "D": (10, 20)}[
                choice(raw, "curve", ("B", "C", "D"), "C")
            ]
            low, high = a * rated, b * rated
        rows.append((raw, rated, low, high))
    (up, in1, low1, _), (down, in2, _, high2) = rows
    fault = need(p, "fault_current", "current")
    out: dict[str, Any] = {"overload_ratio": in1 / in2, "overload_selective": in1 >= 1.6 * in2}
    text = [
        f"overload: ratio "
        f"{fmt_sig(in1 / in2, 3)}, "
        + ("selective" if out["overload_selective"] else "NOT selective, at least 1.6 is needed")
    ]
    if up.get("Is") is not None:  # published by the maker for this pair
        limit, why = need(up, "Is", "current"), "limit of the maker"
    elif _opt(up, "delay", "time", 0.0) >= 0.1:
        limit, why = math.inf, "the upstream breaker waits"
    else:
        limit, why = low1, "below the magnetic threshold of the upstream breaker"
    if up.get("I2t") is not None and down.get("I2t") is not None:
        good = need(down, "I2t", None) < need(up, "I2t", None)
        out["energy_selective"] = good
        if good:
            limit, why = (
                max(limit, fault),
                "the energy let through does not move the upstream breaker",
            )
    total = fault <= limit
    out |= {
        "selectivity_limit": None if math.isinf(limit) else limit,
        "selectivity": "total"
        if total and out["overload_selective"]
        else "partial"
        if limit > high2
        else "none",
    }
    text.append(
        f"short circuit of {fmt_sig(fault, 4)} A: {out['selectivity']} "
        f"({why}{'' if math.isinf(limit) else f', {fmt_sig(limit, 4)} A'})"
    )
    if down.get("Icu") is not None:
        out["breaking_ok"] = need(down, "Icu", "current") >= fault
        if not out["breaking_ok"]:
            ctx.warn(
                "The downstream breaker cannot open this fault: a larger breaking capacity, or a pair tested by "
                "the maker for back-up."
            )
    out["ok"] = out["selectivity"] == "total" and out.get("breaking_ok") in (None, True)
    _set(ctx, out, {"selectivity_limit": "A"})
    ctx.formula = (
        "overload In1 >= 1.6 In2; short circuit total if Icc is below the lowest magnetic threshold "
        "upstream (B 3, C 5, D 10 In), below Is of the maker, or if the upstream breaker is delayed"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Cautious without the tables of the maker: they often give a higher limit for a precise pair. Both "
        "breakers may open in a partial range."
    )
    return out


@op(
    "transformer_sizing",
    (
        "S",
        "V1",
        "V2",
        "uk",
        "P_cu",
        "P_0",
        "load",
        "cos_phi",
        "phases",
        "growth",
        "inrush",
        "hours",
        "lagging",
    ),
)
def _transformer(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    phases = _count(p, "phases", 3)
    if phases not in (1, 3):
        raise _bad("params.phases is 1 or 3.")
    root = math.sqrt(3) if phases == 3 else 1.0
    out: dict[str, Any] = {}
    if p.get("S") is None:
        want = need(p, "load", "apparent_power") * (1 + _opt(p, "growth", None, 0.2))
        steps = (
            50e3,
            100e3,
            160e3,
            250e3,
            315e3,
            400e3,
            500e3,
            630e3,
            800e3,
            1000e3,
            1250e3,
            1600e3,
            2000e3,
            2500e3,
            3150e3,
        )
        small = (100, 160, 250, 400, 630, 1000, 1600, 2500, 4000, 6300, 10e3, 16e3, 25e3, 40e3)
        size = next((s for s in (*small, *steps) if s >= want - 1e-9), 0.0)
        if not size:
            raise _bad("Above 3150 kVA: several transformers.")
        out["S_chosen"] = size
    else:
        size = need(p, "S", "apparent_power")
    uk = need(p, "uk", None)
    if uk < 1:
        uk *= 100
    if uk > 20:
        raise _bad("params.uk, the short-circuit voltage, is 4 to 6 %.")
    pcu, p0 = need(p, "P_cu", "power"), need(p, "P_0", "power")
    er = 100 * pcu / size
    if er >= uk:
        raise _bad("params.P_cu is too large for this uk.")
    ex = math.sqrt(uk**2 - er**2)
    v2 = need(p, "V2", "voltage")
    load = _opt(p, "load", "apparent_power", size)
    x, cos = load / size, share(p, "cos_phi", 0.9)
    sin = math.sqrt(1 - cos * cos) * (
        1 if choice(p, "lagging", ("yes", "no"), "yes") == "yes" else -1
    )
    a, b = er * cos + ex * sin, ex * cos - er * sin
    drop = x * a + (x * b) ** 2 / 200
    loss = p0 + x * x * pcu
    useful = load * cos
    in2 = size / (root * v2)
    out |= {
        "rated_current": in2,
        "load_share": x,
        "voltage_drop_percent": drop,
        "voltage_at_load": v2 * (1 - drop / 100),
        "losses": loss,
        "efficiency": useful / (useful + loss),
        "best_load_share": math.sqrt(p0 / pcu),
        "short_circuit_current": in2 * 100 / uk,
        "er_percent": er,
        "ex_percent": ex,
        "ok": x <= 1,
    }
    if p.get("V1") is not None:
        in1 = size / (root * need(p, "V1", "voltage"))
        out |= {
            "primary_current": in1,
            "inrush_peak": in1 * math.sqrt(2) * number(p, "inrush", None, 10.0),
        }
    if p.get("hours") is not None:
        out["energy_lost_a_year"] = (p0 * 8760 + x * x * pcu * need(p, "hours", None)) / 1000
    if x > 1:
        ctx.warn("Overloaded: it ages quickly.")
    _set(
        ctx,
        out,
        {
            "S_chosen": "VA",
            "rated_current short_circuit_current primary_current inrush_peak": "A",
            "voltage_drop_percent er_percent ex_percent": "%",
            "voltage_at_load": "V",
            "losses": "W",
            "energy_lost_a_year": "kWh",
        },
    )
    ctx.formula = (
        "er = Pcu/S, ex = sqrt(uk^2 - er^2); dV% = x (er cos + ex sin) + x^2 (ex cos - er sin)^2/200; "
        "losses P0 + x^2 Pcu; Icc = In/uk"
    )
    ctx.formatted = (
        f"{fmt_sig(size / 1e3, 4)} kVA at {fmt_sig(100 * x, 3)} %: {fmt_sig(v2 * (1 - drop / 100), 4)} V under load "
        f"({fmt_sig(drop, 3)} % of drop), efficiency "
        f"{fmt_sig(100 * out['efficiency'], 4)} %, short circuit {fmt_sig(out['short_circuit_current'], 4)} A."
    )
    ctx.warn(
        "Icc without the network behind it: a little cautious. The inrush asks for a D breaker or a delayed fuse "
        "on the primary side."
    )
    return out


@op(
    "pv_dc_side",
    (
        "Isc",
        "strings",
        "fuse_max",
        "V_oc_cold",
        "length",
        "section",
        "V_mp",
        "I_mp",
        "drop_limit",
    ),
)
def _pv_dc(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    isc, n = need(p, "Isc", "current"), _count(p, "strings")
    top = need(p, "fuse_max", "current")
    back = (n - 1) * 1.25 * isc
    needed = back > top
    sizes = (6, 8, 10, 12, 15, 16, 20, 25, 30, 32, 35, 40, 50, 63)
    fuse = next((s for s in sizes if 1.5 * isc < s <= min(2.4 * isc, top) + 1e-9), None)
    out: dict[str, Any] = {
        "reverse_current": back,
        "fuses_needed": needed,
        "fuse": fuse if needed else None,
        "design_current": 1.25 * isc,
        "main_current": 1.25 * isc * n,
    }
    text = [
        f"a fault could push {fmt_sig(back, 3)} A back into a "
        f"string: "
        + (
            f"fuses of {fuse} A gPV on both poles"
            if needed and fuse
            else "no string fuses needed"
            if not needed
            else "no standard fuse fits"
        )
    ]
    if needed and fuse is None:
        ctx.warn(
            "No standard fuse between 1.5 and 2.4 Isc and below the limit of the module: fewer strings in "
            "parallel, or one input for each."
        )
    if p.get("V_oc_cold") is not None:
        volts = need(p, "V_oc_cold", "voltage")
        out["dc_voltage"] = volts
        text.append(
            f"switch and fuses for at least {fmt_sig(volts, 4)} V dc and {fmt_sig(1.25 * isc * n, 3)} A"
        )
        if volts > 1000:
            ctx.warn("Above 1000 V dc: only on plants without access of the public.")
    if p.get("length") is not None:
        length, amps, volts = (
            need(p, "length", "length"),
            need(p, "I_mp", "current"),
            need(p, "V_mp", "voltage"),
        )
        if p.get("section") is not None:
            size = need(p, "section", None)
        else:
            limit = share(p, "drop_limit", 0.01)
            size = next(
                (
                    s
                    for s in (4, 6, 10, 16, 25, 35)
                    if 2 * 0.0215 * length * amps / s <= limit * volts
                ),
                35,
            )
        drop = 2 * 0.0215 * length * amps / size
        out |= {"section_mm2": size, "drop": drop, "drop_share": drop / volts, "loss": drop * amps}
        text.append(f"string cable of {size:g} mm2: {fmt_sig(100 * drop / volts, 3)} % of loss")
    _set(
        ctx,
        out,
        {
            "reverse_current fuse design_current main_current": "A",
            "dc_voltage drop": "V",
            "section_mm2": "mm2",
            "loss": "W",
        },
    )
    ctx.formula = (
        "reverse current = (n - 1) 1.25 Isc against the largest fuse of the module; fuse from 1.5 to 2.4 "
        "Isc (IEC 62548); dV = 2 rho L I/S, copper at 45 C"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Direct current does not go out by itself: dc-rated switch, fuses and connectors of one make; never open "
        "a string under load. Surge protection if the cables are long. A qualified installer."
    )
    return out


# ------------------------------------------------------------------ drives, harmonics, generating sets


@op(
    "inverter_drive",
    (
        "power",
        "voltage",
        "motor_current",
        "overload",
        "altitude",
        "ambient",
        "inertia",
        "n1",
        "n2",
        "stop_time",
        "cycle_time",
        "friction_torque",
        "efficiency",
        "V_chopper",
        "I_chopper",
        "cable_length",
        "cos_phi",
        "motor_efficiency",
    ),
)
def _drive(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    volts = number(p, "voltage", "voltage", 400.0)
    if p.get("motor_current") is not None:
        amps = need(p, "motor_current", "current")
    else:
        amps = need(p, "power", "power") / (
            math.sqrt(3) * volts * share(p, "cos_phi", 0.85) * share(p, "motor_efficiency", 0.9)
        )
    high, hot = _opt(p, "altitude", "length", 0.0), celsius(p, "ambient", 40.0)
    if hot > 60 or high > 4000:
        raise _bad("Above 60 C or 4000 m ask the maker.")
    derate = (1 - max(0.0, high - 1000) / 100 * 0.01) * (1 - max(0.0, hot - 40) * 0.02)
    extra = number(p, "overload", None, 1.5)
    out: dict[str, Any] = {
        "motor_current": amps,
        "derating": derate,
        "drive_current": amps * max(1.0, extra / 1.5) / derate,
    }
    text = [
        (
            f"drive of at least {fmt_sig(out['drive_current'], 4)} A (motor {fmt_sig(amps, 4)} A, derating "
            f"{fmt_sig(derate, 3)})"
        )
    ]
    if p.get("inertia") is not None:
        w1 = need(p, "n1", "angular_velocity")
        w2 = need(p, "n2", "angular_velocity") if p.get("n2") is not None else 0.0
        if w2 >= w1:
            raise _bad("params.n2, the speed at the end of the braking, is below n1.")
        j, stop = need(p, "inertia", "mass_moment"), need(p, "stop_time", "time")
        rub, eta = _opt(p, "friction_torque", "torque", 0.0), share(p, "efficiency", 0.85)
        torque = j * (w1 - w2) / stop - rub
        level = number(p, "V_chopper", "voltage", 1.95 * volts)  # about 780 V on a 400 V network
        out["braking_torque"] = torque
        if torque <= 0:
            text.append("friction stops it alone: no braking resistor")
        else:
            peak = torque * w1 * eta
            energy = torque * (w1 + w2) / 2 * stop * eta
            out |= {
                "braking_peak_power": peak,
                "braking_energy": energy,
                "resistor_max": level**2 / peak,
            }
            text.append(
                f"braking {fmt_sig(energy, 4)} J with a peak of {fmt_sig(peak / 1e3, 4)} kW: resistor of at "
                f"most {fmt_sig(level**2 / peak, 4)} ohm"
            )
            if p.get("I_chopper") is not None:
                out["resistor_min"] = level / need(p, "I_chopper", "current")
                out["ok"] = out["resistor_min"] <= out["resistor_max"]
                if not out["ok"]:
                    ctx.warn(
                        "The brake transistor of this drive is too small: a longer stop, an external brake unit "
                        "or a larger drive."
                    )
            if p.get("cycle_time") is not None:
                cycle = need(p, "cycle_time", "time")
                if cycle < stop:
                    raise _bad("params.cycle_time is not shorter than stop_time.")
                out["resistor_mean_power"] = energy / cycle
                text.append(f"mean power {fmt_sig(energy / cycle, 4)} W")
    if p.get("cable_length") is not None:
        far = need(p, "cable_length", "length")
        out["cable_ok_without_filter"] = far <= 50
        if far > 50:
            ctx.warn(
                "Motor cable longer than 50 m: reflected waves reach twice the voltage of the bus. A choke or a "
                "dV/dt filter; read the limit of the maker."
            )
    _set(
        ctx,
        out,
        {
            "motor_current drive_current": "A",
            "braking_torque": "N*m",
            "braking_peak_power resistor_mean_power": "W",
            "braking_energy": "J",
            "resistor_max resistor_min": "ohm",
        },
    )
    ctx.formula = (
        "derating 1 % each 100 m above 1000 m and 2 % each degree above 40 C; T = J dw/t - friction; P = T "
        "w eff; R <= V^2/P, R >= V/I_chopper"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Overload of 150 % for 60 s is taken as included. Shielded motor cable, earthed at both ends; a residual "
        "current device of type B if one is needed."
    )
    return out


@op(
    "harmonic_currents",
    (
        "current",
        "spectrum",
        "load",
        "phases",
        "e",
        "q",
        "S_short_circuit",
        "Q_capacitor",
        "ampacity",
    ),
)
def _harmonics(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    first = need(p, "current", "current")  # rms of the fundamental
    usual = {
        "led_and_computers": {3: 80, 5: 50, 7: 30, 9: 15, 11: 7},
        "six_pulse_drive": {5: 40, 7: 16, 11: 8, 13: 6, 17: 4, 19: 3},
        "six_pulse_with_choke": {5: 30, 7: 11, 11: 7, 13: 5, 17: 3, 19: 2.5},
    }
    raw = p.get("spectrum")
    if raw is None:
        parts = usual[choice(p, "load", tuple(usual))]
        ctx.warn("Usual spectrum of this kind of load: a measured one is better.")
    else:
        if not isinstance(raw, dict) or not raw:
            raise _bad('params.spectrum: percent of the fundamental, {"3": 60, "5": 40, "7": 20}.')
        parts = {}
        for h, v in raw.items():
            if not str(h).isdigit() or int(h) < 2:
                raise _bad("params.spectrum: the orders are whole numbers from 2.")
            parts[int(h)] = need({"v": v}, "v", None, positive=False)
        if min(parts.values()) < 0:
            raise _bad("params.spectrum: percent values, 0 or more.")
    amps = {h: first * v / 100 for h, v in parts.items()}
    square = math.fsum(a * a for a in amps.values())
    rms = math.sqrt(first**2 + square)
    three = (
        3 * math.sqrt(math.fsum(a * a for h, a in amps.items() if h % 3 == 0))
        if _count(p, "phases", 3) == 3
        else rms
    )
    k = (first**2 + math.fsum(a * a * h * h for h, a in amps.items())) / rms**2
    e, q = number(p, "e", None, 0.1), number(p, "q", None, 1.7)
    factor = math.sqrt(
        1
        + e
        / (1 + e)
        * (first / rms) ** 2
        * math.fsum(h**q * (a / first) ** 2 for h, a in amps.items())
    )
    third = amps.get(3, 0.0) / rms
    # IEC 60364-5-52 annex E: share of the third harmonic in the phase current
    if third <= 0.15:
        cable, sized = 1.0, rms
    elif third <= 0.33:
        cable, sized = 0.86, rms
    elif third <= 0.45:
        cable, sized = 0.86, three
    else:
        cable, sized = 1.0, three
    out: dict[str, Any] = {
        "thd": math.sqrt(square) / first,
        "rms_current": rms,
        "neutral_current": three,
        "k_factor": k,
        "transformer_derating": 1 / factor,
        "cable_factor": cable,
        "cable_current": sized / cable,
    }
    text = [
        f"distortion {fmt_sig(100 * out['thd'], 3)} %, {fmt_sig(rms, 4)} A rms, {fmt_sig(three, 4)} A in the neutral",
        f"choose the cable for {fmt_sig(sized / cable, 4)} A; transformer usable at {fmt_sig(100 / factor, 3)} % (K "
        f"factor {fmt_sig(k, 3)})",
    ]
    if three > rms * 1.0001 and _count(p, "phases", 3) == 3:
        ctx.warn(
            "The neutral carries more than the phases: never a smaller neutral, and protect it."
        )
    if p.get("Q_capacitor") is not None:
        order = math.sqrt(
            need(p, "S_short_circuit", "apparent_power") / need(p, "Q_capacitor", "reactive_power")
        )
        out["resonance_order"] = order
        text.append(f"the capacitors resonate at order {fmt_sig(order, 3)}")
        near = [h for h in amps if abs(h - order) < 0.6 or abs(h - order) / h < 0.1]
        if near:
            ctx.warn(
                f"Resonance near order {near[0]}: detuned chokes (189 Hz) in series with the capacitors."
            )
    if p.get("ampacity") is not None:
        out["ok"] = need(p, "ampacity", "current") >= sized / cable
    _set(ctx, out, {"rms_current neutral_current cable_current": "A"})
    ctx.formula = (
        "THD = sqrt(sum Ih^2)/I1; neutral = 3 sqrt(sum of orders 3, 9, 15...); K = sum(Ih^2 h^2)/Irms^2; "
        "derating with e = 0.1, q = 1.7 (EN 50464); resonance sqrt(Ssc/Qc)"
    )
    ctx.formatted = sentence(text)
    return out


@op(
    "genset_sizing",
    (
        "loads",
        "motor_power",
        "motor_ratio",
        "motor_method",
        "motor_cos_phi",
        "motor_efficiency",
        "altitude",
        "ambient",
        "aspiration",
        "dip_limit",
        "xd",
        "margin",
        "S",
        "nonlinear",
    ),
)
def _genset(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    base = need(p, "loads", "apparent_power") if p.get("loads") is not None else 0.0
    motor = _opt(p, "motor_power", "power", 0.0)
    if base == 0 and motor == 0:
        raise _bad(
            "Give loads (VA running with the motor) or motor_power (W on the shaft of the largest motor)."
        )
    run_s = motor / (share(p, "motor_cos_phi", 0.85) * share(p, "motor_efficiency", 0.88))
    way = {"direct": 1.0, "star_delta": 1 / 3, "soft_starter": 0.5, "inverter": 0.0}[
        choice(p, "motor_method", ("direct", "star_delta", "soft_starter", "inverter"), "direct")
    ]
    start = run_s * number(p, "motor_ratio", None, 7.0) * way if way else run_s
    dip, x = share(p, "dip_limit", 0.20), number(p, "xd", None, 0.20)
    steady = (base + run_s) * number(p, "margin", None, 1.1)
    by_dip = start * x * (1 - dip) / dip if way else 0.0
    odd = _opt(p, "nonlinear", "apparent_power", 0.0) * 1.6
    ideal = max(steady, by_dip, odd)
    high, hot = _opt(p, "altitude", "length", 0.0), celsius(p, "ambient", 25.0)
    boosted = choice(p, "aspiration", ("natural", "turbo"), "turbo") == "turbo"
    derate = (
        1 - max(0.0, high - (1000 if boosted else 100)) / 100 * (0.007 if boosted else 0.011)
    ) * (1 - max(0.0, hot - 25) / 5 * 0.03)
    if derate <= 0.3:
        raise _bad("Too high or too hot for these rules.")
    size = ideal / derate
    out: dict[str, Any] = {
        "running_load": base + run_s,
        "starting_load": start,
        "size_for_running": steady,
        "size_for_start": by_dip,
        "derating": derate,
        "S_needed": size,
    }
    text = [
        f"at least {fmt_sig(size / 1e3, 4)} kVA: running {fmt_sig((base + run_s) / 1e3, 4)} kVA, start of the motor "
        f"{fmt_sig(start / 1e3, 4)} kVA",
        "the start decides"
        if by_dip > max(steady, odd)
        else "the running load decides"
        if steady >= odd
        else "the electronic loads decide",
    ]
    if p.get("S") is not None:
        have = need(p, "S", "apparent_power")
        out["voltage_dip"] = start * x / (have + start * x) if way else 0.0
        out["ok"] = have >= size * (1 - 1e-9)
        text.append(
            f"with {fmt_sig(have / 1e3, 4)} kVA the voltage dips by {fmt_sig(100 * out['voltage_dip'], 3)} %"
        )
    if base + run_s < 0.3 * size:
        ctx.warn(
            "It would run below 30 % of its size: a diesel then soots up. A soft starter or an inverter allows a "
            "smaller set."
        )
    _set(ctx, out, {"running_load starting_load size_for_running size_for_start S_needed": "VA"})
    ctx.formula = (
        "dip = S_start X'd/(S + S_start X'd), X'd = 0.2; S = max(running x 1.1, start, 1.6 x electronic "
        "loads)/derating; 1.1 % or 0.7 % each 100 m, 3 % each 5 C above 25"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "A generator on a house needs a changeover switch that separates the network, and air: exhaust gas "
        "kills. The maker confirms X'd and the derating."
    )
    return out


# ------------------------------------------------------------------ sensors and measures


def emf(kind: str, t: float) -> float:
    """Voltage of a thermocouple in mV against 0 C."""
    d = _json("thermocouples")["types"][kind]
    for lo, hi, c in d["segments"]:
        if lo <= t <= hi:
            v = float(np.polynomial.polynomial.polyval(t, c))
            if "exp" in d and t > 0:
                a = d["exp"]
                v += a[0] * math.exp(a[1] * (t - a[2]) ** 2)
            return v
    raise _bad(
        f"A type {kind} thermocouple works from {d['segments'][0][0]:g} to {d['segments'][-1][1]:g} C."
    )


def _platinum(r0: float, t: float) -> float:
    a, b, c = 3.9083e-3, -5.775e-7, -4.183e-12
    return r0 * (1 + a * t + b * t * t + (c * (t - 100) * t**3 if t < 0 else 0.0))


@op(
    "temperature_probe",
    (
        "sensor",
        "R",
        "T",
        "emf_mV",
        "T_cold",
        "wires",
        "wire_resistance",
        "excitation",
        "self_heating",
        "gain",
        "V_ref",
        "bits",
        "tolerance_class",
    ),
)
def _probe(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kinds = ("Pt100", "Pt500", "Pt1000", "K", "J", "T", "N", "E", "R", "S", "B")
    kind = choice(p, "sensor", kinds)
    out: dict[str, Any] = {}
    if kind.startswith("Pt"):
        r0 = float(kind[2:])
        if (p.get("R") is None) == (p.get("T") is None):
            raise _bad("Give R (measured) or T.")
        lead = _opt(p, "wire_resistance", "electrical_resistance", 0.0)  # each wire
        wires = _count(p, "wires", 4)
        if wires not in (2, 3, 4):
            raise _bad("params.wires is 2, 3 or 4.")
        added = 2 * lead if wires == 2 else 0.0

        def temp(r: float) -> float:
            lo, hi = -200.0, 850.0
            if not _platinum(r0, lo) <= r <= _platinum(r0, hi):
                raise _bad(
                    f"A {kind} gives {_platinum(r0, lo):.4g} to {_platinum(r0, hi):.4g} ohm."
                )
            for _ in range(80):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if _platinum(r0, mid) < r else (lo, mid)
            return (lo + hi) / 2

        if p.get("R") is not None:
            raw = need(p, "R", "electrical_resistance")
            t = temp(raw - added)
            out |= {"T": t, "R_sensor": raw - added}
            wrong = temp(raw) - t if added else 0.0
        else:
            t = celsius(p, "T")
            if not -200 <= t <= 850:
                raise _bad("Platinum sensors work from -200 to 850 C.")
            out |= {"T": t, "R_sensor": _platinum(r0, t)}
            wrong = temp(_platinum(r0, t) + added) - t if added else 0.0
        out["wire_error"] = wrong
        slope = (_platinum(r0, t + 0.5) - _platinum(r0, t - 0.5)) if t > -199 else 0.43 * r0 / 100
        out["sensitivity"] = slope
        klass = choice(p, "tolerance_class", ("AA", "A", "B", "C"), "B")
        base, more = {"AA": (0.1, 0.0017), "A": (0.15, 0.002), "B": (0.3, 0.005), "C": (0.6, 0.01)}[
            klass
        ]
        out["tolerance"] = base + more * abs(t)
        text = [
            f"{kind}: {fmt_sig(t, 5)} C, {fmt_sig(out['R_sensor'], 6)} ohm, class {klass} within "
            f"{fmt_sig(out['tolerance'], 3)} C"
        ]
        if wires == 2 and lead:
            text.append(f"two wires add {fmt_sig(wrong, 3)} C of error")
        volts, per_degree = None, 1.0
        if p.get("excitation") is not None:
            amps = need(p, "excitation", "current")
            heat = amps**2 * out["R_sensor"]
            out["self_heating_error"] = (
                heat * 1e3 * number(p, "self_heating", None, 0.4)
            )  # K each mW, still air
            volts = amps * out["R_sensor"]
            per_degree = amps * slope
            text.append(f"its own current warms it by {fmt_sig(out['self_heating_error'], 2)} C")
        ctx.formula = (
            "R = R0 (1 + 3.9083e-3 t - 5.775e-7 t^2 - 4.183e-12 (t - 100) t^3 below 0) (IEC 60751)"
        )
    else:
        cold = celsius(p, "T_cold", 25.0)
        if (p.get("emf_mV") is None) == (p.get("T") is None):
            raise _bad("Give emf_mV (measured) or T.")
        spot = _json("thermocouples")["types"][kind]["segments"]
        low, high = max(spot[0][0], 50.0 if kind == "B" else -200.0), spot[-1][1]
        if p.get("emf_mV") is not None:
            goal = need(p, "emf_mV", None, positive=False) + emf(kind, cold)
            if not emf(kind, low) <= goal <= emf(kind, high):
                raise _bad(f"This voltage is outside a type {kind}: {low:g} to {high:g} C.")
            lo, hi = low, high
            for _ in range(80):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if emf(kind, mid) < goal else (lo, mid)
            t = (lo + hi) / 2
        else:
            t = celsius(p, "T")
        volts = (emf(kind, t) - emf(kind, cold)) / 1e3
        per_degree = (emf(kind, min(t + 0.5, high)) - emf(kind, max(t - 0.5, spot[0][0]))) / 1e3
        out |= {
            "T": t,
            "emf": volts,
            "sensitivity": per_degree,
            "cold_junction_emf": emf(kind, cold) / 1e3,
        }
        text = [
            (
                f"type {kind}: {fmt_sig(t, 5)} C, {fmt_sig(volts * 1e3, 5)} mV with the cold junction at "
                f"{fmt_sig(cold, 4)} C"
            )
        ]
        ctx.formula = "E(T) - E(T_cold) with the ITS-90 polynomials of NIST"
        ctx.warn(
            "An error of 1 C on the cold junction is an error of about 1 C on the measure. Extension wires of "
            "the same type, with the right polarity."
        )
    if p.get("V_ref") is not None and volts is not None:
        lsb = (
            need(p, "V_ref", "voltage") / 2 ** _count(p, "bits", 12) / number(p, "gain", None, 1.0)
        )
        out |= {"counts": int(volts / lsb), "resolution": lsb / per_degree}
        if abs(out["counts"]) >= 2 ** _count(p, "bits", 12):
            ctx.warn("The voltage is above the range of the converter: less gain or less current.")
        text.append(f"{out['counts']} counts, {fmt_sig(lsb / per_degree, 2)} C each")
    _set(
        ctx,
        out,
        {
            "T wire_error tolerance self_heating_error resolution": "C",
            "R_sensor": "ohm",
            "emf cold_junction_emf": "V",
            "sensitivity": "ohm/C" if kind.startswith("Pt") else "V/C",
        },
    )
    ctx.formatted = sentence(text)
    return out


@op(
    "current_shunt",
    (
        "I_max",
        "V_max",
        "R",
        "V_adc",
        "bits",
        "offset",
        "tolerance",
        "gain_error",
        "drift",
        "dT",
        "power_rating",
        "I_check",
        "bidirectional",
    ),
)
def _shunt(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    top = need(p, "I_max", "current")
    r = (
        need(p, "R", "electrical_resistance")
        if p.get("R") is not None
        else need(p, "V_max", "voltage") / top
    )
    drop, heat = r * top, r * top * top
    both = choice(p, "bidirectional", ("yes", "no"), "no") == "yes"
    out: dict[str, Any] = {"R": r, "drop": drop, "power": heat, "power_rating_needed": 2 * heat}
    text = [
        f"shunt of {fmt_sig(r * 1e3, 4)} mohm: {fmt_sig(drop * 1e3, 4)} mV and {fmt_sig(heat, 3)} W at full "
        f"current, choose {fmt_sig(2 * heat, 3)} W"
    ]
    gain = 1.0
    if p.get("V_adc") is not None:
        room = need(p, "V_adc", "voltage") * (0.5 if both else 1.0)
        gain = 0.95 * room / drop
        step = need(p, "V_adc", "voltage") / 2 ** _count(p, "bits", 12) / gain / r
        out |= {"gain": gain, "resolution": step}
        text.append(f"gain {fmt_sig(gain, 4)}, {fmt_sig(step, 3)} A each count")
    off = _opt(p, "offset", "voltage", 0.0)
    here = number(p, "I_check", "current", top)
    fixed = off / r
    part = math.sqrt(
        _opt(p, "tolerance", None, 0.01) ** 2
        + _opt(p, "gain_error", None, 0.0) ** 2
        + (_opt(p, "drift", None, 50e-6) * _opt(p, "dT", None, 40.0)) ** 2
    )
    out |= {"offset_error": fixed, "error": fixed + part * here, "error_share": fixed / here + part}
    text.append(
        f"at {fmt_sig(here, 3)} A the error is up to {fmt_sig(100 * out['error_share'], 3)} %"
    )
    if p.get("power_rating") is not None:
        out["ok"] = need(p, "power_rating", "power") >= 2 * heat
    if out["error_share"] > 0.05:
        ctx.warn(
            "More than 5 % of error at this current: a larger shunt voltage or an amplifier with less offset."
        )
    _set(
        ctx,
        out,
        {
            "R": "ohm",
            "drop": "V",
            "power power_rating_needed": "W",
            "resolution offset_error error": "A",
        },
    )
    ctx.formula = (
        "V = R I; P = R I^2; gain = 0.95 V_adc/V; error = V_offset/R + I sqrt(tolerance^2 + gain^2 + "
        "(drift dT)^2)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Four-wire connection: the copper of the track in series counts. drift in 1/K (50e-6 for 50 ppm/K)."
    )
    return out


# ------------------------------------------------------------------ small power supplies


@op(
    "linear_regulator",
    (
        "V_in",
        "V_in_min",
        "V_out",
        "I",
        "I_q",
        "dropout",
        "R_th",
        "R_junction",
        "ambient",
        "T_max",
        "ripple",
        "psrr_db",
    ),
)
def _ldo(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    vin, vout, amps = (
        need(p, "V_in", "voltage"),
        need(p, "V_out", "voltage"),
        need(p, "I", "current"),
    )
    if vin <= vout:
        raise _bad("A linear regulator only lowers the voltage: V_in above V_out.")
    idle = _opt(p, "I_q", "current", 0.005)
    heat = (vin - vout) * amps + vin * idle
    out: dict[str, Any] = {
        "loss": heat,
        "efficiency": vout * amps / (vin * (amps + idle)),
        "headroom": number(p, "V_in_min", "voltage", vin) - vout,
    }
    text = [f"{fmt_sig(heat, 3)} W of heat, efficiency {fmt_sig(100 * out['efficiency'], 3)} %"]
    room, limit = celsius(p, "ambient", 40.0), celsius(p, "T_max", 125.0)
    allowed = (limit - room) / heat
    out["R_th_allowed"] = allowed
    good = True
    if p.get("R_th") is not None:
        out["junction_temperature"] = room + heat * need(p, "R_th", "thermal_resistance")
        good = out["junction_temperature"] <= limit
        text.append(f"chip at {fmt_sig(out['junction_temperature'], 4)} C")
    else:
        text.append(f"it needs at most {fmt_sig(allowed, 3)} K/W from the chip to the air")
    if p.get("R_junction") is not None:
        out["heatsink_needed"] = allowed - need(p, "R_junction", "thermal_resistance")
    if p.get("dropout") is not None:
        enough = out["headroom"] >= need(p, "dropout", "voltage")
        good = good and enough
        if not enough:
            ctx.warn(
                "Not enough headroom at the lowest input: the output follows the input down. A low-dropout type."
            )
    if p.get("ripple") is not None:
        out["ripple_out"] = need(p, "ripple", "voltage") * 10 ** (
            -number(p, "psrr_db", None, 60.0) / 20
        )
    out["ok"] = good
    if out["efficiency"] < 0.5 and heat > 1:
        ctx.warn(
            "More than half of the energy becomes heat: a switching converter, or one before this regulator."
        )
    if not good and p.get("R_th") is not None:
        ctx.warn(
            "The chip overheats and shuts down: more copper, a heat sink or less voltage across it."
        )
    _set(
        ctx,
        out,
        {
            "loss": "W",
            "headroom ripple_out": "V",
            "junction_temperature": "C",
            "R_th_allowed heatsink_needed": "K/W",
        },
    )
    ctx.formula = "P = (Vin - Vout) I + Vin Iq; Tj = Ta + P Rth; efficiency = Vout I/(Vin (I + Iq))"
    ctx.formatted = sentence(text)
    ctx.warn(
        "Usual resistances to the air: SOT-23 200 K/W, SOT-223 60 to 90 with copper, TO-220 60 without a heat "
        "sink. Capacitors as written in the data sheet: some types oscillate with the wrong one."
    )
    return out


@op(
    "rectifier_filter",
    (
        "V_ac",
        "f",
        "I",
        "C",
        "ripple",
        "V_diode",
        "R_source",
        "bridge",
        "T_ambient",
        "T_rated",
        "life_rated",
        "ripple_rated",
        "mains_tolerance",
    ),
)
def _rectifier(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    vac, f, amps = (
        need(p, "V_ac", "voltage"),
        number(p, "f", "frequency", 50.0),
        need(p, "I", "current"),
    )
    full = choice(p, "bridge", ("yes", "no"), "yes") == "yes"
    fall = number(p, "V_diode", "voltage", 1.0) * (2 if full else 1)
    top = vac * math.sqrt(2) - fall
    if top <= 0:
        raise _bad("The diodes take all of this voltage.")
    rs = number(p, "R_source", "electrical_resistance", 0.05 * vac / amps / 5)
    beat = 2 * f if full else f

    def steady(c: float) -> tuple[float, float, float, float]:
        """Lowest and highest voltage, peak and rms current of the capacitor, after some periods."""
        n = 4000
        dt = 1 / beat / n
        t = np.arange(n) * dt
        wave = (
            np.abs(np.sin(math.pi * beat * t))
            if full
            else np.maximum(np.sin(2 * math.pi * f * t), 0)
        )
        source = vac * math.sqrt(2) * wave - fall
        v = top * 0.95
        gain = dt / c
        seen = np.zeros(n)
        charge = np.zeros(n)
        for _ in range(60):
            begin = v
            for k in range(n):
                i = (source[k] - v) / rs
                if i < 0:
                    i = 0.0
                v = max(0.0, v + (i - amps) * gain)
                seen[k], charge[k] = v, i
            if abs(v - begin) < 1e-5 * top:
                break
        return (
            float(seen.min()),
            float(seen.max()),
            float(charge.max()),
            float(np.sqrt(np.mean((charge - amps) ** 2))),
        )

    out: dict[str, Any] = {}
    if p.get("C") is not None:
        c = need(p, "C", "capacitance")
    else:
        want = need(p, "ripple", "voltage")
        if want >= top:
            raise _bad("params.ripple, from peak to peak, is a small part of the voltage.")
        lo, hi = amps / (beat * want) / 5, amps / (beat * want) * 1.5
        for _ in range(12):
            mid = math.sqrt(lo * hi)
            a, b, _, _ = steady(mid)
            lo, hi = (mid, hi) if b - a > want else (lo, mid)
        c = hi
        out["C_needed"] = c
    low, high, peak, rms = steady(c)
    out |= {
        "V_max": high,
        "V_min": low,
        "ripple": high - low,
        "V_no_load": top + fall / 2,
        "peak_current": peak,
        "capacitor_rms": rms,
        "ripple_rule": amps / (beat * c),
    }
    text = [
        f"{fmt_sig(c * 1e6, 4)} uF: from {fmt_sig(low, 4)} to {fmt_sig(high, 4)} V, ripple {fmt_sig(high - low, 3)} V",
        f"the diodes see peaks of {fmt_sig(peak, 3)} A and the capacitor {fmt_sig(rms, 3)} A rms",
    ]
    out["V_capacitor_rating"] = (vac * math.sqrt(2)) * (1 + share(p, "mains_tolerance", 0.1)) * 1.15
    if p.get("life_rated") is not None:
        hot, rated = celsius(p, "T_ambient", 45.0), celsius(p, "T_rated", 105.0)
        years = need(p, "life_rated", "time") * 2 ** ((rated - hot) / 10)
        if p.get("ripple_rated") is not None:
            use = rms / need(p, "ripple_rated", "current")
            years *= 2 ** ((1 - use * use) * 5 / 5)
            if use > 1:
                ctx.warn(
                    "More ripple current than the capacitor stands: two in parallel, or a larger one."
                )
        out["capacitor_life"] = min(years, 15 * 365.25 * 86400)
        text.append(f"it lasts about {fmt_sig(out['capacitor_life'] / 3600, 3)} h")
    _set(
        ctx,
        out,
        {
            "C_needed": "F",
            "V_max V_min ripple V_no_load ripple_rule V_capacitor_rating": "V",
            "peak_current capacitor_rms": "A",
            "capacitor_life": "s",
        },
    )
    ctx.formula = (
        "simulated: C dv/dt = (|v_ac| - v_diodes - v)/R_source - I; rule dV = I/(f_ripple C); life doubles "
        "every 10 C less (at most 15 years)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "R_source: winding and wires of the transformer; when missing 1 % of the load resistance is taken. At "
        "switch-on the current is far higher: a fuse with delay. Mains voltage kills: capacitors stay charged."
    )
    return out


@op(
    "flyback_converter",
    (
        "V_in_min",
        "V_in_max",
        "V_out",
        "I_out",
        "f",
        "V_diode",
        "duty_max",
        "ripple_ratio",
        "V_reflected",
        "V_spike",
        "efficiency",
        "leakage",
        "turns_ratio",
    ),
)
def _flyback(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    lo, hi = need(p, "V_in_min", "voltage"), need(p, "V_in_max", "voltage")
    if hi < lo:
        raise _bad("params.V_in_max is not below V_in_min.")
    vo, amps, f = (
        need(p, "V_out", "voltage"),
        need(p, "I_out", "current"),
        need(p, "f", "frequency"),
    )
    vd, eff = _opt(p, "V_diode", "voltage", 0.6), share(p, "efficiency", 0.85)
    if p.get("turns_ratio") is not None:
        n = need(p, "turns_ratio", None)
        back = n * (vo + vd)
        d = back / (lo + back)
    elif p.get("V_reflected") is not None:
        back = need(p, "V_reflected", "voltage")
        d, n = back / (lo + back), back / (vo + vd)
    else:
        d = share(p, "duty_max", 0.45)
        back = lo * d / (1 - d)
        n = back / (vo + vd)
    power = vo * amps
    drawn = power / eff
    k = number(
        p, "ripple_ratio", None, 0.5
    )  # half of the ripple over the mean, 1 at the border of continuous mode
    if not 0 < k <= 1:
        raise _bad(
            "params.ripple_ratio is above 0 and at most 1 (border of continuous conduction)."
        )
    mean = drawn / (lo * d)
    ell = lo * d / (f * 2 * k * mean)
    peak = mean * (1 + k)
    rms = math.sqrt(d * (mean**2 + (k * mean) ** 2 / 3))
    spike = number(p, "V_spike", "voltage", 0.3 * hi)
    second = peak * n
    rms2 = n * math.sqrt((1 - d) * (mean**2 + (k * mean) ** 2 / 3))
    out: dict[str, Any] = {
        "turns_ratio": n,
        "duty_at_min": d,
        "duty_at_max": back / (hi + back),
        "L_primary": ell,
        "I_primary_peak": peak,
        "I_primary_rms": rms,
        "I_secondary_peak": second,
        "I_secondary_rms": rms2,
        "V_transistor": hi + back + spike,
        "V_diode_reverse": vo + hi / n,
        "energy_each_cycle": ell * peak**2 / 2,
        "output_capacitor_rms": math.sqrt(max(rms2**2 - amps**2, 0.0)),
    }
    text = [
        f"turns ratio {fmt_sig(n, 4)}, primary of {fmt_sig(ell * 1e6, 4)} uH with a peak of {fmt_sig(peak, 3)} A",
        f"transistor for {fmt_sig(out['V_transistor'], 4)} V, diode for {fmt_sig(out['V_diode_reverse'], 4)} V, both "
        f"with 20 % of margin",
    ]
    if p.get("leakage") is not None:
        leak = need(p, "leakage", "inductance")
        clamp = back + spike
        out["clamp_power"] = leak * peak**2 / 2 * f * clamp / (clamp - back)
        text.append(f"the clamp burns {fmt_sig(out['clamp_power'], 3)} W")
    if d > 0.5:
        ctx.warn("Duty above 50 %: current-mode control needs slope compensation.")
    _set(
        ctx,
        out,
        {
            "L_primary": "H",
            "I_primary_peak I_primary_rms I_secondary_peak I_secondary_rms "
            "output_capacitor_rms": "A",
            "V_transistor V_diode_reverse": "V",
            "energy_each_cycle": "J",
            "clamp_power": "W",
        },
    )
    ctx.formula = (
        "D = Vr/(Vin + Vr), n = Vr/(Vo + Vd); L = Vin D/(2 k I f), I = P/(eff Vin D); Vds = Vin_max + Vr + "
        "spike; diode Vo + Vin_max/n"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Then size the core with magnetic_core for L_primary and the peak current. An isolated supply on the "
        "mains needs certified insulation between the windings."
    )
    return out


@op(
    "magnetic_core",
    (
        "L",
        "I_peak",
        "I_rms",
        "A_e",
        "A_w",
        "l_e",
        "mu_r",
        "B_max",
        "J",
        "fill",
        "f",
        "dI",
        "steinmetz",
        "V_e",
        "turn_length",
        "turns",
    ),
)
def _core(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    ell, peak = need(p, "L", "inductance"), need(p, "I_peak", "current")
    rms = number(p, "I_rms", "current", peak / math.sqrt(3))
    if rms > peak:
        raise _bad("params.I_rms is not above I_peak.")
    top, dens, ku = (
        number(p, "B_max", "magnetic_flux_density", 0.3),
        number(p, "J", None, 4e6),
        share(p, "fill", 0.35),
    )
    out: dict[str, Any] = {
        "area_product": ell * peak * rms / (top * dens * ku),
        "energy": ell * peak**2 / 2,
    }
    text = [f"area product of at least {fmt_sig(out['area_product'] * 1e12, 4)} mm4"]
    if p.get("A_e") is not None:
        area = need(p, "A_e", "area")
        n = (
            _count(p, "turns")
            if p.get("turns") is not None
            else math.ceil(ell * peak / (top * area) - 1e-9)
        )
        flux = ell * peak / (n * area)
        path = _opt(p, "l_e", "length", 0.0) / number(p, "mu_r", None, 2300.0)
        gap = _MU0 * n * n * area / ell - path
        out |= {"turns": n, "B_peak": flux, "gap": gap, "ok": flux <= top * (1 + 1e-9) and gap >= 0}
        text.append(
            f"{n} turns, gap of {fmt_sig(gap * 1e3, 3)} mm, {fmt_sig(flux * 1e3, 4)} mT at the peak"
        )
        if gap < 0:
            ctx.warn("This core cannot reach this inductance: more turns.")
        if flux > top:
            ctx.warn("The core saturates: more turns or a larger core.")
        copper = rms / dens
        out["wire_area"] = copper
        if p.get("f") is not None:
            f = need(p, "f", "frequency")
            skin = math.sqrt(2.3e-8 / (math.pi * f * _MU0))  # copper at 100 C
            out |= {"skin_depth": skin, "strand_d_max": 2 * skin}
            if math.sqrt(4 * copper / math.pi) > 2 * skin:
                ctx.warn(
                    "The wire is thicker than two skin depths: several thin strands or litz wire."
                )
            if p.get("steinmetz") is not None:
                raw = p["steinmetz"]
                if not isinstance(raw, list) or len(raw) != 3:
                    raise _bad(
                        "params.steinmetz: [k, a, b] of the material with P in W/m3, f in Hz and B in T."
                    )
                k, a, b = (need({"x": x}, "x", None) for x in raw)
                swing = ell * number(p, "dI", "current", peak) / (n * area) / 2
                out["B_swing"] = swing
                out["core_loss"] = k * f**a * swing**b * need(p, "V_e", "volume")
                text.append(f"{fmt_sig(out['core_loss'], 3)} W lost in the core")
        if p.get("A_w") is not None:
            used = n * copper / need(p, "A_w", "area")
            out["window_use"] = used
            out["ok"] = out["ok"] and used <= ku * (1 + 1e-9)
            if used > ku:
                ctx.warn("The winding does not fit in the window: a larger core.")
        if p.get("turn_length") is not None:
            ohm = 2.3e-8 * n * need(p, "turn_length", "length") / copper
            out |= {"R_copper": ohm, "copper_loss": ohm * rms**2}
    _set(
        ctx,
        out,
        {
            "area_product": "m4",
            "energy": "J",
            "B_peak B_swing": "T",
            "gap skin_depth strand_d_max": "m",
            "wire_area": "m2",
            "core_loss copper_loss": "W",
            "R_copper": "ohm",
        },
    )
    ctx.formula = (
        "N = L I/(B Ae); gap = mu0 N^2 Ae/L - le/mu_r; Ae Aw = L I Irms/(B J fill); core P = k f^a B^b Ve, "
        "B half of the swing; J in A/m2"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Ferrite: at most 0.3 T hot. The field spreads around the gap: the real one is 5 to 20 % larger, grind "
        "and measure. Steinmetz data from the maker of the core."
    )
    return out


@op(
    "inductive_clamp",
    (
        "kind",
        "L",
        "R",
        "V",
        "I",
        "clamp",
        "V_clamp",
        "rate",
        "C",
        "R_inrush",
        "I_load",
        "ambient",
        "I2t_fuse",
    ),
)
def _clamp(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if choice(p, "kind", ("coil", "fuse"), "coil") == "coil":
        ell, r = need(p, "L", "inductance"), need(p, "R", "electrical_resistance")
        amps = need(p, "I", "current") if p.get("I") is not None else need(p, "V", "voltage") / r
        energy = ell * amps**2 / 2
        out: dict[str, Any] = {"current": amps, "energy": energy}
        text = [f"{fmt_sig(energy * 1e3, 3)} mJ in the coil"]
        rows = {
            "diode": 0.8,
            "clamp": need(p, "V_clamp", "voltage") if p.get("V_clamp") is not None else None,
        }
        for name, volts in rows.items():
            if volts is None:
                continue
            # L di/dt = -(R i + V): time to zero and heat in the clamp
            time = ell / r * math.log(1 + r * amps / volts)
            heat = volts * (ell * amps / r - volts * ell / r**2 * math.log(1 + r * amps / volts))
            out |= {f"release_time_{name}": time, f"energy_{name}": heat}
            text.append(
                f"with a {'diode' if name == 'diode' else f'clamp of {fmt_sig(volts, 3)} V'} the current dies "
                f"in {fmt_sig(time * 1e3, 3)} ms"
            )
        if p.get("V") is not None:
            out["V_transistor"] = need(p, "V", "voltage") + (rows["clamp"] or 0.8)
        if p.get("rate") is not None:
            out["clamp_power"] = out.get("energy_clamp", out["energy_diode"]) * need(
                p, "rate", "frequency"
            )
        _set(
            ctx,
            out,
            {
                "current": "A",
                "energy energy_diode energy_clamp": "J",
                "release_time_diode release_time_clamp": "s",
                "V_transistor": "V",
                "clamp_power": "W",
            },
        )
        ctx.formula = "E = L I^2/2; time = L/R ln(1 + R I/V); switch sees V_supply + V_clamp"
        ctx.warn(
            "Without a clamp the voltage rises until something breaks. A plain diode is safe but slow: relays "
            "and valves open late; a zener or TVS is faster."
        )
    else:
        amps = need(p, "I_load", "current")
        hot = celsius(p, "ambient", 25.0)
        derate = 1 - 0.005 * max(0.0, hot - 25)
        want = amps / (0.75 * derate)
        sizes = (
            0.1,
            0.2,
            0.25,
            0.5,
            0.75,
            1,
            1.5,
            2,
            2.5,
            3,
            4,
            5,
            6.3,
            7,
            8,
            10,
            12,
            15,
            20,
            25,
            30,
        )
        size = next((s for s in sizes if s >= want), None)
        if size is None:
            raise _bad("Above 30 A: a fuse for installations or a breaker.")
        out = {"fuse_needed": want, "fuse": size}
        text = [f"fuse of {size:g} A for {fmt_sig(amps, 3)} A"]
        if p.get("C") is not None:
            volts, r = need(p, "V", "voltage"), need(p, "R_inrush", "electrical_resistance")
            rush = need(p, "C", "capacitance") * volts**2 / (2 * r)
            out |= {"inrush_peak": volts / r, "I2t_inrush": rush, "I2t_needed": rush / 0.22}
            text.append(
                f"the switch-on asks for a melting I2t of at least {fmt_sig(rush / 0.22, 3)} A2s"
            )
            if p.get("I2t_fuse") is not None:
                out["ok"] = need(p, "I2t_fuse", None) >= rush / 0.22
        _set(ctx, out, {"fuse_needed fuse inrush_peak": "A", "I2t_inrush I2t_needed": "A2*s"})
        ctx.formula = (
            "fuse >= I/(0.75 x temperature); inrush I2t = C V^2/(2 R), at most 22 % of the melting I2t for "
            "100 000 switch-ons"
        )
        ctx.warn(
            "The fuse also needs the voltage and the breaking capacity of its place. It protects wires, not "
            "transistors."
        )
    ctx.formatted = sentence(text)
    return out


@op(
    "battery_runtime",
    (
        "capacity",
        "voltage",
        "energy",
        "load",
        "efficiency",
        "usable",
        "ageing",
        "temperature",
        "chemistry",
        "resistance",
        "V_cutoff",
        "peukert",
        "rated_hours",
        "time_needed",
    ),
)
def _runtime(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "chemistry", ("lithium", "lifepo4", "lead"), "lithium")
    volts = need(p, "voltage", "voltage")
    store = (
        need(p, "energy", "energy")
        if p.get("energy") is not None
        else need(p, "capacity", "charge") * volts
    )
    usable = share(p, "usable", {"lithium": 0.85, "lifepo4": 0.9, "lead": 0.5}[kind])
    old = share(p, "ageing", 0.8)
    t = celsius(p, "temperature", 20.0)
    grid = {
        "lithium": ([-20, -10, 0, 10, 20], [0.5, 0.7, 0.82, 0.93, 1.0]),
        "lifepo4": ([-20, -10, 0, 10, 20], [0.4, 0.6, 0.78, 0.92, 1.0]),
        "lead": ([-20, -10, 0, 10, 20], [0.5, 0.65, 0.8, 0.92, 1.0]),
    }[kind]
    cold = float(np.interp(t, *grid))
    load, eff = need(p, "load", "power"), share(p, "efficiency", 0.9)
    draw = load / eff
    r = _opt(p, "resistance", "electrical_resistance", 0.0)
    if r and volts**2 < 4 * r * draw:
        raise _bad("The battery cannot give this power: its resistance is too high.")
    amps = draw / volts if not r else (volts - math.sqrt(volts**2 - 4 * r * draw)) / (2 * r)
    under = volts - r * amps
    good = store * usable * old * cold
    if kind == "lead":
        hours, k = number(p, "rated_hours", None, 20.0), number(p, "peukert", None, 1.2)
        rated = store / volts / 3600 / hours
        good *= min(1.0, (rated / amps) ** (k - 1))
    seconds = good / (volts * amps)
    out: dict[str, Any] = {
        "energy_stored": store,
        "energy_usable": good,
        "current": amps,
        "voltage_under_load": under,
        "temperature_factor": cold,
        "time": seconds,
    }
    text = [
        f"{fmt_sig(seconds / 60, 4)} min with {fmt_sig(load, 4)} W: {fmt_sig(good / 3600, 4)} Wh usable of "
        f"{fmt_sig(store / 3600, 4)}",
        f"{fmt_sig(amps, 3)} A at {fmt_sig(under, 4)} V",
    ]
    if p.get("time_needed") is not None:
        want = need(p, "time_needed", "time")
        out |= {"ok": seconds >= want, "energy_needed": store * want / seconds}
        text.append(f"for the time wanted {fmt_sig(store * want / seconds / 3600, 4)} Wh")
    if p.get("V_cutoff") is not None and under < need(p, "V_cutoff", "voltage"):
        ctx.warn(
            "Under load the voltage falls below the cut-off: it switches off at once. Less resistance, more "
            "cells in parallel."
        )
    if t < 0 and kind != "lead":
        ctx.warn("Lithium cells must not be charged below 0 C.")
    _set(
        ctx,
        out,
        {
            "energy_stored energy_usable energy_needed": "J",
            "current": "A",
            "voltage_under_load": "V",
            "time": "s",
        },
    )
    ctx.formula = "time = E usable ageing temperature eff/P; I from P = I (V - R I); lead: Peukert (I_rated/I)^(k - 1)"
    ctx.formatted = sentence(text)
    ctx.warn(
        "Usual shares: usable 0.85 lithium, 0.9 LiFePO4, 0.5 lead; ageing 0.8 at the end of life; cold as in "
        "common data sheets. Test the real time every year."
    )
    return out


@op(
    "field_bus",
    (
        "bus",
        "baud",
        "length",
        "nodes",
        "registers",
        "polls",
        "turnaround",
        "messages",
        "extended",
        "node_delay",
        "sample_point",
    ),
)
def _bus(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    baud = need(p, "baud", None)
    out: dict[str, Any] = {"bit_time": 1 / baud}
    if choice(p, "bus", ("modbus_rtu", "rs485", "can"), "modbus_rtu") == "can":
        if baud > 1e6:
            raise _bad("Classic CAN runs at 1 Mbit/s at most.")
        # the bit goes to the far node and back before the sample point
        room = share(p, "sample_point", 0.875) / baud - 2 * number(p, "node_delay", "time", 230e-9)
        far = max(0.0, room / 2 / 5e-9)
        out |= {"length_max": far, "termination": 120.0}
        text = [
            f"at {fmt_sig(baud / 1e3, 4)} kbit/s at most about {fmt_sig(far, 3)} m, 120 ohm at both ends"
        ]
        rows = p.get("messages")
        if rows is not None:
            if (
                not isinstance(rows, list)
                or not rows
                or any(not isinstance(r, list) or len(r) != 2 for r in rows)
            ):
                raise _bad(
                    "params.messages: rows [bytes of data, messages a second].",
                    '{"bus": "can", "baud": 500000, "messages": [[8, 100], [4, 50]]}',
                )
            head = 54 if choice(p, "extended", ("yes", "no"), "no") == "yes" else 34
            bits = 0.0
            for size, often in rows:
                n = need({"messages": size}, "messages", None, positive=False)
                if not 0 <= n <= 8 or n != int(n):
                    raise _bad("params.messages: 0 to 8 bytes of data.")
                frame = head + 8 * n + 13 + math.floor((head + 8 * n - 1) / 4)  # worst stuffing
                bits += frame * need({"messages": often}, "messages", None)
            out["load"] = bits / baud
            text.append(f"bus load up to {fmt_sig(100 * bits / baud, 3)} %")
            if bits / baud > 0.5:
                ctx.warn(
                    "Above 50 % the messages of low priority wait: a faster bus or fewer messages."
                )
        ctx.formula = (
            "length = (sample point/baud - 2 delay)/(2 x 5 ns/m); frame = 34 (54) + 8 n + 13 + worst "
            "stuffing bits"
        )
    else:
        far = 1200.0 if baud <= 90e3 else max(1e8 / baud, 0.0)
        out |= {"length_max": far, "termination": 120.0}
        text = [
            f"at {fmt_sig(baud, 6)} bit/s at most about {fmt_sig(far, 4)} m, 120 ohm at both ends"
        ]
        if p.get("nodes") is not None:
            n, regs = _count(p, "nodes"), _count(p, "registers", 10)
            if regs > 125:
                raise _bad("params.registers: at most 125 in a Modbus request.")
            char = 11 / baud
            gap = 3.5 * char if baud <= 19200 else 1.75e-3
            one = (8 + 5 + 2 * regs) * char + 2 * gap + _opt(p, "turnaround", "time", 5e-3)
            cycle = one * n * _count(p, "polls", 1)
            out |= {"poll_time": one, "cycle_time": cycle, "bus_use": (13 + 2 * regs) * char / one}
            text.append(f"a round of {n} nodes takes {fmt_sig(cycle * 1e3, 4)} ms")
            if n > 32:
                ctx.warn("More than 32 unit loads: receivers of 1/4 or 1/8 load, or a repeater.")
        ctx.formula = (
            "RS-485: length x baud <= 1e8 m bit/s, 1200 m at most; Modbus RTU: (8 + 5 + 2 registers) "
            "characters of 11 bits + 2 pauses of 3.5 characters + turnaround"
        )
    if p.get("length") is not None:
        out["ok"] = need(p, "length", "length") <= far
        if not out["ok"]:
            ctx.warn("Too long for this speed: lower the baud rate or add a repeater.")
    _set(ctx, out, {"bit_time poll_time cycle_time": "s", "length_max": "m", "termination": "ohm"})
    ctx.formatted = sentence(text)
    ctx.warn(
        "One line from node to node, short branches, shielded twisted pair, common reference wire."
    )
    return out


# ------------------------------------------------------------------ safety distance and tuning


@op(
    "safety_distance",
    (
        "device",
        "t_device",
        "t_logic",
        "t_machine",
        "margin",
        "resolution",
        "height",
        "distance",
        "guard_opening",
    ),
)
def _away(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(
        p, "device", ("light_curtain", "beams", "mat", "two_hand", "guard"), "light_curtain"
    )
    total = (
        need(p, "t_device", "time")
        + _opt(p, "t_logic", "time", 0.0)
        + need(p, "t_machine", "time") * (1 + _opt(p, "margin", None, 0.1))
    )
    out: dict[str, Any] = {"total_time": total}
    if kind == "light_curtain":
        d = need(p, "resolution", "length") * 1e3
        if d <= 40:
            more = max(0.0, 8 * (d - 14)) / 1e3
            s = max(2.0 * total + more, 0.1)
            speed = 2.0
            if s > 0.5:
                s, speed = max(1.6 * total + more, 0.5), 1.6
        elif d <= 70:
            more, speed = 0.85, 1.6
            s = 1.6 * total + 0.85
        else:
            raise _bad("params.resolution above 70 mm: use device beams.")
    elif kind == "beams":
        more, speed = 0.85, 1.6
        s = 1.6 * total + 0.85
    elif kind == "mat":
        high = _opt(p, "height", "length", 0.0)
        if high > 1:
            raise _bad("params.height of a detection plane parallel to the floor is at most 1 m.")
        more, speed = max(1.2 - 0.4 * high, 0.85), 1.6
        s = 1.6 * total + more
    elif kind == "two_hand":
        more, speed = 0.25, 1.6
        s = max(1.6 * total + 0.25, 0.1)
    else:
        more, speed = _opt(p, "guard_opening", "length", 0.0), 1.6
        s = 1.6 * total + more
    out |= {"distance_min": s, "speed": speed, "added": more}
    text = [
        f"at least {fmt_sig(s * 1e3, 4)} mm from the danger, total time {fmt_sig(total * 1e3, 4)} ms"
    ]
    if p.get("distance") is not None:
        have = need(p, "distance", "length")
        out |= {"ok": have >= s, "time_allowed": max(0.0, (have - more) / speed)}
        text.append("the distance is enough" if out["ok"] else "TOO NEAR")
        if not out["ok"]:
            ctx.warn(
                "Too near: the hand arrives before the machine stops. Move the device, or stop faster."
            )
    _set(ctx, out, {"total_time time_allowed": "s", "distance_min added": "m", "speed": "m/s"})
    ctx.formula = (
        "S = K T + C (ISO 13855): K = 2 m/s up to 500 mm, then 1.6; C = 8 (d - 14 mm) for d <= 40 mm, 850 "
        "mm above; mats 1200 - 0.4 H; two hands 250 mm"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Measure the stopping time of the real machine, worst case, and again every year: brakes wear. Reaching "
        "over the curtain needs the tables of the standard. The risk assessment belongs to qualified people."
    )
    return out


@op(
    "pid_tuning", ("K", "T", "L", "times", "values", "step", "method", "lambda", "controller", "y0")
)
def _tuning(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if p.get("times") is not None:
        t, y = (
            np.array(p.get(k), dtype=float) if isinstance(p.get(k), list) else np.zeros(0)
            for k in ("times", "values")
        )
        if len(t) != len(y) or len(t) < 5 or np.any(np.diff(t) <= 0) or not np.all(np.isfinite(y)):
            raise _bad(
                "params.times and values: at least 5 readings of the same length, times that grow, the step at time 0."
            )
        step = need(p, "step", None, positive=False)
        start = float(y[0]) if p.get("y0") is None else need(p, "y0", None, positive=False)
        end = float(np.mean(y[-max(1, len(y) // 20) :]))
        if end == start or step == 0:
            raise _bad("The output does not move: no process to identify.")
        rise = (y - start) / (end - start)

        def reach(level: float) -> float:
            i = int(np.argmax(rise >= level))
            if i == 0:
                return float(t[0])
            return float(
                t[i - 1] + (level - rise[i - 1]) / (rise[i] - rise[i - 1]) * (t[i] - t[i - 1])
            )

        t1, t2 = reach(0.2835), reach(0.6321)
        gain, lag = (end - start) / step, 1.5 * (t2 - t1)
        dead = max(t2 - lag, 0.0)
        out |= {"K": gain, "T": lag, "L": dead}
        if abs(rise[-1] - rise[int(0.8 * len(rise))]) > 0.03:
            ctx.warn(
                "The output was still moving at the end of the test: a longer test gives a better gain."
            )
    else:
        gain, lag, dead = (
            need(p, "K", None, positive=False),
            need(p, "T", "time"),
            _opt(p, "L", "time", 0.0),
        )
        if gain == 0:
            raise _bad("params.K, the gain of the process, is not 0.")
    method = choice(p, "method", ("simc", "imc", "cohen_coon", "ziegler_nichols"), "simc")
    kind = choice(p, "controller", ("PI", "PID"), "PI")
    if dead <= 0 and method in ("cohen_coon", "ziegler_nichols"):
        raise _bad("This rule needs a dead time: use simc with lambda.")
    ratio = dead / lag
    if method in ("simc", "imc"):
        aim = (
            need(p, "lambda", "time")
            if p.get("lambda") is not None
            else max(dead, 0.1 * lag)
            if method == "simc"
            else max(lag / 2, 0.8 * dead)
        )
        out["lambda"] = aim
        if method == "simc":
            kp, ti, td = lag / (gain * (aim + dead)), min(lag, 4 * (aim + dead)), 0.0
            if kind == "PID":
                td = dead / 3
                kp, ti = (
                    (lag + dead / 3) / (gain * (aim + dead)),
                    min(lag + dead / 3, 4 * (aim + dead)),
                )
        elif kind == "PI":
            kp, ti, td = lag / (gain * (aim + dead)), lag, 0.0
        else:
            kp = (lag + dead / 2) / (gain * (aim + dead / 2))
            ti, td = lag + dead / 2, lag * dead / (2 * lag + dead)
    elif method == "cohen_coon":
        if kind == "PI":
            kp = lag / (gain * dead) * (0.9 + ratio / 12)
            ti, td = dead * (30 + 3 * ratio) / (9 + 20 * ratio), 0.0
        else:
            kp = lag / (gain * dead) * (4 / 3 + ratio / 4)
            ti, td = dead * (32 + 6 * ratio) / (13 + 8 * ratio), dead * 4 / (11 + 2 * ratio)
    elif kind == "PI":
        kp, ti, td = 0.9 * lag / (gain * dead), 3.33 * dead, 0.0
    else:
        kp, ti, td = 1.2 * lag / (gain * dead), 2 * dead, 0.5 * dead
    out |= {
        "Kp": kp,
        "Ti": ti,
        "Td": td,
        "Ki": kp / ti,
        "Kd": kp * td,
        "Tt": math.sqrt(ti * td) if td else ti / 2,
    }
    # margins of the loop with the first-order model
    w = np.logspace(-3, 3, 60001) / max(lag, dead, 1e-9)
    s = 1j * w
    loop = (
        kp
        * (1 + 1 / (ti * s) + td * s / (1 + td * s / 10))
        * gain
        * np.exp(-dead * s)
        / (1 + lag * s)
    )
    size, phase = np.abs(loop), np.unwrap(np.angle(loop))
    cross = np.nonzero((size[:-1] >= 1) & (size[1:] < 1))[0]
    if len(cross):
        out |= {
            "phase_margin": 180 + math.degrees(float(phase[cross[-1]])),
            "crossover": float(w[cross[-1]]),
        }
    turn = np.nonzero((phase[:-1] > -math.pi) & (phase[1:] <= -math.pi))[0]
    if len(turn):
        out["gain_margin"] = float(1 / size[turn[0]])
    out["sensitivity_peak"] = float((1 / np.abs(1 + loop)).max())
    if out["sensitivity_peak"] > 2:
        ctx.warn(
            "Peak of sensitivity above 2: it will overshoot and swing. A larger lambda, or half of Kp."
        )
    _set(
        ctx,
        out,
        {
            "T L lambda Ti Td Tt": "s",
            "Ki": "1/s",
            "Kd": "s",
            "crossover": "rad/s",
            "phase_margin": "deg",
        },
    )
    ctx.formula = (
        "step test: T = 1.5 (t63 - t28), L = t63 - T; SIMC Kp = T/(K (lambda + L)), Ti = min(T, 4 (lambda + "
        "L)); u = Kp (e + 1/Ti int e + Td de/dt); Tt = sqrt(Ti Td)"
    )
    ctx.formatted = sentence(
        [
            f"Kp {fmt_sig(kp, 4)}, Ti {fmt_sig(ti, 4)} s, Td {fmt_sig(td, 4)} s ({method.replace('_', '-')} {kind})",
            f"process K {fmt_sig(gain, 4)}, T {fmt_sig(lag, 4)} s, dead time {fmt_sig(dead, 4)} s; phase margin "
            f"{fmt_sig(out.get('phase_margin', 0.0), 3)} deg",
        ]
    )
    ctx.warn(
        "Kp has the unit of the output of the controller over that of the measure. Add the anti-windup (Tt), a "
        "filter on the derivative, limits. Try small steps first, with someone at the stop button."
    )
    return out
