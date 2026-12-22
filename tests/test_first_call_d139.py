"""D139: a call that is almost right. Products without the sign, wrong names, kVA and MVA."""

from __future__ import annotations

import pytest

from oce_math_mcp import hints
from oce_math_mcp.tools.eng_base import OPS
from tests.conftest import call, ok


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("6x + 1", "19"),
        ("2x^3", "54"),
        ("2(3 + 4)", "14"),
        ("5 - 2x", "-1"),
        ("3*2x", "18"),
        ("1.5x", "4.5"),
        ("(1/2)*4x", "6"),
        ("1e3 + 2x", "1006"),
        ("2sqrt(16)", "8"),
    ],
)
def test_product_without_the_sign(text: str, value: str) -> None:
    assert float(ok("math_eval", expr=text, variables={"x": 3})["value"]) == float(value)


@pytest.mark.parametrize("text", ["1/2x", "x^2y", "x**2y", "1/-2x", "2^-2x", "1/2(3+4)"])
def test_two_readings_stay_an_error(text: str) -> None:
    resp = call("math_eval", expr=text, variables={"x": 3, "y": 2})
    assert resp["error"]["code"] == "PARSE_ERROR" and "parentheses" in resp["error"]["message"]


@pytest.mark.parametrize("text", ["2j", "0x1F", "0b11"])
def test_complex_and_hexadecimal_are_not_products(text: str) -> None:
    assert call("math_eval", expr=text)["error"]["code"] == "PARSE_ERROR"


def test_product_in_the_other_tools() -> None:
    assert ok("math_solve", operation="diff", expr="6x^2", variables=["x"])["derivative"] == "12*x"
    resp = ok("math_verify", operation="check_solution", expr="2x^2 - 8 = 0", solution={"x": "2"})
    assert resp["valid"] is True


def test_italian_number_gets_the_right_example() -> None:
    err = call("math_eval", expr="1.234,56 * 2")["error"]
    assert err["code"] == "PARSE_ERROR" and err["example"] == "1234.56 * 2"


def test_symbols_become_the_names_of_the_operation() -> None:
    msg = call("eng_calc", operation="voltage_drop", params={"I": 20, "L": 50, "S": 4})["error"][
        "message"
    ]
    assert "Did you mean current for I, length for L, section for S?" in msg


def test_no_hint_for_a_name_already_given_or_unknown() -> None:
    p = {"I": 20, "current": 20, "zzz": 1}
    msg = call("eng_calc", operation="voltage_drop", params=p)["error"]["message"]
    assert "current for I" not in msg and "for zzz" not in msg


def test_a_current_is_not_a_second_moment() -> None:
    assert hints.meant("current", OPS["beam_calc"][1]) is None
    assert hints.meant("length", OPS["beam_calc"][1]) == "L"


def test_keys_of_another_mode_and_unknown_fields() -> None:
    msg = call("eng_calc", operation="creep", params={"mode": "norton", "Temperature": 900})[
        "error"
    ]["message"]
    assert "temperature for Temperature" in msg
    msg = call("math_eval", expr="x", vars={"x": 1})["error"]["message"]
    assert "Did you mean variables for vars?" in msg


def test_unknown_operation_gives_the_closest_names_only() -> None:
    msg = call("eng_calc", operation="cable_size", params={})["error"]["message"]
    assert "cable_losses" in msg and "cable_catenary" in msg and len(msg) < 250
    msg = call("math_solve", operation="derivative", expr="x")["error"]["message"]
    assert "Allowed values" in msg


def test_apparent_power_units() -> None:
    base = {"transformer_power": 630e3, "transformer_uk": 6}
    want = ok("eng_calc", operation="short_circuit", params={**base, "network_power": 500e6})["ik3"]
    for power in ([500, "MVA"], [500e3, "kVA"], [500, "MW"], [0.5, "GVA"]):
        got = ok("eng_calc", operation="short_circuit", params={**base, "network_power": power})[
            "ik3"
        ]
        assert got == pytest.approx(want, rel=1e-12)
    got = ok(
        "eng_calc",
        operation="short_circuit",
        params={"transformer_power": [630, "kVA"], "transformer_uk": 6},
    )
    assert got["ik3"] == pytest.approx(
        ok("eng_calc", operation="short_circuit", params=base)["ik3"]
    )
    pfc = {"power": [100, "kW"], "cos_phi": 0.7}
    a = ok(
        "eng_calc",
        operation="power_factor_correction",
        params={**pfc, "short_circuit_power": [10, "MVA"]},
    )
    b = ok(
        "eng_calc", operation="power_factor_correction", params={**pfc, "short_circuit_power": 10e6}
    )
    assert a["resonance_harmonic"] == pytest.approx(b["resonance_harmonic"])


