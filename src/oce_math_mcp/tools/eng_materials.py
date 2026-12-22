"""eng_calc: materials, level 28 (D137): composites, fracture, crack growth, creep, strain life, rainflow, diffusion.

Inputs SI or [value, "unit"]; stress intensities in Pa m^0.5 (plain numbers); temperatures in K (plain
numbers). Sources: rule of mixtures and J. C. Halpin, J. L. Kardos (1976) for the ply (xi = 2 for E2,
1 for G12); classical laminate theory (R. M. Jones, Mechanics of Composite Materials, 2nd ed., ch. 2
and 4: Q, Q-bar, ABD); Tsai-Hill and Tsai-Wu (F12 = -0.5 sqrt(F11 F22)); linear elastic fracture
mechanics (K = Y sigma sqrt(pi a); H. Tada, P. C. Paris, G. R. Irwin, The Stress Analysis of Cracks
Handbook: centre crack Feddersen sqrt(sec(pi a / W)), single edge crack
1.12 - 0.231 r + 10.55 r^2 - 21.72 r^3 + 30.39 r^4 for r = a / W <= 0.6, edge crack in a half plane
1.1215, embedded penny 2 / pi); Irwin plastic zone (1 / 2 pi)(K / sigma_y)^2 (plane stress),
(1 / 6 pi) (plane strain); ASTM E399 size 2.5 (K_Ic / sigma_y)^2; Paris law da/dN = C dK^m with dK in
MPa m^0.5 and da in m; Larson-Miller P = T (C + log10 t_r) with t_r in h; Norton
eps_dot = A sigma^n exp(-Q / R T) with sigma in MPa; Monkman-Grant t_r eps_dot^m = C_MG;
Basquin-Coffin-Manson eps_a = sigma_f' / E (2N)^b + eps_f' (2N)^c with the Morrow and
Smith-Watson-Topper mean-stress corrections and the Neuber rule on the Ramberg-Osgood cyclic curve;
ASTM E1049-85 section 5.4.4 rainflow counting; Fick's second law in a semi-infinite solid
C = C_s - (C_s - C_0) erf(x / (2 sqrt(D t))), D = D_0 exp(-Q / R T).
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import erf, erfinv

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import choice, fmt_sig, need, only, op, qty, temperature, within

R_GAS = 8.314462618  # J/(mol K), CODATA 2018


def _root(fn: Any, a: float, b: float) -> float:
    return float(brentq(fn, a, b, xtol=1e-300, rtol=4 * np.finfo(float).eps, maxiter=500))  # pyright: ignore[reportArgumentType]


def _bad(msg: str, example: str | None = None) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _opt(
    p: dict[str, Any], key: str, kind: str | None, default: float | None, *, positive: bool = True
) -> Any:
    v = qty(p, key, kind, positive=positive, need=False)
    return default if v is None else v


def _nums(
    p: dict[str, Any], key: str, n: int | None = None, example: str | None = None
) -> list[float]:
    v = p.get(key)
    ok_ = (
        isinstance(v, list)
        and v
        and all(isinstance(x, int | float) and not isinstance(x, bool) for x in v)
    )
    if not ok_ or (n is not None and len(v) != n) or not all(math.isfinite(x) for x in v):  # type: ignore[union-attr]
        raise _bad(f"params.{key}: a list of {n or 'some'} numbers.", example)
    return [float(x) for x in v]  # type: ignore[union-attr]


# ------------------------------------------------------------------ ply failure


def _strengths(p: dict[str, Any]) -> tuple[float, float, float, float, float] | None:
    keys = ("strength_xt", "strength_xc", "strength_yt", "strength_yc", "strength_s")
    if all(p.get(k) is None for k in keys):
        return None
    xt, xc, yt, yc, s = (need(p, k, "pressure") for k in keys)
    return xt, xc, yt, yc, s


def _failure(
    s1: float, s2: float, t12: float, st: tuple[float, float, float, float, float]
) -> dict[str, float]:
    xt, xc, yt, yc, s = st
    x = xt if s1 >= 0 else xc
    y = yt if s2 >= 0 else yc
    max_stress = max(abs(s1) / x, abs(s2) / y, abs(t12) / s)
    th = (s1 / x) ** 2 - s1 * s2 / x**2 + (s2 / y) ** 2 + (t12 / s) ** 2
    f1, f2 = 1 / xt - 1 / xc, 1 / yt - 1 / yc
    f11, f22, f66 = 1 / (xt * xc), 1 / (yt * yc), 1 / s**2
    f12 = -0.5 * math.sqrt(f11 * f22)
    qa = f11 * s1 * s1 + f22 * s2 * s2 + f66 * t12 * t12 + 2 * f12 * s1 * s2
    lb = f1 * s1 + f2 * s2
    tw = qa + lb
    if qa > 0:  # quadratic part > 0: R solves qa R^2 + lb R = 1
        rtw = (-lb + math.sqrt(lb * lb + 4 * qa)) / (2 * qa)
    elif lb > 0:
        rtw = 1 / lb
    else:
        rtw = math.inf
    return {
        "max_stress_index": max_stress,
        "tsai_hill": th,
        "tsai_hill_ratio": 1 / math.sqrt(th) if th > 0 else math.inf,
        "tsai_wu": tw,
        "tsai_wu_ratio": rtw,
    }


_STRENGTH_KEYS = ("strength_xt", "strength_xc", "strength_yt", "strength_yc", "strength_s")

# ------------------------------------------------------------------ composite_ply


def _kelvin(p: dict[str, Any], key: str) -> float:
    t = temperature(p, key)
    assert t is not None
    return t


@op("composite_ply", ("fibre_modulus", "matrix_modulus", "fibre_poisson", "matrix_poisson", "fibre_shear",
                      "matrix_shear", "fibre_fraction", "weight_fraction", "fibre_density", "matrix_density",
                      "sigma_1", "sigma_2", "tau_12", *_STRENGTH_KEYS))  # fmt: skip
def _ply(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    ef, em = need(p, "fibre_modulus", "pressure"), need(p, "matrix_modulus", "pressure")
    nuf, num = within(p, "fibre_poisson", 0, 0.5, 0.2), within(p, "matrix_poisson", 0, 0.5, 0.35)
    gf = _opt(p, "fibre_shear", "pressure", ef / (2 * (1 + nuf)))
    gm = _opt(p, "matrix_shear", "pressure", em / (2 * (1 + num)))
    rf, rm = _opt(p, "fibre_density", "density", None), _opt(p, "matrix_density", "density", None)
    if p.get("weight_fraction") is not None:
        wf = need(p, "weight_fraction", None)
        if rf is None or rm is None:
            raise _bad("A weight_fraction needs fibre_density and matrix_density.")
        vf = (wf / rf) / (wf / rf + (1 - wf) / rm)
    else:
        vf = need(p, "fibre_fraction", None)
    if not 0 < vf < 1:
        raise _bad("The fibre volume fraction must be between 0 and 1.")
    vm = 1 - vf

    def ht(pf: float, pm: float, xi: float) -> float:
        eta = (pf / pm - 1) / (pf / pm + xi)
        return pm * (1 + xi * eta * vf) / (1 - eta * vf)

    out: dict[str, Any] = {
        "fibre_fraction": vf,
        "e1": ef * vf + em * vm,
        "nu12": nuf * vf + num * vm,
        "e2_inverse_rule": 1 / (vf / ef + vm / em),
        "e2_halpin_tsai": ht(ef, em, 2.0),
        "g12_inverse_rule": 1 / (vf / gf + vm / gm),
        "g12_halpin_tsai": ht(gf, gm, 1.0),
    }
    if rf is not None and rm is not None:
        out["density"] = rf * vf + rm * vm
    st = _strengths(p)
    if p.get("sigma_1") is not None or p.get("sigma_2") is not None or p.get("tau_12") is not None:
        if st is None:
            raise _bad(
                "Ply stresses need the five strengths strength_xt, strength_xc, strength_yt, strength_yc, strength_s."
            )
        s1, s2, t = (
            _opt(p, k, "pressure", 0.0, positive=False) for k in ("sigma_1", "sigma_2", "tau_12")
        )
        out |= _failure(s1, s2, t, st)
    ctx.formula = (
        "E1 = Ef Vf + Em Vm; nu12 = nuf Vf + num Vm; E2 = 1 / (Vf / Ef + Vm / Em) or Halpin-Tsai "
        "P = Pm (1 + xi eta Vf) / (1 - eta Vf), eta = (Pf/Pm - 1) / (Pf/Pm + xi), xi = 2 (E2), 1 (G12); "
        "Tsai-Hill (s1/X)^2 - s1 s2 / X^2 + (s2/Y)^2 + (t/S)^2; Tsai-Wu F1 s1 + F2 s2 + F11 s1^2 + F22 s2^2 + F66 t^2 "
        "+ 2 F12 s1 s2, F12 = -0.5 sqrt(F11 F22); ratio = load factor to failure"
    )
    ctx.formatted = f"E1 = {fmt_sig(out['e1'] / 1e9, 5)} GPa, E2 = {fmt_sig(out['e2_halpin_tsai'] / 1e9, 5)} GPa (Halpin-Tsai)."
    return out


# ------------------------------------------------------------------ laminate_clt


def _qbar(e1: float, e2: float, g12: float, nu12: float, th: float) -> np.ndarray:
    nu21 = nu12 * e2 / e1
    d = 1 - nu12 * nu21
    q11, q22, q12, q66 = e1 / d, e2 / d, nu12 * e2 / d, g12
    c, s = math.cos(th), math.sin(th)
    c2, s2, cs = c * c, s * s, c * s
    return np.array([
        [q11 * c2 * c2 + 2 * (q12 + 2 * q66) * s2 * c2 + q22 * s2 * s2,
         (q11 + q22 - 4 * q66) * s2 * c2 + q12 * (s2 * s2 + c2 * c2),
         (q11 - q12 - 2 * q66) * cs * c2 + (q12 - q22 + 2 * q66) * cs * s2],
        [0.0, q11 * s2 * s2 + 2 * (q12 + 2 * q66) * s2 * c2 + q22 * c2 * c2,
         (q11 - q12 - 2 * q66) * cs * s2 + (q12 - q22 + 2 * q66) * cs * c2],
        [0.0, 0.0, (q11 + q22 - 2 * q12 - 2 * q66) * s2 * c2 + q66 * (s2 * s2 + c2 * c2)],
    ])  # fmt: skip


@op("laminate_clt", ("e1", "e2", "g12", "nu12", "plies", "forces", "moments", *_STRENGTH_KEYS))
def _clt(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    e1, e2, g12 = need(p, "e1", "pressure"), need(p, "e2", "pressure"), need(p, "g12", "pressure")
    nu12 = need(p, "nu12", None)
    if nu12 * nu12 * e2 / e1 >= 1:
        raise _bad("nu12^2 E2 / E1 must be below 1.")
    rows = p.get("plies")
    ex = '{"plies": [[0, 0.000125], [90, 0.000125], [90, 0.000125], [0, 0.000125]]}'
    if not (isinstance(rows, list) and rows and len(rows) <= 200):
        raise _bad(
            "params.plies: rows [angle deg, thickness m] from bottom to top, at most 200.", ex
        )
    plies = []
    for r in rows:
        if not (
            isinstance(r, list)
            and len(r) == 2
            and all(isinstance(x, int | float) and not isinstance(x, bool) for x in r)
        ):
            raise _bad("params.plies: rows [angle deg, thickness m].", ex)
        if not (r[1] > 0 and math.isfinite(r[0])):
            raise _bad("params.plies: positive thicknesses.", ex)
        plies.append((float(r[0]), float(r[1])))
    h = sum(t for _, t in plies)
    z = [-h / 2]
    for _, t in plies:
        z.append(z[-1] + t)
    a, b, d = np.zeros((3, 3)), np.zeros((3, 3)), np.zeros((3, 3))
    qbs = []
    for k, (ang, _) in enumerate(plies):
        qb = _qbar(e1, e2, g12, nu12, math.radians(ang))
        qb = np.triu(qb) + np.triu(qb, 1).T
        qbs.append(qb)
        a += qb * (z[k + 1] - z[k])
        b += qb * (z[k + 1] ** 2 - z[k] ** 2) / 2
        d += qb * (z[k + 1] ** 3 - z[k] ** 3) / 3
    ai = np.linalg.inv(a)
    scale = max(abs(a).max() * h, 1e-300)
    sym = bool(abs(b).max() <= 1e-9 * scale)
    out: dict[str, Any] = {
        "thickness": h,
        "a": a.tolist(),
        "b": b.tolist(),
        "d": d.tolist(),
        "symmetric": sym,
        "ex": 1 / (h * ai[0, 0]),
        "ey": 1 / (h * ai[1, 1]),
        "gxy": 1 / (h * ai[2, 2]),
        "nuxy": -ai[0, 1] / ai[0, 0],
    }
    if not sym:
        ctx.warn(
            "B is not zero (unsymmetric laminate): ex, ey, gxy, nuxy ignore the bending-extension coupling."
        )
    if p.get("forces") is not None or p.get("moments") is not None:
        nf = _nums(p, "forces", 3) if p.get("forces") is not None else [0.0] * 3
        mm = _nums(p, "moments", 3) if p.get("moments") is not None else [0.0] * 3
        abd = np.block([[a, b], [b, d]])
        sol = np.linalg.solve(abd, np.array(nf + mm))
        e0, kap = sol[:3], sol[3:]
        st = _strengths(p)
        plies_out = []
        worst = math.inf
        for k, (ang, _) in enumerate(plies):
            th = math.radians(ang)
            c, s = math.cos(th), math.sin(th)
            tm = np.array(
                [
                    [c * c, s * s, 2 * c * s],
                    [s * s, c * c, -2 * c * s],
                    [-c * s, c * s, c * c - s * s],
                ]
            )
            row: dict[str, Any] = {"ply": k, "angle": ang}
            for side, zz in (("bottom", z[k]), ("top", z[k + 1])):
                sxy = qbs[k] @ (e0 + zz * kap)
                s12 = tm @ sxy
                row[f"stress_12_{side}"] = s12.tolist()
                if st is not None:
                    f = _failure(float(s12[0]), float(s12[1]), float(s12[2]), st)
                    row[f"tsai_wu_ratio_{side}"] = f["tsai_wu_ratio"]
                    worst = min(worst, f["tsai_wu_ratio"])
            plies_out.append(row)
        out |= {"midplane_strain": e0.tolist(), "curvature": kap.tolist(), "plies": plies_out}
        if st is not None:
            out["first_ply_failure_factor"] = worst
    ctx.formula = (
        "CLT: Q-bar of each ply at its angle; A = sum Qb (z_k - z_k-1), B = 1/2 sum Qb (z_k^2 - z_k-1^2), "
        "D = 1/3 sum Qb (z_k^3 - z_k-1^3), z from -h/2; [N; M] = [A B; B D] [eps0; kappa]; Ex = 1 / (h a11) with a = A^-1; "
        "ply stresses rotated to the material axes; first-ply failure = smallest Tsai-Wu load factor"
    )
    ctx.formatted = (
        f"Ex = {fmt_sig(out['ex'] / 1e9, 5)} GPa, Ey = {fmt_sig(out['ey'] / 1e9, 5)} GPa."
    )
    return out


# ------------------------------------------------------------------ fracture_mechanics

_GEOM = ("infinite", "center_finite", "edge_finite", "edge_semi_infinite", "penny")


def _y_of(geom: str, a: float, w: float | None, y_given: float | None) -> float:
    if y_given is not None:
        return y_given
    if geom == "infinite":
        return 1.0
    if geom == "edge_semi_infinite":
        return 1.1215
    if geom == "penny":
        return 2 / math.pi
    assert w is not None
    r = a / w
    if geom == "center_finite":
        if r >= 0.5:
            raise _bad("center_finite: the half crack length must be below half the width.")
        return math.sqrt(1 / math.cos(math.pi * r))
    if r > 0.6:
        raise _bad("edge_finite: the formula holds for a / W up to 0.6.")
    return 1.12 - 0.231 * r + 10.55 * r**2 - 21.72 * r**3 + 30.39 * r**4


def _geometry(p: dict[str, Any]) -> tuple[str, float | None, float | None]:
    geom = choice(p, "geometry", _GEOM, "infinite")
    w = need(p, "width", "length") if geom in ("center_finite", "edge_finite") else None
    yg = _opt(p, "geometry_factor", None, None)
    return geom, w, yg


def _a_max(geom: str, w: float | None) -> float | None:
    if geom == "center_finite" and w is not None:
        return 0.5 * w * (1 - 1e-12)
    if geom == "edge_finite" and w is not None:
        return 0.6 * w
    return None


@op("fracture_mechanics", ("stress", "crack_length", "geometry", "width", "geometry_factor", "fracture_toughness",
                           "yield_strength", "youngs_modulus", "poisson", "condition"))  # fmt: skip
def _fracture(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    sig, a = need(p, "stress", "pressure"), need(p, "crack_length", "length")
    geom, w, yg = _geometry(p)
    y = _y_of(geom, a, w, yg)
    k = y * sig * math.sqrt(math.pi * a)
    out: dict[str, Any] = {"y": y, "k": k, "k_mpa_sqrt_m": k / 1e6}
    cond = choice(p, "condition", ("plane_strain", "plane_stress"), "plane_strain")
    if p.get("fracture_toughness") is not None:
        kic = need(p, "fracture_toughness", None)
        out |= {"safety_factor": kic / k, "critical_stress": kic / (y * math.sqrt(math.pi * a))}
        if yg is not None or geom in ("infinite", "edge_semi_infinite", "penny"):
            out["critical_crack"] = (kic / (y * sig)) ** 2 / math.pi
        else:
            amax = _a_max(geom, w)
            assert amax is not None

            def g(x: float) -> float:
                return _y_of(geom, x, w, None) * sig * math.sqrt(math.pi * x) - kic

            if g(amax) < 0:
                out["critical_crack"] = None
                ctx.warn("The crack does not reach K_Ic inside the range of the geometry formula.")
            else:
                out["critical_crack"] = _root(g, 1e-15 * amax, amax)
        if p.get("yield_strength") is not None:
            out["astm_e399_min_size"] = 2.5 * (kic / need(p, "yield_strength", "pressure")) ** 2
    if p.get("yield_strength") is not None:
        sy = need(p, "yield_strength", "pressure")
        out["plastic_zone"] = (k / sy) ** 2 / (
            2 * math.pi if cond == "plane_stress" else 6 * math.pi
        )
    if p.get("youngs_modulus") is not None:
        e = need(p, "youngs_modulus", "pressure")
        nu = within(p, "poisson", 0, 0.5, 0.3)
        ep = e if cond == "plane_stress" else e / (1 - nu * nu)
        out["energy_release_rate"] = k * k / ep
    ctx.formula = (
        "K = Y sigma sqrt(pi a); centre crack Y = sqrt(sec(pi a / W)) (a half length, W width), single edge crack "
        "Y = 1.12 - 0.231 r + 10.55 r^2 - 21.72 r^3 + 30.39 r^4 (r = a / W <= 0.6), half-plane edge 1.1215, penny 2 / pi; "
        "plastic zone (K / sigma_y)^2 / (2 pi) plane stress, / (6 pi) plane strain; G = K^2 / E', E' = E / (1 - nu^2) "
        "plane strain; ASTM E399 B, a >= 2.5 (K_Ic / sigma_y)^2"
    )
    ctx.formatted = f"K = {fmt_sig(k / 1e6, 5)} MPa m^0.5."
    return out


# ------------------------------------------------------------------ crack_growth


@op("crack_growth", ("paris_c", "paris_m", "stress_range", "max_stress", "initial_crack", "final_crack", "geometry",
                     "width", "geometry_factor", "fracture_toughness", "threshold"))  # fmt: skip
def _paris(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    c, m = need(p, "paris_c", None), need(p, "paris_m", None)
    ds = need(p, "stress_range", "pressure")
    a0 = need(p, "initial_crack", "length")
    geom, w, yg = _geometry(p)
    out: dict[str, Any] = {}

    def dk(a: float) -> float:  # MPa m^0.5
        return _y_of(geom, a, w, yg) * ds * math.sqrt(math.pi * a) / 1e6

    if p.get("final_crack") is not None:
        af = need(p, "final_crack", "length")
    else:
        kic = need(p, "fracture_toughness", None)
        smax = _opt(p, "max_stress", "pressure", ds)
        amax = _a_max(geom, w) if yg is None else None
        y0 = _y_of(geom, a0, w, yg)
        if amax is None:
            af = (kic / (y0 * smax)) ** 2 / math.pi
        else:

            def g(x: float) -> float:
                return _y_of(geom, x, w, None) * smax * math.sqrt(math.pi * x) - kic

            af = _root(g, a0, amax) if g(amax) > 0 and g(a0) < 0 else amax
            if g(amax) <= 0:
                ctx.warn(
                    "K_max stays below K_Ic up to the limit of the geometry formula: growth stopped there."
                )
        out["final_crack"] = af
    if af <= a0:
        raise _bad(
            "The final crack must be longer than the initial crack (or K_max at a0 already reaches K_Ic)."
        )
    if p.get("threshold") is not None and dk(a0) < need(p, "threshold", None):
        ctx.warn("dK at the initial crack is below the threshold: no growth is expected.")
    if yg is not None or geom in ("infinite", "edge_semi_infinite", "penny"):
        y = _y_of(geom, a0, w, yg)
        kk = c * (y * ds / 1e6 * math.sqrt(math.pi)) ** m
        if abs(m - 2) < 1e-12:
            n = math.log(af / a0) / kk
        else:
            e = 1 - m / 2
            n = (af**e - a0**e) / (kk * e)
    else:
        n, _ = quad(lambda a: 1 / (c * dk(a) ** m), a0, af, limit=200, epsrel=1e-11)
    out |= {"cycles": n, "dk_initial": dk(a0), "dk_final": dk(af), "rate_initial": c * dk(a0) ** m,
            "rate_final": c * dk(af) ** m}  # fmt: skip
    ctx.formula = (
        "Paris da/dN = C dK^m (dK in MPa m^0.5, a in m); N = integral da / (C (Y ds sqrt(pi a))^m) from a0 to af, "
        "closed form for constant Y, numeric (quad) otherwise; af from K_max = K_Ic when not given"
    )
    ctx.formatted = f"N = {fmt_sig(n, 6)} cycles."
    return out


# ------------------------------------------------------------------ creep


@op("creep", ("mode", "temperature", "rupture_time", "lmp", "lmp_constant", "temperature_2", "coefficient",
              "exponent", "activation_energy", "stress", "monkman_grant", "monkman_grant_m"))  # fmt: skip
def _creep(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mode = choice(p, "mode", ("larson_miller", "norton"))
    allowed = {
        "larson_miller": {"temperature", "rupture_time", "lmp", "lmp_constant", "temperature_2"},
        "norton": {
            "coefficient",
            "exponent",
            "activation_energy",
            "stress",
            "temperature",
            "monkman_grant",
            "monkman_grant_m",
        },
    }[mode]
    only(p, mode, allowed)
    if mode == "larson_miller":
        cc = _opt(p, "lmp_constant", None, 20.0)
        given = [k for k in ("temperature", "rupture_time", "lmp") if p.get(k) is not None]
        if len(given) != 2:
            raise _bad("Give two of temperature (K), rupture_time (h), lmp.")
        if "lmp" not in given:
            t, tr = _kelvin(p, "temperature"), need(p, "rupture_time", None)
            lmp = t * (cc + math.log10(tr))
        elif "temperature" in given:
            t, lmp = _kelvin(p, "temperature"), need(p, "lmp", None)
            tr = 10 ** (lmp / t - cc)
        else:
            tr, lmp = need(p, "rupture_time", None), need(p, "lmp", None)
            t = lmp / (cc + math.log10(tr))
        out: dict[str, Any] = {"temperature": t, "rupture_time": tr, "lmp": lmp}
        if p.get("temperature_2") is not None:
            out["rupture_time_2"] = 10 ** (lmp / _kelvin(p, "temperature_2") - cc)
        ctx.formula = "Larson-Miller P = T (C + log10 t_r), T in K, t_r in h, C = 20 by default; same P = same stress"
    else:
        a, n = need(p, "coefficient", None), need(p, "exponent", None)
        q = _opt(p, "activation_energy", None, 0.0, positive=False)
        s = need(p, "stress", "pressure") / 1e6
        t = _kelvin(p, "temperature")
        rate = a * s**n * math.exp(-q / (R_GAS * t))
        out = {"strain_rate": rate}
        if p.get("monkman_grant") is not None:
            mg = need(p, "monkman_grant", None)
            mm = _opt(p, "monkman_grant_m", None, 1.0)
            out["rupture_time"] = mg / rate**mm
        ctx.formula = "Norton eps_dot = A sigma^n exp(-Q / (R T)), sigma in MPa, 1/s; Monkman-Grant t_r = C_MG / eps_dot^m"
    ctx.formatted = "; ".join(f"{k} = {fmt_sig(v, 6)}" for k, v in out.items()) + "."
    return out


# ------------------------------------------------------------------ strain_life


@op("strain_life", ("youngs_modulus", "fatigue_strength_coefficient", "fatigue_strength_exponent",
                    "fatigue_ductility_coefficient", "fatigue_ductility_exponent", "strain_amplitude", "mean_stress",
                    "correction", "cyclic_k", "cyclic_n", "stress_concentration", "nominal_amplitude"))  # fmt: skip
def _strain_life(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    e = need(p, "youngs_modulus", "pressure")
    sf = need(p, "fatigue_strength_coefficient", "pressure")
    b = need(p, "fatigue_strength_exponent", None, positive=False)
    ef = need(p, "fatigue_ductility_coefficient", None)
    c = need(p, "fatigue_ductility_exponent", None, positive=False)
    if not (b < 0 and c < 0 and b > c):
        raise _bad("The exponents must satisfy c < b < 0.")
    corr = choice(p, "correction", ("none", "morrow", "swt"), "none")
    sm = _opt(p, "mean_stress", "pressure", 0.0, positive=False)
    kc, nc = _opt(p, "cyclic_k", "pressure", None), _opt(p, "cyclic_n", None, None)
    out: dict[str, Any] = {"transition_reversals": (ef * e / sf) ** (1 / (b - c))}

    def curve_eps(s: float) -> float:
        assert kc is not None and nc is not None
        return s / e + (s / kc) ** (1 / nc)

    if p.get("stress_concentration") is not None:
        if kc is None or nc is None:
            raise _bad("The Neuber rule needs cyclic_k and cyclic_n.")
        kt, sn = need(p, "stress_concentration", None), need(p, "nominal_amplitude", "pressure")
        target = (kt * sn) ** 2 / e
        sl = _root(lambda s: s * curve_eps(s) - target, 1e-12 * kt * sn, kt * sn)
        ea = curve_eps(sl)
        out |= {"local_stress_amplitude": sl, "local_strain_amplitude": ea}
    else:
        ea = need(p, "strain_amplitude", None)
    sa = None
    if kc is not None and nc is not None:
        sa = _root(lambda s: curve_eps(s) - ea, 1e-12, 1e3 * sf)
        out["stress_amplitude"] = sa
    if corr == "swt":
        smax = (sa if sa is not None else need(p, "stress_amplitude", "pressure")) + sm
        if smax <= 0:
            raise _bad("SWT needs a positive maximum stress.")
        lhs = smax * ea

        def f(lr: float) -> float:
            r = 10**lr
            return sf * sf / e * r ** (2 * b) + sf * ef * r ** (b + c) - lhs
    else:
        sfe = sf - sm if corr == "morrow" else sf
        if sfe <= 0:
            raise _bad("The mean stress reaches the fatigue strength coefficient.")
        lhs = ea

        def f(lr: float) -> float:
            r = 10**lr
            return sfe / e * r**b + ef * r**c - lhs

    lo, hi = 0.0, 12.0
    if f(lo) <= 0:
        lr = 0.0
        ctx.warn("The strain is above the curve at one reversal: the life is below one cycle.")
    elif f(hi) > 0:
        lr = hi
        ctx.warn("The strain is below the curve at 1e12 reversals: treat the life as unlimited.")
    else:
        lr = _root(f, lo, hi)
    out |= {"reversals": 10**lr, "cycles": 10**lr / 2, "strain_amplitude": ea}
    ctx.formula = (
        "eps_a = sigma_f' / E (2N)^b + eps_f' (2N)^c; Morrow sigma_f' - sigma_m; SWT sigma_max eps_a = sigma_f'^2 / E (2N)^2b "
        "+ sigma_f' eps_f' (2N)^(b+c); cyclic curve eps = sigma / E + (sigma / K')^(1/n'); Neuber sigma eps = (Kt S)^2 / E; "
        "transition 2N_t = (eps_f' E / sigma_f')^(1 / (b - c))"
    )
    ctx.formatted = f"N = {fmt_sig(10**lr / 2, 5)} cycles."
    return out


# ------------------------------------------------------------------ rainflow_count


def _reversals(x: list[float]) -> list[float]:
    out: list[float] = []
    for v in x:
        if out and v == out[-1]:
            continue
        if len(out) >= 2 and (out[-1] - out[-2]) * (v - out[-1]) > 0:
            out[-1] = v
        else:
            out.append(v)
    return out


@op("rainflow_count", ("series", "sn_exponent", "sn_reference", "endurance_range"))
def _rainflow(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x = _nums(p, "series", None, '{"series": [-2, 1, -3, 5, -1, 3, -4, 4, -2]}')
    if len(x) > 1_000_000:
        raise _bad("params.series: at most 1,000,000 points.")
    rev = _reversals(x)
    cycles: list[list[float]] = []  # [range, mean, count]
    st: list[float] = []
    for v in rev:
        st.append(v)
        while len(st) >= 3:
            xr, yr = abs(st[-1] - st[-2]), abs(st[-2] - st[-3])
            if xr < yr:
                break
            if len(st) == 3:
                cycles.append([yr, (st[0] + st[1]) / 2, 0.5])
                st.pop(0)
            else:
                cycles.append([yr, (st[-2] + st[-3]) / 2, 1.0])
                last = st.pop()
                st.pop()
                st.pop()
                st.append(last)
    for i in range(len(st) - 1):
        cycles.append([abs(st[i + 1] - st[i]), (st[i] + st[i + 1]) / 2, 0.5])
    hist: dict[float, float] = {}
    for r, _, n in cycles:
        hist[r] = hist.get(r, 0.0) + n
    out: dict[str, Any] = {
        "reversals": len(rev),
        "cycles": cycles[:10000],
        "histogram": sorted([[r, n] for r, n in hist.items()], reverse=True),
        "total_cycles": sum(n for _, _, n in cycles),
    }
    if len(cycles) > 10000:
        ctx.warn(f"{len(cycles)} cycles; the first 10000 are listed, the histogram has them all.")
    if p.get("sn_exponent") is not None:
        k = need(p, "sn_exponent", None)
        ref = _nums(p, "sn_reference", 2, '{"sn_reference": [100, 2000000]}')
        cut = _opt(p, "endurance_range", None, 0.0, positive=False)
        dmg = sum(n / (ref[1] * (ref[0] / r) ** k) for r, n in hist.items() if r > 0 and r > cut)
        out |= {"damage": dmg, "repeats_to_failure": 1 / dmg if dmg > 0 else None}
    ctx.formula = (
        "ASTM E1049-85 5.4.4: reduce to reversals; X = latest range, Y = previous; if X >= Y count Y (half a cycle when it "
        "holds the start, else one cycle and drop its two points); leftover ranges count as half cycles; Miner damage "
        "sum n / N(S), N(S) = N_ref (S_ref / S)^k"
    )
    ctx.formatted = f"{fmt_sig(out['total_cycles'], 6)} cycles from {len(rev)} reversals."
    return out


# ------------------------------------------------------------------ solid_diffusion


@op("solid_diffusion", ("diffusivity", "d0", "activation_energy", "temperature", "surface_concentration",
                        "initial_concentration", "time", "depth", "target_concentration"))  # fmt: skip
def _diffusion(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("diffusivity") is not None:
        d = need(p, "diffusivity", None)
    else:
        d = need(p, "d0", None) * math.exp(
            -need(p, "activation_energy", None) / (R_GAS * _kelvin(p, "temperature"))
        )
    out: dict[str, Any] = {"diffusivity": d}
    if p.get("surface_concentration") is None:
        ctx.formula = "D = D0 exp(-Q / (R T))"
        ctx.formatted = f"D = {fmt_sig(d, 5)} m^2/s."
        return out
    cs = need(p, "surface_concentration", None, positive=False)
    c0 = _opt(p, "initial_concentration", None, 0.0, positive=False)
    if cs == c0:
        raise _bad("surface_concentration equals initial_concentration: nothing diffuses.")
    has_t, has_x, has_c = (p.get(k) is not None for k in ("time", "depth", "target_concentration"))
    if has_c:
        cx = need(p, "target_concentration", None, positive=False)
        frac = (cs - cx) / (cs - c0)
        if not 0 < frac < 1:
            raise _bad(
                "target_concentration must lie strictly between initial and surface concentration."
            )
        u = float(erfinv(frac))  # x / (2 sqrt(D t))
        if has_t and not has_x:
            t = need(p, "time", "time")
            out["depth"] = 2 * u * math.sqrt(d * t)
        elif has_x and not has_t:
            x = need(p, "depth", "length")
            out["time"] = (x / (2 * u)) ** 2 / d
        else:
            raise _bad(
                "With target_concentration give time (for the depth) or depth (for the time)."
            )
        out["similarity_variable"] = u
    else:
        t = need(p, "time", "time")
        out |= {
            "diffusion_length": 2 * math.sqrt(d * t),
            "uptake_per_area": 2 * (cs - c0) * math.sqrt(d * t / math.pi),
        }
        if has_x:
            x = need(p, "depth", "length", positive=False)
            out["concentration"] = cs - (cs - c0) * float(erf(x / (2 * math.sqrt(d * t))))
    ctx.formula = (
        "Fick, semi-infinite solid, constant surface: C(x, t) = Cs - (Cs - C0) erf(x / (2 sqrt(D t))); D = D0 exp(-Q / RT); "
        "uptake per area 2 (Cs - C0) sqrt(D t / pi)"
    )
    ctx.formatted = "; ".join(f"{k} = {fmt_sig(v, 6)}" for k, v in out.items()) + "."
    return out
