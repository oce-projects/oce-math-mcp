"""eng_calc: constructions, level 43 (D157): columns, snow, wind, footings, soils, walls, concrete, timber, stairs.

Formulas: EN 1993-1-1 6.3.1 (buckling curves a0, a, b, c, d); snow and wind in the form shared by EN 1991-1-3, EN
1991-1-4 and the Italian NTC 2018 (3.3 and 3.4), with the terrain values of its table 3.3.II; EN 1997-1 annex D for
the bearing resistance; Coulomb and Rankine for the earth pressure; one-dimensional consolidation settlement with the
load spread 2:1; EN 1992-1-1 for a rectangular section with the rectangular stress block and for the shear without
stirrups; EN 1995-1-1 for bending and shear of a timber beam. Every coefficient of a standard is an input: its default
is the recommended value, a country can have another.
"""

from __future__ import annotations

import math
from itertools import pairwise
from typing import Any

from ..envelope import Ctx
from .common import yes_no
from .eng_base import choice, fmt_sig, need, qty
from .eng_design import number, op, sentence, share, table
from .eng_llm import _bad, _opt

_CURVES = {"a0": 0.13, "a": 0.21, "b": 0.34, "c": 0.49, "d": 0.76}
_ENDS = {"pinned_pinned": 1.0, "fixed_free": 2.0, "fixed_pinned": 0.7, "fixed_fixed": 0.5}
_TERRAIN = {
    "I": (0.17, 0.01, 2.0),
    "II": (0.19, 0.05, 4.0),
    "III": (0.20, 0.10, 5.0),
    "IV": (0.22, 0.30, 8.0),
    "V": (0.23, 0.70, 12.0),
}
_LAW = (
    "A calculation aid: the design of a structure is the responsibility of a qualified "
    "professional, with the standards in force."
)


def _angle(
    p: dict[str, Any], key: str, top: float, default: float | None = None, *, lo: float = 0.0
) -> float:
    v = (
        default
        if p.get(key) is None and default is not None
        else need(p, key, None, positive=False)
    )
    if not lo <= v < top:
        raise _bad(f"params.{key} is an angle in degrees, from {lo:g} to below {top:g}.")
    return v


