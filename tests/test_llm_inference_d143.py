"""Memory and speed of language models at inference, level 30 (D143).

Expected values come from methods independent of the code's formulas:
- the key/value cache by counting the elements of the arrays;
- the distinct experts and the drafts by exact enumeration (the subsets, the outcomes of a round) and by a random
  simulation with a fixed seed;
- the queue by the balance of the flows between its states, 6,000 of them;
- prefill and conversations by a loop over chunks and turns;
- the counts of a real run: 900 tokens in 360 rounds with 539 accepted drafts (q4e engine, two Tesla P40).
"""

from __future__ import annotations

import itertools
import math

import numpy as np
import pytest

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok

GIB = 2**30


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_drawer_and_level_30() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "llm_inference")
    assert d.parent == "eng_calc" and len(d.ops) == 8
    assert next(x for x in levels.LEVELS if x.number == 30).tools == ("llm_inference",)


# ---------------------------------------------------------------- llm_memory


def test_memory_counts_every_element() -> None:
    layers, heads, dim, context, seqs = 10, 2, 256, 4096, 3
    kv = np.zeros((2, layers, heads, dim, 8), dtype=np.float16)  # 8 positions
    r = run("llm_memory", weight_bytes=[36.9, "GB"], kv_layers=layers, kv_heads=heads, head_dim=dim, context=context,
            sequences=seqs, state_bytes=[50, "MB"], overhead=[1, "GiB"], available=[24, "GiB"], cards=2)  # fmt: skip
    assert r["kv_bytes_per_token"] == kv.nbytes / 8
    kv_all = kv.nbytes / 8 * context * seqs
    total = 36.9e9 + kv_all + seqs * 50e6 + 2 * GIB
    assert r["kv_bytes"] == kv_all and r["total_bytes"] == pytest.approx(total, rel=1e-14)
    assert r["total_gib"] == pytest.approx(total / GIB) and r["per_card_gib"] == pytest.approx(
        total / GIB / 2
    )
    assert r["free_bytes"] == pytest.approx(48 * GIB - total) and r["fits"] is True
    top = r["max_context"]
    at = {"weight_bytes": [36.9, "GB"], "kv_layers": layers, "kv_heads": heads, "head_dim": dim, "sequences": seqs,
          "state_bytes": [50, "MB"], "overhead": [1, "GiB"], "available": [24, "GiB"], "cards": 2}  # fmt: skip
    assert run("llm_memory", **at, context=top)["fits"] is True
    assert run("llm_memory", **at, context=top + 1)["fits"] is False


def test_memory_from_parameters_and_kv_bits() -> None:
    r = run("llm_memory", parameters=7e9, bits_per_weight=4.5)
    assert r["weight_bytes"] == 7e9 * 4.5 / 8 and r["kv_bytes"] == 0 and "max_context" not in r
    k = {
        "weight_bytes": [1, "GB"],
        "kv_layers": 32,
        "kv_heads": 32,
        "head_dim": 128,
        "context": 2048,
    }
    assert run("llm_memory", **k)["kv_bytes"] == GIB  # 7B model, 2,048 positions, 16 bits: 1 GiB
    assert run("llm_memory", **k, kv_bits=8)["kv_bytes"] == GIB / 2
    small = run("llm_memory", **k, available=[0.5, "GB"])
    assert small["max_context"] == 0 and small["fits"] is False


def test_sizes_need_a_unit_and_gb_is_not_gib() -> None:
    assert '[24, "GiB"]' in bad("llm_memory", weight_bytes=24)
    a = run("llm_memory", weight_bytes=[24, "GiB"])["weight_bytes"]
    b = run("llm_memory", weight_bytes=[24, "GB"])["weight_bytes"]
    assert (a, b) == (24 * GIB, 24e9)
    assert run("llm_memory", weight_bytes=36903139936)["weight_bytes"] == 36903139936
    assert '"GB/s"' in bad("llm_decode_speed", bytes_read=[1, "GB"], bandwidth=346)
    assert '"TFLOPS"' in bad("llm_decode_speed", flops_per_token=1e9, compute=11.8)
    r = run("llm_decode_speed", bytes_read=[1, "GB"], bandwidth=[8, "Gbit/s"])
    assert r["memory_time"] == pytest.approx(1)


# ---------------------------------------------------------------- speed


