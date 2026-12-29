"""Parts of hydraulic machines, oil and ISO 286 (D168): by hand, by simulation and against published values."""

from __future__ import annotations

import json
import math
from typing import Any

import pytest

from tests.conftest import ROOT, call, ok

LPM, BAR, ATM = 1 / 60000, 1e5, 101325.0
EXAMPLES = json.loads((ROOT / "tests" / "examples_v038.json").read_text(encoding="utf-8"))


def run(op: str, **params: Any) -> dict[str, Any]:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: Any) -> str:
    r = call("eng_calc", operation=op, params=params)
    assert not r["ok"], r
    return r["error"]["message"]


def warned(op: str, **params: Any) -> str:
    return " ".join(call("eng_calc", operation=op, params=params)["warnings"])


def close(a: float, b: float, rel: float = 1e-9) -> None:
    assert a == pytest.approx(b, rel=rel, abs=0)


@pytest.mark.parametrize("op", sorted(EXAMPLES))
def test_examples_answer(op: str) -> None:
    for params in EXAMPLES[op]:
        r = call("eng_calc", operation=op, params=params)
        assert r["ok"] and r["formula_used"] and r["formatted"], r


# ---------------------------------------------------------------- ISO 286


@pytest.mark.parametrize(
    ("size", "zone", "upper", "lower"),
    [
        # shafts and holes of a public table (simplybearings.co.uk, ISO 286-2), one for each rule
        (5, "g6", -4, -12),
        (60, "f7", -30, -60),
        (200, "e6", -100, -129),
        (15, "h9", 0, -43),
        (100, "j6", 13, -9),
        (100, "j7", 20, -15),
        (28, "js5", 4.5, -4.5),
        (90, "d6", -120, -142),
        # everyday values of every handbook
        (25, "H7", 21, 0),
        (25, "k6", 15, 2),
        (25, "p6", 35, 22),
        (25, "s6", 48, 35),
        (25, "n6", 28, 15),
        (25, "K7", 6, -15),
        (25, "M7", 0, -21),
        (25, "N7", -7, -28),
        (25, "P7", -14, -35),
        (25, "N9", 0, -52),
        (25, "F8", 53, 20),
        (25, "JS9", 26, -26),
        (25, "J7", 12, -9),
        (25, "R7", -20, -41),
        (300, "M6", -9, -41),
        (2, "N9", -4, -29),
        (2, "K7", 0, -10),
        (2, "P7", -6, -16),
        (50, "k9", 62, 0),
        (500, "H8", 97, 0),
        (120, "u6", 166, 144),
        (121, "u6", 195, 170),
    ],
)
def test_iso_286(size: float, zone: str, upper: float, lower: float) -> None:
    key = "hole" if zone[0].isupper() else "shaft"
    r = run("iso_fit", size=size, **{key: zone})
    assert r[f"{key}_upper"] * 1e6 == pytest.approx(upper, abs=1e-6)
    assert r[f"{key}_lower"] * 1e6 == pytest.approx(lower, abs=1e-6)
    close(r[f"{key}_max"], size / 1000 + upper / 1e6)


def test_grades_follow_the_formula_of_the_standard() -> None:
    """IT6 to IT18 = 10, 16, 25 ... times i, with i = 0.45 D^(1/3) + 0.001 D of the geometric mean."""
    data = json.loads((ROOT / "src/oce_math_mcp/data/iso286.json").read_text(encoding="utf-8"))
    times = [10, 16, 25, 40, 64, 100, 160, 250, 400, 640, 1000, 1600, 2500]
    for low, high, *values in data["grades"]:
        mean = math.sqrt(max(low, 1) * high)
        unit = 0.45 * mean ** (1 / 3) + 0.001 * mean
        for factor, value in zip(times, values[5:], strict=True):
            share = 0.09 if high > 10 else 0.17  # the small sizes are rounded more
            assert value == pytest.approx(factor * unit, rel=share, abs=0.6), (high, factor)


def test_rule_of_the_holes() -> None:
    """P7 with h6 gives the same fit as H7 with p6: the reason of the delta rule."""
    for size in (5, 12, 40, 70, 110, 240, 390):
        for grade in (6, 7):
            for letter in ("p", "r", "s", "u"):
                a = run("iso_fit", size=size, hole=f"H{grade}", shaft=f"{letter}{grade - 1}")
                b = run(
                    "iso_fit", size=size, hole=f"{letter.upper()}{grade}", shaft=f"h{grade - 1}"
                )
                for k in ("largest_clearance", "smallest_clearance"):
                    assert a[k] == pytest.approx(b[k], abs=1e-12), (size, letter, grade)


