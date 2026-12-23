"""Tokenizers and context, level 35 (D148).

Expected values come from worked examples or from methods independent of the code's formulas:
- BPE, WordPiece and Unigram: the corpus of the Hugging Face course, chapter 6 (one of its scores is corrected, see below);
- encoders: a second BPE that joins one pair at a time over the whole list of merges; every way to cut a text;
- UTF-8: the rules of the Unicode Standard written bit by bit; chunks: a loop over the positions of the text.
"""

from __future__ import annotations

import math
import random

import pytest

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok

WORDS = {"hug": 10, "pug": 5, "pun": 12, "bun": 4, "hugs": 5}  # corpus of the course


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def warned(op: str, **params: object) -> str:
    return " ".join(call("eng_calc", operation=op, params=params).get("warnings") or [])


def test_drawer_and_level_35() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "tokenizers")
    assert d.parent == "eng_calc" and len(d.ops) == 10
    assert next(x for x in levels.LEVELS if x.number == 35).tools == ("tokenizers",)


# ---------------------------------------------------------------- BPE


def test_bpe_training_of_the_course() -> None:
    r = run("bpe_train", words=WORDS, merges=3)
    assert r["merges"] == [["u", "g"], ["u", "n"], ["h", "ug"]] and r["counts"] == [20, 16, 15]
    assert set(r["vocabulary"]) == {"b", "g", "h", "n", "p", "s", "u", "ug", "un", "hug"}
    assert r["words"] == {
        "hug": ["hug"],
        "pug": ["p", "ug"],
        "pun": ["p", "un"],
        "bun": ["b", "un"],
        "hugs": ["hug", "s"],
    }
    assert r["tokens_before"] == 3 * 31 + 4 * 5 and r["tokens_after"] == 10 + 2 * 26


def test_bpe_options() -> None:
    said = call("eng_calc", operation="bpe_train", params={"words": WORDS, "merges": 3})[
        "formatted"
    ]
    assert "3 merges, 10 tokens" in said and "113 to 62" in said
    all_of_them = run("bpe_train", words={"aaab": 2}, merges=50)
    assert all_of_them["merges"] == [["a", "a"], ["aa", "a"], ["aaa", "b"]]
    assert "No more pairs" in warned("bpe_train", words={"ab": 1}, merges=5)
    assert run("bpe_train", words=WORDS, merges=9, min_count=16)["counts"] == [20, 16]
    end = run("bpe_train", text="low low lower", merges=3, end_of_word="</w>")
    assert end["merges"][:2] == [["l", "o"], ["lo", "w"]] and end["merges"][2] == ["low", "</w>"]
    byte = run("bpe_train", text="è è", merges=1, unit="byte")
    assert byte["merges"] == [["<0xC3>", "<0xA8>"]]
    assert "counts" in bad("bpe_train", words=["hug"])
    assert "exactly one" in bad("bpe_train", words=WORDS, text="a")


def test_bpe_encoding_against_a_merge_by_merge_pass() -> None:
    rng = random.Random(3)
    text = " ".join("".join(rng.choice("abc") for _ in range(rng.randint(1, 9))) for _ in range(60))
    merges = run("bpe_train", text=text, merges=25)["merges"]
    want = []
    for word in text.split():
        parts = list(word)
        for a, b in merges:  # every merge over the whole word, in order
            i = 0
            while i < len(parts) - 1:
                if [parts[i], parts[i + 1]] == [a, b]:
                    parts[i : i + 2] = [a + b]
                i += 1
        want += parts
    r = run("bpe_encode", text=text, merges=merges)
    assert r["tokens"] == want and r["count"] == len(want)
    assert r["characters_per_token"] == pytest.approx(len(text) / len(want))
    # the course: "bug" is b + ug, "hugs" is hug + s
    three = ["u g", "u n", "h ug"]
    s = run("bpe_encode", text="bug hugs", merges=three)
    assert s["tokens"] == ["b", "ug", "hug", "s"] and s["merges_used"] == [1, 1, 3]
    assert run("bpe_encode", text="low", merges=[["w", "</w>"]], end_of_word="</w>")["tokens"] == [
        "l",
        "o",
        "w</w>",
    ]
    assert run("bpe_encode", text="è", merges=["<0xC3> <0xA8>"], unit="byte")["count"] == 1
    assert "pair" in bad("bpe_encode", text="a", merges=["a b c"])


