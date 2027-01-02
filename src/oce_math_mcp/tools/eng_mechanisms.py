"""eng_calc: gears and mechanisms that the handbooks have (D214): involute function, accuracy of gears, spiral bevel and hypoid
pairs, face gears, differentials, intermittent gears, ribbed belts, belts round several pulleys, link chains, toggles,
pantographs, data of the Earth, mixtures.
"""

from __future__ import annotations

import math
from typing import Any

from scipy.optimize import brentq

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need
from .eng_design import number, op, sentence
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt

_G = 9.80665


def _mm(v: float, digits: int = 5) -> str:
    return fmt_sig(v * 1e3, digits)


def inv(a: float) -> float:
    return math.tan(a) - a


def arc_inv(v: float) -> float:
    """Angle in rad whose involute is v."""
    return float(brentq(lambda a: inv(a) - v, 0.0, 1.57, xtol=1e-15))  # pyright: ignore[reportArgumentType]


@op("involute_function", ("angle_deg", "inv", "base_d", "at_d", "tooth_thickness", "thickness_d"))
def _involute(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    ways = [k for k in ("angle_deg", "inv", "base_d") if p.get(k) is not None]
    if len(ways) != 1:
        raise _bad("Give angle_deg, or inv, or base_d with at_d.", '{"angle_deg": 20}')
    if ways[0] != "base_d" and any(
        p.get(k) is not None for k in ("at_d", "tooth_thickness", "thickness_d")
    ):
        raise _bad("at_d, tooth_thickness and thickness_d count with base_d.")
    if ways[0] == "angle_deg":
        a = math.radians(need(p, "angle_deg", None))
        if a >= math.pi / 2:
            raise _bad("params.angle_deg stays below 90.")
    elif ways[0] == "inv":
        a = arc_inv(need(p, "inv", None))
    else:
        base, at = need(p, "base_d", "length"), need(p, "at_d", "length")
        if at < base:
            raise _bad("Inside the base circle there is no involute: at_d is larger than base_d.")
        a = math.acos(base / at)
    out: dict[str, Any] = {"angle_deg": math.degrees(a), "inv": inv(a)}
    said = [f"inv({math.degrees(a):.6g} deg) = {inv(a):.8f}"]
    if p.get("tooth_thickness") is not None:
        base, at = need(p, "base_d", "length"), need(p, "at_d", "length")
        where = need(p, "thickness_d", "length")
        if where < base:
            raise _bad(
                "params.thickness_d, where the thickness is known, is outside the base circle."
            )
        s = at * (
            need(p, "tooth_thickness", "length") / where + inv(math.acos(base / where)) - inv(a)
        )
        out["thickness_there"] = s
        said.append(
            f"the tooth is {_mm(s)} mm thick there"
            if s > 0
            else "the tooth is already pointed there"
        )
        ctx.units = {"thickness_there": "m"}
    ctx.formula = "inv a = tan a - a; cos a = base d / d; s = d (s0 / d0 + inv a0 - inv a)"
    ctx.formatted = sentence(said)
    return out


@op("gear_accuracy", ("m", "z", "b", "grade", "v"))
def _accuracy(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, z, b = need(p, "m", "length") * 1e3, _count(p, "z", lo=5), need(p, "b", "length") * 1e3
    d = m * z
    if not (0.5 <= m <= 70 and 5 <= d <= 10000 and 4 <= b <= 1000):
        raise _bad(
            "The grades hold for modules 0.5 to 70 mm, diameters 5 to 10,000 mm, widths 4 to 1,000 mm."
        )
    if p.get("grade") is None:
        v = need(p, "v", "velocity")
        g = next(
            (k for top, k in ((2, 10), (4, 9), (8, 8), (15, 7), (25, 6), (50, 5)) if v <= top), 4
        )
    else:
        g = _count(p, "grade")
        if g > 12:
            raise _bad("params.grade goes from 1, the finest, to 12.")

    def mean(v: float, steps: tuple[float, ...]) -> float:
        i = next(k for k in range(1, len(steps)) if v <= steps[k])
        return math.sqrt(steps[i - 1] * steps[i])

    dm = mean(d, (5, 20, 50, 125, 280, 560, 1000, 1600, 2500, 4000, 6000, 8000, 10000))
    mm = mean(m, (0.5, 2, 3.5, 6, 10, 16, 25, 40, 70))
    bm = mean(b, (4, 10, 20, 40, 80, 160, 250, 400, 650, 1000))
    five = {
        "single_pitch": 0.3 * (mm + 0.4 * math.sqrt(dm)) + 4,
        "total_pitch": 0.3 * mm + 1.25 * math.sqrt(dm) + 7,
        "profile": 3.2 * math.sqrt(mm) + 0.22 * math.sqrt(dm) + 0.7,
        "helix": 0.1 * math.sqrt(dm) + 0.63 * math.sqrt(bm) + 4.2,
    }
    five["runout"] = 0.8 * five["total_pitch"]
    step = math.sqrt(2) ** (g - 5)
    out: dict[str, Any] = {"grade": g, "d": d / 1e3} | {k: v * step * 1e-6 for k, v in five.items()}
    said = [
        f"grade {g}",
        ", ".join(f"{k.replace('_', ' ')} {fmt_sig(v * step, 3)} um" for k, v in five.items()),
    ]
    how = (
        "hobbed or shaped, cast or moulded"
        if g >= 10
        else "hobbed"
        if g >= 8
        else "shaved, or hobbed with care"
        if g == 7
        else "ground"
    )
    said.append(f"usually {how}")
    ctx.warn(
        "Formulas of ISO 1328-1 of 1995, before the rounding: the edition of "
        "2013 has others, close to these. Write the edition on the drawing."
    )
    if p.get("grade") is None:
        ctx.warn(
            "The grade was chosen by the speed at the pitch line, by common practice: noise can ask for a finer one."
        )
    ctx.formula = (
        "grade 5: fpt = 0.3 (m + 0.4 d^0.5) + 4; Fp = 0.3 m + 1.25 d^0.5 + 7; Fa = 3.2 m^0.5 + 0.22 d^0.5 + 0.7; "
        "Fb = 0.1 d^0.5 + 0.63 b^0.5 + 4.2; x 1.414 a grade"
    )
    _set(ctx, out, {"d single_pitch total_pitch profile helix runout": "m"})
    ctx.formatted = sentence(said)
    return out


@op(
    "spiral_bevel",
    (
        "z1",
        "z2",
        "T",
        "d_mean",
        "spiral_deg",
        "pressure_deg",
        "shaft_angle_deg",
        "pinion_hand",
        "pinion_turns",
        "gear_spiral_deg",
        "n1",
    ),
)
def _spiral(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    z1, z2 = _count(p, "z1", lo=3), _count(p, "z2", lo=3)
    torque, d = need(p, "T", "torque"), need(p, "d_mean", "length")
    spiral = math.radians(number(p, "spiral_deg", None, 35.0) if p.get("spiral_deg") != 0 else 0.0)
    press, both = (
        math.radians(_opt(p, "pressure_deg", None, 20.0)),
        math.radians(_opt(p, "shaft_angle_deg", None, 90.0)),
    )
    if spiral >= math.radians(60):
        raise _bad("params.spiral_deg stays below 60.")
    ratio = z2 / z1
    one = math.atan2(math.sin(both), ratio + math.cos(both))
    two = both - one
    hand = choice(p, "pinion_hand", ("left", "right"), "left")
    turns = choice(
        p, "pinion_turns", ("clockwise", "counterclockwise"), "clockwise"
    )  # seen from behind the pinion, towards the apex
    # the convex or the concave flank drives: the sign of the part that the spiral adds
    sign = 1 if (hand == "left") == (turns == "clockwise") else -1
    ft = 2 * torque / d
    a, c = math.tan(press) / math.cos(spiral), math.tan(spiral)
    out: dict[str, Any] = {
        "ratio": ratio,
        "cone_pinion_deg": math.degrees(one),
        "cone_gear_deg": math.degrees(two),
        "F_tangent": ft,
    }
    out["F_axial_pinion"] = ft * (a * math.sin(one) + sign * c * math.cos(one))
    out["F_radial_pinion"] = ft * (a * math.cos(one) - sign * c * math.sin(one))
    out["F_axial_gear"] = ft * (a * math.sin(two) - sign * c * math.cos(two))
    out["F_radial_gear"] = ft * (a * math.cos(two) + sign * c * math.sin(two))
    said = [
        f"cones {fmt_sig(math.degrees(one), 4)} and {fmt_sig(math.degrees(two), 4)} degrees",
        f"tangent {fmt_sig(ft, 4)} N",
    ]
    said.append(
        f"pinion: axial {fmt_sig(out['F_axial_pinion'], 4)}, radial {fmt_sig(out['F_radial_pinion'], 4)} "
        f"N; wheel: axial {fmt_sig(out['F_axial_gear'], 4)}, radial {fmt_sig(out['F_radial_gear'], 4)} N"
    )
    if out["F_axial_pinion"] < 0:
        ctx.warn(
            "The pinion is pulled towards the apex, into the wheel: without "
            "play in its bearings it jams. Change the hand of the spiral."
        )
    if p.get("gear_spiral_deg") is not None:
        other = math.radians(need(p, "gear_spiral_deg", None))
        if other >= spiral:
            raise _bad(
                "In a hypoid pair the spiral of the pinion is larger than that of the wheel."
            )
        big = ratio * math.cos(other) / math.cos(spiral)
        out["d_gear_mean"] = d * ratio * math.cos(spiral) / math.cos(other)
        out["pinion_growth"] = ratio / (out["d_gear_mean"] / d)
        out["enlarged"] = big / ratio
        said.append(
            f"hypoid: the pinion is {fmt_sig(out['enlarged'], 4)} times that of the same pair without offset"
        )
        if p.get("n1") is not None:
            v = need(p, "n1", "angular_velocity") * d / 2
            out["sliding_speed"] = v * (math.sin(spiral) - math.cos(spiral) * math.tan(other))
            said.append(
                f"it slides along the teeth at {fmt_sig(out['sliding_speed'], 3)} m/s: oil for hypoid gears (GL-5)"
            )
    elif p.get("n1") is not None:
        out["v"] = need(p, "n1", "angular_velocity") * d / 2
        said.append(f"{fmt_sig(out['v'], 3)} m/s at the mean circle")
    ctx.warn(
        "Axial is positive away from the apex. clockwise is seen from behind the pinion, looking at the apex."
    )
    ctx.formula = (
        "Fa = Ft (tan a sin cone / cos b +- tan b cos cone); Fr = Ft (tan a cos cone / cos b -+ tan b sin cone); "
        "hypoid: d2 / d1 = i cos b1 / cos b2"
    )
    _set(
        ctx,
        out,
        {
            "F_tangent F_axial_pinion F_radial_pinion F_axial_gear F_radial_gear": "N",
            "d_gear_mean": "m",
            "sliding_speed v": "m/s",
        },
    )
    ctx.formatted = sentence(said)
    return out


@op("face_gear", ("m", "z1", "z2", "pressure_deg", "addendum"))
def _face(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, z1, z2 = need(p, "m", "length"), _count(p, "z1", lo=8), _count(p, "z2", lo=12)
    a0 = math.radians(_opt(p, "pressure_deg", None, 20.0))
    if z2 < 3 * z1:
        ctx.warn("Below a ratio of about 3 the teeth of a face gear become too narrow.")
    i, r1 = z2 / z1, m * z1 / 2
    base = r1 * math.cos(a0)
    tip = (
        number(p, "addendum", None, 1.0) * m
    )  # the tooth of the face gear rises this much above the pitch line

    def top(radius: float) -> float:
        """Thickness of the tip of the tooth of the face gear at a distance from its axis."""
        r = radius / i  # circle of the pinion that rolls there
        a = math.acos(base / r)
        space = 2 * r * (math.pi / 2 / z1 - inv(a0) + inv(a))
        return space - 2 * (r - r1 + tip) * math.tan(a)

    inner = base * i
    pitch = r1 * i
    outer = float(brentq(top, pitch, 3 * pitch))  # pyright: ignore[reportArgumentType]
    out: dict[str, Any] = {
        "ratio": i,
        "pitch_radius": pitch,
        "inner_radius_limit": inner,
        "outer_radius_pointed": outer,
        "width_most": outer - inner,
        "tip_at_pitch": top(pitch),
    }
    said = [
        f"ratio {fmt_sig(i, 4)}",
        f"teeth between {_mm(inner)} and {_mm(outer)} mm of radius",
        f"at most {_mm(outer - inner, 4)} mm wide, or {fmt_sig((outer - inner) / m, 3)} modules",
    ]
    ctx.warn(
        "Inside, the flank stands up straight and the cutter digs the foot a little before "
        "this limit; outside, the tip is a knife. Stay 0.5 to 1 module away from both."
    )
    ctx.formula = (
        "at radius R the pinion rolls on r = R / i with cos a = rb / r; "
        "the inner limit is i rb, the outer where the tip is pointed"
    )
    _set(
        ctx,
        out,
        {"pitch_radius inner_radius_limit outer_radius_pointed width_most tip_at_pitch": "m"},
    )
    ctx.formatted = sentence(said)
    return out


@op(
    "gear_differential",
    ("T", "ratio", "n", "lock", "track", "radius", "grip_left", "grip_right", "wheel_r", "bias"),
)
def _differential(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("lock") is not None and p.get("bias") is not None:
        raise _bad("Give lock, a share from 0 to 1, or bias, the ratio of the two torques.")
    lock = need(p, "lock", None, positive=False) if p.get("lock") is not None else 0.0
    if p.get("bias") is not None:
        tbr = need(p, "bias", None)
        if tbr < 1:
            raise _bad("params.bias is 1 for an open differential, or more.")
        lock = (tbr - 1) / (tbr + 1)
    if not 0 <= lock <= 1:
        raise _bad("params.lock goes from 0, open, to 1, locked.")
    gear = number(p, "ratio", None, 1.0)
    case = need(p, "T", "torque") * gear
    out: dict[str, Any] = {
        "T_case": case,
        "T_slow_most": case * (1 + lock) / 2,
        "T_fast_least": case * (1 - lock) / 2,
        "bias": None if lock == 1 else (1 + lock) / (1 - lock),
    }
    said = [
        f"{fmt_sig(case, 4)} N m on the case",
        f"up to {fmt_sig(out['T_slow_most'], 4)} N m to the slow wheel, {fmt_sig(out['T_fast_least'], 4)} to the fast one",
    ]
    if p.get("n") is not None:
        w = need(p, "n", "angular_velocity") / gear
        turn = (
            need(p, "track", "length") / (2 * need(p, "radius", "length"))
            if p.get("radius") is not None
            else 0.0
        )
        out |= {"w_case": w, "w_outer": w * (1 + turn), "w_inner": w * (1 - turn)}
        said.append(
            f"wheels at {fmt_sig(out['w_outer'] * 30 / math.pi, 4)} and {fmt_sig(out['w_inner'] * 30 / math.pi, 4)} rpm"
        )
    elif p.get("radius") is not None:
        raise _bad("params.radius of the curve counts with n and track.")
    if p.get("grip_left") is not None or p.get("grip_right") is not None:
        r = need(p, "wheel_r", "length")
        left, right = (need(p, k, "force", positive=False) for k in ("grip_left", "grip_right"))
        weak, strong = sorted((left, right))
        if min(left, right) < 0:
            raise _bad("The grip of a wheel is a force from 0.")
        # the weak wheel gives its grip, the strong one as much more as the lock allows
        carried = strong if lock == 1 else min(strong, weak * (1 + lock) / (1 - lock))
        pull = min(weak + carried, case / r)
        out |= {
            "pull": pull,
            "pull_open": min(2 * weak, case / r),
            "pull_locked": min(weak + strong, case / r),
        }
        said.append(
            f"it pulls {fmt_sig(pull, 4)} N; open it would pull "
            f"{fmt_sig(out['pull_open'], 4)}, locked {fmt_sig(out['pull_locked'], 4)} N"
        )
        if weak == 0 and lock < 1:
            ctx.warn(
                "With one wheel in the air a differential that locks by torque "
                "does nothing: only a preload, a lock or the brake helps."
            )
    ctx.formula = "w1 + w2 = 2 w case; T1 + T2 = T case; T1 / T2 <= (1 + lock) / (1 - lock)"
    _set(
        ctx,
        out,
        {
            "T_case T_slow_most T_fast_least": "N*m",
            "w_case w_outer w_inner": "rad/s",
            "pull pull_open pull_locked": "N",
        },
    )
    ctx.formatted = sentence(said)
    return out


@op("intermittent_gear", ("teeth_cut", "teeth_full", "z2", "stops", "n1", "m", "J", "sectors"))
def _intermittent(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    full, z2 = _count(p, "teeth_full", lo=8), _count(p, "z2", lo=6)
    k = _count(p, "sectors", 1)
    if p.get("teeth_cut") is not None:
        cut = _count(p, "teeth_cut")
    else:
        stops = _count(p, "stops", lo=1)
        if z2 % stops:
            raise _bad(
                f"The {z2} teeth of the driven wheel cannot be divided in {stops} equal steps."
            )
        cut = z2 // stops
    if cut * k >= full:
        raise _bad(
            "The teeth left on the driver, in all its sectors, are fewer "
            "than those of the full wheel: some of the turn has to be empty."
        )
    share_on = cut * k / full
    step = 2 * math.pi * cut / z2
    out: dict[str, Any] = {
        "teeth_cut": cut,
        "step_deg": math.degrees(step),
        "move_share": share_on,
        "stops_in_a_turn": z2 / math.gcd(z2, cut),
        "turns_for_one": z2 / (cut * k),
    }
    said = [
        f"{cut} teeth on {full} in each of {k} sectors",
        f"step {fmt_sig(math.degrees(step), 5)} degrees",
        f"moves {fmt_sig(share_on * 100, 4)} % of the time",
    ]
    if p.get("n1") is not None:
        w1 = need(p, "n1", "angular_velocity")
        w2 = w1 * full / z2
        out |= {"w2": w2, "time_step": step / w2, "time_stop": 2 * math.pi / w1 / k - step / w2}
        said.append(f"step {fmt_sig(out['time_step'], 4)} s, stop {fmt_sig(out['time_stop'], 4)} s")
        if p.get("J") is not None:
            out["energy_of_the_shock"] = 0.5 * need(p, "J", "mass_moment") * w2**2
            said.append(f"shock of {fmt_sig(out['energy_of_the_shock'], 3)} J at every start")
        if p.get("m") is not None and w2 * need(p, "m", "length") * z2 / 2 > 0.5:
            ctx.warn(
                "The first tooth hits at more than 0.5 m/s: use an indexing cam or a geneva_wheel, which start from rest."
            )
    elif p.get("J") is not None:
        raise _bad("params.J counts with n1.")
    ctx.warn(
        "A rim on the driver and a hollow on the driven wheel hold it while it "
        "stands. Lower the first and the last tooth, or they meet tip on tip."
    )
    ctx.formula = "step = 360 cut / z2; share of time = cut sectors / full; w2 = w1 full / z2"
    _set(ctx, out, {"w2": "rad/s", "time_step time_stop": "s", "energy_of_the_shock": "J"})
    ctx.formatted = sentence(said)
    return out


# ------------------------------------------------------------------ belts and chains

# ribbed belts: pitch of the ribs and least pulley, mm
_RIBS = {"PH": (1.6, 13), "PJ": (2.34, 20), "PK": (3.56, 45), "PL": (4.7, 75), "PM": (9.4, 180)}


@op(
    "ribbed_belt",
    ("profile", "P", "n1", "d1", "d2", "C", "rib_force", "mu", "service", "ribs", "mass_per_rib"),
)
def _ribbed(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    name = choice(p, "profile", tuple(_RIBS), "PJ")
    pitch, least = _RIBS[name]
    d1, d2, c = need(p, "d1", "length"), need(p, "d2", "length"), need(p, "C", "length")
    if c <= (d1 + d2) / 2:
        raise _bad("params.C, between the axes, is larger than the sum of the two radii.")
    small = min(d1, d2)
    w = need(p, "n1", "angular_velocity")
    v = w * d1 / 2
    power = need(p, "P", "power") * number(p, "service", None, 1.2)
    lean = math.asin(abs(d2 - d1) / (2 * c))
    wrap = math.pi - 2 * lean
    length = 2 * c * math.cos(lean) + math.pi * (d1 + d2) / 2 + lean * abs(d2 - d1)
    mu = number(p, "mu", None, 0.35) / math.sin(math.radians(20))  # wedge of 40 degrees
    grow = math.exp(min(mu * wrap, 2.5))  # ribbed belts are not loaded above this: they would creep
    useful = power / v
    lost = (
        number(p, "mass_per_rib", None, 0.0) * v * v if p.get("mass_per_rib") is not None else 0.0
    )
    tight = useful * grow / (grow - 1)
    each = need(p, "rib_force", "force") - lost
    if each <= 0:
        raise _bad("At this speed the belt carries only itself: slower, or smaller pulleys.")
    need_ribs = math.ceil(tight / each - 1e-9)
    ribs = _count(p, "ribs", need_ribs)
    out: dict[str, Any] = {
        "ribs_needed": need_ribs,
        "ribs": ribs,
        "belt_width": ribs * pitch / 1e3,
        "length": length,
        "wrap_small_deg": math.degrees(wrap),
        "v": v,
        "pull": useful,
    }
    still = (tight + tight / grow) / 2 + ribs * lost
    out["tension_still"] = still
    out["shaft_load"] = 2 * still * math.sin(wrap / 2)
    out["ok"] = ribs >= need_ribs and small * 1e3 >= least and v <= 60
    said = [
        f"{name}: {need_ribs} ribs, {fmt_sig(need_ribs * pitch, 4)} mm wide",
        f"length {_mm(length)} mm, wrap {fmt_sig(math.degrees(wrap), 4)} degrees",
        f"{fmt_sig(v, 4)} m/s, load on the shafts {fmt_sig(out['shaft_load'], 4)} N",
    ]
    if small * 1e3 < least:
        said.append(f"pulley TOO SMALL: {name} wants {least} mm")
    if ribs < need_ribs:
        said.append("too few ribs")
    ctx.warn(
        "rib_force, the largest pull on a rib, is in the catalogue of the "
        "belt: with the life, the diameter and the steel or polyester cords."
    )
    ctx.formula = (
        "T1 / T2 = exp(mu wrap / sin 20) up to 12; ribs = T1 / force of a rib; "
        "L = 2 C cos b + pi (d1 + d2) / 2 + b (d2 - d1)"
    )
    _set(ctx, out, {"belt_width length": "m", "v": "m/s", "pull tension_still shaft_load": "N"})
    ctx.formatted = sentence(said)
    return out


def belt_path(
    wheels: list[tuple[float, float, float, int]],
) -> tuple[float, list[float], list[float]]:
    """Length, wrap angles and free spans of a belt round wheels (x, y, radius, side), in the order in which it meets them.

    side 1: the wheel is inside the loop, run counterclockwise; -1: it pushes on the back.
    """
    n = len(wheels)
    leave, meet, spans = [0.0] * n, [0.0] * n, []
    for i in range(n):
        x1, y1, r1, s1 = wheels[i]
        x2, y2, r2, s2 = wheels[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        far = math.hypot(dx, dy)
        k = s1 * r1 - s2 * r2
        if far <= abs(k) or far < r1 + r2:
            raise _bad(f"Wheels {i + 1} and {(i + 1) % n + 1} touch or lie one in the other.")
        go = math.atan2(dy, dx) + math.asin(k / far)  # direction of the span
        spans.append(math.sqrt(far**2 - k**2))
        leave[i], meet[(i + 1) % n] = go, go
    wraps = [(s * (leave[i] - meet[i])) % (2 * math.pi) for i, (_, _, _, s) in enumerate(wheels)]
    return (
        sum(spans) + sum(w * r for w, (_, _, r, _) in zip(wraps, wheels, strict=True)),
        wraps,
        spans,
    )


@op("belt_path", ("pulleys", "unit", "length_wanted", "move", "direction_deg"))
def _path(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("pulleys")
    f = {"mm": 1e-3, "m": 1.0, "in": 0.0254}[choice(p, "unit", ("mm", "m", "in"), "mm")]
    if (
        not isinstance(raw, list)
        or not 2 <= len(raw) <= 12
        or not all(isinstance(r, list) and len(r) in (3, 4) for r in raw)
    ):
        raise _bad(
            "params.pulleys: 2 to 12 rows [x, y, pitch diameter] or [x, "
            'y, d, "outside"] in the order of the belt, counterclockwise.',
            '{"pulleys": [[0, 0, 60], [200, 0, 100], [100, 120, 40]]}',
        )
    wheels = []
    for r in raw:
        x, y = (need({"pulleys": v}, "pulleys", None, positive=False) * f for v in r[:2])
        if len(r) == 4 and r[3] not in ("inside", "outside"):
            raise _bad('The fourth value of a pulley is "inside" or "outside" of the loop.')
        wheels.append(
            (
                x,
                y,
                need({"pulleys": r[2]}, "pulleys", None) * f / 2,
                -1 if len(r) == 4 and r[3] == "outside" else 1,
            )
        )
    length, wraps, spans = belt_path(wheels)
    out: dict[str, Any] = {
        "length": length,
        "wraps_deg": [math.degrees(w) for w in wraps],
        "spans": spans,
    }
    turn = sum(s * w for w, (_, _, _, s) in zip(wraps, wheels, strict=True))
    if abs(turn - 2 * math.pi) > 1e-6:
        raise _bad(
            "The belt does not close in one turn: give the pulleys in the "
            "order of the belt, counterclockwise, and say which are outside."
        )
    said = [
        f"length {_mm(length, 6)} mm",
        "wrap " + ", ".join(f"{math.degrees(w):.1f}" for w in wraps) + " degrees",
    ]
    if min(wraps) < math.radians(60):
        ctx.warn(
            "A pulley with less than 60 degrees of wrap carries little: it is good only as an idler."
        )
    if p.get("length_wanted") is not None:
        want, k = need(p, "length_wanted", "length"), _count(p, "move")
        if k > len(wheels):
            raise _bad("params.move is the number of the pulley that moves, from 1.")
        a = math.radians(need(p, "direction_deg", None, positive=False))

        def other(s: float) -> float:
            x, y, r, side = wheels[k - 1]
            moved = [
                *wheels[: k - 1],
                (x + s * math.cos(a), y + s * math.sin(a), r, side),
                *wheels[k:],
            ]
            return belt_path(moved)[0] - want

        reach = 0.5 * min(spans)
        try:
            by = float(brentq(other, -reach, reach))  # pyright: ignore[reportArgumentType]
        except (ValueError, Exception):
            raise _bad(
                "Moving that pulley along that direction does not give the length: another direction or another length."
            ) from None
        out["move_by"] = by
        said.append(f"pulley {k} moves {_mm(by, 4)} mm along {math.degrees(a):g} degrees")
    ctx.formula = "straight spans on the common tangents + radius x wrap of each pulley"
    _set(ctx, out, {"length spans move_by": "m"})
    ctx.formatted = sentence(said)
    return out


_GRADES = {"30": 300e6, "40": 400e6, "60": 630e6, "80": 800e6, "100": 1000e6, "120": 1200e6}


@op("link_chain", ("d", "grade", "pitch", "load", "legs", "angle_deg", "pockets", "T", "length"))
def _chain(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d = need(p, "d", "length")
    grade = choice({"grade": str(p.get("grade", "80"))}, "grade", tuple(_GRADES), "80")
    pitch = _opt(p, "pitch", "length", 3 * d)
    if pitch < 2.5 * d:
        raise _bad("params.pitch, inside length of a link, is at least about 2.5 d.")
    area = math.pi / 4 * d**2
    breaks = 2 * area * _GRADES[grade]
    safe = breaks / 4
    out: dict[str, Any] = {
        "breaking_force": breaks,
        "working_load": safe,
        "working_mass": safe / _G,
        "mass_per_metre": area * 7850 * (2 * pitch + 4.57 * d) / pitch,
    }
    said = [
        f"grade {grade}, {_mm(d)} mm: breaks at {fmt_sig(breaks / 1e3, 4)} kN, works to {fmt_sig(safe / _G, 4)} kg on one leg"
    ]
    if p.get("load") is not None:
        legs = _count(p, "legs", 1)
        if legs > 4:
            raise _bad("params.legs: 1 to 4.")
        lean = math.radians(_opt(p, "angle_deg", None, 45.0) if legs > 1 else 0.0)
        if lean > math.radians(60):
            raise _bad("params.angle_deg, from the vertical, is never above 60.")
        sure = min(legs, 3)  # the fourth leg of four hangs loose
        each = need(p, "load", "mass") * _G / (sure * math.cos(lean))
        out |= {"force_on_a_leg": each, "ok": each <= safe}
        said.append(f"{fmt_sig(each / 1e3, 4)} kN on a leg, {'good' if out['ok'] else 'TOO MUCH'}")
    if p.get("pockets") is not None:
        z = _count(p, "pockets", lo=4)
        q = math.pi / 2 / z
        wheel = math.sqrt((pitch / math.sin(q)) ** 2 + (d / math.cos(q)) ** 2)
        out |= {"wheel_d": wheel, "advance": 2 * z * pitch, "ripple": 1 - math.cos(q)}
        said.append(
            f"pocket wheel with {z} pockets: {_mm(wheel)} mm, {_mm(2 * z * pitch)} mm of chain a turn"
        )
        if p.get("T") is not None:
            out["pull_of_the_wheel"] = 2 * need(p, "T", "torque") / wheel
            said.append(f"pulls {fmt_sig(out['pull_of_the_wheel'] / 1e3, 4)} kN")
    elif p.get("T") is not None:
        raise _bad("params.T counts with pockets.")
    if p.get("length") is not None:
        out["mass"] = out["mass_per_metre"] * need(p, "length", "length")
        said.append(f"weighs {fmt_sig(out['mass'], 3)} kg")
    if grade in ("30", "40", "60"):
        ctx.warn("Only chain of grade 80, 100 or 120 with its mark and its paper lifts a load.")
    else:
        ctx.warn(
            "Throw it away with 5 % of stretch or 10 % of wear. Above 200 C it "
            "carries less. A chain hoist works at a lower stress: ask the maker."
        )
    ctx.formula = (
        "breaks = 2 (pi d^2 / 4) x stress of the grade; works = breaks / 4; "
        "wheel = ((t / sin(90/z))^2 + (d / cos(90/z))^2)^0.5"
    )
    _set(
        ctx,
        out,
        {
            "breaking_force working_load force_on_a_leg pull_of_the_wheel": "N",
            "working_mass mass": "kg",
            "mass_per_metre": "kg/m",
            "wheel_d advance": "m",
        },
    )
    ctx.formatted = sentence(said)
    return out


# ------------------------------------------------------------------ linkages, Earth, mixtures


@op(
    "toggle_linkage",
    ("a", "b", "angle_deg", "F", "F_out", "E", "area", "arms", "ratio", "mu", "pin_d"),
)
def _toggle(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("ratio") is not None:
        if any(p.get(k) is not None for k in ("b", "angle_deg", "F", "F_out")):
            raise _bad(
                "With ratio it is a pantograph: give only a, the long arm, and arms if it is a lazy tongs."
            )
        k, a = need(p, "ratio", None), need(p, "a", "length")
        out: dict[str, Any] = {"arm_to_pivot": a / k, "force_ratio": 1 / k, "ratio": k}
        ctx.formula = "pantograph: pivot, guide and pen on one line; arms a and a / k; path k times, force 1 / k"
        ctx.units = {"arm_to_pivot": "m"}
        ctx.formatted = sentence(
            [
                f"pantograph {k:g} to 1: joints at {_mm(a / k)} mm on arms of {_mm(a)} mm",
                f"the far point moves {k:g} times and pushes {fmt_sig(1 / k, 3)} of the force",
            ]
        )
        ctx.warn("Play in the joints is also enlarged by the ratio.")
        return out
    a, b = need(p, "a", "length"), need(p, "b", "length")
    one = math.radians(need(p, "angle_deg", None))  # of the arm a from the line between the ends
    if math.sin(one) * a >= b or one >= math.pi / 2:
        raise _bad(
            "params.angle_deg is the angle of arm a from the straight line: small, a few degrees."
        )
    two = math.asin(a * math.sin(one) / b)
    span = a * math.cos(one) + b * math.cos(two)
    gain = 1 / (math.tan(one) + math.tan(two))
    mu, pin = (
        need(p, k, kind) if p.get(k) is not None else 0.0
        for k, kind in (("mu", None), ("pin_d", "length"))
    )
    if mu:
        # each arm pushes on the edge of the friction circle of its two pins
        lean = [math.asin(min(1.0, mu * pin / s)) for s in (a, b)]
        gain = 1 / (math.tan(one + lean[0]) + math.tan(two + lean[1]))
    sets = _count(p, "arms", 1)
    force = need(p, "F", "force") if p.get("F") is not None else need(p, "F_out", "force") / gain
    push = force * gain
    out = {
        "gain": gain,
        "F": force,
        "F_out": push,
        "stroke_left": a + b - span,
        "angle_b_deg": math.degrees(two),
    }
    # the larger angle sees the larger thrust
    out["thrust_on_an_arm"] = push / math.cos(max(one, two)) / sets
    said = [
        f"gain {fmt_sig(gain, 4)}",
        f"{fmt_sig(force, 4)} N give {fmt_sig(push, 4)} N",
        f"{_mm(a + b - span, 4)} mm left to the dead point",
    ]
    if p.get("area") is not None:
        each = push / sets / (_opt(p, "E", "pressure", 210e9) * need(p, "area", "area"))
        out["shortening"] = each * (a + b)
        said.append(f"the arms shorten {_mm(each * (a + b), 3)} mm")
        if out["shortening"] >= out["stroke_left"]:
            ctx.warn(
                "The arms shorten more than what is left: it goes through the dead point, and stays closed by itself."
            )
    ctx.warn(
        "Near the dead point the force grows without limit and only the "
        "stiffness holds it back: stop the joint, or size the frame for it."
    )
    ctx.formula = "F_out = F / (tan a1 + tan a2); a sin a1 = b sin a2; with friction each angle grows by asin(mu d / arm)"
    _set(ctx, out, {"F F_out thrust_on_an_arm": "N", "stroke_left shortening": "m"})
    ctx.formatted = sentence(said)
    return out


@op("earth_data", ("latitude_deg", "altitude"))
def _earth(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    a, flat = 6378137.0, 1 / 298.257223563
    b, e2 = a * (1 - flat), flat * (2 - flat)
    lat = (
        math.radians(need(p, "latitude_deg", None, positive=False))
        if p.get("latitude_deg") is not None
        else math.radians(45)
    )
    if abs(lat) > math.pi / 2 + 1e-12:
        raise _bad("params.latitude_deg goes from -90 to 90.")
    high = need(p, "altitude", "length", positive=False) if p.get("altitude") is not None else 0.0
    s2 = math.sin(lat) ** 2
    ge, gp = 9.7803253359, 9.8321849378
    k = b * gp / (a * ge) - 1
    g0 = ge * (1 + k * s2) / math.sqrt(1 - e2 * s2)
    spin, gm = 7.292115e-5, 3.986004418e14
    m = spin**2 * a**2 * b / gm
    g = g0 * (1 - 2 / a * (1 + flat + m - 2 * flat * s2) * high + 3 * high**2 / a**2)
    north, east = a * (1 - e2) / (1 - e2 * s2) ** 1.5, a / math.sqrt(1 - e2 * s2)
    out: dict[str, Any] = {
        "g": g, "radius_equator": a, "radius_pole": b, "radius_mean": (2 * a + b) / 3, "flattening": flat,
        "mass": gm / 6.6743e-11, "day_of_the_stars": 2 * math.pi / spin,
        "spin": spin, "speed_of_the_ground": spin * (east + high) * math.cos(lat),
        "degree_of_latitude": north * math.pi / 180, "degree_of_longitude": east * math.cos(lat) * math.pi / 180,
        "surface": 2 * math.pi * a**2 * (1 + (1 - e2) / math.sqrt(e2) * math.atanh(math.sqrt(e2))),
        "volume": 4 / 3 * math.pi * a**2 * b,
    }  # fmt: skip
    out["density"] = out["mass"] / out["volume"]
    said = [
        f"g = {g:.5f} m/s2 at {math.degrees(lat):g} degrees and {high:g} m",
        f"radius {a / 1e3:.3f} km at the equator, {b / 1e3:.3f} km at the pole",
        f"a degree is {out['degree_of_latitude'] / 1e3:.3f} km to the "
        f"north, {out['degree_of_longitude'] / 1e3:.3f} km to the east",
        f"the ground goes at {fmt_sig(out['speed_of_the_ground'], 4)} m/s",
    ]
    if high > 20000:
        ctx.warn("The formula of g with the altitude is good up to about 20 km.")
    if p.get("latitude_deg") is None:
        ctx.warn("Without latitude_deg: at 45 degrees.")
    ctx.formula = "WGS 84 ellipsoid; g of Somigliana, with the altitude to the second order"
    _set(
        ctx,
        out,
        {
            "g": "m/s2",
            "radius_equator radius_pole radius_mean degree_of_latitude degree_of_longitude": "m",
            "mass": "kg",
            "day_of_the_stars": "s",
            "spin": "rad/s",
            "speed_of_the_ground": "m/s",
            "surface": "m2",
            "volume": "m3",
            "density": "kg/m3",
        },
    )
    ctx.formatted = sentence(said)
    return out


@op("mixing", ("contents", "wanted", "amount", "amounts", "prices"))
def _mixing(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("contents")
    if not isinstance(raw, list) or len(raw) < 2:
        raise _bad(
            "params.contents: content of each part, such as [18, 8] in %.",
            '{"contents": [90, 30], "wanted": 60, "amount": 100}',
        )
    c = [need({"contents": v}, "contents", None, positive=False) for v in raw]
    out: dict[str, Any] = {}
    prices = p.get("prices")
    if prices is not None and (not isinstance(prices, list) or len(prices) != len(c)):
        raise _bad("params.prices: one for each part.")
    if p.get("amounts") is not None:
        if p.get("wanted") is not None and p.get("amount") is not None:
            raise _bad(
                "Give amounts to know the content of the mixture, or wanted with amount to know the parts."
            )
        have = p["amounts"]
        if not isinstance(have, list) or len(have) != len(c):
            raise _bad("params.amounts: one for each part.")
        q = [need({"amounts": v}, "amounts", None, positive=False) for v in have]
        if min(q) < 0 or sum(q) <= 0:
            raise _bad("params.amounts are from 0, not all 0.")
        content = sum(a * b for a, b in zip(q, c, strict=True)) / sum(q)
        out["content"] = content
        said = [f"content {fmt_sig(content, 5)}"]
        if p.get("wanted") is not None:
            want = need(p, "wanted", None, positive=False)
            # how much of the first part brings the mixture to what is wanted
            if (want - content) * (c[0] - want) <= 0 and want != content:
                raise _bad(
                    "The first part cannot bring the mixture there: its content is on the wrong side."
                )
            more = 0.0 if want == content else sum(q) * (want - content) / (c[0] - want)
            out["add_of_the_first"] = more
            said.append(f"add {fmt_sig(more, 5)} of the first to have {want:g}")
            q = [q[0] + more, *q[1:]]
    else:
        want, whole = need(p, "wanted", None, positive=False), number(p, "amount", None, 100.0)
        low, high = (
            [i for i, v in enumerate(c) if v < want],
            [i for i, v in enumerate(c) if v > want],
        )
        if want in c and not (low and high):
            q = [whole if i == c.index(want) else 0.0 for i in range(len(c))]
        elif not low or not high:
            raise _bad(
                f"params.wanted {want:g} is not between the contents: no mixture of these gives it."
            )
        elif prices is not None:
            cost = [need({"prices": v}, "prices", None, positive=False) for v in prices]
            # the cheapest mixture of parts with one rule has at most two of them
            best = min(
                ((cost[i] * (c[j] - want) + cost[j] * (want - c[i])) / (c[j] - c[i]), i, j)
                for i in low
                for j in high
            )
            _, i, j = best
            q = [0.0] * len(c)
            q[i], q[j] = (
                whole * (c[j] - want) / (c[j] - c[i]),
                whole * (want - c[i]) / (c[j] - c[i]),
            )
            if want in c and cost[c.index(want)] <= best[0]:
                q = [whole if k == c.index(want) else 0.0 for k in range(len(c))]
        else:
            # cross rule: every poor part is paired with every rich one
            part = [0.0] * len(c)
            for i in low:
                for j in high:
                    part[i] += c[j] - want
                    part[j] += want - c[i]
            q = [whole * v / sum(part) for v in part]
            if len(c) > 2:
                ctx.warn(
                    "With more than two parts many mixtures are good: this is "
                    "the one of the cross rule. Give prices for the cheapest."
                )
        out |= {"amounts": q, "shares": [v / whole for v in q], "content": want}
        said = ["parts " + " : ".join(fmt_sig(v, 5) for v in q)]
    if prices is not None:
        cost = [need({"prices": v}, "prices", None, positive=False) for v in prices]
        out["cost"] = sum(a * b for a, b in zip(q, cost, strict=True))
        said.append(f"cost {fmt_sig(out['cost'], 5)}")
    ctx.formula = (
        "content = sum(amount x content) / sum(amount); "
        "two parts: amounts as the distances from the wanted one, crossed"
    )
    ctx.formatted = sentence(said)
    return out
