# Level 34: architecture of language models: parameters, operations, attention, RoPE, norms, experts, state spaces, images

[All the levels](README.md). Generated page.

## `model_architecture`

### `transformer_parameters`

Number of parameters of a transformer.

Keys: attention (standard|latent), bias, dense_layers, expert_ffn, experts, experts_used, ffn, ffn_type (gated|plain), head_dim, heads, hidden, kv_heads, kv_rank, layers, norm (rms|layer), positions, qk_norm, query_rank, rope_dim, shared_experts, tied, vocabulary

```json
{"operation": "transformer_parameters", "params": {"hidden": 4096, "layers": 36, "heads": 32, "kv_heads": 8, "head_dim": 128, "ffn": 12288, "vocabulary": 151936, "qk_norm": "yes"}}
```

### `transformer_operations`

Operations of a transformer for each token.

Keys: attention (standard|latent), bias, context, dense_layers, expert_ffn, experts, experts_used, ffn, ffn_type (gated|plain), head_dim, heads, hidden, kv_heads, kv_rank, layers, norm (rms|layer), positions, qk_norm, query_rank, rope_dim, shared_experts, tied, tokens, vocabulary

```json
{"operation": "transformer_operations", "params": {"hidden": 64, "heads": 4, "kv_heads": 2, "ffn": 100, "vocabulary": 500, "layers": 3, "context": 20, "tokens": 5}}
```

### `kv_cache_elements`

Size of the KV cache.

In short: layers, heads, kv_heads, head_dim, or kv_rank and rope_dim; context, window, window_layers, bits

Keys: bits, context, head_dim, heads, kv_heads, kv_rank, layers, rope_dim, window, window_layers

```json
{"operation": "kv_cache_elements", "params": {"layers": 32, "heads": 32, "head_dim": 128, "context": 10000, "window": 4096, "window_layers": 24, "bits": 8}}
```

### `rope_frequencies`

Rotary position embedding frequencies.

In short: dim, base (10000), scaling none, linear, ntk, yarn or llama3, factor, original_context, beta_fast, beta_slow, low_factor, high_factor, position

Keys: base, beta_fast, beta_slow, dim, factor, high_factor, low_factor, original_context, position, scaling (none|linear|ntk|yarn|llama3)

```json
{"operation": "rope_frequencies", "params": {"dim": 128, "base": 500000, "scaling": "llama3", "factor": 8, "original_context": 8192}}
```

### `attention_scores`

Attention scores, softmax.

In short: queries, keys, values (rows), causal yes or no, window, slope, scale

Keys: causal, keys, queries, scale, slope, values, window

```json
{"operation": "attention_scores", "params": {"queries": [[1, 0]], "keys": [[1, 0], [0, 1]], "scale": 1}}
```

### `alibi_slopes`

ALiBi position slopes.

In short: heads, distance

Keys: distance, heads

```json
{"operation": "alibi_slopes", "params": {"heads": 16, "distance": 3}}
```

### `normalize_vector`

Layer norm, RMS norm.

In short: values, kind rms, layer, group or l2, epsilon, gain, shift, groups

Keys: epsilon, gain, groups, kind (layer|rms|group|l2), shift, values

```json
{"operation": "normalize_vector", "params": {"values": [1.0, 2.0, 4.0, 9.0], "kind": "group", "groups": 2, "epsilon": 0, "gain": [1, 1, 2, 2], "shift": 5}}
```

### `moe_routing`

Routing of tokens to experts.

In short: logits (a row a token), used (2), normalize, capacity_factor. ssm_scan (Mamba, diagonal): a, b, c (lists), d, step, inputs, state, discretization zoh or euler_b

Keys: capacity_factor, logits, normalize (yes|no), used

```json
{"operation": "moe_routing", "params": {"logits": [[10.0, 0.0, 0.0, 0.0], [0.0, 10.0, 0.0, 0.0], [0.0, 0.0, 10.0, 0.0], [0.0, 0.0, 0.0, 10.0]], "used": 1}}
```

### `ssm_scan`

State space model, Mamba recurrence.

Keys: a, b, c, d, discretization (zoh|euler_b), inputs, state, step

```json
{"operation": "ssm_scan", "params": {"a": [-1], "b": [2], "c": [1], "step": 0.5, "inputs": [1, 0], "discretization": "euler_b"}}
```

### `image_patches`

Image tokens of a vision model, patches.

In short: height, width, patch, merge, channels, hidden, frames, frame_patch, class_tokens, max_tokens

Keys: channels, class_tokens, frame_patch, frames, height, hidden, max_tokens, merge, patch, width

```json
{"operation": "image_patches", "params": {"height": 224, "width": 224, "patch": 16, "class_tokens": 1, "hidden": 768}}
```
