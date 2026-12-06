"""Exact repeat-mass extrema over every co-optimal k = 1 route, and the tie
sensitivity bounds they imply -- the algorithm fixed by clarification v1.2
(17E §3), run here on the PRODUCTION weights and partition only.

This is a pre-execution check, not a robustness scenario. It evaluates no
alternative weight table or partition and computes no k > 1 cost: the k = K
optimum is read from the stored census, which is legitimate because C*_K does
not depend on the anchor.

Why a new script rather than the pre-flight's enumeration. The pre-flight
(`count_baseline_cooptimal.py`) retains at most 16 type sequences per state.
It never hit that cap under production weights, but a scenario such as A4a
(flat weights) can create far larger tie sets, and a capped enumeration would
then report a bound that is not one. Here R_min and R_max are computed by
dynamic programming over (node, hops-remaining, category-mask) restricted to
k = 1-tight edges, which is exact for any tie-set size and enumerates nothing.

    python tools/tie_bounds_exact.py --workers 12
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(10000)

from stealthpath.ad_schema import (  # noqa: E402
    DEFAULT_TRAVERSAL_SET, GPO_EXPANSION_EDGES, category_of,
)
from stealthpath.graph import AttackGraph  # noqa: E402
from stealthpath.risk import weight_of  # noqa: E402

BASE = ROOT / "data" / "goad_graph.json"
BASE_SHA = "3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2"
PAIRS = ROOT / "results" / "conference_2026" / "census_pairs.csv.gz"
PAIRS_SHA = "81bea09b577d8ed1dd4ef8088b085ea8976502edc407490d571d8f112d3bdd10"
SUMMARY = ROOT / "results" / "conference_2026" / "census_summary.json"
PREFLIGHT = (ROOT / "results" / "conference_2026" / "baseline_ties"
             / "cooptimal_type_sequence_pairs.jsonl.gz")
OUT_DIR = ROOT / "results" / "conference_2026" / "baseline_ties"
ALLOWED = set(DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES)
MAX_HOPS = 20          # = exact_history_search's default, used by the census
INF = np.int64(1 << 50)
K = 2.0
EPS = 1e-9

_W: dict = {}


def sha256_of(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _init():
    view = AttackGraph.load(BASE).with_gpo_expansion()
    names = json.loads(SUMMARY.read_text())["frame"]["entry_names"]
    users = {}
    for nm in names:
        hits = [i for i, n in enumerate(view.nodes)
                if n.name == nm and n.kind == "User"]
        assert len(hits) == 1, nm
        users[nm] = hits[0]
    idx = [i for i, e in enumerate(view.edges) if e.rel_type in ALLOWED]
    cats = sorted({category_of(view.edges[i].rel_type) for i in idx}
                  | {category_of(t) for t in ALLOWED})
    _W.update(view=view, users=users, eidx=idx,
              targets=sorted(view.tier0_targets()),
              src=np.array([view.edges[i].source for i in idx], dtype=np.int64),
              tgt=np.array([view.edges[i].target for i in idx], dtype=np.int64),
              n=len(view.nodes), cbit={c: 1 << j for j, c in enumerate(cats)})
    out = {}
    for k, s in enumerate(_W["src"].tolist()):
        out.setdefault(s, []).append(k)
    _W["out"] = out


def w10(t):
    return int(round(weight_of(t) * 10))


def r_extrema(types, entries):
    src, tgt, n, out, cbit = _W["src"], _W["tgt"], _W["n"], _W["out"], _W["cbit"]
    w = np.array([w10(t) for t in types], dtype=np.int64)
    bits = [cbit[category_of(t)] for t in types]
    e = np.full((MAX_HOPS + 1, n), INF, dtype=np.int64)
    e[0, _W["targets"]] = 0
    for j in range(1, MAX_HOPS + 1):
        prev = e[j - 1][tgt]
        np.minimum.at(e[j], src, np.where(prev < INF, prev + w, INF))

    memo: dict = {}

    def f(v, j, mask):
        """(R_min, R_max) over tight suffixes from v with j hops left, given
        the categories already used. None if no tight suffix exists."""
        key = (v, j, mask)
        if key in memo:
            return memo[key]
        if j == 0:
            ans = (0, 0) if e[0, v] == 0 else None
        else:
            lo = hi = None
            tv = e[j, v]
            for k in out.get(v, ()):
                u = int(tgt[k])
                if e[j - 1, u] >= INF or w[k] + e[j - 1, u] != tv:
                    continue
                sub = f(u, j - 1, mask | bits[k])
                if sub is None:
                    continue
                add = int(w[k]) if mask & bits[k] else 0
                a, b = sub[0] + add, sub[1] + add
                lo = a if lo is None else min(lo, a)
                hi = b if hi is None else max(hi, b)
            ans = None if lo is None else (lo, hi)
        memo[key] = ans
        return ans

    res = {}
    for nm in entries:
        s = _W["users"][nm]
        cstar = int(e[1:, s].min())
        if cstar >= INF:
            res[nm] = None
            continue
        lo = hi = None
        for j in range(1, MAX_HOPS + 1):
            if e[j, s] == cstar:
                r = f(s, j, 0)
                if r is not None:
                    lo = r[0] if lo is None else min(lo, r[0])
                    hi = r[1] if hi is None else max(hi, r[1])
        res[nm] = (cstar, lo, hi)
    return res


def _chunk(job):
    view = _W["view"]
    base = [view.edges[i].rel_type for i in _W["eidx"]]
    pos = {ei: k for k, ei in enumerate(_W["eidx"])}
    outl = []
    for cid, ei, nt, ents in job:
        types = list(base)
        types[pos[ei]] = nt
        outl.append((cid, r_extrema(types, ents)))
    return outl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--chunk", type=int, default=40)
    a = ap.parse_args()
    t0 = time.time()
    assert sha256_of(BASE) == BASE_SHA and sha256_of(PAIRS) == PAIRS_SHA

    rows, cfg = {}, {}
    with gzip.open(PAIRS, "rt", newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            cid = int(r["config_id"])
            cfg.setdefault(cid, (int(r["edge_index"]), r["new_type"], []))[2].append(r["entry"])
            rows[(cid, r["entry"])] = r
    pre = {}
    with gzip.open(PREFLIGHT, "rt", encoding="utf-8") as fh:
        for line in fh:
            d = json.loads(line)
            pre[(d["config_id"], d["entry"])] = d["r_values10"]

    jobs = [(cid, ei, nt, ents) for cid, (ei, nt, ents) in sorted(cfg.items())]
    chunks = [jobs[i:i + a.chunk] for i in range(0, len(jobs), a.chunk)]
    t = dict(pairs=0, cost_mismatch=0, anchor_outside_extrema=0,
             preflight_extrema_mismatch=0, stored_switch_recompute_mismatch=0,
             tie_pairs_multi_seq=len(pre), pairs_distinct_R=0,
             production_switches=0, min_anchor_switches=0,
             max_anchor_switches=0, disappear_under_alternative=0,
             additional_under_alternative=0, anchor_sensitive=0)
    sens = []
    with mp.Pool(a.workers, initializer=_init) as pool:
        for outl in pool.imap(_chunk, chunks):
            for cid, res in outl:
                for nm, d in res.items():
                    r = rows[(cid, nm)]
                    t["pairs"] += 1
                    cstar, lo, hi = d
                    c1 = round(float(r["k1_cost"]) * 10)
                    if cstar != c1:
                        t["cost_mismatch"] += 1
                    rp = round(float(r["R1"]) * 10)
                    if not lo <= rp <= hi:
                        t["anchor_outside_extrema"] += 1
                    if (cid, nm) in pre:
                        pv = pre[(cid, nm)]
                        if (min(pv), max(pv)) != (lo, hi):
                            t["preflight_extrema_mismatch"] += 1
                    elif lo != hi:
                        t["preflight_extrema_mismatch"] += 1
                    t["pairs_distinct_R"] += int(lo != hi)
                    ck = float(r["kK_cost"])
                    sw = lambda R10: ck < (c1 + (K - 1) * R10) / 10 - EPS  # noqa
                    prod, smin, smax = sw(rp), sw(lo), sw(hi)
                    if prod != (r["genuine_switch"] == "1"):
                        t["stored_switch_recompute_mismatch"] += 1
                    stored = r["genuine_switch"] == "1"
                    t["production_switches"] += stored
                    t["min_anchor_switches"] += smin
                    t["max_anchor_switches"] += smax
                    t["disappear_under_alternative"] += stored and not smin
                    t["additional_under_alternative"] += (not stored) and smax
                    if smin != smax:
                        t["anchor_sensitive"] += 1
                        sens.append(dict(config_id=cid, entry=nm,
                                         old_type=r["old_type"], new_type=r["new_type"],
                                         k1_cost=r["k1_cost"], kK_cost=r["kK_cost"],
                                         R_anchor=rp / 10, R_min=lo / 10, R_max=hi / 10,
                                         k_star=r["k_star"], stored_switch=stored,
                                         min_anchor_switch=smin, max_anchor_switch=smax))
    out = dict(check="exact co-optimal k=1 repeat-mass extrema and tie bounds; "
                     "production weights and partition; pre-execution check for "
                     "clarification v1.2 (17E), not a robustness run",
               not_a_robustness_run=True, K=K, eps=EPS, max_hops=MAX_HOPS,
               generator_sha256=sha256_of(Path(__file__)),
               base_graph_sha256=BASE_SHA, census_pairs_sha256=PAIRS_SHA,
               preflight_pairs_sha256=sha256_of(PREFLIGHT),
               tally=t, anchor_sensitive_pairs=sorted(sens, key=lambda x: x["config_id"]),
               runtime_seconds=round(time.time() - t0, 1))
    (OUT_DIR / "tie_bounds_exact.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    mp.freeze_support()
    main()
