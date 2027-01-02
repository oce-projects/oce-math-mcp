# Level 3: algebra: equations, systems, matrices, polynomials

[All the levels](README.md). Generated page.

## `math_algebra`

### `solve`

Solve an equation in one unknown, exact roots.

Keys: expr (equation or expression = 0), variables, domain

```json
{"operation": "solve", "params": {"expr": "2*x^2 - 11*x + 5 < 0", "variables": ["x"]}}
```

### `solve_system`

System of several equations, linear or not, unknowns.

Keys: expr with ;, variables, domain

```json
{"operation": "solve_system", "params": {"expr": "[\"x**2 + y**2 = 41\", \"x*y = 20\"]", "variables": ["x", "y"]}}
```

### `inequality`

Solve an inequality, intervals.

Keys: expr, variables

```json
{"operation": "inequality", "params": {"expr": "x**2 - 4 > 0", "variables": ["x"]}}
```

### `simplify`

Simplify an algebraic expression.

Keys: expr

```json
{"operation": "simplify", "params": {"expr": "(x**2 - 1)/(x - 1)"}}
```

### `factor`

Factor a polynomial or an expression.

Keys: expr

```json
{"operation": "factor", "params": {"expr": "x**3 - 6*x**2 + 11*x - 6"}}
```

### `expand`

Expand products and powers of an expression.

Keys: expr

```json
{"operation": "expand", "params": {"expr": "(x + 2)**3"}}
```

### `partial_fractions`

Split a rational function into partial fractions.

Keys: expr, variables

```json
{"operation": "partial_fractions", "params": {"expr": "1/(x**2 - 1)", "variables": ["x"]}}
```

### `polynomial`

Roots, division, greatest common divisor, coefficients of polynomials.

Keys: expr (two polynomials with ; for resultant and gcd), variables, poly_op

```json
{"operation": "polynomial", "params": {"expr": "x**2 - 1; x**2 + 2*x + 1", "variables": ["x"], "poly_op": "resultant"}}
```

### `complex_ops`

Complex numbers: modulus, argument, polar form, roots.

Keys: expr with I

```json
{"operation": "complex_ops", "params": {"expr": "3 + 4*I"}}
```

### `matrix`

Matrix: determinant, inverse, product, rank, eigenvalues, eigenvectors, linear system.

Keys: matrix_a, matrix_b (for solve, multiply, projection), matrix_op; for norm_p the norm goes in expr ("1", "2", "oo", "fro")

```json
{"operation": "matrix", "params": {"matrix_a": [[1, 2], [3, 4]], "matrix_b": [[5], [6]], "matrix_op": "solve"}}
```
