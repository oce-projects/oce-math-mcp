# Level 5: vector calculus and optimization

[All the levels](README.md). Generated page.

## `math_vector`

### `gradient`

Gradient of a scalar field.

Keys: expr, variables

```json
{"operation": "gradient", "params": {"expr": "x**2*y + z**3", "variables": ["x", "y", "z"], "at": {"x": 1, "y": 2, "z": 0.5}}}
```

### `divergence`

Divergence of a vector field.

Keys: vector_field, variables, at

```json
{"operation": "divergence", "params": {"vector_field": ["x*y", "y*z", "z*x"], "variables": ["x", "y", "z"], "at": {"x": 1, "y": 2, "z": 0.5}}}
```

### `curl`

Curl of a vector field, rotor.

Keys: vector_field, variables, at

```json
{"operation": "curl", "params": {"vector_field": ["x*y", "y*z", "z*x"], "variables": ["x", "y", "z"], "at": {"x": 1, "y": 2, "z": 0.5}}}
```

### `laplacian`

Laplacian of a scalar field.

Keys: expr, variables, at

```json
{"operation": "laplacian", "params": {"expr": "x**2*y + z**3", "variables": ["x", "y", "z"], "at": {"x": 1, "y": 2, "z": 0.5}}}
```

### `jacobian`

Jacobian matrix of a transformation.

Keys: expr, variables, at

```json
{"operation": "jacobian", "params": {"expr": "x*cos(y); x^2 + y*z; y*exp(z)", "variables": ["x", "y", "z"], "at": {"x": 1, "y": 2, "z": 0.5}}}
```

### `hessian`

Hessian matrix, second derivatives.

Keys: expr, variables

```json
{"operation": "hessian", "params": {"expr": "x**2*y", "variables": ["x", "y"], "at": {"x": 1, "y": 2}}}
```

### `line_integral`

Line integral along a curve, work of a field.

Keys: expr curve "x=cos(t); y=sin(t); z=0", variables ["t"], bounds [a, b], vector_field (3 components: work; 1 component: scalar field integral in ds)

```json
{"operation": "line_integral", "params": {"expr": "x=cos(t); y=sin(t); z=0", "variables": ["t"], "bounds": [0, "2*pi"], "vector_field": ["-y", "x", "0"]}}
```

### `surface_integral`

Flux through a surface, surface integral.

Keys: expr surface "x=...; y=...; z=...", bounds [[u,a,b],[v,c,d]], vector_field (3: flux; 1: scalar field in dS)

```json
{"operation": "surface_integral", "params": {"expr": "x=sin(u)*cos(v); y=sin(u)*sin(v); z=cos(u)", "bounds": [["u", 0, "pi"], ["v", 0, "2*pi"]], "vector_field": ["x", "y", "z"]}}
```

### `lagrange_optimize`

Maximum or minimum with constraints, Lagrange multipliers.

Keys: expr objective, constraints (equalities; inequalities with KKT, at most 4), variables

```json
{"operation": "lagrange_optimize", "params": {"expr": "x + y", "constraints": ["x**2 + y**2 = 1"], "variables": ["x", "y"]}}
```

### `optimize_num`

Numerical minimum or maximum of a function of several variables.

Keys: as math_numeric.minimize; numeric_samples = starting point

```json
{"operation": "optimize_num", "params": {"expr": "(x - 1)**2 + (y - 2)**2", "variables": ["x", "y"]}}
```
