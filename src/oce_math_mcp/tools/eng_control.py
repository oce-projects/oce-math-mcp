"""eng_calc: control systems and signals, level 18 (D127).

Linear time-invariant single-input single-output systems. Polynomials are lists of coefficients
from the highest power, as in `control_system` (eng_elec). Sources:
N. S. Nise, Control Systems Engineering, 7th ed. (2015): step-response figures, steady-state error
constants, Routh-Hurwitz with the auxiliary polynomial (ch. 6), root locus rules (ch. 8: asymptotes,
breakaway points from N D' - N' D = 0, j-omega crossings), controllability, observability and
pole placement (ch. 12). G. F. Franklin, J. D. Powell, M. Workman, Digital Control of Dynamic
Systems, 3rd ed. (1998): zero-order hold, Tustin with prewarping, Euler rules. A. V. Oppenheim,
R. W. Schafer, Discrete-Time Signal Processing, 3rd ed. (2010): Butterworth and Chebyshev type I
prototypes, order formulas and the bilinear transform. W. Kester, Data Conversion Handbook (2005):
SQNR = 20 log10(2^N sqrt(3/2)) = 6.02 N + 1.76 dB and the oversampling gain 10 log10(OSR).
"""

from __future__ import annotations

import math
from fractions import Fraction
from itertools import pairwise
from typing import Any, cast

import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq as _sp_brentq
from scipy.optimize import minimize_scalar
from scipy.signal import step as _lti_step

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import choice, fmt_sig, integer, need, only, op, units_for

_TINY = 1e-9  # relative size under which an imaginary part or a coefficient counts as zero


# ------------------------------------------------------------------ inputs


def _brentq(f: Any, a: float, b: float) -> float:
    return float(
        cast(Any, _sp_brentq)(f, a, b, xtol=1e-14, rtol=4 * np.finfo(float).eps, maxiter=500)
    )


def _bad(msg: str, example: str | None = None) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _num(v: Any) -> bool:
    return isinstance(v, int | float) and not isinstance(v, bool) and math.isfinite(v)


def _poly(p: dict[str, Any], key: str) -> np.ndarray:
    v = p.get(key)
    if not isinstance(v, list) or not v or not all(_num(x) for x in v):
        raise _bad(
            f"params.{key}: coefficients of the polynomial in s, from the highest power.",
            '{"num": [1], "den": [1, 3, 2]}',
        )
    a = np.trim_zeros(np.array(v, dtype=float), "f")
    if a.size == 0:
        raise _bad(f"params.{key} is the zero polynomial.")
    return a


def _tf(p: dict[str, Any], *, proper: bool = True) -> tuple[np.ndarray, np.ndarray]:
    num, den = _poly(p, "num"), _poly(p, "den")
    if proper and num.size > den.size:
        raise _bad("The transfer function is improper: num has a higher degree than den.")
    return num, den


def _vec(p: dict[str, Any], key: str, *, positive: bool = False) -> list[float]:
    v: Any = p.get(key)
    if _num(v):
        v = [v]
    if not isinstance(v, list) or not v or not all(_num(x) for x in v):
        raise _bad(f"params.{key}: a number or a list of numbers.")
    v = cast(list[float], v)
    if positive and any(x <= 0 for x in v):
        raise _bad(f"params.{key}: every value must be > 0.")
    return [float(x) for x in v]


def _roots_in(p: dict[str, Any], key: str) -> np.ndarray:
    """Desired poles: numbers or [re, im] pairs; complex poles must come with their conjugate."""
    v = p.get(key)
    if not isinstance(v, list) or not v:
        raise _bad(
            f"params.{key}: list of poles, each a number or [re, im].", "[-2, [-1, 1], [-1, -1]]"
        )
    out = []
    for x in v:
        if _num(x):
            out.append(complex(x))
        elif isinstance(x, list) and len(x) == 2 and all(_num(y) for y in x):
            out.append(complex(x[0], x[1]))
        else:
            raise _bad(f"params.{key}: each pole is a number or [re, im].")
    r = np.array(out)
    if not np.allclose(np.sort_complex(r), np.sort_complex(r.conj()), atol=1e-12):
        raise _bad(f"params.{key}: complex poles must come in conjugate pairs.")
    return r


def _cplx(z: complex) -> list[float]:
    """[re, im] with float noise removed from the imaginary part of real roots."""
    re, im = float(z.real), float(z.imag)
    if abs(im) <= _TINY * max(1.0, abs(re)):
        im = 0.0
    return [re, im]


def _clist(zs: Any) -> list[list[float]]:
    return [_cplx(complex(z)) for z in sorted(np.atleast_1d(zs), key=lambda z: (z.real, z.imag))]


def _real_poly(a: Any) -> list[float]:
    """Real coefficients of a polynomial built from conjugate roots (imaginary parts are noise)."""
    return [float(x) for x in np.real(np.asarray(a, dtype=complex))]


# ------------------------------------------------------------------ tf_analysis


def _step_metrics(num: np.ndarray, den: np.ndarray, poles: np.ndarray) -> dict[str, Any]:
    slow = min(abs(z.real) for z in poles)
    fast = max(abs(z) for z in poles)
    horizon = 12.0 / slow
    n = int(min(2_000_001, max(200_001, 40 * horizon * fast)))
    t = np.linspace(0.0, horizon, n)
    _, y = _lti_step((num, den), T=t)
    final = float(np.polyval(num, 0) / np.polyval(den, 0))
    out: dict[str, Any] = {"final_value": final}
    if final == 0:
        return out | {
            "overshoot_pct": None,
            "peak_time": None,
            "rise_time_10_90": None,
            "settling_time_2pct": None,
        }
    yn = y / final

    def cross(level: float) -> float:
        i = int(np.argmax(yn >= level))
        if i == 0:
            return 0.0
        return float(t[i - 1] + (level - yn[i - 1]) * (t[i] - t[i - 1]) / (yn[i] - yn[i - 1]))

    ipk = int(np.argmax(yn))
    over = max(0.0, 100.0 * (float(yn[ipk]) - 1.0))
    if ipk > 0 and ipk < n - 1 and over > 0:
        # vertex of the parabola through the three samples around the peak
        y0, y1, y2 = yn[ipk - 1], yn[ipk], yn[ipk + 1]
        den2 = y0 - 2 * y1 + y2
        shift = 0.5 * (y0 - y2) / den2 if den2 else 0.0
        over = 100.0 * (y1 - 0.25 * (y0 - y2) * shift - 1.0)
        tpk = float(t[ipk] + shift * (t[1] - t[0]))
    else:
        tpk = None
    outside = np.nonzero(np.abs(yn - 1.0) > 0.02)[0]
    if outside.size == 0:
        ts = 0.0
    else:
        i = int(outside[-1])
        if i >= n - 1:
            ts = None
        else:
            a, b = abs(yn[i] - 1) - 0.02, abs(yn[i + 1] - 1) - 0.02
            ts = float(t[i] + a * (t[i + 1] - t[i]) / (a - b))
    return out | {
        "overshoot_pct": over,
        "peak_time": tpk if over > 0 else None,
        "rise_time_10_90": cross(0.9) - cross(0.1),
        "settling_time_2pct": ts,
    }


