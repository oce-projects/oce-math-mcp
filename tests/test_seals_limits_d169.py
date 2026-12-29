"""Levels 53 and 54 (D169): O-rings, flanges and rings; limit situations of hydraulics."""

from __future__ import annotations

import json
import math
import re
from itertools import pairwise
from typing import Any

import pytest

from tests.conftest import ROOT, call, ok

DATA = json.loads((ROOT / "src/oce_math_mcp/data/seals_flanges.json").read_text(encoding="utf-8"))
EXAMPLES = json.loads((ROOT / "tests" / "examples_v039.json").read_text(encoding="utf-8"))
BAR = 1e5


def run(op: str, **p: Any) -> dict[str, Any]:
    return ok("eng_calc", operation=op, params=p)


def refused(op: str, match: str, **p: Any) -> None:
    r = call("eng_calc", operation=op, params=p)
    assert not r["ok"], r
    assert re.search(match, r["error"]["message"]), r["error"]["message"]


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples_answer(op: str) -> None:
    for params in EXAMPLES[op]:
        r = call("eng_calc", operation=op, params=params)
        assert r["ok"] and r["formula_used"] and r["formatted"], r


# ---------------------------------------------------------------- tables


def test_as568_table_is_complete_and_rises() -> None:
    numbers = [r[0] for rows in DATA["as568"].values() for r in rows]
    want = [*range(1, 51), *range(102, 179), *range(201, 285), *range(309, 396), *range(425, 476)]
    assert sorted(numbers) == want
    for rows in DATA["as568"].values():
        assert all(a[1] < b[1] for a, b in pairwise(rows) if b[0] == a[0] + 1)


@pytest.mark.parametrize(
    ("dash", "inch", "section"),
    [
        (10, 0.239, 0.070),
        (110, 0.362, 0.103),
        (214, 0.984, 0.139),
        (325, 1.475, 0.210),
        (425, 4.475, 0.275),
    ],
)
def test_as568_sizes_in_inches(dash: Any, inch: Any, section: Any) -> None:
    r = run("oring_size", dash=dash)
    assert r["d1"] == pytest.approx(inch * 0.0254, abs=6e-6)
    assert r["d2"] == pytest.approx(section * 0.0254, abs=6e-6)
    assert r["outer"] == pytest.approx(r["d1"] + 2 * r["d2"], rel=1e-12)


def test_dash_is_read_in_every_spelling() -> None:
    for text in (214, "214", "2-214", "AS568-214", "AS568A-214"):
        assert run("oring_size", dash=text)["dash"] == "214"
    refused("oring_size", "AS568 size", dash=60)
    refused("oring_size", "number such as", dash="big")
    refused("oring_size", "Give dash", dash=214, d1=[25, "mm"])


def test_nearest_rings() -> None:
    r = run("oring_size", d1=[25, "mm"], d2=[3.53, "mm"], series="as568", count=2)["rings"]
    assert [x["dash"] for x in r] == ["214", "215"]
    both = run("oring_size", d1=[25, "mm"], count=2)["rings"]
    assert [x["series"] for x in both] == ["as568", "as568", "metric", "metric"]
    refused("oring_size", "No section", d1=[25, "mm"], d2=[9, "mm"])


# maximum recommended extrusion gap, published table: psi, hardness, mm
GAPS = [
    (500, "70", 0.38), (750, "70", 0.28), (1000, "70", 0.20), (1250, "70", 0.10),
    (500, "90", 0.64), (750, "90", 0.58), (1000, "90", 0.46), (1250, "90", 0.38), (1500, "90", 0.30),
]  # fmt: skip


@pytest.mark.parametrize(("psi", "hardness", "gap"), GAPS)
def test_gap_stays_inside_a_second_published_table(psi: Any, hardness: Any, gap: Any) -> None:
    got = run("oring_gap", p=[psi, "psi"])["largest_gap"][f"{hardness} Shore A"] * 1000
    assert 0.65 * gap < got <= gap * 1.001


def test_gap_and_pressure_are_the_same_curve() -> None:
    for bar in (120, 200, 300):
        gap = run("oring_gap", p=[bar, "bar"])["largest_gap"]["90 Shore A"]
        back = run("oring_gap", gap=gap)["largest_pressure"]["90 Shore A"]
        assert back == pytest.approx(bar * BAR, rel=1e-6)


def test_harder_ring_and_back_up_hold_more() -> None:
    r = run("oring_gap", gap=[0.1, "mm"])["largest_pressure"]
    assert r["70 Shore A"] < r["90 Shore A"] < r["90 Shore A with a back-up ring"]
    wide = run("oring_gap", gap=[0.3, "mm"])["largest_pressure"]
    assert wide["90 Shore A with a back-up ring"] == wide["90 Shore A"] > 0
    soft = run("oring_gap", p=[100, "bar"], silicone=True)["largest_gap"]["90 Shore A"]
    assert soft == pytest.approx(
        0.4 * run("oring_gap", p=[100, "bar"])["largest_gap"]["90 Shore A"]
    )
    assert run("oring_gap", p=[600, "bar"], gap=[0.2, "mm"])["choice"] is None


# ---------------------------------------------------------------- choice of a ring


def test_piston_ring_by_pressure() -> None:
    low = run("oring_select", D=[80, "mm"], p=[60, "bar"])
    assert (low["dash"], low["choice"], low["backup_rings"]) == ("233", "70 Shore A", 0)
    assert low["groove_diameter"] == pytest.approx(0.080 - 2 * low["groove_depth"])
    # H8/f7 at 80 mm: 46 + 60 um
    assert low["clearance"] == pytest.approx(106e-6)
    mid = run("oring_select", D=[80, "mm"], p=[250, "bar"])
    assert (mid["choice"], mid["backup_rings"]) == ("90 Shore A", 0)
    assert mid["clearance"] == pytest.approx(59e-6)  # H7/g6
    move = run("oring_select", D=[80, "mm"], p=[250, "bar"], moving=True)
    assert move["choice"].endswith("back-up ring")
    assert move["groove_depth"] > mid["groove_depth"]
    assert move["groove_width"] == pytest.approx(mid["groove_width"] + 0.0015)
    two = run("oring_select", D=[80, "mm"], p=[250, "bar"], moving=True, both_sides=True)
    assert (two["backup_rings"], two["groove_width"]) == (
        2,
        pytest.approx(mid["groove_width"] + 0.003),
    )
    assert run("oring_select", D=[80, "mm"], p=[600, "bar"])["choice"] is None


