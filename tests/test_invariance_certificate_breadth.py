"""Breadth and edge cases for the affine optimality-invariance certificate.

`tests/test_invariance_certificate.py` (prior session) pins the decomposition and
certificate soundness on the **three documented entry points**. Two gaps are
closed here, added 2026-11-29 for the conference track
(`docs/conference_2026/02_OPTIMALITY_CERTIFICATE.md`):

1. **Breadth.** The certificate is exercised on **every** User principal that has
   a route to tier-0 on the frozen collection (24 of them), not three, over a
   wide interval, against a dense grid of exact solves.

2. **The tie case actually occurs here.** The prior module asserts
   `route_identity_stable is True` on a case where `R = 0`, so it never shows the
   certificate's own distinction firing. This module constructs an instance where
   the certificate reports `CERTIFIED_COST_INVARIANT` while
   `route_identity_stable` is **False** — cost-optimality certified, route
   identity not — and shows the same instance flipping to `NOT_INVARIANT` once
   the interval passes the crossover. That distinction is the certificate's main
   honesty boundary and it must be pinned by a live test, not only by prose.
"""
from __future__ import annotations

import pytest

from stealthpath.ad_schema import (
    DEFAULT_TRAVERSAL_SET, GPO_EXPANSION_EDGES, category_of,
)
from stealthpath.analysis.certificate import (
    certify_invariance, cost_at_k, crossover_k, decompose, validate_against_grid,
)
from stealthpath.graph import AttackGraph, Node
from stealthpath.planners.exact_history import exact_history_search
from stealthpath.risk import history_cost_fn, weight_of

BASE = "data/goad_graph.json"
ALLOWED = set(DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES)


@pytest.fixture(scope="module")
def view() -> AttackGraph:
    return AttackGraph.load(BASE).with_gpo_expansion()


@pytest.fixture(scope="module")
def route_bearing_users(view) -> list[int]:
    """Every User principal with a route to tier-0 under the static (k=1) cost.

    Derived, never hardcoded: the count is asserted separately so a change to
    the collection or the traversal set shows up as a failure rather than
    silently shrinking the breadth of the other tests.
    """
    targets = sorted(view.tier0_targets())
    tset = set(targets)
    out = []
    for i, node in enumerate(view.nodes):
        if node.kind != "User" or i in tset:
            continue
        if exact_history_search(view, [i], targets, history_cost_fn(k=1.0),
                                allowed_rel_types=ALLOWED, max_hops=20) is not None:
            out.append(i)
    return out


def test_the_frozen_collection_has_24_route_bearing_user_entries(route_bearing_users):
    assert len(route_bearing_users) == 24


# --------------------------------------------------------------------------- #
# 1. Breadth on the frozen collection.                                        #
# --------------------------------------------------------------------------- #
def _independent_decompose(graph, edges):
    """B and R recomputed without the certificate module."""
    seen: set[str] = set()
    b = r = 0.0
    for ei in edges:
        cat = category_of(graph.edges[ei].rel_type)
        w = weight_of(graph.edges[ei].rel_type)
        b += w
        if cat in seen:
            r += w
        seen.add(cat)
    return b, r


@pytest.mark.parametrize("k", [1.0, 1.2, 1.5, 2.0, 5.0, 10.0, 50.0])
def test_affine_form_equals_the_searchs_own_cost_for_every_entry(
        view, route_bearing_users, k):
    """For the route the exact search returns at `k`, B + (k-1)R is that route's
    reported cost — on all 24 entries, and with B,R recomputed independently."""
    targets = sorted(view.tier0_targets())
    for i in route_bearing_users:
        path = exact_history_search(view, [i], targets, history_cost_fn(k=k),
                                    allowed_rel_types=ALLOWED, max_hops=20)
        assert path is not None
        b, r = decompose(view, path.edges)
        b2, r2 = _independent_decompose(view, path.edges)
        assert (b, r) == (pytest.approx(b2), pytest.approx(r2))
        assert cost_at_k(b, r, k) == pytest.approx(path.cost, abs=1e-9)


@pytest.mark.parametrize("k_hi,points", [(2.0, 21), (50.0, 21)])
def test_every_entry_is_certified_and_grid_sound(view, route_bearing_users,
                                                 k_hi, points):
    """On the unperturbed collection the certificate holds for all 24 entries over
    [1, k_hi], and a dense grid of exact solves never contradicts it.

    This is the breadth behind Finding 1 of the conference paper: route
    invariance on this collection is not a property of the three entries that
    happen to be documented.
    """
    targets = sorted(view.tier0_targets())
    certified = 0
    for i in route_bearing_users:
        out = validate_against_grid(view, [i], targets, 1.0, k_hi,
                                    grid_points=points,
                                    allowed_rel_types=ALLOWED, max_hops=20)
        cert = out["certificate"]
        assert out["sound"], f"grid contradicted the certificate at {view.nodes[i].name}"
        assert cert.status == "CERTIFIED_COST_INVARIANT", view.nodes[i].name
        assert cert.route_identity_stable is True, view.nodes[i].name
        certified += 1
    assert certified == 24


