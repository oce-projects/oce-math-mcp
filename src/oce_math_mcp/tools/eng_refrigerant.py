"""eng_calc: refrigerants from their equations of state (D185).

`data/refrigerants.json` holds the coefficients of the published Helmholtz equations (papers named in `source`), as collected by
CoolProp (MIT licence). The residual part is written once for complex numbers: its first derivatives come from the complex
step, exact to the last digits. Saturation: equal pressure and equal Gibbs energy, by Newton from the auxiliary equations.
Reference state: 200 kJ/kg and 1 kJ/(kg K) for the liquid at 0 C (IIR), for every fluid.
"""

from __future__ import annotations

import cmath
import json
import math
from functools import cache
from importlib import resources
from typing import Any

from ..envelope import Ctx
from .eng_base import celsius, choice, fmt_sig, need, qty
from .eng_design import op
from .eng_llm import _bad, _opt

FLUIDS = ("R134a", "R290", "R600a", "R32", "R410A", "R1234yf", "R1234ze(E)", "R744", "R717")
_SAFETY = {
    "R600a": "A3",
    "R32": "A2L",
    "R1234ze(E)": "A2L",
    "R717": "B2L",
}  # ISO 817 where the source has none
_H = 1e-30


@cache
def _file() -> dict[str, Any]:
    text = resources.files("oce_math_mcp").joinpath("data/refrigerants.json").read_text("utf-8")
    return json.loads(text)["fluids"]


