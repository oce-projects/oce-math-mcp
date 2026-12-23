"""Computer hardware, level 31 (D144).

Expected values come from published figures or from methods independent of the code's formulas:
- memory, buses, links and processors: worked examples and tables (Wikipedia, makers' pages), quoted next to each value;
- a chain of links: a simulation that moves every chunk; requests in flight: a simulation of the queue slots;
- caches: a random walk through the levels with a fixed seed;
- power, cost and mixed memories: a loop over time steps or over the bytes.
"""

from __future__ import annotations

import math
import random

import pytest

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok

GIB = 2**30


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def warned(op: str, **params: object) -> str:
    return " ".join(call("eng_calc", operation=op, params=params).get("warnings") or [])


def test_drawer_and_level_31() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "computer_hardware")
    assert d.parent == "eng_calc" and len(d.ops) == 12
    assert next(x for x in levels.LEVELS if x.number == 31).tools == ("computer_hardware",)


# ---------------------------------------------------------------- memory_bandwidth


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        ({"clock": [400, "MHz"], "channels": 2}, 12.8e9),  # DDR2-800, two channels: 12,800 MB/s
        ({"clock": [100, "MHz"], "transfers_per_clock": 4}, 3200e6),  # front-side bus, 4 a cycle
        ({"transfer_rate": [2400, "MT/s"], "channels": 4}, 76.8e9),  # Xeon E5-2699 v4: 76.8 GB/s
        ({"transfer_rate": [6.4, "GT/s"], "bus_width": 1024}, 819.2e9),  # one HBM3 stack: 819 GB/s
        ({"transfer_rate": [7.2, "Gbit/s/pin"], "bus_width": 384}, 345.6e9),  # Tesla P40
    ],
)
def test_bandwidth_of_known_memories(params: dict, expected: float) -> None:
    r = run("memory_bandwidth", **params)
    assert r["peak_bandwidth"] == pytest.approx(expected, rel=1e-12)
    assert r["bandwidth"] == r["peak_bandwidth"]
    assert r["channel_bandwidth"] == pytest.approx(expected / params.get("channels", 1))


def test_memory_latency_and_reading_time() -> None:
    # DDR4-3200 CL16: first word 10 ns, eighth word 12.1875 ns
    r = run(
        "memory_bandwidth",
        transfer_rate=[3200, "MT/s"],
        cas_latency=16,
        burst_length=8,
        size=[64, "GB"],
        efficiency=0.8,
        measured=[20, "GB/s"],
    )
    assert r["first_word_latency"] == pytest.approx(10e-9, rel=1e-12, abs=0)
    assert r["last_word_latency"] == pytest.approx(12.1875e-9, rel=1e-12, abs=0)
    assert r["burst_bytes"] == 64
    assert r["read_time"] == pytest.approx(64 / (25.6 * 0.8))
    assert r["fraction_of_peak"] == pytest.approx(20 / 25.6)
    p = {"transfer_rate": [3200, "MT/s"]}
    assert "above the peak" in warned("memory_bandwidth", **p, measured=[30, "GB/s"])
    assert not warned("memory_bandwidth", **p, measured=[20, "GB/s"])


def test_a_transfer_rate_is_not_a_clock() -> None:
    assert '"MT/s"' in bad("memory_bandwidth", transfer_rate=2400)
    assert "transfer rate" in bad("memory_bandwidth", transfer_rate=[2400, "MHz"])
    assert "already counts" in bad(
        "memory_bandwidth", transfer_rate=[2400, "MT/s"], transfers_per_clock=2
    )
    assert '"MHz"' in bad("memory_bandwidth", clock=1200)


# ---------------------------------------------------------------- clock_multiplier