def test_every_choice_has_a_sound_groove() -> None:
    for kind in ("piston", "rod", "face_internal", "face_external"):
        for size in (6, 12, 25, 40, 63, 100, 160, 213, 225, 252, 400):
            for moving in (False, True):
                if moving and kind.startswith("face"):
                    continue
                r = run("oring_select", kind=kind, D=[size, "mm"], p=[50, "bar"], moving=moving)
                check = run(
                    "oring_groove", d1=r["d1"], d2=r["d2"], kind=kind, D=[size, "mm"],
                    depth=r["groove_depth"], width=r["groove_width"], moving=moving,
                )  # fmt: skip
                assert check["squeeze"] == pytest.approx(r["squeeze"], rel=1e-9)
                assert check["fill"] == pytest.approx(r["fill"], rel=1e-9)
                assert check["ok"], (kind, size, moving, check)


def test_face_seal_and_refusals() -> None:
    r = run("oring_select", kind="face_internal", D=[60, "mm"], p=[250, "bar"], series="metric")
    assert (r["d1"], r["d2"], r["choice"]) == (0.054, 0.0035, "90 Shore A")
    assert run("oring_select", kind="face_external", D=[60, "mm"], p=[500, "bar"])["choice"] is None
    refused(
        "oring_select",
        "does not move",
        kind="face_internal",
        D=[60, "mm"],
        p=[50, "bar"],
        moving=True,
    )
    refused("oring_select", "no clearance", D=[60, "mm"], p=[50, "bar"], hole="H7", shaft="p6")
    refused("oring_select", "zones such as", D=[60, "mm"], p=[50, "bar"], hole="h7")
    refused("oring_select", "Above 500", D=[600, "mm"], p=[50, "bar"])


def test_groove_faults() -> None:
    base = {
        "dash": 214,
        "kind": "face_internal",
        "D": [31.9, "mm"],
        "depth": [2.8, "mm"],
        "width": [4.5, "mm"],
    }
    good = run("oring_groove", **base)
    # by hand: stretch (31.9 - 7.06)/24.99 - 1
    e = (31.9 - 7.06) / 24.99 - 1
    assert good["stretch"] == pytest.approx(e, rel=1e-9)
    assert good["squeeze"] == pytest.approx(1 - 2.8 / (3.53 / math.sqrt(1 + e)), rel=1e-9)
    assert good["ok"]
    assert not run("oring_groove", **base | {"depth": [3.4, "mm"]})["ok"]
    assert not run("oring_groove", **base | {"width": [3.6, "mm"]})["ok"]
    assert not run("oring_groove", **base | {"width": [7, "mm"]})["ok"]
    assert not run("oring_groove", **base | {"swell": 0.25})["ok"]
    refused("oring_groove", "wrong size", **base | {"D": [60, "mm"]})


def test_compounds() -> None:
    assert "EPDM" not in run("oring_material", fluid="mineral_oil")["good"]
    assert "EPDM" in run("oring_material", fluid="brake_fluid")["good"]
    hot = run("oring_material", fluid="mineral_oil", t_max=150)
    assert set(hot["good"]) == {"HNBR", "FKM", "PTFE"}
    assert run("oring_material", fluid="steam", t_max=[300, "C"])["good"] == []


# ---------------------------------------------------------------- flanges


@pytest.mark.parametrize(
    ("size", "p", "series", "dn", "long", "short", "bolt", "ring"),
    [
        ("1/2", 345, "3000", 13, 38.10, 17.48, "M8", "210"),
        ("1", 345, "3000", 25, 52.37, 26.19, "M10", "219"),
        ("2", 207, "3000", 51, 77.77, 42.88, "M12", "228"),
        ("5", 34, "3000", 127, 152.40, 92.08, "M16", "253"),
        ("1 1/2", 414, "6000", 38, 79.38, 36.50, "M16", "225"),
        ("2", 208, "6000", 51, 96.82, 44.45, "M20", "228"),
    ],
)
def test_sae_flanges(
    size: Any, p: Any, series: Any, dn: Any, long: Any, short: Any, bolt: Any, ring: Any
) -> None:
    r = run("sae_flange", size=size, p=[p, "bar"])
    assert (r["series"], r["DN"], r["bolt"]) == (series, dn, bolt)
    assert (r["bolt_distance_long"], r["bolt_distance_short"]) == (
        pytest.approx(long / 1000),
        pytest.approx(short / 1000),
    )
    assert r["oring"].startswith(ring)
    assert r["opening_safety"] > 1.5


def test_sae_flange_by_flow() -> None:
    r = run("sae_flange", Q=[200, "L/min"], v_max=5, p=[210, "bar"])
    assert (r["size"], r["series"]) == ("1 1/4", "3000")
    assert r["velocity"] == pytest.approx(200 / 60000 / (math.pi / 4 * 0.032**2))
    assert run("sae_flange", Q=[200, "L/min"], v_max=5, p=[300, "bar"])["series"] == "6000"
    assert run("sae_flange", size="4", p=[100, "bar"])["ok"] is False
    assert run("sae_flange", size="1", p=[500, "bar"])["ok"] is False
    refused("sae_flange", "Give size", p=[100, "bar"])
    refused("sae_flange", "one of", size="7", p=[10, "bar"])


def test_square_flanges_of_iso_6164() -> None:
    torque = {r[0]: r[4] for r in DATA["square400"]}
    want = "3/8 10, 1/2 25, 3/4 25, 1 53, 1 1/4 95, 1 1/2 220, 2 220, 2 1/2 390, 3 800, 3 1/2 800, 4 1600"
    assert torque == {a: int(b) for a, b in (x.rsplit(" ", 1) for x in want.split(", "))}
    r = run("square_flange", size="3", p=[250, "bar"])
    assert (r["series"], r["bolt"], r["bolt_side"]) == (
        "250",
        "M20",
        pytest.approx(0.145 / math.sqrt(2)),
    )
    r = run("square_flange", size="3", p=[251, "bar"])
    assert (r["series"], r["bolt"]) == ("400", "M24")
    refused("square_flange", "stops at 400", size="1", p=[420, "bar"])


def test_pn_flanges() -> None:
    r = run("pn_flange", DN=50, p=[30, "bar"])
    assert (r["PN"], r["n"], r["bolt"], r["outer_diameter"], r["bolt_circle"]) == (
        40,
        4,
        "M16",
        0.165,
        0.125,
    )
    r = run("pn_flange", DN=200, PN=10)
    assert (r["n"], r["bolt_circle"]) == (8, 0.295)
    assert run("pn_flange", DN=200, PN=16)["n"] == 12
    r = run("pn_flange", DN=100, D=[235, "mm"], bolt_circle=[190, "mm"])
    assert r["same_dimensions"] == [25, 40]
    refused("pn_flange", "PN 100", DN=50, p=[160, "bar"])
    refused("pn_flange", "No flange", DN=55, PN=16)
    refused("pn_flange", "Give PN", DN=50)
    for rows in DATA["pn"].values():
        for dn, pipe, outer, circle, hole, n, bolt, _ in rows:
            assert pipe < circle - hole < circle + hole < outer + 2, dn
            assert n % 4 == 0
            assert int(bolt[1:]) < hole <= int(bolt[1:]) + 4


