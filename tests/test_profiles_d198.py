"""Profiles of D198: channels UPE, angles with their radii, T, bars, bent sheet, sizes of hollow sections, slotted aluminium.

Compared with printed tables (EN 10365, EN 10056-1, EN 10210, EN 10219) and with sections cut into small squares.
"""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest

from oce_math_mcp.tools.eng_profiles import outline
from oce_math_mcp.tools.eng_slotted import slotted
from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v057.json").read_text(encoding="utf-8"))


def full(op: str, **p: Any) -> dict[str, Any]:
    r = call("eng_calc", operation=op, params=p)
    assert r["ok"], r["error"]
    return r


def run(op: str, **p: Any) -> dict[str, Any]:
    return full(op, **p)["result"]


def steel(name: str, **p: Any) -> dict[str, Any]:
    return run("steel_profile", profile=name, **p)


def bad(op: str, **p: Any) -> str:
    r = call("eng_calc", operation=op, params=p)
    assert not r["ok"], r
    return r["error"]["message"]


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples(op: str) -> None:
    for p in EXAMPLES[op]:
        assert full(op, **p)["formatted"]


# printed: A cm2, Iy cm4, Iz cm4, It cm4, Wpl,y cm3, centroid mm, centroid to shear centre mm
@pytest.mark.parametrize(
    ("name", "a", "iy", "iz", "it", "wpl", "ys"),
    [
        ("UPE 120", 15.4, 364, 55.5, 2.9, 70.3, 19.8),
        ("UPE 200", 29.0, 1909, 187, 8.89, 220, 25.6),
        ("UPE 400", 91.9, 20980, 1045, 79.14, 1263, 29.8),
    ],
)
def test_parallel_channels(
    name: str, a: float, iy: float, iz: float, it: float, wpl: float, ys: float
) -> None:
    r = steel(name)
    assert (r["A"] * 1e4, r["Iy"] * 1e8, r["Iz"] * 1e8) == NEAR((a, iy, iz), rel=5e-3)
    assert r["It"] * 1e8 == NEAR(it, rel=5e-3) and r["Wpl_y"] * 1e6 == NEAR(wpl, rel=5e-3)
    assert r["centroid_z"] * 1e3 == NEAR(ys, rel=5e-3)


def test_shear_centre_and_warping_of_a_channel() -> None:
    r = steel("UPE 400")
    assert (r["shear_centre"] + r["centroid_z"]) * 1e3 == NEAR(60.6, rel=2e-3)
    assert r["Iw"] * 1e12 == NEAR(259000, rel=0.03)  # middle lines: a little high
    assert r["Av_z"] * 1e4 == NEAR(56.2, rel=2e-3)


# A cm2, I of the long leg cm4, largest and smallest principal I cm4
@pytest.mark.parametrize(
    ("name", "a", "iy", "iu", "iv"),
    [
        ("L 20x3", 1.12, 0.392, 0.618, 0.165),
        ("L 100x10", 19.2, 177, 280, 73),
        ("L 250x35", 163, 9264, 14666, 3862),
        ("L 30x20x3", 1.43, 1.25, 1.43, 0.256),
        ("L 200x150x15", 50.5, 2022, 2476, 526),
    ],
)
def test_rolled_angles(name: str, a: float, iy: float, iu: float, iv: float) -> None:
    r = steel(name)
    assert r["A"] * 1e4 == NEAR(a, rel=5e-3) and r["Iy"] * 1e8 == NEAR(iy, rel=6e-3)
    assert (r["I_max"] * 1e8, r["I_min"] * 1e8) == NEAR((iu, iv), rel=6e-3)
    assert r["I_max"] + r["I_min"] == NEAR(r["Iy"] + r["Iz"])


def test_an_angle_out_of_the_list_says_so() -> None:
    r = full("steel_profile", profile="L 33x3")
    assert any("sharp corners" in w for w in r["warnings"])
    assert not any(
        "sharp corners" in w for w in full("steel_profile", profile="L 40x4")["warnings"]
    )


def squares(inside: Any, width: float, height: float, n: int = 1500) -> dict[str, float]:
    """Area and moments of a shape in mm, counted on a grid."""
    z, y = np.meshgrid((np.arange(n) + 0.5) * width / n, (np.arange(n) + 0.5) * height / n)
    m = inside(z, y)
    da = width * height / n**2
    a = float(m.sum()) * da
    cz, cy = float((z * m).sum()) * da / a, float((y * m).sum()) * da / a
    return {
        "A": a,
        "Iy": float(((y - cy) ** 2 * m).sum()) * da,
        "Iz": float(((z - cz) ** 2 * m).sum()) * da,
    }