def test_kinds_of_fit() -> None:
    r = run("iso_fit", size=[40, "mm"], hole="H7", shaft="g6")
    assert r["kind"] == "clearance"
    close(r["largest_clearance"], 50e-6)
    close(r["smallest_clearance"], 9e-6)
    assert run("iso_fit", size=40, hole="H7", shaft="k6")["kind"] == "transition"
    assert run("iso_fit", size=40, hole="H7", shaft="s6")["kind"] == "interference"
    assert run("iso_fit", size=40, hole="H7", shaft="h6")["kind"] == "clearance"


@pytest.mark.parametrize(
    ("params", "words"),
    [
        ({"size": 40, "hole": "g6"}, "capital letter"),
        ({"size": 40, "shaft": "H7"}, "small letter"),
        ({"size": 40, "shaft": "g19"}, "a zone"),
        ({"size": 501, "shaft": "g6"}, "up to 500"),
        ({"size": 40}, "hole, shaft or both"),
        ({"size": 40, "shaft": "cd6"}, "has no cd6"),
        ({"size": 40, "hole": "K9"}, "has no K9"),
        ({"size": 40, "hole": "J9"}, "has no J9"),
        ({"size": 10, "shaft": "t6"}, "has no t6"),
        ({"size": 10, "shaft": "j9"}, "has no j9"),
    ],
)
def test_zones_that_do_not_exist(params: dict, words: str) -> None:
    assert words in bad("iso_fit", **params)


# ---------------------------------------------------------------- oil


def test_viscosity_goes_through_its_points() -> None:
    r = run("oil_viscosity", points=[[100, 9.3], [40, 68]], temperatures=[40, 100, 58])
    close(r["table"][0][1], 68, 1e-9)
    close(r["table"][1][1], 9.3, 1e-9)
    # A and B by hand, with 273.15
    w = [math.log10(math.log10(v + 0.7)) for v in (68, 9.3)]
    b = (w[0] - w[1]) / math.log10(373.15 / 313.15)
    close(r["B"], b)
    a = w[0] + b * math.log10(313.15)
    close(r["A"], a)
    close(r["table"][2][1], 10**10 ** (a - b * math.log10(331.15)) - 0.7)


def test_limits_of_temperature() -> None:
    r = run("oil_viscosity", grade="ISO VG 46", nu_max=[500, "cSt"], nu_min=[16, "cSt"], rho=870)
    back = run("oil_viscosity", grade=46, temperatures=[r["coldest"], r["hottest"]])
    close(back["table"][0][1], 500, 1e-6)
    close(back["table"][1][1], 16, 1e-6)
    assert r["coldest"] < 40 < r["hottest"]
    close(r["dynamic"][2][1], 46e-6 * 870)
    assert [t for t, _ in r["table"]] == [0, 20, 40, 60, 80]
    # data sheet of a turbine oil of index 100
    for grade, nu in ((32, 5.4), (46, 6.8), (68, 8.7), (100, 11.4)):
        close(run("oil_viscosity", grade=grade, temperatures=100)["table"][0][1], nu, 1e-9)


def test_wrong_oils() -> None:
    assert "Give grade" in bad("oil_viscosity")
    assert "one of 32" in bad("oil_viscosity", grade=50)
    assert "must fall" in bad("oil_viscosity", points=[[40, 10], [100, 20]])
    assert '"cSt"' in bad("oil_viscosity", grade=46, nu_min=1e-7)
    assert "-60 to 200" in bad("oil_viscosity", grade=46, temperatures=[-70])


def test_orifice_in_its_three_directions() -> None:
    r = run("orifice_flow", d=[1.2, "mm"], dp=[290, "bar"], holes=3, Cd=0.65, rho=870)
    q = 0.65 * math.pi * 0.0006**2 * math.sqrt(2 * 290 * BAR / 870)
    close(r["Q_each"], q)
    close(r["Q"], 3 * q)
    close(r["heat"], 3 * q * 290 * BAR)
    close(r["jet_velocity"], math.sqrt(2 * 290 * BAR / 870))
    p: dict[str, Any] = {"holes": 3, "Cd": 0.65, "rho": 870}
    close(run("orifice_flow", Q=3 * q, dp=[290, "bar"], **p)["d"], 0.0012)
    close(run("orifice_flow", Q=3 * q, d=[1.2, "mm"], **p)["dp"], 290 * BAR)
    # the short rule of the workshop: Q (L/min) = 0.5 d^2 (mm) sqrt(p) (bar)
    close(run("orifice_flow", d=0.002, dp=[100, "bar"])["Q"], 20 * LPM, 0.01)
    assert "Give two" in bad("orifice_flow", d=0.001)


# ---------------------------------------------------------------- intensifier, damper, cooler


