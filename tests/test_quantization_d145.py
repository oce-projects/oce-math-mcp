"""Number formats and quantization, level 32 (D145).

Expected values come from published tables or from methods independent of the code's formulas:
- formats: every bit pattern decoded one by one, numpy's float16 and the bytes of `struct`;
- GGUF blocks: the reference quantizers of gguf-py (float32, vectorised), written again here;
- noise: the table of J. Max (1960) and numerical integration;
- GPTQ: after each rounding, the free weights solved again by least squares;
- integer kernels: Python integers over all the extreme products.
"""

from __future__ import annotations

import itertools
import math
import struct
from fractions import Fraction

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.stats import laplace, norm

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_drawer_and_level_32() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "quantization")
    assert d.parent == "eng_calc" and len(d.ops) == 10
    assert next(x for x in levels.LEVELS if x.number == 32).tools == ("quantization",)


# ---------------------------------------------------------------- float_format


def _decode(code: int, e: int, m: int, special: str) -> float | None:
    """Value of a positive bit pattern; None for infinity and NaN."""
    field, frac = code >> m, code & (2**m - 1)
    if special == "ieee" and field == 2**e - 1:
        return None
    if special == "one_nan" and code == 2 ** (e + m) - 1:
        return None
    bias = 2 ** (e - 1) - 1
    if field == 0:
        return float(Fraction(frac, 2**m) * Fraction(2) ** (1 - bias))
    return float((1 + Fraction(frac, 2**m)) * Fraction(2) ** (field - bias))


SMALL = {
    "fp8_e5m2": (5, 2, "ieee"),
    "fp8_e4m3": (4, 3, "one_nan"),
    "fp6_e3m2": (3, 2, "none"),
    "fp6_e2m3": (2, 3, "none"),
    "fp4_e2m1": (2, 1, "none"),
}


@pytest.mark.parametrize("name", SMALL)
def test_small_formats_pattern_by_pattern(name: str) -> None:
    e, m, special = SMALL[name]
    values = {c: v for c in range(2 ** (e + m)) if (v := _decode(c, e, m, special)) is not None}
    r = run("float_format", format=name)
    assert r["largest"] == max(values.values()) and r["bits"] == 1 + e + m
    assert r["finite_values"] == 2 * len(values) - 1
    assert r["smallest_subnormal"] == values[1] and r["smallest_normal"] == values[2**m]
    rng = np.random.default_rng(3)
    for v in [
        0.0,
        *(rng.uniform(0, r["largest"], 6)),
        *(rng.uniform(0, 3 * r["smallest_normal"], 6)),
    ]:
        got = run("float_format", format=name, value=-float(v))
        near = min(abs(v - x) for x in values.values())
        assert abs(got["error"]) == pytest.approx(near, rel=1e-9, abs=1e-18) and not got["overflow"]
        code = int(got["pattern"], 16)
        assert values[code & (2 ** (e + m) - 1)] == -got["nearest"]
        if v:
            assert code >> (e + m) == 1


def test_known_limits() -> None:
    # OCP FP8: 448 and 57,344; IEEE half: 65,504; bf16: 3.3895e38
    assert run("float_format", format="fp8_e4m3")["largest"] == 448
    assert run("float_format", format="fp8_e5m2")["largest"] == 57344
    assert run("float_format", format="fp16")["largest"] == 65504
    assert run("float_format", format="bf16")["largest"] == pytest.approx(3.3895e38, rel=1e-4)
    f = run("float_format", format="fp32")
    assert f["largest"] == pytest.approx(float(np.finfo(np.float32).max), rel=1e-14) and f[
        "epsilon"
    ] == pytest.approx(2**-23, rel=1e-14, abs=0)
    assert run("float_format", format="fp64")["largest"] == pytest.approx(
        np.finfo(np.float64).max, rel=1e-14
    )
    assert f["decimal_digits"] == pytest.approx(6.92, abs=0.01) and f["bias"] == 127


