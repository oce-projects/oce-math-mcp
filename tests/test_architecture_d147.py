"""Architecture of language models, level 34 (D147).

Expected values come from published figures or from methods independent of the code's formulas:
- parameters: the counts in the headers of the published weights (safetensors) of seven models, with their config files;
- operations and masks: loops over every matrix product and every pair of tokens;
- rotary frequencies: the code of the transformers library, written again here;
- state space layers: the differential equation solved in small steps.
"""

from __future__ import annotations

import math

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


def test_drawer_and_level_34() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "model_architecture")
    assert d.parent == "eng_calc" and len(d.ops) == 10
    assert next(x for x in levels.LEVELS if x.number == 34).tools == ("model_architecture",)


# ---------------------------------------------------------------- transformer_parameters

LLAMA2 = {"hidden": 4096, "layers": 32, "heads": 32, "ffn": 11008, "vocabulary": 32000}
QWEN_MOE = {
    "hidden": 2048, "layers": 48, "heads": 32, "kv_heads": 4, "head_dim": 128, "vocabulary": 151936, "qk_norm": "yes",
    "experts": 128, "experts_used": 8, "expert_ffn": 768,
}  # fmt: skip
DEEPSEEK = {
    "hidden": 2048, "layers": 27, "heads": 16, "head_dim": 128, "vocabulary": 102400, "attention": "latent", "kv_rank": 512,
    "rope_dim": 64, "ffn": 10944, "dense_layers": 1, "experts": 64, "experts_used": 6, "expert_ffn": 1408, "shared_experts": 2,
}  # fmt: skip
GPT2 = {
    "hidden": 768, "layers": 12, "heads": 12, "ffn": 3072, "vocabulary": 50257, "positions": 1024, "ffn_type": "plain",
    "norm": "layer", "bias": "yes", "tied": "yes",
}  # fmt: skip


@pytest.mark.parametrize(
    ("shape", "published"),
    [
        (LLAMA2, 6_738_415_616),  # Llama 2 7B
        (LLAMA2 | {"kv_heads": 8, "ffn": 14336, "vocabulary": 128256}, 8_030_261_248),  # Llama 3 8B
        (LLAMA2 | {"kv_heads": 8, "ffn": 14336}, 7_241_732_096),  # Mistral 7B
        (
            {"hidden": 4096, "layers": 36, "heads": 32, "kv_heads": 8, "head_dim": 128, "ffn": 12288, "vocabulary": 151936,
             "qk_norm": "yes"},
            8_190_735_360,  # Qwen3 8B
        ),
        (QWEN_MOE, 30_532_122_624),  # Qwen3 30B A3B
        (
            {"hidden": 4096, "layers": 32, "heads": 32, "kv_heads": 8, "vocabulary": 32000,
             "experts": 8, "experts_used": 2, "expert_ffn": 14336},
            46_702_792_704,  # Mixtral 8x7B
        ),
        (DEEPSEEK, 15_706_484_224),  # DeepSeek V2 Lite
        (GPT2, 137_022_720 - 12 * 1024 * 1024),  # GPT-2: the file also holds the causal masks
    ],
)  # fmt: skip
def test_parameters_of_published_models(shape: dict, published: int) -> None:
    r = run("transformer_parameters", **shape)
    assert r["parameters"] == published == sum(r["by_part"].values())


def test_active_parameters_and_cache() -> None:
    r = run("transformer_parameters", **QWEN_MOE)
    expert = 3 * 2048 * 768
    assert r["active_parameters"] == 30_532_122_624 - 48 * 120 * expert  # 8 of 128 experts
    assert r["kv_elements_per_token"] == 2 * 48 * 4 * 128
    assert run("transformer_parameters", **DEEPSEEK)["kv_elements_per_token"] == 27 * 576
    dense = run("transformer_parameters", **LLAMA2)
    assert dense["active_parameters"] == dense["parameters"]
    ranked = run("transformer_parameters", **DEEPSEEK, query_rank=100)
    assert ranked["attention_per_layer"] - run("transformer_parameters", **DEEPSEEK)[
        "attention_per_layer"
    ] == (2048 * 100 + 100 + 100 * 16 * 192 - 2048 * 16 * 192)
    assert "head_dim" in bad("transformer_parameters", hidden=100, heads=3, layers=1, ffn=10)
    assert "divide" in bad("transformer_parameters", **LLAMA2, kv_heads=5)
    assert "experts_used" in bad("transformer_parameters", **(QWEN_MOE | {"experts_used": 200}))
    assert "dense_layers" in bad("transformer_parameters", **(DEEPSEEK | {"dense_layers": 28}))