def test_clock_from_the_base_clock() -> None:
    r = run("clock_multiplier", base_clock=[100, "MHz"], multiplier=36)
    assert r["clock"] == pytest.approx(3.6e9) and r["cycle_time"] == pytest.approx(
        1 / 3.6e9, rel=1e-12, abs=0
    )
    back = run("clock_multiplier", base_clock=[100, "MHz"], clock=[3.6, "GHz"])
    assert back["multiplier"] == pytest.approx(36)
    r = run(
        "clock_multiplier",
        base_clock=[100, "MHz"],
        multiplier=36,
        offset=3,
        new_base_clock=[103, "MHz"],
    )
    assert r["clock"] == pytest.approx(3.3e9) and r["new_clock"] == pytest.approx(3.399e9)
    assert r["gain"] == pytest.approx(0.03)
    assert "below" in bad("clock_multiplier", base_clock=[100, "MHz"], multiplier=3, offset=3)
    assert '"MHz"' in bad("clock_multiplier", base_clock=100, multiplier=36)


# ---------------------------------------------------------------- compute_peak


def test_peak_of_known_processors() -> None:
    # Broadwell: 16 operations a cycle in 64 bits, 32 in 32 bits (table in Wikipedia, FLOPS)
    p = {"cores": 22, "clock": [2.2, "GHz"], "vector_bits": 256, "vector_units": 2}
    assert run("compute_peak", **p, data_bits=64)["operations_per_cycle"] == 16
    r = run("compute_peak", **p, data_bits=32, sockets=2)
    assert r["operations_per_cycle"] == 32 and r["core_peak"] == pytest.approx(70.4e9)
    assert r["peak"] == pytest.approx(2 * 22 * 70.4e9)
    # Tesla P40: 3840 units, 1531 MHz, 11.76 TFLOPS; one 32-bit lane each
    g = run("compute_peak", cores=3840, clock=[1531, "MHz"], operations_per_cycle=2)
    assert g["peak"] == pytest.approx(11.76e12, rel=1e-3)
    assert (
        run("compute_peak", **p, data_bits=64, operations_per_lane=1)["operations_per_cycle"] == 8
    )
    assert "multiple" in bad("compute_peak", **p, data_bits=48)
    one = {k: v for k, v in p.items() if k != "vector_units"}
    assert run("compute_peak", **one, data_bits=64)["operations_per_cycle"] == 8


def test_roofline() -> None:
    p = {"cores": 10, "clock": [1, "GHz"], "operations_per_cycle": 10, "bandwidth": [20, "GB/s"]}
    low = run("compute_peak", **p, intensity=2, measured=[30, "GFLOPS"])
    assert low["balance"] == 5 and low["attainable"] == 40e9 and low["limited_by"] == "memory"
    assert low["fraction_of_limit"] == pytest.approx(0.75)
    high = run("compute_peak", **p, intensity=8, measured=[30, "GFLOPS"])
    assert high["attainable"] == 100e9 and high["limited_by"] == "compute"
    assert high["fraction_of_limit"] == pytest.approx(0.3)
    p.pop("bandwidth")
    assert "bandwidth" in bad("compute_peak", **p, intensity=2)


# ---------------------------------------------------------------- cache_access_time


def test_average_access_time_against_a_random_walk() -> None:
    hits, miss, memory = [4, 12, 50], [0.1, 0.4, 0.5], 80.0  # cycles, ns at 2 GHz
    r = run(
        "cache_access_time",
        hit_cycles=hits,
        miss_rates=miss,
        clock=[2, "GHz"],
        memory_latency=[80, "ns"],
    )
    rng, total, n, deep = random.Random(7), 0.0, 400_000, 0
    for _ in range(n):
        for h, m in zip(hits, miss, strict=True):
            total += h / 2
            if rng.random() >= m:
                break
        else:
            total, deep = total + memory, deep + 1
    assert r["average_time"] * 1e9 == pytest.approx(total / n, rel=0.01)
    assert r["memory_share_of_accesses"] == pytest.approx(deep / n, rel=0.03)
    assert r["average_cycles"] == pytest.approx(r["average_time"] * 2e9)
    assert sum(r["time_by_level"]) == pytest.approx(r["average_time"], rel=1e-12, abs=0)
    assert len(r["time_by_level"]) == 4


