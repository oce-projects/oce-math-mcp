"""Basic and generative neural networks, level 39 (D152).

Expected values come from published figures or from methods independent of the code's formulas:
- gradients and slopes by finite differences; convolutions by the definition on every window, receptive fields by changing one
  value of the input; recurrent cells number by number;
- AUC by counting the pairs; diffusion by the equations of the DDPM paper (7 and 11) and by random samples; the KL by integration;
- mel scales: values in the documentation of librosa; frames: the 3,000 of Whisper for 30 seconds.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy.integrate import quad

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


def test_drawer_and_level_39() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "neural_networks")
    assert d.parent == "eng_calc" and len(d.ops) == 12
    assert next(x for x in levels.LEVELS if x.number == 39).tools == ("neural_networks",)


# ---------------------------------------------------------------- activation_value

F = {
    "linear": lambda x: x,
    "relu": lambda x: x if x > 0 else 0,
    "leaky_relu": lambda x: x if x > 0 else 0.2 * x,
    "elu": lambda x: x if x > 0 else math.exp(x) - 1,
    "gelu": lambda x: x * (1 + math.erf(x / math.sqrt(2))) / 2,
    "gelu_tanh": lambda x: (
        0.5 * x * (1 + math.tanh(math.sqrt(2 / math.pi) * (x + 0.044715 * x**3)))
    ),
    "silu": lambda x: x / (1 + math.exp(-x)),
    "sigmoid": lambda x: 1 / (1 + math.exp(-x)),
    "tanh": math.tanh,
    "softplus": lambda x: math.log(1 + math.exp(x)),
    "mish": lambda x: x * math.tanh(math.log(1 + math.exp(x))),
}


@pytest.mark.parametrize("name", F)
def test_activations(name: str) -> None:
    x = [-2.3, -0.4, 0.7, 3.1]
    r = run("activation_value", x=x, function=name, slope=0.2)
    assert r["values"] == pytest.approx([F[name](v) for v in x])
    assert r["derivatives"] == pytest.approx(
        [(F[name](v + 1e-6) - F[name](v - 1e-6)) / 2e-6 for v in x], abs=1e-8
    )
    assert run("activation_value", x=0.7, function=name, slope=0.2)["values"] == pytest.approx(
        [F[name](0.7)]
    )


# ---------------------------------------------------------------- network_pass

LAYERS = [
    {"weights": [[0.2, -0.5, 0.1], [0.7, 0.3, -0.2]], "bias": [0.1, -0.3], "activation": "tanh"},
    {"weights": [[1.0, -1.0], [0.5, 0.4], [-0.3, 0.8]], "activation": "silu"},
    {"weights": [[0.3, 0.2, 0.1], [-0.6, 0.5, 0.9]], "bias": [0.0, 0.2]},
]


def _forward(layers: list, x: list[float]) -> list[float]:
    for v in layers:
        z = [
            sum(a * b for a, b in zip(row, x, strict=True)) + v.get("bias", [0] * 9)[i]
            for i, row in enumerate(v["weights"])
        ]
        x = [F[v.get("activation", "linear")](t) for t in z]
    return x


def _loss(kind: str, a: list[float], y: list[float]) -> float:
    if kind == "squared":
        return sum((u - v) ** 2 for u, v in zip(a, y, strict=True)) / len(a)
    if kind == "cross_entropy":
        return -sum(
            v * math.log(math.exp(u) / sum(map(math.exp, a))) for u, v in zip(a, y, strict=True)
        )
    s = [1 / (1 + math.exp(-u)) for u in a]
    return -sum(
        v * math.log(p) + (1 - v) * math.log(1 - p) for p, v in zip(s, y, strict=True)
    ) / len(a)


@pytest.mark.parametrize(
    ("kind", "y"),
    [
        ("squared", [0.5, -1.0]),
        ("cross_entropy", [0.0, 1.0]),
        ("cross_entropy", [0.3, 0.7]),
        ("binary", [1.0, 0.0]),
    ],
)
def test_backpropagation_by_finite_differences(kind: str, y: list[float]) -> None:
    x = [1.0, 0.5, -2.0]
    r = run("network_pass", input=x, layers=LAYERS, target=y, loss=kind, learning_rate=0.1)
    assert r["output"] == pytest.approx(_forward(LAYERS, x)) and r["loss"] == pytest.approx(
        _loss(kind, _forward(LAYERS, x), y)
    )
    assert len(r["signals"]) == 4 and r["signals"][1] == pytest.approx(_forward(LAYERS[:1], x))

    def value(k: int, field: str, i: int, j: int | None, h: float) -> float:
        net = [
            {
                **v,
                "weights": [list(w) for w in v["weights"]],
                "bias": list(v.get("bias", [0] * len(v["weights"]))),
            }
            for v in LAYERS
        ]
        if j is None:
            net[k][field][i] += h
        else:
            net[k][field][i][j] += h
        return _loss(kind, _forward(net, x), y)

    for k, layer in enumerate(LAYERS):
        for i, row in enumerate(layer["weights"]):
            slope = (value(k, "bias", i, None, 1e-5) - value(k, "bias", i, None, -1e-5)) / 2e-5
            assert r["gradients"][k]["bias"][i] == pytest.approx(slope, abs=1e-8)
            for j, w in enumerate(row):
                slope = (value(k, "weights", i, j, 1e-5) - value(k, "weights", i, j, -1e-5)) / 2e-5
                assert r["gradients"][k]["weights"][i][j] == pytest.approx(slope, abs=1e-8)
                assert r["new_layers"][k]["weights"][i][j] == pytest.approx(
                    w - 0.1 * slope, abs=1e-8
                )
    for i in range(3):
        up, down = ([v + (h if i == j else 0) for j, v in enumerate(x)] for h in (1e-5, -1e-5))
        slope = (
            _loss(kind, _forward(LAYERS, up), y) - _loss(kind, _forward(LAYERS, down), y)
        ) / 2e-5
        assert r["input_gradient"][i] == pytest.approx(slope, abs=1e-8)
    assert r["new_layers"][1]["bias"] == pytest.approx(
        [-0.1 * g for g in r["gradients"][1]["bias"]]
    )


def test_network_inputs() -> None:
    one = [{"weights": [[1, 2]]}]
    assert "loss" not in run("network_pass", input=[1, 1], layers=one)
    assert "1 values" in bad("network_pass", input=[1], layers=one)
    assert "unknown" in bad(
        "network_pass", input=[1, 1], layers=[{"weights": [[1, 2]], "act": "relu"}]
    )
    assert "one bias" in bad(
        "network_pass", input=[1, 1], layers=[{"weights": [[1, 2]], "bias": [1, 2]}]
    )
    assert "each output" in bad("network_pass", input=[1, 1], layers=one, target=[1, 2])
    assert "between 0 and 1" in bad(
        "network_pass", input=[1, 1], layers=one, target=[2], loss="binary"
    )


# ---------------------------------------------------------------- weight_init


def test_initial_weights() -> None:
    r = run("weight_init", inputs=64, outputs=128, kernel=3)
    assert (
        r["fan_in"] == 576
        and r["fan_out"] == 1152
        and r["std"] == pytest.approx(math.sqrt(2 / 576))
    )
    assert r["uniform_bound"] == pytest.approx(math.sqrt(6 / 576)) and r[
        "signal_ratio"
    ] == pytest.approx(1)
    x = run("weight_init", inputs=300, outputs=100, method="xavier")
    assert x["std"] == pytest.approx(math.sqrt(2 / 400)) and x["uniform_bound"] == pytest.approx(
        math.sqrt(6 / 400)
    )
    assert run("weight_init", inputs=300, outputs=100, method="xavier", function="tanh")[
        "gain"
    ] == pytest.approx(5 / 3)
    assert run("weight_init", inputs=100, outputs=1, method="lecun")["std"] == pytest.approx(0.1)
    leaky = run("weight_init", inputs=100, outputs=1, function="leaky_relu", slope=0.2)
    assert leaky["gain"] == pytest.approx(math.sqrt(2 / 1.04)) and leaky[
        "signal_ratio"
    ] == pytest.approx(1)
    assert run("weight_init", inputs=64, outputs=64, kernel=[3, 1], groups=64)["fan_in"] == 3
    # Xavier before ReLU: half of the signal is lost at each layer; measured on random networks
    w = run("weight_init", inputs=400, outputs=400, method="xavier", function="relu", layers=4)
    assert w["signal_ratio"] == pytest.approx(1)
    plain = run("weight_init", inputs=400, outputs=400, method="lecun", function="relu", layers=4)
    rng, seen = np.random.default_rng(0), []
    for _ in range(40):
        a = rng.normal(size=400)
        for _ in range(4):
            a = np.maximum(rng.normal(size=(400, 400)) * plain["std"] @ a, 0)
        seen.append(np.mean(a**2) * 2)  # mean square before the last ReLU
    assert plain["signal_after_layers"] == pytest.approx(1 / 16) and np.mean(seen) == pytest.approx(
        1 / 8, rel=0.1
    )
    assert "groups" in bad("weight_init", inputs=10, outputs=10, groups=3)


# ---------------------------------------------------------------- convolutions


def _conv(x: np.ndarray, k: np.ndarray, s: int, pad: int, d: int) -> np.ndarray:
    big = np.pad(x, pad)
    out = {}
    for i in range(big.shape[0]):
        for j in range(big.shape[1]):
            cells = [
                (i + a * d, j + b * d, k[a, b])
                for a in range(k.shape[0])
                for b in range(k.shape[1])
            ]
            if (
                i % s == 0
                and j % s == 0
                and max(c[0] for c in cells) < big.shape[0]
                and max(c[1] for c in cells) < big.shape[1]
            ):
                out[i // s, j // s] = sum(big[a, b] * v for a, b, v in cells)
    n, m = max(i for i, _ in out) + 1, max(j for _, j in out) + 1
    return np.array([[out[i, j] for j in range(m)] for i in range(n)])


@pytest.mark.parametrize(("s", "pad", "d"), [(1, 0, 1), (2, 1, 1), (1, 2, 2), (3, 2, 2)])
def test_convolution_window_by_window(s: int, pad: int, d: int) -> None:
    rng = np.random.default_rng(1)
    x, k = rng.integers(-5, 6, (9, 7)).astype(float), rng.integers(-3, 4, (3, 2)).astype(float)
    want = _conv(x, k, s, pad, d)
    r = run("convolve_2d", image=x.tolist(), kernel=k.tolist(), stride=s, padding=pad, dilation=d)
    assert r["output"] == want.tolist() and (r["rows"], r["columns"]) == want.shape
    stack = run(
        "convolution_stack",
        size=9,
        channels=1,
        layers=[{"kernel": 3, "stride": s, "padding": pad, "dilation": d, "channels": 1}],
    )
    assert stack["size"] == [want.shape[0]]


def test_pools() -> None:
    x = [[1, 2, 3, 4], [5, 6, 7, 8], [-9, -1, -3, -2], [-4, -8, -6, -5]]
    assert run("convolve_2d", image=x, pool="max")["output"] == [[6, 8], [-1, -2]]
    mean = run("convolve_2d", image=x, pool="mean", stride=1, pool_size=3)["output"]
    want = [[np.mean([row[j : j + 3] for row in x[i : i + 3]]) for j in (0, 1)] for i in (0, 1)]
    assert np.allclose(mean, want)
    assert run("convolve_2d", image=x, pool="max", padding=1, pool_size=3, stride=2)["output"] == [
        [6, 8],
        [6, 8],
    ]
    assert "larger" in bad("convolve_2d", image=x, kernel=[[1] * 5])


def test_survivors_of_the_first_mutations() -> None:
    # padding never wins over negative numbers
    assert run("convolve_2d", image=[[-3, -2], [-5, -4]], pool="max", padding=1)["output"] == [
        [-3, -2],
        [-5, -4],
    ]
    # a class that is only predicted, never true, has no recall to average
    r = run("classification_scores", truth=["a", "a", "b", "b"], predicted=["a", "c", "b", "b"])
    assert r["balanced_accuracy"] == 0.75 and r["macro_recall"] == 0.5
    at = run("roc_curve", scores=[0.2, 0.5, 0.9], labels=[0, 1, 1], threshold=0.5)["at_threshold"]
    assert at["true_positives"] == 2 and at["true_negatives"] == 1


def test_convolution_stack_of_known_networks() -> None:
    # first layers of ResNet-50: 7x7/2 with 64 channels and no bias, 9,408 weights; 3x3/2 pool: 56 x 56
    r = run("convolution_stack", size=[224, 224], layers=[
        {"kernel": 7, "stride": 2, "padding": 3, "channels": 64, "bias": "no"},
        {"kernel": 3, "stride": 2, "padding": 1, "kind": "pool"}])  # fmt: skip
    assert (
        r["parameters"] == 9408
        and r["size"] == [56, 56]
        and r["channels"] == 64
        and r["multiplications"] == 9408 * 112 * 112
    )
    assert (
        r["receptive_field"] == 11 and r["by_layer"][1]["step"] == 4 and r["values"] == 56 * 56 * 64
    )
    # receptive field by changing one input at a time
    layers = [
        {"kernel": 3, "stride": 2, "channels": 4},
        {"kernel": 3, "dilation": 2, "channels": 4},
        {"kernel": 2, "kind": "pool"},
    ]

    def net(x: np.ndarray) -> np.ndarray:
        for k, s, d in ((3, 2, 1), (3, 1, 2), (2, 2, 1)):
            x = np.array(
                [x[i : i + d * (k - 1) + 1 : d].sum() for i in range(0, len(x) - d * (k - 1), s)]
            )
        return x

    base = np.zeros(60)
    hit = [i for i in range(60) if net(base + np.eye(60)[i])[0] != 0]
    f = run("convolution_stack", size=60, channels=1, layers=layers)
    assert f["receptive_field"] == max(hit) + 1 and f["size"] == [len(net(base))]
    assert f["parameters"] == (3 * 1 * 4 + 4) + (3 * 4 * 4 + 4)
    g = run(
        "convolution_stack",
        size=[8, 8, 8],
        channels=8,
        layers=[{"kernel": 3, "groups": 8, "channels": 16, "padding": 1}],
    )
    assert g["parameters"] == 27 * 16 + 16 and g["multiplications"] == 27 * 16 * 512
    t = run(
        "convolution_stack",
        size=14,
        channels=8,
        layers=[{"kernel": 4, "stride": 2, "padding": 1, "channels": 4, "kind": "transposed"}],
    )
    assert (
        t["size"] == [28]
        and t["multiplications"] == 4 * 8 * 4 * 14
        and t["receptive_field"] is None
    )
    assert "larger" in bad("convolution_stack", size=2, layers=[{"kernel": 3, "channels": 1}])
    assert "unknown" in bad("convolution_stack", size=2, layers=[{"kernel": 1, "filters": 1}])
    assert "divide" in bad(
        "convolution_stack", size=2, layers=[{"kernel": 1, "channels": 4, "groups": 2}]
    )


# ---------------------------------------------------------------- recurrent_cell


@pytest.mark.parametrize("kind", ["lstm", "gru", "rnn"])
def test_recurrent_number_by_number(kind: str) -> None:
    n, m, gates = 2, 3, {"lstm": 4, "gru": 3, "rnn": 1}[kind]
    rng = np.random.default_rng(7)
    w, u, b = (
        rng.normal(size=(gates * n, m)),
        rng.normal(size=(gates * n, n)),
        rng.normal(size=gates * n),
    )
    x, h, c = rng.normal(size=(4, m)), [0.1, -0.2], [0.3, 0.5]
    r = run(
        "recurrent_cell",
        kind=kind,
        inputs=x.tolist(),
        hidden=h,
        cell=c,
        input_weights=w.tolist(),
        hidden_weights=u.tolist(),
        bias=b.tolist(),
    )
    sig = F["sigmoid"]
    for v in x:
        a = [sum(w[q][j] * v[j] for j in range(m)) + b[q] for q in range(gates * n)]
        e = [sum(u[q][j] * h[j] for j in range(n)) for q in range(gates * n)]
        z = [s + t for s, t in zip(a, e, strict=True)]
        if kind == "lstm":
            c = [sig(z[n + i]) * c[i] + sig(z[i]) * math.tanh(z[2 * n + i]) for i in range(n)]
            h = [sig(z[3 * n + i]) * math.tanh(c[i]) for i in range(n)]
        elif kind == "gru":
            new = [math.tanh(a[2 * n + i] + sig(z[i]) * e[2 * n + i]) for i in range(n)]
            h = [(1 - sig(z[n + i])) * new[i] + sig(z[n + i]) * h[i] for i in range(n)]
        else:
            h = [math.tanh(t) for t in z]
    assert (
        r["hidden"] == pytest.approx(h)
        and r["outputs"][-1] == r["hidden"]
        and len(r["outputs"]) == 4
    )
    assert r.get("cell") == (pytest.approx(c) if kind == "lstm" else None)


def test_recurrent_parameters() -> None:
    # PyTorch: 4 (h i + h h + 2 h)
    r = run("recurrent_cell", input_size=100, hidden_size=256, layers=2, both_ways="yes")
    one = 2 * 4 * (256 * 100 + 256 * 256 + 512)
    assert (
        r["first_layer"] == one
        and r["parameters"] == one + 2 * 4 * (256 * 512 + 256 * 256 + 512)
        and r["output_size"] == 512
    )
    assert run("recurrent_cell", kind="gru", input_size=10, hidden_size=20)["parameters"] == 3 * (
        200 + 400 + 40
    )
    assert "4 blocks" in bad(
        "recurrent_cell", inputs=[[1]], input_weights=[[1]] * 3, hidden_weights=[[1]] * 3
    )
    assert "as many rows" in bad(
        "recurrent_cell", kind="rnn", inputs=[[1]], input_weights=[[1]], hidden_weights=[[1], [2]]
    )


# ---------------------------------------------------------------- classification_scores and roc_curve


def test_classes_by_counting() -> None:
    rng = np.random.default_rng(3)
    y, z = [str(v) for v in rng.integers(0, 3, 60)], [str(v) for v in rng.integers(0, 3, 60)]
    z = [a if k % 2 else b for k, (a, b) in enumerate(zip(y, z, strict=True))]
    r = run("classification_scores", truth=y, predicted=z)
    f1 = {}
    for c in "012":
        tp = sum(a == b == c for a, b in zip(y, z, strict=True))
        p, q = tp / z.count(c), tp / y.count(c)
        f1[c] = 2 * p * q / (p + q)
        assert r["by_class"][c] == pytest.approx(
            {"precision": p, "recall": q, "f": f1[c], "examples": y.count(c)}
        )
    assert r["macro_f"] == pytest.approx(sum(f1.values()) / 3) and r["weighted_f"] == pytest.approx(
        sum(f1[c] * y.count(c) for c in "012") / 60
    )
    assert r["accuracy"] == sum(a == b for a, b in zip(y, z, strict=True)) / 60
    one = np.array([[a == c for c in "012"] for a in y], float)
    two = np.array([[a == c for c in "012"] for a in z], float)
    cov = lambda u, v: ((u - u.mean(0)) * (v - v.mean(0))).sum()  # noqa: E731
    assert r["matthews"] == pytest.approx(cov(one, two) / math.sqrt(cov(one, one) * cov(two, two)))
    b = run("classification_scores", table=[[90, 10], [5, 0]], beta=2)
    assert (
        b["balanced_accuracy"] == 0.45
        and b["macro_recall"] == 0.45
        and b["macro_precision"] == pytest.approx(90 / 95 / 2)
    )
    assert b["by_class"]["1"]["f"] == pytest.approx(5 * (90 / 95) * 0.9 / (4 * 90 / 95 + 0.9))
    assert "never predicted" in warned("classification_scores", table=[[5, 0], [5, 0]])
    assert run("classification_scores", table=[[5, 0], [5, 0]])["matthews"] is None
    assert "square" in bad("classification_scores", table=[[1, 2]])


def test_roc_by_pairs() -> None:
    rng = np.random.default_rng(5)
    y = rng.integers(0, 2, 50)
    s = np.round(rng.normal(size=50) + y, 1)  # with equal scores
    r = run("roc_curve", scores=s.tolist(), labels=y.tolist(), threshold=0.5)
    pairs = [(a > b) + (a == b) / 2 for a in s[y == 1] for b in s[y == 0]]
    assert r["auc"] == pytest.approx(np.mean(pairs))
    ap, before, best = 0.0, 0.0, (-1.0, 0.0)
    for c in sorted(set(s), reverse=True):
        tpr, fpr = np.mean(s[y == 1] >= c), np.mean(s[y == 0] >= c)
        ap += (tpr - before) * np.mean(y[s >= c])
        before = tpr
        best = max(best, (tpr - fpr, c))
        assert [c, pytest.approx(fpr), pytest.approx(tpr)] in r["points"]
    assert r["average_precision"] == pytest.approx(ap)
    assert r["best_true_positive_rate"] - r["best_false_positive_rate"] == pytest.approx(best[0])
    t = r["at_threshold"]
    assert t["true_positives"] == sum((s >= 0.5) & (y == 1)) and t["false_positives"] == sum(
        (s >= 0.5) & (y == 0)
    )
    assert t["false_negatives"] == sum((s < 0.5) & (y == 1)) and t["true_negatives"] == sum(
        (s < 0.5) & (y == 0)
    )
    assert run("roc_curve", scores=[1, 2, 3], labels=[0, 1, 1])["best_threshold"] == 2
    assert "Both classes" in bad("roc_curve", scores=[1, 2], labels=[1, 1])


# ---------------------------------------------------------------- diffusion


def test_noise_schedules() -> None:
    # DDPM: 1000 steps from 1e-4 to 0.02 leave almost no signal
    r = run("diffusion_schedule", at=[1, 500, 1000])
    bar, bars = 1.0, []
    for t in range(1000):
        bar *= 1 - (1e-4 + (0.02 - 1e-4) * t / 999)
        bars.append(bar)
    assert r["alpha_bar"] == pytest.approx([bars[0], bars[499], bars[999]]) and r["beta"][
        2
    ] == pytest.approx(0.02)
    assert r["signal"][1] == pytest.approx(math.sqrt(bars[499])) and r["noise"][1] == pytest.approx(
        math.sqrt(1 - bars[499])
    )
    assert r["equal_step"] == next(i for i, b in enumerate(bars, 1) if b <= 0.5) and r[
        "last_signal"
    ] == pytest.approx(math.sqrt(bars[-1]))
    assert r["snr_db"][1] == pytest.approx(10 * math.log10(bars[499] / (1 - bars[499])))
    s = run(
        "diffusion_schedule",
        kind="scaled_linear",
        steps=3,
        beta_start=0.01,
        beta_end=0.09,
        at=[1, 2, 3],
    )
    assert s["beta"] == pytest.approx([0.01, 0.04, 0.09])
    c = run("diffusion_schedule", kind="cosine", steps=100, at=[30, 100])
    f = [math.cos((t / 100 + 0.008) / 1.008 * math.pi / 2) ** 2 for t in (0, 30)]
    assert c["alpha_bar"][0] == pytest.approx(f[1] / f[0]) and c["beta"][1] == pytest.approx(0.999)
    w = run("diffusion_schedule", kind="flow", steps=10, at=[5, 10], shift=3)
    assert (
        w["noise"] == pytest.approx([0.75, 1])
        and w["signal"] == pytest.approx([0.25, 0])
        and w["snr_db"][1] is None
    )
    assert run("diffusion_schedule", kind="flow", steps=10)["equal_step"] == 5
    assert "flow" in bad("diffusion_schedule", shift=3)
    assert "steps from 1" in bad("diffusion_schedule", steps=10, at=[11])


def test_step_of_ddpm() -> None:
    """Eta 1 is the posterior of the paper: mean of eq. 7 and 11, variance of eq. 7."""
    beta, before = 0.05, 0.6
    a = before * (1 - beta)
    x, e = [0.8, -1.2], [0.3, 0.5]
    r = run("diffusion_step", sample=x, prediction=e, alpha_bar=a, alpha_bar_next=before, eta=1)
    clean = [(v - math.sqrt(1 - a) * n) / math.sqrt(a) for v, n in zip(x, e, strict=True)]
    eq7 = [
        math.sqrt(before) * beta / (1 - a) * c + math.sqrt(1 - beta) * (1 - before) / (1 - a) * v
        for c, v in zip(clean, x, strict=True)
    ]
    eq11 = [
        (v - beta / math.sqrt(1 - a) * n) / math.sqrt(1 - beta) for v, n in zip(x, e, strict=True)
    ]
    assert r["next"] == pytest.approx(eq7) and r["next"] == pytest.approx(eq11)
    assert r["clean"] == pytest.approx(clean)
    assert r["added_noise"] == pytest.approx(math.sqrt((1 - before) / (1 - a) * beta))
    z = run(
        "diffusion_step",
        sample=x,
        prediction=e,
        alpha_bar=a,
        alpha_bar_next=before,
        eta=1,
        noise=[1, -1],
    )
    assert z["next"] == pytest.approx([eq7[0] + r["added_noise"], eq7[1] - r["added_noise"]])
    assert "is its mean" in warned(
        "diffusion_step", sample=x, prediction=e, alpha_bar=a, alpha_bar_next=before, eta=1
    )


def test_the_same_step_from_every_prediction() -> None:
    x0, eps, a, b = np.array([1.0, -0.5]), np.array([0.2, 1.1]), 0.3, 0.7
    x = math.sqrt(a) * x0 + math.sqrt(1 - a) * eps
    want = math.sqrt(b) * x0 + math.sqrt(1 - b) * eps  # DDIM
    for kind, e in (
        ("noise", eps),
        ("clean", x0),
        ("velocity", math.sqrt(a) * eps - math.sqrt(1 - a) * x0),
    ):
        r = run(
            "diffusion_step",
            sample=x.tolist(),
            prediction=e.tolist(),
            predicts=kind,
            alpha_bar=a,
            alpha_bar_next=b,
        )
        assert (
            r["next"] == pytest.approx(want.tolist())
            and r["clean"] == pytest.approx(x0.tolist())
            and r["noise"] == pytest.approx(eps.tolist())
        )
    end = run("diffusion_step", sample=x.tolist(), prediction=eps.tolist(), alpha_bar=a)
    assert end["next"] == pytest.approx(x0.tolist())
    s = 0.6
    y = (1 - s) * x0 + s * eps
    f = run(
        "diffusion_step",
        method="flow",
        sample=y.tolist(),
        prediction=(eps - x0).tolist(),
        sigma=s,
        sigma_next=0.2,
    )
    assert f["next"] == pytest.approx((0.8 * x0 + 0.2 * eps).tolist()) and f[
        "clean"
    ] == pytest.approx(x0.tolist())
    g = run(
        "diffusion_step",
        sample=[0],
        prediction=[1.0],
        unconditional=[0.5],
        guidance=7.5,
        alpha_bar=a,
    )
    assert g["guided_prediction"] == [0.5 + 7.5 * 0.5]
    assert "guidance needs" in bad(
        "diffusion_step", sample=[0], prediction=[1], guidance=2, alpha_bar=a
    )
    assert "above params.alpha_bar" in bad(
        "diffusion_step", sample=[0], prediction=[1], alpha_bar=0.5, alpha_bar_next=0.4
    )
    assert "below sigma" in bad(
        "diffusion_step", method="flow", sample=[0], prediction=[1], sigma=0.5, sigma_next=0.6
    )
    assert "eta is too large" in bad(
        "diffusion_step", sample=[0], prediction=[1], alpha_bar=0.3, alpha_bar_next=0.5, eta=3
    )


# ---------------------------------------------------------------- vae_loss


def test_vae() -> None:
    m, v = [0.5, 0.0], [-1.0, 0.0]
    s = math.exp(-0.5)

    def term(x: float) -> float:
        q = math.exp(-((x - 0.5) ** 2) / 2 / s**2) / s / math.sqrt(2 * math.pi)
        return q * (-((x - 0.5) ** 2) / 2 / s**2 - math.log(s) + x * x / 2)

    r = run(
        "vae_loss", mean=m, log_variance=v, input=[1, 0], output=[0.8, 0.1], beta=4, noise=[2, -1]
    )
    assert (
        r["kl_by_dimension"] == pytest.approx([quad(term, -8, 8)[0], 0], abs=1e-9)
        and r["unused_dimensions"] == 1
    )
    assert r["reconstruction"] == pytest.approx((0.04 + 0.01) / 2) and r["loss"] == pytest.approx(
        0.025 + 4 * r["kl"]
    )
    assert r["sample"] == pytest.approx([0.5 + 2 * s, -1])
    b = run(
        "vae_loss",
        mean=m,
        log_variance=v,
        input=[1, 0.5],
        output=[0.8, 0.1],
        reconstruction="binary",
    )
    assert b["reconstruction"] == pytest.approx(
        -math.log(0.8) - 0.5 * math.log(0.1) - 0.5 * math.log(0.9)
    )
    assert "never 0 or 1" in bad(
        "vae_loss", mean=m, log_variance=v, input=[1], output=[1], reconstruction="binary"
    )
    assert "each hidden" in bad("vae_loss", mean=[1], log_variance=v)


# ---------------------------------------------------------------- audio_frames


def test_audio() -> None:
    # Whisper: 30 s at 16 kHz, windows of 25 ms every 10 ms; 3,000 frames (the last one dropped), 1,500 positions
    p = {"duration": 30, "sample_rate": [16, "kHz"], "window": [25, "ms"], "hop": [10, "ms"]}
    r = run("audio_frames", **p, centered="yes", mel_bands=80, reduction=2)
    assert (
        r["samples"] == 480_000
        and r["window_samples"] == 400
        and r["hop_samples"] == 160
        and r["frames"] == 3001
    )
    assert (
        r["frames_per_second"] == 100
        and r["bins"] == 201
        and r["bin_width"] == 40
        and r["tokens"] == 1501
    )
    assert r["mel_values"] == 80 * 3001 and r["bytes"] == 960_000
    starts = range(0, 480_000 - 512 + 1, 160)
    assert run("audio_frames", **p, fft_size=512)["frames"] == len(starts)
    # librosa: 60 Hz = 0.9 mel and 1000 Hz = 15 mel (Slaney); 1000 Hz = 999.99 mel (HTK)
    s = run("audio_frames", **p, mel_bands=1, mel_scale="slaney", low=60, high=[1, "kHz"])
    assert s["mel_centres"] == pytest.approx([7.95 * 200 / 3])
    up = run("audio_frames", **p, mel_bands=3, mel_scale="slaney", low=1000, high=6400)[
        "mel_centres"
    ]
    assert up == pytest.approx([1000 * 6.4 ** (k / 4) for k in (1, 2, 3)])
    h = run("audio_frames", **p, mel_bands=1)["mel_centres"][0]
    assert 2595 * math.log10(1 + h / 700) == pytest.approx(2595 * math.log10(1 + 8000 / 700) / 2)
    assert "kHz" in bad("audio_frames", duration=1, sample_rate=16, window=400, hop=160)
    assert '[25, "ms"]' in bad("audio_frames", duration=1, sample_rate=16000, window=25, hop=160)
    assert '[10, "ms"]' in bad("audio_frames", duration=1, sample_rate=16000, window=400, hop=10)
    assert "shorter" in bad("audio_frames", duration=0.01, sample_rate=16000, window=400, hop=160)
    assert "at least the window" in bad(
        "audio_frames", duration=1, sample_rate=16000, window=400, hop=160, fft_size=256
    )
    assert "below params.high" in bad("audio_frames", **p, mel_bands=10, high=9000)
