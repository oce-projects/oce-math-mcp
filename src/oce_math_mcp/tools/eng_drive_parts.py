"""eng_calc: bought parts of a machine (D213): flexures, locking assemblies, bonded hubs, freewheels, choice of a coupling,
ball transfer units, rotary actuators, error of a positioning table, trolley drives, grease and clearance of bearings.
"""

from __future__ import annotations

import math
from typing import Any

from scipy.integrate import quad

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, need
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_standard_parts import more_bearings

_G = 9.80665


def _mm(v: float, digits: int = 4) -> str:
    return fmt_sig(v * 1e3, digits)


def _mpa(v: float) -> str:
    return fmt_sig(v / 1e6, 4) + " MPa"


@op(
    "flexure",
    (
        "kind",
        "E",
        "b",
        "t",
        "length",
        "r",
        "strips",
        "angle_deg",
        "travel",
        "force",
        "moment",
        "stress_allowed",
    ),
)
def _flexure(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", ("leaf", "cross_pivot", "notch", "parallel_guide"))
    e, b, t = need(p, "E", "pressure"), need(p, "b", "length"), need(p, "t", "length")
    inertia = b * t**3 / 12
    if kind != "notch" and p.get("r") is not None:
        raise _bad("params.r is the radius of a notch: it counts with kind notch.")
    if kind == "notch" and (p.get("length") is not None or p.get("strips") is not None):
        raise _bad("A notch has r, t and b: leave out length and strips.")
    limit = need(p, "stress_allowed", "pressure") if p.get("stress_allowed") is not None else None
    out: dict[str, Any] = {}
    if kind == "parallel_guide":
        if odd := [k for k in ("angle_deg", "moment") if p.get(k) is not None]:
            raise _bad(f"params.{odd[0]}: a guide moves in a straight line, give travel or force.")
        long, n = need(p, "length", "length"), _count(p, "strips", 2, lo=2)
        k = n * 12 * e * inertia / long**3
        if (p.get("travel") is None) == (p.get("force") is None):
            raise _bad("Give travel or force.")
        move = (
            need(p, "travel", "length")
            if p.get("travel") is not None
            else need(p, "force", "force") / k
        )
        stress = 3 * e * t * move / long**2
        out |= {
            "stiffness": k,
            "travel": move,
            "force": k * move,
            "stress": stress,
            "drop": 0.6 * move**2 / long,
        }
        out["buckling_load"] = n * math.pi**2 * e * inertia / long**2
        said = [
            f"{fmt_sig(k / 1e3, 4)} N/mm",
            f"{_mm(move)} mm with {fmt_sig(k * move, 4)} N",
            f"it drops {_mm(out['drop'])} mm while it moves",
        ]
        if limit is not None:
            out["travel_allowed"] = limit * long**2 / (3 * e * t)
        if move > 0.15 * long:
            ctx.warn(
                "The travel is large for the length: the stiffness grows and this line is too simple."
            )
    else:
        if p.get("travel") is not None or p.get("force") is not None:
            raise _bad("A hinge turns: give angle_deg or moment.")
        n = 1
        if kind == "notch":
            r = need(p, "r", "length")
            # thickness along the two round notches: t + 2 (r - sqrt(r^2 - x^2))
            bend, _ = quad(
                lambda a: math.cos(a) / (t + 2 * r * (1 - math.cos(a))) ** 3,
                -math.pi / 2,
                math.pi / 2,
                limit=200,
            )
            k = e * b / (12 * r * bend)
            high = 0.325 + (2.7 * t + 5.4 * r) / (8 * r + t)
        else:
            long = need(p, "length", "length")
            n = _count(p, "strips", 2 if kind == "cross_pivot" else 1)
            k, high = n * e * inertia / long, 1.0
        if (p.get("angle_deg") is None) == (p.get("moment") is None):
            raise _bad("Give angle_deg or moment.")
        turn = (
            math.radians(need(p, "angle_deg", None))
            if p.get("angle_deg") is not None
            else need(p, "moment", "torque") / k
        )
        part = k / n
        stress = high * 6 * part * turn / (b * t**2)
        out |= {
            "stiffness": k,
            "angle_deg": math.degrees(turn),
            "moment": k * turn,
            "stress": stress,
        }
        said = [
            f"{fmt_sig(k, 4)} N m/rad",
            f"{fmt_sig(math.degrees(turn), 4)} degrees with {fmt_sig(k * turn, 4)} N m",
        ]
        if limit is not None:
            out["angle_allowed_deg"] = math.degrees(turn) * limit / stress
        if turn > math.radians(10):
            ctx.warn("Above about 10 degrees the centre walks and the stiffness changes.")
    said.append(f"stress {_mpa(stress)}")
    if limit is not None:
        out["ok"] = stress <= limit * (1 + 1e-9)
        said.append("holds" if out["ok"] else "TOO MUCH")
    ctx.warn(
        "It bends at every cycle: take the fatigue strength as the stress allowed, not the yield."
    )
    ctx.formula = {
        "leaf": "k = n E I / L; stress = E t angle / (2 L)",
        "cross_pivot": "strips that cross at the middle bend as an arc: k = n E I / L; stress = E t angle / (2 L)",
        "notch": "angle = integral of 12 M / (E b h(x)^3); stress = Kt 6 M / (b t^2), Kt = 0.325 + (2.7 t + 5.4 r) / (8 r + t)",
        "parallel_guide": "k = n 12 E I / L^3; stress = 3 E t x / L^2; drop = 3 x^2 / (5 L)",
    }[kind]
    _set(
        ctx,
        out,
        {
            "stiffness": "N/m" if kind == "parallel_guide" else "N*m/rad",
            "travel travel_allowed drop": "m",
            "force buckling_load": "N",
            "moment": "N*m",
            "stress": "Pa",
        },
    )
    ctx.formatted = sentence(said)
    return out


# ------------------------------------------------------------------ hub and shaft


@op(
    "locking_assembly",
    (
        "d",
        "D",
        "length",
        "p_shaft",
        "screws",
        "screw_force",
        "cone_deg",
        "cones",
        "mu",
        "mu_cone",
        "T",
        "F_axial",
        "hub_yield",
        "hub_D",
        "hub_factor",
    ),
)
def _locking(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, big, long = need(p, "d", "length"), need(p, "D", "length"), need(p, "length", "length")
    if big <= d:
        raise _bad("params.D, outside of the rings, is larger than the shaft d.")
    mu = number(p, "mu", None, 0.12)
    out: dict[str, Any] = {}
    if p.get("p_shaft") is not None:
        if any(
            p.get(k) is not None for k in ("screws", "screw_force", "cone_deg", "cones", "mu_cone")
        ):
            raise _bad("Give p_shaft, from the maker, or the screws with the cone.")
        press = need(p, "p_shaft", "pressure")
    else:
        pull = _count(p, "screws") * need(p, "screw_force", "force")
        angle = math.radians(need(p, "cone_deg", None))
        rho = math.atan(number(p, "mu_cone", None, 0.12))
        if angle > math.radians(45):
            raise _bad("params.cone_deg is the slope of the cone from the axis, 3 to 20 degrees.")
        radial = pull * _count(p, "cones", 1) / math.tan(angle + rho)
        press = radial / (math.pi * d * long)
        out |= {"clamp_force": pull, "self_locking": angle <= rho}
    hold = press * math.pi * d * long * mu
    outer = press * d / big
    out |= {"p_shaft": press, "p_hub": outer, "T_max": hold * d / 2, "F_max": hold}
    said = [
        f"pressure {_mpa(press)} on the shaft, {_mpa(outer)} on the hub",
        f"holds {fmt_sig(hold * d / 2, 4)} N m, or {fmt_sig(hold / 1e3, 4)} kN along",
    ]
    if p.get("T") is not None or p.get("F_axial") is not None:
        t = need(p, "T", "torque") if p.get("T") is not None else 0.0
        f = need(p, "F_axial", "force") if p.get("F_axial") is not None else 0.0
        out["safety"] = hold / math.hypot(2 * t / d, f)
        out["ok"] = out["safety"] >= 1.5
        said.append(f"safety {fmt_sig(out['safety'], 3)}")
    if p.get("hub_yield") is not None:
        limit, c = need(p, "hub_yield", "pressure"), _opt(p, "hub_factor", None, 1.0)
        if outer * c >= limit:
            raise _bad(
                "The pressure on the hub is above its yield: take a longer one or a stronger hub."
            )
        out["hub_D_least"] = big * math.sqrt((limit + c * outer) / (limit - c * outer))
        said.append(f"hub at least {_mm(out['hub_D_least'])} mm outside")
        if p.get("hub_D") is not None:
            out["hub_ok"] = need(p, "hub_D", "length") >= out["hub_D_least"]
            out["ok"] = out["hub_ok"] and ("ok" not in out or out["ok"])
            said.append("hub good" if out["hub_ok"] else "hub TOO THIN")
    elif p.get("hub_D") is not None:
        raise _bad("params.hub_D is judged with hub_yield.")
    ctx.warn(
        "Shaft and bore oiled as the maker says, no grease with MoS2; "
        "shaft h8, bore H8, Rz below 16 um. Tighten crosswise in steps."
    )
    ctx.formula = (
        "p = z F / (tan(cone + rho) pi d L); T = p pi d^2 L mu / 2; "
        "hub D sqrt((Re + C p') / (Re - C p')), p' = p d / D"
    )
    _set(
        ctx,
        out,
        {"p_shaft p_hub": "Pa", "T_max": "N*m", "F_max clamp_force": "N", "hub_D_least": "m"},
    )
    ctx.formatted = sentence(said)
    return out


@op(
    "bonded_hub",
    ("d", "length", "shear", "gap", "gap_factor", "T_factor", "moving", "safety", "T", "F_axial"),
)
def _bonded(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, long, tau = need(p, "d", "length"), need(p, "length", "length"), need(p, "shear", "pressure")
    cut = (
        share(p, "gap_factor", 1.0)
        * share(p, "T_factor", 1.0)
        * (0.25 if choice(p, "moving", ("yes", "no"), "no") == "yes" else 1.0)
    )
    use = tau * cut / number(p, "safety", None, 2.0)
    hold = math.pi * d * long * use
    out: dict[str, Any] = {
        "shear_allowed": use,
        "T_allowed": hold * d / 2,
        "F_allowed": hold,
        "volume": math.pi * d * long * _opt(p, "gap", "length", 5e-5),
    }
    said = [
        f"shear allowed {_mpa(use)}",
        f"holds {fmt_sig(hold * d / 2, 4)} N m or {fmt_sig(hold / 1e3, 4)} kN",
        f"{fmt_sig(out['volume'] * 1e9, 3)} mm3 of product",
    ]
    if p.get("T") is not None or p.get("F_axial") is not None:
        t = need(p, "T", "torque") if p.get("T") is not None else 0.0
        f = need(p, "F_axial", "force") if p.get("F_axial") is not None else 0.0
        out["use"] = math.hypot(2 * t / d, f) / hold
        out["ok"] = out["use"] <= 1
        out["length_needed"] = long * out["use"]
        said.append(
            f"{fmt_sig(out['use'] * 100, 3)} % used, length needed {_mm(out['length_needed'])} mm"
        )
    if long > 1.5 * d:
        ctx.warn("Beyond a length of about 1.5 d the middle carries little.")
    ctx.warn(
        "Take shear, and how much is lost with the gap, the metal and the heat, from the "
        "sheet of the product. Clean and dry parts; passive metals want an activator."
    )
    ctx.formula = "T = pi d^2 L tau / 2; tau = strength x factors / safety; a quarter when the load goes back and forth"
    _set(
        ctx,
        out,
        {
            "shear_allowed": "Pa",
            "T_allowed": "N*m",
            "F_allowed": "N",
            "volume": "m3",
            "length_needed": "m",
        },
    )
    ctx.formatted = sentence(said)
    return out


@op(
    "freewheel",
    ("T", "rollers", "roller_d", "roller_length", "ring_d", "wedge_deg", "mu", "E", "p_allowed"),
)
def _freewheel(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    torque, n = need(p, "T", "torque"), _count(p, "rollers", lo=3)
    dr, long, ring = (
        need(p, "roller_d", "length"),
        need(p, "roller_length", "length"),
        need(p, "ring_d", "length"),
    )
    if n * dr >= math.pi * (ring - dr):
        raise _bad("So many rollers have no room in the ring.")
    angle, mu = math.radians(_opt(p, "wedge_deg", None, 6.0)), number(p, "mu", None, 0.08)
    e = _opt(p, "E", "pressure", 210e9)
    each = torque / (n * ring / 2)
    normal = each / math.tan(angle / 2)
    # two faces: the flat or the cam of the star (roller on a plane), and the ring that embraces the roller
    line = lambda r: math.sqrt(normal / long * e / (2 * math.pi * (1 - 0.09) * r))  # noqa: E731
    flat, hollow = line(dr / 2), line(1 / (2 / dr - 2 / ring))
    out: dict[str, Any] = {
        "normal_force": normal,
        "pressure_star": flat,
        "pressure_ring": hollow,
        "locks": math.tan(angle / 2) < mu,
        "friction_needed": math.tan(angle / 2),
    }
    said = [
        f"{fmt_sig(normal / 1e3, 4)} kN on each roller",
        f"pressure {_mpa(flat)} on the star, {_mpa(hollow)} on the ring",
        f"friction needed {fmt_sig(out['friction_needed'], 3)}, {'it locks' if out['locks'] else 'it SLIPS'}",
    ]
    out["ok"] = out["locks"]
    if p.get("p_allowed") is not None:
        limit = need(p, "p_allowed", "pressure")
        out["T_allowed"] = torque * (limit / flat) ** 2
        out["ok"] = out["locks"] and flat <= limit
        said.append(f"carries {fmt_sig(out['T_allowed'], 4)} N m")
    ctx.warn(
        "Hard faces, 60 HRC and ground. The ring opens with the load and the wedge angle grows: leave a margin on the friction."
    )
    ctx.formula = "N = F / tan(wedge / 2); Hertz on a line: p = sqrt(N E / (2 pi (1 - nu^2) L r))"
    _set(ctx, out, {"normal_force": "N", "pressure_star pressure_ring": "Pa", "T_allowed": "N*m"})
    ctx.formatted = sentence(said)
    return out


_DRIVER = {"electric": 0.0, "hydraulic": 0.0, "engine_multi": 0.25, "engine_single": 0.5}
_DRIVEN = {"uniform": 1.0, "light_shocks": 1.25, "moderate_shocks": 1.5, "heavy_shocks": 2.0}


@op(
    "coupling_choice",
    (
        "T",
        "P",
        "n",
        "driver",
        "driven",
        "starts_per_hour",
        "T_ambient",
        "shaft_d",
        "misalignment",
        "backlash",
        "torsion_soft",
        "overload",
        "electric_insulation",
    ),
)
def _coupling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("T") is not None:
        if p.get("P") is not None:
            raise _bad("Give T, or P with n.")
        torque = need(p, "T", "torque")
    else:
        torque = need(p, "P", "power") / need(p, "n", "angular_velocity")
    service = (
        _DRIVEN[choice(p, "driven", tuple(_DRIVEN), "uniform")]
        + _DRIVER[choice(p, "driver", tuple(_DRIVER), "electric")]
    )
    starts = number(p, "starts_per_hour", None, 10.0)
    often = 1.0 if starts <= 100 else 1.2 if starts <= 200 else 1.4 if starts <= 400 else 1.6
    hot = celsius(p, "T_ambient", 20.0)
    warm = 1.0 if hot <= 30 else 1.2 if hot <= 40 else 1.4 if hot <= 60 else 1.8
    if hot > 100:
        raise _bad("params.T_ambient: above 100 C no elastomer: take an all metal coupling.")
    yes = lambda k: choice(p, k, ("yes", "no"), "no") == "yes"  # noqa: E731
    play, soft, slip, apart = (
        yes("backlash"),
        yes("torsion_soft"),
        yes("overload"),
        yes("electric_insulation"),
    )
    off = choice(p, "misalignment", ("none", "small", "large", "parallel", "angle"), "small")
    kinds = {
        # name: (backlash free, soft, insulates, misalignments it takes, rubber in it)
        "rigid sleeve or flange": (True, False, False, ("none",), False),
        "jaw with elastomer star": (False, True, True, ("none", "small"), True),
        "jaw with star in preload": (True, True, True, ("none", "small"), True),
        "tyre or rubber ring": (True, True, True, ("none", "small", "large", "angle"), True),
        "gear coupling": (False, False, False, ("none", "small", "angle"), False),
        "steel disc pack": (True, False, False, ("none", "small"), False),
        "metal bellows": (True, False, False, ("none", "small"), False),
        "beam (spiral cut)": (True, True, False, ("none", "small"), False),
        "Oldham": (False, False, True, ("none", "small", "parallel"), True),
        "universal joint shaft": (False, False, False, ("none", "small", "large", "angle", "parallel"), False),
        "chain coupling": (False, False, False, ("none", "small"), False),
    }  # fmt: skip
    fit = [
        k
        for k, (free, sft, ins, takes, _) in kinds.items()
        if off in takes and (not play or free) and (not soft or sft) and (not apart or ins)
    ]
    if not fit:
        raise _bad(
            "No kind does all this: join two of them, for example a universal joint shaft with a soft coupling."
        )
    factor = service * often
    out: dict[str, Any] = {
        "T_nominal": torque,
        "service_factor": factor,
        "T_coupling": torque * factor,
        "T_coupling_elastomer": torque * factor * warm,
        "kinds": fit,
        "ok": True,
    }
    said = [
        f"nominal {fmt_sig(torque, 4)} N m",
        f"choose a coupling of {fmt_sig(torque * factor, 4)} N m, {fmt_sig(torque * factor * warm, 4)} with rubber",
        "kinds: " + ", ".join(fit),
    ]
    if slip:
        said.append("with a slipping hub or a ball detent set 30 % above the peak")
        out["T_slip"] = 1.3 * torque * service
    if p.get("shaft_d") is not None:
        d = need(p, "shaft_d", "length")
        out["shaft_stress"] = 16 * torque * factor / (math.pi * d**3)
        said.append(f"the shaft has {_mpa(out['shaft_stress'])} of shear")
    ctx.warn(
        "Usual factors of the workshop: the catalogue of the coupling "
        "has its own, and its limits of speed, bore and misalignment."
    )
    ctx.formula = "T coupling = T x (driven + driver) x starts x temperature (elastomer)"
    _set(
        ctx, out, {"T_nominal T_coupling T_coupling_elastomer T_slip": "N*m", "shaft_stress": "Pa"}
    )
    ctx.formatted = sentence(said)
    return out


# ------------------------------------------------------------------ moving things


@op(
    "ball_transfer",
    (
        "mass",
        "length",
        "width",
        "load_each",
        "pitch",
        "table_length",
        "table_width",
        "surface",
        "speed",
    ),
)
def _balls(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mass, short, long = (
        need(p, "mass", "mass"),
        need(p, "width", "length"),
        need(p, "length", "length"),
    )
    short, long = min(short, long), max(short, long)
    kind = choice(p, "surface", ("hard_steel", "steel", "wood", "cardboard"), "steel")
    push = {"hard_steel": 0.01, "steel": 0.015, "wood": 0.03, "cardboard": 0.05}[kind]
    pitch = need(p, "pitch", "length") if p.get("pitch") is not None else short / 3.5
    under = math.floor(short / pitch + 1e-9) * math.floor(long / pitch + 1e-9)
    if under < 3:
        raise _bad(
            "Fewer than 3 balls lie under the load: bring them closer, to the short side divided by 3.5."
        )
    each = mass * _G / 3
    out: dict[str, Any] = {
        "pitch": pitch,
        "balls_under_load": under,
        "load_on_a_ball": each,
        "push": mass * _G * push,
    }
    said = [
        f"pitch {_mm(pitch)} mm, {under} balls under the load",
        f"count {fmt_sig(each, 4)} N on a ball: only 3 are sure to touch",
        f"push {fmt_sig(out['push'], 3)} N",
    ]
    if p.get("load_each") is not None:
        out["ok"] = each <= need(p, "load_each", "force")
        said.append("the balls hold" if out["ok"] else "the balls do NOT hold")
    if p.get("table_length") is not None:
        out["balls"] = math.ceil(need(p, "table_length", "length") / pitch - 1e-9) * math.ceil(
            need(p, "table_width", "length") / pitch - 1e-9
        )
        said.append(f"{out['balls']} balls for the table")
    if kind in ("wood", "cardboard"):
        ctx.warn("Soft bottoms are marked by the balls: put a plate under them, or take rollers.")
    if p.get("speed") is not None and need(p, "speed", "velocity") > 1.5:
        ctx.warn("Above about 1.5 m/s the small balls inside slide: ask the maker.")
    ctx.formula = (
        "load on a ball = weight / 3; pitch = short side / 3.5; push = weight x rolling friction"
    )
    _set(ctx, out, {"pitch": "m", "load_on_a_ball push": "N"})
    ctx.formatted = sentence(said)
    return out


@op(
    "rotary_actuator",
    (
        "kind",
        "p",
        "D",
        "pinion_d",
        "racks",
        "vane_width",
        "vane_d",
        "shaft_d",
        "vanes",
        "efficiency",
        "angle_deg",
        "time",
        "J",
        "T",
        "energy_allowed",
    ),
)
def _rotary(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", ("rack", "vane"))
    press, eff = need(p, "p", "pressure"), share(p, "efficiency", 0.85)
    turn = math.radians(_opt(p, "angle_deg", None, 90.0))
    if kind == "rack":
        area, arm = math.pi / 4 * need(p, "D", "length") ** 2, need(p, "pinion_d", "length") / 2
        n = _count(p, "racks", 1)
        volume = n * area * arm * turn
        ideal = press * area * arm * n
    else:
        outer, inner, wide = (
            need(p, "vane_d", "length") / 2,
            need(p, "shaft_d", "length") / 2,
            need(p, "vane_width", "length"),
        )
        if inner >= outer:
            raise _bad("params.shaft_d is smaller than vane_d.")
        n = _count(p, "vanes", 1)
        ideal = press * n * wide * (outer**2 - inner**2) / 2
        volume = n * wide * (outer**2 - inner**2) / 2 * turn
        if turn > math.radians(280 if n == 1 else 100):
            raise _bad("One vane turns up to about 280 degrees, two up to 100.")
    torque = ideal * eff
    out: dict[str, Any] = {
        "T": torque,
        "volume": volume,
        "free_air": volume * (press + 101325) / 101325,
    }
    said = [
        f"torque {fmt_sig(torque, 4)} N m",
        f"{fmt_sig(volume * 1e6, 4)} cm3 for a stroke, {fmt_sig(out['free_air'] * 1e3, 4)} litres of free air",
    ]
    ok = True
    if p.get("T") is not None:
        out["use"] = need(p, "T", "torque") / torque
        ok = out["use"] <= 0.5 if p.get("J") is not None else out["use"] <= 0.7
        said.append(f"{fmt_sig(out['use'] * 100, 3)} % of it is used")
    if p.get("time") is not None:
        span = need(p, "time", "time")
        out["flow"] = volume / span
        out["speed_mean"] = turn / span
        if p.get("J") is not None:
            j = need(p, "J", "mass_moment")
            # speed at the end is twice the mean one when it speeds up all the way
            out["energy_at_the_stop"] = 0.5 * j * (2 * turn / span) ** 2
            out["T_to_accelerate"] = 2 * j * turn / span**2
            said.append(f"{fmt_sig(out['energy_at_the_stop'], 4)} J at the stop")
            if p.get("energy_allowed") is not None:
                ok = ok and out["energy_at_the_stop"] <= need(p, "energy_allowed", "energy")
                said.append(
                    "the cushion holds" if ok else "TOO MUCH: slower, or shock absorbers outside"
                )
    elif p.get("J") is not None:
        raise _bad("params.J counts with the time of the stroke.")
    if "use" in out or "energy_allowed" in p:
        out["ok"] = ok
    ctx.warn(
        "The stop takes the energy, not the torque: the inertia of the load decides the size more often than its weight."
    )
    ctx.formula = (
        "rack: T = p A r n; vane: T = p b (R^2 - r^2) / 2; energy = J (2 angle / time)^2 / 2"
    )
    _set(
        ctx,
        out,
        {
            "T T_to_accelerate": "N*m",
            "volume free_air": "m3",
            "flow": "m3/s",
            "speed_mean": "rad/s",
            "energy_at_the_stop": "J",
        },
    )
    ctx.formatted = sentence(said)
    return out


@op(
    "positioning_error",
    (
        "travel",
        "pitch_error",
        "backlash",
        "encoder_step",
        "abbe_offsets",
        "angles_urad",
        "expansion",
        "dT",
        "force",
        "stiffness",
        "squareness_urad",
        "travel_y",
        "allowed",
    ),
)
def _position(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    long = need(p, "travel", "length")
    parts: dict[str, float] = {}
    if p.get("pitch_error") is not None:  # per 300 mm, as screws and racks are sold
        parts["pitch of the screw"] = need(p, "pitch_error", "length") * long / 0.3
    for key, name in (("backlash", "backlash"), ("encoder_step", "step of the encoder")):
        if p.get(key) is not None:
            parts[name] = need(p, key, "length")
    arms, angles = p.get("abbe_offsets"), p.get("angles_urad")
    if (arms is None) != (angles is None):
        raise _bad(
            "abbe_offsets and angles_urad go together: the arm from the scale to the tool, and the tilt of the carriage."
        )
    if arms is not None:
        if not isinstance(arms, list) or not isinstance(angles, list) or len(arms) != len(angles):
            raise _bad(
                "params.abbe_offsets and angles_urad are two lists as long as each other.",
                '{"abbe_offsets": [[80, "mm"]], "angles_urad": [30]}',
            )
        for i, (a, u) in enumerate(zip(arms, angles, strict=True), 1):
            parts[f"tilt {i} on its arm"] = (
                need({"abbe_offsets": a}, "abbe_offsets", "length")
                * need({"angles_urad": u}, "angles_urad", None)
                * 1e-6
            )
    if p.get("dT") is not None:
        parts["heat"] = (
            _opt(p, "expansion", "thermal_expansion", 11.5e-6) * long * need(p, "dT", None)
        )
    if p.get("force") is not None:
        parts["spring of the axis"] = need(p, "force", "force") / need(p, "stiffness", "stiffness")
    if p.get("squareness_urad") is not None:
        parts["squareness"] = (
            need(p, "squareness_urad", None) * 1e-6 * need(p, "travel_y", "length")
        )
    if not parts:
        raise _bad(
            "Give at least one cause: pitch_error, backlash, encoder_step, "
            "abbe_offsets with angles_urad, dT, force with stiffness, squareness_urad."
        )
    worst, likely = sum(parts.values()), math.sqrt(sum(v * v for v in parts.values()))
    order = sorted(parts.items(), key=lambda x: -x[1])
    out: dict[str, Any] = {
        "worst": worst,
        "likely": likely,
        "parts": {k: v for k, v in order},
        "first_cause": order[0][0],
    }
    um = lambda v: fmt_sig(v * 1e6, 3)  # noqa: E731
    said = [
        f"likely {um(likely)} um, worst {um(worst)} um",
        "; ".join(f"{k} {um(v)} um" for k, v in order),
    ]
    if p.get("allowed") is not None:
        out["ok"] = likely <= need(p, "allowed", "length")
        said.append(
            "within what is asked" if out["ok"] else f"NOT enough: begin from {order[0][0]}"
        )
    ctx.warn(
        "A scale on the carriage takes away screw, backlash and heat of the screw, not "
        "the tilt: put it near the tool. Steady errors can be mapped and corrected."
    )
    ctx.formula = "likely = root of the sum of squares; tilt = arm x angle (Abbe); heat = a L dT; spring = F / k"
    ctx.units = {"worst": "m", "likely": "m", "parts": "m"}
    ctx.formatted = sentence(said)
    return out


@op(
    "trolley_drive",
    (
        "mass",
        "driven_share",
        "mu",
        "slope_percent",
        "speed",
        "acceleration",
        "rolling",
        "wheel_d",
        "efficiency",
        "pressed_force",
        "safety",
    ),
)
def _trolley(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m = need(p, "mass", "mass")
    slope = math.atan(_opt(p, "slope_percent", None, 0.0) / 100 if p.get("slope_percent") else 0.0)
    v = need(p, "speed", "velocity")
    gain = need(p, "acceleration", "acceleration") if p.get("acceleration") is not None else 0.0
    roll = number(p, "rolling", None, 0.015)
    down = m * _G * math.cos(slope)
    steady = m * _G * math.sin(slope) + roll * down
    pull = steady + m * gain
    mu, safe = number(p, "mu", None, 0.25), number(p, "safety", None, 1.3)
    if p.get("pressed_force") is not None:
        if p.get("driven_share") is not None:
            raise _bad(
                "Give pressed_force, for a wheel pushed by a spring, or driven_share of the weight."
            )
        on = need(p, "pressed_force", "force")
    else:
        on = share(p, "driven_share", 0.5) * down
    grip = mu * on
    eff = share(p, "efficiency", 0.85)
    out: dict[str, Any] = {
        "pull_steady": steady,
        "pull_start": pull,
        "grip": grip,
        "ok": grip >= safe * pull,
        "pressed_force_needed": safe * pull / mu,
        "P_steady": steady * v / eff,
        "P_start": pull * v / eff,
    }
    out["slope_most_percent"] = 100 * max(0.0, (grip / safe - m * gain) / (m * _G) - roll)
    said = [
        f"pull {fmt_sig(steady, 4)} N, {fmt_sig(pull, 4)} N at the start",
        f"grip {fmt_sig(grip, 4)} N, {'enough' if out['ok'] else 'it SLIPS'}",
        f"power {fmt_sig(out['P_steady'], 4)} W, {fmt_sig(out['P_start'], 4)} W at the start",
    ]
    if p.get("wheel_d") is not None:
        d = need(p, "wheel_d", "length")
        out |= {"wheel_speed": 2 * v / d, "wheel_torque": pull * d / 2}
        said.append(
            f"wheel {fmt_sig(2 * v / d * 30 / math.pi, 4)} rpm, {fmt_sig(pull * d / 2, 4)} N m"
        )
    ctx.warn(
        "Wet, oily or dusty rails halve the friction. On a slope add a brake that holds without current."
    )
    ctx.formula = "pull = m g (sin + rolling cos) + m a; it does not slip if mu N >= safety x pull"
    _set(
        ctx,
        out,
        {
            "pull_steady pull_start grip pressed_force_needed": "N",
            "P_steady P_start": "W",
            "wheel_speed": "rad/s",
            "wheel_torque": "N*m",
        },
    )
    ctx.formatted = sentence(said)
    return out


# ------------------------------------------------------------------ bearings


@op("bearing_grease", ("kind", "d", "D", "B", "n", "T", "vertical", "dirty", "shocks"))
def _grease(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(
        p,
        "kind",
        ("ball", "cylindrical_roller", "needle", "spherical_roller", "tapered_roller"),
        "ball",
    )
    d, big, wide = (need(p, k, "length") * 1e3 for k in ("d", "D", "B"))
    if big <= d:
        raise _bad("params.D is the outside of the bearing, larger than d.")
    n = need(p, "n", "angular_velocity") * 30 / math.pi
    k = {"ball": 10, "cylindrical_roller": 5, "needle": 5}.get(kind, 1)
    hours = k * (14e6 / (n * math.sqrt(d)) - 4 * d)
    hot = celsius(p, "T", 70.0)
    cut = 0.5 ** (max(0.0, hot - 70) / 15)
    yes = lambda key: choice(p, key, ("yes", "no"), "no") == "yes"  # noqa: E731
    for key in ("vertical", "dirty", "shocks"):
        cut *= 0.5 if yes(key) else 1.0
    speed = n * (d + big) / 2
    out: dict[str, Any] = {
        "interval_h": max(0.0, hours * cut),
        "refill": 0.005 * big * wide / 1e3,
        "ndm": speed,
    }
    volume = math.pi / 4 * (big**2 - d**2) * wide
    out["first_fill"] = 0.3 * volume * 0.9e-6
    limit = {
        "ball": 500e3,
        "cylindrical_roller": 450e3,
        "needle": 300e3,
        "spherical_roller": 250e3,
        "tapered_roller": 250e3,
    }[kind]
    out["ok"] = hours > 0 and speed <= limit
    said = [
        f"grease every {fmt_sig(out['interval_h'], 3)} h of work with {fmt_sig(out['refill'] * 1e3, 3)} g",
        f"first fill about {fmt_sig(out['first_fill'] * 1e3, 3)} g, and a third to a half of the housing",
        f"n dm {fmt_sig(speed, 4)} mm/min",
    ]
    if not out["ok"]:
        said.append("TOO FAST for usual grease: take oil, or a grease for spindles")
    if out["interval_h"] > 30000:
        ctx.warn("Above 30,000 h the grease ages by itself: change it every 3 to 5 years.")
    if hot > 110:
        ctx.warn("Above 110 C a usual lithium grease does not last: ask for polyurea, or for oil.")
    ctx.warn("Too much grease heats the bearing. Never mix greases with different soaps.")
    ctx.formula = (
        "hours = K (14e6 / (n d^0.5) - 4 d), K 10 balls, 5 cylinders and needles, 1 spherical and tapered; "
        "half every 15 C above 70; grams = 0.005 D B"
    )
    ctx.units = {"interval_h": "h", "refill": "kg", "first_fill": "kg", "ndm": "mm/min"}
    ctx.formatted = sentence(said)
    return out


@op(
    "bearing_clearance",
    (
        "d",
        "D",
        "clearance_min",
        "clearance_max",
        "class",
        "kind",
        "shaft_over_min",
        "shaft_over_max",
        "housing_over_min",
        "housing_over_max",
        "dT",
        "expansion",
        "wanted_min",
        "hollow_d",
    ),
)
def _clearance(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, big = need(p, "d", "length"), need(p, "D", "length")
    if big <= d:
        raise _bad("params.D is the outside of the bearing, larger than d.")
    if p.get("class") is not None:
        if p.get("clearance_min") is not None or p.get("clearance_max") is not None:
            raise _bad("Give class, or clearance_min with clearance_max.")
        names = ("C2", "CN", "C3", "C4", "C5")
        grade = choice(p, "class", names)
        rows = more_bearings()["clearance"][
            choice(p, "kind", ("ball", "cylindrical_roller"), "ball")
        ]
        row = next((r for r in rows if d * 1e3 <= r[0] + 1e-9), None)
        pair = row[1 + names.index(grade)] if row else None
        if pair is None:
            raise _bad(f"The table has no {grade} for a bore of {_mm(d)} mm.")
        low, high = pair[0] * 1e-6, pair[1] * 1e-6
    else:
        if p.get("kind") is not None:
            raise _bad("params.kind counts with class.")
        low = need(p, "clearance_min", "length", positive=False)
        high = need(p, "clearance_max", "length")
    if low > high:
        raise _bad("params.clearance_min is above clearance_max.")
    zero = lambda k: need(p, k, "length", positive=False) if p.get(k) is not None else 0.0  # noqa: E731
    smooth = lambda v, size: max(0.0, v * size / (size + 2e-3))  # noqa: E731  part of the interference that stays after the peaks are flat
    # diameter of the raceways, and how much each ring follows its fit
    f, e = d + (big - d) / 4, big - (big - d) / 4
    hollow = need(p, "hollow_d", "length") / d if p.get("hollow_d") is not None else 0.0
    if hollow >= 1:
        raise _bad("params.hollow_d is the hole of the shaft, smaller than d.")
    inner = d / f * (1 - hollow**2) / (1 - hollow**2 * (d / f) ** 2)
    outer = e / big
    grow = [smooth(zero(f"shaft_over_{k}"), d) * inner for k in ("min", "max")]
    shrink = [smooth(zero(f"housing_over_{k}"), big) * outer for k in ("min", "max")]
    warm = (
        _opt(p, "expansion", "thermal_expansion", 12e-6)
        * need(p, "dT", None, positive=False)
        * (d + big)
        / 2
        if p.get("dT") is not None
        else 0.0
    )
    least, most = low - grow[1] - shrink[1] - warm, high - grow[0] - shrink[0] - warm
    want = _opt(p, "wanted_min", "length", 0.0) if p.get("wanted_min") is not None else 0.0
    out: dict[str, Any] = {
        "working_min": least,
        "working_max": most,
        "lost_shaft": grow,
        "lost_housing": shrink,
        "lost_heat": warm,
        "ok": least >= want - 1e-12,
    }
    um = lambda v: fmt_sig(v * 1e6, 3)  # noqa: E731
    said = [
        f"in work {um(least)} to {um(most)} um",
        f"lost: shaft {um(grow[0])} to {um(grow[1])}, housing {um(shrink[0])} to {um(shrink[1])}, heat {um(warm)} um",
    ]
    said.append(
        "good" if out["ok"] else "TOO TIGHT: take the next class of clearance, or a lighter fit"
    )
    if least < 0:
        ctx.warn("Below zero the bearing runs in preload: heat grows and can make it seize.")
    ctx.warn(
        "Class C2 to C5 from the table of one maker for ball and cylindrical roller bearings; the other kinds have their own."
    )
    ctx.formula = (
        "working = clearance - interference x ring factor (shaft d / F, housing E / D) - a dT (d + D) / 2; "
        "F and E are the raceways"
    )
    _set(ctx, out, {"working_min working_max lost_shaft lost_housing lost_heat": "m"})
    ctx.formatted = sentence(said)
    return out