# ---------------------------------------------------------------- WordPiece


def test_wordpiece_of_the_course() -> None:
    # The first two merges are those of the course. For the third it gives 1/15 to both hu + ##g and hu + ##gs, but in its own
    # corpus ##g appears 15 times (10 in hug, 5 in pug): 10 / (15 x 15) is below 5 / (15 x 5), so hu + ##gs comes first.
    r = run("wordpiece_train", words=WORDS, merges=3)
    assert r["merges"] == [["##g", "##s"], ["h", "##u"], ["hu", "##gs"]]
    assert r["scores"] == pytest.approx([5 / (20 * 5), 15 / (15 * 36), 5 / (15 * 5)])
    assert r["vocabulary"][-3:] == ["##gs", "hu", "hugs"]
    assert r["words"]["hugs"] == ["hugs"] and r["words"]["hug"] == ["hu", "##g"]


def test_wordpiece_encoding() -> None:
    vocab = ["b", "h", "p", "##g", "##n", "##s", "##u", "##gs", "hu", "hug"]
    assert run("wordpiece_encode", text="hugs", vocabulary=vocab)["tokens"] == [
        "hug",
        "##s",
    ]  # longest first
    r = run("wordpiece_encode", text="bugs mug hu", vocabulary=vocab)
    assert (
        r["tokens"] == ["b", "##u", "##gs", "[UNK]", "hu"]
        and r["unknown_words"] == ["mug"]
        and r["count"] == 5
    )
    assert run("wordpiece_encode", text="bum", vocabulary=vocab, unknown="?")["tokens"] == ["?"]
    assert run("wordpiece_encode", text="ab", vocabulary=["a", "_b"], prefix="_")["tokens"] == [
        "a",
        "_b",
    ]
    assert "list" in bad("wordpiece_encode", text="a", vocabulary=[])


# ---------------------------------------------------------------- Unigram

COUNTS = {"h": 15, "u": 36, "g": 20, "hu": 15, "ug": 20, "p": 17, "pu": 17, "n": 16, "un": 16, "b": 4, "bu": 4, "s": 5,
          "hug": 15, "gs": 5, "ugs": 5}  # fmt: skip


def _cuts(text: str) -> list[list[str]]:
    if not text:
        return [[]]
    return [
        [text[:i], *rest]
        for i in range(1, len(text) + 1)
        if text[:i] in COUNTS
        for rest in _cuts(text[i:])
    ]


@pytest.mark.parametrize("text", ["pug", "unhug", "hugsbun", "hhugugsnpu"])
def test_unigram_over_every_cut(text: str) -> None:
    prob = {
        tuple(c): math.prod(COUNTS[t] / 210 for t in c) for c in _cuts(text)
    }  # the counts add up to 210
    r = run("unigram_encode", text=text, counts=COUNTS)
    assert r["probability"] == pytest.approx(max(prob.values()), rel=1e-9, abs=0)
    assert prob[tuple(r["tokens"])] == pytest.approx(max(prob.values()), rel=1e-9, abs=0)
    assert r["segmentations"] == len(prob) and r["log_probability"] == pytest.approx(
        math.log(max(prob.values()))
    )
    assert r["text_log_probability"] == pytest.approx(math.log(sum(prob.values())))
    assert r["share_of_best"] == pytest.approx(max(prob.values()) / sum(prob.values()))


