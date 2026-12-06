"""Pass B of the non-switch validation: interior penalty values + full factor coverage.

`tools/validate_non_switch_reference.py --mode exhaustive` (pass A) re-solves
every non-switch pair at the two penalty-interval **endpoints**, k = 1 and
k = K = 2. Two things it does not do:

1. It does not evaluate **interior** penalty values. The endpoint theorem says
   it need not -- but the point of an independent validation is to check the
   code against the claim, not to assume the claim.
2. Its stored-column stratification cannot key on *"is the perturbed edge on
   this entry's optimal route?"*, because the census did not store routes for
   non-switch pairs. That factor is only knowable after a route is computed.

This pass fixes both on a deterministic stratified sample. It **imports** the
reference search from pass A rather than restating it, so the algorithm and its
sha256 are identical in both passes.

Cells: (entry, stratum, edge-on-route, R(P*) = 0 vs > 0) -- the four factors the
validation brief requires. Selection: shuffle the non-switch population with
`VALIDATION_SEED`, scan in that order, compute the k = 1 reference route, and
admit a pair only while its cell is short of `--per-cell`. Deterministic, and
fixed before any validation outcome was inspected.

    python tools/validate_non_switch_interior.py --per-cell 3
"""
from __future__ import annotations

import argparse
import gzip
import json
import platform
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from stealthpath.graph import AttackGraph  # noqa: E402
from stealthpath.risk import history_cost_fn  # noqa: E402
from validate_non_switch_reference import (  # noqa: E402
    ALLOWED, BASE, BASE_SHA, K_LO, K_PRIMARY, MAX_HOPS, OUT_DIR, TOL,
    VALIDATION_SEED, decompose_route, label_correcting_route, load_pairs,
    perturb, sha256_of,
)

