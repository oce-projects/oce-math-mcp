"""Design of 3D-printed parts (D179): published examples and tests, then hand calculations written again here."""

from __future__ import annotations

import json
import math
import re
from typing import Any

import numpy as np
import pytest
from scipy.sparse import csr_matrix, lil_matrix
from scipy.sparse.linalg import spsolve

from tests.conftest import ROOT, call, ok

EXAMPLES = json.loads((ROOT / "tests/examples_v044.json").read_text(encoding="utf-8"))
MPA = 1e6


def run(op: str, **p: Any) -> dict[str, Any]:
    return ok("eng_calc", operation=op, params=p)


def refused(op: str, match: str, **p: Any) -> None:
    r = call("eng_calc", operation=op, params=p)
    assert not r["ok"] and re.search(match, r["error"]["message"]), r


def warned(op: str, match: str, **p: Any) -> bool:
    r = call("eng_calc", operation=op, params=p)
    assert r["ok"], r
    return any(re.search(match, w) for w in r["warnings"])


def text(op: str, **p: Any) -> str:
    return str(call("eng_calc", operation=op, params=p)["formatted"])


def mm(x: float) -> list[Any]:
    return [x, "mm"]


def near(x: float, rel: float = 1e-9) -> Any:
    return pytest.approx(x, rel=rel, abs=0)


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples_answer(op: str) -> None:
    for params in EXAMPLES[op]:
        r = call("eng_calc", operation=op, params=params)
        assert r["ok"] and r["formula_used"] and r["formatted"], r


# ---------------------------------------------------------------- published examples


def test_hook_of_the_bayer_guide() -> None:
    """Calculation example I: polycarbonate, 19 x 9.5 mm, undercut 2.4 mm, 2 % strain: 3.28 mm, 32.5 N, 58.5 N."""
    r = run("snap_arm", material="custom", E=1815 * MPA, strain_limit=0.02, length=mm(19), width=mm(9.5),
            undercut=mm(2.4), thickness=mm(3.28), taper="half_thickness", lead_angle_deg=30, friction=0.6)  # fmt: skip
    assert r["thickness_max"] == near(3.28e-3, 2e-3)
    assert r["bending_force"] == near(32.5, 4e-3)
    assert r["closing_force"] == near(58.5, 7e-3)
    assert r["opening_force"] == near(r["bending_force"] * 1.6 / 0.4)


def test_lamp_of_the_bayer_guide() -> None:
    """Annular example: 200 mm, wall 2.5 mm, 1 mm: X = 0.0017, 748 N and 1346 N."""
    r = run("snap_ring", material="custom", E=2200 * MPA, strain_limit=0.04, d=mm(200), wall=mm(2.5),
            undercut=mm(1), lead_angle_deg=30, friction=0.6)  # fmt: skip
    assert r["geometry_factor"] == near(1.7e-3, 1e-2)
    assert r["radial_force"] == near(748, 1e-2)
    assert r["closing_force"] == near(1346, 2e-2)
    assert r["strain"] == near(0.005)


@pytest.mark.parametrize(
    ("size", "ds", "pull", "torque"),
    [("M4", 4.3, 4500.0, 4.6), ("M5", 4.9, 5250.0, 5.8), ("M6", 5.6, 6500.0, 7.5)],
)
def test_screws_against_the_dupont_table(size: str, ds: float, pull: float, torque: float) -> None:
    """Tables 9.01 and 9.02, acetal of 72 MPa, engagement 2.5 d: their screw of diameter ds, scaled to the ISO size."""
    d = float(size[1:])
    r = run(
        "print_screw",
        size=size,
        material="custom",
        E=2.9e9,
        strength=72 * MPA,
        engagement=mm(2.5 * d),
        friction=0.2,
    )
    assert r["force_ultimate"] == near(pull * (d / ds) ** 2, 0.25)
    assert r["stripping_torque"] == near(torque * (d / ds) ** 3, 0.25)


def test_m3_joints_measured_in_petg() -> None:
    """Pull-out measured by CNC Kitchen in PETG of 50 MPa: insert 119 kg, nut in a pocket below 166 kg: we stay below."""
    petg = {"material": "PETG", "strength": 50 * MPA, "size": "M3"}
    insert = run("print_screw", method="insert", **petg)["force_ultimate"]
    nut = run("print_screw", method="nut", engagement=mm(10), **petg)["force_ultimate"]
    assert 0.6 * 119 * 9.81 < insert < 119 * 9.81
    assert 0.4 * 166 * 9.81 < nut < 166 * 9.81
    # screwed into the plastic: 118 kg and about 1 Nm
    L = 118 * 9.81 / (25 * MPA * math.pi * 2.675e-3)
    r = run("print_screw", engagement=L, **petg)
    assert r["force_ultimate"] == near(118 * 9.81, 1e-3)
    assert r["stripping_torque"] == near(1.0, 0.2)


def test_steel_shaft_in_acetal() -> None:
    """DuPont figure 9.09, equation 15, against interference_fit, another program in this server."""
    p = {
        "material": "custom",
        "E": 2.9e9,
        "strength": 72 * MPA,
        "d": mm(10),
        "D_o": mm(20),
        "L": mm(20),
    }
    r = run("print_press_fit", safety=1, **p)
    assert r["interference_max"] / 0.01 == near(0.030, 0.08)
    other = run("interference_fit", d=0.01, D_o=0.02, delta=r["interference"], E_hub=2.9e9, nu_hub=0.35, E_shaft=200e9,
                nu_shaft=0.3, mu=0.2, L=0.02)  # fmt: skip
    assert other["p"] == near(r["pressure"])
    assert other["sigma_t_hub"] == near(72 * MPA)
    assert other["F_axial"] == near(r["push_in_force"])
    assert r["holding_torque"] == near(other["T"] / 2)


def test_fatigue_curve() -> None:
    base = {
        "force": 1,
        "load": "tension",
        "b": mm(1),
        "h": mm(1),
        "strength": 50 * MPA,
        "safety": 1,
    }
    end = run("print_strength", load_type="cyclic", cycles=2e6, **base)["allowable_stress"]
    assert end == near(5 * MPA)
    short = run("print_strength", load_type="cyclic", cycles=2e3, **base)["allowable_stress"]
    assert short == near(5 * MPA * 1000 ** (1 / 5.5))
    assert run("print_strength", load_type="cyclic", cycles=2, **base)["allowable_stress"] == near(50 * MPA)  # fmt: skip