def test_unigram_inputs() -> None:
    # p + ug and pu + g have the same probability, 17 x 20 / 210^2
    assert run("unigram_encode", text="pug", counts=COUNTS)["probability"] == pytest.approx(
        17 * 20 / 210**2
    )
    logs = run("unigram_encode", text="ab", log_probabilities={"a": -1, "b": -2, "ab": -3.5})
    assert logs["tokens"] == ["a", "b"] and logs["log_probability"] == -3
    assert "cannot be cut" in bad("unigram_encode", text="xyz", counts=COUNTS)
    assert "at most 0" in bad("unigram_encode", text="a", log_probabilities={"a": 1})
    assert "tokens and their numbers" in bad("unigram_encode", text="a", counts=[1])


# ---------------------------------------------------------------- utf8_bytes


def _by_hand(c: int) -> list[int]:
    if c < 0x80:
        return [c]
    if c < 0x800:
        return [0xC0 | c >> 6, 0x80 | c & 63]
    if c < 0x10000:
        return [0xE0 | c >> 12, 0x80 | c >> 6 & 63, 0x80 | c & 63]
    return [0xF0 | c >> 18, 0x80 | c >> 12 & 63, 0x80 | c >> 6 & 63, 0x80 | c & 63]


def test_utf8_bit_by_bit() -> None:
    text = "aé€𝄞ż߿ࠀ￿\U00010000"
    r = run("utf8_bytes", text=text)
    want = [_by_hand(ord(c)) for c in text]
    assert [x["bytes"] for x in r["first"]] == [" ".join(f"{b:02X}" for b in w) for w in want]
    assert r["bytes"] == sum(map(len, want)) and r["code_points"] == 9 and r["utf16_units"] == 11
    assert (
        r["code_points_by_size"] == {"1": 1, "2": 3, "3": 3, "4": 2}
        and r["first"][2]["code"] == "U+20AC"
    )
    assert r["bytes_per_code_point"] == pytest.approx(sum(map(len, want)) / 9)
    assert run("utf8_bytes", hex="E2 82 AC 31")["text"] == "€1"
    assert "byte 2" in bad("utf8_bytes", hex="41 FF")
    assert "hexadecimal" in bad("utf8_bytes", hex="4G")


# ---------------------------------------------------------------- token_statistics and vocabulary_growth


def test_token_statistics() -> None:
    r = run("token_statistics", tokens=["a", "a", "bb", "c", "a", "bb", "c", "a"])
    assert r["entropy_bits"] == 1.5 and r["fixed_length_bits"] == pytest.approx(math.log2(3))
    assert (
        r["tokens"] == 8
        and r["different"] == 3
        and r["type_token_ratio"] == 0.375
        and r["seen_once"] == 0
    )
    assert r["characters_per_token"] == 10 / 8 and r["bits_per_character"] == pytest.approx(1.2)
    c = run("token_statistics", counts={"a": 1, "b": 3}, characters=20)
    assert (
        c["characters_per_token"] == 5
        and c["seen_once"] == 1
        and list(c["most_frequent"]) == ["b", "a"]
    )


@pytest.mark.parametrize("s", [1, 0.8, 1.3])
def test_zipf(s: float) -> None:
    n = 5000
    w = [k**-s for k in range(1, n + 1)]
    r = run("vocabulary_growth", vocabulary=n, exponent=s, top=100, rank=7, total=10_000)
    assert r["most_frequent_share"] == pytest.approx(1 / sum(w)) and r["coverage"] == pytest.approx(
        sum(w[:100]) / sum(w)
    )
    assert r["share_of_rank"] == pytest.approx(w[6] / sum(w)) and r[
        "times_of_rank"
    ] == pytest.approx(1e4 * w[6] / sum(w))
    big = 200_000  # beyond the direct sum
    whole = math.fsum(k**-s for k in range(1, big + 1))
    assert run("vocabulary_growth", vocabulary=big, exponent=s)[
        "most_frequent_share"
    ] == pytest.approx(1 / whole, rel=1e-10)


