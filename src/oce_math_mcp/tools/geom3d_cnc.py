"""CNC operations of geom3d_calc (decision D125, level 17, drawer `cnc`).

Tool life (Taylor), theoretical surface finish, G2/G3 arcs, tool radius offset of a polygon,
ISO metric thread geometry and thread milling, rotary angles of 5-axis machines. Lengths in the
user's unit (mm for CNC), angles in degrees. Full G-code programs are not read (D125 boundary).

Sources: F. W. Taylor, On the Art of Cutting Metals (1907), and the minimum-cost and
maximum-production tool life of Gilbert (1950), as in M. P. Groover, Fundamentals of Modern
Manufacturing; ISO 68-1 (basic profile of ISO metric threads) and ISO 262 (coarse pitches);
RS-274 / ISO 6983 (G2 clockwise, G3 counterclockwise, I J relative to the start, R negative for an
arc over 180 degrees).
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from ..errors import ToolError
from .geom3d_calc import P, op


def _bad(msg: str, example: str) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _num(p: dict[str, Any], key: str, example: str, positive: bool = True) -> float:
    raw = p.get(key)
    if isinstance(raw, bool) or not isinstance(raw, int | float) or not math.isfinite(raw):
        raise _bad(f"params.{key} is needed as a finite number.", example)
    v = float(raw)
    if positive and v <= 0:
        raise _bad(f"params.{key} must be positive.", example)
    return v


def _pt(p: dict[str, Any], key: str, example: str, n: int = 2) -> np.ndarray:
    raw = p.get(key)
    ok = isinstance(raw, list | tuple) and len(raw) == n
    if ok:
        try:
            v = np.array([float(x) for x in raw], dtype=float)  # pyright: ignore[reportOptionalIterable]
        except (TypeError, ValueError):
            ok = False
    if not ok or any(isinstance(x, bool) for x in raw) or not np.all(np.isfinite(v)):  # pyright: ignore[reportOptionalIterable, reportPossiblyUnboundVariable]
        raise _bad(f"params.{key} must be a list of {n} numbers.", example)
    return v  # pyright: ignore[reportPossiblyUnboundVariable]


# ------------------------------------------------------------------ tool_life

_EX_LIFE = '{"mode": "life", "C": 300, "n": 0.25, "Vc": 150}'


@op("tool_life")
def _tool_life(args: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    p = P(args)
    cn = _num(p, "C", _EX_LIFE)
    n = _num(p, "n", _EX_LIFE)
    if n >= 1:
        raise _bad("params.n (Taylor exponent) must be between 0 and 1.", _EX_LIFE)
    mode = p.get("mode")
    ctx.formula = "Vc T^n = C (Taylor; Vc in m/min, T in min, C and n of the tool and material)"
    if mode == "life":
        v = _num(p, "Vc", _EX_LIFE)
        t = (cn / v) ** (1 / n)
        ctx.formatted = f"Tool life {t:.6g} min at {v:.6g} m/min"
        return {"T": t, "Vc": v}
    if mode == "speed":
        t = _num(p, "T", _EX_LIFE)
        v = cn / t**n
        ctx.formatted = f"Cutting speed {v:.6g} m/min for {t:.6g} min of life"
        return {"Vc": v, "T": t}
    if mode == "economic":
        ex = '{"mode": "economic", "C": 400, "n": 0.3, "tool_change_time": 2, "tool_cost": 6, "machine_rate": 1.5}'
        t_ch = _num(p, "tool_change_time", ex)
        c_t = _num(p, "tool_cost", ex, positive=False)
        c_m = _num(p, "machine_rate", ex)
        if c_t < 0:
            raise _bad("params.tool_cost must not be negative.", ex)
        t_cost = (1 / n - 1) * (t_ch + c_t / c_m)
        t_prod = (1 / n - 1) * t_ch
        ctx.formula += (
            "; minimum cost T = (1/n - 1)(t_change + tool_cost / machine_rate), "
            "maximum production T = (1/n - 1) t_change"
        )
        out = {
            "T_min_cost": t_cost,
            "Vc_min_cost": cn / t_cost**n,
            "T_max_production": t_prod,
            "Vc_max_production": cn / t_prod**n,
        }
        ctx.formatted = (
            f"Minimum cost: {out['Vc_min_cost']:.6g} m/min ({t_cost:.6g} min); maximum production: "
            f"{out['Vc_max_production']:.6g} m/min. Times in minutes, machine_rate = {c_m:g} per minute"
            f" ({60 * c_m:g} per hour)."  # D140: a model gave the cost per hour
        )
        return out
    raise _bad("params.mode: 'life', 'speed' or 'economic'.", _EX_LIFE)


# ------------------------------------------------------------------ surface_finish

_EX_SURF = '{"mode": "turning", "f": 0.2, "r_nose": 0.8}'


def _circle_ra(f: float, r: float) -> float:
    """Ra of the profile y = r - sqrt(r^2 - x^2) on one feed, x in [-f/2, f/2], in closed form."""

    def area(x: float) -> float:  # integral of sqrt(r^2 - x^2) from 0 to x
        return 0.5 * (x * math.sqrt(r * r - x * x) + r * r * math.asin(x / r))

    def integral_y(a: float, b: float) -> float:  # integral of y from a to b, 0 <= a <= b
        return r * (b - a) - (area(b) - area(a))

    half = f / 2
    mean = integral_y(0.0, half) / half
    x0 = math.sqrt(r * r - (r - mean) ** 2)  # y(x0) = mean
    below = mean * x0 - integral_y(0.0, x0)
    above = integral_y(x0, half) - mean * (half - x0)
    return (below + above) / half


@op("surface_finish")
def _surface(args: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    p = P(args)
    mode = p.get("mode")
    if mode == "turning":
        f = _num(p, "f", _EX_SURF)
        r = _num(p, "r_nose", _EX_SURF)
        if f > 2 * r:
            raise _bad("params.f must not exceed twice the nose radius.", _EX_SURF)
        rt = r - math.sqrt(r * r - f * f / 4)
        ra = _circle_ra(f, r)
        ctx.formula = "Rt = r - sqrt(r^2 - f^2 / 4) (Rt ~ f^2 / (8 r)); Ra of the circular profile"
        ctx.formatted = f"Rt = {rt:.6g}, Ra = {ra:.6g} (theoretical, in the unit of f)"
        return {"Rt": rt, "Rt_approx": f * f / (8 * r), "Ra": ra, "Ra_approx": f * f / (32 * r)}
    if mode == "scallop":
        ex = '{"mode": "scallop", "R": 5, "stepover": 1.2}'
        big_r = _num(p, "R", ex)
        if p.get("stepover") is not None:
            s = _num(p, "stepover", ex)
            if s > 2 * big_r:
                raise _bad("params.stepover must not exceed the tool diameter.", ex)
            h = big_r - math.sqrt(big_r * big_r - s * s / 4)
        else:
            h = _num(p, "h", ex)
            if h > big_r:
                raise _bad("params.h must not exceed the ball radius.", ex)
            s = 2 * math.sqrt(2 * big_r * h - h * h)
        ctx.formula = "h = R - sqrt(R^2 - s^2 / 4), s = 2 sqrt(2 R h - h^2) (ball end mill)"
        ctx.formatted = f"Scallop height {h:.6g}, stepover {s:.6g}"
        return {"h": h, "stepover": s}
    if mode == "chip_thinning":
        ex = '{"mode": "chip_thinning", "D": 10, "ae": 1, "fz": 0.05}'
        d = _num(p, "D", ex)
        ae = _num(p, "ae", ex)
        if ae > d:
            raise _bad("params.ae must not exceed the cutter diameter.", ex)
        phi = math.acos(1 - 2 * ae / d) if ae < d / 2 else math.pi / 2
        k = math.sin(phi)
        ctx.formula = (
            "engagement cos(phi) = 1 - 2 ae / D; h_max = fz sin(phi) (ae < D / 2), fz otherwise"
        )
        out: dict[str, Any] = {"engagement_deg": math.degrees(math.acos(1 - 2 * ae / d))}
        if p.get("fz") is not None:
            out["h_max"] = _num(p, "fz", ex) * k
        if p.get("h_target") is not None:
            out["fz_adjusted"] = _num(p, "h_target", ex) / k
        if len(out) == 1:
            raise _bad("params.fz or params.h_target is needed.", ex)
        ctx.formatted = f"Engagement {out['engagement_deg']:.6g} deg, thinning factor {k:.6g}"
        return out
    raise _bad("params.mode: 'turning', 'scallop' or 'chip_thinning'.", _EX_SURF)


# ------------------------------------------------------------------ gcode_arc

_EX_ARC = '{"start": [10, 0], "end": [0, 10], "direction": "G3", "ij": [-10, 0]}'


@op("gcode_arc")
def _arc(args: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    p = P(args)
    a, b = _pt(p, "start", _EX_ARC), _pt(p, "end", _EX_ARC)
    direction = p.get("direction")
    if direction not in ("G2", "G3"):
        raise _bad("params.direction: 'G2' (clockwise) or 'G3' (counterclockwise).", _EX_ARC)
    ccw = direction == "G3"
    tol = _num(p, "tolerance", _EX_ARC) if p.get("tolerance") is not None else 0.01
    if p.get("ij") is not None:
        center = a + _pt(p, "ij", _EX_ARC)
    elif p.get("R") is not None:
        rr = _num(p, "R", _EX_ARC, positive=False)
        chord = b - a
        cl = float(np.linalg.norm(chord))
        if rr == 0 or cl == 0:
            raise _bad("With params.R the start and end must differ and R must not be 0.", _EX_ARC)
        if cl > 2 * abs(rr) * (1 + 1e-12):
            raise ToolError(
                "MATH_ERROR",
                f"Arc not possible: chord {cl:.6g} longer than the diameter {2 * abs(rr):.6g}.",
            )
        h = math.sqrt(max(0.0, rr * rr - cl * cl / 4))
        left = np.array([-chord[1], chord[0]]) / cl
        # Minor arc (R > 0): centre on the left for G3, on the right for G2; R < 0 the other side.
        side = (1.0 if ccw else -1.0) * (1.0 if rr > 0 else -1.0)
        center = (a + b) / 2 + side * h * left
    else:
        raise _bad("params.ij (centre relative to the start) or params.R is needed.", _EX_ARC)
    r0 = float(np.linalg.norm(a - center))
    r1 = float(np.linalg.norm(b - center))
    if r0 == 0:
        raise ToolError("MATH_ERROR", "The centre is on the start point: radius 0.")
    t0 = math.degrees(math.atan2(*(a - center)[::-1]))
    t1 = math.degrees(math.atan2(*(b - center)[::-1]))
    sweep = (t1 - t0) % 360.0 if ccw else -((t0 - t1) % 360.0)
    if abs(sweep) < 1e-12 and np.allclose(a, b, rtol=0, atol=1e-12):
        sweep = 360.0 if ccw else -360.0
    err = abs(r1 - r0)
    if err > tol:
        ctx.warn(f"Start and end radius differ by {err:.6g}: the controller may refuse the arc.")
    ctx.formula = "centre = start + (I, J) or from R and the chord; length = |sweep| r"
    ctx.formatted = (
        f"Radius {r0:.6g}, sweep {sweep:.6g} deg, length {abs(math.radians(sweep)) * r0:.6g}"
    )
    return {
        "center": center.tolist(),
        "radius": r0,
        "start_angle_deg": t0,
        "end_angle_deg": t1,
        "sweep_deg": sweep,
        "length": abs(math.radians(sweep)) * r0,
        "radius_error": err,
        "radius_ok": err <= tol,
    }


# ------------------------------------------------------------------ toolpath_offset

_EX_OFF = '{"points": [[0, 0], [40, 0], [40, 20], [0, 20]], "offset": 3, "side": "outside"}'


@op("toolpath_offset")
def _offset(args: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    p = P(args)
    raw = p.get("points")
    if not isinstance(raw, list) or not 3 <= len(raw) <= 10_000:
        raise _bad("params.points: a closed polygon of 3 to 10,000 [x, y] points.", _EX_OFF)
    pts = np.array([_pt({"q": q}, "q", _EX_OFF) for q in raw])
    off = _num(p, "offset", _EX_OFF)
    side = p.get("side")
    if side not in ("outside", "inside"):
        raise _bad("params.side: 'outside' or 'inside'.", _EX_OFF)
    area = 0.5 * float(
        np.sum(pts[:, 0] * np.roll(pts[:, 1], -1) - np.roll(pts[:, 0], -1) * pts[:, 1])
    )
    if abs(area) < 1e-15:
        raise _bad("params.points: the polygon has zero area.", _EX_OFF)
    n = len(pts)
    edges = np.roll(pts, -1, axis=0) - pts
    lens = np.linalg.norm(edges, axis=1)
    if np.any(lens == 0):
        raise _bad("params.points: two consecutive points are equal.", _EX_OFF)
    dirs = edges / lens[:, None]
    # Right normal points outside a counterclockwise polygon.
    outward = np.array([dirs[:, 1], -dirs[:, 0]]).T * (1.0 if area > 0 else -1.0)
    s = off if side == "outside" else -off
    out = []
    for i in range(n):
        d0, d1 = dirs[i - 1], dirs[i]
        p0 = pts[i] + s * outward[i - 1]
        p1 = pts[i] + s * outward[i]
        den = d0[0] * d1[1] - d0[1] * d1[0]
        if abs(den) < 1e-12:
            out.append(p1)
            continue
        t = ((p1 - p0)[0] * d1[1] - (p1 - p0)[1] * d1[0]) / den
        out.append(p0 + t * d0)
    res = np.array(out)
    new_edges = np.roll(res, -1, axis=0) - res
    if np.any(np.einsum("ij,ij->i", new_edges, edges) <= 0):
        raise ToolError(
            "MATH_ERROR",
            "The offset is too large for this profile: some edges disappear or turn back.",
        )
    new_area = 0.5 * float(
        np.sum(res[:, 0] * np.roll(res[:, 1], -1) - np.roll(res[:, 0], -1) * res[:, 1])
    )
    ctx.formula = "every edge moved by the offset along its normal; corners at the crossing of the moved edges"
    ctx.formatted = f"{n} points, area {abs(new_area):.6g}"
    return {
        "points": res.tolist(),
        "area": abs(new_area),
        "perimeter": float(np.linalg.norm(new_edges, axis=1).sum()),
        "corner": "sharp",
    }


# ------------------------------------------------------------------ thread_geometry

_EX_THR = '{"size": "M10"}'


@op("thread_geometry")
def _thread(args: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    from .eng_tables import _PITCH  # pyright: ignore[reportPrivateUsage]

    p = P(args)
    size = p.get("size")
    if size is not None:
        key = str(size).upper().removeprefix("M")
        if key not in _PITCH:
            raise _bad(
                f"params.size: ISO 262 coarse threads from M1 to M64, not {size!r}.", _EX_THR
            )
        d, pitch = float(key), _PITCH[key]
    else:
        d = _num(p, "d", _EX_THR)
        pitch = _num(p, "P", _EX_THR)
    h = math.sqrt(3) / 2 * pitch
    out: dict[str, Any] = {
        "d": d,
        "P": pitch,
        "H": h,
        "d2": d - 0.75 * h,
        "D1": d - 1.25 * h,
        "d3": d - 17 / 12 * h,
        "h3": 17 / 24 * h,
        "tap_drill": d - pitch,
    }
    ctx.formula = (
        "ISO 68-1: H = sqrt(3)/2 P; d2 = d - 3H/4; D1 = d - 5H/4; d3 = d - 17H/12; tap drill d - P"
    )
    if p.get("tool_diameter") is not None:
        kind = p.get("kind", "internal")
        if kind not in ("internal", "external"):
            raise _bad("params.kind: 'internal' or 'external'.", _EX_THR)
        dt = _num(p, "tool_diameter", _EX_THR)
        if kind == "internal" and dt >= out["D1"]:
            raise ToolError(
                "MATH_ERROR",
                f"The cutter ({dt:.6g}) does not enter the hole: minor diameter {out['D1']:.6g}.",
            )
        path = (d - dt) / 2 if kind == "internal" else (d + dt) / 2
        out.update({"kind": kind, "path_radius": path, "lead_per_turn": pitch})
        if p.get("feed_edge") is not None:
            out["feed_center"] = _num(p, "feed_edge", _EX_THR) * path / (d / 2)
        ctx.formula += "; thread milling: path radius (d -+ tool) / 2, feed at the centre = feed at the edge * path / (d/2)"
    ctx.formatted = f"M{d:g}x{pitch:g}: d2 = {out['d2']:.6g}, D1 = {out['D1']:.6g}, tap drill {out['tap_drill']:.6g}"
    return out


# ------------------------------------------------------------------ five_axis

_EX_5X = '{"vector": [0.3, -0.4, 0.866], "kinematics": "AC", "previous": [0, 0]}'


def _wrap(a: float) -> float:
    return (a + 180.0) % 360.0 - 180.0


@op("five_axis")
def _five(args: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    p = P(args)
    v = _pt(p, "vector", _EX_5X, 3)
    norm = float(np.linalg.norm(v))
    if norm < 1e-12:
        raise _bad("params.vector is the zero vector.", _EX_5X)
    vx, vy, vz = v / norm
    kin = p.get("kinematics")
    if kin not in ("AC", "BC"):
        raise _bad("params.kinematics: 'AC' (tilt about X) or 'BC' (tilt about Y).", _EX_5X)
    prev = _pt(p, "previous", _EX_5X) if p.get("previous") is not None else np.zeros(2)
    tilt = math.degrees(math.acos(max(-1.0, min(1.0, vz))))
    if math.hypot(vx, vy) < 1e-12:
        sols = [[tilt, float(prev[1])]]
        singular = True
        ctx.warn("Tool along Z: the rotary angle is free, the previous one is kept.")
    else:
        singular = False
        if kin == "AC":
            c1, c2 = math.atan2(vx, -vy), math.atan2(-vx, vy)
        else:
            c1, c2 = math.atan2(vy, vx), math.atan2(-vy, -vx)
        sols = [[tilt, _wrap(math.degrees(c1))], [-tilt, _wrap(math.degrees(c2))]]
    dist = [abs(_wrap(s[0] - prev[0])) + abs(_wrap(s[1] - prev[1])) for s in sols]
    best = sols[int(np.argmin(dist))]
    ctx.formula = (
        "tool axis = Rz(C) Rx(A) z (AC) or Rz(C) Ry(B) z (BC); tilt = +-acos(vz); "
        "check the sign conventions of the machine"
    )
    ctx.formatted = f"{kin[0]} = {best[0]:.6g} deg, C = {best[1]:.6g} deg"
    return {"angles": best, "solutions": sols, "singular": singular, "kinematics": kin}
