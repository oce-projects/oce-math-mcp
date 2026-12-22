"""eng_calc: optimization and operations research, level 20 (D129).

Exact algorithms with a certificate where one exists. Sources: R. K. Ahuja, T. L. Magnanti,
J. B. Orlin, Network Flows (1993): Dijkstra, Bellman-Ford with negative cycles, Edmonds-Karp and the
minimum cut, Kruskal; F. S. Hillier, G. J. Lieberman, Introduction to Operations Research, 10th ed.
(2015): transportation problem with dummy rows or columns, assignment (Hungarian method, here
scipy linear_sum_assignment), 0-1, bounded and unbounded knapsack by dynamic programming, CPM and
PERT; J. Nocedal, S. J. Wright, Numerical Optimization, 2nd ed. (2006), ch. 12 and 16: KKT
conditions of a convex quadratic program, solved here by enumeration of active sets (exact for the
small problems this tool takes). Linear programs of the transportation problem use HiGHS
(scipy linprog); `math_numeric.linprog` stays the general LP and MILP tool.
"""

from __future__ import annotations

import heapq
import itertools
import math
from collections import deque
from typing import Any, cast

import numpy as np
from scipy.optimize import linear_sum_assignment, linprog

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import choice, fmt_sig, op

_MAX_NODES = 2000
_MAX_DP = 2_000_000


def _bad(msg: str, example: str | None = None) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _isnum(v: Any) -> bool:
    return isinstance(v, int | float) and not isinstance(v, bool) and math.isfinite(v)


def _matrix(p: dict[str, Any], key: str) -> np.ndarray:
    v = p.get(key)
    if (
        not isinstance(v, list)
        or not v
        or not all(isinstance(r, list) and r and all(_isnum(x) for x in r) for r in v)
        or len({len(r) for r in v}) != 1
    ):
        raise _bad(
            f"params.{key}: a matrix as a list of rows of numbers.", '{"cost": [[4, 6], [5, 3]]}'
        )
    return np.array(v, dtype=float)


def _vector(p: dict[str, Any], key: str, *, nonneg: bool = True) -> np.ndarray:
    v = p.get(key)
    if not isinstance(v, list) or not v or not all(_isnum(x) for x in v):
        raise _bad(f"params.{key}: a list of numbers.")
    a = np.array(v, dtype=float)
    if nonneg and np.any(a < 0):
        raise _bad(f"params.{key}: values must be >= 0.")
    return a


def _bool(p: dict[str, Any], key: str, default: bool) -> bool:
    v = p.get(key, default)
    if not isinstance(v, bool):
        raise _bad(f"params.{key}: true or false.")
    return v


def _edges(p: dict[str, Any], what: str) -> tuple[list[tuple[Any, Any, float]], list[Any]]:
    v = p.get("edges")
    if not isinstance(v, list) or not v:
        raise _bad(
            f"params.edges: list of [from, to, {what}]; nodes are numbers or names.",
            '{"edges": [["A", "B", 4]]}',
        )
    out, nodes = [], {}
    for e in v:
        if (
            not isinstance(e, list)
            or len(e) != 3
            or not all(isinstance(x, str | int) and not isinstance(x, bool) for x in e[:2])
            or not _isnum(e[2])
        ):
            raise _bad(f"params.edges: each edge is [from, to, {what}].")
        out.append((e[0], e[1], float(e[2])))
        nodes.setdefault(e[0], None)
        nodes.setdefault(e[1], None)
    if len(nodes) > _MAX_NODES:
        raise _bad(f"At most {_MAX_NODES} nodes.")
    return out, list(nodes)


def _node(p: dict[str, Any], key: str, nodes: list[Any]) -> Any:
    v = p.get(key)
    if v not in nodes:
        raise _bad(f"params.{key}: a node of the edges.")
    return v


# ------------------------------------------------------------------ transportation