def test_intensifier() -> None:
    r = run(
        "pressure_intensifier",
        D=0.2,
        d=0.05,
        stroke=0.25,
        p_out=[2000, "bar"],
        volume=[2, "L"],
        air=0.02,
        bulk_modulus=1.6e9,
        time=20,
        efficiency=1,
    )
    area = math.pi * 0.025**2
    v = 2e-3 + area * 0.25
    oil = v * 0.98 * 2e8 / 1.6e9
    air = v * 0.02 * (1 - (ATM / (ATM + 2e8)) ** (1 / 1.4))
    close(r["ratio"], 16)
    close(r["p_in"], 125 * BAR)
    close(r["from_oil"], oil)
    close(r["from_air"], air)
    close(r["compressed_volume"], oil + air)
    close(r["stroke_needed"], (oil + air) / area)
    close(r["margin"], 1 - (oil + air) / area / 0.25)
    close(r["flow_out"], (oil + air) / 20)
    close(r["flow_in"], 16 * (oil + air) / 20)
    assert r["enough"] is True
    more = {"D": 0.2, "d": 0.05, "stroke": 0.1, "p_out": 2e8, "volume": 2e-3}
    assert run("pressure_intensifier", **more)["enough"] is False
    assert "One stroke is not enough" in warned("pressure_intensifier", **more)
    close(run("pressure_intensifier", **more)["p_in"], 125 * BAR / 0.95)
    assert "smaller than the piston" in bad("pressure_intensifier", **{**more, "d": 0.2})
    assert "share" in bad("pressure_intensifier", **more, air=2)


def _shock(v0: float, pre: float, low: float, q: float, area: float, length: float) -> float:
    """Highest pressure: a column of oil pushed by p1 that stops against the gas."""
    rho, dt = 870.0, 1e-6
    gas = v0 * (pre / low) ** (1 / 1.4)
    start, p, flow = gas, low, q
    while flow > 0:
        flow -= (p - low) * area / (rho * length) * dt
        gas -= flow * dt
        p = low * (start / gas) ** 1.4
    return p


def test_damper_against_a_simulation() -> None:
    r = run(
        "accumulator_damper", Q=[170, "L/min"], D=[34, "mm"], L=20, p1=[50, "bar"], p2=[70, "bar"]
    )
    area = math.pi * 0.017**2
    low, high = 50 * BAR + ATM, 70 * BAR + ATM
    peak = _shock(r["V0"], 0.9 * low, low, 170 * LPM, area, 20)
    close(peak, high, 2e-3)
    close(r["velocity"], 170 * LPM / area)
    close(r["energy"], 0.5 * 870 * area * 20 * r["velocity"] ** 2)
    close(r["precharge"], 0.9 * low - ATM)
    gas = r["V0"] * 0.9 ** (1 / 1.4)
    close(r["oil_taken"], gas * (1 - (low / high) ** (1 / 1.4)))
    closed = run(
        "accumulator_damper",
        Q=170 * LPM,
        D=0.034,
        L=20,
        p1=50 * BAR,
        p2=70 * BAR,
        source="closed",
        p0=[30, "bar"],
        rho=900,
    )
    work = low / 0.4 * ((high / low) ** (0.4 / 1.4) - 1)
    energy = 0.5 * 900 * area * 20 * r["velocity"] ** 2
    close(closed["V0"], energy / work * (low / (30 * BAR + ATM)) ** (1 / 1.4))
    base: dict[str, Any] = {"Q": 1e-3, "D": 0.02, "L": 10, "p1": 5e6}
    assert "must be above" in bad("accumulator_damper", **base, p2=5e6)
    assert "below the working" in bad("accumulator_damper", **base, p2=6e6, p0=5.1e6)


def test_cooler() -> None:
    p: dict[str, Any] = {
        "pump_power": 40000,
        "heat_share": 0.25,
        "oil_flow": [100, "L/min"],
        "oil_in": 55,
        "water_flow": [30, "L/min"],
        "water_in": 18,
        "U": 500,
        "rho": 880,
        "c": 1900,
    }
    r = run("oil_cooler", **p)
    close(r["heat"], 10000)
    out = 55 - 10000 / (100 * LPM * 880 * 1900)
    warm = 18 + 10000 / (30 * LPM * 998 * 4186)
    close(r["oil_out"], out)
    close(r["water_out"], warm)
    a, b = 55 - warm, out - 18
    close(r["mean_difference"], (a - b) / math.log(a / b))
    close(r["area"], 10000 / r["mean_difference"] / 500)
    close(r["UA"], r["area"] * 500)
    alone = run("oil_cooler", power=10000, oil_flow=100 * LPM, oil_in=55)
    close(alone["oil_out"], 55 - 10000 / (100 * LPM * 870 * 1950))
    assert run("oil_cooler", pump_power=1e4, oil_flow=1e-3, oil_in=55)["heat"] == 3000
    few = {**p, "water_flow": [5, "L/min"]}
    assert "scale" in warned("oil_cooler", **few)
    assert "scale" not in warned("oil_cooler", **p)
    assert "cross" in bad("oil_cooler", **{**p, "water_flow": [3, "L/min"]})
    assert "Give power" in bad("oil_cooler", oil_flow=1e-3, oil_in=50)


