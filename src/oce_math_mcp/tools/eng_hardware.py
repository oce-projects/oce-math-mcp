"""eng_calc: computer hardware, the speeds of memory, processors and links, power and cost, level 31 (D144).

Inputs [value, "unit"]: transfer rates ([2400, "MT/s"], [8, "GT/s"]), clocks ([100, "MHz"]), sizes and data rates as in
eng_llm. Sources: memory bandwidth = clock x transfers per clock x width x interfaces, the same for a front-side bus;
n-th word after [2 CL + (n - 1)] transfer times (Wikipedia, Memory bandwidth, Front-side bus, CAS latency); PCI Express:
2.5, 5, 8, 16, 32, 64, 128 GT/s, line code 8b/10b for 1 and 2, 128b/130b for 3 to 5, flits of 256 bytes with 242 of data for 6
and 7 (Wikipedia, PCI Express), 236 of them for packets (PCI-SIG, PCIe 6.0 webinar Q&A); 5 to 7 double words around the payload of
a packet (Intel AN 708); peak speed = cores x clock x operations per cycle (Wikipedia, FLOPS); roofline (S. Williams,
A. Waterman, D. Patterson, CACM 52(4), 2009); average access time H1 + MR1 (H2 + MR2 (...)) (J. Hennessy, D. Patterson,
Computer Architecture, appendix B); dynamic power C V^2 f (Wikipedia, Processor power dissipation); PUE = facility energy / IT
energy. Little's law: requests in flight = rate x latency. Derived here and checked in the tests by simulation: the time of
a chain of links that pass the data on in chunks. No table of products: their figures are inputs.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, from_text, need, one_of, op, qty, within
from .eng_llm import _bad, _count, _opt, _seconds

_GEN = {1: 2.5, 2: 5.0, 3: 8.0, 4: 16.0, 5: 32.0, 6: 64.0, 7: 128.0}  # PCI Express, GT/s a lane
_CODES = {"none": 1.0, "8b/10b": 0.8, "64b/66b": 64 / 66, "128b/130b": 128 / 130, "242b/256b": 242 / 256}  # fmt: skip


def _clock(p: dict[str, Any], key: str) -> float:
    """A clock; 100 without a unit would be 100 Hz."""
    v = need(p, key, "frequency")
    if v < 1e4:
        raise _bad(f'params.{key} is a clock: write its unit, [{v:g}, "MHz"] or [{v:g}, "GHz"].')
    return v


def _latency(p: dict[str, Any], key: str) -> float:
    """A latency, 0 when missing; 80 without a unit would be 80 s."""
    v = _opt(p, key, "time", 0.0)
    if v >= 0.1 and isinstance(from_text(p[key]), int | float):
        raise _bad(f'params.{key} is a latency: write its unit, [{v:g}, "ns"] or [{v:g}, "us"].')
    return v


def _values(p: dict[str, Any], key: str, kind: str | None, *, positive: bool = True) -> list[float]:
    raw = p.get(key)
    if not isinstance(raw, list) or not 1 <= len(raw) <= 100:
        raise _bad(f"params.{key} must be a list of 1 to 100 values.")
    if kind and len(raw) == 2 and isinstance(raw[1], str) and isinstance(raw[0], int | float):
        raw = [raw]  # one value with its unit
    return [need({key: x}, key, kind, positive=positive) for x in raw]


def _gbs(v: float) -> str:
    return f"{fmt_sig(v / 1e9, 5)} GB/s"


# ------------------------------------------------------------------ memory_bandwidth


@op(
    "memory_bandwidth",
    ("transfer_rate", "clock", "transfers_per_clock", "bus_width", "channels", "efficiency", "cas_latency",
     "burst_length", "size", "measured"),
)  # fmt: skip
def _memory_bw(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if one_of(p, ("transfer_rate", "clock"), "the speed of the bus") == "clock":
        rate = _clock(p, "clock") * _count(p, "transfers_per_clock", 2)
    elif p.get("transfers_per_clock") is not None:
        raise _bad("params.transfers_per_clock goes with clock: transfer_rate already counts it.")
    else:
        rate = need(p, "transfer_rate", "transfer_rate")
    width, channels = _count(p, "bus_width", 64), _count(p, "channels", 1)
    peak = rate * width * channels / 8
    out: dict[str, Any] = {
        "transfer_rate": rate,
        "channel_bandwidth": peak / channels,
        "peak_bandwidth": peak,
        "bandwidth": peak * within(p, "efficiency", 0, 1, 1.0),
    }
    ctx.units = {"transfer_rate": "T/s"} | dict.fromkeys(
        ("channel_bandwidth", "peak_bandwidth", "bandwidth"), "B/s"
    )
    burst = _count(p, "burst_length", 8)
    if p.get("burst_length") is not None:
        out["burst_bytes"] = burst * width / 8
    if p.get("cas_latency") is not None:
        cl = need(p, "cas_latency", None)
        out |= {
            "first_word_latency": 2 * cl / rate,
            "last_word_latency": (2 * cl + burst - 1) / rate,
        }
        ctx.units |= {"first_word_latency": "s", "last_word_latency": "s"}
    if p.get("size") is not None:
        out["read_time"] = need(p, "size", "data") / out["bandwidth"]
        ctx.units["read_time"] = "s"
    if p.get("measured") is not None:
        out["fraction_of_peak"] = need(p, "measured", "data_rate") / peak
        if out["fraction_of_peak"] > 1:
            ctx.warn(
                "The measured rate is above the peak: check width, channels and transfer rate."
            )
    ctx.formula = (
        "bandwidth = transfers/s bus_width channels / 8 (bus_width in bits, of one channel); first word 2 CL / transfers/s "
        "(two transfers per clock)"
    )
    ctx.formatted = f"Peak {_gbs(peak)}, {_gbs(peak / channels)} a channel."
    return out


# ------------------------------------------------------------------ clock_multiplier


@op("clock_multiplier", ("base_clock", "multiplier", "clock", "offset", "new_base_clock"))
def _multiplier(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    base = _clock(p, "base_clock")
    offset = _opt(p, "offset", None, 0.0)
    if one_of(p, ("multiplier", "clock"), "the clock of the core") == "multiplier":
        ratio = need(p, "multiplier", None)
    else:
        ratio = _clock(p, "clock") / base
    if offset >= ratio:
        raise _bad("params.offset must be below the multiplier.")
    f = base * (ratio - offset)
    out = {"multiplier": ratio, "clock": f, "cycle_time": 1 / f}
    ctx.units = {"clock": "Hz", "cycle_time": "s"}
    ctx.formatted = f"{fmt_sig(f / 1e9, 5)} GHz, {fmt_sig(1e9 / f, 4)} ns a cycle"
    if p.get("new_base_clock") is not None:
        new = _clock(p, "new_base_clock")
        out |= {"new_clock": new * (ratio - offset), "gain": new / base - 1}
        ctx.units["new_clock"] = "Hz"
        ctx.formatted += f"; {fmt_sig(out['new_clock'] / 1e9, 5)} GHz with the new base clock"
        ctx.warn("Memory and other buses fed by the same base clock change by the same ratio.")
    ctx.formatted += "."
    ctx.formula = "clock = base_clock (multiplier - offset)"
    return out


# ------------------------------------------------------------------ compute_peak


@op(
    "compute_peak",
    ("cores", "sockets", "clock", "operations_per_cycle", "vector_bits", "data_bits", "vector_units",
     "operations_per_lane", "bandwidth", "intensity", "measured"),
)  # fmt: skip
def _peak(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if one_of(p, ("operations_per_cycle", "vector_bits"), "the operations of a core") == "vector_bits":  # fmt: skip
        vector, data = _count(p, "vector_bits"), _count(p, "data_bits")
        if vector % data:
            raise _bad("params.vector_bits must be a multiple of params.data_bits.")
        per_cycle = float(
            vector // data * _count(p, "vector_units", 1) * _count(p, "operations_per_lane", 2)
        )
    else:
        per_cycle = need(p, "operations_per_cycle", None)
    core = per_cycle * _clock(p, "clock")
    peak = core * _count(p, "cores") * _count(p, "sockets", 1)
    out: dict[str, Any] = {
        "operations_per_cycle": per_cycle,
        "core_peak": core,
        "peak": peak,
    }
    ctx.units = {"core_peak": "FLOPS", "peak": "FLOPS"}
    ctx.formatted = f"Peak {fmt_sig(peak / 1e9, 5)} GFLOPS"
    limit = peak
    if p.get("bandwidth") is not None:
        bw = need(p, "bandwidth", "data_rate")
        out["balance"] = peak / bw
        ctx.units["balance"] = "operations/B"
        if p.get("intensity") is not None:
            limit = min(peak, bw * need(p, "intensity", None))
            out |= {"attainable": limit, "limited_by": "compute" if limit == peak else "memory"}
            ctx.units["attainable"] = "FLOPS"
            ctx.formatted += (
                f", {fmt_sig(limit / 1e9, 5)} attainable, limited by {out['limited_by']}"
            )
    elif p.get("intensity") is not None:
        raise _bad("params.intensity (operations per byte) needs params.bandwidth.")
    if p.get("measured") is not None:
        out["fraction_of_limit"] = need(p, "measured", "compute_rate") / limit
    ctx.formatted += "."
    ctx.formula = (
        "peak = sockets cores clock operations_per_cycle; operations_per_cycle = vector_bits / data_bits vector_units "
        "operations_per_lane (2 for a fused multiply-add); attainable = min(peak, bandwidth intensity)"
    )
    return out


# ------------------------------------------------------------------ cache_access_time


@op("cache_access_time", ("hit_cycles", "miss_rates", "clock", "memory_latency"))
def _amat(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f = _clock(p, "clock")
    hits = _values(p, "hit_cycles", None)
    miss = _values(p, "miss_rates", None, positive=False)
    if len(hits) != len(miss):
        raise _bad("params.hit_cycles and params.miss_rates need one value for each cache level.")
    if not all(0 <= m <= 1 for m in miss):
        raise _bad(
            "params.miss_rates: fractions from 0 to 1, of the accesses that reach that level."
        )
    if p.get("memory_latency") is None:
        raise _bad('Missing params.memory_latency ([80, "ns"]).')
    reach, parts = 1.0, []
    for h, m in zip(hits, miss, strict=True):
        parts.append(reach * h / f)
        reach *= m
    parts.append(reach * _latency(p, "memory_latency"))
    t = math.fsum(parts)
    ctx.units = {"average_time": "s", "time_by_level": "s"}
    ctx.formula = "average = H1 + MR1 (H2 + MR2 (... + MRn memory_latency)); miss rates of each level, not of all accesses"
    ctx.formatted = f"{fmt_sig(t * 1e9, 5)} ns on average, {fmt_sig(t * f, 5)} cycles."
    return {
        "average_time": t,
        "average_cycles": t * f,
        "memory_share_of_accesses": reach,
        "time_by_level": parts,
    }


# ------------------------------------------------------------------ io_rate


def _database(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    """Size of a table with B-tree indexes and the reads of its queries (D188)."""
    rows, row = (
        need(p, "rows", None),
        need(p, "row_size", "data") + 28,
    )  # header and pointer of a row
    page = need(p, "block_size", "data") if p.get("block_size") is not None else 8192.0
    fill = _opt(p, "fill", None, 0.9)
    if not 0 < fill <= 1:
        raise _bad("params.fill is a share up to 1.")
    many = max(1, math.floor((page - 24) / row))
    heap = math.ceil(rows / many)
    entry = (need(p, "key_size", "data") if p.get("key_size") is not None else 8.0) + 12
    fan = max(2, math.floor((page - 40) * fill / entry))
    pages, level, depth = 0, rows, 0
    while True:
        level = math.ceil(level / fan)
        pages, depth = pages + level, depth + 1
        if level <= 1:
            break
    count = _count(p, "indexes", 1)
    out: dict[str, Any] = {
        "table_size": heap * page,
        "index_size": pages * page,
        "total_size": (heap + count * pages) * page,
        "rows_in_a_page": many,
        "index_depth": depth,
        "memory_for_indexes": count * pages * page,
    }
    text = f"Table {fmt_sig(heap * page / 1e9, 4)} GB, each index {fmt_sig(pages * page / 1e9, 4)} GB with {depth} levels"
    ctx.units = {k: "B" for k in ("table_size", "index_size", "total_size", "memory_for_indexes")}
    if p.get("queries") is not None:
        rate = need(p, "queries", "frequency")
        reads = depth + _opt(p, "rows_each", None, 1.0)
        miss = 1 - _opt(p, "cache_hit", None, 0.0)
        if miss < 0:
            raise _bad("params.cache_hit is a share up to 1.")
        out |= {"pages_each_query": reads, "disk_reads_per_second": rate * reads * miss}
        ctx.units["disk_reads_per_second"] = "1/s"
        text += f"; {fmt_sig(rate * reads * miss, 4)} reads of the disk a second"
        if p.get("latency") is not None:
            wait = reads * miss * _latency(p, "latency")
            out |= {"query_time": wait, "connections_busy": rate * wait}
            ctx.units["query_time"] = "s"
    ctx.formula = (
        "rows in a page = (page - 24)/(row + 28); entries in a page = page x fill/(key + 12); depth by "
        "dividing up to the root; reads = depth + rows, x (1 - cache hit); Little's law"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Headers as in PostgreSQL. Dead rows, long texts kept apart and logs come on top: leave as much free space again."
    )
    return out


@op(
    "io_rate",
    (
        "block_size",
        "latency",
        "in_flight",
        "bandwidth_limit",
        "target",
        "size",
        "rows",
        "row_size",
        "key_size",
        "indexes",
        "fill",
        "queries",
        "rows_each",
        "cache_hit",
    ),
)
def _io(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("rows") is not None:
        return _database(p, ctx)
    block, lat = need(p, "block_size", "data"), _latency(p, "latency")
    if not lat:
        raise _bad('Missing params.latency of one request ([100, "us"]).')
    n = _count(p, "in_flight", 1)
    rate = n * block / lat
    out: dict[str, Any] = {}
    if p.get("bandwidth_limit") is not None:
        cap = need(p, "bandwidth_limit", "data_rate")
        out["limited_by"] = "bandwidth" if rate > cap else "latency"
        out["in_flight_to_fill"] = math.ceil(cap * lat / block * (1 - 1e-12))
        rate = min(rate, cap)
    out |= {"requests_per_second": rate / block, "bandwidth": rate}
    ctx.units = {"requests_per_second": "1/s", "bandwidth": "B/s"}
    if p.get("target") is not None:
        out["in_flight_for_target"] = math.ceil(
            need(p, "target", "data_rate") * lat / block * (1 - 1e-12)
        )
    if p.get("size") is not None:
        out["time"] = need(p, "size", "data") / rate
        ctx.units["time"] = "s"
    ctx.formula = "requests/s = in_flight / latency (Little's law), bandwidth = requests/s block_size, up to bandwidth_limit"
    ctx.formatted = f"{fmt_sig(rate / block, 5)} requests/s, {_gbs(rate)}."
    return out


# ------------------------------------------------------------------ pcie_link and serial_link


def _transfer(p: dict[str, Any], ctx: Ctx, out: dict[str, Any], rate: float) -> None:
    """Time of a transfer at `rate`, and the size at which latency and transfer weigh the same."""
    lat = _latency(p, "latency")
    units = dict(ctx.units or {})
    if lat:
        out["half_speed_size"] = lat * rate
        units["half_speed_size"] = "B"
    if p.get("size") is not None:
        size = need(p, "size", "data")
        t = lat + size / rate
        out |= {"time": t, "effective_bandwidth": size / t}
        units |= {"time": "s", "effective_bandwidth": "B/s"}
        ctx.formatted = f"{ctx.formatted or ''}; the transfer takes {_seconds(t)}"
    ctx.units = units
    ctx.formatted = f"{ctx.formatted or ''}. One direction."


@op(
    "pcie_link",
    ("generation", "lanes", "payload_bytes", "overhead_bytes", "efficiency", "latency", "size", "measured"),
)  # fmt: skip
def _pcie(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    gen, lanes = _count(p, "generation"), _count(p, "lanes", 16)
    if gen not in _GEN:
        raise _bad("params.generation: 1 to 7 (PCI Express).")
    if lanes not in (1, 2, 4, 8, 12, 16, 32):
        raise _bad("params.lanes: 1, 2, 4, 8, 12, 16 or 32.")
    raw = _GEN[gen] * 1e9 * lanes / 8
    code = 0.8 if gen < 3 else 128 / 130 if gen < 6 else 242 / 256
    payload = _count(p, "payload_bytes", 256)
    around = _count(p, "overhead_bytes", 24, lo=0)
    share = (236 / 256 if gen > 5 else code) * payload / (payload + around)
    rate = raw * share * within(p, "efficiency", 0, 1, 1.0)
    out: dict[str, Any] = {
        "transfer_rate": _GEN[gen] * 1e9,
        "link_bandwidth": raw * code,
        "payload_bandwidth": rate,
        "payload_share": share,
    }
    ctx.units = {"transfer_rate": "T/s", "link_bandwidth": "B/s", "payload_bandwidth": "B/s"}
    ctx.formatted = (
        f"PCIe {gen} x{lanes}: {_gbs(raw * code)} on the link, at most {_gbs(rate)} of data"
    )
    _transfer(p, ctx, out, rate)
    if p.get("measured") is not None:
        out["fraction_of_link"] = need(p, "measured", "data_rate") / (raw * code)
    ctx.formula = (
        "link = GT/s lanes / 8 line code (8b/10b, 128b/130b, 242 of 256 bytes); data = that x payload / (payload + overhead), "
        "with 236 of 256 bytes for packets in PCIe 6 and 7; time = latency + size / data rate"
    )
    return out


@op(
    "serial_link",
    ("lane_rate", "lanes", "links", "line_code", "payload_bytes", "overhead_bytes", "efficiency", "latency", "size"),
)  # fmt: skip
def _serial(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = need(p, "lane_rate", "transfer_rate") * _count(p, "lanes", 1) * _count(p, "links", 1) / 8
    code = _CODES[choice(p, "line_code", tuple(_CODES), "none")]
    share = code
    if p.get("payload_bytes") is not None:
        payload = _count(p, "payload_bytes")
        share *= payload / (payload + _count(p, "overhead_bytes", lo=0))
    elif p.get("overhead_bytes") is not None:
        raise _bad("params.overhead_bytes needs params.payload_bytes.")
    rate = raw * share * within(p, "efficiency", 0, 1, 1.0)
    out: dict[str, Any] = {
        "raw_bandwidth": raw,
        "link_bandwidth": raw * code,
        "payload_bandwidth": rate,
        "payload_share": share,
    }
    ctx.units = dict.fromkeys(("raw_bandwidth", "link_bandwidth", "payload_bandwidth"), "B/s")
    ctx.formatted = f"{_gbs(raw * code)} on the link, {_gbs(rate)} of data"
    _transfer(p, ctx, out, rate)
    ctx.formula = (
        "data rate = lane_rate lanes links / 8 line code payload / (payload + overhead); "
        "time = latency + size / data rate"
    )
    return out


# ------------------------------------------------------------------ data_path and mixed_memory_speed


@op("data_path", ("size", "bandwidths", "chunk", "latency"))
def _path(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    size, bws = need(p, "size", "data"), _values(p, "bandwidths", "data_rate")
    chunk = min(need(p, "chunk", "data"), size) if p.get("chunk") is not None else size
    n = math.ceil(size / chunk * (1 - 1e-12))
    last = size - (n - 1) * chunk
    full, rest = [chunk / b for b in bws], [last / b for b in bws]
    if n == 1:
        t = math.fsum(rest)
    else:  # longest path: n - 1 equal chunks up to link j, waiting at the slowest so far, then the last one
        t = max(
            math.fsum(full[: j + 1]) + (n - 2) * max(full[: j + 1]) + math.fsum(rest[j:])
            for j in range(len(bws))
        )
    lat = _latency(p, "latency")
    slow = min(bws)
    out = {
        "time": t + lat,
        "effective_bandwidth": size / (t + lat),
        "slowest_link": bws.index(slow) + 1,
        "shortest_time": size / slow,
        "time_one_after_the_other": math.fsum(size / b for b in bws) + lat,
        "chunks": n,
    }
    ctx.units = {"time": "s", "effective_bandwidth": "B/s", "shortest_time": "s", "time_one_after_the_other": "s"}  # fmt: skip
    ctx.formula = (
        "each link passes on a chunk when it has all of it, and works on the next one meanwhile; without chunk the links work "
        "one after the other; no time is below size / slowest bandwidth"
    )
    ctx.formatted = (
        f"{_seconds(t + lat)}, {_gbs(size / (t + lat))}; link {out['slowest_link']} is the slowest."
    )
    return out


@op("mixed_memory_speed", ("sizes", "bandwidths", "together"))
def _mixed(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    sizes, bws = (
        _values(p, "sizes", "data", positive=False),
        _values(p, "bandwidths", "data_rate"),
    )
    if len(sizes) != len(bws):
        raise _bad("params.sizes and params.bandwidths need one value for each memory.")
    if min(sizes) < 0 or not (total := math.fsum(sizes)):
        raise _bad("params.sizes must be >= 0, and not all 0.")
    times = [s / b for s, b in zip(sizes, bws, strict=True)]
    parallel = choice(p, "together", ("no", "yes"), "no") == "yes"
    t = max(times) if parallel else math.fsum(times)
    best = total / (math.fsum(bws) if parallel else max(bws))
    out = {
        "time": t,
        "passes_per_second": 1 / t,
        "effective_bandwidth": total / t,
        "time_by_memory": times,
        "share_of_data": [s / total for s in sizes],
        "share_of_best": best / t,
    }
    ctx.units = {"time": "s", "passes_per_second": "1/s", "effective_bandwidth": "B/s", "time_by_memory": "s"}  # fmt: skip
    ctx.formula = (
        "time = sum of size / bandwidth (together no) or the largest of them (yes); best: all the data in the fastest memory, or "
        "split in proportion to the bandwidths"
    )
    ctx.formatted = (
        f"One pass in {_seconds(t)}, {_gbs(total / t)}, {fmt_sig(100 * best / t, 4)} % of the best."
    )
    return out


# ------------------------------------------------------------------ chip_power_scaling


@op(
    "chip_power_scaling",
    ("power", "static_power", "clock", "new_clock", "voltage", "new_voltage", "clock_bound"),
)
def _chip(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    power, static = need(p, "power", "power"), _opt(p, "static_power", "power", 0.0)
    if static >= power:
        raise _bad("params.static_power must be below params.power.")
    r = _clock(p, "new_clock") / _clock(p, "clock")
    v = 1.0
    if p.get("voltage") is not None or p.get("new_voltage") is not None:
        v = need(p, "new_voltage", "voltage") / need(p, "voltage", "voltage")
    else:
        ctx.warn("Same voltage assumed: a chip that lowers it with the clock saves more.")
    bound = qty(p, "clock_bound", None, need=False, positive=False, default=1.0)
    assert bound is not None
    if not 0 <= bound <= 1:
        raise _bad("params.clock_bound: the part of the time that depends on the clock, 0 to 1.")
    new = static + (power - static) * v * v * r
    speed = 1 / (bound / r + 1 - bound)
    ctx.units = {"new_power": "W", "dynamic_power": "W"}
    ctx.formula = (
        "dynamic power C V^2 f: new = static + (power - static) (V2/V1)^2 (f2/f1); speed = 1 / (b f1/f2 + 1 - b), b the part of "
        "the time bound to the clock; static power kept constant"
    )
    ctx.formatted = (
        f"{fmt_sig(new, 5)} W, speed x {fmt_sig(speed, 4)}, energy for the same work x "
        f"{fmt_sig(new / power / speed, 4)}."
    )
    return {
        "new_power": new,
        "dynamic_power": power - static,
        "power_ratio": new / power,
        "speed_ratio": speed,
        "energy_ratio": new / power / speed,
        "speed_per_watt_ratio": speed * power / new,
    }


# ------------------------------------------------------------------ compute_cost


@op(
    "compute_cost",
    ("power", "idle_power", "speed", "utilisation", "pue", "energy_price", "hardware_price", "life_years",
     "amount", "compare_price"),
)  # fmt: skip
def _cost(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    power, speed = need(p, "power", "power"), need(p, "speed", None)
    use = within(p, "utilisation", 0, 1, 1.0)
    idle = _opt(p, "idle_power", "power", 0.0)
    if idle > power:
        raise _bad("params.idle_power must be at most params.power.")
    pue = 1.0 if p.get("pue") is None else need(p, "pue", None)
    if pue < 1:
        raise _bad(
            "params.pue is the energy of the whole site over that of the computers: 1 or more."
        )
    amount = 1e6 if p.get("amount") is None else need(p, "amount", None)
    mean = (use * power + (1 - use) * idle) * pue
    seconds = amount / (speed * use)  # wall time, idle time included
    kwh = mean * seconds / 3.6e6
    out: dict[str, Any] = {
        "energy_per_unit": mean / (speed * use),
        "mean_power": mean,
        "time": seconds,
        "kwh": kwh,
    }
    ctx.units = {"energy_per_unit": "J", "mean_power": "W", "time": "s", "kwh": "kWh"}
    ctx.formatted = (
        f"{fmt_sig(out['energy_per_unit'], 5)} J a unit, {fmt_sig(kwh, 5)} kWh for {amount:g}"
    )
    cost = 0.0
    if p.get("energy_price") is not None:
        cost = out["energy_cost"] = kwh * need(p, "energy_price", None)
    if p.get("hardware_price") is not None:
        life = need(p, "life_years", None) * 365.25 * 86400
        out["hardware_cost"] = need(p, "hardware_price", None) * seconds / life
        cost += out["hardware_cost"]
    elif p.get("life_years") is not None:
        raise _bad("params.life_years goes with params.hardware_price.")
    if cost:
        out["total_cost"] = cost
        ctx.formatted += f", cost {fmt_sig(cost, 5)}"
    if p.get("compare_price") is not None:
        if not cost:
            raise _bad("params.compare_price needs params.energy_price or params.hardware_price.")
        out["cost_ratio"] = cost / need(p, "compare_price", None)
    ctx.formatted += "."
    ctx.formula = (
        "mean power = (u power + (1 - u) idle) pue; time = amount / (speed u); energy = mean power time; hardware = price time / "
        "life (365.25 days a year); prices in one currency, energy_price a kWh, compare_price for the same amount"
    )
    return out


# ------------------------------------------------------------------ power_supply_load


@op(
    "power_supply_load",
    (
        "loads",
        "rating",
        "supply_efficiency",
        "peak_factor",
        "mains_voltage",
        "power_factor",
        "air_rise",
    ),
)
def _supply(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    loads = _values(p, "loads", "power")
    total, rating = math.fsum(loads), need(p, "rating", "power")
    top = 1.0 if p.get("peak_factor") is None else need(p, "peak_factor", None)
    if top < 1:
        raise _bad("params.peak_factor: short peaks over the steady load, 1 or more.")
    wall = total / within(p, "supply_efficiency", 0, 1, 1.0)
    out: dict[str, Any] = {
        "load": total,
        "load_fraction": total / rating,
        "peak_load": total * top,
        "fits": total * top <= rating,
        "margin": rating - total * top,
        "wall_power": wall,
        "heat_from_supply": wall - total,
    }
    ctx.units = dict.fromkeys(
        ("load", "peak_load", "margin", "wall_power", "heat_from_supply"), "W"
    )
    if p.get("mains_voltage") is not None:
        pf = within(p, "power_factor", 0, 1, 1.0)
        out["mains_current"] = wall / (need(p, "mains_voltage", "voltage") * pf)
        ctx.units["mains_current"] = "A"
    if p.get("air_rise") is not None:
        # all the power leaves as heat; air at 20 C and 1 atm: 1.204 kg/m3, 1006 J/(kg K)
        out["airflow"] = wall / (1.204 * 1006 * need(p, "air_rise", None))
        ctx.units["airflow"] = "m3/s"
    ctx.formula = "wall = sum of loads / supply_efficiency; current = wall / (V power_factor); airflow = wall / (rho cp air_rise)"
    ctx.formatted = (
        f"{fmt_sig(total, 5)} W, {fmt_sig(100 * total / rating, 4)} % of the supply, peak {fmt_sig(total * top, 5)} W: "
        f"{'it fits' if out['fits'] else 'it does not fit'}."
    )
    return out
