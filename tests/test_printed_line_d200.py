"""A product line of printed gearboxes (D200): right-angle series, printed shafts, cross pins, printed seals, oil by position."""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pytest

from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v059.json").read_text(encoding="utf-8"))


def mm(x: float) -> list[Any]:
    return [x, "mm"]


def full(op: str, **p: Any) -> dict[str, Any]:
    r = call("eng_calc", operation=op, params=p)
    assert r["ok"], r["error"]
    return r


def run(op: str, **p: Any) -> dict[str, Any]:
    return full(op, **p)["result"]


def bad(op: str, **p: Any) -> str:
    r = call("eng_calc", operation=op, params=p)
    assert not r["ok"], r
    return r["error"]["message"]


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples(op: str) -> None:
    for p in EXAMPLES[op]:
        assert full(op, **p)["formatted"]


SERIES: dict[str, Any] = {
    "space": mm(80),
    "n1": [300, "rpm"],
    "motor_torque": 0.25,
    "material1": "bambu_pa6_cf",
    "housing": "bambu_petg_basic",
    "shaft1": mm(5),
    "shaft2": mm(12),
    "bearing2": "6001",
    "span2": mm(60),
    "overhang2": mm(20),
}


def test_every_ratio_fits_the_housing_and_the_teeth_hold() -> None:
    r = run("right_angle_series", **SERIES, ratios=[1, 2, 3, 4])
    assert r["made"] == 4 and r["ok"]
    for row in r["series"]:
        m, z1, z2, b, cone = (row[k] for k in ("m", "z1", "z2", "b", "cone_distance"))
        assert cone == NEAR(m / 2 * math.hypot(z1, z2)) and b <= cone / 3
        assert m * (z2 + 2 * math.sin(math.atan2(z1, z2))) <= 0.080 + 1e-9
        assert m * z1 * (1 - b / cone) - 2.5 * m >= 0.009
        t1 = row["Mn2"] / 0.96 / row["ratio"]
        one = run(
            "plastic_gear",
            teeth="bevel",
            T1=t1,
            n1=[300, "rpm"],
            m=m,
            b=b,
            z1=z1,
            z2=z2,
            material1="bambu_pa6_cf",
            hours=500,
        )
        assert one["safety"] == NEAR(1.3, rel=0.03)  # the teeth are at their limit
        assert row["Pn1"] == NEAR(t1 * 300 * math.pi / 30)
        assert row["T2"] == NEAR(min(row["Mn2"], 0.25 * row["ratio"] * 0.96))
        # forces of the pair worked out by the operation for metal gears
        f = run(
            "bevel_gear",
            m=m,
            z1=z1,
            z2=z2,
            b=b,
            T1=row["T2"] / 0.96 / row["ratio"],
            n1=[300, "rpm"],
        )
        numbers = [v for v in f.values() if isinstance(v, float)]
        assert any(v == NEAR(row["pinion_axial"], rel=0.02) for v in numbers)
    for key, spacer in (("pinion_back", "pinion_spacer"), ("wheel_back", "wheel_spacer")):
        assert (
            len({round(x[key] + x[spacer], 9) for x in r["series"]}) == 1
        )  # the same seats for all


def test_radial_load_keeps_the_bearing_and_the_shaft() -> None:
    p = {**SERIES, "ratios": [2]}
    bar, tube = (run("right_angle_series", **p, shaft2_bore=mm(b))["series"][0] for b in (0.001, 9))
    # bending and torsion of the bar at its near bearing reach 80 MPa
    w = math.pi * 0.012**3 / 32
    s = math.hypot(bar["Rn2"] * 0.02 / w, math.sqrt(3) * bar["T2"] / (2 * w))
    assert bar["Rn2_limit"] == "shaft" and s == NEAR(80e6, rel=1e-3) and tube["Rn2"] < bar["Rn2"]
    strong = run("right_angle_series", **p, sigma_allow=[900, "MPa"], hours=20000)["series"][0]
    assert strong["Rn2_limit"] == "bearing"
    life = run(
        "bearing_life",
        C=5070,
        P=5070 * (1e6 / (60 * 150 * 20000)) ** (1 / 3),
        type="ball",
        n=[150, "rpm"],
    )
    hours = next(
        v for k, v in life.items() if "h" in k.lower() and isinstance(v, float) and 1e4 < v < 1e5
    )
    assert hours == NEAR(20000, rel=1e-6)
    printed = run("right_angle_series", **p, shaft2_material="bambu_pa6_cf")["series"][0]
    assert printed["Rn2"] < bar["Rn2"] and printed["Mn2"] <= bar["Mn2"]