# ---------------------------------------------------------------- walls and holes


def test_wall_of_whole_perimeters() -> None:
    r = run("print_wall")
    step = 0.45 - 0.2 * (1 - math.pi / 4)
    assert r["perimeters"] == 3 and r["wall"] == near((0.45 + 2 * step) * 1e-3)
    assert r["walls"][0] == [1, near(0.45e-3)] and len(r["walls"]) == 6
    assert (r["pin_min"], r["hole_min"], r["raised_detail_min"]) == (near(1.8e-3), near(2e-3), near(0.9e-3))  # fmt: skip
    assert r["solid_layers"] == math.ceil((0.45 + 2 * step) / 0.2)
    for n in (4, 7, 12):  # exactly n perimeters, then a hair more
        t = 0.45 + (n - 1) * step
        assert run("print_wall", thickness=mm(t))["perimeters"] == n
        more = run("print_wall", thickness=mm(t + 0.001))
        assert more["perimeters"] == n + 1 and len(more["walls"]) == max(6, n + 1)
    w = run("print_wall", use="watertight", nozzle=mm(0.6))
    assert w["wall"] >= 2e-3 and w["perimeters"] == 5
    small = run("print_wall", use="watertight", nozzle=mm(0.25))
    assert small["wall"] >= 2e-3 > small["wall"] - small["line_spacing"]
    assert [run("print_wall", use=u)["perimeters"] for u in ("visual", "structural", "impact")] == [2, 4, 5]  # fmt: skip


def test_wall_limits_and_words() -> None:
    refused("print_wall", "too high", layer_height=mm(0.33))
    assert run("print_wall", layer_height=mm(0.32))["perimeters"] == 3
    refused("print_wall", "not possible", line_width=mm(0.81))
    refused("print_wall", "not possible", line_width=mm(0.23))
    refused("print_wall", "not possible", line_width=mm(0.25), layer_height=mm(0.25))
    assert run("print_wall", line_width=mm(0.8))["line_width"] == near(8e-4)
    refused("print_wall", "infill", thickness=mm(150), nozzle=mm(0.1))
    refused("print_wall", "mm", nozzle=0.4)
    assert warned("print_wall", "whole number", thickness=mm(1.75))
    assert not warned("print_wall", "whole number", thickness=mm(1.67))
    assert not warned("print_wall", "whole number")
    assert warned("print_wall", "Watertight", use="watertight")


def test_hole_and_its_test_piece() -> None:
    r = run("print_hole", d=mm(8), hole_error=mm(0.3), fit="press")
    assert r["hole_cad"] == near(8.22e-3) and r["clearance"] == near(-8e-5)
    assert r["test_holes"] == [near(8.22e-3 + k * 4e-5) for k in (-3, -2, -1, 0, 1, 2, 3)]
    got = {
        (m, f): run("print_hole", d=mm(8), material=m, fit=f)["clearance"]
        for m in ("PLA", "PETG")
        for f in ("snug", "sliding", "free", "print_in_place")
    }
    assert [got["PLA", f] for f in ("snug", "sliding", "free", "print_in_place")] == [
        near(x * 1e-3) for x in (0.1, 0.25, 0.4, 0.6)
    ]
    assert [got["PETG", f] for f in ("snug", "sliding", "free", "print_in_place")] == [
        near(x * 1e-3) for x in (0.1, 0.35, 0.5, 0.7)
    ]
    s = run("print_hole", d=mm(8), clearance=mm(0.2), scatter=mm(0.05), shaft="printed", shaft_error=mm(0.1))  # fmt: skip
    assert (s["clearance_min"], s["clearance_max"]) == (near(1.5e-4), near(2.5e-4))
    assert s["shaft_cad"] == near(7.9e-3) and s["hole_cad"] == near(8.4e-3)
    assert "7.9 mm" in text("print_hole", d=mm(8), shaft="printed", shaft_error=mm(0.1))


def test_teardrop() -> None:
    r = run("print_hole", d=mm(10), clearance=0, hole_error=0, axis="horizontal")
    top = 5 * math.sqrt(2)
    assert r["teardrop_top"] == near(top * 1e-3)
    assert r["flat_roof"] == near(5.2e-3)
    assert r["flat_roof_width"] == near(2 * (top - 5.2) * 1e-3)
    tiny = run("print_hole", d=mm(0.9), clearance=0, hole_error=0, axis="horizontal")
    assert tiny["flat_roof_width"] == 0.0
    assert "teardrop_top" not in run("print_hole", d=mm(10))


def test_hole_warnings() -> None:
    assert warned("print_hole", "hole_error not given", d=mm(8))
    assert not warned("print_hole", "hole_error not given", d=mm(8), hole_error=0)
    assert warned("print_hole", "seize", d=mm(8), clearance=mm(0.1))
    assert not warned("print_hole", "seize", d=mm(8), clearance=mm(0.11))
    assert not warned("print_hole", "seize", d=mm(8), fit="press")
    assert warned("print_hole", "weld", d=mm(8), fit="print_in_place")
    assert not warned("print_hole", "weld", d=mm(8), fit="print_in_place", layer_height=mm(0.15))
    assert warned("print_hole", "drill", d=mm(1.9)) and not warned("print_hole", "drill", d=mm(2))
    refused("print_hole", "shaft_error", d=mm(8), shaft_error=mm(0.1))
    refused("print_hole", "disappears", d=mm(1), clearance=mm(-1.3))


# ---------------------------------------------------------------- screws and threads


