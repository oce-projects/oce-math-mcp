"""Training of neural networks, level 37 (D150).

Expected values come from published figures or from methods independent of the code's formulas:
- optimizers: the update rules number by number, without arrays; losses: gradients by finite differences;
- scaling law: the published fit and a search of the best split; memory: the 16 bytes a parameter of the ZeRO paper;
- checkpoints: a simulation of the failures; advantages: the double sum of the definition.
"""

from __future__ import annotations

import math
import random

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


def test_drawer_and_level_37() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "model_training")
    assert d.parent == "eng_calc" and len(d.ops) == 12
    assert next(x for x in levels.LEVELS if x.number == 37).tools == ("model_training",)


# ---------------------------------------------------------------- optimizer_step

GRADS = [[0.5, -2.0, 0.1], [0.4, 1.0, -0.3], [-0.2, 0.5, 0.0]]
START = [1.0, -0.5, 2.0]


def _one(
    kind: str,
    w: float,
    grads: list[float],
    lr: float,
    wd: float,
    mu: float = 0.0,
    nesterov: bool = False,
) -> float:
    m = v = 0.0
    for t, g in enumerate(grads, 1):
        if kind == "sgd":
            g += wd * w
            m = g if t == 1 else mu * m + g
            w -= lr * (g + mu * m if nesterov else m)
        elif kind == "lion":
            u = 0.9 * m + 0.1 * g
            m = 0.99 * m + 0.01 * g
            w -= lr * ((u > 0) - (u < 0) + wd * w)
        else:
            g += wd * w if kind == "adam" else 0
            m, v = 0.9 * m + 0.1 * g, 0.999 * v + 0.001 * g**2
            old = w
            w -= lr * (m / (1 - 0.9**t)) / (math.sqrt(v / (1 - 0.999**t)) + 1e-8)
            w -= lr * wd * old if kind == "adamw" else 0
    return w


@pytest.mark.parametrize(
    ("kind", "extra"),
    [
        ("sgd", {}),
        ("sgd", {"momentum": 0.9}),
        ("sgd", {"momentum": 0.9, "nesterov": "yes"}),
        ("adam", {}),
        ("adamw", {}),
        ("lion", {}),
    ],
)
def test_optimizers_number_by_number(kind: str, extra: dict) -> None:
    r = run(
        "optimizer_step",
        parameters=START,
        gradients=GRADS,
        optimizer=kind,
        learning_rate=0.05,
        weight_decay=0.1,
        **extra,
    )
    want = [
        _one(
            kind, w, [g[i] for g in GRADS], 0.05, 0.1, extra.get("momentum", 0), "nesterov" in extra
        )
        for i, w in enumerate(START)
    ]
    assert (
        r["parameters"] == pytest.approx(want, rel=1e-12)
        and r["path"][-1] == r["parameters"]
        and len(r["path"]) == 3
    )
    assert r["gradient_norms"] == pytest.approx([math.dist(g, [0, 0, 0]) for g in GRADS])


def test_optimizer_defaults_and_clipping() -> None:
    # the first step of Adam is lr sign(g); AdamW adds lr 0.01 w
    r = run(
        "optimizer_step",
        parameters=[1, 1],
        gradients=[3, -0.01],
        optimizer="adam",
        learning_rate=0.1,
    )
    assert r["parameters"] == pytest.approx([0.9, 1.1], rel=1e-6)
    r = run("optimizer_step", parameters=[1, 1], gradients=[3, -0.01], learning_rate=0.1)
    assert r["parameters"] == pytest.approx([0.899, 1.099], rel=1e-6)
    c = run(
        "optimizer_step",
        parameters=[0, 0],
        gradients=[[3, 4], [0.3, 0.4]],
        optimizer="sgd",
        learning_rate=1,
        max_norm=1,
    )
    assert c["path"][0] == pytest.approx([-0.6, -0.8]) and c["parameters"] == pytest.approx(
        [-0.9, -1.2]
    )
    assert c["steps_clipped"] == 1 and c["gradient_norms"] == [5, 0.5]
    assert "sgd" in bad(
        "optimizer_step", parameters=[1], gradients=[1], learning_rate=1, momentum=0.9
    )
    assert "each parameter" in bad(
        "optimizer_step", parameters=[1], gradients=[1, 2], learning_rate=1
    )
    assert "below 1" in bad(
        "optimizer_step", parameters=[1], gradients=[1], learning_rate=1, beta1=1
    )