def test_decode_speed_memory_and_compute() -> None:
    q = {
        "bytes_read": [2, "GB"],
        "kv_read": [100, "MB"],
        "bandwidth": [346, "GB/s"],
        "compute": [11.8, "TFLOPS"],
    }
    r = run("llm_decode_speed", **q, flops_per_token=4e9, cards=2)
    assert r["memory_time"] == pytest.approx(2.1 / 692) and r["compute_time"] == pytest.approx(
        4e9 / 23.6e12
    )
    assert r["limited_by"] == "memory" and r["tokens_per_second"] == pytest.approx(692 / 2.1)
    turn = run("llm_decode_speed", **q, flops_per_token=4e9, cards=2, split="layer")
    assert turn["tokens_per_second"] == pytest.approx(r["tokens_per_second"] / 2)
    many = run("llm_decode_speed", **q, flops_per_token=8e9, sequences=64)
    assert many["limited_by"] == "compute"
    assert many["compute_time"] == pytest.approx(64 * 8e9 / 11.8e12)
    assert many["memory_time"] == pytest.approx((2 + 6.4) / 346)
    assert many["total_tokens_per_second"] == pytest.approx(64 * many["tokens_per_second"])
    slow = run("llm_decode_speed", **q, efficiency=0.5, fixed_time=[2, "ms"], measured_speed=80)
    assert slow["step_time"] == pytest.approx(2 * 2.1 / 346 + 0.002)
    assert slow["fraction_of_bound"] == pytest.approx(80 * 2.1 / 346)
    resp = call("eng_calc", operation="llm_decode_speed", params=q | {"measured_speed": 400})
    assert "drafts" in resp["warnings"][0]
    assert not call("eng_calc", operation="llm_decode_speed", params=q | {"measured_speed": 80})[
        "warnings"
    ]
    for p in ({}, {"bytes_read": [1, "GB"]}, {"compute": [1, "TFLOPS"]}):
        assert "bandwidth" in bad("llm_decode_speed", **p)


@pytest.mark.parametrize(
    ("prompt", "cached", "chunk"),
    [(10_000, 0, 4096), (8192, 0, 4096), (5000, 4900, 512), (7, 3, 1)],
)
def test_prefill_by_a_loop_over_chunks(prompt: int, cached: int, chunk: int) -> None:
    r = run("llm_prefill_time", prompt=prompt, cached=cached, chunk=chunk, flops_per_token=6e9, compute=[20, "TFLOPS"],
            bytes_read=[30, "GB"], bandwidth=[692, "GB/s"], efficiency=0.6, fixed_time=[1, "ms"])  # fmt: skip
    left, t, steps = prompt - cached, 0.0, 0
    while left:
        n = min(chunk, left)
        t += max(n * 6e9 / 20e12, 30 / 692) / 0.6 + 1e-3
        left, steps = left - n, steps + 1
    assert r["time"] == pytest.approx(t, rel=1e-12) and r["steps"] == steps
    assert r["tokens_read"] == prompt - cached
    assert r["tokens_per_second"] == pytest.approx((prompt - cached) / t)


def test_prefill_without_a_chunk_and_full_cache() -> None:
    r = run("llm_prefill_time", prompt=1000, flops_per_token=6e9, compute=[6, "TFLOPS"])
    assert r["steps"] == 1 and r["time"] == pytest.approx(1) and r["limited_by"] == "compute"
    assert "cached" in bad(
        "llm_prefill_time", prompt=10, cached=10, flops_per_token=1, compute=[1, "TFLOPS"]
    )


def test_request_and_conversation_by_a_loop() -> None:
    r = run(
        "llm_request_time",
        prompt=5000,
        cached=1000,
        output=300,
        read_speed=1000,
        write_speed=100,
        wait=0.5,
    )
    assert r["time_to_first_token"] == pytest.approx(4.5) and r["total_time"] == pytest.approx(7.5)
    assert r["inter_token_time"] == pytest.approx(0.01) and r[
        "output_tokens_per_second"
    ] == pytest.approx(40)
    assert (
        run("llm_request_time", prompt=5, cached=5, output=1, read_speed=1, write_speed=1)[
            "time_to_first_token"
        ]
        == 0
    )
    assert "cached" in bad(
        "llm_request_time", prompt=5, cached=6, output=1, read_speed=1, write_speed=1
    )
    for n, first, add, o, lim in (
        (7, 2000, 500, 300, 5000),
        (1, 10, 0, 5, 14),
        (4, 100, 0, 0, 100),
        (3, 10, 5, 1, 17),
        (3, 10, 5, 8, 15),
        (3, 10, 5, 8, 30),
    ):
        plain = cached = ctx = fit = 0
        seen = 0
        for i in range(n):
            ctx = ctx + (add if i else first)
            plain += ctx
            cached += ctx - seen
            ctx += o
            seen = ctx
            fit += ctx <= lim
        r = run("llm_conversation", turns=n, first_prompt=first, added=add, output=o, context_limit=lim, read_speed=100,
                write_speed=10)  # fmt: skip
        assert (r["prompt_tokens_without_cache"], r["prompt_tokens_with_cache"]) == (plain, cached)
        assert r["final_context"] == ctx and r["saved_fraction"] == pytest.approx(
            1 - cached / plain
        )
        assert r["time_without_cache"] == pytest.approx(plain / 100 + n * o / 10)
        assert r["time_with_cache"] == pytest.approx(cached / 100 + n * o / 10)
        if r["turns_that_fit"] is not None:
            assert min(n, r["turns_that_fit"]) == fit


