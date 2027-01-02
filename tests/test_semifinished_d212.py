"""Semi-finished products and parts by standard (D212), compared with geometry and with public tables."""

from __future__ import annotations

import json
import math
from itertools import pairwise
from typing import Any

import pytest

from oce_math_mcp.tools import eng_semifinished as sf
from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v070.json").read_text(encoding="utf-8"))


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
        r = full(op, **p)
        assert r["formatted"] and r["formula_used"] and r["warnings"]
        assert r["result"].get("ok", True) is True, r["formatted"]


def test_stock_weight_by_shape() -> None:
    k = dict(length=2, density=1000)
    for shape, sizes, area in (
        ("round", {"d": 0.1}, math.pi * 0.0025), ("square", {"a": 0.1}, 0.01), ("hexagon", {"a": 0.1}, 6 * (0.1 / math.sqrt(3)) ** 2 * math.sqrt(3) / 4), ("octagon", {"a": 0.1}, 0.01 - 2 * (0.1 / (2 + math.sqrt(2))) ** 2),  # noqa: E501
        ("flat", {"b": 0.1, "t": 0.02}, 0.002), ("tube", {"D": 0.1, "t": 0.01}, math.pi / 4 * (0.01 - 0.0064)), ("square_tube", {"a": 0.1, "t": 0.01}, 0.01 - 0.0064), ("rectangular_tube", {"a": 0.1, "b": 0.06, "t": 0.01}, 0.006 - 0.08 * 0.04),  # noqa: E501
        ("angle", {"a": 0.1, "b": 0.06, "t": 0.01}, 0.001 + 0.0005), ("sheet", {"width": 1, "t": 0.003}, 0.003),
    ):  # fmt: skip
        r = run("stock_weight", shape=shape, count=3, **sizes, **k)
        assert (
            r["mass_each"] == NEAR(area * 2000)
            and r["mass"] == NEAR(area * 6000)
            and r["mass_per_metre"] == NEAR(area * 1000)
        ), shape
    for shape, sizes, volume in (
        ("disc", {"D": 0.1, "t": 0.01}, math.pi * 2.5e-5),
        ("ring", {"D": 0.1, "d": 0.06, "t": 0.01}, math.pi * 1.6e-5),
        ("ball", {"d": 0.1}, math.pi / 6e3),
    ):
        assert run("stock_weight", shape=shape, density=1000, **sizes)["mass"] == NEAR(
            volume * 1000
        ), shape


def test_tube_weights_against_the_public_table() -> None:
    # mass of a metre printed for EN 10220
    for d, t, kg in ((48.3, 3.2, 3.56), (60.3, 2.9, 4.11), (114.3, 3.6, 9.83), (219.1, 6.3, 33.1)):
        r = run("stock_weight", shape="tube", D=mm(d), t=mm(t), length=1)
        assert r["mass"] == NEAR(kg, rel=3e-3) and r["density"] == 7850
        assert t / 1e3 in run("part_size", standard="EN 10220", size=f"{d:g}")["walls"]


def test_stock_weight_cutting() -> None:
    r = run(
        "stock_weight", shape="round", d=mm(20), length=1.2, count=14, bar_length=6, density=8000
    )
    assert (
        r["pieces_per_bar"] == 4
        and r["bars"] == 4
        and r["left_over"] == NEAR(6 - 4.8 - 0.009)
        and r["used_share"] == NEAR(14 * 1.2 / 24)
        and r["mass_to_buy"] == NEAR(24 * math.pi * 1e-4 * 8000)
    )
    exact = dict(shape="round", d=mm(20), length=1.5, count=4, bar_length=6, density=8000)
    assert (
        run("stock_weight", **exact)["pieces_per_bar"] == 3
        and run("stock_weight", kerf=mm(1e-6), **exact)["pieces_per_bar"] == 3
        and run("stock_weight", **{**exact, "bar_length": 6.009})["pieces_per_bar"] == 4
    )
    assert run("stock_weight", clamp=mm(50), **{**exact, "bar_length": 6.05})["pieces_per_bar"] == 3
    assert run("stock_weight", price=2, **exact)["cost"] == NEAR(
        2 * run("stock_weight", **exact)["mass_to_buy"]
    ) and run("stock_weight", shape="ball", d=0.1, density=1000, price=3)["cost"] == NEAR(
        math.pi / 2
    )
    assert (
        run("stock_weight", shape="ball", d=0.1, material="Copper")["density"] == 8920
        and run("stock_weight", shape="ball", d=0.1, material="stainless steel")["density"] == 7900
        and run("stock_weight", shape="ball", d=0.1, material="POM-C")["density"]
        == NEAR(1410, abs=10)
    )
    for p, word in (
        (dict(shape="round", d=1, t=1, length=1), "does not count"), (dict(shape="tube", D=0.1, t=0.05, length=1), "too thick"), (dict(shape="ring", D=1, d=1, t=1), "smaller than D"), (dict(shape="disc", D=1, t=1, length=1), "length does not count"),  # noqa: E501
        (dict(shape="round", d=1, length=7, bar_length=6), "longer than the bar"), (dict(shape="disc", D=1, t=1, bar_length=6), "cut from a length"), (dict(shape="round", d=1, length=1, kerf=0.1), "with bar_length"), (dict(shape="round", d=1, length=1, material="kryptonite"), "give density"), (dict(shape="round", d=1, length=1, material="steel", density=1), "material or density"),  # noqa: E501
    ):  # fmt: skip
        assert word in bad("stock_weight", **p), p


