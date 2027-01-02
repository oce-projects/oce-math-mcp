# Level 37: training: optimizers, schedules, memory, time and cost, scaling laws, LoRA, distillation, DPO, PPO, GRPO, merging

[All the levels](README.md). Generated page.

## `model_training`

### `optimizer_step`

One step of Adam or SGD.

In short: parameters (list), gradients (a list, or a list of steps), optimizer sgd, adam, adamw or lion, learning_rate, momentum, nesterov, beta1, beta2, epsilon, weight_decay, max_norm (clipping)

Keys: beta1, beta2, epsilon, gradients, learning_rate, max_norm, momentum, nesterov, optimizer (sgd|adam|adamw|lion), parameters, weight_decay

```json
{"operation": "optimizer_step", "params": {"parameters": [0, 0], "gradients": [[3, 4], [0.3, 0.4]], "optimizer": "sgd", "learning_rate": 1, "max_norm": 1}}
```

### `learning_rate_schedule`

Learning rate schedule, warm-up, cosine.

In short: kind cosine, linear, constant, step, exponential, inverse_sqrt or polynomial, peak, minimum, warmup, total, every, factor, power, steps (list)

Keys: every, factor, kind (cosine|linear|constant|step|exponential|inverse_sqrt|polynomial), minimum, peak, power, steps, total, warmup

```json
{"operation": "learning_rate_schedule", "params": {"kind": "constant", "peak": 0.001, "warmup": 10, "total": 110, "steps": [0, 5, 10, 35, 60, 110], "minimum": 0.0001}}
```

### `training_run`

Duration and cost of the training of a model.

In short: examples, tokens_per_example, batch, accumulation, cards, epochs, parameters or operations_per_token, compute ([50, "TFLOPS"]), efficiency, card_power, energy_price, card_price_per_hour, reference_batch, reference_rate, scaling linear or sqrt

Keys: accumulation, batch, card_power, card_price_per_hour, cards, compute, efficiency, energy_price, epochs, examples, operations_per_token, parameters, reference_batch, reference_rate, scaling (linear|sqrt), tokens_per_example

```json
{"operation": "training_run", "params": {"examples": 100000, "batch": 8, "accumulation": 4, "cards": 2, "epochs": 3, "reference_batch": 16, "reference_rate": 0.0001, "scaling": "sqrt", "tokens_per_example": 500, "operations_per_token": 7}}
```

### `training_memory`

Memory needed to train or fine-tune a model.

In short: parameters, trainable, weight_bits, gradient_bits, master_bits, state_bits, states, layers, hidden, heads, sequence, batch, activation_bits, checkpointing none, selective or full, cards, zero_stage (0-3), available. scaling_law (Chinchilla): two of parameters, tokens, operations, or operations alone; e, a, b, alpha, beta

Keys: activation_bits, available, batch, cards, checkpointing (none|selective|full), gradient_bits, heads, hidden, layers, master_bits, parameters, sequence, state_bits, states, trainable, weight_bits, zero_stage

```json
{"operation": "training_memory", "params": {"parameters": 8000000000.0, "trainable": 100000000.0, "weight_bits": 4, "gradient_bits": 32, "available": [10, "GB"]}}
```

### `scaling_law`

Training size, scaling laws, Chinchilla.

Keys: a, alpha, b, beta, e, operations, parameters, tokens

```json
{"operation": "scaling_law", "params": {"parameters": 100, "tokens": 100, "e": 1, "a": 2, "b": 3, "alpha": 0.5, "beta": 0.5}}
```

### `lora_size`

Size of a LoRA adapter, trainable parameters.

In short: shapes [[inputs, outputs], ...], copies, rank, alpha, rank_scaling, parameters, bits

Keys: alpha, bits, copies, parameters, rank, rank_scaling (rank|sqrt_rank), shapes

```json
{"operation": "lora_size", "params": {"shapes": [[4096, 4096], [4096, 1024]], "copies": 32, "rank": 16, "alpha": 32, "parameters": 8000000000.0}}
```

### `distillation_loss`

Knowledge distillation loss.

In short: teacher_logits, student_logits, temperature, label, soft_weight. preference_loss (DPO): chosen, rejected, reference_chosen, reference_rejected (log-probabilities), beta, label_smoothing

Keys: label, soft_weight, student_logits, teacher_logits, temperature

```json
{"operation": "distillation_loss", "params": {"teacher_logits": [2.0, 0.5, -1.0], "student_logits": [1.0, 1.2, 0.0], "temperature": 3, "label": 1, "soft_weight": 0.7}}
```

### `preference_loss`

DPO preference loss.

Keys: beta, chosen, label_smoothing, reference_chosen, reference_rejected, rejected

```json
{"operation": "preference_loss", "params": {"chosen": [-1], "rejected": [-2], "reference_chosen": [-1], "reference_rejected": [-2]}}
```

### `advantages`

Advantage estimation in reinforcement learning.

In short: rewards, values (GAE) or none (GRPO), gamma, lam, kind gae or group, final_value

Keys: final_value, gamma, kind (gae|group), lam, rewards, values

```json
{"operation": "advantages", "params": {"rewards": [1.0, 0.0, -2.0, 3.0], "values": [0.5, 1.0, 0.2, -0.3], "gamma": 0.9, "lam": 0.8, "final_value": 0.7}}
```

### `ppo_loss`

PPO loss of reinforcement learning.

In short: new, old, advantages, clip, normalize

Keys: advantages, clip, new, normalize, old

```json
{"operation": "ppo_loss", "params": {"new": [-1.0, -2.0, -0.5, -1.0], "old": [-1.5, -1.5, -0.55, -1.8], "advantages": [1.0, 2.0, -1.0, -2.0], "clip": 0.1}}
```

### `model_merge`

Merge the weights of models.

In short: models (rows), weights, method average, slerp (t) or task (base)

Keys: base, method (average|slerp|task), models, t, weights

```json
{"operation": "model_merge", "params": {"models": [[1.0, 0.0, 2.0], [0.0, 3.0, 2.0]], "method": "task", "base": [0, 0, 1], "weights": [1, -0.5]}}
```

### `checkpoint_interval`

Best interval between checkpoints.

In short: save_time, failure_time (of a machine), machines, restart_time, interval, work_time

Keys: failure_time, interval, machines, restart_time, save_time, work_time

```json
{"operation": "checkpoint_interval", "params": {"save_time": 5.0, "failure_time": 2000, "machines": 10, "restart_time": 10.0, "interval": 60.0, "work_time": 6000}}
```