_TF_KEYS = {"num", "den", "feedback", "K"}


@op("tf_analysis", tuple(sorted(_TF_KEYS)))
def _tf_analysis(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    num, den = _tf(p)
    k = float(p.get("K", 1.0)) if _num(p.get("K", 1.0)) else None
    if k is None:
        raise _bad("params.K: a number (gain in front of num, default 1).")
    fb = choice(p, "feedback", ("none", "unity"), "none")
    gnum = k * num
    # system type and error constants of the open loop K num / den
    typ = 0
    while typ < den.size and den[den.size - 1 - typ] == 0:
        typ += 1
    if fb == "unity":
        cden = np.polyadd(den, gnum)
        cnum = gnum
    else:
        cnum, cden = gnum, den
    cden = np.trim_zeros(cden, "f")
    if cden.size == 0 or cden.size < cnum.size:
        raise _bad("1 + K num / den has a lower degree than num: the loop is improper.")
    poles = np.roots(cden)
    zeros = np.roots(cnum)
    stable = bool(poles.size == 0 or np.all(poles.real < 0))
    out: dict[str, Any] = {
        "poles": _clist(poles),
        "zeros": _clist(zeros),
        "order": int(cden.size - 1),
        "stable": stable,
        "dc_gain": float(np.polyval(cnum, 0) / np.polyval(cden, 0))
        if np.polyval(cden, 0)
        else None,
        "num_closed": [float(x) for x in cnum],
        "den_closed": [float(x) for x in cden],
    }
    if poles.size:
        wn = np.abs(poles)
        out["natural_freq"] = [float(x) for x in wn]
        out["damping"] = [float(-z.real / abs(z)) if abs(z) else 1.0 for z in poles]
    # error constants of the open loop (Nise table 7.2): Kp = lim G, Kv = lim s G, Ka = lim s^2 G
    low_n = float(gnum[-1]) if gnum.size else 0.0
    low_d = float(den[den.size - 1 - typ]) if typ < den.size else 0.0
    gain0 = low_n / low_d if low_d else math.inf
    consts = []
    for j in range(3):
        if j < typ:
            consts.append(math.inf)
        elif j == typ:
            consts.append(gain0)
        else:
            consts.append(0.0)
    out["system_type"] = typ
    out["Kp"], out["Kv"], out["Ka"] = (c if math.isfinite(c) else None for c in consts)
    out["ess_step"] = 1 / (1 + consts[0]) if math.isfinite(consts[0]) else 0.0
    out["ess_ramp"] = (1 / consts[1] if consts[1] else None) if math.isfinite(consts[1]) else 0.0
    if stable and poles.size:
        out |= _step_metrics(cnum, cden, poles)
    elif not stable:
        ctx.warn("Unstable: no step-response figures.")
    ctx.formula = (
        "null for Kp, Kv or ess_ramp means infinite; closed loop (unity) T = K N / (D + K N); "
        "step figures from the step response on a grid of at least 200001 points (peak refined by "
        "a parabola); Kp = lim G, Kv = lim s G, Ka = lim s^2 G; "
        "ess_step = 1 / (1 + Kp), ess_ramp = 1 / Kv"
    )
    ctx.units = units_for(
        out,
        {
            "poles": "rad/s",
            "zeros": "rad/s",
            "natural_freq": "rad/s",
            "damping": "1",
            "dc_gain": "1",
            "peak_time": "s",
            "rise_time_10_90": "s",
            "settling_time_2pct": "s",
            "overshoot_pct": "%",
            "Kv": "1/s",
            "Ka": "1/s^2",
        },
    )
    ctx.formatted = f"{'Stable' if stable else 'Unstable'}, order {out['order']}."
    return out


# ------------------------------------------------------------------ frequency_response


def _phase_deg(num: np.ndarray, den: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Continuous Bode phase: sum of the factor angles, gain sign and the poles and zeros at 0."""

    def part(a: np.ndarray) -> tuple[np.ndarray, int, float]:
        k0 = 0
        while a[a.size - 1 - k0] == 0:
            k0 += 1
        core = a[: a.size - k0]
        ang = np.zeros_like(w)
        for r in np.roots(core):
            ang += np.angle(1 - 1j * w / r)
        return ang, k0, float(core[-1])

    an, kn, cn = part(num)
    ad, kd, cd = part(den)
    sign = 0.0 if cn / cd > 0 else -math.pi
    return np.degrees(an - ad + sign + (kn - kd) * math.pi / 2)


_FR_KEYS = {"num", "den", "w", "f"}


@op("frequency_response", tuple(sorted(_FR_KEYS)))
def _freq(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    num, den = _tf(p, proper=False)
    if (p.get("w") is None) == (p.get("f") is None):
        raise _bad("Give exactly one of params.w (rad/s) or params.f (Hz).", '{"w": [0.1, 1, 10]}')
    w = (
        np.array(_vec(p, "w", positive=True))
        if p.get("w") is not None
        else 2 * math.pi * np.array(_vec(p, "f", positive=True))
    )

    def g(x: Any) -> Any:
        return np.polyval(num, 1j * x) / np.polyval(den, 1j * x)

    gw = g(w)
    out: dict[str, Any] = {
        "w": [float(x) for x in w],
        "magnitude": [float(abs(x)) for x in gw],
        "magnitude_dB": [float(20 * math.log10(abs(x))) if abs(x) else None for x in gw],
        "phase_deg": [float(x) for x in _phase_deg(num, den, w)],
        "nyquist": [[float(x.real), float(x.imag)] for x in gw],
    }
    # bandwidth and resonant peak need a finite, non-zero gain at s = 0
    d0, n0 = np.polyval(den, 0), np.polyval(num, 0)
    out |= {"bandwidth": None, "resonant_peak_dB": None, "resonant_freq": None}
    if d0 != 0 and n0 != 0:
        g0 = abs(n0 / d0)
        roots = [abs(r) for r in np.concatenate([np.roots(num), np.roots(den)]) if abs(r) > 0]
        lo, hi = min([1e-3, *(r * 1e-4 for r in roots)]), max([1e3, *(r * 1e4 for r in roots)])
        grid = np.logspace(math.log10(lo), math.log10(hi), 200001)
        mag = np.abs(g(grid)) / g0
        below = np.nonzero(mag < 1 / math.sqrt(2))[0]
        if below.size:
            i = int(below[0])
            if i > 0:
                out["bandwidth"] = _brentq(
                    lambda x: abs(g(x)) / g0 - 1 / math.sqrt(2), float(grid[i - 1]), float(grid[i])
                )
        ipk = int(np.argmax(mag))
        if mag[ipk] > 1 + 1e-12 and 0 < ipk < grid.size - 1:
            res = minimize_scalar(
                lambda x: -abs(g(x)), bounds=(grid[ipk - 1], grid[ipk + 1]), method="bounded",
                options={"xatol": 1e-14 * grid[ipk]},
            )  # fmt: skip
            wr = float(cast(Any, res).x)
            out["resonant_freq"] = wr
            out["resonant_peak_dB"] = float(20 * math.log10(abs(g(wr)) / g0))
    ctx.formula = (
        "G(j w) = N(j w) / D(j w); phase = arg K0 + sum arg(1 - j w / z) - sum arg(1 - j w / p) "
        "+ 90 (zeros at 0 - poles at 0), continuous in w; bandwidth: |G(j w)| = |G(0)| / sqrt 2; "
        "resonant peak = max |G(j w)| / |G(0)|"
    )
    ctx.units = units_for(
        out,
        {
            "w": "rad/s",
            "magnitude": "1",
            "magnitude_dB": "dB",
            "phase_deg": "deg",
            "bandwidth": "rad/s",
            "resonant_peak_dB": "dB",
            "resonant_freq": "rad/s",
        },
    )
    bw = fmt_sig(out["bandwidth"], 6) if out["bandwidth"] else "not defined"
    ctx.formatted = f"{len(w)} frequencies; bandwidth {bw} rad/s."
    return out


# ------------------------------------------------------------------ routh_hurwitz


def _routh_table(
    c: list[Fraction],
) -> tuple[list[list[Fraction]], list[Fraction] | None, int | None]:
    """Routh array; a row of zeros is replaced by the derivative of the auxiliary polynomial.

    Returns the rows, the auxiliary polynomial (first one found) and the index of its row, or raises
    ZeroDivisionError when a first element is 0 in a non-zero row.
    """
    n = len(c) - 1
    width = n // 2 + 1
    r0 = c[0::2] + [Fraction(0)] * (width - len(c[0::2]))
    r1 = c[1::2] + [Fraction(0)] * (width - len(c[1::2]))
    rows = [r0, r1]
    aux, aux_row = None, None
    for k in range(2, n + 1):
        a, b = rows[-2], rows[-1]
        if all(x == 0 for x in b):
            # power of the row above b: n - (k - 2)
            deg = n - (k - 2)
            coeffs = a
            if aux is None:
                aux, aux_row = [coeffs[i] for i in range(deg // 2 + 1)], k - 2
            rows[-1] = [coeffs[i] * (deg - 2 * i) for i in range(width)]
            b = rows[-1]
        if b[0] == 0:
            raise ZeroDivisionError
        new = [
            (b[0] * a[i + 1] - a[0] * b[i + 1]) / b[0] if i + 1 < width else Fraction(0)
            for i in range(width)
        ]
        rows.append(new)
    if n >= 1 and all(x == 0 for x in rows[-1]):
        raise ZeroDivisionError  # cannot happen for the last row of a degree >= 1 polynomial; kept safe
    return rows, aux, aux_row


def _changes(col: list[Fraction]) -> int:
    s = [x for x in col if x != 0]
    return sum(1 for a, b in pairwise(s) if (a > 0) != (b > 0))


@op("routh_hurwitz", ("coefficients",))
def _routh(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("coefficients")
    if not isinstance(raw, list) or len(raw) < 2 or not all(_num(x) for x in raw) or raw[0] == 0:
        raise _bad(
            "params.coefficients: characteristic polynomial from the highest power, degree >= 1, "
            "leading coefficient not 0.",
            '{"coefficients": [1, 2, 3, 4, 5]}',
        )
    c = [Fraction(x) for x in raw]  # Fraction of a float is exact: the array is exact arithmetic
    at0 = 0
    while c and c[-1] == 0:
        c.pop()
        at0 += 1
    note = None
    rows: list[list[Fraction]] = [[c[0]]]
    aux: list[Fraction] | None = None
    aux_row: int | None = None
    work = c
    if len(c) > 1:
        for a in (1, 2, 3, 5, 7):
            try:
                rows, aux, aux_row = _routh_table(work)
                break
            except ZeroDivisionError:
                # 0 first element in a non-zero row: multiply by (s + a), which adds a root at -a only
                work = [
                    x + Fraction(a) * y
                    for x, y in zip([*c, Fraction(0)], [Fraction(0), *c], strict=True)
                ]
                note = f"a first element was 0: the array is of the polynomial times (s + {a})"
        else:
            raise ToolError(
                "INVALID_ARGUMENT", "The Routh array cannot be completed for this polynomial."
            )
    first = [r[0] for r in rows]
    rhp = _changes(first)
    jw = at0
    if aux is not None and aux_row is not None:
        deg_aux = len(work) - 1 - aux_row
        below = _changes(first[aux_row:])
        jw += deg_aux - 2 * below
    deg = len(raw) - 1
    out: dict[str, Any] = {
        "table": [[float(x) for x in r] for r in rows],
        "first_column": [float(x) for x in first],
        "sign_changes": rhp,
        "rhp_roots": rhp,
        "jw_axis_roots": jw,
        "lhp_roots": deg - rhp - jw,
        "stable": rhp == 0 and jw == 0,
        "marginally_stable": rhp == 0 and jw > 0,
        "auxiliary_polynomial": [float(x) for x in aux] if aux is not None else None,
    }
    if note:
        ctx.warn(note + ".")
    if at0:
        ctx.warn(f"{at0} root(s) at s = 0 removed before the array; counted on the j-omega axis.")
    ctx.formula = (
        "Routh array in exact fractions; right-half-plane roots = sign changes of the first column; a row "
        "of zeros is replaced by the derivative of the auxiliary polynomial A(s); j-omega roots = deg A - "
        "2 x sign changes from the row of A down"
    )
    ctx.formatted = f"{rhp} root(s) in the right half plane, {jw} on the j-omega axis."
    return out


# ------------------------------------------------------------------ root_locus


def _stable_gains(num: np.ndarray, den: np.ndarray, crit: list[float]) -> list[list[float | None]]:
    def ok(k: float) -> bool:
        c = np.trim_zeros(np.polyadd(den, k * num), "f")
        r = np.roots(c)
        return bool(r.size == 0 or np.all(r.real < -1e-12 * max(1.0, float(np.max(np.abs(r))))))

    cuts = sorted({k for k in crit if k > 0})
    edges = [0.0, *cuts]
    out: list[list[float | None]] = []
    for i, lo in enumerate(edges):
        hi = edges[i + 1] if i + 1 < len(edges) else None
        mid = (lo + hi) / 2 if hi is not None else (2 * lo + 1 if lo else 1.0)
        if ok(mid):
            if out and out[-1][1] == lo:
                out[-1][1] = hi
            else:
                out.append([lo, hi])
    return out


_RL_KEYS = {"num", "den", "K"}


@op("root_locus", tuple(sorted(_RL_KEYS)))
def _root_locus(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    num, den = _tf(p)
    n, m = den.size - 1, num.size - 1
    poles, zeros = np.roots(den), np.roots(num)
    out: dict[str, Any] = {"open_loop_poles": _clist(poles), "open_loop_zeros": _clist(zeros)}
    q = n - m
    out["asymptote_angles_deg"] = [180.0 * (2 * k + 1) / q for k in range(q)] if q else []
    out["centroid"] = float((poles.sum().real - zeros.sum().real) / q) if q else None
    # breakaway and break-in points: N D' - N' D = 0 with K = -D / N real and > 0
    d = np.polysub(np.polymul(num, np.polyder(den)), np.polymul(np.polyder(num), den))
    pts = []
    for s in np.roots(np.trim_zeros(d, "f")) if np.any(d) else []:
        nv = np.polyval(num, s)
        if abs(nv) == 0:
            continue
        k = -np.polyval(den, s) / nv
        scale = max(1.0, abs(k))
        if abs(k.imag) <= 1e-7 * scale and k.real > 0:
            pts.append([*_cplx(s), float(k.real)])
    out["breakaway_points"] = sorted(pts)
    # j-omega crossings: Im(D(jw) conj N(jw)) = 0 is a polynomial in w; K = -D(jw) / N(jw)
    jw = np.array([1j**k for k in range(n, -1, -1)])
    jm = np.array([1j**k for k in range(m, -1, -1)])
    dpoly = den * jw  # coefficients of D(j w) in w
    npoly = num * jm
    prod = np.polymul(dpoly, np.conj(npoly))
    im = np.trim_zeros(np.real_if_close(prod.imag, tol=1e6).astype(float), "f")
    cross = []
    if im.size > 1:
        for w in np.roots(im):
            if abs(w.imag) > 1e-9 * max(1.0, abs(w.real)) or w.real < 0:
                continue
            w = float(w.real)
            nv = np.polyval(num, 1j * w)
            if abs(nv) == 0:
                continue
            k = -np.polyval(den, 1j * w) / nv
            if abs(k.imag) <= 1e-7 * max(1.0, abs(k)) and k.real > 0:
                cross.append([w, float(k.real)])
    cross = sorted({(round(w, 12), round(k, 9)): [w, k] for w, k in cross}.values())
    out["jw_crossings"] = cross
    crit = [k for _, k in cross]
    if n == m and num[0] != 0 and -den[0] / num[0] > 0:
        crit.append(float(-den[0] / num[0]))  # degree drop: a pole goes through infinity
    out["stable_gain_intervals"] = _stable_gains(num, den, crit)
    if p.get("K") is not None:
        ks = _vec(p, "K")
        out["K"] = ks
        out["closed_loop_poles"] = [
            _clist(np.roots(np.trim_zeros(np.polyadd(den, k * num), "f"))) for k in ks
        ]
    ctx.formula = (
        "1 + K N(s) / D(s) = 0, K > 0; asymptotes at (2k + 1) 180 / (n - m) from the centroid "
        "(sum p - sum z) / (n - m); breakaway points: N D' - N' D = 0; crossings: Im[D(j w) conj N(j w)] = 0, "
        "K = -D(j w) / N(j w); stable intervals checked by the closed-loop roots"
    )
    ctx.units = units_for(
        out, {"centroid": "rad/s", "asymptote_angles_deg": "deg", "jw_crossings": "rad/s, 1"}
    )
    ctx.formatted = f"{len(cross)} crossing(s) of the j-omega axis; stable for K in {out['stable_gain_intervals']}."
    return out


# ------------------------------------------------------------------ state_space


def _mat(p: dict[str, Any], key: str) -> np.ndarray:
    v = p.get(key)
    if _num(v):
        v = [[v]]
    if (
        not isinstance(v, list)
        or not v
        or not all(isinstance(r, list) and r and all(_num(x) for x in r) for r in v)
        or len({len(r) for r in v}) != 1
    ):
        raise _bad(
            f"params.{key}: matrix as a list of rows of numbers.", '{"A": [[0, 1], [-2, -3]]}'
        )
    return np.array(v, dtype=float)


def _ss_to_tf(
    a: np.ndarray, b: np.ndarray, c: np.ndarray, d: float
) -> tuple[np.ndarray, np.ndarray]:
    """SISO: C (sI - A)^-1 B = [det(sI - A + B C) - det(sI - A)] / det(sI - A)."""
    den = np.real(np.poly(a)) if a.size else np.array([1.0])
    if not a.size:
        return np.array([d]), den
    pbc = np.real(np.poly(a - b @ c))
    diff = pbc - den
    # cancellation noise: a difference far below both terms is 0
    diff[np.abs(diff) <= 1e-13 * np.maximum(np.abs(pbc), np.abs(den))] = 0.0
    return diff + d * den, den


def _ackermann(a: np.ndarray, b: np.ndarray, poles: np.ndarray) -> np.ndarray:
    n = a.shape[0]
    wc = np.hstack([np.linalg.matrix_power(a, k) @ b for k in range(n)])
    coeff = np.real_if_close(np.poly(poles), tol=1e6).astype(float)
    phi = sum(coeff[i] * np.linalg.matrix_power(a, n - i) for i in range(n + 1))
    e = np.zeros((1, n))
    e[0, -1] = 1.0
    return e @ np.linalg.solve(wc, phi)


_SS_KEYS = {"num", "den", "A", "B", "C", "D", "poles", "observer_poles"}


@op("state_space", tuple(sorted(_SS_KEYS)))
def _state_space(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    from_tf = p.get("num") is not None or p.get("den") is not None
    from_ss = any(p.get(k) is not None for k in ("A", "B", "C", "D"))
    if from_tf == from_ss:
        raise _bad("Give either num and den or A, B, C (and D).", '{"num": [1], "den": [1, 3, 2]}')
    if from_tf:
        num, den = _tf(p)
        lead = den[0]
        num, den = num / lead, den / lead
        n = den.size - 1
        if n == 0:
            raise _bad("den has degree 0: no states.")
        pad = np.concatenate([np.zeros(den.size - num.size), num])
        dterm = float(pad[0])
        rem = pad - dterm * den  # strictly proper part
        a = np.zeros((n, n))
        a[0, :] = -den[1:]
        a[1:, :-1] = np.eye(n - 1)
        b = np.zeros((n, 1))
        b[0, 0] = 1.0
        c = rem[1:].reshape(1, n)
        dmat = dterm
    else:
        a, b, c = _mat(p, "A"), _mat(p, "B"), _mat(p, "C")
        n = a.shape[0]
        if a.shape != (n, n) or b.shape != (n, 1) or c.shape != (1, n):
            raise _bad(
                "Shapes must be A n x n, B n x 1 (a column), C 1 x n (a row): single input, single output."
            )
        dmat = float(_mat(p, "D")[0, 0]) if p.get("D") is not None else 0.0
    wc = np.hstack([np.linalg.matrix_power(a, k) @ b for k in range(n)])
    wo = np.vstack([c @ np.linalg.matrix_power(a, k) for k in range(n)])
    rc, ro = int(np.linalg.matrix_rank(wc)), int(np.linalg.matrix_rank(wo))
    tnum, tden = _ss_to_tf(a, b, c, dmat)
    out: dict[str, Any] = {
        "A": a.tolist(),
        "B": b.tolist(),
        "C": c.tolist(),
        "D": dmat,
        "eigenvalues": _clist(np.linalg.eigvals(a)),
        "controllability_rank": rc,
        "observability_rank": ro,
        "controllable": rc == n,
        "observable": ro == n,
        "num": _real_poly(tnum),
        "den": _real_poly(tden),
    }
    if p.get("poles") is not None:
        want = _roots_in(p, "poles")
        if want.size != n:
            raise _bad(f"params.poles: {n} poles are needed, one per state.")
        if rc < n:
            raise ToolError(
                "INVALID_ARGUMENT",
                "The system is not controllable: the poles cannot all be placed.",
            )
        k = _ackermann(a, b, want)
        out["K"] = k.tolist()
        out["closed_loop_eigenvalues"] = _clist(np.linalg.eigvals(a - b @ k))
    if p.get("observer_poles") is not None:
        want = _roots_in(p, "observer_poles")
        if want.size != n:
            raise _bad(f"params.observer_poles: {n} poles are needed, one per state.")
        if ro < n:
            raise ToolError(
                "INVALID_ARGUMENT",
                "The system is not observable: the observer poles cannot be placed.",
            )
        lt = _ackermann(a.T, c.T, want)
        out["L"] = lt.T.tolist()
        out["observer_eigenvalues"] = _clist(np.linalg.eigvals(a - lt.T @ c))
    ctx.formula = (
        "from num / den: controllable canonical form (first row -a1 ... -an, B = e1); controllability "
        "[B AB ... A^(n-1) B] and observability [C; CA; ...] ranks; G(s) = [det(sI - A + BC) - det(sI - A)] / "
        "det(sI - A) + D; state feedback u = -K x by Ackermann, observer gain L by duality"
    )
    ctx.formatted = f"{n} states; controllable {rc == n}, observable {ro == n}."
    return out


# ------------------------------------------------------------------ discretize


def _subst(
    poly: np.ndarray, n: int, ab: tuple[float, float], cd: tuple[float, float]
) -> np.ndarray:
    """sum_k p_k s^k with s = (a z + b) / (c z + d), times (c z + d)^n, as a polynomial in z."""
    out = np.zeros(n + 1)
    deg = poly.size - 1
    for i, coef in enumerate(poly):
        k = deg - i
        term = np.array([coef])
        for _ in range(k):
            term = np.polymul(term, ab)
        for _ in range(n - k):
            term = np.polymul(term, cd)
        out = np.polyadd(out, term)
    return np.concatenate([np.zeros(n + 1 - out.size), out])


_DZ_KEYS = {"num", "den", "Ts", "method", "w_prewarp"}


@op("discretize", tuple(sorted(_DZ_KEYS)))
def _discretize(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    num, den = _tf(p)
    ts = need(p, "Ts", "time")
    method = choice(
        p, "method", ("zoh", "tustin", "tustin_prewarp", "forward_euler", "backward_euler"), "zoh"
    )
    only(
        p,
        method,
        {"num", "den", "Ts"} | ({"w_prewarp"} if method == "tustin_prewarp" else set()),
        "method",
    )
    n = den.size - 1
    if method == "zoh":
        a0 = den[0]
        nd, dd = num / a0, den / a0
        pad = np.concatenate([np.zeros(dd.size - nd.size), nd])
        dterm = float(pad[0])
        rem = pad - dterm * dd
        if n == 0:
            numz, denz = np.array([dterm]), np.array([1.0])
        else:
            a = np.zeros((n, n))
            a[0, :] = -dd[1:]
            a[1:, :-1] = np.eye(n - 1)
            b = np.zeros((n, 1))
            b[0, 0] = 1.0
            c = rem[1:].reshape(1, n)
            big = np.zeros((n + 1, n + 1))
            big[:n, :n], big[:n, n:] = a * ts, b * ts
            e = expm(big)
            ad, bd = e[:n, :n], e[:n, n:]
            numz, denz = _ss_to_tf(ad, bd, c, dterm)
        ctx.formula = (
            "zero-order hold: [Ad Bd; 0 I] = exp([A B; 0 0] Ts), G(z) = C (zI - Ad)^-1 Bd + D"
        )
    else:
        if method == "tustin":
            g = 2 / ts
            ab, cd = (g, -g), (1.0, 1.0)
            ctx.formula = "Tustin: s = (2 / Ts) (z - 1) / (z + 1)"
        elif method == "tustin_prewarp":
            w0 = need(p, "w_prewarp", "angular_velocity")
            if w0 * ts >= math.pi:
                raise _bad("params.w_prewarp must be below the Nyquist frequency pi / Ts.")
            g = w0 / math.tan(w0 * ts / 2)
            ab, cd = (g, -g), (1.0, 1.0)
            ctx.formula = (
                "Tustin with prewarping: s = (w0 / tan(w0 Ts / 2)) (z - 1) / (z + 1); exact at w0"
            )
        elif method == "forward_euler":
            ab, cd = (1 / ts, -1 / ts), (0.0, 1.0)
            ctx.formula = "forward Euler: s = (z - 1) / Ts"
        else:
            ab, cd = (1.0, -1.0), (ts, 0.0)
            ctx.formula = "backward Euler: s = (z - 1) / (Ts z)"
        numz, denz = _subst(num, n, ab, cd), _subst(den, n, ab, cd)
        lead = denz[0]
        if lead == 0:
            raise ToolError(
                "INVALID_ARGUMENT",
                "The mapping gives a zero leading coefficient: method not usable here.",
            )
        numz, denz = numz / lead, denz / lead
    pz = np.roots(denz) if denz.size > 1 else np.array([])
    d1 = np.polyval(denz, 1.0)
    out: dict[str, Any] = {
        "num_z": _real_poly(numz),
        "den_z": _real_poly(denz),
        "poles_z": _clist(pz),
        "pole_magnitudes": [float(abs(z)) for z in pz],
        "stable": bool(pz.size == 0 or np.all(np.abs(pz) < 1)),
        "dc_gain_z": float(np.polyval(numz, 1.0) / d1) if d1 else None,
        "dc_gain_s": float(np.polyval(num, 0) / np.polyval(den, 0)) if np.polyval(den, 0) else None,
        "Ts": ts,
        "method": method,
    }
    ctx.units = units_for(out, {"Ts": "s", "dc_gain_z": "1", "dc_gain_s": "1"})
    ctx.formatted = f"{method}: {'stable' if out['stable'] else 'unstable'} in z."
    return out


# ------------------------------------------------------------------ filter_design


def _prototype(family: str, n: int, rp: float) -> tuple[np.ndarray, float]:
    """Normalised low-pass poles and gain: Butterworth at 1 rad/s (-3 dB), Chebyshev I ripple edge at 1."""
    k = np.arange(1, n + 1)
    if family == "butterworth":
        poles = np.exp(1j * math.pi * (2 * k + n - 1) / (2 * n))
        return poles, 1.0
    eps = math.sqrt(10 ** (rp / 10) - 1)
    mu = math.asinh(1 / eps) / n
    th = (2 * k - 1) * math.pi / (2 * n)
    poles = -math.sinh(mu) * np.sin(th) + 1j * math.cosh(mu) * np.cos(th)
    gain = float(np.prod(-poles).real)
    if n % 2 == 0:
        gain /= math.sqrt(1 + eps * eps)
    return poles, gain


_FD_KEYS = {"family", "band", "order", "f_cut", "f_pass", "f_stop", "rp_dB", "rs_dB", "fs"}


@op("filter_design", tuple(sorted(_FD_KEYS)))
def _filter(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    family = choice(p, "family", ("butterworth", "chebyshev1"), "butterworth")
    band = choice(p, "band", ("lowpass", "highpass"), "lowpass")
    fs = need(p, "fs", "frequency") if p.get("fs") is not None else None
    rp = (
        need(p, "rp_dB", None)
        if p.get("rp_dB") is not None
        else (3.0103 if family == "butterworth" else 1.0)
    )
    by_order = p.get("order") is not None
    if by_order == (p.get("f_pass") is not None):
        raise _bad(
            "Give either order and f_cut, or the specification f_pass, f_stop, rp_dB, rs_dB.",
            '{"order": 4, "f_cut": 100}',
        )

    def warp(f: float) -> float:
        # analog rad/s; digital: prewarped for the bilinear transform with sampling rate fs
        if fs is None:
            return 2 * math.pi * f
        if f >= fs / 2:
            raise _bad("Frequencies must be below fs / 2 (Nyquist).")
        return 2 * fs * math.tan(math.pi * f / fs)

    if by_order:
        n = integer(p, "order")
        if n > 40:
            raise _bad("params.order: at most 40.")
        wc = warp(need(p, "f_cut", "frequency"))
        if family == "butterworth" and p.get("rp_dB") is not None:
            raise _bad(
                "params.rp_dB is for chebyshev1 or for the specification; f_cut of a Butterworth is -3 dB."
            )
    else:
        wp, wsb = warp(need(p, "f_pass", "frequency")), warp(need(p, "f_stop", "frequency"))
        rs = need(p, "rs_dB", None)
        if p.get("rp_dB") is None:
            raise _bad("params.rp_dB is needed with the specification.")
        if rs <= rp:
            raise _bad("params.rs_dB must be larger than rp_dB.")
        ratio = wsb / wp if band == "lowpass" else wp / wsb
        if ratio <= 1:
            raise _bad(
                "The stop band must lie beyond the pass band (f_stop > f_pass for lowpass, < for highpass)."
            )
        d = (10 ** (rs / 10) - 1) / (10 ** (rp / 10) - 1)
        if family == "butterworth":
            n = math.ceil(math.log10(d) / (2 * math.log10(ratio)) - 1e-12)
            e = (10 ** (rp / 10) - 1) ** (1 / (2 * n))
            wc = wp / e if band == "lowpass" else wp * e  # pass band met exactly
        else:
            n = math.ceil(math.acosh(math.sqrt(d)) / math.acosh(ratio) - 1e-12)
            wc = wp
    proto, k0 = _prototype(family, n, rp)
    if band == "lowpass":
        poles, zeros, gain = proto * wc, np.array([]), k0 * wc**n
    else:
        poles, zeros, gain = wc / proto, np.zeros(n), k0 / float(np.prod(-proto).real)
    out: dict[str, Any] = {"order": n, "cutoff": float(wc) if fs is None else None}
    if fs is None:
        bnum, bden = gain * np.poly(zeros) if zeros.size else np.array([gain]), np.poly(poles)
        out |= {
            "num": _real_poly(bnum),
            "den": _real_poly(bden),
            "poles": _clist(poles),
            "domain": "s",
        }

        def h(f: float) -> complex:
            s = 2j * math.pi * f
            return complex(np.polyval(np.real(bnum), s) / np.polyval(np.real(bden), s))

        ctx.formula = "analog prototype poles scaled by the cutoff; low-to-high: s -> wc / s"
    else:
        f2 = 2 * fs
        pz = (f2 + poles) / (f2 - poles)
        zz = (f2 + zeros) / (f2 - zeros) if zeros.size else np.array([])
        zz = np.concatenate([zz, -np.ones(poles.size - zeros.size)])
        kz = gain * (np.prod(f2 - zeros) if zeros.size else 1.0) / np.prod(f2 - poles)
        bnum, bden = np.real(kz) * np.poly(zz), np.poly(pz)
        out |= {
            "num": _real_poly(bnum),
            "den": _real_poly(bden),
            "poles": _clist(pz),
            "domain": "z",
        }
        out["cutoff_prewarped"] = float(wc)

        def h(f: float) -> complex:
            z = np.exp(2j * math.pi * f / fs)
            return complex(np.polyval(np.real(bnum), z) / np.polyval(np.real(bden), z))

        ctx.formula = "analog prototype at the prewarped frequency 2 fs tan(pi f / fs), then bilinear z = (2 fs + s) / (2 fs - s)"
    check = {}
    for key in ("f_cut", "f_pass", "f_stop"):
        if p.get(key) is not None:
            check[key] = float(20 * math.log10(abs(h(need(p, key, "frequency")))))
    out["gain_dB_at"] = check
    ctx.formula += (
        "; Butterworth poles exp(j pi (2k + n - 1) / 2n); Chebyshev I: -sinh(mu) sin(t_k) + j cosh(mu) cos(t_k), "
        "mu = asinh(1 / eps) / n; order: Butterworth log10(D) / (2 log10 r), Chebyshev acosh(sqrt D) / acosh r"
    )
    ctx.units = units_for(
        out,
        {
            "cutoff": "rad/s",
            "cutoff_prewarped": "rad/s",
            "poles": "rad/s" if fs is None else "1",
            "gain_dB_at": "dB",
        },
    )
    ctx.formatted = f"{family} {band} of order {n}."
    return out


# ------------------------------------------------------------------ sampling


_SM_KEYS = {"fs", "f", "bits", "full_scale", "bandwidth", "f_pass", "attenuation_dB"}


@op("sampling", tuple(sorted(_SM_KEYS)))
def _sampling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    fs = need(p, "fs", "frequency")
    out: dict[str, Any] = {"fs": fs, "nyquist_frequency": fs / 2}
    parts = ["f_alias = |f - fs round(f / fs)|"]
    if p.get("f") is not None:
        fl = _vec(p, "f")
        if any(x < 0 for x in fl):
            raise _bad("params.f: frequencies must be >= 0.")
        out["f"] = fl
        out["alias_frequency"] = [abs(x - fs * round(x / fs)) for x in fl]
        out["aliased"] = [x > fs / 2 for x in fl]
        out["min_sampling_rate"] = 2 * max(fl)
    if p.get("bits") is not None:
        nb = integer(p, "bits")
        out["sqnr_dB"] = 20 * math.log10(2**nb * math.sqrt(1.5))
        out["dynamic_range_dB"] = 20 * math.log10(2**nb)
        if p.get("full_scale") is not None:
            out["lsb"] = need(p, "full_scale", "voltage") / 2**nb
            out["quantization_noise_rms"] = out["lsb"] / math.sqrt(12)
        parts.append("SQNR = 20 log10(2^N sqrt(3/2)); LSB = FS / 2^N; noise rms = LSB / sqrt 12")
    if p.get("bandwidth") is not None:
        bw = need(p, "bandwidth", "frequency")
        osr = fs / (2 * bw)
        out["oversampling_ratio"] = osr
        out["oversampling_gain_dB"] = 10 * math.log10(osr)
        if "sqnr_dB" in out:
            out["sqnr_in_band_dB"] = out["sqnr_dB"] + out["oversampling_gain_dB"]
        parts.append("OSR = fs / (2 B), gain 10 log10(OSR)")
    if p.get("attenuation_dB") is not None or p.get("f_pass") is not None:
        fp, att = need(p, "f_pass", "frequency"), need(p, "attenuation_dB", None)
        fstop = fs - fp  # first frequency that folds back onto the pass band
        if fstop <= fp:
            raise _bad("params.f_pass must be below fs / 2.")
        n = math.ceil(math.log10(10 ** (att / 10) - 1) / (2 * math.log10(fstop / fp)) - 1e-12)
        out["anti_alias_stop_frequency"] = fstop
        out["butterworth_order"] = max(1, n)
        parts.append("anti-alias: Butterworth with -3 dB at f_pass and attenuation at fs - f_pass")
    ctx.formula = "; ".join(parts)
    ctx.units = units_for(
        out,
        {
            "fs": "Hz",
            "nyquist_frequency": "Hz",
            "f": "Hz",
            "alias_frequency": "Hz",
            "min_sampling_rate": "Hz",
            "sqnr_dB": "dB",
            "dynamic_range_dB": "dB",
            "lsb": "V",
            "quantization_noise_rms": "V",
            "oversampling_ratio": "1",
            "oversampling_gain_dB": "dB",
            "sqnr_in_band_dB": "dB",
            "anti_alias_stop_frequency": "Hz",
        },
    )
    ctx.formatted = f"Nyquist frequency {fmt_sig(fs / 2, 6)} Hz."
    return out


# ------------------------------------------------------------------ plc_timing

_PLC_MODES = {
    "response": {"scan_time", "input_filter", "output_delay"},
    "analog_scaling": {"raw", "value", "raw_min", "raw_max", "eng_min", "eng_max"},
    "pid": {"scan_time", "Kp", "Ti", "Td"},
}


@op("plc_timing", set().union(*_PLC_MODES.values()) | {"mode"})
def _plc(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mode = choice(p, "mode", tuple(_PLC_MODES))
    only(p, mode, _PLC_MODES[mode])
    if mode == "response":
        tc = need(p, "scan_time", "time")
        tf = (
            need(p, "input_filter", "time", positive=False)
            if p.get("input_filter") is not None
            else 0.0
        )
        to = (
            need(p, "output_delay", "time", positive=False)
            if p.get("output_delay") is not None
            else 0.0
        )
        pulse = tc + tf
        out: dict[str, Any] = {
            "response_min": tf + tc + to,
            "response_max": tf + 2 * tc + to,
            "min_pulse": pulse,
            "max_input_frequency": 1 / (2 * pulse),
        }
        ctx.formula = (
            "cyclic scan (read inputs, run program, write outputs): best case filter + 1 scan + output delay, "
            "worst case filter + 2 scans + output delay (the change comes just after the input read); a pulse "
            "is seen for sure if it lasts filter + 1 scan; square wave at 50 %: f max = 1 / (2 min pulse)"
        )
        ctx.units = units_for(
            out,
            {
                "response_min": "s",
                "response_max": "s",
                "min_pulse": "s",
                "max_input_frequency": "Hz",
            },
        )
        ctx.formatted = f"Worst-case response {fmt_sig(out['response_max'], 6)} s."
        return out
    if mode == "analog_scaling":
        keys = ("raw_min", "raw_max", "eng_min", "eng_max")
        r0, r1, e0, e1 = (need(p, k, None, positive=False) for k in keys)
        if r1 == r0 or e1 == e0:
            raise _bad("raw_min and raw_max, eng_min and eng_max must differ.")
        if (p.get("raw") is None) == (p.get("value") is None):
            raise _bad(
                "Give exactly one of params.raw (counts) or params.value (engineering value)."
            )
        if p.get("raw") is not None:
            raw = need(p, "raw", None, positive=False)
            val = e0 + (raw - r0) * (e1 - e0) / (r1 - r0)
        else:
            val = need(p, "value", None, positive=False)
            raw = r0 + (val - e0) * (r1 - r0) / (e1 - e0)
        out = {
            "raw": raw,
            "value": val,
            "resolution": abs(e1 - e0) / abs(r1 - r0),
            "in_range": min(r0, r1) <= raw <= max(r0, r1),
        }
        ctx.formula = "value = eng_min + (raw - raw_min) (eng_max - eng_min) / (raw_max - raw_min); resolution = span / counts"
        ctx.formatted = f"raw {fmt_sig(raw, 8)} <-> value {fmt_sig(val, 8)}."
        if not out["in_range"]:
            ctx.warn(
                "The value is outside the scaled range: the module would show overrange or a wire break."
            )
        return out
    ts = need(p, "scan_time", "time")
    kp = need(p, "Kp", None)
    ti = need(p, "Ti", "time") if p.get("Ti") is not None else math.inf
    td = need(p, "Td", "time", positive=False) if p.get("Td") is not None else 0.0
    q0 = kp * (1 + ts / ti + td / ts)
    q1 = -kp * (1 + 2 * td / ts)
    q2 = kp * td / ts
    out = {
        "q0": q0,
        "q1": q1,
        "q2": q2,
        "Ki_discrete": kp * ts / ti if math.isfinite(ti) else 0.0,
        "Kd_discrete": kp * td / ts,
        "Ts_over_Ti": ts / ti if math.isfinite(ti) else 0.0,
    }
    ctx.formula = (
        "velocity form, backward differences (Astrom-Hagglund): du(k) = q0 e(k) + q1 e(k-1) + q2 e(k-2), "
        "q0 = Kp (1 + Ts/Ti + Td/Ts), q1 = -Kp (1 + 2 Td/Ts), q2 = Kp Td/Ts; no wind-up: the output is "
        "the clamped sum of du"
    )
    if td and td < ts:
        ctx.warn(
            "Td is below the scan time: the derivative term amplifies noise; filter it or lower Td."
        )
    ctx.units = units_for(out, {"Ts_over_Ti": "1"})
    ctx.formatted = f"q0 = {fmt_sig(q0, 6)}, q1 = {fmt_sig(q1, 6)}, q2 = {fmt_sig(q2, 6)}."
    return out
