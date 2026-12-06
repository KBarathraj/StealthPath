"""Targeted tests for the robustness harnesses (tools/robustness/).

They pin the parts a silent error would corrupt without failing loudly:
principal identity, scenario provenance, the production anchor, the exact tie
bounds, TrustedBy handling, the decomposition, and that nothing frozen moves.
"""
from __future__ import annotations

import dataclasses
import gzip
import csv
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from stealthpath.ad_schema import EDGE_CATEGORIES  # noqa: E402
from stealthpath.analysis.certificate import decompose  # noqa: E402
from stealthpath.planners.exact_history import exact_history_search  # noqa: E402
from stealthpath.risk import PROVISIONAL_WEIGHTS, history_cost_fn  # noqa: E402

from tools.robustness import frame as F  # noqa: E402
from tools.robustness import scenarios as S  # noqa: E402
from tools.robustness import harness as H  # noqa: E402
from tools.robustness.search_b import decompose_b, search_b  # noqa: E402
from tools.robustness.tie_bounds import anchor_switch  # noqa: E402

needs_census = pytest.mark.skipif(
    not (F.RES / "census_pairs.csv.gz").exists()
    or not (F.RES / "baseline_ties" / "tie_bounds_exact.json").exists(),
    reason="census / tie artifacts are not tracked in a fresh clone")


@pytest.fixture(scope="module")
def view():
    return F.load_view()


# ---- Gate G ---------------------------------------------------------------- #
@needs_census
def test_gate_g_resolves_24_distinct_user_nodes_and_excludes_certtemplates(view):
    g = F.gate_g(view)
    assert g["passed"] and g["resolved_ids"] == F.EXPECTED_IDS
    assert len(set(g["resolved_ids"].values())) == 24
    assert {k: [i for i, _ in v] for k, v in g["collisions"].items()} == \
        {k: [i] for k, i in F.CERTTEMPLATE_COLLISIONS.items()}
    for nm, ct in F.CERTTEMPLATE_COLLISIONS.items():
        assert view.nodes[ct].kind == "CertTemplate"
        assert g["resolved_ids"][nm] != ct
        assert g["certtemplate_out_degree_expansion_view"][ct] == 0


def test_name_only_lookup_would_have_picked_up_the_certtemplate(view):
    nm = "ADMINISTRATOR@ESSOS.LOCAL"
    by_name = [i for i, n in enumerate(view.nodes) if n.name == nm]
    assert sorted(by_name) == [9, 268]
    assert F.resolve_principals(view, [nm])["ids"] == {nm: 268}


def test_gate_g_fails_on_missing_principal(view):
    with pytest.raises(F.GateFailure):
        F.gate_g(view, names=["NOBODY@NOWHERE.LOCAL"] + list(F.EXPECTED_IDS)[:23])


def test_gate_g_fails_on_duplicated_name_in_frame(view):
    names = list(F.EXPECTED_IDS)
    with pytest.raises(F.GateFailure):
        F.gate_g(view, names=names[:23] + names[:1])


def test_two_user_nodes_with_one_name_is_a_resolution_problem():
    fake = SimpleNamespace(nodes=[SimpleNamespace(name="X", kind="User"),
                                  SimpleNamespace(name="X", kind="User")])
    res = F.resolve_principals(fake, ["X"])
    assert res["problems"] and "X" not in res["ids"]


# ---- scenario loading and hashes ------------------------------------------ #
def test_a0_table_equals_production_and_is_a_distinct_dict():
    table, prov = S.build_table("A0")
    assert table is not PROVISIONAL_WEIGHTS
    assert {k: v.weight for k, v in table.items()} == \
        {k: v.weight for k, v in PROVISIONAL_WEIGHTS.items()}
    assert all(p["value"] == p["production"] for p in prov.values())


def test_scenario_file_digest_is_enforced(monkeypatch):
    monkeypatch.setitem(S.FROZEN, "docs/conference_2026/robustness/scenarios_v1.json", "0" * 64)
    with pytest.raises(F.GateFailure):
        S.build_table("A0")


@pytest.mark.parametrize("sid", ["A1b", "A1c", "A4b", "P4", "P5"])
def test_unauthorised_scenarios_are_refused(sid):
    with pytest.raises(F.GateFailure):
        if sid.startswith("P"):
            S.build_partition(sid)
        else:
            S.build_table(sid)


