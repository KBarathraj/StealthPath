"""Instrumented transcriptions of S1, S3 and S4 (clarification v1 §6, §10.3).

Each function is a line-for-line copy of its original with counters added, and
nothing else. Production code is not edited. The originals are:

- S1 `stealthpath.planners.exact_history.exact_history_search`
- S3 `tools.robustness.reference.reference_search`
- S4 `tools.robustness.p1_probe.layered_reference`

`identity_*` checks are run on every C0/C1 case: an instrumented copy that
returns a different route or cost from its original halts the benchmark, because
its counters would then describe a different algorithm.

Counters, with the same meaning for every label-based solver:
  generated  labels admitted to the front (pushed / enqueued)
  popped     queue removals, stale ones included
  stale      removals skipped because the label was dominated after admission
  expanded   removals whose out-edges were scanned (the "states expanded" metric)
  kept       labels on all fronts when the search returns
  max_queue  largest queue length observed
S4 has layers, not a queue: `expanded` counts layer states whose out-edges were
scanned, `generated` counts relaxations, `kept` counts layer states built.
"""
from __future__ import annotations

import heapq
from collections import deque
from typing import Iterable, Sequence

from stealthpath.ad_schema import DEFAULT_TRAVERSAL_SET, category_of
from stealthpath.planners.base import Path
from stealthpath.planners.exact_history import category_representatives
from stealthpath.risk import weight_of

EPS = 1e-12                      # reference.py's own tolerance, transcribed


def _stats() -> dict:
    return {"generated": 0, "popped": 0, "stale": 0, "expanded": 0,
            "kept": 0, "max_queue": 0}


# --------------------------------------------------------------------------- #
# S1                                                                          #
# --------------------------------------------------------------------------- #
def s1_instrumented(graph, sources: Sequence[int], targets: Sequence[int], cost,
                    allowed_rel_types: Iterable[str] | None = None,
                    max_hops: int = 20):
    st = _stats()
    allowed = set(DEFAULT_TRAVERSAL_SET if allowed_rel_types is None
                  else allowed_rel_types)
    target_set = set(targets)
    if not target_set or not sources:
        return None, st
    reps = category_representatives(graph, allowed)

    def synth(cats):
        return tuple(reps[c] for c in sorted(cats) if c in reps)

    counter = 0
    heap: list = []
    front: dict = {}
    prev: dict = {}

    def dominated(key, g, h):
        return any(g2 <= g and h2 <= h for (g2, h2) in front.get(key, ()))

    def admit(key, g, h):
        lst = front.setdefault(key, [])
        lst[:] = [(g2, h2) for (g2, h2) in lst if not (g <= g2 and h <= h2)]
        lst.append((g, h))

    def done(result):
        st["kept"] = sum(len(v) for v in front.values())
        return result, st

    empty: frozenset = frozenset()
    for s in sorted(set(sources)):
        key = (s, empty)
        if not dominated(key, 0.0, 0):
            admit(key, 0.0, 0)
            heapq.heappush(heap, (0.0, counter, s, empty, 0))
            counter += 1
            st["generated"] += 1
    st["max_queue"] = len(heap)

    while heap:
        total, _, node, cats, h = heapq.heappop(heap)
        st["popped"] += 1
        key = (node, cats)
        if (total, h) not in front.get(key, ()):
            st["stale"] += 1
            continue
        if node in target_set and h > 0:
            return done(_reconstruct((node, cats, h), prev, total, "exact-history"))
        if h >= max_hops:
            continue
        st["expanded"] += 1
        history = synth(cats)
        for ei in graph.out_edge_indices(node):
            edge = graph.edges[ei]
            if edge.rel_type not in allowed:
                continue
            step = cost(graph, ei, history)
            ncats = cats | {category_of(edge.rel_type)}
            nkey = (edge.target, ncats)
            ng, nh = total + step, h + 1
            if nh > max_hops:
                continue
            if not dominated(nkey, ng, nh):
                admit(nkey, ng, nh)
                prev[(edge.target, ncats, nh)] = ((node, cats, h), ei)
                heapq.heappush(heap, (ng, counter, edge.target, ncats, nh))
                counter += 1
                st["generated"] += 1
        if len(heap) > st["max_queue"]:
            st["max_queue"] = len(heap)
    return done(None)


def _reconstruct(state, prev, total, planner) -> Path:
    nodes, edges, cur = [state[0]], [], state
    while cur in prev:
        parent, ei = prev[cur]
        edges.append(ei)
        nodes.append(parent[0])
        cur = parent
    nodes.reverse()
    edges.reverse()
    return Path(nodes=tuple(nodes), edges=tuple(edges), cost=total, planner=planner)


