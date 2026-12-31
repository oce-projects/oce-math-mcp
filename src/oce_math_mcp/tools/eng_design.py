"""eng_calc: calculations shared by the design projects of many trades, level 41 (D155).

Formulas: mean of order p of a duty cycle, (sum(x^p t) / sum(t))^(1/p) (p = 2 for heating, 3 and 10/3 for the life of
bearings); combinations of actions of EN 1990 (6.10, 6.14b, 6.15b, 6.16b) with the factors given by the caller; first-
order heating of a machine, dT = P R (1 - exp(-t / (R C))) (the thermal model of the duties S1, S2 and S3);
compliances in series 1/k = sum(1/k_i); torque of a drive J alpha + T, with its rms over the cycle.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable
from functools import wraps
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import Op, celsius, fmt_sig, from_text, need, qty, range_guard
from .eng_base import op as register
from .eng_llm import _bad, _count, _opt

# ------------------------------------------------------------------ calculations shared by many trades


def _curve(p: dict[str, Any], key: str) -> tuple[Any, float, float]:
    raw = p.get(key)
    example = '{"curve_1": {"points": [[0, 40], [2, 36], [4, 25]]}, "curve_2": {"coefficients": [10, 0, 1.2]}}'
    if isinstance(raw, dict) and set(raw) == {"points"}:
        pts = raw["points"]
        if (
            isinstance(pts, list)
            and len(pts) >= 2
            and all(isinstance(q, list) and len(q) == 2 for q in pts)
        ):
            xy = sorted(
                (
                    need({"x": a}, "x", None, positive=False),
                    need({"y": b}, "y", None, positive=False),
                )
                for a, b in pts
            )
            xs, ys = [a for a, _ in xy], [b for _, b in xy]
            if len(set(xs)) == len(xs):
                return (lambda t: float(np.interp(t, xs, ys))), xs[0], xs[-1]
    if (
        isinstance(raw, dict)
        and set(raw) == {"coefficients"}
        and isinstance(raw["coefficients"], list)
        and raw["coefficients"]
    ):
        c = [need({"c": v}, "c", None, positive=False) for v in raw["coefficients"]]
        return (lambda t: math.fsum(a * t**i for i, a in enumerate(c))), -math.inf, math.inf
    raise _bad(
        f"params.{key}: points [[x, y], ...] with different x, or coefficients [a0, a1, a2] of a0 + a1 x + a2 x^2.",
        example,
    )


# Largest bare number (in SI units) that makes sense for an input, and the unit that was probably meant. Seen with a local
# model: a battery of 74 (J), a wear of 0.2 (m), a copper layer of 0.035 (m). Above the limit the unit must be written.
_BARE: dict[str, tuple[float, str]] = {
    "bushing_wear.d": (2, "mm"),
    "bushing_wear.L": (2, "mm"),
    "bushing_wear.wear_allowed": (0.02, "mm"),
    "chain_drive.pitch": (0.3, "mm"),
    "worm_gear.m": (0.1, "mm"),
    "worm_gear.d1": (2, "mm"),
    "bevel_gear.m": (0.1, "mm"),
    "bevel_gear.b": (1, "mm"),
    "gear_contact.m": (0.1, "mm"),
    "gear_contact.b": (1, "mm"),
    "key_joint.d": (2, "mm"),
    "key_joint.b": (0.3, "mm"),
    "key_joint.h": (0.3, "mm"),
    "key_joint.l": (2, "mm"),
    "critical_speed.d": (3, "mm"),
    "rope_drum.rope_diameter": (0.2, "mm"),
    "linear_motion.lead": (0.5, "mm"),
    "linear_motion.root_diameter": (0.5, "mm"),
    "column_resistance.A": (5, "mm2"),
    "column_resistance.I": (5, "cm4"),
    "column_resistance.L": (300, "mm"),
    "concrete_section.b": (20, "mm"),
    "concrete_section.d": (10, "mm"),
    "concrete_section.A_s": (0.5, "mm2"),
    "concrete_section.A_s2": (0.5, "mm2"),
    "timber_beam.b": (3, "mm"),
    "timber_beam.h": (5, "mm"),
    "stairs_ramp.rise": (0.5, "cm"),
    "stairs_ramp.going": (1.5, "cm"),
    "pcb_track.thickness": (0.002, "um"),
    "pcb_track.width": (0.3, "mm"),
    "pcb_track.via_drill": (0.02, "mm"),
    "track_impedance.width": (0.1, "mm"),
    "track_impedance.height": (0.05, "mm"),
    "track_impedance.thickness": (0.002, "um"),
    "engine_power.bore": (2, "mm"),
    "engine_power.stroke": (4, "mm"),
    "cylinder_pressure.bore": (2, "mm"),
    "cylinder_pressure.stroke": (4, "mm"),
    "hydrogen_engine.bore": (2, "mm"),
    "hydrogen_engine.stroke": (4, "mm"),
    "hydrogen_leak.d": (0.5, "mm"),
    "microturbine.impeller_diameter": (0.5, "mm"),
    "two_stroke_ports.bore": (2, "mm"),
    "two_stroke_ports.stroke": (4, "mm"),
    "expansion_chamber.inlet_diameter": (1, "mm"),
    "piston_design.bore": (2, "mm"),
    "piston_rings.bore": (2, "mm"),
    "connecting_rod.stroke": (4, "mm"),
    "connecting_rod.bore": (2, "mm"),
    "connecting_rod.rod": (8, "mm"),
    "crankshaft.bore": (2, "mm"),
    "crankshaft.stroke": (4, "mm"),
    "cylinder_head.bore": (2, "mm"),
    "flywheel_size.D": (5, "mm"),
    "crankcase_pump.bore": (2, "mm"),
    "crankcase_pump.stroke": (4, "mm"),
    "piston_pin.bore": (2, "mm"),
    "crank_torque.bore": (2, "mm"),
    "crank_torque.stroke": (4, "mm"),
    "valve_train.lift": (0.2, "mm"),
    "valve_train.valve_diameter": (0.6, "mm"),
    "sheet_bend.t": (0.1, "mm"),
    "sheet_bend.r": (2, "mm"),
    "sheet_blanking.t": (0.1, "mm"),
    "deep_drawing.t": (0.05, "mm"),
    "deep_drawing.d": (5, "mm"),
    "injection_molding.wall": (0.1, "mm"),
    "tool_deflection.d": (0.5, "mm"),
    "tool_deflection.overhang": (2, "mm"),
    "camera_view.sensor_width": (0.2, "mm"),
    "camera_view.focal_length": (3, "mm"),
    "pneumatic_cylinder.D": (2, "mm"),
    "water_hammer.t_wall": (0.5, "mm"),
    "water_hammer.D": (15, "mm"),
    "multirotor_hover.D": (30, "cm"),
    "multirotor_hover.battery_energy": (0, "Wh"),
    "flight_performance.battery_energy": (0, "kWh"),
    "drive_cycle.battery_energy": (0, "kWh"),
    "print_wall.nozzle": (0.005, "mm"),
    "print_wall.line_width": (0.005, "mm"),
    "print_wall.layer_height": (0.005, "mm"),
    "print_wall.thickness": (0.1, "mm"),
    "print_hole.d": (0.5, "mm"),
    "print_hole.clearance": (0.02, "mm"),
    "print_hole.hole_error": (0.005, "mm"),
    "print_hole.shaft_error": (0.005, "mm"),
    "print_hole.layer_height": (0.005, "mm"),
    "print_hole.scatter": (0.005, "mm"),
    "print_screw.engagement": (0.3, "mm"),
    "print_screw.hole_error": (0.005, "mm"),
    "print_screw.insert_diameter": (0.05, "mm"),
    "print_screw.insert_length": (0.1, "mm"),
    "print_thread.clearance": (0.005, "mm"),
    "print_thread.engagement": (0.3, "mm"),
    "print_thread.layer_height": (0.005, "mm"),
    "snap_arm.length": (0.3, "mm"),
    "snap_arm.thickness": (0.05, "mm"),
    "snap_arm.undercut": (0.05, "mm"),
    "snap_arm.width": (0.5, "mm"),
    "snap_ring.d": (1, "mm"),
    "snap_ring.wall": (0.05, "mm"),
    "snap_ring.undercut": (0.05, "mm"),
    "snap_ring.distance_from_end": (0.5, "mm"),
    "print_strength.b": (1, "mm"),
    "print_strength.h": (1, "mm"),
    "print_strength.d": (1, "mm"),
    "print_strength.wall": (0.1, "mm"),
    "print_strength.arm": (2, "mm"),
    "print_press_fit.d": (0.3, "mm"),
    "print_press_fit.D_o": (0.5, "mm"),
    "print_press_fit.L": (0.5, "mm"),
    "print_press_fit.interference": (0.005, "mm"),
    "print_press_fit.scatter": (0.005, "mm"),
    "print_size.size": (2, "mm"),
    "print_size.drawn": (2, "mm"),
    "print_size.measured": (2, "mm"),
    "print_overhang.bridge": (0.5, "mm"),
    "print_overhang.nozzle": (0.005, "mm"),
    "print_overhang.line_width": (0.005, "mm"),
    "print_overhang.layer_height": (0.005, "mm"),
    "living_hinge.thickness": (0.01, "mm"),
    "living_hinge.length": (0.3, "mm"),
    "living_hinge.width": (1, "mm"),
    "living_hinge.layer_height": (0.005, "mm"),
    "shaft_guide.d": (0.5, "mm"),
    "shaft_guide.span": (20, "mm"),
    "shaft_guide.bushing_spacing": (20, "mm"),
    "shaft_guide.C": (1e6, "N"),
    "kinematic_coupling.ball_d": (0.2, "mm"),
    "kinematic_coupling.radius": (2, "mm"),
    "kinematic_coupling.arm": (2, "mm"),
    "fan_duct.outlet_area": (1, "mm2"),
    "fan_duct.Q_max": (5, "m3/h"),
    "hotend_power.flow": (1e-4, "mm3/s"),
    "hotend_power.print_speed": (2, "mm/s"),
    "hotend_power.line_width": (0.02, "mm"),
    "hotend_power.layer_height": (0.02, "mm"),
    "hotend_power.filament_d": (0.05, "mm"),
    "hotend_power.melt_length": (0.5, "mm"),
    "heated_bed.width": (5, "mm"),
    "heated_bed.length": (5, "mm"),
    "laser_spot.wavelength": (1e-3, "nm"),
    "laser_spot.beam_d": (0.2, "mm"),
    "laser_spot.focal_length": (5, "mm"),
    "laser_spot.spot_d": (0.05, "mm"),
    "laser_spot.speed": (10, "mm/s"),
    "milled_part.tool_d": (0.2, "mm"),
    "milled_part.pocket_depth": (1, "mm"),
    "milled_part.corner_radius": (0.5, "mm"),
    "milled_part.wall_t": (0.2, "mm"),
    "milled_part.wall_h": (1, "mm"),
    "stepper_heat.length": (0.5, "mm"),
    "helical_coil.d": (1, "mm"),
    "helical_coil.D": (10, "mm"),
    "helical_coil.pitch": (5, "mm"),
    "engine_layout.bore": (2, "mm"),
    "engine_layout.stroke": (4, "mm"),
    "engine_layout.rod": (8, "mm"),
    "engine_layout.deck_height": (12, "mm"),
    "engine_oil.d": (1, "mm"),
    "engine_oil.clearance": (0.005, "mm"),
}


def _plausible(name: str, p: dict[str, Any]) -> None:
    for key in p:
        limit = _BARE.get(f"{name}.{key}")
        raw = from_text(p[key])
        if limit is None or isinstance(raw, bool) or not isinstance(raw, int | float):
            continue
        top, unit = limit
        if raw > top:
            why = (
                "needs its unit" if top == 0 else "without a unit is in SI units, and is too large"
            )
            raise _bad(
                f'params.{key} = {raw:g} {why}: write [{raw:g}, "{unit}"] or the right unit.',
                f'{{"{key}": [{raw:g}, "{unit}"]}}',
            )


def op(name: str, keys: Iterable[str]) -> Callable[[Op], Op]:
    """An operation where an overflow is explained, and a bare number that cannot be in SI units is refused."""

    def deco(fn: Op) -> Op:
        guarded = range_guard(fn)

        @wraps(fn)  # the schemas read the allowed values in the source of fn
        def checked(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
            _plausible(name, p)
            return guarded(p, ctx)

        return register(name, keys)(checked)

    return deco


@op("operating_point", ("curve_1", "curve_2", "x_min", "x_max"))
def _operating(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    from scipy.optimize import brentq

    f, a1, b1 = _curve(p, "curve_1")
    g, a2, b2 = _curve(p, "curve_2")
    lo = max(a1, a2) if p.get("x_min") is None else need(p, "x_min", None, positive=False)
    hi = min(b1, b2) if p.get("x_max") is None else need(p, "x_max", None, positive=False)
    if lo == -math.inf:
        lo = 0.0
    if hi == math.inf:
        raise _bad("Two formulas: give params.x_max, the end of the range to search.")
    if lo < max(a1, a2) or hi > min(b1, b2) or not lo < hi:
        raise _bad("The range must be inside the points of both curves, with x_min < x_max.")

    def d(t: float) -> float:
        return f(t) - g(t)

    grid = [lo + (hi - lo) * i / 2000 for i in range(2001)]
    val = [d(t) for t in grid]
    roots: list[float] = []
    for i, (t, v) in enumerate(zip(grid, val, strict=True)):
        if v == 0:
            roots.append(t)
        elif i and val[i - 1] * v < 0:
            roots.append(float(brentq(d, grid[i - 1], t, xtol=1e-14 * max(1.0, abs(t)))))  # type: ignore[arg-type]
    if not roots:
        side = "above" if val[0] > 0 else "below"
        raise _bad(
            f"The curves do not meet between {lo:g} and {hi:g}: curve_1 stays {side} curve_2."
        )
    pts = [[t, g(t)] for t in roots]
    ctx.formula = "x where curve_1(x) = curve_2(x); points joined by straight lines"
    ctx.formatted = (
        "Curves meet at " + "; ".join(f"x = {fmt_sig(a)}, y = {fmt_sig(b)}" for a, b in pts) + "."
    )
    if len(pts) > 1:
        ctx.warn("More than one meeting point: the stable one depends on the machines.")
    return {"x": pts[0][0], "y": pts[0][1], "points": pts}


@op("duty_cycle", ("segments", "exponent", "capacity", "usable_fraction", "life_target"))
def _duty(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("segments")
    if (
        not isinstance(raw, list)
        or not raw
        or not all(isinstance(s, list) and len(s) == 2 for s in raw)
    ):
        raise _bad(
            "params.segments: [[value, time], ...], as a current in A and a time in s.",
            '{"segments": [[0.08, 2], [0.00001, 598]], "capacity": 2.6}',
        )
    seg = [(_opt({"v": a}, "v", None, 0.0), _opt({"t": b}, "t", None, 0.0)) for a, b in raw]
    total = math.fsum(t for _, t in seg)
    if total <= 0:
        raise _bad("params.segments: the times add up to 0.")
    expo = 3.0 if p.get("exponent") is None else need(p, "exponent", None)
    mean = math.fsum(v * t for v, t in seg) / total
    top = max(v for v, _ in seg)

    def order(q: float) -> float:
        return (
            top * (math.fsum((v / top) ** q * t for v, t in seg) / total) ** (1 / q) if top else 0.0
        )

    out: dict[str, Any] = {
        "mean": mean,
        "rms": order(2.0),
        "equivalent": order(expo),
        "exponent": expo,
        "peak": top,
        "period": total,
        "total": mean * total,
    }
    text = (
        f"Mean {fmt_sig(mean)}, rms {fmt_sig(out['rms'])}, equivalent (p = {fmt_sig(expo, 4)}) "
        f"{fmt_sig(out['equivalent'])}, peak {fmt_sig(top)}"
    )
    cap = qty(p, "capacity", None, need=False)
    if cap is not None:
        frac = 1.0 if p.get("usable_fraction") is None else need(p, "usable_fraction", None)
        if frac > 1:
            raise _bad("params.usable_fraction is at most 1.")
        if mean == 0:
            raise _bad("With a mean of 0 the capacity never ends.")
        out |= {"runtime_hours": cap * frac / mean, "runtime_days": cap * frac / mean / 24}
        text += f"; the capacity lasts {fmt_sig(out['runtime_hours'])} h"
    if p.get("life_target") is not None:
        out["capacity_needed"] = need(p, "life_target", None) * mean
        text += f"; capacity needed {fmt_sig(out['capacity_needed'])}"
    ctx.formula = (
        "mean of order p = (sum(x^p t) / sum(t))^(1/p): p = 1 consumption, 2 heating (rms), 3 ball "
        "bearings, 10/3 roller bearings; hours = capacity / mean (capacity in Ah with A, in Wh with W)"
    )
    ctx.formatted = text + "."
    return out


@op(
    "load_combinations",
    ("permanent", "variable", "gamma_g", "gamma_g_favourable", "gamma_q", "accidental"),
)
def _combine(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    g = need(p, "permanent", None, positive=False)
    raw = p.get("variable", [])
    example = '{"permanent": 12, "variable": [{"value": 8, "psi0": 0.7, "psi1": 0.5, "psi2": 0.3}]}'
    if (
        not isinstance(raw, list)
        or len(raw) > 10
        or not all(
            isinstance(q, dict)
            and "value" in q
            and not set(q) - {"value", "psi0", "psi1", "psi2", "name"}
            for q in raw
        )
    ):
        raise _bad("params.variable: a list of actions with value, psi0, psi1, psi2.", example)
    acts = []
    for q in raw:
        psi = [need(q, k, None, positive=False) for k in ("psi0", "psi1", "psi2")]
        if not all(0 <= x <= 1 for x in psi):
            raise _bad("psi0, psi1 and psi2 are between 0 and 1.", example)
        acts.append((need(q, "value", None, positive=False), *psi))
    gg = 1.35 if p.get("gamma_g") is None else need(p, "gamma_g", None)
    gf = 1.0 if p.get("gamma_g_favourable") is None else need(p, "gamma_g_favourable", None)
    gq = 1.5 if p.get("gamma_q") is None else need(p, "gamma_q", None)

    def lead(first: Any, other: Any) -> list[float]:
        """The sum with each variable action as the leading one."""
        if not acts:
            return [0.0]
        return [
            math.fsum([first(a), *(other(b) for j, b in enumerate(acts) if j != i)])
            for i, a in enumerate(acts)
        ]

    def hi(a: float) -> float:
        return max(a, 0.0)

    def lo(a: float) -> float:
        return min(a, 0.0)

    up = max(lead(lambda a: hi(a[0]), lambda b: b[1] * hi(b[0])))
    down = min(lead(lambda a: lo(a[0]), lambda b: b[1] * lo(b[0])))
    out: dict[str, Any] = {
        "ultimate_max": max(gg * g, gf * g) + gq * up,
        "ultimate_min": min(gg * g, gf * g) + gq * down,
        "characteristic": g + max(lead(lambda a: a[0], lambda b: b[1] * b[0]), key=abs),
        "frequent": g + max(lead(lambda a: a[2] * a[0], lambda b: b[3] * b[0]), key=abs),
        "quasi_permanent": g + math.fsum(a[3] * a[0] for a in acts),
    }
    if p.get("accidental") is not None:
        out["accidental"] = out["quasi_permanent"] + need(p, "accidental", None, positive=False)
    ctx.formula = (
        "ultimate: gamma_G G + gamma_Q (Q1 + sum(psi0 Qi)), each action leading in turn; characteristic "
        "G + Q1 + sum(psi0 Qi); frequent G + psi1 Q1 + sum(psi2 Qi); quasi-permanent G + sum(psi2 Qi) "
        "(EN 1990)"
    )
    ctx.formatted = (
        f"Ultimate {fmt_sig(out['ultimate_max'])} (smallest {fmt_sig(out['ultimate_min'])}), "
        f"characteristic {fmt_sig(out['characteristic'])}, frequent {fmt_sig(out['frequent'])}, "
        f"quasi-permanent {fmt_sig(out['quasi_permanent'])}."
    )
    ctx.warn(
        f"Factors used: gamma_G {gg:g} ({gf:g} when favourable), gamma_Q {gq:g}. Take gamma and psi from "
        "the standard in force."
    )
    return out


@op(
    "part_cost",
    (
        "cycle_time",
        "setup_time",
        "lot",
        "machine_rate",
        "operator_rate",
        "operator_share",
        "material_mass",
        "material_price",
        "scrap_rate",
        "tool_cost",
        "extra_cost",
        "margin",
    ),
)
def _cost(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    cycle, setup = need(p, "cycle_time", "time"), _opt(p, "setup_time", "time", 0.0)
    lot = _count(p, "lot", 1)
    rate = need(p, "machine_rate", None) + _opt(p, "operator_rate", None, 0.0) * _opt(
        p, "operator_share", None, 1.0
    )
    scrap = _opt(p, "scrap_rate", None, 0.0)
    if scrap >= 1:
        raise _bad("params.scrap_rate is a share below 1 (0.03 for 3 %).")
    material = _opt(p, "material_mass", "mass", 0.0) * _opt(p, "material_price", None, 0.0)
    work, prep = cycle / 3600 * rate, setup / 3600 * rate / lot
    good = (
        (material + work + _opt(p, "tool_cost", None, 0.0)) / (1 - scrap)
        + prep
        + _opt(p, "extra_cost", None, 0.0)
    )
    margin = _opt(p, "margin", None, 0.0)
    if margin >= 1:
        raise _bad("params.margin is a share of the price, below 1.")
    out = {
        "material": material,
        "machining": work,
        "setup": prep,
        "scrap": (material + work + _opt(p, "tool_cost", None, 0.0)) * scrap / (1 - scrap),
        "unit_cost": good,
        "price": good / (1 - margin),
        "lot_cost": good * lot,
        "lot_hours": (setup + cycle * lot / (1 - scrap)) / 3600,
    }
    ctx.units = {"lot_hours": "h"}
    ctx.formula = (
        "unit cost = (material + cycle time x hourly rate + tools) / (1 - scrap) + setup / lot + extra; "
        "price = cost / (1 - margin)"
    )
    ctx.formatted = (
        f"Unit cost {fmt_sig(good, 6)}, price {fmt_sig(out['price'], 6)}, lot of {lot}: "
        f"{fmt_sig(out['lot_cost'], 6)} in {fmt_sig(out['lot_hours'], 4)} h."
    )
    return out


@op(
    "thermal_rise",
    ("power", "resistance", "capacity", "time", "ambient", "on_time", "off_time", "limit"),
)
def _rise(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    P, r = need(p, "power", "power"), need(p, "resistance", "thermal_resistance")
    c = need(p, "capacity", None)  # J/K
    ta, tau = celsius(p, "ambient", 25.0), r * c
    steady = P * r
    out: dict[str, Any] = {
        "time_constant": tau,
        "steady_rise": steady,
        "steady_temperature": ta + steady,
    }
    parts = [f"time constant {fmt_sig(tau)} s", f"steady temperature {fmt_sig(ta + steady)} C"]
    if p.get("time") is not None:
        t = need(p, "time", "time")
        out |= {"rise": steady * -math.expm1(-t / tau)}
        out["temperature"] = ta + out["rise"]
        parts.append(f"{fmt_sig(out['temperature'])} C after {fmt_sig(t)} s")
    if (p.get("on_time") is None) != (p.get("off_time") is None):
        raise _bad("An intermittent duty needs both on_time and off_time.")
    if p.get("on_time") is not None:
        on, off = need(p, "on_time", "time"), need(p, "off_time", "time")
        out["peak_temperature"] = ta + steady * math.expm1(-on / tau) / math.expm1(
            -(on + off) / tau
        )
        out["valley_temperature"] = ta + (out["peak_temperature"] - ta) * math.exp(-off / tau)
        parts.append(
            f"intermittent duty between {fmt_sig(out['valley_temperature'])} and {fmt_sig(out['peak_temperature'])} C"
        )
    if p.get("limit") is not None:
        top = celsius(p, "limit") - ta
        if top <= 0:
            raise _bad("params.limit must be above the ambient temperature.")
        reach = None if steady <= top else -tau * math.log1p(-top / steady)
        out["time_to_limit"] = reach
        out["continuous_power"] = top / r
        parts.append(
            "the limit is never reached" if reach is None else f"limit after {fmt_sig(reach)} s"
        )
    ctx.units = {
        "time_constant": "s",
        "rise": "K",
        "steady_rise": "K",
        "steady_temperature": "C",
        "temperature": "C",
        "peak_temperature": "C",
        "valley_temperature": "C",
        "time_to_limit": "s",
        "continuous_power": "W",
    }
    ctx.formula = (
        "dT(t) = P R (1 - exp(-t / (R C))); intermittent, in regime: dT_max = P R (1 - exp(-t_on / "
        "tau)) / (1 - exp(-(t_on + t_off) / tau))"
    )
    ctx.formatted = sentence(parts)
    ctx.warn("One body at one temperature: a winding or a chip inside is hotter than this.")
    return out


@op("stiffness_chain", ("stiffnesses", "springs_parallel", "force", "mass"))
def _stiffness(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    def read(key: str) -> dict[str, float]:
        raw = p.get(key) or {}
        if not isinstance(raw, dict) or len(raw) > 50:
            raise _bad(
                f'params.{key}: a name and a stiffness, as {{"screw": [80, "N/um"], "frame": 5e7}} in N/m.'
            )
        return {str(k): need({k: v}, k, "stiffness") for k, v in raw.items()}

    parts, side = read("stiffnesses"), read("springs_parallel")
    if not parts and not side:
        raise _bad("Give params.stiffnesses (in series) or springs_parallel.")
    if side:
        parts["parallel"] = math.fsum(side.values())
    k = 1 / math.fsum(1 / v for v in parts.values())
    out: dict[str, Any] = {
        "stiffness": k,
        "shares": {n: k / v for n, v in parts.items()},
        "weakest": min(parts, key=lambda n: parts[n]),
    }
    ctx.units = {"stiffness": "N/m", "deflection": "m", "frequency": "Hz"}
    text = (
        f"Stiffness {fmt_sig(k / 1e6)} N/um; the weakest part is {out['weakest']}, "
        f"{fmt_sig(100 * out['shares'][out['weakest']], 3)} % of the deflection"
    )
    if p.get("force") is not None:
        out["deflection"] = need(p, "force", "force") / k
        text += f"; deflection {fmt_sig(out['deflection'] * 1e6)} um"
    if p.get("mass") is not None:
        out["frequency"] = math.sqrt(k / need(p, "mass", "mass")) / (2 * math.pi)
        text += f"; natural frequency {fmt_sig(out['frequency'])} Hz"
    ctx.formula = (
        "in series 1/k = sum(1/k_i), in parallel k = sum(k_i); share of the deflection k / k_i; f = "
        "sqrt(k / m) / (2 pi)"
    )
    ctx.formatted = text + "."
    return out


@op(
    "motor_selection",
    (
        "segments",
        "load_inertia",
        "motor_inertia",
        "ratio",
        "efficiency",
        "rated_torque",
        "peak_torque",
        "max_speed",
    ),
)
def _motor(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("segments")
    example = (
        '{"segments": [{"time": 0.2, "speed_start": 0, "speed_end": 30, "torque": 2}], "load_inertia": '
        '0.02, "motor_inertia": 0.0003, "ratio": 5}'
    )
    keys = {"time", "speed_start", "speed_end", "torque"}
    if (
        not isinstance(raw, list)
        or not raw
        or not all(isinstance(s, dict) and "time" in s and not set(s) - keys for s in raw)
    ):
        raise _bad(
            "params.segments: time (s), speed_start and speed_end (rad/s) and torque (N m) at the load.",
            example,
        )
    jl, jm = (
        _opt(p, "load_inertia", "mass_moment", 0.0),
        _opt(p, "motor_inertia", "mass_moment", 0.0),
    )
    i = 1.0 if p.get("ratio") is None else need(p, "ratio", None)
    eta = 1.0 if p.get("efficiency") is None else need(p, "efficiency", None)
    if eta > 1:
        raise _bad("params.efficiency is at most 1.")
    rows, power, speeds = [], [0.0], [0.0]
    for s in raw:
        t = need(s, "time", "time")
        a, b = (
            qty(s, k, "angular_velocity", need=False, positive=False) or 0.0
            for k in ("speed_start", "speed_end")
        )
        acc = (b - a) / t
        load = jl * acc + (qty(s, "torque", "torque", need=False, positive=False) or 0.0)
        drives = load * (a + b) >= 0
        tm = load / i * (1 / eta if drives else eta) + jm * acc * i
        rows.append((t, tm))
        power += [abs(tm * a * i), abs(tm * b * i)]
        speeds += [abs(a) * i, abs(b) * i]
    total = math.fsum(t for t, _ in rows)
    rms = math.sqrt(math.fsum(t * m * m for t, m in rows) / total)
    peak = max(abs(m) for _, m in rows)
    out: dict[str, Any] = {
        "rms_torque": rms,
        "peak_torque": peak,
        "peak_power": max(power),
        "motor_speed": max(speeds),
        "torques": [m for _, m in rows],
        "cycle_time": total,
    }
    if jm:
        out["inertia_ratio"] = jl / i**2 / jm
        out["ratio_for_acceleration"] = math.sqrt(jl / jm) if jl else None
    checks = {
        "rated_torque": ("torque", rms),
        "peak_torque": ("torque", peak),
        "max_speed": ("angular_velocity", max(speeds)),
    }
    fits = {k: need(p, k, kind) >= v for k, (kind, v) in checks.items() if p.get(k) is not None}
    if fits:
        out |= {"checks": fits, "suitable": all(fits.values())}
    ctx.units = {
        "rms_torque": "N*m",
        "peak_torque": "N*m",
        "peak_power": "W",
        "motor_speed": "rad/s",
        "cycle_time": "s",
    }
    ctx.formula = (
        "motor torque = (J_load a + T) / (i eta) + J_motor a i; rms = sqrt(sum(T^2 t) / sum(t)) against "
        "the rated torque, the peak against the peak torque"
    )
    ctx.formatted = (
        f"Motor torque: rms {fmt_sig(rms)} N m, peak {fmt_sig(peak)} N m; speed "
        f"{fmt_sig(max(speeds) * 30 / math.pi)} rpm, peak power {fmt_sig(max(power))} W."
    ) + (
        ""
        if not fits
        else " Suitable."
        if all(fits.values())
        else f" NOT suitable: {', '.join(k for k, v in fits.items() if not v)}."
    )
    return out


@op("cost_estimate", ("items", "contingency", "overhead", "vat"))
def _estimate(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("items")
    example = (
        '{"items": [["plaster", 120, 18.5], ["windows", 6, 650]], "contingency": 0.1, "vat": 0.1}'
    )
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 500
        or not all(isinstance(r, list) and len(r) == 3 for r in raw)
    ):
        raise _bad("params.items: [[description, quantity, unit price], ...].", example)
    rows = [
        [
            str(n),
            _opt({"quantity": q}, "quantity", None, 0.0) * _opt({"price": c}, "price", None, 0.0),
        ]
        for n, q, c in raw
    ]
    net = math.fsum(r[1] for r in rows)
    extra, over = net * _opt(p, "contingency", None, 0.0), net * _opt(p, "overhead", None, 0.0)
    before = net + extra + over
    tax = before * _opt(p, "vat", None, 0.0)
    top = max(rows, key=lambda r: r[1])
    ctx.formula = (
        "sum(quantity x price); contingency and overhead as shares of it; VAT on the total"
    )
    ctx.formatted = (
        f"Works {net:,.2f}, contingency {extra:,.2f}, overhead {over:,.2f}, VAT {tax:,.2f}: total "
        f"{before + tax:,.2f}. Largest item: {top[0]}."
    )
    return {
        "rows": rows,
        "works": net,
        "contingency": extra,
        "overhead": over,
        "taxable": before,
        "vat": tax,
        "total": before + tax,
        "largest": top[0],
    }


def sentence(parts: list[str]) -> str:
    """The parts joined by semicolons, with a capital letter (and without touching the units)."""
    text = "; ".join(parts) + "."
    return text[0].upper() + text[1:]


def table(
    p: dict[str, Any], key: str, kinds: tuple[str | None, ...], example: str, limit: int = 500
) -> list[list[float]]:
    """A list of rows of numbers >= 0 or [value, "unit"], one kind for each column."""
    raw = p.get(key)
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= limit
        or not all(isinstance(r, list) and len(r) == len(kinds) for r in raw)
    ):
        raise _bad(f"params.{key}: a list of rows of {len(kinds)} values.", example)
    return [
        [need({key: v}, key, k, positive=False) for v, k in zip(r, kinds, strict=True)] for r in raw
    ]


def share(p: dict[str, Any], key: str, default: float | None = None) -> float:
    """A share or an efficiency above 0 and at most 1."""
    if p.get(key) is None and default is not None:
        return default
    v = need(p, key, None)
    if v > 1:
        raise _bad(f"params.{key} is a share: above 0 and at most 1 (0.85 for 85 %).")
    return v


def number(p: dict[str, Any], key: str, kind: str | None, default: float) -> float:
    """A positive input with a default."""
    return default if p.get(key) is None else need(p, key, kind)
