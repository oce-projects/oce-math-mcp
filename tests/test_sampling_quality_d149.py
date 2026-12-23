"""Choice of the next token and quality of the answers, level 36 (D149).

Expected values come from published examples or from methods independent of the code's formulas:
- filters: applied one token at a time on sorted lists; beams: every text of that length;
- calibration, agreement and overlaps: loops with exact fractions; BLEU also the example in the documentation of NLTK;
- paired test: the sum of the binomial probabilities; ratings: the wins expected from them equal the real ones;
- pass@k: every choice of k samples.
"""

from __future__ import annotations

import itertools
import math
import random
from fractions import Fraction

import numpy as np
import pytest

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def warned(op: str, **params: object) -> str:
    return " ".join(call("eng_calc", operation=op, params=params).get("warnings") or [])


def test_drawer_and_level_36() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "sampling_quality")
    assert d.parent == "eng_calc" and len(d.ops) == 10
    assert next(x for x in levels.LEVELS if x.number == 36).tools == ("sampling_quality",)


# ---------------------------------------------------------------- sampling_distribution

P = [0.4, 0.25, 0.15, 0.1, 0.06, 0.04]


def _norm(d: dict[int, float]) -> list[float]:
    s = sum(d.values())
    return [d.get(i, 0) / s for i in range(len(P))]


def values(r: dict) -> list[float]:
    return list(r["probabilities"].values())


@pytest.mark.parametrize(
    ("kind", "value", "kept"),
    [
        ("top_k", 3, 3),
        ("top_p", 0.7, 3),
        ("top_p", 0.65, 2),
        ("top_p", 1, 6),
        ("min_p", 0.25, 4),
        ("min_p", 0.3, 3),
    ],
)
def test_filters_one_by_one(kind: str, value: float, kept: int) -> None:
    left: dict[int, float] = {}
    for i, v in enumerate(P):  # P is sorted
        if (
            (kind == "top_k" and i < value)
            or (kind == "top_p" and sum(P[:i]) < value - 1e-9)
            or (kind == "min_p" and v >= value * 0.4 - 1e-12)
        ):
            left[i] = v
    r = run("sampling_distribution", probabilities=P, **{kind: value})
    assert len(left) == kept and values(r) == pytest.approx(_norm(left))
    assert r["kept"] == [str(i + 1) for i in range(kept)] and r["mass_removed"] == pytest.approx(
        1 - sum(left.values())
    )
    q = [v for v in _norm(left) if v]
    assert r["entropy_bits"] == pytest.approx(-sum(v * math.log2(v) for v in q))
    assert r["entropy_bits_before"] == pytest.approx(-sum(v * math.log2(v) for v in P))


def test_temperature_and_its_place() -> None:
    z = [2.0, 1.0, 0.5, -1.0]
    hot = [math.exp(v / 2) for v in z]
    r = run("sampling_distribution", logits=z, temperature=2, tokens=["a", "b", "c", "d"])
    assert r["probabilities"] == pytest.approx(
        {t: h / sum(hot) for t, h in zip("abcd", hot, strict=True)}
    )
    # at temperature 3 four tokens are needed for 0.9; at 1, before it, three are enough
    first = run("sampling_distribution", logits=z, temperature=3, top_p=0.9)
    last = run(
        "sampling_distribution", logits=z, temperature=3, top_p=0.9, order="temperature_last"
    )
    assert len(first["kept"]) == 4 and len(last["kept"]) == 3
    three = [math.exp(v / 3) for v in z[:3]]
    assert values(last)[:3] == pytest.approx([v / sum(three) for v in three])
    assert values(run("sampling_distribution", logits=[1, 3, 3], temperature=0)) == [0, 1, 0]


def test_typical_sampling() -> None:
    h = -sum(v * math.log(v) for v in P)
    left, mass = {}, 0.0
    for i in sorted(range(6), key=lambda i: abs(-math.log(P[i]) - h)):
        left[i] = P[i]
        mass += P[i]
        if mass >= 0.3:
            break
    r = run("sampling_distribution", probabilities=P, typical_p=0.3)
    assert 0 not in left and values(r) == pytest.approx(
        _norm(left)
    )  # the most likely token is not the most typical


