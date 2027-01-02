"""Base of eng_calc: registry of the operations, reading of values with units, formatting.

Inputs in `params`: a number is in the SI unit of the quantity (m, N, Pa, Nm, m4, N/m, rad/s, W);
otherwise `[value, "unit"]` with the units of `unit_convert` plus those of `_EXTRA`.
A unit of the wrong kind (a length instead of a stress) and an unexpected key give
INVALID_ARGUMENT.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Iterable
from contextvars import ContextVar
from typing import Any

from .. import hints
from ..constants import lookup
from ..envelope import Ctx
from ..errors import NOT_FINITE, ToolError
from ..fmt import fmt_float
from .math_eval import unit_factor

Op = Callable[[dict[str, Any], Ctx], dict[str, Any]]
_EV = 1.602176634e-19  # J, exact in the 2019 SI
_C = 299792458.0  # m/s, exact
_U = lookup("atomic mass constant")[1]  # kg, CODATA
_PC = 149597870700.0 * 648000 / math.pi  # m: the parsec of IAU 2015
_YEAR = 365.25 * 86400.0  # Julian year (IAU), for inputs in y, a, ky, My
OPS: dict[str, tuple[Op, frozenset[str]]] = {}

_EXTRA: dict[str, dict[str, float]] = {
    "area_moment": {"m4": 1.0, "cm4": 1e-8, "mm4": 1e-12, "in4": 0.0254**4},
    "surface_tension": {"N/m": 1.0, "mN/m": 1e-3, "J/m2": 1.0},
    "heat_flux": {"W/m2": 1.0, "kW/m2": 1e3, "MW/m2": 1e6, "W/cm2": 1e4},
    "power_per_length": {"W/m": 1.0, "kW/m": 1e3},
    "unbalance": {"kg*m": 1.0, "kg*mm": 1e-3, "g*mm": 1e-6},
    "thermal_insulance": {"m2*K/W": 1.0},
    "line_load": {"N/m": 1.0, "kN/m": 1e3, "N/mm": 1e3},
    "angular_velocity": {
        "rad/s": 1.0,
        "rpm": 2 * math.pi / 60,
        "deg/s": math.pi / 180,
        "rev/s": 2 * math.pi,
        "1/min": math.pi / 30,
        "rev/min": math.pi / 30,
    },
    "velocity": {
        "m/min": 1 / 60,
        "mm/min": 1 / 60000,
        "mm/s": 1e-3,
        "mm/year": 1e-3 / 31557600.0,
        "km/s": 1e3,
    },
    "stiffness": {"N/m": 1.0, "kN/m": 1e3, "N/mm": 1e3, "kN/mm": 1e6, "N/um": 1e6},
    "damping": {"N*s/m": 1.0, "Ns/m": 1.0, "kg/s": 1.0, "N*s/mm": 1e3},
    "frequency": {"Hz": 1.0, "kHz": 1e3, "MHz": 1e6, "GHz": 1e9, "THz": 1e12, "PHz": 1e15},
    "acceleration": {"m/s2": 1.0},
    "mass_moment": {"kg*m2": 1.0, "kgm2": 1.0, "kg*cm2": 1e-4, "kg*mm2": 1e-6},
    "linear_mass": {"kg/m": 1.0, "g/m": 1e-3},
    "density": {"kg/m3": 1.0, "g/cm3": 1e3, "kg/L": 1e3, "kg/dm3": 1e3},
    "specific_volume": {"m3/kg": 1.0, "L/kg": 1e-3, "dm3/kg": 1e-3, "cm3/g": 1e-3},
    "mass_flow_rate": {
        "kg/s": 1.0,
        "g/h": 1e-3 / 3600,
        "g/s": 1e-3,
        "kg/h": 1 / 3600,
        "t/h": 1000 / 3600,
        "kg/min": 1 / 60,
        "g/min": 1e-3 / 60,
    },
    "flow_rate": {
        "m3/min": 1 / 60,
        "L/h": 1e-3 / 3600,
        "mL/min": 1e-6 / 60,
        "cm3/s": 1e-6,
        "mm3/s": 1e-9,
    },
    "dynamic_viscosity": {"Pa*s": 1.0, "Pas": 1.0, "mPa*s": 1e-3, "cP": 1e-3, "P": 0.1},
    "kinematic_viscosity": {"m2/s": 1.0, "mm2/s": 1e-6, "cSt": 1e-6, "St": 1e-4},
    "diffusivity": {"m2/s": 1.0, "cm2/s": 1e-4, "mm2/s": 1e-6},  # D116, Fick's law
    "thermal_conductivity": {"W/(m*K)": 1.0, "W/mK": 1.0},
    "heat_transfer_coefficient": {"W/(m2*K)": 1.0, "W/m2K": 1.0},
    "thermal_resistance": {"K/W": 1.0, "C/W": 1.0},
    "thermal_conductance": {"W/K": 1.0, "kW/K": 1e3, "W/C": 1.0, "kW/C": 1e3},
    "magnetic_flux_density": {"T": 1.0, "mT": 1e-3, "uT": 1e-6, "nT": 1e-9, "G": 1e-4},
    "magnetic_flux": {"Wb": 1.0, "mWb": 1e-3, "uWb": 1e-6},
    "voltage": {"V": 1.0, "mV": 1e-3, "kV": 1e3, "MV": 1e6},
    "current": {"A": 1.0, "mA": 1e-3, "uA": 1e-6, "kA": 1e3},
    "electrical_resistance": {"ohm": 1.0, "mohm": 1e-3, "kohm": 1e3, "Mohm": 1e6},
    "resistivity": {"ohm*m": 1.0, "ohm*mm2/m": 1e-6},
    "inductance": {"H": 1.0, "mH": 1e-3, "uH": 1e-6, "nH": 1e-9},
    "capacitance": {"F": 1.0, "mF": 1e-3, "uF": 1e-6, "nF": 1e-9, "pF": 1e-12},
    "reactive_power": {"var": 1.0, "kvar": 1e3, "Mvar": 1e6},
    # W, kW and MW stay accepted: they were the only units of these inputs before D139
    "apparent_power": {
        "VA": 1.0,
        "kVA": 1e3,
        "MVA": 1e6,
        "GVA": 1e9,
        "W": 1.0,
        "kW": 1e3,
        "MW": 1e6,
    },
    "specific_heat": {"J/(kg*K)": 1.0, "J/kgK": 1.0, "kJ/(kg*K)": 1e3, "kJ/kgK": 1e3},
    "specific_energy": {"J/kg": 1.0, "kJ/kg": 1e3, "MJ/kg": 1e6},
    "molar_mass": {"kg/mol": 1.0, "g/mol": 1e-3},
    "current_density": {
        "A/m2": 1.0,
        "A/dm2": 100.0,
        "mA/cm2": 10.0,
        "uA/cm2": 0.01,
        "A/cm2": 1e4,
        "A/mm2": 1e6,
    },
    "amount_of_substance": {"mol": 1.0, "kmol": 1e3, "mmol": 1e-3},
    "concentration": {"mol/L": 1.0, "M": 1.0, "mmol/L": 1e-3, "umol/L": 1e-6, "mol/m3": 1e-3},
    "molar_energy": {"J/mol": 1.0, "kJ/mol": 1e3, "kcal/mol": 4184.0},
    "equivalent_dose": {"Sv": 1.0, "mSv": 1e-3, "uSv": 1e-6},
    "absorbed_dose": {"Gy": 1.0, "mGy": 1e-3, "uGy": 1e-6},
    "count_rate": {"1/s": 1.0, "cps": 1.0, "1/min": 1 / 60, "cpm": 1 / 60, "kcps": 1e3},
    "charge": {"C": 1.0, "Ah": 3600.0, "mAh": 3.6, "mC": 1e-3, "uC": 1e-6, "nC": 1e-9, "pC": 1e-12},
    "time": {
        "ms": 1e-3,
        "us": 1e-6,
        "ns": 1e-9,
        "ps": 1e-12,
        "y": _YEAR,
        "a": _YEAR,
        "yr": _YEAR,
        "year": _YEAR,
        "years": _YEAR,
        "day": 86400.0,
        "days": 86400.0,
        "hour": 3600.0,
        "hours": 3600.0,
        "minutes": 60.0,
        "seconds": 1.0,
        "ky": 1e3 * _YEAR,
        "My": 1e6 * _YEAR,
    },
    "energy": {"keV": 1e3 * _EV, "MeV": 1e6 * _EV, "GeV": 1e9 * _EV},
    "length": {
        "pm": 1e-12,
        "fm": 1e-15,
        "angstrom": 1e-10,
        "Å": 1e-10,
        "au": 149597870700.0,  # exact (IAU 2012)
        "ly": _C * 365.25 * 86400,  # Julian year
        "pc": _PC,
        "kpc": 1e3 * _PC,
        "Mpc": 1e6 * _PC,
    },
    "mass": {"u": _U, "Da": _U, "MeV/c2": 1e6 * _EV / _C**2, "GeV/c2": 1e9 * _EV / _C**2},
    "activity": {
        "Bq": 1.0,
        "kBq": 1e3,
        "MBq": 1e6,
        "GBq": 1e9,
        "TBq": 1e12,
        "Ci": 3.7e10,
        "mCi": 3.7e7,
        "uCi": 3.7e4,
    },
    "decay_constant": {
        "1/s": 1.0,
        "1/min": 1 / 60,
        "1/h": 1 / 3600,
        "1/d": 1 / 86400,
        "1/y": 1 / _YEAR,
    },
    "momentum": {
        "kg*m/s": 1.0,
        "N*s": 1.0,
        "eV/c": _EV / _C,
        "keV/c": 1e3 * _EV / _C,
        "MeV/c": 1e6 * _EV / _C,
        "GeV/c": 1e9 * _EV / _C,
    },
    "wavenumber": {"1/m": 1.0, "1/cm": 1e2, "1/nm": 1e9, "1/pm": 1e12, "1/fm": 1e15},
    "coupling": {"J*m": 1.0, "MeV*fm": 1e6 * _EV * 1e-15, "eV*nm": _EV * 1e-9},
    "fluence": {"1/m2": 1.0, "1/cm2": 1e4, "1/mm2": 1e6},
    "irradiance": {"W/m2": 1.0, "kW/m2": 1e3, "W/cm2": 1e4, "mW/cm2": 10.0, "W/mm2": 1e6},
    "electric_field": {"V/m": 1.0, "kV/m": 1e3, "MV/m": 1e6, "V/cm": 1e2, "V/mm": 1e3},
    "reluctance": {"1/H": 1.0, "A/Wb": 1.0, "kA/Wb": 1e3, "MA/Wb": 1e6},
    "data": {  # D143: decimal and binary multiples of a byte
        "B": 1.0,
        "kB": 1e3,
        "KB": 1e3,
        "MB": 1e6,
        "GB": 1e9,
        "TB": 1e12,
        "KiB": 2.0**10,
        "MiB": 2.0**20,
        "GiB": 2.0**30,
        "TiB": 2.0**40,
    },
    "data_rate": {
        "B/s": 1.0,
        "kB/s": 1e3,
        "MB/s": 1e6,
        "GB/s": 1e9,
        "TB/s": 1e12,
        "MiB/s": 2.0**20,
        "GiB/s": 2.0**30,
        "TiB/s": 2.0**40,
        "Mbit/s": 1.25e5,
        "Gbit/s": 1.25e8,
        "Tbit/s": 1.25e11,
    },
    "compute_rate": {
        "FLOPS": 1.0,
        "GFLOPS": 1e9,
        "TFLOPS": 1e12,
        "PFLOPS": 1e15,
        "FLOP/s": 1.0,
        "GFLOP/s": 1e9,
        "TFLOP/s": 1e12,
        "PFLOP/s": 1e15,
    },
    "transfer_rate": {  # D144: transfers a second on one line; a clock in MHz is another thing
        "T/s": 1.0,
        "MT/s": 1e6,
        "GT/s": 1e9,
        "Mbit/s/pin": 1e6,
        "Gbit/s/pin": 1e9,
    },
    "thermal_expansion": {
        "1/K": 1.0,
        "1/C": 1.0,
        "um/(m*K)": 1e-6,
        "um/(m*C)": 1e-6,
        "ppm/K": 1e-6,
    },
}
# kind -> (description, SI unit, example unit)
_KIND: dict[str, tuple[str, str, str]] = {
    "length": ("a length", "m", "mm"),
    "area": ("an area", "m2", "mm2"),
    "volume": ("a volume (or a section modulus)", "m3", "cm3"),
    "energy": ("an energy", "J", "kJ"),
    "specific_heat": ("a specific heat or a gas constant", "J/(kg*K)", "kJ/(kg*K)"),
    "specific_energy": ("an energy per kg", "J/kg", "kJ/kg"),
    "molar_mass": ("a molar mass", "kg/mol", "g/mol"),
    "current_density": ("a current density", "A/m2", "A/dm2"),
    "amount_of_substance": ("an amount of substance", "mol", "mol"),
    "force": ("a force", "N", "kN"),
    "pressure": ("a stress or a pressure", "Pa", "MPa"),
    "torque": ("a moment or a torque", "Nm", "Nm"),
    "power": ("a power", "W", "kW"),
    "apparent_power": ("an apparent power", "VA", "kVA"),
    "reactive_power": ("a reactive power", "var", "kvar"),
    "area_moment": ("a second moment of area", "m4", "cm4"),
    "surface_tension": ("a surface tension", "N/m", "mN/m"),
    "heat_flux": ("a heat flux", "W/m2", "kW/m2"),
    "power_per_length": ("a power per metre", "W/m", "W/m"),
    "unbalance": ("an unbalance, mass times radius", "kg*m", "g*mm"),
    "thermal_insulance": ("a thermal resistance of one square metre", "m2*K/W", "m2*K/W"),
    "line_load": ("a distributed load", "N/m", "kN/m"),
    "angular_velocity": ("an angular velocity", "rad/s", "rpm"),
    "velocity": ("a velocity", "m/s", "m/min"),
    "mass": ("a mass", "kg", "kg"),
    "time": ("a time", "s", "h"),
    "stiffness": ("a stiffness", "N/m", "N/mm"),
    "damping": ("a viscous damping", "N*s/m", "N*s/m"),
    "frequency": ("a frequency", "Hz", "Hz"),
    "acceleration": ("an acceleration", "m/s2", "m/s2"),
    "mass_moment": ("a mass moment of inertia", "kg*m2", "kg*m2"),
    "linear_mass": ("a mass per metre", "kg/m", "kg/m"),
    "flow_rate": ("a volume flow rate", "m3/s", "m3/h"),
    "density": ("a density", "kg/m3", "kg/m3"),
    "specific_volume": ("a specific volume", "m3/kg", "m3/kg"),
    "mass_flow_rate": ("a mass flow rate", "kg/s", "t/h"),
    "dynamic_viscosity": ("a dynamic viscosity", "Pa*s", "cP"),
    "kinematic_viscosity": ("a kinematic viscosity", "m2/s", "cSt"),
    "diffusivity": ("a diffusion coefficient", "m2/s", "cm2/s"),
    "thermal_conductivity": ("a thermal conductivity", "W/(m*K)", "W/(m*K)"),
    "heat_transfer_coefficient": ("a heat transfer coefficient", "W/(m2*K)", "W/(m2*K)"),
    "thermal_resistance": ("a thermal resistance", "K/W", "K/W"),
    "magnetic_flux_density": ("a magnetic flux density (B field)", "T", "mT"),
    "magnetic_flux": ("a magnetic flux", "Wb", "mWb"),
    "thermal_conductance": (
        "a thermal conductance (U A) or a heat capacity rate (m cp)",
        "W/K",
        "kW/K",
    ),
    "voltage": ("a voltage", "V", "V"),
    "current": ("a current", "A", "mA"),
    "electrical_resistance": ("an electrical resistance", "ohm", "kohm"),
    "resistivity": ("a resistivity", "ohm*m", "ohm*mm2/m"),
    "inductance": ("an inductance", "H", "mH"),
    "capacitance": ("a capacitance", "F", "uF"),
    "thermal_expansion": ("a thermal expansion coefficient", "1/K", "um/(m*K)"),
    "concentration": ("a molar concentration (mol/L basis, D48)", "mol/L", "mol/L"),
    "molar_energy": ("an energy per mole", "J/mol", "kJ/mol"),
    "equivalent_dose": ("an equivalent dose", "Sv", "mSv"),
    "absorbed_dose": ("an absorbed dose", "Gy", "mGy"),
    "count_rate": ("a count rate", "1/s", "cpm"),
    "charge": ("an electric charge", "C", "Ah"),
    "activity": ("a radioactive activity", "Bq", "MBq"),
    "momentum": ("a momentum", "kg*m/s", "MeV/c"),
    "decay_constant": ("a decay constant", "1/s", "1/y"),
    "wavenumber": ("a wavenumber", "1/m", "1/fm"),
    "coupling": ("a coupling alpha = Z1 Z2 e^2 / (4 pi eps0) (energy x length)", "J*m", "MeV*fm"),
    "fluence": ("a number of particles per area (fluence)", "1/m2", "1/cm2"),
    "irradiance": ("an intensity or irradiance (power per area)", "W/m2", "kW/m2"),
    "electric_field": ("an electric field", "V/m", "kV/m"),
    "reluctance": ("a reluctance (magnetomotive force per flux)", "1/H", "MA/Wb"),
    "data": ("an amount of data", "B", "GiB"),
    "data_rate": ("a data rate", "B/s", "GB/s"),
    "compute_rate": ("a computing speed", "FLOPS", "TFLOPS"),
    "transfer_rate": ("a transfer rate of one line", "T/s", "MT/s"),
}
_EXAMPLE = (
    '{"operation": "beam_calc", "params": {"support": "simply_supported", "load": "point", '
    '"L": [2, "m"], "F": [5, "kN"], "E": [210, "GPa"], "I": [800, "cm4"]}}'
)


def range_guard(fn: Op) -> Op:
    """The D74 error for an operation whose divisions are all by positive physical sizes (D95).

    There an OverflowError or a ZeroDivisionError can come only from the floating-point range (1e300 squared,
    1e-300 squared): before, the answer was the bare Python text "ZeroDivisionError: float division by zero".
    Singular points (a test point on a point mass) keep their own INVALID_ARGUMENT.
    """

    def wrapped(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
        try:
            return fn(p, ctx)
        except (OverflowError, ZeroDivisionError):
            raise ToolError("MATH_ERROR", NOT_FINITE) from None

    wrapped.__doc__ = fn.__doc__
    return wrapped


def op(name: str, keys: Iterable[str]) -> Callable[[Op], Op]:
    def deco(fn: Op) -> Op:
        OPS[name] = (fn, frozenset(keys))
        return fn

    return deco


def handle(args: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    name = args["operation"]
    if name not in OPS:
        raise ToolError(
            "NOT_IMPLEMENTED",
            f"eng_calc.{name} is not written yet (D39, it comes with the next areas). "
            f"Ready: {', '.join(sorted(OPS))}.",
            _EXAMPLE,
        )
    fn, keys = OPS[name]
    p = args.get("params")
    if not isinstance(p, dict):
        raise ToolError("INVALID_ARGUMENT", "'params' must be an object.", _EXAMPLE)
    nested = "params" not in keys and isinstance(p.get("params"), dict)
    if nested and set(p) <= {"operation", "params"} and p.get("operation", name) == name:
        p = p["params"]  # D140: the whole call written again inside params
    if set(p) == {name} and name not in keys and isinstance(p[name], dict):
        p = p[name]  # D142: {"steps_per_mm": {...}}
    if "operation" not in keys and p.get("operation") == name:  # D140: repeated inside params
        p = {k: v for k, v in p.items() if k != "operation"}
    extra = sorted(set(p) - keys)
    if extra:
        raise ToolError(
            "INVALID_ARGUMENT",
            f"Unexpected keys in params: {', '.join(extra)}."
            f"{hints.text(hints.renames(extra, sorted(keys), p))} "
            f"Keys of eng_calc.{name}: {', '.join(sorted(keys))}.",
        )
    _READ_AS.set([])
    result = fn(p, ctx)
    for text in dict.fromkeys(_READ_AS.get()):
        ctx.warn(text)
    # D74: an ok answer never carries "oo" or "nan"; an overflow of the inputs is an error
    if not _all_finite(result):
        raise ToolError("MATH_ERROR", NOT_FINITE)
    return {k: clean(v) for k, v in result.items()}


def _all_finite(v: Any) -> bool:
    if isinstance(v, dict):
        return all(_all_finite(x) for x in v.values())
    if isinstance(v, list | tuple):
        return all(_all_finite(x) for x in v)
    return not isinstance(v, float) or math.isfinite(v)


def clean(v: Any) -> Any:
    """15 significant digits (removes float noise, keeps small values) and no -0.0."""
    if isinstance(v, list):
        return [clean(x) for x in v]
    if isinstance(v, float) and math.isfinite(v):
        r = float(f"{v:.15g}")
        if math.isinf(r):  # D145: the largest double, rounded up, was infinity
            return v
        return 0.0 if r == 0 else r
    return v


# ------------------------------------------------------------------ reading the inputs


# D142: how a bare number was read, for the warnings of the answer
_READ_AS: ContextVar[list[str]] = ContextVar("read_as")

_SUPERSCRIPT = str.maketrans(
    {"²": "2", "³": "3", "⁴": "4", "·": "*", "µ": "u", "μ": "u", "Ω": "ohm"}
)
_TEXT_QUANTITY = re.compile(r"\s*([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)\s*(\S.*?)?\s*")


def _plain_unit(unit: str) -> str:
    """D140: cm^4, cm⁴ and cm**4 are cm4; N·m is N*m; 'kN / m' is kN/m."""
    return unit.translate(_SUPERSCRIPT).replace("**", "").replace("^", "").replace(" ", "")


def from_text(raw: Any) -> Any:
    """D140: "1.6 MPa" is [1.6, "MPa"] and "650" is 650; any other text stays as it is (an error later)."""
    if isinstance(raw, str):
        m = _TEXT_QUANTITY.fullmatch(raw)
        if m:
            return [float(m.group(1)), m.group(2)] if m.group(2) else float(m.group(1))
    return raw


def factor(unit: str, kind: str, key: str) -> float:
    if unit not in _EXTRA.get(kind, {}) and unit_factor(unit) is None:
        plain = _plain_unit(unit)
        # D212: N*m, N.m and kN*m, as the answers write them, are Nm and kNm
        for text in (plain, plain.replace("*", "").replace("N.m", "Nm"), plain.replace("l/", "L/")):
            if text in _EXTRA.get(kind, {}) or unit_factor(text) is not None:
                unit = text
                break
    if unit in _EXTRA.get(kind, {}):
        return _EXTRA[kind][unit]
    found = unit_factor(unit)
    other = next((k for k, t in _EXTRA.items() if unit in t), None)
    desc, _, ex = _KIND[kind]
    if found is None and other is None:
        raise ToolError(
            "INVALID_ARGUMENT",
            f"params.{key}: unknown unit '{unit}'. Here {desc} is needed (for example [1, \"{ex}\"]).",
        )
    got = found[0] if found is not None else other
    if got != kind:
        raise ToolError(
            "INVALID_ARGUMENT",
            f"params.{key}: '{unit}' is a unit of {str(got).replace('_', ' ')}; "
            f'here {desc} is needed (for example [1, "{ex}"]).',
        )
    assert found is not None
    return found[1]


def _speed_unit(key: str, raw: float) -> ToolError:
    """D141: n, n1 and n2 are written in rpm everywhere; a bare number was read as rad/s in silence."""
    return ToolError(
        "INVALID_ARGUMENT",
        f'params.{key} is a speed: write its unit, [{raw:g}, "rpm"] or [{raw:g}, "rad/s"].',
        f'{{"{key}": [{raw:g}, "rpm"]}}',
    )


def qty(
    p: dict[str, Any],
    key: str,
    kind: str | None,
    *,
    need: bool = True,
    positive: bool = True,
    default: float | None = None,
) -> float | None:
    """Reads an SI number or a pair [value, "unit"]; kind None = pure number.

    A speed called n, n1 or n2 has no default unit (D141); omega stays in rad/s.
    """
    raw = from_text(p.get(key))
    if raw is None:
        if default is not None or not need:
            return default
        unit_txt = f'number in {_KIND[kind][1]} or [value, "unit"]' if kind else "pure number"
        raise ToolError("INVALID_ARGUMENT", f"Missing params.{key} ({unit_txt}).", _EXAMPLE)
    unit: str | None = None
    if isinstance(raw, list | tuple):
        if kind is None and len(raw) == 2 and raw[1] in ("", "1", "-", "dimensionless"):
            raw = [raw[0], None]  # D140: ["1.8e-5", "dimensionless"]
        elif kind is None and len(raw) == 2 and raw[1] == "%":  # D142: [5, "%"] is 0.05
            value = from_text(raw[0])
            scaled = isinstance(value, int | float) and not isinstance(value, bool)
            raw = [value / 100 if scaled and "percent" not in key else value, None]
        elif kind is None and len(raw) == 2 and raw[1] == "rpm" and key.endswith("rpm"):
            raw = [raw[0], None]
        elif kind is None:
            raise ToolError("INVALID_ARGUMENT", f"params.{key} is a pure number, without units.")
        if len(raw) != 2 or not isinstance(raw[1], str | None):
            raise ToolError(
                "INVALID_ARGUMENT",
                f'params.{key}: the form with units is [value, "unit"].',
                f'{{"{key}": [10, "mm"]}}',
            )
        raw, unit = raw
        raw = from_text(raw)  # ["532", "nm"]
    if isinstance(raw, bool) or not isinstance(raw, int | float):
        raise ToolError("INVALID_ARGUMENT", f"params.{key} must be a number.")
    v = float(raw)
    if not math.isfinite(v):
        raise ToolError("INVALID_ARGUMENT", f"params.{key} must be finite.")
    if unit is not None and kind is not None:
        v *= factor(unit, kind, key)
    elif kind == "angular_velocity" and key in ("n", "n1", "n2"):
        raise _speed_unit(key, v)
    elif kind in ("data", "data_rate", "compute_rate", "transfer_rate") and 0 < abs(v) < 1e6:
        raise ToolError(  # D143: 24 was 24 bytes
            "INVALID_ARGUMENT",
            f'params.{key} is {_KIND[kind][0]}: write its unit, [{v:g}, "{_KIND[kind][2]}"].',
            f'{{"{key}": [{v:g}, "{_KIND[kind][2]}"]}}',
        )
    if positive and v <= 0:
        raise ToolError("INVALID_ARGUMENT", f"params.{key} must be > 0.")
    return v


def need(p: dict[str, Any], key: str, kind: str | None, *, positive: bool = True) -> float:
    v = qty(p, key, kind, positive=positive)
    assert v is not None
    return v


def within(
    p: dict[str, Any], key: str, lo: float, hi: float, default: float | None = None
) -> float:
    """A pure number in (lo, hi]: 30 written for 30 % is refused, not used (D142)."""
    if p.get(key) is None and default is not None:
        return default
    v = need(p, key, None, positive=False)
    if not lo < v <= hi:
        raise ToolError(
            "INVALID_ARGUMENT", f"params.{key} must be above {lo:g} and at most {hi:g}, not {v:g}."
        )
    return v


def _spelling(text: str) -> str:
    """One form for "Simply supported", "disk" and "non-paralyzable" (D140)."""
    plain = re.sub(r"[\s\-]+", "_", text.strip()).lower()
    return plain.replace("disk", "disc").replace("lyz", "lys").replace("utiliz", "utilis")


def choice(
    p: dict[str, Any], key: str, options: tuple[str, ...], default: str | None = None
) -> str:
    v = p.get(key, default)
    if isinstance(v, bool) and "yes" in options:  # D170: true for "yes"
        v = "yes" if v else "no"
    if v not in options and isinstance(v, str):  # D140: "simply supported", "Pinned-Pinned"
        same = [o for o in options if _spelling(o) == _spelling(v)]
        v = same[0] if len(same) == 1 else v
    if v not in options:
        raise ToolError(
            "INVALID_ARGUMENT",
            f"params.{key}: one of {', '.join(options)}.",
            f'{{"{key}": "{options[0]}"}}',
        )
    return str(v)


def one_of(p: dict[str, Any], keys: tuple[str, ...], what: str) -> str:
    given = [k for k in keys if p.get(k) is not None]
    if len(given) != 1:
        raise ToolError(
            "INVALID_ARGUMENT", f"For {what} exactly one of these is needed: {', '.join(keys)}."
        )
    return given[0]


def units_for(result: dict[str, Any], table: dict[str, str]) -> dict[str, str]:
    return {k: table[k] for k in result if k in table}


def fmt_sig(v: float, digits: int = 5) -> str:
    """Number with `digits` significant digits (1.2346e-10)."""
    return f"{v:.{digits}g}"


def mpa(v: float) -> str:
    return f"{fmt_float(v / 1e6, 3)} MPa"


def mm(v: float) -> str:
    return f"{fmt_float(v * 1000, 4)} mm"


def integer(p: dict[str, Any], key: str, minimum: int = 1) -> int:
    """Pure integer (number of teeth, of cutting edges) >= minimum."""
    raw = p.get(key)
    if raw is None:
        raise ToolError("INVALID_ARGUMENT", f"Missing params.{key} (integer).")
    if isinstance(raw, bool) or not isinstance(raw, int | float) or not float(raw).is_integer():
        raise ToolError("INVALID_ARGUMENT", f"params.{key} must be an integer.")
    if int(raw) < minimum:
        raise ToolError("INVALID_ARGUMENT", f"params.{key} must be >= {minimum}.")
    return int(raw)


def only(p: dict[str, Any], mode: str, allowed: set[str], field: str = "mode") -> None:
    """For operations with `mode` (or `type`, `cycle`): keys not used by that mode give INVALID_ARGUMENT."""
    extra = sorted(set(p) - allowed - {field})
    if extra:
        raise ToolError(
            "INVALID_ARGUMENT",
            f"Keys not used by {field} '{mode}': {', '.join(extra)}."
            f"{hints.text(hints.renames(extra, sorted(allowed), p))} "
            f"Keys of this {field}: {', '.join(sorted(allowed))}.",
        )


_TEMP_UNITS = {
    "K": (1.0, 0.0),
    "degC": (1.0, 273.15),
    "celsius": (1.0, 273.15),
    "degF": (5 / 9, 273.15 - 32 * 5 / 9),
    "C": (1.0, 273.15),
    "°C": (1.0, 273.15),
    "F": (5 / 9, 273.15 - 32 * 5 / 9),
    "°F": (5 / 9, 273.15 - 32 * 5 / 9),
}


_KELVIN_FROM = 200.0  # below, a bare temperature is as likely in Celsius (D142)


def _bare_kelvin(key: str, value: float) -> None:
    """D142: 25 without a unit was 25 K in silence. Below 200 the unit is needed; above, the answer says K."""
    if 0 < value < _KELVIN_FROM:
        raise ToolError(
            "INVALID_ARGUMENT",
            f'params.{key} is a temperature: write its unit, [{value:g}, "C"] or [{value:g}, "K"].',
            f'{{"{key}": [{value:g}, "C"]}}',
        )
    if value > 0 and round(value % 1, 6) != 0.15:  # 293.15 is a Celsius value already converted
        notes = _READ_AS.get(None)
        if notes is not None:
            notes.append(f"{key} = {value:g} read in K ({value - 273.15:.6g} C).")


def seconds_noted(p: dict[str, Any], key: str) -> None:
    """D153: a bare time from 1 up, where milliseconds are as likely, is used as seconds and the answer says so."""
    raw, notes = p.get(key), _READ_AS.get(None)
    for v in (
        raw if isinstance(raw, list) and not (len(raw) == 2 and isinstance(raw[1], str)) else [raw]
    ):
        v = from_text(v)
        if notes is not None and isinstance(v, int | float) and not isinstance(v, bool) and v >= 1:
            notes.append(f'{key} = {v:g} read in s; for milliseconds write [{v:g}, "ms"].')


def celsius(p: dict[str, Any], key: str, default: float | None = None) -> float:
    """A temperature in C: a number in C or [value, "C" / "K" / "F"]; default when missing (D142)."""
    raw = from_text(p.get(key))
    if raw is None and default is not None:
        return default
    if isinstance(raw, list | tuple):
        t = temperature(p, key)
        assert t is not None
        return t - 273.15
    v = need(p, key, None, positive=False)
    if v >= _KELVIN_FROM:
        raise ToolError(
            "INVALID_ARGUMENT",
            f'params.{key} is in C: {v:g} looks like kelvin. Write [{v:g}, "K"] or [{v:g}, "C"].',
            f'{{"{key}": [{v:g}, "K"]}}',
        )
    if v < -273.15:
        raise ToolError("INVALID_ARGUMENT", f"params.{key}: temperature below absolute zero.")
    return v


def temperature(p: dict[str, Any], key: str, *, need: bool = True) -> float | None:
    """Absolute temperature in K: number in K (from 200 up, D142) or [value, "C" / "K" / "F"]."""
    raw = from_text(p.get(key))
    if raw is None:
        if not need:
            return None
        raise ToolError(
            "INVALID_ARGUMENT", f'Missing params.{key} (temperature in K or [value, "C"]).'
        )
    unit = "K"
    if isinstance(raw, list | tuple):
        if len(raw) != 2 or raw[1] not in _TEMP_UNITS:
            raise ToolError(
                "INVALID_ARGUMENT",
                f'params.{key}: temperature as a number in K or [value, "C"], "K", "F".',
            )
        raw, unit = raw
    if isinstance(raw, bool) or not isinstance(raw, int | float) or not math.isfinite(float(raw)):
        raise ToolError("INVALID_ARGUMENT", f"params.{key} must be a number.")
    if not isinstance(from_text(p.get(key)), list | tuple):
        _bare_kelvin(key, float(raw))
    scale, offset = _TEMP_UNITS[unit]
    t = float(raw) * scale + offset
    if t <= 0:
        hint = f' A plain number is in K: for Celsius write [{raw:g}, "C"].' if unit == "K" else ""
        raise ToolError("INVALID_ARGUMENT", f"params.{key}: temperature below absolute zero.{hint}")
    return t


def log_ratio(a: float, b: float) -> float:
    """ln(a / b) for a, b > 0 without the rounding of a / b when a is close to b (D79).

    For b / 2 <= a <= 2 b the difference a - b is exact (Sterbenz), so log1p((a - b) / b) keeps all the digits
    that log(a / b) loses: with a / b = 1 + 1e-9 the plain form is right to about 7 digits only.
    """
    if 0.5 * b <= a <= 2 * b:
        return math.log1p((a - b) / b)
    return math.log(a / b)


def sq_diff(a: float, b: float) -> float:
    """a^2 - b^2 as (a - b)(a + b): no cancellation for close a and b, where a - b is exact (D80)."""
    return (a - b) * (a + b)


def pow4_diff(a: float, b: float) -> float:
    """a^4 - b^4 as (a - b)(a + b)(a^2 + b^2), without cancellation for close a and b (D80)."""
    return (a - b) * (a + b) * (a * a + b * b)


def cube_diff(a: float, b: float) -> float:
    """a^3 - b^3 as (a - b)(a^2 + ab + b^2), without cancellation for close a and b (D84)."""
    return (a - b) * (a * a + a * b + b * b)


def acosh1p(y: float) -> float:
    """acosh(1 + y) for y >= 0 as log1p(y + sqrt(y (y + 2))): no rounding of 1 + y when y is small (D82)."""
    if y < 1:
        return math.log1p(y + math.sqrt(y * (y + 2)))
    return math.acosh(1 + y)
