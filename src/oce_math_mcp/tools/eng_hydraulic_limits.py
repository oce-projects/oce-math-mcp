"""eng_calc: limit situations of hydraulic systems, level 54 (D169): pressure shocks, cavitation, closed oil, end of stroke.

Formulas: Joukowsky and Michaud with the wave speed in an elastic pipe; stiffness of a liquid with free air,
1/K' = x_l / K + x_g / (n p); Bernoulli from the tank to the inlet of the pump, Henry for the air that leaves the oil,
Buck for the vapour pressure of water, ISA for the air pressure at a height; cavitation number (p2 - pv) / (p1 - p2);
energy of the moving mass for the end of stroke; two metering edges in series with a cylinder; ISO 4406 for the
cleanliness of the oil. Values of the fluids: usual figures of the manuals of hydraulics.
"""

from __future__ import annotations

import math
import re
from typing import Any

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, from_text, need
from .eng_design import op, share
from .eng_hydraulics import _LPM, _flow, _length, _loss, _pressure
from .eng_llm import _bad, _opt, _seconds

_ATM = 101325.0
_G = 9.80665

# bulk modulus Pa, density kg/m3, share of air dissolved at 1 atm, volume expansion 1/K, water vapour
_FLUIDS: dict[str, tuple[float, float, float, float, bool]] = {
    "mineral_oil": (1.75e9, 870.0, 0.09, 7.0e-4, False),
    "water": (2.19e9, 998.0, 0.019, 2.1e-4, True),
    "water_glycol": (2.85e9, 1080.0, 0.015, 6.0e-4, True),
    "oil_water_emulsion": (2.0e9, 980.0, 0.03, 3.0e-4, True),
    "synthetic": (2.85e9, 1130.0, 0.08, 7.0e-4, False),
}


def _fluid(p: dict[str, Any]) -> tuple[str, float, float, float, float, bool]:
    if str(p.get("fluid", "")).strip().lower() in ("oil", "hydraulic oil"):
        p = p | {"fluid": "mineral_oil"}
    name = choice(p, "fluid", tuple(_FLUIDS), "mineral_oil")
    k, rho, air, beta, wet = _FLUIDS[name]
    if p.get("bulk_modulus") is not None:
        k = need(p, "bulk_modulus", "pressure")
        if not 1e8 <= k <= 1e10:
            raise _bad('params.bulk_modulus: about 1.4 to 3 GPa for a liquid, as [17500, "bar"].')
    if p.get("rho") is not None:
        rho = need(p, "rho", "density")
    return name, k, rho, air, beta, wet


def _vapour(t: float, wet: bool) -> float:
    """Vapour pressure in Pa: water (Buck, 0 to 100 C and a little above), almost nothing for an oil."""
    if not wet:
        return 30.0
    if not 0 <= t <= 120:
        raise _bad("A fluid with water: from 0 to 120 C.")
    return 611.21 * math.exp((18.678 - t / 234.5) * t / (257.14 + t))


def _free_air(p: dict[str, Any], default: float = 0.0) -> float:
    air = _opt(p, "air", None, default)
    if air > 0.2:
        raise _bad(
            "params.air: share of free air at atmospheric pressure, up to 0.2; 0.01 for 1 %."
        )
    return air


def _stiffness(k: float, air: float, p_abs: float, n: float) -> float:
    """Bulk modulus of a liquid with free air; air is the share of the volume at atmospheric pressure."""
    gas = air * (_ATM / p_abs) ** (1 / n)
    liquid = (1 - air) * (1 - (p_abs - _ATM) / k)
    return (gas + liquid) / (liquid / k + gas / (n * p_abs))


def _viscosity(p: dict[str, Any], default: float) -> float:
    if p.get("nu") is None:
        return default
    raw = from_text(p["nu"])
    if isinstance(raw, int | float) and not isinstance(raw, bool) and raw > 0.1:
        raise _bad(
            f'params.nu = {raw:g} without a unit is in m2/s: write [{raw:g}, "cSt"].',
            f'{{"nu": [{raw:g}, "cSt"]}}',
        )
    return need(p, "nu", "kinematic_viscosity")


def _gauge(p: dict[str, Any], key: str, default: float = 0.0) -> float:
    """A gauge pressure that may be 0 or missing."""
    raw = from_text(p.get(key))
    if raw is None:
        return default
    if isinstance(raw, int | float) and not isinstance(raw, bool) and raw == 0:
        return 0.0
    if isinstance(raw, list) and raw and raw[0] == 0:
        return 0.0
    return _pressure(p, key)


# ---------------------------------------------------------------- shocks and closed oil


