"""Option 2 same-objective benchmark runner (18_BENCHMARK_PREREGISTRATION.md).

    python -m tools.benchmark.run_benchmark c0
    python -m tools.benchmark.run_benchmark c1 --workers 20
    python -m tools.benchmark.run_benchmark c2            # single process, timed
    python -m tools.benchmark.run_benchmark c2counts --workers 20
    python -m tools.benchmark.run_benchmark memory
    python -m tools.benchmark.run_benchmark c34           # single process, timed
    python -m tools.benchmark.run_benchmark summarize

Every step refuses to start unless the frozen inputs and the preregistration
match their recorded digests, refuses to overwrite an existing output, and writes
a manifest with the digests of what it wrote. Order is enforced: timing steps
refuse to run unless C1 completed with zero disagreements (prereg §10).
"""
from __future__ import annotations

import argparse
import csv
import gc
import gzip
import hashlib
import json
import multiprocessing as mp
import os
import platform
import random
import statistics
import sys
import time
import tracemalloc
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from stealthpath.planners.exact_history import exact_history_search  # noqa: E402
from stealthpath.planners.q_learning import QLearningConfig, train  # noqa: E402
from stealthpath.planners.shortest_path import dijkstra  # noqa: E402
from stealthpath.planners.weighted_astar import astar  # noqa: E402
from stealthpath.planners.base import unit_cost  # noqa: E402
from stealthpath.risk import history_cost_fn, static_cost_fn  # noqa: E402

from tools.benchmark import cases as C  # noqa: E402
from tools.benchmark.astar_history import astar_history, static_heuristic  # noqa: E402
from tools.benchmark.exact_cost import (  # noqa: E402
    SCALE, exact_cost, exact_cost_fraction, validate_route)
from tools.benchmark.instrumented import (  # noqa: E402
    s1_instrumented, s3_instrumented, s4_instrumented)
from tools.benchmark.warm_q import replay, replay_context, train_q  # noqa: E402
from tools.robustness import frame as F  # noqa: E402
from tools.robustness import scenarios as S  # noqa: E402
from tools.robustness.p1_probe import layered_reference  # noqa: E402
from tools.robustness.reference import reference_search  # noqa: E402

KS = C.KS
PREREG = ROOT / "docs" / "conference_2026" / "18_BENCHMARK_PREREGISTRATION.md"
PREREG_HASH_FILE = ROOT / "docs" / "conference_2026" / "option2_benchmark" / "PREREG_SHA256.txt"
OUT = F.RES / "benchmark" / "run1"
CODE = ["tools/benchmark/__init__.py", "tools/benchmark/astar_history.py",
        "tools/benchmark/cases.py", "tools/benchmark/exact_cost.py",
        "tools/benchmark/instrumented.py", "tools/benchmark/warm_q.py",
        "tools/benchmark/run_benchmark.py", "tools/benchmark/summarize.py",
        "tests/test_benchmark_astar.py",
        "tools/robustness/reference.py", "tools/robustness/p1_probe.py",
        "tools/robustness/frame.py", "tools/robustness/scenarios.py",
        "stealthpath/planners/exact_history.py", "stealthpath/planners/q_learning.py"]
REPS = 5
WARMUP = 50
MEM_CASES = 1000
W_EPISODES = 5000
W_EPS_START = 0.2
COUNTERS = ("generated", "popped", "stale", "expanded", "kept", "max_queue")


class Halt(RuntimeError):
    pass


# --------------------------------------------------------------------------- #
# Provenance                                                                  #
# --------------------------------------------------------------------------- #
def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def preflight() -> dict:
    frozen = F.verify_frozen()
    want = PREREG_HASH_FILE.read_text().split()[0]
    got = sha(PREREG)
    if got != want:
        raise Halt(f"preregistration digest {got} != registered {want}")
    return {"frozen_inputs": frozen, "preregistration_sha256": got,
            "code_sha256": {c: sha(ROOT / c) for c in CODE}}


def env() -> dict:
    return {"python": sys.version, "platform": platform.platform(),
            "processor": platform.processor(), "cpu_count": os.cpu_count(),
            "pid": os.getpid()}