def test_rounding_against_numpy_and_struct() -> None:
    for v in (0.1, -1 / 3, 1e-7, 65503, 2049, 2051, 5.96e-8, 1234.567):
        r = run("float_format", format="fp16", value=v)
        assert r["nearest"] == pytest.approx(float(np.float16(v)), rel=1e-14, abs=0)
        assert int(r["pattern"], 16) == int(np.float16(v).view(np.uint16))
        s = run("float_format", format="fp32", value=v)
        assert int(s["pattern"], 16) == struct.unpack(">I", struct.pack(">f", v))[0]
    big = run("float_format", format="fp8_e4m3", value=1000)
    assert big["overflow"] is True and big["nearest"] == 448
    assert run("float_format", format="fp8_e4m3", value=460)["overflow"] is False
    assert run("float_format", format="fp8_e4m3", value=470)["overflow"] is True
    own = run("float_format", exponent_bits=5, mantissa_bits=10)
    assert own["largest"] == 65504
    assert "At most" in bad("float_format", exponent_bits=12, mantissa_bits=10)
    assert run("float_format", format="fp16", value=0.1)["relative_error"] == pytest.approx(
        abs(float(np.float16(0.1)) - 0.1) / 0.1
    )


# ---------------------------------------------------------------- quantize_values


def _gguf(x: np.ndarray, kind: str) -> tuple[np.ndarray, np.ndarray]:
    """gguf-py, quants.py: integers and values read back, blocks of 32 float32 numbers."""
    b = x.astype(np.float32).reshape(-1, 32)
    if kind == "Q8_0":
        d = np.abs(b).max(axis=1, keepdims=True) / np.float32(127)
        y = b / d
        q = np.sign(y) * np.floor(np.abs(y) + 0.5)
        return q, q * d.astype(np.float16).astype(np.float32)
    if kind == "Q4_0":
        top = np.take_along_axis(b, np.abs(b).argmax(axis=-1, keepdims=True), axis=-1)
        d = top / -8
        q = np.trunc(b / d + np.float32(8.5)).clip(0, 15) - 8
        return q, q * d.astype(np.float16).astype(np.float32)
    lo = b.min(axis=-1, keepdims=True)
    d = (b.max(axis=-1, keepdims=True) - lo) / 15
    q = np.trunc((b - lo) / d + np.float32(0.5)).clip(0, 15)
    half = d.astype(np.float16).astype(np.float32), lo.astype(np.float16).astype(np.float32)
    return q, q * half[0] + half[1]


@pytest.mark.parametrize(
    ("kind", "bits", "mode"),
    [("Q8_0", 8, "symmetric"), ("Q4_0", 4, "signed_max"), ("Q4_1", 4, "min_max")],
)
def test_gguf_blocks(kind: str, bits: int, mode: str) -> None:
    x = np.random.default_rng(11).normal(0.01, 0.05, 128).astype(np.float32)
    q, back = _gguf(x, kind)
    r = run(
        "quantize_values",
        values=[float(v) for v in x],
        bits=bits,
        mode=mode,
        group_size=32,
        scale_format="fp16",
    )
    assert r["integers"] == q.ravel().astype(int).tolist() and len(r["scales"]) == 4
    assert r["restored"] == pytest.approx(back.ravel().tolist(), rel=1e-5, abs=1e-8)
    e = back.ravel().astype(float) - x.astype(float)
    assert r["mse"] == pytest.approx(np.mean(e**2), rel=1e-4, abs=0)
    assert r["max_error"] == pytest.approx(np.abs(e).max(), rel=1e-4)
    assert r["sqnr_db"] == pytest.approx(
        10 * math.log10(np.sum(x.astype(float) ** 2) / np.sum(e**2)), abs=1e-3
    )


