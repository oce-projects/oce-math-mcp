"""Photovoltaic production from the coordinates (D176)."""

from __future__ import annotations

import math
import re
from typing import Any

import numpy as np
import pytest

from oce_math_mcp.tools import eng_sun
from tests.conftest import call, ok


def run(**p: Any) -> dict[str, Any]:
    return ok("eng_calc", operation="pv_simulation", params=p)


def refused(match: str, **p: Any) -> None:
    r = call("eng_calc", operation="pv_simulation", params=p)
    assert not r["ok"] and re.search(match, r["error"]["message"]), r


MILAN: dict[str, Any] = {"latitude": 45.46, "longitude": 9.19}


def test_climate_is_that_of_the_nasa_service() -> None:
    """Values of the POWER climatology service for 45.5 N, 9.5 E, read on 2026-12-30: kWh/m2 a day and C."""
    sun, diffuse, air = eng_sun.climate(45.5, 9.5)
    want = [1.477, 2.274, 3.54, 4.564, 5.570, 6.429, 6.574, 5.554, 4.151, 2.499, 1.470, 1.211]
    assert sun == pytest.approx(want, abs=0.05)
    cloud = [0.671, 0.989, 1.481, 2.018, 2.529, 2.653, 2.428, 2.149, 1.691, 1.172, 0.685, 0.531]
    assert sun * diffuse == pytest.approx(cloud, abs=0.1)
    assert air == pytest.approx(
        [2.74, 4.36, 8.59, 12.85, 17.17, 21.69, 24.07, 23.67, 19.05, 13.92, 8.31, 3.6], abs=1
    )


@pytest.mark.parametrize(
    ("lat", "lon", "low", "high"),
    [
        (45.46, 9.19, 1245, 1420),
        (41.9, 12.5, 1490, 1557),
        (40.42, -3.70, 1549, 1631),
        (52.52, 13.40, 1014, 1061),
    ],
)
def test_production_against_published_simulations(
    lat: float, lon: float, low: float, high: float
) -> None:
    """Milan, Rome, Madrid, Berlin: ranges published by users of PVGIS (best tilt, 14 % of losses), within 3 %."""
    r = run(latitude=lat, longitude=lon)
    assert 0.97 * low <= r["yearly_per_kw"] <= 1.03 * high
    assert 30 <= r["best_tilt_deg"] <= 42


def test_directions_and_hemispheres() -> None:
    south = run(**MILAN, tilt_deg=30)
    east, west, north = (
        run(**MILAN, tilt_deg=30, azimuth_deg=a)["yearly_per_kw"] for a in (-90, 90, 180)
    )
    assert east == pytest.approx(west, rel=1e-9) and north < east < south["yearly_per_kw"]
    assert south["share_of_best"] < 1 and run(**MILAN)["share_of_best"] == pytest.approx(1)
    flat = run(**MILAN, tilt_deg=0)
    assert flat["yearly_light_on_panel"] == pytest.approx(flat["yearly_light_horizontal"], rel=0.01)
    assert south["best_day_month"] in {"Jun", "Jul"} and south["worst_day_month"] == "Dec"
    sydney = run(latitude=-33.87, longitude=151.2)
    assert sydney["worst_day_month"] == "Jun" and 25 <= sydney["best_tilt_deg"] <= 36
    assert run(latitude=1.35, longitude=103.8)["best_tilt_deg"] <= 5
    assert run(latitude=0, longitude=180)["yearly_per_kw"] == pytest.approx(
        run(latitude=0, longitude=-180)["yearly_per_kw"]
    )


def test_power_losses_and_temperature() -> None:
    a, b = run(**MILAN, tilt_deg=30), run(**MILAN, tilt_deg=30, power=[6, "kW"], losses=0)
    assert b["yearly_energy"] == pytest.approx(6 * a["yearly_energy"] / 0.86)
    assert (
        b["yearly_energy"]
        == pytest.approx(sum(m["energy"] for m in b["months"]))
        == pytest.approx(sum(b["monthly_energy"]))
    )
    assert b["months"][0]["per_day"] == pytest.approx(b["months"][0]["energy"] / 31)
    cold = run(**MILAN, tilt_deg=30, temperature_coefficient=0)
    assert 0.9 < a["yearly_energy"] / cold["yearly_energy"] < 1
    dark = run(**MILAN, tilt_deg=30, horizontal=[2.0] * 12)
    assert dark["yearly_light_horizontal"] == pytest.approx(730)


