# Level 31: computer hardware: memory, processors, caches, PCI Express and other links, disks, power, cost

[All the levels](README.md). Generated page.

## `computer_hardware`

### `memory_bandwidth`

Bandwidth of RAM or video memory from clock and bus width.

Keys: burst_length, bus_width, cas_latency, channels, clock, efficiency, measured, size, transfer_rate, transfers_per_clock

```json
{"operation": "memory_bandwidth", "params": {"transfer_rate": [3200, "MT/s"], "cas_latency": 16, "burst_length": 8, "size": [64, "GB"], "efficiency": 0.8, "measured": [20, "GB/s"]}}
```

### `clock_multiplier`

Processor clock, multiplier, overclock.

In short: base_clock (BCLK), multiplier or clock, offset, new_base_clock. compute_peak (CPU or GPU, roofline): cores, sockets, clock, operations_per_cycle or vector_bits with data_bits, vector_units, operations_per_lane (2: fused multiply-add); bandwidth, intensity (operations/B), measured

Keys: base_clock, clock, multiplier, new_base_clock, offset

```json
{"operation": "clock_multiplier", "params": {"base_clock": [100, "MHz"], "clock": [3.6, "GHz"]}}
```

### `compute_peak`

Peak operations per second of a GPU or CPU, FLOPS.

Keys: bandwidth, clock, cores, data_bits, intensity, measured, operations_per_cycle, operations_per_lane, sockets, vector_bits, vector_units

```json
{"operation": "compute_peak", "params": {"cores": 22, "clock": [2.2, "GHz"], "vector_bits": 256, "vector_units": 2, "data_bits": 64, "operations_per_lane": 1}}
```

### `cache_access_time`

Cache access time, hit rate.

In short: hit_cycles and miss_rates (lists, a value a level), clock, memory_latency. io_rate (disk or memory): block_size, latency, in_flight (queue depth), bandwidth_limit, target, size

Keys: clock, hit_cycles, memory_latency, miss_rates

```json
{"operation": "cache_access_time", "params": {"hit_cycles": [4, 12, 50], "miss_rates": [0.1, 0.4, 0.5], "clock": [2, "GHz"], "memory_latency": [80, "ns"]}}
```

### `io_rate`

Input output rate of a disk or network, IOPS, size of a database table with indexes.

Keys: bandwidth_limit, block_size, cache_hit, fill, in_flight, indexes, key_size, latency, queries, row_size, rows, rows_each, size, target

```json
{"operation": "io_rate", "params": {"rows": 10000000.0, "row_size": [100, "B"], "indexes": 2, "queries": 500, "cache_hit": 0.95}}
```

### `pcie_link`

PCI Express link speed.

In short: generation 1-7, lanes, payload_bytes (256), overhead_bytes (24), efficiency, latency, size, measured. serial_link (NVLink, SATA, Ethernet): lane_rate, lanes, links, line_code none, 8b/10b, 64b/66b, 128b/130b or 242b/256b, payload_bytes, overhead_bytes, efficiency, latency, size. data_path (disk to card): size, bandwidths (list, in order), chunk, latency. mixed_memory_speed (part on the card, part in RAM): sizes, bandwidths (lists), together no or yes

Keys: efficiency, generation, lanes, latency, measured, overhead_bytes, payload_bytes, size

```json
{"operation": "pcie_link", "params": {"generation": 3, "payload_bytes": 128, "overhead_bytes": 20, "latency": [1, "us"], "size": [13620.0, "B"]}}
```

### `serial_link`

Speed of a serial link, encoding, lanes.

Keys: efficiency, lane_rate, lanes, latency, line_code (none|8b/10b|64b/66b|128b/130b|242b/256b), links, overhead_bytes, payload_bytes, size

```json
{"operation": "serial_link", "params": {"lane_rate": [1, "GT/s"], "payload_bytes": 1460, "overhead_bytes": 78, "latency": [0.1, "ms"], "size": [1.1866, "GB"]}}
```

### `data_path`

Bottleneck along a path of data, time to copy.

Keys: bandwidths, chunk, latency, size

```json
{"operation": "data_path", "params": {"size": [10, "GB"], "bandwidths": [[4, "GB/s"], [1, "GB/s"], [6, "GB/s"], [1.5, "GB/s"]], "chunk": [0.7, "GB"]}}
```

### `mixed_memory_speed`

Speed when a model lies in two memories, GPU and RAM.

Keys: bandwidths, sizes, together (no|yes)

```json
{"operation": "mixed_memory_speed", "params": {"sizes": [[24, "GB"], [12, "GB"]], "bandwidths": [[300, "GB/s"], [60, "GB/s"]], "together": "yes"}}
```

### `chip_power_scaling`

Power of a chip with voltage and frequency.

In short: power, static_power, clock, new_clock, voltage, new_voltage, clock_bound (0-1)

Keys: clock, clock_bound, new_clock, new_voltage, power, static_power, voltage

```json
{"operation": "chip_power_scaling", "params": {"power": 200, "static_power": 40, "clock": [1500, "MHz"], "new_clock": [1200, "MHz"], "voltage": [1.0, "V"], "new_voltage": [0.9, "V"], "clock_bound": 0.5}}
```

### `compute_cost`

Cost of electricity and hardware for computing.

In short: power, idle_power, speed (units/s, as tokens/s), utilisation (0-1), pue, energy_price (a kWh), hardware_price, life_years, amount (1e6), compare_price

Keys: amount, compare_price, energy_price, hardware_price, idle_power, life_years, power, pue, speed, utilisation

```json
{"operation": "compute_cost", "params": {"power": 400, "idle_power": 100, "speed": 50, "utilisation": 0.25, "pue": 1.5, "energy_price": 0.3, "hardware_price": 3000, "life_years": 4, "compare_price": 20}}
```

### `power_supply_load`

PC power supply load, watt of the components.

In short: loads (list, W), rating, supply_efficiency, peak_factor, mains_voltage, power_factor, air_rise (K)

Keys: air_rise, loads, mains_voltage, peak_factor, power_factor, rating, supply_efficiency

```json
{"operation": "power_supply_load", "params": {"loads": [250, 250, [0.25, "kW"], 145], "rating": 1200, "peak_factor": 1.5}}
```
