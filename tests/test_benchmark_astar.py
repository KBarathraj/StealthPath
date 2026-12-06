"""Option 2 benchmark: S2 (A*) correctness and instrumentation identity.

Clarification v1 §5 and §10. What must hold before any benchmark number exists:
the heuristic is admissible and consistent on the frozen view; S2 returns the
same exact optimum as S1, S3 and S4; the hop-cap counterexample and co-optimal,
multi-target and unreachable cases behave; and every instrumented copy returns
exactly what its original returns.
"""
from __future__ import annotations

import random
from fractions import Fraction
from types import SimpleNamespace

import pytest

from stealthpath.graph import AttackGraph, Node
from stealthpath.planners.exact_history import exact_history_search
from stealthpath.planners.q_learning import QLearningConfig, train
from stealthpath.risk import history_cost_fn, weight_of
from tools.benchmark.astar_history import INF, astar_history, static_heuristic
from tools.benchmark.exact_cost import (
    exact_cost, exact_cost_fraction, validate_route)
from tools.benchmark.instrumented import (
    s1_instrumented, s3_instrumented, s4_instrumented)
from tools.benchmark.warm_q import replay, replay_context, train_q
from tools.robustness import frame as F
from tools.robustness import scenarios as S
from tools.robustness.p1_probe import layered_reference
from tools.robustness.reference import reference_search

KS = (1.2, 2.0)


# --------------------------------------------------------------------------- #
# Frozen view fixture (C0)                                                    #
# --------------------------------------------------------------------------- #
@pytest.fixture(scope="module")
def frozen():
    view = F.load_view()
    g = F.gate_g(view)
    table, _ = S.build_table("A0")
    cat = S.build_partition("P0")
    targets = sorted(view.tier0_targets())
    entries = [(n, g["resolved_ids"][n]) for n in F.entry_names()]
    h = static_heuristic(view, targets, table, F.ALLOWED)
    return SimpleNamespace(view=view, table=table, cat=cat, targets=targets,
                           entries=entries, h=h)


def _s1(fz, src, k):
    return exact_history_search(fz.view, [src], fz.targets,
                                history_cost_fn(fz.table, k),
                                allowed_rel_types=F.ALLOWED, max_hops=F.MAX_HOPS)


def test_heuristic_is_consistent_on_every_walkable_edge(frozen):
    v, h = frozen.view, frozen.h
    checked = 0
    for e in v.edges:
        if e.rel_type not in F.ALLOWED or h[e.target] == INF:
            continue
        w = weight_of(e.rel_type, frozen.table)
        assert w >= h[e.source] - h[e.target] - 1e-12, e
        checked += 1
    assert checked > 0          # 710 on the frozen view: most nodes cannot reach T
    assert all(h[t] == 0.0 for t in frozen.targets)


@pytest.mark.parametrize("k", KS)
def test_heuristic_is_admissible_and_s2_equals_s1_on_c0(frozen, k):
    for name, src in frozen.entries:
        p1 = _s1(frozen, src, k)
        p2, st = astar_history(frozen.view, [src], frozen.targets, frozen.table,
                               k, frozen.cat, F.ALLOWED, F.MAX_HOPS, h=frozen.h)
        assert p1 is not None and p2 is not None, name
        assert frozen.h[src] <= p1.cost + 1e-12, name           # admissible
        e1 = exact_cost(frozen.view, p1.edges, frozen.table, k, frozen.cat)
        e2 = exact_cost(frozen.view, p2.edges, frozen.table, k, frozen.cat)
        assert e1 == e2, name
        ok, why = validate_route(frozen.view, src, p2.edges, frozen.targets,
                                 F.ALLOWED, F.MAX_HOPS)
        assert ok, (name, why)
        assert abs(p2.cost - e2 / 100) < 1e-9


@pytest.mark.parametrize("k", KS)
def test_instrumented_copies_are_identical_to_their_originals(frozen, k):
    v, T = frozen.view, frozen.targets
    for name, src in frozen.entries:
        p = _s1(frozen, src, k)
        pi, _ = s1_instrumented(v, [src], T, history_cost_fn(frozen.table, k),
                                allowed_rel_types=F.ALLOWED, max_hops=F.MAX_HOPS)
        assert (p.edges, p.cost) == (pi.edges, pi.cost), name
        r = reference_search(v, [src], T, frozen.table, k, frozen.cat, F.ALLOWED, 20)
        ri, _ = s3_instrumented(v, [src], T, frozen.table, k, frozen.cat, F.ALLOWED, 20)
        assert (r.cost, r.edges, r.hops) == ri, name
        lr, lst = layered_reference(v, src, T, frozen.table, k, frozen.cat, F.ALLOWED, 20)
        li, ist = s4_instrumented(v, src, T, frozen.table, k, frozen.cat, F.ALLOWED, 20)
        assert lr == li, name
        assert lst["layer_states_total"] == ist["kept"]


