"""eng_calc: photovoltaic production anywhere on the Earth from its coordinates, level 55 (D176).

Climate: NASA POWER, monthly means of satellites (irradiance, diffuse share) and of the MERRA-2 reanalysis (temperature) on a
grid of one degree, inside the package: no network. Method: mean day of each month (Klein), hourly shares of total and
diffuse light (Collares-Pereira and Rabl, Liu and Jordan), light on the tilted plane (Hay and Davies), reflection of the
glass (ASHRAE, b0 = 0.05), temperature of the cells from NOCT, constant losses of the system. With a consumption: 365 days of
different clearness (Bendt, Collares-Pereira and Rabl) and a battery followed every half hour.
"""

from __future__ import annotations

import lzma
import math
from functools import cache
from importlib import resources
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import fmt_sig, need, qty
from .eng_design import number, op, sentence, share
from .eng_llm import _bad, _opt

_DAYS = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
_MEAN_DAY = np.array([17, 47, 75, 105, 135, 162, 198, 228, 258, 288, 318, 344])
_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
_STEPS = 48


@cache
def _maps() -> np.ndarray:
    """(3, 12, 180, 360): W/m2, diffuse share in %, C. From 89.5 S and 179.5 W."""
    raw = lzma.decompress(
        resources.files("oce_math_mcp").joinpath("data/solar_climate.bin.xz").read_bytes()
    )
    # 16 bits and in place: a third of the memory of the plain way
    d = np.frombuffer(bytearray(raw), dtype="<i2").reshape(3, 12, 180, 360)
    np.cumsum(d[:, :, :, 0], axis=2, dtype=np.int16, out=d[:, :, :, 0])
    return np.cumsum(d, axis=3, dtype=np.int16, out=d)