def test_zero_point_by_hand() -> None:
    # range -1 to 3 in 255 steps: S = 4/255, Z = 64 (63.75 rounded); 0 comes back as 0
    r = run("quantize_values", values=[-1, 0, 0.5, 3], bits=8, mode="zero_point")
    assert r["zero_points"] == [64] and r["scales"] == pytest.approx([4 / 255])
    assert r["integers"] == [0, 64, 96, 255] and r["restored"][1] == 0
    # only positive values: the range starts from 0
    up = run("quantize_values", values=[2, 4], bits=8, mode="zero_point")
    assert up["zero_points"] == [0] and up["integers"] == [128, 255]
    down = run("quantize_values", values=[-2, -4], bits=8, mode="zero_point")
    assert down["zero_points"] == [255] and down["integers"] == [127, 0]


def test_quantize_edges() -> None:
    for mode in ("symmetric", "zero_point", "min_max", "signed_max"):
        r = run("quantize_values", values=[0, 0, 0], bits=4, mode=mode)
        assert r["restored"] == [0, 0, 0] and r["mse"] == 0 and r["sqnr_db"] is None
    assert run("quantize_values", values=[5, 5], bits=4, mode="min_max")["restored"] == [5, 5]
    r = run("quantize_values", values=[1, -0.5, 0.25], bits=3)
    assert r["integers"] == [3, -2, 1] and r["scales"] == pytest.approx(
        [1 / 3]
    )  # halves away from 0
    assert run("quantize_values", values=[-1, 0.5], bits=3)["integers"] == [-3, 2]
    assert "2 to 16" in bad("quantize_values", values=[1], bits=17)
    assert "list" in bad("quantize_values", values=1, bits=8)


# ---------------------------------------------------------------- codebook_quantize


def test_nf4_is_the_table_of_bitsandbytes() -> None:
    table = [-1.0, -0.6961928, -0.5250731, -0.39491749, -0.28444138, -0.18477343, -0.09105004, 0.0,
             0.07958030, 0.16093020, 0.24611230, 0.33791524, 0.44070983, 0.56261700, 0.72295684, 1.0]  # fmt: skip
    r = run("codebook_quantize", values=[2.0, -1.0, 0.1, 0.17])
    assert r["levels"] == pytest.approx(table, abs=1e-6)
    assert r["bits_per_value"] == 4 and r["scales"] == [2.0]
    want = [min(table, key=lambda t: abs(t - v / 2)) * 2 for v in (2.0, -1.0, 0.1, 0.17)]
    assert r["restored"] == pytest.approx(want, abs=1e-6)
    assert [table[i] * 2 for i in r["indices"]] == pytest.approx(want, abs=1e-6)


def test_other_codes() -> None:
    # BitNet: the scale is the mean magnitude, 0.5; -0.2 / 0.5 rounds to 0
    t = run("codebook_quantize", values=[0.9, -0.2, -0.6, 0.3], code="ternary")
    assert t["scales"] == [0.5] and t["restored"] == [0.5, 0, -0.5, 0.5]
    assert t["bits_per_value"] == pytest.approx(1.58496, abs=1e-5) and t["zero_fraction"] == 0.25
    f = run("codebook_quantize", values=[12, 5, -1, 0], code="fp4_e2m1")
    assert f["scales"] == [2] and len(f["levels"]) == 15 and f["restored"][0] == 12
    assert f["restored"][2:] == [-1, 0]
    g = run("codebook_quantize", values=[1, 3, 10, 30], code="levels", levels=[4, 1, 2], scale=1)
    assert g["restored"] == [1, 2, 4, 4] or g["restored"] == [1, 4, 4, 4]
    two = run("codebook_quantize", values=[1, 0.1, 10, 1], group_size=2)
    assert two["scales"] == [1, 10]
    assert run("codebook_quantize", values=[0, 0])["restored"] == [0, 0]
    assert "levels" in bad("codebook_quantize", values=[1], code="levels")
    assert "levels" in bad("codebook_quantize", values=[1], levels=[1, 2])
    assert "two different" in bad("codebook_quantize", values=[1], code="levels", levels=[1, 1])


# ---------------------------------------------------------------- quantized_size


