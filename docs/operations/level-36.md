# Level 36: sampling and quality: temperature, top-p, min-p, beams, perplexity, calibration, model comparison, BLEU, pass@k

[All the levels](README.md). Generated page.

## `sampling_quality`

### `sampling_distribution`

Sampling with temperature, top-k, top-p.

In short: logits or probabilities (list), tokens (names), temperature, top_k, top_p, min_p, typical_p, order temperature_first or temperature_last (llama.cpp), previous (times each token appeared) with repetition_penalty, presence_penalty, frequency_penalty

Keys: frequency_penalty, logits, min_p, order (temperature_first|temperature_last), presence_penalty, previous, probabilities, repetition_penalty, temperature, tokens, top_k, top_p, typical_p

```json
{"operation": "sampling_distribution", "params": {"logits": [2.0, -1.0, 0.5], "previous": [2, 1, 0], "repetition_penalty": 1.25, "presence_penalty": 0.3, "frequency_penalty": 0.1}}
```

### `perplexity`

Perplexity of a language model.

In short: log_probabilities, probabilities or loss, base e, 2 or 10, tokens, characters. distribution_distance (KL, Jensen-Shannon): p and q, or p_logits and q_logits

Keys: base (e|2|10), characters, log_probabilities, loss, probabilities, tokens

```json
{"operation": "perplexity", "params": {"probabilities": [0.5, 0.25, 0.125, 0.5], "characters": 14}}
```

### `distribution_distance`

Distance between distributions, KL divergence, perplexity.

Keys: p, p_logits, q, q_logits

```json
{"operation": "distribution_distance", "params": {"p_logits": [1, 2, 3], "q_logits": [11, 12, 13]}}
```

### `beam_search`

Beam search decoding of a sequence model.

In short: start, transitions (a row a token), length, beams (2), length_penalty, end

Keys: beams, end, length, length_penalty, start, transitions

```json
{"operation": "beam_search", "params": {"start": [0.7, 0, 0.3], "transitions": [[0.6, 0, 0.4], [0, 0, 1], [0, 0, 1]], "length": 3, "beams": 9, "end": 3}}
```

### `calibration`

Calibration of a classifier, expected error.

In short: confidences, correct (1 or 0), bins (10). compare_models (are two scores really different; McNemar): a and b (1 or 0 for the same questions), or both, only_a, only_b, neither; confidence (0.95). arena_rating (Elo): rating_a, rating_b, score, k_factor, or wins (table), names, mean_rating. text_overlap (BLEU, ROUGE, edit distance): candidate, references, unit word or character, case keep or ignore, max_n (4)

Keys: bins, confidences, correct

```json
{"operation": "calibration", "params": {"confidences": [0.8, 0.4], "correct": [1, 0]}}
```

### `compare_models`

Compare two models on the same questions, significance.

Keys: a, b, both, confidence, neither, only_a, only_b

```json
{"operation": "compare_models", "params": {"both": 0, "only_a": 9, "only_b": 0, "neither": 0, "confidence": 0.999}}
```

### `arena_rating`

Elo rating of models from matches.

Keys: k_factor, mean_rating, names, rating_a, rating_b, score, wins

```json
{"operation": "arena_rating", "params": {"wins": [[0, 7, 9, 3], [3, 0, 6, 4], [1, 4, 0, 5], [2, 2.5, 3, 0]], "names": ["a", "b", "c", "d"], "mean_rating": 1000}}
```

### `text_overlap`

BLEU and ROUGE overlap of texts.

Keys: candidate, case (keep|ignore), max_n, references, unit (word|character)

```json
{"operation": "text_overlap", "params": {"candidate": "Kitten", "references": ["sitting", "xxxxxxxx"], "unit": "character", "case": "ignore"}}
```

### `pass_at_k`

Pass at k of generated code.

In short: samples, correct, k, or probability. judge_agreement (kappa): table, or a and b (labels), weights none, linear or quadratic

Keys: correct, k, probability, samples

```json
{"operation": "pass_at_k", "params": {"samples": [6, 5, 7], "correct": [2, 0, 6], "k": 1}}
```

### `judge_agreement`

Agreement between judges, Cohen kappa.

Keys: a, b, table, weights (none|linear|quadratic)

```json
{"operation": "judge_agreement", "params": {"a": [1, 2, 3, 3, 10, 2, 1], "b": [1, 3, 3, 1, 10, 2, 2], "weights": "quadratic"}}
```
