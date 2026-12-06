"""P1_MEMORY_PROBE: exploratory resource measurement and a dominance/hop-cap
correctness check, run BEFORE the full Tier 1 batch. Not a registered result.

    python -m tools.robustness.p1_probe

Two phases, both on an outcome-blind sample of census configurations:

1. **Memory.** The real Tier 1 workload, `harness._config` under
   (Study B, table A0, partition P1), in a 12-worker pool. Rows are computed
   because that is the workload, then discarded: only a digest per
   configuration is kept (for determinism), never a switch flag or count.
   Peak RSS is read from the Windows process counters through ctypes
   (psutil is not installed and installing it was not authorised).

2. **Pareto / hop-cap check.** `search_b` (Pareto (cost, hops) dominance per
   (node, category-set), hop cap 20, stop at first target pop) is compared with
   `layered_reference`, which applies NO cross-hop dominance at all: it keeps,
   for every hop count h = 0..20 separately, the cheapest cost of every
   (node, category-set). Its optimum is the minimum over all h <= 20 of the
   target costs, so it cannot lose a route by a dominance decision -- the only
   pruning is "same state, same hop count, higher cost", which is exact because
   the future of a label depends only on (node, cats, h). If `search_b`'s
   dominance ever discarded a route that is optimal under the cap, the layered
   optimum would be strictly lower.

Shared with search_b (the problem definition): graph + expansion view, the
table, `cat_of` (P1), the cost form (w on first use of a category, w*k after),
the hop cap of 20 and the h > 0 target rule. Independent: the state space (no
dominance, explicit hop layer), the sweep order, the step cost (computed from
the category set, no synthesised history), the witness bookkeeping.
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import hashlib
import heapq
import json
import multiprocessing as mp
import os
import random
import sys
import threading
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from stealthpath.planners.exact_history import exact_history_search  # noqa: E402
from stealthpath.risk import history_cost_fn, weight_of  # noqa: E402

from tools.robustness import frame as F  # noqa: E402
from tools.robustness import harness as H  # noqa: E402
from tools.robustness import scenarios as S  # noqa: E402
from tools.robustness.reference import decompose_types  # noqa: E402
from tools.robustness.search_b import (  # noqa: E402
    partition_cost_fn, representatives, search_b)

OUT = F.RES / "robustness" / "P1_MEMORY_PROBE"
STUDY, SCENARIO, PARTITION = "B", "A0", "P1"
SEED = 20261201
PER_CELL = 2
N_DEEP = 8          # deepest baseline routes (census k1_hops sum)
N_ACL = 8           # configurations touching the P1-split types
N_DEGREE = 4        # perturbed edge leaves the highest out-degree nodes
ANCHORS = (7000,)   # a known census switch configuration, for coverage only
WORKERS = 12
CHUNK = 1
PARETO_K = (1.0, 1.2, 1.5, 2.0, 3.0, 5.0)
LABEL = ("EXPLORATORY RESOURCE MEASUREMENT -- P1_MEMORY_PROBE. Excluded from the "
         "registered robustness results. No switch counts or sensitivity "
         "conclusions are derived from or reported for this sample.")


# ---------------------------------------------------------------- Windows counters
class _PMC(ctypes.Structure):
    _fields_ = [("cb", wt.DWORD), ("PageFaultCount", wt.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]


_k32 = ctypes.WinDLL("kernel32", use_last_error=True)
_psapi = ctypes.WinDLL("psapi", use_last_error=True)
_k32.OpenProcess.restype = wt.HANDLE
_k32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
# Without these the pseudo-handle (-1) is passed as a 32-bit int and the call fails.
_k32.GetCurrentProcess.restype = wt.HANDLE
_k32.GetCurrentProcess.argtypes = []
_k32.CloseHandle.argtypes = [wt.HANDLE]
_psapi.GetProcessMemoryInfo.argtypes = [wt.HANDLE, ctypes.POINTER(_PMC), wt.DWORD]
_psapi.GetProcessMemoryInfo.restype = wt.BOOL
_PQI_VMR = 0x1000 | 0x0010   # PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_VM_READ


def mem_of(pid: int | None = None) -> dict | None:
    """wss / peak_wss / private / peak_private in bytes, or None if gone."""
    own = pid is None
    h = _k32.GetCurrentProcess() if own else _k32.OpenProcess(_PQI_VMR, False, pid)
    if not h:
        return None
    try:
        c = _PMC()
        c.cb = ctypes.sizeof(c)
        if not _psapi.GetProcessMemoryInfo(h, ctypes.byref(c), c.cb):
            return None
        return {"wss": c.WorkingSetSize, "peak_wss": c.PeakWorkingSetSize,
                "private": c.PagefileUsage, "peak_private": c.PeakPagefileUsage}
    finally:
        if not own:
            _k32.CloseHandle(h)


# ---------------------------------------------------------------- sample
def select_sample(cf, view) -> dict:
    """Outcome-blind: uses only the configuration's identity, the census's
    BASELINE k = 1 hop counts (frozen, not a robustness outcome), and graph
    structure. No robustness quantity is read."""
    first = {cid: cf.stored[(cid, cf.entries[0][0])] for cid, _, _ in cf.configs}
    cells: dict = {}
    for cid, ei, nt in cf.configs:
        r = first[cid]
        cells.setdefault((r["stratum"], r["new_category"]), []).append(cid)
    rng = random.Random(SEED)
    picks = {}
    for cell in sorted(cells):
        ids = sorted(cells[cell])
        for cid in sorted(rng.sample(ids, min(PER_CELL, len(ids)))):
            picks.setdefault(cid, []).append("cell:%s/%s" % cell)
    depth = {}
    for cid, _, _ in cf.configs:
        depth[cid] = sum(int(cf.stored[(cid, nm)]["k1_hops"] or 0) for nm, _ in cf.entries)
    for cid in sorted(depth, key=lambda c: (-depth[c], c))[:N_DEEP]:
        picks.setdefault(cid, []).append("deep_baseline_routes")
    split = set(S.load_partition_file()["partitions"]["P1"]["overrides"])
    acl = sorted(cid for cid, ei, nt in cf.configs
                 if nt in split or view.edges[ei].rel_type in split)
    for cid in sorted(rng.sample(acl, min(N_ACL, len(acl)))):
        picks.setdefault(cid, []).append("touches_P1_split")
    deg = {cid: len(view.out_edge_indices(view.edges[ei].source)) for cid, ei, _ in cf.configs}
    for cid in sorted(deg, key=lambda c: (-deg[c], c))[:N_DEGREE]:
        picks.setdefault(cid, []).append("max_source_out_degree")
    for cid in ANCHORS:
        picks.setdefault(cid, []).append("anchor_config")
    byid = {c[0]: c for c in cf.configs}
    sample = [list(byid[c]) for c in sorted(picks)]
    return {"configs": sample, "reasons": {str(c): picks[c] for c in sorted(picks)},
            "n_configs": len(sample), "n_pairs": len(sample) * len(cf.entries),
            "method": {"seed": SEED, "per_cell": PER_CELL,
                       "cells": "(census stratum, new_category) of the configuration",
                       "n_deep": N_DEEP, "n_acl": N_ACL, "n_degree": N_DEGREE,
                       "anchors": list(ANCHORS),
                       "entries": "all 24 Gate G principals for every configuration"}}


# ---------------------------------------------------------------- phase 1
def _mem_task(jobs):
    out = []
    for job in jobs:
        t0 = time.perf_counter()
        cid, rows = H._config(tuple(job))
        blob = json.dumps(rows, sort_keys=True, default=str).encode()
        out.append((cid, hashlib.sha256(blob).hexdigest(), time.perf_counter() - t0))
    return os.getpid(), out, mem_of(), time.process_time()


def phase_memory(sample) -> dict:
    jobs = [sample["configs"][i:i + CHUNK] for i in range(0, len(sample["configs"]), CHUNK)]
    peaks = {"total_wss": 0, "total_private": 0}
    per = {}
    stop = threading.Event()
    samples = Counter()

    with mp.Pool(WORKERS, initializer=H._init, initargs=(STUDY, SCENARIO, PARTITION)) as pool:
        pids = [p.pid for p in pool._pool]

        def watch():
            while not stop.is_set():
                tw = tp = 0
                for pid in pids + [os.getpid()]:
                    m = mem_of(None if pid == os.getpid() else pid)
                    if m is None:
                        continue
                    tw += m["wss"]
                    tp += m["private"]
                    d = per.setdefault(pid, {"peak_wss": 0, "peak_private": 0})
                    d["peak_wss"] = max(d["peak_wss"], m["peak_wss"])
                    d["peak_private"] = max(d["peak_private"], m["peak_private"])
                peaks["total_wss"] = max(peaks["total_wss"], tw)
                peaks["total_private"] = max(peaks["total_private"], tp)
                samples["n"] += 1
                stop.wait(0.2)

        th = threading.Thread(target=watch, daemon=True)
        t0 = time.perf_counter()
        th.start()
        digests, task_secs, cpu = {}, [], {}
        for pid, res, m, cpu_s in pool.imap_unordered(_mem_task, jobs):
            for cid, dg, secs in res:
                digests[cid] = dg
                task_secs.append(secs)
            cpu[pid] = max(cpu.get(pid, 0.0), cpu_s)
            d = per.setdefault(pid, {"peak_wss": 0, "peak_private": 0})
            d["peak_wss"] = max(d["peak_wss"], m["peak_wss"])
            d["peak_private"] = max(d["peak_private"], m["peak_private"])
        wall = time.perf_counter() - t0
        stop.set()
        th.join()
    parent = mem_of()
    workers = {str(p): v for p, v in per.items() if p != os.getpid()}
    cpu_total = sum(cpu.values())
    mb = 1 << 20
    return {
        "workers": WORKERS, "chunk": CHUNK, "wall_seconds": round(wall, 2),
        "configs": len(digests), "pairs": len(digests) * F.N_ENTRIES,
        "peak_total_wss_MiB": round(peaks["total_wss"] / mb, 1),
        "peak_total_private_MiB": round(peaks["total_private"] / mb, 1),
        "per_worker_peak_wss_MiB": {p: round(v["peak_wss"] / mb, 1) for p, v in workers.items()},
        "per_worker_peak_private_MiB": {p: round(v["peak_private"] / mb, 1)
                                        for p, v in workers.items()},
        "max_worker_peak_wss_MiB": round(max(v["peak_wss"] for v in workers.values()) / mb, 1),
        "max_worker_peak_private_MiB": round(max(v["peak_private"]
                                                 for v in workers.values()) / mb, 1),
        "parent_peak_wss_MiB": round(parent["peak_wss"] / mb, 1),
        "worker_cpu_seconds_total": round(cpu_total, 1),
        "cpu_utilisation_of_12_workers": round(cpu_total / (wall * WORKERS), 3),
        "config_seconds": {"min": round(min(task_secs), 3), "max": round(max(task_secs), 3),
                           "mean": round(sum(task_secs) / len(task_secs), 3)},
        "monitor_samples": samples["n"], "monitor_interval_s": 0.2,
        "per_config_row_digest_sha256": {str(c): digests[c] for c in sorted(digests)},
        "note": ("per-worker peaks are the OS peak counters (exact); total peaks are "
                 "the max of 0.2 s samples of the summed current values (a lower bound). "
                 "cpu = sum of worker process_time at their last task / (wall x 12)."),
    }


# ---------------------------------------------------------------- phase 2
def search_b_instrumented(graph, sources, targets, table, k, cat_of, allowed, max_hops=20):
    """`search_b` verbatim plus counters. Its result is asserted equal to
    `search_b`'s on every solve, so the counters describe the real search."""
    allowed = set(allowed)
    target_set = set(targets)
    cost = partition_cost_fn(table, k, cat_of)
    reps = representatives(graph, allowed, cat_of)

    def synth(cats):
        return tuple(reps[c] for c in sorted(cats) if c in reps)

    counter, heap, front = 0, [], {}
    st = {"max_heap": 0, "pushed": 0, "popped": 0}

    def dominated(key, g, h):
        return any(g2 <= g and h2 <= h for (g2, h2) in front.get(key, ()))

    def admit(key, g, h):
        lst = front.setdefault(key, [])
        lst[:] = [(g2, h2) for (g2, h2) in lst if not (g <= g2 and h <= h2)]
        lst.append((g, h))

    empty = frozenset()
    for s in sorted(set(sources)):
        if not dominated((s, empty), 0.0, 0):
            admit((s, empty), 0.0, 0)
            heapq.heappush(heap, (0.0, counter, s, empty, 0))
            counter += 1
    result = None
    while heap:
        st["max_heap"] = max(st["max_heap"], len(heap))
        total, _, node, cats, h = heapq.heappop(heap)
        st["popped"] += 1
        if (total, h) not in front.get((node, cats), ()):
            continue
        if node in target_set and h > 0:
            result = (total, h)
            break
        if h >= max_hops:
            continue
        history = synth(cats)
        for ei in graph.out_edge_indices(node):
            edge = graph.edges[ei]
            if edge.rel_type not in allowed:
                continue
            step = cost(graph, ei, history)
            ncats = cats | {cat_of(edge.rel_type)}
            ng, nh = total + step, h + 1
            if nh > max_hops:
                continue
            if not dominated((edge.target, ncats), ng, nh):
                admit((edge.target, ncats), ng, nh)
                heapq.heappush(heap, (ng, counter, edge.target, ncats, nh))
                counter += 1
    st["pushed"] = counter
    st["front_states"] = len(front)
    st["front_labels"] = sum(len(v) for v in front.values())
    return result, st


