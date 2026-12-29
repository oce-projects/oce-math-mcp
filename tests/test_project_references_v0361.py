"""Guided projects against published worked examples (0.36.1): the whole chain, not one formula at a time.

Every case gives the inputs of the example and the numbers printed in it; the tolerance covers its rounding.
"""

from __future__ import annotations

import math
from typing import Any

import pytest

from oce_math_mcp.tools.eng_project import projects
from tests.conftest import ok

INCH, LBF, HP = 0.0254, 4.4482216, 745.69987


def run(project: str, /, **values: Any) -> dict[str, dict[str, Any]]:
    given = {i["name"]: i["example"] for i in projects()[project]["inputs"]} | values
    out = ok("eng_calc", operation="project_run", params={"id": project, "values": given})
    return {s["name"]: s["result"] for s in out["steps"]}


def close(value: float, expected: float, rel: float = 0.005) -> None:
    assert value == pytest.approx(expected, rel=rel, abs=0)


def test_footing_of_mosley_bungey_hulse() -> None:
    """Reinforced Concrete Design to Eurocode 2, p. 300: 1000 and 350 kN, column 400 mm, base 2.8 m."""
    r = run(
        "footing", dead=1e6, live=3.5e5, moment=0, side=2.8, column=0.4, d=0.52, f_ck=3e7, phi=35
    )
    close(r["loads"]["ultimate_max"], 1875e3)
    close(r["pressure"]["max_pressure"], 239e3)
    close(r["arm"]["float"], 482e3)
    close(r["punch_force"]["float"], 626e3)
    close(r["perimeter"]["float"], 8.134)
    # The book: 455 kN of shear at d from the face.
    v = r["v_min"]["float"]
    close(v, 582e3 / (2.8 * 0.52), 0.015)  # its capacity of 582 kN
    close(v, 0.035 * (1 + math.sqrt(200 / 520)) ** 1.5 * math.sqrt(30) * 1e6, 1e-9)
    thin = run("footing", d=0.15)["v_min"]["float"]  # the factor of the depth stops at 2
    close(thin, 0.035 * 2**1.5 * math.sqrt(25) * 1e6, 1e-9)
    close(r["one_way"]["float"] * v * 2.8 * 0.52, 455e3)
    close(r["punch_far"]["float"] * v * 8.134 * 0.52, 626e3)
    # Nearer the column: the load outside d, against twice the strength.
    inside = 0.4**2 + 4 * 0.4 * 0.52 + math.pi * 0.52**2
    near = 1875e3 / 2.8**2 * (2.8**2 - inside)
    close(r["punch_near"]["float"], near / ((1.6 + 2 * math.pi * 0.52) * 0.52 * 2 * v), 1e-6)


def test_timber_floor_of_swedish_wood() -> None:
    """Design of timber structures, volume 3, example 7.2: 45 x 220 mm C18 joists and 18 mm OSB."""
    r = run(
        "timber_floor",
        span=3.7,
        spacing=0.4,
        dead=35 * 9.81,
        b=0.045,
        h=0.22,
        width=4.4,
        deck_t=0.018,
        deck_E=4.93e9,
        f_mk=1.8e7,
        E=9e9,
    )
    close(r["f1"]["float"], 18.4)
    close(r["beta"]["float"], 0.051, 0.01)
    close(r["w1"]["float"], 1.6, 0.02)
    # The page writes 9900 for the modulus of 9000 in this formula only.
    close(r["modes"]["float"], 7.5 / 1.1**0.25, 0.01)
    close(r["v"]["float"], 0.025, 0.03)
    close(r["v_max"]["float"], 0.023, 0.02)
    assert r["v"]["float"] > r["v_max"]["float"]  # the example says: not acceptable


def test_timber_supports() -> None:
    """RoyMech, joists of 3.4 m, supports of 63 x 100 mm: 7.181 kN with 1.3 for the permanent load, 1.35 here."""
    r = run("timber_floor", span=3.4, spacing=0.6, dead=400, live=2000, b=0.063, h=0.2, bearing=0.1)
    load = 7181 + 0.05 * 400 * 0.6 * 3.4
    close(r["design"]["float"] * 3.4, load)
    close(r["support"]["float"], load / 2 / (0.063 * 0.1) / (0.8 * 2.5e6 / 1.3))