def test_flange_bolts_by_hand() -> None:
    r = run("flange_bolts", p=[40, "bar"], D_seal=[102, "mm"], bolt="M16", n=4)
    assert r["opening_force"] == pytest.approx(4e6 * math.pi / 4 * 0.102**2)
    area = math.pi / 4 * (16 - 0.938194 * 2) ** 2  # 156.7 mm2, ISO 898-1
    assert area == pytest.approx(156.7, abs=0.1)
    assert r["preload_each"] == pytest.approx(0.7 * 640 * area)
    assert r["torque"] == pytest.approx(0.2 * 0.016 * 0.7 * 640 * area)
    refused("flange_bolts", "coarse ISO", p=[40, "bar"], D_seal=[102, "mm"], bolt="16", n=4)


def test_threaded_sleeves() -> None:
    assert run("threaded_sleeve", size="1/2")["outer"] == 0.028
    assert run("threaded_sleeve", size='1/2"', **{"class": 6000})["outer"] == 0.038
    refused("threaded_sleeve", "one of", size="1/8", **{"class": 6000})


@pytest.mark.parametrize(
    ("part", "d", "groove", "width", "load"),
    # last column: load of the groove for Re 200 MPa in the tables of the makers, kN
    [("shaft", 20, 19, 1.3, 5.06), ("shaft", 50, 47, 2.15, 38.0), ("bore", 50, 53, 2.15, 40.5)],
)
def test_circlips(part: Any, d: Any, groove: Any, width: Any, load: Any) -> None:
    r = run("circlip", **{part: [d, "mm"]}, safety=1)
    assert (r["groove_diameter"], r["groove_width"]) == (groove / 1000, width / 1000)
    assert r["groove_load"] == pytest.approx(load * 1000, rel=0.02)


def test_circlip_heavy_and_refusals() -> None:
    assert run("circlip", shaft=[50, "mm"], heavy=True)["thickness"] == 0.003
    assert run("circlip", shaft=[50, "mm"], F=20000)["ok"] is False
    assert run("circlip", shaft=[50, "mm"], F=20000, Re=[355, "MPa"])["ok"] is True
    refused("circlip", "nearest", shaft=[51, "mm"])
    refused("circlip", "Give shaft", shaft=[50, "mm"], bore=[50, "mm"])


def test_eye_bolts() -> None:
    assert run("eye_bolt", mass=230)["size"] == "M10"
    assert run("eye_bolt", mass=231)["size"] == "M12"
    r = run("eye_bolt", mass=1500, n=4, angle_deg=45)
    assert (r["size"], r["share"], r["allowed_mass"]) == ("M16", 500, 1500)
    assert run("eye_bolt", mass=1000, n=2, angle_deg=30, size="M12")["ok"] is False
    assert run("eye_bolt", mass=50000)["ok"] is False
    # where two public tables differ the lower load is used
    low = {r[0]: r[1:] for r in DATA["eye"]}
    assert (low[14], low[18], low[22], low[27]) == (
        [480, 320],
        [850, 590],
        [1400, 1000],
        [2100, 1500],
    )
    refused("eye_bolt", "up to 45", mass=100, n=2, angle_deg=60)
    refused("eye_bolt", "straight up", mass=100, angle_deg=30)


# ---------------------------------------------------------------- shocks


def test_shock_of_water_is_the_one_of_water_hammer() -> None:
    old = run("water_hammer", v=2, L=500, D=0.1, t_wall=0.004, E=206e9, closing_time=2)
    new = run(
        "line_shock", fluid="water", rho=1000, v=2, L=500, D=0.1, t_wall=0.004, closing_time=2
    )
    assert new["wave_speed"] == pytest.approx(old["wave_speed"], rel=1e-9)
    assert new["overpressure"] == pytest.approx(old["overpressure"], rel=1e-9)


def test_shock_of_oil_by_hand() -> None:
    k, rho, v = 1.75e9, 870, 3.0
    a = math.sqrt(k / rho / (1 + k * 0.025 / (206e9 * 0.003)))
    r = run("line_shock", v=v, D=[25, "mm"], t_wall=[3, "mm"], L=10, p=[200, "bar"])
    assert r["wave_speed"] == pytest.approx(a, rel=1e-9)
    assert r["overpressure"] == pytest.approx(rho * a * v, rel=1e-9)
    assert r["peak_pressure"] == pytest.approx(200 * BAR + rho * a * v, rel=1e-9)
    assert r["fast_closing"] and not r["column_breaks"]


def test_closing_time_needed_gives_the_limit() -> None:
    base = {
        "fluid": "mineral_oil",
        "Q": [100, "L/min"],
        "D": [25, "mm"],
        "t_wall": [3, "mm"],
        "L": 10,
        "p": [200, "bar"],
        "p_limit": [215, "bar"],
    }
    fast = run("line_shock", **base)
    assert fast["closing_time_needed"] > fast["critical_time"]
    slow = run("line_shock", **base, closing_time=fast["closing_time_needed"])
    assert slow["peak_pressure"] == pytest.approx(215 * BAR, rel=1e-9)
    same = run(
        "line_shock",
        **{k: x for k, x in base.items() if k != "Q"},
        v=fast["velocity_for_any_closing"],
    )
    assert same["peak_pressure"] == pytest.approx(215 * BAR, rel=1e-9)
    assert same["closing_time_needed"] == pytest.approx(0, abs=1e-9) or same[
        "closing_time_needed"
    ] == pytest.approx(same["critical_time"], rel=1e-6)


def test_air_slows_the_wave_and_low_pressure_breaks_the_column() -> None:
    base = {"v": 3, "D": [25, "mm"], "t_wall": [3, "mm"], "L": 10, "p": [10, "bar"]}
    dry, wet = run("line_shock", **base), run("line_shock", **base, air=0.02)
    assert wet["wave_speed"] < 0.6 * dry["wave_speed"]
    assert dry["column_breaks"]
    assert dry["lowest_pressure"] >= -101325
    refused("line_shock", "Give Q or v", D=[25, "mm"], t_wall=[3, "mm"], L=10)
    refused("line_shock", "share of free air", **base, air=2)
    refused("line_shock", "above the working", **base, p_limit=[5, "bar"])