def test_series_refuses() -> None:
    assert "bore of 12 mm" in bad("right_angle_series", **{**SERIES, "shaft2": mm(10)}, ratios=[1])
    assert "1 to 8" in bad("right_angle_series", **SERIES, ratios=[12]) and "list" in bad(
        "right_angle_series", **SERIES, ratios=3
    )
    assert "No ratio" in bad("right_angle_series", **{**SERIES, "space": mm(20)}, ratios=[3])
    assert "one of" in bad("right_angle_series", **{**SERIES, "bearing2": "9999"}, ratios=[1])


# ------------------------------------------------------------------ cross pin


@pytest.mark.parametrize(
    ("d", "bore", "pin", "hub"), [(5, 0, 2, 14), (12, 8, 3, 24), (12, 0, 4, 30)]
)
def test_cross_pin_by_integration(d: float, bore: float, pin: float, hub: float) -> None:
    r = run(
        "cross_pin",
        T=0.5,
        K_A=1,
        stress_factor=1,
        shaft_d=mm(d),
        shaft_bore=mm(bore),
        pin_d=mm(pin),
        hub_d=mm(hub),
        hub="PLA",
    )
    # torsion of the section with the slot of the pin taken away, by squares
    n = 1201
    x, y = np.meshgrid(np.linspace(-d / 2, d / 2, n), np.linspace(-d / 2, d / 2, n))
    rho = np.hypot(x, y)
    solid = (rho <= d / 2) & (rho >= bore / 2)
    cell = (d / (n - 1)) ** 2
    thin = np.abs(y) <= pin / 2
    polar = float((rho[solid] ** 2).sum()) * cell
    lost = (
        float((rho[solid & thin & (np.abs(y) <= d / n / 2 + 1e-9)] ** 2).sum())
        * (d / (n - 1))
        * pin
    )  # slot as a thin band
    w = (polar - lost) / (d / 2) * 1e-9
    assert r["shaft_shear"] == NEAR(0.5 / w, rel=0.01)
    # pressure that grows with the radius gives the torque back
    for key, lo, hi in (("hub_pressure", d / 2, hub / 2), ("shaft_pressure", bore / 2, d / 2)):
        s = np.linspace(lo, hi, 20001) / 1e3
        p = r[key] * s / (hi / 1e3)
        assert 2 * float(np.trapezoid(p * pin / 1e3 * s, s)) == NEAR(0.5, rel=1e-4), key
    assert r["pin_shear"] * math.pi * (pin / 2e3) ** 2 * d / 1e3 == NEAR(0.5)
    assert r["safety"] == NEAR(min(r["safeties"].values())) and r["weakest"] in r["safeties"]


def test_cross_pin_choice() -> None:
    p: dict[str, Any] = {"T": 0.4, "shaft_d": mm(5), "hub_d": mm(14), "hub": "bambu_pa6_cf"}
    safety = {s: run("cross_pin", **p, pin_d=mm(s))["safety"] for s in (1, 1.5, 2, 2.5)}
    assert (
        max(safety, key=lambda k: safety[k]) == 2
    )  # thinner: the hub gives way; thicker: the shaft
    r = run("cross_pin", **p, pin_d=mm(2))
    assert run("cross_pin", **{**p, "T": r["T_max"]}, pin_d=mm(2))["safety"] == NEAR(2)
    own = run("cross_pin", **p, pin_d=mm(2), shaft_material="bambu_pa6_cf")
    assert own["ok"] is False and own["weakest"] == "shaft_shear"
    assert run("cross_pin", **p)["pin_d"] == NEAR(0.0015)
    near = run("cross_pin", **p, pin_d=mm(2), edge=mm(0.3))
    assert near["weakest"] == "hub_edge_shear"
    assert "hub_d" in bad("cross_pin", **{**p, "hub_d": mm(6)})


