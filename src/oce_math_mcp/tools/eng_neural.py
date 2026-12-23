"""eng_calc: basic and generative neural networks, level 39 (D152).

Sources: D. Hendrycks, K. Gimpel (arXiv 1606.08415): GELU; X. Glorot, Y. Bengio (2010) and K. He et al. (arXiv 1502.01852):
variance of the initial weights, gains as in torch.nn.init;
V. Dumoulin, F. Visin (arXiv 1603.07285) and torch.nn.Conv2d: output size
floor((n + 2 p - d (k - 1) - 1) / s) + 1; torch.nn.LSTM and GRU: equations and order of the gates; J. Ho et al., DDPM
(arXiv 2006.11239), eq. 4, 7 and 11; A. Nichol, P. Dhariwal (arXiv 2102.09672): cosine schedule; J. Song et al., DDIM
(arXiv 2010.02502), eq. 12; J. Ho, T. Salimans (arXiv 2207.12598): guidance without a classifier; Y. Lipman et al.
(arXiv 2210.02747): flow matching; D. Kingma, M. Welling (arXiv 1312.6114), appendix B: KL of a Gaussian; librosa: the two mel
scales. Gradients are checked in the tests by finite differences.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy.special import expit
from scipy.stats import norm

from ..envelope import Ctx
from .eng_arch import _matrix, _softmax, _yes
from .eng_base import choice, fmt_sig, need, one_of, op, qty, within
from .eng_llm import _bad, _count, _opt
from .eng_quant import _vector

_FUNCTIONS = (
    "linear", "relu", "leaky_relu", "elu", "gelu", "gelu_tanh", "silu", "sigmoid", "tanh", "softplus", "mish",
)  # fmt: skip


def _act(name: str, x: np.ndarray, slope: float = 0.01) -> tuple[np.ndarray, np.ndarray]:
    """Value and derivative."""
    if name == "linear":
        return x, np.ones_like(x)
    if name == "relu":
        return np.maximum(x, 0), (x > 0).astype(float)
    if name == "leaky_relu":
        return np.where(x > 0, x, slope * x), np.where(x > 0, 1.0, slope)
    if name == "elu":
        low = np.expm1(np.minimum(x, 0))
        return np.where(x > 0, x, low), np.where(x > 0, 1.0, low + 1)
    if name == "gelu":
        return x * norm.cdf(x), norm.cdf(x) + x * norm.pdf(x)
    if name == "gelu_tanh":
        k = math.sqrt(2 / math.pi)
        t = np.tanh(k * (x + 0.044715 * x**3))
        return 0.5 * x * (1 + t), 0.5 * (1 + t) + 0.5 * x * (1 - t * t) * k * (
            1 + 3 * 0.044715 * x**2
        )
    s = expit(x)
    if name == "silu":
        return x * s, s + x * s * (1 - s)
    if name == "sigmoid":
        return s, s * (1 - s)
    if name == "tanh":
        t = np.tanh(x)
        return t, 1 - t * t
    if name == "softplus":
        return np.logaddexp(0, x), s
    t = np.tanh(np.logaddexp(0, x))  # mish
    return x * t, t + x * (1 - t * t) * s


@op("activation_value", ("x", "function", "slope"))
def _activation(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x = (
        _vector(p, "x")
        if isinstance(p.get("x"), list)
        else np.array([need(p, "x", None, positive=False)])
    )
    name = choice(p, "function", _FUNCTIONS)
    y, d = _act(name, x, _opt(p, "slope", None, 0.01))
    ctx.formula = {
        "linear": "x",
        "relu": "max(x, 0)",
        "leaky_relu": "x above 0, slope x below",
        "elu": "x above 0, e^x - 1 below",
        "gelu": "x Phi(x), Phi the normal distribution",
        "gelu_tanh": "x (1 + tanh(sqrt(2 / pi) (x + 0.044715 x^3))) / 2",
        "silu": "x / (1 + e^-x)",
        "sigmoid": "1 / (1 + e^-x)",
        "tanh": "tanh x",
        "softplus": "ln(1 + e^x)",
        "mish": "x tanh(ln(1 + e^x))",
    }[name]
    ctx.formatted = f"{name}({fmt_sig(float(x[0]), 6)}) = {fmt_sig(float(y[0]), 6)}, slope {fmt_sig(float(d[0]), 6)}."
    return {"values": y.tolist(), "derivatives": d.tolist()}


# ------------------------------------------------------------------ network_pass


@op("network_pass", ("input", "layers", "target", "loss", "learning_rate"))
def _network(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x = _vector(p, "input", 64)
    raw = p.get("layers")
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 20
        or not all(isinstance(v, dict) for v in raw)
    ):
        raise _bad(
            "params.layers: a list of layers.",
            '{"layers": [{"weights": [[0.1, 0.2], [0.3, 0.4]], "bias": [0, 0], "activation": "relu"}]}',
        )
    a, steps, signals = x, [], [x.tolist()]
    for i, layer in enumerate(raw, 1):
        extra = sorted(set(layer) - {"weights", "bias", "activation"})
        if extra:
            raise _bad(
                f"Layer {i}: unknown {', '.join(extra)}. Fields: weights (a row for each output), bias, activation."
            )
        w = _matrix(layer, "weights", len(a))
        b = np.zeros(len(w)) if layer.get("bias") is None else _vector(layer, "bias", 64)
        if len(b) != len(w):
            raise _bad(f"Layer {i}: one bias for each row of weights.")
        z = w @ a + b
        out, slope = _act(choice(layer, "activation", _FUNCTIONS, "linear"), z)
        steps.append((w, b, a, slope))
        a = out
        signals.append(a.tolist())
    res: dict[str, Any] = {"output": a.tolist(), "signals": signals}
    ctx.formula = "z = W a + b, a = f(z) layer by layer"
    ctx.formatted = f"Output {', '.join(fmt_sig(float(v), 6) for v in a[:6])}."
    if p.get("target") is None:
        return res
    y = (
        _vector(p, "target", 64)
        if isinstance(p["target"], list)
        else np.array([need(p, "target", None, positive=False)])
    )
    if len(y) != len(a):
        raise _bad(
            "params.target: one value for each output (for cross_entropy the probabilities, as [0, 1, 0])."
        )
    kind = choice(p, "loss", ("squared", "cross_entropy", "binary"), "squared")
    if kind == "squared":
        loss, g = float(np.mean((a - y) ** 2)), 2 * (a - y) / len(a)
    elif np.min(y) < 0 or np.max(y) > 1:
        raise _bad("params.target must be between 0 and 1 for this loss.")
    elif kind == "cross_entropy":
        loss = -float(np.sum(y * (a - np.logaddexp.reduce(a))))
        g = _softmax(a) * np.sum(y) - y
    else:
        loss, g = float(np.mean(np.logaddexp(0, a) - y * a)), (expit(a) - y) / len(a)
    res["loss"] = loss
    grads = []
    for w, _, before, slope in reversed(steps):
        d = g * slope
        grads.append({"weights": np.outer(d, before).tolist(), "bias": d.tolist()})
        g = w.T @ d
    grads.reverse()
    res |= {"gradients": grads, "input_gradient": g.tolist()}
    if p.get("learning_rate") is not None:
        lr = need(p, "learning_rate", None)
        res["new_layers"] = [
            {
                "weights": (w - lr * np.array(d["weights"])).tolist(),
                "bias": (b - lr * np.array(d["bias"])).tolist(),
            }
            for (w, b, _, _), d in zip(steps, grads, strict=True)
        ]
    ctx.formula += (
        "; backwards: d = (gradient of a) f'(z), dW = d a^T, db = d, "
        "gradient of the layer before = W^T d; cross_entropy and binary take the outputs as logits"
    )
    ctx.formatted += f" Loss {fmt_sig(loss, 6)}."
    return res


# ------------------------------------------------------------------ weight_init


@op(
    "weight_init",
    ("inputs", "outputs", "kernel", "groups", "method", "function", "slope", "layers"),
)
def _init(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    area = (
        math.prod(int(v) for v in _vector(p, "kernel", 3))
        if isinstance(p.get("kernel"), list)
        else _count(p, "kernel", 1) ** (2 if p.get("kernel") is not None else 1)
    )
    g = _count(p, "groups", 1)
    a, b = _count(p, "inputs"), _count(p, "outputs")
    if a % g or b % g:
        raise _bad("params.groups must divide params.inputs and params.outputs.")
    fan_in, fan_out = a // g * area, b // g * area
    method = choice(p, "method", ("he", "xavier", "lecun"), "he")
    func = choice(
        p,
        "function",
        ("linear", "relu", "leaky_relu", "tanh", "sigmoid"),
        "relu" if method == "he" else "linear",
    )
    slope = _opt(p, "slope", None, 0.01)
    gain = {
        "linear": 1.0,
        "sigmoid": 1.0,
        "relu": math.sqrt(2),
        "leaky_relu": math.sqrt(2 / (1 + slope**2)),
        "tanh": 5 / 3,
    }[func]
    std = gain / math.sqrt((fan_in + fan_out) / 2 if method == "xavier" else fan_in)
    if method == "lecun":
        std = 1 / math.sqrt(fan_in)
    ctx.formula = (
        "he: gain / sqrt(fan_in); xavier: gain sqrt(2 / (fan_in + fan_out)); lecun: 1 / sqrt(fan_in); "
        "uniform between -sqrt(3) std and sqrt(3) std"
    )
    ctx.formatted = (
        f"Standard deviation {fmt_sig(std, 6)}, uniform +-{fmt_sig(math.sqrt(3) * std, 6)}."
    )
    # a ReLU passes on half of the mean square, a line all of it
    passed = {"relu": 0.5, "leaky_relu": (1 + slope**2) / 2}.get(func, 1.0)
    each = fan_in * std**2 * passed
    out = {
        "fan_in": fan_in,
        "fan_out": fan_out,
        "gain": gain,
        "std": std,
        "uniform_bound": math.sqrt(3) * std,
    }
    if func in ("linear", "relu", "leaky_relu"):
        out |= {"signal_ratio": each, "signal_after_layers": each ** _count(p, "layers", 1)}
    return out


# ------------------------------------------------------------------ convolution_stack and convolve_2d


@op("convolution_stack", ("size", "channels", "layers"))
def _stack(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw_size = p.get("size")
    size = [
        _count({"size": v}, "size")
        for v in (raw_size if isinstance(raw_size, list) else [raw_size])
    ]
    if not 1 <= len(size) <= 3:
        raise _bad("params.size: 1 to 3 sides.")
    ch, raw = _count(p, "channels", 3), p.get("layers")
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 200
        or not all(isinstance(v, dict) for v in raw)
    ):
        raise _bad(
            "params.layers: a list of layers.",
            '{"layers": [{"kernel": 3, "stride": 2, "padding": 1, "channels": 64}, {"kernel": 2, "kind": "pool"}]}',
        )
    field, jump, rows, weights, work = 1, 1, [], 0, 0
    for i, v in enumerate(raw, 1):
        extra = sorted(
            set(v)
            - {
                "kernel",
                "stride",
                "padding",
                "dilation",
                "groups",
                "channels",
                "bias",
                "kind",
                "output_padding",
            }
        )
        if extra:
            raise _bad(
                f"Layer {i}: unknown {', '.join(extra)}. Fields: kernel, stride, padding, dilation, groups, channels, "
                "bias, kind, output_padding."
            )
        kind = choice(v, "kind", ("conv", "pool", "transposed"), "conv")
        k, d = _count(v, "kernel"), _count(v, "dilation", 1)
        s, pad = _count(v, "stride", k if kind == "pool" else 1), _count(v, "padding", 0, lo=0)
        if kind == "transposed":
            new = [
                (n - 1) * s - 2 * pad + d * (k - 1) + _count(v, "output_padding", 0, lo=0) + 1
                for n in size
            ]
        else:
            new = [(n + 2 * pad - d * (k - 1) - 1) // s + 1 for n in size]
        if min(new) < 1:
            raise _bad(f"Layer {i}: the kernel is larger than its input {size}.")
        params = 0
        if kind != "pool":
            g, c = _count(v, "groups", 1), _count(v, "channels")
            if ch % g or c % g:
                raise _bad(f"Layer {i}: groups must divide the channels, {ch} and {c}.")
            core = k ** len(size) * (ch // g) * c
            params = core + (c if choice(v, "bias", ("yes", "no"), "yes") == "yes" else 0)
            work += core * math.prod(size if kind == "transposed" else new)
            ch = c
        if kind == "transposed":
            field, jump = None, None
        elif field is not None and jump is not None:
            field, jump = field + d * (k - 1) * jump, jump * s
        size = new
        weights += params
        rows.append(
            {
                "size": size,
                "channels": ch,
                "parameters": params,
                "receptive_field": field,
                "step": jump,
            }
        )
    ctx.formula = (
        "size = floor((n + 2 padding - dilation (kernel - 1) - 1) / stride) + 1; receptive field + dilation "
        "(kernel - 1) step, step x stride; "
        "parameters kernel^sides channels_in / groups channels_out + bias"
    )
    ctx.formatted = (
        f"Output {' x '.join(map(str, size))} with {ch} channels, {weights:,} parameters."
    )
    return {
        "size": size, "channels": ch, "values": math.prod(size) * ch, "parameters": weights, "multiplications": work,
        "receptive_field": field, "by_layer": rows,
    }  # fmt: skip


@op("convolve_2d", ("image", "kernel", "stride", "padding", "dilation", "pool", "pool_size"))
def _convolve(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x = _matrix(p, "image")
    pad, d = _count(p, "padding", 0, lo=0), _count(p, "dilation", 1)
    pool = one_of(p, ("kernel", "pool"), "the operation") == "pool"
    if pool:
        kind = choice(p, "pool", ("max", "mean"))
        side = _count(p, "pool_size", 2)
        k = np.zeros((side, side))
    else:
        kind, k = "", _matrix(p, "kernel")
    if pad > 64 or d > 64:
        raise _bad("params.padding and params.dilation: at most 64.")
    s = _count(p, "stride", len(k) if pool else 1)
    big = np.pad(x, pad, constant_values=-np.inf if kind == "max" else 0.0)
    tall, wide = d * (k.shape[0] - 1) + 1, d * (k.shape[1] - 1) + 1
    if tall > big.shape[0] or wide > big.shape[1]:
        raise _bad("The kernel is larger than the image with its padding.")
    out = []
    for i in range(0, big.shape[0] - tall + 1, s):
        row = []
        for j in range(0, big.shape[1] - wide + 1, s):
            cut = big[i : i + tall : d, j : j + wide : d]
            row.append(
                float(np.max(cut) if kind == "max" else np.mean(cut) if pool else np.sum(cut * k))
            )
        out.append(row)
    if not np.all(np.isfinite(out)):
        raise _bad("A window has only padding: less padding is needed.")
    ctx.formula = (
        "each output = sum of kernel x window (the kernel is not flipped, as in the libraries for neural "
        "networks), or the largest or mean of the window"
    )
    ctx.formatted = f"Output {len(out)} x {len(out[0])}."
    return {"output": out, "rows": len(out), "columns": len(out[0])}


# ------------------------------------------------------------------ recurrent_cell


@op(
    "recurrent_cell",
    (
        "kind",
        "inputs",
        "hidden",
        "cell",
        "input_weights",
        "hidden_weights",
        "bias",
        "input_size",
        "hidden_size",
        "layers",
        "both_ways",
    ),
)
def _recurrent(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", ("lstm", "gru", "rnn"), "lstm")
    gates = {"lstm": 4, "gru": 3, "rnn": 1}[kind]
    ctx.formula = {
        "lstm": "i, f, o = sigmoid, g = tanh of W x + U h + b (rows in the order i, f, g, o); c = f c + i g, h = o tanh c",
        "gru": "r, z = sigmoid(W x + U h + b), n = tanh(W x + b + r (U h)) (rows r, z, n); h = (1 - z) n + z h",
        "rnn": "h = tanh(W x + U h + b)",
    }[kind]
    if p.get("inputs") is None:
        a, h, n = _count(p, "input_size"), _count(p, "hidden_size"), _count(p, "layers", 1)
        ways = 2 if _yes(p, "both_ways") else 1
        first = gates * (h * (a + h) + 2 * h) * ways
        rest = gates * (h * (ways * h + h) + 2 * h) * ways
        total = first + (n - 1) * rest
        ctx.formula += "; parameters gates (hidden (inputs + hidden) + 2 hidden) a layer, two biases as in PyTorch"
        ctx.formatted = f"{total:,} parameters."
        return {
            "parameters": total,
            "first_layer": first,
            "other_layers": rest,
            "output_size": ways * h,
        }
    x = _matrix(p, "inputs", None, 200)
    w = _matrix(p, "input_weights", x.shape[1], 256)
    if len(w) % gates:
        raise _bad(
            f"params.input_weights: {gates} blocks of rows for {kind}, one row for each hidden value."
        )
    n = len(w) // gates
    u = _matrix(p, "hidden_weights", n, 256)
    b = np.zeros(len(w)) if p.get("bias") is None else _vector(p, "bias", 256)
    if len(u) != len(w) or len(b) != len(w):
        raise _bad(
            "params.hidden_weights and params.bias need as many rows as params.input_weights."
        )
    h, c = (np.zeros(n) if p.get(k) is None else _vector(p, k, 256) for k in ("hidden", "cell"))
    if len(h) != n or len(c) != n:
        raise _bad(f"params.hidden and params.cell: {n} values.")
    path = []
    for v in x:
        from_x, from_h = np.split(w @ v + b, gates), np.split(u @ h, gates)
        if kind == "lstm":
            i, f, g, o = (a + e for a, e in zip(from_x, from_h, strict=True))
            c = expit(f) * c + expit(i) * np.tanh(g)
            h = expit(o) * np.tanh(c)
        elif kind == "gru":
            r, z = (expit(from_x[k] + from_h[k]) for k in (0, 1))
            h = (1 - z) * np.tanh(from_x[2] + r * from_h[2]) + z * h
        else:
            h = np.tanh(from_x[0] + from_h[0])
        path.append(h.tolist())
    ctx.formatted = f"{len(path)} steps; first hidden value {fmt_sig(float(h[0]), 6)}."
    return {"outputs": path, "hidden": h.tolist()} | (
        {"cell": c.tolist()} if kind == "lstm" else {}
    )


# ------------------------------------------------------------------ classification_scores and roc_curve


@op("classification_scores", ("table", "truth", "predicted", "beta"))
def _classes(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if one_of(p, ("table", "truth"), "the results") == "table":
        t = _matrix(p, "table")
        labels = [str(i + 1) for i in range(len(t))]
    else:
        a, b = p["truth"], p.get("predicted")
        if not isinstance(a, list) or not isinstance(b, list) or len(a) != len(b) or not a:
            raise _bad("params.truth and params.predicted: the classes of the same examples.")
        labels = list(dict.fromkeys(str(v) for v in [*a, *b]))
        t = np.zeros((len(labels), len(labels)))
        for u, v in zip(a, b, strict=True):
            t[labels.index(str(u)), labels.index(str(v))] += 1
    n, total = len(t), float(np.sum(t))
    if t.shape != (n, n) or np.min(t) < 0 or not total:
        raise _bad("params.table: square, rows the true class, columns the predicted one.")
    k2 = (1.0 if p.get("beta") is None else need(p, "beta", None)) ** 2
    true, said, hit = t.sum(axis=1), t.sum(axis=0), np.diag(t)

    def ratio(a: np.ndarray, b: np.ndarray) -> np.ndarray:
        return np.divide(a, b, out=np.zeros(n), where=b > 0)

    prec, rec = ratio(hit, said), ratio(hit, true)
    f = ratio((1 + k2) * prec * rec, k2 * prec + rec)
    spread = math.sqrt(
        max(total**2 - float(said @ said), 0) * max(total**2 - float(true @ true), 0)
    )
    if np.any(said == 0):
        ctx.warn("A class is never predicted: its precision is counted as 0.")
    ctx.formula = (
        "precision = right / predicted, recall = right / true, F = (1 + b^2) P R / (b^2 P + R); macro: plain "
        "mean of the classes; MCC: correlation of the two"
    )
    ctx.formatted = f"Accuracy {fmt_sig(100 * float(hit.sum()) / total, 5)} %, macro F {fmt_sig(float(f.mean()), 5)}."
    return {
        "accuracy": float(hit.sum()) / total,
        "balanced_accuracy": float(rec[true > 0].mean()),
        "macro_precision": float(prec.mean()),
        "macro_recall": float(rec.mean()),
        "macro_f": float(f.mean()),
        "weighted_f": float(f @ true) / total,
        "matthews": (float(hit.sum()) * total - float(true @ said)) / spread if spread else None,
        "by_class": {
            c: {
                "precision": float(prec[i]),
                "recall": float(rec[i]),
                "f": float(f[i]),
                "examples": float(true[i]),
            }
            for i, c in enumerate(labels)
        },
    }


@op("roc_curve", ("scores", "labels", "threshold"))
def _roc(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    s, y = _vector(p, "scores", 100_000), _vector(p, "labels", 100_000)
    if len(s) != len(y) or np.any((y != 0) & (y != 1)):
        raise _bad("params.labels: 1 or 0 for each score.")
    pos, neg = float(y.sum()), float(len(y) - y.sum())
    if not pos or not neg:
        raise _bad("Both classes are needed among params.labels.")
    cuts = np.unique(s)[::-1]
    order = np.argsort(-s, kind="stable")
    last = (
        np.searchsorted(-s[order], -cuts, side="right") - 1
    )  # examples with the same score enter together
    tp = np.cumsum(y[order])[last]
    fp = last + 1 - tp
    tpr, fpr = np.concatenate([[0], tp / pos]), np.concatenate([[0], fp / neg])
    prec = tp / (tp + fp)
    best = int(np.argmax(tp / pos - fp / neg))
    out: dict[str, Any] = {
        "auc": float(np.sum(np.diff(fpr) * (tpr[1:] + tpr[:-1]) / 2)),
        "average_precision": float(np.sum(np.diff(tpr) * prec)),
        "best_threshold": float(cuts[best]),
        "best_true_positive_rate": float(tp[best] / pos),
        "best_false_positive_rate": float(fp[best] / neg),
        "positive_share": pos / len(y),
    }
    if len(cuts) <= 200:
        out["points"] = [
            [float(c), float(b), float(a)] for c, b, a in zip(cuts, fpr[1:], tpr[1:], strict=True)
        ]
    if p.get("threshold") is not None:
        yes = s >= need(p, "threshold", None, positive=False)
        a, b = float(y[yes].sum()), float(yes.sum())
        out["at_threshold"] = {
            "true_positives": a,
            "false_positives": b - a,
            "false_negatives": pos - a,
            "true_negatives": neg - b + a,
        }
    ctx.formula = (
        "AUC: area under true positive rate against false positive rate, the chance that a positive scores "
        "above a negative; best threshold: largest difference of the two"
    )
    ctx.formatted = (
        f"AUC {fmt_sig(out['auc'], 5)}, average precision {fmt_sig(out['average_precision'], 5)}."
    )
    return out


# ------------------------------------------------------------------ diffusion_schedule and diffusion_step


@op("diffusion_schedule", ("kind", "steps", "beta_start", "beta_end", "at", "shift"))
def _schedule(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind, n = (
        choice(p, "kind", ("linear", "scaled_linear", "cosine", "flow"), "linear"),
        _count(p, "steps", 1000),
    )
    if n > 100_000 or n < 2:
        raise _bad("params.steps: 2 to 100000.")
    at = (
        _vector(p, "at")
        if p.get("at") is not None
        else np.unique(np.linspace(1, n, min(n, 11)).round())
    )
    if np.min(at) < 1 or np.max(at) > n or np.any(at != np.floor(at)):
        raise _bad("params.at: steps from 1 to params.steps.")
    i = at.astype(int) - 1
    if kind == "flow":
        shift = 1.0 if p.get("shift") is None else need(p, "shift", None)
        u = np.arange(1, n + 1) / n
        noise = shift * u / (1 + (shift - 1) * u)
        signal, beta = 1 - noise, None
        ctx.formula = (
            "x_t = (1 - s) x_0 + s noise, s = shift u / (1 + (shift - 1) u), u = t / steps"
        )
    else:
        if p.get("shift") is not None:
            raise _bad('params.shift goes with kind "flow".')
        lo, hi = within(p, "beta_start", 0, 0.999, 1e-4), within(p, "beta_end", 0, 0.999, 0.02)
        if kind == "cosine":
            f = np.cos((np.arange(n + 1) / n + 0.008) / 1.008 * math.pi / 2) ** 2
            beta = np.minimum(1 - f[1:] / f[:-1], 0.999)
            ctx.formula = "abar_t = f(t) / f(0), f = cos^2((t / T + 0.008) / 1.008 pi / 2), beta at most 0.999"
        else:
            beta = (
                np.linspace(lo, hi, n)
                if kind == "linear"
                else np.linspace(math.sqrt(lo), math.sqrt(hi), n) ** 2
            )
            ctx.formula = "beta in equal steps (scaled_linear: equal steps of its square root), abar_t = product of (1 - beta)"
        bar = np.exp(np.cumsum(np.log1p(-beta)))
        signal, noise = np.sqrt(bar), np.sqrt(1 - bar)
        ctx.formula += "; x_t = sqrt(abar) x_0 + sqrt(1 - abar) noise"
    out: dict[str, Any] = {
        "at": [int(v) for v in at],
        "signal": signal[i].tolist(),
        "noise": noise[i].tolist(),
    }
    if beta is not None:
        out |= {"beta": beta[i].tolist(), "alpha_bar": (signal[i] ** 2).tolist()}
    snr = [
        10 * math.log10(a * a / (b * b)) if a > 0 and b > 0 else None
        for a, b in zip(signal[i].tolist(), noise[i].tolist(), strict=True)
    ]
    half = int(np.argmax(noise >= signal)) + 1
    out |= {"snr_db": snr, "equal_step": half, "last_signal": float(signal[-1])}
    ctx.formatted = (
        f"Signal and noise are equal at step {half} of {n}; at the end {fmt_sig(100 * float(signal[-1]), 4)} "
        "% of the signal is left."
    )
    return out


@op(
    "diffusion_step",
    (
        "sample",
        "prediction",
        "unconditional",
        "guidance",
        "predicts",
        "method",
        "alpha_bar",
        "alpha_bar_next",
        "sigma",
        "sigma_next",
        "eta",
        "noise",
    ),
)
def _denoise(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x, e = _vector(p, "sample"), _vector(p, "prediction")
    if len(e) != len(x):
        raise _bad("params.prediction: as many values as params.sample.")
    if p.get("unconditional") is not None:
        u, g = _vector(p, "unconditional"), need(p, "guidance", None, positive=False)
        if len(u) != len(x):
            raise _bad("params.unconditional: as many values as params.sample.")
        e = u + g * (e - u)
    elif p.get("guidance") is not None:
        raise _bad("params.guidance needs params.unconditional, the prediction without the text.")
    out: dict[str, Any] = {"guided_prediction": e.tolist()}
    if choice(p, "method", ("diffusion", "flow"), "diffusion") == "flow":
        s, t = need(p, "sigma", None), _opt(p, "sigma_next", None, 0.0)
        if not t < s <= 1:
            raise _bad("params.sigma goes from 1 (noise) down to 0: sigma_next below sigma.")
        ctx.formula = "x = x + (s_next - s) v, v = noise - x_0; x_0 = x - s v; guidance: v = v_u + g (v_c - v_u)"
        out |= {"clean": (x - s * e).tolist(), "next": (x + (t - s) * e).tolist()}
        ctx.formatted = f"From {fmt_sig(s, 4)} to {fmt_sig(t, 4)} of noise."
        return out
    a = within(p, "alpha_bar", 0, 1)
    b = 1.0 if p.get("alpha_bar_next") is None else within(p, "alpha_bar_next", 0, 1)
    if not a < b:
        raise _bad("params.alpha_bar_next, of the step before, must be above params.alpha_bar.")
    kind = choice(p, "predicts", ("noise", "clean", "velocity"), "noise")
    ra, na = math.sqrt(a), math.sqrt(1 - a)
    if kind == "noise":
        clean, eps = (x - na * e) / ra, e
    elif kind == "clean":
        clean, eps = e, (x - ra * e) / na
    else:
        clean, eps = ra * x - na * e, na * x + ra * e
    eta = _opt(p, "eta", None, 0.0)
    sigma = eta * math.sqrt((1 - b) / (1 - a) * (1 - a / b))
    if sigma**2 > 1 - b + 1e-15:
        raise _bad("params.eta is too large for these steps.")
    new = math.sqrt(b) * clean + math.sqrt(max(1 - b - sigma**2, 0)) * eps
    if p.get("noise") is not None:
        z = _vector(p, "noise")
        if len(z) != len(x):
            raise _bad("params.noise: as many values as params.sample.")
        new = new + sigma * z
    elif sigma:
        ctx.warn(
            "With eta above 0 the step adds noise: next is its mean, give params.noise to add it."
        )
    ctx.formula = (
        "x_0 = (x - sqrt(1 - a) eps) / sqrt(a); next = sqrt(b) x_0 + sqrt(1 - b - s^2) eps + s noise, s = "
        "eta sqrt((1 - b) / (1 - a) (1 - a / b)); "
        "eta 0 DDIM, eta 1 DDPM; guidance: eps_u + g (eps_c - eps_u)"
    )
    ctx.formatted = f"First value {fmt_sig(float(x[0]), 6)} -> {fmt_sig(float(new[0]), 6)}."
    return out | {
        "clean": clean.tolist(),
        "noise": eps.tolist(),
        "next": new.tolist(),
        "added_noise": sigma,
    }


# ------------------------------------------------------------------ vae_loss


@op("vae_loss", ("mean", "log_variance", "input", "output", "reconstruction", "beta", "noise"))
def _vae(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, v = _vector(p, "mean"), _vector(p, "log_variance")
    if len(m) != len(v):
        raise _bad("params.mean and params.log_variance: one value for each hidden dimension.")
    each = (m * m + np.exp(v) - 1 - v) / 2
    kl, beta = float(each.sum()), _opt(p, "beta", None, 1.0)
    out: dict[str, Any] = {
        "kl": kl,
        "kl_by_dimension": each.tolist(),
        "unused_dimensions": int(np.sum(each < 0.01)),
    }
    ctx.formula = (
        "KL = sum (mean^2 + variance - 1 - ln variance) / 2; loss = reconstruction + beta KL; sample = mean "
        "+ sqrt(variance) noise"
    )
    ctx.formatted = f"KL {fmt_sig(kl, 6)} nats"
    if p.get("input") is not None:
        x, y = _vector(p, "input"), _vector(p, "output")
        if len(x) != len(y):
            raise _bad("params.output: as many values as params.input.")
        if choice(p, "reconstruction", ("squared", "binary"), "squared") == "squared":
            rec = float(np.sum((x - y) ** 2)) / 2
        else:
            if np.min(y) <= 0 or np.max(y) >= 1 or np.min(x) < 0 or np.max(x) > 1:
                raise _bad(
                    "For binary, params.input is between 0 and 1 and params.output between 0 and 1, never 0 or 1."
                )
            rec = -float(np.sum(x * np.log(y) + (1 - x) * np.log1p(-y)))
        out |= {"reconstruction": rec, "loss": rec + beta * kl}
        ctx.formatted += f", loss {fmt_sig(rec + beta * kl, 6)}"
    if p.get("noise") is not None:
        z = _vector(p, "noise")
        if len(z) != len(m):
            raise _bad("params.noise: one value for each hidden dimension.")
        out["sample"] = (m + np.exp(v / 2) * z).tolist()
    ctx.formatted += "."
    return out


# ------------------------------------------------------------------ audio_frames


def _mel(f: np.ndarray, slaney: bool) -> np.ndarray:
    if not slaney:
        return 2595 * np.log10(1 + f / 700)
    return np.where(
        f < 1000, 3 * f / 200, 15 + 27 * np.log(np.maximum(f, 1000) / 1000) / math.log(6.4)
    )


def _hertz(m: np.ndarray, slaney: bool) -> np.ndarray:
    if not slaney:
        return 700 * (10 ** (m / 2595) - 1)
    return np.where(
        m < 15, 200 * m / 3, 1000 * np.exp((np.maximum(m, 15) - 15) * math.log(6.4) / 27)
    )


@op(
    "audio_frames",
    (
        "duration",
        "sample_rate",
        "window",
        "hop",
        "fft_size",
        "centered",
        "mel_bands",
        "low",
        "high",
        "mel_scale",
        "reduction",
        "bits",
    ),
)
def _audio(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    t, rate = need(p, "duration", "time"), need(p, "sample_rate", "frequency")
    if rate < 1000:
        raise _bad(f'params.sample_rate: write its unit, [{rate:g}, "kHz"].')
    n = round(t * rate)
    win, hop = (
        round(need(p, k, "time") * rate) if isinstance(p.get(k), list | str) else _count(p, k)
        for k in ("window", "hop")
    )
    for k, size in (("window", win), ("hop", hop)):
        if (
            not isinstance(p.get(k), list | str) and size < 64
        ):  # D153: 25 is more likely 25 ms than 25 samples
            raise _bad(
                f'params.{k} = {size}: samples are written from 64 up; for a time write [{size}, "ms"].'
            )
    fft = _count(p, "fft_size", win)
    if min(win, hop) < 1 or fft < win:
        raise _bad(
            'params.window and params.hop: samples, or a time as [25, "ms"]; params.fft_size at least the window.'
        )
    if _yes(p, "centered"):
        frames = 1 + n // hop
    else:
        if n < fft:
            raise _bad("The sound is shorter than one window.")
        frames = 1 + (n - fft) // hop
    out: dict[str, Any] = {
        "samples": n,
        "window_samples": win,
        "hop_samples": hop,
        "frames": frames,
        "frames_per_second": rate / hop,
        "bins": fft // 2 + 1,
        "bin_width": rate / fft,
        "tokens": math.ceil(frames / _count(p, "reduction", 1)),
        "bytes": n * _count(p, "bits", 16) / 8,
    }
    ctx.units = {"bin_width": "Hz", "bytes": "B"}
    if p.get("mel_bands") is not None:
        bands = _count(p, "mel_bands")
        lo = qty(p, "low", "frequency", need=False, positive=False, default=0.0) or 0.0
        hi = rate / 2 if p.get("high") is None else need(p, "high", "frequency")
        if not 0 <= lo < hi <= rate / 2 or bands > 1000:
            raise _bad(
                "params.low below params.high, at most half of the sample rate; at most 1000 bands."
            )
        slaney = choice(p, "mel_scale", ("htk", "slaney"), "htk") == "slaney"
        ends = _mel(np.array([lo, hi]), slaney)
        edges = _hertz(np.linspace(ends[0], ends[1], bands + 2), slaney)
        out |= {"mel_centres": edges[1:-1].tolist(), "mel_values": frames * bands}
        if np.min(np.diff(edges)) < rate / fft:
            ctx.warn(
                "The lowest mel bands are narrower than a bin of the spectrum: some can be empty."
            )
        ctx.units["mel_centres"] = "Hz"
    ctx.formula = (
        "frames = 1 + floor((samples - fft) / hop), centered 1 + floor(samples / hop); mel = 2595 log10(1 + "
        "f / 700), or the scale of Slaney"
    )
    ctx.formatted = f"{frames} frames, {out['tokens']} tokens for {fmt_sig(t, 5)} s."
    return out