def test_closed_oil() -> None:
    # manual of hydraulics: 300 L from 20 to 300 bar with 17,500 bar: 4.8 L
    r = run("closed_oil", V=[300, "L"], p0=[20, "bar"], p1=[300, "bar"], time=60)
    assert r["oil_needed"] == pytest.approx(300e-3 * 280 / 17500)
    assert r["energy"] == pytest.approx(0.3 * (280 * BAR) ** 2 / (2 * 1.75e9))
    assert r["flow"] == pytest.approx(r["oil_needed"] / 60)
    hot = run("closed_oil", V=[10, "L"], dT=20, p_limit=[200, "bar"])
    assert hot["pressure_rise"] == pytest.approx(1.75e9 * (7e-4 - 3.6e-5) * 20, rel=1e-9)
    assert hot["ok"] is False
    air = run("closed_oil", V=[10, "L"], dT=20, air=0.01)
    assert 0.1 * hot["pressure_rise"] < air["pressure_rise"] < 0.5 * hot["pressure_rise"]
    # the volume that disappears at that pressure is the one that the heat adds
    back = run("closed_oil", V=[10, "L"], p1=air["final_pressure"], air=0.01)
    assert back["oil_needed"] == pytest.approx(air["oil_to_release"], rel=1e-9)
    refused("closed_oil", "Give p1", V=[10, "L"])
    refused("closed_oil", "above p0", V=[10, "L"], p0=[50, "bar"], p1=[20, "bar"])


# ---------------------------------------------------------------- cavitation


def test_pump_suction_by_hand() -> None:
    d, rho, nu, length, zeta, lift = 0.040, 870.0, 46e-6, 1.5, 2.0, 0.5
    v = 100 / 60000 / (math.pi / 4 * d * d)
    re = v * d / nu
    assert re < 1600
    p = 101325 - rho * 9.80665 * lift - rho * v * v / 2 * (1 + zeta + 64 / re * length / d) - 2000
    r = run(
        "pump_suction",
        Q=[100, "L/min"],
        D=[40, "mm"],
        L=length,
        nu=[46, "cSt"],
        fittings=zeta,
        lift=lift,
        filter_dp=[0.02, "bar"],
    )
    assert r["inlet_pressure"] == pytest.approx(p, rel=1e-9)
    assert r["air_released"] == pytest.approx(0.09 * (101325 - p) / p * 313.15 / 273.15, rel=1e-9)
    assert r["state"] == "good"


def test_pump_suction_limits_are_on_the_limit() -> None:
    base = {"Q": [100, "L/min"], "D": [40, "mm"], "L": 2, "nu": [46, "cSt"]}
    r = run("pump_suction", **base, lift=0.5)
    at_lift = run("pump_suction", **base, lift=r["largest_lift"])
    assert at_lift["margin"] == pytest.approx(0, abs=0.5)
    at_bore = run("pump_suction", **base | {"D": r["bore_needed"]}, lift=0.5)
    assert at_bore["margin"] == pytest.approx(0, abs=0.5)
    at_cold = run("pump_suction", **base | {"nu": r["largest_viscosity"]}, lift=0.5)
    assert at_cold["margin"] == pytest.approx(0, abs=0.5)


def test_pump_suction_states() -> None:
    cold = run("pump_suction", Q=[100, "L/min"], D=[32, "mm"], L=2, nu=[500, "cSt"], lift=0.5)
    assert cold["state"] == "below the limit of the pump"
    assert cold["largest_lift"] < 0
    boiling = run(
        "pump_suction", fluid="water", Q=[300, "L/min"], D=[65, "mm"], L=5, lift=6, temperature=80
    )
    assert boiling["vapour_pressure"] == pytest.approx(47.4e3, rel=5e-3)  # steam tables
    assert (boiling["state"], boiling["bore_needed"]) == ("cavitation", None)
    high = run("pump_suction", Q=[50, "L/min"], D=[40, "mm"], altitude=2000)
    sea = run("pump_suction", Q=[50, "L/min"], D=[40, "mm"])
    assert sea["inlet_pressure"] - high["inlet_pressure"] == pytest.approx(101325 - 79495, rel=1e-3)
    flooded = run("pump_suction", Q=[50, "L/min"], D=[40, "mm"], lift=-1)
    assert flooded["inlet_pressure"] > sea["inlet_pressure"]
    pressed = run("pump_suction", Q=[50, "L/min"], D=[40, "mm"], p_tank=[0.3, "bar"])
    assert pressed["inlet_pressure"] - sea["inlet_pressure"] == pytest.approx(0.3 * BAR)
    refused("pump_suction", "absolute pressure", Q=[50, "L/min"], D=[40, "mm"], p_min=[2, "bar"])


def test_valve_cavitation() -> None:
    r = run("valve_cavitation", p1=[200, "bar"], p2=[5, "bar"])
    assert r["sigma"] == pytest.approx((5e5 + 101325 - 30) / 195e5)
    assert (r["ok"], r["stages"]) == (False, 3)
    fixed = run("valve_cavitation", p1=[200, "bar"], p2=r["back_pressure_needed"])
    assert fixed["sigma"] == pytest.approx(0.4)
    assert fixed["ok"] or fixed["sigma"] > 0.4 - 1e-9
    refused("valve_cavitation", "must be higher", p1=[5, "bar"], p2=[50, "bar"])


# ---------------------------------------------------------------- cylinders


def test_rod_side_pressure_and_runaway_load() -> None:
    r = run(
        "cylinder_limits",
        D=[100, "mm"],
        d=[70, "mm"],
        p=[200, "bar"],
        pull=50000,
        v=0.2,
        Q=[60, "L/min"],
        p_limit=[350, "bar"],
    )
    a1, a2 = math.pi / 4 * 0.1**2, math.pi / 4 * (0.1**2 - 0.07**2)
    assert r["rod_pressure"] == pytest.approx((200e5 * a1 + 50000) / a2)
    assert r["flow_missing"] == pytest.approx(0.2 * a1 - 1e-3)
    assert r["ok"] is False
    again = run("cylinder_limits", D=[100, "mm"], d=[70, "mm"], p=r["largest_supply"], pull=50000)
    assert again["rod_pressure"] == pytest.approx(350 * BAR)
    assert (
        run("cylinder_limits", D=[100, "mm"], d=[70, "mm"], v=0.1, Q=[60, "L/min"])["flow_missing"]
        == 0
    )


