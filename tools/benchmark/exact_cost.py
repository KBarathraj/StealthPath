"""Exact integer pricing and validity of a route (clarification v1 §4).

Solvers accumulate floats in their own order; agreement is judged on the exact
cost of each solver's *witness*, recomputed here in integers at SCALE = 100.
Every walkable weight is a multiple of 0.1 and both registered k values make
k * SCALE / 10 an integer, so a first use costs 10n and a repeat costs n*k*10,
with n = 10w. Both conditions are asserted, never assumed.
"""
from __future__ import annotations

from fractions import Fraction

from stealthpath.risk import weight_of

SCALE = 100


def tenths(rel: str, table) -> int:
    w = Fraction(str(weight_of(rel, table)))
    n = w * 10
    if n.denominator != 1:
        raise ValueError(f"{rel}: weight {w} is not a multiple of 0.1")
    return int(n)


def k_factor(k: float) -> int:
    """Integer cost of one tenth-unit repeated, at SCALE: k * SCALE / 10."""
    f = Fraction(str(k)) * SCALE / 10
    if f.denominator != 1:
        raise ValueError(f"k={k} is not exact at SCALE={SCALE}")
    return int(f)


def exact_cost(graph, edges, table, k: float, cat_of) -> int:
    """C_k of the edge sequence, times SCALE, in exact integers."""
    kf = k_factor(k)
    first = SCALE // 10
    seen, total = set(), 0
    for ei in edges:
        t = graph.edges[ei].rel_type
        n = tenths(t, table)
        c = cat_of(t)
        total += n * (kf if c in seen else first)
        seen.add(c)
    return total


def exact_cost_fraction(graph, edges, table, k: float, cat_of) -> Fraction:
    """Independent cross-check of `exact_cost` with Fractions."""
    kk = Fraction(str(k))
    seen, total = set(), Fraction(0)
    for ei in edges:
        t = graph.edges[ei].rel_type
        w = Fraction(str(weight_of(t, table)))
        c = cat_of(t)
        total += w * kk if c in seen else w
        seen.add(c)
    return total


def validate_route(graph, source: int, edges, targets, allowed, max_hops: int):
    """(ok, reason). A route is valid iff it is >= 1 hop, contiguous from
    `source`, uses only walkable types, stays within the cap and ends in T."""
    if not edges:
        return False, "empty"
    if len(edges) > max_hops:
        return False, "over_cap"
    node = source
    for ei in edges:
        e = graph.edges[ei]
        if e.source != node:
            return False, "discontiguous"
        if e.rel_type not in allowed:
            return False, "not_walkable"
        node = e.target
    if node not in set(targets):
        return False, "not_at_target"
    return True, ""