def test_penalties() -> None:
    z, seen = [2.0, -1.0, 0.5], [2, 1, 0]
    want = [2 / 1.25 - 0.3 - 2 * 0.1, -1 * 1.25 - 0.3 - 0.1, 0.5]
    e = [math.exp(v) for v in want]
    r = run(
        "sampling_distribution",
        logits=z,
        previous=seen,
        repetition_penalty=1.25,
        presence_penalty=0.3,
        frequency_penalty=0.1,
    )
    assert values(r) == pytest.approx([v / sum(e) for v in e])
    assert "previous" in bad("sampling_distribution", logits=z, repetition_penalty=1.2)
    assert "one name" in bad("sampling_distribution", logits=z, tokens=["a"])
    assert "already appeared" in bad("sampling_distribution", logits=z, previous=[1])
    assert "not all 0" in bad("sampling_distribution", probabilities=[0, 0])
    assert values(run("sampling_distribution", probabilities=[3, 0, 1], top_k=2)) == pytest.approx(
        [0.75, 0, 0.25]
    )


# ---------------------------------------------------------------- perplexity and distribution_distance


def test_perplexity() -> None:
    q = [0.5, 0.25, 0.125, 0.5]  # 1 + 2 + 3 + 1 = 7 bits
    r = run("perplexity", probabilities=q, characters=14)
    assert r["bits_per_token"] == pytest.approx(1.75) and r["perplexity"] == pytest.approx(2**1.75)
    assert r["bits_per_character"] == pytest.approx(0.5) and r[
        "text_log_probability"
    ] == pytest.approx(-7 * math.log(2))
    assert r["mean_probability"] == pytest.approx(math.prod(q) ** 0.25)
    assert run("perplexity", log_probabilities=[-1, -2, -3, -1], base=2)[
        "perplexity"
    ] == pytest.approx(2**1.75)
    assert run("perplexity", log_probabilities=[-1, -3], base="10")["perplexity"] == pytest.approx(
        100
    )
    assert run("perplexity", loss=2)["perplexity"] == pytest.approx(math.e**2)
    assert run("perplexity", loss=2, base=2, tokens=8, characters=32)[
        "bits_per_character"
    ] == pytest.approx(0.5)
    assert "at most 0" in bad("perplexity", log_probabilities=[0.5])
    assert "above 0" in bad("perplexity", probabilities=[0])
    assert "tokens" in bad("perplexity", loss=2, characters=10)


def test_distances() -> None:
    p, q = [0.5, 0.5, 0], [0.25, 0.5, 0.25]
    r = run("distribution_distance", p=p, q=[1, 2, 1])
    assert (
        r["kl_pq_bits"] == pytest.approx(0.5)
        and r["kl_qp_bits"] is None
        and r["total_variation"] == 0.25
    )
    m = [0.375, 0.5, 0.125]
    js = (
        sum(a * math.log2(a / c) for a, c in zip(p, m, strict=True) if a) / 2
        + sum(b * math.log2(b / c) for b, c in zip(q, m, strict=True)) / 2
    )
    assert r["jensen_shannon_bits"] == pytest.approx(js) and r[
        "jensen_shannon_distance"
    ] == pytest.approx(math.sqrt(js))
    assert r["hellinger"] == pytest.approx(
        math.sqrt(1 - sum(math.sqrt(a * b) for a, b in zip(p, q, strict=True)))
    )
    assert r["acceptance_as_draft"] == 0.75 and r["same_first"] is False
    assert "infinite" in warned("distribution_distance", p=p, q=q)
    same = run("distribution_distance", p_logits=[1, 2, 3], q_logits=[11, 12, 13])
    assert same["kl_pq_bits"] == pytest.approx(0, abs=1e-12) and same["same_first"] is True
    assert "same number" in bad("distribution_distance", p=[1, 2], q=[1])


# ---------------------------------------------------------------- beam_search


def _all_texts(start: list, table: list, length: int) -> dict[tuple, float]:
    out = {}
    for seq in itertools.product(range(len(start)), repeat=length):
        v = start[seq[0]]
        for a, b in itertools.pairwise(seq):
            v *= table[a][b]
        out[tuple(k + 1 for k in seq)] = v
    return out


def test_wide_beams_find_the_best_text() -> None:
    rng = np.random.default_rng(8)
    start, table = rng.dirichlet(np.ones(4)).tolist(), rng.dirichlet(np.ones(4) / 3, 4).tolist()
    texts = _all_texts(start, table, 5)
    best = max(texts, key=lambda k: texts[k])
    r = run("beam_search", start=start, transitions=table, length=5, beams=256)
    assert tuple(r["sequence"]) == best and r["probability"] == pytest.approx(texts[best])
    seq = [int(np.argmax(start))]
    for _ in range(4):
        seq.append(int(np.argmax(table[seq[-1]])))
    assert r["greedy_sequence"] == [k + 1 for k in seq]
    assert r["greedy_probability"] == pytest.approx(texts[tuple(k + 1 for k in seq)])