def test_self_tapping_by_hand() -> None:
    r = run("print_screw", size="M4", material="PLA", force=300)
    dp = 4 - 0.649519 * 0.7
    F = 52.3 / 2 * math.pi * dp * 2.5 * dp
    assert r["hole"] == near(dp * 1e-3) and r["hole_cad"] == near((dp + 0.2) * 1e-3)
    assert r["force_ultimate"] == near(F) and r["force_allowed"] == near(F / 2)
    assert r["depth"] == near((2.5 * dp + 1.4) * 1e-3) and r["boss_diameter"] == near(0.01)
    T = F * dp / 2 * 1e-3 * (0.3 + 0.2 + 0.7 / (math.pi * dp))
    assert r["stripping_torque"] == near(T) and r["tightening_torque"] == near(T / 2)
    assert r["utilisation"] == near(300 / (F / 2)) and r["ok"] is True
    side = run("print_screw", size="M4", material="PLA", axis="horizontal")
    assert side["force_ultimate"] == near(F / 2) and side["force_allowed"] == near(F / 2 / 3)
    assert warned("print_screw", "opens the layers", size="M4", axis="horizontal")
    assert run("print_screw", size="M4", force=5000)["ok"] is False
    assert "NOT enough" in text("print_screw", size="M4", force=5000)
    assert warned("print_screw", "Beyond", size="M4", engagement=mm(9))
    assert not warned("print_screw", "Beyond", size="M4")
    assert warned("print_screw", "Short", size="M4", engagement=mm(5.9))
    assert not warned("print_screw", "Short", size="M4", engagement=mm(6.1))


def test_insert_nut_and_washer_by_hand() -> None:
    a = run("print_screw", size="M5", method="insert", material="ABS", hole_error=0)
    assert a["force_ultimate"] == near(33.4 / 2 * 0.5 * math.pi * 6.4 * 9.5)
    assert (a["hole"], a["depth"], a["boss_diameter"]) == (
        near(6.4e-3),
        near(10.5e-3),
        near(11.6e-3),
    )
    b = run("print_screw", size="M8", method="insert", insert_diameter=mm(10), insert_length=mm(12))
    assert b["boss_diameter"] == near(18e-3) and b["depth"] == near(13e-3)
    assert b["force_ultimate"] == near(52.3 / 2 * 0.5 * math.pi * 120)
    refused("print_screw", "not in the table", size="M8", method="insert")
    refused("print_screw", "for method insert", size="M4", insert_length=mm(5))
    n = run("print_screw", size="M4", method="nut", engagement=mm(2), hole_error=mm(0.3))
    assert n["limited_by"] == "shear" and n["force_ultimate"] == near(52.3 / 2 * 2 * math.sqrt(3) * 7 * 2)  # fmt: skip
    assert n["pocket_flats"] == near(7.3e-3) and n["pocket_corners"] == near(7.3e-3 / math.cos(math.pi / 6))  # fmt: skip
    assert n["boss_diameter"] == near(n["pocket_corners"] + 4e-3) and n["depth"] == near(3.2e-3)
    c = run("print_screw", size="M4", method="nut")
    face = math.sqrt(3) / 2 * 49 - math.pi / 4 * 4.5**2
    assert c["limited_by"] == "crushing" and c["force_ultimate"] == near(52.3 * face)
    # default cover of two heights of the nut
    assert (
        run("print_screw", size="M2", method="nut", engagement=mm(3.2))["force_ultimate"]
        == run("print_screw", size="M2", method="nut")["force_ultimate"]
    )
    w = run("print_screw", size="M6", method="through", load_type="sustained")
    area = math.pi / 4 * (12**2 - 6.6**2)
    assert w["force_allowed"] == near(52.3 * area / 8) and w["washer"] == near(0.012)
    assert w["tightening_torque"] == near(0.2 * 52.3 * area / 8 * 6e-3) and "depth" not in w
    assert w["boss_diameter"] == near(0.014)
    assert warned("print_screw", "presses for years", size="M6", method="through")
    assert not warned("print_screw", "presses for years", size="M6", method="through", load_type="sustained")  # fmt: skip
    refused("print_screw", "M2 to M12", size="M16", method="nut")
    refused("print_screw", "coarse ISO thread", size="M4x0.5")
    refused("print_screw", "coarse ISO thread", size=4)


def test_printed_thread_by_hand() -> None:
    r = run("print_thread", size="M12", material="PETG", print="lying", force=500)
    P, c = 1.75, 0.35
    d1, d2, d3 = 12 - 1.082532 * P, 12 - 0.649519 * P, 12 - 1.226869 * P
    core = d3 - c / 2
    assert r["core_diameter"] == near(core * 1e-3) and r["external_diameter"] == near(11.65e-3)
    assert r["internal_minor_diameter"] == near(d1 * 1e-3)
    assert r["force_core"] == near(50.8 / 2 * math.pi / 4 * core**2)
    assert r["force_bolt_thread"] == near(50.8 / 4 * math.pi * d1 * 12 / P * (P / 2 + (d2 - d1 - c) / math.sqrt(3)))  # fmt: skip
    assert r["force_nut_thread"] == near(50.8 / 4 * math.pi * 12 * 12 / P * (P / 2 + (12 - d2 - c) / math.sqrt(3)))  # fmt: skip
    assert r["limited_by"] == "core" and r["force_allowed"] == r["force_core"]
    assert r["core_break_force"] == near(2 * r["force_core"])
    assert r["core_twist_torque"] == near(50.8 / 2 * math.pi * core**3 / 16 * 1e-3)
    assert r["utilisation"] == near(500 / r["force_core"]) and r["ok"] is True
    up = run("print_thread", size="M12", material="PETG")
    assert up["force_core"] == near(25.4 / 3 * math.pi / 4 * core**2)
    assert up["core_break_force"] == near(r["core_break_force"] / 2)
    assert up["force_nut_thread"] == near(r["force_nut_thread"])
    short = run("print_thread", size="M12", print="lying", engagement=mm(2))
    assert short["limited_by"] == "bolt thread" and short["layers_per_pitch"] == near(8.75)
    assert run("print_thread", size="M12", force=9e4)["ok"] is False
    refused("print_thread", "larger than the thread", size="M3", clearance=mm(1))


def test_printed_thread_m10_measured() -> None:
    """M10 bolts of PLA pulled upright broke at 105 kg and twisted at 2.6 Nm (IJRPR 2(4), 408): the allowed values stay below."""
    r = run("print_thread", size="M10")
    assert r["force_core"] < 105 * 9.81 and r["core_twist_torque"] / 3 < 2.6


