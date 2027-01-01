"""eng_calc: turbine stage, centrifugal wheel, rotating disc, rocket nozzle (D193).

Formulas: Euler work with the triangles of a repeating stage (MIT 16.50, lecture 27), blade count by Zweifel, pull at the root;
slip of Wiesner for a centrifugal wheel, eye with the least relative speed; rotating disc with a load on the rim and a hot rim
(Lame, Timoshenko), disc of constant stress, mean hoop stress for the burst; isentropic nozzle, heat at the throat by Bartz.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, need
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt

_G = 9.80665
_R = 8.314462618
_ATM = 101325.0


def _rev(p: dict[str, Any]) -> float:
    return need(p, "n", "angular_velocity") / (2 * math.pi)


def _deg(x: float) -> float:
    return math.degrees(math.atan(x))


# ------------------------------------------------------------------ axial turbine


@op(
    "turbine_stage",
    (
        "power",
        "mass_flow",
        "n",
        "mean_diameter",
        "flow_coefficient",
        "reaction",
        "T0",
        "p0",
        "gamma",
        "molar_mass",
        "efficiency",
        "nozzle_efficiency",
        "aspect_ratio",
        "zweifel",
        "blade_density",
        "taper",
        "strength",
    ),
)
def _stage(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pw, m, rev = need(p, "power", "power"), need(p, "mass_flow", "mass_flow_rate"), _rev(p)
    d = need(p, "mean_diameter", "length")
    phi = number(p, "flow_coefficient", None, 0.6)
    gas, g = _R / number(p, "molar_mass", "molar_mass", 0.02897), number(p, "gamma", None, 1.33)
    if g <= 1:
        raise _bad("params.gamma is above 1: 1.33 for hot burnt gas, 1.4 for cold air.")
    cp = g * gas / (g - 1)
    t0, p0 = celsius(p, "T0") + 273.15, need(p, "p0", "pressure")
    eta, eta_n = share(p, "efficiency", 0.85), share(p, "nozzle_efficiency", 0.95)
    u, work = math.pi * d * rev, pw / m
    psi = work / u**2
    free = p.get("reaction") is None
    r = 1 - psi / 2 if free else number(p, "reaction", None, 0.5)
    if r >= 1:
        raise _bad("params.reaction is the share of the expansion in the rotor: 0 to below 1.")
    cx = phi * u
    swirl2, swirl3 = u * (psi / 2 + 1 - r), u * (psi / 2 - 1 + r)
    w2, w3 = swirl2 - u, swirl3 + u
    c2 = math.hypot(cx, swirl2)
    drop = work / (cp * t0)
    if drop / eta >= 1:
        raise _bad(
            "This gas does not hold so much work: more mass_flow, a higher T0 or less power."
        )
    t03, p03 = t0 * (1 - drop), p0 * (1 - drop / eta) ** (g / (g - 1))
    t2 = t0 - c2**2 / (2 * cp)
    t2s = t0 - c2**2 / (2 * cp * eta_n)
    t3 = t03 - (cx**2 + swirl3**2) / (2 * cp)
    if min(t2s, t3) <= 0:
        raise _bad(
            "The gas would have to be faster than it can: more mean_diameter or n, or less work."
        )
    p2, p3 = p0 * (t2s / t0) ** (g / (g - 1)), p03 * (t3 / t03) ** (g / (g - 1))
    a2, a3 = (m * gas * t / (q * cx) for t, q in ((t2, p2), (t3, p3)))
    h2, h3 = (a / (math.pi * d) for a in (a2, a3))
    if h3 >= d:
        raise _bad(
            "The blades would be longer than the radius: more mean_diameter or flow_coefficient."
        )
    hub = (d - h3) / (d + h3)
    r_hub = 1 - (1 - r) * (d / (d - h3)) ** 2
    chord = h3 / number(p, "aspect_ratio", None, 1.5)
    tan2, tan3 = w2 / cx, w3 / cx
    pitch = (
        number(p, "zweifel", None, 0.8)
        * chord
        / (2 * (tan2 + tan3) * math.cos(math.atan(tan3)) ** 2)
    )
    blades = max(3, math.ceil(math.pi * d / pitch))
    rho_b, taper = (
        number(p, "blade_density", "density", 8200.0),
        number(p, "taper", None, 2 / 3),
    )
    omega = 2 * math.pi * rev
    root = rho_b * omega**2 * a3 / (2 * math.pi) * taper
    mach2, mach3 = (
        c2 / math.sqrt(g * gas * t2),
        math.hypot(cx, w3) / math.sqrt(g * gas * t3),
    )
    out: dict[str, Any] = {
        "blade_speed": u,
        "loading": psi,
        "flow_coefficient": phi,
        "reaction": r,
        "reaction_hub": r_hub,
        "axial_speed": cx,
        "c2": c2,
        "nozzle_exit_angle": _deg(swirl2 / cx),
        "rotor_inlet_angle": _deg(tan2),
        "rotor_exit_angle": _deg(tan3),
        "exit_swirl_angle": _deg(swirl3 / cx),
        "mach_nozzle": mach2,
        "mach_rotor": mach3,
        "T0_out": t03 - 273.15,
        "p0_out": p03,
        "pressure_ratio": p0 / p03,
        "p2": p2,
        "p3": p3,
        "height_nozzle": h2,
        "height_rotor": h3,
        "tip_diameter": d + h3,
        "hub_tip_ratio": hub,
        "axial_chord": chord,
        "blades": blades,
        "force_per_blade": pw / u / blades,
        "root_stress": root,
        "torque": pw / omega,
    }
    text = [
        f"blades at {fmt_sig(u, 4)} m/s, loading {fmt_sig(psi, 3)}, reaction {fmt_sig(r, 3)}",
        f"nozzles at {fmt_sig(out['nozzle_exit_angle'], 3)} deg, rotor from {fmt_sig(out['rotor_inlet_angle'], 3)} to "
        f"{fmt_sig(out['rotor_exit_angle'], 3)} deg from the axis",
        f"{blades} blades {fmt_sig(h3 * 1e3, 3)} mm high, pull at the root {fmt_sig(root / 1e6, 3)} MPa",
        f"gas leaves at {fmt_sig(t03 - 273.15, 4)} C, pressure ratio {fmt_sig(p0 / p03, 3)}",
    ]
    if p.get("strength") is not None:
        out["safety_root"] = need(p, "strength", "pressure") / root
        text.append(f"safety at the root {fmt_sig(out['safety_root'], 3)}")
        if out["safety_root"] < 2:
            ctx.warn(
                "Below 2 at the root: bending and heat still come on top. Lower n or shorter blades."
            )
    if psi > 2:
        ctx.warn(
            "Loading above 2: too much work for one stage at this blade speed. More n or mean_diameter, or more stages."
        )
    if r_hub < 0:
        ctx.warn(
            "Negative reaction at the hub: the gas is compressed there and separates. More reaction or shorter blades."
        )
    if max(mach2, mach3) > 1.1:
        ctx.warn(
            f"Supersonic gas (Mach {fmt_sig(max(mach2, mach3), 3)}): these blades need a "
            "converging-diverging channel, or more stages."
        )
    if out["nozzle_exit_angle"] > 75:
        ctx.warn(
            "Nozzles above 75 deg are long and lossy: raise flow_coefficient only if the blades allow it, "
            "or lower the loading."
        )
    if h3 < 0.01:
        ctx.warn(
            "Blades below 10 mm lose much at the tip: a radial turbine, as in a turbocharger, does better. "
            "See microturbine."
        )
    if not free and abs(out["exit_swirl_angle"]) > 20:
        ctx.warn("The gas leaves with much swirl: lost energy, unless another stage follows.")
    _set(
        ctx,
        out,
        {
            "blade_speed axial_speed c2": "m/s",
            "nozzle_exit_angle rotor_inlet_angle rotor_exit_angle exit_swirl_angle": "deg",
            "T0_out": "C",
            "p0_out p2 p3 root_stress": "Pa",
            "height_nozzle height_rotor tip_diameter axial_chord": "m",
            "force_per_blade": "N",
            "torque": "N*m",
        },
    )
    ctx.formula = (
        "U = pi D n; psi = P/(m U^2); tan(a2) = (psi/2 + 1 - R)/phi, tan(b2) = (psi/2 - R)/phi, tan(b3) = "
        "(psi/2 + R)/phi; R = 1 - "
        "psi/2 without swirl at the exit; root = k rho w^2 A/(2 pi)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "A first design on the mean radius, angles from the axis. The efficiency is an assumption until "
        "measured. Blades also bend, creep "
        "and vibrate: see creep and rotor_balance, and test the rotor to overspeed inside a guard."
    )
    return out


# ------------------------------------------------------------------ centrifugal wheel


@op(
    "radial_impeller",
    (
        "machine",
        "flow",
        "head",
        "mass_flow",
        "pressure_ratio",
        "T_in",
        "p_in",
        "gamma",
        "molar_mass",
        "n",
        "rho",
        "blade_angle",
        "blades",
        "flow_coefficient",
        "hub_diameter",
        "hydraulic_efficiency",
        "volumetric_efficiency",
        "efficiency",
        "blockage",
    ),
)
def _wheel(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    machine, rev = choice(p, "machine", ("pump", "compressor"), "pump"), _rev(p)
    pump = machine == "pump"
    angle = number(p, "blade_angle", None, 25.0 if pump else 60.0)
    if not 10 <= angle <= 90:
        raise _bad(
            "params.blade_angle at the outlet, from the tangent: 15 to 40 deg for pumps, 50 to 90 for compressors."
        )
    z = _count(p, "blades", 6 if pump else 14, lo=2)
    beta = math.radians(angle)
    slip = 1 - math.sqrt(math.sin(beta)) / z**0.7
    phi = number(p, "flow_coefficient", None, 0.12 if pump else 0.28)
    swirl = slip - phi / math.tan(beta)
    if swirl <= 0.1:
        raise _bad(
            "The wheel gives almost no work: less flow_coefficient, a larger blade_angle or more blades."
        )
    block, dh = share(p, "blockage", 0.9), _opt(p, "hub_diameter", "length", 0.0)
    out: dict[str, Any] = {}
    m = t1 = p1 = cp = gas = through = 1.0  # of a gas, set below
    g = 1.4
    if pump:
        for k in ("mass_flow", "pressure_ratio", "T_in", "p_in", "gamma", "molar_mass"):
            if p.get(k) is not None:
                raise _bad(f"params.{k} is for a compressor: a pump takes flow, head and rho.")
        q, head = need(p, "flow", "flow_rate"), need(p, "head", "length")
        rho = number(p, "rho", "density", 998.0)
        eta_h, eta_v = (
            share(p, "hydraulic_efficiency", 0.85),
            share(p, "volumetric_efficiency", 0.95),
        )
        eta = share(p, "efficiency", 0.75)
        euler = _G * head / eta_h
        through = inlet = q / eta_v
        out["specific_speed"] = rev * 60 * math.sqrt(q) / head**0.75
        power = rho * _G * q * head / eta
        rho2 = rho
    else:
        for k in ("flow", "head", "rho", "hydraulic_efficiency", "volumetric_efficiency"):
            if p.get(k) is not None:
                raise _bad(
                    f"params.{k} is for a pump: a compressor takes mass_flow and pressure_ratio."
                )
        m, ratio = need(p, "mass_flow", "mass_flow_rate"), need(p, "pressure_ratio", None)
        if ratio <= 1:
            raise _bad("params.pressure_ratio is above 1.")
        g, gas = (
            number(p, "gamma", None, 1.4),
            _R / number(p, "molar_mass", "molar_mass", 0.02897),
        )
        if g <= 1:
            raise _bad("params.gamma is above 1: 1.4 for air.")
        cp = g * gas / (g - 1)
        t1, p1 = celsius(p, "T_in", 15.0) + 273.15, number(p, "p_in", "pressure", _ATM)
        eta = share(p, "efficiency", 0.75)
        euler = cp * t1 * (ratio ** ((g - 1) / g) - 1) / eta
        rho1 = p1 / (gas * t1)
        inlet = m / (0.9 * rho1)  # the gas expands a little while it speeds up to the eye
        power = m * euler
    u2 = math.sqrt(euler / swirl)
    d2 = u2 / (math.pi * rev)
    if not pump:
        c2 = u2 * math.hypot(swirl, phi)
        t2 = t1 + (euler - c2**2 / 2) / cp
        p2 = p1 * (1 + eta * (euler - c2**2 / 2) / (cp * t1)) ** (g / (g - 1))
        rho2 = p2 / (gas * t2)
        through = m / rho2
        out |= {
            "T0_out": t1 + euler / cp - 273.15,
            "mach_outlet": c2 / math.sqrt(g * gas * t2),
        }
    b2 = through / (math.pi * d2 * phi * u2 * block)
    # eye: x = D1^2 - dh^2 where the relative speed at the tip is the lowest
    x = (2 * (4 * inlet / math.pi) ** 2 / (math.pi * rev) ** 2) ** (1 / 3)
    d1 = math.sqrt(x + dh**2)
    c1, u1 = 4 * inlet / (math.pi * x), math.pi * rev * d1
    b1 = math.atan2(c1, u1)
    w1 = math.hypot(c1, u1)
    if d1 >= 0.95 * d2:
        raise _bad(
            "The eye is as large as the wheel: too much flow for this head and speed. Two wheels side by "
            "side, less n, or an axial machine."
        )
    advised = 6.5 * (d2 + d1) / (d2 - d1) * math.sin((b1 + beta) / 2)
    out |= {
        "slip_factor": slip,
        "tip_speed": u2,
        "outlet_diameter": d2,
        "outlet_width": b2,
        "eye_diameter": d1,
        "eye_speed": c1,
        "inlet_blade_angle": math.degrees(b1),
        "relative_speed_ratio": u2 * math.hypot(phi, 1 - swirl) / w1,
        "blades": z,
        "shaft_power": power,
        "torque": power / (2 * math.pi * rev),
    }
    text = [
        f"wheel of {fmt_sig(d2 * 1e3, 4)} mm, {fmt_sig(b2 * 1e3, 3)} mm wide at the outlet, {fmt_sig(u2, 4)} m/s",
        (
            f"eye of {fmt_sig(d1 * 1e3, 4)} mm, blades from {fmt_sig(math.degrees(b1), 3)} to "
            f"{fmt_sig(angle, 3)} deg from the tangent"
        ),
        f"{z} blades, slip {fmt_sig(slip, 3)}, {fmt_sig(power / 1e3, 4)} kW at the shaft",
    ]
    if pump:
        out["blades_advised"] = advised
        out["npsh_required"] = (1.1 * c1**2 + 0.25 * w1**2) / (2 * _G)
        text.append(f"NPSH about {fmt_sig(out['npsh_required'], 3)} m")
        ns = out["specific_speed"]
        if not 10 <= ns <= 70:
            ctx.warn(
                f"Specific speed {fmt_sig(ns, 3)} (rpm, m3/s, m): a radial wheel works well from 10 to 70. "
                + (
                    "Below, more stages or more n."
                    if ns < 10
                    else "Above, a mixed or axial wheel, or less n."
                )
            )
        if not 0.67 * advised <= z <= 1.5 * advised:
            ctx.warn(f"Pfleiderer advises about {advised:.0f} blades.")
    else:
        out["mach_inlet_tip"] = w1 / math.sqrt(g * gas * (t1 - c1**2 / (2 * cp)))
        if out["mach_inlet_tip"] > 1:
            ctx.warn("The air enters the blade tips faster than sound: less n or a smaller hub.")
        if u2 > 450:
            ctx.warn(
                f"{fmt_sig(u2, 3)} m/s at the tip: near the limit of cast aluminium. Check disc_stress, or use "
                "titanium or two stages."
            )
    if out["relative_speed_ratio"] < 0.6:
        ctx.warn(
            "The flow slows down too much inside the wheel and separates: raise flow_coefficient."
        )
    if b2 < 0.003:
        ctx.warn("Less than 3 mm wide at the outlet: friction and dirt spoil it.")
    _set(
        ctx,
        out,
        {
            "tip_speed eye_speed": "m/s",
            "outlet_diameter outlet_width eye_diameter npsh_required": "m",
            "inlet_blade_angle": "deg",
            "shaft_power": "W",
            "torque": "N*m",
            "T0_out": "C",
        },
    )
    ctx.formula = (
        "work = U2^2 (s - phi/tan(b2)), s = 1 - sqrt(sin b2)/z^0.7 (Wiesner); pump work = g H/eta_h, "
        "compressor cp T (r^((g-1)/g) - 1)/eta; "
        "D2 = U2/(pi n); eye with the least w1: x^3 = 2 (4Q/pi)^2/(pi n)^2, x = D1^2 - dh^2"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "First size of the wheel; no swirl at the inlet. Efficiencies are assumptions, and the casing is not "
        "designed here: measure the curve "
        "of the first wheel. Angles from the tangent."
    )
    return out


# ------------------------------------------------------------------ rotating disc


@op(
    "disc_stress",
    (
        "n",
        "D",
        "D_i",
        "thickness",
        "rho",
        "poisson",
        "blade_mass",
        "blades",
        "blade_radius",
        "delta_T",
        "E",
        "expansion",
        "yield",
        "ultimate",
        "design_stress",
    ),
)
def _disc(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    w = 2 * math.pi * _rev(p)
    b, a = need(p, "D", "length") / 2, _opt(p, "D_i", "length", 0.0) / 2
    t = need(p, "thickness", "length")
    if a >= b:
        raise _bad("params.D_i, the bore, must be smaller than D.")
    rho, nu = number(p, "rho", "density", 7850.0), number(p, "poisson", None, 0.3)
    if nu >= 0.5:
        raise _bad("params.poisson is below 0.5: 0.3 for steel.")
    pull = 0.0
    if p.get("blade_mass") is not None:
        pull = (
            need(p, "blade_mass", "mass")
            * _count(p, "blades", 1)
            * w**2
            * number(p, "blade_radius", "length", b)
            / (2 * math.pi * b * t)
        )
    elif p.get("blades") is not None or p.get("blade_radius") is not None:
        raise _bad("blades and blade_radius go with params.blade_mass, the mass of one blade.")
    c = rho * w**2
    if a:
        spin = c * ((3 + nu) * b * b + (1 - nu) * a * a) / 4
        rim = 2 * pull * b * b / (b * b - a * a)
        rim_hoop = c * ((3 + nu) * a * a + (1 - nu) * b * b) / 4 + pull * (b * b + a * a) / (
            b * b - a * a
        )
    else:
        spin, rim = (3 + nu) / 8 * c * b * b, pull
        rim_hoop = (1 - nu) / 4 * c * b * b + pull
    heat = 0.0
    e = number(p, "E", "pressure", 205e9)
    if p.get("delta_T") is not None:
        rise = need(p, "delta_T", None, positive=False)  # rim minus centre, K
        heat = e * number(p, "expansion", None, 12e-6) * rise / (2 if a else 4)
    elif p.get("expansion") is not None:
        raise _bad(
            "params.expansion goes with delta_T, how much hotter the rim is than the centre."
        )
    top = spin + rim + heat
    mean = c * (b**3 - a**3) / (3 * (b - a)) + pull * b / (b - a)
    out: dict[str, Any] = {
        "stress": top,
        "stress_spin": spin,
        "stress_blades": rim,
        "stress_heat": heat,
        "rim_pull": pull,
        "rim_hoop": rim_hoop,
        "mean_hoop": mean,
        "rim_speed": w * b,
        "rim_growth": b * (rim_hoop - nu * pull) / e,
        "mass": math.pi * (b * b - a * a) * t * rho,
    }
    where = "at the bore" if a else "at the centre"
    text = [
        f"{fmt_sig(top / 1e6, 4)} MPa {where}: {fmt_sig(spin / 1e6, 3)} from its own weight"
        + (f", {fmt_sig(rim / 1e6, 3)} from the blades" if pull else "")
        + (f", {fmt_sig(heat / 1e6, 3)} from the hot rim" if heat else ""),
        f"rim at {fmt_sig(w * b, 4)} m/s, it grows by {fmt_sig(out['rim_growth'] * 1e3, 3)} mm",
    ]
    if p.get("yield") is not None:
        out["safety_yield"] = need(p, "yield", "pressure") / top if top > 0 else None
        if out["safety_yield"] is not None:
            text.append(f"safety {fmt_sig(out['safety_yield'], 3)} on yield")
            if out["safety_yield"] < 1.5:
                ctx.warn(
                    "Below 1.5 on yield: lower n, a thicker hub, a smaller bore or a better material."
                )
    if p.get("ultimate") is not None:
        out["burst_speed_ratio"] = math.sqrt(need(p, "ultimate", "pressure") / mean)
        out["burst_rpm"] = out["burst_speed_ratio"] * w * 30 / math.pi
        text.append(f"bursts near {fmt_sig(out['burst_rpm'], 4)} rpm")
        if out["burst_speed_ratio"] < 1.5:
            ctx.warn(
                "It bursts at less than 1.5 times the working speed: too little for an overspeed."
            )
    if p.get("design_stress") is not None:
        s = need(p, "design_stress", "pressure")
        if a:
            raise _bad(
                "params.design_stress gives a disc of constant stress, which has no bore: leave out D_i."
            )
        if not pull:
            raise _bad(
                "A disc of constant stress needs the pull of the blades: give blade_mass and blades."
            )
        edge = (
            pull * t / s
        )  # thickness at the rim that turns the pull of the blades into the same stress
        out["profile"] = [
            {"r": b * k / 4, "thickness": edge * math.exp(c * b * b * (1 - (k / 4) ** 2) / (2 * s))}
            for k in range(5)
        ]
        text.append(
            f"at a constant {fmt_sig(s / 1e6, 3)} MPa: {fmt_sig(out['profile'][0]['thickness'] * 1e3, 3)} mm "
            "thick at the centre, "
            f"{fmt_sig(edge * 1e3, 3)} mm at the rim"
        )
    _set(
        ctx,
        out,
        {
            "stress stress_spin stress_blades stress_heat rim_pull rim_hoop mean_hoop": "Pa",
            "rim_speed": "m/s",
            "rim_growth": "m",
            "mass": "kg",
            "burst_rpm": "rpm",
            "profile": "r m, thickness m",
        },
    )
    ctx.formula = (
        "solid: s = (3 + v)/8 rho w^2 b^2 + q; bore: s = rho w^2 ((3 + v) b^2 + (1 - v) a^2)/4 + 2 q "
        "b^2/(b^2 - a^2); hot rim: E a dT/4, with a "
        "bore /2; burst: mean hoop stress = ultimate; constant stress: t = t_rim exp(rho w^2 (b^2 - r^2)/(2 s))"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Flat disc of even thickness, temperature that grows with the square of the radius. The strength is "
        "that of the hot material. Slots and "
        "holes concentrate the stress. A disc that bursts kills: guard, overspeed test, nobody in its plane."
    )
    return out


# ------------------------------------------------------------------ rocket nozzle


def _area_ratio(mach: float, g: float) -> float:
    return (2 / (g + 1) * (1 + (g - 1) / 2 * mach**2)) ** ((g + 1) / (2 * (g - 1))) / mach


@op(
    "rocket_nozzle",
    (
        "thrust",
        "chamber_pressure",
        "chamber_temperature",
        "gamma",
        "molar_mass",
        "ambient_pressure",
        "expansion_ratio",
        "exit_pressure",
        "combustion_efficiency",
        "nozzle_efficiency",
        "half_angle",
        "L_star",
        "contraction_ratio",
        "mixture_ratio",
        "wall_temperature",
    ),
)
def _nozzle(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    from scipy.optimize import brentq

    f, pc = need(p, "thrust", "force"), need(p, "chamber_pressure", "pressure")
    tc = celsius(p, "chamber_temperature") + 273.15
    g, mol = need(p, "gamma", None), need(p, "molar_mass", "molar_mass")
    if g <= 1:
        raise _bad("params.gamma is above 1: 1.15 to 1.25 for burnt propellants.")
    pa = _opt(p, "ambient_pressure", "pressure", _ATM)
    gas = _R / mol
    crit = ((g + 1) / 2) ** (g / (g - 1))
    if pc <= crit * pa:
        raise _bad(
            f"The gas does not reach the speed of sound: the chamber needs more than {crit * pa / 1e5:.3g} bar."
        )
    if p.get("expansion_ratio") is not None:
        if p.get("exit_pressure") is not None:
            raise _bad("Give expansion_ratio or exit_pressure, not both.")
        eps = need(p, "expansion_ratio", None)
        if not 1 < eps <= 1000:
            raise _bad("params.expansion_ratio, area of the exit over the throat: 1 to 1000.")
        mach = float(brentq(lambda x: _area_ratio(x, g) - eps, 1 + 1e-9, 60.0, xtol=1e-13))  # type: ignore[arg-type]
        pe = pc * (1 + (g - 1) / 2 * mach**2) ** (-g / (g - 1))
    else:
        pe = number(p, "exit_pressure", "pressure", pa)
        if pe <= 0 or pe >= pc / crit:
            raise _bad(
                "params.exit_pressure is above 0 and below the throat's. In a vacuum give expansion_ratio."
            )
        mach = math.sqrt(2 / (g - 1) * ((pc / pe) ** ((g - 1) / g) - 1))
        eps = _area_ratio(mach, g)
    eta_c, eta_n = (
        share(p, "combustion_efficiency", 0.95),
        share(p, "nozzle_efficiency", 0.98),
    )
    half = number(p, "half_angle", None, 15.0)
    if not 5 <= half <= 30:
        raise _bad("params.half_angle of the cone in degrees: 12 to 18, 15 as a rule.")
    spread = (1 + math.cos(math.radians(half))) / 2
    ideal_star = math.sqrt(gas * tc / g) * ((g + 1) / 2) ** ((g + 1) / (2 * (g - 1)))
    star = ideal_star * eta_c
    ve = math.sqrt(2 * g / (g - 1) * gas * tc * (1 - (pe / pc) ** ((g - 1) / g)))
    moving = ve / ideal_star
    cf = spread * eta_n * moving + eps * (pe - pa) / pc
    if cf <= 0:
        raise _bad("No thrust: the nozzle is far too wide for this ambient pressure.")
    at = f / (cf * pc)
    m = pc * at / star
    dt, de = math.sqrt(4 * at / math.pi), math.sqrt(4 * at * eps / math.pi)
    out: dict[str, Any] = {
        "throat_diameter": dt,
        "exit_diameter": de,
        "expansion_ratio": eps,
        "exit_pressure": pe,
        "exit_mach": mach,
        "exhaust_speed_ideal": ve,
        "c_star": star,
        "thrust_coefficient": cf,
        "mass_flow": m,
        "isp": f / (m * _G),
        "isp_vacuum": (f + pa * eps * at) / (m * _G),
        "cone_length": (de - dt) / 2 / math.tan(math.radians(half)),
    }
    text = [
        (
            f"throat {fmt_sig(dt * 1e3, 4)} mm, exit {fmt_sig(de * 1e3, 4)} mm, cone "
            f"{fmt_sig(out['cone_length'] * 1e3, 4)} mm long"
        ),
        f"{fmt_sig(m, 4)} kg/s, specific impulse {fmt_sig(out['isp'], 4)} s",
    ]
    if p.get("mixture_ratio") is not None:
        mr = need(p, "mixture_ratio", None)
        out |= {"oxidizer_flow": m * mr / (1 + mr), "fuel_flow": m / (1 + mr)}
        text.append(
            f"oxidizer {fmt_sig(out['oxidizer_flow'], 4)} kg/s, fuel {fmt_sig(out['fuel_flow'], 4)} kg/s"
        )
    if p.get("L_star") is not None:
        vol = need(p, "L_star", "length") * at
        ratio = number(p, "contraction_ratio", None, 6.0)
        if ratio <= 1:
            raise _bad(
                "params.contraction_ratio, area of the chamber over the throat: 3 to 10, more for small engines."
            )
        out |= {
            "chamber_volume": vol,
            "chamber_diameter": dt * math.sqrt(ratio),
            "chamber_length": vol / (ratio * at),
        }
        text.append(
            f"chamber {fmt_sig(out['chamber_diameter'] * 1e3, 4)} mm wide and "
            f"{fmt_sig(out['chamber_length'] * 1e3, 4)} mm long as a cylinder"
        )
    elif p.get("contraction_ratio") is not None:
        raise _bad("params.contraction_ratio goes with L_star, volume of the chamber over throat.")
    # heat at the throat, Bartz, radius of the throat in the axis = throat diameter / 2
    wall = celsius(p, "wall_temperature", 500.0) + 273.15
    cp, pr = g * gas / (g - 1), 4 * g / (9 * g - 5)
    mu = 1.184e-7 * math.sqrt(mol * 1e3) * tc**0.6
    warm = 1 + (g - 1) / 2
    sigma = 1 / ((0.5 * wall / tc * warm + 0.5) ** 0.68 * warm**0.12)
    film = 0.026 / dt**0.2 * mu**0.2 * cp / pr**0.6 * (pc / star) ** 0.8 * 2**0.1 * sigma  # D/R = 2
    near = tc * eta_c**2 * (1 + pr ** (1 / 3) * (g - 1) / 2) / warm
    if near <= wall:
        raise _bad(
            "params.wall_temperature is above that of the gas: give the wall, 300 to 900 C by material."
        )
    out |= {"film_coefficient_throat": film, "heat_flux_throat": film * (near - wall)}
    text.append(f"heat at the throat {fmt_sig(out['heat_flux_throat'] / 1e6, 3)} MW/m2")
    if pa and pe < 0.4 * pa:
        ctx.warn(
            "The gas leaves below 0.4 of the ambient pressure: it separates from the wall. Less expansion_ratio."
        )
    _set(
        ctx,
        out,
        {
            "throat_diameter exit_diameter cone_length chamber_diameter chamber_length": "m",
            "exit_pressure": "Pa",
            "exhaust_speed_ideal c_star": "m/s",
            "mass_flow oxidizer_flow fuel_flow": "kg/s",
            "isp isp_vacuum": "s",
            "chamber_volume": "m3",
            "film_coefficient_throat": "W/(m2*K)",
            "heat_flux_throat": "W/m2",
        },
    )
    ctx.formula = (
        "c* = sqrt(R T/g) ((g + 1)/2)^((g + 1)/(2 (g - 1))); ve = sqrt(2 g/(g - 1) R T (1 - (pe/pc)^((g - "
        "1)/g))); F = Cf pc At; m = pc At/c*; "
        "Bartz: h = 0.026/Dt^0.2 (mu^0.2 cp/Pr^0.6) (pc/c*)^0.8 (Dt/R)^0.1 s"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "chamber_temperature, gamma and molar_mass come from a combustion program for the propellants. Bartz "
        "is often 20 to 40 % off. A study on "
        "paper: a pressurised chamber can explode; firing one needs permits, a test site, a remote start and experts."
    )
    return out
