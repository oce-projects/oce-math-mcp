"""eng_calc: low-voltage electrical installations, level 26 (D135).

Inputs: lengths in m, cross-sections in mm^2, voltages in V, currents in A, powers in W (or
[value, "unit"]). Sources: IEC 60364-5-52:2009 Annex G (voltage drop u = b (rho1 L / S cos phi +
lambda L sin phi) I_B, b = 1 three-phase, 2 single-phase, rho1 = 1.25 rho20: 0.0225 ohm mm^2/m copper,
0.036 aluminium, lambda = 0.08 mohm/m; limits of table G.52.1); IEC 60909-0:2016 (voltage factor c,
I"k3 = c Un / (sqrt 3 |Zk|), feeder Z_Q = c Un^2 / S"kQ with X = 0.995 Z, transformer Z_T = u_k Ur^2 / Sr,
R_T = P_k Ur^2 / Sr^2, K_T = 0.95 c_max / (1 + 0.6 x_T), peak ip = kappa sqrt 2 I"k,
kappa = 1.02 + 0.98 exp(-3 R / X)); IEC 60364-4-43:2008 433.1 (I_B <= I_n <= I_z, I_2 <= 1.45 I_z) and
434.5.2 (adiabatic k^2 S^2 >= I^2 t, k of table 43A: Cu PVC 115, Cu XLPE 143, Al PVC 76, Al XLPE 94);
IEC 60364-4-41 411.4.4 (TN: Z_s I_a <= U_0) and 411.5.3 (TT: R_A I_dn <= 50 V); IEC 60898-1
(instantaneous trip of curves B, C, D at most 5, 10, 20 I_n); H. B. Dwight, Calculation of resistances
to ground (1936), rod R = rho / (2 pi L) (ln(4 L / a) - 1); the lumen method N = E A / (Phi UF MF) with
the room index k = L W / (h (L + W)). Cable ampacity tables are NOT included: give the tabulated I_z.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import choice, fmt_sig, from_text, integer, need, only, op, qty

SECTIONS = (
    1.5,
    2.5,
    4,
    6,
    10,
    16,
    25,
    35,
    50,
    70,
    95,
    120,
    150,
    185,
    240,
    300,
    400,
    500,
    630,
)  # mm^2, IEC 60228
RHO20 = {"copper": 0.017241, "aluminium": 0.028264}  # ohm mm^2/m at 20 C (IEC 60028, IEC 60889)
RHO1 = {
    "copper": 0.0225,
    "aluminium": 0.036,
}  # IEC 60364-5-52 Annex G: 1.25 x rho20, rounded as in the standard
ALPHA = {"copper": 0.00393, "aluminium": 0.00403}  # 1/K at 20 C
K_ADIABATIC = {
    ("copper", "pvc"): 115,
    ("copper", "xlpe"): 143,
    ("aluminium", "pvc"): 76,
    ("aluminium", "xlpe"): 94,
}
T_MAX = {"pvc": 70.0, "xlpe": 90.0}  # C, maximum operating temperature of the insulation


def _bad(msg: str, example: str | None = None) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _opt(
    p: dict[str, Any], key: str, kind: str | None, default: float, *, positive: bool = True
) -> float:
    v = qty(p, key, kind, positive=positive, need=False)
    return default if v is None else v


def _mm2(p: dict[str, Any], key: str) -> float:
    raw = from_text(p.get(key))
    if isinstance(raw, list):
        v = need(p, key, "area")
        return v * 1e6
    return need(p, key, None)


def _pf(p: dict[str, Any], key: str, default: float = 1.0) -> float:
    c = _opt(p, key, None, default)
    if not 0 < c <= 1:
        raise _bad(f"params.{key} must be in (0, 1].")
    return c


# ------------------------------------------------------------------ voltage_drop


@op("voltage_drop", ("system", "voltage", "current", "length", "section", "material", "cos_phi", "reactance_per_m",
                     "limit_percent"))  # fmt: skip
def _vdrop(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    system = choice(p, "system", ("three_phase", "single_phase"), "three_phase")
    un = _opt(p, "voltage", "voltage", 400.0 if system == "three_phase" else 230.0)
    u0 = un / math.sqrt(3) if system == "three_phase" else un
    b = 1.0 if system == "three_phase" else 2.0
    ib, ln = need(p, "current", "current"), need(p, "length", "length")
    mat = choice(p, "material", ("copper", "aluminium"), "copper")
    c = _pf(p, "cos_phi", 1.0)
    lam = _opt(p, "reactance_per_m", None, 0.08e-3)  # ohm/m
    s_ = math.sqrt(1 - c * c)

    def drop(sec: float) -> float:
        return b * (RHO1[mat] * ln / sec * c + lam * ln * s_) * ib

    out: dict[str, Any] = {"u0": u0}
    if p.get("section") is not None:
        sec = _mm2(p, "section")
        u = drop(sec)
        out |= {
            "drop_v": u,
            "drop_percent": 100 * u / u0,
            "line_drop_v": u * (math.sqrt(3) if b == 1 else 1),
        }
    if p.get("limit_percent") is not None:
        lim = need(p, "limit_percent", None)
        floor = 100 * b * lam * ln * s_ * ib / u0
        if floor >= lim:
            out["min_section"] = None
            ctx.warn(f"The reactance alone gives {floor:.3g} %: no cross-section meets {lim} %.")
        else:
            exact = b * RHO1[mat] * ln * c * ib / (lim / 100 * u0 - b * lam * ln * s_ * ib)
            out["min_section_exact"] = exact
            out["min_section"] = next((s for s in SECTIONS if s >= exact - 1e-12), None)
    if len(out) == 1:
        raise _bad(
            "Give params.section (the drop) and/or params.limit_percent (the smallest section)."
        )
    ctx.formula = (
        "IEC 60364-5-52 Annex G: u = b (rho1 L / S cos phi + lambda L sin phi) I_B, b = 1 three-phase (u phase to "
        "neutral), 2 single-phase; rho1 = 0.0225 (Cu), 0.036 (Al) ohm mm^2/m; lambda = 0.08 mohm/m; du = 100 u / U0. "
        "Table G.52.1: public LV supply 3 % lighting, 5 % other uses"
    )
    ctx.formatted = (
        "; ".join(f"{k} = {fmt_sig(v, 6)}" for k, v in out.items() if isinstance(v, float)) + "."
    )
    return out


# ------------------------------------------------------------------ short_circuit


@op("short_circuit", ("voltage", "network_power", "transformer_power", "transformer_uk", "transformer_losses",
                      "length", "section", "material", "pe_section", "reactance_per_m", "c_factor", "fault_time",
                      "insulation"))  # fmt: skip
def _short(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    un = _opt(p, "voltage", "voltage", 400.0)
    cmax = _opt(p, "c_factor", None, 1.05)
    cmin = 0.95
    z = complex(0, 0)
    parts: dict[str, Any] = {}
    if p.get("network_power") is not None:
        skq = need(p, "network_power", "apparent_power")
        zq = cmax * un * un / skq
        xq = 0.995 * zq
        zqc = complex(0.1 * xq, xq)
        parts["z_network"] = [zqc.real, zqc.imag]
        z += zqc
    if p.get("transformer_power") is not None:
        sr = need(p, "transformer_power", "apparent_power")
        uk = need(p, "transformer_uk", None) / 100
        pk = _opt(p, "transformer_losses", "power", 0.0, positive=False)
        zt = uk * un * un / sr
        rt = pk * un * un / sr / sr
        if rt >= zt:
            raise _bad(
                "The load losses give R_T >= Z_T: check transformer_losses and transformer_uk."
            )
        xt = math.sqrt(zt * zt - rt * rt)
        kt = 0.95 * cmax / (1 + 0.6 * xt / (un * un / sr))
        ztc = complex(rt, xt) * kt
        parts |= {"z_transformer": [ztc.real, ztc.imag], "k_t": kt}
        z += ztc
    zl = complex(0, 0)
    mat = choice(p, "material", ("copper", "aluminium"), "copper")
    if p.get("length") is not None:
        ln, sec = need(p, "length", "length"), _mm2(p, "section")
        lam = _opt(p, "reactance_per_m", None, 0.08e-3)
        zl = complex(RHO20[mat] * ln / sec, lam * ln)
        parts["z_line"] = [zl.real, zl.imag]
        z += zl
    if z == 0:
        raise _bad(
            "Give at least one impedance: network_power, transformer_power with transformer_uk, or a line."
        )
    ik3 = cmax * un / (math.sqrt(3) * abs(z))
    kappa = 1.02 + 0.98 * math.exp(-3 * z.real / z.imag) if z.imag > 0 else 2.0
    out: dict[str, Any] = parts | {
        "z_total": [z.real, z.imag],
        "ik3": ik3,
        "kappa": kappa,
        "ip": kappa * math.sqrt(2) * ik3,
    }
    if p.get("length") is not None and p.get("pe_section") is not None:
        ins = choice(p, "insulation", ("pvc", "xlpe"), "pvc")
        hot = 1 + ALPHA[mat] * (T_MAX[ins] - 20)  # conductors at the maximum operating temperature
        rpe = RHO20[mat] * need(p, "length", "length") / _mm2(p, "pe_section") * hot
        zloop = (z - zl) + complex(zl.real * hot, zl.imag) + complex(rpe, zl.imag)
        out |= {
            "ik1_min": cmin * un / math.sqrt(3) / abs(zloop),
            "z_loop": [zloop.real, zloop.imag],
        }
    if p.get("fault_time") is not None:
        t = need(p, "fault_time", "time")
        ins = choice(p, "insulation", ("pvc", "xlpe"), "pvc")
        k = K_ADIABATIC[(mat, ins)]
        out |= {"k": k, "min_section_adiabatic": ik3 * math.sqrt(t) / k}
        if p.get("section") is not None:
            out["withstands"] = (k * _mm2(p, "section")) ** 2 >= ik3 * ik3 * t
    ctx.formula = (
        'IEC 60909-0: I"k3 = c Un / (sqrt 3 |Z|); feeder Z_Q = c Un^2 / S"kQ, X_Q = 0.995 Z_Q, R_Q = 0.1 X_Q; transformer '
        "Z_T = u_k Un^2 / S_r, R_T = P_k Un^2 / S_r^2, K_T = 0.95 c / (1 + 0.6 x_T); line R20 L / S + j lambda L; kappa = "
        '1.02 + 0.98 e^(-3R/X), ip = kappa sqrt 2 I"k; I"k1 min ~ 0.95 U0 / |Z_up + Z_line,hot + Z_PE,hot| (simplified '
        "loop, Dyn transformer); adiabatic S >= I sqrt(t) / k (IEC 60364-4-43)"
    )
    ctx.formatted = f'I"k3 = {fmt_sig(ik3 / 1000, 5)} kA, ip = {fmt_sig(out["ip"] / 1000, 5)} kA.'
    return out


# ------------------------------------------------------------------ power_factor_correction


@op("power_factor_correction", ("power", "cos_phi", "target_cos_phi", "voltage", "frequency", "connection",
                                "short_circuit_power"))  # fmt: skip
def _pfc(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pw = need(p, "power", "power")
    c1, c2 = _pf(p, "cos_phi"), _pf(p, "target_cos_phi", 0.95)
    if c2 < c1:
        raise _bad("target_cos_phi must be at least cos_phi.")
    t1, t2 = math.tan(math.acos(c1)), math.tan(math.acos(c2))
    qc = pw * (t1 - t2)
    u = _opt(p, "voltage", "voltage", 400.0)
    f = _opt(p, "frequency", "frequency", 50.0)
    conn = choice(p, "connection", ("delta", "star", "single_phase"), "delta")
    w = 2 * math.pi * f
    # star: U line to line, U / sqrt 3 per capacitor, same C as single phase
    cap = qc / (3 * w * u * u) if conn == "delta" else qc / (w * u * u)
    i_ratio = c1 / c2
    out: dict[str, Any] = {
        "q_before": pw * t1,
        "q_after": pw * t2,
        "q_capacitor": qc,
        "capacitance_per_unit": cap,
        "s_before": pw / c1,
        "s_after": pw / c2,
        "current_ratio": i_ratio,
        "loss_ratio": i_ratio**2,
    }
    if p.get("short_circuit_power") is not None:
        out["resonance_harmonic"] = (
            math.sqrt(need(p, "short_circuit_power", "apparent_power") / qc) if qc > 0 else None
        )
    ctx.formula = (
        "Qc = P (tan phi1 - tan phi2); delta C = Qc / (3 w U^2) per capacitor, star C = Qc / (w U^2) (U line to line), "
        "single phase C = Qc / (w U^2); line current x cos1 / cos2, losses x (cos1 / cos2)^2; parallel resonance at the "
        'harmonic h = sqrt(S"k / Qc)'
    )
    ctx.formatted = (
        f"Qc = {fmt_sig(qc / 1000, 6)} kvar, C = {fmt_sig(cap * 1e6, 6)} uF per capacitor."
    )
    return out


# ------------------------------------------------------------------ overload_protection


@op("overload_protection", ("design_current", "rated_current", "tabulated_iz", "ambient", "reference_ambient",
                            "insulation", "grouping_factor", "other_factor", "i2_ratio"))  # fmt: skip
def _overload(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    ib, inn = need(p, "design_current", "current"), need(p, "rated_current", "current")
    iz_tab = need(p, "tabulated_iz", "current")
    ins = choice(p, "insulation", ("pvc", "xlpe"), "pvc")
    ta = _opt(p, "ambient", None, 30.0, positive=False)
    tref = _opt(p, "reference_ambient", None, 30.0, positive=False)
    tmax = T_MAX[ins]
    if ta >= tmax:
        raise _bad(f"The ambient {ta} C reaches the insulation limit {tmax} C.")
    k_t = math.sqrt((tmax - ta) / (tmax - tref))
    kg = _opt(p, "grouping_factor", None, 1.0)
    ko = _opt(p, "other_factor", None, 1.0)
    iz = iz_tab * k_t * kg * ko
    i2r = _opt(p, "i2_ratio", None, 1.45)  # circuit-breakers to IEC 60898 / 60947-2: I2 = 1.45 In
    i2 = i2r * inn
    out = {
        "k_temperature": k_t,
        "iz": iz,
        "i2": i2,
        "ib_le_in": ib <= inn,
        "in_le_iz": inn <= iz,
        "i2_le_1_45_iz": i2 <= 1.45 * iz + 1e-12,
        "coordinated": ib <= inn <= iz and i2 <= 1.45 * iz + 1e-12,
        "conductor_temperature_at_ib": ta + (tmax - ta) * (ib / iz) ** 2,
    }
    ctx.formula = (
        "IEC 60364-4-43 433.1: I_B <= I_n <= I_z and I_2 <= 1.45 I_z; I_z = I_z,table x k_theta x k_group x k_other; "
        "k_theta = sqrt((theta_max - theta_amb) / (theta_max - theta_ref)) (the rule behind table B.52.14); "
        "conductor temperature theta_amb + (theta_max - theta_amb)(I_B / I_z)^2"
    )
    ctx.formatted = f"I_z = {fmt_sig(iz, 5)} A, coordinated: {out['coordinated']}."
    return out


# ------------------------------------------------------------------ earth_electrode


@op("earth_electrode", ("electrode", "resistivity", "length", "diameter", "radius", "area", "count", "spacing",
                        "rcd_current", "touch_limit"))  # fmt: skip
def _earth(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "electrode", ("rod", "hemisphere", "plate"), "rod")
    allowed = {
        "rod": {"length", "diameter", "count", "spacing"},
        "hemisphere": {"radius"},
        "plate": {"area"},
    }[kind]
    only(p, kind, allowed | {"resistivity", "rcd_current", "touch_limit"}, "electrode")
    rho = need(p, "resistivity", None)  # ohm m
    if kind == "rod":
        ln = need(p, "length", "length")
        a = need(p, "diameter", "length") / 2
        r1 = rho / (2 * math.pi * ln) * (math.log(4 * ln / a) - 1)
        n = integer(p, "count") if p.get("count") is not None else 1
        r = r1
        if n > 1:
            s = need(p, "spacing", "length")
            if s < 2 * ln:
                ctx.warn(
                    "Rods closer than twice their length shield each other: the estimate is optimistic."
                )
            # rods in a line, mutual resistance rho / (2 pi d) between each pair (far-field)
            mutual = (
                sum(
                    rho / (2 * math.pi * abs(i - j) * s)
                    for i in range(n)
                    for j in range(n)
                    if i != j
                )
                / n
            )
            r = (r1 + mutual) / n
        ctx.formula = (
            "Dwight 1936: rod R = rho / (2 pi L) (ln(4 L / a) - 1), a = radius; n rods in a line: R = (R1 + mean mutual) / n "
            "with mutual rho / (2 pi d) (far field)"
        )
    elif kind == "hemisphere":
        r = rho / (2 * math.pi * need(p, "radius", "length"))
        ctx.formula = "hemisphere R = rho / (2 pi r)"
    else:
        r = rho / 4 * math.sqrt(math.pi / need(p, "area", "area"))
        ctx.formula = (
            "plate (disc of the same area on the surface) R = rho / (4 r) = rho / 4 sqrt(pi / A)"
        )
    out: dict[str, Any] = {"resistance": r}
    if p.get("rcd_current") is not None:
        idn = need(p, "rcd_current", "current")
        ul = _opt(p, "touch_limit", "voltage", 50.0)
        out |= {"touch_voltage": r * idn, "tt_ok": r * idn <= ul, "max_resistance": ul / idn}
        ctx.formula += "; TT (IEC 60364-4-41 411.5.3): R_A I_dn <= 50 V"
    ctx.formatted = f"R = {fmt_sig(r, 5)} ohm."
    return out


# ------------------------------------------------------------------ disconnection_tn

_CURVE = {"B": 5, "C": 10, "D": 20}


@op("disconnection_tn", ("voltage", "rated_current", "curve", "length", "section", "pe_section", "material",
                         "source_impedance", "c_factor"))  # fmt: skip
def _tn(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    u0 = _opt(p, "voltage", "voltage", 230.0)
    inn = need(p, "rated_current", "current")
    curve = choice(p, "curve", tuple(_CURVE), "C")
    ia = _CURVE[curve] * inn
    mat = choice(p, "material", ("copper", "aluminium"), "copper")
    zsrc = _opt(p, "source_impedance", "electrical_resistance", 0.0, positive=False)
    c = _opt(p, "c_factor", None, 0.95)
    out: dict[str, Any] = {"ia": ia, "max_zs": c * u0 / ia}
    ctx.formatted = f"Max loop impedance {fmt_sig(out['max_zs'], 5)} ohm with curve {curve} {fmt_sig(inn, 4)} A."
    if p.get("section") is not None or p.get("length") is not None:  # D140: max_zs needs no cable
        sph = _mm2(p, "section")
        spe = _mm2(p, "pe_section") if p.get("pe_section") is not None else sph
        per_m = RHO1[mat] * (1 / sph + 1 / spe)  # 1.25 rho20, the conductor warm at the fault
        lmax = (c * u0 / ia - zsrc) / per_m
        out["max_length"] = lmax if lmax > 0 else 0.0
        if p.get("length") is not None:
            zs = zsrc + per_m * need(p, "length", "length")
            out |= {"zs": zs, "fault_current": c * u0 / zs, "disconnects": zs * ia <= c * u0}
        ctx.formatted += f" Max length {fmt_sig(out['max_length'], 5)} m."
    ctx.formula = (
        "IEC 60364-4-41 411.4.4: Z_s I_a <= c U0; I_a = 5, 10, 20 I_n for curves B, C, D (IEC 60898-1, upper limit); "
        "Z_s = Z_source + 1.25 rho20 L (1 / S_phase + 1 / S_PE); max length (c U0 / I_a - Z_source) / (1.25 rho20 (1/S + 1/S_PE))"
    )
    return out


# ------------------------------------------------------------------ cable_losses


@op(
    "cable_losses",
    ("system", "current", "length", "section", "material", "temperature", "hours", "price"),
)
def _losses(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    system = choice(p, "system", ("three_phase", "single_phase", "dc"), "three_phase")
    i, ln, sec = need(p, "current", "current"), need(p, "length", "length"), _mm2(p, "section")
    mat = choice(p, "material", ("copper", "aluminium"), "copper")
    t = _opt(p, "temperature", None, 20.0, positive=False)
    r = RHO20[mat] * (1 + ALPHA[mat] * (t - 20)) * ln / sec
    n = 3 if system == "three_phase" else 2
    loss = n * i * i * r
    out: dict[str, Any] = {"resistance_per_conductor": r, "power_loss": loss}
    if p.get("hours") is not None:
        e = loss * need(p, "hours", None) / 1000  # kWh
        out["energy_kwh"] = e
        if p.get("price") is not None:
            out["cost"] = e * need(p, "price", None, positive=False)
    ctx.formula = (
        "R = rho20 (1 + alpha (theta - 20)) L / S per conductor; "
        "losses n I^2 R, n = 3 three-phase, 2 single-phase or DC"
    )
    ctx.formatted = f"Losses {fmt_sig(loss, 5)} W."
    return out


# ------------------------------------------------------------------ lighting_lumen


@op("lighting_lumen", ("illuminance", "room_length", "room_width", "mounting_height", "lumens_per_luminaire",
                       "utilisation_factor", "maintenance_factor", "luminaire_power"))  # fmt: skip
def _lumen(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    e = need(p, "illuminance", None)  # lx
    lr, wr = need(p, "room_length", "length"), need(p, "room_width", "length")
    hm = qty(p, "mounting_height", "length", need=False)  # D140: only the room index needs it
    phi = need(p, "lumens_per_luminaire", None)
    uf = _pf(p, "utilisation_factor", 0.6)
    mf = _pf(p, "maintenance_factor", 0.8)
    area = lr * wr
    n = e * area / (phi * uf * mf)
    nn = math.ceil(n - 1e-9)
    out: dict[str, Any] = {
        "room_index": lr * wr / (hm * (lr + wr)) if hm else None,
        "area": area,
        "luminaires_exact": n,
        "luminaires": nn,
        "maintained_illuminance": nn * phi * uf * mf / area,
    }
    if p.get("luminaire_power") is not None:
        pw = need(p, "luminaire_power", "power")
        out |= {
            "power_density_w_m2": nn * pw / area,
            "power_density_per_100lx": nn * pw / area / (out["maintained_illuminance"] / 100),
        }
    ctx.formula = "lumen method: N = E A / (Phi UF MF); room index k = L W / (h_m (L + W)); UF from the luminaire table at k"
    ctx.formatted = f"{nn} luminaires, {fmt_sig(out['maintained_illuminance'], 5)} lx maintained."
    return out