def test_exact_cost_agrees_with_fractions_and_floats(frozen):
    for k in KS:
        for _, src in frozen.entries:
            p = _s1(frozen, src, k)
            ei = exact_cost(frozen.view, p.edges, frozen.table, k, frozen.cat)
            fr = exact_cost_fraction(frozen.view, p.edges, frozen.table, k, frozen.cat)
            assert Fraction(ei, 100) == fr
            assert abs(float(fr) - p.cost) < 1e-9


def test_a_star_pops_no_more_labels_than_label_setting_on_c0(frozen):
    """Registered expectation, checked on C0 only (C1 measures it)."""
    for k in KS:
        for name, src in frozen.entries:
            _, s1 = s1_instrumented(frozen.view, [src], frozen.targets,
                                    history_cost_fn(frozen.table, k),
                                    allowed_rel_types=F.ALLOWED, max_hops=20)
            _, s2 = astar_history(frozen.view, [src], frozen.targets, frozen.table,
                                  k, frozen.cat, F.ALLOWED, 20, h=frozen.h)
            assert s2["expanded"] <= s1["expanded"], (name, k, s1, s2)


# --------------------------------------------------------------------------- #
# Hand-built cases (custom table and partition)                               #
# --------------------------------------------------------------------------- #
def _graph(names, edges):
    g = AttackGraph([Node(id=n, name=n, kind="User") for n in names], [])
    for s, t, r in edges:
        g.add_edge(s, t, r)
    return g


def _table(weights):
    return {r: SimpleNamespace(weight=w) for r, w in weights.items()}


def _all_exact(g, srcs, tgts, table, k, cat, allowed, cap):
    p2, _ = astar_history(g, srcs, tgts, table, k, cat, allowed, cap)
    r3 = reference_search(g, srcs, tgts, table, k, cat, allowed, cap)
    out = {"S2": None if p2 is None else (exact_cost(g, p2.edges, table, k, cat), p2),
           "S3": None if r3 is None else (exact_cost(g, r3.edges, table, k, cat), r3)}
    if len(srcs) == 1:
        r4, _ = layered_reference(g, srcs[0], tgts, table, k, cat, allowed, cap)
        out["S4"] = None if r4 is None else (exact_cost(g, r4[2], table, k, cat), r4)
    return out


def test_hop_cap_counterexample():
    """r3 §6.3 / audit 14, with weights from a table: s->m costs 10 in one hop,
    s->x->m costs 2 in two; only m->y->t reaches t. Cap 3 forces the costly short
    arrival (12); cap 4 admits the cheap long one (4). Cost-only dominance would
    return None at cap 3."""
    g = _graph("sxmyt", [("s", "m", "HEAVY"), ("s", "x", "LIGHT"),
                         ("x", "m", "LIGHT"), ("m", "y", "D"), ("y", "t", "S")])
    table = _table({"HEAVY": 10.0, "LIGHT": 1.0, "D": 1.0, "S": 1.0})
    # HEAVY and LIGHT share a category, so both arrivals land on the SAME
    # augmented state (m, {a}) -- which is what makes cost-only dominance unsound.
    cats = {"HEAVY": "a", "LIGHT": "a", "D": "c", "S": "d"}
    cat = cats.__getitem__
    allowed = set(cats)
    s, t = [g.index_of("s")], [g.index_of("t")]
    for cap, want in ((3, 1200), (4, 400)):          # k = 1: 10+1+1 ; 1+1+1+1
        res = _all_exact(g, s, t, table, 1.0, cat, allowed, cap)
        assert {v[0] for v in res.values()} == {want}, (cap, res)
    assert _all_exact(g, s, t, table, 1.0, cat, allowed, 2) ==         {"S2": None, "S3": None, "S4": None}
    # k = 2 prices the repeated LIGHT: 1 + 2 + 1 + 1.
    res = _all_exact(g, s, t, table, 2.0, cat, allowed, 4)
    assert {v[0] for v in res.values()} == {500}


def test_co_optimal_routes_agree_on_cost():
    g = _graph("sabt", [("s", "a", "P"), ("a", "t", "Q"),
                        ("s", "b", "Q"), ("b", "t", "P")])
    table = _table({"P": 2.5, "Q": 4.0})
    cat = {"P": "x", "Q": "y"}.__getitem__
    res = _all_exact(g, [0], [3], table, 1.2, cat, {"P", "Q"}, 20)
    assert {v[0] for v in res.values()} == {650}
    # Two distinct witnesses exist; any of them is co-optimal, never a disagreement.


