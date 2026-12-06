"""E2b: exhaustive single-edge boundary census (conference track).

Implements `docs/conference_2026/03_BOUNDARY_PREREGISTRATION.md` Part B exactly.
Re-hashes that protocol at run time and records the hash. Perturbs the frozen
graph IN MEMORY only (one edge's `rel_type`); nothing under `data/` is written.

    python tools/boundary_census.py                    # full census
    python tools/boundary_census.py --limit 50         # smoke test (prefix only)

Outputs, all under results/conference_2026/:
    census_pairs.csv.gz   every (configuration, entry) pair, complete
    census_raw.jsonl      one record per configuration (aggregates + switches)
    census_summary.json   rates, tests, CIs, certificate accuracy, environment

Deterministic: the enumeration has no selection randomness, and SEED is used
only for the bootstrap, the sign-test-adjacent resampling and the two
preregistered verification subsamples.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import platform
import random
import sys
import time
from collections import Counter, defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from stealthpath.ad_schema import (  # noqa: E402
    DEFAULT_TRAVERSAL_SET, GPO_EXPANSION_EDGES, category_of,
)
from stealthpath.analysis.certificate import (  # noqa: E402
    cost_at_k, crossover_k, decompose,
)
from stealthpath.graph import AttackGraph, Edge  # noqa: E402
from stealthpath.planners.exact_history import exact_history_search  # noqa: E402
from stealthpath.risk import PROVISIONAL_WEIGHTS, history_cost_fn, weight_of  # noqa: E402

# ---- frozen protocol parameters (must match the preregistration) ----------- #
PROTOCOL = ROOT / "docs" / "conference_2026" / "03_BOUNDARY_PREREGISTRATION.md"
PROTOCOL_SHA_FROZEN = "d6b78678bd25a11a91c6458b8222a12d19b63d27ac714565dac8ff46a94d72c9"
BASE = ROOT / "data" / "goad_graph.json"
BASE_SHA = "3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2"
ALLOWED = set(DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES)
MAX_HOPS = 20
SEED = 20261129
K_LO = 1.0
K_PRIMARY = 2.0
K_SENSITIVITY = [1.2, 1.5, 2.0, 3.0, 5.0]
GRID_POINTS = 15
GRID_SUBSAMPLE = 2000
REF_SUBSAMPLE = 3000
BOOTSTRAP = 10000
TOL = 1e-9
# Frame sizes measured before the protocol was frozen; asserted here so a change
# to the collection or the traversal set fails loudly instead of silently
# redefining the experiment.
EXPECT_ENTRIES = 24
EXPECT_CONE = 658
EXPECT_CONFIGS = 17766
OUT_DIR = ROOT / "results" / "conference_2026"


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---- independent Pareto reference (FIFO label-correcting) ------------------- #
def pareto_reference_cost(graph, sources, targets, cost, allowed, max_hops):
    """Structurally different search (FIFO label-correcting, not a heap) used to
    cross-check the production optimum on critical cases."""
    from stealthpath.planners.exact_history import category_representatives
    allowed = set(allowed)
    tset = set(targets)
    reps = category_representatives(graph, allowed)

    def synth(cats):
        return tuple(reps[c] for c in sorted(cats) if c in reps)

    labels = defaultdict(list)

    def add(key, g, h):
        lst = labels[key]
        if any(g2 <= g + 1e-12 and h2 <= h for g2, h2 in lst):
            return False
        lst[:] = [t for t in lst if not (g <= t[0] + 1e-12 and h <= t[1])]
        lst.append((g, h))
        return True

    q = deque()
    for s in sorted(set(sources)):
        if add((s, frozenset()), 0.0, 0):
            q.append(((s, frozenset()), 0.0, 0))
    while q:
        (node, cats), g, h = q.popleft()
        if not any(abs(g2 - g) < 1e-9 and h2 == h for g2, h2 in labels[(node, cats)]):
            continue
        if h >= max_hops:
            continue
        hist = synth(cats)
        for ei in graph.out_edge_indices(node):
            e = graph.edges[ei]
            if e.rel_type not in allowed:
                continue
            ng, nh = g + cost(graph, ei, hist), h + 1
            if nh > max_hops:
                continue
            ncats = cats | {category_of(e.rel_type)}
            if add((e.target, ncats), ng, nh):
                q.append(((e.target, ncats), ng, nh))
    best = None
    for (node, cats), lst in labels.items():
        if node not in tset:
            continue
        for g, h in lst:
            if h > 0 and (best is None or g < best - 1e-12):
                best = g
    return best


# ---- frame ------------------------------------------------------------------ #
def route_bearing_users(view, targets):
    tset = set(targets)
    cost = history_cost_fn(k=K_LO)
    out = []
    for i, node in enumerate(view.nodes):
        if node.kind != "User" or i in tset:
            continue
        if exact_history_search(view, [i], targets, cost,
                                allowed_rel_types=ALLOWED, max_hops=MAX_HOPS):
            out.append(i)
    return out


def reachable_cone(view, entries, targets):
    fwd, q = set(entries), deque(entries)
    while q:
        n = q.popleft()
        for ei in view.out_edge_indices(n):
            e = view.edges[ei]
            if e.rel_type in ALLOWED and e.target not in fwd:
                fwd.add(e.target)
                q.append(e.target)
    inc = {}
    for e in view.edges:
        if e.rel_type in ALLOWED:
            inc.setdefault(e.target, []).append(e.source)
    bwd, q = set(targets), deque(targets)
    while q:
        n = q.popleft()
        for s in inc.get(n, ()):
            if s not in bwd:
                bwd.add(s)
                q.append(s)
    return [ei for ei, e in enumerate(view.edges)
            if e.rel_type in DEFAULT_TRAVERSAL_SET
            and e.source in fwd and e.target in bwd]


def perturb(base_view, edge_index, new_type):
    edges = list(base_view.edges)
    old = edges[edge_index]
    edges[edge_index] = Edge(old.source, old.target, new_type, dict(old.props))
    return AttackGraph(base_view.nodes, edges, provenance=dict(base_view.provenance))


# ---- statistics ------------------------------------------------------------- #
def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d
    return (p, max(0.0, centre - half), min(1.0, centre + half))


def cluster_bootstrap_rate(per_cluster, rng, reps=BOOTSTRAP):
    """Percentile 95% CI for a rate, resampling clusters (perturbed edges).

    `per_cluster` is a list of (numerator, denominator) per cluster.
    """
    if not per_cluster:
        return (0.0, 0.0, 0.0)
    num = sum(a for a, _ in per_cluster)
    den = sum(b for _, b in per_cluster)
    point = num / den if den else 0.0
    n = len(per_cluster)
    draws = []
    for _ in range(reps):
        a = b = 0
        for _ in range(n):
            x, y = per_cluster[rng.randrange(n)]
            a += x
            b += y
        draws.append(a / b if b else 0.0)
    draws.sort()
    lo = draws[int(0.025 * (reps - 1))]
    hi = draws[int(0.975 * (reps - 1))]
    return (point, lo, hi)


def cluster_bootstrap_paired_diff(pairs, rng, reps=BOOTSTRAP):
    """CI for mean_e(w_e - a_e), resampling edges with replacement."""
    if not pairs:
        return (0.0, 0.0, 0.0)
    point = sum(w - a for w, a in pairs) / len(pairs)
    n = len(pairs)
    draws = []
    for _ in range(reps):
        s = 0.0
        for _ in range(n):
            w, a = pairs[rng.randrange(n)]
            s += w - a
        draws.append(s / n)
    draws.sort()
    return (point, draws[int(0.025 * (reps - 1))], draws[int(0.975 * (reps - 1))])


def _log_binom_coeff(n, k):
    return (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1))


def exact_sign_test(n_plus, n_minus):
    """Two-sided exact sign test p-value (ties excluded by the caller)."""
    n = n_plus + n_minus
    if n == 0:
        return 1.0, n
    obs = min(n_plus, n_minus)
    tail = sum(math.exp(_log_binom_coeff(n, i) - n * math.log(2))
               for i in range(obs + 1))
    return min(1.0, 2 * tail), n


# ---- main ------------------------------------------------------------------- #
PAIR_FIELDS = [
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


def main(limit=None):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t_start = time.time()
    proto_sha = sha256_of(PROTOCOL)
    base_sha = sha256_of(BASE)
    assert base_sha == BASE_SHA, f"base graph hash changed: {base_sha}"
    protocol_ok = proto_sha == PROTOCOL_SHA_FROZEN

    base = AttackGraph.load(BASE)
    view = base.with_gpo_expansion()
    targets = sorted(view.tier0_targets())
    entries = route_bearing_users(view, targets)
    entry_names = [view.nodes[i].name for i in entries]
    cone = reachable_cone(view, entries, targets)

    costable = sorted(t for t in DEFAULT_TRAVERSAL_SET if t in PROVISIONAL_WEIGHTS)
    modal = {t for t in costable if abs(weight_of(t) - 4.0) < TOL}

    configs = [(ei, t) for ei in cone for t in costable
               if t != view.edges[ei].rel_type]

    assert len(entries) == EXPECT_ENTRIES, f"entries {len(entries)}"
    assert len(cone) == EXPECT_CONE, f"cone {len(cone)}"
    assert len(configs) == EXPECT_CONFIGS, f"configs {len(configs)}"

    if limit:
        configs = configs[:limit]

    # unperturbed static baseline per entry (for O1)
    baseline = {}
    for i in entries:
        p = exact_history_search(view, [i], targets, history_cost_fn(k=K_LO),
                                 allowed_rel_types=ALLOWED, max_hops=MAX_HOPS)
        baseline[i] = tuple(p.rel_types(view)) if p else None

    # per-edge counters for the cluster analyses
    per_edge = defaultdict(lambda: {
        "pairs": 0, "switch": 0, "route_change": 0, "tie": 0, "o1": 0,
        "within_pairs": 0, "within_switch": 0,
        "across_pairs": 0, "across_switch": 0,
    })
    totals = Counter()
    ksens_counts = Counter()
    switches = []                     # full detail for every genuine switch
    grid_pool = []                    # (config_id, entry_index) with R1 > 0
    by_entry = defaultdict(lambda: Counter())
    by_old_cat = defaultdict(lambda: Counter())
    by_new_cat = defaultdict(lambda: Counter())
    by_baseline_R = defaultdict(lambda: Counter())
    on_route_counts = Counter()
    runtimes = []

    pairs_path = OUT_DIR / "census_pairs.csv.gz"
    raw_path = OUT_DIR / "census_raw.jsonl"

    with gzip.open(pairs_path, "wt", newline="", encoding="utf-8") as fh_pairs, \
         open(raw_path, "w", encoding="utf-8") as fh_raw:
        writer = csv.DictWriter(fh_pairs, fieldnames=PAIR_FIELDS)
        writer.writeheader()

        for cid, (ei, new_type) in enumerate(configs):
            t_cfg = time.time()
            old = view.edges[ei]
            stratum = "within" if new_type in modal else "across"
            pv = perturb(view, ei, new_type)
            rec = {
                "config_id": cid, "edge_index": ei, "stratum": stratum,
                "source": view.node(old.source).name,
                "target": view.node(old.target).name,
                "old_type": old.rel_type, "old_weight": weight_of(old.rel_type),
                "old_category": category_of(old.rel_type),
                "new_type": new_type, "new_weight": weight_of(new_type),
                "new_category": category_of(new_type),
                "n_entries": 0, "n_switch": 0, "n_route_change": 0,
                "n_tie": 0, "n_o1": 0, "n_infeasible": 0, "switches": [],
            }
            e = per_edge[ei]

            for idx_e, src in enumerate(entries):
                p1 = exact_history_search(pv, [src], targets,
                                          history_cost_fn(k=K_LO),
                                          allowed_rel_types=ALLOWED,
                                          max_hops=MAX_HOPS)
                pK = exact_history_search(pv, [src], targets,
                                          history_cost_fn(k=K_PRIMARY),
                                          allowed_rel_types=ALLOWED,
                                          max_hops=MAX_HOPS)
                row = {k: "" for k in PAIR_FIELDS}
                row.update({
                    "config_id": cid, "edge_index": ei, "stratum": stratum,
                    "old_type": old.rel_type, "new_type": new_type,
                    "old_weight": weight_of(old.rel_type),
                    "new_weight": weight_of(new_type),
                    "old_category": category_of(old.rel_type),
                    "new_category": category_of(new_type),
                    "entry": view.nodes[src].name,
                    "feasible_k1": int(p1 is not None),
                    "feasible_kK": int(pK is not None),
                })
                if p1 is None or pK is None:
                    totals["infeasible_pairs"] += 1
                    rec["n_infeasible"] += 1
                    writer.writerow(row)
                    continue

                r1, rK = tuple(p1.rel_types(pv)), tuple(pK.rel_types(pv))
                b1, rep1 = decompose(pv, p1.edges)
                bK, repK = decompose(pv, pK.edges)
                p_star_at_K = cost_at_k(b1, rep1, K_PRIMARY)
                certified = abs(p_star_at_K - pK.cost) < TOL
                route_change = r1 != rK
                genuine = route_change and (pK.cost < p_star_at_K - TOL)
                tie = route_change and certified
                o1 = r1 != baseline[src]
                dB, dR = bK - b1, repK - rep1
                kstar = crossover_k(dB, dR)

                ksens = {}
                for K2 in K_SENSITIVITY:
                    if abs(K2 - K_PRIMARY) < TOL:
                        ksens[K2] = genuine
                    else:
                        pk2 = exact_history_search(pv, [src], targets,
                                                   history_cost_fn(k=K2),
                                                   allowed_rel_types=ALLOWED,
                                                   max_hops=MAX_HOPS)
                        ksens[K2] = bool(
                            pk2 is not None
                            and tuple(pk2.rel_types(pv)) != r1
                            and pk2.cost < cost_at_k(b1, rep1, K2) - TOL)
                    if ksens[K2]:
                        ksens_counts[K2] += 1

                row.update({
                    "k1_cost": round(p1.cost, 6), "k1_hops": p1.length,
                    "kK_cost": round(pK.cost, 6), "kK_hops": pK.length,
                    "B1": round(b1, 6), "R1": round(rep1, 6),
                    "BK": round(bK, 6), "RK": round(repK, 6),
                    "dB": round(dB, 6), "dR": round(dR, 6),
                    "k_star": "" if kstar is None else round(kstar, 6),
                    "route_change": int(route_change),
                    "genuine_switch": int(genuine), "tie": int(tie),
                    "certified": int(certified),
                    "static_change_vs_baseline": int(o1),
                })
                for K2 in K_SENSITIVITY:
                    row[f"switch_at_{K2}"] = int(ksens[K2])
                writer.writerow(row)

                # aggregates
                totals["feasible_pairs"] += 1
                totals["switch"] += genuine
                totals["route_change"] += route_change
                totals["tie"] += tie
                totals["certified"] += certified
                totals["o1"] += o1
                totals["false_invariant"] += (certified and genuine)
                e["pairs"] += 1
                e["switch"] += genuine
                e["route_change"] += route_change
                e["tie"] += tie
                e["o1"] += o1
                e[f"{stratum}_pairs"] += 1
                e[f"{stratum}_switch"] += genuine
                rec["n_entries"] += 1
                rec["n_switch"] += genuine
                rec["n_route_change"] += route_change
                rec["n_tie"] += tie
                rec["n_o1"] += o1

                ename = view.nodes[src].name
                by_entry[ename]["pairs"] += 1
                by_entry[ename]["switch"] += genuine
                by_old_cat[category_of(old.rel_type)]["pairs"] += 1
                by_old_cat[category_of(old.rel_type)]["switch"] += genuine
                by_new_cat[category_of(new_type)]["pairs"] += 1
                by_new_cat[category_of(new_type)]["switch"] += genuine
                # baseline repeat-mass bucket of the entry's unperturbed route
                bkey = "R0" if (baseline[src] is not None and rep1 == 0) else "Rpos"
                by_baseline_R[bkey]["pairs"] += 1
                by_baseline_R[bkey]["switch"] += genuine
                # does the perturbed edge lie on this entry's k=1 route?
                on_route = ei in set(p1.edges)
                on_route_counts[("on" if on_route else "off", "pairs")] += 1
                on_route_counts[("on" if on_route else "off", "switch")] += genuine

                if rep1 > TOL:
                    grid_pool.append((cid, src))
                if genuine:
                    sw = {
                        "config_id": cid, "edge_index": ei, "stratum": stratum,
                        "source": view.node(old.source).name,
                        "target": view.node(old.target).name,
                        "old_type": old.rel_type, "new_type": new_type,
                        "entry": ename,
                        "k1_cost": round(p1.cost, 6), "kK_cost": round(pK.cost, 6),
                        "p_star_at_K": round(p_star_at_K, 6),
                        "B1": round(b1, 6), "R1": round(rep1, 6),
                        "dB": round(dB, 6), "dR": round(dR, 6),
                        "k_star": None if kstar is None else round(kstar, 6),
                        "route_k1": list(r1), "route_kK": list(rK),
                        "edge_on_baseline_route": bool(on_route),
                    }
                    switches.append(sw)
                    rec["switches"].append(sw)

            runtimes.append(time.time() - t_cfg)
            fh_raw.write(json.dumps(rec, sort_keys=True) + "\n")
            if (cid + 1) % 500 == 0:
                done = cid + 1
                rate = sum(runtimes) / done
                print(f"  {done}/{len(configs)} configs "
                      f"({rate*1000:.1f} ms/config, "
                      f"eta {(len(configs)-done)*rate/60:.1f} min)", flush=True)

    rng = random.Random(SEED)

    # ---- verification layer 1: certificate soundness grid ------------------ #
    graded = list(switches)
    grid_rng = random.Random(SEED)
    pool = list(grid_pool)
    grid_rng.shuffle(pool)
    grid_sample = pool[:GRID_SUBSAMPLE]
    grid_unsound = []
    checked_grid = 0
    cfg_by_id = {cid: configs[cid] for cid, _ in grid_sample} if grid_sample else {}
    for cid, src in grid_sample:
        ei, new_type = cfg_by_id[cid]
        pv = perturb(view, ei, new_type)
        p1 = exact_history_search(pv, [src], targets, history_cost_fn(k=K_LO),
                                  allowed_rel_types=ALLOWED, max_hops=MAX_HOPS)
        pK = exact_history_search(pv, [src], targets, history_cost_fn(k=K_PRIMARY),
                                  allowed_rel_types=ALLOWED, max_hops=MAX_HOPS)
        if p1 is None or pK is None:
            continue
        b1, rep1 = decompose(pv, p1.edges)
        certified = abs(cost_at_k(b1, rep1, K_PRIMARY) - pK.cost) < TOL
        checked_grid += 1
        for i in range(GRID_POINTS):
            k = K_LO + (K_PRIMARY - K_LO) * i / (GRID_POINTS - 1)
            opt = exact_history_search(pv, [src], targets, history_cost_fn(k=k),
                                       allowed_rel_types=ALLOWED, max_hops=MAX_HOPS)
            here = cost_at_k(b1, rep1, k)
            if opt is not None and here < opt.cost - TOL:
                grid_unsound.append({"config_id": cid, "entry": view.nodes[src].name,
                                     "k": k, "reason": "p_star cheaper than optimum"})
                break
            if certified and opt is not None and here > opt.cost + TOL:
                grid_unsound.append({"config_id": cid, "entry": view.nodes[src].name,
                                     "k": k, "reason": "certified but not optimal here"})
                break

    # also grid-check every genuine switch
    for sw in switches:
        cid = sw["config_id"]
        ei, new_type = configs[cid]
        pv = perturb(view, ei, new_type)
        src = view.find(name=sw["entry"])
        src = [i for i in src if view.nodes[i].name == sw["entry"]]
        p1 = exact_history_search(pv, src, targets, history_cost_fn(k=K_LO),
                                  allowed_rel_types=ALLOWED, max_hops=MAX_HOPS)
        pK = exact_history_search(pv, src, targets, history_cost_fn(k=K_PRIMARY),
                                  allowed_rel_types=ALLOWED, max_hops=MAX_HOPS)
        if p1 is None or pK is None:
            continue
        b1, rep1 = decompose(pv, p1.edges)
        certified = abs(cost_at_k(b1, rep1, K_PRIMARY) - pK.cost) < TOL
        checked_grid += 1
        for i in range(GRID_POINTS):
            k = K_LO + (K_PRIMARY - K_LO) * i / (GRID_POINTS - 1)
            opt = exact_history_search(pv, src, targets, history_cost_fn(k=k),
                                       allowed_rel_types=ALLOWED, max_hops=MAX_HOPS)
            here = cost_at_k(b1, rep1, k)
            if opt is not None and here < opt.cost - TOL:
                grid_unsound.append({"config_id": cid, "entry": sw["entry"],
                                     "k": k, "reason": "p_star cheaper than optimum"})
                break
            if certified and opt is not None and here > opt.cost + TOL:
                grid_unsound.append({"config_id": cid, "entry": sw["entry"],
                                     "k": k, "reason": "certified but not optimal here"})
                break

    # ---- verification layer 2: independent Pareto reference ---------------- #
    ref_rng = random.Random(SEED)
    ref_targets = list(switches)
    if len(ref_targets) > REF_SUBSAMPLE:
        ref_rng.shuffle(ref_targets)
        ref_targets = ref_targets[:REF_SUBSAMPLE]
    ref_disagree = []
    for sw in ref_targets:
        ei, new_type = configs[sw["config_id"]]
        pv = perturb(view, ei, new_type)
        src = [i for i in view.find(name=sw["entry"])
               if view.nodes[i].name == sw["entry"]]
        refK = pareto_reference_cost(pv, src, targets,
                                     history_cost_fn(k=K_PRIMARY),
                                     ALLOWED, MAX_HOPS)
        if refK is None or abs(refK - sw["kK_cost"]) > 1e-6:
            ref_disagree.append({"config_id": sw["config_id"], "entry": sw["entry"],
                                 "production": sw["kK_cost"], "reference": refK})

    # ---- analysis ----------------------------------------------------------- #
    edges_sorted = sorted(per_edge)
    def clusters(num_key, den_key):
        return [(per_edge[e][num_key], per_edge[e][den_key]) for e in edges_sorted]

    def rate_block(num_key, den_key):
        num = sum(per_edge[e][num_key] for e in edges_sorted)
        den = sum(per_edge[e][den_key] for e in edges_sorted)
        pt, lo, hi = cluster_bootstrap_rate(clusters(num_key, den_key),
                                            random.Random(SEED))
        w = wilson(num, den)
        return {"k": num, "n": den, "rate": (num / den if den else 0.0),
                "cluster_bootstrap_95": [lo, hi],
                "wilson_95_ignores_clustering": [w[1], w[2]]}

    paired = []
    n_plus = n_minus = n_ties = 0
    for e in edges_sorted:
        d = per_edge[e]
        if d["within_pairs"] == 0 or d["across_pairs"] == 0:
            continue
        w = d["within_switch"] / d["within_pairs"]
        a = d["across_switch"] / d["across_pairs"]
        paired.append((w, a))
        if w > a:
            n_plus += 1
        elif a > w:
            n_minus += 1
        else:
            n_ties += 1
    sign_p, sign_n = exact_sign_test(n_plus, n_minus)
    pd_pt, pd_lo, pd_hi = cluster_bootstrap_paired_diff(paired, random.Random(SEED))

    def strat_rate(s):
        num = sum(per_edge[e][f"{s}_switch"] for e in edges_sorted)
        den = sum(per_edge[e][f"{s}_pairs"] for e in edges_sorted)
        pt, lo, hi = cluster_bootstrap_rate(
            [(per_edge[e][f"{s}_switch"], per_edge[e][f"{s}_pairs"])
             for e in edges_sorted], random.Random(SEED))
        w = wilson(num, den)
        return {"k": num, "n": den, "rate": (num / den if den else 0.0),
                "cluster_bootstrap_95": [lo, hi],
                "wilson_95_ignores_clustering": [w[1], w[2]]}

    def cnt_block(d):
        return {kk: {"k": v["switch"], "n": v["pairs"],
                     "rate": (v["switch"] / v["pairs"] if v["pairs"] else 0.0)}
                for kk, v in sorted(d.items())}

    summary = {
        "experiment": "E2b exhaustive single-edge boundary census",
        "protocol": "docs/conference_2026/03_BOUNDARY_PREREGISTRATION.md",
        "protocol_sha256_runtime": proto_sha,
        "protocol_sha256_frozen": PROTOCOL_SHA_FROZEN,
        "protocol_matches_frozen": protocol_ok,
        "base_graph_sha256": base_sha,
        "seed_for_resampling_only": SEED,
        "k_lo": K_LO, "k_primary": K_PRIMARY,
        "k_sensitivity_grid": K_SENSITIVITY,
        "frame": {"entries": len(entries), "entry_names": entry_names,
                  "cone_edges": len(cone), "configurations": len(configs),
                  "pairs": len(configs) * len(entries),
                  "costable_types": len(costable),
                  "within_modal_types": sorted(modal),
                  "across_modal_types": sorted(set(costable) - modal)},
        "completed_configurations": len(configs),
        "is_full_census": limit is None,
        "infeasible_pairs": totals["infeasible_pairs"],
        "primary_outcome_genuine_switch": rate_block("switch", "pairs"),
        "route_change": rate_block("route_change", "pairs"),
        "tie": rate_block("tie", "pairs"),
        "secondary_O1_static_change": rate_block("o1", "pairs"),
        "certified_pairs": totals["certified"],
        "by_stratum_genuine_switch": {"within": strat_rate("within"),
                                      "across": strat_rate("across")},
        "primary_test_H_B2": {
            "H0": "within-modal and across-modal switch rates equal within edge",
            "statistic": "mean over cone edges of (within rate - across rate)",
            "mean_paired_difference": pd_pt,
            "cluster_bootstrap_95": [pd_lo, pd_hi],
            "bootstrap_resamples": BOOTSTRAP,
            "edges_compared": len(paired),
            "edges_within_gt_across": n_plus,
            "edges_across_gt_within": n_minus,
            "edges_equal": n_ties,
            "exact_sign_test_p_two_sided": sign_p,
            "sign_test_n_non_ties": sign_n,
        },
        "k_sensitivity_pair_level": {
            str(K2): {"k": ksens_counts[K2],
                      "n": totals["feasible_pairs"],
                      "rate": (ksens_counts[K2] / totals["feasible_pairs"]
                               if totals["feasible_pairs"] else 0.0)}
            for K2 in K_SENSITIVITY},
        "certificate_accuracy": {
            "feasible_pairs": totals["feasible_pairs"],
            "false_invariant_certifications": totals["false_invariant"],
            "grid_checked_pairs": checked_grid,
            "grid_unsound_cases": len(grid_unsound),
            "grid_unsound_detail": grid_unsound[:50],
            "reference_checked_cases": len(ref_targets),
            "reference_disagreements": len(ref_disagree),
            "reference_disagreement_detail": ref_disagree[:50],
        },
        "mechanism": {
            "n_genuine_switches": len(switches),
            "switches_with_negative_dR": sum(1 for s in switches if s["dR"] < -TOL),
            "switches_with_nonnegative_dR": sum(1 for s in switches if s["dR"] >= -TOL),
            "dR_values": sorted({s["dR"] for s in switches}),
            "dB_range": ([min(s["dB"] for s in switches),
                          max(s["dB"] for s in switches)] if switches else None),
            "k_star_values": sorted({s["k_star"] for s in switches
                                     if s["k_star"] is not None}),
            "k_star_inside_interval": sum(
                1 for s in switches
                if s["k_star"] is not None and K_LO < s["k_star"] <= K_PRIMARY),
        },
        "exploratory_breakdowns": {
            "by_entry": cnt_block(by_entry),
            "by_old_category": cnt_block(by_old_cat),
            "by_new_category": cnt_block(by_new_cat),
            "by_baseline_repeat_mass": cnt_block(by_baseline_R),
            "by_edge_on_baseline_route": {
                "on": {"k": on_route_counts[("on", "switch")],
                       "n": on_route_counts[("on", "pairs")]},
                "off": {"k": on_route_counts[("off", "switch")],
                        "n": on_route_counts[("off", "pairs")]},
            },
        },
        "compute": {
            "wall_seconds_total": round(time.time() - t_start, 2),
            "mean_ms_per_configuration": round(1000 * sum(runtimes) / max(len(runtimes), 1), 3),
            "max_ms_per_configuration": round(1000 * max(runtimes), 3) if runtimes else None,
        },
        "environment": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "machine": platform.machine(),
        },
    }

    (OUT_DIR / "census_summary.json").write_text(
        json.dumps(summary, indent=1, sort_keys=True), encoding="utf-8")
    (OUT_DIR / "census_switches.json").write_text(
        json.dumps(switches, indent=1, sort_keys=True), encoding="utf-8")

    print(f"protocol matches frozen hash: {protocol_ok}")
    print(f"frame: {len(entries)} entries, {len(cone)} cone edges, "
          f"{len(configs)} configurations, "
          f"{len(configs)*len(entries)} pairs")
    print(f"genuine switches: {totals['switch']}/{totals['feasible_pairs']} pairs")
    print(f"within {summary['by_stratum_genuine_switch']['within']['k']}/"
          f"{summary['by_stratum_genuine_switch']['within']['n']}  "
          f"across {summary['by_stratum_genuine_switch']['across']['k']}/"
          f"{summary['by_stratum_genuine_switch']['across']['n']}")
    print(f"paired diff {pd_pt:+.6f} CI [{pd_lo:+.6f},{pd_hi:+.6f}] "
          f"sign p={sign_p:.4g} (+{n_plus}/-{n_minus}, ties {n_ties})")
    print(f"certificate false-invariant {totals['false_invariant']}; "
          f"grid-unsound {len(grid_unsound)}/{checked_grid}; "
          f"reference disagreements {len(ref_disagree)}/{len(ref_targets)}")
    print(f"wrote {OUT_DIR}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None,
                    help="smoke test: evaluate only the first N configurations")
    a = ap.parse_args()
    main(limit=a.limit)
