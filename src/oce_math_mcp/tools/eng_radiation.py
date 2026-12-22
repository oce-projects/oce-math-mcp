"""eng_calc: reactor physics and radiation protection, level 29 (D138).

Inputs SI or [value, "unit"] (energies accept [1.25, "MeV"], activities [1, "GBq"] or "Ci"). Sources:
J. R. Lamarsh, A. J. Baratta, Introduction to Nuclear Engineering, 3rd ed.: six-factor formula
k_eff = eta f p epsilon P_FNL P_TNL, one-group and modified one-group bare-reactor criticality
(B_m^2 = (k_inf - 1) / M^2, M^2 = L^2 + tau), geometric bucklings (slab (pi/a)^2, sphere (pi/R)^2,
cylinder (j01/R)^2 + (pi/H)^2, box), the logarithmic energy decrement xi = 1 + alpha ln(alpha) / (1 - alpha),
alpha = ((A - 1) / (A + 1))^2, point kinetics and the inhour equation rho = w Lambda + sum beta_i w / (w + lambda_i);
the Way-Wigner decay heat P / P0 = 0.0622 (t^-0.2 - (t + T)^-0.2) (t, T in s); J. K. Shultis, R. E. Faw,
Radiation Shielding: I = I0 B exp(-mu x), the Taylor buildup A exp(-a1 mu x) + (1 - A) exp(-a2 mu x), the
unshielded point, line (S_L (theta2 - theta1) / (4 pi h)) and disk (S_A / 4 ln(1 + R^2 / h^2)) fluence rates,
air kerma = fluence E mu_en / rho; ICRP Publication 103 (2007): radiation weighting factors (photons,
electrons, muons 1, protons 2, alpha and heavy ions 20, neutrons by the three-branch function of energy) and
tissue weighting factors; G. F. Knoll, Radiation Detection and Measurement: Poisson counting, net-rate
uncertainty, Currie's L_C = 2.33 sqrt(B), L_D = 2.71 + 4.65 sqrt(B), non-paralysable n = m / (1 - m tau)
and paralysable m = n exp(-n tau) dead time. Attenuation coefficients and gamma constants are inputs: no
data tables are included.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import jn_zeros, lambertw

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import choice, fmt_sig, need, only, op, qty, within

N_A = 6.02214076e23  # 1/mol
EV = 1.602176634e-19  # J
J01 = float(jn_zeros(0, 1)[0])  # 2.404825...


def _bad(msg: str, example: str | None = None) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _opt(
    p: dict[str, Any], key: str, kind: str | None, default: Any, *, positive: bool = True
) -> Any:
    v = qty(p, key, kind, positive=positive, need=False)
    return default if v is None else v


def _root(fn: Any, a: float, b: float) -> float:
    return float(brentq(fn, a, b, xtol=1e-300, rtol=4 * np.finfo(float).eps, maxiter=500))  # pyright: ignore[reportArgumentType]


def _rows(p: dict[str, Any], key: str, width: int, example: str) -> list[list[float]]:
    v = p.get(key)
    if not (isinstance(v, list) and v and len(v) <= 1000):
        raise _bad(f"params.{key}: a list of rows of {width} numbers.", example)
    out = []
    for r in v:
        if not (
            isinstance(r, list)
            and len(r) == width
            and all(isinstance(x, int | float) and not isinstance(x, bool) for x in r)
        ):
            raise _bad(f"params.{key}: rows of {width} numbers.", example)
        if not all(math.isfinite(x) for x in r):
            raise _bad(f"params.{key}: finite numbers only.", example)
        out.append([float(x) for x in r])
    return out


# ------------------------------------------------------------------ reactor_criticality


@op("reactor_criticality", ("eta", "thermal_utilisation", "resonance_escape", "fast_fission", "k_infinity",
                            "diffusion_length", "fermi_age", "geometry", "size", "height", "beta"))  # fmt: skip
def _crit(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("k_infinity") is not None:
        kinf = need(p, "k_infinity", None)
    else:
        kinf = (
            need(p, "eta", None)
            * within(p, "thermal_utilisation", 0, 1)
            * within(p, "resonance_escape", 0, 1)
            * _opt(p, "fast_fission", None, 1.0)
        )
    out: dict[str, Any] = {"k_infinity": kinf}
    l2 = (
        need(p, "diffusion_length", "length") ** 2
        if p.get("diffusion_length") is not None
        else None
    )
    tau = _opt(p, "fermi_age", "area", 0.0, positive=False)
    geom = choice(p, "geometry", ("sphere", "cylinder", "slab", "cube"), "sphere")
    if l2 is not None:
        m2 = l2 + tau
        out["migration_area"] = m2
        if kinf > 1:
            bm2 = (kinf - 1) / m2
            out["material_buckling"] = bm2
            if geom in ("sphere", "slab"):  # radius or thickness
                out["critical_size"] = math.pi / math.sqrt(bm2)
            elif geom == "cube":
                out["critical_size"] = math.pi * math.sqrt(3 / bm2)
            else:  # cylinder of minimum volume: (j01 / R)^2 = 2 B^2 / 3, (pi / H)^2 = B^2 / 3
                r = math.sqrt(3 / 2) * J01 / math.sqrt(bm2)
                out["critical_size"] = r
                out["critical_height"] = math.sqrt(3) * math.pi / math.sqrt(bm2)
        if p.get("size") is not None:
            a = need(p, "size", "length")
            if geom in ("sphere", "slab"):
                bg2 = (math.pi / a) ** 2
            elif geom == "cube":
                bg2 = 3 * (math.pi / a) ** 2
            else:
                bg2 = (J01 / a) ** 2 + (math.pi / need(p, "height", "length")) ** 2
            pt = 1 / (1 + l2 * bg2)
            pf = math.exp(-bg2 * tau)
            keff = kinf * pt * pf
            out |= {"geometric_buckling": bg2, "fast_non_leakage": pf, "thermal_non_leakage": pt, "k_eff": keff,
                    "k_eff_modified_one_group": kinf / (1 + m2 * bg2)}  # fmt: skip
            rho = (keff - 1) / keff
            out |= {"reactivity": rho, "reactivity_pcm": rho * 1e5}
            if p.get("beta") is not None:
                out["reactivity_dollars"] = rho / need(p, "beta", None)
    ctx.formula = (
        "k_inf = eta f p epsilon; k_eff = k_inf P_FNL P_TNL, P_TNL = 1 / (1 + L^2 B^2), P_FNL = exp(-tau B^2); "
        "modified one group k = k_inf / (1 + M^2 B^2), M^2 = L^2 + tau; critical when B_g^2 = B_m^2 = (k_inf - 1) / M^2; "
        "B_g^2: sphere (pi/R)^2 (R extrapolated radius), slab (pi/a)^2 (a thickness), cube 3 (pi/a)^2, cylinder "
        "(2.405/R)^2 + (pi/H)^2 (minimum volume H = 1.847 R); rho = (k - 1) / k"
    )
    ctx.formatted = "; ".join(f"{k} = {fmt_sig(v, 6)}" for k, v in out.items()) + "."
    return out


# ------------------------------------------------------------------ reactor_kinetics


@op("reactor_kinetics", ("reactivity", "groups", "generation_time", "times", "reactivity_dollars"))
def _kinetics(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    g = _rows(
        p, "groups", 2, '{"groups": [[0.000215, 0.0124], [0.001424, 0.0305]]}'
    )  # [beta_i, lambda_i 1/s]
    if len(g) > 12 or any(b <= 0 or lam <= 0 for b, lam in g):
        raise _bad("params.groups: at most 12 rows [beta_i, lambda_i] with positive values.")
    beta = sum(b for b, _ in g)
    lam_gen = need(p, "generation_time", "time")
    if p.get("reactivity_dollars") is not None:
        rho = need(p, "reactivity_dollars", None, positive=False) * beta
    else:
        rho = need(p, "reactivity", None, positive=False)
    # inhour: rho prod(w + l_i) = w Lambda prod(w + l_i) + sum beta_i w prod_{j != i}(w + l_j)
    poly = np.poly1d([1.0])
    for _, lam in g:
        poly *= np.poly1d([1.0, lam])
    lhs = rho * poly
    rhs = np.poly1d([lam_gen, 0.0]) * poly
    for i, (b, _) in enumerate(g):
        part = np.poly1d([1.0])
        for j, (_, lj) in enumerate(g):
            if j != i:
                part *= np.poly1d([1.0, lj])
        rhs += b * np.poly1d([1.0, 0.0]) * part
    roots = np.roots((rhs - lhs).coeffs)
    real = sorted(float(r.real) for r in roots if abs(r.imag) <= 1e-9 * max(1.0, abs(r.real)))
    w0 = real[-1]
    out: dict[str, Any] = {
        "beta": beta,
        "reactivity": rho,
        "dollars": rho / beta,
        "inhour_roots": real,
        "stable_period": 1 / w0 if abs(w0) > 1e-300 else math.inf,
        "prompt_critical": rho >= beta,
    }
    if rho < beta:
        out["prompt_jump"] = beta / (beta - rho)
    else:
        ctx.warn("Prompt critical: the power grows on the prompt-neutron time scale.")
    if p.get("times") is not None:
        ts = p["times"]
        if not (
            isinstance(ts, list)
            and ts
            and len(ts) <= 1000
            and all(isinstance(t, int | float) and t >= 0 for t in ts)
        ):
            raise _bad("params.times: up to 1000 times in s, not negative.")
        tmax = float(max(ts))
        y0 = [1.0] + [b / (lam * lam_gen) for b, lam in g]

        def rhs_f(_: float, y: np.ndarray) -> np.ndarray:
            n = y[0]
            dn = (rho - beta) / lam_gen * n + sum(
                lam * c for (_, lam), c in zip(g, y[1:], strict=True)
            )
            dc = [b / lam_gen * n - lam * c for (b, lam), c in zip(g, y[1:], strict=True)]
            return np.array([dn, *dc])

        if tmax * max(w0, 0) > 700:
            raise _bad("The power would exceed 1e300 within the times asked: shorten them.")
        sol = solve_ivp(
            rhs_f,
            [0, tmax],
            y0,
            method="Radau",
            t_eval=sorted({float(t) for t in ts}),
            rtol=1e-9,
            atol=1e-12,
        )
        if not sol.success:
            raise ToolError("MATH_ERROR", f"The kinetics integration failed: {sol.message}")
        table = {float(t): float(v) for t, v in zip(sol.t, sol.y[0], strict=True)}
        out["relative_power"] = [[float(t), table[float(t)]] for t in ts]
    ctx.formula = (
        "point kinetics dn/dt = (rho - beta) / Lambda n + sum lambda_i C_i, dC_i/dt = beta_i / Lambda n - lambda_i C_i "
        "(step at t = 0 from equilibrium, Radau); inhour rho = w Lambda + sum beta_i w / (w + lambda_i), stable period "
        "1 / w_max; prompt jump beta / (beta - rho)"
    )
    ctx.formatted = (
        f"Stable period {fmt_sig(out['stable_period'], 5)} s, rho = {fmt_sig(rho / beta, 4)} $."
    )
    return out


# ------------------------------------------------------------------ decay_heat


@op("decay_heat", ("power", "operating_time", "cooling_time"))
def _decay_heat(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    p0 = need(p, "power", "power")
    top = need(p, "operating_time", "time")
    tc = p.get("cooling_time")
    if isinstance(tc, str) or (isinstance(tc, list) and len(tc) == 2 and isinstance(tc[1], str)):
        tc = need(p, "cooling_time", "time")  # D140: [1, "d"]
    times = tc if isinstance(tc, list) else [tc]
    rows = []
    for t in times:
        if not (isinstance(t, int | float) and not isinstance(t, bool) and t > 0):
            raise _bad("params.cooling_time: a time in s (or a list), above 0.")
        f = 0.0622 * (t**-0.2 - (t + top) ** -0.2)
        rows.append([float(t), f, f * p0])
    if any(r[0] < 10 or r[0] > 1e7 for r in rows):
        ctx.warn(
            "Way-Wigner is rough below about 10 s and above about 100 days (error up to a factor of 2)."
        )
    if isinstance(tc, list):
        out: dict[str, Any] = {"decay_heat": rows}  # rows [t s, P / P0, P W]
    else:
        out = {"decay_heat": rows[0][2], "fraction": rows[0][1]}
    ctx.formula = "Way-Wigner: P(t) / P0 = 0.0622 (t^-0.2 - (t + T)^-0.2), t after shutdown, T operating time, both in s"
    ctx.formatted = f"Decay heat {fmt_sig(rows[0][2], 5)} W at {fmt_sig(rows[0][0], 4)} s."
    return out


# ------------------------------------------------------------------ photon_shielding


@op("photon_shielding", ("layers", "buildup", "taylor", "transmission", "intensity"))
def _shield(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    lay = _rows(p, "layers", 2, '{"layers": [[50, 0.05]]}')  # [mu 1/m, thickness m]
    if any(m <= 0 or x < 0 for m, x in lay):
        raise _bad("params.layers: rows [mu 1/m > 0, thickness m >= 0].")
    bu = choice(p, "buildup", ("none", "linear", "taylor"), "none")
    tay = None
    if bu == "taylor":
        v = p.get("taylor")
        if not (isinstance(v, list) and len(v) == 3 and all(isinstance(x, int | float) for x in v)):
            raise _bad(
                "params.taylor: [A, alpha1, alpha2] of the Taylor buildup for the last layer's material."
            )
        tay = [float(x) for x in v]

    def b_of(mx: float) -> float:
        if bu == "linear":
            return 1 + mx
        if bu == "taylor":
            assert tay is not None
            a, a1, a2 = tay
            return a * math.exp(-a1 * mx) + (1 - a) * math.exp(-a2 * mx)
        return 1.0

    mx = sum(m * x for m, x in lay)
    b = b_of(mx)
    out: dict[str, Any] = {
        "optical_thickness": mx,
        "buildup_factor": b,
        "transmission": b * math.exp(-mx),
        "half_value_layers": [math.log(2) / m for m, _ in lay],
        "tenth_value_layers": [math.log(10) / m for m, _ in lay],
    }
    if p.get("intensity") is not None:
        out["transmitted_intensity"] = need(p, "intensity", None) * out["transmission"]
    if p.get("transmission") is not None:
        tgt = need(p, "transmission", None)
        if not tgt < 1:
            raise _bad("params.transmission: a target below 1.")
        mu_last = lay[-1][0]
        base = sum(m * x for m, x in lay[:-1])

        def g(x: float) -> float:
            t = base + mu_last * x
            return math.log(b_of(t)) - t - math.log(tgt)

        hi = 1.0 / mu_last
        while g(hi) > 0 and hi < 1e6 / mu_last:
            hi *= 2
        out["last_layer_thickness_for_target"] = _root(g, 0.0, hi) if g(0.0) > 0 else 0.0
    ctx.formula = (
        "I / I0 = B exp(-sum mu_i x_i); B = 1 (none), 1 + mu x (linear), A exp(-a1 mu x) + (1 - A) exp(-a2 mu x) (Taylor, "
        "with mu x the total optical thickness); HVL = ln 2 / mu, TVL = ln 10 / mu; thickness for a target by root finding"
    )
    ctx.formatted = f"Transmission {fmt_sig(out['transmission'], 5)}."
    return out


# ------------------------------------------------------------------ gamma_dose


@op("gamma_dose", ("source", "activity", "yield", "energy", "mu_en_rho", "gamma_constant", "distance", "length",
                   "offset", "radius", "half_life", "exposure_time", "shield_transmission"))  # fmt: skip
def _gamma(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    src = choice(p, "source", ("point", "line", "disk"), "point")
    allowed = {"point": set(), "line": {"length", "offset"}, "disk": {"radius"}}[src]
    only(p, src, allowed | {"activity", "yield", "energy", "mu_en_rho", "gamma_constant", "distance", "half_life",
                            "exposure_time", "shield_transmission"}, "source")  # fmt: skip
    a = need(p, "activity", "activity")
    y = _opt(p, "yield", None, 1.0)
    h = need(p, "distance", "length")
    tr = _opt(p, "shield_transmission", None, 1.0)
    s = a * y  # photons/s
    if src == "point":
        phi = s / (4 * math.pi * h * h)
    elif (
        src == "line"
    ):  # activity spread on a line of length l, receptor at distance h, foot at offset from one end
        ln = need(p, "length", "length")
        off = _opt(p, "offset", "length", ln / 2, positive=False)
        th1, th2 = math.atan2(-off, h), math.atan2(ln - off, h)
        phi = s / ln * (th2 - th1) / (4 * math.pi * h)
    else:
        r = need(p, "radius", "length")
        phi = s / (math.pi * r * r) / 4 * math.log(1 + r * r / (h * h))
    phi *= tr
    out: dict[str, Any] = {"fluence_rate": phi}
    if p.get("energy") is not None and p.get("mu_en_rho") is not None:
        e = need(p, "energy", "energy")
        k = phi * e * need(p, "mu_en_rho", None)  # Gy/s
        out |= {"air_kerma_rate": k, "air_kerma_rate_uGy_h": k * 3.6e9}
        rate = k
    elif p.get("gamma_constant") is not None:
        if src != "point":
            raise _bad(
                "gamma_constant is defined for a point source; for line and disk give energy and mu_en_rho."
            )
        rate = (
            need(p, "gamma_constant", None) * a / (h * h) * tr
        )  # Gy m^2 / (Bq s) or Sv m^2 / (Bq s)
        out |= {"dose_rate": rate, "dose_rate_uSv_h": rate * 3.6e9}
    else:
        rate = None
    if rate is not None and p.get("exposure_time") is not None:
        t = need(p, "exposure_time", "time")
        if p.get("half_life") is not None:
            lam = math.log(2) / need(p, "half_life", "time")
            out["dose"] = rate * (1 - math.exp(-lam * t)) / lam
        else:
            out["dose"] = rate * t
    ctx.formula = (
        "unshielded fluence rate: point S / (4 pi h^2); line S_L (theta2 - theta1) / (4 pi h); disk S_A / 4 ln(1 + R^2 / h^2); "
        "x shield transmission; air kerma rate = phi E mu_en / rho; or Gamma A / r^2; dose with decay rate (1 - e^-lt) / l"
    )
    ctx.formatted = "; ".join(f"{k} = {fmt_sig(v, 5)}" for k, v in out.items()) + "."
    return out


# ------------------------------------------------------------------ dose_weighting

_W_R = {
    "photon": 1.0,
    "electron": 1.0,
    "muon": 1.0,
    "proton": 2.0,
    "pion": 2.0,
    "alpha": 20.0,
    "heavy_ion": 20.0,
}
_W_T = {  # ICRP 103 table 3
    "bone_marrow": 0.12, "colon": 0.12, "lung": 0.12, "stomach": 0.12, "breast": 0.12, "remainder": 0.12,
    "gonads": 0.08, "bladder": 0.04, "oesophagus": 0.04, "liver": 0.04, "thyroid": 0.04,
    "bone_surface": 0.01, "brain": 0.01, "salivary_glands": 0.01, "skin": 0.01,
}  # fmt: skip


def w_r_neutron(e_mev: float) -> float:
    if e_mev < 1:
        return 2.5 + 18.2 * math.exp(-(math.log(e_mev) ** 2) / 6)
    if e_mev <= 50:
        return 5.0 + 17.0 * math.exp(-(math.log(2 * e_mev) ** 2) / 6)
    return 2.5 + 3.25 * math.exp(-(math.log(0.04 * e_mev) ** 2) / 6)


@op("dose_weighting", ("absorbed", "organ_doses", "intake", "dose_coefficient"))
def _weighting(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if p.get("absorbed") is not None:
        rows = p["absorbed"]
        ex = '{"absorbed": [["photon", 0.001], ["neutron", 0.0002, 1.0]]}'
        if not (isinstance(rows, list) and rows):
            raise _bad(
                'params.absorbed: rows [radiation, dose Gy] (neutrons: ["neutron", dose Gy, energy MeV]).',
                ex,
            )
        h = 0.0
        wr_used = []
        for r in rows:
            if not (isinstance(r, list) and len(r) in (2, 3) and isinstance(r[0], str)):
                raise _bad(
                    'params.absorbed: rows [radiation, dose Gy] or ["neutron", dose Gy, energy MeV].',
                    ex,
                )
            if r[0] == "neutron":
                if len(r) != 3 or not (isinstance(r[2], int | float) and r[2] > 0):
                    raise _bad(
                        'A neutron row needs its energy in MeV: ["neutron", dose Gy, energy MeV].',
                        ex,
                    )
                wr = w_r_neutron(float(r[2]))
            elif r[0] in _W_R:
                wr = _W_R[r[0]]
            else:
                raise _bad(
                    f"Unknown radiation {r[0]!r}: one of {', '.join([*_W_R, 'neutron'])}.", ex
                )
            dose = need({"absorbed": r[1]}, "absorbed", "absorbed_dose", positive=False)
            if dose < 0:
                raise _bad("Absorbed doses must be >= 0 (Gy).", ex)
            h += wr * dose
            wr_used.append(wr)
        out |= {"equivalent_dose": h, "w_r": wr_used}
    if p.get("organ_doses") is not None:
        od = p["organ_doses"]
        if not isinstance(od, dict) or not od:
            raise _bad(
                "params.organ_doses: {tissue: equivalent dose Sv}.",
                '{"organ_doses": {"lung": 0.01, "thyroid": 0.002}}',
            )
        bad_ = [k for k in od if k not in _W_T]
        if bad_:
            raise _bad(f"Unknown tissues {bad_}: use {', '.join(_W_T)}.")
        doses = {k: need(od, k, "equivalent_dose", positive=False) for k in od}
        if min(doses.values()) < 0:
            raise _bad("Equivalent doses must be >= 0 (Sv).")
        out["effective_dose"] = sum(_W_T[k] * v for k, v in doses.items())
        out["w_t"] = {k: _W_T[k] for k in od}
    if p.get("intake") is not None:
        out["committed_effective_dose"] = need(p, "intake", "activity") * need(
            p, "dose_coefficient", None
        )
    if not out:
        raise _bad("Give absorbed, organ_doses or intake with dose_coefficient.")
    ctx.formula = (
        "ICRP 103: H_T = sum w_R D_T,R (photons, electrons, muons 1; protons, pions 2; alpha, heavy ions 20; neutrons "
        "2.5 + 18.2 e^(-ln(E)^2 / 6) below 1 MeV, 5.0 + 17.0 e^(-ln(2E)^2 / 6) to 50 MeV, 2.5 + 3.25 e^(-ln(0.04E)^2 / 6) "
        "above); E = sum w_T H_T (table 3); committed dose = intake (Bq) x e(50) (Sv/Bq)"
    )
    ctx.formatted = (
        "; ".join(f"{k} = {fmt_sig(v, 5)}" for k, v in out.items() if isinstance(v, float)) + "."
    )
    return out


# ------------------------------------------------------------------ neutron_moderation


@op("neutron_moderation", ("mass_number", "initial_energy", "final_energy", "density", "molar_mass", "sigma_s",
                           "sigma_a", "flux", "sigma_f", "fission_energy", "volume"))  # fmt: skip
def _moderation(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    am = need(p, "mass_number", None)
    alpha = ((am - 1) / (am + 1)) ** 2
    xi = 1.0 if am == 1 else 1 + alpha * math.log(alpha) / (1 - alpha)
    e0 = _opt(p, "initial_energy", "energy", 2e6 * EV)
    e1 = _opt(p, "final_energy", "energy", 0.0253 * EV)
    out: dict[str, Any] = {
        "alpha": alpha,
        "xi": xi,
        "collisions": math.log(e0 / e1) / xi,
        "max_energy_loss_fraction": 1 - alpha,
    }
    if p.get("density") is not None:
        n = (
            need(p, "density", "density") * N_A / need(p, "molar_mass", None)
        )  # molar mass in kg/mol
        out["number_density"] = n
        barn = 1e-28
        if p.get("sigma_s") is not None:
            ss = n * need(p, "sigma_s", None) * barn
            out |= {
                "macroscopic_scattering": ss,
                "moderating_power": xi * ss,
                "scattering_mean_free_path": 1 / ss,
            }
            if p.get("sigma_a") is not None:
                sa = n * need(p, "sigma_a", None) * barn
                out |= {"macroscopic_absorption": sa, "moderating_ratio": xi * ss / sa}
        if p.get("sigma_f") is not None and p.get("flux") is not None:
            sf = n * need(p, "sigma_f", None) * barn
            rr = sf * need(p, "flux", None)
            ef = _opt(p, "fission_energy", "energy", 200e6 * EV)
            out |= {"fission_rate_density": rr, "power_density": rr * ef}
            if p.get("volume") is not None:
                out["power"] = rr * ef * need(p, "volume", "volume")
    ctx.formula = (
        "elastic scattering: alpha = ((A - 1) / (A + 1))^2, xi = 1 + alpha ln(alpha) / (1 - alpha) (1 for hydrogen), "
        "collisions ln(E0 / E) / xi; N = rho N_A / M; Sigma = N sigma (1 b = 1e-28 m^2); moderating power xi Sigma_s, "
        "ratio xi Sigma_s / Sigma_a; power density Sigma_f phi E_f (200 MeV)"
    )
    ctx.formatted = f"xi = {fmt_sig(xi, 5)}, {fmt_sig(out['collisions'], 4)} collisions."
    return out


# ------------------------------------------------------------------ counting_statistics


@op("counting_statistics", ("gross_counts", "gross_time", "background_counts", "background_time", "measured_rate",
                            "dead_time", "model", "efficiency", "yield"))  # fmt: skip
def _counting(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if p.get("gross_counts") is not None:
        g, tg = need(p, "gross_counts", None, positive=False), need(p, "gross_time", "time")
        b = _opt(p, "background_counts", None, 0.0, positive=False)
        tb = _opt(p, "background_time", "time", tg)
        net = g / tg - b / tb
        sd = math.sqrt(g / tg**2 + b / tb**2)
        bt = b * tg / tb  # background counts expected in the gross time
        out |= {"net_rate": net, "net_rate_sd": sd, "relative_sd": sd / abs(net) if net else math.inf,
                "critical_level": 2.33 * math.sqrt(bt), "detection_limit": 2.71 + 4.65 * math.sqrt(bt)}  # fmt: skip
        if p.get("efficiency") is not None:
            eff = within(p, "efficiency", 0, 1) * _opt(p, "yield", None, 1.0)
            out |= {"activity": net / eff, "mda": (2.71 + 4.65 * math.sqrt(bt)) / (tg * eff)}
    if p.get("measured_rate") is not None:
        m, tau = need(p, "measured_rate", "count_rate"), need(p, "dead_time", "time")
        model = choice(p, "model", ("non_paralysable", "paralysable"), "non_paralysable")
        if model == "non_paralysable":
            if m * tau >= 1:
                raise _bad(
                    "measured_rate x dead_time must be below 1 for the non-paralysable model."
                )
            out["true_rate"] = m / (1 - m * tau)
        else:
            if m * tau > 1 / math.e:
                raise _bad("A paralysable counter cannot read more than 1 / (e tau).")
            out["true_rate"] = float(-lambertw(-m * tau, 0).real / tau)  # lower branch n tau <= 1
            out["true_rate_high_branch"] = float(-lambertw(-m * tau, -1).real / tau)
        out["dead_fraction"] = 1 - m / out["true_rate"]
    if not out:
        raise _bad("Give gross_counts with gross_time, or measured_rate with dead_time.")
    ctx.formula = (
        "Poisson: net rate G / t_g - B / t_b, sd sqrt(G / t_g^2 + B / t_b^2); Currie L_C = 2.33 sqrt(B), L_D = 2.71 + 4.65 "
        "sqrt(B) counts (B in the gross time), MDA = L_D / (t eff yield); dead time n = m / (1 - m tau) or m = n e^(-n tau)"
    )
    ctx.formatted = "; ".join(f"{k} = {fmt_sig(v, 5)}" for k, v in out.items()) + "."
    return out
