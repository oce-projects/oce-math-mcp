# Level 30: language models at inference: memory, reading and writing speed, drafts, experts, conversations, queues

[All the levels](README.md). Generated page.

## `llm_inference`

### `llm_memory`

Memory needed by a language model, VRAM, weights and cache.

In short: weight_bytes, or parameters (35e9) with bits_per_weight; kv_layers, kv_heads (key/value heads), head_dim, kv_bits (16), context, sequences, state_bytes (a sequence), overhead and available (a card), cards. llm_decode_speed (upper bound): bytes_read for a step (weights used), kv_read (a sequence), bandwidth and compute of one card, flops_per_token, sequences, cards, split tensor (cards together) or layer (in turn), efficiency, fixed_time, measured_speed

Keys: available, bits_per_weight, cards, context, head_dim, kv_bits, kv_heads, kv_layers, overhead, parameters, sequences, state_bytes, weight_bytes

```json
{"operation": "llm_memory", "params": {"weight_bytes": [1, "GB"], "kv_layers": 32, "kv_heads": 32, "head_dim": 128, "context": 2048, "available": [0.5, "GB"]}}
```

### `llm_decode_speed`

Tokens per second of a language model from the memory bandwidth.

Keys: bandwidth, bytes_read, cards, compute, efficiency, fixed_time, flops_per_token, kv_read, measured_speed, sequences, split (tensor|layer)

```json
{"operation": "llm_decode_speed", "params": {"bytes_read": [2, "GB"], "kv_read": [100, "MB"], "bandwidth": [346, "GB/s"], "compute": [11.8, "TFLOPS"], "measured_speed": 80}}
```

### `llm_prefill_time`

Time to read the prompt of a language model.

In short: prompt, cached, chunk, flops_per_token, compute, bytes_read, bandwidth, efficiency, fixed_time

Keys: bandwidth, bytes_read, cached, chunk, compute, efficiency, fixed_time, flops_per_token, prompt

```json
{"operation": "llm_prefill_time", "params": {"prompt": 1000, "flops_per_token": 6000000000.0, "compute": [6, "TFLOPS"]}}
```

### `llm_request_time`

Total time of a request to a language model.

In short: prompt, cached, output, read_speed, write_speed (tokens/s), wait

Keys: cached, output, prompt, read_speed, wait, write_speed

```json
{"operation": "llm_request_time", "params": {"prompt": 5000, "cached": 1000, "output": 300, "read_speed": 1000, "write_speed": 100, "wait": 0.5}}
```

### `llm_conversation`

Growth of the context in a conversation with a language model.

In short: turns, first_prompt, added and output a turn, read_speed, write_speed, context_limit

Keys: added, context_limit, first_prompt, output, read_speed, turns, write_speed

```json
{"operation": "llm_conversation", "params": {"turns": 4, "first_prompt": 100, "added": 0, "output": 0, "context_limit": 100, "read_speed": 100, "write_speed": 10}}
```

### `speculative_decoding`

Speculative decoding speedup with a draft model.

In short: drafts a round, acceptance or accepted with rounds, cost_ratio, operations_ratio, base_speed, max_drafts

Keys: acceptance, accepted, base_speed, cost_ratio, drafts, max_drafts, operations_ratio, rounds

```json
{"operation": "speculative_decoding", "params": {"acceptance": 0.0, "drafts": 1, "cost_ratio": 0.1, "operations_ratio": 0.2, "base_speed": 50}}
```

### `moe_expert_reads`

Experts read from RAM or disk in a mixture of experts.

In short: experts, used, layers, tokens, expert_bytes, bandwidth, cards

Keys: bandwidth, cards, expert_bytes, experts, layers, tokens, used

```json
{"operation": "moe_expert_reads", "params": {"experts": 256, "used": 8, "tokens": 16, "layers": 40, "expert_bytes": [3.34, "MB"], "bandwidth": [346, "GB/s"], "cards": 2}}
```

### `llm_serving_queue`

Queue of requests, users served by a model.

In short: arrival_rate (1/s), service_time, slots, wait_limit, cv (scatter of the service time), room (requests that fit: the others are refused)

Keys: arrival_rate, cv, room, service_time, slots, wait_limit

```json
{"operation": "llm_serving_queue", "params": {"arrival_rate": 2, "service_time": 1, "slots": 3, "room": 6}}
```
