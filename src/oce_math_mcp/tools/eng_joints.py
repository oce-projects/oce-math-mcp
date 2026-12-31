"""eng_calc: joints, springs and slings of a machine (D183).

Formulas: preloaded bolt with the elasticity of bolt and parts, VDI 2230 (cone of compression, load factor, embedding, tightening
torque, fatigue limit of rolled threads); groups of bolts and of fillet welds with an eccentric load (elastic, polar moment;
directional method of EN 1993-1-8 4.5.3.2); pins with two shear planes (EN 1993-1-8 3.13); disc springs of Almen and Laszlo
(DIN 2092); torsion and leaf springs; couplings and split hubs; legs of a lifting sling (EN 13414: 4 legs count as 3, at most
60 degrees from the vertical).
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need, qty
from .eng_design import number, op, sentence, share
from .eng_heads import _units  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_printed import _size  # pyright: ignore[reportPrivateUsage]
from .eng_tables import _GRADE, _WELD_STEEL  # pyright: ignore[reportPrivateUsage]

_G = 9.80665


def _rows(p: dict[str, Any], key: str, width: int, example: str) -> np.ndarray:
    raw = p.get(key)
    if (
        not isinstance(raw, list)
        or not raw
        or any(not isinstance(r, list) or len(r) != width for r in raw)
        or any(isinstance(x, bool) or not isinstance(x, int | float) for r in raw for x in r)
    ):
        raise _bad(f"params.{key}: a list of rows of {width} numbers, in metres.", example)
    rows = np.array(raw, dtype=float)
    if not np.all(np.isfinite(rows)):
        raise _bad(f"params.{key}: finite numbers.")
    if np.abs(rows).max() > 50:
        raise _bad(f"params.{key} is in metres: 0.05 for 50 mm.")
    return rows


def _signed(p: dict[str, Any], key: str, kind: str) -> float:
    return qty(p, key, kind, positive=False, default=0.0) or 0.0


# ------------------------------------------------------------------ preloaded bolt, VDI 2230


@op(
    "bolted_joint",
    (
        "size",
        "d",
        "P",
        "grade",
        "clamp_length",
        "shank_length",
        "tapped",
        "E_bolt",
        "E_parts",
        "head_d",
        "hole_d",
        "outer_d",
        "load_max",
        "load_min",
        "load_introduction",
        "clamp_force",
        "shear_force",
        "mu_slip",
        "embedding",
        "tightening_factor",
        "mu_thread",
        "mu_head",
        "preload",
        "use",
        "pressure_limit",
    ),
)
def _joint(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("size") is not None:
        d, pitch = _size(p)
    else:
        d, pitch = need(p, "d", "length"), need(p, "P", "length")
        if pitch >= d / 2:
            raise _bad("params.P, the pitch, is too large for this diameter.")
    grade = choice({"grade": str(p.get("grade", "8.8"))}, "grade", tuple(_GRADE))
    rp = _GRADE[grade][0] * 1e6
    lk = need(p, "clamp_length", "length")
    tapped = choice(p, "tapped", ("yes", "no"), "no") == "yes"
    eb, ep = number(p, "E_bolt", "pressure", 205e9), number(p, "E_parts", "pressure", 205e9)
    d2, d3 = d - 0.649519 * pitch, d - 1.226869 * pitch
    d0 = (d2 + d3) / 2
    a_n, a_3, a_0 = (math.pi / 4 * x * x for x in (d, d3, d0))
    dw, dh = number(p, "head_d", "length", 1.5 * d), number(p, "hole_d", "length", 1.1 * d)
    if not d < dh < dw:
        raise _bad("The hole is larger than the bolt and smaller than the bearing face (head_d).")
    outer = number(p, "outer_d", "length", 3 * dw)
    if outer < dw:
        raise _bad("params.outer_d, the width of the parts around the bolt, is at least head_d.")
    shank = _opt(p, "shank_length", "length", 0.0)
    if shank > lk:
        raise _bad("params.shank_length is at most clamp_length.")
    # bolt: head 0.5 d, shank, free thread, engaged thread 0.5 d, nut 0.4 d (0.33 d in a tapped part)
    nut = 0.33 * d / (ep * a_n) if tapped else 0.4 * d / (eb * a_n)
    soft_b = (0.5 * d / a_n + shank / a_n + (lk - shank) / a_3 + 0.5 * d / a_3) / eb + nut
    w = 2.0 if tapped else 1.0
    beta, y = lk / dw, outer / dw
    if tapped:
        tan = 0.348 + 0.013 * math.log(beta) + 0.193 * math.log(y)
    else:
        tan = 0.362 + 0.032 * math.log(beta / 2) + 0.153 * math.log(y)
    tan = max(tan, 0.1)
    full = dw + w * lk * tan  # diameter where the cone ends

    def cone(end: float) -> float:
        return math.log((dw + dh) * (end - dh) / ((dw - dh) * (end + dh)))

    if outer >= full:
        soft_p = 2 * cone(full) / (w * ep * math.pi * dh * tan)
    else:
        sleeve = 4 / (outer**2 - dh**2) * (lk - (outer - dw) / (w * tan))
        soft_p = (2 / (w * dh * tan) * cone(outer) + sleeve) / (ep * math.pi)
    n = share(p, "load_introduction", 0.5)
    phi = n * soft_p / (soft_b + soft_p)
    top, low = _signed(p, "load_max", "force"), _signed(p, "load_min", "force")
    if low > top:
        raise _bad("params.load_min is at most load_max.")
    keep = _opt(p, "clamp_force", "force", 0.0)
    shear = _opt(p, "shear_force", "force", 0.0)
    if shear:
        keep = max(keep, shear / need(p, "mu_slip", None))
    sink = number(p, "embedding", "length", 11e-6)
    loss = sink / (soft_b + soft_p)
    scatter = number(p, "tightening_factor", None, 1.6)
    if scatter < 1:
        raise _bad("params.tightening_factor is the largest preload over the smallest: 1 or more.")
    least = keep + (1 - phi) * max(top, 0.0) + loss
    most = scatter * least
    mg, mk = number(p, "mu_thread", None, 0.12), number(p, "mu_head", None, 0.12)
    use = share(p, "use", 0.9)
    twist = 1.5 * d2 / d0 * (pitch / (math.pi * d2) + 1.155 * mg)
    allowed = a_0 * use * rp / math.sqrt(1 + 3 * twist**2)
    given = qty(p, "preload", "force", need=False)
    preload = allowed if given is None else given
    rub = (dw + dh) / 2
    screw = preload * (0.16 * pitch + 0.58 * d2 * mg)
    torque = screw + preload * rub / 2 * mk
    in_bolt = preload + phi * max(top, 0.0)
    shear_t = screw / (math.pi / 16 * d0**3)
    red = math.sqrt((in_bolt / a_0) ** 2 + 3 * (0.5 * shear_t) ** 2)
    wave = phi * (top - low) / (2 * a_0)
    limit = 0.85 * (150 / (d * 1000) + 45) * 1e6
    face = in_bolt / (math.pi / 4 * (dw * dw - dh * dh))
    left = preload / scatter - loss - (1 - phi) * max(top, 0.0)
    out: dict[str, Any] = {
        "bolt_compliance": soft_b,
        "parts_compliance": soft_p,
        "load_factor": phi,
        "embedding_loss": loss,
        "preload_min_needed": least,
        "preload_max_needed": most,
        "preload_allowed": allowed,
        "preload": preload,
        "torque": torque,
        "clamp_force_left": left,
        "bolt_force_max": in_bolt,
        "stress_equivalent": red,
        "yield_safety": rp / red,
        "alternating_stress": wave,
        "fatigue_limit": limit,
        "fatigue_safety": limit / wave if wave > 0 else None,
        "head_pressure": face,
    }
    ok = most <= allowed * (1 + 1e-9) if given is None else left >= keep * (1 - 1e-9)
    ok = ok and red <= rp and wave <= limit
    if p.get("pressure_limit") is not None:
        ok = ok and face <= need(p, "pressure_limit", "pressure")
    out["ok"] = ok
    if left < 0:
        ctx.warn("The parts separate under the load: more preload, a larger or a better bolt.")
    if wave > limit:
        ctx.warn(
            "The bolt breaks by fatigue: a longer or thinner bolt, more preload, stiffer parts."
        )
    for key, text in (
        ("embedding", "11 um of embedding (3 joints, rough 10 to 40 um)"),
        ("tightening_factor", "tightening factor 1.6 (torque wrench)"),
        ("load_introduction", "load introduced at half thickness (n = 0.5, cautious for the bolt)"),
        ("mu_thread", "friction 0.12"),
    ):
        if p.get(key) is None:
            ctx.warn(f"Assumed: {text}.")
    ctx.warn(
        "Concentric load and clamping. A joint that people depend on needs the full VDI 2230 check and a test."
    )
    _units(
        ctx, out,
        N="embedding_loss preload_min_needed preload_max_needed preload_allowed preload clamp_force_left bolt_force_max",
        Pa="stress_equivalent alternating_stress fatigue_limit head_pressure", Nm="torque",
    )  # fmt: skip
    ctx.units = (ctx.units or {}) | {"bolt_compliance": "m/N", "parts_compliance": "m/N"}
    ctx.formula = (
        "VDI 2230: phi = n dP/(dS + dP); F_Z = f_Z/(dS + dP); F_Mmin = F_K + (1 - phi) F_A + F_Z; F_Mmax = alpha_A F_Mmin; "
        "F_Mzul = A0 0.9 Rp / sqrt(1 + 3 (1.5 d2/d0 (P/(pi d2) + 1.155 mu_G))^2); M_A = F_M (0.16 P + 0.58 d2 mu_G + "
        "D_km mu_K/2); "
        "sigma_a = phi (F_Ao - F_Au)/(2 A_S) <= 0.85 (150/d + 45) MPa"
    )
    ctx.formatted = sentence(
        [
            f"preload needed {fmt_sig(least / 1e3, 4)} to {fmt_sig(most / 1e3, 4)} kN, allowed {fmt_sig(allowed / 1e3, 4)} kN",
            f"tighten to {fmt_sig(preload / 1e3, 4)} kN with {fmt_sig(torque, 4)} N m",
            f"load factor {fmt_sig(phi, 3)}, {'good' if ok else 'NOT enough'}",
        ]
    )
    return out


# ------------------------------------------------------------------ groups of bolts and of welds


def _group_load(p: dict[str, Any], centre: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Forces and moments at the centre of the group: x and y in the plane, z out of it (tension positive)."""
    force = np.array([_signed(p, k, "force") for k in ("Fx", "Fy", "Fz")])
    at = np.array([_signed(p, k, "length") for k in ("x", "y", "z")])
    moment = np.array([_signed(p, k, "torque") for k in ("Mx", "My", "Mz")])
    if not force.any() and not moment.any():
        raise _bad(
            "Give the load: Fx, Fy (in the plane), Fz (pull), with its point x, y, z, or Mx, My, Mz."
        )
    arm = at - np.array([centre[0], centre[1], 0.0])
    total = moment + np.cross(arm, force)
    noise = 1e-12 * (
        np.abs(moment).max() + (np.abs(at).max() + np.abs(centre).max()) * np.abs(force).max()
    )
    return force, np.where(np.abs(total) <= noise, 0.0, total)