def test_thread_warnings() -> None:
    assert warned("print_thread", "below M8", size="M6") and not warned("print_thread", "below M8", size="M8")  # fmt: skip
    assert warned("print_thread", "4 layers", size="M6", layer_height=mm(0.26))
    assert not warned("print_thread", "4 layers", size="M6", layer_height=mm(0.25))
    assert not warned("print_thread", "4 layers", size="M6", layer_height=mm(0.3), print="lying")
    assert warned("print_thread", "Upright", size="M12") and not warned(
        "print_thread", "Upright", size="M12", print="lying"
    )


# ---------------------------------------------------------------- snap fits and hinge


def test_arm_against_the_beam() -> None:
    r = run(
        "snap_arm",
        material="PETG",
        length=mm(20),
        thickness=mm(2),
        undercut=mm(1),
        width=mm(8),
        arms=3,
    )
    inertia = 8e-3 * 2e-3**3 / 12
    assert r["bending_force"] == near(
        3 * 2.12e9 * inertia * 1e-3 / 0.02**3, 6e-3
    )  # 0.67 instead of 2/3
    assert r["strain"] == near(1e-3 * 2e-3 / 0.67 / 4e-4) and r["ok"] is True
    assert r["strain_limit"] == near(0.051 * 0.42) and r["root_fillet"] == near(1e-3)
    t = math.tan(math.radians(30))
    assert r["closing_force"] == near(3 * r["bending_force"] * (0.4 + t) / (1 - 0.4 * t))
    assert r["opening_force"] == near(3 * r["bending_force"] * 1.4 / 0.6)
    assert r["undercut_max"] == near(0.67 * r["strain_limit"] * 0.2)
    assert r["thickness_max"] == near(0.67 * r["strain_limit"] * 0.4)
    assert r["length_min"] == near(math.sqrt(2e-6 / 0.67 / r["strain_limit"]))
    for taper, c in (("half_thickness", 1.09), ("quarter_width", 0.86)):
        s = run("snap_arm", length=mm(20), thickness=mm(2), undercut=mm(1), taper=taper)
        assert s["strain"] == near(1e-3 * 2e-3 / c / 4e-4) and s["width"] == near(8e-3)


def test_arm_finds_what_is_missing() -> None:
    p = {"material": "PETG", "width": mm(8)}
    y = run("snap_arm", length=mm(20), thickness=mm(2), **p)
    assert y["undercut"] == near(y["undercut_max"]) and y["strain"] == near(y["strain_limit"]) and y["ok"] is True  # fmt: skip
    h = run("snap_arm", length=mm(20), undercut=mm(4), **p)
    assert h["thickness"] == near(h["thickness_max"]) and h["strain"] == near(h["strain_limit"])
    assert run("snap_arm", length=mm(20), undercut=mm(1), **p)["thickness"] == near(2.5e-3)
    L = run("snap_arm", thickness=mm(1), undercut=mm(3), **p)
    assert L["length"] == near(L["length_min"]) and L["ok"] is True
    assert run("snap_arm", thickness=mm(2), undercut=mm(0.2), **p)["length"] == near(0.01)
    refused("snap_arm", "at least two", length=mm(20))
    bad = run("snap_arm", length=mm(10), thickness=mm(2), undercut=mm(1), material="PLA")
    assert bad["ok"] is False
    assert "it breaks" in text("snap_arm", length=mm(10), thickness=mm(2), undercut=mm(1), material="PLA")  # fmt: skip


@pytest.mark.parametrize(
    ("material", "lying", "upright"),
    [("PLA", 0.029, 0.018), ("PETG", 0.051, 0.025), ("ABS", 0.022, 0.022), ("ASA", 0.034, 0.0165), ("PC", 0.045, 0.027)],
)  # fmt: skip
def test_strain_limits(material: str, lying: float, upright: float) -> None:
    p = {"material": material, "length": mm(20), "thickness": mm(2)}
    assert run("snap_arm", use="once", **p)["strain_limit"] == near(0.7 * lying)
    assert run("snap_arm", **p)["strain_limit"] == near(0.42 * lying)
    assert run("snap_arm", print="upright", **p)["strain_limit"] == near(0.42 * upright)
    assert run("living_hinge", material=material)["strain_limit"] == near(0.42 * lying)


def test_arm_locks_and_warns() -> None:
    p = {
        "material": "PETG",
        "length": mm(20),
        "thickness": mm(2),
        "undercut": mm(1),
        "width": mm(8),
    }
    assert run("snap_arm", return_angle_deg=90, **p)["opening_force"] is None
    assert run("snap_arm", return_angle_deg=68.3, **p)["opening_force"] is None
    assert run("snap_arm", return_angle_deg=68, **p)["opening_force"] > 0
    assert "does not open" in text("snap_arm", return_angle_deg=90, **p)
    locked = call("eng_calc", operation="snap_arm", params={**p, "lead_angle_deg": 75})
    assert locked["result"]["closing_force"] is None and "does not close" in locked["formatted"]
    assert warned("snap_arm", "opens the layers", print="upright", **p)
    assert not warned("snap_arm", "opens the layers", **p)
    assert warned("snap_arm", "5 times", length=mm(9.9), thickness=mm(2), undercut=mm(0.2))
    assert not warned("snap_arm", "5 times", **p)
    assert warned("snap_arm", "brittle", length=mm(20), thickness=mm(2))
    assert not warned("snap_arm", "brittle", length=mm(20), thickness=mm(2), use="once")
    assert not warned("snap_arm", "brittle", **p)
    assert warned("snap_arm", "by hand", arms=20, **p) and not warned("snap_arm", "by hand", **p)
    refused("snap_arm", "strain_limit", material="custom", E=2e9, length=mm(20), thickness=mm(2))  # fmt: skip
    refused("snap_arm", "give E", material="custom", length=mm(20), thickness=mm(2))


