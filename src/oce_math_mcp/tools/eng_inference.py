"""eng_calc: statistical inference, level 19 (D128).

Tests, intervals, regression, analysis of variance, contingency tables, sample size, conjugate
Bayesian updates and correlation. Data are lists of numbers in params; every test also takes the
summary statistics where a textbook does. Sources: D. C. Montgomery, G. C. Runger, Applied
Statistics and Probability for Engineers, 7th ed. (2018), chapters 8-14 (z, t, chi-square and F
tests and intervals, one-way ANOVA, Tukey HSD, simple and multiple regression, contingency tables);
E. B. Wilson (1927) and C. J. Clopper, E. S. Pearson (1934) for the binomial intervals; A. Gelman et
al., Bayesian Data Analysis, 3rd ed. (2013), ch. 2 (conjugate priors); R. A. Fisher (1915) for the
z transform of r. The distributions (normal, t, chi-square, F, beta, gamma, studentized range) are
those of scipy.stats.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy import stats

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import choice, fmt_sig, integer, only, op

_ALT = ("two-sided", "less", "greater")


def _bad(msg: str, example: str | None = None) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _isnum(v: Any) -> bool:
    return isinstance(v, int | float) and not isinstance(v, bool) and math.isfinite(v)


def _f(
    p: dict[str, Any],
    key: str,
    *,
    lo: float | None = None,
    hi: float | None = None,
    default: Any = None,
) -> float:
    v = p.get(key, default)
    if not _isnum(v):
        raise _bad(f"params.{key}: a number is needed.")
    v = float(v)
    if (lo is not None and v <= lo) or (hi is not None and v >= hi):
        rng = (
            f"> {lo}"
            if hi is None
            else (f"< {hi}" if lo is None else f"between {lo} and {hi} (excluded)")
        )
        raise _bad(f"params.{key} must be {rng}.")
    return v


def _data(p: dict[str, Any], key: str, minimum: int = 2) -> np.ndarray:
    v = p.get(key)
    if not isinstance(v, list) or len(v) < minimum or not all(_isnum(x) for x in v):
        raise _bad(f"params.{key}: a list of at least {minimum} numbers.", '{"x": [5.1, 4.9, 5.3]}')
    return np.array(v, dtype=float)


def _alpha(p: dict[str, Any]) -> float:
    return _f(p, "alpha", lo=0.0, hi=1.0, default=0.05)


def _p_value(cdf_stat: float, sf_stat: float, alt: str) -> float:
    if alt == "less":
        return cdf_stat
    if alt == "greater":
        return sf_stat
    return min(1.0, 2 * min(cdf_stat, sf_stat))


def _summary(p: dict[str, Any], data_key: str, suffix: str = "") -> tuple[float, float, int]:
    """Mean, sample standard deviation and size from data or from mean/sd/n (with suffix 1 or 2)."""
    if p.get(data_key) is not None:
        x = _data(p, data_key)
        return float(np.mean(x)), float(np.std(x, ddof=1)), int(x.size)
    m, s = _f(p, "mean" + suffix), _f(p, "sd" + suffix, lo=0.0)
    n = integer(p, "n" + suffix, 2)
    return m, s, n


# ------------------------------------------------------------------ hypothesis_test

_HT_KINDS = {
    "z_mean": {"x", "mean", "sd", "n", "sigma", "mu0"},
    "t_one_sample": {"x", "mean", "sd", "n", "mu0"},
    "t_two_sample": {"x", "y", "mean1", "sd1", "n1", "mean2", "sd2", "n2", "equal_var", "delta0"},
    "t_paired": {"x", "y", "delta0"},
    "proportion": {"successes", "n", "p0"},
    "two_proportions": {"successes1", "n1", "successes2", "n2"},
    "variance": {"x", "sd", "n", "sigma0"},
    "two_variances": {"x", "y", "sd1", "n1", "sd2", "n2"},
    "mann_whitney": {"x", "y"},
    "wilcoxon": {"x", "y", "delta0"},
}


@op("hypothesis_test", set().union(*_HT_KINDS.values()) | {"kind", "alternative", "alpha"})
def _hypothesis(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", tuple(_HT_KINDS))
    only(p, kind, _HT_KINDS[kind] | {"alternative", "alpha"}, "kind")
    alt = choice(p, "alternative", _ALT, "two-sided")
    alpha = _alpha(p)
    out: dict[str, Any] = {"kind": kind, "alternative": alt}
    dist: Any
    df: Any = None
    if kind in ("z_mean", "t_one_sample"):
        if kind == "z_mean" and p.get("x") is None:
            m, s, n = _f(p, "mean"), 0.0, integer(p, "n")
        else:
            m, s, n = _summary(p, "x")
        mu0 = _f(p, "mu0", default=0.0)
        if kind == "z_mean":
            sigma = _f(p, "sigma", lo=0.0)
            stat, dist, df = (m - mu0) / (sigma / math.sqrt(n)), stats.norm, None
            ctx.formula = "z = (x_mean - mu0) / (sigma / sqrt n)"
        else:
            stat, df = (m - mu0) / (s / math.sqrt(n)), n - 1
            dist = stats.t(df)
            ctx.formula = "t = (x_mean - mu0) / (s / sqrt n), df = n - 1"
        out |= {"mean": m, "n": n}
    elif kind == "t_two_sample":
        m1, s1, n1 = _summary(p, "x", "1")
        m2, s2, n2 = _summary(p, "y", "2")
        d0 = _f(p, "delta0", default=0.0)
        eq = p.get("equal_var", False)
        if not isinstance(eq, bool):
            raise _bad("params.equal_var: true (pooled) or false (Welch, default).")
        if eq:
            sp2 = ((n1 - 1) * s1**2 + (n2 - 1) * s2**2) / (n1 + n2 - 2)
            se, df = math.sqrt(sp2 * (1 / n1 + 1 / n2)), float(n1 + n2 - 2)
            ctx.formula = "pooled: sp^2 = ((n1-1) s1^2 + (n2-1) s2^2) / (n1+n2-2), t = (m1 - m2 - d0) / (sp sqrt(1/n1 + 1/n2))"
        else:
            v1, v2 = s1**2 / n1, s2**2 / n2
            se = math.sqrt(v1 + v2)
            df = (v1 + v2) ** 2 / (v1**2 / (n1 - 1) + v2**2 / (n2 - 1))
            ctx.formula = (
                "Welch: t = (m1 - m2 - d0) / sqrt(s1^2/n1 + s2^2/n2), Welch-Satterthwaite df"
            )
        stat, dist = (m1 - m2 - d0) / se, stats.t(df)
        out |= {"mean1": m1, "mean2": m2, "difference": m1 - m2}
    elif kind == "t_paired":
        x, y = _data(p, "x"), _data(p, "y")
        if x.size != y.size:
            raise _bad("params.x and params.y must have the same length (pairs).")
        d = x - y
        d0 = _f(p, "delta0", default=0.0)
        n = d.size
        sd = float(np.std(d, ddof=1))
        stat, df = (float(np.mean(d)) - d0) / (sd / math.sqrt(n)), n - 1
        dist = stats.t(df)
        out |= {"mean_difference": float(np.mean(d)), "n": n}
        ctx.formula = "paired: t = (d_mean - d0) / (s_d / sqrt n), df = n - 1"
    elif kind == "proportion":
        n = integer(p, "n")
        k = integer(p, "successes", 0)
        if k > n:
            raise _bad("params.successes cannot exceed n.")
        p0 = _f(p, "p0", lo=0.0, hi=1.0, default=0.5)
        stat, dist = (k / n - p0) / math.sqrt(p0 * (1 - p0) / n), stats.norm
        out |= {
            "p_hat": k / n,
            "exact_binomial_p_value": float(stats.binomtest(k, n, p0, alternative=alt).pvalue),
        }
        ctx.formula = "z = (p_hat - p0) / sqrt(p0 (1 - p0) / n); exact binomial p-value also given"
        if min(n * p0, n * (1 - p0)) < 10:
            ctx.warn(
                "n p0 or n (1 - p0) below 10: the normal approximation is poor, use exact_binomial_p_value."
            )
    elif kind == "two_proportions":
        n1, n2 = integer(p, "n1"), integer(p, "n2")
        k1, k2 = integer(p, "successes1", 0), integer(p, "successes2", 0)
        if k1 > n1 or k2 > n2:
            raise _bad("successes cannot exceed n.")
        pp = (k1 + k2) / (n1 + n2)
        se = math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
        if se == 0:
            raise _bad("The pooled proportion is 0 or 1: the test is not defined.")
        stat, dist = (k1 / n1 - k2 / n2) / se, stats.norm
        out |= {"p1": k1 / n1, "p2": k2 / n2, "pooled": pp}
        ctx.formula = "z = (p1 - p2) / sqrt(p (1 - p) (1/n1 + 1/n2)), p pooled"
    elif kind == "variance":
        _, s, n = (
            _summary(p, "x")
            if p.get("x") is not None
            else (0.0, _f(p, "sd", lo=0.0), integer(p, "n", 2))
        )
        s0 = _f(p, "sigma0", lo=0.0)
        stat, df = (n - 1) * s**2 / s0**2, n - 1
        dist = stats.chi2(df)
        out |= {"variance": s**2}
        ctx.formula = "chi2 = (n - 1) s^2 / sigma0^2, df = n - 1"
    elif kind == "two_variances":
        if p.get("x") is not None:
            x, y = _data(p, "x"), _data(p, "y")
            s1, n1, s2, n2 = float(np.std(x, ddof=1)), x.size, float(np.std(y, ddof=1)), y.size
        else:
            s1, n1, s2, n2 = (
                _f(p, "sd1", lo=0.0),
                integer(p, "n1", 2),
                _f(p, "sd2", lo=0.0),
                integer(p, "n2", 2),
            )
        stat = s1**2 / s2**2
        dist, df = stats.f(n1 - 1, n2 - 1), [n1 - 1, n2 - 1]
        ctx.formula = "F = s1^2 / s2^2, df = (n1 - 1, n2 - 1)"
    elif kind == "mann_whitney":
        x, y = _data(p, "x", 1), _data(p, "y", 1)
        r: Any = stats.mannwhitneyu(x, y, alternative=alt, method="auto")
        out |= {
            "statistic": float(r.statistic),
            "p_value": float(r.pvalue),
            "reject": bool(r.pvalue < alpha),
        }
        ctx.formula = "Mann-Whitney U of x (exact distribution for small samples without ties, else normal with tie correction)"
        return _finish(out, ctx, alpha)
    else:
        x = _data(p, "x", 1)
        d = x - _data(p, "y", 1) if p.get("y") is not None else x - _f(p, "delta0", default=0.0)
        if p.get("y") is not None and p.get("delta0") is not None:
            d = d - _f(p, "delta0")
        if np.all(d == 0):
            raise _bad("Every difference is 0: the signed-rank test is not defined.")
        rw: Any = stats.wilcoxon(d, alternative=alt)
        out |= {
            "statistic": float(rw.statistic),
            "p_value": float(rw.pvalue),
            "reject": bool(rw.pvalue < alpha),
        }
        ctx.formula = (
            "Wilcoxon signed-rank on the differences (zeros dropped); exact for small samples"
        )
        return _finish(out, ctx, alpha)
    pv = _p_value(float(dist.cdf(stat)), float(dist.sf(stat)), alt)
    if alt == "two-sided":
        if kind in ("variance", "two_variances"):
            crit: Any = [float(dist.ppf(alpha / 2)), float(dist.ppf(1 - alpha / 2))]
        else:
            crit = float(dist.ppf(1 - alpha / 2))
    else:
        crit = float(dist.ppf(alpha)) if alt == "less" else float(dist.ppf(1 - alpha))
    out |= {
        "statistic": float(stat),
        "df": df,
        "p_value": pv,
        "critical_value": crit,
        "reject": pv < alpha,
    }
    return _finish(out, ctx, alpha)


def _finish(out: dict[str, Any], ctx: Ctx, alpha: float) -> dict[str, Any]:
    out["alpha"] = alpha
    ctx.formatted = f"p = {fmt_sig(out['p_value'], 6)}: {'reject' if out['reject'] else 'do not reject'} H0 at alpha = {alpha}."
    return out


# ------------------------------------------------------------------ confidence_interval

_CI_KINDS = {
    "mean": {"x", "mean", "sd", "n", "sigma"},
    "proportion": {"successes", "n", "method"},
    "variance": {"x", "sd", "n"},
    "mean_difference": {"x", "y", "mean1", "sd1", "n1", "mean2", "sd2", "n2", "equal_var"},
}


@op("confidence_interval", set().union(*_CI_KINDS.values()) | {"kind", "confidence"})
def _ci(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", tuple(_CI_KINDS))
    only(p, kind, _CI_KINDS[kind] | {"confidence"}, "kind")
    conf = _f(p, "confidence", lo=0.0, hi=1.0, default=0.95)
    a = 1 - conf
    out: dict[str, Any] = {"kind": kind, "confidence": conf}
    if kind == "mean":
        m, s, n = _summary(p, "x")
        if p.get("sigma") is not None:
            sig = _f(p, "sigma", lo=0.0)
            half = float(stats.norm.ppf(1 - a / 2)) * sig / math.sqrt(n)
            ctx.formula = "x_mean +- z(1 - a/2) sigma / sqrt n"
        else:
            half = float(stats.t.ppf(1 - a / 2, n - 1)) * s / math.sqrt(n)
            ctx.formula = "x_mean +- t(1 - a/2, n - 1) s / sqrt n"
        out |= {"estimate": m, "lower": m - half, "upper": m + half, "margin": half}
    elif kind == "proportion":
        n, k = integer(p, "n"), integer(p, "successes", 0)
        if k > n:
            raise _bad("params.successes cannot exceed n.")
        method = choice(p, "method", ("wilson", "wald", "clopper_pearson"), "wilson")
        ph, z = k / n, float(stats.norm.ppf(1 - a / 2))
        if method == "wald":
            h = z * math.sqrt(ph * (1 - ph) / n)
            lo, hi = max(0.0, ph - h), min(1.0, ph + h)
            ctx.formula = "Wald: p_hat +- z sqrt(p_hat (1 - p_hat) / n), clipped to [0, 1]"
        elif method == "wilson":
            c = ph + z * z / (2 * n)
            h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))
            d = 1 + z * z / n
            lo, hi = (c - h) / d, (c + h) / d
            ctx.formula = (
                "Wilson: (p_hat + z^2/2n +- z sqrt(p_hat(1-p_hat)/n + z^2/4n^2)) / (1 + z^2/n)"
            )
        else:
            lo = float(stats.beta.ppf(a / 2, k, n - k + 1)) if k > 0 else 0.0
            hi = float(stats.beta.ppf(1 - a / 2, k + 1, n - k)) if k < n else 1.0
            ctx.formula = "Clopper-Pearson: beta quantiles B(a/2; k, n-k+1) and B(1-a/2; k+1, n-k)"
        out |= {"estimate": ph, "lower": lo, "upper": hi, "method": method}
    elif kind == "variance":
        _, s, n = (
            _summary(p, "x")
            if p.get("x") is not None
            else (0.0, _f(p, "sd", lo=0.0), integer(p, "n", 2))
        )
        df = n - 1
        lo = df * s**2 / float(stats.chi2.ppf(1 - a / 2, df))
        hi = df * s**2 / float(stats.chi2.ppf(a / 2, df))
        out |= {
            "estimate": s**2,
            "lower": lo,
            "upper": hi,
            "sd_lower": math.sqrt(lo),
            "sd_upper": math.sqrt(hi),
        }
        ctx.formula = "(n-1) s^2 / chi2(1-a/2, n-1) <= sigma^2 <= (n-1) s^2 / chi2(a/2, n-1)"
    else:
        m1, s1, n1 = _summary(p, "x", "1")
        m2, s2, n2 = _summary(p, "y", "2")
        if p.get("equal_var", False) is True:
            sp2 = ((n1 - 1) * s1**2 + (n2 - 1) * s2**2) / (n1 + n2 - 2)
            se, df = math.sqrt(sp2 * (1 / n1 + 1 / n2)), float(n1 + n2 - 2)
        else:
            v1, v2 = s1**2 / n1, s2**2 / n2
            se, df = math.sqrt(v1 + v2), (v1 + v2) ** 2 / (v1**2 / (n1 - 1) + v2**2 / (n2 - 1))
        half = float(stats.t.ppf(1 - a / 2, df)) * se
        out |= {"estimate": m1 - m2, "lower": m1 - m2 - half, "upper": m1 - m2 + half, "df": df}
        ctx.formula = "(m1 - m2) +- t(1 - a/2, df) se; Welch df unless equal_var"
    ctx.formatted = f"{round(conf * 100, 6)} % interval [{fmt_sig(out['lower'], 6)}, {fmt_sig(out['upper'], 6)}]."
    return out


# ------------------------------------------------------------------ regression


@op("regression", ("x", "y", "x0", "confidence", "intercept"))
def _regression(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    y = _data(p, "y", 3)
    raw = p.get("x")
    if isinstance(raw, list) and raw and all(_isnum(v) for v in raw):
        xm = np.array(raw, dtype=float).reshape(-1, 1)
    elif (
        isinstance(raw, list)
        and raw
        and all(isinstance(r, list) and r and all(_isnum(v) for v in r) for r in raw)
    ):
        if len({len(r) for r in raw}) != 1:
            raise _bad("params.x: every row must have the same number of predictors.")
        xm = np.array(raw, dtype=float)
    else:
        raise _bad(
            "params.x: a list of numbers (one predictor) or a list of rows (several).",
            '{"x": [1, 2, 3], "y": [2, 4, 7]}',
        )
    if xm.shape[0] != y.size:
        raise _bad("params.x and params.y must have the same number of observations.")
    icpt = p.get("intercept", True)
    if not isinstance(icpt, bool):
        raise _bad("params.intercept: true (default) or false.")
    conf = _f(p, "confidence", lo=0.0, hi=1.0, default=0.95)
    design = np.hstack([np.ones((y.size, 1)), xm]) if icpt else xm
    n, k = design.shape
    if n <= k:
        raise _bad(f"{n} observations for {k} coefficients: at least {k + 1} are needed.")
    if np.linalg.matrix_rank(design) < k:
        raise _bad("The predictors are collinear (the design matrix is not of full rank).")
    beta, *_ = np.linalg.lstsq(design, y, rcond=None)
    fit = design @ beta
    res = y - fit
    sse = float(res @ res)
    df = n - k
    s2 = sse / df
    xtx_inv = np.linalg.inv(design.T @ design)
    se = np.sqrt(np.diag(xtx_inv) * s2)
    tval = beta / se
    pval = 2 * stats.t.sf(np.abs(tval), df)
    tq = float(stats.t.ppf(1 - (1 - conf) / 2, df))
    sst = float(np.sum((y - y.mean()) ** 2)) if icpt else float(y @ y)
    r2 = 1 - sse / sst
    q = k - 1 if icpt else k
    out: dict[str, Any] = {
        "coefficients": beta.tolist(),
        "std_errors": se.tolist(),
        "t_values": tval.tolist(),
        "p_values": pval.tolist(),
        "ci_lower": (beta - tq * se).tolist(),
        "ci_upper": (beta + tq * se).tolist(),
        "r_squared": r2,
        "adj_r_squared": 1 - (1 - r2) * (n - (1 if icpt else 0)) / df,
        "residual_se": math.sqrt(s2),
        "df_residual": df,
        "residuals": res.tolist(),
    }
    if q > 0:
        fstat = ((sst - sse) / q) / s2
        out |= {"f_statistic": fstat, "f_p_value": float(stats.f.sf(fstat, q, df))}
    if p.get("x0") is not None:
        x0 = p["x0"]
        x0v = (
            np.array([x0] if _isnum(x0) else x0, dtype=float)
            if (_isnum(x0) or isinstance(x0, list))
            else None
        )
        if x0v is None or x0v.size != xm.shape[1] or not np.all(np.isfinite(x0v)):
            raise _bad(f"params.x0: {xm.shape[1]} predictor value(s).")
        row = np.concatenate([[1.0], x0v]) if icpt else x0v
        yhat = float(row @ beta)
        lev = float(row @ xtx_inv @ row)
        hm, hp = tq * math.sqrt(s2 * lev), tq * math.sqrt(s2 * (1 + lev))
        out |= {
            "prediction": yhat,
            "mean_ci": [yhat - hm, yhat + hm],
            "prediction_interval": [yhat - hp, yhat + hp],
        }
    ctx.formula = (
        "least squares b = (X^T X)^-1 X^T y; s^2 = SSE / (n - k); se(b) = sqrt(diag((X^T X)^-1) s^2); "
        "R^2 = 1 - SSE / SST; F = (SSR / q) / s^2; at x0: y +- t sqrt(s^2 x0^T (X^T X)^-1 x0) (mean), "
        "sqrt(s^2 (1 + ...)) (new value)"
    )
    # D140: a model read the bare list as slope, intercept
    names = (["intercept"] if icpt else []) + (
        ["slope"] if xm.shape[1] == 1 else [f"slope of x{i + 1}" for i in range(xm.shape[1])]
    )
    out["coefficient_names"] = names
    listed = ", ".join(f"{a} = {fmt_sig(float(b), 8)}" for a, b in zip(names, beta, strict=True))
    ctx.formatted = f"{listed}; R^2 = {fmt_sig(r2, 6)}, {n} observations."
    return out


# ------------------------------------------------------------------ anova


@op("anova", ("groups", "alpha", "tukey"))
def _anova(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    g = p.get("groups")
    if not isinstance(g, list) or len(g) < 2:
        raise _bad(
            "params.groups: a list of at least 2 groups, each a list of numbers.",
            '{"groups": [[1, 2], [3, 4]]}',
        )
    groups = [_data({"g": x}, "g", 1) for x in g]
    alpha = _alpha(p)
    n = sum(x.size for x in groups)
    a = len(groups)
    if n <= a:
        raise _bad("More observations than groups are needed.")
    grand = float(np.concatenate(groups).mean())
    ssb = float(sum(x.size * (x.mean() - grand) ** 2 for x in groups))
    ssw = float(sum(((x - x.mean()) ** 2).sum() for x in groups))
    dfb, dfw = a - 1, n - a
    msb, msw = ssb / dfb, ssw / dfw
    if msw == 0:
        raise _bad("Every group has zero variance: F is not defined.")
    fstat = msb / msw
    pv = float(stats.f.sf(fstat, dfb, dfw))
    out: dict[str, Any] = {
        "ss_between": ssb,
        "ss_within": ssw,
        "ss_total": ssb + ssw,
        "df_between": dfb,
        "df_within": dfw,
        "ms_between": msb,
        "ms_within": msw,
        "f_statistic": fstat,
        "p_value": pv,
        "critical_value": float(stats.f.ppf(1 - alpha, dfb, dfw)),
        "reject": pv < alpha,
        "eta_squared": ssb / (ssb + ssw),
        "group_means": [float(x.mean()) for x in groups],
        "alpha": alpha,
    }
    tk = p.get("tukey", False)
    if not isinstance(tk, bool):
        raise _bad("params.tukey: true or false.")
    if tk:
        pairs = []
        for i in range(a):
            for j in range(i + 1, a):
                d = float(groups[i].mean() - groups[j].mean())
                se = math.sqrt(msw / 2 * (1 / groups[i].size + 1 / groups[j].size))
                qv = abs(d) / se
                pq = float(stats.studentized_range.sf(qv, a, dfw))
                pairs.append(
                    {
                        "groups": [i + 1, j + 1],
                        "difference": d,
                        "q": qv,
                        "p_value": pq,
                        "reject": pq < alpha,
                    }
                )
        out["tukey"] = pairs
    ctx.formula = (
        "one-way ANOVA: SSB = sum n_i (m_i - m)^2, SSW = sum (x - m_i)^2, F = (SSB / (a-1)) / (SSW / (N-a)); "
        "Tukey-Kramer q = |m_i - m_j| / sqrt(MSW / 2 (1/n_i + 1/n_j)), studentized range (a, N - a)"
    )
    ctx.formatted = f"F = {fmt_sig(fstat, 6)}, p = {fmt_sig(pv, 6)}."
    return out


# ------------------------------------------------------------------ chi_square


@op("chi_square", ("table", "observed", "expected", "probabilities", "yates", "alpha"))
def _chi_square(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    alpha = _alpha(p)
    if p.get("table") is not None:
        t = p["table"]
        if (
            not isinstance(t, list)
            or len(t) < 2
            or not all(
                isinstance(r, list) and len(r) >= 2 and all(_isnum(v) and v >= 0 for v in r)
                for r in t
            )
            or len({len(r) for r in t}) != 1
        ):
            raise _bad(
                "params.table: contingency table, at least 2 x 2 counts >= 0.",
                '{"table": [[10, 20], [30, 40]]}',
            )
        obs = np.array(t, dtype=float)
        rows, cols = obs.sum(axis=1), obs.sum(axis=0)
        if np.any(rows == 0) or np.any(cols == 0):
            raise _bad("A row or a column of the table sums to 0.")
        total = obs.sum()
        exp = np.outer(rows, cols) / total
        df = (obs.shape[0] - 1) * (obs.shape[1] - 1)
        yates = p.get("yates", obs.shape == (2, 2))
        if not isinstance(yates, bool):
            raise _bad("params.yates: true or false.")
        diff = np.abs(obs - exp)
        if yates and obs.shape == (2, 2):
            diff = np.maximum(diff - 0.5, 0.0)
        stat = float((diff**2 / exp).sum())
        pv = float(stats.chi2.sf(stat, df))
        k = min(obs.shape) - 1
        out: dict[str, Any] = {
            "statistic": stat,
            "df": df,
            "p_value": pv,
            "expected": exp.tolist(),
            "cramers_v": math.sqrt(float((np.abs(obs - exp) ** 2 / exp).sum()) / (total * k)),
            "yates": bool(yates and obs.shape == (2, 2)),
        }
        ctx.formula = (
            "independence: E = row total x column total / N, chi2 = sum (|O - E| - c)^2 / E, c = 0.5 "
            "with Yates (2 x 2), df = (r-1)(c-1); V = sqrt(chi2 / (N (min(r,c) - 1)))"
        )
    else:
        o = _data(p, "observed", 2)
        if np.any(o < 0):
            raise _bad("params.observed: counts >= 0.")
        if p.get("expected") is not None:
            e = _data(p, "expected", 2)
        elif p.get("probabilities") is not None:
            pr = _data(p, "probabilities", 2)
            if abs(pr.sum() - 1) > 1e-9:
                raise _bad("params.probabilities must sum to 1.")
            e = pr * o.sum()
        else:
            e = np.full(o.size, o.sum() / o.size)
        if e.size != o.size or np.any(e <= 0):
            raise _bad("expected: one value > 0 per observed count.")
        if abs(e.sum() - o.sum()) > 1e-9 * o.sum():
            raise _bad("The expected counts must have the same total as the observed ones.")
        stat = float(((o - e) ** 2 / e).sum())
        df = o.size - 1
        pv = float(stats.chi2.sf(stat, df))
        out = {"statistic": stat, "df": df, "p_value": pv, "expected": e.tolist()}
        exp = e
        ctx.formula = "goodness of fit: chi2 = sum (O - E)^2 / E, df = k - 1"
    if np.any(np.asarray(exp) < 5):
        ctx.warn("Some expected counts are below 5: the chi-square approximation is poor.")
    out |= {
        "critical_value": float(stats.chi2.ppf(1 - alpha, out["df"])),
        "reject": out["p_value"] < alpha,
        "alpha": alpha,
    }
    ctx.formatted = f"chi2 = {fmt_sig(out['statistic'], 6)}, p = {fmt_sig(out['p_value'], 6)}."
    return out


# ------------------------------------------------------------------ sample_size

_SS_KINDS = {
    "mean": {"sigma", "margin"},
    "proportion": {"p", "margin", "population"},
    "two_means": {"sigma", "delta", "power"},
    "two_proportions": {"p1", "p2", "power"},
}


@op(
    "sample_size", set().union(*_SS_KINDS.values()) | {"kind", "confidence", "alpha", "alternative"}
)
def _sample_size(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", tuple(_SS_KINDS))
    extra = {"confidence"} if kind in ("mean", "proportion") else {"alpha", "alternative"}
    only(p, kind, _SS_KINDS[kind] | extra, "kind")
    if kind in ("mean", "proportion"):
        conf = _f(p, "confidence", lo=0.0, hi=1.0, default=0.95)
        z = float(stats.norm.ppf(1 - (1 - conf) / 2))
        e = _f(p, "margin", lo=0.0)
        if kind == "mean":
            n0 = (z * _f(p, "sigma", lo=0.0) / e) ** 2
            ctx.formula = "n = (z sigma / E)^2, rounded up"
        else:
            pr = _f(p, "p", lo=0.0, hi=1.0, default=0.5)
            n0 = z * z * pr * (1 - pr) / e**2
            ctx.formula = (
                "n = z^2 p (1 - p) / E^2, rounded up; finite population: n / (1 + (n - 1) / N)"
            )
            if p.get("population") is not None:
                pop = integer(p, "population")
                n0 = n0 / (1 + (n0 - 1) / pop)
        n = math.ceil(n0 - 1e-9)
        out: dict[str, Any] = {"n": n, "n_exact": n0}
        ctx.formatted = f"n = {n}."
        return out
    alpha = _alpha(p)
    alt = choice(p, "alternative", ("two-sided", "one-sided"), "two-sided")
    power = _f(p, "power", lo=0.0, hi=1.0, default=0.8)
    za = float(stats.norm.ppf(1 - alpha / 2 if alt == "two-sided" else 1 - alpha))
    zb = float(stats.norm.ppf(power))
    if kind == "two_means":
        sig, dl = _f(p, "sigma", lo=0.0), _f(p, "delta", lo=0.0)
        n0 = 2 * ((za + zb) * sig / dl) ** 2
        ctx.formula = (
            "per group n = 2 ((z_a + z_b) sigma / delta)^2 (normal approximation), rounded up"
        )
    else:
        p1, p2 = _f(p, "p1", lo=0.0, hi=1.0), _f(p, "p2", lo=0.0, hi=1.0)
        if p1 == p2:
            raise _bad("params.p1 and params.p2 must differ.")
        pb = (p1 + p2) / 2
        n0 = (
            za * math.sqrt(2 * pb * (1 - pb)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
        ) ** 2 / (p1 - p2) ** 2
        ctx.formula = "per group n = (z_a sqrt(2 pb (1-pb)) + z_b sqrt(p1 (1-p1) + p2 (1-p2)))^2 / (p1 - p2)^2"
    n = math.ceil(n0 - 1e-9)
    out = {"n_per_group": n, "n_total": 2 * n, "n_exact": n0, "z_alpha": za, "z_beta": zb}
    ctx.formatted = f"{n} per group."
    return out


# ------------------------------------------------------------------ bayes_conjugate

_BY_KINDS = {
    "beta_binomial": {"a", "b", "successes", "n"},
    "normal_known_variance": {"mu0", "tau0", "sigma", "x", "mean", "n"},
    "gamma_poisson": {"a", "b", "counts", "total", "exposure"},
    "diagnostic_test": {"sensitivity", "specificity", "prevalence"},
}


@op("bayes_conjugate", set().union(*_BY_KINDS.values()) | {"kind", "credible"})
def _bayes(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", tuple(_BY_KINDS))
    only(p, kind, _BY_KINDS[kind] | {"credible"}, "kind")
    cr = _f(p, "credible", lo=0.0, hi=1.0, default=0.95)
    lo_q, hi_q = (1 - cr) / 2, 1 - (1 - cr) / 2
    if kind == "diagnostic_test":
        se, sp = _f(p, "sensitivity", lo=0.0, hi=1.0001), _f(p, "specificity", lo=0.0, hi=1.0001)
        if se > 1 or sp > 1:
            raise _bad("sensitivity and specificity are between 0 and 1.")
        pr = _f(p, "prevalence", lo=0.0, hi=1.0)
        pos = se * pr + (1 - sp) * (1 - pr)
        out: dict[str, Any] = {
            "p_positive": pos,
            "ppv": se * pr / pos if pos else None,
            "npv": sp * (1 - pr) / (1 - pos) if pos < 1 else None,
            "lr_positive": se / (1 - sp) if sp < 1 else None,
            "lr_negative": (1 - se) / sp if sp else None,
        }
        ctx.formula = "Bayes: PPV = Se P / (Se P + (1 - Sp)(1 - P)), NPV = Sp (1 - P) / (Sp (1 - P) + (1 - Se) P)"
        ctx.formatted = f"PPV = {fmt_sig(out['ppv'] or 0, 6)}, NPV = {fmt_sig(out['npv'] or 0, 6)}."
        return out
    post: Any
    if kind == "beta_binomial":
        a, b = _f(p, "a", lo=0.0, default=1.0), _f(p, "b", lo=0.0, default=1.0)
        n, k = integer(p, "n"), integer(p, "successes", 0)
        if k > n:
            raise _bad("params.successes cannot exceed n.")
        pa, pb = a + k, b + n - k
        post = stats.beta(pa, pb)
        out = {
            "posterior": {"a": pa, "b": pb},
            "mode": (pa - 1) / (pa + pb - 2) if pa > 1 and pb > 1 else None,
        }
        ctx.formula = "Beta(a, b) prior, k of n: posterior Beta(a + k, b + n - k)"
    elif kind == "normal_known_variance":
        mu0, tau0, sig = _f(p, "mu0", default=0.0), _f(p, "tau0", lo=0.0), _f(p, "sigma", lo=0.0)
        if p.get("x") is not None:
            x = _data(p, "x", 1)
            xb, n = float(x.mean()), x.size
        else:
            xb, n = _f(p, "mean"), integer(p, "n")
        prec = 1 / tau0**2 + n / sig**2
        mu = (mu0 / tau0**2 + n * xb / sig**2) / prec
        post = stats.norm(mu, 1 / math.sqrt(prec))
        out = {"posterior": {"mean": mu, "sd": 1 / math.sqrt(prec)}, "mode": mu}
        ctx.formula = "N(mu0, tau0^2) prior, sigma known: precision 1/tau0^2 + n/sigma^2, mean weighted by precisions"
    else:
        a, b = _f(p, "a", lo=0.0, default=1.0), _f(p, "b", lo=0.0, default=1.0)
        if p.get("counts") is not None:
            c = _data(p, "counts", 1)
            if np.any(c < 0) or not np.all(c == np.round(c)):
                raise _bad("params.counts: integers >= 0.")
            tot, ex = float(c.sum()), float(c.size)
        else:
            tot, ex = _f(p, "total", lo=-1e-300), _f(p, "exposure", lo=0.0)
        pa, pb = a + tot, b + ex
        post = stats.gamma(pa, scale=1 / pb)
        out = {"posterior": {"a": pa, "b": pb}, "mode": (pa - 1) / pb if pa >= 1 else 0.0}
        ctx.formula = (
            "Gamma(a, rate b) prior, Poisson counts: posterior Gamma(a + sum x, b + exposure)"
        )
    out |= {
        "posterior_mean": float(post.mean()),
        "posterior_sd": float(post.std()),
        "credible_interval": [float(post.ppf(lo_q)), float(post.ppf(hi_q))],
        "credible": cr,
    }
    ctx.formatted = f"posterior mean {fmt_sig(out['posterior_mean'], 6)}."
    return out


# ------------------------------------------------------------------ correlation


@op("correlation", ("x", "y", "method", "confidence", "alternative"))
def _correlation(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x, y = _data(p, "x", 3), _data(p, "y", 3)
    if x.size != y.size:
        raise _bad("params.x and params.y must have the same length.")
    if np.all(x == x[0]) or np.all(y == y[0]):
        raise _bad("A constant variable has no correlation.")
    method = choice(p, "method", ("pearson", "spearman", "kendall"), "pearson")
    alt = choice(p, "alternative", _ALT, "two-sided")
    conf = _f(p, "confidence", lo=0.0, hi=1.0, default=0.95)
    n = x.size
    out: dict[str, Any] = {"method": method, "n": n}
    if method == "kendall":
        rk: Any = stats.kendalltau(x, y, alternative=alt)
        out |= {"r": float(rk.statistic), "p_value": float(rk.pvalue)}
        ctx.formula = "Kendall tau-b (ties corrected), scipy kendalltau"
        ctx.formatted = f"tau = {fmt_sig(out['r'], 6)}."
        return out
    xr, yr = (stats.rankdata(x), stats.rankdata(y)) if method == "spearman" else (x, y)
    xc, yc = xr - xr.mean(), yr - yr.mean()
    r = float(xc @ yc / math.sqrt(float(xc @ xc) * float(yc @ yc)))
    r = max(-1.0, min(1.0, r))
    out["r"] = r
    if n > 2 and abs(r) < 1:
        t = r * math.sqrt((n - 2) / (1 - r * r))
        out |= {
            "t_statistic": t,
            "p_value": _p_value(float(stats.t.cdf(t, n - 2)), float(stats.t.sf(t, n - 2)), alt),
        }
    else:
        out["p_value"] = 0.0
    if n > 3 and abs(r) < 1:
        zq = float(stats.norm.ppf(1 - (1 - conf) / 2))
        z = math.atanh(r)
        h = zq / math.sqrt(n - 3)
        out["ci"] = [math.tanh(z - h), math.tanh(z + h)]
    out["r_squared"] = r * r
    ctx.formula = (
        f"{'Spearman: Pearson r of the ranks (average ranks for ties); ' if method == 'spearman' else ''}"
        "r = sum (x - mx)(y - my) / sqrt(sum (x - mx)^2 sum (y - my)^2); t = r sqrt((n-2)/(1-r^2)), df n - 2; "
        "Fisher interval tanh(atanh r +- z / sqrt(n - 3))"
    )
    ctx.formatted = f"r = {fmt_sig(r, 6)}."
    return out