_LOAD = ("Fx", "Fy", "Fz", "x", "y", "z", "Mx", "My", "Mz")


@op("bolt_group", ("bolts", *_LOAD, "shear_resistance", "tension_resistance"))
def _bolts(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pts = _rows(
        p,
        "bolts",
        2,
        '{"bolts": [[0, 0], [0.08, 0], [0, 0.1], [0.08, 0.1]], "Fy": -10000, "x": 0.3}',
    )
    n = len(pts)
    centre = pts.mean(axis=0)
    force, moment = _group_load(p, centre)
    rel = pts - centre
    polar = float((rel**2).sum())
    if abs(moment[2]) > 0 and polar == 0:
        raise _bad("One bolt cannot hold a twisting moment.")
    turn = moment[2] / polar if polar else 0.0
    vx, vy = force[0] / n - turn * rel[:, 1], force[1] / n + turn * rel[:, 0]
    sxx, syy, sxy = (
        float((rel[:, 0] ** 2).sum()),
        float((rel[:, 1] ** 2).sum()),
        float((rel[:, 0] * rel[:, 1]).sum()),
    )
    # pull t = a + b x + c y with sum t y = Mx, sum t x = -My
    pull = np.full(n, force[2] / n)
    if abs(moment[0]) > 0 or abs(moment[1]) > 0:
        det = sxx * syy - sxy * sxy
        if det <= 1e-12 * max(sxx, syy, 1e-30) ** 2:
            if (abs(moment[1]) > 0 and sxx == 0) or (abs(moment[0]) > 0 and syy == 0) or sxy != 0:
                raise _bad("Bolts in one line cannot hold this bending moment.")
            pull = (
                pull
                + (rel[:, 1] * moment[0] / syy if syy else 0)
                - (rel[:, 0] * moment[1] / sxx if sxx else 0)
            )
        else:
            b, c = np.linalg.solve([[sxx, sxy], [sxy, syy]], [-moment[1], moment[0]])
            pull = pull + b * rel[:, 0] + c * rel[:, 1]
    shear = np.hypot(vx, vy)
    out: dict[str, Any] = {
        "centre": centre.tolist(),
        "shear_forces": shear.tolist(),
        "tension_forces": pull.tolist(),
        "shear_max": float(shear.max()),
        "tension_max": max(float(pull.max()), 0.0),
        "worst_bolt": int(np.argmax(shear)) + 1,
        "twisting_moment": float(moment[2]),
    }
    if p.get("shear_resistance") is not None or p.get("tension_resistance") is not None:
        rv = (
            need(p, "shear_resistance", "force")
            if shear.max() > 0 or p.get("shear_resistance") is not None
            else 1.0
        )
        rt = need(p, "tension_resistance", "force") if pull.max() > 0 else 1.0
        t = np.maximum(pull, 0)
        each = np.maximum(np.maximum(shear / rv + t / (1.4 * rt), t / rt), shear / rv)
        out |= {"utilisation": float(each.max()), "worst_bolt": int(np.argmax(each)) + 1}
        out["ok"] = out["utilisation"] <= 1
    ctx.units = {
        "centre": "m",
        "shear_forces": "N",
        "tension_forces": "N",
        "shear_max": "N",
        "tension_max": "N",
    }
    ctx.units["twisting_moment"] = "N*m"
    ctx.formula = "V_i = F/n + M_z r_i / sum(r^2); T_i = F_z/n + M y_i / sum(y^2); V/V_Rd + T/(1.4 T_Rd) <= 1 (EN 1993-1-8)"
    ctx.formatted = (
        f"Worst bolt {out['worst_bolt']}: at most {fmt_sig(out['shear_max'] / 1e3, 4)} kN of shear and "
        f"{fmt_sig(out['tension_max'] / 1e3, 4)} kN of pull in a bolt"
        + (f", used at {fmt_sig(100 * out['utilisation'], 3)} %." if "utilisation" in out else ".")
    )
    ctx.warn(
        "Rigid plate, equal bolts, elastic. The bending turns about the centre of the group; prying of a thin "
        "plate is not counted."
    )
    return out


@op("weld_group", ("welds", "a", *_LOAD, "steel", "fu", "beta_w", "gamma_M2"))
def _welds(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = _rows(
        p,
        "welds",
        4,
        '{"welds": [[0, 0, 0, 0.1], [0.08, 0, 0.08, 0.1]], "a": 0.004, "Fy": -5000, "x": 0.2}',
    )
    a = need(p, "a", "length")
    start, end = raw[:, :2], raw[:, 2:]
    along = end - start
    length = np.hypot(along[:, 0], along[:, 1])
    if length.min() <= 0:
        raise _bad("params.welds: every row is [x1, y1, x2, y2] with two different points.")
    if length.min() < max(6 * a, 0.03):
        ctx.warn("A weld shorter than 30 mm or 6 throats does not count (EN 1993-1-8).")
    mid, total = (start + end) / 2, float(length.sum())
    centre = (mid * length[:, None]).sum(axis=0) / total
    force, moment = _group_load(p, centre)
    rel = mid - centre
    own = length**3 / 12 * (along / length[:, None]).T ** 2
    ixx = float((length * rel[:, 1] ** 2 + own[1]).sum())  # sum of y^2 dl
    iyy = float((length * rel[:, 0] ** 2 + own[0]).sum())
    ixy = float((length * rel[:, 0] * rel[:, 1] + length * along[:, 0] * along[:, 1] / 12).sum())
    polar = ixx + iyy
    bend = np.zeros(2)
    if abs(moment[0]) > 0 or abs(moment[1]) > 0:
        det = ixx * iyy - ixy * ixy
        if det <= 1e-12 * polar**2:
            raise _bad(
                "Welds in one line cannot hold this bending moment here: add a weld apart from the line."
            )
        bend = np.linalg.solve([[iyy, ixy], [ixy, ixx]], [-moment[1], moment[0]])
    worst: tuple[float, ...] = (-1.0, 0, 0, 0, 0, 0, 0)
    fu, bw = _weld_steel(p)
    gm = number(p, "gamma_M2", None, 1.25)
    for i in range(len(raw)):
        t = along[i] / length[i]
        for point in (start[i], end[i]):
            r = point - centre
            qx = force[0] / total - moment[2] / polar * r[1]
            qy = force[1] / total + moment[2] / polar * r[0]
            qz = force[2] / total + float(bend @ r)
            par, side = qx * t[0] + qy * t[1], abs(-qx * t[1] + qy * t[0])
            # the throat is at 45 degrees; the side of the weld is not known: the worse sign
            for sign in (1, -1):
                normal, across = (
                    abs(side + sign * abs(qz)) / math.sqrt(2) / a,
                    abs(side - sign * abs(qz)) / math.sqrt(2) / a,
                )
                eq = math.sqrt(normal**2 + 3 * (across**2 + (par / a) ** 2))
                used = max(eq * bw * gm / fu, normal * gm / (0.9 * fu))
                if used > worst[0]:
                    worst = (
                        used,
                        eq,
                        normal,
                        across,
                        abs(par) / a,
                        i + 1,
                        math.sqrt(qx * qx + qy * qy + qz * qz),
                    )
    out: dict[str, Any] = {
        "utilisation": worst[0],
        "ok": worst[0] <= 1,
        "stress_equivalent": worst[1],
        "sigma_perp": worst[2],
        "tau_perp": worst[3],
        "tau_par": worst[4],
        "worst_weld": worst[5],
        "force_per_length": worst[6],
        "throat_needed": a * worst[0],
        "centre": centre.tolist(),
        "length": total,
        "twisting_moment": float(moment[2]),
    }
    _units(
        ctx,
        out,
        m="throat_needed centre length",
        Pa="stress_equivalent sigma_perp tau_perp tau_par",
        Nperm="force_per_length",
        Nm="twisting_moment",
    )
    ctx.formula = (
        "q = F/L + M r/I_p per length of weld; sqrt(s_perp^2 + 3 (t_perp^2 + t_par^2)) <= fu/(beta_w gamma_M2), s_perp <= 0.9 "
        "fu/gamma_M2 (EN 1993-1-8 4.5.3.2)"
    )
    ctx.formatted = (
        f"Worst point on weld {worst[5]}: {fmt_sig(worst[1] / 1e6, 4)} MPa, used at {fmt_sig(100 * worst[0], 3)} %; throat "
        f"needed {fmt_sig(out['throat_needed'] * 1e3, 3)} mm."
    )
    ctx.warn(
        "Fillet welds, static load, elastic. For changing loads check fatigue with fatigue_life; a qualified "
        "welder makes them."
    )
    return out


def _weld_steel(p: dict[str, Any]) -> tuple[float, float]:
    if p.get("fu") is not None:
        return need(p, "fu", "pressure"), number(p, "beta_w", None, 0.9)
    thin, _, beta = _WELD_STEEL[choice(p, "steel", tuple(_WELD_STEEL), "S235")]
    return thin * 1e6, beta


# ------------------------------------------------------------------ pins


@op(
    "pin_joint",
    (
        "F",
        "d",
        "t_middle",
        "t_outer",
        "gap",
        "fy_pin",
        "fu_pin",
        "fy_plate",
        "planes",
        "replaceable",
        "hole_d",
        "gamma_M0",
        "gamma_M2",
    ),
)
def _pin(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f, b, a = need(p, "F", "force"), need(p, "t_middle", "length"), need(p, "t_outer", "length")
    gap = _opt(p, "gap", "length", 0.0)
    planes = _count(p, "planes", 2)
    if planes not in (1, 2):
        raise _bad("params.planes is 1 or 2.")
    fyp, fup, fy = (
        need(p, "fy_pin", "pressure"),
        need(p, "fu_pin", "pressure"),
        need(p, "fy_plate", "pressure"),
    )
    g0, g2 = number(p, "gamma_M0", None, 1.0), number(p, "gamma_M2", None, 1.25)
    weak = min(fy, fyp)
    # two planes: beam on the outer plates; one plane: the load passes with an arm of half the two plates
    moment = f / 8 * (b + 4 * gap + 2 * a) if planes == 2 else f * (a + b + 2 * gap) / 4

    def use(d: float) -> tuple[float, float, float, float]:
        shear = f / planes / (0.6 * math.pi / 4 * d * d * fup / g2)
        crush = f / (1.5 * d * weak / g0 * (min(2 * a, b) if planes == 2 else min(a, b)))
        bend = moment / (1.5 * math.pi * d**3 / 32 * fyp / g0)
        return shear, crush, bend, bend * bend + shear * shear

    lo, hi = 1e-6, 10.0
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        lo, hi = (lo, mid) if max(use(mid)) <= 1 else (mid, hi)
    out: dict[str, Any] = {"d_needed": hi, "pin_moment": moment}
    text = f"Pin of at least {fmt_sig(hi * 1e3, 4)} mm"
    if p.get("d") is not None:
        d = need(p, "d", "length")
        shear, crush, bend, both = use(d)
        hole = number(p, "hole_d", "length", 1.02 * d)
        out |= {
            "shear_stress": f / planes / (math.pi / 4 * d * d),
            "bearing_pressure": f / (d * (min(2 * a, b) if planes == 2 else min(a, b))),
            "bending_stress": moment * 32 / (math.pi * d**3),
            "shear_use": shear,
            "bearing_use": crush,
            "bending_use": bend,
            "combined_use": both,
            "ok": max(shear, crush, bend, both) <= 1,
        }
        if planes == 2:
            t = min(2 * a, b)
            out["edge_ahead"] = f * g0 / (2 * t * fy) + 2 * hole / 3
            out["edge_beside"] = f * g0 / (2 * t * fy) + hole / 3
            ctx.warn(
                "edge_ahead and edge_beside: least steel from the edge of the hole, along and across the pull."
            )
        if choice(p, "replaceable", ("yes", "no"), "no") == "yes":
            out["wear_use"] = out["bearing_pressure"] / (0.6 * weak / g0)
            out["ok"] = out["ok"] and out["wear_use"] <= 1
        text = (
            f"Pin of {fmt_sig(d * 1e3, 4)} mm used at {fmt_sig(100 * max(shear, crush, bend, both), 3)} %; at "
            f"least {fmt_sig(hi * 1e3, 4)} mm"
        )
    if planes == 1:
        ctx.warn("One shear plane: the pin also tilts, keep the plates from moving apart.")
    _units(
        ctx,
        out,
        m="d_needed edge_ahead edge_beside",
        Pa="shear_stress bearing_pressure bending_stress",
        Nm="pin_moment",
    )
    ctx.formula = (
        "M = F/8 (b + 4c + 2a); 0.6 A fup/gamma_M2 each plane; 1.5 t d fy/gamma_M0; 1.5 W fyp/gamma_M0; (M/M_Rd)^2 + "
        "(V/V_Rd)^2 <= 1 (EN 1993-1-8 3.13)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Static load. A pin that turns under load is limited by the pressure of its bushing: see bushing_wear."
    )
    return out


# ------------------------------------------------------------------ springs


@op(
    "disc_spring",
    (
        "D_o",
        "D_i",
        "t",
        "h0",
        "E",
        "nu",
        "deflection",
        "F",
        "parallel",
        "series",
        "friction",
        "stress_limit",
    ),
)
def _disc(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    de, di = need(p, "D_o", "length"), need(p, "D_i", "length")
    t, h0 = need(p, "t", "length"), need(p, "h0", "length")
    if not (di < de and t < de / 5):
        raise _bad("D_i is below D_o, and the thickness t is thin against them.")
    e, nu = number(p, "E", "pressure", 206e9), number(p, "nu", None, 0.3)
    par, ser = _count(p, "parallel", 1), _count(p, "series", 1)
    rub = _opt(p, "friction", None, 0.0)
    delta = de / di
    ln = math.log(delta)
    k1 = ((delta - 1) / delta) ** 2 / ((delta + 1) / (delta - 1) - 2 / ln) / math.pi
    k2 = 6 / math.pi * ((delta - 1) / ln - 1) / ln
    k3 = 3 / math.pi * (delta - 1) / ln
    base = 4 * e / (1 - nu * nu)

    def load(s: float) -> float:
        return (
            base * t**4 / (k1 * de * de) * s / t * ((h0 / t - s / t) * (h0 / t - s / (2 * t)) + 1)
        )

    def rate(s: float) -> float:
        return (
            base
            * t**3
            / (k1 * de * de)
            * ((h0 / t) ** 2 - 3 * h0 * s / t**2 + 1.5 * (s / t) ** 2 + 1)
        )

    factor = par / (1 - rub * (par - 1)) if rub * (par - 1) < 1 else math.inf
    if not math.isfinite(factor):
        raise _bad("params.friction: about 0.02 for one pair of faces.")
    if (p.get("deflection") is None) == (p.get("F") is None):
        raise _bad("Give deflection (of the whole stack) or F.")
    if p.get("deflection") is not None:
        s = need(p, "deflection", "length") / ser
    else:
        want = need(p, "F", "force") / factor
        grid = np.linspace(0, h0, 2001)
        values = np.array([load(x) for x in grid])
        over = np.nonzero(values >= want)[0]
        if not len(over):
            raise _bad(
                f"This disc gives at most {values.max() * factor:.4g} N: a thicker one, or more in parallel."
            )
        k = int(over[0])
        lo, hi = float(grid[max(k - 1, 0)]), float(grid[k])
        for _ in range(100):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if load(mid) < want else (lo, mid)
        s = hi
    if s > h0 * (1 + 1e-9):
        raise _bad(f"A disc bends at most h0: {h0 * ser * 1e3:.4g} mm for the stack.")
    root = base * t * t / (k1 * de * de) * s / t
    one = -root * (k2 * (h0 / t - s / (2 * t)) + k3)
    two = -root * (k2 * (h0 / t - s / (2 * t)) - k3)
    three = root / delta * ((2 * k3 - k2) * (h0 / t - s / (2 * t)) + k3)
    four = root / delta * ((2 * k3 - k2) * (h0 / t - s / (2 * t)) - k3)
    out: dict[str, Any] = {
        "force": load(s) * factor,
        "deflection": s * ser,
        "stiffness": rate(s) * par / ser,
        "force_flat": load(h0) * factor,
        "share_of_flat": s / h0,
        "stress_1": one,
        "stress_2": two,
        "stress_3": three,
        "stress_4": four,
        "stack_height": ser * (h0 + t + (par - 1) * t),
        "energy": base
        * t**5
        / (2 * k1 * de * de)
        * (s / t) ** 2
        * ((h0 / t - s / (2 * t)) ** 2 + 1)
        * par
        * ser,
    }
    if p.get("stress_limit") is not None:
        out["ok"] = max(abs(one), two, three) <= need(p, "stress_limit", "pressure")
    if s > 0.75 * h0 * (1 + 1e-9):
        ctx.warn(
            "Beyond 75 % of h0 the discs touch at the edges and the force rises above this formula."
        )
    if h0 / t > 1.4:
        ctx.warn("h0/t above 1.4: the disc can snap through.")
    if ser > 1 and ser * (h0 + t) > 3 * de:
        ctx.warn("A stack higher than 3 outer diameters leans: use a guide.")
    _units(
        ctx,
        out,
        N="force force_flat",
        m="deflection stack_height",
        Pa="stress_1 stress_2 stress_3 stress_4",
        Nperm="stiffness",
        J="energy",
    )
    ctx.formula = (
        "Almen-Laszlo (DIN 2092): F = 4E/(1 - nu^2) t^4/(K1 De^2) s/t ((h0/t - s/t)(h0/t - s/2t) + 1); stresses at "
        "the inner top (1), "
        "inner bottom (2), outer bottom (3), outer top (4) edge"
    )
    ctx.formatted = (
        f"{fmt_sig(out['force'], 5)} N at {fmt_sig(s * ser * 1e3, 4)} mm ({fmt_sig(100 * s / h0, 3)} % of flat), stiffness "
        f"{fmt_sig(out['stiffness'] / 1e3, 4)} N/mm, largest stress {fmt_sig(max(abs(one), two, three) / 1e6, 4)} MPa."
    )
    ctx.warn(
        "Discs without contact flats. For changing loads preload to at least 15 to 20 % of h0 and check stress_2 "
        "and stress_3."
    )
    return out


@op(
    "torsion_spring",
    (
        "kind",
        "d",
        "D",
        "N",
        "torque",
        "angle_deg",
        "arm_1",
        "arm_2",
        "E",
        "L",
        "b",
        "t",
        "leaves",
        "full_leaves",
        "F",
        "stress_limit",
    ),
)
def _torsion(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    e = number(p, "E", "pressure", 206e9)
    out: dict[str, Any]
    if choice(p, "kind", ("helical", "leaf"), "helical") == "helical":
        d, big, turns = need(p, "d", "length"), need(p, "D", "length"), need(p, "N", None)
        index = big / d
        if index <= 1.5:
            raise _bad("params.D, the mean diameter of the coil, is several times the wire.")
        arms = (_opt(p, "arm_1", "length", 0.0) + _opt(p, "arm_2", "length", 0.0)) / (
            3 * math.pi * big
        )
        active = turns + arms
        rate = e * d**4 / (64 * big * active)  # N m each radian
        if (p.get("torque") is None) == (p.get("angle_deg") is None):
            raise _bad("Give torque or angle_deg.")
        torque = (
            need(p, "torque", "torque")
            if p.get("torque") is not None
            else rate * math.radians(need(p, "angle_deg", None))
        )
        angle = torque / rate
        inner = (4 * index**2 - index - 1) / (4 * index * (index - 1))
        stress = inner * 32 * torque / (math.pi * d**3)
        out = {
            "torque": torque,
            "angle_deg": math.degrees(angle),
            "rate_per_degree": rate * math.pi / 180,
            "active_turns": active,
            "stress": stress,
            "inner_diameter_loaded": big * turns / (turns + angle / (2 * math.pi)) - d,
            "length_loaded": d * (turns + 1 + angle / (2 * math.pi)),
        }
        ctx.formula = (
            "k = E d^4 / (64 D N_a), N_a = N + (l1 + l2)/(3 pi D); sigma = K_i 32 T/(pi d^3), K_i = (4C^2 - "
            "C - 1)/(4C(C - 1))"
        )
        text = f"{fmt_sig(torque, 4)} N m at {fmt_sig(out['angle_deg'], 4)} deg, stress {fmt_sig(stress / 1e6, 4)} MPa"
        ctx.warn("Load it so that the coil closes. Leave 10 % of play between coil and mandrel.")
    else:
        length, b, t = need(p, "L", "length"), need(p, "b", "length"), need(p, "t", "length")
        n, whole = _count(p, "leaves", 1), _count(p, "full_leaves", 1)
        if whole > n:
            raise _bad("params.full_leaves is at most leaves.")
        f = need(p, "F", "force")
        # triangle of leaves with some of full length: 1 for a rectangle (all full), 1.5 for a triangle
        q = whole / n
        shape = 1.5 if q < 1e-9 else 3 * _trapezoid(q)
        stress = 6 * f * length / (n * b * t * t)
        sag = shape * 4 * f * length**3 / (e * n * b * t**3)
        out = {"force": f, "deflection": sag, "stiffness": f / sag, "stress": stress}
        ctx.formula = (
            "sigma = 6 F L/(n b t^2); f = K 4 F L^3/(E n b t^3), K from 1 (all leaves full) to 1.5 "
            "(triangle); L from clamp to load"
        )
        text = f"{fmt_sig(sag * 1e3, 4)} mm with {fmt_sig(f, 4)} N, stress {fmt_sig(stress / 1e6, 4)} MPa"
        ctx.warn(
            "L is one arm, from the clamp to the load; a car spring held in the middle has two arms with half "
            "the load each."
        )
    if p.get("stress_limit") is not None:
        out["ok"] = out["stress"] <= need(p, "stress_limit", "pressure")
    ctx.units = {
        "torque": "N*m",
        "angle_deg": "deg",
        "rate_per_degree": "N*m/deg",
        "stress": "Pa",
        "force": "N",
    }
    ctx.units |= {
        "inner_diameter_loaded": "m",
        "length_loaded": "m",
        "deflection": "m",
        "stiffness": "N/m",
    }
    ctx.units = {k: u for k, u in ctx.units.items() if k in out}
    ctx.formatted = text[0].upper() + text[1:] + "."
    return out


def _trapezoid(q: float) -> float:
    """Integral of x^2 / (q + (1 - q) x) from 0 to 1: a cantilever whose width grows from q at the load to 1."""
    if q > 1 - 1e-6:
        return 1 / 3
    k = 1 - q
    return 1 / (2 * k) - q / k**2 + q * q / k**3 * math.log(1 / q)


# ------------------------------------------------------------------ couplings and hubs


@op(
    "shaft_coupling",
    (
        "kind",
        "torque",
        "peak_torque",
        "service_factor",
        "stiffness",
        "J_motor",
        "J_load",
        "ratio",
        "excitation",
        "rated_torque",
        "d",
        "mu",
        "screws",
        "screw_force",
        "size",
        "grade",
        "screw_use",
        "length",
        "safety",
    ),
)
def _coupling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    torque = need(p, "torque", "torque")
    out: dict[str, Any] = {}
    if choice(p, "kind", ("elastic", "clamp"), "elastic") == "clamp":
        d, mu, n = need(p, "d", "length"), number(p, "mu", None, 0.12), _count(p, "screws")
        if (p.get("screw_force") is None) == (p.get("size") is None):
            raise _bad("Give screw_force, or size and grade of the screws.")
        if p.get("screw_force") is not None:
            each = need(p, "screw_force", "force")
        else:
            major, pitch = _size(p)
            grade = choice({"grade": str(p.get("grade", "8.8"))}, "grade", tuple(_GRADE))
            stress_area = math.pi / 4 * (major - 0.938194 * pitch) ** 2
            each = share(p, "screw_use", 0.6) * _GRADE[grade][0] * 1e6 * stress_area
        # the hub pulls like a hoop: from 2 (stiff halves, two lines of contact) to pi (even pressure)
        holds = 2 * mu * n * each * d / 2
        safe = number(p, "safety", None, 2.0)
        out = {
            "screw_force": each,
            "torque_slip": holds,
            "torque_slip_even": holds * math.pi / 2,
            "slip_safety": holds / torque,
            "screw_force_needed": safe * torque / (mu * n * d),
            "ok": holds >= safe * torque,
        }
        if p.get("length") is not None:
            out["pressure"] = 2 * n * each / (d * need(p, "length", "length"))
        text = f"It slips at {fmt_sig(holds, 4)} N m, {fmt_sig(holds / torque, 3)} times the torque"
        ctx.formula = (
            "T = mu n F d (stiff halves), pi/2 times more with an even pressure; p = 2 n F/(d L)"
        )
        ctx.warn(
            "n counts the screws that cross one slit. Dry clean steel 0.12 to 0.15, oil 0.08. Two slits: the "
            "screws of one side only."
        )
    else:
        factor = number(p, "service_factor", None, 1.5)
        top = number(p, "peak_torque", "torque", torque)
        choose = max(torque * factor, top)
        out = {"torque_to_choose": choose}
        text = f"Choose a coupling of at least {fmt_sig(choose, 4)} N m"
        if p.get("rated_torque") is not None:
            out["ok"] = need(p, "rated_torque", "torque") >= choose
        if p.get("stiffness") is not None:
            k = need(p, "stiffness", None)  # N m/rad
            j1, j2 = need(p, "J_motor", "mass_moment"), need(p, "J_load", "mass_moment")
            j2 /= number(p, "ratio", None, 1.0) ** 2
            f = math.sqrt(k * (1 / j1 + 1 / j2)) / (2 * math.pi)
            out |= {
                "frequency": f,
                "locked_frequency": math.sqrt(k / j2) / (2 * math.pi),
                "twist_deg": math.degrees(torque / k),
            }
            text += f"; the shafts swing at {fmt_sig(f, 4)} Hz"
            if p.get("excitation") is not None:
                ex = need(p, "excitation", "frequency")
                out["frequency_ratio"] = ex / f
                if 0.7 < ex / f < 1.4:
                    ctx.warn(
                        "The excitation is near the natural frequency: a softer or a stiffer coupling."
                    )
        ctx.formula = "T_K = max(T S, T_peak); f = 1/(2 pi) sqrt(k (1/J1 + 1/J2)), J2 seen from the motor J2/i^2"
        ctx.warn(
            "Service factor 1.5 when missing: 1 for even loads, 2 and more for shocks. The misalignment allowed "
            "is in the catalogue."
        )
    ctx.units = {k: "N*m" for k in ("torque_slip", "torque_slip_even", "torque_to_choose")}
    ctx.units |= {
        "screw_force": "N",
        "screw_force_needed": "N",
        "pressure": "Pa",
        "frequency": "Hz",
        "locked_frequency": "Hz",
        "twist_deg": "deg",
    }
    ctx.units = {k: u for k, u in ctx.units.items() if k in out}
    ctx.formatted = text + "."
    return out


# ------------------------------------------------------------------ lifting slings


@op(
    "sling_load",
    ("mass", "legs", "angle_deg", "dynamic", "hitch", "leg_length", "spread", "wll", "offset"),
)
def _sling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mass, legs = need(p, "mass", "mass"), _count(p, "legs", 2)
    if legs > 4:
        raise _bad("params.legs: 1 to 4 legs on one hook.")
    if p.get("leg_length") is not None:
        ratio = need(p, "spread", "length") / 2 / need(p, "leg_length", "length")
        if ratio >= 1:
            raise _bad("params.spread, between two opposite points, is shorter than two legs.")
        angle = math.degrees(math.asin(ratio))
    else:
        angle = _opt(p, "angle_deg", None, 0.0)
    if legs == 1 and angle > 0:
        raise _bad("One leg hangs straight: no angle.")
    if angle > 60 + 1e-9:
        raise _bad(
            "params.angle_deg, from the vertical, is at most 60: beyond it the force grows without limit. Longer legs."
        )
    kick = number(p, "dynamic", None, 1.0)
    if kick < 1:
        raise _bad("params.dynamic is 1 or more.")
    count = min(legs, 3)  # the fourth leg may be slack
    side = _opt(p, "offset", None, 0.0)
    if not 0 <= side < 0.5 or (side and legs != 2):
        raise _bad(
            "params.offset, for 2 legs: distance of the centre of mass from the middle over the spread, below 0.5."
        )
    part = max(1 / count, 0.5 + side if legs == 2 else 0.0)
    weight = mass * _G * kick
    pull = weight * part / math.cos(math.radians(angle))
    hitch = {"straight": 1.0, "choke": 0.8, "basket": 2.0}[
        choice(p, "hitch", ("straight", "choke", "basket"), "straight")
    ]
    out: dict[str, Any] = {
        "leg_force": pull,
        "angle_deg": angle,
        "horizontal_force": weight * part * math.tan(math.radians(angle)),
        "wll_needed": pull / _G / hitch,
        "legs_counted": count,
    }
    text = f"{fmt_sig(pull / 1e3, 4)} kN in a leg: working load limit of at least {fmt_sig(out['wll_needed'], 4)} kg"
    if p.get("wll") is not None:
        out["ok"] = need(p, "wll", "mass") >= out["wll_needed"] * (1 - 1e-9)
        text += ", good" if out["ok"] else ", NOT enough"
    if angle > 45:
        ctx.warn(
            "Above 45 degrees from the vertical the makers lower the limit: read the plate for 45 to 60."
        )
    ctx.warn(
        "Working load limits already hold the safety factor. Shackles, hooks and eye bolts need the same limit; "
        "a trained person lifts."
    )
    ctx.units = {"leg_force": "N", "angle_deg": "deg", "horizontal_force": "N", "wll_needed": "kg"}
    ctx.formula = "F = m g k share / cos(beta), beta from the vertical; 4 legs count as 3; choke 0.8, basket 2"
    ctx.formatted = text + "."
    return out
