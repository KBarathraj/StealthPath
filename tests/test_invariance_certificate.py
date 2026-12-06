"""Affine optimality-invariance certificate (Stage 2).

Guards `stealthpath/analysis/certificate.py`: that B/R reconstruct the model's
own cost, that the endpoint certificate agrees with a dense grid of exact
searches, and that the certificate distinguishes cost-optimality from route
identity. Documented R(P) values live here, not in production.
"""
from __future__ import annotations

import pytest

from stealthpath.ad_schema import DEFAULT_TRAVERSAL_SET, GPO_EXPANSION_EDGES
from stealthpath.analysis.certificate import (
    certify_invariance, cost_at_k, crossover_k, decompose, validate_against_grid,
)
from stealthpath.graph import AttackGraph
from stealthpath.planners.exact_history import exact_history_search
from stealthpath.risk import history_cost_fn
from stealthpath.synthetic import random_ad

BASE = "data/goad_graph.json"
ALLOWED = set(DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES)
# documented (B, R) on the frozen base graph, with_gpo_expansion view
DOCUMENTED = {
    "SAMWELL.TARLY@NORTH": (4.10, 0.00),
    "SQL_SVC@NORTH": (15.10, 0.00),
    "TYWIN.LANNISTER@SEVENKINGDOMS": (39.50, 25.00),
}


@pytest.fixture(scope="module")
def view():
    return AttackGraph.load(BASE).with_gpo_expansion()


# ----- decomposition reconstructs the model's own cost ----------------------- #
@pytest.mark.parametrize("entry", list(DOCUMENTED))
def test_decomposition_matches_documented_B_and_R(view, entry):
    tgts = sorted(view.tier0_targets())
    p = exact_history_search(view, view.find(name=entry), tgts, history_cost_fn(),
                             allowed_rel_types=ALLOWED, max_hops=20)
    b, r = decompose(view, p.edges)
    exp_b, exp_r = DOCUMENTED[entry]
    assert b == pytest.approx(exp_b)
    assert r == pytest.approx(exp_r)


@pytest.mark.parametrize("entry", list(DOCUMENTED))
@pytest.mark.parametrize("k", [1.0, 1.2, 1.5, 2.0, 5.0, 10.0])
def test_affine_cost_reconstructs_exact_search_cost(view, entry, k):
    """C_k = B + (k-1)R must equal the exact search's cost for the *fixed* route
    P* across k — the affine decomposition verified against the implementation."""
    tgts = sorted(view.tier0_targets())
    p_star = exact_history_search(view, view.find(name=entry), tgts, history_cost_fn(),
                                  allowed_rel_types=ALLOWED, max_hops=20)
    b, r = decompose(view, p_star.edges)
    # re-score the SAME route under history_cost_fn(k) via a fresh search is not
    # right (search may pick another route); instead re-score P* directly.
    from stealthpath.risk_properties import route_cost
    scored = route_cost(history_cost_fn(k=k), view, p_star.edges)
    assert cost_at_k(b, r, k) == pytest.approx(scored)


# ----- endpoint certificate agrees with a dense grid ------------------------- #
@pytest.mark.parametrize("entry", list(DOCUMENTED))
def test_certificate_is_sound_on_documented_cases(view, entry):
    tgts = sorted(view.tier0_targets())
    out = validate_against_grid(view, view.find(name=entry), tgts,
                                k_lo=1.0, k_hi=2.0, grid_points=25,
                                allowed_rel_types=ALLOWED, max_hops=20)
    cert = out["certificate"]
    assert cert.status == "CERTIFIED_COST_INVARIANT"
    assert cert.certified is True
    assert out["sound"] is True            # never certifies where grid finds cheaper


def test_certificate_certifies_over_wide_interval(view):
    """TYWIN has R=25>0 yet its route is invariant to k=50 — a non-vacuous
    certificate (the antecedent does real work)."""
    tgts = sorted(view.tier0_targets())
    cert = certify_invariance(view, view.find(name="TYWIN.LANNISTER@SEVENKINGDOMS"),
                              tgts, k_lo=1.0, k_hi=50.0,
                              allowed_rel_types=ALLOWED, max_hops=20)
    assert cert.certified is True
    assert cert.repeat_mass == pytest.approx(25.0)


# ----- crossover algebra ----------------------------------------------------- #
def test_crossover_none_when_delta_R_zero():
    assert crossover_k(delta_b=3.0, delta_r=0.0) is None
    assert crossover_k(delta_b=-3.0, delta_r=0.0) is None


def test_crossover_value_and_direction():
    # ΔB=-2, ΔR=+5 -> k* = 1 - (-2/5) = 1.4
    assert crossover_k(-2.0, 5.0) == pytest.approx(1.4)
    # a crossover outside [1,K] means no switch inside the interval
    kstar = crossover_k(delta_b=-1.0, delta_r=0.5)  # 1 - (-1/0.5) = 3.0
    assert kstar == pytest.approx(3.0)


# ----- cost-optimality vs route identity, and infeasible handling ------------ #
def test_distinguishes_cost_invariance_from_route_identity(view):
    tgts = sorted(view.tier0_targets())
    cert = certify_invariance(view, view.find(name="SAMWELL.TARLY@NORTH"), tgts,
                              k_lo=1.0, k_hi=1.2, allowed_rel_types=ALLOWED, max_hops=20)
    # R=0 -> cost is literally k-invariant, route stable too
    assert cert.certified is True
    assert cert.route_identity_stable is True
    assert cert.repeat_mass == pytest.approx(0.0)


def test_infeasible_endpoints_reported_not_crashed(view):
    # empty target set -> no route -> INFEASIBLE, not an exception
    cert = certify_invariance(view, view.find(name="SAMWELL.TARLY@NORTH"), [],
                              allowed_rel_types=ALLOWED, max_hops=20)
    assert cert.status == "INFEASIBLE"
    assert cert.certified is False


@pytest.mark.parametrize("seed", [0, 1, 17])
def test_certificate_sound_on_random_graphs(seed):
    g = random_ad(seed=seed)
    srcs, tgts = g.entry_nodes(), g.target_nodes()
    if exact_history_search(g, srcs, tgts, history_cost_fn()) is None:
        pytest.skip("no route")
    out = validate_against_grid(g, srcs, tgts, k_lo=1.0, k_hi=3.0, grid_points=15,
                                allowed_rel_types=DEFAULT_TRAVERSAL_SET, max_hops=20)
    # soundness: whenever certified, the grid confirms P* optimal everywhere
    assert out["sound"] is True
