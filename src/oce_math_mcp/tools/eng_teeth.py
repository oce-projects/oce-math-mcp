"""eng_calc: teeth with profile shift, strength of gears, cams, bearings in pairs and their oil film (D183).

Formulas: involute geometry of ISO 21771 (span over k teeth, measure over pins, backlash); tooth root and flank stress of ISO
6336-2 and -3, method B, 2006 edition (form factor and stress correction at the outer point of single contact); motion laws
of cams with radius of curvature and pressure angle; thrust that tapered and angular bearings give to each other; film of oil of
Hamrock and Dowson (point) and of Pan and Hamrock (line).
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, integer, need, qty
from .eng_design import number, op, sentence
from .eng_heads import _units  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _opt


def _inv(a: float) -> float:
    return math.tan(a) - a


def _arc_inv(value: float) -> float:
    """The angle whose involute is `value` (0 <= angle < pi/2)."""
    lo, hi = 0.0, math.pi / 2 - 1e-9
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _inv(mid) < value else (lo, mid)
    return (lo + hi) / 2


class _Pair:
    """Geometry of two external gears, lengths in m."""

    def __init__(self, p: dict[str, Any]) -> None:
        self.m = need(p, "m", "length")
        self.z = (integer(p, "z1", 4), integer(p, "z2", 4))
        self.x = tuple(qty(p, k, None, positive=False, default=0.0) or 0.0 for k in ("x1", "x2"))
        if max(abs(v) for v in self.x) > 1.5:
            raise _bad("params.x1, x2: shift of the profile over the module, from -1.5 to 1.5.")
        self.an = math.radians(number(p, "alpha_deg", None, 20.0))
        self.beta = math.radians(_opt(p, "beta_deg", None, 0.0))
        if not (math.radians(10) <= self.an <= math.radians(35) and self.beta <= math.radians(45)):
            raise _bad("alpha_deg is from 10 to 35 degrees (usually 20), beta_deg from 0 to 45.")
        cb = math.cos(self.beta)
        self.at = math.atan(math.tan(self.an) / cb)
        self.mt = self.m / cb
        total, shift = sum(self.z), sum(self.x)
        value = _inv(self.at) + 2 * shift * math.tan(self.an) / total
        if value <= 0:
            raise _bad("The sum of x1 and x2 is too low for these teeth.")
        self.aw0 = _arc_inv(value)
        self.a0 = self.mt * total / 2 * math.cos(self.at) / math.cos(self.aw0)
        given = qty(p, "a", "length", need=False)
        self.a = self.a0 if given is None else given
        cos = self.mt * total / 2 * math.cos(self.at) / self.a
        if cos >= 1 or self.a < self.a0 * (1 - 1e-9):
            raise _bad(
                f"params.a: with these shifts the teeth jam below {self.a0 * 1e3:.6g} mm. A larger distance, or less shift."
            )
        self.aw = math.acos(cos)
        self.tip = number(p, "addendum", None, 1.0)
        self.root = number(p, "dedendum", None, 1.25)
        self.d = tuple(self.mt * z for z in self.z)
        self.db = tuple(d * math.cos(self.at) for d in self.d)
        # the tips are shortened so that the clearance of the basic rack is kept
        cut = (self.a0 - self.mt * total / 2) / self.m - shift
        self.da = tuple(
            d + 2 * self.m * (self.tip + x + cut) for d, x in zip(self.d, self.x, strict=True)
        )
        self.df = tuple(
            d - 2 * self.m * (self.root - x) for d, x in zip(self.d, self.x, strict=True)
        )
        if any(da <= db for da, db in zip(self.da, self.db, strict=True)):
            raise _bad(
                "The teeth of one gear end below their base circle: more teeth or more shift."
            )
        reach = [
            math.sqrt((da / 2) ** 2 - (db / 2) ** 2)
            for da, db in zip(self.da, self.db, strict=True)
        ]
        self.pbt = math.pi * self.mt * math.cos(self.at)
        self.eps = (sum(reach) - self.a * math.sin(self.aw)) / self.pbt

    def thickness(self, i: int, diameter: float) -> float:
        """Transverse thickness of a tooth at a diameter."""
        s = self.mt * (math.pi / 2 + 2 * self.x[i] * math.tan(self.an))
        a = math.acos(min(1.0, self.db[i] / diameter))
        return diameter * (s / self.d[i] + _inv(self.at) - _inv(a))


_PAIR = ("m", "z1", "z2", "x1", "x2", "alpha_deg", "beta_deg", "a", "addendum", "dedendum")


@op("gear_tooth", (*_PAIR, "k1", "k2", "pin_d", "thinning", "b"))
def _tooth(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    g = _Pair(p)
    thin = _opt(p, "thinning", "length", 0.0)  # off the normal thickness of each tooth
    if thin >= g.m:
        raise _bad(
            "params.thinning, taken off each tooth for the play, is a small part of the module."
        )
    cn, sn = math.cos(g.an), math.sin(g.an)
    play = 2 * g.a * (_inv(g.aw) - _inv(g.aw0)) + 2 * thin / math.cos(g.beta) * (
        math.cos(g.at) / math.cos(g.aw)
    )
    out: dict[str, Any] = {
        "a": g.a,
        "a_without_play": g.a0,
        "working_angle_deg": math.degrees(g.aw),
        "contact_ratio": g.eps,
        "backlash": play,
        "ratio": g.z[1] / g.z[0],
    }
    base = math.asin(math.sin(g.beta) * cn)
    for i in (0, 1):
        n, z, x = str(i + 1), g.z[i], g.x[i]
        # number of teeth whose span touches near the middle of the flank, at the circle d + 2 x m
        if p.get("k" + n) is not None:
            k = integer(p, "k" + n, 1)
        else:
            mid = max(g.d[i] + 2 * x * g.m, g.db[i] * (1 + 1e-9))
            a_mid = math.acos(g.db[i] / mid)
            per = _inv(g.at) + 2 * x * math.tan(g.an) / z
            reach = math.tan(a_mid) / math.cos(base) ** 2
            k = max(1, min(z - 1, round(z / math.pi * (reach - per) + 0.5)))
        span = g.m * cn * (math.pi * (k - 0.5) + z * _inv(g.at)) + 2 * x * g.m * sn - thin * cn
        pin = number(p, "pin_d", "length", 1.728 * g.m)
        middle = (
            (pin / cn - thin) / (g.m * z)
            - math.pi / (2 * z)
            + _inv(g.at)
            + 2 * x * math.tan(g.an) / z
        )
        if middle <= 0:
            raise _bad("params.pin_d is too thin: the pins touch the bottom of the teeth.")
        spot = _arc_inv(middle)
        centre = g.db[i] / math.cos(spot)
        over = (centre if z % 2 == 0 else centre * math.cos(math.pi / (2 * z))) + pin
        out |= {
            "d" + n: g.d[i],
            "da" + n: g.da[i],
            "df" + n: g.df[i],
            "db" + n: g.db[i],
            "thickness_" + n: g.m * (math.pi / 2 + 2 * x * math.tan(g.an)) - thin,
            "tip_thickness_" + n: g.thickness(i, g.da[i]) * math.cos(g.beta) - thin,
            "k" + n: k,
            "span_" + n: span,
            "over_pins_" + n: over,
        }
        least = g.tip - z * math.sin(g.at) ** 2 / (2 * math.cos(g.beta))
        if x < least - 1e-9:
            ctx.warn(f"Gear {n} is undercut: x{n} of at least {fmt_sig(least, 3)}, or more teeth.")
        if out["tip_thickness_" + n] < 0.2 * g.m:
            ctx.warn(f"The tooth tips of gear {n} are almost pointed: less shift.")
    if p.get("b") is not None:
        out["overlap_ratio"] = need(p, "b", "length") * math.sin(g.beta) / (math.pi * g.m)
        need_b = max(out["span_1"], out["span_2"]) * math.sin(base)
        if g.beta > 0 and need(p, "b", "length") < need_b:
            ctx.warn("The gear is too narrow for the span: measure over balls.")
    if g.eps < 1.1:
        ctx.warn(f"Contact ratio {fmt_sig(g.eps, 3)}: below 1.1 the teeth hand over badly.")
    if play <= 0:
        ctx.warn(
            "No play between the teeth: give thinning (0.03 to 0.06 of the module) or a larger distance a."
        )
    ctx.units = {
        k: "m"
        for k in out
        if k[:-1] in ("d", "da", "df", "db", "thickness_", "tip_thickness_", "span_", "over_pins_")
    }
    ctx.units |= {"a": "m", "a_without_play": "m", "backlash": "m", "working_angle_deg": "deg"}
    ctx.formula = (
        "inv aw = inv at + 2 (x1 + x2) tan an/(z1 + z2); a = mt (z1 + z2)/2 cos at/cos aw; W = m cos an (pi (k - 0.5) "
        "+ z inv at) + "
        "2 x m sin an; over pins M = db/cos f + dp, inv f = dp/(z m cos an) - pi/(2 z) + inv at + 2 x tan an/z; "
        "backlash 2 a (inv aw' - inv aw)"
    )
    ctx.formatted = sentence(
        [
            f"centre distance {fmt_sig(g.a * 1e3, 7)} mm, backlash {fmt_sig(play * 1e3, 3)} mm, contact ratio "
            f"{fmt_sig(g.eps, 4)}",
            f"span of gear 1 over {out['k1']} teeth {fmt_sig(out['span_1'] * 1e3, 6)} mm, of gear 2 over {out['k2']} "
            f"teeth {fmt_sig(out['span_2'] * 1e3, 6)} mm",
        ]
    )
    return out


def root_factors(
    z: int,
    x: float,
    an: float,
    beta: float,
    da: float,
    m: float,
    eps: float,
    rack: tuple[float, float],
) -> tuple[float, float, dict[str, float]]:
    """Y_F and Y_S of ISO 6336-3 method B for an external gear cut by a rack (dedendum, tip radius over the module)."""
    hf, rho = rack
    base = math.asin(math.sin(beta) * math.cos(an))
    zn = z / (math.cos(base) ** 2 * math.cos(beta))
    eps_n = eps / math.cos(base) ** 2
    e = math.pi / 4 - hf * math.tan(an) - (1 - math.sin(an)) * rho / math.cos(an)
    g = rho - hf + x
    h = 2 / zn * (math.pi / 2 - e) - math.pi / 3
    theta = math.pi / 6
    for _ in range(200):  # Newton on theta = 2 G/zn tan(theta) - H
        f = theta - 2 * g / zn * math.tan(theta) + h
        step = f / (1 - 2 * g / zn / math.cos(theta) ** 2)
        theta -= step
        if abs(step) < 1e-14:
            break
    s = zn * math.sin(math.pi / 3 - theta) + math.sqrt(3) * (g / math.cos(theta) - rho)
    fillet = rho + 2 * g * g / (math.cos(theta) * (zn * math.cos(theta) ** 2 - 2 * g))
    dbn, dan = zn * math.cos(an), zn + da / m - z / math.cos(beta)
    line = math.sqrt((dan / 2) ** 2 - (dbn / 2) ** 2) - math.pi * math.cos(an) * (
        max(eps_n, 1.0) - 1
    )
    den = 2 * math.sqrt(line * line + (dbn / 2) ** 2)
    ae = math.acos(dbn / den)
    gamma = (math.pi / 2 + 2 * x * math.tan(an)) / zn + _inv(an) - _inv(ae)
    load = ae - gamma
    arm = 0.5 * (
        (math.cos(gamma) - math.sin(gamma) * math.tan(load)) * den
        - zn * math.cos(math.pi / 3 - theta)
        - g / math.cos(theta)
        + rho
    )
    form = 6 * arm * math.cos(load) / (s * s * math.cos(an))
    q, ell = s / (2 * fillet), s / arm
    correction = (1.2 + 0.13 * ell) * q ** (1 / (1.21 + 2.3 / ell))
    return form, correction, {"chord": s, "fillet": fillet, "arm": arm, "z_virtual": zn}


@op(
    "gear_strength",
    (
        *_PAIR,
        "b",
        "T1",
        "P",
        "n1",
        "K_A",
        "K_V",
        "K_beta",
        "K_alpha",
        "rack_radius",
        "sigma_F_lim",
        "sigma_H_lim",
        "S_F_min",
        "S_H_min",
        "E",
        "nu",
    ),
)
def _strength(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    g = _Pair(p)
    b = need(p, "b", "length")
    if (p.get("T1") is None) == (p.get("P") is None):
        raise _bad("Give T1, or P with n1.")
    torque = (
        need(p, "T1", "torque")
        if p.get("T1") is not None
        else need(p, "P", "power") / need(p, "n1", "angular_velocity")
    )
    if not 1 <= g.eps < 2:
        raise _bad(f"The contact ratio is {g.eps:.3g}: this method holds from 1 to 2.")
    ka, kv = number(p, "K_A", None, 1.25), number(p, "K_V", None, 1.15)
    kb, kal = number(p, "K_beta", None, 1.3), number(p, "K_alpha", None, 1.0)
    if min(ka, kv, kb, kal) < 1:
        raise _bad("K_A, K_V, K_beta and K_alpha are 1 or more.")
    k = ka * kv * kb * kal
    ft = 2 * torque / g.d[0]
    over = b * math.sin(g.beta) / (math.pi * g.m)
    rack = (g.root, number(p, "rack_radius", None, 0.38))
    cos = math.cos(g.beta)
    slant = 1 - min(over, 1.0) * min(math.degrees(g.beta), 30.0) / 120
    out: dict[str, Any] = {
        "T1": torque,
        "tangential_force": ft,
        "contact_ratio": g.eps,
        "overlap_ratio": over,
        "K_total": k,
    }
    for i in (0, 1):
        yf, ys, _ = root_factors(g.z[i], g.x[i], g.an, g.beta, g.da[i], g.m, g.eps, rack)
        n = str(i + 1)
        out |= {"Y_F" + n: yf, "Y_S" + n: ys, "sigma_F" + n: ft / (b * g.m) * yf * ys * slant * k}
    u = g.z[1] / g.z[0]
    base = math.asin(math.sin(g.beta) * math.cos(g.an))
    zh = math.sqrt(2 * math.cos(base) * math.cos(g.aw) / (math.cos(g.at) ** 2 * math.sin(g.aw)))
    e, nu = number(p, "E", "pressure", 206e9), number(p, "nu", None, 0.3)
    ze = math.sqrt(e / (2 * math.pi * (1 - nu * nu)))
    zeps = (
        math.sqrt(1 / g.eps)
        if over >= 1
        else math.sqrt((4 - g.eps) / 3 * (1 - over) + over / g.eps)
    )
    # single contact on the pinion (Z_B) and on the wheel (Z_D)
    legs = [math.sqrt((da / db) ** 2 - 1) for da, db in zip(g.da, g.db, strict=True)]
    turn = [2 * math.pi / z for z in g.z]
    tan = math.tan(g.aw)
    single = [
        tan / math.sqrt(max((legs[0] - turn[0]) * (legs[1] - (g.eps - 1) * turn[1]), 1e-9)),
        tan / math.sqrt(max((legs[1] - turn[1]) * (legs[0] - (g.eps - 1) * turn[0]), 1e-9)),
    ]
    factor = [1.0 if over >= 1 else max(1.0, v - over * (v - 1)) for v in single]
    flank = (
        zh * ze * zeps / math.sqrt(cos) * math.sqrt(ft / (g.d[0] * b) * (u + 1) / u) * math.sqrt(k)
    )
    out |= {"sigma_H1": flank * factor[0], "sigma_H2": flank * factor[1], "Z_H": zh, "Z_eps": zeps}
    good = []
    for key, name, safe, default, gain in (
        ("sigma_F_lim", "sigma_F", "S_F_min", 1.4, 2.0),
        ("sigma_H_lim", "sigma_H", "S_H_min", 1.0, 1.0),
    ):
        if p.get(key) is None:
            continue
        raw = p[key]
        pair = (
            raw
            if isinstance(raw, list) and len(raw) == 2 and not isinstance(raw[1], str)
            else [raw, raw]
        )
        least = number(p, safe, None, default)
        for i in (0, 1):
            limit = need({key: pair[i]}, key, "pressure")
            s = limit * gain / out[f"{name}{i + 1}"]
            out[f"S_{name[-1]}{i + 1}"] = s
            good.append(s >= least)
    if good:
        out["ok"] = all(good)
    ctx.units = {"T1": "N*m", "tangential_force": "N"} | {
        x: "Pa" for x in out if x.startswith("sigma_")
    }
    ctx.formula = (
        "ISO 6336 method B: sigma_F = Ft/(b m) Y_F Y_S Y_beta K, limit 2 sigma_F_lim/S_F; sigma_H = Z_B Z_H Z_E Z_eps Z_beta "
        "sqrt(Ft/(d1 b) (u + 1)/u K), limit sigma_H_lim/S_H; K = K_A K_V K_beta K_alpha"
    )
    ctx.formatted = sentence(
        [
            f"tooth root {fmt_sig(out['sigma_F1'] / 1e6, 4)} and {fmt_sig(out['sigma_F2'] / 1e6, 4)} MPa",
            f"flank {fmt_sig(max(out['sigma_H1'], out['sigma_H2']) / 1e6, 4)} MPa",
            *(["good" if out["ok"] else "NOT enough"] if good else []),
        ]
    )
    missing = [n for n in ("K_A", "K_V", "K_beta") if p.get(n) is None]
    if missing:
        ctx.warn(f"Assumed: K_A 1.25, K_V 1.15, K_beta 1.3 where missing ({', '.join(missing)}).")
    ctx.warn(
        "Long life, size, surface, oil and relative notch factors taken as 1. sigma_F_lim and sigma_H_lim are those "
        "of the material and heat "
        "treatment (ISO 6336-5); a load that reverses allows 0.7 of sigma_F_lim. A design estimate, not a certification."
    )
    return out


# ------------------------------------------------------------------ cams

_LAWS: dict[str, tuple[float, ...]] = {
    "poly_345": (0, 0, 0, 10, -15, 6),
    "poly_4567": (0, 0, 0, 0, 35, -84, 70, -20),
}


def _law(name: str, u: np.ndarray) -> tuple[np.ndarray, ...]:
    """Lift from 0 to 1 while u goes from 0 to 1, with three derivatives."""
    if name == "harmonic":
        a = math.pi * u
        return (
            (1 - np.cos(a)) / 2,
            math.pi / 2 * np.sin(a),
            math.pi**2 / 2 * np.cos(a),
            -(math.pi**3) / 2 * np.sin(a),
        )
    if name == "cycloidal":
        a, w = 2 * math.pi * u, 2 * math.pi
        return u - np.sin(a) / w, 1 - np.cos(a), w * np.sin(a), w * w * np.cos(a)
    if name == "valve":
        # flank: half a sine of acceleration in the first quarter; nose: a quarter of sine of deceleration up to the top
        q = 0.25
        a1 = math.pi / (q * (q + 4 * (1 - q) / math.pi))
        a2, v0, r = a1 * q / (1 - q), 2 * a1 * q / math.pi, math.pi / 2 / (1 - q)
        t, w = np.pi * np.minimum(u, q) / q, r * np.maximum(u - q, 0)
        first = u <= q
        return (
            np.where(
                first,
                a1 * q / math.pi * (u - q / math.pi * np.sin(t)),
                a1 * q * q / math.pi + v0 / r * np.sin(w),
            ),
            np.where(first, a1 * q / math.pi * (1 - np.cos(t)), v0 * np.cos(w)),
            np.where(first, a1 * np.sin(t), -a2 * np.sin(w)),
            np.where(first, a1 * math.pi / q * np.cos(t), -a2 * r * np.cos(w)),
        )
    poly = np.polynomial.Polynomial(_LAWS[name])
    return poly(u), poly.deriv(1)(u), poly.deriv(2)(u), poly.deriv(3)(u)


@op(
    "cam_profile",
    (
        "lift",
        "rise_deg",
        "dwell_deg",
        "return_deg",
        "law",
        "return_law",
        "n",
        "base_radius",
        "follower",
        "roller_radius",
        "offset",
        "mass",
        "stiffness",
        "preload",
        "force",
        "width",
        "E",
        "nu",
        "points",
    ),
)
def _cam(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    h, rise = need(p, "lift", "length"), need(p, "rise_deg", None)
    back, dwell = number(p, "return_deg", None, rise), _opt(p, "dwell_deg", None, 0.0)
    if rise + back + dwell > 360 + 1e-9 or min(rise, back) < 5:
        raise _bad(
            "rise_deg, dwell_deg and return_deg are degrees of the cam: at least 5 each, 360 in all."
        )
    names = ("cycloidal", "poly_345", "poly_4567", "harmonic", "valve")
    up = choice(p, "law", names, "cycloidal")
    down = choice(p, "return_law", names, up)
    w = need(p, "n", "angular_velocity")
    base = need(p, "base_radius", "length")
    flat = choice(p, "follower", ("roller", "flat"), "roller") == "flat"
    roll = 0.0 if flat else need(p, "roller_radius", "length")
    off = qty(p, "offset", "length", positive=False, default=0.0) or 0.0
    if flat and off:
        raise _bad("params.offset is for a roller follower.")
    n = 2000
    u = np.linspace(0, 1, n + 1)
    b1, b2 = math.radians(rise), math.radians(back)
    f0, f1, f2, f3 = _law(up, u)
    if "valve" in (up, down) and (up != down or dwell or rise != back):
        raise _bad("The law valve is for an engine: the same rise and return, without dwell.")
    g0, g1, g2, g3 = _law(down, 1 - u)  # the return is the law run backwards
    ang = np.concatenate([b1 * u, b1 + math.radians(dwell) + b2 * u])
    s = h * np.concatenate([f0, g0])
    v = h * np.concatenate([f1 / b1, -g1 / b2])  # per radian
    a = h * np.concatenate([f2 / b1**2, g2 / b2**2])
    j = h * np.concatenate([f3 / b1**3, -g3 / b2**3])
    out: dict[str, Any] = {
        "velocity_max": float(np.abs(v).max()) * w,
        "acceleration_max": float(a.max()) * w * w,
        "deceleration_max": -float(a.min()) * w * w,
        "jerk_max": float(np.abs(j).max()) * w**3,
    }
    prime = base + roll
    if flat:
        curve = base + s + a
        surface = curve
        out |= {
            "radius_min": float(curve.min()),
            "face_width_needed": float(v.max() - v.min()),
            "pressure_angle_deg": 0.0,
        }
        tilt = np.zeros_like(s)
        if curve.min() <= 0:
            ctx.warn(
                "The cam would need a hollow or a cusp: a larger base_radius, or a longer rise."
            )
    else:
        if abs(off) >= prime:
            raise _bad("params.offset is smaller than base_radius plus roller_radius.")
        x = math.sqrt(prime**2 - off**2) + s
        # centre of the roller seen from the cam: (x + i e) exp(i t), then the curvature of that path
        tilt = np.arctan2(v - off, x)
        speed = (v - off) ** 2 + x * x
        bend = x * x - x * a + (v - off) * (2 * v - off)
        flatish = np.abs(bend) < 1e-15
        curve = np.where(flatish, np.inf, speed**1.5 / np.where(flatish, 1.0, bend))
        surface = curve - roll
        convex = curve[curve > 0]
        least = float(convex.min()) if convex.size else math.inf
        out |= {
            "radius_min": least - roll,
            "pressure_angle_deg": float(np.degrees(np.abs(tilt).max())),
        }
        if least <= roll:
            ctx.warn(
                "Undercut: the roller is larger than the smallest radius of the path. A smaller roller or a "
                "larger base_radius."
            )
        if out["pressure_angle_deg"] > 30:
            ctx.warn(
                "Pressure angle above 30 degrees: the follower jams in its guide. A larger base_radius or a longer rise."
            )
    if p.get("mass") is not None:
        mass, rate, pre = (
            need(p, "mass", "mass"),
            _opt(p, "stiffness", "stiffness", 0.0),
            _opt(p, "preload", "force", 0.0),
        )
        extra = _opt(p, "force", "force", 0.0)
        inertia = mass * a * w * w
        along = inertia + rate * s + pre + extra
        contact = along / np.cos(tilt)
        out |= {
            "contact_force_max": float(contact.max()),
            "contact_force_min": float(contact.min()),
            "spring_force_needed": float(max(0.0, (-inertia).max())),
            "torque_max": float(np.abs(along * v).max()),
            "stays_in_contact": bool(along.min() > 0),
        }
        if along.min() <= 0:
            ctx.warn("The follower leaves the cam: more preload or a stiffer spring.")
        if p.get("width") is not None:
            e, nu = number(p, "E", "pressure", 206e9), number(p, "nu", None, 0.3)
            star = e / (2 * (1 - nu * nu))
            inverse = np.where(
                np.isfinite(surface), 1 / np.where(surface == 0, 1e-12, surface), 0.0
            ) + (0.0 if flat else 1 / roll)
            q = np.maximum(contact, 0) / need(p, "width", "length")
            out["contact_pressure_max"] = float(
                np.sqrt(q * star * np.maximum(inverse, 0) / math.pi).max()
            )
    points = qty(p, "points", None, default=0.0, positive=False) or 0.0
    if points:
        count = int(points)
        if not 2 <= count <= 361:
            raise _bad("params.points: from 2 to 361 rows [deg, lift].")
        end = math.radians(rise + dwell + back)
        at = np.linspace(0, end, count)
        out["table"] = [[math.degrees(t), float(np.interp(t, ang, s))] for t in at]
    _units(
        ctx, out, ms="velocity_max", m="radius_min face_width_needed", deg="pressure_angle_deg",
        N="contact_force_max contact_force_min spring_force_needed", Nm="torque_max", Pa="contact_pressure_max",
    )  # fmt: skip
    ctx.units = (ctx.units or {}) | {
        k: u
        for k, u in {
            "acceleration_max": "m/s2",
            "deceleration_max": "m/s2",
            "jerk_max": "m/s3",
            "table": "deg, m",
        }.items()
        if k in out
    }
    ctx.formula = (
        "s(u) of the law; v = s' w, a = s'' w^2; flat follower radius = Rb + s + s''; roller: radius of the path of "
        "its centre less the "
        "roller, pressure angle atan((s' - e)/(sqrt(Rp^2 - e^2) + s)); contact N = (m a + k s + F0)/cos; line contact of Hertz"
    )
    ctx.formatted = sentence(
        [
            f"largest acceleration {fmt_sig(max(out['acceleration_max'], out['deceleration_max']), 4)} m/s2, speed "
            f"{fmt_sig(out['velocity_max'], 4)} m/s",
            f"smallest radius of the cam {fmt_sig(out['radius_min'] * 1e3, 4)} mm, pressure angle "
            f"{fmt_sig(out['pressure_angle_deg'], 3)} deg",
        ]
    )
    ctx.warn(
        "Rigid follower. Harmonic motion between two stops has steps of acceleration: only for slow cams."
    )
    return out


# ------------------------------------------------------------------ bearings in pairs


@op(
    "bearing_pair",
    (
        "Fr_A",
        "Fr_B",
        "Fa",
        "Y_A",
        "Y_B",
        "e_A",
        "e_B",
        "X",
        "C_A",
        "C_B",
        "type",
        "n",
        "life_required",
    ),
)
def _pair(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    fr = (need(p, "Fr_A", "force", positive=False), need(p, "Fr_B", "force", positive=False))
    if min(fr) < 0:
        raise _bad("Fr_A and Fr_B are sizes of the radial loads: 0 or more.")
    fa = qty(p, "Fa", "force", positive=False, default=0.0) or 0.0
    y = (need(p, "Y_A", None), number(p, "Y_B", None, need(p, "Y_A", None)))
    x = number(p, "X", None, 0.4)
    e = tuple(number(p, k, None, (1 - x) / v) for k, v in zip(("e_A", "e_B"), y, strict=True))
    ball = choice(p, "type", ("roller", "ball"), "roller") == "ball"
    own = (e[0] * fr[0], e[1] * fr[1]) if ball else (fr[0] / (2 * y[0]), fr[1] / (2 * y[1]))
    # Fa pushes the shaft towards bearing A; each bearing pushes the shaft towards the other
    axial = (own[1] + fa, own[1]) if own[1] + fa >= own[0] else (own[0], own[0] - fa)
    expo = 3.0 if ball else 10 / 3
    out: dict[str, Any] = {
        "thrust_own_A": own[0],
        "thrust_own_B": own[1],
        "axial_A": axial[0],
        "axial_B": axial[1],
    }
    lives = []
    for i, name in enumerate("AB"):
        load = max(fr[i], x * fr[i] + y[i] * axial[i]) if axial[i] > e[i] * fr[i] else fr[i]
        if load <= 0:
            raise _bad(f"Bearing {name} has no load.")
        out["P_" + name] = load
        if p.get("C_" + name) is not None:
            turns = (need(p, "C_" + name, "force") / load) ** expo * 1e6
            out["life_revolutions_" + name] = turns
            if p.get("n") is not None:
                hours = turns / (need(p, "n", "angular_velocity") / (2 * math.pi)) / 3600
                out["life_hours_" + name] = hours
                lives.append(hours)
    if len(lives) == 2:
        out["life_hours_both"] = (lives[0] ** -1.5 + lives[1] ** -1.5) ** (-1 / 1.5)
        if p.get("life_required") is not None:
            out["ok"] = min(lives) * 3600 >= need(p, "life_required", "time")
    elif p.get("life_required") is not None:
        raise _bad("params.life_required needs C_A, C_B and n.")
    ctx.units = {
        k: "h" if k.startswith("life_hours") else "rev" if k.startswith("life_rev") else "N"
        for k in out
        if k != "ok"
    }
    ctx.formula = (
        "own thrust Fr/(2 Y) (tapered) or e Fr (angular ball), e = (1 - X)/Y; axial load of each bearing "
        "from the balance of the shaft; P = X Fr + Y Fa if Fa/Fr > e, else Fr"
    )
    ctx.formatted = (
        f"Axial loads {fmt_sig(axial[0], 4)} N on A and {fmt_sig(axial[1], 4)} N on B; equivalent loads "
        f"{fmt_sig(out['P_A'], 4)} and "
        f"{fmt_sig(out['P_B'], 4)} N."
    )
    ctx.warn(
        "Fa is positive towards bearing A, the one that carries it. No preload and no play. Y and e are in the "
        "bearing table."
    )
    return out


@op(
    "oil_film",
    (
        "kind",
        "F",
        "length",
        "R_x",
        "R_y",
        "speed",
        "viscosity",
        "pressure_viscosity",
        "E1",
        "E2",
        "nu1",
        "nu2",
        "roughness_1",
        "roughness_2",
    ),
)
def _film(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f, rx = need(p, "F", "force"), need(p, "R_x", "length")
    e1, nu1 = number(p, "E1", "pressure", 206e9), number(p, "nu1", None, 0.3)
    e2, nu2 = number(p, "E2", "pressure", e1), number(p, "nu2", None, nu1)
    star = 2 / ((1 - nu1**2) / e1 + (1 - nu2**2) / e2)
    eta, xi = (
        need(p, "viscosity", "dynamic_viscosity"),
        number(p, "pressure_viscosity", None, 2.2e-8),
    )
    u = eta * need(p, "speed", "velocity") / (star * rx)
    g = xi * star
    line = choice(p, "kind", ("line", "point"), "line") == "line"
    if line:
        w = f / need(p, "length", "length") / (star * rx)
        least = 1.714 * w**-0.128 * u**0.694 * g**0.568 * rx
        middle = 2.922 * w**-0.166 * u**0.692 * g**0.470 * rx
        peak = math.sqrt(f / need(p, "length", "length") * star / (2 * math.pi * rx))
    else:
        ry = number(p, "R_y", "length", rx)
        w = f / (star * rx * rx)
        k = 1.0339 * (ry / rx) ** 0.636
        least = 3.63 * u**0.68 * g**0.49 * w**-0.073 * (1 - math.exp(-0.68 * k)) * rx
        middle = 2.69 * u**0.67 * g**0.53 * w**-0.067 * (1 - 0.61 * math.exp(-0.73 * k)) * rx
        r = 1 / (1 / rx + 1 / ry)
        ell = 1.0003 + 0.5968 * rx / ry
        peak = 1.5 * f / (math.pi * (6 * ell * f * r / (math.pi * star)) ** (2 / 3) * k ** (1 / 3))
    out: dict[str, Any] = {"film_min": least, "film_centre": middle, "contact_pressure": peak}
    text = f"Oil film of at least {fmt_sig(least * 1e6, 3)} um"
    if p.get("roughness_1") is not None:
        rough = math.hypot(
            need(p, "roughness_1", "length"),
            number(p, "roughness_2", "length", need(p, "roughness_1", "length")),
        )
        ratio = least / rough
        out |= {
            "film_ratio": ratio,
            "regime": "full film" if ratio >= 3 else "mixed" if ratio >= 1 else "boundary",
        }
        text += f", {fmt_sig(ratio, 3)} times the roughness: {out['regime']}"
        if ratio < 1:
            ctx.warn(
                "The surfaces touch: thicker oil, smoother surfaces or additives against wear."
            )
    _units(ctx, out, m="film_min film_centre", Pa="contact_pressure")
    ctx.formula = (
        "line: H = 1.714 W^-0.128 U^0.694 G^0.568 (Pan and Hamrock); point: H = 3.63 U^0.68 G^0.49 W^-0.073 (1 - exp(-0.68 k)) "
        "(Hamrock and Dowson); ratio to sqrt(Rq1^2 + Rq2^2)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "speed is the mean of the two surface speeds, R_x the equivalent radius along it: 1/R = 1/R1 + 1/R2. "
        "Viscosity at the contact temperature."
    )
    return out
