"""D142: bare numbers with two readings, and arguments that some engines send as text."""

from __future__ import annotations

import math

import pytest

from tests.conftest import call, ok


def _raw(operation: str, params: object, **more: object) -> dict:
    return call("eng_calc", operation=operation, params=params, **more)


def _err(operation: str, **params: object) -> dict:
    r = _raw(operation, params)
    assert r["error"], r
    assert r["error"]["code"] == "INVALID_ARGUMENT"
    return r["error"]


def _eng(operation: str, **params: object) -> dict:
    return ok("eng_calc", operation=operation, params=params)


# ---------------------------------------------------------------- temperatures

GAS = {"mode": "speeds", "M_molar": 0.0280134}


@pytest.mark.parametrize("t", [25, 0.5, 77, 199.9, "25"])
def test_bare_temperature_below_200_needs_its_unit(t: object) -> None:
    err = _err("kinetic_theory", **GAS, T=t)
    assert '"C"' in err["message"] and '"K"' in err["message"]
    assert err["example"].endswith('"C"]}')


def test_temperature_with_a_unit_and_bare_from_200() -> None:
    a = _eng("kinetic_theory", **GAS, T=[25, "C"])
    r = _raw("kinetic_theory", GAS | {"T": 298.15})
    assert r["result"]["v_rms"] == pytest.approx(a["v_rms"], rel=1e-12) and not r["warnings"]
    assert _eng("kinetic_theory", **GAS, T=[77, "K"])["v_rms"] < a["v_rms"]
    r = _raw("kinetic_theory", GAS | {"T": 300})
    assert r["warnings"] == ["T = 300 read in K (26.85 C)."]
    assert _raw("kinetic_theory", GAS | {"T": 200})["ok"]
    assert not _raw("kinetic_theory", GAS | {"T": [300, "K"]})["warnings"]
    # a refused call leaves nothing for the next one
    _raw("kinetic_theory", GAS | {"T": 300, "dof": -1})
    assert not _raw("kinetic_theory", GAS | {"T": 298.15})["warnings"]


def test_creep_takes_celsius_and_refuses_a_bare_low_value() -> None:
    a = _eng("creep", mode="larson_miller", temperature=[600, "C"], rupture_time=1000)
    b = _eng("creep", mode="larson_miller", temperature=873.15, rupture_time=1000)
    assert a["lmp"] == pytest.approx(b["lmp"], rel=1e-12) == pytest.approx(873.15 * 23, rel=1e-12)
    assert (
        "temperature"
        in _err("creep", mode="larson_miller", temperature=150, rupture_time=1000)["message"]
    )


WALL = {"layers": [[0.1, 0.5]]}


def test_temperatures_in_celsius_refuse_kelvin() -> None:
    a = _eng("u_value", **WALL, inside=20, outside=-5)["heat_flux"]
    b = _eng("u_value", **WALL, inside=[293.15, "K"], outside=[-5, "C"])["heat_flux"]
    assert a == pytest.approx(b, rel=1e-12)
    c = _eng("u_value", **WALL, inside=20, outside=[268.15, "K"])["heat_flux"]
    assert a == pytest.approx(c, rel=1e-12)  # one bare, one with its unit
    err = _err("u_value", **WALL, inside=293.15, outside=-5)
    assert "kelvin" in err["message"] and err["example"] == '{"inside": [293.15, "K"]}'
    assert "absolute zero" in _err("u_value", **WALL, inside=20, outside=-300)["message"]
    assert _err("u_value", **WALL, inside=200, outside=-5) and _eng(
        "u_value", **WALL, inside=199, outside=-5
    )
    assert _eng("u_value", **WALL, inside=[300, "C"], outside=-5)["heat_flux"] > a


# ---------------------------------------------------------------- fractions


def test_rates_are_fractions() -> None:
    p = {"principal": 1000, "years": 10}
    a = _eng("loan_schedule", **p, rate=0.05)
    for rate in ([5, "%"], "5 %", "5%"):
        assert _eng("loan_schedule", **p, rate=rate) == a
    err = _err("loan_schedule", **p, rate=5)
    assert "500 %" in err["message"] and "0.05" in err["message"]
    assert err["example"] == '{"rate": [5, "%"]}'
    assert _err("loan_schedule", **p, rate=1) and _eng("loan_schedule", **p, rate=0.999)
    assert _eng("loan_schedule", **p, rate=[120, "%"])


def test_grade_slip_and_percent() -> None:
    p = {"mass": 1500, "speed": 25, "cd": 0.3, "frontal_area": 2.2}
    a = _eng("road_load", **p, grade=0.06)
    assert _eng("road_load", **p, grade=[6, "%"]) == a
    assert "0.06" in _err("road_load", **p, grade=6)["message"]
    assert "0.06" in _err("road_load", **p, grade=-6)["message"].replace("-", "")
    assert _eng("road_load", **p, grade=1)
    m = {"mode": "induction_motor", "poles": 4, "f": 50}
    assert _eng("electric_machine", **m, s=[4, "%"]) == _eng("electric_machine", **m, s=0.04)
    assert "0.04" in _err("electric_machine", **m, s=4)["message"]
    assert _eng("electric_machine", **m, s=2)
    b = _eng("electric_machine", **m, n_rpm=1440)
    assert _eng("electric_machine", **m, n_rpm=[1440, "rpm"]) == b
    assert "pure number" in _err("electric_machine", **m, n_rpm=[1440, "rad/s"])["message"]


