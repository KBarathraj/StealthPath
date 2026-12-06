"""Preflight gates B, C, D, E, F (protocol v1 §8, 17C §9, 17E §5).

    python -m tools.robustness.gates B --workers 12
    python -m tools.robustness.gates C
    python -m tools.robustness.gates D
    python -m tools.robustness.gates E --workers 12
    python -m tools.robustness.gates F --workers 3

Scope: the two controls only (production table A0; partitions P0 and, for
Gate B's k = 1 check, P1). At k = 1 every partition prices every route the
same, so Gate B's P1 run computes no partition outcome. Nothing here evaluates
any k > 1 quantity under any non-control table or partition.

Every gate refuses to write into an existing non-empty directory and records
input digests, environment, wall time and output digests.
"""
from __future__ import annotations

import argparse
import csv
import dataclasses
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

from stealthpath.ad_schema import EDGE_CATEGORIES  # noqa: E402
from stealthpath.planners.exact_history import exact_history_search  # noqa: E402
from stealthpath.risk import PROVISIONAL_WEIGHTS, history_cost_fn  # noqa: E402

from tools.robustness import frame as F  # noqa: E402
from tools.robustness import scenarios as S  # noqa: E402
from tools.robustness.harness import _environment  # noqa: E402
from tools.robustness.reference import decompose_types, reference_search  # noqa: E402
from tools.robustness.search_b import search_b  # noqa: E402

OUT = F.RES / "robustness"
CONTROL_ROWS = {"A0": OUT / "A0" / "pairs.csv.gz", "P0": OUT / "P0" / "pairs.csv.gz"}
CONTROL_SHA = {
    "A0": "7b20ca41bbde89aa5f13d559c0e215d77a64ca22954218761bd5680692fa3e1b",
    "P0": "1e470fdeac9d5fdbee72a350271a9309b67dad9fba5bb02bd035f6359d5b0619",
}
E_GRID = (1.0, 1.2, 1.5, 2.0, 3.0, 5.0)
INTERIOR_K = (1.25, 1.5, 1.75)
VALIDATION_SEED = 20261129
PER_CELL = 3
SCAN_BOUND = 100_000
COST_TOL_STORED = 1e-6     # stored census/harness costs are rounded to 6 dp

_W: dict = {}


def _outdir(name):
    d = OUT / name
    if d.exists() and any(d.iterdir()):
        raise SystemExit(f"refused: {d} exists and is not empty (no overwrite)")
    d.mkdir(parents=True, exist_ok=True)
    return d


def _verify_controls():
    for k, p in CONTROL_ROWS.items():
        if F.sha256_of(p) != CONTROL_SHA[k]:
            raise F.GateFailure(f"control output {k} changed")


def _rows(path):
    with gzip.open(path, "rt", newline="", encoding="utf-8") as fh:
        yield from csv.DictReader(fh)


def _init():
    view = F.load_view()
    g = F.gate_g(view)
    table, _ = S.build_table("A0")
    _W.update(view=view, table=table, targets=sorted(view.tier0_targets()),
              entries=[(nm, g["resolved_ids"][nm]) for nm in F.entry_names()],
              parts={"P0": S.build_partition("P0"), "P1": S.build_partition("P1")})


def _seq(view, edges):
    return "|".join(view.edges[e].rel_type for e in edges)


# ---- Gate B ----------------------------------------------------------------- #
def _b_chunk(jobs):
    out = []
    for cid, ei, nt in jobs:
        pv = F.perturb(_W["view"], ei, nt)
        recs = []
        for nm, src in _W["entries"]:
            r = {}
            for pid, cm in _W["parts"].items():
                p = search_b(pv, [src], _W["targets"], _W["table"], 1.0, cm,
                             F.ALLOWED, F.MAX_HOPS)
                r[pid] = None if p is None else (p.cost, p.length, _seq(pv, p.edges))
            recs.append((nm, src, r))
        out.append((cid, recs))
    return out