# ---------------------------------------------------------------- transformer_operations


def test_operations_matrix_by_matrix() -> None:
    h, heads, kv, d, f, vocab, layers = 64, 4, 2, 16, 100, 500, 3
    context, new = 20, 5
    p = {
        "hidden": h,
        "heads": heads,
        "kv_heads": kv,
        "ffn": f,
        "vocabulary": vocab,
        "layers": layers,
    }
    weights = [(h, heads * d), (h, kv * d), (h, kv * d), (heads * d, h), (h, f), (h, f), (f, h)]
    by_weights = sum(2 * a * b * new * layers for a, b in weights)
    pairs = sum(1 for i in range(context - new, context) for j in range(context) if j <= i)
    scores = layers * heads * pairs * (2 * d + 2 * d)
    r = run("transformer_operations", **p, context=context, tokens=new)
    assert (
        r["weights"] == by_weights
        and r["attention_scores"] == scores
        and r["output_layer"] == 2 * h * vocab * new
    )
    assert r["operations"] == by_weights + scores + 2 * h * vocab * new
    assert r["per_token"] == r["operations"] / new and r["training_step"] == 3 * r["operations"]
    n = r["context_where_scores_equal_weights"]
    assert layers * heads * n * 4 * d == pytest.approx(by_weights / new)
    assert "at most" in bad("transformer_operations", **p, context=4, tokens=5)


def test_operations_with_experts_and_latent_attention() -> None:
    moe = run("transformer_operations", **QWEN_MOE)
    active = run("transformer_parameters", **QWEN_MOE)
    outside = 2 * 151936 * 2048 + active["by_part"]["norms"] + 48 * 2 * 128
    assert moe["weights"] == 2 * (active["active_parameters"] - outside)
    lat = run("transformer_operations", **DEEPSEEK, context=11)
    a = [(2048, 16 * 192), (2048, 576), (512, 16 * 256), (16 * 128, 2048)]
    f = [(3 * 2048, 6 * 1408 + 2 * 1408), (2048, 64)]
    assert lat["weights"] == 2 * (
        27 * sum(x * y for x, y in a) + 26 * sum(x * y for x, y in f) + 3 * 2048 * 10944
    )
    # queries and keys have 128 + 64 numbers a head, values 128
    assert lat["attention_scores"] == 27 * 16 * 11 * (2 * 192 + 2 * 128)


# ---------------------------------------------------------------- kv_cache_elements


def test_cache_of_the_attention_kinds() -> None:
    # DeepSeek-V2: d_c = 4 d_h, d_h^R = d_h / 2: the cache of 2.25 groups (table 1)
    r = run("kv_cache_elements", layers=60, heads=128, head_dim=128, kv_rank=512, rope_dim=64)
    assert (
        r["equivalent_kv_heads"] == 2.25
        and r["kind"] == "latent"
        and r["elements_per_token"] == 60 * 576
    )
    p = {"layers": 32, "heads": 32, "head_dim": 128}
    kinds = {None: "multi-head", 8: "grouped", 1: "multi-query"}
    for kv, kind in kinds.items():
        x = run("kv_cache_elements", **p, **({"kv_heads": kv} if kv else {}), context=100)
        assert x["kind"] == kind and x["elements"] == 2 * 32 * (kv or 32) * 128 * 100
        assert x["share_of_multi_head"] == (kv or 32) / 32 and x["bytes"] == 2 * x["elements"]
    w = run("kv_cache_elements", **p, context=10_000, window=4096, window_layers=24, bits=8)
    assert w["bytes"] == 2 * 32 * 128 * (24 * 4096 + 8 * 10_000)
    assert (
        run("kv_cache_elements", **p, context=1000, window=4096)["elements"]
        == 2 * 32 * 128 * 32 * 1000
    )
    assert (
        run("kv_cache_elements", **p, context=5000, window=4096)["elements"]
        == 2 * 32 * 128 * 32 * 4096
    )
    assert "not both" in bad("kv_cache_elements", **p, kv_heads=8, kv_rank=512)
    assert "window" in bad("kv_cache_elements", **p, window_layers=3)
    assert "window" in bad("kv_cache_elements", **p, window=10, window_layers=33)
    assert "divide" in bad("kv_cache_elements", **p, kv_heads=5)


