"""eng_calc: plate heat exchangers, petrol injectors, load sensing, hydrostatic drives, drilled blocks (D185).

Formulas: chevron plates with the correlations of Kumar (table in Kakac and Liu, Heat Exchangers); orifice for the injectors; pump
pressure of a load-sensing system; volumes and efficiencies of a closed hydraulic loop; distance between two segments for the
walls of a drilled block, thick cylinder of Lame for its pressure.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import celsius, fmt_sig, need
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_workshop import _list  # pyright: ignore[reportPrivateUsage]

# chevron angle (degrees; 30 mixes most, 60 least): heat [(Re up to, C, n)], friction [(Re up to, K, m)]
_CHEVRON: dict[
    int, tuple[tuple[tuple[float, float, float], ...], tuple[tuple[float, float, float], ...]]
] = {
    30: (
        ((10, 0.718, 0.349), (math.inf, 0.348, 0.663)),
        ((10, 50.0, 1.0), (100, 19.40, 0.589), (math.inf, 2.990, 0.183)),
    ),
    45: (
        ((10, 0.718, 0.349), (100, 0.400, 0.598), (math.inf, 0.300, 0.663)),
        ((15, 47.0, 1.0), (300, 18.29, 0.652), (math.inf, 1.441, 0.206)),
    ),
    50: (
        ((20, 0.630, 0.333), (300, 0.291, 0.591), (math.inf, 0.130, 0.732)),
        ((20, 34.0, 1.0), (300, 11.25, 0.631), (math.inf, 0.772, 0.161)),
    ),
    60: (
        ((20, 0.562, 0.326), (400, 0.306, 0.529), (math.inf, 0.108, 0.703)),
        ((40, 24.0, 1.0), (400, 3.24, 0.457), (math.inf, 0.760, 0.215)),
    ),
    65: (
        ((20, 0.562, 0.326), (500, 0.331, 0.503), (math.inf, 0.087, 0.718)),
        ((50, 24.0, 1.0), (500, 2.80, 0.451), (math.inf, 0.639, 0.213)),
    ),
}


def _water(t: float) -> tuple[float, float, float, float]:
    """Density, viscosity, conductivity and specific heat of water at t in C (0 to 100)."""
    rho = 1000 * (1 - (t + 288.9414) / (508929.2 * (t + 68.12963)) * (t - 3.9863) ** 2)
    mu = 2.414e-5 * 10 ** (247.8 / (t + 133.15))
    k = 0.5562 + 1.99e-3 * t - 8.0e-6 * t * t
    return rho, mu, k, 4180.0


@op(
    "plate_exchanger",
    (
        "power",
        "T_hot_in",
        "T_hot_out",
        "T_cold_in",
        "T_cold_out",
        "plates",
        "plate_width",
        "plate_height",
        "gap",
        "chevron",
        "enlargement",
        "thickness",
        "k_plate",
        "fouling",
        "port_d",
        "margin",
        "drop_max",
    ),
)
def _plates(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q = need(p, "power", "power")
    a, b, c, d = (celsius(p, x) for x in ("T_hot_in", "T_hot_out", "T_cold_in", "T_cold_out"))
    if not (a > b and d > c and a > d and b > c):
        raise _bad(
            "Counterflow: T_hot_in above T_hot_out and T_cold_out, T_hot_out above T_cold_in."
        )
    if min(b, c) < 0 or max(a, d) > 100:
        raise _bad("Water between 0 and 100 C.")
    x, y = a - d, b - c
    mean = x if abs(x - y) < 1e-9 * x else (x - y) / math.log(x / y)
    wide, tall = number(p, "plate_width", "length", 0.11), number(p, "plate_height", "length", 0.47)
    gap, phi = number(p, "gap", "length", 2.4e-3), number(p, "enlargement", None, 1.17)
    angle = _count(p, "chevron", 60)
    if angle not in _CHEVRON:
        raise _bad("params.chevron, the angle of the ribs, is 30, 45, 50, 60 or 65.")
    heat, rub = _CHEVRON[angle]
    dh, face = 2 * gap / phi, wide * tall * phi
    wall = number(p, "thickness", "length", 0.4e-3) / number(
        p, "k_plate", "thermal_conductivity", 15.0
    )
    dirt = _opt(p, "fouling", None, 2e-5)
    port = number(p, "port_d", "length", 0.4 * wide)

    def side(t1: float, t2: float, channels: float) -> tuple[float, float, float, float]:
        rho, mu, k, cp = _water((t1 + t2) / 2)
        m = q / (cp * abs(t1 - t2))
        g = m / (channels * gap * wide)
        re = g * dh / mu
        _, ch, n = next(r for r in heat if re <= r[0])
        _, kp, z = next(r for r in rub if re <= r[0])
        h = ch * re**n * (mu * cp / k) ** (1 / 3) * k / dh
        drop = 4 * (kp / re**z) * tall / dh * g * g / (2 * rho)
        drop += 1.4 * (m / (math.pi / 4 * port * port)) ** 2 / (2 * rho)
        return h, drop, re, m

    def rate(n: int) -> tuple[float, tuple[float, ...], tuple[float, ...], float]:
        hot, cold = side(a, b, (n - 1) / 2), side(c, d, (n - 1) / 2)
        u = 1 / (1 / hot[0] + 1 / cold[0] + wall + dirt)
        return u, hot, cold, u * (n - 2) * face * mean / q

    spare = 1 + _opt(p, "margin", None, 0.1)
    limit = number(p, "drop_max", "pressure", 30e3)
    if p.get("plates") is not None:
        n = _count(p, "plates", lo=3)
    else:
        n = next(
            (
                i
                for i in range(4, 1001)
                if rate(i)[3] >= spare and max(rate(i)[1][1], rate(i)[2][1]) <= limit
            ),
            0,
        )
        if not n:
            raise _bad(
                "More than 1000 plates: a larger plate, or a larger difference of temperature."
            )
    u, hot, cold, share_of = rate(n)
    out: dict[str, Any] = {
        "plates": n,
        "area": (n - 2) * face,
        "U": u,
        "mean_difference": mean,
        "h_hot": hot[0],
        "h_cold": cold[0],
        "drop_hot": hot[1],
        "drop_cold": cold[1],
        "Re_hot": hot[2],
        "Re_cold": cold[2],
        "flow_hot": hot[3],
        "flow_cold": cold[3],
        "power_available": share_of * q,
        "ok": share_of >= 1 and max(hot[1], cold[1]) <= limit * (1 + 1e-9),
    }
    _set(
        ctx,
        out,
        {
            "area": "m2",
            "U h_hot h_cold": "W/(m2*K)",
            "mean_difference": "K",
            "drop_hot drop_cold": "Pa",
            "flow_hot flow_cold": "kg/s",
            "power_available": "W",
        },
    )
    ctx.formula = (
        "Nu = C Re^n Pr^(1/3), f = K/Re^m (Kumar), D = 2 gap/enlargement; 1/U = 1/h1 + 1/h2 + t/k + dirt; A "
        "= Q/(U dT_log)"
    )
    ctx.formatted = (
        f"{n} plates, {fmt_sig(out['area'], 3)} m2, U = {fmt_sig(u, 4)} W/(m2 K); losses {fmt_sig(hot[1] / 1e3, 3)} "
        f"and {fmt_sig(cold[1] / 1e3, 3)} kPa; it "
        f"gives {fmt_sig(share_of * q / 1e3, 4)} kW."
    )
    ctx.warn(
        "Water on both sides, one pass, usual plates: correlations within 10 to 20 %. The program of the maker "
        "rules. Filters before a plate exchanger."
    )
    return out


@op(
    "fuel_injector",
    (
        "power",
        "bsfc",
        "injectors",
        "duty",
        "n",
        "strokes",
        "rho",
        "dp",
        "dp_rated",
        "flow_rated",
        "dead_time",
        "return_share",
        "discharge",
    ),
)
def _injector(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pw, count = need(p, "power", "power"), _count(p, "injectors", 1)
    rho, duty = number(p, "rho", "density", 745.0), share(p, "duty", 0.8)
    fuel = pw * number(p, "bsfc", None, 290.0) / 3.6e9
    each = fuel / count
    size = each / duty / rho  # m3/s when open
    dp, rated = number(p, "dp", "pressure", 3e5), number(p, "dp_rated", "pressure", 3e5)
    out: dict[str, Any] = {"fuel_flow": fuel, "injector_flow": size * math.sqrt(rated / dp)}
    out["hole_d"] = math.sqrt(
        4 * size / (math.pi * share(p, "discharge", 0.7) * math.sqrt(2 * dp / rho))
    )
    out["pump_flow"] = fuel / rho * (1 + _opt(p, "return_share", None, 0.3))
    text = [
        f"injector of at least {fmt_sig(out['injector_flow'] * 6e7, 4)} cm3/min at {fmt_sig(rated / 1e5, 3)} bar",
        f"pump of {fmt_sig(out['pump_flow'] * 3.6e6, 4)} L/h",
    ]
    if p.get("n") is not None:
        turns = need(p, "n", "angular_velocity") / (2 * math.pi)
        period = _count(p, "strokes", 4) / 2 / turns
        flow = (
            size
            if p.get("flow_rated") is None
            else need(p, "flow_rated", "flow_rate") * math.sqrt(dp / rated)
        )
        shot = each * period
        open_time = shot / rho / flow + _opt(p, "dead_time", "time", 0.8e-3)
        out |= {
            "shot": shot,
            "pulse": open_time,
            "duty_used": open_time / period,
            "ok": open_time <= 0.9 * period,
        }
        text.append(
            f"{fmt_sig(shot * 1e6, 3)} mg a shot, open for {fmt_sig(open_time * 1e3, 3)} ms "
            f"({fmt_sig(100 * open_time / period, 3)} % of the time)"
        )
        if not out["ok"]:
            ctx.warn(
                "The injector stays open almost always: a larger one, more pressure, or two for each cylinder."
            )
    _set(
        ctx,
        out,
        {
            "fuel_flow": "kg/s",
            "injector_flow pump_flow": "m3/s",
            "hole_d": "m",
            "shot": "kg",
            "pulse": "s",
        },
    )
    ctx.formula = (
        "fuel = P bsfc; injector = fuel/(number duty rho) sqrt(dp_rated/dp); pulse = shot/(rho flow) + dead "
        "time; Q = Cd A sqrt(2 dp/rho)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "dp is the difference between rail and intake pipe: with a turbocharger the boost counts. bsfc in g/kWh, "
        "for a rich mixture at full power 280 to 330."
    )
    return out


# ------------------------------------------------------------------ hydraulic systems


@op("load_sensing", ("users", "margin", "p_max", "efficiency", "Q_pump", "hours", "price_energy"))
def _sensing(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = '{"users": [{"name": "boom", "Q": [40, "L/min"], "p": [180, "bar"]}, {"Q": [25, "L/min"], "p": [60, "bar"]}]}'
    rows = _list(p, "users", {"name", "Q", "p"}, example)
    ls = number(p, "margin", "pressure", 20e5)
    eff = share(p, "efficiency", 0.87)
    flows = [need(r, "Q", "flow_rate") for r in rows]
    loads = [need(r, "p", "pressure") for r in rows]
    relief = number(p, "p_max", "pressure", 1.15 * (max(loads) + ls))
    if max(loads) + ls > relief:
        raise _bad("params.p_max, the relief valve, is above the largest load plus the margin.")
    total, work = math.fsum(flows), math.fsum(q * x for q, x in zip(flows, loads, strict=True))
    pump = max(loads) + ls
    fixed_q = number(p, "Q_pump", "flow_rate", total)
    if fixed_q < total * (1 - 1e-9):
        raise _bad("params.Q_pump is less than the sum of the users.")
    parts = [
        {"name": str(r.get("name", i)), "loss": q * (pump - x)}
        for i, (r, q, x) in enumerate(zip(rows, flows, loads, strict=True), 1)
    ]
    out: dict[str, Any] = {
        "pump_pressure": pump,
        "flow": total,
        "useful_power": work,
        "shaft_power": total * pump / eff,
        "heat": total * pump / eff - work,
        "losses": parts,
        "system_efficiency": work * eff / (total * pump),
        "fixed_pump_power": fixed_q * relief / eff,
        "fixed_pump_heat": fixed_q * relief / eff - work,
    }
    out["power_saved"] = out["fixed_pump_power"] - out["shaft_power"]
    text = [
        f"pump at {fmt_sig(pump / 1e5, 4)} bar with {fmt_sig(total * 6e4, 4)} L/min: "
        f"{fmt_sig(out['shaft_power'] / 1e3, 4)} kW, {fmt_sig(out['heat'] / 1e3, 3)} kW of heat",
        f"a fixed pump on its relief valve takes {fmt_sig(out['fixed_pump_power'] / 1e3, 4)} kW",
    ]
    if p.get("hours") is not None:
        out["saving_a_year"] = (
            out["power_saved"] / 1000 * need(p, "hours", None) * _opt(p, "price_energy", None, 0.0)
        )
    if len(loads) > 1 and max(loads) > 2 * min(loads):
        ctx.warn(
            "Users with very different pressures work together: the lighter one wastes the difference. Two "
            "pumps, or work them in turn."
        )
    _set(
        ctx,
        out,
        {
            "pump_pressure": "Pa",
            "flow": "m3/s",
            "useful_power shaft_power heat fixed_pump_power fixed_pump_heat power_saved": "W",
            "losses": "W",
        },
    )
    ctx.formula = "p_pump = max(p_i) + margin; P = p_pump sum(Q)/eff; heat = P - sum(Q_i p_i); fixed pump: P = p_relief Q/eff"
    ctx.formatted = sentence(text)
    ctx.warn(
        "Every user needs its pressure compensator. Pressures at the valve: add the losses of the hoses."
    )
    return out


@op(
    "hydrostatic_drive",
    (
        "V_pump",
        "V_motor",
        "n_pump",
        "p",
        "p_charge",
        "ev_pump",
        "ev_motor",
        "em_pump",
        "em_motor",
        "gear",
        "wheel_r",
        "swash",
        "flushing",
        "torque_needed",
    ),
)
def _hydrostat(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    vp, vm = need(p, "V_pump", "volume"), need(p, "V_motor", "volume")
    if max(vp, vm) > 0.01:
        raise _bad('V_pump and V_motor are volumes of a turn: write [45, "cm3"].')
    turns = need(p, "n_pump", "angular_velocity") / (2 * math.pi)
    evp, evm = share(p, "ev_pump", 0.95), share(p, "ev_motor", 0.95)
    emp, emm = share(p, "em_pump", 0.93), share(p, "em_motor", 0.93)
    high, low = need(p, "p", "pressure"), number(p, "p_charge", "pressure", 20e5)
    if low >= high:
        raise _bad("params.p, the high side of the loop, is above p_charge.")
    dp = high - low
    ideal = vp * share(p, "swash", 1.0) * turns
    q = ideal * evp
    speed = q * evm / vm
    torque = dp * vm / (2 * math.pi) * emm
    drive = dp * ideal / (2 * math.pi) / turns / emp if turns else 0.0
    leak = ideal * (1 - evp) + q * (1 - evm)
    flush = _opt(p, "flushing", "flow_rate", 0.1 * vp * turns)
    charge = leak + flush
    power_in = drive * 2 * math.pi * turns + charge * low / 0.85
    power_out = torque * 2 * math.pi * speed
    i = number(p, "gear", None, 1.0)
    out: dict[str, Any] = {
        "motor_rpm": speed * 60,
        "motor_torque": torque,
        "output_rpm": speed * 60 / i,
        "output_torque": torque * i,
        "loop_flow": q,
        "charge_flow": charge,
        "charge_pump_volume": charge / turns / 0.95,
        "power_in": power_in,
        "power_out": power_out,
        "efficiency": power_out / power_in,
        "heat": power_in - power_out,
    }
    text = [
        f"motor at {fmt_sig(speed * 60, 4)} rpm with {fmt_sig(torque, 4)} N m, {fmt_sig(power_out / 1e3, 4)} kW out "
        f"of {fmt_sig(power_in / 1e3, 4)}",
        f"charge pump of {fmt_sig(charge * 6e4, 3)} L/min, {fmt_sig(out['heat'] / 1e3, 3)} kW of heat",
    ]
    if p.get("wheel_r") is not None:
        r = need(p, "wheel_r", "length")
        out |= {"vehicle_speed": 2 * math.pi * r * speed / i, "pull": torque * i / r}
        text.append(
            f"{fmt_sig(out['vehicle_speed'] * 3.6, 3)} km/h with {fmt_sig(out['pull'], 4)} N of pull"
        )
    if p.get("torque_needed") is not None:
        out["pressure_needed"] = low + need(p, "torque_needed", "torque") / i * 2 * math.pi / (
            vm * emm
        )
        out["ok"] = out["pressure_needed"] <= high
    _set(
        ctx,
        out,
        {
            "motor_rpm output_rpm": "rpm",
            "motor_torque output_torque": "N*m",
            "loop_flow charge_flow": "m3/s",
            "charge_pump_volume": "m3",
            "power_in power_out heat": "W",
            "vehicle_speed": "m/s",
            "pull": "N",
            "pressure_needed": "Pa",
        },
    )
    ctx.formula = (
        "Q = V_p n eta_v; n_m = Q eta_v/V_m; T = dp V_m eta_m/(2 pi); charge = leaks + flushing (10 % of "
        "the pump); heat = power in - power out"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Closed loop: filter and cool the charge and flushing oil. Efficiencies fall at low speed and small "
        "swash. Relief valves on both sides of the loop."
    )
    return out


def _apart(a: np.ndarray, b: np.ndarray, c: np.ndarray, d: np.ndarray) -> float:
    """Least distance between the segments ab and cd."""
    u, v, w = b - a, d - c, a - c
    uu, uv, vv, uw, vw = float(u @ u), float(u @ v), float(v @ v), float(u @ w), float(v @ w)
    det = uu * vv - uv * uv
    s = min(1.0, max(0.0, (uv * vw - vv * uw) / det)) if det > 1e-14 * uu * vv else 0.0
    t = (uv * s + vw) / vv
    if t < 0 or t > 1:
        t = min(1.0, max(0.0, t))
        s = min(1.0, max(0.0, (uv * t - uw) / uu))
    return float(np.linalg.norm(w + s * u - t * v))


@op("manifold_block", ("size", "channels", "Re", "safety", "rho", "speed_limit", "wall_min"))
def _manifold(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = (
        '{"size": [0.1, 0.08, 0.06], "Re": 355e6, "channels": [{"name": "P", "from": [0, 0.04, 0.03], '
        '"to": [0.07, 0.04, 0.03], "d": 0.012, "p": [250, "bar"], "Q": [60, "L/min"]}]}'
    )
    rows = _list(p, "channels", {"name", "from", "to", "d", "p", "Q", "line"}, example)
    size = p.get("size")
    if not isinstance(size, list) or len(size) != 3:
        raise _bad("params.size: the three sides of the block in m.", example)
    box = np.array([need({"size": x}, "size", "length") for x in size])
    limit = need(p, "Re", "pressure") / number(p, "safety", None, 4.0)
    rho = number(p, "rho", "density", 870.0)
    made = []
    for i, r in enumerate(rows, 1):
        ends = []
        for key in ("from", "to"):
            raw = r.get(key)
            if (
                not isinstance(raw, list)
                or len(raw) != 3
                or any(isinstance(x, bool) or not isinstance(x, int | float) for x in raw)
            ):
                raise _bad(f"params.channels[{i}].{key}: a point [x, y, z] in m.", example)
            point = np.array(raw, dtype=float)
            if np.any(point < -1e-9) or np.any(point > box + 1e-9):
                raise _bad(f"params.channels[{i}].{key} is outside the block (sides in m).")
            ends.append(point)
        if np.linalg.norm(ends[1] - ends[0]) < 1e-9:
            raise _bad(f"params.channels[{i}]: from and to are the same point.")
        name = str(r.get("name", i))
        made.append(
            (
                name,
                str(r.get("line", name)),
                ends[0],
                ends[1],
                need(r, "d", "length"),
                number(r, "p", "pressure", 0.0) if r.get("p") is not None else 0.0,
                r,
            )
        )
    out_rows, walls, ok = [], [], True
    fast = number(p, "speed_limit", "velocity", 6.0)
    for name, _, a, b, d, press, r in made:
        ratio = press / limit
        if ratio >= 1:
            raise _bad(f"Channel {name}: this pressure is above the allowed stress of the block.")
        # thick cylinder, largest shear stress: K^2 = 1/(1 - 2 p/limit) would need p < limit/2
        thick = d / 2 * (1 / math.sqrt(1 - 2 * ratio) - 1) if ratio < 0.5 else math.inf
        axis = (b - a) / np.linalg.norm(b - a)
        side = math.inf
        for k in range(3):
            if abs(axis[k]) < 0.999:
                near = min(a[k], b[k], box[k] - a[k], box[k] - b[k])
                if near > 1e-9:
                    side = min(side, float(near) - d / 2 * math.sqrt(1 - axis[k] ** 2))
        row: dict[str, Any] = {"name": name, "wall_needed": thick, "wall_to_faces": side}
        if r.get("Q") is not None:
            v = need(r, "Q", "flow_rate") / (math.pi / 4 * d * d)
            row |= {
                "speed": v,
                "drop": (0.04 * float(np.linalg.norm(b - a)) / d + 1.2) * rho * v * v / 2,
            }
            if v > fast:
                ok = False
                ctx.warn(
                    f"Channel {name}: {fmt_sig(v, 3)} m/s, more than {fmt_sig(fast, 3)}: a larger drill."
                )
        if side < thick:
            ok = False
            ctx.warn(f"Channel {name} is too near a face of the block.")
        out_rows.append(row)
    least = number(p, "wall_min", "length", 3e-3)
    for i in range(len(made)):
        for j in range(i + 1, len(made)):
            one, two = made[i], made[j]
            if one[1] == two[1]:
                continue
            wall = _apart(one[2], one[3], two[2], two[3]) - (one[4] + two[4]) / 2
            need_wall = max(least, out_rows[i]["wall_needed"], out_rows[j]["wall_needed"])
            good = wall >= need_wall * (1 - 1e-9)
            ok = ok and good
            walls.append(
                {"between": [one[0], two[0]], "wall": wall, "wall_needed": need_wall, "ok": good}
            )
            if wall <= 0:
                ctx.warn(
                    f"Channels {one[0]} and {two[0]} cross: give them the same line if they belong together."
                )
    thin = min(walls, key=lambda x: x["wall"] - x["wall_needed"], default=None)
    out: dict[str, Any] = {
        "channels": out_rows,
        "walls": walls,
        "mass": float(box.prod()) * 7850
        - sum(math.pi / 4 * m[4] ** 2 * float(np.linalg.norm(m[3] - m[2])) * 7850 for m in made),
        "ok": ok,
    }
    ctx.units = {"channels": "m, m/s, Pa", "walls": "m", "mass": "kg"}
    ctx.formula = (
        "wall between channels = distance of the axes - (d1 + d2)/2; needed: d/2 (1/sqrt(1 - 2 p S/Re) - "
        "1), at least 3 mm; v = Q/A; each channel one bend, zeta 1.2"
    )
    ctx.formatted = ("Good" if ok else "NOT good") + (
        f": thinnest wall {fmt_sig(thin['wall'] * 1e3, 3)} mm between {thin['between'][0]} and {thin['between'][1]}, "
        f"{fmt_sig(thin['wall_needed'] * 1e3, 3)} mm needed."
        if thin
        else ": no channels of different lines."
    )
    ctx.warn(
        "Drills wander: about 1 mm every 100 mm of depth, add it to the walls. Channels of the same circuit "
        "share the same line. Mass for steel. Edges where holes cross start fatigue cracks: deburr them; "
        "aluminium up to 210 bar."
    )
    return out