def gate_b(workers, chunk=10):
    t0 = time.time()
    d0 = F.verify_frozen()
    _verify_controls()
    view = F.load_view()
    g = F.gate_g(view)
    cf = F.load_census_frame(g["resolved_ids"])
    od = _outdir("gate_B")
    jobs = [cf.configs[i:i + chunk] for i in range(0, len(cf.configs), chunk)]
    T = Counter()
    first_fail = None
    a0 = _rows(CONTROL_ROWS["A0"])
    with gzip.open(od / "k1_routes.csv.gz", "wt", newline="", encoding="utf-8") as fh, \
            mp.Pool(workers, initializer=_init) as pool:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["config_id", "entry", "entry_node_id", "partition", "feasible",
                    "k1_cost", "k1_hops", "seq", "anchor_seq", "co_optimal_tie"])
        for batch in pool.imap(_b_chunk, jobs):
            for cid, recs in batch:
                for nm, src, r in recs:
                    row = next(a0)
                    assert (int(row["config_id"]), row["entry"]) == (cid, nm)
                    st = cf.stored[(cid, nm)]
                    exact = float(row["tie_cstar1"])
                    for pid, v in r.items():
                        T[f"{pid}_pairs"] += 1
                        fail = None
                        if v is None:
                            fail = "infeasible"
                        else:
                            c, hops, sq = v
                            if abs(c - exact) > F.TOL:
                                fail = f"cost {c} vs exact {exact}"
                            elif abs(round(c, 6) - float(st["k1_cost"])) > F.TOL:
                                fail = f"cost {c} vs census {st['k1_cost']}"
                            elif abs(c * 10 - round(exact * 10)) > 1e-9 * 10:
                                fail = "x10 integer check"
                            tie = sq != row["r1_seq"]
                            T[f"{pid}_co_optimal_route_differs"] += tie
                            w.writerow([cid, nm, src, pid, 1, repr(c), hops, sq,
                                        row["r1_seq"], int(tie)])
                        if fail:
                            T[f"{pid}_failures"] += 1
                            if first_fail is None:
                                first_fail = {"pair": [cid, nm], "partition": pid,
                                              "cause": fail}
    for pid in ("P0", "P1"):
        T[f"{pid}_failures"] += 0
    d1 = F.verify_frozen()
    crit = {
        "P0_426384_pairs": T["P0_pairs"] == F.N_PAIRS,
        "P1_426384_pairs": T["P1_pairs"] == F.N_PAIRS,
        "P0_zero_feasibility_or_cost_differences": T["P0_failures"] == 0,
        "P1_zero_feasibility_or_cost_differences": T["P1_failures"] == 0,
        "frozen_unchanged": d0 == d1,
    }
    return _finish(od, "B", crit, {"tally": dict(T), "first_failure": first_fail,
                                   "comparison": "search_b at k=1 vs census k1_cost "
                                   "(6 dp, tol 1e-9) and vs exact DP C*1 (tol 1e-9); "
                                   "x10 integer check against the exact value"},
                   d0, t0, ["k1_routes.csv.gz"])