def bend(z: Any, y: Any, r: float, t: float) -> Any:
    """Outside of a corner at the origin that is rounded with radius r + t and hollowed by r."""
    d = np.hypot(z - (r + t), y - (r + t))
    corner = (z < r + t) & (y < r + t)
    return ~corner | ((d <= r + t) & (d >= r))


def test_bent_sheet_by_counting_squares() -> None:
    r, t = 5.0, 3.0

    def channel(z: Any, y: Any) -> Any:
        sheet = (
            (z < t)
            | (y < t)
            | (y > 40 - t)
            | ((z < r + t) & (y < r + t))
            | ((z < r + t) & (y > 40 - r - t))
        )
        return sheet & bend(z, y, r, t) & bend(z, 40 - y, r, t)

    u, ref = steel("U 40x30x3", bend_radius=[5, "mm"]), squares(channel, 30, 40)
    for k, f in (("A", 1e6), ("Iy", 1e12), ("Iz", 1e12)):
        assert u[k] * f == NEAR(ref[k], rel=4e-3), k

    def lipped(z: Any, y: Any) -> Any:
        q = t + t
        near = [
            (z < q) & (y < q),
            (z < q) & (y > 60 - q),
            (z > 30 - q) & (y < q),
            (z > 30 - q) & (y > 60 - q),
        ]
        sheet = (z < t) | (y < t) | (y > 60 - t) | ((z > 30 - t) & ((y < 12) | (y > 48)))
        for m in near:
            sheet = sheet | m
        return (
            sheet
            & bend(z, y, t, t)
            & bend(z, 60 - y, t, t)
            & bend(30 - z, y, t, t)
            & bend(30 - z, 60 - y, t, t)
        )

    c, ref = steel("C 60x30x12x3"), squares(lipped, 30, 60)
    for k, f in (("A", 1e6), ("Iy", 1e12), ("Iz", 1e12)):
        assert c[k] * f == NEAR(ref[k], rel=4e-3), k


def test_z_and_l_have_the_length_of_their_middle_line() -> None:
    t, r = 3.0, 3.0
    arc = math.pi / 2 * (r + t / 2)
    z = steel("Z 50x30x3")
    assert z["A"] * 1e6 == NEAR(t * (2 * (30 - r - t) + 50 - 2 * (r + t) + 2 * arc), rel=2e-3)
    assert "centroid_y" not in z  # the same turned half a turn
    angle = steel("LB 40x40x3")
    assert angle["A"] * 1e6 == NEAR(t * (2 * (40 - r - t) + arc), rel=2e-3)


def test_bars_and_tee() -> None:
    f = steel("FL 50x5")
    assert (f["A"], f["Iy"], f["Wpl_y"]) == NEAR(
        (2.5e-4, 0.005 * 0.05**3 / 12, 0.005 * 0.05**2 / 4)
    )
    assert steel("FL 200x5")["It"] == NEAR(0.2 * 0.005**3 / 3, rel=0.02)
    q = steel("SQ 20")
    assert q["It"] == NEAR(0.1406 * 0.02**4, rel=3e-3) and q["A"] == NEAR(4e-4)
    d = steel("RD 20")
    assert d["Iy"] == NEAR(math.pi * 0.02**4 / 64) and d["It"] == NEAR(2 * d["Iy"])
    h = steel("HEX 17")
    assert h["A"] == NEAR(math.sqrt(3) / 2 * 0.017**2) and h["Iy"] == NEAR(
        5 * math.sqrt(3) / 144 * 0.017**4
    )
    tee = steel("T 50x6")
    ref = squares(lambda z, y: (y > 44) | (abs(z - 25) < 3), 50, 50)
    assert (tee["A"] * 1e6, tee["Iy"] * 1e12, tee["Iz"] * 1e12) == NEAR(
        (ref["A"], ref["Iy"], ref["Iz"]), rel=5e-3
    )
    assert steel("SQ 40x3")["name"].startswith("SHS") and "one size" in bad(
        "steel_profile", profile="RD 20x3"
    )


def test_round_corners_of_an_outline() -> None:
    pts = outline([(0, 0, 1), (4, 0, 1), (4, 3, 1), (0, 3, 1)], 200)
    x, y = pts[:, 0], pts[:, 1]
    area = abs(float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))) / 2
    assert area == NEAR(12 - 4 + math.pi, rel=1e-5)