def layered_reference(graph, source, targets, table, k, cat_of, allowed, max_hops=20):
    """Exact optimum by explicit hop layers, with no dominance across hops."""
    allowed = set(allowed)
    tset = set(targets)
    w, c = {}, {}
    layer = {(source, frozenset()): (0.0, None, -1)}
    layers = [layer]
    best = None            # (cost, h, key)
    states = 1
    max_layer = 1
    for h in range(1, max_hops + 1):
        nxt: dict = {}
        for key, (g, _, _) in layer.items():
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
                cur = nxt.get(nk)
                if cur is None or ng < cur[0]:
                    nxt[nk] = (ng, key, ei)
        if not nxt:
            break
        layers.append(nxt)
        states += len(nxt)
        max_layer = max(max_layer, len(nxt))
        for nk, (g, _, _) in nxt.items():
            if nk[0] in tset and (best is None or g < best[0]):
                best = (g, h, nk)
        layer = nxt
    st = {"layer_states_total": states, "max_layer_states": max_layer,
          "layers_built": len(layers) - 1}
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


_P: dict = {}


def _p_init():
    view = F.load_view()
    g = F.gate_g(view)
    table, _ = S.build_table(SCENARIO)
    _P.update(view=view, table=table, cat_of=S.build_partition(PARTITION),
              targets=sorted(view.tier0_targets()),
              entries=[(nm, g["resolved_ids"][nm]) for nm in F.entry_names()])


