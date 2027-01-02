"""eng_calc: constructions of geometry, sections of solids, fatigue tests, encoders, flat belts and silent chains (D216)."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy.stats import norm
from scipy.stats import t as student

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt


def _mm(v: float, digits: int = 6) -> str:
    return fmt_sig(v * 1e3, digits)


def _pair(p: dict[str, Any], key: str) -> np.ndarray:
    raw = p.get(key)
    if not isinstance(raw, list) or len(raw) != 2:
        raise _bad(
            f"params.{key} is a point [x, y] in metres or with units.",
            f'{{"{key}": [[10, "mm"], [20, "mm"]]}}',
        )
    return np.array([need({key: v}, key, "length", positive=False) for v in raw])


_KINDS = {
    "polygon": "sides d_out d_in side", "oval": "a b", "ellipse": "a b count", "tangents": "centre r point centre2 r2",
    "golden": "a", "spiral": "r pitch turns count", "divide": "point point2 parts",
}  # fmt: skip


@op(
    "construct_points",
    (
        "kind",
        "sides",
        "d_out",
        "d_in",
        "side",
        "a",
        "b",
        "centre",
        "r",
        "point",
        "centre2",
        "r2",
        "point2",
        "parts",
        "pitch",
        "turns",
        "count",
        "turned_deg",
    ),
)
def _construct(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", tuple(_KINDS))
    used = {*_KINDS[kind].split(), "kind", *(["turned_deg"] if kind == "polygon" else [])}
    if odd := [k for k in p if k not in used and p[k] is not None]:
        raise _bad(f"params.{odd[0]} does not count for {kind}: it uses {_KINDS[kind]}.")
    out: dict[str, Any] = {}
    said: list[str] = []
    if kind == "polygon":
        n = _count(p, "sides", lo=3)
        ways = [k for k in ("d_out", "d_in", "side") if p.get(k) is not None]
        if len(ways) != 1:
            raise _bad("Give one of d_out (through the corners), d_in (across the flats) or side.")
        v = need(p, ways[0], "length")
        r = {
            "d_out": v / 2,
            "d_in": v / 2 / math.cos(math.pi / n),
            "side": v / 2 / math.sin(math.pi / n),
        }[ways[0]]
        a0 = math.radians(_opt(p, "turned_deg", None, 0.0) if p.get("turned_deg") else 0.0)
        out |= {
            "points": [
                [r * math.cos(a0 + 2 * math.pi * i / n), r * math.sin(a0 + 2 * math.pi * i / n)]
                for i in range(n)
            ]
        }
        out |= {
            "d_out": 2 * r,
            "d_in": 2 * r * math.cos(math.pi / n),
            "side": 2 * r * math.sin(math.pi / n),
            "area": n / 2 * r * r * math.sin(2 * math.pi / n),
            "angle_deg": 180 - 360 / n,
        }
        said = [
            f"{n} sides of {_mm(out['side'])} mm",
            f"{_mm(2 * r)} mm through the corners, {_mm(out['d_in'])} mm across the flats",
            f"inner angle {out['angle_deg']:g} degrees",
        ]
    elif kind in ("oval", "ellipse"):
        a, b = need(p, "a", "length"), need(p, "b", "length")
        if a <= b:
            raise _bad("params.a is half of the long axis, b half of the short one.")
        if kind == "ellipse":
            t = np.linspace(0, 2 * math.pi, _count(p, "count", 24, lo=4), endpoint=False)
            focus = math.sqrt(a * a - b * b)
            out |= {
                "points": np.column_stack([a * np.cos(t), b * np.sin(t)]).tolist(),
                "focus": focus,
                "area": math.pi * a * b,
            }
            h = ((a - b) / (a + b)) ** 2
            out["perimeter"] = math.pi * (a + b) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))
            out["r_end"], out["r_side"] = b * b / a, a * a / b
            said = [
                f"foci at {_mm(focus)} mm from the centre",
                f"perimeter {_mm(out['perimeter'])} mm",
                f"radii {_mm(out['r_end'])} mm at the ends, {_mm(out['r_side'])} mm at the sides",
            ]
        else:
            # four arcs: the joints lie on the line from the end of the long axis to that of the short one
            diag = math.hypot(a, b)
            keep = (diag - (a - b)) / 2
            small, large = keep * diag / a, (diag - keep) * diag / b
            x, y = a - small, large - b
            out |= {
                "r_small": small,
                "r_large": large,
                "centres_small": [[x, 0.0], [-x, 0.0]],
                "centres_large": [[0.0, -y], [0.0, y]],
            }
            unit = np.array([x, y]) / math.hypot(x, y)
            joint = np.array([x, 0.0]) + small * unit
            out["joints"] = [
                [float(s * joint[0]), float(q * joint[1])]
                for s, q in ((1, 1), (-1, 1), (-1, -1), (1, -1))
            ]
            lean = math.atan2(y, x)
            out["perimeter"] = 4 * (small * lean + large * (math.pi / 2 - lean))
            said = [
                f"radii {_mm(small)} and {_mm(large)} mm",
                f"centres at {_mm(x)} mm on the long axis and {_mm(y)} mm on the short one",
                f"the arcs meet at {_mm(joint[0])}, {_mm(joint[1])} mm",
            ]
    elif kind == "tangents":
        c, r = _pair(p, "centre"), need(p, "r", "length")
        lines = []
        if p.get("point") is not None:
            if p.get("centre2") is not None:
                raise _bad("Give point, or centre2 with r2.")
            q = _pair(p, "point")
            far = float(np.linalg.norm(q - c))
            if far <= r:
                raise _bad("The point is inside the circle: no line from it touches the circle.")
            base, half = math.atan2(*(q - c)[::-1]), math.acos(r / far)
            for s in (1, -1):
                touch = c + r * np.array([math.cos(base + s * half), math.sin(base + s * half)])
                lines.append({"from": q.tolist(), "to": touch.tolist(), "kind": "from the point"})
            out["length"] = math.sqrt(far**2 - r**2)
        else:
            c2, r2 = _pair(p, "centre2"), need(p, "r2", "length")
            d = c2 - c
            far, base = float(np.linalg.norm(d)), math.atan2(d[1], d[0])
            if far <= abs(r - r2):
                raise _bad("One circle lies in the other: no line touches both.")
            for cross, label in ((1, "outer"), (-1, "inner")):
                k = (r - cross * r2) / far
                if abs(k) > 1:
                    continue
                for s in (1, -1):
                    ang = base + s * math.acos(k)
                    u = np.array([math.cos(ang), math.sin(ang)])
                    lines.append(
                        {
                            "from": (c + r * u).tolist(),
                            "to": (c2 + cross * r2 * u).tolist(),
                            "kind": label,
                        }
                    )
        out["lines"] = lines
        said = [
            f"{line['kind']}: ({_mm(line['from'][0])}, {_mm(line['from'][1])}) to ({_mm(line['to'][0])}, {_mm(line['to'][1])}) mm"
            for line in lines
        ]
    elif kind == "golden":
        a = need(p, "a", "length")
        gold = (1 + math.sqrt(5)) / 2
        out |= {"longer": a / gold, "shorter": a - a / gold, "next": a * gold}
        said = [
            f"{_mm(a / gold)} and {_mm(a - a / gold)} mm",
            f"the next longer is {_mm(a * gold)} mm",
        ]
    elif kind == "spiral":
        r0, pitch, turns = (
            need(p, "r", "length"),
            need(p, "pitch", "length"),
            need(p, "turns", None),
        )
        t = np.linspace(0, 2 * math.pi * turns, _count(p, "count", 49, lo=4))
        k = pitch / (2 * math.pi)
        rad = r0 + k * t
        out["points"] = np.column_stack([rad * np.cos(t), rad * np.sin(t)]).tolist()
        part = lambda v: v * math.sqrt(v * v + k * k) + k * k * math.asinh(v / k)  # noqa: E731
        out |= {"length": (part(float(rad[-1])) - part(r0)) / (2 * k), "r_end": float(rad[-1])}
        said = [f"ends at a radius of {_mm(out['r_end'])} mm", f"{_mm(out['length'])} mm long"]
    else:
        a, b, n = _pair(p, "point"), _pair(p, "point2"), _count(p, "parts", lo=2)
        out["points"] = [(a + (b - a) * i / n).tolist() for i in range(n + 1)]
        out["part"] = float(np.linalg.norm(b - a)) / n
        said = [f"{n} parts of {_mm(out['part'])} mm"]
    ctx.formula = {
        "polygon": "corners on a circle, 360 / n apart",
        "oval": "four arcs that meet with the same tangent on the line a to b",
        "ellipse": "x = a cos t, y = b sin t; perimeter of Ramanujan",
        "tangents": "the radius at the touching point is square to the line",
        "golden": "a : x = x : (a - x), ratio 1.618034", "spiral": "r = r0 + pitch turns", "divide": "equal steps along the line",
    }[kind]  # fmt: skip
    _set(
        ctx,
        out,
        {
            "points d_out d_in side focus perimeter r_end r_side r_small r_large centres_small": "m",
            "centres_large joints length lines longer shorter next part": "m",
            "area": "m2",
        },
    )
    ctx.formatted = sentence(said)
    return out


@op("plane_section", ("solid", "d", "h", "d_top", "cut_deg", "cut_height", "count"))
def _section(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    solid = choice(p, "solid", ("cone", "cylinder", "sphere"))
    r, n = need(p, "d", "length") / 2, _count(p, "count", 24, lo=8)
    high = need(
        p, "cut_height", "length", positive=solid != "sphere"
    )  # where the plane meets the axis, from the base (the centre of the sphere)
    lean = (
        math.radians(need(p, "cut_deg", None, positive=False))
        if p.get("cut_deg") is not None
        else 0.0
    )
    if not 0 <= lean <= math.pi / 2:
        raise _bad("params.cut_deg is the slope of the plane from the base, 0 to 90.")
    out: dict[str, Any] = {}
    if solid == "sphere":
        away = abs(high) * math.cos(lean)
        if away >= r:
            raise _bad("The plane does not touch the sphere.")
        cut = math.sqrt(r * r - away * away)
        cap = r - away
        out |= {
            "curve": "circle",
            "a": cut,
            "b": cut,
            "area": math.pi * cut**2,
            "cap_volume": math.pi * cap**2 * (3 * r - cap) / 3,
            "cap_surface": 2 * math.pi * r * cap,
        }
        said = [f"circle of {_mm(2 * cut)} mm", f"the smaller cap is {_mm(cap)} mm high"]
    elif solid == "cylinder":
        if lean > math.radians(89.9):
            raise _bad("A plane along the axis of a cylinder cuts a rectangle: d wide, h high.")
        out |= {
            "curve": "circle" if lean == 0 else "ellipse",
            "a": r / math.cos(lean),
            "b": r,
            "area": math.pi * r * r / math.cos(lean),
        }
        out["highest"], out["lowest"] = high + r * math.tan(lean), high - r * math.tan(lean)
        if p.get("h") is not None and (
            out["highest"] > need(p, "h", "length") or out["lowest"] < 0
        ):
            ctx.warn("The plane leaves the cylinder through an end: the ellipse is cut off there.")
        said = [
            f"{out['curve']} {_mm(2 * out['a'])} x {_mm(2 * r)} mm",
            f"from {_mm(out['lowest'])} to {_mm(out['highest'])} mm high",
        ]
    else:
        h = need(p, "h", "length")
        top = need(p, "d_top", "length") / 2 if p.get("d_top") is not None else 0.0
        if top >= r:
            raise _bad("params.d_top is smaller than d: with equal ends it is a cylinder.")
        apex = h * r / (r - top)
        side = math.atan2(apex, r)  # slope of the side from the base
        if high >= apex:
            raise _bad("The plane meets the axis above the tip of the cone.")
        gap = apex - high
        k = r / apex  # radius for each metre below the tip
        # in the plane of symmetry: points where the cut meets the two sides, x along the base, z down from the tip
        m = math.tan(lean) if lean < math.pi / 2 else math.inf
        steep = "ellipse" if lean < side else "hyperbola"
        kind = "parabola" if abs(lean - side) < 1e-9 else "circle" if lean == 0 else steep
        out["curve"] = kind
        if kind in ("circle", "ellipse"):
            x1, x2 = k * gap / (1 + k * m), -k * gap / (1 - k * m)  # right, left: z = gap - m x
            long = (x1 - x2) / math.cos(lean) / 2
            mid = (x1 + x2) / 2
            z = gap - m * mid
            short = math.sqrt((k * z) ** 2 - mid**2)
            out |= {
                "a": long,
                "b": short,
                "area": math.pi * long * short,
                "highest": apex - (gap - m * x1),
                "lowest": apex - (gap - m * x2),
            }
            if out["lowest"] < 0 or out["highest"] > h + 1e-12:
                ctx.warn("The plane leaves the cone through an end: the curve is cut off there.")
            said = [
                f"{kind} {_mm(2 * long)} x {_mm(2 * short)} mm",
                f"from {_mm(out['lowest'])} to {_mm(out['highest'])} mm high",
            ]
        else:
            said = [
                f"{kind}: the plane is {'parallel to' if kind == 'parabola' else 'steeper than'} "
                f"the side, that stands at {fmt_sig(math.degrees(side), 4)} degrees"
            ]
            if kind == "parabola":
                out["parameter"] = k * gap * math.cos(lean)
        # the true shape, point by point: along the plane from the axis, and half of the width there
        s = []
        for z in np.linspace(0, 1, n + 1):
            level = top / k + (apex - top / k) * float(
                z
            )  # from the small end to the base, below the tip
            x = (gap - level) / m if m not in (0.0, math.inf) else 0.0
            if m == 0.0:
                break
            if m == math.inf:
                x = 0.0
                s.append([level - gap, k * level])
                continue
            wide = (k * level) ** 2 - x * x
            if wide >= 0:
                s.append([(level - gap) / math.sin(lean), math.sqrt(wide)])
        if s:
            out["true_shape"] = s
    ctx.warn(
        "true_shape gives [distance along the plane from the axis, downwards; half width]: mirror it."
        if "true_shape" in out
        else "Ideal solid, without radii."
    )
    ctx.formula = (
        "slope of the cut below that of the side: ellipse; equal: parabola; above: hyperbola"
    )
    _set(
        ctx,
        out,
        {
            "a b highest lowest cap_height parameter true_shape": "m",
            "area cap_surface": "m2",
            "cap_volume": "m3",
        },
    )
    ctx.formatted = sentence(said)
    return out


@op("fatigue_test", ("points", "staircase", "step", "N", "survival", "confidence"))
def _fatigue(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    live = share(p, "survival", 0.95)
    if live >= 1:
        raise _bad("params.survival is a share below 1, such as 0.95.")
    z = float(norm.ppf(live))
    out: dict[str, Any] = {}
    if p.get("staircase") is not None:
        if p.get("points") is not None:
            raise _bad("Give points, for the sloping line, or staircase, for the limit.")
        raw = p["staircase"]
        if (
            not isinstance(raw, list)
            or len(raw) < 6
            or not all(isinstance(r, list) and len(r) == 2 and r[1] in ("fail", "run") for r in raw)
        ):
            raise _bad(
                'params.staircase: at least 6 rows [stress, "fail" or "run"] in the order of the tests.',
                '{"staircase": [[300e6, "run"], [310e6, "fail"]], "step": 10e6}',
            )
        level = np.array([need({"staircase": r[0]}, "staircase", "pressure") for r in raw])
        fail = np.array([r[1] == "fail" for r in raw])
        step = need(p, "step", "pressure")
        for i in range(1, len(level)):
            if abs(level[i] - level[i - 1] - (-step if fail[i - 1] else step)) > 1e-3 * step:
                raise _bad(
                    "A staircase goes down one step after a failure, and up one step after a piece that holds."
                )
        by_failures = fail.sum() <= (~fail).sum()  # the event that happened less often is counted
        rare = fail if by_failures else ~fail
        if not rare.any():
            raise _bad("All the pieces did the same: change the stress until both happen.")
        low = level[rare].min()
        i = np.round((level[rare] - low) / step)
        n, a, b = len(i), float(i.sum()), float((i**2).sum())
        mean = low + step * (a / n + (-0.5 if by_failures else 0.5))
        spread = (n * b - a * a) / n**2
        sigma = 1.62 * step * (spread + 0.029) if spread >= 0.3 else 0.53 * step
        out |= {"mean": mean, "deviation": sigma, "allowed": mean - z * sigma, "counted": n}
        said = [
            f"limit {fmt_sig(mean / 1e6, 4)} MPa for half of the pieces, deviation {fmt_sig(sigma / 1e6, 3)} MPa",
            f"{fmt_sig(out['allowed'] / 1e6, 4)} MPa for {live * 100:g} % of them",
        ]
        if spread < 0.3:
            ctx.warn(
                "The step is too large for the scatter: the deviation is only the "
                "least that the method gives. Repeat with a step half as large."
            )
        if len(level) < 15:
            ctx.warn("With fewer than 15 pieces the mean is fair and the deviation is a guess.")
        ctx.formula = (
            "Dixon and Mood: mean = S0 + d (A / N -+ 1/2); s = 1.62 d ((N B - A^2) / N^2 + 0.029)"
        )
        _set(ctx, out, {"mean deviation allowed": "Pa"})
    else:
        raw = p.get("points")
        if (
            not isinstance(raw, list)
            or len(raw) < 4
            or not all(isinstance(r, list) and len(r) == 2 for r in raw)
        ):
            raise _bad(
                "params.points: at least 4 rows [stress, cycles to failure].",
                '{"points": [[[400, "MPa"], 45000], [[300, "MPa"], 300000]]}',
            )
        x = np.log10([need({"points": r[0]}, "points", "pressure") for r in raw])
        y = np.log10([need({"points": r[1]}, "points", None) for r in raw])
        if np.ptp(x) == 0:
            raise _bad("All the pieces have the same stress: a line needs two levels or more.")
        n = len(x)
        # the life is what scatters: regression of log N on log S
        slope, cut = (float(v) for v in np.polyfit(x, y, 1))
        rest = y - slope * x - cut
        sd = math.sqrt(float((rest**2).sum()) / (n - 2))
        sure = share(p, "confidence", 0.9)
        out |= {
            "k": -slope,
            "log_C": cut,
            "scatter_log_N": sd,
            "r2": 1 - float((rest**2).sum() / ((y - y.mean()) ** 2).sum()),
        }
        want = number(p, "N", None, 2e6)
        mid = 10 ** ((math.log10(want) - cut) / slope)

        def lower(stress: float) -> float:
            """log N that the share of pieces passes, with the doubt of a small sample."""
            lg = math.log10(stress)
            far = 1 / n + (lg - x.mean()) ** 2 / float(((x - x.mean()) ** 2).sum())
            return slope * lg + cut - sd * (z + float(student.ppf(sure, n - 2)) * math.sqrt(far))

        a, b = mid / 20, mid
        for _ in range(200):
            c = math.sqrt(a * b)
            a, b = (c, b) if lower(c) > math.log10(want) else (a, c)
        out |= {"stress_mean": mid, "stress_allowed": math.sqrt(a * b), "N": want}
        said = [
            f"N = C / S^{fmt_sig(-slope, 4)}",
            f"at {want:.3g} cycles {fmt_sig(mid / 1e6, 4)} MPa for half of the pieces",
            f"{fmt_sig(out['stress_allowed'] / 1e6, 4)} MPa for {live * 100:g} % of them, sure at {sure * 100:g} %",
        ]
        if slope >= 0:
            raise _bad("The life grows with the stress: the points are mixed up, [stress, cycles].")
        if not 10 ** y.min() <= want <= 10 ** y.max():
            ctx.warn(
                "N is outside the tests: the line is drawn beyond them, and near the limit the curve bends."
            )
        ctx.formula = "log N = log C - k log S by least squares; lower line = mean - s (z + t (1/n + (x - mean)^2 / Sxx)^0.5)"
        _set(ctx, out, {"stress_mean stress_allowed": "Pa"})
    ctx.formatted = sentence(said)
    return out


@op(
    "encoder",
    (
        "pulses",
        "channels",
        "n_max",
        "f_max",
        "lead",
        "wheel_d",
        "gear_ratio",
        "resolution",
        "bits",
        "sample_time",
    ),
)
def _encoder(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    way = [k for k in ("lead", "wheel_d") if p.get(k) is not None]
    if len(way) > 1:
        raise _bad("Give lead, of a screw, or wheel_d, of a measuring wheel or pulley.")
    turn = (
        (need(p, "lead", "length") if way[0] == "lead" else math.pi * need(p, "wheel_d", "length"))
        if way
        else None
    )
    gear = number(
        p, "gear_ratio", None, 1.0
    )  # turns of the encoder for one turn of the screw or wheel
    edges = {"1": 1, "2": 4}[
        choice({"channels": str(p.get("channels", 2))}, "channels", ("1", "2"))
    ]
    out: dict[str, Any] = {}
    if p.get("bits") is not None:
        if p.get("pulses") is not None:
            raise _bad("Give pulses, of an incremental encoder, or bits, of an absolute one.")
        counts = 2 ** _count(p, "bits")
    elif p.get("pulses") is not None:
        counts = _count(p, "pulses") * edges
    else:
        want = (
            need(p, "resolution", "length") if turn else math.radians(need(p, "resolution", None))
        )
        counts = math.ceil((turn or 2 * math.pi) / gear / want - 1e-9)
        least = math.ceil(counts / edges)
        out["pulses_needed"] = next(
            (
                k
                for k in (
                    50,
                    100,
                    200,
                    250,
                    360,
                    400,
                    500,
                    512,
                    600,
                    720,
                    1000,
                    1024,
                    1250,
                    2000,
                    2048,
                    2500,
                    3600,
                    4096,
                    5000,
                )
                if k >= least
            ),
            least,
        )
        counts = out["pulses_needed"] * edges
    out |= {"counts": counts, "step_angle": 2 * math.pi / counts}
    said = [f"{counts} counts a turn", f"{fmt_sig(360 / counts, 4)} degrees each"]
    if turn:
        out["step"] = turn / gear / counts
        said.append(f"{fmt_sig(out['step'] * 1e6, 4)} um each")
    if p.get("n_max") is not None:
        w = need(p, "n_max", "angular_velocity") * gear
        rate = w / (2 * math.pi) * counts
        out |= {"count_rate": rate, "signal_frequency": rate / edges}
        said.append(f"{fmt_sig(rate / edges / 1e3, 4)} kHz on a wire at full speed")
        if p.get("f_max") is not None:
            out["ok"] = rate / edges <= need(p, "f_max", "frequency")
            said.append("the input follows" if out["ok"] else "the input LOSES pulses")
        if p.get("sample_time") is not None:
            out["counts_in_a_sample"] = rate * need(p, "sample_time", "time")
            out["speed_step_share"] = 1 / out["counts_in_a_sample"]
            said.append(f"speed known in steps of {fmt_sig(100 / out['counts_in_a_sample'], 3)} %")
    ctx.warn(
        "Steps are not accuracy: the disc, its centring and the coupling add their "
        "own error, often several steps. Long cables want differential signals."
    )
    ctx.formula = (
        "two channels give 4 counts for each pulse; step = lead / (gear counts); "
        "frequency = pulses x turns a second"
    )
    _set(ctx, out, {"step_angle": "rad", "step": "m", "count_rate signal_frequency": "Hz"})
    ctx.formatted = sentence(said)
    return out


@op(
    "flat_belt",
    (
        "P",
        "n1",
        "d1",
        "d2",
        "C",
        "mu",
        "service",
        "pull_per_width",
        "width",
        "thickness",
        "E_belt",
        "mass_per_area",
        "crossed",
    ),
)
def _flat(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d1, d2, c = (need(p, k, "length") for k in ("d1", "d2", "C"))
    if c <= (d1 + d2) / 2:
        raise _bad("params.C, between the axes, is larger than the sum of the two radii.")
    cross = choice(p, "crossed", ("yes", "no"), "no") == "yes"
    lean = math.asin((d2 + d1 if cross else abs(d2 - d1)) / (2 * c))
    wrap = math.pi + 2 * lean if cross else math.pi - 2 * lean
    length = 2 * c * math.cos(lean) + (
        (d1 + d2) / 2 * (math.pi + 2 * lean)
        if cross
        else math.pi * (d1 + d2) / 2 + lean * abs(d2 - d1)
    )
    v = need(p, "n1", "angular_velocity") * d1 / 2
    useful = need(p, "P", "power") * number(p, "service", None, 1.2) / v
    grow = math.exp(number(p, "mu", None, 0.3) * wrap)
    out: dict[str, Any] = {
        "length": length,
        "wrap_small_deg": math.degrees(wrap),
        "v": v,
        "pull": useful,
        "flexes_each_second": 2 * v / length,
    }
    wide = need(p, "width", "length") if p.get("width") is not None else None
    if p.get("pull_per_width") is not None:
        allowed = need(p, "pull_per_width", "line_load")
        out["width_needed"] = useful / allowed
        if wide is not None:
            out["ok"] = wide >= out["width_needed"]
        wide = wide or out["width_needed"]
    if wide is None:
        raise _bad(
            'params.pull_per_width, the useful pull of the belt for its width, is in the catalogue: [10, "N/mm"]. Or give width.'
        )
    fly = (
        need(p, "mass_per_area", None) * wide * v**2 if p.get("mass_per_area") is not None else 0.0
    )
    tight = useful * grow / (grow - 1) + fly
    slack = tight - useful
    still = (tight + slack) / 2
    out |= {
        "width": wide,
        "pull_tight": tight,
        "pull_slack": slack,
        "tension_still": still,
        "shaft_load": 2 * still * math.cos(0 if cross else lean),
        "crown": 0.01 * wide,
    }
    said = [
        f"{fmt_sig(useful, 4)} N useful, belt {_mm(wide, 4)} mm wide",
        f"length {_mm(length)} mm, wrap {fmt_sig(math.degrees(wrap), 4)} degrees, {fmt_sig(v, 4)} m/s",
        f"tension at rest {fmt_sig(still, 4)} N, load on a shaft {fmt_sig(out['shaft_load'], 4)} N",
    ]
    if p.get("E_belt") is not None:
        out["stretch_share"] = still / (
            need(p, "E_belt", "pressure") * need(p, "thickness", "length") * wide
        )
        said.append(f"stretch it by {fmt_sig(out['stretch_share'] * 100, 3)} %")
    if "ok" in out:
        said.append("wide enough" if out["ok"] else "too NARROW")
    if cross and c < 20 * wide:
        ctx.warn("A crossed belt rubs on itself: C at least 20 times the width.")
    ctx.warn(
        "Crown one pulley, the larger, about 1 % of the width, or the belt walks off. Above 30 m/s balance the pulleys."
    )
    ctx.formula = "T1 - T2 = P service / v; (T1 - Tc) / (T2 - Tc) = exp(mu wrap); width = pull / pull of a millimetre"
    _set(
        ctx,
        out,
        {
            "length width width_needed crown": "m",
            "v": "m/s",
            "pull pull_tight pull_slack tension_still shaft_load": "N",
            "flexes_each_second": "Hz",
        },
    )
    ctx.formatted = sentence(said)
    return out


@op("silent_chain", ("P", "n1", "z1", "z2", "pitch", "C", "service", "pull_per_width", "width"))
def _silent(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    z1, z2, pitch = _count(p, "z1", lo=12), _count(p, "z2", lo=12), need(p, "pitch", "length")
    w, c = need(p, "n1", "angular_velocity"), need(p, "C", "length") / pitch
    d1, d2 = pitch / math.sin(math.pi / z1), pitch / math.sin(math.pi / z2)
    if c * pitch <= (d1 + d2) / 2:
        raise _bad("params.C: the wheels touch.")
    links = 2 * c + (z1 + z2) / 2 + ((z2 - z1) / (2 * math.pi)) ** 2 / c
    whole = 2 * math.ceil(links / 2 - 1e-9)
    b = whole - (z1 + z2) / 2
    centre = pitch / 4 * (b + math.sqrt(b * b - 8 * ((z2 - z1) / (2 * math.pi)) ** 2))
    v = z1 * pitch * w / (2 * math.pi)
    pull = need(p, "P", "power") * number(p, "service", None, 1.2) / v
    out: dict[str, Any] = {
        "d1": d1,
        "d2": d2,
        "links": whole,
        "C": centre,
        "v": v,
        "pull": pull,
        "ripple": 1 - math.cos(math.pi / z1),
    }
    said = [
        f"wheels {_mm(d1, 5)} and {_mm(d2, 5)} mm",
        f"{whole} links, axes at {_mm(centre, 6)} mm",
        f"{fmt_sig(v, 4)} m/s, pull {fmt_sig(pull, 4)} N",
    ]
    if p.get("pull_per_width") is not None:
        out["width_needed"] = pull / need(p, "pull_per_width", "line_load")
        said.append(f"{_mm(out['width_needed'], 4)} mm wide")
        if p.get("width") is not None:
            out["ok"] = need(p, "width", "length") >= out["width_needed"]
            said.append("wide enough" if out["ok"] else "too NARROW")
    elif p.get("width") is not None:
        raise _bad("params.width is judged with pull_per_width, of the catalogue.")
    if z1 < 17:
        ctx.warn("Fewer than 17 teeth: noise and wear. 21 or more, odd, is the usual choice.")
    if v > 35:
        ctx.warn("Above 35 m/s ask the maker.")
    ctx.warn(
        "The pull that a millimetre of width carries falls with the speed and "
        "the teeth: read it in the catalogue. It wants an oil bath or a jet."
    )
    ctx.formula = (
        "d = pitch / sin(180 / z); links = 2 C/p + (z1 + z2) / 2 + ((z2 - z1) / 2 pi)^2 p / C, even; "
        "pull = P service / v"
    )
    _set(ctx, out, {"d1 d2 C width_needed": "m", "v": "m/s", "pull": "N"})
    ctx.formatted = sentence(said)
    return out


@op("cycloidal_teeth", ("m", "z_wheel", "z_pinion", "rolling_share", "pinion_thickness", "count"))
def _clock(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, z1, z2 = need(p, "m", "length"), _count(p, "z_wheel", lo=6), _count(p, "z_pinion", lo=6)
    n = _count(p, "count", 9, lo=4)
    big, small = m * z1 / 2, m * z2 / 2
    roll = small * share(
        p, "rolling_share", 0.5
    )  # radius of the circle that draws the faces; half of the pinion: straight radial flanks
    leaf = (
        _opt(p, "pinion_thickness", None, 1.25 if z2 <= 10 else 1.35) * m
    )  # the leaf is thinner than the tooth of the wheel
    wheel = math.pi / 2 * m
    play = math.pi * m - wheel - leaf
    if play < 0.05 * m:
        raise _bad(
            "params.pinion_thickness, in modules, leaves no room for the tooth of the wheel: at most 1.5."
        )

    def face(t: np.ndarray) -> np.ndarray:
        """Epicycloid on the pitch circle of the wheel: it leaves the circle at the angle 0."""
        k = (big + roll) / roll
        return np.column_stack(
            [
                (big + roll) * np.cos(t) - roll * np.cos(k * t),
                (big + roll) * np.sin(t) - roll * np.sin(k * t),
            ]
        )

    half = wheel / 2 / big  # half angle of the tooth on the pitch circle
    # the two faces meet where the curve has turned by half of the tooth
    grid = np.linspace(0, math.pi * roll / big, 4000)
    pts = face(grid)
    turned = np.arctan2(pts[:, 1], pts[:, 0])
    past = np.nonzero(turned >= half)[0]
    end = (
        float(np.interp(half, turned[: past[0] + 1], grid[: past[0] + 1]))
        if len(past)
        else float(grid[-1])
    )
    sharp = float(np.linalg.norm(face(np.array([end]))[0])) - big
    top = 0.95 * sharp  # the point is rounded off
    rise = np.linalg.norm(pts, axis=1) - big
    stop = float(np.interp(top, rise[: max(2, len(rise))], grid))
    flank = face(np.linspace(0, stop, n))
    # from the axis of the tooth: turn the curve so that the tooth is symmetric on x
    c, s = math.cos(-half), math.sin(-half)
    flank = flank @ np.array([[c, s], [-s, c]])
    out: dict[str, Any] = {
        "ratio": z1 / z2, "C": big + small, "wheel_d": 2 * big, "pinion_d": 2 * small, "wheel_outside": 2 * (big + top),
        "wheel_root": 2 * (big - 1.57 * m),
        "wheel_tooth": wheel, "pinion_leaf": leaf, "play": play,
        "pinion_outside": 2 * small + (1.34 if z2 <= 10 else 1.6) * m, "pinion_root": 2 * (small - top - 0.4 * m),
        "face": flank.tolist(),
    }  # fmt: skip
    out["pinion_root"] = max(out["pinion_root"], 0.0)
    said = [
        f"wheel {_mm(2 * big)} mm, {_mm(out['wheel_outside'])} outside, tooth {_mm(wheel, 4)} mm",
        f"pinion {_mm(2 * small)} mm, {_mm(out['pinion_outside'])} outside, leaf {_mm(leaf, 4)} mm",
        f"axes at {_mm(out['C'])} mm",
    ]
    if z2 < 10:
        ctx.warn(
            "With fewer than 10 leaves the tooth touches before the line of the axes: more friction. Better 10 or 12 leaves."
        )
    if roll != small / 2:
        ctx.warn("The flanks of the pinion are straight and radial only with rolling_share 0.5.")
    ctx.warn(
        "The ratio is exact only at the right distance of the axes, unlike the involute. "
        "The wheel always drives: clocks and cast gears, never loads and speed."
    )
    ctx.formula = "faces: epicycloid of a circle half as large as the pinion; flanks: radii; wheel tooth pi m / 2"
    _set(
        ctx,
        out,
        {
            "C wheel_d pinion_d wheel_outside wheel_root wheel_tooth pinion_leaf play pinion_outside pinion_root face": "m"
        },
    )
    ctx.formatted = sentence(said)
    return out
