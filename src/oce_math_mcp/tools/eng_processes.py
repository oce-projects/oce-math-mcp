"""eng_calc: joints, processes and plants that were lacking (D215): brazing, water jet, spark erosion, hydrodynamic torque
converter, bucket and drag conveyors, smoke and escape, central lubrication, edges of shells, heat on a plate by a grid,
cathodic protection.
"""

from __future__ import annotations

import math
from itertools import pairwise
from typing import Any, cast

import numpy as np
from scipy.optimize import brentq
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import spsolve

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, need
from .eng_design import number, op, sentence, share, table
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt

_G = 9.80665


def _mm(v: float, digits: int = 4) -> str:
    return fmt_sig(v * 1e3, digits)


@op(
    "brazing",
    (
        "t",
        "width",
        "sheet_strength",
        "braze_strength",
        "safety",
        "overlap",
        "gap",
        "F",
        "tension",
        "contact_deg",
        "rho",
        "d",
    ),
)
def _brazing(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    t, tau = need(p, "t", "length"), need(p, "braze_strength", "pressure")
    safe, gap = number(p, "safety", None, 3.0), number(p, "gap", "length", 1e-4)
    if p.get("d") is not None:
        if p.get("width") is not None:
            raise _bad("Give width, for flat parts, or d, for a tube in a sleeve.")
        d = need(p, "d", "length")
        if 2 * t >= d:
            raise _bad("params.t is the wall of the tube, less than half of d.")
        wide, area = math.pi * d, math.pi * t * (d - t)
    else:
        wide = need(p, "width", "length")
        area = wide * t
    full = (
        area * need(p, "sheet_strength", "pressure")
        if p.get("sheet_strength") is not None
        else None
    )
    if p.get("F") is not None:
        needed = need(p, "F", "force") * safe / (tau * wide)
    elif full is not None:
        needed = full / (tau * wide)  # as strong as the part: the part breaks first
    else:
        raise _bad("Give F, or sheet_strength to have a joint as strong as the part.")
    lap = number(p, "overlap", "length", needed)
    hold = tau * wide * lap
    out: dict[str, Any] = {
        "overlap_needed": needed,
        "overlap": lap,
        "breaks_at": hold,
        "filler_volume": 1.25 * wide * lap * gap,
        "ok": lap >= needed * (1 - 1e-9),
    }
    said = [
        f"overlap {_mm(needed)} mm needed",
        f"the joint breaks at {fmt_sig(hold / 1e3, 4)} kN",
        f"filler {fmt_sig(out['filler_volume'] * 1e9, 4)} mm3 with a quarter more",
    ]
    if not out["ok"]:
        said.append("the overlap given is TOO SHORT")
    if full is not None:
        out["efficiency"] = min(1.0, hold / full)
    if p.get("tension") is not None:
        out["rise"] = (
            2
            * need(p, "tension", "surface_tension")
            * math.cos(math.radians(_opt(p, "contact_deg", None, 20.0)))
            / (need(p, "rho", "density") * _G * gap)
        )
        said.append(f"the gap draws it up {_mm(out['rise'])} mm")
    if lap > 5 * t:
        ctx.warn("Beyond 4 to 5 times the thickness the middle carries nothing and fills badly.")
    if not 2e-5 <= gap <= 3e-4:
        ctx.warn(
            "Usual gaps are 0.03 to 0.15 mm for silver, 0 to 0.05 mm for copper in a furnace, hot."
        )
    ctx.warn(
        "Count the gap at the brazing temperature: metals that expand differently "
        "open or close it. Take the strength of the filler from its maker."
    )
    ctx.formula = "overlap = F safety / (tau width), or t sheet strength / tau; rise = 2 gamma cos(angle) / (rho g gap)"
    _set(ctx, out, {"overlap_needed overlap rise": "m", "breaks_at": "N", "filler_volume": "m3"})
    ctx.formatted = sentence(said)
    return out


# machinability by water jet with abrasive
_JET = {
    "aluminium": 213,
    "mild_steel": 87.6,
    "stainless_steel": 83.4,
    "titanium": 115,
    "copper": 110,
    "glass": 327,
    "granite": 322,
    "acrylic": 690,
}


@op(
    "water_jet",
    (
        "p",
        "orifice_d",
        "Cd",
        "abrasive",
        "nozzle_d",
        "t",
        "material",
        "machinability",
        "quality",
        "length",
        "eta_pump",
        "abrasive_price",
    ),
)
def _jet(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    press, d = need(p, "p", "pressure"), need(p, "orifice_d", "length")
    if not 5e7 <= press <= 7e8:
        raise _bad("params.p of a cutting jet is 50 to 700 MPa.")
    # water squeezed at high pressure: rho = rho0 (1 + p / L)^c
    big_l, c = 300e6, 0.1368
    v = math.sqrt(2 * big_l / (1000 * (1 - c)) * ((1 + press / big_l) ** (1 - c) - 1))
    flow = _opt(p, "Cd", None, 0.65) * math.pi / 4 * d**2 * v
    out: dict[str, Any] = {
        "v": v,
        "flow": flow,
        "jet_power": 1000 * flow * v**2 / 2,
        "recoil": 1000 * flow * v,
    }
    out["pump_power"] = press * flow / share(p, "eta_pump", 0.75)
    said = [
        f"jet {fmt_sig(v, 4)} m/s",
        f"water {fmt_sig(flow * 60000, 3)} l/min",
        f"pump {fmt_sig(out['pump_power'] / 1e3, 3)} kW",
        f"it pushes back {fmt_sig(out['recoil'], 3)} N",
    ]
    if p.get("t") is not None:
        t, grit, mix = (
            need(p, "t", "length"),
            need(p, "abrasive", "mass_flow_rate"),
            need(p, "nozzle_d", "length"),
        )
        given = p.get("machinability") is not None
        n = need(p, "machinability", None) if given else _JET[choice(p, "material", tuple(_JET))]
        q = number(p, "quality", None, 3.0)
        if not 1 <= q <= 5:
            raise _bad("params.quality goes from 1, only separated, to 5, best edge.")
        base = (
            n
            * (press / 1e6) ** 1.594
            * (d * 1e3) ** 1.374
            * (grit * 6e4) ** 0.343
            / (788 * q * t * 1e3 * (mix * 1e3) ** 0.618)
        )
        speed = base**1.15 / 6e4
        out |= {"cutting_speed": speed, "abrasive_per_metre": grit / speed}
        said.append(
            f"cuts {_mm(t)} mm at {fmt_sig(speed * 6e4, 3)} mm/min, {fmt_sig(grit / speed, 3)} kg of sand a metre"
        )
        if p.get("length") is not None:
            out["time"] = need(p, "length", "length") / speed
            said.append(f"{fmt_sig(out['time'] / 60, 3)} min")
            if p.get("abrasive_price") is not None:
                out["abrasive_cost"] = out["time"] * grit * need(p, "abrasive_price", None)
                said.append(f"sand costs {fmt_sig(out['abrasive_cost'], 4)}")
    elif any(
        p.get(k) is not None for k in ("material", "machinability", "quality", "length", "nozzle_d")
    ):
        raise _bad("The speed of cutting needs t, abrasive, nozzle_d and material.")
    ctx.warn(
        "An empirical formula, within about 20 %: try on the real sheet. Corners and "
        "holes go slower. The jet cuts flesh at once and infects: never a hand near it."
    )
    ctx.formula = (
        "v by the compressibility of water; "
        "speed = (N p^1.594 d^1.374 m^0.343 / (788 q t D^0.618))^1.15 mm/min, with MPa, mm, g/min"
    )
    _set(
        ctx,
        out,
        {
            "v cutting_speed": "m/s",
            "flow": "m3/s",
            "jet_power pump_power": "W",
            "recoil": "N",
            "abrasive_per_metre": "kg/m",
            "time": "s",
        },
    )
    ctx.formatted = sentence(said)
    return out


@op(
    "spark_erosion",
    (
        "kind",
        "current",
        "T_melt",
        "volume",
        "depth",
        "area",
        "wear_ratio",
        "wire_d",
        "spark_gap",
        "t",
        "length",
        "area_speed",
        "wire_speed",
    ),
)
def _spark(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", ("sinker", "wire"), "sinker")
    out: dict[str, Any] = {}
    if kind == "sinker":
        melt = celsius(p, "T_melt")
        if melt < 100:
            raise _bad('params.T_melt is the melting point of the piece: [1500, "C"].')
        rate = 4e4 * need(p, "current", "current") * melt**-1.23 * 1e-9 / 60
        volume = (
            need(p, "volume", "volume")
            if p.get("volume") is not None
            else need(p, "area", "area") * need(p, "depth", "length")
        )
        out |= {"removal_rate": rate, "volume": volume, "time": volume / rate}
        said = [f"removes {fmt_sig(rate * 6e10, 3)} mm3/min", f"{fmt_sig(out['time'] / 3600, 3)} h"]
        if p.get("wear_ratio") is not None:
            out["electrode_worn"] = volume / need(p, "wear_ratio", None)
            said.append(f"the electrode loses {fmt_sig(out['electrode_worn'] * 1e9, 3)} mm3")
        if p.get("area") is not None:
            out["current_density"] = need(p, "current", "current") / need(p, "area", "area")
            if out["current_density"] > 1e5:
                ctx.warn(
                    "Above about 10 A/cm2 of electrode the arc burns the piece: less current or a larger electrode."
                )
        ctx.formula = "rate = 40,000 I / Tm^1.23 mm3/min, Tm in C"
    else:
        wire, gap = need(p, "wire_d", "length"), _opt(p, "spark_gap", "length", 2.5e-5)
        t, sweep = need(p, "t", "length"), need(p, "area_speed", None)
        if sweep > 1e-5:
            raise _bad(
                "params.area_speed is the surface cut in a second, in m2/s: 200 mm2/min is 3.33e-6."
            )
        speed = sweep / t
        kerf = wire + 2 * gap
        out |= {
            "feed": speed,
            "kerf": kerf,
            "offset": kerf / 2,
            "inner_radius_least": kerf / 2,
            "time": need(p, "length", "length") / speed,
        }
        said = [
            f"feed {fmt_sig(speed * 6e4, 3)} mm/min",
            f"kerf {_mm(kerf)} mm, path offset {_mm(kerf / 2)} mm, no inner radius below it",
            f"{fmt_sig(out['time'] / 3600, 3)} h",
        ]
        if p.get("wire_speed") is not None:
            out["wire_used"] = need(p, "wire_speed", "velocity") * out["time"]
            said.append(f"{fmt_sig(out['wire_used'] / 1e3, 3)} km of wire")
        ctx.formula = "feed = surface cut in a minute / thickness; kerf = wire + 2 gaps"
    ctx.warn(
        "Roughing only. Finishing passes take as much time again. The skin is hard and cracked: remove it where the part tires."
    )
    _set(
        ctx,
        out,
        {
            "removal_rate": "m3/s",
            "volume electrode_worn": "m3",
            "time": "s",
            "current_density": "A/m2",
            "feed": "m/s",
            "kerf offset inner_radius_least wire_used": "m",
        },
    )
    ctx.formatted = sentence(said)
    return out


@op("torque_converter", ("curve", "engine", "T_engine", "output_speed", "lockup"))
def _converter(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rows = table(
        p,
        "curve",
        (None, None, None),
        '{"curve": [[0, 2.2, 150], [0.5, 1.6, 155], [0.85, 1.0, 180], [0.97, 1.0, 350]]}',
    )
    if (
        len(rows) < 2
        or any(b[0] <= a[0] for a, b in pairwise(rows))
        or rows[0][0] != 0
        or any(r[1] <= 0 or r[2] <= 0 for r in rows)
    ):
        raise _bad(
            "params.curve: rows [speed ratio from 0 growing, torque ratio, K in rpm / (N m)^0.5] of the maker."
        )
    ratio, mult, size = np.array(rows).T
    if p.get("engine") is not None:
        points = np.array(
            table(
                p,
                "engine",
                ("angular_velocity", "torque"),
                '{"engine": [[[1000, "rpm"], 180], [[3000, "rpm"], 250]]}',
            )
        )
        if len(points) < 2 or (np.diff(points[:, 0]) <= 0).any():
            raise _bad("params.engine: rows [speed, torque] with the speed growing.")
        low, high = float(points[0, 0]), float(points[-1, 0])
        torque = lambda w: float(np.interp(w, points[:, 0], points[:, 1]))  # noqa: E731
    else:
        steady = need(p, "T_engine", "torque")
        low, high = 1.0, 2000.0
        torque = lambda w: steady  # noqa: E731

    def meet(k: float) -> float | None:
        """Speed at which the engine gives what the pump takes: T = (n / K)^2."""
        gap = lambda w: torque(w) - (w * 30 / math.pi / k) ** 2  # noqa: E731
        return float(brentq(gap, low, high)) if gap(low) > 0 > gap(high) else None  # pyright: ignore[reportArgumentType]

    found = []
    for r, m, k in rows:
        w = meet(k)
        if w is not None:
            t = torque(w)
            found.append(
                {
                    "speed_ratio": r,
                    "engine_speed": w,
                    "T_engine": t,
                    "output_speed": r * w,
                    "T_output": m * t,
                    "efficiency": r * m,
                    "heat": t * w * (1 - r * m),
                }
            )
    if not found:
        raise _bad(
            "The engine never meets the converter: the curve of the engine stops before, or K is for another size."
        )
    out: dict[str, Any] = {
        "points": found,
        "stall_speed": found[0]["engine_speed"] if found[0]["speed_ratio"] == 0 else None,
    }
    said = []
    if out["stall_speed"]:
        out["T_stall"] = found[0]["T_output"]
        said += [
            f"stall at {found[0]['engine_speed'] * 30 / math.pi:.0f} rpm, {fmt_sig(found[0]['T_output'], 4)} N m at the output",
            f"{fmt_sig(found[0]['heat'] / 1e3, 3)} kW of heat there",
        ]
    best = max(found, key=lambda x: x["efficiency"])
    said.append(
        f"best efficiency {fmt_sig(best['efficiency'] * 100, 3)} % at a speed ratio of {best['speed_ratio']:g}"
    )
    one = next((r for r, m in zip(ratio, mult, strict=True) if m <= 1.0 + 1e-9), None)
    out["coupling_point"] = None if one is None else float(one)
    if p.get("output_speed") is not None:
        want = need(p, "output_speed", "angular_velocity")

        def off(r: float) -> float:
            w = meet(float(np.interp(r, ratio, size)))
            return (r * w if w else 0.0) - want

        if off(float(ratio[-1])) < 0:
            raise _bad(
                "The output never turns so fast: it is beyond the last row of the curve, lock it up."
            )
        r = float(brentq(off, 0.0, float(ratio[-1])))  # pyright: ignore[reportArgumentType]
        w = want / r if r else 0.0
        m = float(np.interp(r, ratio, mult))
        out |= {
            "speed_ratio": r,
            "engine_speed": w,
            "T_output": m * torque(w),
            "efficiency": r * m,
            "heat": torque(w) * w * (1 - r * m),
        }
        said.append(
            f"at {want * 30 / math.pi:.0f} rpm of the output: engine {w * 30 / math.pi:.0f} rpm, "
            f"{fmt_sig(out['T_output'], 4)} N m, {fmt_sig(out['heat'] / 1e3, 3)} kW of heat"
        )
        if choice(p, "lockup", ("yes", "no"), "no") == "yes":
            out["T_locked"] = torque(want)
            said.append(f"locked up {fmt_sig(out['T_locked'], 4)} N m without that heat")
    ctx.warn(
        "Stall only for a few seconds: all the power goes into the oil. Curve and K are of the maker, for that oil."
    )
    ctx.formula = (
        "pump T = (n / K)^2; output T = torque ratio x T; efficiency = speed ratio x torque ratio"
    )
    ctx.units = (
        {"points": "rad/s, N*m, W", "stall_speed": "rad/s", "T_stall": "N*m"}
        | ({"engine_speed": "rad/s", "T_output": "N*m", "heat": "W"} if "heat" in out else {})
        | ({"T_locked": "N*m"} if "T_locked" in out else {})
    )
    ctx.formatted = sentence(said)
    return out


@op(
    "bucket_conveyor",
    (
        "kind",
        "flow",
        "rho",
        "height",
        "speed",
        "bucket_volume",
        "bucket_pitch",
        "fill",
        "chain_mass",
        "head_d",
        "width",
        "depth",
        "length",
        "friction",
        "efficiency",
        "slope_deg",
    ),
)
def _buckets(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", ("bucket", "drag"))
    rho, v, eff = (
        need(p, "rho", "density"),
        need(p, "speed", "velocity"),
        share(p, "efficiency", 0.85),
    )
    if odd := [
        k
        for k in {
            "bucket": ("width", "depth", "length", "friction", "slope_deg"),
            "drag": ("height", "bucket_volume", "bucket_pitch", "head_d"),
        }[kind]
        if p.get(k) is not None
    ]:
        raise _bad(f"params.{odd[0]} does not count for a {kind} conveyor.")
    chain = need(p, "chain_mass", "linear_mass") if p.get("chain_mass") is not None else 0.0
    out: dict[str, Any] = {}
    high = long = 0.0
    if kind == "bucket":
        most = (
            need(p, "bucket_volume", "volume")
            * share(p, "fill", 0.75)
            / need(p, "bucket_pitch", "length")
            * v
            * rho
        )
        high = need(p, "height", "length")
    else:
        most = (
            need(p, "width", "length")
            * need(p, "depth", "length")
            * share(p, "fill", 0.65)
            * v
            * rho
        )
        long = need(p, "length", "length")
    flow = need(p, "flow", "mass_flow_rate") if p.get("flow") is not None else most
    load = flow / v
    out |= {"flow_most": most, "flow": flow, "ok": flow <= most * (1 + 1e-9)}
    said = [f"carries up to {fmt_sig(most * 3.6, 4)} t/h"]
    if kind == "bucket":
        dig = 1.2  # digging in the boot and bending round the drums
        out["power"] = flow * _G * high * dig / eff
        out["pull_on_top"] = (load + chain) * _G * high + 0.2 * load * _G * high
        if p.get("head_d") is not None:
            r = need(p, "head_d", "length") / 2
            out["centrifugal"] = v**2 / (r * _G)
            way = (
                "by throwing"
                if out["centrifugal"] >= 0.8
                else "by weight and throwing"
                if out["centrifugal"] >= 0.4
                else "by weight"
            )
            out["discharge"] = way
            said.append(f"empties {way}, {fmt_sig(out['centrifugal'], 3)} g on the head drum")
    else:
        lean, mu = (
            math.radians(_opt(p, "slope_deg", None, 0.0) if p.get("slope_deg") else 0.0),
            number(p, "friction", None, 0.45),
        )
        if lean > math.radians(40):
            raise _bad(
                "params.slope_deg: above about 40 degrees the goods slide back, take buckets."
            )
        up, back = load * (math.sin(lean) + mu * math.cos(lean)), chain * 2 * 0.25 * math.cos(lean)
        out["pull_on_top"] = (up + back) * _G * long + chain * _G * long * math.sin(lean)
        out["power"] = (up + back) * _G * long * v / eff
    said += [
        f"power {fmt_sig(out['power'] / 1e3, 4)} kW",
        f"pull {fmt_sig(out['pull_on_top'] / 1e3, 4)} kN on the chain or belt at the top",
    ]
    if not out["ok"]:
        said.append("the flow asked is TOO MUCH")
    ctx.warn(
        "Brake or backstop on everything that climbs: a power cut lets it "
        "run back. Dusty flour and grain explode: vents and speed switches."
    )
    ctx.formula = (
        "bucket: flow = V fill rho v / pitch, P = flow g H 1.2 / eff; "
        "drag: flow = b h fill rho v, pull = load g L (sin + mu cos)"
    )
    _set(ctx, out, {"flow_most flow": "kg/s", "power": "W", "pull_on_top": "N"})
    ctx.formatted = sentence(said)
    return out


@op(
    "smoke_layer",
    (
        "Q",
        "clear_height",
        "height",
        "area",
        "T_ambient",
        "convective_share",
        "growth",
        "vent_Cd",
        "extraction",
    ),
)
def _smoke(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    heat, z = need(p, "Q", "power"), need(p, "clear_height", "length")
    conv = heat / 1e3 * share(p, "convective_share", 0.7)
    flame = max(0.0, 0.166 * conv**0.4)
    plume = (
        0.071 * conv ** (1 / 3) * z ** (5 / 3) + 0.0018 * conv
        if z > flame
        else 0.032 * conv**0.6 * z
    )
    warm = celsius(p, "T_ambient", 20.0) + 273.15
    rise = conv / (plume * 1.005)
    hot = warm + rise
    volume = plume * hot / 353.0
    out: dict[str, Any] = {
        "flame_height": flame,
        "smoke_mass": plume,
        "smoke_volume": volume,
        "T_smoke": hot - 273.15,
    }
    said = [
        f"flames {fmt_sig(flame, 3)} m high",
        f"smoke {fmt_sig(plume, 4)} kg/s at {fmt_sig(hot - 273.15, 4)} C, {fmt_sig(volume, 4)} m3/s to take out",
    ]
    if p.get("height") is not None:
        deep = need(p, "height", "length") - z
        if deep <= 0:
            raise _bad("params.clear_height, free of smoke, is less than height.")
        rho = 353.0 / warm
        cd = share(p, "vent_Cd", 0.6)
        out["vent_area"] = (
            plume
            * math.sqrt(hot**2 + hot * warm)
            / (cd * rho * math.sqrt(2 * _G * deep * rise * warm))
        )
        said.append(
            f"open at least {fmt_sig(out['vent_area'], 3)} m2 in the roof, and as much below for fresh air"
        )
        if p.get("area") is not None:
            out["time_to_fill"] = _filling(
                need(p, "area", "area"),
                need(p, "height", "length"),
                z,
                (heat / 1e3, conv / heat * 1e3),
                need(p, "growth", None) if p.get("growth") is not None else None,
                rho,
            )
            said.append(
                f"without vents the smoke comes down there in {fmt_sig(out['time_to_fill'], 3)} s"
            )
    elif p.get("area") is not None or p.get("growth") is not None:
        raise _bad("params.area and growth, for the time of filling, need height.")
    if p.get("extraction") is not None:
        out["ok"] = need(p, "extraction", "flow_rate") >= volume
        said.append("the fan is enough" if out["ok"] else "the fan is NOT enough")
    ctx.warn(
        "A zone model of one fire in the middle of a room: it is a first size. The "
        "design of a real building is of a fire engineer, by the rules of the place."
    )
    ctx.formula = "plume m = 0.071 Qc^(1/3) z^(5/3) + 0.0018 Qc (kW, m), flame = 0.166 Qc^0.4; T = T0 + Qc / (m cp)"
    _set(
        ctx,
        out,
        {
            "flame_height": "m",
            "smoke_mass": "kg/s",
            "smoke_volume": "m3/s",
            "T_smoke": "C",
            "vent_area": "m2",
            "time_to_fill": "s",
        },
    )
    ctx.formatted = sentence(said)
    return out


def _filling(
    area: float, high: float, z: float, fire: tuple[float, float], growth: float | None, rho: float
) -> float:
    """Time for the layer to come down to z: air goes up in the plume, steady heat in kW or Q = growth t^2 up to it."""
    step, t, low = 0.05, 0.0, high
    heat, part = fire
    while low > z and t < 7200:
        q = heat if growth is None else min(heat, growth * (t + step / 2) ** 2)
        low -= step * (0.071 * (part * q) ** (1 / 3) * low ** (5 / 3) / rho + q / 355) / area
        t += step
    return t


@op(
    "escape_time",
    (
        "people",
        "exits",
        "distance",
        "walk_speed",
        "flow_per_metre",
        "detect",
        "react",
        "time_available",
        "margin",
        "stairs_height",
    ),
)
def _escape(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n = _count(p, "people")
    raw = p.get("exits")
    if not isinstance(raw, list) or not raw:
        raise _bad(
            "params.exits: free width of each door.",
            '{"people": 200, "exits": [1.2, 0.9], "distance": 30}',
        )
    doors = [need({"exits": v}, "exits", "length") for v in raw]
    if min(doors) < 0.6:
        raise _bad("A door with less than 0.6 m is not an exit.")
    rate = number(p, "flow_per_metre", None, 1.3)
    useful = [max(0.3, w - 0.3) for w in doors]  # 0.15 m at each side is not used
    walk = need(p, "distance", "length") / number(p, "walk_speed", "velocity", 1.2)
    if p.get("stairs_height") is not None:
        walk += need(p, "stairs_height", "length") / math.sin(math.radians(32)) / 0.7
    through = n / (rate * sum(useful))
    left = sorted(useful)[:-1]  # the largest one is blocked by the fire
    out: dict[str, Any] = {
        "walk": walk,
        "through_the_doors": through,
        "movement": max(walk, through),
    }
    begin = (need(p, "detect", "time") if p.get("detect") is not None else 60.0) + (
        need(p, "react", "time") if p.get("react") is not None else 120.0
    )
    out["total"] = begin + out["movement"]
    said = [
        f"walk {fmt_sig(walk, 3)} s, doors {fmt_sig(through, 3)} s",
        f"all out {fmt_sig(out['total'], 4)} s after the fire starts",
    ]
    if left:
        blocked = begin + max(walk, n / (rate * sum(left)))
        out["total_one_exit_lost"] = blocked
        said.append(f"{fmt_sig(blocked, 4)} s if the widest exit is lost")
    else:
        ctx.warn("Only one exit: if the fire is there nobody goes out.")
        blocked = out["total"]
    if p.get("time_available") is not None:
        have, more = need(p, "time_available", "time"), number(p, "margin", None, 1.5)
        out["ok"] = have >= more * blocked
        said.append("enough time" if out["ok"] else "NOT enough time")
    ctx.warn(
        "Rooms where people sleep, drink or cannot walk ask for much longer. "
        "The law of the place fixes doors, lengths and number of people."
    )
    ctx.formula = (
        "time = alarm + reaction + max(distance / speed, people / (1.3 a second and metre x useful width)); "
        "useful = width - 0.3 m"
    )
    _set(ctx, out, {"walk through_the_doors movement total total_one_exit_lost": "s"})
    ctx.formatted = sentence(said)
    return out


@op(
    "lubrication_system",
    (
        "points",
        "film",
        "interval",
        "pump_stroke",
        "reservoir",
        "line_d",
        "line_length",
        "viscosity",
        "pulse_time",
    ),
)
def _lube(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("points")
    if not isinstance(raw, list) or not raw or not all(isinstance(r, dict) for r in raw):
        raise _bad(
            'params.points: a list of {"kind": "slide", "length": 0.5, "width": 0.05, "count": 2}; '
            "kinds slide, plain (d, length), rolling (d, rows), screw (d, length), gear (d, width)."
        )
    film = number(p, "film", "length", 2.5e-5)  # consumed in an hour
    rows = []
    for r in raw:
        kind = choice(r, "kind", ("slide", "plain", "rolling", "screw", "gear"))
        n = _count(r, "count", 1)
        if kind == "slide":
            one = need(r, "length", "length") * need(r, "width", "length") * film
        elif kind == "plain":
            one = math.pi * need(r, "d", "length") * need(r, "length", "length") * film
        elif kind == "rolling":
            one = (
                need(r, "d", "length") * 1e3 * _count(r, "rows", 1) * 1e-9
            )  # 1 mm3 an hour for each mm of bore and row
        elif kind == "screw":
            one = math.pi * need(r, "d", "length") * need(r, "length", "length") * film / 3
        else:
            one = math.pi * need(r, "d", "length") * need(r, "width", "length") * film
        rows.append({"kind": kind, "count": n, "each_hour": one})
    hour = sum(r["each_hour"] * r["count"] for r in rows)
    out: dict[str, Any] = {
        "points": rows,
        "use_an_hour": hour,
        "outlets": sum(r["count"] for r in rows),
    }
    said = [f"{fmt_sig(hour * 1e9, 4)} mm3 of oil an hour on {out['outlets']} outlets"]
    if p.get("interval") is not None:
        pulse = hour * need(p, "interval", "time") / 3600
        out["pulse"] = pulse
        said.append(f"{fmt_sig(pulse * 1e9, 4)} mm3 at every pulse")
        if p.get("pump_stroke") is not None:
            out["ok"] = need(p, "pump_stroke", "volume") >= pulse
            said.append(
                "the pump is enough" if out["ok"] else "the pump is too SMALL: pulse more often"
            )
        if p.get("line_d") is not None:
            d, flow = need(p, "line_d", "length"), pulse / number(p, "pulse_time", "time", 10.0)
            out["line_loss"] = (
                128
                * need(p, "viscosity", "dynamic_viscosity")
                * need(p, "line_length", "length")
                * flow
                / (math.pi * d**4)
            )
            said.append(f"the line loses {fmt_sig(out['line_loss'] / 1e5, 3)} bar")
    elif any(p.get(k) is not None for k in ("pump_stroke", "line_d")):
        raise _bad("Give interval, the time between two pulses.")
    if p.get("reservoir") is not None:
        out["lasts"] = need(p, "reservoir", "volume") / hour * 3600
        said.append(f"the tank lasts {fmt_sig(out['lasts'] / 3600, 4)} h of work")
    ctx.warn(
        "Usual consumption for oil that is lost. The metering valve of each point comes in "
        "steps, such as 30, 60, 100 mm3: round up. Put a pressure switch at the end of the line."
    )
    ctx.formula = (
        "oil in an hour = wetted surface x 0.025 mm; rolling bearing 1 mm3 for each mm of bore and row; "
        "line loss 128 mu L Q / (pi d^4)"
    )
    ctx.units = (
        {"points.each_hour": "m3/h", "use_an_hour": "m3/h"}
        | ({"pulse": "m3"} if "pulse" in out else {})
        | ({"line_loss": "Pa"} if "line_loss" in out else {})
        | ({"lasts": "s"} if "lasts" in out else {})
    )
    ctx.formatted = sentence(said)
    return out


@op("shell_edge", ("r", "t", "p", "head", "E", "nu", "wall_height", "rho", "yield", "head_t"))
def _edge(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    r, t, nu, e = (
        need(p, "r", "length"),
        need(p, "t", "length"),
        number(p, "nu", None, 0.3),
        _opt(p, "E", "pressure", 210e9),
    )
    if r < 10 * t:
        raise _bad(
            "The theory of thin shells holds for r above 10 t: for a thick one use pressure_vessel."
        )
    kind = choice(p, "head", ("fixed", "hemisphere", "flat_plate", "tank_bottom"), "fixed")
    beta = (3 * (1 - nu**2)) ** 0.25 / math.sqrt(r * t)
    d = e * t**3 / (12 * (1 - nu**2))
    slope = 0.0
    if kind == "tank_bottom":
        high, rho = need(p, "wall_height", "length"), number(p, "rho", "density", 1000.0)
        press, slope = rho * _G * high, -rho * _G
        axial = 0.0
        if beta * high < 3:
            raise _bad(
                "The wall is so low that its top feels the bottom: this needs a finite element model."
            )
    else:
        press = need(p, "p", "pressure")
        axial = press * r / (2 * t)
    free = (
        press * r**2 / (e * t) * (1 - (nu / 2 if kind != "tank_bottom" else 0))
    )  # radial growth far from the edge
    turn = slope * r**2 / (e * t)
    if kind in ("fixed", "tank_bottom"):
        # no displacement and no rotation at the foot
        moment = 2 * beta**2 * d * free + 2 * beta * d * turn
        shear = -(4 * beta**3 * d * free + 2 * beta**2 * d * turn)
    elif kind == "hemisphere":
        ball = press * r**2 / (2 * e * t) * (1 - nu)
        moment = 0.0
        shear = -2 * beta**3 * d * (free - ball) / 2
    else:
        h = need(p, "head_t", "length")
        plate = e * h**3 / (12 * (1 - nu**2))
        # the plate turns under the pressure and against the moment of the edge, and hardly stretches
        give, load = r / (plate * (1 + nu)), press * r**3 / (8 * plate * (1 + nu))
        # shell: w = (V + beta M) / (2 beta^3 D), turn = (V + 2 beta M) / (2 beta^2 D)
        a = np.array(
            [
                [1 / (2 * beta**2 * d), 1 / (2 * beta**3 * d)],
                [1 / (beta * d) + give, 1 / (2 * beta**2 * d)],
            ]
        )
        moment, shear = (float(v) for v in np.linalg.solve(a, [-free, load]))
    x = np.linspace(0, 6 / beta, 6001)
    bx = beta * x
    # moment along the shell, positive when it stretches the inside
    along = np.exp(-bx) * (moment * (np.cos(bx) + np.sin(bx)) + shear / beta * np.sin(bx))
    out: dict[str, Any] = {
        "decay_length": 1 / beta,
        "moment_edge": abs(moment),
        "shear_edge": abs(shear),
        "moment_most": float(np.abs(along).max()),
        "where": float(x[np.abs(along).argmax()]),
    }
    bend = 6 * out["moment_most"] / t**2
    out |= {
        "hoop_far": press * r / t,
        "axial_far": axial,
        "bending": bend,
        "axial_most": axial + bend,
    }
    out["distance_to_forget"] = math.pi / beta
    said = [
        f"bending {fmt_sig(bend / 1e6, 4)} MPa at {_mm(out['where'])} mm from the edge",
        f"along the axis {fmt_sig((axial + bend) / 1e6, 4)} MPa in all",
        f"hoop far away {fmt_sig(press * r / t / 1e6, 4)} MPa",
        f"{_mm(math.pi / beta)} mm from the edge it is forgotten",
    ]
    if p.get("yield") is not None:
        limit = need(p, "yield", "pressure")
        out["ok"] = axial + bend <= 2 * limit and press * r / t <= limit / 1.5
        said.append(
            "holds: a stress that the edge itself relieves may reach 2 times the yield"
            if out["ok"]
            else "TOO MUCH"
        )
    ctx.warn(
        "Bending at an edge relieves itself when it yields once: it counts "
        "for fatigue and for brittle metals. Codes give the limits."
    )
    ctx.formula = (
        "beta = (3 (1 - nu^2))^0.25 / (r t)^0.5; fixed edge M = p / (2 beta^2) (1 - nu / 2), V = p / beta (1 - nu / 2); "
        "it dies as exp(-beta x)"
    )
    _set(
        ctx,
        out,
        {
            "decay_length where distance_to_forget": "m",
            "moment_edge moment_most": "N",
            "shear_edge": "N/m",
            "hoop_far axial_far bending axial_most": "Pa",
        },
    )
    ctx.formatted = sentence(said)
    return out


_SIDES = ("left", "right", "bottom", "top")


@op(
    "heat_plate",
    (
        "width",
        "height",
        "k",
        "left",
        "right",
        "bottom",
        "top",
        "q_volume",
        "hole",
        "points",
        "cells",
        "depth",
    ),
)
def _plate(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    w, h, k = (
        need(p, "width", "length"),
        need(p, "height", "length"),
        need(p, "k", "thermal_conductivity"),
    )
    n = _count(p, "cells", 40, lo=8)
    if n > 150:
        raise _bad("params.cells on the long side: 8 to 150.")
    step = max(w, h) / n
    nx, ny = max(4, round(w / step)), max(4, round(h / step))
    dx, dy = w / nx, h / ny
    source = need(p, "q_volume", None, positive=False) if p.get("q_volume") is not None else 0.0
    ends: dict[str, tuple[str, float, float]] = {}
    for side in _SIDES:
        raw = p.get(side)
        if raw is None:
            ends[side] = ("closed", 0.0, 0.0)
            continue
        if not isinstance(raw, dict) or not ({"T"} <= set(raw) <= {"T", "h"} or set(raw) == {"q"}):
            raise _bad(
                f'params.{side}: {{"T": 80}} fixed, {{"h": 10, "T": 20}} air, {{"q": 500}} heat in W/m2; nothing is insulated.',
                '{"left": {"T": 100}, "right": {"h": 20, "T": 20}}',
            )
        if "q" in raw:
            ends[side] = ("flux", need(raw, "q", None, positive=False), 0.0)
        elif "h" in raw:
            ends[side] = ("air", celsius(raw, "T"), need(raw, "h", "heat_transfer_coefficient"))
        else:
            ends[side] = ("fixed", celsius(raw, "T"), 0.0)
    if all(v[0] in ("closed", "flux") for v in ends.values()):
        raise _bad(
            "At least one side has a temperature or air: otherwise the heat has nowhere to go."
        )
    hole = None
    if p.get("hole") is not None:
        raw = p["hole"]
        if not isinstance(raw, dict) or not {"x", "y", "width", "height", "T"} <= set(raw):
            raise _bad(
                'params.hole: {"x": 0.02, "y": 0.02, "width": 0.01, "height": 0.01, '
                '"T": 60}, a rectangle at one temperature, from its lower left corner.'
            )
        hole = (
            tuple(need(raw, q, "length", positive=False) for q in ("x", "y", "width", "height")),
            celsius(raw, "T"),
        )
    row, col, val = [], [], []
    right = np.full(nx * ny, source * dx * dy)
    place = lambda i, j: j * nx + i  # noqa: E731
    held = np.zeros((ny, nx), bool)
    if hole:
        (hx, hy, hw, hh), _ = hole
        xc, yc = (np.arange(nx) + 0.5) * dx, (np.arange(ny) + 0.5) * dy
        held = np.outer((yc > hy) & (yc < hy + hh), (xc > hx) & (xc < hx + hw))
        if not held.any():
            raise _bad("The hole is outside the plate, or smaller than a cell: give more cells.")
    gone: dict[str, float] = {side: 0.0 for side in _SIDES}
    links: list[tuple[int, str, float, float]] = []
    for j in range(ny):
        for i in range(nx):
            here = place(i, j)
            if held[j, i]:
                row.append(here)
                col.append(here)
                val.append(1.0)
                right[here] = hole[1] if hole else 0.0
                continue
            own = 0.0
            for di, dj, side, face, far in (
                (-1, 0, "left", dy, dx),
                (1, 0, "right", dy, dx),
                (0, -1, "bottom", dx, dy),
                (0, 1, "top", dx, dy),
            ):
                a, b = i + di, j + dj
                if 0 <= a < nx and 0 <= b < ny:
                    # a held cell is at its temperature from its face on
                    g = k * face / (far / 2 if held[b, a] else far)
                    row.append(here)
                    col.append(place(a, b))
                    val.append(-g)
                    own += g
                    continue
                how, one, two = ends[side]
                if how == "flux":
                    right[here] += one * face
                    gone[side] += one * face
                elif how in ("fixed", "air"):
                    g = face / (far / 2 / k + (1 / two if how == "air" else 0.0))
                    right[here] += g * one
                    own += g
                    links.append((here, side, g, one))
            row.append(here)
            col.append(here)
            val.append(own)
    t: Any = spsolve(csr_matrix((val, (row, col)), shape=(nx * ny, nx * ny)), right)
    for here, side, g, one in links:
        gone[side] += g * (one - t[here])
    field = t.reshape(ny, nx)
    deep = number(p, "depth", "length", 1.0)
    out: dict[str, Any] = {
        "T_max": float(t.max()),
        "T_min": float(t.min()),
        "T_mean": float(t.mean()),
        "heat_in": {s: float(v) * deep for s, v in gone.items()},
        "cells": [nx, ny],
    }
    made = source * float((~held).sum()) * dx * dy * deep
    if hole:
        out["heat_from_hole"] = -float(sum(out["heat_in"].values())) - made
    spot = np.unravel_index(int(field.argmax()), field.shape)
    out["hottest_at"] = [float((spot[1] + 0.5) * dx), float((spot[0] + 0.5) * dy)]
    said = [
        f"from {fmt_sig(out['T_min'], 4)} to {fmt_sig(out['T_max'], 4)} C",
        "heat that enters: "
        + ", ".join(
            f"{s} {fmt_sig(v, 4)} W" for s, v in out["heat_in"].items() if ends[s][0] != "closed"
        ),
    ]
    if p.get("points") is not None:
        ask = table(p, "points", ("length", "length"), '{"points": [[0.05, 0.02]]}')
        from scipy.interpolate import RegularGridInterpolator

        look = RegularGridInterpolator(
            ((np.arange(ny) + 0.5) * dy, (np.arange(nx) + 0.5) * dx),
            field,
            bounds_error=False,
            fill_value=cast(float, None),
        )  # pyright: ignore[reportArgumentType]
        if any(not (0 <= x <= w and 0 <= y <= h) for x, y in ask):
            raise _bad("params.points: [x, y] inside the plate, from its lower left corner.")
        out["T_points"] = [float(look((y, x))) for x, y in ask]
        said.append("points " + ", ".join(fmt_sig(v, 4) for v in out["T_points"]) + " C")
    ctx.warn(
        "Steady, two dimensions, for a depth of 1 m if depth is missing. "
        "Corners where two temperatures meet are never exact: try more cells."
    )
    ctx.formula = "k (d2T/dx2 + d2T/dy2) + q = 0, balance of heat on each cell of a grid"
    _set(
        ctx,
        out,
        {"T_max T_min T_mean T_points": "C", "heat_in heat_from_hole": "W", "hottest_at": "m"},
    )
    ctx.formatted = sentence(said)
    return out


# anode metal: capacity A h/kg, potential towards steel protected at -0.80 V (Ag/AgCl), density
_ANODES = {
    "zinc": (780, 0.25, 7130),
    "aluminium": (2500, 0.25, 2740),
    "magnesium": (1230, 0.70, 1770),
}


@op(
    "cathodic_protection",
    (
        "area",
        "bare_share",
        "current_density",
        "life",
        "anode",
        "anode_mass",
        "anode_length",
        "resistivity",
        "use",
        "capacity",
    ),
)
def _cathodic(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    metal = choice(p, "anode", tuple(_ANODES), "aluminium")
    cap, push, rho = _ANODES[metal]
    cap = number(p, "capacity", None, cap)
    current = (
        need(p, "area", "area")
        * share(p, "bare_share", 1.0)
        * need(p, "current_density", "current_density")
    )
    life, used = need(p, "life", "time"), share(p, "use", 0.85)
    mass = current * life / 3600 / (cap * used)
    out: dict[str, Any] = {"current": current, "mass": mass}
    said = [f"{fmt_sig(current, 4)} A", f"{fmt_sig(mass, 4)} kg of {metal} for the whole life"]
    if p.get("anode_mass") is not None:
        one = need(p, "anode_mass", "mass")
        count = math.ceil(mass / one - 1e-9)
        if p.get("anode_length") is not None:
            long = need(p, "anode_length", "length")
            r = math.sqrt(one / rho / (math.pi * long))
            if long < 4 * r:
                raise _bad("An anode so short and thick is not a rod: give a longer one.")
            ground = need(p, "resistivity", "resistivity")
            ohm = ground / (2 * math.pi * long) * (math.log(4 * long / r) - 1)
            each = push / ohm
            out |= {"resistance": ohm, "current_of_an_anode": each}
            count = max(count, math.ceil(current / each - 1e-9))
            said.append(f"an anode gives {fmt_sig(each, 3)} A at the start")
        out["anodes"] = count
        out["mass_mounted"] = count * one
        said.insert(0, f"{count} anodes")
    if metal == "aluminium":
        ctx.warn(
            "Aluminium anodes only in the sea: in fresh water they stop working, in soil use magnesium or zinc."
        )
    if metal == "magnesium":
        ctx.warn("Magnesium in the sea is eaten in a few months and can lift the paint.")
    ctx.warn(
        "Usual current: 0.1 A/m2 on bare steel in the sea, 0.02 in soil, a hundredth of it "
        "under good paint. Check with a reference electrode: -0.80 V to Ag/AgCl or better."
    )
    ctx.formula = "mass = I life / (capacity x use); rod anode R = rho (ln(4 L / r) - 1) / (2 pi L); I = push / R"
    _set(
        ctx,
        out,
        {"current current_of_an_anode": "A", "mass mass_mounted": "kg", "resistance": "ohm"},
    )
    ctx.formatted = sentence(said)
    return out


@op("rolling_force", ("width", "h1", "h2", "R", "flow_stress", "mu", "n", "efficiency", "passes"))
def _roll(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    wide, h1, h2, r = (need(p, k, "length") for k in ("width", "h1", "h2", "R"))
    if h2 >= h1:
        raise _bad("params.h2, after the rolls, is thinner than h1.")
    mu, flow = need(p, "mu", None), need(p, "flow_stress", "pressure")
    n = _count(p, "passes", 1)
    thick = [
        h1 * (h2 / h1) ** (i / n) for i in range(n + 1)
    ]  # the same share of reduction at every pass
    rows = []
    for a, b in pairwise(thick):
        cut = a - b
        arc = math.sqrt(r * cut - cut**2 / 4)
        mean = (a + b) / 2
        # flat strip: 1.155 for plane strain, friction hill on the arc
        f = wide * arc * 1.155 * flow * (1 + mu * arc / (2 * mean))
        rows.append(
            {
                "h": b,
                "reduction": cut / a,
                "arc": arc,
                "force": f,
                "torque_both": f * arc,
                "bites": cut <= mu**2 * r,
                "stays_in": cut <= 4 * mu**2 * r,
            }
        )
    worst = max(rows, key=lambda x: x["force"])
    out: dict[str, Any] = {
        "passes": rows,
        "force": worst["force"],
        "torque": max(x["torque_both"] for x in rows),
        "draft_most": mu**2 * r,
        "ok": all(x["bites"] for x in rows),
    }
    out["passes_least"] = next(
        k for k in range(1, 1000) if h1 * (1 - (h2 / h1) ** (1 / k)) <= mu**2 * r
    )
    said = [
        f"force {fmt_sig(worst['force'] / 1e3, 4)} kN",
        f"torque on the two rolls {fmt_sig(out['torque'], 4)} N m",
        f"the rolls bite up to {_mm(mu**2 * r)} mm at a pass",
    ]
    if not out["ok"]:
        said.append(f"they do NOT bite: at least {out['passes_least']} passes")
    if p.get("n") is not None:
        out["power"] = (
            out["torque"] * need(p, "n", "angular_velocity") / share(p, "efficiency", 0.85)
        )
        out["strip_speed"] = need(p, "n", "angular_velocity") * r
        said.append(f"{fmt_sig(out['power'] / 1e3, 4)} kW")
    if wide < 5 * (h1 + h2) / 2:
        ctx.warn("A narrow bar also grows wider: the force is smaller than this.")
    ctx.warn(
        "flow_stress is the mean one for that heat, strain and speed. "
        "Thin hard strip flattens the rolls: the force is then larger."
    )
    ctx.formula = "L = (R dh - dh^2 / 4)^0.5; F = b L 1.155 kf (1 + mu L / (h1 + h2)); torque = F L; dh <= mu^2 R to bite"
    ctx.units = {"passes": "m, N, N*m", "force": "N", "torque": "N*m", "draft_most": "m"} | (
        {"power": "W", "strip_speed": "m/s"} if "power" in out else {}
    )
    ctx.formatted = sentence(said)
    return out
