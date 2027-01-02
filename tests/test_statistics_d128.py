"""Statistical inference, level 19 (D128).

Expected values come from methods independent of the code's formulas:
- scipy.stats tests on the raw data (ttest_1samp, ttest_ind, ttest_rel, binomtest, chi2_contingency,
  chisquare, f_oneway, tukey_hsd, pearsonr, spearmanr, levene-free F by hand on simulated data);
- binomtest().proportion_ci for the Wilson and Clopper-Pearson intervals;
- numpy lstsq and scipy linregress for the regression; the textbook rule n = 385 for a 5 % margin;
- Monte Carlo coverage of the t interval and power of the two-sample z test;
- grid integration of prior x likelihood for the conjugate posteriors.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy import stats
from scipy.integrate import trapezoid

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok

RNG = np.random.default_rng(19)
X = RNG.normal(10.0, 2.0, 25).round(3).tolist()
Y = RNG.normal(11.2, 3.0, 31).round(3).tolist()


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_drawer_and_level_19() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "statistics")
    assert d.parent == "eng_calc" and len(d.ops) >= 10
    assert next(x for x in levels.LEVELS if x.number == 19).tools == ("statistics", "shapes_tests")


@pytest.mark.parametrize("alt", ["two-sided", "less", "greater"])
def test_t_tests_match_scipy(alt: str) -> None:
    r = run("hypothesis_test", kind="t_one_sample", x=X, mu0=10.5, alternative=alt)
    ref = stats.ttest_1samp(X, 10.5, alternative=alt)
    assert r["statistic"] == pytest.approx(ref.statistic, rel=1e-12)
    assert r["p_value"] == pytest.approx(ref.pvalue, rel=1e-10)
    for eq in (True, False):
        r2 = run("hypothesis_test", kind="t_two_sample", x=X, y=Y, equal_var=eq, alternative=alt)
        ref2 = stats.ttest_ind(X, Y, equal_var=eq, alternative=alt)
        assert r2["statistic"] == pytest.approx(ref2.statistic, rel=1e-12)
        assert r2["p_value"] == pytest.approx(ref2.pvalue, rel=1e-9)
    y25 = Y[:25]
    r3 = run("hypothesis_test", kind="t_paired", x=X, y=y25, alternative=alt)
    ref3 = stats.ttest_rel(X, y25, alternative=alt)
    assert r3["p_value"] == pytest.approx(ref3.pvalue, rel=1e-10)


def test_summary_statistics_equal_raw_data_and_z_test() -> None:
    m, s = float(np.mean(X)), float(np.std(X, ddof=1))
    a = run("hypothesis_test", kind="t_one_sample", x=X, mu0=9)
    b = run("hypothesis_test", kind="t_one_sample", mean=m, sd=s, n=25, mu0=9)
    assert a["p_value"] == pytest.approx(b["p_value"], rel=1e-12)
    z = run("hypothesis_test", kind="z_mean", mean=10.4, n=36, sigma=1.2, mu0=10)
    assert z["statistic"] == pytest.approx(2.0)
    assert z["p_value"] == pytest.approx(2 * stats.norm.sf(2.0), rel=1e-12)
    assert z["critical_value"] == pytest.approx(1.959963984540054)
    assert z["reject"] is True


def test_proportion_and_variance_tests() -> None:
    r = run("hypothesis_test", kind="proportion", successes=60, n=100, p0=0.5)
    assert r["statistic"] == pytest.approx(2.0)
    assert r["exact_binomial_p_value"] == pytest.approx(stats.binomtest(60, 100, 0.5).pvalue)
    two = run(
        "hypothesis_test", kind="two_proportions", successes1=45, n1=100, successes2=30, n2=100
    )
    obs = np.array([[45, 55], [30, 70]])
    chi = stats.chi2_contingency(obs, correction=False)
    assert two["statistic"] ** 2 == pytest.approx(chi.statistic, rel=1e-12)
    assert two["p_value"] == pytest.approx(chi.pvalue, rel=1e-10)
    v = run("hypothesis_test", kind="variance", x=X, sigma0=2.5)
    s2 = float(np.var(X, ddof=1))
    assert v["statistic"] == pytest.approx(24 * s2 / 6.25)
    assert v["p_value"] == pytest.approx(
        2 * min(stats.chi2.cdf(v["statistic"], 24), stats.chi2.sf(v["statistic"], 24))
    )
    f = run("hypothesis_test", kind="two_variances", x=X, y=Y)
    assert f["statistic"] == pytest.approx(s2 / float(np.var(Y, ddof=1)))
    assert f["df"] == [24, 30]


def test_rank_tests_against_brute_force_permutations() -> None:
    x, y = [1.1, 2.3, 3.0, 4.7], [2.0, 5.1, 6.2, 7.4, 8.0]
    r = run("hypothesis_test", kind="mann_whitney", x=x, y=y)
    # exact permutation distribution of U
    from itertools import combinations

    allv = x + y
    u_obs = sum(1 for a in x for b in y if a > b)
    us = []
    for idx in combinations(range(9), 4):
        xs = [allv[i] for i in idx]
        ys = [allv[i] for i in range(9) if i not in idx]
        us.append(sum(1 for a in xs for b in ys if a > b))
    us = np.array(us)
    pv = 2 * min(np.mean(us <= u_obs), np.mean(us >= u_obs))
    assert r["statistic"] == u_obs and r["p_value"] == pytest.approx(min(1.0, pv))
    d = [0.5, -1.2, 2.2, 3.1, 1.7, 0.9]
    w = run("hypothesis_test", kind="wilcoxon", x=d)
    ranks = stats.rankdata(np.abs(d))
    tplus = []
    for signs in range(64):
        tplus.append(sum(rk for k, rk in enumerate(ranks) if signs >> k & 1))
    t_obs = sum(rk for rk, v in zip(ranks, d, strict=True) if v > 0)
    tp = np.array(tplus)
    assert w["p_value"] == pytest.approx(2 * min(np.mean(tp <= t_obs), np.mean(tp >= t_obs)))


def test_confidence_intervals() -> None:
    w = run("confidence_interval", kind="proportion", successes=7, n=40)
    ref = stats.binomtest(7, 40).proportion_ci(0.95, method="wilson")
    assert [w["lower"], w["upper"]] == pytest.approx([ref.low, ref.high], rel=1e-12)
    cp = run("confidence_interval", kind="proportion", successes=7, n=40, method="clopper_pearson")
    ref = stats.binomtest(7, 40).proportion_ci(0.95, method="exact")
    assert [cp["lower"], cp["upper"]] == pytest.approx([ref.low, ref.high], rel=1e-10)
    edge = run(
        "confidence_interval", kind="proportion", successes=0, n=20, method="clopper_pearson"
    )
    assert edge["lower"] == 0.0 and edge["upper"] == pytest.approx(1 - 0.025 ** (1 / 20))
    m = run("confidence_interval", kind="mean", x=X, confidence=0.99)
    lo, hi = stats.t.interval(0.99, 24, loc=np.mean(X), scale=stats.sem(X))
    assert [m["lower"], m["upper"]] == pytest.approx([lo, hi], rel=1e-12)
    v = run("confidence_interval", kind="variance", sd=2.0, n=11)
    assert v["lower"] == pytest.approx(40 / stats.chi2.ppf(0.975, 10))
    d = run("confidence_interval", kind="mean_difference", x=X, y=Y)
    t = stats.ttest_ind(X, Y, equal_var=False).confidence_interval(0.95)
    assert [d["lower"], d["upper"]] == pytest.approx([t.low, t.high], rel=1e-10)


def test_t_interval_coverage_monte_carlo() -> None:
    rng = np.random.default_rng(7)
    hits = 0
    for _ in range(2000):
        x = rng.normal(3.0, 1.5, 8).tolist()
        r = run("confidence_interval", kind="mean", x=x, confidence=0.9)
        hits += r["lower"] <= 3.0 <= r["upper"]
    assert abs(hits / 2000 - 0.9) < 0.02  # 3 standard errors of a proportion at n = 2000


def test_regression_simple_and_multiple() -> None:
    x = np.arange(1.0, 13.0)
    y = 2.5 + 0.8 * x + RNG.normal(0, 0.6, x.size)
    r = run("regression", x=x.tolist(), y=y.tolist(), x0=6.5)
    lr = stats.linregress(x, y)
    assert r["coefficients"] == pytest.approx([lr.intercept, lr.slope], rel=1e-12)
    assert r["std_errors"][1] == pytest.approx(lr.stderr, rel=1e-10)
    assert r["std_errors"][0] == pytest.approx(lr.intercept_stderr, rel=1e-10)
    assert r["r_squared"] == pytest.approx(lr.rvalue**2, rel=1e-12)
    assert r["p_values"][1] == pytest.approx(lr.pvalue, rel=1e-8)
    assert r["f_statistic"] == pytest.approx((lr.slope / lr.stderr) ** 2, rel=1e-10)
    # prediction interval by the textbook formula with Sxx
    n, s = x.size, r["residual_se"]
    sxx = float(((x - x.mean()) ** 2).sum())
    half = stats.t.ppf(0.975, n - 2) * s * math.sqrt(1 + 1 / n + (6.5 - x.mean()) ** 2 / sxx)
    assert r["prediction_interval"] == pytest.approx(
        [r["prediction"] - half, r["prediction"] + half], rel=1e-12
    )
    xm = RNG.normal(size=(30, 3))
    ym = xm @ [1.0, -2.0, 0.5] + 4 + RNG.normal(0, 0.3, 30)
    rm = run("regression", x=xm.tolist(), y=ym.tolist())
    beta, *_ = np.linalg.lstsq(np.hstack([np.ones((30, 1)), xm]), ym, rcond=None)
    assert rm["coefficients"] == pytest.approx(beta.tolist(), rel=1e-10)
    assert rm["df_residual"] == 26
    assert "collinear" in bad("regression", x=[[1, 2], [2, 4], [3, 6], [4, 8]], y=[1, 2, 3, 5])


def test_anova_and_tukey() -> None:
    g = [RNG.normal(m, 1.0, k).round(3).tolist() for m, k in ((5, 6), (6.2, 8), (5.1, 7))]
    r = run("anova", groups=g, tukey=True)
    ref = stats.f_oneway(*g)
    assert r["f_statistic"] == pytest.approx(ref.statistic, rel=1e-12)
    assert r["p_value"] == pytest.approx(ref.pvalue, rel=1e-10)
    tk = stats.tukey_hsd(*g)
    for pair in r["tukey"]:
        i, j = pair["groups"]
        assert pair["p_value"] == pytest.approx(tk.pvalue[i - 1, j - 1], rel=1e-6, abs=1e-9)


def test_chi_square_independence_and_fit() -> None:
    t = [[20, 15, 25], [30, 35, 15]]
    r = run("chi_square", table=t)
    ref = stats.chi2_contingency(t)
    assert r["statistic"] == pytest.approx(ref.statistic, rel=1e-12)
    assert r["p_value"] == pytest.approx(ref.pvalue, rel=1e-10) and r["df"] == 2
    t2 = [[12, 5], [7, 14]]
    y = run("chi_square", table=t2)
    assert y["yates"] is True
    assert y["statistic"] == pytest.approx(
        stats.chi2_contingency(t2, correction=True).statistic, rel=1e-12
    )
    gof = run("chi_square", observed=[18, 22, 30, 30], probabilities=[0.25, 0.25, 0.25, 0.25])
    assert gof["p_value"] == pytest.approx(stats.chisquare([18, 22, 30, 30]).pvalue, rel=1e-12)


def test_sample_size() -> None:
    assert run("sample_size", kind="proportion", p=0.5, margin=0.05)["n"] == 385
    fin = run("sample_size", kind="proportion", p=0.5, margin=0.05, population=2000)
    assert fin["n"] == 323  # 384.15 / (1 + 383.15 / 2000) = 322.4
    assert run("sample_size", kind="mean", sigma=15, margin=3)["n"] == 97  # (1.96 * 5)^2 = 96.04
    tm = run("sample_size", kind="two_means", sigma=10, delta=5, power=0.8)

    # power of the two-sided z test at the computed n, and just below it
    def power(n: int) -> float:
        z = 5 / (10 * math.sqrt(2 / n))
        return stats.norm.sf(1.959963984540054 - z) + stats.norm.cdf(-1.959963984540054 - z)

    assert power(tm["n_per_group"]) >= 0.8 > power(tm["n_per_group"] - 1)
    tp = run("sample_size", kind="two_proportions", p1=0.3, p2=0.4)
    assert tp["n_per_group"] == math.ceil(tp["n_exact"])


def test_bayes_conjugate_against_grid_integration() -> None:
    r = run("bayes_conjugate", kind="beta_binomial", a=2, b=3, successes=7, n=20)
    th = np.linspace(0, 1, 200001)
    post = stats.beta.pdf(th, 2, 3) * th**7 * (1 - th) ** 13
    post /= trapezoid(post, th)
    assert r["posterior_mean"] == pytest.approx(trapezoid(th * post, th), rel=1e-8)
    nk = run(
        "bayes_conjugate", kind="normal_known_variance", mu0=0, tau0=2, sigma=1, x=[1.2, 0.8, 1.9]
    )
    mu = np.linspace(-10, 10, 400001)
    lp = stats.norm.logpdf(mu, 0, 2) + sum(stats.norm.logpdf(v, mu, 1) for v in (1.2, 0.8, 1.9))
    w = np.exp(lp - lp.max())
    w /= trapezoid(w, mu)
    assert nk["posterior_mean"] == pytest.approx(trapezoid(mu * w, mu), rel=1e-8)
    gp = run("bayes_conjugate", kind="gamma_poisson", a=2, b=1, counts=[3, 5, 4])
    assert gp["posterior"] == {"a": 14.0, "b": 4.0}
    dt = run(
        "bayes_conjugate",
        kind="diagnostic_test",
        sensitivity=0.99,
        specificity=0.95,
        prevalence=0.01,
    )
    assert dt["ppv"] == pytest.approx(0.0099 / (0.0099 + 0.0495))


def test_correlation() -> None:
    x, y = X[:20], Y[:20]
    p = run("correlation", x=x, y=y)
    ref = stats.pearsonr(x, y)
    assert p["r"] == pytest.approx(ref.statistic, rel=1e-12)
    assert p["p_value"] == pytest.approx(ref.pvalue, rel=1e-9)
    ci = ref.confidence_interval(0.95)
    assert p["ci"] == pytest.approx([ci.low, ci.high], rel=1e-9)
    s = run("correlation", x=x, y=y, method="spearman")
    assert s["r"] == pytest.approx(stats.spearmanr(x, y).statistic, rel=1e-12)
    k = run("correlation", x=x, y=y, method="kendall")
    assert k["r"] == pytest.approx(stats.kendalltau(x, y).statistic, rel=1e-12)
    assert "constant" in bad("correlation", x=[1, 1, 1], y=[1, 2, 3])


def test_details_pinned_by_mutation() -> None:
    # unequal sizes: the pooled proportion is (k1 + k2) / (n1 + n2), as the 2 x 2 chi-square
    two_b = run(
        "hypothesis_test", kind="two_proportions", successes1=50, n1=120, successes2=20, n2=80
    )
    chi_b = stats.chi2_contingency(np.array([[50, 70], [20, 60]]), correction=False)
    assert two_b["statistic"] ** 2 == pytest.approx(chi_b.statistic, rel=1e-12)
    # F test p-value with (n1 - 1, n2 - 1) degrees of freedom
    f = run("hypothesis_test", kind="two_variances", sd1=3.0, n1=10, sd2=2.0, n2=16)
    assert f["p_value"] == pytest.approx(2 * stats.f.sf(2.25, 9, 15), rel=1e-12)
    # multiple regression: F from R^2
    xm = RNG.normal(size=(20, 2))
    ym = xm @ [0.7, -0.4] + RNG.normal(0, 1.0, 20)
    r = run("regression", x=xm.tolist(), y=ym.tolist())
    r2 = r["r_squared"]
    assert r["f_statistic"] == pytest.approx((r2 / 2) / ((1 - r2) / 17), rel=1e-12)
    # finite population correction n0 / (1 + (n0 - 1) / N)
    z = stats.norm.ppf(0.975)
    n0 = z * z * 0.25 / 0.05**2
    fin = run("sample_size", kind="proportion", margin=0.05, population=500)
    assert fin["n_exact"] == pytest.approx(n0 / (1 + (n0 - 1) / 500), rel=1e-12)
