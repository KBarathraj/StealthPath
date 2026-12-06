# 17F — Pre-Execution Verification (v1.2)

**Date:** 2026-11-30

## 1. Protocol identities

| document | SHA-256 | check |
|---|---|---|
| `17_ROBUSTNESS_PREREGISTRATION.md` v1 | `defcba1dfbe3f69582d9d5552989adc8d4a6c6787e1bd939e8759c684c00950a` | `sha256sum -c` **OK**, unchanged |
| `17C_…_AMENDMENT_V1_1.md` v1.1 | `ff6583308feabe6835751ef031b5076536d2ad4d540bd7356bfcfbfede7e08a2` | `sha256sum -c` **OK**, unchanged |
| `17E_PRE_EXECUTION_CLARIFICATION_V1_2.md` v1.2 | **`b6cca5ccead8d723ce03e6329dd392c82fd2cedbcc3547db1ae50fcc42e0c20b`** | frozen, read-only, sidecar `.sha256` |
| `robustness/scenarios_v1.json` | `44c023843d97e9cdd613c4f62f8c4d68416b979400c68005986b90d66f5b4ef2` | unchanged |

## 2. Referenced artifacts

| artifact | SHA-256 (prefix) | state |
|---|---|---|
| `data/goad_graph.json` | `3c1bef97…` | unchanged |
| `stealthpath/risk.py` (weights, sourcing metadata, `require_sourced`) | `be87516a…` | unchanged |
| `03_BOUNDARY_PREREGISTRATION.md` | `d6b78678…` | unchanged |
| `census_pairs.csv.gz` | `81bea09b…` | unchanged |
| `census_summary.json` | `06817de0…` | unchanged |
| r3 `stealthpath_conference_r3.md` | `117a92b9…` | unchanged |
| `tools/validate_non_switch_reference.py` (r3 validator) | `1e063c4b…` | unchanged, not rewritten |
| `tools/count_baseline_cooptimal.py` | `ac77c1ca…` | unchanged |
| `baseline_ties/cooptimal_summary.json` | `07a72054…` | unchanged |
| `baseline_ties/cooptimal_type_sequence_pairs.jsonl.gz` | `16f5585d…` | unchanged |
| **`tools/tie_bounds_exact.py`** | `798a0c53…` | **new** — §3.3 algorithm |
| **`baseline_ties/tie_bounds_exact.json`** | `6e5cb237…` | **new** — its output |

Git: 17 tracked files modified, the same set as at session start; nothing
committed or pushed.

## 3. Pre-execution checks

### 3.1 Gate G on the frozen graph — PASS

- 24 of 24 registered names resolve to exactly one `User` node; the 24 IDs are
  distinct (table in `17E` §1).
- Exactly two names collide, both with `CertTemplate` nodes: node 9
  (`ADMINISTRATOR@ESSOS.LOCAL`, User 268) and node 362
  (`ADMINISTRATOR@SEVENKINGDOMS.LOCAL`, User 672). Neither is a resolved ID.
- Nodes 9 and 362 have **0 out-edges** in the expansion view (all types), which
  is the ground for the non-impact disclosure of `17E` §1.1.

This verifies the frozen graph satisfies G. The scenario harnesses do not exist
yet; G is re-asserted inside each one at load, per `17E` §1.

### 3.2 Exact tie bounds on the production model — PASS

`tools/tie_bounds_exact.py`, production weights and partition, 426,384 pairs:

| check | result |
|---|---:|
| DP `C*₁` ≠ stored `k1_cost` | **0** |
| stored anchor `R1` outside `[R_min, R_max]` | **0** |
| DP extrema ≠ pre-flight enumeration extrema | **0** |
| stored `genuine_switch` ≠ recomputed from stored anchor | **0** |
| pairs with ≥ 2 co-optimal type sequences | 123,577 |
| pairs with `R_min ≠ R_max` | 8 (all `SQL_SVC`, node 395) |
| switches: production / min / max | **84 / 83 / 91** |
| disappear / additional | 1 (config 7000) / 7 |

This confirms the `17E` §3.2 bounding argument empirically on the one model where
every quantity is independently known, and that the DP agrees with a second,
enumerative method.

### 3.3 Gates A0, A, B–F — not yet runnable, by design

They test the scenario harnesses, which are written only now that execution is
authorised. `17E` §6 fixes the order: **G → A0 → A → B–F**, stop on any failure,
before any scenario outcome is computed. A0 and A must also reproduce §3.2's
84 / 83 / 91 and the 8 pairs.

## 4. Requirement matrix (brief → where)

| brief item | where | status |
|---|---|---|
| 1 Gate G, D preserved, CertTemplate exclusion, node IDs in frame and outputs, r3 disclosure without rewrite | 17E §1, §1.1 | done |
| 2 seven tie-sensitivity outputs, exact extrema, proof of bounding, no sampling, limitation rule | 17E §2, §3 | done; verified §3.2 |
| 3 baseline numbers, config 7000, `k* = 1` as tie-dependent | 17E §4 | done |
| 4 all seven gates + G, all before scenarios | 17E §5 | done |
| 5 Tier 1 exactly, Tier 2 unauthorised, G/A0/A first, stop rule, no modification, `require_sourced` unchanged, segregation | 17E §6 | done |
| 6 17E and 17F, hashes, artifact verification | this document | done |
| 7 authorisation boundary | 17E §7 | recorded |

## 5. Scope confirmation

**No Tier 1 or Tier 2 scenario has run.** No alternative weight table or partition
was evaluated and no `k > 1` cost was computed; the only computation was the
production-model DP of §3.2 (reading `C*_K` from the stored census) and the Gate G
resolution of §3.1.
