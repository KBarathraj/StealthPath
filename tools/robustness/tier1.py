"""Tier 1 scenario runner (protocol v1 + v1.1 + v1.2; authorised 2026-12-01).

    python -m tools.robustness.tier1 run  --scenario A1a
    python -m tools.robustness.tier1 rows --scenario A1a --limit 100 --workers 3 --chunk 7 --out DIR

One scenario at a time, in the registered order (v1 §9.2):
A1a, A2a, A2b, A3, A4a (= J3), P1, J1, J2a, J2b. A0 and P0 were the gate controls.

Per scenario:
  rows   -- `harness._config` (census row semantics, v1 §3) over all 17,766
            configurations x 24 principals; Study B rows also carry a k = 1
            `search_b` solve for Gate B.
  gates  -- G (inside every worker), B (Study B), C (in-run residual and an
            independent re-pricing of every recorded sequence), D (partition and
            table construction), E (independent reference: every pair at k = 1
            and k = 2, every pair whose classification differs from the census
            across the whole grid, positive control, interior sample), F (first
            100 configurations re-run in a fresh process, 3 workers, chunk 7,
            byte-compared).
  outcomes -- v1 §7 (primary and secondary) and v1.2 §2 tie fields 1-7.

A gate failure marks the scenario FAILED and execution stops (v1 §8, v1.2 §6).
Nothing here edits a frozen input; outputs go to
results/conference_2026/robustness/<scenario>/ and are never overwritten.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import multiprocessing as mp
import random
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from stealthpath.ad_schema import DEFAULT_TRAVERSAL_SET, EDGE_CATEGORIES  # noqa: E402
from stealthpath.planners.exact_history import exact_history_search  # noqa: E402
from stealthpath.risk import PROVISIONAL_WEIGHTS, history_cost_fn, weight_of  # noqa: E402

from tools.robustness import frame as F  # noqa: E402
from tools.robustness import harness as H  # noqa: E402
from tools.robustness import scenarios as S  # noqa: E402
from tools.robustness.reference import decompose_types, reference_search  # noqa: E402
from tools.robustness.search_b import search_b  # noqa: E402

OUT = F.RES / "robustness"
ORDER = ("A1a", "A2a", "A2b", "A3", "A4a", "P1", "J1", "J2a", "J2b")
SCEN = {  # id -> (study, weight scenario, partition)
    "A1a": ("A", "A1a", "P0"), "A2a": ("A", "A2a", "P0"), "A2b": ("A", "A2b", "P0"),
    "A3": ("A", "A3", "P0"), "A4a": ("A", "A4a", "P0"),
    "P1": ("B", "A0", "P1"), "J1": ("B", "A1a", "P1"),
    "J2a": ("B", "A2a", "P1"), "J2b": ("B", "A2b", "P1"),
}
GRID = (1.0,) + F.K_GRID
INTERIOR_K = (1.25, 1.5, 1.75)
VALIDATION_SEED = 20261129
PER_CELL = 3
SCAN_BOUND = 100_000
KEEP = ("entry", "stratum", "feasible_k1", "feasible_kK", "k1_cost", "kK_cost",
        "B1", "R1", "BK", "RK", "r1_seq", "rK_seq", "route_change", "genuine_switch",
        "tie", "certified", "gateC_max_residual", "gateB_searchb_k1_cost",
        "tie_cstar1", "tie_multi_seq", "tie_R_min", "tie_R_max", "switch_min_anchor",
        "switch_max_anchor", "entry_node_id") + tuple(f"switch_at_{k}" for k in F.K_GRID)
TOL6 = 1e-6          # stored costs are rounded to 6 dp
FIELDS = H.CENSUS_FIELDS + H.EXTRA_FIELDS + [
    "hypothetical_types_on_routes", "gateB_searchb_k1_cost"]


# ------------------------------------------------------------------ rows
def _r_init(sid):
    study, wsc, part = SCEN[sid]
    H._init(study, wsc, part)
    _, prov = S.build_table(wsc)
    H._W["hyp"] = {t for t, p in prov.items()
                   if "hypothetical_unsourced_scenario" in p["provenance"]}


def _r_chunk(jobs):
    W = H._W
    out = []
    for job in jobs:
        cid, rows = H._config(tuple(job))
        pv = F.perturb(W["view"], job[1], job[2]) if W["study"] == "B" else None
        for row in rows:
            used = set(row["r1_seq"].split("|")) | set(row["rK_seq"].split("|"))
            row["hypothetical_types_on_routes"] = "|".join(sorted(used & W["hyp"]))
            if pv is not None:
                p = search_b(pv, [row["entry_node_id"]], W["targets"], W["table"], 1.0,
                             W["cat_of"], F.ALLOWED, F.MAX_HOPS)
                row["gateB_searchb_k1_cost"] = "" if p is None else repr(p.cost)
        out.append((cid, rows))
    return out


def write_rows(sid, out_dir: Path, workers=12, chunk=10, limit=None) -> Path:
    view = F.load_view()
    g = F.gate_g(view)
    cf = F.load_census_frame(g["resolved_ids"])
    configs = cf.configs[:limit] if limit else cf.configs
    jobs = [configs[i:i + chunk] for i in range(0, len(configs), chunk)]
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "pairs.csv.gz"
    if path.exists():
        raise SystemExit(f"refused: {path} exists (no overwrite)")
    with gzip.open(path, "wt", newline="", encoding="utf-8") as fh, \
            mp.Pool(workers, initializer=_r_init, initargs=(sid,)) as pool:
        wr = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        wr.writeheader()
        for batch in pool.imap(_r_chunk, jobs):
            for _, rows in batch:
                for row in rows:
                    wr.writerow(row)
    return path


def _rows(path):
    with gzip.open(path, "rt", newline="", encoding="utf-8") as fh:
        yield from csv.DictReader(fh)


# ------------------------------------------------------------------ reference
_R: dict = {}


def _e_init(sid):
    study, wsc, part = SCEN[sid]
    view = F.load_view()
    g = F.gate_g(view)
    _R.update(view=view, table=S.build_table(wsc)[0], cm=S.build_partition(part),
              targets=sorted(view.tier0_targets()), ids=g["resolved_ids"])


def _e_chunk(items):
    """items: (cid, ei, nt, [(name, ks)]) -> reference optimum per k."""
    out = []
    for cid, ei, nt, wants in items:
        pv = F.perturb(_R["view"], ei, nt)
        for nm, ks in wants:
            src = _R["ids"][nm]
            per = {}
            for k in ks:
                r = reference_search(pv, [src], _R["targets"], _R["table"], k, _R["cm"],
                                     F.ALLOWED, F.MAX_HOPS)
                if r is None:
                    per[k] = None
                    continue
                types = [pv.edges[e].rel_type for e in r.edges]
                b, rr = decompose_types(types, _R["table"], _R["cm"])
                per[k] = {"cost": r.cost, "seq": "|".join(types), "min_hops": r.min_hops,
                          "self_resid": abs(b + (k - 1) * rr - r.cost),
                          "on": ei in r.edges, "R": rr}
            out.append(((cid, nm), per))
    return out


def _pool_map(sid, workers, fn, items, chunk=8):
    chunks = [items[i:i + chunk] for i in range(0, len(items), chunk)]
    with mp.Pool(workers, initializer=_e_init, initargs=(sid,)) as pool:
        return [x for c in pool.imap(fn, chunks) for x in c]


# ------------------------------------------------------------------ descriptors
def _descriptors(view, table, cm):
    """Scenario-table descriptors (v1 §7.2). By the circularity rule these are
    functions of the scenario's own weights and are never evidence."""
    def stats(types):
        ws = Counter(round(weight_of(t, table), 9) for t in types)
        n = sum(ws.values())
        modal_w, modal_n = max(ws.items(), key=lambda x: (x[1], -x[0]))
        return {"edges": n, "modal_weight": modal_w, "modal_count": modal_n,
                "modal_share": modal_n / n,
                "weight_hhi": sum((c / n) ** 2 for c in ws.values())}
    exp = [e.rel_type for e in view.edges if e.rel_type in F.ALLOWED]
    from stealthpath.graph import AttackGraph
    base = AttackGraph.load(ROOT / "data" / "goad_graph.json")
    dflt = [e.rel_type for e in base.edges if e.rel_type in DEFAULT_TRAVERSAL_SET
            and e.rel_type in PROVISIONAL_WEIGHTS]
    cats = Counter(cm(t) for t in exp)
    n = sum(cats.values())
    return {"expansion_view": stats(exp), "default_set": stats(dflt),
            "category_hhi_expansion_view": sum((c / n) ** 2 for c in cats.values()),
            "categories_used": len(cats),
            "label": "descriptor of the scenario table only (v1 §7.2 circularity rule)"}