# ---------------------------------------------------------------- learning_rate_schedule


def test_survivors_of_the_first_mutations() -> None:
    # Lion with 0.99: momentum 0.01 after a gradient of 1; then 0.9 x 0.01 - 0.1 x 0.05 > 0, with 0.999 it would be < 0
    lion = run(
        "optimizer_step",
        parameters=[0],
        gradients=[[1], [-0.05]],
        optimizer="lion",
        learning_rate=1,
    )
    assert lion["parameters"] == [-2]
    three = run(
        "optimizer_step",
        parameters=[0],
        gradients=[[5], [4], [0.5]],
        optimizer="sgd",
        learning_rate=1,
        max_norm=1,
    )
    assert three["steps_clipped"] == 2
    p = {"peak": 1, "total": 100, "minimum": 0.3, "every": 30, "factor": 0.5, "steps": [29, 31, 95]}
    assert run("learning_rate_schedule", kind="step", **p)["learning_rates"] == [1, 0.5, 0.3]
    assert run("learning_rate_schedule", kind="exponential", **p)["learning_rates"][2] == 0.3
    m = run(
        "training_memory", parameters=1e9, layers=2, hidden=100, heads=2, sequence=1000, batch=8
    )
    assert m["bytes_per_parameter"] == 16
    d = run("distillation_loss", teacher_logits=[2, 0], student_logits=[0, 0], temperature=2)
    assert d["soft_loss"] == pytest.approx(d["loss"]) and d["loss"] > 0
    n = run("ppo_loss", new=[0.1, 0], old=[0, 0], advantages=[5, 7], normalize="yes")
    assert n["loss"] == pytest.approx((math.exp(0.1) - 1) / 2)  # the advantages become -1 and 1


def test_schedules() -> None:
    p = {
        "peak": 1e-3,
        "warmup": 10,
        "total": 110,
        "steps": [0, 5, 10, 35, 60, 110],
        "minimum": 1e-4,
    }
    x = [0.25, 0.5, 1]
    want = {
        "cosine": [1e-4 + 9e-4 * (1 + math.cos(math.pi * v)) / 2 for v in x],
        "linear": [1e-4 + 9e-4 * (1 - v) for v in x],
        "constant": [1e-3] * 3,
        "polynomial": [1e-4 + 9e-4 * (1 - v) ** 2 for v in x],
    }
    for kind, tail in want.items():
        r = run(
            "learning_rate_schedule",
            kind=kind,
            **p,
            **({"power": 2} if kind == "polynomial" else {}),
        )
        assert r["learning_rates"] == pytest.approx([0, 5e-4, 1e-3, *tail])
    s = run("learning_rate_schedule", kind="step", every=25, factor=0.5, **p)["learning_rates"]
    assert s[3:] == pytest.approx([5e-4, 2.5e-4, 1e-4])  # 1/16 of the peak is below the minimum
    e = run("learning_rate_schedule", kind="exponential", every=50, factor=0.5, **p)[
        "learning_rates"
    ]
    assert e[3:] == pytest.approx([1e-3 * 0.5**0.5, 5e-4, 2.5e-4])
    q = run(
        "learning_rate_schedule",
        kind="inverse_sqrt",
        peak=1,
        warmup=4,
        total=100,
        steps=[2, 4, 16, 100],
    )
    assert q["learning_rates"] == pytest.approx([0.5, 1, 0.5, 0.2])
    assert q["last"] == pytest.approx(0.2)
    assert q["mean"] == pytest.approx(
        (sum(i / 4 for i in range(1, 4)) + sum(math.sqrt(4 / i) for i in range(4, 101))) / 100
    )
    assert len(run("learning_rate_schedule", peak=1, total=1000)["steps"]) == 11
    assert "warmup" in bad("learning_rate_schedule", kind="inverse_sqrt", peak=1, total=5)
    assert "below" in bad("learning_rate_schedule", peak=1, total=5, warmup=5)
    assert "at most params.peak" in bad("learning_rate_schedule", peak=1, total=5, minimum=2)


# ---------------------------------------------------------------- training_run