def fresh(name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / name
    if p.exists():
        raise Halt(f"{p} exists; outputs are never overwritten")
    return p


def write_manifest(step: str, outputs: list[Path], pre: dict, started: float,
                   extra: dict | None = None) -> None:
    m = {"step": step, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started)),
         "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
         "wall_s": round(time.time() - started, 1), "environment": env(),
         "outputs": {p.name: sha(p) for p in outputs}, **pre}
    if extra:
        m.update(extra)
    fresh(f"manifest_{step}.json").write_text(json.dumps(m, indent=2))


def require_clean_c1() -> None:
    p = OUT / "c1_summary.json"
    if not p.exists():
        raise Halt("C1 has not completed; timing may not run (prereg §10)")
    s = json.loads(p.read_text())
    if not s.get("passed"):
        raise Halt("C1 did not pass; no timing may be published (prereg §10)")


# --------------------------------------------------------------------------- #
# Shared context                                                              #
# --------------------------------------------------------------------------- #
_W: dict = {}


def _init() -> None:
    view = F.load_view()
    g = F.gate_g(view)
    table, _ = S.build_table("A0")
    cat = S.build_partition("P0")
    _W.update(view=view, table=table, cat=cat,
              targets=sorted(view.tier0_targets()),
              entries=[(n, g["resolved_ids"][n]) for n in F.entry_names()])


def _check_scale(table) -> None:
    from tools.benchmark.exact_cost import k_factor, tenths
    for t in F.ALLOWED:
        tenths(t, table)
    for k in KS:
        k_factor(k)


def solve_all(pv, src, k, h, census_kK=None) -> dict:
    """Every exact solver on one (graph, source, k). Raises Halt on any
    disagreement, invalid witness or instrumented-copy divergence."""
    W = _W
    T, table, cat = W["targets"], W["table"], W["cat"]
    cost = history_cost_fn(table, k)
    p1 = exact_history_search(pv, [src], T, cost, allowed_rel_types=F.ALLOWED,
                              max_hops=F.MAX_HOPS)
    p1i, st1 = s1_instrumented(pv, [src], T, cost, allowed_rel_types=F.ALLOWED,
                               max_hops=F.MAX_HOPS)
    p2, st2 = astar_history(pv, [src], T, table, k, cat, F.ALLOWED, F.MAX_HOPS, h=h)
    r3 = reference_search(pv, [src], T, table, k, cat, F.ALLOWED, F.MAX_HOPS)
    r3i, st3 = s3_instrumented(pv, [src], T, table, k, cat, F.ALLOWED, F.MAX_HOPS)
    r4, _ = layered_reference(pv, src, T, table, k, cat, F.ALLOWED, F.MAX_HOPS)
    unc = exact_history_search(pv, [src], T, cost, allowed_rel_types=F.ALLOWED,
                               max_hops=len(pv.nodes))

    wit = {"S1": None if p1 is None else (p1.edges, p1.cost),
           "S2": None if p2 is None else (p2.edges, p2.cost),
           "S3": None if r3 is None else (r3.edges, r3.cost),
           "S4": None if r4 is None else (r4[2], r4[0])}
    problems = []
    if (p1 is None) != (p1i is None) or (p1 and (p1.edges, p1.cost) != (p1i.edges, p1i.cost)):
        problems.append("S1_instrumented_differs")
    if (r3 is None) != (r3i is None) or (r3 and (r3.cost, r3.edges, r3.hops) != r3i):
        problems.append("S3_instrumented_differs")
    feas = {s: w is not None for s, w in wit.items()}
    exact = {}
    for s, w in wit.items():
        if w is None:
            continue
        ok, why = validate_route(pv, src, w[0], T, F.ALLOWED, F.MAX_HOPS)
        if not ok:
            problems.append(f"{s}_invalid_{why}")
        e = exact_cost(pv, w[0], table, k, cat)
        if exact_cost_fraction(pv, w[0], table, k, cat) * SCALE != e:
            problems.append(f"{s}_fraction_mismatch")
        if abs(w[1] - e / SCALE) > 1e-9:
            problems.append(f"{s}_claimed_cost_mismatch")
        exact[s] = e
    if len(set(feas.values())) != 1:
        problems.append("feasibility_disagreement")
    if len(set(exact.values())) > 1:
        problems.append("cost_disagreement")
    opt = exact.get("S1")
    if census_kK is not None and k == 2.0 and opt is not None:
        if abs(opt / SCALE - float(census_kK)) > 1e-6:
            problems.append("census_kK_mismatch")
    unc_e = None if unc is None else exact_cost(pv, unc.edges, table, k, cat)
    row = {"feasible": int(feas["S1"]), "opt": "" if opt is None else opt,
           "hops": "" if p1 is None else len(p1.edges),
           "same_witness_S2": int(wit["S2"] is not None and wit["S2"][0] == wit["S1"][0]),
           "same_witness_S3": int(wit["S3"] is not None and wit["S3"][0] == wit["S1"][0]),
           "same_witness_S4": int(wit["S4"] is not None and wit["S4"][0] == wit["S1"][0]),
           "cap_binds": int(unc_e != opt),
           "problems": "|".join(problems)}
    for tag, st in (("S1", st1), ("S2", st2), ("S3", st3)):
        for c in COUNTERS:
            row[f"{tag}_{c}"] = st[c]
    return row


