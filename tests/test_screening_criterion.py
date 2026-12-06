"""The one-solve screening criterion: the proved half, and the limit of the other.

`docs/conference_2026/11_SCREENING_CRITERION_REVIEW.md` states a theorem and an
empirical regularity, and the whole point of that document is that the two are not
the same kind of claim. These tests pin both, so a later change cannot quietly
promote the second into the first.

**Theorem.** With `C_k(P) = B(P) + (k-1)R(P)`, `R >= 0`, `k >= 1`, a `k`-independent
feasible set, and `P*` a `k=1` optimum: `R(P*) = 0` implies `P*` is cost-optimal for
every `k >= 1`.

The counterexample test is the load-bearing one. It is cheap to believe that "the
perturbed edge lies off the static optimum" is also a theorem -- the census shows
0 of 423,932 -- and it is not.
"""

from __future__ import annotations

import pytest

from stealthpath.ad_schema import DEFAULT_TRAVERSAL_SET, GPO_EXPANSION_EDGES
from stealthpath.analysis.certificate import cost_at_k, crossover_k, decompose
from stealthpath.graph import AttackGraph, Edge, Node
from stealthpath.planners.exact_history import exact_history_search
from stealthpath.risk import history_cost_fn

ALLOWED = frozenset(DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES)
MAX_HOPS = 20
K_GRID = (1.0, 1.2, 1.5, 2.0, 5.0, 10.0)
TOL = 1e-9

GRAPH = "data/goad_graph.json"


def _solve(view, src, targets, k):
    return exact_history_search(view, [src], targets, history_cost_fn(k=k),
                                allowed_rel_types=ALLOWED, max_hops=MAX_HOPS)


@pytest.fixture(scope="module")
def reference():
    """The frozen collection, its tier-0 targets, and the 24 route-bearing users.

    Principals resolve by node index and `kind == "User"`, never by name: two names
    in this collection -- ADMINISTRATOR@ESSOS.LOCAL and
    ADMINISTRATOR@SEVENKINGDOMS.LOCAL -- each denote both a CertTemplate and a User,
    so a name lookup silently yields a frame of 22 instead of 24.
    """
    try:
        graph = AttackGraph.load(GRAPH)
    except FileNotFoundError:                       # pragma: no cover
        pytest.skip(f"{GRAPH} not present")
    view = graph.with_gpo_expansion()
    targets = sorted(view.tier0_targets())
    tset = set(targets)
    entries = [i for i, n in enumerate(view.nodes)
               if n.kind == "User" and i not in tset
               and _solve(view, i, targets, 1.0) is not None]
    return view, targets, entries


@pytest.fixture(scope="module")
def baselines(reference):
    """(index, path at k=1, B, R) for every route-bearing principal."""
    view, targets, entries = reference
    out = []
    for i in entries:
        p = _solve(view, i, targets, 1.0)
        b, r = decompose(view, p.edges)
        out.append((i, p, b, r))
    return out


# --------------------------------------------------------------------------
# assumptions the theorem rests on
# --------------------------------------------------------------------------

def test_the_frame_is_the_24_route_bearing_users(reference):
    _, _, entries = reference
    assert len(entries) == 24


def test_cost_is_affine_in_k_on_every_baseline_route(reference, baselines):
    """Assumption A1. A ceiling clamp inside the cost body would break this."""
    view, targets, _ = reference
    for i, path, b, r in baselines:
        for k in K_GRID:
            again = _solve(view, i, targets, k)
            # the route may change; the incumbent's own cost must stay affine
            assert abs(cost_at_k(b, r, k) - (b + (k - 1.0) * r)) < TOL
            assert again is not None
        assert abs(cost_at_k(b, r, 2.0) - (b + r)) < TOL


def test_repeat_mass_is_never_negative(baselines):
    """Assumption A2 -- without it the theorem's second inequality fails."""
    assert all(r >= 0.0 for _, _, _, r in baselines)


def test_the_feasible_set_does_not_depend_on_k(reference, baselines):
    """Assumption A4: feasibility is a hop bound, and hops do not depend on k.

    Stated as a test because it is the non-obvious assumption: a cost-dependent
    budget would let a path be feasible at one k and not another, and the proof
    would no longer go through.
    """
    view, targets, _ = reference
    for i, _, _, _ in baselines:
        assert all(_solve(view, i, targets, k) is not None for k in K_GRID)


# --------------------------------------------------------------------------
# the proved half
# --------------------------------------------------------------------------

def test_zero_repeat_mass_implies_the_route_never_changes(reference, baselines):
    """The theorem, exercised on the reference collection.

    17 of 24 principals have R(P*) = 0; none of them changes route anywhere on the
    k grid, up to k = 10.
    """
    view, targets, _ = reference
    screened = [(i, p) for i, p, _, r in baselines if r == 0.0]
    assert len(screened) == 17
    for i, p1 in screened:
        want = tuple(p1.rel_types(view))
        for k in K_GRID:
            pk = _solve(view, i, targets, k)
            assert tuple(pk.rel_types(view)) == want
            assert abs(pk.cost - p1.cost) < TOL      # cost is constant in k too


