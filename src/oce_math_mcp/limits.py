"""Anti-abuse limits (decisions D6, D16, D21 and spec V3, section 2.3)."""

from __future__ import annotations

EXPR_MAX_CHARS = 2_000
EXPONENT_MAX = 10_000
INT_BITS_MAX = 4_000_000
MATRIX_MAX = 50
LIST_MAX = 10_000
INT_DIGITS_MAX = 10_000
INT_SUMMARY_DIGITS = 10_000
DIGITS_MAX = 1_000
SANDBOX_CODE_MAX = 8_000
SANDBOX_OUTPUT_MAX = 10_000
SANDBOX_SEQ_MAX = 10_000_000
LEAN_CODE_MAX = 20_000
# D170: 10 s, it was 5: the Hamiltonian of a double pendulum takes 3.1-5.6 s on a loaded computer.
TIMEOUT_S = 10.0
# D194: wait for a free process. 180 s was longer than the patience of every client.
QUEUE_S = 60.0
LEAN_TIMEOUT_S = 60.0
# D104: degree of legendre/hermite/laguerre and of math_numeric.polyroots. Measured 2026-11-26: building
# laguerre(200, x) 0.30 s, laguerre(300, x) 1.06 s, laguerre(500, x) 6.07 s (over the limit of that day, 5 s).
POLY_DEGREE_MAX = 200
# D103: loading Mathlib into the Lean REPL took 16.16 s (measured 2026-11-26); a cold disk can take much longer.
LEAN_REPL_START_S = 300.0
# D103: +0.24 MB per check (1,000 checks: 3,130 -> 3,374 MB in use); the REPL restarts after this many checks.
LEAN_REPL_RECYCLE = 1000
MEMORY_MB = 2_048
# D111: math_numeric.plot. Sampling stops after PLOT_TIME_S so the call ends within TIMEOUT_S even for
# slow functions (measured 2026-11-26 per point: besselj 0.82-2.11 ms, zeta 0.80-0.87 ms, sin(x)/x
# 0.82-3.44 us).
PLOT_TIME_S = 2.5
PLOT_CURVES_MAX = 5
# At most 2 points per pixel column: 5 curves x 2 x 560 columns x about 13 characters = 72,800.
PLOT_SVG_MAX_CHARS = 120_000
