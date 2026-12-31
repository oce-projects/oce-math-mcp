"""eng_calc: the workshop and the 3D printer (D184).

Formulas: stability lobes of milling with the zero-order solution of Altintas and Budak and of turning (Tobias, Tlusty);
clamping by friction; thrust and torque of drills and taps; stiffness of a spindle; toothed belts; cutting of bars by integer
programming on the cutting patterns and of sheets on shelves; Volkersen lap joint; Faraday's law; Hollomon and Jaffe;
power-law flow of molten plastic; analysis of variance of a gauge study; corrections of a measured length.
"""

from __future__ import annotations

import itertools
import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, integer, need, qty
from .eng_design import number, op, sentence, share
from .eng_llm import _bad, _count, _opt

_G = 9.80665


def _list(p: dict[str, Any], key: str, keys: set[str], example: str) -> list[dict[str, Any]]:
    raw = p.get(key)
    if not isinstance(raw, list) or not raw or any(not isinstance(r, dict) for r in raw):
        raise _bad(f"params.{key}: a list of objects.", example)
    for r in raw:
        extra = sorted(set(r) - keys)
        if extra:
            raise _bad(
                f"params.{key}: unknown {', '.join(extra)}; each has {', '.join(sorted(keys))}.",
                example,
            )
    return raw


# ------------------------------------------------------------------ time and cost of machining


