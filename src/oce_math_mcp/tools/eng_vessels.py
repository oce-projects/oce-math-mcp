"""eng_calc: boats, aircraft, drones and rockets, level 47 (D161).

Initial stability with GM = KB + BM - KG and the wall-sided formula; frictional resistance with the ITTC 1957 line;
Crouch's formula for planing boats; propeller by actuator disc and by the coefficients K_T and K_Q; anchor chain as a
catenary; steady flight with the parabolic polar, Breguet's range; hover of a rotor by momentum theory; Tsiolkovsky
and the flight of a rocket with drag, integrated step by step in the ISA atmosphere.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, integer, need, qty
from .eng_design import number, op, sentence, share
from .eng_llm import _bad, _opt

_G = 9.80665
_KNOT = 1852 / 3600


@op(
    "hull_stability",
    (
        "mass",
        "waterplane_inertia",
        "length",
        "beam",
        "waterplane_coefficient",
        "draft",
        "KB",
        "KG",
        "rho",
        "heel_deg",
        "moved_mass",
        "moved_distance",
        "free_surface_inertia",
    ),
)
def _stability(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, rho = need(p, "mass", "mass"), number(p, "rho", "density", 1025.0)
    vol = m / rho
    if p.get("waterplane_inertia") is not None:
        i = need(p, "waterplane_inertia", "area_moment")
    else:
        c = share(p, "waterplane_coefficient", 0.75)
        i = c * c * need(p, "length", "length") * need(p, "beam", "length") ** 3 / 12
        ctx.warn(
            "Inertia of the waterplane estimated with its coefficient squared: take it from the lines of the hull."
        )
    kb = (
        number(p, "KB", "length", 0.55 * need(p, "draft", "length"))
        if p.get("KB") is None
        else need(p, "KB", "length")
    )
    bm = i / vol
    gm = (
        kb
        + bm
        - need(p, "KG", "length")
        - _opt(p, "free_surface_inertia", "area_moment", 0.0) / vol
    )
    out: dict[str, Any] = {"displaced_volume": vol, "BM": bm, "KM": kb + bm, "GM": gm}
    text = f"GM = {fmt_sig(gm, 4)} m (KB {fmt_sig(kb, 4)} + BM {fmt_sig(bm, 4)} - KG)"
    if gm <= 0:
        ctx.warn("GM is not positive: the boat is unstable upright.")
    if p.get("heel_deg") is not None:
        a = math.radians(need(p, "heel_deg", None))
        gz = math.sin(a) * (gm + 0.5 * bm * math.tan(a) ** 2)
        out |= {"GZ": gz, "righting_moment": m * _G * gz}
        text += f"; at {fmt_sig(math.degrees(a), 4)} deg the righting moment is {fmt_sig(out['righting_moment'])} N m"
        if math.degrees(a) > 20:
            ctx.warn(
                "Above about 20 degrees, or when the deck goes under, the wall-sided formula no longer holds."
            )
    if p.get("moved_mass") is not None and gm > 0:
        out["heel_from_moved_mass_deg"] = math.degrees(
            math.atan(
                need(p, "moved_mass", "mass") * need(p, "moved_distance", "length") / (m * gm)
            )
        )
        text += f"; the moved mass heels it by {fmt_sig(out['heel_from_moved_mass_deg'], 4)} deg"
    ctx.units = {
        "displaced_volume": "m3",
        "BM": "m",
        "KM": "m",
        "GM": "m",
        "GZ": "m",
        "righting_moment": "N*m",
    }
    ctx.formula = "BM = I / V, GM = KB + BM - KG - i_free / V; GZ = sin(a) (GM + BM tan^2(a) / 2)"
    ctx.formatted = text + "."
    ctx.warn(
        "Initial stability only: the full curve, flooding and waves belong to a naval architect."
    )
    return out


@op(
    "hull_resistance",
    (
        "mode",
        "speed",
        "waterline_length",
        "wetted_area",
        "residuary_coefficient",
        "roughness_allowance",
        "rho",
        "nu",
        "propulsive_efficiency",
        "power",
        "mass",
        "crouch_c",
    ),
)
def _resistance(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if choice(p, "mode", ("displacement", "planing"), "displacement") == "planing":
        # Crouch: V [kn] = C / sqrt(displacement [lb] / shaft power [hp])
        c, lb = number(p, "crouch_c", None, 150.0), need(p, "mass", "mass") / 0.45359237
        if p.get("power") is not None:
            pw = need(p, "power", "power")
            v = c / math.sqrt(lb / (pw / 745.699872)) * _KNOT
        else:
            v = need(p, "speed", "velocity")
            pw = lb * (v / _KNOT / c) ** 2 * 745.699872
        ctx.units = {"speed": "m/s", "power": "W"}
        ctx.formula = (
            "Crouch: knots = C / sqrt(pounds / shaft hp); C about 150 family runabouts, 190 fast ones, 210 "
            "race boats"
        )
        ctx.formatted = f"{fmt_sig(v / _KNOT)} knots with {fmt_sig(pw / 1e3)} kW at the shaft."
        ctx.warn(
            "An empirical rule for planing boats already on the plane: the constant C comes from similar boats."
        )
        return {"speed": v, "knots": v / _KNOT, "power": pw}
    v, lw = need(p, "speed", "velocity"), need(p, "waterline_length", "length")
    rho, nu = number(p, "rho", "density", 1025.0), number(p, "nu", "kinematic_viscosity", 1.19e-6)
    re, fr = v * lw / nu, v / math.sqrt(_G * lw)
    if re < 1e5:
        raise _bad("Reynolds number too low for the ITTC line: check speed and length.")
    cf = 0.075 / (math.log10(re) - 2) ** 2
    ct = (
        cf
        + _opt(p, "roughness_allowance", None, 0.0004)
        + _opt(p, "residuary_coefficient", None, 0.0)
    )
    drag = 0.5 * rho * v * v * need(p, "wetted_area", "area") * ct
    hull = 0.4 * math.sqrt(_G * lw)
    out = {
        "reynolds": re,
        "froude": fr,
        "friction_coefficient": cf,
        "resistance": drag,
        "effective_power": drag * v,
        "shaft_power": drag * v / share(p, "propulsive_efficiency", 0.55),
        "hull_speed": hull,
        "knots": v / _KNOT,
    }
    ctx.units = {"resistance": "N", "effective_power": "W", "shaft_power": "W", "hull_speed": "m/s"}
    ctx.formula = (
        "C_F = 0.075 / (log10(Re) - 2)^2 (ITTC 1957); R = 0.5 rho v^2 S (C_F + C_A + C_R); P = R v / "
        "efficiency; hull speed at Froude 0.4"
    )
    ctx.formatted = (
        f"Resistance {fmt_sig(drag)} N at {fmt_sig(v / _KNOT)} knots (Froude {fmt_sig(fr, 3)}), shaft "
        f"power {fmt_sig(out['shaft_power'] / 1e3)} kW; hull speed {fmt_sig(hull / _KNOT, 3)} knots."
    )
    if p.get("residuary_coefficient") is None:
        ctx.warn(
            "Friction only: without residuary_coefficient (from a model test or a series) the waves are "
            "missing, and near the hull speed they are most of the resistance."
        )
    if fr > 0.4:
        ctx.warn(
            "Above the hull speed a displacement boat climbs its own wave: the power rises steeply."
        )
    return out


@op("propeller", ("mode", "thrust", "power", "D", "v", "rho", "K_T", "K_Q", "n", "pitch", "slip"))
def _propeller(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mode = choice(p, "mode", ("disc", "coefficients", "pitch"))
    out: dict[str, Any] = {}
    if mode == "pitch":
        n = need(p, "n", "angular_velocity") / (2 * math.pi)
        s = _opt(p, "slip", None, 0.0)
        if s >= 1:
            raise _bad("params.slip is a share below 1.")
        if p.get("pitch") is not None:
            out["speed"] = need(p, "pitch", "length") * n * (1 - s)
            ctx.formatted = (
                f"Speed {fmt_sig(out['speed'])} m/s ({fmt_sig(out['speed'] / _KNOT)} knots)."
            )
        else:
            out["pitch"] = need(p, "v", "velocity") / (n * (1 - s))
            ctx.formatted = (
                f"Pitch {fmt_sig(out['pitch'])} m ({fmt_sig(out['pitch'] / 0.0254, 4)} inches)."
            )
        ctx.units = {"speed": "m/s", "pitch": "m"}
        ctx.formula = "v = pitch x n x (1 - slip)"
        return out
    d, rho, v = need(p, "D", "length"), need(p, "rho", "density"), _opt(p, "v", "velocity", 0.0)
    if mode == "coefficients":
        n = need(p, "n", "angular_velocity") / (2 * math.pi)
        kt, kq = need(p, "K_T", None), need(p, "K_Q", None)
        t, q = kt * rho * n * n * d**4, kq * rho * n * n * d**5
        out = {"advance_ratio": v / (n * d), "thrust": t, "torque": q, "power": 2 * math.pi * n * q}
        out["efficiency"] = t * v / out["power"]
        ctx.formula = "T = K_T rho n^2 D^4, Q = K_Q rho n^2 D^5, J = v / (n D), efficiency = J K_T / (2 pi K_Q)"
    else:
        a = math.pi / 4 * d * d
        if p.get("thrust") is not None:
            t = need(p, "thrust", "force")
        else:  # power = T (v + w), w = half the added speed; increasing in T
            pw, lo, hi = need(p, "power", "power"), 0.0, 1.0
            f = lambda x: x * (v / 2 + math.sqrt(v * v / 4 + x / (2 * rho * a))) - pw  # noqa: E731
            while f(hi) < 0:
                hi *= 2
            for _ in range(200):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
            t = (lo + hi) / 2
        w = -v / 2 + math.sqrt(v * v / 4 + t / (2 * rho * a))
        out = {
            "thrust": t,
            "ideal_power": t * (v + w),
            "induced_speed": w,
            "disc_loading": t / a,
            "efficiency": v / (v + w) if v else 0.0,
        }
        ctx.formula = (
            "actuator disc: T = 2 rho A w (v + w), ideal P = T (v + w), efficiency v / (v + w)"
        )
        ctx.warn("Ideal limit: a real propeller needs 1.3 to 2 times this power.")
    ctx.units = {
        "thrust": "N",
        "torque": "N*m",
        "power": "W",
        "ideal_power": "W",
        "induced_speed": "m/s",
        "disc_loading": "Pa",
    }
    ctx.formatted = (
        f"Thrust {fmt_sig(out['thrust'])} N, power "
        f"{fmt_sig(out.get('power', out.get('ideal_power', 0.0)))} W, "
        + (
            f"efficiency {fmt_sig(100 * out['efficiency'], 4)} %."
            if v
            else "standing still: the efficiency counts only with a speed v."
        )
    )
    return out


@op(
    "anchor_chain",
    (
        "depth",
        "horizontal_force",
        "weight_per_length",
        "wind_speed",
        "wind_area",
        "drag_coefficient",
        "holding_power",
        "anchor_mass",
    ),
)
def _anchor(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    h, w = need(p, "depth", "length"), need(p, "weight_per_length", "line_load")
    if p.get("horizontal_force") is not None:
        f = need(p, "horizontal_force", "force")
    else:
        f = (
            0.5
            * 1.225
            * number(p, "drag_coefficient", None, 1.1)
            * need(p, "wind_area", "area")
            * need(p, "wind_speed", "velocity") ** 2
        )
    s = math.sqrt(h * h + 2 * h * f / w)
    a = f / w
    out: dict[str, Any] = {
        "horizontal_force": f,
        "chain_length": s,
        "scope": s / h,
        "horizontal_distance": a * math.asinh(s / a),
        "tension_at_bow": f + w * h,
    }
    text = (
        f"For {fmt_sig(f)} N at least {fmt_sig(s)} m of chain, {fmt_sig(s / h, 3)} times the depth; "
        f"tension at the bow {fmt_sig(out['tension_at_bow'])} N"
    )
    if p.get("anchor_mass") is not None:
        hold = need(p, "anchor_mass", "mass") * _G * need(p, "holding_power", None)
        out |= {"holding_force": hold, "holding_safety": hold / f}
        text += f"; the anchor holds {fmt_sig(hold)} N, safety {fmt_sig(hold / f, 3)}"
    ctx.units = {
        "horizontal_force": "N",
        "chain_length": "m",
        "horizontal_distance": "m",
        "tension_at_bow": "N",
        "holding_force": "N",
    }
    ctx.formula = "chain just lying at the anchor: s = sqrt(h^2 + 2 h H / w), T = H + w h, x = H/w asinh(s w / H)"
    ctx.formatted = text + "."
    ctx.warn(
        "w is the weight in water, about 0.87 of the weight in air for steel. depth is from the bow "
        "roller to the bottom at high tide. Gusts, waves and swinging add load: more chain."
    )
    return out


@op(
    "flight_performance",
    (
        "mass",
        "S",
        "span",
        "oswald",
        "Cd0",
        "CL_max",
        "rho",
        "power",
        "propeller_efficiency",
        "speed",
        "bank_deg",
        "fuel_mass",
        "specific_consumption",
        "battery_energy",
    ),
)
def _flight(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, s, b, cd0, rho = (
        need(p, "mass", "mass"),
        need(p, "S", "area"),
        need(p, "span", "length"),
        need(p, "Cd0", None),
        number(p, "rho", "density", 1.225),
    )
    w = m * _G
    ar = b * b / s
    k = 1 / (math.pi * ar * share(p, "oswald", 0.8))
    cl = math.sqrt(cd0 / k)

    def at(c: float) -> float:
        return math.sqrt(2 * w / (rho * s * c))

    def drag(v: float) -> float:
        q = 0.5 * rho * v * v
        return q * s * cd0 + k * w * w / (q * s)

    best = cl / (2 * cd0)
    vm = at(cl)
    vp = vm / 3**0.25
    out: dict[str, Any] = {
        "aspect_ratio": ar,
        "best_glide": best,
        "best_glide_speed": vm,
        "min_drag": w / best,
        "min_sink_speed": vp,
        "min_sink": drag(vp) * vp / w,
        "min_power": drag(vp) * vp,
    }
    parts = [
        (
            f"best glide {fmt_sig(best, 4)} at {fmt_sig(vm)} m/s, least sink {fmt_sig(out['min_sink'], 4)} "
            f"m/s at {fmt_sig(vp)} m/s"
        )
    ]
    if p.get("CL_max") is not None:
        n = 1 / math.cos(math.radians(_opt(p, "bank_deg", None, 0.0)))
        out |= {"stall_speed": at(need(p, "CL_max", None)) * math.sqrt(n), "load_factor": n}
        parts.append(
            f"stall at {fmt_sig(out['stall_speed'])} m/s"
            + (f" with a load factor of {fmt_sig(n, 3)}" if n > 1 else "")
        )
    eta = share(p, "propeller_efficiency", 0.75)
    if p.get("speed") is not None:
        v = need(p, "speed", "velocity")
        out |= {"drag": drag(v), "shaft_power": drag(v) * v / eta}
        parts.append(
            f"at {fmt_sig(v)} m/s drag {fmt_sig(out['drag'])} N, shaft power {fmt_sig(out['shaft_power'])} W"
        )
    if p.get("power") is not None:
        out["climb_rate"] = (need(p, "power", "power") * eta - out["min_power"]) / w
        parts.append(f"best climb {fmt_sig(out['climb_rate'], 4)} m/s")
        if out["climb_rate"] < 0:
            ctx.warn("Not enough power to fly level.")
    if p.get("battery_energy") is not None:
        out["range"] = need(p, "battery_energy", "energy") * eta * best / w
        parts.append(f"electric range {fmt_sig(out['range'] / 1e3)} km")
    elif p.get("fuel_mass") is not None:
        fuel = need(p, "fuel_mass", "mass")
        if fuel >= m:
            raise _bad("params.fuel_mass is part of the mass at take-off.")
        out["range"] = (
            eta * best / (_G * need(p, "specific_consumption", None)) * math.log(m / (m - fuel))
        )
        parts.append(f"range {fmt_sig(out['range'] / 1e3)} km")
    ctx.units = {
        "best_glide_speed": "m/s",
        "min_drag": "N",
        "min_sink_speed": "m/s",
        "min_sink": "m/s",
        "min_power": "W",
        "stall_speed": "m/s",
        "drag": "N",
        "shaft_power": "W",
        "climb_rate": "m/s",
        "range": "m",
    }
    ctx.formula = (
        "C_D = C_D0 + C_L^2 / (pi AR e); best L/D = 1 / (2 sqrt(C_D0 k)); stall sqrt(2 n W / (rho S "
        "C_Lmax)); range (Breguet) eta (L/D) / (g c) ln(m0/m1), c in kg/J; electric E eta (L/D) / W"
    )
    ctx.formatted = sentence(parts)
    ctx.warn("Still air, no reserves. An aircraft that flies needs its certification.")
    return out


@op(
    "multirotor_hover",
    (
        "mass",
        "rotors",
        "D",
        "rho",
        "figure_of_merit",
        "drive_efficiency",
        "battery_energy",
        "usable_fraction",
        "max_thrust",
        "payload",
    ),
)
def _hover(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m = need(p, "mass", "mass") + _opt(p, "payload", "mass", 0.0)
    z, d, rho = integer(p, "rotors", 1), need(p, "D", "length"), number(p, "rho", "density", 1.225)
    t = m * _G / z
    ideal = t**1.5 / math.sqrt(2 * rho * math.pi / 4 * d * d) * z
    shaft = ideal / share(p, "figure_of_merit", 0.6)
    elec = shaft / share(p, "drive_efficiency", 0.8)
    out: dict[str, Any] = {
        "thrust_per_rotor": t,
        "ideal_power": ideal,
        "shaft_power": shaft,
        "electric_power": elec,
        "grams_per_watt": m * 1000 / elec,
    }
    text = (
        f"Hover: {fmt_sig(t)} N for each rotor, {fmt_sig(elec)} W from the battery "
        f"({fmt_sig(out['grams_per_watt'], 3)} g/W)"
    )
    if p.get("battery_energy") is not None:
        out["hover_minutes"] = (
            need(p, "battery_energy", "energy") * share(p, "usable_fraction", 0.8) / elec / 60
        )
        text += f", {fmt_sig(out['hover_minutes'], 4)} minutes"
    if p.get("max_thrust") is not None:
        out["thrust_to_weight"] = need(p, "max_thrust", "force") / t
        text += f"; thrust to weight {fmt_sig(out['thrust_to_weight'], 3)}"
        if out["thrust_to_weight"] < 2:
            ctx.warn("Thrust to weight below 2: little margin to manoeuvre and in the wind.")
    ctx.units = {
        "thrust_per_rotor": "N",
        "ideal_power": "W",
        "shaft_power": "W",
        "electric_power": "W",
    }
    ctx.formula = (
        "P = T^1.5 / sqrt(2 rho A) for each rotor, divided by the figure of merit and by the efficiency "
        "of motor and controller; max_thrust is of one rotor"
    )
    ctx.formatted = text + "."
    return out


@op(
    "rocket_flight",
    (
        "dry_mass",
        "propellant_mass",
        "isp",
        "thrust",
        "burn_time",
        "Cd",
        "diameter",
        "stages",
        "ground_altitude",
        "launch_deg",
    ),
)
def _rocket(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("stages") is not None:
        raw = p["stages"]
        if (
            not isinstance(raw, list)
            or not raw
            or not all(isinstance(s, list) and len(s) == 3 for s in raw)
        ):
            raise _bad("params.stages: [[initial mass, final mass, specific impulse in s], ...].")
        dv = []
        for a, b, i in raw:
            m0, m1 = need({"m": a}, "m", "mass"), need({"m": b}, "m", "mass")
            if m1 >= m0:
                raise _bad("In every stage the final mass is smaller than the initial one.")
            dv.append(need({"isp": i}, "isp", None) * _G * math.log(m0 / m1))
        ctx.units = {"delta_v": "m/s"}
        ctx.formula = "dv = sum(Isp g0 ln(m0 / m1))"
        ctx.formatted = f"Velocity change {fmt_sig(math.fsum(dv), 6)} m/s."
        return {"delta_v": math.fsum(dv), "by_stage": dv}
    dry, prop = need(p, "dry_mass", "mass"), need(p, "propellant_mass", "mass")
    isp = qty(p, "isp", None, need=False)
    if p.get("burn_time") is not None and p.get("thrust") is not None:
        tb, thrust = need(p, "burn_time", "time"), need(p, "thrust", "force")
        isp = thrust * tb / (prop * _G)
    elif isp is not None and p.get("thrust") is not None:
        thrust = need(p, "thrust", "force")
        tb = isp * _G * prop / thrust
    else:
        raise _bad("Give thrust with isp or with burn_time.")
    dv = isp * _G * math.log((dry + prop) / dry)
    cd, area = _opt(p, "Cd", None, 0.0), math.pi / 4 * _opt(p, "diameter", "length", 0.0) ** 2
    h0, tilt = (
        _opt(p, "ground_altitude", "length", 0.0),
        math.radians(number(p, "launch_deg", None, 90.0)),
    )
    if tb > 300:
        raise _bad(
            "A burn longer than 300 s needs an orbital model: give stages for the velocity change."
        )
    if thrust <= (dry + prop) * _G:
        raise _bad("The thrust is smaller than the weight: it does not leave the ground.")

    def rho(y: float) -> float:
        h = max(y + h0, 0.0)
        if h < 11000:
            t = 288.15 - 0.0065 * h
            return 1.225 * (t / 288.15) ** 4.2559
        return 0.36391 * math.exp(-(h - 11000) / 6341.6)

    def acc(t: float, y: float, vx: float, vy: float) -> tuple[float, float]:
        v = math.hypot(vx, vy)
        f = thrust if t < tb else 0.0
        m = dry + prop * max(1 - t / tb, 0.0)
        cx, cy = (vx / v, vy / v) if v > 1 else (math.cos(tilt), math.sin(tilt))
        net = (f - 0.5 * rho(y) * v * v * cd * area) / m
        return net * cx, net * cy - _G

    t = x = y = vx = vy = 0.0
    dt = min(tb / 2000, 0.002)
    burnout = None
    top_v = 0.0
    while t < 2000:
        if t >= tb and burnout is None:
            burnout = (y, math.hypot(vx, vy))
            dt = 0.005
        if burnout is not None and vy <= 0:
            break
        # at the start the thrust turns from the rail to the flight path: short steps there
        fine = 1e-4 if burnout is None and math.hypot(vx, vy) < 2 else dt
        h = fine if burnout is not None else min(fine, tb - t) or fine
        a1 = acc(t, y, vx, vy)
        a2 = acc(t + h / 2, y + vy * h / 2, vx + a1[0] * h / 2, vy + a1[1] * h / 2)
        x, y = x + (vx + a1[0] * h / 2) * h, y + (vy + a1[1] * h / 2) * h
        vx, vy, t = vx + a2[0] * h, vy + a2[1] * h, t + h
        top_v = max(top_v, math.hypot(vx, vy))
    if burnout is None or vy > 0:
        raise _bad("The flight does not reach its top within 2,000 s: check masses and thrust.")
    out = {
        "delta_v": dv,
        "isp": isp,
        "burn_time": tb,
        "thrust_to_weight": thrust / ((dry + prop) * _G),
        "burnout_altitude": burnout[0],
        "max_speed": top_v,
        "apogee": y,
        "time_to_apogee": t,
        "downrange": x,
    }
    ctx.units = {
        "delta_v": "m/s",
        "isp": "s",
        "burn_time": "s",
        "burnout_altitude": "m",
        "max_speed": "m/s",
        "apogee": "m",
        "time_to_apogee": "s",
        "downrange": "m",
    }
    ctx.formula = (
        "dv = Isp g0 ln(m0 / m1); flight: m dv/dt = thrust - drag - weight, thrust along the velocity, "
        "ISA density, second-order steps"
    )
    ctx.formatted = (
        f"Ideal velocity change {fmt_sig(dv)} m/s; with weight and drag {fmt_sig(top_v)} m/s at most and "
        f"{fmt_sig(y)} m of height after {fmt_sig(t, 4)} s."
    )
    ctx.warn(
        "Constant thrust and drag coefficient, no wind, flat Earth. Rockets have legal limits and "
        "safety distances: model rocketry clubs know them."
    )
    return out
