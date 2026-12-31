"""eng_calc: measurement uncertainty and tolerances, level 40 (D153).

Sources: JCGM 100:2008 (GUM): type A and B evaluation (4.2, 4.3), law of propagation with correlations (eq. 13 and 16),
effective degrees of freedom (Welch-Satterthwaite, eq. G.2b), expanded uncertainty (G.6.4); its examples H.1 (end gauge) and H.2
(resistance and reactance) are keys in the tests; JCGM 101:2008: propagation of distributions by Monte Carlo, with its example of
four rectangular quantities; JCGM 106: probability that a measured item conforms, here for a normal distribution. Tolerance
chains: worst case, and the root of the sum of squares. The expression is read by the AST sandbox of the server, never
evaluated as Python.
"""

from __future__ import annotations

import math
import time
from typing import Any

import numpy as np
import sympy as sp
from scipy.stats import chi2, norm
from scipy.stats import t as student

from ..envelope import Ctx
from ..expr import parse
from ..numfunc import compile_expr
from .common import grammar
from .eng_base import choice, fmt_sig, need, one_of, op, qty, within
from .eng_llm import _bad, _count, _opt
from .eng_quant import _vector

_SHAPES = ("normal", "rectangular", "triangular", "u_shaped")
_DIVISOR = {
    "normal": 1.0,
    "rectangular": math.sqrt(3),
    "triangular": math.sqrt(6),
    "u_shaped": math.sqrt(2),
}


def _level(p: dict[str, Any], default: float = 0.95) -> float:
    return within(p, "confidence", 0, 1 - 1e-12, default)


def _factor(level: float, dof: float) -> float:
    """Coverage factor: Student's t, or the normal distribution without a number of degrees of freedom."""
    q = (1 + level) / 2
    return float(norm.ppf(q) if math.isinf(dof) else student.ppf(q, dof))


def _inputs(p: dict[str, Any]) -> dict[str, tuple[float, float, float, str]]:
    """name: value, standard uncertainty, degrees of freedom, distribution."""
    raw = p.get("inputs")
    example = '{"expression": "V/I", "inputs": {"V": [4.999, 0.0032], "I": [0.019661, 9.5e-6]}}'
    if not isinstance(raw, dict) or not 1 <= len(raw) <= 30:
        raise _bad("params.inputs: a name, its value and its standard uncertainty.", example)
    out = {}
    for name, v in raw.items():
        if isinstance(v, list) and len(v) == 2:
            v = {"value": v[0], "u": v[1]}
        if (
            not isinstance(v, dict)
            or set(v) - {"value", "u", "half_width", "distribution", "dof"}
            or "value" not in v
        ):
            raise _bad(
                f"params.inputs.{name}: [value, u] or fields value, u or half_width, distribution, dof.",
                example,
            )
        shape = choice(
            v, "distribution", _SHAPES, "normal" if v.get("half_width") is None else "rectangular"
        )
        if v.get("half_width") is not None:
            if v.get("u") is not None or shape == "normal":
                raise _bad(
                    f"params.inputs.{name}: half_width goes with a rectangular, triangular or u_shaped distribution, without u."
                )
            u = _opt(v, "half_width", None, 0.0) / _DIVISOR[shape]
        else:
            u = _opt(v, "u", None, 0.0)
        dof = math.inf if v.get("dof") is None else need(v, "dof", None)
        out[str(name)] = (need(v, "value", None, positive=False), u, dof, shape)
    return out


def _model(p: dict[str, Any], names: list[str]) -> tuple[Any, list[sp.Symbol]]:
    text = p.get("expression")
    if not isinstance(text, str):
        raise _bad('Missing params.expression, as "V/I*cos(phi)".')
    expr = parse(text, grammar(names))
    symbols = [sp.Symbol(n) for n in names]
    extra = sorted(str(s) for s in expr.free_symbols - set(symbols))
    if extra:
        raise _bad(f"params.inputs has no value for {', '.join(extra)}.")
    return expr, symbols


