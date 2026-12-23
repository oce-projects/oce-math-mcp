"""eng_calc: choice of the next token and quality of the answers, level 36 (D149).

Sources: A. Holtzman et al. (arXiv 1904.09751): nucleus (top-p) sampling; M. N. Nguyen et al. (arXiv 2407.01082): min-p;
C. Meister et al. (arXiv 2202.00666): locally typical sampling; N. S. Keskar et al., CTRL (arXiv 1909.05858): repetition penalty,
with negative scores multiplied as in the transformers library; order of the filters in llama.cpp (temperature last);
C. Guo et al. (arXiv 1706.04599): expected calibration error; M. Chen et al. (arXiv 2107.03374): unbiased pass@k;
K. Papineni et al. (2002): BLEU; C.-Y. Lin (2004): ROUGE; Q. McNemar (1947): paired comparison, here with the exact binomial test;
R. Bradley, M. Terry (1952) and the Elo scale (400 points for odds of 10); J. Cohen (1960): kappa; E. B. Wilson (1927): interval
of a proportion.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Any

import numpy as np
from scipy.stats import binomtest, chi2, norm

from ..envelope import Ctx
from .eng_arch import _matrix, _softmax
from .eng_base import choice, fmt_sig, need, one_of, op, qty, within
from .eng_llm import _bad, _count, _opt
from .eng_quant import _vector


def _entropy(q: np.ndarray) -> float:
    k = q[q > 0]
    return float(-np.sum(k * np.log2(k))) + 0.0


# ------------------------------------------------------------------ sampling_distribution


def _top(prob: np.ndarray, order: np.ndarray, mass: float) -> np.ndarray:
    """Smallest set, in this order, with at least this mass."""
    total = np.cumsum(prob[order])
    n = int(np.searchsorted(total, mass * (1 - 1e-12))) + 1
    keep = np.zeros(len(prob), dtype=bool)
    keep[order[:n]] = True
    return keep


@op(
    "sampling_distribution",
    ("logits", "probabilities", "tokens", "temperature", "top_k", "top_p", "min_p", "typical_p", "order", "previous",
     "repetition_penalty", "presence_penalty", "frequency_penalty"),
)  # fmt: skip
def _sampling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if one_of(p, ("logits", "probabilities"), "the scores") == "logits":
        z = _vector(p, "logits")
    else:
        given = _vector(p, "probabilities")
        if np.min(given) < 0 or not np.sum(given):
            raise _bad("params.probabilities must be >= 0, and not all 0.")
        with np.errstate(divide="ignore"):
            z = np.log(given / np.sum(given))
    n = len(z)
    names = p.get("tokens")
    if names is not None and (not isinstance(names, list) or len(names) != n):
        raise _bad("params.tokens: one name for each score.")
    names = [str(t) for t in names] if names else [str(i + 1) for i in range(n)]
    seen = np.zeros(n) if p.get("previous") is None else _vector(p, "previous")
    if len(seen) != n or np.min(seen) < 0:
        raise _bad("params.previous: how many times each token has already appeared.")
    start = _softmax(z)
    rep = 1.0 if p.get("repetition_penalty") is None else need(p, "repetition_penalty", None)
    if (
        any(
            p.get(k) is not None
            for k in ("repetition_penalty", "presence_penalty", "frequency_penalty")
        )
        and p.get("previous") is None
    ):
        raise _bad("The penalties need params.previous.")
    z = np.where(seen > 0, np.where(z > 0, z / rep, z * rep), z)
    presence = qty(p, "presence_penalty", None, positive=False, default=0.0) or 0.0
    frequency = qty(p, "frequency_penalty", None, positive=False, default=0.0) or 0.0
    z = z - presence * (seen > 0) - frequency * seen
    t = _opt(p, "temperature", None, 1.0)
    late = (
        choice(p, "order", ("temperature_first", "temperature_last"), "temperature_first")
        == "temperature_last"
    )
    if not t:  # temperature 0: the largest score
        z = np.where(np.arange(n) == int(np.argmax(z)), 0.0, -np.inf)
        t = 1.0
    if not late:
        z = z / t
    keep = z > -np.inf

    def cut(mask: np.ndarray) -> None:
        nonlocal keep
        keep &= mask

    def now() -> np.ndarray:
        return _softmax(np.where(keep, z, -np.inf))

    if p.get("top_k") is not None:
        cut(np.isin(np.arange(n), np.argsort(-now(), kind="stable")[: _count(p, "top_k")]))
    if p.get("typical_p") is not None:
        q = now()
        with np.errstate(divide="ignore"):
            info = -np.log(q)
        h = float(np.sum(np.where(q > 0, q * np.where(q > 0, info, 0), 0)))
        cut(
            _top(
                q,
                np.argsort(
                    np.where(q > 0, np.abs(np.where(q > 0, info, 0) - h), np.inf), kind="stable"
                ),
                within(p, "typical_p", 0, 1),
            )
        )
    if p.get("top_p") is not None:
        q = now()
        cut(_top(q, np.argsort(-q, kind="stable"), within(p, "top_p", 0, 1)))
    if p.get("min_p") is not None:
        q = now()
        cut(q >= within(p, "min_p", 0, 1) * np.max(q) * (1 - 1e-12))
    if late:
        z = z / t
    q = now()
    ctx.formula = (
        "penalties, then temperature (first or last), top_k, typical_p, top_p (smallest set with that mass), "
        "min_p (at least min_p times the "
        "largest), each on the probabilities left; softmax of what remains"
    )
    best = int(np.argmax(q))
    ctx.formatted = (
        f"{int(np.sum(q > 0))} of {n} tokens left; the first, {names[best]}, has "
        f"{fmt_sig(100 * float(q[best]), 4)} %."
    )
    return {
        "probabilities": dict(zip(names, q.tolist(), strict=True))
        if len(set(names)) == n
        else q.tolist(),
        "kept": [names[i] for i in np.argsort(-q, kind="stable") if q[i] > 0],
        "entropy_bits": _entropy(q),
        "entropy_bits_before": _entropy(start),
        "mass_removed": float(np.sum(start[q == 0])),
    }


# ------------------------------------------------------------------ perplexity and distribution_distance


@op("perplexity", ("log_probabilities", "probabilities", "loss", "base", "tokens", "characters"))
def _perplexity(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    key = one_of(p, ("log_probabilities", "probabilities", "loss"), "the text")
    unit = {"e": 1.0, "2": math.log(2), "10": math.log(10)}[
        choice({"base": str(p.get("base", "e"))}, "base", ("e", "2", "10"))
    ]
    n = None if p.get("tokens") is None else _count(p, "tokens")
    if key == "loss":
        mean = _opt(p, "loss", None, 0.0) * unit
    else:
        x = _vector(p, key, 100_000)
        if key == "probabilities":
            if np.min(x) <= 0 or np.max(x) > 1:
                raise _bad("params.probabilities must be above 0 and at most 1.")
            x = np.log(x)
        elif np.max(x) > 0:
            raise _bad("params.log_probabilities must be at most 0.")
        else:
            x = x * unit
        mean, n = -float(np.mean(x)) + 0.0, len(x)
    out: dict[str, Any] = {
        "loss_nats": mean,
        "bits_per_token": mean / math.log(2),
        "perplexity": math.exp(mean) if mean < 700 else None,
        "mean_probability": math.exp(-mean),
    }
    if n is not None:
        out["text_log_probability"] = -mean * n
        if p.get("characters") is not None:
            out["bits_per_character"] = mean * n / math.log(2) / _count(p, "characters")
    elif p.get("characters") is not None:
        raise _bad("params.characters needs params.tokens.")
    ctx.formula = (
        "loss = -mean of ln p(token), perplexity = e^loss, bits a token = loss / ln 2; mean_probability is "
        "the geometric mean"
    )
    ctx.formatted = f"Perplexity {fmt_sig(math.exp(min(mean, 700)), 5)}, {fmt_sig(mean / math.log(2), 5)} bits a token."
    return out


@op("distribution_distance", ("p", "q", "p_logits", "q_logits"))
def _distance(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d = []
    for k in "pq":
        if one_of(p, (k, f"{k}_logits"), f"the distribution {k}") == k:
            v = _vector(p, k)
            if np.min(v) < 0 or not np.sum(v):
                raise _bad(f"params.{k} must be >= 0, and not all 0.")
            d.append(v / np.sum(v))
        else:
            d.append(_softmax(_vector(p, f"{k}_logits")))
    a, b = d
    if len(a) != len(b):
        raise _bad("The two distributions need the same number of values.")

    def kl(x: np.ndarray, y: np.ndarray) -> float | None:
        if np.any((x > 0) & (y == 0)):
            return None  # infinite
        m = x > 0
        return max(0.0, float(np.sum(x[m] * np.log2(x[m] / y[m]))))

    mid = (a + b) / 2
    js = (kl(a, mid) or 0.0) / 2 + (kl(b, mid) or 0.0) / 2
    out = {
        "kl_pq_bits": kl(a, b),
        "kl_qp_bits": kl(b, a),
        "jensen_shannon_bits": js,
        "jensen_shannon_distance": math.sqrt(js),
        "total_variation": float(np.sum(np.abs(a - b))) / 2,
        "hellinger": math.sqrt(float(np.sum((np.sqrt(a) - np.sqrt(b)) ** 2)) / 2),
        "same_first": bool(np.argmax(a) == np.argmax(b)),
        "acceptance_as_draft": float(np.sum(np.minimum(a, b))),
    }
    if out["kl_pq_bits"] is None or out["kl_qp_bits"] is None:
        ctx.warn(
            "A value is possible in one distribution and impossible in the other: that divergence is infinite (null)."
        )
    ctx.formula = (
        "KL(p|q) = sum p log2(p / q); JS: mean KL to the average; total variation = sum |p - q| / 2; "
        "acceptance of a draft from q: sum min(p, q)"
    )
    ctx.formatted = f"Jensen-Shannon {fmt_sig(js, 4)} bits, total variation {fmt_sig(out['total_variation'], 4)}."
    return out


# ------------------------------------------------------------------ beam_search


@op("beam_search", ("start", "transitions", "length", "beams", "length_penalty", "end"))
def _beam(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    first = _vector(p, "start", 64)
    n = len(first)
    table = _matrix(p, "transitions", n)
    if len(table) != n:
        raise _bad(
            "params.transitions: a row for each token, with the probability of each next token."
        )
    if np.min(first) < 0 or np.min(table) < 0 or np.max(first) > 1 or np.max(table) > 1:
        raise _bad("The probabilities must be between 0 and 1.")
    steps, width = _count(p, "length"), _count(p, "beams", 2)
    if steps > 200 or width > 1000:
        raise _bad("At most 200 tokens and 1000 beams.")
    power = _opt(p, "length_penalty", None, 0.0)
    end = None if p.get("end") is None else _count(p, "end") - 1
    if end is not None and end >= n:
        raise _bad("params.end: the number, from 1, of the token that closes the text.")
    with np.errstate(divide="ignore"):
        lf, lt = np.log(first), np.log(table)

    def search(w: int) -> tuple[list[int], float]:
        live: list[tuple[list[int], float]] = [([], 0.0)]
        done: list[tuple[list[int], float]] = []
        for _ in range(steps):
            grown = [
                ([*seq, k], s + float((lt[seq[-1]] if seq else lf)[k]))
                for seq, s in live
                for k in range(n)
                if (lt[seq[-1]] if seq else lf)[k] > -np.inf
            ]
            grown.sort(key=lambda c: -c[1])
            live = []
            for c in grown[:w]:
                (done if c[0][-1] == end else live).append(c)
            if not live:
                break
        done += live
        if not done:
            raise _bad("Every text has probability 0.")
        return max(done, key=lambda c: c[1] / len(c[0]) ** power)

    seq, s = search(width)
    greedy, g = search(1)
    ctx.formula = (
        "at each step the best `beams` texts are kept, by their sum of ln p; at the end the best of sum / "
        "length^length_penalty"
    )
    ctx.formatted = (
        f"Probability {fmt_sig(math.exp(s), 5)} with {width} beams, {fmt_sig(math.exp(g), 5)} taking the best "
        "token each time."
    )
    return {
        "sequence": [k + 1 for k in seq],
        "log_probability": s,
        "probability": math.exp(s),
        "greedy_sequence": [k + 1 for k in greedy],
        "greedy_probability": math.exp(g),
    }


# ------------------------------------------------------------------ calibration


@op("calibration", ("confidences", "correct", "bins"))
def _calibration(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    c, y = _vector(p, "confidences", 10_000), _vector(p, "correct", 10_000)
    if len(c) != len(y) or np.any((y != 0) & (y != 1)):
        raise _bad("params.correct: 1 or 0 for each of params.confidences.")
    if np.min(c) < 0 or np.max(c) > 1:
        raise _bad("params.confidences must be between 0 and 1.")
    m = _count(p, "bins", 10)
    if m > 1000:
        raise _bad("params.bins: at most 1000.")
    where = np.clip(np.ceil(c * m - 1e-12).astype(int) - 1, 0, m - 1)  # bins ((i - 1) / m, i / m]
    rows, gaps = [], []
    for i in range(m):
        s = where == i
        if np.any(s):
            conf, acc, k = float(np.mean(c[s])), float(np.mean(y[s])), int(np.sum(s))
            rows.append(
                {"from": i / m, "to": (i + 1) / m, "count": k, "confidence": conf, "accuracy": acc}
            )
            gaps.append((k / len(c), abs(conf - acc)))
    ok_c = np.where(y == 1, c, 1 - c)
    out = {
        "expected_calibration_error": math.fsum(w * g for w, g in gaps),
        "maximum_calibration_error": max(g for _, g in gaps),
        "brier_score": float(np.mean((c - y) ** 2)),
        "log_loss": float(-np.mean(np.log(ok_c))) + 0.0 if np.min(ok_c) > 0 else None,
        "mean_confidence": float(np.mean(c)),
        "accuracy": float(np.mean(y)),
        "bins": rows,
    }
    ctx.formula = (
        "ECE = sum over the bins of (share of the answers) |accuracy - mean confidence|; Brier = mean "
        "(confidence - correct)^2"
    )
    word = (
        "too sure"
        if out["mean_confidence"] > out["accuracy"]
        else "not sure enough"
        if out["mean_confidence"] < out["accuracy"]
        else "right on average"
    )
    ctx.formatted = f"ECE {fmt_sig(out['expected_calibration_error'], 4)}; on the whole {word}."
    return out


# ------------------------------------------------------------------ compare_models


def _wilson(k: int, n: int, level: float) -> list[float]:
    z = float(norm.ppf((1 + level) / 2))
    mid, half = (
        (k + z * z / 2) / (n + z * z),
        z / (n + z * z) * math.sqrt(k * (n - k) / n + z * z / 4),
    )
    return [max(0.0, mid - half), min(1.0, mid + half)]


@op("compare_models", ("a", "b", "both", "only_a", "only_b", "neither", "confidence"))
def _compare(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("a") is not None or p.get("b") is not None:
        a, b = _vector(p, "a", 100_000), _vector(p, "b", 100_000)
        if len(a) != len(b) or np.any((a != 0) & (a != 1)) or np.any((b != 0) & (b != 1)):
            raise _bad(
                "params.a and params.b: 1 (right) or 0 for the same questions, in the same order."
            )
        both, x, y, none = (
            int(np.sum(m)) for m in (a * b, a * (1 - b), (1 - a) * b, (1 - a) * (1 - b))
        )
    else:
        both, x, y, none = (_count(p, k, lo=0) for k in ("both", "only_a", "only_b", "neither"))
    n = both + x + y + none
    if not n:
        raise _bad("No questions.")
    level = within(p, "confidence", 0, 0.999999, 0.95)
    m = x + y
    exact = float(binomtest(x, m, 0.5).pvalue) if m else 1.0
    stat = max(0, abs(x - y) - 1) ** 2 / m if m else 0.0
    d = (x - y) / n
    half = float(norm.ppf((1 + level) / 2)) * math.sqrt(max(m - (x - y) ** 2 / n, 0)) / n
    out = {
        "accuracy_a": (both + x) / n,
        "accuracy_b": (both + y) / n,
        "interval_a": _wilson(both + x, n, level),
        "interval_b": _wilson(both + y, n, level),
        "difference": d,
        "difference_interval": [d - half, d + half],
        "only_a": x,
        "only_b": y,
        "p_value": exact,
        "chi_square_p_value": float(chi2.sf(stat, 1)) if m else 1.0,
        "significant": exact < 1 - level,
    }
    ctx.formula = (
        "McNemar: among the questions where only one is right, a fair coin; exact two-sided binomial test; "
        "Wilson intervals"
    )
    ctx.formatted = (
        f"{both + x} against {both + y} of {n}, p = {fmt_sig(exact, 4)}: "
        f"{'a real difference' if out['significant'] else 'the difference can be chance'}."
    )
    return out


# ------------------------------------------------------------------ arena_rating


@op("arena_rating", ("rating_a", "rating_b", "score", "k_factor", "wins", "names", "mean_rating"))
def _arena(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    ctx.formula = (
        "expected score of A = 1 / (1 + 10^((R_B - R_A) / 400)); new rating = R + K (score - expected); from "
        "a table of wins: Bradley-Terry, most likely ratings"
    )
    if p.get("wins") is None:
        a, b = (qty(p, k, None, positive=False) or 0.0 for k in ("rating_a", "rating_b"))
        e = 1 / (1 + 10 ** ((b - a) / 400))
        out: dict[str, Any] = {"expected_a": e, "expected_b": 1 - e}
        ctx.formatted = f"A wins {fmt_sig(100 * e, 4)} % of the points."
        if p.get("score") is not None:
            s = need(p, "score", None, positive=False)
            if not 0 <= s <= 1:
                raise _bad("params.score of A: 1 for a win, 0.5 for a draw, 0 for a loss.")
            k = 32.0 if p.get("k_factor") is None else need(p, "k_factor", None)
            out |= {"new_rating_a": a + k * (s - e), "new_rating_b": b - k * (s - e)}
        return out
    w = _matrix(p, "wins")
    n = len(w)
    if w.shape != (n, n) or n < 2 or np.min(w) < 0 or np.any(np.diag(w)):
        raise _bad(
            "params.wins: a square table, row i column j the wins of i over j (a draw is 0.5 to both), 0 on the diagonal."
        )
    reach = (w > 0) | np.eye(n, dtype=bool)
    for _ in range(n):
        reach = reach | (reach.astype(int) @ reach.astype(int) > 0)
    if not np.all(reach):
        raise _bad(
            "Some players only win or only lose against the others: their ratings have no limit. More games are needed."
        )
    names = p.get("names") or [str(i + 1) for i in range(n)]
    if not isinstance(names, list) or len(names) != n:
        raise _bad("params.names: one for each row.")
    games, won, s = w + w.T, w.sum(axis=1), np.ones(n)
    for _ in range(100_000):
        new = won / np.sum(games / (s[:, None] + s[None, :]), axis=1)
        new = new / math.exp(float(np.mean(np.log(new))))
        close = float(np.max(np.abs(np.log(new / s)))) < 1e-13
        s = new
        if close:
            break
    mean = 1500.0 if p.get("mean_rating") is None else need(p, "mean_rating", None)
    r = mean + 400 * np.log10(s)
    order = np.argsort(-r, kind="stable")
    ctx.formatted = (
        "Ranking: " + ", ".join(f"{names[i]} {fmt_sig(float(r[i]), 5)}" for i in order) + "."
    )
    return {
        "ratings": {str(names[i]): float(r[i]) for i in order},
        "expected_scores": (s[:, None] / (s[:, None] + s[None, :])).tolist(),
        "win_rates": (won / games.sum(axis=1)).tolist(),
    }


# ------------------------------------------------------------------ text_overlap


def _grams(t: list[str], n: int) -> Counter[tuple[str, ...]]:
    return Counter(tuple(t[i : i + n]) for i in range(len(t) - n + 1))


def _f1(hit: float, got: float, want: float) -> dict[str, float]:
    prec, rec = hit / got if got else 0.0, hit / want if want else 0.0
    return {
        "precision": prec,
        "recall": rec,
        "f1": 2 * prec * rec / (prec + rec) if prec + rec else 0.0,
    }


@op("text_overlap", ("candidate", "references", "unit", "case", "max_n"))
def _overlap(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    refs = p.get("references")
    refs = [refs] if isinstance(refs, str) else refs
    text = p.get("candidate")
    if (
        not isinstance(text, str)
        or not isinstance(refs, list)
        or not refs
        or not all(isinstance(r, str) for r in refs)
    ):
        raise _bad(
            "params.candidate must be a text and params.references a text or a list of texts."
        )
    if max(map(len, [text, *refs])) > 20_000 or len(refs) > 20:
        raise _bad("At most 20 references, 20000 characters each.")
    if choice(p, "case", ("keep", "ignore"), "keep") == "ignore":
        text, refs = text.lower(), [r.lower() for r in refs]
    chars = choice(p, "unit", ("word", "character"), "word") == "character"
    c, rs = (list(text) if chars else text.split()), [list(r) if chars else r.split() for r in refs]
    if not c or not all(rs):
        raise _bad("A text is empty.")
    if max(map(len, [c, *rs])) > 3000:
        raise _bad("At most 3000 words or characters a text.")
    top = _count(p, "max_n", 4)
    precisions = []
    for n in range(1, top + 1):
        mine = _grams(c, n)
        most: Counter[tuple[str, ...]] = Counter()
        for r in rs:
            most |= _grams(r, n)
        precisions.append(sum((mine & most).values()) / max(1, sum(mine.values())))
    near = min((abs(len(r) - len(c)), len(r)) for r in rs)[1]
    brevity = 1.0 if len(c) >= near else math.exp(1 - near / len(c))
    bleu = (
        brevity * math.exp(math.fsum(math.log(v) for v in precisions) / top)
        if min(precisions) > 0
        else 0.0
    )

    def lcs(r: list[str]) -> int:
        row = [0] * (len(r) + 1)
        for a in c:
            old = 0
            for j, b in enumerate(r, 1):
                old, row[j] = row[j], old + 1 if a == b else max(row[j], row[j - 1])
        return row[-1]

    def edits(r: list[str]) -> int:
        row = list(range(len(r) + 1))
        for i, a in enumerate(c, 1):
            old, row[0] = row[0], i
            for j, b in enumerate(r, 1):
                old, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, old + (a != b))
        return row[-1]

    def best(rows: list[dict[str, float]]) -> dict[str, float]:
        return max(rows, key=lambda v: v["f1"])

    dist = [(edits(r), len(r)) for r in rs]
    e = min(dist, key=lambda v: v[0] / v[1])
    out = {
        "bleu": bleu,
        "ngram_precisions": precisions,
        "brevity_penalty": brevity,
        "rouge_1": best(
            [_f1(sum((_grams(c, 1) & _grams(r, 1)).values()), len(c), len(r)) for r in rs]
        ),
        "rouge_2": best(
            [_f1(sum((_grams(c, 2) & _grams(r, 2)).values()), len(c) - 1, len(r) - 1) for r in rs]
        ),
        "rouge_l": best([_f1(lcs(r), len(c), len(r)) for r in rs]),
        "edit_distance": e[0],
        "error_rate": e[0] / e[1],
        "exact_match": any(c == r for r in rs),
    }
    ctx.formula = (
        "BLEU: geometric mean of the clipped n-gram precisions x brevity penalty, no smoothing; ROUGE: "
        "shared n-grams, or the longest common subsequence; error rate: edits / words of the reference"
    )
    ctx.formatted = (
        f"BLEU {fmt_sig(bleu, 4)}, ROUGE-L {fmt_sig(out['rouge_l']['f1'], 4)}, error rate "
        f"{fmt_sig(out['error_rate'], 4)}."
    )
    return out


# ------------------------------------------------------------------ pass_at_k and judge_agreement


@op("pass_at_k", ("samples", "correct", "k", "probability"))
def _pass(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    k = _count(p, "k")
    if one_of(p, ("correct", "probability"), "the results") == "probability":
        q = need(p, "probability", None, positive=False)
        if not 0 <= q <= 1 or k > 10_000:
            raise _bad("params.probability must be between 0 and 1, params.k at most 10000.")
        some = -math.expm1(k * math.log1p(-q)) if q < 1 else 1.0
        most = (
            math.fsum(math.comb(k, i) * q**i * (1 - q) ** (k - i) for i in range(k // 2 + 1, k + 1))
            if k <= 1000
            else None
        )
        ctx.formula = (
            "k independent tries: at least one right 1 - (1 - p)^k, all right p^k, more than half right by the "
            "binomial distribution"
        )
        ctx.formatted = f"At least one of {k} right: {fmt_sig(100 * some, 5)} %."
        return {
            "at_least_one": some,
            "all": q**k,
            "majority": most,
            "expected_tries": 1 / q if q else None,
        }
    right = p["correct"] if isinstance(p["correct"], list) else [p["correct"]]
    n = p.get("samples") if isinstance(p.get("samples"), list) else [p.get("samples")] * len(right)
    if not right or len(n) != len(right):  # pyright: ignore[reportArgumentType]
        raise _bad("params.samples and params.correct: one value for each problem.")
    rows = []
    for a, b in zip(n, right, strict=True):  # pyright: ignore[reportArgumentType]
        s, c = _count({"samples": a}, "samples"), _count({"correct": b}, "correct", lo=0)
        if c > s or k > s:
            raise _bad("params.correct and params.k must be at most params.samples.")
        rows.append(1 - math.comb(s - c, k) / math.comb(s, k))
    mean = math.fsum(rows) / len(rows)
    ctx.formula = (
        "pass@k = 1 - C(n - c, k) / C(n, k) for each problem (n samples, c right), then the mean"
    )
    ctx.formatted = f"pass@{k} = {fmt_sig(100 * mean, 5)} %."
    return {"pass_at_k": mean, "by_problem": rows}


@op("judge_agreement", ("table", "a", "b", "weights"))
def _kappa(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if one_of(p, ("table", "a"), "the judgements") == "table":
        t = _matrix(p, "table")
        labels = [str(i + 1) for i in range(len(t))]
    else:
        a, b = p["a"], p.get("b")
        if not isinstance(a, list) or not isinstance(b, list) or len(a) != len(b) or not a:
            raise _bad("params.a and params.b: the labels of the two judges for the same answers.")
        found = {str(v): v for v in [*a, *b]}
        numbers = all(isinstance(v, int | float) for v in found.values())
        labels = sorted(found, key=lambda v: float(v) if numbers else v)
        t = np.zeros((len(labels), len(labels)))
        for u, v in zip(a, b, strict=True):
            t[labels.index(str(u)), labels.index(str(v))] += 1
    n = len(t)
    total = float(np.sum(t))
    if t.shape != (n, n) or np.min(t) < 0 or not total:
        raise _bad(
            "params.table: a square table of counts, rows for a judge and columns for the other."
        )
    how = choice(p, "weights", ("none", "linear", "quadratic"), "none")
    gap = np.abs(np.arange(n)[:, None] - np.arange(n)[None, :]).astype(float)
    cost = (gap > 0).astype(float) if how == "none" else gap if how == "linear" else gap**2
    chance = np.outer(t.sum(axis=1), t.sum(axis=0)) / total
    seen, by_chance = float(np.sum(cost * t)), float(np.sum(cost * chance))
    kappa = 1 - seen / by_chance if by_chance else None
    if kappa is None:
        ctx.warn("Both judges always give the same single label: kappa has no value.")
    ctx.formula = (
        "kappa = 1 - sum(w observed) / sum(w expected by chance); w = 0 on the diagonal, else 1, the "
        "distance, or its square"
    )
    ctx.formatted = (
        f"Agreement {fmt_sig(100 * float(np.trace(t)) / total, 4)} %, kappa "
        f"{fmt_sig(kappa, 4) if kappa is not None else 'without a value'}."
    )
    return {
        "agreement": float(np.trace(t)) / total,
        "agreement_by_chance": float(np.trace(chance)) / total,
        "kappa": kappa,
        "labels": labels,
        "answers": int(total) if total.is_integer() else total,
    }