def test_training_run() -> None:
    p = {"examples": 100_000, "batch": 8, "accumulation": 4, "cards": 2, "epochs": 3}
    r = run("training_run", **p, tokens_per_example=500, parameters=1e9, compute=[50, "TFLOPS"], efficiency=0.4, card_power=300,
            energy_price=0.25, card_price_per_hour=2, reference_batch=16, reference_rate=1e-4)  # fmt: skip
    assert (
        r["effective_batch"] == 64 and r["steps"] == 4688 and r["steps_per_epoch"] == 1562.5
    )  # 300,000 / 64 = 4,687.5
    assert r["tokens"] == 1.5e8 and r["operations"] == 9e17
    seconds = 9e17 / (2 * 0.4 * 50e12)
    assert r["time"] == pytest.approx(seconds) and r["card_hours"] == pytest.approx(
        2 * seconds / 3600
    )
    assert r["tokens_per_second"] == pytest.approx(1.5e8 / seconds)
    assert r["energy_kwh"] == pytest.approx(0.6 * seconds / 3600)
    assert r["cost"] == pytest.approx(0.25 * r["energy_kwh"] + 2 * r["card_hours"])
    assert r["learning_rate"] == pytest.approx(4e-4)
    root = run(
        "training_run",
        **p,
        reference_batch=16,
        reference_rate=1e-4,
        scaling="sqrt",
        tokens_per_example=500,
        operations_per_token=7,
    )
    assert root["learning_rate"] == pytest.approx(2e-4) and root["operations"] == 7 * 1.5e8
    assert run("training_run", examples=64, batch=64)["steps"] == 1


# ---------------------------------------------------------------- training_memory


def test_training_memory() -> None:
    # ZeRO: Adam with mixed precision, 16 bytes a parameter; 24 GB for the 1.5 billion of GPT-2
    r = run("training_memory", parameters=1.5e9)
    assert (
        r["bytes_per_parameter"] == 16
        and r["total"] == 24e9
        and r["total_gib"] == pytest.approx(24e9 / 2**30)
    )
    parts = {0: (2, 2, 12), 1: (2, 2, 3), 2: (2, 0.5, 3), 3: (0.5, 0.5, 3)}
    for stage, (w, g, o) in parts.items():
        z = run("training_memory", parameters=1e9, cards=4, zero_stage=stage)
        assert (z["weights"], z["gradients"], z["optimizer"]) == (w * 1e9, g * 1e9, o * 1e9)
    lora = run(
        "training_memory",
        parameters=8e9,
        trainable=1e8,
        weight_bits=4,
        gradient_bits=32,
        available=[10, "GB"],
    )
    assert (
        lora["weights"] == 4e9
        and lora["gradients"] == 4e8
        and lora["optimizer"] == 1.2e9
        and lora["fits"] is True
    )
    a = {"layers": 10, "hidden": 1000, "heads": 10, "sequence": 200, "batch": 3}
    one = 200 * 3 * 1000 * (34 + 5 * 10 * 200 / 1000)  # Korthikanti et al., eq. 1
    assert run("training_memory", parameters=1e9, **a)["activations"] == 10 * one
    assert (
        run("training_memory", parameters=1e9, **a, checkpointing="selective")["activations"]
        == 10 * 34 * 6e5
    )
    assert (
        run("training_memory", parameters=1e9, **a, checkpointing="full")["activations"]
        == 10 * 2 * 6e5 + one
    )
    assert (
        run("training_memory", parameters=1e9, **a, activation_bits=32)["activations"] == 20 * one
    )
    assert "at most" in bad("training_memory", parameters=1e9, trainable=2e9)
    assert "zero_stage" in bad("training_memory", parameters=1e9, zero_stage=4)


# ---------------------------------------------------------------- scaling_law


