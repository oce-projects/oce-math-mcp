"""eng_calc: electromagnet, mains filter, insulation distances, loudspeaker box, carburettor, two reducers (D193).

Formulas: pull B^2 A/(2 mu0) with the ampere-turns of gap and core; corner of an LC filter at 40 dB a decade and leakage
current (Schaffner note on chokes); tables of IEC 60664-1 and IPC-2221B; vented box as a fourth-order filter with the Butterworth
and quasi-Butterworth conditions; flow through venturi and jet; disc profile and pin forces of a cycloidal drive through the pitch
point; cubic mean torque and life of the wave generator bearing (Harmonic Drive engineering data).
"""

from __future__ import annotations

import bisect
import itertools
import json
import math
from importlib.resources import files
from typing import Any

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, integer, need
from .eng_design import number, op, sentence, share, table
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt

_MU0 = 4e-7 * math.pi


def _goes_with(p: dict[str, Any], owner: str, keys: tuple[str, ...]) -> None:
    """Refuse keys that only have a meaning next to another one: nothing is ignored in silence."""
    if p.get(owner) is None:
        lost = [k for k in keys if p.get(k) is not None]
        if lost:
            raise _bad(f"params.{', '.join(lost)}: only with params.{owner}.")


# ------------------------------------------------------------------ electromagnet


