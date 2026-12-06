"""Exact co-optimal k = 1 tie bounds (17E §2–3), for any table and partition.

Generalises `tools/tie_bounds_exact.py` (which is production-only and frozen by
digest in 17F) to take `T_S` and `Π_S`. The algorithm is the one 17E §3.3 fixes:

1. layered static distances e[j, v] in exact integers (weights × SCALE);
2. the tight DAG: edges with w + e[j-1, u] == e[j, v];
3. a DP over (v, j, category-mask) giving (R_min, R_max) — exact, no route is
   enumerated, so a flat-weight scenario's huge tie sets cannot truncate it.

Field 4 (pairs with >= 2 distinct co-optimal type sequences) needs a yes/no,
not a count: each tight state keeps at most TWO distinct suffix sequences.
If a state truly has >= 2, at least two survive to its parent, so the yes/no is
exact without any cap ever binding on the answer.
"""
from __future__ import annotations

import numpy as np

from stealthpath.risk import weight_of

SCALE = 10 ** 6              # scenario values have at most 6 decimals
INF = np.int64(1 << 62)


def int_weight(rel, table) -> int:
    w = weight_of(rel, table)
    x = round(w * SCALE)
    if abs(w * SCALE - x) > 1e-6:
        raise ValueError(f"{rel}: weight {w} not exact at scale {SCALE}")
    return int(x)


class TieStructure:
    """Per-graph-structure arrays (shared across configurations: a perturbation
    retypes an edge, it never moves one)."""

    def __init__(self, view, allowed, targets, max_hops):
        idx = [i for i, e in enumerate(view.edges) if e.rel_type in allowed]
        self.eidx = idx
        self.pos = {ei: k for k, ei in enumerate(idx)}
        self.src = np.array([view.edges[i].source for i in idx], dtype=np.int64)
        self.tgt = np.array([view.edges[i].target for i in idx], dtype=np.int64)
        self.n = len(view.nodes)
        self.targets = sorted(targets)
        self.H = max_hops
        self.out: dict[int, list[int]] = {}
        for k, s in enumerate(self.src.tolist()):
            self.out.setdefault(s, []).append(k)
        self.allowed = allowed


def tie_bounds(ts: TieStructure, types: list, table, cat_of, sources: list) -> dict:
    """{source: (cstar_int, R_min_int, R_max_int, multi_seq)} or None if infeasible.

    `types`: rel_type per allowed edge, in `ts.eidx` order (perturbed)."""
    w = np.array([int_weight(t, table) for t in types], dtype=np.int64)
    cats = sorted({cat_of(t) for t in ts.allowed})
    bit = {c: 1 << j for j, c in enumerate(cats)}
    bits = [bit[cat_of(t)] for t in types]
    H, tgt, out = ts.H, ts.tgt, ts.out
    e = np.full((H + 1, ts.n), INF, dtype=np.int64)
    e[0, ts.targets] = 0
    for j in range(1, H + 1):
        prev = e[j - 1][tgt]
        np.minimum.at(e[j], ts.src, np.where(prev < INF, prev + w, INF))

    def tight(v, j):
        tv = e[j, v]
        for k in out.get(v, ()):
            u = int(tgt[k])
            if e[j - 1, u] < INF and w[k] + e[j - 1, u] == tv:
                yield k, u

    rmemo: dict = {}

    def rr(v, j, mask):
        key = (v, j, mask)
        if key in rmemo:
            return rmemo[key]
        if j == 0:
            ans = (0, 0) if e[0, v] == 0 else None
        else:
            lo = hi = None
            for k, u in tight(v, j):
                sub = rr(u, j - 1, mask | bits[k])
                if sub is None:
                    continue
                add = int(w[k]) if mask & bits[k] else 0
                a, b = sub[0] + add, sub[1] + add
                lo = a if lo is None else min(lo, a)
                hi = b if hi is None else max(hi, b)
            ans = None if lo is None else (lo, hi)
        rmemo[key] = ans
        return ans

    smemo: dict = {}

    def seqs(v, j):
        key = (v, j)
        if key in smemo:
            return smemo[key]
        if j == 0:
            ans = {()} if e[0, v] == 0 else set()
        else:
            ans = set()
            for k, u in tight(v, j):
                for q in seqs(u, j - 1):
                    ans.add((types[k],) + q)
                    if len(ans) >= 2:
                        break
                if len(ans) >= 2:
                    break
        smemo[key] = ans
        return ans

    res = {}
    for s in sources:
        col = e[1:, s]
        cstar = int(col.min())
        if cstar >= INF:
            res[s] = None
            continue
        lo = hi = None
        allseq: set = set()
        for j in range(1, H + 1):
            if e[j, s] != cstar:
                continue
            r = rr(s, j, 0)
            if r is not None:
                lo = r[0] if lo is None else min(lo, r[0])
                hi = r[1] if hi is None else max(hi, r[1])
            if len(allseq) < 2:
                for q in seqs(s, j):
                    allseq.add(q)
                    if len(allseq) >= 2:
                        break
        res[s] = (cstar, lo, hi, len(allseq) >= 2)
    return res


def anchor_switch(c1: float, cK: float, R: float, K: float, tol: float) -> bool:
    """17E §3.1 switch test for an anchor with repeat mass R (C*_1 shared)."""
    return cK < c1 + (K - 1.0) * R - tol