def test_scaling_law() -> None:
    c = 6 * 7e10 * 1.4e12
    r = run("scaling_law", parameters=7e10, tokens=1.4e12)
    want = 1.69 + 406.4 / 7e10**0.34 + 410.7 / 1.4e12**0.28
    assert (
        r["loss"] == pytest.approx(want)
        and r["operations"] == pytest.approx(c)
        and r["tokens_per_parameter"] == pytest.approx(20)
    )
    assert r["loss_from_size"] + r["loss_from_data"] + 1.69 == pytest.approx(want)
    grid = np.geomspace(1e9, 1e12, 200_001)
    losses = 1.69 + 406.4 / grid**0.34 + 410.7 / (c / 6 / grid) ** 0.28
    assert r["best_parameters"] == pytest.approx(grid[np.argmin(losses)], rel=1e-3) and r[
        "best_loss"
    ] == pytest.approx(losses.min())
    assert 6 * r["best_parameters"] * r["best_tokens"] == pytest.approx(c)
    o = run("scaling_law", operations=c)
    assert o["parameters"] == pytest.approx(r["best_parameters"]) and o["loss"] == pytest.approx(
        r["best_loss"]
    )
    assert run("scaling_law", operations=c, tokens=1.4e12)["parameters"] == pytest.approx(7e10)
    assert run("scaling_law", operations=c, parameters=7e10)["tokens"] == pytest.approx(1.4e12)
    assert run("scaling_law", parameters=100, tokens=100, e=1, a=2, b=3, alpha=0.5, beta=0.5)[
        "loss"
    ] == pytest.approx(1.5)
    assert "at most one" in bad("scaling_law", operations=c, tokens=1, parameters=1)


# ---------------------------------------------------------------- lora_size


def test_lora() -> None:
    shapes = [[4096, 4096], [4096, 1024]]
    r = run("lora_size", shapes=shapes, copies=32, rank=16, alpha=32, parameters=8e9)
    n = sum(np.zeros((16, a)).size + np.zeros((b, 16)).size for a, b in shapes)
    assert (
        r["trainable"] == 32 * n
        and sum(r["by_matrix"]) == n
        and r["scaling"] == 2
        and r["bytes"] == 64 * n
    )
    assert r["share_of_the_matrices"] == pytest.approx(n / (4096 * 5120)) and r[
        "share_of_the_model"
    ] == pytest.approx(32 * n / 8e9)
    assert r["rank_with_the_same_size"] == pytest.approx([2048, 4096 * 1024 / 5120])
    assert (
        run("lora_size", shapes=shapes, rank=16, alpha=32, rank_scaling="sqrt_rank", bits=32)[
            "scaling"
        ]
        == 8
    )
    assert run("lora_size", shapes=shapes, rank=16)["scaling"] == 1
    assert "smallest side" in bad("lora_size", shapes=[[8, 8]], rank=9)


# ---------------------------------------------------------------- losses


def _slope(f, x: list[float]) -> list[float]:
    out = []
    for i in range(len(x)):
        up, down = list(x), list(x)
        up[i] += 1e-5
        down[i] -= 1e-5
        out.append((f(up) - f(down)) / 2e-5)
    return out


def _soft(z: list[float], t: float) -> list[float]:
    e = [math.exp(v / t) for v in z]
    return [v / sum(e) for v in e]


def test_distillation() -> None:
    v, z = [2.0, 0.5, -1.0], [1.0, 1.2, 0.0]

    def loss(x: list[float]) -> float:
        kl = sum(a * math.log(a / b) for a, b in zip(_soft(v, 3), _soft(x, 3), strict=True))
        return 0.7 * 9 * kl - 0.3 * math.log(_soft(x, 1)[0])

    r = run(
        "distillation_loss",
        teacher_logits=v,
        student_logits=z,
        temperature=3,
        label=1,
        soft_weight=0.7,
    )
    assert r["loss"] == pytest.approx(loss(z)) and r["gradient"] == pytest.approx(
        _slope(loss, z), abs=1e-8
    )
    assert r["teacher"] == pytest.approx(_soft(v, 3)) and r["student"] == pytest.approx(_soft(z, 3))
    only = run("distillation_loss", teacher_logits=v, student_logits=z)
    assert (
        only["loss"]
        == only["soft_loss"]
        == pytest.approx(
            sum(a * math.log(a / b) for a, b in zip(_soft(v, 1), _soft(z, 1), strict=True))
        )
    )
    assert run("distillation_loss", teacher_logits=v, student_logits=v, label=1)["soft_loss"] == 0
    assert "label" in bad("distillation_loss", teacher_logits=v, student_logits=z, soft_weight=0.5)
    assert "same number" in bad("distillation_loss", teacher_logits=v, student_logits=[1])


