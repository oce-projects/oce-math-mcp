"""Allowed values of the text inputs of eng_calc, read from the code (D140).

The operations check a text input with `choice(p, "mode", (...))`. In a bench a model guessed the modes
(`gamma`, `v_rms`, `thin_lens`) because no schema named them. This module reads the source of each
operation and of the functions it calls, and gives the values, so the drawer descriptions cannot drift
from the code. It runs when the schemas are written (`--sync-spec`), not at every start. Nothing is
evaluated: only constants, names of the module and tuple(), list(), sorted() of them are resolved.
"""

from __future__ import annotations

import ast
import inspect
import sys
from functools import cache
from types import ModuleType
from typing import Any

MAX_CHARS = 200  # longer lists (a table of materials) stay in the error message

# the form of the inputs that are lists: the code checks it, no other text of the schema gives it
FORMS: dict[tuple[str, str], str] = {
    ("circuit_ac_dc", "elements"): "[{type: R|L|C, value}]",
    ("heat_transfer", "layers"): "[[thickness m, W/(m K)]]",
    ("delta_kinematics", "tower_angle_trim"): "corrections added to 210, 330, 90 deg",
    ("reaction_stoich", "amounts"): "{species: amount}",
    ("continuous_beam", "spans"): "[{L, w, P: [[force, position]], EI}]",
}


def _resolve(node: ast.expr, module: ModuleType) -> tuple[str, ...] | None:
    value: Any = None
    if isinstance(node, ast.Tuple | ast.List):
        if all(isinstance(e, ast.Constant) for e in node.elts):
            value = [e.value for e in node.elts if isinstance(e, ast.Constant)]
    elif isinstance(node, ast.Name):
        value = getattr(module, node.id, None)
    elif (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in {"tuple", "list", "sorted"}
        and len(node.args) == 1
    ):
        return _resolve(node.args[0], module)
    if value is None or isinstance(value, str) or not hasattr(value, "__iter__"):
        return None
    out = tuple(value)
    return out if out and all(isinstance(v, str) for v in out) else None


@cache
def _functions(module: ModuleType) -> dict[str, ast.FunctionDef]:
    tree = ast.parse(inspect.getsource(module))
    return {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}


def _original(fn: Any) -> Any:
    """The function under range_guard, which keeps it in its closure, or under a wrapper that names it (D155)."""
    fn = getattr(fn, "__wrapped__", fn)
    while fn.__name__ == "wrapped" and fn.__closure__:
        fn = next(c.cell_contents for c in fn.__closure__ if callable(c.cell_contents))
    return fn


def options_of(operation: str) -> dict[str, tuple[str, ...]]:
    """key -> allowed values, for the text inputs of an operation of eng_calc."""
    from .tools import eng_calc  # noqa: F401  (fills OPS)
    from .tools.eng_base import OPS

    fn, keys = OPS[operation]
    fn = _original(fn)
    module = sys.modules[fn.__module__]
    functions = _functions(module)
    out: dict[str, tuple[str, ...]] = {}
    todo, seen = [fn.__name__], set()
    while todo:
        name = todo.pop(0)
        if name in seen or name not in functions:
            continue
        seen.add(name)
        for node in ast.walk(functions[name]):
            if isinstance(node, ast.Name) and node.id in functions:
                todo.append(node.id)
            if not (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "choice"
                and len(node.args) >= 3
                and isinstance(node.args[1], ast.Constant)
            ):
                continue
            key, values = node.args[1].value, _resolve(node.args[2], module)
            if isinstance(key, str) and key in keys and values:
                out[key] = tuple(dict.fromkeys(out.get(key, ()) + values))
    return out


def key_text(operation: str, keys: list[str]) -> str:
    """'L, load (point|uniform), support (simply_supported|cantilever|fixed_fixed)'."""
    options = options_of(operation)
    parts = []
    for key in keys:
        values = FORMS.get((operation, key)) or "|".join(options.get(key, ()))
        parts.append(f"{key} ({values})" if values and len(values) <= MAX_CHARS else key)
    return ", ".join(parts)
