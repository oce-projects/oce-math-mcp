# Level 15: code execution: Python and Lean

[All the levels](README.md). Generated page.

## `python_sandbox`

### `python_sandbox`

Run a short program in Python for a calculation that no operation covers.

In short: Run a short Python program in a restricted interpreter for problems no other tool covers (counting, brute force, sequences, multi-step computations). Allowed imports: math, cmath, fractions, decimal, itertools, functools, collections, statistics, random, heapq, bisect, sympy, numpy, scipy, mpmath. No files, no network, 5 s limit. Returns printed output and the value of the last expression.

Keys: code

```json
{"operation": "python_sandbox", "params": {"code": "\nimport datetime\n(datetime.date(2000, 1, 1).weekday(), (datetime.date(2024, 3, 1) - datetime.date(2024, 2, 1)).days)\n"}}
```

## `lean_check`

### `lean_check`

Formal proof of a theorem in Lean 4.

In short: Check a formal proof in Lean 4 with Mathlib. Returns whether it compiles without errors, without sorry and with only the standard axioms, with Lean messages. Code that runs programs (#eval, run_cmd, elab, macro), new axioms and native_decide are rejected. 60 s limit.

Keys: code, allow_sorry

No example here: it needs Lean 4 (see the README).