@op(
    "machining_time",
    ("cuts", "rapid", "tool_change", "setup", "batch", "load_time", "machine_rate"),
)
def _machining(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = '{"cuts": [{"kind": "turn", "length": 0.1, "D": 0.04, "speed": 150, "f": 0.0002, "stock": 0.004, "depth": 0.002}]}'
    keys = {
        "kind",
        "length",
        "width",
        "D",
        "speed",
        "n",
        "f",
        "fz",
        "teeth",
        "stock",
        "depth",
        "step",
        "holes",
        "approach",
        "tool",
    }
    rows = _list(p, "cuts", keys, example)
    fast = number(p, "rapid", "velocity", 0.1)
    change = _opt(p, "tool_change", "time", 10.0)
    cutting = moving = 0.0
    times, tools = [], []
    for i, r in enumerate(rows, 1):
        kind = choice(r, "kind", ("turn", "face", "mill", "drill"), "mill")
        d = need(r, "D", "length")
        if r.get("n") is not None:
            turns = need(r, "n", "angular_velocity") / (2 * math.pi)
        else:
            v = r.get("speed")
            bare = isinstance(v, int | float) and not isinstance(v, bool)
            turns = need({"speed": [v, "m/min"] if bare else v}, "speed", "velocity") / (
                math.pi * d
            )
        gap = _opt(r, "approach", "length", 0.002)
        if kind == "mill":
            feed = need(r, "fz", "length") * _count(r, "teeth", 2) * turns
            side = number(r, "step", "length", 0.6 * d)
            lanes = math.ceil(max(need(r, "width", "length") - d, 0) / side - 1e-9) + 1
            run = need(r, "length", "length") + d + 2 * gap
        elif kind == "drill":
            feed, lanes = need(r, "f", "length") * turns, _count(r, "holes", 1)
            run = need(r, "length", "length") + 0.3 * d + gap
        else:
            feed, lanes = need(r, "f", "length") * turns, 1
            run = (d / 2 if kind == "face" else need(r, "length", "length")) + gap
        layers = 1
        if r.get("stock") is not None:
            layers = math.ceil(need(r, "stock", "length") / need(r, "depth", "length") - 1e-9)
        passes = lanes * layers
        cut, back = passes * run / feed, passes * run / fast
        cutting, moving = cutting + cut, moving + back
        tools.append(str(r.get("tool", i)))
        times.append(
            {"kind": kind, "passes": passes, "rpm": turns * 60, "feed": feed, "time": cut + back}
        )
    changes = 1 + sum(a != b for a, b in itertools.pairwise(tools)) if len(set(tools)) > 1 else 0
    lot = _count(p, "batch", 1)
    each = cutting + moving + changes * change + _opt(p, "load_time", "time", 0.0)
    total = each * lot + _opt(p, "setup", "time", 0.0)
    out: dict[str, Any] = {
        "cuts": times,
        "cutting_time": cutting,
        "rapid_time": moving,
        "tool_changes": changes,
        "time_each": each,
        "time_batch": total,
        "time_per_part": total / lot,
    }
    text = f"{fmt_sig(each / 60, 4)} min for a part, {fmt_sig(total / 3600, 4)} h for {lot}"
    if p.get("machine_rate") is not None:  # money an hour
        out["cost_per_part"] = total / lot / 3600 * need(p, "machine_rate", None)
        text += f", {fmt_sig(out['cost_per_part'], 4)} each for the machine"
    ctx.units = {"cuts": "rpm, m/s, s"} | {
        k: "s" for k in out if k.endswith("_time") or k.startswith("time_")
    }
    ctx.formula = (
        "time = passes x (length + approach)/(feed a turn x turns); passes = layers x lanes; rapid moves "
        "back at each pass"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Without acceleration of the axes: small parts with many corners take 10 to 30 % more. speed is in m/min when bare."
    )
    return out


# ------------------------------------------------------------------ holding the part


@op(
    "workholding_force",
    (
        "kind",
        "force",
        "lift",
        "torque",
        "mu",
        "mu_base",
        "safety",
        "height",
        "arm",
        "jaws",
        "radius",
        "jaw_mass",
        "n",
        "clamps",
        "screw_d",
        "pitch",
        "contact_area",
        "pressure_limit",
    ),
)
def _holding(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", ("vise", "clamps", "chuck"), "vise")
    mu, safe = number(p, "mu", None, 0.15), number(p, "safety", None, 2.5)
    side, up = _opt(p, "force", "force", 0.0), _opt(p, "lift", "force", 0.0)
    out: dict[str, Any] = {}
    if kind == "chuck":
        jaws, r = _count(p, "jaws", 3), need(p, "radius", "length")
        around = need(p, "torque", "torque") / r
        each = safe * math.hypot(around, side) / (mu * jaws)
        lost = 0.0
        if p.get("jaw_mass") is not None:
            lost = need(p, "jaw_mass", "mass") * r * need(p, "n", "angular_velocity") ** 2
        out = {
            "force_each": each + lost,
            "centrifugal_loss": lost,
            "force_total": (each + lost) * jaws,
        }
        text = f"{fmt_sig((each + lost) / 1e3, 4)} kN for each of {jaws} jaws at rest"
        ctx.formula = "F = S hypot(T/r, F_axial)/(mu jaws) + m r w^2 (the jaws open when they turn)"
        count = jaws
    else:
        if side == 0 and up == 0:
            raise _bad("Give force (sideways) or lift (upwards) of the cut.")
        if kind == "vise":  # two faces rub, against the resultant of the two forces along the jaws
            grip = safe * math.hypot(side, up) / (2 * mu)
            count = 1
            ctx.formula = "vise: F = S hypot(F_side, F_up)/(2 mu); clamps from above: F = S (F_side/(mu + mu_base) + F_up)"
        else:
            grip = safe * (side / (mu + number(p, "mu_base", None, mu)) + up)
            count = _count(p, "clamps", 2)
            ctx.formula = "clamps from above: F = S (F_side/(mu + mu_base) + F_up); against tipping F arm >= S F_side height"
            if p.get("height") is not None:
                tip = safe * side * need(p, "height", "length") / need(p, "arm", "length")
                out["force_against_tipping"] = tip
                grip = max(grip, tip)
        out = {"force_each": grip / count, "force_total": grip, **out}
        text = (f"{fmt_sig(grip / 1e3, 4)} kN of clamping") + (
            f", {fmt_sig(grip / count / 1e3, 4)} kN for each clamp" if count > 1 else ""
        )
    each = out["force_each"]
    if p.get("screw_d") is not None:
        d, lead = need(p, "screw_d", "length"), need(p, "pitch", "length")
        d2 = d - 0.6495 * lead
        out["screw_torque"] = each * (0.16 * lead + 0.58 * d2 * 0.15 + 0.65 * d * 0.15)
        text += f", {fmt_sig(out['screw_torque'], 3)} N m on the screw"
    if p.get("contact_area") is not None:
        out["pressure"] = each / need(p, "contact_area", "area")
        if p.get("pressure_limit") is not None:
            out["ok"] = out["pressure"] <= need(p, "pressure_limit", "pressure")
            if not out["ok"]:
                ctx.warn(
                    "The jaws mark or crush the part: wider or soft jaws, a stop against the cut, lighter passes."
                )
    ctx.units = {
        k: "N"
        for k in ("force_each", "force_total", "centrifugal_loss", "force_against_tipping")
        if k in out
    }
    ctx.units |= {k: u for k, u in (("screw_torque", "N*m"), ("pressure", "Pa")) if k in out}
    ctx.formatted = text + "."
    ctx.warn(
        "Friction of clean steel on machined parts 0.15, smooth oily 0.08, serrated jaws 0.3. Turn the cut "
        "towards a fixed stop: friction then only helps. A part that comes loose is a bullet."
    )
    return out


@op(
    "drilling_tapping",
    (
        "kind",
        "d",
        "f",
        "n",
        "kc11",
        "mc",
        "point_deg",
        "depth",
        "pilot_d",
        "peck",
        "size",
        "P",
        "engagement",
        "breaking_torque",
    ),
)
def _drilling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kc11, m = need(p, "kc11", "pressure"), number(p, "mc", None, 0.25)
    if choice(p, "kind", ("drill", "tap"), "drill") == "tap":
        if p.get("size") is not None:
            from .eng_printed import _size  # pyright: ignore[reportPrivateUsage]

            d, pitch = _size(p)
        else:
            d, pitch = need(p, "d", "length"), need(p, "P", "length")
        part = share(p, "engagement", 0.75)
        hole = d - part * 1.299 * pitch
        torque = kc11 * pitch * pitch * d / 8 * part / 0.75
        out: dict[str, Any] = {"torque": torque, "hole_d": hole}
        text = f"{fmt_sig(torque, 3)} N m to tap, hole of {fmt_sig(hole * 1e3, 4)} mm"
        if p.get("breaking_torque") is not None:
            out["safety"] = need(p, "breaking_torque", "torque") / torque
            text += f", {fmt_sig(out['safety'], 3)} times below breaking"
            if out["safety"] < 2:
                ctx.warn(
                    "Less than 2 against breaking the tap: a larger hole, better oil, a spiral or a forming tap."
                )
        ctx.units = {"torque": "N*m", "hole_d": "m"}
        ctx.formula = "T = kc P^2 d/8 for 75 % of thread height; hole = d - engagement 1.3 P"
        ctx.warn(
            "kc11 for tapping is about twice that of milling. A blunt tap or chips at the bottom double the torque."
        )
        ctx.formatted = text + "."
        return out
    d, f = need(p, "d", "length"), need(p, "f", "length")
    pilot = _opt(p, "pilot_d", "length", 0.0)
    if pilot >= d:
        raise _bad("params.pilot_d is smaller than d.")
    half = math.radians(number(p, "point_deg", None, 118.0) / 2)
    chip = f / 2 * math.sin(half)  # each of two lips
    kc = kc11 * (1e-3 / chip) ** m
    turn = kc * f / 2 * (d - pilot) / 2 * (d + pilot) / 4 * 2
    push = 0.6 * kc * f / 2 * (d - pilot) / 2 * math.sin(half) * 2 + (
        0.0 if pilot else 0.15 * kc * f * d
    )
    out = {"thrust": push, "torque": turn, "specific_force": kc}
    text = f"Thrust {fmt_sig(push, 4)} N, torque {fmt_sig(turn, 3)} N m"
    if p.get("n") is not None:
        w = need(p, "n", "angular_velocity")
        out["power"] = turn * w
        text += f", {fmt_sig(turn * w, 3)} W"
        if p.get("depth") is not None:
            deep = need(p, "depth", "length")
            stroke = deep + d / 2 / math.tan(half) + 0.002
            pecks = (
                1 if p.get("peck") is None else math.ceil(deep / need(p, "peck", "length") - 1e-9)
            )
            out |= {
                "pecks": pecks,
                "time": stroke / (f * w / (2 * math.pi)) + (pecks - 1) * (1.0 + deep / 0.1),
            }
            text += f", {fmt_sig(out['time'], 3)} s a hole"
            if deep > 4 * d and pecks == 1:
                ctx.warn("Deeper than 4 diameters: withdraw the drill to clear the chips (peck).")
    ctx.units = {
        k: u
        for k, u in {
            "thrust": "N",
            "torque": "N*m",
            "specific_force": "Pa",
            "power": "W",
            "time": "s",
        }.items()
        if k in out
    }
    ctx.formula = (
        "each lip: chip h = f/2 sin(point/2), kc = kc11 (1 mm/h)^mc; T = kc f (d^2 - d0^2)/8; thrust 0.6 kc "
        "f (d - d0)/2 sin + chisel edge"
    )
    ctx.warn(
        "Sharp drill. The chisel edge pushes without cutting: a pilot hole as wide as it takes away a third to a "
        "half of the thrust."
    )
    ctx.formatted = text + "."
    return out


# ------------------------------------------------------------------ chatter


@op(
    "chatter_lobes",
    (
        "process",
        "frequency",
        "stiffness",
        "damping",
        "mass",
        "kt",
        "kr",
        "teeth",
        "d",
        "width",
        "milling",
        "n",
        "n_min",
        "n_max",
        "depth",
        "angle_deg",
    ),
)
def _chatter(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f0, zeta = need(p, "frequency", "frequency"), number(p, "damping", None, 0.03)
    if not 0 < zeta < 0.5:
        raise _bad("params.damping is a ratio: 0.01 to 0.05 for tools.")
    k = (
        need(p, "stiffness", "stiffness")
        if p.get("stiffness") is not None
        else need(p, "mass", "mass") * (2 * math.pi * f0) ** 2
    )
    kt = need(p, "kt", "pressure")
    turning = choice(p, "process", ("milling", "turning"), "milling") == "turning"
    near = min(12 * zeta, 0.5)
    grid = (
        np.linspace(0.4, 1 - near, 800),
        np.linspace(1 - near, 1 + near, 12001)[1:],
        np.linspace(1 + near, 3, 2000)[1:],
    )
    r = np.concatenate(grid)
    g = (1 / k) / (1 - r * r + 2j * zeta * r)
    wc = 2 * math.pi * f0 * r
    teeth = 1 if turning else _count(p, "teeth", 2)
    if turning:
        # force across the cut at an angle to the direction of the spring
        lean = math.cos(math.radians(_opt(p, "angle_deg", None, 0.0)))
        limit = -1 / (2 * kt * lean * np.where(g.real == 0, 1e-300, g.real))
        phase = np.arctan2(g.imag, g.real)
        eps = np.mod(math.pi + 2 * phase, 2 * math.pi)
    else:
        d = need(p, "d", "length")
        ae = number(p, "width", "length", d)
        if ae > d:
            raise _bad("params.width, the width of the cut, is at most the diameter of the tool.")
        kr = number(p, "kr", None, 0.3)
        turn = math.acos(1 - 2 * ae / d)
        start, end = (
            (0.0, turn)
            if choice(p, "milling", ("down", "up"), "down") == "up"
            else (math.pi - turn, math.pi)
        )

        def mean(fn: Any) -> float:
            return (fn(end) - fn(start)) / 2

        axx = mean(lambda a: math.cos(2 * a) - 2 * kr * a + kr * math.sin(2 * a))
        axy = mean(lambda a: -math.sin(2 * a) - 2 * a + kr * math.cos(2 * a))
        ayx = mean(lambda a: -math.sin(2 * a) + 2 * a + kr * math.cos(2 * a))
        ayy = mean(lambda a: -math.cos(2 * a) - 2 * kr * a - kr * math.sin(2 * a))
        # the same spring in x and y: G^2 (axx ayy - axy ayx) L^2 + G (axx + ayy) L + 1 = 0
        a0, a1 = axx * ayy - axy * ayx, axx + ayy
        root = np.sqrt(complex(a1 * a1 - 4 * a0))
        rows = []
        for sign in (1, -1):
            lam = -(a1 + sign * root) / (2 * a0) / g if a0 else -1 / (a1 * g)
            ratio = lam.imag / np.where(lam.real == 0, 1e-300, lam.real)
            cut = -2 * math.pi * lam.real / (teeth * kt) * (1 + ratio**2)
            rows.append(np.where(cut > 0, cut, np.inf))
            rows.append(ratio)
        first = rows[0] <= rows[2]
        limit = np.where(first, rows[0], rows[2])
        eps = np.mod(math.pi - 2 * np.arctan(np.where(first, rows[1], rows[3])), 2 * math.pi)
    good = np.isfinite(limit) & (limit > 0)
    if not good.any():
        raise _bad("With this cut no regenerative vibration is found.")
    spot = int(np.argmin(np.where(good, limit, np.inf)))
    least = float(limit[spot])
    lo = number(p, "n_min", "angular_velocity", 2 * math.pi * f0 / teeth / 8) * 30 / math.pi
    hi = number(p, "n_max", "angular_velocity", 2 * math.pi * f0 / teeth * 1.3) * 30 / math.pi
    if lo >= hi:
        raise _bad("params.n_min is below n_max.")
    speeds = np.linspace(lo, hi, 1200)
    border = np.full(len(speeds), np.inf)
    for lobe in range(min(math.ceil(3 * 60 * f0 / teeth / lo) + 1, 400)):
        rpm = 60 * wc / (teeth * (np.maximum(eps, 1e-9) + 2 * math.pi * lobe))
        # pieces where the speed goes one way and the solution exists; a jump of the phase starts a new piece
        way, jump = np.sign(np.diff(rpm)), np.abs(np.diff(eps)) > 1
        ends = np.nonzero((way[1:] != way[:-1]) | jump[1:] | jump[:-1] | ~good[1:-1])[0] + 1
        ends = np.concatenate([[0], ends, [len(rpm) - 1]])
        for a, b in itertools.pairwise(ends):
            if not good[a : b + 1].all() or jump[a:b].any():
                continue
            x, y = rpm[a : b + 1], limit[a : b + 1]
            if x[0] > x[-1]:
                x, y = x[::-1], y[::-1]
            border = np.minimum(border, np.interp(speeds, x, y, left=np.inf, right=np.inf))
    border = np.where(np.isfinite(border), border, 50 * least)
    top = int(np.argmax(border))
    pick = np.linspace(0, len(speeds) - 1, 25).astype(int)
    out: dict[str, Any] = {
        "depth_always_stable": least,
        "best_rpm": float(speeds[top]),
        "depth_at_best": float(min(border[top], 50 * least)),
        "chatter_frequency": float(wc[spot] / (2 * math.pi)),
        "table": [[float(speeds[i]), float(border[i])] for i in pick],
    }
    text = (
        f"Below {fmt_sig(least * 1e3, 3)} mm it never chatters; best near {fmt_sig(speeds[top], 4)} rpm with up to "
        f"{fmt_sig(border[top] * 1e3, 3)} mm"
    )
    if p.get("n") is not None:
        rpm = need(p, "n", "angular_velocity") * 30 / math.pi
        here = float(np.interp(rpm, speeds, border)) if lo <= rpm <= hi else least
        out["depth_limit"] = here
        text += f"; at {fmt_sig(rpm, 4)} rpm at most {fmt_sig(here * 1e3, 3)} mm"
        if p.get("depth") is not None:
            out["stable"] = need(p, "depth", "length") < here
            text += f": {'stable' if out['stable'] else 'it chatters'}"
    ctx.units = {
        "depth_always_stable": "m",
        "best_rpm": "rpm",
        "depth_at_best": "m",
        "chatter_frequency": "Hz",
        "table": "rpm, m",
        "depth_limit": "m",
    }
    ctx.units = {a: b for a, b in ctx.units.items() if a in out}
    ctx.formula = (
        "milling: zero-order solution of Altintas and Budak, a = -2 pi Re(L)/(N Kt) (1 + (Im L/Re L)^2); turning: b = "
        "-1/(2 K Re G); n = "
        "60 wc/(N (e + 2 k pi))"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "One mode, the same in x and y, of the tool in its holder: tap it with a hammer to measure frequency, "
        "stiffness and damping. Real cuts at low speed bear more, worn holders less. Leave 20 to 30 % of margin."
    )
    return out


@op(
    "spindle_stiffness",
    (
        "d",
        "d_nose",
        "span",
        "overhang",
        "k_front",
        "k_rear",
        "force",
        "E",
        "d_i",
        "n",
        "bearing_dn",
        "dn_limit",
        "friction_torque",
    ),
)
def _spindle(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, span, over = need(p, "d", "length"), need(p, "span", "length"), need(p, "overhang", "length")
    nose = number(p, "d_nose", "length", d)
    hole = _opt(p, "d_i", "length", 0.0)
    if hole >= min(d, nose):
        raise _bad("params.d_i, the bore, is smaller than the shaft.")
    e = number(p, "E", "pressure", 206e9)
    i1, i2 = (math.pi / 64 * (x**4 - hole**4) for x in (d, nose))
    k1, k2 = need(p, "k_front", "stiffness"), need(p, "k_rear", "stiffness")
    ratio = over / span
    parts = {
        "from_front_bearing": (1 + ratio) ** 2 / k1,
        "from_rear_bearing": ratio**2 / k2,
        "from_span": over * over * span / (3 * e * i1),
        "from_nose": over**3 / (3 * e * i2),
    }
    soft = math.fsum(parts.values())
    # best span: least compliance, by golden section between 0.5 and 10 overhangs
    lo, hi = 0.3 * over, 20 * over

    def total(s: float) -> float:
        q = over / s
        return (1 + q) ** 2 / k1 + q * q / k2 + over * over * s / (3 * e * i1)

    for _ in range(200):
        a, b = lo + 0.381966 * (hi - lo), hi - 0.381966 * (hi - lo)
        lo, hi = (lo, b) if total(a) < total(b) else (a, hi)
    out: dict[str, Any] = {
        "stiffness": 1 / soft,
        "shares": {k: v / soft for k, v in parts.items()},
        "best_span": (lo + hi) / 2,
    }
    text = f"{fmt_sig(1e-6 / soft, 4)} N/um at the nose, best span {fmt_sig(out['best_span'] * 1e3, 4)} mm"
    if p.get("force") is not None:
        out["deflection"] = need(p, "force", "force") * soft
        text += f", it gives by {fmt_sig(out['deflection'] * 1e6, 4)} um"
    if p.get("n") is not None:
        w = need(p, "n", "angular_velocity")
        out["dn"] = w * 30 / math.pi * number(p, "bearing_dn", "length", d) * 1e3
        if p.get("dn_limit") is not None:
            out["ok"] = out["dn"] <= need(p, "dn_limit", None)
        if p.get("friction_torque") is not None:
            out["heat"] = need(p, "friction_torque", "torque") * w
    ctx.units = {
        k: u
        for k, u in {
            "stiffness": "N/m",
            "best_span": "m",
            "deflection": "m",
            "dn": "mm rpm",
            "heat": "W",
        }.items()
        if k in out
    }
    ctx.formula = "1/k = (1 + a/L)^2/k1 + (a/L)^2/k2 + a^2 L/(3 E I) + a^3/(3 E I_nose)"
    ctx.formatted = text + "."
    ctx.warn(
        "Radial stiffness of the bearings with their preload, from the catalogue. The taper and the tool are "
        "softer than the shaft: see tool_deflection."
    )
    return out


# ------------------------------------------------------------------ toothed belts


@op(
    "timing_belt",
    (
        "pitch",
        "z1",
        "z2",
        "center",
        "belt_teeth",
        "force",
        "torque",
        "tension_allowed",
        "strand_stiffness",
        "mass_per_length",
        "n1",
        "span",
        "pretension",
        "loop",
    ),
)
def _belt(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pitch, z1 = need(p, "pitch", "length"), integer(p, "z1", 6)
    z2 = z1 if p.get("z2") is None else integer(p, "z2", 6)
    small, large = min(z1, z2), max(z1, z2)
    r1, r2 = pitch * small / (2 * math.pi), pitch * large / (2 * math.pi)

    def length(c: float) -> tuple[float, float]:
        lean = math.asin((r2 - r1) / c)
        return 2 * c * math.cos(lean) + math.pi * (r1 + r2) + 2 * lean * (r2 - r1), lean

    if (p.get("center") is None) == (p.get("belt_teeth") is None):
        raise _bad("Give center (to choose the belt) or belt_teeth (to place the pulleys).")
    if p.get("center") is not None:
        c = need(p, "center", "length")
        if c <= r1 + r2:
            raise _bad("params.center is too short: the pulleys touch.")
        teeth = math.ceil(length(c)[0] / pitch - 1e-9)
    else:
        teeth = integer(p, "belt_teeth", 10)
    lo, hi = (r1 + r2) * (1 + 1e-9), pitch * teeth
    if length(lo)[0] > pitch * teeth:
        raise _bad("params.belt_teeth: the belt is too short for these pulleys.")
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if length(mid)[0] < pitch * teeth else (lo, mid)
    c = (lo + hi) / 2
    lean = length(c)[1]
    mesh = small * (math.pi - 2 * lean) / (2 * math.pi)
    out: dict[str, Any] = {
        "belt_teeth": teeth,
        "belt_length": teeth * pitch,
        "center": c,
        "pitch_d1": pitch * z1 / math.pi,
        "pitch_d2": pitch * z2 / math.pi,
        "teeth_in_mesh": mesh,
        "ratio": z2 / z1,
    }
    parts = [
        f"belt of {teeth} teeth ({fmt_sig(teeth * pitch * 1e3, 6)} mm), centres at {fmt_sig(c * 1e3, 6)} mm, "
        f"{fmt_sig(mesh, 3)} teeth in mesh"
    ]
    pull = qty(p, "force", "force", need=False)
    if p.get("torque") is not None:
        if pull is not None:
            raise _bad("Give force or torque (on pulley 1), not both.")
        pull = need(p, "torque", "torque") / (pitch * z1 / (2 * math.pi))
    if mesh < 6:
        ctx.warn("Fewer than 6 teeth in mesh: the teeth carry less, a larger pulley or an idler.")
    if pull is not None:
        out |= {"force": pull, "force_per_tooth": pull / min(mesh, 6)}
        pre = number(p, "pretension", "force", pull / 2 if p.get("loop") == "open" else pull)
        out["pretension"] = pre
        fast = 0.0
        if p.get("mass_per_length") is not None and p.get("n1") is not None:
            v = need(p, "n1", "angular_velocity") * pitch * z1 / (2 * math.pi)
            fast = need(p, "mass_per_length", "linear_mass") * v * v
        tight = pre + pull / 2 + fast if pre >= pull / 2 else pull + fast
        out["tight_side"] = tight
        parts.append(f"tight side {fmt_sig(tight, 4)} N with {fmt_sig(pre, 4)} N of pretension")
        if pre < pull / 2 * (1 - 1e-9):
            ctx.warn(
                "The slack side goes loose: the teeth can jump. A pretension of at least half of the force."
            )
        if p.get("tension_allowed") is not None:
            out["safety"] = need(p, "tension_allowed", "force") / tight
            out["ok"] = out["safety"] >= 1
        if p.get("strand_stiffness") is not None:  # force for a strain of 1
            ea = need(p, "strand_stiffness", "force")
            strand = number(p, "span", "length", c)
            # both strands work while the slack one is still tight; the longer one closes the loop
            other = (
                teeth * pitch - strand - math.pi * (r1 + r2)
                if p.get("span") is not None
                else strand
            )
            stiff = ea / strand + (ea / other if pre >= pull / 2 and other > 0 else 0.0)
            out |= {"stiffness": stiff, "stretch": pull / stiff}
            parts.append(f"it stretches by {fmt_sig(pull / stiff * 1e6, 4)} um")
        if p.get("mass_per_length") is not None:
            strand = number(p, "span", "length", c)
            out["pluck_frequency"] = math.sqrt(pre / need(p, "mass_per_length", "linear_mass")) / (
                2 * strand
            )
            parts.append(f"plucked it sounds at {fmt_sig(out['pluck_frequency'], 4)} Hz")
    ctx.units = {k: "m" for k in ("belt_length", "center", "pitch_d1", "pitch_d2", "stretch")} | {
        k: "N" for k in ("force", "force_per_tooth", "pretension", "tight_side")
    }
    ctx.units |= {"stiffness": "N/m", "pluck_frequency": "Hz"}
    ctx.units = {k: u for k, u in ctx.units.items() if k in out}
    ctx.formula = (
        "L = 2 c cos(b) + pi (r1 + r2) + 2 b (r2 - r1), sin(b) = (r2 - r1)/c; T1 = T0 + F/2 + m v^2; k = "
        "EA/l1 + EA/l2; f = sqrt(T0/m)/(2 l)"
    )
    ctx.formatted = sentence(parts)
    ctx.warn(
        "tension_allowed and strand_stiffness (N for a strain of 1) belong to the belt and its width: they are "
        "in the catalogue."
    )
    return out


# ------------------------------------------------------------------ cutting stock


def _bars(
    sizes: list[float], counts: list[int], stock: float, kerf: float
) -> tuple[list[tuple[int, tuple[int, ...]]], bool]:
    """Bars and their patterns: integer programme on the maximal patterns, or first fit when they are too many."""
    n, room = len(sizes), stock + kerf
    pieces = [s + kerf for s in sizes]
    patterns: list[tuple[int, ...]] = []

    def grow(i: int, left: float, made: tuple[int, ...]) -> None:
        if len(patterns) > 20_000:
            return
        most = min(counts[i], int((left + 1e-9) / pieces[i]))
        if i == n - 1:
            patterns.append((*made, most))
            return
        for k in range(most, -1, -1):
            grow(i + 1, left - k * pieces[i], (*made, k))

    grow(0, room, ())
    if len(patterns) <= 20_000:
        from scipy.optimize import Bounds, LinearConstraint, milp

        a = np.array(patterns, dtype=float).T
        least: Any = np.array(counts)
        need_all = LinearConstraint(a, least, np.inf)
        found = milp(np.ones(a.shape[1]), constraints=need_all, integrality=np.ones(a.shape[1]),
                     bounds=Bounds(0, np.inf), options={"time_limit": 4.0})  # fmt: skip
        if found.x is not None:
            used = [(round(x), patterns[j]) for j, x in enumerate(found.x) if x > 0.5]
            left, clean = list(counts), []
            for times, made in sorted(used, reverse=True):
                for _ in range(times):
                    take = tuple(min(k, r) for k, r in zip(made, left, strict=True))
                    left = [r - t for r, t in zip(left, take, strict=True)]
                    clean.append(take)
            grouped: dict[tuple[int, ...], int] = {}
            for take in clean:
                grouped[take] = grouped.get(take, 0) + 1
            return [(t, k) for k, t in grouped.items()], found.status == 0
    bars: list[tuple[float, list[int]]] = []
    for i in sorted(range(n), key=lambda j: -sizes[j]):
        for _ in range(counts[i]):
            for b, (left_over, made) in enumerate(bars):
                if left_over >= pieces[i] - 1e-9:
                    made[i] += 1
                    bars[b] = (left_over - pieces[i], made)
                    break
            else:
                made = [0] * n
                made[i] = 1
                bars.append((room - pieces[i], made))
    grouped = {}
    for _, made in bars:
        grouped[tuple(made)] = grouped.get(tuple(made), 0) + 1
    return [(t, k) for k, t in grouped.items()], False


def _shelves(
    items: list[tuple[float, float, int]], w: float, h: float, kerf: float, turn: bool
) -> list[list[list[float]]]:
    """Rectangles on sheets in shelves, tallest first (best shelf)."""
    boxes = []
    for a, b, i in items:
        options = [(a, b)] + ([(b, a)] if turn else [])
        fits = [(x, y) for x, y in options if x <= w + 1e-9 and y <= h + 1e-9]
        if not fits:
            raise _bad(f"Piece {i + 1} is larger than the sheet.")
        boxes.append((*min(fits, key=lambda q: q[1]), i))
    boxes.sort(key=lambda q: (-q[1], -q[0]))
    sheets: list[
        tuple[float, list[list[float]], list[list[float]]]
    ] = []  # free height, shelves [y, height, free width], placed
    for a, b, i in boxes:
        best: tuple[float, int, int, float, float] | None = None
        for s, (_, shelves, _) in enumerate(sheets):
            for k, (_, tall, free) in enumerate(shelves):
                for x, y in [(a, b)] + ([(b, a)] if turn else []):
                    if (
                        x <= free + 1e-9
                        and y <= tall + 1e-9
                        and (best is None or free - x < best[0])
                    ):
                        best = (free - x, s, k, x, y)
        if best is None:
            for s, (free_h, shelves, _) in enumerate(sheets):
                if b <= free_h + 1e-9:
                    shelves.append([h - free_h, b, w])
                    sheets[s] = (free_h - b - kerf, shelves, sheets[s][2])
                    best = (0.0, s, len(shelves) - 1, a, b)
                    break
            else:
                sheets.append((h - b - kerf, [[0.0, b, w]], []))
                best = (0.0, len(sheets) - 1, 0, a, b)
        _, s, k, x, y = best
        shelf = sheets[s][1][k]
        sheets[s][2].append([i + 1, w - shelf[2], shelf[0], x, y])
        shelf[2] -= x + kerf
    return [s[2] for s in sheets]


@op("cutting_stock", ("pieces", "stock", "kerf", "price", "rotate"))
def _cutting(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw, stock = p.get("pieces"), p.get("stock")
    example = '{"pieces": [[1.2, 4], [0.75, 6]], "stock": 6, "kerf": 0.003}'
    flat = isinstance(stock, list) and len(stock) == 2 and not isinstance(stock[1], str)
    width = 3 if flat else 2
    if (
        not isinstance(raw, list)
        or not raw
        or any(not isinstance(r, list) or len(r) != width for r in raw)
    ):
        raise _bad(
            "params.pieces: [length, number] for bars, [width, height, number] for sheets, in the unit of stock.",
            example,
        )
    rows = [[need({"pieces": x}, "pieces", None) for x in r] for r in raw]
    if any(r[-1] != int(r[-1]) for r in rows) or sum(r[-1] for r in rows) > 5000:
        raise _bad(
            "params.pieces: the last value of each row is a whole number of pieces, 5000 in all at most.",
            example,
        )
    kerf = _opt(p, "kerf", None, 0.0)
    counts = [int(r[-1]) for r in rows]
    if not flat:
        size = need({"stock": stock}, "stock", None)
        if len(rows) > 12:
            raise _bad("At most 12 different lengths.")
        if max(r[0] for r in rows) > size:
            raise _bad("A piece is longer than the bar.")
        layout, exact = _bars([r[0] for r in rows], counts, size, kerf)
        number_of = sum(t for t, _ in layout)
        used = math.fsum(r[0] * r[1] for r in rows)
        total = number_of * size
        out: dict[str, Any] = {
            "stock_needed": number_of,
            "patterns": [{"times": t, "pieces": list(k)} for t, k in sorted(layout, reverse=True)],
            "proven_least": exact
            or number_of == math.ceil((used + kerf * sum(counts) - kerf * number_of) / size - 1e-9),
        }
        what = "bar" if number_of == 1 else "bars"
    else:
        w, h = (need({"stock": x}, "stock", None) for x in list(stock or []))
        items = [(r[0], r[1], i) for i, r in enumerate(rows) for _ in range(counts[i])]
        if len(items) > 400:
            raise _bad("At most 400 pieces on sheets.")
        turn = choice(p, "rotate", ("yes", "no"), "yes") == "yes"
        plain = _shelves(items, w, h, kerf, turn)
        across = _shelves([(b, a, i) for a, b, i in items], h, w, kerf, turn)
        tries = [plain, [[[q[0], q[2], q[1], q[4], q[3]] for q in s] for s in across]]
        plan = min(tries, key=len)
        used, total = math.fsum(a * b for a, b, _ in items), len(plan) * w * h
        number_of = len(plan)
        out = {
            "stock_needed": number_of,
            "layout": plan,
            "proven_least": number_of == math.ceil(used / (w * h) - 1e-9),
        }
        what = "sheet" if number_of == 1 else "sheets"
        ctx.warn(
            "Sheets: pieces in shelves, for straight cuts. A nesting program can save some more. layout: piece, "
            "x, y, width, height."
        )
    out |= {"waste_share": 1 - used / total, "used": used}
    text = f"{number_of} {what}, {fmt_sig(100 * out['waste_share'], 3)} % of waste"
    if p.get("price") is not None:
        out["cost"] = number_of * need(p, "price", None)
        text += f", cost {fmt_sig(out['cost'], 6)}"
    ctx.formula = (
        "least number of bars with sum(patterns) >= pieces, each pattern within the bar (piece + kerf); "
        "sheets: shelves, tallest first"
    )
    ctx.formatted = text + "."
    return out


# ------------------------------------------------------------------ glue, coatings, tempering


@op(
    "adhesive_joint",
    ("force", "width", "overlap", "t1", "t2", "E1", "E2", "G", "bond", "strength", "safety"),
)
def _glue(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f, b, ell = need(p, "force", "force"), need(p, "width", "length"), need(p, "overlap", "length")
    t1, e1 = need(p, "t1", "length"), need(p, "E1", "pressure")
    t2, e2 = number(p, "t2", "length", t1), number(p, "E2", "pressure", e1)
    g, bond = need(p, "G", "pressure"), number(p, "bond", "length", 0.2e-3)
    a1, a2 = 1 / (e1 * t1), 1 / (e2 * t2)
    lam = math.sqrt(g / bond * (a1 + a2))
    mean = f / (b * ell)

    def peak(length: float) -> float:
        x = lam * length / 2
        # Volkersen: larger of the two ends
        return f / b * lam / 2 * (1 / math.tanh(x) + abs(a1 - a2) / (a1 + a2) * math.tanh(x))

    top = peak(ell)
    useful = 6 / lam
    out: dict[str, Any] = {
        "mean_stress": mean,
        "peak_stress": top,
        "peak_ratio": top / mean,
        "useful_overlap": useful,
    }
    text = f"Mean shear {fmt_sig(mean / 1e6, 3)} MPa, peak {fmt_sig(top / 1e6, 3)} MPa at the ends"
    if p.get("strength") is not None:
        s, safe = need(p, "strength", "pressure"), number(p, "safety", None, 3.0)
        out |= {"force_allowed": f * s / top / safe, "ok": top * safe <= s * (1 + 1e-9)}
        text += (
            f"; it holds {fmt_sig(out['force_allowed'], 4)} N with a safety of {fmt_sig(safe, 3)}"
        )
    if ell > useful:
        ctx.warn(
            "Longer than the useful overlap: the middle does not work. Widen the joint instead."
        )
    ctx.units = {
        k: u
        for k, u in {
            "mean_stress": "Pa",
            "peak_stress": "Pa",
            "useful_overlap": "m",
            "force_allowed": "N",
        }.items()
        if k in out
    }
    ctx.formula = "Volkersen: l = sqrt(G/t_g (1/(E1 t1) + 1/(E2 t2))); peak = F l/(2 b) (coth(l L/2) + |difference| tanh(l L/2))"
    ctx.formatted = text + "."
    ctx.warn(
        "Shear only: a single lap also bends and peels, taper the ends or use a double lap. Heat, water and "
        "years take away half of the strength or more; the surface decides."
    )
    return out


# metal: density, molar mass, electrons
_PLATING = {
    "zinc": (7140, 0.06538, 2),
    "nickel": (8908, 0.0586934, 2),
    "copper_acid": (8960, 0.063546, 2),
    "copper_cyanide": (8960, 0.063546, 1),
    "chromium_hex": (7190, 0.0519961, 6),
    "chromium_tri": (7190, 0.0519961, 3),
    "tin": (7265, 0.11871, 2),
    "silver": (10490, 0.1078682, 1),
    "gold": (19300, 0.196966569, 1),
}
_CURRENT = {"zinc": 0.95, "nickel": 0.95, "chromium_hex": 0.15, "chromium_tri": 0.15}


@op(
    "coating_thickness",
    ("metal", "current_density", "time", "thickness", "efficiency", "area", "d", "kind"),
)
def _coating(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    j = need(p, "current_density", None)  # A/m2
    if (p.get("time") is None) == (p.get("thickness") is None):
        raise _bad("Give time or thickness.")
    if choice(p, "kind", ("plating", "anodizing"), "plating") == "anodizing":
        # aluminium oxide Al2O3, 6 electrons; porous film
        rate = share(p, "efficiency", 0.75) * j * 0.101961 / (6 * 96485.33212 * 3100 * 0.8)
        outside, name = 0.5, "oxide"
        ctx.warn(
            "Anodizing: about half of the film grows into the metal, half outwards; the pores make the thickness "
            "uncertain by 20 %."
        )
    else:
        name = choice(p, "metal", tuple(_PLATING))
        rho, molar, z = _PLATING[name]
        rate = (
            share(p, "efficiency", _CURRENT.get(name, 0.97)) * j * molar / (z * 96485.33212 * rho)
        )
        outside = 1.0
    if p.get("time") is not None:
        time = need(p, "time", "time")
        thick = rate * time
    else:
        thick = need(p, "thickness", "length")
        time = thick / rate
    out: dict[str, Any] = {"thickness": thick, "time": time, "growth_diameter": 2 * thick * outside}
    if p.get("area") is not None:
        area = need(p, "area", "area")
        out |= {"current": j * area}
        if name in _PLATING:
            out["mass"] = area * thick * _PLATING[name][0]
    if p.get("d") is not None:
        out["d_after"] = need(p, "d", "length") + out["growth_diameter"]
    ctx.units = {
        "thickness": "m",
        "time": "s",
        "growth_diameter": "m",
        "current": "A",
        "mass": "kg",
        "d_after": "m",
    }
    ctx.units = {k: u for k, u in ctx.units.items() if k in out}
    ctx.formula = "Faraday: thickness = efficiency j t M/(z F rho); a diameter grows by twice the thickness (once for anodizing)"
    ctx.formatted = (
        f"{fmt_sig(thick * 1e6, 4)} um of {name.replace('_', ' ')} in {fmt_sig(time / 60, 4)} min; a "
        f"diameter grows by {fmt_sig(out['growth_diameter'] * 1e6, 4)} um."
    )
    ctx.warn(
        "Mean thickness: edges and outer corners take 2 to 3 times more, holes less. current_density is in A/m2 "
        "(1 A/dm2 = 100). High-strength steel needs baking against hydrogen."
    )
    return out


@op("temper_equivalent", ("T", "time", "constant", "T_new", "time_new", "curve", "hardness"))
def _temper(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    c = number(p, "constant", None, 20.0)

    def value(temp_c: float, seconds: float) -> float:
        return (temp_c + 273.15) * (c + math.log10(seconds / 3600))

    out: dict[str, Any] = {}
    text: list[str] = []
    curve = p.get("curve")
    points: list[tuple[float, float]] = []
    if curve is not None:
        if (
            not isinstance(curve, list)
            or len(curve) < 2
            or any(not isinstance(r, list) or len(r) != 2 for r in curve)
        ):
            raise _bad(
                "params.curve: rows [temperature in C, hardness after one hour], from the data sheet of the steel."
            )
        points = sorted(
            (value(need({"T": r[0]}, "T", None), 3600), need({"h": r[1]}, "h", None)) for r in curve
        )
    if p.get("T") is not None:
        temp, time = celsius(p, "T"), number(p, "time", "time", 3600.0)
        here = value(temp, time)
        out["parameter"] = here
        text.append(f"parameter {fmt_sig(here, 6)}")
    elif p.get("hardness") is not None and points:
        want = need(p, "hardness", None)
        xs, ys = [a for a, _ in points], [b for _, b in points]
        if not min(ys) <= want <= max(ys):
            raise _bad("params.hardness is outside the curve.")
        here = (
            float(np.interp(-want, [-y for y in ys], xs))
            if ys[0] > ys[-1]
            else float(np.interp(want, ys, xs))
        )
        out["parameter"] = here
    else:
        raise _bad("Give T and time, or hardness with curve.")
    if points and p.get("hardness") is None:
        xs, ys = [a for a, _ in points], [b for _, b in points]
        if not xs[0] <= here <= xs[-1]:
            raise _bad("This tempering is outside the curve given.")
        out["hardness"] = float(np.interp(here, xs, ys))
        text.append(f"hardness about {fmt_sig(out['hardness'], 3)}")
    if p.get("T_new") is not None:
        out["time_equal"] = 3600 * 10 ** (here / (celsius(p, "T_new") + 273.15) - c)
        text.append(f"the same at the new temperature in {fmt_sig(out['time_equal'] / 3600, 4)} h")
    if p.get("time_new") is not None or (p.get("hardness") is not None and p.get("T_new") is None):
        out["T_equal"] = (
            here / (c + math.log10(number(p, "time_new", "time", 3600.0) / 3600)) - 273.15
        )
        text.append(f"the same effect at {fmt_sig(out['T_equal'], 4)} C")
    ctx.units = {
        k: u for k, u in {"parameter": "K", "time_equal": "s", "T_equal": "C"}.items() if k in out
    }
    ctx.formula = (
        "Hollomon-Jaffe: P = T (C + log10(t)), T in K, t in hours, C = 20; equal P, equal hardness"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Plain and low-alloy steels, fully quenched. Between 250 and 400 C many steels become brittle; steels "
        "with chromium and molybdenum harden again near 550 C."
    )
    return out


# ------------------------------------------------------------------ molten plastic


def _capillary(q: float, r: float, length: float, k: float, n: float) -> tuple[float, float]:
    """Pressure drop and wall shear rate of a power-law melt in a round channel."""
    rate = (3 * n + 1) / n * q / (math.pi * r**3)
    return 2 * k * rate**n * length / r, rate


@op(
    "mold_filling",
    (
        "volume",
        "time",
        "wall",
        "flow_length",
        "flow_width",
        "K",
        "n",
        "runner_d",
        "runner_length",
        "core_d",
        "core_length",
        "E_hot",
        "shrinkage",
        "mu",
        "draft_deg",
        "nu",
        "machine_pressure",
    ),
)
def _filling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    text = []
    if p.get("volume") is not None:
        vol, h = need(p, "volume", "volume"), need(p, "wall", "length")
        time = need(p, "time", "time")
        k, n = need(p, "K", None), need(p, "n", None)
        if not 0.1 <= n <= 1:
            raise _bad(
                "params.n, the exponent of the melt, is 0.2 to 0.5 for most plastics, at most 1."
            )
        q = vol / time
        rate = (4 * n + 2) / n * q / (need(p, "flow_width", "length") * h * h)
        cavity = 2 * k * rate**n * need(p, "flow_length", "length") / h
        out |= {"flow": q, "shear_rate": rate, "cavity_drop": cavity}
        total = cavity
        if p.get("runner_d") is not None:
            drop, wall_rate = _capillary(
                q, need(p, "runner_d", "length") / 2, need(p, "runner_length", "length"), k, n
            )
            out |= {"runner_drop": drop, "runner_shear_rate": wall_rate}
            total += drop
        out |= {
            "injection_pressure": total,
            "mean_cavity_pressure": cavity / 2,
            "flow_ratio": need(p, "flow_length", "length") / h,
        }
        text.append(
            f"injection pressure {fmt_sig(total / 1e6, 4)} MPa, {fmt_sig(cavity / 2e6, 3)} MPa on average in the cavity"
        )
        if p.get("machine_pressure") is not None:
            out["ok"] = total <= 0.8 * need(p, "machine_pressure", "pressure")
        ctx.warn(
            "The skin that freezes narrows the channel: thin walls need 1.5 to 2 times this pressure."
        )
    if p.get("core_d") is not None:
        d, ell = need(p, "core_d", "length"), need(p, "core_length", "length")
        h, nu = need(p, "wall", "length"), number(p, "nu", None, 0.4)
        mu, tilt = number(p, "mu", None, 0.4), math.radians(_opt(p, "draft_deg", None, 1.0))
        squeeze = (
            need(p, "E_hot", "pressure") * need(p, "shrinkage", None) * 2 * h / (d * (1 - nu / 2))
        )
        grip = max(0.0, mu * math.cos(tilt) - math.sin(tilt))
        out |= {
            "core_pressure": squeeze,
            "ejection_force": squeeze * math.pi * d * ell * grip,
            "draft_free_deg": math.degrees(math.atan(mu)),
        }
        text.append(f"{fmt_sig(out['ejection_force'], 4)} N to push the part off the core")
        ctx.warn(
            "A closed core also holds by vacuum: an air valve, or 0.1 MPa on its section more."
        )
    if not out:
        raise _bad("Give volume (filling) or core_d (ejection).")
    ctx.units = {
        k: "Pa"
        for k in (
            "cavity_drop",
            "runner_drop",
            "injection_pressure",
            "mean_cavity_pressure",
            "core_pressure",
        )
    }
    ctx.units |= {
        "flow": "m3/s",
        "shear_rate": "1/s",
        "runner_shear_rate": "1/s",
        "ejection_force": "N",
        "draft_free_deg": "deg",
    }
    ctx.units = {k: u for k, u in ctx.units.items() if k in out}
    ctx.formula = (
        "slot: dp = 2 K L/h ((4n + 2)/n Q/(W h^2))^n; round: 2 K L/r ((3n + 1)/n Q/(pi r^3))^n; core: p = E "
        "s 2 h/(d (1 - nu/2)), F = p pi d L (mu cos - sin)"
    )
    ctx.formatted = sentence(text)
    ctx.warn("K (Pa s^n) and n at the temperature of the melt, from the data sheet or a rheometer.")
    return out


@op(
    "extruder_push",
    (
        "flow",
        "nozzle_d",
        "nozzle_length",
        "K",
        "n",
        "filament_d",
        "melt_d",
        "melt_length",
        "motor_torque",
        "ratio",
        "gear_d",
        "efficiency",
        "grip",
    ),
)
def _extruder(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, length = need(p, "nozzle_d", "length"), number(p, "nozzle_length", "length", 0.6e-3)
    k, n = need(p, "K", None), need(p, "n", None)
    if not 0.1 <= n <= 1:
        raise _bad(
            "params.n, the exponent of the melt, is 0.3 to 0.8 for printing plastics, at most 1."
        )
    wire = number(p, "filament_d", "length", 1.75e-3)
    bore, long = number(p, "melt_d", "length", 2.0e-3), number(p, "melt_length", "length", 0.012)
    face = math.pi / 4 * wire * wire

    def drop(q: float) -> float:
        tip, _ = _capillary(q, d / 2, length, k, n)
        zone, _ = _capillary(q, bore / 2, long, k, n)
        # cone of 60 degrees from the bore to the tip, slice by slice
        r = np.linspace(d / 2, bore / 2, 400)
        rate = (3 * n + 1) / n * q / (math.pi * r**3)
        cone = float(np.trapezoid(2 * k * rate**n / r, r)) / math.tan(math.radians(30))
        return tip + zone + cone

    q = need(p, "flow", "flow_rate")
    press = drop(q)
    out: dict[str, Any] = {
        "pressure": press,
        "force": press * face,
        "shear_rate": (3 * n + 1) / n * q / (math.pi * (d / 2) ** 3),
    }
    text = [
        f"{fmt_sig(press / 1e6, 3)} MPa in the nozzle, {fmt_sig(press * face, 3)} N on the filament"
    ]
    limits = []
    if p.get("motor_torque") is not None:
        push = (
            need(p, "motor_torque", "torque")
            * number(p, "ratio", None, 3.0)
            * share(p, "efficiency", 0.85)
            * 2
            / need(p, "gear_d", "length")
        )
        out["push_of_motor"] = push
        limits.append(push)
    if p.get("grip") is not None:
        limits.append(need(p, "grip", "force"))
    if limits:
        most = min(limits)
        lo, hi = 0.0, q
        while drop(hi) * face < most and hi < 1e-3:
            hi *= 2
        for _ in range(100):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if drop(mid) * face < most else (lo, mid)
        out |= {
            "push_available": most,
            "flow_limit": lo,
            "margin": most / (press * face),
            "ok": most >= 1.5 * press * face,
        }
        text.append(f"the extruder pushes {fmt_sig(most, 3)} N: up to {fmt_sig(lo * 1e9, 3)} mm3/s")
        if not out["ok"]:
            ctx.warn(
                "Less than 1.5 times the push needed: it skips or grinds the filament. Hotter, slower, a wider "
                "nozzle or more ratio."
            )
    ctx.units = {
        "pressure": "Pa",
        "force": "N",
        "shear_rate": "1/s",
        "push_of_motor": "N",
        "push_available": "N",
        "flow_limit": "m3/s",
    }
    ctx.units = {k2: u for k2, u in ctx.units.items() if k2 in out}
    ctx.formula = (
        "power law in tip, cone and melt zone: dp = 2 K L/r ((3n + 1)/n Q/(pi r^3))^n; push = T i eff "
        "2/D_gear; F = p pi d^2/4"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Melt at one temperature: fast printing pushes colder plastic and more pressure, see hotend_power. K (Pa "
        "s^n) and n for the plastic at the nozzle temperature."
    )
    return out


# ------------------------------------------------------------------ time and cost of a print


@op(
    "print_job",
    (
        "volume",
        "area",
        "height",
        "layer_height",
        "line_width",
        "walls",
        "infill",
        "top_bottom",
        "speed",
        "acceleration",
        "segment",
        "max_flow",
        "travel_share",
        "layer_change",
        "density",
        "filament_d",
        "price",
        "power",
        "energy_price",
        "warm_up",
        "waste",
        "copies",
        "horizontal_area",
    ),
)
def _print(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    vol, skin = need(p, "volume", "volume"), need(p, "area", "area")
    high, layer = need(p, "height", "length"), number(p, "layer_height", "length", 0.2e-3)
    line = number(p, "line_width", "length", 0.45e-3)
    walls, caps = _count(p, "walls", 3), _count(p, "top_bottom", 4)
    fill = share(p, "infill", 0.15) if p.get("infill") != 0 else 0.0
    flat = number(p, "horizontal_area", "area", min(skin / 3, 2 * vol / high))
    if flat > skin:
        raise _bad("params.horizontal_area, top and bottom faces, is part of area.")
    shell = min(vol, (skin - flat) * walls * line + flat * caps * layer)
    plastic = shell + fill * (vol - shell)
    speed, acc = need(p, "speed", "velocity"), number(p, "acceleration", "acceleration", 3.0)
    piece = number(p, "segment", "length", 0.02)
    top = speed
    if p.get("max_flow") is not None:
        top = min(top, need(p, "max_flow", "flow_rate") / (line * layer))
        if top < speed:
            ctx.warn("The hot end limits the speed, not the axes.")
    each = piece / top + top / acc if piece > top * top / acc else 2 * math.sqrt(piece / acc)
    real = piece / each
    count = _count(p, "copies", 1)
    waste = 1 + _opt(p, "waste", None, 0.03)
    layers = math.ceil(high / layer - 1e-9)
    path = plastic * waste / (line * layer)
    time = (path / real * (1 + _opt(p, "travel_share", None, 0.15))) * count + layers * _opt(
        p, "layer_change", "time", 1.0
    )
    time += _opt(p, "warm_up", "time", 300.0)
    rho = number(p, "density", "density", 1240.0)
    mass = plastic * waste * rho * count
    wire = math.pi / 4 * number(p, "filament_d", "length", 1.75e-3) ** 2
    out: dict[str, Any] = {
        "time": time,
        "mass": mass,
        "filament_length": plastic * waste * count / wire,
        "plastic_volume": plastic * waste * count,
        "layers": layers,
        "mean_speed": real,
        "flow": real * line * layer,
        "solid_share": plastic / vol,
    }
    text = f"About {fmt_sig(time / 3600, 3)} h, {fmt_sig(mass * 1e3, 4)} g, {fmt_sig(out['filament_length'], 4)} m of filament"
    if p.get("price") is not None:
        cost = mass * need(p, "price", None)
        if p.get("power") is not None:
            out["energy"] = need(p, "power", "power") * time
            cost += out["energy"] / 3.6e6 * _opt(p, "energy_price", None, 0.0)
        out["cost"] = cost
        text += f", cost {fmt_sig(cost, 4)}"
    ctx.units = {
        "time": "s",
        "mass": "kg",
        "filament_length": "m",
        "plastic_volume": "m3",
        "mean_speed": "m/s",
        "flow": "m3/s",
        "energy": "J",
    }
    ctx.units = {k: u for k, u in ctx.units.items() if k in out}
    ctx.formula = (
        "plastic = walls x side area + layers x flat area + infill x the rest; time = path/(mean speed with "
        "acceleration on each segment) + layers + warming"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "An estimate within 20 to 30 %: the slicer knows the real paths and the supports. price is for a kg, "
        "energy_price for a kWh."
    )
    return out


# ------------------------------------------------------------------ power supply of a machine


@op("power_budget", ("loads", "voltage", "margin", "length", "drop_limit", "simultaneity"))
def _budget(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = '{"voltage": 24, "loads": [{"name": "bed", "power": 300, "duty": 0.6}, {"name": "motors", "power": 60}]}'
    rows = _list(
        p, "loads", {"name", "power", "current", "voltage", "duty", "peak", "length"}, example
    )
    main = need(p, "voltage", "voltage")
    peak = mean = 0.0
    branches = []
    limit = number(p, "drop_limit", None, 0.03)
    sizes = (0.22, 0.34, 0.5, 0.75, 1.0, 1.5, 2.5, 4.0, 6.0, 10.0, 16.0)
    carry = (2, 3, 5, 7, 10, 14, 20, 26, 34, 47, 63)  # A, single copper wires in free air, cautious
    fuses = (0.5, 1, 2, 3, 4, 5, 7.5, 10, 15, 20, 25, 30, 40, 50, 60)
    for i, r in enumerate(rows, 1):
        volts = number(r, "voltage", "voltage", main)
        watts = (
            need(r, "power", "power")
            if r.get("power") is not None
            else need(r, "current", "current") * volts
        )
        duty = share(r, "duty", 1.0)
        amps = watts / volts
        far = number(r, "length", "length", number(p, "length", "length", 0.5))
        need_mm = max(2 * 0.0225 * far * amps / (limit * volts), 0.0)
        fuse = next((x for x in fuses if x >= 1.25 * amps - 1e-9), None)
        size = next(
            (s for s, c in zip(sizes, carry, strict=True) if s >= need_mm and c >= (fuse or amps)),
            None,
        )
        if size is None or fuse is None:
            ctx.warn(f"Branch {i} is too large for these tables: a higher voltage, or more wires.")
        branches.append(
            {
                "name": str(r.get("name", i)),
                "current": amps,
                "fuse": fuse,
                "wire_mm2": size,
                "drop": None if size is None else 2 * 0.0225 * far * amps / size,
            }
        )
        peak += watts * number(r, "peak", None, 1.0)
        mean += watts * duty
    together = share(p, "simultaneity", 1.0)
    margin = number(p, "margin", None, 1.25)
    out = {
        "peak_power": peak * together,
        "mean_power": mean,
        "supply_power": peak * together * margin,
        "supply_current": peak * together * margin / main,
        "branches": branches,
    }
    ctx.units = {
        "peak_power": "W",
        "mean_power": "W",
        "supply_power": "W",
        "supply_current": "A",
        "branches": "A, mm2, V",
    }
    ctx.formula = (
        "supply = sum(power x peak) x simultaneity x margin; fuse >= 1.25 I; wire for the fuse and for the "
        "voltage drop 2 rho L I/S"
    )
    ctx.formatted = (
        f"Supply of at least {fmt_sig(out['supply_power'], 4)} W ({fmt_sig(out['supply_current'], 3)} A "
        f"at {fmt_sig(main, 3)} V); mean {fmt_sig(mean, 4)} W."
    )
    ctx.warn(
        "Extra-low voltage inside a machine, copper at 70 C. Moving cables: flexible strands and one size more. "
        "The mains side is for a qualified electrician."
    )
    return out


# ------------------------------------------------------------------ measuring


@op("gauge_rr", ("data", "tolerance", "sigma"))
def _gauge(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("data")
    try:
        x = np.array(raw, dtype=float)
    except (TypeError, ValueError):
        x = np.zeros(0)
    if x.ndim != 3 or min(x.shape) < 2 or not np.all(np.isfinite(x)):
        raise _bad("params.data: for each operator, for each part, the repeated readings: at least 2 "
                   "of each.", '{"data": [[[10.1, 10.2], [9.8, 9.9]], [[10.2, 10.2], [9.9, 9.8]]], "tolerance": 1}')  # fmt: skip
    o, k, r = (int(v) for v in x.shape)
    grand = x.mean()
    ss_o = k * r * ((x.mean(axis=(1, 2)) - grand) ** 2).sum()
    ss_p = o * r * ((x.mean(axis=(0, 2)) - grand) ** 2).sum()
    cell = x.mean(axis=2)
    ss_e = ((x - cell[:, :, None]) ** 2).sum()
    ss_i = max(0.0, ((x - grand) ** 2).sum() - ss_o - ss_p - ss_e)
    ms_o, ms_p, ms_i, ms_e = (
        ss_o / (o - 1),
        ss_p / (k - 1),
        ss_i / ((o - 1) * (k - 1)),
        ss_e / (o * k * (r - 1)),
    )
    repeat = ms_e
    mix = max(0.0, (ms_i - ms_e) / r)
    who = max(0.0, (ms_o - ms_i) / (k * r))
    part = max(0.0, (ms_p - ms_i) / (o * r))
    grr = repeat + mix + who
    total = grr + part
    if total == 0:
        raise _bad("All the readings are equal.")
    out: dict[str, Any] = {
        "repeatability": math.sqrt(repeat),
        "reproducibility": math.sqrt(mix + who),
        "grr": math.sqrt(grr),
        "part_variation": math.sqrt(part),
        "share_of_variation": math.sqrt(grr / total),
        "categories": int(1.41 * math.sqrt(part / grr)) if grr > 0 else None,
    }
    text = f"Gauge {fmt_sig(100 * out['share_of_variation'], 3)} % of the variation"
    use = out["share_of_variation"]
    if p.get("tolerance") is not None:
        out["share_of_tolerance"] = (
            number(p, "sigma", None, 6.0) * math.sqrt(grr) / need(p, "tolerance", None)
        )
        use = out["share_of_tolerance"]
        text += f", {fmt_sig(100 * use, 3)} % of the tolerance"
    out["verdict"] = (
        "good" if use < 0.1 else "acceptable for some uses" if use <= 0.3 else "not acceptable"
    )
    ctx.formula = (
        "two-way analysis of variance; GRR^2 = repeatability^2 + operators^2 + interaction^2; categories = "
        "1.41 part/GRR; 6 GRR/tolerance"
    )
    ctx.formatted = text + f": {out['verdict']}."
    ctx.warn(
        "Below 10 % good, 10 to 30 % for less important sizes, at least 5 categories. A usual study has 3 "
        "operators, 10 parts, 3 readings."
    )
    return out


@op(
    "length_measurement",
    (
        "length",
        "T_part",
        "T_scale",
        "alpha_part",
        "alpha_scale",
        "abbe_offset",
        "tilt_deg",
        "misalign_deg",
        "thread_d",
        "P",
        "wire_d",
        "sine_bar",
        "angle_deg",
        "blocks",
    ),
)
def _length(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    text = []
    if p.get("length") is not None:
        read = need(p, "length", "length")
        warm_p, warm_s = (
            celsius(p, "T_part", 20.0) - 20,
            celsius(p, "T_scale", celsius(p, "T_part", 20.0)) - 20,
        )
        a_p, a_s = (
            number(p, "alpha_part", "thermal_expansion", 11.5e-6),
            number(p, "alpha_scale", "thermal_expansion", 11.5e-6),
        )
        true = (
            read
            * math.cos(math.radians(_opt(p, "misalign_deg", None, 0.0)))
            * (1 + a_s * warm_s)
            / (1 + a_p * warm_p)
        )
        out |= {"length_20": true, "correction": true - read}
        if p.get("abbe_offset") is not None:
            out["abbe_error"] = need(p, "abbe_offset", "length") * math.tan(
                math.radians(need(p, "tilt_deg", None))
            )
        text.append(
            f"{fmt_sig(true * 1e3, 8)} mm at 20 C, correction {fmt_sig((true - read) * 1e6, 3)} um"
        )
    if p.get("thread_d") is not None:
        d, pitch = need(p, "thread_d", "length"), need(p, "P", "length")
        best = pitch / 2 / math.cos(math.radians(30))
        wire = number(p, "wire_d", "length", best)
        d2 = d - 0.649519 * pitch
        out |= {
            "best_wire": best,
            "over_wires": d2 + 3 * wire - 0.866025 * pitch,
            "pitch_diameter": d2,
        }
        if not 0.505 * pitch < wire < 1.01 * pitch:
            ctx.warn("This wire does not touch the flanks well: use best_wire.")
        text.append(
            f"over three wires of {fmt_sig(wire * 1e3, 4)} mm: {fmt_sig(out['over_wires'] * 1e3, 6)} mm"
        )
    if p.get("sine_bar") is not None:
        bar = need(p, "sine_bar", "length")
        if (p.get("angle_deg") is None) == (p.get("blocks") is None):
            raise _bad("With sine_bar give angle_deg or blocks.")
        if p.get("angle_deg") is not None:
            out["blocks"] = bar * math.sin(math.radians(need(p, "angle_deg", None)))
            text.append(f"gauge blocks of {fmt_sig(out['blocks'] * 1e3, 7)} mm")
        else:
            ratio = need(p, "blocks", "length") / bar
            if ratio >= 1:
                raise _bad("params.blocks is lower than the sine bar.")
            out["angle_deg"] = math.degrees(math.asin(ratio))
            text.append(f"angle of {fmt_sig(out['angle_deg'], 7)} degrees")
    if not out:
        raise _bad("Give length (with temperatures), thread_d with P, or sine_bar.")
    ctx.units = {k: "deg" if k == "angle_deg" else "m" for k in out}
    ctx.formula = (
        "L20 = L (1 + as dTs)/(1 + ap dTp) cos(tilt); Abbe error = offset tan(tilt); over wires M = d2 + 3 "
        "w - 0.866 P; blocks = L sin(angle)"
    )
    ctx.formatted = sentence(text)
    return out