@op(
    "line_shock",
    (
        "fluid",
        "Q",
        "v",
        "D",
        "t_wall",
        "L",
        "E",
        "p",
        "closing_time",
        "p_limit",
        "air",
        "temperature",
        "rho",
        "bulk_modulus",
        "wave_speed",
    ),
)
def _shock(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    name, k, rho, _, _, wet = _fluid(p)
    if (p.get("Q") is None) == (p.get("v") is None):
        raise _bad(
            "Give Q or v.",
            '{"fluid": "mineral_oil", "Q": [100, "L/min"], "D": [25, "mm"], "t_wall": [3, "mm"], "L": 10, "p": [200, "bar"]}',
        )
    bore, length = _length(p, "D", 5), need(p, "L", "length")
    v = need(p, "v", "velocity") if p.get("v") is not None else _flow(p) / (math.pi / 4 * bore**2)
    work = _gauge(p, "p")
    air = _free_air(p)
    if p.get("wave_speed") is not None:
        a = need(p, "wave_speed", "velocity")
    else:
        wall = _length(p, "t_wall", 0.5)
        young = 206e9 if p.get("E") is None else need(p, "E", "pressure")
        kf = _stiffness(k, air, work + _ATM, 1.4)
        a = math.sqrt(kf / rho / (1 + kf * bore / (young * wall)))
    tc = 2 * length / a
    t = _opt(p, "closing_time", "time", 0.0)
    full = rho * a * v
    dp = full if t <= tc else 2 * rho * length * v / t
    peak, low = work + dp, work - dp
    vapour = _vapour(celsius(p, "temperature", 20.0 if wet else 40.0), wet) - _ATM
    breaks = low < vapour
    out: dict[str, Any] = {
        "velocity": v,
        "wave_speed": a,
        "critical_time": tc,
        "fast_closing": t <= tc,
        "overpressure": dp,
        "largest_overpressure": full,
        "peak_pressure": peak,
        "lowest_pressure": max(low, vapour),
        "column_breaks": breaks,
    }
    text = (
        f"{name.replace('_', ' ')} at {fmt_sig(v, 3)} m/s: the wave runs at {fmt_sig(a, 4)} m/s and comes back in "
        f"{_seconds(tc)}; closing {f'in {_seconds(t)}' if t else 'at once'} adds {fmt_sig(dp / 1e5, 3)} bar, peak "
        f"{fmt_sig(peak / 1e5, 4)} bar"
    )
    if p.get("p_limit") is not None:
        room = _pressure(p, "p_limit") - work
        if room <= 0:
            raise _bad("p_limit must be above the working pressure p.")
        out["closing_time_needed"] = 0.0 if full <= room else 2 * rho * length * v / room
        out["velocity_for_any_closing"] = room / (rho * a)
        text += (
            "; any closing time is safe"
            if full <= room
            else f"; close in at least {_seconds(out['closing_time_needed'])}, or slow down to "
            f"{fmt_sig(out['velocity_for_any_closing'], 3)} m/s"
        )
        if dp > room * (1 + 1e-9):
            ctx.warn(
                "Peak above the limit: slower valve (ramp or soft-shift), larger pipe, accumulator or relief valve close to it."
            )
    if breaks:
        ctx.warn(
            "The wave that comes back would fall below the vapour pressure: the column of liquid breaks, and when it closes "
            "again the shock can be higher than the one computed here. Check valve towards the tank, or slower closing."
        )
    ctx.units = {
        "velocity": "m/s",
        "wave_speed": "m/s",
        "critical_time": "s",
        "overpressure": "Pa",
        "largest_overpressure": "Pa",
        "peak_pressure": "Pa",
        "lowest_pressure": "Pa",
        "closing_time_needed": "s",
        "velocity_for_any_closing": "m/s",
    }
    ctx.formula = (
        "a = sqrt((K'/rho) / (1 + K' D / (E t))); closing within 2 L / a: dp = rho a v (Joukowsky), slower: dp = 2 rho L v / t "
        "(Michaud); 1/K' = x_l / K + x_g / (1.4 p)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Gauge pressures. A valve closes the flow only in the last part of its stroke: use the time in which the flow stops, not "
        "the time of the whole stroke. In a hose the wave is slower: give wave_speed of the maker."
    )
    return out


@op(
    "closed_oil",
    (
        "V",
        "fluid",
        "p0",
        "p1",
        "dT",
        "air",
        "time",
        "p_limit",
        "bulk_modulus",
        "rho",
        "expansion",
        "wall_expansion",
    ),
)
def _closed(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    """Oil shut in a volume: pressed to p1, or heated by dT."""
    name, k, _, _, beta, _ = _fluid(p)
    if (p.get("p1") is None) == (p.get("dT") is None):
        raise _bad(
            "Give p1 (press the oil) or dT (heat the closed oil).",
            '{"V": [10, "L"], "p1": [250, "bar"]}',
        )
    raw = from_text(p.get("V"))
    if isinstance(raw, int | float) and not isinstance(raw, bool) and raw > 1:
        raise _bad(
            f'params.V = {raw:g} without a unit is in m3: write [{raw:g}, "L"] or [{raw:g}, "m3"].',
            f'{{"V": [{raw:g}, "L"]}}',
        )
    volume, p0, air = need(p, "V", "volume"), _gauge(p, "p0"), _free_air(p)
    start = p0 + _ATM

    def shrink(p_abs: float) -> float:
        """Share of the volume that disappears from start to p_abs, slow compression."""
        gas = air * _ATM * (1 / start - 1 / p_abs)
        return (1 - air) * (p_abs - start) / k + gas

    if p.get("p1") is not None:
        p1 = _pressure(p, "p1")
        if p1 <= p0:
            raise _bad("p1 must be above p0.")
        dv = volume * shrink(p1 + _ATM)
        energy = volume * (
            (1 - air) * (p1 - p0) ** 2 / (2 * k)
            + air * _ATM * (math.log((p1 + _ATM) / start) - (1 - start / (p1 + _ATM)))
        )
        out: dict[str, Any] = {
            "oil_needed": dv,
            "share": dv / volume,
            "energy": energy,
            "stiffness": (p1 - p0) * volume / dv,
        }
        text = (
            f"To go from {fmt_sig(p0 / 1e5)} to {fmt_sig(p1 / 1e5)} bar, {fmt_sig(volume * 1000)} L of {name.replace('_', ' ')} "
            f"need {fmt_sig(dv * 1000, 3)} L more ({fmt_sig(dv / volume * 100, 3)} %); {fmt_sig(energy, 3)} J are stored"
        )
        if p.get("time") is not None:
            out["flow"] = dv / need(p, "time", "time")
            text += f"; in this time that is {fmt_sig(out['flow'] / _LPM, 3)} L/min"
        ctx.warn(
            "The same oil comes back when the volume is opened: release it slowly through a small hole first, or the line shakes."
        )
    else:
        dt = need(p, "dT", None)
        if dt > 200:
            raise _bad("params.dT: difference of temperature in K, up to 200.")
        if p.get("expansion") is not None:
            beta = need(p, "expansion", None)
        steel = _opt(p, "wall_expansion", None, 1.2e-5)
        grow = (beta - 3 * steel) * dt
        if grow <= 0:
            raise _bad("The walls grow more than the liquid: no pressure.")
        lo, hi = start, start + 2 * k
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if shrink(mid) < grow else (lo, mid)
        rise = lo - start
        out = {
            "pressure_rise": rise,
            "final_pressure": p0 + rise,
            "rise_per_kelvin": rise / dt,
            "oil_to_release": volume * grow,
        }
        text = (
            f"Closed and heated by {fmt_sig(dt)} K, the pressure rises by {fmt_sig(rise / 1e5, 3)} bar, to "
            f"{fmt_sig((p0 + rise) / 1e5, 4)} bar; to keep it steady {fmt_sig(volume * grow * 1e6, 3)} cm3 must get out"
        )
        if p.get("p_limit") is not None:
            out["ok"] = p0 + rise <= _pressure(p, "p_limit") * (1 + 1e-9)
            if not out["ok"]:
                ctx.warn("Above the limit: a small thermal relief valve on every closed volume.")
        ctx.warn(
            "Rigid walls: a long hose or a thin pipe gives and the pressure rises less. Typical case: a cylinder locked by check "
            "valves in the sun, or a line between two closed valves."
        )
    ctx.units = {
        "oil_needed": "m3",
        "energy": "J",
        "stiffness": "Pa",
        "flow": "m3/s",
        "pressure_rise": "Pa",
        "final_pressure": "Pa",
        "rise_per_kelvin": "Pa/K",
        "oil_to_release": "m3",
    }
    ctx.formula = "dV = V (dp / K + x (p_atm/p0 - p_atm/p1)); heated: dV = V (beta - 3 alpha) dT"
    ctx.formatted = text + "."
    return out


# ---------------------------------------------------------------- cavitation


@op(
    "pump_suction",
    (
        "fluid",
        "Q",
        "D",
        "L",
        "nu",
        "rho",
        "fittings",
        "lift",
        "filter_dp",
        "p_tank",
        "altitude",
        "temperature",
        "p_min",
    ),
)
def _suction(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    _, _, rho, dissolved, _, wet = _fluid(p)
    q, bore = _flow(p), _length(p, "D", 5)
    length = _opt(p, "L", "length", 1.0)
    nu, zeta = _viscosity(p, 1e-6 if wet else 46e-6), _opt(p, "fittings", None, 1.0)
    raw = from_text(p.get("lift"))
    lift = 0.0 if raw is None or raw == 0 else need(p, "lift", "length", positive=False)
    if abs(lift) > 100:
        raise _bad('params.lift is in m: write [500, "mm"] for millimetres.')
    height = _opt(p, "altitude", "length", 0.0)
    if height > 9000:
        raise _bad("params.altitude: height above the sea in m, up to 9000.")
    around = _ATM * (1 - 2.25577e-5 * height) ** 5.25588
    above = _gauge(p, "p_tank")
    if abs(above - _ATM) < 0.02e5:
        raise _bad(
            "params.p_tank is the gauge pressure in the tank, above the atmosphere: leave it out for an open tank."
        )
    tank = around + above
    if p.get("fittings") is None:
        ctx.warn(
            "fittings = 1 assumed (sum of the loss coefficients: inlet, bends, valve): give yours, or 0."
        )
    strainer = _gauge(p, "filter_dp")
    t = celsius(p, "temperature", 20.0 if wet else 40.0)
    boil = _vapour(t, wet)
    # oil: usual limit of the data sheets; water: 0.3 bar (3 m) above boiling
    least = boil + 0.3e5 if wet else 0.8e5
    if p.get("p_min") is not None:
        least = _pressure(p, "p_min")
    if p.get("p_min") is not None and least >= tank:
        raise _bad(
            "p_min is an absolute pressure at the inlet of the pump, below the pressure in the tank (usually 0.7-0.9 bar)."
        )

    def inlet(d: float, visc: float) -> tuple[float, float, float]:
        v, _, each = _loss(q, d, visc, rho)
        lost = each * length + zeta * rho * v * v / 2 + strainer
        return tank - rho * _G * lift - rho * v * v / 2 - lost, v, lost

    at, v, lost = inlet(bore, nu)
    limit = max(least, boil)
    free = max(0.0, dissolved * (tank - at) / at * (t + 273.15) / 273.15) if at > boil else None
    state = "cavitation" if at <= boil else "below the limit of the pump" if at < limit else "good"
    out: dict[str, Any] = {
        "inlet_pressure": max(at, 0.0),
        "vacuum": around - max(at, 0.0),
        "velocity": v,
        "losses": lost,
        "vapour_pressure": boil,
        "margin": at - limit,
        "state": state,
        "air_released": free,
        "largest_lift": lift + (at - limit) / (rho * _G),
    }
    if inlet(20.0, nu)[0] > limit:
        lo, hi = 1e-4, 20.0
        for _ in range(100):
            mid = math.sqrt(lo * hi)
            lo, hi = (lo, mid) if inlet(mid, nu)[0] >= limit else (mid, hi)
        out["bore_needed"] = hi
    else:
        out["bore_needed"] = None
        ctx.warn(
            "No pipe is large enough: lower the pump below the level, or press the tank slightly."
        )
    if state == "good" and not wet:
        lo, hi = nu, 1.0
        for _ in range(100):
            mid = math.sqrt(lo * hi)
            lo, hi = (mid, hi) if inlet(bore, mid)[0] >= limit else (lo, mid)
        out["largest_viscosity"] = lo
    if state == "cavitation":
        ctx.warn(
            "The liquid boils at the inlet: noise, holes in the metal and a pump that dies in hours."
        )
    elif state != "good":
        ctx.warn(
            "Too much vacuum: air leaves the oil and collapses in the pump (noise, wear, less flow). Larger and shorter "
            "suction pipe, no filter there, pump below the level, warmer oil, slower motor."
        )
    if v > (1.5 if not wet else 2.0):
        ctx.warn(
            f"{fmt_sig(v, 3)} m/s is fast for a suction pipe: 0.5-1.2 m/s for oil, up to 1.5-2 for water."
        )
    if strainer > 0.1e5:
        ctx.warn(
            "More than 0.1 bar lost in the suction filter: 0.03 bar when clean is a usual limit."
        )
    ctx.units = {
        "inlet_pressure": "Pa",
        "vacuum": "Pa",
        "velocity": "m/s",
        "losses": "Pa",
        "vapour_pressure": "Pa",
        "margin": "Pa",
        "largest_lift": "m",
        "bore_needed": "m",
        "largest_viscosity": "m2/s",
    }
    ctx.formula = (
        "p_inlet = p_tank - rho g lift - rho v^2/2 - (lambda L/D + zeta) rho v^2/2 - filter; air released = a (p_tank - p)/p "
        "(Henry)"
    )
    ctx.formatted = (
        f"{fmt_sig(max(at, 0) / 1e5, 3)} bar absolute at the pump ("
        f"{fmt_sig((around - max(at, 0)) / 1e5, 3)} bar of vacuum), limit "
        f"{fmt_sig(limit / 1e5, 3)}: {state}"
        + (
            f"; at most {fmt_sig(free * 100, 2)} % of air can leave the liquid"
            if free is not None
            else ""
        )
        + (
            f"; pipe of at least {fmt_sig(out['bore_needed'] * 1000, 3)} mm"
            if out["bore_needed"]
            else ""
        )
        + (
            f"; oil up to {fmt_sig(out['largest_viscosity'] * 1e6, 3)} cSt at the cold start"
            if "largest_viscosity" in out
            else ""
        )
        + "."
    )
    ctx.warn(
        "lift: inlet of the pump above the level (negative below it). p_min and all inlet pressures are absolute: 0.8 bar is a "
        "usual limit for oil, 0.3 bar above boiling for water; the data sheet of the pump rules (at its speed)."
    )
    return out


@op("valve_cavitation", ("p1", "p2", "fluid", "temperature", "sigma", "rho", "bulk_modulus"))
def _valve(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    _, _, rho, _, _, wet = _fluid(p)
    p1, p2 = _pressure(p, "p1"), _gauge(p, "p2")
    if p2 >= p1:
        raise _bad("p1 is before the valve and p2 after it: p1 must be higher.")
    critical = _opt(p, "sigma", None, 0.4)
    if not 0.05 <= critical <= 5:
        raise _bad("params.sigma: critical cavitation number of the valve, 0.2 to 1.5.")
    boil = _vapour(celsius(p, "temperature", 20.0 if wet else 40.0), wet)
    up, down = p1 + _ATM - boil, p2 + _ATM - boil
    number = down / (up - down)
    ratio = critical / (1 + critical)  # lowest p2 / p1 of one stage, above the vapour pressure
    stages = max(1, math.ceil(math.log(down / up) / math.log(ratio) - 1e-9))
    back = up * ratio + boil - _ATM
    ctx.units = {"back_pressure_needed": "Pa", "largest_drop": "Pa", "jet_velocity": "m/s"}
    ctx.formula = (
        "sigma = (p2 - pv) / (p1 - p2), absolute pressures; no cavitation above the critical value"
    )
    good = number >= critical
    ctx.formatted = (
        f"Cavitation number {fmt_sig(number, 3)} against {fmt_sig(critical)}: {'good' if good else 'the jet cavitates'}; "
        f"after the valve at least {fmt_sig(max(back, 0) / 1e5, 3)} bar, or {stages} step"
        f"{'s' if stages > 1 else ''} in series; jet at "
        f"{fmt_sig(math.sqrt(2 * (p1 - p2) / rho), 3)} m/s."
    )
    if not good:
        ctx.warn(
            "Noise and worn edges: put back-pressure after the valve, or share the drop among valves or holes in series."
        )
    ctx.warn(
        "The critical number depends on the shape: about 0.2 for a long smooth edge, 0.4 for a sharp "
        "spool or hole, 1 or more for "
        "a ball or butterfly valve."
    )
    return {
        "sigma": number,
        "ok": good,
        "back_pressure_needed": max(back, 0.0),
        "largest_drop": (up - up * ratio),
        "stages": stages,
        "jet_velocity": math.sqrt(2 * (p1 - p2) / rho),
    }


# ---------------------------------------------------------------- cylinders at the limit


def _areas(p: dict[str, Any]) -> tuple[float, float, float, float]:
    bore, rod = _length(p, "D", 5), _length(p, "d", 5)
    if rod >= bore:
        raise _bad("The rod d must be smaller than the bore D.")
    return bore, rod, math.pi / 4 * bore**2, math.pi / 4 * (bore**2 - rod**2)


@op("cylinder_limits", ("D", "d", "p", "pull", "v", "Q", "p_limit"))
def _limits_cyl(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    """Pressure multiplied on the rod side, and the empty space behind a load that runs away."""
    _, _, a1, a2 = _areas(p)
    supply, pull = _gauge(p, "p"), _opt(p, "pull", "force", 0.0)
    rod = (supply * a1 + pull) / a2
    out: dict[str, Any] = {"ratio": a1 / a2, "rod_pressure": rod}
    text = (
        f"Rod side closed: {fmt_sig(rod / 1e5, 4)} bar there with {fmt_sig(supply / 1e5, 4)} bar on the piston "
        f"(areas {fmt_sig(a1 / a2, 3)} to 1)"
    )
    if p.get("p_limit") is not None:
        limit = _pressure(p, "p_limit")
        out["ok"] = rod <= limit * (1 + 1e-9)
        out["largest_supply"] = max(0.0, (limit * a2 - pull) / a1)
        text += f"; supply up to {fmt_sig(out['largest_supply'] / 1e5, 4)} bar"
        if not out["ok"]:
            ctx.warn(
                "The rod side goes above the limit of tube, seals and fittings: relief valve on the "
                "rod side, or meter the flow in."
            )
    if (p.get("v") is None) != (p.get("Q") is None):
        raise _bad("Give v (speed of the load) and Q (flow of the pump) together.")
    if p.get("v") is not None:
        need_q = need(p, "v", "velocity") * a1
        gap = max(0.0, need_q - _flow(p))
        out |= {"flow_needed": need_q, "flow_missing": gap}
        if gap > 1e-12 + 1e-9 * need_q:
            text += f"; the load runs away: {fmt_sig(gap / _LPM, 3)} L/min are missing behind the piston"
            ctx.warn(
                "The space behind the piston empties and the oil cavitates: counterbalance valve on the rod side, or an "
                "anti-cavitation check valve from the tank line for the missing flow."
            )
        else:
            text += "; the pump follows the load"
    ctx.units = {
        "rod_pressure": "Pa",
        "largest_supply": "Pa",
        "flow_needed": "m3/s",
        "flow_missing": "m3/s",
    }
    ctx.formula = "p_rod = (p A1 + F) / A2; flow behind the piston = v A1"
    ctx.formatted = text + "."
    ctx.warn("pull: load that pulls the rod out, such as a hanging weight.")
    return out


@op(
    "cylinder_cushion",
    ("m", "v", "length", "D", "d", "area", "p_drive", "A_drive", "angle_deg", "p_limit"),
)
def _cushion(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mass, v, c = need(p, "m", "mass"), need(p, "v", "velocity"), _length(p, "length", 1)
    if p.get("area") is not None:
        area = need(p, "area", "area")
    elif p.get("D") is not None:
        bore, inner = _length(p, "D", 5), _length(p, "d", 5) if p.get("d") is not None else 0.0
        if inner >= bore:
            raise _bad("d (rod or cushion spear) must be smaller than D.")
        area = math.pi / 4 * (bore**2 - inner**2)
    else:
        raise _bad(
            "Give area, the ring that brakes, or D and d.",
            '{"m": 1000, "v": 0.5, "length": [40, "mm"], "D": [80, "mm"], "d": [56, "mm"]}',
        )
    raw = from_text(p.get("angle_deg"))
    angle = 0.0 if raw is None or raw == 0 else need(p, "angle_deg", None, positive=False)
    if abs(angle) > 90:
        raise _bad("params.angle_deg: -90 (moving up) to 90 (moving down).")
    drive = _gauge(p, "p_drive")
    push = 0.0
    if drive:
        push = drive * (
            need(p, "A_drive", "area")
            if p.get("A_drive") is not None
            else math.pi / 4 * _length(p, "D", 5) ** 2
        )
    moving = mass * v * v / 2
    weight = mass * _G * math.sin(math.radians(angle)) * c
    total = moving + weight + push * c
    if total <= 0:
        ctx.formula, ctx.formatted = (
            "1/2 m v^2 + m g c sin(angle)",
            "Gravity stops the load by itself.",
        )
        return {"kinetic_energy": moving, "energy": total, "mean_pressure": 0.0, "ok": True}
    mean = total / (area * c)
    out: dict[str, Any] = {
        "kinetic_energy": moving,
        "energy": total,
        "mean_pressure": mean,
        "deceleration": v * v / (2 * c),
        "time": 2 * c / v,
    }
    text = (
        f"{fmt_sig(total, 4)} J to stop ({fmt_sig(moving, 4)} J of motion): {fmt_sig(mean / 1e5, 4)} "
        f"bar on average in the cushion, "
        f"{fmt_sig(out['deceleration'], 3)} m/s2, {fmt_sig(out['time'] * 1000, 3)} ms"
    )
    if p.get("p_limit") is not None:
        limit = _pressure(p, "p_limit")
        out["ok"] = 2 * mean <= limit * (1 + 1e-9)
        extra = limit / 2 * area - push - mass * _G * math.sin(math.radians(angle))
        out["length_needed"] = moving / extra if extra > 0 else None
        text += (
            f"; length needed {fmt_sig(out['length_needed'] * 1000, 3)} mm"
            if out["length_needed"]
            else "; no length is enough"
        )
        if not out["ok"]:
            ctx.warn(
                "The peak (about twice the mean) goes above the limit: longer cushion, slower entry "
                "with a proportional valve, or outer shock absorbers."
            )
    ctx.units = {
        "kinetic_energy": "J",
        "energy": "J",
        "mean_pressure": "Pa",
        "deceleration": "m/s2",
        "time": "s",
        "length_needed": "m",
    }
    ctx.formula = (
        "1/2 m v^2 + m g c sin(angle) + p_drive A c = p_mean A_cushion c; check on 2 p_mean"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Mean pressure of a perfect cushion: with a fixed hole the peak at the entry is about twice as high. Compare the energy "
        "with the diagram of the maker. angle_deg: positive when the load moves down."
    )
    return out


@op(
    "cylinder_load",
    ("m", "angle_deg", "friction", "v", "time", "distance", "F_extra", "p", "efficiency"),
)
def _load(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mass = need(p, "m", "mass")
    raw = from_text(p.get("angle_deg"))
    angle = 0.0 if raw is None or raw == 0 else need(p, "angle_deg", None, positive=False)
    if abs(angle) > 90:
        raise _bad("params.angle_deg: slope from -90 (down) to 90 (up).")
    mu, extra = _opt(p, "friction", None, 0.0), _opt(p, "F_extra", "force", 0.0)
    if mu > 2:
        raise _bad("params.friction: coefficient, such as 0.15.")
    given = [k for k in ("time", "distance") if p.get(k) is not None]
    if (p.get("v") is None) == bool(given) or len(given) > 1:
        raise _bad(
            "To accelerate give v with time or distance; none of them for a steady motion.",
            '{"m": 2000, "friction": 0.15, "v": 1, "distance": [200, "mm"], "p": [45, "bar"]}',
        )
    acc = 0.0
    if given:
        v = need(p, "v", "velocity")
        acc = (
            v / need(p, "time", "time")
            if given == ["time"]
            else v * v / (2 * need(p, "distance", "length"))
        )
    slope = mass * _G * math.sin(math.radians(angle))
    rub = mu * mass * _G * math.cos(math.radians(angle))
    force = slope + rub + mass * acc + extra
    out: dict[str, Any] = {
        "force": force,
        "slope_force": slope,
        "friction_force": rub,
        "inertia_force": mass * acc,
        "acceleration": acc,
        "steady_force": slope + rub + extra,
    }
    text = (
        f"{fmt_sig(force / 1000, 4)} kN: slope {fmt_sig(slope / 1000, 3)}, friction {fmt_sig(rub / 1000, 3)}, "
        f"acceleration {fmt_sig(mass * acc / 1000, 3)} kN"
    )
    if p.get("p") is not None and force > 0:
        bore = math.sqrt(4 * force / (math.pi * _pressure(p) * share(p, "efficiency", 0.9)))
        out["bore_needed"] = bore
        text += f"; bore of at least {fmt_sig(bore * 1000, 4)} mm when pushing"
    if force < 0 or out["steady_force"] < 0:
        ctx.warn(
            "The load pulls the cylinder: counterbalance valve, and check cylinder_limits for the rod side and the empty space."
        )
    ctx.units = {
        "force": "N",
        "slope_force": "N",
        "friction_force": "N",
        "inertia_force": "N",
        "acceleration": "m/s2",
        "steady_force": "N",
        "bore_needed": "m",
    }
    ctx.formula = "F = m g sin(angle) + mu m g cos(angle) + m a + F_extra; a = v/t or v^2/(2 s)"
    ctx.formatted = text + "."
    ctx.warn(
        "efficiency 0.9 for the friction of the seals and the back-pressure. A long rod can buckle: euler_buckling."
    )
    return out


@op("regenerative_circuit", ("D", "d", "Q", "p", "F"))
def _regen(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    bore, _, a1, a2 = _areas(p)
    rod = a1 - a2
    q, press = _flow(p), _pressure(p)
    out: dict[str, Any] = {
        "speed": q / rod,
        "force": press * rod,
        "speed_normal": q / a1,
        "force_normal": press * a1,
        "speed_back": q / a2,
        "flow_in_piston": q / rod * a1,
        "flow_from_rod": q / rod * a2,
        "rod_for_equal_speeds": bore / math.sqrt(2),
    }
    if p.get("F") is not None:
        out["ok"] = need(p, "F", "force") <= out["force"] * (1 + 1e-9)
        if not out["ok"]:
            ctx.warn(
                "Too little force with the two sides joined: switch to the normal circuit before the work begins."
            )
    ctx.units = {
        "speed": "m/s",
        "force": "N",
        "speed_normal": "m/s",
        "force_normal": "N",
        "speed_back": "m/s",
        "flow_in_piston": "m3/s",
        "flow_from_rod": "m3/s",
        "rod_for_equal_speeds": "m",
    }
    ctx.formula = "both sides at the pump pressure: v = Q / A_rod, F = p A_rod"
    ctx.formatted = (
        f"Sides joined: out at {fmt_sig(out['speed'], 3)} m/s with {fmt_sig(out['force'] / 1000, 3)} kN, against "
        f"{fmt_sig(out['speed_normal'], 3)} m/s and {fmt_sig(out['force_normal'] / 1000, 3)} kN of the normal circuit; "
        f"{fmt_sig(out['flow_in_piston'] / _LPM, 4)} L/min enter the piston side: size pipes and valve for this flow."
    )
    ctx.warn(
        "Without losses: the flow that comes from the rod side needs a higher pressure there, and the force falls by that loss."
    )
    return out


@op(
    "valve_cylinder",
    ("Q_nominal", "dp_nominal", "p_supply", "p_return", "D", "d", "F", "way", "opening", "ratio"),
)
def _valve_cyl(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    """Speed of a cylinder driven by a proportional or servo valve that meters both sides."""
    _, _, a1, a2 = _areas(p)
    way = choice(p, "way", ("out", "in"), "out")
    into, back = (a1, a2) if way == "out" else (a2, a1)
    qn, dpn = _flow(p, "Q_nominal"), _pressure(p, "dp_nominal")
    ps, pt = _pressure(p, "p_supply"), _gauge(p, "p_return")
    raw = from_text(p.get("F"))
    load = 0.0 if raw is None or raw == 0 else need(p, "F", "force", positive=False)
    opening, ratio = share(p, "opening", 1.0), _opt(p, "ratio", None, 1.0)
    if not 0.1 <= ratio <= 10:
        raise _bad(
            "params.ratio: flow of the rod-side edge over the piston-side edge, 0.5 for a 2:1 spool."
        )
    q_in = opening * qn * (1.0 if way == "out" else ratio)
    q_out = opening * qn * (ratio if way == "out" else 1.0)
    left = ps * into - pt * back - load
    stall = ps * into - pt * back
    if left <= 0:
        ctx.formula = "F = p1 A1 - p2 A2"
        ctx.formatted = f"It does not move: at most {fmt_sig(stall / 1000, 4)} kN at this pressure."
        return {"speed": 0.0, "stall_force": stall, "ok": False}
    v = math.sqrt(left / (dpn * ((into / q_in) ** 2 * into + (back / q_out) ** 2 * back)))
    p_in = ps - dpn * (v * into / q_in) ** 2
    p_out = pt + dpn * (v * back / q_out) ** 2
    empty = p_in < -0.2e5
    if empty:
        ctx.warn(
            "The side that fills falls below the atmosphere: the oil cavitates. Spool with the ratio of the areas, or a "
            "counterbalance valve."
        )
    if p_out > ps * 1.0001:
        ctx.warn("The side that empties is above the supply pressure: check tube and seals.")
    ctx.units = {
        "speed": "m/s",
        "flow_in": "m3/s",
        "flow_out": "m3/s",
        "pressure_in": "Pa",
        "pressure_out": "Pa",
        "stall_force": "N",
        "valve_loss": "W",
    }
    ctx.formula = "each edge: Q = Q_nominal sqrt(dp / dp_nominal); p_in A_in - p_out A_out = F"
    ctx.formatted = (
        f"{'Out' if way == 'out' else 'In'} at {fmt_sig(v, 3)} m/s with {fmt_sig(v * into / _LPM, 4)} L/min; "
        f"{fmt_sig(p_in / 1e5, 3)} bar on the side that fills, {fmt_sig(p_out / 1e5, 3)} bar on the other; it stalls at "
        f"{fmt_sig(stall / 1000, 4)} kN."
    )
    ctx.warn(
        "dp_nominal is for one edge: 5 bar for a proportional valve rated at 10 bar in total, 35 bar for a servo valve rated at "
        "70. F against the motion is positive. For good control load the valve to 2/3 of the supply pressure at most."
    )
    return {
        "speed": v,
        "flow_in": v * into,
        "flow_out": v * back,
        "pressure_in": p_in,
        "pressure_out": p_out,
        "stall_force": stall,
        "valve_loss": max(0.0, ps * v * into - pt * v * back - load * v),
        "ok": not empty,
    }


@op(
    "cylinder_frequency",
    (
        "D",
        "d",
        "stroke",
        "m",
        "V_piston_side",
        "V_rod_side",
        "fluid",
        "air",
        "p",
        "bulk_modulus",
        "rho",
        "residual",
        "v",
    ),
)
def _frequency(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    _, _, a1, a2 = _areas(p)
    stroke, mass = _length(p, "stroke", 30), need(p, "m", "mass")
    _, k, _, _, _, _ = _fluid(p)
    if p.get("bulk_modulus") is None and p.get("fluid") is None:
        k = 1.4e9  # oil in a real machine, with hoses and a little air
    kf = _stiffness(k, _free_air(p), _gauge(p, "p", 1e7) + _ATM, 1.4)
    v1 = _opt(p, "V_piston_side", "volume", 0.0) + 0.02 * a1 * stroke
    v2 = _opt(p, "V_rod_side", "volume", 0.0) + 0.02 * a2 * stroke

    def spring(x: float) -> float:
        return kf * (a1**2 / (v1 + a1 * x) + a2**2 / (v2 + a2 * (stroke - x)))

    lo, hi = 0.0, stroke
    for _ in range(200):  # the sum of two convex curves has one lowest point
        a, b = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        lo, hi = (lo, b) if spring(a) < spring(b) else (a, hi)
    x = (lo + hi) / 2
    c = spring(x)
    omega = math.sqrt(c / mass)
    left = share(p, "residual", 0.1)
    ramp = 2 / (omega * left)
    out: dict[str, Any] = {
        "stiffness": c,
        "weakest_position": x,
        "angular_frequency": omega,
        "frequency": omega / (2 * math.pi),
        "ramp_time": ramp,
    }
    text = (
        f"Softest at {fmt_sig(x * 1000, 3)} mm out: {fmt_sig(c / 1e6, 3)} kN/mm, "
        f"{fmt_sig(out['frequency'], 3)} Hz; ramp of at least "
        f"{fmt_sig(ramp * 1000, 3)} ms to leave less than {fmt_sig(left * 100)} % of oscillation"
    )
    if p.get("v") is not None:
        v = need(p, "v", "velocity")
        out["ramp_distance"] = v * ramp / 2
        out["ramp_force"] = mass * v / ramp
        text += f", {fmt_sig(out['ramp_distance'] * 1000, 3)} mm to reach the speed"
    if out["frequency"] < 3:
        ctx.warn(
            "Below about 3 Hz the load swings and is hard to position: shorter pipes, larger bore, no hoses."
        )
    ctx.units = {
        "stiffness": "N/m",
        "weakest_position": "m",
        "angular_frequency": "rad/s",
        "frequency": "Hz",
        "ramp_time": "s",
        "ramp_distance": "m",
        "ramp_force": "N",
    }
    ctx.formula = (
        "C = K (A1^2/V1 + A2^2/V2) at its lowest; omega = sqrt(C/m); a straight ramp of time T leaves at most 2/(omega T) of the "
        "speed as oscillation"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Volumes from the cylinder to the valve; 2 % of the stroke is added for the ends. Without fluid the oil is taken at "
        "14,000 bar, as measured in machines with hoses. The frame of the machine makes it softer."
    )
    return out


# ---------------------------------------------------------------- clean oil

# highest number of particles in 1 mL for the codes 0 to 28 of ISO 4406
_CODES = (
    0.01, 0.02, 0.04, 0.08, 0.16, 0.32, 0.64, 1.3, 2.5, 5, 10, 20, 40, 80, 160, 320, 640, 1300,
    2500, 5000, 10000, 20000, 40000, 80000, 160000, 320000, 640000, 1300000, 2500000,
)  # fmt: skip
# lowest pressure in bar and the code wanted
_TARGETS: dict[str, tuple[tuple[int, str], ...]] = {
    "servo_valve": ((210, "15/13/10"), (0, "16/14/11")),
    "proportional_valve": ((210, "16/14/11"), (0, "17/15/12")),
    "cartridge_valve": ((140, "17/15/12"), (0, "18/16/13")),
    "solenoid_valve": ((210, "19/17/14"), (0, "20/18/15")),
    "variable_piston_pump": ((210, "16/14/11"), (140, "17/15/12"), (0, "18/16/13")),
    "fixed_piston_pump": ((140, "18/16/13"), (0, "19/17/14")),
    "variable_vane_pump": ((140, "17/15/12"), (0, "18/16/13")),
    "vane_or_gear_pump": ((140, "20/18/15"), (0, "21/19/16")),
}
_MESH = {15: 5, 16: 5, 17: 7, 18: 12, 19: 12, 20: 21, 21: 21}


def _code(text: Any) -> list[int]:
    m = re.fullmatch(r"\s*(\d{1,2})\s*/\s*(\d{1,2})\s*/\s*(\d{1,2})\s*", str(text))
    if m is None or any(int(x) > 28 for x in m.groups()):
        raise _bad(
            "params.code: three numbers up to 28 as 18/16/13 (4, 6 and 14 um).",
            '{"code": "18/16/13"}',
        )
    code = [int(x) for x in m.groups()]
    if not code[0] >= code[1] >= code[2]:
        raise _bad("params.code: the numbers cannot rise: the larger particles are fewer.")
    return code


@op("oil_cleanliness", ("counts", "code", "components", "p", "beta"))
def _clean(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    text = []
    if p.get("counts") is not None and p.get("code") is not None:
        raise _bad("Give counts or code, not both.")
    code: list[int] | None = None
    if p.get("counts") is not None:
        raw = p["counts"]
        if not isinstance(raw, list) or len(raw) != 3:
            raise _bad(
                "params.counts: particles in 1 mL larger than 4, 6 and 14 um.",
                '{"counts": [1800, 500, 60]}',
            )
        n = [_opt({"counts": x}, "counts", None, 0.0) for x in raw]
        if not n[0] >= n[1] >= n[2] or n[0] > _CODES[-1]:
            raise _bad(
                f"params.counts must not rise from 4 to 14 um, up to {_CODES[-1]:.0f} in 1 mL."
            )
        code = [next(i for i, top in enumerate(_CODES) if x <= top) for x in n]
    elif p.get("code") is not None:
        code = _code(p["code"])
    if code is not None:
        out["code"] = "/".join(map(str, code))
        out["most_particles"] = [_CODES[c] for c in code]
        text.append(
            f"ISO 4406 {out['code']}: up to "
            + ", ".join(
                f"{_CODES[c]:g} above {s} um" for c, s in zip(code, (4, 6, 14), strict=True)
            )
            + " in 1 mL"
        )
    if p.get("components") is not None:
        names = p["components"] if isinstance(p["components"], list) else [p["components"]]
        if not names or any(x not in _TARGETS for x in names):
            raise _bad(
                f"params.components: some of {', '.join(_TARGETS)}.",
                '{"components": ["proportional_valve"], "p": [210, "bar"]}',
            )
        bar = _pressure(p) / 1e5
        targets = {x: next(c for top, c in _TARGETS[x] if bar > top or top == 0) for x in names}
        worst = min(targets, key=lambda x: _code(targets[x]))
        goal = _code(targets[worst])
        out |= {
            "targets": targets,
            "target": targets[worst],
            "strictest": worst,
            "filter": _MESH[goal[0]] / 1e6,
        }
        text.append(
            f"target {targets[worst]} for the {worst.replace('_', ' ')}: filter of {_MESH[goal[0]]} um(c) with beta 1000"
        )
        if code is not None:
            out["ok"] = all(c <= g for c, g in zip(code, goal, strict=True))
            text.append("clean enough" if out["ok"] else "too dirty")
            if not out["ok"]:
                ctx.warn(
                    "Dirtier than the target: flush the system, filter the new oil too (it is often 21/19/16 or worse)."
                )
    if p.get("beta") is not None:
        beta = need(p, "beta", None)
        if beta < 1:
            raise _bad(
                "params.beta: particles before the filter over particles after it, 1 or more."
            )
        out["efficiency"] = 1 - 1 / beta
        text.append(f"beta {fmt_sig(beta)} stops {fmt_sig(out['efficiency'] * 100, 4)} %")
    if not text:
        raise _bad(
            "Give counts, code, components with p, or beta.",
            '{"components": ["proportional_valve"], "p": [210, "bar"]}',
        )
    ctx.units = {"filter": "m"}
    ctx.formula = "ISO 4406: each code doubles the particles; efficiency = 1 - 1/beta (ISO 16889)"
    ctx.formatted = "; ".join(text) + "."
    ctx.warn(
        "Usual targets for mineral oil: the most delicate part rules. The maker of that part has the last word."
    )
    return out


_DROPS = {"suction": 0.03e5, "return": 0.5e5}


@op(
    "filter_select",
    (
        "Q",
        "place",
        "p",
        "area_ratio",
        "nu",
        "rho",
        "dp_housing",
        "dp_element",
        "care",
        "surroundings",
    ),
)
def _filter(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q, place = _flow(p), choice(p, "place", ("suction", "return", "pressure"), "return")
    nu = _viscosity(p, 46e-6)
    rho = 870.0 if p.get("rho") is None else need(p, "rho", "density")
    ratio = _opt(p, "area_ratio", None, 1.0)
    if ratio < 1:
        raise _bad("params.area_ratio: piston area over rod-side area, 1 or more.")
    if ratio > 1 and place != "return":
        raise _bad("area_ratio is for the return filter: the cylinder sends back more oil.")
    limit = _DROPS.get(place) or (1.2e5 if _pressure(p) > 110e5 else 0.5e5)
    care = choice(p, "care", ("good", "fair", "poor"), "fair")
    around = choice(p, "surroundings", ("clean", "workshop", "harsh"), "workshop")
    factor = {"good": (1.0, 1.0, 1.3), "fair": (1.0, 1.5, 1.7), "poor": (1.3, 2.0, 2.3)}[care][
        ("clean", "workshop", "harsh").index(around)
    ]
    real = q * ratio
    thick = nu / 30e-6
    out: dict[str, Any] = {
        "flow": real,
        "flow_for_catalogue": real * factor,
        "factor": factor,
        "largest_drop": limit,
        "viscosity_factor": thick,
        "largest_element_drop_30cSt": limit / thick,
    }
    text = (
        f"{place} filter: {fmt_sig(real / _LPM, 4)} L/min, look in the catalogue at "
        f"{fmt_sig(real * factor / _LPM, 4)} L/min; clean, it may "
        f"lose {fmt_sig(limit / 1e5, 2)} bar"
    )
    if p.get("dp_element") is not None or p.get("dp_housing") is not None:
        house, element = _gauge(p, "dp_housing"), _gauge(p, "dp_element")
        drop = house * rho / 900 + element * thick
        out |= {"drop": drop, "ok": drop <= limit * (1 + 1e-9)}
        text += f"; it loses {fmt_sig(drop / 1e5, 3)} bar with this oil: {'good' if out['ok'] else 'too much'}"
        if not out["ok"]:
            ctx.warn("A larger filter: it also lasts longer.")
    if place == "suction":
        ctx.warn(
            "A suction filter starves the pump when it is dirty or the oil is cold: coarse mesh only, with a vacuum switch; see "
            "pump_suction."
        )
    ctx.units = {
        "flow": "m3/s",
        "flow_for_catalogue": "m3/s",
        "largest_drop": "Pa",
        "largest_element_drop_30cSt": "Pa",
        "drop": "Pa",
    }
    ctx.formula = (
        "dp = dp_housing rho/900 + dp_element nu/30 (curves of the catalogue at 30 cSt, 900 kg/m3)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "area_ratio: a cylinder going in sends back more oil than the pump gives. Accumulators add their own flow. At the cold "
        "start the loss follows the viscosity: a bypass valve is needed."
    )
    return out