# --------------------------------------------------------------------------- #
# S3                                                                          #
# --------------------------------------------------------------------------- #
def s3_instrumented(graph, sources, targets, table, k, cat_of, allowed,
                    max_hops=20):
    """Returns ((cost, edges, hops) | None, stats)."""
    st = _stats()
    allowed = set(allowed)
    tset = set(targets)
    wcache: dict = {}
    ccache: dict = {}
    front: dict = {}
    info: list = []

    def add(key, g, h, parent, ei):
        ids = front.setdefault(key, [])
        for lid in ids:
            if info[lid][0] <= g + EPS and info[lid][1] <= h:
                return -1
        ids[:] = [lid for lid in ids
                  if not (g <= info[lid][0] + EPS and h <= info[lid][1])]
        info.append((g, h, parent, ei))
        ids.append(len(info) - 1)
        return len(info) - 1

    q = deque()
    for s in sorted(set(sources)):
        lid = add((s, frozenset()), 0.0, 0, None, -1)
        if lid >= 0:
            q.append((lid, (s, frozenset())))
            st["generated"] += 1
    st["max_queue"] = len(q)
    while q:
        lid, key = q.popleft()
        st["popped"] += 1
        if lid not in front[key]:
            st["stale"] += 1
            continue
        g, h, _, _ = info[lid]
        if h >= max_hops:
            continue
        st["expanded"] += 1
        node, cats = key
        for ei in graph.out_edge_indices(node):
            e = graph.edges[ei]
            t = e.rel_type
            if t not in allowed:
                continue
            if t not in wcache:
                wcache[t] = weight_of(t, table)
                ccache[t] = cat_of(t)
            c = ccache[t]
            step = wcache[t] * k if c in cats else wcache[t]
            nkey = (e.target, cats | {c})
            nlid = add(nkey, g + step, h + 1, lid, ei)
            if nlid >= 0:
                q.append((nlid, nkey))
                st["generated"] += 1
        if len(q) > st["max_queue"]:
            st["max_queue"] = len(q)

    st["kept"] = sum(len(v) for v in front.values())
    best = None
    for key, ids in front.items():
        if key[0] not in tset:
            continue
        for lid in ids:
            g, h, _, _ = info[lid]
            if h == 0:
                continue
            cand = (g, h, lid)
            if best is None or g < best[0] - EPS or \
                    (abs(g - best[0]) <= EPS and (h, lid) < (best[1], best[2])):
                best = cand
    if best is None:
        return None, st
    edges, lid = [], best[2]
    while info[lid][2] is not None:
        edges.append(info[lid][3])
        lid = info[lid][2]
    edges.reverse()
    return (best[0], tuple(edges), best[1]), st


# --------------------------------------------------------------------------- #
# S4                                                                          #
# --------------------------------------------------------------------------- #
def s4_instrumented(graph, source, targets, table, k, cat_of, allowed,
                    max_hops=20):
    """Returns ((cost, hops, edges) | None, stats)."""
    st = _stats()
    allowed = set(allowed)
    tset = set(targets)
    w, c = {}, {}
    layer = {(source, frozenset()): (0.0, None, -1)}
    layers = [layer]
    best = None
    states = 1
    for h in range(1, max_hops + 1):
        nxt: dict = {}
        for key, (g, _, _) in layer.items():
            st["expanded"] += 1
            node, cats = key
            for ei in graph.out_edge_indices(node):
                e = graph.edges[ei]
                t = e.rel_type
                if t not in allowed:
                    continue
                if t not in w:
                    w[t] = weight_of(t, table)
                    c[t] = cat_of(t)
                cat = c[t]
                ng = g + (w[t] * k if cat in cats else w[t])
                nk = (e.target, cats | {cat})
                st["generated"] += 1
                cur = nxt.get(nk)
                if cur is None or ng < cur[0]:
                    nxt[nk] = (ng, key, ei)
        if not nxt:
            break
        layers.append(nxt)
        states += len(nxt)
        st["max_queue"] = max(st["max_queue"], len(nxt))
        for nk, (g, _, _) in nxt.items():
            if nk[0] in tset and (best is None or g < best[0]):
                best = (g, h, nk)
        layer = nxt
    st["kept"] = states
    if best is None:
        return None, st
    g, h, key = best
    edges = []
    for hh in range(h, 0, -1):
        _, pk, ei = layers[hh][key]
        edges.append(ei)
        key = pk
    edges.reverse()
    return (g, h, tuple(edges)), st