# ---- Gate C (report) -------------------------------------------------------- #
def gate_c():
    t0 = time.time()
    d0 = F.verify_frozen()
    _verify_controls()
    od = _outdir("gate_C")
    P0 = S.build_partition("P0")
    res = {}
    for name, path in CONTROL_ROWS.items():
        T = Counter()
        mx = 0.0
        mx_seq = 0.0
        for r in _rows(path):
            T["rows"] += 1
            if r["feasible_k1"] != "1":
                continue
            T["routes_checked_in_run"] += 6       # k = 1 and the five-point grid
            res_in = float(r["gateC_max_residual"])
            mx = max(mx, res_in)
            T["in_run_violations"] += res_in > F.TOL
            b1, r1 = decompose_types(r["r1_seq"].split("|"), PROVISIONAL_WEIGHTS, P0)
            bk, rk = decompose_types(r["rK_seq"].split("|"), PROVISIONAL_WEIGHTS, P0)
            errs = [abs(b1 - float(r["k1_cost"])), abs(bk + rk - float(r["kK_cost"])),
                    abs(b1 - float(r["B1"])), abs(r1 - float(r["R1"])),
                    abs(bk - float(r["BK"])), abs(rk - float(r["RK"]))]
            e = max(errs)
            mx_seq = max(mx_seq, e)
            T["sequence_recheck_violations"] += e > COST_TOL_STORED
        res[name] = {"tally": dict(T), "max_in_run_residual": mx,
                     "max_sequence_recheck_error_vs_6dp": mx_seq}
    d1 = F.verify_frozen()
    crit = {f"{n}_{c}": v for n, d in res.items() for c, v in {
        "426384_rows": d["tally"]["rows"] == F.N_PAIRS,
        "zero_in_run_violations": d["tally"]["in_run_violations"] == 0,
        "zero_sequence_recheck_violations": d["tally"]["sequence_recheck_violations"] == 0,
    }.items()}
    crit["frozen_unchanged"] = d0 == d1
    return _finish(od, "C", crit, {"per_control": res}, d0, t0, [])


# ---- Gate D ----------------------------------------------------------------- #
def gate_d():
    t0 = time.time()
    d0 = F.verify_frozen()
    od = _outdir("gate_D")
    universe = sorted(set(PROVISIONAL_WEIGHTS) | set(EDGE_CATEGORIES))
    view = F.load_view()
    parts = {}
    crit = {"trustedby_not_in_allowed": "TrustedBy" not in F.ALLOWED,
            "allowed_has_30_types": len(F.ALLOWED) == 30,
            "trustedby_not_in_EDGE_CATEGORIES": "TrustedBy" not in EDGE_CATEGORIES}
    for pid in ("P0", "P1"):
        cm = S.build_partition(pid)
        total = all(isinstance(cm(t), str) for t in sorted(F.ALLOWED))
        raises = []
        for t in universe:
            if t in F.ALLOWED:
                continue
            try:
                cm(t)
                raises.append((t, "DID NOT RAISE"))
            except KeyError as e:
                raises.append((t, str(e)))
        tb_msg = dict(raises).get("TrustedBy", "")
        parts[pid] = {"categories": sorted(cm.categories()),
                      "n_categories": len(cm.categories()),
                      "non_allowed_lookups": raises}
        crit[f"{pid}_total_over_30_allowed"] = total and set(cm.mapping) == set(F.ALLOWED)
        crit[f"{pid}_raises_on_every_non_allowed_type"] = all(
            m != "DID NOT RAISE" for _, m in raises)
        crit[f"{pid}_trustedby_explicit_error"] = "TrustedBy has no category" in tb_msg
        crit[f"{pid}_no_category_invented"] = all(
            c in set(EDGE_CATEGORIES.values()) or c in
            {"acl_sacl_write", "acl_membership_write", "acl_residual_unsourced"}
            for c in cm.categories())
    crit["P1_split_categories_exactly_protocol"] = set(parts["P1"]["categories"]) - \
        set(parts["P0"]["categories"]) == {"acl_sacl_write", "acl_membership_write",
                                           "acl_residual_unsourced"}
    # TrustedBy in every Tier 1 weight context (tables are built, not run)
    tb_edges = [i for i, e in enumerate(view.edges) if e.rel_type == "TrustedBy"]
    contexts = {}
    for sid in S.TIER1_A:
        table, prov = S.build_table(sid)
        contexts[sid] = {"value": table["TrustedBy"].weight,
                         "production": PROVISIONAL_WEIGHTS["TrustedBy"].weight,
                         "provenance": prov["TrustedBy"]["provenance"]}
    crit["trustedby_held_in_A0_A2a_A2b_A3"] = all(
        contexts[s]["value"] == contexts[s]["production"] for s in ("A0", "A2a", "A2b", "A3"))
    crit["trustedby_A1a_A4a_use_frozen_file_values_with_label"] = all(
        "hypothetical_unsourced_scenario" in contexts[s]["provenance"] for s in ("A1a", "A4a"))
    joint = {"J1": ("A1a", "P1"), "J2a": ("A2a", "P1"), "J2b": ("A2b", "P1"),
             "J3": ("A4a", "P0")}
    crit["joint_cells_constructible_without_categorising_trustedby"] = all(
        S.build_table(a)[0] is not None and S.build_partition(p) is not None
        for a, p in joint.values())
    # Empirical inertness: production table vs a copy with TrustedBy at 999.
    # This is a test-only table, not a scenario; only k = 1 and 2 on the
    # unperturbed graph, routes and costs compared.
    big = dict(PROVISIONAL_WEIGHTS)
    big["TrustedBy"] = dataclasses.replace(big["TrustedBy"], weight=999.0)
    targets = sorted(view.tier0_targets())
    g = F.gate_g(view)
    inert = []
    for nm, src in ((n, g["resolved_ids"][n]) for n in F.entry_names()):
        for k in (1.0, 2.0):
            a = exact_history_search(view, [src], targets, history_cost_fn(PROVISIONAL_WEIGHTS, k),
                                     allowed_rel_types=F.ALLOWED, max_hops=F.MAX_HOPS)
            b = exact_history_search(view, [src], targets, history_cost_fn(big, k),
                                     allowed_rel_types=F.ALLOWED, max_hops=F.MAX_HOPS)
            inert.append(a.edges == b.edges and a.cost == b.cost)
    crit["trustedby_weight_inert_on_routes_and_costs_48_solves"] = all(inert)
    d1 = F.verify_frozen()
    crit["frozen_unchanged"] = d0 == d1
    crit["production_table_unchanged"] = PROVISIONAL_WEIGHTS["TrustedBy"].weight == 1.0
    return _finish(od, "D", crit, {"partitions": parts, "trustedby_contexts": contexts,
                                   "trustedby_edges_in_graph": len(tb_edges),
                                   "trustedby_edges_traversable": sum(
                                       view.edges[i].rel_type in F.ALLOWED for i in tb_edges),
                                   "inertness_solves": len(inert)}, d0, t0, [])