@op(
    "electromagnet",
    (
        "force",
        "turns",
        "current",
        "pole_area",
        "gap",
        "core_length",
        "core_area",
        "mu_r",
        "B_max",
        "leakage",
        "voltage",
        "turn_length",
        "window_area",
        "fill",
        "coil_temperature",
        "cooling_area",
        "film_coefficient",
        "duty",
        "ambient",
    ),
)
def _magnet(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    area = need(p, "pole_area", "area")  # one pole
    gap = _opt(p, "gap", "length", 0.0)
    core, mu_r = need(p, "core_length", "length"), number(p, "mu_r", None, 1500.0)
    a_core = number(p, "core_area", "area", area)
    top = number(p, "B_max", "magnetic_flux_density", 1.5)
    leak = number(p, "leakage", None, 1.2)
    if leak < 1:
        raise _bad(
            "params.leakage is the flux of the core over that of the poles: 1 or more, 1.2 as a rule."
        )
    if area > 1 or a_core > 1:
        raise _bad("params.pole_area in m2, one pole: 0.0004 for 4 cm2.")
    # B at the poles; the flux crosses two gaps and two faces
    per_tesla = (2 * gap + core * leak * area / a_core / mu_r) / _MU0
    if (p.get("force") is None) == (p.get("turns") is None):
        raise _bad(
            "Give force, to design the coil, or turns with current, to know the force.",
            (
                '{"force": 500, "pole_area": 0.0004, "gap": [0.1, "mm"], "core_length": 0.15, "voltage": 24, '
                '"turn_length": 0.1, "window_area": 0.0004}'
            ),
        )
    if p.get("force") is not None:
        b = math.sqrt(_MU0 * need(p, "force", "force") / area)
        ni = b * per_tesla
    else:
        ni = _count(p, "turns") * need(p, "current", "current")
        b = ni / per_tesla
    inside = b * leak * area / a_core
    force = b * b * area / _MU0
    out: dict[str, Any] = {
        "force": force,
        "B_poles": b,
        "B_core": inside,
        "ampere_turns": ni,
        "ampere_turns_gap": b * 2 * gap / _MU0,
        "ok": inside <= top,
        "force_at_B_max": (top * a_core / (leak * area)) ** 2 * area / _MU0,
        "force_closed": min(
            (ni * _MU0 / (core * leak * area / a_core / mu_r)) ** 2,
            (top * a_core / (leak * area)) ** 2,
        )
        * area
        / _MU0,
    }
    text = [
        (
            ("" if inside <= top else "NOT possible with this core: ")
            + f"{fmt_sig(force, 4)} N with {fmt_sig(ni, 4)} ampere-turns, {fmt_sig(b, 3)} T at the poles, "
            f"{fmt_sig(inside, 3)} T in the core"
        )
    ]
    if inside > top:
        ctx.warn(
            f"The core saturates above {fmt_sig(top, 3)} T: this force is not reached. These poles give at most "
            f"{fmt_sig(out['force_at_B_max'], 4)} N. Larger poles and core."
        )
    if gap == 0:
        ctx.warn(
            "No gap: paint, rust and roughness always leave 0.05 to 0.1 mm, which cuts the force. Give gap."
        )
    _goes_with(
        p,
        "voltage",
        ("turn_length", "window_area", "fill", "coil_temperature", "cooling_area", "duty"),
    )
    _goes_with(p, "cooling_area", ("film_coefficient", "ambient"))
    _goes_with(p, "turns", ("current",))
    if p.get("voltage") is not None:
        if p.get("force") is None:
            raise _bad("params.voltage designs the coil from force: leave out turns and current.")
        volts, hot = need(p, "voltage", "voltage"), celsius(p, "coil_temperature", 80.0)
        rho = 1.724e-8 * (1 + 0.00393 * (hot - 20))
        mean, window = need(p, "turn_length", "length"), need(p, "window_area", "area")
        fill = share(p, "fill", 0.5)
        wire = rho * mean * ni / volts
        turns = math.floor(fill * window / wire)
        if turns < 1:
            raise _bad("The wire does not fit: a larger window_area or a higher voltage.")
        ohm = rho * mean * turns / wire
        amps = volts / ohm
        duty = share(p, "duty", 1.0)
        power = volts * amps
        out |= {
            "wire_diameter": math.sqrt(4 * wire / math.pi),
            "turns": turns,
            "resistance": ohm,
            "current": amps,
            "power": power,
            "current_density": amps / wire / 1e6,
        }
        text.append(
            f"{turns} turns of {fmt_sig(out['wire_diameter'] * 1e3, 3)} mm copper wire, {fmt_sig(amps, 3)} "
            f"A, {fmt_sig(power, 3)} W"
        )
        if p.get("cooling_area") is not None:
            rise = (
                power
                * duty
                / (
                    number(p, "film_coefficient", "heat_transfer_coefficient", 12.0)
                    * need(p, "cooling_area", "area")
                )
            )
            out["T_coil"] = celsius(p, "ambient", 25.0) + rise
            text.append(f"coil near {fmt_sig(out['T_coil'], 3)} C")
            if out["T_coil"] > 120:
                ctx.warn(
                    "Above 120 C common enamel ages fast: more window_area, shorter duty or more cooling."
                )
            if out["T_coil"] > hot + 15:
                ctx.warn(
                    "The coil gets hotter than coil_temperature: the current and the force drop. Run it again with "
                    "that temperature."
                )
    _set(
        ctx,
        out,
        {
            "force force_closed force_at_B_max": "N",
            "B_poles B_core": "T",
            "ampere_turns ampere_turns_gap current": "A",
            "wire_diameter": "m",
            "resistance": "ohm",
            "power": "W",
            "current_density": "A/mm2",
            "T_coil": "C",
        },
    )
    ctx.formula = (
        "two poles: F = B^2 A/mu0; N I = B (2 g + L k A/(Ac mu_r))/mu0; wire area = rho l N I/V; turns "
        "= fill x window/wire area"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Two equal poles on a thick steel plate, pole_area of one. Design with twice the force or more; a "
        "lifting magnet drops its load without "
        "current: nobody below. The coil needs a diode when it switches off."
    )
    return out


# ------------------------------------------------------------------ mains filter


@op(
    "mains_filter",
    (
        "frequency",
        "noise_cm",
        "noise_dm",
        "limit",
        "margin",
        "attenuation_cm",
        "attenuation_dm",
        "L_cm",
        "L_dm",
        "C_x",
        "C_y",
        "voltage",
        "mains_frequency",
        "leakage_max",
        "discharge_time",
    ),
)
def _filter(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f = need(p, "frequency", "frequency")
    volts, mains = (
        number(p, "voltage", "voltage", 250.0),
        number(p, "mains_frequency", "frequency", 50.0),
    )
    out: dict[str, Any] = {}
    text = []

    def branch(kind: str) -> tuple[float, float] | None:
        noise, want, coil = f"noise_{kind}", f"attenuation_{kind}", f"L_{kind}"
        if p.get(coil) is None:
            if p.get(noise) is not None or p.get(want) is not None:
                raise _bad(f"params.{coil} is missing, the inductance that works on this noise.")
            return None
        if p.get(want) is not None:
            att = need(p, want, None)
        else:
            att = need(p, noise, None) - need(p, "limit", None) + _opt(p, "margin", None, 6.0)
        if att <= 0:
            raise _bad(f"The {kind} noise is already below the limit: no filter needed there.")
        corner = f / 10 ** (att / 40)
        ind = need(p, coil, "inductance")
        out[f"attenuation_{kind}"], out[f"corner_{kind}"] = att, corner
        return corner, 1 / (8 * math.pi**2 * ind * corner**2)

    dm, cm = branch("dm"), branch("cm")
    if dm is None and cm is None:
        raise _bad(
            "Give L_cm, L_dm or both, with attenuation or noise and limit.",
            (
                '{"frequency": 180000, "noise_cm": 108, "noise_dm": 101, "limit": 65, "margin": 3, "L_cm": '
                '0.001, "L_dm": 6.3e-6}'
            ),
        )
    if dm is not None:
        out["C_x"] = dm[1]
        text.append(
            f"differential: corner {fmt_sig(dm[0] / 1e3, 3)} kHz, Cx {fmt_sig(dm[1] * 1e6, 3)} uF"
        )
    if cm is not None:
        out["C_y"] = cm[1]
        text.append(
            f"common: corner {fmt_sig(cm[0] / 1e3, 3)} kHz, each Cy {fmt_sig(cm[1] * 1e9, 3)} nF"
        )
    top = number(p, "leakage_max", "current", 3.5e-3)
    used_y = number(p, "C_y", "capacitance", out.get("C_y", 0.0) or 1e-30)
    used_x = number(p, "C_x", "capacitance", out.get("C_x", 0.0) or 1e-30)
    if cm is not None or p.get("C_y") is not None:
        leak = 2 * math.pi * mains * volts * used_y
        out |= {
            "leakage_current": leak,
            "C_y_max": top / (2 * math.pi * mains * volts),
            "leakage_ok": leak <= top,
        }
        text.append(f"leakage {fmt_sig(leak * 1e3, 3)} mA")
        if leak > top:
            out["L_cm_needed"] = (
                need(p, "L_cm", "inductance") * out["C_y"] / out["C_y_max"]
                if cm is not None
                else None
            )
            ctx.warn(
                f"More leakage than {fmt_sig(top * 1e3, 3)} mA: Cy at most {fmt_sig(out['C_y_max'] * 1e9, 3)} nF"
                + (
                    f" and a choke of {fmt_sig(out['L_cm_needed'] * 1e3, 3)} mH."
                    if out["L_cm_needed"]
                    else "."
                )
            )
    if cm is not None and p.get("C_y") is not None:
        real = 1 / (2 * math.pi * math.sqrt(2 * need(p, "L_cm", "inductance") * used_y))
        out["attenuation_cm_real"] = 40 * math.log10(f / real) if f > real else 0.0
    if dm is not None and p.get("C_x") is not None:
        real = 1 / (2 * math.pi * math.sqrt(2 * need(p, "L_dm", "inductance") * used_x))
        out["attenuation_dm_real"] = 40 * math.log10(f / real) if f > real else 0.0
    if dm is not None or p.get("C_x") is not None:
        ohm = number(p, "discharge_time", "time", 1.0) / used_x
        out |= {"discharge_resistor": ohm, "discharge_power": volts**2 / ohm}
        text.append(
            f"discharge resistor at most {fmt_sig(ohm / 1e3, 3)} kohm, {fmt_sig(volts**2 / ohm * 1e3, 3)} mW"
        )
    _set(
        ctx,
        out,
        {
            "attenuation_cm attenuation_dm attenuation_cm_real attenuation_dm_real": "dB",
            "corner_cm corner_dm": "Hz",
            "C_x C_y C_y_max": "F",
            "leakage_current": "A",
            "L_cm_needed": "H",
            "discharge_resistor": "ohm",
            "discharge_power": "W",
        },
    )
    ctx.formula = (
        "A = noise - limit + margin; fc = f/10^(A/40); C = 1/(8 pi^2 L fc^2); leakage = 2 pi f_mains V "
        "Cy; R = t/Cx (down to 37 %)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Cx of class X and Cy of class Y only, never common capacitors: a Cy that fails puts the mains on "
        "the case. L_dm is the stray inductance "
        "of the choke. The leakage is for one Cy. Real filters lose above 1 MHz: measure the emissions."
    )
    return out


# ------------------------------------------------------------------ insulation distances


def _line(xs: list[float], ys: list[float], x: float) -> float:
    """Straight line between rows; the first row holds below."""
    if x <= xs[0]:
        return ys[0]
    i = bisect.bisect_left(xs, x)
    return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1])


