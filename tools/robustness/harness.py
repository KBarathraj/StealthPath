"""Study A / Study B execution harness and the preflight gates G, A0, A.

    python -m tools.robustness.harness gate-g
    python -m tools.robustness.harness run --study A --scenario A0 --partition P0
    python -m tools.robustness.harness run --study B --scenario A0 --partition P0

Execution logic only: scenario values and partitions come from
`scenarios.py`'s loaders, never from this file.

Row semantics are the census's (`tools/boundary_census.py`, protocol v1 §3),
with the table and partition of the scenario:

- `P*_1` is ALWAYS the production `exact_history_search` with
  `history_cost_fn(table=T_S, k=1.0)` (v1 §3, 17C §7.1) — in both studies.
- `P*_k` for k > 1: Study A uses the production search with `T_S`; Study B uses
  `search_b` with `cat_of = Π_S`.
- decomposition: Study A uses `certificate.decompose(table=T_S)` (P0 only, so
  the production `category_of` is the right one); Study B uses its own
  `decompose_b` with `Π_S` (Gate C forbids importing the certificate there).

Only the gates authorised now may run: this module refuses any scenario other
than the A0/P0 controls unless `--allow-tier1` is passed, which this task never
passes.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import multiprocessing as mp
import os
import platform
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from stealthpath.analysis.certificate import crossover_k, decompose  # noqa: E402
from stealthpath.planners.exact_history import exact_history_search  # noqa: E402
from stealthpath.ad_schema import DEFAULT_TRAVERSAL_SET  # noqa: E402
from stealthpath.risk import PROVISIONAL_WEIGHTS, history_cost_fn, weight_of  # noqa: E402

from tools.robustness import frame as F  # noqa: E402
from tools.robustness import scenarios as S  # noqa: E402
from tools.robustness.search_b import decompose_b, search_b  # noqa: E402
from tools.robustness.tie_bounds import (  # noqa: E402
    SCALE, TieStructure, anchor_switch, tie_bounds)

CENSUS_FIELDS = [
    "config_id", "edge_index", "stratum", "old_type", "new_type",
    "old_weight", "new_weight", "old_category", "new_category",
    "entry", "feasible_k1", "feasible_kK",
    "k1_cost", "k1_hops", "kK_cost", "kK_hops",
    "B1", "R1", "BK", "RK", "dB", "dR", "k_star",
    "route_change", "genuine_switch", "tie", "certified",
    "static_change_vs_baseline",
    "switch_at_1.2", "switch_at_1.5", "switch_at_2.0",
    "switch_at_3.0", "switch_at_5.0",
]
EXTRA_FIELDS = [
    "scenario_id", "study", "partition", "entry_node_id",
    "scenario_old_weight", "scenario_new_weight", "r1_seq", "rK_seq",
    "gateC_max_residual", "tie_cstar1", "tie_multi_seq",
    "tie_R_min", "tie_R_max", "tie_anchor_in_range",
    "switch_min_anchor", "switch_max_anchor",
]
OUT_ROOT = F.RES / "robustness"
GATE_SCENARIOS = {("A", "A0", "P0"): "A0", ("B", "A0", "P0"): "P0"}

_W: dict = {}


def _init(study, scenario, partition):
    view = F.load_view()
    g = F.gate_g(view)              # 17E §1: re-asserted inside every harness
    table, prov = S.build_table(scenario)
    cat_of = S.build_partition(partition)
    targets = sorted(view.tier0_targets())
    ts = TieStructure(view, F.ALLOWED, targets, F.MAX_HOPS)
    entries = [(nm, g["resolved_ids"][nm]) for nm in F.entry_names()]
    srcs = {i for _, i in entries}
    if srcs & set(F.CERTTEMPLATE_COLLISIONS.values()):
        raise F.GateFailure("CertTemplate node in source set")
    base_static = {}
    for _, i in entries:
        p = exact_history_search(view, [i], targets, history_cost_fn(table, 1.0),
                                 allowed_rel_types=F.ALLOWED, max_hops=F.MAX_HOPS)
        base_static[i] = tuple(p.rel_types(view)) if p else None
    costable = sorted(t for t in DEFAULT_TRAVERSAL_SET if t in PROVISIONAL_WEIGHTS)
    modal = {t for t in costable if abs(weight_of(t) - 4.0) < F.TOL}
    _W.update(study=study, scenario=scenario, partition=partition, view=view,
              table=table, cat_of=cat_of, targets=targets, ts=ts, entries=entries,
              base_static=base_static, modal=modal,
              base_types=[view.edges[i].rel_type for i in ts.eidx])


def _solve_k(pv, src, k):
    if _W["study"] == "A" or k == 1.0:
        return exact_history_search(pv, [src], _W["targets"],
                                    history_cost_fn(_W["table"], k),
                                    allowed_rel_types=F.ALLOWED, max_hops=F.MAX_HOPS)
    return search_b(pv, [src], _W["targets"], _W["table"], k, _W["cat_of"],
                    F.ALLOWED, F.MAX_HOPS)


def _decomp(pv, edges):
    if _W["study"] == "A":
        return decompose(pv, edges, _W["table"])
    return decompose_b(pv, edges, _W["table"], _W["cat_of"])


def _config(job):
    cid, ei, new_type = job
    view, table = _W["view"], _W["table"]
    old = view.edges[ei]
    pv = F.perturb(view, ei, new_type)
    types = list(_W["base_types"])
    types[_W["ts"].pos[ei]] = new_type
    tb = tie_bounds(_W["ts"], types, table, _W["cat_of"], [i for _, i in _W["entries"]])
    stratum = "within" if new_type in _W["modal"] else "across"
    rows = []
    for name, src in _W["entries"]:
        row = {k: "" for k in CENSUS_FIELDS + EXTRA_FIELDS}
        row.update({
            "config_id": cid, "edge_index": ei, "stratum": stratum,
            "old_type": old.rel_type, "new_type": new_type,
            "old_weight": weight_of(old.rel_type), "new_weight": weight_of(new_type),
            "old_category": S.EDGE_CATEGORIES[old.rel_type],
            "new_category": S.EDGE_CATEGORIES[new_type],
            "entry": name,
            "scenario_id": _W["scenario"], "study": _W["study"],
            "partition": _W["partition"], "entry_node_id": src,
            "scenario_old_weight": weight_of(old.rel_type, table),
            "scenario_new_weight": weight_of(new_type, table),
        })
        p1 = _solve_k(pv, src, 1.0)
        pK = _solve_k(pv, src, F.K_PRIMARY)
        row["feasible_k1"] = int(p1 is not None)
        row["feasible_kK"] = int(pK is not None)
        if p1 is None or pK is None:
            rows.append(row)
            continue
        r1, rK = tuple(p1.rel_types(pv)), tuple(pK.rel_types(pv))
        b1, rep1 = _decomp(pv, p1.edges)
        bK, repK = _decomp(pv, pK.edges)
        resid = [abs(b1 - p1.cost), abs(bK + (F.K_PRIMARY - 1) * repK - pK.cost)]
        p_star_K = b1 + (F.K_PRIMARY - 1.0) * rep1
        certified = abs(p_star_K - pK.cost) < F.TOL
        route_change = r1 != rK
        genuine = route_change and (pK.cost < p_star_K - F.TOL)
        tie = route_change and certified
        dB, dR = bK - b1, repK - rep1
        kstar = crossover_k(dB, dR)
        ks = {}
        for K2 in F.K_GRID:
            if abs(K2 - F.K_PRIMARY) < F.TOL:
                ks[K2] = genuine
                continue
            pk2 = _solve_k(pv, src, K2)
            if pk2 is not None:
                b2, r2 = _decomp(pv, pk2.edges)
                resid.append(abs(b2 + (K2 - 1) * r2 - pk2.cost))
            ks[K2] = bool(pk2 is not None and tuple(pk2.rel_types(pv)) != r1
                          and pk2.cost < b1 + (K2 - 1.0) * rep1 - F.TOL)
        row.update({
            "k1_cost": round(p1.cost, 6), "k1_hops": p1.length,
            "kK_cost": round(pK.cost, 6), "kK_hops": pK.length,
            "B1": round(b1, 6), "R1": round(rep1, 6),
            "BK": round(bK, 6), "RK": round(repK, 6),
            "dB": round(dB, 6), "dR": round(dR, 6),
            "k_star": "" if kstar is None else round(kstar, 6),
            "route_change": int(route_change), "genuine_switch": int(genuine),
            "tie": int(tie), "certified": int(certified),
            "static_change_vs_baseline": int(r1 != _W["base_static"][src]),
            "r1_seq": "|".join(r1), "rK_seq": "|".join(rK),
            "gateC_max_residual": max(resid),
        })
        for K2 in F.K_GRID:
            row[f"switch_at_{K2}"] = int(ks[K2])
        t = tb[src]
        if t is not None:
            cstar, lo, hi, multi = t
            Rlo, Rhi = lo / SCALE, hi / SCALE
            c1 = cstar / SCALE
            row.update({
                "tie_cstar1": c1, "tie_multi_seq": int(multi),
                "tie_R_min": Rlo, "tie_R_max": Rhi,
                "tie_anchor_in_range": int(lo <= round(rep1 * SCALE) <= hi),
                "switch_min_anchor": int(anchor_switch(c1, pK.cost, Rlo, F.K_PRIMARY, F.TOL)),
                "switch_max_anchor": int(anchor_switch(c1, pK.cost, Rhi, F.K_PRIMARY, F.TOL)),
            })
        rows.append(row)
    return cid, rows


def _s(v) -> str:
    return "" if v == "" else str(v)


def _environment() -> dict:
    import numpy
    env = {"python": platform.python_version(), "platform": platform.platform(),
           "machine": platform.machine(), "cpu_count": os.cpu_count(),
           "numpy": numpy.__version__}
    try:
        import psutil
        env["psutil"] = psutil.__version__
    except ImportError:
        pass
    return env


def run(study: str, scenario: str, partition: str, workers: int, chunk: int,
        limit: int | None, allow_tier1: bool, out_root: Path = OUT_ROOT) -> dict:
    gate_id = GATE_SCENARIOS.get((study, scenario, partition))
    if gate_id is None and not allow_tier1:
        raise SystemExit("refused: only the A0 / P0 preflight controls are authorised")
    if gate_id is None:
        raise SystemExit("refused: Tier 1 scenario execution is not part of this task")
    t0 = time.time()
    digests_start = F.verify_frozen()
    prod_snapshot = S.snapshot_production()
    view = F.load_view()
    g = F.gate_g(view)
    cf = F.load_census_frame(g["resolved_ids"])
    preflight_multi = set()
    with gzip.open(F.RES / "baseline_ties" / "cooptimal_type_sequence_pairs.jsonl.gz",
                   "rt", encoding="utf-8") as fh:
        for line in fh:
            d = json.loads(line)
            preflight_multi.add((d["config_id"], d["entry"]))
    tbx = json.loads((F.RES / "baseline_ties" / "tie_bounds_exact.json").read_text())
    expected_distinct_R = {(d["config_id"], d["entry"]) for d in tbx["anchor_sensitive_pairs"]}

    configs = cf.configs[:limit] if limit else cf.configs
    jobs = [configs[i:i + chunk] for i in range(0, len(configs), chunk)]
    out_dir = out_root / (gate_id + ("_limit%d" % limit if limit else ""))
    if out_dir.exists() and any(out_dir.iterdir()):
        raise SystemExit(f"refused: {out_dir} exists and is not empty (no overwrite)")
    out_dir.mkdir(parents=True, exist_ok=True)

    T = Counter()
    mism_by_col = Counter()
    mism_rows = []
    switches_new, switches_census = set(), set()
    multi_new, distinctR_new = set(), set()
    max_resid = 0.0
    seen = set()
    pairs_path = out_dir / "pairs.csv.gz"
    with gzip.open(pairs_path, "wt", newline="", encoding="utf-8") as fh, \
            mp.Pool(workers, initializer=_init,
                    initargs=(study, scenario, partition)) as pool:
        wr = csv.DictWriter(fh, fieldnames=CENSUS_FIELDS + EXTRA_FIELDS, lineterminator="\n")
        wr.writeheader()
        for batch in pool.imap(_chunk, jobs):
            for cid, rows in batch:
                for row in rows:
                    wr.writerow(row)
                    key = (cid, row["entry"])
                    if key in seen:
                        T["duplicate_rows"] += 1
                    seen.add(key)
                    T["rows"] += 1
                    st = cf.stored.get(key)
                    if st is None:
                        T["extra_rows"] += 1
                        continue
                    if row["feasible_k1"] != 1 or row["feasible_kK"] != 1:
                        T["infeasible"] += 1
                    bad = [c for c in CENSUS_FIELDS if _s(row[c]) != st[c]]
                    if bad:
                        T["mismatched_rows"] += 1
                        for c in bad:
                            mism_by_col[c] += 1
                        if len(mism_rows) < 200:
                            mism_rows.append({"key": list(key), "cols": {
                                c: {"census": st[c], "harness": _s(row[c])} for c in bad}})
                    if st["genuine_switch"] == "1":
                        switches_census.add(key)
                    if row["genuine_switch"] == 1:
                        switches_new.add(key)
                    if row["tie_cstar1"] == "":
                        T["tie_missing"] += 1
                        continue
                    if round(row["tie_cstar1"] * SCALE) != round(float(st["k1_cost"]) * SCALE):
                        T["tie_cost_mismatch"] += 1
                    T["tie_anchor_outside_range"] += 1 - row["tie_anchor_in_range"]
                    if row["tie_multi_seq"]:
                        multi_new.add(key)
                    if row["tie_R_min"] != row["tie_R_max"]:
                        distinctR_new.add(key)
                    prod = row["genuine_switch"] == 1
                    smin, smax = row["switch_min_anchor"] == 1, row["switch_max_anchor"] == 1
                    T["switch_min"] += smin
                    T["switch_max"] += smax
                    T["disappear"] += prod and not smin
                    T["additional"] += (not prod) and smax
                    T["bound_order_violation"] += int(smin > prod or prod > smax)
                    max_resid = max(max_resid, row["gateC_max_residual"])
                    T["gateC_violations"] += row["gateC_max_residual"] > F.TOL

    expected_keys = set(cf.stored) if not limit else {
        k for k in cf.stored if k[0] < len(configs)}
    T["missing_rows"] = len(expected_keys - seen)
    digests_end = F.verify_frozen()
    prod_unchanged = S.snapshot_production() == prod_snapshot
    full = not limit
    exp_pf = {k for k in preflight_multi if k[0] < len(configs)}
    exp_dr = {k for k in expected_distinct_R if k[0] < len(configs)}
    tie_fields = {
        "1_switches_production": len(switches_new),
        "2_switches_min": T["switch_min"], "3_switches_max": T["switch_max"],
        "4_pairs_multi_seq": len(multi_new),
        "5_pairs_distinct_R": len(distinctR_new),
        "6_switches_disappear": T["disappear"], "7_switches_additional": T["additional"],
    }
    criteria = {
        "rows_reconciled_426384": full and T["rows"] == F.N_PAIRS and not T["missing_rows"]
        and not T["extra_rows"] and not T["duplicate_rows"],
        "zero_infeasible": T["infeasible"] == 0,
        "zero_census_column_mismatches": T["mismatched_rows"] == 0,
        "switch_set_identical_to_census": switches_new == switches_census,
        "switch_count_84": len(switches_new) == 84,
        "tie_bounds_84_83_91": (len(switches_new), T["switch_min"], T["switch_max"]) == (84, 83, 91),
        "disappear_1_additional_7": (T["disappear"], T["additional"]) == (1, 7),
        "multi_seq_set_equals_preflight_123577": multi_new == exp_pf and len(exp_pf) == 123577,
        "distinct_R_set_equals_recorded_8": distinctR_new == exp_dr and len(exp_dr) == 8,
        "tie_cost_matches_census": T["tie_cost_mismatch"] == 0 and T["tie_missing"] == 0,
        "anchor_R_within_extrema": T["tie_anchor_outside_range"] == 0,
        "bounds_bracket_production": T["bound_order_violation"] == 0,
        "gateC_decomposition_exact": T["gateC_violations"] == 0,
        "frozen_digests_unchanged": digests_start == digests_end,
        "production_table_unchanged": prod_unchanged,
    }
    passed = all(criteria.values())
    summary = {
        "gate": gate_id, "study": study, "scenario": scenario, "partition": partition,
        "status": "PASSED" if passed else ("PARTIAL_RUN" if limit else "FAILED"),
        "criteria": criteria, "tally": dict(T), "tie_sensitivity_fields": tie_fields,
        "max_gateC_residual": max_resid,
        "mismatch_by_column": dict(mism_by_col), "first_mismatches": mism_rows,
        "switches_only_in_harness": sorted(map(list, switches_new - switches_census)),
        "switches_only_in_census": sorted(map(list, switches_census - switches_new)),
        "multi_seq_only_harness": len(multi_new - exp_pf),
        "multi_seq_only_preflight": len(exp_pf - multi_new),
        "distinct_R_pairs": sorted(map(list, distinctR_new)),
        "gate_g": g, "configs_run": len(configs), "limit": limit,
        "workers": workers, "chunk": chunk, "max_hops": F.MAX_HOPS,
        "K_primary": F.K_PRIMARY, "k_grid": list(F.K_GRID), "tol": F.TOL,
        "tie_scale": SCALE,
        "input_digests": digests_start,
        "partition_file_sha256": S.partition_file_sha(),
        "harness_sha256": {p.name: F.sha256_of(p) for p in
                           sorted((ROOT / "tools" / "robustness").glob("*.py"))},
        "environment": _environment(),
        "wall_seconds": round(time.time() - t0, 1),
    }
    summary["output_sha256"] = {"pairs.csv.gz": F.sha256_of(pairs_path)}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True,
                                                     default=list) + "\n", encoding="utf-8")
    return summary


def _chunk(jobs):
    return [_config(j) for j in jobs]


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("gate-g")
    r = sub.add_parser("run")
    r.add_argument("--study", choices=["A", "B"], required=True)
    r.add_argument("--scenario", required=True)
    r.add_argument("--partition", required=True)
    r.add_argument("--workers", type=int, default=12)
    r.add_argument("--chunk", type=int, default=10)
    r.add_argument("--limit", type=int)
    r.add_argument("--out-root", type=Path, default=OUT_ROOT)
    a = ap.parse_args(argv)
    if a.cmd == "gate-g":
        d0 = F.verify_frozen()
        rec = F.gate_g(F.load_view())
        rec["input_digests"] = d0
        rec["environment"] = _environment()
        out = OUT_ROOT / "G"
        if out.exists() and any(out.iterdir()):
            raise SystemExit(f"refused: {out} exists (no overwrite)")
        out.mkdir(parents=True, exist_ok=True)
        (out / "gate_g.json").write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n",
                                         encoding="utf-8")
        print(json.dumps(rec["checks"], indent=2), "PASSED" if rec["passed"] else "FAILED")
        return
    s = run(a.study, a.scenario, a.partition, a.workers, a.chunk, a.limit,
            allow_tier1=False, out_root=a.out_root)
    print(json.dumps({k: s[k] for k in ("gate", "status", "criteria", "tally",
                                        "tie_sensitivity_fields", "mismatch_by_column",
                                        "wall_seconds")}, indent=2, default=list))


if __name__ == "__main__":
    mp.freeze_support()
    main()