def test_house_without_battery_balances() -> None:
    r = run(**MILAN, power=[6, "kW"], consumption=4000)
    assert r["yearly_energy"] - r["to_grid"] == pytest.approx(4000 - r["from_grid"], rel=0.005)
    assert r["self_sufficiency"] == pytest.approx(1 - r["from_grid"] / 4000)
    assert sum(m["from_grid"] for m in r["months"]) == pytest.approx(r["from_grid"])
    assert r["power_for_the_year"] == pytest.approx(4000 / r["yearly_per_kw"] * 1000)
    worst = max(m["consumption"] / m["energy"] * 6000 for m in r["months"])
    assert r["power_for_worst_month"] == pytest.approx(worst)
    day = run(
        **MILAN,
        power=[6, "kW"],
        consumption=4000,
        profile=[0] * 9 + [1] * 7 + [0] * 8,
        buy_price=0.3,
        sell_price=0.1,
    )
    assert day["self_sufficiency"] > r["self_sufficiency"]
    assert day["yearly_saving"] == pytest.approx(
        0.3 * (4000 - day["from_grid"]) + 0.1 * day["to_grid"]
    )
    months = run(
        **MILAN,
        power=[6, "kW"],
        consumption=[4000 * d / 365 for d in (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)],
    )
    assert months["from_grid"] == pytest.approx(r["from_grid"])


def test_a_battery_helps_and_loses_energy() -> None:
    p = {**MILAN, "power": [6, "kW"], "consumption": 4000}
    none, ten, big = (run(**p, battery=b) for b in (0, 10, 1000))
    assert none["self_sufficiency"] < ten["self_sufficiency"] < big["self_sufficiency"] <= 1
    passed = ten["yearly_energy"] - ten["to_grid"] - (4000 - ten["from_grid"])
    assert 0 < passed < 0.1 * 4000  # what the battery wastes
    ideal = run(**p, battery=10, battery_efficiency=1)
    assert ideal["yearly_energy"] - ideal["to_grid"] == pytest.approx(
        4000 - ideal["from_grid"], abs=11
    )


def test_days_are_clear_and_cloudy_with_the_right_mean() -> None:
    for days in eng_sun._day_factors(np.array([0.3, 0.45, 0.6, 0.7] * 3)):  # pyright: ignore[reportPrivateUsage]
        assert days.mean() == pytest.approx(1) and days.min() > 0 and days.max() / days.min() > 2
    walk = eng_sun._walk  # pyright: ignore[reportPrivateUsage]
    one = [np.array([1.0])] + [np.array([])] * 11
    make, use = np.zeros((12, 2)), np.zeros((12, 2))
    make[0], use[0] = [5, 0], [0, 4]
    buy, sell = walk(
        make, use, one, 4.0, 0.81
    )  # starts half full: 2 kWh stored, 2 of room, root 0.9
    assert sell[0] == pytest.approx(5 - 2 / 0.9) and buy[0] == pytest.approx(4 - 4 * 0.9)


def test_pole_and_refusals() -> None:
    assert math.isfinite(run(latitude=78.2, longitude=15.6)["yearly_energy"])
    refused("latitude from -90", latitude=95, longitude=9)
    refused("longitude", latitude=45, longitude=200)
    refused("longitude", latitude=45)
    refused("12 values in kWh/m2", **MILAN, horizontal=[1, 2])
    refused("not of the month", **MILAN, horizontal=[100] * 12)
    refused("shares", **MILAN, losses=14)
    refused("share for each kelvin", **MILAN, temperature_coefficient=-0.35)
    refused("0 towards the equator", **MILAN, azimuth_deg=190)
    refused("from 0 .flat.", **MILAN, tilt_deg=100)
    refused("24 values", **MILAN, consumption=4000, profile=[1, 2])
    refused("12 values for the months", **MILAN, consumption=[1, 2])


# ---------------------------------------------------------------- a second calculation, written in another way


