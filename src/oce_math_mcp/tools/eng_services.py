"""eng_calc: building services, water and energy balances, level 50 (D164).

Radiators with the exponent of EN 442; heat pumps as a share of the Carnot efficiency, with the seasonal factor from
temperature bins; round and rectangular ducts with Colebrook; summer heat gains; expansion vessels of EN 12828;
draught of a chimney; simultaneous flow with the general law q = a Q^b + c; sun on a tilted plane with the isotropic
sky of Liu and Jordan; hour by hour balance of a battery; rational method for rain; tank balance; flat collectors of
EN ISO 9806.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, need, qty
from .eng_design import number, op, sentence, share, table
from .eng_llm import _bad, _opt


@op(
    "heat_emitter",
    (
        "power",
        "rated_power",
        "rated_dT",
        "exponent",
        "supply",
        "return",
        "room",
        "element_power",
        "floor_area",
        "floor_limit",
    ),
)
def _emitter(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q, room = need(p, "power", "power"), celsius(p, "room", 20.0)
    ts, tr = celsius(p, "supply"), celsius(p, "return")
    if not room < tr < ts:
        raise _bad("Temperatures in this order: room < return < supply.")
    dt = (ts - tr) / math.log((ts - room) / (tr - room))
    k = (dt / number(p, "rated_dT", None, 50.0)) ** number(p, "exponent", None, 1.3)
    out: dict[str, Any] = {
        "mean_difference": dt,
        "correction": k,
        "rated_power_needed": q / k,
        "flow_rate": q / (4186 * (ts - tr)),
    }
    parts = [
        (
            f"radiators for {fmt_sig(q / k)} W at the rated {number(p, 'rated_dT', None, 50.0):g} K (at "
            f"{fmt_sig(dt, 4)} K they give {fmt_sig(100 * k, 4)} %)"
        ),
        f"water {fmt_sig(out['flow_rate'] * 3600)} kg/h",
    ]
    if p.get("element_power") is not None:
        out["elements"] = math.ceil(q / k / need(p, "element_power", "power") - 1e-9)
        parts.append(f"{out['elements']} elements")
    if p.get("rated_power") is not None:
        out["power_given"] = need(p, "rated_power", "power") * k
        parts.append(f"the present ones give {fmt_sig(out['power_given'])} W")
    if p.get("floor_area") is not None:
        flux = q / need(p, "floor_area", "area")
        surface = room + (flux / 8.92) ** (1 / 1.1)
        out |= {"floor_flux": flux, "floor_temperature": surface}
        parts.append(
            f"as a heated floor {fmt_sig(flux, 4)} W/m2 with the surface at {fmt_sig(surface, 4)} C"
        )
        if surface > number(p, "floor_limit", None, 29.0):
            ctx.warn("Floor surface above the comfort limit (29 C in rooms where people stay).")
    ctx.units = {
        "mean_difference": "K",
        "rated_power_needed": "W",
        "flow_rate": "kg/s",
        "power_given": "W",
        "floor_flux": "W/m2",
        "floor_temperature": "C",
    }
    ctx.formula = (
        "Q = Q_rated (dT / dT_rated)^n, dT logarithmic; heated floor q = 8.92 (T_floor - T_room)^1.1 "
        "(EN 1264)"
    )
    ctx.formatted = sentence(parts)
    return out


@op(
    "heat_pump",
    (
        "source",
        "sink",
        "carnot_share",
        "cop",
        "heat",
        "bins",
        "electricity_price",
        "fuel_price",
        "fuel_efficiency",
        "mode",
    ),
)
def _pump(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    eta = share(p, "carnot_share", 0.45)
    cooling = choice(p, "mode", ("heating", "cooling"), "heating") == "cooling"

    def cop(cold: float, hot: float) -> float:
        if hot <= cold:
            raise _bad("params.sink must be warmer than params.source.")
        return eta * ((cold if cooling else hot) + 273.15) / (hot - cold)

    out: dict[str, Any] = {}
    if p.get("bins") is not None:  # [source temperature, heat needed, sink temperature]
        raw = p["bins"]
        if (
            not isinstance(raw, list)
            or not raw
            or not all(isinstance(b, list) and len(b) == 3 for b in raw)
        ):
            raise _bad(
                "params.bins: [[outside C, heat of the season in kWh, water C], ...].",
                '{"bins": [[-5, 1200, 45], [2, 5200, 40], [8, 4100, 35]]}',
            )
        rows = [
            (celsius({"t": a}, "t"), _opt({"q": q}, "q", None, 0.0), celsius({"t": s}, "t"))
            for a, q, s in raw
        ]
        heat = math.fsum(q for _, q, _ in rows)
        work = math.fsum(q / cop(a, s) for a, q, s in rows)
        if heat <= 0:
            raise _bad("params.bins: at least one amount of heat above 0.")
        c = heat / work
        out |= {"seasonal_cop": c, "heat": heat, "electricity": work}
        text = f"Seasonal COP {fmt_sig(c, 4)}: {fmt_sig(work)} kWh of electricity for {fmt_sig(heat)} kWh of heat"
    else:
        c = (
            need(p, "cop", None)
            if p.get("cop") is not None
            else cop(celsius(p, "source"), celsius(p, "sink"))
        )
        out["cop"] = c
        text = f"{'EER' if cooling else 'COP'} {fmt_sig(c, 4)}"
        if p.get("heat") is not None:
            w = need(p, "heat", "power") / c
            out |= {
                "electric_power": w,
                "other_side": need(p, "heat", "power") + (w if cooling else -w),
            }
            text += f"; {fmt_sig(w)} W electric, {fmt_sig(out['other_side'])} W exchanged on the other side"
    if p.get("electricity_price") is not None:
        out["cost_per_kwh_heat"] = need(p, "electricity_price", None) / c
        text += f"; a kWh of heat costs {fmt_sig(out['cost_per_kwh_heat'], 4)}"
        if p.get("fuel_price") is not None:
            other = need(p, "fuel_price", None) / share(p, "fuel_efficiency", 0.95)
            out |= {
                "fuel_cost_per_kwh_heat": other,
                "break_even_cop": need(p, "electricity_price", None) / other,
            }
            text += f" against {fmt_sig(other, 4)} with the boiler (equal at COP {fmt_sig(out['break_even_cop'], 3)})"
    ctx.units = {"electric_power": "W", "other_side": "W"}
    ctx.formula = (
        "COP = share x T_hot / (T_hot - T_cold), EER = share x T_cold / (T_hot - T_cold), in kelvin; "
        "seasonal = sum(heat) / sum(heat / COP)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "The share of Carnot (0.35 to 0.55) covers compressor and heat exchangers: the certified data "
        "of the machine come first. Defrosting is not included."
    )
    return out


def _colebrook(re: float, rel: float) -> float:
    if re < 2300:
        return 64 / re
    x = -2 * math.log10(rel / 3.7 + 5.74 / re**0.9)
    for _ in range(30):
        x = -2 * math.log10(rel / 3.7 + 2.51 * x / re)
    return 1 / x**2


@op(
    "air_duct",
    (
        "Q",
        "D",
        "a",
        "b",
        "speed",
        "friction",
        "L",
        "K",
        "roughness",
        "density",
        "viscosity",
        "fan_efficiency",
        "heat",
        "dT",
    ),
)
def _duct(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rho, mu, eps = (
        number(p, "density", "density", 1.2),
        number(p, "viscosity", "dynamic_viscosity", 1.82e-5),
        number(p, "roughness", "length", 9e-5),
    )
    out: dict[str, Any] = {}
    if p.get("heat") is not None:
        q = need(p, "heat", "power") / (rho * 1006 * need(p, "dT", None))
        out["air_flow_for_heat"] = q
    else:
        q = need(p, "Q", "flow_rate")

    def drop(d: float) -> tuple[float, float]:
        v = 4 * q / (math.pi * d * d)
        return _colebrook(rho * v * d / mu, eps / d) * rho * v * v / 2 / d, v

    if p.get("a") is not None:
        a, b = need(p, "a", "length"), need(p, "b", "length")
        d = 1.3 * (a * b) ** 0.625 / (a + b) ** 0.25
        out["equivalent_diameter"] = d
        speed = q / (a * b)
    else:
        if p.get("D") is not None:
            d = need(p, "D", "length")
        elif p.get("friction") is not None:
            goal, lo, hi = need(p, "friction", None), 0.01, 10.0
            for _ in range(200):
                mid = math.sqrt(lo * hi)
                lo, hi = (mid, hi) if drop(mid)[0] > goal else (lo, mid)
            d = math.sqrt(lo * hi)
        else:
            d = math.sqrt(4 * q / (math.pi * number(p, "speed", "velocity", 4.0)))
        out["diameter"] = d
        speed = drop(d)[1]
    r = drop(d)[0]
    out |= {"flow": q, "velocity": speed, "friction_per_metre": r}
    text = (
        f"{fmt_sig(q * 3600)} m3/h, "
        + (
            f"diameter {fmt_sig(d * 1e3)} mm"
            if "diameter" in out
            else f"equivalent diameter {fmt_sig(d * 1e3)} mm"
        )
        + f", {fmt_sig(speed, 4)} m/s, {fmt_sig(r, 4)} Pa/m"
    )
    if p.get("L") is not None:
        total = r * need(p, "L", "length") + _opt(p, "K", None, 0.0) * rho * speed**2 / 2
        out |= {"pressure_drop": total, "fan_power": total * q / share(p, "fan_efficiency", 0.5)}
        text += f"; in all {fmt_sig(total, 4)} Pa, fan {fmt_sig(out['fan_power'], 4)} W"
    if speed > 6:
        ctx.warn("Air faster than 6 m/s: noise in rooms where people stay.")
    ctx.units = {
        "flow": "m3/s",
        "air_flow_for_heat": "m3/s",
        "velocity": "m/s",
        "equivalent_diameter": "m",
        "diameter": "m",
        "friction_per_metre": "Pa/m",
        "pressure_drop": "Pa",
        "fan_power": "W",
    }
    ctx.formula = (
        "dp/L = f rho v^2 / (2 D), Colebrook; rectangular D_eq = 1.3 (a b)^0.625 / (a + b)^0.25 "
        "(Huebscher); Q = heat / (rho cp dT); fan P = dp Q / efficiency"
    )
    ctx.formatted = text + "."
    return out


@op(
    "cooling_load",
    (
        "surfaces",
        "windows",
        "people",
        "person_sensible",
        "person_latent",
        "equipment",
        "air_flow",
        "outside",
        "inside",
        "outside_humidity",
        "inside_humidity",
        "margin",
    ),
)
def _cooling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    to, ti = celsius(p, "outside", 35.0), celsius(p, "inside", 26.0)
    ua = (
        math.fsum(
            a * u
            for a, u in table(p, "surfaces", ("area", None), '{"surfaces": [[60, 0.3], [12, 1.4]]}')
        )
        if p.get("surfaces")
        else 0.0
    )
    sun = (
        math.fsum(
            a * g * i
            for a, g, i in table(
                p, "windows", ("area", None, "irradiance"), '{"windows": [[12, 0.35, 450]]}'
            )
        )
        if p.get("windows")
        else 0.0
    )
    n, air = _opt(p, "people", None, 0.0), _opt(p, "air_flow", "flow_rate", 0.0)
    wo, wi = _opt(p, "outside_humidity", None, 0.014), _opt(p, "inside_humidity", None, 0.0105)
    if max(wo, wi) > 0.05:
        raise _bad(
            "The humidities are in kg of water for 1 kg of dry air (0.014), as the W of psychrometrics."
        )
    items = {
        "walls": ua * (to - ti),
        "sun": sun,
        "people": n * number(p, "person_sensible", "power", 75.0),
        "equipment": _opt(p, "equipment", "power", 0.0),
        "air": air * 1.2 * 1006 * (to - ti),
    }
    sens = math.fsum(items.values())
    lat = n * number(p, "person_latent", "power", 55.0) + air * 1.2 * 2.501e6 * max(wo - wi, 0.0)
    total = (sens + lat) * (1 + _opt(p, "margin", None, 0.0))
    if total <= 0:
        raise _bad("No heat enters: check the temperatures.")
    out = {
        "sensible": sens,
        "latent": lat,
        "total": total,
        "sensible_share": sens / (sens + lat),
        "items": items,
    }
    ctx.units = {"sensible": "W", "latent": "W", "total": "W"}
    ctx.formula = (
        "sum(A U dT) + sum(A g I) + people + equipment + rho cp Q dT; latent: people + rho r Q dW"
    )
    top = max(items, key=lambda k: items[k])
    ctx.formatted = (
        f"Cooling load {fmt_sig(total)} W ({fmt_sig(sens)} sensible, {fmt_sig(lat)} latent); the largest "
        f"sensible gain is {top}, {fmt_sig(items[top])} W."
    )
    ctx.warn(
        "At one moment, without the mass of the building: an upper bound for heavy walls. g is the "
        "solar factor with the shades."
    )
    return out


@op(
    "expansion_vessel",
    (
        "water_volume",
        "fill_temperature",
        "max_temperature",
        "static_height",
        "safety_valve",
        "hot_water",
    ),
)
def _vessel(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    from .eng_steam import region1 as state  # density of liquid water, IAPWS-IF97

    v, t1, t2 = (
        need(p, "water_volume", "volume"),
        celsius(p, "fill_temperature", 10.0),
        celsius(p, "max_temperature"),
    )
    if not 0 < t1 < t2 < 110:
        raise _bad("Temperatures from above 0 to below 110 C, filling below maximum.")
    v1, v2 = (state(0.3, t + 273.15)["v"] for t in (t1, t2))
    e = v2 / v1 - 1
    p0 = _opt(p, "static_height", "length", 0.0) * 9810 + 0.3e5
    pe = need(p, "safety_valve", "pressure") * (
        0.9 if need(p, "safety_valve", "pressure") > 5e5 else 1
    ) - (0.5e5 if need(p, "safety_valve", "pressure") <= 5e5 else 0)
    if pe <= p0:
        raise _bad(
            "The safety valve opens below the filling pressure: check its setting (gauge) and the height."
        )
    reserve = max(0.005 * v, 0.003)
    size = (v * e + reserve) * (pe + 1e5) / (pe - p0)
    out = {
        "expansion": e,
        "expansion_volume": v * e,
        "precharge": p0,
        "final_pressure": pe,
        "vessel_volume": size,
    }
    ctx.units = {
        "expansion_volume": "m3",
        "precharge": "Pa",
        "final_pressure": "Pa",
        "vessel_volume": "m3",
    }
    ctx.formula = (
        "V = (V_water e + reserve)(p_e + 1 bar) / (p_e - p_0), p_0 = static + 0.3 bar, p_e = valve - "
        "0.5 bar (EN 12828); e from the density of water (IAPWS-IF97)"
    )
    ctx.formatted = (
        f"Expansion vessel of at least {fmt_sig(size * 1e3, 4)} L, precharged at {fmt_sig(p0 / 1e5, 3)} "
        f"bar (the water grows by {fmt_sig(v * e * 1e3, 4)} L)."
    )
    ctx.warn(
        "Gauge pressures. The safety valve and the vessel are checked by the installer according to the local rules."
    )
    return out


@op(
    "chimney_draft",
    ("height", "gas_temperature", "ambient", "diameter", "mass_flow", "roughness", "K", "needed"),
)
def _chimney(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    h, tg, ta = (
        need(p, "height", "length"),
        celsius(p, "gas_temperature"),
        celsius(p, "ambient", 15.0),
    )
    ra, rg = (101325 / (287.05 * (t + 273.15)) for t in (ta, tg))
    draft = 9.80665 * h * (ra - rg)
    out: dict[str, Any] = {"static_draft": draft}
    text = f"Static draught {fmt_sig(draft, 4)} Pa"
    if p.get("diameter") is not None:
        d, m = need(p, "diameter", "length"), need(p, "mass_flow", "mass_flow_rate")
        v = m / rg / (math.pi / 4 * d * d)
        re = rg * v * d / (1.46e-6 * (tg + 273.15) ** 1.5 / (tg + 273.15 + 110.4))
        loss = (
            (
                _colebrook(re, number(p, "roughness", "length", 1e-3) / d) * h / d
                + number(p, "K", None, 1.5)
            )
            * rg
            * v
            * v
            / 2
        )
        out |= {"velocity": v, "losses": loss, "net_draft": draft - loss}
        text += f", losses {fmt_sig(loss, 4)} Pa, net {fmt_sig(draft - loss, 4)} Pa with the gas at {fmt_sig(v, 3)} m/s"
        if draft - loss < _opt(p, "needed", "pressure", 0.0):
            ctx.warn("NOT enough draught: smoke and carbon monoxide can come back into the room.")
    ctx.units = {"static_draft": "Pa", "velocity": "m/s", "losses": "Pa", "net_draft": "Pa"}
    ctx.formula = "p = g h (rho_air - rho_gas); losses (f h / D + K) rho v^2 / 2; gas as air at its mean temperature"
    ctx.formatted = text + "."
    ctx.warn(
        "gas_temperature is the mean along the flue. A flue is designed and checked by qualified people (EN 13384-1)."
    )
    return out


@op("simultaneous_demand", ("flows", "a", "b", "c", "powers", "speed"))
def _demand(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("powers") is not None:
        rows = table(
            p, "powers", ("power", None, None), '{"powers": [[2000, 6, 0.4], [3500, 1, 1]]}'
        )
        if any(s > 1 for _, _, s in rows):
            raise _bad("params.powers: [power, number, share working together (0 to 1)].")
        total, together = (
            math.fsum(w * n for w, n, _ in rows),
            math.fsum(w * n * s for w, n, s in rows),
        )
        ctx.units = {"installed": "W", "simultaneous": "W"}
        ctx.formula = "sum(power x number x share working together)"
        ctx.formatted = (
            f"Installed {fmt_sig(total)} W, together {fmt_sig(together)} W "
            f"({fmt_sig(100 * together / total if total else 0, 4)} %)."
        )
        return {
            "installed": total,
            "simultaneous": together,
            "factor": together / total if total else 0.0,
        }
    rows = table(
        p,
        "flows",
        ("flow_rate", None),
        '{"flows": [[[0.1, "L/s"], 3], [[0.2, "L/s"], 1]], "a": 0.682, "b": 0.45, "c": 0.14}',
    )
    total = math.fsum(q * n for q, n in rows) * 1000
    a, b, c = number(p, "a", None, 0.682), number(p, "b", None, 0.45), _opt(p, "c", None, 0.14)
    peak = min(max(a * total**b - c, max(q for q, _ in rows) * 1000), total)
    d = math.sqrt(4 * peak / 1000 / (math.pi * number(p, "speed", "velocity", 1.5)))
    ctx.units = {"installed": "L/s", "simultaneous": "L/s", "diameter": "m"}
    ctx.formula = (
        "q = a (sum q)^b - c in L/s (dwellings: 0.682, 0.45, 0.14, DIN 1988-3 before 2012), never above "
        "the sum; D from the speed"
    )
    ctx.formatted = (
        f"Taps {fmt_sig(total, 4)} L/s, together {fmt_sig(peak, 4)} L/s; inner diameter at least "
        f"{fmt_sig(d * 1e3, 4)} mm."
    )
    ctx.warn(
        "a, b and c depend on the building (dwellings, hotels, schools) and on the standard: give those of your rule."
    )
    return {"installed": total, "simultaneous": peak, "factor": peak / total, "diameter": d}


@op(
    "solar_tilted",
    (
        "latitude",
        "tilt_deg",
        "azimuth_deg",
        "day_of_year",
        "global_horizontal",
        "diffuse_share",
        "albedo",
        "obstacle_height",
        "panel_length",
    ),
)
def _tilted(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    lat = math.radians(need(p, "latitude", None, positive=False))
    b, az = (
        math.radians(_opt(p, "tilt_deg", None, 0.0)),
        math.radians(qty(p, "azimuth_deg", None, positive=False, default=0.0) or 0.0),
    )
    if abs(lat) > math.pi / 2 or b > math.pi / 2:
        raise _bad(
            "Latitude from -90 to 90, tilt from 0 to 90 degrees; azimuth 0 = towards the equator, west positive."
        )
    day = need(p, "day_of_year", None)
    dec = math.radians(23.45) * math.sin(2 * math.pi * (284 + day) / 365)
    south = -1.0 if lat < 0 else 1.0
    la, de = abs(lat), dec * south
    ws = (
        math.acos(max(-1.0, min(1.0, -math.tan(la) * math.tan(de))))
        if la < math.pi / 2
        else (math.pi if de > 0 else 0.0)
    )
    n = 2880
    flat = tilt = 0.0
    for i in range(n):
        w = -math.pi + 2 * math.pi * (i + 0.5) / n
        cz = math.sin(la) * math.sin(de) + math.cos(la) * math.cos(de) * math.cos(w)
        if cz <= 0:
            continue
        # sun vector: up, towards the equator, west
        eq, west = (
            math.sin(la) * math.cos(de) * math.cos(w) - math.cos(la) * math.sin(de),
            math.cos(de) * math.sin(w),
        )
        flat += cz
        tilt += max(cz * math.cos(b) + math.sin(b) * (eq * math.cos(az) + west * math.sin(az)), 0.0)
    if not flat:
        raise _bad("The sun does not rise on this day at this latitude.")
    rb = tilt / flat
    top = 90 - math.degrees(abs(la - de))
    extra = 1367 * (1 + 0.033 * math.cos(2 * math.pi * day / 365)) * flat * 24 / n
    out: dict[str, Any] = {
        "beam_ratio": rb,
        "noon_height_deg": top,
        "day_length_hours": 24 / math.pi * ws,
        "extraterrestrial": extra,
    }
    text = (
        f"Sun at noon {fmt_sig(top, 4)} deg high, day of {fmt_sig(out['day_length_hours'], 4)} h; direct "
        f"light {fmt_sig(rb, 4)} times that on a horizontal plane"
    )
    if p.get("global_horizontal") is not None:
        h = need(p, "global_horizontal", None)
        kt = min(h / extra, 1.0)
        f = share(
            p,
            "diffuse_share",
            min(1.0, max(0.1, 1.39 - 4.027 * kt + 5.531 * kt**2 - 3.108 * kt**3)),
        )
        total = h * (
            (1 - f) * rb
            + f * (1 + math.cos(b)) / 2
            + number(p, "albedo", None, 0.2) * (1 - math.cos(b)) / 2
        )
        out |= {"clearness": h / extra, "diffuse_share": f, "tilted": total, "gain": total / h}
        text += f"; {fmt_sig(total)} Wh/m2 a day on the panel against {fmt_sig(h)} horizontal"
        if h > extra:
            ctx.warn("More light than outside the atmosphere: global_horizontal is in Wh/m2 a day.")
    if p.get("obstacle_height") is not None and top > 0:
        out["shadow_length"] = need(p, "obstacle_height", "length") / math.tan(math.radians(top))
        text += f"; shadow at noon {fmt_sig(out['shadow_length'], 4)} m"
    if p.get("panel_length") is not None and top > 0:
        ln = need(p, "panel_length", "length")
        out["row_pitch"] = ln * (math.cos(b) + math.sin(b) / math.tan(math.radians(top)))
        text += f"; rows {fmt_sig(out['row_pitch'], 4)} m apart without shade at noon"
    ctx.units = {
        "extraterrestrial": "Wh/m2",
        "tilted": "Wh/m2",
        "shadow_length": "m",
        "row_pitch": "m",
        "day_length_hours": "h",
    }
    ctx.formula = (
        "H_t = H ((1 - f) R_b + f (1 + cos b)/2 + albedo (1 - cos b)/2) (Liu and Jordan); f from the "
        "clearness with the fit of Klein (1977)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "A mean day; the monthly light of the place comes from a database (PVGIS). Give diffuse_share "
        "when it is known: the estimate is rough."
    )
    return out


@op(
    "energy_balance",
    (
        "production",
        "consumption",
        "battery",
        "power_limit",
        "efficiency",
        "start_share",
        "min_share",
        "step_hours",
        "buy_price",
        "sell_price",
        "cyclic",
    ),
)
def _balance(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    def read(key: str) -> list[float]:
        raw = p.get(key)
        if not isinstance(raw, list) or not 1 <= len(raw) <= 8784:
            raise _bad(f"params.{key}: the energy of every step, as 24 values in kWh.")
        return [_opt({key: v}, key, None, 0.0) for v in raw]

    make, use = read("production"), read("consumption")
    if len(make) != len(use):
        raise _bad("production and consumption need the same number of values.")
    cap, eta = _opt(p, "battery", None, 0.0), math.sqrt(share(p, "efficiency", 0.9))
    low = _opt(p, "min_share", None, 0.1) * cap
    lim = (
        number(p, "power_limit", None, math.inf) * number(p, "step_hours", None, 1.0)
        if p.get("power_limit") is not None
        else math.inf
    )
    first = max(_opt(p, "start_share", None, 0.5) * cap, low)
    if first > cap:
        raise _bad("start_share and min_share are shares of the battery, at most 1.")

    def walk(soc: float) -> tuple[float, list[float], float, float, float]:
        rows, buy, sell, through = [], 0.0, 0.0, 0.0
        for a, b in zip(make, use, strict=True):
            net = a - b
            if net >= 0:
                put = min(net, lim, (cap - soc) / eta)
                soc += put * eta
                sell += net - put
            else:
                take = min(-net, lim, max(soc - low, 0.0) * eta)
                soc -= take / eta
                through += take
                buy += -net - take
            rows.append(soc)
        return soc, rows, buy, sell, through

    if choice(p, "cyclic", ("yes", "no"), "no") == "yes":
        for _ in range(200):
            end = walk(first)[0]
            if abs(end - first) < 1e-9 * max(cap, 1.0):
                break
            first = end
    _, soc, buy, sell, through = walk(first)
    total, load = math.fsum(make), math.fsum(use)
    out: dict[str, Any] = {
        "produced": total,
        "consumed": load,
        "from_grid": buy,
        "to_grid": sell,
        "from_battery": through,
        "self_sufficiency": 1 - buy / load if load else 1.0,
        "self_consumption": 1 - sell / total if total else 0.0,
        "battery_level": soc,
    }
    text = (
        f"Produced {fmt_sig(total)}, used {fmt_sig(load)} kWh: {fmt_sig(buy)} from the grid, "
        f"{fmt_sig(sell)} to the grid; self-sufficiency {fmt_sig(100 * out['self_sufficiency'], 4)} %, "
        f"self-consumption {fmt_sig(100 * out['self_consumption'], 4)} %"
    )
    if p.get("buy_price") is not None:
        out["cost"] = buy * need(p, "buy_price", None) - sell * _opt(p, "sell_price", None, 0.0)
        out["saving"] = load * need(p, "buy_price", None) - out["cost"]
        text += f"; saving {fmt_sig(out['saving'])}"
    ctx.formula = (
        "each step: the surplus charges the battery, then goes to the grid; the lack takes from the "
        "battery, then from the grid; losses shared between charge and discharge"
    )
    ctx.formatted = text + "."
    return out


@op(
    "rain_runoff",
    (
        "area",
        "surfaces",
        "intensity",
        "idf_a",
        "idf_n",
        "duration",
        "roof_area",
        "yearly_rain",
        "filter_efficiency",
        "pipe_slope",
        "n",
    ),
)
def _rain(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rows = table(
        p, "surfaces", ("area", None), '{"surfaces": [[250, 0.95], [400, 0.3]], "intensity": 120}'
    )
    if any(c > 1 for _, c in rows):
        raise _bad("params.surfaces: [area in m2, runoff coefficient from 0 to 1].")
    ca = math.fsum(a * c for a, c in rows)
    out: dict[str, Any] = {
        "effective_area": ca,
        "runoff_coefficient": ca / math.fsum(a for a, _ in rows),
    }
    parts: list[str] = []
    if p.get("intensity") is not None or p.get("idf_a") is not None:
        i = (
            need(p, "intensity", None)
            if p.get("intensity") is not None
            else need(p, "idf_a", None)
            * (need(p, "duration", "time") / 3600) ** (need(p, "idf_n", None) - 1)
        )
        q = i / 3.6e6 * ca
        out |= {"intensity": i, "peak_flow": q}
        parts.append(f"rain of {fmt_sig(i)} mm/h: peak flow {fmt_sig(q * 1e3)} L/s")
        if p.get("pipe_slope") is not None:  # full round pipe, Manning
            d = (
                q
                * number(p, "n", None, 0.011)
                * 4 ** (5 / 3)
                / (math.pi * math.sqrt(need(p, "pipe_slope", None)))
            ) ** 0.375
            out["pipe_diameter"] = d
            parts.append(f"pipe of at least {fmt_sig(d * 1e3, 4)} mm inside")
    if p.get("yearly_rain") is not None:
        out["yearly_volume"] = (
            need(p, "yearly_rain", None) / 1000 * ca * share(p, "filter_efficiency", 0.9)
        )
        parts.append(f"{fmt_sig(out['yearly_volume'], 4)} m3 a year to collect")
    if not parts:
        raise _bad("Give intensity (mm/h), idf_a and idf_n with duration, or yearly_rain (mm).")
    ctx.units = {
        "effective_area": "m2",
        "peak_flow": "m3/s",
        "pipe_diameter": "m",
        "yearly_volume": "m3",
    }
    ctx.formula = (
        "rational method Q = C i A; rain curve h = a t^n (h in mm, t in hours), i = a t^(n - 1); full "
        "pipe by Manning"
    )
    ctx.formatted = sentence(parts)
    ctx.warn(
        "Small basins, up to about 1 km2, with a rain as long as the time of concentration. The rain "
        "curve comes from the hydrological data of the place."
    )
    return out


@op("tank_balance", ("inflow", "outflow", "capacity", "start", "step_hours"))
def _tank(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw_in, raw_out = p.get("inflow"), p.get("outflow")
    if (
        not isinstance(raw_in, list)
        or not isinstance(raw_out, list)
        or not 1 <= len(raw_in) == len(raw_out) <= 10_000
    ):
        raise _bad(
            "params.inflow and outflow: two lists of the same length, the volume in every step.",
            '{"inflow": [5, 5, 5, 5], "outflow": [0, 12, 6, 2], "capacity": 10}',
        )
    a, b = ([_opt({"v": v}, "v", None, 0.0) for v in x] for x in (raw_in, raw_out))
    run, low, high = 0.0, 0.0, 0.0
    for x, y in zip(a, b, strict=True):
        run += x - y
        low, high = min(low, run), max(high, run)
    out: dict[str, Any] = {"volume_needed": high - low, "start_needed": -low, "balance": run}
    text = f"A tank of {fmt_sig(high - low)} is enough, with {fmt_sig(-low)} at the start"
    if p.get("capacity") is not None:
        cap = need(p, "capacity", None)
        v = min(_opt(p, "start", None, cap), cap)
        level, spill, lack = [], 0.0, 0.0
        for x, y in zip(a, b, strict=True):
            v += x - y
            spill, lack = spill + max(v - cap, 0.0), lack + max(-v, 0.0)
            v = min(max(v, 0.0), cap)
            level.append(v)
        out |= {
            "levels": level,
            "overflow": spill,
            "shortage": lack,
            "served": 1 - lack / math.fsum(b) if math.fsum(b) else 1.0,
        }
        text += (
            f"; with {fmt_sig(cap)}: overflow {fmt_sig(spill)}, shortage {fmt_sig(lack)} "
            f"({fmt_sig(100 * out['served'], 4)} % of the demand served)"
        )
    ctx.formula = "running sum of inflow - outflow; volume = largest - smallest value"
    ctx.formatted = text + ". Same unit for all the volumes."
    if run < 0:
        ctx.warn("More goes out than comes in: over many cycles no tank is enough.")
    return out


@op(
    "solar_collector",
    (
        "area",
        "irradiance",
        "eta0",
        "a1",
        "a2",
        "fluid",
        "ambient",
        "energy_day",
        "tank_volume",
        "start_temperature",
    ),
)
def _collector(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    g, dt = need(p, "irradiance", "irradiance"), celsius(p, "fluid") - celsius(p, "ambient")
    e0, a1, a2 = share(p, "eta0", 0.78), _opt(p, "a1", None, 3.8), _opt(p, "a2", None, 0.015)
    eta = max(e0 - a1 * dt / g - a2 * dt * abs(dt) / g, 0.0)
    q = eta * g * need(p, "area", "area")
    out: dict[str, Any] = {
        "efficiency": eta,
        "power": q,
        "stagnation_rise": (-a1 + math.sqrt(a1 * a1 + 4 * a2 * e0 * g)) / (2 * a2)
        if a2
        else e0 * g / a1
        if a1
        else None,
    }
    text = f"Efficiency {fmt_sig(100 * eta, 4)} %, {fmt_sig(q)} W"
    if p.get("energy_day") is not None:
        heat = eta * need(p, "energy_day", None) * need(p, "area", "area")
        out["heat_per_day"] = heat
        text += f"; {fmt_sig(heat)} Wh a day"
        if p.get("tank_volume") is not None:
            out["tank_temperature"] = celsius(p, "start_temperature", 15.0) + heat * 3600 / (
                need(p, "tank_volume", "volume") * 1000 * 4186
            )
            text += f", the tank reaches {fmt_sig(out['tank_temperature'], 4)} C"
    ctx.units = {
        "power": "W",
        "stagnation_rise": "K",
        "heat_per_day": "Wh",
        "tank_temperature": "C",
    }
    ctx.formula = (
        "eta = eta0 - a1 dT / G - a2 dT^2 / G (EN ISO 9806), dT between the fluid and the air"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "eta0, a1 and a2 from the certificate of the collector. Without circulation it overheats: "
        "vessel and safety valve."
    )
    return out