class Fluid:
    def __init__(self, name: str) -> None:
        self.name = name
        self.d = _file()[name]
        self.tr, self.rr, self.r = self.d["Tr"], self.d["rr"], self.d["R"]
        self.mass = self.d["M"]

    def residual(self, delta: complex, tau: complex) -> complex:
        out: complex = 0
        for t in self.d["ar"]:
            kind = t["type"]
            for i, n in enumerate(t["n"]):
                if kind == "NonAnalytic":
                    y = (delta - 1) ** 2
                    theta = 1 - tau + t["A"][i] * y ** (1 / (2 * t["beta"][i]))
                    big = theta**2 + t["B"][i] * y ** t["a"][i]
                    out += (
                        n
                        * big ** t["b"][i]
                        * delta
                        * cmath.exp(-t["C"][i] * y - t["D"][i] * (tau - 1) ** 2)
                    )
                    continue
                term = n * delta ** t["d"][i] * tau ** t["t"][i]
                if kind == "Power":
                    out += term * (cmath.exp(-(delta ** t["l"][i])) if t["l"][i] else 1)
                elif kind == "Gaussian":
                    out += term * cmath.exp(
                        -t["eta"][i] * (delta - t["epsilon"][i]) ** 2
                        - t["beta"][i] * (tau - t["gamma"][i]) ** 2
                    )
                else:  # GaoB
                    out += term * cmath.exp(
                        t["eta"][i] * (delta - t["epsilon"][i]) ** 2
                        + 1 / (t["beta"][i] * (tau - t["gamma"][i]) ** 2 + t["b"][i])
                    )
        return out

    def ideal(self, tau: complex) -> complex:
        """Ideal part without ln(delta)."""
        out: complex = 0
        for kind, *c in self.d["a0"]:
            if kind in ("Lead", "EnthalpyEntropyOffset"):
                out += c[0] + c[1] * tau
            elif kind == "LogTau":
                out += c[0] * cmath.log(tau)
            elif kind == "Power":
                out += sum(n * tau**t for n, t in zip(*c, strict=True))
            else:
                out += sum(n * cmath.log(1 - cmath.exp(-t * tau)) for n, t in zip(*c, strict=True))
        return out

    def pressure(self, t: float, rho: float) -> float:
        x = rho / self.rr
        slope = self.residual(complex(x, _H), self.tr / t).imag / _H
        return rho * self.r * t * (1 + x * slope)

    def _slope(self, t: float, rho: float) -> float:
        h = rho * 1e-6
        return (self.pressure(t, rho + h) - self.pressure(t, rho - h)) / (2 * h)

    def gibbs(self, t: float, rho: float) -> float:
        """Residual Gibbs energy and ln(rho), over R T: equal in liquid and vapour."""
        x = rho / self.rr
        a = self.residual(complex(x, _H), self.tr / t)
        return a.real + x * a.imag / _H + math.log(x)

    def state(self, t: float, rho: float) -> dict[str, float]:
        """h, s, u in J/kg, density in kg/m3."""
        x, tau = rho / self.rr, self.tr / t
        slope = self.residual(complex(x, _H), tau).imag / _H
        warm = (self.residual(x, complex(tau, _H)) + self.ideal(complex(tau, _H))).imag / _H
        total = self.residual(x, tau).real + self.ideal(tau).real + math.log(x)
        scale = self.r / self.mass
        h0, s0 = self._shift()
        return {
            "h": scale * t * (tau * warm + x * slope + 1) - h0,
            "s": scale * (tau * warm - total) - s0,
            "rho": rho * self.mass,
            "p": rho * self.r * t * (1 + x * slope),
        }

    @cache  # noqa: B019  (one object for each fluid, see `fluid`)
    def _shift(self) -> tuple[float, float]:
        t = 273.15
        self.__dict__["_shifting"] = True
        rho = self.saturation(t)[1]
        x, tau = rho / self.rr, self.tr / t
        slope = self.residual(complex(x, _H), tau).imag / _H
        warm = (self.residual(x, complex(tau, _H)) + self.ideal(complex(tau, _H))).imag / _H
        total = self.residual(x, tau).real + self.ideal(tau).real + math.log(x)
        scale = self.r / self.mass
        return scale * t * (tau * warm + x * slope + 1) - 200e3, scale * (
            tau * warm - total
        ) - 1000.0

    def _guess(self, key: str, t: float) -> float:
        a = self.d["sat"][key]
        theta = max(1 - t / a["T"], 0.0)
        s = sum(n * theta**e for n, e in zip(a["n"], a["t"], strict=True)) * (
            a["T"] / t if a["tau"] else 1
        )
        return a["r"] * (math.exp(s) if a["log"] else 1 + s)

    @cache  # noqa: B019
    def saturation(self, t: float) -> tuple[float, float, float]:
        """Pressure (Pa) and molar densities of liquid and vapour."""
        if not self.d["Tmin"] <= t < self.d["Tc"] - 0.05:
            raise _bad(
                f"{self.name}: saturation exists from {self.d['Tmin'] - 273.15:.4g} to {self.d['Tc'] - 273.15:.4g} C."
            )
        liquid, vapour = self._guess("rl", t), self._guess("rv", t)
        for _ in range(60):
            f1 = self.pressure(t, liquid) - self.pressure(t, vapour)
            f2 = self.gibbs(t, liquid) - self.gibbs(t, vapour)
            dl, dv = self._slope(t, liquid), self._slope(t, vapour)
            rt = self.r * t
            # d(gibbs)/d(rho) = (dp/drho)/(rho R T)
            a, b, c, d = dl, -dv, dl / (liquid * rt), -dv / (vapour * rt)
            det = a * d - b * c
            if det == 0:
                break
            x, y = (f1 * d - b * f2) / det, (a * f2 - c * f1) / det
            step = min(1.0, 0.3 * liquid / max(abs(x), 1e-300), 0.3 * vapour / max(abs(y), 1e-300))
            liquid, vapour = liquid - step * x, vapour - step * y
            if abs(x) < 1e-11 * liquid and abs(y) < 1e-11 * vapour:
                break
        return self.pressure(t, vapour), liquid, vapour

    def boiling(self, p: float) -> float:
        """Saturation temperature at a pressure."""
        lo, hi = self.d["Tmin"], self.d["Tc"] - 0.1
        if not self.saturation(lo)[0] <= p <= self.saturation(hi)[0]:
            raise _bad(
                f"{self.name}: at this pressure it does not boil (critical {self.d['pc'] / 1e5:.4g} bar)."
            )
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if self.saturation(mid)[0] < p else (lo, mid)
        return (lo + hi) / 2

    def density(self, t: float, p: float) -> float:
        """Molar density at T and p, on the stable side of saturation."""
        gas = p / (self.r * t)
        if t < self.d["Tc"] - 0.1:
            ps, liquid, vapour = self.saturation(t)
            if p >= ps:
                lo, hi = liquid * 0.999, liquid * 1.5
            else:
                lo, hi = gas * 0.5, vapour * 1.0001
        else:
            lo, hi = gas * 0.3, 3.3 * self.rr
        if (self.pressure(t, lo) - p) * (self.pressure(t, hi) - p) > 0:
            raise _bad(f"{self.name}: this state is outside the equation.")
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if self.pressure(t, mid) < p else (lo, mid)
        return (lo + hi) / 2

    def at_entropy(self, p: float, s: float) -> tuple[float, dict[str, float]]:
        """Temperature and state of the gas at a pressure and an entropy (end of an isentropic compression)."""
        lo = self.boiling(p) + 1e-6 if p < 0.98 * self.d["pc"] else self.d["Tc"] + 0.2
        hi = min(self.d["Tmax"], 600.0)

        def entropy(t: float) -> float:
            return self.state(t, self.density(t, p))["s"]

        if not entropy(lo) <= s <= entropy(hi):
            if s < entropy(lo):
                raise _bad("The compression ends in wet vapour: more superheat.")
            raise _bad("The compression ends too hot for the equation.")
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if entropy(mid) < s else (lo, mid)
        t = (lo + hi) / 2
        return t, self.state(t, self.density(t, p))


