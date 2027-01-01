"""eng_calc: stability of a crane on its supports, output stage of an audio amplifier (D195).

Formulas: moments about the tipping line with slope and wind; rated load as a share of the tipping load (0.75, or 0.85 on
outriggers, ASME B30.5); class B output stage: dissipation V I/pi, largest at a swing of 2 V/pi (data sheet of the LM3886).
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, need
from .eng_design import number, op, sentence, share, table
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_small_parts import _goes_with  # pyright: ignore[reportPrivateUsage]

_G = 9.80665


# ------------------------------------------------------------------ crane


@op(
    "crane_tipping",
    (
        "parts",
        "load",
        "radius",
        "front",
        "back",
        "rated_share",
        "tip_height",
        "slope_deg",
        "wind_force",
        "wind_height",
        "counterweight_x",
        "pad_area",
    ),
)
def _crane(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("parts")
    high = isinstance(raw, list) and bool(raw) and isinstance(raw[0], list) and len(raw[0]) == 3
    kinds = ("mass", "length", "length") if high else ("mass", "length")
    rows = table(p, "parts", kinds, '{"parts": [[800, -0.5], [120, 1.2]]}', 40)
    front, back = need(p, "front", "length"), need(p, "back", "length")
    load, radius = need(p, "load", "mass"), need(p, "radius", "length")
    part = share(p, "rated_share", 0.75)
    slope = _opt(p, "slope_deg", None, 0.0)
    if not 0 <= slope <= 15:
        raise _bad("params.slope_deg: the ground falls towards the load by 0 to 15 degrees.")
    tip = _opt(p, "tip_height", "length", 0.0)
    wind = _opt(p, "wind_force", "force", 0.0)
    _goes_with(p, "wind_force", ("wind_height",))
    up = need(p, "wind_height", "length") if wind else 0.0
    if radius <= front:
        raise _bad(
            "params.radius is inside the supports: the load cannot tip the crane forwards. radius and front are measured "
            "from the same point."
        )
    if slope and not tip:
        raise _bad("params.tip_height is needed on a slope: the load pulls at the tip of the boom.")
    masses = [(r[0], r[1], r[2] if high else 0.0) for r in rows]
    if any(m <= 0 for m, _, _ in masses):
        raise _bad("params.parts: every mass is above 0; x is negative behind the origin.")
    if slope and not high:
        raise _bad("params.parts on a slope: [mass, x, height] of every part.")
    c, s = math.cos(math.radians(slope)), math.sin(math.radians(slope))
    own = sum(m for m, _, _ in masses)
    # moments about the front line, positive when they hold the crane down
    hold = _G * sum(m * ((front - x) * c - z * s) for m, x, z in masses) - wind * up
    arm = (radius - front) * c + tip * s
    tipping = hold / (_G * arm)
    rated = part * tipping
    # level of the two lines: reactions perpendicular to the ground, load included
    total = (own + load) * _G * c
    turn = _G * sum(m * ((x + back) * c + z * s) for m, x, z in masses)
    on_front = (turn + _G * load * ((radius + back) * c + tip * s) + wind * up) / (front + back)
    empty_front = turn / (front + back)
    behind = sum(m * (x + back) for m, x, _ in masses)  # without load, level, no wind
    out: dict[str, Any] = {
        "tipping_load": tipping,
        "rated_load": rated,
        "safety": tipping / load,
        "ok": load <= rated * (1 + 1e-12) and behind > 0,
        "front_reaction": on_front,
        "back_reaction": total - on_front,
        "front_reaction_empty": empty_front,
        "corner_force": 0.85 * (own + load) * _G,
        "crane_mass": own,
    }
    text = [
        f"Tips at {fmt_sig(tipping, 4)} kg at {fmt_sig(radius, 3)} m: rated load {fmt_sig(rated, 4)} kg, "
        f"{fmt_sig(load, 4)} kg is {'good' if load <= rated * (1 + 1e-12) else 'TOO MUCH'} (safety {fmt_sig(tipping / load, 3)})"
    ]
    if hold > 0:
        # largest radius at which this load is still the rated one
        out["radius_max"] = (part * hold / (_G * load) - tip * s) / c + front
        text.append(f"{fmt_sig(load, 4)} kg up to {fmt_sig(out['radius_max'], 3)} m")
    else:
        ctx.warn("The crane falls forwards also without the load.")
    if behind <= 0:
        ctx.warn(
            "The crane falls BACKWARDS without the load: less counterweight, or supports farther back."
        )
    elif empty_front < 0.15 * own * _G * c:
        ctx.warn(
            "Without the load less than 15 % of the weight is on the front: it may fall backwards."
        )
    if p.get("counterweight_x") is not None:
        x = need(p, "counterweight_x", "length", positive=False)
        if x >= front:
            raise _bad("params.counterweight_x is behind the front line: below params.front.")
        lack = load * arm / part - hold / _G
        out["counterweight_more"] = max(0.0, lack / ((front - x) * c))
        text.append(f"counterweight to add {fmt_sig(out['counterweight_more'], 4)} kg")
    if p.get("pad_area") is not None:
        out["ground_pressure"] = out["corner_force"] / need(p, "pad_area", "area")
        text.append(f"{fmt_sig(out['ground_pressure'] / 1e3, 4)} kPa under the worst pad")
    if on_front > total:
        ctx.warn("The back supports lift: with this load the crane tips.")
    _set(
        ctx,
        out,
        {
            "tipping_load rated_load crane_mass counterweight_more": "kg",
            "front_reaction back_reaction front_reaction_empty corner_force": "N",
            "radius_max": "m",
            "ground_pressure": "Pa",
        },
    )
    ctx.formula = (
        "tipping load = [sum m ((front - x) cos s - z sin s) - wind h/g] / [(radius - front) cos s + tip sin s]; "
        "rated load = share x tipping load; reactions from the moments about the two lines"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "The load includes hook and slings. Repeat with the boom over the side, where the supports are nearer. corner_force: a "
        "rule of thumb, 85 % of everything on one pad with the boom over a corner. Shocks, a load that swings and soft ground "
        "are not in the 25 % left. Stability only: boom, slewing ring and anchors are other checks (beam_calc, bolt_group)."
    )
    return out


# ------------------------------------------------------------------ audio output stage


@op(
    "audio_amplifier",
    (
        "power",
        "rail",
        "load",
        "supply",
        "channels",
        "dropout",
        "regulation",
        "mains_rise",
        "idle_current",
        "input_level",
        "packages",
        "R_jc",
        "R_cs",
        "T_j",
        "ambient",
    ),
)
def _audio(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "supply", ("split", "single", "bridge"), "split")
    halves = 2 if kind == "bridge" else 1
    ohm = need(p, "load", "electrical_resistance")
    seen = ohm / halves  # load of one half of a bridge
    drop = number(p, "dropout", "voltage", 4.0)
    if (p.get("power") is None) == (p.get("rail") is None):
        raise _bad(
            "Give power, to find the supply, or rail (volts of ONE side under load) to find the power.",
            '{"power": 40, "load": 4}',
        )
    if p.get("power") is not None:
        peak = math.sqrt(2 * need(p, "power", "power") * ohm)
        rail = peak / halves + drop
    else:
        rail = need(p, "rail", "voltage")
        if kind == "single":
            rail /= 2  # the output rests at half the supply
        if rail <= drop:
            raise _bad("params.rail is not above params.dropout: no voltage is left for the load.")
        peak = halves * (rail - drop)
    watt = peak**2 / (2 * ohm)
    amps = peak / ohm
    sag, rise = _opt(p, "regulation", None, 0.15), _opt(p, "mains_rise", None, 0.10)
    if not (0 <= sag < 1 and 0 <= rise < 1):
        raise _bad("params.regulation and mains_rise are shares: 0.15 for 15 %.")
    rest = _opt(p, "idle_current", "current", 0.05)
    idle = rail * (1 + sag)  # a supply that is little loaded
    channels = _count(p, "channels", 1)

    def heat(swing: float, volts: float) -> float:
        """Loss of one half with a sine of this peak: what the supply gives less what the load takes, plus the idle current."""
        return 2 * volts * swing / (math.pi * seen) - swing**2 / (2 * seen) + 2 * volts * rest

    top = peak / halves
    worst = heat(min(top, 2 * idle / math.pi), idle)
    draw = halves * (2 * rail * top / (math.pi * seen) + 2 * rail * rest)
    soft = top / math.sqrt(8)  # one eighth of the power: loud music
    music = halves * heat(soft, idle)
    total = worst * halves * channels
    packages = _count(p, "packages", halves)
    limit, room = celsius(p, "T_j", 125.0), celsius(p, "ambient", 40.0)
    path = number(p, "R_jc", "thermal_resistance", 1.0) + number(
        p, "R_cs", "thermal_resistance", 0.2
    )
    sink = (limit - room - worst * halves / packages * path) / total
    sides = 2 if kind == "single" else 1  # a single supply is the sum of the two sides
    out: dict[str, Any] = {
        "power": watt,
        "peak_voltage": peak,
        "peak_current": amps,
        "rail": rail * sides,
        "rail_idle": idle * sides,
        "rail_max": idle * (1 + rise) * sides,
        "efficiency": watt / draw,
        "supply_power": draw * channels,
        "supply_power_music": (music + watt / 8) * channels,
        "rail_current": amps / math.pi * halves * channels,
        "heat_max": total,
        "heat_music": music * channels,
        "heatsink_needed": sink,
        "ok": sink > 0,
    }
    mark = "" if kind == "single" else "+/-"
    text = [
        f"{fmt_sig(watt, 4)} W on {fmt_sig(ohm, 3)} ohm: {fmt_sig(peak, 4)} V and {fmt_sig(amps, 4)} A peak",
        f"supply {mark}{fmt_sig(out['rail'], 4)} V under load, up to {mark}{fmt_sig(out['rail_max'], 4)} V without load",
        f"heat up to {fmt_sig(total, 4)} W",
        f"heat sink of {fmt_sig(sink, 3)} K/W or less"
        if sink > 0
        else "NO heat sink is enough: more packages, a lower supply or a higher load",
    ]
    if p.get("input_level") is not None:
        out["gain"] = peak / math.sqrt(2) / need(p, "input_level", "voltage")
        text.append(f"gain {fmt_sig(out['gain'], 4)}")
    _set(
        ctx,
        out,
        {
            "power supply_power supply_power_music heat_max heat_music": "W",
            "peak_voltage rail rail_idle rail_max": "V",
            "peak_current rail_current": "A",
            "heatsink_needed": "K/W",
        },
    )
    ctx.formula = (
        "Vp = sqrt(2 P R); rail = Vp + dropout; heat = 2 V Vp/(pi R) - Vp^2/(2 R), largest 2 V^2/(pi^2 R) at Vp = 2 V/pi; heat "
        "sink = (Tj - Ta - heat (Rjc + Rcs)/packages)/total heat"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Class AB with a sine on a resistor. A loudspeaker falls below its nominal ohms and its phase adds heat: "
        "check the safe area of the data sheet with 60 to 70 % of the load. rail_max must stay below the limit of chip and "
        "capacitors. Typical values when missing: dropout 4 V, supply 15 % higher without load, mains 10 % high."
    )
    if kind == "single":
        ctx.warn("A single supply needs a capacitor in series with the loudspeaker: 1/(2 pi f R).")
    return out
