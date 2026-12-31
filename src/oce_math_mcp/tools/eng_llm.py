"""eng_calc: memory and speed of language-model inference, level 30 (D143).

Inputs [value, "unit"]: sizes ([24, "GiB"], [36.9, "GB"]), rates ([346, "GB/s"]), computing speeds
([11.8, "TFLOPS"]). 1 GB is 1e9 bytes, 1 GiB is 2^30. Sources: S. Williams, A. Waterman, D. Patterson,
Roofline (CACM 52(4), 2009): a step takes at least the larger of work / peak speed and bytes / bandwidth;
R. Pope et al., Efficiently Scaling Transformer Inference (arXiv 2211.05102): decoding loads the weights and the
key/value cache from memory once for every step; C. Chen, Transformer Inference Arithmetic
(kipp.ly/transformer-inference-arithmetic): key/value bytes per token 2 n_layers n_heads d_head bytes, about 2 P
operations per token; J. Ainslie et al., GQA (arXiv 2305.13245): one key head and one value head for each group of
query heads; Y. Leviathan, M. Kalman, Y. Matias, Fast Inference from Transformers via Speculative Decoding
(arXiv 2211.17192): E[tokens] = (1 - a^(g+1)) / (1 - a) (eq. 1), speed-up E / (g c + 1) (theorem 3.8), operations
(1 - a)(g c' + g + 1) / (1 - a^(g+1)) (theorem 3.11). Derived here and checked in the tests by simulation: the
expected distinct experts E (1 - (1 - k/E)^T) for T independent tokens that pick k of E experts with equal
probability; the mean accepted drafts a (1 - a^g) / (1 - a). M/M/c queue: Erlang's C formula.
The speeds are upper bounds: a real engine reaches a part of them (`efficiency`).
"""

from __future__ import annotations

import math
from typing import Any

from scipy.optimize import brentq

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import choice, fmt_sig, need, one_of, op, qty, within

GIB = 2**30


def _bad(msg: str, example: str | None = None) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _opt(p: dict[str, Any], key: str, kind: str | None, default: float) -> float:
    """An input that may be 0 or missing."""
    v = qty(p, key, kind, need=False, positive=False)
    if v is not None and v < 0:
        raise _bad(f"params.{key} must be >= 0.")
    return default if v is None else v


def _count(p: dict[str, Any], key: str, default: int | None = None, *, lo: int = 1) -> int:
    if p.get(key) is None and default is not None:
        return default
    v = need(p, key, None, positive=False)
    if v != int(v) or v < lo or v > 1e12:
        raise _bad(f"params.{key} must be a whole number >= {lo}.")
    return int(v)


def _seconds(t: float) -> str:
    return f"{fmt_sig(t * 1e3, 4)} ms" if t < 1 else f"{fmt_sig(t, 4)} s"


def _step(
    flops: float, data: float, compute: float | None, bandwidth: float | None
) -> dict[str, Any]:
    """Shortest time of a step on the roofline, and what limits it."""
    tc = flops / compute if compute else 0.0
    tm = data / bandwidth if bandwidth else 0.0
    if max(tc, tm) <= 0:
        raise _bad(
            "Give the bytes read with bandwidth, or the operations with compute.",
            '{"bytes_read": [2.6, "GB"], "bandwidth": [346, "GB/s"]}',
        )
    return {"compute_time": tc, "memory_time": tm, "limited_by": "compute" if tc > tm else "memory"}


# ------------------------------------------------------------------ llm_memory


