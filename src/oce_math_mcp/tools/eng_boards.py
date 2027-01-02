"""eng_calc: power electronics and circuit boards, level 45 (D159).

Converters in the ideal steady state (volt-second balance), with the loss terms given by the caller; MOSFET losses by
conduction, switching with a straight crossing and gate charge; tracks with the fitted curves of IPC-2221, I = k
dT^0.44 A^0.725; impedance of a microstrip with the closed formulas of Hammerstad and Jensen (1980) and of a stripline
with the exact elliptic integrals of Cohn for a thin strip; preferred values of IEC 60063; any linear circuit by nodal
analysis; Sallen-Key low-pass; Johnson noise.
"""

from __future__ import annotations

import cmath
import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import celsius, choice, fmt_sig, need, qty
from .eng_design import number, op, share
from .eng_llm import _bad, _opt

_K = 1.380649e-23
_R40 = (
    *(
        1.0,
        1.06,
        1.12,
        1.18,
        1.25,
        1.32,
        1.4,
        1.5,
        1.6,
        1.7,
        1.8,
        1.9,
        2.0,
        2.12,
        2.24,
        2.36,
        2.5,
        2.65,
        2.8,
        3.0,
    ),
    *(
        3.15,
        3.35,
        3.55,
        3.75,
        4.0,
        4.25,
        4.5,
        4.75,
        5.0,
        5.3,
        5.6,
        6.0,
        6.3,
        6.7,
        7.1,
        7.5,
        8.0,
        8.5,
        9.0,
        9.5,
    ),
)
_E24 = (
    1.0,
    1.1,
    1.2,
    1.3,
    1.5,
    1.6,
    1.8,
    2.0,
    2.2,
    2.4,
    2.7,
    3.0,
    3.3,
    3.6,
    3.9,
    4.3,
    4.7,
    5.1,
    5.6,
    6.2,
    6.8,
    7.5,
    8.2,
    9.1,
)


@op(
    "switching_converter",
    (
        "type",
        "V_in",
        "V_out",
        "I_out",
        "f",
        "ripple_ratio",
        "L",
        "ripple_voltage",
        "C",
        "esr",
        "V_drop",
        "efficiency",
    ),
)
def _converter(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "type", ("buck", "boost", "buck_boost"))
    vi, vo, io, f = (
        need(p, "V_in", "voltage"),
        need(p, "V_out", "voltage"),
        need(p, "I_out", "current"),
        need(p, "f", "frequency"),
    )
    vd = _opt(p, "V_drop", "voltage", 0.0)
    if kind == "buck":
        if vo >= vi:
            raise _bad("A buck lowers the voltage: V_out < V_in.")
        d, il, on = (vo + vd) / (vi + vd), io, vi - vo
    elif kind == "boost":
        if vo <= vi:
            raise _bad("A boost raises the voltage: V_out > V_in.")
        d = 1 - vi / (vo + vd)
        il, on = io / (1 - d), vi
    else:
        d = (vo + vd) / (vi + vo + vd)
        il, on = io / (1 - d), vi
    ind = qty(p, "L", "inductance", need=False)
    if ind is None:
        ind = on * d / (f * number(p, "ripple_ratio", None, 0.3) * il)
    di = on * d / (f * ind)
    edge = di / 2 * (io / il)
    out: dict[str, Any] = {
        "duty": d,
        "inductance": ind,
        "ripple_current": di,
        "inductor_mean": il,
        "inductor_peak": il + di / 2,
        "inductor_rms": math.sqrt(il * il + di * di / 12),
        "discontinuous_below": edge,
        "input_current": vo * io / vi / share(p, "efficiency", 1.0),
    }
    charge = di / (8 * f) if kind == "buck" else io * d / f
    esr = _opt(p, "esr", "electrical_resistance", 0.0)
    step = esr * (di if kind == "buck" else il + di / 2)
    text = (
        f"Duty {fmt_sig(100 * d, 4)} %, inductor {fmt_sig(ind * 1e6)} uH with {fmt_sig(di)} A of ripple "
        f"and a peak of {fmt_sig(il + di / 2)} A"
    )
    if p.get("ripple_voltage") is not None:
        room = need(p, "ripple_voltage", "voltage") - step
        if room <= 0:
            raise _bad(
                "The ESR alone gives more ripple than allowed: a better capacitor is needed."
            )
        out["capacitance"] = charge / room
        text += f", output capacitor {fmt_sig(out['capacitance'] * 1e6)} uF"
    if p.get("C") is not None:
        out["ripple_voltage"] = charge / need(p, "C", "capacitance") + step
        text += f", output ripple {fmt_sig(out['ripple_voltage'] * 1e3)} mV"
    rms = (
        di / math.sqrt(12)
        if kind == "buck"
        else math.sqrt(max((1 - d) * (il * il + di * di / 12) - io * io, 0.0))
    )
    out["capacitor_rms"] = rms
    if io < edge:
        ctx.warn(
            "Below this limit the current of the inductor stops in every cycle: these formulas (continuous "
            "conduction) do not hold."
        )
    ctx.units = {"inductance": "H", "capacitance": "F", "ripple_voltage": "V"} | {
        k: "A"
        for k in (
            "ripple_current",
            "inductor_mean",
            "inductor_peak",
            "inductor_rms",
            "discontinuous_below",
            "input_current",
            "capacitor_rms",
        )
    }
    ctx.formula = (
        "buck D = Vo/Vi, boost D = 1 - Vi/Vo, buck-boost D = Vo/(Vi + Vo); dI = V_on D / (f L); buck dV "
        "= dI / (8 f C) + ESR dI, others dV = Io D / (f C) + ESR I_peak"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Ceramic capacitors lose much of their value under voltage; the inductor must not saturate at its peak current."
    )
    return out