@op("column_resistance", ("A", "I", "L", "K", "end", "E", "fy", "curve", "gamma_M1", "N"))
def _column(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    a, i, length = need(p, "A", "area"), need(p, "I", "area_moment"), need(p, "L", "length")
    e, fy = number(p, "E", "pressure", 210e9), need(p, "fy", "pressure")
    k = (
        need(p, "K", None)
        if p.get("K") is not None
        else _ENDS[choice(p, "end", tuple(_ENDS), "pinned_pinned")]
    )
    curve = choice(p, "curve", tuple(_CURVES), "c")
    g = number(p, "gamma_M1", None, 1.0)
    ncr = math.pi**2 * e * i / (k * length) ** 2
    lam = math.sqrt(a * fy / ncr)
    phi = 0.5 * (1 + _CURVES[curve] * (lam - 0.2) + lam * lam)
    chi = 1.0 if lam <= 0.2 else min(1.0, 1 / (phi + math.sqrt(phi * phi - lam * lam)))
    nrd = chi * a * fy / g
    out: dict[str, Any] = {
        "N_b_Rd": nrd,
        "chi": chi,
        "relative_slenderness": lam,
        "slenderness": k * length / math.sqrt(i / a),
        "N_cr": ncr,
    }
    ctx.units = {"N_b_Rd": "N", "N_cr": "N"}
    text = (
        f"Buckling resistance {fmt_sig(nrd / 1e3)} kN (curve {curve}, chi = {fmt_sig(chi, 4)}), against "
        f"{fmt_sig(ncr / 1e3)} kN of the perfect member"
    )
    if p.get("N") is not None:
        out["utilisation"] = need(p, "N", "force") / nrd
        text += f"; used at {fmt_sig(100 * out['utilisation'], 4)} %" + (
            "" if out["utilisation"] <= 1 else ": NOT enough"
        )
    ctx.formula = (
        "N_b,Rd = chi A fy / gamma_M1; chi = 1 / (phi + sqrt(phi^2 - l^2)), phi = 0.5 (1 + alpha (l - "
        "0.2) + l^2), l = sqrt(A fy / N_cr) (EN 1993-1-1, 6.3.1)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        f"gamma_M1 = {g:g} and curve {curve} (c: hollow sections formed cold; a: formed hot). Axial load "
        "only, centred: eccentric couplers and bending need the combined check."
    )
    ctx.warn(_LAW)
    return out


@op(
    "snow_wind_load",
    (
        "mode",
        "q_ground",
        "roof_deg",
        "exposure",
        "thermal",
        "v_ref",
        "terrain",
        "k_r",
        "z_0",
        "z_min",
        "z",
        "topography",
        "cp",
        "cd",
        "air_density",
        "area",
        "valley",
        "drop",
        "b_upper",
        "b_lower",
    ),
)
def _climate(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if choice(p, "mode", ("snow", "wind")) == "snow":
        a = _angle(p, "roof_deg", 90, 0.0)
        shape = 0.8 if a <= 30 else max(0.8 * (60 - a) / 30, 0.0)
        drift: dict[str, Any] = {}
        if yes_no(p, "valley"):  # between two slopes, EN 1991-1-3 5.3.4
            shape = 0.8 + 0.8 * min(a, 30.0) / 30
        elif p.get("drop") is not None:  # against a taller building, 5.3.6
            h = need(p, "drop", "length")
            pile = (need(p, "b_upper", "length") + need(p, "b_lower", "length")) / (2 * h)
            pile = min(max(min(pile, 2000 * h / need(p, "q_ground", "pressure")), 0.8), 4.0)
            drift = {"drift_coefficient": pile, "drift_length": min(max(2 * h, 5.0), 15.0)}
        q = (
            shape
            * need(p, "q_ground", "pressure")
            * number(p, "exposure", None, 1.0)
            * number(p, "thermal", None, 1.0)
        )
        out: dict[str, Any] = {"shape_coefficient": shape, "load": q, **drift}
        text = f"Snow on the roof {fmt_sig(q)} N/m2 of plan area (mu = {fmt_sig(shape, 4)})"
        if drift:
            out["drift_load"] = q / shape * drift["drift_coefficient"]
            text += (
                f"; against the higher wall {fmt_sig(out['drift_load'])} N/m2, falling to the normal load in "
                f"{fmt_sig(drift['drift_length'], 3)} m"
            )
        ctx.formula = (
            "q = mu1 q_ground C_E C_t; mu1 = 0.8 up to 30 deg, 0.8 (60 - a) / 30 to 60 deg, then 0; valley 0.8 "
            "+ 0.8 a / 30; drift (b1 + b2) / (2 h) <= 2000 h / q_ground, from 0.8 to 4, over 2 h (5 to 15 m)"
        )
        ctx.warn(
            "Roof free to shed its snow. Give valley or drop, b_upper and b_lower where it piles up; snow sliding from a "
            "steep higher roof is not added. q_ground comes from "
            "the map of the standard (zone and altitude)."
        )
    else:
        if p.get("terrain") is not None:
            kr, z0, zm = _TERRAIN[choice(p, "terrain", tuple(_TERRAIN))]
        else:
            kr, z0, zm = need(p, "k_r", None), need(p, "z_0", "length"), need(p, "z_min", "length")
        ct = number(p, "topography", None, 1.0)
        z = max(need(p, "z", "length"), zm)
        ln = math.log(z / z0)
        ce = kr * kr * ct * ln * (7 + ct * ln)
        qb = 0.5 * number(p, "air_density", "density", 1.25) * need(p, "v_ref", "velocity") ** 2
        cp = qty(p, "cp", None, positive=False, default=1.0)
        assert cp is not None
        q = qb * ce * cp * number(p, "cd", None, 1.0)
        out = {
            "reference_pressure": qb,
            "exposure_coefficient": ce,
            "peak_pressure": qb * ce,
            "load": q,
        }
        text = f"Wind pressure {fmt_sig(q)} N/m2 (reference {fmt_sig(qb)}, exposure coefficient {fmt_sig(ce, 4)})"
        if p.get("area") is not None:
            out["force"] = q * need(p, "area", "area")
            text += f"; force {fmt_sig(out['force'])} N"
        ctx.formula = "q = 0.5 rho v^2 c_e c_p c_d; c_e = kr^2 c_t ln(z/z0) (7 + c_t ln(z/z0)), at least at z_min"
        ctx.warn(
            "v_ref, terrain and c_p come from the standard for the place and the shape; suction has a "
            "negative c_p. A netted scaffold is loaded like a wall."
        )
    ctx.units = {
        "load": "Pa",
        "reference_pressure": "Pa",
        "peak_pressure": "Pa",
        "force": "N",
        "drift_load": "Pa",
        "drift_length": "m",
    }
    ctx.formatted = text + "."
    ctx.warn(_LAW)
    return out


@op("footing_pressure", ("B", "L", "N", "M_B", "M_L", "q_allow"))
def _footing(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b, length, n = need(p, "B", "length"), need(p, "L", "length"), need(p, "N", "force")
    eb, el = _opt(p, "M_B", "torque", 0.0) / n, _opt(p, "M_L", "torque", 0.0) / n
    if eb >= b / 2 or el >= length / 2:
        raise _bad("The load falls outside the footing: it overturns.")
    out: dict[str, Any] = {
        "eccentricity_B": eb,
        "eccentricity_L": el,
        "mean_pressure": n / (b * length),
    }
    ratio = 6 * eb / b + 6 * el / length
    if ratio <= 1 + 1e-12:
        out |= {
            "max_pressure": n / (b * length) * (1 + ratio),
            "min_pressure": max(n / (b * length) * (1 - ratio), 0.0),
            "contact_share": 1.0,
        }
    elif eb == 0 or el == 0:
        side, other, e = (b, length, eb) if el == 0 else (length, b, el)
        contact = 3 * (side / 2 - e)
        out |= {
            "max_pressure": 2 * n / (contact * other),
            "min_pressure": 0.0,
            "contact_share": contact / side,
        }
        ctx.warn("The load is outside the middle third: a part of the footing lifts.")
    else:
        out["contact_share"] = None
        ctx.warn(
            "Load outside the core in two directions: only the pressure on the effective area is given."
        )
    be, le = b - 2 * eb, length - 2 * el
    out |= {"effective_B": be, "effective_L": le, "effective_pressure": n / (be * le)}
    if "max_pressure" in out:
        text = f"Pressure from {fmt_sig(out['min_pressure'] / 1e3)} to {fmt_sig(out['max_pressure'] / 1e3)} kPa"
    else:
        text = f"Pressure on the effective area {fmt_sig(out['effective_pressure'] / 1e3)} kPa"
    text += f"; effective area {fmt_sig(be)} x {fmt_sig(le)} m"
    if p.get("q_allow") is not None:
        limit = need(p, "q_allow", "pressure")
        out["utilisation"] = out.get("max_pressure", out["effective_pressure"]) / limit
        text += f"; {fmt_sig(100 * out['utilisation'], 4)} % of the allowed pressure"
    ctx.units = {
        k: "Pa" for k in ("mean_pressure", "max_pressure", "min_pressure", "effective_pressure")
    } | {k: "m" for k in ("eccentricity_B", "eccentricity_L", "effective_B", "effective_L")}
    ctx.formula = (
        "p = N / (B L) (1 +- 6 e_B / B +- 6 e_L / L) inside the core; outside, in one direction, a "
        "triangle long 3 (B/2 - e); effective area (B - 2 e_B)(L - 2 e_L)"
    )
    ctx.formatted = text + "."
    ctx.warn("Rigid footing; N includes the weight of the footing and of the soil on it.")
    return out


@op(
    "bearing_capacity",
    ("B", "L", "depth", "phi_deg", "c", "c_u", "gamma", "gamma_deep", "q", "H", "N", "gamma_R"),
)
def _bearing(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b = need(p, "B", "length")
    strip = p.get("L") is None
    length = math.inf if strip else need(p, "L", "length")
    if b > length:
        raise _bad("params.B is the shorter side: B <= L.")
    gam = need(p, "gamma", None)  # N/m3
    over = _opt(p, "q", "pressure", gam * _opt(p, "depth", "length", 0.0))
    h, n = _opt(p, "H", "force", 0.0), qty(p, "N", "force", need=False)
    if h and n is None:
        raise _bad("A horizontal load H needs the vertical load N.")
    area = b * (1.0 if strip else length)
    out: dict[str, Any] = {}
    if p.get("c_u") is not None:
        cu = need(p, "c_u", "pressure")
        if h > area * cu:
            raise _bad(
                "The horizontal load is larger than the undrained strength of the base: it slides."
            )
        s = 1.0 if strip else 1 + 0.2 * b / length
        i = 0.5 * (1 + math.sqrt(1 - h / (area * cu)))
        r = (math.pi + 2) * cu * s * i + over
        out |= {"s_c": s, "i_c": i}
        ctx.formula = (
            "undrained: q = (pi + 2) c_u s_c i_c + q0, s_c = 1 + 0.2 B/L, i_c = (1 + sqrt(1 - H / (A c_u))) "
            "/ 2 (EN 1997-1, annex D)"
        )
    else:
        phi = math.radians(_angle(p, "phi_deg", 50))
        c = _opt(p, "c", "pressure", 0.0)
        if phi == 0:
            raise _bad("With phi = 0 use the undrained strength c_u.")
        t = math.tan(phi)
        nq = math.exp(math.pi * t) * math.tan(math.pi / 4 + phi / 2) ** 2
        nc, ng = (nq - 1) / t, 2 * (nq - 1) * t
        x = 0.0 if strip else b / length
        sq, sg = 1 + x * math.sin(phi), 1 - 0.3 * x
        sc = (sq * nq - 1) / (nq - 1)
        m = (2 + x) / (1 + x)
        iq = ig = ic = 1.0
        if h:
            assert n is not None
            base = 1 - h / (n + area * c / t)
            if base <= 0:
                raise _bad(
                    "The horizontal load is larger than the friction of the base: it slides."
                )
            iq, ig = base**m, base ** (m + 1)
            ic = iq - (1 - iq) / (nc * t)
        deep = number(p, "gamma_deep", None, gam)
        r = c * nc * sc * ic + over * nq * sq * iq + 0.5 * deep * b * ng * sg * ig
        out |= {
            "N_q": nq,
            "N_c": nc,
            "N_gamma": ng,
            "s_q": sq,
            "s_c": sc,
            "s_gamma": sg,
            "i_q": iq,
            "i_c": ic,
            "i_gamma": ig,
        }
        ctx.formula = (
            "q = c Nc sc ic + q0 Nq sq iq + 0.5 gamma B Ng sg ig; Nq = e^(pi tan) tan^2(45 + phi/2), Nc = "
            "(Nq - 1) cot, Ng = 2 (Nq - 1) tan (EN 1997-1, annex D)"
        )
    g = number(p, "gamma_R", None, 1.0)
    out |= {"bearing_capacity": r, "design_capacity": r / g, "capacity_force": r / g * area}
    text = f"Limit pressure {fmt_sig(r / 1e3)} kPa" + (
        f", divided by {g:g}: {fmt_sig(r / g / 1e3)} kPa" if g != 1 else ""
    )
    if n is not None:
        out["utilisation"] = n / (r / g * area)
        text += f"; used at {fmt_sig(100 * out['utilisation'], 4)} %"
    ctx.units = {"bearing_capacity": "Pa", "design_capacity": "Pa", "capacity_force": "N"}
    ctx.formatted = text + "."
    ctx.warn(
        "B and L are the effective sides (footing_pressure). Below the water table use the submerged "
        "unit weight in gamma_deep. The soil values come from a geotechnical survey, never from a table "
        "for a real job."
    )
    ctx.warn(_LAW)
    return out


@op("soil_settlement", ("q", "B", "L", "E_s", "nu", "shape_factor", "layers", "step"))
def _settlement(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q, b = need(p, "q", "pressure"), need(p, "B", "length")
    if p.get("layers") is not None:
        length = need(p, "L", "length")
        rows = table(
            p,
            "layers",
            ("length", "pressure"),
            '{"q": 100000, "B": 2, "L": 2, "layers": [[2, 10000000], [3, 20000000]]}',
        )
        top, each = 0.0, []
        for h, e in rows:
            if h <= 0 or e <= 0:
                raise _bad("params.layers: [thickness, oedometric modulus], both above 0.")
            parts = max(1, math.ceil(h / number(p, "step", "length", 0.1) - 1e-9))
            if parts > 10_000:
                raise _bad("params.step is too small for these layers.")
            dz = h / parts
            each.append(
                math.fsum(
                    q * b * length / ((b + z) * (length + z)) * dz / e
                    for z in (top + dz * (k + 0.5) for k in range(parts))
                )
            )
            top += h
        s = math.fsum(each)
        out: dict[str, Any] = {"settlement": s, "by_layer": each, "depth": top}
        ctx.formula = (
            "s = sum(dsigma dz / E_oed), dsigma = q B L / ((B + z)(L + z)) (load spread 2:1)"
        )
    else:
        e, nu = need(p, "E_s", "pressure"), number(p, "nu", None, 0.3)
        f = number(p, "shape_factor", None, 0.88)
        s = q * b * (1 - nu * nu) / e * f
        out = {"settlement": s}
        ctx.formula = (
            "s = q B (1 - nu^2) / E x shape factor (rigid square 0.88, rigid circle 0.79, flexible square "
            "at the centre 1.12)"
        )
    ctx.units = {"settlement": "m", "depth": "m"}
    ctx.formatted = f"Settlement {fmt_sig(s * 1e3)} mm."
    ctx.warn(
        "q is the pressure added to the one that was there before the digging. A settlement in time and "
        "between footings needs its own study."
    )
    return out


@op(
    "earth_pressure",
    (
        "H",
        "gamma",
        "phi_deg",
        "c",
        "q",
        "delta_deg",
        "wall_deg",
        "backfill_deg",
        "state",
        "water_depth",
        "gamma_sat",
    ),
)
def _earth(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    h, g = need(p, "H", "length"), need(p, "gamma", None)
    phi, dl = math.radians(_angle(p, "phi_deg", 60)), math.radians(_angle(p, "delta_deg", 45, 0.0))
    back, lean = (
        math.radians(_angle(p, "backfill_deg", 60, 0.0)),
        math.radians(_angle(p, "wall_deg", 45, 0.0, lo=-45)),
    )
    state = choice(p, "state", ("active", "at_rest", "passive"), "active")
    c, q = _opt(p, "c", "pressure", 0.0), _opt(p, "q", "pressure", 0.0)
    if state == "at_rest":
        k = 1 - math.sin(phi)
    elif state == "active":
        if back > phi:
            raise _bad("The backfill cannot be steeper than its friction angle.")
        root = math.sqrt(
            math.sin(phi + dl)
            * math.sin(phi - back)
            / (math.cos(dl + lean) * math.cos(lean - back))
        )
        k = math.cos(phi - lean) ** 2 / (
            math.cos(lean) ** 2 * math.cos(dl + lean) * (1 + root) ** 2
        )
    else:
        if dl or back or lean:
            raise _bad(
                "Passive pressure only for a smooth vertical wall and a level fill: Coulomb is unsafe elsewhere."
            )
        k = math.tan(math.pi / 4 + phi / 2) ** 2
    if c and (dl or back or lean or state == "at_rest"):
        raise _bad("Cohesion only for a smooth vertical wall and a level fill (Rankine).")
    sign = -1.0 if state == "active" else 1.0
    zw = min(_opt(p, "water_depth", "length", h), h)
    sat = number(p, "gamma_sat", None, g)
    gw = 9810.0
    if zw < h and sat <= gw:
        raise _bad(
            "params.gamma_sat, the saturated unit weight in N/m3, must be above that of water."
        )

    def soil(z: float) -> float:
        v = q + g * min(z, zw) + (sat - gw) * max(z - zw, 0.0)
        return max(k * v + sign * 2 * c * math.sqrt(k), 0.0)

    cuts = {0.0, zw, h}
    if c and state == "active":  # depth of the tension crack
        z0 = max((2 * c / math.sqrt(k) - q) / g, 0.0)
        if z0 < h:
            cuts.add(min(z0, h))
    zs = sorted(cuts)
    force = moment = 0.0
    for a, b in pairwise(zs):
        d, pa, pb = b - a, soil(a), soil(b)
        force += d * (pa + pb) / 2
        moment += d * (pa * (h - a - d / 2) + (pb - pa) / 2 * (h - a - 2 * d / 3))
    water = gw * (h - zw) ** 2 / 2
    total = force + water
    arm = (moment + water * (h - zw) / 3) / total if total else 0.0
    out: dict[str, Any] = {
        "coefficient": k,
        "soil_force": force,
        "water_force": water,
        "total_force": total,
        "arm": arm,
        "pressure_at_base": soil(h) + gw * (h - zw),
    }
    ctx.units = {
        "soil_force": "N/m",
        "water_force": "N/m",
        "total_force": "N/m",
        "arm": "m",
        "pressure_at_base": "Pa",
    }
    if dl or lean:
        out |= {
            "horizontal": force * math.cos(dl + lean) + water,
            "vertical": force * math.sin(dl + lean),
        }
        ctx.units |= {"horizontal": "N/m", "vertical": "N/m"}
    ctx.formula = (
        "active: Coulomb, K = cos^2(phi - w) / (cos^2(w) cos(d + w) (1 + sqrt(sin(phi + d) sin(phi - b) "
        "/ (cos(d + w) cos(w - b))))^2); smooth vertical wall: tan^2(45 - phi/2); at rest 1 - sin(phi); "
        "passive tan^2(45 + phi/2); sigma = K s_v -+ 2 c sqrt(K)"
    )
    ctx.formatted = (
        f"K = {fmt_sig(k, 4)}; thrust {fmt_sig(total / 1e3)} kN for each metre of wall, {fmt_sig(arm)} m "
        "above the base."
    )
    if zw == h:
        ctx.warn(
            "No water behind the wall: without drains the water can more than double the thrust."
        )
    return out


@op(
    "retaining_wall",
    (
        "weights",
        "thrust",
        "thrust_arm",
        "vertical_thrust",
        "vertical_arm",
        "B",
        "mu",
        "passive",
        "q_allow",
    ),
)
def _wall(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rows = table(
        p,
        "weights",
        (None, "length"),
        '{"weights": [[60000, 1.4], [25000, 0.4]], "thrust": 40000, "thrust_arm": 1.3, "B": 2.2, "mu": 0.5}',
    )
    t, arm, b = need(p, "thrust", None), need(p, "thrust_arm", "length"), need(p, "B", "length")
    v = _opt(p, "vertical_thrust", None, 0.0)
    n = math.fsum(w for w, _ in rows) + v
    hold = math.fsum(w * x for w, x in rows) + v * number(p, "vertical_arm", "length", b)
    push = t * arm
    if n <= 0:
        raise _bad("params.weights: [weight in N for each metre, distance from the toe].")
    slide = (need(p, "mu", None) * n + _opt(p, "passive", None, 0.0)) / t
    x = (hold - push) / n
    out: dict[str, Any] = {
        "overturning_safety": hold / push,
        "sliding_safety": slide,
        "vertical_load": n,
        "resultant_from_toe": x,
        "eccentricity": b / 2 - x,
    }
    ctx.units = {
        "vertical_load": "N/m",
        "resultant_from_toe": "m",
        "eccentricity": "m",
        "max_pressure": "Pa",
    }
    text = f"Safety against overturning {fmt_sig(out['overturning_safety'], 4)}, against sliding {fmt_sig(slide, 4)}"
    if x > 0:
        e = b / 2 - x
        out["max_pressure"] = (
            n / b * (1 + 6 * abs(e) / b) if abs(e) <= b / 6 else 2 * n / (3 * (b / 2 - abs(e)))
        )
        text += f"; largest pressure on the soil {fmt_sig(out['max_pressure'] / 1e3)} kPa"
        if abs(e) > b / 6:
            ctx.warn("The resultant is outside the middle third of the base: a part of it lifts.")
        if p.get("q_allow") is not None:
            out["pressure_utilisation"] = out["max_pressure"] / need(p, "q_allow", "pressure")
    else:
        ctx.warn("The resultant falls beyond the toe: the wall overturns.")
    if min(hold / push, slide) < 1.5:
        ctx.warn("A safety below 1.5, the traditional minimum with loads without partial factors.")
    ctx.formula = "overturning sum(W x) / (T h); sliding (mu N + E_p) / T; resultant (sum(W x) - T h) / N from the toe"
    ctx.formatted = text + "."
    ctx.warn(
        "The overall stability of the slope and the strength of the wall are not checked here. "
        + _LAW
    )
    return out


@op(
    "concrete_section",
    (
        "b",
        "h",
        "d",
        "A_s",
        "A_s2",
        "d_2",
        "f_ck",
        "f_yk",
        "gamma_c",
        "gamma_s",
        "alpha_cc",
        "M",
        "V",
    ),
)
def _concrete(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b, d = need(p, "b", "length"), need(p, "d", "length")
    fck, fyk = need(p, "f_ck", "pressure"), need(p, "f_yk", "pressure")
    if fck > 50e6 + 1:
        raise _bad("Concrete up to C50/60: above, the stress block changes.")
    if number(p, "h", "length", d * 1.1) <= d:
        raise _bad("params.d, from the compressed edge to the bars, is smaller than h.")
    fcd = number(p, "alpha_cc", None, 0.85) * fck / number(p, "gamma_c", None, 1.5)
    fyd, es, ecu = fyk / number(p, "gamma_s", None, 1.15), 200e9, 0.0035
    m = qty(p, "M", "torque", need=False)
    out: dict[str, Any] = {"f_cd": fcd, "f_yd": fyd}
    parts: list[str] = []
    if m is not None:
        mu = m / (b * d * d * fcd)
        if mu < 0.5:
            xi = max((1 - math.sqrt(1 - 2 * mu)) / 0.8, 1e-9)
            strain = ecu * (1 - xi) / xi
            if strain >= fyd / es and xi <= 1:
                out |= {"A_s_required": m / (fyd * d * (1 - 0.4 * xi)), "x_over_d_needed": xi}
                parts.append(
                    f"steel needed {fmt_sig(out['A_s_required'] * 1e6)} mm2 with x/d = {fmt_sig(xi, 4)}"
                )
                if xi > 0.45:
                    ctx.warn(
                        "With the steel needed x/d is above 0.45: little ductility. Deeper section or "
                        "compression steel."
                    )
        if "A_s_required" not in out:
            out |= {"A_s_required": None, "x_over_d_needed": None}
            parts.append("tension steel alone is not enough: deeper section or compression steel")
    if p.get("A_s") is not None:
        a1, a2 = need(p, "A_s", "area"), _opt(p, "A_s2", "area", 0.0)
        d2 = number(p, "d_2", "length", 0.04) if a2 else 0.0

        def steel(strain: float) -> float:
            return max(-fyd, min(fyd, es * strain))

        def balance(x: float) -> float:
            return (
                0.8 * b * x * fcd + a2 * steel(ecu * (x - d2) / x) - a1 * steel(ecu * (d - x) / x)
            )

        lo, hi = 1e-9 * d, d
        if balance(hi) < 0:
            raise _bad("Too much steel in tension for this section.")
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if balance(mid) < 0 else (lo, mid)
        x = (lo + hi) / 2
        mrd = 0.8 * b * x * fcd * (d - 0.4 * x) + a2 * steel(ecu * (x - d2) / x) * (d - d2)
        out |= {
            "M_Rd": mrd,
            "neutral_axis": x,
            "x_over_d": x / d,
            "steel_yields": ecu * (d - x) / x >= fyd / es,
        }
        parts.append(f"M_Rd = {fmt_sig(mrd / 1e3)} kN m, x/d = {fmt_sig(x / d, 4)}")
        if not out["steel_yields"]:
            ctx.warn("The bars do not yield before the concrete breaks: a brittle section.")
        elif x / d > 0.45:
            ctx.warn("x/d above 0.45: little ductility.")
        if m is not None:
            out["bending_utilisation"] = m / mrd
            parts.append(f"bending used at {fmt_sig(100 * m / mrd, 4)} %")
        mpa = fck / 1e6
        rho = min(a1 / (b * d), 0.02)
        k = min(1 + math.sqrt(0.2 / d), 2.0)
        gc = number(p, "gamma_c", None, 1.5)
        vrd = (
            max(0.18 / gc * k * (100 * rho * mpa) ** (1 / 3), 0.035 * k**1.5 * math.sqrt(mpa))
            * 1e6
            * b
            * d
        )
        out["V_Rd_c"] = vrd
        parts.append(f"shear without stirrups {fmt_sig(vrd / 1e3)} kN")
        if p.get("V") is not None:
            out["shear_utilisation"] = need(p, "V", "force") / vrd
            if out["shear_utilisation"] > 1:
                ctx.warn("The shear is above V_Rd,c: calculated stirrups are needed.")
        fctm = 0.3 * mpa ** (2 / 3) * 1e6
        out["A_s_min"] = max(0.26 * fctm / fyk, 0.0013) * b * d
        if a1 < out["A_s_min"]:
            ctx.warn("Less steel than the minimum: the section breaks as soon as it cracks.")
    if not parts:
        raise _bad("Give M (steel needed), A_s (resistance) or both.")
    ctx.units = {
        "f_cd": "Pa",
        "f_yd": "Pa",
        "A_s_required": "m2",
        "A_s_min": "m2",
        "M_Rd": "N*m",
        "neutral_axis": "m",
        "V_Rd_c": "N",
    }
    ctx.formula = (
        "0.8 b x f_cd + A_s2 s_s2 = A_s s_s, M_Rd = 0.8 b x f_cd (d - 0.4 x) + A_s2 s_s2 (d - d2); "
        "V_Rd,c = max(0.18/gc k (100 rho f_ck)^(1/3), 0.035 k^1.5 sqrt(f_ck)) b d (EN 1992-1-1)"
    )
    ctx.formatted = sentence(parts)
    ctx.warn(
        (
            "Ultimate limit state of a rectangular section, no axial load. Cracks, deflection, anchorage, "
            "punching and seismic details are not checked. "
        )
        + _LAW
    )
    return out


@op(
    "timber_beam",
    (
        "b",
        "h",
        "L",
        "q",
        "F",
        "f_mk",
        "f_vk",
        "E",
        "k_mod",
        "gamma_M",
        "k_def",
        "q_service",
        "k_crit",
        "k_cr",
    ),
)
def _timber(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b, h, length = need(p, "b", "length"), need(p, "h", "length"), need(p, "L", "length")
    q, f = _opt(p, "q", "line_load", 0.0), _opt(p, "F", "force", 0.0)
    if not q and not f:
        raise _bad("Give q (design load along the beam) or F (at mid-span).")
    m, v = q * length**2 / 8 + f * length / 4, q * length / 2 + f / 2
    factor = need(p, "k_mod", None) / number(p, "gamma_M", None, 1.3)
    kh = min((0.15 / h) ** 0.2, 1.3) if h < 0.15 else 1.0
    fmd, fvd = need(p, "f_mk", "pressure") * factor * kh, need(p, "f_vk", "pressure") * factor
    s, t = 6 * m / (b * h * h), 1.5 * v / (number(p, "k_cr", None, 0.67) * b * h)
    kc = share(p, "k_crit", 1.0)
    out: dict[str, Any] = {
        "bending_stress": s,
        "shear_stress": t,
        "f_md": fmd,
        "f_vd": fvd,
        "bending_utilisation": s / (kc * fmd),
        "shear_utilisation": t / fvd,
    }
    text = (
        f"Bending {fmt_sig(100 * out['bending_utilisation'], 4)} %, shear "
        f"{fmt_sig(100 * out['shear_utilisation'], 4)} % of the resistance"
    )
    if p.get("E") is not None:
        e = need(p, "E", "pressure")
        qs = number(p, "q_service", "line_load", q) if q or p.get("q_service") is not None else 0.0
        i = b * h**3 / 12
        w = 5 * qs * length**4 / (384 * e * i) + f * length**3 / (48 * e * i)
        out |= {"deflection": w, "final_deflection": w * (1 + _opt(p, "k_def", None, 0.0))}
        out["span_over_deflection"] = length / out["final_deflection"]
        text += (
            f"; deflection {fmt_sig(out['final_deflection'] * 1e3)} mm "
            f"(L/{fmt_sig(out['span_over_deflection'], 3)})"
        )
        if p.get("q_service") is None:
            ctx.warn(
                "Deflection with the design load: give q_service (without partial factors) for the real one."
            )
    if max(out["bending_utilisation"], out["shear_utilisation"]) > 1:
        text += ": NOT enough"
    ctx.units = {k: "Pa" for k in ("bending_stress", "shear_stress", "f_md", "f_vd")} | {
        "deflection": "m",
        "final_deflection": "m",
    }
    ctx.formula = (
        "f_d = k_mod k_h f_k / gamma_M; 6 M / (b h^2) <= k_crit f_md; 1.5 V / (k_cr b h) <= f_vd; final "
        "deflection w (1 + k_def) (EN 1995-1-1, sawn timber)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Simply supported beam; support pressure, vibration, notches and fire are not checked. "
        + _LAW
    )
    return out


@op("stairs_ramp", ("height", "rise", "going", "run", "max_slope"))
def _stairs(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    h = need(p, "height", "length")
    if p.get("run") is not None or p.get("max_slope") is not None:
        out: dict[str, Any] = {}
        if p.get("run") is not None:
            slope = h / need(p, "run", "length")
            out |= {"slope": slope, "angle_deg": math.degrees(math.atan(slope))}
        if p.get("max_slope") is not None:
            out["run_needed"] = h / need(p, "max_slope", None)
        out["ramp_length"] = math.hypot(
            h, h / out["slope"] if "slope" in out else out["run_needed"]
        )
        if "slope" in out and "run_needed" in out:
            out["slope_allowed"] = out["slope"] <= need(p, "max_slope", None) * (1 + 1e-9)
            out["ramp_length_needed"] = math.hypot(h, out["run_needed"])
            if not out["slope_allowed"]:
                ctx.warn("The ramp is steeper than max_slope: it needs run_needed.")
        ctx.units = {"run_needed": "m", "ramp_length": "m", "ramp_length_needed": "m"}
        ctx.formula = "slope = height / run (0.08 is 8 %)"
        ctx.formatted = (
            (f"Slope {fmt_sig(100 * out['slope'], 4)} %. " if "slope" in out else "")
            + (f"Run needed {fmt_sig(out['run_needed'])} m. " if "run_needed" in out else "")
            + f"Length along the ramp {fmt_sig(out['ramp_length'])} m."
        )
        return out
    n = max(1, round(h / number(p, "rise", "length", 0.17)))
    r = h / n
    g = number(p, "going", "length", 0.63 - 2 * r)
    if g <= 0:
        raise _bad("With this rise there is no room for a tread.")
    blondel = 2 * r + g
    out = {
        "risers": n,
        "rise": r,
        "treads": n - 1,
        "going": g,
        "blondel": blondel,
        "run": g * (n - 1),
        "angle_deg": math.degrees(math.atan(r / g)),
    }
    ctx.units = {"rise": "m", "going": "m", "blondel": "m", "run": "m"}
    ctx.formula = "rise = height / number of risers; 2 rise + going = 0.62 to 0.64 m (Blondel); treads = risers - 1"
    ctx.formatted = (
        f"{n} risers of {fmt_sig(r * 1e3, 5)} mm, {n - 1} treads of {fmt_sig(g * 1e3, 5)} mm: run "
        f"{fmt_sig(out['run'])} m, 2 rise + going = {fmt_sig(blondel * 100, 4)} cm."
    )
    if not 0.6199 <= blondel <= 0.6401:
        ctx.warn("2 rise + going is outside 62 to 64 cm.")
    ctx.warn("Widths, landings, railings and largest rise come from the local building rules.")
    return out


@op(
    "facade_anchors",
    (
        "wind_pressure",
        "area",
        "height",
        "width",
        "spacing_x",
        "spacing_y",
        "anchor_capacity",
        "safety",
    ),
)
def _anchors(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    w, r = need(p, "wind_pressure", "pressure"), need(p, "anchor_capacity", "force")
    s = number(p, "safety", None, 1.5)
    area = r / (w * s)
    out: dict[str, Any] = {"area_per_anchor": area}
    text = f"One anchor for at most {fmt_sig(area, 4)} m2 of facade"
    if p.get("spacing_x") is not None:
        a = need(p, "spacing_x", "length") * need(p, "spacing_y", "length")
        out |= {"force_per_anchor": w * a, "safety": r / (w * a)}
        text += f"; with the given grid {fmt_sig(w * a)} N each, safety {fmt_sig(out['safety'], 4)}"
        if out["safety"] < s:
            ctx.warn("The grid of anchors is too wide for this wind.")
    if p.get("area") is not None or p.get("height") is not None:
        total = (
            need(p, "area", "area")
            if p.get("area") is not None
            else need(p, "height", "length") * need(p, "width", "length")
        )
        out["anchors"] = math.ceil(total / area - 1e-9)
        text += f"; {out['anchors']} anchors for {fmt_sig(total)} m2"
    ctx.units = {"area_per_anchor": "m2", "force_per_anchor": "N"}
    ctx.formula = "force = wind pressure x area of influence; area of an anchor = capacity / (pressure x safety)"
    ctx.formatted = text + "."
    ctx.warn(
        "Anchors at the edges carry more; the capacity in that wall comes from a pull-out test. "
        + _LAW
    )
    return out


@op("slope_stability", ("slope_deg", "phi_deg", "c", "gamma", "z", "water_ratio"))
def _slope(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b, phi = math.radians(_angle(p, "slope_deg", 90)), math.radians(_angle(p, "phi_deg", 60))
    if b == 0:
        raise _bad("params.slope_deg must be above 0.")
    c = _opt(p, "c", "pressure", 0.0)
    ru = _opt(p, "water_ratio", None, 0.0)
    if ru > 1:
        raise _bad(
            "params.water_ratio is the height of the water over that of the soil layer: 0 to 1."
        )
    g = need(p, "gamma", None)
    z = need(p, "z", "length")
    f = (c + (g - 9810.0 * ru) * z * math.cos(b) ** 2 * math.tan(phi)) / (
        g * z * math.sin(b) * math.cos(b)
    )
    ctx.formula = (
        "infinite slope: F = (c + (g - gw m) z cos^2(b) tan(phi)) / (g z sin(b) cos(b)), seepage along "
        "the slope"
    )
    ctx.formatted = f"Safety of the slope {fmt_sig(f, 4)}."
    ctx.warn(
        "A long, uniform slope sliding along a plane; a circular slip needs another method and a geologist."
    )
    return {"safety": f}
