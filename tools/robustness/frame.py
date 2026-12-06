"""The fixed frame (protocol §2) and Gate G (17E §1).

Everything here is read from frozen artifacts, digest-checked, and never
re-derived: entries and configurations come from the census record so that the
frame is provably the census's frame.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from stealthpath.ad_schema import DEFAULT_TRAVERSAL_SET, GPO_EXPANSION_EDGES
from stealthpath.graph import AttackGraph, Edge

ROOT = Path(__file__).resolve().parents[2]
CONF = ROOT / "docs" / "conference_2026"
RES = ROOT / "results" / "conference_2026"

FROZEN = {
    "data/goad_graph.json":
        "3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2",
    "stealthpath/risk.py":
        "be87516a3848be9ad781cc317f51d8cc676b5941230e8eabaa0881b1f3bfd06f",
    "docs/conference_2026/03_BOUNDARY_PREREGISTRATION.md":
        "d6b78678bd25a11a91c6458b8222a12d19b63d27ac714565dac8ff46a94d72c9",
    "docs/conference_2026/17_ROBUSTNESS_PREREGISTRATION.md":
        "defcba1dfbe3f69582d9d5552989adc8d4a6c6787e1bd939e8759c684c00950a",
    "docs/conference_2026/17C_ROBUSTNESS_PROTOCOL_AMENDMENT_V1_1.md":
        "ff6583308feabe6835751ef031b5076536d2ad4d540bd7356bfcfbfede7e08a2",
    "docs/conference_2026/17E_PRE_EXECUTION_CLARIFICATION_V1_2.md":
        "b6cca5ccead8d723ce03e6329dd392c82fd2cedbcc3547db1ae50fcc42e0c20b",
    "docs/conference_2026/robustness/scenarios_v1.json":
        "44c023843d97e9cdd613c4f62f8c4d68416b979400c68005986b90d66f5b4ef2",
    "results/conference_2026/census_pairs.csv.gz":
        "81bea09b577d8ed1dd4ef8088b085ea8976502edc407490d571d8f112d3bdd10",
    "results/conference_2026/census_summary.json":
        "06817de0c8c0475491b7e71be1cba7eee51128a5a738445d823d05160e5efedb",
    "results/conference_2026/baseline_ties/cooptimal_type_sequence_pairs.jsonl.gz":
        "16f5585daff7597e594e8aa0e1442ad6279879df55ed170a7f8dc438b96dc4e2",
    "results/conference_2026/baseline_ties/tie_bounds_exact.json":
        "6e5cb2376a59e96edd1a5cb8750c8a643a5a3fc547e5791a731f0fc5fc72060e",
}

ALLOWED = frozenset(DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES)
MAX_HOPS = 20
K_PRIMARY = 2.0
K_GRID = (1.2, 1.5, 2.0, 3.0, 5.0)
TOL = 1e-9
N_ENTRIES = 24
N_CONFIGS = 17766
N_PAIRS = N_ENTRIES * N_CONFIGS          # 426,384
# 17E §1: the two name collisions, and the expected resolution.
CERTTEMPLATE_COLLISIONS = {"ADMINISTRATOR@ESSOS.LOCAL": 9,
                           "ADMINISTRATOR@SEVENKINGDOMS.LOCAL": 362}
EXPECTED_IDS = {
    "DROGON@ESSOS.LOCAL": 261, "DAENERYS.TARGARYEN@ESSOS.LOCAL": 265,
    "VAGRANT@ESSOS.LOCAL": 267, "ADMINISTRATOR@ESSOS.LOCAL": 268,
    "TYRON.LANNISTER@SEVENKINGDOMS.LOCAL": 336,
    "ROBB.STARK@NORTH.SEVENKINGDOMS.LOCAL": 381,
    "VAGRANT@NORTH.SEVENKINGDOMS.LOCAL": 382,
    "CATELYN.STARK@NORTH.SEVENKINGDOMS.LOCAL": 383,
    "EDDARD.STARK@NORTH.SEVENKINGDOMS.LOCAL": 384,
    "ADMINISTRATOR@NORTH.SEVENKINGDOMS.LOCAL": 388,
    "SAMWELL.TARLY@NORTH.SEVENKINGDOMS.LOCAL": 389,
    "SQL_SVC@NORTH.SEVENKINGDOMS.LOCAL": 395,
    "VAGRANT@SEVENKINGDOMS.LOCAL": 671, "ADMINISTRATOR@SEVENKINGDOMS.LOCAL": 672,
    "CERSEI.LANNISTER@SEVENKINGDOMS.LOCAL": 673,
    "ROBERT.BARATHEON@SEVENKINGDOMS.LOCAL": 674,
    "RENLY.BARATHEON@SEVENKINGDOMS.LOCAL": 675,
    "TYWIN.LANNISTER@SEVENKINGDOMS.LOCAL": 676,
    "JAIME.LANNISTER@SEVENKINGDOMS.LOCAL": 677,
    "JOFFREY.BARATHEON@SEVENKINGDOMS.LOCAL": 678,
    "MAESTER.PYCELLE@SEVENKINGDOMS.LOCAL": 679,
    "LORD.VARYS@SEVENKINGDOMS.LOCAL": 680,
    "PETYER.BAELISH@SEVENKINGDOMS.LOCAL": 681,
    "STANNIS.BARATHEON@SEVENKINGDOMS.LOCAL": 682,
}


class GateFailure(RuntimeError):
    """A protocol gate failed. Execution of the affected scenario stops."""


def sha256_of(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_frozen(root: Path = ROOT) -> dict:
    """Assert every frozen input's digest. Raises GateFailure on any drift."""
    got = {rel: sha256_of(root / rel) for rel in FROZEN}
    bad = {rel: (FROZEN[rel], g) for rel, g in got.items() if g != FROZEN[rel]}
    if bad:
        raise GateFailure(f"frozen input digest mismatch: {bad}")
    return got


