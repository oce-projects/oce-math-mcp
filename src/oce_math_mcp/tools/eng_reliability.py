"""eng_calc: reliability, maintenance and production, level 49 (D163).

Exponential and Weibull laws; block diagrams with series, parallel and k-out-of-n; steady availability; Poisson
spares; replacement by age from the renewal theorem, minimised numerically; Wilson's lot with Poisson-normal safety
stock; takt, line balance and OEE; performance level of ISO 13849-1 from the probability of dangerous failure per hour
and the simplified formulas for one and two channels.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from ..envelope import Ctx
from .eng_base import choice, fmt_sig, integer, need
from .eng_design import number, op, share, table
from .eng_llm import _bad, _opt


@op(
    "component_reliability",
    ("mtbf", "shape", "scale", "time", "target", "failures", "units", "hours", "confidence"),
)
def _component(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    b = number(p, "shape", None, 1.0)
    if p.get("hours") is not None:  # test: total time and failures
        from scipy.stats import chi2

        total, k = (
            need(p, "hours", None) * number(p, "units", None, 1.0),
            int(_opt(p, "failures", None, 0.0)),
        )
        cl = share(p, "confidence", 0.9)
        eta = total / k if k else total / (float(chi2.ppf(cl, 2)) / 2)
        out |= {"mtbf_lower": 2 * total / float(chi2.ppf(cl, 2 * k + 2)), "test_hours": total}
        if k:
            out["mtbf"] = eta
    elif p.get("scale") is not None:
        eta = need(p, "scale", None)
    else:
        eta = need(p, "mtbf", None) / math.gamma(1 + 1 / b)
    mean = eta * math.gamma(1 + 1 / b)
    text = (
        f"Mean life {fmt_sig(mean)} h"
        if "mtbf_lower" not in out
        else (
            f"MTBF at least {fmt_sig(out['mtbf_lower'])} h ({fmt_sig(100 * share(p, 'confidence', 0.9), 4)} "
            "% confidence)"
        )
    )
    if "mtbf_lower" not in out:
        out |= {
            "mean_life": mean,
            "scale": eta,
            "shape": b,
            "median_life": eta * math.log(2) ** (1 / b),
        }
    if p.get("time") is not None:
        t = need(p, "time", None)
        r = math.exp(-((t / eta) ** b))
        out |= {
            "reliability": r,
            "failure_probability": -math.expm1(-((t / eta) ** b)),
            "failure_rate": b / eta * (t / eta) ** (b - 1),
        }
        text += f"; survives {fmt_sig(t)} h with probability {fmt_sig(100 * r)} %"
    if p.get("target") is not None:
        out["time_for_target"] = eta * (-math.log(share(p, "target"))) ** (1 / b)
        text += f"; {fmt_sig(100 * share(p, 'target'))} % survive to {fmt_sig(out['time_for_target'])} h"
    ctx.formula = (
        "R(t) = exp(-(t/eta)^b), mean = eta Gamma(1 + 1/b), b = 1: constant rate 1/MTBF; test: MTBF >= "
        "2 T / chi2(confidence; 2 k + 2)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Hours, or any one unit of time, everywhere. An MTBF of 100,000 h does not mean that a unit "
        "lasts 100,000 h: by then 63 % have failed."
    )
    return out


def _block(v: Any, path: str, depth: int = 0) -> float:
    example = '{"block": {"series": [0.99, {"parallel": [0.9, 0.9]}, {"k": 2, "of": [0.95, 0.95, 0.95]}]}}'
    if depth > 20:
        raise _bad("The blocks are nested too deeply.")
    if isinstance(v, dict):
        kind = next((k for k in ("series", "parallel", "of") if k in v), None)
        if (
            kind is None
            or set(v) - {kind, "k"}
            or not isinstance(v[kind], list)
            or not 1 <= len(v[kind]) <= 200
        ):
            raise _bad(
                f"{path}: series, parallel, or k with of, and a list of reliabilities or blocks.",
                example,
            )
        rs = [_block(x, f"{path}.{kind}", depth + 1) for x in v[kind]]
        if kind == "series":
            return math.prod(rs)
        need_k = 1 if kind == "parallel" else integer(v, "k")
        if need_k > len(rs):
            raise _bad(f"{path}: k is larger than the number of units.", example)
        dist = [1.0]  # probability of having j units working
        for r in rs:
            dist = [
                (dist[j] * (1 - r) if j < len(dist) else 0.0) + (dist[j - 1] * r if j else 0.0)
                for j in range(len(dist) + 1)
            ]
        return math.fsum(dist[need_k:])
    x = need({"block": v}, "block", None, positive=False)
    if not 0 <= x <= 1:
        raise _bad(f"{path}: a reliability or an availability is between 0 and 1.", example)
    return x


@op("system_reliability", ("block", "common_cause"))
def _system(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("block") is None:
        raise _bad(
            "Missing params.block.", '{"block": {"series": [0.99, {"parallel": [0.9, 0.9]}]}}'
        )
    r = _block(p["block"], "params.block")
    c = _opt(p, "common_cause", None, 0.0)
    if c > 1:
        raise _bad("params.common_cause is a probability.")
    r *= 1 - c
    out: dict[str, Any] = {
        "reliability": r,
        "failure_probability": 1 - r,
        "downtime_hours_per_year": (1 - r) * 8760,
    }
    ctx.formula = (
        "series: product; k of n: probability that at least k units work, also with different units; "
        "all multiplied by (1 - common cause)"
    )
    ctx.formatted = (
        f"Reliability {100 * r:.6g} %; read as an availability: "
        f"{fmt_sig(out['downtime_hours_per_year'])} h a year out of service."
    )
    if not c:
        ctx.warn(
            "Independent failures: one power line, one room or one software fault stops the copies "
            "together. Give common_cause."
        )
    return out


@op("availability", ("mtbf", "mttr", "logistic_delay", "target", "preventive_hours", "period"))
def _availability(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m, r = need(p, "mtbf", None), need(p, "mttr", None) + _opt(p, "logistic_delay", None, 0.0)
    a = m / (m + r)
    plan = _opt(p, "preventive_hours", None, 0.0) / number(p, "period", None, 8760.0)
    if plan >= 1:
        raise _bad("params.preventive_hours is longer than the period.")
    a *= 1 - plan
    out: dict[str, Any] = {
        "availability": a,
        "downtime_hours_per_year": (1 - a) * 8760,
        "failures_per_year": 8760 * a / m,
    }
    text = (
        f"Availability {100 * a:.6g} %, {fmt_sig(out['downtime_hours_per_year'])} h a year out of "
        f"service, {fmt_sig(out['failures_per_year'], 3)} failures a year"
    )
    if p.get("target") is not None:
        t = share(p, "target")
        out["mttr_allowed"] = m * (1 - t) / t
        n = math.ceil(math.log(1 - t) / math.log(1 - a) - 1e-9) if a < 1 and t < 1 else 1
        out["units_in_parallel"] = max(n, 1)
        text += (
            f"; for {100 * t:.6g} %: repairs within {fmt_sig(out['mttr_allowed'])} h, or {max(n, 1)} "
            "independent unit(s) in parallel"
        )
    ctx.formula = (
        "A = MTBF / (MTBF + MTTR); planned stops reduce it; copies in parallel 1 - (1 - A)^n"
    )
    ctx.formatted = text + "."
    return out


@op("spare_parts", ("failure_rate", "mtbf", "units", "period", "service_level"))
def _spares(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    rate = (
        need(p, "failure_rate", None)
        if p.get("failure_rate") is not None
        else 1 / need(p, "mtbf", None)
    )
    mean = rate * number(p, "units", None, 1.0) * need(p, "period", None)
    goal = share(p, "service_level", 0.95)
    if goal >= 1 or mean > 1e6:
        raise _bad("params.service_level is below 1, and the expected demand at most a million.")
    from scipy.stats import poisson

    n = int(poisson.ppf(goal, mean))
    out = {
        "expected_failures": mean,
        "spares": n,
        "probability_enough": float(poisson.cdf(n, mean)),
        "probability_enough_with_one_less": float(poisson.cdf(n - 1, mean)),
    }
    ctx.formula = (
        "Poisson demand with mean = rate x units x period; the smallest stock with P(demand <= stock) "
        ">= service level"
    )
    ctx.formatted = (
        f"{n} spare(s): enough with probability {fmt_sig(100 * out['probability_enough'], 4)} % "
        f"({fmt_sig(mean, 4)} failures expected)."
    )
    return out


@op("replacement_age", ("shape", "scale", "cost_planned", "cost_failure"))
def _replace(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    b, eta, cp, cf = (
        need(p, "shape", None),
        need(p, "scale", None),
        need(p, "cost_planned", None),
        need(p, "cost_failure", None),
    )
    never = cf / (eta * math.gamma(1 + 1 / b))
    if b <= 1 or cf <= cp:
        ctx.formula = "no wear (shape <= 1) or a failure that costs no more than the planned change"
        ctx.formatted = (
            f"Planned replacement does not pay: run to failure, {fmt_sig(never)} for each hour."
        )
        return {
            "replace_at": None,
            "cost_rate": never,
            "cost_rate_run_to_failure": never,
            "saving": 0.0,
        }
    t = np.geomspace(1e-3, 10, 40001) * eta
    r = np.exp(-((t / eta) ** b))
    up = t[0] + np.concatenate([[0.0], np.cumsum((r[1:] + r[:-1]) / 2 * np.diff(t))])
    c = (cp * r + cf * (1 - r)) / up
    i = int(np.argmin(c))
    best = float(c[i])
    out: dict[str, Any] = {
        "replace_at": float(t[i]) if best < never * (1 - 1e-6) else None,
        "cost_rate": min(best, never),
        "cost_rate_run_to_failure": never,
        "saving": max(1 - best / never, 0.0),
        "reliability_at_replacement": float(r[i]),
    }
    ctx.formula = (
        "cost rate (Cp R(T) + Cf (1 - R(T))) / integral of R from 0 to T, minimised over T"
    )
    ctx.formatted = (
        (
            f"Replace after {fmt_sig(float(t[i]), 4)} h: {fmt_sig(best, 4)} an hour against "
            f"{fmt_sig(never, 4)} running to failure ({fmt_sig(100 * out['saving'], 3)} % less)."
        )
        if out["replace_at"]
        else "Planned replacement does not pay: run to failure."
    )
    return out


@op(
    "inventory_lot",
    (
        "demand",
        "order_cost",
        "unit_cost",
        "holding_rate",
        "lead_time",
        "demand_deviation",
        "service_level",
        "periods_per_year",
    ),
)
def _lot(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    d, s = need(p, "demand", None), need(p, "order_cost", None)
    h = need(p, "unit_cost", None) * need(p, "holding_rate", None)
    q = math.sqrt(2 * d * s / h)
    out: dict[str, Any] = {
        "lot": q,
        "orders_per_year": d / q,
        "yearly_cost": math.sqrt(2 * d * s * h),
    }
    text = (
        f"Order {fmt_sig(q)} at a time, {fmt_sig(d / q, 4)} orders a year, {fmt_sig(out['yearly_cost'])} "
        "a year for ordering and holding"
    )
    if p.get("lead_time") is not None:
        n = number(p, "periods_per_year", None, 365.0)
        lead = need(p, "lead_time", None)
        safe = 0.0
        if p.get("demand_deviation") is not None:
            from scipy.stats import norm

            g = share(p, "service_level", 0.95)
            if g >= 1:
                raise _bad("params.service_level is below 1.")
            safe = (
                max(float(norm.ppf(g)), 0.0) * need(p, "demand_deviation", None) * math.sqrt(lead)
            )
        out |= {"safety_stock": safe, "reorder_point": d / n * lead + safe}
        text += f"; reorder at {fmt_sig(out['reorder_point'])} (safety stock {fmt_sig(safe)})"
    ctx.formula = (
        "Q = sqrt(2 D S / (i c)); reorder point = demand in the lead time + z sigma sqrt(lead time)"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Demand per year; lead_time and demand_deviation in the same period (days, with periods_per_year 365)."
    )
    return out


@op(
    "line_cycle",
    (
        "available_time",
        "demand",
        "task_times",
        "planned_time",
        "downtime",
        "ideal_cycle",
        "pieces",
        "good_pieces",
    ),
)
def _line(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    parts: list[str] = []
    if p.get("demand") is not None:
        takt = need(p, "available_time", "time") / need(p, "demand", None)
        out["takt_time"] = takt
        parts.append(f"one piece every {fmt_sig(takt)} s")
        if p.get("task_times") is not None:
            tasks = [
                r[0]
                for r in table(
                    {
                        "t": [[x] for x in p["task_times"]]
                        if isinstance(p["task_times"], list)
                        else None
                    },
                    "t",
                    ("time",),
                    '{"task_times": [25, 40, 18, 32]}',
                )
            ]
            if max(tasks) > takt:
                ctx.warn(
                    "A task is longer than the takt time: it needs two machines in parallel or a split."
                )
            stations: list[list[float]] = [[]]
            for t in tasks:
                if stations[-1] and math.fsum(stations[-1]) + t > takt * (1 + 1e-12):
                    stations.append([])
                stations[-1].append(t)
            slow = max(math.fsum(s) for s in stations)
            out |= {
                "stations_minimum": math.ceil(math.fsum(tasks) / takt - 1e-9),
                "stations": stations,
                "cycle_time": slow,
                "balance_efficiency": math.fsum(tasks) / (len(stations) * slow),
            }
            parts.append(
                f"{len(stations)} stations in this order, cycle {fmt_sig(slow)} s, balance "
                f"{fmt_sig(100 * out['balance_efficiency'], 3)} %"
            )
    if p.get("planned_time") is not None:
        plan, stop = need(p, "planned_time", "time"), _opt(p, "downtime", "time", 0.0)
        n, good = need(p, "pieces", None), need(p, "good_pieces", None)
        if good > n or stop >= plan:
            raise _bad("good_pieces is at most pieces, and downtime is shorter than planned_time.")
        a, f, q = (plan - stop) / plan, need(p, "ideal_cycle", "time") * n / (plan - stop), good / n
        out |= {"availability": a, "performance": f, "quality": q, "oee": a * f * q}
        parts.append(
            f"OEE {fmt_sig(100 * a * f * q, 4)} % = {fmt_sig(100 * a, 4)} % x {fmt_sig(100 * f, 4)} % x "
            f"{fmt_sig(100 * q, 4)} %"
        )
        if f > 1:
            ctx.warn("Performance above 100 %: the ideal cycle is too long.")
    if not parts:
        raise _bad(
            "Give available_time and demand (takt), or planned_time, ideal_cycle, pieces and good_pieces (OEE)."
        )
    text = "; ".join(parts) + "."
    ctx.units = {"takt_time": "s", "cycle_time": "s"}
    ctx.formula = (
        "takt = available time / demand; balance = sum(tasks) / (stations x cycle); OEE = availability "
        "x performance x quality"
    )
    ctx.formatted = text[0].upper() + text[1:]
    return out


_YEAR = 8760.0  # hours
_LEVELS = "abcde"


def _pfh_range(pfh: float) -> tuple[str | None, str | None]:
    for top, name, sil in (
        (1e-7, "e", "SIL 3"),
        (1e-6, "d", "SIL 2"),
        (3e-6, "c", "SIL 1"),
        (1e-5, "b", "SIL 1"),
        (1e-4, "a", None),
    ):
        if pfh < top:
            return name, sil
    return None, None


def _category_pfh(p: dict[str, Any], ctx: Ctx) -> tuple[float, float, str]:
    """PFHd, MTTFd used (years) and best level of a category of ISO 13849-1.

    Designated architectures with 2 % of common causes and 20 years. Checked against 22 examples of the
    IFA Report 2/2017e (D181).
    """
    cat = choice({"category": str(p["category"])}, "category", ("B", "1", "2", "3", "4"))
    for key in ("beta", "test_interval"):
        if p.get(key) is not None:
            raise _bad(
                f"params.{key} belongs to the formula of IEC 62061: leave it out with a category."
            )
    want = 2 if cat in "34" else 1
    if p.get("channels") is not None and integer(p, "channels") != want:
        raise _bad(f"params.channels: category {cat} has {want}. Leave channels out.")
    if want == 1 and p.get("mttf_d_2") is not None:
        raise _bad(f"params.mttf_d_2: category {cat} has one channel.")
    cap = {"B": 27.0, "4": 2500.0}.get(cat, 100.0)
    years = min(need(p, "mttf_d", None), cap)
    if p.get("mttf_d_2") is not None:
        other = min(need(p, "mttf_d_2", None), cap)
        years = 2 / 3 * (years + other - 1 / (1 / years + 1 / other))
    if years < 3:
        raise _bad("params.mttf_d: a channel below 3 years cannot be used for a safety function.")
    if cat in "14" and years < 30:
        raise _bad(f"params.mttf_d: category {cat} needs at least 30 years in each channel.")
    late = max(0, math.ceil((_opt(p, "mission_time", None, 20.0) - 20) / 5 - 1e-9))
    if cat in "B1":
        if p.get("dc") is not None:
            raise _bad(f"params.dc: category {cat} has no diagnosis. Leave dc out.")
        return 1 / (years * _YEAR), years, "b" if cat == "B" else "c"
    dc, least = need(p, "dc", None), 0.99 if cat == "4" else 0.60
    if dc >= 1:
        raise _bad("params.dc, the diagnostic coverage, is a share below 1.")
    if dc < least - 0.05 - 1e-9:
        raise _bad(f"params.dc: category {cat} needs a diagnostic coverage of at least {least}.")
    if dc < least:
        ctx.warn(
            f"dc is below {least}: accepted only within the tolerance of 0.05 of the standard."
        )
    if cat == "2":
        if p.get("mttf_d_test") is None:
            ctx.warn(
                "Category 2: assumed that the test channel has at least half the MTTFd of the function. "
                "Give mttf_d_test."
            )
        else:
            years = min(years, 2 * need(p, "mttf_d_test", None))
            if years < 3:
                raise _bad("params.mttf_d_test: too low, the channel counts less than 3 years.")
        ctx.warn(
            "Category 2: the test runs at least 100 times more often than the demand, or at once with it."
        )
        lam, dc = 1 / (years * _YEAR), min(dc, 0.90)
        x = 20 / years  # the test equipment as unreliable as the function, itself not tested
        blind = 1 + math.expm1(-x) / x
        pfh = lam * (1 - dc + dc * (blind + 0.02))
    else:
        lam = 1 / (years * _YEAR)
        single = 0.98 * lam
        first = 2 * (1 - dc) * single
        k = (first + single) * 20 * _YEAR
        pfh = first / (first + single) * (1 + math.expm1(-k) / k) * single + 0.02 * lam
    return pfh * (1 + 0.15 * late), years, "d" if cat == "2" else "e"


@op(
    "safety_function",
    (
        "category",
        "channels",
        "mttf_d",
        "mttf_d_2",
        "mttf_d_test",
        "dc",
        "ccf_score",
        "beta",
        "test_interval",
        "mission_time",
        "pfh_parts",
        "pl_parts",
        "required",
    ),
)
def _safety(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    best: str | None = None
    missing = "category (B, 1, 2, 3 or 4)"
    refused = ""
    out: dict[str, Any] = {}
    if p.get("pfh_parts") is not None:
        raw = p["pfh_parts"]
        if not isinstance(raw, list) or not raw:
            raise _bad(
                "params.pfh_parts: the probabilities of dangerous failure per hour of sensor, logic and actuator."
            )
        pfh = math.fsum(need({"pfh": v}, "pfh", None) for v in raw)
        missing = "pl_parts, the performance level of each part"
        if p.get("pl_parts") is not None:
            parts = p["pl_parts"]
            if not isinstance(parts, list) or len(parts) != len(raw):
                raise _bad("params.pl_parts: one level for each of pfh_parts.")
            if any(not isinstance(v, str) or v not in tuple(_LEVELS) for v in parts):
                raise _bad("params.pl_parts: each is a, b, c, d or e.")
            best, missing = min(parts), ""
        ctx.formula = (
            "PFHd = sum of the parts; the level is at most the lowest of the parts (ISO 13849-1)"
        )
    elif p.get("category") is not None:
        pfh, out["mttf_d_used"], best = _category_pfh(p, ctx)
        missing = ""
        if best in "de":
            if p.get("ccf_score") is None:
                missing = "ccf_score (common causes, at least 65 points of annex F)"
            elif need(p, "ccf_score", None, positive=False) < 65:
                refused = "common causes below 65 points"
        ctx.formula = (
            "designated architectures of ISO 13849-1, 20 years, 2 % common causes; MTTFd of a channel at most "
            "100 years (B 27, category 4 2500); two channels 2/3 (M1 + M2 - 1/(1/M1 + 1/M2)); best level: B b, "
            "1 c, 2 d, 3 and 4 e"
        )
    else:
        l1 = 1 / (need(p, "mttf_d", None) * _YEAR)
        dc = _opt(p, "dc", None, 0.0)
        if dc >= 1:
            raise _bad("params.dc, the diagnostic coverage, is a share below 1.")
        if integer(p, "channels") == 1:
            pfh = l1 * (1 - dc)
        elif p["channels"] == 2:
            l2 = 1 / (number(p, "mttf_d_2", None, need(p, "mttf_d", None)) * _YEAR)
            b, t1, t2 = (
                _opt(p, "beta", None, 0.02),
                number(p, "mission_time", None, 20.0) * _YEAR,
                number(p, "test_interval", None, 1.0),
            )
            # IEC 62061, architecture D: two channels with diagnosis
            pfh = (1 - b) ** 2 * (l1 * l2 * 2 * dc * t2 / 2 + l1 * l2 * (1 - dc) * t1) + b * (
                l1 + l2
            ) / 2
        else:
            raise _bad("params.channels is 1 or 2.")
        ctx.formula = (
            "one channel l (1 - DC); two channels (1 - b)^2 (l1 l2 DC T2 + l1 l2 (1 - DC) T1) + b (l1 + "
            "l2)/2 (IEC 62061, architecture D); MTTF_d in years, test_interval in hours, mission_time in years"
        )
    found, sil = _pfh_range(pfh)
    level = None if found is None or best is None or missing or refused else min(found, best)
    out = {"pfh_d": pfh, "pfh_range": found, "sil_range": sil, "performance_level": level, **out}
    text = f"Probability of dangerous failure {fmt_sig(pfh)} per hour, in the range of level {found or 'none'}"
    if level is not None:
        text += f"; performance level {level}"
    elif refused:
        text += f"; no performance level: {refused}"
    elif missing:
        text += f"; the performance level is not decided: give {missing}"
    if p.get("required") is not None:
        want = choice(p, "required", tuple(_LEVELS))
        # a level that the number or the architecture cannot give is excluded even with data missing
        top = None if found is None or refused else min(found, best or "e")
        if top is None or top < want:
            out["reached"] = False
        else:
            out["reached"] = None if missing else True
        word = {True: "reached", False: "NOT reached", None: "not decided"}[out["reached"]]
        text += f"; required {want}: {word}"
    ctx.formatted = text + "."
    ctx.warn(
        "Software, systematic failures and validation decide the level too. A safety function is designed "
        "and validated by qualified people, never by this number alone."
    )
    return out


@op(
    "backup_plan",
    (
        "data",
        "daily_change",
        "keep_fulls",
        "daily_kept",
        "compression",
        "rate",
        "window",
        "copies",
        "restore_rate",
    ),
)
def _backup(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    size = need(p, "data", "data")
    change = share(p, "daily_change", 0.03)
    comp = number(p, "compression", None, 1.0)
    full = size / comp
    daily = size * change / comp
    fulls = integer({"keep_fulls": p.get("keep_fulls", 4)}, "keep_fulls")
    days = _opt(p, "daily_kept", None, 7 * float(fulls))
    copies = number(p, "copies", None, 1.0)
    out: dict[str, Any] = {
        "full_size": full,
        "daily_size": daily,
        "space": (fulls * full + days * daily) * copies,
    }
    text = (
        f"Full copy {fmt_sig(full / 1e9)} GB, daily {fmt_sig(daily / 1e9)} GB, space "
        f"{fmt_sig(out['space'] / 1e12)} TB"
    )
    if p.get("rate") is not None:
        v = need(p, "rate", "data_rate")
        out |= {"full_hours": size / v / 3600, "daily_hours": size * change / v / 3600}
        out["restore_hours"] = size / number(p, "restore_rate", "data_rate", v) / 3600
        text += (
            f"; full in {fmt_sig(out['full_hours'], 4)} h, daily in {fmt_sig(out['daily_hours'], 4)} h, "
            f"restore in {fmt_sig(out['restore_hours'], 4)} h"
        )
        if p.get("window") is not None:
            out["fits_window"] = out["full_hours"] * 3600 <= need(p, "window", "time")
            if not out["fits_window"]:
                ctx.warn(
                    "The full copy does not fit in the window: more speed, or synthetic full copies."
                )
    ctx.units = {"full_size": "B", "daily_size": "B", "space": "B"} | {
        k: "h" for k in ("full_hours", "daily_hours", "restore_hours")
    }
    ctx.formula = "space = (full copies x size + days x daily change) / compression x copies; time = data / rate"
    ctx.formatted = text + "."
    ctx.warn(
        "RAID is not a backup. Three copies, two kinds of support, one elsewhere; and a restore that was tried."
    )
    return out
