"""Optimization and operations research, level 20 (D129).

Expected values come from methods independent of the code:
- brute force over every permutation, subset or spanning tree of small problems;
- scipy.sparse.csgraph (shortest_path, maximum_flow, minimum_spanning_tree) on random graphs;
- the LP of the maximum flow solved with HiGHS, and max flow = min cut by enumeration of cuts;
- scipy minimize (SLSQP) and the KKT conditions for the quadratic programs;
- longest path by enumeration of all chains for the critical path.
"""

from __future__ import annotations

import itertools
import math

import numpy as np
import pytest
from scipy.optimize import linprog, minimize
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow, minimum_spanning_tree, shortest_path

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok

RNG = np.random.default_rng(20)


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_drawer_and_level_20() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "optimization")
    assert d.parent == "eng_calc" and len(d.ops) >= 9
    assert next(x for x in levels.LEVELS if x.number == 20).tools == (
        "optimization",
        "material_choice",
        "drawing_tolerances",
    )


def test_transportation_balanced_and_unbalanced() -> None:
    # Hillier-Lieberman style: 3 plants, 4 cities
    cost = [[8, 6, 10, 9], [9, 12, 13, 7], [14, 9, 16, 5]]
    r = run("transportation", supply=[35, 50, 40], demand=[45, 20, 30, 30], cost=cost)
    x = np.array(r["plan"])
    assert np.allclose(x.sum(axis=1), [35, 50, 40]) and np.allclose(x.sum(axis=0), [45, 20, 30, 30])
    assert r["total_cost"] == pytest.approx(1020.0)
    # dual prices certify optimality: u_i + v_j <= c_ij, with equality where x_ij > 0
    u, v = np.array(r["u"]), np.array(r["v"])
    red = np.array(cost) - u[:, None] - v[None, :]
    assert np.all(red >= -1e-9) and np.allclose(red[x > 0], 0, atol=1e-9)
    un = run("transportation", supply=[30, 40], demand=[20, 25, 10], cost=[[2, 3, 1], [5, 4, 8]])
    assert un["dummy"] == "demand" and un["dummy_amount"] == 15.0


def test_assignment_against_permutations() -> None:
    c = RNG.integers(1, 30, (5, 5)).astype(float)
    r = run("assignment", cost=c.tolist())
    brute = min(sum(c[i, p[i]] for i in range(5)) for p in itertools.permutations(range(5)))
    assert r["total"] == brute
    rmax = run("assignment", cost=c.tolist(), maximize=True)
    assert rmax["total"] == max(
        sum(c[i, p[i]] for i in range(5)) for p in itertools.permutations(range(5))
    )
    rect = run("assignment", cost=[[4, 1, 3], [2, 0, 5]])
    assert rect["total"] == 1.0 + 2.0 and rect["unassigned_columns"] == [3]


def _random_graph(n: int, m: int, lo: float, hi: float) -> list[list]:
    edges = {}
    while len(edges) < m:
        a, b = (int(x) for x in RNG.integers(0, n, 2))
        if a != b:
            edges[(a, b)] = float(RNG.integers(lo, hi))
    return [[a, b, w] for (a, b), w in edges.items()]


def test_shortest_path_against_csgraph() -> None:
    for directed in (True, False):
        edges = _random_graph(12, 30, 1, 20)
        r = run("shortest_path", edges=edges, source=0, directed=directed)
        nodes = 12
        mat = np.zeros((nodes, nodes))
        for a, b, w in edges:
            if directed:
                mat[a, b] = w
            else:
                cur = mat[a, b] or math.inf
                mat[a, b] = mat[b, a] = min(cur, w, mat[b, a] or math.inf)
        ref = shortest_path(csr_matrix(mat), directed=directed, indices=0)
        for k, v in r["distances"].items():
            want = ref[int(k)]
            assert (v is None and math.isinf(want)) or v == pytest.approx(want)


def test_bellman_ford_and_negative_cycle() -> None:
    e = [["s", "a", 4], ["s", "b", 5], ["a", "c", -3], ["b", "a", -2], ["c", "t", 2], ["b", "t", 6]]
    r = run("shortest_path", edges=e, source="s", target="t")
    assert (
        r["method"] == "Bellman-Ford"
        and r["distance"] == 2.0
        and r["path"] == ["s", "b", "a", "c", "t"]
    )
    assert "negative cycle" in bad("shortest_path", edges=[*e, ["c", "b", -1]], source="s")


