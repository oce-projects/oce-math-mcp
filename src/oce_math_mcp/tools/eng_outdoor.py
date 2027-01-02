"""eng_calc: electronic devices that live outdoors and on vehicles that lean (D206): what the sensors see,
a switch driven by the lean tried on a simulated ride, a watertight box, the passage of its cables.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from .common import yes_no
from .eng_base import celsius, choice, fmt_sig, need
from .eng_design import number, op, sentence
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_printed import _stock  # pyright: ignore[reportPrivateUsage]

_G = 9.80665
_AIR = 101_325.0


# ------------------------------------------------------------------ lean


@op("lean_sensing", ("speed", "radius", "lean_deg", "tire_radius", "cog_height", "gyro_bias_deg"))
def _lean(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    v = need(p, "speed", "velocity")
    crown, high = _opt(p, "tire_radius", "length", 0.0), _opt(p, "cog_height", "length", 0.6)
    if crown >= high / 2:
        raise _bad(
            "params.tire_radius: round of the tyre seen from behind, about half of its width; below half of cog_height."
        )
    if (p.get("radius") is None) == (p.get("lean_deg") is None):
        raise _bad(
            "Give radius of the curve, or lean_deg.", '{"speed": [60, "km/h"], "radius": 50}'
        )

    def whole(balance: float) -> float:
        """Lean of the motorcycle: the round tyre moves the contact to the inside, so it leans more than the forces ask."""
        return balance + math.asin(crown * math.sin(balance) / (high - crown))

    if p.get("radius") is not None:
        balance = math.atan(v * v / (_G * need(p, "radius", "length")))
    else:
        goal = math.radians(need(p, "lean_deg", None))
        if not goal < math.radians(65):
            raise _bad("params.lean_deg: above 0 and below 65.")
        low, high_ = 0.0, goal
        for _ in range(60):
            mid = (low + high_) / 2
            low, high_ = (mid, high_) if whole(mid) < goal else (low, mid)
        balance = (low + high_) / 2
    lean = whole(balance)
    turn = _G * math.tan(balance) / v
    side, down = turn * math.sin(lean), turn * math.cos(lean)
    bias = math.radians(_opt(p, "gyro_bias_deg", None, 0.0))
    out: dict[str, Any] = {
        "lean_deg": math.degrees(lean),
        "radius": v / turn,
        "turn_rate_deg": math.degrees(turn),
        "gyro_pitch_deg": math.degrees(side),
        "gyro_yaw_deg": math.degrees(down),
        "accel_side": _G / math.cos(balance) * math.sin(balance - lean),
        "accel_down": _G / math.cos(balance) * math.cos(balance - lean),
        "accel_lean_deg": math.degrees(lean - balance),
        "gyro_lean_deg": math.degrees(math.atan2(side, down)),
        "gyro_error_deg": math.degrees(
            max(
                abs(math.atan2(side + a, down + b) - lean)
                for a in (-bias, bias)
                for b in (-bias, bias)
            )
        ),
    }
    _set(
        ctx,
        out,
        {
            "radius": "m",
            "lean_deg accel_lean_deg gyro_lean_deg gyro_error_deg": "deg",
            "turn_rate_deg gyro_pitch_deg gyro_yaw_deg": "deg/s",
            "accel_side accel_down": "m/s2",
        },
    )
    ctx.formula = (
        "tan(balance) = v^2/(g R); lean = balance + asin(r sin(balance)/(h - r)); gyroscope: pitch = W "
        "sin(lean), yaw = W cos(lean), "
        "so lean = atan(pitch/yaw) without the speed"
    )
    words = [
        f"lean {fmt_sig(out['lean_deg'], 3)} degrees on a curve of {fmt_sig(out['radius'], 3)} m, "
        f"{fmt_sig(out['turn_rate_deg'], 3)} degrees a second",
        f"the accelerometer alone reads {fmt_sig(out['accel_lean_deg'], 2)} degrees: it does NOT see the lean",
        f"the gyroscope sees {fmt_sig(out['gyro_pitch_deg'], 3)} pitch and {fmt_sig(out['gyro_yaw_deg'], 3)} "
        "yaw: their ratio is the lean",
    ]
    if bias:
        words.append(
            f"with the zero of the gyroscope wrong it errs by up to {fmt_sig(out['gyro_error_deg'], 2)} degrees"
        )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Steady curve. In a curve weight and centrifugal force add up along the motorcycle, as in a glass of "
        "water that does not spill: libraries "
        "that take the lean from the accelerometer come back to zero in a long curve. Take the zero of the "
        "gyroscope at every stop."
    )
    return out


@op(
    "lean_switch",
    (
        *(
            "ride",
            "on_deg",
            "off_deg",
            "delay",
            "method",
            "tau",
            "gyro_bias_deg",
            "gyro_noise_deg",
            "vibration",
            "roll_rate_deg",
            "turn_min_deg",
        ),
        "late_max",
    ),
)
def _switch(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = (
        '{"ride": [{"time": 5, "speed": [50, "km/h"]}, {"time": 6, "speed": [50, "km/h"], "lean_deg": 25}], '
        '"on_deg": 12, "off_deg": 8}'
    )
    raw = p.get("ride")
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 60
        or not all(isinstance(x, dict) for x in raw)
    ):
        raise _bad(
            "params.ride: 1 to 60 of {time, speed, lean_deg}; lean to the right positive, to the left negative.",
            example,
        )
    on, off = need(p, "on_deg", None), need(p, "off_deg", None)
    if not 0 < off < on < 60:
        raise _bad("params: off_deg below on_deg, or the light flickers at the threshold.", example)
    method = choice(p, "method", ("gyro_ratio", "complementary", "accelerometer"), "gyro_ratio")
    tau = _opt(
        p, "tau", "time", {"gyro_ratio": 0.5, "complementary": 2.0, "accelerometer": 0.2}[method]
    )
    wait, late = _opt(p, "delay", "time", 0.15), _opt(p, "late_max", "time", 1.5)
    bias, noise = _opt(p, "gyro_bias_deg", None, 0.3), _opt(p, "gyro_noise_deg", None, 1.0)
    shake = _opt(p, "vibration", "acceleration", 3.0)
    swift, least = _opt(p, "roll_rate_deg", None, 40.0), _opt(p, "turn_min_deg", None, 2.0)
    dt = 0.01
    parts = []
    for i, x in enumerate(raw, 1):
        lean = x.get("lean_deg", 0)
        if (
            set(x) - {"time", "speed", "lean_deg"}
            or not isinstance(lean, int | float)
            or abs(lean) > 60
        ):
            raise _bad(
                f"params.ride {i}: time, speed (0 when it stands), lean_deg from -60 to 60.",
                example,
            )
        speed = need(x, "speed", "velocity", positive=False) if x.get("speed") is not None else 0.0
        parts.append((need(x, "time", "time"), speed, float(lean)))
    total = sum(x[0] for x in parts)
    if total > 900 or tau < 2 * dt:
        raise _bad("params: a ride of at most 900 s; tau of 0.02 s or more.")
    # what the sensors see, degrees and degrees a second
    lean, speed, which = [], [], []
    now = parts[0][2]
    for i, (time, v, goal) in enumerate(parts):
        for _ in range(round(time / dt)):
            now += max(-swift * dt, min(swift * dt, goal - now))
            lean.append(now)
            speed.append(v)
            which.append(i)
    phi, v_, seg = np.radians(lean), np.array(speed), np.array(which)
    moving = v_ > 1.0
    turn = np.where(moving, _G * np.tan(phi) / np.maximum(v_, 1.0), 0.0)
    dice = np.random.default_rng(1)
    size = len(phi)
    roll = np.degrees(np.gradient(phi, dt)) + bias + noise * dice.standard_normal(size)
    pitch = np.degrees(turn * np.sin(phi)) + bias + noise * dice.standard_normal(size)
    yaw = np.degrees(turn * np.cos(phi)) + bias + noise * dice.standard_normal(size)
    seen = np.where(moving, 0.0, np.degrees(phi)) + np.degrees(
        shake / _G * moving
    ) * dice.standard_normal(size)
    # the program of the device
    guess = flat = spin = 0.0
    light = held = 0
    lit = np.zeros(size, int)
    found = np.zeros(size)
    soft = dt / 0.3
    for i in range(size):
        flat += soft * (pitch[i] - flat)
        spin += soft * (yaw[i] - spin)
        target = seen[i]
        if method == "gyro_ratio" and abs(spin) > least:
            target = math.degrees(math.atan2(math.copysign(1.0, spin) * flat, abs(spin)))
        guess += (0.0 if method == "accelerometer" else roll[i] * dt) + dt / tau * (target - guess)
        found[i] = guess
        side = 1 if guess > 0 else -1
        if light:
            ask = light if light * guess > off and abs(spin) > least / 2 else 0
        else:
            ask = side if abs(guess) > on and abs(spin) > least else 0
        held = held + 1 if ask != light else 0
        if held * dt >= wait:
            light, held = ask, 0
        lit[i] = light
    rows = []
    good = True
    for i, (_, v, goal) in enumerate(parts):
        here = seg == i
        side = 0 if abs(goal) <= on or v <= 1.0 else int(math.copysign(1, goal))
        between = off < abs(goal) <= on and v > 1.0
        mine = lit[here]
        first = int(np.argmax(mine == side)) if (mine == side).any() else len(mine)
        after = mine[first:]
        kept = float((after == side).mean()) if len(after) else 0.0
        row = {
            "part": i + 1,
            "lean_deg": goal,
            "light": {1: "right", -1: "left", 0: "none"}[side] if not between else "either",
            "after": first * dt,
            "kept": kept,
            "estimate_deg": float(found[here][-max(1, round(1 / dt)) :].mean()),
        }
        # the time to lean is not a fault of the device: from the instant in which the lean passes the threshold
        past = (
            np.flatnonzero(np.abs(np.degrees(phi[here])) >= on)
            if side
            else np.flatnonzero(np.abs(np.degrees(phi[here])) <= off)
        )
        row["late"] = max(0.0, (first - int(past[0])) * dt) if len(past) and not between else 0.0
        row["ok"] = between or (kept > 0.999 and row["late"] <= late)
        good &= bool(row["ok"])
        rows.append(row)
    steps = int(np.count_nonzero(np.diff(lit)))
    worst = max((r["late"] for r in rows), default=0.0)
    out: dict[str, Any] = {
        "parts": rows,
        "switches": steps,
        "late": worst,
        "error_deg": float(np.max(np.abs([r["estimate_deg"] - r["lean_deg"] for r in rows]))),
        "ok": good,
    }
    wrong = [str(r["part"]) for r in rows if not r["ok"]]
    words = [
        f"{method.replace('_', ' ')}: {steps} switches in {fmt_sig(total, 3)} s, at most {fmt_sig(worst, 2)} "
        "s late, the lean errs by up to "
        f"{fmt_sig(out['error_deg'], 2)} degrees: "
        + ("every part of the ride good" if good else f"WRONG in part {', '.join(wrong)}")
    ]
    _set(ctx, out, {"late": "s", "error_deg": "deg"})
    ctx.formula = (
        "lean += roll dt + dt/tau (target - lean); target = atan(pitch/yaw) while it turns, accelerometer "
        "when it goes straight or stands; "
        "on above on_deg, off below off_deg, each after delay"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "A simulated ride with noise, always the same: record a real one before trusting it. Write the "
        "program of the device as in formula_used, 100 "
        "times a second, pitch and yaw smoothed over 0.3 s. The light goes off when the motorcycle stands, "
        "also on its side stand."
    )
    return out


# ------------------------------------------------------------------ box


def _plate(
    q: float, a: float, b: float, e: float, t: float, nu: float = 0.38
) -> tuple[float, float]:
    """Plate resting on its four edges under an even pressure (Navier): deflection and stress in the middle."""
    d = e * t**3 / 12 / (1 - nu * nu)
    w = mx = my = 0.0
    for m in range(1, 40, 2):
        for n in range(1, 40, 2):
            s = (m / a) ** 2 + (n / b) ** 2
            one = math.sin(m * math.pi / 2) * math.sin(n * math.pi / 2) / (m * n * s * s)
            w += one
            mx += one * ((m / a) ** 2 + nu * (n / b) ** 2)
            my += one * ((n / b) ** 2 + nu * (m / a) ** 2)
    return 16 * q / (math.pi**6 * d) * w, 16 * q / math.pi**4 * max(mx, my) * 6 / t**2


@op(
    "sealed_box",
    (
        *(
            "inside",
            "material",
            "E",
            "strength",
            "strength_z",
            "depth",
            "power",
            "T_ambient",
            "T_seal",
            "T_cold",
            "T_max",
            "h",
            "k_wall",
        ),
        *(
            "wall",
            "deflection_max",
            "parts_volume",
            "screws",
            "vent",
            "line_width",
            "groove_width",
            "lip",
        ),
    ),
)
def _sealed(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = '{"inside": [[90,"mm"],[60,"mm"],[30,"mm"]], "material": "PETG", "depth": 1.5, "power": 0.8, "T_ambient": 50}'
    raw = p.get("inside")
    if not isinstance(raw, list) or len(raw) != 3:
        raise _bad("params.inside: three lengths, the last is the height under the lid.", example)
    a, b, c = (need({"inside": x}, "inside", "length") for x in raw)
    stock = _stock(
        {k: p[k] for k in ("material", "E", "strength", "strength_z") if p.get(k) is not None}, ctx
    )
    line = _opt(p, "line_width", "length", 0.4e-3)
    hot, seal, cold = (
        celsius(p, "T_ambient", 50.0),
        celsius(p, "T_seal", 20.0),
        celsius(p, "T_cold", 5.0),
    )
    if not cold <= seal <= hot:
        raise _bad(
            "params: T_cold (the water), T_seal (when it is closed), T_ambient (hottest air around) in this order."
        )
    water = 998.0 * _G * _opt(p, "depth", "length", 1.0)
    power, film = _opt(p, "power", "power", 0.0), number(p, "h", "heat_transfer_coefficient", 8.0)
    conduct = number(p, "k_wall", "thermal_conductivity", 0.2)
    vent = yes_no(p, "vent")
    limit = _opt(p, "deflection_max", "length", 0.5e-3)
    allowed = stock.strength / 4

    def warm(t: float) -> float:
        x, y, z = a + 2 * t, b + 2 * t, c + 2 * t
        out_, in_ = 2 * (x * y + y * z + z * x), 2 * (a * b + b * c + c * a)
        return hot + power / (film * out_) + power * t / (conduct * math.sqrt(out_ * in_))

    def load(t: float) -> tuple[float, float]:
        """Pressure that crushes the box, in the water after a warm run; pressure that opens it, in the sun."""
        if vent:
            return water, 0.0
        inner = warm(t) + 273.15
        return water + _AIR * (1 - (cold + 273.15) / (seal + 273.15)), _AIR * (
            inner / (seal + 273.15) - 1
        )

    def check(t: float) -> tuple[float, float]:
        q = max(load(t))
        found = [_plate(q, x, y, stock.E, t) for x, y in ((a, b), (a, c), (b, c))]
        return 2 * max(f[0] for f in found), max(f[1] for f in found)

    if p.get("wall") is not None:
        t = need(p, "wall", "length")
    else:
        t = next(
            (
                i * line
                for i in range(4, 61)
                if check(i * line)[0] <= limit and check(i * line)[1] <= allowed
            ),
            0.0,
        )
        if not t:
            raise _bad(
                "No wall of 60 lines holds: a smaller box, ribs (ribbed_wall), a vent or a larger deflection_max."
            )
    move, stress = check(t)
    crush, burst = load(t)
    inner = warm(t)
    air = a * b * c - _opt(p, "parts_volume", "volume", 0.0)
    if air <= 0:
        raise _bad("params.parts_volume is larger than the box.")
    top = celsius(p, "T_max", 70.0)
    out: dict[str, Any] = {
        "wall": t,
        "outside": [a + 2 * t, b + 2 * t, c + 2 * t],
        "T_inside": inner,
        "crush_pressure": crush,
        "burst_pressure": burst,
        "deflection": move,
        "stress": stress,
        "lid_force": burst * a * b,
        "gasket_length": 2 * (a + b) + 2 * math.pi * t,
        "water_sucked": air * (1 - (cold + 273.15) / (inner + 273.15)),
        "ok": move <= limit and stress <= allowed and inner <= top and t >= 4 * line - 1e-9,
    }
    if p.get("screws") is not None:
        out["force_per_screw"] = out["lid_force"] / _count(p, "screws", 60)
    words = [
        f"wall {fmt_sig(t * 1e3, 3)} mm in {stock.name}, outside "
        f"{' x '.join(fmt_sig(x * 1e3, 4) for x in out['outside'])} mm",
        f"{fmt_sig(crush / 1e3, 3)} kPa from outside, {fmt_sig(burst / 1e3, 3)} kPa from inside: bends "
        f"{fmt_sig(move * 1e3, 2)} mm, "
        f"{fmt_sig(stress / 1e6, 3)} MPa",
        f"inside {fmt_sig(inner, 3)} C of {fmt_sig(top, 3)} allowed",
    ]
    if vent:
        words.append("the membrane keeps the pressures equal: only the water pushes")
    else:
        words.append(
            f"a leak would suck {fmt_sig(out['water_sucked'] * 1e6, 2)} ml of water at the first cold splash "
            "after a warm run: a membrane vent avoids it"
        )
    if p.get("groove_width") is not None:
        wide = need(p, "groove_width", "length") + 2 * _opt(p, "lip", "length", 1.2e-3)
        out |= {"flange_width_min": wide, "flange_extra": max(0.0, wide - t)}
        words.append(
            f"the groove needs a flange {fmt_sig(wide * 1e3, 4)} mm wide, {fmt_sig(out['flange_extra'] * 1e3, 3)} "
            "mm more than the wall"
        )
    elif p.get("lip") is not None:
        raise _bad("params.lip is the material beside the groove: give groove_width too.")
    words.append("good" if out["ok"] else "NOT good")
    _set(
        ctx,
        out,
        {
            "wall outside deflection gasket_length flange_width_min flange_extra": "m",
            "T_inside": "degC",
            "crush_pressure burst_pressure stress": "Pa",
            "lid_force force_per_screw": "N",
            "water_sucked": "m3",
        },
    )
    ctx.formula = (
        "p = rho g depth + p0 (1 - Tcold/Tseal); p0 (Tin/Tseal - 1); Navier plate on its edges, twice the movement for "
        "creep; T = Ta + P/(h A) + P t/(k A)"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "IP68 is a test agreed with the maker (depth and time), not a number that a calculation gives: put "
        "the box under water at that depth with dry "
        "paper inside. Printed walls leak between the lines: 4 lines or more, 5 to 10 % more flow, hot "
        "nozzle, then a coat of epoxy or acrylic. "
        "Screws outside the gasket; a groove rarely fits in the wall: groove_width from case_gasket gives the "
        "flange. h 8 W/(m2 K) for still air under a seat, typical."
    )
    return out


@op(
    "cable_seal",
    ("cables", "pressure", "pull", "bond", "safety", "length", "gap", "density", "hole"),
)
def _cables(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("cables")
    if not isinstance(raw, list) or not 1 <= len(raw) <= 40:
        raise _bad(
            "params.cables: outside diameters of the cables.",
            '{"cables": [[2.4, "mm"], [2.4, "mm"]], "pull": 50, "bond": [0.5, "MPa"]}',
        )
    ds = sorted((need({"cables": x}, "cables", "length") for x in raw), reverse=True)
    bond, safe = need(p, "bond", "pressure"), number(p, "safety", None, 4.0)
    pull, press = _opt(p, "pull", "force", 50.0), _opt(p, "pressure", "pressure", 20e3)
    gap = _opt(p, "gap", "length", 2e-3)
    # cables in a circle, touching the gap: the smallest round that holds them
    if p.get("hole") is not None:
        hole = need(p, "hole", "length")
    elif len(ds) == 1:
        hole = ds[0] + 2 * gap
    else:
        wide = ds[0] + gap
        ring = (
            wide / math.sin(math.pi / len(ds)) if len(ds) < 7 else wide * 1.15 * math.sqrt(len(ds))
        )
        hole = ring + ds[0] + 2 * gap
    area = math.pi / 4 * (hole**2 - sum(d * d for d in ds))
    if area <= 0 or hole < ds[0] + 2 * gap - 1e-9:
        raise _bad("params.hole is too small: the compound needs the gap all around every cable.")
    by_pull = safe * pull / (math.pi * min(ds) * bond)
    by_push = safe * press * area / (math.pi * hole * bond)
    least = max(by_pull, by_push, 3 * max(ds), 8e-3)
    length = (
        need(p, "length", "length")
        if p.get("length") is not None
        else 1e-3 * math.ceil(least * 1e3 - 1e-6)
    )
    out: dict[str, Any] = {
        "hole": hole,
        "length": length,
        "compound": area * length,
        "pull_safety": math.pi * min(ds) * length * bond / pull if pull else math.inf,
        "push_safety": math.pi * hole * length * bond / (press * area) if press else math.inf,
        "ok": length >= least - 1e-9,
    }
    if p.get("density") is not None:
        out["compound_mass"] = out["compound"] * need(p, "density", "density")
    _set(ctx, out, {"hole length": "m", "compound": "m3", "compound_mass": "kg"})
    ctx.formula = "F <= bond pi d L / safety on the thinnest cable, p A <= bond pi D L / safety on the hole, L >= 3 d and 8 mm"
    ctx.formatted = sentence(
        [
            f"hole of {fmt_sig(hole * 1e3, 3)} mm for {len(ds)} cables, filled for {fmt_sig(length * 1e3, 3)} mm with "
            f"{fmt_sig(out['compound'] * 1e6, 2)} ml",
            f"safety {fmt_sig(out['pull_safety'], 3)} against a pull of {fmt_sig(pull, 3)} N on a cable, "
            f"{fmt_sig(out['push_safety'], 3)} against the water: "
            + ("good" if out["ok"] else "NOT enough"),
        ]
    )
    ctx.warn(
        "Water also runs inside a cable, between its strands: in the compound strip 5 mm of each wire and "
        "tin it, or solder it to the board and cover the "
        "joint. Silicone: neutral cure only, the acetic one (it smells of vinegar) eats copper; it does not "
        "stick to polyethylene and polypropylene. Rough and "
        "degreased surfaces, a clamp on the cables before the seal. bond: shear strength of the compound on "
        "that plastic, from its sheet."
    )
    return out