def climate(lat: float, lon: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Monthly kWh/m2 a day on the horizontal, diffuse share, temperature: bilinear between the cells."""
    y, x = min(max(lat + 89.5, 0.0), 179.0), (lon + 179.5) % 360
    i, j = min(int(y), 178), int(x)
    u, v = y - i, x - j
    m, k = _maps(), (j + 1) % 360
    a = (m[:, :, i, j] * (1 - v) + m[:, :, i, k] * v) * (1 - u) + (
        m[:, :, i + 1, j] * (1 - v) + m[:, :, i + 1, k] * v
    ) * u
    return a[0] * 0.024, a[1] / 100, a[2]


def _outside(lat: float) -> np.ndarray:
    """Light of the mean day of each month outside the atmosphere, kWh/m2 on the horizontal."""
    light = 1.367 * (1 + 0.033 * np.cos(2 * math.pi * _MEAN_DAY / 365))
    dec = np.radians(23.45) * np.sin(2 * math.pi * (284 + _MEAN_DAY) / 365)
    la = math.radians(max(min(lat, 89.9), -89.9))
    ws = np.arccos(np.clip(-math.tan(la) * np.tan(dec), -1, 1))
    return (24 / math.pi * light) * (
        math.cos(la) * np.cos(dec) * np.sin(ws) + ws * math.sin(la) * np.sin(dec)
    )


def _production(
    lat: float,
    tilt: float,
    azimuth: float,
    sun: tuple[np.ndarray, np.ndarray, np.ndarray],
    albedo: float,
    gamma: float,
    noct: float,
) -> tuple[np.ndarray, np.ndarray]:
    """kWh/m2 a day on the plane for every month, and kWh for each kW in every half hour of the mean day (no losses)."""
    h, fd, air = sun
    south = -1.0 if lat < 0 else 1.0
    la = math.radians(min(abs(lat), 89.9))
    dec = np.radians(23.45) * np.sin(2 * math.pi * (284 + _MEAN_DAY) / 365)[:, None] * south
    w = -math.pi + 2 * math.pi * (np.arange(_STEPS) + 0.5) / _STEPS
    ws = np.arccos(np.clip(-np.tan(la) * np.tan(dec), -1, 1))
    up = np.sin(la) * np.sin(dec) + np.cos(la) * np.cos(dec) * np.cos(w)
    lit = np.clip(up, 0, None)
    # hourly shares, scaled to give back the energy of the day
    a = 0.409 + 0.5016 * np.sin(ws - math.pi / 3)
    b = 0.6609 - 0.4767 * np.sin(ws - math.pi / 3)
    rd = lit / np.maximum(lit.sum(1, keepdims=True), 1e-12)
    rt = np.clip(a + b * np.cos(w), 0, None) * lit
    rt = rt / np.maximum(rt.sum(1, keepdims=True), 1e-12)
    total = h[:, None] * rt
    diffuse = np.minimum(h[:, None] * fd[:, None] * rd, total)
    t, az = math.radians(tilt), math.radians(azimuth)
    equator = np.sin(la) * np.cos(dec) * np.cos(w) - np.cos(la) * np.sin(dec)
    west = np.cos(dec) * np.sin(w)
    face = up * math.cos(t) + math.sin(t) * (equator * math.cos(az) + west * math.sin(az))
    face = np.where(up > 0, np.clip(face, 0, None), 0)
    ratio = np.minimum(face / np.maximum(up, 0.05), 12)
    glass = np.clip(1 - 0.05 * (1 / np.maximum(face, 0.05) - 1), 0, 1)
    beam = (total - diffuse) * ratio
    # Hay and Davies: a part of the diffuse light, as large as the clearness of the beam, comes from around the sun
    outside = (
        1.367 * (1 + 0.033 * np.cos(2 * math.pi * _MEAN_DAY / 365))[:, None] * lit * 24 / _STEPS
    )
    near = np.clip((total - diffuse) / np.maximum(outside, 1e-6), 0, 1)
    ring = diffuse * near * ratio
    sky = diffuse * (1 - near) * (1 + math.cos(t)) / 2 + total * albedo * (1 - math.cos(t)) / 2
    plane = beam + ring + sky
    useful = (beam + ring) * glass + sky * 0.95
    power = useful * _STEPS / 24  # kW/m2 in the half hour
    cell = air[:, None] + 3 + (noct - 20) / 0.8 * power
    return plane.sum(1), useful * (1 + gamma * (cell - 25))


@cache
def _order() -> np.ndarray:
    """Clearness of the 365 days as a fixed random walk: bad days follow bad days (correlation 0.3)."""
    x = np.random.RandomState(1).normal(size=365)
    for i in range(1, 365):
        x[i] += 0.3 * x[i - 1]
    return x


def _spread(g: float, rank: np.ndarray, high: float) -> np.ndarray:
    """Clearness of the days from 0.05 to `high`: inverse of a truncated exponential distribution."""
    width = high - 0.05
    if abs(g) < 1e-6:
        return 0.05 + rank * width
    return 0.05 + np.log1p(rank * np.expm1(g * width)) / g


def _day_factors(clear: np.ndarray) -> list[np.ndarray]:
    """For each month, light of every day over that of the mean day (Bendt, Collares-Pereira and Rabl)."""
    out: list[np.ndarray] = []
    start = 0
    for k, count in zip(clear, _DAYS, strict=True):
        n = int(count)
        rank = (np.argsort(np.argsort(_order()[start : start + n])) + 0.5) / n
        start += n
        mean = min(max(float(k), 0.08), 0.8)
        high = 0.6313 + 0.267 * mean - 11.9 * (mean - 0.75) ** 8
        if high <= mean:
            out.append(np.ones(n))
            continue
        a, b = -300.0, 300.0
        for _ in range(60):
            g = (a + b) / 2
            a, b = (g, b) if _spread(g, rank, high).mean() < mean else (a, g)
        days = _spread((a + b) / 2, rank, high)
        out.append(days / days.mean())
    return out


def _walk(
    make: np.ndarray, use: np.ndarray, factors: list[np.ndarray], size: float, eta: float
) -> tuple[np.ndarray, np.ndarray]:
    """Energy bought and sold in each month, half hour after half hour; the battery passes from a day to the next."""
    root, soc = math.sqrt(eta), size / 2
    buy, sell = np.zeros(12), np.zeros(12)
    for i, days in enumerate(factors):
        for f in days:
            for net in (make[i] * f - use[i]).tolist():
                if net > 0:
                    put = min(net, (size - soc) / root)
                    soc += put * root
                    sell[i] += net - put
                else:
                    take = min(-net, soc * root)
                    soc -= take / root
                    buy[i] += -net - take
    return buy, sell


@op(
    "pv_simulation",
    (
        "latitude",
        "longitude",
        "power",
        "tilt_deg",
        "azimuth_deg",
        "losses",
        "temperature_coefficient",
        "noct",
        "albedo",
        "horizontal",
        "consumption",
        "profile",
        "battery",
        "battery_efficiency",
        "buy_price",
        "sell_price",
    ),
)
def _simulation(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    lat = need(p, "latitude", None, positive=False)
    lon = need(p, "longitude", None, positive=False)
    if abs(lat) > 90 or abs(lon) > 180:
        raise _bad(
            "latitude from -90 to 90 (north positive), longitude from -180 to 180 (east positive), in degrees.",
            '{"latitude": 45.5, "longitude": 9.5, "power": [6, "kW"]}',
        )
    sun = climate(lat, lon)
    if p.get("horizontal") is not None:
        raw = p["horizontal"]
        if not isinstance(raw, list) or len(raw) != 12:
            raise _bad("params.horizontal: 12 values in kWh/m2 a day, January first.")
        sun = (np.array([_opt({"h": v}, "h", None, 0.0) for v in raw]), sun[1], sun[2])
        if sun[0].max() > 12:
            raise _bad("params.horizontal is in kWh/m2 a day (at most about 9), not of the month.")
    if sun[0].sum() <= 0:
        raise _bad("No sunlight in the data for this place.")
    gamma = qty(p, "temperature_coefficient", None, positive=False, default=-0.0035) or 0.0
    if not -0.01 <= gamma <= 0:
        raise _bad(
            "params.temperature_coefficient is a share for each kelvin: -0.0035 for -0.35 %/K."
        )
    noct, albedo = number(p, "noct", None, 45.0), _opt(p, "albedo", None, 0.2)
    lost = _opt(p, "losses", None, 0.14)
    if lost >= 1 or albedo > 1:
        raise _bad("losses and albedo are shares: 0.14 for 14 %.")
    azimuth = qty(p, "azimuth_deg", None, positive=False, default=0.0) or 0.0
    if abs(azimuth) > 180:
        raise _bad(
            "params.azimuth_deg: 0 towards the equator (south in the northern half), west positive, up to 180."
        )

    def year(tilt: float, az: float) -> float:
        return float((_production(lat, tilt, az, sun, albedo, gamma, noct)[1].sum(1) * _DAYS).sum())

    coarse = max(range(0, 91, 10), key=lambda x: year(x, azimuth))
    best = float(
        max(range(max(coarse - 9, 0), min(coarse + 9, 90) + 1), key=lambda x: year(x, azimuth))
    )
    if p.get("tilt_deg") is not None:
        tilt = _opt(p, "tilt_deg", None, 0.0)
        if tilt > 90:
            raise _bad("params.tilt_deg from 0 (flat) to 90 (wall).")
    else:
        tilt = best
    plane, half = _production(lat, tilt, azimuth, sun, albedo, gamma, noct)
    half = half * (1 - lost)
    month = half.sum(1) * _DAYS
    each = float(month.sum())
    kw = number(p, "power", "power", 1000.0) / 1000
    out: dict[str, Any] = {
        "yearly_energy": each * kw,
        "yearly_per_kw": each,
        "monthly_energy": [float(m) * kw for m in month],
        "tilt_deg": tilt,
        "best_tilt_deg": best,
        "share_of_best": each / (year(best, 0.0) * (1 - lost)),
        "yearly_light_on_panel": float((plane * _DAYS).sum()),
        "yearly_light_horizontal": float((sun[0] * _DAYS).sum()),
        "best_day_month": _MONTHS[int(np.argmax(half.sum(1)))],
        "worst_day_month": _MONTHS[int(np.argmin(half.sum(1)))],
        "months": [
            {
                "month": _MONTHS[i],
                "energy": float(month[i]) * kw,
                "per_day": float(half[i].sum()) * kw,
                "light_horizontal_per_day": float(sun[0][i]),
                "air_temperature": float(sun[2][i]),
            }
            for i in range(12)
        ],
    }
    ctx.units = {
        "yearly_energy": "kWh",
        "yearly_per_kw": "kWh/kW",
        "monthly_energy": "kWh",
        "yearly_light_on_panel": "kWh/m2",
        "yearly_light_horizontal": "kWh/m2",
    }
    parts = [
        f"{fmt_sig(kw, 4)} kW of panels at latitude {fmt_sig(lat, 5)}, longitude {fmt_sig(lon, 5)}, tilted "
        f"{fmt_sig(tilt, 3)} deg "
        f"(best {fmt_sig(best, 3)}): about {fmt_sig(each * kw, 4)} kWh a year, {fmt_sig(each, 4)} for each kW",
        "month by month "
        + ", ".join(f"{m} {float(e) * kw:.0f}" for m, e in zip(_MONTHS, month, strict=True)),
    ]
    if p.get("consumption") is not None:
        raw = p["consumption"]
        if isinstance(raw, list):
            if len(raw) != 12:
                raise _bad("params.consumption: kWh in a year, or 12 values for the months.")
            use = np.array([_opt({"c": v}, "c", None, 0.0) for v in raw])
        else:
            use = need(p, "consumption", None) * _DAYS / 365
        if use.sum() <= 0:
            raise _bad("params.consumption must be above 0.")
        shape = p.get("profile")
        if shape is None:
            hours = np.ones(24)
        elif isinstance(shape, list) and len(shape) == 24:
            hours = np.array([_opt({"h": v}, "h", None, 0.0) for v in shape])
            if hours.sum() <= 0:
                raise _bad("params.profile must have some consumption.")
        else:
            raise _bad(
                "params.profile: 24 values, the weight of each hour of the day from midnight."
            )
        halves = np.repeat(hours / hours.sum() / 2, 2)
        size, eta = _opt(p, "battery", None, 0.0), share(p, "battery_efficiency", 0.9)
        factors = _day_factors(sun[0] / np.maximum(_outside(lat), 1e-6))
        buy, sell = _walk(half * kw, (use / _DAYS)[:, None] * halves, factors, size, eta)
        for i, row in enumerate(out["months"]):
            row |= {
                "consumption": float(use[i]),
                "from_grid": float(buy[i]),
                "to_grid": float(sell[i]),
            }
        used = float(use.sum())
        out |= {
            "consumption": used,
            "from_grid": float(buy.sum()),
            "to_grid": float(sell.sum()),
            "self_sufficiency": 1 - float(buy.sum()) / used,
            "power_for_the_year": used / each * 1000,
            "power_for_worst_month": float((use / month).max()) * 1000,
        }
        ctx.units |= {
            "consumption": "kWh",
            "from_grid": "kWh",
            "to_grid": "kWh",
            "power_for_the_year": "W",
            "power_for_worst_month": "W",
        }
        parts += [
            f"of {fmt_sig(used, 5)} kWh used, {fmt_sig(100 * out['self_sufficiency'], 3)} % from the panels"
            + (f" with a battery of {fmt_sig(size, 4)} kWh" if size else " without a battery")
            + f", {fmt_sig(out['from_grid'], 4)} kWh from the grid and {fmt_sig(out['to_grid'], 4)} to the grid",
            f"{fmt_sig(out['power_for_the_year'] / 1e3, 4)} kW make in a year as much as is used, "
            f"{fmt_sig(out['power_for_worst_month'] / 1e3, 4)} kW also in the worst month",
        ]
        if p.get("buy_price") is not None:
            price = need(p, "buy_price", None)
            out["yearly_saving"] = (used - out["from_grid"]) * price + out["to_grid"] * _opt(
                p, "sell_price", None, 0.0
            )
            parts.append(f"saving {fmt_sig(out['yearly_saving'], 4)} a year")
        ctx.warn(
            "Clear and cloudy days follow a statistical distribution, not a real year. The hours of the consumption decide "
            "the share from the panels: give the 24 values of profile if they are known."
        )
    ctx.formula = (
        "E = sum over the hours of (light on the tilted panel, Hay and Davies) x glass x (1 + g (Tc - 25)) x (1 - losses); "
        "climate of NASA POWER, one degree"
    )
    ctx.formatted = sentence(parts)
    ctx.warn(
        "Mean climate of cells of about 100 km: shadows, mountains, fog of a valley and snow are not seen. A single year "
        "changes by about 5 to 10 %. For a contract compare it with PVGIS or with a survey of the site."
    )
    return out