# ------------------------------------------------------------------ printed shaft


def test_printed_shaft_lying_and_upright() -> None:
    p: dict[str, Any] = {
        "d": mm(14),
        "T": 0.6,
        "M": 0.6,
        "n": [150, "rpm"],
        "hours": 500,
        "material": "bambu_pa6_cf",
    }
    a, b = run("print_shaft", **p), run("print_shaft", **p, print_axis="vertical")
    w = math.pi * 0.014**3 / 32
    assert a["bending_stress"] == NEAR(0.6 / w) and a["shear_stress"] == NEAR(0.6 / (2 * w))
    life = 0.1 * (2e6 / (150 * 60 * 500)) ** (1 / 5.5)
    lie = math.hypot(0.6 / w / (102e6 * life), 0.3 / w / (48e6 / 8))
    stand = math.hypot(0.6 / w / (48e6 * life), 0.3 / w / (48e6 / 8))
    assert (a["safety"], b["safety"]) == NEAR((1 / lie, 1 / stand)) and b["safety"] < a["safety"]
    top = run("print_shaft", **{**p, "T": a["T_max"], "M": a["T_max"]})
    assert top["safety"] == NEAR(2)
    by_force = {k: v for k, v in p.items() if k != "M"} | {"F": 40, "arm": mm(15)}
    assert run("print_shaft", **by_force)["safety"] == NEAR(a["safety"])
    assert "M, or F" in bad("print_shaft", **p, F=40, arm=mm(15))


def test_flats_of_a_printed_shaft() -> None:
    p: dict[str, Any] = {
        "T": 0.6,
        "n": [150, "rpm"],
        "material": "bambu_pa6_cf",
        "joint_length": mm(15),
    }
    for section, faces, half in (("hex", 6, 14 / (2 * math.sqrt(3))), ("square", 4, 7.0)):
        r = run("print_shaft", d=mm(14), section=section, **p)
        s = np.linspace(0, half / 1e3, 20001)
        back = faces * 0.015 * float(np.trapezoid(r["joint_pressure"] * s / (half / 1e3) * s, s))
        assert back == NEAR(0.6, rel=1e-4), section
    d = run("print_shaft", d=mm(14), section="D", flat=mm(1.5), **p)
    half = math.sqrt(7**2 - 5.5**2) / 1e3
    assert d["joint_pressure"] == NEAR(3 * 0.6 / (0.015 * half**2)) and d["ok"] is True
    assert d["shear_stress"] == NEAR(0.6 / (math.pi * 0.0125**3 / 16))
    tube = run(
        "print_shaft", d=mm(14), bore=mm(6), length=mm(60), T=0.6, n=[150, "rpm"], material="PLA"
    )
    bar = run("print_shaft", d=mm(14), length=mm(60), T=0.6, n=[150, "rpm"], material="PLA")
    assert bar["twist_deg"] / tube["twist_deg"] == NEAR(1 - (6 / 14) ** 4)
    half_as_stiff = 0.6 * 0.06 / (math.pi * 0.014**4 / 32 * math.radians(bar["twist_deg"]))
    assert 0.3e9 < half_as_stiff < 1.5e9  # shear modulus of PLA
    assert "cross_pin" in bad("print_shaft", d=mm(14), **p) and "flat" in bad(
        "print_shaft", d=mm(14), T=1, n=1, flat=mm(1)
    )


# ------------------------------------------------------------------ printed seals


