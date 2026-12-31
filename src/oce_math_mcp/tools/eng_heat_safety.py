"""eng_calc: heat of electronics and motors, insulation, safety valves, turbochargers, starting, compressed air (D185).

Formulas: chip of a stepper driver, 4 R I_rms^2 (Texas Instruments DRV8825, 11.3.1) with a resistance that grows with heat;
fins of Bar-Cohen and Rohsenow (natural) and Teertstra (forced); enclosures of IEC TR 60890; radial insulation with natural
convection, wind and radiation; nozzle of ISO 4126 and API 520; permeation of hydrogen with the data of Sandia (austenitic steels)
and the fugacity of Abel and Noble; compressor and turbine of a turbocharger; ignition coil and the breakdown of air; ejectors.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, need, temperature
from .eng_design import number, op, sentence, share
from .eng_llm import _bad, _count, _opt

_G = 9.80665
_SIGMA = 5.670374419e-8
_R = 8.314462618


def _air(t: float) -> tuple[float, float, float, float]:
    """Density at 1 atm, kinematic viscosity, conductivity, Prandtl number of dry air at t in K (Sutherland)."""
    mu = 1.458e-6 * t**1.5 / (t + 110.4)
    rho = 101325 * 0.0289652 / (_R * t)
    k = 2.6482e-3 * math.sqrt(t) / (1 + 245.4 / t * 10 ** (-12 / t))
    return rho, mu / rho, k, mu * 1006 / k


def _set(ctx: Ctx, out: dict[str, Any], units: dict[str, str]) -> None:
    ctx.units = {k: u for name, u in units.items() for k in name.split() if k in out}


# ------------------------------------------------------------------ the chip that drives a stepper

# resistance of one transistor at 25 C (ohm), junction to air of the test board (K/W), shutdown (C); None: ask
_DRIVERS: dict[str, tuple[float, float | None, float]] = {
    "A4988": (0.32, 32.0, 165.0),
    "DRV8825": (0.20, 31.6, 150.0),
    "TMC2209": (0.17, None, 150.0),
}


@op(
    "stepper_driver",
    (
        "driver",
        "R_on",
        "current",
        "voltage",
        "R_th",
        "T_room",
        "T_shutdown",
        "margin",
        "chop_frequency",
        "switch_time",
        "idle_current",
        "hold_share",
        "holding_torque",
        "load_torque",
        "microsteps",
        "steps",
        "travel",
        "rated_current",
        "T_motor",
    ),
)
def _driver(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    amps = need(p, "current", "current")  # peak of a phase
    kind = choice(p, "driver", (*_DRIVERS, "other"), "other")
    if kind == "other":
        ohm, rth, stop = need(p, "R_on", "electrical_resistance"), None, 150.0
    else:
        ohm, rth, stop = _DRIVERS[kind]
        ohm = number(p, "R_on", "electrical_resistance", ohm)
    if p.get("R_th") is not None:
        rth = need(p, "R_th", "thermal_resistance")
    elif rth is None:
        raise _bad(
            "params.R_th: thermal resistance of the driver on its board to the air, K/W. Small modules: about 40 to "
            "60 bare, 20 to 30 with a glued "
            "heat sink and a fan; or measure it."
        )
    else:
        ctx.warn(
            f"R_th of {rth:g} K/W is that of a large test board: a small module is worse without a heat sink and air."
        )
    stop = celsius(p, "T_shutdown", stop)
    room, spare = celsius(p, "T_room", 40.0), _opt(p, "margin", None, 25.0)
    if p.get("T_room") is None:
        ctx.warn("Air around the driver taken as 40 C, inside a closed box: measure it.")
    if room >= stop - spare:
        raise _bad("The air around the driver is already too hot.")
    volts, share_on = need(p, "voltage", "voltage"), share(p, "hold_share", 1.0)
    fixed = volts * _opt(p, "idle_current", "current", 0.007)
    pace = (
        2
        * volts
        * _opt(p, "switch_time", "time", 100e-9)
        * number(p, "chop_frequency", "frequency", 30e3)
    )
    alpha = 0.0042  # DRV8825: 0.20 ohm at 25 C, 0.25 at 85 C

    def junction(peak: float) -> float | None:
        rms = peak / math.sqrt(2)
        cold = 4 * ohm * rms * rms
        rest = fixed + pace * rms
        gain = 1 - rth * cold * alpha
        return None if gain <= 0 else (room + rth * (rest + cold * (1 - 25 * alpha))) / gain

    def largest(limit: float) -> float:
        lo, hi = 0.0, 100.0
        for _ in range(100):
            mid = (lo + hi) / 2
            hot = junction(mid)
            lo, hi = (mid, hi) if hot is not None and hot <= limit else (lo, mid)
        return lo

    used = amps * share_on
    hot = junction(used)
    safe, last = largest(stop - spare), largest(stop)
    trips = hot is None or hot >= stop
    out: dict[str, Any] = {
        "junction_temperature": hot,
        "loss": None if hot is None else (hot - room) / rth,
        "current_safe": safe,
        "current_shutdown": last,
        "shuts_down": trips,
        "ok": not trips and used <= safe * (1 + 1e-9),
        "R_th_needed": None,
    }
    rms = used / math.sqrt(2)
    goal = stop - spare
    heat = fixed + pace * rms + 4 * ohm * rms * rms * (1 + alpha * (goal - 25))
    out["R_th_needed"] = (goal - room) / heat
    text = [
        "the driver overheats without end"
        if hot is None
        else f"driver chip at {fmt_sig(hot, 4)} C with {fmt_sig(out['loss'], 3)} W",
        f"at most {fmt_sig(safe, 3)} A peak ({fmt_sig(safe / math.sqrt(2), 3)} A rms) to stay {fmt_sig(spare, 3)} C "
        f"below the shutdown of {fmt_sig(stop, 4)} C",
    ]
    if trips:
        text.append("it shuts down when hot and the motor loses steps")
        ctx.warn(
            "Overtemperature: the driver switches off for an instant, the motor stops and steps are lost without an "
            "error. Less current, "
            "a heat sink, a fan on the drivers, or a driver with external transistors."
        )
    elif not out["ok"]:
        ctx.warn(
            "Little margin: a hot day, dust or a stopped fan are enough for the driver to shut down and lose steps."
        )
    if p.get("rated_current") is not None:
        out["torque_share"] = min(1.0, amps / need(p, "rated_current", "current"))
        if amps > need(p, "rated_current", "current") * 1.0001:
            ctx.warn(
                "More than the rated current of the motor: almost no more torque, much more heat."
            )
    if p.get("holding_torque") is not None:
        hold = need(p, "holding_torque", "torque") * out.get("torque_share", 1.0)
        if p.get("T_motor") is not None:
            case = celsius(p, "T_motor")
            hold *= 1 - 0.0012 * max(
                0.0, case - 20
            )  # magnets of neodymium lose about 0.12 % each degree
            if case > 80:
                ctx.warn(
                    "Motor above 80 C: the winding stands it, magnets, grease and plastic brackets do not for long."
                )
        micro = _count(p, "microsteps", 16)
        step = hold * math.sin(math.pi / 2 / micro)
        out |= {"torque_hot": hold, "torque_microstep": step}
        text.append(f"one microstep adds only {fmt_sig(step * 1e3, 3)} mN m")
        if p.get("load_torque") is not None:
            load = need(p, "load_torque", "torque")
            if load >= hold:
                out["lag_microsteps"] = None
                out["ok"] = False
                ctx.warn("The load is above the holding torque: the motor slips.")
            else:
                lag = math.asin(load / hold) / (math.pi / 2)
                out["lag_microsteps"] = lag * micro
                text.append(f"the load holds it back by {fmt_sig(lag * micro, 3)} microsteps")
                if p.get("travel") is not None:
                    out["position_error"] = (
                        lag * need(p, "travel", "length") / number(p, "steps", None, 200.0)
                    )
                if load > hold / 2:
                    ctx.warn(
                        "The load uses more than half of the torque: a jerk or a resonance makes it lose steps."
                    )
    _set(
        ctx,
        out,
        {
            "junction_temperature": "C",
            "loss": "W",
            "current_safe current_shutdown": "A",
            "R_th_needed": "K/W",
            "torque_hot torque_microstep": "N*m",
            "position_error": "m",
        },
    )
    ctx.formula = (
        "P = 4 R_on (I/sqrt(2))^2 (1 + 0.0042 (Tj - 25)) + 2 V I_rms t f + V I_idle; Tj = T_air + R_th P; microstep "
        "torque = T sin(90 deg/n); lag = "
        "asin(load/T)/90 deg full steps"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "current is the peak of a phase; many firmwares ask for the rms, 0.71 of it. The motor heats too: see stepper_heat."
    )
    return out


# ------------------------------------------------------------------ fins and boxes


@op(
    "heatsink_design",
    (
        "power",
        "width",
        "length",
        "fin_height",
        "fin_thickness",
        "fins",
        "T_air",
        "T_limit",
        "R_junction",
        "speed",
        "flow",
        "k",
        "emissivity",
    ),
)
def _fins(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q = need(p, "power", "power")
    w, ell, h = (
        need(p, "width", "length"),
        need(p, "length", "length"),
        need(p, "fin_height", "length"),
    )
    t = number(p, "fin_thickness", "length", 1e-3)
    air, limit = celsius(p, "T_air", 25.0) + 273.15, celsius(p, "T_limit", 85.0) + 273.15
    inside = _opt(p, "R_junction", "thermal_resistance", 0.0)
    k, eps = number(p, "k", "thermal_conductivity", 200.0), share(p, "emissivity", 0.85)
    if limit <= air:
        raise _bad("params.T_limit is above T_air.")
    forced = p.get("speed") is not None or p.get("flow") is not None

    def resistance(n: int, base: float) -> tuple[float, float, float]:
        """R of the fins to the air, film coefficient, speed between the fins."""
        gap = (w - n * t) / (n - 1)
        film = (base + air) / 2
        rho, nu, cond, pr = _air(film)
        v = 0.0
        if forced:
            v = (
                need(p, "speed", "velocity")
                if p.get("speed") is not None
                else need(p, "flow", "flow_rate") / ((n - 1) * gap * h)
            )
            re = v * gap / nu * gap / ell
            nus = (
                (re * pr / 2) ** -3
                + (0.664 * math.sqrt(re) * pr ** (1 / 3) * math.sqrt(1 + 3.65 / math.sqrt(re)))
                ** -3
            ) ** (-1 / 3)
        else:
            ra = _G / film * max(base - air, 0.1) * gap**3 / nu**2 * pr * gap / ell
            nus = (576 / ra**2 + 2.873 / math.sqrt(ra)) ** -0.5
        hc = nus * cond / gap
        m = math.sqrt(2 * hc / (k * t))
        eff = math.tanh(m * h) / (m * h)
        total = hc * ((n - 1) * gap * ell + 2 * n * h * ell * eff)
        if not forced:  # the outline radiates, the fins see each other
            total += (
                eps * _SIGMA * (base**2 + air**2) * (base + air) * (w * ell + 2 * h * (w + ell))
            )
        else:
            carried = rho * v * (n - 1) * gap * h * 1006
            total = 1 / (1 / total + 1 / (2 * carried))
        return 1 / total, hc, v

    def solve(n: int) -> tuple[float, float, float, float]:
        lo, hi = air + 0.01, air + 2000.0
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if (mid - air) / resistance(n, mid)[0] < q else (lo, mid)
        return (lo + hi) / 2, *resistance(n, (lo + hi) / 2)

    most = int((w - 0.5e-3) / (t + 0.5e-3))
    if most < 2:
        raise _bad("The heat sink is too narrow for two fins.")
    tries = {n: solve(n)[0] for n in range(2, min(most, 200) + 1)}
    best = min(tries, key=lambda n: tries[n])
    n = _count(p, "fins", best, lo=2)
    if n * t >= w or n > most:
        raise _bad("The fins do not fit in the width.")
    base, r, hc, v = solve(n)
    hot = base + q * inside
    out: dict[str, Any] = {
        "R_th": r,
        "base_temperature": base - 273.15,
        "junction_temperature": hot - 273.15,
        "fins": n,
        "best_fins": best,
        "gap": (w - n * t) / (n - 1),
        "film_coefficient": hc,
        "R_th_allowed": (limit - air) / q - inside,
        "ok": hot <= limit,
    }
    if forced:
        gap = out["gap"]
        rho, nu, _, _ = _air((base + air) / 2)
        dh = 2 * gap * h / (gap + h)
        re = v * dh / nu
        ratio = min(gap, h) / max(gap, h)
        fre = 24 * (
            1
            - 1.3553 * ratio
            + 1.9467 * ratio**2
            - 1.7012 * ratio**3
            + 0.9564 * ratio**4
            - 0.2537 * ratio**5
        )
        near = math.sqrt((3.44 / math.sqrt(ell / dh / re)) ** 2 + fre**2)
        open_share = (n - 1) * gap / w
        drop = (
            (4 * near / re * ell / dh + 0.42 * (1 - open_share**2) + (1 - open_share) ** 2)
            * rho
            * v
            * v
            / 2
        )
        out |= {"speed": v, "flow": v * (n - 1) * gap * h, "pressure_drop": drop}
    _set(
        ctx,
        out,
        {
            "R_th R_th_allowed": "K/W",
            "base_temperature junction_temperature": "C",
            "gap": "m",
            "film_coefficient": "W/(m2*K)",
            "speed": "m/s",
            "flow": "m3/s",
            "pressure_drop": "Pa",
        },
    )
    ctx.formula = (
        "natural: Nu = (576/Ra^2 + 2.873/Ra^0.5)^-0.5, Ra on the gap x gap/length (Bar-Cohen, Rohsenow) + radiation "
        "of the outline; forced: Teertstra; fin "
        "efficiency tanh(mh)/(mh)"
    )
    ctx.formatted = sentence(
        [
            f"{fmt_sig(r, 3)} K/W with {n} fins (best {best}): base at {fmt_sig(base - 273.15, 4)} C, chip at "
            f"{fmt_sig(hot - 273.15, 4)} C",
            "good" if out["ok"] else "too hot",
        ]
    )
    ctx.warn(
        "Vertical fins in free air, or air along the fins; heat spread evenly on the base. A small chip in the "
        "middle is hotter."
    )
    return out


# free surface of an enclosure (IEC TR 60890 and VDE 0660-507): shares of H W, H D, W D
_PLACE = {
    "free": (1.8, 1.8, 1.4),
    "wall": (1.4, 1.8, 1.4),
    "row_end": (1.8, 1.4, 1.4),
    "row_end_wall": (1.4, 1.4, 1.4),
    "row_middle": (1.8, 1.0, 1.4),
    "row_middle_wall": (1.4, 1.0, 1.4),
}


@op(
    "enclosure_cooling",
    (
        "power",
        "height",
        "width",
        "depth",
        "place",
        "T_out",
        "T_in",
        "k",
        "altitude",
        "filter_factor",
        "sun",
    ),
)
def _box(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q = need(p, "power", "power") + _opt(p, "sun", "power", 0.0)
    h, w, d = (need(p, x, "length") for x in ("height", "width", "depth"))
    a, b, c = _PLACE[choice(p, "place", tuple(_PLACE), "wall")]
    area = a * h * w + b * h * d + c * w * d
    k = number(p, "k", "heat_transfer_coefficient", 5.5)
    cold, hot = celsius(p, "T_out", 35.0), celsius(p, "T_in", 40.0)
    rise = q / (k * area)
    out: dict[str, Any] = {
        "surface": area,
        "T_closed": cold + rise,
        "ok_closed": cold + rise <= hot,
    }
    text = [
        f"closed box at {fmt_sig(cold + rise, 4)} C with {fmt_sig(area, 3)} m2 of useful surface"
    ]
    if not out["ok_closed"]:
        if hot > cold:
            left = q - k * area * (hot - cold)
            rho = (
                101325
                * math.exp(-_opt(p, "altitude", "length", 0.0) / 8400)
                * 0.0289652
                / (_R * (cold + 273.15))
            )
            clean = left / (rho * 1006 * (hot - cold))
            fan = clean * number(p, "filter_factor", None, 1.5)
            out |= {
                "heat_for_the_fan": left,
                "air_flow": clean,
                "fan_flow": fan,
                "opening_area": fan / 2.0,
            }
            text.append(
                f"a fan of at least {fmt_sig(fan * 3600, 4)} m3/h, filter included, and "
                f"{fmt_sig(fan / 2 * 1e4, 3)} cm2 of openings"
            )
        else:
            out["cooling_power"] = q + k * area * (cold - hot)
            text.append(
                f"outside is warmer than the limit: a cooling unit of {fmt_sig(out['cooling_power'], 4)} W"
            )
    _set(
        ctx,
        out,
        {
            "surface opening_area": "m2",
            "T_closed": "C",
            "heat_for_the_fan cooling_power": "W",
            "air_flow fan_flow": "m3/s",
        },
    )
    ctx.formula = (
        "closed: dT = P/(k A), k = 5.5 W/(m2 K) painted steel; fan: V = (P - k A dT)/(rho cp dT), 1.5 times "
        "for the filter; openings at 2 m/s"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Mean temperature: the top is hotter. Plastic boxes k = 3.5. Ten degrees less double the life of capacitors."
    )
    return out


# ------------------------------------------------------------------ insulation


@op(
    "pipe_insulation",
    (
        "shape",
        "d",
        "thickness",
        "k",
        "T_fluid",
        "T_air",
        "wind",
        "emissivity",
        "h_out",
        "loss_max",
        "T_surface",
        "dew_point",
        "humidity",
        "length",
        "water",
        "price_energy",
        "hours",
    ),
)
def _insulate(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    flat = choice(p, "shape", ("pipe", "flat"), "pipe") == "flat"
    k = number(p, "k", "thermal_conductivity", 0.035)
    inside, air = celsius(p, "T_fluid") + 273.15, celsius(p, "T_air", 20.0) + 273.15
    if inside == air:
        raise _bad("Fluid and air are at the same temperature.")
    d = 0.0 if flat else need(p, "d", "length")
    eps, wind = share(p, "emissivity", 0.9), _opt(p, "wind", "velocity", 0.0)

    def film(skin: float, outer: float) -> float:
        if p.get("h_out") is not None:
            return need(p, "h_out", "heat_transfer_coefficient")
        _, nu, cond, pr = _air((skin + air) / 2)
        size = outer if not flat else 1.0
        ra = _G * 2 / (skin + air) * max(abs(skin - air), 0.05) * size**3 / nu**2 * pr
        # Churchill and Chu, cylinder or wall; Churchill and Bernstein in the wind
        if flat:
            nus = (0.825 + 0.387 * ra ** (1 / 6) / (1 + (0.492 / pr) ** (9 / 16)) ** (8 / 27)) ** 2
        else:
            nus = (0.60 + 0.387 * ra ** (1 / 6) / (1 + (0.559 / pr) ** (9 / 16)) ** (8 / 27)) ** 2
        if wind:
            re = wind * size / nu
            if flat:
                blown = 0.037 * re**0.8 * pr ** (1 / 3)
            else:
                blown = (
                    0.3
                    + 0.62
                    * math.sqrt(re)
                    * pr ** (1 / 3)
                    / (1 + (0.4 / pr) ** (2 / 3)) ** 0.25
                    * (1 + (re / 282000) ** 0.625) ** 0.8
                )
            nus = (nus**3 + blown**3) ** (1 / 3)
        return nus * cond / size + eps * _SIGMA * (skin**2 + air**2) * (skin + air)

    def state(t: float) -> tuple[float, float]:
        """Loss (W/m of pipe or W/m2) and temperature of the skin, both signs."""
        outer = d + 2 * t
        lo, hi = min(inside, air), max(inside, air)

        def flows(skin: float) -> tuple[float, float]:
            out_side = film(skin, outer) * (1.0 if flat else math.pi * outer) * (skin - air)
            through = (
                (inside - skin) * (k / t if flat else 2 * math.pi * k / math.log(outer / d))
                if t > 0
                else math.inf
            )
            return through, out_side

        if t <= 0:
            return flows(inside)[1], inside
        for _ in range(70):
            mid = (lo + hi) / 2
            a, b = flows(mid)
            lo, hi = (mid, hi) if a > b else (lo, mid)
        skin = (lo + hi) / 2
        return flows(skin)[1], skin

    dew = None
    if p.get("humidity") is not None:
        rh = share(p, "humidity")
        g = math.log(rh) + 17.62 * (air - 273.15) / (243.12 + air - 273.15)
        dew = 243.12 * g / (17.62 - g)
    if p.get("dew_point") is not None:
        dew = celsius(p, "dew_point")

    def enough(t: float) -> bool:
        loss, skin = state(t)
        good = True
        if p.get("loss_max") is not None:
            good = good and abs(loss) <= need(p, "loss_max", None)
        if p.get("T_surface") is not None:
            want = celsius(p, "T_surface") + 273.15
            good = good and (skin <= want if inside > air else skin >= want)
        if dew is not None and inside < air:
            good = good and skin - 273.15 >= dew
        return good

    asked = (
        p.get("loss_max") is not None
        or p.get("T_surface") is not None
        or (dew is not None and inside < air)
    )
    out: dict[str, Any] = {}
    if p.get("thickness") is not None:
        t = need(p, "thickness", "length")
        if asked:
            out["ok"] = enough(t)
    elif asked:
        # a thin layer on a thin pipe can lose more than none: look from the thick side
        steps = [0.0005 * 1.03**i for i in range(240)]
        good = [enough(x) for x in steps]
        if not good[-1]:
            raise _bad("No thickness is enough: a better insulation, or another limit.")
        i = len(steps) - 1
        while i > 0 and good[i - 1]:
            i -= 1
        lo, hi = (steps[i - 1] if i else 0.0), steps[i]
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if enough(mid) else (mid, hi)
        t = hi
        out["thickness"] = t
    else:
        raise _bad(
            "Give thickness, or what is wanted: loss_max, T_surface, humidity (no condensation)."
        )
    loss, skin = state(t)
    bare = state(0.0)[0]
    out |= {
        "loss": loss,
        "loss_bare": bare,
        "saving": 1 - loss / bare,
        "surface_temperature": skin - 273.15,
    }
    if dew is not None:
        out["dew_point"] = dew
    if not flat:
        out["critical_radius"] = k / film(skin, d + 2 * t)
        if d / 2 < out["critical_radius"]:
            ctx.warn(
                "The pipe is thinner than the critical radius: a thin layer loses more than none."
            )
    size = need(p, "length", "length") if p.get("length") is not None else None
    text = [
        f"{fmt_sig(t * 1e3, 3)} mm: {fmt_sig(loss, 4)} {'W/m2' if flat else 'W/m'} instead of {fmt_sig(bare, 4)}, "
        f"surface at {fmt_sig(skin - 273.15, 4)} C"
    ]
    if size is not None:
        out["loss_total"] = loss * size
        if p.get("price_energy") is not None:
            out["saving_a_year"] = (
                abs(bare - loss)
                * size
                * number(p, "hours", None, 8760.0)
                / 1000
                * need(p, "price_energy", None)
            )
    if choice(p, "water", ("yes", "no"), "no") == "yes":
        if flat or air >= 273.15 or inside <= 273.15:
            raise _bad("params.water: time to freeze still water in a pipe, with air below 0 C.")
        heat = 999.8 * math.pi / 4 * d * d
        path = 1 / (abs(loss) / (inside - air))
        out["time_to_zero"] = heat * 4200 * path * math.log((inside - air) / (273.15 - air))
        out["time_to_freeze"] = out["time_to_zero"] + 0.25 * heat * 333.6e3 * path / (273.15 - air)
        text.append(
            f"still water starts to freeze after {fmt_sig(out['time_to_zero'] / 3600, 3)} h, a quarter is ice "
            f"after {fmt_sig(out['time_to_freeze'] / 3600, 3)} h"
        )
        ctx.warn(
            "Insulation only slows the freezing of still water: drain it, let it run or add a heating cable."
        )
    _set(
        ctx,
        out,
        {
            "thickness critical_radius": "m",
            "loss loss_bare": "W/m2" if flat else "W/m",
            "surface_temperature dew_point": "C",
            "loss_total": "W",
            "time_to_zero time_to_freeze": "s",
        },
    )
    ctx.formula = (
        "loss = 2 pi k (Ti - Ts)/ln(D/d) = h pi D (Ts - Ta); h = free convection (Churchill and Chu) with wind "
        "(Churchill and Bernstein) + radiation; "
        "critical radius k/h; dew point of Magnus"
    )
    ctx.formatted = sentence(text)
    ctx.warn("Dry insulation without gaps; valves and supports lose as much as metres of pipe.")
    return out


# ------------------------------------------------------------------ safety valves

# API 526: letter and area in square inches
_ORIFICE = (
    ("D", 0.110),
    ("E", 0.196),
    ("F", 0.307),
    ("G", 0.503),
    ("H", 0.785),
    ("J", 1.287),
    ("K", 1.838),
    ("L", 2.853),
    ("M", 3.60),
    ("N", 4.34),
    ("P", 6.38),
    ("Q", 11.05),
    ("R", 16.0),
    ("T", 26.0),
)


@op(
    "relief_valve",
    (
        "kind",
        "mass_flow",
        "flow",
        "p_set",
        "overpressure",
        "p_back",
        "T",
        "M",
        "gamma",
        "Z",
        "rho",
        "discharge",
        "area",
        "heat",
        "latent",
        "bore",
    ),
)
def _relief(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", ("gas", "steam", "liquid"), "gas")
    gauge, over = need(p, "p_set", "pressure"), share(p, "overpressure", 0.10)
    p1, p2 = gauge * (1 + over) + 101325, _opt(p, "p_back", "pressure", 0.0) + 101325
    if p2 >= p1:
        raise _bad("params.p_back, behind the valve (gauge), is below the opening pressure.")
    cd = share(p, "discharge", 0.6 if kind == "liquid" else 0.75)
    if p.get("discharge") is None:
        ctx.warn(
            f"Discharge coefficient {cd:g} assumed: the certified one, already times 0.9, is on the valve."
        )
    if p.get("heat") is not None:  # vapour made by a fire or a heater
        m = need(p, "heat", "power") / need(p, "latent", "specific_energy")
    elif p.get("mass_flow") is not None:
        m = need(p, "mass_flow", "mass_flow_rate")
    elif p.get("flow") is not None and kind == "liquid":
        m = need(p, "flow", "flow_rate") * need(p, "rho", "density")
    else:
        m = None
    out: dict[str, Any] = {"relieving_pressure": p1}
    if kind == "liquid":
        rate = math.sqrt(2 * need(p, "rho", "density") * (p1 - p2))
        out["flow_state"] = "liquid"
    else:
        if kind == "steam":
            from .eng_steam import region2, tsat

            sat = tsat(p1 / 1e6)
            t = max(temperature(p, "T", need=False) or sat, sat)
            v, g = (
                region2(p1 / 1e6, t)["v"],
                number(p, "gamma", None, 1.135 if t < sat + 5 else 1.3),
            )
        else:
            t = temperature(p, "T") or 0.0
            g = number(p, "gamma", None, 1.4)
            v = number(p, "Z", None, 1.0) * _R * t / (need(p, "M", "molar_mass") * p1)
        if g <= 1:
            raise _bad("params.gamma is above 1.")
        r, limit = p2 / p1, (2 / (g + 1)) ** (g / (g - 1))
        if r <= limit:
            rate = math.sqrt(p1 / v * g * (2 / (g + 1)) ** ((g + 1) / (g - 1)))
        else:
            rate = math.sqrt(2 * g / (g - 1) * p1 / v * (r ** (2 / g) - r ** ((g + 1) / g)))
            ctx.warn(
                "The back pressure slows the jet (below the speed of sound): check the opening of the valve too."
            )
        out |= {"flow_state": "sonic" if r <= limit else "subsonic", "critical_ratio": limit}
    text = []
    if m is not None:
        area = m / (cd * rate)
        out |= {"mass_flow": m, "area_needed": area, "bore_needed": math.sqrt(4 * area / math.pi)}
        letter = next((n for n, a in _ORIFICE if a * 6.4516e-4 >= area), None)
        out["orifice"] = letter
        text.append(
            f"{fmt_sig(area * 1e6, 4)} mm2 for {fmt_sig(m * 3600, 4)} kg/h: bore of "
            f"{fmt_sig(out['bore_needed'] * 1e3, 4)} mm, orifice {letter or 'larger than T'}"
        )
    if p.get("area") is not None or p.get("bore") is not None:
        have = (
            need(p, "area", "area")
            if p.get("area") is not None
            else math.pi / 4 * need(p, "bore", "length") ** 2
        )
        out["capacity"] = cd * have * rate
        text.append(f"this valve lets {fmt_sig(out['capacity'] * 3600, 4)} kg/h out")
        if m is not None:
            out["ok"] = out["capacity"] >= m
    if not text:
        raise _bad("Give mass_flow (or flow, or heat with latent), or the area or bore of a valve.")
    _set(
        ctx,
        out,
        {
            "relieving_pressure": "Pa",
            "mass_flow capacity": "kg/s",
            "area_needed": "m2",
            "bore_needed": "m",
        },
    )
    ctx.formula = (
        "gas: m = Cd A sqrt(g p1/v1 (2/(g + 1))^((g + 1)/(g - 1))), less below the critical ratio; liquid: "
        "m = Cd A sqrt(2 rho dp); p1 = 1.1 p_set + 1 atm"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "The flow to let out is the worst case: all that the compressor, pump, burner or a fire can send. No tap "
        "between tank and valve; a certified "
        "valve, chosen and checked by a qualified person."
    )
    return out


# ------------------------------------------------------------------ hydrogen in metals


@op(
    "hydrogen_service",
    (
        "p",
        "T",
        "thickness",
        "area",
        "material",
        "permeability",
        "permeability_energy",
        "diffusivity",
        "diffusivity_energy",
        "Rm",
        "HRC",
        "cycles",
    ),
)
def _hydrogen(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    t = temperature(p, "T", need=False) or 293.15
    press = need(p, "p", "pressure") + 101325
    out: dict[str, Any] = {}
    text = []
    if p.get("thickness") is not None:
        steel = choice(p, "material", ("austenitic", "other"), "austenitic") == "austenitic"
        # Sandia SAND2012-7321, 300-series steels: mol H2/(m s MPa^0.5) and m2/s
        if steel:
            phi = 1.2e-4 * math.exp(-59.8e3 / (_R * t))
            dif = 8.9e-7 * math.exp(-53.9e3 / (_R * t))
        else:
            phi = need(p, "permeability", None) * math.exp(
                -need(p, "permeability_energy", "molar_energy") / (_R * t)
            )
            dif = None
            if p.get("diffusivity") is not None:
                dif = need(p, "diffusivity", "diffusivity") * math.exp(
                    -need(p, "diffusivity_energy", "molar_energy") / (_R * t)
                )
        fug = press * math.exp(15.84e-6 * press / (_R * t))
        wall = need(p, "thickness", "length")
        flux = phi * math.sqrt(fug / 1e6) / wall
        out |= {"fugacity": fug, "flux": flux}
        text.append(f"through the wall {fmt_sig(flux * 2.01588e-3 * 86400 * 1e6, 3)} mg/m2 a day")
        if dif is not None:
            out["time_to_cross"] = wall**2 / (6 * dif)
            text.append(
                f"hydrogen crosses it in {fmt_sig(out['time_to_cross'] / 31557600, 3)} years"
            )
        if p.get("area") is not None:
            out["loss_a_year"] = flux * need(p, "area", "area") * 2.01588e-3 * 31557600
    risky = []
    if p.get("Rm") is not None and need(p, "Rm", "pressure") > 950e6:
        risky.append("strength above 950 MPa")
    if p.get("HRC") is not None and need(p, "HRC", None) > 22:
        risky.append("hardness above 22 HRC")
    if p.get("Rm") is not None or p.get("HRC") is not None:
        out["steel_accepted"] = not risky
        text.append(
            "steel within the usual limits"
            if not risky
            else "steel NOT suitable: " + ", ".join(risky)
        )
        if risky:
            ctx.warn("Hard steels crack in hydrogen below their strength, without warning.")
    if p.get("cycles") is not None and need(p, "cycles", None) > 1000:
        ctx.warn(
            "Many cycles of pressure: cracks grow ten times faster or more in hydrogen. Fatigue data measured in "
            "hydrogen (ASME B31.12, KD-10) are needed."
        )
    if t > 473:
        ctx.warn(
            "Above 200 C hydrogen also attacks the carbon of the steel: Nelson curves of API 941."
        )
    if not out:
        raise _bad("Give thickness (permeation), Rm or HRC (choice of the steel).")
    _set(
        ctx,
        out,
        {"fugacity": "Pa", "flux": "mol/(m2*s)", "time_to_cross": "s", "loss_a_year": "kg"},
    )
    ctx.formula = (
        "J = permeability sqrt(f)/t, f = p exp(b p/(R T)), b = 15.84 cm3/mol; time L^2/(6 D); permeability "
        "1.2e-4 exp(-59.8 kJ/(R T)) for 300-series steels"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "p is a gauge pressure. Prefer annealed 316L or aluminium 6061; welds and cold-worked zones are the weak "
        "points. A vessel for hydrogen is a certified part."
    )
    return out


# ------------------------------------------------------------------ turbocharger, ignition, starting


@op(
    "turbocharger",
    (
        "power",
        "bsfc",
        "lambda",
        "afr",
        "displacement",
        "n",
        "strokes",
        "ve",
        "T_in",
        "p_in",
        "eta_compressor",
        "eta_turbine",
        "eta_mechanical",
        "T_charge",
        "intercooler",
        "coolant",
        "intercooler_drop",
        "T_exhaust",
        "p_exhaust_back",
    ),
)
def _turbo(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pw = need(p, "power", "power")
    fuel = pw * number(p, "bsfc", None, 280.0) / 3.6e9  # g/kWh to kg/s
    air = fuel * number(p, "afr", None, 14.7) * number(p, "lambda", None, 0.85)
    vd, n = need(p, "displacement", "volume"), need(p, "n", "angular_velocity") / (2 * math.pi)
    turns = _count(p, "strokes", 4) / 2
    swept = vd * n / turns * number(p, "ve", None, 0.9)
    t1, p0 = temperature(p, "T_in", need=False) or 298.15, number(p, "p_in", "pressure", 99000.0)
    ec, et, em = (
        share(p, "eta_compressor", 0.72),
        share(p, "eta_turbine", 0.68),
        share(p, "eta_mechanical", 0.97),
    )
    effect, cool = (
        (share(p, "intercooler", 0.7) if p.get("intercooler") != 0 else 0.0),
        temperature(p, "coolant", need=False) or t1,
    )
    lost = _opt(p, "intercooler_drop", "pressure", 7000.0 if effect else 0.0)
    ratio, charge = 1.5, t1
    for _ in range(200):
        t2 = t1 * (1 + (ratio ** (0.4 / 1.4) - 1) / ec)
        charge = t2 - effect * (t2 - cool)
        need_p = air * 287.05 * charge / swept
        new = (need_p + lost) / p0
        if new <= 1:
            raise _bad(
                "This power needs no turbocharger: the engine breathes enough air by itself."
            )
        if new > 5:
            raise _bad("A pressure ratio above 5 is needed: a larger engine or more speed.")
        if abs(new - ratio) < 1e-12:
            break
        ratio = new
    t2 = t1 * (1 + (ratio ** (0.4 / 1.4) - 1) / ec)
    charge = t2 - effect * (t2 - cool)
    work = air * 1005 * (t2 - t1)
    t3, gas = temperature(p, "T_exhaust", need=False) or 1173.15, air + fuel
    back = number(p, "p_exhaust_back", "pressure", 105000.0)
    drop = work / em / (gas * 1150)
    inner = 1 - drop / (et * t3)
    if inner <= 0:
        raise _bad("The exhaust gas cannot give this work: hotter gas or better efficiencies.")
    expansion = inner ** (-1.33 / 0.33)
    corrected = air * math.sqrt(t1 / 288.15) / (p0 / 101325)
    boost = ratio * p0 - lost - 101325
    out: dict[str, Any] = {
        "pressure_ratio": ratio,
        "boost": boost,
        "air_flow": air,
        "corrected_flow": corrected,
        "T_compressor_out": t2 - 273.15,
        "T_charge": charge - 273.15,
        "compressor_power": work,
        "turbine_expansion": expansion,
        "p_before_turbine": expansion * back,
        "fuel_flow": fuel,
        "intercooler_heat": air * 1005 * (t2 - charge),
        "ok": True,
    }
    if out["p_before_turbine"] > ratio * p0 * 1.5:
        ctx.warn("The exhaust pressure is far above the boost: a larger turbine.")
    if t2 > 423:
        ctx.warn(
            "Air above 150 C after the compressor: an intercooler, less boost or a better wheel."
        )
    if boost > 0.8e5:
        ctx.warn(
            "Above 0.8 bar of boost the usual engine needs a lower compression ratio, stronger pistons, rods and "
            "head gasket."
        )
    out.pop("ok")
    _set(
        ctx,
        out,
        {
            "boost p_before_turbine": "Pa",
            "air_flow corrected_flow fuel_flow": "kg/s",
            "T_compressor_out T_charge": "C",
            "compressor_power intercooler_heat": "W",
        },
    )
    ctx.formula = (
        "air = P bsfc AFR lambda; p = m R T/(VE V n/2); T2 = T1 (1 + (PR^0.286 - 1)/eta); turbine: m cp T3 "
        "eta (1 - PRt^-0.248) = compressor work/eta_m"
    )
    ctx.formatted = (
        f"Boost of {fmt_sig(boost / 1e5, 3)} bar (ratio {fmt_sig(ratio, 3)}), {fmt_sig(air * 3600, 4)} kg/h of air: "
        f"find the wheel at {fmt_sig(corrected, 3)} "
        f"kg/s corrected; air at {fmt_sig(charge - 273.15, 3)} C in the engine."
    )
    ctx.warn(
        "Put ratio and corrected flow on the map of the maker, right of the surge line also at half speed. Check "
        "knock_margin and cylinder_head with the new pressure."
    )
    return out


@op(
    "engine_starting",
    (
        "kind",
        "L",
        "R",
        "voltage",
        "dwell",
        "I_max",
        "gap",
        "p",
        "T",
        "efficiency",
        "n",
        "cylinders",
        "strokes",
        "displacement",
        "fmep",
        "R_battery",
        "R_cable",
        "torque",
    ),
)
def _starting(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    volts = number(p, "voltage", "voltage", 12.5)
    out: dict[str, Any] = {}
    if choice(p, "kind", ("ignition", "starter")) == "ignition":
        ind, r = need(p, "L", "inductance"), need(p, "R", "electrical_resistance")
        top = volts / r
        if p.get("dwell") is not None:
            wait = need(p, "dwell", "time")
        else:
            aim = need(p, "I_max", "current")
            if aim >= top:
                raise _bad(f"This coil draws at most {top:.4g} A at this voltage.")
            wait = -ind / r * math.log(1 - aim / top)
        amps = top * (1 - math.exp(-r * wait / ind))
        out = {"dwell": wait, "current": amps, "energy": ind * amps**2 / 2}
        text = [
            f"{fmt_sig(amps, 3)} A after {fmt_sig(wait * 1e3, 3)} ms: {fmt_sig(out['energy'] * 1e3, 3)} mJ in the coil"
        ]
        if p.get("gap") is not None:
            # air between round electrodes: kV with the gap in cm and the density relative to 293 K and 1 atm
            thick = (
                need(p, "gap", "length")
                * 100
                * (need(p, "p", "pressure") / 101325)
                * 293
                / (temperature(p, "T") or 0.0)
            )
            out["breakdown_voltage"] = (24.22 * thick + 6.08 * math.sqrt(thick)) * 1e3
            text.append(f"the spark needs about {fmt_sig(out['breakdown_voltage'] / 1e3, 3)} kV")
            if out["breakdown_voltage"] > 30e3:
                ctx.warn("More than 30 kV: a smaller gap or a stronger coil.")
        if p.get("n") is not None:
            sparks = (
                need(p, "n", "angular_velocity")
                / (2 * math.pi)
                / (_count(p, "strokes", 4) / 2)
                * _count(p, "cylinders", 1)
            )
            out |= {"spark_period": 1 / sparks, "dwell_share": wait * sparks}
            if wait * sparks > 0.8:
                ctx.warn(
                    "No time to charge the coil at this speed: a coil for each cylinder, or a faster one."
                )
        if out["energy"] < 0.03:
            ctx.warn("Less than 30 mJ: weak for lean mixtures, turbo engines and cold starts.")
        _set(
            ctx,
            out,
            {"dwell spark_period": "s", "current": "A", "energy": "J", "breakdown_voltage": "V"},
        )
        ctx.formula = (
            "I = V/R (1 - exp(-R t/L)); E = L I^2/2; breakdown 24.22 pd + 6.08 sqrt(pd) kV, pd in cm of air "
            "at 1 atm and 293 K"
        )
        ctx.warn(
            "Hot electrodes and fuel lower the voltage of a running engine by a third. High voltage: do not touch."
        )
    else:
        w = need(p, "n", "angular_velocity")
        if p.get("torque") is not None:
            torque = need(p, "torque", "torque")
        else:
            drag = number(p, "fmep", "pressure", 250e3)
            torque = (
                drag
                * need(p, "displacement", "volume")
                / (2 * math.pi * _count(p, "strokes", 4) / 2)
            )
            if p.get("fmep") is None:
                ctx.warn("Drag of 2.5 bar assumed: cold oil at -20 C can double it.")
        shaft = torque * w
        electric = shaft / share(p, "efficiency", 0.5)
        ohm = need(p, "R_battery", "electrical_resistance") + _opt(
            p, "R_cable", "electrical_resistance", 0.002
        )
        most = volts**2 / (4 * ohm)
        out = {
            "torque": torque,
            "mechanical_power": shaft,
            "electric_power": electric,
            "largest_power": most,
            "ok": electric < 0.8 * most,
        }
        text = [f"{fmt_sig(torque, 3)} N m, {fmt_sig(shaft, 3)} W on the crankshaft"]
        if electric < most:
            amps = (volts - math.sqrt(volts**2 - 4 * ohm * electric)) / (2 * ohm)
            out |= {"current": amps, "terminal_voltage": volts - ohm * amps}
            text.append(f"{fmt_sig(amps, 3)} A at {fmt_sig(volts - ohm * amps, 3)} V")
            if volts - ohm * amps < 0.75 * volts:
                ctx.warn(
                    "The voltage drops too much: ignition and injection may fail. A larger battery, thicker cables."
                )
        else:
            text.append("the battery cannot turn it")
        _set(
            ctx,
            out,
            {
                "torque": "N*m",
                "mechanical_power electric_power largest_power": "W",
                "current": "A",
                "terminal_voltage": "V",
            },
        )
        ctx.formula = "T = fmep V/(4 pi) (four strokes); P = T w/eff = I (V0 - R I)"
        ctx.warn(
            "Mean torque: a single cylinder needs 2 to 3 times more to pass its first compression, or a "
            "decompressor. Turn at least 80 to 100 rpm, small engines 300 and more."
        )
    ctx.formatted = sentence(text)
    return out


# ------------------------------------------------------------------ compressed air and vacuum


@op(
    "compressed_air",
    (
        "kind",
        "users",
        "p",
        "leaks",
        "duty",
        "tank_drop",
        "starts_per_hour",
        "pipe_length",
        "pipe_d",
        "efficiency",
        "tank",
        "p_start",
        "volume",
        "vacuum",
        "pump_flow",
        "leak",
        "pump_limit",
    ),
)
def _compressed(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    atm = 101325.0
    out: dict[str, Any]
    if choice(p, "kind", ("plant", "vacuum"), "plant") == "vacuum":
        vol, speed = need(p, "volume", "volume"), need(p, "pump_flow", "flow_rate")
        goal = need(p, "vacuum", "pressure")  # below the atmosphere
        end = atm * (1 - share(p, "pump_limit", 0.9))
        lost = _opt(p, "leak", "flow_rate", 0.0)  # free air
        floor = end + lost * atm / speed
        target = atm - goal
        if target <= 0:
            raise _bad("params.vacuum is the depression, below 1 atm: 60000 for 60 % of vacuum.")
        out = {"vacuum_reached": atm - floor, "ok": target > floor}
        if target <= floor:
            text = f"It never gets there: at most {fmt_sig((atm - floor) / 1e3, 3)} kPa of vacuum"
            ctx.warn("Too much leakage: a larger ejector, softer cups or a smooth part.")
        else:
            out["time"] = vol / speed * math.log((atm - floor) / (target - floor))
            text = f"{fmt_sig(goal / 1e3, 3)} kPa of vacuum in {fmt_sig(out['time'] * 1e3, 3)} ms"
        _set(ctx, out, {"vacuum_reached": "Pa", "time": "s"})
        ctx.formula = "t = V/S ln((p0 - pe)/(p - pe)), pe = limit of the pump + leak p0/S"
        ctx.formatted = text + "."
        ctx.warn(
            "pump_flow is the suction of the pump or ejector near the atmosphere; an ejector slows down as the "
            "vacuum grows: 1.5 to 2 times the time."
        )
        return out
    gauge = need(p, "p", "pressure")
    rows = p.get("users")
    example = '{"p": [6, "bar"], "users": [[0.0012, 20], [0.0004, 60]]}'
    if (
        not isinstance(rows, list)
        or not rows
        or any(not isinstance(r, list) or len(r) != 2 for r in rows)
    ):
        raise _bad(
            "params.users: rows [free air of a cycle in m3, cycles a minute], as given by pneumatic_cylinder.",
            example,
        )
    used = (
        math.fsum(
            need({"users": a}, "users", None) * need({"users": b}, "users", None) for a, b in rows
        )
        / 60
    )
    real = used * (1 + _opt(p, "leaks", None, 0.15))
    fad = real / share(p, "duty", 0.7)
    stages = 1 if gauge <= 10e5 else 2
    n = 1.3
    ratio = ((gauge + atm) / atm) ** (1 / stages)
    ideal = stages * n / (n - 1) * atm * fad * (ratio ** ((n - 1) / n) - 1)
    power = ideal / share(p, "efficiency", 0.65)
    swing = number(p, "tank_drop", "pressure", 1e5)
    starts = number(p, "starts_per_hour", None, 10.0)
    load = real / fad
    tank = fad * load * (1 - load) * (3600 / starts) * atm / swing
    out = {
        "air_used": used,
        "compressor_flow": fad,
        "power": power,
        "tank": tank,
        "energy_per_m3": power / fad,
    }
    text = [
        f"compressor of {fmt_sig(fad * 6e4, 4)} L/min of free air, about "
        f"{fmt_sig(power / 1e3, 3)} kW",
        f"tank of {fmt_sig(tank * 1e3, 3)} L",
    ]
    if p.get("tank") is not None:
        size, begin = need(p, "tank", "volume"), _opt(p, "p_start", "pressure", 0.0)
        out["fill_time"] = size * (gauge - begin) / atm / fad
        text.append(f"it fills in {fmt_sig(out['fill_time'], 3)} s")
    if p.get("pipe_length") is not None:
        length = need(p, "pipe_length", "length")
        # q in L/s of free air, d in mm, p absolute in bar (Atlas Copco): dp in bar
        absolute = (gauge + atm) / 1e5

        def fall(d: float) -> float:
            return 450 * (fad * 1e3) ** 1.85 * length / ((d * 1e3) ** 5 * absolute) * 1e5

        need_d = 1e-3 * (450 * (fad * 1e3) ** 1.85 * length / (0.1 * absolute)) ** 0.2
        out["pipe_needed"] = need_d
        text.append(f"pipe of at least {fmt_sig(need_d * 1e3, 3)} mm for 0.1 bar of loss")
        if p.get("pipe_d") is not None:
            out["pipe_drop"] = fall(need(p, "pipe_d", "length"))
    _set(
        ctx,
        out,
        {
            "air_used compressor_flow": "m3/s",
            "power": "W",
            "tank": "m3",
            "energy_per_m3": "J/m3",
            "fill_time": "s",
            "pipe_needed": "m",
            "pipe_drop": "Pa",
        },
    )
    ctx.formula = (
        "flow = sum(air x cycles)(1 + leaks)/duty; tank = Q x (1 - x) T patm/dp; P = polytropic work (n = "
        "1.3)/eff; dp = 450 Q^1.85 L/(d^5 p)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Air is the dearest energy of a workshop: one bar less saves about 7 %, and leaks work also at night. A "
        "tank under pressure needs its safety valve and its checks."
    )
    return out