# ---------------------------------------------------------------- drafts


def _round(a: float, g: int) -> float:
    """Mean tokens of a round over every outcome of the g drafts."""
    mean = 0.0
    for hits in itertools.product((True, False), repeat=g):
        good = next((i for i, h in enumerate(hits) if not h), g)
        mean += math.prod(a if h else 1 - a for h in hits) * (good + 1)
    return mean


@pytest.mark.parametrize("a", [0.0, 0.3, 0.8, 0.999999, 1.0])
@pytest.mark.parametrize("g", [1, 4, 9])
def test_drafts_by_enumeration(a: float, g: int) -> None:
    r = run(
        "speculative_decoding",
        acceptance=a,
        drafts=g,
        cost_ratio=0.1,
        operations_ratio=0.2,
        base_speed=50,
    )
    e = _round(a, g)
    assert r["tokens_per_round"] == pytest.approx(e, rel=1e-12)
    assert r["speedup"] == pytest.approx(e / (1 + 0.1 * g), rel=1e-12)
    assert r["operations_factor"] == pytest.approx((g * 0.2 + g + 1) / e, rel=1e-12)
    assert r["tokens_per_second"] == pytest.approx(50 * r["speedup"])


def test_best_number_of_drafts() -> None:
    r = run("speculative_decoding", acceptance=0.8, drafts=2, cost_ratio=0.05, max_drafts=12)
    speeds = [_round(0.8, g) / (1 + 0.05 * g) for g in range(13)]
    assert r["best_drafts"] == int(np.argmax(speeds)) and r["best_speedup"] == pytest.approx(
        max(speeds)
    )
    none = run("speculative_decoding", acceptance=0.1, drafts=2, cost_ratio=0.5)
    assert none["best_drafts"] == 0 and none["best_speedup"] == 1 and none["speedup"] < 1
    resp = call(
        "eng_calc", operation="speculative_decoding", params={"acceptance": 0.9, "drafts": 2}
    )
    assert "still grows" in resp["warnings"][0]
    p = {"acceptance": 0.8, "drafts": 2, "cost_ratio": 0.05}
    assert not call("eng_calc", operation="speculative_decoding", params=p)["warnings"]


def test_acceptance_from_the_counts_of_a_run() -> None:
    r = run("speculative_decoding", accepted=539, rounds=360, drafts=2)
    assert 360 * r["tokens_per_round"] == pytest.approx(
        899
    )  # 900 tokens: the first comes from the prompt
    assert _round(r["acceptance"], 2) - 1 == pytest.approx(539 / 360, rel=1e-9)
    assert run("speculative_decoding", accepted=0, rounds=9, drafts=2)["acceptance"] == 0
    assert run("speculative_decoding", accepted=18, rounds=9, drafts=2)["acceptance"] == 1
    assert "more accepted" in bad("speculative_decoding", accepted=19, rounds=9, drafts=2)
    assert "between 0 and 1" in bad("speculative_decoding", acceptance=1.1, drafts=2)


# ---------------------------------------------------------------- experts


@pytest.mark.parametrize(("e", "k", "t"), [(5, 2, 1), (5, 2, 3), (6, 1, 4), (4, 4, 2)])
def test_distinct_experts_by_enumeration(e: int, k: int, t: int) -> None:
    subsets = list(itertools.combinations(range(e), k))
    sizes = [len(set().union(*pick)) for pick in itertools.product(subsets, repeat=t)]
    r = run("moe_expert_reads", experts=e, used=k, tokens=t)
    assert r["distinct_experts"] == pytest.approx(sum(sizes) / len(sizes), rel=1e-12)
    assert r["picks"] == k * t and r["share_of_experts"] == pytest.approx(r["distinct_experts"] / e)
    assert r["saved_by_sharing"] == pytest.approx(1 - r["distinct_experts"] / (k * t), abs=1e-12)


