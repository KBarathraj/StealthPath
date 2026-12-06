"""Hop-cap soundness of the exact history-aware search (Stage 1 correction).

Guards the Pareto `(cost, hops)` dominance that replaced cost-only dominance in
`exact_history_search`. Background and the mathematical counterexample:
`docs/audit_2026-11/14_EXACT_SEARCH_DOMINANCE_AUDIT.md`,
`docs/execution_2026-11/01_EXACT_SEARCH_CORRECTNESS.md`.

The independent reference below is a **label-correcting (FIFO) Bellman-Ford-style**
Pareto search — a different control flow from the production **label-setting
(heap)** search — so a shared implementation error is unlikely to hide in both.
Both must agree in cost; both must obey the hop cap. Problem-definition helpers
(`category_representatives`, `category_of`, the cost function) are shared on
purpose: they define the problem, not the search.
"""
from __future__ import annotations

from collections import defaultdict, deque

import pytest

from stealthpath.ad_schema import (
    DEFAULT_TRAVERSAL_SET, GPO_EXPANSION_EDGES, category_of,
)
from stealthpath.graph import AttackGraph, Edge, Node
from stealthpath.planners.exact_history import (
    category_representatives, exact_history_search,
)
from stealthpath.risk import history_cost_fn
from stealthpath.risk_properties import route_cost
from stealthpath.synthetic import random_ad

BASE = "data/goad_graph.json"
PERTURBED = "data/goad_graph_perturbed.json"
ALLOWED = set(DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES)
ENTRIES = {
    "SAMWELL.TARLY@NORTH": (4.10, 2, ("WriteOwner", "GPLink")),
    "SQL_SVC@NORTH": (15.10, 4, ("SQLAdmin", "HasSession", "MemberOf", "GenericWrite")),
    "TYWIN.LANNISTER@SEVENKINGDOMS": (
        44.50, 9,
        ("ForceChangePassword", "GenericWrite", "WriteDacl", "AddSelf", "AddMember",
         "WriteOwner", "GenericAll", "GenericAll", "DCSync")),
}


# --------------------------------------------------------------------------- #
# Independent reference: FIFO label-correcting Pareto search on (cost, hops).  #
# --------------------------------------------------------------------------- #
def pareto_reference(graph, sources, targets, cost, allowed, max_hops):
    """Returns (cost, hops, edge_tuple) of a hop-capped optimum, or None.

    Deliberately NOT heap-based: it relaxes labels in FIFO order until the
    Pareto fronts stabilise, which is a structurally different algorithm from the
    production uniform-cost search.
    """
    allowed = set(allowed)
    tset = set(targets)
    reps = category_representatives(graph, allowed)

    def synth(cats):
        return tuple(reps[c] for c in sorted(cats) if c in reps)

    # key=(node,cats) -> list of (cost, hops, parent_key_with_hops, edge_index)
    labels = defaultdict(list)

    def add(key, g, h, par, ei):
        lst = labels[key]
        if any(g2 <= g + 1e-12 and h2 <= h for g2, h2, _, _ in lst):
            return False
        lst[:] = [t for t in lst if not (g <= t[0] + 1e-12 and h <= t[1])]
        lst.append((g, h, par, ei))
        return True

    q = deque()
    for s in sorted(set(sources)):
        if add((s, frozenset()), 0.0, 0, None, None):
            q.append(((s, frozenset()), 0.0, 0))

    while q:
        (node, cats), g, h = q.popleft()
        if not any(abs(g2 - g) < 1e-9 and h2 == h
                   for g2, h2, _, _ in labels[(node, cats)]):
            continue                                  # stale
        if h >= max_hops:
            continue
        hist = synth(cats)
        for ei in graph.out_edge_indices(node):
            e = graph.edges[ei]
            if e.rel_type not in allowed:
                continue
            ng = g + cost(graph, ei, hist)
            nh = h + 1
            if nh > max_hops:
                continue
            ncats = cats | {category_of(e.rel_type)}
            if add((e.target, ncats), ng, nh, (node, cats, h), ei):
                q.append(((e.target, ncats), ng, nh))

    best = None
    for (node, cats), lst in labels.items():
        if node not in tset:
            continue
        for g, h, par, ei in lst:
            if h > 0 and (best is None or g < best[0] - 1e-12):
                best = (g, h, (node, cats), (par, ei))
    if best is None:
        return None
    g, h, key, _ = best
    # reconstruct
    edges = []
    cur_key = key
    # find the winning label record to start the back-walk
    rec = min((r for r in labels[key] if r[1] == h and abs(r[0] - g) < 1e-9),
              key=lambda r: r[1])
    par, ei = rec[2], rec[3]
    while par is not None:
        edges.append(ei)
        pnode, pcats, ph = par
        prec = min((r for r in labels[(pnode, pcats)]
                    if r[1] == ph), key=lambda r: r[0])
        par, ei = prec[2], prec[3]
    edges.reverse()
    return (g, h, tuple(edges))