def test_ring_inside_far_and_default() -> None:
    p = {"material": "PETG", "d": mm(60), "wall": mm(2), "undercut": mm(0.8)}
    q = 60 / 56
    x = 0.62 * math.sqrt((q - 1) / (q + 1)) / ((q**2 + 1) / (q**2 - 1) - 0.35)
    r = run("snap_ring", elastic="inner", **p)
    assert r["geometry_factor"] == near(x) and r["radial_force"] == near(0.8e-3 * 0.06 * 2.12e9 * x)
    far = 1.8 * math.sqrt(0.06 * 2e-3)
    half = run("snap_ring", distance_from_end=far / 2, **p)
    assert half["position_factor"] == near(2.0)
    assert run("snap_ring", distance_from_end=far * 2, **p)["position_factor"] == 3.0
    top = run("snap_ring", material="PETG", d=mm(60), wall=mm(2))
    assert (
        top["undercut"] == near(top["undercut_max"]) == near(0.06 * 0.02142) and top["ok"] is True
    )
    assert run("snap_ring", material="PLA", d=mm(60), wall=mm(2), undercut=mm(0.8))["ok"] is False
    assert "it breaks" in text("snap_ring", material="PLA", d=mm(60), wall=mm(2), undercut=mm(0.8))
    refused("snap_ring", "half of d", d=mm(60), wall=mm(30), elastic="inner")
    assert warned("snap_ring", "will not hold", d=mm(10), wall=mm(1), undercut=mm(0.19))
    assert not warned("snap_ring", "will not hold", d=mm(20), wall=mm(1), undercut=mm(0.2))
    assert warned("snap_ring", "horizontal", print="upright", **p) and not warned("snap_ring", "horizontal", **p)  # fmt: skip
    assert run("snap_ring", return_angle_deg=90, **p)["opening_force"] is None
    assert "does not open" in text("snap_ring", return_angle_deg=90, **p)
    assert "does not close" in text("snap_ring", lead_angle_deg=75, **p)


def test_hinge_by_hand() -> None:
    r = run(
        "living_hinge",
        material="PETG",
        thickness=mm(0.4),
        angle_deg=90,
        width=mm(40),
        length=mm(10),
    )
    strain = 0.2 / (10 / (math.pi / 2))
    assert r["strain"] == near(strain) and r["ok"] is False and r["layers"] == near(2)
    assert r["bend_radius"] == near(0.01 / (math.pi / 2))
    assert r["length_min"] == near(0.4e-3 * math.pi / 2 / 2 / 0.02142)
    assert r["closing_moment"] == near(2.12e9 * 0.04 * 0.4e-3**3 / 12 / r["bend_radius"])
    d = run("living_hinge", material="PETG")
    assert d["ok"] is True and d["strain"] == near(0.02142) and d["thickness"] == near(4e-4)
    assert d["closing_moment"] == near(2.12e9 * 0.02 * 0.4e-3**3 / 12 * math.pi / d["length"])
    assert "too short" in text("living_hinge", material="PETG", length=mm(5))
    assert warned("living_hinge", "whole number of layers", material="PETG", thickness=mm(0.5))
    assert warned("living_hinge", "whole number of layers", material="PETG", thickness=mm(0.2))
    assert not warned("living_hinge", "whole number of layers", material="PETG")
    assert warned("living_hinge", "poor living hinge") and not warned(
        "living_hinge", "poor living hinge", material="PETG"
    )


# ---------------------------------------------------------------- strength


def test_section_of_perimeters_and_infill() -> None:
    p = {"force": 50, "arm": mm(60), "b": mm(20), "h": mm(12), "material": "PETG"}
    r = run("print_strength", wall=mm(2), infill=0.3, **p)
    inertia = (20 * 12**3 - 16 * 8**3 + 0.09 * 16 * 8**3) / 12
    assert r["stress"] == near(3000 * 6 / inertia * MPA)
    assert r["allowable_stress"] == near(25.4 * MPA) and r["safety"] == 2
    assert r["force_max"] == near(50 * 25.4 * MPA / r["stress"]) and r["ok"] is True
    assert r["utilisation"] == near(50 / r["force_max"])
    assert r["stiffness_share"] == near(inertia / (20 * 12**3 / 12))
    assert r["deflection"] == near(50 * 60**3 / (3 * 2120 * inertia) * 1e-3)
    assert r["height_if_solid"] == near(math.sqrt(6 * 3000 / (20 * 25.4)) * 1e-3)
    solid = run("print_strength", **p)
    assert solid["stress"] == near(3000 / (20 * 144 / 6) * MPA) and solid["stiffness_share"] == 1.0
    assert run("print_strength", wall=mm(6), infill=0.1, **p)["stress"] == near(solid["stress"])
    two = run("print_strength", support="two_ends", **p)
    assert two["stress"] == near(solid["stress"] / 4)
    assert two["deflection"] == near(solid["deflection"] / 16)
    assert run("print_strength", stress_concentration=2, **p)["stress"] == near(2 * solid["stress"])
    beam = run(
        "beam_calc",
        support="cantilever",
        load="point",
        L=0.06,
        F=50,
        E=2.12e9,
        I=20e-3 * 12e-3**3 / 12,
        W=20e-3 * 144e-6 / 6,
    )
    assert solid["stress"] == near(beam["sigma_max"])


def test_round_and_tension() -> None:
    r = run("print_strength", load="tension", force=1000, d=mm(12), wall=mm(2), infill=0.5, layers="across")  # fmt: skip
    A = math.pi / 4 * (144 - 64 + 0.25 * 64)
    assert r["stress"] == near(1000 / A * MPA) and r["safety"] == 3
    assert r["allowable_stress"] == near(52.3 / 2 / 3 * MPA) and r["ok"] is False
    assert r["stiffness_share"] == near(A / (math.pi / 4 * 144)) and "deflection" not in r
    b = run("print_strength", force=10, arm=mm(50), d=mm(12))
    assert b["stress"] == near(500 * 32 / math.pi / 12**3 * MPA) and "height_if_solid" not in b
    refused("print_strength", "b and h", force=1, arm=mm(5), d=mm(5), b=mm(5))
    refused("print_strength", "b and h", force=1, arm=mm(5))
    refused("print_strength", "Missing params.h", force=1, arm=mm(5), b=mm(5))
    refused("print_strength", "give wall", force=1, arm=mm(5), d=mm(5), infill=0.2)
    refused("print_strength", "for load bending", load="tension", force=1, arm=mm(5), d=mm(5))
    refused("print_strength", "at least 1", force=1, arm=mm(5), d=mm(5), stress_concentration=0.9)
    refused("print_strength", "at least 1", force=1, arm=mm(5), d=mm(5), safety=0.9)