@op("transportation", ("supply", "demand", "cost", "maximize"))
def _transportation(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    s, d, c = _vector(p, "supply"), _vector(p, "demand"), _matrix(p, "cost")
    if c.shape != (s.size, d.size):
        raise _bad(f"params.cost must be {s.size} x {d.size} (supply rows, demand columns).")
    mx = _bool(p, "maximize", False)
    gap = float(s.sum() - d.sum())
    dummy = None
    if abs(gap) > 1e-9 * max(1.0, float(s.sum())):
        if gap > 0:
            d, c, dummy = np.append(d, gap), np.hstack([c, np.zeros((s.size, 1))]), "demand"
        else:
            s, c, dummy = np.append(s, -gap), np.vstack([c, np.zeros((1, d.size))]), "supply"
    m, n = c.shape
    a_eq = np.zeros((m + n, m * n))
    for i in range(m):
        a_eq[i, i * n : (i + 1) * n] = 1
    for j in range(n):
        a_eq[m + j, j::n] = 1
    res = linprog(
        -c.ravel() if mx else c.ravel(),
        A_eq=a_eq,
        b_eq=np.concatenate([s, d]),
        bounds=(0, None),
        method="highs",
    )
    if res.status != 0:
        raise ToolError("COMPUTATION_FAILED", f"HiGHS did not solve the problem: {res.message}")
    x = np.asarray(res.x).reshape(m, n)
    x[np.abs(x) < 1e-9] = 0.0
    dual = np.asarray(cast(Any, res).eqlin.marginals)
    out: dict[str, Any] = {
        "plan": x.tolist(),
        "total_cost": float((c * x).sum()),
        "dummy": dummy,
        "dummy_amount": abs(gap) if dummy else 0.0,
        "u": (-dual[:m] if mx else dual[:m]).tolist(),
        "v": (-dual[m:] if mx else dual[m:]).tolist(),
    }
    ctx.formula = (
        "min (or max) sum c_ij x_ij, sum_j x_ij = s_i, sum_i x_ij = d_j, x >= 0, a dummy row or column of "
        "cost 0 balances the totals; HiGHS; u_i, v_j are the dual prices (u_i + v_j <= c_ij)"
    )
    ctx.formatted = f"Total {'value' if mx else 'cost'} {fmt_sig(out['total_cost'], 8)}."
    return out


# ------------------------------------------------------------------ assignment


@op("assignment", ("cost", "maximize"))
def _assignment(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    c = _matrix(p, "cost")
    mx = _bool(p, "maximize", False)
    rows, cols = linear_sum_assignment(c, maximize=mx)
    pairs = [[int(r) + 1, int(k) + 1] for r, k in zip(rows, cols, strict=True)]
    out = {
        "pairs": pairs,
        "total": float(c[rows, cols].sum()),
        "unassigned_rows": [],
        "unassigned_columns": [],
    }
    out["unassigned_rows"] = [i + 1 for i in range(c.shape[0]) if i not in set(rows.tolist())]
    out["unassigned_columns"] = [j + 1 for j in range(c.shape[1]) if j not in set(cols.tolist())]
    ctx.formula = "Hungarian method (scipy linear_sum_assignment); rectangular: the longer side keeps some unassigned"
    ctx.formatted = f"Total {fmt_sig(out['total'], 8)}; pairs [row, column] from 1."
    return out


# ------------------------------------------------------------------ shortest_path


@op("shortest_path", ("edges", "source", "target", "directed"))
def _shortest(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    edges, nodes = _edges(p, "weight")
    src = _node(p, "source", nodes)
    tgt = _node(p, "target", nodes) if p.get("target") is not None else None
    directed = _bool(p, "directed", True)
    arcs = [(u, v, w) for u, v, w in edges] + ([] if directed else [(v, u, w) for u, v, w in edges])
    dist: dict[Any, float] = {x: math.inf for x in nodes}
    prev: dict[Any, Any] = {}
    dist[src] = 0.0
    if any(w < 0 for *_, w in arcs):
        if not directed:
            raise _bad("A negative edge in an undirected graph is a negative cycle.")
        for _ in range(len(nodes) - 1):
            changed = False
            for u, v, w in arcs:
                if dist[u] + w < dist[v]:
                    dist[v], prev[v], changed = dist[u] + w, u, True
            if not changed:
                break
        if any(dist[u] + w < dist[v] for u, v, w in arcs):
            raise ToolError(
                "INVALID_ARGUMENT", "The graph has a negative cycle reachable from the source."
            )
        method = "Bellman-Ford"
    else:
        adj: dict[Any, list[tuple[Any, float]]] = {x: [] for x in nodes}
        for u, v, w in arcs:
            adj[u].append((v, w))
        order = {x: i for i, x in enumerate(nodes)}
        heap = [(0.0, order[src], src)]
        done = set()
        while heap:
            du, _, u = heapq.heappop(heap)
            if u in done:
                continue
            done.add(u)
            for v, w in adj[u]:
                if du + w < dist[v]:
                    dist[v], prev[v] = du + w, u
                    heapq.heappush(heap, (dist[v], order[v], v))
        method = "Dijkstra"

    def path(t: Any) -> list[Any] | None:
        if not math.isfinite(dist[t]):
            return None
        out = [t]
        while out[-1] != src:
            out.append(prev[out[-1]])
        return out[::-1]

    out: dict[str, Any] = {
        "distances": {str(k): (v if math.isfinite(v) else None) for k, v in dist.items()},
        "method": method,
    }
    if tgt is not None:
        out["distance"] = dist[tgt] if math.isfinite(dist[tgt]) else None
        out["path"] = path(tgt)
    ctx.formula = f"{method}; null distance: not reachable"
    ctx.formatted = (
        f"{method}: distance {fmt_sig(out.get('distance') or 0, 8)}."
        if tgt is not None
        else f"{method}."
    )
    return out


# ------------------------------------------------------------------ max_flow


@op("max_flow", ("edges", "source", "sink"))
def _max_flow(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    edges, nodes = _edges(p, "capacity")
    if any(w < 0 for *_, w in edges):
        raise _bad("Capacities must be >= 0.")
    s, t = _node(p, "source", nodes), _node(p, "sink", nodes)
    if s == t:
        raise _bad("source and sink must differ.")
    idx = {x: i for i, x in enumerate(nodes)}
    n = len(nodes)
    cap: dict[tuple[int, int], float] = {}
    for u, v, w in edges:
        if u != v:
            cap[(idx[u], idx[v])] = cap.get((idx[u], idx[v]), 0.0) + w
    flow: dict[tuple[int, int], float] = dict.fromkeys(cap, 0.0)
    adj: list[set[int]] = [set() for _ in range(n)]
    for a, b in cap:
        adj[a].add(b)
        adj[b].add(a)

    def resid(a: int, b: int) -> float:
        return cap.get((a, b), 0.0) - flow.get((a, b), 0.0) + flow.get((b, a), 0.0)

    total = 0.0
    si, ti = idx[s], idx[t]
    while True:  # Edmonds-Karp: shortest augmenting path by breadth-first search
        par = {si: -1}
        q = deque([si])
        while q and ti not in par:
            a = q.popleft()
            for b in sorted(adj[a]):
                if b not in par and resid(a, b) > 1e-12:
                    par[b] = a
                    q.append(b)
        if ti not in par:
            break
        aug, b = math.inf, ti
        while par[b] != -1:
            aug = min(aug, resid(par[b], b))
            b = par[b]
        b = ti
        while par[b] != -1:
            a = par[b]
            back = min(aug, flow.get((b, a), 0.0))
            if back:
                flow[(b, a)] -= back
            if aug - back:
                flow[(a, b)] += aug - back
            b = a
        total += aug
    reach = set(par)
    cut = [
        [nodes[a], nodes[b], c]
        for (a, b), c in cap.items()
        if a in reach and b not in reach and c > 0
    ]
    out = {
        "max_flow": total,
        "flows": [[nodes[a], nodes[b], f] for (a, b), f in flow.items() if f > 1e-12],
        "min_cut": cut,
        "source_side": [nodes[a] for a in sorted(reach)],
    }
    ctx.formula = (
        "Edmonds-Karp (breadth-first augmenting paths); min cut = arcs from the nodes reachable in the "
        "residual graph; max flow = cut capacity"
    )
    # D140: a model did not believe a right result; the cut proves that no flow can be larger
    arcs = " + ".join(f"{a}-{b} {fmt_sig(c, 8)}" for a, b, c in cut[:12])
    if 0 < len(cut) <= 12:
        ctx.formatted = (
            f"Maximum flow {fmt_sig(total, 8)}. Proof: all the flow crosses the minimum cut {arcs} = "
            f"{fmt_sig(sum(c for *_, c in cut), 8)}, so a larger flow is impossible."
        )
    else:
        ctx.formatted = f"Maximum flow {fmt_sig(total, 8)}, equal to the capacity of min_cut."
    return out


# ------------------------------------------------------------------ min_spanning_tree


@op("min_spanning_tree", ("edges", "maximize"))
def _mst(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    edges, nodes = _edges(p, "weight")
    mx = _bool(p, "maximize", False)
    parent = {x: x for x in nodes}

    def find(x: Any) -> Any:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    order = sorted(range(len(edges)), key=lambda k: (-edges[k][2] if mx else edges[k][2], k))
    tree = []
    for k in order:
        u, v, w = edges[k]
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
            tree.append([u, v, w])
    comps = len({find(x) for x in nodes})
    out = {
        "edges": tree,
        "total_weight": float(sum(e[2] for e in tree)),
        "components": comps,
        "spanning": comps == 1,
    }
    if comps > 1:
        ctx.warn(f"The graph is not connected: a forest of {comps} trees.")
    ctx.formula = "Kruskal: edges by increasing weight (decreasing for maximize), kept if they join two trees (union-find)"
    ctx.formatted = f"Total weight {fmt_sig(out['total_weight'], 8)}."
    return out


# ------------------------------------------------------------------ knapsack


@op("knapsack", ("values", "weights", "capacity", "kind", "counts"))
def _knapsack(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    val, wt = _vector(p, "values"), _vector(p, "weights")
    if val.size != wt.size:
        raise _bad("params.values and params.weights must have the same length.")
    if not np.all(wt == np.round(wt)) or np.any(wt <= 0):
        raise _bad(
            "params.weights: positive integers (scale them, for example grams instead of kg)."
        )
    cap_raw: Any = p.get("capacity")
    if not _isnum(cap_raw) or cap_raw < 0 or float(cap_raw) != int(cap_raw):
        raise _bad("params.capacity: an integer >= 0.")
    cap = int(cast(float, cap_raw))
    kind = choice(p, "kind", ("zero_one", "bounded", "unbounded"), "zero_one")
    w = wt.astype(int)
    n = w.size
    if kind == "bounded":
        cnt = _vector(p, "counts")
        if cnt.size != n or not np.all(cnt == np.round(cnt)):
            raise _bad("params.counts: one integer >= 0 per item.")
        lim = cnt.astype(int).tolist()
    elif kind == "zero_one":
        lim = [1] * n
    else:
        lim = [cap // int(x) for x in w]
    if (cap + 1) * max(1, sum(lim)) > _MAX_DP * 50 or (cap + 1) * n > _MAX_DP:
        raise _bad("The table is too large for exact dynamic programming (capacity x items).")
    # bounded items split into powers of two: an exact 0-1 problem
    items: list[tuple[int, int, float]] = []
    for i in range(n):
        k, left = 1, lim[i]
        while left > 0:
            take = min(k, left)
            items.append((i, take * int(w[i]), take * float(val[i])))
            left -= take
            k *= 2
    best = np.zeros(cap + 1)
    keep = np.zeros((len(items), cap + 1), dtype=bool)
    for j, (_, wj, vj) in enumerate(items):
        if wj > cap:
            continue
        cand = best[: cap + 1 - wj] + vj
        better = cand > best[wj:] + 1e-12
        keep[j, wj:] = better
        best[wj:] = np.where(better, cand, best[wj:])
    take = [0] * n
    c = cap
    for j in range(len(items) - 1, -1, -1):
        if keep[j, c]:
            i, wj, _ = items[j]
            take[i] += wj // int(w[i])
            c -= wj
    out = {
        "best_value": float(best[cap]),
        "quantities": take,
        "total_weight": int(sum(t * int(x) for t, x in zip(take, w, strict=True))),
        "kind": kind,
    }
    ctx.formula = (
        "dynamic programming over capacity (bounded and unbounded items split into powers of two), "
        "exact for integer weights"
    )
    ctx.formatted = f"Best value {fmt_sig(out['best_value'], 8)}."
    return out


# ------------------------------------------------------------------ quadratic_program


@op("quadratic_program", ("Q", "c", "A_eq", "b_eq", "A_ub", "b_ub"))
def _qp(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    q, c = _matrix(p, "Q"), _vector(p, "c", nonneg=False)
    n = c.size
    if q.shape != (n, n):
        raise _bad(f"params.Q must be {n} x {n}.")
    q = (q + q.T) / 2
    eig = np.linalg.eigvalsh(q)
    if eig.min() < -1e-10 * max(1.0, abs(eig).max()):
        raise _bad(
            f"Q is not positive semidefinite: the problem is not convex (min eigenvalue {eig.min():.6g})."
        )

    def pair(ka: str, kb: str) -> tuple[np.ndarray, np.ndarray]:
        if p.get(ka) is None:
            return np.zeros((0, n)), np.zeros(0)
        a, b = _matrix(p, ka), _vector(p, kb, nonneg=False)
        if a.shape != (b.size, n):
            raise _bad(f"params.{ka} must be {b.size} x {n}, one row per value of {kb}.")
        return a, b

    ae, be = pair("A_eq", "b_eq")
    ai, bi = pair("A_ub", "b_ub")
    if ai.shape[0] > 16:
        raise _bad("At most 16 inequality constraints (active sets are enumerated).")
    best: tuple[float, np.ndarray, np.ndarray, np.ndarray, tuple[int, ...]] | None = None
    tol = 1e-9
    for r in range(ai.shape[0] + 1):
        for act in itertools.combinations(range(ai.shape[0]), r):
            a = np.vstack([ae, ai[list(act)]])
            b = np.concatenate([be, bi[list(act)]])
            m = a.shape[0]
            kkt = np.block([[q, a.T], [a, np.zeros((m, m))]])
            rhs = np.concatenate([-c, b])
            sol, *_ = np.linalg.lstsq(kkt, rhs, rcond=None)
            if np.linalg.norm(kkt @ sol - rhs) > 1e-8 * max(1.0, np.linalg.norm(rhs)):
                continue
            x, lam = sol[:n], sol[n:]
            mu = lam[be.size :]
            if ai.size and np.any(ai @ x - bi > tol * max(1.0, float(np.abs(bi).max()))):
                continue
            if np.any(mu < -tol * max(1.0, float(np.abs(mu).max()) if mu.size else 1.0)):
                continue
            f = float(0.5 * x @ q @ x + c @ x)
            if best is None or f < best[0] - 1e-12 * max(1.0, abs(f)):
                best = (f, x, lam[: be.size], mu, act)
        if best is not None and eig.min() > 1e-10:
            break  # strictly convex: the first feasible KKT point is the unique minimum
    if best is None:
        raise ToolError(
            "INVALID_ARGUMENT",
            "No KKT point: the constraints are infeasible or the problem is unbounded.",
        )
    f, x, le, mu, act = best
    grad = q @ x + c + (ae.T @ le if le.size else 0) + (ai[list(act)].T @ mu if mu.size else 0)
    out = {
        "x": x.tolist(),
        "objective": f,
        "multipliers_eq": le.tolist(),
        "multipliers_ub": [
            float(mu[list(act).index(k)]) if k in act else 0.0 for k in range(ai.shape[0])
        ],
        "active": [k + 1 for k in act],
        "kkt_residual": float(np.linalg.norm(grad)),
        "strictly_convex": bool(eig.min() > 1e-10),
    }
    ctx.formula = (
        "min 1/2 x^T Q x + c^T x, A_eq x = b_eq, A_ub x <= b_ub; KKT: Q x + c + A_eq^T l + A_act^T mu = 0, "
        "mu >= 0, active rows met with equality; active sets enumerated, the lowest feasible KKT point kept"
    )
    ctx.formatted = f"Minimum {fmt_sig(f, 10)}."
    return out


# ------------------------------------------------------------------ critical_path


@op("critical_path", ("activities",))
def _cpm(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    acts = p.get("activities")
    if not isinstance(acts, list) or not acts or not all(isinstance(a, dict) for a in acts):
        raise _bad(
            'params.activities: list of {"name", "duration" or "optimistic", "most_likely", "pessimistic", "after": [names]}.',
            '{"activities": [{"name": "A", "duration": 3}, {"name": "B", "duration": 2, "after": ["A"]}]}',
        )
    dur: dict[str, float] = {}
    var: dict[str, float] = {}
    pred: dict[str, list[str]] = {}
    for a in acts:
        name = a.get("name")
        if not isinstance(name, str) or name in dur:
            raise _bad("Each activity needs a unique string name.")
        if a.get("duration") is not None:
            if not _isnum(a["duration"]) or a["duration"] < 0:
                raise _bad(f"{name}: duration >= 0.")
            dur[name], var[name] = float(a["duration"]), 0.0
        else:
            o, mlk, ps = (a.get(k) for k in ("optimistic", "most_likely", "pessimistic"))
            if not all(_isnum(x) for x in (o, mlk, ps)) or not (o <= mlk <= ps):
                raise _bad(f"{name}: duration, or optimistic <= most_likely <= pessimistic.")
            o, mlk, ps = float(cast(float, o)), float(cast(float, mlk)), float(cast(float, ps))
            dur[name], var[name] = (o + 4 * mlk + ps) / 6, ((ps - o) / 6) ** 2
        after = a.get("after", [])
        if not isinstance(after, list) or not all(isinstance(x, str) for x in after):
            raise _bad(f"{name}: after is a list of names.")
        pred[name] = after
    for k, v in pred.items():
        for x in v:
            if x not in dur:
                raise _bad(f"{k}: unknown predecessor {x}.")
    order, seen, temp = [], set(), set()

    def visit(x: str) -> None:
        if x in seen:
            return
        if x in temp:
            raise ToolError("INVALID_ARGUMENT", f"The precedences have a cycle through {x}.")
        temp.add(x)
        for y in pred[x]:
            visit(y)
        temp.discard(x)
        seen.add(x)
        order.append(x)

    for x in dur:
        visit(x)
    es: dict[str, float] = {}
    for x in order:
        es[x] = max((es[y] + dur[y] for y in pred[x]), default=0.0)
    ef = {x: es[x] + dur[x] for x in order}
    total = max(ef.values())
    succ: dict[str, list[str]] = {x: [] for x in dur}
    for x, ys in pred.items():
        for y in ys:
            succ[y].append(x)
    lf: dict[str, float] = {}
    for x in reversed(order):
        lf[x] = min((lf[y] - dur[y] for y in succ[x]), default=total)
    tbl = {
        x: {
            "ES": es[x],
            "EF": ef[x],
            "LS": lf[x] - dur[x],
            "LF": lf[x],
            "slack": lf[x] - ef[x],
            "duration": dur[x],
        }
        for x in order
    }
    eps = 1e-9 * max(1.0, total)
    crit = [x for x in order if abs(tbl[x]["slack"]) <= eps]
    # one critical chain from a start to an end
    chain, cur = [], next(x for x in order if abs(tbl[x]["slack"]) <= eps and es[x] == 0)
    while True:
        chain.append(cur)
        nxt = [y for y in succ[cur] if abs(tbl[y]["slack"]) <= eps and abs(es[y] - ef[cur]) <= eps]
        if not nxt:
            break
        cur = nxt[0]
    out = {
        "project_duration": total,
        "activities": tbl,
        "critical_activities": crit,
        "critical_path": chain,
        "variance": float(sum(var[x] for x in chain)),
    }
    ctx.formula = (
        "forward pass ES = max EF of predecessors, backward pass LF = min LS of successors, slack = LF - EF; "
        "PERT te = (a + 4 m + b) / 6, variance ((b - a) / 6)^2 summed along the critical path"
    )
    ctx.formatted = f"Project duration {fmt_sig(total, 8)}; critical path {' - '.join(chain)}."
    return out