def test_experts_of_a_real_size_by_simulation() -> None:
    rng = np.random.default_rng(3)
    counts = [len(np.unique(np.argsort(rng.random((16, 256)), axis=1)[:, :8])) for _ in range(4000)]
    r = run("moe_expert_reads", experts=256, used=8, tokens=16, layers=40, expert_bytes=[3.34, "MB"],
            bandwidth=[346, "GB/s"], cards=2)  # fmt: skip
    assert r["distinct_experts"] == pytest.approx(
        np.mean(counts), abs=4 * np.std(counts) / 4000**0.5
    )
    assert r["bytes_read"] == pytest.approx(r["distinct_experts"] * 40 * 3.34e6)
    assert (
        r["bytes_per_token"]
        == pytest.approx(r["bytes_read"] / 16)
        == pytest.approx(r["reads_per_token"] * 40 * 3.34e6)
    )
    assert r["read_time"] == pytest.approx(r["bytes_read"] / 692e9)
    assert "at most" in bad("moe_expert_reads", experts=4, used=5)


# ---------------------------------------------------------------- queue


@pytest.mark.parametrize(("lam", "s", "c"), [(0.1, 6.0, 1), (0.5, 6.0, 4), (2.9, 1.0, 3)])
def test_queue_by_the_balance_of_its_states(lam: float, s: float, c: int) -> None:
    n = 6000
    prob = np.ones(n)
    for i in range(n - 1):  # flow up from state i = flow down from state i + 1
        prob[i + 1] = prob[i] * lam / (min(i + 1, c) / s)
    prob /= prob.sum()
    k = np.arange(n)
    waiting = float(prob @ np.maximum(k - c, 0))
    r = run("llm_serving_queue", arrival_rate=lam, service_time=s, slots=c, wait_limit=5)
    assert r["utilisation"] == pytest.approx(lam * s / c)
    assert r["wait_probability"] == pytest.approx(float(prob[c:].sum()), rel=1e-7)
    assert r["mean_waiting"] == pytest.approx(waiting, rel=1e-7)
    assert r["mean_wait"] == pytest.approx(waiting / lam, rel=1e-7)
    assert r["mean_in_system"] == pytest.approx(float(prob @ k), rel=1e-7)
    assert r["mean_time"] == pytest.approx(r["mean_wait"] + s)
    # a request that finds j >= c others waits for j - c + 1 departures at rate c / s (Poisson counts)
    late = sum(
        prob[j]
        * sum(
            math.exp(-5 * c / s + m * math.log(5 * c / s) - math.lgamma(m + 1))
            for m in range(j - c + 1)
        )
        for j in range(c, 1500)
    )
    assert r["within_limit"] == pytest.approx(1 - late, rel=1e-6)
    t95 = r["wait_p95"]
    again = run(
        "llm_serving_queue", arrival_rate=lam, service_time=s, slots=c, wait_limit=t95 or 1e-9
    )
    assert again["within_limit"] == pytest.approx(0.95) if t95 else again["within_limit"] >= 0.95


def test_queue_limits() -> None:
    assert "At least 13 slots" in bad("llm_serving_queue", arrival_rate=2, service_time=6, slots=12)
    assert run("llm_serving_queue", arrival_rate=2, service_time=6, slots=13)["utilisation"] < 1
    assert run("llm_serving_queue", arrival_rate=0.001, service_time=1, slots=3)["wait_p95"] == 0


@pytest.mark.parametrize(
    ("op", "params"),
    [
        ("llm_memory", {}),
        ("llm_memory", {"weight_bytes": [1, "GB"], "kv_layers": 2}),
        ("llm_memory", {"weight_bytes": [1, "GB"], "context": -1}),
        ("llm_memory", {"weight_bytes": [1, "GB"], "overhead": [-1, "GB"]}),
        ("llm_prefill_time", {"prompt": 10.5, "flops_per_token": 1, "compute": [1, "TFLOPS"]}),
        ("speculative_decoding", {"acceptance": 0.5, "drafts": 1001}),
        ("llm_serving_queue", {"arrival_rate": 1, "service_time": 1, "slots": 100_001}),
        ("llm_decode_speed", {"bytes_read": [1, "GB"], "bandwidth": [1, "GB/s"], "efficiency": 45}),
    ],
)
def test_refused(op: str, params: dict) -> None:
    assert bad(op, **params)