def test_cache_inputs() -> None:
    p = {"hit_cycles": [4, 12], "clock": [2, "GHz"]}
    assert "each cache level" in bad(
        "cache_access_time", **p, miss_rates=[0.1], memory_latency=[80, "ns"]
    )
    assert "fractions" in bad(
        "cache_access_time", **p, miss_rates=[10, 40], memory_latency=[80, "ns"]
    )
    assert '"ns"' in bad("cache_access_time", **p, miss_rates=[0.1, 0.4], memory_latency=80)
    assert '"ns"' in bad("cache_access_time", **p, miss_rates=[0.1, 0.4], memory_latency="80")
    assert "memory_latency" in bad("cache_access_time", **p, miss_rates=[0.1, 0.4])
    assert "list" in bad("cache_access_time", hit_cycles=4, miss_rates=[0.1], clock=[2, "GHz"])


# ---------------------------------------------------------------- io_rate


def test_requests_in_flight_against_a_simulation() -> None:
    lat, depth, n = 100e-6, 32, 64_000
    free = [0.0] * depth
    for i in range(n):  # every slot sends its next request when the last one is back
        free[i % depth] += lat
    r = run("io_rate", block_size=[4, "KiB"], latency=[100, "us"], in_flight=depth)
    assert r["requests_per_second"] == pytest.approx(n / max(free), rel=1e-9)
    assert r["bandwidth"] == pytest.approx(n * 4096 / max(free), rel=1e-9)
    assert "limited_by" not in r


def test_io_limits_and_targets() -> None:
    p = {"block_size": [1, "MB"], "latency": [1, "ms"]}
    r = run("io_rate", **p, in_flight=8, bandwidth_limit=[3.5, "GB/s"], size=[35, "GB"])
    assert r["bandwidth"] == 3.5e9 and r["limited_by"] == "bandwidth"
    assert r["requests_per_second"] == 3500 and r["in_flight_to_fill"] == 4 and r["time"] == 10
    r = run("io_rate", **p, in_flight=2, bandwidth_limit=[3, "GB/s"], target=[6, "GB/s"])
    assert r["limited_by"] == "latency" and r["in_flight_to_fill"] == 3
    assert r["in_flight_for_target"] == 6 and r["bandwidth"] == 2e9
    # one 64-byte line at a time from a memory with 80 ns: 0.8 GB/s
    assert run("io_rate", block_size=[64, "B"], latency=[80, "ns"])["bandwidth"] == pytest.approx(
        8e8
    )
    assert "latency" in bad("io_rate", block_size=[4, "KiB"])
    assert '"us"' in bad("io_rate", block_size=[4, "KiB"], latency=100)


# ---------------------------------------------------------------- pcie_link


@pytest.mark.parametrize(
    ("generation", "x1", "x16"),  # GB/s, table in Wikipedia, PCI Express
    [
        (1, 0.25, 4),
        (2, 0.5, 8),
        (3, 0.985, 15.754),
        (4, 1.969, 31.508),
        (5, 3.938, 63.015),
        (6, 7.563, 121),
        (7, 15.125, 242),
    ],
)
def test_pci_express_table(generation: int, x1: float, x16: float) -> None:
    assert run("pcie_link", generation=generation, lanes=1)[
        "link_bandwidth"
    ] / 1e9 == pytest.approx(x1, abs=6e-4)
    assert run("pcie_link", generation=generation)["link_bandwidth"] / 1e9 == pytest.approx(
        x16, abs=6e-4
    )