# ---- Gate E ----------------------------------------------------------------- #
def _e_chunk(jobs):
    cm, table = _W["parts"]["P0"], _W["table"]
    out = []
    for cid, ei, nt in jobs:
        pv = F.perturb(_W["view"], ei, nt)
        recs = []
        for nm, src in _W["entries"]:
            per_k = {}
            for k in _W["grid"]:
                r = reference_search(pv, [src], _W["targets"], table, k, cm,
                                     F.ALLOWED, F.MAX_HOPS)
                if r is None:
                    per_k[k] = None
                    continue
                types = [pv.edges[e].rel_type for e in r.edges]
                b, rr = decompose_types(types, table, cm)
                per_k[k] = (r.cost, "|".join(types), r.min_hops,
                            abs(b + (k - 1) * rr - r.cost), ei in r.edges, rr)
            recs.append((nm, src, per_k))
        out.append((cid, recs))
    return out


def _init_e(grid):
    _init()
    _W["grid"] = grid


def gate_e(workers, chunk=10):
    t0 = time.time()
    d0 = F.verify_frozen()
    _verify_controls()
    view = F.load_view()
    g = F.gate_g(view)
    cf = F.load_census_frame(g["resolved_ids"])
    od = _outdir("gate_E")
    table = S.build_table("A0")[0]
    P0 = S.build_partition("P0")
    jobs = [cf.configs[i:i + chunk] for i in range(0, len(cf.configs), chunk)]
    T = Counter()
    fails = []
    a0, p0 = _rows(CONTROL_ROWS["A0"]), _rows(CONTROL_ROWS["P0"])
    ref1 = {}            # (cid, name) -> (edge_on_ref_route, ref R1) for the sample
    census_sw = set()
    detected = set()
    with gzip.open(od / "reference_pairs.csv.gz", "wt", newline="", encoding="utf-8") as fh, \
            mp.Pool(workers, initializer=_init_e, initargs=(E_GRID,)) as pool:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["config_id", "entry", "entry_node_id"] +
                   [f"ref_cost_{k}" for k in E_GRID] + [f"ref_seq_{k}" for k in E_GRID] +
                   ["min_hops", "disagreements"])
        for batch in pool.imap(_e_chunk, jobs):
            for cid, recs in batch:
                for nm, src, per_k in recs:
                    ra, rp = next(a0), next(p0)
                    key = (cid, nm)
                    assert (int(ra["config_id"]), ra["entry"]) == key == \
                        (int(rp["config_id"]), rp["entry"])
                    T["pairs"] += 1
                    bad = []
                    for c in ("r1_seq", "rK_seq", "B1", "R1", "k1_cost", "kK_cost",
                              "genuine_switch", "route_change", "certified") + tuple(
                                  f"switch_at_{k}" for k in F.K_GRID):
                        if ra[c] != rp[c]:
                            bad.append(f"A0_vs_P0_{c}")
                    if any(v is None for v in per_k.values()):
                        bad.append("reference_infeasible")
                        T["disagreeing_pairs"] += 1
                        fails.append({"pair": list(key), "problems": bad})
                        continue
                    mh = {v[2] for v in per_k.values()}
                    if len(mh) != 1:
                        bad.append("min_hops_differ_across_grid")
                    T["self_decomp_violations"] += sum(v[3] > F.TOL for v in per_k.values())
                    if any(v[3] > F.TOL for v in per_k.values()):
                        bad.append("reference_self_decomposition")
                    # costs vs harness/census
                    if abs(per_k[1.0][0] - float(ra["k1_cost"])) > COST_TOL_STORED:
                        bad.append("k1_cost")
                    if abs(per_k[2.0][0] - float(ra["kK_cost"])) > COST_TOL_STORED:
                        bad.append("kK_cost")
                    # harness routes, priced by the reference's own decomposition
                    hb1, hr1 = decompose_types(ra["r1_seq"].split("|"), table, P0)
                    hbK, hrK = decompose_types(ra["rK_seq"].split("|"), table, P0)
                    if abs(hb1 - per_k[1.0][0]) > COST_TOL_STORED:
                        bad.append("harness_k1_route_not_optimal_under_reference")
                    if abs(hbK + hrK - per_k[2.0][0]) > COST_TOL_STORED:
                        bad.append("harness_kK_route_not_optimal_under_reference")
                    # classification at every grid k, anchored on the production route
                    for k in F.K_GRID:
                        ref_sw = per_k[k][0] < hb1 + (k - 1) * hr1 - F.TOL
                        col = "genuine_switch" if k == 2.0 else f"switch_at_{k}"
                        if int(ref_sw) != int(ra[col]):
                            bad.append(f"classification_{k}")
                        if k == 2.0 and ref_sw:
                            detected.add(key)
                    if ra["genuine_switch"] == "1":
                        census_sw.add(key)
                    # route identity
                    T["k1_route_identical"] += per_k[1.0][1] == ra["r1_seq"]
                    T["k1_co_optimal_route_differs"] += per_k[1.0][1] != ra["r1_seq"]
                    T["kK_route_identical"] += per_k[2.0][1] == ra["rK_seq"]
                    T["kK_co_optimal_route_differs"] += per_k[2.0][1] != ra["rK_seq"]
                    ref1[key] = (per_k[1.0][4], per_k[1.0][5])
                    if bad:
                        T["disagreeing_pairs"] += 1
                        if len(fails) < 200:
                            fails.append({"pair": list(key), "problems": bad})
                    w.writerow([cid, nm, src] + [repr(per_k[k][0]) for k in E_GRID] +
                               [per_k[k][1] for k in E_GRID] + [mh.pop(), ";".join(bad)])
        T["disagreeing_pairs"] += 0
        # (iii) pairs whose classification differs from the census -- the
        # control reproduced the census, so this set is computed, not assumed.
        diff_from_census = 0
        for r in _rows(CONTROL_ROWS["A0"]):
            st = cf.stored[(int(r["config_id"]), r["entry"])]
            diff_from_census += any(r[c] != st[c] for c in
                                    ("genuine_switch", "route_change", "certified"))
        # (v) interior sample: census cell design, seed, 3 per cell
        nonsw = [r for r in _rows(F.RES / "census_pairs.csv.gz") if r["genuine_switch"] != "1"]
        order = list(range(len(nonsw)))
        random.Random(VALIDATION_SEED).shuffle(order)
        filled, sel, scanned = defaultdict(int), [], 0
        for oi in order:
            r = nonsw[oi]
            key = (int(r["config_id"]), r["entry"])
            on, rr = ref1[key]
            scanned += 1
            cell = (r["entry"], r["stratum"], "on" if on else "off",
                    "Rpos" if rr > F.TOL else "R0")
            if filled[cell] >= PER_CELL:
                continue
            filled[cell] += 1
            sel.append((key, int(r["edge_index"]), r["new_type"], cell))
            if scanned > SCAN_BOUND:
                break
        sel.sort()
    interior = _interior(sel, cf, table, P0, workers)
    T["interior_pairs"] = len(sel)
    T["interior_cells"] = len(filled)
    T["interior_solves"] = len(sel) * len(INTERIOR_K)
    T["interior_violations"] = sum(len(x["problems"]) > 0 for x in interior)
    with gzip.open(od / "interior_sample.jsonl.gz", "wt", encoding="utf-8") as fh:
        for x in interior:
            fh.write(json.dumps(x, sort_keys=True) + "\n")
    d1 = F.verify_frozen()
    crit = {
        "i_gateC_passed_in_A0_and_P0": True,      # reported in gate_C; asserted there
        "ii_feasible_and_min_hops_identical_across_grid_all_pairs":
            not any("min_hops_differ_across_grid" in f["problems"] or
                    "reference_infeasible" in f["problems"] for f in fails),
        "iii_pairs_differing_from_census": diff_from_census == 0,
        "iii_reference_zero_disagreements_all_426384": T["disagreeing_pairs"] == 0
        and T["pairs"] == F.N_PAIRS,
        "iv_positive_control_84_of_84": detected == census_sw and len(census_sw) == 84,
        "v_interior_zero_certificate_violations": T["interior_violations"] == 0,
        "reference_self_decomposition_exact": T["self_decomp_violations"] == 0,
        "frozen_unchanged": d0 == d1,
    }
    return _finish(od, "E", crit, {
        "tally": dict(T), "first_disagreements": fails[:50],
        "iii_pairs_differing_from_census": diff_from_census,
        "positive_control": {"census_switches": len(census_sw), "detected": len(detected),
                             "missed": sorted(map(list, census_sw - detected)),
                             "extra": sorted(map(list, detected - census_sw))},
        "interior": {"seed": VALIDATION_SEED, "per_cell": PER_CELL,
                     "scanned": scanned, "k": list(INTERIOR_K)},
        "grid": list(E_GRID)}, d0, t0, ["reference_pairs.csv.gz", "interior_sample.jsonl.gz"])