def test_active_power_refuses_kva() -> None:
    err = call(
        "eng_calc",
        operation="power_factor_correction",
        params={"power": [100, "kVA"], "cos_phi": 0.7},
    )["error"]
    assert "apparent power" in err["message"]


def test_two_wrong_names_never_get_the_same_key() -> None:
    assert hints.renames(["U", "V"], ["voltage", "zeta"], []) == {"U": "voltage"}


def test_misspelt_key_and_length_of_the_list() -> None:
    assert hints.meant("lenght", ["length", "width"]) == "length"
    assert hints.nearest("beam", [f"beam_{i}" for i in range(9)]) == [f"beam_{i}" for i in range(5)]


def test_quoted_text_is_not_rewritten() -> None:
    err = call("math_eval", expr='const("2x")')["error"]
    assert "2x" in err["message"] and "2*x" not in err["message"]


def test_degrees() -> None:
    want = float(ok("math_eval", expr="tand(52.5)", exact_mode="float")["value"])
    assert float(
        ok("math_eval", expr="tan(radians(52.5))", exact_mode="float")["value"]
    ) == pytest.approx(want)
    assert float(ok("math_eval", expr="degrees(pi)")["value"]) == 180
    for text in ("35*tan(52.5 deg)", "tan(52.5°)"):
        err = call("math_eval", expr=text)["error"]
        assert "tand" in err["message"] and err["example"] == "tand(52.5)"


def test_unknown_function_gives_the_closest() -> None:
    assert "sqrt" in call("math_eval", expr="sqr(2)")["error"]["message"]


def test_business_days_say_that_holidays_are_out() -> None:
    """A model subtracted the three holidays again: 12 instead of 15 (bench of 2026-12-22)."""
    resp = call("date_calc", operation="diff", date="2026-12-22", end_date="2027-01-15")
    assert resp["result"]["business_days"] == 15
    # St. Stephen's Day 2026 is a Saturday: it is not in the list
    assert resp["result"]["weekday_holidays_excluded"] == ["2026-12-25", "2027-01-01", "2027-01-06"]
    assert "already excluded: 2026-12-25" in resp["formatted"]
    back = call("date_calc", operation="diff", date="2027-01-15", end_date="2026-12-22")
    assert back["result"]["weekday_holidays_excluded"] == ["2026-12-25", "2027-01-01", "2027-01-06"]


def test_instructions_keep_the_json_out_of_the_answer() -> None:
    from oce_math_mcp.server import INSTRUCTIONS

    assert "plain language" in INSTRUCTIONS and "fixed fields" not in INSTRUCTIONS


def test_first_day_is_out_and_last_day_is_in() -> None:
    resp = call("date_calc", operation="diff", date="2026-12-25", end_date="2027-01-01")["result"]
    assert resp["weekday_holidays_excluded"] == ["2027-01-01"] and resp["business_days"] == 4


def test_names_of_other_languages_and_a_sum_over_an_index() -> None:
    assert "allowed ones: comb." in call("math_eval", expr="choose(80, 2)")["error"]["message"]
    msg = call("math_eval", expr="1 - sum(comb(80, k)*0.25**k, k, 0, 25)")["error"]["message"]
    assert "'summation' of math_calculus" in msg
    assert "summation" not in call("math_eval", expr="k + 1")["error"]["message"]


@pytest.mark.parametrize(
    "text", ["sum(comb(80, k)*0.25**k for k in range(3))", "sum([k**2 for k in range(3)])"]
)
def test_python_sum_gets_the_way_out(text: str) -> None:
    err = call("math_eval", expr=text)["error"]
    assert (
        err["code"] == "FORBIDDEN"
        and "binom_cdf" in err["message"]
        and "'summation'" in err["message"]
    )


def test_the_way_out_is_true() -> None:
    """The names of the message exist and binom_cdf(k, n, p) is the probability of at most k."""
    got = float(ok("math_eval", expr="100*(1 - binom_cdf(25, 80, 0.25))", precision=10)["value"])
    assert got == pytest.approx(8.047433610879974, rel=1e-9)
    assert float(
        ok("math_eval", expr="poisson_cdf(0, 2)", exact_mode="float")["value"]
    ) == pytest.approx(0.1353352832366127)
