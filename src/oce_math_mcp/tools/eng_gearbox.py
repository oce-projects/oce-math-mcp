"""eng_calc: gearboxes that can be printed (D196): internal gears, planetary sets, plastic gears, heat and oil, interfaces.

Formulas: internal gear pair with its three interferences (KHK gear technical reference); assembly and neighbour conditions of a
planetary set; root stress with the form factors of ISO 6336; temperature of plastic teeth of VDI 2736 (Hachmann and Strickle):
T = T0 + P mu H_v (k/(b z (v m)^0.75) + R_housing/A) duty^0.64; loss factor H_v of Niemann; deflection 7.5 Ft/b (1/E1 + 1/E2).
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from ..errors import ToolError
from .common import yes_no
from .eng_base import celsius, choice, fmt_sig, integer, need
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_printed import _LAYER_SHARE, _NAMES, _PLASTICS, product  # pyright: ignore[reportPrivateUsage]
from .eng_teeth import _inv, _Pair, root_factors  # pyright: ignore[reportPrivateUsage]

_MODULES = (0.5, 0.8, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0)


def _arc_inv(v: float) -> float:
    lo, hi = 0.0, math.radians(80)
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if math.tan(mid) - mid < v else (lo, mid)
    return (lo + hi) / 2


def loss_factor(z1: int, z2: int, e1: float, e2: float, *, internal: bool = False) -> float:
    """H_v: power lost in the teeth over P mu, from the two parts of the contact ratio."""
    return math.pi * (1 / z1 + (-1 if internal else 1) / z2) * (1 - e1 - e2 + e1 * e1 + e2 * e2)


# ------------------------------------------------------------------ internal gear pair


class _Ring:
    """Pinion inside a ring with the same module; lengths in metres."""

    def __init__(
        self, m: float, z1: int, z2: int, x1: float, x2: float, alpha: float, tip2: float = 1.0
    ) -> None:
        if z2 - z1 < 1:
            raise _bad("The ring z2 has more teeth than the pinion z1.")
        self.m, self.z, self.al = m, (z1, z2), alpha
        value = 2 * math.tan(alpha) * (x2 - x1) / (z2 - z1) + _inv(alpha)
        if value <= 0:
            raise _bad("With these shifts the teeth cannot mesh: a larger x2 or a smaller x1.")
        self.aw = _arc_inv(value)
        self.a = m * (z2 - z1) / 2 * math.cos(alpha) / math.cos(self.aw)
        d1, d2 = m * z1, m * z2
        self.rb = (d1 / 2 * math.cos(alpha), d2 / 2 * math.cos(alpha))
        self.ra = (d1 / 2 + m * (1 + x1), d2 / 2 - m * (tip2 - x2))
        self.rf = (self.ra[0] - 2.25 * m, d2 / 2 + m * (1.25 + x2))
        if self.ra[1] <= self.rb[1]:
            raise _bad(
                "The tips of the ring end inside its base circle: more than 34 teeth, a larger x2 or a shorter tip "
                "(ring_tip)."
            )
        self.pb = math.pi * m * math.cos(alpha)
        reach = [math.sqrt(a * a - b * b) for a, b in zip(self.ra, self.rb, strict=True)]
        line = self.a * math.sin(self.aw)
        # parts of the contact beyond the pitch point, on the tip of the pinion and on the tip of the ring
        self.e = (
            (reach[0] - self.rb[0] * math.tan(self.aw)) / self.pb,
            (self.rb[1] * math.tan(self.aw) - reach[1]) / self.pb,
        )
        self.eps = (reach[0] - reach[1] + line) / self.pb

    def checks(self) -> dict[str, bool]:
        (r1, r2), (b1, b2), a = self.ra, self.rb, self.a
        z1, z2 = self.z
        t1, t2 = math.acos(b1 / r1), math.acos(b2 / r2)
        involute = z1 / z2 >= (1 - math.tan(t2) / math.tan(self.aw)) * 0.995
        c1 = (r2 * r2 - r1 * r1 - a * a) / (2 * a * r1)
        c2 = (a * a + r2 * r2 - r1 * r1) / (2 * a * r2)
        if abs(c1) >= 1 or abs(c2) >= 1:
            trochoid = True  # the tip circles do not cross
        else:
            o1 = math.acos(c1) + _inv(t1) - _inv(self.aw)
            trochoid = o1 * z1 / z2 + _inv(self.aw) - _inv(t2) >= math.acos(c2)
        u = z2 / z1
        s1 = (1 - (math.cos(t1) / math.cos(t2)) ** 2) / (1 - 1 / u**2)
        s2 = ((math.cos(t2) / math.cos(t1)) ** 2 - 1) / (u**2 - 1)
        if 0 <= s1 <= 1 and 0 <= s2 <= 1:
            o1, o2 = math.asin(math.sqrt(s1)), math.asin(math.sqrt(s2))
            trimming = o1 + _inv(t1) - _inv(self.aw) >= u * (o2 + _inv(t2) - _inv(self.aw))
        else:
            trimming = True
        return {"involute_ok": involute, "trochoid_ok": trochoid, "radial_assembly": trimming}


@op("internal_gear", ("m", "z1", "z2", "x1", "x2", "alpha_deg", "ring_tip", "backlash"))
def _internal(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    z1, z2 = integer(p, "z1", 5), integer(p, "z2", 10)
    alpha = math.radians(number(p, "alpha_deg", None, 20.0))
    if not math.radians(10) <= alpha <= math.radians(35):
        raise _bad("params.alpha_deg: 20 as a rule, 14.5 to 30.")
    x1, x2 = _signed(p, "x1"), _signed(p, "x2")
    g = _Ring(need(p, "m", "length"), z1, z2, x1, x2, alpha, number(p, "ring_tip", None, 1.0))
    checks = g.checks()
    out: dict[str, Any] = {
        "a": g.a,
        "working_angle_deg": math.degrees(g.aw),
        "contact_ratio": g.eps,
        "ratio": z2 / z1,
        "d1": g.m * z1,
        "da1": 2 * g.ra[0],
        "df1": 2 * g.rf[0],
        "db1": 2 * g.rb[0],
        "d2": g.m * z2,
        "da2": 2 * g.ra[1],
        "df2": 2 * g.rf[1],
        "db2": 2 * g.rb[1],
        "loss_factor": loss_factor(z1, z2, *g.e, internal=True),
        **checks,
        "ok": checks["involute_ok"] and checks["trochoid_ok"] and g.eps >= 1.1,
    }
    play = _opt(p, "backlash", "length", 0.0)
    if play:  # thickness to take off, on the pitch circles, shared by the two gears
        out["thinning_each"] = play / 2 * math.cos(g.aw) / math.cos(alpha)
    words = [
        f"centre distance {fmt_sig(g.a * 1e3, 7)} mm, working angle {fmt_sig(math.degrees(g.aw), 6)} deg, "
        "contact ratio "
        f"{fmt_sig(g.eps, 4)}",
        f"pinion {fmt_sig(out['da1'] * 1e3, 6)} outside and {fmt_sig(out['df1'] * 1e3, 6)} mm at the root; ring "
        f"{fmt_sig(out['da2'] * 1e3, 6)} at the tips and {fmt_sig(out['df2'] * 1e3, 6)} mm at the root",
    ]
    if out["ok"]:
        words.append("no interference")
    for key, text in (
        (
            "involute_ok",
            "INVOLUTE interference: the tips of the ring cut the feet of the pinion. More teeth on the pinion or "
            "a larger x2.",
        ),
        (
            "trochoid_ok",
            "TROCHOID interference: the tips of the pinion hit those of the ring. At least 9 teeth of difference.",
        ),
    ):
        if not checks[key]:
            ctx.warn(text)
    if not checks["radial_assembly"]:
        ctx.warn("The pinion enters the ring only along the axis, not from the side.")
    if g.eps < 1.1:
        ctx.warn("Contact ratio below 1.1: the teeth hand over badly.")
    _set(
        ctx,
        out,
        {
            "a d1 da1 df1 db1 d2 da2 df2 db2 thinning_each": "m",
            "working_angle_deg": "deg",
        },
    )
    ctx.formula = (
        "inv aw = inv a + 2 tan a (x2 - x1)/(z2 - z1); centre = m (z2 - z1)/2 cos a/cos aw; da2 = d2 - 2 m "
        "(1 - x2); interferences "
        "of the KHK reference"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Spur teeth without play: printed gears need 0.1 to 0.3 mm of backlash, measured on a test piece."
    )
    return out


def _signed(p: dict[str, Any], key: str) -> float:
    v = p.get(key)
    if v is None:
        return 0.0
    if isinstance(v, bool) or not isinstance(v, int | float) or abs(v) > 2:
        raise _bad(f"params.{key}: a number from -2 to 2.")
    return float(v)


# ------------------------------------------------------------------ planetary set


def _planet_gap(zs: int, zp: int, n: int, m: float) -> float:
    """Free space between the tips of two planets."""
    return m * (zs + zp) * math.sin(math.pi / n) - m * (zp + 2)


def _ring_for(m: float, zp: int, zr: int) -> tuple[float, _Ring] | None:
    """The longest teeth of the ring (addendum over the module) that do not cut the planets."""
    for tip in (1.0, 0.9, 0.8, 0.7, 0.6):
        try:
            g = _Ring(m, zp, zr, 0.0, 0.0, math.radians(20), tip)
        except ToolError:
            continue
        checks = g.checks()
        if checks["involute_ok"] and checks["trochoid_ok"] and g.eps >= 1.2:
            return tip, g
    return None


@op(
    "planetary_design",
    (
        "ratio",
        "tolerance",
        "planets",
        "m",
        "z_sun",
        "z_planet",
        "z_min",
        "ring_max",
        "T_in",
        "n",
        "load_share",
        "mu",
        "count",
    ),
)
def _planetary(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n = _count(p, "planets", 3)
    if not 2 <= n <= 8:
        raise _bad("params.planets: 2 to 8, 3 as a rule.")
    m = need(p, "m", "length")
    least = integer({"z_min": p.get("z_min", 12)}, "z_min", 8)
    given = p.get("z_sun") is not None or p.get("z_planet") is not None
    if given == (p.get("ratio") is not None):
        raise _bad(
            "Give ratio, to look for the teeth, or z_sun with z_planet.",
            '{"ratio": 5, "m": [1, "mm"], "planets": 3}',
        )
    top = number(p, "ring_max", "length", 1.0)
    found: list[tuple[float, int, int, int]] = []
    if given:
        zs, zp = integer(p, "z_sun", 5), integer(p, "z_planet", 5)
        zr = zs + 2 * zp
        target = 1 + zr / zs
        if (zs + zr) % n:
            ctx.warn(
                f"z_sun + z_ring = {zs + zr} is not a multiple of {n}: equally spaced planets do not go in."
            )
        if _planet_gap(zs, zp, n, m) <= 0:
            ctx.warn("The planets touch each other: fewer planets or smaller ones.")
        found = [(0.0, zs, zp, zr)]
    else:
        target, tol = need(p, "ratio", None), _opt(p, "tolerance", None, 0.03)
        if not 2.2 <= target <= 12:
            split = math.ceil(math.log(target) / math.log(6)) if target > 12 else 2
            raise _bad(
                "One planetary stage with the ring fixed gives ratios from about 2.5 to 12"
                + (
                    f": {split} stages of about {fmt_sig(target ** (1 / split), 3)} each."
                    if target > 12
                    else "."
                )
            )
        for zs in range(least, 81):
            for zp in range(least, 161):
                zr = zs + 2 * zp
                i = 1 + zr / zs
                if abs(i / target - 1) > tol + 1e-12 or (zs + zr) % n or m * (zr + 2.5) > top:
                    continue
                if _planet_gap(zs, zp, n, m) < 0.5 * m or _ring_for(m, zp, zr) is None:
                    continue
                found.append((m * zr, zs, zp, zr))
        found.sort(key=lambda x: (x[0], abs(1 + x[3] / x[1] - target)))
        if not found:
            raise _bad(
                "No set of teeth fits: a larger tolerance or ring_max, another number of planets, a smaller z_min."
            )
    _, zs, zp, zr = found[0]
    ratio = 1 + zr / zs
    sun = _Pair({"m": m, "z1": min(zs, zp), "z2": max(zs, zp)})
    fitted = _ring_for(m, zp, zr)
    if fitted is None:
        raise _bad(
            "The ring cuts the planets also with short teeth: more teeth, or a larger planet."
        )
    tip, ring = fitted
    mu = number(p, "mu", None, 0.08)
    e_sun = [
        (math.sqrt((da / 2) ** 2 - (db / 2) ** 2) - db / 2 * math.tan(sun.aw)) / sun.pbt
        for da, db in zip(sun.da, sun.db, strict=True)
    ]
    lost = mu * (
        loss_factor(min(zs, zp), max(zs, zp), e_sun[0], e_sun[1])
        + abs(loss_factor(zp, zr, *ring.e, internal=True))
    )
    if lost >= 1:
        raise _bad(
            "params.mu is the friction of the teeth: 0.03 to 0.1 with oil or grease, 0.2 to 0.4 dry."
        )
    eta = (1 + (ratio - 1) * (1 - lost)) / ratio
    gap = _planet_gap(zs, zp, n, m)
    out: dict[str, Any] = {
        "z_sun": zs,
        "z_planet": zp,
        "z_ring": zr,
        "ratio": ratio,
        "planets": n,
        "centre_distance": m * (zs + zp) / 2,
        "sun_tip": m * (zs + 2),
        "planet_tip": m * (zp + 2),
        "ring_tip": m * (zr - 2 * tip),
        "ring_addendum": tip,
        "ring_root": m * (zr + 2.5),
        "planet_gap": gap,
        "assembles": (zs + zr) % n == 0,
        "efficiency": eta,
        "ok": (zs + zr) % n == 0 and gap > 0,
    }
    if len(found) > 1:
        size = _count(p, "count", 5)
        out["others"] = [
            {"z_sun": s, "z_planet": q, "z_ring": r, "ratio": round(1 + r / s, 5)}
            for _, s, q, r in found[1 : size + 1]
        ]
    words = [
        f"sun {zs}, {n} planets of {zp}, ring {zr}: ratio {fmt_sig(ratio, 5)}, axes at "
        f"{fmt_sig(out['centre_distance'] * 1e3, 5)} mm, "
        f"ring {fmt_sig(out['ring_root'] * 1e3, 5)} mm at the root",
        f"efficiency of the teeth {fmt_sig(100 * eta, 3)} %",
    ]
    if p.get("T_in") is not None:
        t = need(p, "T_in", "torque")
        uneven = number(p, "load_share", None, 1.1 if n <= 3 else 1.25 if n == 4 else 1.5)
        if uneven < 1:
            raise _bad(
                "params.load_share is 1 or more: the load of the worst planet over the mean."
            )
        ft = t * uneven / (n * m * zs / 2)
        out |= {
            "T_out": t * ratio * eta,
            "T_ring": t * (ratio * eta - 1),
            "tooth_force": ft,
            "planet_pin_force": 2 * ft,
        }
        words.append(
            f"output {fmt_sig(out['T_out'], 4)} N m, the ring holds {fmt_sig(out['T_ring'], 4)} N m, "
            f"{fmt_sig(ft, 4)} N on a tooth, "
            f"{fmt_sig(2 * ft, 4)} N on a planet pin"
        )
    if p.get("n") is not None:
        w = need(p, "n", "angular_velocity")
        carrier = w / ratio
        out |= {
            "carrier_speed": carrier * 30 / math.pi,
            "planet_speed": (w - carrier) * zs / zp * 30 / math.pi,
            "meshes_per_turn": n * (1 - 1 / ratio),
        }
        words.append(
            f"carrier {fmt_sig(out['carrier_speed'], 4)} rpm, planets {fmt_sig(out['planet_speed'], 4)} rpm on "
            "their pins"
        )
    _set(
        ctx,
        out,
        {
            "centre_distance sun_tip planet_tip ring_tip ring_root planet_gap": "m",
            "T_out T_ring": "N*m",
            "tooth_force planet_pin_force": "N",
            "carrier_speed planet_speed": "rpm",
        },
    )
    ctx.formula = (
        "z_ring = z_sun + 2 z_planet; i = 1 + z_ring/z_sun; (z_sun + z_ring)/planets whole; (z_sun + "
        "z_planet) sin(pi/N) > "
        "z_planet + 2; efficiency = (1 + z_ring/z_sun (1 - mu (Hv1 + Hv2)))/i"
    )
    ctx.formatted = sentence(words)
    if tip < 1:
        ctx.warn(
            f"The teeth of the ring are {tip:g} modules high instead of 1: full ones would cut the feet of the planets."
        )
    ctx.warn(
        "Ring fixed, sun in, carrier out, teeth without shift. A sun of less than 17 teeth is undercut: give "
        "shift in gear_tooth, or "
        "z_min 17. Bearings, seals and oil are not in the efficiency (gearbox_heat). Strength of the teeth: "
        "plastic_gear or "
        "gear_strength with the torque T_in load_share/planets on the sun."
    )
    return out


# ------------------------------------------------------------------ plastic gears

_FRICTION = {"dry": 0.35, "grease": 0.09, "oil": 0.04}
_HOUSE = {"open": 0.0, "vented": 0.03, "closed": 0.06}  # K m2/W


def layer_share(p: dict[str, Any], raw: Any) -> float:
    """Share of the strength that is left to the teeth: 1 printed flat, less when the load opens the layers (D199)."""
    if choice(p, "print_axis", ("vertical", "horizontal"), "vertical") == "vertical":
        if p.get("layer_share") is not None:
            raise _bad(
                "params.layer_share is for print_axis horizontal: flat gears are loaded in the layers."
            )
        return 1.0
    known = product(raw) if isinstance(raw, str) else None
    measured = known[2] / known[1].strength if known is not None and known[2] else _LAYER_SHARE
    return share(p, "layer_share", measured)


LAYER_WARNING = (
    "Printed with the axis horizontal: the load of some teeth opens the layers. Counted with the strength between them, "
    "measured when the data sheet has it, otherwise half; no fatigue test of such teeth was found. Print gears flat."
)


def _plastic(p: dict[str, Any], side: str) -> tuple[str, float, float, float, float]:
    """As _in_layers, with the strength that the direction of printing leaves."""
    name, e, strength, soft, end = _in_layers(p, side)
    if strength == math.inf:
        return name, e, strength, soft, end
    raw = p.get(f"material{side}") or (p.get("material1") if side == "2" else None)
    return name, e, strength * layer_share(p, raw), soft, end


def _in_layers(p: dict[str, Any], side: str) -> tuple[str, float, float, float, float]:
    """Name, modulus, strength in the layers, softening temperature, temperature at which nothing is left."""
    raw = p.get(f"material{side}")
    if raw is None:
        raw = "PLA" if side == "1" else p.get("material1") or "PLA"
        if side == "2":  # the same plastic, with the same values
            p = {
                **p,
                **{f"{k}2": p.get(f"{k}2", p.get(f"{k}1")) for k in ("E", "strength", "softening")},
            }
    known = product(raw)
    if known is not None:
        name, d, _ = known
        soft = celsius(p, f"softening{side}", d.softening)
        return (
            name,
            number(p, f"E{side}", "pressure", d.E),
            number(p, f"strength{side}", "pressure", d.strength),
            soft,
            max(d.vicat, soft + 5),
        )
    name = choice({"material": raw}, "material", (*_NAMES, "steel"))
    if name == "steel":
        return name, 206e9, math.inf, math.inf, math.inf
    if name == "custom":
        for key in ("E", "strength", "softening"):
            if p.get(f"{key}{side}") is None:
                raise _bad(
                    f"material{side} custom: give E{side}, strength{side} and softening{side} (heat deflection "
                    "temperature at 0.45 "
                    "MPa, C) from the data sheet: print_material has many.",
                    '{"material1": "custom", "E1": [2.3, "GPa"], "strength1": [60, "MPa"], "softening1": 110}',
                )
    d = _PLASTICS.get(name, _PLASTICS["PLA"])
    soft = celsius(p, f"softening{side}", d.softening)
    if soft <= 30:
        raise _bad(
            f"params.softening{side}: heat deflection temperature of the plastic, above 30 C."
        )
    own = name != "custom" and p.get(f"softening{side}") is None
    return (
        name,
        number(p, f"E{side}", "pressure", d.E),
        number(p, f"strength{side}", "pressure", d.strength),
        soft,
        d.vicat if own else soft + 5,
    )


def _warm(temperature: float, end: float) -> float:
    """Share of the strength at 23 C that is left: a straight line to the Vicat temperature, as in print_strength."""
    if end == math.inf or temperature <= 23:
        return 1.0
    return max(0.0, (end - temperature) / (end - 23))


class _Try:
    """One pair of plastic gears under its load."""

    def __init__(self, q: dict[str, Any], m: float, b: float, z1: int, z2: int) -> None:
        self.m, self.b, self.z = m, b, (z1, z2)
        self.cone = 0.0
        slant = math.radians(q["beta"])
        pair = {"m": m, "z1": z1, "z2": z2, "x1": q["x1"], "x2": q["x2"], "beta_deg": q["beta"]}
        if (
            q["teeth"] == "bevel"
        ):  # equivalent spur gears at the middle of the face (Tredgold), shafts at 90 degrees
            self.cone = m / 2 * math.hypot(z1, z2)
            if b > self.cone / 3 * (1 + 1e-9):
                raise _bad("params.b: a bevel gear is at most a third of its cone distance wide.")
            self.lean = math.atan2(z1, z2)
            m *= 1 - 0.5 * b / self.cone
            pair |= {
                "m": m,
                "z1": round(z1 / math.cos(self.lean)),
                "z2": round(z2 / math.sin(self.lean)),
            }
        if q["a"]:
            pair["a"] = q["a"]
        self.g = g = _Pair(pair)
        across = m * z1 if self.cone else g.d[0]
        self.ft = 2 * q["T"] / across
        self.v = q["w"] * across / 2
        over = b * math.sin(slant) / (math.pi * m)
        share_ = 1 - min(over, 1.0) * min(q["beta"], 30.0) / 120
        e = [
            (math.sqrt((da / 2) ** 2 - (db / 2) ** 2) - db / 2 * math.tan(g.aw)) / g.pbt
            for da, db in zip(g.da, g.db, strict=True)
        ]
        self.hv = loss_factor(*g.z, e[0], e[1])
        self.lost = q["T"] * q["w"] * q["mu"] * self.hv
        box = q["house"] / q["area"] if q["area"] else 0.0
        speed = (self.v * m * 1e3) ** 0.75
        self.temps, self.flanks, self.stress, self.allowed, self.safety = [], [], [], [], []
        for i in (0, 1):
            _, _, strength, _, end = q["mat"][i]
            metal = strength == math.inf
            hot = [
                q["T0"] + self.lost * (k / (b * 1e3 * self.z[i] * speed) + box) * q["duty"] ** 0.64
                for k in (2100.0, 9000.0)
            ]
            self.temps.append(hot[0])
            self.flanks.append(hot[1])
            yf, ys, _ = root_factors(g.z[i], g.x[i], g.an, slant, g.da[i], m, g.eps, (1.25, 0.25))
            s = self.ft * q["K"] / (b * m) * yf * ys * share_
            self.stress.append(s)
            cycles = q["cycles"] * (1 if i == 0 else z1 / z2)
            life = min(1.0, 0.1 * (2e6 / max(cycles, 1.0)) ** (1 / 5.5))
            lim = math.inf if metal else strength * life * _warm(hot[0], end) * q["turned"]
            if not metal and q["lim"]:
                lim = q["lim"]
            self.allowed.append(lim)
            self.safety.append(math.inf if metal else lim / s)
        self.bend = (
            7.5
            * self.ft
            / b
            * sum(
                1 / (x[1] * max(_warm(t, x[4]), 0.05))
                for x, t in zip(q["mat"], self.temps, strict=True)
            )
        )
        self.worst = min(self.safety)
        self.cool = all(t <= x[3] - 10 for t, x in zip(self.flanks, q["mat"], strict=True))
        self.good = self.worst >= q["S"] and self.cool
        self.bulk = (self.cone or g.a) ** 2 * b


def size_pairs(
    q: dict[str, Any],
    second: Any,
    starts: list[int],
    wide: float,
    far: float,
    modules: tuple[float, ...] = _MODULES,
) -> list[_Try]:
    """Pairs that hold, the smallest first: for each module and number of teeth the narrowest width that is enough."""
    table: list[_Try] = []
    for m in modules:
        for z1 in starts:
            z2 = second(z1)
            if z2 < 5 or m / 1e3 * (z1 + z2) / 2 > far:
                continue
            for k in (6, 8, 10, 12, 15):
                if k * m / 1e3 > wide + 1e-12:
                    break
                try:
                    t = _Try(q, m / 1e3, k * m / 1e3, z1, z2)
                except ToolError:
                    continue
                if t.good:
                    table.append(t)
                    break
    table.sort(key=lambda t: (t.bulk, t.m))
    return table


def load_case(p: dict[str, Any]) -> dict[str, Any]:
    """Torque, speed, materials and life of a pair of plastic gears, shared by plastic_gear and gear_train."""
    w = need(p, "n1", "angular_velocity")
    if (p.get("P") is None) == (p.get("T1") is None):
        raise _bad(
            "Give P or T1, with n1.",
            '{"T1": 0.5, "n1": [300, "rpm"], "ratio": 3, "material1": "PETG", "lubrication": "grease", "hours": 500}',
        )
    torque = need(p, "T1", "torque") if p.get("T1") is not None else need(p, "P", "power") / w
    if p.get("cycles") is not None and p.get("hours") is not None:
        raise _bad("Give hours or cycles (turns of the pinion), not both.")
    hours = number(p, "hours", None, 500.0)
    cycles = number(p, "cycles", None, w / (2 * math.pi) * 3600 * hours)
    mats = (_plastic(p, "1"), _plastic(p, "2"))
    if all(x[2] == math.inf for x in mats):
        raise _bad("Two steel gears: gear_strength. Here at least one is plastic.")
    oil = choice(p, "lubrication", tuple(_FRICTION), "grease")
    house = choice(p, "housing", tuple(_HOUSE), "open")
    if (house != "open") != (p.get("housing_area") is not None):
        raise _bad(
            "params.housing vented or closed needs housing_area (outside surface, m2), and the area needs them."
        )
    safety = number(p, "safety", None, 1.3)  # the fatigue curve already has 97.7 % of survival
    teeth = choice(p, "teeth", ("spur", "helical", "herringbone", "bevel"), "spur")
    beta = _opt(p, "beta_deg", None, 0.0 if teeth in ("spur", "bevel") else 20.0)
    if (beta > 0) != (teeth in ("helical", "herringbone")) or beta > 35:
        raise _bad(
            "params.beta_deg, up to 35, is for teeth helical or herringbone; bevel gears here have straight teeth."
        )
    if teeth == "bevel" and p.get("a") is not None:
        raise _bad("params.a: bevel gears have a cone distance, not a centre distance.")
    return {
        "oil": oil,
        "teeth": teeth,
        "beta": beta,
        "T": torque,
        "w": w,
        "mat": mats,
        "mu": number(p, "mu", None, _FRICTION[oil]),
        "T0": celsius(p, "ambient", 23.0),
        "duty": share(p, "duty", 1.0),
        "K": number(p, "K_A", None, 1.25) * 1.2,  # 1.2: load not even along the width
        "S": safety,
        "house": _HOUSE[house],
        "area": need(p, "housing_area", "area") if house != "open" else 0.0,
        "cycles": cycles,
        "turned": 0.7 if yes_no(p, "reversing") else 1.0,
        "lim": _opt(p, "sigma_F_lim", "pressure", 0.0),
        "x1": _signed(p, "x1"),
        "x2": _signed(p, "x2"),
        "a": _opt(p, "a", "length", 0.0),
    }


@op(
    "plastic_gear",
    (
        "P",
        "T1",
        "n1",
        "ratio",
        "z1",
        "z2",
        "m",
        "b",
        "x1",
        "x2",
        "a",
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
        "sigma_F_lim",
        "lubrication",
        "mu",
        "hours",
        "cycles",
        "ambient",
        "duty",
        "K_A",
        "safety",
        "housing",
        "housing_area",
        "reversing",
        "wear_rate",
        "b_max",
        "a_max",
        "teeth",
        "beta_deg",
    ),
)
def _plastic_gear(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q = load_case(p)
    torque, mats, cycles, oil = q["T"], q["mat"], q["cycles"], q["oil"]
    fixed = p.get("m") is not None
    if fixed and (p.get("b") is None or p.get("z1") is None):
        raise _bad("To check a pair give m, b, z1 and z2 (or ratio); to size it leave out m and b.")
    if not fixed and (p.get("b") is not None or p.get("a") is not None):
        raise _bad("params.b and a go with m: to size the pair give b_max and a_max.")
    if (p.get("z2") is None) == (p.get("ratio") is None):
        raise _bad("Give z2 or ratio.")

    def second(z1: int) -> int:
        return (
            integer(p, "z2", 5) if p.get("z2") is not None else round(z1 * need(p, "ratio", None))
        )

    table: list[_Try] = []
    if fixed:
        z1 = integer(p, "z1", 5)
        best = _Try(q, need(p, "m", "length"), need(p, "b", "length"), z1, second(z1))
    else:
        wide, far = number(p, "b_max", "length", 0.05), number(p, "a_max", "length", 1.0)
        starts = [integer(p, "z1", 5)] if p.get("z1") is not None else [17, 20, 24, 30, 36]
        table = size_pairs(q, second, starts, wide, far)
        if not table:
            raise _bad(
                "No pair up to module 5 mm holds within these limits: less torque or speed, grease or oil, a "
                "stronger or hotter "
                "plastic (print_material), two stages, or larger b_max and a_max."
            )
        best = table[0]
    g = best.g
    oblique = math.tan(g.an) / math.cos(math.radians(q["beta"]))
    if best.cone:
        lean = best.lean
        extra = {
            "cone_distance": best.cone,
            "cone_angle_1": math.degrees(lean),
            "cone_angle_2": 90 - math.degrees(lean),
            "d1": best.m * best.z[0],
            "d2": best.m * best.z[1],
            "radial_force": best.ft * oblique * math.cos(lean),
            "axial_force": best.ft * oblique * math.sin(lean),
        }
    else:
        push = 0.0 if q["teeth"] == "herringbone" else best.ft * math.tan(math.radians(q["beta"]))
        extra = {
            "a": g.a,
            "da1": g.da[0],
            "da2": g.da[1],
            "radial_force": best.ft * oblique,
            "axial_force": push,
        }
    out: dict[str, Any] = {
        "m": best.m,
        "b": best.b,
        "z1": best.z[0],
        "z2": best.z[1],
        "ratio": best.z[1] / best.z[0],
        "teeth": q["teeth"],
        **extra,
        "T1": torque,
        "tangential_force": best.ft,
        "speed": best.v,
        "root_stress_1": best.stress[0],
        "root_stress_2": best.stress[1],
        "root_temperature_1": best.temps[0],
        "root_temperature_2": best.temps[1],
        "flank_temperature_1": best.flanks[0],
        "flank_temperature_2": best.flanks[1],
        "heat": best.lost,
        "tooth_deflection": best.bend,
        "cycles": cycles,
        "safety": best.worst,
        "ok": best.good,
    }
    for i in (0, 1):
        if best.allowed[i] != math.inf:
            out[f"allowable_{i + 1}"] = best.allowed[i]
    if len(table) > 1:
        out["others"] = [
            {
                "m_mm": t.m * 1e3,
                "b_mm": t.b * 1e3,
                "z1": t.z[0],
                "z2": t.z[1],
                "a_mm": round((t.cone or t.g.a) * 1e3, 4),
                "safety": round(t.worst, 3),
            }
            for t in table[1:6]
        ]
    if p.get("wear_rate") is not None:
        rate = need(p, "wear_rate", None) * 1e-9  # mm3/(N m) to m3/(N m) is 1e-9
        for i in (0, 1):
            turns = cycles * (1 if i == 0 else best.z[0] / best.z[1])
            flank = 2.25 * best.m / math.cos(g.an)
            out[f"wear_{i + 1}"] = (
                torque
                * (1 if i == 0 else best.z[1] / best.z[0])
                * 2
                * math.pi
                * turns
                * best.hv
                * rate
                / (best.b * best.z[i] * flank)
            )
        if max(out["wear_1"], out["wear_2"]) > 0.15 * best.m:
            ctx.warn(
                "The flanks wear by more than 0.15 of the module in this life: wider gears or grease."
            )
            out["ok"] = False
    names = [x[0] for x in mats]
    words = [
        f"module {fmt_sig(best.m * 1e3)} mm, {best.z[0]} and {best.z[1]} teeth, {fmt_sig(best.b * 1e3)} mm wide, "
        + ("cone distance " if best.cone else "axes at ")
        + f"{fmt_sig((best.cone or g.a) * 1e3, 5)} mm ({names[0]} and {names[1]})",
        f"{fmt_sig(torque, 4)} N m: {fmt_sig(max(best.stress) / 1e6, 3)} MPa at the root, teeth at "
        f"{fmt_sig(max(best.temps), 3)} C and "
        f"flanks at {fmt_sig(max(best.flanks), 3)} C",
        f"safety {fmt_sig(best.worst, 3)} for {fmt_sig(cycles, 3)} turns of the pinion: "
        + ("good" if out["ok"] else "NOT enough"),
    ]
    if not best.cool:
        ctx.warn(
            "The flanks come within 10 C of the softening temperature: they melt and wear. Grease, oil, more "
            "width, less speed."
        )
    if best.bend > 0.07 * best.m:
        ctx.warn(
            f"The teeth bend by {fmt_sig(best.bend * 1e3, 2)} mm, over 0.07 of the module: they knock and wear. "
            "More width, a larger "
            "module, a stiffer plastic."
        )
    if best.m < 0.8e-3:
        ctx.warn(
            "Below module 0.8 mm a 0.4 mm nozzle draws two lines in a tooth: resin, or a 0.2 mm nozzle."
        )
    if p.get("mu") is None:
        ctx.warn(
            f"Friction assumed {_FRICTION[oil]:g} ({oil}); measured dry pairs go from 0.25 to 0.45. Give mu if "
            "you know it."
        )
    _set(
        ctx,
        out,
        {
            "m b a da1 da2 d1 d2 cone_distance tooth_deflection wear_1 wear_2": "m",
            "cone_angle_1 cone_angle_2": "deg",
            "T1": "N*m",
            "tangential_force radial_force axial_force": "N",
            "speed": "m/s",
            "root_stress_1 root_stress_2 allowable_1 allowable_2": "Pa",
            "root_temperature_1 root_temperature_2 flank_temperature_1 flank_temperature_2": "C",
            "heat": "W",
        },
    )
    ctx.formula = (
        "sigma = Ft K/(b m) Y_F Y_S (ISO 6336); T = T0 + P mu Hv (k/(b z (v m)^0.75) + R/A) duty^0.64, k "
        "2100 root, 9000 flank (VDI "
        "2736); allowable = strength (2e6/N)^(1/5.5)/10 (T_Vicat - T)/(T_Vicat - 23); deflection 7.5 Ft/b (1/E1 + 1/E2)"
    )
    ctx.formatted = sentence(words)
    if p.get("print_axis") == "horizontal":
        ctx.warn(LAYER_WARNING)
    ctx.warn(
        "Gears printed flat (teeth in the layers) unless print_axis says horizontal, solid, with 0.1 to 0.3 mm of backlash. A "
        "shaft printed upright in one piece with its gear twists and bends between the layers: steel shaft. The fatigue curve "
        "(Ezeh and Susmel, 97.7 % of "
        "survival) was measured on PLA and is used for every plastic; the temperature agrees within 5 C with "
        "published tests at a friction of 0.18, and friction is the "
        "unknown. Before trusting a gearbox run a test at 1.5 times the torque and feel the teeth."
    )
    return out


# ------------------------------------------------------------------ heat and oil


@op(
    "gearbox_heat",
    (
        "P_in",
        "efficiency",
        "extra_loss",
        "area",
        "wall",
        "k_wall",
        "h",
        "ambient",
        "T_max",
        "inner_volume",
        "parts_volume",
        "fill",
        "lubricant",
        "duty",
        "assembly_temperature",
    ),
)
def _heat(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    power, eta = need(p, "P_in", "power"), share(p, "efficiency")
    duty = share(p, "duty", 1.0)
    lost = (power * (1 - eta) + _opt(p, "extra_loss", "power", 0.0)) * duty
    area, h = need(p, "area", "area"), number(p, "h", "heat_transfer_coefficient", 12.0)
    wall, k = _opt(p, "wall", "length", 0.0), number(p, "k_wall", "thermal_conductivity", 0.2)
    resistance = 1 / (h * area) + wall / (k * area)
    air, top = celsius(p, "ambient", 25.0), celsius(p, "T_max", 60.0)
    if top <= air:
        raise _bad("params.T_max is above the ambient temperature.")
    hot = air + lost * resistance
    most = (top - air) / resistance
    out: dict[str, Any] = {
        "heat": lost,
        "thermal_resistance": resistance,
        "T_inside": hot,
        "T_surface": air + lost / (h * area),
        "heat_allowed": most,
        "ok": hot <= top,
    }
    if eta < 1:
        out["power_allowed"] = max(
            0.0, (most / duty - _opt(p, "extra_loss", "power", 0.0)) / (1 - eta)
        )
    words = [
        f"{fmt_sig(lost, 3)} W of heat: inside {fmt_sig(hot, 3)} C, surface {fmt_sig(out['T_surface'], 3)} C: "
        + ("good" if out["ok"] else f"TOO HOT for {fmt_sig(top, 3)} C")
    ]
    if p.get("inner_volume") is not None:
        room = need(p, "inner_volume", "volume") - _opt(p, "parts_volume", "volume", 0.0)
        if room <= 0:
            raise _bad("params.parts_volume fills the whole box.")
        kind = choice(p, "lubricant", ("oil", "grease"), "grease")
        fill = share(p, "fill", 0.35 if kind == "grease" else 0.4)
        start = celsius(p, "assembly_temperature", 20.0)
        amount = fill * room
        grown = amount * (1 + 7e-4 * (hot - start))
        out["lubricant_volume"] = amount
        out["lubricant_mass"] = amount * (900.0 if kind == "grease" else 870.0)
        if grown < room:
            out["pressure_rise"] = 101325 * (
                (hot + 273.15) / (start + 273.15) * (room - amount) / (room - grown) - 1
            )
            words.append(
                f"{fmt_sig(amount * 1e6, 3)} mL of {kind}; sealed without a vent it reaches "
                f"{fmt_sig(out['pressure_rise'] / 1e5, 3)} bar"
            )
            if out["pressure_rise"] > 2e4:
                ctx.warn(
                    "Lip seals leak above a few tenths of a bar: a vent at the top, with a small filter."
                )
        else:
            out["ok"] = False
            ctx.warn("The warm lubricant fills the whole box: less of it.")
    _set(
        ctx,
        out,
        {
            "heat heat_allowed power_allowed": "W",
            "thermal_resistance": "K/W",
            "T_inside T_surface": "C",
            "lubricant_volume": "m3",
            "lubricant_mass": "kg",
            "pressure_rise": "Pa",
        },
    )
    ctx.formula = "T = Ta + P (1 - eta) (1/(h A) + wall/(k A)); sealed air p T V; lubricant grows 0.07 % for a degree"
    ctx.formatted = sentence(words)
    ctx.warn(
        "Typical values when missing: 12 W/(m2 K) in still air with radiation, 0.2 W/(m K) for the wall of a "
        "printed box (aluminium: "
        "160). Steady state, after some hours. Oil touches the lowest teeth by 2 to 3 modules; grease fills "
        "30 to 50 % of the free "
        "space: more only heats. Printed walls sweat oil: 4 perimeters or more, or an inner coat of epoxy; "
        "check the plastic with the oil."
    )
    return out


# ------------------------------------------------------------------ standard interfaces

_ENDS = (
    (6, 16),
    (8, 20),
    (9, 20),
    (11, 23),
    (14, 30),
    (19, 40),
    (24, 50),
    (28, 60),
    (38, 80),
    (42, 110),
    (48, 110),
    (55, 110),
)
_TYPES = {"planetary": "P", "helical": "C", "worm": "W", "cycloidal": "X", "bevel": "R"}
_POSITIONS = ("B3", "B6", "B7", "B8", "V5", "V6")


@op(
    "gearbox_interface",
    (
        "type",
        "size",
        "ratios",
        "motor",
        "motor_shaft",
        "motor_torque",
        "output_shaft",
        "output_frame",
        "output_mount",
        "output_ends",
        "wheel_side",
        "position",
        "T_rated",
        "service_factor",
        "efficiency",
        "tau_allow",
    ),
)
def _interface(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    from .eng_standard_parts import _frame, key_for  # pyright: ignore[reportPrivateUsage]

    kind = choice(p, "type", tuple(_TYPES), "planetary")
    size = need(p, "size", "length")
    ratios = p.get("ratios")
    if (
        not isinstance(ratios, list)
        or not 1 <= len(ratios) <= 4
        or any(isinstance(r, bool) or not isinstance(r, int | float) or r < 1 for r in ratios)
    ):
        raise _bad(
            "params.ratios: the ratio of each stage, 1 to 4 of them.",
            '{"size": [60, "mm"], "ratios": [5, 5], "motor": "NEMA23", "motor_torque": 1.2, "output_shaft": [14, "mm"]}',
        )
    ratio = math.prod(ratios)
    motor: dict[str, Any] = {"frame": p.get("motor")}
    if p.get("motor_shaft") is not None:
        motor["shaft"] = p["motor_shaft"]
    if str(p.get("motor", "")).upper().startswith(("IEC", "PAM")) or (
        str(p.get("motor", "")).isdigit() and int(p["motor"]) > 50
    ):
        motor["mount"] = p.get("output_mount") or "B14"
    face = _frame(motor, Ctx())
    d = need(p, "output_shaft", "length")
    eta = share(p, "efficiency", 0.9 if kind != "worm" else 0.7)
    out: dict[str, Any] = {
        "ratio": ratio,
        "stages": len(ratios),
        "input_shaft": face["shaft"],
        "input_pilot": face["pilot"],
        "input_bolt_circle": face["bolt_circle"],
        "input_bolts": 4,
        "input_flange": face.get("flange", face.get("width")),
        "output_shaft": d,
        "output_length": next((e for s, e in _ENDS if s >= d * 1e3 - 1e-9), 110) / 1e3,
    }
    key = key_for(d)
    if key:
        out |= {
            "output_key_b": key["b"],
            "output_key_h": key["h"],
            "output_over_key": d - key["t1"] + key["h"],
        }
    tag = face["frame"].replace("NEMA ", "N").replace("IEC ", "I")
    label = [
        f"{_TYPES[kind]}{fmt_sig(size * 1e3)}",
        str(len(ratios)),
        f"i{fmt_sig(ratio, 4)}",
        tag + (f"{face['mount']}" if "mount" in face else ""),
        f"S{fmt_sig(d * 1e3)}" + ("K" if key else "D"),
    ]
    if p.get("output_frame") is not None:
        mount: dict[str, Any] = {"frame": p["output_frame"]}
        if not str(p["output_frame"]).upper().startswith("NEMA"):
            mount["mount"] = choice(p, "output_mount", ("B5", "B14"), "B14")
        elif p.get("output_mount") is not None and "mount" not in motor:
            raise _bad("params.output_mount is for IEC flanges.")
        o = _frame(mount, Ctx())
        out |= {
            "output_pilot": o["pilot"],
            "output_bolt_circle": o["bolt_circle"],
            "output_flange": o.get("flange", o.get("width")),
        }
        label.append(
            "F" + o["frame"].replace("NEMA ", "N").replace("IEC ", "I") + str(o.get("mount", ""))
        )
        if o["pilot"] <= d:
            raise _bad(
                "The output shaft does not pass through the pilot of output_frame: a larger flange."
            )
    if kind not in ("bevel", "worm") and (p.get("output_ends") or p.get("wheel_side")) is not None:
        raise _bad(
            "params.output_ends and wheel_side are for right-angle gearboxes, type bevel or worm."
        )
    if kind in ("bevel", "worm"):
        ends, side = (
            choice(p, "output_ends", ("S", "D"), "S"),
            choice(p, "wheel_side", ("A", "B"), "A"),
        )
        label.append(ends + side)
        out |= {
            "output_ends": ends,
            "wheel_side": side,
            "output_turns": "as drawn" if side == "A" else "against side A, with the same motor",
        }
    if p.get("position") is not None:
        label.append(choice(p, "position", _POSITIONS))
    out["code"] = "-".join(label)
    words = [
        f"{out['code']}: {kind} gearbox, ratio {fmt_sig(ratio, 5)} in {len(ratios)} "
        f"stage{'s' if len(ratios) > 1 else ''}, motor "
        f"{face['frame']} (shaft {fmt_sig(face['shaft'] * 1e3)} mm, pilot {fmt_sig(face['pilot'] * 1e3)} mm)",
        f"output shaft {fmt_sig(d * 1e3)} x {fmt_sig(out['output_length'] * 1e3)} mm"
        + (f" with key {key['b'] * 1e3:g} x {key['h'] * 1e3:g}" if key else ", with a flat"),
    ]
    if p.get("motor_torque") is not None:
        torque = need(p, "motor_torque", "torque") * ratio * eta
        factor = number(p, "service_factor", None, 1.5)
        depth = key["t1"] if key else 0.0
        out |= {
            "T_out": torque,
            "T_needed": torque * factor,
            # solid circle that fits beside the keyway
            "shaft_stress": 16 * torque * factor / (math.pi * (d - depth) ** 3),
        }
        limit = number(p, "tau_allow", "pressure", 60e6)
        good = out["shaft_stress"] <= limit
        words.append(
            f"output {fmt_sig(torque, 4)} N m, {fmt_sig(torque * factor, 4)} N m with the service factor "
            f"{fmt_sig(factor)}; "
            f"{fmt_sig(out['shaft_stress'] / 1e6, 3)} MPa in the shaft"
            + ("" if good else ": TOO THIN")
        )
        if p.get("T_rated") is not None:
            rated = need(p, "T_rated", "torque")
            out["T_motor_max"] = rated / (ratio * eta * factor)
            good = good and torque * factor <= rated * (1 + 1e-9)
            words.append(
                "the teeth hold"
                if torque * factor <= rated * (1 + 1e-9)
                else "the motor is TOO STRONG for T_rated"
            )
        out["ok"] = good
    elif any(p.get(k) is not None for k in ("T_rated", "service_factor", "tau_allow")):
        raise _bad("params.T_rated, service_factor and tau_allow need motor_torque.")
    _set(
        ctx,
        out,
        {
            "input_shaft input_pilot input_bolt_circle input_flange output_shaft output_length output_key_b "
            "output_key_h "
            "output_over_key output_pilot output_bolt_circle output_flange": "m",
            "T_out T_needed T_motor_max": "N*m",
            "shaft_stress": "Pa",
        },
    )
    ctx.formula = "code = type and size - stages - ratio - motor face - output shaft (K key, D flat) - output flange"
    ctx.formatted = sentence(words)
    ctx.warn(
        "The code is a proposal of this server, not a standard: the faces and the shafts are (IEC 60072-1, "
        "NEMA ICS 16, DIN 6885). "
        "Keep the same faces for all the sizes of a series, and give for each size the torque proved on a test bench."
    )
    return out
