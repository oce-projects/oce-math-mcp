"""eng_calc: machines and processes (D209): compressors by stages, laws of fans, water turbines, fluid couplings,
piston pumps, grinding, forging, gear cutting, broaching, control charts, acceptance sampling, steam cycles with reheat.
"""

from __future__ import annotations

import math
from functools import cache
from typing import Any

import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr
from scipy.stats import binom, hypergeom

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, need
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_steam import sat_p, solve_T, state_pT

_G = 9.80665


def _say(ok: bool) -> str:
    return "good" if ok else "NOT good"


@op(
    "compressor_stages",
    (
        "flow",
        "p1",
        "p2",
        "T1",
        "T_max",
        "stages",
        "n_poly",
        "clearance",
        "speed",
        "efficiency",
        "T_cooled",
        "R",
        "kappa",
    ),
)
def _stages(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    one, two = need(p, "p1", "pressure"), need(p, "p2", "pressure")
    if two <= one:
        raise _bad("params: p2 above p1, both absolute.")
    start = celsius(p, "T1", 20.0) + 273.15
    cool = celsius(p, "T_cooled", start - 273.15) + 273.15
    n, gas = number(p, "n_poly", None, 1.35), number(p, "R", None, 287.05)
    kappa = number(p, "kappa", None, 1.4)
    if not 1 < n < 1.7:
        raise _bad("params.n_poly: 1.2 to 1.45, 1.35 for air cooled cylinders.")
    top = celsius(p, "T_max", 180.0) + 273.15
    power = (n - 1) / n
    if p.get("stages") is not None:
        z = _count(p, "stages", 12)
    else:
        z = next(
            (
                k
                for k in range(1, 13)
                if max(start, cool) * (two / one) ** (power / k) <= top + 1e-9
            ),
            12,
        )
    ratio = (two / one) ** (1 / z)
    flow = need(p, "flow", "flow_rate")  # drawn in, at p1 and T1
    mass = one * flow / (gas * start)
    dead = share(p, "clearance", 0.06)
    fill = 1 - dead * (ratio ** (1 / n) - 1)
    if fill <= 0.3:
        raise _bad("With this clearance the cylinder draws almost nothing: more stages.")
    works, rows = 0.0, []
    for k in range(z):
        t_in, p_in = (start if k == 0 else cool), one * ratio**k
        w = gas * t_in / power * (ratio**power - 1)
        works += w
        rows.append(
            {
                "p_in": p_in,
                "T_out_C": t_in * ratio**power - 273.15,
                "power": w * mass,
                "volume_flow": mass * gas * t_in / p_in,
            }
        )
    eta = share(p, "efficiency", 0.85)
    iso = gas * start * math.log(two / one)
    hottest = max(r["T_out_C"] for r in rows)
    cp = gas * kappa / (kappa - 1)
    out: dict[str, Any] = {
        "stages": z,
        "ratio": ratio,
        "T_out": hottest,
        "filling": fill,
        "power_shaft": works * mass / eta,
        "power_isothermal": iso * mass,
        "efficiency_isothermal": iso / works * eta,
        "mass_flow": mass,
        "heat_between": mass * cp * sum(r["T_out_C"] + 273.15 - cool for r in rows),
        "rows": rows,
        "ok": hottest <= top - 273.15 + 1e-6,
    }
    words = [
        f"{z} stages of {fmt_sig(ratio, 3)}: {fmt_sig(out['power_shaft'] / 1e3, 4)} kW, air at "
        f"{fmt_sig(hottest, 4)} C: {_say(out['ok'])}",
        f"the cylinder draws {fmt_sig(100 * fill, 3)} % of its volume, "
        f"{fmt_sig(100 * out['efficiency_isothermal'], 3)} % of the ideal at one temperature",
    ]
    if p.get("speed") is not None:
        turns = need(p, "speed", "angular_velocity") / (2 * math.pi)
        out["displacement"] = flow / (fill * turns)
        words.append(f"first stage of {fmt_sig(out['displacement'] * 1e6, 4)} cm3 a turn")
    _set(
        ctx,
        out,
        {
            "T_out": "degC",
            "power_shaft power_isothermal heat_between": "W",
            "mass_flow": "kg/s",
            "displacement": "m3",
        },
    )
    ctx.formula = "r = (p2/p1)^(1/z); w = R T n/(n - 1) (r^((n - 1)/n) - 1) each; filling 1 - clearance (r^(1/n) - 1)"
    ctx.formatted = sentence(words)
    ctx.warn(
        "flow drawn in at p1 and T1; pressures absolute. rows: pressures in Pa, power in W, volume in m3/s. "
        "Oil in the air burns above about 200 C: 160 to 180 C "
        "is the usual limit. Screw compressors take a ratio of 10 or more in one stage because oil cools "
        "them: n_poly 1.05 to 1.1."
    )
    return out


@op(
    "fan_laws",
    ("flow", "pressure", "n", "density", "D", "power", "n2", "D2", "density2", "efficiency"),
)
def _fan(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q, dp, w = (
        need(p, "flow", "flow_rate"),
        need(p, "pressure", "pressure"),
        need(p, "n", "angular_velocity"),
    )
    rho = _opt(p, "density", "density", 1.2)
    sigma = 2 * math.sqrt(math.pi) * w / (2 * math.pi) * math.sqrt(q) / (2 * dp / rho) ** 0.75
    kinds = (
        (0.2, "centrifugal, narrow, blades back"),
        (0.45, "centrifugal, blades back"),
        (0.75, "centrifugal wide, or blades forward"),
        (1.1, "mixed flow"),
        (9e9, "axial"),
    )
    kind = next(name for top, name in kinds if sigma < top)
    eta = share(p, "efficiency", 0.65)
    shaft = need(p, "power", "power") if p.get("power") is not None else q * dp / eta
    out: dict[str, Any] = {
        "speed_number": sigma,
        "type": kind,
        "power": shaft,
        "air_power": q * dp,
        "efficiency": q * dp / shaft,
    }
    words = [f"speed number {fmt_sig(sigma, 3)}: {kind}; {fmt_sig(shaft, 4)} W on the shaft"]
    if p.get("D") is not None:
        d = need(p, "D", "length")
        tip = w * d / 2
        out |= {
            "tip_speed": tip,
            "pressure_number": dp / (rho * tip**2 / 2),
            "flow_number": q / (math.pi / 4 * d * d * tip),
        }
        words.append(f"blades at {fmt_sig(tip, 3)} m/s")
    changed = [k for k in ("n2", "D2", "density2") if p.get(k) is not None]
    if changed:
        a = need(p, "n2", "angular_velocity") / w if p.get("n2") is not None else 1.0
        b = need(p, "D2", "length") / need(p, "D", "length") if p.get("D2") is not None else 1.0
        c = need(p, "density2", "density") / rho if p.get("density2") is not None else 1.0
        out |= {
            "flow_2": q * a * b**3,
            "pressure_2": dp * a**2 * b**2 * c,
            "power_2": shaft * a**3 * b**5 * c,
            "noise_change_dB": 50 * math.log10(a) + 70 * math.log10(b) + 20 * math.log10(c),
        }
        words.append(
            f"changed: {fmt_sig(out['flow_2'], 4)} m3/s, {fmt_sig(out['pressure_2'], 4)} Pa, "
            f"{fmt_sig(out['power_2'], 4)} W, {fmt_sig(out['noise_change_dB'], 3)} dB"
        )
    _set(
        ctx,
        out,
        {
            "power air_power power_2": "W",
            "tip_speed": "m/s",
            "flow_2": "m3/s",
            "pressure_2": "Pa",
            "noise_change_dB": "dB",
        },
    )
    ctx.formula = (
        "Q ~ n D^3, dp ~ rho n^2 D^2, P ~ rho n^3 D^5; speed number 2 sqrt(pi) n sqrt(Q)/(2 dp/rho)^0.75; "
        "noise 50 log n + 70 log D"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "The laws hold for the same fan, or one of the same shape, at the same point of its curve: on a duct "
        "whose loss goes with the square of the flow that is so. "
        "20 % more speed asks 73 % more power: look at the motor and at the largest speed of the wheel."
    )
    return out


@op("water_turbine", ("head", "flow", "n", "efficiency", "jets", "altitude", "T", "suction_head"))
def _turbine(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    h, q = need(p, "head", "length"), need(p, "flow", "flow_rate")
    w = need(p, "n", "angular_velocity")
    rpm = w * 30 / math.pi
    eta = share(p, "efficiency", 0.88)
    power = 998.0 * _G * q * h * eta
    nq = rpm * math.sqrt(q) / h**0.75
    jets = (
        _count(p, "jets", 6)
        if p.get("jets") is not None
        else max(1, min(6, math.ceil((nq / 10) ** 2 - 1e-9)))
    )
    kind = (
        "Pelton"
        if nq / math.sqrt(jets) <= 11 and nq < 30
        else "Francis"
        if nq <= 115
        else "Kaplan or propeller"
    )
    out: dict[str, Any] = {"power": power, "specific_speed": nq, "type": kind}
    words = [f"{fmt_sig(power / 1e3, 4)} kW, specific speed {fmt_sig(nq, 3)}: {kind}"]
    fine = True
    if kind == "Pelton":
        c = 0.97 * math.sqrt(2 * _G * h)
        u = 0.47 * math.sqrt(2 * _G * h)
        wheel = 2 * u / w
        jet = math.sqrt(4 * q / (jets * math.pi * c))
        ratio = wheel / jet
        fine = ratio >= 8
        out |= {
            "jets": jets,
            "jet_d": jet,
            "wheel_d": wheel,
            "jet_speed": c,
            "ratio": ratio,
            "buckets": math.ceil(0.5 * ratio + 15),
            "bucket_width": 3.1 * jet,
        }
        words.append(
            f"{jets} jets of {fmt_sig(jet * 1e3, 3)} mm at {fmt_sig(c, 3)} m/s on a wheel of "
            f"{fmt_sig(wheel * 1e3, 4)} mm with {out['buckets']} buckets: "
            + ("good" if fine else "wheel too small for the jet, more jets or a lower speed")
        )
    else:
        # usual sizes by statistics of built machines
        speed = (
            (0.31 + 2.5e-3 * 3.65 * nq * 0.86)
            if kind == "Francis"
            else (0.79 + 1.61e-3 * 3.65 * nq * 0.86)
        )
        wheel = 2 * speed * math.sqrt(2 * _G * h) / w
        thoma = (
            7.54e-5 * (3.65 * nq * 0.86) ** 1.41
            if kind == "Francis"
            else 6.4e-5 * (3.65 * nq * 0.86) ** 1.46
        )
        air = 101_325 * (1 - 2.2558e-5 * _opt(p, "altitude", "length", 0.0)) ** 5.2559
        boil = sat_p_of(celsius(p, "T", 15.0))
        most = (air - boil) / (998 * _G) - thoma * h
        out |= {"wheel_d": wheel, "thoma": thoma, "suction_head_max": most}
        words.append(
            f"wheel near {fmt_sig(wheel * 1e3, 3)} mm; its outlet at most {fmt_sig(most, 3)} m above the tail water"
            + (" (that is below it)" if most < 0 else "")
        )
        if p.get("suction_head") is not None:
            fine = need(p, "suction_head", "length", positive=False) <= most
            words.append("no cavitation" if fine else "it CAVITATES")
    out["runaway_speed"] = w * {"Pelton": 1.8, "Francis": 1.9}.get(kind, 2.6)
    out["ok"] = fine
    _set(
        ctx,
        out,
        {
            "power": "W",
            "jet_d wheel_d bucket_width suction_head_max": "m",
            "jet_speed": "m/s",
            "runaway_speed": "rad/s",
        },
    )
    ctx.formula = (
        "P = rho g Q H eta; nq = n sqrt(Q)/H^0.75; Pelton: c = 0.97 sqrt(2 g H), u = 0.47 sqrt(2 g H); "
        "suction = (pa - pv)/(rho g) - sigma H"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "First choice of the type and of the sizes; the wheel of a Francis or Kaplan is from statistics of "
        "built machines (de Siervo and de Leva), within 10 to 15 %. head is net, "
        "after the pipe. Without load it runs away: pipe, generator and wheel must bear runaway_speed. "
        "Closing fast makes a water hammer."
    )
    return out


def sat_p_of(t: float) -> float:
    from .eng_steam import psat

    return psat(t + 273.15) * 1e6


@op(
    "fluid_coupling",
    ("power", "n1", "slip", "D", "k_torque", "density", "start_ratio", "J", "start_load"),
)
def _coupling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    w = need(p, "n1", "angular_velocity")
    slip = share(p, "slip", 0.03)
    rho = _opt(p, "density", "density", 870.0)
    k = number(
        p, "k_torque", None, 1.7e-3
    )  # at the nominal slip, T = k rho w^2 D^5 with w in rad/s
    torque = need(p, "power", "power") / w
    d = need(p, "D", "length") if p.get("D") is not None else (torque / (k * rho * w * w)) ** 0.2
    nominal = k * rho * w * w * d**5
    stall = number(p, "start_ratio", None, 2.0) * nominal
    real = slip * torque / nominal
    heat = torque * w * real
    out: dict[str, Any] = {
        "D": d,
        "torque": torque,
        "slip": real,
        "output_speed": w * (1 - real),
        "efficiency": 1 - real,
        "heat": heat,
        "stall_torque": stall,
        "ok": real <= 0.06,
    }
    words = [
        f"wheel of {fmt_sig(d * 1e3, 4)} mm for {fmt_sig(torque, 4)} N m: slip {fmt_sig(100 * real, 3)} %, "
        f"{fmt_sig(heat, 4)} W of heat: {_say(out['ok'])}",
        f"blocked it gives {fmt_sig(stall, 4)} N m",
    ]
    if p.get("J") is not None:
        spare = stall - _opt(p, "start_load", "torque", 0.0)
        if spare <= 0:
            raise _bad("It does not start this load: larger coupling or start_ratio.")
        j = need(p, "J", "mass_moment")
        time = j * w * (1 - real) / spare
        out |= {
            "start_time": time,
            "start_heat": stall * w * time
            - j * (w * (1 - real)) ** 2 / 2
            - _opt(p, "start_load", "torque", 0.0) * w * (1 - real) * time / 2,
        }
        words.append(
            f"it starts the load in {fmt_sig(time, 3)} s and warms the oil with "
            f"{fmt_sig(out['start_heat'] / 1e3, 4)} kJ"
        )
    _set(
        ctx,
        out,
        {
            "D": "m",
            "torque stall_torque": "N m",
            "output_speed": "rad/s",
            "heat": "W",
            "start_time": "s",
            "start_heat": "J",
        },
    )
    ctx.formula = "T = k rho w1^2 D^5; slip near in proportion to the torque; heat = T (w1 - w2); start J w/(Tstall - Tload)"
    ctx.formatted = sentence(words)
    ctx.warn(
        "k_torque 0.0014 to 0.002 at 3 % of slip for usual wheels filled 75 %: the maker gives it. Torque is "
        "the same on the two sides: only a converter with a fixed wheel "
        "multiplies it. The filling sets the blocked torque. A melting plug at 140 to 160 C saves it when "
        "the load stays blocked."
    )
    return out


@op(
    "piston_pump",
    (
        "cylinders",
        "bore",
        "stroke",
        "n",
        "double_acting",
        "rod_d",
        "rod_ratio",
        "pressure",
        "suction_length",
        "suction_d",
        "suction_height",
        "T",
        "ripple",
    ),
)
def _pump(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    z, bore, stroke = (
        _count(p, "cylinders", 12),
        need(p, "bore", "length"),
        need(p, "stroke", "length"),
    )
    w = need(p, "n", "angular_velocity")
    both = choice(p, "double_acting", ("yes", "no"), "no") == "yes"
    area = math.pi / 4 * bore**2
    back = area - math.pi / 4 * _opt(p, "rod_d", "length", 0.0) ** 2 if both else 0.0
    lam = number(p, "rod_ratio", None, 0.2)  # crank over connecting rod
    r = stroke / 2
    a = np.linspace(0, 2 * math.pi, 7200, endpoint=False)

    def speed(x: np.ndarray) -> np.ndarray:
        return r * w * (np.sin(x) + lam / 2 * np.sin(2 * x) / np.sqrt(1 - (lam * np.sin(x)) ** 2))

    total = np.zeros_like(a)
    for i in range(z):
        v = speed(a + 2 * math.pi * i / z)
        total += np.where(v > 0, v * area, -v * back)
    mean = float(total.mean())
    swing = float((total.max() - total.min()) / mean)
    # water that an air vessel must take in and give back
    store = np.cumsum(total - mean) * (a[1] - a[0]) / w
    extra = float(store.max() - store.min())
    out: dict[str, Any] = {
        "flow": mean,
        "flow_max": float(total.max()),
        "flow_min": float(total.min()),
        "irregularity": swing,
        "vessel_swing": extra,
    }
    words = [
        f"{fmt_sig(mean * 6e4, 4)} l/min, between {fmt_sig(100 * total.min() / mean, 3)} and "
        f"{fmt_sig(100 * total.max() / mean, 3)} % of the mean",
    ]
    fine = True
    if p.get("pressure") is not None:
        press, ripple = need(p, "pressure", "pressure"), share(p, "ripple", 0.03)
        out |= {"power": mean * press / 0.85, "vessel_air": extra / ripple}
        words.append(
            f"{fmt_sig(out['power'] / 1e3, 3)} kW; an air vessel with {fmt_sig(out['vessel_air'] * 1e3, 3)} "
            f"litres of air keeps the pressure within {fmt_sig(100 * ripple, 2)} %"
        )
    if p.get("suction_length") is not None:
        long, d = need(p, "suction_length", "length"), need(p, "suction_d", "length")
        push = np.abs(np.gradient(total, a) * w).max() / (math.pi / 4 * d * d) * long * 998
        left = (
            101_325
            - sat_p_of(celsius(p, "T", 20.0))
            - 998 * _G * _opt(p, "suction_height", "length", 0.0)
            - push
            - 2e4
        )
        out |= {"suction_acceleration": float(push), "suction_margin": float(left)}
        fine = left > 0
        words.append(
            f"the water of the suction pipe asks {fmt_sig(push / 1e3, 3)} kPa to follow: "
            + (
                "good"
                if fine
                else "it BREAKS off and hammers, a vessel on the suction or a wider pipe"
            )
        )
    out["ok"] = bool(fine)
    _set(
        ctx,
        out,
        {
            "flow flow_max flow_min": "m3/s",
            "vessel_swing vessel_air": "m3",
            "power": "W",
            "suction_acceleration suction_margin": "Pa",
        },
    )
    ctx.formula = (
        "flow = sum of A r w (sin a + l/2 sin 2a) of the pistons that push; vessel = swing of the volume/ripple; "
        "suction rho L (dQ/dt)/A"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Three cylinders are far smoother than two or four. Without losses of valves: 90 to 97 % of this "
        "flow. rod_ratio crank over connecting rod, 0.2 usual. "
        "vessel_air at the mean pressure. 20 kPa kept for the valve of the suction."
    )
    return out


# ------------------------------------------------------------------ processes


@op(
    "grinding",
    (
        "type",
        "wheel_d",
        "wheel_b",
        "wheel_n",
        "work_d",
        "work_length",
        "work_v",
        "feed",
        "depth",
        "stock",
        "specific_energy",
        "sparkout",
        "efficiency",
    ),
)
def _grind(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "type", ("surface", "cylindrical", "plunge"), "surface")
    wheel, wide, w = (
        need(p, "wheel_d", "length"),
        need(p, "wheel_b", "length"),
        need(p, "wheel_n", "angular_velocity"),
    )
    vs, vw, depth = w * wheel / 2, need(p, "work_v", "velocity"), need(p, "depth", "length")
    long, stock = need(p, "work_length", "length"), need(p, "stock", "length")
    energy = number(p, "specific_energy", None, 40e9)  # J/m3 = N/m2
    spark = number(p, "sparkout", None, 4.0)
    if kind == "surface":
        feed = _opt(p, "feed", "length", wide / 3)
        removal = depth * feed * vw
        equal = wheel
        passes = math.ceil(stock / depth - 1e-9) + spark
        width = need(p, "work_d", "length")  # width of the piece
        time = passes * math.ceil((width + wide) / feed) * (long + wheel / 2) / vw
    else:
        d = need(p, "work_d", "length")
        equal = wheel * d / (wheel + d)
        turn = math.pi * d / vw
        if kind == "cylindrical":
            feed = _opt(p, "feed", "length", wide / 3)
            removal = depth * feed * vw
            time = (math.ceil(stock / 2 / depth - 1e-9) + spark) * (long + wide / 2) / feed * turn
        else:
            feed = long
            removal = depth * long * vw
            time = (stock / 2 / depth + 10) * turn
    power = removal * energy
    force = power / vs
    contact = math.sqrt(depth * equal)
    out: dict[str, Any] = {
        "wheel_speed": vs,
        "removal_rate": removal,
        "removal_per_width": removal / (feed if kind != "plunge" else long),
        "power": power,
        "motor_power": power / share(p, "efficiency", 0.75),
        "force_tangent": force,
        "force_normal": 2.5 * force,
        "contact_length": contact,
        "heat_flux": 0.6 * power / (contact * feed),
        "time": time,
        "speed_ratio": vs / vw,
        "ok": vs <= 35.5 and 40 <= vs / vw <= 180,
    }
    words = [
        f"wheel at {fmt_sig(vs, 3)} m/s, {fmt_sig(vs / vw, 3)} times the piece: {_say(out['ok'])}",
        f"{fmt_sig(removal * 1e9, 3)} mm3/s, {fmt_sig(power, 3)} W, {fmt_sig(force, 3)} N along and about "
        f"{fmt_sig(2.5 * force, 3)} N against the piece",
        f"{fmt_sig(time / 60, 3)} min",
    ]
    _set(
        ctx,
        out,
        {
            "wheel_speed": "m/s",
            "removal_rate": "m3/s",
            "removal_per_width": "m2/s",
            "power motor_power": "W",
            "force_tangent force_normal": "N",
            "contact_length": "m",
            "heat_flux": "W/m2",
            "time": "s",
        },
    )
    ctx.formula = (
        "Q = depth feed vw; P = energy Q; Ft = P/vs, Fn near 2.5 Ft; "
        "contact sqrt(depth De), De = ds dw/(ds + dw) on a cylinder"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "specific_energy 20 to 60 J/mm3 for steel (here 40), more for fine passes. Never above the speed "
        "written on the wheel, often 35 m/s; ring test, guards, goggles. Much heat "
        "flux without coolant burns and softens the steel. stock on the diameter for cylinders; for a flat "
        "piece work_d is its width."
    )
    return out


@op(
    "forging",
    (
        "d",
        "h",
        "b",
        "h_end",
        "flow_stress",
        "friction",
        "type",
        "projected_area",
        "shape_factor",
        "ram_mass",
        "efficiency",
        "speed",
    ),
)
def _forge(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "type", ("upset", "strip", "die"), "upset")
    stress, mu = need(p, "flow_stress", "pressure"), number(p, "friction", None, 0.25)
    out: dict[str, Any] = {}
    if kind == "die":
        area = need(p, "projected_area", "area")
        force = number(p, "shape_factor", None, 6.0) * stress * area
        out |= {"force": force}
        words = [f"press of {fmt_sig(force / 1e6, 4)} MN"]
        ctx.formula = "F = K stress A, K 3 to 5 simple shapes, 5 to 8 with flash, 8 to 12 thin ribs"
    else:
        start, end = need(p, "h", "length"), need(p, "h_end", "length")
        if end >= start:
            raise _bad("params.h_end is below h.")
        d = need(p, "d", "length") if kind == "upset" else need(p, "b", "length")

        def push(h: float) -> float:
            if kind == "upset":
                now = d * math.sqrt(start / h)
                return stress * math.pi / 4 * now**2 * (1 + mu * now / (3 * h))
            now = d * start / h  # wide strip a metre long, it spreads to the two sides
            return stress * 1.1547 * now * (1 + mu * now / (4 * h))

        force = push(end)
        work = quad(push, end, start)[0]
        out |= {
            "force": force,
            "work": work,
            "size_end": d * math.sqrt(start / end) if kind == "upset" else d * start / end,
            "strain": math.log(start / end),
            "slenderness": start / d,
            "ok": kind == "strip" or start / d <= 2.5,
        }
        unit = "MN" if kind == "upset" else "MN for a metre"
        words = [
            f"{fmt_sig(force / 1e6, 4)} {unit} at the end, {fmt_sig(work / 1e3, 4)} kJ, it grows to "
            f"{fmt_sig(out['size_end'] * 1e3, 4)} mm"
        ]
        if not out["ok"]:
            words.append("taller than 2.5 diameters: it BENDS instead of swelling")
        if p.get("ram_mass") is not None:
            v, eta = need(p, "speed", "velocity"), share(p, "efficiency", 0.7)
            blow = need(p, "ram_mass", "mass") * v * v / 2 * eta
            out |= {"blow_energy": blow, "blows": math.ceil(work / blow - 1e-9)}
            words.append(f"{out['blows']} blows of the hammer")
        ctx.formula = "F = s A (1 + mu d/(3 h)), A = A0 h0/h; a strip 1.155 s b (1 + mu b/(4 h)); work = integral of F dh"
    _set(
        ctx,
        out,
        {"force": "N" if kind != "strip" else "N/m", "work blow_energy": "J", "size_end": "m"},
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "flow_stress at the temperature and speed of the blow: carbon steel at 1,100 C about 60 to 90 MPa in "
        "a press, 100 to 150 under a hammer. friction 0.2 to 0.3 with "
        "graphite, 0.5 dry and hot. strip: values for a metre of length. The piece cools while it is worked."
    )
    return out


@op(
    "gear_cutting",
    (
        "process",
        "m",
        "z",
        "b",
        "helix_deg",
        "hob_d",
        "starts",
        "v",
        "feed",
        "passes",
        "approach",
        "teeth_cut",
        "pitch",
        "rise",
        "length",
        "specific_force",
    ),
)
def _gears(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "process", ("hobbing", "shaping", "broaching"), "hobbing")
    v = need(p, "v", "velocity")
    out: dict[str, Any] = {}
    if kind == "broaching":
        pitch, rise, long = (
            need(p, "pitch", "length"),
            need(p, "rise", "length"),
            need(p, "length", "length"),
        )
        teeth = _count(p, "teeth_cut", 500)
        wide = need(p, "b", "length")
        inside = math.ceil(long / pitch)
        kc = number(p, "specific_force", "pressure", 4e9)
        force = inside * wide * rise * kc
        run = teeth * pitch + long
        chip = long * rise
        out |= {
            "depth": teeth * rise,
            "teeth_inside": inside,
            "force": force,
            "power": force * v,
            "stroke": run,
            "time": run / v,
            "chip_room": 3.5 * chip,
            "pitch_least": max(1.75 * math.sqrt(long * 1e3) * 1e-3, 0.0),
        }
        out["ok"] = pitch >= out["pitch_least"] * 0.95 and inside >= 2
        words = [
            f"{fmt_sig(force / 1e3, 4)} kN with {inside} teeth in the piece, {fmt_sig(force * v / 1e3, 3)} kW, "
            f"{fmt_sig(run / v, 3)} s a stroke",
            f"pitch {fmt_sig(out['pitch_least'] * 1e3, 3)} mm or more, room of {fmt_sig(3.5 * chip * 1e6, 3)} mm2 "
            f"for the chip: {_say(out['ok'])}",
        ]
        ctx.formula = "F = teeth inside b rise kc; pitch 1.75 sqrt(L mm); chip room 3.5 L rise; time = (teeth pitch + L)/v"
    else:
        m, z, b = need(p, "m", "length"), _count(p, "z", 2000), need(p, "b", "length")
        lean = math.radians(_opt(p, "helix_deg", None, 0.0))
        cuts = _count(p, "passes", 10) if p.get("passes") is not None else (1 if m <= 4e-3 else 2)
        feed = need(p, "feed", "length")
        if kind == "hobbing":
            hob = need(p, "hob_d", "length")
            starts = _count(p, "starts", 8) if p.get("starts") is not None else 1
            turns = v / (math.pi * hob)
            deep = 2.25 * m
            enter = _opt(p, "approach", "length", math.sqrt(deep * (hob - deep)) + 2 * m)
            out |= {
                "hob_speed": 2 * math.pi * turns,
                "table_speed": 2 * math.pi * turns * starts / z,
                "approach": enter,
            }
            time = cuts * z * (b / math.cos(lean) + enter) / (starts * feed * turns)
            words = [
                f"hob at {fmt_sig(60 * turns, 4)} rpm, approach {fmt_sig(enter * 1e3, 3)} mm, {cuts} passes: "
                f"{fmt_sig(time / 60, 4)} min"
            ]
            ctx.formula = "t = passes z (b/cos helix + approach)/(starts feed n); approach sqrt(h (d - h)) + 2 m, h = 2.25 m"
        else:
            stroke = b + _opt(p, "approach", "length", 5e-3)
            rate = v / (2 * stroke)  # as quick back as forth
            time = cuts * math.pi * m * z / (feed * rate) * 1.1
            out |= {"strokes_per_second": rate}
            words = [
                f"{fmt_sig(60 * rate, 4)} strokes a minute, {cuts} passes: {fmt_sig(time / 60, 4)} min"
            ]
            ctx.formula = "t = 1.1 passes pi m z/(feed strokes); strokes = v/(2 (b + approach))"
        out |= {"time": time, "ok": True}
    _set(
        ctx,
        out,
        {
            "time": "s",
            "force": "N",
            "power": "W",
            "stroke approach depth pitch_least": "m",
            "chip_room": "m2",
            "hob_speed table_speed": "rad/s",
        },
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Cutting time only. hobbing: feed along the axis for a turn of the gear, 1.5 to 4 mm; shaping: feed "
        "around for a stroke, 0.2 to 0.5 mm. broaching: rise for a tooth 0.02 to "
        "0.08 mm, kc 4,000 to 5,000 MPa for such thin chips in steel; a helix needs its own tool on a broach."
    )
    return out


# ------------------------------------------------------------------ quality


@cache
def spread(n: int) -> tuple[float, float]:
    """Mean and standard deviation of the range of n normal values: d2 and d3 of the control charts."""
    mean = quad(lambda x: 1 - ndtr(x) ** n - (1 - ndtr(x)) ** n, -9, 9, limit=300)[0]

    def inner(y: float) -> float:
        # both limits below y: E[R^2] = 2 double integral over x < y
        return quad(
            lambda x: 1 - ndtr(y) ** n - (1 - ndtr(x)) ** n + (ndtr(y) - ndtr(x)) ** n,
            -9,
            y,
            limit=200,
        )[0]

    square = 2 * quad(inner, -9, 9, limit=200)[0]
    return mean, math.sqrt(square - mean**2)


@op("control_chart", ("data", "type", "sizes", "mean", "sigma", "low", "high"))
def _chart(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "type", ("xbar_r", "individuals", "p", "c"), "xbar_r")
    raw = p.get("data")
    example = '{"data": [[10.1, 9.9, 10.0], [10.2, 10.0, 9.8], [10.0, 10.1, 9.9]]}'
    if not isinstance(raw, list) or not 2 <= len(raw) <= 1000:
        raise _bad(
            "params.data: list of samples, each a list of 2 to 25 values (xbar_r), or a list of numbers.",
            example,
        )
    out: dict[str, Any] = {}
    if kind == "xbar_r":
        if not all(
            isinstance(g, list) and 2 <= len(g) <= 25 and len(g) == len(raw[0]) for g in raw
        ):
            raise _bad("params.data: samples of the same size, 2 to 25 values each.", example)
        x = np.array([[float(v) for v in g] for g in raw])
        n = x.shape[1]
        d2, d3 = spread(n)
        marks, ranges = x.mean(axis=1), np.ptp(x, axis=1)
        mid = number(p, "mean", None, 0.0) if p.get("mean") is not None else float(marks.mean())
        sigma = (
            number(p, "sigma", None, 1.0)
            if p.get("sigma") is not None
            else float(ranges.mean()) / d2
        )
        side = 3 * sigma / math.sqrt(n)
        r_mid = d2 * sigma
        r_low, r_high = max(0.0, (d2 - 3 * d3) * sigma), (d2 + 3 * d3) * sigma
        out |= {"range_mean": r_mid, "range_low": r_low, "range_high": r_high, "d2": d2, "d3": d3}
        bad_range = [
            i + 1 for i, r in enumerate(ranges) if not r_low - 1e-12 <= r <= r_high + 1e-12
        ]
        low, high = np.full(len(marks), mid - side), np.full(len(marks), mid + side)
    elif kind == "individuals":
        marks = np.array([float(v) for v in raw])
        mid = float(marks.mean())
        sigma = float(np.abs(np.diff(marks)).mean()) / spread(2)[0]
        low, high = np.full(len(marks), mid - 3 * sigma), np.full(len(marks), mid + 3 * sigma)
        bad_range = []
    elif kind == "p":
        sizes = p.get("sizes")
        if not isinstance(sizes, list) or len(sizes) != len(raw):
            raise _bad(
                "params.sizes: pieces looked at in each sample, data the faulty ones.",
                '{"type": "p", "data": [3, 5], "sizes": [100, 120]}',
            )
        count, size = np.array([float(v) for v in raw]), np.array([float(v) for v in sizes])
        marks = count / size
        mid = float(count.sum() / size.sum())
        err = np.sqrt(mid * (1 - mid) / size)
        sigma = float(err.mean())
        low, high = np.maximum(0, mid - 3 * err), np.minimum(1, mid + 3 * err)
        bad_range = []
    else:
        marks = np.array([float(v) for v in raw])
        mid = float(marks.mean())
        sigma = math.sqrt(mid)
        low, high = (
            np.full(len(marks), max(0.0, mid - 3 * sigma)),
            np.full(len(marks), mid + 3 * sigma),
        )
        bad_range = []
    outside = [i + 1 for i in range(len(marks)) if marks[i] < low[i] or marks[i] > high[i]]
    runs: list[int] = []
    sides = np.sign(marks - mid)
    length = 0
    for i in range(len(marks)):
        length = length + 1 if i and sides[i] == sides[i - 1] and sides[i] != 0 else 1
        if length == 9:
            runs.append(i + 1)
    trend: list[int] = []
    for i in range(5, len(marks)):
        step = np.diff(marks[i - 5 : i + 1])
        if (step > 0).all() or (step < 0).all():
            trend.append(i + 1)
    calm = not (outside or bad_range or runs or trend)
    out |= {
        "centre": mid,
        "low": float(low.min()),
        "high": float(high.max()),
        "sigma": sigma,
        "outside": outside,
        "range_outside": bad_range,
        "nine_on_one_side": runs,
        "six_in_a_row": trend,
        "in_control": calm,
    }
    words = [
        f"centre {fmt_sig(mid, 5)}, limits {fmt_sig(out['low'], 5)} to {fmt_sig(out['high'], 5)}, sigma "
        f"{fmt_sig(sigma, 3)}"
    ]
    if p.get("low") is not None or p.get("high") is not None:
        edges = [
            (number(p, "high", None, 0.0) - mid) if p.get("high") is not None else math.inf,
            (mid - need(p, "low", None, positive=False)) if p.get("low") is not None else math.inf,
        ]
        out["Cpk"] = min(edges) / (3 * sigma)
        words.append(f"Cpk {fmt_sig(out['Cpk'], 3)}")
    if calm:
        words.append("nothing unusual: the process is in control")
    else:
        found = [
            f"{name} at {', '.join(map(str, where))}"
            for name, where in (
                ("outside", outside),
                ("range outside", bad_range),
                ("nine on one side", runs),
                ("six that rise or fall", trend),
            )
            if where
        ]
        words.append("NOT in control: " + "; ".join(found))
    ctx.units = {}
    ctx.formula = (
        "mean +- 3 sigma/sqrt(n), sigma = mean range/d2; p +- 3 sqrt(p (1 - p)/n); c +- 3 sqrt(c); "
        "d2 and d3 from the normal law"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Take 20 to 25 samples in time order to set the limits, then find the cause of each signal before "
        "correcting the machine. Limits of control come from the process, those of "
        "the drawing from the customer: they are not the same. In control does not mean good: look at Cpk, "
        "1.33 or more."
    )
    return out


@op("acceptance_sampling", ("AQL", "LTPD", "alpha", "beta", "n", "c", "lot", "p_defective"))
def _sampling(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    good, poor = _opt(p, "AQL", None, 0.01), _opt(p, "LTPD", None, 0.05)
    if not 0 < good < poor < 1:
        raise _bad(
            "params: AQL, share of faulty pieces that is still good, below LTPD, the one to refuse; 0.01 is 1 %."
        )
    alpha, beta = share(p, "alpha", 0.05), share(p, "beta", 0.10)
    lot = _count(p, "lot", 10_000_000) if p.get("lot") is not None else None

    def accept(q: float, n: int, c: int) -> float:
        if lot is not None:
            return float(hypergeom.cdf(c, lot, round(q * lot), n))
        return float(binom.cdf(c, n, q))

    if p.get("n") is not None:
        n, c = _count(p, "n", 10_000_000), round(_opt(p, "c", None, 0.0))
        if c >= n or (lot is not None and n > lot):
            raise _bad("params: c below n, n not above the lot.")
    else:
        found = None
        for c in range(0, 400):
            # least n that refuses the poor lot, by halving
            low, high = c + 1, lot if lot is not None else 200_000
            if accept(poor, high, c) > beta:
                continue
            while low < high:
                mid = (low + high) // 2
                if accept(poor, mid, c) <= beta:
                    high = mid
                else:
                    low = mid + 1
            if accept(good, low, c) >= 1 - alpha:
                found = (low, c)
                break
        if found is None:
            raise _bad(
                "No plan tells these two apart in this lot: look at every piece, or take LTPD farther from AQL."
            )
        n, c = found
    out: dict[str, Any] = {
        "n": n,
        "c": c,
        "accept_good": accept(good, n, c),
        "accept_poor": accept(poor, n, c),
        "curve": [
            [q, accept(q, n, c)]
            for q in (good / 2, good, (good + poor) / 2, poor, min(0.99, 1.5 * poor))
        ],
    }
    # worst quality that leaves when refused lots are sorted one by one
    grid = np.linspace(1e-5, min(1.0, 3 * poor), 2000)
    left = 1 - n / lot if lot is not None else 1.0
    out["AOQL"] = float(max(binom.cdf(c, n, grid) * grid * left))
    out["ok"] = out["accept_good"] >= 1 - alpha - 1e-9 and out["accept_poor"] <= beta + 1e-9
    words = [
        f"look at {n} pieces, refuse the lot with more than {c} faulty",
        f"a lot with {fmt_sig(100 * good, 3)} % passes {fmt_sig(100 * out['accept_good'], 4)} times in 100, "
        f"one with {fmt_sig(100 * poor, 3)} % {fmt_sig(100 * out['accept_poor'], 3)} times: {_say(out['ok'])}",
    ]
    if p.get("p_defective") is not None:
        q = share(p, "p_defective", 0.01)
        out["accept"] = accept(q, n, c)
        words.append(
            f"with {fmt_sig(100 * q, 3)} % faulty it passes {fmt_sig(100 * out['accept'], 4)} times in 100"
        )
    ctx.units = {}
    ctx.formula = (
        "accept = P(faulty in the sample <= c), binomial, or hypergeometric with the lot; "
        "least n with both risks kept"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Pieces taken at random from the whole lot. alpha, risk of the maker 5 %; beta, risk of the buyer 10 "
        "%. Contracts often ask the tables of ISO 2859-1 instead: their plan can be "
        "checked here with n and c. Sampling does not make quality: control_chart during the work does."
    )
    return out


@op(
    "steam_cycle",
    (
        "p_boiler",
        "T_boiler",
        "p_condenser",
        "p_reheat",
        "T_reheat",
        "p_bleed",
        "eta_turbine",
        "eta_pump",
        "power",
        "gas_power",
        "gas_efficiency",
        "boiler_efficiency",
        "stack_share",
    ),
)
def _cycle(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    high, low = need(p, "p_boiler", "pressure") / 1e6, need(p, "p_condenser", "pressure") / 1e6
    t_hot = celsius(p, "T_boiler") + 273.15
    eta, pump = share(p, "eta_turbine", 0.88), share(p, "eta_pump", 0.8)
    if not low < high:
        raise _bad("params: p_condenser below p_boiler, both absolute.")
    live = state_pT(high, t_hot)

    def expand(start: dict[str, Any], to: float) -> dict[str, Any]:
        ideal = solve_T(to, "s", start["s"])
        return solve_T(to, "h", start["h"] - eta * (start["h"] - ideal["h"]))

    def raise_(start: dict[str, Any], to: float) -> float:
        return start["h"] + start["v"] * (to - start["p"]) * 1e3 / pump  # MPa m3/kg to kJ/kg

    work, heat = 0.0, 0.0
    now, hot = live, live
    steps: list[dict[str, Any]] = [
        {"point": "live steam", "p": high * 1e6, "T_C": t_hot - 273.15, "h": live["h"] * 1e3}
    ]
    middle = need(p, "p_reheat", "pressure") / 1e6 if p.get("p_reheat") is not None else None
    bleed = need(p, "p_bleed", "pressure") / 1e6 if p.get("p_bleed") is not None else None
    for name, x in (("p_reheat", middle), ("p_bleed", bleed)):
        if x is not None and not low < x < high:
            raise _bad(f"params.{name} lies between condenser and boiler.")
    if middle is not None and bleed is not None and bleed > middle:
        raise _bad("params.p_bleed at or below p_reheat.")
    if middle is not None:
        out_hp = expand(now, middle)
        work += now["h"] - out_hp["h"]
        hot = state_pT(middle, celsius(p, "T_reheat", t_hot - 273.15) + 273.15)
        heat += hot["h"] - out_hp["h"]
        steps += [
            {
                "point": "to reheat",
                "p": middle * 1e6,
                "T_C": out_hp["T"] - 273.15,
                "h": out_hp["h"] * 1e3,
            },
            {"point": "reheated", "p": middle * 1e6, "T_C": hot["T"] - 273.15, "h": hot["h"] * 1e3},
        ]
        now = hot
    water = sat_p(low)[1]
    drawn = 0.0
    if bleed is not None:
        side = expand(now, bleed)
        ready = sat_p(bleed)[1]
        cold = raise_(water, bleed)
        drawn = (ready["h"] - cold) / (
            side["h"] - cold
        )  # heater that mixes: water leaves it boiling
        end = expand(now, low)
        work += (now["h"] - side["h"]) + (1 - drawn) * (side["h"] - end["h"])
        work -= (1 - drawn) * (cold - water["h"])
        feed = raise_(ready, high)
        work -= feed - ready["h"]
        steps.append(
            {"point": "bled", "p": bleed * 1e6, "T_C": side["T"] - 273.15, "h": side["h"] * 1e3}
        )
    else:
        end = expand(now, low)
        feed = raise_(water, high)
        work += now["h"] - end["h"] - (feed - water["h"])
    heat += live["h"] - feed
    steps.append(
        {"point": "to condenser", "p": low * 1e6, "T_C": end["T"] - 273.15, "h": end["h"] * 1e3}
    )
    wet = sat_p(low)
    dry = (end["h"] - wet[1]["h"]) / (wet[2]["h"] - wet[1]["h"])
    eff = work / heat
    out: dict[str, Any] = {
        "efficiency": eff,
        "work": work * 1e3,
        "heat": heat * 1e3,
        "dryness_end": min(dry, 1.0),
        "bleed_share": drawn,
        "steam_rate": 3.6e6 / (work * 1e3),
        "points": steps,
        "ok": dry >= 0.87,
    }
    words = [
        f"{fmt_sig(100 * eff, 4)} % of the heat of the steam becomes work, {fmt_sig(out['steam_rate'], 4)} kg "
        "of steam for a kWh",
        f"steam leaves the turbine {fmt_sig(100 * min(dry, 1.0), 3)} % dry: "
        + ("good" if out["ok"] else "too WET, drops eat the blades: reheat or a hotter steam"),
    ]
    if bleed is not None:
        words.append(f"{fmt_sig(100 * drawn, 3)} % of the steam is bled to warm the water")
    if p.get("power") is not None:
        wanted = need(p, "power", "power")
        flow = wanted / (work * 1e3)
        out |= {
            "steam_flow": flow,
            "fuel_power": flow * heat * 1e3 / share(p, "boiler_efficiency", 0.9),
            "condenser_heat": flow * (1 - drawn) * (end["h"] - water["h"]) * 1e3,
        }
        words.append(
            f"{fmt_sig(flow, 4)} kg/s of steam, {fmt_sig(out['fuel_power'] / 1e6, 4)} MW of fuel"
        )
    if p.get("gas_power") is not None:
        # steam made with the smoke of a gas turbine
        gas, share_ = need(p, "gas_power", "power"), share(p, "gas_efficiency", 0.36)
        fuel = gas / share_
        smoke = fuel - gas
        taken = smoke * (1 - share(p, "stack_share", 0.2))
        out |= {
            "steam_power": taken * eff,
            "combined_power": gas + taken * eff,
            "combined_efficiency": (gas + taken * eff) / fuel,
        }
        words.append(
            f"behind a gas turbine: {fmt_sig(out['combined_power'] / 1e6, 4)} MW in all, "
            f"{fmt_sig(100 * out['combined_efficiency'], 4)} % of the fuel"
        )
    _set(
        ctx,
        out,
        {
            "work heat": "J/kg",
            "steam_rate": "kg/kWh",
            "steam_flow": "kg/s",
            "fuel_power condenser_heat steam_power combined_power": "W",
        },
    )
    ctx.formula = (
        "efficiency = (turbines - pumps)/heat of boiler and reheater; bled share from the balance of the "
        "mixing heater; "
        "steam by IAPWS-IF97"
    )
    ctx.formatted = sentence(words)
    ctx.warn(
        "Pressures absolute. points: p in Pa, h in J/kg. Without pressure losses of boiler and pipes (3 to 5 "
        "points less in a real plant with generator and services). One heater that "
        "mixes; real plants have five to eight. stack_share: part of the heat of the smoke that leaves by the chimney."
    )
    return out