def test_preference() -> None:
    w, x, rw, rx = [-10.0, -12.0], [-11.0, -9.0], [-10.5, -12.0], [-10.0, -10.0]

    def loss(c: list[float]) -> float:
        out = 0.0
        for a, b, ra, rb in zip(c, x, rw, rx, strict=True):
            s = 1 / (1 + math.exp(-0.5 * ((a - ra) - (b - rb))))
            out -= (0.9 * math.log(s) + 0.1 * math.log(1 - s)) / 2
        return out

    r = run(
        "preference_loss",
        chosen=w,
        rejected=x,
        reference_chosen=rw,
        reference_rejected=rx,
        beta=0.5,
        label_smoothing=0.1,
    )
    assert r["loss"] == pytest.approx(loss(w)) and r["gradient_chosen"] == pytest.approx(
        _slope(loss, w), abs=1e-8
    )
    assert r["margins"] == pytest.approx([0.75, -0.5]) and r["accuracy"] == 0.5
    assert r["reward_chosen"] == pytest.approx([0.25, 0]) and r["reward_rejected"] == pytest.approx(
        [-0.5, 0.5]
    )
    even = run(
        "preference_loss",
        chosen=[-1],
        rejected=[-2],
        reference_chosen=[-1],
        reference_rejected=[-2],
    )
    assert even["loss"] == pytest.approx(math.log(2)) and sum(r["by_pair"]) / 2 == pytest.approx(
        r["loss"]
    )
    assert run(
        "preference_loss",
        chosen=[-1],
        rejected=[-3],
        reference_chosen=[-1],
        reference_rejected=[-2],
    )["margins"] == pytest.approx([0.1])
    assert "below 0.5" in bad(
        "preference_loss",
        chosen=[1],
        rejected=[1],
        reference_chosen=[1],
        reference_rejected=[1],
        label_smoothing=0.5,
    )
    assert "each pair" in bad(
        "preference_loss", chosen=[1, 2], rejected=[1], reference_chosen=[1], reference_rejected=[1]
    )


def test_advantages() -> None:
    r, v, g, lam, last = [1.0, 0.0, -2.0, 3.0], [0.5, 1.0, 0.2, -0.3], 0.9, 0.8, 0.7
    nxt = [*v[1:], last]
    delta = [r[t] + g * nxt[t] - v[t] for t in range(4)]
    want = [sum((g * lam) ** k * delta[t + k] for k in range(4 - t)) for t in range(4)]
    x = run("advantages", rewards=r, values=v, gamma=g, lam=lam, final_value=last)
    assert x["advantages"] == pytest.approx(want) and x["deltas"] == pytest.approx(delta)
    assert x["returns"] == pytest.approx([a + b for a, b in zip(want, v, strict=True)])
    # lambda 1 and no values: the sum of the discounted rewards
    s = run("advantages", rewards=[1, 1, 1], values=[0, 0, 0], gamma=0.5, lam=1)
    assert s["advantages"] == [1.75, 1.5, 1]
    d = run("advantages", rewards=[1, 1], values=[0, 0])["advantages"]
    assert d == pytest.approx([1 + 0.99 * 0.95, 1])
    q = run("advantages", rewards=[1, 0, 0, 1])
    assert q["advantages"] == [1, -1, -1, 1] and q["mean"] == 0.5 and q["std"] == 0.5
    assert run("advantages", rewards=[2, 2])["advantages"] == [0, 0]
    assert "two answers" in bad("advantages", rewards=[1])
    assert "each reward" in bad("advantages", rewards=[1, 2], values=[1])