def test_cushion_of_the_manual() -> None:
    # 1000 kg at 0.5 m/s stopped in 40 mm on 5 cm2: 125 J and 62.5 bar
    r = run(
        "cylinder_cushion", m=1000, v=0.5, length=[40, "mm"], area=[5, "cm2"], p_limit=[100, "bar"]
    )
    assert (r["energy"], r["mean_pressure"]) == (125, pytest.approx(62.5 * BAR))
    assert r["ok"] is False
    longer = run(
        "cylinder_cushion",
        m=1000,
        v=0.5,
        length=r["length_needed"],
        area=[5, "cm2"],
        p_limit=[100, "bar"],
    )
    assert 2 * longer["mean_pressure"] == pytest.approx(100 * BAR)
    down = run("cylinder_cushion", m=1000, v=0.5, length=[40, "mm"], area=[5, "cm2"], angle_deg=90)
    assert down["energy"] == pytest.approx(125 + 1000 * 9.80665 * 0.04)
    pushed = run(
        "cylinder_cushion",
        m=1000,
        v=0.5,
        length=[40, "mm"],
        D=[80, "mm"],
        d=[56, "mm"],
        p_drive=[100, "bar"],
    )
    assert pushed["energy"] == pytest.approx(125 + 100e5 * math.pi / 4 * 0.08**2 * 0.04)
    up = run("cylinder_cushion", m=1000, v=0.5, length=[40, "mm"], area=[5, "cm2"], angle_deg=-90)
    assert up["mean_pressure"] == 0
    refused("cylinder_cushion", "Give area", m=1000, v=0.5, length=[40, "mm"])


def test_load_of_the_manual() -> None:
    # 2000 kg, friction 0.15, to 1 m/s in 200 mm: 5000 N + 2943 N, 45 bar: 50 mm is chosen
    r = run(
        "cylinder_load",
        m=2000,
        friction=0.15,
        v=1,
        distance=[200, "mm"],
        p=[45, "bar"],
        efficiency=1,
    )
    assert r["inertia_force"] == pytest.approx(5000)
    assert r["friction_force"] == pytest.approx(2943, rel=1e-3)
    assert 0.040 < r["bore_needed"] < 0.050
    slope = run("cylinder_load", m=2500, angle_deg=30, friction=0.1)
    assert slope["force"] == pytest.approx(2500 * 9.80665 * (0.5 + 0.1 * math.sqrt(3) / 2))
    assert run("cylinder_load", m=100, angle_deg=-90)["force"] == pytest.approx(-980.665)
    refused("cylinder_load", "accelerate", m=100, v=1)


def test_regenerative_circuit() -> None:
    r = run(
        "regenerative_circuit",
        D=[100, "mm"],
        d=[70, "mm"],
        Q=[60, "L/min"],
        p=[150, "bar"],
        F=60000,
    )
    assert r["speed"] == pytest.approx(1e-3 / (math.pi / 4 * 0.07**2))
    assert r["flow_in_piston"] - r["flow_from_rod"] == pytest.approx(1e-3)
    assert r["ok"] is False
    equal = run(
        "regenerative_circuit",
        D=[100, "mm"],
        d=r["rod_for_equal_speeds"],
        Q=[60, "L/min"],
        p=[150, "bar"],
    )
    assert equal["speed"] == pytest.approx(equal["speed_back"])


@pytest.mark.parametrize("way", ["out", "in"])
def test_valve_and_cylinder_balance(way: Any) -> None:
    base = {
        "Q_nominal": [60, "L/min"],
        "dp_nominal": [5, "bar"],
        "p_supply": [160, "bar"],
        "p_return": [3, "bar"],
        "D": [80, "mm"],
        "d": [56, "mm"],
        "way": way,
        "opening": 0.5,
        "ratio": 0.5,
    }
    r = run("valve_cylinder", **base, F=10000)
    a1, a2 = math.pi / 4 * 0.08**2, math.pi / 4 * (0.08**2 - 0.056**2)
    into, back = (a1, a2) if way == "out" else (a2, a1)
    assert r["pressure_in"] * into - r["pressure_out"] * back == pytest.approx(10000, rel=1e-6)
    edge = 0.5e-3 * (1 if way == "out" else 0.5)
    assert r["flow_in"] == pytest.approx(
        edge * math.sqrt((160e5 - r["pressure_in"]) / 5e5), rel=1e-9
    )
    # what the valve loses is supply power minus return and work
    edge_out = r["flow_out"] * (r["pressure_out"] - 3e5) + r["flow_in"] * (160e5 - r["pressure_in"])
    assert r["valve_loss"] == pytest.approx(edge_out, rel=1e-6)
    still = run("valve_cylinder", **base, F=r["stall_force"] * 1.01)
    assert (still["speed"], still["ok"]) == (0, False)


def test_pulling_load_empties_the_cylinder() -> None:
    r = run(
        "valve_cylinder",
        Q_nominal=[60, "L/min"],
        dp_nominal=[5, "bar"],
        p_supply=[60, "bar"],
        D=[80, "mm"],
        d=[56, "mm"],
        F=-60000,
    )
    assert r["ok"] is False
    assert r["pressure_in"] < 0


def test_frequency_of_an_equal_area_like_cylinder() -> None:
    r = run("cylinder_frequency", D=[80, "mm"], d=[56, "mm"], stroke=0.5, m=1000, v=0.5)
    a1, a2 = math.pi / 4 * 0.08**2, math.pi / 4 * (0.08**2 - 0.056**2)

    def spring(x: float) -> float:
        return a1**2 / (a1 * (x + 0.01)) + a2**2 / (a2 * (0.51 - x))

    x = r["weakest_position"]
    assert spring(x) <= min(spring(x + 1e-3), spring(x - 1e-3))
    k = 1.4e9 * spring(x)
    assert r["stiffness"] == pytest.approx(k, rel=1e-9)
    assert r["frequency"] == pytest.approx(math.sqrt(k / 1000) / (2 * math.pi), rel=1e-9)
    # a straight ramp of this time leaves at most 10 % of the speed
    w, t = r["angular_frequency"], r["ramp_time"]
    assert 2 / (w * t) == pytest.approx(0.1)
    assert (
        run(
            "cylinder_frequency",
            D=[80, "mm"],
            d=[56, "mm"],
            stroke=0.5,
            m=1000,
            V_piston_side=[5, "L"],
            V_rod_side=[5, "L"],
        )["frequency"]
        < r["frequency"]
    )


# ---------------------------------------------------------------- clean oil


def test_iso_4406() -> None:
    r = run("oil_cleanliness", counts=[1800, 500, 60])
    assert r["code"] == "18/16/13"
    assert run("oil_cleanliness", counts=[2500, 640, 80])["code"] == "18/16/13"
    assert run("oil_cleanliness", counts=[2501, 641, 81])["code"] == "19/17/14"
    assert run("oil_cleanliness", code="21/18/15")["most_particles"] == [20000, 2500, 320]
    t = run(
        "oil_cleanliness",
        code="18/16/13",
        components=["solenoid_valve", "servo_valve"],
        p=[250, "bar"],
    )
    assert (t["target"], t["strictest"], t["ok"]) == ("15/13/10", "servo_valve", False)
    assert run("oil_cleanliness", beta=75)["efficiency"] == pytest.approx(0.98667, abs=1e-5)
    refused("oil_cleanliness", "cannot rise", code="13/16/18")
    refused("oil_cleanliness", "must not rise", counts=[10, 20, 30])
    refused("oil_cleanliness", "Give counts", p=[200, "bar"])