def test_max_flow_against_csgraph_lp_and_cut_enumeration() -> None:
    edges = _random_graph(8, 20, 1, 15)
    r = run("max_flow", edges=edges, source=0, sink=7)
    mat = np.zeros((8, 8), dtype=np.int32)
    for a, b, w in edges:
        mat[a, b] += int(w)
    assert r["max_flow"] == maximum_flow(csr_matrix(mat), 0, 7).flow_value
    # min cut over every set containing the source and not the sink
    best = math.inf
    for k in range(7):
        for side in itertools.combinations(range(1, 7), k):
            s = {0, *side}
            best = min(best, sum(w for a, b, w in edges if a in s and b not in s))
    assert r["max_flow"] == best == sum(c for *_, c in r["min_cut"])
    # flow conservation
    net = dict.fromkeys(range(8), 0.0)
    for a, b, f in r["flows"]:
        net[a] -= f
        net[b] += f
    assert all(abs(net[x]) < 1e-9 for x in range(1, 7)) and net[7] == pytest.approx(r["max_flow"])


def test_spanning_tree_against_csgraph_and_brute_force() -> None:
    e = [[0, 1, 4], [0, 2, 3], [1, 2, 1], [1, 3, 2], [2, 3, 4], [3, 4, 2], [2, 4, 5]]
    r = run("min_spanning_tree", edges=e)
    best = math.inf
    for sub in itertools.combinations(e, 4):
        parent = list(range(5))

        def find(x: int, parent: list[int] = parent) -> int:
            while parent[x] != x:
                x = parent[x]
            return x

        okk = True
        for a, b, _ in sub:
            ra, rb = find(a), find(b)
            if ra == rb:
                okk = False
                break
            parent[ra] = rb
        if okk:
            best = min(best, sum(w for *_, w in sub))
    assert r["total_weight"] == best == 8.0
    big = _random_graph(15, 60, 1, 50)
    mat = np.zeros((15, 15))
    for a, b, w in big:
        lo, hi = min(a, b), max(a, b)
        mat[lo, hi] = min(mat[lo, hi] or math.inf, w)
    rb = run("min_spanning_tree", edges=big)
    if rb["spanning"]:
        assert rb["total_weight"] == pytest.approx(minimum_spanning_tree(csr_matrix(mat)).sum())
    mx = run("min_spanning_tree", edges=e, maximize=True)
    assert mx["total_weight"] == 4 + 4 + 5 + 3


def test_knapsack_against_brute_force() -> None:
    v, w = [60, 100, 120, 30, 70], [10, 20, 30, 5, 15]
    r = run("knapsack", values=v, weights=w, capacity=50)
    brute = max(
        sum(v[i] for i in s)
        for k in range(6)
        for s in itertools.combinations(range(5), k)
        if sum(w[i] for i in s) <= 50
    )
    assert r["best_value"] == brute
    assert sum(q * x for q, x in zip(r["quantities"], v, strict=True)) == brute
    b = run("knapsack", values=v, weights=w, capacity=50, kind="bounded", counts=[2, 1, 1, 3, 2])
    bb = max(
        sum(q * x for q, x in zip(qs, v, strict=True))
        for qs in itertools.product(range(3), range(2), range(2), range(4), range(3))
        if sum(q * x for q, x in zip(qs, w, strict=True)) <= 50
    )
    assert b["best_value"] == bb and all(
        q <= c for q, c in zip(b["quantities"], [2, 1, 1, 3, 2], strict=True)
    )
    u = run("knapsack", values=[10, 7], weights=[6, 4], capacity=13, kind="unbounded")
    assert u["best_value"] == max(
        10 * a + 7 * c for a in range(3) for c in range(4) if 6 * a + 4 * c <= 13
    )
    assert "integers" in bad("knapsack", values=[1], weights=[1.5], capacity=3)