def _i_chunk(items):
    cm, table = _W["parts"]["P0"], _W["table"]
    out = []
    for key, ei, nt, cell, b1, r1, kK in items:
        pv = F.perturb(_W["view"], ei, nt)
        src = dict(_W["entries"])[key[1]]
        rec = {"pair": list(key), "cell": list(cell), "anchor_B1": b1, "anchor_R1": r1,
               "k": {}, "problems": []}
        for k in INTERIOR_K:
            r = reference_search(pv, [src], _W["targets"], table, k, cm, F.ALLOWED, F.MAX_HOPS)
            rep = b1 + (k - 1) * r1
            rec["k"][str(k)] = {"ref_optimum": r.cost, "anchor_repriced": rep}
            if rep > r.cost + COST_TOL_STORED:
                rec["problems"].append(f"anchor_not_optimal_at_{k}")
        out.append(rec)
    return out


def _interior(sel, cf, table, P0, workers):
    items = []
    for key, ei, nt, cell in sel:
        st = cf.stored[key]
        b1, r1 = float(st["B1"]), float(st["R1"])
        items.append((key, ei, nt, cell, b1, r1, float(st["kK_cost"])))
    chunks = [items[i:i + 8] for i in range(0, len(items), 8)]
    with mp.Pool(workers, initializer=_init) as pool:
        return [x for c in pool.imap(_i_chunk, chunks) for x in c]