def load_view() -> AttackGraph:
    return AttackGraph.load(ROOT / "data" / "goad_graph.json").with_gpo_expansion()


def entry_names() -> list[str]:
    return json.loads((RES / "census_summary.json").read_text())["frame"]["entry_names"]


def resolve_principals(view: AttackGraph, names: list[str]) -> dict:
    """Gate G resolution: (name, kind == 'User'), exactly one match each.

    Returns the name->id map and a record of every same-name non-User node seen,
    which is how the CertTemplate exclusion is made explicit rather than implicit.
    """
    ids, collisions, problems = {}, {}, []
    for nm in names:
        same = [i for i, n in enumerate(view.nodes) if n.name == nm]
        users = [i for i in same if view.nodes[i].kind == "User"]
        others = [(i, view.nodes[i].kind) for i in same if view.nodes[i].kind != "User"]
        if others:
            collisions[nm] = others
        if len(users) != 1:
            problems.append(f"{nm}: {len(users)} User nodes")
        else:
            ids[nm] = users[0]
    return {"ids": ids, "collisions": collisions, "problems": problems}


def gate_g(view: AttackGraph, names: list[str] | None = None) -> dict:
    """Gate G (17E §1). Raises GateFailure unless every criterion holds."""
    names = entry_names() if names is None else names
    res = resolve_principals(view, names)
    ids = res["ids"]
    checks = {
        "n_names_is_24": len(names) == N_ENTRIES,
        "names_distinct": len(set(names)) == len(names),
        "each_resolves_to_exactly_one_user": not res["problems"],
        "ids_distinct": len(set(ids.values())) == len(ids) == len(names),
        "matches_17E_table": ids == EXPECTED_IDS,
        "certtemplate_collisions_exactly_as_recorded": {
            nm: [i for i, _ in v] for nm, v in res["collisions"].items()
        } == {nm: [i] for nm, i in CERTTEMPLATE_COLLISIONS.items()},
        "certtemplate_ids_not_sources": not (set(CERTTEMPLATE_COLLISIONS.values())
                                             & set(ids.values())),
    }
    out_deg = {i: len(view.out_edge_indices(i)) for i in CERTTEMPLATE_COLLISIONS.values()}
    record = {"checks": checks, "resolved_ids": ids,
              "collisions": {k: [list(x) for x in v] for k, v in res["collisions"].items()},
              "problems": res["problems"],
              "certtemplate_out_degree_expansion_view": out_deg,
              "passed": all(checks.values())}
    if not record["passed"]:
        raise GateFailure(f"Gate G failed: {record}")
    return record


@dataclass(frozen=True)
class CensusFrame:
    configs: list            # [(config_id, edge_index, new_type)] in census order
    entries: list            # [(name, node_id)] in census order
    stored: dict             # (config_id, name) -> census row (dict of str)


def load_census_frame(ids: dict) -> CensusFrame:
    """Configurations, entry order and stored rows, from the census record."""
    configs, stored, order = [], {}, {}
    with gzip.open(RES / "census_pairs.csv.gz", "rt", newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            cid = int(r["config_id"])
            if not configs or configs[-1][0] != cid:
                configs.append((cid, int(r["edge_index"]), r["new_type"]))
                order[cid] = []
            order[cid].append(r["entry"])
            key = (cid, r["entry"])
            if key in stored:
                raise GateFailure(f"duplicate census row {key}")
            stored[key] = r
    names = entry_names()
    if [c[0] for c in configs] != list(range(N_CONFIGS)):
        raise GateFailure("census configurations are not 0..17765 in order")
    if any(order[c] != names for c in order):
        raise GateFailure("census entry order differs from frame.entry_names")
    if len(stored) != N_PAIRS:
        raise GateFailure(f"census has {len(stored)} rows, expected {N_PAIRS}")
    return CensusFrame(configs, [(nm, ids[nm]) for nm in names], stored)


def perturb(base_view: AttackGraph, edge_index: int, new_type: str) -> AttackGraph:
    """Identical to `tools/boundary_census.perturb`: retype one edge, in a copy."""
    edges = list(base_view.edges)
    old = edges[edge_index]
    edges[edge_index] = Edge(old.source, old.target, new_type, dict(old.props))
    return AttackGraph(base_view.nodes, edges, provenance=dict(base_view.provenance))