def test_quadratic_program_kkt_and_slsqp() -> None:
    q = [[2.0, 0.5], [0.5, 1.0]]
    c = [-1.0, -1.0]
    r = run("quadratic_program", Q=q, c=c, A_ub=[[1, 1], [-1, 0], [0, -1]], b_ub=[0.5, 0, 0])
    fun = lambda x: 0.5 * x @ np.array(q) @ x + np.array(c) @ x  # noqa: E731
    cons = [{"type": "ineq", "fun": lambda x: 0.5 - x[0] - x[1]}]
    ref = minimize(
        fun, [0.1, 0.1], constraints=cons, bounds=[(0, None), (0, None)], method="SLSQP", tol=1e-14
    )
    assert r["x"] == pytest.approx(ref.x.tolist(), abs=1e-7)
    assert r["objective"] == pytest.approx(ref.fun, abs=1e-10)
    assert r["kkt_residual"] < 1e-10 and all(m >= 0 for m in r["multipliers_ub"])
    eq = run("quadratic_program", Q=[[1, 0], [0, 1]], c=[0, 0], A_eq=[[1, 1]], b_eq=[2])
    assert eq["x"] == pytest.approx([1.0, 1.0]) and eq["multipliers_eq"] == pytest.approx([-1.0])
    assert "not convex" in bad("quadratic_program", Q=[[1, 0], [0, -1]], c=[0, 0])


def test_critical_path_against_all_chains() -> None:
    acts = [
        {"name": "A", "duration": 3},
        {"name": "B", "duration": 4},
        {"name": "C", "duration": 2, "after": ["A"]},
        {"name": "D", "duration": 5, "after": ["A", "B"]},
        {"name": "E", "duration": 1, "after": ["C"]},
        {"name": "F", "duration": 3, "after": ["D", "E"]},
    ]
    r = run("critical_path", activities=acts)
    pred = {a["name"]: a.get("after", []) for a in acts}
    dur = {a["name"]: a["duration"] for a in acts}

    def chains(x: str) -> list[list[str]]:
        return [[x]] if not pred[x] else [[*c, x] for y in pred[x] for c in chains(y)]

    longest = max((sum(dur[y] for y in c), c) for x in dur for c in chains(x))
    assert r["project_duration"] == longest[0] == 12
    assert r["critical_path"] == longest[1] == ["B", "D", "F"]
    # slack = project duration - longest chain through the activity (start ... activity ... end)
    every = [c for x in dur for c in chains(x)]
    for name in dur:
        through = max(sum(dur[y] for y in c) for c in every if name in c)
        assert r["activities"][name]["slack"] == pytest.approx(12 - through), name
    pert = run(
        "critical_path",
        activities=[{"name": "X", "optimistic": 2, "most_likely": 4, "pessimistic": 12}],
    )
    assert pert["project_duration"] == pytest.approx(5.0) and pert["variance"] == pytest.approx(
        (10 / 6) ** 2
    )
    cyc = call(
        "eng_calc",
        operation="critical_path",
        params={
            "activities": [
                {"name": "A", "duration": 1, "after": ["B"]},
                {"name": "B", "duration": 1, "after": ["A"]},
            ]
        },
    )
    assert not cyc["ok"] and "cycle" in cyc["error"]["message"]


def test_transportation_lp_matches_independent_formulation() -> None:
    s, d = [20, 30, 25], [10, 35, 30]
    c = RNG.integers(1, 20, (3, 3)).astype(float)
    r = run("transportation", supply=s, demand=d, cost=c.tolist())
    # independent LP: inequality form sum_j x_ij <= s_i, sum_i x_ij >= d_j
    a_ub, b_ub = [], []
    for i in range(3):
        row = np.zeros(9)
        row[i * 3 : i * 3 + 3] = 1
        a_ub.append(row)
        b_ub.append(s[i])
    for j in range(3):
        row = np.zeros(9)
        row[j::3] = -1
        a_ub.append(row)
        b_ub.append(-d[j])
    ref = linprog(c.ravel(), A_ub=a_ub, b_ub=b_ub, bounds=(0, None), method="highs-ds")
    assert r["total_cost"] == pytest.approx(ref.fun)


