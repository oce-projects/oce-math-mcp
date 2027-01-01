"""eng_calc: bearings, bushings, shafts and drives, level 42 (D156).

Sources and methods: statics of a shaft on two supports in two planes; Dunkerley's formula for the lowest critical
speed, with the influence coefficients of a simply supported beam; Archard's law for dry bushings, depth = K p v t;
ISO 281 for a spectrum of loads (mean of order p) and ISO 76 for the static safety; ISO 14728 for linear guides (50 km
for balls, 100 km for rollers); chain and worm geometry of the machine-element handbooks; Hertz contact at the pitch
point with the factors Z_H and Z_E of ISO 6336-2, which the tests compare with two cylinders in contact; clutches with
uniform wear or uniform pressure; Euler-Eytelwein for bands.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, integer, need, qty
from .eng_design import number, op, sentence, share, table
from .eng_llm import _bad, _opt

_EXP = {"ball": 3.0, "roller": 10 / 3}


def _speed(p: dict[str, Any], key: str = "n") -> float | None:
    """Revolutions per second."""
    v = qty(p, key, "angular_velocity", need=False)
    return None if v is None else v / (2 * math.pi)


@op("shaft_reactions", ("support_a", "support_b", "forces"))
def _reactions(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    a, b = (
        need(p, "support_a", "length", positive=False),
        need(p, "support_b", "length", positive=False),
    )
    if a >= b:
        raise _bad("params.support_a must come before support_b along the shaft.")
    raw = p.get("forces")
    example = '{"support_a": 0, "support_b": 0.2, "forces": [{"x": 0.08, "y": -1200, "z": 440}]}'
    if (
        not isinstance(raw, list)
        or not raw
        or not all(
            isinstance(f, dict)
            and "x" in f
            and not set(f) - {"x", "y", "z", "moment_y", "moment_z"}
            for f in raw
        )
    ):
        raise _bad(
            "params.forces: x (position), y and z (forces), moment_y and moment_z (in the planes xy and xz).",
            example,
        )
    loads = [
        (
            need(f, "x", "length", positive=False),
            *(qty(f, k, "force", need=False, positive=False) or 0.0 for k in ("y", "z")),
            *(
                qty(f, k, "torque", need=False, positive=False) or 0.0
                for k in ("moment_y", "moment_z")
            ),
        )
        for f in raw
    ]
    span = b - a
    r: list[tuple[float, float]] = []
    for i in (1, 2):
        rb = -math.fsum(f[i] * (f[0] - a) + f[i + 2] for f in loads) / span
        r.append((-math.fsum(f[i] for f in loads) - rb, rb))

    def bending(x: float, i: int, right: bool) -> float:
        m = r[i - 1][0] * max(x - a, 0.0) + r[i - 1][1] * max(x - b, 0.0)
        for f in loads:
            m += f[i] * max(x - f[0], 0.0)
            if f[0] < x or (right and f[0] == x):
                m -= f[i + 2]
        return m

    places = sorted({a, b, *(f[0] for f in loads)})
    rows = [
        (math.hypot(bending(x, 1, s), bending(x, 2, s)), x) for x in places for s in (False, True)
    ]
    top, where = max(rows)
    out: dict[str, Any] = {
        "reaction_a": math.hypot(r[0][0], r[1][0]),
        "reaction_b": math.hypot(r[0][1], r[1][1]),
        "a_components": [r[0][0], r[1][0]],
        "b_components": [r[0][1], r[1][1]],
        "bending_max": top,
        "bending_at": where,
    }
    ctx.units = {"reaction_a": "N", "reaction_b": "N", "bending_max": "N*m", "bending_at": "m"}
    ctx.formula = (
        "sum of forces and of moments = 0 in the planes xy and xz; resultants sqrt(y^2 + z^2)"
    )
    ctx.formatted = (
        f"Radial load on A {fmt_sig(out['reaction_a'])} N, on B {fmt_sig(out['reaction_b'])} N; largest "
        f"bending moment {fmt_sig(top)} N m at x = {fmt_sig(where)} m."
    )
    return out


@op("critical_speed", ("d", "d_i", "L", "E", "rho", "masses", "n"))
def _critical(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, length = need(p, "d", "length"), need(p, "L", "length")
    di = _opt(p, "d_i", "length", 0.0)
    if di >= d:
        raise _bad("params.d_i must be smaller than d.")
    e, rho = number(p, "E", "pressure", 210e9), number(p, "rho", "density", 7850.0)
    inertia, area = math.pi * (d**4 - di**4) / 64, math.pi * (d * d - di * di) / 4
    own = (math.pi / length) ** 2 * math.sqrt(e * inertia / (rho * area))
    masses = (
        table(p, "masses", ("mass", "length"), '{"masses": [[2.5, 0.2]]}')
        if p.get("masses")
        else []
    )
    inverse = 1 / own**2
    for m, x in masses:
        if not 0 < x < length:
            raise _bad(
                "params.masses: [mass, position] with the position between the bearings (0 to L)."
            )
        inverse += m * (x * (length - x)) ** 2 / (3 * e * inertia * length)
    w = 1 / math.sqrt(inverse)
    out: dict[str, Any] = {
        "critical_speed": w,
        "critical_rpm": w * 30 / math.pi,
        "shaft_alone_rpm": own * 30 / math.pi,
    }
    ctx.units = {"critical_speed": "rad/s"}
    text = (
        f"First critical speed {fmt_sig(out['critical_rpm'])} rpm (shaft alone "
        f"{fmt_sig(out['shaft_alone_rpm'])} rpm)"
    )
    n = _speed(p)
    if n is not None:
        out["speed_ratio"] = n * 2 * math.pi / w
        text += f"; the shaft runs at {fmt_sig(100 * out['speed_ratio'], 3)} % of it"
        if 0.8 <= out["speed_ratio"] <= 1.25:
            ctx.warn("Running speed within 0.8 to 1.25 of the critical speed: resonance.")
    ctx.formula = (
        "Dunkerley: 1/w^2 = 1/w0^2 + sum(m_i d_i), w0 = (pi/L)^2 sqrt(E I / (rho A)), d_i = a^2 b^2 / "
        "(3 E I L)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Rigid supports that let the shaft tilt; Dunkerley gives a value a little below the real one."
    )
    return out


@op(
    "bushing_wear",
    (
        "F",
        "d",
        "L",
        "n",
        "swing_deg",
        "cycles_per_second",
        "wear_rate",
        "wear_allowed",
        "life_required",
        "p_limit",
        "v_limit",
        "pv_limit",
        "mu",
    ),
)
def _bushing(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f, d, length = need(p, "F", "force"), need(p, "d", "length"), need(p, "L", "length")
    n = _speed(p)
    if (n is None) == (p.get("swing_deg") is None):
        raise _bad(
            'Give n (rotation, [100, "rpm"]) or swing_deg with cycles_per_second (oscillation).'
        )
    if n is not None:
        v = math.pi * d * n
    else:  # there and back: twice the angle in a cycle
        v = (
            2
            * math.radians(need(p, "swing_deg", None))
            * d
            / 2
            * need(p, "cycles_per_second", None)
        )
    press = f / (d * length)
    pv = press * v / 1e6
    out: dict[str, Any] = {"pressure": press, "speed": v, "pv": pv}
    text = f"p = {fmt_sig(press / 1e6)} MPa, v = {fmt_sig(v)} m/s, p v = {fmt_sig(pv)} MPa m/s"
    if p.get("wear_rate") is not None:
        k = need(p, "wear_rate", None) * 1e-9  # mm3/(N m) -> m3/(N m)
        rate = k * press * v
        out["wear_per_1000_hours"] = rate * 3.6e6
        text += f"; wear {fmt_sig(out['wear_per_1000_hours'] * 1e3)} mm in 1000 h"
        if p.get("wear_allowed") is not None:
            out["life_hours"] = need(p, "wear_allowed", "length") / rate / 3600
            text += f"; life {fmt_sig(out['life_hours'])} h"
        if p.get("life_required") is not None:
            hours = need(p, "life_required", "time") / 3600
            out["wear_at_life"] = rate * hours * 3600
            text += f"; wear after {fmt_sig(hours)} h: {fmt_sig(out['wear_at_life'] * 1e3)} mm"
    elif p.get("wear_allowed") is not None or p.get("life_required") is not None:
        raise _bad(
            "The life needs params.wear_rate, in mm3/(N m), from the maker of the bushing (about 1e-6 to "
            "1e-4: write 0.000001)."
        )
    if p.get("mu") is not None:
        out["friction_torque"] = need(p, "mu", None) * f * d / 2
        out["friction_power"] = need(p, "mu", None) * f * v
    limits = {"p_limit": ("pressure", press), "v_limit": ("velocity", v), "pv_limit": (None, pv)}
    checks = {
        k: value <= need(p, k, kind) for k, (kind, value) in limits.items() if p.get(k) is not None
    }
    if checks:
        out |= {"checks": checks, "suitable": all(checks.values())}
        text += (
            "; within the limits"
            if all(checks.values())
            else f"; ABOVE the limit: {', '.join(k for k, v_ in checks.items() if not v_)}"
        )
    ctx.units = {
        "pressure": "Pa",
        "speed": "m/s",
        "wear_per_1000_hours": "m",
        "life_hours": "h",
        "wear_at_life": "m",
        "friction_torque": "N*m",
        "friction_power": "W",
    }
    ctx.formula = (
        "p = F / (d L); v = pi d n; wear depth = K p v t (Archard); life = allowed depth / (K p v)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "K changes with temperature, shaft roughness, dirt and lubricant: take K and the p v limit from "
        "the maker's data."
    )
    return out


@op("bearing_spectrum", ("C", "C0", "type", "segments", "a1", "life_required", "static_load"))
def _spectrum(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "type", ("ball", "roller"), "ball")
    q = _EXP[kind]
    rows = table(
        p,
        "segments",
        ("force", "angular_velocity", None),
        '{"C": 14000, "segments": [[3000, [1500, "rpm"], 0.3], [1500, [1500, "rpm"], 0.7]]}',
    )
    revs = [(f, w / (2 * math.pi) * s) for f, w, s in rows]
    time, turns = math.fsum(r[2] for r in rows), math.fsum(n for _, n in revs)
    if turns <= 0:
        raise _bad(
            "params.segments: [load, speed, share of the time]; at least one with a speed and a time."
        )
    top = max(f for f, _ in revs)
    mean = top * (math.fsum((f / top) ** q * n for f, n in revs) / turns) ** (1 / q) if top else 0.0
    if mean == 0:
        raise _bad("params.segments: at least one load above 0.")
    n = turns / time
    out: dict[str, Any] = {"equivalent_load": mean, "mean_rpm": n * 60, "exponent": q}
    a1 = number(p, "a1", None, 1.0)
    text = f"Equivalent load {fmt_sig(mean)} N at {fmt_sig(n * 60)} rpm"
    if p.get("C") is not None:
        out["life_hours"] = a1 * (need(p, "C", "force") / mean) ** q * 1e6 / n / 3600
        text += f"; life {fmt_sig(out['life_hours'])} h"
    if p.get("life_required") is not None:
        out["C_required"] = mean * (need(p, "life_required", "time") * n / 1e6 / a1) ** (1 / q)
        text += f"; dynamic rating needed {fmt_sig(out['C_required'])} N"
    if p.get("C0") is not None:
        out["static_safety"] = need(p, "C0", "force") / number(p, "static_load", "force", top)
        text += f"; static safety {fmt_sig(out['static_safety'], 4)}"
    ctx.units = {"equivalent_load": "N", "life_hours": "h", "C_required": "N"}
    ctx.formula = "P = (sum(P_i^p n_i t_i) / sum(n_i t_i))^(1/p); L = a1 (C / P)^p 10^6 revolutions; s0 = C0 / P0"
    ctx.formatted = text + "."
    return out


@op(
    "linear_motion",
    (
        "kind",
        "C",
        "F",
        "type",
        "speed",
        "lead",
        "efficiency",
        "root_diameter",
        "free_length",
        "support",
        "n",
        "E",
        "rho",
        "nut_stiffness",
        "support_stiffness",
        "preload",
        "temperature_rise",
        "expansion",
    ),
)
def _linear(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f = need(p, "F", "force")
    c = qty(p, "C", "force", need=False)
    out: dict[str, Any] = {}
    parts: list[str] = []
    if choice(p, "kind", ("screw", "guide")) == "guide":
        ball = choice(p, "type", ("ball", "roller"), "ball") == "ball"
        if c is None:
            raise _bad("Missing params.C, the dynamic rating of the guide.")
        out["life_km"] = (c / f) ** (3 if ball else 10 / 3) * (50 if ball else 100)
        v = qty(p, "speed", "velocity", need=False)
    else:
        lead = need(p, "lead", "length")
        eta = share(p, "efficiency", 0.9)
        out["torque"] = f * lead / (2 * math.pi * eta)
        parts.append(f"torque {fmt_sig(out['torque'])} N m")
        if p.get("preload") is not None:
            pre = need(p, "preload", "force")
            out["preload_torque"] = pre * lead / (2 * math.pi) * (1 / eta - eta)
            if f > 2.83 * pre:
                ctx.warn(
                    "The load is above 2.83 times the preload: one half of the nut lets go and the play comes back."
                )
        n = _speed(p)
        v = qty(p, "speed", "velocity", need=False) if n is None else n * lead
        if v is not None:
            out |= {"screw_rpm": v / lead * 60, "power": f * v / eta}
        if c is not None:
            out["life_km"] = (c / f) ** 3 * 1e6 * lead / 1000
        if p.get("root_diameter") is not None:
            d, length = need(p, "root_diameter", "length"), need(p, "free_length", "length")
            ends = choice(
                p,
                "support",
                ("fixed_free", "supported_supported", "fixed_supported", "fixed_fixed"),
                "fixed_supported",
            )
            k, lam = {
                "fixed_free": (0.25, 1.875104),
                "supported_supported": (1.0, math.pi),
                "fixed_supported": (2.045746, 3.926602),
                "fixed_fixed": (4.0, 4.730041),
            }[ends]
            e, rho = number(p, "E", "pressure", 206e9), number(p, "rho", "density", 7850.0)
            out["buckling_load"] = k * math.pi**2 * e * (math.pi * d**4 / 64) / length**2
            out["buckling_safety"] = out["buckling_load"] / f
            out["critical_rpm"] = (
                lam**2 / length**2 * math.sqrt(e * d * d / 16 / rho) * 30 / math.pi
            )
            parts.append(
                f"buckling load {fmt_sig(out['buckling_load'])} N, critical speed {fmt_sig(out['critical_rpm'])} rpm"
            )
            if p.get("nut_stiffness") is not None:
                # held at both ends the screw is softest in the middle, at one end when the nut is far
                rod = e * math.pi * d * d / 4 / length * (4 if ends == "fixed_fixed" else 1)
                chain = [rod, need(p, "nut_stiffness", "stiffness")]
                if p.get("support_stiffness") is not None:
                    chain.append(need(p, "support_stiffness", "stiffness"))
                out["screw_stiffness"] = rod
                out["stiffness"] = 1 / math.fsum(1 / x for x in chain)
                out["deflection"] = f / out["stiffness"]
                parts.append(f"it gives by {fmt_sig(out['deflection'] * 1e6, 4)} um under the load")
                if p.get("support_stiffness") is None:
                    ctx.warn("Stiffness without that of the end bearings: give support_stiffness.")
            if p.get("temperature_rise") is not None:
                grow = (
                    number(p, "expansion", "thermal_expansion", 11.5e-6)
                    * need(p, "temperature_rise", None)
                    * length
                )
                out["thermal_growth"] = grow
                parts.append(f"warm, it grows by {fmt_sig(grow * 1e6, 4)} um")
            if out.get("screw_rpm", 0) > 0.8 * out["critical_rpm"]:
                ctx.warn("The screw turns above 80 % of its critical speed.")
            if out["buckling_safety"] < 2:
                ctx.warn("Less than 2 of safety against buckling.")
    if "life_km" in out:
        parts.insert(0, f"life {fmt_sig(out['life_km'])} km")
        if v is not None:
            out["life_hours"] = out["life_km"] * 1000 / v / 3600
            parts.insert(1, f"{fmt_sig(out['life_hours'])} h at {fmt_sig(v)} m/s")
    ctx.units = {
        "life_km": "km",
        "life_hours": "h",
        "torque": "N*m",
        "power": "W",
        "buckling_load": "N",
        "preload_torque": "N*m",
        "screw_stiffness": "N/m",
        "stiffness": "N/m",
        "deflection": "m",
        "thermal_growth": "m",
    }
    ctx.formula = (
        "guide: (C/F)^3 50 km (balls), (C/F)^(10/3) 100 km (rollers); screw: (C/F)^3 10^6 turns x lead, "
        "T = F lead / (2 pi eta), buckling k pi^2 E I / L^2, critical speed lambda^2 / L^2 sqrt(E I / "
        "(rho A))"
    )
    ctx.formatted = sentence(parts)
    return out


@op("chain_drive", ("pitch", "z1", "z2", "n1", "P", "center", "breaking_load", "service_factor"))
def _chain(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    t, z1, z2 = need(p, "pitch", "length"), integer(p, "z1", 6), integer(p, "z2", 6)
    d1, d2 = t / math.sin(math.pi / z1), t / math.sin(math.pi / z2)
    out: dict[str, Any] = {
        "d1": d1,
        "d2": d2,
        "ratio": z2 / z1,
        "speed_variation": 1 - math.cos(math.pi / z1),
    }
    text = (
        f"Pitch diameters {fmt_sig(d1 * 1e3)} and {fmt_sig(d2 * 1e3)} mm, ratio {fmt_sig(z2 / z1)}"
    )
    n = _speed(p, "n1")
    if n is not None:
        v = z1 * t * n
        out["speed"] = v
        if p.get("P") is not None:
            pull = need(p, "P", "power") * number(p, "service_factor", None, 1.0) / v
            out["pull"] = pull
            text += f"; chain speed {fmt_sig(v)} m/s, pull {fmt_sig(pull)} N"
            if p.get("breaking_load") is not None:
                out["safety"] = need(p, "breaking_load", "force") / pull
                text += f", safety {fmt_sig(out['safety'], 4)}"
                if out["safety"] < 7:
                    ctx.warn(
                        "Safety against breaking below 7, the usual minimum for roller chains."
                    )
    if p.get("center") is not None:
        a = need(p, "center", "length") / t
        if a * t <= (d1 + d2) / 2:
            raise _bad("params.center: the sprockets touch.")
        links = 2 * a + (z1 + z2) / 2 + ((z2 - z1) / (2 * math.pi)) ** 2 / a
        even = 2 * math.ceil(links / 2 - 1e-9)
        s = even - (z1 + z2) / 2
        exact = t / 4 * (s + math.sqrt(s * s - 8 * ((z2 - z1) / (2 * math.pi)) ** 2))
        out |= {"links": links, "links_even": even, "center_exact": exact}
        text += f"; {even} links, centre distance {fmt_sig(exact * 1e3, 6)} mm"
    if z1 < 17:
        ctx.warn(f"Small sprocket with {z1} teeth: below 17 the speed ripple and the wear grow.")
    ctx.units = {"d1": "m", "d2": "m", "speed": "m/s", "pull": "N", "center_exact": "m"}
    ctx.formula = (
        "d = p / sin(pi / z); v = z1 p n1; F = P / v; links = 2 a/p + (z1 + z2)/2 + ((z2 - z1) / (2 "
        "pi))^2 p/a; speed variation 1 - cos(pi / z1)"
    )
    ctx.formatted = text + "."
    return out


@op("worm_gear", ("m", "z1", "z2", "d1", "mu", "alpha_deg", "T1", "P", "n1"))
def _worm(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, z1, z2 = need(p, "m", "length"), integer(p, "z1"), integer(p, "z2", 10)
    d1, mu = need(p, "d1", "length"), need(p, "mu", None)
    g = math.atan(m * z1 / d1)
    ca = math.cos(math.radians(number(p, "alpha_deg", None, 20.0)))
    eta = (ca - mu * math.tan(g)) / (ca + mu / math.tan(g))
    back = (ca - mu / math.tan(g)) / (ca + mu * math.tan(g))
    if eta <= 0:
        raise _bad(
            "With this friction the worm cannot drive the wheel: check mu and the lead angle."
        )
    out: dict[str, Any] = {
        "ratio": z2 / z1,
        "lead_angle_deg": math.degrees(g),
        "center_distance": (d1 + m * z2) / 2,
        "efficiency": eta,
        "back_efficiency": max(back, 0.0),
        "self_locking": back <= 0,
    }
    n = _speed(p, "n1")
    t1 = qty(p, "T1", "torque", need=False)
    if t1 is None and p.get("P") is not None:
        if n is None:
            raise _bad("params.P needs the speed n1.")
        t1 = need(p, "P", "power") / (2 * math.pi * n)
    text = (
        f"Ratio {fmt_sig(z2 / z1)}, lead angle {fmt_sig(math.degrees(g), 4)} deg, efficiency "
        f"{fmt_sig(100 * eta, 4)} %, {'self-locking' if back <= 0 else 'not self-locking'}"
    )
    if n is not None:
        out["sliding_speed"] = math.pi * d1 * n / math.cos(g)
    if t1 is not None:
        t2 = t1 * eta * z2 / z1
        out |= {"T2": t2, "worm_tangential": 2 * t1 / d1, "wheel_tangential": 2 * t2 / (m * z2)}
        out["radial"] = out["wheel_tangential"] * math.tan(math.acos(ca)) / math.cos(g)
        text += f"; output torque {fmt_sig(t2)} N m, axial thrust on the worm {fmt_sig(out['wheel_tangential'])} N"
        if n is not None:
            out["heat"] = t1 * 2 * math.pi * n * (1 - eta)
            text += f", heat {fmt_sig(out['heat'])} W"
    if back <= 0:
        ctx.warn(
            "Self-locking is not a brake: vibration can make a locked worm move. A load that can fall needs "
            "its own brake."
        )
    ctx.units = {
        "center_distance": "m",
        "sliding_speed": "m/s",
        "T2": "N*m",
        "worm_tangential": "N",
        "wheel_tangential": "N",
        "radial": "N",
        "heat": "W",
    }
    ctx.formula = (
        "tan(g) = m z1 / d1; eta = (cos(a) - mu tan(g)) / (cos(a) + mu / tan(g)); self-locking when mu "
        ">= cos(a) tan(g); T2 = T1 eta z2 / z1"
    )
    ctx.formatted = text + "."
    return out


@op("bevel_gear", ("m", "z1", "z2", "shaft_angle_deg", "b", "alpha_deg", "T1", "P", "n1"))
def _bevel(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, z1, z2 = need(p, "m", "length"), integer(p, "z1", 5), integer(p, "z2", 5)
    s = math.radians(number(p, "shaft_angle_deg", None, 90.0))
    if not 0 < s < math.pi:
        raise _bad("params.shaft_angle_deg is between 0 and 180.")
    c1 = math.atan2(math.sin(s), z2 / z1 + math.cos(s))
    c2 = s - c1
    cone = m * z1 / (2 * math.sin(c1))
    b = qty(p, "b", "length", need=False)
    if b is not None and b > cone / 2:
        raise _bad("params.b, the face width, is too large for this cone distance.")
    mean = 1 - (b or 0.0) / 2 / cone
    out: dict[str, Any] = {
        "ratio": z2 / z1,
        "cone_angle_1_deg": math.degrees(c1),
        "cone_angle_2_deg": math.degrees(c2),
        "cone_distance": cone,
        "d1": m * z1,
        "d2": m * z2,
        "mean_diameter_1": m * z1 * mean,
    }
    t1 = qty(p, "T1", "torque", need=False)
    if t1 is None and p.get("P") is not None:
        t1 = need(p, "P", "power") / need(p, "n1", "angular_velocity")
    text = (
        f"Pitch cones {fmt_sig(math.degrees(c1))} and {fmt_sig(math.degrees(c2))} deg, cone distance "
        f"{fmt_sig(cone * 1e3)} mm"
    )
    if t1 is not None:
        ft = 2 * t1 / out["mean_diameter_1"]
        ta = math.tan(math.radians(number(p, "alpha_deg", None, 20.0)))
        out |= {
            "tangential": ft,
            "radial_1": ft * ta * math.cos(c1),
            "axial_1": ft * ta * math.sin(c1),
        }
        text += (
            f"; forces on the pinion: tangential {fmt_sig(ft)}, radial {fmt_sig(out['radial_1'])}, axial "
            f"{fmt_sig(out['axial_1'])} N"
        )
    ctx.units = {k: "m" for k in ("cone_distance", "d1", "d2", "mean_diameter_1")} | {
        k: "N" for k in ("tangential", "radial_1", "axial_1")
    }
    ctx.formula = (
        "tan(d1) = sin(S) / (z2/z1 + cos(S)); R = m z1 / (2 sin(d1)); Ft = 2 T1 / dm1; Fr = Ft tan(a) "
        "cos(d1); Fa = Ft tan(a) sin(d1) (straight teeth)"
    )
    ctx.formatted = text + "."
    return out


@op(
    "gear_contact",
    (
        "m",
        "z1",
        "z2",
        "b",
        "T1",
        "alpha_deg",
        "E1",
        "E2",
        "nu1",
        "nu2",
        "load_factor",
        "sigma_allow",
    ),
)
def _pitting(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, z1, z2, b = (
        need(p, "m", "length"),
        integer(p, "z1", 5),
        integer(p, "z2", 5),
        need(p, "b", "length"),
    )
    a = math.radians(number(p, "alpha_deg", None, 20.0))
    d1, u = m * z1, z2 / z1
    ft = 2 * need(p, "T1", "torque") / d1
    zh = math.sqrt(2 / (math.cos(a) ** 2 * math.tan(a)))
    e1, e2 = number(p, "E1", "pressure", 206e9), number(p, "E2", "pressure", 206e9)
    v1, v2 = number(p, "nu1", None, 0.3), number(p, "nu2", None, 0.3)
    ze = math.sqrt(1 / (math.pi * ((1 - v1 * v1) / e1 + (1 - v2 * v2) / e2)))
    k = number(p, "load_factor", None, 1.0)
    s = zh * ze * math.sqrt(k * ft / (d1 * b) * (u + 1) / u)
    out: dict[str, Any] = {"contact_stress": s, "tangential": ft, "Z_H": zh, "Z_E": ze}
    text = f"Contact stress at the pitch point {fmt_sig(s / 1e6)} MPa"
    if p.get("sigma_allow") is not None:
        out["safety"] = need(p, "sigma_allow", "pressure") / s
        text += f", safety {fmt_sig(out['safety'], 4)}"
    ctx.units = {"contact_stress": "Pa", "tangential": "N", "Z_E": "Pa^0.5"}
    ctx.formula = (
        "sigma_H = Z_H Z_E sqrt(K Ft / (d1 b) (u + 1) / u), Z_H = sqrt(2 / (cos^2(a) tan(a))), Z_E = "
        "sqrt(1 / (pi sum((1 - nu^2) / E)))"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "External spur gears without profile shift, one pair of teeth carrying the load; dynamic and "
        "face-load factors go in load_factor."
    )
    return out


@op(
    "key_joint",
    (
        "kind",
        "d",
        "T",
        "b",
        "h",
        "l",
        "teeth",
        "contact_height",
        "load_share",
        "p_allow",
        "tau_allow",
    ),
)
def _key(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, t = need(p, "d", "length"), need(p, "T", "torque")
    f = 2 * t / d
    out: dict[str, Any] = {"tangential": f}
    found = ""
    if choice(p, "kind", ("key", "spline"), "key") == "key" and p.get("b") is None:
        from .eng_standard_parts import key_for, parts

        size = key_for(d)
        if size is None or p.get("h") is not None:
            raise _bad(
                "Give b and h together; without them DIN 6885-1 is used, for shafts above 6 mm and up to 110 mm."
            )
        p = {**p, "b": size["b"], "h": size["h"]}
        if p.get("contact_height") is None:  # what stands out of the shaft pushes the hub
            p["contact_height"] = size["h"] - size["t1"]
        out |= {**size, "shaft_over_key": d - size["t1"] + size["h"]}
        found = (
            f"Key {size['b'] * 1e3:g} x {size['h'] * 1e3:g} mm (DIN 6885-1), {size['t1'] * 1e3:g} mm deep in the shaft and "
            f"{size['t2'] * 1e3:g} in the hub. "
        )
        if p.get("l") is None:
            limit = number(p, "p_allow", "pressure", 100e6)
            long = f / (p["contact_height"] * limit) + size["b"]  # round ends do not carry
            p["l"] = next((x / 1e3 for x in parts()["key_lengths"] if x / 1e3 >= long), None)
            if p["l"] is None:
                raise _bad("No standard key is long enough: two keys, or a spline.")
            out["key_length"] = p["l"]
            found += f"Shortest standard length {p['l'] * 1e3:g} mm. "
            p["l"] -= size["b"]
    length = need(p, "l", "length")
    if choice(p, "kind", ("key", "spline"), "key") == "key":
        h = number(p, "contact_height", "length", need(p, "h", "length") / 2)
        out |= {
            "bearing_pressure": f / (h * length),
            "shear_stress": f / (need(p, "b", "length") * length),
        }
    else:
        area = (
            integer(p, "teeth", 4)
            * need(p, "contact_height", "length")
            * length
            * share(p, "load_share", 0.75)
        )
        out["bearing_pressure"] = f / area
    text = f"Pressure on the sides {fmt_sig(out['bearing_pressure'] / 1e6)} MPa"
    if "shear_stress" in out:
        text += f", shear in the key {fmt_sig(out['shear_stress'] / 1e6)} MPa"
    for key, value in (("p_allow", "bearing_pressure"), ("tau_allow", "shear_stress")):
        if p.get(key) is not None and value in out:
            limit = need(p, key, "pressure")
            out[f"length_for_{key}"] = length * out[value] / limit
            text += f"; {'within' if out[value] <= limit else 'ABOVE'} {key}"
    ctx.units = {k: "m" for k in ("b", "h", "t1", "t2", "shaft_over_key", "key_length")} | {
        "tangential": "N",
        "bearing_pressure": "Pa",
        "shear_stress": "Pa",
        "length_for_p_allow": "m",
        "length_for_tau_allow": "m",
    }
    ctx.formula = (
        "F = 2 T / d; p = F / (contact height x length), contact height h/2 for a key; tau = F / (b l); "
        "spline: 75 % of the teeth carry the load"
    )
    ctx.units = {k: u for k, u in ctx.units.items() if k in out}
    ctx.formatted = found + text + "."
    return out


@op(
    "brake_clutch",
    (
        "kind",
        "mu",
        "F",
        "r_o",
        "r_i",
        "faces",
        "theory",
        "r",
        "wrap_deg",
        "torque_needed",
        "inertia",
        "omega",
        "load_torque",
        "heated_mass",
        "cp",
    ),
)
def _brake(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", ("disc", "band", "block"))
    mu = need(p, "mu", None)
    out: dict[str, Any] = {}
    if kind == "disc":
        ro, ri = need(p, "r_o", "length"), need(p, "r_i", "length")
        if ri >= ro:
            raise _bad("params.r_i must be smaller than r_o.")
        faces = integer({"faces": p.get("faces", 2)}, "faces")
        wear = (
            choice(p, "theory", ("uniform_wear", "uniform_pressure"), "uniform_wear")
            == "uniform_wear"
        )
        out["mean_radius"] = (ro + ri) / 2 if wear else 2 / 3 * (ro**3 - ri**3) / (ro**2 - ri**2)
        per_force = mu * faces * out["mean_radius"]
    elif kind == "block":
        per_force = mu * need(p, "r", "length")
    else:  # F is the pull on the slack side
        ratio = math.exp(mu * math.radians(need(p, "wrap_deg", None)))
        out["tension_ratio"] = ratio
        per_force = (ratio - 1) * need(p, "r", "length")
    f = qty(p, "F", "force", need=False)
    if f is None:
        f = need(p, "torque_needed", "torque") / per_force
        out["force_needed"] = f
    torque = f * per_force
    out["torque"] = torque
    text = f"Friction torque {fmt_sig(torque)} N m with {fmt_sig(f)} N"
    if kind == "disc" and p.get("r_i") is not None:
        out["pressure_max"] = (
            f
            / (
                2
                * math.pi
                * need(p, "r_i", "length")
                * (need(p, "r_o", "length") - need(p, "r_i", "length"))
            )
            if choice(p, "theory", ("uniform_wear", "uniform_pressure"), "uniform_wear")
            == "uniform_wear"
            else f / (math.pi * (need(p, "r_o", "length") ** 2 - need(p, "r_i", "length") ** 2))
        )
    if p.get("inertia") is not None:
        j, w = need(p, "inertia", "mass_moment"), need(p, "omega", "angular_velocity")
        net = torque - (qty(p, "load_torque", "torque", need=False, positive=False) or 0.0)
        if net <= 0:
            raise _bad("The load torque is larger than the friction torque: it does not stop.")
        out |= {"stop_time": j * w / net, "turns_to_stop": j * w * w / (2 * net) / (2 * math.pi)}
        out["heat"] = torque * out["turns_to_stop"] * 2 * math.pi
        text += f"; stops in {fmt_sig(out['stop_time'])} s, heat {fmt_sig(out['heat'])} J"
        if p.get("heated_mass") is not None:
            out["temperature_rise"] = out["heat"] / (
                need(p, "heated_mass", "mass") * number(p, "cp", "specific_heat", 480.0)
            )
            text += f", {fmt_sig(out['temperature_rise'])} K a stop"
    ctx.units = {
        "torque": "N*m",
        "force_needed": "N",
        "mean_radius": "m",
        "pressure_max": "Pa",
        "stop_time": "s",
        "heat": "J",
        "temperature_rise": "K",
    }
    ctx.formula = (
        "disc T = mu F N r_m (r_m = (ro + ri)/2 with uniform wear, 2/3 (ro^3 - ri^3)/(ro^2 - ri^2) with "
        "uniform pressure); band T1/T2 = e^(mu theta); stop t = J w / (T - T_load)"
    )
    ctx.formatted = text + "."
    return out


@op(
    "rope_drum",
    (
        "load",
        "parts",
        "sheave_efficiency",
        "rope_diameter",
        "drum_diameter",
        "breaking_load",
        "speed",
        "drum_length",
        "rope_length",
    ),
)
def _rope(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    w = need(p, "load", "force")
    k = integer({"parts": p.get("parts", 1)}, "parts")
    e = share(p, "sheave_efficiency", 0.98)
    eta = 1.0 if e == 1 else (1 - e**k) / (k * (1 - e))
    pull = w / (k * eta)
    dr, dd = need(p, "rope_diameter", "length"), need(p, "drum_diameter", "length")
    r = (dd + dr) / 2
    out: dict[str, Any] = {
        "rope_pull": pull,
        "reeving_efficiency": eta,
        "drum_torque": pull * r,
        "diameter_ratio": dd / dr,
    }
    text = f"Rope pull {fmt_sig(pull)} N, drum torque {fmt_sig(pull * r)} N m, D/d = {fmt_sig(dd / dr, 4)}"
    if p.get("breaking_load") is not None:
        out["safety"] = need(p, "breaking_load", "force") / pull
        text += f", safety {fmt_sig(out['safety'], 4)}"
    if p.get("speed") is not None:
        v = need(p, "speed", "velocity") * k
        out |= {"drum_rpm": v / r * 30 / math.pi, "power": pull * v}
        text += f"; drum {fmt_sig(out['drum_rpm'])} rpm, {fmt_sig(out['power'])} W"
    if p.get("rope_length") is not None:
        turns = math.floor(need(p, "drum_length", "length") / dr + 1e-9)
        if turns < 1:
            raise _bad("params.drum_length is shorter than the rope diameter.")
        left, layers = need(p, "rope_length", "length"), 0
        while left > 0 and layers < 200:
            left -= turns * math.pi * (dd + dr * (2 * layers + 1))
            layers += 1
        out |= {"turns_per_layer": turns, "layers": layers}
        text += f"; {layers} layer(s) of {turns} turns"
    if dd / dr < 18:
        ctx.warn("Drum smaller than 18 times the rope: the rope bends too much and wears early.")
    ctx.warn(
        "Lifting gear has mandatory safety factors and inspections: use those of the standard in force."
    )
    ctx.units = {"rope_pull": "N", "drum_torque": "N*m", "power": "W"}
    ctx.formula = "pull = W / (k eta), eta = (1 - e^k) / (k (1 - e)); T = pull (D + d) / 2; rope speed = k x load speed"
    ctx.formatted = text + "."
    return out