def test_filter() -> None:
    r = run(
        "filter_select",
        Q=[100, "L/min"],
        area_ratio=2,
        dp_element=[0.2, "bar"],
        dp_housing=[0.1, "bar"],
    )
    assert r["flow"] == pytest.approx(200 / 60000)
    assert r["drop"] == pytest.approx((0.1 * 870 / 900 + 0.2 * 46 / 30) * BAR)
    assert r["ok"] is True
    assert (
        run("filter_select", Q=[100, "L/min"], place="suction", dp_element=[0.03, "bar"])["ok"]
        is False
    )
    assert (
        run("filter_select", Q=[100, "L/min"], place="pressure", p=[250, "bar"])["largest_drop"]
        == 1.2e5
    )
    assert (
        run("filter_select", Q=[100, "L/min"], place="pressure", p=[100, "bar"])["largest_drop"]
        == 0.5e5
    )
    assert (
        run("filter_select", Q=[100, "L/min"], care="poor", surroundings="harsh")["factor"] == 2.3
    )
    refused("filter_select", "return filter", Q=[100, "L/min"], place="suction", area_ratio=2)


# ---------------------------------------------------------------- second pass: numbers that no test looked at


def warned(op: str, **p: Any) -> str:
    return " ".join(call("eng_calc", operation=op, params=p)["warnings"])


@pytest.mark.parametrize(
    ("fluid", "k", "rho", "beta", "air"),
    [
        ("mineral_oil", 1.75e9, 870, 7e-4, 0.09),
        ("water", 2.19e9, 998, 2.1e-4, 0.019),
        ("water_glycol", 2.85e9, 1080, 6e-4, 0.015),
        ("oil_water_emulsion", 2.0e9, 980, 3e-4, 0.03),
        ("synthetic", 2.85e9, 1130, 7e-4, 0.08),
    ],
)
def test_values_of_the_fluids(fluid: Any, k: Any, rho: Any, beta: Any, air: Any) -> None:
    r = run("closed_oil", fluid=fluid, V=1, dT=10)
    assert r["pressure_rise"] == pytest.approx(k * (beta - 3.6e-5) * 10, rel=1e-9)
    s = run("line_shock", fluid=fluid, v=1, D=1, t_wall=[499, "mm"], E=1e20, L=1, p=[50, "bar"])
    assert s["wave_speed"] == pytest.approx(math.sqrt(k / rho), rel=1e-6)
    t = run("pump_suction", fluid=fluid, Q=[10, "L/min"], D=[40, "mm"], lift=1, temperature=40)
    p = t["inlet_pressure"]
    assert t["air_released"] == pytest.approx(air * (101325 - p) / p * 313.15 / 273.15, rel=1e-9)


def test_wave_speed_with_air_by_hand() -> None:
    k, rho, x, p = 1.75e9, 870.0, 0.01, 50e5 + 101325
    gas = x * (101325 / p) ** (1 / 1.4)
    oil = 0.99 * (1 - 50e5 / k)
    a = math.sqrt((gas + oil) / (oil / k + gas / (1.4 * p)) / rho)
    r = run("line_shock", v=1, D=1, t_wall=[499, "mm"], E=1e20, L=1, p=[50, "bar"], air=x)
    assert r["wave_speed"] == pytest.approx(a, rel=1e-6)


def test_energy_of_oil_with_air_by_steps() -> None:
    v, x, k, p0, p1 = 0.01, 0.02, 1.75e9, 10e5, 200e5
    r = run("closed_oil", V=v, air=x, p0=p0, p1=p1)
    n, work, before = 20000, 0.0, 0.0
    start = p0 + 101325
    for i in range(1, n + 1):
        p = p0 + (p1 - p0) * i / n
        gone = v * (0.98 * (p - p0) / k + x * 101325 * (1 / start - 1 / (p + 101325)))
        work += (p - p0 - (p1 - p0) / n / 2) * (gone - before)
        before = gone
    assert r["oil_needed"] == pytest.approx(before, rel=1e-9)
    assert r["energy"] == pytest.approx(work, rel=1e-4)
    assert r["stiffness"] == pytest.approx((p1 - p0) * v / before, rel=1e-9)


def test_forces_and_speeds_of_the_flanges() -> None:
    r = run("sae_flange", Q=[200, "L/min"], v_max=5, p=[210, "bar"])
    assert r["opening_force"] == pytest.approx(210e5 * math.pi / 4 * 0.0446**2)
    assert (r["bore"], r["groove_outer"], r["largest_pressure"]) == (0.032, 0.0446, 276e5)
    s = run("square_flange", Q=[500, "L/min"], v_max=5, p=[300, "bar"])
    assert (s["size"], s["DN"], s["bore"]) == ("2 1/2", 56, 0.053)
    assert s["opening_force"] == pytest.approx(300e5 * math.pi / 4 * (0.06922 + 0.01066) ** 2)
    assert s["velocity"] == pytest.approx(500 / 60000 / (math.pi / 4 * 0.053**2))
    small = run("square_flange", size="3/8", p=[200, "bar"])
    assert small["opening_force"] == pytest.approx(200e5 * math.pi / 4 * 0.0223**2)
    assert "less than 1.5" in warned(
        "square_flange", size="3/8", p=[400, "bar"], **{"class": "5.6"}
    )
    assert "less than 1.5" not in warned("sae_flange", size="1", p=[210, "bar"])
    assert "above PN" in warned("pn_flange", DN=50, PN=16, p=[25, "bar"])
    assert "above PN" not in warned("pn_flange", DN=50, PN=16, p=[16, "bar"])
    assert run("pn_flange", DN=50, p=[16, "bar"])["PN"] == 16
    pn = run("pn_flange", DN=80, PN=16)
    assert (pn["hole"], pn["pipe_outer"], pn["thickness_welding_neck"]) == (0.018, 0.0889, 0.02)
    sleeve = run("threaded_sleeve", size="2")
    assert (sleeve["length"], sleeve["half_length"]) == (0.086, 0.043)


