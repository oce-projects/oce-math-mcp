"""eng_calc: machine axes of a small milling machine or of a 3D printer, level 25 (D178).

Formulas: cutting force of Kienzle with the mean chip of peripheral milling; beam in bending and torsion for the gantry; loads
of four carriages from the equilibrium of forces and moments, life of a ball guide; torque and speed of a stepper on a screw or
on a belt, with the current limited by the supply voltage and by the inductance.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, integer, need
from .eng_design import number, op, sentence, share
from .eng_llm import _bad, _opt

# specific cutting force for a chip of 1 mm x 1 mm (N/mm2) and exponent: usual values of the tables of machining
_KC = {
    "aluminium": (700.0, 0.25),
    "brass": (780.0, 0.18),
    "steel": (1700.0, 0.25),
    "stainless": (2100.0, 0.25),
    "plastic": (150.0, 0.20),
    "hardwood": (60.0, 0.30),
}


@op(
    "milling_force",
    (
        "material",
        "tool_d",
        "teeth",
        "n",
        "feed",
        "feed_per_tooth",
        "depth",
        "width",
        "kc11",
        "mc",
        "efficiency",
        "runout",
    ),
)
def _milling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "material", tuple(_KC), "aluminium")
    kc, m = _KC[kind]
    kc, m = number(p, "kc11", None, kc), number(p, "mc", None, m)
    d, z = need(p, "tool_d", "length") * 1e3, integer(p, "teeth")
    rev = need(p, "n", "angular_velocity") / (2 * math.pi)
    if (p.get("feed") is None) == (p.get("feed_per_tooth") is None):
        raise _bad(
            "Give feed (speed of the table) or feed_per_tooth.",
            '{"material": "aluminium", "tool_d": [6, "mm"], "teeth": 2, "n": [18000, "rpm"], "feed": [1200, "mm/min"], "depth": '
            '[2, "mm"], "width": [3, "mm"]}',
        )
    fz = (
        need(p, "feed_per_tooth", "length") * 1e3
        if p.get("feed_per_tooth") is not None
        else need(p, "feed", "velocity") * 1e3 / rev / z
    )
    ap, ae = need(p, "depth", "length") * 1e3, need(p, "width", "length") * 1e3
    if ae > d:
        raise _bad("params.width, the width of the cut, is at most the diameter of the tool.")
    arc = math.acos(1 - 2 * ae / d)
    chip = fz * 2 * ae / d / arc  # mean thickness
    one = kc * ap * chip ** (1 - m)
    engaged = z * arc / (2 * math.pi)
    removal = ap * ae * fz * z * rev  # mm3/s
    mean = one * engaged
    power = mean * math.pi * d / 1000 * rev
    peak = (
        one
        * max(1.0, math.ceil(engaged - 1e-9))
        * (fz / chip * math.sin(min(arc, math.pi / 2))) ** (1 - m)
    )
    out = {
        "feed_per_tooth": fz / 1e3,
        "cutting_speed": math.pi * d / 1000 * rev,
        "feed": fz * z * rev / 1e3,
        "chip_thickness": chip / 1e3,
        "force_mean": mean,
        "force_peak": peak,
        "power": power,
        "spindle_power": power / share(p, "efficiency", 0.8),
        "torque": power / (2 * math.pi * rev),
        "removal_rate": removal * 1e-9,
    }
    ctx.units = {
        "feed_per_tooth": "m",
        "cutting_speed": "m/s",
        "feed": "m/s",
        "chip_thickness": "m",
        "force_mean": "N",
        "force_peak": "N",
        "power": "W",
        "spindle_power": "W",
        "torque": "N*m",
        "removal_rate": "m3/s",
    }
    ctx.formula = (
        "F = kc11 b h^(1 - mc), mean chip h = fz 2 ae / (D phi), phi = acos(1 - 2 ae / D); P = F vc"
    )
    ctx.formatted = (
        f"{fmt_sig(fz, 3)} mm for each tooth at {fmt_sig(out['cutting_speed'] * 60, 4)} m/min: force {fmt_sig(mean, 3)} "
        "N on average and "
        f"{fmt_sig(peak, 3)} N at the peak, {fmt_sig(power, 3)} W at the tool, {fmt_sig(out['spindle_power'], 3)} W "
        "from the spindle, "
        f"{fmt_sig(removal * 60 / 1e3, 3)} cm3/min."
    )
    slip = _opt(p, "runout", "length", 0.0) * 1e3
    if slip > 0.5 * fz:
        ctx.warn(
            "The runout is more than half of the feed of a tooth: one edge does all the work and breaks."
        )
    if chip < 0.005:
        ctx.warn(
            "Mean chip below 0.005 mm: the edge rubs instead of cutting. More feed or fewer turns."
        )
    ctx.warn(
        "Usual values of the material: hardness, wear and shape of the edge change the force by about a third. Take twice the "
        "peak for the machine."
    )
    return out


@op(
    "gantry_stiffness",
    (
        "force",
        "span",
        "E",
        "G",
        "I",
        "J",
        "offset",
        "ends",
        "rail_stiffness",
        "column_stiffness",
        "limit",
    ),
)
def _gantry(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f, span = need(p, "force", "force"), need(p, "span", "length")
    e = number(p, "E", "pressure", 70e9)
    g = number(p, "G", "pressure", e / 2.6)
    inertia = need(p, "I", "area_moment")
    fixed = choice(p, "ends", ("fixed", "hinged"), "hinged") == "fixed"
    bend = f * span**3 / ((192 if fixed else 48) * e * inertia)
    arm = _opt(p, "offset", "length", 0.0)
    twist = 0.0
    if arm:
        if p.get("J") is None:
            raise _bad(
                "With offset, the distance of the tool below the axis of the beam, params.J (torsion constant) is needed: for a "
                "closed tube 4 A^2 t / perimeter, for an open profile it is tiny."
            )
        twist = f * arm * span / 4 / (g * need(p, "J", "area_moment")) * arm
    parts_ = {"bending": bend, "torsion": twist}
    for key, name in (("rail_stiffness", "rails"), ("column_stiffness", "columns")):
        if p.get(key) is not None:
            parts_[name] = f / need(p, key, "stiffness")
    total = sum(parts_.values())
    limit = number(p, "limit", "length", 0.05e-3)
    out: dict[str, Any] = {
        "deflection": total,
        "stiffness": f / total,
        "parts": parts_,
        "weakest": max(parts_, key=lambda k: parts_[k]),
        "ok": bool(total <= limit),
        "largest_force": f * limit / total,
    }
    ctx.units = {"deflection": "m", "stiffness": "N/m", "largest_force": "N"}
    ctx.formula = "bending F L^3 / (48 E I), 192 with fixed ends; torsion (F e)(L / 4) / (G J) e; parts in series add up"
    ctx.formatted = (
        f"The tool moves by {fmt_sig(total * 1e3, 3)} mm under {fmt_sig(f, 4)} N: "
        + ", ".join(f"{k} {fmt_sig(v * 1e3, 3)} mm" for k, v in parts_.items() if v)
        + f"; stiffness {fmt_sig(f / total / 1e6, 3)} N/um, weakest part: {out['weakest']}. For "
        f"{fmt_sig(limit * 1e3, 3)} mm at most "
        f"{fmt_sig(out['largest_force'], 3)} N."
    )
    if total > limit:
        ctx.warn(
            "Too soft: first the weakest part. The bending falls with the cube of the span, the torsion with the "
            "square of the offset."
        )
    ctx.warn(
        "Joints, spindle holder and tool are other springs in series: the real machine is softer."
    )
    return out


@op(
    "rail_load",
    (
        "force_x",
        "force_y",
        "force_z",
        "point",
        "rail_spacing",
        "carriage_spacing",
        "C",
        "C0",
        "weight",
        "distance",
        "reference_km",
        "shock",
    ),
)
def _rail(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    """Four carriages at (+-a/2, +-b/2, 0); x along the rails, y across, z up; force applied at the point."""
    a, b = need(p, "carriage_spacing", "length"), need(p, "rail_spacing", "length")
    fx, fy, fz = (
        need(p, k, "force", positive=False) if p.get(k) is not None else 0.0
        for k in ("force_x", "force_y", "force_z")
    )
    raw = p.get("point", [0, 0, 0])
    if not isinstance(raw, list) or len(raw) != 3:
        raise _bad("params.point: [x, y, z] of the force from the centre of the four carriages.")
    x, y, z = (need({"c": c}, "c", "length", positive=False) for c in raw)
    down = fz - _opt(p, "weight", "force", 0.0)
    mx = y * fz - z * fy
    my = z * fx - x * fz
    mz = x * fy - y * fx
    rows, worst = [], 0.0
    for sx in (1, -1):
        for sy in (1, -1):
            up = down / 4 + sy * mx / (2 * b) - sx * my / (2 * a)
            side = fy / 4 + sx * mz / (2 * a)
            eq = abs(up) + abs(side)
            rows.append(
                {"x": sx * a / 2, "y": sy * b / 2, "vertical": up, "side": side, "equivalent": eq}
            )
            worst = max(worst, eq)
    worst *= number(p, "shock", None, 1.2)
    out: dict[str, Any] = {"largest_load": worst, "carriages": rows}
    ctx.units = {"largest_load": "N"}
    parts = [f"the most loaded carriage takes {fmt_sig(worst, 4)} N, shocks included"]
    if p.get("C0") is not None and worst:
        out["static_safety"] = need(p, "C0", "force") / worst
        parts.append(f"static safety {fmt_sig(out['static_safety'], 3)}")
        if out["static_safety"] < 3:
            ctx.warn("Static safety below 3: too little for a machine with shocks.")
    if p.get("C") is not None and worst:
        km = number(p, "reference_km", None, 50.0) * (need(p, "C", "force") / worst) ** 3
        out["life_km"] = km
        ctx.units["life_km"] = "km"
        parts.append(f"life {fmt_sig(km, 3)} km")
        if p.get("distance") is not None:
            out["life_hours"] = km * 1000 / need(p, "distance", "velocity") / 3600
            ctx.units["life_hours"] = "h"
            parts.append(f"{fmt_sig(out['life_hours'], 3)} h at that mean speed")
    ctx.formula = "each carriage: Fz / 4 +- Mx / (2 b) +- My / (2 a), side Fy / 4 +- Mz / (2 a); life = 50 km (C / P)^3"
    ctx.formatted = sentence(parts)
    ctx.warn(
        "Rigid carriages without preload: a preload adds its own load. C is for 50 km in most catalogues, for 100 km in some "
        "(reference_km 100)."
    )
    return out


@op(
    "axis_drive",
    (
        "type",
        "mass",
        "force",
        "friction",
        "speed",
        "acceleration",
        "lead",
        "pulley_d",
        "ratio",
        "screw_d",
        "screw_length",
        "efficiency",
        "motor_inertia",
        "holding_torque",
        "motor_current",
        "inductance",
        "resistance",
        "supply_voltage",
        "steps",
        "microsteps",
        "vertical",
        "rotor_teeth",
    ),
)
def _axis(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "type", ("screw", "belt"), "screw")
    travel = (
        need(p, "lead", "length") if kind == "screw" else math.pi * need(p, "pulley_d", "length")
    )
    ratio = number(p, "ratio", None, 1.0)  # turns of the motor for one of the screw
    per_rad = travel / (2 * math.pi) / ratio
    m, v, acc = (
        need(p, "mass", "mass"),
        need(p, "speed", "velocity"),
        need(p, "acceleration", "acceleration"),
    )
    hang = choice(p, "vertical", ("yes", "no"), "no") == "yes"
    load = _opt(p, "force", "force", 0.0) + _opt(p, "friction", "force", 0.02 * m * 9.80665)
    load += m * 9.80665 if hang else 0.0
    eta = share(p, "efficiency", 0.85 if kind == "screw" else 0.95)
    j = _opt(p, "motor_inertia", "mass_moment", 3e-5)
    if kind == "screw" and p.get("screw_length") is not None:
        j += (
            math.pi
            / 32
            * 7850
            * need(p, "screw_d", "length") ** 4
            * need(p, "screw_length", "length")
        ) / ratio**2
    turning = j * acc / per_rad
    torque = (load + m * acc) * per_rad / eta + turning
    speed = v / per_rad
    steps = number(p, "steps", None, 200.0) * number(p, "microsteps", None, 16.0)
    out: dict[str, Any] = {
        "torque": torque,
        "torque_cutting": load * per_rad / eta,
        "motor_speed": speed,
        "motor_rpm": speed * 30 / math.pi,
        "power": torque * speed,
        "resolution": travel / ratio / steps,
        "full_step": travel / ratio / number(p, "steps", None, 200.0),
        "step_rate": speed / (2 * math.pi) * steps,
        "inertia_ratio": m * per_rad**2 / j,
    }
    ctx.units = {
        "torque": "N*m",
        "torque_cutting": "N*m",
        "motor_speed": "rad/s",
        "motor_rpm": "rpm",
        "power": "W",
        "resolution": "m",
        "full_step": "m",
        "step_rate": "Hz",
    }
    parts = [
        f"{fmt_sig(torque, 3)} N m at {fmt_sig(out['motor_rpm'], 4)} rpm while it accelerates, "
        f"{fmt_sig(out['torque_cutting'], 3)} N m "
        "at constant speed",
        f"a full step moves {fmt_sig(out['full_step'] * 1e3, 3)} mm",
    ]
    if p.get("holding_torque") is not None:
        hold = need(p, "holding_torque", "torque")
        room = hold
        if p.get("supply_voltage") is not None:
            amps = need(p, "motor_current", "current")
            volts = need(p, "supply_voltage", "voltage") - amps * _opt(
                p, "resistance", "electrical_resistance", 0.0
            )
            if volts <= 0:
                raise _bad(
                    "The supply voltage is below the current times the resistance of the winding."
                )
            corner = (
                volts
                / (need(p, "inductance", "inductance") * amps)
                / (number(p, "steps", None, 200.0) / 4)
            )
            room = hold * min(1.0, corner / speed)
            out |= {"corner_rpm": corner * 30 / math.pi}
            ctx.units["corner_rpm"] = "rpm"
            parts.append(
                f"the motor keeps its torque up to about {fmt_sig(corner * 30 / math.pi, 3)} rpm"
            )
        if p.get("rotor_teeth") is not None or p.get("motor_inertia") is not None:
            # the rotor swings around each step like a spring of rate p T_hold
            teeth = number(p, "rotor_teeth", None, 50.0)
            swing = math.sqrt(teeth * hold / (j + m * per_rad**2)) / (2 * math.pi)
            out["resonance"] = swing
            out["resonance_rpm"] = swing * 60 / number(p, "steps", None, 200.0)
            ctx.units |= {"resonance": "Hz", "resonance_rpm": "rpm"}
            parts.append(
                f"it vibrates near {fmt_sig(out['resonance_rpm'], 3)} rpm: cross that speed quickly or use microsteps"
            )
        out |= {
            "available_torque": 0.7 * room,
            "margin": 0.7 * room / torque,
            "ok": bool(0.7 * room >= 1.5 * torque),
        }
        ctx.units["available_torque"] = "N*m"
        parts.append(
            f"{fmt_sig(0.7 * room, 3)} N m available, {fmt_sig(out['margin'], 3)} times the need"
        )
        if 0.7 * room < 1.5 * torque:
            ctx.warn(
                "Less than 1.5 times the torque needed: the stepper can lose steps without telling anyone."
            )
    ctx.formula = (
        "T = (F + m a) s / (2 pi eta) + J a 2 pi / s; corner speed = (V - R I) / (L I) / (steps / 4); above it the "
        "torque falls as "
        "1 / speed; 70 % of the holding torque usable"
    )
    ctx.formatted = sentence(parts)
    if kind == "belt" and hang:
        ctx.warn(
            "A vertical axis on a belt falls when the power goes off: a brake or a counterweight."
        )
    if out["inertia_ratio"] > 10:
        ctx.warn(
            "The mass is more than ten times the inertia of the motor: a reduction makes the axis steadier."
        )
    return out