def test_scenario_construction_is_deterministic_and_does_not_touch_production():
    before = S.snapshot_production()
    for sid in S.TIER1_A:
        a, pa = S.build_table(sid)
        b, pb = S.build_table(sid)
        assert {k: v.weight for k, v in a.items()} == {k: v.weight for k, v in b.items()}
        assert pa == pb
    assert S.snapshot_production() == before


def test_a3_moves_only_documented_types_and_production_is_unchanged():
    table, _ = S.build_table("A3")
    moved = {t for t in table if table[t].weight != PROVISIONAL_WEIGHTS[t].weight}
    assert moved == {"AddAllowedToAct", "AllowedToAct", "AddMember", "AddSelf"}
    assert PROVISIONAL_WEIGHTS["AddMember"].weight == 4.5


def test_hypothetical_values_keep_their_label():
    for sid in ("A1a", "A2a", "A2b", "A4a"):
        _, prov = S.build_table(sid)
        for t, p in prov.items():
            if not p["sourced_in_production"] and p["value"] != p["production"]:
                assert "hypothetical_unsourced_scenario" in p["provenance"], (sid, t)


# ---- partitions, TrustedBy ------------------------------------------------- #
def test_p0_is_production_categories_on_the_allowed_set():
    cm = S.build_partition("P0")
    assert cm.mapping == {t: EDGE_CATEGORIES[t] for t in F.ALLOWED}
    assert len(cm.categories()) == 10


def test_p1_splits_acl_abuse_along_channels_into_12_categories():
    cm = S.build_partition("P1")
    assert len(cm.categories()) == 12
    for t in F.ALLOWED:
        if EDGE_CATEGORIES[t] != "acl_abuse":
            assert cm(t) == EDGE_CATEGORIES[t]
    for t in ("GenericAll", "GenericWrite", "Owns", "WriteDacl", "WriteOwner"):
        assert set(PROVISIONAL_WEIGHTS[t].channels) == {"native_ad_sacl", "endpoint_named_rule"}
    for t in ("AddMember", "AddSelf"):
        assert set(PROVISIONAL_WEIGHTS[t].channels) == {"native_default_channel",
                                                       "endpoint_none_found"}


def test_trustedby_is_handled_explicitly():
    assert "TrustedBy" not in F.ALLOWED
    assert "TrustedBy" in PROVISIONAL_WEIGHTS
    for pid in S.TIER1_B:
        with pytest.raises(KeyError, match="TrustedBy has no category"):
            S.build_partition(pid)("TrustedBy")
    # held at production where the protocol says so (A0, A2, A3); A1a and A4a
    # move it as part of a whole-table transform in the frozen file, which is
    # inert because it is never traversed.
    for sid in ("A0", "A2a", "A2b", "A3"):
        table, _ = S.build_table(sid)
        assert table["TrustedBy"].weight == PROVISIONAL_WEIGHTS["TrustedBy"].weight
    for sid in ("A1a", "A4a"):
        table, prov = S.build_table(sid)
        assert "hypothetical_unsourced_scenario" in prov["TrustedBy"]["provenance"]


def test_trustedby_moved_in_an_a2_scenario_is_refused():
    spec = S.load_scenario_file()
    spec["scenarios"]["A2a"]["weights"]["TrustedBy"]["value"] = 4.0
    with pytest.raises(F.GateFailure, match="TrustedBy"):
        S.build_table("A2a", spec)


# ---- search, anchor, decomposition, certificate --------------------------- #
@needs_census
def test_study_b_search_under_p0_equals_production_search(view):
    targets = sorted(view.tier0_targets())
    cm = S.build_partition("P0")
    for src in (395, 676, 389, 267):
        for k in (1.0, 2.0, 5.0):
            a = exact_history_search(view, [src], targets, history_cost_fn(k=k),
                                     allowed_rel_types=F.ALLOWED, max_hops=F.MAX_HOPS)
            b = search_b(view, [src], targets, PROVISIONAL_WEIGHTS, k, cm, F.ALLOWED)
            assert a.edges == b.edges and a.cost == b.cost
            assert decompose(view, a.edges) == decompose_b(view, a.edges,
                                                           PROVISIONAL_WEIGHTS, cm)