# ---------------------------------------------------------------- rope_frequencies


def _library(dim: int, base: float, kind: str, factor: float, old: int) -> list[float]:
    f = [1 / base ** (i / dim) for i in range(0, dim, 2)]
    if kind == "llama3":
        out = []
        for v in f:
            wave = 2 * math.pi / v
            if wave < old / 4:
                out.append(v)
            elif wave > old / 1:
                out.append(v / factor)
            else:
                smooth = (old / wave - 1) / 3
                out.append((1 - smooth) * v / factor + smooth * v)
        return out

    def where(turns: float) -> float:
        return dim * math.log(old / (turns * 2 * math.pi)) / (2 * math.log(base))

    low, high = max(math.floor(where(32)), 0), min(math.ceil(where(1)), dim - 1)
    ramp = [min(max((i - low) / (high - low), 0), 1) for i in range(dim // 2)]
    return [v / factor * r + v * (1 - r) for v, r in zip(f, ramp, strict=True)]


@pytest.mark.parametrize(
    ("kind", "dim", "base", "factor", "old"),
    [("llama3", 128, 500000, 8, 8192), ("yarn", 64, 10000, 40, 4096)],
)
def test_rope_scaling_against_the_library(
    kind: str, dim: int, base: float, factor: float, old: int
) -> None:
    r = run(
        "rope_frequencies", dim=dim, base=base, scaling=kind, factor=factor, original_context=old
    )
    assert r["frequencies"] == pytest.approx(
        _library(dim, base, kind, factor, old), rel=1e-12, abs=0
    )
    assert r["attention_factor"] == pytest.approx(0.1 * math.log(40) + 1 if kind == "yarn" else 1)


def test_simple_rope() -> None:
    r = run("rope_frequencies", dim=8, position=100)
    assert r["frequencies"] == pytest.approx([1, 0.1, 0.01, 0.001])
    assert r["longest_wavelength"] == pytest.approx(2000 * math.pi) and r["wavelengths"][
        0
    ] == pytest.approx(2 * math.pi)
    assert r["angles"] == pytest.approx([100 % (2 * math.pi), 10 % (2 * math.pi), 1, 0.1])
    assert run("rope_frequencies", dim=8, scaling="linear", factor=4)[
        "frequencies"
    ] == pytest.approx([0.25, 0.025, 0.0025, 0.00025])
    n = run("rope_frequencies", dim=8, scaling="ntk", factor=4)["frequencies"]
    assert n[0] == 1 and n[-1] == pytest.approx(
        0.001 / 4
    )  # the slowest is divided by the whole factor
    assert "scaling" in bad("rope_frequencies", dim=8, factor=4)
    assert "even" in bad("rope_frequencies", dim=7)
    assert "1 or more" in bad("rope_frequencies", dim=8, scaling="linear", factor=0.5)
    assert "below" in bad(
        "rope_frequencies", dim=8, scaling="llama3", factor=2, original_context=100, low_factor=4
    )
    assert "above 1" in bad("rope_frequencies", dim=8, base=1)


# ---------------------------------------------------------------- alibi_slopes and attention_scores


def test_alibi() -> None:
    assert run("alibi_slopes", heads=8)["slopes"] == [2.0**-i for i in range(1, 9)]
    s = run("alibi_slopes", heads=16, distance=3)
    assert (
        s["slopes"] == pytest.approx([2 ** (-i / 2) for i in range(1, 17)])
        and s["biases"][1] == -1.5
    )
    # 12 heads: the 8 slopes, then the 1st, 3rd, 5th and 7th of 16
    assert run("alibi_slopes", heads=12)["slopes"][8:] == pytest.approx(
        [2 ** (-i / 2) for i in (1, 3, 5, 7)]
    )


def test_attention_pair_by_pair() -> None:
    rng = np.random.default_rng(1)
    q, k, v = rng.normal(size=(3, 4)), rng.normal(size=(5, 4)), rng.normal(size=(5, 2))
    r = run(
        "attention_scores",
        queries=q.tolist(),
        keys=k.tolist(),
        values=v.tolist(),
        causal="yes",
        window=3,
        slope=0.25,
    )
    for i in range(3):
        at = i + 2  # the last of 3 queries stands at the 5th key
        e = {
            j: math.exp(sum(q[i] * k[j]) / 2 - 0.25 * (at - j))
            for j in range(5)
            if at - 3 < j <= at
        }
        w = [e.get(j, 0) / sum(e.values()) for j in range(5)]
        assert r["weights"][i] == pytest.approx(w)
        assert r["output"][i] == pytest.approx(
            [sum(w[j] * v[j][c] for j in range(5)) for c in range(2)]
        )
        assert r["entropy_bits"][i] == pytest.approx(-sum(x * math.log2(x) for x in w if x))
    both = run("attention_scores", queries=[[1, 0]], keys=[[1, 0], [0, 1]], scale=1)
    assert both["scores"] == [[1, 0]] and both["weights"][0][0] == pytest.approx(
        math.e / (math.e + 1)
    )
    assert "sees no key" in bad("attention_scores", queries=[[1], [1]], keys=[[1]], causal="yes")
    assert "each key" in bad("attention_scores", queries=[[1]], keys=[[1]], values=[[1], [2]])
    assert "2 values" in bad("attention_scores", queries=[[1, 2]], keys=[[1]])
    assert "same number" in bad("attention_scores", queries=[[1, 2], [1]], keys=[[1]])


# ---------------------------------------------------------------- normalize_vector


def test_normalizations() -> None:
    x = [1.0, 2.0, 4.0, 9.0]
    y = np.array(run("normalize_vector", values=x, kind="layer", epsilon=0)["output"])
    assert y.mean() == pytest.approx(0, abs=1e-12) and (y**2).mean() == pytest.approx(1)
    y = np.array(run("normalize_vector", values=x, epsilon=0)["output"])
    assert (y**2).mean() == pytest.approx(1) and y[3] / y[0] == pytest.approx(9)
    y = np.array(run("normalize_vector", values=x, kind="l2", epsilon=0)["output"])
    assert (y**2).sum() == pytest.approx(1)
    g = run(
        "normalize_vector", values=x, kind="group", groups=2, epsilon=0, gain=[1, 1, 2, 2], shift=5
    )
    assert (
        g["output"] == pytest.approx([4, 6, 3, 7])
        and g["means"] == [1.5, 6.5]
        and g["divisors"] == [0.5, 2.5]
    )
    e = run("normalize_vector", values=[3, 4], epsilon=12.5)
    assert e["divisors"] == [5]
    assert "spread" in bad("normalize_vector", values=[2, 2], kind="layer", epsilon=0)
    assert "divide" in bad("normalize_vector", values=x, kind="group", groups=3)
    assert "groups" in bad("normalize_vector", values=x, groups=2)
    assert "one for each" in bad("normalize_vector", values=x, gain=[1, 2])


# ---------------------------------------------------------------- moe_routing


def test_routing_token_by_token() -> None:
    z = np.random.default_rng(4).normal(size=(12, 5))
    r = run("moe_routing", logits=z.tolist(), used=2, capacity_factor=1)
    load, probs = [0] * 5, []
    for row, experts, w in zip(z, r["experts"], r["weights"], strict=True):
        e = [math.exp(v) for v in row]
        p = [v / sum(e) for v in e]
        top = sorted(range(5), key=lambda i: -p[i])[:2]
        assert experts == [i + 1 for i in top]
        assert w == pytest.approx([p[i] / (p[top[0]] + p[top[1]]) for i in top])
        probs.append(p)
        for i in top:
            load[i] += 1
    assert r["load"] == load and r["capacity"] == 5
    assert r["dropped"] == sum(max(v - 5, 0) for v in load)
    assert r["largest_load_over_mean"] == pytest.approx(max(load) / 4.8)
    assert r["distinct_experts"] == sum(v > 0 for v in load)
    assert r["balance_loss"] == pytest.approx(
        5 * sum(load[i] / 24 * np.mean([p[i] for p in probs]) for i in range(5))
    )
    raw = run("moe_routing", logits=[[0, 0, math.log(2)]], used=1, normalize="no")
    assert raw["weights"][0] == pytest.approx([0.5]) and raw["experts"] == [[3]]
    even = run("moe_routing", logits=(10 * np.eye(4)).tolist(), used=1)
    assert even["balance_loss"] == pytest.approx(1) and even["largest_load_over_mean"] == 1
    assert "at most" in bad("moe_routing", logits=[[1, 2]], used=3)


# ---------------------------------------------------------------- ssm_scan


def test_state_space_against_the_differential_equation() -> None:
    a, b, c, x, dt = (
        [-1.0, -0.2, 0.0],
        [1.0, 0.5, 2.0],
        [1.0, -1.0, 0.3],
        [1.0, 0.0, -2.0],
        [0.5, 1.0, 0.25],
    )
    r = run("ssm_scan", a=a, b=b, c=c, d=0.1, step=dt, inputs=x, state=[0.2, 0, 1])
    h, n, y = np.array([0.2, 0, 1]), 20_000, []
    for v, t in zip(x, dt, strict=True):
        for _ in range(n):  # midpoint rule, input held
            mid = h + t / n / 2 * (np.array(a) * h + np.array(b) * v)
            h = h + t / n * (np.array(a) * mid + np.array(b) * v)
        y.append(float(np.dot(c, h) + 0.1 * v))
    assert r["outputs"] == pytest.approx(y, abs=1e-8) and r["state"] == pytest.approx(
        h.tolist(), abs=1e-8
    )
    assert (
        r["memory_steps"][:2] == pytest.approx([1 / (1.75 / 3), 5 / (1.75 / 3)])
        and r["memory_steps"][2] is None
    )
    e = run("ssm_scan", a=[-1], b=[2], c=[1], step=0.5, inputs=[1, 0], discretization="euler_b")
    assert e["outputs"] == pytest.approx([1, math.exp(-0.5)])
    assert "never forgets" in warned("ssm_scan", a=[0], b=[2], c=[1], step=0.5, inputs=[1])
    assert "each state" in bad("ssm_scan", a=[-1], b=[2, 1], c=[1], step=0.5, inputs=[1])
    assert "each input" in bad("ssm_scan", a=[-1], b=[2], c=[1], step=[1, 2], inputs=[1])
    assert "each state" in bad("ssm_scan", a=[-1], b=[2], c=[1], step=1, inputs=[1], state=[1, 2])


# ---------------------------------------------------------------- image_patches


def test_patches() -> None:
    # ViT-B/16 at 224: 196 patches and a class token; 768 weights and a bias for each of 768 outputs
    r = run("image_patches", height=224, width=224, patch=16, class_tokens=1, hidden=768)
    assert (
        r["tokens"] == 197
        and r["values_per_patch"] == 768
        and r["embedding_parameters"] == 769 * 768
    )
    m = run("image_patches", height=1000, width=600, patch=14, merge=2, frames=5, frame_patch=2)
    cells = {
        (y // 28, x // 28, f // 2) for y in range(1000) for x in range(0, 600, 4) for f in range(5)
    }
    assert m["tokens"] == len(cells) and m["patches"] == 4 * len(cells) and m["grid"] == [3, 36, 22]
    assert m["size_used"] == [1008, 616] and m["values_per_patch"] == 14 * 14 * 3 * 2
    assert "padded" in warned("image_patches", height=1000, width=600, patch=14)
    assert not warned("image_patches", height=224, width=224, patch=16)
    small = run("image_patches", height=1120, width=560, patch=14, merge=2, max_tokens=200)
    assert small["size_that_fits"] == [560, 280] and small["tokens_that_fit"] == 200
    same = run("image_patches", height=56, width=56, patch=14, max_tokens=500)
    assert same["size_that_fits"] == [56, 56] and same["tokens_that_fit"] == 16
    assert "no room" in bad(
        "image_patches", height=56, width=56, patch=14, max_tokens=1, class_tokens=1
    )
