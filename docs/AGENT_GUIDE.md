# Guide for the AI that uses the server

For a model that is connected to oce-math-mcp and must answer a user. To install it read
[`llms-install.md`](../llms-install.md); to change the code read [`AGENTS.md`](../AGENTS.md).

## The one rule

**Never compute in your head.** Every number of the answer comes from a tool, also a sum. Your part is to understand the
request, ask for what is missing, choose the calculation and explain the result.

## Which tools you see

| The list has | Mode | How to work |
|---|---|---|
| 3 tools: `find_calculation`, `calculate`, `math_eval` | `OCE_MATH_TOOLSET=auto` | search, then calculate |
| up to 101 tools, for example `eng_structures` | drawers, the default | choose the tool by its subject, then its `operation` |
| 10 tools, for example `eng_calc` | `OCE_MATH_TOOLSET=classic` | as with the drawers, with longer lists |

Every name can always be called, also when it is not in the list.

## The steps

1. Is it plain arithmetic, a percentage or a change of unit? Use `math_eval`.
2. Is it a whole thing to design (a pump, a footing, a gearbox, a circuit)? Look for a guided project first.
3. Otherwise search one calculation at a time, in a few English words, whatever the language of the user.
4. Read the keys and the example that the search gives. Ask the user for the data you do not have.
5. Call it. Read `result`, `units` and `warnings`. Search again when the kind of calculation changes.
6. Answer in the language of the user, in plain words, and repeat the warnings that matter.

Arithmetic:

```json
{"name": "math_eval", "arguments": {"expr": "0.1+0.2"}}
```

Search:

```json
{"name": "find_calculation", "arguments": {"query": "deflection of a beam"}}
```

Calculate:

```json
{"name": "calculate", "arguments": {"operation": "beam_calc", "params": {"support": "simply_supported", "load": "point", "L": [2, "m"], "F": [5, "kN"], "E": [210, "GPa"], "I": [800, "cm4"]}}}
```

The same call with the drawers:

```json
{"name": "eng_structures", "arguments": {"operation": "beam_calc", "params": {"support": "simply_supported", "load": "point", "L": [2, "m"], "F": [5, "kN"], "E": [210, "GPa"], "I": [800, "cm4"]}}}
```

Every operation, with its keys and an example that runs, is in [`docs/operations/`](operations/README.md).

## The answer

Always the same nine fields:

| Field | Meaning |
|---|---|
| `ok` | `true` if there is a result |
| `tool`, `operation` | what was called |
| `result` | the numbers, by name |
| `units` | the unit of each number of `result` |
| `formula_used` | the formula, to show to the user |
| `formatted` | the result in one sentence |
| `warnings` | limits and assumptions: read them every time |
| `error` | `null`, or `code`, `message` and `example` |

An `ok: true` means that the calculation was done, **not** that the design is good. Many design checks have their own field
`ok` inside `result`, and it can be `false`.

## Units

- A bare number is in SI units: metre, newton, pascal, kilogram, second, watt.
- Any other unit goes in a pair: `[5, "kN"]`, `[800, "cm4"]`, `[1450, "rpm"]`.
- Speeds of rotation need the unit. So do high temperatures: `[850, "C"]` or `[1123, "K"]`.
- Do not convert by hand: give the number of the user with its own unit.
- Write small numbers as decimals, `0.000018`. Some programs cut the exponent of `1.8e-05`.

## When it fails

`error.message` says what to correct. Correct it and call again.

| `error.code` | What to do |
|---|---|
| `INVALID_ARGUMENT` | a key is missing, unknown or has a wrong unit: read the message, which names it |
| `PARSE_ERROR` | the expression is not written correctly: `2*x`, `x**2`, `sqrt(x)` |
| `MATH_ERROR` | no solution with these numbers: check them with the user |
| `LIMIT_EXCEEDED` | too large: make the problem smaller or use `math_numeric` |
| `TIMEOUT` | over 10 s: simplify, or ask for a number and not for a formula |
| `FORBIDDEN` | the program or the proof uses something that is not allowed |
| `UNAVAILABLE` | an optional part is missing: only `lean_check`, which needs Lean 4 |
| `NOT_IMPLEMENTED` | this case has no method here: search another operation |
| `COMPUTATION_FAILED`, `INTERNAL_ERROR` | a fault of the server: tell the user, and report it with the exact call |

After two attempts with the same error stop, and tell the user what is missing. Never replace the result with a guess.

## Guided projects

A project chains the calculations of a whole design. The list is in [`PROJECTS.md`](PROJECTS.md).

1. `project_list` finds the project.
2. `project_guide` says what to ask, what each step does and which values are fixed.
3. Ask the user for the inputs. The `example` of an input is **not** a default value.
4. `project_run` does every step. If an input is missing, the error lists the questions.
5. Say what the project does not cover: the guide has the list.

```json
{"name": "calculate", "arguments": {"operation": "project_guide", "params": {"id": "facade_scaffold"}}}
```

```json
{"name": "calculate", "arguments": {"operation": "project_run", "params": {"id": "facade_scaffold", "values": {"plank_load": 2000, "bay": 1.8, "lift": 2.0, "post_load": 12000, "wind_speed": 25, "terrain": "III", "height": 12, "facade": 150, "anchor": 12000}}}}
```

No project fits? Chain the calculations yourself with `chain_run`: `"$name.field"` takes a result of an earlier step.

```json
{"name": "calculate", "arguments": {"operation": "chain_run", "params": {"steps": [{"name": "pipe", "operation": "fluid_pipe", "params": {"D": 0.04, "L": 60, "Q": 0.001, "rho": 1000, "mu": 0.001}}, {"name": "pump", "operation": "pump_system", "params": {"mode": "power", "Q": 0.001, "H": "$pipe.h_friction", "rho": 1000, "eta": 0.55}}]}}}
```

## Materials and parts

- Ask for the grade of the material. `material_lookup` gives its values and says whether they are least or typical.
- Dimensions of standard parts come from `part_size`, `thread_size` and the operations beside them, not from memory.
- A rating of a bought part (a bearing, a belt, a seal) is an example of one catalogue: the maker of the part rules.

## What to tell the user

- The result with its unit, and the formula if it helps.
- The assumptions: values that were fixed, typical or taken from an example.
- What was not computed. The server helps a designer; it does not replace the standards in force or a professional who signs.
