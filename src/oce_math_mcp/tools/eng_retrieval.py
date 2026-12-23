"""eng_calc: embeddings and search, level 38 (D151).

Sources: BM25 as in Apache Lucene (BM25Similarity): idf = ln(1 + (N - n + 0.5) / (n + 0.5)), k1 1.2, b 0.75; G. Cormack,
C. Clarke, S. Buettcher, Reciprocal Rank Fusion (SIGIR 2009): sum of 1 / (60 + rank); K. Jarvelin, J. Kekalainen (2002): nDCG;
bytes a vector of the indexes: wiki of FAISS (flat 4 d, IVF 4 d + 8, HNSW 4 d + 8 M, PQ codes); H. Jegou et al. (2011) and
J. Johnson et al. (arXiv 1702.08734): product quantization and inverted lists;
Y. Malkov, D. Yashunin (arXiv 1603.09320): levels of
HNSW, 1 / ln M; O. Khattab, M. Zaharia, ColBERT (arXiv 2004.12832): MaxSim; A. Kusupati et al. (arXiv 2205.13147): Matryoshka,
the first dimensions of an embedding; J. Carbonell, J. Goldstein (1998): maximal marginal relevance; A. van den Oord et al.
(arXiv 1807.03748): InfoNCE.
"""

from __future__ import annotations

import itertools
import math
import re
from collections import Counter
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_arch import _matrix, _softmax, _yes
from .eng_base import choice, fmt_sig, need, one_of, op, qty
from .eng_llm import _bad, _count, _seconds
from .eng_parallel import _share
from .eng_quant import _vector

_ROWS = 2000


def _unit(x: np.ndarray, key: str) -> np.ndarray:
    size = np.linalg.norm(x, axis=-1, keepdims=True)
    if np.any(size == 0):
        raise _bad(f"params.{key}: a vector of zeros has no direction.")
    return x / size


def _names(p: dict[str, Any], n: int) -> list[str]:
    v = p.get("names")
    if v is None:
        return [str(i + 1) for i in range(n)]
    if not isinstance(v, list) or len(v) != n or len({str(x) for x in v}) != n:
        raise _bad("params.names: a different name for each item.")
    return [str(x) for x in v]


# ------------------------------------------------------------------ vector_similarity and mmr_select


