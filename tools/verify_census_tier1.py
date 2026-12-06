"""Recompute the census and Tier 1 numbers the paper cites, from the raw pair files.

    python tools/verify_census_tier1.py            # checksums + recomputation
    python tools/verify_census_tier1.py --no-hash  # recomputation only

Read-only. It checks three things and exits non-zero if any fails:

1. Every file listed in `results/conference_2026/CENSUS_TIER1_SHA256SUMS.txt`
   has the recorded sha256 (inputs, raw outputs, summaries, harness code).
2. The census counts quoted in r4 (`docs/conference_2026/paper_r4/
   recomputed_census_checks.json`) and in `census_summary.json` follow from
   `census_pairs.csv.gz`, one row per (configuration, entry) pair.
3. `robustness_execution/tier1_cross_scenario.json`, which TIER1_RESULTS.md
   says was derived from the nine scenario `pairs.csv.gz` files and the census,
   is reproduced field for field from those files.

It recomputes from the committed pair files. It does not re-run the census or
the scenarios; that is what `boundary_census.py --limit` and `tier1 rows
--limit` are for (see `docs/conference_2026/CENSUS_TIER1_REPRODUCIBILITY.md`).
Reading every pair file takes a few minutes.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results/conference_2026"
SCENARIOS = ["A1a", "A2a", "A2b", "A3", "A4a", "P1", "J1", "J2a", "J2b"]
# A4a is the stress scenario (it moves baseline routes); the cross-scenario
# core/union fields are taken over the other eight.
NONSTRESS = [s for s in SCENARIOS if s != "A4a"]

# The census numbers r4 quotes, as recorded in
# docs/conference_2026/paper_r4/recomputed_census_checks.json (sha256 c03a9f97...).
# Held here so this check runs on a checkout that does not include the
# manuscript; when that file is present it is compared against this literal.
R4_CENSUS_CHECKS = {
        "switches": 84,
        "static_changes": 2637,
        "unmoved": 423747,
        "unmoved_switch": 0,
        "R0": 301518,
        "R0_switch": 0,
        "max_hops": 9,
        "principals": 5,
        "top_entry": [
            [
                "SQL_SVC@NORTH.SEVENKINGDOMS.LOCAL",
                46
            ]
        ],
        "top_entry_share": 0.5476190476190477,
        "edges": 24,
        "top_edge": [
            [
                "2426",
                18
            ]
        ],
        "top_edge_share": 0.21428571428571427,
        "dB": [
            0.0,
            2.5
        ],
        "kstar_max": 1.666667
    }


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check_hashes() -> list[str]:
    bad = []
    lines = (R / "CENSUS_TIER1_SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    n = 0
    for line in lines:
        if not line or line.startswith("#"):
            continue
        digest, name = line.split(" *", 1)
        n += 1
        p = ROOT / name
        if not p.exists():
            bad.append(f"missing: {name}")
        elif sha256(p) != digest:
            bad.append(f"sha256 mismatch: {name}")
    print(f"checksums: {n - len(bad)}/{n} OK")
    return bad


def scan(path: Path) -> dict:
    """The cross-scenario fields, computed from one pairs file."""
    n = certified = 0
    sw = []
    configs = set()
    with gzip.open(path, "rt", newline="") as f:
        for row in csv.DictReader(f):
            n += 1
            configs.add(row["config_id"])
            certified += row["certified"] == "1"
            if row["genuine_switch"] == "1":
                sw.append(row)
    dr = [float(r["dR"]) for r in sw]
    return {
        "n": n,
        "switches": len(sw),
        "certified": certified,
        "all_dR_neg": all(x < 0 for x in dr),
        "max_dR": round(max(dr), 6) if dr else None,
        "static_changed": sum(r["static_change_vs_baseline"] == "1" for r in sw),
        "R1_zero": sum(float(r["R1"]) == 0 for r in sw),
        "strata": dict(Counter(r["stratum"] for r in sw)),
        "_keys": {(r["config_id"], r["entry"]) for r in sw},
        "_rows": sw,
        "_configs": len(configs),
    }


def census_checks(c: dict) -> dict:
    """The r4 census numbers that `recomputed_census_checks.json` records."""
    rows = []
    with gzip.open(R / "census_pairs.csv.gz", "rt", newline="") as f:
        for row in csv.DictReader(f):
            rows.append(row)
    sw = c["_rows"]
    unmoved = [r for r in rows if r["static_change_vs_baseline"] == "0"]
    r0 = [r for r in rows if float(r["R1"]) == 0]
    by_entry = Counter(r["entry"] for r in sw)
    by_edge = Counter(r["edge_index"] for r in sw)
    top_entry = by_entry.most_common(1)[0]
    top_edge = by_edge.most_common(1)[0]
    db = sorted({float(r["dB"]) for r in sw})
    return {
        "switches": len(sw),
        "static_changes": sum(r["static_change_vs_baseline"] == "1" for r in rows),
        "unmoved": len(unmoved),
        "unmoved_switch": sum(r["genuine_switch"] == "1" for r in unmoved),
        "R0": len(r0),
        "R0_switch": sum(r["genuine_switch"] == "1" for r in r0),
        # Over every pair, not only switches: r4 uses it to show the hop cap
        # (H = 20) never binds.
        "max_hops": max(int(r["kK_hops"]) for r in rows if r["kK_hops"]),
        "principals": len(by_entry),
        "top_entry": [list(top_entry)],
        "top_entry_share": top_entry[1] / len(sw),
        "edges": len(by_edge),
        "top_edge": [list(top_edge)],
        "top_edge_share": top_edge[1] / len(sw),
        "dB": [min(db), max(db)],
        "kstar_max": round(max(float(r["k_star"]) for r in sw), 6),
    }


def same(a, b) -> bool:
    if isinstance(a, float) or isinstance(b, float):
        return a is not None and b is not None and abs(float(a) - float(b)) < 1e-9
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def compare(label: str, got: dict, want: dict) -> list[str]:
    bad = []
    for k, v in want.items():
        if k not in got:
            bad.append(f"{label}.{k}: not recomputed")
        elif not same(got[k], v):
            bad.append(f"{label}.{k}: recomputed {got[k]!r}, recorded {v!r}")
    return bad


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-hash", action="store_true")
    a = ap.parse_args(argv)
    bad: list[str] = [] if a.no_hash else check_hashes()

    cross = json.loads((R / "robustness_execution/tier1_cross_scenario.json").read_text())
    got = {"census": scan(R / "census_pairs.csv.gz")}
    for s in SCENARIOS:
        got[s] = scan(R / f"robustness/{s}/pairs.csv.gz")
    for name, g in got.items():
        b = compare(name, g, cross[name])
        print(f"tier1 {name:6s}: switches={g['switches']:6d} "
              f"{'OK' if not b else 'MISMATCH'}")
        bad += b

    keys = [got[s]["_keys"] for s in NONSTRESS]
    union = set().union(*keys)
    derived = {
        "core_in_census_and_all_8_nonstress": len(got["census"]["_keys"].intersection(*keys)),
        "union_8_nonstress": len(union),
        "union_outside_census": len(union - got["census"]["_keys"]),
    }
    b = compare("tier1", derived, {k: cross[k] for k in derived})
    print(f"tier1 core/union: {derived} {'OK' if not b else 'MISMATCH'}")
    bad += b

    want = R4_CENSUS_CHECKS
    r4 = ROOT / "docs/conference_2026/paper_r4/recomputed_census_checks.json"
    if r4.exists():
        # The manuscript commit ships r4's own record; it must say the same.
        if json.loads(r4.read_text()) != want:
            bad.append("R4_CENSUS_CHECKS differs from paper_r4/recomputed_census_checks.json")
    cc = census_checks(got["census"])
    b = compare("census", cc, want)
    print(f"census r4 checks: {len(want) - len(b)}/{len(want)} fields OK")
    bad += b

    summ = json.loads((R / "census_summary.json").read_text())
    b = compare("census_summary", {
        "completed_configurations": got["census"]["_configs"],
        "certified_pairs": got["census"]["certified"],
        "feasible_pairs": got["census"]["n"],
    }, {
        "completed_configurations": summ["completed_configurations"],
        "certified_pairs": summ["certified_pairs"],
        "feasible_pairs": summ["certificate_accuracy"]["feasible_pairs"],
    })
    print(f"census_summary cross-check: {'OK' if not b else 'MISMATCH'}")
    bad += b

    for x in bad:
        print("FAIL", x)
    print("RESULT:", "PASS" if not bad else f"FAIL ({len(bad)})")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
