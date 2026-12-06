"""Controlled single-edge boundary experiment (Stage 4B / E2).

Implements docs/execution_2026-11/04_BOUNDARY_EXPERIMENT_PREREGISTRATION.md
exactly. Re-hashes that protocol at run time and records the hash. Perturbs the
frozen graph IN MEMORY only (one edge's rel_type), never on disk.

    python -I tools/boundary_experiment.py            # full N=240 run

Writes results/execution_2026-11/{boundary_raw.json, boundary_summary.json}.
Deterministic given the seed and the frozen base-graph hash.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
from collections import Counter, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from stealthpath.ad_schema import DEFAULT_TRAVERSAL_SET, GPO_EXPANSION_EDGES, category_of
from stealthpath.analysis.certificate import cost_at_k, crossover_k, decompose
from stealthpath.graph import AttackGraph, Edge
from stealthpath.planners.exact_history import category_representatives, exact_history_search
from stealthpath.risk import PROVISIONAL_WEIGHTS, history_cost_fn, weight_of

# ---- frozen protocol parameters (must match preregistration) ---------------- #
PROTOCOL = ROOT / "docs" / "execution_2026-11" / "04_BOUNDARY_EXPERIMENT_PREREGISTRATION.md"
PROTOCOL_SHA_FROZEN = "32488aab8d9000c090b4e08bfeaa85144e2d446c2a7d7cf43294d8e93fe8848b"
BASE = ROOT / "data" / "goad_graph.json"
BASE_SHA = "3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2"
ENTRIES = ["SAMWELL.TARLY@NORTH", "SQL_SVC@NORTH", "TYWIN.LANNISTER@SEVENKINGDOMS"]
ALLOWED = set(DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES)
MAX_HOPS = 20
SEED = 20261127
N_PER_STRATUM = 120
K_PRIMARY = 2.0
K_SENSITIVITY = [1.2, 1.5, 3.0, 5.0]
GRID_POINTS = 15
TOL = 1e-9
OUT_DIR = ROOT / "results" / "execution_2026-11"


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---- independent Pareto reference (FIFO label-correcting) -------------------- #
def pareto_reference_cost(graph, sources, targets, cost, allowed, max_hops):
    allowed = set(allowed); tset = set(targets)
    reps = category_representatives(graph, allowed)

    def synth(cats):
        return tuple(reps[c] for c in sorted(cats) if c in reps)

    from collections import defaultdict
    labels = defaultdict(list)

    def add(key, g, h):
        lst = labels[key]
        if any(g2 <= g + TOL and h2 <= h for g2, h2 in lst):
            return False
        lst[:] = [(g2, h2) for g2, h2 in lst if not (g <= g2 + TOL and h <= h2)]
        lst.append((g, h)); return True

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
        if node in tset:
            for g, h in lst:
                if h > 0 and (best is None or g < best - TOL):
                    best = g
    return best


# ---- sampling frame: reachable s->t cone ------------------------------------ #
def reachable_cone(view) -> list[int]:
    srcs = set()
    for e in ENTRIES:
        srcs.update(view.find(name=e))
    tg = set(view.tier0_targets())
    fwd = set(srcs); q = deque(srcs)
    while q:
        n = q.popleft()
        for ei in view.out_edge_indices(n):
            e = view.edges[ei]
            if e.rel_type in ALLOWED and e.target not in fwd:
                fwd.add(e.target); q.append(e.target)
    inc = {}
    for e in view.edges:
        if e.rel_type in ALLOWED:
            inc.setdefault(e.target, []).append(e.source)
    bwd = set(tg); q = deque(tg)
    while q:
        n = q.popleft()
        for s in inc.get(n, ()):
            if s not in bwd:
                bwd.add(s); q.append(s)
    return [ei for ei, e in enumerate(view.edges)
            if e.rel_type in DEFAULT_TRAVERSAL_SET and e.source in fwd and e.target in bwd]


# ---- perturb one edge's rel_type (in memory) -------------------------------- #
def perturb(base_view, edge_index: int, new_type: str) -> AttackGraph:
    edges = list(base_view.edges)
    old = edges[edge_index]
    edges[edge_index] = Edge(old.source, old.target, new_type, dict(old.props))
    return AttackGraph(base_view.nodes, edges, provenance=dict(base_view.provenance))


def solve(view, entry, k):
    return exact_history_search(view, view.find(name=entry), sorted(view.tier0_targets()),
                                history_cost_fn(k=k), allowed_rel_types=ALLOWED, max_hops=MAX_HOPS)


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d
    return (p, max(0.0, centre - half), min(1.0, centre + half))


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    proto_sha = sha256_of(PROTOCOL)
    base_sha = sha256_of(BASE)
    assert base_sha == BASE_SHA, f"base graph hash changed: {base_sha}"
    protocol_ok = proto_sha == PROTOCOL_SHA_FROZEN

    base = AttackGraph.load(BASE)
    view = base.with_gpo_expansion()
    cone = reachable_cone(view)

    # retype universe by stratum (by NEW type weight)
    costable = {t: weight_of(t) for t in DEFAULT_TRAVERSAL_SET
                if t in PROVISIONAL_WEIGHTS}
    modal = sorted(t for t, w in costable.items() if abs(w - 4.0) < TOL)
    offmodal = sorted(t for t, w in costable.items() if abs(w - 4.0) >= TOL)

    rng = random.Random(SEED)

    # baseline static (k=1) routes for O1
    baseline = {e: (lambda p: p.rel_types(view) if p else None)(solve(view, e, 1.0))
                for e in ENTRIES}

    def sample(stratum_types, n):
        out = []
        seen = set()
        guard = 0
        while len(out) < n and guard < n * 200:
            guard += 1
            ei = rng.choice(cone)
            cur = view.edges[ei].rel_type
            choices = [t for t in stratum_types if t != cur]
            if not choices:
                continue
            t2 = rng.choice(choices)
            if (ei, t2) in seen:
                continue
            seen.add((ei, t2)); out.append((ei, t2))
        return out

    perts = ([("within", ei, t) for ei, t in sample(modal, N_PER_STRATUM)]
             + [("across", ei, t) for ei, t in sample(offmodal, N_PER_STRATUM)])

    raw = []
    for idx, (stratum, ei, new_type) in enumerate(perts):
        old = view.edges[ei]
        # perturb() rebuilds from the gpo-view edge list, so pv IS the perturbed
        # view already — no second expansion, and the retyped edge stays walkable
        # because new_type is always a DEFAULT_TRAVERSAL_SET (costable) type.
        pv = perturb(view, ei, new_type)
        rec = {
            "id": idx, "stratum": stratum, "edge_index": ei,
            "source": view.node(old.source).name, "target": view.node(old.target).name,
            "old_type": old.rel_type, "old_weight": weight_of(old.rel_type),
            "old_category": category_of(old.rel_type),
            "new_type": new_type, "new_weight": weight_of(new_type),
            "new_category": category_of(new_type), "entries": {},
        }
        any_switch = False
        any_static_change = False
        for entry in ENTRIES:
            p1 = solve(pv, entry, 1.0)
            pK = solve(pv, entry, K_PRIMARY)
            if p1 is None or pK is None:
                rec["entries"][entry] = {"infeasible": True}
                continue
            r1, rK = p1.rel_types(pv), pK.rel_types(pv)
            b1, rep1 = decompose(pv, p1.edges)
            bK, repK = decompose(pv, pK.edges)
            # certified: P* (k=1 route) still optimal at K
            pstar_at_K = cost_at_k(b1, rep1, K_PRIMARY)
            certified = abs(pstar_at_K - pK.cost) < TOL
            route_change = r1 != rK
            genuine_switch = route_change and (pK.cost < pstar_at_K - TOL)
            tie = route_change and certified
            static_change = (r1 != baseline[entry])
            any_switch |= genuine_switch
            any_static_change |= static_change
            dB, dR = bK - b1, repK - rep1
            kstar = crossover_k(dB, dR)
            # dense-grid certificate soundness (interior points)
            grid_sound = True
            if rep1 > TOL or genuine_switch:        # only non-trivial cases need the grid
                for i in range(GRID_POINTS):
                    k = 1.0 + (K_PRIMARY - 1.0) * i / (GRID_POINTS - 1)
                    opt = solve(pv, entry, k)
                    if opt is not None and cost_at_k(b1, rep1, k) < opt.cost - TOL:
                        grid_sound = False  # P* cheaper than optimum => impossible; sanity
                    if certified and opt is not None and cost_at_k(b1, rep1, k) > opt.cost + TOL:
                        grid_sound = False  # certified invariant but P* not optimal here
            # K-sensitivity
            ksens = {}
            for K2 in K_SENSITIVITY:
                pk2 = solve(pv, entry, K2)
                ksens[str(K2)] = (pk2 is not None and pk2.rel_types(pv) != r1
                                  and pk2.cost < cost_at_k(b1, rep1, K2) - TOL)
            ent = {
                "infeasible": False, "k1_cost": round(p1.cost, 6), "k1_hops": p1.length,
                "kK_cost": round(pK.cost, 6), "route_change": route_change,
                "genuine_switch": genuine_switch, "tie": tie, "certified": certified,
                "static_change_vs_baseline": static_change,
                "B1": round(b1, 6), "R1": round(rep1, 6), "dB": round(dB, 6),
                "dR": round(dR, 6), "k_star": None if kstar is None else round(kstar, 6),
                "grid_sound": grid_sound, "k_sensitivity": ksens,
            }
            # independent reference on genuine switches (critical cases)
            if genuine_switch:
                refK = pareto_reference_cost(pv, pv.find(name=entry),
                                             sorted(pv.tier0_targets()),
                                             history_cost_fn(k=K_PRIMARY), ALLOWED, MAX_HOPS)
                ent["reference_kK_cost"] = None if refK is None else round(refK, 6)
                ent["reference_agrees"] = refK is not None and abs(refK - pK.cost) < 1e-6
            rec["entries"][entry] = ent
        rec["O2_any_genuine_switch"] = any_switch
        rec["O1_any_static_change"] = any_static_change
        raw.append(rec)

    # ---- aggregate ---------------------------------------------------------- #
    def rate_by_stratum(key):
        out = {}
        for s in ("within", "across"):
            rows = [r for r in raw if r["stratum"] == s]
            k = sum(1 for r in rows if r[key])
            out[s] = {"k": k, "n": len(rows), "wilson": wilson(k, len(rows))}
        return out

    o2 = rate_by_stratum("O2_any_genuine_switch")
    o1 = rate_by_stratum("O1_any_static_change")

    # permutation test on O2 stratum difference
    obs = o2["across"]["wilson"][0] - o2["within"]["wilson"][0]
    labels = [r["stratum"] for r in raw]
    vals = [1 if r["O2_any_genuine_switch"] else 0 for r in raw]
    prng = random.Random(SEED)
    n_across = labels.count("across")
    ge = 0
    PERM = 10000
    for _ in range(PERM):
        perm = vals[:]
        prng.shuffle(perm)
        a = sum(perm[:n_across]) / n_across
        w = sum(perm[n_across:]) / (len(perm) - n_across)
        if abs(a - w) >= abs(obs) - 1e-12:
            ge += 1
    perm_p = ge / PERM

    # certificate accuracy
    feas_pairs = [(r, e) for r in raw for e in ENTRIES
                  if not r["entries"][e].get("infeasible")]
    false_invariant = sum(
        1 for r, e in feas_pairs
        if r["entries"][e]["certified"] and r["entries"][e]["genuine_switch"])
    grid_unsound = sum(1 for r, e in feas_pairs if not r["entries"][e]["grid_sound"])
    ref_checked = [(r, e) for r, e in feas_pairs if "reference_agrees" in r["entries"][e]]
    ref_disagree = sum(1 for r, e in ref_checked if not r["entries"][e]["reference_agrees"])

    # K-sensitivity rates (any entry switch at K)
    ksens_rates = {}
    for K2 in K_SENSITIVITY:
        kcount = sum(1 for r in raw
                     if any(r["entries"][e].get("k_sensitivity", {}).get(str(K2))
                            for e in ENTRIES if not r["entries"][e].get("infeasible")))
        ksens_rates[str(K2)] = {"k": kcount, "n": len(raw), "wilson": wilson(kcount, len(raw))}

    infeasible_pairs = sum(1 for r in raw for e in ENTRIES
                           if r["entries"][e].get("infeasible"))

    summary = {
        "experiment": "single-edge boundary (E2)",
        "protocol": "docs/execution_2026-11/04_BOUNDARY_EXPERIMENT_PREREGISTRATION.md",
        "protocol_sha256_runtime": proto_sha,
        "protocol_sha256_frozen": PROTOCOL_SHA_FROZEN,
        "protocol_matches_frozen": protocol_ok,
        "base_graph_sha256": base_sha,
        "seed": SEED, "n_perturbations": len(raw),
        "n_per_stratum": N_PER_STRATUM, "cone_frame_size": len(cone),
        "k_primary": K_PRIMARY, "k_lo": 1.0,
        "entries": ENTRIES,
        "primary_O2_genuine_switch_rate": o2,
        "secondary_O1_static_change_rate": o1,
        "permutation_test": {
            "statistic_observed": obs, "permutations": PERM,
            "p_two_sided": perm_p, "unit": "perturbation",
            "H0": "O2 rate equal across strata",
        },
        "certificate_accuracy": {
            "feasible_pairs": len(feas_pairs),
            "false_invariant_certifications": false_invariant,
            "grid_unsound_cases": grid_unsound,
            "reference_checked_cases": len(ref_checked),
            "reference_disagreements": ref_disagree,
        },
        "k_sensitivity_any_switch_rate": ksens_rates,
        "infeasible_pairs": infeasible_pairs,
        "new_type_weight_strata": {
            "within_modal_types": modal, "across_modal_types": offmodal},
    }

    (OUT_DIR / "boundary_raw.json").write_text(
        json.dumps(raw, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    (OUT_DIR / "boundary_summary.json").write_text(
        json.dumps(summary, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")

    print(f"protocol matches frozen hash: {protocol_ok}")
    print(f"N={len(raw)}  cone={len(cone)}  infeasible pairs={infeasible_pairs}")
    print(f"O2 genuine-switch: within {o2['within']['k']}/{o2['within']['n']} "
          f"({o2['within']['wilson'][0]:.3f}), across {o2['across']['k']}/{o2['across']['n']} "
          f"({o2['across']['wilson'][0]:.3f})")
    print(f"O1 static-change:  within {o1['within']['k']}/{o1['within']['n']}, "
          f"across {o1['across']['k']}/{o1['across']['n']}")
    print(f"permutation p (two-sided) = {perm_p:.4f}  (obs diff {obs:+.3f})")
    print(f"certificate false-invariant = {false_invariant}; grid-unsound = {grid_unsound}; "
          f"reference disagreements = {ref_disagree}/{len(ref_checked)}")
    print("K-sensitivity (any-entry switch):",
          {K: f"{v['k']}/{v['n']}" for K, v in ksens_rates.items()})
    print(f"wrote {OUT_DIR/'boundary_raw.json'} and boundary_summary.json")


if __name__ == "__main__":
    main()
