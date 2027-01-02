# oce-math-mcp benchmark

File written by `oce-math-mcp --benchmark --benchmark-md docs/BENCHMARK.md`: the numbers come
from the program, they are not written by hand.

- Version 0.67.1, measured on 2027-01-02 08:15 UTC.
- Python 3.12.13, Linux-5.15.0-204-generic-x86_64-with-glibc2.35, 44 logical CPUs.

| Measurement | Value |
|---|---|
| Start of one computing process (median of 3) | 1.523 s |
| Single starts | 1.557 s; 1.523 s; 1.519 s |
| Warm `math_eval` call in the pool (median, p95; 50 calls) | 0.24 ms; 0.29 ms |
| `math_eval` call in the same process (median, p95; 50 calls) | 0.11 ms; 0.14 ms |
| Response to an endless loop with a 1 s timeout | 1.016 s (code TIMEOUT) |
| First call after the kill (pool of 1 process) | 1.514 s |
| First call after `python_sandbox` (pool of 1) | 1.485 s |
| `lean_check` of `2 + 2 = 4` with Mathlib | Lean not installed |
