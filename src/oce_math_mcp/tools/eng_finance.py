"""eng_calc: finance and valuation, level 21 (D130).

Money is a plain number in the currency of the user; rates are decimals per year (0.05 = 5 %).
`math_eval` keeps the one-line functions pmt, npv, irr and dcf; these operations give schedules,
sensitivities and the textbook figures around them. Sources: S. A. Ross, R. W. Westerfield,
J. Jaffe, Corporate Finance, 12th ed. (2019): NPV, IRR, MIRR, payback, profitability index, CAPM,
WACC, Hamada; F. J. Fabozzi, Bond Markets, Analysis and Strategies, 9th ed. (2015): bond price,
yield to maturity, Macaulay and modified duration, convexity; J. C. Hull, Options, Futures and Other
Derivatives, 10th ed. (2018): Black-Scholes-Merton with continuous dividend yield and the Greeks;
French (constant instalment) and Italian (constant principal) amortization; straight-line,
declining-balance and sum-of-years-digits depreciation; cost-volume-profit break-even.
"""

from __future__ import annotations

import math
from typing import Any, cast

import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import choice, fmt_sig, from_text, integer, only, op


def _bad(msg: str, example: str | None = None) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _isnum(v: Any) -> bool:
    return isinstance(v, int | float) and not isinstance(v, bool) and math.isfinite(v)


_RATES = {
    "rate",
    "coupon_rate",
    "yield_rate",
    "tax_rate",
    "rf",
    "market_premium",
    "market_return",
    "cost_of_debt",
    "dividend_yield",
    "volatility",
    "reinvestment_rate",
    "inflation",
    "growth",
}


def _f(
    p: dict[str, Any],
    key: str,
    *,
    lo: float | None = None,
    default: Any = None,
    strict: bool = True,
) -> float:
    raw = from_text(p.get(key, default))
    percent = key in _RATES and isinstance(raw, list) and len(raw) == 2 and raw[1] == "%"
    raw = cast(Any, raw[0] if percent else raw)
    if not _isnum(raw):
        raise _bad(f"params.{key}: a number is needed.")
    v = float(raw) / 100 if percent else float(raw)
    if key in _RATES and not percent and abs(v) >= 1:  # D142: 5 was 500 % in silence
        raise _bad(
            f'params.{key} is a fraction: {v:g} would be {100 * v:g} %. Write {v / 100:g} or [{v:g}, "%"].',
            f'{{"{key}": [{v:g}, "%"]}}',
        )
    if lo is not None and (v <= lo if strict else v < lo):
        raise _bad(f"params.{key} must be {'>' if strict else '>='} {lo}.")
    return v


def _root(fn: Any, a: float, b: float) -> float:
    return float(brentq(fn, a, b, xtol=1e-15, rtol=4 * np.finfo(float).eps, maxiter=500))  # pyright: ignore[reportArgumentType]


def _flows(p: dict[str, Any], key: str = "cash_flows") -> np.ndarray:
    v = p.get(key)
    if not isinstance(v, list) or len(v) < 2 or not all(_isnum(x) for x in v):
        raise _bad(
            f"params.{key}: list of cash flows from period 0 (outflows negative).",
            '{"cash_flows": [-1000, 300, 400, 500]}',
        )
    return np.array(v, dtype=float)


def _irr(cf: np.ndarray) -> float | None:
    """The rate in (-1, 1e6) where NPV = 0, if the flows change sign; the root nearest to 0 if several."""

    def npv(r: float) -> float:
        return float(np.sum(cf / (1 + r) ** np.arange(cf.size)))

    grid = np.concatenate([np.linspace(-0.99, 1, 400), np.logspace(0.01, 6, 200)])
    vals = [npv(r) for r in grid]
    roots = [
        _root(npv, float(grid[i]), float(grid[i + 1]))
        for i in range(len(grid) - 1)
        if vals[i] == 0 or vals[i] * vals[i + 1] < 0
    ]
    return min(roots, key=abs) if roots else None


