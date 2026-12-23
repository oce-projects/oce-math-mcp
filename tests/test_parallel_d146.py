"""Several cards together, level 33 (D146).

Expected values come from published examples or from methods independent of the code's formulas:
- collectives: the algorithms run message by message, with the blocks each card holds;
- pipelines: every batch moved through the stages; layers: every way to cut them; experts: every choice of k among E;
- a split with full memories: a bisection on the time.
"""

from __future__ import annotations

import itertools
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


def gb(values: list[float], unit: str = "GB") -> list:
    return [[v, unit] for v in values]


def test_drawer_and_level_33() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "multi_gpu")
    assert d.parent == "eng_calc" and len(d.ops) == 8
    assert next(x for x in levels.LEVELS if x.number == 33).tools == ("multi_gpu",)


# ---------------------------------------------------------------- parallel_speedup


def test_laws_and_their_inverse() -> None:
    # a program with 5 % of serial work never goes above 20 times (Wikipedia, Amdahl's law)
    r = run("parallel_speedup", cards=4096, serial_fraction=0.05)
    assert r["largest_speedup"] == 20 and r["speedup"] == pytest.approx(1 / (0.05 + 0.95 / 4096))
    g = run("parallel_speedup", cards=64, serial_fraction=0.1, law="gustafson")
    assert g["speedup"] == pytest.approx(0.1 + 64 * 0.9) and g["efficiency"] == pytest.approx(
        g["speedup"] / 64
    )
    back = run(
        "parallel_speedup",
        cards=8,
        measured_speedup=run("parallel_speedup", cards=8, serial_fraction=0.07)["speedup"],
    )
    assert back["serial_fraction"] == pytest.approx(0.07)
    o = run("parallel_speedup", cards=2, serial_fraction=0, overhead=0.1)
    assert o["speedup"] == pytest.approx(1 / 0.6) and o["largest_speedup"] == pytest.approx(10)
    assert run("parallel_speedup", cards=2, serial_fraction=0)["largest_speedup"] is None
    assert "More than one time" in warned("parallel_speedup", cards=2, measured_speedup=2.4)
    assert run("parallel_speedup", cards=2, measured_speedup=2.4)["serial_fraction"] == 0
    assert "slower than one" in bad("parallel_speedup", cards=2, measured_speedup=0.8)
    assert "2 cards" in bad("parallel_speedup", cards=1, measured_speedup=1)
    assert "between 0 and 1" in bad("parallel_speedup", cards=2, serial_fraction=5)


# ---------------------------------------------------------------- collective_time


def _ring_all_reduce(c: int) -> tuple[int, float, float]:
    """Steps, share of the data sent and added by a card, on real arrays of c blocks."""
    data = np.arange(c * c, dtype=float).reshape(c, c)  # data[card, block]
    want, steps, sent, added = data.sum(axis=0), 0, 0, 0
    for phase in range(2):
        for s in range(c - 1):
            send = [((i - s + phase) % c, data[i, (i - s + phase) % c]) for i in range(c)]
            for i in range(c):
                block, value = send[(i - 1) % c]
                data[i, block] = value if phase else data[i, block] + value
            steps, sent, added = steps + 1, sent + 1, added + (1 - phase)
    assert (data == want).all()
    return steps, sent / c, added / c


def _recursive_all_reduce(c: int) -> tuple[int, float, float]:
    data = np.arange(c, dtype=float)
    steps, d = 0, 1
    while d < c:
        data = np.array([data[i] + data[i ^ d] for i in range(c)])
        d, steps = 2 * d, steps + 1
    assert (data == c * (c - 1) / 2).all()
    return steps, steps, steps


def _halving_doubling(c: int) -> tuple[int, float, float]:
    data = np.arange(c * c, dtype=float).reshape(c, c)
    want, steps, sent, added = data.sum(axis=0), 0, 0, 0
    own = [set(range(c)) for _ in range(c)]
    d = c // 2
    while d:  # halve: keep the half of the blocks on your side
        old = data.copy()
        for i in range(c):
            own[i] = {b for b in own[i] if (b & d) == (i & d)}
            for b in own[i]:
                data[i, b] += old[i ^ d, b]
        steps, sent, added, d = steps + 1, sent + len(own[0]), added + len(own[0]), d // 2
    d = 1
    while d < c:
        sent += len(own[0])
        old, held = data.copy(), [set(o) for o in own]
        for i in range(c):
            for b in held[i ^ d]:
                data[i, b] = old[i ^ d, b]
            own[i] |= held[i ^ d]
        steps, d = steps + 1, 2 * d
    assert (data == want).all()
    return steps, sent / c, added / c