@op(
    "llm_memory",
    ("parameters", "bits_per_weight", "weight_bytes", "kv_layers", "kv_heads", "head_dim", "kv_bits", "context",
     "sequences", "state_bytes", "overhead", "available", "cards"),
)  # fmt: skip
def _memory(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if one_of(p, ("weight_bytes", "parameters"), "the weights") == "parameters":
        weights = need(p, "parameters", None) * need(p, "bits_per_weight", None) / 8
    else:
        weights = need(p, "weight_bytes", "data")
    per_token = 0.0
    if any(p.get(k) is not None for k in ("kv_layers", "kv_heads", "head_dim")):
        layers, heads = _count(p, "kv_layers"), _count(p, "kv_heads")
        kv_bits = 16.0 if p.get("kv_bits") is None else need(p, "kv_bits", None)
        per_token = 2 * layers * heads * _count(p, "head_dim") * kv_bits / 8
    context, seqs = _count(p, "context", 0, lo=0), _count(p, "sequences", 1)
    cards = _count(p, "cards", 1)
    fixed = (
        weights
        + seqs * _opt(p, "state_bytes", "data", 0.0)
        + cards * _opt(p, "overhead", "data", 0.0)
    )
    kv = per_token * context * seqs
    total = fixed + kv
    out: dict[str, Any] = {
        "weight_bytes": weights,
        "kv_bytes_per_token": per_token,
        "kv_bytes": kv,
        "total_bytes": total,
        "total_gib": total / GIB,
        "per_card_gib": total / cards / GIB,
    }
    ctx.formatted = (
        f"{fmt_sig(total / GIB, 5)} GiB in all, {fmt_sig(total / cards / GIB, 5)} GiB a card"
    )
    if p.get("available") is not None:
        room = need(p, "available", "data") * cards
        out |= {"free_bytes": room - total, "fits": total <= room}
        if per_token:
            out["max_context"] = max(0, math.floor((room - fixed) / (per_token * seqs)))
        ctx.formatted += "; it fits" if out["fits"] else "; it does not fit"
    ctx.formatted += "."
    ctx.formula = (
        "weights = parameters bits / 8; K/V per token = 2 kv_layers kv_heads head_dim kv_bits / 8 (kv_heads: key/value "
        "heads, not query heads); available and overhead are per card, the rest is split evenly over the cards"
    )
    return out


# ------------------------------------------------------------------ llm_decode_speed


@op(
    "llm_decode_speed",
    ("bytes_read", "kv_read", "flops_per_token", "bandwidth", "compute", "sequences", "cards", "split", "efficiency",
     "fixed_time", "measured_speed"),
)  # fmt: skip
def _decode(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    seqs, cards = _count(p, "sequences", 1), _count(p, "cards", 1)
    together = cards if choice(p, "split", ("tensor", "layer"), "tensor") == "tensor" else 1
    data = _opt(p, "bytes_read", "data", 0.0) + seqs * _opt(p, "kv_read", "data", 0.0)
    bw, fl = (
        qty(p, "bandwidth", "data_rate", need=False),
        qty(p, "compute", "compute_rate", need=False),
    )
    out = _step(
        seqs * _opt(p, "flops_per_token", None, 0.0),
        data,
        fl * together if fl else None,
        bw * together if bw else None,
    )
    best = max(out["compute_time"], out["memory_time"])
    step = best / within(p, "efficiency", 0, 1, 1.0) + _opt(p, "fixed_time", "time", 0.0)
    out |= {
        "step_time": step,
        "tokens_per_second": 1 / step,
        "total_tokens_per_second": seqs / step,
    }
    if p.get("measured_speed") is not None:
        out["fraction_of_bound"] = need(p, "measured_speed", None) * best
        if out["fraction_of_bound"] > 1:
            ctx.warn(
                "The measured speed is above the bound of one token a step: drafts (speculative_decoding), or fewer "
                "bytes read than given."
            )
    ctx.units = {"compute_time": "s", "memory_time": "s", "step_time": "s"}
    ctx.formula = (
        "step = max(operations / compute, bytes / bandwidth) / efficiency + fixed_time; one token a sequence each step; "
        "split tensor: the cards work together, layer: one after the other"
    )
    ctx.formatted = (
        f"At most {fmt_sig(1 / step, 4)} tokens/s a sequence, {fmt_sig(seqs / step, 4)} in all, limited by "
        f"{out['limited_by']}."
    )
    return out


# ------------------------------------------------------------------ llm_prefill_time


@op(
    "llm_prefill_time",
    (
        "prompt",
        "cached",
        "chunk",
        "flops_per_token",
        "compute",
        "bytes_read",
        "bandwidth",
        "efficiency",
        "fixed_time",
    ),
)
def _prefill(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    prompt, cached = _count(p, "prompt"), _count(p, "cached", 0, lo=0)
    if cached >= prompt:
        raise _bad("params.cached must be below params.prompt: the last token is always computed.")
    new = prompt - cached
    chunk = min(_count(p, "chunk", new), new)
    fl, by = _opt(p, "flops_per_token", None, 0.0), _opt(p, "bytes_read", "data", 0.0)
    comp, bw = (
        qty(p, "compute", "compute_rate", need=False),
        qty(p, "bandwidth", "data_rate", need=False),
    )
    eff, fixed = within(p, "efficiency", 0, 1, 1.0), _opt(p, "fixed_time", "time", 0.0)
    full, rest = divmod(new, chunk)
    t, first = 0.0, _step(chunk * fl, by, comp, bw)
    for size, times in ((chunk, full), (rest, 1 if rest else 0)):
        if times:
            s = _step(size * fl, by, comp, bw)
            t += times * (max(s["compute_time"], s["memory_time"]) / eff + fixed)
    out = {"tokens_read": new, "steps": full + bool(rest), "time": t, "tokens_per_second": new / t}
    out["limited_by"] = first["limited_by"]
    ctx.units = {"time": "s"}
    ctx.formula = (
        "each chunk: max(tokens operations / compute, bytes / bandwidth) / efficiency + fixed_time"
    )
    ctx.formatted = f"{new} tokens read in at least {_seconds(t)}, {fmt_sig(new / t, 4)} tokens/s."
    return out


# ------------------------------------------------------------------ llm_request_time and llm_conversation


@op("llm_request_time", ("prompt", "cached", "output", "read_speed", "write_speed", "wait"))
def _request(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    prompt, cached, n = _count(p, "prompt"), _count(p, "cached", 0, lo=0), _count(p, "output")
    if cached > prompt:
        raise _bad("params.cached must be at most params.prompt.")
    rs, ws = need(p, "read_speed", None), need(p, "write_speed", None)
    ttft = _opt(p, "wait", "time", 0.0) + (prompt - cached) / rs
    write = n / ws
    total = ttft + write
    ctx.units = {
        "time_to_first_token": "s",
        "write_time": "s",
        "total_time": "s",
        "inter_token_time": "s",
    }
    ctx.formula = "first token = wait + (prompt - cached) / read_speed; total = first token + output / write_speed"
    ctx.formatted = f"First token after {_seconds(ttft)}, the whole answer after {_seconds(total)}."
    return {
        "time_to_first_token": ttft,
        "write_time": write,
        "total_time": total,
        "inter_token_time": 1 / ws,
        "output_tokens_per_second": n / total,
    }


@op(
    "llm_conversation",
    ("turns", "first_prompt", "added", "output", "read_speed", "write_speed", "context_limit"),
)
def _conversation(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n, first = _count(p, "turns"), _count(p, "first_prompt")
    add, o = _count(p, "added", 0, lo=0), _count(p, "output", lo=0)
    grow = add + o
    plain = n * first + grow * n * (n - 1) // 2  # every turn reads its whole prompt
    cached = first + (n - 1) * add  # only what is new: the answers are already in the cache
    final = first + (n - 1) * grow + o
    out: dict[str, Any] = {
        "prompt_tokens_without_cache": plain,
        "prompt_tokens_with_cache": cached,
        "saved_fraction": 1 - cached / plain,
        "output_tokens": n * o,
        "final_context": final,
    }
    if p.get("context_limit") is not None:
        lim = _count(p, "context_limit")
        if first + o > lim:
            out["turns_that_fit"] = 0
        else:
            out["turns_that_fit"] = (lim - first - o) // grow + 1 if grow else None
    if p.get("read_speed") is not None:
        rs = need(p, "read_speed", None)
        write = n * o / need(p, "write_speed", None) if p.get("write_speed") is not None else 0.0
        out |= {"time_without_cache": plain / rs + write, "time_with_cache": cached / rs + write}
        ctx.units = {"time_without_cache": "s", "time_with_cache": "s"}
    ctx.formula = "prompt of turn i = first_prompt + i (added + output); with a prefix cache only first_prompt and added are read"
    ctx.formatted = f"{plain} prompt tokens without a cache, {cached} with it; {final} tokens in context at the end."
    return out


# ------------------------------------------------------------------ speculative_decoding


def _generated(a: float, g: int) -> float:
    """E[tokens] of a round, eq. 1, as a sum: exact for a near 1."""
    return math.fsum(a**i for i in range(g + 1))


@op(
    "speculative_decoding",
    (
        "acceptance",
        "drafts",
        "cost_ratio",
        "operations_ratio",
        "accepted",
        "rounds",
        "base_speed",
        "max_drafts",
    ),
)
def _speculative(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    g = _count(p, "drafts")
    if g > 1000:
        raise _bad("params.drafts: at most 1000 a round.")
    if (
        one_of(p, ("acceptance", "accepted"), "the acceptance (a probability, or counts)")
        == "acceptance"
    ):
        a = need(p, "acceptance", None, positive=False)
        if not 0 <= a <= 1:
            raise _bad("params.acceptance must be between 0 and 1.")
    else:
        mean = _count(p, "accepted", lo=0) / _count(p, "rounds")
        if mean > g:
            raise _bad(
                "params.accepted / params.rounds is above params.drafts: more accepted than proposed."
            )
        ends = mean in (0, g)
        a = (
            float(mean == g)
            if ends
            else float(brentq(lambda x: _generated(x, g) - 1 - mean, 0.0, 1.0, xtol=1e-15))  # pyright: ignore[reportArgumentType]
        )
    c, co = _opt(p, "cost_ratio", None, 0.0), _opt(p, "operations_ratio", None, 0.0)
    e = _generated(a, g)
    top = min(_count(p, "max_drafts", 64), 1000)
    speed = {k: _generated(a, k) / (k * c + 1) for k in range(top + 1)}
    best = max(speed, key=lambda k: (speed[k], -k))
    out: dict[str, Any] = {
        "acceptance": a,
        "tokens_per_round": e,
        "accepted_per_round": e - 1,
        "speedup": e / (g * c + 1),
        "best_drafts": best,
        "best_speedup": speed[best],
        "operations_factor": (g * co + g + 1) / e,
    }
    if best == top and a > 0:
        ctx.warn(
            f"The speed-up still grows at {top} drafts: with cost_ratio {c:g} there is no best number below."
        )
    if p.get("base_speed") is not None:
        out["tokens_per_second"] = need(p, "base_speed", None) * out["speedup"]
    ctx.formula = (
        "E = (1 - a^(g+1)) / (1 - a) tokens a round, speed-up E / (g c + 1), operations (g c' + g + 1) / E; a the same for "
        "every draft, a round as long as one plain step"
    )
    ctx.formatted = (
        f"{fmt_sig(e, 4)} tokens a round, {fmt_sig(out['speedup'], 4)} times as fast; best with {best} drafts "
        f"({fmt_sig(speed[best], 4)})."
    )
    return out


# ------------------------------------------------------------------ moe_expert_reads


@op(
    "moe_expert_reads",
    ("experts", "used", "layers", "tokens", "expert_bytes", "bandwidth", "cards"),
)
def _moe(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    e, k, t = _count(p, "experts"), _count(p, "used"), _count(p, "tokens", 1)
    if k > e:
        raise _bad("params.used must be at most params.experts.")
    layers = _count(p, "layers", 1)
    d = -e * math.expm1(t * math.log1p(-k / e)) if k < e else float(e)
    out: dict[str, Any] = {
        "distinct_experts": d,
        "picks": k * t,
        "share_of_experts": d / e,
        "reads_per_token": d / t,
        "saved_by_sharing": 1 - d / (k * t),
    }
    ctx.formatted = f"{fmt_sig(d, 4)} of {e} experts a layer for {t} tokens"
    if p.get("expert_bytes") is not None:
        by = d * layers * need(p, "expert_bytes", "data")
        out |= {"bytes_read": by, "bytes_per_token": by / t}
        ctx.formatted += f", {fmt_sig(by / 1e9, 4)} GB read"
        if p.get("bandwidth") is not None:
            out["read_time"] = by / (need(p, "bandwidth", "data_rate") * _count(p, "cards", 1))
            ctx.units = {"read_time": "s"}
    ctx.formatted += "."
    ctx.formula = "distinct = E (1 - (1 - k/E)^T): every token picks k of E experts, all equally likely and independent"
    ctx.warn(
        "Real routing is uneven and close tokens pick alike: the experts read are fewer than this."
    )
    return out


# ------------------------------------------------------------------ llm_serving_queue


def _lossy(p: dict[str, Any], ctx: Ctx, lam: float, s: float, c: int) -> dict[str, Any]:
    """M/M/c/K: only `room` requests fit, served and waiting; the others are refused."""
    top = _count(p, "room")
    if not c <= top <= 100_000:
        raise _bad("params.room, requests served and waiting, is at least the slots.")
    if p.get("cv") is not None:
        raise _bad("params.room works with exponential service times: leave cv out.")
    load, logs = lam * s, [0.0]
    for n in range(1, top + 1):
        logs.append(logs[-1] + math.log(load / min(n, c)))
    big = max(logs)
    share_ = [math.exp(v - big) for v in logs]
    total = math.fsum(share_)
    prob = [v / total for v in share_]
    kept = lam * (1 - prob[-1])
    waiting = math.fsum((n - c) * q for n, q in enumerate(prob) if n > c)
    out: dict[str, Any] = {
        "refused_share": prob[-1],
        "served_rate": kept,
        "utilisation": kept * s / c,
        "mean_waiting": waiting,
        "mean_wait": waiting / kept,
        "mean_time": waiting / kept + s,
    }
    if p.get("wait_limit") is not None:
        raise _bad("params.wait_limit is not computed together with room.")
    ctx.units = {"served_rate": "1/s", "mean_wait": "s", "mean_time": "s"}
    ctx.formula = "M/M/c/K: p_n from p_(n-1) lambda s/min(n, c); refused = p_K; Little's law"
    ctx.formatted = (
        f"{fmt_sig(100 * prob[-1], 3)} % of the requests are refused, mean wait {_seconds(waiting / kept)}, "
        f"load {fmt_sig(100 * out['utilisation'], 4)} %."
    )
    return out


@op("llm_serving_queue", ("arrival_rate", "service_time", "slots", "wait_limit", "cv", "room"))
def _queue(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    lam, s, c = (
        need(p, "arrival_rate", "frequency"),
        need(p, "service_time", "time"),
        _count(p, "slots", 1),
    )
    if c > 100_000:
        raise _bad("params.slots: at most 100000.")
    load = lam * s
    rho = load / c
    if p.get("room") is not None:
        return _lossy(p, ctx, lam, s, c)
    if rho >= 1:
        raise _bad(
            f"The queue grows without end: {load:.6g} requests of work for {c} slots. At least {math.floor(load) + 1} slots."
        )
    b = 1.0  # Erlang B by its recurrence, then C
    for k in range(1, c + 1):
        b = load * b / (k + load * b)
    pw = b / (1 - rho * (1 - b))
    drain = (c - load) / s
    spread = _opt(
        p, "cv", None, 1.0
    )  # scatter of the service time: 0 always the same, 1 exponential
    drain /= (1 + spread**2) / 2  # Pollaczek-Khinchine; Allen-Cunneen for several slots
    out: dict[str, Any] = {
        "utilisation": rho,
        "wait_probability": pw,
        "mean_wait": pw / drain,
        "mean_time": pw / drain + s,
        "mean_waiting": lam * pw / drain,
        "mean_in_system": lam * (pw / drain + s),
        "wait_p95": max(0.0, math.log(pw / 0.05) / drain),
    }
    if p.get("wait_limit") is not None:
        out["within_limit"] = 1 - pw * math.exp(-drain * need(p, "wait_limit", "time"))
    ctx.units = {k: "s" for k in ("mean_wait", "mean_time", "wait_p95")}
    ctx.formula = (
        "M/M/c: arrivals at random, exponential service times, one queue; Erlang C; Little's law L = lambda "
        "W; other service times x (1 + cv^2)/2"
    )
    if spread != 1:
        ctx.warn(
            "With cv the mean wait is exact for one slot and close for more; wait_p95 is an estimate."
        )
    ctx.formatted = (
        f"Load {fmt_sig(100 * rho, 4)} %, mean wait {_seconds(pw / drain)}, "
        f"95 % wait less than {_seconds(out['wait_p95'])}."
    )
    return out
