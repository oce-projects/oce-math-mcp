"""Profiles, joints, teeth, cams, bearings (D183): published values, exact cases and independent numerical checks."""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest

from tests.conftest import ROOT, call, ok

EXAMPLES = json.loads((ROOT / "tests/examples_v046.json").read_text(encoding="utf-8"))


def run(op: str, **p: Any) -> dict[str, Any]:
    return ok("eng_calc", operation=op, params=p)


def bad(op: str, **p: Any) -> str:
    r = call("eng_calc", operation=op, params=p)
    assert not r["ok"], r
    return r["error"]["message"]


def warned(op: str, **p: Any) -> str:
    r = call("eng_calc", operation=op, params=p)
    assert r["ok"], r
    return " ".join(r["warnings"])


def near(x: Any, rel: float = 1e-9) -> Any:
    return pytest.approx(x, rel=rel, abs=0)


def mm(x: float) -> list[Any]:
    return [x, "mm"]


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples_answer_with_formula_and_units(op: str) -> None:
    pure = {
        *(
            "name",
            "ok",
            "class_bending",
            "class_compression",
            "load_factor",
            "yield_safety",
            "fatigue_safety",
        ),
        *(
            "worst_bolt",
            "worst_weld",
            "utilisation",
            "shear_use",
            "bearing_use",
            "bending_use",
            "combined_use",
        ),
        *(
            "share_of_flat",
            "active_turns",
            "legs_counted",
            "film_ratio",
            "regime",
            "stays_in_contact",
            "slip_safety",
        ),
        *(
            "contact_ratio",
            "overlap_ratio",
            "ratio",
            "k1",
            "k2",
            "K_total",
            "Y_F1",
            "Y_F2",
            "Y_S1",
            "Y_S2",
            "Z_H",
            "Z_eps",
        ),
        *(
            "S_F1",
            "S_F2",
            "S_H1",
            "S_H2",
            "kappa",
            "a_ISO",
            "a1",
            "buckling_safety",
            "critical_rpm",
            "screw_rpm",
        ),
    }
    for params in EXAMPLES[op]:
        r = call("eng_calc", operation=op, params=params)
        assert r["ok"] and r["formula_used"] and r["formatted"], r
        assert set(r["result"]) - pure <= set(r["units"]), (
            op,
            set(r["result"]) - pure - set(r["units"]),
        )


# ---------------------------------------------------------------- steel profiles

# published tables in cm: A, Iy, Wel,y, Wpl,y, Iz, Wel,z (makers of beams; UPN without Wpl)
TABLE = {
    "IPE 80": (7.64, 80.1, 20.0, 23.2, 8.49, 3.69),
    "IPE 200": (28.5, 1943, 194, 221, 142, 28.5),
    "IPE 600": (156, 92080, 3070, 3512, 3387, 308),
    "HEA 160": (38.8, 1673, 220, 245, 616, 77.0),
    "HE 200 B": (78.1, 5696, 570, 643, 2003, 200),
    "HEM 300": (303, 59200, 3480, 4080, 19400, 1250),
    "UPN 100": (13.5, 206, 41.2, 49.0, 29.3, 8.5),
    "UPN 200": (32.2, 1910, 191, 228, 148, 27.0),
    "UPN 400": (91.5, 20350, 1020, 1240, 846, 102),
}


@pytest.mark.parametrize("name", sorted(TABLE))
def test_profiles_against_the_tables_of_the_makers(name: str) -> None:
    r = run("steel_profile", profile=name)
    got = (
        r["A"] * 1e4,
        r["Iy"] * 1e8,
        r["Wel_y"] * 1e6,
        r["Wpl_y"] * 1e6,
        r["Iz"] * 1e8,
        r["Wel_z"] * 1e6,
    )
    for a, b in zip(got, TABLE[name], strict=True):
        assert a == near(b, 0.008)


def test_hollow_sections_of_en_10210() -> None:
    """SHS 100x4 of the standard: 15.2 cm2, 232 cm4, 46.4 and 54.4 cm3, It 361 cm4."""
    r = run("steel_profile", profile="SHS 100x4")
    got = (r["A"] * 1e4, r["Iy"] * 1e8, r["Wel_y"] * 1e6, r["Wpl_y"] * 1e6, r["It"] * 1e8)
    for a, b in zip(got, (15.2, 232, 46.4, 54.4, 361), strict=True):
        assert a == near(b, 0.004)
    cold = run("steel_profile", profile="SHS 100x4", forming="cold")
    assert cold["A"] < r["A"] and cold["Iy"] < r["Iy"]
    tube = run("steel_profile", profile="CHS 60.3x3.2", length=2)
    assert tube["mass"] == near(2 * 7850 * math.pi / 4 * (0.0603**2 - 0.0539**2))
    assert tube["It"] == near(2 * tube["Iy"])


def test_profile_by_what_is_needed_is_the_lightest() -> None:
    r = run("steel_profile", series="IPE", W_needed=[200, "cm3"])
    assert r["name"] == "IPE 220" and r["Wel_y"] >= 200e-6
    assert (
        run("steel_profile", series="IPE", W_needed=[200, "cm3"], plastic="yes")["name"]
        == "IPE 200"
    )
    assert run("steel_profile", series="HEB", I_needed=[5000, "cm4"])["name"] == "HEB 200"
    assert "No IPE" in bad("steel_profile", series="IPE", W_needed=1)
    assert "sizes" in bad("steel_profile", profile="IPE 210")
    assert "not both" in bad("steel_profile", profile="IPE 200", series="IPE")
    assert run("steel_profile", profile="unp 100")["name"] == "UPN 100"


