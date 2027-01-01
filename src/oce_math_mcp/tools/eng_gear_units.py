"""eng_calc: whole gear units of every family (D197): several stages in line, parallel or at a right angle, plastic worm wheel,
compound planetary with two rings, hollow shaft and torque arm, radial loads, service factor, friction variator, ratchet, rack.

Formulas: worm (Niemann, VDI 2736-3): efficiency tan g/tan(g + r), r = atan(mu/cos a); compound planetary by the balance of
powers seen from the carrier; radial load 2 T f/D with the factors of gear motor catalogues (pinion 1.1, chain 1.4, V belt 1.7,
flat belt 2.5); service factors of AGMA 6010 as printed in catalogues, load classes by the ratio of the inertias.
"""

from __future__ import annotations

import itertools
import math
from typing import Any

from ..envelope import Ctx
from .common import yes_no
from .eng_base import celsius, choice, fmt_sig, integer, need
from .eng_design import number, op, sentence, share
from .eng_gearbox import (  # pyright: ignore[reportPrivateUsage]
    _FRICTION,
    _MODULES,  # pyright: ignore[reportPrivateUsage]
    LAYER_WARNING,
    _plastic,
    _Try,
    _warm,
    load_case,
    loss_factor,
    root_factors,
    size_pairs,
)
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt

_RPM = 30 / math.pi


# ------------------------------------------------------------------ several stages


def _splits(total: float, n: int) -> list[tuple[float, ...]]:
    """Ways to share a ratio among the stages: the same everywhere, or more in the first ones, which carry less torque."""
    if n == 1:
        return [(total,)]
    mean = total ** (1 / n)
    out = []
    for tilt in (0.0, 0.1, 0.2, 0.35, 0.5):
        steps = [mean ** (1 + tilt * (1 - 2 * k / (n - 1))) for k in range(n)]
        if all(1.5 <= s <= 7 for s in steps):
            out.append(tuple(steps))
    return out


def _stage(q: dict[str, Any], ratio: float, a: float | None, wide: float) -> _Try | None:
    """The smallest pair for a stage; with a, only pairs on that centre distance."""
    if a is None:
        found = size_pairs(q, lambda z: round(z * ratio), [17, 19, 21, 24, 28], wide, 1.0)
        return found[0] if found else None
    best: _Try | None = None
    for m in _MODULES:
        total = 2 * a * math.cos(math.radians(q["beta"])) / (m / 1e3)
        if abs(total - round(total)) > 1e-6:
            continue
        whole = round(total)
        z1 = round(whole / (1 + ratio))
        if z1 < 15:
            continue
        for t in size_pairs(q, lambda z, s=whole: s - z, [z1], wide, 1.0, (m,)):
            if best is None or t.b < best.b:
                best = t
    return best