def test_heaps() -> None:
    sizes = [1000, 10_000, 100_000]
    seen = [round(20 * v**0.6) for v in sizes]
    r = run("vocabulary_growth", sizes=sizes, different=seen, total=1_000_000)
    assert r["beta"] == pytest.approx(0.6, abs=1e-3) and r["k"] == pytest.approx(20, rel=0.01)
    assert r["different_tokens"] == pytest.approx(20 * 1e6**0.6, rel=0.01)
    assert run("vocabulary_growth", k=10, beta=0.5, total=10_000)[
        "different_tokens"
    ] == pytest.approx(1000)
    assert "rank" in bad("vocabulary_growth", vocabulary=5, rank=6)
    assert "different sizes" in bad("vocabulary_growth", sizes=[10, 10], different=[5, 6])
    assert "Zipf" in bad("vocabulary_growth", total=5)


# ---------------------------------------------------------------- chunk_plan and token_budget


@pytest.mark.parametrize(
    ("n", "size", "over"),
    [
        (1000, 300, 50),
        (1000, 300, 0),
        (900, 300, 0),
        (120, 300, 50),
        (301, 300, 299),
        (5003, 512, 64),
    ],
)
def test_chunks_position_by_position(n: int, size: int, over: int) -> None:
    starts, i, stored = [], 0, 0
    while True:
        starts.append(i)
        stored += min(size, n - i)
        if i + size >= n:
            break
        i += size - over
    r = run("chunk_plan", tokens=n, chunk=size, overlap=over, bytes_per_chunk=4096)
    assert (
        r["chunks"] == len(starts) and r["starts"] == starts[:20] and r["stored_tokens"] == stored
    )
    assert r["last_chunk"] == n - starts[-1] and r["repeated_fraction"] == pytest.approx(
        stored / n - 1
    )
    assert r["index_bytes"] == 4096 * len(starts) and r["last_joined"] is False


def test_short_last_chunk_and_inputs() -> None:
    # 250 a step: starts 0, 250, 500, 750; the last would add 10 tokens only
    r = run("chunk_plan", tokens=1060, chunk=300, overlap=50, minimum=20)
    assert (
        r["chunks"] == 4
        and r["last_chunk"] == 310
        and r["last_joined"] is True
        and r["stored_tokens"] == 1210
    )
    assert run("chunk_plan", tokens=1060, chunk=300, overlap=50, minimum=10)["chunks"] == 5
    assert "below" in bad("chunk_plan", tokens=10, chunk=5, overlap=5)


def test_budget() -> None:
    r = run("token_budget", words=1000, tokens_per_word=1.5, context=2000, system=100, output=300, input_price=3, output_price=15,
            cached=600, cached_price=0.3, requests=10)  # fmt: skip
    assert r["text_tokens"] == 1500 and r["input_tokens"] == 1600 and r["total_tokens"] == 1900
    assert (
        r["room_for_text"] == 1600
        and r["fits"] is True
        and r["parts"] == 1
        and r["context_used"] == 0.95
    )
    assert r["cost"] == pytest.approx((1000 * 3 + 600 * 0.3 + 300 * 15) / 1e6) and r[
        "total_cost"
    ] == pytest.approx(10 * r["cost"])
    c = run("token_budget", characters=10_001, characters_per_token=4, context=1000)
    assert c["text_tokens"] == 2501 and c["parts"] == 3 and c["fits"] is False
    full = run("token_budget", tokens=1000, input_price=2, cached=500)
    assert full["cost"] == pytest.approx(0.002)
    assert "no room" in bad("token_budget", tokens=5, context=100, output=100)
    assert "cached" in bad("token_budget", tokens=5, input_price=1, cached=6)
    assert "tokens_per_word" in bad("token_budget", words=5)
