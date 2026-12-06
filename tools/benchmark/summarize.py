"""Summaries and decision rules for the Option 2 benchmark (prereg §8-§9).

Reads only the run directory, computes every reported figure, and writes
`summary.json` and `comparison_tables.md`. No number in the report is typed by
hand: the tables are generated here.
"""
from __future__ import annotations

import csv
import gzip
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

KS = ("1.2", "2.0")
THRESH = 0.05                 # prereg §8: >= 5% on both median and p95
SOLVERS = ["S1", "S2_query", "S2_amortised", "S2_cold", "S3", "S4"]


def q(xs, p):
    """Nearest-rank percentile (registered: no interpolation)."""
    xs = sorted(xs)
    if not xs:
        return None
    return xs[max(0, math.ceil(p / 100 * len(xs)) - 1)]


def stats(xs):
    xs = list(xs)
    if not xs:
        return None
    return {"n": len(xs), "mean": statistics.fmean(xs), "median": q(xs, 50),
            "p95": q(xs, 95), "max": max(xs), "min": min(xs)}


def beats(a, b):
    return (a["median"] <= (1 - THRESH) * b["median"]
            and a["p95"] <= (1 - THRESH) * b["p95"])


def _jsonl(p: Path):
    with gzip.open(p, "rt", encoding="utf-8") as fh:
        for line in fh:
            yield json.loads(line)


