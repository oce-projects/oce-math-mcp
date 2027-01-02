"""eng_calc: machine elements of the classic handbooks that were lacking (D207): universal joints, Geneva wheels, industrial shock
absorbers, gas springs, leaf springs, linear motors, hydrostatic pads, magnetic bearings, face seals, slewing rings, cones.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need
from .eng_design import number, op, sentence
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt

_G = 9.80665
_MU0 = 4e-7 * math.pi


def _angle(
    p: dict[str, Any], key: str, low: float, high: float, usual: float | None = None
) -> float:
    value = number(p, key, None, usual) if usual is not None else need(p, key, None)
    if not low <= value <= high:
        raise _bad(f"params.{key}: {low:g} to {high:g} degrees.")
    return value


def _say(ok: bool) -> str:
    return "good" if ok else "NOT enough"


# ------------------------------------------------------------------ joints and movements


@op("universal_joint", ("angle_deg", "angle2_deg", "n", "T", "J", "yokes"))
def _cardan(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    first = math.radians(_angle(p, "angle_deg", 0, 60))
    speed, torque = need(p, "n", "angular_velocity"), _opt(p, "T", "torque", 0.0)
    equal = first
    if p.get("angle2_deg") is not None:
        second = math.radians(number(p, "angle2_deg", None, 0.0))
        if not 0 <= second <= math.radians(60):
            raise _bad("params.angle2_deg: 0 to 60 degrees.")
        lined = choice(p, "yokes", ("aligned", "crossed"), "aligned") == "aligned"
        # two joints act as one with this angle: the second takes away what the first has given, or adds to it
        equal = math.sqrt(abs(first**2 - second**2) if lined else first**2 + second**2)
    elif p.get("yokes") is not None:
        raise _bad("params.yokes is for two joints: give angle2_deg.")
    c = math.cos(equal)
    steps = 7200
    worst = 0.0
    for i in range(steps):
        a = 2 * math.pi * i / steps
        below = 1 - math.sin(equal) ** 2 * math.cos(a) ** 2
        worst = max(worst, abs(c * math.sin(equal) ** 2 * math.sin(2 * a) / below**2))
    out: dict[str, Any] = {
        "equivalent_angle_deg": math.degrees(equal),
        "speed_max": speed / c,
        "speed_min": speed * c,
        "ripple": 1 / c - c,
        "lag_max_deg": math.degrees(math.asin((1 - c) / (1 + c))),
        "acceleration_max": worst * speed**2,
    }
    words = [
        f"output between {fmt_sig(speed * c * 30 / math.pi, 4)} and {fmt_sig(speed / c * 30 / math.pi, 4)} "
        "rpm, two waves a turn, "
        f"ripple {fmt_sig(100 * out['ripple'], 3)} %"
    ]
    if torque:
        out |= {"torque_max": torque / c, "yoke_moment": torque * math.tan(first)}
        words.append(
            f"torque up to {fmt_sig(torque / c, 4)} N m, the shafts are bent by {fmt_sig(out['yoke_moment'], 3)} N m"
        )
    if p.get("J") is not None:
        out["inertia_torque"] = need(p, "J", "mass_moment") * out["acceleration_max"]
        words.append(f"the load shakes with {fmt_sig(out['inertia_torque'], 3)} N m")
    _set(
        ctx,
        out,
        {
            "equivalent_angle_deg lag_max_deg": "deg",
            "speed_max speed_min": "rad/s",
            "acceleration_max": "rad/s2",
            "torque_max yoke_moment inertia_torque": "N m",
        },
    )
    ctx.formula = (
        "w2 = w1 cos b/(1 - sin^2 b cos^2 a); ripple = 1/cos b - cos b; "
        "two joints: b = sqrt(|b1^2 - b2^2|) with aligned yokes"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Two joints with the same angle, the yokes of the middle shaft in line and the three shafts in one "
        "plane give an even output. The middle "
        "shaft is never even. Torque and angle allowed at a speed come from the maker of the joint."
    )
    return out


@op("geneva_wheel", ("slots", "centre", "n", "J", "T_load", "pin_d", "clearance"))
def _geneva(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    z, c = _count(p, "slots", 60), need(p, "centre", "length")
    if z < 3:
        raise _bad("params.slots: 3 or more.")
    w = need(p, "n", "angular_velocity")
    half = math.pi / z
    k = math.sin(half)
    pin = _opt(p, "pin_d", "length", 0.12 * c)
    crank, wheel = c * k, c * math.cos(half)
    slot = crank + wheel - c

    def rate(a: float) -> tuple[float, float]:
        """Speed and acceleration of the wheel over those of the crank, at the angle a from the line of the centres."""
        q = 1 + k * k - 2 * k * math.cos(a)
        return k * (math.cos(a) - k) / q, k * (1 - k * k) * math.sin(a) / q**2

    reach = math.pi / 2 - half
    top = max(rate(reach * i / 20_000)[1] for i in range(20_001))
    share = (z - 2) / (2 * z)
    turn = 2 * math.pi / w
    out: dict[str, Any] = {
        "crank_radius": crank,
        "wheel_radius": wheel,
        "slot_depth": slot + pin / 2 + _opt(p, "clearance", "length", 0.02 * c),
        "index_deg": 360 / z,
        "index_time": share * turn,
        "dwell_time": (1 - share) * turn,
        "speed_ratio_max": k / (1 - k),
        "acceleration_max": top * w * w,
        "acceleration_start": rate(reach)[1] * w * w,
        "lock_radius_max": crank - pin / 2,
    }
    words = [
        f"{z} slots: crank {fmt_sig(crank * 1e3, 5)} mm, wheel {fmt_sig(wheel * 1e3, 5)} mm, slots "
        f"{fmt_sig(out['slot_depth'] * 1e3, 4)} mm deep",
        f"it turns {fmt_sig(360 / z, 4)} degrees in {fmt_sig(out['index_time'], 3)} s and rests "
        f"{fmt_sig(out['dwell_time'], 3)} s",
        f"up to {fmt_sig(out['acceleration_max'], 4)} rad/s2",
    ]
    if p.get("J") is not None or p.get("T_load") is not None:
        torque = _opt(p, "J", "mass_moment", 0.0) * out["acceleration_max"] + _opt(
            p, "T_load", "torque", 0.0
        )
        # the pin pushes at the distance from the centre of the wheel that it has at the worst angle; the least is c - crank
        out |= {"torque_max": torque, "pin_force_max": torque / (c - crank)}
        words.append(
            f"{fmt_sig(torque, 3)} N m on the wheel, at most {fmt_sig(out['pin_force_max'], 3)} N on the pin"
        )
    _set(
        ctx,
        out,
        {
            "crank_radius wheel_radius slot_depth lock_radius_max": "m",
            "index_deg": "deg",
            "index_time dwell_time": "s",
            "acceleration_max acceleration_start": "rad/s2",
            "torque_max": "N m",
            "pin_force_max": "N",
        },
    )
    ctx.formula = (
        "r = c sin(pi/z), R = c cos(pi/z); w2/w1 = k (cos a - k)/(1 + k^2 - 2 k cos a), k = r/c; "
        "index (z - 2)/(2 z) of a turn"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Outside Geneva wheel with one pin. The pin enters along the slot, without a bump in speed but with "
        "a jump of acceleration "
        "(acceleration_start): for quick machines a cam indexer. Few slots accelerate much more: 6 to 8 are usual."
    )
    return out


# ------------------------------------------------------------------ dampers and springs


@op(
    "shock_absorber",
    (
        "mass",
        "v",
        "J",
        "omega",
        "radius",
        "force",
        "stroke",
        "deceleration_max",
        "per_hour",
        "efficiency",
        "drop",
    ),
)
def _shock(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    push, eta = _opt(p, "force", "force", 0.0), number(p, "efficiency", None, 0.85)
    if not 0.3 <= eta <= 1:
        raise _bad(
            "params.efficiency: 0.85 for a self-compensating absorber, 0.5 for a spring or a rubber bumper."
        )
    if p.get("J") is not None:
        r = need(p, "radius", "length")
        v = need(p, "omega", "angular_velocity") * r
        mass = need(p, "J", "mass_moment") / r**2
    else:
        mass = need(p, "mass", "mass")
        if p.get("drop") is not None:
            v = math.sqrt(2 * _G * need(p, "drop", "length"))
            push += mass * _G
        else:
            v = need(p, "v", "velocity")
    moving = mass * v * v / 2
    if p.get("stroke") is not None:
        s = need(p, "stroke", "length")
    else:
        a = need(p, "deceleration_max", "acceleration")
        if a * mass * eta <= push:
            raise _bad(
                "params.deceleration_max is too small: the absorber would not even hold force."
            )
        # eta F s = m v^2/2 + push s, with F = m a + push at the peak
        s = moving / (eta * (mass * a + push) - push)
        if s <= 0:
            raise _bad("params.deceleration_max is too small for this force.")
    work = moving + push * s
    peak = work / (eta * s)
    out: dict[str, Any] = {
        "stroke": s,
        "kinetic_energy": moving,
        "work_of_force": push * s,
        "energy": work,
        "effective_mass": 2 * work / v**2,
        "force_max": peak,
        "deceleration": (peak - push) / mass,
        "stop_time": 2 * s / v,
    }
    words = [
        f"{fmt_sig(work, 4)} J a stop over {fmt_sig(s * 1e3, 3)} mm: {fmt_sig(peak, 4)} N, "
        f"{fmt_sig(out['deceleration'], 3)} m/s2",
        f"choose an absorber for an effective mass of {fmt_sig(out['effective_mass'], 4)} kg",
    ]
    if p.get("per_hour") is not None:
        out["energy_per_hour"] = work * number(p, "per_hour", None, 1.0)
        words.append(f"{fmt_sig(out['energy_per_hour'], 4)} J an hour become heat")
    _set(
        ctx,
        out,
        {
            "stroke": "m",
            "kinetic_energy work_of_force energy energy_per_hour": "J",
            "effective_mass": "kg",
            "force_max": "N",
            "deceleration": "m/s2",
            "stop_time": "s",
        },
    )
    ctx.formula = "W = m v^2/2 + F s; peak = W/(efficiency s); effective mass = 2 W/v^2; turning: m = J/r^2, v = w r"
    ctx.formatted = sentence(words)
    ctx.warn(
        "Energy a stop, energy an hour and effective mass all stay below the values of the maker. A fixed "
        "stop 1 mm before the end of the stroke; side "
        "load below 3 degrees. stop_time is for an even deceleration."
    )
    return out


@op(
    "gas_spring",
    (
        "mass",
        "cog",
        "lid_point",
        "frame_point",
        "open_deg",
        "springs",
        "force",
        "progression",
        "handle",
        "margin",
        "hold_from_deg",
        "T_cold",
        "T_hot",
    ),
)
def _gas(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = (
        '{"mass": 12, "cog": [[300,"mm"], 0], "lid_point": [[200,"mm"], 0], '
        '"frame_point": [[40,"mm"],[-180,"mm"]], "open_deg": 90, '
        '"handle": [600,"mm"]}'
    )

    def point(key: str) -> tuple[float, float]:
        raw = p.get(key)
        if not isinstance(raw, list) or len(raw) != 2 or isinstance(raw[1], str):
            raise _bad(f"params.{key}: [x, y] from the hinge, lid closed, y up.", example)
        x, y = (0.0 if v == 0 else need({key: v}, key, "length", positive=False) for v in raw)
        return x, y

    mass, count = (
        need(p, "mass", "mass"),
        _count(p, "springs", 8) if p.get("springs") is not None else 2,
    )
    cog, lid, frame = point("cog"), point("lid_point"), point("frame_point")
    wide = _angle(p, "open_deg", 1, 180)
    grow, margin = number(p, "progression", None, 1.3), number(p, "margin", None, 1.2)
    handle = _opt(p, "handle", "length", 2 * abs(cog[0]))

    def turned(q: tuple[float, float], deg: float) -> tuple[float, float]:
        a = math.radians(deg)
        return q[0] * math.cos(a) - q[1] * math.sin(a), q[0] * math.sin(a) + q[1] * math.cos(a)

    side = 1.0 if cog[0] >= 0 else -1.0  # the lid opens upwards whichever side it is on

    def look(deg: float) -> tuple[float, float, float]:
        """Torque of the weight that closes, arm of the springs that opens, length of the springs."""
        g, b = turned(cog, side * deg), turned(lid, side * deg)
        ux, uy = b[0] - frame[0], b[1] - frame[1]
        long = math.hypot(ux, uy)
        return side * mass * _G * g[0], side * (b[0] * uy - b[1] * ux) / max(long, 1e-12), long

    angles = [wide * i / 180 for i in range(181)]
    seen = [look(a) for a in angles]
    short, far = min(s[2] for s in seen), max(s[2] for s in seen)
    if far - short < 1e-4:
        raise _bad("The springs do not change length: move lid_point or frame_point.", example)

    def force(one: float, long: float) -> float:
        """One spring: force at its longest, more when it is pressed."""
        return one * (1 + (grow - 1) * (far - long) / (far - short))

    last = seen[-1]
    if p.get("force") is not None:
        one = need(p, "force", "force")
    else:
        since = _angle(p, "hold_from_deg", 0, wide, wide / 2)
        held = [x for a, x in zip(angles, seen, strict=True) if a >= since - 1e-9]
        if min(x[1] for x in held) <= 0:
            raise _bad(
                "Past hold_from_deg the springs pull the lid shut: move frame_point or lid_point.",
                example,
            )
        one = margin * max(max(w, 0.0) / (count * arm * force(1.0, long)) for w, arm, long in held)
        if one <= 0:
            raise _bad(
                "This lid stays open by its own weight: no spring is needed past hold_from_deg.",
                example,
            )
    hands = [(w - count * force(one, s) * arm) / handle for w, arm, s in seen]
    # the gas follows the absolute temperature, referred to 20 C
    cold, hot = number(p, "T_cold", None, -10.0), number(p, "T_hot", None, 50.0)
    less = (cold + 273.15) / 293.15
    stays = count * force(one, last[2]) * less * last[1] >= last[0]
    path = [
        {"deg": a, "hand": hands[round(a / wide * 180)]} for a in (wide * i / 6 for i in range(7))
    ]
    out: dict[str, Any] = {
        "force": one,
        "length_open": last[2],
        "length_closed": seen[0][2],
        "length_max": far,
        "stroke": far - short,
        "hand_force_max": max(hands),
        "hand_force_closed": hands[0],
        "self_opens_at_deg": next((a for a, h in zip(angles, hands, strict=True) if h <= 0), None),
        "force_cold": one * less,
        "force_hot": one * (hot + 273.15) / 293.15,
        "path": path,
        "stays_open_cold": stays,
        "fits": far >= 2 * (far - short),
        "ok": stays and far >= 2 * (far - short),
    }
    words = [
        f"{count} gas springs of {fmt_sig(one, 3)} N, {fmt_sig(far * 1e3, 4)} mm long open, stroke "
        f"{fmt_sig((far - short) * 1e3, 4)} mm",
        f"hand on the handle at most {fmt_sig(max(hands), 3)} N, {fmt_sig(hands[0], 3)} N when it is closed",
    ]
    if out["self_opens_at_deg"] is not None:
        words.append(
            f"the lid goes up by itself from {fmt_sig(out['self_opens_at_deg'], 3)} degrees"
        )
    if not out["fits"]:
        words.append("NOT possible: a gas spring is longer than twice its stroke, move the points")
    if hands[0] < 0:
        words.append("a latch must keep it closed")
    words.append(f"open at {fmt_sig(cold, 3)} C it {'stays' if stays else 'does NOT stay'} up")
    _set(
        ctx,
        out,
        {
            "force hand_force_max hand_force_closed force_cold force_hot": "N",
            "length_open length_closed length_max stroke": "m",
            "self_opens_at_deg": "deg",
        },
    )
    ctx.formula = (
        "weight m g x(a) against n F(s) arm(a) about the hinge; F from F1 (longest) to progression F1 (shortest); "
        "gas ~ absolute temperature"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "path: hand in N, positive lifts, negative holds down. Rod downwards when it is closed, so that the "
        "oil stays on the seal; never the end stop of the "
        "lid. Springs lose some force in the years: margin 1.2 is usual, and so is progression 1.3; both are "
        "in the sheet of the maker."
    )
    return out


@op(
    "leaf_spring",
    (
        "F",
        "length",
        "b",
        "t",
        "leaves",
        "full_leaves",
        "E",
        "type",
        "strength",
        "deflection",
        "safety",
    ),
)
def _leaf(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b, t, e = need(p, "b", "length"), need(p, "t", "length"), number(p, "E", "pressure", 206e9)
    n = _count(p, "leaves", 30) if p.get("leaves") is not None else 1
    full = _count(p, "full_leaves", 30) if p.get("full_leaves") is not None else 1
    if full > n:
        raise _bad("params.full_leaves: leaves as long as the first, not more than leaves.")
    arm = need(p, "length", "length")
    semi = choice(p, "type", ("cantilever", "semi_elliptic"), "cantilever") == "semi_elliptic"
    if semi:
        arm /= 2
    # trapezium seen from above: 1 for a strip, 1.5 for a triangle
    x = full / n
    shape = (
        1.5
        if x < 1e-9
        else 1.0
        if x >= 1
        else 3 * (0.5 - 2 * x + x * x * (1.5 - math.log(x))) / (1 - x) ** 3
    )
    i = n * b * t**3 / 12
    rate = 3 * e * i / (shape * arm**3)
    if (p.get("F") is None) == (p.get("deflection") is None):
        raise _bad(
            "Give F, or deflection.",
            '{"F": 200, "length": [300, "mm"], "b": [40, "mm"], "t": [4, "mm"]}',
        )
    load = (
        need(p, "F", "force") / (2 if semi else 1)
        if p.get("F") is not None
        else rate * need(p, "deflection", "length")
    )
    stress = 6 * load * arm / (n * b * t * t)
    out: dict[str, Any] = {
        "force": load * (2 if semi else 1),
        "deflection": load / rate,
        "stiffness": rate * (2 if semi else 1),
        "stress": stress,
        "shape_factor": shape,
        "energy": load * load / rate / 2 * (2 if semi else 1),
    }
    words = [
        f"{n} leaves {fmt_sig(b * 1e3, 3)} x {fmt_sig(t * 1e3, 3)} mm: {fmt_sig(out['force'], 4)} N bend it "
        f"{fmt_sig(out['deflection'] * 1e3, 4)} mm, "
        f"{fmt_sig(out['stiffness'] / 1e3, 3)} N/mm, {fmt_sig(stress / 1e6, 4)} MPa"
    ]
    if p.get("strength") is not None:
        out["safety"] = need(p, "strength", "pressure") / stress
        out["ok"] = out["safety"] >= number(p, "safety", None, 1.5)
        words.append(f"safety {fmt_sig(out['safety'], 3)}: {_say(out['ok'])}")
    _set(
        ctx,
        out,
        {"force": "N", "deflection": "m", "stiffness": "N/m", "stress": "Pa", "energy": "J"},
    )
    ctx.formula = (
        "s = psi F L^3/(3 E I), I = n b t^3/12, psi 1 (strip) to 1.5 (triangle) by the share of full leaves; "
        "stress 6 F L/(n b t^2)"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Leaves of one thickness that slide without friction; the friction between them damps and stiffens "
        "by 2 to 12 %. type semi_elliptic: length "
        "between the eyes and F on the middle. For loads that repeat take the fatigue strength of the strip, "
        "not its yield."
    )
    return out


# ------------------------------------------------------------------ motors and bearings without contact


@op(
    "linear_motor",
    (
        "mass",
        "stroke",
        "v",
        "a",
        "dwell",
        "friction",
        "force",
        "incline_deg",
        "k_force",
        "R",
        "R_th",
        "ambient",
        "T_max",
        "attraction",
    ),
)
def _linear(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mass, v, a, s = (
        need(p, "mass", "mass"),
        need(p, "v", "velocity"),
        need(p, "a", "acceleration"),
        need(p, "stroke", "length"),
    )
    wait, mu = _opt(p, "dwell", "time", 0.0), number(p, "friction", None, 0.005)
    tilt = math.radians(_opt(p, "incline_deg", None, 0.0))
    other = _opt(p, "force", "force", 0.0)
    drag = mu * (mass * _G * math.cos(tilt) + _opt(p, "attraction", "force", 0.0))
    climb = mass * _G * math.sin(tilt)
    top = min(v, math.sqrt(a * s))
    ramp = top / a
    cruise = (s - top * ramp) / top
    still = other + climb + drag
    # there, rest, back, rest
    pieces = [(mass * a + still, ramp), (still, cruise), (still - mass * a, ramp), (climb, wait)]
    down = drag + other - climb
    pieces += [(mass * a + down, ramp), (down, cruise), (down - mass * a, ramp), (climb, wait)]
    cycle = sum(t for _, t in pieces)
    peak = max(abs(f) for f, _ in pieces)
    rms = math.sqrt(sum(f * f * t for f, t in pieces) / cycle)
    out: dict[str, Any] = {
        "force_peak": peak,
        "force_rms": rms,
        "speed": top,
        "move_time": 2 * ramp + cruise,
        "cycle_time": cycle,
    }
    words = [
        f"{fmt_sig(peak, 4)} N at the peak, {fmt_sig(rms, 4)} N on average (rms); "
        f"{fmt_sig(out['move_time'], 3)} s a move, up to {fmt_sig(top, 3)} m/s"
    ]
    if p.get("k_force") is not None:
        k = number(p, "k_force", None, 1.0)
        out |= {"current_peak": peak / k, "current_rms": rms / k}
        words.append(f"{fmt_sig(peak / k, 3)} A peak and {fmt_sig(rms / k, 3)} A rms")
        if p.get("R") is not None:
            loss = 1.5 * need(p, "R", "electrical_resistance") * (rms / k) ** 2
            out["copper_loss"] = loss
            if p.get("R_th") is not None:
                out["T_coil"] = number(p, "ambient", None, 25.0) + loss * number(
                    p, "R_th", None, 1.0
                )
                out["ok"] = out["T_coil"] <= number(p, "T_max", None, 110.0)
                words.append(f"coil at {fmt_sig(out['T_coil'], 3)} C: {_say(out['ok'])}")
    _set(
        ctx,
        out,
        {
            "force_peak force_rms": "N",
            "speed": "m/s",
            "move_time cycle_time": "s",
            "current_peak current_rms": "A",
            "copper_loss": "W",
            "T_coil": "degC",
        },
    )
    ctx.formula = (
        "F = m a + friction + m g sin(incline) + force, on a trapezoidal move there and back; rms over the cycle; I = F/k; "
        "loss 1.5 R I^2"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "mass with the moving part of the motor. Iron core motors pull on their track with several times "
        "their thrust: attraction, and the rails must bear it. "
        "k_force in N a ampere rms; R a phase. On a slope without power the load falls: a brake or a counterweight."
    )
    return out


@op("hydrostatic_pad", ("load", "R", "r", "supply", "mu", "gap", "n", "ratio"))
def _hydrostatic(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    big, small, h = need(p, "R", "length"), need(p, "r", "length"), need(p, "gap", "length")
    if small >= big:
        raise _bad("params: r, the recess, is smaller than R, the pad.")
    mu, load, supply = (
        need(p, "mu", "dynamic_viscosity"),
        need(p, "load", "force"),
        need(p, "supply", "pressure"),
    )
    area = math.pi * (big**2 - small**2) / (2 * math.log(big / small))
    recess = load / area
    beta = recess / supply
    if beta >= 1:
        raise _bad(
            f"The pad needs {fmt_sig(recess / 1e6, 3)} MPa in the recess: larger pad or higher supply."
        )
    flow = math.pi * recess * h**3 / (6 * mu * math.log(big / small))
    speed = _opt(p, "n", "angular_velocity", 0.0)
    drag = math.pi * mu * speed**2 * (big**4 - small**4) / (2 * h)
    out: dict[str, Any] = {
        "recess_pressure": recess,
        "pressure_ratio": beta,
        "effective_area": area,
        "flow": flow,
        # capillary restrictor: its resistance does not change with the gap
        "stiffness": 3 * load * (1 - beta) / h,
        "pump_power": flow * supply,
        "friction_power": drag,
        "oil_warming": (flow * supply + drag) / (flow * 1.7e6),
        "load_max": area * supply,
        "ok": 0.3 <= beta <= 0.7,
    }
    words = [
        f"{fmt_sig(recess / 1e6, 3)} MPa in the recess, {fmt_sig(100 * beta, 3)} % of the supply",
        f"{fmt_sig(flow * 6e4, 3)} l/min, stiffness {fmt_sig(out['stiffness'] / 1e6, 3)} N/um, "
        f"{fmt_sig(flow * supply + drag, 3)} W, the oil warms by {fmt_sig(out['oil_warming'], 2)} K",
        "good"
        if out["ok"]
        else "the pressure ratio is best between 0.3 and 0.7: change the pad or the supply",
    ]
    _set(
        ctx,
        out,
        {
            "recess_pressure": "Pa",
            "effective_area": "m2",
            "flow": "m3/s",
            "stiffness": "N/m",
            "pump_power friction_power": "W",
            "oil_warming": "K",
            "load_max": "N",
        },
    )
    ctx.formula = "W = p pi (R^2 - r^2)/(2 ln(R/r)); Q = pi p h^3/(6 mu ln(R/r)); stiffness with a capillary 3 W (1 - p/ps)/h"
    ctx.formatted = sentence(words)
    ctx.warn(
        "Round pad with a deep round recess, parallel faces, oil that does not warm in the gap. Gap at least "
        "three times the errors of shape and roughness. "
        "One restrictor for each pad; a filter finer than a third of the gap. oil_warming with 1.7 MJ/(m3 K)."
    )
    return out


@op(
    "magnetic_bearing",
    ("turns", "current", "bias", "pole_area", "gap", "angle_deg", "B_max", "load", "mass"),
)
def _magnetic(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n, area, gap = (
        _count(p, "turns", 100_000),
        need(p, "pole_area", "area"),
        need(p, "gap", "length"),
    )
    lean = math.cos(math.radians(_opt(p, "angle_deg", None, 22.5)))
    top = number(p, "B_max", None, 1.2)
    k = _MU0 * n * n * area * lean / 4
    limit = 2 * top * gap / (_MU0 * n)
    strongest = top * top * area / _MU0 * lean
    out: dict[str, Any] = {"force_max": strongest, "current_max": limit}
    words = [
        f"at most {fmt_sig(strongest, 4)} N for a magnet, at {fmt_sig(limit, 3)} A and {fmt_sig(top, 3)} T"
    ]
    fine = True
    if p.get("bias") is not None:
        i0 = need(p, "bias", "current")
        ki, ks = 4 * k * i0 / gap**2, 4 * k * i0 * i0 / gap**3
        out |= {
            "force_per_ampere": ki,
            "negative_stiffness": ks,
            "bias_force": k * i0 * i0 / gap**2,
            "B_bias": _MU0 * n * i0 / (2 * gap),
        }
        words.append(
            f"with two facing magnets {fmt_sig(ki, 3)} N/A, and {fmt_sig(ks / 1e6, 3)} N/um that push it away "
            "from the centre"
        )
        fine = i0 <= limit
        if p.get("load") is not None:
            need_i = need(p, "load", "force") / ki
            out["control_current"] = need_i
            fine &= need_i <= i0 and i0 + need_i <= limit
            words.append(f"{fmt_sig(need_i, 3)} A hold the load: {_say(fine)}")
        if p.get("mass") is not None:
            out["unstable_pole"] = math.sqrt(ks / need(p, "mass", "mass"))
            words.append(
                f"the control must be quicker than {fmt_sig(out['unstable_pole'] / 2 / math.pi, 3)} Hz, several times"
            )
    elif p.get("current") is not None:
        i = need(p, "current", "current")
        out |= {"force": k * i * i / gap**2, "B": _MU0 * n * i / (2 * gap)}
        fine = i <= limit
        words.append(
            f"{fmt_sig(out['force'], 4)} N at {fmt_sig(i, 3)} A, {fmt_sig(out['B'], 3)} T: "
            f"{'good' if fine else 'SATURATED, it gives less'}"
        )
    else:
        raise _bad("Give current (one magnet) or bias (two facing magnets).")
    out["ok"] = fine
    _set(
        ctx,
        out,
        {
            "force_max force bias_force": "N",
            "current_max control_current": "A",
            "force_per_ampere": "N/A",
            "negative_stiffness": "N/m",
            "B B_bias": "T",
            "unstable_pole": "rad/s",
        },
    )
    ctx.formula = (
        "F = mu0 N^2 i^2 A cos(a)/(4 g^2); "
        "two facing magnets: ki = mu0 N^2 A cos(a) i0/g^2, ks = mu0 N^2 A cos(a) i0^2/g^3"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "turns on both legs of a horseshoe magnet, pole_area of one pole; iron and stray field left out (10 "
        "to 20 % less force). Without a control loop "
        "it cannot float. Landing bearings with half of the gap for when the power fails."
    )
    return out


# ------------------------------------------------------------------ seals, rings, tables


@op(
    "face_seal",
    (
        "d_out",
        "d_in",
        "d_balance",
        "pressure",
        "spring_pressure",
        "n",
        "friction",
        "pv_max",
        "pressure_shape",
        "flow",
        "cp_rho",
    ),
)
def _face(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    do, di, db = (
        need(p, "d_out", "length"),
        need(p, "d_in", "length"),
        need(p, "d_balance", "length"),
    )
    if not di < db < do * 1.5 or di >= do:
        raise _bad(
            "params: d_in below d_out; d_balance, where the moving ring slides on its shaft, near them."
        )
    press, spring = need(p, "pressure", "pressure"), _opt(p, "spring_pressure", "pressure", 0.15e6)
    shape, mu = number(p, "pressure_shape", None, 0.5), number(p, "friction", None, 0.1)
    speed = need(p, "n", "angular_velocity") * (do + di) / 4
    area = math.pi / 4 * (do * do - di * di)
    balance = (do * do - db * db) / (do * do - di * di)
    face = press * (balance - shape) + spring
    heat = mu * max(face, 0.0) * area * speed
    out: dict[str, Any] = {
        "balance": balance,
        "face_pressure": face,
        "speed": speed,
        "pv": max(face, 0.0) * speed,
        "friction_power": heat,
        "closing_force": (press * balance + spring) * area,
    }
    fine = face > 0
    words = [
        f"balance {fmt_sig(balance, 3)}, {fmt_sig(face / 1e6, 3)} MPa on the faces at {fmt_sig(speed, 3)} "
        f"m/s: pv {fmt_sig(out['pv'] / 1e6, 3)} MPa m/s",
        f"{fmt_sig(heat, 3)} W of heat",
    ]
    if not fine:
        words.append("the fluid OPENS the faces: more balance or a stronger spring")
    if p.get("pv_max") is not None:
        limit = number(p, "pv_max", None, 1.0)
        fine &= out["pv"] <= limit
        words.append(f"{fmt_sig(limit / 1e6, 3)} MPa m/s allowed: {_say(out['pv'] <= limit)}")
    if p.get("flow") is not None:
        out["fluid_warming"] = heat / (
            need(p, "flow", "flow_rate") * number(p, "cp_rho", None, 4.17e6)
        )
        words.append(f"the flushing fluid warms by {fmt_sig(out['fluid_warming'], 2)} K")
    out["ok"] = fine
    _set(
        ctx,
        out,
        {
            "face_pressure": "Pa",
            "speed": "m/s",
            "pv": "W/m2",
            "friction_power": "W",
            "closing_force": "N",
            "fluid_warming": "K",
        },
    )
    ctx.formula = "B = (do^2 - db^2)/(do^2 - di^2); pf = p (B - K) + ps; P = mu pf A v, v at the mean diameter"
    ctx.formatted = sentence(words)
    ctx.warn(
        "Pressure on the outside of the faces. Balance 0.65 to 0.85 above 1 MPa, 1.1 to 1.2 is unbalanced. "
        "friction 0.07 for carbon on silicon carbide in "
        "water, 0.1 and more when dry; pressure_shape 0.5 for parallel faces; pv_max in Pa m/s from the "
        "maker of the pair. Never run it dry."
    )
    return out


@op(
    "slewing_ring",
    (
        "F_axial",
        "F_radial",
        "M",
        "d",
        "balls",
        "contact_deg",
        "C0",
        "ball_max",
        "bolts",
        "bolt_circle",
        "bolt_force",
        "friction",
    ),
)
def _slewing(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    axial, radial, moment = (
        _opt(p, "F_axial", "force", 0.0),
        _opt(p, "F_radial", "force", 0.0),
        _opt(p, "M", "torque", 0.0),
    )
    d, n = need(p, "d", "length"), _count(p, "balls", 2000)
    a = math.radians(_angle(p, "contact_deg", 20, 75, 45.0))
    if not axial + radial + moment:
        raise _bad("Give F_axial, F_radial or M.")
    most = (axial + 4 * moment / d) / (n * math.sin(a)) + 2.5 * radial / (n * math.cos(a))
    equal = axial + 4.37 * moment / d + 3.44 * radial
    out: dict[str, Any] = {
        "ball_load_max": most,
        "equivalent_axial": equal,
        "friction_torque": number(p, "friction", None, 0.006)
        / 2
        * (4.4 * moment + axial * d + 2.2 * radial * d),
    }
    fine = True
    words = [
        f"{fmt_sig(most, 4)} N on the worst ball; equal to {fmt_sig(equal / 1e3, 4)} kN along the axis"
    ]
    if p.get("C0") is not None:
        out["static_safety"] = need(p, "C0", "force") / equal
        fine &= out["static_safety"] >= 1.5
        words.append(
            f"static safety {fmt_sig(out['static_safety'], 3)}: {_say(out['static_safety'] >= 1.5)}"
        )
    if p.get("ball_max") is not None:
        fine &= most <= need(p, "ball_max", "force")
    if p.get("bolts") is not None:
        z, circle = _count(p, "bolts", 400), need(p, "bolt_circle", "length")
        pull = max(0.0, 4 * moment / (circle * z) - axial / z)
        out["bolt_pull"] = pull
        words.append(f"{fmt_sig(pull, 4)} N of pull on the worst of {z} bolts")
        if p.get("bolt_force") is not None:
            out["bolt_safety"] = need(p, "bolt_force", "force") / pull if pull else math.inf
            fine &= out["bolt_safety"] >= 1.5
    words.append(f"about {fmt_sig(out['friction_torque'], 3)} N m to turn it")
    out["ok"] = fine
    _set(ctx, out, {"ball_load_max equivalent_axial bolt_pull": "N", "friction_torque": "N m"})
    ctx.formula = "ball: (Fa + 4 M/d)/(z sin a) + 2.5 Fr/(z cos a); static: Fa + 4.37 M/d + 3.44 Fr; bolt: 4 M/(D z) - Fa/z"
    ctx.formatted = sentence(words)
    ctx.warn(
        "One row of balls on four points, stiff and flat seats: soft ones put the load on few balls. Times "
        "the factor of the machine (1.1 to 2) before it. "
        "friction 0.006 is usual for a preloaded ring without load: the maker measures it. Bolts tightened "
        "to hold the seat closed."
    )
    return out


_CONES = {
    "7/24": 24 / 7,
    "1:10": 10.0,
    "1:12": 12.0,
    "1:16": 16.0,
    "1:20": 20.0,
    "1:30": 30.0,
    "1:50": 50.0,
}


@op(
    "cone_taper",
    (
        "D",
        "d",
        "length",
        "taper",
        "angle_deg",
        "sine_bar",
        "tilt1_deg",
        "tilt2_deg",
        "tolerance_deg",
        "friction",
        "F",
    ),
)
def _cone(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    words = []
    if p.get("tilt1_deg") is not None:
        x, y = (math.tan(math.radians(_angle(p, k, -80, 80))) for k in ("tilt1_deg", "tilt2_deg"))
        steep = math.atan(math.hypot(x, y))
        out |= {
            "true_angle_deg": math.degrees(steep),
            "direction_deg": math.degrees(math.atan2(y, x)),
            "second_turn_deg": math.degrees(math.atan(y * math.cos(math.atan(x)))),
        }
        words.append(
            f"a face that leans by both angles is {fmt_sig(out['true_angle_deg'], 6)} degrees steep, towards "
            f"{fmt_sig(out['direction_deg'], 5)} degrees; on a "
            f"vice turned by the first angle turn the second axis by {fmt_sig(out['second_turn_deg'], 6)}"
        )
        half = None
    else:
        sizes = {
            k: need(p, k, "length") if p.get(k) is not None else None for k in ("D", "d", "length")
        }
        known = [k for k in ("taper", "angle_deg") if p.get(k) is not None]
        if len(known) == 2:
            raise _bad("Give taper or angle_deg, not both.")
        if p.get("taper") is not None:
            raw = p["taper"]
            if isinstance(raw, str) and raw in _CONES:
                one = _CONES[raw]
            elif isinstance(raw, str) and raw.startswith("1:"):
                one = (
                    number({"taper": raw[2:]}, "taper", None, 1.0)
                    if raw[2:].replace(".", "", 1).isdigit()
                    else 0.0
                )
            else:
                one = number(p, "taper", None, 1.0)
            if one <= 0:
                raise _bad(f"params.taper: 20 for 1:20, or one of {', '.join(_CONES)}.")
            half = math.atan(0.5 / one)
        elif p.get("angle_deg") is not None:
            half = math.radians(_angle(p, "angle_deg", 0.01, 170)) / 2
        elif sizes["D"] is not None and sizes["d"] is not None and sizes["length"] is not None:
            half = math.atan((sizes["D"] - sizes["d"]) / 2 / sizes["length"])
            if half <= 0:
                raise _bad("params: D, the large diameter, is above d.")
        else:
            raise _bad(
                "Give taper or angle_deg, or D, d and length.",
                '{"taper": "7/24", "D": [44.45, "mm"], "length": [65.4, "mm"]}',
            )
        slope = 2 * math.tan(half)
        big, small, long = sizes["D"], sizes["d"], sizes["length"]
        if known:
            if big is not None and small is not None:
                if long is not None:
                    raise _bad("Too many data: leave out one of D, d, length.")
                long = (big - small) / slope
            elif long is not None and big is not None:
                small = big - slope * long
            elif long is not None and small is not None:
                big = small + slope * long
        if long is not None and (long <= 0 or (small is not None and small < 0)):
            raise _bad("This cone closes before the end of its length.")
        out |= {
            "angle_deg": math.degrees(2 * half),
            "half_angle_deg": math.degrees(half),
            "taper_1_to": 1 / slope,
        }
        for k, value in (("D", big), ("d", small), ("length", long)):
            if value is not None:
                out[k] = value
        words.append(
            f"cone 1:{fmt_sig(1 / slope, 6)}, {fmt_sig(out['angle_deg'], 7)} degrees, half "
            f"{fmt_sig(out['half_angle_deg'], 7)}"
        )
        if big is not None and small is not None and long is not None:
            words.append(
                f"from {fmt_sig(big * 1e3, 6)} to {fmt_sig(small * 1e3, 6)} mm in {fmt_sig(long * 1e3, 6)} mm"
            )
        if p.get("tolerance_deg") is not None:
            if long is None:
                raise _bad("params.tolerance_deg needs the length.")
            out["diameter_error"] = (
                2
                * long
                * (
                    math.tan(half + math.radians(need(p, "tolerance_deg", None)) / 2)
                    - math.tan(half)
                )
            )
            words.append(
                f"the tolerance of the angle is {fmt_sig(out['diameter_error'] * 1e6, 3)} um on the diameter"
            )
        mu = number(p, "friction", None, 0.12)
        out["self_locking"] = math.tan(half) < mu
        words.append(
            "it holds by itself"
            if out["self_locking"]
            else "it comes loose by itself: a drawbar holds it"
        )
        if p.get("F") is not None and big is not None and small is not None:
            push = need(p, "F", "force")
            out["torque"] = mu * push * (big + small) / 4 / (math.sin(half) + mu * math.cos(half))
            out["release_force"] = (
                push
                * max(0.0, mu * math.cos(half) - math.sin(half))
                / (mu * math.cos(half) + math.sin(half))
            )
            words.append(
                f"pushed with {fmt_sig(push, 4)} N it holds {fmt_sig(out['torque'], 4)} N m and needs "
                f"{fmt_sig(out['release_force'], 3)} N to come out"
            )
    if p.get("sine_bar") is not None:
        bar = need(p, "sine_bar", "length")
        angle = math.radians(out["true_angle_deg"]) if half is None else 2 * half
        out["sine_blocks"] = bar * math.sin(angle)
        words.append(
            f"{fmt_sig(out['sine_blocks'] * 1e3, 7)} mm of blocks under a sine bar of {fmt_sig(bar * 1e3, 5)} mm"
        )
    _set(
        ctx,
        out,
        {
            "angle_deg half_angle_deg true_angle_deg direction_deg second_turn_deg": "deg",
            "D d length diameter_error sine_blocks": "m",
            "torque": "N m",
            "release_force": "N",
        },
    )
    ctx.formula = (
        "1/taper = (D - d)/L = 2 tan(a/2); two tilts: tan^2 = tan^2 + tan^2; sine bar h = L sin a; "
        "T = mu F dm/(2 (sin + mu cos))"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        'taper as 20, "1:20" or "7/24" (spindles of machine tools).'
        " Each Morse cone has its own taper, about 1:20: take it from its table."
    )
    return out
