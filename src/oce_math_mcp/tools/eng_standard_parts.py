"""eng_calc: standard parts to design around (D196): motor flanges and shafts, screws and room for tools, bearings, lip seals.

Tables of data/standard_parts.json (numbers of IEC 60072-1, NEMA ICS 16, ISO 4014, 4032, 4762, 10642, 7380, 7089, 273, 2725-1,
6194-1, DIN 6885, 6912), read on public pages. The friction of a lip seal is that of a contact pressure on the lip.
"""

from __future__ import annotations

import json
import math
from functools import cache
from importlib.resources import files
from typing import Any

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, need
from .eng_design import number, op, sentence
from .eng_heat_safety import _set  # pyright: ignore[reportPrivateUsage]
from .eng_llm import _bad, _count, _opt


@cache
def parts() -> dict[str, Any]:
    path = files("oce_math_mcp").joinpath("data/standard_parts.json")
    return json.loads(path.read_text(encoding="utf-8"))


def _mm(x: float) -> str:
    return f"{fmt_sig(x * 1e3, 5)} mm"


def key_for(d: float) -> dict[str, float] | None:
    """Parallel key of DIN 6885-1 for a shaft of d metres, in metres; None outside the table (above 6 to 110 mm)."""
    for low, high, b, h, t1, t2 in parts()["keys"]:
        if low / 1e3 < d * (1 + 1e-12) and d <= high / 1e3 * (1 + 1e-12) and d > low / 1e3:
            return {"b": b / 1e3, "h": h / 1e3, "t1": t1 / 1e3, "t2": t2 / 1e3}
    return None


# ------------------------------------------------------------------ motors