def test_pcie_packets_and_time() -> None:
    raw = 16e9  # generation 3, 16 lanes, 8 GT/s
    r = run(
        "pcie_link",
        generation=3,
        payload_bytes=128,
        overhead_bytes=20,
        latency=[1, "us"],
        size=[1, "GB"],
        measured=[12, "GB/s"],
    )
    packets = 1e9 / 128
    seconds = packets * 148 / (raw * 128 / 130)
    assert r["time"] == pytest.approx(seconds + 1e-6, rel=1e-12)
    assert r["payload_bandwidth"] == pytest.approx(1e9 / seconds)
    assert r["payload_share"] == pytest.approx(1e9 / seconds / raw)
    assert r["effective_bandwidth"] == pytest.approx(1e9 / (seconds + 1e-6))
    assert r["fraction_of_link"] == pytest.approx(12e9 / (raw * 128 / 130))
    half = run("pcie_link", generation=3, latency=[1, "us"], size=r["half_speed_size"] * 1e6)
    assert half["time"] == pytest.approx(1 + 1e-6, rel=0.2)
    same = run(
        "pcie_link",
        generation=3,
        payload_bytes=128,
        overhead_bytes=20,
        latency=[1, "us"],
        size=[r["half_speed_size"], "B"],
    )
    assert same["time"] == pytest.approx(2e-6, rel=1e-9, abs=0)
    default = run("pcie_link", generation=4)
    assert default["payload_share"] == pytest.approx(128 / 130 * 256 / 280)
    assert "half_speed_size" not in default and "time" not in default
    flit = run("pcie_link", generation=6, overhead_bytes=0, efficiency=0.5)
    assert flit["payload_bandwidth"] == pytest.approx(128e9 * 236 / 256 / 2)
    assert "1 to 7" in bad("pcie_link", generation=8)
    assert "lanes" in bad("pcie_link", generation=3, lanes=3)


# ---------------------------------------------------------------- serial_link


def test_known_serial_links() -> None:
    # SATA 3: 6 Gbit/s, 8b/10b, 600 MB/s
    assert run("serial_link", lane_rate=[6, "GT/s"], line_code="8b/10b")[
        "link_bandwidth"
    ] == pytest.approx(600e6)
    # NVLink 1.0 on the P100: 20 GT/s, 8 pairs a direction, 4 links: 80 GB/s a direction (160 in all)
    nv = run("serial_link", lane_rate=[20, "GT/s"], lanes=8, links=4)
    assert nv["link_bandwidth"] == nv["raw_bandwidth"] == nv["payload_bandwidth"] == 80e9
    # Ethernet at 1 Gbit/s: 1460 bytes of TCP data in 1538 on the wire, 118.66 MB/s
    e = run(
        "serial_link",
        lane_rate=[1, "GT/s"],
        payload_bytes=1460,
        overhead_bytes=78,
        latency=[0.1, "ms"],
        size=[1.1866, "GB"],
    )
    assert e["payload_bandwidth"] == pytest.approx(118.66e6, rel=1e-4)
    assert e["time"] == pytest.approx(10, rel=1e-3) and e["payload_share"] == pytest.approx(
        1460 / 1538
    )
    # 10 Gbit/s Ethernet signals at 10.3125 GBd with 64b/66b
    assert run("serial_link", lane_rate=[10.3125, "GT/s"], line_code="64b/66b")[
        "link_bandwidth"
    ] == pytest.approx(1.25e9)
    for code, a, b in (("128b/130b", 128, 130), ("242b/256b", 242, 256)):
        r = run("serial_link", lane_rate=[8, "GT/s"], line_code=code, efficiency=0.5)
        assert r["link_bandwidth"] == pytest.approx(1e9 * a / b)
        assert r["payload_bandwidth"] == pytest.approx(5e8 * a / b)
    r = run(
        "serial_link",
        lane_rate=[8, "GT/s"],
        line_code="8b/10b",
        payload_bytes=90,
        overhead_bytes=10,
    )
    assert r["raw_bandwidth"] == 1e9 and r["payload_bandwidth"] == pytest.approx(0.72e9)
    assert "payload_bytes" in bad("serial_link", lane_rate=[1, "GT/s"], overhead_bytes=78)
    assert "overhead_bytes" in bad("serial_link", lane_rate=[1, "GT/s"], payload_bytes=1460)


# ---------------------------------------------------------------- data_path


def _simulate(size: float, bws: list[float], chunk: float) -> float:
    ready = [0.0] * len(bws)  # when each link is free
    left = size
    while left > 1e-9 * size:
        c = min(chunk, left)
        t = 0.0
        for i, b in enumerate(bws):
            t = max(t, ready[i]) + c / b
            ready[i] = t
        left -= c
    return ready[-1]


