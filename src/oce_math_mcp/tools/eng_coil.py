"""eng_calc: flow and heat in a tube bent into a helix, drawer eng_heat (D180).

Laminar friction of C. M. White (1929), turbulent friction and critical Reynolds number of H. Ito (1959), laminar heat
transfer at constant wall temperature of Manlapaz and Churchill (1981), as in Incropera, Fundamentals of Heat and Mass
Transfer, section 8.7; turbulent heat transfer of Gnielinski with the friction of the coil; linear between the laminar
limit and Re = 22000 (Gnielinski, VDI Heat Atlas, G3). The pitch enters with the radius of curvature of the helix.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import fmt_sig, need, qty, temperature
from .eng_design import op, sentence
from .eng_llm import _bad, _opt

_TURBULENT = 2.2e4


def _smooth(re: float) -> float:
    """Darcy friction of a smooth straight pipe (Filonenko)."""
    return (1.82 * math.log10(re) - 1.64) ** -2


def coil_friction(re: float, ratio: float) -> float:
    """Darcy friction factor; ratio = tube diameter / diameter of curvature."""
    if re < critical(ratio):
        de = re * math.sqrt(ratio)
        gain = 1.0 if de <= 11.6 else 1 / (1 - (1 - (11.6 / de) ** 0.45) ** 2.2)
        return 64 / re * gain
    return 0.304 * re**-0.25 + 0.029 * math.sqrt(ratio)


def critical(ratio: float) -> float:
    return 2300 * (1 + 12 * math.sqrt(ratio))


def _laminar(re: float, pr: float, ratio: float) -> float:
    a = 1 + 957 / (ratio * re * re * pr)
    b = 1 + 0.477 / pr
    de = re * math.sqrt(ratio)
    return ((3.66 + 4.343 / a) ** 3 + 1.158 * (de / b) ** 1.5) ** (1 / 3)


def _turbulent(re: float, pr: float, ratio: float) -> float:
    f = 0.3164 * re**-0.25 + 0.03 * math.sqrt(ratio)
    return f / 8 * re * pr / (1 + 12.7 * math.sqrt(f / 8) * (pr ** (2 / 3) - 1))


def coil_nusselt(re: float, pr: float, ratio: float) -> float:
    low = critical(ratio)
    if re <= low:
        return _laminar(re, pr, ratio)
    if re >= _TURBULENT:
        return _turbulent(re, pr, ratio)
    g = (_TURBULENT - re) / (_TURBULENT - low)
    return g * _laminar(low, pr, ratio) + (1 - g) * _turbulent(_TURBULENT, pr, ratio)


@op(
    "helical_coil",
    (
        "d",
        "D",
        "pitch",
        "turns",
        "length",
        "rho",
        "mu",
        "cp",
        "k",
        "flow",
        "m_dot",
        "velocity",
        "T_in",
        "T_wall",
        "T_out",
    ),
)
def _coil(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, big = need(p, "d", "length"), need(p, "D", "length")
    pitch = _opt(p, "pitch", "length", 0.0)
    if big <= d:
        raise _bad("params.D is the diameter of the coil between the centres of the tube: larger than d.")  # fmt: skip
    if 0 < pitch < d:
        raise _bad("params.pitch is smaller than the tube: the turns would overlap.")
    curve = big * (1 + (pitch / (math.pi * big)) ** 2)
    turn = math.hypot(math.pi * big, pitch)
    rho, mu = need(p, "rho", "density"), need(p, "mu", "dynamic_viscosity")
    cp, k = need(p, "cp", "specific_heat"), need(p, "k", "thermal_conductivity")
    area = math.pi / 4 * d * d
    given = [x for x in ("flow", "m_dot", "velocity") if p.get(x) is not None]
    if len(given) != 1:
        raise _bad("Give one of flow, m_dot and velocity.")
    if given[0] == "velocity":
        v = need(p, "velocity", "velocity")
    elif given[0] == "flow":
        v = need(p, "flow", "flow_rate") / area
    else:
        v = need(p, "m_dot", "mass_flow_rate") / (rho * area)
    re, pr, ratio = rho * v * d / mu, mu * cp / k, d / curve
    if pr < 0.5:
        raise _bad("Liquid metals (Prandtl below 0.5) are outside these formulas.")
    nu, f = coil_nusselt(re, pr, ratio), coil_friction(re, ratio)
    h, cap = nu * k / d, rho * v * area * cp
    t_in, t_wall = temperature(p, "T_in", need=False), temperature(p, "T_wall", need=False)
    t_out = temperature(p, "T_out", need=False)
    sizes = [x for x in ("turns", "length", "T_out") if p.get(x) is not None]
    if len(sizes) != 1:
        raise _bad("Give one of turns, length and T_out (the coil is then sized).")
    if t_out is not None:
        if t_in is None or t_wall is None:
            raise _bad("To size the coil give T_in, T_wall and T_out.")
        share = (t_out - t_wall) / (t_in - t_wall) if t_in != t_wall else 0.0
        if not 0 < share < 1:
            raise _bad("params.T_out must lie between T_in and T_wall.")
        length = -math.log(share) * cap / (h * math.pi * d)
    elif p.get("length") is not None:
        length = need(p, "length", "length")
    else:
        length = need(p, "turns", None) * turn
    ntu = h * math.pi * d * length / cap
    low = critical(ratio)
    out: dict[str, Any] = {
        "length": length,
        "turns": length / turn,
        "height": length / turn * pitch + d,
        "velocity": v,
        "Re": re,
        "Re_critical": low,
        "Dean": re * math.sqrt(ratio),
        "Pr": pr,
        "regime": "laminar" if re <= low else "turbulent" if re >= _TURBULENT else "transition",
        "Nu": nu,
        "h": h,
        "friction_factor": f,
        "pressure_drop": f * length / d * rho * v * v / 2,
        "effectiveness": -math.expm1(-ntu),
    }
    straight = 64 / re if re < 2300 else _smooth(re)
    out["friction_ratio"] = f / straight
    text = [
        f"tube {fmt_sig(length, 4)} m long, {fmt_sig(out['turns'], 3)} turns, {out['regime']} flow at Re {fmt_sig(re, 4)}",
        f"h = {fmt_sig(h, 4)} W/(m2 K), pressure drop {fmt_sig(out['pressure_drop'], 4)} Pa",
    ]
    if t_in is not None and t_wall is not None:
        leave = t_wall + (t_in - t_wall) * math.exp(-ntu)
        out |= {"T_out": leave - 273.15, "heat": cap * (t_in - leave)}
        text.append(f"{fmt_sig(out['heat'], 4)} W, outlet at {fmt_sig(leave - 273.15, 4)} C")
    ctx.units = {
        key: u
        for key, u in {
            "length": "m", "height": "m", "velocity": "m/s", "h": "W/(m2*K)", "pressure_drop": "Pa", "T_out": "C", "heat": "W",
        }.items()
        if key in out
    }  # fmt: skip
    ctx.formula = (
        "curvature D_c = D (1 + (pitch / (pi D))^2), Dean = Re sqrt(d / D_c); laminar: White and Manlapaz-Churchill; "
        "turbulent: Ito and "
        "Gnielinski; T_out = T_wall + (T_in - T_wall) exp(-h A / (m cp))"
    )
    ctx.formatted = sentence(text)
    if length / d < 100 and re <= low:
        ctx.warn(
            "Short coil in laminar flow: the entrance exchanges more than this, so the result is on the safe side."
        )
    if out["regime"] == "transition":
        ctx.warn(
            "Transition between laminar and turbulent: the coefficient is a straight line between the two, uncertain."
        )
    if t_in is not None and t_in == t_wall:
        ctx.warn("T_in equals T_wall: no heat is exchanged.")
    if qty(p, "pitch", "length", need=False, positive=False) is None:
        ctx.warn("pitch not given: flat turns, height without meaning.")
    ctx.warn(
        "Wall at one temperature, properties at the mean temperature of the fluid. Losses of the ends not included."
    )
    return out