PLY = {"fibre_modulus": [230, "GPa"], "matrix_modulus": [3.4, "GPa"], "fibre_fraction": 0.6}
REACTOR = {"eta": 2.0, "thermal_utilisation": 0.7, "resonance_escape": 0.75, "fast_fission": 1.03}
COUNT = {"gross_counts": 1000, "gross_time": 10, "efficiency": 0.3}
CRACK = {
    "stress": [100, "MPa"],
    "crack_length": 0.002,
    "geometry": "infinite",
    "youngs_modulus": [210, "GPa"],
    "poisson": 0.3,
}


@pytest.mark.parametrize(
    ("operation", "params", "key", "top"),
    [
        ("composite_ply", PLY | {"fibre_poisson": 0.2}, "fibre_poisson", 0.5),
        ("composite_ply", PLY | {"matrix_poisson": 0.35}, "matrix_poisson", 0.5),
        ("fracture_mechanics", CRACK, "poisson", 0.5),
        ("reactor_criticality", REACTOR, "thermal_utilisation", 1),
        ("reactor_criticality", REACTOR, "resonance_escape", 1),
        ("counting_statistics", COUNT, "efficiency", 1),
    ],
)
def test_values_that_cannot_exist(operation: str, params: dict, key: str, top: float) -> None:
    assert _eng(operation, **params)
    assert _eng(operation, **params | {key: top}) and _eng(operation, **params | {key: [30, "%"]})
    for bad in (top * 1.01, 30, 0, -0.1):
        assert f"params.{key} must be" in _err(operation, **params | {key: bad})["message"]


# ---------------------------------------------------------------- arguments sent as text


def test_values_kept_as_they_are() -> None:
    """A name with percent keeps 3 for 3 %, a wrong pair stays an error, a real slab keeps its Poisson ratio."""
    from oce_math_mcp.errors import ToolError
    from oce_math_mcp.tools.eng_base import qty

    assert qty({"limit_percent": [3, "%"]}, "limit_percent", None) == 3
    assert qty({"eta": [3, "%"]}, "eta", None) == pytest.approx(0.03)
    for bad in (["x", "%"], [True, "%"], [3, "mm"], [3, "%", 1]):
        with pytest.raises(ToolError):
            qty({"eta": bad}, "eta", None)
    p = {"frequency": 500, "thickness": 0.1, "youngs_modulus": [30, "GPa"], "density": 2300}
    assert _eng("sound_insulation", **p, poisson=0.2) == _eng("sound_insulation", **p)
    assert "params.poisson" in _err("sound_insulation", **p, poisson=20)["message"]


def test_booleans_lists_and_objects_as_text() -> None:
    d = {"operation": "diff", "expr": "x**2", "variables": ["x"]}
    want = call("math_solve", **d, show_steps=True)
    for text in ("True", "true", " TRUE "):
        got = call("math_solve", **d, show_steps=text)
        assert got["ok"] and got["result"] == want["result"]
    assert "steps" not in call("math_solve", **d, show_steps="False")["result"]
    assert "steps" in want["result"]
    assert call("math_solve", **d, show_steps="maybe")["error"]["code"] == "INVALID_ARGUMENT"
    assert call("math_solve", **d | {"variables": "x"}, show_steps=True)["result"] == want["result"]
    assert call("math_solve", **d | {"order": "2"})["result"]["derivative"] == "2"
    i = {"operation": "integrate", "expr": "exp(-x**2)", "variables": ["x"]}
    r = call("math_solve", **i, bounds="[-oo, oo]")
    assert r["result"]["numeric"] == pytest.approx(math.sqrt(math.pi))
    r = call("math_solve", **i | {"expr": "x**2"}, bounds="[0, 3]")
    assert r["result"]["numeric"] == pytest.approx(9)
    assert not call("math_solve", **i, bounds="[[x, 0, 1]")["ok"]
    assert "type array" in call("math_solve", **i, bounds="x = 0")["error"]["message"]
    a = _raw("kinetic_theory", GAS | {"T": 298.15})["result"]
    assert (
        _raw("kinetic_theory", '{"mode": "speeds", "M_molar": 0.0280134, "T": 298.15}')["result"]
        == a
    )
    assert _raw("kinetic_theory", [GAS | {"T": 298.15}])["result"] == a
    assert _raw("kinetic_theory", {"kinetic_theory": GAS | {"T": 298.15}})["result"] == a
    for bad in ([GAS | {"T": 298.15}] * 2, [3], "[1, 2]", "text", "NaN"):
        assert _raw("kinetic_theory", bad)["error"]["code"] == "INVALID_ARGUMENT"


def test_infinity_and_long_unit_names() -> None:
    a = ok("math_numeric", operation="nsum", expr="1/n^3", variables=["n"], bounds=[1, "oo"])
    for word in ("Infinity", "inf", "infinity", "+oo"):
        b = ok("math_numeric", operation="nsum", expr="1/n^3", variables=["n"], bounds=[1, word])
        assert b["value"] == a["value"]
    p = {"mode": "law", "N0": 1}
    a = _eng("radioactive_decay", **p, T_half=[5.27, "y"], t=[12, "y"])
    for u in ("year", "years", "yr"):
        assert _eng("radioactive_decay", **p, T_half=[5.27, u], t=[12, u]) == a
    b = _eng("radioactive_decay", **p, T_half=[2, "h"], t=[90, "min"])
    assert _eng("radioactive_decay", **p, T_half=[2, "hours"], t=[90, "minutes"]) == pytest.approx(
        b
    )
    c = _eng("radioactive_decay", **p, T_half=[2, "days"], t=[86400, "seconds"])
    assert c == pytest.approx(_eng("radioactive_decay", **p, T_half=[2, "d"], t=[1, "day"]))