@pytest.mark.parametrize("bws", [[3, 1, 12], [1, 3, 12], [12, 3, 1], [2, 2], [5], [4, 1, 6, 1.5]])
@pytest.mark.parametrize("chunk", [0.7, 1, 2.5, 6, 10, 30])
def test_chain_of_links_against_a_simulation(bws: list[float], chunk: float) -> None:
    r = run(
        "data_path", size=[10, "GB"], bandwidths=[[b, "GB/s"] for b in bws], chunk=[chunk, "GB"]
    )
    assert r["time"] == pytest.approx(_simulate(10, bws, chunk), rel=1e-9)
    assert r["chunks"] == math.ceil(10 / chunk) and r["shortest_time"] == pytest.approx(
        10 / min(bws)
    )
    assert r["slowest_link"] == bws.index(min(bws)) + 1


def test_chain_without_chunks() -> None:
    r = run(
        "data_path", size=[12, "GB"], bandwidths=[[3, "GB/s"], [12, "GB/s"]], latency=[0.5, "s"]
    )
    assert r["time"] == r["time_one_after_the_other"] == pytest.approx(4 + 1 + 0.5)
    assert r["effective_bandwidth"] == pytest.approx(12e9 / 5.5)
    assert run("data_path", size=[12, "GB"], bandwidths=[3, "GB/s"])["time"] == pytest.approx(4)
    assert '"GB/s"' in bad("data_path", size=[12, "GB"], bandwidths=[3, 12])


# ---------------------------------------------------------------- mixed_memory_speed


def test_model_split_between_card_and_ram() -> None:
    p = {"sizes": [[24, "GB"], [12, "GB"]], "bandwidths": [[300, "GB/s"], [60, "GB/s"]]}
    by_gb = sum(1 / 300 if i < 24 else 1 / 60 for i in range(36))
    r = run("mixed_memory_speed", **p)
    assert r["time"] == pytest.approx(by_gb) and r["effective_bandwidth"] == pytest.approx(
        36e9 / by_gb
    )
    assert r["passes_per_second"] == pytest.approx(1 / by_gb)
    assert r["share_of_best"] == pytest.approx(36 / 300 / by_gb)
    assert r["share_of_data"] == pytest.approx([2 / 3, 1 / 3])
    assert r["time_by_memory"] == pytest.approx([0.08, 0.2])
    both = run("mixed_memory_speed", **p, together="yes")
    assert both["time"] == pytest.approx(0.2) and both["share_of_best"] == pytest.approx(0.1 / 0.2)
    even = run(
        "mixed_memory_speed",
        sizes=[[30, "GB"], [6, "GB"]],
        bandwidths=p["bandwidths"],
        together="yes",
    )
    assert even["share_of_best"] == pytest.approx(1)
    assert run("mixed_memory_speed", sizes=[[24, "GB"], 0], bandwidths=p["bandwidths"])[
        "share_of_best"
    ] == pytest.approx(1)
    assert "each memory" in bad(
        "mixed_memory_speed", sizes=[[24, "GB"]], bandwidths=p["bandwidths"]
    )
    for sizes in ([0, 0], [[24, "GB"], [-2, "GB"]]):
        assert "not all 0" in bad("mixed_memory_speed", sizes=sizes, bandwidths=p["bandwidths"])


# ---------------------------------------------------------------- chip_power_scaling


def test_power_with_clock_and_voltage() -> None:
    # 200 W of which 40 static; clock x 0.8, voltage x 0.9: 160 C V^2 f units become 160 * 0.81 * 0.8
    p = {"power": 200, "static_power": 40, "clock": [1500, "MHz"], "new_clock": [1200, "MHz"]}
    r = run("chip_power_scaling", **p, voltage=[1.0, "V"], new_voltage=[0.9, "V"], clock_bound=0.5)
    capacity = 160 / (1.0**2 * 1500e6)
    new = 40 + capacity * 0.9**2 * 1200e6
    seconds = 0.5 + 0.5 * 1500 / 1200  # a job of 1 s: half waits for the clock, half for the memory
    assert r["new_power"] == pytest.approx(new) and r["power_ratio"] == pytest.approx(new / 200)
    assert r["dynamic_power"] == 160 and r["speed_ratio"] == pytest.approx(1 / seconds)
    assert r["energy_ratio"] == pytest.approx(new * seconds / 200)
    assert r["speed_per_watt_ratio"] == pytest.approx(200 / (new * seconds))
    plain = run("chip_power_scaling", **p)
    assert plain["new_power"] == pytest.approx(168) and plain["speed_ratio"] == pytest.approx(0.8)
    assert "Same voltage" in warned("chip_power_scaling", **p)
    assert run("chip_power_scaling", **p, clock_bound=0)["speed_ratio"] == 1
    assert "new_voltage" in bad("chip_power_scaling", **p, voltage=[1, "V"])
    assert "clock_bound" in bad("chip_power_scaling", **p, clock_bound=50)
    assert "below" in bad("chip_power_scaling", **(p | {"static_power": 200}))