@op("motor_frame", ("frame", "mount", "torque", "shaft", "poles"))
def _frame(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    data = parts()
    text = str(p.get("frame", "")).upper().replace("-", "").replace(" ", "")
    size = text.removeprefix("NEMA").removeprefix("IEC").removeprefix("PAM").removeprefix("FRAME")
    nema = text.startswith("NEMA") or (not text.startswith("IEC") and size in data["nema"])
    example = '{"frame": "NEMA23"}'
    if nema:
        if size not in data["nema"]:
            raise _bad(f"params.frame: NEMA {', '.join(data['nema'])}.", example)
        if p.get("mount") is not None:
            raise _bad("params.mount is for IEC motors: a NEMA stepper has one face.")
        if p.get("poles") is not None:
            raise _bad("params.poles is for IEC motors of frame 225 and more.")
        width, side, pilot, shaft, depth, hole = data["nema"][size]
        shaft = number(p, "shaft", "length", shaft / 1e3)
        out: dict[str, Any] = {
            "frame": f"NEMA {size}",
            "width": width / 1e3,
            "bolt_square": side / 1e3,
            "bolt_circle": side * math.sqrt(2) / 1e3,
            "pilot": pilot / 1e3,
            "pilot_depth": depth / 1e3,
            "hole": hole / 1e3,
            "bolts": 4,
            "shaft": shaft,
        }
        words = [
            f"NEMA {size}: face {width:g} mm, 4 holes on a square of {side:g} mm (circle "
            f"{side * math.sqrt(2):.5g} mm), "
            f"pilot {pilot:g} mm deep {depth:g} mm, shaft {_mm(shaft)}"
        ]
        ctx.warn(
            "The name fixes the face, not the torque nor the length. Shaft diameters change with the maker (NEMA "
            "23: 6.35 or 8 "
            "mm; NEMA 34: 9.5 to 14 mm) and the holes of NEMA 17 and smaller are usually M3 threads (M2 or M2.5 "
            "on NEMA 8 and "
            "11): measure the motor."
        )
        radius = out["bolt_circle"] / 2
    else:
        number_ = size.rstrip("SML")
        if number_ not in data["iec"]:
            raise _bad(f"params.frame: IEC {', '.join(data['iec'])}, or NEMA sizes.", example)
        if p.get("shaft") is not None:
            raise _bad("params.shaft: the shaft of an IEC frame is in the table.")
        row = data["iec"][number_]
        mount = choice(p, "mount", ("B5", "B14", "B3"), "B5")
        poles = _count(p, "poles", 4)
        if poles % 2:
            raise _bad("params.poles: 2, 4, 6 or 8.")
        end = data["iec_2_poles"].get(number_, row) if poles == 2 else row
        d, e = end[0] / 1e3, end[1] / 1e3
        key = key_for(d)
        assert key is not None
        out = {
            "frame": f"IEC {size}",
            "mount": mount,
            "shaft": d,
            "shaft_length": e,
            "key_b": key["b"],
            "key_h": key["h"],
            "shaft_over_key": d - key["t1"] + key["h"],
            "keyway_depth": key["t1"],
            "hub_keyway_depth": key["t2"],
            "shaft_height": int(number_) / 1e3,
        }
        words = [
            f"IEC {size}: shaft {_mm(d)} x {_mm(e)}, key {key['b'] * 1e3:g} x {key['h'] * 1e3:g} mm, "
            f"{_mm(out['shaft_over_key'])} "
            "over the key"
        ]
        radius = None
        if mount == "B3":
            rows = {k: v for k, v in data["iec_feet"].items() if k.rstrip("SML") == number_}
            if size not in rows and len(rows) != 1:
                raise _bad(f"params.frame: {', '.join(rows)} have different feet.", example)
            a, b, c = rows.get(size) or next(iter(rows.values()))
            out |= {"foot_A": a / 1e3, "foot_B": b / 1e3, "foot_C": c / 1e3}
            words.append(f"feet {a:g} x {b:g} mm, {c:g} mm from the shoulder of the shaft")
        else:
            part = row[2:7] if mount == "B5" else row[7:12]
            if not part:
                raise _bad(f"IEC {size} has no B14 face in the table: B5.")
            circle, pilot, outside, hole, depth = part
            bolts = 8 if mount == "B5" and int(number_) >= 225 else 4
            out |= {
                "bolt_circle": circle / 1e3,
                "pilot": pilot / 1e3,
                "flange": outside / 1e3,
                "pilot_depth": depth / 1e3,
                "bolts": bolts,
            }
            if mount == "B5":
                out["hole"] = hole / 1e3
            else:
                out["thread"] = hole
            words.append(
                f"{mount}: circle {circle:g} mm, pilot {pilot:g} mm (j6, hole H7) deep {depth:g} mm, flange "
                f"{outside:g} mm, {bolts} "
                + (f"holes of {hole:g} mm" if mount == "B5" else f"threads {hole}")
            )
            radius = out["bolt_circle"] / 2
        ctx.warn(
            "Shaft j6 up to 28 mm, k6 from 38 to 48, m6 above. Makers also sell reduced flanges: ask for the "
            "drawing of the motor."
        )
    if p.get("torque") is not None:
        if radius is None:
            raise _bad("params.torque loads the bolts of a flange: B5, B14 or NEMA.")
        out["bolt_force"] = need(p, "torque", "torque") / (out["bolts"] * radius)
        words.append(f"each bolt takes {fmt_sig(out['bolt_force'], 4)} N across it")
    _set(ctx, out, {" ".join(k for k, v in out.items() if isinstance(v, float)): "m"})
    if "bolt_force" in out:
        ctx.units = {**(ctx.units or {}), "bolt_force": "N"}
    ctx.formula = "table IEC 60072-1, DIN 6885-1 or NEMA ICS 16; force of a bolt T/(4 r)"
    ctx.formatted = sentence(words)
    return out


# ------------------------------------------------------------------ screws and tools


@op("screw_space", ("size", "head", "material", "gap", "tool", "fit"))
def _screw(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    data = parts()
    name = str(p.get("size", "")).upper().replace(" ", "")
    if name not in data["screws"]:
        raise _bad(f"params.size: {', '.join(data['screws'])}.", '{"size": "M8", "head": "hex"}')
    row, d = data["screws"][name], float(name[1:])
    head = choice(p, "head", ("hex", "socket", "countersunk", "button", "low_head"), "hex")
    if head not in row:
        raise _bad(f"{name} has no {head} head in the table.")
    key = {"hex": "hex", "socket": "socket"}.get(head, head)
    gap = _opt(p, "gap", "length", 1e-3) * 1e3
    fit = {"fine": 0, "medium": 1, "coarse": 2}[
        choice(p, "fit", ("fine", "medium", "coarse"), "medium")
    ]
    outer, inner, thick = row["washer"]
    out: dict[str, Any] = {
        "pitch": row["pitch"] / 1e3,
        "hole": row["holes"][fit] / 1e3,
        "tap_hole": (d - row["pitch"]) / 1e3,
        "washer_diameter": inner / 1e3,
        "washer_thickness": thick / 1e3,
        "nut_width": row["nut"][0] / 1e3,
        "nut_height": row["nut"][1] / 1e3,
    }
    del outer
    if head == "hex":
        s, corners, high = row[key]
        out |= {"head_width": s / 1e3, "head_corners": corners / 1e3, "head_height": high / 1e3}
        across = corners
        words = [
            f"{name} hexagon head: {s:g} mm across flats, {corners:g} mm across corners, {high:g} mm high"
        ]
    else:
        across, high, s = row[key]
        out |= {"head_diameter": across / 1e3, "head_height": high / 1e3, "key_size": s / 1e3}
        words = [
            f"{name} {head.replace('_', ' ')} head: {across:g} mm, {high:g} mm high, key {s:g} mm"
        ]
    words.append(
        f"hole {row['holes'][fit]:g} mm, washer {inner:g} x {thick:g} mm, nut {row['nut'][0]:g} x {row['nut'][1]:g} mm"
    )
    if head in ("socket", "low_head") and "counterbore" in row:
        out |= {"counterbore": row["counterbore"] / 1e3, "counterbore_depth": (high + 0.4) / 1e3}
        words.append(f"counterbore {row['counterbore']:g} mm")
    if head == "countersunk":
        out["countersink"] = across / 1e3
    # room for the tool: a hand socket on the head or on the nut, or the key inside the head
    wrench = s if head == "hex" else row["nut"][0]
    sockets = [
        (float(q), t[f"{wrench:g}"]) for q, t in data["sockets"].items() if f"{wrench:g}" in t
    ]
    tool = choice(p, "tool", ("socket", "open", "key"), "socket" if head == "hex" else "key")
    if tool == "key" and head == "hex":
        raise _bad(
            "params.tool key turns a socket in the head: a hexagon head takes socket or open."
        )
    if tool == "socket":
        if not sockets:
            raise _bad(f"No hand socket of {wrench:g} mm in ISO 2725-1: tool open.")
        drive, wide = min(sockets, key=lambda x: (x[1], x[0]))
        out |= {"tool_diameter": wide / 1e3, "square_drive": drive / 1e3}
        words.append(f"socket of {wide:g} mm outside on a square of {drive:g} mm")
    elif tool == "open":
        wide = 2.2 * wrench
        out["tool_diameter"] = wide / 1e3
        words.append(f"open spanner about {fmt_sig(wide, 3)} mm wide")
        ctx.warn(
            "Width of an open spanner: 2.2 times the size across flats, a rule of thumb. It needs 60 degrees of "
            "free swing, 30 if it "
            "can be turned over; a ring spanner needs about 1.5 times the size."
        )
    else:
        wide = across
        out["tool_diameter"] = wide / 1e3
        words.append("the key stays inside the head: leave its length above it")
    rest = max(across, inner)
    out |= {
        "wall_distance": (max(wide, rest) / 2 + gap) / 1e3,
        "screw_distance": ((wide + rest) / 2 + gap) / 1e3,
        "height_above": (high + (1.2 * d if tool == "key" else d) + gap) / 1e3,
    }
    words.append(
        f"axis at least {_mm(out['wall_distance'])} from a wall and {_mm(out['screw_distance'])} from the next screw"
    )
    if p.get("material") is not None:
        kind = choice(p, "material", ("steel", "cast_iron", "aluminium", "plastic"))
        share = {"steel": 1.0, "cast_iron": 1.25, "aluminium": 2.0, "plastic": 2.5}[kind]
        out["thread_length"] = share * d / 1e3
        words.append(f"thread of at least {_mm(out['thread_length'])} in {kind.replace('_', ' ')}")
        if kind == "plastic":
            ctx.warn(
                "In printed plastic prefer a brass insert or a nut: print_screw computes both."
            )
    _set(ctx, out, {" ".join(out): "m"})
    ctx.formula = "tables of the standards; wall = max(tool, washer)/2 + gap; next screw = (tool + washer)/2 + gap"
    ctx.formatted = sentence(words)
    ctx.warn(
        "Sizes of ISO 4014/4017 heads: old DIN 931/933 screws of M10, M12, M14 and M22 have 17, 19, 22 and "
        "32 mm across flats. "
        "height_above is the head and the depth of the tool on it, not the ratchet."
    )
    return out


# ------------------------------------------------------------------ bearings


@cache
def more_bearings() -> dict[str, Any]:
    """Roller, needle, thin and miniature bearings, and the clearance of the classes C2 to C5 (D217)."""
    at = files("oce_math_mcp").joinpath("data", "bearings.json")
    return json.loads(at.read_text(encoding="utf-8"))


def _rpm(row: list[float]) -> str:
    return ", ".join(
        f"{v:g} rpm with {w}" for v, w in zip(row[5:7], ("grease", "oil"), strict=False) if v
    )


_TURNS = {
    "cylindrical_roller": "No axial load (NU): it lets the shaft grow with the heat. One other bearing holds the shaft along.",
    "spherical_roller": "It follows a shaft that bends or a housing out of line by 1 to 2 degrees.",
    "self_aligning_ball": "It follows a misalignment of about 2 to 3 degrees, with a light load.",
    "needle": "Radial load only, in a low space. The inner ring may be left out: shaft 58 HRC and ground.",
    "drawn_cup": "d is the shaft: hardened to 58 HRC and ground, h6. Press it by the side with the mark, bore N6 in steel.",
    "crossed_roller": "One bearing takes radial, axial and tilting loads: robots and turntables. A flange holds its split ring.",
    "toroidal_roller": "It follows misalignment and the growth of the shaft together: the free side of a long shaft.",
    "thin_ball": "Thin rings take the shape of their seat: round seats, light fits.",
    "miniature_ball": "Small rings break with a hard press: push only on the ring that is fitted.",
}


def _other_bearing(
    p: dict[str, Any], ctx: Ctx, kind: str | None, name: str | None
) -> dict[str, Any]:
    data = more_bearings()
    if name is not None:
        kind = next(k for k, t in data["bearings"].items() if name in t)
        rows = {name: data["bearings"][kind][name]}
    else:
        assert kind is not None
        table = data["bearings"][kind]
        d = need(p, "d", "length") * 1e3
        top, load = number(p, "D_max", "length", 10.0) * 1e3, _opt(p, "C_needed", "force", 0.0)
        rows = {
            k: v
            for k, v in table.items()
            if abs(v[0] - d) < 1e-6 and v[1] <= top + 1e-9 and v[3] >= load
        }
        if not rows:
            bores = sorted({v[0] for v in table.values()})
            raise _bad(
                f"No {kind.replace('_', ' ')} bearing of the table fits. Bores in mm: {', '.join(f'{x:g}' for x in bores)}."
            )
        rows = dict(sorted(rows.items(), key=lambda r: (r[1][1], r[1][2])))
    first = next(iter(rows))
    row = rows[first]
    out: dict[str, Any] = {
        "designation": first, "type": kind, "d": row[0] / 1e3, "D": row[1] / 1e3, "width": row[2] / 1e3, "C": row[3],
        "C0": row[4],
        "rpm_grease": row[5], "rpm_oil": row[6],
    }  # fmt: skip
    said = [
        f"{first}: {row[0]:g} x {row[1]:g} x {row[2]:g} mm, C {row[3]:g} N, C0 {row[4]:g} N"
        + (f", {_rpm(row)}" if _rpm(row) else "")
    ]
    if len(rows) > 1:
        out["others"] = {k: v[:5] for k, v in list(rows.items())[1:8]}
        said.append(
            "also " + ", ".join(f"{k} ({v[1]:g} x {v[2]:g})" for k, v in list(rows.items())[1:8])
        )
    _set(ctx, out, {"d D width": "m", "C C0": "N", "rpm_grease rpm_oil": "rpm"})
    ctx.formula = "sizes, ratings and speeds of the catalogue of one maker"
    ctx.formatted = sentence(said)
    ctx.warn(_TURNS[str(kind)])
    ctx.warn("Ratings and letters after the number change from maker to maker.")
    return out


@op("bearing_size", ("designation", "d", "D_max", "C_needed", "type"))
def _bearing(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    data = parts()
    kind = choice(p, "type", ("ball", "linear", *_TURNS), "ball")
    if kind in _TURNS and p.get("designation") is None:
        return _other_bearing(p, ctx, kind, None)
    table: dict[str, list[float]] = data["bearings" if kind == "ball" else "linear"]
    if p.get("designation") is not None:
        name = str(p["designation"]).upper().removesuffix(".0").replace(" ", "").split("-")[0]
        both = data["bearings"] | data["linear"]
        name = next((k for k in both if name in (k, k.removesuffix("UU"))), name)
        if name not in both:
            every = [k for t in more_bearings()["bearings"].values() for k in t]
            # NU210 finds NU210E, 22210 finds 22210EAW33: the letters after the number are the maker's
            hit = next((k for k in every if k == name), None) or next(
                (
                    k
                    for k in every
                    if k.startswith(name) and not k[len(name) : len(name) + 1].isdigit()
                ),
                None,
            )
            if hit:
                return _other_bearing(p, ctx, None, hit)
        if name not in both:
            raise _bad(
                f"params.designation: {name[:20]} is not in the table. Ball: 604 to 6312 "
                "and 6800 to 6912; NU, 222, 12, NA49, HK, RB, C22, 618: see type; linear: "
                f"{', '.join(data['linear'])}.",
                '{"designation": "6001"}',
            )
        if any(p.get(k) is not None for k in ("d", "D_max", "C_needed")):
            raise _bad("Give designation alone, or d with D_max and C_needed to search.")
        rows = {name: both[name]}
        kind = "linear" if name in data["linear"] else "ball"
    else:
        d = need(p, "d", "length") * 1e3
        top, load = number(p, "D_max", "length", 1.0) * 1e3, _opt(p, "C_needed", "force", 0.0)
        rows = {
            k: v
            for k, v in table.items()
            if abs(v[0] - d) < 1e-6 and v[1] <= top + 1e-9 and v[3] >= load
        }
        if not rows:
            sizes = sorted({v[0] for v in table.values()})
            raise _bad(
                f"No bearing of the table has a bore of {fmt_sig(d)} mm with these limits. Bores: "
                f"{', '.join(f'{x:g}' for x in sizes)}."
            )
    names = list(rows)
    bore, out_d, wide, c, c0 = rows[names[0]]
    out: dict[str, Any] = {
        "designation": names[0],
        "d": bore / 1e3,
        "D": out_d / 1e3,
        "width": wide / 1e3,
        "C": c,
        "C0": c0,
    }
    if len(rows) > 1:
        out["others"] = {k: [v[0], v[1], v[2], v[3], v[4]] for k, v in list(rows.items())[1:8]}
    words = [f"{names[0]}: {bore:g} x {out_d:g} x {wide:g} mm, C {c:g} N, C0 {c0:g} N"]
    if len(rows) > 1:
        words.append(
            "also " + ", ".join(f"{k} ({v[1]:g} x {v[2]:g})" for k, v in list(rows.items())[1:8])
        )
    _set(ctx, out, {"d D width": "m", "C C0": "N"})
    ctx.formula = "sizes of ISO 15; ratings of one maker"
    ctx.formatted = sentence(words)
    if kind == "linear":
        ctx.warn(
            "Linear bushing with balls: a hardened ground shaft (h6, 58 HRC or more). It is held by two rings "
            "DIN 472 in the bore (op "
            "circlip with bore = D) and must slide into its seat by hand: a forced bushing jams. Ratings for 50 km."
        )
    else:
        ctx.warn(
            "Ratings change by 3 to 5 % between makers. Turning shaft in steel: k5 or k6, housing H7. In printed "
            "plastic: "
            "print_press_fit for the ring, a shoulder or a circlip on the side that pushes."
        )
    return out


# ------------------------------------------------------------------ lip seals

_LIPS = {
    "NBR": (10.0, 100.0),
    "FKM": (34.0, 150.0),
}  # largest speed m/s without pressure, temperature C


@op("lip_seal", ("d", "D", "n", "material", "count", "T_oil", "lip_force", "mu"))
def _seal(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d = need(p, "d", "length")
    rows = [r for r in parts()["seals"] if abs(r[0] - d * 1e3) < 1e-6]
    if p.get("D") is not None:
        rows = [r for r in rows if abs(r[1] - need(p, "D", "length") * 1e3) < 1e-6]
    if not rows:
        sizes = sorted({r[0] for r in parts()["seals"]})
        raise _bad(
            f"No lip seal of ISO 6194-1 for these diameters. Shafts: {', '.join(f'{x:g}' for x in sizes)} mm.",
            '{"d": [15, "mm"], "n": [300, "rpm"]}',
        )
    speed = math.pi * d * need(p, "n", "angular_velocity") / (2 * math.pi)
    kind = choice(p, "material", tuple(_LIPS), "NBR")
    fastest, hottest = _LIPS[kind]
    oil = float(p["T_oil"]) if isinstance(p.get("T_oil"), int | float) else 60.0
    lip = number(p, "lip_force", "line_load", 150.0)  # N for each metre of lip
    mu = number(p, "mu", None, 0.3)
    n = _count(p, "count", 1)
    force = math.pi * d * lip
    torque = n * force * mu * d / 2
    out: dict[str, Any] = {
        "D": rows[0][1] / 1e3,
        "width": rows[0][2] / 1e3,
        "sizes": [[r[0], r[1], r[2]] for r in rows],
        "speed": speed,
        "speed_limit": fastest,
        "friction_torque": torque,
        "power_loss": torque * need(p, "n", "angular_velocity"),
        "ok": speed <= fastest and oil <= hottest,
        "bore_depth": (rows[0][2] + 0.9) / 1e3,
        "shaft_chamfer": (
            1.5
            if d < 0.01
            else 2.0
            if d < 0.02
            else 2.5
            if d < 0.03
            else 3.0
            if d < 0.04
            else 3.5
            if d < 0.05
            else 4.0
        )
        / 1e3,
    }
    _set(
        ctx,
        out,
        {
            "D width bore_depth shaft_chamfer": "m",
            "speed speed_limit": "m/s",
            "friction_torque": "N*m",
            "power_loss": "W",
        },
    )
    ctx.formula = "T = mu (lip force per length) pi d^2/2; speed = pi d n"
    ctx.formatted = sentence(
        [
            f"seal {rows[0][0]:g} x {rows[0][1]:g} x {rows[0][2]:g} mm ({kind}): {fmt_sig(speed, 3)} m/s on the "
            "lip, limit "
            f"{fastest:g}",
            f"friction about {fmt_sig(torque * 1e3, 3)} mN m, {fmt_sig(out['power_loss'], 3)} W",
        ]
    )
    if not out["ok"]:
        ctx.warn("Too fast or too hot for this rubber: FKM, a smaller shaft or a labyrinth.")
    ctx.warn(
        "Friction from a lip that presses 150 N for each metre with a coefficient of 0.3, typical: new seals "
        "take up to twice. The "
        "shaft under the lip is hard metal, ground (Ra 0.2 to 0.6 um) and without spiral marks: never "
        "printed plastic. Spring "
        "towards the oil; no pressure above 0.5 bar: give the box a vent."
    )
    return out
