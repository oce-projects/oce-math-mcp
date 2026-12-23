"""eng_calc: architecture of language models, level 34 (D147).

Sources: A. Vaswani et al., Attention Is All You Need (arXiv 1706.03762); J. Ainslie et al., GQA (arXiv 2305.13245);
N. Shazeer, GLU Variants Improve Transformer (arXiv 2002.05202); DeepSeek-V2 (arXiv 2405.04434), table 1: key/value cache of
MHA, GQA, MQA and latent attention (d_c + d_h^R) l; J. Su et al., RoFormer (arXiv 2104.09864); B. Peng et al., YaRN
(arXiv 2309.00071), with the ramps and the attention factor as in the transformers library (modeling_rope_utils.py),
which also gives the Llama 3 scaling; O. Press et al., ALiBi (arXiv 2108.12409)
and its reference code for the slopes; W. Fedus et al., Switch
Transformers (arXiv 2101.03961): expert capacity and balance loss; A. Gu, T. Dao, Mamba (arXiv 2312.00752): zero-order hold;
A. Dosovitskiy et al., ViT (arXiv 2010.11929): N = H W / P^2. The parameter counts are checked in the tests against the published
weights of seven models.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need, op, qty
from .eng_llm import _bad, _count
from .eng_quant import _vector


def _yes(p: dict[str, Any], key: str) -> bool:
    return choice(p, key, ("no", "yes"), "no") == "yes"


def _matrix(p: dict[str, Any], key: str, columns: int | None = None, limit: int = 64) -> np.ndarray:
    rows = p.get(key)
    if (
        not isinstance(rows, list)
        or not 1 <= len(rows) <= limit
        or not all(isinstance(r, list) for r in rows)
    ):
        raise _bad(f"params.{key} must be a list of 1 to {limit} rows, each a list of numbers.")
    out = [_vector({key: r}, key, 1024) for r in rows]
    if len({len(r) for r in out}) != 1 or (columns is not None and len(out[0]) != columns):
        raise _bad(
            f"params.{key}: every row needs {'the same number of' if columns is None else columns} values."
        )
    return np.array(out)


def _softmax(x: np.ndarray) -> np.ndarray:
    e = np.exp(x - np.max(x, axis=-1, keepdims=True))
    return e / np.sum(e, axis=-1, keepdims=True)


# ------------------------------------------------------------------ transformer_parameters and transformer_operations

_SHAPE = (
    "hidden", "layers", "heads", "kv_heads", "head_dim", "ffn", "vocabulary", "ffn_type", "norm", "bias", "qk_norm", "tied",
    "positions", "experts", "experts_used", "expert_ffn", "shared_experts", "dense_layers", "attention", "query_rank", "kv_rank",
    "rope_dim",
)  # fmt: skip


def _parts(p: dict[str, Any]) -> dict[str, float]:
    """Parameters of a layer of each kind, and of the parts outside the layers."""
    h, heads = _count(p, "hidden"), _count(p, "heads")
    if p.get("head_dim") is None and h % heads:
        raise _bad("params.hidden is not a multiple of params.heads: give params.head_dim.")
    d = _count(p, "head_dim", max(h // heads, 1))
    kv = _count(p, "kv_heads", heads)
    if heads % kv:
        raise _bad("params.kv_heads must divide params.heads.")
    b = int(_yes(p, "bias"))
    norm = h * (2 if choice(p, "norm", ("rms", "layer"), "rms") == "layer" else 1)

    def linear(a: int, c: int) -> int:
        return a * c + b * c

    if choice(p, "attention", ("standard", "latent"), "standard") == "latent":
        rank, rope, q = (
            _count(p, "kv_rank"),
            _count(p, "rope_dim"),
            heads * (d + _count(p, "rope_dim")),
        )
        ask = h * q if p.get("query_rank") is None else (h + 1 + q) * _count(p, "query_rank")
        attention = ask + h * (rank + rope) + rank + rank * heads * 2 * d + heads * d * h
    else:
        attention = linear(h, heads * d) + 2 * linear(h, kv * d) + linear(heads * d, h)
    inner = 2 * d if _yes(p, "qk_norm") else 0
    attention += inner
    if p.get("attention") == "latent":
        inner += _count(p, "kv_rank") + _count(p, "query_rank", 0)
    gated = choice(p, "ffn_type", ("gated", "plain"), "gated") == "gated"

    def ffn(width: int) -> int:
        return (2 if gated else 1) * linear(h, width) + linear(width, h)

    layers, experts = _count(p, "layers"), _count(p, "experts", 0, lo=0)
    dense = _count(p, "dense_layers", 0, lo=0) if experts else layers
    if dense > layers:
        raise _bad("params.dense_layers must be at most params.layers.")
    vocab = _count(p, "vocabulary", 0, lo=0) * h
    out: dict[str, float] = {
        "layers": layers, "dense_layers": dense, "attention": attention, "norms": 2 * norm,
        "inner_norms": inner, "ffn": 0, "expert": 0,
        "shared": 0, "router": 0, "embedding": vocab + _count(p, "positions", 0, lo=0) * h,
        "output": 0 if _yes(p, "tied") else vocab, "final_norm": norm,
        "kv": kv, "head_dim": d, "heads": heads, "experts": experts,
    }  # fmt: skip
    if dense:
        out["ffn"] = ffn(_count(p, "ffn"))
    if experts:
        used = _count(p, "experts_used")
        if used > experts:
            raise _bad("params.experts_used must be at most params.experts.")
        width = _count(p, "expert_ffn")
        out |= {"expert": ffn(width), "used": used, "router": h * experts}
        n = _count(p, "shared_experts", 0, lo=0)
        out["shared"] = ffn(width * n) if n else 0
    return out


def _totals(s: dict[str, float]) -> dict[str, float]:
    moe = s["layers"] - s["dense_layers"]
    return {
        "embedding": s["embedding"],
        "attention": s["layers"] * s["attention"],
        "feed_forward": s["dense_layers"] * s["ffn"],
        "experts": moe * s["experts"] * s["expert"],
        "shared_experts": moe * s["shared"],
        "routers": moe * s["router"],
        "norms": s["layers"] * s["norms"] + s["final_norm"],
        "output": s["output"],
    }


@op("transformer_parameters", _SHAPE)
def _parameters(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    s = _parts(p)
    by = _totals(s)
    total = sum(by.values())
    idle = by["experts"] * (1 - s["used"] / s["experts"]) if s["experts"] else 0.0
    ctx.formula = (
        "attention: hidden (heads + 2 kv_heads) head_dim + heads head_dim hidden; gated feed-forward 3 "
        "hidden ffn, plain 2 hidden ffn; "
        "embedding and output vocabulary hidden each, one if tied; plus norms, biases, routers"
    )
    ctx.formatted = (
        f"{int(total):,} parameters, {fmt_sig((total - idle) / 1e9, 5)} billion used for a token."
    )
    return {
        "parameters": int(total),
        "active_parameters": round(total - idle),
        "by_part": {k: int(v) for k, v in by.items() if v},
        "attention_per_layer": int(s["attention"]),
        "kv_elements_per_token": int(2 * s["layers"] * s["kv"] * s["head_dim"])
        if p.get("attention") != "latent"
        else int(s["layers"] * (_count(p, "kv_rank") + _count(p, "rope_dim"))),
    }


@op("transformer_operations", (*_SHAPE, "context", "tokens"))
def _operations(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    s = _parts(p)
    by = _totals(s)
    context, n = _count(p, "context", 1), _count(p, "tokens", 1)
    if n > context:
        raise _bad(
            "params.tokens, the tokens computed now, must be at most params.context (all the tokens)."
        )
    vocab = _count(p, "vocabulary", 0, lo=0) * _count(p, "hidden")
    moved = (
        by["attention"]
        - s["layers"] * s["inner_norms"]
        + by["feed_forward"]
        + by["shared_experts"]
        + by["routers"]
    )
    moved += by["experts"] * s["used"] / s["experts"] if s["experts"] else 0
    width = s["heads"] * s["head_dim"]
    wide = _count(p, "rope_dim") * s["heads"] if p.get("attention") == "latent" else 0
    # a new token looks at the tokens before it and at itself
    seen = n * (context - n) + n * (n + 1) / 2
    scores = 2 * s["layers"] * (2 * width + wide) * seen
    weights, last = 2 * moved * n, 2 * vocab * n
    total = weights + scores + last
    ctx.formula = (
        "2 operations (multiply, add) for each weight used and token; attention: 2 layers heads (head_dim "
        "for the scores + head_dim for "
        "the sum) for each pair of a new token and one it sees; softmax, norms and activations not counted"
    )
    ctx.formatted = (
        f"{fmt_sig(total / 1e9, 5)} GFLOP, {fmt_sig(total / n / 1e9, 5)} a token; attention scores "
        f"{fmt_sig(100 * scores / total, 4)} %."
    )
    return {
        "operations": total,
        "per_token": total / n,
        "weights": weights,
        "attention_scores": scores,
        "output_layer": last,
        "training_step": 3 * total,
        "context_where_scores_equal_weights": moved / (s["layers"] * (2 * width + wide)),
    }


# ------------------------------------------------------------------ kv_cache_elements


@op(
    "kv_cache_elements",
    (
        "layers",
        "heads",
        "kv_heads",
        "head_dim",
        "kv_rank",
        "rope_dim",
        "context",
        "window",
        "window_layers",
        "bits",
    ),
)
def _kv(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    layers, heads, d = _count(p, "layers"), _count(p, "heads"), _count(p, "head_dim")
    context = _count(p, "context", 1)
    full = 2 * heads * d
    if p.get("kv_rank") is not None:
        if p.get("kv_heads") is not None:
            raise _bad(
                "Give params.kv_heads (grouped heads) or params.kv_rank (latent attention), not both."
            )
        each, kind = _count(p, "kv_rank") + _count(p, "rope_dim", 0, lo=0), "latent"
    else:
        kv = _count(p, "kv_heads", heads)
        if heads % kv:
            raise _bad("params.kv_heads must divide params.heads.")
        each, kind = (
            2 * kv * d,
            "multi-query" if kv == 1 < heads else "grouped" if kv < heads else "multi-head",
        )
    near = _count(p, "window_layers", layers if p.get("window") is not None else 0, lo=0)
    if near > layers or (near and p.get("window") is None):
        raise _bad("params.window_layers needs params.window, and at most params.layers.")
    kept = min(context, _count(p, "window")) if near else context
    elements = each * ((layers - near) * context + near * kept)
    size = elements * (16.0 if p.get("bits") is None else need(p, "bits", None)) / 8
    ctx.units = {"bytes": "B"}
    ctx.formula = (
        "elements a layer and token: 2 kv_heads head_dim, or kv_rank + rope_dim for latent attention; layers "
        "with a window keep its last tokens"
    )
    ctx.formatted = f"{fmt_sig(size / 2**30, 5)} GiB for {context} tokens ({kind})."
    return {
        "kind": kind,
        "elements_per_layer": each,
        "elements_per_token": each * layers,
        "elements": elements,
        "bytes": size,
        "share_of_multi_head": elements / (full * layers * context),
        "equivalent_kv_heads": each / (2 * d),
    }


# ------------------------------------------------------------------ rope_frequencies


@op(
    "rope_frequencies",
    (
        "dim",
        "base",
        "scaling",
        "factor",
        "original_context",
        "beta_fast",
        "beta_slow",
        "low_factor",
        "high_factor",
        "position",
    ),
)
def _rope(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d = _count(p, "dim", lo=2)
    if d % 2 or d > 4096:
        raise _bad("params.dim must be even, up to 4096.")
    base = 10000.0 if p.get("base") is None else need(p, "base", None)
    if base <= 1:
        raise _bad("params.base must be above 1.")
    how = choice(p, "scaling", ("none", "linear", "ntk", "yarn", "llama3"), "none")
    if how == "none" and p.get("factor") is not None:
        raise _bad("params.factor needs params.scaling: linear, ntk, yarn or llama3.")
    s = need(p, "factor", None) if how != "none" else 1.0
    if s < 1:
        raise _bad("params.factor must be 1 or more.")
    at = np.arange(0, d, 2) / d
    if how == "ntk":
        if d < 4:
            raise _bad("params.dim: at least 4 for ntk.")
        base *= s ** (d / (d - 2))
    f, magnitude = base**-at, 1.0
    if how == "linear":
        f = f / s
    elif how == "yarn":
        old = _count(p, "original_context")
        ends = [
            32.0 if p.get("beta_fast") is None else need(p, "beta_fast", None),
            1.0 if p.get("beta_slow") is None else need(p, "beta_slow", None),
        ]
        lo, hi = (d * math.log(old / (2 * math.pi * r)) / (2 * math.log(base)) for r in ends)
        lo, hi = max(math.floor(lo), 0), min(math.ceil(hi), d - 1)
        ramp = np.clip((np.arange(d // 2) - lo) / (hi - lo if hi != lo else 0.001), 0, 1)
        f = f * (1 - ramp) + f / s * ramp
        magnitude = 0.1 * math.log(s) + 1
    elif how == "llama3":
        old = _count(p, "original_context")
        low = 1.0 if p.get("low_factor") is None else need(p, "low_factor", None)
        high = 4.0 if p.get("high_factor") is None else need(p, "high_factor", None)
        if low >= high:
            raise _bad("params.low_factor must be below params.high_factor.")
        mix = np.clip((old * f / (2 * math.pi) - low) / (high - low), 0, 1)
        f = (1 - mix) * f / s + mix * f
    waves = 2 * math.pi / f
    out: dict[str, Any] = {
        "frequencies": f.tolist(),
        "wavelengths": waves.tolist(),
        "longest_wavelength": float(np.max(waves)),
        "attention_factor": magnitude,
    }
    if p.get("position") is not None:
        out["angles"] = [math.fmod(_count(p, "position", lo=0) * float(v), 2 * math.pi) for v in f]
        ctx.units = {"angles": "rad"}
    ctx.formula = {
        "none": "f_i = base^(-2 i / dim), wavelength 2 pi / f_i tokens",
        "linear": "f_i = base^(-2 i / dim) / factor",
        "ntk": "base' = base factor^(dim / (dim - 2)), f_i = base'^(-2 i / dim)",
        "yarn": (
            "fast dimensions unchanged, slow ones divided by factor, a ramp between beta_fast and beta_slow "
            "turns in the original context; cos and sin x (0.1 ln factor + 1)"
        ),
        "llama3": (
            "wavelengths below original / high_factor unchanged, above original / low_factor divided by factor, "
            "blended between"
        ),
    }[how]
    ctx.formatted = f"Wavelengths from {fmt_sig(float(np.min(waves)), 5)} to {fmt_sig(float(np.max(waves)), 6)} tokens."
    return out


# ------------------------------------------------------------------ attention_scores and alibi_slopes


def _slopes(n: int) -> list[float]:
    """Reference code of ALiBi: a geometric series for powers of 2, else that of the power below and "
    "every other one of the next."""
    p2 = 2 ** int(math.log2(n))
    first = [2 ** (-8 * (i + 1) / p2) for i in range(p2)]
    return first + _slopes(2 * p2)[0::2][: n - p2] if n > p2 else first