def _reachable_states(view, sources, cm):
    """(node, category-set) states reachable within 20 hops, unperturbed graph."""
    seen = set()
    front = {(s, frozenset()) for s in sources}
    seen |= front
    for _ in range(F.MAX_HOPS):
        nxt = set()
        for node, cats in front:
            for ei in view.out_edge_indices(node):
                e = view.edges[ei]
                if e.rel_type not in F.ALLOWED:
                    continue
                st = (e.target, cats | {cm(e.rel_type)})
                if st not in seen:
                    seen.add(st)
                    nxt.add(st)
        if not nxt:
            break
        front = nxt
    return len(seen)


def _baseline(view, table, cm, ids):
    """Unperturbed graph, per principal: static (k = 1) route under S vs production,
    R(P*1) under S's partition, and R_P0 of the same route."""
    targets = sorted(view.tier0_targets())
    P0 = S.build_partition("P0")
    out = {}
    for nm, src in ids.items():
        ps = exact_history_search(view, [src], targets, history_cost_fn(table, 1.0),
                                  allowed_rel_types=F.ALLOWED, max_hops=F.MAX_HOPS)
        pp = exact_history_search(view, [src], targets,
                                  history_cost_fn(PROVISIONAL_WEIGHTS, 1.0),
                                  allowed_rel_types=F.ALLOWED, max_hops=F.MAX_HOPS)
        ts, tp = ps.rel_types(view), pp.rel_types(view)
        _, r_s = decompose_types(ts, table, cm)
        _, r_p0 = decompose_types(ts, table, P0)
        out[nm] = {"route_changed_vs_production": list(ts) != list(tp),
                   "signed_cost_delta_S_minus_production": round(ps.cost - pp.cost, 9),
                   "R_P1_partition_of_S": round(r_s, 9), "R_P0": round(r_p0, 9),
                   "R_is_zero": r_s <= F.TOL}
    return out


