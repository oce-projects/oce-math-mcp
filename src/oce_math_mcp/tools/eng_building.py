"""eng_calc: room and building acoustics, building physics, level 27 (D136).

Inputs SI or [value, "unit"]; levels in dB, temperatures in C. Sources: W. C. Sabine (1900) and
C. F. Eyring (1930): T = 24 ln(10) V / (c A), A = sum S alpha (+ 4 m V air), Eyring
A = -S ln(1 - alpha_mean); room constant R = S alpha / (1 - alpha), L_p = L_W + 10 lg(Q / (4 pi r^2) + 4 / R),
critical distance sqrt(Q R / (16 pi)); EN 12354 / ISO 717 practice: mass law R = 20 lg(m f) - 47 dB
(field incidence), coincidence f_c = c^2 / (2 pi) sqrt(m' / B'), mass-air-mass resonance
f_0 = (1 / 2 pi) sqrt(rho c^2 (m1 + m2) / (d m1 m2)), composite R = -10 lg(sum S_i 10^(-R_i/10) / S);
ISO 16283 D_nT = D + 10 lg(T / 0.5 s); IEC 61672-1 A-weighting; ISO 9612 L_EX,8h; ISO 9613-2 point
source L_p = L_W - 20 lg r - 11 dB and Z. Maekawa (1968) barrier 10 lg(3 + 20 N); room modes
f = (c / 2) sqrt((nx/Lx)^2 + (ny/Ly)^2 + (nz/Lz)^2), Schroeder frequency 2000 sqrt(T / V); Helmholtz
resonator with end correction 0.85 r per flanged end, panel absorber f_0 = 60 / sqrt(m d);
ISO 6946 (U = 1 / (R_si + sum d / lambda + R_se), R_si 0.13 / 0.10 / 0.17, R_se 0.04 m^2 K/W);
ISO 13788 (Glaser: saturation pressure 610.5 exp(17.269 t / (237.3 + t)), 610.5 exp(21.875 t / (265.5 + t))
below 0 C, s_d = mu d, delta_0 = 2e-10 kg/(m s Pa), the vapour pressure line as the lower convex hull);
EN 12831 simplified: H_T = sum U A + sum psi l, H_V = 0.34 n V (W/K, V in m^3), heat-degree days.
"""

from __future__ import annotations

import math
from typing import Any

from ..envelope import Ctx
from ..errors import ToolError
from .common import yes_no
from .eng_base import celsius, choice, fmt_sig, need, only, op, qty, within

DELTA0 = 2.0e-10  # kg/(m s Pa), water vapour permeability of still air (ISO 13788)
RHO_C2_AIR = 1.204 * 343.2**2  # Pa, rho c^2 of air at 20 C


def _bad(msg: str, example: str | None = None) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _opt(
    p: dict[str, Any], key: str, kind: str | None, default: float, *, positive: bool = True
) -> float:
    v = qty(p, key, kind, positive=positive, need=False)
    return default if v is None else v


def _c(p: dict[str, Any]) -> float:
    if p.get("speed_of_sound") is not None:
        return need(p, "speed_of_sound", "velocity")
    t = celsius(p, "air_temperature", 20.0)
    return 331.3 * math.sqrt(1 + t / 273.15)


def _pairs(p: dict[str, Any], key: str, example: str) -> list[list[float]]:
    v = p.get(key)
    if not isinstance(v, list) or not v or not all(isinstance(r, list) and len(r) >= 2 for r in v):
        raise _bad(f"params.{key}: a list of rows.", example)
    for r in v:
        if not all(
            isinstance(x, int | float) and not isinstance(x, bool) and math.isfinite(x) for x in r
        ):
            raise _bad(f"params.{key}: numbers only.", example)
    return [[float(x) for x in r] for r in v]


def _lg(x: float) -> float:
    return math.log10(x)


# ------------------------------------------------------------------ reverberation_time


