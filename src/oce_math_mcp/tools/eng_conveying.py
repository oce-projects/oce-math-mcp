"""eng_calc: machines that move goods and people (D208): belt, screw, roller and pneumatic conveyors, lifts, cranes, trains."""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt

_G = 9.80665


def _say(ok: bool) -> str:
    return "good" if ok else "NOT enough"


@op(
    "belt_conveyor",
    (
        *(
            "flow",
            "v",
            "length",
            "lift",
            "density",
            "width",
            "trough_deg",
            "surcharge_deg",
            "belt_mass",
            "roller_mass",
            "friction",
        ),
        *(
            "resistance_factor",
            "roller_length",
            "wrap_deg",
            "drive_friction",
            "idler_pitch",
            "sag",
            "efficiency",
            "belt_strength",
            "safety",
        ),
    ),
)
def _belt(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    flow, v, long = (
        need(p, "flow", "mass_flow_rate"),
        need(p, "v", "velocity"),
        need(p, "length", "length"),
    )
    rise = need(p, "lift", "length", positive=False) if p.get("lift") is not None else 0.0
    rho, wide = need(p, "density", "density"), need(p, "width", "length")
    tilt, heap = (
        math.radians(_opt(p, "trough_deg", None, 30.0)),
        math.radians(_opt(p, "surcharge_deg", None, 15.0)),
    )
    if abs(rise) >= long or not 0 <= tilt < math.radians(60) or not 0 <= heap < math.radians(40):
        raise _bad("params: lift below length, trough_deg 0 to 60, surcharge_deg 0 to 40.")
    belt, rollers = (
        _opt(p, "belt_mass", "linear_mass", 12 * wide),
        _opt(p, "roller_mass", "linear_mass", 18 * wide),
    )
    f = number(p, "friction", None, 0.02)
    # section of the heap on three equal rollers, over the part of the belt that is used
    used = 0.9 * wide - 0.05
    if used <= 0:
        raise _bad("params.width: 0.3 m or more.")
    bottom = min(_opt(p, "roller_length", "length", 0.38 * wide), used)
    side = (used - bottom) / 2
    top = bottom + 2 * side * math.cos(tilt)
    slope = math.asin(rise / long)
    # uphill only the heap above the edges gets lower (DIN 22101)
    c2, h2 = math.cos(slope) ** 2, math.cos(heap) ** 2
    lower = math.sqrt(max(0.0, (c2 - h2) / (1 - h2))) if heap > 0 else 0.0
    area = (bottom + top) / 2 * side * math.sin(tilt) + lower * top**2 * math.tan(heap) / 6
    most = area * rho * v
    load = flow / v
    flat = long * math.cos(slope)
    factor = number(p, "resistance_factor", None, 1 + 90 / max(long, 80.0))
    main = f * long * _G * (rollers + (2 * belt + load) * math.cos(slope))
    pull = factor * main + load * _G * rise
    feed = flow * v
    drive = pull + (feed if long < 80 else 0.0)
    grip = math.exp(
        number(p, "drive_friction", None, 0.3) * math.radians(_opt(p, "wrap_deg", None, 200.0))
    )
    pitch, sag = _opt(p, "idler_pitch", "length", 1.2), share(p, "sag", 0.02)
    by_grip = abs(drive) * 1.5 / (grip - 1)
    by_sag = pitch * (belt + load) * _G / (8 * sag)
    slack = max(by_grip, by_sag)
    tight = abs(drive) + slack
    power = drive * v
    eta = share(p, "efficiency", 0.9)
    motor = power / eta if power > 0 else power * eta
    out: dict[str, Any] = {
        "section": area,
        "flow_max": most,
        "filling": flow / most,
        "load_per_metre": load,
        "drive_force": drive,
        "power": power,
        "motor_power": motor,
        "slack_tension": slack,
        "tight_tension": tight,
        "belt_pull_per_width": tight / wide,
        "axis_force": tight + slack,
    }
    fine = flow <= most
    words = [
        f"the belt carries up to {fmt_sig(most * 3.6, 4)} t/h, it is {fmt_sig(100 * flow / most, 3)} % full: "
        f"{_say(fine)}",
        f"{fmt_sig(drive, 4)} N on the drum, motor of {fmt_sig(motor / 1e3, 3)} kW",
        f"belt pulled with {fmt_sig(tight, 4)} N, {fmt_sig(slack, 4)} N on the slack side, "
        f"{fmt_sig(tight / wide / 1e3, 3)} N/mm",
    ]
    if p.get("belt_strength") is not None:
        out["belt_safety"] = need(p, "belt_strength", "stiffness") / (tight / wide)
        good = out["belt_safety"] >= number(p, "safety", None, 8.0)
        fine &= good
        words.append(f"safety of the belt {fmt_sig(out['belt_safety'], 3)}: {_say(good)}")
    if rise and math.tan(abs(slope)) > math.tan(math.radians(18)):
        fine = False
        words.append("steeper than 18 degrees most goods slide back: a belt with cleats")
    if drive < 0:
        words.append("it runs down by itself: a brake")
    out |= {"horizontal_length": flat, "ok": fine}
    _set(
        ctx,
        out,
        {
            "section": "m2",
            "flow_max": "kg/s",
            "load_per_metre": "kg/m",
            "drive_force slack_tension tight_tension axis_force": "N",
            "power motor_power": "W",
            "belt_pull_per_width": "N/m",
            "horizontal_length": "m",
        },
    )
    ctx.formula = (
        "F = C f L g (rollers + (2 belt + load) cos a) + load g H; T2 >= 1.5 F/(e^(mu w) - 1) and pitch "
        "(belt + load) g/(8 sag); "
        "P = F v"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "friction 0.02 for good rollers, 0.03 and more for dirty ones; C 1 + 90/L is near the usual table "
        "for more than 80 m. Starting pulls 1.3 to 1.6 "
        "times more. belt_mass and roller_mass (both sides) for a metre, from the makers: here 12 and 18 "
        "kg/m2 of width."
    )
    return out


@op(
    "screw_conveyor",
    (
        "flow",
        "density",
        "D",
        "pitch",
        "n",
        "filling",
        "length",
        "lift",
        "resistance",
        "efficiency",
        "speed_factor",
    ),
)
def _screw(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rho, d = need(p, "density", "density"), need(p, "D", "length")
    pitch, fill = _opt(p, "pitch", "length", d), share(p, "filling", 0.3)
    n = need(p, "n", "angular_velocity") / (2 * math.pi)
    long = need(p, "length", "length")
    rise = need(p, "lift", "length", positive=False) if p.get("lift") is not None else 0.0
    if abs(rise) > long:
        raise _bad("params.lift is at most length.")
    lean = math.degrees(math.asin(rise / long))
    less = max(0.0, 1 - 0.02 * max(lean, 0.0))  # a screw uphill carries about 2 % less a degree
    most = fill * math.pi / 4 * d * d * pitch * n * rho * less
    flow = need(p, "flow", "mass_flow_rate") if p.get("flow") is not None else most
    drag = number(p, "resistance", None, 2.5)
    power = max(0.0, flow * _G * (drag * long + rise)) + d * long / 20 * 1e3
    eta = share(p, "efficiency", 0.85)
    torque = power / (2 * math.pi * n)
    fast = math.pi * d * n
    critical = number(p, "speed_factor", None, 45.0) / math.sqrt(d) / 60
    fine = flow <= most * (1 + 1e-9) and n <= critical and lean <= 20
    out: dict[str, Any] = {
        "flow_max": most,
        "power": power,
        "motor_power": power / eta,
        "torque": torque,
        "goods_speed": pitch * n * less,
        "tip_speed": fast,
        "n_max": critical * 2 * math.pi,
        "ok": fine,
    }
    words = [
        f"{fmt_sig(most * 3.6, 4)} t/h at {fmt_sig(60 * n, 3)} rpm with {fmt_sig(100 * fill, 3)} % of filling",
        f"{fmt_sig(power / 1e3, 3)} kW on the screw, {fmt_sig(torque, 4)} N m, motor "
        f"{fmt_sig(power / eta / 1e3, 3)} kW",
        f"at most {fmt_sig(60 * critical, 3)} rpm, above it throws the goods: " + _say(fine),
    ]
    _set(
        ctx,
        out,
        {
            "flow_max": "kg/s",
            "power motor_power": "W",
            "torque": "N m",
            "goods_speed tip_speed": "m/s",
            "n_max": "rad/s",
        },
    )
    ctx.formula = (
        "Q = filling pi/4 D^2 pitch n rho; P = Q g (resistance L + H) + D L/20 (kW, m); "
        "largest speed 45/sqrt(D) rpm"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "resistance 1.9 for grain and flour, 2 to 2.5 for coal and cement, 3 to 4 for sand, ash and gravel. "
        "speed_factor 60 light goods, 45 usual, 30 abrasive ones. filling 0.45 easy, 0.3 usual, 0.15 abrasive "
        "goods. Above 20 degrees or 6 m without a middle bearing ask the maker. The torque when it is jammed "
        "is 2 to 3 times more."
    )
    return out


@op(
    "roller_conveyor",
    (
        *(
            "item_mass",
            "item_length",
            "length",
            "spacing",
            "roller_pitch",
            "roller_d",
            "axle_d",
            "roller_mass",
            "v",
            "slope_deg",
        ),
        *("rolling_arm", "bearing_friction", "roller_load_max", "efficiency"),
    ),
)
def _rollers(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mass, size = need(p, "item_mass", "mass"), need(p, "item_length", "length")
    pitch, d = need(p, "roller_pitch", "length"), need(p, "roller_d", "length")
    axle, own = _opt(p, "axle_d", "length", 0.25 * d), _opt(p, "roller_mass", "mass", 0.0)
    arm, mu = _opt(p, "rolling_arm", "length", 0.5e-3), number(p, "bearing_friction", None, 0.01)
    under = math.floor(size / pitch + 1e-9)
    if under < 1:
        raise _bad("params.roller_pitch is larger than the item.")
    on_roller = mass * _G / min(under, 3)  # an uneven bottom rests on few rollers
    drag = mass * _G * (2 * arm + mu * axle) / d + under * own * _G * mu * axle / d
    slope = math.degrees(math.atan(drag / (mass * _G)))
    out: dict[str, Any] = {
        "rollers_under": under,
        "roller_load": on_roller,
        "drag": drag,
        "slope_needed_deg": slope,
    }
    fine = under >= 3
    words = [
        f"{under} rollers under each item: {'good' if fine else 'it TIPS, three at least'}; up to "
        f"{fmt_sig(on_roller, 4)} N on a roller",
        f"{fmt_sig(drag, 3)} N to push it, it moves by itself from {fmt_sig(slope, 3)} degrees",
    ]
    if p.get("roller_load_max") is not None:
        good = on_roller <= need(p, "roller_load_max", "force")
        fine &= good
        words.append(f"rollers {_say(good)}")
    if p.get("slope_deg") is not None:
        tilt = math.radians(need(p, "slope_deg", None))
        speed_up = _G * (math.sin(tilt) - drag / (mass * _G) * math.cos(tilt))
        # starting a roller takes energy from each item that arrives
        turning = own * 0.8 / pitch
        out["acceleration"] = speed_up
        if speed_up <= 0:
            fine = False
            words.append("on this slope it does NOT move")
        elif own:
            out["speed_final"] = math.sqrt(mass * speed_up / turning)
            words.append(f"items one by one settle near {fmt_sig(out['speed_final'], 3)} m/s")
    if p.get("v") is not None:
        long, every = need(p, "length", "length"), _opt(p, "spacing", "length", size)
        if every < size:
            raise _bad(
                "params.spacing, from the head of an item to the next, is not below item_length."
            )
        items = long / every
        rolls = long / pitch
        pull = items * mass * _G * (2 * arm + mu * axle) / d + rolls * own * _G * mu * axle / d
        v = need(p, "v", "velocity")
        out |= {
            "items_per_hour": 3600 * v / every,
            "drive_force": pull,
            "motor_power": pull * v / share(p, "efficiency", 0.7),
        }
        words.append(
            f"driven: {fmt_sig(out['items_per_hour'], 4)} items an hour, {fmt_sig(pull, 4)} N, motor "
            f"{fmt_sig(out['motor_power'], 3)} W"
        )
    out["ok"] = fine
    _set(
        ctx,
        out,
        {
            "roller_load drag drive_force": "N",
            "slope_needed_deg": "deg",
            "acceleration": "m/s2",
            "speed_final": "m/s",
            "motor_power": "W",
        },
    )
    ctx.formula = (
        "drag = m g (2 f + mu d)/D + rollers; slope = atan(drag/(m g)); driven P = F v/efficiency"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "rolling_arm 0.1 mm steel, 0.5 mm plastic boxes, 1.2 mm cardboard, 2 mm and more wood. Three rollers "
        "always under the shortest item. Long slopes "
        "need brake rollers. speed_final is an estimate for items that follow each other."
    )
    return out


@op(
    "pneumatic_conveying",
    (
        *(
            "flow",
            "D",
            "length",
            "lift",
            "bends",
            "particle_d",
            "particle_density",
            "air_velocity",
            "pressure",
            "T",
            "wall_friction",
        ),
        *("solid_friction", "margin", "fan_efficiency"),
    ),
)
def _pneumatic(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    flow, d = need(p, "flow", "mass_flow_rate"), need(p, "D", "length")
    long = need(p, "length", "length")
    rise = _opt(p, "lift", "length", 0.0)
    grain, rhos = need(p, "particle_d", "length"), need(p, "particle_density", "density")
    t = number(p, "T", None, 20.0) + 273.15
    end = _opt(p, "pressure", "pressure", 101_325.0)
    rho, nu = end / (287.05 * t), 1.5e-5
    area = math.pi * d * d / 4
    # saltation speed in a level pipe (Rizk): load = 10^-delta Fr^chi, with the load itself flow/(rho A v)
    delta, chi = 1440 * grain + 1.96, 1100 * grain + 2.5
    settle = (flow * 10**delta * (_G * d) ** (chi / 2) / (rho * area)) ** (1 / (chi + 1))
    v = (
        need(p, "air_velocity", "velocity")
        if p.get("air_velocity") is not None
        else number(p, "margin", None, 1.3) * settle
    )
    air = rho * area * v
    ratio = flow / air
    fall = math.sqrt(
        4 * grain * _G * (rhos - rho) / (3 * 0.44 * rho)
    )  # large grains, constant drag
    small = grain**2 * (rhos - rho) * _G / (18 * rho * nu)
    fall = min(fall, small)
    speed = max(v - fall, 0.2 * v)
    re = v * d / nu
    lam = number(p, "wall_friction", None, 0.316 / re**0.25)
    solid = number(p, "solid_friction", None, 0.005)
    turns = _count(p, "bends", 60) if p.get("bends") is not None else 0
    head = rho * v * v / 2
    parts = {
        "air": lam * (long + rise) / d * head,
        "solids": ratio * solid * (long + rise) / d * head,
        "lift": (rho + flow / (area * speed)) * _G * rise,
        "acceleration": flow / area * speed,
        "bends": turns * (0.3 * head + 0.5 * flow / area * speed),
    }
    total = sum(parts.values())
    fine = v >= settle and ratio <= 15
    out: dict[str, Any] = {
        "saltation_velocity": settle,
        "air_velocity": v,
        "air_flow": area * v,
        "load_ratio": ratio,
        "settling_velocity": fall,
        "solid_velocity": speed,
        "pressure_drop": total,
        "drops": parts,
        "blower_power": area * v * total / share(p, "fan_efficiency", 0.6),
        "ok": fine,
    }
    words = [
        f"in a level pipe the goods settle below {fmt_sig(settle, 3)} m/s; air at {fmt_sig(v, 3)} m/s, "
        f"{fmt_sig(area * v * 3600, 4)} m3/h: {_say(v >= settle)}",
        f"{fmt_sig(ratio, 3)} kg of goods for a kg of air, {fmt_sig(total / 1e3, 3)} kPa, blower "
        f"{fmt_sig(out['blower_power'] / 1e3, 3)} kW",
    ]
    if ratio > 15:
        words.append("too dense for this calculation: dense phase is another system")
    _set(
        ctx,
        out,
        {
            "saltation_velocity air_velocity settling_velocity solid_velocity": "m/s",
            "air_flow": "m3/s",
            "pressure_drop": "Pa",
            "blower_power": "W",
        },
    )
    ctx.formula = (
        "load = 10^-(1.44 d + 1.96) Fr^(1.1 d + 2.5) (Rizk, d in mm); "
        "dp = friction of air and goods + lift + acceleration + bends"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Thin phase, air taken as constant along the pipe: for more than 20 kPa compute it in pieces. "
        "solid_friction 0.002 to 0.01 changes with goods and "
        "pipe: a trial is usual. drops in Pa. Fine dust in air explodes: ATEX rules, earthed pipes, no sparks."
    )
    return out


@op(
    "lift_hoist",
    (
        *(
            "car_mass",
            "load",
            "balance",
            "v",
            "travel",
            "rope_mass",
            "ropes",
            "rope_force",
            "wrap_deg",
            "groove_friction",
            "sheave_d",
        ),
        *("roping", "efficiency", "a", "friction_share"),
    ),
)
def _lift(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    car, load, v = need(p, "car_mass", "mass"), need(p, "load", "mass"), need(p, "v", "velocity")
    share_ = share(p, "balance", 0.5)
    counter = car + share_ * load
    run, rope = _opt(p, "travel", "length", 0.0), _opt(p, "rope_mass", "linear_mass", 0.0)
    a = _opt(p, "a", "acceleration", 0.5)
    times = {"1:1": 1, "2:1": 2}[choice(p, "roping", ("1:1", "2:1"), "1:1")]
    hang = rope * run  # all ropes, on the side of the car when it is down
    grip = math.exp(
        number(p, "groove_friction", None, 0.2) * math.radians(_opt(p, "wrap_deg", None, 160.0))
    )
    cases = {
        "loading 125 % below": ((car + 1.25 * load + hang) * _G, counter * _G),
        "braking full, going down": ((car + load + hang) * (_G + a), counter * (_G - a)),
        "braking empty, going up": ((counter + hang) * (_G + a), car * (_G - a)),
    }
    rows = [{"case": k, "ratio": x / y, "ok": x / y <= grip} for k, (x, y) in cases.items()]
    worst = max(r["ratio"] for r in rows)
    still = (1 - share_) * load * _G
    eta = share(p, "efficiency", 0.8)
    loss = 1 + share(p, "friction_share", 0.05)
    power = still * v * loss / eta
    start = (still + (car + load + counter + hang) * a) * v * loss / eta
    fine = worst <= grip
    out: dict[str, Any] = {
        "counterweight": counter,
        "traction_limit": grip,
        "cases": rows,
        "motor_power": power,
        "power_start": start,
        "travel_time": run / v + v / a if run else None,
    }
    words = [
        f"counterweight {fmt_sig(counter, 4)} kg, motor {fmt_sig(power / 1e3, 3)} kW, "
        f"{fmt_sig(start / 1e3, 3)} kW at the start",
        f"the ropes pull {fmt_sig(worst, 3)} to 1 at the worst, the sheave holds {fmt_sig(grip, 3)}: "
        f"{'good' if fine else 'they SLIP'}",
    ]
    if p.get("sheave_d") is not None:
        sheave = need(p, "sheave_d", "length")
        out |= {
            "sheave_speed": 2 * times * v / sheave,
            "sheave_torque": still * loss / times * sheave / 2,
        }
        words.append(
            f"sheave at {fmt_sig(out['sheave_speed'] * 30 / math.pi, 3)} rpm, {fmt_sig(out['sheave_torque'], 4)} N m"
        )
    if p.get("ropes") is not None:
        count = _count(p, "ropes", 20)
        out["rope_safety"] = (
            count * times * need(p, "rope_force", "force") / ((car + load + hang) * _G)
        )
        good = out["rope_safety"] >= 12 and count >= 2
        fine &= good
        words.append(
            f"safety of the ropes {fmt_sig(out['rope_safety'], 3)}, 12 or more: {_say(good)}"
        )
    out["ok"] = fine
    _set(
        ctx,
        out,
        {
            "counterweight": "kg",
            "motor_power power_start": "W",
            "travel_time": "s",
            "sheave_speed": "rad/s",
            "sheave_torque": "N m",
        },
    )
    ctx.formula = "counterweight = car + balance load; T1/T2 <= e^(f w); P = (1 - balance) load g v (1 + friction)/efficiency"
    ctx.formatted = sentence(words)
    ctx.warn(
        "groove_friction of the rope in its groove (round groove with undercut 0.15 to 0.25, it falls with "
        "speed). A lift for people is built by certified "
        "firms to EN 81-20 and EN 81-50: safety gear, buffers, doors and door zones are not here. This is a first size."
    )
    return out


@op(
    "crane_drives",
    (
        *(
            "load",
            "hook_mass",
            "v_hoist",
            "falls",
            "reeving_efficiency",
            "drum_d",
            "efficiency",
            "crane_mass",
            "v_travel",
            "wheels",
            "driven",
            "wheel_d",
        ),
        *(
            "axle_d",
            "rolling_arm",
            "bearing_friction",
            "flange_factor",
            "slope",
            "a",
            "wind_force",
            "adhesion",
            "rail_width",
            "pressure_max",
        ),
    ),
)
def _crane(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    load, hook = need(p, "load", "mass"), _opt(p, "hook_mass", "mass", 0.0)
    out: dict[str, Any] = {}
    words: list[str] = []
    fine = True
    eta = share(p, "efficiency", 0.85)
    if p.get("v_hoist") is not None:
        v = need(p, "v_hoist", "velocity")
        falls = _count(p, "falls", 24) if p.get("falls") is not None else 1
        weight = (load + hook) * _G
        out |= {
            "hoist_power": weight * v / eta,
            "rope_pull": weight / (falls * share(p, "reeving_efficiency", 0.95)),
            "rope_speed": falls * v,
        }
        words.append(
            f"hoist {fmt_sig(out['hoist_power'] / 1e3, 3)} kW, {fmt_sig(out['rope_pull'] / 1e3, 3)} kN in the "
            f"rope at {fmt_sig(falls * v, 3)} m/s"
        )
        if p.get("drum_d") is not None:
            drum = need(p, "drum_d", "length")
            out |= {
                "drum_torque": out["rope_pull"] * drum / 2,
                "drum_speed": 2 * falls * v / drum,
                "brake_torque": 1.5 * weight / falls * drum / 2,
            }
            words.append(
                f"drum {fmt_sig(out['drum_torque'], 4)} N m at {fmt_sig(out['drum_speed'] * 30 / math.pi, 3)} rpm"
            )
    if p.get("v_travel") is not None:
        mass, v, d = (
            need(p, "crane_mass", "mass"),
            need(p, "v_travel", "velocity"),
            need(p, "wheel_d", "length"),
        )
        wheels = _count(p, "wheels", 64)
        driven = _count(p, "driven", 64)
        if driven > wheels:
            raise _bad("params.driven is at most wheels.")
        axle, arm = _opt(p, "axle_d", "length", 0.2 * d), _opt(p, "rolling_arm", "length", 0.5e-3)
        mu, beta = number(p, "bearing_friction", None, 0.01), number(p, "flange_factor", None, 1.5)
        a = _opt(p, "a", "acceleration", 0.1)
        whole = (mass + load + hook) * _G
        roll = whole * (mu * axle + 2 * arm) / d * beta
        steady = (
            roll + whole * number(p, "slope", None, 0.002) + _opt(p, "wind_force", "force", 0.0)
        )
        quick = steady + (mass + load + hook) * a * 1.15
        # without load the driven wheels press least
        grip = number(p, "adhesion", None, 0.12) * mass * _G * driven / wheels
        empty = mass * _G * ((mu * axle + 2 * arm) / d * beta) + mass * a * 1.15
        good = grip >= empty
        fine &= good
        out |= {
            "travel_force": steady,
            "start_force": quick,
            "travel_power": steady * v / eta,
            "start_power": quick * v / eta,
            "grip_safety": grip / empty,
            "start_time": v / a,
        }
        words.append(
            f"travel {fmt_sig(steady * v / eta / 1e3, 3)} kW steady, {fmt_sig(quick * v / eta / 1e3, 3)} kW at "
            "the start; "
            f"wheels {'hold' if good else 'SLIP'} when it starts empty, safety {fmt_sig(grip / empty, 3)}"
        )
        if p.get("rail_width") is not None:
            # load against one side: twice the mean on a wheel
            most = (mass / wheels + 2 * (load + hook) / wheels) * _G
            press = 0.418 * math.sqrt(most * 210e9 / (need(p, "rail_width", "length") * d / 2))
            out |= {"wheel_load": most, "rail_pressure": press}
            good = (
                press <= need(p, "pressure_max", "pressure")
                if p.get("pressure_max") is not None
                else True
            )
            fine &= good
            words.append(
                f"{fmt_sig(most / 1e3, 3)} kN on a wheel, {fmt_sig(press / 1e6, 3)} MPa on the rail: {_say(good)}"
            )
    if not out:
        raise _bad("Give v_hoist, or v_travel with crane_mass, wheels, driven and wheel_d.")
    out["ok"] = fine
    _set(
        ctx,
        out,
        {
            "hoist_power travel_power start_power": "W",
            "rope_pull travel_force start_force wheel_load": "N",
            "rope_speed": "m/s",
            "drum_torque brake_torque": "N m",
            "drum_speed": "rad/s",
            "start_time": "s",
            "rail_pressure": "Pa",
        },
    )
    ctx.formula = (
        "hoist P = m g v/eta; travel F = m g ((mu d + 2 f)/D flange + slope) + wind + 1.15 m a; grip on the "
        "driven wheels; "
        "p = 0.418 sqrt(F E/(b r))"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "For a first choice of motors. Class of the hoist by hours and loads (FEM 9.511, ISO 4301), ropes "
        "with rope_drum, tipping with crane_tipping. "
        "wheel_load with the load near one side: twice its mean. A crane is marked and tested by who builds it."
    )
    return out


@op(
    "train_run",
    (
        "mass",
        "v",
        "gradient",
        "curve_radius",
        "A",
        "B",
        "C",
        "a",
        "driven_mass",
        "adhesion",
        "efficiency",
        "rotating",
    ),
)
def _train(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mass, v = need(p, "mass", "mass"), need(p, "v", "velocity")
    km = v * 3.6
    weight = mass * _G
    roll = (
        weight
        * (
            number(p, "A", None, 1.5)
            + number(p, "B", None, 0.006) * km
            + number(p, "C", None, 2.5e-4) * km * km
        )
        / 1000
    )
    up = weight * (
        need(p, "gradient", None, positive=False) / 1000 if p.get("gradient") is not None else 0.0
    )
    bend = 0.0
    if p.get("curve_radius") is not None:
        r = need(p, "curve_radius", "length")
        if r <= 60:
            raise _bad("params.curve_radius: above 60 m, tramways have other formulas.")
        bend = weight * (650 / (r - 55) if r >= 300 else 500 / (r - 30)) / 1000
    a = _opt(p, "a", "acceleration", 0.0)
    force = roll + up + bend + mass * number(p, "rotating", None, 1.1) * a
    out: dict[str, Any] = {
        "rolling_force": roll,
        "gradient_force": up,
        "curve_force": bend,
        "tractive_force": force,
        "power": force * v / share(p, "efficiency", 0.85),
        "adhesion": number(p, "adhesion", None, 7.5 / (km + 44) + 0.161),
    }
    fine = True
    words = [
        f"{fmt_sig(force / 1e3, 4)} kN to pull it at {fmt_sig(km, 3)} km/h, {fmt_sig(out['power'] / 1e3, 4)} kW"
    ]
    if p.get("driven_mass") is not None:
        most = out["adhesion"] * need(p, "driven_mass", "mass") * _G
        out["force_by_adhesion"] = most
        fine = force <= most
        words.append(
            f"the wheels hold {fmt_sig(most / 1e3, 4)} kN on a dry rail: {'good' if fine else 'they SLIP'}"
        )
    out["ok"] = fine
    _set(
        ctx,
        out,
        {
            "rolling_force gradient_force curve_force tractive_force force_by_adhesion": "N",
            "power": "W",
        },
    )
    ctx.formula = (
        "r = A + B v + C v^2 (N/kN, km/h) + gradient (per mille) + 650/(R - 55); "
        "adhesion 7.5/(v + 44) + 0.161 (Curtius and Kniffler)"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "A, B, C of this train from its maker: 1.5, 0.006 and 0.00025 are of a usual passenger train. "
        "gradient in per mille, positive uphill. Wet or leafy "
        "rails hold half. Below 300 m of radius 500/(R - 30)."
    )
    return out