# --------------------------------------------------------------------------- #
# Test A — the binding-cap counterexample (cost-only dominance is unsound).    #
# --------------------------------------------------------------------------- #
def _counterexample_graph():
    """5 nodes s,x,m,y,t. Two arrivals at (m, {acl_abuse}):

      B: s --GenericAll--> m           cost 10, hops 1   (costly, short)
      A: s --GenericAll--> x --GenericAll--> m   cost  2, hops 2 (cheap, long)

    The only route to t is m --DCSync--> y --HasSession--> t (2 more hops).
    With cap=3 only B can complete (1+2=3); A cannot (2+2=4). Cost-only
    dominance keeps A and discards B, so it returns None; the true capped
    optimum is B's route at cost 12.
    """
    nodes = [Node(id=n, name=n, kind="User") for n in ("s", "x", "m", "y", "t")]
    g = AttackGraph(nodes, [])
    # explicit per-edge costs via a side table keyed by edge index
    g.add_edge("s", "m", "GenericAll")   # e0  acl_abuse
    g.add_edge("s", "x", "GenericAll")   # e1  acl_abuse
    g.add_edge("x", "m", "GenericAll")   # e2  acl_abuse
    g.add_edge("m", "y", "DCSync")       # e3  domain_replication
    g.add_edge("y", "t", "HasSession")   # e4  session
    weights = {0: 10.0, 1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0}

    def cost(graph, ei, path_so_far):
        return weights[ei]

    allowed = {"GenericAll", "DCSync", "HasSession"}
    return g, cost, allowed


def test_A_binding_cap_counterexample_finds_true_optimum():
    g, cost, allowed = _counterexample_graph()
    s = [g.index_of("s")]
    t = [g.index_of("t")]

    path = exact_history_search(g, s, t, cost, allowed_rel_types=allowed, max_hops=3)
    assert path is not None, "corrected search must find the hop-capped optimum"
    assert path.cost == pytest.approx(12.0)
    assert path.length == 3
    assert path.rel_types(g) == ["GenericAll", "DCSync", "HasSession"]
    # route truly costs what is reported
    assert route_cost(cost, g, path.edges) == pytest.approx(path.cost)

    # The independent reference agrees.
    ref = pareto_reference(g, s, t, cost, allowed, max_hops=3)
    assert ref is not None and ref[0] == pytest.approx(12.0) and ref[1] == 3


def test_A_demonstrates_cost_only_dominance_would_fail():
    """A minimal cost-only searcher returns None on the same instance — this is
    the bug the correction fixes, pinned so the counterexample stays live."""
    import heapq
    g, cost, allowed = _counterexample_graph()
    reps = category_representatives(g, set(allowed))

    def synth(cats):
        return tuple(reps[c] for c in sorted(cats) if c in reps)

    def cost_only(sources, targets, max_hops):
        counter = 0
        heap = []
        best = {}
        hops = {}
        for s in sources:
            st = (s, frozenset())
            best[st] = 0.0
            hops[st] = 0
            heapq.heappush(heap, (0.0, counter, s, frozenset()))
            counter += 1
        while heap:
            total, _, node, cats = heapq.heappop(heap)
            st = (node, cats)
            if total > best.get(st, float("inf")):
                continue
            if node in set(targets) and hops[st] > 0:
                return total
            if hops[st] >= max_hops:
                continue
            for ei in g.out_edge_indices(node):
                e = g.edges[ei]
                if e.rel_type not in allowed:
                    continue
                nxt = (e.target, cats | {category_of(e.rel_type)})
                nt = total + cost(g, ei, synth(cats))
                if nt < best.get(nxt, float("inf")):
                    best[nxt] = nt
                    hops[nxt] = hops[st] + 1
                    heapq.heappush(heap, (nt, counter, nxt[0], nxt[1]))
                    counter += 1
        return None

    s = [g.index_of("s")]
    t = [g.index_of("t")]
    assert cost_only(s, t, 3) is None            # the defect: valid route lost
    # corrected production does not lose it
    assert exact_history_search(g, s, t, cost,
                                allowed_rel_types=allowed, max_hops=3).cost == pytest.approx(12.0)