@op(
    "insulation_distance",
    (
        "voltage",
        "peak_voltage",
        "pollution",
        "material_group",
        "insulation",
        "mains_voltage",
        "overvoltage_category",
        "impulse",
        "altitude",
        "available_creepage",
        "available_clearance",
    ),
)
def _distance(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    data = json.loads(files("oce_math_mcp").joinpath("data/insulation.json").read_text("utf-8"))
    v = need(p, "voltage", "voltage")
    dirt = _count(p, "pollution", 2)
    if dirt not in (1, 2):
        raise _bad(
            "params.pollution: 1 for a sealed or coated part, 2 for a home or office. Degree 3, a dirty or "
            "damp workshop, needs the table of the standard."
        )
    group = choice(p, "material_group", ("I", "II", "III"), "III")
    double = choice(p, "insulation", ("basic", "reinforced"), "reinforced") == "reinforced"
    rows = data["creepage"]
    if v > rows["volts"][-1]:
        raise _bad("Above 1000 V the table of the standard is needed.")
    creep = _line(rows["volts"], rows["1" if dirt == 1 else f"2_{group}"], v) * (2 if double else 1)
    air = data["clearance"]
    steps = data["impulse"]
    if p.get("impulse") is not None:
        kv = need(p, "impulse", "voltage") / 1e3
        if double:
            kv *= 1.6
    elif p.get("mains_voltage") is not None:
        line = need(p, "mains_voltage", "voltage")
        col = steps[choice(p, "overvoltage_category", ("I", "II", "III", "IV"), "II")]
        i = next((j for j, x in enumerate(steps["line_to_neutral"]) if line <= x), None)
        if i is None:
            raise _bad("params.mains_voltage, from line to neutral: at most 600 V.")
        kv = col[i]
        if double:  # one step up in the series of impulse voltages
            series = [0.33, 0.5, 0.8, 1.5, 2.5, 4.0, 6.0, 8.0]
            at = series.index(kv)
            if at + 1 == len(series):
                raise _bad(
                    "Reinforced insulation at this voltage and category needs the table of the standard."
                )
            kv = series[at + 1]
    else:
        raise _bad(
            "Give mains_voltage (230, line to neutral) with overvoltage_category, or impulse in volts."
        )
    j = next((i for i, x in enumerate(air["kilovolts"]) if kv <= x + 1e-9), None)
    if j is None:
        raise _bad("An impulse above 6 kV needs the table of the standard.")
    clear = air[str(dirt)][j]
    high = _opt(p, "altitude", "length", 0.0)
    if high > 2000:
        raise _bad("Above 2000 m the clearance grows: the factor is in the standard.")
    creep = max(creep, clear)
    peak = number(p, "peak_voltage", "voltage", v * math.sqrt(2))
    board = data["board"]
    if peak > board["volts_peak"][-1]:
        raise _bad("params.peak_voltage: at most 5000 V.")
    k = next(i for i, x in enumerate(board["volts_peak"]) if peak <= x + 1e-9)
    out: dict[str, Any] = {
        "creepage": creep / 1e3,
        "clearance": clear / 1e3,
        "impulse_used": kv * 1e3,
        "board_internal": board["internal"][k] / 1e3,
        "board_external": board["external"][k] / 1e3,
        "board_coated": board["coated"][k] / 1e3,
    }
    text = [
        (
            f"{'reinforced' if double else 'basic'} insulation: {fmt_sig(creep, 3)} mm along the surface, "
            f"{fmt_sig(clear, 3)} mm through the air"
        ),
        (
            f"tracks of the same circuit: {board['external'][k]:g} mm outside, {board['coated'][k]:g} mm "
            f"coated, {board['internal'][k]:g} mm inside the board"
        ),
    ]
    for name, least in (("creepage", creep), ("clearance", clear)):
        if p.get(f"available_{name}") is not None:
            good = need(p, f"available_{name}", "length") * 1e3 >= least - 1e-9
            out[f"{name}_ok"] = good
            if not good:
                ctx.warn(
                    f"Not enough {name}: a slot in the board, a wider part or an insulating wall."
                )
    _set(
        ctx,
        out,
        {
            "creepage clearance board_internal board_external board_coated": "m",
            "impulse_used": "V",
        },
    )
    ctx.formula = (
        "creepage: IEC 60664-1 by working voltage, pollution and material, twice for reinforced; clearance: "
        "by impulse voltage, one step up for "
        "reinforced; tracks: IPC-2221B by peak voltage"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Common FR4 is group III. Between the printed rows the creepage is on a straight line, slightly more "
        "than the standard asks. The standard of "
        "the product (62368-1, 60335, 61010) may ask more, as for a toy or a medical device: it rules."
    )
    return out


# ------------------------------------------------------------------ loudspeaker box


def _coefficients(alpha: float, h: float, qts: float, ql: float) -> tuple[float, float, float]:
    r = math.sqrt(h)
    return (
        1 / (ql * r) + r / qts,
        (alpha + 1) / h + h + 1 / (ql * qts),
        1 / (qts * r) + r / ql,
    )


def _level(x: float, a: tuple[float, float, float]) -> float:
    """Response in dB at x = f/f0 for a fourth-order high-pass."""
    a1, a2, a3 = a
    s = complex(0, x)
    return 20 * math.log10(abs(s**4 / (s**4 + a3 * s**3 + a2 * s**2 + a1 * s + 1)))


def _flat_box(qts: float, ql: float) -> tuple[float, float] | None:
    """Compliance ratio and tuning with the flattest response (Butterworth or quasi-Butterworth)."""
    from scipy.optimize import brentq

    def alpha(h: float) -> float:  # from a3^2 = 2 a2
        a3 = 1 / (qts * math.sqrt(h)) + math.sqrt(h) / ql
        return (a3 * a3 / 2 - h - 1 / (ql * qts)) * h - 1

    def miss(h: float) -> float:  # a2^2 + 2 = 2 a1 a3
        a1, a2, a3 = _coefficients(alpha(h), h, qts, ql)
        return a2 * a2 + 2 - 2 * a1 * a3

    grid = [0.5 * 1.02**k for k in range(130)]
    for lo, hi in itertools.pairwise(grid):
        if miss(lo) * miss(hi) <= 0:
            h = float(brentq(miss, lo, hi, xtol=1e-13))  # type: ignore[arg-type]
            a1, a2, _ = _coefficients(alpha(h), h, qts, ql)
            if alpha(h) > 0 and a1 * a1 - 2 * a2 >= -1e-9:
                return alpha(h), h
    return None


@op(
    "speaker_box",
    (
        "type",
        "f_s",
        "Q_ts",
        "V_as",
        "volume",
        "Q_tc",
        "tuning",
        "Q_l",
        "port_diameter",
        "ports",
        "S_d",
        "x_max",
    ),
)
def _box(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "type", ("sealed", "vented"), "sealed")
    fs, qts = need(p, "f_s", "frequency"), need(p, "Q_ts", None)
    vas = need(p, "V_as", "volume")
    _goes_with(p, "port_diameter", ("ports", "S_d", "x_max"))
    sound = 343.2
    out: dict[str, Any] = {}
    if kind == "sealed":
        for k in ("tuning", "Q_l", "port_diameter", "ports"):
            if p.get(k) is not None:
                raise _bad(f"params.{k} is for a vented box.")
        if p.get("volume") is not None:
            vb = need(p, "volume", "volume")
            qtc = qts * math.sqrt(1 + vas / vb)
        else:
            qtc = number(p, "Q_tc", None, math.sqrt(0.5))
            if qtc <= qts:
                raise _bad(
                    f"A box only raises the Q of the speaker: Q_tc must be above {qts:g}. This speaker wants an open "
                    ""
                    ""
                    "baffle or a very large box."
                )
            vb = vas / ((qtc / qts) ** 2 - 1)
        fc = fs * qtc / qts
        y = 1 / qtc**2 - 2
        f3 = fc * math.sqrt((y + math.sqrt(y * y + 4)) / 2)
        peak = (
            20 * math.log10(qtc**2 / math.sqrt(qtc**2 - 0.25))
            if qtc > math.sqrt(0.5) * (1 + 1e-9)
            else 0.0
        )
        out |= {"volume": vb, "Q_tc": qtc, "resonance": fc, "f3": f3, "peak": peak}
        text = [
            (
                f"sealed box of {fmt_sig(vb * 1e3, 4)} L: Q {fmt_sig(qtc, 3)}, -3 dB at {fmt_sig(f3, 3)} Hz, 12 "
                "dB an octave below"
            )
        ]
        if qtc > 1.1:
            ctx.warn("Q above 1.1: booming bass. A larger box.")
    else:
        if p.get("Q_tc") is not None:
            raise _bad("params.Q_tc is for a sealed box.")
        ql = number(p, "Q_l", None, 7.0)
        if (p.get("volume") is None) != (p.get("tuning") is None):
            raise _bad("Give both volume and tuning, or neither for the flattest response.")
        if p.get("volume") is not None:
            alpha, h = vas / need(p, "volume", "volume"), need(p, "tuning", "frequency") / fs
        else:
            best = _flat_box(qts, ql)
            if best is None:
                raise _bad(
                    f"With Q_ts {qts:g} no vented box is flat: use a sealed box, or choose volume and tuning and "
                    "look at the peak."
                )
            alpha, h = best
        vb, fb = vas / alpha, fs * h
        a = _coefficients(alpha, h, qts, ql)
        f0 = fs * math.sqrt(h)
        curve = [(0.2 * 1.01**k, _level(0.2 * 1.01**k, a)) for k in range(400)]
        below = max((i for i, (_, y) in enumerate(curve) if y < -3.0102999566), default=None)
        if below is None or below + 1 >= len(curve):
            raise _bad("No -3 dB point between 0.2 and 10 times the resonance: check the data.")
        lo, hi = curve[below][0], curve[below + 1][0]
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if _level(mid, a) < -3.0102999566 else (lo, mid)
        out |= {
            "volume": vb,
            "tuning": fb,
            "f3": f0 * hi,
            "peak": max(0.0, max(y for _, y in curve)),
            "compliance_ratio": alpha,
        }
        text = [
            (
                f"vented box of {fmt_sig(vb * 1e3, 4)} L tuned to {fmt_sig(fb, 3)} Hz: -3 dB at "
                f"{fmt_sig(f0 * hi, 3)} Hz, 24 dB an octave below"
            )
        ]
        if out["peak"] > 1:
            text.append(f"a peak of {fmt_sig(out['peak'], 2)} dB")
            ctx.warn("A peak in the response: booming. Another volume or a lower tuning.")
        if p.get("port_diameter") is not None:
            d, n = need(p, "port_diameter", "length"), _count(p, "ports", 1)
            area = n * math.pi * d * d / 4
            length = sound**2 * area / ((2 * math.pi * fb) ** 2 * vb) - 0.732 * d
            out |= {"port_length": length, "port_volume": area * max(length, 0.0)}
            text.append(f"port {fmt_sig(length * 1e3, 3)} mm long")
            if length <= 0:
                raise _bad(
                    "Without any length this port already tunes lower: a larger port_diameter, or more ports."
                )
            if length > 0.8 * vb ** (1 / 3):
                ctx.warn("The port is as long as the box: bend it, or use a smaller one.")
            if p.get("S_d") is not None:
                out["port_speed"] = (
                    2 * math.pi * fb * need(p, "S_d", "area") * need(p, "x_max", "length") / area
                )
                if out["port_speed"] > 17:
                    ctx.warn(
                        f"At full travel up to {fmt_sig(out['port_speed'], 3)} m/s in the port: above 17 it whistles. "
                        ""
                        ""
                        "Larger or more ports."
                    )
    _set(
        ctx,
        out,
        {
            "volume port_volume": "m3",
            "resonance f3 tuning": "Hz",
            "peak": "dB",
            "port_length": "m",
            "port_speed": "m/s",
        },
    )
    ctx.formula = (
        "sealed: Qtc/Qts = fc/fs = sqrt(1 + Vas/Vb); vented: fourth-order high-pass with a = Vas/Vb, h = "
        "fb/fs; flattest when a3^2 = 2 a2 and a2^2 "
        "+ 2 = 2 a1 a3; port L = c^2 A/((2 pi fb)^2 Vb) - 0.732 d"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Air volume inside, without speaker, port and braces. The data of the maker are often 10 to 20 % "
        "off: measure f_s, Q_ts and V_as of your "
        "speaker. Rooms change the bass more than the box."
    )
    return out


# ------------------------------------------------------------------ carburettor


@op(
    "carburettor_jets",
    (
        "displacement",
        "n",
        "strokes",
        "ve",
        "air_flow",
        "pulse",
        "venturi",
        "air_speed",
        "pressure_drop",
        "afr",
        "rho_fuel",
        "venturi_coefficient",
        "jet_coefficient",
        "lift",
        "signal_gain",
        "T_air",
        "p_air",
    ),
)
def _carb(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    t, pa = celsius(p, "T_air", 20.0) + 273.15, number(p, "p_air", "pressure", 101325.0)
    rho = pa / (287.05 * t)
    if (p.get("air_flow") is None) == (p.get("displacement") is None):
        raise _bad(
            "Give displacement with n, or air_flow.",
            '{"displacement": [125, "cm3"], "n": [8000, "rpm"], "strokes": 4, "venturi": [26, "mm"]}',
        )
    _goes_with(p, "displacement", ("n", "strokes", "ve"))
    if p.get("air_flow") is not None:
        air = need(p, "air_flow", "mass_flow_rate")
    else:
        strokes = _count(p, "strokes", 4)
        if strokes not in (2, 4):
            raise _bad("params.strokes: 2 or 4.")
        air = (
            need(p, "displacement", "volume")
            * need(p, "n", "angular_velocity")
            / (2 * math.pi)
            / (strokes / 2)
            * number(p, "ve", None, 0.85)
            * rho
        )
    pulse = number(p, "pulse", None, 1.0)
    if pulse < 1:
        raise _bad(
            "params.pulse, highest flow over the mean: 1 for many cylinders, about 2 to 3 for one."
        )
    cv, cj = share(p, "venturi_coefficient", 0.85), share(p, "jet_coefficient", 0.7)
    drop = None if p.get("pressure_drop") is None else need(p, "pressure_drop", "pressure")
    if p.get("venturi") is not None:
        if drop is not None or p.get("air_speed") is not None:
            raise _bad("Give one of venturi, air_speed and pressure_drop.")
        d = need(p, "venturi", "length")
        g = 1.4

        def through(ratio: float) -> float:
            return (
                cv * math.pi * d * d / 4 * pa
                * math.sqrt(2 * g / (g - 1) / (287.05 * t) * (ratio ** (2 / g) - ratio ** ((g + 1) / g)))
            )  # fmt: skip

        choke = (2 / (g + 1)) ** (g / (g - 1))
        if air * pulse >= through(choke):
            raise _bad("The venturi is too small: the air would reach the speed of sound in it.")
        lo, hi = choke, 1.0
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if through(mid) > air * pulse else (lo, mid)
        drop = pa * (1 - lo)
        speed = math.sqrt(2 * g / (g - 1) * 287.05 * t * (1 - lo ** ((g - 1) / g)))
    elif drop is not None:
        if drop >= 0.4 * pa:
            raise _bad("params.pressure_drop at the venturi: a few kPa.")
        speed, d = (
            math.sqrt(2 * drop / rho),
            math.sqrt(4 * air * pulse / (math.pi * cv * math.sqrt(2 * rho * drop))),
        )
    else:
        speed = number(p, "air_speed", "velocity", 90.0)
        if speed > 200:
            raise _bad("params.air_speed in the venturi: 60 to 120 m/s at full power.")
        d, drop = math.sqrt(4 * air * pulse / (math.pi * cv * rho * speed)), rho * speed**2 / 2
    afr, rf = number(p, "afr", None, 12.8), number(p, "rho_fuel", "density", 740.0)
    gain = number(p, "signal_gain", None, 1.0)
    suction = drop * gain - rf * 9.80665 * _opt(p, "lift", "length", 0.005)
    if suction <= 0:
        raise _bad("The venturi does not suck the fuel up: a smaller venturi or less lift.")
    fuel = air * pulse / afr
    jet = math.sqrt(4 * fuel / (math.pi * cj * math.sqrt(2 * rf * suction)))
    out: dict[str, Any] = {
        "air_flow": air,
        "fuel_flow": air / afr,
        "venturi": d,
        "air_speed": speed,
        "pressure_drop": drop,
        "jet_diameter": jet,
        "jet_number": jet * 1e5,
        "jet_number_rule": 4.2 * d * 1e3,
        "fuel_volume_flow": air / afr / rf,
    }
    _set(
        ctx,
        out,
        {
            "air_flow fuel_flow": "kg/s",
            "venturi jet_diameter": "m",
            "air_speed": "m/s",
            "pressure_drop": "Pa",
            "jet_number jet_number_rule": "1/100 mm",
            "fuel_volume_flow": "m3/s",
        },
    )
    ctx.formula = (
        "air = V n/(strokes/2) ve rho; isentropic flow through the venturi gives dp; jet: m = Cd A "
        "sqrt(2 rho (gain dp - rho g h)); workshop rule: jet number = 4.2 x venturi in mm"
    )
    ctx.formatted = sentence(
        [
            (
                f"{fmt_sig(air * 1e3, 3)} g/s of air through a venturi of {fmt_sig(d * 1e3, 3)} mm at "
                f"{fmt_sig(speed, 3)} m/s, {fmt_sig(drop / 1e3, 3)} kPa"
            ),
            (
                f"main jet {fmt_sig(jet * 1e3, 3)} mm (number {jet * 1e5:.0f}, the workshop rule says "
                f"{4.2 * d * 1e3:.0f}), {fmt_sig(out['fuel_volume_flow'] * 6e7, 3)} mL/min of fuel"
            ),
        ]
    )
    if gain == 1 and p.get("pressure_drop") is None:
        ctx.warn(
            "A plain venturi. Real carburettors have a second small venturi or a slide that sucks harder at the "
            "jet, so their jet is smaller: near "
            "4.2 times the venturi in mm. Measure the depression and give signal_gain."
        )
    if speed < 50:
        ctx.warn("Below 50 m/s the fuel is not broken into drops: a smaller venturi.")
    if speed > 130:
        ctx.warn("Above 130 m/s the venturi strangles the engine: a larger one.")
    ctx.warn(
        "A start for the main circuit at full throttle, without air corrector, needle and idle circuit. One "
        "cylinder sucks in gulps: pulse 2 to 3. Start with a "
        "larger jet and go down reading the spark plug or a lambda probe: a lean mixture melts the piston."
    )
    return out


# ------------------------------------------------------------------ cycloidal drive


@op(
    "cycloidal_drive",
    (
        "pins",
        "pin_circle",
        "pin_diameter",
        "eccentricity",
        "width",
        "discs",
        "torque",
        "output_pins",
        "output_circle",
        "output_pin_diameter",
        "n",
        "efficiency",
        "E",
        "poisson",
        "contact_allowable",
        "points",
    ),
)
def _cyclo(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    z = integer(p, "pins", 4)
    if z > 200:
        raise _bad("params.pins: 4 to 200.")
    r, rp = need(p, "pin_circle", "length") / 2, need(p, "pin_diameter", "length") / 2
    e, b = need(p, "eccentricity", "length"), need(p, "width", "length")
    lobes, k = z - 1, e * z / r
    if k >= 1:
        raise _bad(
            f"The lobes would form loops: eccentricity below {r / z * 1e3:.4g} mm, about {0.7 * r / z * 1e3:.3g} mm."
        )
    if 2 * rp >= 2 * r * math.sin(math.pi / z):
        raise _bad("The pins touch each other: a smaller pin_diameter or fewer pins.")

    def centre(a: float) -> tuple[float, float]:  # path of a pin seen from the disc
        return r * math.cos(a) - e * math.cos(z * a), r * math.sin(a) - e * math.sin(z * a)

    def bend(a: float) -> float:
        """Radius of curvature of that path, positive where it bends around the disc."""
        x1, y1 = (
            -r * math.sin(a) + e * z * math.sin(z * a),
            r * math.cos(a) - e * z * math.cos(z * a),
        )
        x2, y2 = (
            -r * math.cos(a) + e * z * z * math.cos(z * a),
            -r * math.sin(a) + e * z * z * math.sin(z * a),
        )
        cross = x1 * y2 - y1 * x2
        return math.inf if cross == 0 else math.hypot(x1, y1) ** 3 / cross

    def edge(a: float) -> tuple[float, float]:
        x, y = centre(a)
        dx, dy = (
            -r * math.sin(a) + e * z * math.sin(z * a),
            r * math.cos(a) - e * z * math.cos(z * a),
        )
        size = math.hypot(dx, dy)
        return x - rp * dy / size, y + rp * dx / size

    curv = [bend(2 * math.pi / lobes * j / 400) for j in range(401)]
    tight = min(c for c in curv if c > 0)
    if tight <= rp:
        raise _bad(
            f"The pins cut into the lobes: pin_diameter below {2 * tight * 1e3:.4g} mm, or less eccentricity."
        )
    torque, discs = need(p, "torque", "torque"), _count(p, "discs", 2)
    ym, nu = number(p, "E", "pressure", 206e9), number(p, "poisson", None, 0.3)
    stiff = ym / (2 * (1 - nu * nu))
    each = torque / discs

    def loads(turn: float) -> list[tuple[float, float, float, float]]:
        """For the pins that push: arm about the centre of the disc, direction, curvature radius of the path."""
        cx, cy = e * math.cos(turn), e * math.sin(turn)
        px, py = z * cx, z * cy  # pitch point of the pins
        got = []
        for i in range(z):
            a = 2 * math.pi * i / z
            x, y = r * math.cos(a), r * math.sin(a)
            dist = math.hypot(px - x, py - y)
            ux, uy = (px - x) / dist, (py - y) / dist
            arm = (x - cx) * uy - (y - cy) * ux
            if arm > 0:
                # in the frame of the disc, which has turned back by turn/lobes, the pin is at a + turn/lobes
                got.append((arm, ux, uy, bend(a + turn / lobes)))
        return got

    worst = press = bearing = 0.0
    for s in range(24):
        turn = 2 * math.pi / z * s / 24
        rows = loads(turn)
        total = math.fsum(arm * arm for arm, *_ in rows)
        fx = fy = 0.0
        for arm, ux, uy, c in rows:
            force = each * arm / total
            fx, fy, worst = fx + force * ux, fy + force * uy, max(worst, force)
            # c - rp: radius of the lobe, negative where it is hollow
            press = max(press, math.sqrt(force * stiff * (1 / rp + 1 / (c - rp)) / (math.pi * b)))
        bearing = max(bearing, math.hypot(fx, fy))
    out: dict[str, Any] = {
        "ratio": lobes,
        "lobes": lobes,
        "shortening": k,
        "pin_force": worst,
        "contact_pressure": press,
        "eccentric_force": bearing,
        "smallest_lobe_radius": tight - rp,
    }
    text = [
        f"{lobes} to 1 with {lobes} lobes and {z} pins, shortening {fmt_sig(k, 3)}",
        f"{fmt_sig(worst, 4)} N on the worst pin, {fmt_sig(press / 1e6, 4)} MPa of contact",
    ]
    _goes_with(p, "output_pins", ("output_circle", "output_pin_diameter"))
    eta = share(p, "efficiency", 0.85)
    out["torque_in"] = torque / lobes / eta
    if p.get("n") is not None:
        rev = need(p, "n", "angular_velocity")
        out |= {"n_out": rev / lobes * 30 / math.pi, "power_out": torque * rev / lobes}
        text.append(f"output at {fmt_sig(out['n_out'], 4)} rpm, {fmt_sig(out['power_out'], 4)} W")
    if p.get("output_pins") is not None:
        zo, ro = _count(p, "output_pins", lo=3), need(p, "output_circle", "length") / 2
        out["output_pin_force"] = 4 * each / (zo * ro)
        text.append(f"{fmt_sig(out['output_pin_force'], 4)} N on the worst output pin")
        if p.get("output_pin_diameter") is not None:
            dp = need(p, "output_pin_diameter", "length")
            out["output_hole"] = dp + 2 * e
            if ro + dp / 2 + e >= r - rp - e or 2 * ro * math.sin(math.pi / zo) <= dp + 2 * e:
                ctx.warn(
                    "The holes of the output pins do not fit in the disc: fewer, smaller or on another circle."
                )
    if p.get("contact_allowable") is not None:
        out["safety_contact"] = need(p, "contact_allowable", "pressure") / press
        if out["safety_contact"] < 1:
            ctx.warn(
                "The contact is above what the material stands: wider discs, more or larger pins, or a larger circle."
            )
    points = _count(p, "points", 0, lo=0)
    if points:
        if not 8 <= points <= 200:
            raise _bad("params.points of one lobe: 8 to 200, or 0 for none.")
        out["profile"] = [edge(2 * math.pi / lobes * j / points) for j in range(points)]
    if not 0.5 <= k <= 0.85:
        ctx.warn(
            "The shortening e z/R is usually 0.5 to 0.8: less gives weak lobes, more sharp ones."
        )
    if discs == 1:
        ctx.warn("One disc shakes: two at 180 deg, or a counterweight.")
    _set(
        ctx,
        out,
        {
            "pin_force eccentric_force output_pin_force": "N",
            "contact_pressure": "Pa",
            "smallest_lobe_radius output_hole": "m",
            "torque_in": "N*m",
            "n_out": "rpm",
            "power_out": "W",
            "profile": "m",
        },
    )
    ctx.formula = (
        "i = pins - 1; path x = R cos a - e cos(z a), y = R sin a - e sin(z a), disc at pin radius inside "
        "it; forces through the pitch point at e z from "
        "the centre, F = T l/sum(l^2); Hertz p = sqrt(F E'/(pi b r))"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Perfect parts: with play only some pins push, so count on 1.5 to 2 times the force. Real discs are "
        "ground 0.02 to 0.1 mm smaller to turn. "
        "profile gives one lobe, in the frame of the disc: repeat it around the centre."
    )
    return out


# ------------------------------------------------------------------ strain wave gear


@op(
    "strain_wave_gear",
    (
        "teeth_flex",
        "teeth_circular",
        "ratio",
        "cycle",
        "pause",
        "rated_torque",
        "rated_speed",
        "rated_life",
        "average_limit",
        "peak_limit",
        "momentary_limit",
        "momentary_torque",
        "stiffness",
        "life_wanted",
        "efficiency",
    ),
)
def _strain(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("teeth_flex") is not None:
        zf, zc = _count(p, "teeth_flex", lo=10), _count(p, "teeth_circular", lo=12)
        if zc <= zf:
            raise _bad("teeth_circular is above teeth_flex, by 2 as a rule.")
        ratio = zf / (zc - zf)
    else:
        ratio = need(p, "ratio", None)
        if ratio <= 1:
            raise _bad("params.ratio of the gear: 30 to 320.")
    example = '{"ratio": 120, "cycle": [[400, 7, 0.3], [320, 14, 3], [200, 7, 0.4]], "pause": 0.2, "rated_torque": 294}'
    rows = table(p, "cycle", ("torque", None, None), example, 50)
    parts = []
    for row in rows:
        torque, speed, time = abs(row[0]), abs(row[1]), row[2]
        if time <= 0:
            raise _bad(
                "params.cycle: [[output torque N m, output speed rpm, time s], ...].", example
            )
        parts.append((torque, speed, time))
    turned = math.fsum(s * t for _, s, t in parts)
    if turned == 0:
        raise _bad("The gear never turns in params.cycle.", example)
    mean = (math.fsum(s * t * q**3 for q, s, t in parts) / turned) ** (1 / 3)
    if mean == 0:
        raise _bad("The gear carries no torque in params.cycle.", example)
    speed = turned / (math.fsum(t for *_, t in parts) + _opt(p, "pause", "time", 0.0))
    rated, pace = need(p, "rated_torque", "torque"), number(p, "rated_speed", None, 2000.0)
    half = number(p, "rated_life", None, 35000.0) * pace / (speed * ratio) * (rated / mean) ** 3
    top = max(q for q, *_ in parts)
    out: dict[str, Any] = {
        "ratio": ratio,
        "torque_average": mean,
        "torque_peak": top,
        "speed_out_average": speed,
        "speed_in_average": speed * ratio,
        "speed_in_max": max(s for _, s, _ in parts) * ratio,
        "life_L50": half,
        "life_L10": half / 5,
        "torque_in_peak": top / ratio / share(p, "efficiency", 0.75),
    }
    text = [
        (
            f"{fmt_sig(ratio, 4)} to 1, mean torque {fmt_sig(mean, 4)} N m, input "
            f"{fmt_sig(speed * ratio, 4)} rpm on average"
        ),
        f"half of them last {fmt_sig(half, 4)} h, nine in ten {fmt_sig(half / 5, 4)} h",
    ]
    checks = []
    for name, value in (("average", mean), ("peak", top)):
        if p.get(f"{name}_limit") is not None:
            checks.append((name, value <= need(p, f"{name}_limit", "torque")))
    if p.get("momentary_torque") is not None:
        hit = need(p, "momentary_torque", "torque")
        if p.get("momentary_limit") is not None:
            checks.append(("momentary", hit <= need(p, "momentary_limit", "torque")))
    elif p.get("momentary_limit") is not None:
        raise _bad("params.momentary_limit goes with momentary_torque, as in an emergency stop.")
    if p.get("life_wanted") is not None:
        checks.append(("life", half >= number(p, "life_wanted", None, 1.0)))
    if checks:
        out["ok"] = all(good for _, good in checks)
        for name, good in checks:
            if not good:
                ctx.warn(f"The {name} check fails: a larger size.")
    if p.get("stiffness") is not None:
        out["windup"] = math.degrees(top / need(p, "stiffness", None)) * 60  # N m/rad, arc minutes
        text.append(f"it winds up by {fmt_sig(out['windup'], 3)} arc minutes at the peak")
    _set(
        ctx,
        out,
        {
            "torque_average torque_peak torque_in_peak": "N*m",
            "speed_out_average speed_in_average speed_in_max": "rpm",
            "life_L50 life_L10": "h",
            "windup": "arcmin",
        },
    )
    ctx.formula = (
        "i = zf/(zc - zf); T_av = (sum(n t T^3)/sum(n t))^(1/3); L50 = Ln (n_rated/n_av) "
        "(T_rated/T_av)^3; L10 = L50/5"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "The life is that of the wave generator bearing. rated_torque, rated_life (35000 h or 50000 h by "
        "series), the three limits and the stiffness (N "
        "m/rad) come from the catalogue of the maker. speeds in rpm, times in s."
    )
    return out
