"""eng_calc: a series of gearboxes in one housing, as in a catalogue (D199).

The centre distances and the widths stay, the teeth change: for each ratio the pairs that fit the centre distance are tried and
the one that carries the largest torque is kept. The root stress is almost proportional to the torque: the limit takes few steps.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import choice, fmt_sig, qty
from .eng_design import op, sentence
from .eng_gearbox import LAYER_WARNING, _Try, load_case  # pyright: ignore[reportPrivateUsage]
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _opt

_RPM = 30 / math.pi
_EXAMPLE = '{"a": [[60, "mm"]], "b": [[15, "mm"]], "ratios": [3, 4], "n1": [300, "rpm"], "material1": "PETG"}'
_MODULES = (0.8, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0)


def _lengths(p: dict[str, Any], key: str) -> list[float]:
    raw = p.get(key)
    if not isinstance(raw, list) or not raw:
        raise _bad(f"params.{key}: a list, one length for each stage.", _EXAMPLE)
    if len(raw) == 2 and isinstance(raw[1], str):
        raw = [raw]
    out = [qty({key: x}, key, "length") for x in raw]
    return [float(x) for x in out if x is not None]


def _carries(
    q: dict[str, Any], w: float, turns: float, m: float, b: float, z: tuple[int, int], beta: float
) -> float:
    """Largest torque on the pinion, N m; 0 when the pair cannot be made."""
    t = 0.05 * b * m * z[0] * 1e5  # start near 5 MPa
    for _ in range(4):
        try:
            pair = _Try({**q, "T": t, "w": w, "cycles": turns, "beta": beta}, m, b, *z)
        except ToolError:
            return 0.0
        if pair.worst <= 0:
            t /= 4
            continue
        t *= pair.worst / q["S"]
    pair = _Try({**q, "T": t, "w": w, "cycles": turns, "beta": beta}, m, b, *z)
    return t if pair.cool and pair.worst >= q["S"] * 0.97 else 0.0


def _pair_text(s: dict[str, Any]) -> str:
    return f"{s['z1']}/{s['z2']} m{fmt_sig(s['m'] * 1e3)}"


def _fits(a: float, teeth: str) -> list[tuple[float, int, int, float]]:
    """Module, teeth of the two wheels and helix angle that give this centre distance."""
    out = []
    for m in _MODULES:
        full = 2 * a * 1e3 / m
        if teeth == "spur":
            sums = [(round(full), 0.0)] if abs(full - round(full)) < 1e-6 else []
        else:  # the helix takes up the rest: the angle nearest to 20 degrees
            angles = [
                (s, math.degrees(math.acos(s / full)))
                for s in range(int(full * 0.88), int(full * 0.985) + 1)
            ]
            sums = sorted(angles, key=lambda x: abs(x[1] - 20))[:1]
        for total, beta in sums:
            out += [(m / 1e3, z1, total - z1, beta) for z1 in range(13, total // 2 + 1)]
    return out


@op(
    "gearbox_series",
    (
        *(
            "a",
            "b",
            "ratios",
            "n1",
            "motor_torque",
            "material1",
            "material2",
            "teeth",
            "lubrication",
            "hours",
            "duty",
        ),
        *("K_A", "safety", "tolerance", "ambient", "reversing", "print_axis", "layer_share"),
    ),
)
def _series(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    arms, wide = _lengths(p, "a"), _lengths(p, "b")
    if len(arms) != len(wide) or len(arms) > 2:
        raise _bad("params.a and b: one or two stages, a width for each centre distance.", _EXAMPLE)
    ratios = p.get("ratios")
    if not isinstance(ratios, list) or not ratios or len(ratios) > 12:
        raise _bad("params.ratios: a list of 1 to 12 ratios.", _EXAMPLE)
    if any(
        isinstance(r, bool) or not isinstance(r, (int, float)) or not 1 <= r <= 60 for r in ratios
    ):
        raise _bad("params.ratios: numbers from 1 to 60.", _EXAMPLE)
    teeth = choice(p, "teeth", ("spur", "herringbone"), "spur")
    own = {
        k: v
        for k, v in p.items()
        if k not in ("a", "b", "ratios", "motor_torque", "tolerance", "teeth")
    }
    q = load_case({**own, "T1": 1.0})
    w1, turns = q["w"], q["cycles"]
    tol = _opt(p, "tolerance", None, 0.04)
    motor = _opt(p, "motor_torque", "torque", 0.0)
    options = [_fits(a, teeth) for a in arms]
    if not all(options):
        raise _bad(
            "params.a: no standard module gives this centre distance with whole teeth: 50, 60, 62.5, 75 mm or "
            "herringbone."
        )
    first = {o: _carries(q, w1, turns, o[0], wide[0], (o[1], o[2]), o[3]) for o in options[0]}
    cache: dict[tuple[Any, int], float] = {}

    def second(o: tuple[float, int, int, float], r1: float) -> float:
        step = round(
            4 * math.log2(r1)
        )  # speed in steps of a quarter of an octave: the life changes by 3 % in between
        key = (o, step)
        if key not in cache:
            r = 2 ** (step / 4)
            cache[key] = _carries(q, w1 / r, turns / r, o[0], wide[1], (o[1], o[2]), o[3])
        return cache[key]

    rows: list[dict[str, Any]] = []
    for want in ratios:
        best: tuple[float, list[tuple[float, int, int, float]], float] | None = None
        if len(arms) == 1:
            for o, t1 in first.items():
                r = o[2] / o[1]
                if t1 > 0 and abs(r / want - 1) <= tol and (best is None or t1 > best[0]):
                    best = (t1, [o], r)
        else:
            # the strongest pair of each ratio is enough for the search
            strong: dict[int, tuple[float, tuple[float, int, int, float]]] = {}
            for o, t1 in first.items():
                k = round(40 * math.log(o[2] / o[1]))
                if t1 > strong.get(k, (0.0, o))[0]:
                    strong[k] = (t1, o)
            for t1, o in strong.values():
                r1 = o[2] / o[1]
                if best is not None and t1 <= best[0]:
                    continue
                for o2 in options[1]:
                    r = r1 * o2[2] / o2[1]
                    if abs(r / want - 1) > tol:
                        continue
                    t = min(t1, second(o2, r1) / r1)
                    if t > 0 and (best is None or t > best[0]):
                        best = (t, [o, o2], r)
        if best is None:
            rows.append({"ratio_wanted": want, "ok": False})
            continue
        t1, chain, real = best
        eta = 0.98 ** len(chain)
        row: dict[str, Any] = {
            "ratio_wanted": want,
            "ratio": real,
            "n_out_rpm": w1 * _RPM / real,
            "T1_max": t1,
            "T2_max": t1 * real * eta,
            "stages": [
                {"m": o[0], "z1": o[1], "z2": o[2], **({"beta_deg": o[3]} if o[3] else {})}
                for o in chain
            ],
            "ok": True,
        }
        if motor:
            row["T2"] = min(motor, t1) * real * eta
            row["limit"] = "motor" if motor <= t1 else "teeth"
        rows.append(row)
    good = [r for r in rows if r["ok"]]
    if not good:
        raise _bad(
            "No ratio fits these centre distances: more stages, a larger tolerance, other ratios."
        )
    largest = max(
        s["m"] * (s["z2"] + 2) / math.cos(math.radians(s.get("beta_deg", 0)))
        for r in good
        for s in r["stages"]
    )
    out: dict[str, Any] = {
        "series": rows,
        "made": len(good),
        "largest_wheel": largest,
        "ok": len(good) == len(rows),
    }
    _set(ctx, out, {"largest_wheel": "m"})
    ctx.formula = "T1 max: safety of the weakest tooth at its limit; T2 = T1 i 0.98^stages; each stage as plastic_gear"
    ctx.formatted = sentence(
        [
            f"{len(good)} of {len(rows)} ratios in the same housing (largest wheel {fmt_sig(largest * 1e3, 4)} mm): "
            + "; ".join(
                f"i {fmt_sig(r['ratio'], 4)} ({', '.join(_pair_text(s) for s in r['stages'])}) "
                f"{fmt_sig(r.get('T2', r['T2_max']), 3)} N m"
                + (f", limit {r['limit']}" if motor else "")
                for r in good
            )
        ]
    )
    if p.get("print_axis") == "horizontal":
        ctx.warn(LAYER_WARNING)
    ctx.warn(
        "A series: one housing, one set of bearings and seals, only the wheels change. T1_max and T2_max in "
        "N m, modules in m. Pinions of "
        "13 to 16 teeth are a little undercut: counted in the stress. Put the torque of the motor at the "
        "speed n1, not the holding torque. "
        "Codes, flanges and output shaft: gearbox_interface; check the best and the worst ratio with "
        "gear_train before printing."
    )
    return out