def test_choice_among_sizes_that_are_made() -> None:
    for series in ("SHS", "RHS", "CHS", "L", "UPE"):
        r = full("steel_profile", series=series, W_needed=[20, "cm3"])
        assert r["result"]["Wel_y"] >= 20e-6 and not any(
            "not in the usual range" in w for w in r["warnings"]
        )
    cold = run("steel_profile", series="SHS", W_needed=[20, "cm3"], forming="cold")
    assert cold["Wel_y"] >= 20e-6
    assert any("usual range" in w for w in full("steel_profile", profile="SHS 61x3")["warnings"])
    assert "bends do not fit" in bad("steel_profile", profile="U 10x10x3", bend_radius=[9, "mm"])
    assert "bent sheet" in bad("steel_profile", profile="IPE 100", bend_radius=[2, "mm"])
    assert "class" in bad("steel_profile", profile="FL 50x5", fy=235e6)


# ------------------------------------------------------------------ slotted profiles


def test_slotted_tables_are_possible() -> None:
    for maker, t in slotted().items():
        assert len(t["rows"]) >= 5, maker
        for name, r in t["rows"].items():
            slot, area, ix, iy, wx, wy, _it, mass = r[:8]
            assert mass == NEAR(0.27 * area, rel=0.08, abs=0.07), (maker, name)
            assert slot and min(ix, iy, wx, wy) > 0
            # the radius of gyration stays inside the section: I/W is its half height
            for i, w in ((ix, wx), (iy, wy)):
                assert math.sqrt(i / area) < i / w * 1.16, (maker, name)


def march(support: str, span: float, ei: float, force: float, line: float) -> float:
    """Largest deflection by finite differences of the fourth order equation, without formulas."""
    n = 400
    h = span / n
    k = np.zeros((n + 5, n + 5))  # nodes -2 ... n + 2
    b = np.zeros(n + 5)
    for i in range(2, n + 3):
        k[i, i - 2 : i + 3] = np.array([1, -4, 6, -4, 1]) * ei / h**4
        b[i] = line
    first, last = 2, n + 2
    b[last if support == "cantilever" else (first + last) // 2] += (
        force / h * (2 if support == "cantilever" else 1)
    )
    k[first] = 0
    k[first, first], b[first] = 1, 0
    if support == "simple":
        k[0, first - 1 : first + 2] = [1, -2, 1]
    else:
        k[0, [first - 1, first + 1]] = [-1, 1]
    k[1, 0], b[1] = 1, 0
    if support == "cantilever":  # free end: no moment, no shear left
        k[last + 1, last - 1 : last + 2] = [1, -2, 1]
        k[last + 2, last - 2 : last + 3] = [-1, 2, 0, -2, 1]
    else:
        k[last] = 0
        k[last, last], b[last] = 1, 0
        if support == "simple":
            k[last + 1, last - 1 : last + 2] = [1, -2, 1]
        else:
            k[last + 1, [last - 1, last + 1]] = [-1, 1]
        k[last + 2, last + 2] = 1
    return float(np.abs(np.linalg.solve(k, b)).max())


@pytest.mark.parametrize("support", ["cantilever", "simple", "fixed"])
def test_deflection_against_finite_differences(support: str) -> None:
    r = run("slotted_profile", profile="Bosch 45x45L", length=1, F=300, q=200, support=support)
    ei = 70e9 * r["I"]
    assert r["deflection"] == NEAR(march(support, 1.0, ei, 300, 200 + 1.6 * 9.80665), rel=0.01)


def test_stress_choice_and_slot() -> None:
    r = run("slotted_profile", profile="45x45L", length=1, F=500)
    weight = 1.6 * 9.80665
    assert r["stress"] == NEAR((500 / 4 + weight / 8) / 5.2e-6) and r["safety"] == NEAR(
        195e6 / r["stress"]
    )
    tip = run("slotted_profile", profile="45x45L", length=1, F=500, support="cantilever")
    assert tip["stress"] == NEAR((500 + weight / 2) / 5.2e-6)
    best = run("slotted_profile", maker="Bosch", length=1.5, F=800, deflection_max=[2, "mm"])
    assert best["ok"] and best["deflection"] <= 0.002
    for name, row in slotted()["Bosch Rexroth"]["rows"].items():  # nothing lighter holds
        if row[7] < best["mass_per_length"]:
            assert (
                run(
                    "slotted_profile",
                    profile=f"Bosch {name}",
                    length=1.5,
                    F=800,
                    deflection_max=[2, "mm"],
                )["ok"]
                is False
            )
    assert run("slotted_profile", maker="Bosch", pull=5000)["slot_force_nut"] >= 10000
    assert run("slotted_profile", profile="40x80L", axis="weak")["I"] == NEAR(17.3e-8)
    assert run("slotted_profile", profile="40x80L", maker="Bosch", axis="strong")["I"] == NEAR(
        63.4e-8
    )
    assert "not in the table" in bad("slotted_profile", profile="33x33") and "span" in bad(
        "slotted_profile", profile="45x45L", F=5
    )
    assert "another slot" in bad(
        "slotted_profile", profile="Bosch 45x45L", slot=6
    ) and "Makers" in bad("slotted_profile", profile="zz")
    assert "what it must hold" in bad("slotted_profile") and "No profile" in bad(
        "slotted_profile", length=10, F=1e6
    )


