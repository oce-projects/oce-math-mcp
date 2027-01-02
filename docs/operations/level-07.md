# Level 7: numerical methods and plots

[All the levels](README.md). Generated page.

## `math_numeric`

### `evalf`

Numerical value of an expression with many digits.

Keys: expr, digits

```json
{"operation": "evalf", "params": {"expr": "pi", "digits": 50}}
```

### `nsum`

Numerical sum of a series.

Keys: expr, variables ["n"], bounds [a, b] ("oo" allowed), digits

```json
{"operation": "nsum", "params": {"expr": "1/n**2", "variables": ["n"], "bounds": [1, "oo"], "digits": 20}}
```

### `quad`

Numerical integral.

Keys: expr, variables, bounds [a, b] or [[x,a,b],[y,c,d]] (the first bound is the innermost integral), digits. With 3 or more variables and digits <= 15 the integral is nested QUADPACK (scipy nquad) in double precision, with a warning; the first QUADPACK warning is a MATH_ERROR (D121). With more digits, or 1 or 2 variables, nested mpmath quad

```json
{"operation": "quad", "params": {"expr": "1", "bounds": [["x", 0, 1], ["y", 0, 1], ["z", 0, 1]], "digits": 20}}
```

### `root`

Numerical root, zero of a function in an interval.

Keys: expr (equations with ;), variables, x0 or bounds [lo, hi] for brentq

```json
{"operation": "root", "params": {"expr": "cos(x) = x", "variables": ["x"], "bounds": [0, 1]}}
```

### `minimize`

Numerical minimum of a function.

Keys: expr, variables, x0, bounds, constraints, method, direction

```json
{"operation": "minimize", "params": {"expr": "(1 - x)**2 + 100*(y - x**2)**2", "variables": ["x", "y"], "x0": [-1, 1]}}
```

### `linprog`

Linear programming, optimal mix with constraints.

Keys: expr linear objective, linear constraints, variables, bounds, direction, integer

```json
{"operation": "linprog", "params": {"expr": "3*x + 2*y", "constraints": ["x + y <= 4", "x + 3*y <= 6", "x >= 0", "y >= 0"], "variables": ["x", "y"], "direction": "maximize"}}
```

### `ode_ivp`

Numerical solution of differential equations from initial values, simulation in time, trajectory.

Keys: expr right-hand sides "y2; -y1", variables ["t","y1","y2"], x0 initial state, bounds [t0, t1], method, samples, events (section 6.1)

```json
{"operation": "ode_ivp", "params": {"expr": "v; -x", "variables": ["t", "x", "v"], "x0": [1, 0], "bounds": [0, 10], "events": [{"expr": "x", "terminal": false}]}}
```

### `polyroots`

Numerical roots of a polynomial.

Keys: expr, variables, digits

```json
{"operation": "polyroots", "params": {"expr": "x**2 - 2", "variables": ["x"], "digits": 30}}
```

### `identify`

Recognise a closed form from a decimal number.

Keys: expr (numeric value), digits

```json
{"operation": "identify", "params": {"expr": "1.6180339887498948482"}}
```

### `curve_fit`

Fit a curve to measured points, least squares, interpolation of data.

Keys: expr model, variables ["x"] (the other letters are the parameters), data_x, data_y, x0

```json
{"operation": "curve_fit", "params": {"expr": "a*exp(b*x)", "variables": ["x"], "data_x": [0, 0.5, 1, 1.5, 2, 2.5, 3], "data_y": [2.0, 2.568, 3.297, 4.234, 5.437, 6.981, 8.963], "x0": [1, 1]}}
```

### `plot`

Plot, graph of a function.

Keys: expr (up to 5 functions with ;), variables, bounds [a, b], y_bounds, samples, digits (section 6.2)

```json
{"operation": "plot", "params": {"expr": "exp(-(x - 0.3)**2/1e-5)", "bounds": [0, 1], "y_bounds": [0, 0.1]}}
```
