"""Resume (and parallelise) the exhaustive non-switch validation.

Why this file exists rather than a flag on the original. The first exhaustive
run was single-process and was killed by a session teardown after 178,333 of
426,300 pairs, leaving a truncated gzip tail but no unparsable row. Adding resume
logic to `validate_non_switch_reference.py` would change that file's sha256 --
the hash the already-validated rows were produced under. So the reference search
is **imported unchanged** and only the driver is new.

What it does differently: nothing, per pair. Same reference, same objective, same
checks, same tolerances. It only (a) skips `(config_id, entry)` pairs already
present in a prior shard and (b) spreads configurations over worker processes.
Each pair is independent, so parallelism changes no result; chunks are submitted
and written in deterministic order.

`--verify-overlap N` re-validates N configurations that the earlier run already
covered and asserts this driver's verdicts match the stored ones, which is the
guard against the two drivers having drifted apart.

    python tools/validate_non_switch_resume.py --repair          # rewrite part1
    python tools/validate_non_switch_resume.py --verify-overlap 40
    python tools/validate_non_switch_resume.py --workers 12
"""
from __future__ import annotations

import argparse
import gzip
import json
import multiprocessing as mp
import platform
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
    ALLOWED, BASE, BASE_SHA, K_LO, K_PRIMARY, MAX_HOPS, OUT_DIR, PROTOCOL,
    PROTOCOL_SHA_FROZEN, decompose_route, label_correcting_route, load_pairs,
    perturb, sha256_of,
)

REF_FILE = ROOT / "tools" / "validate_non_switch_reference.py"
TRUNCATED = OUT_DIR / "validation_rows_exhaustive.jsonl.gz"
PART1 = OUT_DIR / "validation_rows_exhaustive_part1.jsonl.gz"
PART2 = OUT_DIR / "validation_rows_exhaustive_part2.jsonl.gz"
PROGRESS = OUT_DIR / "validation_progress_exhaustive.json"
SUMMARY = OUT_DIR / "validation_summary_exhaustive.json"

_W: dict = {}


def _init_worker():
    """One graph parse per process; the view is read-only afterwards."""
    view = AttackGraph.load(BASE).with_gpo_expansion()
    by_name: dict[str, list[int]] = {}
    for i, n in enumerate(view.nodes):
        by_name.setdefault(n.name, []).append(i)
    _W["view"] = view
    _W["targets"] = sorted(view.tier0_targets())
    _W["by_name"] = by_name
    _W["cost1"] = history_cost_fn(k=K_LO)
    _W["costK"] = history_cost_fn(k=K_PRIMARY)


def check_pair(pv, targets, src, r):
    """The per-pair comparison. Mirrors pass A's checks exactly.

    Kept as one function so `--verify-overlap` can prove it agrees with the rows
    the earlier driver wrote.
    """
    cid = int(r["config_id"])
    ei = int(r["edge_index"])
    g1, rt1 = label_correcting_route(pv, src, targets, _W["cost1"],
                                     ALLOWED, MAX_HOPS)
    gK, rtK = label_correcting_route(pv, src, targets, _W["costK"],
                                     ALLOWED, MAX_HOPS)
    stored1 = float(r["k1_cost"]) if r["k1_cost"] else None
    storedK = float(r["kK_cost"]) if r["kK_cost"] else None
    rec = {"config_id": cid, "edge_index": ei, "new_type": r["new_type"],
           "stratum": r["stratum"], "entry": r["entry"],
           "stored_k1_cost": stored1, "stored_kK_cost": storedK,
           "ref_k1_cost": None if g1 is None else round(g1, 9),
           "ref_kK_cost": None if gK is None else round(gK, 9)}
    problems = []
    if (g1 is not None) != (r["feasible_k1"] == "1"):
        problems.append("feasibility_k1")
    if (gK is not None) != (r["feasible_kK"] == "1"):
        problems.append("feasibility_kK")
    if g1 is not None and stored1 is not None and abs(g1 - stored1) > 1e-6:
        problems.append("cost_k1")
    if gK is not None and storedK is not None and abs(gK - storedK) > 1e-6:
        problems.append("cost_kK")
    coopt = False
    route_agrees = False
    if g1 is not None and gK is not None:
        b1, rp1 = decompose_route(pv, rt1)
        rec["ref_B1"] = round(b1, 9)
        rec["ref_R1"] = round(rp1, 9)
        reprice = b1 + (K_PRIMARY - 1.0) * rp1
        rec["ref_k1_route_repriced_at_K"] = round(reprice, 9)
        if reprice > gK + 1e-6:
            problems.append("genuine_switch_found")
        rec["ref_no_genuine_switch"] = reprice <= gK + 1e-6
        rec["ref_edge_on_reference_route"] = ei in set(rt1)
        t1 = tuple(pv.edges[x].rel_type for x in rt1)
        tK = tuple(pv.edges[x].rel_type for x in rtK)
        rec["ref_route_change"] = int(t1 != tK)
        if (t1 != tK) == (r["route_change"] == "1"):
            route_agrees = True
        elif abs(reprice - gK) <= 1e-6:
            coopt = True
            rec["coopt_route_identity_differs"] = True
        else:
            problems.append("route_class")
        rec["stored_certified"] = int(r["certified"] == "1")
        stored_reprice = float(r["B1"]) + (K_PRIMARY - 1.0) * float(r["R1"])
        if (abs(stored_reprice - storedK) < 1e-6) != (r["certified"] == "1"):
            problems.append("stored_certificate_arithmetic")
    rec["problems"] = problems
    return rec, route_agrees, coopt


