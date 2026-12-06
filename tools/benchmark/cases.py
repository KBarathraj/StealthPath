"""Case sets C0-C4, built deterministically from the frozen census record
(clarification v1 §9; 18_BENCHMARK_PREREGISTRATION.md §5)."""
from __future__ import annotations

import random
from collections import defaultdict

from stealthpath.planners.exact_history import exact_history_search
from stealthpath.risk import history_cost_fn
from tools.robustness import frame as F

KS = (1.2, 2.0)
SEED_C2 = 20261204
SEED_C4 = 20261205
N_C2 = 5000
C2_MIN_PER_STRATUM = 3
N_C4 = 200
N_C4W = 50


def base_static_routes(view, table, targets, entries) -> dict:
    """Each entry's static (k = 1) route edges on the unperturbed view."""
    out = {}
    for name, src in entries:
        p = exact_history_search(view, [src], targets, history_cost_fn(table, 1.0),
                                 allowed_rel_types=F.ALLOWED, max_hops=F.MAX_HOPS)
        out[name] = frozenset(p.edges) if p else frozenset()
    return out


def c2_sample(frame: F.CensusFrame, on_route_edges: dict) -> list[dict]:
    """5,000 (config, entry) pairs, stratified by
    (entry, within/across, R1 > 0, perturbed edge on the entry's static route).

    Allocation: min(size, 3) per non-empty stratum, then the remainder in
    proportion to stratum size by largest remainder (ties: stratum key order),
    capped at stratum size. Draws: one Random(SEED_C2), strata in sorted key
    order, `sample` over each stratum's pairs in census order. The final list is
    shuffled with the same generator to spread drift across strata."""
    strata: dict = defaultdict(list)
    for cid, ei, _ in frame.configs:
        for name, _src in frame.entries:
            r = frame.stored[(cid, name)]
            key = (name, r["stratum"], float(r["R1"]) > 0, ei in on_route_edges[name])
            strata[key].append((cid, name))
    keys = sorted(strata)
    total = sum(len(strata[k]) for k in keys)
    alloc = {k: min(len(strata[k]), C2_MIN_PER_STRATUM) for k in keys}
    remaining = N_C2 - sum(alloc.values())
    quotas = {k: remaining * len(strata[k]) / total for k in keys}
    for k in keys:
        alloc[k] = min(len(strata[k]), alloc[k] + int(quotas[k]))
    left = N_C2 - sum(alloc.values())
    order = sorted(keys, key=lambda k: (-(quotas[k] - int(quotas[k])), k))
    while left > 0:
        moved = False
        for k in order:
            if left == 0:
                break
            if alloc[k] < len(strata[k]):
                alloc[k] += 1
                left -= 1
                moved = True
        if not moved:
            raise RuntimeError("cannot allocate C2 sample")
    rng = random.Random(SEED_C2)
    cases = []
    for k in keys:
        for cid, name in rng.sample(strata[k], alloc[k]):
            cases.append({"config_id": cid, "entry": name,
                          "stratum": list(k[1:]), "R1_pos": k[2], "on_route": k[3]})
    rng.shuffle(cases)
    assert len(cases) == N_C2 and len({(c["config_id"], c["entry"]) for c in cases}) == N_C2
    return cases


def c4_perturbations() -> list[int]:
    return random.Random(SEED_C4).sample(range(F.N_CONFIGS), N_C4)