def test_class_of_a_section() -> None:
    a = run("steel_profile", profile="IPE 600", fy=[355, "MPa"])
    assert (a["class_bending"], a["class_compression"]) == (1, 4)
    b = run("steel_profile", profile="HEA 300", fy=[355, "MPa"])
    assert (b["class_bending"], b["class_compression"]) == (3, 3)
    assert "Class 4" in warned("steel_profile", profile="SHS 200x4", fy=[355, "MPa"])


def section(**p: Any) -> dict[str, Any]:
    return ok("geom3d_calc", operation="section_properties", params=p)


def test_any_outline_with_holes() -> None:
    box = section(
        points=[[0, 0], [60, 0], [60, 100], [0, 100]],
        holes=[[[10, 10], [50, 10], [50, 90], [10, 90]]],
    )
    known = section(shape="rect_tube", b=60, h=100, t=10)
    for k in ("area", "Ix", "Iy", "Wx", "Wy"):
        assert box[k] == near(known[k])
    assert box["Wpl_x"] == near((60 * 100**2 - 40 * 80**2) / 4, 1e-9)
    assert box["Wpl_y"] == near((100 * 60**2 - 80 * 40**2) / 4, 1e-9)
    # an equal angle bends about its diagonal
    angle = section(shape="polygon", points=[[0, 0], [50, 0], [50, 5], [5, 5], [5, 50], [0, 50]])
    assert abs(angle["principal_angle_deg"]) == near(45)
    assert angle["I_max"] + angle["I_min"] == near(angle["Ix"] + angle["Iy"])
    # the same rectangle turned by 30 degrees keeps its principal values
    c, s = math.cos(math.pi / 6), math.sin(math.pi / 6)
    turned = section(
        points=[[x * c - y * s, x * s + y * c] for x, y in ((0, 0), (80, 0), (80, 20), (0, 20))]
    )
    assert turned["I_max"] == near(20 * 80**3 / 12) and turned["I_min"] == near(80 * 20**3 / 12)
    # the axis of the largest moment is the short side, at 30 + 90 degrees
    assert math.cos(math.radians(2 * (turned["principal_angle_deg"] - 120))) == near(1)


# ---------------------------------------------------------------- teeth


def test_spans_of_the_gear_guide_of_a_maker() -> None:
    """KHK gear guide, tables 5.10 and 5.11: 32.8266 mm over 4 teeth, 42.0085 mm over 5."""
    a = run("gear_tooth", m=mm(3), z1=24, z2=24, x1=0.4)
    assert a["k1"] == 4 and a["span_1"] == near(32.8266e-3, 2e-6)
    b = run("gear_tooth", m=mm(3), z1=24, z2=24, x1=0.4, beta_deg=25)
    assert b["k1"] == 5 and b["span_1"] == near(42.0085e-3, 2e-6)


def test_shifted_pair_of_the_gear_guide() -> None:
    """Tables 4.3 and 4.4: z 12 and 24, x 0.6 and 0.36: 56.4999 mm, 26.0886 degrees."""
    r = run("gear_tooth", m=mm(3), z1=12, z2=24, x1=0.6, x2=0.36)
    assert r["a"] == near(56.4999e-3, 2e-6) and r["working_angle_deg"] == near(26.0886, 2e-6)
    assert abs(r["backlash"]) < 1e-12
    wide = run("gear_tooth", m=mm(3), z1=12, z2=24, x1=0.6, x2=0.36, a=mm(56.6))
    assert wide["backlash"] == near(2 * (56.6e-3 - r["a"]) * math.tan(math.radians(26.0886)), 0.01)
    assert "jam" in bad("gear_tooth", m=mm(3), z1=12, z2=24, x1=0.6, x2=0.36, a=mm(56.4))


@pytest.mark.parametrize("z", [15, 16, 31])
def test_pins_touch_the_flanks(z: int) -> None:
    """The distance from the centre of the pin to the involute, computed point by point, is its radius."""
    m, x, dp = 2.0, 0.2, 3.4
    q = {"m": mm(m), "z1": z, "z2": 40, "x1": x, "pin_d": mm(dp), "thinning": mm(0.05)}
    r = run("gear_tooth", **q)
    over = r["over_pins_1"] * 1000
    centre = (over - dp) / 2 / (1 if z % 2 == 0 else math.cos(math.pi / 2 / z))
    rb = m * z / 2 * math.cos(math.radians(20))
    s = m * (math.pi / 2 + 2 * x * math.tan(math.radians(20))) - 0.05
    inv = math.tan(math.radians(20)) - math.radians(20)
    t = np.linspace(0, 1.2, 200_001)
    start = (
        s / (m * z) + inv
    )  # the flank begins on the base circle at this angle from the middle of the tooth
    px = rb * (np.cos(start - t) - t * np.sin(start - t))
    py = rb * (np.sin(start - t) + t * np.cos(start - t))
    gap = math.pi / z
    away = np.hypot(px - centre * math.cos(gap), py - centre * math.sin(gap)).min()
    assert away == near(dp / 2, 1e-6)
    thin = run("gear_tooth", **{**q, "thinning": 0.0})
    assert thin["span_1"] - r["span_1"] == near(0.05e-3 * math.cos(math.radians(20)))


def test_undercut_and_pointed_teeth_are_said() -> None:
    assert "undercut" in warned("gear_tooth", m=mm(2), z1=12, z2=40)
    assert "undercut" not in warned("gear_tooth", m=mm(2), z1=18, z2=40, thinning=mm(0.05))
    assert "pointed" in warned("gear_tooth", m=mm(2), z1=10, z2=40, x1=0.9)
    assert "No play" in warned("gear_tooth", m=mm(2), z1=20, z2=40)