# ------------------------------------------------------------------ loan_schedule


@op("loan_schedule", ("principal", "rate", "years", "periods_per_year", "method", "fees"))
def _loan(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pv = _f(p, "principal", lo=0.0)
    r_year = _f(p, "rate", lo=0.0, strict=False)
    m = integer(p, "periods_per_year") if p.get("periods_per_year") is not None else 12
    n = round(_f(p, "years", lo=0.0) * m)
    if n < 1 or n > 1200:
        raise _bad("The loan must have between 1 and 1200 instalments.")
    method = choice(p, "method", ("french", "italian", "bullet"), "french")
    fees = _f(p, "fees", lo=0.0, strict=False, default=0.0)
    i = r_year / m
    rows, bal = [], pv
    for k in range(1, n + 1):
        interest = bal * i
        if method == "french":
            pay = pv / n if i == 0 else pv * i / (1 - (1 + i) ** -n)
            princ = pay - interest
        elif method == "italian":
            princ = pv / n
            pay = princ + interest
        else:
            princ = pv if k == n else 0.0
            pay = princ + interest
        bal = bal - princ
        if k == n:
            bal = 0.0 if abs(bal) < 1e-9 * pv else bal
        rows.append([k, pay, interest, princ, bal])
    pays = np.array([r[1] for r in rows])
    out: dict[str, Any] = {
        "schedule": rows,
        "columns": ["period", "payment", "interest", "principal", "balance"],
        "first_payment": float(pays[0]),
        "total_paid": float(pays.sum()),
        "total_interest": float(pays.sum() - pv),
        "periodic_rate": i,
        "effective_annual_rate": (1 + i) ** m - 1,
    }
    if fees:
        cf = np.concatenate([[pv - fees], -pays])
        per = _irr(cf)
        out["apr"] = (1 + per) ** m - 1 if per is not None else None
    ctx.formula = (
        "French: payment = P i / (1 - (1 + i)^-n), i = rate / periods; Italian: principal P / n, payment = "
        "P / n + interest; bullet: interest only, principal at the end; APR (with fees): (1 + IRR)^m - 1 of "
        "the flows P - fees, -payments"
    )
    ctx.formatted = f"{n} instalments, first {fmt_sig(out['first_payment'], 8)}, interest {fmt_sig(out['total_interest'], 8)}."
    return out


# ------------------------------------------------------------------ bond


@op("bond", ("face", "coupon_rate", "years", "frequency", "yield_rate", "price"))
def _bond(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    face = _f(p, "face", lo=0.0, default=100.0)
    cr = _f(p, "coupon_rate", lo=0.0, strict=False)
    m = integer(p, "frequency") if p.get("frequency") is not None else 2
    n = round(_f(p, "years", lo=0.0) * m)
    if n < 1:
        raise _bad("params.years: at least one coupon period.")
    cpn = face * cr / m
    t = np.arange(1, n + 1)
    cf = np.full(n, cpn)
    cf[-1] += face

    def price(y: float) -> float:
        return float(np.sum(cf / (1 + y / m) ** t))

    if (p.get("yield_rate") is None) == (p.get("price") is None):
        raise _bad("Give exactly one of params.yield_rate or params.price.")
    if p.get("price") is not None:
        target = _f(p, "price", lo=0.0)
        y = _root(lambda r: price(r) - target, -m * 0.99, 100.0)
    else:
        y = _f(p, "yield_rate", lo=-m)
    pr = price(y)
    disc = cf / (1 + y / m) ** t
    mac = float(np.sum(t * disc) / pr) / m
    mod = mac / (1 + y / m)
    conv = float(np.sum(t * (t + 1) * disc) / (pr * (1 + y / m) ** 2)) / m**2
    out = {
        "price": pr,
        "yield_rate": y,
        "coupon": cpn,
        "current_yield": cpn * m / pr,
        "macaulay_duration": mac,
        "modified_duration": mod,
        "convexity": conv,
        "dv01": mod * pr * 1e-4,
    }
    ctx.formula = (
        "P = sum C / (1 + y/m)^t + F / (1 + y/m)^n; Macaulay D = sum t PV_t / P / m (years); modified D / (1 + y/m); "
        "convexity sum t (t + 1) PV_t / (P (1 + y/m)^2 m^2); DV01 = D_mod P / 10000"
    )
    ctx.formatted = (
        f"Price {fmt_sig(pr, 10)}, yield {fmt_sig(y, 8)}, duration {fmt_sig(mac, 6)} years."
    )
    return out


# ------------------------------------------------------------------ cost_of_capital


@op(
    "cost_of_capital",
    (
        "rf",
        "beta",
        "market_return",
        "market_premium",
        "equity",
        "debt",
        "cost_of_debt",
        "tax_rate",
        "beta_unlevered",
    ),
)
def _wacc(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    tax = _f(p, "tax_rate", lo=0.0, strict=False, default=0.0)
    e = _f(p, "equity", lo=0.0, strict=False) if p.get("equity") is not None else None
    d = _f(p, "debt", lo=0.0, strict=False) if p.get("debt") is not None else None
    beta = None
    if p.get("beta_unlevered") is not None:
        if e is None or d is None or e == 0:
            raise _bad("beta_unlevered needs equity (> 0) and debt.")
        bu = _f(p, "beta_unlevered", strict=False)
        beta = bu * (1 + (1 - tax) * d / e)
        out["beta_levered"] = beta
    if p.get("beta") is not None:
        if beta is not None:
            raise _bad("Give beta or beta_unlevered, not both.")
        beta = _f(p, "beta", strict=False)
        if e is not None and d is not None and e > 0:
            out["beta_unlevered"] = beta / (1 + (1 - tax) * d / e)
    ke = None
    if beta is not None:
        rf = _f(p, "rf")
        mp = (
            _f(p, "market_premium")
            if p.get("market_premium") is not None
            else _f(p, "market_return") - rf
        )
        ke = rf + beta * mp
        out |= {"cost_of_equity": ke, "market_premium": mp}
    if e is not None and d is not None and p.get("cost_of_debt") is not None:
        if e + d == 0:
            raise _bad("equity + debt must be > 0.")
        if ke is None:
            raise _bad(
                "WACC needs the cost of equity: give rf, beta (or beta_unlevered) and the market return or premium."
            )
        kd = _f(p, "cost_of_debt", strict=False)
        v = e + d
        out |= {
            "wacc": e / v * ke + d / v * kd * (1 - tax),
            "weight_equity": e / v,
            "weight_debt": d / v,
            "after_tax_cost_of_debt": kd * (1 - tax),
        }
    if not out:
        raise _bad("Give rf and beta (CAPM), and equity, debt, cost_of_debt for the WACC.")
    ctx.formula = (
        "CAPM k_e = rf + beta (E[Rm] - rf); WACC = E/V k_e + D/V k_d (1 - t); "
        "Hamada beta_L = beta_U (1 + (1 - t) D / E)"
    )
    ctx.formatted = (
        "; ".join(f"{k} = {fmt_sig(v, 6)}" for k, v in out.items() if isinstance(v, float)) + "."
    )
    return out


# ------------------------------------------------------------------ black_scholes


def _bs(
    s: float, k: float, t: float, r: float, q: float, sig: float, kind: str
) -> dict[str, float]:
    st = sig * math.sqrt(t)
    d1 = (math.log(s / k) + (r - q + sig * sig / 2) * t) / st
    d2 = d1 - st
    dq, dr = math.exp(-q * t), math.exp(-r * t)
    if kind == "call":
        price = s * dq * norm.cdf(d1) - k * dr * norm.cdf(d2)
        delta = dq * norm.cdf(d1)
        theta = (
            -s * dq * norm.pdf(d1) * sig / (2 * math.sqrt(t))
            - r * k * dr * norm.cdf(d2)
            + q * s * dq * norm.cdf(d1)
        )
        rho = k * t * dr * norm.cdf(d2)
    else:
        price = k * dr * norm.cdf(-d2) - s * dq * norm.cdf(-d1)
        delta = -dq * norm.cdf(-d1)
        theta = (
            -s * dq * norm.pdf(d1) * sig / (2 * math.sqrt(t))
            + r * k * dr * norm.cdf(-d2)
            - q * s * dq * norm.cdf(-d1)
        )
        rho = -k * t * dr * norm.cdf(-d2)
    gamma = dq * norm.pdf(d1) / (s * st)
    vega = s * dq * norm.pdf(d1) * math.sqrt(t)
    return {"price": float(price), "delta": float(delta), "gamma": float(gamma), "vega": float(vega),
            "theta": float(theta), "rho": float(rho), "d1": d1, "d2": d2}  # fmt: skip


@op(
    "black_scholes",
    ("spot", "strike", "time", "rate", "volatility", "dividend_yield", "kind", "price"),
)
def _black_scholes(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    s, k, t = _f(p, "spot", lo=0.0), _f(p, "strike", lo=0.0), _f(p, "time", lo=0.0)
    r = _f(p, "rate", default=0.0)
    q = _f(p, "dividend_yield", default=0.0)
    kind = choice(p, "kind", ("call", "put"), "call")
    if (p.get("volatility") is None) == (p.get("price") is None):
        raise _bad(
            "Give exactly one of params.volatility or params.price (for the implied volatility)."
        )
    if p.get("price") is not None:
        target = _f(p, "price", lo=0.0)
        lo_b = (
            max(0.0, s * math.exp(-q * t) - k * math.exp(-r * t))
            if kind == "call"
            else max(0.0, k * math.exp(-r * t) - s * math.exp(-q * t))
        )
        hi_b = s * math.exp(-q * t) if kind == "call" else k * math.exp(-r * t)
        if not lo_b < target < hi_b:
            raise _bad(
                f"The price must lie between the no-arbitrage bounds {lo_b:.6g} and {hi_b:.6g}."
            )
        sig = _root(lambda v: _bs(s, k, t, r, q, v, kind)["price"] - target, 1e-6, 10.0)
    else:
        sig = _f(p, "volatility", lo=0.0)
    out: dict[str, Any] = _bs(s, k, t, r, q, sig, kind) | {"volatility": sig, "kind": kind}
    other = _bs(s, k, t, r, q, sig, "put" if kind == "call" else "call")["price"]
    out["parity_other"] = other
    ctx.formula = (
        "Black-Scholes-Merton with dividend yield q: d1 = (ln(S/K) + (r - q + s^2/2) T) / (s sqrt T), d2 = d1 - s sqrt T; "
        "call S e^-qT N(d1) - K e^-rT N(d2); Greeks per year and per unit of volatility; parity C - P = S e^-qT - K e^-rT"
    )
    ctx.formatted = f"{kind} {fmt_sig(out['price'], 10)}, delta {fmt_sig(out['delta'], 6)}."
    return out


# ------------------------------------------------------------------ depreciation


@op("depreciation", ("cost", "salvage", "life", "method", "factor"))
def _depreciation(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    cost = _f(p, "cost", lo=0.0)
    salv = _f(p, "salvage", lo=0.0, strict=False, default=0.0)
    if salv > cost:
        raise _bad("params.salvage cannot exceed cost.")
    n = integer(p, "life")
    if n > 200:
        raise _bad("params.life: at most 200 periods.")
    method = choice(
        p, "method", ("straight_line", "declining_balance", "sum_of_years"), "straight_line"
    )
    only(
        p,
        method,
        {"cost", "salvage", "life"} | ({"factor"} if method == "declining_balance" else set()),
        "method",
    )
    rows, book = [], cost
    syd = n * (n + 1) / 2
    fac = _f(p, "factor", lo=0.0, default=2.0) if method == "declining_balance" else 0.0
    for y in range(1, n + 1):
        if method == "straight_line":
            dep = (cost - salv) / n
        elif method == "sum_of_years":
            dep = (cost - salv) * (n - y + 1) / syd
        else:
            dep = book * fac / n
            sl_rest = (book - salv) / (n - y + 1)
            dep = max(dep, sl_rest)  # switch to straight line when it gives more
            dep = min(dep, book - salv)
        book -= dep
        rows.append([y, dep, cost - book, book])
    out = {
        "schedule": rows,
        "columns": ["period", "depreciation", "accumulated", "book_value"],
        "total": cost - book,
    }
    ctx.formula = (
        "straight line (C - S) / n; sum of years digits (C - S)(n - y + 1) / (n (n + 1) / 2); declining balance "
        "book x factor / n, switching to straight line on the rest when larger, never below the salvage value"
    )
    ctx.formatted = f"{method}: first period {fmt_sig(rows[0][1], 8)}."
    return out


# ------------------------------------------------------------------ break_even


@op("break_even", ("fixed_costs", "price", "variable_cost", "target_profit", "expected_units"))
def _break_even(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    fc = _f(p, "fixed_costs", lo=0.0, strict=False)
    pr, vc = _f(p, "price", lo=0.0), _f(p, "variable_cost", lo=0.0, strict=False)
    cm = pr - vc
    if cm <= 0:
        raise _bad("The price must exceed the variable cost: there is no break-even point.")
    tp = _f(p, "target_profit", strict=False, default=0.0)
    q = fc / cm
    out: dict[str, Any] = {
        "contribution_margin": cm,
        "contribution_margin_ratio": cm / pr,
        "break_even_units": q,
        "break_even_revenue": q * pr,
        "units_for_target": (fc + tp) / cm,
    }
    if p.get("expected_units") is not None:
        qe = _f(p, "expected_units", lo=0.0)
        prof = qe * cm - fc
        out |= {
            "profit": prof,
            "margin_of_safety": (qe - q) / qe,
            "operating_leverage": qe * cm / prof if prof else None,
        }
    ctx.formula = (
        "Q* = F / (p - v); revenue p Q*; units for a profit (F + target) / (p - v); safety (Q - Q*) / Q; "
        "DOL = Q (p - v) / profit"
    )
    ctx.formatted = f"Break-even {fmt_sig(q, 8)} units."
    return out


# ------------------------------------------------------------------ investment_appraisal


@op("investment_appraisal", ("cash_flows", "rate", "reinvestment_rate"))
def _appraisal(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    cf = _flows(p)
    r = _f(p, "rate", lo=-1.0)
    rr = _f(p, "reinvestment_rate", lo=-1.0, default=r)
    n = cf.size - 1
    disc = cf / (1 + r) ** np.arange(cf.size)
    npv = float(disc.sum())
    irr = _irr(cf)
    neg, pos = np.where(cf < 0, cf, 0.0), np.where(cf > 0, cf, 0.0)
    pv_out = -float(np.sum(neg / (1 + r) ** np.arange(cf.size)))
    fv_in = float(np.sum(pos * (1 + rr) ** (n - np.arange(cf.size))))
    mirr = (fv_in / pv_out) ** (1 / n) - 1 if pv_out > 0 and fv_in > 0 else None

    def payback(v: np.ndarray) -> float | None:
        c = np.cumsum(v)
        if c[-1] < 0:
            return None
        k = int(np.argmax(c >= 0))
        if k == 0:
            return 0.0
        return float(k - 1 + (-c[k - 1]) / v[k])

    out = {
        "npv": npv,
        "irr": irr,
        "mirr": mirr,
        "payback": payback(cf),
        "discounted_payback": payback(disc),
        "profitability_index": (npv + pv_out) / pv_out if pv_out > 0 else None,
        "present_values": disc.tolist(),
    }
    signs = np.sign(cf[cf != 0])
    if int(np.sum(signs[1:] != signs[:-1])) > 1:
        ctx.warn(
            "The cash flows change sign more than once: there may be several IRRs (the one nearest 0 is given); use NPV or MIRR."
        )
    ctx.formula = (
        "NPV = sum CF_t / (1 + r)^t; IRR: NPV = 0; MIRR = (FV of inflows at the reinvestment rate / PV of outflows)^(1/n) - 1; "
        "payback: first period with cumulative flow >= 0, linear within the period; PI = PV of inflows / PV of outflows"
    )
    ctx.formatted = f"NPV {fmt_sig(npv, 10)}, IRR {fmt_sig(irr, 8) if irr is not None else 'none'}."
    return out


# ------------------------------------------------------------------ rates_annuities

_RA_MODES = {
    "convert": {"rate", "periods_per_year", "to"},
    "real_rate": {"rate", "inflation"},
    "annuity": {"payment", "rate", "periods", "growth", "due"},
    "perpetuity": {"payment", "rate", "growth", "due"},
}


@op("rates_annuities", set().union(*_RA_MODES.values()) | {"mode"})
def _rates(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mode = choice(p, "mode", tuple(_RA_MODES))
    only(p, mode, _RA_MODES[mode])
    if mode == "convert":
        r = _f(p, "rate", lo=-1.0)
        m = integer(p, "periods_per_year") if p.get("periods_per_year") is not None else 12
        to = choice(p, "to", ("effective", "nominal"), "effective")
        if to == "effective":
            out: dict[str, Any] = {
                "effective": (1 + r / m) ** m - 1,
                "continuous": m * math.log1p(r / m),
                "periodic": r / m,
            }
            ctx.formula = "effective = (1 + j/m)^m - 1 from the nominal j; continuous m ln(1 + j/m)"
        else:
            j = m * ((1 + r) ** (1 / m) - 1)
            out = {"nominal": j, "periodic": j / m, "continuous": math.log1p(r)}
            ctx.formula = (
                "nominal j = m ((1 + i)^(1/m) - 1) from the effective i; continuous ln(1 + i)"
            )
    elif mode == "real_rate":
        r, inf = _f(p, "rate", lo=-1.0), _f(p, "inflation", lo=-1.0)
        out = {"real_rate": (1 + r) / (1 + inf) - 1, "approximate": r - inf}
        ctx.formula = (
            "Fisher: (1 + nominal) = (1 + real)(1 + inflation); approximation nominal - inflation"
        )
    else:
        c, r = _f(p, "payment", strict=False), _f(p, "rate", lo=-1.0)
        g = _f(p, "growth", lo=-1.0, default=0.0)
        due = p.get("due", False)
        if not isinstance(due, bool):
            raise _bad("params.due: true (payments at the start of each period) or false.")
        if mode == "perpetuity":
            if r <= g:
                raise _bad("A perpetuity needs rate > growth.")
            pv = c / (r - g)
            out = {"present_value": pv * (1 + r) if due else pv}
            ctx.formula = "growing perpetuity PV = C / (r - g), times (1 + r) if due"
        else:
            n = integer(p, "periods")
            pv = (
                c * n / (1 + r)
                if abs(r - g) < 1e-15
                else c / (r - g) * (1 - ((1 + g) / (1 + r)) ** n)
            )
            if due:
                pv *= 1 + r
            out = {"present_value": pv, "future_value": pv * (1 + r) ** n}
            ctx.formula = (
                "growing annuity PV = C / (r - g) (1 - ((1 + g)/(1 + r))^n) (C n / (1 + r) when r = g); "
                "FV = PV (1 + r)^n; due: times (1 + r)"
            )
    ctx.formatted = "; ".join(f"{k} = {fmt_sig(v, 10)}" for k, v in out.items()) + "."
    return out