def test_lip_force_from_its_energy() -> None:
    """Half of force times travel is the energy of a bent cantilever and of a ring stretched in proportion to the height."""
    r = run(
        "print_seal",
        d=mm(12),
        n=[150, "rpm"],
        E=[30, "MPa"],
        interference=mm(0.3),
        lip_thickness=mm(0.8),
        lip_length=mm(4),
    )
    e, bite, t, long, rad = 30e6, 3e-4, 8e-4, 4e-3, 6e-3
    x = np.linspace(0, long, 20001)
    k = 3 * bite / long**3  # curvature of a cantilever with this travel at the tip
    bent = float(np.trapezoid(0.5 * e * t**3 / 12 * (k * (long - x)) ** 2, x))
    ring = float(np.trapezoid(0.5 * e * t * (bite * x / long / rad) ** 2, x))
    assert r["line_force"] * bite / 2 == NEAR(bent + ring, rel=1e-4)
    assert r["friction_torque"] == NEAR(0.3 * r["line_force"] * math.pi * 0.012 * 0.006)
    assert (
        r["friction_power"] == NEAR(r["friction_torque"] * 150 * math.pi / 30) and r["ok"] is True
    )
    assert run("print_seal", d=mm(12), n=[1500, "rpm"])["ok"] is False  # 0.94 m/s
    assert run("print_seal", d=mm(12), n=[150, "rpm"], runout=mm(0.4))["ok"] is False
    assert "stubby" in bad(
        "print_seal", d=mm(12), n=[1, "rpm"], lip_thickness=mm(3)
    ) and "gap" in bad("print_seal", d=mm(12), n=[1, "rpm"], gap=mm(1))


def test_labyrinth_is_for_grease() -> None:
    dry = run("print_seal", kind="labyrinth", d=mm(12), n=[150, "rpm"])
    oil = run("print_seal", kind="labyrinth", d=mm(12), n=[150, "rpm"], oil_head=mm(10))
    assert dry["ok"] is True and oil["ok"] is False
    assert oil["leak"] == NEAR(
        math.pi * 0.012 * 3e-4**3 * 900 * 9.80665 * 0.01 / (12 * 0.2 * 0.008)
    )
    assert (
        run("print_seal", kind="labyrinth", d=mm(12), n=[1, "rpm"], runout=mm(0.25))["ok"] is False
    )


# ------------------------------------------------------------------ oil


def test_oil_of_one_wheel_against_geometry() -> None:
    box = [mm(80), mm(60), mm(80)]
    wheel = {"at": [mm(40), mm(30), mm(40)], "axis": "y", "d": mm(60), "b": mm(12)}
    hole = {"output": {"at": [mm(40), mm(0), mm(40)], "d": mm(12)}}
    r = run("oil_fill", box=box, wheels=[wheel], openings=hole, dip=mm(8))
    level, rad = 18.0, 30.0
    # segment of the wheel that is under the level
    h = 8.0
    segment = rad**2 * math.acos((rad - h) / rad) - (rad - h) * math.sqrt(2 * rad * h - h * h)
    assert r["positions"]["B3"]["level"] == NEAR(0.018)
    assert r["positions"]["B3"]["volume"] * 1e9 == NEAR(80 * 60 * level - 12 * segment, rel=0.03)
    assert r["free_volume"] * 1e9 == NEAR(80 * 60 * 80 - math.pi * 900 * 12, rel=0.01)
    assert r["grease_volume"] == NEAR(0.4 * r["free_volume"])
    for name in ("B3", "B8", "V5", "V6"):  # the wheel is in the middle: the same all round
        assert (
            r["positions"][name]["volume"] == NEAR(r["positions"]["B3"]["volume"])
            and not r["positions"][name]["seals_under_oil"]
        )
    # lying on the side of the output the wheel dips whole and the opening is below
    assert r["positions"]["B6"]["level"] == NEAR(0.032) and r["positions"]["B6"][
        "seals_under_oil"
    ] == ["output"]
    assert r["positions"]["B7"]["seals_under_oil"] == [] and r["ok"] is False
    assert run("oil_fill", box=box, wheels=[wheel], openings=hole, positions=["B3"])["ok"] is True
    assert "positions" in bad(
        "oil_fill", box=box, wheels=[wheel], positions=["B9"]
    ) and "wheels" in bad("oil_fill", box=box)


# ------------------------------------------------------------------ code and project