@pytest.mark.parametrize(
    ("z", "form", "notch"),
    [(17, 2.97, 1.52), (20, 2.80, 1.55), (25, 2.62, 1.59), (30, 2.52, 1.625), (40, 2.40, 1.67), (60, 2.28, 1.73),
     (100, 2.18, 1.79), (200, 2.12, 1.865)],
)  # fmt: skip
def test_tooth_factors_against_a_textbook_table(z: int, form: float, notch: float) -> None:
    """Load at the tip, rack 1.25 and 0.38: the table of the ISO method used in textbooks."""
    from oce_math_mcp.tools.eng_teeth import root_factors

    yf, ys, _ = root_factors(z, 0.0, math.radians(20), 0.0, z + 2, 1.0, 1.0, (1.25, 0.38))
    assert yf == near(form, 0.008) and ys == near(notch, 0.004)


def test_tooth_root_against_the_cut_of_a_rack() -> None:
    """The chord at 30 degrees and its fillet, from the envelope of the rounded corner of the rack."""
    from oce_math_mcp.tools.eng_teeth import root_factors

    z, x, a = 22, 0.3, math.radians(20)
    _, _, got = root_factors(z, x, a, 0.0, z + 2.6, 1.0, 1.0, (1.25, 0.38))
    # centre of the corner of the rack, from the middle of the tooth space of the rack
    depth = 1.25 - 0.38 - x
    side = math.pi / 4 - 1.25 * math.tan(a) - 0.38 * (1 - math.sin(a)) / math.cos(a)
    r = z / 2
    roll = np.linspace(-0.5, 0.5, 400_001)
    # the gear rolls: in its frame the centre of the corner draws a trochoid
    cx, cy = side + r * roll, r - depth
    gx = cx * np.cos(roll) - cy * np.sin(roll)
    gy = cx * np.sin(roll) + cy * np.cos(roll)
    dx, dy = np.gradient(gx, roll), np.gradient(gy, roll)
    size = np.hypot(dx, dy)
    ex, ey = gx - 0.38 * dy / size, gy + 0.38 * dx / size
    if np.hypot(ex, ey).min() > np.hypot(gx, gy).min():
        ex, ey = gx + 0.38 * dy / size, gy - 0.38 * dx / size
    # angle from the middle of the tooth: half a pitch from the middle of the space
    phi = math.pi / z - np.arctan2(ex, ey)
    rad = np.hypot(ex, ey)
    tx, ty = rad * np.sin(phi), rad * np.cos(phi)
    slope = np.degrees(np.arctan2(np.abs(np.gradient(tx)), np.abs(np.gradient(ty))))
    near_root = (rad < z / 2 - 0.3) & (phi > 0)
    i = np.nonzero(near_root)[0][np.argmin(np.abs(slope[near_root] - 30))]
    assert 2 * tx[i] == near(got["chord"], 2e-3)


def test_gear_strength_scales_and_limits() -> None:
    q = {"m": mm(3), "z1": 20, "z2": 60, "b": mm(30), "T1": 100}
    r = run("gear_strength", **q, sigma_F_lim=[430, "MPa"], sigma_H_lim=[1500, "MPa"])
    assert r["tangential_force"] == near(100 / 0.03) and r["K_total"] == near(1.25 * 1.15 * 1.3)
    assert r["S_F1"] == near(860e6 / r["sigma_F1"]) and r["S_H1"] == near(1500e6 / r["sigma_H1"])
    twice = run("gear_strength", **{**q, "T1": 200})
    assert twice["sigma_F1"] == near(2 * r["sigma_F1"])
    assert twice["sigma_H1"] == near(math.sqrt(2) * r["sigma_H1"])
    same = run("gear_strength", **{**q, "T1": None, "P": 100 * 50}, n1=[50, "rad/s"])
    assert same["sigma_F1"] == near(r["sigma_F1"])
    # flank at the pitch point: Hertz of two cylinders, before the share of the contact and Z_B
    hertz = run("gear_contact", m=mm(3), z1=20, z2=60, b=mm(30), T1=100, E1=206e9, E2=206e9)
    pitch = run("gear_strength", **q, K_A=1, K_V=1, K_beta=1)
    assert pitch["sigma_H2"] / pitch["Z_eps"] == near(hertz["contact_stress"], 1e-3)
    assert (
        "ok" in r
        and r["ok"]
        and not run("gear_strength", **{**q, "T1": 900}, sigma_F_lim=[430, "MPa"])["ok"]
    )
    slant = run("gear_strength", **q, beta_deg=20)
    assert slant["overlap_ratio"] > 1 and slant["sigma_H1"] < r["sigma_H1"]
    assert "1 or more" in bad("gear_strength", **q, K_V=0.5)


# ---------------------------------------------------------------- cams


def test_peaks_of_the_laws_are_the_textbook_ones() -> None:
    """Cycloidal 2 and 6.2832; 3-4-5 1.875 and 5.7735; 4-5-6-7 2.1875 and 7.5132; harmonic 1.5708 and 4.9348."""
    beta, w = math.radians(80), 20.0
    laws = {
        "cycloidal": (2, 2 * math.pi),
        "poly_345": (1.875, 5.7735),
        "poly_4567": (2.1875, 7.5132),
        "harmonic": (math.pi / 2, math.pi**2 / 2),
    }
    for law, (v, a) in laws.items():
        r = run(
            "cam_profile",
            lift=0.01,
            rise_deg=80,
            law=law,
            n=[w, "rad/s"],
            base_radius=0.03,
            roller_radius=0.01,
        )
        assert r["velocity_max"] == near(v * 0.01 / beta * w, 1e-5)
        assert r["acceleration_max"] == near(a * 0.01 / beta**2 * w * w, 1e-4)