@op("alibi_slopes", ("heads", "distance"))
def _alibi(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n = _count(p, "heads")
    if n > 1024:
        raise _bad("params.heads: at most 1024.")
    m = _slopes(n)
    out: dict[str, Any] = {"slopes": m}
    if p.get("distance") is not None:
        out["biases"] = [-v * _count(p, "distance", lo=0) for v in m]
    ctx.formula = "slopes 2^(-8 i / n), i = 1..n, for n a power of 2; bias added to the score: -slope distance"
    ctx.formatted = f"Slopes from {fmt_sig(max(m), 4)} to {fmt_sig(min(m), 4)}."
    return out


@op("attention_scores", ("queries", "keys", "values", "causal", "window", "slope", "scale"))
def _attention(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q = _matrix(p, "queries")
    k = _matrix(p, "keys", q.shape[1])
    scale = 1 / math.sqrt(q.shape[1]) if p.get("scale") is None else need(p, "scale", None)
    raw = q @ k.T * scale
    # the last query is at the place of the last key
    gap = (np.arange(len(q)) + len(k) - len(q))[:, None] - np.arange(len(k))[None, :]
    if p.get("slope") is not None:
        raw = raw - need(p, "slope", None, positive=False) * np.abs(gap)
    seen = np.ones_like(raw, dtype=bool)
    if _yes(p, "causal"):
        seen &= gap >= 0
    if p.get("window") is not None:
        seen &= np.abs(gap) < _count(p, "window")
    if not np.all(np.any(seen, axis=1)):
        raise _bad(
            "A query sees no key: with causal or window, the last query stands at the last key."
        )
    weights = _softmax(np.where(seen, raw, -np.inf))
    out: dict[str, Any] = {
        "scores": raw.tolist(),
        "weights": weights.tolist(),
        "entropy_bits": [float(-sum(w * math.log2(w) for w in row if w > 0)) for row in weights],
    }
    if p.get("values") is not None:
        v = _matrix(p, "values")
        if len(v) != len(k):
            raise _bad("params.values: one row for each key.")
        out["output"] = (weights @ v).tolist()
    ctx.formula = "weights = softmax(Q K^T / sqrt(d) - slope distance), output = weights V; causal: only keys up to the query"
    ctx.formatted = f"{len(q)} queries, {len(k)} keys; the last query looks most at key {int(np.argmax(weights[-1])) + 1}."
    return out


# ------------------------------------------------------------------ normalize_vector


@op("normalize_vector", ("values", "kind", "epsilon", "gain", "shift", "groups"))
def _normalize(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x = _vector(p, "values")
    kind = choice(p, "kind", ("layer", "rms", "group", "l2"), "rms")
    e = qty(p, "epsilon", None, positive=False, default=1e-6)
    assert e is not None
    if e < 0:
        raise _bad("params.epsilon must be >= 0.")
    parts = [x]
    if kind == "group":
        n = _count(p, "groups")
        if len(x) % n:
            raise _bad("params.groups must divide the number of values.")
        parts = np.split(x, n)
    elif p.get("groups") is not None:
        raise _bad('params.groups goes with kind "group".')
    done, sizes, means = [], [], []
    for v in parts:
        mean = float(np.mean(v)) if kind in ("layer", "group") else 0.0
        size = math.sqrt(
            float(np.sum(v * v)) if kind == "l2" else float(np.mean((v - mean) ** 2)) + e
        )
        if not size:
            raise _bad("The values have no spread: give an epsilon above 0.")
        done.append((v - mean) / size)
        sizes.append(size)
        means.append(mean)
    y = np.concatenate(done)
    for key, start in (("gain", 1.0), ("shift", 0.0)):
        raw = p.get(key)
        w = (
            _vector(p, key)
            if isinstance(raw, list)
            else np.array([start if raw is None else need(p, key, None, positive=False)])
        )
        if len(w) not in (1, len(x)):
            raise _bad(f"params.{key}: one value, or one for each of params.values.")
        y = y * w if key == "gain" else y + w
    ctx.formula = {
        "layer": "y = gain (x - mean) / sqrt(variance + epsilon) + shift",
        "group": "layer normalization of each group: y = gain (x - mean) / sqrt(variance + epsilon) + shift",
        "rms": "y = gain x / sqrt(mean(x^2) + epsilon) + shift",
        "l2": "y = gain x / sqrt(sum(x^2)) + shift",
    }[kind]
    ctx.formatted = f"Divided by {fmt_sig(sizes[0], 5)}."
    return {"output": y.tolist(), "divisors": sizes, "means": means}


# ------------------------------------------------------------------ moe_routing


@op("moe_routing", ("logits", "used", "normalize", "capacity_factor"))
def _routing(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    z = _matrix(p, "logits", limit=512)
    t, e = z.shape
    k = _count(p, "used", 2)
    if k > e:
        raise _bad("params.used must be at most the number of experts.")
    prob = _softmax(z)
    pick = np.argsort(-prob, axis=1, kind="stable")[:, :k]
    w = np.take_along_axis(prob, pick, axis=1)
    if choice(p, "normalize", ("yes", "no"), "yes") == "yes":
        w = w / np.sum(w, axis=1, keepdims=True)
    load = np.bincount(pick.ravel(), minlength=e)
    out: dict[str, Any] = {
        "experts": (pick + 1).tolist(),
        "weights": w.tolist(),
        "load": load.tolist(),
        "distinct_experts": int(np.count_nonzero(load)),
        "largest_load_over_mean": float(np.max(load)) * e / (t * k),
        "balance_loss": float(e * np.sum(load / (t * k) * np.mean(prob, axis=0))),
    }
    ctx.formatted = (
        f"{out['distinct_experts']} of {e} experts used; the busiest has "
        f"{fmt_sig(out['largest_load_over_mean'], 4)} times the mean load."
    )
    if p.get("capacity_factor") is not None:
        room = math.ceil(need(p, "capacity_factor", None) * t * k / e * (1 - 1e-12))
        out |= {"capacity": room, "dropped": int(np.sum(np.maximum(load - room, 0)))}
        ctx.formatted += f" {out['dropped']} of {t * k} assignments dropped."
    ctx.formula = (
        "softmax of the logits, the k largest, normalized; balance loss E sum f_i P_i (1 when even), f the "
        "share of tokens and P the mean "
        "probability of expert i; capacity = factor tokens k / E"
    )
    return out


# ------------------------------------------------------------------ ssm_scan


@op("ssm_scan", ("a", "b", "c", "d", "step", "inputs", "state", "discretization"))
def _ssm(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    a, b, c = _vector(p, "a", 256), _vector(p, "b", 256), _vector(p, "c", 256)
    if not len(a) == len(b) == len(c):
        raise _bad("params.a, params.b and params.c: one value for each state.")
    x = _vector(p, "inputs")
    steps = (
        _vector(p, "step")
        if isinstance(p.get("step"), list)
        else np.full(len(x), need(p, "step", None))
    )
    if len(steps) != len(x) or np.min(steps) <= 0:
        raise _bad("params.step: one value > 0, or one for each input.")
    h = np.zeros(len(a)) if p.get("state") is None else _vector(p, "state", 256)
    if len(h) != len(a):
        raise _bad("params.state: one value for each state.")
    direct = qty(p, "d", None, need=False, positive=False, default=0.0) or 0.0
    simple = choice(p, "discretization", ("zoh", "euler_b"), "zoh") == "euler_b"
    y = []
    for v, dt in zip(x, steps, strict=True):
        keep = np.exp(a * dt)
        gain = (
            b * dt
            if simple
            else b * dt * np.where(a == 0, 1.0, np.expm1(a * dt) / np.where(a == 0, 1.0, a * dt))
        )
        h = keep * h + gain * v
        y.append(float(c @ h + direct * v))
    if np.any(a >= 0):
        ctx.warn("A state with a >= 0 never forgets: the output can grow without end.")
    ctx.formula = (
        "h = exp(a step) h + (exp(a step) - 1) / a b x, y = c h + d x (a diagonal); euler_b: b step in place "
        "of the second factor"
    )
    ctx.formatted = f"{len(x)} steps, last output {fmt_sig(y[-1], 6)}."
    return {
        "outputs": y,
        "state": h.tolist(),
        "memory_steps": [float(-1 / (v * np.mean(steps))) if v < 0 else None for v in a],
    }


# ------------------------------------------------------------------ image_patches


@op(
    "image_patches",
    (
        "height",
        "width",
        "patch",
        "merge",
        "channels",
        "hidden",
        "frames",
        "frame_patch",
        "class_tokens",
        "max_tokens",
    ),
)
def _patches(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    size, merge = _count(p, "patch"), _count(p, "merge", 1)
    cell = size * merge
    sides = [_count(p, k) for k in ("height", "width")]
    grid = [max(1, math.ceil(v / cell)) for v in sides]
    frames = _count(p, "frames", 1)
    deep = _count(p, "frame_patch", 1)
    time = math.ceil(frames / deep)
    extra = _count(p, "class_tokens", 0, lo=0)
    n = grid[0] * grid[1] * time + extra
    out: dict[str, Any] = {
        "tokens": n,
        "grid": [time, *grid],
        "patches": grid[0] * grid[1] * merge**2 * time,
        "size_used": [g * cell for g in grid],
        "values_per_patch": size**2 * _count(p, "channels", 3) * deep,
    }
    if p.get("hidden") is not None:
        out["embedding_parameters"] = (out["values_per_patch"] + 1) * _count(p, "hidden")
    if p.get("max_tokens") is not None:
        room = _count(p, "max_tokens") - extra
        if room < time:
            raise _bad("params.max_tokens leaves no room for one token a frame.")
        shrink = min(1.0, math.sqrt(room / (grid[0] * grid[1] * time)))
        small = [max(1, math.floor(g * shrink + 1e-9)) for g in grid]
        out |= {
            "size_that_fits": [g * cell for g in small],
            "tokens_that_fit": small[0] * small[1] * time + extra,
        }
    if any(g * cell != v for g, v in zip(grid, sides, strict=True)):
        ctx.warn("The image is not a whole number of patches: padded to size_used.")
    ctx.formula = "tokens = ceil(H / (patch merge)) ceil(W / (patch merge)) ceil(frames / frame_patch) + class_tokens"
    ctx.formatted = (
        f"{n} tokens, a grid of {grid[0]} x {grid[1]}{f' x {time} frames' if time > 1 else ''}."
    )
    return out
