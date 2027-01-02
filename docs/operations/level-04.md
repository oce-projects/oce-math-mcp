# Level 4: calculus: derivatives, integrals, limits, series

[All the levels](README.md). Generated page.

## `math_calculus`

### `partial_diff`

Derivative of a function, partial derivatives, higher order.

Keys: expr, variables (order of differentiation, e.g. ["x","y","x"]), at

```json
{"operation": "partial_diff", "params": {"expr": "exp(x*y)*sin(x)", "variables": ["x", "y"], "at": {"x": 1, "y": 2}}}
```

### `integrate`

Integral of a function, definite or indefinite, area under a curve.

Keys: expr, variables, bounds [a, b] optional ("-oo", "oo" allowed)

```json
{"operation": "integrate", "params": {"expr": "hermite(3, x)**2*exp(-x**2)", "variables": ["x"], "bounds": ["-oo", "oo"]}}
```

### `multi_integrate`

Double and triple integrals, volume.

Keys: expr, bounds [[x,a,b],[y,c,d],...] (the first is the innermost), coords

```json
{"operation": "multi_integrate", "params": {"expr": "exp(-x**2 - y**2)", "bounds": [["x", "-oo", "oo"], ["y", "-oo", "oo"]], "coords": "cartesian"}}
```

### `limit`

Limit of a function.

Keys: expr, variables, bounds [point, dir] with dir "+", "-", "+-"

```json
{"operation": "limit", "params": {"expr": "(1 + 1/n)**n", "variables": ["n"], "bounds": ["oo"]}}
```

### `series`

Taylor and Maclaurin series expansion.

Keys: expr, variables, bounds [x0] (default 0), order = order of the remainder

```json
{"operation": "series", "params": {"expr": "exp(x)", "variables": ["x"], "order": 4}}
```

### `summation`

Sum of a series, finite or infinite, closed form.

Keys: expr term, variables ["n"], bounds [a, b] (b can be "oo")

```json
{"operation": "summation", "params": {"expr": "1/k**2", "variables": ["k"], "bounds": [1, "oo"]}}
```

### `function_study`

Study of a function: domain, zeros, maxima, minima, asymptotes, inflections.

Keys: expr, variables

```json
{"operation": "function_study", "params": {"expr": "x**3 - 3*x", "variables": ["x"]}}
```

### `diff`

Derivative of an expression, of any order. Only with the tool `math_calculus`; with `calculate` use `partial_diff`, because there `diff` is the difference between two dates.