@pytest.mark.parametrize(("first", "second"), [(4, 5), (6, 4), (4, 6)])
def test_beam_shear_follows_the_longer_span(first: float, second: float) -> None:
    """0.36.0 used 0.625 q L of the second span only: with 6 and 4 m the shear was 30 % too low."""
    r = run("concrete_beam", span_1=first, span_2=second)
    q = r["loads"]["ultimate_max"]
    support = q * (first**3 + second**3) / (8 * (first + second))  # three moments
    close(r["top"]["float"], support, 1e-9)
    long = max(first, second)
    close(r["shear"]["float"], q * long / 2 + support / long, 1e-9)
    # One span only: the largest moment of a span with q on it and the least load on the other.
    g = r["loads"]["ultimate_min"]
    spans = []
    for a, b in ((first, second), (second, first)):
        m = (q * a**3 + g * b**3) / (8 * (a + b))
        reaction = q * a / 2 - m / a
        spans.append(reaction**2 / (2 * q))
    close(r["bottom"]["float"], max(spans), 1e-9)


def test_stirrups_of_the_concrete_centre() -> None:
    """Asw/s = V/(978 d) for 500 MPa steel; strut limit 3.64 MPa for C30, with cot of 2.5."""
    r = run("concrete_beam", f_ck=3e7, f_yk=5e8, live=60000)
    v = r["shear"]["float"]
    close(r["stirrups"]["float"], v / (978 * 450) * 1000, 0.001)
    close(r["strut"]["float"], v / (300 * 0.9 * 450) / 3.64, 0.001)
    # With little load the least quantity rules: 0.08 sqrt(f_ck)/f_yk b.
    low = run("concrete_beam", f_ck=3e7, f_yk=5e8, dead=100, live=100)
    close(low["stirrups"]["float"], 0.08 * math.sqrt(30) / 500 * 300 * 1000, 1e-6)


def test_gearbox_of_shigley() -> None:
    """Mechanical Engineering Design, chapter 18: 20 hp, 1750 rpm, 16/72 twice, 6 teeth per inch."""
    r = run(
        "two_stage_gearbox",
        power=20 * HP,
        n1=[1750, "rpm"],
        m1=INCH / 6,
        m2=INCH / 6,
        z1=16,
        z2=72,
        z3=16,
        z4=72,
        b1=1.5 * INCH,
        b2=2 * INCH,
        x1=2 * INCH,
        x2=7.75 * INCH,
        L=10 * INCH,
        shaft=1.625 * INCH,
        key=[0.375 * INCH, 0.375 * INCH, 0.75 * INCH],
    )
    close(r["first"]["Ft"] / LBF, 540)
    close(r["second"]["Ft"] / LBF, 2431)
    close(r["first"]["n2_rpm"], 388.9)
    close(r["second"]["n2_rpm"], 86.42)
    close(r["second"]["T1"] / LBF / INCH, 3240)
    close(r["supports"]["reaction_a"] / LBF, 375)
    close(r["supports"]["reaction_b"] / LBF, 1918)
    assert r["worst"]["float"] == r["supports"]["reaction_b"]


def test_inertia_of_the_ess_exercise() -> None:
    """European Spallation Source: 190 kg, lead 2 mm, screw of 3 kg and radius 25 mm, small stepper."""
    length = 3 / (7850 * math.pi * 0.025**2)
    r = run("diy_cnc_router", mass=190, lead=0.002, root=0.05, length=length, J_motor=1.8e-6)
    close(r["j_screw"]["float"], 9.4e-4)
    close(r["j_table"]["float"], 1.93e-5)
    close(r["ratio"]["float"], 531, 0.01)


