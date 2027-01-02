# Level 1: basic arithmetic and checking

[All the levels](README.md). Generated page.

## `math_eval`

### `math_eval`

Plain arithmetic, percentages, logarithms, trigonometry, unit conversion, mean, statistics, physical constants.

In short: Exact arithmetic and scalar functions: Decimal/Fraction/float modes, logs, roots, trig in rad and deg, hyperbolic, combinatorics, statistics and distributions, Italian finance (VAT, withholding, loans, NPV, IRR, DCF), unit conversion, CODATA physical constants via const("h").

Keys: expr, variables, exact_mode, precision, show_steps

```json
{"operation": "math_eval", "params": {"expr": "unit_convert(250, 'bar', 'Pa')"}}
```

## `math_verify`

### `equivalent`

Check that two expressions are equal.

Keys: expr, expected, variables, samples, tolerance, domain

```json
{"operation": "equivalent", "params": {"expr": "sin(qwzk)**2", "expected": "1-cos(qwzk)**2"}}
```

### `check_solution`

Check the solution of an equation.

Keys: expr (equations with ;), solution

```json
{"operation": "check_solution", "params": {"expr": "diff(A, x, 2) + diff(A, y, 2) + diff(A, z, 2) - diff(A, t, 2)/v**2 = 0", "solution": {"A": "exp(-(x - 2*v*t)**2)"}}}
```

### `check_derivative`

Check a derivative.

Keys: expr f, expected f', variables

```json
{"operation": "check_derivative", "params": {"expr": "x**3", "expected": "3*x**2", "variables": ["x"]}}
```

### `check_antiderivative`

Check an integral, antiderivative.

Keys: expr F, expected f, variables

```json
{"operation": "check_antiderivative", "params": {"expr": "x*log(x) - x", "expected": "log(x)", "variables": ["x"]}}
```

### `check_numeric`

Check a numerical result against an expression.

Keys: expr (exact expression), expected (stated value), tolerance (relative)

```json
{"operation": "check_numeric", "params": {"expr": "sqrt(2)", "expected": "1.41421356", "tolerance": 1e-08}}
```

### `check_inequality`

Check an inequality.

Keys: expr inequality, variables, samples, domain

```json
{"operation": "check_inequality", "params": {"expr": "a**2 >= a", "variables": ["a"], "domain": "real", "samples": 200}}
```

### `check_units`

Check the units of a formula, dimensional analysis.

Keys: expr formula or equation, units (unit of each variable), expected optional (section 7.1)

```json
{"operation": "check_units", "params": {"expr": "p + 0.5*rho*v**2 + rho*g*h", "units": {"p": "Pa", "rho": "kg/m3", "v": "m/s", "g": "m/s2", "h": "m"}, "expected": "kPa"}}
```

## `projects`

### `project_list`

List of the guided projects.

In short: the projects, by profession or by English words in search

Keys: profession, search

```json
{"operation": "project_list", "params": {"search": "pump"}}
```

### `project_guide`

What to ask the user for a guided project.

In short: id: the inputs to ask the user, the steps and why, what is not computed

Keys: id

```json
{"operation": "project_guide", "params": {"id": "well_pump"}}
```

### `project_run`

Run a guided project step by step.

In short: id and values {input: value}: runs every step; use_examples yes only for a demonstration

Keys: id, use_examples (no|yes), values

```json
{"operation": "project_run", "params": {"id": "well_pump", "use_examples": "yes"}}
```

### `chain_run`

Run a chain of calculations, each result goes to the next.

In short: steps [{"name": "pipe", "operation": "fluid_pipe", "params": {...}}, {"name": "pump", "operation": "pump_system", "params": {"mode": "power", "H": "$pipe.h_friction", ...}}]; "$name.field" is a result of an earlier step; tool for a step outside eng_calc, such as math_eval with expr and variables

Keys: steps

```json
{"operation": "chain_run", "params": {"steps": [{"name": "a", "tool": "math_eval", "params": {"expr": "30+h", "variables": {"h": 1.5}}}, {"name": "b", "operation": "pump_system", "params": {"mode": "power", "Q": 0.001, "H": "$a.float", "rho": 1000, "eta": 0.55}}]}}
```
