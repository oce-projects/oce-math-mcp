"""eng_calc: design of experiments, distributions, control charts, Pareto front, buy or rent (D188).

Formulas: two-level factorials with their aliases, Box-Behnken and central composite plans, effects by contrasts with the pseudo
standard error of Lenth, response surface by least squares; distributions by maximum likelihood; control charts with constants
computed from the normal range.
"""

from __future__ import annotations

import itertools
import math
from functools import cache
from typing import Any

import numpy as np
from scipy import stats

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need, qty
from .eng_design import number, op, sentence, share
from .eng_llm import _bad, _count, _opt
from .eng_uncertainty import _vector  # pyright: ignore[reportPrivateUsage]

_EXAMPLE = '{"factors": {"temperature": [200, 220], "speed": [40, 60], "layer": [0.1, 0.2]}, "kind": "full"}'
# generators of least aberration for two levels: (factors, generators)
_GENERATORS = {
    (3, 1): ("C=AB",),
    (4, 1): ("D=ABC",),
    (5, 1): ("E=ABCD",),
    (5, 2): ("D=AB", "E=AC"),
    (6, 1): ("F=ABCDE",),
    (6, 2): ("E=ABC", "F=BCD"),
    (6, 3): ("D=AB", "E=AC", "F=BC"),
    (7, 1): ("G=ABCDEF",),
    (7, 2): ("F=ABCD", "G=ABDE"),
    (7, 3): ("E=ABC", "F=BCD", "G=ACD"),
    (7, 4): ("D=AB", "E=AC", "F=BC", "G=ABC"),
}


def _times(a: str, b: str) -> str:
    return "".join(sorted(set(a) ^ set(b)))


def _fraction(k: int, given: Any, runs: int | None) -> tuple[np.ndarray, list[str]]:
    """Runs of a two-level plan and the words of its defining relation."""
    letters = "ABCDEFGHIJ"[:k]
    if given is not None:
        if not isinstance(given, list) or not all(isinstance(g, str) for g in given):
            raise _bad('params.generators: texts such as ["D=ABC"].')
        gens = tuple(str(g).replace(" ", "").upper() for g in given)
    elif runs is None or runs == 2**k:
        gens = ()
    else:
        cut = k - round(math.log2(runs)) if runs > 0 else 0
        if runs <= 0 or 2 ** (k - cut) != runs or (k, cut) not in _GENERATORS:
            raise _bad(f"params.runs: a power of two that suits {k} factors, or give generators.")
        gens = _GENERATORS[(k, cut)]
    made = {}
    for g in gens:
        left, _, right = g.partition("=")
        if (
            len(left) != 1
            or left not in letters
            or left in made
            or len(right) < 2
            or set(right) - set(letters)
            or len(set(right)) < len(right)
        ):
            raise _bad(f"params.generators: {g!r} is not like D=ABC.")
        made[left] = right
    base = [x for x in letters if x not in made]
    if any(set(r) - set(base) for r in made.values()):
        raise _bad("params.generators: on the right only factors that are not generated.")
    grid = np.array(list(itertools.product((-1, 1), repeat=len(base))))[:, ::-1]
    column = {x: grid[:, i] for i, x in enumerate(base)}
    for left, right in made.items():
        column[left] = np.prod([column[x] for x in right], axis=0)
    words = {""}
    for left, right in made.items():
        word = _times(left, right)
        words |= {_times(w, word) for w in words}
    return np.array([column[x] for x in letters]).T, sorted(words - {""}, key=lambda w: (len(w), w))


