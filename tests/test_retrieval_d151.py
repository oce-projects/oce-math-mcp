"""Embeddings and search, level 38 (D151).

Expected values come from methods independent of the code's formulas: loops over words, tokens and pairs; exact fractions for
the metrics; the bytes of arrays for the indexes; the worked nDCG example of Wikipedia (Discounted cumulative gain).
"""

from __future__ import annotations

import math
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


def cos(a: list, b: list) -> float:
    return sum(x * y for x, y in zip(a, b, strict=True)) / math.hypot(*a) / math.hypot(*b)


def test_drawer_and_level_38() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "retrieval")
    assert d.parent == "eng_calc" and len(d.ops) == 10
    assert next(x for x in levels.LEVELS if x.number == 38).tools == ("retrieval",)


# ---------------------------------------------------------------- vector_similarity and mmr_select

Q = [1.0, 2.0, 0.5]
M = [[2.0, 4.0, 1.0], [1.0, 2.0, 0.0], [3.0, -1.0, 9.0], [1.0, 1.8, 0.5]]


def test_similarity() -> None:
    c = run("vector_similarity", query=Q, vectors=M, names=["a", "b", "c", "d"])
    want = {n: cos(Q, m) for n, m in zip("abcd", M, strict=True)}
    assert c["ranking"] == sorted(want, key=lambda k: -want[k])
    assert c["scores"] == pytest.approx(sorted(want.values(), reverse=True))
    assert c["angles_degrees"][1:] == pytest.approx(
        [math.degrees(math.acos(v)) for v in c["scores"][1:]]
    )
    assert c["norms"] == pytest.approx([math.hypot(*m) for m in M]) and c[
        "query_norm"
    ] == pytest.approx(math.hypot(*Q))
    d = run("vector_similarity", query=Q, vectors=M, metric="dot", top=2)
    assert d["ranking"] == ["1", "3"] and d["scores"] == [10.5, 5.5]
    e = run("vector_similarity", query=Q, vectors=M, metric="euclidean")
    assert (
        e["ranking"][0] == "4"
        and e["scores"][0] == pytest.approx(0.2)
        and e["euclidean"][0] == pytest.approx(math.dist(Q, M[0]))
    )
    short = run("vector_similarity", query=Q, vectors=M, dimensions=2)
    assert short["scores"][-1] == pytest.approx(cos(Q[:2], M[2][:2]))
    assert "no direction" in bad("vector_similarity", query=[0, 0], vectors=[[1, 2]])
    assert "as long as" in bad("vector_similarity", query=[1, 0], vectors=[[1]])
    assert "different name" in bad(
        "vector_similarity", query=[1], vectors=[[1], [2]], names=["a", "a"]
    )


def test_mmr_step_by_step() -> None:
    rng = np.random.default_rng(6)
    m, q = rng.normal(size=(8, 4)).tolist(), rng.normal(size=4).tolist()
    chosen: list[int] = []
    for _ in range(4):
        value = {
            i: 0.6 * cos(q, m[i]) - 0.4 * max((cos(m[i], m[j]) for j in chosen), default=0)
            for i in range(8)
            if i not in chosen
        }
        chosen.append(max(value, key=lambda i: value[i]))
    r = run("mmr_select", query=q, vectors=m, count=4, balance=0.6)
    assert r["chosen"] == [str(i + 1) for i in chosen] and r["scores"][-1] == pytest.approx(
        value[chosen[-1]]
    )
    assert r["similarity_to_query"] == pytest.approx([cos(q, m[i]) for i in chosen])
    near = run("mmr_select", query=q, vectors=m, count=20, balance=1)
    assert near["chosen"] == run("vector_similarity", query=q, vectors=m)["ranking"]


# ---------------------------------------------------------------- bm25_scores

DOCS = [
    "The cat sat on the mat",
    "The dog chased the cat, the cat ran",
    "Birds fly",
    "A mat for a dog and a bird",
]