def _p_task(jobs):
    view, table, cat_of, targets = _P["view"], _P["table"], _P["cat_of"], _P["targets"]
    out = []
    for cid, ei, nt in jobs:
        pv = F.perturb(view, ei, nt)
        for name, src in _P["entries"]:
            for k in PARETO_K:
                pb = search_b(pv, [src], targets, table, k, cat_of, F.ALLOWED, F.MAX_HOPS)
                inst, sst = search_b_instrumented(pv, [src], targets, table, k, cat_of,
                                                  F.ALLOWED, F.MAX_HOPS)
                ref, rst = layered_reference(pv, src, targets, table, k, cat_of,
                                             F.ALLOWED, F.MAX_HOPS)
                rec = {"config_id": cid, "entry": name, "k": k,
                       "b_feasible": pb is not None, "ref_feasible": ref is not None,
                       "instrumented_equals_search_b":
                           (pb is None and inst is None) or
                           (pb is not None and inst is not None and
                            inst == (pb.cost, pb.length)),
                       **{"b_" + x: v for x, v in sst.items()},
                       **{"ref_" + x: v for x, v in rst.items()}}
                if pb is not None:
                    tb = [pv.edges[i].rel_type for i in pb.edges]
                    bb, rb = decompose_types(tb, table, cat_of)
                    rec.update(b_cost=pb.cost, b_hops=pb.length,
                               b_reprice_resid=abs(bb + (k - 1) * rb - pb.cost))
                if ref is not None:
                    tr = [pv.edges[i].rel_type for i in ref[2]]
                    br, rr = decompose_types(tr, table, cat_of)
                    rec.update(ref_cost=ref[0], ref_hops=ref[1],
                               ref_reprice_resid=abs(br + (k - 1) * rr - ref[0]),
                               ref_seq_differs=tb != tr if pb is not None else None)
                if k == 1.0:
                    pp = exact_history_search(pv, [src], targets, history_cost_fn(table, 1.0),
                                              allowed_rel_types=F.ALLOWED,
                                              max_hops=F.MAX_HOPS)
                    rec["prod_k1_cost"] = None if pp is None else pp.cost
                out.append(rec)
    return out