def _config7000_row(study):
    with gzip.open(F.RES / "census_pairs.csv.gz", "rt", newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["config_id"] == "7000":
                ei, nt = int(r["edge_index"]), r["new_type"]
                break
    H._W.clear()
    H._init(study, "A0", "P0")
    before = S.snapshot_production()
    _, rows = H._config((7000, ei, nt))
    assert S.snapshot_production() == before
    return {r["entry"]: r for r in rows}


@needs_census
@pytest.mark.parametrize("study", ["A", "B"])
def test_config_7000_is_tie_selection_dependent(study):
    row = _config7000_row(study)["SQL_SVC@NORTH.SEVENKINGDOMS.LOCAL"]
    assert row["entry_node_id"] == 395
    assert row["genuine_switch"] == 1 and row["k_star"] == 1.0
    assert row["R1"] == 4.0 and row["tie_R_min"] == 0.0 and row["tie_R_max"] == 4.0
    assert row["switch_min_anchor"] == 0 and row["switch_max_anchor"] == 1
    assert row["tie_multi_seq"] == 1 and row["tie_anchor_in_range"] == 1


@needs_census
def test_anchor_is_the_production_search_route_in_study_b():
    rows = _config7000_row("B")
    H._W.clear()
    H._init("B", "A0", "P0")
    pv = F.perturb(H._W["view"], 0, "AddAllowedToAct")
    assert H._solve_k(pv, 395, 1.0).planner == "exact-history"
    assert H._solve_k(pv, 395, 2.0).planner == "robustness-study-b"
    for r in rows.values():
        assert r["gateC_max_residual"] < F.TOL
        cert = abs(r["B1"] + r["R1"] - r["kK_cost"]) < 1e-6
        assert bool(r["certified"]) == cert


def test_anchor_switch_is_monotone_in_repeat_mass():
    c1, cK = 15.1, 15.1
    vals = [anchor_switch(c1, cK, R, 2.0, F.TOL) for R in (0.0, 0.5, 4.0, 10.0)]
    assert vals == sorted(vals) and vals == [False, True, True, True]


# ---- refusal and no-overwrite --------------------------------------------- #
def test_harness_refuses_tier1_scenarios(tmp_path):
    with pytest.raises(SystemExit, match="refused"):
        H.run("A", "A1a", "P0", 1, 1, 1, allow_tier1=False, out_root=tmp_path)
    with pytest.raises(SystemExit, match="refused"):
        H.run("B", "A0", "P1", 1, 1, 1, allow_tier1=False, out_root=tmp_path)


def test_harness_refuses_to_overwrite(tmp_path):
    d = tmp_path / "A0_limit1"
    d.mkdir()
    (d / "pairs.csv.gz").write_bytes(b"x")
    with pytest.raises(SystemExit, match="no overwrite"):
        H.run("A", "A0", "P0", 1, 1, 1, allow_tier1=False, out_root=tmp_path)


def test_frozen_digests_hold_after_tests():
    F.verify_frozen()


# ---- Gate E independent reference ----------------------------------------- #
from tools.robustness.reference import decompose_types, reference_search  # noqa: E402


def test_reference_does_not_import_either_search():
    src = (ROOT / "tools" / "robustness" / "reference.py").read_text(encoding="utf-8")
    code = "\n".join(l for l in src.splitlines() if l.startswith(("import", "from")))
    assert "exact_history" not in code and "search_b" not in code
    assert "history_cost_fn" not in code and "heapq" not in code


@needs_census
def test_reference_agrees_with_both_searches_on_cost(view):
    targets = sorted(view.tier0_targets())
    cm = S.build_partition("P0")
    for src in (395, 676, 389, 267, 261):
        for k in (1.0, 1.5, 2.0, 5.0):
            a = exact_history_search(view, [src], targets, history_cost_fn(k=k),
                                     allowed_rel_types=F.ALLOWED, max_hops=F.MAX_HOPS)
            r = reference_search(view, [src], targets, PROVISIONAL_WEIGHTS, k, cm, F.ALLOWED)
            assert abs(a.cost - r.cost) < 1e-9
            b, rr = decompose_types([view.edges[e].rel_type for e in r.edges],
                                    PROVISIONAL_WEIGHTS, cm)
            assert abs(b + (k - 1) * rr - r.cost) < 1e-9


@needs_census
def test_reference_detects_the_config_7000_switch_and_sees_the_tie():
    with gzip.open(F.RES / "census_pairs.csv.gz", "rt", newline="", encoding="utf-8") as fh:
        row = next(r for r in csv.DictReader(fh)
                   if r["config_id"] == "7000" and r["entry"].startswith("SQL_SVC"))
    v = F.load_view()
    pv = F.perturb(v, int(row["edge_index"]), row["new_type"])
    cm = S.build_partition("P0")
    t = sorted(v.tier0_targets())
    r1 = reference_search(pv, [395], t, PROVISIONAL_WEIGHTS, 1.0, cm, F.ALLOWED)
    r2 = reference_search(pv, [395], t, PROVISIONAL_WEIGHTS, 2.0, cm, F.ALLOWED)
    assert abs(r1.cost - 15.1) < 1e-9 and abs(r2.cost - 15.1) < 1e-9
    # production anchor R = 4.0 re-prices to 19.1 > 15.1: a registered switch
    assert r2.cost < 15.1 + 4.0 - F.TOL
    assert r1.min_hops == r2.min_hops


def test_reference_min_hops_and_infeasibility_on_a_tiny_graph():
    from stealthpath.graph import AttackGraph, Edge, Node
    nodes = [Node(id=f"S-{i}", name=f"N{i}", kind="User") for i in range(4)]
    edges = [Edge(0, 1, "GenericAll", {}), Edge(1, 3, "GenericAll", {}),
             Edge(0, 2, "MemberOf", {}), Edge(2, 1, "MemberOf", {})]
    g = AttackGraph(nodes, edges)
    cm = S.build_partition("P0")
    r = reference_search(g, [0], [3], PROVISIONAL_WEIGHTS, 2.0, cm, F.ALLOWED)
    assert r.min_hops == 2 and r.hops in (2, 3)
    assert reference_search(g, [3], [0], PROVISIONAL_WEIGHTS, 2.0, cm, F.ALLOWED) is None
    assert reference_search(g, [0], [3], PROVISIONAL_WEIGHTS, 2.0, cm, F.ALLOWED,
                            max_hops=1) is None


# ---- P1_MEMORY_PROBE: layered (no cross-hop dominance) reference ---------- #
from tools.robustness.p1_probe import (  # noqa: E402
    layered_reference, search_b_instrumented)


def _chain_graph():
    """0 -> 3 directly by one expensive edge, or cheaply in three hops.
    A dominance rule that preferred fewer hops at a higher cost would lose the
    cheap route; a hop cap of 2 must remove it."""
    from stealthpath.graph import AttackGraph, Edge, Node
    nodes = [Node(id=f"S-{i}", name=f"N{i}", kind="User") for i in range(4)]
    edges = [Edge(0, 3, "GenericAll", {}), Edge(0, 1, "MemberOf", {}),
             Edge(1, 2, "MemberOf", {}), Edge(2, 3, "MemberOf", {})]
    return AttackGraph(nodes, edges)


def test_layered_reference_keeps_the_cheap_long_route_and_honours_the_cap():
    g, cm = _chain_graph(), S.build_partition("P1")
    W = PROVISIONAL_WEIGHTS
    full, _ = layered_reference(g, 0, [3], W, 1.0, cm, F.ALLOWED)
    capped, _ = layered_reference(g, 0, [3], W, 1.0, cm, F.ALLOWED, max_hops=2)
    assert full[1] == 3 and capped[1] == 1
    assert full[0] < capped[0]
    pb = search_b(g, [0], [3], W, 1.0, cm, F.ALLOWED)
    assert abs(pb.cost - full[0]) < 1e-12
    pb2 = search_b(g, [0], [3], W, 1.0, cm, F.ALLOWED, max_hops=2)
    assert abs(pb2.cost - capped[0]) < 1e-12


@needs_census
@pytest.mark.parametrize("k", [1.0, 2.0, 5.0])
def test_layered_reference_agrees_with_search_b_under_p1(view, k):
    targets = sorted(view.tier0_targets())
    cm = S.build_partition("P1")
    for nm in ("SQL_SVC@NORTH.SEVENKINGDOMS.LOCAL", "TYWIN.LANNISTER@SEVENKINGDOMS.LOCAL"):
        src = F.EXPECTED_IDS[nm]
        pb = search_b(view, [src], targets, PROVISIONAL_WEIGHTS, k, cm, F.ALLOWED)
        ref, _ = layered_reference(view, src, targets, PROVISIONAL_WEIGHTS, k, cm, F.ALLOWED)
        inst, _ = search_b_instrumented(view, [src], targets, PROVISIONAL_WEIGHTS, k, cm,
                                        F.ALLOWED)
        assert abs(pb.cost - ref[0]) < 1e-9
        assert inst == (pb.cost, pb.length)
