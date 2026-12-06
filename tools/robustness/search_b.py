"""Study B search: a label-setting copy of `exact_history_search` with the
partition injected (protocol §8, Gate C / Gate E note).

Why a copy and not a parameter. `category_of` is called as a module function in
four places (search, representatives, cost, certificate), so no partition can be
passed to the production code. Rather than edit `stealthpath/` (forbidden), the
algorithm is transcribed line for line: same Pareto (cost, hops) dominance, same
monotone insertion counter, same synthesised history, same floating-point
accumulation order. Under P0 it must therefore reproduce the production search
exactly, and Gate A is the test that it does.

Its own decomposition (`decompose_b`) is written here too: Gate C forbids the
study from importing `certificate.decompose`/`repeat_mass` for any non-P0
partition, because both call the production `category_of`.
"""
from __future__ import annotations

import heapq
from typing import Callable, Sequence

from stealthpath.graph import AttackGraph
from stealthpath.planners.base import Path
from stealthpath.risk import weight_of


def representatives(graph: AttackGraph, allowed, cat_of) -> dict[str, int]:
    reps: dict[str, int] = {}
    for i, e in enumerate(graph.edges):
        if e.rel_type not in allowed:
            continue
        c = cat_of(e.rel_type)
        if c not in reps:
            reps[c] = i
    return reps


def partition_cost_fn(table, k: float, cat_of) -> Callable:
    """`history_cost_fn` with `category_of` replaced by `cat_of`. Same form."""
    def cost(graph: AttackGraph, edge_index: int, path_so_far: Sequence[int]) -> float:
        edge = graph.edges[edge_index]
        base = weight_of(edge.rel_type, table)
        seen = {cat_of(graph.edges[i].rel_type) for i in path_so_far}
        return base * k if cat_of(edge.rel_type) in seen else base
    return cost


def search_b(graph: AttackGraph, sources, targets, table, k: float, cat_of,
             allowed, max_hops: int = 20) -> Path | None:
    allowed = set(allowed)
    target_set = set(targets)
    if not target_set or not sources:
        return None
    cost = partition_cost_fn(table, k, cat_of)
    reps = representatives(graph, allowed, cat_of)

    def synth(cats):
        return tuple(reps[c] for c in sorted(cats) if c in reps)

    counter = 0
    heap = []
    front: dict = {}
    prev: dict = {}

    def dominated(key, g, h):
        return any(g2 <= g and h2 <= h for (g2, h2) in front.get(key, ()))

    def admit(key, g, h):
        lst = front.setdefault(key, [])
        lst[:] = [(g2, h2) for (g2, h2) in lst if not (g <= g2 and h <= h2)]
        lst.append((g, h))

    empty: frozenset = frozenset()
    for s in sorted(set(sources)):
        key = (s, empty)
        if not dominated(key, 0.0, 0):
            admit(key, 0.0, 0)
            heapq.heappush(heap, (0.0, counter, s, empty, 0))
            counter += 1

    while heap:
        total, _, node, cats, h = heapq.heappop(heap)
        key = (node, cats)
        if (total, h) not in front.get(key, ()):
            continue
        if node in target_set and h > 0:
            return _reconstruct((node, cats, h), prev, total)
        if h >= max_hops:
            continue
        history = synth(cats)
        for ei in graph.out_edge_indices(node):
            edge = graph.edges[ei]
            if edge.rel_type not in allowed:
                continue
            step = cost(graph, ei, history)
            ncats = cats | {cat_of(edge.rel_type)}
            nkey = (edge.target, ncats)
            ng, nh = total + step, h + 1
            if nh > max_hops:
                continue
            if not dominated(nkey, ng, nh):
                admit(nkey, ng, nh)
                prev[(edge.target, ncats, nh)] = ((node, cats, h), ei)
                heapq.heappush(heap, (ng, counter, edge.target, ncats, nh))
                counter += 1
    return None


def _reconstruct(state, prev, total) -> Path:
    nodes, edges, cur = [state[0]], [], state
    while cur in prev:
        parent, ei = prev[cur]
        edges.append(ei)
        nodes.append(parent[0])
        cur = parent
    nodes.reverse()
    edges.reverse()
    return Path(nodes=tuple(nodes), edges=tuple(edges), cost=total,
                planner="robustness-study-b")


def decompose_b(graph: AttackGraph, edges, table, cat_of) -> tuple[float, float]:
    """(B, R_Pi): summed in route order, like `certificate.decompose`."""
    b = sum(weight_of(graph.edges[ei].rel_type, table) for ei in edges)
    seen, r = set(), 0.0
    for ei in edges:
        t = graph.edges[ei].rel_type
        c = cat_of(t)
        if c in seen:
            r += weight_of(t, table)
        seen.add(c)
    return b, r