# --------------------------------------------------------------------------- #
# C0                                                                          #
# --------------------------------------------------------------------------- #
def run_c0(pre) -> None:
    started = time.time()
    _init()
    _check_scale(_W["table"])
    view, T, table, cat = _W["view"], _W["targets"], _W["table"], _W["cat"]
    h = static_heuristic(view, T, table, F.ALLOWED)
    rows, bad = [], []
    for name, src in _W["entries"]:
        for k in KS:
            r = solve_all(view, src, k, h)
            _, s4i = s4_instrumented(view, src, T, table, k, cat, F.ALLOWED, F.MAX_HOPS)
            l4, _ = layered_reference(view, src, T, table, k, cat, F.ALLOWED, F.MAX_HOPS)
            l4i, _ = s4_instrumented(view, src, T, table, k, cat, F.ALLOWED, F.MAX_HOPS)
            if l4 != l4i:
                r["problems"] += "|S4_instrumented_differs"
            for c in COUNTERS:
                r[f"S4_{c}"] = s4i[c]
            b1 = dijkstra(view, [src], T, unit_cost, allowed_rel_types=F.ALLOWED,
                          max_hops=F.MAX_HOPS)
            b2 = astar(view, [src], T, static_cost_fn(table), allowed_rel_types=F.ALLOWED,
                       max_hops=F.MAX_HOPS)
            for tag, b in (("B1", b1), ("B2", b2)):
                if b is None:
                    r[f"{tag}_regret"] = ""
                    continue
                ok, why = validate_route(view, src, b.edges, T, F.ALLOWED, F.MAX_HOPS)
                r[f"{tag}_valid"] = int(ok)
                r[f"{tag}_hops"] = len(b.edges)
                r[f"{tag}_regret"] = exact_cost(view, b.edges, table, k, cat) - r["opt"]
            r.update(entry=name, k=k)
            rows.append(r)
            if r["problems"]:
                bad.append(r)
    out = fresh("c0.json")
    out.write_text(json.dumps({"rows": rows, "passed": not bad,
                               "problems": bad}, indent=1))
    write_manifest("c0", [out], pre, started)
    print("C0", "PASSED" if not bad else f"FAILED {len(bad)}")
    if bad:
        raise Halt("C0 disagreement")


# --------------------------------------------------------------------------- #
# C1                                                                          #
# --------------------------------------------------------------------------- #
def _c1_job(job):
    cid, ei, nt, kK = job
    pv = F.perturb(_W["view"], ei, nt)
    t0 = time.perf_counter_ns()
    h = static_heuristic(pv, _W["targets"], _W["table"], F.ALLOWED)
    pre_ns = time.perf_counter_ns() - t0
    rows = []
    for name, src in _W["entries"]:
        for k in KS:
            r = solve_all(pv, src, k, h, kK[name])
            r.update(config_id=cid, entry=name, k=k)
            rows.append(r)
    return cid, pre_ns, rows


