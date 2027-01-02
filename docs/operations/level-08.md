# Level 8: number theory

[All the levels](README.md). Generated page.

## `number_primes`

### `is_prime`

Is a number prime.

Keys: n

```json
{"operation": "is_prime", "params": {"n": "170141183460469231731687303715884105727"}}
```

### `factorint`

Prime factors of an integer, factorization.

Keys: n

```json
{"operation": "factorint", "params": {"n": 360}}
```

### `divisors`

Divisors of an integer.

Keys: n, limit

```json
{"operation": "divisors", "params": {"n": 28}}
```

### `totient`

Euler totient function.

Keys: n

```json
{"operation": "totient", "params": {"n": 36}}
```

### `mobius`

Moebius function.

Keys: n

```json
{"operation": "mobius", "params": {"n": "30"}}
```

### `next_prime`

Next prime number.

Keys: n

```json
{"operation": "next_prime", "params": {"n": "100"}}
```

### `prev_prime`

Previous prime number.

Keys: n

```json
{"operation": "prev_prime", "params": {"n": "100"}}
```

### `nth_prime`

N-th prime number.

Keys: n

```json
{"operation": "nth_prime", "params": {"n": 1}}
```

### `prime_pi`

How many primes up to a number.

Keys: n

```json
{"operation": "prime_pi", "params": {"n": "1000"}}
```

### `primerange`

List of the primes in a range.

Keys: n (start), m (end, excluded), limit

```json
{"operation": "primerange", "params": {"n": 10, "m": 30}}
```

## `number_modular`

### `mod_pow`

Power modulo, remainder of a large power.

Keys: n base, k exponent, m modulus

```json
{"operation": "mod_pow", "params": {"n": 2, "k": 1000000000000000000, "m": 1000000007}}
```

### `mod_inv`

Inverse modulo.

Keys: n, m

```json
{"operation": "mod_inv", "params": {"n": 17, "m": 3120}}
```

### `sqrt_mod`

Square root modulo a prime.

Keys: n, m

```json
{"operation": "sqrt_mod", "params": {"n": 2, "m": 7}}
```

### `discrete_log`

Discrete logarithm.

Keys: n value, k base, m modulus

```json
{"operation": "discrete_log", "params": {"n": 13, "k": 3, "m": 17}}
```

### `primitive_root`

Primitive root modulo.

Keys: n (order: n, m)

```json
{"operation": "primitive_root", "params": {"n": "23"}}
```

### `multiplicative_order`

Multiplicative order modulo.

Keys: n, m

```json
{"operation": "multiplicative_order", "params": {"n": "2", "m": "7"}}
```

### `legendre`

Legendre symbol, quadratic residue.

Keys: n, m

```json
{"operation": "legendre", "params": {"n": 2, "m": 7}}
```

### `jacobi`

Jacobi symbol.

Keys: n, m

```json
{"operation": "jacobi", "params": {"n": "5", "m": "21"}}
```

### `crt`

Chinese remainder theorem, system of congruences.

Keys: values (remainders), moduli

```json
{"operation": "crt", "params": {"values": [2, 3, 2], "moduli": [3, 5, 7]}}
```

## `number_integers`

### `gcd`

Greatest common divisor.

Keys: values or n, m

```json
{"operation": "gcd", "params": {"values": [84, 36, 120]}}
```

### `lcm`

Least common multiple.

Keys: values

```json
{"operation": "lcm", "params": {"values": ["12", "18", "30"]}}
```

### `gcd_ext`

Extended Euclid, Bezout coefficients.

Keys: n, m

```json
{"operation": "gcd_ext", "params": {"n": 240, "m": 46}}
```

### `diophantine`

Integer solutions of an equation, Diophantine.

Keys: expr, variables

```json
{"operation": "diophantine", "params": {"expr": "3*x + 5*y = 1", "variables": ["x", "y"]}}
```

### `continued_fraction`

Continued fraction, best rational approximation of a number.

Keys: expr or n, m (n/m), limit

```json
{"operation": "continued_fraction", "params": {"expr": "sqrt(7)"}}
```

### `partitions`

Number of partitions of an integer.

Keys: n

```json
{"operation": "partitions", "params": {"n": 100}}
```

### `digits`

Digits of a number in a base, binary, hexadecimal conversion.

Keys: n, k base (default 10)

```json
{"operation": "digits", "params": {"n": 1267650600228229401496703205376}}
```