@op(
    "doe_design",
    ("factors", "kind", "runs", "generators", "centre", "alpha", "results", "seed", "goal"),
)
def _doe(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("factors")
    if (
        not isinstance(raw, dict)
        or not 1 <= len(raw) <= 10
        or any(not isinstance(v, list) or len(v) < 2 for v in raw.values())
    ):
        raise _bad(
            "params.factors: the name of each factor with its lowest and highest value (or more levels for "
            "kind levels).",
            _EXAMPLE,
        )

    def value(name: str, v: Any) -> float:
        x = qty({name: v}, name, None, positive=False)
        assert x is not None
        return x

    levels = {str(n): [value(str(n), x) for x in v] for n, v in raw.items()}
    names, k = list(levels), len(levels)
    kind = choice(
        p, "kind", ("full", "fractional", "levels", "box_behnken", "central_composite"), "full"
    )
    if kind != "levels" and any(len(v) != 2 or v[0] == v[1] for v in levels.values()):
        raise _bad(
            "params.factors: exactly two different values each; for more levels use kind levels.",
            _EXAMPLE,
        )
    centre = (
        int(need(p, "centre", None))
        if p.get("centre") is not None
        else {"box_behnken": 3, "central_composite": 4}.get(kind, 0)
    )
    words: list[str] = []
    if kind == "levels":
        rows = list(itertools.product(*levels.values()))
        if len(rows) > 512:
            raise _bad(f"{len(rows)} runs: too many. Fewer levels.")
        real = np.array(rows)
        coded = np.zeros((0, k))
    else:
        if kind in ("full", "fractional"):
            coded, words = _fraction(
                k,
                p.get("generators") if kind == "fractional" else None,
                _count(p, "runs") if kind == "fractional" and p.get("runs") is not None else None,
            )
        elif kind == "box_behnken":
            if not 3 <= k <= 5:
                raise _bad("Box-Behnken plans here have 3 to 5 factors.")
            some = []
            for i, j in itertools.combinations(range(k), 2):
                for a, b in itertools.product((-1, 1), repeat=2):
                    row = [0.0] * k
                    row[i], row[j] = a, b
                    some.append(row)
            coded = np.array(some)
        else:
            if not 2 <= k <= 6:
                raise _bad("Central composite plans here have 2 to 6 factors.")
            far = number(p, "alpha", None, 2 ** (k / 4))
            coded = np.vstack(
                [
                    _fraction(k, None, None)[0],
                    *[s * far * np.eye(k)[i] for i in range(k) for s in (-1, 1)],
                ]
            )
        coded = np.vstack([coded, np.zeros((centre, k))]).astype(float)
        low, high = (np.array([v[i] for v in levels.values()]) for i in (0, 1))
        real = (low + high) / 2 + coded * (high - low) / 2
    n = len(real)
    order = np.random.default_rng(_count(p, "seed", 1)).permutation(n) + 1
    out: dict[str, Any] = {
        "runs": n,
        "factors": names,
        "plan": real.tolist(),
        "order": order.tolist(),
    }
    text = [f"{n} runs for {k} factors; do them in the shuffled order"]
    if words:
        out |= {"resolution": len(words[0]), "defining_words": words}
        alias = {}
        letters = "ABCDEFGHIJ"[:k]
        for x in [*letters, *("".join(c) for c in itertools.combinations(letters, 2))]:
            alias[x] = [
                w
                for w in sorted((_times(x, w) for w in words), key=lambda w: (len(w), w))
                if len(w) <= 2
            ]
        out["aliases"] = {x: v for x, v in alias.items() if v}
        text.append(
            f"resolution {len(words[0])}: "
            + (
                "main effects are mixed with pairs"
                if len(words[0]) == 3
                else "pairs are mixed with pairs"
                if len(words[0]) == 4
                else "main effects and pairs are clean"
            )
        )
        ctx.warn(
            "A, B, C... are the factors in the order given. Effects that share a column cannot be told apart."
        )
    if p.get("results") is not None:
        y = _vector(p, "results", 512)
        if len(y) != n:
            raise _bad(
                f"params.results: {n} values, in the order of plan (not in the shuffled order)."
            )
        if kind == "levels":
            raise _bad("For more levels use anova or regression.")
        text += _analyse(
            coded, y, names, kind, centre, out, choice(p, "goal", ("max", "min"), "max"), real, ctx
        )
    ctx.units = {}
    ctx.formula = (
        "effect = mean at the high level - mean at the low level; margin by Lenth: 1.5 median |effect|; "
        "surfaces: y = b0 + sum bi xi + sum bij xi xj by least squares, x from -1 to 1"
    )
    ctx.formatted = sentence(text)
    if p.get("results") is None:
        ctx.warn("Then give results, one for each row of plan, to have the effects.")
    return out


def _analyse(
    x: np.ndarray,
    y: np.ndarray,
    names: list[str],
    kind: str,
    centre: int,
    out: dict[str, Any],
    goal: str,
    real: np.ndarray,
    ctx: Ctx,
) -> list[str]:
    k = len(names)
    if kind in ("full", "fractional"):
        body = slice(0, len(x) - centre)
        seen: list[np.ndarray] = []
        effects: dict[str, float] = {}
        for size in range(1, (k if k <= 5 else 3) + 1):
            for c in itertools.combinations(range(k), size):
                col = np.prod(x[body][:, c], axis=1)
                if abs(col.sum()) == len(col) or any(abs(col @ s) == len(col) for s in seen):
                    continue
                seen.append(col)
                effects[" x ".join(names[i] for i in c)] = float(
                    y[body][col > 0].mean() - y[body][col < 0].mean()
                )
        size_ = np.abs(np.array(list(effects.values())))
        s0 = 1.5 * float(np.median(size_))
        keep = size_[size_ < 2.5 * s0]
        pse = 1.5 * float(np.median(keep)) if len(keep) else s0
        margin = float(stats.t.ppf(0.975, max(len(size_) / 3, 1))) * pse
        ranked = dict(sorted(effects.items(), key=lambda e: -abs(e[1])))
        out |= {
            "effects": ranked,
            "margin": margin,
            "significant": [e for e, v in ranked.items() if abs(v) > margin],
        }
        best = int(np.argmax(y)) if goal == "max" else int(np.argmin(y))
        out["best_run"] = real[best].tolist()
        if centre:
            out["curvature"] = float(y[body].mean() - y[len(x) - centre :].mean())
        first = next(iter(ranked))
        if len(size_) < 7:
            ctx.warn("Few effects: the margin is rough. Repeat the runs to know the scatter.")
        return [
            f"largest effect: {first} {fmt_sig(ranked[first], 4)}",
            f"beyond the noise ({fmt_sig(margin, 3)}): {', '.join(out['significant']) or 'none'}",
        ]
    pairs = list(itertools.combinations(range(k), 2))
    a = np.column_stack([np.ones(len(x)), x, *[x[:, i] * x[:, j] for i, j in pairs], x**2])
    if len(x) < a.shape[1]:
        raise _bad("Too few runs for the surface.")
    beta = np.linalg.lstsq(a, y, rcond=None)[0]
    rest = y - a @ beta
    r2 = 1 - float(rest @ rest) / float(((y - y.mean()) ** 2).sum())
    b = beta[1 : k + 1]
    m = np.diag(beta[1 + k + len(pairs) :])
    for (i, j), v in zip(pairs, beta[1 + k :], strict=False):
        m[i, j] = m[j, i] = v / 2
    still = np.linalg.solve(2 * m, -b) if abs(np.linalg.det(m)) > 1e-300 else np.full(k, np.inf)
    curve = np.linalg.eigvalsh(m)
    shape = "maximum" if curve.max() < 0 else "minimum" if curve.min() > 0 else "saddle"
    reach = float(np.abs(x).max())
    half = (real.max(axis=0) - real.min(axis=0)) / 2 / reach
    mid = (real.max(axis=0) + real.min(axis=0)) / 2
    # best point inside the region that was tried
    sign = -1.0 if goal == "max" else 1.0

    def surface(z: np.ndarray) -> float:
        return float(beta[0] + b @ z + z @ m @ z)

    from scipy.optimize import minimize

    starts = [
        np.zeros(k),
        *[np.array(s, dtype=float) for s in itertools.product((-0.9, 0.9), repeat=k)],
    ]
    found = min(
        (minimize(lambda z: sign * surface(z), s, bounds=[(-1, 1)] * k) for s in starts),
        key=lambda r: r.fun,
    )
    labels = [
        "1",
        *names,
        *[f"{names[i]} x {names[j]}" for i, j in pairs],
        *[f"{n}^2" for n in names],
    ]
    out |= {
        "coefficients": dict(zip(labels, beta.tolist(), strict=True)),
        "r_squared": r2,
        "stationary_point": (mid + still * half).tolist() if np.all(np.isfinite(still)) else None,
        "stationary_kind": shape,
        "stationary_inside": bool(np.all(np.abs(still) <= 1)),
        "best_settings": (mid + found.x * half).tolist(),
        "best_value": surface(found.x),
    }
    if r2 < 0.8:
        ctx.warn("The surface explains less than 80 % of what was seen: do not trust its optimum.")
    ctx.warn("coefficients are for factors from -1 to 1. Confirm the best settings with new runs.")
    settings = ", ".join(
        f"{n} {fmt_sig(v, 4)}" for n, v in zip(names, out["best_settings"], strict=True)
    )
    return [
        f"best within the limits tried: {settings}, about {fmt_sig(out['best_value'], 4)}",
        f"R2 {fmt_sig(r2, 3)}, the surface has a {shape}",
    ]


_KINDS: dict[str, tuple[Any, tuple[str, ...], bool]] = {
    "normal": (stats.norm, ("mean", "sigma"), False),
    "lognormal": (stats.lognorm, ("sigma_ln", "", "median"), True),
    "weibull": (stats.weibull_min, ("shape", "", "scale"), True),
    "gamma": (stats.gamma, ("shape", "", "scale"), True),
    "exponential": (stats.expon, ("", "mean"), True),
    "gumbel": (stats.gumbel_r, ("mode", "scale"), False),
}


@op("distribution_fit", ("data", "kind", "return_period", "probability", "limit"))
def _fit(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x = _vector(p, "data", 10_000)
    n = len(x)
    if n < 5 or float(np.std(x)) == 0:
        raise _bad("params.data: at least 5 values, not all equal.")
    asked = choice(p, "kind", ("best", *_KINDS), "best")
    fits = {}
    for name, (law, labels, positive) in _KINDS.items():
        if asked not in ("best", name) or (positive and x.min() <= 0):
            continue
        par = law.fit(x, floc=0) if positive else law.fit(x)
        free = sum(1 for lab in labels if lab)
        ll = float(np.sum(law.logpdf(x, *par)))
        ks = stats.kstest(x, law.cdf, args=par)
        fits[name] = (
            par,
            {
                "parameters": {lab: float(v) for lab, v in zip(labels, par, strict=True) if lab},
                "aic": 2 * free - 2 * ll,
                "ks_distance": float(ks.statistic),
            },
        )
    if not fits:
        raise _bad(f"The {asked} distribution needs values above 0.")
    best = min(fits, key=lambda k: fits[k][1]["aic"])
    par, law = fits[best][0], _KINDS[best][0]
    # the usual tables of the KS test do not hold when the parameters come from the same data: simulate
    rng = np.random.default_rng(1)
    worse = 0
    trials = 200 if n <= 500 else 50
    for _ in range(trials):
        fake = law.rvs(*par, size=n, random_state=rng)
        q = law.fit(fake, floc=0) if _KINDS[best][2] else law.fit(fake)
        worse += (
            float(stats.kstest(fake, law.cdf, args=q).statistic) >= fits[best][1]["ks_distance"]
        )
    trust = (worse + 1) / (trials + 1)
    out: dict[str, Any] = {
        "best": best,
        "fits": {k: v[1] for k, v in sorted(fits.items(), key=lambda f: f[1][1]["aic"])},
        "p_value": trust,
    }
    text = [
        f"{best}: "
        + ", ".join(f"{a} {fmt_sig(v, 4)}" for a, v in fits[best][1]["parameters"].items()),
        f"p = {fmt_sig(trust, 2)}" + (": the data do not follow it" if trust < 0.05 else ""),
    ]
    if n <= 5000:
        out["normal_p_value"] = float(stats.shapiro(x).pvalue)
    far = float(np.max(np.abs(x - x.mean())) / np.std(x, ddof=1))
    t = float(stats.t.ppf(1 - 0.05 / (2 * n), n - 2))
    limit = (n - 1) / math.sqrt(n) * math.sqrt(t * t / (n - 2 + t * t))
    out |= {
        "grubbs": far,
        "grubbs_limit": limit,
        "outlier": float(x[int(np.argmax(np.abs(x - x.mean())))]) if far > limit else None,
    }
    if out["outlier"] is not None:
        ctx.warn(
            f"{fmt_sig(out['outlier'], 5)} is far from the others (Grubbs, 5 %, normal data): look for a mistake "
            f"before removing it."
        )
    if p.get("return_period") is not None:
        period = need(p, "return_period", None)
        if period <= 1:
            raise _bad(
                "params.return_period, in intervals of the data (years for yearly maxima), is above 1."
            )
        out["return_value"] = float(law.ppf(1 - 1 / period, *par))
        text.append(f"exceeded once in {fmt_sig(period, 4)}: {fmt_sig(out['return_value'], 5)}")
        if period > 4 * n:
            ctx.warn("A return period much longer than the data: a guess more than a measure.")
    if p.get("probability") is not None:
        out["quantile"] = (
            float(law.ppf(share(p, "probability"), *par)) if share(p, "probability") < 1 else None
        )
    if p.get("limit") is not None:
        v = qty(p, "limit", None, positive=False)
        out["share_above"] = float(law.sf(v, *par))
        text.append(f"{fmt_sig(100 * out['share_above'], 3)} % above the limit")
    if n < 20:
        ctx.warn("Fewer than 20 values: several distributions fit equally well.")
    ctx.units = {}
    ctx.formula = (
        "maximum likelihood; the lowest AIC = 2 k - 2 ln L wins; p from the Kolmogorov-Smirnov distance of "
        "simulated samples; outlier by Grubbs"
    )
    ctx.formatted = sentence(text)
    return out


@cache
def range_constants(n: int) -> tuple[float, float]:
    """Mean and standard deviation of the range of n values of a normal distribution with sigma 1."""
    t = np.linspace(-7, 7, 401)
    step = t[1] - t[0]
    f = stats.norm.cdf(t)
    mean = float(np.sum(1 - (1 - f) ** n - f**n) * step)
    a, b = np.meshgrid(f, f, indexing="ij")  # a at x, b at y >= x
    inner = 1 - b**n - (1 - a) ** n + np.maximum(b - a, 0) ** n
    second = 2 * float(np.sum(np.triu(inner, 1)) + np.trace(inner) / 2) * step * step
    return mean, math.sqrt(second - mean * mean)


def control_chart(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    """Branch of process_capability with `chart`."""
    kind = choice(p, "chart", ("xbar_r", "i_mr", "p", "cusum", "ewma"))
    out: dict[str, Any] = {}
    extra: list[int] = []
    raw = p.get("data")
    if kind in ("xbar_r", "p"):
        if (
            not isinstance(raw, list)
            or len(raw) < 2
            or any(not isinstance(r, list) or len(r) != len(raw[0]) for r in raw)
        ):
            raise _bad(
                "params.data: rows of the same "
                "length, "
                + ("[bad parts, parts checked]." if kind == "p" else "one for each sample.")
            )
        rows = np.array([_vector({"data": r}, "data", 25) for r in raw])
    else:
        rows = np.zeros((0, 0))
    if kind == "xbar_r":
        n = rows.shape[1]
        if not 2 <= n <= 25:
            raise _bad("params.data: samples of 2 to 25 values.")
        d2, d3 = range_constants(n)
        points, spread = rows.mean(axis=1), np.ptp(rows, axis=1)
        middle, mean_r = float(points.mean()), float(spread.mean())
        sigma = mean_r / d2
        low = np.full(len(points), middle - 3 * sigma / math.sqrt(n))
        high = np.full(len(points), middle + 3 * sigma / math.sqrt(n))
        top = mean_r * (1 + 3 * d3 / d2)
        bottom = mean_r * max(0.0, 1 - 3 * d3 / d2)
        out |= {"range_mean": mean_r, "range_upper": top, "range_lower": bottom, "sigma": sigma}
        extra = [i + 1 for i, r in enumerate(spread) if not bottom <= r <= top]
        out["range_out"] = extra
    elif kind == "p":
        bad, tested = rows[:, 0], rows[:, 1] if rows.shape[1] == 2 else np.zeros(1)
        if rows.shape[1] != 2 or np.any(tested <= 0) or np.any(bad > tested) or np.any(bad < 0):
            raise _bad("params.data: rows [bad parts, parts checked].")
        points, middle = bad / tested, float(bad.sum() / tested.sum())
        dev = 3 * np.sqrt(middle * (1 - middle) / tested)
        low, high = np.maximum(middle - dev, 0), middle + dev
    else:
        x = _vector(p, "data", 10_000)
        if len(x) < 3:
            raise _bad("params.data: at least 3 values.")
        sigma = (
            need(p, "sigma", None)
            if p.get("sigma") is not None
            else float(np.abs(np.diff(x)).mean()) / range_constants(2)[0]
        )
        if sigma <= 0:
            raise _bad("params.data are all equal.")
        out["sigma"] = sigma
        goal = (
            float(x.mean()) if p.get("target") is None else qty(p, "target", None, positive=False)
        )
        assert goal is not None
        middle = goal
        if kind == "i_mr":
            points = x
            low, high = np.full(len(x), goal - 3 * sigma), np.full(len(x), goal + 3 * sigma)
        elif kind == "ewma":
            lam = share(p, "weight", 0.2)
            seen, value = [], goal
            for v in x:
                value = lam * float(v) + (1 - lam) * value
                seen.append(value)
            points = np.array(seen)
            wide = (
                3
                * sigma
                * np.sqrt(lam / (2 - lam) * (1 - (1 - lam) ** (2 * np.arange(1, len(x) + 1))))
            )
            low, high = goal - wide, goal + wide
        else:
            up = down = 0.0
            ups, downs = [], []
            for v in x:
                up = max(0.0, up + (float(v) - goal) / sigma - 0.5)
                down = max(0.0, down - (float(v) - goal) / sigma - 0.5)
                ups.append(up)
                downs.append(down)
            points = np.array(ups)
            low, high = np.zeros(len(x)), np.full(len(x), 5.0)
            extra = [i + 1 for i, v in enumerate(downs) if v > 5]
            out |= {"low_sums": downs}
            middle = 0.0
    outside = sorted(
        {i + 1 for i, v in enumerate(points) if not low[i] <= v <= high[i]}
        | (set(extra) if kind == "cusum" else set())
    )
    runs = []
    if kind in ("xbar_r", "i_mr", "p"):
        side, length = 0, 0
        for i, v in enumerate(points):
            now = 1 if v > middle else -1 if v < middle else 0
            length = length + 1 if now == side and now else 1
            side = now
            if now and length >= 8:
                runs.append(i + 1)
    out |= {
        "centre": middle,
        "lower_limits": np.asarray(low).tolist() if kind in ("p", "ewma") else float(low[0]),
        "upper_limits": np.asarray(high).tolist() if kind in ("p", "ewma") else float(high[0]),
        "points": points.tolist(),
        "out_of_control": outside,
        "long_runs": runs,
        "ok": not outside and not runs and not extra,
    }
    ctx.units = {}
    ctx.formula = (
        "limits = centre +- 3 sigma; sigma = mean range/d2, d2 and d3 from the normal distribution; CUSUM "
        "with k = 0.5 and h = 5 sigma; EWMA weight 0.2; 8 points on one side = shift"
    )
    ctx.formatted = sentence(
        [
            "in control" if out["ok"] else "NOT in control",
            f"points outside: {', '.join(map(str, outside)) or 'none'}",
            *(
                [f"ranges outside: {', '.join(map(str, extra))}"]
                if extra and kind == "xbar_r"
                else []
            ),
            *([f"long run up to point {runs[-1]}"] if runs else []),
        ]
    )
    if len(points) < 20:
        ctx.warn("Fewer than 20 points: the limits are provisional.")
    ctx.warn(
        "Limits of control come from the process, tolerances from the drawing: a process in control may still "
        "make bad parts."
    )
    return out


@op("pareto_front", ("options", "goals", "weights"))
def _pareto(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = '{"options": {"steel": [12, 40], "aluminium": [5, 70], "wood": [6, 75]}, "goals": ["min", "min"]}'
    raw, goals = p.get("options"), p.get("goals")
    if (
        not isinstance(raw, dict)
        or not 2 <= len(raw) <= 2000
        or not isinstance(goals, list)
        or not goals
        or set(map(str, goals)) - {"min", "max"}
    ):
        raise _bad(
            "params.options: name and list of values; goals: min or max for each value.", example
        )
    names = [str(n) for n in raw]
    if any(not isinstance(v, list) or len(v) != len(goals) for v in raw.values()):
        raise _bad(f"params.options: {len(goals)} values each, as in goals.", example)
    x = np.array([_vector({"options": v}, "options", 50) for v in raw.values()])
    y = x * np.array([1.0 if g == "min" else -1.0 for g in goals])  # all to minimise
    better = [
        [bool(np.all(y[j] <= y[i]) and np.any(y[j] < y[i])) for j in range(len(y))]
        for i in range(len(y))
    ]
    front = [i for i in range(len(y)) if not any(better[i])]
    lo, hi = y[front].min(axis=0), y[front].max(axis=0)
    unit = (y - lo) / np.where(hi > lo, hi - lo, 1.0)
    w = np.ones(len(goals)) if p.get("weights") is None else _vector(p, "weights", 50)
    if len(w) != len(goals) or np.any(w < 0) or w.sum() == 0:
        raise _bad("params.weights: a number, 0 or more, for each goal.")
    far = {names[i]: float(np.sqrt(np.sum((w / w.sum() * unit[i]) ** 2))) for i in front}
    pick = min(far, key=lambda n: far[n])
    out = {
        "front": [names[i] for i in front],
        "beaten_by": {
            names[i]: [names[j] for j, b in enumerate(better[i]) if b]
            for i in range(len(y))
            if any(better[i])
        },
        "distance_from_ideal": far,
        "compromise": pick,
    }
    ctx.units = {}
    ctx.formula = (
        "an option is out if another is at least as good in everything and better in something; compromise: "
        "nearest to the ideal, each goal from 0 to 1 on the front"
    )
    ctx.formatted = sentence(
        [f"worth a look: {', '.join(out['front'])}", f"best compromise: {pick}"]
    )
    ctx.warn("The compromise depends on the weights and on the options given: the front does not.")
    return out


@op(
    "buy_or_rent",
    (
        "price",
        "residual",
        "upkeep",
        "years",
        "rate",
        "inflation",
        "rent",
        "energy_buy",
        "energy_rent",
    ),
)
def _buy(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    price, years = need(p, "price", None), _count(p, "years")
    if years > 60:
        raise _bad("params.years: at most 60.")
    rate, grow = _opt(p, "rate", None, 0.0), _opt(p, "inflation", None, 0.0)
    if rate > 1 or grow > 1:
        raise _bad("params.rate and inflation are shares: 0.04 for 4 %.")
    keep, rent = _opt(p, "upkeep", None, 0.0), need(p, "rent", None)
    left = _opt(p, "residual", None, 0.0)
    if left > price:
        raise _bad("params.residual, the value at the end, is not above the price.")
    a, b = keep + _opt(p, "energy_buy", None, 0.0), rent + _opt(p, "energy_rent", None, 0.0)

    def worth(n: int, yearly: float) -> float:
        """Payments at the end of each year, that grow with the prices, in money of today."""
        return math.fsum(yearly * (1 + grow) ** (t - 1) / (1 + rate) ** t for t in range(1, n + 1))

    buy, hire = price + worth(years, a) - left / (1 + rate) ** years, worth(years, b)
    unit = worth(years, 1.0)
    flat = years if rate == 0 else (1 - (1 + rate) ** -years) / rate
    even = next(
        (n for n in range(1, 61) if price + worth(n, a) - left / (1 + rate) ** n <= worth(n, b)),
        None,
    )
    out = {
        "cost_buy": buy,
        "cost_rent": hire,
        "yearly_cost_buy": buy / flat,
        "yearly_cost_rent": hire / flat,
        "better": "buy" if buy < hire else "rent",
        "saving": abs(hire - buy),
        "rent_break_even": (buy / unit) - (b - rent),
        "years_break_even": even,
    }
    ctx.units = {}
    ctx.formula = "cost today = price + sum of payments (1 + inflation)^(t-1)/(1 + rate)^t - residual/(1 + rate)^n"
    ctx.formatted = sentence(
        [
            f"over {years} years {'buying' if out['better'] == 'buy' else 'renting'} costs {fmt_sig(out['saving'], 5)} less",
            f"buying {fmt_sig(buy, 6)}, renting {fmt_sig(hire, 6)} in money of today",
            f"buying pays from year {even}" if even else "buying never pays within 60 years",
        ]
    )
    ctx.warn(
        "Without taxes. The residual is the same whatever the year in years_break_even. All amounts in the same currency."
    )
    return out