C1_FIELDS = (["config_id", "entry", "k", "feasible", "opt", "hops", "same_witness_S2",
              "same_witness_S3", "same_witness_S4", "cap_binds", "problems"] +
             [f"{t}_{c}" for t in ("S1", "S2", "S3") for c in COUNTERS])


def run_c1(pre, workers: int) -> None:
    started = time.time()
    _init()
    _check_scale(_W["table"])
    frame = F.load_census_frame({n: i for n, i in _W["entries"]})
    jobs = [(cid, ei, nt, {n: frame.stored[(cid, n)]["kK_cost"] for n, _ in frame.entries})
            for cid, ei, nt in frame.configs]
    del frame
    out = fresh("c1_cases.csv.gz")
    pre_out = fresh("c1_heuristic_pre_ns.json")
    bad, n_rows, pre_ns = [], 0, {}
    with gzip.open(out, "wt", newline="", encoding="utf-8") as fh, \
            mp.Pool(workers, initializer=_init) as pool:
        w = csv.DictWriter(fh, fieldnames=C1_FIELDS)
        w.writeheader()
        for i, (cid, pns, rows) in enumerate(pool.imap(_c1_job, jobs, chunksize=4)):
            pre_ns[cid] = pns
            for r in rows:
                w.writerow(r)
                n_rows += 1
                if r["problems"]:
                    bad.append(r)
            if bad:
                pool.terminate()
                break
            if (i + 1) % 500 == 0:
                print(f"C1 {i + 1}/{len(jobs)} configs, {time.time() - started:.0f}s",
                      flush=True)
    pre_out.write_text(json.dumps(pre_ns))
    passed = not bad and n_rows == F.N_CONFIGS * F.N_ENTRIES * len(KS)
    summ = fresh("c1_summary.json")
    summ.write_text(json.dumps({"passed": passed, "rows": n_rows,
                                "expected_rows": F.N_CONFIGS * F.N_ENTRIES * len(KS),
                                "problems": bad[:50], "n_problems": len(bad)}, indent=1))
    write_manifest("c1", [out, pre_out, summ], pre, started, {"workers": workers})
    print("C1", "PASSED" if passed else "HALTED", n_rows)
    if not passed:
        raise Halt("C1 failed; benchmark halted (prereg §10)")


# --------------------------------------------------------------------------- #
# C2 timing (single process)                                                  #
# --------------------------------------------------------------------------- #
def _c2_cases():
    _init()
    frame = F.load_census_frame({n: i for n, i in _W["entries"]})
    routes = C.base_static_routes(_W["view"], _W["table"], _W["targets"], _W["entries"])
    cases = C.c2_sample(frame, routes)
    cfg = {cid: (ei, nt) for cid, ei, nt in frame.configs}
    for c in cases:
        c["edge_index"], c["new_type"] = cfg[c["config_id"]]
    return cases


def _timed_calls(pv, src):
    W = _W
    T, table, cat = W["targets"], W["table"], W["cat"]
    h_box = {}
    calls = {"S2_pre": lambda: h_box.__setitem__("h", static_heuristic(pv, T, table, F.ALLOWED))}
    for k in KS:
        cost = history_cost_fn(table, k)
        calls[f"S1@{k}"] = (lambda c=cost: exact_history_search(
            pv, [src], T, c, allowed_rel_types=F.ALLOWED, max_hops=F.MAX_HOPS))
        calls[f"S2q@{k}"] = (lambda k=k: astar_history(
            pv, [src], T, table, k, cat, F.ALLOWED, F.MAX_HOPS, h=h_box["h"]))
        calls[f"S3@{k}"] = (lambda k=k: reference_search(
            pv, [src], T, table, k, cat, F.ALLOWED, F.MAX_HOPS))
        calls[f"S4@{k}"] = (lambda k=k: layered_reference(
            pv, src, T, table, k, cat, F.ALLOWED, F.MAX_HOPS))
    return calls, h_box


