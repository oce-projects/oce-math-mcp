"""Hints for wrong names in a call (D139): what the model probably meant.

A name is proposed only when it exists in the operation, so a hint never invents a key.
"""

from __future__ import annotations

import difflib
from collections.abc import Collection, Iterable

# symbol of the textbooks -> names used by the operations, in order of preference
SYMBOLS: dict[str, tuple[str, ...]] = {
    "I": ("current", "design_current"),
    "Ib": ("design_current", "current"),
    "In": ("rated_current",),
    "Iz": ("tabulated_iz",),
    "U": ("voltage",),
    "V": ("voltage", "volume"),
    "P": ("power", "pressure"),
    "f": ("frequency",),
    "L": ("length",),
    "l": ("length",),
    "W": ("width",),
    "w": ("width",),
    "h": ("height", "distance"),
    "H": ("height",),
    "S": ("section", "stress"),
    "A": ("area", "section", "activity"),
    "T": ("temperature",),
    "t": ("time", "thickness"),
    "d": ("diameter", "distance"),
    "D": ("diameter", "diffusivity"),
    "r": ("radius", "distance", "rate"),
    "m": ("mass",),
    "v": ("velocity", "speed", "voltage"),
    "E": ("youngs_modulus", "energy", "illuminance"),
    "nu": ("poisson",),
    "rho": ("density", "resistivity"),
    "sigma": ("stress",),
    "a": ("crack_length", "acceleration"),
    "cosphi": ("cos_phi",),
    "power_factor": ("cos_phi",),
    "vars": ("variables",),
    "var": ("variables",),
    "expression": ("expr",),
    "formula": ("expr",),
    "op": ("operation",),
}
# the opposite way, only for symbols with one meaning (I is a current or a second moment of area)
WORDS = {
    "length": "L",
    "diameter": "d",
    "radius": "r",
    "height": "h",
    "youngs_modulus": "E",
    "density": "rho",
    "poisson": "nu",
}
# functions of other languages and calculators -> names of math_eval
FUNCTIONS = {"choose": "comb", "nCr": "comb", "ncr": "comb", "nchoosek": "comb", "std": "stdev"}


def meant(name: str, valid: Iterable[str]) -> str | None:
    """The valid name that `name` probably stands for, or None."""
    names = list(valid)
    for cand in SYMBOLS.get(name, ()):
        if cand in names:
            return cand
    if WORDS.get(name) in names:
        return WORDS[name]
    low = {n.lower(): n for n in names}
    close = difflib.get_close_matches(name.lower(), list(low), n=1, cutoff=0.75)
    return low[close[0]] if close else None


def renames(wrong: Collection[str], valid: Iterable[str], given: Collection[str]) -> dict[str, str]:
    """Wrong name -> valid name, without proposing a name already given or the same name twice."""
    free = [v for v in valid if v not in given]
    out: dict[str, str] = {}
    for name in wrong:
        found = meant(name, free)
        if found is not None:
            out[name] = found
            free.remove(found)
    return out


def text(pairs: dict[str, str]) -> str:
    return f" Did you mean {', '.join(f'{b} for {a}' for a, b in pairs.items())}?" if pairs else ""


def nearest(value: str, allowed: Iterable[str], n: int = 5) -> list[str]:
    """Allowed values close to `value`: first by shared words (cable_size: cable_losses), then by letters."""
    names = [str(a) for a in allowed]
    if FUNCTIONS.get(value) in names:
        return [FUNCTIONS[value]]
    words = {w for w in value.lower().split("_") if len(w) > 2}
    shared = sorted(names, key=lambda a: -len(words & set(a.lower().split("_"))))
    out = [a for a in shared if words & set(a.lower().split("_"))]
    out += [
        a for a in difflib.get_close_matches(value.lower(), names, n=n, cutoff=0.6) if a not in out
    ]
    return out[:n]