def phase_pareto(sample) -> tuple[dict, list]:
    jobs = [sample["configs"][i:i + CHUNK] for i in range(0, len(sample["configs"]), CHUNK)]
    t0 = time.perf_counter()
    recs = []
    with mp.Pool(WORKERS, initializer=_p_init) as pool:
        for part in pool.imap(_p_task, jobs):
            recs.extend(part)
    wall = time.perf_counter() - t0
    T = Counter()
    worst = 0.0
    mx = Counter()
    for r in recs:
        T["solves"] += 1
        T["feasibility_mismatch"] += r["b_feasible"] != r["ref_feasible"]
        T["instrumented_mismatch"] += not r["instrumented_equals_search_b"]
        for f in ("b_max_heap", "b_front_labels", "b_front_states", "ref_max_layer_states",
                  "ref_layer_states_total"):
            mx[f] = max(mx[f], r[f])
        if r["b_feasible"] and r["ref_feasible"]:
            d = r["b_cost"] - r["ref_cost"]
            worst = max(worst, abs(d))
            T["ref_strictly_cheaper"] += d > 1e-9       # a route search_b discarded
            T["b_strictly_cheaper"] += d < -1e-9        # impossible unless a bug
            T["ref_hops_gt_b_hops_at_equal_cost"] += (abs(d) <= 1e-9 and
                                                      r["ref_hops"] > r["b_hops"])
            T["ref_hops_lt_b_hops_at_equal_cost"] += (abs(d) <= 1e-9 and
                                                      r["ref_hops"] < r["b_hops"])
            T["witness_sequence_differs_equal_cost"] += bool(r["ref_seq_differs"])
            T["reprice_violations"] += (r["b_reprice_resid"] > 1e-9 or
                                        r["ref_reprice_resid"] > 1e-9)
            T["hop_cap_violations"] += r["b_hops"] > F.MAX_HOPS or r["ref_hops"] > F.MAX_HOPS
            T["b_hops_ge_15"] += r["b_hops"] >= 15
            T["ref_hops_ge_15"] += r["ref_hops"] >= 15
        if r["k"] == 1.0 and r["b_feasible"]:
            T["prod_k1_cost_mismatch"] += abs(r["prod_k1_cost"] - r["b_cost"]) > 1e-9
    for k in PARETO_K:
        T["solves_k%s" % k] = sum(1 for r in recs if r["k"] == k)
    crit = {
        "zero_feasibility_mismatch": T["feasibility_mismatch"] == 0,
        "zero_ref_strictly_cheaper": T["ref_strictly_cheaper"] == 0,
        "zero_b_strictly_cheaper": T["b_strictly_cheaper"] == 0,
        "zero_instrumented_mismatch": T["instrumented_mismatch"] == 0,
        "zero_reprice_violations": T["reprice_violations"] == 0,
        "zero_hop_cap_violations": T["hop_cap_violations"] == 0,
        "zero_prod_k1_mismatch": T["prod_k1_cost_mismatch"] == 0,
        "solve_count": T["solves"] == sample["n_pairs"] * len(PARETO_K),
    }
    return {"status": "AGREE" if all(crit.values()) else "DISAGREE",
            "criteria": crit, "tally": dict(T), "max_abs_cost_difference": worst,
            "max_frontier": dict(mx), "k_values": list(PARETO_K),
            "wall_seconds": round(wall, 1), "workers": WORKERS}, recs


