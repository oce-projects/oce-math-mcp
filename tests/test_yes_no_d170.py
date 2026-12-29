"""D170: a yes/no input is never ignored.

Qwen4 wrote "moving": "yes" and got the groove of a still seal, without the back-up ring.
"""

from __future__ import annotations

import re
from typing import Any

import pytest

from oce_math_mcp import limits
from tests.conftest import ROOT, call, err, ok


def run(op: str, **p: Any) -> dict[str, Any]:
    return ok("eng_calc", operation=op, params=p)


SEAL = {"kind": "piston", "D": [63, "mm"], "p": [200, "bar"]}
YES = ("yes", "Yes", "true", " TRUE ", 1, True)
NO = ("no", "No", "false", 0, False)


@pytest.mark.parametrize("word", YES)
def test_a_moving_seal_written_as_text_has_its_backup_ring(word: Any) -> None:
    r = run("oring_select", **SEAL, moving=word)
    assert r["backup_rings"] == 1
    assert r == run("oring_select", **SEAL, moving=True)


@pytest.mark.parametrize("word", NO)
def test_no_is_not_yes(word: Any) -> None:
    assert run("oring_select", **SEAL, moving=word) == run("oring_select", **SEAL)
    t = {"operation": "transform_4x4", "params": {"translation": [1, 2, 3], "point": [0, 0, 0]}}
    plain = ok("geom3d_calc", **t)
    t["params"] = t["params"] | {"invert": word}  # type: ignore[operator]
    assert ok("geom3d_calc", **t) == plain


@pytest.mark.parametrize("word", ["maybe", 2, [True], "si"])
def test_another_word_is_an_error(word: Any) -> None:
    for op, p in (
        ("oring_select", SEAL | {"moving": word}),
        ("oring_select", SEAL | {"both_sides": word}),
        ("oring_gap", {"p": [200, "bar"], "gap": [0.1, "mm"], "silicone": word}),
        ("oring_material", {"fluid": "mineral_oil", "moving": word}),
        ("circlip", {"shaft": [50, "mm"], "heavy": word}),
    ):
        r = call("eng_calc", operation=op, params=p)
        assert not r["ok"], (op, word)
        assert "true or false" in r["error"]["message"], r["error"]


def test_every_other_seal_flag_reads_the_text() -> None:
    for op, p, key in (
        ("oring_gap", {"p": [200, "bar"], "gap": [0.1, "mm"]}, "moving"),
        ("oring_gap", {"p": [80, "bar"], "gap": [0.1, "mm"]}, "silicone"),
        ("oring_select", {**SEAL, "moving": True}, "both_sides"),
        ("oring_material", {"fluid": "mineral_oil"}, "moving"),
        ("circlip", {"shaft": [50, "mm"]}, "heavy"),
    ):
        yes = run(op, **p, **{key: "yes"})
        assert yes == run(op, **p, **{key: True})
        assert yes != run(op, **p)


def test_words_and_booleans_in_the_older_operations() -> None:
    a = run("classical_cipher", cipher="caesar", text="KHOOR", shift=3, decrypt="yes")
    assert a == run("classical_cipher", cipher="caesar", text="KHOOR", shift=3, decrypt=True)
    x, y = [1.0, 2.0, 3.0, 4.0], [2.1, 3.9, 6.2, 7.8]
    assert run("regression", x=x, y=y, intercept="no") == run(
        "regression", x=x, y=y, intercept=False
    )


def test_no_flag_is_read_without_the_common_reader() -> None:
    """A new `p.get("flag") is True` would ignore the text "yes" again."""
    bad = re.compile(r"\.get\([^)]*\) is (not )?(True|False)|\.get\(\"\w+\", (True|False)\)")
    allowed = {("math_solve.py", "verified"), ("lean_check.py", "allow_sorry")}
    for f in sorted((ROOT / "src/oce_math_mcp/tools").glob("*.py")):
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if bad.search(line) and not any(f.name == a and b in line for a, b in allowed):
                raise AssertionError(f"{f.name}:{n}: {line.strip()} -> use yes_no()")


PUMP = {"Q": [80, "L/min"], "D": [40, "mm"], "L": 1.5, "nu": [46, "cSt"], "lift": 0.6}


def test_the_atmosphere_given_as_tank_pressure_is_refused() -> None:
    """Qwen4 wrote p_tank 101325: a gauge pressure, so 1.95 bar at the pump instead of 0.94, the unsafe side."""
    for p in (101325, [1.013, "bar"], [1, "atm"]):
        r = call("eng_calc", operation="pump_suction", params=PUMP | {"p_tank": p})
        assert not r["ok"]
        assert "gauge" in r["error"]["message"]
    assert run("pump_suction", **PUMP, p_tank=[0.5, "bar"])["inlet_pressure"] > 1.4e5
    assert run("pump_suction", **PUMP, p_tank=0) == run("pump_suction", **PUMP)


def test_the_assumed_fittings_are_declared() -> None:
    warned = call("eng_calc", operation="pump_suction", params=PUMP)["warnings"]
    assert any("fittings" in w for w in warned)
    given = call("eng_calc", operation="pump_suction", params=PUMP | {"fittings": 0})
    assert not any("fittings" in w for w in given["warnings"])
    # rho g h + v^2/2 + laminar loss, by hand
    v = 80 / 6e4 / (3.141592653589793 / 4 * 0.04**2)
    by_hand = (
        101325 - 870 * 9.80665 * 0.6 - 870 * v * v / 2 * (1 + 64 / (v * 0.04 / 46e-6) * 1.5 / 0.04)
    )
    assert given["result"]["inlet_pressure"] == pytest.approx(by_hand, rel=2e-3)


def test_a_small_pressure_in_pascal_is_not_turned_into_thousands_of_bar() -> None:
    r = call("eng_calc", operation="pump_suction", params=PUMP | {"p_min": 5000})
    assert '[0.05, "bar"]' in r["error"]["message"]
    r = call("eng_calc", operation="oring_select", params={"kind": "piston", "D": 0.063, "p": 200})
    assert '[200, "bar"]' in r["error"]["message"]


def test_time_limit_is_ten_seconds() -> None:
    assert limits.TIMEOUT_S == 10.0
    assert err("math_eval", expr="1/0")