# ---------------------------------------------------------------- ports, holes, threads


def test_ports() -> None:
    r = run("port_select", Q=[300, "L/min"], v_max=5)
    close(r["bore_needed"], math.sqrt(4 * 5e-3 / (math.pi * 5)))
    assert [(x["kind"], x["size"]) for x in r["ports"]] == [
        ("G", "1 1/4"),
        ("SAE", "1 1/2"),
        ("square250", "1 1/2"),
        ("square400", "2"),
    ]
    close(r["ports"][0]["velocity"], 5e-3 / (math.pi / 4 * 0.039**2))
    assert run("port_select", Q=[300, "L/min"], v_max=0.5, kinds="G")["ports"] == []
    assert "kinds" in bad("port_select", Q=1e-3, v_max=5, kinds=["X"])


def test_blind_holes() -> None:
    r = run("blind_hole", size="M10", length=[15, "mm"], thickness=[30, "mm"])
    close(r["drill"], 0.0085)
    close(r["hole_depth"], 0.0225)
    tip = 4.25 / math.tan(math.radians(59))
    close(r["point_depth"], (22.5 + tip) / 1000)
    close(r["left"], (7.5 - tip) / 1000)
    assert "other side" in warned("blind_hole", size="M10", length=0.015, thickness=0.024)
    d = run("blind_hole", size="m12x1.5", point_deg=140, runout_pitches=2)
    close(d["thread_length"], 0.018)
    close(d["drill"], 0.0105)
    close(d["hole_depth"], 0.021)
    close(d["point_depth"], 0.021 + 0.00525 / math.tan(math.radians(70)))
    # drills of the G threads for 80 % of the tooth, table of Wikipedia, British Standard Pipe
    for size, drill in (("1/8", 8.8), ("1/4", 11.8), ("1/2", 19.1), ("1", 30.9), ("2", 57.2)):
        assert run("blind_hole", size=f"G {size}")["drill"] * 1000 == pytest.approx(drill, abs=0.06)
    assert run("blind_hole", size='G1 1/4"')["thread"] == 'G 1 1/4"'
    assert "G threads" in bad("blind_hole", size="G 7")
    assert "coarse pitch" in bad("blind_hole", size="M11")
    assert '"M10"' in bad("blind_hole", size="10")
    assert "pitch is too large" in bad("blind_hole", size="M10x6")


def _tooth(at: float, d: float, pitch: float, half: float, mid: float) -> tuple[float, float]:
    """Thickness of the tooth of the screw and of the hole at the diameter `at`: the flanks meet at the pitch line."""
    screw = pitch / 2 + (mid - at) * math.tan(math.radians(half))
    return screw, pitch - screw


def test_stripping_of_a_thread() -> None:
    p: dict[str, Any] = {"size": "M10", "length": 0.012, "Rm_screw": 8e8, "Rm_hole": 2e8}
    r = run("thread_shear", **p, F=10000)
    d2, d1 = 10 - 0.6495190528 * 1.5, 10 - 1.0825317547 * 1.5
    screw, _ = _tooth(d1, 10, 1.5, 30, d2)
    _, hole = _tooth(10, 10, 1.5, 30, d2)
    close(r["area_screw_teeth"], math.pi * d1 * 8 * screw * 1e-6)
    close(r["area_hole_teeth"], math.pi * 10 * 8 * hole * 1e-6)
    close(screw, 0.75 * 1.5)  # ISO 68-1: 3/4 of the pitch at D1 and 7/8 at d
    close(hole, 0.875 * 1.5)
    assert r["stress_area"] * 1e6 == pytest.approx(57.99, abs=0.01)  # ISO 898-1
    close(r["force_hole_teeth"], 0.58 * 2e8 * r["area_hole_teeth"])
    close(r["force_screw_teeth"], 0.58 * 8e8 * r["area_screw_teeth"])
    close(r["force_screw"], 8e8 * r["stress_area"])
    assert r["weakest"] == "teeth of the hole"
    close(r["safety"], r["force_hole_teeth"] / 10000)
    long = r["length_for_full_strength"]
    same = run("thread_shear", **{**p, "length": long})
    close(same["force_hole_teeth"], same["force_screw"])
    steel = run("thread_shear", **{**p, "Rm_hole": 8e8})
    assert steel["weakest"] == "screw"
    soft = run("thread_shear", **{**p, "Rm_screw": 1e8, "Rm_hole": 9e8, "length": 0.003})
    assert soft["weakest"] == "teeth of the screw"
    assert "strips before" in warned("thread_shear", **p)
    assert "below 2" in warned("thread_shear", **p, F=1e5)
    assert "below 6" in warned("thread_shear", **p, F=1e4, safety=6)
    assert "below" not in warned("thread_shear", **p, F=1e4)
    assert "first turns" in warned("thread_shear", **{**p, "length": 0.016})
    assert "first turns" not in warned("thread_shear", **{**p, "length": 0.014})
    assert '"MPa"' in bad("thread_shear", **{**p, "Rm_hole": 200})