def test_a_beam_beats_the_greedy_choice_and_length_counts() -> None:
    # 0.6 x 0.5 = 0.30 against 0.4 x 0.9 = 0.36
    r = run(
        "beam_search",
        start=[0.6, 0.4, 0],
        transitions=[[0.5, 0, 0.5], [0.05, 0.05, 0.9], [0, 0, 1]],
        length=2,
    )
    assert (
        r["sequence"] == [2, 3]
        and r["probability"] == pytest.approx(0.36)
        and r["greedy_probability"] == pytest.approx(0.3)
    )
    # token 3 closes the text: 0.3 at once, or 0.7 x 0.6 x 0.6 = 0.252 with three tokens
    p = {
        "start": [0.7, 0, 0.3],
        "transitions": [[0.6, 0, 0.4], [0, 0, 1], [0, 0, 1]],
        "length": 3,
        "beams": 9,
        "end": 3,
    }
    assert run("beam_search", **p)["sequence"] == [3]
    assert run("beam_search", **p, length_penalty=1)["sequence"] == [1, 1, 1]
    assert "a row for each" in bad("beam_search", start=[1, 0], transitions=[[1, 0]], length=2)
    assert "between 0 and 1" in bad(
        "beam_search", start=[2, 0], transitions=[[1, 0], [0, 1]], length=2
    )
    assert "probability 0" in bad(
        "beam_search", start=[0, 1], transitions=[[1, 0], [0, 0]], length=2
    )


# ---------------------------------------------------------------- calibration


def test_calibration_answer_by_answer() -> None:
    rng = random.Random(2)
    conf = [rng.randint(0, 20) / 20 for _ in range(200)]
    right = [int(rng.random() < c * 0.8) for c in conf]
    bins: dict[int, list[int]] = {}
    for i, c in enumerate(conf):
        k = next(b for b in range(5) if Fraction(c).limit_denominator(20) <= Fraction(b + 1, 5))
        bins.setdefault(k, []).append(i)
    gaps = {k: abs(sum(conf[i] - right[i] for i in v)) / len(v) for k, v in bins.items()}
    r = run("calibration", confidences=conf, correct=right, bins=5)
    assert r["expected_calibration_error"] == pytest.approx(
        sum(len(bins[k]) / 200 * g for k, g in gaps.items())
    )
    assert r["maximum_calibration_error"] == pytest.approx(max(gaps.values()))
    assert [b["count"] for b in r["bins"]] == [len(bins[k]) for k in sorted(bins)]
    assert r["brier_score"] == pytest.approx(
        sum((c - y) ** 2 for c, y in zip(conf, right, strict=True)) / 200
    )
    assert r["accuracy"] == sum(right) / 200 and r["mean_confidence"] == pytest.approx(
        sum(conf) / 200
    )
    two = run("calibration", confidences=[0.8, 0.4], correct=[1, 0])
    assert two["log_loss"] == pytest.approx(-(math.log(0.8) + math.log(0.6)) / 2)
    assert run("calibration", confidences=[1], correct=[0])["log_loss"] is None
    shy = run("calibration", confidences=[0.2, 0.2], correct=[1, 1])
    assert shy["expected_calibration_error"] == pytest.approx(0.8) and shy[
        "maximum_calibration_error"
    ] == pytest.approx(0.8)
    assert "1 or 0" in bad("calibration", confidences=[0.5], correct=[0.5])
    assert "between 0 and 1" in bad("calibration", confidences=[80], correct=[1])


# ---------------------------------------------------------------- compare_models


