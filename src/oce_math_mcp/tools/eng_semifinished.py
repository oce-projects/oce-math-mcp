"""eng_calc: semi-finished products and parts bought by standard (D212): weight and cutting of bars, tubes and sheets,
involute splines, wire for springs, blind rivets, screws of stainless steel.
"""

from __future__ import annotations

import math
from typing import Any

from scipy.optimize import brentq

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need
from .eng_design import number, op, sentence
from .eng_fasteners import _pitches  # pyright: ignore[reportPrivateUsage]
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_material_choice import _score, _tables  # pyright: ignore[reportPrivateUsage]


def _mm(v: float, digits: int = 5) -> str:
    return fmt_sig(v * 1e3, digits)


def density_of(name: str) -> tuple[float, str]:
    """Density and name of the first material of the table that answers to a name."""
    rows = [r for r in _tables()["engineering_materials"]["rows"] if "density_kg_m3" in r]
    best = max(rows, key=lambda r: _score(r, name))
    if not _score(best, name):
        usual = {
            "steel": 7850.0,
            "stainless steel": 7900.0,
            "cast iron": 7200.0,
            "brass": 8440.0,
            "bronze": 8800.0,
        }
        if name.strip().lower() in usual:
            return usual[name.strip().lower()], name.strip().lower()
        raise _bad(f"params.material: '{name}' is not in the table; give density.")
    return best["density_kg_m3"], best["name"]


# shape -> keys it needs
_STOCK = {
    "round": "d", "square": "a", "hexagon": "a", "octagon": "a", "flat": "b t", "tube": "D t", "square_tube": "a t",
    "rectangular_tube": "a b t",
    "angle": "a b t", "sheet": "width t", "disc": "D t", "ring": "D d t", "ball": "d",
}  # fmt: skip