# --------------------------------------------------------------------------- #
# Test B — production vs independent reference on random graphs.               #
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("seed", [0, 1, 2, 7, 17, 42])
def test_B_reference_agreement_on_random_graphs(seed):
    g = random_ad(seed=seed)
    srcs, tgts = g.entry_nodes(), g.target_nodes()
    cost = history_cost_fn()
    prod = exact_history_search(g, srcs, tgts, cost)
    ref = pareto_reference(g, srcs, tgts, cost, DEFAULT_TRAVERSAL_SET, max_hops=20)
    if prod is None and ref is None:
        pytest.skip("no route on this graph")
    assert prod is not None and ref is not None
    assert prod.cost == pytest.approx(ref[0])
    assert route_cost(cost, g, prod.edges) == pytest.approx(prod.cost)


# --------------------------------------------------------------------------- #
# Test C — documented frozen cases: routes/costs unchanged + reference agrees. #
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("entry", list(ENTRIES))
def test_C_documented_cases_unchanged(entry):
    g = AttackGraph.load(BASE)
    view = g.with_gpo_expansion()
    tgts = sorted(view.tier0_targets())
    cost = history_cost_fn()
    exp_cost, exp_hops, exp_route = ENTRIES[entry]

    prod = exact_history_search(view, view.find(name=entry), tgts, cost,
                                allowed_rel_types=ALLOWED, max_hops=20)
    assert prod is not None
    assert prod.cost == pytest.approx(exp_cost)
    assert prod.length == exp_hops
    assert tuple(prod.rel_types(view)) == exp_route
    assert route_cost(cost, view, prod.edges) == pytest.approx(prod.cost)

    ref = pareto_reference(view, view.find(name=entry), tgts, cost, ALLOWED, 20)
    assert ref is not None and ref[0] == pytest.approx(exp_cost) and ref[1] == exp_hops


# --------------------------------------------------------------------------- #
# Test D — hop-cap behaviour.                                                  #
# --------------------------------------------------------------------------- #
def test_D1_documented_cases_do_not_bind_the_cap():
    """At the documented cap (20) the result equals an effectively uncapped run
    (1000): the cap does not bind, so the Stage-1 change leaves them exact."""
    g = AttackGraph.load(BASE)
    view = g.with_gpo_expansion()
    tgts = sorted(view.tier0_targets())
    cost = history_cost_fn()
    for entry in ENTRIES:
        src = view.find(name=entry)
        a = exact_history_search(view, src, tgts, cost, allowed_rel_types=ALLOWED, max_hops=20)
        b = exact_history_search(view, src, tgts, cost, allowed_rel_types=ALLOWED, max_hops=1000)
        assert a.cost == pytest.approx(b.cost)
        assert a.rel_types(view) == b.rel_types(view)


def test_D2_binding_cap_is_enforced_without_losing_a_feasible_route():
    g, cost, allowed = _counterexample_graph()
    s = [g.index_of("s")]
    t = [g.index_of("t")]
    # cap 3: the 3-hop route fits and must be found
    assert exact_history_search(g, s, t, cost, allowed_rel_types=allowed, max_hops=3).length == 3
    # cap 2: no route of <=2 hops exists -> correctly None (cap genuinely binds)
    assert exact_history_search(g, s, t, cost, allowed_rel_types=allowed, max_hops=2) is None


# --------------------------------------------------------------------------- #
# Test E — perturbed historical cases agree with the reference.               #
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("entry", list(ENTRIES))
def test_E_perturbed_cases_agree_with_reference(entry):
    import os
    if not os.path.exists(PERTURBED):
        pytest.skip("perturbed graph is a local-only artifact; not present")
    g = AttackGraph.load(PERTURBED)
    view = g.with_gpo_expansion()
    tgts = sorted(view.tier0_targets())
    cost = history_cost_fn()
    prod = exact_history_search(view, view.find(name=entry), tgts, cost,
                                allowed_rel_types=ALLOWED, max_hops=20)
    ref = pareto_reference(view, view.find(name=entry), tgts, cost, ALLOWED, 20)
    assert prod is not None and ref is not None
    assert prod.cost == pytest.approx(ref[0])
    assert route_cost(cost, view, prod.edges) == pytest.approx(prod.cost)
