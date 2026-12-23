"""eng_calc: tokenizers and context, level 35 (D148).

Sources: R. Sennrich, B. Haddow, A. Birch, Neural Machine Translation of Rare Words with Subword Units (arXiv 1508.07909): byte
pair encoding; Hugging Face LLM Course, chapter 6: BPE, WordPiece (score = pair / (first x second), longest match first) and
Unigram worked by hand, used as keys in the tests; T. Kudo, Subword Regularization (arXiv 1804.10959): best segmentation by
Viterbi and sum over all of them;
X. Song et al., Fast WordPiece Tokenization (arXiv 2012.15524): greedy longest match; The Unicode
Standard: UTF-8 and UTF-16; Zipf's and Heaps' laws (Wikipedia). Pairs with the same count: the one met first, as in the course;
a library can break ties in another way.
"""

from __future__ import annotations

import itertools
import math
from collections import Counter
from typing import Any

from scipy.special import zeta

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need, one_of, op, qty, within
from .eng_llm import _bad, _count, _opt

_TEXT = 20_000


def _text(p: dict[str, Any], key: str, limit: int = _TEXT) -> str:
    v = p.get(key)
    if isinstance(v, int | float) and not isinstance(v, bool):
        v = str(v)
    if not isinstance(v, str) or not v:
        raise _bad(f"params.{key} must be a text, not empty.")
    if len(v) > limit:
        raise _bad(f"params.{key}: at most {limit} characters.")
    return v


def _strings(p: dict[str, Any], key: str, limit: int = 20_000) -> list[str]:
    v = p.get(key)
    if (
        not isinstance(v, list)
        or not 1 <= len(v) <= limit
        or not all(isinstance(x, str) and x for x in v)
    ):
        raise _bad(f"params.{key} must be a list of 1 to {limit} texts, none empty.")
    return v


def _corpus(p: dict[str, Any]) -> dict[str, int]:
    """Words and how many times they appear, from `words` {"hug": 10} or from a text split at the spaces."""
    if one_of(p, ("words", "text"), "the corpus") == "text":
        return dict(Counter(_text(p, "text").split()))
    v = p["words"]
    if not isinstance(v, dict) or not 1 <= len(v) <= 5000:
        raise _bad("params.words: words and their counts.", '{"words": {"hug": 10, "pug": 5}}')
    return {_text({"words": w}, "words", 200): _count({w: n}, w) for w, n in v.items()}


def _join(parts: list[str], a: str, b: str, both: str) -> list[str]:
    out, i = [], 0
    while i < len(parts):
        if i + 1 < len(parts) and parts[i] == a and parts[i + 1] == b:
            out.append(both)
            i += 2
        else:
            out.append(parts[i])
            i += 1
    return out


def _pairs(split: dict[str, list[str]], corpus: dict[str, int]) -> dict[tuple[str, str], int]:
    pairs: dict[tuple[str, str], int] = {}
    for w, parts in split.items():
        for pair in itertools.pairwise(parts):
            pairs[pair] = pairs.get(pair, 0) + corpus[w]
    return pairs


# ------------------------------------------------------------------ bpe_train and bpe_encode


def _start(word: str, unit: str) -> list[str]:
    return [f"<0x{b:02X}>" for b in word.encode("utf-8")] if unit == "byte" else list(word)


