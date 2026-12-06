# P1_MEMORY_PROBE: resource measurement and dominance / hop-cap check

> **EXPLORATORY RESOURCE MEASUREMENT.** This probe is excluded from the registered robustness results. No switch counts and no sensitivity conclusions are derived from this sample or reported for it.

**Date:** 2026-12-01

**Code:** `tools/robustness/p1_probe.py` (`9cd7dc99…`)

**Outputs:** `results/conference_2026/robustness/P1_MEMORY_PROBE/`

**Workload:** (Study B, table A0, partition P1). The probe ran with 12 workers, chunk size 1, on Python 3.13.11 under Windows 11.

| file | sha256 |
|---|---|
| sample.json | `801e313a…` |
| memory.json | `9d895dc0…` |
| pareto.json | `869900af…` |
| pareto_solves.jsonl.gz | `bb65f304…` |

`manifest.json` holds the input and code digests, the environment, and a confirmation that the frozen inputs and the production table are unchanged.

## Sample (outcome-blind)
The sample has **47 configurations and 1,128 pairs**: every configuration is run for all 24 Gate G principals. Selection used seed 20261201:
- **Stratified draw:** 2 configurations from each census (stratum, new_category) cell.
- **Deepest baseline routes:** the 8 configurations with the largest sum of census k = 1 hop counts. These counts come from the frozen baseline, not from any robustness result.
- **P1-split draw:** 8 randomly drawn configurations that touch the acl_abuse types split by P1.
- **Highest out-degree:** the 4 configurations whose perturbed edge leaves the highest out-degree source.
- **Anchor:** configuration 7000.

The exact list and the reason each configuration was selected are in `sample.json`.

## 1. Memory and resources (the real `harness._config` workload)
| measure | value |
|---|---|
| wall time | 1.28 s (47 configurations) |
| time per configuration | min 0.16 s, mean 0.21 s, max 0.24 s |
| peak working set per worker (OS peak counter, exact) | **at most 42.2 MiB** |
| peak private commit per worker | at most 769 MiB. A bare Python process here commits about 797 MiB (numpy/BLAS reservation), so this figure is a baseline, not growth. |
| peak total working set, all processes (0.2 s sampling, a lower bound) | 1,348 MiB, of which the parent is 843 MiB |
| peak total private commit | 10.8 GiB of commit charge, not resident memory |
| CPU utilisation across the 12 workers | 0.90 |
| maximum search frontier: `search_b` heap / Pareto labels, measured on the same sample in phase 2 | 226 / 261 |

**What this means for the full P1 run.** Resident memory per worker is small and bounded by the frontier. Commit charge is about 0.8 GiB per process, so 12 workers commit roughly 11 GiB.

**Limitation.** The run was so short that the sampler took only 7 samples, so the total-RSS figure is a lower bound. The per-worker peaks come from the OS counters and are exact.

## 2. Dominance and hop-cap correctness
**Reference (`layered_reference`).** This is an explicit hop-layered dynamic program that applies **no dominance across hop counts**. For each h from 1 to 20 it keeps the cheapest cost of each (node, P1-category-set). Its optimum is the minimum over all layers, so no dominance decision can discard a route that is optimal under the 20-hop cap.
- **Shared with `search_b`:** the problem definition, namely the graph, table, `cat_of`, cost form, the 20-hop cap and the h > 0 rule.
- **Independent of `search_b`:** the state space, the sweep order, the step-cost code and the witness bookkeeping.
- **Also checked:** an instrumented transcription of `search_b`, required to return results identical to `search_b`'s; and, at k = 1, the production search.

| check: 1,128 pairs × k ∈ {1, 1.2, 1.5, 2, 3, 5} = **6,768 solves** | result |
|---|---|
| feasibility mismatch | 0 |
| reference strictly cheaper (a route lost by dominance) | **0** |
| `search_b` strictly cheaper (impossible unless one of the two has a bug) | 0 |
| largest absolute cost difference | 0.0 |
| hop-count difference at equal cost | 0 in either direction |
| equal-cost witness with a different type sequence (a tie, not a failure) | 236 |
| re-pricing violations (B + (k−1)R ≠ cost) | 0 |
| hop-cap violations | 0. No optimum on either side used 15 or more hops. |
| production k = 1 cost vs `search_b` | 0 mismatches |
| instrumented copy vs `search_b` | 0 mismatches |

The reference kept up to 10,641 states in a single layer and 165,720 states across all layers. `search_b` kept at most 261 labels.

**Status: AGREE.**

**Why the dominance rule is safe.** The rest of a route depends only on its current node, its category set and the hops remaining, so a label with lower-or-equal cost and fewer-or-equal hops at the same node and category set can always continue at least as cheaply as the one it replaces. The probe confirmed this on 6,768 solves under P1. Two hand-built tests check that the cheaper three-hop route beats the one-hop route without a cap, and that a 2-hop cap removes it, for both the reference and `search_b`.

## 3. Tests and integrity
- **Tests:** four new tests, 35 in the file, all passing.
- **Full suite:** 504 passed, 2 skipped, 0 failed (`post_pytest_P1probe.txt`).
- **Test inventory:** regenerated; it now records 382 tests.
- **Frozen inputs and existing outputs:** all 11 frozen inputs are unchanged and the production table is unchanged. The Gate G, A0, A and B to F outputs were not touched.
- **Git:** HEAD is still `ae96b84f…`, with the same 17 tracked-modified files and nothing staged.

## 4. Deviations
1. **Aborted first run.** The first attempt failed in the memory reader: ctypes had no argtypes, so it passed a truncated process handle. The folder is kept as `P1_MEMORY_PROBE_aborted_run1/` and contains only `sample.json` and the traceback. No measurement or outcome was produced.
2. **psutil.** It is not installed, and I did not install it. Memory was read directly from the Windows counters instead.
3. **Discarded rows.** Phase 1 computes harness rows because they are the workload, then discards them. Only a sha256 digest per configuration is kept, for determinism.