@pytest.mark.parametrize(
    ("name", "bpw"),
    [("Q8_0", 8.5), ("Q6_K", 6.5625), ("Q5_K", 5.5), ("Q4_K", 4.5), ("q4_0", 4.5), ("Q4_1", 5), ("Q3_K", 3.4375),
     ("Q2_K", 2.625), ("IQ4_XS", 4.25), ("TQ1_0", 1.6875), ("BF16", 16), ("MXFP4", 4.25), ("NVFP4", 4.5)],
)  # fmt: skip
def test_gguf_bits_per_weight(name: str, bpw: float) -> None:
    r = run("quantized_size", types=name, parameters=8e9)
    assert r["bits_per_weight"] == bpw and r["total_bytes"] == 1e9 * bpw
    assert r["compression"] == pytest.approx(16 / bpw)


def test_block_formulas_and_mixes() -> None:
    # QLoRA: 4 bits, blocks of 64, 8-bit scales, one 32-bit constant every 256 blocks: + 0.127 bits
    r = run(
        "quantized_size",
        parameters=65e9,
        bits=4,
        group_size=64,
        scale_bits=8,
        super_group=256,
        super_bits=32,
    )
    assert r["bits_per_weight"] == pytest.approx(4 + 0.127, abs=5e-4)
    plain = run("quantized_size", parameters=65e9, bits=4, group_size=64, scale_bits=32)
    assert plain["bits_per_weight"] == 4.5
    # Q4_1 by its parts: a 16-bit scale and a 16-bit offset every 32 values
    assert (
        run("quantized_size", parameters=1e9, bits=4, group_size=32, scale_bits=16, zero_bits=16)[
            "bits_per_weight"
        ]
        == 5
    )
    mix = run(
        "quantized_size",
        types=["Q8_0", "F16"],
        parameters=[30e9, 2e9],
        target_size=[32, "GiB"],
        reference_bits=32,
    )
    assert mix["bytes_by_part"] == [31.875e9, 4e9] and mix["total_bytes"] == 35.875e9
    assert mix["compression"] == pytest.approx(128 / 35.875)
    assert mix["fits"] is False and mix["bits_that_fit"] == pytest.approx(32 * 2**30 / 4e9)
    assert mix["total_gib"] == pytest.approx(35.875e9 / 2**30)
    assert "mixes" in bad("quantized_size", types="Q4_K_M", parameters=1e9)
    assert "Unknown" in bad("quantized_size", types="Q9", parameters=1e9)
    assert "each part" in bad("quantized_size", types=["Q8_0"], parameters=[1e9, 1e9])
    assert "group_size" in bad("quantized_size", parameters=1e9, bits=4, scale_bits=16)
    assert "super_group" in bad(
        "quantized_size", parameters=1e9, bits=4, group_size=64, super_bits=16
    )
    assert "> 0" in bad("quantized_size", types=["Q8_0", "F16"], parameters=[1e9, -1])


# ---------------------------------------------------------------- quantization_noise


@pytest.mark.parametrize(
    ("levels_", "step", "mse"), [(4, 0.9957, 0.1188), (8, 0.5860, 0.03744), (16, 0.3352, 0.01154)]
)
def test_best_uniform_quantizer_of_max_1960(levels_: int, step: float, mse: float) -> None:
    r = run("quantization_noise", levels=levels_)
    assert r["step"] == pytest.approx(step, abs=6e-5) and r["mse"] == pytest.approx(mse, rel=6e-4)
    assert r["best_clip"] == r["clip"] == pytest.approx(step * levels_ / 2, abs=5e-4)