def test_steps_follow_the_lead() -> None:
    """The lead was fixed at 5 mm whatever the input."""
    five, ten = (run("diy_cnc_router", lead=x)["steps"] for x in (0.005, 0.01))
    key = next(k for k in five if "steps" in k)
    close(five[key], 2 * ten[key], 1e-9)


def test_conveyor_of_forbo() -> None:
    """Calculation methods, goods sorting system: 1200 kg, belt 157.5 kg, rollers 570 kg, 0.8 m/s."""
    r = run("conveyor", load=1200, belt=157.5, rollers=570, speed=0.8, drum=0.2, slope=0)
    close(r["pull"]["float"], 4340)
    close(r["tight"]["float"], 6960)
    close(r["on_drum"]["float"], 9570)
    close(r["drive"]["float"], 4400, 0.02)
    close(r["half"]["float"], 9570 / 2)
    slope = run("conveyor", load=1200, belt=157.5, rollers=570, speed=0.8, drum=0.2, slope=0.1)
    close(slope["pull"]["float"] - r["pull"]["float"], 1200 * 9.81 * 0.1, 1e-6)
    close(r["inertia"]["float"], (1200 + 157.5 + 570) * 0.01, 1e-9)


def test_off_grid_system_of_baton_rouge() -> None:
    """CED Engineering R08-002, annexure 3: 7463 Wh a day, 7 days, 2721 Ah at 24 V, 54 modules."""
    loads = [[150, 2], [500, 5], [135, 8], [1500, 0.86], [200, 4], [1500, 0.25]]
    r = run(
        "camper_power",
        use=[[w / 0.85, h] for w, h in loads],
        depth=0.8,
        autonomy=7,
        sun=3.8,
        V=24,
    )
    close(r["day"]["total"], 7463)
    close(r["need_ah"]["float"], 2721)
    close(r["panels"]["float"] / 47.7, 53.8)


def test_centre_of_pressure_of_the_miniemagg() -> None:
    """R. Culp, spreadsheet of the Barrowman equations: 24.7679 cm from the tip, fins 5.49166."""
    r = run(
        "model_rocket",
        d=0.0554,
        nose=0.125,
        fins=3,
        root=0.10,
        tip=0,
        fin_span=0.0525,
        sweep=0.09,
        fin_x=0.27,
        balance=0.1923,
    )
    close(r["cn_fins"]["float"], 5.49165710639744, 0.007)  # its mid-chord line is 6.5, not 6.6
    close(r["x_fins"]["float"], 0.316666666666667, 1e-9)
    close(r["pressure"]["float"], 0.247678814447431, 0.002)
    close(r["margin"]["float"], 1.0, 0.01)


def test_root_of_the_wing_by_integration() -> None:
    """Elliptical lift summed strip by strip; 0.36.0 gave half of this moment."""
    r = run("glider_wing", mass=350, span=15, load=5.3)
    half, n = 7.5, 20000
    ys = [(k + 0.5) * half / n for k in range(n)]
    lift = [math.sqrt(1 - (y / half) ** 2) for y in ys]
    moment = sum(a * y for a, y in zip(lift, ys, strict=True)) / sum(lift)
    close(r["root"]["float"], 5.3 * 350 * 9.80665 / 2 * moment, 1e-5)


def test_the_tank_has_its_own_size() -> None:
    """The capacity was fixed at 15 m3 whatever the diameter."""
    r = run("tank_level", D=4, tall=3)
    close(r["size"]["float"], 12 * math.pi, 1e-9)


def test_arm_follows_the_lengths_of_the_links() -> None:
    r = run("two_axis_arm", l1=0.6, l2=0.4, m1=3, m2=2)
    close(r["hold"]["torques"][0], 9.80665 * (3 * 0.3 + 2 * 0.8), 0.001)
    close(r["j"]["float"], 3 * 0.6**2 / 3 + 2 * (0.8**2 + 0.4**2 / 12), 1e-9)