def test_involute_spline() -> None:
    s = run("involute_spline", reference_d=mm(30), module=mm(1.25), teeth=22)
    # W 30 x 1.25 x 30 x 22 of the makers: 29.75 outside, 27.25 root, bore of the hub 27.5
    assert [s[k] * 1e3 for k in ("shaft_outside", "shaft_root", "hub_inside", "hub_root")] == NEAR(
        [29.75, 27.25, 27.5, 30]
    ) and s["profile_shift"] == NEAR(0.45)
    assert (
        s["pitch_d"] == NEAR(27.5e-3)
        and s["base_d"] == NEAR(27.5e-3 * math.cos(math.pi / 6))
        and s["tooth_thickness"]
        == NEAR((1.25 * math.pi / 2 + 1.125 * math.tan(math.pi / 6)) * 1e-3)
    )
    auto = run("involute_spline", reference_d=mm(30), module=mm(1.25))
    assert auto["teeth"] == 23 or auto["teeth"] == 22
    # the pin touches the flank: followed point by point on the involute
    for z in (22, 23):
        m, ref = 1.25, 1.25 * z + 2.5
        g = sf.spline_sizes(ref, m, z)
        base, thick = g["base_d"] / 2, g["tooth_thickness"]
        half = thick / g["pitch_d"] + math.tan(math.pi / 6) - math.pi / 6
        pin = 2.5
        roll = [i / 20000 for i in range(2000, 24000)]
        flank = [(base * math.hypot(1, t), half - (t - math.atan(t))) for t in roll]
        middle = math.pi / z

        def gap(
            r: float, flank: list[tuple[float, float]] = flank, middle: float = middle
        ) -> float:
            return min(
                math.hypot(
                    a * math.cos(f) - r * math.cos(middle), a * math.sin(f) - r * math.sin(middle)
                )
                for a, f in flank
            )

        low, high = base, ref
        for _ in range(40):
            mid = (low + high) / 2
            low, high = (mid, high) if gap(mid) < pin / 2 else (low, mid)
        want = pin + 2 * low * (1 if z % 2 == 0 else math.cos(math.pi / 2 / z))
        assert sf.over_pins(m, z, thick, pin) == NEAR(want, abs=2e-3), z
    t = run(
        "involute_spline",
        reference_d=mm(30),
        module=mm(1.25),
        teeth=22,
        T=200,
        length=mm(25),
        p_allowed=[30, "MPa"],
    )
    assert (
        t["pressure"] == NEAR(2 * 200 / (28.625e-3 * 1.125e-3 * 22 * 0.025 * 0.75)) and not t["ok"]
    )
    assert (
        "not in the series"
        in str(full("involute_spline", reference_d=mm(30), module=mm(1.3))["warnings"])
        and "teeth are" in bad("involute_spline", reference_d=mm(30), module=mm(1.25), teeth=18)
        and "too small"
        in bad("involute_spline", reference_d=mm(30), module=mm(1.25), teeth=22, pin=mm(1.2))
    )


