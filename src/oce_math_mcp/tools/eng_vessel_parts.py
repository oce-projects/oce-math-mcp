"""eng_calc: heads and openings of pressure vessels, shell-and-tube exchanger (D193).

Formulas: thickness of hemispherical, ellipsoidal, torispherical and flat heads and area replacement at an opening as in the ASME
code, section VIII division 1 (UG-27, UG-32, appendix 1-4, UG-34, UG-37); shell-and-tube exchanger with the Kern equations of the
University of Oklahoma notes on the shell side, Gnielinski in the tubes, factor F for an even number of passes.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, need
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt

# ------------------------------------------------------------------ heads


def _depth_volume(
    shape: str, d: float, crown: float, knuckle: float, depth: float
) -> tuple[float, float]:
    """Inside depth and volume of a head, without its straight flange."""
    r = d / 2
    if shape == "flat":
        return 0.0, 0.0
    if shape != "torispherical":
        return depth, 2 / 3 * math.pi * r * r * depth
    a = r - knuckle  # centre of the knuckle from the axis
    reach = math.sqrt((crown - knuckle) ** 2 - a * a)
    h = crown - reach
    edge = a * crown / (crown - knuckle)  # radius where the knuckle meets the crown
    cap = crown - math.sqrt(crown**2 - edge**2)
    low = h - cap  # height of the knuckle
    vol = math.pi * cap * (3 * edge**2 + cap**2) / 6
    # slices of the knuckle: radius a + sqrt(k^2 - z^2), z from 0 to low
    s = math.sqrt(max(knuckle**2 - low**2, 0.0))
    half = (low * s + knuckle**2 * math.asin(min(1.0, low / knuckle))) / 2
    vol += math.pi * (a * a * low + 2 * a * half + knuckle**2 * low - low**3 / 3)
    return h, vol


@op(
    "vessel_head",
    (
        "type",
        "p",
        "D",
        "S",
        "joint",
        "crown_radius",
        "knuckle_radius",
        "depth",
        "flat_factor",
        "thickness",
        "corrosion",
        "thinning",
    ),
)
def _head(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    shape = choice(
        p, "type", ("torispherical", "ellipsoidal", "hemispherical", "flat"), "torispherical"
    )
    press, s = need(p, "p", "pressure"), need(p, "S", "pressure")
    e, c = share(p, "joint", 0.85), _opt(p, "corrosion", "length", 0.0)
    d = need(p, "D", "length") + 2 * c
    only = {
        "crown_radius": "torispherical",
        "knuckle_radius": "torispherical",
        "depth": "ellipsoidal",
        "flat_factor": "flat",
    }
    for k, owner in only.items():
        if p.get(k) is not None and shape != owner:
            raise _bad(f"params.{k} is for a head of type {owner}.")
    if press >= 0.6 * s * e:
        raise _bad("The pressure is too close to the allowable stress for a thin wall.")
    crown, knuckle = d, 0.1 * d
    depth = d / 4
    if shape == "torispherical":
        crown, knuckle = (
            number(p, "crown_radius", "length", d),
            number(p, "knuckle_radius", "length", 0.1 * d),
        )
        if not 0.5 * d < crown <= d * (1 + 1e-9) or not 0.06 * crown <= knuckle < d / 2:
            raise _bad("crown_radius at most D, and knuckle_radius at least 6 % of crown_radius.")
        factor = (3 + math.sqrt(crown / knuckle)) / 4
        size = crown * factor
    elif shape == "ellipsoidal":
        depth = number(p, "depth", "length", d / 4)
        ratio = d / (2 * depth)
        if not 1 <= ratio <= 3:
            raise _bad("params.depth, inside, without the flange: D/4 as a rule, D/2 to D/6.")
        factor = (2 + ratio**2) / 6
        size = d * factor
    else:
        factor, depth = 1.0, d / 2
        size = d / 2
    if shape == "flat":
        factor = number(p, "flat_factor", None, 0.33)
        need_t = d * math.sqrt(factor * press / (s * e))
    else:
        need_t = press * size / (2 * s * e - 0.2 * press)
    wall = press * d / 2 / (s * e - 0.6 * press)
    thin = _opt(p, "thinning", None, 0.0 if shape == "flat" else 0.1)
    if thin >= 0.5:
        raise _bad(
            "params.thinning is the share of the sheet lost in forming: 0.1, up to 0.15 for deep heads."
        )
    plate = (need_t + c) / (1 - thin)
    h, vol = _depth_volume(shape, d, crown, knuckle, depth)
    out: dict[str, Any] = {
        "thickness_needed": need_t,
        "thickness_sheet": plate,
        "thickness_shell": wall + c,
        "factor": factor,
        "depth": h,
        "volume": vol,
        "end_force": press * math.pi * d * d / 4,
    }
    text = [
        f"{shape} head: at least {fmt_sig(need_t * 1e3, 4)} mm after forming, a sheet of {fmt_sig(plate * 1e3, 4)} mm",
        f"the cylinder needs {fmt_sig((wall + c) * 1e3, 4)} mm",
    ]
    if h:
        text.append(f"{fmt_sig(h * 1e3, 4)} mm deep, {fmt_sig(vol * 1e3, 4)} L")
    if p.get("thickness") is not None:
        t = need(p, "thickness", "length") * (1 - thin) - c
        if t <= 0:
            raise _bad("Nothing is left of the thickness after corrosion and thinning.")
        out["pressure_max"] = (
            s * e * (t / d) ** 2 / factor if shape == "flat" else 2 * s * e * t / (size + 0.2 * t)
        )
        out["ok"] = out["pressure_max"] >= press
        text.append(
            f"the sheet given carries {fmt_sig(out['pressure_max'] / 1e5, 4)} bar"
            + ("" if out["ok"] else ": NOT enough")
        )
    if shape != "flat" and need_t / (crown if shape == "torispherical" else d) < 0.002:
        ctx.warn(
            "Thinner than 0.2 % of the radius: a thin knuckle buckles, and this formula does not see it. "
            "Thicker, or the rules for thin heads."
        )
    _set(
        ctx,
        out,
        {
            "thickness_needed thickness_sheet thickness_shell depth": "m",
            "volume": "m3",
            "end_force": "N",
            "pressure_max": "Pa",
        },
    )
    ctx.formula = (
        "torispherical t = p L M/(2 S E - 0.2 p), M = (3 + sqrt(L/r))/4; ellipsoidal p D K/(2 S E - 0.2 p), "
        "K = (2 + (D/2h)^2)/6; hemispherical "
        "p R/(2 S E - 0.2 p); flat D sqrt(C p/(S E)); cylinder p R/(S E - 0.6 p)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Inside pressure, D inside. S is the allowable stress of the code at temperature, not the yield. A "
        "pressure vessel follows the law (PED "
        "2014/68/EU in Europe): certified design, welders and a test with water, never with air."
    )
    return out


# ------------------------------------------------------------------ openings


@op(
    "vessel_opening",
    (
        "p",
        "S",
        "D",
        "thickness",
        "opening",
        "neck_thickness",
        "neck_S",
        "joint",
        "thickness_needed",
        "weld_leg",
        "pad_width",
        "pad_thickness",
        "corrosion",
    ),
)
def _opening(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    press, s, c = (
        need(p, "p", "pressure"),
        need(p, "S", "pressure"),
        _opt(p, "corrosion", "length", 0.0),
    )
    d_in = need(p, "D", "length") + 2 * c
    t, tn = need(p, "thickness", "length") - c, need(p, "neck_thickness", "length") - c
    d = need(p, "opening", "length") + 2 * c
    if min(t, tn) <= 0:
        raise _bad("Nothing is left of the walls after corrosion.")
    if d >= d_in / 2:
        raise _bad(
            "The opening is more than half the vessel: this rule does not hold, a detailed analysis is needed."
        )
    sn, e = number(p, "neck_S", "pressure", s), share(p, "joint", 1.0)
    if press >= 0.6 * min(s, sn):
        raise _bad("The pressure is too close to the allowable stress for a thin wall.")
    fr = min(1.0, sn / s)
    tr = number(p, "thickness_needed", "length", press * d_in / 2 / (s - 0.6 * press))
    trn = press * d / 2 / (sn - 0.6 * press)
    if tn < trn:
        raise _bad(f"The neck alone needs {trn * 1e3:.3g} mm for the pressure.")
    required = d * tr + 2 * tn * tr * (1 - fr)
    spare = e * t - tr
    shell = (
        max(d * spare, 2 * (t + tn) * spare) - 2 * tn * spare * (1 - fr) if spare > 0 else spare * d
    )
    pad_t, pad_w = (
        _opt(p, "pad_thickness", "length", 0.0),
        _opt(p, "pad_width", "length", 0.0),
    )
    if bool(pad_t) != bool(pad_w):
        raise _bad("A pad needs pad_width (from the neck outwards) and pad_thickness.")
    high = min(2.5 * t, 2.5 * tn + pad_t)
    neck = 2 * (tn - trn) * fr * high
    weld = _opt(p, "weld_leg", "length", 0.0) ** 2 * fr
    limit = max(d, d / 2 + t + tn)  # each side of the axis
    usable = min(pad_w, max(0.0, limit - d / 2 - tn))
    pad = 2 * usable * pad_t
    have = shell + neck + weld + pad
    lack = max(0.0, required - have)
    out: dict[str, Any] = {
        "area_required": required,
        "area_shell": shell,
        "area_neck": neck,
        "area_weld": weld,
        "area_pad": pad,
        "area_available": have,
        "ok": have >= required,
        "thickness_needed": tr,
        "limit_from_axis": limit,
        "limit_height": high,
    }
    text = [
        f"the hole takes away {fmt_sig(required * 1e6, 4)} mm2, around it there are {fmt_sig(have * 1e6, 4)} mm2: "
        + ("enough" if out["ok"] else "NOT enough")
    ]
    if lack:
        room = max(0.0, limit - d / 2 - tn - usable)
        width = limit - d / 2 - tn
        out["area_missing"] = lack
        out["pad_thickness_advised"] = (lack + pad) / (2 * width) if width > 0 else None
        text.append(
            f"{fmt_sig(lack * 1e6, 4)} mm2 missing: a pad {fmt_sig(width * 1e3, 3)} mm wide around the neck and "
            f"{fmt_sig((lack + pad) / (2 * width) * 1e3, 3)} mm thick"
            if width > 0
            else "a thicker shell"
        )
        if pad_w and room == 0 and pad_w > usable:
            ctx.warn("The pad goes beyond the limit: only the part inside counts.")
    elif pad_w > usable:
        ctx.warn("The pad goes beyond the limit: only the part inside counts.")
    _set(
        ctx,
        out,
        {
            "area_required area_shell area_neck area_weld area_pad area_available area_missing": "m2",
            "thickness_needed limit_from_axis limit_height pad_thickness_advised": "m",
        },
    )
    ctx.formula = (
        "A = d tr + 2 tn tr (1 - f); shell max(d, 2 (t + tn)) (E t - tr) - ...; neck 2 (tn - trn) f min(2.5 "
        "t, 2.5 tn + te); welds leg^2 f; pad "
        "inside max(d, d/2 + t + tn) from the axis"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "A round neck square to a cylinder; for a head give thickness_needed from vessel_head. Pad of the "
        "same material as the shell. Forces of the pipe "
        "on the neck and the strength of the welds are not here. Certified design required by law."
    )
    return out


# ------------------------------------------------------------------ shell and tube


def _tube_nusselt(re: float, pr: float) -> tuple[float, str]:
    """Laminar 3.66, turbulent Gnielinski, a straight line between 2300 and 4000."""

    def turbulent(x: float) -> float:
        f = (0.790 * math.log(x) - 1.64) ** -2
        return f / 8 * (x - 1000) * pr / (1 + 12.7 * math.sqrt(f / 8) * (pr ** (2 / 3) - 1))

    if re <= 2300:
        return 3.66, "laminar"
    if re < 4000:
        return 3.66 + (re - 2300) / 1700 * (turbulent(4000) - 3.66), "transition"
    return turbulent(re), "turbulent"


def _correction(r: float, q: float) -> float | None:
    """Factor of the mean temperature difference, one shell and an even number of tube passes."""
    s = math.sqrt(r * r + 1)
    a, b = 2 - q * (r + 1 - s), 2 - q * (r + 1 + s)
    if b <= 0 or q * r >= 1:
        return None
    top = q / (1 - q) if abs(r - 1) < 1e-9 else math.log((1 - q) / (1 - q * r)) / (r - 1)
    return s * top / math.log(a / b)


_SIDE = {"flow", "T_in", "T_out", "rho", "mu", "k", "cp", "fouling"}


def _side(p: dict[str, Any], key: str) -> dict[str, float | None]:
    raw = p.get(key)
    if not isinstance(raw, dict) or set(raw) - _SIDE:
        raise _bad(
            f"params.{key}: flow (kg/s), T_in, T_out (one of the four may be missing), rho, mu, k, cp and fouling.",
            '{"tube": {"flow": 2, "T_in": 20, "T_out": 40, "rho": 995, "mu": 0.0008, "k": 0.62, "cp": 4180}}',
        )
    return {
        "flow": need(raw, "flow", "mass_flow_rate"),
        "T_in": celsius(raw, "T_in"),
        "T_out": None if raw.get("T_out") is None else celsius(raw, "T_out"),
        "rho": need(raw, "rho", "density"),
        "mu": need(raw, "mu", "dynamic_viscosity"),
        "k": need(raw, "k", "thermal_conductivity"),
        "cp": need(raw, "cp", "specific_heat"),
        "fouling": _opt(raw, "fouling", None, 0.0002),
    }


@op(
    "shell_tube_exchanger",
    (
        "tube",
        "shell",
        "d_o",
        "wall",
        "length",
        "tubes",
        "passes",
        "pitch",
        "layout",
        "shell_diameter",
        "baffle_spacing",
        "k_wall",
    ),
)
def _shell_tube(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    t, s = _side(p, "tube"), _side(p, "shell")
    ct, cs = t["flow"] * t["cp"], s["flow"] * s["cp"]  # type: ignore[operator]
    if t["T_out"] is None and s["T_out"] is None:
        raise _bad("Give T_out of at least one side: the other comes from the balance.")
    if t["T_out"] is not None:  # noqa: SIM108 - one ignored type on each line
        heat = ct * (t["T_out"] - t["T_in"])  # type: ignore[operator]
    else:
        heat = -cs * (s["T_out"] - s["T_in"])  # type: ignore[operator]
    if t["T_out"] is None:
        t["T_out"] = t["T_in"] + heat / ct  # type: ignore[operator]
    elif s["T_out"] is None:
        s["T_out"] = s["T_in"] - heat / cs  # type: ignore[operator]
    else:
        other = -cs * (s["T_out"] - s["T_in"])  # type: ignore[operator]
        if abs(other - heat) > 0.05 * abs(heat):
            raise _bad(
                f"The two sides do not exchange the same heat: {heat / 1e3:.4g} kW in the tubes, {other / 1e3:.4g} kW "
                "in the shell. "
                "Leave out one T_out."
            )
    hot, cold = (s, t) if heat > 0 else (t, s)
    hi, ho, ci, co = (float(x) for x in (hot["T_in"], hot["T_out"], cold["T_in"], cold["T_out"]))  # type: ignore[arg-type]
    q = abs(heat)
    d1, d2 = hi - co, ho - ci
    if q == 0 or min(d1, d2) <= 0:
        raise _bad(
            "These temperatures are not possible: heat goes from the hot side to the cold one, in counterflow."
        )
    lmtd = d1 if abs(d1 - d2) < 1e-9 * d1 else (d1 - d2) / math.log(d1 / d2)
    passes = _count(p, "passes", 2)
    if passes > 1 and passes % 2:
        raise _bad("params.passes: 1 or an even number.")
    f = 1.0 if passes == 1 else _correction((hi - ho) / (co - ci), (co - ci) / (hi - ci))
    if f is None or f < 0.5:
        raise _bad(
            "One shell with more tube passes cannot reach these temperatures: one pass in counterflow, or "
            "two shells in series."
        )
    do, tw = need(p, "d_o", "length"), need(p, "wall", "length")
    di = do - 2 * tw
    if di <= 0:
        raise _bad("params.wall is the thickness of a tube: less than half of d_o.")
    length = need(p, "length", "length")
    pitch = number(p, "pitch", "length", 1.25 * do)
    if pitch < 1.15 * do:
        raise _bad("params.pitch between the axes of the tubes: at least 1.25 times d_o.")
    square = choice(p, "layout", ("triangular", "square"), "triangular") == "square"
    deq = (4 if square else 2 * math.sqrt(3)) * pitch**2 / (math.pi * do) - do
    kw = number(p, "k_wall", "thermal_conductivity", 50.0)
    fixed = p.get("tubes") is not None
    pass_share = 0.93 if passes == 1 else 0.90 if passes == 2 else 0.85

    room = pitch**2 * (1.0 if square else math.sqrt(3) / 2)
    if p.get("baffle_spacing") is not None and need(p, "baffle_spacing", "length") > length:
        raise _bad("params.baffle_spacing is longer than the tubes: at most the length.")

    def rate(n: int) -> dict[str, Any]:
        ds = number(p, "shell_diameter", "length", math.sqrt(4 * n * room / (math.pi * pass_share)))
        gap = number(p, "baffle_spacing", "length", min(0.4 * ds, length))
        vt = t["flow"] / (t["rho"] * n / passes * math.pi * di**2 / 4)  # type: ignore[operator]
        vs = s["flow"] / (s["rho"] * ds * (1 - do / pitch) * gap)  # type: ignore[operator]
        ret, res = vt * di * t["rho"] / t["mu"], vs * deq * s["rho"] / s["mu"]  # type: ignore[operator]
        prt, prs = t["cp"] * t["mu"] / t["k"], s["cp"] * s["mu"] / s["k"]  # type: ignore[operator]
        nu, regime = _tube_nusselt(ret, prt)
        ht = nu * t["k"] / di  # type: ignore[operator]
        hs = 0.36 * res**0.55 * prs ** (1 / 3) * s["k"] / deq  # type: ignore[operator]
        u = 1 / (
            do / di / ht
            + t["fouling"] * do / di  # type: ignore[operator]
            + do * math.log(do / di) / (2 * kw)
            + s["fouling"]  # type: ignore[operator]
            + 1 / hs
        )
        area = n * math.pi * do * length
        ft = 64 / ret if ret <= 2300 else 0.014 + 1.056 / ret**0.42
        turns = 0.9 if passes == 1 else 1.6
        baffles = max(0, math.ceil(length / gap - 1e-9) - 1)
        return {
            "tubes": n,
            "shell_diameter": ds,
            "baffle_spacing": gap,
            "baffles": baffles,
            "speed_tube": vt,
            "speed_shell": vs,
            "Re_tube": ret,
            "Re_shell": res,
            "h_tube": ht,
            "h_shell": hs,
            "U": u,
            "area": area,
            "area_needed": q / (u * f * lmtd),
            "dp_tube": t["rho"] * vt**2 / 2 * (ft * passes * length / di + turns * passes),  # type: ignore[operator]
            "dp_shell": 1.728 * res**-0.188 * ds * (baffles + 1) / deq * s["rho"] * vs**2 / 2,  # type: ignore[operator]
            "regime_tube": regime,
        }

    if fixed:
        n = _count(p, "tubes")
        if n % passes:
            raise _bad("params.tubes must be a multiple of passes.")
        out = rate(n)
    else:
        groups = next(
            (k for k in range(1, 20001) if (r := rate(k * passes))["area"] >= r["area_needed"]),
            None,
        )
        if groups is None:
            raise _bad("More than 20,000 groups of tubes: a larger length, or more exchangers.")
        out = rate(groups * passes)
    # tubes that the circle of the shell holds at this pitch, with the lanes between the passes
    places = math.pi * pass_share * out["shell_diameter"] ** 2 / (4 * room)
    if out["tubes"] > 1.1 * places:
        least = math.sqrt(4 * out["tubes"] * room / (math.pi * pass_share))
        raise _bad(
            f"{out['tubes']} tubes do not fit in a shell of {fmt_sig(out['shell_diameter'] * 1e3, 4)} mm: about "
            f"{math.floor(places)} do. They need a shell of {fmt_sig(least * 1e3, 4)} mm, or leave out shell_diameter."
        )
    if out["tubes"] < 0.5 * places:
        ctx.warn(
            f"The shell holds about {math.floor(places)} tubes: with {out['tubes']} most of the fluid passes beside them "
            "and the exchange is lower than computed. A smaller shell."
        )
    out |= {
        "heat": q,
        "lmtd": lmtd,
        "F": f,
        "excess_area": out["area"] / out["area_needed"] - 1,
        "ok": out["area"] >= out["area_needed"],
        "T_out_tube": t["T_out"],
        "T_out_shell": s["T_out"],
    }
    text = [
        f"{fmt_sig(q / 1e3, 4)} kW: {out['tubes']} tubes in a shell of {fmt_sig(out['shell_diameter'] * 1e3, 4)} mm, "
        f"{fmt_sig(out['area'], 4)} m2",
        f"U = {fmt_sig(out['U'], 4)} W/(m2 K), {fmt_sig(out['area_needed'], 4)} m2 needed"
        + ("" if out["ok"] else ": NOT enough"),
        (
            f"pressure drop {fmt_sig(out['dp_tube'] / 1e3, 3)} kPa in the tubes, "
            f"{fmt_sig(out['dp_shell'] / 1e3, 3)} kPa in the shell"
        ),
    ]
    if f < 0.8:
        ctx.warn(
            "F below 0.8: a small error in the temperatures changes the area much. Two shells in series."
        )
    if out["regime_tube"] != "turbulent":
        ctx.warn(
            "The flow in the tubes is not turbulent: poor exchange. More passes, or fewer and longer tubes."
        )
    if out["Re_shell"] < 2100:
        ctx.warn("Below Re 2100 in the shell this formula does not hold: closer baffles.")
    if out["speed_tube"] > 3:
        ctx.warn("Above 3 m/s in the tubes: erosion. Fewer passes or more tubes.")
    if not 0.2 * out["shell_diameter"] <= out["baffle_spacing"] <= out["shell_diameter"]:
        ctx.warn("baffle_spacing is 0.2 to 1 times the shell.")
    _set(
        ctx,
        out,
        {
            "heat": "W",
            "lmtd": "K",
            "T_out_tube T_out_shell": "C",
            "shell_diameter baffle_spacing": "m",
            "speed_tube speed_shell": "m/s",
            "h_tube h_shell U": "W/(m2*K)",
            "area area_needed": "m2",
            "dp_tube dp_shell": "Pa",
        },
    )
    ctx.formula = (
        "Q = U A F dTlm; tubes: Gnielinski; shell (Kern): Nu = 0.36 Re^0.55 Pr^(1/3), Deq of the pitch; 1/U "
        "= do/(di ht) + Rt do/di + do "
        "ln(do/di)/(2 k) + Rs + 1/hs"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Liquids or gases that do not boil or condense, properties at the mean temperature; fouling 0.0002 "
        "m2 K/W each side when missing. "
        "Kern is often 20 to 30 % off on the shell side: keep spare area. Nozzles are not in the pressure drop."
    )
    return out