def test_stripping_of_a_g_thread() -> None:
    r = run("thread_shear", size="G 1/2", length=0.014, Rm_screw=5e8, Rm_hole=4e8)
    pitch, d = 1.814, 20.955
    mid, inner = d - 0.640327 * pitch, d - 2 * 0.640327 * pitch
    screw, _ = _tooth(inner, d, pitch, 27.5, mid)
    _, hole = _tooth(d, d, pitch, 27.5, mid)
    close(r["area_screw_teeth"], math.pi * inner * 14 / pitch * screw * 1e-6, 1e-6)
    close(r["area_hole_teeth"], math.pi * d * 14 / pitch * hole * 1e-6, 1e-6)
    close(r["stress_area"], math.pi / 4 * ((mid + inner) / 2) ** 2 * 1e-6, 1e-6)


# ---------------------------------------------------------------- lug, bend, roll


def test_lug() -> None:
    p: dict[str, Any] = {
        "F": 5000,
        "t": 0.012,
        "width": 0.08,
        "hole": 0.025,
        "edge": 0.035,
        "pin": 0.02,
        "Rm": 3.6e8,
    }
    r = run("lifting_lug", **p)
    close(r["break_net_section"], 3.6e8 * 0.055 * 0.012)
    close(r["break_tear_out"], 0.58 * 3.6e8 * 2 * 0.0225 * 0.012)
    close(r["break_bearing"], 1.5 * 3.6e8 * 0.02 * 0.012)
    assert r["weakest"] == "tear out"
    close(r["safety"], r["break_tear_out"] / 5000)
    close(r["allowed_load"], r["break_tear_out"] / 5)
    assert r["ok"] is True
    thin = {**p, "F": 25000}
    assert run("lifting_lug", **thin)["ok"] is False
    assert "NOT ENOUGH" in warned("lifting_lug", **thin)
    assert run("lifting_lug", **thin, safety=4)["ok"] is True
    small = run("lifting_lug", **{**p, "pin": 0.008})
    assert small["weakest"] == "bearing"
    narrow = run("lifting_lug", **{**p, "width": 0.04, "edge": 0.1})
    assert narrow["weakest"] == "net section"


def test_lug_pulled_at_an_angle() -> None:
    p: dict[str, Any] = {
        "F": 10000,
        "t": 0.01,
        "width": 0.1,
        "hole": 0.025,
        "edge": 0.05,
        "pin": 0.02,
        "Rm": 3.6e8,
        "height": 0.05,
        "weld": 0.005,
    }
    straight = run("lifting_lug", **p)
    close(straight["stress_base"], 1e7)
    close(straight["stress_weld"], 1e7)
    plane = run("lifting_lug", **p, angle_in=90)
    close(plane["stress_base"], math.hypot(6 * 500 / (0.01 * 0.1**2), math.sqrt(3) * 1.5e7))
    # two fillets of 5 x 100 mm: modulus 2 a w^2 / 6
    close(
        plane["stress_weld"],
        math.hypot(500 / (2 * 0.005 * 0.1**2 / 6), math.sqrt(3) * 1e7),
    )
    side = run("lifting_lug", **p, angle_out=90)
    close(side["stress_base"], math.hypot(6 * 500 / (0.1 * 0.01**2), math.sqrt(3) * 1.5e7))
    # a couple between the two fillets, 15 mm apart
    close(side["stress_weld"], math.hypot(500 / 0.015 / (0.005 * 0.1), math.sqrt(3) * 1e7))
    assert side["weakest"] == "base" and side["safety"] < plane["safety"] < straight["safety"]
    both = run("lifting_lug", **p, angle_in=40, angle_out=20)
    ci, si, co, so = (f(math.radians(x)) for x in (40, 20) for f in (math.cos, math.sin))
    n, along, across = 1e4 * ci * co, 1e4 * si * co, 1e4 * so
    sigma = n / 0.001 + 6 * along * 0.05 / 1e-4 + 6 * across * 0.05 / 1e-5
    close(both["stress_base"], math.sqrt(sigma**2 + 3 * (1500 * math.hypot(along, across)) ** 2))
    close(both["safety"], 3.6e8 / max(both["stress_base"], both["stress_weld"]))


