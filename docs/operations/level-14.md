# Level 14: theoretical physics

[All the levels](README.md). Generated page.

## `math_physics`

### `thermo_relations`

Partial derivatives of thermodynamics, Maxwell relations, Legendre transforms.

Keys: expr = a potential or an equation of state, potential = U (of S, V), H (of S, p), A (of T, V), G (of T, p), S (of U, V, N), Omega (grand potential of T, V, mu) or eos (p of V, T); optional at = numbers for the symbols

```json
{"operation": "thermo_relations", "params": {"potential": "A", "expr": "A = -n*R*T*log(V) - c*T**2/2", "at": {"n": 2, "R": 8.314, "c": 0.5, "T": 300, "V": 4}}}
```

### `wavefunction`

Quantum wave function: normalization, expectation values, probability.

Keys: expr = Psi (with I; t is the time), variables = space variables (at most 6); optional bounds [[x, a, b], ...] (constants), momentum_space, potential_energy, masses (one per variable)

```json
{"operation": "wavefunction", "params": {"expr": "sqrt(30)*x*(1-x)", "variables": ["x"], "bounds": [["x", 0, 0.25]]}}
```

### `lagrangian`

Equations of motion from the Lagrangian or Hamiltonian, pendulum.

Keys: expr = L, or kinetic_energy (and potential_energy) for L = T - V, with x' for dx/dt; variables = generalized coordinates (at most 6, functions of t); optional domain (real or positive constants), path = {coordinate: expression of t} with bounds [t1, t2]

```json
{"operation": "lagrangian", "params": {"expr": "m*l**2*theta'**2/2 + m*g*l*cos(theta)", "kinetic_energy": "m*l**2*theta'**2/2", "variables": ["theta"], "potential_energy": "-m*g*l*cos(theta)"}}
```

### `central_force`

Orbit in a central force, scattering angle.

Keys: orbit = r(theta), or force = F(r) (negative = attractive) with optional ics for u = 1/r (e.g. {"u(0)": 0.5, "u'(0)": 0}); mu = (reduced) mass, l = angular momentum, other names positive constants

```json
{"operation": "central_force", "params": {"orbit": "p/(1+e*cos(theta))"}}
```

### `born_scattering`

Quantum scattering, Born approximation, cross section.

Keys: potential_energy = V(r), r the distance, every other name a positive constant (q, k, theta, mu, hbar are names of the result); optional at = numbers > 0 for every constant, mu, hbar and q, or k and theta (radians, 0 < theta <= pi)

```json
{"operation": "born_scattering", "params": {"potential_energy": "V0*exp(-r/a)/r"}}
```