def test_duration_heat_and_material() -> None:
    p = {"force": 1, "arm": mm(60), "b": mm(20), "h": mm(12), "material": "PETG", "safety": 1}
    s = run("print_strength", load_type="sustained", **p)
    assert s["allowable_stress"] == near(50.8 / 4 * MPA)
    assert s["deflection"] == near(2 * run("print_strength", **p)["deflection"])
    hot = run("print_strength", temperature=50, **p)["allowable_stress"]
    assert hot == near(50.8 * MPA * (84 - 50) / (84 - 23))
    assert run("print_strength", temperature=10, **p)["allowable_stress"] == near(50.8 * MPA)
    refused("print_strength", "softens at 78", temperature=78, **p)
    assert warned("print_strength", "Less than 20 C", temperature=58.5, **p)
    assert not warned("print_strength", "Less than 20 C", temperature=58, **p)
    assert warned("print_strength", "brittle", temperature=-1, **p) and not warned(
        "print_strength", "brittle", temperature=0, **p
    )
    refused("print_strength", "cyclic needs cycles", load_type="cyclic", **p)
    refused("print_strength", "cyclic needs cycles", cycles=10, **p)
    own = {**p, "material": "custom", "E": 1e9, "strength": 30 * MPA}
    assert run("print_strength", **own)["allowable_stress"] == near(30 * MPA)
    assert run("print_strength", layers="across", strength_z=8 * MPA, **own)["allowable_stress"] == near(8 * MPA)  # fmt: skip
    refused("print_strength", "without temperature", temperature=30, **own)
    refused("print_strength", "give E", **{**own, "E": None})
    refused("print_strength", "give strength", **{**own, "strength": None})
    assert warned("print_strength", "swapped", strength_z=31 * MPA, **own)
    assert not warned("print_strength", "swapped", strength_z=30 * MPA, **own)
    assert warned("print_strength", "strength_z not given", layers="across", **p)
    assert not warned("print_strength", "strength_z not given", layers="across", strength_z=20 * MPA, **p)  # fmt: skip
    assert not warned("print_strength", "strength_z not given", **p)
    assert warned("print_strength", "fillet", **p)
    assert not warned("print_strength", "fillet", stress_concentration=1.5, **p)


@pytest.mark.parametrize(
    ("material", "strength", "E", "soft"),
    [
        ("PLA", 52.3, 3.43, 60),
        ("PETG", 50.8, 2.12, 78),
        ("ABS", 33.4, 2.25, 100),
        ("ASA", 43.8, 2.38, 103),
        ("PC", 69.1, 2.5, 111),
    ],
)
def test_table_of_the_plastics(material: str, strength: float, E: float, soft: float) -> None:
    p = {"force": 1, "arm": mm(100), "b": mm(10), "h": mm(10), "material": material, "safety": 1}
    r = run("print_strength", **p)
    assert r["allowable_stress"] == near(strength * MPA)
    assert r["deflection"] == near(1 * 0.1**3 / (3 * E * 1e9 * 0.01**4 / 12))
    refused("print_strength", f"softens at {soft}", temperature=soft, **p)


def test_orientation_against_every_direction() -> None:
    s = {
        "sigma_x": 9 * MPA,
        "sigma_y": -4 * MPA,
        "sigma_z": 2 * MPA,
        "tau_xy": 3 * MPA,
        "tau_yz": -2 * MPA,
        "tau_xz": 1.5 * MPA,
    }
    r = run("print_orientation", material="PETG", strength_z=20 * MPA, **s)
    S = [[9, 3, 1.5], [3, -4, -2], [1.5, -2, 2]]
    vm = math.sqrt(((9 + 4) ** 2 + (-4 - 2) ** 2 + (2 - 9) ** 2) / 2 + 3 * (9 + 4 + 2.25))
    assert r["von_mises"] == near(vm * MPA)
    for i, k in enumerate("xyz"):
        shear = math.sqrt(sum(S[i][j] ** 2 for j in range(3) if j != i))
        a = r["axes"][k]
        assert a["opening_stress"] == near(S[i][i] * MPA) and a["sliding_stress"] == near(shear * MPA)  # fmt: skip
        layers = math.hypot(max(S[i][i], 0) / (20 / 3), shear / (20 / 6))
        assert a["utilisation"] == near(max(layers, vm / 25.4))
    assert r["best_vertical_axis"] == min("xyz", key=lambda k: r["axes"][k]["utilisation"])
    n = r["ideal_vertical_direction"]
    t = [sum(S[i][j] * n[j] for j in range(3)) for i in range(3)]
    low = sum(a * b for a, b in zip(n, t, strict=True))
    assert all(t[i] == pytest.approx(low * n[i], abs=1e-9) for i in range(3)) and low < -4
    assert r["ideal_utilisation"] == near(vm / 25.4) and max(n, key=abs) > 0


def test_orientation_simple_cases() -> None:
    r = run("print_orientation", sigma_x=[10, "MPa"])
    assert r["best_vertical_axis"] in "yz" and r["axes"]["x"]["utilisation"] == near(
        10 / (26.15 / 3)
    )
    assert r["axes"]["z"]["utilisation"] == near(10 / 26.15) and r["ok"] is True
    assert run("print_orientation", sigma_x=[100, "MPa"])["ok"] is False
    one = run("print_orientation", sigma_x=[10, "MPa"], safety=1)
    assert one["axes"]["x"]["utilisation"] == near(10 / 26.15)
    refused("print_orientation", "most loaded point")


# ---------------------------------------------------------------- press fit, size, overhang