def test_paired_comparison() -> None:
    r = run("compare_models", both=250, only_a=14, only_b=5, neither=1)
    tail = sum(math.comb(19, i) for i in range(14, 20)) / 2**19
    assert r["p_value"] == pytest.approx(2 * tail) and r["significant"] is (2 * tail < 0.05)
    assert r["accuracy_a"] == pytest.approx(264 / 270) and r["accuracy_b"] == pytest.approx(
        255 / 270
    )
    z = 1.959963984540054
    for k, name in ((264, "interval_a"), (255, "interval_b")):
        for lim in r[name]:  # the limits of Wilson solve (k/n - x)^2 = z^2 x (1 - x) / n
            assert (k / 270 - lim) ** 2 == pytest.approx(z**2 * lim * (1 - lim) / 270)
        assert r[name][0] < k / 270 < r[name][1]
    assert r["difference"] == pytest.approx(9 / 270)
    assert r["difference_interval"][1] - 9 / 270 == pytest.approx(
        z * math.sqrt(19 - 81 / 270) / 270
    )
    assert r["chi_square_p_value"] == pytest.approx(math.erfc(math.sqrt((9 - 1) ** 2 / 19 / 2)))
    a, b = [1, 1, 0, 1, 0], [1, 0, 1, 0, 0]
    lists = run("compare_models", a=a, b=b)
    assert (lists["only_a"], lists["only_b"], lists["accuracy_a"], lists["accuracy_b"]) == (
        2,
        1,
        0.6,
        0.4,
    )
    assert lists["p_value"] == 1 and lists["significant"] is False
    assert run("compare_models", a=[1, 0], b=[1, 0])["p_value"] == 1
    assert (
        run("compare_models", both=0, only_a=9, only_b=0, neither=0, confidence=0.999)[
            "significant"
        ]
        is False
    )
    assert "same questions" in bad("compare_models", a=[1], b=[1, 0])
    assert "No questions" in bad("compare_models", both=0, only_a=0, only_b=0, neither=0)


# ---------------------------------------------------------------- arena_rating


def test_elo_and_bradley_terry() -> None:
    r = run("arena_rating", rating_a=1900, rating_b=1500, score=0, k_factor=20)
    assert r["expected_a"] == pytest.approx(10 / 11)  # 400 points: odds of 10 to 1
    assert r["new_rating_a"] == pytest.approx(1900 - 200 / 11) and r[
        "new_rating_b"
    ] == pytest.approx(1500 + 200 / 11)
    w = [[0, 7, 9, 3], [3, 0, 6, 4], [1, 4, 0, 5], [2, 2.5, 3, 0]]
    t = run("arena_rating", wins=w, names=["a", "b", "c", "d"], mean_rating=1000)
    x = [t["ratings"][k] for k in "abcd"]
    assert sum(x) / 4 == pytest.approx(1000) and list(t["ratings"].values()) == sorted(
        x, reverse=True
    )
    for i in range(4):  # most likely ratings: expected wins = wins
        e = [1 / (1 + 10 ** ((x[j] - x[i]) / 400)) for j in range(4)]
        assert sum((w[i][j] + w[j][i]) * e[j] for j in range(4) if j != i) == pytest.approx(
            sum(w[i])
        )
        assert t["expected_scores"][i] == pytest.approx(e)
        assert t["win_rates"][i] == pytest.approx(
            sum(w[i]) / sum(w[i][j] + w[j][i] for j in range(4))
        )
    assert "no limit" in bad("arena_rating", wins=[[0, 3], [0, 0]])
    assert "diagonal" in bad("arena_rating", wins=[[1, 3], [1, 0]])
    assert "0.5 for a draw" in bad("arena_rating", rating_a=1, rating_b=2, score=2)


# ---------------------------------------------------------------- text_overlap


def test_bleu_example_of_nltk() -> None:
    hyp = "It is a guide to action which ensures that the military always obeys the commands of the party"
    refs = [
        "It is a guide to action that ensures that the military will forever heed Party commands",
        "It is the guiding principle which guarantees the military forces always being under the command of the Party",
        "It is the practical guide for the army always to heed the directions of the party",
    ]
    assert run("text_overlap", candidate=hyp, references=refs)["bleu"] == pytest.approx(
        0.5046, abs=5e-5
    )