@pytest.mark.parametrize("c", [2, 3, 4, 5, 8, 16])
def test_all_reduce_message_by_message(c: int) -> None:
    p = {"collective": "all_reduce", "size": [100, "MB"], "cards": c, "bandwidth": [10, "GB/s"], "latency": [5, "us"],
         "reduce_rate": [50, "GB/s"]}  # fmt: skip
    ways = {"ring": _ring_all_reduce(c)}
    if c in (2, 4, 8, 16):
        ways |= {
            "recursive_doubling": _recursive_all_reduce(c),
            "halving_doubling": _halving_doubling(c),
        }
    want = {k: st * 5e-6 + se * 0.01 + ad * 0.002 for k, (st, se, ad) in ways.items()}
    r = run("collective_time", **p)
    assert r["time_by_algorithm"] == pytest.approx(want)
    assert r["time"] == pytest.approx(min(want.values()))
    for k, (st, se, _) in ways.items():
        one = run("collective_time", **p, algorithm=k)
        assert one["steps"] == st and one["bytes_sent_by_a_card"] == pytest.approx(se * 1e8)
        assert (
            one["latency_part"] == pytest.approx(st * 5e-6, rel=1e-9, abs=0)
            and one["algorithm"] == k
        )


def test_other_collectives() -> None:
    p = {"size": [80, "MB"], "bandwidth": [8, "GB/s"], "latency": [1, "ms"], "cards": 8}
    # every card has 1/8 and passes on 7 blocks; sums are not needed
    gather = run("collective_time", collective="all_gather", **p, reduce_rate=[1, "GB/s"])[
        "time_by_algorithm"
    ]
    assert gather == pytest.approx(
        {"ring": 7e-3 + 0.01 * 7 / 8, "recursive_doubling": 3e-3 + 0.01 * 7 / 8}
    )
    scatter = run("collective_time", collective="reduce_scatter", **p, reduce_rate=[8, "GB/s"])[
        "time_by_algorithm"
    ]
    assert scatter == pytest.approx(
        {"ring": 7e-3 + 0.02 * 7 / 8, "halving_doubling": 3e-3 + 0.02 * 7 / 8}
    )
    cast = run("collective_time", collective="broadcast", **p)["time_by_algorithm"]
    assert cast == pytest.approx({"tree": 3 * (1e-3 + 0.01), "scatter_ring": 10e-3 + 0.02 * 7 / 8})
    assert run("collective_time", collective="broadcast", **(p | {"cards": 5}))[
        "time_by_algorithm"
    ]["tree"] == pytest.approx(0.033)
    assert run("collective_time", collective="all_to_all", **p)["time"] == pytest.approx(
        7e-3 + 0.01 * 7 / 8
    )
    assert "recursive" not in str(
        run("collective_time", collective="all_gather", **(p | {"cards": 6}))
    )
    assert "cards" in bad("collective_time", collective="all_gather", **(p | {"cards": 1}))


# ---------------------------------------------------------------- tensor_parallel


def test_layers_split_over_cards() -> None:
    # 32 layers, 2 exchanges of 1 MB, 4 cards, 10 GB/s, 10 us: each 3 steps and 3/4 of the bytes
    p = {
        "step_time": [40, "ms"],
        "layers": 32,
        "exchange_bytes": [1, "MB"],
        "cards": 4,
        "bandwidth": [10, "GB/s"],
        "latency": [10, "us"],
    }
    talk = 64 * (3 * 10e-6 + 0.75e6 / 10e9)
    r = run("tensor_parallel", **p)
    assert r["exchange_time"] == pytest.approx(talk) and r["work_time"] == pytest.approx(0.01)
    assert r["step_time"] == pytest.approx(0.01 + talk) and r["speedup"] == pytest.approx(
        0.04 / (0.01 + talk)
    )
    assert r["efficiency"] == pytest.approx(r["speedup"] / 4) and r[
        "exchange_share"
    ] == pytest.approx(talk / (0.01 + talk))
    s = run("tensor_parallel", **p, serial_fraction=0.2, overlap=0.5, exchanges=1)
    assert s["work_time"] == pytest.approx(0.04 * 0.4) and s["step_time"] == pytest.approx(
        0.016 + talk / 4
    )
    one = run("tensor_parallel", **(p | {"cards": 1}))
    assert one["speedup"] == 1 and one["exchange_time"] == 0
    assert "Slower" in warned("tensor_parallel", **(p | {"exchange_bytes": [100, "MB"]}))
    assert not warned("tensor_parallel", **p)
    assert "read in s" in warned("tensor_parallel", **(p | {"step_time": 40}))
    assert "read in s" in warned("pipeline_parallel", stage_times=[10, 20])
    assert not warned("pipeline_parallel", stage_times=[[10, "ms"], 0.02])
    # the exchanges cannot hide behind more work than there is
    full = run("tensor_parallel", **(p | {"exchange_bytes": [100, "MB"]}), overlap=1)
    assert full["step_time"] == pytest.approx(full["exchange_time"])