def test_press_fit_checks() -> None:
    p = {"material": "PETG", "d": mm(8), "D_o": mm(20), "L": mm(12)}
    r = run("print_press_fit", **p)
    w = (400 + 64) / (400 - 64)
    top = 25.4 / w * 8 * ((w + 0.35) / 2120 + 0.7 / 200000)
    assert r["interference_max"] == near(top * 1e-3) and r["interference"] == r["interference_max"]
    assert r["hoop_stress"] == near(25.4 * MPA) and r["ok"] is True and r["printable"] is True
    F = 0.2 * 25.4 / w * math.pi * 8 * 12
    assert r["push_in_force"] == near(F) and r["holding_force"] == near(F / 2)
    assert r["holding_torque"] == near(F / 2 * 4e-3)
    half = run("print_press_fit", interference=top / 2 * 1e-3, retained=0.8, **p)
    assert half["push_in_force"] == near(F / 2) and half["holding_force"] == near(0.4 * F)
    assert run("print_press_fit", interference=mm(0.2), **p)["ok"] is False
    assert "cracks" in text("print_press_fit", interference=mm(0.2), **p)
    side = run("print_press_fit", axis="horizontal", **p)
    assert side["allowable_stress"] == near(25.4 / 3 * MPA) and side["printable"] is False
    assert warned("print_press_fit", "ribs that crush", axis="horizontal", **p)
    assert not warned("print_press_fit", "ribs that crush", **p)
    assert warned("print_press_fit", "splits", axis="horizontal", **p) and not warned(
        "print_press_fit", "splits", **p
    )
    soft = run("print_press_fit", E_shaft=[2.12, "GPa"], **p)
    assert soft["interference_max"] == near(25.4 / w * 8 * ((w + 0.35) + 0.65) / 2120 * 1e-3)
    refused("print_press_fit", "larger than d", d=mm(8), D_o=mm(8), L=mm(5))


def test_size_and_heat() -> None:
    r = run(
        "print_size",
        size=mm(200),
        drawn=mm(100),
        measured=mm(99.5),
        T_min=-10,
        T_max=60,
        alpha_other=1.2e-5,
    )
    assert r["shrinkage"] == near(0.005) and r["scale"] == near(1 / 0.995)
    assert r["cad_size"] == near(0.2 / 0.995) and r["correction"] == near(0.2 / 0.995 - 0.2, 1e-9)
    assert r["movement_hot"] == near(0.2 * 56e-6 * 40) and r["movement_cold"] == near(-0.2 * 56e-6 * 30)  # fmt: skip
    assert r["slot_length_extra"] == near(0.2 * 56e-6 * 70)
    at = run("print_size", size=mm(200), T_min=0, T_max=40, T_assembly=30, alpha=1e-4)
    assert at["movement_hot"] == near(2e-4) and at["movement_cold"] == near(-6e-4)
    table = {
        m: run("print_size", size=mm(100), material=m)["shrinkage"]
        for m in ("PLA", "PETG", "ABS", "ASA", "PC")
    }
    assert table == {"PLA": 0.003, "PETG": 0.005, "ABS": 0.008, "ASA": 0.007, "PC": 0.006}
    grow = {m: run("print_size", size=1.0, material=m, T_min=20, T_max=21)["movement_hot"] for m in table}  # fmt: skip
    assert grow == {
        k: near(v)
        for k, v in {"PLA": 68e-6, "PETG": 68e-6, "ABS": 90e-6, "ASA": 95e-6, "PC": 68e-6}.items()
    }
    assert run("print_size", size=mm(100), shrinkage=0)["correction"] == 0
    refused("print_size", "go together", size=mm(100), drawn=mm(100))
    refused("print_size", "Give shrinkage, or", size=mm(100), drawn=mm(100), measured=mm(99), shrinkage=0.01)  # fmt: skip
    refused("print_size", "more than 5", size=mm(100), drawn=mm(100), measured=mm(94))
    refused("print_size", "is a share", size=mm(100), shrinkage=0.5)
    refused("print_size", "T_min and T_max together", size=mm(100), T_min=3)
    refused("print_size", "at least T_min", size=mm(100), T_min=3, T_max=2)
    refused("print_size", "need T_min", size=mm(100), alpha=1e-5)
    assert warned("print_size", "softens", size=mm(100), T_min=0, T_max=60)
    assert not warned("print_size", "softens", size=mm(100), T_min=0, T_max=59)
    assert warned("print_size", "Short test", size=mm(100), drawn=mm(79), measured=mm(79))
    assert not warned("print_size", "Short test", size=mm(100), drawn=mm(80), measured=mm(80))
    assert warned("print_size", "of the table", size=mm(100)) and not warned(
        "print_size", "of the table", size=mm(100), shrinkage=0.004
    )


def test_overhang() -> None:
    r = run("print_overhang", material="PETG", angle_deg=45, bridge=mm(10))
    assert r["angle_max_deg"] == near(45) and r["needs_support"] is False
    assert r["step_per_layer"] == near(2e-4) and r["hanging_share"] == near(0.2 / 0.45)
    assert r["bridge_result"] == "clean" and r["foot_chamfer"] == near(3e-4)
    assert run("print_overhang", material="PETG", angle_deg=45.1)["needs_support"] is True
    thin = run("print_overhang", material="PETG", layer_height=mm(0.1))
    assert thin["angle_max_deg"] == near(math.degrees(math.atan(2)))
    assert run("print_overhang", layer_height=mm(0.05))["angle_max_deg"] == 75.0
    assert run("print_overhang", layer_height=mm(0.3))["foot_chamfer"] == near(4.5e-4)
    assert run("print_overhang")["angle_max_deg"] == near(50)
    assert run("print_overhang", limit_deg=60)["angle_max_deg"] == near(60)
    flat = run("print_overhang", angle_deg=90)
    assert flat["step_per_layer"] is None and flat["hanging_share"] == 1.0 and flat["needs_support"] is True  # fmt: skip
    assert run("print_overhang", angle_deg=80)["hanging_share"] == 1.0
    assert run("print_overhang", angle_deg=0)["step_per_layer"] == 0
    limits = {"PLA": (25, 60), "PETG": (10, 20), "ABS": (10, 30), "ASA": (10, 30), "PC": (10, 20)}
    for m, (clean, top) in limits.items():
        got = [
            run("print_overhang", material=m, bridge=mm(x))["bridge_result"]
            for x in (clean, clean + 0.1, top, top + 0.1)
        ]
        assert got == ["clean", "sags", "sags", "needs support"]
        assert run("print_overhang", material=m)["bridge_max"] == near(top * 1e-3)
    assert "clean bridges" in text("print_overhang") and "support or" in text("print_overhang", angle_deg=70)  # fmt: skip


