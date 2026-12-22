"""eng_calc: motion of 3D printers and CNC firmware, level 25 (D134).

Lengths in mm, speeds in mm/s, accelerations in mm/s^2 (the units of the firmware), unless a key
says otherwise; [value, "unit"] is accepted where a key is a length or a time. The formulas follow
Marlin 2.1 (GPL-3.0; read, not copied): the junction deviation of planner.cpp
(v^2 = a d sin(theta/2) / (1 - sin(theta/2)), cos theta = -u_prev . u), the conversion
JD = 0.4 jerk^2 / a of the Marlin documentation, linear advance (extra E rate K a_e, acceleration cap
E_jerk / (K e_D_ratio)), the ZV input shaper of stepper.cpp (impulses 1/(1+K) and K/(1+K),
K = exp(-zeta pi / sqrt(1 - zeta^2)), delay 1 / (2 f), and its 7-bit fixed-point factor), the delta
kinematics of delta.cpp (towers at 210, 330 and 90 degrees, carriage z = z + sqrt(L^2 - r^2), forward
by trilateration) and CoreXY (A = X + Y, B = X - Y). Shapers ZVD, MZV and EI with their residual
vibration: N. C. Singer, W. P. Seering, Preshaping command inputs to reduce system vibration (1990);
W. Singhose et al. (1994). The trapezoid is the constant-acceleration profile of the planner.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import choice, fmt_sig, integer, need, only, op, qty


def _bad(msg: str, example: str | None = None) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _mm(
    p: dict[str, Any], key: str, *, positive: bool = True, default: float | None = None
) -> float:
    """A length in mm: a plain number is mm, [value, "unit"] is converted."""
    raw = p.get(key)
    if raw is None and default is not None:
        return default
    if isinstance(raw, list):
        v = qty(p, key, "length", positive=positive)
        assert v is not None
        return v * 1000
    return need(p, key, None, positive=positive)


def _num(
    p: dict[str, Any], key: str, default: float | None = None, *, positive: bool = True
) -> float:
    if p.get(key) is None and default is not None:
        return default
    return need(p, key, None, positive=positive)


# ------------------------------------------------------------------ steps_per_mm


@op("steps_per_mm", ("drive", "motor_steps", "microsteps", "belt_pitch", "pulley_teeth", "lead", "gear_ratio",
                     "drive_diameter", "current_steps", "requested", "measured"))  # fmt: skip
def _steps(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    drive = choice(p, "drive", ("belt", "leadscrew", "extruder", "calibrate"))
    allowed = {
        "belt": {"motor_steps", "microsteps", "belt_pitch", "pulley_teeth"},
        "leadscrew": {"motor_steps", "microsteps", "lead", "gear_ratio"},
        "extruder": {"motor_steps", "microsteps", "drive_diameter", "gear_ratio"},
        "calibrate": {"current_steps", "requested", "measured"},
    }[drive]
    only(p, drive, allowed, "drive")
    if drive == "calibrate":
        cur, req, meas = _num(p, "current_steps"), _mm(p, "requested"), _mm(p, "measured")
        new = cur * req / meas
        out: dict[str, Any] = {"steps_per_mm": new, "error_percent": (meas - req) / req * 100}
        ctx.formula = (
            "new = current x requested / measured (for example M92 E after extruding 100 mm)"
        )
    else:
        ms = _num(p, "motor_steps", 200.0)
        mi = _num(p, "microsteps", 16.0)
        gr = _num(p, "gear_ratio", 1.0)
        per_rev = ms * mi * gr
        if drive == "belt":
            travel = _mm(p, "belt_pitch") * integer(p, "pulley_teeth")
            ctx.formula = "steps/mm = motor steps x microsteps / (belt pitch x pulley teeth)"
        elif drive == "leadscrew":
            travel = _mm(p, "lead")
            ctx.formula = "steps/mm = motor steps x microsteps x gear ratio / lead"
        else:
            travel = math.pi * _mm(p, "drive_diameter")
            ctx.formula = (
                "steps/mm = motor steps x microsteps x gear ratio / (pi x effective drive diameter)"
            )
        spm = per_rev / travel
        out = {
            "steps_per_mm": spm,
            "resolution_um": 1000 / spm,
            "travel_per_rev_mm": travel / gr,
            "full_step_mm": travel / (ms * gr),
        }
    ctx.formatted = f"{fmt_sig(out['steps_per_mm'], 8)} steps/mm."
    return out


# ------------------------------------------------------------------ trapezoid_move


@op("trapezoid_move", ("distance", "feedrate", "acceleration", "v_start", "v_end"))
def _trapezoid(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, vc, a = _mm(p, "distance"), _num(p, "feedrate"), _num(p, "acceleration")
    v0, v1 = _num(p, "v_start", 0.0, positive=False), _num(p, "v_end", 0.0, positive=False)
    if v0 > vc or v1 > vc:
        raise _bad("v_start and v_end cannot exceed the feedrate.")
    if abs(v1 * v1 - v0 * v0) / (2 * a) > d + 1e-12:
        raise _bad(
            "The move is too short to change speed from v_start to v_end at this acceleration."
        )
    da = (vc * vc - v0 * v0) / (2 * a)
    dd = (vc * vc - v1 * v1) / (2 * a)
    if da + dd <= d:
        vp, dc = vc, d - da - dd
    else:  # triangle: the planner's intersection distance
        vp = math.sqrt((2 * a * d + v0 * v0 + v1 * v1) / 2)
        da = (vp * vp - v0 * v0) / (2 * a)
        dd = d - da
        dc = 0.0
    ta, td, tc = (vp - v0) / a, (vp - v1) / a, dc / vp if vp > 0 else 0.0
    out = {
        "peak_speed": vp,
        "reaches_feedrate": dc > 0 or abs(vp - vc) < 1e-12,
        "accel_distance": da,
        "cruise_distance": dc,
        "decel_distance": dd,
        "accel_time": ta,
        "cruise_time": tc,
        "decel_time": td,
        "total_time": ta + tc + td,
        "mean_speed": d / (ta + tc + td),
    }
    ctx.formula = (
        "constant acceleration: d_acc = (v^2 - v0^2) / 2a, d_dec = (v^2 - v1^2) / 2a; if they exceed d, "
        "peak v = sqrt((2 a d + v0^2 + v1^2) / 2) (triangle); times (v - v0) / a, d_cruise / v. Marlin S-curve keeps these times"
    )
    ctx.formatted = f"{fmt_sig(out['total_time'], 6)} s, peak {fmt_sig(vp, 6)} mm/s."
    return out


# ------------------------------------------------------------------ junction_speed


@op(
    "junction_speed",
    ("angle_deg", "direction_in", "direction_out", "acceleration", "junction_deviation", "jerk"),
)
def _junction(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    a = _num(p, "acceleration")
    if p.get("junction_deviation") is not None and p.get("jerk") is not None:
        raise _bad("Give junction_deviation or jerk (converted by JD = 0.4 jerk^2 / a), not both.")
    jd = (
        0.4 * _num(p, "jerk") ** 2 / a
        if p.get("jerk") is not None
        else _mm(p, "junction_deviation", default=0.013)
    )
    if p.get("angle_deg") is not None:
        if p.get("direction_in") is not None:
            raise _bad(
                "Give angle_deg (the turn between the moves) or direction_in and direction_out."
            )
        turn = math.radians(need(p, "angle_deg", None, positive=False))
        cos_t = -math.cos(
            turn
        )  # Marlin: cos theta = -u_prev . u, theta = 180 deg for a straight line
    else:
        u, w = p.get("direction_in"), p.get("direction_out")
        if not (
            isinstance(u, list) and isinstance(w, list) and len(u) == len(w) and 2 <= len(u) <= 4
        ):
            raise _bad(
                "direction_in and direction_out: two vectors of 2 to 4 numbers (x, y, z, e)."
            )
        nu, nw = math.hypot(*u), math.hypot(*w)
        if nu == 0 or nw == 0:
            raise _bad("The directions cannot be zero vectors.")
        cos_t = -sum(x * y for x, y in zip(u, w, strict=True)) / (nu * nw)
    out: dict[str, Any] = {
        "junction_deviation": jd,
        "cos_theta": cos_t,
        "jerk_equivalent": math.sqrt(jd * a / 0.4),
    }
    if cos_t > 0.999999:
        out |= {"junction_speed": None, "note": "full reversal: the minimum planner speed"}
    elif cos_t < -0.999999:
        out |= {"junction_speed": math.inf, "note": "straight line: no junction limit"}
    else:
        sin_d2 = math.sqrt(0.5 * (1 - cos_t))
        out["junction_speed"] = math.sqrt(a * jd * sin_d2 / (1 - sin_d2))
    ctx.formula = (
        "Marlin planner: cos theta = -u_in . u_out; sin(theta/2) = sqrt((1 - cos theta) / 2); "
        "v^2 = a JD sin(theta/2) / (1 - sin(theta/2)); JD = 0.4 jerk^2 / a; also capped by the two nominal speeds"
    )
    js = out["junction_speed"]
    ctx.formatted = f"Junction speed {fmt_sig(js, 6) if isinstance(js, float) and math.isfinite(js) else js} mm/s."
    if isinstance(js, float) and not math.isfinite(js):
        out["junction_speed"] = None
    return out


# ------------------------------------------------------------------ input_shaper


def _shaper(kind: str, f: float, z: float) -> list[tuple[float, float]]:
    """Impulses (amplitude, time) for a ringing at f Hz with damping ratio z.

    f is the damped frequency, the one measured on a print or with an accelerometer, as in Marlin
    (delay 1 / (2 f)). Klipper's shaper_freq is the undamped one: f_klipper = f / sqrt(1 - z^2).
    """
    k = math.exp(-z * math.pi / math.sqrt(1 - z * z))
    td = 1 / f  # damped period
    if kind == "zv":
        amps, times = [1, k], [0, 0.5 * td]
    elif kind == "zvd":
        amps, times = [1, 2 * k, k * k], [0, 0.5 * td, td]
    elif kind == "mzv":  # Klipper's MZV, from Singhose
        k2 = math.exp(-0.75 * z * math.pi / math.sqrt(1 - z * z))
        a1 = 1 - 1 / math.sqrt(2)
        a2 = (math.sqrt(2) - 1) * k2
        a3 = a1 * k2 * k2
        amps, times = [a1, a2, a3], [0, 0.375 * td, 0.75 * td]
    else:  # ei, vibration tolerance 5 %
        v = 0.05
        a1 = 0.25 * (1 + v)
        a2 = 0.5 * (1 - v) * k
        a3 = a1 * k * k
        amps, times = [a1, a2, a3], [0, 0.5 * td, td]
    s = sum(amps)
    return [(a / s, t) for a, t in zip(amps, times, strict=True)]


def _residual(imp: list[tuple[float, float]], f: float, z: float) -> float:
    w = 2 * math.pi * f / math.sqrt(1 - z * z)  # natural frequency from the damped one
    wd = 2 * math.pi * f
    tn = imp[-1][1]
    c = sum(a * math.exp(z * w * (t - tn)) * math.cos(wd * t) for a, t in imp)
    s = sum(a * math.exp(z * w * (t - tn)) * math.sin(wd * t) for a, t in imp)
    return math.hypot(c, s)


@op(
    "input_shaper",
    ("shaper", "frequency", "damping", "test_frequency", "max_step_rate", "min_frequency"),
)
def _input_shaper(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "shaper", ("zv", "zvd", "mzv", "ei"), "zv")
    f = need(p, "frequency", "frequency")
    z = _num(p, "damping", 0.1, positive=False)
    if not 0 <= z < 1:
        raise _bad("params.damping: 0 to below 1 (Marlin default 0.1).")
    imp = _shaper(kind, f, z)
    out: dict[str, Any] = {
        "impulses": [[a, t] for a, t in imp],
        "duration": imp[-1][1],
        "residual_at_frequency": _residual(imp, f, z),
    }
    ft = need(p, "test_frequency", "frequency") if p.get("test_frequency") is not None else None
    if ft is not None:
        out["residual_at_test_frequency"] = _residual(imp, ft, z)
    if kind == "zv":
        f2 = (
            64.0
            if z <= 0
            else math.floor(64.44056192 - 99.02008832 * z - 7.58095488 * z * z + 43.073216 * z**3)
        )
        out |= {"marlin_factor1": 128 - f2, "marlin_factor2": f2, "marlin_delay": 1 / (2 * f)}
    if p.get("max_step_rate") is not None:
        sr = _num(p, "max_step_rate")
        fmin = _num(p, "min_frequency", 20.0)
        out["marlin_echo_slots"] = int(sr / fmin / 2 + 3)
    ctx.formula = (
        "K = exp(-zeta pi / sqrt(1 - zeta^2)); ZV impulses 1/(1+K), K/(1+K) at 0 and T/2; ZVD 1, 2K, K^2 at 0, T/2, T; "
        "MZV and EI (5 %) of Singhose; residual vibration |sum A_i e^(zeta w (t_i - t_n)) e^(j w_d t_i)|; Marlin ZV "
        "delay 1/(2 f), factor2 = floor(64.44 - 99.02 z - 7.58 z^2 + 43.07 z^3) of 128"
    )
    ctx.formatted = f"{kind}: {len(imp)} impulses over {fmt_sig(out['duration'] * 1000, 5)} ms."
    return out


# ------------------------------------------------------------------ linear_advance


@op("linear_advance", ("k", "print_speed", "line_width", "layer_height", "filament_diameter", "acceleration",
                       "e_steps_per_mm", "e_jerk"))  # fmt: skip
def _la(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    k = _num(p, "k", positive=False)
    v = _num(p, "print_speed")
    w, h = _mm(p, "line_width", default=0.45), _mm(p, "layer_height", default=0.2)
    fd = _mm(p, "filament_diameter", default=1.75)
    a = _num(p, "acceleration")
    esp = _num(p, "e_steps_per_mm", 93.0)
    ej = _num(p, "e_jerk", 5.0)
    ratio = w * h / (math.pi * fd * fd / 4)  # e_D_ratio: mm of filament per mm of path
    ve, ae = v * ratio, a * ratio
    out: dict[str, Any] = {
        "e_d_ratio": ratio,
        "filament_speed": ve,
        "volumetric_flow_mm3_s": v * w * h,
        "advance_length": k * ve,
        "advance_steps": k * ve * esp,
        "extra_e_rate_steps_s": k
        * ae
        * esp,  # Marlin la_advance_rate = K x acceleration_steps_per_s2
        "e_step_rate_cruise": ve * esp,
    }
    if k > 0:
        out["max_acceleration_by_e_jerk"] = ej / (k * ratio)
    ctx.formula = (
        "e_D_ratio = w h / (pi d^2 / 4); filament speed v_e = v e_D_ratio; advance length K v_e; Marlin extra "
        "E step rate K a e_D_ratio x steps/mm; acceleration cap E_jerk / (K e_D_ratio)"
    )
    adv, rate = fmt_sig(out["advance_length"], 6), fmt_sig(out["extra_e_rate_steps_s"], 6)
    ctx.formatted = f"Advance {adv} mm, extra E rate {rate} steps/s."
    return out


# ------------------------------------------------------------------ delta_kinematics


def _towers(r: float, trim: list[float]) -> list[tuple[float, float]]:
    return [
        (r * math.cos(math.radians(base + t)), r * math.sin(math.radians(base + t)))
        for base, t in zip((210, 330, 90), trim, strict=True)
    ]


@op("delta_kinematics", ("radius", "diagonal_rod", "position", "carriages", "tower_angle_trim"))
def _delta(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    r, rod = _mm(p, "radius"), _mm(p, "diagonal_rod")
    trim = p.get("tower_angle_trim", [0, 0, 0])
    if not (
        isinstance(trim, list) and len(trim) == 3 and all(isinstance(t, int | float) for t in trim)
    ):
        raise _bad("params.tower_angle_trim: three angles in degrees.")
    if any(abs(t) > 30 for t in trim):  # D140: a model gave the whole angles, added in silence
        raise _bad(
            "params.tower_angle_trim: small corrections in degrees, added to the tower angles 210, 330 "
            "and 90 (at most 30). For towers at 210, 330, 90 leave it out."
        )
    tw = _towers(r, trim)
    out: dict[str, Any] = {"towers": [[x, y] for x, y in tw]}
    if (p.get("position") is None) == (p.get("carriages") is None):
        raise _bad(
            "Give params.position [x, y, z] (inverse) or params.carriages [a, b, c] (forward)."
        )
    if p.get("position") is not None:
        pos = p["position"]
        if not (isinstance(pos, list) and len(pos) == 3):
            raise _bad("params.position: [x, y, z] in mm.")
        x, y, z = (float(t) for t in pos)
        hs = []
        for tx, ty in tw:
            d2 = rod * rod - (tx - x) ** 2 - (ty - y) ** 2
            if d2 < 0:
                raise _bad(
                    "The position is out of reach: a rod would be shorter than the horizontal distance."
                )
            hs.append(z + math.sqrt(d2))
        out["carriages"] = hs
        ctx.formula = (
            "towers at 210, 330, 90 deg on the radius; "
            "carriage = z + sqrt(L^2 - (x_t - x)^2 - (y_t - y)^2) (Marlin DELTA_Z)"
        )
    else:
        c = p["carriages"]
        if not (isinstance(c, list) and len(c) == 3):
            raise _bad("params.carriages: [a, b, c] heights in mm.")
        z1, z2, z3 = (float(t) for t in c)
        p1 = (tw[0][0], tw[0][1], z1)
        p2 = (tw[1][0], tw[1][1], z2)
        p3 = (tw[2][0], tw[2][1], z3)
        ex = [p2[i] - p1[i] for i in range(3)]
        d = math.sqrt(sum(t * t for t in ex))
        ex = [t / d for t in ex]
        v13 = [p3[i] - p1[i] for i in range(3)]
        i_ = sum(ex[k] * v13[k] for k in range(3))
        ey = [v13[k] - i_ * ex[k] for k in range(3)]
        j = math.sqrt(sum(t * t for t in ey))
        ey = [t / j for t in ey]
        ez = [
            ex[1] * ey[2] - ex[2] * ey[1],
            ex[2] * ey[0] - ex[0] * ey[2],
            ex[0] * ey[1] - ex[1] * ey[0],
        ]
        xn = d / 2  # all rods equal
        yn = ((i_ * i_ + j * j) / 2 - i_ * xn) / j
        zz = rod * rod - xn * xn - yn * yn
        if zz < 0:
            raise _bad("No position reaches these carriage heights with this rod length.")
        zn = math.sqrt(zz)
        out["position"] = [p1[k] + ex[k] * xn + ey[k] * yn - ez[k] * zn for k in range(3)]
        ctx.formula = "trilateration of the three rod spheres (Marlin forward_kinematics), the solution below the carriages"
    ctx.formatted = "; ".join(f"{k} = {v}" for k, v in out.items() if k != "towers") + "."
    return out


# ------------------------------------------------------------------ corexy


@op("corexy", ("x", "y", "a", "b", "feed_x", "feed_y", "steps_per_mm"))
def _corexy(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if p.get("x") is not None or p.get("y") is not None:
        x, y = _num(p, "x", 0.0, positive=False), _num(p, "y", 0.0, positive=False)
        out |= {"a": x + y, "b": x - y}
    if p.get("a") is not None or p.get("b") is not None:
        if out:
            raise _bad("Give x, y (to motors) or a, b (to the head), not both.")
        a, b = _num(p, "a", 0.0, positive=False), _num(p, "b", 0.0, positive=False)
        out |= {"x": (a + b) / 2, "y": (a - b) / 2}
    if p.get("feed_x") is not None or p.get("feed_y") is not None:
        fx, fy = _num(p, "feed_x", 0.0, positive=False), _num(p, "feed_y", 0.0, positive=False)
        va, vb = fx + fy, fx - fy
        out |= {"motor_speed_a": va, "motor_speed_b": vb, "head_speed": math.hypot(fx, fy)}
        if p.get("steps_per_mm") is not None:
            spm = _num(p, "steps_per_mm")
            out |= {"step_rate_a": abs(va) * spm, "step_rate_b": abs(vb) * spm}
    if not out:
        raise _bad("Give x and y, or a and b, and/or feed_x and feed_y.")
    ctx.formula = (
        "CoreXY (Marlin CORE_IS_XY): A = X + Y, B = X - Y; X = (A + B)/2, Y = (A - B)/2; "
        "a diagonal move runs one motor at sqrt(2) times the head speed"
    )
    ctx.formatted = "; ".join(f"{k} = {fmt_sig(v, 8)}" for k, v in out.items()) + "."
    return out


# ------------------------------------------------------------------ extrusion_flow


@op("extrusion_flow", ("print_speed", "line_width", "layer_height", "filament_diameter", "max_flow", "steps_per_mm",
                       "e_steps_per_mm", "max_step_rate", "length"))  # fmt: skip
def _flow(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    w, h = _mm(p, "line_width", default=0.45), _mm(p, "layer_height", default=0.2)
    fd = _mm(p, "filament_diameter", default=1.75)
    area_f = math.pi * fd * fd / 4
    out: dict[str, Any] = {"filament_area_mm2": area_f}
    if p.get("print_speed") is not None:
        v = _num(p, "print_speed")
        q = v * w * h
        out |= {"volumetric_flow_mm3_s": q, "filament_speed": q / area_f}
        if p.get("steps_per_mm") is not None:
            out["axis_step_rate"] = v * _num(p, "steps_per_mm")
        if p.get("e_steps_per_mm") is not None:
            out["e_step_rate"] = q / area_f * _num(p, "e_steps_per_mm")
        if p.get("max_step_rate") is not None and "axis_step_rate" in out:
            out["step_rate_ok"] = out["axis_step_rate"] <= _num(p, "max_step_rate")
    if p.get("max_flow") is not None:
        out["max_speed_for_flow"] = _num(p, "max_flow") / (w * h)
    if p.get("length") is not None:
        ln = _mm(p, "length")
        out["filament_length"] = ln * w * h / area_f
    ctx.formula = (
        "Q = v w h (mm^3/s); filament speed Q / (pi d^2 / 4); step rate = speed x steps/mm; "
        "max speed = max flow / (w h)"
    )
    ctx.formatted = (
        "; ".join(f"{k} = {fmt_sig(v, 6)}" for k, v in out.items() if isinstance(v, float)) + "."
    )
    return out