@pytest.mark.parametrize("offset", [0.0, 0.006, -0.006])
def test_radius_and_pressure_angle_against_the_drawn_path(offset: float) -> None:
    h, beta, rb, rr = 0.012, math.radians(70), 0.03, 0.008
    r = run(
        "cam_profile",
        lift=h,
        rise_deg=70,
        n=[100, "rpm"],
        base_radius=rb,
        roller_radius=rr,
        offset=offset,
    )
    t = np.linspace(0, beta, 200_001)
    up = h * (t / beta - np.sin(2 * math.pi * t / beta) / (2 * math.pi))
    radii, angles = [], []
    for lift in (up, up[::-1]):
        x = math.sqrt((rb + rr) ** 2 - offset**2) + lift
        path = (x + 1j * offset) * np.exp(1j * t)
        d1 = np.gradient(path, t)
        d2 = np.gradient(d1, t)
        bend = (d1.real * d2.imag - d1.imag * d2.real)[5:-5] / np.abs(d1[5:-5]) ** 3
        radii.append(1 / bend.max() - rr)
        normal = d1 / np.abs(d1) * -1j
        angles.append(np.degrees(np.abs(np.angle(normal / np.exp(1j * t))))[5:-5].max())
    assert r["radius_min"] == near(float(min(radii)), 1e-3)
    assert r["pressure_angle_deg"] == near(float(max(angles)), 1e-3)


def test_law_of_a_valve_cam() -> None:
    """Its derivatives agree, it starts and ends at rest, and the nose is softer than that of the other laws."""
    from oce_math_mcp.tools.eng_teeth import _law  # pyright: ignore[reportPrivateUsage]

    u = np.linspace(0, 1, 100_001)
    s, v, a, j = _law("valve", u)
    assert s[0] == 0 and s[-1] == near(1) and v[0] == 0 and abs(v[-1]) < 1e-12
    smooth = np.abs(u - 0.25) > 1e-3  # the acceleration has a corner between flank and nose
    smooth[[0, 1, -2, -1]] = False
    for low, high in ((s, v), (v, a), (a, j)):
        assert np.abs(np.gradient(low, u) - high)[smooth].max() < 1e-4 * np.abs(high).max()
    q = {
        "lift": 0.005,
        "rise_deg": 60,
        "n": [3000, "rpm"],
        "base_radius": 0.015,
        "follower": "flat",
    }
    soft, plain = run("cam_profile", **q, law="valve"), run("cam_profile", **q)
    assert (
        soft["deceleration_max"] < 0.6 * plain["deceleration_max"]
        and soft["radius_min"] > 0 > plain["radius_min"]
    )
    assert "without dwell" in bad("cam_profile", **q, law="valve", dwell_deg=10)


def test_flat_follower_spring_and_contact() -> None:
    q = {"lift": 0.008, "rise_deg": 75, "n": [3000, "rpm"], "base_radius": 0.02, "follower": "flat"}
    r = run("cam_profile", **q, mass=0.1, stiffness=10000, preload=150, width=0.01)
    assert r["pressure_angle_deg"] == 0 and r["stays_in_contact"] is False
    assert r["spring_force_needed"] == near(0.1 * r["deceleration_max"])
    assert "leaves the cam" in warned("cam_profile", **q, mass=0.1, stiffness=10000, preload=150)
    assert run("cam_profile", **q, mass=0.1, stiffness=60000, preload=900)["stays_in_contact"]
    rows = run("cam_profile", **q, points=3)["table"]
    assert rows[1] == [near(75), near(0.008)] and rows[0][1] == 0
    assert "Undercut" in warned(
        "cam_profile", lift=0.02, rise_deg=30, n=[60, "rpm"], base_radius=0.015, roller_radius=0.01
    )


# ---------------------------------------------------------------- bearings


def test_bearing_examples_of_a_maker() -> None:
    """JTEKT, bearing 6308: P = 3780 N with Fa = 1000 N; 96 % is a1 = 0.55; e_C 0.5 and kappa 0.92 give a_ISO 7.7."""
    q = {
        "C": 50900,
        "Fr": 3500,
        "Fa": 1000,
        "C0": 24000,
        "f0": 13.2,
        "type": "ball",
        "n": [800, "rpm"],
    }
    r = run(
        "bearing_life", **q, reliability=96, C_u=1850, e_C=0.5, viscosity=[20, "cSt"], d_m=mm(65)
    )
    assert r["P"] == near(3780, 0.003) and r["a1"] == near(0.55)
    assert r["viscosity_needed"] == near(21.7e-6, 0.002) and r["kappa"] == near(0.92, 0.003)
    assert r["a_ISO"] == near(7.7, 0.03)
    assert r["L10h"] == near(50900, 0.02)
    assert r["L_nmh"] == near(0.55 * r["a_ISO"] * r["L10h"])
    light = run("bearing_life", **{**q, "Fa": 300})
    assert light["P"] == 3500
    assert run("bearing_life", **q, reliability=0.9)["L10h"] == near(r["L10h"])


@pytest.mark.parametrize("kind", ["ball", "roller"])
def test_life_factor_has_no_steps(kind: str) -> None:
    """The three ranges of kappa meet at 0.4 and 1."""
    q = {
        "C": 50000,
        "P": 5000,
        "type": kind,
        "n": [1500, "rpm"],
        "C_u": 2000,
        "e_C": 0.4,
        "d_m": mm(60),
    }
    nu1 = 4500 * 1500**-0.5 * 60**-0.5
    for k in (0.4, 1.0):
        low, high = (
            run("bearing_life", **q, viscosity=[nu1 * k * s, "cSt"])["a_ISO"]
            for s in (0.9999, 1.0001)
        )
        assert low == near(high, 1e-3)
    assert run("bearing_life", **{**q, "C_u": 1e6}, viscosity=[nu1 * 4, "cSt"])["a_ISO"] == 50
    assert "far too thin" in bad("bearing_life", **q, viscosity=[nu1 * 0.05, "cSt"])
    assert "needs C_u, e_C" in bad("bearing_life", C=1, P=1, type=kind, C_u=1)


