# Level 6: differential equations and transforms

[All the levels](README.md). Generated page.

## `math_ode_transforms`

### `ode`

Differential equation, exact solution.

Keys: expr (e.g. "y'' + y = 0"), variables ["y","x"] (dependent, then independent), ics, bounds [x0, x1] for the numerical case

```json
{"operation": "ode", "params": {"expr": "d^2y/dt^2 + 4*dy/dt + 13*y = 0", "variables": ["t", "y"], "ics": {"y(0)": 2, "y'(0)": 1}, "bounds": [0, 0.6]}}
```

### `laplace`

Laplace transform.

Keys: expr f(t), variables ["t","s"]

```json
{"operation": "laplace", "params": {"expr": "exp(-2*t)", "variables": ["t", "s"]}}
```

### `inv_laplace`

Inverse Laplace transform.

Keys: expr F(s), variables ["s","t"]

```json
{"operation": "inv_laplace", "params": {"expr": "1/(s**2 + 1)", "variables": ["s", "t"]}}
```

### `fourier_fft`

Fourier transform, FFT, spectrum of samples.

Keys: numeric_samples (FFT; bounds [sampling_frequency] optional) or expr, variables, bounds [-L, L], order = number of harmonics (symbolic series)

```json
{"operation": "fourier_fft", "params": {"expr": "x", "variables": ["x"], "bounds": ["-pi", "pi"], "order": 3}}
```

### `riccati_lqr`

Optimal control LQR, Riccati equation.

Keys: matrix_a, matrix_b, matrix_q, matrix_r, time

```json
{"operation": "riccati_lqr", "params": {"matrix_a": [[0, 1], [0, 0]], "matrix_b": [[0], [1]], "matrix_q": [[1, 0], [0, 1]], "matrix_r": [[1]]}}
```

### `recurrence`

Recurrence relation, sequence, closed form.

Keys: expr (e.g. "a(n) = a(n-1) + a(n-2)"), variables ["a","n"], ics

```json
{"operation": "recurrence", "params": {"expr": "a(n) = a(n-1) + a(n-2)", "variables": ["a", "n"], "ics": {"a(0)": 0, "a(1)": 1}}}
```