# ---------------------------------------------------------------- pipeline_parallel


@pytest.mark.parametrize("stages", [[10], [10, 10, 10], [5, 20, 10], [30, 5, 5, 25]])
@pytest.mark.parametrize("m", [1, 2, 7])
def test_pipeline_batch_by_batch(stages: list[float], m: int) -> None:
    move, free, done = 2.0, [0.0] * len(stages), []
    for _ in range(m):
        t = 0.0
        for i, s in enumerate(stages):
            t = max(t + (move if i else 0), free[i]) + s
            free[i] = t
        done.append(t)
    r = run(
        "pipeline_parallel", stage_times=gb(stages, "ms"), batches=m, transfer_time=[move, "ms"]
    )
    assert r["total_time"] == pytest.approx(done[-1] / 1e3) and r["first_result"] == pytest.approx(
        done[0] / 1e3
    )
    if m > 1:
        assert r["time_between_results"] == pytest.approx((done[-1] - done[-2]) / 1e3)
    assert r["busy_fraction"] == pytest.approx(m * sum(stages) / done[-1] / len(stages))
    assert r["speedup"] == pytest.approx(m * sum(stages) / done[-1])
    assert r["best_speedup"] == pytest.approx(sum(stages) / max(stages))
    assert r["slowest_stage"] == stages.index(max(stages)) + 1


# ---------------------------------------------------------------- split_layers


@pytest.mark.parametrize("seed", range(40))
def test_best_split_of_layers_by_brute_force(seed: int) -> None:
    rng = np.random.default_rng(seed)
    sizes = [int(v) for v in rng.integers(1, 9, 8)]
    room = [int(v) for v in rng.integers(8, 26, 3)]
    speeds = [float(v) for v in rng.integers(1, 5, 3)]
    work = [float(v) for v in rng.integers(1, 9, 8)]
    best = None
    for a, b in itertools.combinations_with_replacement(range(9), 2):
        parts = [slice(0, a), slice(a, b), slice(b, 8)]
        if all(sum(sizes[q]) <= r for q, r in zip(parts, room, strict=True)):
            t = [sum(work[q]) / v for q, v in zip(parts, speeds, strict=True)]
            key = (max(t), sum(t))
            best = key if best is None or key < best else best
    p = {"layer_sizes": gb(sizes), "memories": gb(room), "speeds": speeds, "layer_times": work}
    if best is None:
        assert "do not fit" in bad("split_layers", **p)
        return
    r = run("split_layers", **p)
    assert max(r["relative_times"]) == pytest.approx(best[0]) and sum(
        r["relative_times"]
    ) == pytest.approx(best[1])
    ends = np.cumsum([0, *r["layers_by_card"]])
    assert ends[-1] == 8
    for g in range(3):
        used = sum(sizes[ends[g] : ends[g + 1]])
        assert r["bytes_by_card"][g] == pytest.approx(used * 1e9) and r["free_by_card"][
            g
        ] == pytest.approx((room[g] - used) * 1e9)
        assert used <= room[g] and r["first_layer_by_card"][g] == (
            ends[g] + 1 if ends[g + 1] > ends[g] else None
        )
        assert r["relative_times"][g] == pytest.approx(sum(work[ends[g] : ends[g + 1]]) / speeds[g])
    assert r["relative_times"][r["slowest_card"] - 1] == max(r["relative_times"])
    assert r["balance"] == pytest.approx(sum(r["relative_times"]) / 3 / max(r["relative_times"]))


def test_split_inputs() -> None:
    p = {"layer_sizes": gb([1, 1, 1, 1]), "memories": gb([4, 4])}
    assert run("split_layers", **p)["layers_by_card"] == [2, 2]
    assert "each card" in bad("split_layers", **p, speeds=[1])
    assert "each layer" in bad("split_layers", **p, layer_times=[1])


# ---------------------------------------------------------------- proportional_split