def test_codes_of_the_line() -> None:
    p: dict[str, Any] = {
        "type": "bevel",
        "size": mm(80),
        "ratios": [3],
        "motor": "NEMA17",
        "output_shaft": mm(12),
    }
    codes = {
        run("gearbox_interface", **p, output_ends=e, wheel_side=s, position=b)["code"]
        for e in "SD"
        for s in "AB"
        for b in ("B3", "V5")
    }
    assert len(codes) == 8 and "R80-1-i3-N17-S12K-DA-B3" in codes
    assert "right-angle" in bad("gearbox_interface", **{**p, "type": "helical"}, output_ends="D")


def test_the_whole_line_from_start_to_end() -> None:
    r = full("project_run", id="printed_right_angle_series", use_examples="yes")["result"]
    steps = {s["name"]: s["result"] for s in r["steps"]}
    for name in ("series", "pinion", "wheel", "seal", "gasket", "warm"):
        assert steps[name].get("ok", True) is True, name
    other = full(
        "project_run",
        id="printed_right_angle_series",
        use_examples="yes",
        values={"gears": "bambu_petg_basic"},
    )["result"]
    weak = {s["name"]: s["result"] for s in other["steps"]}
    assert weak["series"]["series"][0]["Mn2"] < steps["series"]["series"][0]["Mn2"]


@pytest.mark.parametrize(
    ("hours", "housing", "limit"),
    [
        (20000, "bambu_petg_basic", "life"),
        (1, "bambu_petg_basic", "static"),
        (1, "bambu_pla_basic", "seat"),
    ],
)
def test_radial_load_from_the_balance_of_the_shaft(hours: float, housing: str, limit: str) -> None:
    """The reactions of the output shaft solved as a system, with the forces of the pair worked out from the cone."""
    row = run(
        "right_angle_series",
        **{**SERIES, "housing": housing},
        ratios=[2],
        hours=hours,
        sigma_allow=[5, "GPa"],
    )["series"][0]
    dm1 = row["m"] * row["z1"] * (1 - row["b"] / (2 * row["cone_distance"]))
    ft, lean = 2 * row["T2"] / 0.96 / row["ratio"] / dm1, math.radians(row["cone_angle_1"])
    side, thrust = (
        ft * math.tan(math.radians(20)) * math.sin(lean),
        ft * math.tan(math.radians(20)) * math.cos(lean),
    )
    assert (row["pinion_radial"], row["pinion_axial"]) == NEAR((math.hypot(ft, thrust), side))
    span, arm = 0.060, dm1 * row["ratio"] / 2
    # two bearings at 0 and span, wheel in the middle: across and along the thrust of the wheel
    across = np.linalg.solve([[1, 1], [0, span]], [ft, ft * span / 2])
    along = np.linalg.solve([[1, 1], [0, span]], [side, side * span / 2 + thrust * arm])
    worst = max(math.hypot(a, b) for a, b in zip(across, along, strict=True))
    strength = {"bambu_petg_basic": 48e6, "bambu_pla_basic": 39e6}[housing]
    most = {
        "life": 5070 * (1e6 / (60 * row["n2_rpm"] * hours)) ** (1 / 3),
        "static": 5070 / 2,
        "seat": 0.25 * strength * 0.028 * 0.008,
    }
    assert min(most, key=lambda k: most[k]) == limit
    # a force at the end, 20 mm out, loads the near bearing by (span + 20)/span
    assert row["Rn2"] == NEAR((most[limit] - worst) * span / (span + 0.020), rel=1e-6)
    assert row["Rn2_limit"] == ("seat in the housing" if limit == "seat" else "bearing")


def test_the_pinion_leaves_room_for_its_shaft_and_a_small_shaft_stretches_the_lip() -> None:
    thin, thick = (
        run("right_angle_series", **{**SERIES, "shaft1": mm(d)}, ratios=[3])["series"][0]
        for d in (5, 10)
    )
    for row, d in ((thin, 5), (thick, 10)):
        assert (
            row["m"] * row["z1"] * (1 - row["b"] / row["cone_distance"]) - 2.5 * row["m"]
            >= (d + 4) / 1e3 - 1e-12
        )
    assert thick["z1"] * thick["m"] > thin["z1"] * thin["m"]
    small = run("print_seal", d=mm(5), n=[150, "rpm"], interference=mm(0.3))
    assert small["stretch"] == NEAR(0.12) and small["ok"] is False