def test_table_of_the_compounds() -> None:
    want = {
        "NBR": (-30, 100),
        "HNBR": (-25, 150),
        "FKM": (-15, 200),
        "EPDM": (-45, 150),
        "VMQ": (-55, 200),
        "PTFE": (-180, 250),
    }
    good = {
        "mineral_oil": "NBR HNBR FKM PTFE",
        "water": "NBR HNBR EPDM PTFE",
        "water_glycol": "NBR HNBR EPDM PTFE",
        "phosphate_ester": "EPDM PTFE",
        "synthetic_ester": "HNBR FKM PTFE",
        "vegetable_oil": "NBR HNBR FKM PTFE",
        "petrol": "FKM PTFE",
        "brake_fluid": "EPDM PTFE",
        "air": "NBR HNBR FKM EPDM VMQ PTFE",
        "steam": "EPDM PTFE",
    }
    for fluid, names in good.items():
        r = run("oring_material", fluid=fluid)
        assert r["good"] == names.split(), fluid
        assert {c["compound"]: (c["t_low"], c["t_high"]) for c in r["compounds"]} == want
    assert "VMQ" not in run("oring_material", fluid="air", moving=True)["good"]


def test_grooves_between_two_rows_and_back_up_widths() -> None:
    # sections of 3.53, 5.33 and 6.99 mm: 1.5, 1.8 and 2.5 mm more for each back-up ring
    for d2, more in ((3.53, 1.5), (5.33, 1.8), (6.99, 2.5)):
        one = run("oring_select", D=[150, "mm"], d2=[d2, "mm"], p=[250, "bar"], moving=True)
        none = run("oring_select", D=[150, "mm"], d2=[d2, "mm"], p=[50, "bar"], moving=True)
        assert one["d2"] == pytest.approx(d2 / 1000)
        assert one["groove_width"] - none["groove_width"] == pytest.approx(more / 1000)
    assert run("oring_size", dash=214)["d1_tolerance"] == pytest.approx(0.25e-3)
    from oce_math_mcp.tools import eng_seals_flanges as s

    assert s._groove_row(3.05)[2] == pytest.approx(2.35)  # half way from 3.0 (2.3) to 3.1 (2.4)
    assert s._gap_at("70", 5) == pytest.approx(0.8 * DATA["gap"]["70"][-1][0])
    assert s._bar_at("90", 5) == 0


def test_ramp_cushion_area_and_steady_force() -> None:
    r = run(
        "cylinder_frequency",
        D=[80, "mm"],
        d=[56, "mm"],
        stroke=0.5,
        m=1000,
        v=0.5,
        p=[50, "bar"],
        air=0.01,
    )
    assert r["ramp_distance"] == pytest.approx(0.25 * r["ramp_time"])
    assert r["ramp_force"] == pytest.approx(500 / r["ramp_time"])
    dry = run("cylinder_frequency", D=[80, "mm"], d=[56, "mm"], stroke=0.5, m=1000)
    p = 50e5 + 101325
    gas = 0.01 * (101325 / p) ** (1 / 1.4)
    oil = 0.99 * (1 - 50e5 / 1.4e9)
    soft = (gas + oil) / (oil + gas * 1.4e9 / (1.4 * p))
    assert r["stiffness"] / dry["stiffness"] == pytest.approx(soft, rel=1e-6)
    c = run("cylinder_cushion", m=1000, v=0.5, length=[40, "mm"], D=[80, "mm"], d=[56, "mm"])
    assert c["mean_pressure"] == pytest.approx(125 / (0.04 * math.pi / 4 * (0.08**2 - 0.056**2)))
    f = run("cylinder_load", m=100, angle_deg=30, friction=0.2, F_extra=1000, v=1, time=0.5)
    steady = 100 * 9.80665 * (0.5 + 0.2 * math.sqrt(3) / 2) + 1000
    assert f["steady_force"] == pytest.approx(steady)
    assert f["force"] == pytest.approx(steady + 200)
    jet = run("valve_cavitation", p1=[100, "bar"], p2=[0, "bar"])
    assert jet["jet_velocity"] == pytest.approx(math.sqrt(2 * 100e5 / 870))


def test_every_code_of_iso_4406_and_the_filter_factors() -> None:
    tops = (
        "0.01 0.02 0.04 0.08 0.16 0.32 0.64 1.3 2.5 5 10 20 40 80 160 320 640 1300 2500 5000 10000 "
        "20000 40000 80000 160000 320000 640000 1300000 2500000"
    )
    for i, top in enumerate(map(float, tops.split())):
        assert run("oil_cleanliness", counts=[top] * 3)["code"] == f"{i}/{i}/{i}"
    want = {"good": (1.0, 1.0, 1.3), "fair": (1.0, 1.5, 1.7), "poor": (1.3, 2.0, 2.3)}
    for care, row in want.items():
        for place, factor in zip(("clean", "workshop", "harsh"), row, strict=True):
            r = run("filter_select", Q=[100, "L/min"], care=care, surroundings=place)
            assert r["factor"] == factor
            assert r["flow_for_catalogue"] == pytest.approx(factor / 600)
    assert run("filter_select", Q=[100, "L/min"])["largest_drop"] == 0.5e5


def test_warnings_of_the_suction() -> None:
    assert "fast for a suction" in warned(
        "pump_suction", Q=[100, "L/min"], D=[37, "mm"]
    )  # 1.55 m/s
    assert "fast for a suction" not in warned(
        "pump_suction", Q=[100, "L/min"], D=[38, "mm"]
    )  # 1.47
    assert "suction filter" in warned(
        "pump_suction", Q=[50, "L/min"], D=[40, "mm"], filter_dp=[0.11, "bar"]
    )
    assert "suction filter" not in warned(
        "pump_suction", Q=[50, "L/min"], D=[40, "mm"], filter_dp=[0.09, "bar"]
    )


