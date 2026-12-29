"""eng_calc: surveying and maps, level 44 (D158).

Distances on the ellipsoid WGS84 with the inverse formula of Vincenty (1975); rhumb line with the isometric latitude;
UTM with the Krueger series to the sixth order in the third flattening (Karney 2011), accurate below a millimetre
inside a zone; closed traverse with the compass (Bowditch) rule; volumes by average end areas and by a grid; ISA
atmosphere for pressure and altitude; tide by the sum of its harmonic constituents.
"""

from __future__ import annotations

import itertools
import math
from typing import Any

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import celsius, choice, fmt_sig, need, qty
from .eng_design import number, op, table
from .eng_llm import _bad

_A, _F = 6378137.0, 1 / 298.257223563
_E = math.sqrt(_F * (2 - _F))


def _point(p: dict[str, Any], key: str) -> tuple[float, float]:
    raw = p.get(key)
    if not isinstance(raw, list) or len(raw) != 2:
        raise _bad(
            f"params.{key}: [latitude, longitude] in decimal degrees, north and east positive.",
            f'{{"{key}": [45.464, 9.19]}}',
        )
    lat, lon = (need({key: v}, key, None, positive=False) for v in raw)
    if abs(lat) > 90 or abs(lon) > 360:
        raise _bad(f"params.{key}: latitude from -90 to 90, longitude from -180 to 180.")
    return math.radians(lat), math.radians(lon)


def _vincenty(p1: tuple[float, float], p2: tuple[float, float]) -> tuple[float, float, float]:
    b = _A * (1 - _F)
    u1, u2 = (math.atan((1 - _F) * math.tan(x[0])) for x in (p1, p2))
    big = math.remainder(p2[1] - p1[1], 2 * math.pi)
    su1, cu1, su2, cu2 = math.sin(u1), math.cos(u1), math.sin(u2), math.cos(u2)
    lam = big
    for _ in range(1000):
        sl, cl = math.sin(lam), math.cos(lam)
        ss = math.hypot(cu2 * sl, cu1 * su2 - su1 * cu2 * cl)
        if ss == 0:
            return 0.0, 0.0, 0.0
        cs = su1 * su2 + cu1 * cu2 * cl
        sig = math.atan2(ss, cs)
        sa = cu1 * cu2 * sl / ss
        c2 = 1 - sa * sa
        cm = cs - 2 * su1 * su2 / c2 if c2 > 1e-15 else 0.0
        c = _F / 16 * c2 * (4 + _F * (4 - 3 * c2))
        new = big + (1 - c) * _F * sa * (sig + c * ss * (cm + c * cs * (2 * cm * cm - 1)))
        if abs(new - lam) < 1e-13:
            lam = new
            break
        lam = new
    else:
        raise ToolError(
            "MATH_ERROR",
            "Points almost opposite on the Earth: this method does not converge there.",
        )
    usq = c2 * (_A * _A - b * b) / (b * b)
    a_ = 1 + usq / 16384 * (4096 + usq * (-768 + usq * (320 - 175 * usq)))
    b_ = usq / 1024 * (256 + usq * (-128 + usq * (74 - 47 * usq)))
    ds = (
        b_
        * ss
        * (
            cm
            + b_
            / 4
            * (cs * (2 * cm * cm - 1) - b_ / 6 * cm * (4 * ss * ss - 3) * (4 * cm * cm - 3))
        )
    )
    a1 = math.atan2(cu2 * math.sin(lam), cu1 * su2 - su1 * cu2 * math.cos(lam))
    a2 = math.atan2(cu1 * math.sin(lam), -su1 * cu2 + cu1 * su2 * math.cos(lam))
    return b * a_ * (sig - ds), math.degrees(a1) % 360, math.degrees(a2) % 360


def _isometric(lat: float) -> float:
    s = math.sin(lat)
    return math.atanh(s) - _E * math.atanh(_E * s)


