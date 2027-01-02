"""eng_calc: strength that the first beams do not give (D209): curved beams, buckling of plates and shells, plastic hinges,
fatigue of welds, tilting pads, flexible pipes, sandwich panels, isolation of machines, chains of masses, riveted joints.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import scipy.sparse as sp
from scipy.integrate import quad
from scipy.linalg import eigh
from scipy.sparse.linalg import spsolve

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need
from .eng_design import number, op, sentence
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt

_G = 9.80665


def _say(ok: bool) -> str:
    return "good" if ok else "NOT enough"


@op(
    "curved_beam",
    (
        "shape",
        "r_inner",
        "h",
        "b",
        "b_outer",
        "d",
        "web",
        "flange_h",
        "M",
        "F",
        "arm",
        "strength",
        "safety",
    ),
)
def _curved(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "shape", ("rectangle", "circle", "trapezoid", "T"), "rectangle")
    ri = need(p, "r_inner", "length")
    if kind == "circle":
        h = need(p, "d", "length")

        def wide(r: float) -> float:
            return 2 * math.sqrt(max(0.0, (h / 2) ** 2 - (r - ri - h / 2) ** 2))

        cuts: list[float] = []
    else:
        h, b = need(p, "h", "length"), need(p, "b", "length")
        if kind == "T":
            thin, flange = need(p, "web", "length"), need(p, "flange_h", "length")
            if flange >= h or thin > b:
                raise _bad("params: flange_h, on the inner side, below h; web not wider than b.")
            cuts = [ri + flange]
        else:
            thin, flange, cuts = b, h, []
        far = _opt(p, "b_outer", "length", b) if kind == "trapezoid" else b

        def wide(r: float) -> float:
            if kind == "trapezoid":
                return b + (far - b) * (r - ri) / h
            return b if r <= ri + flange else thin

    ro = ri + h

    def total(f: Any) -> float:
        return float(quad(f, ri, ro, points=cuts or None, limit=200, epsabs=0, epsrel=1e-11)[0])

    area = total(wide)
    middle = total(lambda r: r * wide(r)) / area
    neutral = area / total(lambda r: wide(r) / r)
    off = middle - neutral
    force = need(p, "F", "force", positive=False) if p.get("F") is not None else 0.0
    moment = need(p, "M", "torque", positive=False) if p.get("M") is not None else 0.0
    if p.get("F") is not None:
        # a hook: the load acts at arm from the middle of the section, outwards, and opens the curve
        moment += force * _opt(p, "arm", "length", middle)
    if not force and not moment:
        raise _bad("Give M (it opens the curve when positive) or F with arm.")

    def stress(r: float) -> float:
        return force / area + moment * (neutral - r) / (area * off * r)

    inside, outside = stress(ri), stress(ro)
    inertia = total(lambda r: wide(r) * (r - middle) ** 2)
    straight = force / area + moment * (middle - ri) / inertia
    worst = max(abs(inside), abs(outside))
    out: dict[str, Any] = {
        "area": area,
        "r_centroid": middle,
        "r_neutral": neutral,
        "stress_inside": inside,
        "stress_outside": outside,
        "stress_straight": straight,
        "curve_factor": inside / straight if straight else None,
    }
    words = [
        f"{fmt_sig(inside / 1e6, 4)} MPa inside the curve, {fmt_sig(outside / 1e6, 4)} outside; a straight "
        f"beam would say {fmt_sig(straight / 1e6, 4)}"
    ]
    if p.get("strength") is not None:
        out["safety"] = need(p, "strength", "pressure") / worst
        out["ok"] = out["safety"] >= number(p, "safety", None, 2.0)
        words.append(f"safety {fmt_sig(out['safety'], 3)}: {_say(out['ok'])}")
    _set(
        ctx,
        out,
        {
            "area": "m2",
            "r_centroid r_neutral": "m",
            "stress_inside stress_outside stress_straight": "Pa",
        },
    )
    ctx.formula = (
        "rn = A/integral(dA/r); stress = F/A + M (rn - r)/(A e r), e = rc - rn (Winkler and Bach)"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "M positive opens the curve: tension inside. arm from the middle of the section to the line of the "
        "load; without it the load passes through the "
        "centre of the curve, as in a hook. b is the width on the inner side. Lifting hooks are bought with "
        "their mark, not made."
    )
    return out


@op(
    "plate_buckling",
    ("a", "b", "t", "E", "nu", "stress", "shear", "bending", "edges", "yield", "safety"),
)
def _plate(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    a, b, t = need(p, "a", "length"), need(p, "b", "length"), need(p, "t", "length")
    e, nu = need(p, "E", "pressure"), number(p, "nu", None, 0.3)
    edges = choice(p, "edges", ("supported", "one_free", "clamped"), "supported")
    base = math.pi**2 * e / (12 * (1 - nu * nu)) * (t / b) ** 2
    ratio = a / b
    if edges == "supported":
        k = min((m / ratio + ratio / m) ** 2 for m in range(1, max(2, math.ceil(ratio) + 2)))
    elif edges == "one_free":
        k = 0.425 + 1 / ratio**2
    else:
        k = 6.97 if ratio >= 0.7 else 6.97 * (0.7 / ratio) ** 2
    short = ratio >= 1
    k_shear = 5.34 + 4 / ratio**2 if short else 4 + 5.34 / ratio**2
    k_bend = 23.9 if ratio >= 2 / 3 else 15.87 + 1.87 / ratio**2 + 8.6 * ratio**2
    flat, sheared, bent = (_opt(p, key, "pressure", 0.0) for key in ("stress", "shear", "bending"))
    out: dict[str, Any] = {
        "k": k,
        "critical_stress": k * base,
        "critical_shear": k_shear * base,
        "critical_bending": k_bend * base,
    }
    words = [
        f"it buckles at {fmt_sig(k * base / 1e6, 4)} MPa pressed along a, {fmt_sig(k_shear * base / 1e6, 4)} "
        f"in shear, {fmt_sig(k_bend * base / 1e6, 4)} bent in its plane"
    ]
    fine = True
    if flat or sheared or bent:
        # x/a + ... = 1 at buckling: the factor that brings the loads there
        one, two, three = flat / (k * base), sheared / (k_shear * base), bent / (k_bend * base)
        low, high = 0.0, 1e9
        for _ in range(200):
            mid = (low + high) / 2
            low, high = (
                (mid, high) if one * mid + (three * mid) ** 2 + (two * mid) ** 2 < 1 else (low, mid)
            )
        out["safety"] = low
        fine = low >= number(p, "safety", None, 1.5)
        words.append(f"together the loads reach it at {fmt_sig(low, 3)} times: {_say(fine)}")
    if p.get("yield") is not None:
        limit = need(p, "yield", "pressure")
        slim = math.sqrt(limit / (k * base))
        share = 1.0 if slim <= 0.673 else (1 - 0.22 / slim) / slim
        if edges == "one_free":
            share = 1.0 if slim <= 0.748 else min(1.0, (slim - 0.188) / slim**2)
        out |= {
            "slenderness": slim,
            "effective_width": share * b,
            "ultimate_force": share * b * t * limit,
        }
        words.append(
            f"{fmt_sig(100 * share, 3)} % of the width still works at yield: "
            f"{fmt_sig(out['ultimate_force'] / 1e3, 4)} kN"
        )
    out["ok"] = fine
    _set(
        ctx,
        out,
        {
            "critical_stress critical_shear critical_bending": "Pa",
            "effective_width": "m",
            "ultimate_force": "N",
        },
    )
    ctx.formula = (
        "s = k pi^2 E/(12 (1 - nu^2)) (t/b)^2, k = (m b/a + a/(m b))^2; s/scr + (sb/scrb)^2 + (t/tcr)^2 = 1; "
        "effective width by Winter"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "b is the side pressed on, a the length along the force. Flat plate: a real one bends before. edges "
        "one_free: an outstanding flange. After buckling "
        "the edges still carry (effective width), but the plate waves: no good where the shape matters."
    )
    return out


@op(
    "cylinder_buckling",
    ("D", "t", "length", "E", "nu", "F", "M", "p_external", "T", "yield", "safety", "knockdown"),
)
def _shell(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, t, long = need(p, "D", "length"), need(p, "t", "length"), need(p, "length", "length")
    e, nu = need(p, "E", "pressure"), number(p, "nu", None, 0.3)
    r = d / 2
    if r / t < 10:
        raise _bad("The wall is thick (radius below 10 t): it yields before it buckles.")
    ideal = e * t / (r * math.sqrt(3 * (1 - nu * nu)))
    less = number(p, "knockdown", None, 1 - 0.901 * (1 - math.exp(-math.sqrt(r / t) / 16)))
    bend = 1 - 0.731 * (1 - math.exp(-math.sqrt(r / t) / 16))
    # outside pressure: rings far apart or near
    far = 2 * e / (1 - nu * nu) * (t / d) ** 3
    apart = max(
        long / d - 0.45 * math.sqrt(t / d), 0.05
    )  # a ring shorter than this is held by its ends
    near = 2.42 * e * (t / d) ** 2.5 / ((1 - nu * nu) ** 0.75 * apart)
    press = max(far, near)
    z = long**2 / (r * t) * math.sqrt(1 - nu * nu)
    factor = (
        0.67 * 0.85 * z**0.75 if z > 50 else 5.35
    )  # NASA SP-8007, and a flat strip for very short ones
    twist = factor * math.pi**2 * e / (12 * (1 - nu * nu)) * (t / long) ** 2
    out: dict[str, Any] = {
        "ideal_stress": ideal,
        "axial_stress": less * ideal,
        "bending_stress": bend * ideal,
        "critical_force": less * ideal * math.pi * d * t,
        "critical_moment": bend * ideal * math.pi * r * r * t,
        "critical_pressure": press,
        "critical_torque": twist * 2 * math.pi * r * r * t,
    }
    words = [
        f"it buckles at {fmt_sig(out['critical_force'] / 1e3, 4)} kN pressed, "
        f"{fmt_sig(out['critical_moment'] / 1e3, 4)} kN m bent, "
        f"{fmt_sig(press / 1e5, 4)} bar outside, {fmt_sig(out['critical_torque'] / 1e3, 4)} kN m twisted"
    ]
    fine = True
    loads = {
        "F": "critical_force",
        "M": "critical_moment",
        "p_external": "critical_pressure",
        "T": "critical_torque",
    }
    kinds = {"F": "force", "M": "torque", "p_external": "pressure", "T": "torque"}
    used = {k: _opt(p, k, kinds[k], 0.0) / out[v] for k, v in loads.items()}
    if any(used.values()):
        total = used["F"] + used["M"] + used["p_external"] + used["T"] ** 2
        out["use"] = total
        fine = total * number(p, "safety", None, 2.0) <= 1
        words.append(f"these loads use {fmt_sig(100 * total, 3)} %: {_say(fine)}")
    if p.get("yield") is not None and less * ideal > 0.5 * need(p, "yield", "pressure"):
        words.append("the stress is near yield: it fails before, less than these values")
        out["yield_rules"] = True
    out["ok"] = fine
    _set(
        ctx,
        out,
        {
            "ideal_stress axial_stress bending_stress": "Pa",
            "critical_force": "N",
            "critical_moment critical_torque": "N m",
            "critical_pressure": "Pa",
        },
    )
    ctx.formula = (
        "s = E t/(r sqrt(3 (1 - nu^2))) times 1 - 0.901 (1 - e^(-sqrt(r/t)/16)); "
        "outside pressure by Windenburg and Trilling, or 2 E (t/D)^3/(1 - nu^2)"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Thin cylinders buckle far below the theory because they are never round: the knockdown is the lower "
        "edge of many tests (NASA SP-8007). A dent, a "
        "weld or a soft support costs more. Out of round by 1 % halves the outside pressure: safety 3 there, "
        "as the codes of vessels."
    )
    return out


@op(
    "plastic_beam",
    (
        "shape",
        "b",
        "h",
        "web",
        "flange",
        "d",
        "d_inner",
        "yield",
        "length",
        "support",
        "load",
        "F",
        "q",
        "a",
        "safety",
    ),
)
def _plastic(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "shape", ("rectangle", "I", "circle", "tube"), "rectangle")
    if kind in ("rectangle", "I"):
        b, h = need(p, "b", "length"), need(p, "h", "length")
        if kind == "rectangle":
            z, w = b * h * h / 4, b * h * h / 6
        else:
            web, flange = need(p, "web", "length"), need(p, "flange", "length")
            if 2 * flange >= h or web > b:
                raise _bad("params: twice the flange below h, web not wider than b.")
            inner = h - 2 * flange
            z = b * flange * (h - flange) + web * inner * inner / 4
            w = (b * h**3 - (b - web) * inner**3) / (6 * h)
    else:
        d = need(p, "d", "length")
        hole = need(p, "d_inner", "length") if kind == "tube" else 0.0
        if hole >= d:
            raise _bad("params.d_inner is below d.")
        z, w = (d**3 - hole**3) / 6, math.pi * (d**4 - hole**4) / (32 * d)
    limit = need(p, "yield", "pressure")
    mp = z * limit
    out: dict[str, Any] = {
        "plastic_modulus": z,
        "elastic_modulus": w,
        "shape_factor": z / w,
        "plastic_moment": mp,
        "yield_moment": w * limit,
    }
    words = [
        f"the section yields at {fmt_sig(w * limit, 4)} N m and becomes a hinge at {fmt_sig(mp, 4)} N m"
    ]
    if p.get("length") is not None:
        long = need(p, "length", "length")
        held = choice(p, "support", ("simple", "propped", "fixed", "cantilever"), "simple")
        spread = choice(p, "load", ("point", "distributed"), "point") == "distributed"
        if spread:
            if held == "propped":
                x = (math.sqrt(2) - 1) * long
                load = (
                    2 * mp * (long + x) / (long * x * (long - x))
                )  # hinge where the load needed is least
            else:
                load = {"simple": 8, "fixed": 16, "cantilever": 2}[held] * mp / long**2
            out["collapse_load"] = load
            given = need(p, "q", "line_load") if p.get("q") is not None else None
            words.append(f"it collapses at {fmt_sig(load, 4)} N/m")
        else:
            a = _opt(p, "a", "length", long if held == "cantilever" else long / 2)
            if not 0 < a <= long or (a == long and held != "cantilever"):
                raise _bad(
                    "params.a: place of the load from the left end (fixed for propped), inside the beam."
                )
            c = long - a
            load = {
                "simple": mp * long / (a * c) if c else math.inf,
                "fixed": 2 * mp * long / (a * c) if c else math.inf,
                "propped": mp * (long + c) / (a * c) if c else math.inf,
                "cantilever": mp / a,
            }[held]
            out["collapse_load"] = load
            given = need(p, "F", "force") if p.get("F") is not None else None
            words.append(f"it collapses at {fmt_sig(load, 4)} N")
        if given is not None:
            out["safety"] = load / given
            out["ok"] = out["safety"] >= number(p, "safety", None, 1.5)
            words.append(f"safety {fmt_sig(out['safety'], 3)}: {_say(out['ok'])}")
    _set(
        ctx,
        out,
        {
            "plastic_modulus elastic_modulus": "m3",
            "plastic_moment yield_moment": "N m",
            "collapse_load": "N/m" if p.get("load") == "distributed" else "N",
        },
    )
    ctx.formula = (
        "Mp = Z fy, Z first moment of the two halves; "
        "collapse when hinges make a mechanism: work of the load = Mp times the turns"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "For ductile steel with compact sections held against sideways buckling, loads that do not repeat. "
        "No good for cast iron, for fatigue or where the "
        "shape must stay. Shear lowers Mp when it is above half of the plastic shear."
    )
    return out


@op(
    "weld_fatigue",
    (
        "FAT",
        "stress_range",
        "cycles",
        "spectrum",
        "safety",
        "thickness",
        "t_ref",
        "thickness_exponent",
        "shear",
    ),
)
def _weld(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    fat = need(p, "FAT", "pressure")
    if fat < 1e6:
        raise _bad(
            'params.FAT: class of the detail, a stress range at 2 million cycles, for example [71, "MPa"].'
        )
    gamma = number(p, "safety", None, 1.35)
    thick = _opt(p, "thickness", "length", 0.0)
    size = (
        min(
            1.0,
            (_opt(p, "t_ref", "length", 25e-3) / thick)
            ** number(p, "thickness_exponent", None, 0.2),
        )
        if thick
        else 1.0
    )
    sheared = choice(p, "shear", ("yes", "no"), "no") == "yes"
    c = fat * size / gamma
    d = c if sheared else c * (2 / 5) ** (1 / 3)  # at 5 million
    cut = (c * (2 / 100) ** (1 / 5)) if sheared else d * (5 / 100) ** (1 / 5)  # at 100 million

    def life(s: float) -> float:
        if s <= cut:
            return math.inf
        if sheared:
            return 2e6 * (c / s) ** 5
        return 2e6 * (c / s) ** 3 if s >= d else 5e6 * (d / s) ** 5

    out: dict[str, Any] = {"design_class": c, "constant_limit": d, "cut_off": cut}
    rows = []
    if p.get("spectrum") is not None:
        raw = p["spectrum"]
        if (
            not isinstance(raw, list)
            or not 1 <= len(raw) <= 500
            or not all(isinstance(x, list) and len(x) == 2 for x in raw)
        ):
            raise _bad(
                "params.spectrum: [[stress range, cycles], ...].",
                '{"spectrum": [[[80, "MPa"], 200000], [[40, "MPa"], 5000000]]}',
            )
        for s, n in raw:
            rows.append(
                (
                    need({"spectrum": s}, "spectrum", "pressure"),
                    number({"spectrum": n}, "spectrum", None, 1.0),
                )
            )
    elif p.get("stress_range") is not None:
        rows = [(need(p, "stress_range", "pressure"), number(p, "cycles", None, 2e6))]
    words = [f"class {fmt_sig(fat / 1e6, 4)}, {fmt_sig(c / 1e6, 4)} MPa with its safety"]
    if rows:
        # one range that never passes the constant limit does no harm
        if len(rows) == 1 and rows[0][0] <= d and not sheared:
            damage, lasts = 0.0, math.inf
        else:
            damage = sum(n / life(s) for s, n in rows)
            lasts = sum(n for _, n in rows) / damage if damage else math.inf
        out |= {
            "damage": damage,
            "life_cycles": lasts if math.isfinite(lasts) else None,
            "for_ever": not math.isfinite(lasts),
            "ok": damage <= 1,
        }
        words.append(
            (f"lasts {fmt_sig(lasts, 3)} cycles" if math.isfinite(lasts) else "lasts for ever")
            + f", damage {fmt_sig(damage, 3)}: {_say(damage <= 1)}"
        )
    if p.get("cycles") is not None and p.get("stress_range") is None:
        n = number(p, "cycles", None, 2e6)
        slow = c * (2e6 / n) ** (1 / 3) if n <= 5e6 else d
        allowed = max(cut, c * (2e6 / n) ** 0.2) if sheared else slow
        out["range_allowed"] = allowed
        words.append(f"{fmt_sig(allowed / 1e6, 4)} MPa of range allowed for {fmt_sig(n, 3)} cycles")
    _set(ctx, out, {"design_class constant_limit cut_off range_allowed": "Pa"})
    ctx.formula = "N = 2e6 (class/range)^3 down to 5e6 cycles, then ^5 down to 1e8; shear ^5; damage = sum n/N <= 1"
    ctx.formatted = sentence(words)
    ctx.warn(
        "range = largest less smallest nominal stress; steel grade and mean stress do not matter for a weld. "
        "Usual classes: plate 160, butt weld ground 112, "
        "as welded 90 to 80, one side 36 to 71, fillet on an attachment 80 to 56, load carrying fillet at "
        "its root 36. The detail is in EN 1993-1-9 or IIW."
    )
    return out


@op(
    "tilting_pad", ("load", "pads", "length", "width", "speed", "mu", "pivot", "h_min", "roughness")
)
def _pad(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    long, wide = need(p, "length", "length"), need(p, "width", "length")
    u, mu = need(p, "speed", "velocity"), need(p, "mu", "dynamic_viscosity")
    pads = _count(p, "pads", 100) if p.get("pads") is not None else 1

    def film(k: float) -> tuple[float, float, float, float]:
        """Load, place of its centre, friction and side flow without dimensions, gap 1 + k at the entry and 1 at the exit."""
        nx, ny = 60, 30
        dx, dy = 1 / nx, 1 / ny
        h = 1 + k * (1 - np.arange(nx + 1) * dx)
        half = (1 + k * (1 - (np.arange(nx) + 0.5) * dx)) ** 3
        ax, ay = 1 / dx**2, (long / wide) ** 2 / dy**2
        row: list[int] = []
        col: list[int] = []
        val: list[float] = []
        right = np.zeros((nx - 1) * (ny - 1))
        for i in range(1, nx):
            for j in range(1, ny):
                here = (i - 1) * (ny - 1) + j - 1
                row.append(here)
                col.append(here)
                val.append(-(half[i - 1] + half[i]) * ax - 2 * h[i] ** 3 * ay)
                for ok, there, v in (
                    (i > 1, here - ny + 1, half[i - 1] * ax),
                    (i < nx - 1, here + ny - 1, half[i] * ax),
                    (j > 1, here - 1, h[i] ** 3 * ay),
                    (j < ny - 1, here + 1, h[i] ** 3 * ay),
                ):
                    if ok:
                        row.append(here)
                        col.append(there)
                        val.append(v)
                right[here] = -6 * k
        found = spsolve(sp.csr_matrix((val, (row, col))), right).reshape(nx - 1, ny - 1)
        x = np.arange(1, nx) * dx
        lift = float(found.sum() * dx * dy)
        at = float((found.sum(axis=1) * x).sum() * dx * dy / lift)
        drag = math.log(1 + k) / k + k / 2 * lift  # shear of the moving face: speed and pressure
        flow_in = float((1 + k) / 2)
        return lift, at, drag, flow_in

    goal = number(p, "pivot", None, 0.6)
    if not 0.51 <= goal <= 0.7:
        raise _bad(
            "params.pivot: place of the pivot from the entry edge, over the length: 0.55 to 0.65, in the middle "
            "it does not float."
        )
    low, high = 0.05, 8.0
    for _ in range(18):
        mid = (low + high) / 2
        low, high = (mid, high) if film(mid)[1] < goal else (low, mid)
    k = (low + high) / 2
    lift, _, drag, entry = film(k)
    each = need(p, "load", "force") / pads
    gap = math.sqrt(mu * u * long**2 * wide * lift / each)
    least = (
        need(p, "h_min", "length")
        if p.get("h_min") is not None
        else 4 * _opt(p, "roughness", "length", 2e-6)
    )
    friction = mu * u * long * wide / gap * drag * pads
    flow = u * gap * entry * wide * pads
    out: dict[str, Any] = {
        "gap": gap,
        "gap_entry": gap * (1 + k),
        "tilt_deg": math.degrees(k * gap / long),
        "mean_pressure": each / (long * wide),
        "friction_force": friction,
        "friction_coefficient": friction / (each * pads),
        "power": friction * u,
        "oil_flow": flow,
        "oil_warming": friction * u / (flow * 1.7e6),
        "load_max": pads * mu * u * long**2 * wide * lift / least**2,
        "ok": gap >= least,
    }
    words = [
        f"oil film of {fmt_sig(gap * 1e6, 3)} um at the exit and {fmt_sig(gap * (1 + k) * 1e6, 3)} at the "
        f"entry, {fmt_sig(out['mean_pressure'] / 1e6, 3)} MPa: {_say(out['ok'])}",
        f"friction {fmt_sig(out['friction_coefficient'], 2)}, {fmt_sig(out['power'], 4)} W, "
        f"{fmt_sig(flow * 6e4, 3)} l/min of oil that warms by {fmt_sig(out['oil_warming'], 3)} K",
    ]
    _set(
        ctx,
        out,
        {
            "gap gap_entry": "m",
            "tilt_deg": "deg",
            "mean_pressure": "Pa",
            "friction_force load_max": "N",
            "power": "W",
            "oil_flow": "m3/s",
            "oil_warming": "K",
        },
    )
    ctx.formula = (
        "Reynolds: d(h^3 dp/dx)/dx + h^3 d2p/dy2 = 6 mu U dh/dx solved on a grid for the tilt that puts the load on "
        "the pivot"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "mu at the temperature of the film (repeat with the oil that oil_warming gives), flat pads, speed at "
        "the mean diameter. Usual 1 to 4 MPa, pivot at 0.6, "
        "six to twelve pads that fill 80 % of the ring, white metal. With the pivot in the middle it turns "
        "both ways and carries less."
    )
    return out


@op(
    "pipe_flexibility",
    ("D", "t", "E", "alpha", "dT", "shape", "length", "leg", "stress_allowed"),
)
def _pipe(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, t, e = need(p, "D", "length"), need(p, "t", "length"), need(p, "E", "pressure")
    move = need(p, "alpha", "thermal_expansion") * need(p, "dT", None) * need(p, "length", "length")
    shape = choice(p, "shape", ("L", "Z", "U"), "L")
    allowed = _opt(p, "stress_allowed", "pressure", 150e6)
    inertia = math.pi / 64 * (d**4 - (d - 2 * t) ** 4)
    # each leg bends as a beam held at both ends that only shift
    part = {"L": 1.0, "Z": 1.0, "U": 0.5}[shape]
    need_leg = math.sqrt(3 * e * d * part * move / allowed)
    leg = need(p, "leg", "length") if p.get("leg") is not None else need_leg
    stress = 3 * e * d * part * move / leg**2
    push = 12 * e * inertia * part * move / leg**3
    blocked = e * need(p, "alpha", "thermal_expansion") * need(p, "dT", None)
    out: dict[str, Any] = {
        "expansion": move,
        "leg_needed": need_leg,
        "stress": stress,
        "anchor_force": push,
        "anchor_moment": push * leg / 2,
        "stress_if_blocked": blocked,
        "force_if_blocked": blocked * math.pi / 4 * (d * d - (d - 2 * t) ** 2),
        "ok": stress <= allowed * (1 + 1e-9),
    }
    words = [
        f"the pipe grows {fmt_sig(move * 1e3, 4)} mm; held still it would push with "
        f"{fmt_sig(out['force_if_blocked'] / 1e3, 4)} kN",
        f"{shape} shape with legs of {fmt_sig(leg, 4)} m: {fmt_sig(stress / 1e6, 4)} MPa, {fmt_sig(push, 4)} "
        f"N on the anchors: {_say(out['ok'])}"
        + ("" if p.get("leg") is not None else " (the least length)"),
    ]
    _set(
        ctx,
        out,
        {
            "expansion leg_needed": "m",
            "stress stress_if_blocked": "Pa",
            "anchor_force force_if_blocked": "N",
            "anchor_moment": "N m",
        },
    )
    ctx.formula = (
        "grow = alpha dT L; leg of a guided beam: stress = 3 E D x/l^2, force = 12 E I x/l^3, x the whole growth for "
        "L and Z, half for each leg of a U"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "length is the straight run between the anchor and the bend, or between two anchors for a U in the "
        "middle. Guides let the legs move. Elbows are softer, "
        "but their stress is higher: EN 13480 or ASME B31 for real plants. Cold pull of half of the growth "
        "halves the force."
    )
    return out


@op(
    "sandwich_panel",
    (
        "span",
        "width",
        "face_t",
        "core_t",
        "E_face",
        "E_core",
        "G_core",
        "load",
        "F",
        "q",
        "face_strength",
        "core_shear_strength",
        "support",
        "safety",
    ),
)
def _sandwich(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    long, wide = need(p, "span", "length"), need(p, "width", "length")
    f, c = need(p, "face_t", "length"), need(p, "core_t", "length")
    ef, ec, gc = (
        need(p, "E_face", "pressure"),
        need(p, "E_core", "pressure"),
        need(p, "G_core", "pressure"),
    )
    d = c + f
    bend = ef * wide * f * d * d / 2 + ef * wide * f**3 / 6 + ec * wide * c**3 / 12
    shear = gc * wide * d * d / c
    spread = choice(p, "load", ("point", "distributed"), "point") == "distributed"
    fixed = choice(p, "support", ("simple", "fixed"), "simple") == "fixed"
    total = need(p, "q", "pressure") * long * wide if spread else need(p, "F", "force")
    if spread:
        k1, k2, km = (1 / 384, 1 / 8, 1 / 12) if fixed else (5 / 384, 1 / 8, 1 / 8)
    else:
        k1, k2, km = (1 / 192, 1 / 4, 1 / 8) if fixed else (1 / 48, 1 / 4, 1 / 4)
    by_bend, by_shear = k1 * total * long**3 / bend, k2 * total * long / shear
    face = km * total * long / (wide * f * d)
    core = total / 2 / (wide * d)
    wrinkle = 0.5 * (ef * ec * gc) ** (1 / 3)
    solid = (12 * (bend / ef) / wide) ** (1 / 3)
    out: dict[str, Any] = {
        "deflection": by_bend + by_shear,
        "deflection_bending": by_bend,
        "deflection_shear": by_shear,
        "face_stress": face,
        "core_shear": core,
        "wrinkling_stress": wrinkle,
        "bending_stiffness": bend,
        "solid_plate_t": solid,
    }
    safe = number(p, "safety", None, 2.0)
    fine = face * safe <= wrinkle
    words = [
        f"sags {fmt_sig((by_bend + by_shear) * 1e3, 4)} mm, "
        f"{fmt_sig(100 * by_shear / (by_bend + by_shear), 3)} % from the shear of the core",
        f"faces {fmt_sig(face / 1e6, 4)} MPa, core {fmt_sig(core / 1e6, 3)} MPa of shear; the faces wrinkle "
        f"at {fmt_sig(wrinkle / 1e6, 4)} MPa",
        f"as stiff as a full plate of the face material {fmt_sig(solid * 1e3, 3)} mm thick",
    ]
    if p.get("face_strength") is not None:
        fine &= face * safe <= need(p, "face_strength", "pressure")
    if p.get("core_shear_strength") is not None:
        fine &= core * safe <= need(p, "core_shear_strength", "pressure")
    out["ok"] = fine
    words.append(_say(fine))
    _set(
        ctx,
        out,
        {
            "deflection deflection_bending deflection_shear solid_plate_t": "m",
            "face_stress core_shear wrinkling_stress": "Pa",
            "bending_stiffness": "N m2",
        },
    )
    ctx.formula = (
        "D = Ef b f d^2/2 + faces and core; S = G b d^2/c; sag = k1 W L^3/D + k2 W L/S; face = M/(b f d); "
        "wrinkling 0.5 (Ef Ec Gc)^(1/3)"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "A beam strip with two equal thin faces. Loads in a point crush the core: plates under screws and "
        "supports, filled inserts. Heat on one side bends it. "
        "The glue must be as strong as the core. Foam creeps: for loads that stay take half of G_core or less."
    )
    return out


# ------------------------------------------------------------------ vibration


@op(
    "machine_isolation",
    (
        "mass",
        "n",
        "isolation",
        "stiffness",
        "mounts",
        "damping",
        "unbalance",
        "block_mass",
        "force",
    ),
)
def _isolate(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mass = need(p, "mass", "mass") + _opt(p, "block_mass", "mass", 0.0)
    w = need(p, "n", "angular_velocity")
    zeta = number(p, "damping", None, 0.05)
    count = _count(p, "mounts", 100) if p.get("mounts") is not None else 4

    def passes(r: float) -> float:
        return math.sqrt((1 + (2 * zeta * r) ** 2) / ((1 - r * r) ** 2 + (2 * zeta * r) ** 2))

    if p.get("stiffness") is not None:
        k = need(p, "stiffness", "stiffness") * count
    else:
        goal = 1 - number(p, "isolation", None, 0.9)
        if not 0 < goal < 1:
            raise _bad("params.isolation: share of the force that must not pass, 0.8 to 0.98.")
        low, high = math.sqrt(2), 1e4
        if passes(high) > goal:
            raise _bad("With so much damping it cannot isolate that well.")
        for _ in range(200):
            mid = math.sqrt(low * high)
            low, high = (mid, high) if passes(mid) > goal else (low, mid)
        k = mass * (w / high) ** 2
    own = math.sqrt(k / mass)
    r = w / own
    through = passes(r)
    force = (
        need(p, "unbalance", "unbalance") * w * w
        if p.get("unbalance") is not None
        else _opt(p, "force", "force", 0.0)
    )
    out: dict[str, Any] = {
        "natural_frequency": own / (2 * math.pi),
        "frequency_ratio": r,
        "transmissibility": through,
        "isolation": 1 - through,
        "stiffness_each": k / count,
        "load_each": mass * _G / count,
        "static_deflection": mass * _G / k,
        "ok": r > math.sqrt(2),
    }
    words = [
        f"{count} mounts of {fmt_sig(k / count / 1e3, 4)} N/mm with {fmt_sig(mass * _G / count, 4)} N each: "
        f"they sink {fmt_sig(mass * _G / k * 1e3, 3)} mm",
        f"own frequency {fmt_sig(own / 2 / math.pi, 3)} Hz against {fmt_sig(w / 2 / math.pi, 3)}: "
        f"{fmt_sig(100 * through, 3)} % of the force passes"
        + ("" if r > math.sqrt(2) else ", WORSE than bolting it down"),
    ]
    if force:
        swing = force / k / math.sqrt((1 - r * r) ** 2 + (2 * zeta * r) ** 2)
        out |= {
            "force": force,
            "force_passed": force * through,
            "amplitude": swing,
            "amplitude_start": force / k / (2 * zeta) / r**2
            if p.get("unbalance") is not None
            else force / k / (2 * zeta),
        }
        words.append(
            f"it swings {fmt_sig(swing * 1e3, 3)} mm, {fmt_sig(out['amplitude_start'] * 1e3, 3)} mm when it "
            "starts through its own frequency"
        )
    _set(
        ctx,
        out,
        {
            "natural_frequency": "Hz",
            "stiffness_each": "N/m",
            "load_each force force_passed": "N",
            "static_deflection amplitude amplitude_start": "m",
        },
    )
    ctx.formula = "passed = sqrt((1 + (2 z r)^2)/((1 - r^2)^2 + (2 z r)^2)), r = w/wn; it isolates only above r = 1.41"
    ctx.formatted = sentence(words)
    ctx.warn(
        "Up and down only, load shared evenly: put the mounts around the centre of mass, or it rocks. A "
        "heavy block under the machine lowers the swing and not "
        "the force passed. The floor must be ten times stiffer. amplitude_start if it stays at resonance: a "
        "quick start gives less. Flexible pipes and cables."
    )
    return out


@op("mass_chain", ("masses", "springs", "dampers", "forces", "frequency"))
def _chain(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = '{"masses": [10, 5], "springs": [[10000,"N/m"], [5000,"N/m"]], "forces": [0, 10], "frequency": 3}'
    raw = p.get("masses")
    if not isinstance(raw, list) or not 1 <= len(raw) <= 40:
        raise _bad("params.masses: 1 to 40 masses in a line.", example)
    m = [need({"masses": x}, "masses", "mass") for x in raw]
    n = len(m)
    links = p.get("springs")
    if not isinstance(links, list) or len(links) not in (n - 1, n, n + 1) or not links:
        raise _bad(
            f"params.springs: {n} (from the ground to the first, then between them), {n + 1} with the last to the "
            f"ground, or {n - 1} if it floats.",
            example,
        )
    k = [need({"springs": x}, "springs", "stiffness") for x in links]
    k = [0.0, *k] if len(k) == n - 1 else k

    def joined(values: list[float]) -> np.ndarray:
        out = np.zeros((n, n))
        for i, v in enumerate(values):  # link i joins mass i - 1 (the ground for 0) and mass i
            if i < n:
                out[i, i] += v
            if i > 0:
                out[i - 1, i - 1] += v
            if 0 < i < n:
                out[i, i - 1] -= v
                out[i - 1, i] -= v
        return out

    stiff = joined(k)
    squares, shapes = eigh(stiff, np.diag(m))
    own = np.sqrt(np.maximum(squares, 0.0)) / (2 * math.pi)
    shapes = shapes / np.max(np.abs(shapes), axis=0)
    out: dict[str, Any] = {
        "frequencies": [float(x) for x in own],
        "shapes": [[float(x) for x in shapes[:, i]] for i in range(min(n, 6))],
    }
    words = [f"own frequencies {', '.join(fmt_sig(float(x), 4) for x in own[:6])} Hz"]
    if p.get("frequency") is not None:
        w = 2 * math.pi * need(p, "frequency", "frequency")
        push = p.get("forces")
        if not isinstance(push, list) or len(push) != n:
            raise _bad("params.forces: one for each mass, 0 where there is none.", example)
        f = np.array(
            [
                0.0 if x == 0 else need({"forces": x}, "forces", "force", positive=False)
                for x in push
            ]
        )
        damp = np.zeros((n, n))
        if p.get("dampers") is not None:
            given = p["dampers"]
            if not isinstance(given, list) or len(given) != len(links):
                raise _bad("params.dampers, N s/m: one for each spring.", example)
            c = [number({"dampers": x}, "dampers", None, 0.0) if x else 0.0 for x in given]
            damp = joined([0.0, *c] if len(c) == n - 1 else c)
        whole = stiff - w * w * np.diag(m) + 1j * w * damp
        if np.linalg.cond(whole) > 1e12:
            raise _bad(
                "This frequency is exactly one of its own: without dampers it grows without end."
            )
        answer = np.linalg.solve(whole, f)
        out |= {
            "amplitudes": [float(abs(x)) for x in answer],
            "phases_deg": [float(np.degrees(np.angle(x))) for x in answer],
        }
        if k[0]:
            out["force_ground"] = float(
                abs((k[0] + 1j * w * (damp[0, 0] + (damp[0, 1] if n > 1 else 0.0))) * answer[0])
            )
        words.append(
            f"at {fmt_sig(w / 2 / math.pi, 4)} Hz they swing "
            f"{', '.join(fmt_sig(float(abs(x)) * 1e3, 3) for x in answer[:6])} mm"
        )
    _set(
        ctx, out, {"frequencies": "Hz", "amplitudes": "m", "phases_deg": "deg", "force_ground": "N"}
    )
    ctx.formula = "det(K - w^2 M) = 0; (K - w^2 M + i w C) x = F"
    ctx.formatted = sentence(words)
    ctx.warn(
        "Masses in one line, springs without mass; for turning parts the same with moments of inertia: "
        "torsional_vibration. shapes: largest movement 1. A second "
        "small mass tuned on the frequency that disturbs takes the swing on itself: resonant_absorber."
    )
    return out


@op(
    "riveted_joint",
    (
        "F",
        "d",
        "rows",
        "per_row",
        "pitch",
        "edge",
        "t",
        "cover_t",
        "shear_planes",
        "rivet_shear",
        "plate_strength",
        "bearing_strength",
        "hole",
        "safety",
    ),
)
def _rivets(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, t = need(p, "d", "length"), need(p, "t", "length")
    rows, each = _count(p, "rows", 20), _count(p, "per_row", 200)
    pitch, hole = need(p, "pitch", "length"), _opt(p, "hole", "length", 1.02 * d)
    if pitch <= hole:
        raise _bad("params.pitch is larger than the hole.")
    edge = _opt(p, "edge", "length", 2 * d)
    planes = _count(p, "shear_planes", 2) if p.get("shear_planes") is not None else 1
    plate = need(p, "plate_strength", "pressure")
    press, cut = (
        _opt(p, "bearing_strength", "pressure", 2 * plate),
        need(p, "rivet_shear", "pressure"),
    )
    other = _opt(p, "cover_t", "length", t)
    least = min(t, other * planes)
    count = rows * each
    modes = {
        "rivets cut": count * planes * math.pi / 4 * d * d * cut,
        "holes pressed": count * d * least * press,
        "plate torn between holes": each * (pitch - hole) * least * plate,
        "plate torn to the edge": count * 2 * (edge - hole / 2) * least * 0.6 * plate
        if rows == 1
        else math.inf,
    }
    weak = min(modes, key=lambda k: modes[k])
    whole = each * pitch * t * plate
    out: dict[str, Any] = {
        "strength": modes[weak],
        "weakest": weak,
        "modes": {k: v for k, v in modes.items() if math.isfinite(v)},
        "efficiency": modes[weak] / whole,
    }
    words = [
        f"{count} rivets of {fmt_sig(d * 1e3, 3)} mm hold {fmt_sig(modes[weak] / 1e3, 4)} kN, first {weak}; "
        f"{fmt_sig(100 * out['efficiency'], 3)} % of the whole plate"
    ]
    if p.get("F") is not None:
        force = need(p, "F", "force")
        out |= {"safety": modes[weak] / force, "load_each": force / count}
        out["ok"] = out["safety"] >= number(p, "safety", None, 2.5)
        words.append(f"safety {fmt_sig(out['safety'], 3)}: {_say(out['ok'])}")
    _set(ctx, out, {"strength load_each": "N"})
    ctx.formula = (
        "rivets n m pi/4 d^2 tau; holes n d t s; plate (pitch - hole) t s for each; edge 2 (e - hole/2) t 0.6 s; "
        "the least of them"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Force in the plane of the plates, shared evenly: in long joints the end rivets take more. Usual "
        "pitch 3 to 5 d, edge 2 d, d about 2 t or more. Pull along "
        "the axis, and blind rivets: strength from the maker. A lap joint also bends: two covers are better. "
        "Different metals in the wet corrode."
    )
    return out