def test_spring_wire_and_rivet() -> None:
    w = run("spring_wire", grade="SH", d=mm(10))
    assert (
        w["Rm"] == NEAR(1400e6)
        and run("spring_wire", grade="SM", d=mm(1))["Rm"] == NEAR(1980e6)
        and run("spring_wire", grade="SL", d=mm(10))["Rm"] == NEAR(1060e6)
    )
    assert (
        w["shear_at_solid"] == NEAR(784e6)
        and w["mass_per_metre"] == NEAR(math.pi * 25e-6 * 7850)
        and run("spring_wire", grade="SH", d=mm(10), stress=[600, "MPa"])["ok"]
        and not run("spring_wire", grade="SH", d=mm(10), stress=[600, "MPa"], load="dynamic")["ok"]
    )
    assert "goes from" in bad("spring_wire", grade="SL", d=mm(0.5))
    r = run(
        "blind_rivet",
        d=mm(4),
        sheets=[mm(1.5), mm(2)],
        F_shear=3000,
        shear_each=1500,
        F_pull=500,
        pull_each=2000,
        grip_max=mm(5),
    )
    assert (
        r["rivets"] == math.ceil(3000 / 750 + 500 / 1000) == 5
        and r["grip"] == NEAR(3.5e-3)
        and r["body_length"] == NEAR(7.5e-3)
        and r["ok"]
        and r["pitch"] == NEAR(0.012)
        and r["edge"] == NEAR(0.008)
    )
    assert [r["hole_min"], r["hole_max"]] == NEAR([4.1e-3, 4.2e-3]) and not run(
        "blind_rivet", d=mm(4), sheets=[mm(1.5), mm(4)], grip_max=mm(5)
    )["ok"]
    thin = run(
        "blind_rivet",
        d=mm(4),
        sheets=[mm(0.5), mm(2)],
        F_shear=3000,
        shear_each=1500,
        sheet_strength=[200, "MPa"],
    )
    assert (
        thin["bearing_each"] == NEAR(1.5 * 200e6 * 4e-3 * 0.5e-3 / 2)
        and thin["rivets"] == 10
        and run("blind_rivet", d=mm(4), sheets=[mm(1), mm(1)], F_shear=3000, shear_each=1500)[
            "rivets"
        ]
        == 4
    )
    assert (
        "blind side" in str(full("blind_rivet", d=mm(4), sheets=[mm(2), mm(1)])["warnings"])
        and "sheet of its maker" in bad("blind_rivet", d=mm(4), sheets=[mm(2), mm(1)], F_pull=5)
        and "each sheet" in bad("blind_rivet", d=mm(4), sheets=[1])
    )


# size: torque (N m) and preload (kN) for A2-70 and A4-80 with friction 0.10, 0.20, 0.30, printed by a maker of vacuum flanges
_TORQUE = {
    "M4": ((1.7, 2.6, 3.0), (2.3, 3.5, 4.1), (2.97, 2.40, 1.94)), "M5": ((3.4, 5.1, 6.1), (4.6, 6.9, 8.0), (4.85, 3.93, 3.19)),
    "M6": ((5.9, 8.8, 10.4), (8.0, 11.8, 13.9), (6.85, 5.54, 4.49)), "M8": ((14.5, 21.5, 25.5), (19.3, 28.7, 33.9), (12.6, 10.2, 8.25)),  # noqa: E501
}  # fmt: skip


def test_stainless_screw_against_the_table() -> None:
    for size, (two, four, load) in _TORQUE.items():
        for i, mu in enumerate((0.1, 0.2, 0.3)):
            a, b = (
                run("stainless_screw", size=size, mu=mu, **{"class": c}) for c in ("A2-70", "80")
            )
            assert (
                a["preload"] / 1e3 == NEAR(load[i], rel=0.02)
                and a["torque"] == NEAR(two[i], rel=0.06)
                and b["torque"] == NEAR(four[i], rel=0.06)
            ), (size, mu)
    s = run("stainless_screw", size="M8", F=5000)
    assert (
        s["yields_at"] == NEAR(450e6 * s["area"])
        and s["breaks_at"] == NEAR(700e6 * s["area"])
        and s["safety"] == NEAR(s["yields_at"] / 5000)
        and s["ok"]
        and s["area"] == NEAR(36.6e-6, rel=2e-3)
    )
    assert not run("stainless_screw", size="M8", F=12000)["ok"] and run(
        "stainless_screw", size="M8", use=0.45
    )["preload"] == NEAR(s["preload"] / 2)
    assert (
        "Above M24" in str(full("stainless_screw", size="M30")["warnings"])
        and "Above M24" not in str(full("stainless_screw", size="M24")["warnings"])
        and "coarse pitch" in bad("stainless_screw", size="8")
        and "50, 70" in bad("stainless_screw", size="M8", **{"class": "8.8"})
    )