def test_two_tapered_bearings_balance_the_shaft() -> None:
    q = {"Fr_A": 5200, "Fr_B": 6800, "Y_A": 1.6, "Y_B": 1.48}
    r = run("bearing_pair", **q, Fa=1600)
    assert r["axial_A"] - r["axial_B"] == near(1600) and r["axial_B"] == near(6800 / 2.96)
    assert r["P_A"] == near(0.4 * 5200 + 1.6 * r["axial_A"]) and r["P_B"] == 6800
    back = run("bearing_pair", **q, Fa=-1600)
    assert back["axial_A"] == near(5200 / 3.2) and back["axial_B"] - back["axial_A"] == near(1600)
    ball = run("bearing_pair", Fr_A=1000, Fr_B=1000, Y_A=0.57, X=0.35, type="ball")
    assert ball["thrust_own_A"] == near(1000 * 0.65 / 0.57)
    both = run(
        "bearing_pair",
        **q,
        Fa=1600,
        C_A=68800,
        C_B=83900,
        n=[1000, "rpm"],
        life_required=[10000, "h"],
    )
    assert both["ok"] and both["life_hours_both"] < min(both["life_hours_A"], both["life_hours_B"])


def test_oil_film_of_a_ball_and_a_roller() -> None:
    """A ball on a flat: the pressure is that of Hertz; the film grows with speed as its power 0.68."""
    q = {"F": 50, "R_x": 0.01, "viscosity": 0.05, "speed": 1.0}
    r = run("oil_film", kind="point", **q)
    hertz = run(
        "contact_hertz",
        geometry="sphere",
        F=50,
        R1=0.01,
        E1=206e9,
        nu1=0.3,
        E2=206e9,
        nu2=0.3,
    )
    assert r["contact_pressure"] == near(hertz["p0"], 0.03)
    assert run("oil_film", kind="point", **{**q, "speed": 2.0})["film_min"] / r["film_min"] == near(
        2**0.68
    )
    line = run(
        "oil_film", kind="line", length=0.02, **q, roughness_1=[0.2, "um"], roughness_2=[0.2, "um"]
    )
    assert line["film_ratio"] == near(line["film_min"] / (0.2e-6 * math.sqrt(2)))


# ---------------------------------------------------------------- joints


def test_preload_and_torque_of_the_published_table() -> None:
    """Bossard after VDI 2230:2015, M12 of class 8.8, friction 0.14: 41.9 kN and 93 N m."""
    r = run(
        "bolted_joint",
        size="M12",
        grade="8.8",
        clamp_length=mm(40),
        load_max=1000,
        mu_thread=0.14,
        mu_head=0.14,
    )
    assert r["preload_allowed"] == near(41900, 0.02) and r["torque"] == near(93, 0.03)


def test_forces_in_a_preloaded_bolt_balance() -> None:
    q = {"size": "M12", "grade": "10.9", "clamp_length": mm(40), "load_max": 15000, "clamp_force": 5000, "embedding": [8, "um"],
         "tightening_factor": 1.6, "load_introduction": 1.0}  # fmt: skip
    r = run("bolted_joint", **q)
    s, k = r["bolt_compliance"], r["parts_compliance"]
    assert r["load_factor"] == near(k / (s + k)) and r["embedding_loss"] == near(8e-6 / (s + k))
    assert r["preload_min_needed"] == near(
        5000 + (1 - r["load_factor"]) * 15000 + r["embedding_loss"]
    )
    exact = run("bolted_joint", **{**q, "preload": r["preload_max_needed"]})
    assert exact["clamp_force_left"] == near(5000) and exact["ok"]
    assert not run("bolted_joint", **{**q, "preload": 0.9 * r["preload_max_needed"]})["ok"]
    assert "separate" in warned("bolted_joint", **{**q, "preload": 10000})
    area = math.pi / 4 * (12e-3 - 0.938194 * 1.75e-3) ** 2
    assert r["alternating_stress"] == near(r["load_factor"] * 15000 / (2 * area), 1e-5)
    # wide parts: the cone of 2230 is close to a solid sleeve of the mean diameter of the cone
    slip = run("bolted_joint", **{**q, "clamp_force": None, "shear_force": 2000, "mu_slip": 0.2})
    assert slip["preload_min_needed"] == near(r["preload_min_needed"] + 5000)


def test_cone_of_compression_against_its_integral() -> None:
    q = {"size": "M16", "clamp_length": mm(50), "load_max": 1, "head_d": mm(24), "hole_d": mm(17.5)}
    for outer in (0.030, 0.2):
        r = run("bolted_joint", **q, outer_d=outer)
        tan = 0.362 + 0.032 * math.log(50 / 24 / 2) + 0.153 * math.log(outer / 0.024)
        x = np.linspace(0, 0.05, 200_001)
        d = np.minimum(0.024 + 2 * tan * np.minimum(x, 0.05 - x), outer)
        soft = np.trapezoid(1 / (205e9 * math.pi / 4 * (d**2 - 0.0175**2)), x)
        assert r["parts_compliance"] == near(soft, 1e-6)