def test_ppo() -> None:
    new, old, adv = [-1.0, -2.0, -0.5, -1.0], [-1.5, -1.5, -0.55, -1.8], [1.0, 2.0, -1.0, -2.0]

    def loss(x: list[float]) -> float:
        out = 0.0
        for n, o, a in zip(x, old, adv, strict=True):
            r = math.exp(n - o)
            out -= min(r * a, min(max(r, 0.9), 1.1) * a) / 4
        return out

    r = run("ppo_loss", new=new, old=old, advantages=adv, clip=0.1)
    ratio = [math.exp(n - o) for n, o in zip(new, old, strict=True)]
    assert r["loss"] == pytest.approx(loss(new)) and r["ratios"] == pytest.approx(ratio)
    assert r["gradient_new"] == pytest.approx(_slope(loss, new), abs=1e-8)
    assert r["clipped_fraction"] == 0.75
    assert r["approximate_kl"] == pytest.approx(sum(x - 1 - math.log(x) for x in ratio) / 4)
    same = run("ppo_loss", new=old, old=old, advantages=adv, normalize="yes")
    assert same["loss"] == pytest.approx(0, abs=1e-12)
    assert run("ppo_loss", new=[1], old=[0], advantages=[1])["loss"] == pytest.approx(-1.2)
    assert "all equal" in bad("ppo_loss", new=[1], old=[1], advantages=[1], normalize="yes")
    assert "each action" in bad("ppo_loss", new=[1], old=[1, 2], advantages=[1])


# ---------------------------------------------------------------- model_merge


def test_merges() -> None:
    a, b = [1.0, 0.0, 2.0], [0.0, 3.0, 2.0]
    assert run("model_merge", models=[a, b])["merged"] == [0.5, 1.5, 2]
    m = run("model_merge", models=[a, b], weights=[0.25, 0.75])
    assert m["merged"] == [0.25, 2.25, 2] and m["distances"] == pytest.approx(
        [math.dist(a, m["merged"]), math.dist(b, m["merged"])]
    )
    t = run("model_merge", models=[a, b], method="task", base=[0, 0, 1], weights=[1, -0.5])
    assert t["merged"] == [1, -1.5, 1.5]
    assert run("model_merge", models=[a, b], method="task", base=[0, 0, 1])["merged"] == [1, 3, 3]
    s = run("model_merge", models=[[1, 0], [0, 1]], method="slerp", t=1 / 3)
    assert s["merged"] == pytest.approx([math.cos(math.pi / 6), 0.5]) and s[
        "angle_degrees"
    ] == pytest.approx(90)
    assert run("model_merge", models=[[1, 1], [2, 2]], method="slerp")["merged"] == pytest.approx(
        [1.5, 1.5]
    )
    assert "opposite" in bad("model_merge", models=[[1, 0], [-1, 0]], method="slerp")
    assert "add up to 1" in bad("model_merge", models=[a, b], weights=[1, 1])
    assert "each model" in bad("model_merge", models=[a, b], weights=[1])
    assert "base" in bad("model_merge", models=[a, b], method="task", base=[1])


# ---------------------------------------------------------------- checkpoint_interval


def test_checkpoints_against_simulated_failures() -> None:
    save, mtbf, restart, piece = 5.0, 200.0, 10.0, 60.0
    rng, clock, n = random.Random(1), 0.0, 60_000
    for _ in range(n):  # one piece of work and its checkpoint, again from its start after a failure
        while True:
            fail = rng.expovariate(1 / mtbf)
            if fail >= piece + save:
                clock += piece + save
                break
            clock += fail
            while (again := rng.expovariate(1 / mtbf)) < restart:  # failures also while restarting
                clock += again
            clock += restart
    r = run(
        "checkpoint_interval",
        save_time=save,
        failure_time=2000,
        machines=10,
        restart_time=restart,
        interval=piece,
        work_time=6000,
    )
    assert (
        r["slowdown"] == pytest.approx(clock / n / piece, rel=0.01)
        and r["time_between_failures"] == 200
    )
    assert r["total_time"] == pytest.approx(6000 * r["slowdown"]) and r[
        "expected_failures"
    ] == pytest.approx(r["total_time"] / 200)
    assert r["wasted_fraction"] == pytest.approx(1 - 1 / r["slowdown"])
    best = r["best_interval"]
    for t in (best * 0.98, best * 1.02):
        assert (
            run("checkpoint_interval", save_time=5, failure_time=200, restart_time=10, interval=t)[
                "slowdown"
            ]
            > r["best_slowdown"]
        )
    assert r["simple_rule"] == pytest.approx(math.sqrt(2 * 5 * 200)) and best == pytest.approx(
        r["simple_rule"], rel=0.08
    )
    assert run("checkpoint_interval", save_time=5, failure_time=200)["interval"] == pytest.approx(
        best
    )
    assert "never ends" in bad("checkpoint_interval", save_time=5, failure_time=10, interval=1e5)