@pytest.mark.parametrize(
    ("change", "words"),
    [
        ({"hole": 0.1}, "does not fit"),
        ({"edge": 0.012}, "does not fit"),
        ({"pin": 0.03}, "pin is larger"),
        ({"Rm": 360}, '"MPa"'),
        ({"angle_in": 30}, "give height"),
        ({"height": 0.05, "angle_in": 95}, "0 (straight"),
        ({"t": 12}, '"mm"'),
    ],
)
def test_wrong_lugs(change: dict, words: str) -> None:
    p = {
        "F": 5e3,
        "t": 0.012,
        "width": 0.08,
        "hole": 0.025,
        "edge": 0.035,
        "pin": 0.02,
        "Rm": 3.6e8,
    }
    assert words in bad("lifting_lug", **p | change)


def test_bend_by_summing_the_pressure_on_its_wall() -> None:
    """Pressure on every piece of a toroidal wall: the resultant is 2 p A sin(angle / 2)."""
    p, r, big = 7e6, 0.0095, 0.28
    total = 0.0
    n, m = 400, 400
    for i in range(n):
        theta = -math.pi / 4 + (i + 0.5) * math.pi / 2 / n
        for j in range(m):
            alpha = (j + 0.5) * 2 * math.pi / m
            piece = r * 2 * math.pi / m * (big + r * math.cos(alpha)) * math.pi / 2 / n
            total += p * piece * math.cos(alpha) * math.cos(theta)
    out = run("bend_thrust", p=p, D=2 * r, angle_deg=90)
    close(out["force"], total, 1e-4)
    close(out["end_force"], p * math.pi * r * r)
    close(math.hypot(out["along_first"], out["across_first"]), out["force"])
    flow = run("bend_thrust", p=p, D=0.05, angle_deg=60, Q=0.01, rho=1000)
    area = math.pi * 0.025**2
    close(flow["from_flow"], 1000 * 1e-4 / area)
    close(flow["force"], p * area + 1000 * 1e-4 / area)
    assert "up to 180" in bad("bend_thrust", p=p, D=0.05, angle_deg=200)


def test_wound_strip_against_the_length_of_its_spiral() -> None:
    r = run("wound_roll", core=0.1, thickness=0.02, turns=5)
    close(r["outer"], 0.3)
    n = 20000
    length = 0.0
    for i in range(n):
        turn = (i + 0.5) / n * 5
        radius = 0.05 + 0.02 * turn
        length += math.hypot(radius, 0.02 / (2 * math.pi)) * 2 * math.pi * 5 / n
    close(r["length"], length, 1e-3)
    close(run("wound_roll", core=0.1, thickness=0.02, outer=0.3)["length"], r["length"])
    back = run("wound_roll", core=0.1, thickness=0.02, length=r["length"])
    close(back["turns"], 5)
    assert run("wound_roll", thickness=0.003, turns=10)["outer"] == pytest.approx(0.06)
    assert "larger than the core" in bad("wound_roll", core=0.1, thickness=0.02, outer=0.1)
    assert "one of turns" in bad("wound_roll", thickness=0.02)


def test_projects_of_the_workshop() -> None:
    def project(key: str, **values: Any) -> dict[str, dict[str, Any]]:
        params = {"id": key, "values": values, "use_examples": "yes"}
        out = ok("eng_calc", operation="project_run", params=params)
        return {s["name"]: s["result"] for s in out["steps"]}

    r = project("shaft_hole_fit", size=50, hole="H8", shaft="f7", mean=49.96, sigma=0.003)
    close(r["lo"]["float"], 49.950)
    close(r["hi"]["float"], 49.975)
    r = project("tapped_hole", size="M12", length=0.012, Rm_part=1.5e8)
    assert r["strip"]["weakest"] == "teeth of the hole"
    close(r["hole"]["drill"], 0.01025)