@cache
def fluid(name: str) -> Fluid:
    return Fluid(name)


def _pick(p: dict[str, Any]) -> Fluid:
    name = p.get("fluid")
    if isinstance(name, str):
        plain = {
            "PROPANE": "R290",
            "ISOBUTANE": "R600a",
            "CO2": "R744",
            "AMMONIA": "R717",
            "NH3": "R717",
            "R1234ZE": "R1234ze(E)",
        }
        name = plain.get(name.strip().upper().replace("-", ""), name)
    return fluid(choice({"fluid": name}, "fluid", FLUIDS))


@op("refrigerant_properties", ("fluid", "T", "p", "x", "superheat", "subcooling"))
def _properties(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f = _pick(p)
    temp = None if p.get("T") is None else celsius(p, "T") + 273.15
    press = qty(p, "p", "pressure", need=False)  # absolute
    more = [k for k in ("x", "superheat", "subcooling") if p.get(k) is not None]
    if len(more) > 1:
        raise _bad("Give one of x (share of vapour), superheat or subcooling.")
    out: dict[str, Any] = {"fluid": f.name}
    if temp is not None and press is not None:
        if more:
            raise _bad("With T and p the state is known: no x, superheat or subcooling.")
        s = f.state(temp, f.density(temp, press))
        out |= {
            "T": temp - 273.15,
            "p": press,
            "h": s["h"],
            "s": s["s"],
            "rho": s["rho"],
            "v": 1 / s["rho"],
        }
        out["phase"] = (
            "supercritical"
            if temp >= f.d["Tc"] - 0.1
            else "liquid"
            if press >= f.saturation(temp)[0]
            else "gas"
        )
        text = (
            f"{f.name} at {fmt_sig(temp - 273.15, 5)} C and {fmt_sig(press / 1e5, 5)} bar: {out['phase']}, h "
            f"{fmt_sig(s['h'] / 1e3, 6)} kJ/kg"
        )
    else:
        if (temp is None) == (press is None):
            raise _bad("Give T or p of the saturation, or both T and p of a gas or a liquid.")
        sat = temp if temp is not None else f.boiling(press or 0.0)
        ps, liquid, vapour = f.saturation(sat)
        a, b = f.state(sat, liquid), f.state(sat, vapour)
        out |= {
            "T": sat - 273.15,
            "p": ps,
            "h_liquid": a["h"],
            "h_vapour": b["h"],
            "latent": b["h"] - a["h"],
            "s_liquid": a["s"],
            "s_vapour": b["s"],
            "rho_liquid": a["rho"],
            "rho_vapour": b["rho"],
            "v_vapour": 1 / b["rho"],
        }
        text = (
            f"{f.name} boils at {fmt_sig(sat - 273.15, 5)} C and {fmt_sig(ps / 1e5, 5)} bar (absolute): latent "
            f"heat {fmt_sig((b['h'] - a['h']) / 1e3, 5)} kJ/kg"
        )
        if p.get("x") is not None:
            x = need(p, "x", None, positive=False)
            if not 0 <= x <= 1:
                raise _bad("params.x, the share of vapour, is from 0 to 1.")
            out |= {"h": a["h"] + x * (b["h"] - a["h"]), "s": a["s"] + x * (b["s"] - a["s"])}
            out["v"] = (1 - x) / a["rho"] + x / b["rho"]
        elif more:
            shift = need(p, more[0], None, positive=False)
            if shift < 0:
                raise _bad(f"params.{more[0]} is a difference of temperature, 0 or more.")
            t = sat + shift if more[0] == "superheat" else sat - shift
            s = (
                f.state(
                    t, f.density(t, ps * (1 - 1e-9) if more[0] == "superheat" else ps * (1 + 1e-9))
                )
                if shift
                else (b if more[0] == "superheat" else a)
            )
            out |= {"T_state": t - 273.15, "h": s["h"], "s": s["s"], "v": 1 / s["rho"]}
    out |= {
        "critical_temperature": f.d["Tc"] - 273.15,
        "critical_pressure": f.d["pc"],
        "safety_class": _SAFETY.get(f.name, f.d["safety"]),
    }
    if f.d["gwp"] and f.d["gwp"] > 0:
        out["gwp_100"] = f.d["gwp"]
    if f.name == "R600a":
        out["gwp_100"] = 3.0
    units = {
        "T": "C",
        "T_state": "C",
        "p": "Pa",
        "critical_temperature": "C",
        "critical_pressure": "Pa",
        "latent": "J/kg",
    }
    units |= {k: "J/kg" for k in ("h", "h_liquid", "h_vapour")} | {
        k: "J/(kg*K)" for k in ("s", "s_liquid", "s_vapour")
    }
    units |= {k: "kg/m3" for k in ("rho", "rho_liquid", "rho_vapour")} | {
        k: "m3/kg" for k in ("v", "v_vapour")
    }
    ctx.units = {k: u for k, u in units.items() if k in out}
    ctx.formula = (
        f"Helmholtz equation of state ({f.d['source']}); liquid at 0 C: 200 kJ/kg, 1 kJ/(kg K)"
    )
    ctx.formatted = text + "."
    ctx.warn("Pressures are absolute: a gauge shows 1 bar less.")
    if out["safety_class"] in ("A3", "A2L", "A2"):
        ctx.warn(
            "Flammable refrigerant: limited charge, ventilation, no sparks, a certified technician."
        )
    if f.name == "R717":
        ctx.warn("Ammonia is toxic and attacks copper.")
    return out


def cycle(p: dict[str, Any], ctx: Ctx) -> dict[str, float]:
    """Corners of a vapour compression cycle with a real fluid: h1, h2s, h3, v1 and more."""
    f = _pick(p)
    cold, hot = celsius(p, "T_evaporation") + 273.15, celsius(p, "T_condensation") + 273.15
    if cold >= hot:
        raise _bad("params.T_evaporation is below T_condensation.")
    if hot >= f.d["Tc"] - 0.1:
        raise _bad(
            f"{f.name} does not condense above {f.d['Tc'] - 273.15:.4g} C: a transcritical cycle is not computed here."
        )
    p1, _, v1 = f.saturation(cold)
    p2, liquid, _ = f.saturation(hot)
    warm, cool = _opt(p, "superheat", None, 5.0), _opt(p, "subcooling", None, 3.0)
    one = (
        f.state(cold + warm, f.density(cold + warm, p1 * (1 - 1e-9))) if warm else f.state(cold, v1)
    )
    three = (
        f.state(hot - cool, f.density(hot - cool, p2 * (1 + 1e-9)))
        if cool
        else f.state(hot, liquid)
    )
    ts, two = f.at_entropy(p2, one["s"])
    if p2 / p1 > 8:
        ctx.warn("Pressure ratio above 8: two stages, or a colder condenser.")
    return {
        "h1": one["h"],
        "h2s": two["h"],
        "h3": three["h"],
        "v1": 1 / one["rho"],
        "p_evaporation": p1,
        "p_condensation": p2,
        "pressure_ratio": p2 / p1,
        "T_discharge_ideal": ts - 273.15,
        "rho_liquid": three["rho"],
    }


def discharge(name: str, p2: float, h2: float) -> float:
    """Temperature in C of the gas at a pressure and an enthalpy."""
    f = fluid(name)
    lo, hi = f.boiling(p2) + 1e-6, 600.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f.state(mid, f.density(mid, p2))["h"] < h2 else (lo, mid)
    return (lo + hi) / 2 - 273.15