def _meridian(lat: float) -> float:
    """Length of the meridian from the equator (series in the third flattening)."""
    n = _F / (2 - _F)
    c = (
        1 + n * n / 4 + n**4 / 64,
        -3 * n / 2 + 3 * n**3 / 16,
        15 * n * n / 16 - 15 * n**4 / 64,
        -35 * n**3 / 48,
        315 * n**4 / 512,
    )
    return (
        _A / (1 + n) * (c[0] * lat + math.fsum(c[k] * math.sin(2 * k * lat) for k in range(1, 5)))
    )


@op("geodesic", ("from", "to", "speed", "waypoints"))
def _geodesic(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("waypoints") is not None:
        raw = p["waypoints"]
        if not isinstance(raw, list) or not 2 <= len(raw) <= 500:
            raise _bad("params.waypoints: a list of [latitude, longitude].")
        pts = [_point({"waypoints": q}, "waypoints") for q in raw]
    else:
        pts = [_point(p, "from"), _point(p, "to")]
    legs = [_vincenty(a, b) for a, b in itertools.pairwise(pts)]
    total = math.fsum(d for d, _, _ in legs)
    out: dict[str, Any] = {
        "distance": total,
        "nautical_miles": total / 1852,
        "initial_bearing_deg": legs[0][1],
        "final_bearing_deg": legs[-1][2],
    }
    text = (
        f"{fmt_sig(total / 1000, 7)} km ({fmt_sig(total / 1852, 6)} nautical miles), initial course "
        f"{fmt_sig(legs[0][1], 5)} deg"
    )
    if len(legs) == 1:
        (la1, lo1), (la2, lo2) = pts
        dl = math.remainder(lo2 - lo1, 2 * math.pi)
        if max(abs(la1), abs(la2)) < math.radians(89.99):
            dq = _isometric(la2) - _isometric(la1)
            course = math.atan2(dl, dq)
            if abs(la2 - la1) > 1e-9:
                rhumb = abs((_meridian(la2) - _meridian(la1)) / math.cos(course))
            else:
                rhumb = _A * math.cos(la1) / math.sqrt(1 - (_E * math.sin(la1)) ** 2) * abs(dl)
            out |= {"rhumb_distance": rhumb, "rhumb_bearing_deg": math.degrees(course) % 360}
            text += (
                f"; with a constant course {fmt_sig(out['rhumb_bearing_deg'], 5)} deg: "
                f"{fmt_sig(rhumb / 1000, 7)} km"
            )
    else:
        out["legs"] = [[d, a] for d, a, _ in legs]
    v = qty(p, "speed", "velocity", need=False)
    if v is not None:
        out["hours"] = total / v / 3600
        text += f"; {fmt_sig(out['hours'], 4)} h"
    ctx.units = {"distance": "m", "rhumb_distance": "m", "hours": "h"}
    ctx.formula = (
        "Vincenty inverse formula on WGS84; constant course (rhumb line) from the isometric latitude; 1 "
        "nautical mile = 1852 m"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "True courses: the compass also has magnetic variation and deviation; at sea add current, wind "
        "and depths from the chart."
    )
    return out


def _krueger() -> tuple[float, tuple[float, ...], tuple[float, ...]]:
    n = _F / (2 - _F)
    a = _A / (1 + n) * (1 + n**2 / 4 + n**4 / 64 + n**6 / 256)
    fwd = (
        n / 2
        - 2 * n**2 / 3
        + 5 * n**3 / 16
        + 41 * n**4 / 180
        - 127 * n**5 / 288
        + 7891 * n**6 / 37800,
        13 * n**2 / 48
        - 3 * n**3 / 5
        + 557 * n**4 / 1440
        + 281 * n**5 / 630
        - 1983433 * n**6 / 1935360,
        61 * n**3 / 240 - 103 * n**4 / 140 + 15061 * n**5 / 26880 + 167603 * n**6 / 181440,
        49561 * n**4 / 161280 - 179 * n**5 / 168 + 6601661 * n**6 / 7257600,
        34729 * n**5 / 80640 - 3418889 * n**6 / 1995840,
        212378941 * n**6 / 319334400,
    )
    back = (
        n / 2
        - 2 * n**2 / 3
        + 37 * n**3 / 96
        - n**4 / 360
        - 81 * n**5 / 512
        + 96199 * n**6 / 604800,
        n**2 / 48 + n**3 / 15 - 437 * n**4 / 1440 + 46 * n**5 / 105 - 1118711 * n**6 / 3870720,
        17 * n**3 / 480 - 37 * n**4 / 840 - 209 * n**5 / 4480 + 5569 * n**6 / 90720,
        4397 * n**4 / 161280 - 11 * n**5 / 504 - 830251 * n**6 / 7257600,
        4583 * n**5 / 161280 - 108847 * n**6 / 3991680,
        20648693 * n**6 / 638668800,
    )
    return a, fwd, back


@op("map_projection", ("point", "zone", "easting", "northing", "hemisphere"))
def _utm(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    a, fwd, back = _krueger()
    k0 = 0.9996
    ctx.formula = (
        "UTM on WGS84: Krueger series to n^6, scale 0.9996, false easting 500 km, false northing 10,000 "
        "km in the south"
    )
    if p.get("point") is not None:
        lat, lon = _point(p, "point")
        deg = math.degrees(math.remainder(lon, 2 * math.pi))
        if not -80 <= math.degrees(lat) <= 84:
            raise _bad("UTM goes from latitude -80 to 84.")
        zone = int(number(p, "zone", None, float(min(60, math.floor((deg + 180) / 6) + 1))))
        if not 1 <= zone <= 60:
            raise _bad("params.zone is a whole number from 1 to 60.")
        dl = math.remainder(lon - math.radians(6 * zone - 183), 2 * math.pi)
        if abs(dl) > math.radians(12):
            raise _bad("The point is too far from this zone.")
        t = math.sinh(_isometric(lat))
        xi, eta = (
            math.atan2(t, math.cos(dl)),
            math.asinh(math.sin(dl) / math.hypot(t, math.cos(dl))),
        )
        x = eta + math.fsum(
            c * math.cos(2 * j * xi) * math.sinh(2 * j * eta) for j, c in enumerate(fwd, 1)
        )
        y = xi + math.fsum(
            c * math.sin(2 * j * xi) * math.cosh(2 * j * eta) for j, c in enumerate(fwd, 1)
        )
        south = lat < 0
        out: dict[str, Any] = {
            "zone": zone,
            "hemisphere": "south" if south else "north",
            "easting": 500000 + k0 * a * x,
            "northing": k0 * a * y + (1e7 if south else 0),
            "epsg": (32700 if south else 32600) + zone,
        }
        ctx.formatted = (
            f"UTM zone {zone} {out['hemisphere']} (EPSG:{out['epsg']}): E {out['easting']:.3f} m, N "
            f"{out['northing']:.3f} m."
        )
        ctx.units = {"easting": "m", "northing": "m"}
    else:
        zone, south = (
            int(need(p, "zone", None)),
            choice(p, "hemisphere", ("north", "south"), "north") == "south",
        )
        if not 1 <= zone <= 60:
            raise _bad("params.zone is a whole number from 1 to 60.")
        x = (need(p, "easting", "length") - 500000) / (k0 * a)
        y = (need(p, "northing", "length", positive=False) - (1e7 if south else 0)) / (k0 * a)
        if abs(x) > 0.2 or abs(y) > math.pi / 2:
            raise _bad("Easting or northing outside the zone.")
        eta = x - math.fsum(
            c * math.cos(2 * j * y) * math.sinh(2 * j * x) for j, c in enumerate(back, 1)
        )
        xi = y - math.fsum(
            c * math.sin(2 * j * y) * math.cosh(2 * j * x) for j, c in enumerate(back, 1)
        )
        target = math.asinh(math.sin(xi) / math.hypot(math.sinh(eta), math.cos(xi)))
        lat = math.asin(math.tanh(target))
        for _ in range(12):
            lat = math.asin(math.tanh(target + _E * math.atanh(_E * math.sin(lat))))
        lon = math.radians(6 * zone - 183) + math.atan2(math.sinh(eta), math.cos(xi))
        out = {
            "latitude": math.degrees(lat),
            "longitude": math.degrees(math.remainder(lon, 2 * math.pi)),
        }
        ctx.formatted = f"Latitude {out['latitude']:.8f}, longitude {out['longitude']:.8f} degrees."
    ctx.warn(
        "WGS84. Older maps and land registries use other datums, up to hundreds of metres away: they "
        "need their own transformation."
    )
    return out


@op("traverse", ("legs", "start", "end", "angle_unit"))
def _traverse(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rows = table(
        p, "legs", ("length", None), '{"legs": [[100, 0], [80, 90], [100, 180], [80, 270]]}'
    )
    full = {"deg": 360.0, "gon": 400.0}[choice(p, "angle_unit", ("deg", "gon"), "deg")]

    def place(key: str, default: list[float]) -> list[float]:
        raw = p.get(key, default)
        if not isinstance(raw, list) or len(raw) != 2:
            raise _bad(f"params.{key}: [east, north] in m.")
        return [need({key: v}, key, "length", positive=False) for v in raw]

    start = place("start", [0.0, 0.0])
    end = place("end", start)
    d = [
        (s * math.sin(2 * math.pi * a / full), s * math.cos(2 * math.pi * a / full))
        for s, a in rows
    ]
    total = math.fsum(s for s, _ in rows)
    ex, ey = (
        start[0] + math.fsum(x for x, _ in d) - end[0],
        start[1] + math.fsum(y for _, y in d) - end[1],
    )
    pts, x, y = [list(start)], start[0], start[1]
    for (s, _), (dx, dy) in zip(rows, d, strict=True):
        x += dx - ex * s / total
        y += dy - ey * s / total
        pts.append([x, y])
    miss = math.hypot(ex, ey)
    out: dict[str, Any] = {
        "misclosure": miss,
        "misclosure_east": ex,
        "misclosure_north": ey,
        "length": total,
        "precision": total / miss if miss > 1e-9 * total else None,
        "points": pts,
    }
    text = f"Misclosure {fmt_sig(miss)} m over {fmt_sig(total)} m"
    if out["precision"]:
        text += f" (1:{out['precision']:.0f})"
    if end == start and len(rows) > 2:
        area = abs(math.fsum(a[0] * b[1] - b[0] * a[1] for a, b in itertools.pairwise(pts))) / 2
        out["area"] = area
        text += f"; area {fmt_sig(area, 7)} m2 after the adjustment"
    ctx.units = {
        "misclosure": "m",
        "misclosure_east": "m",
        "misclosure_north": "m",
        "length": "m",
        "area": "m2",
    }
    ctx.formula = (
        "dE = s sin(azimuth), dN = s cos(azimuth), azimuth from north, clockwise; the misclosure is "
        "shared in proportion to the lengths (compass rule)"
    )
    ctx.formatted = text + "."
    return out


@op("earthwork", ("sections", "grid", "cell_x", "cell_y", "level", "swell", "truck_volume"))
def _earthwork(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("sections") is not None:
        rows = table(
            p,
            "sections",
            ("length", "area", "area"),
            '{"sections": [[0, 12, 0], [20, 8, 3], [40, 0, 10]]}',
        )
        if any(b[0] <= a[0] for a, b in itertools.pairwise(rows)) or len(rows) < 2:
            raise _bad("params.sections: [distance, cut area, fill area] with growing distances.")
        cut, fill = (
            math.fsum((b[0] - a[0]) * (a[k] + b[k]) / 2 for a, b in itertools.pairwise(rows))
            for k in (1, 2)
        )
        ctx.formula = "V = sum(d (A1 + A2) / 2) (average end areas)"
    else:
        raw = p.get("grid")
        if (
            not isinstance(raw, list)
            or len(raw) < 2
            or not all(isinstance(r, list) and len(r) == len(raw[0]) >= 2 for r in raw)
        ):
            raise _bad(
                "params.grid: rows of ground heights at the corners of equal cells, with cell_x, cell_y and level."
            )
        z = [[need({"grid": v}, "grid", "length", positive=False) for v in r] for r in raw]
        if sum(map(len, z)) > 40_000:
            raise _bad("params.grid: at most 40,000 heights.")
        cell, level = (
            need(p, "cell_x", "length") * need(p, "cell_y", "length"),
            need(p, "level", "length", positive=False),
        )
        cut = fill = 0.0
        for i in range(len(z) - 1):
            for j in range(len(z[0]) - 1):
                h = [z[a][b] - level for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
                up, down = math.fsum(max(v, 0.0) for v in h), math.fsum(max(-v, 0.0) for v in h)
                if up + down:
                    cut += cell / 4 * up * up / (up + down)
                    fill += cell / 4 * down * down / (up + down)
        ctx.formula = "four-point method on each cell: cut = A/4 (sum h+)^2 / sum|h|, fill = A/4 (sum h-)^2 / sum|h|"
    swell = number(p, "swell", None, 1.25)
    out: dict[str, Any] = {"cut": cut, "fill": fill, "net": cut - fill, "loose_volume": cut * swell}
    text = (
        f"Cut {fmt_sig(cut, 6)} m3, fill {fmt_sig(fill, 6)} m3, "
        f"{'left over' if cut >= fill else 'missing'} {fmt_sig(abs(cut - fill), 6)} m3"
    )
    if p.get("truck_volume") is not None:
        out["trucks"] = math.ceil(
            max(cut - fill, 0.0) * swell / need(p, "truck_volume", "volume") - 1e-9
        )
        text += f"; {out['trucks']} truck loads (swell {fmt_sig(swell, 4)})"
    ctx.units = {k: "m3" for k in ("cut", "fill", "net", "loose_volume")}
    ctx.formatted = text + "."
    return out


@op("weighted_area", ("rooms", "price_per_area"))
def _area(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("rooms")
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 200
        or not all(isinstance(r, list) and len(r) == 3 for r in raw)
    ):
        raise _bad(
            "params.rooms: [[name, area, weight], ...].",
            '{"rooms": [["flat", 82, 1], ["balcony", 9, 0.3], ["cellar", 6, 0.25]]}',
        )
    rows = [
        [str(n), need({"area": a}, "area", "area") * need({"weight": w}, "weight", None)]
        for n, a, w in raw
    ]
    total = math.fsum(r[1] for r in rows)
    out: dict[str, Any] = {
        "weighted_area": total,
        "real_area": math.fsum(need({"area": a}, "area", "area") for _, a, _ in raw),
        "rows": rows,
    }
    text = f"Weighted area {fmt_sig(total, 6)} m2 ({fmt_sig(out['real_area'], 6)} m2 real)"
    if p.get("price_per_area") is not None:
        out["value"] = total * need(p, "price_per_area", None)
        text += f"; value {out['value']:,.0f}"
    ctx.units = {"weighted_area": "m2", "real_area": "m2"}
    ctx.formula = "sum(area x weight); the weights come from the local rule or market"
    ctx.formatted = text + "."
    return out


@op("standard_atmosphere", ("altitude", "pressure", "sea_level_pressure", "temperature"))
def _isa(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    p0 = number(p, "sea_level_pressure", "pressure", 101325.0)
    t0, lapse, g, r = 288.15, 0.0065, 9.80665, 287.05287
    k = g / (r * lapse)
    if (p.get("altitude") is None) == (p.get("pressure") is None):
        raise _bad("Give altitude or pressure.")
    if p.get("altitude") is not None:
        h = need(p, "altitude", "length", positive=False)
        if not -1000 <= h <= 11000:
            raise _bad("This model goes from -1,000 to 11,000 m.")
        press = p0 * (1 - lapse * h / t0) ** k
    else:
        press = need(p, "pressure", "pressure")
        h = t0 / lapse * (1 - (press / p0) ** (1 / k))
        if not -1000 <= h <= 11000:
            raise _bad(
                "Pressure outside the range of this model (-1,000 to 11,000 m): it needs Pa, or a unit as hPa."
            )
    t = t0 - lapse * h if p.get("temperature") is None else celsius(p, "temperature") + 273.15
    rho = press / (r * t)
    ctx.units = {"altitude": "m", "pressure": "Pa", "temperature": "K", "density": "kg/m3"}
    ctx.formula = "p = p0 (1 - 0.0065 h / 288.15)^5.2559 (ISA troposphere); rho = p / (287.05 T)"
    ctx.formatted = (
        f"At {fmt_sig(h)} m: pressure {fmt_sig(press / 100, 6)} hPa, density {fmt_sig(rho)} kg/m3, "
        f"temperature {fmt_sig(t - 273.15, 4)} C."
    )
    return {
        "altitude": h,
        "pressure": press,
        "temperature": t,
        "density": rho,
        "density_ratio": rho / 1.225,
    }


@op("tide_height", ("mean_level", "constituents", "time", "hours", "depth_needed", "chart_depth"))
def _tide(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rows = table(
        p,
        "constituents",
        ("length", "time", None),
        '{"mean_level": 1.8, "constituents": [[1.2, [12.4206, "h"], 100], [0.4, [12, "h"], 130]], "time": [3, "h"]}',
        60,
    )
    if any(t <= 0 for _, t, _ in rows):
        raise _bad(
            "params.constituents: [amplitude, period, phase in degrees] with a period above 0."
        )
    base = need(p, "mean_level", "length", positive=False)

    def level(t: float) -> float:
        return base + math.fsum(
            a * math.cos(2 * math.pi * t / per - math.radians(ph)) for a, per, ph in rows
        )

    t0 = qty(p, "time", "time", positive=False, default=0.0) or 0.0
    span = number(p, "hours", None, 24.0) * 3600
    grid = [t0 + span * i / 4000 for i in range(4001)]
    val = [level(t) for t in grid]
    peaks = [
        [(grid[i] - t0) / 3600, val[i], "high" if val[i] > val[i - 1] else "low"]
        for i in range(1, 4000)
        if (val[i] - val[i - 1]) * (val[i + 1] - val[i]) < 0
    ]
    out: dict[str, Any] = {
        "height": level(t0),
        "highest": max(val),
        "lowest": min(val),
        "turns": peaks,
    }
    text = (
        f"Height {fmt_sig(out['height'], 4)} m; between {fmt_sig(min(val), 4)} and "
        f"{fmt_sig(max(val), 4)} m in the next {fmt_sig(span / 3600, 4)} h"
    )
    if p.get("depth_needed") is not None:
        gap = need(p, "depth_needed", "length") - need(p, "chart_depth", "length", positive=False)
        out["share_of_time_passable"] = sum(v >= gap for v in val) / len(val)
        text += f"; deep enough for {fmt_sig(100 * out['share_of_time_passable'], 4)} % of the time"
    ctx.units = {"height": "m", "highest": "m", "lowest": "m"}
    ctx.formula = "h(t) = mean level + sum(A cos(2 pi t / T - phase))"
    ctx.formatted = text + "."
    ctx.warn(
        "Constituents and phases refer to the chosen origin of time; wind and air pressure move the sea "
        "too. For navigation use the official tide tables."
    )
    return out