@op("bpe_train", ("words", "text", "merges", "unit", "end_of_word", "min_count"))
def _bpe_train(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    corpus, n = _corpus(p), _count(p, "merges", 10)
    if n > 1000:
        raise _bad("params.merges: at most 1000.")
    unit = choice(p, "unit", ("character", "byte"), "character")
    end = [] if p.get("end_of_word") is None else [_text(p, "end_of_word", 20)]
    split = {w: _start(w, unit) + end for w in corpus}
    base = list(dict.fromkeys(t for parts in split.values() for t in parts))
    least = _count(p, "min_count", 1)
    merges, counts = [], []
    first = sum(len(split[w]) * c for w, c in corpus.items())
    for _ in range(n):
        pairs = _pairs(split, corpus)
        if not pairs:
            break
        best = max(pairs, key=lambda k: pairs[k])
        if pairs[best] < least:
            break
        merges.append(list(best))
        counts.append(pairs[best])
        split = {w: _join(parts, *best, best[0] + best[1]) for w, parts in split.items()}
    last = sum(len(split[w]) * c for w, c in corpus.items())
    ctx.formula = "again and again: the most frequent pair of neighbours in the words becomes one token; ties: the pair met first"
    ctx.formatted = f"{len(merges)} merges, {len(set(base)) + len(merges)} tokens; the corpus goes from {first} to {last} tokens."
    if len(merges) < n:
        ctx.warn("No more pairs to merge.")
    return {
        "merges": merges,
        "counts": counts,
        "vocabulary": list(dict.fromkeys(base + [a + b for a, b in merges])),
        "words": dict(list(split.items())[:200]),
        "tokens_before": first,
        "tokens_after": last,
    }


@op("bpe_encode", ("text", "merges", "unit", "end_of_word"))
def _bpe_encode(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("merges")
    if not isinstance(raw, list) or len(raw) > 100_000:
        raise _bad(
            'params.merges: the list of the pairs, in order, as [["u", "g"], ["h", "ug"]] or ["u g", "h ug"].'
        )
    rank: dict[tuple[str, str], int] = {}
    for i, m in enumerate(raw):
        pair = m.split(" ") if isinstance(m, str) else m
        if (
            not isinstance(pair, list)
            or len(pair) != 2
            or not all(isinstance(x, str) and x for x in pair)
        ):
            raise _bad(f"params.merges: item {i + 1} is not a pair of tokens.")
        rank.setdefault((pair[0], pair[1]), i)
    unit = choice(p, "unit", ("character", "byte"), "character")
    end = [] if p.get("end_of_word") is None else [_text(p, "end_of_word", 20)]
    tokens, used, text = [], [], _text(p, "text", 5000)
    for word in text.split():
        parts = _start(word, unit) + end
        while len(parts) > 1:
            best = min(itertools.pairwise(parts), key=lambda k: rank.get(k, math.inf))
            if best not in rank:
                break
            used.append(rank[best] + 1)
            parts = _join(parts, *best, best[0] + best[1])
        tokens += parts
    ctx.formula = "in each word: the pair with the earliest merge is joined first, until none of the pairs is in the list"
    ctx.formatted = f"{len(tokens)} tokens for {len(text)} characters."
    return {
        "tokens": tokens,
        "count": len(tokens),
        "merges_used": used,
        "characters_per_token": len(text) / len(tokens),
    }


# ------------------------------------------------------------------ wordpiece_train and wordpiece_encode


@op("wordpiece_train", ("words", "text", "merges", "prefix"))
def _wp_train(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    corpus, n = _corpus(p), _count(p, "merges", 10)
    if n > 1000:
        raise _bad("params.merges: at most 1000.")
    mark = "##" if p.get("prefix") is None else _text(p, "prefix", 10)
    split = {w: [w[0]] + [mark + c for c in w[1:]] for w in corpus}
    vocab = list(dict.fromkeys(t for parts in split.values() for t in parts))
    merges, scores = [], []
    for _ in range(n):
        pairs = _pairs(split, corpus)
        if not pairs:
            break
        single: dict[str, int] = {}
        for w, parts in split.items():
            for t in parts:
                single[t] = single.get(t, 0) + corpus[w]
        score = {k: v / (single[k[0]] * single[k[1]]) for k, v in pairs.items()}
        a, b = max(score, key=lambda k: score[k])
        both = a + b.removeprefix(mark)
        merges.append([a, b])
        scores.append(score[(a, b)])
        vocab.append(both)
        split = {w: _join(parts, a, b, both) for w, parts in split.items()}
    ctx.formula = (
        "the pair with the largest count(pair) / (count(first) count(second)) becomes one token; ties: the "
        "pair met first"
    )
    ctx.formatted = f"{len(merges)} merges, {len(set(vocab))} tokens."
    return {
        "merges": merges,
        "scores": scores,
        "vocabulary": list(dict.fromkeys(vocab)),
        "words": dict(list(split.items())[:200]),
    }


@op("wordpiece_encode", ("text", "vocabulary", "prefix", "unknown"))
def _wp_encode(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    vocab = set(_strings(p, "vocabulary", 100_000))
    mark = "##" if p.get("prefix") is None else _text(p, "prefix", 10)
    unknown = "[UNK]" if p.get("unknown") is None else _text(p, "unknown", 20)
    tokens, missing, text = [], [], _text(p, "text", 5000)
    longest = max(len(t) for t in vocab)
    for word in text.split():
        parts, i = [], 0
        while i < len(word):
            start = mark if i else ""
            j = next(
                (
                    j
                    for j in range(min(len(word), i + longest), i, -1)
                    if start + word[i:j] in vocab
                ),
                None,
            )
            if j is None:
                parts = [unknown]
                missing.append(word)
                break
            parts.append(start + word[i:j])
            i = j
        tokens += parts
    ctx.formula = (
        "from the start of each word: the longest token in the vocabulary, then the longest one with the "
        "prefix; else unknown"
    )
    ctx.formatted = f"{len(tokens)} tokens, {len(missing)} unknown words."
    return {"tokens": tokens, "count": len(tokens), "unknown_words": missing}


# ------------------------------------------------------------------ unigram_encode


@op("unigram_encode", ("text", "counts", "log_probabilities"))
def _unigram(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    key = one_of(p, ("counts", "log_probabilities"), "the vocabulary")
    v = p[key]
    if not isinstance(v, dict) or not 1 <= len(v) <= 100_000 or "" in v:
        raise _bad(f"params.{key}: tokens and their numbers.", '{"counts": {"h": 15, "ug": 20}}')
    num = {t: need({t: x}, t, None, positive=key == "counts") for t, x in v.items()}
    if key == "counts":
        total = math.fsum(num.values())
        num = {t: math.log(x / total) for t, x in num.items()}
    elif max(num.values()) > 0:
        raise _bad("params.log_probabilities must be at most 0.")
    text = _text(p, "text", 2000)
    longest, n = max(len(t) for t in num), len(text)
    best, back = [0.0] + [-math.inf] * n, [0] * (n + 1)
    every, ways = [0.0] + [-math.inf] * n, [1] + [0] * n
    for j in range(1, n + 1):
        terms = []
        for i in range(max(0, j - longest), j):
            w = num.get(text[i:j])
            if w is None or not ways[i]:
                continue
            ways[j] += ways[i]
            terms.append(every[i] + w)
            if best[i] + w > best[j]:
                best[j], back[j] = best[i] + w, i
        if terms:
            top = max(terms)
            every[j] = top + math.log(math.fsum(math.exp(t - top) for t in terms))
    if not ways[n]:
        raise _bad(
            "The text cannot be cut into tokens of this vocabulary: add its single characters."
        )
    tokens, j = [], n
    while j:
        tokens.append(text[back[j] : j])
        j = back[j]
    tokens.reverse()
    ctx.formula = (
        "the cut with the largest product of the probabilities of its tokens (Viterbi); probability of a "
        "token: its count over all"
    )
    ctx.formatted = f"{len(tokens)} tokens, the best of {ways[n]} ways to cut the text."
    return {
        "tokens": tokens,
        "count": len(tokens),
        "log_probability": best[n],
        "probability": math.exp(best[n]),
        "segmentations": ways[n],
        "text_log_probability": every[n],
        "share_of_best": math.exp(best[n] - every[n]),
    }


# ------------------------------------------------------------------ utf8_bytes


@op("utf8_bytes", ("text", "hex"))
def _utf8(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if one_of(p, ("text", "hex"), "the text") == "hex":
        raw = _text(p, "hex").replace(" ", "").removeprefix("0x")
        try:
            data = bytes.fromhex(raw)
        except ValueError as err:
            raise _bad("params.hex: pairs of hexadecimal digits, as E2 82 AC.") from err
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError as err:
            raise _bad(f"Not valid UTF-8 at byte {err.start + 1}: {err.reason}.") from err
    else:
        text = _text(p, "text")
        try:
            data = text.encode("utf-8")
        except UnicodeEncodeError as err:
            raise _bad("params.text has half of a surrogate pair: not a character.") from err
    sizes = Counter(len(c.encode("utf-8")) for c in text)
    ctx.formula = (
        "1 byte up to U+007F, 2 up to U+07FF, 3 up to U+FFFF, 4 above; UTF-16: 2 units above U+FFFF"
    )
    ctx.formatted = f"{len(text)} code points, {len(data)} bytes."
    return {
        "text": text[:500],
        "code_points": len(text),
        "bytes": len(data),
        "utf16_units": len(text.encode("utf-16-le")) // 2,
        "bytes_per_code_point": len(data) / len(text),
        "code_points_by_size": {str(k): sizes[k] for k in sorted(sizes)},
        "first": [
            {"character": c, "code": f"U+{ord(c):04X}", "bytes": c.encode("utf-8").hex(" ").upper()}
            for c in text[:50]
        ],
    }


# ------------------------------------------------------------------ token_statistics and vocabulary_growth


@op("token_statistics", ("tokens", "counts", "characters"))
def _statistics(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if one_of(p, ("tokens", "counts"), "the tokens") == "tokens":
        counts = dict(Counter(_strings(p, "tokens")))
    else:
        v = p["counts"]
        if not isinstance(v, dict) or not v:
            raise _bad("params.counts: tokens and their counts.")
        counts = {t: _count({t: x}, t) for t, x in v.items()}
    n = sum(counts.values())
    chars = _count(p, "characters", sum(len(t) * c for t, c in counts.items()))
    h = -math.fsum(c / n * math.log2(c / n) for c in counts.values())
    order = sorted(counts, key=lambda t: -counts[t])
    ctx.formula = "entropy = -sum p log2 p; fixed length: log2 of the number of different tokens"
    ctx.formatted = f"{n} tokens, {len(counts)} different, {fmt_sig(h, 5)} bits a token."
    return {
        "tokens": n,
        "different": len(counts),
        "type_token_ratio": len(counts) / n,
        "entropy_bits": h,
        "fixed_length_bits": math.log2(len(counts)),
        "characters_per_token": chars / n,
        "bits_per_character": h * n / chars,
        "seen_once": sum(c == 1 for c in counts.values()),
        "most_frequent": {t: counts[t] for t in order[:20]},
    }


def _harmonic(n: int, s: float) -> float:
    """Sum of k^-s for k = 1..n."""
    if n <= 100_000:
        return math.fsum(k**-s for k in range(1, n + 1))
    if s > 1:
        return float(zeta(s) - zeta(s, n + 1))
    m = 1000  # Euler-Maclaurin from m on
    tail = math.log(n / m) if s == 1 else (n ** (1 - s) - m ** (1 - s)) / (1 - s)
    return (
        math.fsum(k**-s for k in range(1, m))
        + tail
        + (m**-s + n**-s) / 2
        + s * (m ** (-s - 1) - n ** (-s - 1)) / 12
    )


@op(
    "vocabulary_growth",
    ("vocabulary", "exponent", "top", "rank", "total", "k", "beta", "sizes", "different"),
)
def _growth(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if p.get("vocabulary") is not None:
        n, s = (
            _count(p, "vocabulary"),
            1.0 if p.get("exponent") is None else need(p, "exponent", None),
        )
        whole = _harmonic(n, s)
        out["most_frequent_share"] = 1 / whole
        if p.get("top") is not None:
            out["coverage"] = _harmonic(min(_count(p, "top"), n), s) / whole
        if p.get("rank") is not None:
            r = _count(p, "rank")
            if r > n:
                raise _bad("params.rank must be at most params.vocabulary.")
            out["share_of_rank"] = r**-s / whole
            if p.get("total") is not None:
                out["times_of_rank"] = out["share_of_rank"] * _count(p, "total")
        ctx.formatted = f"The most frequent token is {fmt_sig(100 / whole, 4)} % of the text."
    if p.get("sizes") is not None:
        sizes, seen = p["sizes"], p.get("different")
        if (
            not isinstance(sizes, list)
            or not isinstance(seen, list)
            or len(sizes) != len(seen)
            or len(sizes) < 2
        ):
            raise _bad(
                "params.sizes and params.different: two or more texts, their tokens and their different tokens."
            )
        x = [math.log(_count({"sizes": v}, "sizes")) for v in sizes]
        y = [math.log(_count({"different": v}, "different")) for v in seen]
        mx, my = math.fsum(x) / len(x), math.fsum(y) / len(y)
        spread = math.fsum((a - mx) ** 2 for a in x)
        if not spread:
            raise _bad("params.sizes: the texts need different sizes.")
        beta = math.fsum((a - mx) * (b - my) for a, b in zip(x, y, strict=True)) / spread
        k = math.exp(my - beta * mx)
    elif p.get("k") is not None or p.get("beta") is not None:
        k, beta = need(p, "k", None), within(p, "beta", 0, 1)
    elif out:
        k = beta = None
    else:
        raise _bad(
            "Give params.vocabulary (Zipf), or params.k and params.beta, or params.sizes and params.different (Heaps)."
        )
    if k is not None and beta is not None:
        out |= {"k": k, "beta": beta}
        if p.get("total") is not None:
            out["different_tokens"] = k * _count(p, "total") ** beta
            ctx.formatted = f"About {fmt_sig(out['different_tokens'], 5)} different tokens in {_count(p, 'total')}."
        else:
            ctx.formatted = ctx.formatted or f"V = {fmt_sig(k, 5)} n^{fmt_sig(beta, 5)}."
    ctx.formula = (
        "Zipf: share of rank r = r^-s / sum of k^-s; Heaps: different tokens V = K n^beta, K and beta by "
        "least squares on the logarithms"
    )
    return out


# ------------------------------------------------------------------ chunk_plan and token_budget


@op("chunk_plan", ("tokens", "chunk", "overlap", "minimum", "bytes_per_chunk"))
def _chunks(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n, size, over = _count(p, "tokens"), _count(p, "chunk"), _count(p, "overlap", 0, lo=0)
    if over >= size:
        raise _bad("params.overlap must be below params.chunk.")
    step = size - over
    count = 1 if n <= size else 1 + math.ceil((n - size) / step)
    last = n - (count - 1) * step
    least = _count(p, "minimum", 0, lo=0)
    joined = count > 1 and last - over < least
    if joined:  # the new tokens of the last chunk go to the one before it
        count -= 1
        last = n - (count - 1) * step
    stored = (count - 1) * size + last
    out: dict[str, Any] = {
        "chunks": count,
        "step": step,
        "last_chunk": last,
        "stored_tokens": stored,
        "repeated_fraction": stored / n - 1,
        "starts": [i * step for i in range(min(count, 20))],
        "last_joined": joined,
    }
    if p.get("bytes_per_chunk") is not None:
        out["index_bytes"] = count * _opt(
            p, "bytes_per_chunk", "data" if isinstance(p["bytes_per_chunk"], list) else None, 0.0
        )
        ctx.units = {"index_bytes": "B"}
    ctx.formula = "step = chunk - overlap; chunks = 1 + ceil((tokens - chunk) / step)"
    ctx.formatted = (
        f"{count} chunks, one every {step} tokens; {fmt_sig(100 * out['repeated_fraction'], 4)} % of the text "
        "is stored twice."
    )
    return out


@op(
    "token_budget",
    ("characters", "words", "tokens", "characters_per_token", "tokens_per_word", "context", "system", "output", "input_price",
     "output_price", "cached", "cached_price", "requests"),
)  # fmt: skip
def _budget(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    how = one_of(p, ("characters", "words", "tokens"), "the text")
    if how == "tokens":
        n = _count(p, "tokens")
    elif how == "characters":
        n = math.ceil(_count(p, "characters") / need(p, "characters_per_token", None) * (1 - 1e-12))
    else:
        n = math.ceil(_count(p, "words") * need(p, "tokens_per_word", None) * (1 - 1e-12))
    system, answer = _count(p, "system", 0, lo=0), _count(p, "output", 0, lo=0)
    read = n + system
    out: dict[str, Any] = {"text_tokens": n, "input_tokens": read, "total_tokens": read + answer}
    ctx.formatted = f"{read} tokens to read, {read + answer} with the answer"
    if p.get("context") is not None:
        room = _count(p, "context") - system - answer
        if room <= 0:
            raise _bad(
                "params.context leaves no room for the text after params.system and params.output."
            )
        out |= {
            "room_for_text": room,
            "fits": n <= room,
            "parts": math.ceil(n / room),
            "context_used": (read + answer) / _count(p, "context"),
        }
        ctx.formatted += "; it fits" if n <= room else f"; {out['parts']} parts"
    if p.get("input_price") is not None:
        cached = _count(p, "cached", 0, lo=0)
        if cached > read:
            raise _bad("params.cached must be at most the tokens to read.")
        full = need(p, "input_price", None)
        low = qty(p, "cached_price", None, positive=False, default=full)
        cost = (
            (read - cached) * full
            + cached * (low or 0.0)
            + answer * _opt(p, "output_price", None, 0.0)
        ) / 1e6
        out |= {"cost": cost, "total_cost": cost * _count(p, "requests", 1)}
        ctx.formatted += f"; cost {fmt_sig(cost, 4)} a request"
    ctx.formatted += "."
    ctx.formula = (
        "tokens = characters / characters_per_token or words tokens_per_word: an estimate, the tokenizer "
        "decides; prices for a million tokens"
    )
    return out
