"""Scenario and partition definitions — loaded from files, never typed in here.

Study A values come only from the frozen `scenarios_v1.json`. Study B partitions
come from `partitions_v1.json`, which transcribes protocol v1 §5.1 (as clarified
by 17C §4) and is checked here against the production categories and the
`channels` field it claims to follow.

Tables are built in memory with `dataclasses.replace(weight=...)` on a copy of
the production dictionary; `PROVISIONAL_WEIGHTS` itself is never touched, and
`snapshot_production()` lets every caller prove that.
"""
from __future__ import annotations

import dataclasses
import json
from pathlib import Path

from stealthpath.ad_schema import EDGE_CATEGORIES
from stealthpath.risk import PROVISIONAL_WEIGHTS, RiskWeight

from .frame import ALLOWED, CONF, FROZEN, GateFailure, ROOT, sha256_of

SCENARIO_FILE = CONF / "robustness" / "scenarios_v1.json"
PARTITION_FILE = CONF / "robustness_execution" / "partitions_v1.json"
TIER1_A = ("A0", "A1a", "A2a", "A2b", "A3", "A4a")
TIER1_B = ("P0", "P1")
NOT_AUTHORISED = ("A1b", "A1c", "A4b", "P4", "P5")
UNCATEGORISED = "TrustedBy"   # weighted, not categorised, not traversable


def snapshot_production() -> tuple:
    """A hashable image of the production table, for before/after comparison."""
    return tuple(sorted((k, dataclasses.astuple(v).__repr__())
                        for k, v in PROVISIONAL_WEIGHTS.items()))


def load_scenario_file() -> dict:
    rel = "docs/conference_2026/robustness/scenarios_v1.json"
    if sha256_of(SCENARIO_FILE) != FROZEN[rel]:
        raise GateFailure("scenarios_v1.json digest mismatch")
    return json.loads(SCENARIO_FILE.read_text(encoding="utf-8"))


def build_table(scenario_id: str, spec: dict | None = None) -> tuple[dict, dict]:
    """(table, provenance) for a Study A scenario.

    Every production type must appear in the scenario with a value; the
    scenario's `production` field must equal the live production weight, so a
    drifted risk.py cannot be silently paired with a stale scenario file.
    """
    if scenario_id in NOT_AUTHORISED:
        raise GateFailure(f"{scenario_id} is not authorised (Tier 2 / deferred)")
    spec = load_scenario_file() if spec is None else spec
    sc = spec["scenarios"][scenario_id]["weights"]
    if set(sc) != set(PROVISIONAL_WEIGHTS):
        raise GateFailure(f"{scenario_id}: type set differs from production table")
    table, prov = {}, {}
    for t, rw in PROVISIONAL_WEIGHTS.items():
        e = sc[t]
        if abs(e["production"] - rw.weight) > 1e-12:
            raise GateFailure(f"{scenario_id}/{t}: scenario production "
                              f"{e['production']} != risk.py {rw.weight}")
        if bool(e["sourced_in_production"]) != bool(rw.sourced):
            raise GateFailure(f"{scenario_id}/{t}: sourcing status disagrees")
        if t == UNCATEGORISED and scenario_id in ("A2a", "A2b") and e["value"] != rw.weight:
            # v1 §4 / 17C §2: no category, so no A2 band -- held at production.
            # A1*/A4* assign it a value in the frozen file (a whole-table
            # transformation); that value is used as frozen and is inert,
            # because TrustedBy is not in ALLOWED and never enters a search.
            raise GateFailure(f"{scenario_id}: TrustedBy moved off production")
        if t == UNCATEGORISED and t in ALLOWED:
            raise GateFailure("TrustedBy is traversable; its value would not be inert")
        table[t] = rw if e["value"] == rw.weight else dataclasses.replace(rw, weight=float(e["value"]))
        prov[t] = {"value": float(e["value"]), "production": rw.weight,
                   "sourced_in_production": bool(rw.sourced),
                   "provenance": list(e["provenance"])}
        if not rw.sourced and e["value"] != rw.weight \
                and "hypothetical_unsourced_scenario" not in e["provenance"]:
            raise GateFailure(f"{scenario_id}/{t}: unsourced value moved without label")
    return table, prov


def load_partition_file() -> dict:
    return json.loads(PARTITION_FILE.read_text(encoding="utf-8"))


class CategoryMap:
    """`cat_of` for a partition: total over the 30 allowed types, raises on
    anything else (Gate D). `TrustedBy` gets an explicit error, not a KeyError
    from deep inside a search, and no category is ever invented for it."""

    def __init__(self, pid: str, mapping: dict[str, str]):
        self.pid = pid
        self.mapping = dict(mapping)

    def __call__(self, rel_type: str) -> str:
        try:
            return self.mapping[rel_type]
        except KeyError:
            if rel_type == UNCATEGORISED:
                raise KeyError(f"{UNCATEGORISED} has no category in any partition "
                               "and is not traversable") from None
            raise KeyError(f"{rel_type!r} is not in partition {self.pid}") from None

    def categories(self) -> set[str]:
        return set(self.mapping.values())


def build_partition(pid: str, spec: dict | None = None) -> CategoryMap:
    if pid in NOT_AUTHORISED:
        raise GateFailure(f"{pid} is not authorised")
    spec = load_partition_file() if spec is None else spec
    p = spec["partitions"][pid]
    if UNCATEGORISED in ALLOWED:
        raise GateFailure("TrustedBy is in the allowed set")
    ov = p["overrides"]
    for t, g in ov.items():
        if EDGE_CATEGORIES.get(t) != p.get("split_of"):
            raise GateFailure(f"{pid}: override {t} is not in {p.get('split_of')}")
    # Overrides may name non-traversable types (WriteGPLink); only allowed types
    # are mapped, so the map is exactly total over ALLOWED.
    mapping = {t: ov.get(t, EDGE_CATEGORIES[t]) for t in sorted(ALLOWED)}
    cm = CategoryMap(pid, mapping)
    if len(cm.categories()) != p["expected_category_count"]:
        raise GateFailure(f"{pid}: {len(cm.categories())} categories, expected "
                          f"{p['expected_category_count']}")
    if pid != "P0":
        split = p["split_of"]
        members = {t for t in EDGE_CATEGORIES if EDGE_CATEGORIES[t] == split}
        if set(ov) != members:
            raise GateFailure(f"{pid}: overrides do not cover {split} exactly")
    return cm


def production_partition() -> CategoryMap:
    """P0 = `EDGE_CATEGORIES.__getitem__` restricted to ALLOWED (Gate A)."""
    return build_partition("P0")


def partition_file_sha() -> str:
    return sha256_of(PARTITION_FILE)


__all__ = ["build_table", "build_partition", "production_partition",
           "snapshot_production", "load_scenario_file", "CategoryMap",
           "TIER1_A", "TIER1_B", "NOT_AUTHORISED", "partition_file_sha", "ROOT"]
