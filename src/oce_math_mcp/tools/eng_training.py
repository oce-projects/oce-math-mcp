"""eng_calc: training of neural networks, level 37 (D150).

Sources: the algorithms in the documentation of torch.optim (SGD, Adam, AdamW); X. Chen et al. (arXiv 2302.06675): Lion;
J. Hoffmann et al. (arXiv 2203.15556): L = E + A / N^a + B / D^b (eq. 10, with its constants) and C = 6 N D;
V. Korthikanti et al. (arXiv 2205.05198), eq. 1: activations of a layer s b h (34 + 5 a s / h) bytes with 16 bits;
S. Rajbhandari et al., ZeRO (arXiv 1910.02054): 16 bytes a parameter for Adam with mixed precision; E. Hu et al., LoRA
(arXiv 2106.09685): W + (alpha / r) B A; G. Hinton et al. (arXiv 1503.02531): soft targets, weight T^2; R. Rafailov et al., DPO
(arXiv 2305.18290); J. Schulman et al., GAE (arXiv 1506.02438) and PPO (arXiv 1707.06347);
Z. Shao et al., GRPO (arXiv 2402.03300);
G. Ilharco et al., task arithmetic (arXiv 2212.04089). Derived here for failures at random times (exponential) and checked by
simulation: the best time between two checkpoints, M (1 + W(-exp(-1 - C / M))), close to sqrt(2 C M).
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy.special import lambertw

from ..envelope import Ctx
from .eng_arch import _matrix, _softmax, _yes
from .eng_base import choice, fmt_sig, need, one_of, op, qty, within
from .eng_llm import _bad, _count, _opt, _seconds
from .eng_parallel import _share
from .eng_quant import _vector


def _logsig(x: np.ndarray) -> np.ndarray:
    return -np.logaddexp(0.0, -x)


# ------------------------------------------------------------------ optimizer_step

_ADAM = ("adam", "adamw")


@op(
    "optimizer_step",
    ("parameters", "gradients", "optimizer", "learning_rate", "momentum", "nesterov", "beta1", "beta2", "epsilon",
     "weight_decay", "max_norm"),
)  # fmt: skip
def _optimizer(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    w = _vector(p, "parameters", 256)
    rows = p.get("gradients")
    grads = (
        _matrix(p, "gradients", len(w), 1000)
        if isinstance(rows, list) and rows and isinstance(rows[0], list)
        else _vector(p, "gradients", 256)[None, :]
    )
    if grads.shape[1] != len(w):
        raise _bad("params.gradients: one number for each parameter, or a list of steps.")
    kind = choice(p, "optimizer", ("sgd", "adam", "adamw", "lion"), "adamw")
    lr = need(p, "learning_rate", None)
    b1 = _share(p, "beta1", 0.9)
    b2 = _share(p, "beta2", 0.99 if kind == "lion" else 0.999)
    if b1 == 1 or b2 == 1:
        raise _bad("params.beta1 and params.beta2 must be below 1.")
    eps = _opt(p, "epsilon", None, 1e-8)
    decay = _opt(p, "weight_decay", None, 0.01 if kind == "adamw" else 0.0)
    mu, nesterov = _opt(p, "momentum", None, 0.0), _yes(p, "nesterov")
    if kind != "sgd" and (mu or nesterov):
        raise _bad(
            'params.momentum and params.nesterov go with optimizer "sgd"; the others use beta1.'
        )
    top = need(p, "max_norm", None) if p.get("max_norm") is not None else math.inf
    m, v, path, norms = np.zeros(len(w)), np.zeros(len(w)), [], []
    for t, raw in enumerate(grads, 1):
        size = float(np.linalg.norm(raw))
        norms.append(size)
        g = raw * min(1.0, top / size) if size else raw
        if kind in ("sgd", "adam"):
            g = g + decay * w
        if kind == "sgd":
            m = g if t == 1 else mu * m + g
            step = lr * ((g + mu * m) if nesterov else m if mu else g)
        elif kind in _ADAM:
            m, v = b1 * m + (1 - b1) * g, b2 * v + (1 - b2) * g * g
            step = lr * (m / (1 - b1**t)) / (np.sqrt(v / (1 - b2**t)) + eps)
            step = step + (lr * decay * w if kind == "adamw" else 0)
        else:
            step = lr * (np.sign(b1 * m + (1 - b1) * g) + decay * w)
            m = b2 * m + (1 - b2) * g
        w = w - step
        path.append(w.tolist())
    if not np.all(np.isfinite(w)):
        raise _bad("The parameters grow without end: a smaller learning_rate is needed.")
    ctx.formula = {
        "sgd": "g + decay w; b = momentum b + g; w = w - lr b (nesterov: g + momentum b)",
        "adam": (
            "m = b1 m + (1 - b1) g, v = b2 v + (1 - b2) g^2; w = w - lr (m / (1 - b1^t)) / (sqrt(v / (1 - b2^t)) "
            "+ eps); decay added to g"
        ),
        "adamw": "as Adam, with the decay apart: w = w - lr decay w - lr (m / (1 - b1^t)) / (sqrt(v / (1 - b2^t)) + eps)",
        "lion": "w = w - lr (sign(b1 m + (1 - b1) g) + decay w), then m = b2 m + (1 - b2) g",
    }[kind]
    ctx.formatted = f"{len(path)} steps of {kind}; first parameter {fmt_sig(float(w[0]), 7)}."
    out: dict[str, Any] = {
        "parameters": w.tolist(),
        "path": path[-50:],
        "gradient_norms": norms[-50:],
    }
    if top < math.inf:
        out["steps_clipped"] = sum(x > top for x in norms)
    return out


# ------------------------------------------------------------------ learning_rate_schedule


@op(
    "learning_rate_schedule",
    ("kind", "peak", "minimum", "warmup", "total", "every", "factor", "power", "steps"),
)
def _schedule(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(
        p,
        "kind",
        ("cosine", "linear", "constant", "step", "exponential", "inverse_sqrt", "polynomial"),
        "cosine",
    )
    peak, low = need(p, "peak", None), _opt(p, "minimum", None, 0.0)
    if low > peak:
        raise _bad("params.minimum must be at most params.peak.")
    warm, total = _count(p, "warmup", 0, lo=0), _count(p, "total")
    if warm >= total or total > 10_000_000:
        raise _bad("params.warmup must be below params.total, and params.total at most 10000000.")
    every = _count(p, "every") if kind in ("step", "exponential") else 1
    factor = need(p, "factor", None) if kind in ("step", "exponential") else 1.0
    power = _opt(p, "power", None, 1.0)
    if kind == "inverse_sqrt" and not warm:
        raise _bad("params.warmup is needed for inverse_sqrt: lr = peak sqrt(warmup / step).")

    def rate(s: np.ndarray) -> np.ndarray:
        x = np.clip((s - warm) / (total - warm), 0, 1)
        after = np.maximum(s - warm, 0)
        if kind == "cosine":
            y = low + (peak - low) * (1 + np.cos(np.pi * x)) / 2
        elif kind == "linear":
            y = low + (peak - low) * (1 - x)
        elif kind == "polynomial":
            y = low + (peak - low) * (1 - x) ** power
        elif kind == "step":
            y = np.maximum(peak * factor ** (after // every), low)
        elif kind == "exponential":
            y = np.maximum(peak * factor ** (after / every), low)
        elif kind == "inverse_sqrt":
            y = np.maximum(peak * np.sqrt(warm / np.maximum(s, 1)), low)
        else:
            y = np.full(len(s), peak)
        return np.where(s < warm, peak * s / max(warm, 1), y)

    ask = (
        _vector(p, "steps", 1000)
        if p.get("steps") is not None
        else np.unique(np.linspace(0, total, 11).round())
    )
    if np.min(ask) < 0:
        raise _bad("params.steps must be >= 0.")
    whole = rate(np.arange(1, total + 1, dtype=float))
    ctx.formula = {
        "cosine": "min + (peak - min) (1 + cos(pi x)) / 2",
        "linear": "min + (peak - min) (1 - x)",
        "polynomial": "min + (peak - min) (1 - x)^power",
        "step": "peak factor^floor((step - warmup) / every)",
        "exponential": "peak factor^((step - warmup) / every)",
        "inverse_sqrt": "peak sqrt(warmup / step)",
        "constant": "peak",
    }[kind] + ", x = (step - warmup) / (total - warmup); before, peak step / warmup"
    ctx.formatted = f"Mean learning rate {fmt_sig(float(np.mean(whole)), 5)}, last {fmt_sig(float(whole[-1]), 5)}."
    return {
        "steps": [int(s) if float(s).is_integer() else float(s) for s in ask],
        "learning_rates": rate(ask).tolist(),
        "mean": float(np.mean(whole)),
        "last": float(whole[-1]),
    }


# ------------------------------------------------------------------ training_run


@op(
    "training_run",
    ("examples", "tokens_per_example", "batch", "accumulation", "cards", "epochs", "parameters", "operations_per_token",
     "compute", "efficiency", "card_power", "card_price_per_hour", "energy_price",
     "reference_batch", "reference_rate", "scaling"),
)  # fmt: skip
def _run(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n, cards = _count(p, "examples"), _count(p, "cards", 1)
    big = _count(p, "batch") * _count(p, "accumulation", 1) * cards
    epochs = 1.0 if p.get("epochs") is None else need(p, "epochs", None)
    steps = math.ceil(n * epochs / big * (1 - 1e-12))
    out: dict[str, Any] = {"effective_batch": big, "steps_per_epoch": n / big, "steps": steps}
    ctx.formatted = f"{steps} steps with a batch of {big}"
    if p.get("reference_rate") is not None:
        ratio = big / _count(p, "reference_batch")
        root = choice(p, "scaling", ("linear", "sqrt"), "linear") == "sqrt"
        out["learning_rate"] = need(p, "reference_rate", None) * (
            math.sqrt(ratio) if root else ratio
        )
    if p.get("tokens_per_example") is not None:
        tokens = n * epochs * _count(p, "tokens_per_example")
        out["tokens"] = tokens
        if p.get("parameters") is not None or p.get("operations_per_token") is not None:
            each = one_of(p, ("parameters", "operations_per_token"), "the operations")
            ops = tokens * need(p, each, None) * (6 if each == "parameters" else 1)
            out["operations"] = ops
            if p.get("compute") is not None:
                speed = (
                    need(p, "compute", "compute_rate") * within(p, "efficiency", 0, 1, 1.0) * cards
                )
                t = ops / speed
                out |= {"time": t, "card_hours": t * cards / 3600, "tokens_per_second": tokens / t}
                ctx.units = {"time": "s"}
                ctx.formatted += f", {fmt_sig(t / 3600, 5)} hours"
                cost = 0.0
                if p.get("card_power") is not None:
                    out["energy_kwh"] = need(p, "card_power", "power") * cards * t / 3.6e6
                    cost += out["energy_kwh"] * _opt(p, "energy_price", None, 0.0)
                if p.get("card_price_per_hour") is not None:
                    cost += out["card_hours"] * need(p, "card_price_per_hour", None)
                if cost:
                    out["cost"] = cost
    ctx.formatted += "."
    ctx.formula = (
        "batch = batch accumulation cards; steps = examples epochs / batch; operations = 6 parameters tokens "
        "(2 forward, 4 backward); "
        "time = operations / (compute efficiency cards)"
    )
    return out


# ------------------------------------------------------------------ training_memory


@op(
    "training_memory",
    ("parameters", "trainable", "weight_bits", "gradient_bits", "master_bits", "state_bits", "states", "layers", "hidden",
     "heads", "sequence", "batch", "activation_bits", "checkpointing", "cards", "zero_stage", "available"),
)  # fmt: skip
def _memory(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n = need(p, "parameters", None)
    train = n if p.get("trainable") is None else need(p, "trainable", None)
    if train > n * (1 + 1e-9):
        raise _bad("params.trainable must be at most params.parameters.")

    def size(key: str, default: float) -> float:
        return _opt(p, key, None, default) / 8

    cards, stage = _count(p, "cards", 1), _count(p, "zero_stage", 0, lo=0)
    if stage > 3:
        raise _bad(
            "params.zero_stage: 0 (all on every card), 1 (optimizer split), 2 (gradients too), 3 (weights too)."
        )
    weights = n * size("weight_bits", 16)
    grads = train * size("gradient_bits", 16)
    states = train * (
        _count(p, "states", 2, lo=0) * size("state_bits", 32) + size("master_bits", 32)
    )
    out: dict[str, Any] = {
        "weights": weights / (cards if stage > 2 else 1),
        "gradients": grads / (cards if stage > 1 else 1),
        "optimizer": states / (cards if stage > 0 else 1),
        "activations": 0.0,
    }
    if p.get("layers") is not None:
        layers, h, s, b = (_count(p, k) for k in ("layers", "hidden", "sequence", "batch"))
        half = size("activation_bits", 16) / 2
        one = s * b * h * (34 + 5 * _count(p, "heads") * s / h) * half
        how = choice(p, "checkpointing", ("none", "selective", "full"), "none")
        out["activations"] = {
            "none": layers * one,
            "selective": 34.0 * s * b * h * layers * half,
            "full": 2.0 * s * b * h * layers * half + one,
        }[how]
    total = math.fsum(out.values())
    ctx.units = dict.fromkeys((*out, "total"), "B")
    out |= {
        "total": total,
        "total_gib": total / 2**30,
        "bytes_per_parameter": (total - out["activations"]) / n,
    }
    ctx.formatted = f"{fmt_sig(total / 2**30, 5)} GiB a card"
    if p.get("available") is not None:
        out["fits"] = total <= need(p, "available", "data")
        ctx.formatted += "; it fits" if out["fits"] else "; it does not fit"
    ctx.formatted += "."
    ctx.formula = (
        "weights + gradients + optimizer (states and a 32-bit copy of the trained weights) + activations: "
        "layers sequence batch hidden "
        "(34 + 5 heads sequence / hidden) bytes with 16 bits; selective: without the attention term; full: 2 "
        "a layer, and one layer again"
    )
    return out


# ------------------------------------------------------------------ scaling_law


@op("scaling_law", ("parameters", "tokens", "operations", "e", "a", "b", "alpha", "beta"))
def _scaling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    e, a, b, x, y = (
        d if p.get(k) is None else need(p, k, None)
        for k, d in (("e", 1.69), ("a", 406.4), ("b", 410.7), ("alpha", 0.34), ("beta", 0.28))
    )

    def loss(n: float, d: float) -> float:
        return e + a / n**x + b / d**y

    out: dict[str, Any] = {}
    if p.get("operations") is not None:
        if p.get("parameters") is not None and p.get("tokens") is not None:
            raise _bad(
                "Give params.operations with at most one of params.parameters and params.tokens."
            )
        c = need(p, "operations", None)
    else:
        c = 6 * need(p, "parameters", None) * need(p, "tokens", None)
    # smallest loss with 6 N D = C: a x N^-x = b y D^-y
    best_n = (a * x / (b * y) * (c / 6) ** y) ** (1 / (x + y))
    best_d = c / 6 / best_n
    if p.get("parameters") is not None:
        n = need(p, "parameters", None)
        d = c / 6 / n
    elif p.get("tokens") is not None:
        d = need(p, "tokens", None)
        n = c / 6 / d
    else:
        n, d = best_n, best_d
    out = {
        "parameters": n,
        "tokens": d,
        "tokens_per_parameter": d / n,
        "operations": c,
        "loss": loss(n, d),
        "loss_from_size": a / n**x,
        "loss_from_data": b / d**y,
        "best_parameters": best_n,
        "best_tokens": best_d,
        "best_loss": loss(best_n, best_d),
    }
    ctx.warn(
        "The constants come from one family of models and one data set: use the differences, not the absolute loss."
    )
    ctx.formula = (
        "L = E + A / N^alpha + B / D^beta, operations C = 6 N D; best split of C where alpha A / N^alpha = "
        "beta B / D^beta"
    )
    ctx.formatted = (
        f"Loss {fmt_sig(out['loss'], 5)}; with the same operations at best {fmt_sig(out['best_loss'], 5)}, "
        f"{fmt_sig(best_n / 1e9, 4)} billion parameters and {fmt_sig(best_d / 1e9, 5)} billion tokens."
    )
    return out


# ------------------------------------------------------------------ lora_size


@op("lora_size", ("shapes", "copies", "rank", "alpha", "rank_scaling", "parameters", "bits"))
def _lora(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m = _matrix(p, "shapes", 2, 1000)
    if np.min(m) < 1 or np.any(m != np.floor(m)):
        raise _bad("params.shapes: [inputs, outputs] of each matrix.")
    r, copies = _count(p, "rank"), _count(p, "copies", 1)
    if r > np.min(m):
        raise _bad("params.rank must be at most the smallest side of the matrices.")
    each = [int(r * (a + b)) for a, b in m]
    n = sum(each) * copies
    full = int(np.sum(m[:, 0] * m[:, 1])) * copies
    alpha = float(r) if p.get("alpha") is None else need(p, "alpha", None)
    root = choice(p, "rank_scaling", ("rank", "sqrt_rank"), "rank") == "sqrt_rank"
    out: dict[str, Any] = {
        "trainable": n,
        "by_matrix": each,
        "share_of_the_matrices": n / full,
        "scaling": alpha / (math.sqrt(r) if root else r),
        "bytes": n * (16.0 if p.get("bits") is None else need(p, "bits", None)) / 8,
        "rank_with_the_same_size": [a * b / (a + b) for a, b in m.tolist()],
    }
    if p.get("parameters") is not None:
        out["share_of_the_model"] = n / need(p, "parameters", None)
    ctx.units = {"bytes": "B"}
    ctx.formula = "W + scaling B A, A rank x inputs and B outputs x rank: rank (inputs + outputs) numbers; scaling = alpha / rank"
    ctx.formatted = f"{n:,} parameters to train, {fmt_sig(100 * n / full, 4)} % of the matrices."
    return out


# ------------------------------------------------------------------ distillation_loss and preference_loss


@op(
    "distillation_loss", ("teacher_logits", "student_logits", "temperature", "label", "soft_weight")
)
def _distill(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    v, z = _vector(p, "teacher_logits"), _vector(p, "student_logits")
    if len(v) != len(z):
        raise _bad("The two models need the same number of logits.")
    t = 1.0 if p.get("temperature") is None else need(p, "temperature", None)
    a, b = _softmax(v / t), _softmax(z / t)
    soft = float(np.sum(a * (v / t - z / t))) - float(
        np.logaddexp.reduce(v / t) - np.logaddexp.reduce(z / t)
    )
    soft = max(soft, 0.0)
    share, hard, grad = (
        _share(p, "soft_weight", 0.5 if p.get("label") is not None else 1.0),
        0.0,
        t * (b - a),
    )
    out: dict[str, Any] = {"soft_loss": soft * t * t}
    if p.get("label") is not None:
        k = _count(p, "label")
        if k > len(z):
            raise _bad("params.label: the number, from 1, of the right answer.")
        q = _softmax(z)
        hard = float(np.logaddexp.reduce(z) - z[k - 1])
        out["hard_loss"] = hard
        grad = share * grad + (1 - share) * (q - np.eye(len(z))[k - 1])
    elif share != 1:
        raise _bad("params.soft_weight needs params.label.")
    out |= {
        "loss": share * soft * t * t + (1 - share) * hard,
        "gradient": grad.tolist(),
        "teacher": a.tolist(),
        "student": b.tolist(),
    }
    ctx.formula = (
        "loss = w T^2 KL(teacher | student, both at temperature T) + (1 - w) cross-entropy with the label; "
        "gradient on the student logits"
    )
    ctx.formatted = f"Loss {fmt_sig(out['loss'], 6)}."
    return out


@op(
    "preference_loss",
    ("chosen", "rejected", "reference_chosen", "reference_rejected", "beta", "label_smoothing"),
)
def _dpo(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    w, x, rw, rx = (
        _vector(p, k) for k in ("chosen", "rejected", "reference_chosen", "reference_rejected")
    )
    if len({len(w), len(x), len(rw), len(rx)}) != 1:
        raise _bad("The four lists need one log-probability for each pair of answers.")
    beta = 0.1 if p.get("beta") is None else need(p, "beta", None)
    eps = _share(p, "label_smoothing", 0.0)
    if eps >= 0.5:
        raise _bad("params.label_smoothing must be below 0.5.")
    margin = beta * ((w - rw) - (x - rx))
    loss = -(1 - eps) * _logsig(margin) - eps * _logsig(-margin)
    push = -beta * ((1 - eps) * np.exp(_logsig(-margin)) - eps * np.exp(_logsig(margin)))
    ctx.formula = (
        "loss = -ln sigmoid(beta ((ln p - ln p_ref) of the chosen - the same of the rejected)); smoothing e: "
        "(1 - e) and e on the opposite"
    )
    ctx.formatted = (
        f"Loss {fmt_sig(float(np.mean(loss)), 6)}, the chosen answer preferred in {int(np.sum(margin > 0))} "
        f"of {len(w)} pairs."
    )
    return {
        "loss": float(np.mean(loss)),
        "by_pair": loss.tolist(),
        "margins": margin.tolist(),
        "accuracy": float(np.mean(margin > 0)),
        "gradient_chosen": (push / len(w)).tolist(),
        "reward_chosen": (beta * (w - rw)).tolist(),
        "reward_rejected": (beta * (x - rx)).tolist(),
    }


# ------------------------------------------------------------------ advantages and ppo_loss


@op("advantages", ("rewards", "values", "gamma", "lam", "kind", "final_value"))
def _advantages(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    r = _vector(p, "rewards", 10_000)
    kind = choice(p, "kind", ("gae", "group"), "gae" if p.get("values") is not None else "group")
    if kind == "group":
        if len(r) < 2:
            raise _bad("A group needs two answers or more.")
        mean, std = float(np.mean(r)), float(np.std(r))
        ctx.formula = (
            "GRPO: advantage of an answer = (reward - mean of the group) / standard deviation of the group; all "
            "0 when equal"
        )
        ctx.formatted = f"Mean reward {fmt_sig(mean, 5)}, standard deviation {fmt_sig(std, 5)}."
        return {
            "advantages": ((r - mean) / std if std else 0 * r).tolist(),
            "mean": mean,
            "std": std,
        }
    v = _vector(p, "values", 10_000)
    if len(v) != len(r):
        raise _bad(
            "params.values: one for each reward; the value after the last step is params.final_value."
        )
    g, lam = _share(p, "gamma", 0.99), _share(p, "lam", 0.95)
    nxt = np.append(v[1:], qty(p, "final_value", None, positive=False, default=0.0) or 0.0)
    delta = r + g * nxt - v
    out, a = np.zeros(len(r)), 0.0
    for i in range(len(r) - 1, -1, -1):
        a = float(delta[i]) + g * lam * a
        out[i] = a
    ctx.formula = (
        "delta_t = r_t + gamma V_t+1 - V_t, A_t = delta_t + gamma lambda A_t+1; return = A + V"
    )
    ctx.formatted = f"First advantage {fmt_sig(float(out[0]), 6)}."
    return {"advantages": out.tolist(), "returns": (out + v).tolist(), "deltas": delta.tolist()}


@op("ppo_loss", ("new", "old", "advantages", "clip", "normalize"))
def _ppo(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n, o, a = (_vector(p, k) for k in ("new", "old", "advantages"))
    if not len(n) == len(o) == len(a):
        raise _bad(
            "params.new, params.old (log-probabilities) and params.advantages: one for each action."
        )
    e = 0.2 if p.get("clip") is None else need(p, "clip", None)
    if _yes(p, "normalize"):
        s = float(np.std(a))
        if not s:
            raise _bad("params.advantages are all equal: they cannot be normalized.")
        a = (a - np.mean(a)) / s
    ratio = np.exp(n - o)
    free, held = ratio * a, np.clip(ratio, 1 - e, 1 + e) * a
    ctx.formula = "loss = -mean min(r A, clip(r, 1 - e, 1 + e) A), r = p_new / p_old; approximate KL = mean(r - 1 - ln r)"
    loss = -float(np.mean(np.minimum(free, held)))
    ctx.formatted = f"Loss {fmt_sig(loss, 6)}."
    return {
        "loss": loss,
        "ratios": ratio.tolist(),
        "gradient_new": np.where(free <= held, -free / len(a), 0.0).tolist(),
        "clipped_fraction": float(np.mean(np.abs(ratio - 1) > e)),
        "approximate_kl": float(np.mean(ratio - 1 - (n - o))),
    }


# ------------------------------------------------------------------ model_merge


@op("model_merge", ("models", "weights", "method", "base", "t"))
def _merge(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m = _matrix(p, "models")
    how = choice(p, "method", ("average", "slerp", "task"), "average")
    if how == "slerp":
        if len(m) != 2 or np.min(np.linalg.norm(m, axis=1)) == 0:
            raise _bad("slerp joins two models, neither all 0.")
        t = _share(p, "t", 0.5)
        a, b = m
        cos = float(np.clip(a @ b / np.linalg.norm(a) / np.linalg.norm(b), -1, 1))
        angle = math.acos(cos)
        if math.sin(angle) < 1e-6:
            if cos < 0:
                raise _bad("The two models are opposite: there is no single arc between them.")
            out = (1 - t) * a + t * b
        else:
            out = (math.sin((1 - t) * angle) * a + math.sin(t * angle) * b) / math.sin(angle)
        ctx.formula = "slerp: (sin((1 - t) o) a + sin(t o) b) / sin o, o the angle between a and b"
        ctx.formatted = f"Angle {fmt_sig(math.degrees(angle), 5)} degrees."
        return {"merged": out.tolist(), "angle_degrees": math.degrees(angle), "cosine": cos}
    w = (
        np.full(len(m), 1 / len(m) if how == "average" else 1.0)
        if p.get("weights") is None
        else _vector(p, "weights")
    )
    if len(w) != len(m):
        raise _bad("params.weights: one for each model.")
    if how == "average":
        if not math.isclose(float(np.sum(w)), 1, rel_tol=1e-6):
            raise _bad("params.weights of an average must add up to 1.")
        out, ctx.formula = w @ m, "merged = sum of weight x model"
    else:
        base = _vector(p, "base")
        if len(base) != m.shape[1]:
            raise _bad("params.base: as many values as the models.")
        out, ctx.formula = base + w @ (m - base), "merged = base + sum of weight x (model - base)"
    ctx.formatted = f"{len(m)} models merged."
    return {"merged": out.tolist(), "distances": [float(np.linalg.norm(out - r)) for r in m]}


# ------------------------------------------------------------------ checkpoint_interval


@op(
    "checkpoint_interval",
    ("save_time", "failure_time", "machines", "restart_time", "interval", "work_time"),
)
def _checkpoint(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    c, m = need(p, "save_time", "time"), need(p, "failure_time", "time") / _count(p, "machines", 1)
    r = _opt(p, "restart_time", "time", 0.0)
    best = m * (1 + float(lambertw(-math.exp(-1 - c / m)).real))

    def factor(t: float) -> float:
        """Expected time over useful time, with failures at random times."""
        x = (t + c) / m
        return m * math.exp(r / m) * math.expm1(x) / t if x + r / m < 700 else math.inf

    t = best if p.get("interval") is None else need(p, "interval", "time")
    f = factor(t)
    if f == math.inf:
        raise _bad(
            "The work never ends: the interval is far longer than the time between two failures."
        )
    ctx.units = dict.fromkeys(
        ("interval", "best_interval", "simple_rule", "time_between_failures", "total_time"), "s"
    )
    out: dict[str, Any] = {
        "interval": t,
        "best_interval": best,
        "simple_rule": math.sqrt(2 * c * m),
        "time_between_failures": m,
        "slowdown": f,
        "best_slowdown": factor(best),
        "wasted_fraction": 1 - 1 / f,
    }
    if p.get("work_time") is not None:
        w = need(p, "work_time", "time")
        out |= {"total_time": w * f, "expected_failures": w * f / m}
    ctx.formula = (
        "expected time of a piece = M e^(R/M) (e^((T + C)/M) - 1), M time between failures of all the "
        "machines, C save, R restart; simple rule sqrt(2 C M)"
    )
    ctx.formatted = (
        f"Save every {_seconds(best)} at best; with {_seconds(t)}, {fmt_sig(100 * (1 - 1 / f), 4)} % of the "
        "time is lost."
    )
    return out