def test_bm25_word_by_word() -> None:
    lists = [d.lower().replace(",", "").split() for d in DOCS]
    mean = sum(map(len, lists)) / 4
    want = []
    for d in lists:
        s = 0.0
        for t in ("cat", "mat"):
            n, f = sum(t in x for x in lists), d.count(t)
            s += (
                math.log(1 + (4 - n + 0.5) / (n + 0.5))
                * f
                * 2.2
                / (f + 1.2 * (0.25 + 0.75 * len(d) / mean))
            )
        want.append(s)
    r = run("bm25_scores", query="Cat mat", documents=DOCS)
    assert r["scores"] == pytest.approx(sorted(want, reverse=True)) and r["ranking"][0] == str(
        want.index(max(want)) + 1
    )
    assert r["mean_length"] == mean and r["documents_with_word"] == {"cat": 2, "mat": 2}
    plain = run("bm25_scores", query=["cat"], documents=DOCS, k1=0, b=0)
    assert plain["scores"][:2] == pytest.approx([math.log(2)] * 2)  # presence only
    assert plain["idf"] == pytest.approx({"cat": math.log(2)})
    twice = run("bm25_scores", query="cat cat", documents=DOCS)["scores"][0]
    assert twice == pytest.approx(2 * run("bm25_scores", query="cat", documents=DOCS)["scores"][0])


def test_tf_idf() -> None:
    lists = [d.lower().replace(",", "").split() for d in DOCS]
    words = sorted({w for d in lists for w in d})
    idf = [math.log(5 / (1 + sum(w in d for d in lists))) + 1 for w in words]
    v = [[d.count(w) * i for w, i in zip(words, idf, strict=True)] for d in lists]
    q = [["cat", "ran"].count(w) * i for w, i in zip(words, idf, strict=True)]
    r = run("bm25_scores", query="cat ran", documents=DOCS, method="tf_idf")
    assert r["scores"] == pytest.approx(sorted((cos(q, x) for x in v), reverse=True))
    assert "k1" in bad("bm25_scores", query="cat", documents=DOCS, method="tf_idf", k1=1)
    assert "with words" in bad("bm25_scores", query="?", documents=DOCS)


# ---------------------------------------------------------------- rank_fusion


def test_fusion() -> None:
    a, b = ["x", "y", "z"], ["y", "w", "x"]
    want = {
        "x": Fraction(1, 61) + Fraction(1, 63),
        "y": Fraction(1, 62) + Fraction(1, 61),
        "z": Fraction(1, 63),
        "w": Fraction(1, 62),
    }
    r = run("rank_fusion", rankings=[a, b])
    assert r["ranking"] == ["y", "x", "w", "z"] and r["found_by"] == [2, 2, 1, 1]
    assert r["scores"] == pytest.approx([float(want[k]) for k in r["ranking"]])
    w = run("rank_fusion", rankings=[a, b], k=1, weights=[3, 1])
    assert w["ranking"][0] == "x" and w["scores"][0] == pytest.approx(3 / 2 + 1 / 4)
    s = run(
        "rank_fusion", scores=[{"x": 10, "y": 5, "z": 0}, {"y": 0.9, "x": 0.8}], weights=[1, 0.4]
    )
    assert s["ranking"] == ["x", "y", "z"] and s["scores"] == pytest.approx([1, 0.9, 0])
    assert run("rank_fusion", scores=[{"x": 5}])["scores"] == [1]
    assert "twice" in bad("rank_fusion", rankings=[["a", "a"]])
    assert "each search" in bad("rank_fusion", rankings=[["a"]], weights=[1, 2])


# ---------------------------------------------------------------- retrieval_metrics


def test_ndcg_of_wikipedia() -> None:
    # grades 3, 2, 3, 0, 1, 2 in the order shown, and 3 and 2 not shown: linear DCG@6 6.861, best 8.740, nDCG 0.785
    grades = {"a": 3, "b": 2, "c": 3, "d": 0, "e": 1, "f": 2, "g": 3, "h": 2}
    r = run(
        "retrieval_metrics",
        rankings=["a", "b", "c", "d", "e", "f"],
        relevant=grades,
        k=6,
        gain="linear",
    )
    assert r["ndcg"] == pytest.approx(0.785, abs=5e-4)
    e = run("retrieval_metrics", rankings=["b", "a"], relevant={"a": 2, "b": 1}, k=2)
    assert e["ndcg"] == pytest.approx((1 + 3 / math.log2(3)) / (3 + 1 / math.log2(3)))


