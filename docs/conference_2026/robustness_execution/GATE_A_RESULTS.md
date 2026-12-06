# Gate A: Identity-Partition Reproduction (Study B harness)

**Result: PASSED**, 2026-12-01.

**Run:** Study B harness, partition **P0** (`cat_of` = `EDGE_CATEGORIES` on the 30 allowed types), production table.

**Setup:**
- `P*₁` comes from the production search (v1 §3).
- Every k > 1 solve uses the transcribed `search_b`.
- Every decomposition uses `decompose_b`. `certificate.decompose` is not used in this path.

**Output:** `results/conference_2026/robustness/P0/`

| file | SHA-256 |
|---|---|
| `pairs.csv.gz` | `1e470fdeac9d5fdbee72a350271a9309b67dad9fba5bb02bd035f6359d5b0619` |
| `summary.json` | `9f531d5d…` |

**Wall time:** 1,057 s on 12 workers. It ran only after A0 had passed.

## Acceptance criteria

These are the same as A0 (17C §9: "the same reconciliation as A0").

| criterion | result |
|---|---|
| rows 426,384, 0 missing / extra / duplicate | **yes** |
| infeasible | **0** |
| 33 census columns on every row | **0 mismatches** |
| genuine-switch set identical to the census's 84 | **identical** |
| production / min / max | **84 / 83 / 91** |
| multi-sequence pairs | **123,577**, the pre-flight set |
| distinct-R pairs | **8**, the recorded set |
| disappear / additional | **1 / 7** |
| DP `C*₁` = census `k1_cost` | **0 mismatches** |
| anchor R within extrema; bounds bracket production | **0 / 0 violations** |
| Gate C, own decomposition vs `search_b` cost | **max residual 1.42e-14, 0 violations** |
| frozen digests, production table | **unchanged** |

## What this establishes

Under the identity partition, the Study B search and decomposition reproduce the production census on every column of every row. This is the evidence v1 §8 requires before a partition harness may be trusted: the copy does not drift from production when the partition is unchanged.

Both targeted tests independently confirm this on samples. `test_study_b_search_under_p0_equals_production_search` checks identical edges and cost at k ∈ {1, 2, 5} for four principals. `test_config_7000_is_tie_selection_dependent[B]` checks the same configuration through the Study B path.

**Certificate behaviour:** `certified` equals `|B₁ + (K−1)R₁ − C_K(P*_K)| < 1e-9` on every row, and matched the census everywhere. `tie` and `k_star` also matched on every row, including config 7000's `k* = 1.0`.

**Not covered here, and not claimed:**

- **Gate E's independent reference.** The label-correcting search, generalised to take a partition, has not been implemented. Gate E applies to every non-control scenario and runs before those scenarios.
- **Gates B–D and F.** These are the remaining gates (see `PREFLIGHT_SUMMARY.md`).