# ------------------------------------------------------------------ run
def run(sid, workers=12):
    if sid not in SCEN:
        raise SystemExit(f"refused: {sid} is not a Tier 1 scenario")
    study, wsc, part = SCEN[sid]
    od = OUT / sid
    if od.exists() and any(od.iterdir()):
        raise SystemExit(f"refused: {od} exists and is not empty (no overwrite)")
    od.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    d0 = F.verify_frozen()
    prod = S.snapshot_production()
    view = F.load_view()
    g = F.gate_g(view)
    cf = F.load_census_frame(g["resolved_ids"])
    table, prov = S.build_table(wsc)
    cm = S.build_partition(part)
    crit, info = {}, {}

    # ---- Gate D (construction) ------------------------------------------------
    crit["D_partition_total_over_30_allowed"] = set(cm.mapping) == set(F.ALLOWED) \
        and len(F.ALLOWED) == 30
    try:
        cm("TrustedBy")
        crit["D_trustedby_raises"] = False
    except KeyError:
        crit["D_trustedby_raises"] = True
    crit["D_trustedby_not_allowed"] = "TrustedBy" not in F.ALLOWED
    crit["D_no_category_invented"] = cm.categories() <= (
        set(EDGE_CATEGORIES.values()) | {"acl_sacl_write", "acl_membership_write",
                                         "acl_residual_unsourced"})
    crit["G_passed"] = g["passed"]

    # ---- rows ------------------------------------------------------------------
    t_rows = time.time()
    rows_path = write_rows(sid, od, workers=workers)
    rows_secs = time.time() - t_rows

    rows = {}
    T = Counter()
    gC_max, gC_seq_max = 0.0, 0.0
    for r in _rows(rows_path):
        key = (int(r["config_id"]), r["entry"])
        if key in rows:
            T["duplicate_rows"] += 1
        rows[key] = {c: r[c] for c in KEEP}
    T["rows"] = len(rows)
    T["missing_rows"] = len(set(cf.stored) - set(rows))
    T["extra_rows"] = len(set(rows) - set(cf.stored))
    for key, r in rows.items():
        if r["feasible_k1"] != "1" or r["feasible_kK"] != "1":
            T["infeasible"] += 1
            continue
        gC_max = max(gC_max, float(r["gateC_max_residual"]))
        b1, r1 = decompose_types(r["r1_seq"].split("|"), table, cm)
        bK, rK = decompose_types(r["rK_seq"].split("|"), table, cm)
        for got, want in ((b1, r["B1"]), (r1, r["R1"]), (bK, r["BK"]), (rK, r["RK"]),
                          (b1, r["k1_cost"]), (bK + (F.K_PRIMARY - 1) * rK, r["kK_cost"])):
            gC_seq_max = max(gC_seq_max, abs(got - float(want)))
        if study == "B":
            gb = r["gateB_searchb_k1_cost"]
            if gb == "" or abs(float(gb) - float(r["k1_cost"])) > TOL6:
                T["gateB_violations"] += 1
            if wsc == "A0":
                st = cf.stored[key]
                if abs(float(r["k1_cost"]) - float(st["k1_cost"])) > TOL6 or \
                        round(float(gb) * 10) != round(float(st["k1_cost"]) * 10):
                    T["gateB_census_violations"] += 1
    crit["rows_reconciled_426384"] = (T["rows"] == F.N_PAIRS and not T["missing_rows"]
                                      and not T["extra_rows"] and not T["duplicate_rows"])
    crit["zero_infeasible"] = T["infeasible"] == 0
    crit["C_in_run_residual_le_1e-9"] = gC_max <= F.TOL
    crit["C_sequence_repricing_le_1e-6"] = gC_seq_max <= TOL6
    if study == "B":
        crit["B_k1_searchb_equals_anchor_cost_all_pairs"] = T["gateB_violations"] == 0
        if wsc == "A0":
            crit["B_k1_equals_census_x10_integer"] = T["gateB_census_violations"] == 0
    if not all(crit.values()):
        return _finish(od, sid, "FAILED", crit, info, T, d0, t0, prod, prov, rows_path)

    # ---- Gate E ----------------------------------------------------------------
    t_e = time.time()
    cls_cols = ("genuine_switch", "route_change", "certified")
    differs = {k for k, r in rows.items() if any(r[c] != cf.stored[k][c] for c in cls_cols)}
    items = []
    for cid, ei, nt in cf.configs:
        wants = []
        for nm, _ in cf.entries:
            ks = GRID if (cid, nm) in differs else (1.0, F.K_PRIMARY)
            wants.append((nm, ks))
        items.append((cid, ei, nt, wants))
    ref = dict(_pool_map(sid, workers, _e_chunk, items, chunk=10))
    E = Counter()
    efails = []
    sw_rows = {k for k, r in rows.items() if r["genuine_switch"] == "1"}
    detected = set()
    for key, r in rows.items():
        per = ref[key]
        bad = []
        if any(v is None for v in per.values()):
            bad.append("reference_infeasible")
        else:
            if len({v["min_hops"] for v in per.values()}) != 1:
                bad.append("min_hops_differ_across_k")
            if any(v["self_resid"] > F.TOL for v in per.values()):
                bad.append("reference_self_decomposition")
            if abs(per[1.0]["cost"] - float(r["k1_cost"])) > TOL6:
                bad.append("k1_cost")
            if abs(per[2.0]["cost"] - float(r["kK_cost"])) > TOL6:
                bad.append("kK_cost")
            hb1, hr1 = decompose_types(r["r1_seq"].split("|"), table, cm)
            hbK, hrK = decompose_types(r["rK_seq"].split("|"), table, cm)
            if abs(hb1 - per[1.0]["cost"]) > TOL6:
                bad.append("anchor_not_k1_optimal_under_reference")
            if abs(hbK + hrK - per[2.0]["cost"]) > TOL6:
                bad.append("kK_route_not_optimal_under_reference")
            for k, v in per.items():
                if k == 1.0:
                    continue
                ref_sw = v["cost"] < hb1 + (k - 1) * hr1 - F.TOL
                col = "genuine_switch" if k == F.K_PRIMARY else f"switch_at_{k}"
                if int(ref_sw) != int(r[col]):
                    bad.append(f"classification_{k}")
                if k == F.K_PRIMARY and ref_sw:
                    detected.add(key)
            E["k1_witness_differs_equal_cost"] += per[1.0]["seq"] != r["r1_seq"]
            E["kK_witness_differs_equal_cost"] += per[2.0]["seq"] != r["rK_seq"]
        E["pairs_checked"] += 1
        E["solves"] += len(per)
        if bad:
            E["disagreeing_pairs"] += 1
            if len(efails) < 200:
                efails.append({"pair": list(key), "problems": bad})
    # (v) interior sample over the scenario's non-switches, census cell design
    nonsw = [k for k in sorted(rows) if rows[k]["genuine_switch"] != "1"]
    order = list(range(len(nonsw)))
    random.Random(VALIDATION_SEED).shuffle(order)
    filled, sel, scanned = defaultdict(int), [], 0
    for oi in order:
        key = nonsw[oi]
        r = rows[key]
        scanned += 1
        cell = (r["entry"], r["stratum"], "on" if ref[key][1.0]["on"] else "off",
                "Rpos" if ref[key][1.0]["R"] > F.TOL else "R0")
        if filled[cell] < PER_CELL:
            filled[cell] += 1
            sel.append(key)
        if scanned > SCAN_BOUND:
            break
    sel.sort()
    cfg = {c[0]: c for c in cf.configs}
    iitems = [(cid, cfg[cid][1], cfg[cid][2], [(nm, INTERIOR_K)]) for cid, nm in sel]
    inter = _pool_map(sid, workers, _e_chunk, iitems, chunk=8)
    iviol = []
    for key, per in inter:
        r = rows[key]
        b1, r1 = decompose_types(r["r1_seq"].split("|"), table, cm)
        for k, v in per.items():
            if v is None or v["cost"] < b1 + (k - 1) * r1 - TOL6:
                iviol.append({"pair": list(key), "k": k})
    e_secs = time.time() - t_e
    crit["E_ii_feasible_and_min_hops_identical_across_k"] = not any(
        p in f["problems"] for f in efails
        for p in ("reference_infeasible", "min_hops_differ_across_k"))
    crit["E_iii_reference_zero_disagreements"] = E["disagreeing_pairs"] == 0
    crit["E_iv_positive_control_all_switches_detected"] = detected == sw_rows
    crit["E_v_interior_zero_certificate_violations"] = not iviol
    info["gate_E"] = {"tally": dict(E), "first_disagreements": efails[:50],
                      "pairs_differing_from_census": len(differs),
                      "full_grid_pairs": len(differs),
                      "positive_control": {"switches": len(sw_rows), "detected": len(detected)},
                      "interior": {"pairs": len(sel), "cells": len(filled), "scanned": scanned,
                                   "solves": len(sel) * len(INTERIOR_K), "k": INTERIOR_K,
                                   "seed": VALIDATION_SEED, "violations": iviol[:50]},
                      "wall_seconds": round(e_secs, 1)}
    if not all(crit.values()):
        return _finish(od, sid, "FAILED", crit, info, T, d0, t0, prod, prov, rows_path)

    # ---- Gate F ----------------------------------------------------------------
    fdir = od / "gate_F_rerun"
    p = subprocess.run([sys.executable, "-m", "tools.robustness.tier1", "rows",
                        "--scenario", sid, "--limit", "100", "--workers", "3",
                        "--chunk", "7", "--out", str(fdir)],
                       cwd=ROOT, capture_output=True, text=True)
    with gzip.open(rows_path, "rb") as fh:
        old = []
        for line in fh:
            old.append(line.rstrip(b"\n"))
            if len(old) == 1 + 100 * F.N_ENTRIES:
                break
    new = []
    if p.returncode == 0:
        with gzip.open(fdir / "pairs.csv.gz", "rb") as fh:
            new = [x for x in fh.read().split(b"\n") if x]
    crit["F_first_100_configs_byte_identical"] = p.returncode == 0 and old == new
    info["gate_F"] = {"rows_compared": max(len(new) - 1, 0), "workers": 3, "chunk": 7,
                      "stderr_tail": p.stderr[-500:] if p.returncode else ""}
    if not all(crit.values()):
        return _finish(od, sid, "FAILED", crit, info, T, d0, t0, prod, prov, rows_path)

    # ---- outcomes (v1 §7, v1.2 §2) ---------------------------------------------
    census_sw = {k for k, st in cf.stored.items() if st["genuine_switch"] == "1"}
    unsourced = {k for k in census_sw
                 if not PROVISIONAL_WEIGHTS[cf.stored[k]["new_type"]].sourced}
    degenerate = {k for k in unsourced if cf.stored[k]["new_type"] in ("CanRDP", "CanPSRemote")}
    N = len(sw_rows)
    persisted = sw_rows & census_sw
    cls = ("identical" if N == 84 and persisted == census_sw else
           "same count, different set" if N == 84 else "changed")
    at_k = {str(k): {kk for kk, r in rows.items()
                     if r["genuine_switch" if k == F.K_PRIMARY else f"switch_at_{k}"] == "1"}
            for k in F.K_GRID}
    ks = [str(k) for k in F.K_GRID]
    nested = all(at_k[a] <= at_k[b] for a, b in zip(ks, ks[1:]))
    tb = json.loads((F.RES / "baseline_ties" / "tie_bounds_exact.json").read_text())
    census_anchor_sens = {(d["config_id"], d["entry"]) for d in tb["anchor_sensitive_pairs"]}
    tie = Counter()
    lists = defaultdict(list)
    for key, r in rows.items():
        if r["tie_cstar1"] == "":
            tie["missing"] += 1
            continue
        prod_sw = r["genuine_switch"] == "1"
        smin, smax = r["switch_min_anchor"] == "1", r["switch_max_anchor"] == "1"
        tie["switch_min"] += smin
        tie["switch_max"] += smax
        tie["multi_seq"] += r["tie_multi_seq"] == "1"
        if r["tie_R_min"] != r["tie_R_max"]:
            tie["distinct_R"] += 1
            lists["distinct_R"].append([key[0], int(r["entry_node_id"])])
        if prod_sw and not smin:
            tie["disappear"] += 1
            lists["disappear"].append([key[0], int(r["entry_node_id"])])
        if not prod_sw and smax:
            tie["additional"] += 1
            lists["additional"].append([key[0], int(r["entry_node_id"])])
        if smin:
            lists["switch_min"].append([key[0], int(r["entry_node_id"])])
        if smax:
            lists["switch_max"].append([key[0], int(r["entry_node_id"])])
    changed_pairs = (sw_rows ^ census_sw)
    anchor_sens_changed = {k for k in changed_pairs
                           if rows[k]["switch_min_anchor"] != rows[k]["switch_max_anchor"]
                           or k in census_anchor_sens}
    false_invariant = {k for k, r in rows.items() if r["genuine_switch"] != "1" and
                       (r["switch_at_1.2"] == "1" or r["switch_at_1.5"] == "1")}
    ids = g["resolved_ids"]
    t_b = time.time()
    baseline = _baseline(view, table, cm, ids)
    states = _reachable_states(view, sorted(ids.values()), cm)
    info["outcomes"] = {
        "primary": {"switches_K2": N, "denominator": F.N_PAIRS, "rate": N / F.N_PAIRS,
                    "difference_from_census_84": N - 84, "class": cls},
        "decomposition_vs_census": {
            "persisted_of_84": len(persisted), "vanished_of_84": len(census_sw - sw_rows),
            "new": len(sw_rows - census_sw),
            "new_pairs": sorted([k[0], k[1]] for k in sw_rows - census_sw)},
        "unsourced_32": {"denominator": len(unsourced),
                         "persisted": len(unsourced & sw_rows),
                         "vanished": len(unsourced - sw_rows),
                         "degenerate_band_21": len(degenerate),
                         "degenerate_persisted": len(degenerate & sw_rows)},
        "switches_at_k": {k: len(v) for k, v in at_k.items()},
        "switch_sets_nested": nested,
        "route_change": sum(r["route_change"] == "1" for r in rows.values()),
        "tie": sum(r["tie"] == "1" for r in rows.values()),
        "false_invariant_certifications": len(false_invariant),
        "R_P1_zero_over_frame": sum(float(r["R1"]) <= F.TOL for r in rows.values()),
        "changed_classifications_vs_census": len(changed_pairs),
        "changed_classifications_anchor_sensitive": len(anchor_sens_changed),
        "changed_classifications_substantive": len(changed_pairs - anchor_sens_changed),
        "baseline_per_principal": baseline,
        "baseline_route_changed_vs_production": sum(
            v["route_changed_vs_production"] for v in baseline.values()),
        "baseline_R_zero_principals": sum(v["R_is_zero"] for v in baseline.values()),
        "reachable_states_unperturbed": states,
        "rows_wall_seconds": round(rows_secs, 1),
        "wall_seconds_per_solve": rows_secs * 12 / (F.N_PAIRS * 6),
        "descriptors": _descriptors(view, table, cm),
    }
    info["tie_sensitivity_fields"] = {
        "1_switches_production": N, "2_switches_min": tie["switch_min"],
        "3_switches_max": tie["switch_max"], "4_pairs_multi_seq": tie["multi_seq"],
        "4_note": "exact: retention cap 2 decides >= 2 distinct sequences",
        "5_pairs_distinct_R": tie["distinct_R"], "6_switches_disappear": tie["disappear"],
        "7_switches_additional": tie["additional"], "missing": tie["missing"]}
    info["tie_pair_lists"] = dict(lists)
    if part == "P1" and wsc == "A0":
        info["directional_expectation_P1_le_84"] = {
            "held": N <= 84, "count": N,
            "excess_anchor_sensitive": len({k for k in sw_rows - census_sw
                                            if k in anchor_sens_changed})}
    info["baseline_wall_seconds"] = round(time.time() - t_b, 1)
    return _finish(od, sid, "PASSED" if all(crit.values()) else "FAILED", crit, info, T,
                   d0, t0, prod, prov, rows_path)


