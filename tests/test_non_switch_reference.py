"""Tests for the independent non-switch validation reference.

The reference in `tools/validate_non_switch_reference.py` is the thing the
validation's conclusion rests on, so it needs its own pinning: a reference that
silently returned a wrong route, or that could not detect a route switch at all,
would pass the whole non-switch population vacuously.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from stealthpath.ad_schema import DEFAULT_TRAVERSAL_SET, GPO_EXPANSION_EDGES, category_of
from stealthpath.graph import AttackGraph
from stealthpath.planners.exact_history import exact_history_search
from stealthpath.risk import history_cost_fn, weight_of

BASE = ROOT / "data" / "goad_graph.json"
ALLOWED = set(DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES)
MAX_HOPS = 20


def _load_module():
    path = ROOT / "tools" / "validate_non_switch_reference.py"
    if not path.exists():                              # pragma: no cover
        pytest.skip("validation tool not present")
    spec = importlib.util.spec_from_file_location("_nsref", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def ref():
    return _load_module()


@pytest.fixture(scope="module")
def view():
    if not BASE.exists():                              # pragma: no cover
        pytest.skip("frozen collection not present in this checkout")
    return AttackGraph.load(BASE).with_gpo_expansion()


ENTRIES = ["SAMWELL.TARLY@NORTH.SEVENKINGDOMS.LOCAL",
           "SQL_SVC@NORTH.SEVENKINGDOMS.LOCAL",
           "TYWIN.LANNISTER@SEVENKINGDOMS.LOCAL"]


@pytest.mark.parametrize("name", ENTRIES)
@pytest.mark.parametrize("k", [1.0, 1.2, 2.0])
def test_reference_optimum_matches_the_production_search(ref, view, name, k):
    """Two structurally different searches must agree on the optimal cost."""
    targets = sorted(view.tier0_targets())
    src = view.find(name=name)
    prod = exact_history_search(view, src, targets, history_cost_fn(k=k),
                                allowed_rel_types=ALLOWED, max_hops=MAX_HOPS)
    cost, route = ref.label_correcting_route(view, src, targets,
                                             history_cost_fn(k=k), ALLOWED,
                                             MAX_HOPS)
    assert prod is not None and cost is not None
    assert cost == pytest.approx(prod.cost, abs=1e-9)
    assert route


@pytest.mark.parametrize("name", ENTRIES)
def test_the_returned_route_is_a_walk_that_prices_to_the_returned_optimum(
        ref, view, name):
    """Regression: parent pointers must survive Pareto pruning.

    The first implementation stored a parent as a *position* in the parent
    state's label list. Dominated labels are removed from that list, so the
    positions of surviving labels shift and a child's recorded slot can come to
    name a different label. The search still returned the right cost; the
    reconstructed route was a different, cheaper-looking walk. It surfaced
    because `B(route)` stopped equalling the k=1 optimum, and because the
    reference then failed to detect any of the 84 known switches. Labels now
    carry immutable ids.
    """
    targets = sorted(view.tier0_targets())
    src = view.find(name=name)
    k = 2.0
    cost, route = ref.label_correcting_route(view, src, targets,
                                             history_cost_fn(k=k), ALLOWED,
                                             MAX_HOPS)
    assert cost is not None
    # contiguity: a real walk from a source to a target
    assert view.edges[route[0]].source in set(src)
    assert view.edges[route[-1]].target in set(targets)
    for a, b in zip(route, route[1:]):
        assert view.edges[a].target == view.edges[b].source
    assert len(route) <= MAX_HOPS
    # pricing: the route, re-priced from scratch, is worth the returned optimum
    seen: set[str] = set()
    total = 0.0
    for ei in route:
        rel = view.edges[ei].rel_type
        w = weight_of(rel)
        total += w * k if category_of(rel) in seen else w
        seen.add(category_of(rel))
    assert total == pytest.approx(cost, abs=1e-9)


@pytest.mark.parametrize("name", ENTRIES)
def test_decompose_reproduces_the_model_cost_at_several_k(ref, view, name):
    """B and R must satisfy C_k = B + (k-1)R against the search's own answer."""
    targets = sorted(view.tier0_targets())
    src = view.find(name=name)
    cost1, route1 = ref.label_correcting_route(view, src, targets,
                                               history_cost_fn(k=1.0), ALLOWED,
                                               MAX_HOPS)
    b, r = ref.decompose_route(view, route1)
    assert b == pytest.approx(cost1, abs=1e-9)         # B(P) = C_1(P)
    for k in (1.0, 1.5, 2.0, 3.0):
        seen: set[str] = set()
        direct = 0.0
        for ei in route1:
            rel = view.edges[ei].rel_type
            w = weight_of(rel)
            direct += w * k if category_of(rel) in seen else w
            seen.add(category_of(rel))
        assert b + (k - 1.0) * r == pytest.approx(direct, abs=1e-9)


def test_the_reference_can_actually_detect_a_route_switch(ref, view):
    """Positive control: a validator that cannot fail is not a validator.

    `SQL_SVC` retyped at the edge the census records as switching must come back
    with its k=1 optimum strictly beaten at k=2, i.e. the reference reports a
    genuine switch where the census found one.
    """
    switches = ROOT / "results" / "conference_2026" / "census_switches.json"
    if not switches.exists():                          # pragma: no cover
        pytest.skip("census artifact not present in this checkout")
    import json
    rows = json.loads(switches.read_text(encoding="utf-8"))
    rows = rows["switches"] if isinstance(rows, dict) else rows
    assert rows, "census recorded switches but the artifact is empty"
    row = rows[0]
    targets = sorted(view.tier0_targets())
    pv = ref.perturb(view, int(row["edge_index"]), row["new_type"])
    src = pv.find(name=row["entry"])
    c1, r1 = ref.label_correcting_route(pv, src, targets,
                                        history_cost_fn(k=1.0), ALLOWED,
                                        MAX_HOPS)
    cK, _rK = ref.label_correcting_route(pv, src, targets,
                                         history_cost_fn(k=2.0), ALLOWED,
                                         MAX_HOPS)
    b, r = ref.decompose_route(pv, r1)
    assert c1 is not None and cK is not None
    assert b + r > cK + 1e-6, "reference failed to detect a recorded switch"