def _run_chunk(chunk):
    """chunk: list of (edge_index, new_type, [csv rows]).  Returns rows."""
    view, targets, by_name = _W["view"], _W["targets"], _W["by_name"]
    out = []
    for ei, new_type, rows in chunk:
        pv = perturb(view, ei, new_type)
        for r in rows:
            rec, ragree, coopt = check_pair(pv, targets, by_name[r["entry"]], r)
            rec["_ragree"] = ragree
            rec["_coopt"] = coopt
            out.append(rec)
    return out


def read_shard(path):
    """Tolerant reader: a truncated gzip tail yields the rows that are intact."""
    rows = []
    if not path.exists():
        return rows
    try:
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
    except EOFError:
        pass                     # truncated writer; keep what parsed
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--chunk", type=int, default=8,
                    help="configurations per task")
    ap.add_argument("--repair", action="store_true",
                    help="rewrite the truncated shard as part1 and exit")
    ap.add_argument("--verify-overlap", type=int, default=0,
                    help="re-validate this many already-covered configurations")
    args = ap.parse_args()

    t0 = time.time()
    base_sha = sha256_of(BASE)
    assert base_sha == BASE_SHA, f"frozen graph changed: {base_sha}"

    # ---- repair: the truncated gzip tail, rewritten losslessly ------------- #
    if args.repair:
        rows = read_shard(TRUNCATED)
        with gzip.open(PART1, "wt", encoding="utf-8") as fh:
            for r in rows:
                fh.write(json.dumps(r, sort_keys=True) + "\n")
        print(f"part1 written: {len(rows)} rows from the truncated shard")
        return 0

    part1 = read_shard(PART1) or read_shard(TRUNCATED)
    done = {(r["config_id"], r["entry"]) for r in part1}
    prior_problems = [r for r in part1 if r.get("problems")]
    print(f"prior shard: {len(part1)} rows, {len(prior_problems)} with problems",
          flush=True)

    all_rows = [r for r in load_pairs()]
    n_total = len(all_rows)
    non_switch = [r for r in all_rows if r["genuine_switch"] != "1"]
    del all_rows
    n_switch = n_total - len(non_switch)

    by_cfg = defaultdict(list)
    for r in non_switch:
        by_cfg[(int(r["edge_index"]), r["new_type"])].append(r)
    cfg_keys = sorted(by_cfg)

    if args.verify_overlap:
        covered = sorted({(int(r["edge_index"]), r["new_type"])
                          for r in non_switch
                          if (int(r["config_id"]), r["entry"]) in done})
        step = max(1, len(covered) // args.verify_overlap)
        pick = covered[::step][:args.verify_overlap]
        stored = {(r["config_id"], r["entry"]): r for r in part1}
        _init_worker()
        mism = 0
        checked = 0
        for ei, nt in pick:
            pv = perturb(_W["view"], ei, nt)
            for r in by_cfg[(ei, nt)]:
                key = (int(r["config_id"]), r["entry"])
                if key not in stored:
                    continue
                rec, _ra, _co = check_pair(pv, _W["targets"],
                                           _W["by_name"][r["entry"]], r)
                old = stored[key]
                checked += 1
                for f in ("ref_k1_cost", "ref_kK_cost", "ref_B1", "ref_R1",
                          "ref_route_change", "problems"):
                    if rec.get(f) != old.get(f):
                        mism += 1
                        print(f"  MISMATCH {key} {f}: "
                              f"{rec.get(f)!r} vs {old.get(f)!r}")
                        break
        print(f"overlap verification: {checked} pairs over {len(pick)} "
              f"configurations, {mism} mismatches")
        return 0 if mism == 0 else 1

    todo = []
    for key in cfg_keys:
        rows = [r for r in by_cfg[key]
                if (int(r["config_id"]), r["entry"]) not in done]
        if rows:
            todo.append((key[0], key[1], rows))
    n_todo = sum(len(t[2]) for t in todo)
    print(f"non-switch {len(non_switch)}  already done {len(done)}  "
          f"to do {n_todo} over {len(todo)} configurations", flush=True)

    chunks = [todo[i:i + args.chunk] for i in range(0, len(todo), args.chunk)]
    agree = len(part1) - len(prior_problems)
    ragree = sum(1 for r in part1 if r.get("ref_route_change") is not None
                 and not r.get("coopt_route_identity_differs"))
    coopt = sum(1 for r in part1 if r.get("coopt_route_identity_differs"))
    disagreements = list(prior_problems)
    n_rows = len(part1)
    on_route = defaultdict(int)
    for r in part1:
        if "ref_edge_on_reference_route" in r:
            on_route["on" if r["ref_edge_on_reference_route"] else "off"] += 1

    fh2 = gzip.open(PART2, "at", encoding="utf-8")
    halted = False
    with mp.Pool(args.workers, initializer=_init_worker) as pool:
        for i, out in enumerate(pool.imap(_run_chunk, chunks), 1):
            for rec in out:
                ra = rec.pop("_ragree")
                co = rec.pop("_coopt")
                fh2.write(json.dumps(rec, sort_keys=True) + "\n")
                n_rows += 1
                if rec["problems"]:
                    disagreements.append(rec)
                else:
                    agree += 1
                ragree += int(ra)
                coopt += int(co)
                if "ref_edge_on_reference_route" in rec:
                    on_route["on" if rec["ref_edge_on_reference_route"]
                             else "off"] += 1
            if i % 50 == 0 or i == len(chunks):
                el = time.time() - t0
                print(f"  chunk {i}/{len(chunks)}  rows {n_rows}  {el:.0f}s  "
                      f"agree {agree}  disagree {len(disagreements)}", flush=True)
                PROGRESS.write_text(json.dumps(
                    {"rows": n_rows, "agree": agree,
                     "disagreements": len(disagreements),
                     "chunks_done": i, "chunks_total": len(chunks),
                     "elapsed_seconds": round(el, 1)}, indent=2) + "\n",
                    encoding="utf-8")
            if disagreements:
                print("HALT: disagreement found; preserving results and "
                      "stopping per preregistration B11.", flush=True)
                pool.terminate()
                halted = True
                break
    fh2.close()

    runtime = time.time() - t0
    complete = n_rows == len(non_switch) and not halted
    verdict = ("INDEPENDENT VALIDATION PASSED" if complete and not disagreements
               else "VALIDATION PASSED WITH LIMITED COVERAGE"
               if not disagreements
               else "DISAGREEMENT - FURTHER INVESTIGATION REQUIRED")
    summary = {
        "validation": "independent non-switch reference validation (pass A)",
        "verdict": verdict,
        "mode": "exhaustive",
        "exhaustive_complete": complete,
        "selection": {"method": "exhaustive", "seed": None},
        "reference_implementation":
            "tools/validate_non_switch_reference.py::label_correcting_route",
        "reference_sha256": sha256_of(REF_FILE),
        "resume_driver": "tools/validate_non_switch_resume.py",
        "resume_driver_sha256": sha256_of(Path(__file__)),
        "base_graph_sha256": base_sha,
        "protocol_sha256": sha256_of(PROTOCOL),
        "protocol_matches_frozen": sha256_of(PROTOCOL) == PROTOCOL_SHA_FROZEN,
        "population": {"pairs_total": n_total, "genuine_switches": n_switch,
                       "non_switch_pairs": len(non_switch)},
        "checked": {"pairs": n_rows, "cost_comparisons": 2 * n_rows,
                    "configurations": len(cfg_keys),
                    "pairs_in_first_run": len(part1),
                    "pairs_in_resumed_run": n_rows - len(part1)},
        "coverage": {"by_edge_on_reference_route": dict(sorted(on_route.items()))},
        "agreement": {"pairs_fully_agreeing": agree,
                      "route_classification_agreeing": ragree,
                      "co_optimal_route_identity_differs": coopt,
                      "disagreements": len(disagreements)},
        "disagreement_detail": disagreements[:50],
        "k_endpoints": [K_LO, K_PRIMARY],
        "runtime_seconds_resumed_run": round(runtime, 2),
        "workers": args.workers,
        "rows_files": [PART1.name, PART2.name],
        "environment": {"python": platform.python_version(),
                        "platform": platform.platform(),
                        "machine": platform.machine()},
    }
    SUMMARY.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n",
                       encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items()
                      if k != "disagreement_detail"}, indent=2))
    return 0 if not disagreements else 1


if __name__ == "__main__":
    mp.freeze_support()
    raise SystemExit(main())