# ---------------------------------------------------------------- guided projects


def project(key: str, **values: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    r = run("project_run", id=key, values=values, use_examples="yes")
    return {s["name"]: s["result"] for s in r["steps"]}, r


def test_corner_of_the_water_vessel_by_finite_differences() -> None:
    """Wall on an elastic foundation (its own hoop stiffness) joined to a bottom plate that rotates: solved with a grid."""
    s, _ = project("printed_water_vessel")
    E, nu, p, r, t, h = 2.38e9, 0.35, 9810 * 0.3, 0.1, s["wall"]["wall"], 0.008
    wall, plate = E * t**3 / 12 / (1 - nu**2), E * h**3 / 12 / (1 - nu**2)
    n, dx = 4000, 0.12 / 4000
    # unknowns w[-1], w[0], ..., w[n + 2]: D w'''' + E t / r^2 w = p, far edge free of bending
    rhs = np.full(n + 4, p)
    m = lil_matrix((n + 4, n + 4))
    for i in range(1, n + 1):
        for j, c in zip(range(i - 1, i + 4), (1, -4, 6, -4, 1), strict=True):
            m[i, j] = wall * c / dx**4
        m[i, i + 1] += E * t / r**2
    m[0, 1], rhs[0] = 1, 0
    # slope of the wall = - rotation of the plate = -(p r^2 / 8 - M) r / (D (1 + nu)), M = D w''(0)
    q = r / plate / (1 + nu)
    for j, c in ((0, -1 / 2 / dx), (2, 1 / 2 / dx)):
        m[n + 1, j] += c
    for j, c in ((0, 1), (1, -2), (2, 1)):
        m[n + 1, j] -= q * wall * c / dx**2
    rhs[n + 1] = -q * p * r**2 / 8
    for j, c in ((n + 1, 1), (n + 2, -2), (n + 3, 1)):
        m[n + 2, j] = c
    rhs[n + 2] = 0
    for j, c in ((n, -1), (n + 1, 3), (n + 2, -3), (n + 3, 1)):
        m[n + 3, j] = c
    rhs[n + 3] = 0
    w = spsolve(csr_matrix(m), rhs)
    moment = wall * (w[0] - 2 * w[1] + w[2]) / dx**2
    assert s["corner"]["float"] == near(6 * abs(moment) / t**2, 5e-3)


def test_projects_of_printed_parts() -> None:
    for key, name in (
        ("printed_snap_box", "hook"),
        ("printed_load_bracket", "root"),
        ("printed_shaft_joint", "nut"),
        ("printed_water_vessel", "layers"),
    ):
        s, r = project(key)
        assert s[name]["ok"] is True and len(r["design_rules"]) >= 5
        guide = run("project_guide", id=key)
        assert guide["design_rules"] == r["design_rules"]
    s, _ = project("printed_load_bracket")
    assert s["wrong"]["ok"] is False and s["side"]["best_vertical_axis"] == "y"
    assert s["pull"]["float"] == near(40 * 0.08 / 0.05)
    v, _ = project("printed_water_vessel")
    assert v["layers"]["axes"]["z"]["utilisation"] < 1 and v["floor"]["ok"] is True
    assert v["floor"]["stress"] == near(v["base"]["sigma_max"])
    assert "design_rules" not in run("project_guide", id="small_router")


# ---------------------------------------------------------------- found with mutation testing


def test_exact_factors_and_limits() -> None:
    q = 64 / 60
    x = 0.62 * math.sqrt((q - 1) / (q + 1)) / ((q**2 + 1) / (q**2 - 1) + 0.35)
    ring = {"material": "PETG", "d": mm(60), "wall": mm(2), "undercut": mm(0.8)}
    r = run("snap_ring", distance_from_end=mm(200), **ring)
    assert r["geometry_factor"] == near(x)
    assert r["radial_force"] == near(3 * 0.8e-3 * 0.06 * 2.12e9 * x)
    assert "at most 1.29 mm" in text("snap_ring", **ring)
    p = {"arm": mm(60), "b": mm(20), "h": mm(12)}
    top = run("print_strength", force=1, **p)["force_max"]
    assert run("print_strength", force=top, **p)["ok"] is True
    assert run("print_strength", force=top * 1.0001, **p)["ok"] is False
    notch = run("print_strength", force=50, stress_concentration=2, **p)["height_if_solid"]
    assert notch == near(math.sqrt(6 * 2 * 3000 / (20 * 26.15)) * 1e-3)
    one = run("print_wall", use="visual", line_width=mm(0.4), layer_height=mm(0.2))
    exact = 0.4 + 0.4 - 0.2 * (1 - math.pi / 4)
    assert one["solid_layers"] == math.ceil(exact / 0.2)
    # a wall of exactly 4 layers is closed by 4 layers, not 5
    k = {"line_width": mm(0.45), "layer_height": mm(0.9 / (4 + 1 - math.pi / 4))}
    w = run("print_wall", use="visual", **k)
    assert w["wall"] / w["layer_height"] == near(4) and w["solid_layers"] == 4


def test_short_nut_and_words() -> None:
    n = run("print_screw", size="M4", method="nut", engagement=mm(1))["force_ultimate"]
    assert n == near(52.3 / 2 * 2 * math.sqrt(3) * 7)
    assert text("print_screw", size="M4").startswith("M4 self tapping")
    assert "screw 11.65 mm outside" in text("print_thread", size="M12", material="PETG")
    p = {
        "material": "PETG",
        "length": mm(20),
        "thickness": mm(2),
        "undercut": mm(1),
        "width": mm(8),
    }
    r = run("snap_arm", arms=2, **p)
    words = text("snap_arm", arms=2, **p)
    assert f"closes with {r['closing_force']:.3g} N" in words
    assert f"opens with {r['opening_force']:.3g} N" in words