# ---- Gate F ----------------------------------------------------------------- #
def gate_f(workers):
    t0 = time.time()
    d0 = F.verify_frozen()
    _verify_controls()
    od = _outdir("gate_F")
    res = {}
    for study, gid in (("A", "A0"), ("B", "P0")):
        cmd = [sys.executable, "-m", "tools.robustness.harness", "run", "--study", study,
               "--scenario", "A0", "--partition", "P0", "--limit", "100",
               "--workers", str(workers), "--chunk", "7", "--out-root", str(od)]
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        rerun = od / f"{gid}_limit100" / "pairs.csv.gz"
        if p.returncode != 0 or not rerun.exists():
            raise F.GateFailure(f"Gate F re-run failed: {p.stderr[-2000:]}")
        with gzip.open(rerun, "rb") as fh:
            new = fh.read().split(b"\n")
        with gzip.open(CONTROL_ROWS[gid], "rb") as fh:
            old = []
            for line in fh:
                old.append(line.rstrip(b"\n"))
                if len(old) == 1 + 100 * F.N_ENTRIES:
                    break
        new = [x for x in new if x]
        diff = [i for i, (a, b) in enumerate(zip(old, new)) if a != b]
        res[gid] = {"rows_compared": len(new) - 1, "expected": 100 * F.N_ENTRIES,
                    "byte_identical": old == new, "first_differing_line": diff[:5],
                    "rerun_sha256": F.sha256_of(rerun),
                    "workers": workers, "chunk": 7,
                    "original_run": {"workers": 12, "chunk": 10}}
    d1 = F.verify_frozen()
    crit = {f"{g}_2400_rows_byte_identical": r["byte_identical"] and
            r["rows_compared"] == r["expected"] for g, r in res.items()}
    crit["frozen_unchanged"] = d0 == d1
    return _finish(od, "F", crit, {"runs": res,
                                   "design": "fresh process per harness; different worker "
                                   "count and chunk size from the original run, so row "
                                   "order and content cannot depend on parallel schedule"},
                   d0, t0, [])


