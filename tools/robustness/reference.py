"""Gate E independent reference: FIFO label-correcting search, partition- and
table-parameterised (protocol v1 §8, Gate E (iii)-(v)).

It verifies the Study B search (`search_b`, label-setting, a transcription of
production) and, under P0, the production search. It must therefore not share
their algorithm. What is independent and what is shared:

Independent of both searches
- **Queue discipline.** FIFO deque, no priority queue and no insertion counter.
  Labels are not settled in cost order; an improved label is re-expanded.
- **Termination.** Runs to queue exhaustion, never stops at the first target.
- **Optimum selection.** A final sweep over every target label, picking minimum
  cost; ties at equal cost are resolved by minimum hops, then by the lowest
  label id -- a rule unrelated to the searches' insertion counter.
- **Step cost.** Computed directly from the label's category set
  (`w*k if cat in cats else w`). It does not synthesise a representative-edge
  history and does not call `history_cost_fn` or `partition_cost_fn`.
- **Back-pointers.** Immutable integer label ids in an append-only list, so
  pruning a label can never invalidate a parent (the r3 regression).
- **Decomposition.** `decompose_types` works on a relationship-type sequence,
  so it can price a route reported by either harness without its edge indices.

Intentionally shared (the frozen semantics, not the algorithm)
- graph parsing and the expansion view (`AttackGraph`);
- the weight lookup `weight_of(rel, table)` and the scenario table itself;
- the partition `cat_of`;
- the cost model's form: first use of a category costs w, later uses w*k; the
  Pareto (cost, hops) dominance rule and the hop cap of 20, which define the
  hop-capped problem both must solve.
"""
from __future__ import annotations

from collections import deque

from stealthpath.risk import weight_of

EPS = 1e-12


class RefResult:
    __slots__ = ("cost", "edges", "hops", "min_hops")

    def __init__(self, cost, edges, hops, min_hops):
        self.cost, self.edges, self.hops, self.min_hops = cost, edges, hops, min_hops


def reference_search(graph, sources, targets, table, k, cat_of, allowed,
                     max_hops=20):
    """Optimal (cost, witness) under C_k with partition `cat_of`, or None.

    `min_hops` is the fewest hops over all target labels kept. A minimum-hop
    label is never dominated (domination needs <= hops), so this equals the true
    minimum hop count of any feasible route -- a k-independent quantity Gate E
    (ii) compares across the k grid."""
    allowed = set(allowed)
    tset = set(targets)
    wcache: dict = {}
    ccache: dict = {}
    front: dict = {}
    info: list = []                       # lid -> (g, h, parent_lid, edge)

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
    while q:
        lid, key = q.popleft()
        if lid not in front[key]:
            continue
        g, h, _, _ = info[lid]
        if h >= max_hops:
            continue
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

    best, min_h = None, None
    for key, ids in front.items():
        if key[0] not in tset:
            continue
        for lid in ids:
            g, h, _, _ = info[lid]
            if h == 0:
                continue
            min_h = h if min_h is None else min(min_h, h)
            cand = (g, h, lid)
            if best is None or g < best[0] - EPS or \
                    (abs(g - best[0]) <= EPS and (h, lid) < (best[1], best[2])):
                best = cand
    if best is None:
        return None
    edges, lid = [], best[2]
    while info[lid][2] is not None:
        edges.append(info[lid][3])
        lid = info[lid][2]
    edges.reverse()
    return RefResult(best[0], tuple(edges), best[1], min_h)


def decompose_types(types, table, cat_of):
    """(B, R_Pi) of a relationship-type sequence."""
    b, r, seen = 0.0, 0.0, set()
    for t in types:
        w = weight_of(t, table)
        b += w
        c = cat_of(t)
        if c in seen:
            r += w
        seen.add(c)
    return b, r