def test_new_tables_of_parts() -> None:
    m = run("part_size", standard="DIN 228", size="MT3")
    assert m["large_d"] == NEAR(23.825e-3)
    for k in range(7):
        r = run("part_size", standard="Morse taper", size=f"MT{k}")
        # the cone closes: large - small = length / ratio
        assert (r["large_d"] - r["small_d"]) * r["ratio"] == NEAR(r["taper_length"], rel=3e-3), k
    a = [run("part_size", standard="ISO 216", size=f"A{k}") for k in range(11)]
    for big, small in pairwise(a):
        assert (
            small["height"] == NEAR(big["width"])
            and abs(small["width"] - big["height"] / 2) <= 5.1e-4
        )
    assert run("part_size", standard="DIN 71412", size="C-M8x1")[
        "form"
    ] == "bent 90 degrees" and run("part_size", standard="DIN 950", size="160")["bores"] == NEAR(
        [0.014, 0.016]
    )
    assert (
        run("part_size", standard="ISO 14", size="8x32x38")["width"] == NEAR(6e-3)
        and run("part_size", standard="DIN 6499", size="ER32")["nut_thread"] == "M40x1.5"
        and run("part_size", standard="HSK-A", size="HSK-A63")["taper_d"] == NEAR(48.01e-3)
    )
    assert run("part_size", standard="EN 10255", size="DN15")["wall_medium"] == NEAR(2.6e-3)


def test_units_as_the_answers_write_them() -> None:
    # N*m is the unit of the answers: a model copies it in the next call
    want = run(
        "involute_spline", reference_d=mm(30), module=mm(1.25), teeth=22, T=200, length=mm(25)
    )["pressure"]
    for text in ("N*m", "N m", "N·m", "N.m", "Nm"):
        assert run(
            "involute_spline",
            reference_d=mm(30),
            module=mm(1.25),
            teeth=22,
            T=[200, text],
            length=mm(25),
        )["pressure"] == NEAR(want), text
    assert run(
        "involute_spline",
        reference_d=mm(30),
        module=mm(1.25),
        teeth=22,
        T=[0.2, "kN*m"],
        length=mm(25),
    )["pressure"] == NEAR(want)
    from oce_math_mcp.tools.eng_base import factor

    assert (
        factor("l/min", "flow_rate", "Q") == NEAR(1 / 60000)
        and factor("deg/s", "angular_velocity", "w") == NEAR(math.pi / 180)
        and factor("1/min", "angular_velocity", "n") == NEAR(math.pi / 30)
    )


def test_semifinished_smaller_results() -> None:
    wall = dict(length=1, density=1000)
    assert (
        "too thick" in bad("stock_weight", shape="square_tube", a=0.1, t=0.05, **wall)
        and run("stock_weight", shape="square_tube", a=0.1, t=0.049, **wall)
        and "too thick"
        in bad("stock_weight", shape="rectangular_tube", a=0.2, b=0.1, t=0.05, **wall)
        and run("stock_weight", shape="rectangular_tube", a=0.2, b=0.1, t=0.049, **wall)
    )
    auto = run("involute_spline", reference_d=mm(40))
    assert (
        auto["module"] == NEAR(1.25e-3)
        and auto["teeth"] == 31
        and auto["pin"] == NEAR(2.5e-3)
        and run("involute_spline", reference_d=mm(32))["module"] == NEAR(1e-3)
        and "not in the series" not in str(full("involute_spline", reference_d=mm(40))["warnings"])
    )
    r = full("blind_rivet", d=mm(4), sheets=[mm(1.5), mm(2)])["formatted"]
    assert (
        "drill 4.1 to 4.2 mm" in r
        and "edge at least 8, pitch at least 12 mm" in r
        and "body about 7.5 mm" in r
    )
    w = run("spring_wire", grade="SH", d=mm(10))
    assert w["shear_allowed"] == NEAR(700e6)