@pytest.mark.parametrize(
    ("name", "pdf"),
    [("gaussian", norm.pdf), ("laplace", lambda t: laplace.pdf(t, scale=1 / math.sqrt(2)))],
)
def test_noise_against_integration(name: str, pdf) -> None:
    std, clip, n = 0.02, 0.05, 6
    c, step = clip / std, 2 * clip / std / n
    values = [-c + step * (i + 0.5) for i in range(n)]
    inner = sum(
        quad(lambda t, v=v: (t - v) ** 2 * pdf(t), v - step / 2, v + step / 2, epsabs=1e-13)[0]
        for v in values
    )
    outer = 2 * quad(lambda t: (t - values[-1]) ** 2 * pdf(t), c, 40, epsabs=1e-13, limit=200)[0]
    r = run("quantization_noise", levels=n, distribution=name, std=std, clip=clip)
    assert r["rounding_mse"] == pytest.approx(inner * std**2, rel=1e-7, abs=0)
    assert r["clipping_mse"] == pytest.approx(outer * std**2, rel=1e-7, abs=0)
    assert r["mse"] == pytest.approx((inner + outer) * std**2, rel=1e-7, abs=0)
    assert (
        r["sqnr_db"] == pytest.approx(-10 * math.log10(inner + outer))
        and r["best_sqnr_db"] > r["sqnr_db"]
    )
    assert r["best_clip"] == pytest.approx(
        run("quantization_noise", levels=n, distribution=name, std=std)["clip"]
    )


def test_six_decibels_a_bit() -> None:
    for bits in (4, 8):
        r = run("quantization_noise", bits=bits, distribution="uniform")
        assert r["sqnr_db"] == pytest.approx(20 * bits * math.log10(2), abs=1e-3)
        assert r["best_clip"] == pytest.approx(math.sqrt(3), rel=1e-4) and r["levels"] == 2**bits
    s = run("quantization_noise", bits=10, distribution="sine", clip=math.sqrt(2))
    assert s["sqnr_db"] == pytest.approx(1.761 + 6.0206 * 10, abs=0.1)
    t = np.sin(2 * np.pi * (np.arange(2_000_003) + 0.5) / 2_000_003)  # a sine cut into 1,024 steps
    e = (np.floor(np.clip((t + 1) * 512, 0, 1023.5)) + 0.5) / 512 - 1 - t
    assert s["sqnr_db"] == pytest.approx(10 * math.log10(0.5 / np.mean(e * e)), abs=1e-3)
    assert "16 bits" in bad("quantization_noise", bits=17)


# ---------------------------------------------------------------- requantize_multiplier


def test_requantize_with_integers_only() -> None:
    scales = {"input_scale": 0.02, "weight_scale": 0.005, "output_scale": 0.07}
    acc = [0, 1000, -1000, 123456, -98765, 350, 2**31 - 1]
    r = run("requantize_multiplier", **scales, accumulators=acc, zero_point=3)
    m = Fraction(r["mantissa"], 2**31) / Fraction(2) ** r["shift"]
    assert 2**30 <= r["mantissa"] < 2**31
    assert float(m) == pytest.approx(0.02 * 0.005 / 0.07, rel=1e-9, abs=0)
    assert r["relative_error"] == pytest.approx(
        abs(float(m) / (0.02 * 0.005 / 0.07) - 1), abs=1e-12
    )
    want = [min(max(math.floor(a * m + Fraction(1, 2)) + 3, -128), 127) for a in acc]
    assert r["outputs"] == want and r["saturated"] == sum(w in (-128, 127) for w in want)
    big = run(
        "requantize_multiplier",
        input_scale=3,
        weight_scale=1,
        output_scale=1,
        accumulators=[5],
        low=0,
        high=255,
    )
    assert big["shift"] == -2 and big["outputs"] == [15]
    edge = run("requantize_multiplier", input_scale=1 - 2**-40, weight_scale=1, output_scale=1)
    assert edge["mantissa"] == 2**30 and edge["shift"] == -1
    assert "whole numbers" in bad("requantize_multiplier", **scales, accumulators=[1.5])
    assert "below" in bad("requantize_multiplier", **scales, accumulators=[1], low=5, high=5)


# ---------------------------------------------------------------- dot_product_width