# --------------------------------------------------------------------------- #
# 2. Cost-invariance is not route identity — a live instance.                  #
# --------------------------------------------------------------------------- #
TIE_ALLOWED = {"GenericAll", "WriteDacl", "MemberOf", "HasSession", "DCSync"}


def _tie_instance() -> AttackGraph:
    """Two competing routes, real relationship types and real weights.

        P* : s -GenericAll(4.0)-> a -WriteDacl(4.0k)-> b -MemberOf(0.1)-> t
             B = 8.1, R = 4.0  =>  C_k = 8.1 + 4(k-1)
        Q  : s -HasSession(6.0)-> c -DCSync(6.5)-> t
             B = 12.5, R = 0   =>  C_k = 12.5 (constant)

    P* is cheaper at k = 1 (8.1 < 12.5) and the two cross at

        k* = 1 - ΔB/ΔR = 1 - (12.5 - 8.1)/(0 - 4.0) = 2.1

    At exactly k = 2.1 both cost 12.5. The search's tie-break is an insertion
    counter, and Q's penultimate node is reached at 6.0 while P*'s is reached at
    4 + 4·2.1 = 12.4, so Q's goal label is pushed first and **Q** is returned.
    P* is still cost-optimal, so the certificate certifies — and reports that the
    route identity did not hold.
    """
    g = AttackGraph([Node(id=n, name=n, kind="User")
                     for n in ("s", "a", "b", "c", "t")], [])
    g.add_edge("s", "a", "GenericAll")
    g.add_edge("a", "b", "WriteDacl")
    g.add_edge("b", "t", "MemberOf")
    g.add_edge("s", "c", "HasSession")
    g.add_edge("c", "t", "DCSync")
    return g


def test_the_tie_instance_crossover_is_where_the_algebra_says():
    g = _tie_instance()
    s, t = g.index_of("s"), g.index_of("t")
    p1 = exact_history_search(g, [s], [t], history_cost_fn(k=1.0),
                              allowed_rel_types=TIE_ALLOWED, max_hops=20)
    b, r = decompose(g, p1.edges)
    assert (b, r) == (pytest.approx(8.1), pytest.approx(4.0))
    # the competitor is the constant-cost route
    assert crossover_k(12.5 - b, 0.0 - r) == pytest.approx(2.1)
    assert cost_at_k(b, r, 2.1) == pytest.approx(12.5)


def test_certified_cost_invariant_with_route_identity_not_stable():
    g = _tie_instance()
    s, t = g.index_of("s"), g.index_of("t")
    cert = certify_invariance(g, [s], [t], 1.0, 2.1,
                              allowed_rel_types=TIE_ALLOWED, max_hops=20)
    assert cert.status == "CERTIFIED_COST_INVARIANT"
    assert cert.certified is True
    assert cert.route_identity_stable is False          # the distinction, live
    assert cert.p_star_route == ("GenericAll", "WriteDacl", "MemberOf")
    assert cert.opt_cost_hi == pytest.approx(12.5)
    assert cert.p_star_cost_hi == pytest.approx(12.5)
    assert any("co-optimal" in n for n in cert.notes)
    # and the certificate is still sound against a dense grid
    out = validate_against_grid(g, [s], [t], 1.0, 2.1, grid_points=41,
                                allowed_rel_types=TIE_ALLOWED, max_hops=20)
    assert out["sound"] is True


def test_the_same_instance_is_not_invariant_past_the_crossover():
    """Past k* the competitor is strictly cheaper, so the certificate must
    refuse. Same graph, wider interval — this is the boundary, not a new case."""
    g = _tie_instance()
    s, t = g.index_of("s"), g.index_of("t")
    cert = certify_invariance(g, [s], [t], 1.0, 2.5,
                              allowed_rel_types=TIE_ALLOWED, max_hops=20)
    assert cert.status == "NOT_INVARIANT"
    assert cert.certified is False
    assert cert.opt_cost_hi == pytest.approx(12.5)       # the competitor
    assert cert.p_star_cost_hi == pytest.approx(14.1)    # P* re-priced, dearer
    out = validate_against_grid(g, [s], [t], 1.0, 2.5, grid_points=41,
                                allowed_rel_types=TIE_ALLOWED, max_hops=20)
    assert out["sound"] is True


@pytest.mark.parametrize("delta_b,delta_r,expected", [
    (3.0, 0.0, None),          # no repeat-mass difference: the order never flips
    (-2.0, 5.0, 1.4),
    (1.0, -4.0, 1.25),         # the signature of every observed boundary switch
    (2.5, -4.0, 1.625),
    (0.5, -4.0, 1.125),
])
def test_crossover_algebra(delta_b, delta_r, expected):
    got = crossover_k(delta_b, delta_r)
    if expected is None:
        assert got is None
    else:
        assert got == pytest.approx(expected)