def summarize(run: Path) -> dict:
    out: dict = {}

    # ---------------- C0 ----------------
    c0 = json.loads((run / "c0.json").read_text())
    out["C0"] = {"passed": c0["passed"], "cases": len(c0["rows"]),
                 "B1_zero_regret": sum(1 for r in c0["rows"] if r.get("B1_regret") == 0),
                 "B2_zero_regret": sum(1 for r in c0["rows"] if r.get("B2_regret") == 0),
                 "B1_regret": stats(r["B1_regret"] / 100 for r in c0["rows"]),
                 "B2_regret": stats(r["B2_regret"] / 100 for r in c0["rows"])}

    # ---------------- C1 ----------------
    c1 = json.loads((run / "c1_summary.json").read_text())
    cnt = {t: defaultdict(list) for t in ("S1", "S2", "S3")}
    ratio, s2_le_s1, n, feas, binds = [], 0, 0, 0, 0
    same = defaultdict(int)
    binds_keys = set()
    with gzip.open(run / "c1_cases.csv.gz", "rt", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            n += 1
            feas += int(r["feasible"])
            if r["cap_binds"] == "1":
                binds += 1
                binds_keys.add((int(r["config_id"]), r["entry"], r["k"]))
            for s in ("S2", "S3", "S4"):
                same[s] += int(r[f"same_witness_{s}"])
            for t in cnt:
                for c in ("expanded", "generated", "popped", "kept", "max_queue"):
                    cnt[t][c].append(int(r[f"{t}_{c}"]))
            e1, e2 = int(r["S1_expanded"]), int(r["S2_expanded"])
            s2_le_s1 += e2 <= e1
            if e1:
                ratio.append(e2 / e1)
    out["C1"] = {"passed": c1["passed"], "rows": n, "feasible": feas,
                 "cap_binds": binds, "same_witness_as_S1": dict(same),
                 "counters": {t: {c: stats(v) for c, v in d.items()} for t, d in cnt.items()},
                 "S2_expanded_le_S1_fraction": s2_le_s1 / n,
                 "S2_over_S1_expanded_ratio": stats(ratio)}
    pre = json.loads((run / "c1_heuristic_pre_ns.json").read_text())
    out["C1"]["S2_pre_ms"] = stats(v / 1e6 for v in pre.values())

    # ---------------- C2 timing ----------------
    per = defaultdict(list)
    per_k = {k: defaultdict(list) for k in KS}
    for r in _jsonl(run / "c2_timing.jsonl.gz"):
        t = {n_: statistics.median(v) / 1e6 for n_, v in r["times_ns"].items()}
        for k in KS:
            vals = {"S1": t[f"S1@{float(k)}"], "S2_query": t[f"S2q@{float(k)}"],
                    "S2_amortised": t[f"S2q@{float(k)}"] + t["S2_pre"] / 48,
                    "S2_cold": t[f"S2q@{float(k)}"] + t["S2_pre"],
                    "S3": t[f"S3@{float(k)}"], "S4": t[f"S4@{float(k)}"]}
            for s, v in vals.items():
                per[s].append(v)
                per_k[k][s].append(v)
        per["S2_pre"].append(t["S2_pre"])
    timing = {s: stats(v) for s, v in per.items()}
    out["C2_timing_ms"] = timing
    out["C2_timing_ms_by_k"] = {k: {s: stats(v) for s, v in d.items()} for k, d in per_k.items()}
    out["C2_pairwise_beats"] = {a: {b: beats(timing[a], timing[b])
                                    for b in SOLVERS if b != a} for a in SOLVERS}
    exact_rank = ["S1", "S2_amortised", "S3", "S4"]
    out["C2_fastest_exact_amortised"] = [a for a in exact_rank
                                         if all(beats(timing[a], timing[b])
                                                for b in exact_rank if b != a)]
    exact_cold = ["S1", "S2_cold", "S3", "S4"]
    out["C2_fastest_exact_cold"] = [a for a in exact_cold
                                    if all(beats(timing[a], timing[b])
                                           for b in exact_cold if b != a)]
    out["C2_lowest_p95"] = min(exact_rank, key=lambda s: timing[s]["p95"])

    # ---------------- C2 counts / baselines ----------------
    s4 = defaultdict(list)
    base = {f"{b}@{k}": [] for b in ("B1", "B2") for k in KS}
    for r in _jsonl(run / "c2_counts.jsonl.gz"):
        for k in KS:
            for c, v in r[f"S4@{float(k)}"].items():
                s4[c].append(v)
            for b in ("B1", "B2"):
                v = r.get(f"{b}_regret@{float(k)}")
                if v is not None:
                    base[f"{b}@{k}"].append(v / 100)
    out["C2_S4_counters"] = {c: stats(v) for c, v in s4.items()}
    out["C2_baselines_regret"] = {
        key: {**stats(v), "zero_regret_fraction": sum(x == 0 for x in v) / len(v)}
        for key, v in base.items() if v}

    # ---------------- memory ----------------
    mem = defaultdict(list)
    for r in _jsonl(run / "memory.jsonl.gz"):
        for n_, v in r["peak_bytes"].items():
            mem[n_].append(v / 1024)
    out["memory_kib"] = {n_: stats(v) for n_, v in mem.items()}

    # ---------------- C3 ----------------
    c3 = list(_jsonl(run / "c3_training.jsonl.gz"))
    by = defaultdict(list)
    for r in c3:
        by[(r["entry"], r["k"])].append(r)
    per_case = {}
    for (e, k), rs in by.items():
        gaps = [r["gap"] for r in rs if r["success"]]
        per_case[f"{e}@{k}"] = {
            "success": sum(r["success"] for r in rs),
            "optimal": sum(1 for r in rs if r["success"] and r["gap"] == 0),
            "gap_mean": statistics.fmean(gaps) if gaps else None,
            "gap_sd": statistics.pstdev(gaps) if len(gaps) > 1 else 0.0 if gaps else None,
            "gap_max": max(gaps) if gaps else None}
    out["C3"] = {"runs": len(c3), "success": sum(r["success"] for r in c3),
                 "optimal": sum(1 for r in c3 if r["success"] and r["gap"] == 0),
                 "converged": sum(1 for r in c3 if r["converged"]),
                 "train_s": stats(r["train_ns"] / 1e9 for r in c3),
                 "q_size": stats(r["q_size"] for r in c3),
                 "per_case": per_case,
                 "memory": json.loads((run / "c3_memory.json").read_text())}

    # ---------------- C4 replay ----------------
    rr = list(_jsonl(run / "c4_replay.jsonl.gz"))

    def c4stats(rows):
        ok1 = sum(1 for r in rows if r["success"] and r["gap"] <= 0.01)
        return {"cases": len(rows), "success": sum(r["success"] for r in rows),
                "gap_le_1pct": ok1, "gap_le_1pct_fraction": ok1 / len(rows),
                "optimal": sum(1 for r in rows if r["success"] and r["gap"] == 0),
                "gap_among_successes": stats(r["gap"] for r in rows if r["success"])}

    amort = [r["train_ns"] / 200 + r["replay_ns"] + r["ctx_ns"] / 48 for r in rr]
    s1q = [r["s1_ns"] for r in rr]
    out["C4_replay"] = {**c4stats(rr),
                        "by_k": {k: c4stats([r for r in rr if str(r["k"]) == k]) for k in KS},
                        "by_seed": {s: c4stats([r for r in rr if r["seed"] == s])
                                    for s in range(5)},
                        "cap_binds_cases": c4stats([r for r in rr if (r["config_id"], r["entry"], str(r["k"])) in binds_keys]) if any((r["config_id"], r["entry"], str(r["k"])) in binds_keys for r in rr) else None,
                        "amortised_query_ms": stats(x / 1e6 for x in amort),
                        "replay_only_ms": stats(r["replay_ns"] / 1e6 for r in rr),
                        "S1_query_ms_same_cases": stats(x / 1e6 for x in s1q)}
    r3 = out["C4_replay"]
    out["rule3_competitive"] = (r3["gap_le_1pct_fraction"] >= 0.95 and
                                r3["amortised_query_ms"]["median"] <
                                r3["S1_query_ms_same_cases"]["median"])

    # ---------------- C4 warm start ----------------
    ww = list(_jsonl(run / "c4_warmstart.jsonl.gz"))
    out["C4_warmstart"] = {
        m: {**c4stats([r for r in ww if r["mode"] == m]),
            "train_ms": stats(r["train_ns"] / 1e6 for r in ww if r["mode"] == m),
            "S1_query_ms_same_cases": stats(r["s1_ns"] / 1e6 for r in ww if r["mode"] == m)}
        for m in ("warm", "cold")}

    (run / "summary.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    (run / "comparison_tables.md").write_text(_tables(out), encoding="utf-8")
    return out


def _f(x, d=3):
    return "—" if x is None else f"{x:.{d}f}"


def _tables(s) -> str:
    t = s["C2_timing_ms"]
    m = s["memory_kib"]
    c = s["C1"]["counters"]
    L = ["# Comparison tables (generated by tools/benchmark/summarize.py)", "",
         "## Exact solvers: same objective, C2 timing (ms per solve, 10,000 solves)", "",
         "| solver | median | p95 | mean | labels expanded (C1 median / mean) | peak memory KiB (median) |",
         "|---|---|---|---|---|---|"]
    mem_key = {"S1": "S1@1.2", "S2_query": "S2q@1.2", "S3": "S3@1.2", "S4": "S4@1.2"}
    exp_key = {"S1": "S1", "S2_query": "S2", "S3": "S3"}
    for sname in SOLVERS:
        e = c.get(exp_key.get(sname, ""), {}).get("expanded") if sname in exp_key else None
        ex = f"{_f(e['median'], 0)} / {_f(e['mean'], 1)}" if e else (
            "layer states (C2): " + _f(s["C2_S4_counters"]["expanded"]["median"], 0)
            if sname == "S4" else "as S2_query")
        mm = m.get(mem_key.get(sname, ""), None)
        L.append(f"| {sname} | {_f(t[sname]['median'])} | {_f(t[sname]['p95'])} | "
                 f"{_f(t[sname]['mean'])} | {ex} | {_f(mm['median'], 1) if mm else '—'} |")
    L += ["", f"S2 heuristic precompute: median {_f(t['S2_pre']['median'])} ms per "
          f"configuration (shared by 48 queries).", "",
          f"Fastest exact (amortised accounting, ≥5% on median and p95): "
          f"{s['C2_fastest_exact_amortised'] or 'none (no solver beats all others)'}; "
          f"cold accounting: {s['C2_fastest_exact_cold'] or 'none'}; "
          f"lowest p95: {s['C2_lowest_p95']}.", "",
          "## Objective baselines (not entrants): C_k regret of their routes, C2", "",
          "| baseline | k | median regret | mean | max | zero-regret fraction |",
          "|---|---|---|---|---|---|"]
    for key, v in s["C2_baselines_regret"].items():
        b, k = key.split("@")
        L.append(f"| {b} | {k} | {_f(v['median'], 2)} | {_f(v['mean'], 2)} | "
                 f"{_f(v['max'], 2)} | {_f(v['zero_regret_fraction'])} |")
    r = s["C4_replay"]
    L += ["", "## Learning vs solving (S5)", "",
          f"C3 training: {s['C3']['optimal']}/{s['C3']['runs']} runs optimal on their "
          f"training case; median train {_f(s['C3']['train_s']['median'], 2)} s.", "",
          "| C4 | cases | success | gap ≤ 1% | optimal | median per-query ms | S1 median ms (same cases) |",
          "|---|---|---|---|---|---|---|",
          f"| replay (amortised) | {r['cases']} | {r['success']} | {r['gap_le_1pct']} | "
          f"{r['optimal']} | {_f(r['amortised_query_ms']['median'])} | "
          f"{_f(r['S1_query_ms_same_cases']['median'])} |"]
    for mode, v in s["C4_warmstart"].items():
        L.append(f"| {mode} 5k episodes | {v['cases']} | {v['success']} | {v['gap_le_1pct']} | "
                 f"{v['optimal']} | {_f(v['train_ms']['median'])} | "
                 f"{_f(v['S1_query_ms_same_cases']['median'])} |")
    L += ["", f"Rule 3 (S5 competitive): {s['rule3_competitive']}."]
    return "\n".join(L) + "\n"