def _surfaces(n: int) -> list[str]:
    """Names of the n surfaces of a wall, from the inside: their temperatures were misread (D141)."""
    return [
        "inner surface",
        *(f"between layers {i} and {i + 1}" for i in range(1, n - 1)),
        "outer surface",
    ]


@op("reverberation_time", ("volume", "surfaces", "air_absorption", "speed_of_sound", "air_temperature", "sound_power_level",
                           "distance", "directivity"))  # fmt: skip
def _reverb(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    v = need(p, "volume", "volume")
    rows = _pairs(p, "surfaces", '{"surfaces": [[50, 0.05], [30, 0.6]]}')
    if any(not (r[0] > 0 and 0 <= r[1] <= 1) for r in rows):
        raise _bad("params.surfaces: rows [area m^2, absorption coefficient 0 to 1].")
    m = _opt(p, "air_absorption", None, 0.0, positive=False)  # 1/m (intensity)
    c = _c(p)
    s = sum(r[0] for r in rows)
    a_sab = sum(r[0] * r[1] for r in rows) + 4 * m * v
    am = sum(r[0] * r[1] for r in rows) / s
    k = 24 * math.log(10) / c
    out: dict[str, Any] = {"surface": s, "absorption_area": a_sab, "mean_alpha": am, "sabine_constant": k,
                           "t_sabine": k * v / a_sab}  # fmt: skip
    if am < 1:
        a_ey = -s * math.log(1 - am) + 4 * m * v
        out["t_eyring"] = k * v / a_ey
        rc = s * am / (1 - am)
        out["room_constant"] = rc
        q = _opt(p, "directivity", None, 1.0)
        out["critical_distance"] = math.sqrt(q * rc / (16 * math.pi))
        if p.get("sound_power_level") is not None:
            lw = need(p, "sound_power_level", None, positive=False)
            r = need(p, "distance", "length")
            out["spl_at_distance"] = lw + 10 * _lg(q / (4 * math.pi * r * r) + 4 / rc)
    ctx.formula = (
        "Sabine T = 24 ln10 V / (c A), A = sum S alpha + 4 m V; Eyring A = -S ln(1 - alpha_mean); room constant "
        "R = S alpha / (1 - alpha); L_p = L_W + 10 lg(Q / (4 pi r^2) + 4 / R); critical distance sqrt(Q R / (16 pi))"
    )
    ctx.formatted = f"T Sabine {fmt_sig(out['t_sabine'], 4)} s."
    return out


# ------------------------------------------------------------------ sound_insulation


@op("sound_insulation", ("surface_mass", "frequency", "thickness", "youngs_modulus", "poisson", "density",
                         "mass_2", "cavity", "elements", "partition_area", "receiving_volume", "receiving_t",
                         "source_level", "speed_of_sound"))  # fmt: skip
def _insulation(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    c = need(p, "speed_of_sound", "velocity") if p.get("speed_of_sound") is not None else 343.0
    if p.get("surface_mass") is not None:
        m1 = need(p, "surface_mass", None)  # kg/m^2
        if p.get("frequency") is not None:
            f = need(p, "frequency", "frequency")
            out["mass_law_r"] = 20 * _lg(m1 * f) - 47
        if p.get("mass_2") is not None:
            m2 = need(p, "mass_2", None)
            d = need(p, "cavity", "length")
            out["mass_air_mass_f0"] = math.sqrt(RHO_C2_AIR * (m1 + m2) / (d * m1 * m2)) / (
                2 * math.pi
            )
    if p.get("thickness") is not None:
        h = need(p, "thickness", "length")
        e = need(p, "youngs_modulus", "pressure")
        nu = within(p, "poisson", -1, 0.5, 0.2)
        rho = need(p, "density", "density")
        b = e * h**3 / (12 * (1 - nu * nu))
        out |= {
            "bending_stiffness": b,
            "coincidence_frequency": c * c / (2 * math.pi) * math.sqrt(rho * h / b),
        }
    if p.get("elements") is not None:
        rows = _pairs(p, "elements", '{"elements": [[10, 52], [2, 30]]}')
        st = sum(r[0] for r in rows)
        rc = -10 * _lg(sum(r[0] * 10 ** (-r[1] / 10) for r in rows) / st)
        out["composite_r"] = rc
        if p.get("partition_area") is not None or p.get("receiving_volume") is not None:
            sp = need(p, "partition_area", "area")
            vr = need(p, "receiving_volume", "volume")
            t = _opt(p, "receiving_t", "time", 0.5)
            a2 = 24 * math.log(10) / c * vr / t
            dd = rc - 10 * _lg(sp / a2)
            out |= {"level_difference": dd, "d_nt": dd + 10 * _lg(t / 0.5)}
            if p.get("source_level") is not None:
                out["receiving_level"] = need(p, "source_level", None, positive=False) - dd
    if not out:
        raise _bad(
            "Give surface_mass with frequency (mass law) or mass_2 and cavity, the plate data for the coincidence, or elements."
        )
    ctx.formula = (
        "mass law R = 20 lg(m' f) - 47 dB; double wall f0 = sqrt(rho c^2 (m1 + m2) / (d m1 m2)) / (2 pi); "
        "coincidence f_c = c^2 / (2 pi) sqrt(m' / B), B = E h^3 / (12 (1 - nu^2)); "
        "composite R = -10 lg(sum S_i 10^(-R_i/10) / S); "
        "D = R - 10 lg(S / A2), A2 from Sabine; D_nT = D + 10 lg(T / 0.5)"
    )
    ctx.formatted = "; ".join(f"{k} = {fmt_sig(v, 5)}" for k, v in out.items()) + "."
    return out


# ------------------------------------------------------------------ noise_levels


def _a_weight(f: float) -> float:
    f2 = f * f
    ra = (
        12194.0**2
        * f2
        * f2
        / ((f2 + 20.6**2) * math.sqrt((f2 + 107.7**2) * (f2 + 737.9**2)) * (f2 + 12194.0**2))
    )
    return 20 * _lg(ra) + 2.0


_OCT = tuple(
    1000 * 10 ** (0.3 * k) for k in range(-5, 5)
)  # exact base-10 octave centres, 31.6 Hz to 15.8 kHz (IEC 61260)


@op("noise_levels", ("mode", "band_levels", "bands", "segments", "sound_power_level", "distance", "directivity_db",
                     "source", "path_difference", "frequency", "speed_of_sound"))  # fmt: skip
def _noise(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mode = choice(p, "mode", ("a_weighting", "leq", "free_field", "barrier"))
    allowed = {
        "a_weighting": {"band_levels", "bands"},
        "leq": {"segments"},
        "free_field": {"sound_power_level", "distance", "directivity_db", "source"},
        "barrier": {"path_difference", "frequency", "speed_of_sound"},
    }[mode]
    only(p, mode, allowed)
    if mode == "a_weighting":
        lv = p.get("band_levels")
        bands = p.get("bands", list(_OCT[: len(lv)] if isinstance(lv, list) else []))
        if not (isinstance(lv, list) and isinstance(bands, list) and lv and len(lv) == len(bands)):
            raise _bad(
                "params.band_levels: dB per band; params.bands: the centre frequencies (exact octaves from 31.6 Hz by default)."
            )
        corr = [_a_weight(float(f)) for f in bands]
        la = 10 * _lg(sum(10 ** ((float(x) + k) / 10) for x, k in zip(lv, corr, strict=True)))
        lz = 10 * _lg(sum(10 ** (float(x) / 10) for x in lv))
        out: dict[str, Any] = {"la": la, "lz": lz, "a_corrections": corr}
        ctx.formula = (
            "IEC 61672-1: A(f) = 20 lg R_A(f) + 2.00 dB; L_A = 10 lg sum 10^((L_i + A_i)/10)"
        )
    elif mode == "leq":
        rows = _pairs(
            p, "segments", '{"segments": [[85, 4], [92, 1], [70, 3]]}'
        )  # [level dB, hours]
        tt = sum(r[1] for r in rows)
        if tt <= 0:
            raise _bad("params.segments: the durations must add up to more than 0.")
        leq = 10 * _lg(sum(r[1] * 10 ** (r[0] / 10) for r in rows) / tt)
        out = {"leq": leq, "duration_h": tt, "lex_8h": leq + 10 * _lg(tt / 8)}
        ctx.formula = (
            "L_eq = 10 lg(sum t_i 10^(L_i/10) / T); L_EX,8h = L_eq + 10 lg(T / 8 h) (ISO 9612)"
        )
    elif mode == "free_field":
        lw = need(p, "sound_power_level", None, positive=False)
        r = need(p, "distance", "length")
        dq = _opt(p, "directivity_db", None, 0.0, positive=False)
        src = choice(p, "source", ("point", "point_on_ground", "line"), "point")
        if src == "line":  # lw per metre
            lp = lw - 10 * _lg(r) - 8 + dq
            ctx.formula = "line source: L_p = L_W' - 10 lg r - 8 dB (cylindrical spreading)"
        else:
            lp = lw - 20 * _lg(r) - (11 if src == "point" else 8) + dq
            ctx.formula = "point source: L_p = L_W - 20 lg r - 11 dB (free field), - 8 dB on a reflecting ground"
        out = {"spl": lp}
    else:
        dlt = need(p, "path_difference", "length", positive=False)
        f = need(p, "frequency", "frequency")
        c = need(p, "speed_of_sound", "velocity") if p.get("speed_of_sound") is not None else 343.0
        n = 2 * dlt * f / c
        att = 10 * _lg(3 + 20 * n) if n > -0.15 else 0.0
        out = {"fresnel_number": n, "attenuation": max(att, 0.0)}
        ctx.formula = (
            "Maekawa: N = 2 delta / lambda, attenuation 10 lg(3 + 20 N) dB (about 5 dB at N = 0)"
        )
    ctx.formatted = (
        "; ".join(f"{k} = {fmt_sig(v, 5)}" for k, v in out.items() if isinstance(v, float)) + "."
    )
    return out


# ------------------------------------------------------------------ room_modes


@op(
    "room_modes",
    (
        "length",
        "width",
        "height",
        "max_frequency",
        "reverberation",
        "speed_of_sound",
        "air_temperature",
    ),
)
def _modes(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    lx, ly, lz = (
        need(p, "length", "length"),
        need(p, "width", "length"),
        need(p, "height", "length"),
    )
    c = _c(p)
    fmax = _opt(p, "max_frequency", "frequency", 200.0)
    lim = [int(2 * fmax * d / c) for d in (lx, ly, lz)]
    if (lim[0] + 1) * (lim[1] + 1) * (lim[2] + 1) > 200_000:
        raise _bad("Too many modes: lower max_frequency.")
    modes = []
    for nx in range(lim[0] + 1):
        for ny in range(lim[1] + 1):
            for nz in range(lim[2] + 1):
                if nx == ny == nz == 0:
                    continue
                f = c / 2 * math.sqrt((nx / lx) ** 2 + (ny / ly) ** 2 + (nz / lz) ** 2)
                if f <= fmax:
                    kind = ("axial", "tangential", "oblique")[(nx > 0) + (ny > 0) + (nz > 0) - 1]
                    modes.append([f, nx, ny, nz, kind])
    modes.sort(key=lambda r: r[0])
    v = lx * ly * lz
    out: dict[str, Any] = {"modes": modes[:500], "count": len(modes), "lowest": modes[0][0] if modes else None,
                           "volume": v}  # fmt: skip
    if p.get("reverberation") is not None:
        out["schroeder_frequency"] = 2000 * math.sqrt(need(p, "reverberation", "time") / v)
    if len(modes) > 500:
        ctx.warn(f"{len(modes)} modes; the first 500 are listed.")
    ctx.formula = "rectangular room f = (c / 2) sqrt((nx/Lx)^2 + (ny/Ly)^2 + (nz/Lz)^2); Schroeder f_s = 2000 sqrt(T / V)"
    ctx.formatted = f"{len(modes)} modes up to {fmt_sig(fmax, 4)} Hz, lowest {fmt_sig(out['lowest'] or 0, 5)} Hz."
    return out


# ------------------------------------------------------------------ resonant_absorber


@op("resonant_absorber", ("kind", "neck_area", "neck_radius", "neck_length", "cavity_volume", "flanged",
                          "panel_mass", "air_gap", "porosity", "plate_thickness", "hole_diameter", "speed_of_sound"))  # fmt: skip
def _absorber(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", ("helmholtz", "panel", "perforated"))
    allowed = {
        "helmholtz": {"neck_area", "neck_radius", "neck_length", "cavity_volume", "flanged"},
        "panel": {"panel_mass", "air_gap"},
        "perforated": {"porosity", "plate_thickness", "hole_diameter", "air_gap"},
    }[kind]
    only(p, kind, allowed | {"speed_of_sound"}, "kind")
    c = need(p, "speed_of_sound", "velocity") if p.get("speed_of_sound") is not None else 343.0
    if kind == "helmholtz":
        r = need(p, "neck_radius", "length")
        s = need(p, "neck_area", "area") if p.get("neck_area") is not None else math.pi * r * r
        ln = need(p, "neck_length", "length", positive=False)
        fl = yes_no(p, "flanged", True)
        leff = ln + (1.7 if fl else 1.46) * r
        vol = need(p, "cavity_volume", "volume")
        f = c / (2 * math.pi) * math.sqrt(s / (vol * leff))
        out: dict[str, Any] = {"frequency": f, "effective_length": leff}
        ctx.formula = "Helmholtz f = c / (2 pi) sqrt(S / (V L_eff)), L_eff = L + 0.85 r per flanged end (0.61 r unflanged)"
    elif kind == "panel":
        m, d = need(p, "panel_mass", None), need(p, "air_gap", "length")
        out = {
            "frequency": math.sqrt(RHO_C2_AIR / (m * d)) / (2 * math.pi),
            "rule_60": 60 / math.sqrt(m * d),
        }
        ctx.formula = "panel absorber f0 = sqrt(rho c^2 / (m' d)) / (2 pi) ~ 60 / sqrt(m' d)"
    else:
        eps = need(p, "porosity", None)
        if not 0 < eps < 1:
            raise _bad("params.porosity: open area fraction between 0 and 1.")
        t, dh, d = (
            need(p, "plate_thickness", "length"),
            need(p, "hole_diameter", "length"),
            need(p, "air_gap", "length"),
        )
        leff = t + 0.8 * dh
        out = {
            "frequency": c / (2 * math.pi) * math.sqrt(eps / (leff * d)),
            "effective_thickness": leff,
        }
        ctx.formula = "perforated panel f = c / (2 pi) sqrt(epsilon / ((t + 0.8 d_hole) D))"
    ctx.formatted = f"Resonance {fmt_sig(out['frequency'], 5)} Hz."
    return out


# ------------------------------------------------------------------ u_value

_RSI = {"horizontal": 0.13, "upward": 0.10, "downward": 0.17}


@op("u_value", ("layers", "heat_flow", "rsi", "rse", "area", "inside", "outside"))
def _u(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rows = _pairs(
        p, "layers", '{"layers": [[0.015, 0.7], [0.3, 0.25], [0.1, 0.035]]}'
    )  # [thickness m, lambda]
    flow = choice(p, "heat_flow", tuple(_RSI), "horizontal")
    rsi = _opt(p, "rsi", None, _RSI[flow])
    rse = _opt(p, "rse", None, 0.04)
    rs = [r[0] / r[1] for r in rows]
    rt = rsi + sum(rs) + rse
    u = 1 / rt
    out: dict[str, Any] = {"layer_r": rs, "r_total": rt, "u": u}
    if p.get("inside") is not None:
        ti, te = celsius(p, "inside"), celsius(p, "outside")
        q = u * (ti - te)
        temps = [ti - q * rsi]
        for r in rs:
            temps.append(temps[-1] - q * r)
        out |= {
            "heat_flux": q,
            "interface_names": _surfaces(len(temps)),
            "interface_temperatures": temps,
            "inner_surface_temperature": temps[0],
        }
        if p.get("area") is not None:
            out["heat_loss"] = q * need(p, "area", "area")
    ctx.formula = "ISO 6946: U = 1 / (R_si + sum d / lambda + R_se), R_si 0.13 horizontal, 0.10 up, 0.17 down, R_se 0.04 m^2 K/W"
    ctx.formatted = f"U = {fmt_sig(u, 4)} W/(m^2 K)."
    return out


# ------------------------------------------------------------------ glaser_condensation


def _psat(t: float) -> float:
    return (
        610.5 * math.exp(17.269 * t / (237.3 + t))
        if t >= 0
        else 610.5 * math.exp(21.875 * t / (265.5 + t))
    )


@op("glaser_condensation", ("layers", "inside", "outside", "inside_rh", "outside_rh", "rsi", "rse"))
def _glaser(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rows = _pairs(p, "layers", '{"layers": [[0.015, 0.7, 10], [0.3, 0.25, 8], [0.1, 0.035, 1]]}')
    if any(len(r) != 3 or r[0] <= 0 or r[1] <= 0 or r[2] <= 0 for r in rows):
        raise _bad("params.layers: rows [thickness m, lambda W/(m K), mu], from inside to outside.")
    ti, te = celsius(p, "inside"), celsius(p, "outside")
    phi_i, phi_e = _opt(p, "inside_rh", None, 0.5), _opt(p, "outside_rh", None, 0.8)
    if not (phi_i <= 1 and phi_e <= 1):
        raise _bad("Relative humidities as fractions 0 to 1.")
    rsi, rse = (
        _opt(p, "rsi", None, 0.25),
        _opt(p, "rse", None, 0.04),
    )  # ISO 13788 uses R_si 0.25 for this check
    rs = [r[0] / r[1] for r in rows]
    q = (ti - te) / (rsi + sum(rs) + rse)
    temps = [ti - q * rsi]
    for r in rs:
        temps.append(temps[-1] - q * r)
    sd = [r[0] * r[2] for r in rows]
    x = [0.0]
    for s in sd:
        x.append(x[-1] + s)
    ps = [_psat(t) for t in temps]
    pi_, pe = phi_i * _psat(ti), phi_e * _psat(te)
    # lower convex hull of (0, pi), the saturation points at the interfaces, (sd_total, pe)
    pts = [(0.0, pi_)] + [(x[k], ps[k]) for k in range(1, len(x) - 1)] + [(x[-1], pe)]
    hull: list[tuple[float, float]] = []
    for pt in pts:
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            if (x2 - x1) * (pt[1] - y1) - (y2 - y1) * (pt[0] - x1) <= 0:
                hull.pop()
            else:
                break
        hull.append(pt)
    planes = []
    for k in range(1, len(hull) - 1):
        (xa, ya), (xb, yb), (xc, yc) = hull[k - 1], hull[k], hull[k + 1]
        g = DELTA0 * ((ya - yb) / (xb - xa) - (yb - yc) / (xc - xb))  # kg/(m^2 s)
        idx = x.index(xb)
        planes.append(
            {
                "interface": idx,
                "sd_from_inside": xb,
                "temperature": temps[idx],
                "rate_g_m2_h": g * 3600 * 1000,
            }
        )
    pv = []
    for xs in x:
        for k in range(len(hull) - 1):
            if hull[k][0] <= xs <= hull[k + 1][0]:
                (xa, ya), (xb, yb) = hull[k], hull[k + 1]
                pv.append(ya + (yb - ya) * (xs - xa) / (xb - xa) if xb > xa else ya)
                break
    out: dict[str, Any] = {
        "interface_names": _surfaces(len(temps)),
        "interface_temperatures": temps,
        "saturation_pressures": ps,
        "vapour_pressures": pv,
        "sd": sd,
        "condensation": bool(planes),
        "planes": planes,
        "inner_surface_rh": pi_ / ps[0],
    }
    ctx.formula = (
        "ISO 13788 Glaser: temperatures from R = d / lambda (R_si 0.25, R_se 0.04); p_sat = 610.5 exp(17.269 t / (237.3 + t)) "
        "(21.875, 265.5 below 0 C); s_d = mu d; the vapour line is the lower convex hull of p_i, p_sat at the interfaces "
        "and p_e; condensation at its corners, rate delta_0 (slope in - slope out), delta_0 = 2e-10 kg/(m s Pa)"
    )
    ctx.formatted = f"Condensation: {bool(planes)}" + (
        f" at interface {planes[0]['interface']}." if planes else "."
    )
    return out


# ------------------------------------------------------------------ building_heat_load


@op(
    "building_heat_load",
    (
        "elements",
        "bridges",
        "air_changes",
        "volume",
        "inside",
        "outside",
        "degree_days",
        "ground",
        "recovery",
    ),
)
def _heat_load(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    els = _pairs(p, "elements", '{"elements": [[120, 0.25], [20, 1.3]]}')  # [area m^2, U]
    ht = sum(r[0] * r[1] for r in els)
    if p.get("bridges") is not None:
        ht += sum(
            r[0] * r[1] for r in _pairs(p, "bridges", '{"bridges": [[40, 0.1]]}')
        )  # [length m, psi]
    n = _opt(p, "air_changes", None, 0.5, positive=False)
    v = need(p, "volume", "volume")
    saved = _opt(p, "recovery", None, 0.0, positive=False)
    if not 0 <= saved < 1:
        raise ToolError(
            "INVALID_ARGUMENT",
            "params.recovery is the share of heat saved by the exchanger: 0.8 for 80 %.",
        )
    hv = 0.34 * n * v * (1 - saved)
    slab: dict[str, Any] = {}
    if p.get("ground") is not None:  # slab on the ground, EN ISO 13370
        g = p["ground"]
        if not isinstance(g, dict) or set(g) - {"area", "perimeter", "R", "wall"}:
            raise ToolError(
                "INVALID_ARGUMENT",
                'params.ground: {"area": 80, "perimeter": 36, "R": 2.5, "wall": 0.3}.',
            )
        a = need(g, "area", "area")
        ratio = 2 * a / need(g, "perimeter", "length")
        thick = _opt(g, "wall", "length", 0.3) + 2.0 * (
            0.17 + _opt(g, "R", None, 0.0, positive=False) + 0.04
        )
        u = (
            4 / (math.pi * ratio + thick) * math.log(math.pi * ratio / thick + 1)
            if thick < ratio
            else 2 / (0.457 * ratio + thick)
        )
        slab = {"U_ground": u}
        ht += u * a
    out: dict[str, Any] = {"h_transmission": ht, "h_ventilation": hv, "h_total": ht + hv, **slab}
    if p.get("inside") is not None:
        dt = celsius(p, "inside") - celsius(p, "outside")
        out["design_load"] = (ht + hv) * dt
    if p.get("degree_days") is not None:
        out["annual_energy_kwh"] = 24 * need(p, "degree_days", None) * (ht + hv) / 1000
    ctx.formula = (
        "EN 12831 simplified: H_T = sum U A + sum psi l; H_V = 0.34 n V W/K; "
        "load (H_T + H_V)(theta_i - theta_e); energy 24 HDD H / 1000 kWh; slab on the ground by EN ISO 13370, soil 2 W/mK"
    )
    ctx.formatted = "; ".join(f"{k} = {fmt_sig(v, 5)}" for k, v in out.items()) + "."
    return out