# Rows of a public table of ISO 286-2 (simplybearings.co.uk), from 3 to 400 mm; one misprint of the page (K6, 6-10 mm: 2, -6) is
# corrected with its own IT6 of 9.
PUBLISHED = {
    "k5": [
        [6, 1],
        [7, 1],
        [9, 1],
        [11, 2],
        [13, 2],
        [15, 2],
        [18, 3],
        [21, 3],
        [24, 4],
        [27, 4],
        [29, 4],
    ],
    "m5": [
        [9, 4],
        [12, 6],
        [15, 7],
        [17, 8],
        [20, 9],
        [24, 11],
        [28, 13],
        [33, 15],
        [37, 17],
        [43, 20],
        [46, 21],
    ],
    "J6": [
        [5, -3],
        [5, -4],
        [6, -5],
        [8, -5],
        [10, -6],
        [13, -6],
        [16, -6],
        [18, -7],
        [22, -7],
        [25, -7],
        [29, -7],
    ],
    "J7": [
        [6, -6],
        [8, -7],
        [10, -8],
        [12, -9],
        [14, -11],
        [18, -12],
        [22, -13],
        [26, -14],
        [30, -16],
        [36, -16],
        [39, -18],
    ],
    "J8": [
        [10, -8],
        [12, -10],
        [15, -12],
        [20, -13],
        [24, -15],
        [28, -18],
        [34, -20],
        [41, -22],
        [47, -25],
        [55, -26],
        [60, -29],
    ],
    "K6": [
        [2, -6],
        [2, -7],
        [2, -9],
        [2, -11],
        [3, -13],
        [4, -15],
        [4, -18],
        [4, -21],
        [5, -24],
        [5, -27],
        [7, -29],
    ],
    "K8": [
        [5, -13],
        [6, -16],
        [8, -19],
        [10, -23],
        [12, -27],
        [14, -32],
        [16, -38],
        [20, -43],
        [22, -50],
        [25, -56],
        [28, -61],
    ],
    "M8": [
        [2, -16],
        [1, -21],
        [2, -25],
        [4, -29],
        [5, -34],
        [5, -41],
        [6, -48],
        [8, -55],
        [9, -63],
        [9, -72],
        [11, -78],
    ],
    "N8": [
        [-2, -20],
        [-3, -25],
        [-3, -30],
        [-3, -36],
        [-3, -42],
        [-4, -50],
        [-4, -58],
        [-4, -67],
        [-5, -77],
        [-5, -86],
        [-5, -94],
    ],
    "P6": [
        [-9, -17],
        [-12, -21],
        [-15, -26],
        [-18, -31],
        [-21, -37],
        [-26, -45],
        [-30, -52],
        [-36, -61],
        [-41, -70],
        [-47, -79],
        [-51, -87],
    ],
}


@pytest.mark.parametrize("zone", sorted(PUBLISHED))
def test_rows_of_a_public_table(zone: str) -> None:
    key = "hole" if zone[0].isupper() else "shaft"
    ends = (6, 10, 18, 30, 50, 80, 120, 180, 250, 315, 400)
    for size, (upper, lower) in zip(ends, PUBLISHED[zone], strict=True):
        r = run("iso_fit", size=size, **{key: zone})
        got = [r[f"{key}_upper"] * 1e6, r[f"{key}_lower"] * 1e6]
        assert got == pytest.approx([upper, lower], abs=1e-6), size


def test_default_values_and_flow_of_a_bend() -> None:
    p: dict[str, Any] = {"D": 0.1, "d": 0.03, "stroke": 0.2, "p_out": 5e7, "volume": 1e-3}
    same = {"air": 0.01, "bulk_modulus": 1.5e9, "efficiency": 0.95}
    assert run("pressure_intensifier", **p) == run("pressure_intensifier", **p, **same)
    r = run("bend_thrust", p=1e6, D=0.05, angle_deg=90, Q=0.01)
    close(r["from_flow"], 2 * 870 * 1e-4 / (math.pi * 0.025**2) * math.sin(math.pi / 4))
    close(r["along_first"], r["end_force"] + 870 * 1e-4 / (math.pi * 0.025**2))
    close(run("port_select", Q=1e-3, v_max=5, kinds="G")["ports"][0]["bore"], 0.0185)
    assert run("iso_fit", size=30, shaft="k8")["shaft_lower"] == 0
    close(run("iso_fit", size=30, shaft="k4")["shaft_lower"], 2e-6)
    close(run("blind_hole", size="M8")["major"], 0.008)
    close(run("blind_hole", size="M8")["pitch"], 0.00125)
    lug = {"F": 1e3, "t": 0.01, "width": 0.1, "hole": 0.02, "edge": 0.05, "pin": 0.02, "Rm": 3.6e8}
    lug |= {"height": 0.04, "weld": 0.004}
    r = run("lifting_lug", **lug, angle_out=30)
    n, side = 1e3 * math.cos(math.pi / 6), 500.0
    normal = n / 8e-4 + side * 0.04 / (0.014 * 4e-4)
    close(r["stress_weld"], math.sqrt(normal**2 + 3 * (side / 8e-4) ** 2))