@op("vector_similarity", ("query", "vectors", "metric", "dimensions", "top", "names"))
def _similarity(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q = _vector(p, "query", 4096)
    m = _matrix(p, "vectors", None, _ROWS)
    if m.shape[1] != len(q):
        raise _bad("params.vectors: rows as long as params.query.")
    d = _count(p, "dimensions", len(q))
    if d > len(q):
        raise _bad("params.dimensions must be at most the length of the vectors.")
    q, m = q[:d], m[:, :d]
    names = _names(p, len(m))
    how = choice(p, "metric", ("cosine", "dot", "euclidean"), "cosine")
    dots = m @ q
    gaps = np.linalg.norm(m - q, axis=1)
    score = (
        np.clip(_unit(m, "vectors") @ _unit(q, "query"), -1, 1)
        if how == "cosine"
        else dots
        if how == "dot"
        else gaps
    )
    order = np.argsort(score if how == "euclidean" else -score, kind="stable")[
        : _count(p, "top", 10)
    ]
    out: dict[str, Any] = {
        "ranking": [names[i] for i in order],
        "scores": [float(score[i]) for i in order],
        "dot": dots.tolist(),
        "euclidean": gaps.tolist(),
        "norms": np.linalg.norm(m, axis=1).tolist(),
        "query_norm": float(np.linalg.norm(q)),
    }
    if how == "cosine":
        out["angles_degrees"] = [math.degrees(math.acos(float(score[i]))) for i in order]
    ctx.formula = (
        "cosine = a b / (|a| |b|); for vectors of length 1: distance^2 = 2 - 2 cosine, so the three metrics "
        "give the same order"
    )
    ctx.formatted = f"Nearest: {out['ranking'][0]}, {how} {fmt_sig(out['scores'][0], 5)}."
    return out


@op("mmr_select", ("query", "vectors", "count", "balance", "names"))
def _mmr(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q = _unit(_vector(p, "query", 4096), "query")
    m = _matrix(p, "vectors", None, _ROWS)
    if m.shape[1] != len(q):
        raise _bad("params.vectors: rows as long as params.query.")
    m = _unit(m, "vectors")
    names, lam = _names(p, len(m)), _share(p, "balance", 0.5)
    near, among = m @ q, m @ m.T
    chosen: list[int] = []
    scores = []
    for _ in range(min(_count(p, "count", 5), len(m))):
        left = [i for i in range(len(m)) if i not in chosen]
        value = {
            i: lam * float(near[i])
            - (1 - lam) * (float(np.max(among[i, chosen])) if chosen else 0.0)
            for i in left
        }
        best = max(left, key=lambda i: value[i])
        chosen.append(best)
        scores.append(value[best])
    ctx.formula = "next = largest balance cos(query, d) - (1 - balance) max cos(d, those chosen); balance 1: only relevance"
    ctx.formatted = f"Chosen: {', '.join(names[i] for i in chosen)}."
    return {
        "chosen": [names[i] for i in chosen],
        "scores": scores,
        "similarity_to_query": [float(near[i]) for i in chosen],
    }


# ------------------------------------------------------------------ bm25_scores


def _terms(text: Any) -> list[str]:
    if isinstance(text, list) and all(isinstance(t, str) for t in text):
        return text
    if not isinstance(text, str):
        raise _bad("params.documents and params.query: texts, or lists of words.")
    return re.findall(r"\w+", text.lower())


@op("bm25_scores", ("query", "documents", "method", "k1", "b", "names", "top"))
def _bm25(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    docs = p.get("documents")
    if not isinstance(docs, list) or not 1 <= len(docs) <= _ROWS:
        raise _bad(f"params.documents: a list of 1 to {_ROWS} texts.")
    words = [_terms(d) for d in docs]
    ask = _terms(p.get("query"))
    if not ask or not any(words) or sum(map(len, words)) > 200_000:
        raise _bad("A query and documents with words are needed, 200000 words at most.")
    n, names = len(docs), _names(p, len(docs))
    counts = [Counter(w) for w in words]
    seen = Counter(t for c in counts for t in c)
    mean = sum(map(len, words)) / n
    if choice(p, "method", ("bm25", "tf_idf"), "bm25") == "bm25":
        k1 = qty(p, "k1", None, positive=False, default=1.2)
        assert k1 is not None
        if k1 < 0:
            raise _bad("params.k1 must be >= 0.")
        b = _share(p, "b", 0.75)
        idf = {t: math.log(1 + (n - seen[t] + 0.5) / (seen[t] + 0.5)) for t in set(ask)}
        score = [
            math.fsum(
                idf[t] * c[t] * (k1 + 1) / (c[t] + k1 * (1 - b + b * len(w) / mean))
                for t in ask
                if c[t]
            )
            for c, w in zip(counts, words, strict=True)
        ]
        ctx.formula = (
            "sum over the query words of ln(1 + (N - n + 0.5) / (n + 0.5)) f (k1 + 1) / (f + k1 (1 - b + b "
            "length / mean length))"
        )
    else:
        if p.get("k1") is not None or p.get("b") is not None:
            raise _bad('params.k1 and params.b go with method "bm25".')
        idf = {t: math.log((1 + n) / (1 + seen[t])) + 1 for t in {*seen, *ask}}
        q = {t: f * idf[t] for t, f in Counter(ask).items()}
        size = math.hypot(*q.values())
        score = [
            math.fsum(q[t] * c[t] * idf[t] for t in q)
            / size
            / math.hypot(*(f * idf[t] for t, f in c.items()))
            if c
            else 0.0
            for c in counts
        ]
        ctx.formula = "cosine of the vectors count x idf, idf = ln((1 + N) / (1 + n)) + 1"
    order = sorted(range(n), key=lambda i: -score[i])[: _count(p, "top", 10)]
    ctx.formatted = f"First: {names[order[0]]}, score {fmt_sig(score[order[0]], 5)}."
    return {
        "ranking": [names[i] for i in order],
        "scores": [score[i] for i in order],
        "idf": {t: idf[t] for t in dict.fromkeys(ask)},
        "documents_with_word": {t: seen[t] for t in dict.fromkeys(ask)},
        "mean_length": mean,
    }


# ------------------------------------------------------------------ rank_fusion


def _lists(p: dict[str, Any], key: str) -> list[list[str]]:
    raw = p.get(key)
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 1000
        or not all(isinstance(r, list) and len(r) <= 10_000 for r in raw)
    ):
        raise _bad(f"params.{key}: a list of rankings, each the list of its items from the first.")
    out = [[str(x) for x in r] for r in raw]
    if any(len(set(r)) != len(r) for r in out):
        raise _bad(f"params.{key}: an item appears twice in the same ranking.")
    return out


@op("rank_fusion", ("rankings", "scores", "k", "weights"))
def _fusion(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if one_of(p, ("rankings", "scores"), "the results") == "rankings":
        lists = _lists(p, "rankings")
        k = qty(p, "k", None, positive=False, default=60.0)
        assert k is not None
        if k < 0:
            raise _bad("params.k must be >= 0.")
        parts = [{x: 1 / (k + i) for i, x in enumerate(r, 1)} for r in lists]
        ctx.formula = "reciprocal rank fusion: sum of weight / (k + rank), rank from 1; nothing for a list without the item"
    else:
        raw = p["scores"]
        if not isinstance(raw, list) or not raw or not all(isinstance(r, dict) and r for r in raw):
            raise _bad('params.scores: a list of {"item": score}, one for each search.')
        parts = []
        for r in raw:
            v = {str(x): need({x: s}, x, None, positive=False) for x, s in r.items()}
            lo, hi = min(v.values()), max(v.values())
            parts.append({x: (s - lo) / (hi - lo) if hi > lo else 1.0 for x, s in v.items()})
        ctx.formula = "scores of each search brought to 0-1 (minimum to maximum), then the sum of weight x score"
    w = np.ones(len(parts)) if p.get("weights") is None else _vector(p, "weights")
    if len(w) != len(parts):
        raise _bad("params.weights: one for each search.")
    total: dict[str, float] = {}
    for f, part in zip(w.tolist(), parts, strict=True):
        for x, s in part.items():
            total[x] = total.get(x, 0.0) + f * s
    order = sorted(total, key=lambda x: -total[x])
    ctx.formatted = "Order: " + ", ".join(order[:10]) + "."
    return {
        "ranking": order,
        "scores": [total[x] for x in order],
        "found_by": [sum(x in part for part in parts) for x in order],
    }


# ------------------------------------------------------------------ retrieval_metrics


@op("retrieval_metrics", ("rankings", "relevant", "k", "gain"))
def _metrics(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw, rel = p.get("rankings"), p.get("relevant")
    if isinstance(raw, list) and raw and not isinstance(raw[0], list):
        raw, rel = [raw], [rel]  # one query
    lists = _lists({"rankings": raw}, "rankings")
    if not isinstance(rel, list) or len(rel) != len(lists):
        raise _bad(
            'params.relevant: for each query the list of the right items, or {"item": grade}.'
        )
    k = _count(p, "k", 10)
    power = choice(p, "gain", ("exponential", "linear"), "exponential") == "exponential"
    rows = []
    for r, right in zip(lists, rel, strict=True):
        if isinstance(right, dict):
            grade = {str(x): need({x: g}, x, None, positive=False) for x, g in right.items()}
        elif isinstance(right, list):
            grade = {str(x): 1.0 for x in right}
        else:
            grade = {str(right): 1.0}
        grade = {x: g for x, g in grade.items() if g > 0}
        if not grade:
            raise _bad("params.relevant: every query needs a right item.")
        top = r[:k]
        hits = [x in grade for x in top]
        first = next((i for i, h in enumerate(hits, 1) if h), None)

        def dcg(grades: list[float]) -> float:
            return math.fsum(
                (2**g - 1 if power else g) / math.log2(i + 1) for i, g in enumerate(grades, 1)
            )

        found = 0
        ap = 0.0
        for i, h in enumerate(hits, 1):
            found += h
            ap += found / i if h else 0.0
        rows.append(
            {
                "precision": found / k,
                "recall": found / len(grade),
                "hit": float(found > 0),
                "reciprocal_rank": 1 / first if first else 0.0,
                "average_precision": ap / min(len(grade), k),
                "ndcg": dcg([grade.get(x, 0.0) for x in top])
                / dcg(sorted(grade.values(), reverse=True)[:k]),
            }
        )
    mean = {name: math.fsum(r[name] for r in rows) / len(rows) for name in rows[0]}
    ctx.formula = (
        "over the first k: precision = found / k, recall = found / right items, reciprocal rank = 1 / place "
        "of the first right one, "
        "average precision = sum of the precisions at the right items / min(right items, k), nDCG = DCG / "
        "best DCG, gain 2^grade - 1 or grade"
    )
    ctx.formatted = (
        f"Recall@{k} {fmt_sig(mean['recall'], 4)}, MRR {fmt_sig(mean['reciprocal_rank'], 4)}, nDCG "
        f"{fmt_sig(mean['ndcg'], 4)}."
    )
    return {**mean, "queries": len(rows), "by_query": rows[:100]}


# ------------------------------------------------------------------ index_size and search_cost


@op(
    "index_size",
    (
        "vectors",
        "dimensions",
        "kind",
        "links",
        "parts",
        "code_bits",
        "lists",
        "id_bytes",
        "text_bytes",
    ),
)
def _size(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n, d = _count(p, "vectors"), _count(p, "dimensions")
    kind = choice(
        p, "kind", ("flat", "half", "int8", "binary", "ivf", "hnsw", "pq", "ivf_pq"), "flat"
    )
    ids = _count(p, "id_bytes", 8, lo=0)
    shared = 0
    if kind == "hnsw":
        each = 4 * d + 8 * _count(p, "links", 32)
    elif kind in ("pq", "ivf_pq"):
        parts, bits = _count(p, "parts", 8), _count(p, "code_bits", 8)
        if d % parts or bits > 16:
            raise _bad("params.parts must divide params.dimensions; params.code_bits at most 16.")
        each = math.ceil(parts * bits / 8)
        shared = 2**bits * d * 4  # the codebooks
    else:
        each = {"flat": 4 * d, "ivf": 4 * d, "half": 2 * d, "int8": d, "binary": math.ceil(d / 8)}[
            kind
        ]
    if kind in ("ivf", "ivf_pq"):
        each += ids
        shared += _count(p, "lists") * d * 4
    text = n * _count(p, "text_bytes", 0, lo=0)
    total = n * each + shared
    ctx.units = {"index_bytes": "B", "with_text_bytes": "B"}
    ctx.formula = (
        "bytes a vector: flat 4 d, half 2 d, int8 d, binary d / 8, IVF + the id, HNSW + 8 links (2 links of "
        "4 bytes, upper levels not counted), PQ codes"
    )
    ctx.formatted = f"{fmt_sig(total / 2**30, 5)} GiB, {each} bytes a vector."
    return {
        "bytes_per_vector": each,
        "shared_bytes": shared,
        "index_bytes": total,
        "index_gib": total / 2**30,
        "compression": 4 * d * n / total,
        "with_text_bytes": total + text,
    }


@op(
    "search_cost",
    (
        "vectors",
        "dimensions",
        "bytes_per_value",
        "bandwidth",
        "queries",
        "lists",
        "probes",
        "links",
        "search_width",
    ),
)
def _cost(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n = _count(p, "vectors")
    out: dict[str, Any] = {}
    looked = float(n)
    if p.get("lists") is not None:
        lists, probes = _count(p, "lists"), _count(p, "probes", 1)
        if probes > lists:
            raise _bad("params.probes must be at most params.lists.")
        looked = lists + n * probes / lists
        best = min(max(1.0, math.sqrt(n * probes)), float(n))
        out |= {"best_lists": round(best), "comparisons_with_best_lists": best + n * probes / best}
    elif p.get("probes") is not None:
        raise _bad("params.probes needs params.lists.")
    if p.get("links") is not None:
        if p.get("lists") is not None:
            raise _bad("Give params.lists (inverted lists) or params.links (HNSW), not both.")
        m = _count(p, "links", lo=2)
        # level l holds a vector with probability M^-l; the search looks at the 2 M neighbours of about search_width places
        levels = 1 + math.floor(math.log(n) / math.log(m))
        width = _count(p, "search_width", 64)
        looked = min(float(n), float(width * 2 * m + (levels - 1) * m))
        out |= {"levels": levels, "vectors_by_level": [n * m**-k for k in range(levels)]}
        ctx.warn(
            "For HNSW the comparisons are an upper estimate, search_width x 2 links: many neighbours are met twice."
        )
    out |= {"comparisons": looked, "share_of_vectors": looked / n}
    ctx.formatted = (
        f"{fmt_sig(looked, 5)} comparisons a query, {fmt_sig(100 * looked / n, 4)} % of the vectors"
    )
    if p.get("dimensions") is not None:
        data = (
            looked
            * _count(p, "dimensions")
            * (4.0 if p.get("bytes_per_value") is None else need(p, "bytes_per_value", None))
        )
        out["bytes_read"] = data
        ctx.units = {"bytes_read": "B"}
        if p.get("bandwidth") is not None:
            t = data / need(p, "bandwidth", "data_rate")
            out |= {
                "time": t,
                "queries_per_second": 1 / t,
                "total_time": t * _count(p, "queries", 1),
            }
            ctx.units |= {"time": "s", "total_time": "s"}
            ctx.formatted += f", at least {_seconds(t)}"
    ctx.formatted += "."
    ctx.formula = (
        "all: N; inverted lists: lists + N probes / lists, smallest with sqrt(N probes) lists; time = bytes "
        "read / bandwidth"
    )
    return out


# ------------------------------------------------------------------ product_quantization


@op("product_quantization", ("vectors", "codebooks", "query"))
def _pq(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x = _matrix(p, "vectors", None, _ROWS)
    raw = p.get("codebooks")
    if not isinstance(raw, list) or not 1 <= len(raw) <= 64:
        raise _bad("params.codebooks: for each part of the vector, the list of its centres.")
    books = [_matrix({"codebooks": b}, "codebooks", None, 256) for b in raw]
    ends = np.cumsum([0] + [b.shape[1] for b in books])
    if ends[-1] != x.shape[1]:
        raise _bad(
            "params.codebooks: the lengths of the parts must add up to the length of the vectors."
        )
    parts = [slice(a, b) for a, b in itertools.pairwise(ends)]
    codes = np.array(
        [
            np.argmin(((x[:, None, s] - b[None]) ** 2).sum(axis=2), axis=1)
            for s, b in zip(parts, books, strict=True)
        ]
    ).T
    back = np.concatenate([b[codes[:, i]] for i, b in enumerate(books)], axis=1)
    out: dict[str, Any] = {
        "codes": (codes + 1).tolist(),
        "restored": back.tolist(),
        "mse": float(np.mean((x - back) ** 2)),
        "bits_per_vector": sum(math.ceil(math.log2(len(b))) for b in books),
    }
    ctx.formatted = (
        f"{out['bits_per_vector']} bits a vector, mean squared error {fmt_sig(out['mse'], 5)}."
    )
    if p.get("query") is not None:
        q = _vector(p, "query", 1024)
        if len(q) != x.shape[1]:
            raise _bad("params.query: as long as the vectors.")
        table = [((q[s] - b) ** 2).sum(axis=1) for s, b in zip(parts, books, strict=True)]
        out |= {
            "tables": [t.tolist() for t in table],
            "estimated_distances": [
                math.fsum(float(t[c]) for t, c in zip(table, row, strict=True)) for row in codes
            ],
            "true_distances": ((x - q) ** 2).sum(axis=1).tolist(),
        }
    ctx.formula = (
        "each part of the vector becomes the number of its nearest centre; squared distance to a query = sum "
        "of one table value a part"
    )
    return out


# ------------------------------------------------------------------ maxsim_score and contrastive_loss


@op("maxsim_score", ("query", "document", "normalize"))
def _maxsim(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q = _matrix(p, "query", None, 512)
    d = _matrix(p, "document", q.shape[1], _ROWS)
    if choice(p, "normalize", ("yes", "no"), "yes") == "yes":
        q, d = _unit(q, "query"), _unit(d, "document")
    s = q @ d.T
    best = s.max(axis=1)
    ctx.formula = "sum over the query tokens of the largest similarity with a document token"
    ctx.formatted = (
        f"Score {fmt_sig(float(best.sum()), 6)}, {fmt_sig(float(best.mean()), 5)} a query token."
    )
    return {
        "score": float(best.sum()),
        "mean": float(best.mean()),
        "best_similarity": best.tolist(),
        "best_token": (s.argmax(axis=1) + 1).tolist(),
    }


@op("contrastive_loss", ("queries", "documents", "similarities", "temperature", "symmetric"))
def _contrast(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if one_of(p, ("similarities", "queries"), "the batch") == "similarities":
        s = _matrix(p, "similarities", None, 512)
    else:
        q = _matrix(p, "queries", None, 512)
        s = _unit(q, "queries") @ _unit(_matrix(p, "documents", q.shape[1], 512), "documents").T
    n = len(s)
    if s.shape[1] < n:
        raise _bad(
            "Each query needs its own document, in the same place; more documents are wrong answers for all."
        )
    t = 0.05 if p.get("temperature") is None else need(p, "temperature", None)
    prob = _softmax(s / t)
    logs = s / t - np.logaddexp.reduce(s / t, axis=1)[:, None]
    loss = -float(np.mean(np.diag(logs)))
    if _yes(p, "symmetric"):
        if s.shape[1] != n:
            raise _bad("params.symmetric needs as many documents as queries.")
        other = s.T / t - np.logaddexp.reduce(s.T / t, axis=1)[:, None]
        loss = (loss - float(np.mean(np.diag(other)))) / 2
    ctx.formula = "loss = -mean ln(e^(s_ii / T) / sum_j e^(s_ij / T)); symmetric: the mean of the two directions"
    ctx.formatted = (
        f"Loss {fmt_sig(loss, 6)}; by chance ln {s.shape[1]} = {fmt_sig(math.log(s.shape[1]), 5)}."
    )
    return {
        "loss": loss,
        "loss_by_chance": math.log(s.shape[1]),
        "accuracy": float(np.mean(np.argmax(s, axis=1) == np.arange(n))),
        "right_probability": np.diag(prob).tolist(),
    }