def test_more_cases_pinned_by_mutation() -> None:
    # unbalanced: the dummy column costs 0; compare with the inequality LP
    s, d, c = [30, 40], [20, 25, 10], [[2.0, 3.0, 1.0], [5.0, 4.0, 8.0]]
    un = run("transportation", supply=s, demand=d, cost=c)
    a_ub = [
        [1, 1, 1, 0, 0, 0],
        [0, 0, 0, 1, 1, 1],
        [-1, 0, 0, -1, 0, 0],
        [0, -1, 0, 0, -1, 0],
        [0, 0, -1, 0, 0, -1],
    ]
    ref = linprog(
        np.ravel(c), A_ub=a_ub, b_ub=[30, 40, -20, -25, -10], bounds=(0, None), method="highs"
    )
    assert un["total_cost"] == pytest.approx(ref.fun)
    # maximize: the dual prices certify u_i + v_j >= c_ij with equality on the plan
    cm = [[8, 6, 10], [9, 12, 13], [14, 9, 16]]
    mx = run("transportation", supply=[10, 20, 30], demand=[25, 15, 20], cost=cm, maximize=True)
    x, u, v = np.array(mx["plan"]), np.array(mx["u"]), np.array(mx["v"])
    red = u[:, None] + v[None, :] - np.array(cm)
    assert np.all(red >= -1e-9) and np.allclose(red[x > 0], 0, atol=1e-9)
    # many random graphs: max flow equals csgraph
    for _ in range(40):
        edges = _random_graph(9, 22, 1, 12)
        mat = np.zeros((9, 9), dtype=np.int32)
        for a, b, w in edges:
            mat[a, b] += int(w)
        assert (
            run("max_flow", edges=edges, source=0, sink=8)["max_flow"]
            == maximum_flow(csr_matrix(mat), 0, 8).flow_value
        )
    # bounded knapsack with a count of 10: pieces 1, 2, 4, 3 reach every quantity
    b = run("knapsack", values=[3, 1], weights=[1, 1], capacity=5, kind="bounded", counts=[10, 10])
    assert b["best_value"] == 15 and b["quantities"] == [5, 0]
    # a non-symmetric Q is read as its symmetric part
    ns = run("quadratic_program", Q=[[2, 1], [0, 2]], c=[-2, -3])
    sym = np.array([[2, 0.5], [0.5, 2]])
    assert ns["x"] == pytest.approx(np.linalg.solve(sym, [2, 3]).tolist(), rel=1e-12)
    # random strictly convex QPs against SLSQP
    for _ in range(25):
        m = RNG.normal(size=(3, 3))
        q = m @ m.T + 0.5 * np.eye(3)
        cc = RNG.normal(size=3) * 3
        a = RNG.normal(size=(4, 3))
        bb = RNG.uniform(0.1, 1.0, 4)
        r = run("quadratic_program", Q=q.tolist(), c=cc.tolist(), A_ub=a.tolist(), b_ub=bb.tolist())
        cons = [{"type": "ineq", "fun": lambda x, k=k: bb[k] - a[k] @ x} for k in range(4)]
        ref = minimize(
            lambda x: 0.5 * x @ q @ x + cc @ x,
            np.zeros(3),
            constraints=cons,
            method="SLSQP",
            tol=1e-14,
        )
        assert r["objective"] == pytest.approx(ref.fun, abs=1e-8)
        assert all(mu >= -1e-9 for mu in r["multipliers_ub"])
    # the critical chain follows critical successors only
    acts = [
        {"name": "A", "duration": 2},
        {"name": "G", "duration": 1, "after": ["A"]},
        {"name": "D", "duration": 5, "after": ["A"]},
        {"name": "F", "duration": 1, "after": ["D", "G"]},
    ]
    assert run("critical_path", activities=acts)["critical_path"] == ["A", "D", "F"]


def test_max_flow_needs_the_reverse_residual_arc() -> None:
    # breadth-first search takes 0-1-2-3 first; the second unit needs to push back along 2 -> 1
    e = [[0, 1, 1], [1, 2, 1], [2, 3, 1], [1, 5, 1], [5, 3, 1], [0, 4, 1], [4, 2, 1]]
    r = run("max_flow", edges=e, source=0, sink=3)
    assert r["max_flow"] == 2.0
    assert sorted(map(tuple, r["flows"])) == [
        (0, 1, 1.0),
        (0, 4, 1.0),
        (1, 5, 1.0),
        (2, 3, 1.0),
        (4, 2, 1.0),
        (5, 3, 1.0),
    ]
