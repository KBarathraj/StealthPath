"""Count co-optimal static (k = 1) routes for every census pair — a pre-flight
diagnostic required by robustness amendment v1.1 (17C), not a robustness run.

Why it is needed. The robustness protocol anchors every scenario's k = 1 route
to the one the production search returns. Where several routes tie for the
k = 1 optimum, that anchor is a tie-break choice, and route-identity comparisons
are conditional on it. This script measures how often that happens, under the
PRODUCTION weights and partition only. No alternative weight table or partition
is evaluated, no k > 1 cost is computed, and no switch is classified.

Method — deliberately different from both existing searches. At k = 1 the cost
is static, so the history term vanishes and all optimal routes can be counted
exactly by a layered backward dynamic program over (node, hops-remaining),
hop cap 20, with weights scaled by 10 to integers so that ties are exact rather
than floating-point coincidences. Route identity is the census's: the
relationship-type sequence.

Principals are resolved by (name, kind == "User"), asserting exactly one match.
Resolving by name alone would also pick up two CertTemplate nodes that share
`ADMINISTRATOR@…` names (17D §3).

    python tools/count_baseline_cooptimal.py --workers 12
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import multiprocessing as mp
import platform
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from stealthpath.ad_schema import (  # noqa: E402
    DEFAULT_TRAVERSAL_SET, GPO_EXPANSION_EDGES, category_of,
)
from stealthpath.graph import AttackGraph, Edge  # noqa: E402
from stealthpath.risk import weight_of  # noqa: E402

BASE = ROOT / "data" / "goad_graph.json"
BASE_SHA = "3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2"
PAIRS = ROOT / "results" / "conference_2026" / "census_pairs.csv.gz"
PAIRS_SHA = "81bea09b577d8ed1dd4ef8088b085ea8976502edc407490d571d8f112d3bdd10"
SUMMARY = ROOT / "results" / "conference_2026" / "census_summary.json"
OUT_DIR = ROOT / "results" / "conference_2026" / "baseline_ties"
ALLOWED = set(DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES)
MAX_HOPS = 20
INF = np.int64(1 << 50)
SEQ_CAP = 16          # distinct type sequences retained per state

_W: dict = {}


def sha256_of(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def resolve_users(view, names):
    out = {}
    for nm in names:
        hits = [i for i, n in enumerate(view.nodes)
                if n.name == nm and n.kind == "User"]
        assert len(hits) == 1, f"{nm}: {len(hits)} User nodes"
        out[nm] = hits[0]
    return out


def _init():
    view = AttackGraph.load(BASE).with_gpo_expansion()
    names = json.loads(SUMMARY.read_text())["frame"]["entry_names"]
    _W["view"] = view
    _W["users"] = resolve_users(view, names)
    _W["targets"] = sorted(view.tier0_targets())
    idx = [i for i, e in enumerate(view.edges) if e.rel_type in ALLOWED]
    _W["eidx"] = np.array(idx, dtype=np.int64)
    _W["src"] = np.array([view.edges[i].source for i in idx], dtype=np.int64)
    _W["tgt"] = np.array([view.edges[i].target for i in idx], dtype=np.int64)
    _W["n"] = len(view.nodes)


def w10(rel):
    return int(round(weight_of(rel) * 10))


def repeat_mass10(seq):
    seen, r = set(), 0
    for t in seq:
        c = category_of(t)
        if c in seen:
            r += w10(t)
        seen.add(c)
    return r


def analyse(view, types, users, entries):
    """types: rel_type per allowed edge (perturbed). Returns per-entry stats."""
    src, tgt, n = _W["src"], _W["tgt"], _W["n"]
    w = np.array([w10(t) for t in types], dtype=np.int64)
    e = np.full((MAX_HOPS + 1, n), INF, dtype=np.int64)
    e[0, _W["targets"]] = 0
    for j in range(1, MAX_HOPS + 1):
        prev = e[j - 1][tgt]
        cand = np.where(prev < INF, prev + w, INF)
        np.minimum.at(e[j], src, cand)
    # tight-edge adjacency per node, by layer, built lazily
    out_by_node: dict[int, list[int]] = {}
    for k, s in enumerate(src.tolist()):
        out_by_node.setdefault(s, []).append(k)

    res = {}
    for nm in entries:
        s = users[nm]
        col = e[1:, s]
        cstar = int(col.min())
        if cstar >= INF:
            res[nm] = {"feasible": False}
            continue
        memo_seq: dict = {}
        memo_cnt: dict = {}

        def walk(v, j):
            key = (v, j)
            if key in memo_seq:
                return memo_seq[key], memo_cnt[key]
            if j == 0:
                ans = ({()}, 1) if e[0, v] == 0 else (set(), 0)
                memo_seq[key], memo_cnt[key] = ans
                return ans
            seqs, cnt = set(), 0
            target_val = e[j, v]
            for k in out_by_node.get(v, ()):
                u = int(tgt[k])
                if e[j - 1, u] < INF and w[k] + e[j - 1, u] == target_val:
                    sub, c = walk(u, j - 1)
                    if c:
                        cnt += c
                        for q in sub:
                            if len(seqs) >= SEQ_CAP:
                                break
                            seqs.add((types[k],) + q)
            memo_seq[key], memo_cnt[key] = seqs, cnt
            return seqs, cnt

        all_seqs, paths, capped = set(), 0, False
        for j in range(1, MAX_HOPS + 1):
            if e[j, s] == cstar:
                sq, c = walk(s, j)
                paths += c
                for q in sq:
                    if len(all_seqs) >= SEQ_CAP:
                        capped = True
                        break
                    all_seqs.add(q)
        rvals = sorted({repeat_mass10(q) for q in all_seqs})
        hops = sorted({len(q) for q in all_seqs})
        res[nm] = {"feasible": True, "cstar10": cstar, "edge_paths": paths,
                   "type_seqs": len(all_seqs), "capped": capped,
                   "r_values10": rvals, "hop_counts": hops}
    return res


def _chunk(job):
    view = _W["view"]
    base_types = [view.edges[i].rel_type for i in _W["eidx"].tolist()]
    pos = {ei: k for k, ei in enumerate(_W["eidx"].tolist())}
    out = []
    for cid, ei, new_type, entries in job:
        types = list(base_types)
        if ei is not None:
            types[pos[ei]] = new_type
        out.append((cid, analyse(view, types, _W["users"], entries)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--chunk", type=int, default=40)
    args = ap.parse_args()
    t0 = time.time()
    assert sha256_of(BASE) == BASE_SHA
    assert sha256_of(PAIRS) == PAIRS_SHA
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    stored = {}
    cfg = {}
    with gzip.open(PAIRS, "rt", newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            cid = int(r["config_id"])
            cfg.setdefault(cid, (int(r["edge_index"]), r["new_type"], []))[2].append(r["entry"])
            stored[(cid, r["entry"])] = (int(round(float(r["k1_cost"]) * 10)),
                                         r["genuine_switch"] == "1")
    jobs = [(None, None, None, json.loads(SUMMARY.read_text())["frame"]["entry_names"])]
    jobs += [(cid, ei, nt, ents) for cid, (ei, nt, ents) in sorted(cfg.items())]
    chunks = [jobs[i:i + args.chunk] for i in range(0, len(jobs), args.chunk)]

    tally = {"pairs": 0, "cost_mismatch": 0, "infeasible": 0,
             "unique_edge_path": 0, "multi_edge_one_type_seq": 0,
             "multi_type_seq": 0, "multi_type_seq_distinct_R": 0,
             "multi_type_seq_among_switches": 0, "capped": 0}
    baseline = None
    tie_rows = []
    with mp.Pool(args.workers, initializer=_init) as pool:
        for out in pool.imap(_chunk, chunks):
            for cid, res in out:
                if cid is None:
                    baseline = res
                    continue
                for nm, d in res.items():
                    tally["pairs"] += 1
                    if not d["feasible"]:
                        tally["infeasible"] += 1
                        continue
                    sk, is_sw = stored[(cid, nm)]
                    if d["cstar10"] != sk:
                        tally["cost_mismatch"] += 1
                    tally["capped"] += int(d["capped"])
                    if d["type_seqs"] >= 2:
                        tally["multi_type_seq"] += 1
                        tally["multi_type_seq_distinct_R"] += int(len(d["r_values10"]) >= 2)
                        tally["multi_type_seq_among_switches"] += int(is_sw)
                        tie_rows.append({"config_id": cid, "entry": nm, **d})
                    elif d["edge_paths"] >= 2:
                        tally["multi_edge_one_type_seq"] += 1
                    else:
                        tally["unique_edge_path"] += 1

    with gzip.open(OUT_DIR / "cooptimal_type_sequence_pairs.jsonl.gz", "wt",
                   encoding="utf-8") as fh:
        for r in tie_rows:
            fh.write(json.dumps(r, sort_keys=True) + "\n")
    summary = {
        "diagnostic": "co-optimal static (k=1) routes, production weights and "
                      "partition; pre-flight for robustness amendment v1.1",
        "not_a_robustness_run": True,
        "generator_sha256": sha256_of(Path(__file__)),
        "base_graph_sha256": BASE_SHA, "census_pairs_sha256": PAIRS_SHA,
        "principal_resolution": "(name, kind == 'User'), exactly one match asserted",
        "tally": tally,
        "unperturbed_baseline_24": baseline,
        "runtime_seconds": round(time.time() - t0, 1),
        "environment": {"python": platform.python_version(),
                        "platform": platform.platform()},
    }
    (OUT_DIR / "cooptimal_summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items()
                      if k != "unperturbed_baseline_24"}, indent=2))
    print("BASELINE 24:")
    for nm, d in baseline.items():
        print(f"  {nm:46} C*={d['cstar10']/10:<6} edge_paths={d['edge_paths']:<4} "
              f"type_seqs={d['type_seqs']} R={[r/10 for r in d['r_values10']]} hops={d['hop_counts']}")


if __name__ == "__main__":
    mp.freeze_support()
    main()
