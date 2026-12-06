"""Affine optimality-invariance certificate for the history-dependent cost model.

## The decomposition (verified against `risk.history_cost_fn`)

An action costs its static weight on its category's first appearance and
`weight * k` on every later appearance (`risk.py:1141`). There is **no ceiling
clamp on the repeat step**, so for an ordered route `P`:

    C_k(P) = B(P) + (k - 1) * R(P)

where `B(P)` = sum of static weights (= C_1(P), the "base cost") and `R(P)` = sum
of static weights of edges whose technique category already appeared earlier in
`P` (the "repeat-mass"). The cost is therefore **affine in k**, and the feasible
path set (walks under `allowed`, within `max_hops`) does **not** depend on k —
k only rescales costs, it never gates traversal.

## The certificate

For two routes P, Q:  `ΔC(k) = ΔB + (k - 1)·ΔR`, which is monotone in k. So the
pairwise crossover (when `ΔR ≠ 0`) is `k* = 1 - ΔB/ΔR`. Taking the max over a
finite feasible set preserves monotonicity, giving the endpoint theorem:

> If a route `P*` is globally cost-optimal at both `k = k_lo` and `k = k_hi`,
> then `P*` is cost-optimal for every `k ∈ [k_lo, k_hi]`.

**What this certifies and what it does not.** It certifies *cost-optimality* of a
single route `P*` across the interval. It does **not** by itself assert that `P*`
is the *unique* optimum (ties may appear/disappear at endpoints), nor that an
algorithm returns `P*` at every k (that additionally needs a k-independent
tie-break — which `exact_history_search` has). Both endpoint solves are **full
exact adaptive searches**: the certificate replaces an M-point k-grid of exact
searches with **two**; it does not avoid adaptive search.

The endpoints must be solved by the **same** exact search with identical
feasible-set semantics (not static A* at one end vs exact-history at the other —
A* optimises over simple paths, a different feasible set).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

from ..ad_schema import DEFAULT_TRAVERSAL_SET, category_of
from ..graph import AttackGraph
from ..planners.exact_history import exact_history_search
from ..risk import PROVISIONAL_WEIGHTS, REPEAT_MULTIPLIER, RiskWeight, history_cost_fn, weight_of

__all__ = [
    "base_cost", "repeat_mass", "decompose", "cost_at_k", "crossover_k",
    "CertificateResult", "certify_invariance",
]

_TOL = 1e-9


def base_cost(graph: AttackGraph, edges: Sequence[int],
              table: dict[str, RiskWeight] = PROVISIONAL_WEIGHTS) -> float:
    """B(P): total static weight of the route = its cost at k=1."""
    return sum(weight_of(graph.edges[ei].rel_type, table) for ei in edges)


def repeat_mass(graph: AttackGraph, edges: Sequence[int],
                table: dict[str, RiskWeight] = PROVISIONAL_WEIGHTS) -> float:
    """R(P): static weight of the edges whose category already appeared earlier.

    "Earlier" is by category-set membership — the same rule
    `history_cost_fn` uses to decide the repeat branch — so B and R reconstruct
    the model's own cost exactly (checked by `cost_at_k` against the search).
    """
    seen: set[str] = set()
    total = 0.0
    for ei in edges:
        cat = category_of(graph.edges[ei].rel_type)
        w = weight_of(graph.edges[ei].rel_type, table)
        if cat in seen:
            total += w
        seen.add(cat)
    return total


def decompose(graph: AttackGraph, edges: Sequence[int],
              table: dict[str, RiskWeight] = PROVISIONAL_WEIGHTS) -> tuple[float, float]:
    """(B(P), R(P))."""
    return base_cost(graph, edges, table), repeat_mass(graph, edges, table)


def cost_at_k(b: float, r: float, k: float) -> float:
    """C_k = B + (k-1)R."""
    return b + (k - 1.0) * r


def crossover_k(delta_b: float, delta_r: float) -> float | None:
    """`k*` where two routes' costs cross: k* = 1 - ΔB/ΔR.

    Returns None when ΔR == 0 (the cost gap is constant in k; the two routes
    never cross, so their relative order is fixed for all k).
    """
    if abs(delta_r) < _TOL:
        return None
    return 1.0 - delta_b / delta_r


@dataclass(frozen=True)
class CertificateResult:
    """Outcome of a per-(s,t) invariance certificate over `[k_lo, k_hi]`."""

    interval: tuple[float, float]
    status: str
    """One of: CERTIFIED_COST_INVARIANT, NOT_INVARIANT, INFEASIBLE."""
    certified: bool
    """True iff P* (the k_lo optimum) is still cost-optimal at k_hi — hence,
    by the affine theorem, cost-optimal throughout the interval."""
    p_star_route: tuple[str, ...] | None
    p_star_edges: tuple[int, ...] | None
    base_cost: float | None
    repeat_mass: float | None
    opt_cost_lo: float | None
    opt_cost_hi: float | None
    p_star_cost_hi: float | None
    route_identity_stable: bool
    """Whether the search returns the *same* route string at both endpoints.
    Weaker-but-observable companion to `certified`; differs from it only on ties."""
    assumptions: tuple[str, ...]
    notes: tuple[str, ...] = field(default_factory=tuple)


_ASSUMPTIONS = (
    "C_k(P) = B(P) + (k-1)R(P): cost is affine in k (verified: no ceiling clamp "
    "on the repeat step in history_cost_fn).",
    "The feasible path set is independent of k (k rescales costs; it never gates "
    "traversal or the hop cap).",
    "Both endpoints solved by the same exact search (exact_history_search) with "
    "identical allowed-set and max_hops — not static A* vs exact-history.",
    "Certifies cost-optimality of P* on the closed interval; does NOT assert P* "
    "is the unique optimum unless route_identity_stable and uniqueness are "
    "separately established.",
    "Each endpoint is a full exact adaptive search; the certificate replaces an "
    "M-point grid with 2 solves, it does not avoid adaptive search.",
)


def certify_invariance(graph: AttackGraph,
                       sources: Sequence[int],
                       targets: Sequence[int],
                       k_lo: float = 1.0,
                       k_hi: float = REPEAT_MULTIPLIER,
                       table: dict[str, RiskWeight] = PROVISIONAL_WEIGHTS,
                       allowed_rel_types=None,
                       max_hops: int = 20) -> CertificateResult:
    """Certify (or refute) that one optimal route holds across `[k_lo, k_hi]`.

    Solves the exact search at both endpoints, then checks whether the k_lo
    optimum P* is still cost-optimal at k_hi. If so, the affine theorem makes P*
    cost-optimal throughout the interval.
    """
    allowed = set(DEFAULT_TRAVERSAL_SET if allowed_rel_types is None
                  else allowed_rel_types)
    p_lo = exact_history_search(graph, sources, targets, history_cost_fn(table, k_lo),
                                allowed_rel_types=allowed, max_hops=max_hops)
    p_hi = exact_history_search(graph, sources, targets, history_cost_fn(table, k_hi),
                                allowed_rel_types=allowed, max_hops=max_hops)
    if p_lo is None or p_hi is None:
        return CertificateResult(
            interval=(k_lo, k_hi), status="INFEASIBLE", certified=False,
            p_star_route=None, p_star_edges=None, base_cost=None, repeat_mass=None,
            opt_cost_lo=p_lo.cost if p_lo else None,
            opt_cost_hi=p_hi.cost if p_hi else None, p_star_cost_hi=None,
            route_identity_stable=False, assumptions=_ASSUMPTIONS,
            notes=("No feasible route at one or both endpoints.",))

    b, r = decompose(graph, p_lo.edges, table)
    p_star_cost_hi = cost_at_k(b, r, k_hi)
    certified = abs(p_star_cost_hi - p_hi.cost) < _TOL
    route_stable = p_lo.rel_types(graph) == p_hi.rel_types(graph)
    status = "CERTIFIED_COST_INVARIANT" if certified else "NOT_INVARIANT"
    notes = []
    if certified and not route_stable:
        notes.append("P* stays cost-optimal but a different co-optimal route is "
                     "returned at k_hi (a tie); cost-invariant, route identity not.")
    if not certified:
        notes.append("A cheaper route exists at k_hi, so the optimum switches "
                     "inside the interval; P* is not invariant.")
    return CertificateResult(
        interval=(k_lo, k_hi), status=status, certified=certified,
        p_star_route=tuple(p_lo.rel_types(graph)), p_star_edges=tuple(p_lo.edges),
        base_cost=b, repeat_mass=r, opt_cost_lo=p_lo.cost, opt_cost_hi=p_hi.cost,
        p_star_cost_hi=p_star_cost_hi, route_identity_stable=route_stable,
        assumptions=_ASSUMPTIONS, notes=tuple(notes))


def validate_against_grid(graph: AttackGraph,
                          sources: Sequence[int],
                          targets: Sequence[int],
                          k_lo: float = 1.0,
                          k_hi: float = REPEAT_MULTIPLIER,
                          grid_points: int = 25,
                          table: dict[str, RiskWeight] = PROVISIONAL_WEIGHTS,
                          allowed_rel_types=None,
                          max_hops: int = 20) -> dict:
    """Dense-grid check of a certificate (a validation tool, not the proof).

    Returns the certificate plus, for each of `grid_points` values in
    `[k_lo, k_hi]`, whether P* is cost-optimal there. `sound` is True iff the
    certificate never claims invariance where the grid finds a cheaper route.
    """
    cert = certify_invariance(graph, sources, targets, k_lo, k_hi, table,
                              allowed_rel_types, max_hops)
    allowed = set(DEFAULT_TRAVERSAL_SET if allowed_rel_types is None
                  else allowed_rel_types)
    grid = []
    sound = True
    if cert.p_star_edges is not None:
        b, r = cert.base_cost, cert.repeat_mass
        for i in range(grid_points):
            k = k_lo + (k_hi - k_lo) * i / max(grid_points - 1, 1)
            opt = exact_history_search(graph, sources, targets,
                                       history_cost_fn(table, k),
                                       allowed_rel_types=allowed, max_hops=max_hops)
            p_star_here = cost_at_k(b, r, k)
            is_opt = opt is not None and abs(p_star_here - opt.cost) < _TOL
            grid.append({"k": k, "p_star_cost": p_star_here,
                         "opt_cost": None if opt is None else opt.cost,
                         "p_star_is_optimal": is_opt})
            if cert.certified and not is_opt:
                sound = False
    return {"certificate": cert, "grid": grid, "sound": sound}