def test_bolt_group_is_in_balance() -> None:
    bolts = [[0, 0], [0.08, 0.01], [0.02, 0.1], [0.09, 0.13], [0.05, 0.06]]
    q = {"Fx": 3000, "Fy": -8000, "Fz": 2000, "x": 0.3, "y": 0.05, "z": 0.1}
    r = run("bolt_group", bolts=bolts, **q)
    pts, pull = np.array(bolts), np.array(r["tension_forces"])
    assert pull.sum() == near(2000)
    # moments of the load about the origin, held by the pulls
    assert (pull * pts[:, 1]).sum() == near(0.05 * 2000 - 0.1 * -8000)
    assert -(pull * pts[:, 0]).sum() == near(0.1 * 3000 - 0.3 * 2000)
    two = run("bolt_group", bolts=[[0, 0], [0, 0.1]], Mz=100)
    assert two["shear_forces"] == [near(1000), near(1000)]
    assert "one line" in bad("bolt_group", bolts=[[0, 0], [0, 0.1]], My=100)
    line = run("bolt_group", bolts=[[0, 0], [0, 0.1]], Mx=100)
    assert sorted(line["tension_forces"]) == [near(-1000), near(1000)]
    use = run(
        "bolt_group",
        bolts=[[0, 0]],
        Fx=1000,
        Fz=1000,
        shear_resistance=4000,
        tension_resistance=5000,
    )
    assert use["utilisation"] == near(0.25 + 0.2 / 1.4)


def test_weld_group_in_simple_cases() -> None:
    # two welds along the pull: only shear along the weld
    q = {"welds": [[0, 0, 0, 0.1], [0.08, 0, 0.08, 0.1]], "a": 0.004}
    r = run("weld_group", **q, Fy=20000, x=0.04, y=0.05)
    tau = 20000 / (0.2 * 0.004)
    assert r["tau_par"] == near(tau) and r["stress_equivalent"] == near(math.sqrt(3) * tau)
    assert r["utilisation"] == near(math.sqrt(3) * tau * 0.8 * 1.25 / 360e6)
    # pulled away from the plate: half in tension across the throat, half in shear
    up = run("weld_group", **q, Fz=20000, x=0.04, y=0.05)
    assert up["sigma_perp"] == near(tau / math.sqrt(2)) == near(up["tau_perp"])
    # twisting: polar moment of two lines
    twist = run("weld_group", **q, Mz=500)
    polar = 2 * (0.1**3 / 12 + 0.1 * 0.04**2)
    assert twist["force_per_length"] == near(500 / polar * math.hypot(0.04, 0.05))
    # bending about x of two lines along y
    bend = run("weld_group", **q, Mx=100)
    assert bend["force_per_length"] == near(100 / (2 * 0.1**3 / 12) * 0.05)
    again = run("weld_group", **{**q, "a": bend["throat_needed"]}, Mx=100)
    assert again["utilisation"] == near(1)
    assert "one line" in bad("weld_group", welds=[[0, 0, 0, 0.1]], a=0.004, My=10)


def test_pin_of_the_eurocode() -> None:
    q = {
        "F": 50000,
        "t_middle": 0.02,
        "t_outer": 0.012,
        "gap": 0.001,
        "fy_pin": 640e6,
        "fu_pin": 800e6,
        "fy_plate": 235e6,
    }
    r = run("pin_joint", **q, d=0.024)
    assert r["pin_moment"] == near(50000 / 8 * (0.02 + 0.004 + 0.024))
    assert r["shear_use"] == near(25000 / (0.6 * math.pi / 4 * 0.024**2 * 800e6 / 1.25))
    assert r["bearing_use"] == near(50000 / (1.5 * 0.024 * 235e6 * 0.02))
    assert r["bending_use"] == near(r["pin_moment"] / (1.5 * math.pi * 0.024**3 / 32 * 640e6))
    least = run("pin_joint", **q, d=r["d_needed"])
    assert max(
        least[k] for k in ("shear_use", "bearing_use", "bending_use", "combined_use")
    ) == near(1, 1e-6)
    assert "tilts" in warned("pin_joint", **q, planes=1)


def test_disc_spring_of_din_2093() -> None:
    """Disc A 50: 50 x 25.4 x 3, h0 1.1: 11,976 N at 75 % of h0, 1418 MPa inside, 1134 MPa outside."""
    q = {"D_o": mm(50), "D_i": mm(25.4), "t": mm(3), "h0": mm(1.1)}
    r = run("disc_spring", **q, deflection=mm(0.825))
    assert r["force"] == near(11976, 1e-4)
    assert r["stress_2"] == near(1418e6, 1e-3) and r["stress_3"] == near(1134e6, 1e-3)
    pile = run("disc_spring", **q, F=2 * 11976.45, parallel=2, series=5)
    assert pile["deflection"] == near(5 * 0.825e-3, 1e-5) and pile["stiffness"] == near(
        r["stiffness"] * 2 / 5, 1e-5
    )
    assert pile["stack_height"] == near(5 * 7.1e-3)
    step = run("disc_spring", **q, deflection=mm(0.826))
    assert (step["force"] - r["force"]) / 1e-6 == near(r["stiffness"], 1e-3)
    assert (step["energy"] - r["energy"]) / 1e-6 == near(r["force"], 1e-3)
    assert "at most h0" in bad("disc_spring", **q, deflection=mm(1.2))
    assert "75 %" in warned("disc_spring", **q, deflection=mm(1.0))


def test_torsion_and_leaf_springs() -> None:
    r = run("torsion_spring", d=0.003, D=0.025, N=6, torque=2)
    assert r["angle_deg"] == near(math.degrees(2 * 64 * 0.025 * 6 / (206e9 * 0.003**4)))
    assert run("torsion_spring", d=0.003, D=0.025, N=6, angle_deg=r["angle_deg"])["torque"] == near(
        2
    )
    c = 25 / 3
    assert r["stress"] == near((4 * c * c - c - 1) / (4 * c * (c - 1)) * 64 / (math.pi * 0.003**3))
    q = {"kind": "leaf", "L": 0.4, "b": 0.05, "t": 0.006, "F": 500}
    one = run("torsion_spring", **q)
    assert one["deflection"] == near(500 * 0.4**3 / (3 * 206e9 * 0.05 * 0.006**3 / 12))
    x = np.linspace(0, 0.4, 200_001)
    width = 0.05 * 4 * (0.25 + 0.75 * x / 0.4)
    four = run("torsion_spring", **q, leaves=4)
    assert four["deflection"] == near(
        np.trapezoid(500 * x * x / (206e9 * width * 0.006**3 / 12), x), 1e-7
    )