def test_item_profiles_by_their_usual_names() -> None:
    a, b = (
        run("slotted_profile", profile="item 8 40x40 light"),
        run("slotted_profile", profile="40x40 light"),
    )
    assert a == b and (a["A"] * 1e4, a["I"] * 1e8, a["mass_per_length"]) == NEAR((6.46, 9.0, 1.74))
    assert len(slotted()["item"]["rows"]) > 140


def test_l_shaped_profiles_take_the_far_fibre() -> None:
    """Three equal squares: centroid at 5/6 of the side of one, so the far fibre is 7/6 of it away."""
    row = slotted()["Bosch Rexroth"]["rows"]["40x80x80L"]
    assert row[4] <= row[2] / (4 * 7 / 6) * 1.01


def test_accessories_hold_less_than_the_profile_slot_allows() -> None:
    rows = slotted()["Bosch Rexroth"]["rows"]
    weakest = {
        s: min(r[9][0] for r in rows.values() if r[9] and r[0] == s) for s in ("6", "8", "10")
    }
    for size in ("6 M4", "8 M6", "10 M8"):
        assert (
            run("part_size", standard="Slot T-nut", size=size)["force"]
            == weakest[size.split(" ")[0]]
        )
    small, big = (run("part_size", standard="Slot bracket", size=s) for s in ("20x20", "100x100"))
    assert small["force"] < big["force"] and small["moment_1"] <= small["moment_2"]
    c = run("part_size", standard="Slot connector", size="bolt d17 L40")
    assert (c["torque"], c["force"], c["moment"], c["torsion"]) == (25, 4000, 180, 40)
    foot = run("part_size", standard="Levelling foot", size="M12 D44 L85")
    # a steel spindle M12 at 10 kN stays far from its yield
    assert foot["force"] / run("thread_size", size="M12")["stress_area"] < 240e6
    assert run("part_size", standard="Slot geometry", size="8")["inside"] == NEAR(0.0165)


@pytest.mark.parametrize("key", ["slotted_profile_frame", "welded_tube_frame"])
def test_frames_from_start_to_end(key: str) -> None:
    r = full("project_run", id=key, use_examples="yes")["result"]
    steps = {s["name"]: s["result"] for s in r["steps"]}
    assert all(s.get("ok", True) is True for s in steps.values())
    if key == "welded_tube_frame":
        tube = steps["tube"]
        assert tube["Wel_y"] >= 5000 * 1.5 / 4 * 2 / 235e6 * 0.999
        assert 5000 * 1.5**3 / (48 * 210e9 * tube["Iy"]) <= 0.004


def test_moments_of_an_even_load_and_limits() -> None:
    p: dict[str, Any] = {"profile": "Bosch 45x45L", "length": 1}
    empty, loaded = (run("slotted_profile", **p, q=q, support="fixed") for q in (0, 1200))
    assert (loaded["stress"] - empty["stress"]) * loaded["W"] == NEAR(1200 / 12)  # at the walls
    limit = (
        run("slotted_profile", **p, F=500)["deflection"] * 500
    )  # the span over 500 when nothing is said
    assert 0 < limit < 1
    stiff = run("slotted_profile", profile="Bosch 45x45L", length=0.5, F=300, support="cantilever")
    assert stiff["deflection"] > 0.5 / 500 and stiff["ok"] is False
    # short and heavy: stiff enough, too much stress for a safety of 2
    short = run("slotted_profile", profile="Bosch 45x45L", length=0.1, F=25000)
    assert short["deflection"] < 0.0002 and 1 < short["safety"] < 2 and short["ok"] is False


def test_torsion_of_thin_and_solid_bars() -> None:
    t = 0.003
    assert steel("U 40x40x3")["It"] == NEAR(steel("U 40x40x3")["A"] * t**2 / 3)
    assert steel("T 50x6")["It"] == NEAR((0.05 + 0.044) * 0.006**3 / 3)
    assert steel("FL 50x5")["Av_z"] == NEAR(5 / 6 * 2.5e-4)
    # a hexagon lies between the circle inside it and the circle outside it
    inner, outer = math.pi * 0.017**4 / 32, math.pi * (0.017 * 2 / math.sqrt(3)) ** 4 / 32
    assert inner < steel("HEX 17")["It"] < outer and steel("HEX 17")["It"] == NEAR(
        1.15 * inner, rel=0.03
    )