def run_c2(pre) -> None:
    require_clean_c1()
    started = time.time()
    cases = _c2_cases()
    ids = dict(_W["entries"])
    cases_out = fresh("c2_cases.json")
    cases_out.write_text(json.dumps(cases))
    out = fresh("c2_timing.jsonl.gz")
    # warm-up: first WARMUP cases, every call once, unrecorded
    for c in cases[:WARMUP]:
        pv = F.perturb(_W["view"], c["edge_index"], c["new_type"])
        calls, hb = _timed_calls(pv, ids[c["entry"]])
        calls["S2_pre"]()
        for name, fn in calls.items():
            if name != "S2_pre":
                fn()
    with gzip.open(out, "wt", encoding="utf-8") as fh:
        for idx, c in enumerate(cases):
            pv = F.perturb(_W["view"], c["edge_index"], c["new_type"])
            src = ids[c["entry"]]
            calls, hb = _timed_calls(pv, src)
            calls["S2_pre"]()                        # S2q needs h before any order
            names = sorted(calls)
            times = {n: [] for n in names}
            gc.collect()
            for rep in range(REPS):
                order = list(names)
                random.Random(C.SEED_C2 + idx * 7 + rep).shuffle(order)
                for n in order:
                    t0 = time.perf_counter_ns()
                    calls[n]()
                    times[n].append(time.perf_counter_ns() - t0)
            fh.write(json.dumps({"idx": idx, "config_id": c["config_id"],
                                 "entry": c["entry"], "times_ns": times}) + "\n")
            if (idx + 1) % 250 == 0:
                print(f"C2 {idx + 1}/{len(cases)} {time.time() - started:.0f}s", flush=True)
    write_manifest("c2", [cases_out, out], pre, started,
                   {"reps": REPS, "warmup_cases": WARMUP})


def _c2count_job(c):
    W = _W
    T, table, cat = W["targets"], W["table"], W["cat"]
    pv = F.perturb(W["view"], c["edge_index"], c["new_type"])
    src = dict(W["entries"])[c["entry"]]
    out = {"config_id": c["config_id"], "entry": c["entry"]}
    for k in KS:
        l4, _ = layered_reference(pv, src, T, table, k, cat, F.ALLOWED, F.MAX_HOPS)
        l4i, st = s4_instrumented(pv, src, T, table, k, cat, F.ALLOWED, F.MAX_HOPS)
        out[f"S4_identical@{k}"] = int(l4 == l4i)
        out[f"S4@{k}"] = st
        opt = None if l4 is None else exact_cost(pv, l4[2], table, k, cat)
        out[f"opt@{k}"] = opt
        b1 = dijkstra(pv, [src], T, unit_cost, allowed_rel_types=F.ALLOWED,
                      max_hops=F.MAX_HOPS)
        b2 = astar(pv, [src], T, static_cost_fn(table), allowed_rel_types=F.ALLOWED,
                   max_hops=F.MAX_HOPS)
        for tag, b in (("B1", b1), ("B2", b2)):
            if b is None or opt is None:
                out[f"{tag}_regret@{k}"] = None
                continue
            ok, _ = validate_route(pv, src, b.edges, T, F.ALLOWED, F.MAX_HOPS)
            out[f"{tag}_valid@{k}"] = int(ok)
            out[f"{tag}_regret@{k}"] = exact_cost(pv, b.edges, table, k, cat) - opt
    return out


def run_c2counts(pre, workers: int) -> None:
    require_clean_c1()
    started = time.time()
    cases = json.loads((OUT / "c2_cases.json").read_text())
    out = fresh("c2_counts.jsonl.gz")
    bad = 0
    with gzip.open(out, "wt", encoding="utf-8") as fh, \
            mp.Pool(workers, initializer=_init) as pool:
        for r in pool.imap(_c2count_job, cases, chunksize=8):
            bad += sum(1 for k in KS if not r[f"S4_identical@{k}"])
            fh.write(json.dumps(r) + "\n")
    write_manifest("c2counts", [out], pre, started, {"S4_identity_failures": bad})
    print("C2 counts done; S4 identity failures:", bad)
    if bad:
        raise Halt("S4 instrumented copy differs")