def test_coupling_and_split_hub() -> None:
    r = run("shaft_coupling", torque=5, stiffness=500, J_motor=2e-4, J_load=5e-4, ratio=1)
    assert r["torque_to_choose"] == near(7.5)
    assert r["frequency"] == near(math.sqrt(500 * (1 / 2e-4 + 1 / 5e-4)) / (2 * math.pi))
    geared = run("shaft_coupling", torque=5, stiffness=500, J_motor=2e-4, J_load=5e-2, ratio=10)
    assert geared["frequency"] == near(r["frequency"])
    assert "near the natural" in warned(
        "shaft_coupling", torque=5, stiffness=500, J_motor=2e-4, J_load=5e-4, excitation=300
    )
    hub = run(
        "shaft_coupling",
        kind="clamp",
        torque=5,
        d=0.012,
        screws=2,
        screw_force=3000,
        mu=0.15,
        length=0.02,
    )
    assert hub["torque_slip"] == near(0.15 * 2 * 3000 * 0.012) and hub["torque_slip_even"] == near(
        hub["torque_slip"] * math.pi / 2
    )
    again = run(
        "shaft_coupling",
        kind="clamp",
        torque=5,
        d=0.012,
        screws=2,
        screw_force=hub["screw_force_needed"],
        mu=0.15,
    )
    assert again["slip_safety"] == near(2) and again["ok"]


def test_sling_with_four_legs_counts_three() -> None:
    r = run("sling_load", mass=2000, legs=4, angle_deg=45)
    assert (
        r["leg_force"] == near(2000 * 9.80665 / 3 / math.cos(math.pi / 4))
        and r["legs_counted"] == 3
    )
    two = run("sling_load", mass=1000, legs=2, leg_length=2, spread=2)
    assert two["angle_deg"] == near(30) and two["wll_needed"] == near(500 / math.cos(math.pi / 6))
    side = run("sling_load", mass=1000, legs=2, offset=0.1)
    assert side["wll_needed"] == near(600)
    assert "at most 60" in bad("sling_load", mass=1000, legs=2, angle_deg=61)
    assert run("sling_load", mass=1000, legs=1, hitch="choke")["wll_needed"] == near(1250)


# ---------------------------------------------------------------- operations that grew


def test_spring_fatigue_and_tension_spring() -> None:
    q = {"d": 0.004, "D": 0.03, "Na": 8, "G": 81.5e9}
    r = run("spring_helical", **q, F_min=100, F_max=400, R_m=1700e6)
    kb = (4 * 7.5 + 2) / (4 * 7.5 - 3)
    unit = kb * 8 * 0.03 / (math.pi * 0.004**3)
    assert r["tau_alternating"] == near(150 * unit) and r["tau_mean"] == near(250 * unit)
    su = 0.67 * 1700e6
    assert 1 / r["fatigue_safety"] == near(
        150 * unit / (241e6 / (1 - 379e6 / su)) + 250 * unit / su
    )
    assert (
        run("spring_helical", **q, F_min=100, F_max=400, R_m=1700e6, peened="yes")["fatigue_safety"]
        > r["fatigue_safety"]
    )
    pull = run("spring_helical", **q, F=100, F_initial=20)
    assert pull["deflection"] == near(80 / pull["k"]) and pull["sigma_hook"] > pull["tau"]
    assert "surge" in warned("spring_helical", **q, rho=7850, excitation=100)


def test_ball_screw_stiffness_and_warmth() -> None:
    q = {"kind": "screw", "F": 2000, "lead": 0.005, "root_diameter": 0.017, "free_length": 0.5}
    r = run("linear_motion", **q, nut_stiffness=3e8, support_stiffness=1.5e8, temperature_rise=10)
    rod = 206e9 * math.pi / 4 * 0.017**2 / 0.5
    assert r["screw_stiffness"] == near(rod) and 1 / r["stiffness"] == near(
        1 / rod + 1 / 3e8 + 1 / 1.5e8
    )
    assert r["thermal_growth"] == near(11.5e-6 * 10 * 0.5)
    both = run(
        "linear_motion", **q, support="fixed_fixed", nut_stiffness=3e8, support_stiffness=1.5e8
    )
    assert both["screw_stiffness"] == near(4 * rod)
    assert "2.83" in warned("linear_motion", **q, preload=500) and "2.83" not in warned(
        "linear_motion", **q, preload=1000
    )


def test_fit_with_roughness_and_speed() -> None:
    q = {"d": 0.05, "D_o": 0.1, "delta": 60e-6, "E_hub": 205e9, "nu_hub": 0.3}
    plain = run("interference_fit", **q)
    rough = run("interference_fit", **q, Rz_hub=[6, "um"], Rz_shaft=[4, "um"])
    assert rough["p"] == near(plain["p"] * 52 / 60) and rough["delta_effective"] == near(52e-6)
    w = 1000.0
    fast = run("interference_fit", **q, n=[w, "rad/s"], rho=7850)
    # same material, solid shaft: the interference lost is rho w^2 d (3 + nu) D_o^2 / (16 E)
    lost = 7850 * w * w * 0.05 * 3.3 * 0.1**2 / (16 * 205e9)
    assert fast["p"] == near(plain["p"] * (1 - lost / 60e-6))
    assert fast["n_release"] == near(w * math.sqrt(60e-6 / lost))
    assert run("interference_fit", **q, Re_hub=355e6)["yield_safety_hub"] == near(
        355e6 / plain["sigma_vm_hub"]
    )
    assert "Nothing is left" in bad(
        "interference_fit", **q, n=[1.01 * fast["n_release"], "rad/s"], rho=7850
    )