def test_wall_with_blocked_drains() -> None:
    r = run("retaining_wall")
    ka, g = 1 / 3, 9810
    push = ka * ((20000 - g) * 9 / 2 + 5000 * 3) + g * 9 / 2
    close(r["water"]["total_force"], push, 0.001)
    close(r["slide_wet"]["float"], 0.55 * 80000 / push, 0.001)
    arm = (ka * ((20000 - g) * 9 / 2 * 1 + 5000 * 3 * 1.5) + g * 9 / 2) / push
    close(r["turn_wet"]["float"], 80000 * 1.2 / (push * arm), 0.001)


def test_well_with_drawdown_and_pressure() -> None:
    r = run("well_pump", level=18, drawdown=4, rise=8, tap=98100)
    close(r["lift"]["float"], 40, 1e-9)


def test_post_of_the_frame() -> None:
    r = run("portal_frame")
    f, post = r["frame"], r["post"]
    n = max(abs(f["axial"][0][0]), abs(f["axial"][2][0]))
    m = max(f["moment_max"][0], f["moment_max"][2])
    want = n / post["N_b_Rd"] + m / (3.89e-4 * 2.75e8 / 1.05) / (1 - n / post["N_cr"])
    close(r["both"]["float"], want, 1e-9)
    close(r["beam"]["float"], f["moment_max"][1] / (3.89e-4 * 2.75e8 / 1.05), 1e-9)


def test_rod_of_the_press() -> None:
    r = run("hydraulic_press", rod=0.03, stroke=0.5)
    inertia = math.pi * 0.03**4 / 64
    close(r["rod"]["N_cr"], math.pi**2 * 2.1e11 * inertia / (2 * 0.5) ** 2, 1e-6)
    assert r["rod"]["utilisation"] > 1  # it buckles


def test_heat_pump_uses_the_climate_given() -> None:
    mild, cold = (run("heat_pump_house", outside=t)["house"]["design_load"] for t in (0, -10))
    close(cold / mild, 30 / 20, 1e-9)


def test_guide_shows_fixed_values_formulas_and_sources() -> None:
    guide = ok("eng_calc", operation="project_guide", params={"id": "footing"})
    steps = {s["name"]: s for s in guide["steps"]}
    assert steps["steel"]["fixed"] == {"f_yk": 4.5e8}
    assert steps["m_design"]["formula"] == "1.5*M"
    assert steps["m_design"]["variables"] == {"M": "$in.moment"}
    assert "fixed" not in steps["m_design"]
    assert guide["checked_against"][0]["url"].startswith("https://")
    plain = ok("eng_calc", operation="project_guide", params={"id": "winch"})
    assert "checked_against" not in plain


def test_place_of_the_push_on_a_trapezoidal_fin() -> None:
    """The quarter chord of every strip, weighted with its chord: an integral, not the formula."""
    root, tip, span, sweep, front, d = 0.08, 0.045, 0.06, 0.05, 0.4, 0.05
    r = run(
        "model_rocket", root=root, tip=tip, fin_span=span, sweep=sweep, fin_x=front, d=d, fins=4
    )
    n = 4000
    area = moment = 0.0
    for k in range(n):
        y = (k + 0.5) / n
        chord = root + (tip - root) * y
        area += chord
        moment += chord * (front + sweep * y + chord / 4)
    close(r["x_fins"]["float"], moment / area, 1e-6)
    middle = math.hypot(span, sweep + tip / 2 - root / 2)
    slope = 16 * (span / d) ** 2 / (1 + math.sqrt(1 + (2 * middle / (root + tip)) ** 2))
    close(r["cn_fins"]["float"], slope * (1 + (d / 2) / (span + d / 2)), 1e-9)


def test_boards_much_stiffer_than_the_joists() -> None:
    """Second branch of the load sharing (beta over 0.3) and a floor that never vibrates below 40 Hz."""
    r = run("timber_floor", deck_t=0.012, spacing=1.0, span=3)
    beta = r["beta"]["float"]
    assert beta > 0.3
    share = -4.7 * 0.09 + 2.9 * 0.3 + 0.4 + 0.2 * (beta - 0.3)
    close(r["w1"]["float"], share * 1e6 * 27 / (48 * 1.1e10 * 0.12 * 0.24**3 / 12), 1e-9)
    stiff = run("timber_floor", span=1.5, dead=300, h=0.3)
    assert stiff["f1"]["float"] > 40 and stiff["modes"]["float"] == 0
    close(stiff["v"]["float"], 1.6 / (300 / 9.81 * 4 * 1.5 + 200), 1e-9)