def second_way(
    lat: float,
    tilt: float,
    az: float,
    h: float,
    fd: float,
    air: float,
    day: int,
    gamma: float = -0.0035,
) -> tuple[float, list[float]]:
    """Light on the plane and production of a day for 1 kW, half hour by half hour, with vectors in space and no arrays.

    Axes: up, north, east. The direction of the panel is given from the equator, positive to the west.
    """
    dec = math.radians(23.45 * math.sin(math.radians(360 * (284 + day) / 365)))
    la = math.radians(lat)
    to_equator = -1.0 if lat >= 0 else 1.0  # along the north axis
    t, a = math.radians(tilt), math.radians(az)
    normal = (math.cos(t), math.sin(t) * math.cos(a) * to_equator, -math.sin(t) * math.sin(a))
    suns = []
    for i in range(48):
        w = math.radians(15 * ((i + 0.5) / 2 - 12))
        sun = (math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(w),
               math.cos(la) * math.sin(dec) - math.sin(la) * math.cos(dec) * math.cos(w),
               -math.cos(dec) * math.sin(w))  # fmt: skip
        suns.append((w, sun))
    sunset = math.acos(min(1, max(-1, -math.tan(la) * math.tan(dec))))
    a1 = 0.409 + 0.5016 * math.sin(sunset - math.pi / 3)
    b1 = 0.6609 - 0.4767 * math.sin(sunset - math.pi / 3)
    lit = [max(s[0], 0) for _, s in suns]
    shape = [max(a1 + b1 * math.cos(w), 0) * x for (w, _), x in zip(suns, lit, strict=True)]
    if not sum(shape):
        return 0.0, [0.0]  # the polar night
    solar = 1.367 * (1 + 0.033 * math.cos(math.radians(360 * day / 365)))
    light, power = 0.0, []
    for (_, s), x, y in zip(suns, lit, shape, strict=True):
        total = h * y / sum(shape)
        diffuse = min(h * fd * x / sum(lit), total)
        cos_in = max(sum(m * n for m, n in zip(s, normal, strict=True)), 0) if s[0] > 0 else 0.0
        rb = min(cos_in / max(s[0], 0.05), 12)
        clear = min((total - diffuse) / max(solar * x / 2, 1e-6), 1)
        direct = (total - diffuse + diffuse * clear) * rb
        rest = diffuse * (1 - clear) * (1 + math.cos(t)) / 2 + total * 0.2 * (1 - math.cos(t)) / 2
        light += direct + rest
        good = direct * min(max(1 - 0.05 * (1 / max(cos_in, 0.05) - 1), 0), 1) + 0.95 * rest
        cell = air + 3 + 25 / 0.8 * (2 * good)
        power.append(good * (1 + gamma * (cell - 25)))
    return light, power


DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
MEAN = (17, 47, 75, 105, 135, 162, 198, 228, 258, 288, 318, 344)


@pytest.mark.parametrize(
    ("lat", "lon", "tilt", "az"),
    [
        (45.46, 9.19, 35, 0),
        (52.5, 13.4, 60, 70),
        (-33.87, 151.2, 25, -50),
        (68.0, 20.0, 45, 10),
        (5.0, 100.0, 10, 180),
    ],
)
def test_two_ways_give_the_same_energy(lat: float, lon: float, tilt: float, az: float) -> None:
    sun, fd, air = eng_sun.climate(lat, lon)
    r = run(latitude=lat, longitude=lon, tilt_deg=tilt, azimuth_deg=az, losses=0)
    whole = 0.0
    for i in range(12):
        light, power = second_way(
            lat, tilt, az, float(sun[i]), float(fd[i]), float(air[i]), MEAN[i]
        )
        assert r["months"][i]["per_day"] == pytest.approx(sum(power), rel=1e-9), i
        whole += light * DAYS[i]
    assert r["yearly_light_on_panel"] == pytest.approx(whole)


def test_light_outside_the_atmosphere() -> None:
    """Example of Duffie and Beckman: 43 N, 15 April, 33.8 MJ/m2; and a plain sum over the day for other places."""
    assert eng_sun._outside(43)[3] * 3.6 == pytest.approx(33.8, abs=0.1)  # pyright: ignore[reportPrivateUsage]
    for lat in (-40.0, 10.0, 66.0):
        for i, day in enumerate(MEAN):
            dec, la = (
                math.radians(23.45 * math.sin(math.radians(360 * (284 + day) / 365))),
                math.radians(lat),
            )
            n = 20000
            up = sum(
                max(
                    math.sin(la) * math.sin(dec)
                    + math.cos(la) * math.cos(dec) * math.cos(2 * math.pi * (k + 0.5) / n),
                    0,
                )
                for k in range(n)
            )
            want = 1.367 * (1 + 0.033 * math.cos(math.radians(360 * day / 365))) * up * 24 / n
            assert eng_sun._outside(lat)[i] == pytest.approx(want, rel=1e-4)  # pyright: ignore[reportPrivateUsage]