def test_secondary_results_of_the_limits() -> None:
    s = run(
        "line_shock",
        v=1,
        D=[25, "mm"],
        t_wall=[3, "mm"],
        L=10,
        p=[100, "bar"],
        p_limit=[120, "bar"],
    )
    assert s["critical_time"] == pytest.approx(20 / s["wave_speed"])
    assert "above the limit" in warned(
        "line_shock",
        v=3,
        D=[25, "mm"],
        t_wall=[3, "mm"],
        L=10,
        p=[100, "bar"],
        p_limit=[120, "bar"],
    )
    assert "above the limit" not in warned(
        "line_shock",
        v=1,
        D=[25, "mm"],
        t_wall=[3, "mm"],
        L=10,
        p=[100, "bar"],
        p_limit=[120, "bar"],
    )
    boil = run("line_shock", fluid="water", v=2, D=0.1, t_wall=0.004, L=100, temperature=60)
    assert boil["lowest_pressure"] == pytest.approx(19946 - 101325, rel=1e-3)  # steam tables
    c = run("closed_oil", V=[2, "L"], p1=[100, "bar"])
    assert c["share"] == pytest.approx(c["oil_needed"] / 0.002)
    h = run("closed_oil", V=[2, "L"], dT=5)
    assert h["rise_per_kelvin"] == pytest.approx(h["pressure_rise"] / 5)
    w = run("pump_suction", fluid="water", Q=[60, "L/min"], D=[40, "mm"], temperature=60)
    assert w["inlet_pressure"] - w["margin"] == pytest.approx(19946 + 0.3e5, rel=1e-3)
    v = run("valve_cavitation", p1=[200, "bar"], p2=[150, "bar"])
    assert (v["ok"], v["stages"]) == (True, 1)
    assert v["largest_drop"] == pytest.approx((200e5 + 101325 - 30) / 1.4)
    r = run("cylinder_limits", D=[100, "mm"], d=[70, "mm"], p=[100, "bar"])
    assert r["ratio"] == pytest.approx(1 / 0.51)
    q = run("cylinder_cushion", m=100, v=1, length=[50, "mm"], area=[10, "cm2"])
    assert (q["deceleration"], q["time"]) == (pytest.approx(10), pytest.approx(0.1))
    f = run("cylinder_load", m=1000, angle_deg=90, p=[100, "bar"])
    assert f["bore_needed"] == pytest.approx(math.sqrt(4 * 9806.65 / (math.pi * 1e7 * 0.9)))
    assert "swings" in warned(
        "cylinder_frequency", D=[80, "mm"], d=[56, "mm"], stroke=0.5, m=200000
    )
    assert "swings" not in warned(
        "cylinder_frequency", D=[80, "mm"], d=[56, "mm"], stroke=0.5, m=1000
    )


@pytest.mark.parametrize(
    ("part", "bar", "target", "mesh"),
    [
        ("servo_valve", 211, "15/13/10", 5),
        ("servo_valve", 210, "16/14/11", 5),
        ("proportional_valve", 211, "16/14/11", 5),
        ("proportional_valve", 210, "17/15/12", 7),
        ("cartridge_valve", 141, "17/15/12", 7),
        ("cartridge_valve", 140, "18/16/13", 12),
        ("solenoid_valve", 211, "19/17/14", 12),
        ("solenoid_valve", 210, "20/18/15", 21),
        ("variable_piston_pump", 211, "16/14/11", 5),
        ("variable_piston_pump", 141, "17/15/12", 7),
        ("variable_piston_pump", 140, "18/16/13", 12),
        ("fixed_piston_pump", 141, "18/16/13", 12),
        ("fixed_piston_pump", 140, "19/17/14", 12),
        ("variable_vane_pump", 141, "17/15/12", 7),
        ("variable_vane_pump", 140, "18/16/13", 12),
        ("vane_or_gear_pump", 141, "20/18/15", 21),
        ("vane_or_gear_pump", 140, "21/19/16", 21),
    ],
)
def test_targets_of_cleanliness(part: Any, bar: Any, target: Any, mesh: Any) -> None:
    r = run("oil_cleanliness", components=[part], p=[bar, "bar"])
    assert r["target"] == target
    assert r["filter"] == pytest.approx(mesh * 1e-6, rel=1e-9, abs=0)


def test_secondary_results_of_seals_and_flanges() -> None:
    soft = run("oring_gap", gap=[0.1, "mm"], silicone=True)["largest_pressure"]["90 Shore A"]
    assert soft == pytest.approx(
        run("oring_gap", gap=[0.25, "mm"])["largest_pressure"]["90 Shore A"]
    )
    assert run("oring_select", D=[80, "mm"], p=[50, "bar"])["corner_radius"] == pytest.approx(
        0.6e-3
    )
    face = {"kind": "face_internal", "D": [60, "mm"]}
    assert run("oring_select", **face, p=[100, "bar"])["choice"] == "70 Shore A"
    assert run("oring_select", **face, p=[101, "bar"])["choice"] == "90 Shore A"
    assert (
        run(
            "oring_groove",
            dash=214,
            D=[31.9, "mm"],
            kind="face_internal",
            depth=[2.8, "mm"],
            width=[4.5, "mm"],
        )["seat"]
        == 0.0319
    )
    b = run("flange_bolts", p=[40, "bar"], D_seal=[102, "mm"], bolt="M16", n=8)
    assert b["force_each"] == pytest.approx(b["opening_force"] / 8)
    assert b["opening_safety"] == pytest.approx(8 * b["preload_each"] / b["opening_force"])
    f = run("sae_flange", size="1", p=[210, "bar"])
    assert f["force_each"] == pytest.approx(f["opening_force"] / 4)
    assert run("square_flange", size="1", p=[100, "bar"])["bolt_circle"] == 0.062
    refused("circlip", "48, 50, 52, 55 mm", shaft=[51.4, "mm"])


def test_usual_spellings_and_missing_units() -> None:
    assert run("pn_flange", DN="DN50", PN="PN 16") == run("pn_flange", DN=50, PN=16)
    base = {"v": 3, "D": [25, "mm"], "t_wall": [3, "mm"], "L": 10}
    assert run("line_shock", fluid="oil", **base) == run("line_shock", **base)
    refused("closed_oil", '10, "L"', V=10, dT=20)
    refused("line_shock", '25, "mm"', **base | {"D": 25})
    refused("pump_suction", '100, "L/min"', Q=100, D=[40, "mm"])
    refused("pump_suction", '500, "mm"', Q=[100, "L/min"], D=[40, "mm"], lift=500)
    refused("oring_select", '250, "bar"', D=[80, "mm"], p=250)


def test_the_example_of_the_readme_gives_the_numbers_written_there() -> None:
    text = (
        (ROOT / "README.md")
        .read_text(encoding="utf-8")
        .split("Seals, pressure shock and cavitation")[1]
    )
    calls = json.loads(text.split("```json")[1].split("```")[0])
    ring, shock, pump = (run(c["operation"], **c["params"]) for c in calls)
    rows = text.split("| Call | Result |")[1].split("A result travels")[0]
    for written in (
        f"ring {ring['dash']} ({ring['d1'] * 1e3:.2f} x {ring['d2'] * 1e3:.2f} mm), {ring['choice']}",
        f"groove {ring['groove_depth'] * 1e3:.1f} mm deep and {ring['groove_width'] * 1e3:.1f} mm wide",
        f"peak {shock['peak_pressure'] / BAR:.1f} bar",
        f"at least {shock['closing_time_needed'] * 1e3:.1f} ms",
        f"{pump['inlet_pressure'] / BAR:.2f} bar absolute",
        f"bore of {pump['bore_needed'] * 1e3:.1f} mm",
    ):
        assert written in rows, written
