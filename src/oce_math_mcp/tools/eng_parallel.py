"""eng_calc: several cards or computers together, level 33 (D146).

Sources: Amdahl's law, Gustafson's law and the Karp-Flatt metric (Wikipedia, articles of the same names); R. Thakur,
R. Rabenseifner, W. Gropp, Optimization of Collective Communication Operations in MPICH (IJHPCA 19(1), 2005): time of the
collectives with latency alpha and time per byte beta; R. Pope et al., Efficiently Scaling Transformer Inference
(arXiv 2211.05102): exchanges of a layer split over the chips; D. Narayanan et al., Efficient Large-Scale Language Model Training
on GPU Clusters (arXiv 2104.04473): pipeline bubble (p - 1) / m; Y. Zhong et al., DistServe (arXiv 2401.09670): reading and
writing on different cards. Derived here and checked in the tests by brute force, enumeration or simulation: the best contiguous
split of layers, the split in proportion with full memories, the busiest card of a mixture of experts, pipelines with unequal
stages. Bandwidths are those of one direction of one card.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need, one_of, op, qty, seconds_noted, within
from .eng_hardware import _latency, _values
from .eng_llm import _bad, _count, _opt, _seconds


def _share(p: dict[str, Any], key: str, default: float | None = None) -> float:
    v = qty(p, key, None, need=default is None, positive=False, default=default)
    assert v is not None
    if not 0 <= v <= 1:
        raise _bad(f"params.{key} must be between 0 and 1.")
    return v


# ------------------------------------------------------------------ parallel_speedup


@op("parallel_speedup", ("cards", "serial_fraction", "law", "measured_speedup", "overhead"))
def _speedup(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    n = _count(p, "cards")
    law = choice(p, "law", ("amdahl", "gustafson"), "amdahl")
    out: dict[str, Any] = {}
    if one_of(p, ("serial_fraction", "measured_speedup"), "the serial part") == "measured_speedup":
        if n < 2:
            raise _bad("params.measured_speedup needs 2 cards or more.")
        m = need(p, "measured_speedup", None)
        s = (1 / m - 1 / n) / (1 - 1 / n)
        if s < 0:
            ctx.warn(
                "More than one time faster for each card: the parts fit better in memory or cache; no serial part."
            )
            s = 0.0
        if s > 1:
            raise _bad(
                "params.measured_speedup is below 1: the cards together are slower than one."
            )
        law = "amdahl"
    else:
        s = _share(p, "serial_fraction")
    extra = _opt(p, "overhead", None, 0.0)
    if law == "amdahl":
        up = 1 / (s + (1 - s) / n + extra)
        out["largest_speedup"] = 1 / (s + extra) if s + extra else None
    else:
        up = (s + n * (1 - s)) / (1 + extra)
    out = {"serial_fraction": s, "speedup": up, "efficiency": up / n} | out
    ctx.formula = (
        "Amdahl: 1 / (s + (1 - s) / n + overhead); Gustafson, work that grows with the cards: (s + n (1 - s)) / (1 + overhead); "
        "serial part from a measure (Karp-Flatt): (1/S - 1/n) / (1 - 1/n)"
    )
    ctx.formatted = (
        f"{fmt_sig(up, 4)} times as fast with {n} cards, efficiency {fmt_sig(100 * up / n, 4)} %."
    )
    return out


# ------------------------------------------------------------------ collective_time


@op(
    "collective_time",
    ("collective", "algorithm", "size", "cards", "bandwidth", "latency", "reduce_rate"),
)
def _collective(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    what = choice(
        p, "collective", ("all_reduce", "all_gather", "reduce_scatter", "broadcast", "all_to_all")
    )
    n, c = need(p, "size", "data"), _count(p, "cards", lo=2)
    a, b = _latency(p, "latency"), 1 / need(p, "bandwidth", "data_rate")
    r = 1 / need(p, "reduce_rate", "data_rate") if p.get("reduce_rate") is not None else 0.0
    lg, part = math.ceil(math.log2(c)), (c - 1) / c
    power = c == 2**lg
    half = [("halving_doubling", lg, part, part)] if power else []
    table: dict[str, list[tuple[str, int, float, float]]] = {  # steps, bytes sent and bytes added up, in units of n
        "all_reduce": [("ring", 2 * (c - 1), 2 * part, part)]
        + ([("recursive_doubling", lg, lg, lg), ("halving_doubling", 2 * lg, 2 * part, part)] if power else []),
        "all_gather": [("ring", c - 1, part, 0.0)] + ([("recursive_doubling", lg, part, 0.0)] if power else []),
        "reduce_scatter": [("ring", c - 1, part, part), *half],
        "broadcast": [("tree", lg, lg, 0.0), ("scatter_ring", lg + c - 1, 2 * part, 0.0)],
        "all_to_all": [("pairwise", c - 1, part, 0.0)],
    }  # fmt: skip
    rows = {
        k: (st, st * a + sent * n * b + add * n * r, sent * n) for k, st, sent, add in table[what]
    }
    best = min(rows, key=lambda k: rows[k][1])
    name = choice(p, "algorithm", ("best", *rows), "best")
    name = best if name == "best" else name
    steps, t, sent = rows[name]
    ctx.units = {
        "time": "s",
        "bytes_sent_by_a_card": "B",
        "time_by_algorithm": "s",
        "latency_part": "s",
    }
    ctx.formula = (
        "time = steps latency + bytes sent by a card / bandwidth + bytes added up / reduce_rate; size: the "
        "whole result (of a card's data for all_to_all)"
    )
    ctx.formatted = f"{name.replace('_', ' ')}: {_seconds(t)} in {steps} steps."
    return {
        "algorithm": name,
        "time": t,
        "steps": steps,
        "bytes_sent_by_a_card": sent,
        "latency_part": steps * a,
        "time_by_algorithm": {k: v[1] for k, v in rows.items()},
    }


# ------------------------------------------------------------------ tensor_parallel


@op(
    "tensor_parallel",
    ("step_time", "layers", "exchanges", "exchange_bytes", "cards", "bandwidth", "latency", "serial_fraction", "overlap"),
)  # fmt: skip
def _tensor(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    seconds_noted(p, "step_time")
    t1, c = need(p, "step_time", "time"), _count(p, "cards")
    moves = _count(p, "layers") * _count(p, "exchanges", 2)
    part = (c - 1) / c
    data = need(p, "exchange_bytes", "data")
    one = (
        (_latency(p, "latency") * (c - 1) + part * data / need(p, "bandwidth", "data_rate"))
        if c > 1
        else 0.0
    )
    s = _share(p, "serial_fraction", 0.0)
    work, talk = t1 * (s + (1 - s) / c), moves * one
    hidden = min(_share(p, "overlap", 0.0) * talk, work)
    step = work + talk - hidden
    ctx.units = {"step_time": "s", "work_time": "s", "exchange_time": "s"}
    ctx.formula = (
        "work = t1 (s + (1 - s) / n); each exchange is a ring all-gather: (n - 1) latency + (n - 1)/n bytes "
        "/ bandwidth; step = work + "
        "exchanges, less the part done during the work (overlap)"
    )
    ctx.formatted = (
        f"{_seconds(step)} a step, {fmt_sig(t1 / step, 4)} times as fast with {c} cards; exchanges "
        f"{fmt_sig(100 * talk / step, 4)} %."
    )
    if step > t1:
        ctx.warn("Slower than one card: the exchanges cost more than the work saved.")
    return {
        "step_time": step,
        "work_time": work,
        "exchange_time": talk,
        "speedup": t1 / step,
        "efficiency": t1 / step / c,
        "exchange_share": talk / step,
    }


# ------------------------------------------------------------------ pipeline_parallel


@op("pipeline_parallel", ("stage_times", "batches", "transfer_time"))
def _pipeline(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    seconds_noted(p, "stage_times")
    stages, m = _values(p, "stage_times", "time"), _count(p, "batches", 1)
    move = _latency(p, "transfer_time")
    slow, once = max(stages), math.fsum(stages) + move * (len(stages) - 1)
    total = once + (m - 1) * slow
    work = m * math.fsum(stages)
    ctx.units = {"total_time": "s", "first_result": "s", "time_between_results": "s"}
    ctx.formula = (
        "total = sum of the stages + transfers + (batches - 1) slowest stage; busy = work / (cards total); "
        "transfers run beside the work"
    )
    ctx.formatted = (
        f"{_seconds(total)} for {m} batches, one every {_seconds(slow)}; cards busy "
        f"{fmt_sig(100 * work / total / len(stages), 4)} %."
    )
    return {
        "total_time": total,
        "first_result": once,
        "time_between_results": slow,
        "slowest_stage": stages.index(slow) + 1,
        "busy_fraction": work / total / len(stages),
        "speedup": work / total,
        "best_speedup": math.fsum(stages) / slow,
    }


# ------------------------------------------------------------------ split_layers


@op("split_layers", ("layer_sizes", "memories", "speeds", "layer_times"))
def _split(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    sizes, room = _values(p, "layer_sizes", "data"), _values(p, "memories", "data")
    n, c = len(sizes), len(room)
    speeds = _values(p, "speeds", None) if p.get("speeds") is not None else [1.0] * c
    if len(speeds) != c:
        raise _bad("params.speeds: one relative speed for each card in params.memories.")
    work = _values(p, "layer_times", None) if p.get("layer_times") is not None else sizes
    if len(work) != n:
        raise _bad("params.layer_times: one relative time for each layer.")
    csize, cwork = [0.0], [0.0]
    for s, w in zip(sizes, work, strict=True):
        csize.append(csize[-1] + s)
        cwork.append(cwork[-1] + w)
    # best[j]: smallest (time of the slowest card, sum of the times) for the first j layers on the cards seen so far
    worst = (math.inf, math.inf)
    best: list[tuple[float, float]] = [(0.0, 0.0)] + [worst] * n
    cuts: list[list[int]] = []
    for g in range(c):
        new, cut = [worst] * (n + 1), [0] * (n + 1)
        for j in range(n + 1):
            for i in range(j, -1, -1):
                if csize[j] - csize[i] > room[g] * (1 + 1e-12):
                    break
                if best[i][0] == math.inf:
                    continue
                t = (cwork[j] - cwork[i]) / speeds[g]
                cand = (max(best[i][0], t), best[i][1] + t)
                if cand < new[j]:
                    new[j], cut[j] = cand, i
        best = new
        cuts.append(cut)
    if best[n][0] == math.inf:
        raise _bad(
            "The layers do not fit in these cards, in order: more memory, or smaller layers."
        )
    ends, j = [], n
    for cut in reversed(cuts):
        ends.append((cut[j], j))
        j = cut[j]
    ends.reverse()
    used = [csize[b] - csize[a] for a, b in ends]
    times = [(cwork[b] - cwork[a]) / v for (a, b), v in zip(ends, speeds, strict=True)]
    ctx.units = {"bytes_by_card": "B", "free_by_card": "B"}
    ctx.formula = (
        "layers in order, a run of them on each card; the smallest time of the slowest card, then the "
        "smallest sum of the times, within the memories"
    )
    ctx.formatted = "Layers a card: " + ", ".join(str(b - a) for a, b in ends) + "."
    return {
        "layers_by_card": [b - a for a, b in ends],
        "first_layer_by_card": [a + 1 if b > a else None for a, b in ends],
        "bytes_by_card": used,
        "free_by_card": [r - u for r, u in zip(room, used, strict=True)],
        "relative_times": times,
        "slowest_card": times.index(max(times)) + 1,
        "balance": math.fsum(times) / max(times) / c,
    }


# ------------------------------------------------------------------ proportional_split


@op("proportional_split", ("size", "speeds", "memories"))
def _proportional(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    size, speeds = need(p, "size", "data"), _values(p, "speeds", "data_rate")
    room = (
        _values(p, "memories", "data")
        if p.get("memories") is not None
        else [math.inf] * len(speeds)
    )
    if len(room) != len(speeds):
        raise _bad("params.memories: one value for each card in params.speeds.")
    if math.fsum(room) < size:
        raise _bad(f"It does not fit: {size:.6g} bytes in {math.fsum(room):.6g}.")
    # all cards end together, but for the full ones: they fill in order of memory / speed
    share, left, open_ = (
        [0.0] * len(speeds),
        size,
        sorted(range(len(speeds)), key=lambda i: room[i] / speeds[i]),
    )
    while open_:
        t = left / math.fsum(speeds[i] for i in open_)
        i = open_[0]
        if room[i] >= speeds[i] * t:
            for k in open_:
                share[k] = speeds[k] * t
            break
        share[i] = room[i]
        left -= room[i]
        open_.pop(0)
    t = max(s / v for s, v in zip(share, speeds, strict=True))
    even = size / len(speeds) / min(speeds)
    ctx.units = {"bytes_by_card": "B", "time": "s", "time_even_split": "s"}
    ctx.formula = (
        "bytes in proportion to the speed, so that all the cards end together; a card with less room is "
        "filled and the rest goes to the others"
    )
    ctx.formatted = f"{_seconds(t)} a pass; {_seconds(even)} with equal parts."
    return {
        "bytes_by_card": share,
        "fractions": [s / size for s in share],
        "time": t,
        "effective_bandwidth": size / t,
        "time_even_split": even,
        "full_cards": [i + 1 for i, s in enumerate(share) if s >= room[i]],
    }


# ------------------------------------------------------------------ expert_balance


@op("expert_balance", ("experts", "used", "cards", "expert_bytes", "layers", "bandwidth"))
def _experts(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    e, k, c = _count(p, "experts"), _count(p, "used"), _count(p, "cards")
    if k > e or c > e:
        raise _bad("params.used and params.cards must be at most params.experts.")
    if e > 4096 or k > 256:
        raise _bad("At most 4096 experts and 256 used.")
    held = [e // c + (i < e % c) for i in range(c)]
    ways = math.comb(e, k)
    # ways in which no card has more than m of the k experts: product of the polynomials sum_j<=m C(h, j) x^j
    upto = []
    for m in range(k + 1):
        poly = [1]
        for h in held:
            row = [math.comb(h, j) for j in range(min(m, h) + 1)]
            new = [0] * min(k + 1, len(poly) + len(row) - 1)
            for i, a in enumerate(poly):
                for j, b in enumerate(row[: k + 1 - i]):
                    new[i + j] += a * b
            poly = new
        upto.append(poly[k] / ways if len(poly) > k else 0.0)
    mean = math.fsum(1 - v for v in upto[:-1])
    exact = [v - w for v, w in zip(upto, [0.0, *upto[:-1]], strict=True)]
    out: dict[str, Any] = {
        "experts_by_card": held,
        "busiest_card_mean": mean,
        "even_share": k / c,
        "slowdown": mean * c / k,
        "speedup": k / mean,
"probability_of_busiest": {str(m): v for m, v in enumerate(exact) if v > 0},
    }  # fmt: skip
    ctx.formatted = (
        f"The busiest card reads {fmt_sig(mean, 4)} of {k} experts on average, {fmt_sig(k / c, 4)} if even: "
        f"{fmt_sig(k / mean, 4)} times one card."
    )
    if p.get("expert_bytes") is not None:
        t = (
            mean
            * _count(p, "layers", 1)
            * need(p, "expert_bytes", "data")
            / need(p, "bandwidth", "data_rate")
        )
        out["read_time"] = t
        ctx.units = {"read_time": "s"}
    ctx.formula = (
        "k different experts of E at random, whole experts on a card; mean of the largest count, exact; the "
        "cards wait for the busiest in every layer"
    )
    ctx.warn("Real routing is uneven: measure which experts work together to place them better.")
    return out


# ------------------------------------------------------------------ split_serving


@op(
    "split_serving",
    ("arrival_rate", "prompt", "output", "read_speed", "write_speed", "utilisation", "kv_bytes_per_token", "bandwidth"),
)  # fmt: skip
def _serving(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    lam = need(p, "arrival_rate", "frequency")
    prompt, out_n = _count(p, "prompt"), _count(p, "output")
    use = within(p, "utilisation", 0, 1, 0.8)
    read = lam * prompt / need(p, "read_speed", None)
    write = lam * out_n / need(p, "write_speed", None)
    cards = [math.ceil(v / use * (1 - 1e-12)) for v in (read, write)]
    out: dict[str, Any] = {
        "read_load": read,
        "write_load": write,
        "read_cards": cards[0],
        "write_cards": cards[1],
        "read_to_write_ratio": read / write,
        "cards_if_shared": math.ceil((read + write) / use * (1 - 1e-12)),
    }
    if p.get("kv_bytes_per_token") is not None:
        kv = prompt * need(p, "kv_bytes_per_token", None)
        out |= {"cache_bytes": kv, "cache_traffic": lam * kv}
        ctx.units = {"cache_bytes": "B", "cache_traffic": "B/s"}
        if p.get("bandwidth") is not None:
            bw = need(p, "bandwidth", "data_rate")
            out |= {"cache_transfer_time": kv / bw, "link_load": lam * kv / bw}
            ctx.units["cache_transfer_time"] = "s"
            if lam * kv > bw:
                ctx.warn("The caches to move are more than the link carries.")
    ctx.formula = (
        "load = requests/s tokens / (tokens/s of a card, all its sequences together); cards = load / "
        "utilisation, rounded up"
    )
    ctx.formatted = f"{cards[0]} cards to read and {cards[1]} to write."
    return out