def run_memory(pre) -> None:
    require_clean_c1()
    started = time.time()
    _init()
    cases = json.loads((OUT / "c2_cases.json").read_text())[:MEM_CASES]
    ids = dict(_W["entries"])
    out = fresh("memory.jsonl.gz")
    tracemalloc.start()
    with gzip.open(out, "wt", encoding="utf-8") as fh:
        for c in cases:
            pv = F.perturb(_W["view"], c["edge_index"], c["new_type"])
            calls, hb = _timed_calls(pv, ids[c["entry"]])
            peaks = {}
            for n in ["S2_pre"] + sorted(x for x in calls if x != "S2_pre"):
                gc.collect()
                base = tracemalloc.get_traced_memory()[0]
                tracemalloc.reset_peak()
                res = calls[n]()
                peaks[n] = tracemalloc.get_traced_memory()[1] - base
                del res
            fh.write(json.dumps({"config_id": c["config_id"], "entry": c["entry"],
                                 "peak_bytes": peaks}) + "\n")
    tracemalloc.stop()
    write_manifest("memory", [out], pre, started, {"cases": len(cases)})


# --------------------------------------------------------------------------- #
# C3 + C4 (single process)                                                    #
# --------------------------------------------------------------------------- #
def run_c34(pre) -> None:
    require_clean_c1()
    started = time.time()
    _init()
    view, T, table, cat = _W["view"], _W["targets"], _W["table"], _W["cat"]
    frame = F.load_census_frame({n: i for n, i in _W["entries"]})
    cfg_of = {cid: (ei, nt) for cid, ei, nt in frame.configs}
    del frame
    perts = C.c4_perturbations()
    pv_of, ctx_ns = {}, {}
    for cid in perts:
        pv_of[cid] = F.perturb(view, *cfg_of[cid])
        t0 = time.perf_counter_ns()
        replay_context(pv_of[cid], F.ALLOWED)
        ctx_ns[cid] = time.perf_counter_ns() - t0
    ctx_of = {cid: replay_context(pv_of[cid], F.ALLOWED) for cid in perts}

    # Exact optima and S1 per-query time on every held-out case.
    opt, s1_ns, mismatch = {}, {}, []
    base_opt = {}
    for name, src in _W["entries"]:
        for k in KS:
            cost = history_cost_fn(table, k)
            p = exact_history_search(view, [src], T, cost, allowed_rel_types=F.ALLOWED,
                                     max_hops=F.MAX_HOPS)
            base_opt[(name, k)] = exact_cost(view, p.edges, table, k, cat)
            for cid in perts:
                ts = []
                for _ in range(3):
                    t0 = time.perf_counter_ns()
                    p = exact_history_search(pv_of[cid], [src], T, cost,
                                             allowed_rel_types=F.ALLOWED, max_hops=F.MAX_HOPS)
                    ts.append(time.perf_counter_ns() - t0)
                s1_ns[(cid, name, k)] = statistics.median(ts)
                opt[(cid, name, k)] = None if p is None else exact_cost(
                    pv_of[cid], p.edges, table, k, cat)
                if opt[(cid, name, k)] is not None and opt[(cid, name, k)] >= 100 * SCALE:
                    mismatch.append((cid, name, k))

    c3 = fresh("c3_training.jsonl.gz")
    c4r = fresh("c4_replay.jsonl.gz")
    c4w = fresh("c4_warmstart.jsonl.gz")
    w_set = set(perts[:C.N_C4W])

    def score(pv, src, path, o, k):
        if path is None or o is None:
            return {"success": 0, "cost": None, "gap": None}
        ok, why = validate_route(pv, src, path.edges, T, F.ALLOWED, F.MAX_HOPS)
        if not ok:
            return {"success": 0, "cost": None, "gap": None, "invalid": why}
        e = exact_cost(pv, path.edges, table, k, cat)
        return {"success": 1, "cost": e, "gap": (e - o) / o if o else 0.0,
                "claimed_cost_ok": int(abs(path.cost - e / SCALE) < 1e-9)}

    with gzip.open(c3, "wt") as f3, gzip.open(c4r, "wt") as fr, gzip.open(c4w, "wt") as fw:
        for name, src in _W["entries"]:
            for k in KS:
                cost = history_cost_fn(table, k)
                for seed in range(5):
                    gc.collect()
                    t0 = time.perf_counter_ns()
                    res = train(view, src, T, cost, QLearningConfig(seed=seed), F.ALLOWED)
                    train_ns = time.perf_counter_ns() - t0
                    sc = score(view, src, res.path, base_opt[(name, k)], k)
                    f3.write(json.dumps({
                        "entry": name, "k": k, "seed": seed, "train_ns": train_ns,
                        "opt": base_opt[(name, k)], **sc,
                        "converged": res.converged, "converged_at": res.converged_at_episode,
                        "first_target_episode": res.first_target_episode,
                        "success_rate_first_5k": res.success_rate_first_5k,
                        "q_size": res.q_size}) + "\n")
                    for cid in perts:
                        t0 = time.perf_counter_ns()
                        rp = replay(pv_of[cid], src, T, cost, res.q, ctx_of[cid])
                        rns = time.perf_counter_ns() - t0
                        o = opt[(cid, name, k)]
                        fr.write(json.dumps({
                            "config_id": cid, "entry": name, "k": k, "seed": seed,
                            "opt": o, "replay_ns": rns, "ctx_ns": ctx_ns[cid],
                            "s1_ns": s1_ns[(cid, name, k)], "train_ns": train_ns,
                            **score(pv_of[cid], src, rp, o, k)}) + "\n")
                        if cid not in w_set:
                            continue
                        for mode, cfg, qi in (
                                ("warm", QLearningConfig(episodes=W_EPISODES,
                                                         epsilon_start=W_EPS_START,
                                                         seed=seed), res.q),
                                ("cold", QLearningConfig(episodes=W_EPISODES, seed=seed), None)):
                            t0 = time.perf_counter_ns()
                            _, wp, _ = train_q(pv_of[cid], src, T, cost, cfg, F.ALLOWED, qi)
                            wns = time.perf_counter_ns() - t0
                            fw.write(json.dumps({
                                "config_id": cid, "entry": name, "k": k, "seed": seed,
                                "mode": mode, "opt": o, "train_ns": wns,
                                "s1_ns": s1_ns[(cid, name, k)],
                                **score(pv_of[cid], src, wp, o, k)}) + "\n")
                print(f"C3/C4 {name} k={k} {time.time() - started:.0f}s", flush=True)

    # Q-learning memory: one traced training run per (entry, k), seed 0.
    mem = fresh("c3_memory.json")
    peaks = {}
    tracemalloc.start()
    for name, src in _W["entries"]:
        for k in KS:
            gc.collect()
            base = tracemalloc.get_traced_memory()[0]
            tracemalloc.reset_peak()
            r = train(view, src, T, history_cost_fn(table, k), QLearningConfig(seed=0),
                      F.ALLOWED)
            peaks[f"{name}@{k}"] = {"peak_bytes": tracemalloc.get_traced_memory()[1] - base,
                                    "q_size": r.q_size}
            del r
    tracemalloc.stop()
    mem.write_text(json.dumps(peaks, indent=1))
    write_manifest("c34", [c3, c4r, c4w, mem], pre, started,
                   {"c4_perturbations": perts, "objective_mismatch_cases": mismatch,
                    "w_episodes": W_EPISODES, "w_eps_start": W_EPS_START})


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["c0", "c1", "c2", "c2counts", "memory", "c34",
                                     "summarize"])
    ap.add_argument("--workers", type=int, default=20)
    a = ap.parse_args(argv)
    pre = preflight()
    if a.step == "c0":
        run_c0(pre)
    elif a.step == "c1":
        run_c1(pre, a.workers)
    elif a.step == "c2":
        run_c2(pre)
    elif a.step == "c2counts":
        run_c2counts(pre, a.workers)
    elif a.step == "memory":
        run_memory(pre)
    elif a.step == "c34":
        run_c34(pre)
    else:
        from tools.benchmark.summarize import summarize
        summarize(OUT)


if __name__ == "__main__":
    main()