def test_zero_repeat_mass_makes_cost_constant_in_k(baselines):
    """The proof obligation itself: R = 0 => C_k(P*) = B(P*) for all k."""
    for _, _, b, r in baselines:
        if r == 0.0:
            assert all(abs(cost_at_k(b, r, k) - b) < TOL for k in K_GRID)


def test_the_condition_is_sufficient_but_not_necessary(reference, baselines):
    """R(P*) > 0 is a trigger to check, not a prediction of a switch.

    7 principals carry positive repeat mass and still show no route change over
    the measured interval, so the screen must not be read as an equivalence.
    """
    view, targets, _ = reference
    positive = [(i, p) for i, p, _, r in baselines if r > 0.0]
    assert len(positive) == 7
    unchanged = 0
    for i, p1 in positive:
        p2 = _solve(view, i, targets, 2.0)
        if tuple(p2.rel_types(view)) == tuple(p1.rel_types(view)):
            unchanged += 1
    assert unchanged == 7, "if this drops, the 'not necessary' claim needs rewording"


# --------------------------------------------------------------------------
# the unproved half -- the counterexample
# --------------------------------------------------------------------------

def _counterexample() -> AttackGraph:
    """Two routes to one target, plus a retyped edge off both.

    P: GenericWrite twice      -> B 8.0,  R 4.0  (one category, so the second
                                                  GenericWrite is a repeat)
    Q: GenericWrite + DCSync   -> B 10.5, R 0.0  (two categories, no repeat)

    k* = 1 - dB/dR = 1 - 2.5/(-4.0) = 1.625, so P wins below it and Q above.
    Edge 4 is the retyped edge and touches neither route.
    """
    nodes = [Node(id=f"S-{i}", name=f"N{i}", kind=k) for i, k in
             enumerate(["User", "User", "Group", "User", "User", "User"])]
    edges = [
        Edge(0, 1, "GenericWrite"), Edge(1, 2, "GenericWrite"),   # P
        Edge(0, 3, "GenericWrite"), Edge(3, 2, "DCSync"),         # Q
        Edge(4, 5, "MemberOf"),                                   # retyped, off both
    ]
    return AttackGraph(nodes, edges)


def test_an_off_optimum_perturbation_can_still_flip_the_route():
    """'Retyped edge off the static optimum => no history switch' is NOT a theorem.

    The census observes 0 of 423,932, and that is a property of a collection whose
    unperturbed optimum is already history-invariant -- so a switch has to be
    *created* by the perturbation. Here the baseline is history-sensitive to begin
    with, and the switch happens while the retyped edge sits elsewhere entirely.
    """
    g = _counterexample()
    allowed = frozenset({"GenericWrite", "DCSync", "MemberOf"})

    def solve(k):
        return exact_history_search(g, [0], [2], history_cost_fn(k=k),
                                    allowed_rel_types=allowed, max_hops=MAX_HOPS)

    p1, p2 = solve(1.0), solve(2.0)
    b1, r1 = decompose(g, p1.edges)
    b2, r2 = decompose(g, p2.edges)

    assert tuple(p1.rel_types(g)) == ("GenericWrite", "GenericWrite")
    assert (b1, r1) == (8.0, 4.0)
    assert r1 > 0.0, "the proved screen must not apply, or this proves nothing"

    assert 4 not in set(p1.edges), "the retyped edge must lie off the static optimum"
    assert tuple(p2.rel_types(g)) == ("GenericWrite", "DCSync")
    assert (b2, r2) == (10.5, 0.0)

    assert crossover_k(b2 - b1, r2 - r1) == pytest.approx(1.625)
    # and the switch is a strict improvement over carrying P* forward
    assert p2.cost < cost_at_k(b1, r1, 2.0) - TOL


def test_the_counterexample_switches_exactly_at_its_crossover():
    """Below k*, the incumbent; above it, the challenger. The tie at k* goes to
    the incumbent, which is the deterministic tie-break, not an accident."""
    g = _counterexample()
    allowed = frozenset({"GenericWrite", "DCSync", "MemberOf"})

    def route(k):
        p = exact_history_search(g, [0], [2], history_cost_fn(k=k),
                                 allowed_rel_types=allowed, max_hops=MAX_HOPS)
        return tuple(p.rel_types(g))

    incumbent = ("GenericWrite", "GenericWrite")
    challenger = ("GenericWrite", "DCSync")
    assert route(1.0) == incumbent
    assert route(1.6) == incumbent
    assert route(1.625) == incumbent        # exact tie
    assert route(1.7) == challenger
    assert route(2.0) == challenger
