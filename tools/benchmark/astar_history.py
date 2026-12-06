"""S2: A* over the augmented state (node, category-set), exact under the hop cap.

Same problem as S1 (`exact_history_search`): same state space, same Pareto
`(cost, hops)` dominance per augmented state, same insertion-counter tie order,
same step cost `w * k` if the category was seen else `w`. The single difference
is the queue key, `f = g + h(node)` instead of `g`, with

    h(v) = d_s(v) = minimum *static* cost from v to any target,

one multi-source reverse Dijkstra over the walkable edges at the configuration's
static weights, no hop cap (clarification v1 §5):

- admissible: every step costs w or k*w with k >= 1, so any completion -- capped
  or not -- costs at least its static cost, which is at least d_s(v);
- consistent: step(e) >= w(e) >= d_s(u) - d_s(v) for every walkable u -> v;
- h(t) = 0 at every target, so the first target label popped (hops > 0) has
  f = g = the hop-capped optimum. Dominance never consults h (it is a function of
  the node only), so pruning is exactly S1's.

Nodes with h = inf cannot reach T: their labels are never pushed.

Kept pure on purpose: no hop-distance pruning, no hop-capped heuristic, no
bidirectional search. Each of those would be a different entrant.
"""
from __future__ import annotations

import heapq
import math

from stealthpath.planners.base import Path
from stealthpath.risk import weight_of

INF = math.inf


def static_heuristic(graph, targets, table, allowed) -> list[float]:
    """d_s(v) for every node: reverse multi-source Dijkstra, static weights."""
    allowed = set(allowed)
    n = len(graph.nodes)
    dist = [INF] * n
    heap = []
    for t in sorted(set(targets)):
        dist[t] = 0.0
        heap.append((0.0, t))
    heapq.heapify(heap)
    wcache: dict = {}
    while heap:
        d, v = heapq.heappop(heap)
        if d > dist[v]:
            continue
        for e in graph.in_edges(v):
            t = e.rel_type
            if t not in allowed:
                continue
            w = wcache.get(t)
            if w is None:
                w = wcache[t] = weight_of(t, table)
            nd = d + w
            if nd < dist[e.source]:
                dist[e.source] = nd
                heapq.heappush(heap, (nd, e.source))
    return dist


def astar_history(graph, sources, targets, table, k: float, cat_of, allowed,
                  max_hops: int = 20, h=None):
    """Returns (Path | None, stats). `h` may be passed precomputed (it is k- and
    source-independent); if None it is computed here."""
    st = {"generated": 0, "popped": 0, "stale": 0, "expanded": 0,
          "kept": 0, "max_queue": 0}
    allowed = set(allowed)
    target_set = set(targets)
    if not target_set or not sources:
        return None, st
    if h is None:
        h = static_heuristic(graph, target_set, table, allowed)

    wcache: dict = {}
    ccache: dict = {}
    counter = 0
    heap: list = []
    front: dict = {}
    prev: dict = {}

    def dominated(key, g, hp):
        return any(g2 <= g and h2 <= hp for (g2, h2) in front.get(key, ()))

    def admit(key, g, hp):
        lst = front.setdefault(key, [])
        lst[:] = [(g2, h2) for (g2, h2) in lst if not (g <= g2 and hp <= h2)]
        lst.append((g, hp))

    def done(result):
        st["kept"] = sum(len(v) for v in front.values())
        return result, st

    empty: frozenset = frozenset()
    for s in sorted(set(sources)):
        if h[s] == INF:
            continue
        key = (s, empty)
        if not dominated(key, 0.0, 0):
            admit(key, 0.0, 0)
            heapq.heappush(heap, (h[s], counter, 0.0, s, empty, 0))
            counter += 1
            st["generated"] += 1
    st["max_queue"] = len(heap)

    while heap:
        _, _, total, node, cats, hp = heapq.heappop(heap)
        st["popped"] += 1
        key = (node, cats)
        if (total, hp) not in front.get(key, ()):
            st["stale"] += 1
            continue
        if node in target_set and hp > 0:
            return done(_reconstruct((node, cats, hp), prev, total))
        if hp >= max_hops:
            continue
        st["expanded"] += 1
        for ei in graph.out_edge_indices(node):
            edge = graph.edges[ei]
            t = edge.rel_type
            if t not in allowed:
                continue
            hv = h[edge.target]
            if hv == INF:
                continue
            w = wcache.get(t)
            if w is None:
                w = wcache[t] = weight_of(t, table)
                ccache[t] = cat_of(t)
            c = ccache[t]
            step = w * k if c in cats else w
            ncats = cats | {c}
            nkey = (edge.target, ncats)
            ng, nh = total + step, hp + 1
            if nh > max_hops:
                continue
            if not dominated(nkey, ng, nh):
                admit(nkey, ng, nh)
                prev[(edge.target, ncats, nh)] = ((node, cats, hp), ei)
                heapq.heappush(heap, (ng + hv, counter, ng, edge.target, ncats, nh))
                counter += 1
                st["generated"] += 1
        if len(heap) > st["max_queue"]:
            st["max_queue"] = len(heap)
    return done(None)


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
                planner="astar-history")