def test_metrics_by_hand() -> None:
    r = run(
        "retrieval_metrics",
        rankings=[["a", "b", "c", "d", "e"], ["x", "y", "z"]],
        relevant=[["b", "d", "q"], ["n"]],
        k=4,
    )
    one = r["by_query"][0]
    assert (
        one["precision"] == 0.5
        and one["recall"] == pytest.approx(2 / 3)
        and one["reciprocal_rank"] == 0.5
        and one["hit"] == 1
    )
    assert one["average_precision"] == pytest.approx((1 / 2 + 2 / 4) / 3)
    best = 1 + 1 / math.log2(3) + 1 / 2
    assert one["ndcg"] == pytest.approx((1 / math.log2(3) + 1 / math.log2(5)) / best)
    assert r["by_query"][1] == {
        "precision": 0,
        "recall": 0,
        "hit": 0,
        "reciprocal_rank": 0,
        "average_precision": 0,
        "ndcg": 0,
    }
    assert r["recall"] == pytest.approx(1 / 3) and r["queries"] == 2 and r["hit"] == 0.5
    # one place, three right items: precision and average precision at 1
    k1 = run("retrieval_metrics", rankings=["b", "z"], relevant=["b", "c", "d"], k=1)
    assert k1["average_precision"] == 1 and k1["recall"] == pytest.approx(1 / 3)
    assert run("retrieval_metrics", rankings=["b", "z"], relevant="z")["reciprocal_rank"] == 0.5
    assert "right item" in bad("retrieval_metrics", rankings=["a"], relevant=[])
    assert "each query" in bad("retrieval_metrics", rankings=[["a"], ["b"]], relevant=[["a"]])


# ---------------------------------------------------------------- index_size and search_cost


def test_metrics_at_the_edges() -> None:
    late = run("retrieval_metrics", rankings=["a", "b", "c"], relevant=["c"], k=2)
    assert late["recall"] == 0 and late["reciprocal_rank"] == 0  # found, but after the first two
    short = run("retrieval_metrics", rankings=["a"], relevant={"a": 1, "b": 0}, k=4)
    assert short["precision"] == 0.25 and short["recall"] == 1  # grade 0 is not a right item


def test_index_bytes() -> None:
    n, d = 1_000_000, 768
    row = {
        "flat": np.zeros(d, np.float32),
        "half": np.zeros(d, np.float16),
        "int8": np.zeros(d, np.int8),
        "binary": np.packbits(np.zeros(d, bool)),
    }
    for kind, a in row.items():
        r = run("index_size", vectors=n, dimensions=d, kind=kind, text_bytes=1000)
        assert r["bytes_per_vector"] == a.nbytes and r["index_bytes"] == n * a.nbytes
        assert r["compression"] == pytest.approx(3072 / a.nbytes) and r["with_text_bytes"] == n * (
            a.nbytes + 1000
        )
    # FAISS: HNSW 4 d + 2 M links of 4 bytes; IVF 4 d + 8
    assert (
        run("index_size", vectors=n, dimensions=d, kind="hnsw", links=16)["bytes_per_vector"]
        == 3072 + 128
    )
    ivf = run("index_size", vectors=n, dimensions=d, kind="ivf", lists=4096)
    assert ivf["bytes_per_vector"] == 3080 and ivf["shared_bytes"] == 4096 * 3072
    pq = run("index_size", vectors=n, dimensions=d, kind="pq", parts=96)
    assert (
        pq["bytes_per_vector"] == 96 and pq["shared_bytes"] == 96 * 256 * 8 * 4
    )  # 256 centres of 8 numbers a part
    both = run(
        "index_size", vectors=n, dimensions=d, kind="ivf_pq", parts=96, code_bits=4, lists=100
    )
    assert both["bytes_per_vector"] == 48 + 8 and both["shared_bytes"] == 16 * 768 * 4 + 100 * 3072
    assert both["index_gib"] == pytest.approx(both["index_bytes"] / 2**30)
    assert "divide" in bad("index_size", vectors=n, dimensions=d, kind="pq", parts=100)


def test_search_cost() -> None:
    p = {"vectors": 1_000_000, "dimensions": 1000, "bandwidth": [40, "GB/s"]}
    r = run("search_cost", **p, queries=50)
    assert (
        r["bytes_read"] == 4e9
        and r["time"] == pytest.approx(0.1)
        and r["total_time"] == pytest.approx(5)
    )
    assert r["queries_per_second"] == pytest.approx(10) and r["share_of_vectors"] == 1
    i = run("search_cost", **p, lists=2000, probes=10, bytes_per_value=1)
    assert i["comparisons"] == 2000 + 10 * 500 and i["bytes_read"] == 7e6
    lists = np.arange(1, 20_000)
    assert i["best_lists"] == lists[np.argmin(lists + 1e7 / lists)]
    assert i["comparisons_with_best_lists"] == pytest.approx(np.min(lists + 1e7 / lists), rel=1e-6)
    h = run("search_cost", vectors=1_000_000, links=16, search_width=100)
    assert h["levels"] == 5 and h["vectors_by_level"] == pytest.approx(
        [1e6 / 16**k for k in range(5)]
    )
    assert h["comparisons"] == 100 * 32 + 4 * 16
    assert run("search_cost", vectors=100, links=16)["comparisons"] == 100
    assert "at most params.lists" in bad("search_cost", vectors=10, lists=2, probes=3)
    assert "not both" in bad("search_cost", vectors=10, lists=2, links=3)
    assert "lists" in bad("search_cost", vectors=10, probes=3)