# ---------------------------------------------------------------- compute_cost


def test_cost_against_a_clock_that_ticks() -> None:
    # 400 W busy, 100 W idle, busy 1 second in 4, 50 units a second, site factor 1.5
    joule, units, t = 0.0, 0, 0
    while units < 1_000_000:
        busy = t % 4 == 0
        joule += 1.5 * (400 if busy else 100)
        units += 50 if busy else 0
        t += 1
    r = run(
        "compute_cost",
        power=400,
        idle_power=100,
        speed=50,
        utilisation=0.25,
        pue=1.5,
        energy_price=0.3,
        hardware_price=3000,
        life_years=4,
        compare_price=20,
    )
    assert r["time"] == pytest.approx(t, abs=4) and r["kwh"] == pytest.approx(
        joule / 3.6e6, rel=1e-3
    )
    assert r["energy_per_unit"] == pytest.approx(joule / 1e6, rel=1e-3)
    assert r["mean_power"] == pytest.approx(1.5 * 175)
    energy, hardware = r["kwh"] * 0.3, 3000 * r["time"] / (4 * 365.25 * 24 * 3600)
    assert r["energy_cost"] == pytest.approx(energy) and r["hardware_cost"] == pytest.approx(
        hardware
    )
    assert r["total_cost"] == pytest.approx(energy + hardware)
    assert r["cost_ratio"] == pytest.approx((energy + hardware) / 20)


def test_cost_inputs() -> None:
    r = run("compute_cost", power=[0.36, "kW"], speed=100, amount=1000)
    assert r["kwh"] == pytest.approx(1e-3) and r["energy_per_unit"] == pytest.approx(3.6)
    assert "total_cost" not in r
    p = {"power": 300, "speed": 100}
    assert "1 or more" in bad("compute_cost", **p, pue=0.9)
    assert "idle_power" in bad("compute_cost", **p, idle_power=400)
    assert "utilisation" in bad("compute_cost", **p, utilisation=50)
    assert "life_years" in bad("compute_cost", **p, hardware_price=1000)
    assert "hardware_price" in bad("compute_cost", **p, life_years=3)
    assert "energy_price" in bad("compute_cost", **p, compare_price=3)


# ---------------------------------------------------------------- power_supply_load


def test_power_supply() -> None:
    p = {"loads": [250, 250, [0.25, "kW"], 145], "rating": 1200}
    r = run(
        "power_supply_load",
        **p,
        supply_efficiency=0.9,
        peak_factor=1.3,
        mains_voltage=230,
        power_factor=0.95,
        air_rise=10,
    )
    assert r["load"] == 895 and r["load_fraction"] == pytest.approx(895 / 1200)
    assert r["peak_load"] == pytest.approx(1163.5) and r["fits"] is True
    assert r["margin"] == pytest.approx(36.5)
    assert r["wall_power"] == pytest.approx(895 / 0.9)
    assert r["heat_from_supply"] == pytest.approx(895 / 9)
    assert r["mains_current"] * 230 * 0.95 == pytest.approx(895 / 0.9)
    # rule of thumb for air at sea level: CFM = 3.16 W / dT(F); 1 CFM = 4.719474e-4 m3/s
    assert r["airflow"] / 4.719474e-4 == pytest.approx(3.16 * 895 / 0.9 / 18, rel=0.01)
    assert run("power_supply_load", **p, peak_factor=1.5)["fits"] is False
    assert run("power_supply_load", **p)["wall_power"] == 895
    assert "peak_factor" in bad("power_supply_load", **p, peak_factor=0.9)