@pytest.mark.parametrize(
    "room", [None, [24, 24, 6], [5, 24, 9], [10, 24, 20], [10, 11, 30], [16, 16, 8]]
)
def test_split_so_that_all_end_together(room: list[float] | None) -> None:
    speeds, size = [346, 173, 77], 40
    lo, hi = 0.0, 10.0
    for _ in range(100):  # the time in which the cards read `size`, each up to its memory
        t = (lo + hi) / 2
        done = sum(min(v * t, r) for v, r in zip(speeds, room or [1e9] * 3, strict=True))
        lo, hi = (t, hi) if done < size else (lo, t)
    extra = {} if room is None else {"memories": gb(room)}
    if room is None or sum(room) >= size:
        r = run("proportional_split", size=[size, "GB"], speeds=gb(speeds, "GB/s"), **extra)
        assert r["time"] == pytest.approx(hi) and sum(r["bytes_by_card"]) == pytest.approx(40e9)
        want = [min(v * hi, q) * 1e9 for v, q in zip(speeds, room or [1e9] * 3, strict=True)]
        assert r["bytes_by_card"] == pytest.approx(want) and sum(r["fractions"]) == pytest.approx(1)
        assert r["effective_bandwidth"] == pytest.approx(40e9 / hi)
        assert r["time_even_split"] == pytest.approx(40 / 3 / 77)
        assert r["full_cards"] == [
            i + 1 for i in range(3) if room and speeds[i] * hi >= room[i] * (1 - 1e-9)
        ]
    else:
        assert "does not fit" in bad(
            "proportional_split", size=[size, "GB"], speeds=gb(speeds, "GB/s"), **extra
        )


# ---------------------------------------------------------------- expert_balance


@pytest.mark.parametrize(
    ("e", "k", "c"), [(8, 2, 2), (10, 4, 2), (9, 3, 3), (11, 4, 3), (6, 6, 2), (12, 1, 4)]
)
def test_busiest_card_over_every_choice(e: int, k: int, c: int) -> None:
    held = [e // c + (i < e % c) for i in range(c)]
    where = [i for i, h in enumerate(held) for _ in range(h)]
    top = [
        max(np.bincount([where[x] for x in pick])) for pick in itertools.combinations(range(e), k)
    ]
    r = run(
        "expert_balance",
        experts=e,
        used=k,
        cards=c,
        expert_bytes=[2, "MB"],
        layers=40,
        bandwidth=[100, "GB/s"],
    )
    assert r["experts_by_card"] == held and r["busiest_card_mean"] == pytest.approx(np.mean(top))
    assert r["probability_of_busiest"] == pytest.approx(
        {str(m): top.count(m) / len(top) for m in set(top)}
    )
    assert r["speedup"] == pytest.approx(k / np.mean(top)) and r["slowdown"] == pytest.approx(
        np.mean(top) * c / k
    )
    assert r["even_share"] == pytest.approx(k / c)
    assert r["read_time"] == pytest.approx(np.mean(top) * 40 * 2e6 / 100e9)


def test_expert_inputs() -> None:
    assert "at most" in bad("expert_balance", experts=4, used=5, cards=2)
    assert "at most" in bad("expert_balance", experts=4, used=2, cards=5)
    assert "4096" in bad("expert_balance", experts=5000, used=2, cards=5)


# ---------------------------------------------------------------- split_serving


def test_reading_and_writing_on_different_cards() -> None:
    # 3 requests/s: 6,000 tokens/s to read, 900 to write
    p = {"arrival_rate": 3, "prompt": 2000, "output": 300, "read_speed": 4000, "write_speed": 250}
    r = run("split_serving", **p, kv_bytes_per_token=100_000, bandwidth=[1, "GB/s"])
    assert r["read_load"] == 1.5 and r["write_load"] == pytest.approx(3.6)
    assert (r["read_cards"], r["write_cards"]) == (2, 5) and r["cards_if_shared"] == math.ceil(
        5.1 / 0.8
    )
    assert r["read_to_write_ratio"] == pytest.approx(1.5 / 3.6)
    assert r["cache_bytes"] == 2e8 and r["cache_traffic"] == 6e8
    assert r["cache_transfer_time"] == pytest.approx(0.2) and r["link_load"] == pytest.approx(0.6)
    assert run("split_serving", **p, utilisation=0.5)["read_cards"] == 3
    slow = {"kv_bytes_per_token": 100_000, "bandwidth": [0.5, "GB/s"]}
    assert "more than the link" in warned("split_serving", **p, **slow)