def test_the_plain_formulas_by_hand() -> None:
    """Every other formula of the corrected projects, written again here with values of its own."""
    g, pi = 9.81, math.pi
    r = run("timber_floor", spacing=0.5, dead=1000, live=2500)
    close(r["service"]["float"], 3500 * 0.5, 1e-9)
    r = run("portal_frame", wind=7000)
    close(r["side"]["float"], 10500, 1e-9)
    r = run("hydraulic_press", force=1e5, p=2e7, stroke=0.3, time=6, rod=0.04, width=1.0)
    close(r["bore"]["float"] ** 2 * pi / 4 * 2e7, 1e5, 1e-9)
    close(r["flow"]["float"], 1e5 / 2e7 * 0.05, 1e-9)
    close(r["section"]["float"], pi * 0.02**2, 1e-9)
    close(r["motor"]["float"], 1e5 * 0.05 / 0.85, 1e-9)
    close(r["mid"]["float"], 0.5, 1e-9)
    close(r["stress"]["float"], r["frame"]["moment_max"][1] / 2e-4 / 1e6, 1e-9)
    r = run("well_pump", Q=0.0008)
    loss = 1.1 * r["pipe"]["h_friction"]
    close(r["head"]["float"], 30 + loss, 1e-9)
    close(r["k"]["float"], loss / 0.0008**2, 1e-9)
    r = run("diy_cnc_router", mass=40, force=300, lead=0.01, speed=0.2, acc=0.8, length=0.6)
    close(r["push"]["float"], 300 + 40 * 0.8 + 40 * g * 0.01, 1e-9)
    close(r["n"]["float"], 1200, 1e-9)
    close(r["w"]["float"], 40 * pi, 1e-9)
    close(r["ta"]["float"], 0.25, 1e-9)
    close(r["on_guide"]["float"], 300 + 40 * g, 1e-9)
    close(r["ks"]["float"], 2.1e11 * pi * (0.0135 / 2) ** 2 / 0.6, 1e-9)
    close(r["mm"]["float"], 10, 1e-9)
    r = run("two_axis_arm", l1=0.6, l2=0.4, m1=3, m2=2, angle=60, time=2)
    close(r["i1"]["float"], 0.09, 1e-9)
    close(r["i2"]["float"], 2 * 0.16 / 12, 1e-9)
    close(r["w"]["float"], pi / 3, 1e-9)
    close(r["half"]["float"], 1, 1e-9)
    r = run("tank_level", D=3)
    close(r["v"]["float"], pi * 1.5**2 * r["read"]["value"], 1e-9)
    r = run("conveyor", drum=0.16, speed=0.6, belt=300)
    pull = g * (0.33 * (200 + 150) + 0.033 * (150 + 20) + 200 * 0.05)
    close(r["pull"]["float"], pull, 1e-9)
    close(r["torque"]["float"], pull * 0.08, 1e-9)
    close(r["w"]["float"], 7.5, 1e-9)
    r = run("glider_wing", load=4)
    close(r["stress"]["float"], r["root"]["float"] / 1.2e-4 / 1e6, 1e-9)
    close(r["va"]["float"], 2 * r["polar"]["stall_speed"], 1e-9)
    r = run("model_rocket", dry=0.2, descent=4)
    drag = 0.5 * 1.225 * 16 * 1.5 * pi / 4 * r["para"]["float"] ** 2
    close(drag, 0.2 * g, 1e-9)
    close(r["drift"]["float"], r["flight"]["apogee"] / 4 * 5, 1e-9)
    r = run("camper_power")
    close(r["left"]["float"], r["make"]["energy_kwh"] * 1000 - r["day"]["total"], 1e-9)
