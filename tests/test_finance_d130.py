"""Finance and valuation, level 21 (D130).

Expected values come from methods independent of the code's formulas:
- textbook figures (a 30-year mortgage payment, Hull's option example 42/40, a DDB schedule);
- direct sums of discounted cash flows, and NPV = 0 at the IRR and at the APR;
- finite differences of the price for duration, convexity and the Greeks;
- a Cox-Ross-Rubinstein binomial tree for the option price;
- `math_eval` irr and pmt of this server (other code).
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_drawer_and_level_21() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "finance")
    assert d.parent == "eng_calc" and len(d.ops) == 12
    assert next(x for x in levels.LEVELS if x.number == 21).tools == ("finance",)


def test_loan_schedules() -> None:
    r = run("loan_schedule", principal=100000, rate=0.06, years=30)
    assert r["first_payment"] == pytest.approx(599.550525, rel=1e-9)  # textbook 599.55
    sch = np.array(r["schedule"])
    assert sch[-1, 4] == 0.0 and sch[:, 3].sum() == pytest.approx(100000)
    ev = ok("math_eval", expr="pmt(0.005, 360, 100000)")
    assert abs(float(ev["value"])) == pytest.approx(
        r["first_payment"], rel=1e-9
    )  # value has 9 digits
    it = run("loan_schedule", principal=12000, rate=0.05, years=1, method="italian")
    i = 0.05 / 12
    assert it["total_interest"] == pytest.approx(12000 * i * 13 / 2)  # sum of a linear sequence
    b = run(
        "loan_schedule", principal=1000, rate=0.04, years=2, periods_per_year=4, method="bullet"
    )
    assert b["schedule"][-1][1] == pytest.approx(1010.0) and b["total_interest"] == pytest.approx(
        80.0
    )
    fee = run("loan_schedule", principal=10000, rate=0.08, years=3, fees=300)
    per = (1 + fee["apr"]) ** (1 / 12) - 1
    pays = np.array(fee["schedule"])[:, 1]
    assert 9700 - np.sum(pays / (1 + per) ** np.arange(1, 37)) == pytest.approx(0, abs=1e-7)
    assert fee["apr"] > fee["effective_annual_rate"]


def test_bond_price_yield_duration_convexity() -> None:
    par = run("bond", face=100, coupon_rate=0.05, years=10, yield_rate=0.05)
    assert par["price"] == pytest.approx(100.0, rel=1e-13)
    r = run("bond", face=1000, coupon_rate=0.06, years=7, frequency=2, yield_rate=0.072)
    t = np.arange(1, 15)
    cf = np.full(14, 30.0)
    cf[-1] += 1000
    assert r["price"] == pytest.approx(float(np.sum(cf / 1.036**t)), rel=1e-13)
    back = run("bond", face=1000, coupon_rate=0.06, years=7, frequency=2, price=r["price"])
    assert back["yield_rate"] == pytest.approx(0.072, rel=1e-11)
    h = 1e-5
    up = run("bond", face=1000, coupon_rate=0.06, years=7, frequency=2, yield_rate=0.072 + h)[
        "price"
    ]
    dn = run("bond", face=1000, coupon_rate=0.06, years=7, frequency=2, yield_rate=0.072 - h)[
        "price"
    ]
    assert r["modified_duration"] == pytest.approx(-(up - dn) / (2 * h) / r["price"], rel=1e-7)
    assert r["convexity"] == pytest.approx(
        (up - 2 * r["price"] + dn) / (h * h) / r["price"], rel=1e-4
    )
    zero = run("bond", face=100, coupon_rate=0, years=5, frequency=1, yield_rate=0.04)
    assert zero["macaulay_duration"] == pytest.approx(5.0) and zero["price"] == pytest.approx(
        100 / 1.04**5
    )


def test_cost_of_capital() -> None:
    r = run(
        "cost_of_capital",
        rf=0.03,
        beta=1.2,
        market_return=0.08,
        equity=600,
        debt=400,
        cost_of_debt=0.05,
        tax_rate=0.25,
    )
    assert r["cost_of_equity"] == pytest.approx(0.09)
    assert r["wacc"] == pytest.approx(0.6 * 0.09 + 0.4 * 0.05 * 0.75)
    bu = r["beta_unlevered"]
    back = run(
        "cost_of_capital",
        rf=0.03,
        beta_unlevered=bu,
        market_premium=0.05,
        equity=600,
        debt=400,
        tax_rate=0.25,
    )
    assert back["beta_levered"] == pytest.approx(1.2) and back["cost_of_equity"] == pytest.approx(
        0.09
    )
    assert "WACC needs" in bad("cost_of_capital", equity=1, debt=1, cost_of_debt=0.05)


def _crr(
    s: float, k: float, t: float, r: float, sig: float, kind: str, n: int = 4000, q: float = 0.0
) -> float:
    dt = t / n
    u = math.exp(sig * math.sqrt(dt))
    d = 1 / u
    pq = (math.exp((r - q) * dt) - d) / (u - d)
    st = s * u ** np.arange(n, -1, -1) * d ** np.arange(0, n + 1)
    v = np.maximum(st - k, 0) if kind == "call" else np.maximum(k - st, 0)
    disc = math.exp(-r * dt)
    for _ in range(n):
        v = disc * (pq * v[:-1] + (1 - pq) * v[1:])
    return float(v[0])


def test_black_scholes_hull_example_tree_and_greeks() -> None:
    c = run("black_scholes", spot=42, strike=40, time=0.5, rate=0.1, volatility=0.2)
    p = run("black_scholes", spot=42, strike=40, time=0.5, rate=0.1, volatility=0.2, kind="put")
    assert c["price"] == pytest.approx(4.76, abs=0.005) and p["price"] == pytest.approx(
        0.81, abs=0.005
    )  # Hull 15.6
    assert c["price"] - p["price"] == pytest.approx(42 - 40 * math.exp(-0.05), rel=1e-12)
    assert c["price"] == pytest.approx(_crr(42, 40, 0.5, 0.1, 0.2, "call"), abs=2e-3)
    h = 1e-4

    def f(**kw: float) -> float:
        base = {"spot": 42, "strike": 40, "time": 0.5, "rate": 0.1, "volatility": 0.2}
        return run("black_scholes", **(base | kw))["price"]

    assert c["delta"] == pytest.approx((f(spot=42 + h) - f(spot=42 - h)) / (2 * h), rel=1e-6)
    assert c["gamma"] == pytest.approx(
        (f(spot=42 + 0.01) - 2 * c["price"] + f(spot=42 - 0.01)) / 1e-4, rel=1e-4
    )
    assert c["vega"] == pytest.approx(
        (f(volatility=0.2 + h) - f(volatility=0.2 - h)) / (2 * h), rel=1e-6
    )
    assert c["rho"] == pytest.approx((f(rate=0.1 + h) - f(rate=0.1 - h)) / (2 * h), rel=1e-6)
    assert c["theta"] == pytest.approx(-(f(time=0.5 + h) - f(time=0.5 - h)) / (2 * h), rel=1e-6)
    iv = run("black_scholes", spot=42, strike=40, time=0.5, rate=0.1, price=c["price"])
    assert iv["volatility"] == pytest.approx(0.2, rel=1e-10)
    dq = run(
        "black_scholes",
        spot=100,
        strike=95,
        time=1,
        rate=0.05,
        volatility=0.3,
        dividend_yield=0.02,
        kind="put",
    )
    assert dq["parity_other"] - dq["price"] == pytest.approx(
        100 * math.exp(-0.02) - 95 * math.exp(-0.05), rel=1e-12
    )
    assert "no-arbitrage" in bad("black_scholes", spot=42, strike=40, time=0.5, rate=0.1, price=50)


def test_depreciation() -> None:
    d = run("depreciation", cost=10000, salvage=1000, life=5, method="declining_balance")
    deps = [row[1] for row in d["schedule"]]
    assert deps == pytest.approx([4000, 2400, 1440, 864, 296])
    assert d["schedule"][-1][3] == pytest.approx(1000)
    syd = run("depreciation", cost=10000, salvage=1000, life=5, method="sum_of_years")
    assert [row[1] for row in syd["schedule"]] == pytest.approx([3000, 2400, 1800, 1200, 600])
    sl = run("depreciation", cost=10000, salvage=1000, life=5)
    assert sl["total"] == pytest.approx(9000) and sl["schedule"][0][1] == pytest.approx(1800)
    assert "factor" in bad("depreciation", cost=1, life=2, factor=2)


def test_break_even() -> None:
    r = run(
        "break_even",
        fixed_costs=50000,
        price=25,
        variable_cost=15,
        target_profit=10000,
        expected_units=8000,
    )
    assert r["break_even_units"] == 5000 and r["break_even_revenue"] == 125000
    assert r["units_for_target"] == 6000 and r["profit"] == 30000
    assert r["margin_of_safety"] == pytest.approx(3 / 8) and r[
        "operating_leverage"
    ] == pytest.approx(80000 / 30000)


def test_investment_appraisal() -> None:
    cf = [-1000, 300, 400, 500]
    r = run("investment_appraisal", cash_flows=cf, rate=0.1)
    assert r["npv"] == pytest.approx(sum(c / 1.1**t for t, c in enumerate(cf)))
    assert sum(c / (1 + r["irr"]) ** t for t, c in enumerate(cf)) == pytest.approx(0, abs=1e-9)
    ev = ok("math_eval", expr=f"irr({cf})")
    assert float(ev["value"]) == pytest.approx(r["irr"], abs=5e-7)  # value shows 6 decimals
    assert r["payback"] == pytest.approx(2 + 300 / 500)
    fv = 300 * 1.1**2 + 400 * 1.1 + 500
    assert r["mirr"] == pytest.approx((fv / 1000) ** (1 / 3) - 1)
    assert r["profitability_index"] == pytest.approx((r["npv"] + 1000) / 1000)
    assert r["npv"] < 0 and r["discounted_payback"] is None  # never paid back at 10 %
    r5 = run("investment_appraisal", cash_flows=cf, rate=0.05)
    pv = [c / 1.05**t for t, c in enumerate(cf)]
    cum = np.cumsum(pv)
    k = int(np.argmax(cum >= 0))
    assert k == 3 and r5["discounted_payback"] == pytest.approx(k - 1 - cum[k - 1] / pv[k])


def test_rates_and_annuities() -> None:
    r = run("rates_annuities", mode="convert", rate=0.12)
    assert r["effective"] == pytest.approx(1.01**12 - 1)
    n = run("rates_annuities", mode="convert", rate=r["effective"], to="nominal")
    assert n["nominal"] == pytest.approx(0.12, rel=1e-12)
    assert run("rates_annuities", mode="real_rate", rate=0.08, inflation=0.03)[
        "real_rate"
    ] == pytest.approx(1.08 / 1.03 - 1)
    a = run("rates_annuities", mode="annuity", payment=100, rate=0.05, periods=10, growth=0.02)
    assert a["present_value"] == pytest.approx(
        sum(100 * 1.02 ** (t - 1) / 1.05**t for t in range(1, 11))
    )
    due = run("rates_annuities", mode="annuity", payment=100, rate=0.05, periods=10, due=True)
    assert due["present_value"] == pytest.approx(sum(100 / 1.05**t for t in range(10)))
    eq = run("rates_annuities", mode="annuity", payment=100, rate=0.04, periods=5, growth=0.04)
    assert eq["present_value"] == pytest.approx(
        sum(100 * 1.04 ** (t - 1) / 1.04**t for t in range(1, 6))
    )
    pp = run("rates_annuities", mode="perpetuity", payment=50, rate=0.06, growth=0.01)
    assert pp["present_value"] == pytest.approx(1000.0)
    assert "rate > growth" in bad(
        "rates_annuities", mode="perpetuity", payment=1, rate=0.02, growth=0.03
    )


def test_details_pinned_by_mutation() -> None:
    r = run("loan_schedule", principal=1000, rate=0.06, years=1)
    assert r["effective_annual_rate"] == pytest.approx(1.005**12 - 1, rel=1e-13)
    dq = run(
        "black_scholes", spot=100, strike=95, time=1, rate=0.05, volatility=0.3, dividend_yield=0.04
    )
    assert dq["price"] == pytest.approx(_crr(100, 95, 1, 0.05, 0.3, "call", q=0.04), abs=3e-3)
    # declining balance at 1.5 / 10: the switch to straight line takes the book value to the salvage
    db = run("depreciation", cost=10000, salvage=0, life=10, method="declining_balance", factor=1.5)
    assert db["total"] == pytest.approx(10000) and db["schedule"][-1][3] == pytest.approx(
        0, abs=1e-9
    )
