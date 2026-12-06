"""Independent validation of the census's NON-SWITCH population (E2b).

The 84 genuine switches were already cross-checked against an independent
search (`03_BOUNDARY_PREREGISTRATION.md` B8, verification layer 2). This script
does the complement: it re-solves non-switch (configuration, entry) pairs with a
reference search that is **algorithmically independent** of the production
`exact_history_search`, and compares optimal costs and route classification
against the stored census result.

Independence, precisely
-----------------------
Reused (deliberately): the frozen graph bytes, `AttackGraph` parsing, the
perturbation rule, `category_of`, and `risk.history_cost_fn` -- i.e. the data
and the objective. Changing those would validate a different experiment.

Not reused: the search. The production planner is a *label-setting* search
driven by a binary heap with an insertion-counter tie-break, and it stops when a
target label is popped. The reference here is a *label-correcting* search: a FIFO
queue, no priority ordering, no early termination, every label re-expanded until
the queue drains, and the optimum taken by a final sweep over all target labels.
It keeps parent pointers so it returns a witness route, which the cost-only
reference in `boundary_census.pareto_reference_cost` does not.

Nothing is written outside `results/conference_2026/`, and no existing census
artifact is opened for writing.

    python tools/validate_non_switch_reference.py --mode sample
    python tools/validate_non_switch_reference.py --mode exhaustive
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import platform
import random
import sys
import time
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from stealthpath.ad_schema import (  # noqa: E402
    DEFAULT_TRAVERSAL_SET, GPO_EXPANSION_EDGES, category_of,
)
from stealthpath.graph import AttackGraph, Edge  # noqa: E402
from stealthpath.planners.exact_history import category_representatives  # noqa: E402
from stealthpath.risk import history_cost_fn, weight_of  # noqa: E402

# ---- parameters, taken from the frozen protocol, not re-decided here -------- #
BASE = ROOT / "data" / "goad_graph.json"
BASE_SHA = "3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2"
PROTOCOL = ROOT / "docs" / "conference_2026" / "03_BOUNDARY_PREREGISTRATION.md"
PROTOCOL_SHA_FROZEN = "d6b78678bd25a11a91c6458b8222a12d19b63d27ac714565dac8ff46a94d72c9"
ALLOWED = set(DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES)
MAX_HOPS = 20
K_LO = 1.0
K_PRIMARY = 2.0
TOL = 1e-9
# Selection seed, fixed in this file before any validation outcome was inspected.
VALIDATION_SEED = 20261129
CENSUS_DIR = ROOT / "results" / "conference_2026"
PAIRS = CENSUS_DIR / "census_pairs.csv.gz"
OUT_DIR = CENSUS_DIR / "non_switch_validation"


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---- the independent reference search -------------------------------------- #
def label_correcting_route(graph, sources, targets, cost, allowed, max_hops):
    """FIFO label-correcting Pareto (cost, hops) search returning (cost, route).

    `route` is the edge-index list of one cost-optimal witness. Returns
    (None, None) when no target is reachable within `max_hops`.

    Structural independence from the production planner: no priority queue, so
    labels are not settled in cost order and are re-expanded whenever improved;
    the search runs to queue exhaustion rather than stopping at the first popped
    target; and the optimum is selected by a final sweep over every target label.
    """
    allowed = set(allowed)
    tset = set(targets)
    reps = category_representatives(graph, allowed)

    def synth(cats):
        return tuple(reps[c] for c in sorted(cats) if c in reps)

    # Labels carry immutable integer ids. The per-state Pareto front holds ids
    # and shrinks as labels are dominated away, but `info` is append-only, so a
    # parent reference can never be invalidated by later pruning -- the bug that
    # positional parent slots would introduce here.
    front: dict[tuple, list[int]] = defaultdict(list)
    info: list[tuple] = []          # lid -> (cost, hops, parent_lid, edge_index)

    def add(key, g, h, parent, ei):
        ids = front[key]
        for lid in ids:
            if info[lid][0] <= g + 1e-12 and info[lid][1] <= h:
                return -1
        keep = [lid for lid in ids
                if not (g <= info[lid][0] + 1e-12 and h <= info[lid][1])]
        if len(keep) != len(ids):
            ids[:] = keep
        info.append((g, h, parent, ei))
        lid = len(info) - 1
        ids.append(lid)
        return lid

    q: deque = deque()
    for s in sorted(set(sources)):
        lid = add((s, frozenset()), 0.0, 0, None, -1)
        if lid >= 0:
            q.append((lid, (s, frozenset())))

    while q:
        lid, key = q.popleft()
        if lid not in front[key]:       # dominated away since it was queued
            continue
        g, h, _p, _e = info[lid]
        if h >= max_hops:
            continue
        node, cats = key
        hist = synth(cats)
        for ei in graph.out_edge_indices(node):
            e = graph.edges[ei]
            if e.rel_type not in allowed:
                continue
            nh = h + 1
            if nh > max_hops:
                continue
            ng = g + cost(graph, ei, hist)
            nkey = (e.target, cats | {category_of(e.rel_type)})
            nlid = add(nkey, ng, nh, lid, ei)
            if nlid >= 0:
                q.append((nlid, nkey))

    best = None
    for key, ids in front.items():
        if key[0] not in tset:
            continue
        for lid in ids:
            g, h, _p, _e = info[lid]
            if h > 0 and (best is None or g < best[0] - 1e-12):
                best = (g, lid)
    if best is None:
        return None, None

    # walk the parent chain back to the source
    route: list[int] = []
    lid = best[1]
    while info[lid][2] is not None:
        route.append(info[lid][3])
        lid = info[lid][2]
    route.reverse()
    return best[0], route


# ---- objective decomposition, recomputed here rather than imported ---------- #
def decompose_route(graph, route):
    """Return (B, R) for `route`: B = C_1(route), R = its repeat mass.

    Written out instead of calling `analysis.certificate.decompose` so the
    arithmetic the certificate rests on is independently reproduced. B is the
    total static weight of every step (which is exactly the route's cost at
    k = 1); R is the total static weight of the steps whose technique category
    had already appeared earlier on the route. Hence C_k = B + (k-1)R.
    """
    seen: set[str] = set()
    base = repeat = 0.0
    for ei in route:
        e = graph.edges[ei]
        w = weight_of(e.rel_type)
        c = category_of(e.rel_type)
        base += w
        if c in seen:
            repeat += w
        seen.add(c)
    return base, repeat


def perturb(view, edge_index, new_type):
    edges = list(view.edges)
    old = edges[edge_index]
    edges[edge_index] = Edge(old.source, old.target, new_type, dict(old.props))
    return AttackGraph(view.nodes, edges, provenance=dict(view.provenance))


def load_pairs():
    with gzip.open(PAIRS, "rt", newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            yield row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["sample", "exhaustive"], default="sample")
    ap.add_argument("--per-cell", type=int, default=1,
                    help="pairs drawn per stratification cell in sample mode")
    ap.add_argument("--interior-k", type=float, default=1.5,
                    help="interior penalty value checked in sample mode")
    ap.add_argument("--max-configs", type=int, default=None,
                    help="stop after this many configurations (timing probes)")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    base_sha = sha256_of(BASE)
    assert base_sha == BASE_SHA, f"frozen graph changed: {base_sha}"
    proto_sha = sha256_of(PROTOCOL)

    base = AttackGraph.load(BASE)
    view = base.with_gpo_expansion()
    targets = sorted(view.tier0_targets())
    by_name: dict[str, list[int]] = {}
    for i, n in enumerate(view.nodes):
        by_name.setdefault(n.name, []).append(i)

    # ---- population ------------------------------------------------------- #
    rows = []
    n_total = n_switch = 0
    for r in load_pairs():
        n_total += 1
        if r["genuine_switch"] == "1":
            n_switch += 1
            continue
        rows.append(r)
    print(f"pairs {n_total}  genuine switches {n_switch}  non-switch {len(rows)}",
          flush=True)

    # ---- cell definition, fixed before outcomes were seen ------------------ #
    # (entry, stratum, edge-on-baseline-route, R1>0) -- the four factors the
    # validation brief requires coverage of. Penalty-interval coverage is by
    # construction: every pair is solved at both endpoints, k=1 and k=K.
    def cell_of(r):
        return (r["entry"], r["stratum"],
                "on" if r["static_change_vs_baseline"] == "1" else "off",
                "Rpos" if float(r["R1"]) > TOL else "R0")

    cells = defaultdict(list)
    for r in rows:
        cells[cell_of(r)].append(r)

    if args.mode == "exhaustive":
        selected = rows
        selection = {"method": "exhaustive", "seed": None,
                     "cells_total": len(cells)}
    else:
        rng = random.Random(VALIDATION_SEED)
        selected = []
        for key in sorted(cells):
            pool = cells[key]
            idx = sorted(rng.sample(range(len(pool)),
                                    min(args.per_cell, len(pool))))
            selected.extend(pool[i] for i in idx)
        selection = {"method": "deterministic stratified by "
                               "(entry, stratum, edge_on_baseline_route, R1>0)",
                     "seed": VALIDATION_SEED, "per_cell": args.per_cell,
                     "cells_total": len(cells)}

    # group by configuration so each perturbed graph is built once
    by_cfg = defaultdict(list)
    for r in selected:
        by_cfg[(int(r["config_id"]), int(r["edge_index"]), r["new_type"])].append(r)
    cfg_keys = sorted(by_cfg)
    if args.max_configs:
        cfg_keys = cfg_keys[:args.max_configs]

    print(f"selected {len(selected)} pairs over {len(cfg_keys)} configurations "
          f"({len(cells)} cells)", flush=True)

    cost1 = history_cost_fn(k=K_LO)
    costK = history_cost_fn(k=K_PRIMARY)
    costM = history_cost_fn(k=args.interior_k)

    agree = 0
    disagreements = []
    cost_checked = 0
    route_class_agree = 0
    coopt_distinct_route = 0
    interior_checked = 0
    n_rows = 0
    tag = args.out or args.mode
    rows_path = OUT_DIR / f"validation_rows_{tag}.jsonl.gz"
    fh_rows = gzip.open(rows_path, "wt", encoding="utf-8")
    cover_entry = defaultdict(int)
    cover_stratum = defaultdict(int)
    cover_onroute = defaultdict(int)
    cover_rmass = defaultdict(int)

    for n_done, cfg in enumerate(cfg_keys, 1):
        cid, ei, new_type = cfg
        pv = perturb(view, ei, new_type)
        for r in by_cfg[cfg]:
            src = by_name[r["entry"]]
            g1, rt1 = label_correcting_route(pv, src, targets, cost1,
                                             ALLOWED, MAX_HOPS)
            gK, rtK = label_correcting_route(pv, src, targets, costK,
                                             ALLOWED, MAX_HOPS)
            stored1 = float(r["k1_cost"]) if r["k1_cost"] else None
            storedK = float(r["kK_cost"]) if r["kK_cost"] else None
            rec = {
                "config_id": cid, "edge_index": ei, "new_type": new_type,
                "stratum": r["stratum"], "entry": r["entry"],
                "stored_k1_cost": stored1, "stored_kK_cost": storedK,
                "ref_k1_cost": None if g1 is None else round(g1, 9),
                "ref_kK_cost": None if gK is None else round(gK, 9),
            }
            problems = []
            if (g1 is not None) != (r["feasible_k1"] == "1"):
                problems.append("feasibility_k1")
            if (gK is not None) != (r["feasible_kK"] == "1"):
                problems.append("feasibility_kK")
            if g1 is not None and stored1 is not None and abs(g1 - stored1) > 1e-6:
                problems.append("cost_k1")
            if gK is not None and storedK is not None and abs(gK - storedK) > 1e-6:
                problems.append("cost_kK")
            cost_checked += 1
            cover_entry[r["entry"]] += 1
            cover_stratum[r["stratum"]] += 1
            cover_onroute["on" if r["static_change_vs_baseline"] == "1"
                          else "off"] += 1
            cover_rmass["Rpos" if float(r["R1"] or 0) > TOL else "R0"] += 1

            if g1 is not None and gK is not None:
                b1, rp1 = decompose_route(pv, rt1)
                rec["ref_B1"] = round(b1, 9)
                rec["ref_R1"] = round(rp1, 9)
                reprice = b1 + (K_PRIMARY - 1.0) * rp1
                rec["ref_k1_route_repriced_at_K"] = round(reprice, 9)
                # the substantive non-switch claim, independent of tie-breaking:
                # the k=1 optimum is still cost-optimal at K.
                if reprice > gK + 1e-6:
                    problems.append("genuine_switch_found")
                rec["ref_no_genuine_switch"] = reprice <= gK + 1e-6
                t1 = tuple(pv.edges[x].rel_type for x in rt1)
                tK = tuple(pv.edges[x].rel_type for x in rtK)
                rec["ref_route_change"] = int(t1 != tK)
                if (t1 != tK) == (r["route_change"] == "1"):
                    route_class_agree += 1
                elif abs(reprice - gK) <= 1e-6:
                    # a different witness at equal cost is a co-optimal route,
                    # not a boundary crossing: recorded, never counted a switch
                    coopt_distinct_route += 1
                    rec["coopt_route_identity_differs"] = True
                else:
                    problems.append("route_class")
                # independent check of the stored certificate arithmetic
                rec["stored_certified"] = int(r["certified"] == "1")
                stored_reprice = (float(r["B1"]) +
                                  (K_PRIMARY - 1.0) * float(r["R1"]))
                if ((abs(stored_reprice - storedK) < 1e-6)
                        != (r["certified"] == "1")):
                    problems.append("stored_certificate_arithmetic")

                if args.mode == "sample":
                    gM, _rtM = label_correcting_route(pv, src, targets, costM,
                                                      ALLOWED, MAX_HOPS)
                    interior_checked += 1
                    rec["ref_interior_k"] = args.interior_k
                    rec["ref_interior_cost"] = None if gM is None else round(gM, 9)
                    if gM is not None:
                        ri = b1 + (args.interior_k - 1.0) * rp1
                        rec["ref_interior_k1_route_repriced"] = round(ri, 9)
                        if ri > gM + 1e-6:
                            problems.append("interior_genuine_switch")

            rec["problems"] = problems
            fh_rows.write(json.dumps(rec, sort_keys=True) + "\n")
            n_rows += 1
            if problems:
                disagreements.append(rec)
            else:
                agree += 1
        if n_done % 200 == 0:
            el = time.time() - t0
            print(f"  {n_done}/{len(cfg_keys)} configs  {el:.0f}s  "
                  f"agree {agree}  disagree {len(disagreements)}", flush=True)
        if disagreements:
            print("HALT: disagreement found; preserving results and stopping "
                  "per preregistration B11.", flush=True)
            break

    fh_rows.close()
    runtime = time.time() - t0
    verdict = ("INDEPENDENT VALIDATION PASSED" if not disagreements
               else "DISAGREEMENT - FURTHER INVESTIGATION REQUIRED")
    summary = {
        "validation": "independent non-switch reference validation",
        "verdict": verdict,
        "mode": args.mode,
        "selection": selection,
        "reference_implementation":
            "tools/validate_non_switch_reference.py::label_correcting_route",
        "reference_sha256": sha256_of(Path(__file__)),
        "base_graph_sha256": base_sha,
        "protocol_sha256": proto_sha,
        "protocol_matches_frozen": proto_sha == PROTOCOL_SHA_FROZEN,
        "population": {"pairs_total": n_total, "genuine_switches": n_switch,
                       "non_switch_pairs": len(rows)},
        "checked": {"pairs": n_rows, "configurations": len(cfg_keys),
                    "cells": len(cells),
                    "cost_comparisons": 2 * cost_checked,
                    "interior_k_checks": interior_checked},
        "coverage": {"by_entry": dict(sorted(cover_entry.items())),
                     "by_stratum": dict(sorted(cover_stratum.items())),
                     "by_edge_on_baseline_route": dict(sorted(cover_onroute.items())),
                     "by_baseline_repeat_mass": dict(sorted(cover_rmass.items()))},
        "agreement": {"pairs_fully_agreeing": agree,
                      "route_classification_agreeing": route_class_agree,
                      "co_optimal_route_identity_differs": coopt_distinct_route,
                      "disagreements": len(disagreements)},
        "disagreement_detail": disagreements[:50],
        "interior_k": args.interior_k,
        "k_endpoints": [K_LO, K_PRIMARY],
        "runtime_seconds": round(runtime, 2),
        "environment": {"python": platform.python_version(),
                        "platform": platform.platform(),
                        "machine": platform.machine()},
    }
    summary["rows_file"] = rows_path.relative_to(ROOT).as_posix()
    (OUT_DIR / f"validation_summary_{tag}.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items()
                      if k != "disagreement_detail"}, indent=2))
    return 0 if not disagreements else 1


if __name__ == "__main__":
    raise SystemExit(main())
