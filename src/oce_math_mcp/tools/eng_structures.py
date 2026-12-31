"""eng_calc: members and actions of buildings (D187).

Formulas and small tables of the Eurocodes: EN 1993-1-1 (6.2, 6.3, annex B) for steel, EN 1991-1-4 (7.2) for wind, EN 1998-1
(3.2.2, 4.3.3.2) and the Italian NTC 2018 for earthquakes, EN 1992-1-1 (6.4, 7.3, 7.4, 8.4) for concrete, EN 1995-1-1 (6.1.5, 6.3,
6.5, 8.2) for timber, EN 1996-1-1 (6.1) for masonry; piles by the alpha and beta methods.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need, qty
from .eng_constructions import _LAW  # pyright: ignore[reportPrivateUsage]
from .eng_design import number, op, sentence, share
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt
from .eng_profiles import _by_name, _class  # pyright: ignore[reportPrivateUsage]

_G = 9.80665
_ALPHA = {"a0": 0.13, "a": 0.21, "b": 0.34, "c": 0.49, "d": 0.76}


def _chi(lam: float, alpha: float) -> float:
    phi = 0.5 * (1 + alpha * (lam - 0.2) + lam * lam)
    return 1.0 if lam <= 0.2 else min(1.0, 1 / (phi + math.sqrt(phi * phi - lam * lam)))


def _signed(p: dict[str, Any], key: str, default: float) -> float:
    v = qty(p, key, None, positive=False, default=default)
    assert v is not None
    return v


# ------------------------------------------------------------------ steel


@op(
    "steel_member",
    (
        "profile",
        "fy",
        "L",
        "L_y",
        "L_z",
        "L_LT",
        "N",
        "M_y",
        "M_z",
        "V",
        "psi",
        "C1",
        "C2",
        "z_g",
        "C_m",
        "gamma_M0",
        "gamma_M1",
        "E",
    ),
)
def _steel(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if not isinstance(p.get("profile"), str):
        raise _bad(
            "params.profile is the name of an I section.",
            '{"profile": "IPE 200", "fy": [235, "MPa"], "L": 4, "M_y": 20000}',
        )
    name, size, s = _by_name(p["profile"], False)
    if name.split()[0] not in ("IPE", "HEA", "HEB", "HEM", "HEAA"):
        raise _bad(
            "steel_member checks IPE and HE sections; for tubes in compression column_resistance."
        )
    fy, length = need(p, "fy", "pressure"), need(p, "L", "length")
    if fy > 460e6 + 1:
        raise _bad("Steel up to S460.")
    e, shear = number(p, "E", "pressure", 210e9), number(p, "E", "pressure", 210e9) / 2.6
    g0, g1 = number(p, "gamma_M0", None, 1.0), number(p, "gamma_M1", None, 1.0)
    n, my, mz, v = (
        _opt(p, k, d, 0.0)
        for k, d in (("N", "force"), ("M_y", "torque"), ("M_z", "torque"), ("V", "force"))
    )
    if not (n or my or mz or v):
        raise _bad("Give at least one of N (compression), M_y, M_z, V, with their partial factors.")
    bend, press = _class(size, name.split()[0], fy)
    rank = max(bend if my or mz else 1, press if n else 1)
    if rank == 4:
        raise _bad(
            f"{name} is of class 4 here: its web buckles before it yields. A stockier section."
        )
    plastic = rank <= 2
    wy, wz = (s["Wpl_y"], s["Wpl_z"]) if plastic else (s["Wel_y"], s["Wel_z"])
    h, b, tw, tf, r, a = size["h"], size["b"], size["tw"], size["tf"], size["r"], s["A"]
    av = max(a - 2 * b * tf + (tw + 2 * r) * tf, (h - 2 * tf) * tw)
    vrd = av * fy / math.sqrt(3) / g0
    rho = max(0.0, 2 * v / vrd - 1) ** 2 if v > 0.5 * vrd else 0.0
    if v > vrd:
        rho = 1.0
    nrd, mzrd = a * fy / g0, wz * fy / g0
    myrd = (wy - rho * ((h - 2 * tf) * tw) ** 2 / (4 * tw)) * fy / g0
    # section: moments reduced by the axial force (6.2.9)
    x = n / nrd
    if plastic and x < 1:
        q = min((a - 2 * b * tf) / a, 0.5)
        small = n <= 0.25 * nrd and n <= 0.5 * (h - 2 * tf) * tw * fy / g0
        mny = myrd if small else min(myrd, myrd * (1 - x) / (1 - 0.5 * q))
        mnz = (
            mzrd
            if n <= (h - 2 * tf) * tw * fy / g0 or x <= q
            else mzrd * (1 - ((x - q) / (1 - q)) ** 2)
        )
        section = (
            max(x, (my / mny) ** 2 + (mz / mnz) ** max(1.0, 5 * x))
            if my and mz
            else max(x, my / mny, mz / mnz)
        )
    else:
        section = x + my / myrd + mz / mzrd
    # buckling
    ly, lz = number(p, "L_y", "length", length), number(p, "L_z", "length", length)
    slim = h / b > 1.2
    cy, cz = ("a", "b") if slim else ("b", "c")
    if max(tf, 0) > (0.040 if slim else 0.100):
        cy, cz = ("b", "c") if slim else ("d", "d")
    lam_y = math.sqrt(a * fy * ly**2 / (math.pi**2 * e * s["Iy"]))
    lam_z = math.sqrt(a * fy * lz**2 / (math.pi**2 * e * s["Iz"]))
    xy, xz = _chi(lam_y, _ALPHA[cy]), _chi(lam_z, _ALPHA[cz])
    psi = _signed(p, "psi", 1.0)
    if not -1 <= psi <= 1:
        raise _bad("params.psi, the ratio of the moments at the ends, is from -1 to 1.")
    c1 = number(p, "C1", None, min(1.77 - 1.04 * psi + 0.27 * psi**2, 2.6))
    lt = number(p, "L_LT", "length", lz)
    pull = _opt(p, "C2", None, 0.0) * (qty(p, "z_g", "length", positive=False, default=0.0) or 0.0)
    base = math.pi**2 * e * s["Iz"] / lt**2
    mcr = c1 * base * (math.sqrt(s["Iw"] / s["Iz"] + shear * s["It"] / base + pull**2) - pull)
    lam_lt = math.sqrt(wy * fy / mcr)
    xlt = _chi(lam_lt, _ALPHA["a" if h / b <= 2 else "b"])
    mb = xlt * wy * fy / g1
    ny, nz = n * g1 / (xy * a * fy), n * g1 / (xz * a * fy)
    cm = number(p, "C_m", None, max(0.6 + 0.4 * psi, 0.4) if p.get("psi") is not None else 0.95)
    if plastic:
        kyy = min(cm * (1 + (lam_y - 0.2) * ny), cm * (1 + 0.8 * ny))
        kzz = min(cm * (1 + (2 * lam_z - 0.6) * nz), cm * (1 + 1.4 * nz))
        kyz = 0.6 * kzz
        floor = 1 - 0.1 / (max(cm, 0.4) - 0.25) * nz
        kzy = (
            min(0.6 + lam_z, 1 - 0.1 * lam_z / (max(cm, 0.4) - 0.25) * nz)
            if lam_z < 0.4
            else max(1 - 0.1 * lam_z / (max(cm, 0.4) - 0.25) * nz, floor)
        )
    else:
        kyy = min(cm * (1 + 0.6 * lam_y * ny), cm * (1 + 0.6 * ny))
        kzz = min(cm * (1 + 0.6 * lam_z * nz), cm * (1 + 0.6 * nz))
        kyz = kzz
        kzy = max(
            1 - 0.05 * lam_z / (max(cm, 0.4) - 0.25) * nz, 1 - 0.05 / (max(cm, 0.4) - 0.25) * nz
        )
    mzb = wz * fy / g1
    first = ny + kyy * my / mb + kyz * mz / mzb
    second = nz + kzy * my / mb + kzz * mz / mzb
    out: dict[str, Any] = {
        "section_class": rank,
        "N_Rd": nrd,
        "M_y_Rd": myrd,
        "M_z_Rd": mzrd,
        "V_Rd": vrd,
        "chi_y": xy,
        "chi_z": xz,
        "N_b_Rd": min(xy, xz) * a * fy / g1,
        "M_cr": mcr,
        "lambda_LT": lam_lt,
        "chi_LT": xlt,
        "M_b_Rd": mb,
        "section_utilisation": max(section, v / vrd),
        "buckling_utilisation": max(first, second),
    }
    use = max(out["section_utilisation"], out["buckling_utilisation"])
    out |= {"utilisation": use, "ok": use <= 1}
    _set(ctx, out, {"N_Rd V_Rd N_b_Rd": "N", "M_y_Rd M_z_Rd M_cr M_b_Rd": "N*m"})
    ctx.formula = (
        "N/(chi A fy) + k M_y/(chi_LT W fy) + k M_z/(W fy) <= 1 with k of annex B; M_cr = C1 pi^2 E Iz/L^2 "
        "(sqrt(Iw/Iz + L^2 G It/(pi^2 E Iz) + (C2 zg)^2) - C2 zg) "
        "(EN 1993-1-1, 6.2.9, 6.3)"
    )
    ctx.formatted = sentence(
        [
            f"{name}, class {rank}: used at {fmt_sig(100 * use, 4)} %"
            + ("" if use <= 1 else ", NOT enough"),
            f"bending resistance {fmt_sig(mb / 1e3, 4)} kN m with lateral buckling ({fmt_sig(myrd / 1e3, 4)} without)",
            f"compression {fmt_sig(out['N_b_Rd'] / 1e3, 4)} kN, shear {fmt_sig(vrd / 1e3, 4)} kN",
        ]
    )
    ctx.warn(
        "Loads with their partial factors. L_LT is the distance between points that hold the compressed flange. "
        "For a load on the top flange give C1 = 1.13, C2 = 0.45 and z_g = h/2."
    )
    ctx.warn(_LAW)
    return out


# ------------------------------------------------------------------ wind and earthquake

# EN 1991-1-4, values for 10 m2: walls (table 7.1), sharp flat roof (7.2), one pitch (7.3a), two pitches (7.4a)
_WALL = {
    "A": (-1.2, -1.2, -1.2),
    "B": (-0.8, -0.8, -0.8),
    "C": (-0.5, -0.5, -0.5),
    "D": (0.7, 0.8, 0.8),
    "E": (-0.3, -0.5, -0.7),
}
_FLAT = {"F": (-1.8, -1.8), "G": (-1.2, -1.2), "H": (-0.7, -0.7), "I": (-0.2, 0.2)}
_PITCH = (5.0, 15.0, 30.0, 45.0, 60.0, 75.0)
_ONE = {
    "low": {
        "F": ((-1.7, -0.9, -0.5, 0.0, 0.7, 0.8), (0.0, 0.2, 0.7, 0.7, 0.7, 0.8)),
        "G": ((-1.2, -0.8, -0.5, 0.0, 0.7, 0.8), (0.0, 0.2, 0.7, 0.7, 0.7, 0.8)),
        "H": ((-0.6, -0.3, -0.2, 0.0, 0.7, 0.8), (0.0, 0.2, 0.4, 0.6, 0.7, 0.8)),
    },
    "high": {
        "F": ((-2.3, -2.5, -1.1, -0.6, -0.5, -0.5),) * 2,
        "G": ((-1.3, -1.3, -0.8, -0.5, -0.5, -0.5),) * 2,
        "H": ((-0.8, -0.9, -0.8, -0.7, -0.5, -0.5),) * 2,
    },
}
_TWO = {
    **_ONE["low"],
    "I": ((-0.6, -0.4, -0.4, -0.2, -0.2, -0.2), (-0.6, 0.0, 0.0, 0.0, -0.2, -0.2)),
    "J": ((-0.6, -1.0, -0.5, -0.3, -0.3, -0.3), (0.2, 0.0, 0.0, 0.0, -0.3, -0.3)),
}


@op(
    "wind_pressure",
    (
        "q_p",
        "shape",
        "h",
        "b",
        "d",
        "pitch_deg",
        "wind_from",
        "inside",
        "solidity",
        "anchor_area",
        "anchor_resistance",
        "site_factor",
        "area",
    ),
)
def _wind(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    qp = need(p, "q_p", "pressure")
    kind = choice(
        p,
        "shape",
        ("walls", "flat_roof", "monopitch", "duopitch", "signboard", "scaffold"),
        "walls",
    )
    out: dict[str, Any] = {}
    if kind == "signboard":
        out |= {"force_coefficient": 1.8, "pressure": 1.8 * qp}
        text = [
            f"sign: {fmt_sig(1.8 * qp, 4)} N/m2 over its area, a quarter of the width off the middle"
        ]
        if p.get("area") is not None:
            out["force"] = 1.8 * qp * need(p, "area", "area")
            text.append(f"force {fmt_sig(out['force'], 4)} N")
    elif kind == "scaffold":
        full = share(p, "solidity")
        site = number(p, "site_factor", None, 1.0)
        out |= {
            "force_coefficient": 1.3 * full * site,
            "pressure": 1.3 * full * site * qp,
            "pressure_along": 0.1 * qp if full > 0.9 else 1.3 * full * site * qp,
        }
        text = [f"scaffold: {fmt_sig(out['pressure'], 4)} N/m2 of facade away from the wall"]
        if p.get("anchor_area") is not None:
            pull = out["pressure"] * need(p, "anchor_area", "area")
            out["anchor_force"] = pull
            text.append(f"each anchor holds {fmt_sig(pull / 1e3, 4)} kN")
            if p.get("anchor_resistance") is not None:
                out["ok"] = need(p, "anchor_resistance", "force") >= pull
                if not out["ok"]:
                    ctx.warn("The anchors are too few or too weak.")
        ctx.warn(
            "Couplers EN 74-1: right-angle couplers slip at 10 kN (class A) or 15 kN (class B), characteristic "
            "values. A net or a sheet needs far more anchors: it is a sail."
        )
    else:
        h, b, d = need(p, "h", "length"), need(p, "b", "length"), need(p, "d", "length")
        edge = min(b, 2 * h)
        inner = p.get("inside")
        insides = (0.2, -0.3) if inner is None else (_signed(p, "inside", 0.0),) * 2
        ratio = h / d
        if ratio > 5:
            raise _bad("Taller than five times its depth: a tower, with force coefficients.")
        pitch = 0.0
        if kind == "walls":
            zones = {z: (float(np.interp(ratio, (0.25, 1, 5), v)),) * 2 for z, v in _WALL.items()}
            lack = float(np.interp(ratio, (1, 5), (0.85, 1.0)))
            out["overall_pressure"] = lack * (zones["D"][0] - zones["E"][0]) * qp
            widths = {"A": edge / 5, "B": min(0.8 * edge, d - edge / 5), "C": max(0.0, d - edge)}
        elif kind == "flat_roof":
            zones, widths = _FLAT, {"F": edge / 4, "G": edge / 10, "H": edge / 2}
        else:
            pitch = (
                need(p, "pitch_deg", "angle")
                if isinstance(p.get("pitch_deg"), list)
                else need(p, "pitch_deg", None)
            )
            if not 5 <= pitch <= 75:
                raise _bad("params.pitch_deg from 5 to 75; below 5 use flat_roof.")
            source = (
                _TWO if kind == "duopitch" else _ONE[choice(p, "wind_from", ("low", "high"), "low")]
            )
            zones = {
                z: (float(np.interp(pitch, _PITCH, lo)), float(np.interp(pitch, _PITCH, hi)))
                for z, (lo, hi) in source.items()
            }
            widths = {"F": edge / 4, "G": edge / 10}
        rows = {
            z: {
                "cpe_min": lo,
                "cpe_max": hi,
                "net_min": (lo - max(insides)) * qp,
                "net_max": (hi - min(insides)) * qp,
            }
            for z, (lo, hi) in zones.items()
        }
        out |= {
            "zones": rows,
            "zone_widths": widths,
            "e": edge,
            "suction_max": min(r["net_min"] for r in rows.values()),
            "pressure_max": max(r["net_max"] for r in rows.values()),
        }
        worst = min(rows, key=lambda z: rows[z]["net_min"])
        text = [
            f"strongest suction {fmt_sig(-out['suction_max'], 4)} N/m2 in zone {worst}",
            f"strongest pressure {fmt_sig(out['pressure_max'], 4)} N/m2",
        ]
        if kind == "walls":
            text.append(f"on the whole building {fmt_sig(out['overall_pressure'], 4)} N/m2")
            ctx.warn(
                "A, B, C are strips of the side walls from the windward corner, D the windward wall, E the leeward one."
            )
        else:
            ctx.warn(
                "F: corners along the edge where the wind arrives, e/4 by e/10; G: the rest of that edge; H "
                "behind; I and J the leeward side (J the first e/10 after the ridge)."
            )
        ctx.warn(
            "Coefficients for areas of 10 m2 or more: screws, tiles and panels near the edges take up to 1.6 "
            "times as much. Check the wind from the other side and the gable too."
        )
        _set(ctx, out, {})
    units = {
        "pressure pressure_along overall_pressure suction_max pressure_max": "Pa",
        "force anchor_force": "N",
        "e": "m",
    }
    _set(ctx, out, units)
    if "zones" in out:
        ctx.units = {**(ctx.units or {}), "zones": "Pa, cpe without unit", "zone_widths": "m"}
    ctx.formula = (
        "w = q_p (c_pe - c_pi), c_pi +0.2 and -0.3, e = min(b, 2h) (EN 1991-1-4 tables 7.1 to 7.4a); "
        "scaffold 1.3 x solidity (EN 12811-1); sign 1.8 (7.4.3)"
    )
    ctx.formatted = sentence(text)
    ctx.warn("q_p is the peak_pressure of snow_wind_load. " + _LAW)
    return out


_SOIL1 = {
    "A": (1.0, 0.15, 0.4, 2.0),
    "B": (1.2, 0.15, 0.5, 2.0),
    "C": (1.15, 0.2, 0.6, 2.0),
    "D": (1.35, 0.2, 0.8, 2.0),
    "E": (1.4, 0.15, 0.5, 2.0),
}
_SOIL2 = {
    "A": (1.0, 0.05, 0.25, 1.2),
    "B": (1.35, 0.05, 0.25, 1.2),
    "C": (1.5, 0.1, 0.25, 1.2),
    "D": (1.8, 0.1, 0.3, 1.2),
    "E": (1.6, 0.05, 0.25, 1.2),
}


def _ntc(soil: str, ag: float, f0: float, tc: float) -> tuple[float, float]:
    """Amplification of the ground and T_C, NTC 2018 table 3.2.IV; ag in g."""
    a, b, lo, hi, k, m = {
        "A": (1.0, 0.0, 1.0, 1.0, 1.0, 0.0),
        "B": (1.4, 0.4, 1.0, 1.2, 1.10, -0.20),
        "C": (1.7, 0.6, 1.0, 1.5, 1.05, -0.33),
        "D": (2.4, 1.5, 0.9, 1.8, 1.25, -0.50),
        "E": (2.0, 1.1, 1.0, 1.6, 1.15, -0.40),
    }[soil]
    return min(hi, max(lo, a - b * f0 * ag)), k * tc**m * tc


@op(
    "seismic_load",
    (
        "a_g",
        "soil",
        "code",
        "spectrum",
        "q",
        "F0",
        "Tc_star",
        "topography",
        "masses",
        "heights",
        "T1",
        "structure",
        "importance",
    ),
)
def _quake(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    ag = need(p, "a_g", None) * number(p, "importance", None, 1.0)  # in g
    if ag > 1.5:
        raise _bad("params.a_g is the ground acceleration in g: 0.15, not m/s2.")
    soil = choice(p, "soil", tuple(_SOIL1), "C")
    q = number(p, "q", None, 1.5)
    if q < 1:
        raise _bad("params.q, the behaviour factor, is at least 1.")
    if choice(p, "code", ("ec8", "ntc"), "ec8") == "ntc":
        f0 = need(p, "F0", None)
        s, tc = _ntc(soil, ag, f0, need(p, "Tc_star", "time"))
        s *= number(p, "topography", None, 1.0)
        tb, td = tc / 3, 4 * ag + 1.6
    else:
        f0 = 2.5
        s, tb, tc, td = (
            _SOIL1 if choice(p, "spectrum", ("type1", "type2"), "type1") == "type1" else _SOIL2
        )[soil]
        s *= number(p, "topography", None, 1.0)

    def sd(t: float) -> float:
        if t < tb:
            v = (
                ag * s * (2 / 3 + t / tb * (f0 / q - 2 / 3))
                if p.get("code") != "ntc"
                else ag * s * (f0 / q * t / tb + (1 - t / tb))
            )
        elif t <= tc:
            v = ag * s * f0 / q
        elif t <= td:
            v = ag * s * f0 / q * tc / t
        else:
            v = ag * s * f0 / q * tc * td / t**2
        return max(v, 0.2 * ag) if t > tc else v

    out: dict[str, Any] = {
        "soil_factor": s,
        "T_B": tb,
        "T_C": tc,
        "T_D": td,
        "plateau": ag * s * f0 / q,
    }
    text = [
        f"plateau of the design spectrum {fmt_sig(out['plateau'], 4)} g from {fmt_sig(tb, 3)} to {fmt_sig(tc, 3)} s"
    ]
    if p.get("masses") is not None:
        m, z = _values(p, "masses", "mass"), _values(p, "heights", "length")
        if len(m) != len(z) or sorted(z) != z:
            raise _bad(
                "params.masses and heights: one value for each floor, from the ground up; heights above the "
                "foundation.",
                '{"a_g": 0.15, "masses": [120000, 90000], "heights": [3, 6]}',
            )
        if p.get("T1") is not None:
            t1 = need(p, "T1", "time")
        else:
            t1 = {"steel_frame": 0.085, "concrete_frame": 0.075, "walls": 0.05}[
                choice(p, "structure", ("steel_frame", "concrete_frame", "walls"), "walls")
            ] * z[-1] ** 0.75
        if t1 > min(4 * tc, 2.0):
            ctx.warn("The building is too flexible for this method: a modal analysis is needed.")
        lam = 0.85 if t1 <= 2 * tc and len(m) > 2 else 1.0
        total = math.fsum(m)
        base = sd(t1) * _G * total * lam
        moment = math.fsum(a * b for a, b in zip(m, z, strict=True))
        forces = [base * a * b / moment for a, b in zip(m, z, strict=True)]
        shears = [math.fsum(forces[i:]) for i in range(len(forces))]
        out |= {
            "T1": t1,
            "design_acceleration": sd(t1),
            "base_shear": base,
            "floor_forces": forces,
            "storey_shears": shears,
            "overturning_moment": math.fsum(a * b for a, b in zip(forces, z, strict=True)),
            "weight_share": base / total / _G,
        }
        text += [
            f"period {fmt_sig(t1, 3)} s, force at the base {fmt_sig(base / 1e3, 4)} kN, "
            f"{fmt_sig(100 * out['weight_share'], 3)} % of the weight"
        ]
    _set(
        ctx,
        out,
        {
            "T_B T_C T_D T1": "s",
            "plateau design_acceleration": "g",
            "base_shear floor_forces storey_shears": "N",
            "overturning_moment": "N*m",
        },
    )
    ctx.formula = (
        "Sd = ag S F0/q on the plateau, x Tc/T, x Tc Td/T^2, at least 0.2 ag; Fb = Sd m lambda; Fi = Fb zi "
        "mi/sum(z m); T1 = Ct H^0.75 (EN 1998-1; NTC 2018)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "a_g, F0 and Tc* belong to the place and the return period: official map. Masses: dead load and psi2 x "
        "live load. q above 1.5 only with the details of the standard. Regular buildings only."
    )
    ctx.warn(_LAW)
    return out


def _values(p: dict[str, Any], key: str, kind: str | None) -> list[float]:
    raw = p.get(key)
    if not isinstance(raw, list) or not 1 <= len(raw) <= 100:
        raise _bad(f"params.{key}: a list of numbers.")
    return [need({key: v}, key, kind) for v in raw]


# ------------------------------------------------------------------ concrete


@op(
    "concrete_service",
    (
        "b",
        "h",
        "d",
        "A_s",
        "A_s2",
        "d_2",
        "M",
        "f_ck",
        "bar_d",
        "cover",
        "creep",
        "L",
        "shape_k",
        "b_w",
        "h_f",
        "f_yk",
        "stress",
        "good_bond",
        "w_max",
        "short_term",
    ),
)
def _service(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b, h, d = (need(p, k, "length") for k in ("b", "h", "d"))
    if d >= h:
        raise _bad("params.d, from the compressed edge to the bars, is smaller than h.")
    bw, hf = number(p, "b_w", "length", b), _opt(p, "h_f", "length", 0.0)
    if bw > b or (bw < b and not 0 < hf < h):
        raise _bad("T section: b is the flange, b_w the web, h_f the thickness of the flange.")
    a1, a2 = need(p, "A_s", "area"), _opt(p, "A_s2", "area", 0.0)
    d2 = number(p, "d_2", "length", 0.04)
    m, fck = need(p, "M", "torque"), need(p, "f_ck", "pressure") / 1e6
    if not 12 <= fck <= 50:
        raise _bad("Concrete from C12 to C50.")
    fctm, ecm = 0.3 * fck ** (2 / 3) * 1e6, 22e9 * ((fck + 8) / 10) ** 0.3
    creep = _opt(p, "creep", None, 2.0)
    n = 200e9 / (ecm / (1 + creep))

    def inertia(x: float, cracked: bool) -> tuple[float, float]:
        """First moment about x (zero at the neutral axis) and second moment, bars turned into concrete."""
        top = min(x, hf)
        first = (b - bw) * top * (x - top / 2) + bw * x * x / 2 + (n - 1) * a2 * (x - d2)
        second = (
            (b - bw) * (top**3 / 12 + top * (x - top / 2) ** 2)
            + bw * x**3 / 3
            + (n - 1) * a2 * (x - d2) ** 2
        )
        k = n if cracked else n - 1
        first -= k * a1 * (d - x)
        second += k * a1 * (d - x) ** 2
        if not cracked:
            first -= bw * (h - x) ** 2 / 2 + (b - bw) * max(0.0, hf - x) ** 2 / 2
            second += bw * (h - x) ** 3 / 3 + (b - bw) * max(0.0, hf - x) ** 3 / 3
        return first, second

    def axis(cracked: bool) -> tuple[float, float]:
        lo, hi = 1e-9, h
        for _ in range(100):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if inertia(mid, cracked)[0] < 0 else (lo, mid)
        return hi, inertia(hi, cracked)[1]

    x1, i1 = axis(False)
    x2, i2 = axis(True)
    mcr = fctm * i1 / (h - x1)
    steel, conc = n * m * (d - x2) / i2, m * x2 / i2
    out: dict[str, Any] = {
        "cracking_moment": mcr,
        "cracked": m > mcr,
        "neutral_axis": x2,
        "I_uncracked": i1,
        "I_cracked": i2,
        "steel_stress": steel,
        "concrete_stress": conc,
    }
    text = [
        f"steel at {fmt_sig(steel / 1e6, 4)} MPa, concrete at "
        f"{fmt_sig(conc / 1e6, 3)} MPa" + ("" if m > mcr else ", not cracked yet")
    ]
    good = conc <= 0.6 * fck * 1e6
    if conc > 0.45 * fck * 1e6:
        ctx.warn(
            "Concrete above 0.45 f_ck under lasting loads: creep grows more than in this calculation."
        )
    if p.get("bar_d") is not None:
        phi, c = need(p, "bar_d", "length"), need(p, "cover", "length")
        deep = min(2.5 * (h - d), (h - x2) / 3, h / 2)
        share_ = a1 / (bw * deep)
        kt = 0.6 if choice(p, "short_term", ("yes", "no"), "no") == "yes" else 0.4
        ae = 200e9 / ecm
        strain = max((steel - kt * fctm / share_ * (1 + ae * share_)) / 200e9, 0.6 * steel / 200e9)
        space = 3.4 * c + 0.425 * 0.8 * 0.5 * phi / share_
        width = strain * space if m > mcr else 0.0
        limit = number(p, "w_max", "length", 0.3e-3)
        out |= {"crack_width": width, "crack_spacing": space}
        good = good and width <= limit
        text.append(f"cracks of {fmt_sig(width * 1e3, 3)} mm against {fmt_sig(limit * 1e3, 3)} mm")
        if width > limit:
            ctx.warn("Cracks too wide: more bars of a smaller diameter, or more steel.")
        if p.get("f_yk") is not None or p.get("stress") is not None:
            pull = (
                need(p, "stress", "pressure")
                if p.get("stress") is not None
                else need(p, "f_yk", "pressure") / 1.15
            )
            eta = 1.0 if choice(p, "good_bond", ("yes", "no"), "yes") == "yes" else 0.7
            big = 1.0 if phi <= 0.032 else (0.132 - phi) / 0.1
            bond = 2.25 * eta * big * 0.7 * fctm / 1.5
            long = phi / 4 * pull / bond
            out |= {
                "bond_strength": bond,
                "anchorage_length": max(long, 0.3 * long, 10 * phi, 0.1),
                "lap_length": max(1.5 * long, 15 * phi, 0.2),
            }
            text.append(
                f"anchorage {fmt_sig(out['anchorage_length'] * 1e3, 4)} mm, laps "
                f"{fmt_sig(out['lap_length'] * 1e3, 4)} mm"
            )
    if p.get("L") is not None:
        length = need(p, "L", "length")
        z = 1 - 0.5 * (mcr / m) ** 2 if m > mcr else 0.0
        curve = m / (ecm / (1 + creep)) * (z / i2 + (1 - z) / i1)
        sag = number(p, "shape_k", None, 5 / 48) * length**2 * curve
        out |= {"deflection": sag, "span_over_deflection": length / sag}
        good = good and sag <= length / 250
        text.append(
            f"deflection {fmt_sig(sag * 1e3, 4)} mm (L/{fmt_sig(length / sag, 3)}, limit L/250)"
        )
    out["ok"] = good
    _set(
        ctx,
        out,
        {
            "cracking_moment": "N*m",
            "neutral_axis crack_width crack_spacing anchorage_length lap_length deflection": "m",
            "I_uncracked I_cracked": "m4",
            "steel_stress concrete_stress bond_strength": "Pa",
        },
    )
    ctx.formula = (
        "elastic section with n = Es (1 + creep)/Ecm; w = (3.4 c + 0.17 phi/rho) (s - kt fct (1 + ae rho)/rho)/Es, at "
        "least 0.6 s/Es; curvature z/I2 + (1 - z)/I1, "
        "z = 1 - 0.5 (Mcr/M)^2; anchorage phi s/(4 fbd) (EN 1992-1-1, 7.3.4, 7.4.3, 8.4)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "M is the moment in use, without partial factors (quasi-permanent combination). shape_k: 5/48 for a beam "
        "on two supports, 1/4 for a cantilever with uniform load. Shrinkage adds deflection. "
        + _LAW
    )
    return out


@op(
    "punching_shear",
    ("V", "c1", "c2", "d", "rho", "f_ck", "position", "beta", "soil_pressure", "gamma_c"),
)
def _punch(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    v, c1, d = need(p, "V", "force"), need(p, "c1", "length"), need(p, "d", "length")
    c2 = number(p, "c2", "length", c1)
    fck, rho = need(p, "f_ck", "pressure") / 1e6, min(share(p, "rho"), 0.02)
    where = choice(p, "position", ("inside", "edge", "corner"), "inside")
    beta = number(p, "beta", None, {"inside": 1.15, "edge": 1.4, "corner": 1.5}[where])
    gc = number(p, "gamma_c", None, 1.5)
    k = min(1 + math.sqrt(0.2 / d), 2.0)
    turn = {"inside": 2 * math.pi, "edge": math.pi, "corner": math.pi / 2}[where]
    side = {"inside": 2 * (c1 + c2), "edge": 2 * c1 + c2, "corner": c1 + c2}[where]
    face = {
        "inside": 2 * (c1 + c2),
        "edge": min(c2 + 3 * d, c2 + 2 * c1),
        "corner": min(3 * d, c1 + c2),
    }[where]
    base = max(0.18 / gc * k * (100 * rho * fck) ** (1 / 3), 0.035 * k**1.5 * math.sqrt(fck)) * 1e6
    soil = _opt(p, "soil_pressure", "pressure", 0.0)

    def at(a: float) -> tuple[float, float, float]:
        u = side + turn * a
        inside = c1 * c2 + side * a + turn * a * a / 2
        return u, beta * max(v - soil * inside, 0.0) / (u * d), base * 2 * d / a

    ways = [2 * d * i / 40 for i in range(4, 41)] if soil else [2 * d]
    worst = max(ways, key=lambda a: at(a)[1] / at(a)[2])
    u, stress, resist = at(worst)
    crush = 0.4 * 0.6 * (1 - fck / 250) * fck / gc * 1e6
    near = beta * v / (face * d)
    use = max(stress / resist, near / crush)
    out = {
        "control_perimeter": u,
        "control_distance": worst,
        "stress": stress,
        "resistance": resist,
        "face_stress": near,
        "face_resistance": crush,
        "utilisation": use,
        "ok": use <= 1,
    }
    if use > 1:
        ctx.warn("The slab punches: thicker slab, larger column, a head, or calculated studs.")
    _set(
        ctx,
        out,
        {
            "control_perimeter control_distance": "m",
            "stress resistance face_stress face_resistance": "Pa",
        },
    )
    ctx.formula = (
        "v = beta V/(u1 d), u1 at 2d with round corners; v_Rd,c = max(0.18/gc k (100 rho fck)^(1/3), 0.035 "
        "k^1.5 sqrt(fck)); footings: every distance up to 2d, x 2d/a (EN 1992-1-1, 6.4)"
    )
    ctx.formatted = sentence(
        [
            f"punching used at {fmt_sig(100 * use, 4)} %" + ("" if use <= 1 else ", NOT enough"),
            f"{fmt_sig(stress / 1e6, 3)} MPa "
            f"against {fmt_sig(resist / 1e6, 3)} at "
            f"{fmt_sig(worst, 3)} m from the column",
        ]
    )
    ctx.warn(
        "rho: mean share of the bars in the two directions, anchored beyond the perimeter. soil_pressure only "
        "for a footing. " + _LAW
    )
    return out


# ------------------------------------------------------------------ timber


@op(
    "timber_connection",
    (
        "fastener",
        "d",
        "t1",
        "t2",
        "density",
        "f_u",
        "plate",
        "shear",
        "angle1_deg",
        "angle2_deg",
        "predrilled",
        "F_ax",
        "rows",
        "in_row",
        "a1",
        "k_mod",
        "gamma_M",
        "F",
    ),
)
def _joint(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "fastener", ("bolt", "dowel", "screw", "nail"), "bolt")
    d = need(p, "d", "length") * 1e3
    rho, fu = (
        number(p, "density", "density", 350.0),
        number(p, "f_u", "pressure", 600e6 if kind == "nail" else 400e6) / 1e6,
    )
    small = kind == "nail" and d <= 8
    drilled = choice(p, "predrilled", ("yes", "no"), "no") == "yes"
    if d > 30:
        raise _bad("Fasteners up to 30 mm.")
    moment = 0.3 * fu * d**2.6

    def crush(key: str) -> float:
        if small:
            return 0.082 * (1 - 0.01 * d) * rho if drilled else 0.082 * rho * d**-0.3
        a = math.radians(_opt(p, key, None, 0.0))
        return (
            0.082
            * (1 - 0.01 * d)
            * rho
            / ((1.35 + 0.015 * d) * math.sin(a) ** 2 + math.cos(a) ** 2)
        )

    plate = choice(p, "plate", ("none", "thin", "thick", "centre"), "none")
    double = choice(p, "shear", ("single", "double"), "single") == "double" or plate == "centre"
    t1 = need(p, "t1", "length") * 1e3
    f1 = crush("angle1_deg")
    base, bend = f1 * t1 * d, moment / (f1 * d * t1 * t1)
    modes: dict[str, tuple[float, bool]] = {}  # force, rope effect
    if plate == "none":
        t2 = need(p, "t2", "length") * 1e3
        f2 = crush("angle2_deg")
        w, r = f2 / f1, t2 / t1
        one = 1.05 * base / (2 + w) * (math.sqrt(2 * w * (1 + w) + 4 * w * (2 + w) * bend) - w)
        both = 1.15 * math.sqrt(2 * w / (1 + w)) * math.sqrt(2 * moment * f1 * d)
        if double:
            modes = {
                "g": (base, False),
                "h": (0.5 * f2 * t2 * d, False),
                "j": (one, True),
                "k": (both, True),
            }
        else:
            c = (
                base
                / (1 + w)
                * (math.sqrt(w + 2 * w * w * (1 + r + r * r) + w**3 * r * r) - w * (1 + r))
            )
            e = (
                1.05
                * f1
                * t2
                * d
                / (1 + 2 * w)
                * (
                    math.sqrt(
                        2 * w * w * (1 + w) + 4 * w * (1 + 2 * w) * moment / (f1 * d * t2 * t2)
                    )
                    - w
                )
            )
            modes = {
                "a": (base, False),
                "b": (f2 * t2 * d, False),
                "c": (c, True),
                "d": (one, True),
                "e": (e, True),
                "f": (both, True),
            }
    elif plate == "thin":
        modes = {"a": (0.4 * base, False), "b": (1.15 * math.sqrt(2 * moment * f1 * d), True)}
        if double:
            raise _bad(
                "Double shear with outer plates: give the plate as centre, or one shear plane."
            )
    else:
        middle = base * (math.sqrt(2 + 4 * bend) - 1)
        modes = {
            "c": (base, False),
            "d": (middle, True),
            "e": (2.3 * math.sqrt(moment * f1 * d), True),
        }
    top = {"bolt": 0.25, "dowel": 0.0, "screw": 1.0, "nail": 0.15}[kind]
    rope = _opt(p, "F_ax", "force", 0.0) / 4
    each = {k: v + (min(rope, top * v) if tied else 0.0) for k, (v, tied) in modes.items()}
    mode = min(each, key=lambda k: each[k])
    planes = 2 if double else 1
    rk = each[mode] * planes
    line, rows = _count(p, "in_row", 1), _count(p, "rows", 1)
    if line > 1:
        a1 = need(p, "a1", "length") * 1e3
        if small:
            alone = line ** float(np.interp(a1 / d, (7, 10, 14), (0.7, 0.85, 1.0)))
        else:
            alone = min(line, line**0.9 * (a1 / (13 * d)) ** 0.25)
            if a1 < 5 * d:
                ctx.warn("Bolts closer than 5 d along the grain: the wood splits.")
    else:
        alone = 1.0
    grain = math.radians(_opt(p, "angle1_deg", None, 0.0))
    count = alone if small else alone + (line - alone) * grain / (math.pi / 2)
    total = rk * count * rows
    out: dict[str, Any] = {
        "mode": mode,
        "F_v_Rk": rk,
        "yield_moment": moment / 1e3,
        "embedment": f1 * 1e6,
        "effective_in_row": count,
        "joint_Rk": total,
    }
    text = [
        f"each {kind} {fmt_sig(rk / 1e3, 4)} kN (failure mode {mode})",
        f"the joint {fmt_sig(total / 1e3, 4)} kN, characteristic",
    ]
    if p.get("k_mod") is not None:
        rd = total * need(p, "k_mod", None) / number(p, "gamma_M", None, 1.3)
        out["joint_Rd"] = rd
        text.append(f"design {fmt_sig(rd / 1e3, 4)} kN")
        if p.get("F") is not None:
            out["utilisation"] = need(p, "F", "force") / rd
            out["ok"] = out["utilisation"] <= 1
            text.append(f"used at {fmt_sig(100 * out['utilisation'], 4)} %")
    elif p.get("F") is not None:
        raise _bad("params.F, the design load, needs k_mod too.")
    _set(ctx, out, {"F_v_Rk joint_Rk joint_Rd": "N", "yield_moment": "N*m", "embedment": "Pa"})
    ctx.formula = (
        "smallest of the Johansen modes of EN 1995-1-1 (8.6), (8.7), (8.9) to (8.11); M_y = 0.3 fu d^2.6; "
        "f_h = 0.082 (1 - 0.01 d) rho; n_ef = n^0.9 (a1/(13 d))^0.25"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "density is the characteristic one (350 kg/m3 for C24). F_ax, the withdrawal resistance, adds the rope "
        "effect. Along the grain keep 7 d (at least 80 mm) to a loaded end, 3 d between rows, 4 d to a loaded "
        "edge. The steel plate and the tension across the grain are not checked."
    )
    ctx.warn(_LAW)
    return out


@op(
    "timber_checks",
    (
        "b",
        "h",
        "wood",
        "f_mk",
        "f_c0k",
        "E_05",
        "f_c90k",
        "f_vk",
        "L_ef",
        "M",
        "N",
        "L_y",
        "L_z",
        "support",
        "R",
        "k_c90",
        "notch_h",
        "notch_x",
        "notch_slope",
        "k_mod",
        "gamma_M",
        "k_cr",
    ),
)
def _timber2(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b, h = need(p, "b", "length"), need(p, "h", "length")
    glued = choice(p, "wood", ("solid", "glulam"), "solid") == "glulam"
    f = need(p, "k_mod", None) / number(p, "gamma_M", None, 1.25 if glued else 1.3)
    out: dict[str, Any] = {}
    text: list[str] = []
    uses: list[float] = []
    km = None
    if p.get("L_ef") is not None:
        fmk = need(p, "f_mk", "pressure")
        crit = 0.78 * b * b * need(p, "E_05", "pressure") / (h * need(p, "L_ef", "length"))
        lam = math.sqrt(fmk / crit)
        kc = 1.0 if lam <= 0.75 else 1.56 - 0.75 * lam if lam <= 1.4 else 1 / lam**2
        out |= {"lambda_m": lam, "k_crit": kc}
        text.append(f"side buckling factor k_crit {fmt_sig(kc, 3)}")
        if p.get("M") is not None:
            km = 6 * need(p, "M", "torque") / (b * h * h) / (fmk * f)
            out["bending_utilisation"] = km / kc
            uses.append(km / kc)
    if p.get("N") is not None:
        fc = need(p, "f_c0k", "pressure")
        beta = 0.1 if glued else 0.2
        load = need(p, "N", "force") / (b * h) / (fc * f)
        low = 1.0
        for axis, side, key in (("y", h, "L_y"), ("z", b, "L_z")):
            lam = (
                need(p, key, "length")
                / (side / math.sqrt(12))
                / math.pi
                * math.sqrt(fc / need(p, "E_05", "pressure"))
            )
            k = 0.5 * (1 + beta * (lam - 0.3) + lam * lam)
            kc = 1.0 if lam <= 0.3 else 1 / (k + math.sqrt(k * k - lam * lam))
            out |= {f"lambda_{axis}": lam, f"k_c_{axis}": kc}
            low = min(low, kc)
            if km is not None:
                uses.append(load / kc + (km if axis == "y" else 0.7 * km))
        out |= {
            "N_Rd": low * b * h * fc * f,
            "column_utilisation": max([load / low, *(uses[-2:] if km is not None else [])]),
        }
        uses.append(out["column_utilisation"])
        text.append(f"as a column {fmt_sig(out['N_Rd'] / 1e3, 4)} kN")
    if p.get("R") is not None and p.get("support") is not None:
        long = need(p, "support", "length")
        rd = (
            b
            * (long + min(0.03, long))
            * number(p, "k_c90", None, 1.0)
            * need(p, "f_c90k", "pressure")
            * f
        )
        out |= {"support_resistance": rd, "support_utilisation": need(p, "R", "force") / rd}
        uses.append(out["support_utilisation"])
        text.append(f"the support crushes at {fmt_sig(rd / 1e3, 4)} kN")
    if p.get("notch_h") is not None:
        left, mm = need(p, "notch_h", "length"), h * 1e3  # depth left above the notch
        if left >= h:
            raise _bad("params.notch_h is the depth left over the support, less than h.")
        a, i = left / h, _opt(p, "notch_slope", None, 0.0)
        x = need(p, "notch_x", "length") / h
        low = math.sqrt(mm) * (math.sqrt(a * (1 - a)) + 0.8 * x * math.sqrt(1 / a - a * a))
        kv = min(1.0, (6.5 if glued else 5.0) * (1 + 1.1 * i**1.5 / math.sqrt(mm)) / low)
        rd = kv * need(p, "f_vk", "pressure") * f * number(p, "k_cr", None, 0.67) * b * left / 1.5
        out |= {"k_v": kv, "notch_shear_resistance": rd}
        text.append(f"with the notch the end holds {fmt_sig(rd / 1e3, 4)} kN")
        if p.get("R") is not None:
            out["notch_utilisation"] = need(p, "R", "force") / rd
            uses.append(out["notch_utilisation"])
    if not text:
        raise _bad(
            "Give L_ef (side buckling), N (column), R with support (bearing) or notch_h (notch)."
        )
    if uses:
        out |= {"utilisation": max(uses), "ok": max(uses) <= 1}
        text.append(
            f"used at {fmt_sig(100 * max(uses), 4)} %" + ("" if max(uses) <= 1 else ", NOT enough")
        )
    _set(ctx, out, {"N_Rd support_resistance notch_shear_resistance": "N"})
    ctx.formula = (
        "s_crit = 0.78 b^2 E05/(h Lef), k_crit; k_c = 1/(k + sqrt(k^2 - l^2)); support b (l + 30 mm) k_c90 "
        "f_c90; notch k_v (EN 1995-1-1, 6.1.5, 6.3, 6.5)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Loads with their partial factors. L_ef: 0.9 L with uniform load, 0.8 L with a load in the middle, + 2 h "
        "if it is on the top edge. A support at the end of the beam: only one side spreads by 30 mm. "
        + _LAW
    )
    return out


# ------------------------------------------------------------------ masonry and piles


@op(
    "masonry_wall",
    (
        "f_b",
        "f_m",
        "f_k",
        "K",
        "t",
        "h",
        "L",
        "rho_n",
        "N",
        "M_top",
        "M_middle",
        "V",
        "f_vk0",
        "gamma_M",
        "area_load",
        "F_c",
    ),
)
def _masonry(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    t, h, length = need(p, "t", "length"), need(p, "h", "length"), number(p, "L", "length", 1.0)
    if p.get("f_k") is not None:
        fk = need(p, "f_k", "pressure")
    else:
        fk = (
            number(p, "K", None, 0.45)
            * (need(p, "f_b", "pressure") / 1e6) ** 0.7
            * (need(p, "f_m", "pressure") / 1e6) ** 0.3
            * 1e6
        )
    fd = fk / number(p, "gamma_M", None, 2.5)
    n = need(p, "N", "force")
    hef = number(p, "rho_n", None, 1.0) * h
    slender = hef / t
    if slender > 27:
        raise _bad(f"Slenderness {slender:.3g}: the limit is 27. A thicker wall or more supports.")
    init = hef / 450
    end = max(_opt(p, "M_top", "torque", 0.0) / n + init, 0.05 * t)
    mid = max(_opt(p, "M_middle", "torque", 0.0) / n + init, 0.05 * t)
    if max(end, mid) >= 0.45 * t:
        raise _bad("The load is almost outside the wall: too much bending for it.")
    top = 1 - 2 * end / t
    u = (slender - 2) / (23 - 37 * mid / t)
    middle = max(0.0, (1 - 2 * mid / t) * math.exp(-u * u / 2))
    low = min(top, middle)
    nrd = low * t * length * fd
    out: dict[str, Any] = {
        "f_k": fk,
        "f_d": fd,
        "slenderness": slender,
        "phi_end": top,
        "phi_middle": middle,
        "N_Rd": nrd,
        "utilisation": n / nrd,
    }
    text = [f"the wall carries {fmt_sig(nrd / 1e3, 4)} kN, used at {fmt_sig(100 * n / nrd, 4)} %"]
    uses = [n / nrd]
    if p.get("V") is not None:
        fv = number(p, "f_vk0", "pressure", 0.2e6) + 0.4 * n / (t * length)
        if p.get("f_b") is not None:
            fv = min(fv, 0.065 * need(p, "f_b", "pressure"))
        vrd = fv / number(p, "gamma_M", None, 2.5) * t * length
        out |= {"V_Rd": vrd, "shear_utilisation": need(p, "V", "force") / vrd}
        uses.append(out["shear_utilisation"])
        text.append(f"shear {fmt_sig(vrd / 1e3, 4)} kN")
    if p.get("F_c") is not None:
        area = need(p, "area_load", "area")
        rd = area * fd  # without the increase for a load far from the end
        out |= {"point_load_Rd": rd, "point_utilisation": need(p, "F_c", "force") / rd}
        uses.append(out["point_utilisation"])
        text.append(f"under the beam {fmt_sig(rd / 1e3, 4)} kN")
    out |= {"utilisation": max(uses), "ok": max(uses) <= 1}
    if max(uses) > 1:
        ctx.warn("Not enough: thicker wall, stronger units, or a plate under the beam.")
    _set(ctx, out, {"f_k f_d": "Pa", "N_Rd V_Rd point_load_Rd": "N"})
    ctx.formula = (
        "N_Rd = phi t L f_d; phi = 1 - 2e/t at the ends, A1 exp(-u^2/2) at mid-height; f_k = K f_b^0.7 "
        "f_m^0.3; f_vk = f_vk0 + 0.4 s (EN 1996-1-1, 3.6, 6.1, 6.2, annex G)"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "K from 0.35 to 0.55 by unit and mortar; for an old wall f_k comes from tests or from the table of the "
        "national rules. rho_n 0.75 with concrete floors on both sides. Out of plane and earthquake: other checks. "
        + _LAW
    )
    return out


@op(
    "pile_capacity",
    (
        "d",
        "layers",
        "water_depth",
        "N_q",
        "tip_limit",
        "safety",
        "N",
        "rows",
        "columns",
        "spacing",
        "alpha",
    ),
)
def _pile(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    example = (
        '{"d": 0.6, "layers": [{"h": 6, "gamma": 18000, "c_u": 40000}, {"h": 8, "gamma": 19000, "phi_deg": '
        '32}], "safety": 2.5}'
    )
    d, raw = need(p, "d", "length"), p.get("layers")
    if not isinstance(raw, list) or not raw or any(not isinstance(r, dict) for r in raw):
        raise _bad(
            "params.layers from the top: h, gamma and c_u (clay) or phi_deg (sand).", example
        )
    wet = number(p, "water_depth", "length", math.inf)
    depth = stress = side = 0.0
    rows = []
    last: tuple[str, float] = ("", 0.0)
    for r in raw:
        if set(r) - {"h", "gamma", "c_u", "phi_deg", "K", "delta_deg"} or (
            r.get("c_u") is None
        ) == (r.get("phi_deg") is None):
            raise _bad(
                "params.layers: h, gamma, and one of c_u or phi_deg; K and delta_deg if known.",
                example,
            )
        high, gamma = need(r, "h", "length"), need(r, "gamma", None)
        dry = min(max(wet - depth, 0.0), high)
        # effective stress at the top, at the water and at the bottom
        points = [
            (0.0, stress),
            (dry, stress + gamma * dry),
            (high, stress + gamma * dry + (gamma - 9810) * (high - dry)),
        ]
        mean = sum(
            (points[i + 1][0] - points[i][0]) * (points[i][1] + points[i + 1][1]) / 2
            for i in range(2)
        )
        if r.get("c_u") is not None:
            cu = need(r, "c_u", "pressure")
            a = (
                need(p, "alpha", None)
                if p.get("alpha") is not None
                else float(np.interp(cu, (25e3, 70e3), (1.0, 0.5)))
            )
            force, last = a * cu * high * math.pi * d, ("clay", cu)
        else:
            phi = math.radians(need(r, "phi_deg", None))
            if phi > math.radians(45):
                raise _bad("params.layers: phi_deg up to 45.")
            k = number(r, "K", None, 1 - math.sin(phi))
            friction = math.tan(
                math.radians(need(r, "delta_deg", None))
                if r.get("delta_deg") is not None
                else 0.75 * phi
            )
            force, last = k * friction * mean * math.pi * d, ("sand", phi)
        side += force
        rows.append(force)
        depth, stress = depth + high, points[2][1]
    if last[0] == "clay":
        tip = 9 * last[1]
    else:
        nq = number(
            p,
            "N_q",
            None,
            math.exp(math.pi * math.tan(last[1])) * math.tan(math.pi / 4 + last[1] / 2) ** 2,
        )
        tip = min(nq * stress, number(p, "tip_limit", "pressure", 10e6))
    point = tip * math.pi * d * d / 4
    fs = number(p, "safety", None, 2.5)
    out: dict[str, Any] = {
        "length": depth,
        "side_resistance": side,
        "side_by_layer": rows,
        "tip_pressure": tip,
        "tip_resistance": point,
        "ultimate": side + point,
        "allowed": (side + point) / fs,
    }
    text = [
        f"side {fmt_sig(side / 1e3, 4)} kN and tip {fmt_sig(point / 1e3, 4)} kN",
        f"allowed {fmt_sig(out['allowed'] / 1e3, 4)} kN with a factor of {fs:g}",
    ]
    many = 1
    if p.get("rows") is not None:
        m, n = _count(p, "rows"), _count(p, "columns", 1)
        far = need(p, "spacing", "length")
        if far < 2 * d:
            ctx.warn("Piles nearer than 2 diameters disturb each other: 3 is usual.")
        many = m * n
        eff = 1 - math.degrees(math.atan(d / far)) * ((n - 1) * m + (m - 1) * n) / (90 * many)
        out |= {"group_efficiency": eff, "group_allowed": eff * many * out["allowed"]}
        text.append(
            f"group of {many}: {fmt_sig(out['group_allowed'] / 1e3, 4)} kN (efficiency {fmt_sig(eff, 3)})"
        )
    if p.get("N") is not None:
        out["utilisation"] = need(p, "N", "force") / out.get("group_allowed", out["allowed"])
        out["ok"] = out["utilisation"] <= 1
        text.append(f"used at {fmt_sig(100 * out['utilisation'], 4)} %")
    _set(
        ctx,
        out,
        {
            "length": "m",
            "side_resistance side_by_layer tip_resistance ultimate allowed group_allowed": "N",
            "tip_pressure": "Pa",
        },
    )
    ctx.formula = (
        "side: clay alpha c_u (alpha 1 to 0.5 from 25 to 70 kPa), sand K tan(delta) s'v; tip: 9 c_u, or N_q "
        "s'v up to 10 MPa; group by Converse-Labarre"
    )
    ctx.formatted = sentence(text)
    ctx.warn(
        "Without a load test the real value may be half or double: these methods scatter. Soft layers that "
        "settle pull the pile down. Soil values from a survey of the place. " + _LAW
    )
    return out