def test_overlaps_by_hand() -> None:
    # Papineni: "the" is clipped to the 2 of the reference
    r = run(
        "text_overlap",
        candidate="the the the the the the the",
        references="the cat is on the mat",
        max_n=1,
    )
    assert (
        r["ngram_precisions"] == pytest.approx([2 / 7])
        and r["brevity_penalty"] == 1
        and r["bleu"] == pytest.approx(2 / 7)
    )
    twice = run("text_overlap", candidate="a a a a", references=["a b", "a c"], max_n=1)
    assert twice["ngram_precisions"] == [0.25]  # the largest count in one reference, not the sum
    r = run(
        "text_overlap", candidate="the cat sat mat", references="the cat is on the mat", max_n=2
    )
    assert r["brevity_penalty"] == pytest.approx(math.exp(1 - 6 / 4))
    assert r["bleu"] == pytest.approx(math.exp(-0.5) * math.sqrt(3 / 4 * 1 / 3))
    assert r["rouge_1"] == pytest.approx({"precision": 3 / 4, "recall": 3 / 6, "f1": 0.6})
    assert r["rouge_2"] == pytest.approx({"precision": 1 / 3, "recall": 1 / 5, "f1": 0.25})
    assert r["rouge_l"] == pytest.approx({"precision": 3 / 4, "recall": 3 / 6, "f1": 0.6})
    assert r["edit_distance"] == 3 and r["error_rate"] == 0.5 and r["exact_match"] is False
    assert (
        run("text_overlap", candidate="a b c d", references="a c b d", max_n=1)["rouge_l"][
            "precision"
        ]
        == 0.75
    )
    c = run(
        "text_overlap",
        candidate="Kitten",
        references=["sitting", "xxxxxxxx"],
        unit="character",
        case="ignore",
    )
    assert c["edit_distance"] == 3 and c["error_rate"] == pytest.approx(3 / 7) and c["bleu"] == 0
    assert (
        run("text_overlap", candidate="A b", references=["c", "a B"], case="ignore")["exact_match"]
        is True
    )
    assert "empty" in bad("text_overlap", candidate=" ", references="a")


# ---------------------------------------------------------------- pass_at_k and judge_agreement


def test_pass_at_k_over_every_choice() -> None:
    n, c = [6, 5, 7], [2, 0, 6]
    for k in (1, 2, 3):
        by = [
            np.mean([any(i < y for i in pick) for pick in itertools.combinations(range(x), k)])
            for x, y in zip(n, c, strict=True)
        ]
        r = run("pass_at_k", samples=n, correct=c, k=k)
        assert r["by_problem"] == pytest.approx(by) and r["pass_at_k"] == pytest.approx(np.mean(by))
    assert run("pass_at_k", samples=6, correct=[2, 6], k=1)["pass_at_k"] == pytest.approx(2 / 3)
    ways = list(itertools.product([0, 1], repeat=5))
    prob = [0.6 ** sum(w) * 0.4 ** (5 - sum(w)) for w in ways]
    r = run("pass_at_k", probability=0.6, k=5)
    assert r["at_least_one"] == pytest.approx(
        sum(p for p, w in zip(prob, ways, strict=True) if any(w))
    )
    assert r["majority"] == pytest.approx(
        sum(p for p, w in zip(prob, ways, strict=True) if sum(w) >= 3)
    )
    assert r["all"] == pytest.approx(0.6**5) and r["expected_tries"] == pytest.approx(5 / 3)
    assert run("pass_at_k", probability=0.5, k=4)["majority"] == pytest.approx(5 / 16)
    assert "at most params.samples" in bad("pass_at_k", samples=5, correct=6, k=1)
    assert "at most params.samples" in bad("pass_at_k", samples=5, correct=3, k=6)


def test_kappa() -> None:
    # 20 + 15 of 50 agree; by chance 25 x 30 / 50 + 25 x 20 / 50 = 25: kappa 0.4
    r = run("judge_agreement", table=[[20, 5], [10, 15]])
    assert (
        r["agreement"] == 0.7
        and r["agreement_by_chance"] == 0.5
        and r["kappa"] == pytest.approx(0.4)
        and r["answers"] == 50
    )
    a, b = [1, 2, 3, 3, 10, 2, 1], [1, 3, 3, 1, 10, 2, 2]
    marks = [1, 2, 3, 10]
    for how, f in (
        ("none", lambda x: x > 0),
        ("linear", lambda x: x),
        ("quadratic", lambda x: x * x),
    ):
        seen = sum(f(abs(marks.index(x) - marks.index(y))) for x, y in zip(a, b, strict=True)) / 7
        chance = sum(f(abs(marks.index(x) - marks.index(y))) for x in a for y in b) / 49
        got = run("judge_agreement", a=a, b=b, weights=how)
        assert got["kappa"] == pytest.approx(1 - seen / chance) and got["labels"] == [
            "1",
            "2",
            "3",
            "10",
        ]
    assert run("judge_agreement", a=["yes"], b=["yes"])["kappa"] is None
    assert "square" in bad("judge_agreement", table=[[1, 2]])
    assert "two judges" in bad("judge_agreement", a=[1], b=[1, 2])
