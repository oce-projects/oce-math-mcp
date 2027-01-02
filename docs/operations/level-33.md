# Level 33: several cards together: speed-up laws, collectives, splits by tensor, layer and expert, pipelines

[All the levels](README.md). Generated page.

## `multi_gpu`

### `parallel_speedup`

Speedup with several processors, Amdahl.

In short: cards, serial_fraction (0-1) or measured_speedup (gives the serial part), law amdahl or gustafson, overhead (part of the time of one card)

Keys: cards, law (amdahl|gustafson), measured_speedup, overhead, serial_fraction

```json
{"operation": "parallel_speedup", "params": {"cards": 64, "serial_fraction": 0.1, "law": "gustafson"}}
```

### `collective_time`

Time of all-reduce and other collective communications.

In short: collective all_reduce, all_gather, reduce_scatter, broadcast or all_to_all, size (the whole result), cards, bandwidth, latency, reduce_rate, algorithm best, ring, recursive_doubling, halving_doubling, tree, scatter_ring or pairwise

Keys: algorithm, bandwidth, cards, collective (all_reduce|all_gather|reduce_scatter|broadcast|all_to_all), latency, reduce_rate, size

```json
{"operation": "collective_time", "params": {"collective": "all_to_all", "size": [80, "MB"], "bandwidth": [8, "GB/s"], "latency": [1, "ms"], "cards": 8}}
```

### `tensor_parallel`

Tensor parallelism of a model on several GPUs.

In short: step_time on one card, layers, exchanges a layer (2), exchange_bytes, cards, bandwidth, latency, serial_fraction, overlap (0-1)

Keys: bandwidth, cards, exchange_bytes, exchanges, latency, layers, overlap, serial_fraction, step_time

```json
{"operation": "tensor_parallel", "params": {"step_time": [40, "ms"], "layers": 32, "exchange_bytes": [1, "MB"], "cards": 4, "bandwidth": [10, "GB/s"], "latency": [10, "us"]}}
```

### `pipeline_parallel`

Pipeline parallelism of a model.

In short: stage_times (list), batches, transfer_time. split_layers (best run of layers for each card): layer_sizes, memories, speeds, layer_times (lists). proportional_split (one tensor over unequal cards): size, speeds (list of data rates), memories. expert_balance (mixture of experts, whole experts on cards): experts, used, cards, expert_bytes, layers, bandwidth. split_serving (cards that read, cards that write): arrival_rate (1/s), prompt, output, read_speed and write_speed (tokens/s of a card), utilisation (0.8), kv_bytes_per_token, bandwidth

Keys: batches, stage_times, transfer_time

```json
{"operation": "pipeline_parallel", "params": {"stage_times": [[30, "ms"], [5, "ms"], [5, "ms"], [25, "ms"]], "batches": 1, "transfer_time": [2.0, "ms"]}}
```

### `split_layers`

Split the layers of a model over several GPUs.

Keys: layer_sizes, layer_times, memories, speeds

```json
{"operation": "split_layers", "params": {"layer_sizes": [[1, "GB"], [1, "GB"], [1, "GB"], [1, "GB"]], "memories": [[4, "GB"], [4, "GB"]]}}
```

### `proportional_split`

Split work in proportion to the speed of the devices.

Keys: memories, size, speeds

```json
{"operation": "proportional_split", "params": {"size": [40, "GB"], "speeds": [[346, "GB/s"], [173, "GB/s"], [77, "GB/s"]], "memories": [[24, "GB"], [24, "GB"], [6, "GB"]]}}
```

### `expert_balance`

Balance of the experts of a mixture over devices.

Keys: bandwidth, cards, expert_bytes, experts, layers, used

```json
{"operation": "expert_balance", "params": {"experts": 10, "used": 4, "cards": 2, "expert_bytes": [2, "MB"], "layers": 40, "bandwidth": [100, "GB/s"]}}
```

### `split_serving`

Serve prefill and decode on different devices.

Keys: arrival_rate, bandwidth, kv_bytes_per_token, output, prompt, read_speed, utilisation, write_speed

```json
{"operation": "split_serving", "params": {"arrival_rate": 3, "prompt": 2000, "output": 300, "read_speed": 4000, "write_speed": 250, "utilisation": 0.5}}
```