def test_position_tolerance_of_holes() -> None:
    a = run("position_tolerance", hole_min=mm(6.6), pin_max=mm(6))
    assert a["tolerance_allowed"] == near(0.6e-3)
    assert run("position_tolerance", hole_min=mm(6.6), pin_max=mm(6), fastener="fixed")[
        "tolerance_allowed"
    ] == near(0.3e-3)
    q = {"hole_min": mm(6.6), "tolerance": mm(0.4), "dx": mm(0.2), "dy": mm(0.1)}
    plain = run("position_tolerance", **q)
    assert plain["position_error"] == near(2 * math.hypot(0.2, 0.1) * 1e-3) and not plain["ok"]
    more = run("position_tolerance", **q, modifier="maximum_material", hole_actual=mm(6.7))
    assert more["bonus"] == near(0.1e-3) and more["virtual_size"] == near(6.2e-3) and more["ok"]


# ---------------------------------------------------------------- details that a wrong constant would change


def test_bolt_compliance_piece_by_piece() -> None:
    d, pitch, lk = 0.012, 0.00175, 0.04
    core, full = math.pi / 4 * (d - 1.226869 * pitch) ** 2, math.pi / 4 * d * d
    q = {"size": "M12", "clamp_length": lk, "shank_length": 0.02, "load_max": 1}
    r = run("bolted_joint", **q)
    want = (0.5 * d / full + 0.02 / full + 0.02 / core + 0.5 * d / core + 0.4 * d / full) / 205e9
    assert r["bolt_compliance"] == near(want) and r["fatigue_limit"] == near(
        0.85 * (150 / 12 + 45) * 1e6
    )
    screwed = run("bolted_joint", **q, tapped="yes", E_parts=70e9)
    assert screwed["bolt_compliance"] == near(
        want - 0.4 * d / full / 205e9 + 0.33 * d / full / 70e9
    )
    tan = 0.348 + 0.013 * math.log(lk / 0.018) + 0.193 * math.log(3)
    x = np.linspace(0, lk, 200_001)
    cone = np.trapezoid(
        1 / (70e9 * math.pi / 4 * (np.minimum(0.018 + 2 * tan * x, 0.054) ** 2 - 0.0132**2)), x
    )
    assert screwed["parts_compliance"] == near(cone, 1e-6)


def test_weld_pulled_at_45_degrees_takes_the_worse_side() -> None:
    """The throat may lie along or across the pull: across, all the force is shear."""
    r = run("weld_group", welds=[[0, 0, 0, 0.1]], a=0.004, Fx=10000, Fz=10000, y=0.05)
    pull = 10000 / (0.1 * 0.004) * math.sqrt(2)
    assert r["sigma_perp"] == 0 and r["tau_perp"] == near(pull)
    assert r["utilisation"] == near(math.sqrt(3) * pull * 0.8 * 1.25 / 360e6)


def test_signs_and_shares_of_springs_teeth_and_films() -> None:
    disc = run("disc_spring", D_o=mm(50), D_i=mm(25.4), t=mm(3), h0=mm(1.1), deflection=mm(0.825))
    assert disc["stress_1"] < -disc["stress_2"] and disc["stress_4"] < 0
    # a flat disc bends evenly: top and bottom of the inner edge have the same stress
    flat = run("disc_spring", D_o=mm(50), D_i=mm(25.4), t=mm(3), h0=mm(0.02), deflection=mm(0.02))
    assert flat["stress_1"] == near(-flat["stress_2"], 0.02)
    q = {"m": mm(3), "z1": 20, "z2": 60, "b": mm(30), "T1": 100}
    r = run("gear_strength", **q)
    assert r["Z_eps"] == near(math.sqrt((4 - r["contact_ratio"]) / 3))
    # Z_B: radii of curvature at the inner point of single contact against the pitch point
    base = [3 * z / 2 * math.cos(math.radians(20)) for z in (20, 60)]
    end = math.sqrt(33**2 - base[0] ** 2) - math.pi * 3 * math.cos(math.radians(20))
    line = 120 * math.sin(math.radians(20))
    pitch = [30 * math.sin(math.radians(20)), 90 * math.sin(math.radians(20))]
    want = math.sqrt(pitch[0] * pitch[1] / (end * (line - end)))
    assert want > 1 and r["sigma_H1"] / r["sigma_H2"] == near(want)
    film = {"kind": "line", "F": 1000, "length": 0.02, "R_x": 0.01, "viscosity": 0.05, "speed": 2.0}
    least = run("oil_film", **film)["film_min"]
    for ratio, name in ((3.1, "full film"), (2.9, "mixed"), (0.9, "boundary")):
        assert (
            run("oil_film", **film, roughness_1=least / ratio, roughness_2=1e-12)["regime"] == name
        )


def test_fast_hollow_shaft_and_thin_round_tube() -> None:
    q = {"d": 0.05, "D_o": 0.1, "d_i": 0.03, "delta": 60e-6, "E_hub": 205e9, "nu_hub": 0.3}
    hub = (3.3 * 0.1**2 + 0.7 * 0.05**2) - (3.3 * 0.03**2 + 0.7 * 0.05**2)
    lost = 7850 * 1000**2 * 0.05 * hub / (16 * 205e9)
    fast = run("interference_fit", **q, n=[1000, "rad/s"], rho=7850)
    assert fast["p"] == near(run("interference_fit", **q)["p"] * (1 - lost / 60e-6))
    assert run("steel_profile", profile="CHS 300x4", fy=235e6)["class_bending"] == 3
    assert run("steel_profile", profile="CHS 276x4", fy=235e6)["class_bending"] == 2