@op(
    "gear_train",
    (
        "P",
        "T1",
        "n1",
        "ratio",
        "stages",
        "layout",
        "teeth",
        "beta_deg",
        "material1",
        "material2",
        "E1",
        "E2",
        "strength1",
        "strength2",
        "softening1",
        "softening2",
        "print_axis",
        "layer_share",
        "lubrication",
        "mu",
        "hours",
        "cycles",
        "ambient",
        "duty",
        "K_A",
        "safety",
        "reversing",
        "b_max",
        "play",
        "tolerance",
    ),
)
def _train(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    target = need(p, "ratio", None)
    layout = choice(p, "layout", ("parallel", "inline", "right_angle"), "parallel")
    own = {
        k: v
        for k, v in p.items()
        if k not in ("ratio", "stages", "layout", "b_max", "play", "tolerance")
    }
    if layout == "right_angle" and p.get("teeth") == "bevel":
        raise _bad(
            "params.teeth are those of the cylindrical stages: with layout right_angle the first stage is bevel."
        )
    base = load_case(own)
    wide, tol = number(p, "b_max", "length", 0.05), _opt(p, "tolerance", None, 0.05)
    play = _opt(p, "play", "length", 1.5e-4)
    least = 2 if layout != "parallel" else 1
    counts = (
        [_count(p, "stages", 2)]
        if p.get("stages") is not None
        else [n for n in (1, 2, 3, 4) if n >= least]
    )
    if counts[0] < least or counts[0] > 4:
        raise _bad(f"params.stages: {least} to 4 for this layout.")
    if target < 1.5:
        raise _bad("params.ratio: 1.5 or more, turns of the motor for one of the output.")
    best: tuple[float, list[_Try], float] | None = None
    for n in counts:
        for split in _splits(target, n):
            found = _solve(base, split, layout, wide)
            if found is None:
                continue
            real = math.prod(t.z[1] / t.z[0] for t in found)
            if abs(real / target - 1) > tol:
                continue
            bulk = sum(t.bulk for t in found)
            if best is None or bulk < best[0]:
                best = (bulk, found, real)
        if best is not None and (
            p.get("stages") is not None or n * 1.0 >= math.log(target) / math.log(5)
        ):
            break
    if best is None:
        raise _bad(
            "No train holds within these limits: more stages, a larger b_max or tolerance, a stronger plastic, "
            "less torque; an inline "
            "layout needs the same centre distance in the last two stages."
        )
    _, chain, real = best
    speed, torque, eta, rows = base["w"] * _RPM, base["T"], 1.0, []
    behind = real
    loose = 0.0
    for k, t in enumerate(chain):
        r = t.z[1] / t.z[0]
        keep = (1 - t.lost / (t.ft * t.v)) * 0.99
        eta *= keep
        behind /= r
        wheel = (t.m * t.z[1] if t.cone else t.g.d[1]) / 2
        loose += play / wheel / behind
        rows.append(
            {
                "teeth": "bevel" if t.cone else base["teeth"],
                "m": t.m,
                "z1": t.z[0],
                "z2": t.z[1],
                "b": t.b,
                **({"cone_distance": t.cone} if t.cone else {"a": t.g.a}),
                "T1": torque,
                "n1_rpm": speed,
                "safety": t.worst,
                "tooth_temperature": max(t.temps),
            }
        )
        speed /= r
        torque *= r * keep
        del k
    out: dict[str, Any] = {
        "ratio": real,
        "stages": rows,
        "T_out": torque,
        "n_out": speed,
        "efficiency": eta,
        "backlash_deg": math.degrees(loose),
        "length": sum(t.b for t in chain) + 0.008 * (len(chain) + 1),
        "safety": min(t.worst for t in chain),
    }
    words = [
        f"{len(chain)} stage{'s' if len(chain) > 1 else ''}, {layout.replace('_', ' ')}, ratio {fmt_sig(real, 5)}: "
        + "; ".join(
            f"{r['z1']}/{r['z2']} module {fmt_sig(r['m'] * 1e3)} width {fmt_sig(r['b'] * 1e3)} mm"
            + (f", axes at {fmt_sig(r['a'] * 1e3, 5)} mm" if "a" in r else ", bevel")
            for r in rows
        ),
        f"output {fmt_sig(torque, 4)} N m at {fmt_sig(speed, 4)} rpm, efficiency {fmt_sig(100 * eta, 3)} %, play "
        f"{fmt_sig(out['backlash_deg'], 2)} deg",
    ]
    _set(
        ctx,
        out,
        {
            "T_out": "N*m",
            "n_out": "rpm",
            "backlash_deg": "deg",
            "length": "m",
        },
    )
    ctx.formula = "each stage sized as plastic_gear with its own torque, speed and turns; ratio of the product of the teeth"
    ctx.formatted = sentence(words)
    if p.get("print_axis") == "horizontal":
        ctx.warn(LAYER_WARNING)
    ctx.warn(
        "Lengths in stages are in m, torques in N m. inline: the last two stages have the same centre "
        "distance, so that motor and "
        "output are on one line; right_angle: the first stage is bevel. Bearings 1 % for each shaft, seals "
        "apart. Loads on the shafts: "
        "plastic_gear with the sizes of a stage gives them, shaft_reactions puts them on the bearings."
    )
    return out


def _solve(
    base: dict[str, Any], split: tuple[float, ...], layout: str, wide: float
) -> list[_Try] | None:
    cases, t, w, turns = [], base["T"], base["w"], base["cycles"]
    for r in split:
        cases.append({**base, "T": t, "w": w, "cycles": turns})
        t, w, turns = t * r, w / r, turns / r
    if layout == "right_angle":
        cases[0] |= {"teeth": "bevel", "beta": 0.0}
    if (
        layout == "inline"
    ):  # the slow stage is the largest: the one before is put on its centre distance
        last = _stage(cases[-1], split[-1], None, wide)
        if last is None:
            return None
        before = _stage(cases[-2], split[-2], last.g.a, wide)
        if before is None:
            return None
        first = [_stage(c, r, None, wide) for c, r in zip(cases[:-2], split[:-2], strict=True)]
        return None if None in first else [*first, before, last]  # type: ignore[list-item]
    found = [_stage(c, r, None, wide) for c, r in zip(cases, split, strict=True)]
    return None if None in found else found  # type: ignore[return-value]


# ------------------------------------------------------------------ worm with a plastic wheel


@op(
    "plastic_worm",
    (
        "m",
        "z1",
        "z2",
        "d1",
        "b2",
        "T2",
        "n1",
        "wheel",
        "E2",
        "strength2",
        "softening2",
        "print_axis",
        "layer_share",
        "lubrication",
        "mu",
        "hours",
        "ambient",
        "K_A",
        "safety",
        "h",
        "duty",
        "sigma_F_lim",
    ),
)
def _worm(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, z1, z2 = need(p, "m", "length"), integer(p, "z1", 1), integer(p, "z2", 15)
    if z1 > 6:
        raise _bad("params.z1: 1 to 6 starts of the worm.")
    d1 = number(p, "d1", "length", 10 * m)
    if not 5 * m <= d1 <= 25 * m:
        raise _bad("params.d1, pitch diameter of the worm: 8 to 18 modules.")
    d2, t2 = m * z2, need(p, "T2", "torque")
    w1 = need(p, "n1", "angular_velocity")
    gamma = math.atan(z1 * m / d1)
    wide = number(p, "b2", "length", min(0.73 * d1, 11 * m))
    used = min(wide, d1 * 0.9)  # beyond that the face does not touch the worm
    oil = choice(p, "lubrication", tuple(_FRICTION), "grease")
    mu = number(p, "mu", None, {"dry": 0.3, "grease": 0.1, "oil": 0.05}[oil])
    alpha = math.radians(20)
    rho = math.atan(mu / math.cos(alpha))
    eta = math.tan(gamma) / math.tan(gamma + rho)
    back = math.tan(gamma - rho) / math.tan(gamma)
    ratio = z2 / z1
    t1 = t2 / (ratio * eta)
    ft2, ft1 = 2 * t2 / d2, 2 * t1 / d1
    slide = w1 * d1 / 2 / math.cos(gamma)
    name, _, strength, soft, end = _plastic(
        {
            "material2": p.get("wheel", "PLA"),
            **{
                k: p[k]
                for k in ("E2", "strength2", "softening2", "print_axis", "layer_share")
                if p.get(k) is not None
            },
        },
        "2",
    )
    if strength == math.inf:
        raise _bad(
            "params.wheel is a plastic: for a bronze wheel worm_gear gives forces and efficiency."
        )
    lost = t1 * w1 * (1 - eta)
    duty = share(p, "duty", 1.0)
    film = number(p, "h", "heat_transfer_coefficient", 20.0)
    skin = math.pi * d2**2 / 2 + math.pi * d2 * wide + math.pi * d1 * 2.5 * wide
    room = celsius(p, "ambient", 23.0)
    hot = room + lost * duty / (film * skin)
    yf, ys, _ = root_factors(max(z2, 17), 0.0, alpha, 0.0, m * (z2 + 2), m, 1.5, (1.25, 0.25))
    factor = number(p, "K_A", None, 1.25)
    stress = ft2 * factor / (used * m * math.cos(gamma)) * yf * ys
    hours = number(p, "hours", None, 500.0)
    cycles = w1 / (2 * math.pi) / ratio * 3600 * hours
    life = min(1.0, 0.1 * (2e6 / max(cycles, 1.0)) ** (1 / 5.5))
    limit = _opt(p, "sigma_F_lim", "pressure", 0.0) or strength * life * _warm(hot, end)
    safe = limit / stress
    need_ = number(p, "safety", None, 1.3)
    out: dict[str, Any] = {
        "ratio": ratio,
        "a": (d1 + d2) / 2,
        "d1": d1,
        "d2": d2,
        "b2": wide,
        "lead_angle_deg": math.degrees(gamma),
        "efficiency": eta,
        "self_locking": back <= 0,
        "efficiency_back": max(back, 0.0),
        "T1": t1,
        "P1": t1 * w1,
        "heat": lost,
        "sliding_speed": slide,
        "wheel_tangential_force": ft2,
        "worm_tangential_force": ft1,
        "radial_force": ft2 * math.tan(alpha) / math.cos(gamma),
        "worm_axial_force": ft2,
        "root_stress": stress,
        "allowable": limit,
        "temperature": hot,
        "cycles": cycles,
        "safety": safe,
        "ok": safe >= need_ and hot <= soft - 15,
    }
    words = [
        f"ratio {fmt_sig(ratio, 4)}, axes at {fmt_sig(out['a'] * 1e3, 5)} mm, lead angle "
        f"{fmt_sig(math.degrees(gamma), 3)} deg, efficiency "
        f"{fmt_sig(100 * eta, 3)} %" + (", self-locking" if back <= 0 else ""),
        f"worm {fmt_sig(t1, 3)} N m and {fmt_sig(ft2, 4)} N along its axis; wheel of {name}: "
        f"{fmt_sig(stress / 1e6, 3)} MPa at the root, "
        f"{fmt_sig(hot, 3)} C, safety {fmt_sig(safe, 3)}: "
        + ("good" if out["ok"] else "NOT enough"),
    ]
    if hot > soft - 15:
        ctx.warn(
            "The wheel gets within 15 C of its softening: oil, less speed, more starts, work in short turns (duty)."
        )
    if slide > 1.5 and oil == "dry":
        ctx.warn("Dry plastic above 1.5 m/s of sliding melts: grease or oil.")
    _set(
        ctx,
        out,
        {
            "a d1 d2 b2": "m",
            "lead_angle_deg": "deg",
            "T1": "N*m",
            "P1 heat": "W",
            "sliding_speed": "m/s",
            "wheel_tangential_force worm_tangential_force radial_force worm_axial_force": "N",
            "root_stress allowable": "Pa",
            "temperature": "C",
        },
    )
    ctx.formula = (
        "tan g = z1 m/d1; eta = tan g/tan(g + r), r = atan(mu/cos 20); sigma = 2 T2 K/(d2 b m cos g) Y_F Y_S; "
        "T = Ta + heat/(h A)"
    )
    ctx.formatted = sentence(words)
    if p.get("print_axis") == "horizontal":
        ctx.warn(LAYER_WARNING)
    ctx.warn(
        "Worm of steel, ground or polished; a printed worm grinds the wheel: print only slow, lightly loaded "
        "ones, upright and with "
        "grease. Friction assumed when missing: 0.3 dry, 0.1 grease, 0.05 oil; the temperature comes from 20 "
        "W/(m2 K) on the gears and "
        "is an estimate. Self-locking is lost with vibration: a brake where a load hangs. The worm needs "
        "bearings that take its axial force."
    )
    return out


# ------------------------------------------------------------------ compound planetary


@op(
    "compound_planetary",
    (
        "z_sun",
        "z_planet",
        "z_ring_fixed",
        "z_ring_out",
        "z_planet_out",
        "planets",
        "mu",
        "T_in",
        "n",
        "m",
    ),
)
def _compound(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    zs, zp, zr1, zr2 = (
        integer(p, k, 6) for k in ("z_sun", "z_planet", "z_ring_fixed", "z_ring_out")
    )
    zq = integer(p, "z_planet_out", 6) if p.get("z_planet_out") is not None else zp
    n = _count(p, "planets", 3)
    if abs(zr1 - zs - 2 * zp) > 2:
        raise _bad(
            f"params.z_ring_fixed is z_sun + 2 z_planet = {zs + 2 * zp}, two teeth more or less with profile shift."
        )
    top = zr2 * zp - zr1 * zq
    if top == 0:
        raise _bad(
            "The two rings turn together: the output stands still. Another number of teeth for z_ring_out."
        )
    # speeds with the sun at 1: the carrier, then the output ring
    carrier = zs / (zs + zr1)
    ring = carrier * (1 - zr1 * zq / (zp * zr2))
    ratio = 1 / ring
    fits = (zs + zr1) % n == 0 and top % (n * math.gcd(zp, zq)) == 0
    mu = number(p, "mu", None, 0.08)

    def kept(z1: int, z2: int, internal: bool) -> float:
        e = 0.8  # parts of the contact ratio before and after the pitch point
        return 1 - mu * abs(loss_factor(z1, z2, e, e, internal=internal))

    e1, e2, e3 = kept(zs, zp, False), kept(zp, zr1, True), kept(zq, zr2, True)
    # seen from the carrier: speeds of sun, fixed ring, output ring
    ws, w1, w2 = 1 - carrier, -carrier, ring - carrier

    def torques(signs: tuple[int, ...]) -> tuple[float, float]:
        """Torques of the two rings for 1 on the sun: no torque on the carrier, and the planets neither give nor take power."""
        a, b, c = ws * e1 ** signs[0], w1 * e2 ** signs[1], w2 * e3 ** signs[2]
        # 1 + t1 + t2 = 0 and a + b t1 + c t2 = 0
        t2 = (b - a) / (c - b)
        return -1 - t2, t2

    def flow(drive: int) -> float | None:
        """Efficiency with the sun driving (1) or the output ring driving (-1); None when it does not move."""
        for signs in itertools.product((1, -1), repeat=3):
            t1, t2 = torques(signs)
            power = (ws, t1 * w1, t2 * w2)
            if all((drive * x > 0) == (s > 0) for x, s in zip(power, signs, strict=True)):
                out_ = -t2 * ring  # for 1 that enters with the sun
                value = out_ if drive > 0 else 1 / out_ if out_ else 0.0
                return value if 0 < value <= 1 + 1e-9 else None
        return None

    eta, back = flow(1), flow(-1)
    out: dict[str, Any] = {
        "ratio": ratio,
        "carrier_ratio": 1 / carrier,
        "assembles": fits,
        "efficiency": eta or 0.0,
        "efficiency_back": back or 0.0,
        "self_locking": back is None,
        "ok": fits and eta is not None,
    }
    words = [
        f"ratio {fmt_sig(ratio, 5)}"
        + (", output turning against the sun" if ratio < 0 else "")
        + f", efficiency "
        f"{fmt_sig(100 * (eta or 0), 3)} %, "
        + ("cannot be driven from the output" if back is None else "can be driven back")
    ]
    if not fits:
        ctx.warn(
            f"With {n} equally spaced planets the teeth do not meet: change z_ring_out by {n} or the number of planets."
        )
    if zq == zp and abs(zr2 - zr1) > 3:
        ctx.warn(
            "The same planet in rings so different needs a large profile shift: stepped planets, z_planet_out."
        )
    if p.get("T_in") is not None and eta:
        t = need(p, "T_in", "torque")
        out |= {
            "T_out": t * abs(ratio) * eta,
            "T_fixed": t * (abs(ratio) * eta - math.copysign(1, ratio)),
        }
        words.append(f"output {fmt_sig(out['T_out'], 4)} N m")
        if p.get("m") is not None:
            out["tooth_force_out"] = out["T_out"] / (need(p, "m", "length") * zr2 / 2) / n * 1.15
            words.append(
                f"{fmt_sig(out['tooth_force_out'], 4)} N on each planet tooth in the output ring"
            )
    if p.get("n") is not None:
        out["output_speed"] = need(p, "n", "angular_velocity") * ring * _RPM
    _set(ctx, out, {"T_out T_fixed": "N*m", "tooth_force_out": "N", "output_speed": "rpm"})
    ctx.formula = "i = (1 + zr1/zs)/(1 - zr1 zq/(zp zr2)); efficiency from the powers seen by the carrier, each mesh 1 - mu Hv"
    ctx.formatted = sentence(words)
    ctx.warn(
        "Sun in, first ring fixed, second ring out, carrier free. Large ratios in one stage cost efficiency "
        "and load the teeth of the "
        "output ring with the whole torque: size them as plastic_gear. The two rings need profile shift, "
        "because the same planet runs in "
        "both: internal_gear with x1, x2."
    )
    return out


# ------------------------------------------------------------------ around the gearbox


_ELEMENT = {
    "coupling": 0.0,
    "gear": 1.1,
    "chain": 1.4,
    "v_belt": 1.7,
    "timing_belt": 1.5,
    "flat_belt": 2.5,
}


@op(
    "overhung_load",
    (
        "T",
        "D",
        "element",
        "factor",
        "x",
        "span",
        "weight",
        "C",
        "n",
        "load_allowed",
        "shaft",
        "x_allowed",
    ),
)
def _overhung(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    t, big = need(p, "T", "torque"), need(p, "D", "length")
    kind = choice(p, "element", tuple(_ELEMENT), "chain")
    factor = number(p, "factor", None, _ELEMENT[kind] or 1.0)
    load = (0.0 if kind == "coupling" and p.get("factor") is None else 2 * t * factor / big) + _opt(
        p, "weight", "force", 0.0
    )
    x, span = need(p, "x", "length"), need(p, "span", "length")
    near, far = load * (x + span) / span, load * x / span
    out: dict[str, Any] = {
        "radial_load": load,
        "near_bearing": near,
        "far_bearing": far,
        "bending_moment": load * x,
    }
    words = [
        f"{fmt_sig(load, 4)} N on the shaft ({kind.replace('_', ' ')}): near bearing {fmt_sig(near, 4)} N, "
        f"far bearing {fmt_sig(far, 4)} N"
    ]
    good = []
    if p.get("load_allowed") is not None:
        # a load nearer to the bearing may be larger: the same force on the near bearing
        at = number(p, "x_allowed", "length", x)
        out["load_allowed_here"] = need(p, "load_allowed", "force") * (at + span) / (x + span)
        good.append(load <= out["load_allowed_here"])
        words.append(f"allowed here {fmt_sig(out['load_allowed_here'], 4)} N")
    elif p.get("x_allowed") is not None:
        raise _bad("params.x_allowed goes with load_allowed.")
    if p.get("C") is not None:
        turns = need(p, "n", "angular_velocity") * _RPM * 60
        out["bearing_hours"] = (
            (need(p, "C", "force") / near) ** 3 * 1e6 / turns if near else math.inf
        )
        words.append(f"near bearing lives {fmt_sig(out['bearing_hours'], 4)} h")
    if p.get("shaft") is not None:
        d = need(p, "shaft", "length")
        bend, twist = 32 * load * x / (math.pi * d**3), 16 * t / (math.pi * d**3)
        out["shaft_stress"] = math.sqrt(bend**2 + 3 * twist**2)
        words.append(f"{fmt_sig(out['shaft_stress'] / 1e6, 3)} MPa in the shaft")
    if good:
        out["ok"] = all(good)
        words.append(
            "good"
            if out["ok"]
            else "TOO MUCH: a larger pulley or sprocket, nearer to the box, or a bearing outside"
        )
    _set(
        ctx,
        out,
        {
            "radial_load near_bearing far_bearing load_allowed_here": "N",
            "bending_moment": "N*m",
            "bearing_hours": "h",
            "shaft_stress": "Pa",
        },
    )
    ctx.formula = "Fr = 2 T f/D; near bearing Fr (x + s)/s; far bearing Fr x/s"
    ctx.formatted = sentence(words)
    ctx.warn(
        "f: gear 1.1, chain 1.4, V belt 1.7, flat belt 2.5 (catalogue of gear motors), toothed belt 1.5 "
        "(assumed). x from the near bearing "
        "to the middle of the pulley."
    )
    return out


_SERVICE = {
    "uniform": (1.0, 1.0, 1.25),
    "moderate": (1.0, 1.25, 1.5),
    "heavy": (1.25, 1.5, 1.75),
    "extreme": (1.5, 1.75, 2.0),
}


@op(
    "gearbox_selection",
    (
        "T_load",
        "J_load",
        "J_motor",
        "ratio",
        "hours_per_day",
        "starts_per_hour",
        "load",
        "T_rated",
        "n_out",
        "efficiency",
    ),
)
def _selection(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    torque, ratio = need(p, "T_load", "torque"), need(p, "ratio", None)
    hours = number(p, "hours_per_day", None, 8.0)
    if hours > 24:
        raise _bad("params.hours_per_day: 24 at most.")
    out: dict[str, Any] = {}
    names = list(_SERVICE)
    if p.get("J_load") is not None:
        seen = need(p, "J_load", "mass_moment") / ratio**2
        fa = seen / need(p, "J_motor", "mass_moment")
        level = 0 if fa <= 0.3 else 1 if fa <= 3 else 2 if fa <= 10 else 3
        out |= {"J_at_motor": seen, "inertia_ratio": fa}
    else:
        level = names.index(choice(p, "load", tuple(_SERVICE), "moderate"))
    if p.get("J_load") is not None and p.get("load") is not None:
        level = max(level, names.index(choice(p, "load", tuple(_SERVICE))))
    if _opt(p, "starts_per_hour", None, 0.0) > 10:
        level = min(level + 1, 3)
    factor = _SERVICE[names[level]][0 if hours <= 3 else 1 if hours <= 10 else 2]
    eta = share(p, "efficiency", 0.9)
    out |= {
        "load_class": names[level],
        "service_factor": factor,
        "T_needed": torque * factor,
        "T_motor": torque / (ratio * eta),
    }
    words = [
        f"{names[level]} load, {fmt_sig(hours, 3)} h a day: service factor {factor:g}, the gearbox needs "
        f"{fmt_sig(torque * factor, 4)} N m"
    ]
    if p.get("n_out") is not None:
        out["P_motor"] = torque * need(p, "n_out", "angular_velocity") / eta
        words.append(f"motor of at least {fmt_sig(out['P_motor'], 4)} W")
    if p.get("T_rated") is not None:
        rated = need(p, "T_rated", "torque")
        out["service_factor_real"] = rated / torque
        out["ok"] = rated >= torque * factor * (1 - 1e-9)
        words.append("good" if out["ok"] else "TOO SMALL")
    _set(ctx, out, {"J_at_motor": "kg*m2", "T_needed T_motor": "N*m", "P_motor": "W"})
    ctx.formula = "J at the motor = J/i^2; classes by J/Jm up to 0.3, 3, 10; AGMA factors for 3, 10 and 24 hours a day"
    ctx.formatted = sentence(words)
    ctx.warn(
        "More than 10 starts an hour count as one class heavier. A piston engine as motor adds 0.25 to 0.5. "
        "For a printed gearbox this factor "
        "covers shocks and hours, not the weakness of the plastic: use the real torque with K_A in plastic_gear."
    )
    return out


@op(
    "shaft_mounted",
    (
        "T",
        "arm",
        "d",
        "D",
        "length",
        "weight",
        "p_allow",
        "tau_allow",
        "mount",
        "mu",
        "p_max",
        "safety",
    ),
)
def _mounted(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    from .eng_standard_parts import key_for

    t, d, outer = need(p, "T", "torque"), need(p, "d", "length"), need(p, "D", "length")
    if outer <= d * 1.1:
        raise _bad("params.D, outside of the hollow shaft, is larger than its bore d.")
    arm, long = need(p, "arm", "length"), need(p, "length", "length")
    weight = _opt(p, "weight", "force", 0.0)
    push = t / arm
    mount = choice(p, "mount", ("key", "shrink_disc"), "key")
    depth = 0.0
    out: dict[str, Any] = {"arm_force": push, "shaft_radial_load": push + weight}
    good = []
    words = [
        f"torque arm holds {fmt_sig(push, 4)} N, which also loads the machine shaft "
        f"({fmt_sig(push + weight, 4)} N with the weight)"
    ]
    if mount == "key":
        key = key_for(d)
        if key is None:
            raise _bad("params.d: shafts above 6 mm and up to 110 mm have a standard key.")
        depth = key["t2"]
        pressure = 2 * t / d / ((key["h"] - key["t1"]) * (long - key["b"]))
        if long <= key["b"]:
            raise _bad("params.length is shorter than the round ends of the key.")
        out |= {"key_b": key["b"], "key_h": key["h"], "key_pressure": pressure}
        limit = number(p, "p_allow", "pressure", 100e6)
        good.append(pressure <= limit)
        words.append(
            f"key {key['b'] * 1e3:g} x {key['h'] * 1e3:g} mm: {fmt_sig(pressure / 1e6, 3)} MPa on its sides"
        )
    else:
        mu, safety = number(p, "mu", None, 0.12), number(p, "safety", None, 1.5)
        pressure = 2 * t * safety / (mu * math.pi * d**2 * long)
        out |= {"clamp_pressure": pressure, "clamp_force": pressure * math.pi * d * long}
        good.append(pressure <= number(p, "p_max", "pressure", 200e6))
        words.append(
            f"shrink disc: {fmt_sig(pressure / 1e6, 3)} MPa between hollow shaft and shaft"
        )
    bore = d + 2 * depth
    if bore >= outer:
        raise _bad("The keyway cuts through the hollow shaft: a larger D.")
    stress = 16 * t * outer / (math.pi * (outer**4 - bore**4))
    out["hollow_shaft_stress"] = stress
    good.append(stress <= number(p, "tau_allow", "pressure", 60e6))
    out["ok"] = all(good)
    words.append(
        f"{fmt_sig(stress / 1e6, 3)} MPa in the hollow shaft: "
        + ("good" if out["ok"] else "NOT enough")
    )
    _set(
        ctx,
        out,
        {
            "arm_force shaft_radial_load clamp_force": "N",
            "key_b key_h": "m",
            "key_pressure clamp_pressure hollow_shaft_stress": "Pa",
        },
    )
    ctx.formula = "arm T/L; key 2 T/d/((h - t1)(l - b)); disc 2 T S/(mu pi d^2 l); tube 16 T D/(pi (D^4 - d^4))"
    ctx.formatted = sentence(words)
    ctx.warn(
        "The gearbox hangs on the shaft and only the arm holds it from turning: a rubber bush in the arm, "
        "never bolted rigidly. Arm on the "
        "side where its force lifts the weight. Hollow shaft of metal: in plastic a steel sleeve with the "
        "keyway, glued and pinned."
    )
    return out


# ------------------------------------------------------------------ variator, ratchet, rack


@op(
    "friction_drive",
    ("T_out", "r_out", "r_min", "r_max", "mu", "safety", "width", "line_load_max", "n1"),
)
def _friction(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    t, wheel = need(p, "T_out", "torque"), need(p, "r_out", "length")
    low, high = need(p, "r_min", "length"), need(p, "r_max", "length")
    if not low < high:
        raise _bad("params.r_min and r_max: where the wheel touches the disc, from slow to fast.")
    mu, safety = need(p, "mu", None), number(p, "safety", None, 1.5)
    force = t / wheel
    press = force * safety / mu
    width = need(p, "width", "length")
    out: dict[str, Any] = {
        "traction_force": force,
        "normal_force": press,
        "ratio_slow": wheel / low,
        "ratio_fast": wheel / high,
        "range": high / low,
        "line_load": press / width,
        "disc_torque_max": force * high,
        # the disc is slower on one side of the contact than on the other: the wheel slides across its width
        "slip_edge": width / 2 / low,
        "efficiency_slow": 1 / (1 + width / 4 / low),
    }
    words = [
        f"pressed with {fmt_sig(press, 4)} N for {fmt_sig(force, 4)} N of traction; ratio from "
        f"{fmt_sig(wheel / low, 4)} to "
        f"{fmt_sig(wheel / high, 4)} (range {fmt_sig(high / low, 3)})",
        f"{fmt_sig(press / width / 1e3, 3)} N for each mm of contact",
    ]
    if p.get("line_load_max") is not None:
        out["ok"] = press / width <= need(p, "line_load_max", "line_load")
        words.append("good" if out["ok"] else "TOO MUCH for the wheel")
    if p.get("n1") is not None:
        w = need(p, "n1", "angular_velocity") * _RPM
        out |= {"n_slow": w * low / wheel, "n_fast": w * high / wheel}
    _set(
        ctx,
        out,
        {
            "traction_force normal_force": "N",
            "line_load": "N/m",
            "disc_torque_max": "N*m",
            "n_slow n_fast": "rpm",
        },
    )
    ctx.formula = "F = T/r; N = F S/mu; ratio r_out/r; sliding at the edge of the contact b/(2 r)"
    ctx.formatted = sentence(words)
    ctx.warn(
        "A wheel that moves along a turning disc. Friction: rubber or TPU on dry metal 0.5 to 0.8, "
        "polyurethane 0.4, steel in oil 0.05. Dry "
        "and clean: a drop of grease stops it. Move the wheel only while it turns. The pressing force loads "
        "both bearings."
    )
    return out


@op(
    "ratchet_pawl",
    (
        "T",
        "D",
        "teeth",
        "b",
        "root",
        "height",
        "material",
        "strength",
        "E",
        "strength_z",
        "print_axis",
        "pawls",
        "safety",
        "K_A",
        "mu",
    ),
)
def _ratchet(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    from .eng_printed import _stock  # pyright: ignore[reportPrivateUsage]

    t, big, z, b = (
        need(p, "T", "torque"),
        need(p, "D", "length"),
        integer(p, "teeth", 6),
        need(p, "b", "length"),
    )
    pitch = math.pi * big / z
    high = number(p, "height", "length", 0.35 * pitch)
    root = number(p, "root", "length", 0.6 * pitch)
    if root > pitch or high > pitch:
        raise _bad("params.root and height are smaller than the pitch of the teeth, pi D/teeth.")
    stock = _stock(
        {k: v for k, v in p.items() if k in ("material", "strength", "E", "strength_z")}, ctx
    )
    force = 2 * t / (big - high) * number(p, "K_A", None, 1.5)
    each = force / _count(p, "pawls", 1)
    bend = 6 * each * high / (b * root**2)
    shear = 1.5 * each / (b * root)
    total = math.sqrt(bend**2 + 3 * shear**2)
    lying = choice(p, "print_axis", ("vertical", "horizontal"), "vertical") == "vertical"
    allowed = (stock.strength if lying else stock.strength_z) / number(p, "safety", None, 3.0)
    mu = number(p, "mu", None, 0.3)
    out: dict[str, Any] = {
        "tooth_force": each,
        "pitch": pitch,
        "tooth_height": high,
        "tooth_root": root,
        "root_stress": total,
        "allowable": allowed,
        "contact_pressure": each / (b * high),
        "step_deg": 360 / z,
        "undercut_deg": math.degrees(math.atan(mu)),
        "ok": total <= allowed,
    }
    _set(
        ctx,
        out,
        {
            "tooth_force": "N",
            "pitch tooth_height tooth_root": "m",
            "root_stress allowable contact_pressure": "Pa",
            "step_deg undercut_deg": "deg",
        },
    )
    ctx.formula = "F = 2 T K/(D - h); sigma = 6 F h/(b s^2) with the shear 1.5 F/(b s)"
    ctx.formatted = sentence(
        [
            f"{fmt_sig(each, 4)} N on a tooth of {fmt_sig(high * 1e3, 3)} x {fmt_sig(root * 1e3, 3)} mm: "
            f"{fmt_sig(total / 1e6, 3)} MPa of "
            f"{fmt_sig(allowed / 1e6, 3)}: " + ("good" if out["ok"] else "NOT enough"),
            f"it can fall back by {fmt_sig(360 / z, 3)} deg before it holds; lean the faces by "
            f"{fmt_sig(out['undercut_deg'], 2)} deg or more "
            "so that the pawl is pulled in",
        ]
    )
    ctx.warn(
        "Backstop of a hoist: a second safety beside it, steel pawl and pin. Printed flat (axis vertical) "
        "unless print_axis says horizontal; the spring of the pawl of steel."
    )
    return out


@op(
    "rack_pinion",
    (
        "F",
        "mass",
        "acceleration",
        "friction",
        "vertical",
        "m",
        "z",
        "v",
        "b",
        "efficiency",
        "material1",
        "material2",
        "print_axis",
        "layer_share",
        "lubrication",
        "hours",
        "duty",
        "play",
    ),
)
def _rack(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, z = need(p, "m", "length"), integer(p, "z", 12)
    d, v = m * z, need(p, "v", "velocity")
    load = _opt(p, "F", "force", 0.0)
    if p.get("mass") is not None:
        mass = need(p, "mass", "mass")
        lift = 9.80665 * (1.0 if yes_no(p, "vertical") else _opt(p, "friction", None, 0.02))
        load += mass * (lift + _opt(p, "acceleration", "acceleration", 0.0))
    if load <= 0:
        raise _bad(
            "Give F, or mass with acceleration, friction and vertical.",
            '{"mass": 20, "acceleration": 1, "m": [1.5, "mm"], "z": 20, "v": 0.3, "b": [15, "mm"]}',
        )
    eta = share(p, "efficiency", 0.95)
    torque, w = load * d / 2 / eta, v / (d / 2)
    out: dict[str, Any] = {
        "force": load,
        "torque": torque,
        "speed": w * _RPM,
        "power": load * v / eta,
        "travel_per_turn": math.pi * d,
        "radial_force": load * math.tan(math.radians(20)),
        "play": _opt(p, "play", "length", 1.5e-4),
    }
    words = [
        f"{fmt_sig(load, 4)} N: {fmt_sig(torque, 4)} N m at {fmt_sig(w * _RPM, 4)} rpm, {fmt_sig(out['power'], 4)} W, "
        f"{fmt_sig(math.pi * d * 1e3, 6)} mm for each turn"
    ]
    if p.get("material1") is not None:
        b = need(p, "b", "length")
        q = load_case(
            {
                **{
                    k: p[k]
                    for k in (
                        *("material1", "material2", "lubrication", "hours", "duty"),
                        *("print_axis", "layer_share"),
                    )
                    if p.get(k) is not None
                },
                "T1": load * d / 2,
                "n1": [w * _RPM, "rpm"],
                "reversing": "yes",
            }
        )
        pair = _Try(q, m, b, z, 400)  # a rack is a wheel without end
        out |= {
            "root_stress": pair.stress[0],
            "tooth_temperature": pair.temps[0],
            "safety": pair.worst,
            "ok": pair.good,
        }
        words.append(
            f"{fmt_sig(pair.stress[0] / 1e6, 3)} MPa at the root of the pinion, safety {fmt_sig(pair.worst, 3)}: "
            + ("good" if pair.good else "NOT enough")
        )
    elif any(p.get(k) is not None for k in ("material2", "lubrication", "hours", "duty")):
        raise _bad("params.material1, the plastic of the pinion, is needed for its strength.")
    _set(
        ctx,
        out,
        {
            "force radial_force": "N",
            "torque": "N*m",
            "speed": "rpm",
            "power": "W",
            "travel_per_turn play": "m",
            "root_stress": "Pa",
            "tooth_temperature": "C",
        },
    )
    ctx.formula = (
        "T = F m z/(2 eta); travel pi m z; teeth as plastic_gear against a wheel of 400 teeth"
    )
    ctx.formatted = sentence(words)
    if p.get("print_axis") == "horizontal":
        ctx.warn(LAYER_WARNING)
    ctx.warn(
        "For metals use gear_strength. The same play appears at every change of direction: a second pinion "
        "pulled by a spring removes it."
    )
    return out