def test_the_best_tilt_is_the_best_of_all() -> None:
    for lat, lon, az in ((45.46, 9.19, 0), (45.46, 9.19, 80), (-33.87, 151.2, 0), (60.0, 25.0, 0)):
        each = [
            run(latitude=lat, longitude=lon, azimuth_deg=az, tilt_deg=t)["yearly_per_kw"]
            for t in range(91)
        ]
        assert run(latitude=lat, longitude=lon, azimuth_deg=az)["best_tilt_deg"] == each.index(
            max(each)
        )


def test_climate_between_the_cells() -> None:
    maps = eng_sun._maps()  # pyright: ignore[reportPrivateUsage]
    at = lambda lat, lon: maps[:, :, int(lat + 89.5), int(lon + 179.5)].astype(float)  # noqa: E731
    sun, fd, air = eng_sun.climate(45.75, 9.9)  # a quarter of the way to the north, 0.4 to the east
    mix = 0.75 * (0.6 * at(45.5, 9.5) + 0.4 * at(45.5, 10.5)) + 0.25 * (
        0.6 * at(46.5, 9.5) + 0.4 * at(46.5, 10.5)
    )
    assert (
        sun == pytest.approx(mix[0] * 0.024)
        and fd == pytest.approx(mix[1] / 100)
        and air == pytest.approx(mix[2])
    )
    east, west = eng_sun.climate(0.5, 179.9)[0], eng_sun.climate(0.5, -179.9)[0]
    assert east == pytest.approx(
        0.6 * maps[0, :, 90, 359] * 0.024 + 0.4 * maps[0, :, 90, 0] * 0.024
    )
    assert west == pytest.approx(
        0.4 * maps[0, :, 90, 359] * 0.024 + 0.6 * maps[0, :, 90, 0] * 0.024
    )


def test_distribution_of_the_days() -> None:
    """The share of the days below a clearness is (exp(g Kmin) - exp(g K)) / (exp(g Kmin) - exp(g Kmax)) (Bendt)."""
    rank = np.linspace(0.01, 0.99, 50)
    for g in (-8.0, 3.0, 1e-9):
        k = eng_sun._spread(g, rank, 0.7)  # pyright: ignore[reportPrivateUsage]
        back = (
            (math.exp(g * 0.05) - np.exp(g * k)) / (math.exp(g * 0.05) - math.exp(g * 0.7))
            if abs(g) > 1e-6
            else (k - 0.05) / 0.65
        )
        assert back == pytest.approx(rank)
    clear = 0.45
    top = 0.6313 + 0.267 * clear - 11.9 * (clear - 0.75) ** 8
    january = eng_sun._day_factors(np.full(12, clear))[0] * clear  # pyright: ignore[reportPrivateUsage]
    assert 0.05 < january.min() < 0.12 and 0.97 * top < january.max() < top
    walk = eng_sun._order()  # pyright: ignore[reportPrivateUsage]
    assert 0.2 < np.corrcoef(walk[1:], walk[:-1])[0, 1] < 0.4


def test_battery_step_by_step_and_text() -> None:
    walk = eng_sun._walk  # pyright: ignore[reportPrivateUsage]
    one = [np.array([1.0, 0.5])] + [np.array([])] * 11
    make, use = np.zeros((12, 3)), np.zeros((12, 3))
    make[0], use[0] = [4, 0, 0], [0, 1, 1]
    buy, sell = walk(make, use, one, 10.0, 0.81)
    # 5 + 3.6 = 8.6, then 1 / 0.9 twice, + 1.8, twice again: never empty nor full
    assert buy[0] == 0 and sell[0] == 0
    small = walk(make, use, one, 2.0, 0.81)
    # 1 kWh stored: 1 / 0.9 more to fill, 2 kWh give 1.8; the second day 2 come, 2 / 0.9 would fit
    assert small[1][0] == pytest.approx(4 - 1 / 0.9) and small[0][0] == pytest.approx(
        0.2 + 2 - 2 * 0.9 * 0.9
    )
    r = call("eng_calc", operation="pv_simulation", params=MILAN | {"power": [6, "kW"]})
    for m in r["result"]["months"]:
        assert f"{m['month']} {m['energy']:.0f}" in r["formatted"]