def _finish(od, sid, status, crit, info, T, d0, t0, prod, prov, rows_path):
    d1 = F.verify_frozen()
    crit["frozen_digests_unchanged"] = d0 == d1
    crit["production_table_unchanged"] = S.snapshot_production() == prod
    if not all(crit.values()):
        status = "FAILED"
    study, wsc, part = SCEN[sid]
    s = {"scenario": sid, "study": study, "weight_scenario": wsc, "partition": part,
         "status": status, "criteria": crit, "tally": dict(T), **info,
         "scenario_value_table": prov, "input_digests": d0,
         "partition_file_sha256": S.partition_file_sha(),
         "code_sha256": {p.name: F.sha256_of(p) for p in
                         sorted((ROOT / "tools" / "robustness").glob("*.py"))},
         "environment": H._environment(), "wall_seconds": round(time.time() - t0, 1),
         "output_sha256": {"pairs.csv.gz": F.sha256_of(rows_path)},
         "protocol": "v1 defcba1d + v1.1 ff658330 + v1.2 b6cca5cc; scenarios 44c02384"}
    (od / "summary.json").write_text(json.dumps(s, indent=2, sort_keys=True, default=list)
                                     + "\n", encoding="utf-8")
    prov_side = {"scenario": sid, "inputs": d0, "outputs": s["output_sha256"],
                 "code": s["code_sha256"], "environment": s["environment"],
                 "command": f"python -m tools.robustness.tier1 run --scenario {sid}"}
    (od / "provenance.json").write_text(json.dumps(prov_side, indent=2, sort_keys=True)
                                        + "\n", encoding="utf-8")
    print(json.dumps({"scenario": sid, "status": status,
                      "failed": [k for k, v in crit.items() if not v],
                      "primary": info.get("outcomes", {}).get("primary"),
                      "wall_seconds": s["wall_seconds"]}, indent=2))
    if status != "PASSED":
        raise SystemExit(2)
    return s


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--scenario", required=True)
    r.add_argument("--workers", type=int, default=12)
    w = sub.add_parser("rows")
    w.add_argument("--scenario", required=True)
    w.add_argument("--limit", type=int)
    w.add_argument("--workers", type=int, default=12)
    w.add_argument("--chunk", type=int, default=10)
    w.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "run":
        run(a.scenario, a.workers)
    else:
        if a.scenario not in SCEN:
            raise SystemExit("refused")
        write_rows(a.scenario, a.out, a.workers, a.chunk, a.limit)


if __name__ == "__main__":
    mp.freeze_support()
    main()
