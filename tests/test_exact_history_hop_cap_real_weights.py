"""The hop-cap dominance defect under the project's OWN weight table.

`tests/test_exact_history_hop_cap.py` proves cost-only dominance unsound with a
hand-supplied per-edge cost function. That is enough to establish the rule is
wrong, but it leaves a reviewer's question open: can the defect fire with
`risk.PROVISIONAL_WEIGHTS` and `risk.history_cost_fn`, where an edge's price is
fixed by its relationship type and the only freedom is the route's shape?

It can, and this module pins the instance. Added 2026-11-29 (conference track,
`docs/conference_2026/01_ALGORITHM_CORRECTNESS.md`).

The construction, all real relationship types and real weights, k = 1.2:

    B (costly, short)   s -AddKeyCredentialLink(5.5)-> u -HasSIDHistory(0.3)-> m
                        cost 5.80, 2 hops, categories {acl_abuse, credential_access}

    A (cheap, long)     s -HasSIDHistory(0.3)-> v -GenericAll(4.0)-> w
                          -HasSIDHistory(0.3*1.2 = 0.36)-> m
                        cost 4.66, 3 hops, same category set

Both arrive at the *same* augmented state `(m, {acl_abuse, credential_access})`,
so cost-only dominance keeps A and discards B. The only exit from `m` is
`DCSync` (1 hop), so under `max_hops = 3` only B can finish. Cost-only therefore
reports *no route* where the true capped optimum is 12.30; Pareto `(cost, hops)`
dominance keeps both labels and finds it.

The repeat penalty is load-bearing here: A's third edge is a *second*
`credential_access` step, which is what the history model charges `k` for. The
instance is thus specific to this cost model, not a generic shortest-path
artefact.
"""
from __future__ import annotations

import heapq

import pytest

from stealthpath.ad_schema import category_of
from stealthpath.graph import AttackGraph, Node
from stealthpath.planners.exact_history import (
    category_representatives, exact_history_search,
)
from stealthpath.risk import history_cost_fn, weight_of
from stealthpath.risk_properties import route_cost

K = 1.2
ALLOWED = {"AddKeyCredentialLink", "HasSIDHistory", "GenericAll", "DCSync"}


def _instance() -> AttackGraph:
    names = ["s", "u", "v", "w", "m", "t"]
    g = AttackGraph([Node(id=n, name=n, kind="User") for n in names], [])
    g.add_edge("s", "u", "AddKeyCredentialLink")   # 5.5  acl_abuse
    g.add_edge("u", "m", "HasSIDHistory")          # 0.3  credential_access
    g.add_edge("s", "v", "HasSIDHistory")          # 0.3  credential_access
    g.add_edge("v", "w", "GenericAll")             # 4.0  acl_abuse
    g.add_edge("w", "m", "HasSIDHistory")          # 0.3 * K  (category repeat)
    g.add_edge("m", "t", "DCSync")                 # 6.5  domain_replication
    return g


def _cost_only_search(g: AttackGraph, source: int, targets: set[int],
                      cost, max_hops: int):
    """The pre-correction rule, isolated: cheapest arrival per augmented state,
    hop count carried along with it. Returns the reported cost or None."""
    reps = category_representatives(g, set(ALLOWED))

    def synth(cats):
        return tuple(reps[c] for c in sorted(cats) if c in reps)

    best: dict = {}
    hops: dict = {}
    heap: list = []
    counter = 0
    start = (source, frozenset())
    best[start], hops[start] = 0.0, 0
    heapq.heappush(heap, (0.0, counter, source, frozenset()))
    counter += 1
    while heap:
        total, _, node, cats = heapq.heappop(heap)
        state = (node, cats)
        if total > best.get(state, float("inf")):
            continue
        if node in targets and hops[state] > 0:
            return total
        if hops[state] >= max_hops:
            continue
        for ei in g.out_edge_indices(node):
            edge = g.edges[ei]
            if edge.rel_type not in ALLOWED:
                continue
            nxt = (edge.target, cats | {category_of(edge.rel_type)})
            new_total = total + cost(g, ei, synth(cats))
            if new_total < best.get(nxt, float("inf")):
                best[nxt], hops[nxt] = new_total, hops[state] + 1
                heapq.heappush(heap, (new_total, counter, nxt[0], nxt[1]))
                counter += 1
    return None


def test_the_two_arrivals_are_what_the_weight_table_says():
    """The instance's premise is arithmetic on the real table, not a guess."""
    assert weight_of("AddKeyCredentialLink") == pytest.approx(5.5)
    assert weight_of("HasSIDHistory") == pytest.approx(0.3)
    assert weight_of("GenericAll") == pytest.approx(4.0)
    assert weight_of("DCSync") == pytest.approx(6.5)
    assert category_of("AddKeyCredentialLink") == category_of("GenericAll")
    # B: short and costly; A: long and cheap; same category set on arrival.
    assert 5.5 + 0.3 == pytest.approx(5.80)
    assert 0.3 + 4.0 + 0.3 * K == pytest.approx(4.66)
    assert 4.66 < 5.80


def test_pareto_search_finds_the_capped_optimum_under_real_weights():
    g = _instance()
    s, t = g.index_of("s"), g.index_of("t")
    cost = history_cost_fn(k=K)
    path = exact_history_search(g, [s], [t], cost,
                                allowed_rel_types=ALLOWED, max_hops=3)
    assert path is not None, "a feasible 3-hop route exists and must be found"
    assert path.cost == pytest.approx(12.30)
    assert path.length == 3
    assert path.rel_types(g) == ["AddKeyCredentialLink", "HasSIDHistory", "DCSync"]
    # the route genuinely costs what is reported, re-priced by the model itself
    assert route_cost(cost, g, path.edges) == pytest.approx(path.cost)


def test_cost_only_dominance_loses_that_route_under_real_weights():
    g = _instance()
    s, t = g.index_of("s"), g.index_of("t")
    cost = history_cost_fn(k=K)
    assert _cost_only_search(g, s, {t}, cost, max_hops=3) is None


@pytest.mark.parametrize("cap", [4, 5, 20])
def test_the_two_rules_agree_once_the_cap_stops_binding(cap):
    """With hop budget to spare the cheap-long arrival wins and both rules agree
    — the correction is a no-op exactly where the cap does not bind."""
    g = _instance()
    s, t = g.index_of("s"), g.index_of("t")
    cost = history_cost_fn(k=K)
    pareto = exact_history_search(g, [s], [t], cost,
                                  allowed_rel_types=ALLOWED, max_hops=cap)
    assert pareto is not None
    assert pareto.cost == pytest.approx(11.16)
    assert pareto.rel_types(g) == [
        "HasSIDHistory", "GenericAll", "HasSIDHistory", "DCSync"]
    assert _cost_only_search(g, s, {t}, cost, max_hops=cap) == pytest.approx(11.16)


def test_cap_two_is_genuinely_infeasible():
    """Guards against the opposite error — the corrected search must still obey
    the cap, not return a longer route when none fits."""
    g = _instance()
    s, t = g.index_of("s"), g.index_of("t")
    cost = history_cost_fn(k=K)
    assert exact_history_search(g, [s], [t], cost,
                                allowed_rel_types=ALLOWED, max_hops=2) is None