# ---------------------------------------------------------------- product_quantization


def test_product_quantization() -> None:
    rng = np.random.default_rng(9)
    books = [rng.normal(size=(5, 2)), rng.normal(size=(4, 3))]
    x, q = rng.normal(size=(6, 5)), rng.normal(size=5)
    r = run(
        "product_quantization",
        vectors=x.tolist(),
        codebooks=[b.tolist() for b in books],
        query=q.tolist(),
    )
    for row, code, back, near, true in zip(
        x, r["codes"], r["restored"], r["estimated_distances"], r["true_distances"], strict=True
    ):
        want = [
            min(range(len(b)), key=lambda c: math.dist(part, b[c]))
            for part, b in ((row[:2], books[0]), (row[2:], books[1]))
        ]
        assert code == [c + 1 for c in want]
        centre = [*books[0][want[0]], *books[1][want[1]]]
        assert (
            back == pytest.approx(centre)
            and near == pytest.approx(math.dist(q, centre) ** 2)
            and true == pytest.approx(math.dist(q, row) ** 2)
        )
    assert r["bits_per_vector"] == 3 + 2 and r["mse"] == pytest.approx(
        np.mean((x - np.array(r["restored"])) ** 2)
    )
    assert r["tables"][1] == pytest.approx([math.dist(q[2:], c) ** 2 for c in books[1]])
    assert "add up" in bad("product_quantization", vectors=[[1, 2, 3]], codebooks=[[[1, 2]]])
    assert "as long as" in bad(
        "product_quantization", vectors=[[1, 2]], codebooks=[[[1, 2]]], query=[1]
    )


# ---------------------------------------------------------------- maxsim_score and contrastive_loss


def test_maxsim() -> None:
    q, d = [[1, 0], [1, 1]], [[2, 0.1], [0, 3], [1, 2]]
    r = run("maxsim_score", query=q, document=d)
    best = [max(cos(a, b) for b in d) for a in q]
    assert (
        r["best_similarity"] == pytest.approx(best)
        and r["score"] == pytest.approx(sum(best))
        and r["mean"] == pytest.approx(sum(best) / 2)
    )
    assert r["best_token"] == [1, 3]
    assert run("maxsim_score", query=q, document=d, normalize="no")["best_similarity"] == [2, 3]


def test_contrastive_loss() -> None:
    s = [[0.9, 0.1, 0.3], [0.2, 0.1, 0.7]]

    def side(rows: list) -> float:
        return -sum(
            math.log(math.exp(r[i] / 0.2) / sum(math.exp(v / 0.2) for v in r))
            for i, r in enumerate(rows)
        ) / len(rows)

    r = run("contrastive_loss", similarities=s, temperature=0.2)
    assert (
        r["loss"] == pytest.approx(side(s))
        and r["accuracy"] == 0.5
        and r["loss_by_chance"] == pytest.approx(math.log(3))
    )
    assert r["right_probability"][0] == pytest.approx(
        math.exp(4.5) / sum(math.exp(v * 5) for v in s[0])
    )
    square = [r[:2] for r in s]
    both = run("contrastive_loss", similarities=square, temperature=0.2, symmetric="yes")
    assert both["loss"] == pytest.approx(
        (side(square) + side([list(c) for c in zip(*square, strict=True)])) / 2
    )
    q, d = [[1, 0], [1, 1]], [[2, 0.1], [0, 3]]
    v = run("contrastive_loss", queries=q, documents=d)
    table = [[cos(a, b) for b in d] for a in q]
    assert v["loss"] == pytest.approx(
        run("contrastive_loss", similarities=table, temperature=0.05)["loss"]
    )
    assert "own document" in bad("contrastive_loss", similarities=[[1], [2]])
    assert "as many" in bad("contrastive_loss", similarities=s, symmetric="yes")