REF_FILE = ROOT / "tools" / "validate_non_switch_reference.py"
# Interior points of [1, K]. Chosen as the simple quarter grid, before outcomes
# were seen; the census's own 15-point grid used a finer mesh on 2,084 pairs.
INTERIOR_K = (1.25, 1.5, 1.75)
# Scan bound for cell filling. On-route pairs are 2,452 of 426,384, so the rare
# cells cannot all be filled in a short scan; pass A covers them exhaustively.
SCAN_BOUND = 100_000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-cell", type=int, default=3)
    ap.add_argument("--out", default="interior")
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    base_sha = sha256_of(BASE)
    assert base_sha == BASE_SHA, f"frozen graph changed: {base_sha}"

    view = AttackGraph.load(BASE).with_gpo_expansion()
    targets = sorted(view.tier0_targets())
    by_name: dict[str, list[int]] = {}
    for i, n in enumerate(view.nodes):
        by_name.setdefault(n.name, []).append(i)

    rows = [r for r in load_pairs() if r["genuine_switch"] != "1"]
    rng = random.Random(VALIDATION_SEED)
    order = list(range(len(rows)))
    rng.shuffle(order)

    cost = {K_LO: history_cost_fn(k=K_LO), K_PRIMARY: history_cost_fn(k=K_PRIMARY)}
    for kk in INTERIOR_K:
        cost[kk] = history_cost_fn(k=kk)

    filled: dict[tuple, int] = defaultdict(int)
    selected = []
    scanned = 0
    cache_cfg = None
    pv = None
    # one pass in shuffled order; a pair is admitted only if its cell is short
    for oi in order:
        r = rows[oi]
        cfg = (int(r["edge_index"]), r["new_type"])
        if cfg != cache_cfg:
            pv = perturb(view, cfg[0], cfg[1])
            cache_cfg = cfg
        src = by_name[r["entry"]]
        g1, rt1 = label_correcting_route(pv, src, targets, cost[K_LO],
                                         ALLOWED, MAX_HOPS)
        scanned += 1
        if g1 is None:
            continue
        b1, rp1 = decompose_route(pv, rt1)
        cell = (r["entry"], r["stratum"],
                "on" if cfg[0] in set(rt1) else "off",
                "Rpos" if rp1 > TOL else "R0")
        if filled[cell] >= args.per_cell:
            continue
        filled[cell] += 1
        selected.append((r, cell, g1, b1, rp1, rt1))
        if scanned > SCAN_BOUND:       # hard bound; rare cells may stay short
            break

    print(f"scanned {scanned} pairs, selected {len(selected)} over "
          f"{len(filled)} cells", flush=True)

    selected.sort(key=lambda t: (int(t[0]['edge_index']), t[0]['new_type'], t[0]['entry']))
    checked = []
    disagreements = []
    cache_cfg = None
    for r, cell, g1, b1, rp1, rt1 in selected:
        cfg = (int(r["edge_index"]), r["new_type"])
        if cfg != cache_cfg:
            pv = perturb(view, cfg[0], cfg[1])
            cache_cfg = cfg
        src = by_name[r["entry"]]
        rec = {"config_id": int(r["config_id"]), "edge_index": cfg[0],
               "new_type": cfg[1], "entry": r["entry"], "stratum": r["stratum"],
               "cell": list(cell), "ref_k1_cost": round(g1, 9),
               "ref_B1": round(b1, 9), "ref_R1": round(rp1, 9),
               "edge_on_reference_route": cell[2] == "on", "interior": {}}
        problems = []
        for kk in (K_PRIMARY,) + INTERIOR_K:
            gk, rtk = label_correcting_route(pv, src, targets, cost[kk],
                                             ALLOWED, MAX_HOPS)
            reprice = b1 + (kk - 1.0) * rp1
            entry = {"ref_optimum": None if gk is None else round(gk, 9),
                     "k1_route_repriced": round(reprice, 9)}
            if gk is None:
                problems.append(f"infeasible_at_{kk}")
            else:
                entry["k1_route_still_optimal"] = reprice <= gk + 1e-6
                if reprice > gk + 1e-6:
                    problems.append(f"genuine_switch_at_{kk}")
                if kk == K_PRIMARY and abs(gk - float(r["kK_cost"])) > 1e-6:
                    problems.append("cost_kK_vs_stored")
            rec["interior"][str(kk)] = entry
        rec["problems"] = problems
        checked.append(rec)
        if problems:
            disagreements.append(rec)

    runtime = time.time() - t0
    cov = defaultdict(lambda: defaultdict(int))
    for rec in checked:
        cov["entry"][rec["cell"][0]] += 1
        cov["stratum"][rec["cell"][1]] += 1
        cov["edge_on_route"][rec["cell"][2]] += 1
        cov["repeat_mass"][rec["cell"][3]] += 1
    summary = {
        "validation": "non-switch validation pass B: interior penalty values",
        "verdict": ("INDEPENDENT VALIDATION PASSED" if not disagreements
                    else "DISAGREEMENT - FURTHER INVESTIGATION REQUIRED"),
        "selection": {
            "method": "deterministic stratified: shuffle the non-switch "
                      "population with the seed, scan in that order, admit a "
                      "pair while its (entry, stratum, edge-on-route, R>0) "
                      "cell is short of per_cell",
            "seed": VALIDATION_SEED, "per_cell": args.per_cell,
            "pairs_scanned": scanned, "cells_filled": len(filled),
        },
        "reference_implementation":
            "tools/validate_non_switch_reference.py::label_correcting_route "
            "(imported, not restated)",
        "reference_sha256": sha256_of(REF_FILE),
        "driver_sha256": sha256_of(Path(__file__)),
        "base_graph_sha256": base_sha,
        "k_values_checked": [K_LO, K_PRIMARY] + list(INTERIOR_K),
        "checked": {"pairs": len(checked),
                    "search_solves": len(checked) * (2 + len(INTERIOR_K))},
        "coverage": {k: dict(sorted(v.items())) for k, v in cov.items()},
        "agreement": {"pairs_fully_agreeing": len(checked) - len(disagreements),
                      "disagreements": len(disagreements)},
        "disagreement_detail": disagreements[:50],
        "runtime_seconds": round(runtime, 2),
        "environment": {"python": platform.python_version(),
                        "platform": platform.platform(),
                        "machine": platform.machine()},
    }
    (OUT_DIR / f"validation_summary_{args.out}.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    with gzip.open(OUT_DIR / f"validation_rows_{args.out}.jsonl.gz", "wt",
                   encoding="utf-8") as fh:
        for rec in checked:
            fh.write(json.dumps(rec, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in summary.items()
                      if k != "disagreement_detail"}, indent=2))
    return 0 if not disagreements else 1


if __name__ == "__main__":
    raise SystemExit(main())
