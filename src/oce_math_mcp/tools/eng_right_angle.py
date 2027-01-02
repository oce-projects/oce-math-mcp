"""eng_calc: a product line of printed gearboxes (D200): right-angle series in one housing, printed shafts, cross pins, printed
seals, oil for every mounting position.

Bevel pair: Ft = 2T/dm, radial of the pinion = axial of the wheel = Ft tan a cos d1, axial of the pinion = radial of the wheel
= Ft tan a sin d1. Cross pin: pressure grows with the radius, p = 3 T ro/(2 dp (ro^3 - ri^3)); shear 4 T/(pi dp^2 d); torsion
modulus of the drilled shaft [pi (d^4 - b^4)/32 - dp (d^3 - b^3)/12] 2/d. Printed shaft: bending turns, so it counts as fatigue;
torque stays, so it counts as creep and slides the layers: sqrt((s/Sb)^2 + (t/(0.25 Sz/2))^2). Lip: cantilever and ring,
q = E d (t^3/(4 L^3) + t L/(3 r^2)).
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need, qty
from .eng_cases import rubber_modulus
from .eng_design import number, op, sentence
from .eng_gearbox import LAYER_WARNING, load_case  # pyright: ignore[reportPrivateUsage]
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _opt
from .eng_printed import Stock, _stock  # pyright: ignore[reportPrivateUsage]
from .eng_series import _carries  # pyright: ignore[reportPrivateUsage]
from .eng_standard_parts import parts

_RPM = 30 / math.pi
_MODULES = (0.8, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0)
_KEYS = ("material", "strength", "strength_z", "E")


def _life(turns: float) -> float:
    return min(1.0, 0.1 * (2e6 / max(turns, 1.0)) ** (1 / 5.5))


def _plastic_of(p: dict[str, Any], key: str, ctx: Ctx, default: str = "PETG") -> Stock:
    return _stock({"material": p.get(key, default)}, ctx)


def shaft_use(
    s: Stock, d: float, bore: float, upright: bool, t: float, m: float, turns: float
) -> float:
    """Share of the strength of a printed shaft taken by torque t and turning bending m."""
    w = math.pi * (d**4 - bore**4) / (32 * d)
    bend = m / w / ((s.strength_z if upright else s.strength) * _life(turns))
    slide = t / (2 * w) / (s.strength_z / 2 * 0.25)
    return math.hypot(bend, slide)


# ------------------------------------------------------------------ printed shaft


@op(
    "print_shaft",
    (
        *(
            "d",
            "bore",
            "section",
            "flat",
            "T",
            "M",
            "F",
            "arm",
            "n",
            "hours",
            "length",
            "joint_length",
            "print_axis",
        ),
        *("safety", *_KEYS),
    ),
)
def _print_shaft(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, bore = need(p, "d", "length"), _opt(p, "bore", "length", 0.0)
    section = choice(p, "section", ("round", "D", "hex", "square"), "round")
    if not 0 <= bore < 0.8 * d:
        raise _bad(
            "params.bore is less than 0.8 d.",
            '{"d": [14, "mm"], "T": 1, "n": [150, "rpm"], "material": "bambu_pa6_cf"}',
        )
    cut = _opt(p, "flat", "length", 0.1 * d if section == "D" else 0.0)
    if (p.get("flat") is not None and section != "D") or cut >= 0.3 * d:
        raise _bad("params.flat is the depth of the flat of a D shaft, less than 0.3 d.")
    t = need(p, "T", "torque")
    if p.get("M") is not None and p.get("F") is not None:
        raise _bad("Give M, or F with arm.")
    m = _opt(p, "M", "torque", 0.0)
    if p.get("F") is not None:
        m = need(p, "F", "force") * need(p, "arm", "length")
    turns = (
        need(p, "n", "angular_velocity") / (2 * math.pi) * 3600 * number(p, "hours", None, 500.0)
    )
    stock = _stock({k: p[k] for k in _KEYS if p.get(k) is not None}, ctx)
    upright = choice(p, "print_axis", ("vertical", "horizontal"), "horizontal") == "vertical"
    safety = number(p, "safety", None, 2.0)
    core = d - cut  # the circle that fits in the section; hex and square: d is across the flats
    use = shaft_use(stock, core, bore, upright, t, m, turns)
    w = math.pi * (core**4 - bore**4) / (32 * core)
    out: dict[str, Any] = {
        "bending_stress": m / w,
        "shear_stress": t / (2 * w),
        "used": use,
        "safety": 1 / use if use else math.inf,
        "T_max": t / use / safety if use else math.inf,
        "ok": use * safety <= 1,
    }
    if p.get("length") is not None:
        g = stock.E / (2 * 1.35)
        out["twist_deg"] = math.degrees(t * need(p, "length", "length") / (g * w * core))
    words = [
        f"{'round' if section == 'round' else section} shaft of {fmt_sig(d * 1e3)} mm printed "
        f"{'upright' if upright else 'lying'} in {stock.name}: {fmt_sig(out['bending_stress'] / 1e6, 3)} MPa "
        "of bending, "
        f"{fmt_sig(out['shear_stress'] / 1e6, 3)} MPa of shear between the layers, safety {fmt_sig(out['safety'], 3)}",
        f"at most {fmt_sig(out['T_max'], 3)} N m with this bending in proportion",
    ]
    if section != "round" and p.get("joint_length") is not None:
        long = need(p, "joint_length", "length")
        half = {
            "D": math.sqrt(max((d / 2) ** 2 - (d / 2 - cut) ** 2, 0.0)),
            "hex": d / (2 * math.sqrt(3)),
            "square": d / 2,
        }[section]
        faces = {"D": 1, "hex": 6, "square": 4}[section]
        out["joint_pressure"] = 3 * t / (faces * long * half**2)
        out["joint_allowed"] = 0.25 * stock.strength
        out["ok"] = out["ok"] and out["joint_pressure"] * safety <= out["joint_allowed"]
        words.append(
            f"the flats press {fmt_sig(out['joint_pressure'] / 1e6, 3)} MPa at their edges, allowed "
            f"{fmt_sig(out['joint_allowed'] / 1e6, 3)}"
        )
    elif p.get("joint_length") is not None:
        raise _bad(
            "params.joint_length is for a section D, hex or square; a round shaft takes a cross_pin."
        )
    words.append("good" if out["ok"] else "NOT enough")
    _set(
        ctx,
        out,
        {
            "bending_stress shear_stress joint_pressure joint_allowed": "Pa",
            "T_max": "N*m",
            "twist_deg": "deg",
        },
    )
    ctx.formula = "sqrt((M/W/Sb)^2 + (T/2W/(0.25 Sz/2))^2); Sb: fatigue of the turning bending; joint p = 3 T/(faces L (w/2)^2)"
    ctx.formatted = sentence(words)
    ctx.warn(
        "Print a shaft lying, with a flat below or in two halves, 100 % filled: upright its bending opens "
        "the layers. Ball bearings sit on a "
        "printed seat with 0.05 mm of interference and a shoulder. Round every step, 1 mm or more. The "
        "fatigue curve is that of PLA; "
        "test the shaft at 1.5 times the torque. For long life or high load: steel bar with cross pins."
    )
    return out


# ------------------------------------------------------------------ cross pin


@op(
    "cross_pin",
    (
        *(
            "T",
            "shaft_d",
            "shaft_bore",
            "pin_d",
            "hub_d",
            "hub",
            "shaft_material",
            "shaft_fy",
            "pin_fy",
            "K_A",
            "stress_factor",
        ),
        *("edge", "safety"),
    ),
)
def _cross_pin(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, b = need(p, "shaft_d", "length"), _opt(p, "shaft_bore", "length", 0.0)
    big = need(p, "hub_d", "length")
    dp = _opt(p, "pin_d", "length", max(1e-3, round(0.3 * d * 2e3) / 2e3))
    t = need(p, "T", "torque") * number(p, "K_A", None, 1.5)
    safety = number(p, "safety", None, 2.0)
    if not 0 <= b < d or dp > 0.5 * d or big <= d + 2 * dp:
        raise _bad(
            "params: pin_d up to half of the shaft, hub_d larger than the shaft by two pins at least.",
            '{"T": 0.4, "shaft_d": [5, "mm"], "pin_d": [1.5, "mm"], "hub_d": [14, "mm"], "hub": "bambu_pa6_cf"}',
        )
    printed = p.get("shaft_material") is not None and str(p["shaft_material"]).lower() != "steel"
    ro, ri = d / 2, b / 2
    hub = _plastic_of(p, "hub", ctx)
    shaft = _plastic_of(p, "shaft_material", ctx) if printed else None
    fy, fp = number(p, "shaft_fy", "pressure", 300e6), number(p, "pin_fy", "pressure", 400e6)
    w = (math.pi * (d**4 - b**4) / 32 - dp * (d**3 - b**3) / 12) * 2 / d
    rows = {
        "pin_shear": (4 * t / (math.pi * dp**2 * d), fp / math.sqrt(3)),
        "shaft_shear": (
            number(p, "stress_factor", None, 2.0) * t / w,
            fy / math.sqrt(3) if shaft is None else 0.25 * shaft.strength_z / 2,
        ),
        "shaft_pressure": (
            3 * t * ro / (2 * dp * (ro**3 - ri**3)),
            1.5 * fy if shaft is None else 0.25 * shaft.strength,
        ),
        "hub_pressure": (
            3 * t * (big / 2) / (2 * dp * ((big / 2) ** 3 - ro**3)),
            0.25 * hub.strength,
        ),
    }
    edge = _opt(p, "edge", "length", 2 * dp)
    # the piece of hub between the hole and its end, pushed out along two planes
    push = t / (2 * (big / 2 + ro) / 2)
    rows["hub_edge_shear"] = (push / (2 * edge * (big / 2 - ro)), 0.25 * hub.strength_z / 2)
    out: dict[str, Any] = {k: v[0] for k, v in rows.items()}
    used = {k: v[0] / v[1] for k, v in rows.items()}
    weak = max(used, key=lambda k: used[k])
    out |= {
        "pin_d": dp,
        "pin_length": big,
        "safeties": {k: 1 / v for k, v in used.items()},
        "weakest": weak,
        "safety": 1 / used[weak],
        "T_max": t / used[weak] / safety / number(p, "K_A", None, 1.5),
        "ok": 1 / used[weak] >= safety,
    }
    _set(
        ctx,
        out,
        {
            "pin_shear shaft_shear shaft_pressure hub_pressure hub_edge_shear": "Pa",
            "pin_d pin_length": "m",
            "T_max": "N*m",
        },
    )
    ctx.formula = "pin 4T/(pi dp^2 d); shaft K T/[(pi(d^4-b^4)/32 - dp(d^3-b^3)/12) 2/d]; pressure 3 T ro/(2 dp (ro^3 - ri^3))"
    ctx.formatted = sentence(
        [
            f"pin of {fmt_sig(dp * 1e3)} mm through a shaft of {fmt_sig(d * 1e3)} mm, hub {fmt_sig(big * 1e3)} mm "
            f"in {hub.name}: "
            f"weakest {weak.replace('_', ' ')}, safety {fmt_sig(out['safety'], 3)}",
            f"holds {fmt_sig(out['T_max'], 3)} N m",
            "good" if out["ok"] else "NOT enough: larger hub, thicker pin, two pins at 90 degrees",
        ]
    )
    ctx.warn(
        "Pin through the whole hub, so that it presses on both sides: hardened steel pin or the shank of a "
        "drill, pushed in, locked by a ring "
        "or by the bearing beside it. Motor shaft: drill it in a printed jig that holds the shaft, never the "
        "motor; cover the motor, chips and "
        "magnets are enemies; centre drill, sharp drill, oil; file the burr or the gear splits. Mount the "
        "motor first, then the gear. Hole at "
        "least 2 pins from the end of the hub."
    )
    return out


# ------------------------------------------------------------------ printed seal


@op(
    "print_seal",
    (
        *(
            "kind",
            "d",
            "n",
            "hardness",
            "E",
            "interference",
            "lip_thickness",
            "lip_length",
            "mu",
            "runout",
        ),
        *("gap", "length", "oil_head", "viscosity", "density"),
    ),
)
def _print_seal(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", ("lip", "labyrinth"), "lip")
    d, speed = need(p, "d", "length"), need(p, "n", "angular_velocity")
    r, v, run = d / 2, speed * d / 2, _opt(p, "runout", "length", 1e-4)
    lip = ("hardness", "E", "interference", "lip_thickness", "lip_length", "mu")
    maze = ("gap", "length", "oil_head", "viscosity", "density")
    wrong = [k for k in (maze if kind == "lip" else lip) if p.get(k) is not None]
    if wrong:
        raise _bad(f"params.{wrong[0]} is not for a seal of kind {kind}.")
    out: dict[str, Any] = {"kind": kind, "speed": v}
    if kind == "lip":
        e = (
            need(p, "E", "pressure")
            if p.get("E") is not None
            else rubber_modulus(number(p, "hardness", None, 85.0))
        )
        t, long = _opt(p, "lip_thickness", "length", 8e-4), _opt(p, "lip_length", "length", 4e-3)
        bite = _opt(p, "interference", "length", 3e-4)
        if long < 2 * t:
            raise _bad(
                "params.lip_length is at least twice lip_thickness: a stubby lip only brakes."
            )
        q = e * bite * (t**3 / (4 * long**3) + t * long / (3 * r * r))
        mu = number(p, "mu", None, 0.3)
        torque = mu * q * math.pi * d * r
        out |= {
            "line_force": q,
            "friction_torque": torque,
            "friction_power": torque * speed,
            "stretch": bite / r,
            "bite_left": bite / 2 - run / 2,
        }
        # limits of practice: 40 N/m of load, 0.5 m/s with grease, 10 % of stretch, half of the bite lost in time
        good = [q >= 10, v <= 0.5, bite / r <= 0.1, out["bite_left"] > 0]
        out["ok"] = all(good)
        words = [
            f"TPU lip {fmt_sig(t * 1e3)} x {fmt_sig(long * 1e3)} mm that bites {fmt_sig(bite * 1e3, 2)} mm on a "
            "shaft of "
            f"{fmt_sig(d * 1e3)} mm: {fmt_sig(q, 3)} N/m, brakes {fmt_sig(torque * 1e3, 3)} mN m, "
            f"{fmt_sig(out['friction_power'], 2)} W at "
            f"{fmt_sig(v, 2)} m/s",
            "good for grease and splashes" if out["ok"] else "NOT good: see the limits",
        ]
        ctx.warn(
            "Limits of practice, not tested here: 10 N/m or more, up to 0.5 m/s with grease, stretch below 10 %, "
            "half of the bite lost in time. "
            "Print the ring flat with the lip as a cone of one or two perimeters, no seam on its edge: dress it "
            "with a hot round bar. The "
            "shaft under it smooth: steel bar, never a printed surface. It keeps grease and splashes, not a "
            "level of oil above it. Two lips "
            "with grease between them last longer."
        )
    else:
        gap, long = _opt(p, "gap", "length", 3e-4), _opt(p, "length", "length", 8e-3)
        head = _opt(p, "oil_head", "length", 0.0)
        out |= {"gap": gap, "gap_left": gap - run}
        if head:
            push = number(p, "density", "density", 900.0) * 9.80665 * head
            out["leak"] = (
                math.pi
                * d
                * gap**3
                * push
                / (12 * number(p, "viscosity", "dynamic_viscosity", 0.2) * long)
            )
        out["ok"] = out["gap_left"] >= 1e-4 and not head
        words = [
            f"labyrinth with {fmt_sig(gap * 1e3, 2)} mm of gap over {fmt_sig(long * 1e3)} mm: no friction, "
            f"{fmt_sig(out['gap_left'] * 1e3, 2)} mm "
            "left at the worst point",
            (
                f"with oil standing {fmt_sig(head * 1e3)} mm above it {fmt_sig(out['leak'] * 1e6 * 3600, 3)} ml/h run "
                "out: only for grease"
                if head
                else "good for grease"
                if out["ok"]
                else "TOO tight for this runout"
            ),
        ]
        ctx.warn(
            "Two or three rings that enter each other, with a groove at the bottom that drains inwards, packed "
            "with grease. It stops splashes and "
            "dust, never a level of oil. Axial gaps 0.5 mm."
        )
    _set(
        ctx,
        out,
        {
            "speed": "m/s",
            "line_force": "N/m",
            "friction_torque": "N*m",
            "friction_power": "W",
            "gap gap_left bite_left": "m",
            "leak": "m^3/s",
        },
    )
    ctx.formula = (
        "q = E d (t^3/(4 L^3) + t L/(3 r^2)); T = mu q pi D r; labyrinth Q = pi D c^3 dp/(12 eta L)"
    )
    ctx.formatted = sentence(words)
    return out


# ------------------------------------------------------------------ oil for each mounting position

_DOWN = {"B3": (2, 1), "B8": (2, -1), "B6": (1, 1), "B7": (1, -1), "V5": (0, 1), "V6": (0, -1)}


def _three(raw: Any, what: str) -> list[float]:
    if not isinstance(raw, list) or len(raw) != 3:
        raise _bad(f"params.{what}: three lengths x, y, z.")
    out = []
    for x in raw:
        zero = (x[0] if isinstance(x, list) and x else x) == 0
        out.append(0.0 if zero else float(qty({"v": x}, "v", "length") or 0.0))
    return out


@op("oil_fill", ("box", "wheels", "openings", "dip", "positions"))
def _oil_fill(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = (
        '{"box": [[80,"mm"],[60,"mm"],[80,"mm"]], "wheels": [{"at": [[40,"mm"],[30,"mm"],[40,"mm"]], "axis": "y", "d": [60,"mm"],'
        '"b": [12,"mm"]}], "openings": {"output": {"at": [[40,"mm"],[0,"mm"],[40,"mm"]], "d": [12,"mm"]}}}'
    )
    box = _three(p.get("box"), "box, inside of the housing")
    raw = p.get("wheels")
    if not isinstance(raw, list) or not raw:
        raise _bad(
            "params.wheels: list of {at [x, y, z], axis, d, b}, from the corner of the inside.",
            example,
        )
    axes = "xyz"
    wheels = []
    for x in raw:
        if not isinstance(x, dict) or x.get("axis") not in tuple(axes):
            raise _bad("params.wheels: each has at, axis x, y or z, d and b.", example)
        wheels.append(
            (
                _three(x.get("at"), "wheels at"),
                axes.index(x["axis"]),
                need(x, "d", "length"),
                need(x, "b", "length"),
            )
        )
    holes = p.get("openings") or {}
    if not isinstance(holes, dict):
        raise _bad("params.openings: {name: {at, d}} of the shafts that go out.", example)
    dip = _opt(p, "dip", "length", 5e-3)
    wanted = p.get("positions") or list(_DOWN)
    if not isinstance(wanted, list) or any(w not in _DOWN for w in wanted):
        raise _bad(f"params.positions: a list among {', '.join(_DOWN)}.", example)
    n = 64
    grid = [(np.arange(n) + 0.5) / n * s for s in box]
    at = np.meshgrid(*grid, indexing="ij")
    free = np.ones((n, n, n), bool)
    for centre, axis, d, b in wheels:
        other = [i for i in range(3) if i != axis]
        r2 = sum((at[i] - centre[i]) ** 2 for i in other)
        free &= ~((r2 < d * d / 4) & (abs(at[axis] - centre[axis]) < b / 2))
    cell = math.prod(box) / n**3
    rows: dict[str, dict[str, Any]] = {}
    for name in wanted:
        up, sign = _DOWN[name]

        def height(x: Any, up: int = up, sign: int = sign) -> Any:
            return x if sign > 0 else box[up] - x

        lows = []
        for centre, axis, d, b in wheels:
            half = b / 2 if axis == up else d / 2
            lows.append(height(centre[up]) - half)
        level = max(min(lows), 0.0) + dip
        wet = [i + 1 for i, low in enumerate(lows) if low < level]
        under = [
            k
            for k, h in holes.items()
            if height(_three(h.get("at"), "openings at")[up]) - need(h, "d", "length") / 2 < level
        ]
        rows[name] = {
            "level": level,
            "volume": float((free & (height(at[up]) < level)).sum()) * cell,
            "wheels_in_oil": wet,
            "seals_under_oil": under,
        }
    out: dict[str, Any] = {
        "positions": rows,
        "free_volume": float(free.sum()) * cell,
        "grease_volume": 0.4 * float(free.sum()) * cell,
        "ok": not any(r["seals_under_oil"] for r in rows.values()),
    }
    _set(ctx, out, {"free_volume grease_volume": "m^3"})
    ctx.formula = (
        "level = lowest wheel + dip; volume counted on a grid of 64^3 cells without the wheels"
    )
    ctx.formatted = sentence(
        [
            "; ".join(
                f"{k}: {fmt_sig(r['volume'] * 1e6, 3)} ml, {fmt_sig(r['level'] * 1e3, 3)} mm deep"
                + (
                    f", under oil: {', '.join(r['seals_under_oil'])}"
                    if r["seals_under_oil"]
                    else ""
                )
                for k, r in rows.items()
            ),
            f"grease instead, in every position: {fmt_sig(out['grease_volume'] * 1e6, 3)} ml, 40 % of the free room",
        ]
    )
    ctx.warn(
        "Axes: z up in B3, upside down B8; on the sides along y B6 and B7; on the ends along x V5 and V6. "
        "Breather at the highest point, drain at "
        "the lowest, a plug to read the level: in every position that is sold. A seal under oil must be a "
        "real lip seal: a printed one weeps. "
        "For a printed box soft grease (NLGI 00 or 0) works in all the positions with one filling."
    )
    return out


# ------------------------------------------------------------------ the series


@op(
    "right_angle_series",
    (
        *(
            "space",
            "ratios",
            "n1",
            "motor_torque",
            "material1",
            "material2",
            "lubrication",
            "hours",
            "duty",
            "K_A",
            "safety",
        ),
        *(
            "tolerance",
            "ambient",
            "print_axis",
            "layer_share",
            "shaft1",
            "shaft2",
            "shaft2_bore",
            "shaft2_material",
            "bearing2",
        ),
        *("span2", "overhang2", "housing", "sigma_allow"),
    ),
)
def _right_angle(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = (
        '{"space": [70, "mm"], "ratios": [1, 2, 3, 4], "n1": [300, "rpm"], "motor_torque": 0.25, "material1": "bambu_pa6_cf", '
        '"shaft1": [5, "mm"], "shaft2": [12, "mm"], "bearing2": "6001", "span2": [60, "mm"], "overhang2": [20, "mm"]}'
    )
    room = need(p, "space", "length")
    ratios = p.get("ratios")
    if not isinstance(ratios, list) or not 1 <= len(ratios) <= 10:
        raise _bad("params.ratios: a list of 1 to 10 ratios.", example)
    if any(
        isinstance(r, bool) or not isinstance(r, (int, float)) or not 1 <= r <= 8 for r in ratios
    ):
        raise _bad("params.ratios of one bevel pair: 1 to 8.", example)
    gear_keys = (
        "n1",
        "material1",
        "material2",
        "lubrication",
        "hours",
        "duty",
        "K_A",
        "safety",
        "ambient",
        "print_axis",
        "layer_share",
    )
    q = load_case(
        {**{k: p[k] for k in gear_keys if p.get(k) is not None}, "T1": 1.0, "teeth": "bevel"}
    )
    w1, turns, tol = q["w"], q["cycles"], _opt(p, "tolerance", None, 0.03)
    motor = _opt(p, "motor_torque", "torque", 0.0)
    d1, d2 = _opt(p, "shaft1", "length", 5e-3), need(p, "shaft2", "length")
    bore = _opt(p, "shaft2_bore", "length", 0.0)
    name = str(p.get("bearing2", "")).strip()
    table = parts()["bearings"]
    if name not in table:
        raise _bad(f"params.bearing2: one of {', '.join(table)}.", example)
    inner, outer, wide, c, _c0 = table[name]
    if abs(inner / 1e3 - d2) > 1e-6:
        raise _bad(
            f"params.bearing2: {name} has a bore of {inner:g} mm, the shaft is {d2 * 1e3:g} mm.",
            example,
        )
    span, over = need(p, "span2", "length"), need(p, "overhang2", "length")
    steel = str(p.get("shaft2_material", "steel")).lower() == "steel"
    stock2 = None if steel else _stock({"material": p["shaft2_material"]}, ctx)
    allow = number(p, "sigma_allow", "pressure", 80e6)
    house = _plastic_of(p, "housing", ctx)
    hours = number(p, "hours", None, 500.0)
    modulus = math.pi * (d2**4 - bore**4) / (32 * d2)

    def torque_of_shaft(radial: float, n2: float) -> float:
        """Torque that the output shaft holds with this radial load in the middle of its end."""
        m = radial * over
        if stock2 is None:
            s = m / modulus
            return 0.0 if s >= allow else math.sqrt((allow**2 - s * s) / 3) * 2 * modulus
        lo, hi = 0.0, 1e3
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (
                (mid, hi)
                if shaft_use(stock2, d2, bore, False, mid, m, n2 * 60 * hours) * 2 <= 1
                else (lo, mid)
            )
        return lo

    rows: list[dict[str, Any]] = []
    for want in ratios:
        best: tuple[float, float, int, int, float, float] | None = None
        for m_mm in _MODULES:
            m = m_mm / 1e3
            for z1 in range(12, 61):
                z2 = round(z1 * want)
                if abs(z2 / z1 / want - 1) > tol:
                    continue
                lean = math.atan2(z1, z2)
                cone = m / 2 * math.hypot(z1, z2)
                if max(z2 + 2 * math.sin(lean), z1 + 2 * math.cos(lean)) * m > room:
                    break
                b = min(math.floor(cone / 3 * 2e3) / 2e3, 12 * m)
                inside = m * z1 * (1 - b / cone) - 2.5 * m  # root of the pinion at its small end
                if b < 4 * m or inside < d1 + 4e-3:
                    continue
                t = _carries(q, w1, turns, m, b, (z1, z2), 0.0)
                if best is None or t > best[0]:
                    best = (t, m, z1, z2, b, cone)
        if best is None or best[0] <= 0:
            rows.append({"ratio_wanted": want, "ok": False})
            continue
        t1, m, z1, z2, b, cone = best
        real, lean = z2 / z1, math.atan2(z1, z2)
        n2 = w1 * _RPM / real
        eta = 0.96  # teeth and two pairs of bearings with their seals
        by_shaft = torque_of_shaft(0.0, n2)
        rated = min(t1 * real * eta, by_shaft)
        t2 = min(rated, motor * real * eta) if motor else rated
        mean1 = m * z1 * (1 - b / (2 * cone))
        ft = 2 * (t2 / eta / real) / mean1
        rad1, ax1 = (
            ft * math.tan(math.radians(20)) * math.cos(lean),
            ft * math.tan(math.radians(20)) * math.sin(lean),
        )
        # wheel between the two bearings of the output shaft; its thrust rad1 acts at its mean radius
        reaction = math.hypot(ft / 2, ax1 / 2 + rad1 * mean1 * real / 2 / span)
        life_load = c * (1e6 / (60 * n2 * hours)) ** (1 / 3)
        seat = 0.25 * house.strength * outer * wide * 1e-6
        by_bearing = min(life_load, 0.5 * c, seat)
        room_left = max(by_bearing - reaction, 0.0) * span / (span + over)
        lo, hi = 0.0, 1e5
        for _ in range(50):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if torque_of_shaft(mid, n2) >= t2 else (lo, mid)
        radial = min(room_left, lo)
        what = (
            "shaft" if radial == lo else "seat in the housing" if by_bearing == seat else "bearing"
        )
        row = {
            "ratio_wanted": want,
            "ratio": real,
            "n2_rpm": n2,
            "m": m,
            "z1": z1,
            "z2": z2,
            "b": b,
            "cone_distance": cone,
            "cone_angle_1": math.degrees(lean),
            "pinion_back": m * z2 / 2,
            "wheel_back": m * z1 / 2,
            "Mn2": rated,
            "Pn1": rated / eta / real * w1,
            "T2": t2,
            "limit": "motor"
            if motor and t2 < rated
            else "teeth"
            if rated < by_shaft
            else "output shaft",
            "Rn2": radial,
            "Rn2_limit": what,
            "pinion_radial": math.hypot(ft, rad1),
            "pinion_axial": ax1,
            "ok": True,
        }
        rows.append(row)
    good = [r for r in rows if r["ok"]]
    if not good:
        raise _bad("No ratio fits: a larger space, a thinner input shaft or other ratios.")
    for key, name_ in (("pinion_back", "pinion_spacer"), ("wheel_back", "wheel_spacer")):
        far = max(r[key] for r in good)
        for r in good:
            r[name_] = far - r[key]
    out: dict[str, Any] = {"series": rows, "made": len(good), "ok": len(good) == len(rows)}
    ctx.units = {}
    ctx.formula = "bevel pairs on the same axes; Mn2: least of teeth and shaft; Rn2: least of life, C/2, seat, bending"
    ctx.formatted = sentence(
        [
            f"{len(good)} of {len(rows)} ratios in a housing with {fmt_sig(room * 1e3)} mm inside: "
            + "; ".join(
                f"i {fmt_sig(r['ratio'], 3)}: {r['z1']}/{r['z2']} m{fmt_sig(r['m'] * 1e3)} b{fmt_sig(r['b'] * 1e3)}, "
                f"Mn2 {fmt_sig(r['Mn2'], 3)} N m, "
                f"Pn1 {fmt_sig(r['Pn1'], 3)} W, Rn2 {fmt_sig(r['Rn2'], 3)} N, limit {r['limit']}"
                for r in good
            )
        ]
    )
    if p.get("print_axis") == "horizontal":
        ctx.warn(LAYER_WARNING)
    ctx.warn(
        "Lengths in m, torques in N m. pinion_back and wheel_back: from the crossing of the axes to the back "
        "of each gear at its pitch circle; "
        "the spacers fill what is left to the longest, so that the same bearings serve every ratio. A series "
        "needs shims of 0.1 and 0.2 mm "
        "to set the play. pinion_radial and pinion_axial load the motor bearings when the pinion sits on the "
        "motor shaft: compare them with "
        "its data sheet, otherwise give the pinion a shaft with two bearings of its own. Values to be proved "
        "on a test bench."
    )
    return out