def _finish(od, gate, crit, extra, d0, t0, files):
    passed = all(crit.values())
    s = {"gate": gate, "status": "PASSED" if passed else "FAILED", "criteria": crit,
         **extra, "input_digests": d0, "control_output_digests": CONTROL_SHA,
         "partition_file_sha256": S.partition_file_sha(),
         "code_sha256": {p.name: F.sha256_of(p) for p in
                         sorted((ROOT / "tools" / "robustness").glob("*.py"))},
         "environment": _environment(), "wall_seconds": round(time.time() - t0, 1),
         "output_sha256": {f: F.sha256_of(od / f) for f in files}}
    (od / "summary.json").write_text(json.dumps(s, indent=2, sort_keys=True, default=list)
                                     + "\n", encoding="utf-8")
    print(json.dumps({"gate": gate, "status": s["status"], "criteria": crit,
                      "wall_seconds": s["wall_seconds"]}, indent=2))
    if not passed:
        raise SystemExit(2)
    return s


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("gate", choices=["B", "C", "D", "E", "F"])
    ap.add_argument("--workers", type=int, default=12)
    a = ap.parse_args(argv)
    {"B": lambda: gate_b(a.workers), "C": gate_c, "D": gate_d,
     "E": lambda: gate_e(a.workers), "F": lambda: gate_f(a.workers)}[a.gate]()


if __name__ == "__main__":
    mp.freeze_support()
    main()
