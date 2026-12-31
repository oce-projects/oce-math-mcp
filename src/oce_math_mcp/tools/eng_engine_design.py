"""eng_calc: design of the parts of a piston engine, level 46 (D174): two-stroke ports and pipe, piston, rod, crankshaft.

Formulas: exact slider-crank for the heights of the ports; specific time-area with the area open at half of the opening
angle, and its usual ranges (G. Jennings, Two-Stroke Tuner's Handbook, 1973, from data of Naitoh and Nomura); wave speed
and proportions of the expansion chamber (same source); Grashof plate for the crown and the head, ring as a curved beam,
strut formula of Rankine for the rod, bending and torsion of a crank on two bearings, as in the textbooks of machine
design (Khurmi and Gupta, chapter 32); rotating disc and ring for the flywheel; Newton's law for the cooling.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, integer, need, temperature
from .eng_design import number, op, sentence, share
from .eng_engines import _rev
from .eng_llm import _bad, _opt

_RPM = 60.0
_TARGET = {"intake": (0.00014, 0.00016), "transfer": (0.00008, 0.00010), "exhaust": (0.00014, 0.00015),
           "rotary": (0.00018, 0.00019)}  # fmt: skip


def _depth(deg: float, r: float, rod: float) -> float:
    """Distance of the piston from its top position, crank angle from the top dead centre."""
    a = math.radians(deg)
    return r * (1 - math.cos(a)) + rod - math.sqrt(rod * rod - (r * math.sin(a)) ** 2)


def _angle(depth: float, r: float, rod: float) -> float:
    """Crank angle from the top dead centre at which the piston has gone down by depth."""
    lo, hi = 0.0, 180.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _depth(mid, r, rod) < depth else (lo, mid)
    return (lo + hi) / 2


def _crank(p: dict[str, Any]) -> tuple[float, float, float]:
    """Stroke, crank radius and length of the rod."""
    s = need(p, "stroke", "length")
    rod = number(p, "rod", "length", 1.9 * s)
    if rod <= s / 2:
        raise _bad("params.rod must be longer than half the stroke.")
    return s, s / 2, rod


def _load(p: dict[str, Any]) -> float:
    """Force of the gas on the piston, from force or from p and bore."""
    if p.get("force") is not None:
        if p.get("p") is not None:
            raise _bad("Give force, or p with bore, not both.")
        return need(p, "force", "force")
    return need(p, "p", "pressure") * math.pi / 4 * need(p, "bore", "length") ** 2


@op(
    "two_stroke_ports",
    (
        "bore",
        "stroke",
        "rod",
        "n",
        "exhaust_deg",
        "transfer_deg",
        "intake_deg",
        "exhaust_height",
        "transfer_height",
        "intake_height",
        "exhaust_width",
        "transfer_width",
        "intake_width",
        "intake_type",
        "shape",
        "chamber_volume",
    ),
)
def _ports(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b, (s, r, rod), n = need(p, "bore", "length"), _crank(p), _rev(p) * _RPM
    vd = math.pi / 4 * b * b * s
    shape = share(p, "shape", 1.0)
    disc = choice(p, "intake_type", ("piston", "rotary", "reed"), "piston")
    rows: dict[str, dict[str, Any]] = {}
    parts = [f"displacement {fmt_sig(vd * 1e6, 4)} cm3 at {fmt_sig(n, 5)} rpm"]
    default = {"exhaust": 180.0, "transfer": 126.0, "intake": 150.0}
    for name in ("exhaust", "transfer", "intake"):
        if name == "intake" and (disc != "piston"):
            if p.get("intake_height") is not None:
                raise _bad(
                    "intake_height belongs to a port opened by the piston (intake_type piston)."
                )
            continue
        deg, height = p.get(f"{name}_deg"), p.get(f"{name}_height")
        if deg is not None and height is not None:
            raise _bad(f"Give {name}_deg or {name}_height, not both.")
        if height is not None:
            h = need(p, f"{name}_height", "length")
            if h >= s:
                raise _bad(f"params.{name}_height must be below the stroke.")
            dur = 2 * _angle(h, r, rod) if name == "intake" else 2 * (180 - _angle(s - h, r, rod))
        else:
            dur = number(p, f"{name}_deg", None, default[name])
            if not 20 <= dur < 300:
                raise _bad(
                    f"params.{name}_deg is the whole angle in which the port is open, 20 to 300 degrees."
                )
            h = _depth(dur / 2, r, rod) if name == "intake" else s - _depth(180 - dur / 2, r, rod)
        # height open when the crank is half way to the full opening
        mid = (
            h - _depth(dur / 4, r, rod)
            if name == "intake"
            else _depth(180 - dur / 4, r, rod) - (s - h)
        )
        t = dur / (6 * n)
        lo, hi = _TARGET[name]
        want = (lo + hi) / 2 * (vd * 1e6) / t / 1e4 / (mid * shape)  # m
        row: dict[str, Any] = {
            "duration_deg": dur,
            "opens_after_top_deg": 180 - dur / 2 if name != "intake" else 360 - dur / 2,
            "height": h,
            "top_edge_from_top": s - h if name != "intake" else None,
            "open_time": t,
            "width_needed": want,
            "target": [lo, hi],
        }
        text = f"{name} {fmt_sig(dur, 4)} deg, {fmt_sig(h * 1e3, 4)} mm high"
        if p.get(f"{name}_width") is not None:
            w = need(p, f"{name}_width", "length")
            ta = w * mid * shape * 1e4 / (vd * 1e6) * t
            row |= {"width": w, "time_area": ta, "ok": bool(lo * 0.995 <= ta <= hi * 1.005)}
            verdict = "right" if row["ok"] else ("too small" if ta < lo else "large")
            text += f", time-area {ta:.6f} s cm2/cm3 ({verdict}, usual {lo:.5f} to {hi:.5f})"
        text += f", width for the usual value {fmt_sig(want * 1e3, 4)} mm"
        rows[name] = row
        parts.append(text)
        if name == "exhaust" and row.get("width", want) > 0.62 * b:
            ctx.warn(
                f"Exhaust {fmt_sig(100 * row.get('width', want) / b, 3)} % of the bore wide: above 62 % a single port "
                "catches the ring; up to 70 % with well rounded corners, otherwise a bridge or side ports."
            )
    blow = (rows["exhaust"]["duration_deg"] - rows["transfer"]["duration_deg"]) / 2
    trapped = vd * rows["exhaust"]["top_edge_from_top"] / s
    out: dict[str, Any] = {
        "displacement": vd,
        "ports": rows,
        "blowdown_deg": blow,
        "trapped_volume": trapped,
    }
    parts.append(f"blowdown {fmt_sig(blow, 3)} deg")
    if p.get("chamber_volume") is not None:
        vc = need(p, "chamber_volume", "volume")
        out |= {"compression_ratio": (vd + vc) / vc, "trapped_compression": (trapped + vc) / vc}
        parts.append(
            f"compression {fmt_sig(out['compression_ratio'], 4)} on the whole stroke, {fmt_sig(out['trapped_compression'], 4)} "
            "with the exhaust closed"
        )
    ctx.units = {"displacement": "m3", "trapped_volume": "m3"}
    ctx.formula = (
        "height from the exact slider-crank; time-area = width x height open at half of the opening angle / displacement x "
        "duration / (6 n)"
    )
    ctx.formatted = sentence(parts)
    if blow <= 0:
        ctx.warn(
            "The transfer ports open before the exhaust: burnt gas goes down into the crankcase."
        )
    elif blow < 20:
        ctx.warn(
            "Short blowdown: the pressure of the cylinder may still be high when the transfers open."
        )
    ctx.warn(
        "transfer_width is the sum of all the transfer ports, square to the flow. Heights and time-areas are a start: the "
        "direction of the transfers is decided on a flow bench."
    )
    return out


@op(
    "crankcase_pump",
    (
        "bore",
        "stroke",
        "volume",
        "ratio",
        "n",
        "transfer_deg",
        "transfer_area",
        "delivery_ratio",
        "reed_velocity",
    ),
)
def _crankcase(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    vd = math.pi / 4 * need(p, "bore", "length") ** 2 * need(p, "stroke", "length")
    if (p.get("volume") is None) == (p.get("ratio") is None):
        raise _bad(
            "Give volume, that of the crankcase with the piston at the top, or ratio, the primary compression wanted.",
            '{"bore": [54, "mm"], "stroke": [54.5, "mm"], "ratio": 1.45, "n": [9000, "rpm"]}',
        )
    if p.get("ratio") is not None:
        c = need(p, "ratio", None)
        if c <= 1:
            raise _bad("params.ratio is above 1, about 1.3 to 1.5.")
        v = vd * c / (c - 1)
    else:
        v = need(p, "volume", "volume")
        if v <= vd:
            raise _bad(
                "params.volume is that with the piston at the top: larger than the displacement."
            )
        c = v / (v - vd)
    n, dr = _rev(p), number(p, "delivery_ratio", None, 0.7)
    air = vd * dr * n  # a cycle in each turn
    out: dict[str, Any] = {
        "displacement": vd,
        "ratio": c,
        "volume_piston_up": v,
        "volume_piston_down": v - vd,
        "peak_pressure": 101325 * c**1.35,
        "air_flow": air,
        "reed_area": air * 2 / number(p, "reed_velocity", "velocity", 60.0),
    }
    parts = [
        f"primary compression {fmt_sig(c, 4)}: crankcase {fmt_sig(v * 1e6, 4)} cm3 with the piston up, "
        f"{fmt_sig((v - vd) * 1e6, 4)} cm3 with the piston down",
        f"at most {fmt_sig(out['peak_pressure'] / 1e5, 4)} bar absolute under the piston",
        f"air {fmt_sig(air * 1e3, 4)} L/s, open area of the reeds {fmt_sig(out['reed_area'] * 1e4, 4)} cm2",
    ]
    if p.get("transfer_area") is not None:
        t = number(p, "transfer_deg", None, 126.0) / 360 / n
        out["transfer_velocity"] = vd * dr / t / need(p, "transfer_area", "area")
        parts.append(f"mean speed in the transfers {fmt_sig(out['transfer_velocity'], 4)} m/s")
    ctx.units = {
        "displacement": "m3",
        "volume_piston_up": "m3",
        "volume_piston_down": "m3",
        "peak_pressure": "Pa",
        "air_flow": "m3/s",
        "reed_area": "m2",
        "transfer_velocity": "m/s",
    }
    ctx.formula = "ratio = V / (V - Vd); p = p0 ratio^1.35; reeds: air drawn in during half a turn at the speed given"
    ctx.formatted = sentence(parts)
    if not 1.2 <= c <= 1.6:
        ctx.warn(
            "Usual primary compression 1.3 to 1.5: outside, the pump gives little air or takes much work."
        )
    return out


@op(
    "expansion_chamber",
    (
        "exhaust_deg",
        "n",
        "wave_speed",
        "inlet_diameter",
        "port_area",
        "diffuser_deg",
        "baffle_deg",
        "header_factor",
        "stinger_factor",
        "area_ratio",
    ),
)
def _chamber(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    e = need(p, "exhaust_deg", None)
    if not 90 <= e <= 230:
        raise _bad(
            "params.exhaust_deg is the whole angle in which the exhaust is open, about 150 to 200."
        )
    if (p.get("inlet_diameter") is None) == (p.get("port_area") is None):
        raise _bad(
            "Give inlet_diameter of the pipe, or port_area of the exhaust port.",
            '{"exhaust_deg": 180, "n": [9000, "rpm"], "inlet_diameter": [38, "mm"]}',
        )
    if p.get("inlet_diameter") is not None:
        d1 = need(p, "inlet_diameter", "length")
    else:
        d1 = math.sqrt(1.125 * need(p, "port_area", "area") * 4 / math.pi)
    a = number(p, "wave_speed", "velocity", 1700 * 0.3048)
    tuned = a * e / 360 / _rev(p) / 2
    a1 = math.radians(number(p, "diffuser_deg", None, 8.0) / 2)
    a2 = math.radians(number(p, "baffle_deg", None, 16.0) / 2)
    if max(a1, a2) > math.radians(30):
        raise _bad(
            "diffuser_deg and baffle_deg are the whole angles of the cones: about 8 and 16 degrees."
        )
    d2 = d1 * math.sqrt(number(p, "area_ratio", None, 6.25))
    if d2 <= d1:
        raise _bad("params.area_ratio is above 1, about 6.25.")
    d3 = d1 * share(p, "stinger_factor", 0.60)
    whole = d2 / 2 / math.tan(a2)
    to_baffle = tuned - whole / 2
    header = d1 * number(p, "header_factor", None, 8.0)
    diffuser = (d2 - d1) / 2 / math.tan(a1)
    middle = to_baffle - header - diffuser
    out: dict[str, Any] = {
        "tuned_length": tuned,
        "inlet_diameter": d1,
        "header_length": header,
        "diffuser_length": diffuser,
        "belly_diameter": d2,
        "belly_length": middle,
        "baffle_length": (d2 - d3) / 2 / math.tan(a2),
        "stinger_diameter": d3,
        "stinger_length": 12 * d3,
        "length_to_baffle": to_baffle,
    }
    ctx.units = dict.fromkeys(out, "m")
    mm = {k: fmt_sig(v * 1e3, 4) for k, v in out.items()}
    ctx.formula = (
        "Lt = a E / (12 n) with E in degrees and n in rpm; D2^2 = 6.25 D1^2; mean reflection at half of the whole baffle cone; "
        "stinger 0.57 to 0.62 D1, 12 diameters long"
    )
    ctx.formatted = (
        f"Tuned length {mm['tuned_length']} mm from the piston face. Pipe {mm['inlet_diameter']} mm for "
        f"{mm['header_length']} mm; "
        f"diffuser {mm['diffuser_length']} mm up to {mm['belly_diameter']} mm; straight part {mm['belly_length']} mm; "
        "baffle cone "
        f"{mm['baffle_length']} mm down to {mm['stinger_diameter']} mm; outlet pipe {mm['stinger_length']} mm long."
    )
    if middle < 0:
        ctx.warn(
            "The parts are longer than the tuned length: a shorter header (header_factor 6), a wider diffuser angle or a "
            "smaller area_ratio is needed."
        )
    ctx.warn(
        "The header starts at the piston face: its length includes the duct in the cylinder. An outlet too narrow overheats "
        "the piston: start from the wide side and read the crown."
    )
    return out


_PISTON = {  # allowable stress Pa, conductivity W/(m K), crown to edge K, density
    "aluminium": (70e6, 160.0, 75.0, 2700.0),
    "cast_iron": (38e6, 46.6, 220.0, 7200.0),
    "steel": (80e6, 40.0, 220.0, 7800.0),
}


@op(
    "piston_design",
    (
        "bore",
        "p",
        "material",
        "stress",
        "heat",
        "stroke",
        "rod",
        "side_pressure",
        "T_piston",
        "T_cylinder",
        "expansion_piston",
        "expansion_cylinder",
        "running_clearance",
        "force_ratio",
    ),
)
def _piston(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b, pr = need(p, "bore", "length"), need(p, "p", "pressure")
    kind = choice(p, "material", tuple(_PISTON), "aluminium")
    allow, k, dt, _ = _PISTON[kind]
    allow = number(p, "stress", "pressure", allow)
    crown = b * math.sqrt(3 * pr / (16 * allow))
    force = pr * math.pi / 4 * b * b
    out: dict[str, Any] = {"gas_force": force, "crown_strength": crown}
    parts = [
        f"gas force {fmt_sig(force / 1e3, 4)} kN; crown at least {fmt_sig(crown * 1e3, 4)} mm for the strength ({kind}, "
        f"{fmt_sig(allow / 1e6, 4)} MPa)"
    ]
    if p.get("heat") is not None:
        out["crown_heat"] = need(p, "heat", "power") / (4 * math.pi * k * dt)
        parts.append(f"{fmt_sig(out['crown_heat'] * 1e3, 4)} mm to carry the heat away")
    out["crown_thickness"] = max(crown, out.get("crown_heat", 0.0))
    if p.get("force_ratio") is not None:
        ratio = share(p, "force_ratio")
    elif p.get("stroke") is not None:
        _, r, rod = _crank(p)
        ratio = (
            math.tan(math.asin(r / rod)) * 0.4
        )  # the pressure is well below its peak when the rod leans most
    else:
        ratio = 0.1
    side = ratio * force
    out |= {
        "side_force": side,
        "skirt_length": side / (number(p, "side_pressure", "pressure", 0.45e6) * b),
    }
    parts.append(
        f"side force about {fmt_sig(side, 4)} N, skirt {fmt_sig(out['skirt_length'] * 1e3, 4)} mm long"
    )
    ap = number(p, "expansion_piston", "thermal_expansion", 21e-6 if kind == "aluminium" else 11e-6)
    ac = number(p, "expansion_cylinder", "thermal_expansion", 11e-6)
    tp, tc = number(p, "T_piston", None, 200.0), number(p, "T_cylinder", None, 120.0)
    run = _opt(p, "running_clearance", "length", 0.0003 * b)
    hot = b * (1 + ac * (tc - 20))
    cold = (hot - run) / (1 + ap * (tp - 20))
    out |= {"cold_clearance": b - cold, "cold_diameter": cold}
    parts.append(
        f"play at 20 C {fmt_sig((b - cold) * 1e3, 3)} mm on the diameter, for {fmt_sig(run * 1e3, 3)} mm when hot"
    )
    ctx.units = {
        "gas_force": "N",
        "crown_strength": "m",
        "crown_heat": "m",
        "crown_thickness": "m",
        "side_force": "N",
        "skirt_length": "m",
        "cold_clearance": "m",
        "cold_diameter": "m",
    }
    ctx.formula = (
        "crown = D sqrt(3 p / (16 stress)), or H / (12.57 k dT); skirt = side force / (pressure D); play from the two thermal "
        "expansions"
    )
    ctx.formatted = sentence(parts)
    ctx.warn(
        "First sizing: a ribbed crown can be thinner, a two-stroke piston runs hotter (T_piston up to about 250 C at the skirt "
        "near the exhaust). Temperatures in C, assumed when not given."
    )
    return out


@op(
    "piston_pin",
    (
        "force",
        "p",
        "bore",
        "d",
        "d_i",
        "length",
        "small_end",
        "bearing_pressure",
        "stress",
        "ratio",
    ),
)
def _pin(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f = _load(p)
    allow, press = (
        number(p, "stress", "pressure", 140e6),
        number(p, "bearing_pressure", "pressure", 25e6),
    )
    length = (
        need(p, "length", "length") if p.get("length") is not None else need(p, "bore", "length")
    )
    small = number(p, "small_end", "length", 0.45 * length)
    if small >= length:
        raise _bad("params.small_end, the width of the rod on the pin, is shorter than the pin.")
    hollow = _opt(p, "ratio", None, 0.6)
    if p.get("d") is not None:
        d = need(p, "d", "length")
        di = _opt(p, "d_i", "length", 0.0)
    else:
        if hollow >= 1:
            raise _bad("params.ratio is the inner diameter over the outer one, below 1.")
        moment = f * length / 8
        d = max(f / (press * small), (32 * moment / (math.pi * allow * (1 - hollow**4))) ** (1 / 3))
        di = hollow * d
    if di >= d:
        raise _bad("params.d_i must be smaller than d.")
    z = math.pi / 32 * (d**4 - di**4) / d
    out = {
        "force": f,
        "d": d,
        "d_i": di,
        "bearing_pressure": f / (d * small),
        "bending_stress": f * length / 8 / z,
        "shear_stress": f / 2 / (math.pi / 4 * (d * d - di * di)),
        "mass": 7850 * math.pi / 4 * (d * d - di * di) * length,
    }
    ok = out["bending_stress"] <= allow * 1.0001 and out["bearing_pressure"] <= press * 1.0001
    ctx.units = {
        "force": "N",
        "d": "m",
        "d_i": "m",
        "bearing_pressure": "Pa",
        "bending_stress": "Pa",
        "shear_stress": "Pa",
        "mass": "kg",
    }
    ctx.formula = "M = F L / 8; stress = 32 M d / (pi (d^4 - di^4)); pressure = F / (d x width of the small end)"
    ctx.formatted = (
        f"Pin {fmt_sig(d * 1e3, 4)} x {fmt_sig(di * 1e3, 4)} mm, {fmt_sig(length * 1e3, 4)} mm long, for "
        f"{fmt_sig(f / 1e3, 4)} kN: "
        f"bending {fmt_sig(out['bending_stress'] / 1e6, 4)} MPa, shear {fmt_sig(out['shear_stress'] / 1e6, 4)} MPa, "
        f"{fmt_sig(out['bearing_pressure'] / 1e6, 4)} MPa on the small end: {'suitable' if ok else 'NOT enough'}."
    )
    if not ok:
        ctx.warn("The pin passes the stress or the pressure allowed: a larger d or a thicker wall.")
    return out | {"ok": bool(ok)}


@op(
    "piston_rings",
    (
        "bore",
        "wall_pressure",
        "stress",
        "rings",
        "T_ring",
        "T_cylinder",
        "expansion",
        "gap_hot",
    ),
)
def _rings(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b = need(p, "bore", "length")
    pw, allow = (
        number(p, "wall_pressure", "pressure", 0.035e6),
        number(p, "stress", "pressure", 90e6),
    )
    t = b * math.sqrt(3 * pw / allow)
    al = number(p, "expansion", "thermal_expansion", 11e-6)
    tr, tc = number(p, "T_ring", None, 200.0), number(p, "T_cylinder", None, 120.0)
    hot = _opt(p, "gap_hot", "length", 0.0005 * b)
    gap = hot + math.pi * b * al * (tr - tc)
    rings = integer({"rings": p.get("rings", 2)}, "rings")
    out = {
        "radial_thickness": t,
        "axial_thickness_max": t,
        "axial_thickness_min": min(t, max(0.7 * t, b / (10 * rings))),
        "cold_gap": gap,
        "groove_depth": t + 0.4e-3,
    }
    ctx.units = dict.fromkeys(out, "m")
    ctx.formula = "t = D sqrt(3 pw / stress); gap = hot gap + pi D alpha (T_ring - T_cylinder)"
    ctx.formatted = (
        f"Ring {fmt_sig(t * 1e3, 3)} mm deep, {fmt_sig(out['axial_thickness_min'] * 1e3, 3)} to {fmt_sig(t * 1e3, 3)} "
        "mm high; end gap "
        f"{fmt_sig(gap * 1e3, 3)} mm in the cylinder at 20 C; groove {fmt_sig(out['groove_depth'] * 1e3, 3)} mm deep."
    )
    ctx.warn(
        "Cast iron rings of the textbooks; modern steel rings are thinner (1 to 1.5 mm): follow the maker. Without the end gap "
        "the hot ring locks and breaks. A two-stroke needs a pin that stops the ring from turning into a port."
    )
    return out


@op(
    "connecting_rod",
    (
        "force",
        "p",
        "bore",
        "stroke",
        "rod",
        "n",
        "reciprocating_mass",
        "t",
        "area",
        "I",
        "yield_stress",
        "ultimate_stress",
        "fatigue_limit",
        "safety",
        "rankine",
        "rho",
        "bolts",
        "bolt_stress",
        "kf",
    ),
)
def _conrod(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f = _load(p)
    if p.get("rod") is None:
        raise _bad("Missing params.rod, the length between the centres.")
    _, r, length = _crank(p)
    w = 2 * math.pi * _rev(p)
    m = need(p, "reciprocating_mass", "mass")
    inertia = m * w * w * r * (1 + r / length)
    sy = number(p, "yield_stress", "pressure", 320e6)
    su = number(p, "ultimate_stress", "pressure", 1.6 * sy)
    se = number(p, "fatigue_limit", "pressure", 0.4 * su)
    sf, c = number(p, "safety", None, 5.0), number(p, "rankine", None, 1 / 7500)
    given = p.get("area") is not None
    if given:
        area, inert = need(p, "area", "area"), need(p, "I", "area_moment")
        t = None
    else:
        if p.get("t") is not None:
            t = need(p, "t", "length")
        else:
            # I-section 4t x 5t: A = 11 t^2, I = 419/12 t^4; Rankine solved for t^2
            q = f * sf / sy / 11
            g = c * length**2 * 11 * 12 / 419
            t = math.sqrt((q + math.sqrt(q * q + 4 * q * g)) / 2)
        area, inert = 11 * t * t, 419 / 12 * t**4
    k2 = inert / area
    buckling = sy * area / (1 + c * length**2 / k2)
    push, pull = f / area, inertia / area
    mean, alt = (pull - push) / 2, (pull + push) / 2
    kf = number(p, "kf", None, 1.5)
    goodman = 1 / (kf * alt / se + max(mean, 0.0) / su)
    out: dict[str, Any] = {
        "gas_force": f,
        "inertia_force": inertia,
        "area": area,
        "buckling_load": buckling,
        "buckling_safety": buckling / f,
        "compression_stress": push,
        "tension_stress": pull,
        "fatigue_safety": goodman,
    }
    parts = [
        f"gas pushes with {fmt_sig(f / 1e3, 4)} kN, inertia pulls with {fmt_sig(inertia / 1e3, 4)} kN at the top dead centre",
    ]
    if t is not None:
        out |= {"t": t, "width": 4 * t, "height": 5 * t}
        whip = (
            number(p, "rho", "density", 7850.0)
            * area
            * length
            * w
            * w
            * r
            * length
            / (9 * math.sqrt(3))
        )
        out["whip_stress"] = whip / (inert / (2.5 * t))
        parts.append(
            f"I-section {fmt_sig(4 * t * 1e3, 4)} x {fmt_sig(5 * t * 1e3, 4)} mm, {fmt_sig(t * 1e3, 4)} mm thick"
        )
    parts += [
        f"buckling load {fmt_sig(buckling / 1e3, 4)} kN, safety {fmt_sig(buckling / f, 4)}",
        f"stress from -{fmt_sig(push / 1e6, 4)} to +{fmt_sig(pull / 1e6, 4)} MPa, fatigue safety {fmt_sig(goodman, 3)}",
    ]
    bolts = _opt(p, "bolts", None, 2.0)
    if bolts:
        core = math.sqrt(
            inertia * 4 / (math.pi * number(p, "bolt_stress", "pressure", 60e6) * bolts)
        )
        out |= {"bolt_core_diameter": core, "bolt_diameter": core / 0.84}
        parts.append(
            f"{fmt_sig(bolts, 2)} bolts of the big end with a core of {fmt_sig(core * 1e3, 4)} mm, about "
            f"M{math.ceil(core / 0.84 * 1e3 - 0.05)}"
        )
    ctx.units = {
        "gas_force": "N",
        "inertia_force": "N",
        "area": "m2",
        "buckling_load": "N",
        "compression_stress": "Pa",
        "tension_stress": "Pa",
        "whip_stress": "Pa",
        "t": "m",
        "width": "m",
        "height": "m",
        "bolt_core_diameter": "m",
        "bolt_diameter": "m",
    }
    ctx.formula = (
        "F = m w^2 r (1 + r / L); Rankine W = sy A / (1 + a (L / k)^2), a = 1/7500; I-section 4t x 5t; Goodman with the "
        "stress range between gas and inertia"
    )
    ctx.formatted = sentence(parts)
    if bolts and out["bolt_diameter"] < 6e-3:
        ctx.warn(
            "The inertia alone asks for very small bolts: in practice at least M6 or M7, because their preload must keep the "
            "cap closed and the bearing in place."
        )
    if buckling / f < 0.999 * sf:
        ctx.warn(f"Buckling safety below {sf:g}: a thicker section is needed.")
    if goodman < 1.5:
        ctx.warn(
            "Fatigue safety below 1.5: at this speed the rod breaks after a finite life. Larger section, better steel "
            "or lighter piston."
        )
    ctx.warn(
        "The big end of a two-stroke is in one piece on a pressed pin: no bolts (bolts 0). reciprocating_mass is piston, rings, "
        "pin and about a third of the rod."
    )
    return out


@op(
    "crankshaft",
    (
        "force",
        "p",
        "bore",
        "stroke",
        "rod",
        "span",
        "p_torque",
        "angle_deg",
        "pin_d",
        "pin_length",
        "journal_d",
        "bending_stress",
        "shear_stress",
        "bearing_pressure",
        "flywheel_moment",
        "web_t",
        "web_w",
    ),
)
def _crankshaft(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f = _load(p)
    _, r, rod = _crank(p)
    bore = need(p, "bore", "length")
    span = number(p, "span", "length", 2 * bore)
    sb, ss = (
        number(p, "bending_stress", "pressure", 75e6),
        number(p, "shear_stress", "pressure", 35e6),
    )
    pb = number(p, "bearing_pressure", "pressure", 10e6)
    a = math.radians(number(p, "angle_deg", None, 30.0))
    # the pressure falls quickly after the top dead centre
    f2 = number(p, "p_torque", "pressure", 0.45 * f / (math.pi / 4 * bore * bore)) * (
        math.pi / 4 * bore * bore
    )
    phi = math.asin(r / rod * math.sin(a))
    fq = f2 / math.cos(phi)
    ft, fr = fq * math.sin(a + phi), fq * math.cos(a + phi)
    torque = ft * r
    m1 = f * span / 4
    d1 = (32 * m1 / (math.pi * sb)) ** (1 / 3)
    te_pin = math.hypot(abs(fr) * span / 4, ft / 2 * r)
    d2 = (16 * te_pin / (math.pi * ss)) ** (1 / 3)
    d = number(p, "pin_d", "length", max(d1, d2))
    lp = number(p, "pin_length", "length", f / (d * pb))
    t = number(p, "web_t", "length", 0.65 * d + 6.35e-3)
    wide = number(p, "web_w", "length", 1.125 * d + 12.7e-3)
    arm = span / 2 - lp / 2 - t / 2
    if arm <= 0:
        raise _bad(
            "The pin and the webs do not fit between the bearings: a longer span or a shorter pin_length."
        )
    web = f / 2 * arm / (wide * t * t / 6) + f / 2 / (wide * t)
    mj = math.hypot(ft, fr) / 2 * (span / 2 + lp / 2 + t / 2) - fq * (lp / 2 + t / 2)
    mf = _opt(p, "flywheel_moment", "torque", 0.0)
    te = math.hypot(max(abs(mj), mf), torque)
    dj = (16 * te / (math.pi * ss)) ** (1 / 3)
    j = number(p, "journal_d", "length", dj)
    out: dict[str, Any] = {
        "gas_force": f,
        "rod_force": fq,
        "tangential_force": ft,
        "radial_force": fr,
        "torque": torque,
        "pin_bending_moment": m1,
        "pin_d_top": d1,
        "pin_d_torque": d2,
        "pin_d": d,
        "pin_length": lp,
        "pin_bending_stress": 32 * m1 / (math.pi * d**3),
        "pin_shear_stress": 16 * te_pin / (math.pi * d**3),
        "web_t": t,
        "web_w": wide,
        "web_stress": web,
        "journal_moment": te,
        "journal_d": j,
        "journal_shear_stress": 16 * te / (math.pi * j**3),
        "overlap": (d + j) / 2 - r,
    }
    ok = (
        out["pin_bending_stress"] <= sb * 1.0001
        and out["pin_shear_stress"] <= ss * 1.0001
        and out["journal_shear_stress"] <= ss * 1.0001
        and web <= sb * 1.0001
    )
    out["ok"] = bool(ok)
    ctx.units = {k: "N" for k in ("gas_force", "rod_force", "tangential_force", "radial_force")} | {
        "torque": "N*m",
        "pin_bending_moment": "N*m",
        "journal_moment": "N*m",
    }
    ctx.units |= dict.fromkeys(
        (
            "pin_d_top",
            "pin_d_torque",
            "pin_d",
            "pin_length",
            "web_t",
            "web_w",
            "journal_d",
            "overlap",
        ),
        "m",
    )
    ctx.units |= dict.fromkeys(
        ("pin_bending_stress", "pin_shear_stress", "web_stress", "journal_shear_stress"), "Pa"
    )
    ctx.formula = (
        "top dead centre: M = F span / 4, d = (32 M / (pi stress))^(1/3); largest torque: FQ = F / cos(phi), FT = FQ "
        "sin(a + phi), Te "
        "= sqrt(M^2 + T^2), d = (16 Te / (pi shear))^(1/3)"
    )
    ctx.formatted = (
        f"Crank pin {fmt_sig(d * 1e3, 4)} mm by {fmt_sig(lp * 1e3, 4)} mm, webs {fmt_sig(t * 1e3, 4)} x "
        f"{fmt_sig(wide * 1e3, 4)} mm, main "
        f"journals {fmt_sig(j * 1e3, 4)} mm; largest torque {fmt_sig(torque, 4)} N m; pin "
        f"{fmt_sig(out['pin_bending_stress'] / 1e6, 4)} MPa "
        f"bending, journal {fmt_sig(out['journal_shear_stress'] / 1e6, 4)} MPa shear, webs {fmt_sig(web / 1e6, 4)} MPa: "
        f"{'suitable' if ok else 'NOT enough'}."
    )
    if not ok:
        ctx.warn(
            "A stress is above the allowed value: larger diameters or webs, or a better steel with its own stresses."
        )
    ctx.warn(
        "One crank between two bearings, static loads and low allowable stresses that cover fatigue; the inertia of the piston, "
        "which unloads the pin at the top, is left out. Fillets, oil holes and torsional vibration need their own "
        "check. A pressed "
        "crank of a two-stroke: also interference_fit on the pin."
    )
    return out


@op(
    "flywheel_size",
    (
        "energy_swing",
        "fluctuation",
        "n",
        "inertia",
        "D",
        "width",
        "D_i",
        "rho",
        "stress",
        "poisson",
    ),
)
def _flywheel(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    w = 2 * math.pi * _rev(p)
    if (p.get("inertia") is None) == (p.get("energy_swing") is None):
        raise _bad(
            "Give inertia, or energy_swing (from crank_torque) with fluctuation.",
            '{"energy_swing": 386, "fluctuation": 0.02, "n": [3000, "rpm"], "D": 0.3}',
        )
    if p.get("inertia") is not None:
        j = need(p, "inertia", "mass_moment")
    else:
        j = need(p, "energy_swing", "energy") / (share(p, "fluctuation", 0.02) * w * w)
    d, di, rho = (
        need(p, "D", "length"),
        _opt(p, "D_i", "length", 0.0),
        number(p, "rho", "density", 7850.0),
    )
    if di >= d:
        raise _bad("params.D_i must be smaller than D.")
    per_width = math.pi / 32 * rho * (d**4 - di**4)
    width = number(p, "width", "length", j / per_width)
    nu = number(p, "poisson", None, 0.3)
    ro, ri = d / 2, di / 2
    if ri:
        stress = (3 + nu) / 4 * rho * w * w * (ro * ro + (1 - nu) / (3 + nu) * ri * ri)
    else:
        stress = (3 + nu) / 8 * rho * w * w * ro * ro
    allow = number(p, "stress", "pressure", 80e6)
    out = {
        "inertia_needed": j,
        "inertia": per_width * width,
        "width": width,
        "mass": math.pi / 4 * rho * (d * d - di * di) * width,
        "rim_speed": w * ro,
        "stress": stress,
        "highest_rpm": w * math.sqrt(allow / stress) * 30 / math.pi,
        "energy": per_width * width * w * w / 2,
    }
    ctx.units = {
        "inertia_needed": "kg*m2",
        "inertia": "kg*m2",
        "width": "m",
        "mass": "kg",
        "rim_speed": "m/s",
        "stress": "Pa",
        "highest_rpm": "rpm",
        "energy": "J",
    }
    ctx.formula = (
        "J = dE / (c w^2); J = pi rho b (D^4 - d^4) / 32; stress at the centre of a disc (3 + v) / 8 rho w^2 R^2, or at the hole "
        "of a ring"
    )
    ctx.formatted = (
        f"Flywheel {fmt_sig(d * 1e3, 4)} mm, {fmt_sig(width * 1e3, 4)} mm wide, {fmt_sig(out['mass'], 4)} kg, "
        f"{fmt_sig(out['inertia'], 4)} kg m2 "
        f"(needed {fmt_sig(j, 4)}); rim at {fmt_sig(w * ro, 4)} m/s, stress {fmt_sig(stress / 1e6, 4)} MPa, at most "
        f"{fmt_sig(out['highest_rpm'], 5)} rpm for {fmt_sig(allow / 1e6, 4)} MPa."
    )
    if stress > allow:
        ctx.warn(
            "The flywheel can burst: a smaller diameter, or a material with a proven strength."
        )
    if out["inertia"] < 0.999 * j:
        ctx.warn("Less inertia than needed: the speed will change more than allowed.")
    return out


@op(
    "cylinder_head",
    (
        "bore",
        "p",
        "head_stress",
        "wall_stress",
        "studs",
        "stud_stress",
        "gasket_d",
        "preload_share",
        "wear",
        "gasket_width",
        "gasket_y",
        "gasket_m",
        "T_head",
        "T_block",
        "expansion_head",
        "expansion_block",
        "head_length",
        "head_height",
        "T_difference",
    ),
)
def _head(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b, pr = need(p, "bore", "length"), need(p, "p", "pressure")
    head = b * math.sqrt(0.1 * pr / number(p, "head_stress", "pressure", 42e6))
    wall = pr * b / (2 * number(p, "wall_stress", "pressure", 40e6)) + _opt(
        p, "wear", "length", 1.5e-3
    )
    seal = number(p, "gasket_d", "length", b)
    if seal < b:
        raise _bad("params.gasket_d, where the gas is sealed, is not smaller than the bore.")
    force = pr * math.pi / 4 * seal**2
    z = integer({"studs": p.get("studs", 4)}, "studs")
    core = math.sqrt(4 * force / (math.pi * z * number(p, "stud_stress", "pressure", 65e6)))
    d = core / 0.84
    circle = seal + 3 * d
    pitch = math.pi * circle / z
    out = {
        "head_thickness": head,
        "wall_thickness": wall,
        "gas_force": force,
        "force_each": force / z,
        "preload_each": force / z * number(p, "preload_share", None, 1.5),
        "stud_core": core,
        "stud_diameter": d,
        "bolt_circle": circle,
        "pitch": pitch,
        "pitch_ok": bool(pitch <= 28.5 * math.sqrt(d * 1e3) / 1e3),
    }
    text = ""
    if p.get("gasket_width") is not None:  # D185: ASME m and y of the gasket
        wide, y = need(p, "gasket_width", "length"), need(p, "gasket_y", "pressure")
        ring = math.pi * (seal + wide) * wide
        seat = ring * y
        run = (
            pr * math.pi / 4 * (seal + 2 * wide) ** 2
            + 2 * ring * number(p, "gasket_m", None, 3.0) * pr / 2
        )
        out |= {"clamp_seating": seat, "clamp_running": run, "clamp_each": max(seat, run) / z}
        text += f" The gasket needs {fmt_sig(max(seat, run) / z / 1e3, 4)} kN for each stud."
    if p.get("T_head") is not None:
        a1, a2 = (
            number(p, "expansion_head", "thermal_expansion", 23e-6),
            number(p, "expansion_block", "thermal_expansion", 11e-6),
        )
        far = need(p, "head_length", "length")
        cold_t = 293.15
        warm_1, warm_2 = (
            temperature(p, "T_head") or cold_t,
            temperature(p, "T_block", need=False) or 363.15,
        )
        out["slide"] = abs(a1 * (warm_1 - cold_t) - a2 * (warm_2 - cold_t)) * far / 2
        text += f" Hot, its ends slide by {fmt_sig(out['slide'] * 1e3, 3)} mm on the block."
        if out["slide"] > 0.1e-3:
            ctx.warn(
                "The head slides on the gasket at every warming: a multi-layer steel gasket, smooth faces (Ra "
                "0.8 um), studs in clearance holes."
            )
        if p.get("T_difference") is not None:
            # hotter on the side of the flame: a free plate bends into an arc
            bow = (
                a1 * need(p, "T_difference", None) * far**2 / (8 * need(p, "head_height", "length"))
            )
            out["bow_free"] = bow
            text += f" Free, it would bow by {fmt_sig(bow * 1e3, 3)} mm: the studs hold it flat."
            if bow > 0.05e-3:
                ctx.warn(
                    "The bow is more than the 0.05 mm that a gasket forgives: more studs near the hot spots, "
                    "more water over the chamber, a stiffer head."
                )
    ctx.units = (
        dict[str, str]()
        | dict.fromkeys(
            (
                "head_thickness",
                "wall_thickness",
                "stud_core",
                "stud_diameter",
                "bolt_circle",
                "pitch",
            ),
            "m",
        )
        | dict.fromkeys(
            (
                "gas_force",
                "force_each",
                "preload_each",
                "clamp_seating",
                "clamp_running",
                "clamp_each",
            ),
            "N",
        )
        | dict.fromkeys(("slide", "bow_free"), "m")
    )
    ctx.formula = (
        "head = D sqrt(0.1 p / stress); wall = p D / (2 stress) + wear; "
        "studs: pi/4 D^2 p = z pi/4 dc^2 stress, d = dc / 0.84"
    )
    ctx.formatted = (
        f"Head at least {fmt_sig(head * 1e3, 4)} mm thick, wall {fmt_sig(wall * 1e3, 4)} mm; gas force "
        f"{fmt_sig(force / 1e3, 4)} kN on {z} studs of "
        f"at least {fmt_sig(d * 1e3, 4)} mm, preload {fmt_sig(out['preload_each'] / 1e3, 4)} kN each, on a circle of "
        f"{fmt_sig(circle * 1e3, 4)} mm.{text}"
    )
    ctx.units = {k: u for k, u in ctx.units.items() if k in out}
    if not out["pitch_ok"]:
        ctx.warn("The studs are far apart: the gasket can leak between them. More studs.")
    ctx.warn(
        "Low allowable stresses of the textbooks, for cast iron and common studs. With class 8.8 or 10.9 studs give their "
        "stud_stress. The torque comes from bolted_joint."
    )
    return out


@op(
    "engine_cooling",
    (
        "power",
        "efficiency",
        "heat_share",
        "type",
        "dT",
        "cp",
        "rho",
        "air_speed",
        "h",
        "fin_efficiency",
        "T_wall",
        "T_air",
        "radiator_U",
        "dT_radiator",
    ),
)
def _cooling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pw, eta = need(p, "power", "power"), share(p, "efficiency", 0.25)
    part = share(p, "heat_share", 0.28)
    if eta + part > 1:
        raise _bad("efficiency and heat_share are shares of the same fuel: together at most 1.")
    q = pw / eta * part
    out: dict[str, Any] = {"fuel_power": pw / eta, "heat": q}
    ctx.units = {"fuel_power": "W", "heat": "W"}
    parts = [f"{fmt_sig(q / 1e3, 4)} kW of heat to carry away"]
    if choice(p, "type", ("water", "air"), "water") == "water":
        flow = q / (number(p, "cp", "specific_heat", 3800.0) * number(p, "dT", None, 8.0))
        area = q / (
            number(p, "radiator_U", "heat_transfer_coefficient", 60.0)
            * number(p, "dT_radiator", None, 50.0)
        )
        out |= {
            "coolant_flow": flow,
            "coolant_volume_flow": flow / number(p, "rho", "density", 1030.0),
            "radiator_area": area,
        }
        ctx.units |= {
            "coolant_flow": "kg/s",
            "coolant_volume_flow": "m3/s",
            "radiator_area": "m2",
        }
        parts.append(
            f"coolant {fmt_sig(out['coolant_volume_flow'] * 6e4, 4)} L/min, about {fmt_sig(area, 3)} m2 of radiator "
            "surface on the "
            "side of the air"
        )
    else:
        v = _opt(p, "air_speed", "velocity", 10.0)
        h = (
            need(p, "h", "heat_transfer_coefficient")
            if p.get("h") is not None
            else (5.7 + 3.8 * v if v < 5 else 6.47 * v**0.78)
        )
        d = number(p, "T_wall", None, 180.0) - number(p, "T_air", None, 30.0)
        if d <= 0:
            raise _bad("params.T_wall, the root of the fins, must be above T_air (both in C).")
        out |= {"h": h, "fin_area": q / (h * share(p, "fin_efficiency", 0.7) * d)}
        ctx.units |= {"h": "W/(m2*K)", "fin_area": "m2"}
        parts.append(
            f"with {fmt_sig(h, 3)} W/(m2 K) the fins need {fmt_sig(out['fin_area'] * 1e4, 4)} cm2 of surface, both sides counted"
        )
    ctx.formula = "Q = P / efficiency x share; water m = Q / (cp dT); fins A = Q / (h eta dT), h = 6.47 v^0.78 above 5 m/s"
    ctx.formatted = sentence(parts)
    ctx.warn(
        "Shares and coefficients are usual values: about 25 to 30 % of the fuel goes to the cooling, more in a small engine."
    )
    return out
