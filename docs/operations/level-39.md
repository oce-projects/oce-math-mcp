# Level 39: neural networks: activations, backpropagation, convolutions, LSTM, confusion and ROC, diffusion, VAE, audio

[All the levels](README.md). Generated page.

## `neural_networks`

### `activation_value`

Activation function value, ReLU, sigmoid, GELU.

In short: x (a number or a list), function linear, relu, leaky_relu, elu, gelu, gelu_tanh, silu, sigmoid, tanh, softplus or mish, slope. network_pass (forward and backpropagation): input, layers [{"weights": rows, "bias": list, "activation": "relu"}, ...], target, loss squared, cross_entropy or binary (outputs are logits), learning_rate

Keys: function (linear|relu|leaky_relu|elu|gelu|gelu_tanh|silu|sigmoid|tanh|softplus|mish), slope, x

```json
{"operation": "activation_value", "params": {"x": [-2.3, -0.4, 0.7, 3.1], "function": "leaky_relu", "slope": 0.2}}
```

### `network_pass`

Forward pass and backpropagation of a small neural network.

Keys: input, layers, learning_rate, loss (squared|cross_entropy|binary), target

```json
{"operation": "network_pass", "params": {"input": [1, 1], "layers": [{"weights": [[1, 2]]}]}}
```

### `weight_init`

Initial weights of a network, Xavier, He.

In short: inputs, outputs, kernel, groups, method he, xavier or lecun, function, slope, layers

Keys: function (linear|relu|leaky_relu|tanh|sigmoid), groups, inputs, kernel, layers, method (he|xavier|lecun), outputs, slope

```json
{"operation": "weight_init", "params": {"inputs": 400, "outputs": 400, "method": "xavier", "function": "relu", "layers": 4}}
```

### `convolution_stack`

Convolution layers: output size, receptive field, parameters.

In short: size (1 to 3 sides), channels, layers [{"kernel": 3, "stride": 2, "padding": 1, "dilation": 1, "groups": 1, "channels": 64, "bias": "yes", "kind": "conv"}, ...] (kind conv, pool or transposed, with output_padding)

Keys: channels, layers, size

```json
{"operation": "convolution_stack", "params": {"size": 14, "channels": 8, "layers": [{"kernel": 4, "stride": 2, "padding": 1, "channels": 4, "kind": "transposed"}]}}
```

### `convolve_2d`

Convolution of an image with a kernel.

In short: image, kernel (rows), or pool max or mean with pool_size; stride, padding, dilation

Keys: dilation, image, kernel, padding, pool (max|mean), pool_size, stride

```json
{"operation": "convolve_2d", "params": {"image": [[1, 2, 3, 4], [5, 6, 7, 8], [-9, -1, -3, -2], [-4, -8, -6, -5]], "pool": "mean", "stride": 1, "pool_size": 3}}
```

### `recurrent_cell`

Recurrent cell, LSTM, GRU.

In short: kind lstm, gru or rnn, inputs (rows), input_weights, hidden_weights, bias, hidden, cell; or for the parameters input_size, hidden_size, layers, both_ways

Keys: bias, both_ways, cell, hidden, hidden_size, hidden_weights, input_size, input_weights, inputs, kind (lstm|gru|rnn), layers

```json
{"operation": "recurrent_cell", "params": {"input_size": 100, "hidden_size": 256, "layers": 2, "both_ways": "yes"}}
```

### `classification_scores`

Accuracy, precision, recall, F1, confusion matrix.

In short: table (rows true, columns predicted), or truth and predicted; beta

Keys: beta, predicted, table, truth

```json
{"operation": "classification_scores", "params": {"truth": ["a", "a", "b", "b"], "predicted": ["a", "c", "b", "b"]}}
```

### `roc_curve`

ROC curve, AUC.

In short: scores, labels (1 or 0), threshold

Keys: labels, scores, threshold

```json
{"operation": "roc_curve", "params": {"scores": [0.2, 0.5, 0.9], "labels": [0, 1, 1], "threshold": 0.5}}
```

### `diffusion_schedule`

Noise schedule of a diffusion model.

In short: kind linear, scaled_linear, cosine or flow, steps, beta_start, beta_end, at (steps), shift

Keys: at, beta_end, beta_start, kind (linear|scaled_linear|cosine|flow), shift, steps

```json
{"operation": "diffusion_schedule", "params": {"kind": "scaled_linear", "steps": 3, "beta_start": 0.01, "beta_end": 0.09, "at": [1, 2, 3]}}
```

### `diffusion_step`

One step of a diffusion model.

In short: sample, prediction, predicts noise, clean or velocity, alpha_bar, alpha_bar_next, eta (0 DDIM, 1 DDPM), noise, unconditional with guidance; or method flow with sigma, sigma_next

Keys: alpha_bar, alpha_bar_next, eta, guidance, method (diffusion|flow), noise, prediction, predicts (noise|clean|velocity), sample, sigma, sigma_next, unconditional

```json
{"operation": "diffusion_step", "params": {"sample": [0.8, -1.2], "prediction": [0.3, 0.5], "alpha_bar": 0.57, "alpha_bar_next": 0.6, "eta": 1, "noise": [1, -1]}}
```

### `vae_loss`

Loss of a variational autoencoder.

In short: mean, log_variance, input, output, reconstruction squared or binary, beta, noise

Keys: beta, input, log_variance, mean, noise, output, reconstruction (squared|binary)

```json
{"operation": "vae_loss", "params": {"mean": [0.5, 0.0], "log_variance": [-1.0, 0.0], "input": [1, 0.5], "output": [0.8, 0.1], "reconstruction": "binary"}}
```

### `audio_frames`

Audio frames, spectrogram, mel bands.

In short: duration, sample_rate ([16, "kHz"]), window and hop (samples or [25, "ms"]), fft_size, centered, mel_bands, low, high, mel_scale htk or slaney, reduction, bits

Keys: bits, centered, duration, fft_size, high, hop, low, mel_bands, mel_scale (htk|slaney), reduction, sample_rate, window

```json
{"operation": "audio_frames", "params": {"duration": 30, "sample_rate": [16, "kHz"], "window": [25, "ms"], "hop": [10, "ms"], "fft_size": 512}}
```
