"""eng_calc: number formats and quantization of neural networks, level 32 (D145).

Sources: IEEE 754 formats; P. Micikevicius et al., FP8 Formats for Deep Learning (arXiv 2209.05433): E4M3 keeps one NaN and has
no infinity, largest value 448; B. Rouhani et al., Microscaling Data Formats (arXiv 2310.10537): blocks of 32 with an 8-bit scale,
FP6 and FP4 without special values; B. Jacob et al. (arXiv 1712.05877): r = S (q - Z), multiplier M = 2^-n M0 with M0 in
[0.5, 1) held as an int32; block layouts and rounding of the GGUF types: gguf-py of llama.cpp (constants.py, quants.py);
T. Dettmers et al., QLoRA (arXiv 2305.14314): NF4 and double quantization, with the 16 values built as in bitsandbytes
(create_normal_map); S. Ma et al., BitNet b1.58 (arXiv 2402.17764): ternary weights scaled by their mean magnitude;
J. Max, Quantizing for Minimum Distortion (IRE Trans. Inf. Theory 6, 1960): best step of a uniform quantizer;
E. Frantar et al., GPTQ (arXiv 2210.17323), eq. 2-3; G. Xiao et al., SmoothQuant (arXiv 2211.10438), eq. 4.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import norm

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need, one_of, op, qty
from .eng_llm import _bad, _count, _opt

_MAX_VALUES = 1024

# name: exponent bits, mantissa bits, special values
_FORMATS = {
    "fp64": (11, 52, "ieee"),
    "fp32": (8, 23, "ieee"),
    "fp16": (5, 10, "ieee"),
    "bf16": (8, 7, "ieee"),
    "fp8_e5m2": (5, 2, "ieee"),
    "fp8_e4m3": (4, 3, "one_nan"),
    "fp6_e3m2": (3, 2, "none"),
    "fp6_e2m3": (2, 3, "none"),
    "fp4_e2m1": (2, 1, "none"),
}

# GGUF type: values and bytes of a block
_GGUF = {
    "F64": (1, 8), "F32": (1, 4), "F16": (1, 2), "BF16": (1, 2), "I8": (1, 1),
    "Q8_0": (32, 34), "Q6_K": (256, 210), "Q5_K": (256, 176), "Q5_0": (32, 22), "Q5_1": (32, 24),
    "Q4_K": (256, 144), "Q4_0": (32, 18), "Q4_1": (32, 20), "Q3_K": (256, 110), "Q2_K": (256, 84),
    "IQ4_NL": (32, 18), "IQ4_XS": (256, 136), "IQ3_S": (256, 110), "IQ3_XXS": (256, 98),
    "IQ2_S": (256, 82), "IQ2_XS": (256, 74), "IQ2_XXS": (256, 66), "IQ1_M": (256, 56), "IQ1_S": (256, 50),
    "TQ1_0": (256, 54), "TQ2_0": (256, 66), "MXFP4": (32, 17), "NVFP4": (64, 36),
}  # fmt: skip


def _vector(p: dict[str, Any], key: str, limit: int = _MAX_VALUES) -> np.ndarray:
    raw = p.get(key)
    if not isinstance(raw, list) or not 1 <= len(raw) <= limit:
        raise _bad(f"params.{key} must be a list of 1 to {limit} numbers.")
    return np.array([need({key: x}, key, None, positive=False) for x in raw])


def _db(signal: float, noise: float) -> float | None:
    """Signal to noise in dB; None without noise or without signal."""
    return 10 * math.log10(signal / noise) if signal > 0 and noise > 0 else None


def _errors(x: np.ndarray, back: np.ndarray) -> dict[str, Any]:
    e = back - x
    mse = float(np.mean(e * e))
    return {
        "restored": back.tolist(),
        "mse": mse,
        "max_error": float(np.max(np.abs(e))),
        "sqnr_db": _db(float(np.mean(x * x)), mse),
    }


def _groups(p: dict[str, Any], x: np.ndarray) -> list[np.ndarray]:
    size = _count(p, "group_size", len(x))
    return [x[i : i + size] for i in range(0, len(x), size)]


# ------------------------------------------------------------------ float_format


def _limits(e: int, m: int, special: str) -> tuple[int, float, float, float]:
    """Bias, largest value, smallest normal and smallest subnormal."""
    bias = 2 ** (e - 1) - 1
    top = 2**e - 1 - bias - (special == "ieee")
    steps = 2 ** (m + 1) - 1 - (special == "one_nan")
    return bias, math.ldexp(steps, top - m), math.ldexp(1, 1 - bias), math.ldexp(1, 1 - bias - m)


def _nearest(v: float, e: int, m: int, special: str) -> tuple[float, int, bool]:
    """Nearest value (ties to even), its bit pattern, and whether v is beyond the largest one (then the largest)."""
    bias, top, normal, _ = _limits(e, m, special)
    a = abs(v)
    power = max(math.frexp(a)[1] - 1, 1 - bias)
    r = math.ldexp(round(math.ldexp(a, m - power)), power - m) if a < 2 * top else math.inf
    over = r > top
    r = min(r, top)
    if r < normal:
        code = int(math.ldexp(r, bias - 1 + m))
    else:
        power = math.frexp(r)[1] - 1
        code = ((power + bias) << m) + int(math.ldexp(r, m - power)) - (1 << m)
    if math.copysign(1, v) < 0:
        code |= 1 << (e + m)
    return math.copysign(r, v), code, over


@op("float_format", ("format", "exponent_bits", "mantissa_bits", "special", "value"))
def _float(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if one_of(p, ("format", "exponent_bits"), "the format") == "format":
        e, m, special = _FORMATS[choice(p, "format", tuple(_FORMATS))]
    else:
        e, m = _count(p, "exponent_bits", lo=2), _count(p, "mantissa_bits")
        special = choice(p, "special", ("ieee", "one_nan", "none"), "ieee")
        if e > 11 or m > 52:
            raise _bad("At most 11 exponent_bits and 52 mantissa_bits.")
    bias, top, normal, sub = _limits(e, m, special)
    patterns = 2 ** (e + m) - {"ieee": 2**m, "one_nan": 1, "none": 0}[special]
    out: dict[str, Any] = {
        "bits": 1 + e + m,
        "bias": bias,
        "largest": top,
        "smallest_normal": normal,
        "smallest_subnormal": sub,
        "epsilon": 2.0**-m,
        "decimal_digits": m * math.log10(2),
        "finite_values": 2 * patterns - 1,
    }
    ctx.formatted = f"{1 + e + m} bits: up to {fmt_sig(top, 7)}, step 2^-{m} around 1."
    if p.get("value") is not None:
        v = need(p, "value", None, positive=False)
        r, code, over = _nearest(v, e, m, special)
        out |= {
            "nearest": r,
            "error": r - v,
            "relative_error": abs(r - v) / abs(v) if v else 0.0,
            "pattern": f"0x{code:0{math.ceil((1 + e + m) / 4)}x}",
            "overflow": over,
        }
        ctx.formatted = f"{v:g} becomes {fmt_sig(r, 9)} ({out['pattern']})."
        if over:
            ctx.warn("The value is beyond the largest one: given as the largest, some systems give infinity.")  # fmt: skip
    ctx.formula = "value = (-1)^s 1.mantissa 2^(exponent - bias), without the leading 1 when the exponent is 0; ties to even"
    return out


# ------------------------------------------------------------------ quantize_values


def _away(x: np.ndarray) -> np.ndarray:
    """Nearest integer, halves away from zero."""
    return np.sign(x) * np.floor(np.abs(x) + 0.5)


def _quantize_group(x: np.ndarray, bits: int, mode: str, half: bool) -> tuple[np.ndarray, float, float]:  # fmt: skip
    """Integers, scale and offset (the smallest value for min_max, the zero point for zero_point)."""

    def held(v: float) -> float:
        return _nearest(v, 5, 10, "ieee")[0] if half else v

    n = 2**bits - 1
    lo, hi = float(np.min(x)), float(np.max(x))
    if mode == "symmetric":
        d = max(-lo, hi) / (2 ** (bits - 1) - 1)
        return (_away(x / d) if d else 0 * x), held(d), 0.0
    if mode == "signed_max":
        d = float(x[np.argmax(np.abs(x))]) / -(2 ** (bits - 1))
        q = np.clip(np.floor(x / d + 2 ** (bits - 1) + 0.5), 0, n) - 2 ** (bits - 1) if d else 0 * x
        return q, held(d), 0.0
    if mode == "min_max":
        d = (hi - lo) / n
        return (np.clip(np.floor((x - lo) / d + 0.5), 0, n) if d else 0 * x), held(d), held(lo)
    lo, hi = min(lo, 0.0), max(hi, 0.0)
    d = held((hi - lo) / n)
    z = float(np.clip(np.floor(-lo / d + 0.5), 0, n)) if d else 0.0
    return (np.clip(_away(x / d) + z, 0, n) if d else 0 * x), d, z


_MODES = ("symmetric", "zero_point", "min_max", "signed_max")


@op("quantize_values", ("values", "bits", "mode", "group_size", "scale_format"))
def _quantize(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x, bits = _vector(p, "values"), _count(p, "bits", 8, lo=2)
    if bits > 16:
        raise _bad("params.bits: 2 to 16.")
    mode = choice(p, "mode", _MODES, "symmetric")
    half = choice(p, "scale_format", ("exact", "fp16"), "exact") == "fp16"
    ints, back, scales, offsets = [], [], [], []
    for g in _groups(p, x):
        q, d, o = _quantize_group(g, bits, mode, half)
        ints.append(q)
        back.append(d * (q - o) if mode == "zero_point" else d * q + o)
        scales.append(d)
        offsets.append(o)
    out: dict[str, Any] = {"integers": [int(v) for v in np.concatenate(ints)], "scales": scales}
    if mode == "zero_point":
        out["zero_points"] = [int(z) for z in offsets]
    elif mode == "min_max":
        out["offsets"] = offsets
    out |= _errors(x, np.concatenate(back))
    ctx.formula = {
        "symmetric": "S = max|x| / (2^(b-1) - 1), q = round(x / S), x ~ S q",
        "signed_max": "S = -(value of largest magnitude) / 2^(b-1), x ~ S q, q from -2^(b-1) to 2^(b-1) - 1",
        "min_max": "S = (max - min) / (2^b - 1), q = round((x - min) / S), x ~ S q + min",
        "zero_point": "S = (max - min) / (2^b - 1) with 0 in the range, Z = round(-min / S), x ~ S (q - Z)",
    }[mode]
    ctx.formatted = f"{len(scales)} group{'s' * (len(scales) > 1)}, largest error {fmt_sig(out['max_error'], 4)}"
    if out["sqnr_db"] is not None:
        ctx.formatted += f", {fmt_sig(out['sqnr_db'], 4)} dB"
    ctx.formatted += "."
    return out


# ------------------------------------------------------------------ codebook_quantize


def _nf4() -> np.ndarray:
    """The 16 values of NF4: quantiles of the normal distribution, 8 below, 0 and 7 above, the largest one at 1."""
    edge = 0.9677083
    up = norm.ppf(np.linspace(edge, 0.5, 9)[:-1])
    down = -norm.ppf(np.linspace(edge, 0.5, 8)[:-1])
    v = np.sort(np.concatenate([up, [0.0], down]))
    return v / np.max(v)


@op("codebook_quantize", ("values", "code", "levels", "scale", "group_size"))
def _codebook(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x = _vector(p, "values")
    code = choice(p, "code", ("nf4", "fp4_e2m1", "ternary", "levels"), "nf4")
    if (code == "levels") != (p.get("levels") is not None):
        raise _bad('params.levels, the list of values, goes with code "levels".')
    if code == "nf4":
        book = _nf4()
    elif code == "ternary":
        book = np.array([-1.0, 0.0, 1.0])
    elif code == "fp4_e2m1":
        pos = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0]
        book = np.array([-v for v in reversed(pos)] + [0.0, *pos])
    else:
        book = np.unique(_vector(p, "levels", 256))
        if len(book) < 2:
            raise _bad("params.levels needs two different values.")
    given = qty(p, "scale", None, need=False)
    top = float(np.max(np.abs(book)))
    index, back, scales = [], [], []
    for g in _groups(p, x):
        size = float(np.mean(np.abs(g)) if code == "ternary" else np.max(np.abs(g)) / top)
        s = given if given is not None else size
        i = np.argmin(np.abs(g[:, None] / (s or 1.0) - book[None, :]), axis=1)
        index += i.tolist()
        back.append(s * book[i])
        scales.append(s)
    out = {
        "levels": book.tolist(),
        "indices": index,
        "scales": scales,
        "bits_per_value": math.log2(len(book)),
        "zero_fraction": float(np.mean(book[index] == 0)),
    }
    out |= _errors(x, np.concatenate(back))
    ctx.formula = (
        "x ~ scale level, the nearest level; scale = largest magnitude / largest level, or the mean "
        "magnitude for ternary weights"
    )
    ctx.formatted = (
        f"{len(book)} levels, {fmt_sig(out['bits_per_value'], 4)} bits a value, mean squared error "
        f"{fmt_sig(out['mse'], 4)}."
    )
    return out


# ------------------------------------------------------------------ quantized_size


def _gguf_bits(name: Any) -> float:
    key = str(name).strip().upper()
    if key not in _GGUF:
        hint = (
            " Names that end in _S, _M or _L are mixes: give the types of the tensors, or the average bits."
            if key.endswith(("_S", "_M", "_L"))
            else ""
        )
        raise _bad(f"Unknown GGUF type '{name}'.{hint} Types: {', '.join(_GGUF)}.")
    values, size = _GGUF[key]
    return 8 * size / values


@op(
    "quantized_size",
    ("types", "parameters", "bits", "group_size", "scale_bits", "zero_bits", "super_group", "super_bits",
     "reference_bits", "target_size"),
)  # fmt: skip
def _size(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("parameters")
    counts = _vector(p, "parameters") if isinstance(raw, list) else np.array([need(p, "parameters", None)])  # fmt: skip
    if np.min(counts) <= 0:
        raise _bad("params.parameters must be > 0.")
    if one_of(p, ("types", "bits"), "the format") == "types":
        names = p["types"] if isinstance(p["types"], list) else [p["types"]]
        if len(names) != len(counts):
            raise _bad("params.types and params.parameters need one value for each part.")
        per = np.array([_gguf_bits(n) for n in names])
    else:
        b = need(p, "bits", None)
        extra = _opt(p, "scale_bits", None, 0.0) + _opt(p, "zero_bits", None, 0.0)
        more = _opt(p, "super_bits", None, 0.0)
        if (extra or more) and p.get("group_size") is None:
            raise _bad("params.scale_bits and params.zero_bits need params.group_size.")
        if more and p.get("super_group") is None:
            raise _bad("params.super_bits needs params.super_group (groups that share it).")
        size = _count(p, "group_size", 1)
        b += extra / size + more / (size * _count(p, "super_group", 1))
        per = np.full(len(counts), b)
    parts = counts * per / 8
    total, n = float(np.sum(parts)), float(np.sum(counts))
    ref = 16.0 if p.get("reference_bits") is None else need(p, "reference_bits", None)
    out: dict[str, Any] = {
        "bits_per_weight": 8 * total / n,
        "total_bytes": total,
        "total_gib": total / 2**30,
        "compression": ref / (8 * total / n),
    }
    if len(counts) > 1:
        out |= {"bits_by_part": per.tolist(), "bytes_by_part": parts.tolist()}
    if p.get("target_size") is not None:
        goal = need(p, "target_size", "data")
        out |= {"fits": total <= goal, "bits_that_fit": 8 * goal / n}
    ctx.units = {"total_bytes": "B", "total_gib": "GiB"}
    ctx.formula = (
        "bits a weight = bits + (scale_bits + zero_bits) / group_size + super_bits / (group_size "
        "super_group), or 8 bytes / values of a "
        "GGUF block; metadata of the file not counted"
    )
    ctx.formatted = (
        f"{fmt_sig(8 * total / n, 5)} bits a weight, {fmt_sig(total / 1e9, 5)} GB "
        f"({fmt_sig(total / 2**30, 5)} GiB)."
    )
    return out


# ------------------------------------------------------------------ quantization_noise

# distribution function and partial moments of order 1 and 2, standard deviation 1
_Moments = Callable[[np.ndarray], tuple[np.ndarray, np.ndarray, np.ndarray]]


def _gauss(x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    f, g = norm.cdf(x), norm.pdf(x)
    return f, -g, f - np.where(np.isinf(x), 0, np.nan_to_num(x) * g)


def _laplace(x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    k = math.sqrt(2)
    a = np.minimum(np.abs(x), 1e3)
    t = np.exp(-k * a) / 2
    m2 = t * (a * a + 2 * a / k + 2 / k**2)
    return (
        np.where(x < 0, t, 1 - t),
        -t * (a + 1 / k),
        np.where(x < 0, m2, 1 - m2),
    )


def _flat(x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    w = math.sqrt(3)
    c = np.clip(x, -w, w)
    return (c + w) / (2 * w), (c * c - 3) / (4 * w), (c**3 + w**3) / (6 * w)


def _sine(x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    c = np.clip(x / math.sqrt(2), -1, 1)
    s, r = np.arcsin(c) / math.pi, np.sqrt(1 - c * c) / math.pi
    return s + 0.5, -math.sqrt(2) * r, s - c * r + 0.5


_SHAPES: dict[str, _Moments] = {"gaussian": _gauss, "laplace": _laplace, "uniform": _flat, "sine": _sine}  # fmt: skip


def _noise(shape: _Moments, levels: int, clip: float) -> tuple[float, float]:
    """Mean squared error inside and outside +-clip, for equal steps with the values in their middle."""
    step = 2 * clip / levels
    edges = np.concatenate([[-np.inf], -clip + step * np.arange(levels + 1), [np.inf]])
    mid = -clip + step * (np.arange(levels) + 0.5)
    y = np.concatenate([[mid[0]], mid, [mid[-1]]])
    f, m1, m2 = (np.diff(v) for v in shape(edges))
    cell = np.maximum(m2 - 2 * y * m1 + y * y * f, 0)
    return float(np.sum(cell[1:-1])), float(cell[0] + cell[-1])


@op("quantization_noise", ("bits", "levels", "distribution", "std", "clip"))
def _noise_op(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if one_of(p, ("bits", "levels"), "the number of steps") == "bits":
        n = 2 ** min(_count(p, "bits"), 60)
    else:
        n = _count(p, "levels", lo=2)
    if n > 2**16:
        raise _bad("At most 16 bits, 65536 levels.")
    shape = _SHAPES[choice(p, "distribution", tuple(_SHAPES), "gaussian")]
    std = 1.0 if p.get("std") is None else need(p, "std", None)
    grid = np.geomspace(0.05, 40, 120)
    i = int(np.argmin([sum(_noise(shape, n, float(c))) for c in grid]))
    ends = (float(grid[max(i - 1, 0)]), float(grid[min(i + 1, len(grid) - 1)]))
    best = minimize_scalar(
        lambda c: sum(_noise(shape, n, c)), bounds=ends, method="bounded", options={"xatol": 1e-9}
    )
    top = float(best.x)  # pyright: ignore[reportAttributeAccessIssue]
    clip = top if p.get("clip") is None else need(p, "clip", None) / std
    inner, outer = _noise(shape, n, clip)
    out = {
        "levels": n,
        "clip": clip * std,
        "step": 2 * clip * std / n,
        "mse": (inner + outer) * std**2,
        "rounding_mse": inner * std**2,
        "clipping_mse": outer * std**2,
        "sqnr_db": _db(1.0, inner + outer),
        "best_clip": top * std,
        "best_sqnr_db": _db(1.0, sum(_noise(shape, n, top))),
    }
    ctx.formula = (
        "2^bits equal steps between -clip and clip, values in the middle of the steps; exact integrals of (x "
        "- q)^2; the best clip "
        "balances rounding and clipping; step^2 / 12 holds only for many steps"
    )
    ctx.formatted = (
        f"{fmt_sig(out['sqnr_db'] or 0, 5)} dB with clip {fmt_sig(clip * std, 5)}; best "
        f"{fmt_sig(out['best_sqnr_db'] or 0, 5)} dB at {fmt_sig(top * std, 5)}."
    )
    return out


# ------------------------------------------------------------------ requantize_multiplier


@op(
    "requantize_multiplier",
    ("input_scale", "weight_scale", "output_scale", "accumulators", "zero_point", "low", "high"),
)
def _requantize(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m = need(p, "input_scale", None) * need(p, "weight_scale", None) / need(p, "output_scale", None)
    if not 2.0**-100 < m < 2.0**30:
        raise _bad("input_scale weight_scale / output_scale must be between 2^-100 and 2^30.")
    frac, power = math.frexp(m)
    whole = round(math.ldexp(frac, 31))
    if whole == 2**31:
        whole, power = 2**30, power + 1
    out: dict[str, Any] = {
        "multiplier": m,
        "mantissa": whole,
        "shift": -power,
        "relative_error": abs(math.ldexp(whole, power - 31) / m - 1),
    }
    ctx.formatted = f"M = {fmt_sig(m, 7)} = {whole} / 2^31 / 2^{-power}."
    if p.get("accumulators") is not None:
        acc = _vector(p, "accumulators")
        if np.any(acc != np.floor(acc)) or np.any(np.abs(acc) >= 2**31):
            raise _bad("params.accumulators: whole numbers of 32 bits.")
        lo = int(qty(p, "low", None, positive=False, default=-128.0) or 0)
        hi = int(qty(p, "high", None, positive=False, default=127.0) or 0)
        if lo >= hi:
            raise _bad("params.low must be below params.high.")
        z, s = int(qty(p, "zero_point", None, positive=False, default=0.0) or 0), 31 - power
        raw = [((int(a) * whole + (1 << (s - 1))) >> s) + z for a in acc]
        out |= {
            "outputs": [min(max(v, lo), hi) for v in raw],
            "saturated": sum(not lo <= v <= hi for v in raw),
        }
    ctx.formula = (
        "M = S1 S2 / S3 = M0 2^-shift, M0 in [0.5, 1) kept as mantissa / 2^31; output = Z + "
        "round(accumulator M), halves up"
    )
    return out


# ------------------------------------------------------------------ dot_product_width


def _range(bits: int, kind: str) -> tuple[int, int]:
    if kind == "unsigned":
        return 0, 2**bits - 1
    return -(2 ** (bits - 1)) + (kind == "symmetric"), 2 ** (bits - 1) - 1


@op("dot_product_width", ("terms", "bits_a", "bits_b", "kind_a", "kind_b", "accumulator_bits"))
def _width(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kinds = ("signed", "symmetric", "unsigned")
    ends = []
    for k in "ab":
        b = _count(p, f"bits_{k}", 8, lo=2)
        if b > 64:
            raise _bad(f"params.bits_{k}: 2 to 64.")
        ends.append(_range(b, choice(p, f"kind_{k}", kinds, "signed")))
    products = [x * y for x in ends[0] for y in ends[1]]
    lo, hi = min(products), max(products)
    n = _count(p, "terms", 1)
    out: dict[str, Any] = {
        "smallest_sum": n * lo,
        "largest_sum": n * hi,
        "bits_needed": 1 + max((n * hi).bit_length(), (-n * lo - 1).bit_length() if lo else 0),
    }
    ctx.formatted = f"{n} products need {out['bits_needed']} bits with sign"
    if p.get("accumulator_bits") is not None:
        bits = _count(p, "accumulator_bits", lo=2)
        room = 2 ** (min(bits, 128) - 1)
        most = min((room - 1) // hi, room // -lo if lo else 10**40)
        out |= {"fits": n <= most, "terms_that_fit": most}
        ctx.formatted += f"; {bits} bits hold {most}"
    ctx.formatted += "."
    ctx.formula = "sum between terms min(a b) and terms max(a b); a register of w bits with sign holds -2^(w-1) to 2^(w-1) - 1"
    return out


# ------------------------------------------------------------------ gptq_row


@op("gptq_row", ("weights", "inputs", "bits", "scale", "damping"))
def _gptq(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    w = _vector(p, "weights", 64)
    d, bits = len(w), _count(p, "bits", 4, lo=2)
    rows = p.get("inputs")
    full = isinstance(rows, list) and all(isinstance(r, list) and len(r) == d for r in rows)
    if not isinstance(rows, list) or not full or not 1 <= len(rows) <= 512:
        raise _bad("params.inputs: a list of 1 to 512 samples, each with one number for every weight.")  # fmt: skip
    x = np.array([_vector({"inputs": r}, "inputs", 64) for r in rows])
    if bits > 16:
        raise _bad("params.bits: 2 to 16.")
    top = 2 ** (bits - 1) - 1
    s = qty(p, "scale", None, need=False)
    if s is None:
        s = float(np.max(np.abs(w))) / top
    if not s:
        raise _bad("params.weights are all 0.")
    h = x.T @ x
    mean = float(np.mean(np.diag(h)))
    damping = _opt(p, "damping", None, 0.01)
    if not mean or (not damping and np.linalg.matrix_rank(h) < d):
        raise _bad("params.inputs do not tell the weights apart: more samples, or damping above 0.")

    def grid(v: np.ndarray) -> np.ndarray:
        return np.clip(_away(v / s), -top - 1, top)

    inv = np.linalg.inv(h + damping * mean * np.eye(d))
    now, q = w.copy(), np.zeros(d)
    for i in range(d):  # eq. 2 and 3: round a weight, move those still free to make up for it
        q[i] = grid(now[i : i + 1])[0]
        now[i:] -= (now[i] - s * q[i]) / inv[i, i] * inv[i:, i]
        inv[i + 1 :, i + 1 :] -= np.outer(inv[i + 1 :, i], inv[i, i + 1 :]) / inv[i, i]
    plain = grid(w)
    loss = [float(np.mean((x @ (w - s * v)) ** 2)) for v in (q, plain)]
    ctx.formula = (
        "for each weight in order: q = round(w / S), then w_F -= (w_i - S q) / [H^-1]_ii [H^-1]_F,i, H = X^T "
        "X + damping mean(diag) I"
    )
    ctx.formatted = f"Mean squared output error {fmt_sig(loss[0], 4)}, {fmt_sig(loss[1], 4)} with plain rounding."
    if loss[0] > loss[1]:
        ctx.warn(
            "Here plain rounding does better: the method goes weight by weight and does not search all choices."
        )
    return {
        "integers": [int(v) for v in q],
        "scale": s,
        "restored": (s * q).tolist(),
        "output_mse": loss[0],
        "plain_integers": [int(v) for v in plain],
        "plain_output_mse": loss[1],
    }


# ------------------------------------------------------------------ smoothquant_scales


@op("smoothquant_scales", ("activation_max", "weight_max", "alpha"))
def _smooth(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    a, w = _vector(p, "activation_max"), _vector(p, "weight_max")
    if len(a) != len(w) or min(np.min(a), np.min(w)) <= 0:
        raise _bad("params.activation_max and params.weight_max: one value > 0 for each channel.")
    alpha = qty(p, "alpha", None, positive=False, default=0.5)
    assert alpha is not None
    if not 0 <= alpha <= 1:
        raise _bad("params.alpha must be between 0 and 1.")
    s = a**alpha / w ** (1 - alpha)
    na, nw = a / s, w * s
    ctx.formula = "s_j = max|X_j|^alpha / max|W_j|^(1 - alpha); activations / s_j, weights x s_j: the product does not change"
    out = {
        "scales": s.tolist(),
        "new_activation_max": na.tolist(),
        "new_weight_max": nw.tolist(),
        "activation_spread": float(np.max(a) / np.min(a)),
        "new_activation_spread": float(np.max(na) / np.min(na)),
        "weight_spread": float(np.max(w) / np.min(w)),
        "new_weight_spread": float(np.max(nw) / np.min(nw)),
    }
    ctx.formatted = (
        f"Largest over smallest channel: activations {fmt_sig(out['activation_spread'], 4)} -> "
        f"{fmt_sig(out['new_activation_spread'], 4)}, weights {fmt_sig(out['weight_spread'], 4)} -> "
        f"{fmt_sig(out['new_weight_spread'], 4)}."
    )
    return out


# ------------------------------------------------------------------ sparse_storage


@op("sparse_storage", ("rows", "columns", "sparsity", "value_bits", "pointer_bits"))
def _sparse(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    r, c = _count(p, "rows"), _count(p, "columns")
    v, ptr = _count(p, "value_bits", 16), _count(p, "pointer_bits", 32)
    zero = qty(p, "sparsity", None, positive=False)
    assert zero is not None
    if not 0 <= zero <= 1:
        raise _bad("params.sparsity, the part of the values that is 0, must be between 0 and 1.")
    n = r * c
    kept = n * (1 - zero)
    col = math.ceil(math.log2(c)) if c > 1 else 1
    row = math.ceil(math.log2(r)) if r > 1 else 1
    dense = n * v
    fixed = {"bitmap": n, "coordinates": 0, "compressed_rows": (r + 1) * ptr}
    each = {"bitmap": v, "coordinates": v + row + col, "compressed_rows": v + col}
    size = {k: (fixed[k] + kept * each[k]) / 8 for k in fixed}
    best = min(size, key=lambda k: size[k])
    out = {
        "nonzeros": kept,
        "dense_bytes": dense / 8,
        "bytes_by_format": size,
        "best_format": best,
        "best_compression": dense / 8 / size[best] if size[best] else None,
        "break_even_sparsity": {k: min(1.0, 1 - (dense - fixed[k]) / (n * each[k])) for k in fixed},
        "operations_left": 1 - zero,
    }
    ctx.units = {"dense_bytes": "B", "bytes_by_format": "B"}
    ctx.formula = (
        "bitmap: a bit for every value; coordinates: row and column of each value kept; compressed rows: its "
        "column, and a pointer a row; "
        "break-even: the sparsity where the size equals the dense one"
    )
    ctx.formatted = f"Dense {fmt_sig(dense / 8e6, 5)} MB, {best.replace('_', ' ')} {fmt_sig(size[best] / 1e6, 5)} MB."
    return out