@pytest.mark.parametrize(
    "kinds", list(itertools.product(("signed", "symmetric", "unsigned"), repeat=2))
)
def test_extreme_sums(kinds: tuple[str, str]) -> None:
    def values(bits: int, kind: str) -> range:
        return {
            "signed": range(-(2 ** (bits - 1)), 2 ** (bits - 1)),
            "symmetric": range(1 - 2 ** (bits - 1), 2 ** (bits - 1)),
            "unsigned": range(2**bits),
        }[kind]

    products = [a * b for a in values(4, kinds[0]) for b in values(3, kinds[1])]
    r = run(
        "dot_product_width",
        terms=7,
        bits_a=4,
        bits_b=3,
        kind_a=kinds[0],
        kind_b=kinds[1],
        accumulator_bits=9,
    )
    lo, hi = 7 * min(products), 7 * max(products)
    assert (r["smallest_sum"], r["largest_sum"]) == (lo, hi)
    w = next(w for w in range(1, 40) if -(2 ** (w - 1)) <= lo and hi < 2 ** (w - 1))
    assert r["bits_needed"] == w and r["fits"] is (w <= 9)
    most = max(n for n in range(500) if n * min(products) >= -256 and n * max(products) <= 255)
    assert r["terms_that_fit"] == most


def test_known_kernels() -> None:
    # two u8 x s8 products already overflow 16 bits (the saturation of pmaddubsw)
    r = run("dot_product_width", terms=2, kind_a="unsigned", accumulator_bits=16)
    assert r["smallest_sum"] == -65280 and r["fits"] is False and r["terms_that_fit"] == 1
    assert run("dot_product_width", accumulator_bits=32)["terms_that_fit"] == 131071


# ---------------------------------------------------------------- gptq_row


@pytest.mark.parametrize("seed", range(6))
def test_gptq_against_least_squares(seed: int) -> None:
    rng = np.random.default_rng(seed)
    base = rng.normal(size=(40, 3))
    x = base @ rng.normal(size=(3, 6)) + 0.1 * rng.normal(size=(40, 6))  # inputs that move together
    w = rng.normal(size=6)
    s, top = float(np.abs(w).max()) / 3, 3  # 3 bits
    damp = 0.01 * np.mean(np.sum(x * x, axis=0))
    a = np.vstack([x, math.sqrt(damp) * np.eye(6)])
    q = np.zeros(6)
    now = w.copy()
    for i in range(6):
        v = now[i] / s
        q[i] = min(max(math.copysign(math.floor(abs(v) + 0.5), v), -top - 1), top)
        if i < 5:  # the rest again from scratch: min |A (w - fixed - free)|
            left = a @ w - a[:, : i + 1] @ (s * q[: i + 1])
            now[i + 1 :] = np.linalg.lstsq(a[:, i + 1 :], left, rcond=None)[0]
    r = run("gptq_row", weights=w.tolist(), inputs=x.tolist(), bits=3)
    assert r["integers"] == q.astype(int).tolist() and r["scale"] == pytest.approx(s)
    assert r["restored"] == pytest.approx((s * q).tolist())
    assert r["output_mse"] == pytest.approx(np.mean((x @ (w - s * q)) ** 2))
    plain = np.clip(np.round(w / s), -4, 3)
    assert r["plain_integers"] == plain.astype(int).tolist()
    assert r["plain_output_mse"] == pytest.approx(np.mean((x @ (w - s * plain)) ** 2))


def test_gptq_beats_plain_rounding_on_inputs_that_move_together() -> None:
    rng, ratios = np.random.default_rng(0), []
    for _ in range(20):
        x = rng.normal(size=(60, 2)) @ rng.normal(size=(2, 12)) + 0.05 * rng.normal(size=(60, 12))
        r = run("gptq_row", weights=rng.normal(size=12).tolist(), inputs=x.tolist(), bits=4)
        ratios.append(r["output_mse"] / r["plain_output_mse"])
    assert float(np.median(ratios)) < 0.5


