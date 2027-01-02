# Level 32: number formats and quantization: fp8, bf16, scales and zero points, GGUF, NF4, noise, GPTQ, sparsity

[All the levels](README.md). Generated page.

## `quantization`

### `float_format`

Floating point format, bits, range, precision.

In short: format fp64, fp32, fp16, bf16, fp8_e5m2, fp8_e4m3, fp6_e3m2, fp6_e2m3 or fp4_e2m1, or exponent_bits and mantissa_bits with special (ieee, one_nan, none)

Keys: exponent_bits, format (fp64|fp32|fp16|bf16|fp8_e5m2|fp8_e4m3|fp6_e3m2|fp6_e2m3|fp4_e2m1), mantissa_bits, special (ieee|one_nan|none), value

```json
{"operation": "float_format", "params": {"format": "fp8_e5m2", "value": -2.925e-05}}
```

### `quantize_values`

Quantize numbers to few bits, scale and zero point.

In short: values (list), bits, mode symmetric (GGUF Q8_0), zero_point (uint8), min_max (Q4_1) or signed_max (Q4_0), group_size, scale_format exact or fp16

Keys: bits, group_size, mode (symmetric|zero_point|min_max|signed_max), scale_format (exact|fp16), values

```json
{"operation": "quantize_values", "params": {"values": [-1, 0, 0.5, 3], "bits": 8, "mode": "zero_point"}}
```

### `codebook_quantize`

Codebook quantization, k-means.

In short: values, code nf4, fp4_e2m1, ternary or levels (with levels, a list), scale, group_size

Keys: code (nf4|fp4_e2m1|ternary|levels), group_size, levels, scale, values

```json
{"operation": "codebook_quantize", "params": {"values": [1, 3, 10, 30], "code": "levels", "levels": [4, 1, 2], "scale": 1}}
```

### `quantized_size`

Size of a quantized model file, bits per weight.

In short: parameters (a number or a list), types (GGUF, as Q4_K, or a list), or bits with group_size, scale_bits, zero_bits, super_group, super_bits (double quantization); reference_bits (16), target_size

Keys: bits, group_size, parameters, reference_bits, scale_bits, super_bits, super_group, target_size, types, zero_bits

```json
{"operation": "quantized_size", "params": {"types": ["Q8_0", "F16"], "parameters": [30000000000.0, 2000000000.0], "target_size": [32, "GiB"], "reference_bits": 32}}
```

### `quantization_noise`

Quantization noise, signal to noise.

In short: bits or levels, distribution gaussian, laplace, uniform or sine, std, clip (the best one if missing)

Keys: bits, clip, distribution (gaussian|laplace|uniform|sine), levels, std

```json
{"operation": "quantization_noise", "params": {"levels": 6, "distribution": "gaussian", "std": 0.02, "clip": 0.05}}
```

### `requantize_multiplier`

Integer multiplier for requantization.

In short: input_scale, weight_scale, output_scale, accumulators, zero_point, low, high. dot_product_width (overflow of integer kernels): terms, bits_a, bits_b, kind_a and kind_b signed, symmetric or unsigned, accumulator_bits

Keys: accumulators, high, input_scale, low, output_scale, weight_scale, zero_point

```json
{"operation": "requantize_multiplier", "params": {"input_scale": 3, "weight_scale": 1, "output_scale": 1, "accumulators": [5], "low": 0, "high": 255}}
```

### `dot_product_width`

Bits needed by an integer dot product.

Keys: accumulator_bits, bits_a, bits_b, kind_a, kind_b, terms

```json
{"operation": "dot_product_width", "params": {"terms": 7, "bits_a": 4, "bits_b": 3, "kind_a": "symmetric", "kind_b": "symmetric", "accumulator_bits": 9}}
```

### `gptq_row`

GPTQ quantization of a row.

In short: weights, inputs (samples, a list of rows), bits, scale, damping (0.01)

Keys: bits, damping, inputs, scale, weights

```json
{"operation": "gptq_row", "params": {"weights": [0.9, -0.33, 0.1], "inputs": [[1, 0, 0], [0, 1, 0], [0, 0, 1]], "bits": 4, "scale": 0.2, "damping": 0}}
```

### `smoothquant_scales`

SmoothQuant scales.

In short: activation_max, weight_max (a value a channel), alpha (0.5). sparse_storage (pruning): rows, columns, sparsity (0-1), value_bits, pointer_bits

Keys: activation_max, alpha, weight_max

```json
{"operation": "smoothquant_scales", "params": {"activation_max": [100, 1, 4], "weight_max": [0.5, 2, 1], "alpha": 1}}
```

### `sparse_storage`

Memory of a sparse matrix.

Keys: columns, pointer_bits, rows, sparsity, value_bits

```json
{"operation": "sparse_storage", "params": {"rows": 64, "columns": 100, "value_bits": 8, "pointer_bits": 16, "sparsity": 0.4775}}
```