# ---------------------------------------------------------------- main
def main():
    if OUT.exists() and any(OUT.iterdir()):
        raise SystemExit(f"refused: {OUT} exists and is not empty (no overwrite)")
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    d0 = F.verify_frozen()
    prod = S.snapshot_production()
    view = F.load_view()
    g = F.gate_g(view)
    cf = F.load_census_frame(g["resolved_ids"])
    sample = select_sample(cf, view)
    (OUT / "sample.json").write_text(json.dumps(sample, indent=2) + "\n", encoding="utf-8")
    mem = phase_memory(sample)
    (OUT / "memory.json").write_text(json.dumps({"label": LABEL, **mem}, indent=2) + "\n",
                                     encoding="utf-8")
    par, recs = phase_pareto(sample)
    import gzip
    with gzip.open(OUT / "pareto_solves.jsonl.gz", "wt", encoding="utf-8") as fh:
        for r in recs:
            fh.write(json.dumps(r, sort_keys=True) + "\n")
    (OUT / "pareto.json").write_text(json.dumps({"label": LABEL, **par}, indent=2) + "\n",
                                     encoding="utf-8")
    d1 = F.verify_frozen()
    files = {p.name: F.sha256_of(p) for p in sorted(OUT.iterdir())}
    manifest = {
        "label": LABEL, "study": STUDY, "scenario": SCENARIO, "partition": PARTITION,
        "frozen_digests_unchanged": d0 == d1, "input_digests": d0,
        "production_table_unchanged": S.snapshot_production() == prod,
        "partition_file_sha256": S.partition_file_sha(),
        "scenario_file_sha256": d0["docs/conference_2026/robustness/scenarios_v1.json"],
        "code_sha256": {p.name: F.sha256_of(p) for p in
                        sorted((ROOT / "tools" / "robustness").glob("*.py"))},
        "environment": H._environment(), "gate_g_passed": g["passed"],
        "sample_n_configs": sample["n_configs"], "sample_n_pairs": sample["n_pairs"],
        "memory_status": "MEASURED", "pareto_status": par["status"],
        "output_sha256": files, "wall_seconds": round(time.time() - t0, 1),
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                                       encoding="utf-8")
    print(json.dumps({"memory": {k: v for k, v in mem.items()
                                 if not k.startswith("per_")},
                      "pareto": par, "manifest_status": manifest["pareto_status"]},
                     indent=2))


if __name__ == "__main__":
    main()