def _correlations(p: dict[str, Any], names: list[str]) -> np.ndarray:
    r = np.eye(len(names))
    raw = p.get("correlations") or []
    if not isinstance(raw, list) or not all(isinstance(c, list) and len(c) == 3 for c in raw):
        raise _bad('params.correlations: a list of ["V", "I", -0.36].')
    for a, b, v in raw:
        if a not in names or b not in names or a == b:
            raise _bad(f"params.correlations: {a} and {b} must be two different inputs.")
        c = need({"r": v}, "r", None, positive=False)
        if abs(c) > 1:
            raise _bad("A correlation is between -1 and 1.")
        i, j = names.index(a), names.index(b)
        r[i, j] = r[j, i] = c
    if np.min(np.linalg.eigvalsh(r)) < -1e-9:
        raise _bad("These correlations cannot hold together.")
    return r


# ------------------------------------------------------------------ standard_uncertainty and coverage_factor


@op(
    "standard_uncertainty",
    ("readings", "half_width", "distribution", "resolution", "expanded", "k", "confidence"),
)
def _standard(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    parts = []
    dof = math.inf
    if p.get("readings") is not None:
        x = _vector(p, "readings", 10_000)
        if len(x) < 2:
            raise _bad("params.readings: two or more.")
        s, dof = float(np.std(x, ddof=1)), len(x) - 1.0
        out |= {
            "mean": float(np.mean(x)),
            "standard_deviation": s,
            "type_a": s / math.sqrt(len(x)),
            "readings": len(x),
        }
        parts.append(out["type_a"])
    if p.get("half_width") is not None:
        shape = choice(p, "distribution", ("rectangular", "triangular", "u_shaped"), "rectangular")
        out["from_limits"] = need(p, "half_width", None) / _DIVISOR[shape]
        parts.append(out["from_limits"])
    elif p.get("distribution") is not None:
        raise _bad("params.distribution goes with params.half_width.")
    if p.get("resolution") is not None:
        out["from_resolution"] = need(p, "resolution", None) / math.sqrt(12)
        parts.append(out["from_resolution"])
    if p.get("expanded") is not None:
        out["from_certificate"] = need(p, "expanded", None) / (
            2.0 if p.get("k") is None else need(p, "k", None)
        )
        parts.append(out["from_certificate"])
    if not parts:
        raise _bad(
            "Give params.readings, half_width, resolution or expanded (from a certificate, with k)."
        )
    u = math.hypot(*parts)
    effective = dof * (u / out["type_a"]) ** 4 if out.get("type_a") else math.inf
    k = _factor(_level(p), effective)
    out |= {
        "u": u,
        "effective_dof": effective if math.isfinite(effective) else None,
        "coverage_factor": k,
        "expanded_uncertainty": k * u,
    }
    ctx.formula = (
        "mean of n readings s / sqrt(n); limits +-a: a / sqrt(3) rectangular, a / sqrt(6) triangular, a / "
        "sqrt(2) U-shaped; resolution / sqrt(12); certificate U / k; together the root of the sum of squares"
    )
    ctx.formatted = f"u = {fmt_sig(u, 4)}, U = {fmt_sig(k * u, 4)} (k = {fmt_sig(k, 4)})."
    return out


@op("coverage_factor", ("confidence", "components", "dof", "u"))
def _coverage(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if one_of(p, ("dof", "components"), "the degrees of freedom") == "dof":
        dof = need(p, "dof", None)
        u = qty(p, "u", None, need=False)
    else:
        raw = p["components"]
        if (
            not isinstance(raw, list)
            or not raw
            or not all(isinstance(c, list) and len(c) == 2 for c in raw)
        ):
            raise _bad(
                "params.components: a list of [standard uncertainty, degrees of freedom], null when they are infinite."
            )
        us = [need({"u": c[0]}, "u", None) for c in raw]
        nu = [math.inf if c[1] is None else need({"dof": c[1]}, "dof", None) for c in raw]
        u = math.hypot(*us)
        low = math.fsum(a**4 / n for a, n in zip(us, nu, strict=True))
        dof = u**4 / low if low else math.inf
    level = _level(p)
    k, whole = (
        _factor(level, dof),
        _factor(level, max(1.0, float(math.floor(dof + 1e-9))) if math.isfinite(dof) else dof),
    )
    ctx.formula = (
        "effective degrees of freedom u^4 / sum(u_i^4 / v_i); k = Student's t at (1 + confidence) / 2; the "
        "GUM rounds them down"
    )
    ctx.formatted = f"k = {fmt_sig(k, 5)}, {fmt_sig(whole, 5)} with whole degrees of freedom."
    out: dict[str, Any] = {"dof": dof if math.isfinite(dof) else None, "k": k, "k_whole_dof": whole}
    if u is not None:
        out |= {"u": u, "expanded": whole * u}
    return out


# ------------------------------------------------------------------ uncertainty_budget and uncertainty_monte_carlo


@op("uncertainty_budget", ("expression", "inputs", "correlations", "confidence", "second_order"))
def _budget(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    data = _inputs(p)
    names = list(data)
    expr, sym = _model(p, names)
    r = _correlations(p, names)
    x = [v[0] for v in data.values()]
    u = np.array([v[1] for v in data.values()])

    def at(e: Any) -> float:
        v = compile_expr(e, sym)(*x)
        if not math.isfinite(v):
            raise _bad("The expression or its slope has no finite value at these inputs.")
        return v

    y = at(expr)
    slope = [sp.diff(expr, s) for s in sym]
    c = np.array([at(d) for d in slope])
    part = c * u
    var = float(part @ r @ part)
    second = 0.0
    if choice(p, "second_order", ("no", "yes"), "no") == "yes":
        if not np.array_equal(r, np.eye(len(r))):
            raise _bad("params.second_order holds for inputs without correlations.")
        for i in range(len(sym)):  # GUM, note to 5.1.2
            for j, b in enumerate(sym):
                hess = at(sp.diff(slope[i], b))
                third = at(sp.diff(slope[i], b, 2))
                second += (hess**2 / 2 + c[i] * third) * u[i] ** 2 * u[j] ** 2
    total = math.sqrt(max(var + second, 0.0))
    low = math.fsum(float(v) ** 4 / d[2] for v, d in zip(part, data.values(), strict=True))
    dof = total**4 / low if low else math.inf
    if low and not np.array_equal(r, np.eye(len(r))):
        ctx.warn("The effective degrees of freedom hold for inputs without correlations.")
    k = _factor(_level(p), dof)
    squares = float(part @ part)
    ctx.formula = (
        "u_c^2 = sum of (df/dx_i u_i)^2 + 2 sum over the pairs of c_i c_j u_i u_j r_ij; U = k u_c, k from "
        "Student's t with the effective degrees of freedom"
    )
    ctx.formatted = f"{fmt_sig(y, 8)} +- {fmt_sig(k * total, 3)} (u = {fmt_sig(total, 3)}, k = {fmt_sig(k, 4)})."
    return {
        "value": y,
        "u": total,
        "relative_u": total / abs(y) if y else None,
        "sensitivities": dict(zip(names, c.tolist(), strict=True)),
        "contributions": dict(zip(names, np.abs(part).tolist(), strict=True)),
        "shares": dict(
            zip(names, (part**2 / squares).tolist() if squares else [0.0] * len(names), strict=True)
        ),
        "second_order_variance": second,
        "effective_dof": dof if math.isfinite(dof) else None,
        "coverage_factor": k,
        "expanded": k * total,
    }


@op(
    "uncertainty_monte_carlo",
    ("expression", "inputs", "correlations", "confidence", "trials", "seed"),
)
def _monte(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    data = _inputs(p)
    names = list(data)
    expr, sym = _model(p, names)
    r = _correlations(p, names)
    n = _count(p, "trials", 20_000, lo=1000)
    if n > 200_000:
        raise _bad("params.trials: at most 200000.")
    rng = np.random.default_rng(_count(p, "seed", 1, lo=0))
    linked = not np.array_equal(r, np.eye(len(r)))
    if linked and any(v[3] != "normal" or math.isfinite(v[2]) for v in data.values()):
        raise _bad("With correlations every input must be normal, without dof.")
    if linked:
        w, q = np.linalg.eigh(r)
        z = rng.standard_normal((n, len(names))) * np.sqrt(np.maximum(w, 0)) @ q.T
        cols = [v[0] + v[1] * z[:, i] for i, v in enumerate(data.values())]
    else:
        cols = []
        for value, u, dof, shape in data.values():
            a = u * _DIVISOR[shape]
            if shape == "normal":
                draw = u * (
                    rng.standard_t(dof, n) if math.isfinite(dof) else rng.standard_normal(n)
                )
            elif shape == "rectangular":
                draw = rng.uniform(-a, a, n)
            elif shape == "triangular":
                draw = a * (rng.random(n) + rng.random(n) - 1)
            else:
                draw = a * np.sin(2 * math.pi * rng.random(n))
            cols.append(value + draw)
    f = compile_expr(expr, sym)
    end, out = time.monotonic() + 3.5, []
    for row in zip(*(c.tolist() for c in cols), strict=True):
        out.append(f(*row))
        if not len(out) % 1000 and time.monotonic() > end:
            break
    y = np.array(out)
    if not np.all(np.isfinite(y)):
        raise _bad("The expression has no finite value for some of the drawn inputs.")
    if len(y) < n:
        ctx.warn(f"Stopped after {len(y)} trials, for the time limit.")
    y.sort()
    level = _level(p)
    lo, hi = (float(np.quantile(y, q)) for q in ((1 - level) / 2, (1 + level) / 2))
    m = max(1, math.ceil(level * len(y)) - 1)
    width = y[m:] - y[: len(y) - m]
    s = int(np.argmin(width))
    u = float(np.std(y, ddof=1))
    ctx.formula = (
        "the inputs are drawn from their distributions, the expression is computed for each draw; interval "
        "between the quantiles (1 -+ confidence) / 2"
    )
    ctx.formatted = f"{fmt_sig(float(np.mean(y)), 6)}, u = {fmt_sig(u, 3)}, from {fmt_sig(lo, 5)} to {fmt_sig(hi, 5)}."
    return {
        "mean": float(np.mean(y)),
        "median": float(np.median(y)),
        "u": u,
        "low": lo,
        "high": hi,
        "shortest_interval": [float(y[s]), float(y[s + m])],
        "trials": len(y),
        "u_of_the_mean": u / math.sqrt(len(y)),
    }


# ------------------------------------------------------------------ round_uncertainty and compare_results


@op("round_uncertainty", ("value", "u", "digits", "rounding"))
def _round(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    v, u = need(p, "value", None, positive=False), need(p, "u", None)
    digits = _count(p, "digits", 2)
    if digits > 6:
        raise _bad("params.digits: at most 6.")
    how = choice(p, "rounding", ("nearest", "up"), "nearest")
    place = digits - 1 - math.floor(math.log10(u))

    def shorten(place: int) -> int:
        scaled = float(f"{u * 10.0**place:.12g}")
        return math.ceil(scaled) if how == "up" else math.floor(scaled + 0.5)

    units = shorten(place)
    if units >= 10**digits:  # 0.0996 with two digits is 0.10
        place -= 1
        units = shorten(place)
    ru = units / 10.0**place
    rv = round(v, place)
    if -6 <= place <= 12:
        after = max(place, 0)
        text = f"{rv:.{after}f} +- {ru:.{after}f}"
        short = f"{rv:.{after}f}({units})" if place >= 0 else text
    else:  # D153: too many zeros to read: (3.00 +- 0.05)e+20
        power = math.floor(math.log10(max(abs(rv), ru)))
        after = max(place + power, 0)
        text = short = f"({rv / 10.0**power:.{after}f} +- {ru / 10.0**power:.{after}f})e{power:+d}"
    ctx.formula = (
        "the uncertainty keeps its first digits, the value stops at the same decimal place"
    )
    ctx.formatted = text + "."
    return {
        "value": rv,
        "u": ru,
        "text": text,
        "short": short,
        "decimals": place,
    }


@op("compare_results", ("values", "uncertainties", "k", "reference", "reference_uncertainty"))
def _compare(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x, u = _vector(p, "values"), _vector(p, "uncertainties")
    if len(x) != len(u) or np.min(u) <= 0:
        raise _bad("params.uncertainties: a standard uncertainty > 0 for each value.")
    k = 2.0 if p.get("k") is None else need(p, "k", None)
    w = 1 / u**2
    mean, um = float(w @ x / w.sum()), 1 / math.sqrt(float(w.sum()))
    out: dict[str, Any] = {"weighted_mean": mean, "u_of_the_mean": um}
    ctx.formula = (
        "weights 1 / u^2, u of the mean 1 / sqrt(sum of the weights); chi^2 = sum ((x - mean) / u)^2; E_n = "
        "difference / sqrt(U_a^2 + U_b^2), U = k u, good up to 1"
    )
    if p.get("reference") is not None:
        ref, ur = (
            need(p, "reference", None, positive=False),
            _opt(p, "reference_uncertainty", None, 0.0),
        )
        en = (x - ref) / (k * np.sqrt(u**2 + ur**2))
    elif len(x) > 1:
        c = float(w @ (x - mean) ** 2)
        out |= {
            "chi_square": c,
            "probability": float(chi2.sf(c, len(x) - 1)),
            "birge_ratio": math.sqrt(c / (len(x) - 1)),
        }
        # a value and the mean that contains it are correlated: u^2(difference) = u^2 - u_mean^2
        en = (x - mean) / (k * np.sqrt(np.maximum(u**2 - um**2, 1e-300)))
        if len(x) == 2:
            en = np.array(
                [(x[0] - x[1]) / (k * math.hypot(*u)), (x[1] - x[0]) / (k * math.hypot(*u))]
            )
    else:
        raise _bad("Two values, or one value with params.reference, are needed.")
    out |= {"en": en.tolist(), "agree": bool(np.all(np.abs(en) <= 1))}
    ctx.formatted = (
        f"Weighted mean {fmt_sig(mean, 7)} +- {fmt_sig(k * um, 3)}; largest |E_n| "
        f"{fmt_sig(float(np.max(np.abs(en))), 4)}: {'they agree' if out['agree'] else 'they do not agree'}."
    )
    return out


# ------------------------------------------------------------------ conformity and process_capability


def _limits(p: dict[str, Any]) -> tuple[float, float]:
    lo = -math.inf if p.get("lower") is None else need(p, "lower", None, positive=False)
    hi = math.inf if p.get("upper") is None else need(p, "upper", None, positive=False)
    if not lo < hi or (math.isinf(lo) and math.isinf(hi)):
        raise _bad("params.lower and params.upper: one limit, or two with lower below upper.")
    return lo, hi


@op("conformity", ("value", "u", "lower", "upper", "k", "risk"))
def _conformity(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    v, u, (lo, hi) = need(p, "value", None, positive=False), need(p, "u", None), _limits(p)
    k = 2.0 if p.get("k") is None else need(p, "k", None)
    good = float(norm.cdf((hi - v) / u) - norm.cdf((lo - v) / u))
    risk = within(p, "risk", 0, 0.5, 0.05)
    band = float(norm.ppf(1 - risk)) * u  # one limit: at the edge of the zone the risk is this one
    inside = lo <= v <= hi
    sure = lo + k * u <= v <= hi - k * u
    out_sure = v < lo - k * u or v > hi + k * u
    ctx.formula = (
        "probability inside the limits for a normal distribution around the value; accepted for sure when "
        "value +- k u is inside; guard band z(1 - risk) u"
    )
    word = (
        "conforms" if sure else "does not conform" if out_sure else "is too near a limit to decide"
    )
    ctx.formatted = f"{fmt_sig(100 * good, 5)} % to be inside; with k = {k:g} it {word}."
    out: dict[str, Any] = {
        "probability_inside": good,
        "value_inside": inside,
        "decision": "conforms" if sure else "does_not_conform" if out_sure else "undecided",
        "guard_band": band,
    }
    zone = [lo + band if math.isfinite(lo) else None, hi - band if math.isfinite(hi) else None]
    out["acceptance_limits"] = (
        zone if zone[0] is None or zone[1] is None or zone[0] < zone[1] else None
    )
    if math.isfinite(lo) and math.isfinite(hi):
        out["capability_ratio"] = (hi - lo) / (4 * u)
    return out


@op("process_capability", ("data", "mean", "sigma", "lower", "upper", "target", "chart", "weight"))
def _capability(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("chart") is not None:  # D188: control chart
        from .eng_experiments import control_chart

        return control_chart(p, ctx)
    lo, hi = _limits(p)
    out: dict[str, Any] = {}
    if one_of(p, ("data", "mean"), "the process") == "data":
        x = _vector(p, "data", 10_000)
        if len(x) < 2:
            raise _bad("params.data: two or more values.")
        m, s = float(np.mean(x)), float(np.std(x, ddof=1))
        if not s:
            raise _bad("params.data are all equal.")
        out["outside_seen"] = int(np.sum((x < lo) | (x > hi)))
    else:
        m, s = need(p, "mean", None, positive=False), need(p, "sigma", None)
    up, down = (hi - m) / (3 * s), (m - lo) / (3 * s)
    cpk = min(up, down)
    below, above = float(norm.cdf((lo - m) / s)), float(norm.sf((hi - m) / s))
    out = {
        "mean": m,
        "sigma": s,
        "cpk": cpk,
        "ppm_below": 1e6 * below,
        "ppm_above": 1e6 * above,
        "ppm_outside": 1e6 * (below + above),
        "sigma_level": 3 * cpk,
    } | out
    if math.isfinite(lo) and math.isfinite(hi):
        out["cp"] = (hi - lo) / (6 * s)
        if p.get("target") is not None:
            out["cpm"] = (hi - lo) / (
                6 * math.hypot(s, m - need(p, "target", None, positive=False))
            )
    ctx.formula = (
        "Cp = (upper - lower) / 6 s, Cpk = distance of the mean from the nearest limit / 3 s; parts outside "
        "for a normal distribution"
    )
    ctx.formatted = (
        f"Cpk {fmt_sig(cpk, 4)}, {fmt_sig(out['ppm_outside'], 4)} parts per million outside."
    )
    return out


# ------------------------------------------------------------------ tolerance_stack and fit_limits


@op("tolerance_stack", ("parts", "sigma_level", "lower", "upper"))
def _stack(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("parts")
    example = '{"parts": [{"nominal": 50, "plus": 0.1, "minus": 0.05}, {"nominal": 20, "tolerance": 0.1, "direction": -1}]}'
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 200
        or not all(isinstance(v, dict) for v in raw)
    ):
        raise _bad("params.parts: a list of dimensions.", example)
    rows = []
    for i, v in enumerate(raw, 1):
        if (
            set(v) - {"nominal", "plus", "minus", "tolerance", "direction", "count"}
            or "nominal" not in v
        ):
            raise _bad(
                f"Part {i}: fields nominal, tolerance (+-) or plus and minus, direction (1 or -1), count.",
                example,
            )
        if v.get("tolerance") is not None:
            if v.get("plus") is not None or v.get("minus") is not None:
                raise _bad(f"Part {i}: tolerance (+-), or plus and minus.")
            plus = minus = _opt(v, "tolerance", None, 0.0)
        else:
            plus, minus = _opt(v, "plus", None, 0.0), _opt(v, "minus", None, 0.0)
        way = qty(v, "direction", None, positive=False, default=1.0)
        if not way:
            raise _bad(f"Part {i}: direction is 1 (adds) or -1 (takes away), or another factor.")
        nominal, n = need(v, "nominal", None, positive=False), _count(v, "count", 1)
        rows.append(
            (way * (nominal + (plus - minus) / 2), abs(way) * (plus + minus) / 2, n, way * nominal)
        )
    middle = math.fsum(m * n for m, _, n, _ in rows)
    worst = math.fsum(t * n for _, t, n, _ in rows)
    rss = math.sqrt(math.fsum(t * t * n for _, t, n, _ in rows))
    out: dict[str, Any] = {
        "nominal": math.fsum(a * n for *_, n, a in rows),
        "middle": middle,
        "worst_case": worst,
        "smallest": middle - worst,
        "largest": middle + worst,
        "root_sum_square": rss,
        "statistical_range": [middle - rss, middle + rss],
        "shares": [t * t * n / rss**2 if rss else 0.0 for _, t, n, _ in rows],
    }
    ctx.formula = (
        "each tolerance is centred first; worst case = sum of the tolerances, statistical = root of the sum "
        "of their squares (normal, independent, centred processes)"
    )
    ctx.formatted = (
        f"{fmt_sig(middle, 7)} +- {fmt_sig(worst, 4)} at worst, +- {fmt_sig(rss, 4)} statistically."
    )
    if p.get("lower") is not None or p.get("upper") is not None:
        lo, hi = _limits(p)
        level = 3.0 if p.get("sigma_level") is None else need(p, "sigma_level", None)
        out["always_inside"] = lo <= out["smallest"] and out["largest"] <= hi
        if rss:
            s = rss / level
            out["ppm_outside"] = 1e6 * float(
                norm.cdf((lo - middle) / s) + norm.sf((hi - middle) / s)
            )
        else:
            out["ppm_outside"] = 0.0 if lo <= middle <= hi else 1e6
    elif p.get("sigma_level") is not None:
        raise _bad("params.sigma_level needs params.lower or params.upper.")
    return out


@op(
    "fit_limits",
    ("nominal", "hole_upper", "hole_lower", "shaft_upper", "shaft_lower", "sigma_level"),
)
def _fit(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d = need(p, "nominal", None)
    es_h, ei_h, es_s, ei_s = (
        need(p, k, None, positive=False)
        for k in ("hole_upper", "hole_lower", "shaft_upper", "shaft_lower")
    )
    if es_h < ei_h or es_s < ei_s:
        raise _bad(
            "The upper deviation must be at least the lower one, for the hole and for the shaft."
        )
    if max(map(abs, (es_h, ei_h, es_s, ei_s))) > d / 10:
        raise _bad(
            "A deviation is more than a tenth of params.nominal: write both in the same unit (0.021, not 21, for "
            "a nominal in mm)."
        )
    most, least = es_h - ei_s, ei_h - es_s
    kind = "clearance" if least >= 0 else "interference" if most <= 0 else "transition"
    level = 3.0 if p.get("sigma_level") is None else need(p, "sigma_level", None)
    s = math.hypot(es_h - ei_h, es_s - ei_s) / 2 / level
    mean = (most + least) / 2
    tight = float(norm.cdf(-mean / s)) if s else float(mean < 0)
    ctx.formula = (
        "largest clearance = upper hole - lower shaft, smallest = lower hole - upper shaft (negative: "
        "interference); chance of interference for centred normal processes"
    )
    ctx.formatted = f"{kind.capitalize()} fit, from {fmt_sig(least, 5)} to {fmt_sig(most, 5)}."
    return {
        "kind": kind,
        "largest_clearance": most,
        "smallest_clearance": least,
        "mean_clearance": mean,
        "hole": [d + ei_h, d + es_h],
        "shaft": [d + ei_s, d + es_s],
        "hole_tolerance": es_h - ei_h,
        "shaft_tolerance": es_s - ei_s,
        "fit_tolerance": most - least,
        "interference_probability": tight,
    }


@op(
    "position_tolerance",
    (
        "hole_min",
        "hole_actual",
        "pin_max",
        "fastener",
        "tolerance",
        "modifier",
        "dx",
        "dy",
        "clearance",
    ),
)
def _position(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    """True position of ISO 5458 and ISO 2692: allowed tolerance, bonus, measured deviation (D183)."""
    hole = need(p, "hole_min", "length")
    out: dict[str, Any] = {}
    parts = []
    if p.get("pin_max") is not None:
        room = (
            hole
            - need(p, "pin_max", "length")
            - (qty(p, "clearance", "length", positive=False, default=0.0) or 0.0)
        )
        if room <= 0:
            raise _bad("The pin does not enter the smallest hole.")
        fixed = choice(p, "fastener", ("floating", "fixed"), "floating") == "fixed"
        out["tolerance_allowed"] = room / 2 if fixed else room
        parts.append(
            f"position tolerance of at most {fmt_sig(out['tolerance_allowed'] * 1e3, 4)} mm of diameter for each part"
        )
    if p.get("tolerance") is not None:
        zone = need(p, "tolerance", "length")
        out["virtual_size"] = hole - zone
        parts.append(f"a gauge pin of {fmt_sig(out['virtual_size'] * 1e3, 6)} mm must enter")
        if choice(p, "modifier", ("none", "maximum_material"), "none") == "maximum_material":
            real = need(p, "hole_actual", "length")
            if real < hole:
                raise _bad(
                    "The real hole is below hole_min: it is out of size, whatever its position."
                )
            out["bonus"] = real - hole
            zone += real - hole
        out["tolerance_total"] = zone
        if p.get("dx") is not None or p.get("dy") is not None:
            dx, dy = (qty(p, k, "length", positive=False, default=0.0) or 0.0 for k in ("dx", "dy"))
            out["position_error"] = 2 * math.hypot(dx, dy)
            out["ok"] = out["position_error"] <= zone * (1 + 1e-9)
            parts.append(
                f"position error {fmt_sig(out['position_error'] * 1e3, 4)} mm of {fmt_sig(zone * 1e3, 4)} mm: "
                f"{'good' if out['ok'] else 'NOT good'}"
            )
    if not parts:
        raise _bad("Give pin_max (to choose the tolerance) or tolerance (to check a hole).")
    ctx.units = {k: "m" for k in out if k != "ok"}
    ctx.formula = (
        "floating screw T = H - F, fixed screw T = (H - F)/2 for each part; error = 2 sqrt(dx^2 + dy^2); "
        "bonus = hole - hole_min (maximum material)"
    )
    text = "; ".join(parts) + "."
    ctx.formatted = text[0].upper() + text[1:]
    ctx.warn(
        "Tolerances of position are diameters: an error of 0.1 mm in one direction uses 0.2 mm."
    )
    return out