def test_gptq_with_independent_inputs_is_plain_rounding() -> None:
    r = run(
        "gptq_row",
        weights=[0.9, -0.33, 0.1],
        inputs=[[1, 0, 0], [0, 1, 0], [0, 0, 1]],
        bits=4,
        scale=0.2,
        damping=0,
    )
    assert (
        r["integers"] == r["plain_integers"] == [5, -2, 1]
        and r["output_mse"] == r["plain_output_mse"]
    )
    held = run("gptq_row", weights=[-10, 10], inputs=[[1, 0], [0, 1]], bits=4, scale=1)
    assert held["integers"] == held["plain_integers"] == [-8, 7]
    assert "samples" in bad("gptq_row", weights=[1, 2], inputs=[[1, 2, 3]])
    assert "damping" in bad("gptq_row", weights=[1, 2], inputs=[[1, 1]], damping=0)
    assert "all 0" in bad("gptq_row", weights=[0, 0], inputs=[[1, 1]])


# ---------------------------------------------------------------- smoothquant_scales


def test_smoothquant_keeps_the_product() -> None:
    act, wei = [100, 1, 4], [0.5, 2, 1]
    r = run("smoothquant_scales", activation_max=act, weight_max=wei)
    for a, w, s, na, nw in zip(
        act, wei, r["scales"], r["new_activation_max"], r["new_weight_max"], strict=True
    ):
        assert na * nw == pytest.approx(a * w) and na == pytest.approx(a / s)
        assert na == pytest.approx(nw)  # alpha 0.5: the same largest value for both
    assert r["activation_spread"] == 100 and r["weight_spread"] == 4
    assert r["new_activation_spread"] == pytest.approx(math.sqrt(50 / 2))
    assert r["new_weight_spread"] == pytest.approx(math.sqrt(50 / 2))
    all_in = run("smoothquant_scales", activation_max=act, weight_max=wei, alpha=1)
    assert all_in["new_activation_max"] == pytest.approx([1, 1, 1])
    assert all_in["new_activation_spread"] == pytest.approx(1)
    assert all_in["new_weight_spread"] == pytest.approx(50 / 2)
    assert "between 0 and 1" in bad(
        "smoothquant_scales", activation_max=act, weight_max=wei, alpha=2
    )
    assert "each channel" in bad("smoothquant_scales", activation_max=act, weight_max=[1, 1])
    assert "each channel" in bad("smoothquant_scales", activation_max=[0, 1], weight_max=[1, 1])


# ---------------------------------------------------------------- sparse_storage


def test_sparse_formats_by_counting() -> None:
    rng = np.random.default_rng(2)
    a = rng.random((64, 100)) < 0.25  # values kept
    kept = int(a.sum())
    p = {"rows": 64, "columns": 100, "value_bits": 8, "pointer_bits": 16}
    r = run("sparse_storage", **p, sparsity=1 - kept / 6400)
    bits = {
        "bitmap": sum(1 + 8 * bool(v) for v in a.ravel()),
        "coordinates": sum(8 + 6 + 7 for v in a.ravel() if v),
        "compressed_rows": 65 * 16 + sum(8 + 7 for v in a.ravel() if v),
    }
    assert r["bytes_by_format"] == pytest.approx({k: v / 8 for k, v in bits.items()})
    assert r["best_format"] == min(bits, key=lambda k: bits[k]) and r["nonzeros"] == pytest.approx(
        kept
    )
    assert r["dense_bytes"] == 6400 and r["operations_left"] == pytest.approx(kept / 6400)
    assert r["best_compression"] == pytest.approx(51200 / min(bits.values()))
    for name, limit in r["break_even_sparsity"].items():
        at = run("sparse_storage", **p, sparsity=limit)
        assert at["bytes_by_format"][name] == pytest.approx(6400)
    assert run("sparse_storage", **p, sparsity=1)["best_compression"] is None
    assert "between 0 and 1" in bad("sparse_storage", **p, sparsity=50)
