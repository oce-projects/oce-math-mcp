"""eng_calc: machines that carry different heads: print, mill, laser, grip (D180).

Formulas: beams with two equal loads for round shafts, life (C / P)^3 of ball bushings on a rating of 50 or 100 km;
Hertz contact of a ball on a flat for the three balls and three V grooves of A. H. Slocum, Precision Machine Design
(1992); curve of a fan against the square law of a duct; heat balance and centre temperature of a cylinder (first term
of the series of Incropera, chapter 5) for a hot end; natural convection of horizontal plates (simplified McAdams) and
radiation for a heated bed; focus of a Gaussian beam and nominal ocular hazard distance (IEC 60825-1); friction and
suction grips; cantilevers for end mills and thin walls.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need, qty, temperature
from .eng_design import number, op, sentence, share
from .eng_llm import _bad, _count, _opt

_G = 9.80665
_SIGMA = 5.670374419e-8
_K0 = 273.15


def _mm(x: float, digits: int = 3) -> str:
    return f"{fmt_sig(x * 1e3, digits)} mm"


def _units(ctx: Ctx, out: dict[str, Any], **groups: str) -> None:
    """Units given as unit=keys, for the keys that are in the result."""
    names = {
        "m": "m",
        "Pa": "Pa",
        "N": "N",
        "W": "W",
        "s": "s",
        "ms": "m/s",
        "deg": "deg",
        "km": "km",
        "K": "K",
        "C": "C",
        "A": "A",
        "J": "J",
        "kg": "kg",
        "m3s": "m3/s",
        "m2": "m2",
        "Nm": "N*m",
        "Nperm": "N/m",
        "Wm2": "W/m2",
    }
    ctx.units = {k: names[u] for u, ks in groups.items() for k in ks.split() if k in out}


# ------------------------------------------------------------------ round shafts with ball bushings

_CONTACT = {1: 1.0, 2: 0.81, 3: 0.72}


@op(
    "shaft_guide",
    (
        "force",
        "span",
        "d",
        "shafts",
        "shaft_spacing",
        "offset",
        "bushings_per_shaft",
        "bushing_spacing",
        "ends",
        "E",
        "rho",
        "limit",
        "tilt_limit_deg",
        "C",
        "load_factor",
        "reference_km",
        "distance",
    ),
)
def _guide(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    force, span, d = need(p, "force", "force"), need(p, "span", "length"), need(p, "d", "length")
    shafts = _count(p, "shafts", 2)
    per = _count(p, "bushings_per_shaft", 2)
    gap = _opt(p, "bushing_spacing", "length", 0.0)
    if gap >= span:
        raise _bad("params.bushing_spacing must be shorter than the span.")
    if gap > 0 and per == 1:
        raise _bad("One bushing on each shaft has no bushing_spacing.")
    part = 1 / shafts
    offset = _opt(p, "offset", "length", 0.0)
    if offset > 0:
        if shafts != 2:
            raise _bad("params.offset is for 2 shafts.")
        part += offset / need(p, "shaft_spacing", "length")
    e, inertia = number(p, "E", "pressure", 205e9), math.pi * d**4 / 64
    f = force * part
    half, a = f / 2, (span - gap) / 2
    clamped = choice(p, "ends", ("supported", "clamped"), "supported") == "clamped"
    if clamped:
        inner = half * a * a / span
        end = half * a * (span - a) / span
        sag = half * a * a * (3 * span - 4 * a) / (24 * e * inertia)
    else:
        inner, end = half * a, 0.0
        sag = half * a * (3 * span**2 - 4 * a * a) / (24 * e * inertia)
    tilt = inner * gap / 2 / (e * inertia)
    under = sag - inner * (gap / 2) ** 2 / (2 * e * inertia)
    weight = number(p, "rho", "density", 7850.0) * math.pi / 4 * d * d * _G
    own = weight * span**4 / ((384 if clamped else 76.8) * e * inertia)
    out: dict[str, Any] = {
        "shaft_force": f,
        "deflection": under,
        "deflection_middle": sag,
        "own_weight_deflection": own,
        "bushing_tilt_deg": math.degrees(tilt),
        "bending_stress": max(inner, end) * 32 / (math.pi * d**3),
        "stiffness": force / under,
    }
    text = [
        f"the most loaded shaft takes {fmt_sig(f, 3)} N and bends {_mm(under)} under the carriage",
        f"its own weight bends it {_mm(own)}",
    ]
    ok = True
    limit = qty(p, "limit", "length", need=False)
    if limit is not None:
        out["d_needed"] = d * (under / limit) ** 0.25
        ok = under <= limit
        text.append(f"for {_mm(limit)} the shaft must be at least {_mm(out['d_needed'])} thick")
    top = number(p, "tilt_limit_deg", None, 0.5)
    if math.degrees(tilt) > top:
        ok = False
        ctx.warn(
            f"The shaft tilts more than {fmt_sig(top, 3)} deg in the bushing: it wears at its edges."
        )
    if p.get("C") is not None:
        load = f / per * number(p, "load_factor", None, 1.2)
        life = (_CONTACT.get(per, 0.66) * need(p, "C", "force") / load) ** 3 * number(
            p, "reference_km", None, 50.0
        )
        out |= {"bushing_force": f / per, "life_km": life}
        text.append(f"bushings live {fmt_sig(life, 3)} km")
        if p.get("distance") is not None:
            ok = ok and life * 1e3 >= need(p, "distance", "length")
    out["ok"] = ok
    text.append("suitable" if ok else "not suitable")
    _units(ctx, out, N="shaft_force bushing_force", m="deflection deflection_middle own_weight_deflection d_needed",
           deg="bushing_tilt_deg", Pa="bending_stress", Nperm="stiffness", km="life_km")  # fmt: skip
    ctx.formula = (
        "two loads F/2 at a = (L - s)/2 from the ends; supported: M = F a / 2, middle F a (3 L^2 - 4 a^2) / (48 E I); clamped: "
        "F a^2 (3 L - 4 a) / (48 E I); life = (f_C C / (f_W P))^3 reference distance"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Only the bending of the shafts, with the carriage in the middle: clearance of the bushings, blocks and frame add to it."
    )
    if p.get("C") is not None and p.get("reference_km") is None:
        ctx.warn(
            "reference_km not given: 50 km. A catalogue that rates C on 100 km (ISO 14728) needs reference_km 100."
        )
    return out


# ------------------------------------------------------------------ exchangeable heads: three balls and three grooves


@op(
    "kinematic_coupling",
    (
        "ball_d",
        "radius",
        "preload",
        "force",
        "arm",
        "pull",
        "torque",
        "E",
        "nu",
        "yield_stress",
        "safety",
    ),
)
def _coupling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, radius = need(p, "ball_d", "length"), need(p, "radius", "length")
    side, arm = _opt(p, "force", "force", 0.0), _opt(p, "arm", "length", 0.0)
    pull, torque = _opt(p, "pull", "force", 0.0), _opt(p, "torque", "torque", 0.0)
    lateral = 2 * side / 3 + torque / (3 * radius)
    tilt = 2 * side * arm / (3 * radius)
    least = 3 * (lateral + tilt) + pull
    safety = number(p, "safety", None, 1.5)
    preload = (
        number(p, "preload", "force", least * safety) if least > 0 else need(p, "preload", "force")
    )
    vertical = (preload - pull) / 3
    top = (preload / 3 + tilt + lateral) / math.sqrt(2)
    e, nu = number(p, "E", "pressure", 205e9), number(p, "nu", None, 0.29)
    if nu >= 0.5:
        raise _bad("params.nu is below 0.5.")
    star = e / (2 * (1 - nu * nu))

    def hertz(n: float) -> tuple[float, float, float]:
        a = (3 * n * d / 2 / (4 * star)) ** (1 / 3)
        return a, 3 * n / (2 * math.pi * a * a), a * a / (d / 2)

    a, peak, _ = hertz(top)
    rest = preload / 3 / math.sqrt(2)
    _, _, sink = hertz(rest)
    allowed = 1.6 * number(p, "yield_stress", "pressure", 1.5e9)
    holds = vertical - tilt >= lateral
    out: dict[str, Any] = {
        "preload": preload,
        "preload_needed": least,
        "contact_force_max": top,
        "contact_radius": a,
        "contact_pressure": peak,
        "contact_pressure_allowed": allowed,
        "stiffness": 3 * 1.5 * rest / sink,
        "ball_d_min": d * (peak / allowed) ** 1.5,
        "ok": holds and peak <= allowed,
    }
    _units(ctx, out, N="preload preload_needed contact_force_max", m="contact_radius ball_d_min",
           Pa="contact_pressure contact_pressure_allowed", Nperm="stiffness")  # fmt: skip
    ctx.formula = (
        "3 balls at 120 deg in V grooves of 90 deg: preload > 2 F + 2 F h / R + T / R + pull; contact force = "
        "(vertical + side) / "
        "sqrt(2); Hertz p = 3 N / (2 pi a^2), a^3 = 3 N r / (4 E*), allowed 1.6 yield"
    )
    ctx.formatted = sentence(
        [
            f"the head stays seated with at least {fmt_sig(least, 3)} N, here {fmt_sig(preload, 3)} N",
            f"contact pressure {fmt_sig(peak / 1e6, 4)} MPa, allowed {fmt_sig(allowed / 1e6, 4)} MPa",
            f"vertical stiffness {fmt_sig(out['stiffness'] / 1e6, 3)} N/um",
            "suitable" if out["ok"] else "not suitable",
        ]
    )
    if not holds:
        ctx.warn("The head lifts out of a groove: more preload or a wider circle of balls.")
    if peak > allowed:
        ctx.warn(
            f"The contact is marked for ever: balls of at least {_mm(out['ball_d_min'])} or harder grooves."
        )
    ctx.warn(
        "Worst direction of the side force, no friction. Hardened steel or carbide on both sides: an aluminium or plastic groove "
        "needs its own yield_stress and E, or steel pins."
    )
    return out


# ------------------------------------------------------------------ fan with a duct


@op(
    "fan_duct",
    (
        "curve",
        "p_max",
        "Q_max",
        "fans",
        "arrangement",
        "outlet_area",
        "loss_coefficient",
        "known_flow",
        "known_drop",
        "rho",
        "target_speed",
    ),
)
def _fan(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("curve") is not None:
        raw = p["curve"]
        if (
            not isinstance(raw, list)
            or len(raw) < 2
            or any(
                not isinstance(r, list)
                or len(r) != 2
                or any(isinstance(x, bool) or not isinstance(x, int | float) for x in r)
                for r in raw
            )
        ):
            raise _bad(
                "params.curve: rows [flow in m3/s, pressure in Pa], at least 2, from the data sheet."
            )
        pts = sorted([float(a), float(b)] for a, b in raw)
        q, h = np.array([r[0] for r in pts]), np.array([r[1] for r in pts])
        if q[0] != 0 or h[-1] != 0 or np.any(np.diff(q) <= 0) or np.any(np.diff(h) > 0):
            raise _bad(
                "params.curve starts at flow 0, ends at pressure 0, and its pressure never rises with the flow."
            )
    else:
        q = np.array([0.0, need(p, "Q_max", "flow_rate")])
        h = np.array([need(p, "p_max", "pressure"), 0.0])
        ctx.warn(
            "Curve taken as a straight line between p_max and Q_max: an axial fan gives less in the middle. Use curve."
        )
    fans = _count(p, "fans", 1)
    if choice(p, "arrangement", ("parallel", "series"), "parallel") == "parallel":
        q = q * fans
    else:
        h = h * fans
    area, rho = need(p, "outlet_area", "area"), number(p, "rho", "density", 1.2)
    if (p.get("known_flow") is None) != (p.get("known_drop") is None):
        raise _bad("known_flow and known_drop go together: one point of the duct, from a test or a simulation.")  # fmt: skip
    if p.get("known_flow") is not None:
        if p.get("loss_coefficient") is not None:
            raise _bad("Give loss_coefficient, or known_flow and known_drop.")
        k = need(p, "known_drop", "pressure") / need(p, "known_flow", "flow_rate") ** 2
    else:
        k = rho / 2 * (1 + _opt(p, "loss_coefficient", None, 0.5)) / area**2
    lo, hi = 0.0, float(q[-1])
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if float(np.interp(mid, q, h)) > k * mid * mid else (lo, mid)
    flow = (lo + hi) / 2
    speed, free = flow / area, flow / float(q[-1])
    out: dict[str, Any] = {
        "flow": flow,
        "pressure": k * flow * flow,
        "outlet_speed": speed,
        "share_of_free_flow": free,
        "air_power": k * flow**3,
        "jet_force": rho * flow * speed,
    }
    text = [
        f"the fan gives {fmt_sig(flow * 6e4, 3)} L/min at {fmt_sig(k * flow * flow, 3)} Pa, {fmt_sig(100 * free, 3)} % "
        "of its free flow",
        f"the air leaves at {fmt_sig(speed, 3)} m/s",
    ]
    if p.get("target_speed") is not None:
        want = need(p, "target_speed", "velocity")
        out["ok"] = speed >= want
        # the same duct with another outlet: k A^2 stays, the speed v solves fan(v A) = k A^2 v^2
        drop = k * area**2 * want**2
        if drop < h[0]:
            out["outlet_area_max"] = float(np.interp(-drop, -h, q)) / want
            text.append(
                f"for {fmt_sig(want, 3)} m/s the outlet has at most {fmt_sig(out['outlet_area_max'] * 1e6, 3)} mm2"
            )
        else:
            text.append(f"this fan cannot give {fmt_sig(want, 3)} m/s")
    _units(
        ctx,
        out,
        m3s="flow",
        Pa="pressure",
        ms="outlet_speed",
        W="air_power",
        N="jet_force",
        m2="outlet_area_max",
    )
    ctx.formula = "fan(Q) = k Q^2; k = rho (1 + losses) / (2 A^2), or known drop / known flow^2"
    ctx.formatted = sentence(text)
    if free < 0.4:
        ctx.warn(
            "Below about 40 % of the free flow an axial fan stalls: noise and an uncertain flow. Larger outlet or a radial fan."
        )
    ctx.warn(
        "The shape decides loss_coefficient: 0.2 smooth and tapering, 0.5 usual, 1.5 or more with sharp bends. "
        "Simulate or measure it."
    )
    return out


# ------------------------------------------------------------------ hot end

# density, specific heat with the softening, thermal conductivity, usual temperature of the nozzle (C)
_MELT = {
    "PLA": (1240.0, 2000.0, 0.19, 210.0),
    "PETG": (1270.0, 2000.0, 0.22, 240.0),
    "ABS": (1050.0, 2200.0, 0.18, 245.0),
    "ASA": (1070.0, 2200.0, 0.18, 250.0),
    "PC": (1200.0, 1900.0, 0.2, 280.0),
    "PA": (1140.0, 2700.0, 0.25, 260.0),
}


@op(
    "hotend_power",
    (
        "material",
        "flow",
        "print_speed",
        "line_width",
        "layer_height",
        "filament_d",
        "melt_length",
        "T_nozzle",
        "T_room",
        "loss",
        "heater_power",
        "rho",
        "cp",
        "k",
        "core_share",
    ),
)
def _hotend(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rho, cp, k, usual = _MELT[choice(p, "material", tuple(_MELT), "PLA")]
    rho, cp = number(p, "rho", "density", rho), number(p, "cp", "specific_heat", cp)
    k = number(p, "k", "thermal_conductivity", k)
    hot = temperature(p, "T_nozzle", need=False) or usual + _K0
    room = temperature(p, "T_room", need=False) or 298.15
    if hot <= room:
        raise _bad("params.T_nozzle must be above T_room.")
    if p.get("flow") is not None:
        flow = need(p, "flow", "flow_rate")
    else:
        flow = (
            need(p, "print_speed", "velocity")
            * need(p, "line_width", "length")
            * need(p, "layer_height", "length")
        )
    d = number(p, "filament_d", "length", 1.75e-3)
    length = number(p, "melt_length", "length", 12e-3)
    core = share(p, "core_share", 0.9)
    if core >= 1:
        raise _bad("params.core_share is below 1: the core never gets the whole temperature.")
    melt = rho * flow * cp * (hot - room)
    loss = _opt(p, "loss", "power", 10.0)
    # centre of a long cylinder: 1 - share = 1.6020 exp(-2.4048^2 Fo)
    fo = math.log(1.6020 / (1 - core)) / 2.4048**2
    seconds = fo * (d / 2) ** 2 * rho * cp / k
    area = math.pi / 4 * d * d
    most = area * length / seconds
    out: dict[str, Any] = {
        "flow": flow,
        "melt_power": melt,
        "power": melt + loss,
        "heater_suggested": (melt + loss) / 0.7,
        "filament_speed": flow / area,
        "heating_time": seconds,
        "melt_length_needed": flow / area * seconds,
        "flow_max": most,
        "ok": flow <= most,
    }
    if p.get("heater_power") is not None:
        out["ok"] = out["ok"] and need(p, "heater_power", "power") >= melt + loss
    _units(ctx, out, m3s="flow flow_max", W="melt_power power heater_suggested", ms="filament_speed", s="heating_time",
           m="melt_length_needed")  # fmt: skip
    ctx.formula = (
        "P = rho Q cp (T_nozzle - T_room) + losses; core of the filament: 1 - share = 1.602 exp(-5.783 k t / "
        "(rho cp r^2))"
    )
    ctx.formatted = sentence(
        [
            f"{fmt_sig(flow * 1e9, 3)} mm3/s take {fmt_sig(melt, 3)} W in the plastic, {fmt_sig(melt + loss, 3)} W with "
            "the losses",
            f"the melt zone needs {_mm(out['melt_length_needed'])}",
            f"with {_mm(length)} at most about {fmt_sig(most * 1e9, 3)} mm3/s",
            "suitable" if out["ok"] else "not suitable",
        ]
    )
    if p.get("melt_length") is None:
        ctx.warn(
            "melt_length not given: 12 mm. Measure the part of the channel inside the heated block and the nozzle."
        )
    ctx.warn(
        "Smooth round channel, wall at the temperature of the nozzle; inner fins or a copper core melt more. The real limit is "
        "measured: raise the flow until the extruded weight falls."
    )
    return out


# ------------------------------------------------------------------ heated bed


@op(
    "heated_bed",
    (
        "width",
        "length",
        "T_bed",
        "T_room",
        "mass",
        "cp",
        "power",
        "time",
        "emissivity",
        "insulation",
        "insulation_k",
        "voltage",
        "thickness",
        "E",
        "expansion",
        "supports_span",
        "load",
    ),
)
def _bed(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    w, le = need(p, "width", "length"), need(p, "length", "length")
    hot, room = temperature(p, "T_bed"), temperature(p, "T_room", need=False) or 298.15
    assert hot is not None
    if hot <= room:
        raise _bad("params.T_bed must be above T_room.")
    heat = need(p, "mass", "mass") * number(p, "cp", "specific_heat", 900.0)
    eps = share(p, "emissivity", 0.9)
    area, side = w * le, w * le / (2 * (w + le))
    thick, cond = _opt(p, "insulation", "length", 0.0), number(p, "insulation_k", "thermal_conductivity", 0.04)  # fmt: skip

    def loss(t: float) -> tuple[float, float]:
        dt = t - room
        if dt <= 0:
            return 0.0, 0.0
        rad = eps * _SIGMA * (t * t + room * room) * (t + room)
        above = 1.32 * (dt / side) ** 0.25 + rad
        below = 0.59 * (dt / side) ** 0.25 + rad
        return above * area * dt, area * dt / (1 / below + thick / cond)

    def warm(power: float) -> float:
        t = np.linspace(room, hot, 801)
        net = np.array([power - sum(loss(float(x))) for x in t])
        return math.inf if net.min() <= 0 else float(np.trapezoid(heat / net, t))

    up, down = loss(hot)
    keep = up + down
    if (p.get("power") is None) == (p.get("time") is None):
        raise _bad("Give power (to have the time) or time (to have the power), not both.")
    if p.get("power") is not None:
        power = need(p, "power", "power")
    else:
        want = need(p, "time", "time")
        lo, hi = keep, keep + 2 * heat * (hot - room) / want
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if warm(mid) > want else (lo, mid)
        power = (lo + hi) / 2
    seconds = warm(power)
    out: dict[str, Any] = {
        "power": power,
        "holding_power": keep,
        "loss_above": up,
        "loss_below": down,
        "heating_time": None if math.isinf(seconds) else seconds,
        "power_density": power / area,
        "ok": not math.isinf(seconds),
    }
    text = [
        f"{fmt_sig(power, 3)} W, {fmt_sig(power / area / 1e4, 3)} W/cm2",
        f"to stay at {fmt_sig(hot - _K0, 3)} C it takes {fmt_sig(keep, 3)} W",
        "it never gets there"
        if math.isinf(seconds)
        else f"it is hot in {fmt_sig(seconds / 60, 3)} min",
    ]
    grow = number(p, "expansion", "thermal_expansion", 23e-6) * (hot - room) * max(w, le)
    if p.get("thickness") is not None:
        out["growth"] = grow
        text.append(f"it grows by {fmt_sig(grow * 1e3, 3)} mm: slots or springs at the supports")
        if p.get("supports_span") is not None:
            t, far = need(p, "thickness", "length"), need(p, "supports_span", "length")
            stiff = number(p, "E", "pressure", 70e9) * t**3 / (12 * (1 - 0.33**2))
            weight = (need(p, "mass", "mass") * 9.80665 + _opt(p, "load", "force", 0.0)) / area
            out["sag"] = 0.0256 * weight * far**4 / stiff
            text.append(f"it sags by {fmt_sig(out['sag'] * 1e6, 3)} um between the supports")
    volts = qty(p, "voltage", "voltage", need=False)
    if volts is not None:
        out["current"] = power / volts
        text.append(f"{fmt_sig(out['current'], 3)} A at {fmt_sig(volts, 3)} V")
        if volts > 50:
            ctx.warn(
                "Mains voltage on a moving metal plate: earth the plate, residual current device, thermal fuse in "
                "series fixed to the "
                "plate, and a check by a qualified electrician."
            )
    _units(
        ctx,
        out,
        W="power holding_power loss_above loss_below",
        s="heating_time",
        Wm2="power_density",
        A="current",
        m="growth sag",
    )
    ctx.formula = (
        "m cp dT/dt = P - (h_above + h_below) A (T - T_room); h = 1.32 or 0.59 (dT / L)^0.25 + radiation, L = area / perimeter; "
        "insulation in series below"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Still air, plate at one temperature: a fan or a moving bed loses more. The surface of the glass comes later "
        "than the sensor."
    )
    return out


# ------------------------------------------------------------------ laser


@op(
    "laser_spot",
    (
        "power",
        "wavelength",
        "beam_d",
        "focal_length",
        "M2",
        "spot_d",
        "speed",
        "absorption",
        "rho",
        "cp",
        "T_change",
        "latent",
        "exposure_limit",
        "divergence_mrad",
        "thickness",
        "contour",
    ),
)
def _laser(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    power, lam = need(p, "power", "power"), need(p, "wavelength", "length")
    m2 = number(p, "M2", None, 1.3)
    if m2 < 1:
        raise _bad("params.M2 is at least 1, the ideal beam.")
    out: dict[str, Any] = {}
    given = qty(p, "spot_d", "length", need=False)
    if p.get("beam_d") is not None:
        beam, focal = need(p, "beam_d", "length"), need(p, "focal_length", "length")
        spot = 4 * m2 * lam * focal / (math.pi * beam)
        out["divergence_after_focus_mrad"] = 1e3 * beam / focal
        spread = beam / focal
        if given is not None:
            raise _bad("Give spot_d, or beam_d with focal_length.")
    elif given is not None:
        spot = given
        spread = 4 * m2 * lam / (math.pi * spot)
    else:
        raise _bad("Give spot_d, or beam_d with focal_length.")
    if p.get("divergence_mrad") is not None:
        spread = need(p, "divergence_mrad", None) / 1e3
    area = math.pi / 4 * spot * spot
    out |= {
        "spot_d": spot,
        "focus_depth": math.pi * spot * spot / (2 * m2 * lam),
        "irradiance": power / area,
    }
    text = [
        f"spot {fmt_sig(spot * 1e6, 3)} um, in focus over {_mm(out['focus_depth'])}",
        f"{fmt_sig(power / area / 1e10, 3)} MW/cm2",
    ]
    if p.get("speed") is not None:
        v = need(p, "speed", "velocity")
        out["energy_per_length"] = power / v
        out["fluence"] = power / (v * spot)
        text.append(f"{fmt_sig(power / v / 1e3, 3)} J/mm")
        if p.get("absorption") is not None:
            volume = need(p, "rho", "density") * (
                need(p, "cp", "specific_heat") * need(p, "T_change", None) + _opt(p, "latent", "specific_energy", 0.0)
            )  # fmt: skip
            out["depth_max"] = share(p, "absorption") * power / (v * spot * volume)
            text.append(f"at most {_mm(out['depth_max'])} deep in one pass")
            ctx.warn(
                "depth_max is an upper limit: all the absorbed heat stays in the cut. Metals conduct it away and thin "
                "deep cuts close."
            )
    if p.get("thickness") is not None:
        thick = need(p, "thickness", "length")
        volume = need(p, "rho", "density") * (
            need(p, "cp", "specific_heat") * need(p, "T_change", None) + _opt(p, "latent", "specific_energy", 0.0)
        )  # fmt: skip
        out["speed_max"] = share(p, "absorption") * power / (thick * spot * volume)
        text.append(f"through {_mm(thick)} at most {fmt_sig(out['speed_max'] * 60, 3)} m/min")
        if p.get("contour") is not None:
            out["cut_time"] = need(p, "contour", "length") / out["speed_max"]
        if thick > out["focus_depth"]:
            ctx.warn("Thicker than the depth of focus: the cut widens, a longer focal length.")
        ctx.warn(
            "speed_max is an upper limit: metals lead away half of the heat or more, so expect 30 to 60 % of it."
        )
    safe = qty(p, "exposure_limit", "irradiance", need=False)
    if safe is None and 400e-9 <= lam <= 700e-9:
        safe = 25.4
    if safe is not None:
        out["eye_hazard_distance"] = max(0.0, (math.sqrt(4 * power / (math.pi * safe)) - spot) / spread)  # fmt: skip
        text.append(f"dangerous to the eye up to {fmt_sig(out['eye_hazard_distance'], 3)} m")
    else:
        ctx.warn(
            "Invisible beam: the eye does not close. Give exposure_limit from IEC 60825-1 for the wavelength."
        )
    _units(
        ctx,
        out,
        m="spot_d focus_depth depth_max eye_hazard_distance",
        Wm2="irradiance",
        ms="speed_max",
        s="cut_time",
    )
    if "energy_per_length" in out:
        ctx.units = {**(ctx.units or {}), "energy_per_length": "J/m", "fluence": "J/m2"}
    if "divergence_after_focus_mrad" in out:
        ctx.units = {**(ctx.units or {}), "divergence_after_focus_mrad": "mrad"}
    ctx.formula = (
        "spot = 4 M^2 lambda f / (pi D); depth of focus = pi spot^2 / (2 M^2 lambda); depth = A P / (v spot rho (cp dT "
        "+ latent)); "
        "hazard distance = (sqrt(4 P / (pi limit)) - spot) / divergence"
    )
    ctx.formatted = sentence(text)
    if power > 0.5:
        ctx.warn(
            "Class 4 laser: closed cabin opaque to this wavelength, interlock on the door, fume extraction, fire "
            "watch. Never cut PVC "
            "(chlorine). Goggles are not the first protection."
        )
    return out


# ------------------------------------------------------------------ grippers


@op(
    "gripper_force",
    (
        "mass",
        "acceleration",
        "friction",
        "jaws",
        "safety",
        "kind",
        "surface",
        "pad_area",
        "vacuum",
        "cups",
        "offset",
        "pad_length",
    ),
)
def _gripper(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mass, acc = need(p, "mass", "mass"), _opt(p, "acceleration", "acceleration", 0.0)
    kind = choice(p, "kind", ("friction", "vacuum"), "friction")
    s = number(p, "safety", None, 2.0)
    load = mass * (_G + acc)
    out: dict[str, Any] = {"load": load}
    if kind == "friction":
        mu, jaws = number(p, "friction", None, 0.2), _count(p, "jaws", 2, lo=2)
        for key in ("vacuum", "cups", "surface"):
            if p.get(key) is not None:
                raise _bad(f"params.{key} is for kind vacuum.")
        each = load * s / (mu * jaws)
        offset = _opt(p, "offset", "length", 0.0)
        if offset > 0:
            # each pad carries the torque with friction on two points half a pad from its centre
            twist = load * offset * s * 2 / (mu * jaws * need(p, "pad_length", "length"))
            each = math.hypot(each, twist)
        out |= {"force_each_jaw": each, "force_total": each * jaws}
        text = [f"each of the {jaws} jaws presses with {fmt_sig(each, 3)} N"]
        if p.get("pad_area") is not None:
            out["pad_pressure"] = each / need(p, "pad_area", "area")
            text.append(f"{fmt_sig(out['pad_pressure'] / 1e6, 3)} MPa on the part")
        ctx.formula = "force of a jaw = safety m (g + a) / (friction x jaws); with an offset, combined with the twist of the pads"
    else:
        cups, depth = _count(p, "cups", 1), number(p, "vacuum", "pressure", 6e4)
        if depth > 101325:
            raise _bad("params.vacuum is the pressure below the air: at most 101325 Pa.")
        upright = choice(p, "surface", ("horizontal", "vertical"), "horizontal") == "vertical"
        pull = load * s / (number(p, "friction", None, 0.5) if upright else 1.0)
        area = pull / depth / cups
        out |= {"force_total": pull, "cup_area": area, "cup_d": math.sqrt(4 * area / math.pi)}
        text = [f"{cups} suction cup(s) of at least {_mm(out['cup_d'])}"]
        ctx.formula = (
            "suction force = safety m (g + a), divided by the friction on a vertical face; area = force / "
            "pressure difference"
        )
    _units(
        ctx, out, N="load force_each_jaw force_total", Pa="pad_pressure", m2="cup_area", m="cup_d"
    )
    ctx.formatted = sentence([f"load {fmt_sig(load, 3)} N", *text])
    if p.get("friction") is None and (kind == "friction" or p.get("surface") == "vertical"):
        ctx.warn(
            "friction not given: 0.2 for smooth jaws, 0.5 for suction cups. Oil halves it, rubber pads can double it: measure it."
        )
    ctx.warn(
        "If the power fails the part falls: spring-closed jaws or a vacuum reserve, and nobody under the load."
    )
    return out


# ------------------------------------------------------------------ milled parts


@op(
    "milled_part",
    (
        "tool_d",
        "pocket_depth",
        "corner_radius",
        "force",
        "limit",
        "E_tool",
        "wall_t",
        "wall_h",
        "wall_l",
        "E_part",
    ),
)
def _milled(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    depth = need(p, "pocket_depth", "length")
    force, limit = number(p, "force", "force", 50.0), number(p, "limit", "length", 5e-5)
    corner = qty(p, "corner_radius", "length", need=False)
    widest = None if corner is None else 2 * corner / 1.1
    if p.get("tool_d") is None and widest is None:
        raise _bad("Give tool_d, or the corner_radius of the pocket.")
    tool = number(p, "tool_d", "length", widest or 0.0)
    out_len = depth + 2e-3
    e = number(p, "E_tool", "pressure", 6e11)

    def bend(d: float) -> float:
        return force * out_len**3 / (3 * e * math.pi * (0.8 * d) ** 4 / 64)

    ok = bend(tool) <= limit
    out: dict[str, Any] = {
        "tool_d": tool,
        "tool_length_out": out_len,
        "length_over_diameter": out_len / tool,
        "tool_deflection": bend(tool),
        "tool_d_min": tool * (bend(tool) / limit) ** 0.25,
        "corner_radius_min": 1.1 * tool / 2,
    }
    text = [
        f"end mill of {_mm(tool)}, {_mm(out_len)} out of the holder, bends {_mm(bend(tool), 2)}",
        f"for {_mm(limit, 2)} it needs {_mm(out['tool_d_min'])}, so inner corners of at least "
        f"{_mm(0.55 * max(tool, out['tool_d_min']))}",
    ]
    if widest is not None:
        out["tool_d_max"] = widest
        if tool > widest * (1 + 1e-9):
            ok = False
            ctx.warn(
                "The end mill does not turn inside the corner: its radius must be smaller than corner_radius."
            )
    if p.get("wall_t") is not None:
        t, h = need(p, "wall_t", "length"), number(p, "wall_h", "length", depth)
        width = min(number(p, "wall_l", "length", 2 * h), 2 * h)
        soft = force * h**3 * 4 / (number(p, "E_part", "pressure", 7e10) * width * t**3)
        out |= {"wall_deflection": soft, "wall_t_min": t * (soft / limit) ** (1 / 3)}
        ok = ok and soft <= limit
        text.append(f"the wall bends {_mm(soft, 2)} and needs {_mm(out['wall_t_min'])}")
    out["ok"] = ok
    _units(
        ctx,
        out,
        m="tool_d tool_length_out tool_deflection tool_d_min tool_d_max corner_radius_min wall_deflection wall_t_min",
    )
    ctx.formula = (
        "end mill as a cantilever of 0.8 D: F L^3 / (3 E I); wall as a cantilever strip as wide as twice its "
        "height; corner radius >= 1.1 D / 2"
    )
    ctx.formatted = sentence([*text, "suitable" if ok else "not suitable"])
    if out_len / tool > 4:
        ctx.warn(
            "End mill longer than 4 diameters: lighter cuts, vibration. Open the corners, or cut the part from two sides."
        )
    ctx.warn(
        "Holder, spindle and machine bend too: add stiffness_chain. force comes from milling_force, its peak."
    )
    return out


# ------------------------------------------------------------------ heat of a stepper motor

_FRAME = {"NEMA14": 35.2e-3, "NEMA17": 42.3e-3, "NEMA23": 56.4e-3, "NEMA34": 86e-3}


@op(
    "stepper_heat",
    (
        "current",
        "resistance",
        "phases",
        "hold_share",
        "size",
        "length",
        "area",
        "h",
        "R_th",
        "T_room",
        "T_limit",
    ),
)
def _stepper(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    amps, ohms = need(p, "current", "current"), need(p, "resistance", "electrical_resistance")
    phases, hold = _count(p, "phases", 2), share(p, "hold_share", 1.0)
    room = temperature(p, "T_room", need=False) or 298.15
    limit = temperature(p, "T_limit", need=False) or 353.15
    if limit <= room:
        raise _bad("params.T_limit must be above T_room.")
    if p.get("R_th") is not None:
        rth = need(p, "R_th", "thermal_resistance")
    else:
        if p.get("area") is not None:
            area = need(p, "area", "area")
        else:
            side = _FRAME[choice(p, "size", tuple(_FRAME))]
            area = 4 * side * need(p, "length", "length") + side * side
        rth = 1 / (number(p, "h", "heat_transfer_coefficient", 12.0) * area)
        ctx.warn(
            "Resistance to the air estimated from the surface, in still air: a metal bracket cools better, a plastic "
            "one insulates. Measure the case."
        )
    # sine current: the rms of each phase is the peak over sqrt(2); copper gains 0.393 % each degree from 20 C
    cold = phases * (amps * hold) ** 2 / 2 * ohms
    base = 1 + 0.00393 * (room - 293.15)
    slope = cold * rth * 0.00393
    stable = slope < 1
    rise = cold * rth * base / (1 - slope) if stable else None
    room_rise = limit - room
    out: dict[str, Any] = {
        "loss": None if rise is None else rise / rth,
        "temperature_rise": rise,
        "case_temperature": None if rise is None else room + rise - _K0,
        "R_th": rth,
        "current_max": math.sqrt(
            2 * room_rise / (rth * phases * ohms * (base + 0.00393 * room_rise))
        )
        / hold,
        "ok": rise is not None and rise <= room_rise,
    }
    _units(ctx, out, W="loss", K="temperature_rise", C="case_temperature", A="current_max")
    ctx.units = {**(ctx.units or {}), "R_th": "K/W"}
    ctx.formula = (
        "loss = phases (I / sqrt(2))^2 R (1 + 0.00393 (T - 20 C)); rise = loss R_th; I is the peak current "
        "of the driver"
    )
    ctx.formatted = sentence(
        [
            "the motor overheats without end"
            if rise is None
            else f"{fmt_sig(rise / rth, 3)} W, case at {fmt_sig(room + rise - _K0, 3)} C in a room at {fmt_sig(room - _K0, 3)} C",
            f"for {fmt_sig(limit - _K0, 3)} C at most {fmt_sig(out['current_max'], 3)} A peak",
            "suitable" if out["ok"] else "not suitable",
        ]
    )
    ctx.warn(
        "Copper only: at high speed the iron adds heat. Printed brackets of PLA soften from 55-60 C, PETG from 70-80 C."
    )
    return out