@op(
    "mosfet_losses",
    (
        "V",
        "I",
        "R_ds_on",
        "duty",
        "f",
        "t_rise",
        "t_fall",
        "Q_g",
        "V_gate",
        "Q_rr",
        "C_oss",
        "R_th",
        "ambient",
    ),
)
def _mosfet(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    v, i, f = need(p, "V", "voltage"), need(p, "I", "current"), _opt(p, "f", "frequency", 0.0)
    out: dict[str, Any] = {
        "conduction": i * i * need(p, "R_ds_on", "electrical_resistance") * share(p, "duty", 1.0),
        "switching": 0.5
        * v
        * i
        * (_opt(p, "t_rise", "time", 0.0) + _opt(p, "t_fall", "time", 0.0))
        * f,
        "gate": _opt(p, "Q_g", "charge", 0.0) * _opt(p, "V_gate", "voltage", 0.0) * f,
        "recovery": _opt(p, "Q_rr", "charge", 0.0) * v * f,
        "output_capacitance": 0.5 * _opt(p, "C_oss", "capacitance", 0.0) * v * v * f,
    }
    heat = math.fsum(w for k, w in out.items() if k != "gate")
    out["total"] = heat + out["gate"]
    text = (
        f"Losses {fmt_sig(out['total'])} W: conduction {fmt_sig(out['conduction'])}, switching "
        f"{fmt_sig(out['switching'])}, gate {fmt_sig(out['gate'])} W"
    )
    if p.get("R_th") is not None:
        out["junction_temperature"] = celsius(p, "ambient", 25.0) + heat * need(
            p, "R_th", "thermal_resistance"
        )
        text += f"; junction at {fmt_sig(out['junction_temperature'], 4)} C"
        if out["junction_temperature"] > 125:
            ctx.warn("Junction above 125 C: a heat sink, or a better transistor.")
    ctx.units = {
        k: "W"
        for k in ("conduction", "switching", "gate", "recovery", "output_capacitance", "total")
    } | {"junction_temperature": "C"}
    ctx.formula = "P = I^2 R_on D + 0.5 V I (t_r + t_f) f + Q_g V_g f + Q_rr V f + 0.5 C_oss V^2 f; T_j = T_a + R_th P"
    ctx.formatted = text + "."
    ctx.warn(
        "I is the rms current while on. R_DS(on) grows with temperature, about 1.5 times at 100 C: use "
        "the value of the data sheet when hot."
    )
    return out


@op(
    "pcb_track",
    (
        "I",
        "dT",
        "layer",
        "thickness",
        "width",
        "length",
        "via_drill",
        "plating",
        "board_thickness",
        "ambient",
    ),
)
def _track(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    i, dt = need(p, "I", "current"), number(p, "dT", None, 10.0)
    k = {"outer": 0.048, "inner": 0.024}[choice(p, "layer", ("outer", "inner"), "outer")]
    th = number(p, "thickness", "length", 35e-6)
    mil = 25.4e-6
    area = (i / (k * dt**0.44)) ** (1 / 0.725) * mil * mil
    out: dict[str, Any] = {"width_needed": area / th, "area_needed": area}
    text = f"Track at least {fmt_sig(area / th * 1e3)} mm wide for {fmt_sig(i)} A with {fmt_sig(dt)} K of heating"
    w = number(p, "width", "length", area / th)
    if p.get("width") is not None:
        out["capacity"] = k * dt**0.44 * (w * th / mil**2) ** 0.725
        out["heating"] = (i / (k * (w * th / mil**2) ** 0.725)) ** (1 / 0.44)
        text += f"; {fmt_sig(w * 1e3)} mm carry {fmt_sig(out['capacity'])} A, and heat by {fmt_sig(out['heating'])} K"
    rho = 1.72e-8 * (1 + 0.00393 * (celsius(p, "ambient", 25.0) + out.get("heating", dt) - 20))
    if p.get("length") is not None:
        r = rho * need(p, "length", "length") / (w * th)
        out |= {"resistance": r, "voltage_drop": r * i, "power": r * i * i}
        text += f"; drop {fmt_sig(r * i * 1e3)} mV, {fmt_sig(r * i * i)} W"
    if p.get("via_drill") is not None:
        pl = number(p, "plating", "length", 20e-6)
        ring = math.pi * (need(p, "via_drill", "length") + pl) * pl
        one = 0.024 * dt**0.44 * (ring / mil**2) ** 0.725
        out |= {
            "via_capacity": one,
            "vias": math.ceil(i / one - 1e-9),
            "via_resistance": rho * number(p, "board_thickness", "length", 1.6e-3) / ring,
        }
        text += f"; {out['vias']} via(s), {fmt_sig(one)} A each"
    if i > 35 or dt > 100:
        ctx.warn("Outside the range of the curves of IPC-2221 (35 A, 100 K).")
    ctx.units = {
        "width_needed": "m",
        "area_needed": "m2",
        "capacity": "A",
        "heating": "K",
        "resistance": "ohm",
        "voltage_drop": "V",
        "power": "W",
        "via_capacity": "A",
        "via_resistance": "ohm",
    }
    ctx.formula = (
        "I = k dT^0.44 A^0.725, A in square mils, k = 0.048 outside and 0.024 inside (IPC-2221); R = "
        "rho L / (w t)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "An old, cautious fit: a copper plane nearby cools the track, a fast fuse is another matter."
    )
    return out


def _microstrip(u: float, er: float) -> tuple[float, float]:
    """Impedance and effective permittivity of a thin microstrip, u = width / height (Hammerstad and Jensen)."""
    a = (
        1
        + math.log((u**4 + (u / 52) ** 2) / (u**4 + 0.432)) / 49
        + math.log(1 + (u / 18.1) ** 3) / 18.7
    )
    b = 0.564 * ((er - 0.9) / (er + 3)) ** 0.053
    ee = (er + 1) / 2 + (er - 1) / 2 * (1 + 10 / u) ** (-a * b)
    f = 6 + (2 * math.pi - 6) * math.exp(-((30.666 / u) ** 0.7528))
    return 376.730313668 / (2 * math.pi) * math.log(
        f / u + math.sqrt(1 + (2 / u) ** 2)
    ) / math.sqrt(ee), ee


def _stripline(u: float, er: float) -> tuple[float, float]:
    from scipy.special import ellipk

    k = 1 / math.cosh(math.pi * u / 2)
    m = k * k
    return 376.730313668 / (4 * math.sqrt(er)) * float(ellipk(m)) / float(ellipk(1 - m)), er


@op(
    "track_impedance",
    (
        "type",
        "width",
        "height",
        "thickness",
        "eps_r",
        "Z0",
        "length",
        "rise_time",
        "spacing",
        "Z_diff",
    ),
)
def _impedance(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    from scipy.optimize import brentq

    strip = choice(p, "type", ("microstrip", "stripline"), "microstrip")
    fn = _microstrip if strip == "microstrip" else _stripline
    h, er, t = (
        need(p, "height", "length"),
        need(p, "eps_r", None),
        _opt(p, "thickness", "length", 0.0),
    )
    if er < 1:
        raise _bad("params.eps_r is at least 1.")

    def wide(w: float) -> float:
        """Width of a thin strip with the same field as one of thickness t (Hammerstad and Jensen, eq. 6 and 7)."""
        if not t or strip == "stripline":
            return w / h
        u, th = w / h, t / h
        du = th / math.pi * math.log(1 + 4 * math.e / (th / math.tanh(math.sqrt(6.517 * u)) ** 2))
        return u + du * (1 + 1 / math.cosh(math.sqrt(er - 1))) / 2

    out: dict[str, Any] = {}
    if p.get("width") is not None:
        w = need(p, "width", "length")
    else:
        z = need(p, "Z0", None)

        def miss(x: float) -> float:
            return fn(wide(math.exp(x) * h), er)[0] - z

        lo, hi = math.log(0.01), math.log(30)
        if miss(lo) * miss(hi) > 0:
            raise _bad(f"An impedance of {z:g} ohm is not possible with this board.")
        w = math.exp(float(brentq(miss, lo, hi, xtol=1e-12))) * h  # type: ignore[arg-type]
        out["width"] = w
    z0, ee = fn(wide(w), er)
    speed = 299792458 / math.sqrt(ee)
    out |= {
        "impedance": z0,
        "effective_permittivity": ee,
        "speed": speed,
        "delay": 1 / speed,
        "capacitance": 1 / (z0 * speed),
        "inductance": z0 / speed,
    }
    text = f"{strip.capitalize()} {fmt_sig(w * 1e3)} mm wide: {fmt_sig(z0, 4)} ohm, {fmt_sig(1e9 / speed, 4)} ns/m"
    if p.get("rise_time") is not None:
        out["critical_length"] = need(p, "rise_time", "time") * speed / 6
        text += f"; a line longer than {fmt_sig(out['critical_length'] * 1e3)} mm needs its impedance matched"
    if p.get("spacing") is not None or p.get("Z_diff") is not None:
        if strip == "stripline":
            raise _bad("A pair of tracks: only for microstrip, on the outside of the board.")
        if p.get("spacing") is not None:
            if p.get("Z_diff") is not None:
                raise _bad("Give spacing, to know Z_diff, or Z_diff, to know the spacing.")
            gap = need(p, "spacing", "length")
        else:
            share_left = (1 - need(p, "Z_diff", None) / (2 * z0)) / 0.48
            if not 0 < share_left < 1:
                raise _bad(
                    f"With this width a pair goes from {2 * z0 * 0.52:.4g} to {2 * z0:.4g} ohm: a wider track lowers "
                    ""
                    ""
                    "it, a narrower one raises it."
                )
            gap = -h * math.log(share_left) / 0.96
        out |= {"spacing": gap, "Z_diff": 2 * z0 * (1 - 0.48 * math.exp(-0.96 * gap / h))}
        text += f"; a pair {fmt_sig(gap * 1e3, 3)} mm apart: {fmt_sig(out['Z_diff'], 4)} ohm between the two"
        ctx.warn(
            "Pair: same length within a few mm, no gap in the plane below. USB 2.0 asks for 90 ohm, "
            "Ethernet and HDMI for 100. Solder mask lowers it a little."
        )
    if strip == "stripline" and t:
        ctx.warn(
            "Stripline with a thin conductor: its thickness is not used; height is the distance between the two planes."
        )
    ctx.units = {
        "width": "m",
        "impedance": "ohm",
        "speed": "m/s",
        "delay": "s/m",
        "capacitance": "F/m",
        "inductance": "H/m",
        "critical_length": "m",
        "spacing": "m",
        "Z_diff": "ohm",
    }
    ctx.formula = (
        "microstrip: Hammerstad and Jensen, Z = 377 / (2 pi sqrt(e_eff)) ln(F h/w + sqrt(1 + (2 "
        "h/w)^2)); stripline: Z = 377 / (4 sqrt(er)) K(k) / K(k'), k = sech(pi w / (2 b)); pair (IPC-2141): "
        "Z_diff = 2 Z (1 - 0.48 exp(-0.96 s/h))"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Ask the board maker for the real permittivity and thicknesses: they decide the last 10 %."
    )
    return out


@op(
    "preferred_value",
    (
        "value",
        "series",
        "ratio",
    ),
)
def _preferred(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    name = choice(p, "series", ("E6", "E12", "E24", "E48", "E96", "R5", "R10", "R20", "R40"), "E24")
    n = int(name[1:])
    if name[0] == "R":
        base = list(_R40[:: 40 // n])
    else:
        base = list(_E24[:: 24 // n]) if n <= 24 else [round(10 ** (k / n), 2) for k in range(n)]
    many = [b * 10.0**d for d in range(-1, 2) for b in base]

    def near(v: float) -> tuple[float, float, float]:
        s = 10.0 ** math.floor(math.log10(v))
        ups = [m * s for m in many]
        return (
            min(ups, key=lambda x: abs(math.log(x / v))),
            max(x for x in ups if x <= v * (1 + 1e-12)),
            min(x for x in ups if x >= v * (1 - 1e-12)),
        )

    ctx.formula = (
        "E6 to E24: the rounded lists of IEC 60063; E48 and E96: 10^(k/n) to three figures; "
        "R5 to R40: the rounded Renard numbers of ISO 3"
    )
    if p.get("ratio") is not None:
        r = need(p, "ratio", None)
        s = 10.0 ** math.floor(math.log10(r))
        pairs = [
            (abs(a * s * 10.0**d / b / r - 1), a * s * 10.0**d, b)
            for a in base
            for b in base
            for d in (-1, 0, 1)
        ]
        e, a, b = min(pairs)
        ctx.formatted = (
            f"R1/R2 = {fmt_sig(r)}: R1 = {fmt_sig(a, 6)}, R2 = {fmt_sig(b, 6)} (times any power of ten), "
            f"error {fmt_sig(100 * e, 3)} %."
        )
        return {"r1": a, "r2": b, "ratio": a / b, "error": e}
    v = need(p, "value", None)
    c, lo, hi = near(v)
    ctx.formatted = (
        f"{name}: nearest {fmt_sig(c, 6)} ({fmt_sig(100 * (c / v - 1), 3)} %), below {fmt_sig(lo, 6)}, "
        f"above {fmt_sig(hi, 6)}."
    )
    return {"nearest": c, "below": lo, "above": hi, "error": c / v - 1}


@op("circuit_solve", ("elements", "ground", "f", "outputs"))
def _nodal(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw = p.get("elements")
    example = (
        '{"elements": [{"type": "V", "name": "V1", "nodes": ["in", "0"], "value": 10}, {"type": "R", '
        '"nodes": ["in", "out"], "value": 1000}, {"type": "R", "nodes": ["out", "0"], "value": 2000}]}'
    )
    kinds = {
        "R": "electrical_resistance",
        "C": "capacitance",
        "L": "inductance",
        "V": "voltage",
        "I": "current",
        "opamp": None,
        "vcvs": None,
    }
    if (
        not isinstance(raw, list)
        or not 1 <= len(raw) <= 200
        or not all(isinstance(e, dict) and e.get("type") in kinds for e in raw)
    ):
        raise _bad(f"params.elements: type ({', '.join(kinds)}), nodes, value, name.", example)
    gnd = str(p.get("ground", "0"))
    f = _opt(p, "f", "frequency", 0.0)
    w = 2 * math.pi * f
    names: list[str] = []
    parsed = []
    for k, e in enumerate(raw, 1):
        nodes = e.get("nodes")
        size = 3 if e["type"] == "opamp" else 4 if e["type"] == "vcvs" else 2
        if not isinstance(nodes, list) or len(nodes) != size:
            raise _bad(
                f"Element {k}: {size} nodes"
                + (
                    " [plus, minus, output]"
                    if size == 3
                    else " [out+, out-, control+, control-]"
                    if size == 4
                    else ""
                )
                + ".",
                example,
            )
        nodes = [str(x) for x in nodes]
        for x in nodes:
            if x != gnd and x not in names:
                names.append(x)
        val = (
            0.0
            if e["type"] == "opamp"
            else need(e, "value", kinds[e["type"]], positive=e["type"] in "RCL")
        )
        phase = math.radians(_opt(e, "phase_deg", None, 0.0)) if e["type"] in ("V", "I") else 0.0
        parsed.append(
            (e["type"], nodes, val * cmath.exp(1j * phase), str(e.get("name", f"{e['type']}{k}")))
        )
    if gnd not in {x for _, ns, _, _ in parsed for x in ns}:
        raise _bad(f"No element touches the ground node '{gnd}'.", example)
    extra = [e for e in parsed if e[0] in ("V", "opamp", "vcvs") or (e[0] == "L" and w == 0)]
    n = len(names)
    m = n + len(extra)
    a, z = np.zeros((m, m), complex), np.zeros(m, complex)
    at = {x: i for i, x in enumerate(names)}

    def add(r: int | None, c: int | None, v: complex) -> None:
        if r is not None and c is not None:
            a[r, c] += v

    row = n
    where: dict[str, int] = {}
    for t, ns, v, nm in parsed:
        i = [at.get(x) for x in ns]
        if t == "I":  # from the first node, through the source, to the second
            for k, s in ((i[0], -1), (i[1], 1)):
                if k is not None:
                    z[k] += s * v
        elif t in "RCL" and not (t == "L" and w == 0):
            y = 1 / v if t == "R" else 1j * w * v if t == "C" else 1 / (1j * w * v)
            add(i[0], i[0], y)
            add(i[1], i[1], y)
            add(i[0], i[1], -y)
            add(i[1], i[0], -y)
        else:
            where[nm] = row
            if t == "opamp":  # ideal: v+ = v-, the output gives any current
                add(i[2], row, 1)
                add(row, i[0], 1)
                add(row, i[1], -1)
            else:
                add(i[0], row, 1)
                add(i[1], row, -1)
                add(row, i[0], 1)
                add(row, i[1], -1)
                if t == "vcvs":
                    add(row, i[2], -v)
                    add(row, i[3], v)
                elif t == "V":
                    z[row] = v
            row += 1
    if np.linalg.matrix_rank(a) < m:
        raise ToolError(
            "MATH_ERROR",
            "The circuit has no single solution: a node floats, or voltage sources are in a loop.",
        )
    x = np.linalg.solve(a, z)

    def volts(s: str) -> complex:
        return 0j if s == gnd else complex(x[at[s]])

    def show(c: complex) -> Any:
        return (
            c.real if w == 0 else [abs(c), math.degrees(cmath.phase(c)) if abs(c) > 1e-15 else 0.0]
        )

    current: dict[str, complex] = {}
    for t, ns, v, nm in parsed:
        if nm in where:
            current[nm] = complex(x[where[nm]])
        elif t == "I":
            current[nm] = v
        else:
            y = 1 / v if t == "R" else 1j * w * v if t == "C" else 1 / (1j * w * v)
            current[nm] = (volts(ns[0]) - volts(ns[1])) * y
    pick = p.get("outputs") or names
    if not isinstance(pick, list) or any(str(s) not in at for s in pick):
        raise _bad(f"params.outputs: some of the nodes {', '.join(names)}.")
    ctx.formula = (
        "nodal analysis (modified): Y v = i, with a row for every voltage source, inductor in dc and "
        "ideal amplifier"
    )
    ctx.formatted = (
        "Voltages: "
        + "; ".join(
            f"{s} = {fmt_sig(abs(volts(str(s))) if w else volts(str(s)).real)} V"
            + (f" at {fmt_sig(math.degrees(cmath.phase(volts(str(s)))), 4)} deg" if w else "")
            for s in pick
        )
        + "."
    )
    if w:
        ctx.warn("Each value is [amplitude, phase in degrees], at one frequency.")
    if any(t == "opamp" for t, *_ in parsed):
        ctx.warn(
            "Ideal amplifiers: no limit of voltage, current, speed; with positive feedback the answer has "
            "no physical meaning."
        )
    return {
        "voltages": {s: show(volts(s)) for s in names},
        "currents": {k: show(c) for k, c in current.items()},
        "nodes": n,
    }


@op(
    "amplifier_noise",
    ("R_source", "R_feedback", "R_ground", "e_n", "i_n", "bandwidth", "temperature", "signal"),
)
def _noise(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rs, b = _opt(p, "R_source", "electrical_resistance", 0.0), need(p, "bandwidth", "frequency")
    t = celsius(p, "temperature", 25.0) + 273.15
    rf, rg = (
        _opt(p, "R_feedback", "electrical_resistance", 0.0),
        qty(p, "R_ground", "electrical_resistance", need=False),
    )
    gain = 1 + rf / rg if rg else 1.0
    par = rf * rg / (rf + rg) if rg and rf else 0.0
    en, i_n = _opt(p, "e_n", None, 0.0) * 1e-9, _opt(p, "i_n", None, 0.0) * 1e-12
    parts = {
        "source_resistor": 4 * _K * t * rs,
        "feedback_resistors": 4 * _K * t * par,
        "amplifier_voltage": en * en,
        "amplifier_current": i_n * i_n * (rs * rs + par * par),
    }
    dens = math.sqrt(math.fsum(parts.values()))
    out: dict[str, Any] = {
        "input_density": dens,
        "input_noise": dens * math.sqrt(b),
        "output_noise": dens * math.sqrt(b) * gain,
        "gain": gain,
        "shares": {k: v / dens**2 if dens else 0.0 for k, v in parts.items()},
    }
    text = (
        f"Input noise {fmt_sig(dens * 1e9)} nV/sqrt(Hz), {fmt_sig(out['input_noise'] * 1e6)} uV rms over "
        f"{fmt_sig(b)} Hz; output {fmt_sig(out['output_noise'] * 1e6)} uV rms"
    )
    if p.get("signal") is not None and dens:
        out["snr_db"] = 20 * math.log10(need(p, "signal", "voltage") / out["input_noise"])
        text += f"; signal to noise {fmt_sig(out['snr_db'], 4)} dB"
    ctx.units = {"input_noise": "V", "output_noise": "V"}
    ctx.formula = (
        "e^2 = 4 k T Rs + 4 k T (Rf || Rg) + e_n^2 + i_n^2 (Rs^2 + (Rf || Rg)^2); V = e sqrt(B); e_n in "
        "nV/sqrt(Hz), i_n in pA/sqrt(Hz)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "White noise only: 1/f noise at low frequency is not included; for a first-order filter B is "
        "1.57 times its cutoff."
    )
    return out


@op("active_filter", ("f_cut", "Q", "C", "C_1", "C_2"))
def _sallen(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f, q = need(p, "f_cut", "frequency"), number(p, "Q", None, 1 / math.sqrt(2))
    w = 2 * math.pi * f
    c2 = need(p, "C_2" if p.get("C_2") is not None else "C", "capacitance")
    c1 = number(p, "C_1", "capacitance", 4 * q * q * c2)
    root = 1 - 4 * q * q * c2 / c1
    if root < -1e-12:
        raise _bad(f"C_1 must be at least 4 Q^2 C_2 = {4 * q * q * c2:.4g} F.")
    s = math.sqrt(max(root, 0.0))
    k = 1 / (2 * q * w * c2)
    r1, r2 = k * (1 + s), k * (1 - s)
    ctx.units = {"R1": "ohm", "R2": "ohm", "C_1": "F", "C_2": "F", "f_cut": "Hz"}
    ctx.formula = (
        "Sallen-Key low-pass of gain 1: w0 = 1 / sqrt(R1 R2 C1 C2), Q = sqrt(R1 R2 C1 C2) / (C2 (R1 + "
        "R2)); C1 from the output to the middle node, C2 to ground"
    )
    ctx.formatted = (
        f"R1 = {fmt_sig(r1)} ohm, R2 = {fmt_sig(r2)} ohm, C1 = {fmt_sig(c1 * 1e9)} nF, C2 = "
        f"{fmt_sig(c2 * 1e9)} nF: cutoff {fmt_sig(f)} Hz, Q = {fmt_sig(q, 4)}."
    )
    ctx.warn(
        "Second order. Higher orders: more stages in a row, each with its own Q (order 4 Butterworth: "
        "0.5412 and 1.3066)."
    )
    return {
        "R1": r1,
        "R2": r2,
        "C_1": c1,
        "C_2": c2,
        "f_cut": 1 / (2 * math.pi * math.sqrt(r1 * r2 * c1 * c2)),
        "Q": math.sqrt(r1 * r2 * c1 * c2) / (c2 * (r1 + r2)),
    }


@op(
    "digital_line",
    (
        "mode",
        "V",
        "bus_capacitance",
        "rise_time",
        "sink_current",
        "V_low",
        "load_capacitance",
        "stray_capacitance",
        "baud",
        "clock",
        "divider",
    ),
)
def _digital(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mode = choice(p, "mode", ("i2c_pullup", "crystal", "uart"))
    if mode == "i2c_pullup":
        hi = need(p, "rise_time", "time") / (
            math.log(0.7 / 0.3) * need(p, "bus_capacitance", "capacitance")
        )
        lo = (need(p, "V", "voltage") - number(p, "V_low", "voltage", 0.4)) / number(
            p, "sink_current", "current", 0.003
        )
        out: dict[str, Any] = {"r_min": lo, "r_max": hi, "possible": lo <= hi}
        ctx.units = {"r_min": "ohm", "r_max": "ohm"}
        ctx.formula = "R_max = t_rise / (ln(0.7/0.3) C_bus); R_min = (V - V_OL) / I_OL"
        ctx.formatted = (
            f"Pull-up between {fmt_sig(lo)} and {fmt_sig(hi)} ohm."
            if lo <= hi
            else (
                f"Not possible: at least {fmt_sig(lo)} ohm for the current, at most {fmt_sig(hi)} ohm for the "
                "rise time. Less capacitance or a slower bus."
            )
        )
    elif mode == "crystal":
        c = 2 * (
            need(p, "load_capacitance", "capacitance")
            - _opt(p, "stray_capacitance", "capacitance", 0.0)
        )
        if c <= 0:
            raise _bad(
                "The stray capacitance is already above the load capacitance of the crystal."
            )
        out = {"capacitor": c}
        ctx.units = {"capacitor": "F"}
        ctx.formula = "two equal capacitors C = 2 (C_L - C_stray)"
        ctx.formatted = f"Two capacitors of {fmt_sig(c * 1e12, 4)} pF."
    else:
        clock, baud, over = (
            need(p, "clock", "frequency"),
            need(p, "baud", None),
            number(p, "divider", None, 16.0),
        )
        n = max(1, round(clock / (over * baud)))
        real = clock / (over * n)
        out = {"register_divider": n, "real_baud": real, "error": real / baud - 1}
        ctx.formula = "divider = clock / (oversampling x baud), rounded; error = real / wanted - 1"
        ctx.formatted = (
            f"Divider {n}: {fmt_sig(real, 6)} baud, error {fmt_sig(100 * out['error'], 3)} %."
        )
        if abs(out["error"]) > 0.02:
            ctx.warn("Error above 2 %: characters can be read wrong.")
    return out


@op("antenna", ("f", "velocity_factor", "R", "X", "Z0", "gain_dbi", "distance", "power"))
def _antenna(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f = need(p, "f", "frequency")
    lam = 299792458 / f
    vf = share(p, "velocity_factor", 0.95)
    out: dict[str, Any] = {
        "wavelength": lam,
        "quarter_wave": lam / 4 * vf,
        "half_wave_dipole": lam / 2 * vf,
    }
    text = (
        f"Wavelength {fmt_sig(lam * 1e3)} mm; quarter-wave whip {fmt_sig(out['quarter_wave'] * 1e3)} mm, "
        f"half-wave dipole {fmt_sig(out['half_wave_dipole'] * 1e3)} mm"
    )
    if p.get("R") is not None:
        z, z0 = (
            complex(
                need(p, "R", "electrical_resistance"),
                qty(p, "X", None, positive=False, default=0.0) or 0.0,
            ),
            number(p, "Z0", None, 50.0),
        )
        g = abs((z - z0) / (z + z0))
        out |= {
            "reflection": g,
            "swr": (1 + g) / (1 - g),
            "return_loss_db": -20 * math.log10(g) if g else None,
            "mismatch_loss_db": -10 * math.log10(1 - g * g) if g < 1 else None,
        }
        text += (
            f"; SWR {fmt_sig(out['swr'], 4)}, {fmt_sig(100 * g * g, 3)} % of the power reflected"
        )
        r, x = z.real, z.imag
        if r < z0:  # L network: series element at the antenna, shunt at the line
            q = math.sqrt(z0 / r - 1)
            out["match"] = (
                {
                    "series_L": max(q * r - x, 0.0) / (2 * math.pi * f),
                    "shunt_C": q / z0 / (2 * math.pi * f),
                }
                if q * r >= x
                else None
            )
    if p.get("power") is not None:
        gain = 10 ** ((qty(p, "gain_dbi", None, positive=False, default=2.15) or 0.0) / 10)
        d = need(p, "distance", "length")
        s = need(p, "power", "power") * gain / (4 * math.pi * d * d)
        out |= {"power_density": s, "field": math.sqrt(s * 376.730313668)}
        text += f"; field {fmt_sig(out['field'])} V/m at {fmt_sig(d)} m"
    ctx.units = {
        "wavelength": "m",
        "quarter_wave": "m",
        "half_wave_dipole": "m",
        "power_density": "W/m2",
        "field": "V/m",
    }
    ctx.formula = (
        "lambda = c / f; |G| = |Z - Z0| / |Z + Z0|, SWR = (1 + G) / (1 - G); S = P g / (4 pi d^2), E = "
        "sqrt(377 S)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Start length: the case, the board and the ground plane shift the resonance; trim with a network analyser."
    )
    return out


@op(
    "strain_bridge",
    (
        "gauge_factor",
        "strain",
        "bridge",
        "V_ex",
        "poisson",
        "gain",
        "bits",
        "V_ref",
        "rated_output",
        "capacity",
    ),
)
def _bridge(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    vx = need(p, "V_ex", "voltage")
    out: dict[str, Any] = {}
    if p.get("rated_output") is not None:
        v = need(p, "rated_output", None) * 1e-3 * vx  # mV/V
        text = f"Full scale {fmt_sig(v * 1e3)} mV"
    else:
        k, e, nu = (
            need(p, "gauge_factor", None),
            need(p, "strain", None, positive=False),
            number(p, "poisson", None, 0.3),
        )
        kind = choice(
            p,
            "bridge",
            ("quarter", "half_bending", "half_poisson", "full_bending", "full_poisson"),
            "quarter",
        )
        d = k * e
        arms = {
            "quarter": (d, 0, 0, 0),
            "half_bending": (d, -d, 0, 0),
            "half_poisson": (d, -nu * d, 0, 0),
            "full_bending": (d, -d, d, -d),
            "full_poisson": (d, -nu * d, d, -nu * d),
        }[kind]
        r1, r2, r3, r4 = (1 + a for a in arms)
        v = vx * (r1 / (r1 + r2) - r4 / (r3 + r4))
        out["linear_output"] = vx * (arms[0] - arms[1] + arms[2] - arms[3]) / 4
        text = f"Bridge output {fmt_sig(v * 1e3)} mV"
    out |= {"output": v, "output_per_volt": v / vx}
    if p.get("bits") is not None:
        step = (
            need(p, "V_ref", "voltage") / number(p, "gain", None, 1.0) / 2 ** need(p, "bits", None)
        )
        out |= {"step": step, "counts": abs(v) / step}
        text += f"; {fmt_sig(out['counts'], 6)} counts of the converter"
        if p.get("capacity") is not None:
            one = need(p, "capacity", None) / out["counts"] if v else 0.0
            out["resolution"] = one if v else None
            text += f", one count = {fmt_sig(one, 4)} of the capacity unit" if v else ""
    ctx.units = {"output": "V", "linear_output": "V", "step": "V"}
    ctx.formula = "V = V_ex (R1/(R1 + R2) - R4/(R3 + R4)), R = R0 (1 + k strain); load cell: rated output (mV/V) x V_ex"
    ctx.formatted = text + "."
    ctx.warn("The noise of the amplifier decides the counts that can be used, not the bits.")
    return out
