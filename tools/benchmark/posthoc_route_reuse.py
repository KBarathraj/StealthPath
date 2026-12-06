"""POST-HOC, NOT PREREGISTERED. Written 2026-12-05 after C4 results were seen.

Question it answers: when the replayed Q-policy is optimal on a perturbed C4
case, is that learning, or did the perturbation simply not move the optimum?
The control is the cheapest possible "generalisation": take the exact optimal
route on the *unperturbed* graph and reuse it verbatim on each perturbed graph.
No learning, no search per query. If this control matches replay, the C4-R
generalisation rate measures route invariance under C4, not the learner.

Reads c4_replay.jsonl.gz for the exact perturbed optima (computed by S1 in the
registered run); writes only to run1/posthoc/ and refuses to overwrite.

    python -m tools.benchmark.posthoc_route_reuse
"""
from __future__ import annotations

import gzip
import json
from collections import Counter

from stealthpath.planners.exact_history import exact_history_search
from stealthpath.risk import history_cost_fn
from tools.benchmark import cases as C
from tools.benchmark import run_benchmark as RB
from tools.benchmark.exact_cost import exact_cost, validate_route
from tools.robustness import frame as F


def main() -> None:
    out_dir = RB.OUT / "posthoc"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / "route_reuse.json"
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")

    RB._init()
    W = RB._W
    view, T, table, cat = W["view"], W["targets"], W["table"], W["cat"]
    frame = F.load_census_frame({n: i for n, i in W["entries"]})
    cfg_of = {cid: (ei, nt) for cid, ei, nt in frame.configs}
    del frame
    perts = C.c4_perturbations()
    pv_of = {cid: F.perturb(view, *cfg_of[cid]) for cid in perts}

    base_route = {}
    for name, src in W["entries"]:
        for k in C.KS:
            p = exact_history_search(view, [src], T, history_cost_fn(table, k),
                                     allowed_rel_types=F.ALLOWED, max_hops=F.MAX_HOPS)
            base_route[(name, k)] = (src, p.edges)

    # Replay outcome per case: seeds were verified to agree on every case, so seed 0 stands for all.
    replay = {}
    with gzip.open(RB.OUT / "c4_replay.jsonl.gz", "rt", encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            if r["seed"] == 0:
                replay[(r["config_id"], r["entry"], r["k"])] = r

    tally = Counter()
    disagreements = []
    for (cid, name, k), r in sorted(replay.items()):
        src, edges = base_route[(name, k)]
        o = r["opt"]
        ok, why = validate_route(pv_of[cid], src, edges, T, F.ALLOWED, F.MAX_HOPS)
        if ok and o is not None:
            e = exact_cost(pv_of[cid], edges, table, k, cat)
            reuse_ok = (e - o) / o <= 0.01 if o else e == 0
        else:
            reuse_ok = False
        replay_ok = bool(r["success"]) and r["gap"] is not None and r["gap"] <= 0.01
        tally[(replay_ok, reuse_ok)] += 1
        if replay_ok != reuse_ok:
            disagreements.append({"config_id": cid, "entry": name, "k": k,
                                  "replay_ok": replay_ok, "reuse_ok": reuse_ok,
                                  "reuse_invalid": None if ok else why})

    n = sum(tally.values())
    res = {
        "status": "POST-HOC, not preregistered; written after C4 results were seen",
        "cases": n,
        "base_route_reuse_gap_le_1pct": sum(v for (a, b), v in tally.items() if b),
        "replay_gap_le_1pct": sum(v for (a, b), v in tally.items() if a),
        "both_ok": tally[(True, True)], "replay_only": tally[(True, False)],
        "reuse_only": tally[(False, True)], "neither": tally[(False, False)],
        "disagreements": disagreements,
    }
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print({k: v for k, v in res.items() if k != "disagreements"})


if __name__ == "__main__":
    main()