def test_a_whole_power_unit() -> None:
    pumps = [
        {"name": "main", "flow": [100, "L/min"], "p": [180, "bar"]},
        {
            "name": "aux",
            "flow": [20, "L/min"],
            "p": [60, "bar"],
            "kind": "fixed",
            "efficiency": 0.8,
        },
    ]
    p: dict[str, Any] = {
        "pumps": pumps,
        "tank": [1, 1.2, 0.9],
        "level": 0.7,
        "ambient": 25,
        "oil_temperature": 55,
        "swing": [100, "L"],
        "start": 5,
        "end": 20,
        "time": [4, "h"],
        "element_diameter": [50, "mm"],
        "element_length": [500, "mm"],
    }
    r = run("power_unit", **p)
    close(r["suction_flow"], 120 * LPM)
    close(r["oil_volume"], 0.72)
    close(r["oil_least"], 0.6)
    close(r["tank_volume"], 0.72 / 0.87)
    close(r["oil_with_rods_out"], 0.62)
    main, aux = 100 * LPM * 180 * BAR / 0.87, 20 * LPM * 60 * BAR / 0.8
    close(r["pumps"][0]["power"], main)
    close(r["power"], main + aux)
    close(r["heat"], 0.35 * main + 0.5 * aux)
    wet = 2 * 0.7 * 2.1 + 1.08
    close(r["surface"], wet)
    close(r["heat_from_tank"], 12 * wet * 30)
    close(r["cooler"], r["heat"] - r["heat_from_tank"])
    close(r["pumps"][0]["suction_bore"], math.sqrt(4 * 100 * LPM / (math.pi * 0.7)))
    assert r["pumps"][0]["suction_pipe"] == "2 1/2"  # 55.1 mm: the 2 inch has 52.5
    close(r["pumps"][1]["pressure_bore"], math.sqrt(4 * 20 * LPM / (math.pi * 5)))
    close(r["return_bore"], math.sqrt(4 * 120 * LPM / (math.pi * 2.5)))
    # the heaters: the same as oil_heating with the air as cold as the oil
    same = run(
        "oil_heating", volume=0.72, surface=wet, k=12, ambient=5, start=5, end=20, time=[4, "h"]
    )
    close(r["heater_power"], same["power_needed"], 1e-6)
    close(r["heater_per_m3"], r["heater_power"] / 0.72)
    assert r["elements"] == math.ceil(r["heater_power"] / (7000 * math.pi * 0.025))
    close(r["element_power"], r["heater_power"] / r["elements"])


def test_rules_of_the_power_unit() -> None:
    pump = [{"flow": [100, "L/min"], "p": [100, "bar"]}]
    r = run("power_unit", pumps=pump)
    assert r["estimated_surface"] is True and r["pumps"][0]["name"] == "pump 1"
    side = 0.4 ** (1 / 3)
    close(r["surface"], 2 * side * 2.5 * side + 1.5 * side**2)
    close(r["heat_from_tank"], 12 * r["surface"] * 20)
    ten = run("power_unit", pumps=pump, times_flow=10)
    close(ten["oil_volume"], 1.0)
    assert "goes round" in warned("power_unit", pumps=pump, times_flow=2.5)
    assert "goes round" not in warned("power_unit", pumps=pump)
    assert "suction stays" in warned("power_unit", pumps=pump, swing=[310, "L"])
    assert "suction stays" not in warned("power_unit", pumps=pump, swing=[290, "L"])
    cold = run("power_unit", pumps=pump, ambient=60)
    assert cold["heat_from_tank"] == 0 and cold["cooler"] == cold["heat"]
    small = run("power_unit", pumps=[{"flow": [100, "L/min"], "p": [2, "bar"]}])
    assert small["cooler"] == 0
    assert "end must be above" in bad("power_unit", pumps=pump, start=20, end=10, time=3600)
    assert "these keys" in bad("power_unit", pumps=[{"flow": 1e-3, "p": 1e7, "x": 1}])


def test_hydraulic_motor_and_hand_pump() -> None:
    r = run("hydraulic_motor", V=[100, "cm3"], Q=[60, "L/min"], p=[200, "bar"])
    close(r["rpm"], 570)
    close(r["torque"], 2e7 * 1e-4 / (2 * math.pi) * 0.9)
    close(r["power"], 60 * LPM * 2e7 * 0.95 * 0.9)
    back = run("hydraulic_motor", V=[100, "cm3"], n=[570, "rpm"])
    close(back["Q"], 60 * LPM)
    own = run(
        "hydraulic_motor", V=1e-4, Q=1e-3, p=1e7, volumetric_efficiency=1, mechanical_efficiency=1
    )
    close(own["power"], 1e4)
    assert "Give Q" in bad("hydraulic_motor", V=1e-4)
    assert '"cm3"' in bad("hydraulic_motor", V=100, Q=1e-3)
    r = run("hand_pump", volume=[1.05, "L"], displacement=[10, "cm3"], p=[100, "bar"])
    assert r["strokes"] == 105
    close(r["time"], 105)
    close(r["flow"], 1e-5)
    close(r["work"], 100)
    close(run("hand_pump", volume=1e-3, displacement=1e-5, strokes_per_minute=30)["time"], 200)
    assert '"cm3"' in bad("hand_pump", volume=1e-3, displacement=10)


def test_suction_pipe_is_the_smallest_that_is_wide_enough() -> None:
    """Schedule 40: the 2 inch has a bore of 52.5 mm, the 1 1/2 inch 40.9 mm."""
    for flow, size in ((82, "2"), (90, "2"), (92, "2 1/2"), (54, "1 1/2"), (57, "2")):
        r = run("power_unit", pumps=[{"flow": [flow, "L/min"], "p": [100, "bar"]}])
        assert r["pumps"][0]["suction_pipe"] == size, flow
