"""eng_calc: suspensions, gear ratios, trailers, wings, stability of aircraft, engine and propeller (D189).

Formulas: spring at the wheel through the motion ratio; tractive force through the ratios of a gearbox against the road; loads on
the hook of a trailer and the D value; lift along a wing by Schrenk, manoeuvres and gusts of CS-23; neutral point with the tail;
propeller power that grows with the cube of its speed against the curve of the engine.
"""

from __future__ import annotations

import itertools
import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import fmt_sig, need, qty
from .eng_design import number, op, sentence, share, table
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_structures import _values  # pyright: ignore[reportPrivateUsage]

_G = 9.80665


# ------------------------------------------------------------------ on the road


@op(
    "vehicle_suspension",
    (
        "sprung_mass",
        "motion_ratio",
        "k_spring",
        "frequency",
        "sag",
        "damping_ratio",
        "travel",
        "tyre_stiffness",
        "unsprung_mass",
        "preload",
        "deceleration",
        "mass",
        "cg_height",
        "wheelbase",
        "anti_dive",
        "wheels",
    ),
)
def _suspension(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, mr = need(p, "sprung_mass", "mass"), number(p, "motion_ratio", None, 1.0)
    if not 0.2 <= mr <= 2:
        raise _bad(
            "params.motion_ratio is the travel of the spring over the travel of the wheel, 0.4 to 1 in most cases."
        )
    load = m * _G
    preload = _opt(p, "preload", "force", 0.0)  # of the spring, wheel hanging
    if p.get("k_spring") is not None:
        wheel = need(p, "k_spring", "stiffness") * mr**2
    elif p.get("frequency") is not None:
        wheel = m * (2 * math.pi * need(p, "frequency", "frequency")) ** 2
    else:
        wheel = (load - preload * mr) / need(p, "sag", "length")
        if wheel <= 0:
            raise _bad("params.preload already carries the whole load: no sag.")
    sag = (load - preload * mr) / wheel
    freq = math.sqrt(wheel / m) / (2 * math.pi)
    zeta = number(p, "damping_ratio", None, 0.3)
    damp = 2 * zeta * math.sqrt(wheel * m)
    out: dict[str, Any] = {
        "k_spring": wheel / mr**2,
        "wheel_rate": wheel,
        "sag": sag,
        "frequency": freq,
        "c_wheel": damp,
        "c_damper": damp / mr**2,
    }
    text = [
        f"spring of {fmt_sig(wheel / mr**2 / 1e3, 4)} N/mm, {fmt_sig(freq, 3)} Hz, sag {fmt_sig(sag * 1e3, 4)} mm",
        f"damper {fmt_sig(damp / mr**2, 4)} N s/m",
    ]
    if sag < 0:
        ctx.warn("Too much preload: the wheel hangs at its stop under the load.")
    if p.get("travel") is not None:
        travel = need(p, "travel", "length")
        out |= {
            "sag_share": sag / travel,
            "bump_left": travel - sag,
            "load_at_stop": (preload * mr + wheel * travel) / load,
        }
        text.append(
            f"sag {fmt_sig(100 * sag / travel, 3)} % of the travel, the stop at {fmt_sig(out['load_at_stop'], 3)} times the load"
        )
        if not 0.2 <= sag / travel <= 0.4:
            ctx.warn("The sag is usually 25 to 35 % of the travel.")
    if p.get("tyre_stiffness") is not None:
        kt = need(p, "tyre_stiffness", "stiffness")
        ride = wheel * kt / (wheel + kt)
        out |= {"ride_rate": ride, "ride_frequency": math.sqrt(ride / m) / (2 * math.pi)}
        if p.get("unsprung_mass") is not None:
            out["wheel_hop"] = math.sqrt((wheel + kt) / need(p, "unsprung_mass", "mass")) / (
                2 * math.pi
            )
    if p.get("deceleration") is not None:
        a, whole = need(p, "deceleration", "acceleration"), need(p, "mass", "mass")
        move = (
            whole
            * a
            * need(p, "cg_height", "length")
            / need(p, "wheelbase", "length")
            / _count(p, "wheels", 2)
        )
        dive = move / wheel * (1 - _opt(p, "anti_dive", None, 0.0))
        out |= {"load_transfer": move, "dive": dive}
        text.append(f"in braking the front sinks by {fmt_sig(dive * 1e3, 3)} mm")
        if p.get("travel") is not None and sag + dive > need(p, "travel", "length"):
            ctx.warn(
                "In braking it hits the stop: a stiffer spring, more travel or a progressive one."
            )
    _set(
        ctx,
        out,
        {
            "k_spring wheel_rate ride_rate": "N/m",
            "sag bump_left dive": "m",
            "frequency ride_frequency wheel_hop": "Hz",
            "c_wheel c_damper": "N*s/m",
            "load_transfer": "N",
        },
    )
    ctx.formula = (
        "k_wheel = k MR^2; f = sqrt(k/m)/(2 pi); c = 2 zeta sqrt(k m), at the damper c/MR^2; dive = m a "
        "h/(L n k) (1 - anti-dive)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "sprung_mass is the share on one wheel. Usual frequencies: cars 1 to 1.5 Hz, motorcycles 1.5 to 2.5, racing "
        "above 2.5. Damping 0.2 to 0.4 on the road."
    )
    return out


@op(
    "gear_ratios",
    (
        "torque_curve",
        "ratios",
        "final",
        "wheel_radius",
        "efficiency",
        "mass",
        "cd_area",
        "crr",
        "air_density",
        "grade",
        "gears",
        "first",
        "last",
        "primary",
        "clutch",
    ),
)
def _gears(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = (
        '{"torque_curve": [[3000, 8], [6000, 10], [9000, 9], [10500, 6]], "ratios": [2.8, 1.8, 1.3, 1.0], '
        '"final": 3, "primary": 3.4, "wheel_radius": 0.3, "mass": 180, "cd_area": 0.5}'
    )
    curve = table(p, "torque_curve", (None, "torque"), example)
    n, t = np.array([r[0] for r in curve]), np.array([r[1] for r in curve])
    if len(n) < 3 or np.any(np.diff(n) <= 0) or n[0] <= 0:
        raise _bad(
            "params.torque_curve: at least 3 rows [rpm, N m] with speeds that grow.", example
        )
    if p.get("ratios") is not None:
        ratios = _values(p, "ratios", None)
    else:
        many, first, last = _count(p, "gears"), need(p, "first", None), need(p, "last", None)
        if many < 2 or first <= last:
            raise _bad(
                "params.gears is 2 or more, and first is the shortest gear, larger than last."
            )
        # steps that shrink towards the last gear, as in most gearboxes
        whole, drop = math.log(first / last), 1.07
        weight = [drop ** (many - 2 - i) for i in range(many - 1)]
        parts = [whole * w / sum(weight) for w in weight]
        ratios = [first * math.exp(-math.fsum(parts[:i])) for i in range(many)]
    if any(b >= a for a, b in itertools.pairwise(ratios)):
        raise _bad("params.ratios from the shortest gear (largest number) to the longest.")
    final, r = (
        need(p, "final", None) * number(p, "primary", None, 1.0),
        need(p, "wheel_radius", "length"),
    )
    eta, m = share(p, "efficiency", 0.9), need(p, "mass", "mass")
    cda, crr, rho = (
        need(p, "cd_area", "area"),
        number(p, "crr", None, 0.015),
        number(p, "air_density", "density", 1.2),
    )
    grade = _opt(p, "grade", None, 0.0)
    slope = math.atan(grade)
    ground = m * _G * (crr * math.cos(slope) + math.sin(slope))
    fine = np.linspace(n[0], n[-1], 4001)
    force_at = np.interp(fine, n, t)
    rows, speeds, pulls = [], [], []
    for i, g in enumerate(ratios):
        v = fine * math.pi / 30 / (g * final) * r
        pull = force_at * g * final * eta / r
        speeds.append(v)
        pulls.append(pull)
        spare = pull - ground - 0.5 * rho * cda * v * v
        good = np.nonzero(spare >= 0)[0]
        climb = float(np.max((pull - 0.5 * rho * cda * v * v) / (m * _G)))
        steep = (
            2 * math.atan((1 - math.sqrt(max(0.0, 1 + crr * crr - climb * climb))) / (climb + crr))
            if climb < math.sqrt(1 + crr * crr)
            else math.pi / 2
        )
        rows.append(
            {
                "gear": i + 1,
                "ratio": g,
                "speed_at_redline": float(v[-1]),
                "speed_at_1000_rpm": 1000 * math.pi / 30 / (g * final) * r,
                "max_force": float(pull.max()),
                "top_speed": float(v[good[-1]]) if len(good) else None,
                "max_grade": math.tan(steep) if steep < 1.5 else None,
            }
        )
    shifts = []
    for i in range(len(ratios) - 1):
        next_ = np.interp(speeds[i], speeds[i + 1], pulls[i + 1], left=-math.inf)
        better = np.nonzero(next_ >= pulls[i])[0]
        k = int(better[0]) if len(better) and better[0] > 0 else len(fine) - 1
        shifts.append(
            {
                "from": i + 1,
                "rpm": float(fine[k]),
                "speed": float(speeds[i][k]),
                "rpm_after": float(fine[k] * ratios[i + 1] / ratios[i]),
            }
        )
    best = max(
        (x for x in rows if x["top_speed"] is not None), key=lambda x: x["top_speed"], default=None
    )
    out: dict[str, Any] = {
        "gears": rows,
        "shifts": shifts,
        "steps": [a / b for a, b in itertools.pairwise(ratios)],
        "top_speed": best["top_speed"] if best else None,
        "top_gear": best["gear"] if best else None,
        "max_grade": rows[0]["max_grade"],
    }
    if best is None:
        ctx.warn("In no gear does it hold this slope.")
        text = ["it does not move on this slope"]
    else:
        text = [f"top speed {fmt_sig(best['top_speed'] * 3.6, 4)} km/h in gear {best['gear']}"]
        if best["top_speed"] >= best["speed_at_redline"] * (1 - 1e-9):
            text.append("held back by the engine speed: a longer final ratio")
    if rows[0]["max_grade"] is not None:
        text.append(f"first gear climbs {fmt_sig(100 * rows[0]['max_grade'], 3)} %")
    text.append(
        "change gear at " + ", ".join(f"{x['rpm']:.0f}" for x in shifts) + " rpm"
        if shifts
        else "one gear"
    )
    if any(a / b > 1.8 for a, b in itertools.pairwise(ratios)):
        ctx.warn("A step above 1.8: the engine falls out of its good range after the change.")
    if p.get("clutch") is not None:
        c = p["clutch"]
        if not isinstance(c, dict) or set(c) - {
            "shoes",
            "shoe_mass",
            "cg_radius",
            "drum_radius",
            "mu",
            "spring_force",
        }:
            raise _bad(
                'params.clutch, centrifugal: {"shoes": 3, "shoe_mass": 0.06, "cg_radius": 0.045, "drum_radius": '
                '0.056, "mu": 0.35, "spring_force": 200}.'
            )
        sm, cr, dr = (
            need(c, "shoe_mass", "mass"),
            need(c, "cg_radius", "length"),
            need(c, "drum_radius", "length"),
        )
        spring, k = (
            need(c, "spring_force", "force"),
            number(c, "mu", None, 0.35) * _count(c, "shoes", 3) * dr,
        )
        out["clutch_starts_rpm"] = math.sqrt(spring / (sm * cr)) * 30 / math.pi
        hold = k * np.maximum(sm * cr * (fine * math.pi / 30) ** 2 - spring, 0)
        full = np.nonzero(hold >= force_at)[0]
        out["clutch_locks_rpm"] = float(fine[full[0]]) if len(full) else None
        text.append(
            f"the clutch starts at {out['clutch_starts_rpm']:.0f} rpm"
            + (
                f" and holds all the torque from {out['clutch_locks_rpm']:.0f}"
                if out["clutch_locks_rpm"]
                else " and always slips"
            )
        )
        if out["clutch_locks_rpm"] is None:
            ctx.warn("The clutch never holds the whole torque: heavier shoes or softer springs.")
    _set(ctx, out, {"top_speed": "m/s", "clutch_starts_rpm clutch_locks_rpm": "rpm"})
    ctx.units = {**(ctx.units or {}), "gears": "m/s, N", "shifts": "rpm, m/s"}
    ctx.formula = (
        "v = w r/(i final); F = T i final eff/r against m g (crr cos + sin) + rho CdA v^2/2; change where "
        "the next gear pulls as much"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "The force is that of the engine: the tyre may slip before (mu times the load on the driven wheels), and a "
        "short vehicle may tip back."
    )
    return out


@op(
    "trailer_load",
    (
        "mass",
        "cg_x",
        "axles",
        "hook_mass_max",
        "tow_mass",
        "grade",
        "acceleration",
        "D_value",
        "cg_height",
        "tyre_load_max",
    ),
)
def _trailer(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, cg = need(p, "mass", "mass"), need(p, "cg_x", "length")  # distances from the hook
    axles = (
        _values(p, "axles", "length")
        if isinstance(p.get("axles"), list)
        and p["axles"]
        and isinstance(p["axles"][0], int | float | list)
        else None
    )
    if axles is None or len(axles) > 3:
        raise _bad(
            "params.axles: distance of each axle from the hook, one to three.",
            '{"mass": 750, "cg_x": 2.85, "axles": [3.0]}',
        )
    centre = math.fsum(axles) / len(axles)  # axles that share the load
    hook = m * (1 - cg / centre)
    out: dict[str, Any] = {
        "hook_load": hook * _G,
        "hook_mass": hook,
        "hook_share": hook / m,
        "axle_load": (m - hook) * _G / len(axles),
    }
    text = [
        f"{fmt_sig(hook, 4)} kg on the hook ({fmt_sig(100 * hook / m, 3)} %), {fmt_sig((m - hook) / len(axles), 4)} "
        f"kg on each axle"
    ]
    good = True
    if hook < 0:
        ctx.warn(
            "The trailer pulls the hook up: it sways and unloads the rear wheels of the car. Move the load forward."
        )
        good = False
    elif hook / m < 0.04:
        ctx.warn("Less than 4 % on the hook: it may start to sway at speed.")
    if p.get("hook_mass_max") is not None and hook > need(p, "hook_mass_max", "mass"):
        good = False
        ctx.warn("Too much on the hook: move the load back.")
    if p.get("tyre_load_max") is not None and (m - hook) / len(axles) / 2 > need(
        p, "tyre_load_max", "mass"
    ):
        good = False
        ctx.warn("Too much on each tyre.")
    slope = math.atan(_opt(p, "grade", None, 0.0))
    a = _opt(p, "acceleration", "acceleration", 0.0)
    out["drawbar_pull"] = m * (_G * (math.sin(slope) + 0.015 * math.cos(slope)) + a)
    text.append(f"pull of {fmt_sig(out['drawbar_pull'], 4)} N")
    if p.get("tow_mass") is not None:
        car = need(p, "tow_mass", "mass")
        out["D_needed"] = _G * car * m / (car + m)
        text.append(f"D value of the hook at least {fmt_sig(out['D_needed'] / 1e3, 3)} kN")
        if p.get("D_value") is not None and need(p, "D_value", "force") < out["D_needed"]:
            good = False
            ctx.warn("The hook is too weak: D value too low.")
    if p.get("cg_height") is not None:
        stop = 0.5 * _G  # braking of the regulations, 50 %
        out["hook_load_braking"] = (
            out["hook_load"] + m * stop * need(p, "cg_height", "length") / centre
        )
    out["ok"] = good
    _set(
        ctx,
        out,
        {"hook_load axle_load drawbar_pull D_needed hook_load_braking": "N", "hook_mass": "kg"},
    )
    ctx.formula = (
        "hook = m (1 - x_cg/x_axles); pull = m (g sin + 0.015 g cos + a); D = g T R/(T + R) (UN R55); in "
        "braking + m a h/L"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Distances from the hook backwards. Check the plate of the hook, the papers of the car and the brakes: above "
        "750 kg brakes are compulsory in most countries. Tandem axles share the load only if they are linked."
    )
    return out


# ------------------------------------------------------------------ wings


@op(
    "wing_spar_loads",
    (
        "mass",
        "span",
        "root_chord",
        "tip_chord",
        "n_max",
        "safety",
        "speed",
        "CL_max",
        "cl_alpha",
        "gust",
        "rho",
        "wing_mass",
        "points",
        "Cm",
        "spar_height",
        "cap_area",
        "web_thickness",
        "strength",
        "shear_strength",
    ),
)
def _wing(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, b, c0 = need(p, "mass", "mass"), need(p, "span", "length"), need(p, "root_chord", "length")
    c1 = number(p, "tip_chord", "length", c0)
    if c1 > c0:
        raise _bad("params.tip_chord is not above root_chord.")
    s, w = b * (c0 + c1) / 2, m * _G
    rho = number(p, "rho", "density", 1.225)
    limit = number(p, "n_max", None, 3.8)
    out: dict[str, Any] = {"wing_area": s, "wing_loading": w / s, "aspect_ratio": b * b / s}
    text: list[str] = []
    if p.get("gust") is not None:
        ar = b * b / s
        slope = number(p, "cl_alpha", None, 2 * math.pi * ar / (ar + 2))
        mu = 2 * (w / s) / (rho * (s / b) * slope * _G)
        gust = 1 + 0.88 * mu / (5.3 + mu) * 1.225 * need(p, "gust", "velocity") * need(
            p, "speed", "velocity"
        ) * slope / (2 * w / s)
        out |= {"gust_alleviation": 0.88 * mu / (5.3 + mu), "gust_load_factor": gust}
        text.append(f"the gust gives a load factor of {fmt_sig(gust, 3)}")
        limit = max(limit, gust)
    if p.get("CL_max") is not None:
        stall = math.sqrt(2 * w / (rho * s * need(p, "CL_max", None)))
        out |= {
            "stall_speed": stall,
            "manoeuvre_speed": stall * math.sqrt(number(p, "n_max", None, 3.8)),
        }
        text.append(
            f"stall at {fmt_sig(stall, 4)} m/s, full controls only below {fmt_sig(out['manoeuvre_speed'], 4)} m/s"
        )
    k = number(p, "safety", None, 1.5)
    count = 4000
    y = (np.arange(count) + 0.5) / count * b / 2
    dy = b / 2 / count
    chord = c0 + (c1 - c0) * 2 * y / b
    shape = (
        chord / s + 4 / (math.pi * b) * np.sqrt(1 - (2 * y / b) ** 2)
    ) / 2  # Schrenk: half chord, half ellipse; area 1/2 each side
    lift = shape * w * limit * k
    relief = _opt(p, "wing_mass", "mass", 0.0) * _G * limit * k * chord / s
    net = lift - relief
    out |= {
        "load_factor": limit,
        "root_shear": float(net.sum() * dy),
        "root_moment": float((net * y).sum() * dy),
    }
    far = np.linspace(0, b / 2, min(_count(p, "points", 6), 50))
    out["stations"] = [
        [float(a), float(net[y > a].sum() * dy), float((net[y > a] * (y[y > a] - a)).sum() * dy)]
        for a in far
    ]
    text += [
        f"at the root, limit {fmt_sig(limit, 3)} g times {k:g}: shear {fmt_sig(out['root_shear'], 4)} N, moment "
        f"{fmt_sig(out['root_moment'], 4)} N m"
    ]
    if p.get("Cm") is not None:
        cm = qty(p, "Cm", None, positive=False)
        assert cm is not None
        out["root_torsion"] = (
            0.5
            * rho
            * need(p, "speed", "velocity") ** 2
            * abs(cm)
            * float((chord**2).sum() * dy)
            * k
        )
    if p.get("spar_height") is not None:
        h = need(p, "spar_height", "length")  # between the centres of the caps
        if p.get("cap_area") is not None:
            out["cap_stress"] = out["root_moment"] / (h * need(p, "cap_area", "area"))
        if p.get("strength") is not None:
            strong = need(p, "strength", "pressure")
            out["cap_area_needed"] = out["root_moment"] / (h * strong)
            text.append(f"each cap needs {fmt_sig(out['cap_area_needed'] * 1e6, 4)} mm2")
            if "cap_stress" in out:
                out["ok"] = out["cap_stress"] <= strong
                if not out["ok"]:
                    ctx.warn("The caps of the spar are too small.")
        if p.get("web_thickness") is not None:
            out["web_stress"] = out["root_shear"] / (h * need(p, "web_thickness", "length"))
            if p.get("shear_strength") is not None and out["web_stress"] > need(
                p, "shear_strength", "pressure"
            ):
                out["ok"] = False
                ctx.warn("The web of the spar is too thin.")
    _set(
        ctx,
        out,
        {
            "wing_area cap_area_needed": "m2",
            "wing_loading cap_stress web_stress": "Pa",
            "stall_speed manoeuvre_speed": "m/s",
            "root_shear": "N",
            "root_moment root_torsion": "N*m",
        },
    )
    ctx.units = {**(ctx.units or {}), "stations": "m, N, N*m"}
    ctx.formula = (
        "Schrenk: lift = mean of chord and ellipse; M = int L (y - y0) dy; gust n = 1 + Kg rho0 U V a/(2 "
        "W/S), Kg = 0.88 mu/(5.3 + mu) (CS-23.341); caps M/(h A), web V/(h t)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Whole weight carried by the wing. Buckling of the compressed cap and of the web, joints, flutter and fatigue "
        "are not checked: models are proved with sandbags, aircraft with people on board need their certification."
    )
    return out


@op(
    "aircraft_stability",
    (
        "wing_area",
        "chord",
        "span",
        "tail_area",
        "tail_span",
        "tail_arm",
        "wing_ac",
        "tail_efficiency",
        "body_shift",
        "parts",
        "cg",
        "margin_min",
        "margin_max",
        "fin_area",
    ),
)
def _stable(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    s, c, b = need(p, "wing_area", "area"), need(p, "chord", "length"), need(p, "span", "length")
    st, bt, arm = (
        need(p, "tail_area", "area"),
        need(p, "tail_span", "length"),
        need(p, "tail_arm", "length"),
    )
    ac = (
        need(p, "wing_ac", "length") if p.get("wing_ac") is not None else 0.25 * c
    )  # from the leading edge of the mean chord

    def slope(ar: float) -> float:
        return 2 * math.pi * ar / (2 + math.sqrt(ar * ar + 4))

    ar = b * b / s
    a, at = slope(ar), slope(bt * bt / st)
    down = 2 * a / (math.pi * ar)
    vh = st * arm / (s * c)
    push = share(p, "tail_efficiency", 0.9) * vh * at / a * (1 - down)
    # the tail arm is from the wing: the neutral point also moves towards the tail
    neutral = ac / c + push / (1 + push * c / arm) - _opt(p, "body_shift", None, 0.0)
    lo, hi = number(p, "margin_min", None, 0.05), number(p, "margin_max", None, 0.20)
    if lo >= hi:
        raise _bad("params.margin_min is below margin_max.")
    out: dict[str, Any] = {
        "neutral_point": neutral * c,
        "neutral_point_share": neutral,
        "tail_volume": vh,
        "lift_slope_wing": a,
        "downwash_slope": down,
        "cg_rear_limit": (neutral - lo) * c,
        "cg_front_limit": (neutral - hi) * c,
    }
    text = [
        f"neutral point at {fmt_sig(100 * neutral, 3)} % of the chord",
        f"keep the centre of gravity between {fmt_sig(out['cg_front_limit'] * 1e3, 4)} and "
        f"{fmt_sig(out['cg_rear_limit'] * 1e3, 4)} mm from the leading edge",
    ]
    where = None
    if p.get("parts") is not None:
        rows = p["parts"]
        example = (
            '{"parts": [["motor", 0.12, -0.15], ["battery", 0.25, 0.02], ["structure", 0.8, 0.12]]}'
        )
        if (
            not isinstance(rows, list)
            or not rows
            or any(not isinstance(r, list) or len(r) != 3 for r in rows)
        ):
            raise _bad(
                "params.parts: rows [name, mass, distance behind the leading edge (negative in front)].",
                example,
            )
        total = moment = 0.0
        for _, mass, x in rows:
            one, at_ = (
                need({"parts": mass}, "parts", "mass"),
                qty({"parts": x}, "parts", "length", positive=False),
            )
            assert at_ is not None
            total, moment = total + one, moment + one * at_
        where = moment / total
        out |= {"mass": total, "cg": where}
    elif p.get("cg") is not None:
        where = qty(p, "cg", "length", positive=False)
    if where is not None:
        margin = neutral - where / c
        out |= {"static_margin": margin, "ok": lo <= margin <= hi}
        text.append(f"static margin {fmt_sig(100 * margin, 3)} %")
        if margin <= 0:
            ctx.warn("Unstable: it cannot be flown by hand. Move the weight forward.")
        elif margin < lo:
            ctx.warn("Too little margin: nervous. Move the weight forward.")
        elif margin > hi:
            ctx.warn("Nose heavy: stable but it needs much elevator and a longer landing.")
    if vh < 0.3:
        ctx.warn("Tail volume below 0.3: a small tail. Usual values 0.35 to 0.7.")
    if p.get("fin_area") is not None:
        out["fin_volume"] = need(p, "fin_area", "area") * arm / (s * b)
        if not 0.02 <= out["fin_volume"] <= 0.06:
            ctx.warn("The volume of the fin is usually 0.02 to 0.05.")
    _set(
        ctx,
        out,
        {
            "neutral_point cg_rear_limit cg_front_limit cg": "m",
            "lift_slope_wing": "1/rad",
            "mass": "kg",
        },
    )
    ctx.formula = (
        "a = 2 pi AR/(2 + sqrt(AR^2 + 4)); V = St l/(S c); de/da = 2 a/(pi AR); x_np = x_ac + eff V at/a (1 "
        "- de/da)/(1 + same c/l); margin = (x_np - x_cg)/c"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "chord is the mean aerodynamic chord, tail_arm from quarter chord to quarter chord. The fuselage and a "
        "propeller in front move the neutral point forward by 2 to 8 % (body_shift). First flight with the weight at "
        "the front limit."
    )
    return out


# ------------------------------------------------------------------ boats


@op(
    "propeller_match",
    (
        "power_curve",
        "propeller_power",
        "propeller_rpm",
        "D",
        "K_Q",
        "rho",
        "reduction",
        "rated_rpm",
        "pitch",
        "slip",
        "consumption",
        "fuel_density",
        "exponent",
    ),
)
def _match(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = (
        '{"power_curve": [[2000, 12000], [3500, 24000], [4500, 29000], [5500, 30000]], "propeller_power": '
        '26000, "propeller_rpm": 5000, "rated_rpm": 5500}'
    )
    curve = table(p, "power_curve", (None, "power"), example)
    n, w = np.array([r[0] for r in curve]), np.array([r[1] for r in curve])
    if len(n) < 2 or np.any(np.diff(n) <= 0) or n[0] <= 0:
        raise _bad(
            "params.power_curve: rows [rpm, W] at full throttle, with speeds that grow.", example
        )
    gear, power = number(p, "reduction", None, 1.0), number(p, "exponent", None, 3.0)
    if p.get("K_Q") is not None:
        turns = 1 / 60 / gear  # turns a second of the shaft for one rpm of the engine
        k = (
            2
            * math.pi
            * need(p, "K_Q", None)
            * number(p, "rho", "density", 1025.0)
            * need(p, "D", "length") ** 5
            * turns**3
        )
        power = 3.0
    else:
        k = (
            need(p, "propeller_power", "power") / need(p, "propeller_rpm", None) ** power
        )  # at the speed of the engine
    fine = np.linspace(n[0], n[-1], 20001)
    spare = np.interp(fine, n, w) - k * fine**power
    out: dict[str, Any] = {}
    if spare[0] <= 0:
        raise _bad(
            "The propeller asks for more than the engine gives from the start: a much smaller pitch or diameter."
        )
    cross = np.nonzero(spare <= 0)[0]
    i = int(cross[0]) if len(cross) else len(fine) - 1
    rpm = float(fine[i])
    used = k * rpm**power
    out |= {"rpm_full_throttle": rpm, "power": used, "shaft_rpm": rpm / gear}
    text = [f"at full throttle {rpm:.0f} rpm and {fmt_sig(used / 1e3, 4)} kW"]
    if not len(cross):
        out["over_revs"] = True
        ctx.warn(
            "The propeller is too light: the engine passes its last speed. More pitch or diameter."
        )
    rated = number(p, "rated_rpm", None, float(n[-1]))
    full = float(np.interp(rated, n, w))
    out |= {"rated_rpm": rated, "load_ratio": k * rated**power / full}
    good = 0.97 <= rpm / rated <= 1.03 and len(cross) > 0
    out["ok"] = good
    if p.get("pitch") is not None:
        pitch = need(p, "pitch", "length")
        out["pitch_advised"] = (
            pitch * full / (k * rated**power)
        )  # torque about proportional to the pitch
        text.append(
            f"for {rated:.0f} rpm a pitch of about {fmt_sig(out['pitch_advised'] / 0.0254, 3)} inches instead of "
            f"{fmt_sig(pitch / 0.0254, 3)}"
        )
        out["speed"] = pitch * rpm / gear / 60 * (1 - _opt(p, "slip", None, 0.15))
        text.append(f"speed {fmt_sig(out['speed'] / 0.514444, 3)} knots")
    if rpm < 0.97 * rated:
        ctx.warn(
            "The engine does not reach its speed: overloaded, it overheats and smokes. Less pitch."
        )
    burn = number(p, "consumption", None, 8.3e-8)  # kg/J, about 300 g/kWh
    mass = used * burn
    out |= {
        "fuel_mass_flow": mass,
        "fuel_volume_flow": mass / number(p, "fuel_density", "density", 745.0),
    }
    text.append(f"{fmt_sig(out['fuel_volume_flow'] * 3.6e6, 3)} L/h")
    cruise = 0.8 * rpm
    out |= {"cruise_rpm": cruise, "cruise_power": k * cruise**power}
    _set(
        ctx,
        out,
        {
            "rpm_full_throttle shaft_rpm rated_rpm cruise_rpm": "rpm",
            "power cruise_power": "W",
            "pitch_advised": "m",
            "speed": "m/s",
            "fuel_mass_flow": "kg/s",
            "fuel_volume_flow": "m3/s",
        },
    )
    ctx.formula = (
        "propeller P = k n^3 (or 2 pi K_Q rho n^3 D^5) meets the curve of the engine; pitch in proportion "
        "to the torque; v = pitch n (1 - slip)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "An inch of pitch changes the speed of an outboard by 150 to 200 rpm. consumption in kg/J: petrol four-stroke "
        "7.5e-8 to 9e-8, diesel 6e-8. Try with the usual load on board."
    )
    return out