@op(
    "stock_weight",
    (
        "shape",
        "d",
        "D",
        "a",
        "b",
        "t",
        "width",
        "length",
        "count",
        "material",
        "density",
        "bar_length",
        "kerf",
        "clamp",
        "price",
    ),
)
def _stock(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    shape = choice(p, "shape", tuple(_STOCK))
    keys = _STOCK[shape].split()
    if odd := [
        k for k in ("d", "D", "a", "b", "t", "width") if p.get(k) is not None and k not in keys
    ]:
        raise _bad(f"params.{odd[0]} does not count for {shape}: it uses {', '.join(keys)}.")
    v = {k: need(p, k, "length") for k in keys}
    t = v.get("t", 0.0)
    least = {
        "tube": v.get("D", 0) / 2,
        "square_tube": v.get("a", 0) / 2,
        "rectangular_tube": min(v.get("a", 0), v.get("b", 0)) / 2,
        "angle": min(v.get("a", 0), v.get("b", 0)),
    }.get(shape)
    if least is not None and t >= least:
        raise _bad("params.t is too thick: no hollow is left.")
    if shape == "ring" and v["d"] >= v["D"]:
        raise _bad("params.d is the hole, smaller than D.")
    whole = shape in ("disc", "ring", "ball")
    area = {
        "round": lambda: math.pi / 4 * v["d"] ** 2, "square": lambda: v["a"] ** 2,
        "hexagon": lambda: math.sqrt(3) / 2 * v["a"] ** 2,
        "octagon": lambda: 2 * (math.sqrt(2) - 1) * v["a"] ** 2, "flat": lambda: v["b"] * t,
        "tube": lambda: math.pi * t * (v["D"] - t),
        "square_tube": lambda: 4 * t * (v["a"] - t), "rectangular_tube": lambda: 2 * t * (v["a"] + v["b"] - 2 * t),
        "angle": lambda: t * (v["a"] + v["b"] - t), "sheet": lambda: v["width"] * t, "disc": lambda: math.pi / 4 * v["D"] ** 2,
        "ring": lambda: math.pi / 4 * (v["D"] ** 2 - v["d"] ** 2), "ball": lambda: 0.0,
    }[shape]()  # fmt: skip
    if whole and p.get("length") is not None:
        raise _bad(f"params.length does not count for a {shape}.")
    length = None if whole else need(p, "length", "length")
    volume = (
        math.pi / 6 * v["d"] ** 3 if shape == "ball" else area * (t if whole else length or 0.0)
    )
    if p.get("density") is not None:
        if p.get("material") is not None:
            raise _bad("Give material or density.")
        rho, name = need(p, "density", "density"), "the given density"
    else:
        rho, name = density_of(str(p.get("material", "steel")))
    n = _count(p, "count", 1)
    out: dict[str, Any] = {
        "mass_each": volume * rho,
        "mass": n * volume * rho,
        "density": rho,
        "material": name,
    }
    said = [
        f"{fmt_sig(out['mass_each'], 4)} kg each",
        *([f"{n} pieces {fmt_sig(out['mass'], 4)} kg"] if n > 1 else []),
        f"density {rho:g} kg/m3 of {name}",
    ]
    if length is not None:
        out["mass_per_metre"] = area * rho
        said.append(f"{fmt_sig(area * rho, 4)} kg for each metre")
    weight = out["mass"]
    if p.get("bar_length") is not None:
        if length is None:
            raise _bad("params.bar_length counts for pieces cut from a length.")
        bar, kerf = need(p, "bar_length", "length"), _opt(p, "kerf", "length", 0.003)
        rest = _opt(p, "clamp", "length", 0.0) if p.get("clamp") is not None else 0.0
        each = math.floor((bar - rest + kerf) / (length + kerf) + 1e-9)
        if each < 1:
            raise _bad("A piece is longer than the bar.")
        bars = math.ceil(n / each)
        out |= {
            "pieces_per_bar": each,
            "bars": bars,
            "left_over": bar - each * length - (each - 1) * kerf,
            "used_share": n * length / (bars * bar),
        }
        out["mass_to_buy"] = bars * bar * area * rho
        weight = out["mass_to_buy"]
        said.append(
            f"{bars} bars of {fmt_sig(bar, 4)} m, {each} pieces each, {fmt_sig(weight, 4)} "
            f"kg to buy, {fmt_sig(out['used_share'] * 100, 3)} % used"
        )
    elif p.get("kerf") is not None or p.get("clamp") is not None:
        raise _bad("params.kerf and clamp count with bar_length.")
    if p.get("price") is not None:
        out["cost"] = weight * need(p, "price", None)
        said.append(f"cost {fmt_sig(out['cost'], 5)}")
    ctx.warn(
        "Exact sizes, sharp corners: rolled tubes and sections have radii and tolerances, a few percent in weight."
    )
    ctx.formula = (
        "mass = area x length x density; pieces per bar = (bar - clamp + kerf) / (length + kerf)"
    )
    _set(
        ctx,
        out,
        {
            "mass_each mass mass_to_buy": "kg",
            "density": "kg/m3",
            "mass_per_metre": "kg/m",
            "left_over": "m",
        },
    )
    ctx.formatted = sentence(said)
    return out


# ------------------------------------------------------------------ involute splines

_MODULES = (0.5, 0.6, 0.75, 0.8, 1, 1.25, 1.5, 1.75, 2, 2.5, 3, 4, 5, 6, 8, 10)


def _inv(a: float) -> float:
    return math.tan(a) - a


def spline_sizes(reference: float, m: float, z: int) -> dict[str, float]:
    """Nominal sizes of an involute spline of 30 degrees centred on the flanks, in the unit of the inputs."""
    shift = (reference - m * z - 1.1 * m) / 2
    return {
        "pitch_d": m * z, "base_d": m * z * math.cos(math.radians(30)), "profile_shift": shift / m,
        "shaft_outside": reference - 0.2 * m, "shaft_root": reference - 2.2 * m, "hub_inside": reference - 2 * m,
        "hub_root": reference,
        "tooth_thickness": m * math.pi / 2 + 2 * shift * math.tan(math.radians(30)),
    }  # fmt: skip


def over_pins(m: float, z: int, thick: float, pin: float) -> float:
    """Size over two pins laid in opposite gaps of an external involute spline of 30 degrees."""
    a, d = math.radians(30), m * z
    base = d * math.cos(a)
    want = thick / d + _inv(a) + pin / base - math.pi / z
    b = float(brentq(lambda x: _inv(x) - want, 1e-9, 1.5))  # pyright: ignore[reportArgumentType]
    centre = base / math.cos(b)
    return pin + (centre if z % 2 == 0 else centre * math.cos(math.pi / 2 / z))


@op(
    "involute_spline",
    ("reference_d", "module", "teeth", "T", "length", "p_allowed", "pin", "load_share"),
)
def _spline(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    ref = need(p, "reference_d", "length") * 1e3
    if p.get("module") is not None:
        m = need(p, "module", "length") * 1e3
        if min(abs(m / k - 1) for k in _MODULES) > 1e-6:
            ctx.warn(
                f"Module {m:g} mm is not in the series: {', '.join(f'{k:g}' for k in _MODULES)}."
            )
    else:
        m = next((k for k in _MODULES if ref / k <= 32), 10)
    usual = math.floor(ref / m - 1.1 + 0.1 + 1e-9)  # the shift stays from -0.05 to 0.45 modules
    z = _count(p, "teeth", max(6, usual), lo=4)
    s = spline_sizes(ref, m, z)
    if not -0.06 <= s["profile_shift"] <= 0.56:
        raise _bad(
            f"With module {m:g} mm the teeth are {usual}, or one more or "
            f"less: the profile shift of {z} is {s['profile_shift']:.2f}."
        )
    out: dict[str, Any] = {
        "module": m / 1e3,
        "teeth": z,
        "profile_shift": s.pop("profile_shift"),
    } | {k: v / 1e3 for k, v in s.items()}
    said = [
        f"{ref:g} x {m:g} x {z}",
        f"shaft {s['shaft_outside']:g} outside, {s['shaft_root']:g} mm root",
        f"hub {s['hub_inside']:g} bore, {s['hub_root']:g} mm root",
    ]
    pin = need(p, "pin", "length") * 1e3 if p.get("pin") is not None else 2 * m
    try:
        over = over_pins(m, z, s["tooth_thickness"], pin)
    except ValueError:
        raise _bad("params.pin does not touch the flanks: take about twice the module.") from None
    if over < s["shaft_outside"]:
        raise _bad("params.pin is too small: it lies below the tips.")
    out |= {"pin": pin / 1e3, "over_pins": over / 1e3}
    said.append(f"{over:.3f} mm over pins of {pin:g}")
    if p.get("T") is not None:
        length, part = need(p, "length", "length"), _opt(p, "load_share", None, 0.75)
        high = (s["shaft_outside"] - s["hub_inside"]) / 2e3
        mean = (s["shaft_outside"] + s["hub_inside"]) / 2e3
        out["pressure"] = 2 * need(p, "T", "torque") / (mean * high * z * length * part)
        said.append(f"pressure on the flanks {fmt_sig(out['pressure'] / 1e6, 4)} MPa")
        if p.get("p_allowed") is not None:
            out["ok"] = out["pressure"] <= need(p, "p_allowed", "pressure")
            said.append("holds" if out["ok"] else "does NOT hold")
    ctx.warn(
        "Nominal sizes, without the allowance of the fit (9H 8f is usual): the maker of the hob gives the limits."
    )
    ctx.formula = (
        "DIN 5480 proportions: shift = (dB - m z - 1.1 m) / 2; tips dB - 0.2 m and dB - 2 m; roots dB - 2.2 m and dB; "
        "p = 2 T / (dm h z L share)"
    )
    _set(
        ctx,
        out,
        {
            "module pitch_d base_d shaft_outside shaft_root hub_inside hub_root tooth_thickness pin over_pins": "m",
            "pressure": "Pa",
        },
    )
    ctx.formatted = sentence(said)
    return out


# ------------------------------------------------------------------ wire, rivets, stainless screws

# patented cold drawn wire: strength in MPa = a - b log10(d in mm), sizes in mm
_WIRE = {"SL": (1720, 660, 1, 10), "SM": (1980, 740, 0.3, 20), "SH": (2220, 820, 0.3, 20)}


@op("spring_wire", ("grade", "d", "stress", "load"))
def _wire(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    grade = choice(p, "grade", tuple(_WIRE), "SM")
    a, b, low, high = _WIRE[grade]
    d = need(p, "d", "length") * 1e3
    if not low <= d <= high:
        raise _bad(f"params.d: wire {grade} goes from {low:g} to {high:g} mm.")
    rm = (a - b * math.log10(d)) * 1e6
    load = choice(p, "load", ("static", "dynamic"), "static")
    share = {"static": 0.5, "dynamic": 0.3}[load]
    out: dict[str, Any] = {
        "Rm": rm,
        "shear_allowed": share * rm,
        "shear_at_solid": 0.56 * rm,
        "mass_per_metre": math.pi / 4 * (d / 1e3) ** 2 * 7850,
    }
    said = [
        f"wire {grade} {d:g} mm: Rm about {fmt_sig(rm / 1e6, 4)} MPa",
        f"shear in work {fmt_sig(share * rm / 1e6, 4)} MPa, at solid length up to {fmt_sig(0.56 * rm / 1e6, 4)} MPa",
    ]
    if p.get("stress") is not None:
        tau = need(p, "stress", "pressure")
        out["ok"] = tau <= share * rm
        said.append(f"{fmt_sig(tau / 1e6, 4)} MPa is {'allowed' if out['ok'] else 'TOO MUCH'}")
    if load == "dynamic":
        ctx.warn(
            "For a spring that moves take SM or SH of the dynamic kind (DM, "
            "DH), shot peened, and check the fatigue with spring_helical."
        )
    ctx.warn(
        "Least strength of patented cold drawn wire, up to about 80 C. "
        "Stainless and oil tempered wire have other tables: ask the maker."
    )
    ctx.formula = "Rm = a - b log10(d); shear 0.5 Rm at rest (0.3 when it moves), 0.56 Rm with the coils closed"
    _set(ctx, out, {"Rm shear_allowed shear_at_solid": "Pa", "mass_per_metre": "kg/m"})
    ctx.formatted = sentence(said)
    return out


@op(
    "blind_rivet",
    (
        "d",
        "sheets",
        "F_shear",
        "F_pull",
        "shear_each",
        "pull_each",
        "safety",
        "sheet_strength",
        "grip_max",
    ),
)
def _rivet(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d = need(p, "d", "length")
    raw = p.get("sheets")
    if not isinstance(raw, list) or not 2 <= len(raw) <= 6:
        raise _bad(
            "params.sheets: thickness of each sheet, from the head.",
            '{"sheets": [[1.5, "mm"], [2, "mm"]]}',
        )
    t = [need({"sheets": x}, "sheets", "length") for x in raw]
    grip = sum(t)
    safety = number(p, "safety", None, 2.0)
    out: dict[str, Any] = {
        "grip": grip,
        "hole_min": d + 1e-4,
        "hole_max": d + 2e-4,
        "edge": 2 * d,
        "pitch": 3 * d,
        "body_length": grip + d,
    }
    said = [
        f"grip {_mm(grip)} mm",
        f"drill {_mm(d + 1e-4)} to {_mm(d + 2e-4)} mm",
        f"edge at least {_mm(2 * d)}, pitch at least {_mm(3 * d)} mm",
        f"body about {_mm(grip + d)} mm long",
    ]
    if p.get("grip_max") is not None:
        out["grip_ok"] = grip <= need(p, "grip_max", "length")
        out["ok"] = out["grip_ok"]
        if not out["ok"]:
            said.append("the grip is TOO LONG for this rivet")
    use = 0.0
    for who in ("shear", "pull"):
        if p.get(f"F_{who}") is None:
            continue
        load = need(p, f"F_{who}", "force")
        if p.get(f"{who}_each") is None:
            raise _bad(
                f"params.{who}_each is the {who} strength of one rivet: it is in the sheet of its maker, by metal and diameter."
            )
        each = need(p, f"{who}_each", "force") / safety
        if who == "shear" and p.get("sheet_strength") is not None:
            bear = 1.5 * need(p, "sheet_strength", "pressure") * d * min(t) / safety
            out["bearing_each"] = bear
            each = min(each, bear)
        use += load / each
    if use:
        out["rivets"] = math.ceil(use - 1e-9)
        said.insert(0, f"{out['rivets']} rivets")
    if t[-1] < t[0]:
        ctx.warn("The thicker sheet goes at the blind side, where the rivet swells.")
    ctx.warn(
        "A rivet with an open body lets water in. Aluminium rivets in stainless steel corrode: galvanic_pair."
    )
    ctx.formula = (
        "rivets = F_shear / (strength / safety) + F_pull / (strength / safety); hole d + 0.1 to 0.2 mm; "
        "body = grip + d"
    )
    _set(ctx, out, {"grip hole_min hole_max edge pitch body_length": "m", "bearing_each": "N"})
    ctx.formatted = sentence(said)
    return out


_CLASS = {"50": (500e6, 210e6), "70": (700e6, 450e6), "80": (800e6, 600e6)}


@op("stainless_screw", ("size", "class", "mu", "use", "F", "head_d"))
def _stainless(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    name = str(p.get("size", "")).upper().strip()
    if (
        not name.startswith("M")
        or not name[1:].replace(".", "", 1).isdigit()
        or float(name[1:]) not in _pitches()
    ):
        raise _bad(
            "params.size is a metric size with coarse pitch, such as M8.",
            '{"size": "M8", "class": "70"}',
        )
    d = float(name[1:]) / 1e3
    pitch = _pitches()[d * 1e3 if d * 1e3 in _pitches() else float(name[1:])][0] / 1e3
    raw = str(p.get("class", "70")).upper().replace("A2-", "").replace("A4-", "")
    if raw not in _CLASS:
        raise _bad("params.class: 50, 70 or 80 (A2-70, A4-80).")
    if d > 0.024 and raw != "50":
        ctx.warn("Above M24 the class 70 and 80 hold only if the maker agrees.")
    mu, use = _opt(p, "mu", None, 0.2), _opt(p, "use", None, 0.9)
    rm, rp = _CLASS[raw]
    h = math.sqrt(3) / 2 * pitch
    d2, d3 = d - 0.75 * h, d - 17 / 12 * h
    ds = (d2 + d3) / 2
    area = math.pi / 4 * ds**2
    # shear of the twist taken at the surface, without the plastic reserve of the newer rule: as the tables for A2 and A4
    twist = 4 / (1 + d3 / d2) * (pitch / (math.pi * d2) + 1.155 * mu)
    preload = use * rp * area / math.sqrt(1 + 3 * twist**2)
    head = number(p, "head_d", "length", 1.5 * d)
    hole = 1.1 * d
    torque = preload * (0.159 * pitch + 0.578 * d2 * mu + (head + hole) / 4 * mu)
    out: dict[str, Any] = {
        "preload": preload,
        "torque": torque,
        "area": area,
        "breaks_at": rm * area,
        "yields_at": rp * area,
    }
    said = [
        f"{name} class {raw}, friction {mu:g}: torque {fmt_sig(torque, 3)} N m, preload {fmt_sig(preload / 1e3, 3)} kN",
        f"yields at {fmt_sig(rp * area / 1e3, 3)} kN",
    ]
    if p.get("F") is not None:
        out["safety"] = rp * area / need(p, "F", "force")
        out["ok"] = out["safety"] >= 1.5
        said.append(f"safety on yield {fmt_sig(out['safety'], 3)}")
    ctx.warn(
        "Stainless threads seize: grease them, turn slowly. Dry friction can be 0.3 and more, and the preload falls."
    )
    ctx.formula = (
        "F = use Rp0.2 As / sqrt(1 + 3 (4 / (1 + d3/d2) (P/(pi d2) + 1.155 mu))^2); "
        "T = F (0.159 P + 0.578 d2 mu + Dm mu / 2)"
    )
    _set(ctx, out, {"preload breaks_at yields_at": "N", "torque": "N*m", "area": "m2"})
    ctx.formatted = sentence(said)
    return out