def test_multiple_targets_choose_the_cheaper():
    g = _graph(["s", "a", "t1", "t2"], [("s", "t1", "LOUD"), ("s", "a", "Q"),
                                        ("a", "t2", "Q")])
    table = _table({"LOUD": 6.5, "Q": 0.1})
    cat = {"LOUD": "x", "Q": "y"}.__getitem__
    h = static_heuristic(g, [2, 3], table, {"LOUD", "Q"})
    assert h[2] == 0.0 and h[3] == 0.0 and h[0] == pytest.approx(0.2)
    for k, want in ((1.2, 22), (2.0, 30)):        # 0.1 + 0.1k, at scale 100
        res = _all_exact(g, [0], [2, 3], table, k, cat, {"LOUD", "Q"}, 20)
        assert {v[0] for v in res.values()} == {want}


def test_unreachable_and_degenerate_inputs():
    g = _graph("sat", [("s", "a", "P"), ("t", "s", "P")])
    table = _table({"P": 1.0})
    cat = {"P": "x"}.__getitem__
    h = static_heuristic(g, [2], table, {"P"})
    assert h[0] == INF and h[1] == INF
    assert _all_exact(g, [0], [2], table, 1.2, cat, {"P"}, 20) == \
        {"S2": None, "S3": None, "S4": None}
    assert astar_history(g, [], [2], table, 1.2, cat, {"P"})[0] is None
    assert astar_history(g, [0], [], table, 1.2, cat, {"P"})[0] is None


def test_non_walkable_edges_are_ignored_by_heuristic_and_search():
    g = _graph("sat", [("s", "t", "STRUCT"), ("s", "a", "P"), ("a", "t", "P")])
    table = _table({"STRUCT": 0.1, "P": 1.0})
    cat = {"P": "x", "STRUCT": "z"}.__getitem__
    res = _all_exact(g, [0], [2], table, 1.2, cat, {"P"}, 20)
    assert {v[0] for v in res.values()} == {220}


@pytest.mark.parametrize("seed", range(40))
def test_s2_matches_s3_and_s4_on_random_graphs(seed):
    """Randomised multigraphs with tight caps, repeats and several targets."""
    rng = random.Random(seed)
    n = rng.randint(5, 14)
    types = {f"T{i}": round(rng.choice([0.1, 0.3, 2.5, 4.0, 6.5]), 1) for i in range(6)}
    cats = {t: f"c{rng.randint(0, 2)}" for t in types}
    g = _graph([f"n{i}" for i in range(n)], [])
    for _ in range(rng.randint(n, 4 * n)):
        a, b = rng.randrange(n), rng.randrange(n)
        g.add_edge(a, b, rng.choice(sorted(types)))
    table, cat = _table(types), cats.__getitem__
    tg = sorted(rng.sample(range(1, n), rng.randint(1, 2)))
    for cap in (2, 3, 5, 20):
        for k in KS:
            res = _all_exact(g, [0], tg, table, k, cat, set(types), cap)
            vals = {None if v is None else v[0] for v in res.values()}
            assert len(vals) == 1, (seed, cap, k, res)
            p2 = res["S2"]
            if p2 is not None:
                ok, why = validate_route(g, 0, p2[1].edges, tg, set(types), cap)
                assert ok, why


def test_validate_route_reasons():
    g = _graph("sat", [("s", "a", "P"), ("a", "t", "P"), ("t", "s", "X")])
    assert validate_route(g, 0, (), [2], {"P"}, 20) == (False, "empty")
    assert validate_route(g, 0, (1,), [2], {"P"}, 20) == (False, "discontiguous")
    assert validate_route(g, 0, (0,), [2], {"P"}, 20) == (False, "not_at_target")
    assert validate_route(g, 0, (0, 1), [2], {"P"}, 1) == (False, "over_cap")
    assert validate_route(g, 2, (2,), [0], {"P"}, 20) == (False, "not_walkable")
    assert validate_route(g, 0, (0, 1), [2], {"P"}, 20) == (True, "")


# --------------------------------------------------------------------------- #
# S5 transcription identity                                                   #
# --------------------------------------------------------------------------- #
def test_warm_q_matches_production_from_empty_table(frozen):
    src = dict(frozen.entries)["SAMWELL.TARLY@NORTH.SEVENKINGDOMS.LOCAL"]
    cfg = QLearningConfig(episodes=3000, seed=3)
    cost = history_cost_fn(frozen.table, 1.2)
    prod = train(frozen.view, src, frozen.targets, cost, cfg, F.ALLOWED)
    q, path, _ = train_q(frozen.view, src, frozen.targets, cost, cfg, F.ALLOWED)
    assert q == prod.q
    assert (path.edges, path.cost) == (prod.path.edges, prod.path.cost)
    ctx = replay_context(frozen.view, F.ALLOWED)
    rp = replay(frozen.view, src, frozen.targets, cost, q, ctx)
    assert rp.edges == prod.path.edges
