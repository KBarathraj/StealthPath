# Robustness Harness — Implementation

**Date:** 2026-12-01
**Governing protocol:** v1 (`17_…`, `defcba1d…`) as amended by v1.1 (`17C`, `ff658330…`) and clarified by v1.2 (`17E`, `b6cca5cc…`).
**Scope of this task:** implement the Study A and Study B harnesses, then run gates **G, A0 and A** only.

## 1. Layout

| file | role |
|---|---|
| `tools/robustness/frame.py` | the fixed frame (v1 §2): frozen-input digests, graph view, entry names, census configurations and stored rows, `perturb` (identical to the census's), **Gate G** |
| `tools/robustness/scenarios.py` | **definitions only.** Loads Study A tables from `scenarios_v1.json` (digest asserted) and Study B partitions from `partitions_v1.json`. Contains no values. |
| `docs/conference_2026/robustness_execution/partitions_v1.json` | P0 and P1, transcribed from v1 §5.1 as clarified by 17C §4. **New file** (no partition file existed). |
| `tools/robustness/search_b.py` | Study B search: a line-for-line, label-setting copy of `exact_history_search` with `cat_of` injected, and its own decomposition `decompose_b` |
| `tools/robustness/tie_bounds.py` | the 17E §3.3 exact DP, generalised to any table and partition, plus the field-4 test |
| `tools/robustness/harness.py` | execution: per-pair rows, census comparison, gate criteria, manifest |
| `tests/test_robustness_harness.py` | 27 targeted tests |

Scenario definitions and execution logic are kept apart: `harness.py` asks
`scenarios.py` for a table and a `cat_of`, and never contains a weight or a
category name.

## 2. Execution flow for one run

1. `verify_frozen()` asserts 11 input digests (graph, `risk.py`, primary
   protocol, v1, v1.1, v1.2, scenario file, census pairs and summary, both
   tie-preflight artifacts). A mismatch raises.
2. The production table is snapshotted.
3. **Gate G** runs in the parent process and again in every worker initialiser.
4. The census frame is loaded from `census_pairs.csv.gz`: configurations must be
   0…17,765 in order, every configuration must list the 24 entries in
   `frame.entry_names` order, and there must be exactly 426,384 distinct rows.
5. Workers (deterministic chunks, `imap` preserves order) compute each
   configuration's 24 rows (§3).
6. The parent writes `pairs.csv.gz`, compares every census column of every row
   against the stored census, and evaluates the gate criteria (§5).
7. The frozen digests are re-verified and the production table re-compared to its
   snapshot.
8. `summary.json` records criteria, tallies, the seven tie fields, mismatch
   detail, Gate G, input digests, partition-file and harness digests,
   environment, wall time, and the output's digest.

The harness refuses to write into a non-empty output directory, and refuses any
`(study, scenario, partition)` other than the two preflight controls.

## 3. Per-pair semantics (protocol mapping)

| quantity | implementation | protocol |
|---|---|---|
| `P*₁` | **always** production `exact_history_search` with `history_cost_fn(table=T_S, k=1.0)`, in both studies | v1 §3; 17C §7.1 |
| `P*_k`, k > 1 | Study A: production search, `history_cost_fn(T_S, k)`. Study B: `search_b(…, T_S, k, cat_of=Π_S)` | v1 §3, §8 |
| `B`, `R` | Study A: `certificate.decompose(table=T_S)` (Study A is P0-only). Study B: `decompose_b` with `Π_S`; the certificate is not imported there | v1 §8 Gate C |
| row columns | the census's 33 columns, with the census's rounding and formatting; `old_/new_weight` and `stratum` stay **production** (strata are never relabelled); scenario weights go in extra columns | v1 §2, §3 |
| `genuine_switch`, `tie`, `certified`, `k_star`, `switch_at_k` | the census's expressions, unchanged | v1 §3 (B8) |
| principals | `(name, kind == User)` IDs from Gate G; every row carries `entry_node_id` | 17E §1 |
| tie fields 1–7 | per pair: `tie_cstar1`, `tie_multi_seq`, `tie_R_min`, `tie_R_max`, `tie_anchor_in_range`, `switch_min_anchor`, `switch_max_anchor`; aggregated in the summary | 17E §2, §3 |
| Gate C residual | `max |B + (k−1)R − cost|` over every route the pair returned (k = 1, 2 and the grid) | v1 §8 |

**Field 4** needs a yes/no: does a pair have ≥ 2 distinct co-optimal type
sequences? Each tight state keeps at most two distinct suffixes. If a state
truly has ≥ 2, at least two survive to its parent, so the answer is exact; no
cap can bind on it.

**Exactness.** Tie bounds use integer weights × 10⁶. Every frozen scenario
value has at most six decimals, and the conversion asserts that it is exact.

## 4. Implementation decisions (new, not in the protocol text)

1. **Study B search is a transcription, not a refactor.** Pareto `(cost, hops)`
   dominance, the insertion counter, the synthesised history and the
   floating-point accumulation order are all copied, so that under P0 the copy
   must agree with production bit for bit. Gate A tests exactly that. `stealthpath/`
   is not touched.
2. **Partition definitions are a JSON file** checked against `EDGE_CATEGORIES`.
   An override must belong to the split category, and the overrides must cover
   it exactly. The category count must match the protocol (10 and 12). P1's
   groups are also checked against the `channels` field in a test.
3. **`TrustedBy`.**
   - It is never categorised: every `cat_of` raises an explicit
     `TrustedBy has no category` error.
   - Its absence from `ALLOWED` is asserted at table build, so a value given to
     it can never enter a search.
   - It is held at production in A0, A2a, A2b and A3. Moving it in an A2
     scenario raises, per v1 §4 and 17C §2.
   - **Interpretation, recorded as a deviation note:** the frozen scenario file
     gives it non-production values in A1a (2.08) and A4a (4.0), as part of
     whole-table transforms, labelled `hypothetical_unsourced_scenario`. I read
     v1 §4's "held at its production value" as part of the A2 rule ("no
     category, so no A2 band"), and use the frozen values. Either reading gives
     identical outcomes, because the type is not traversable.
4. **Route identity.** The census CSV stores no route sequence, so route
   identity is checked against the census through `route_change`, hop counts,
   `B`/`R` at both endpoints, `dB`, `dR` and `k_star`, all of which must match.
   The harness now also records `r1_seq`/`rK_seq` per row, so later scenarios can
   compare sequences directly.
5. **Tie-field acceptance for the controls.** A0 and A must reproduce:
   - the pre-flight's multi-sequence pair set exactly (123,577 keys);
   - the eight distinct-`R` pairs recorded in `tie_bounds_exact.json`;
   - 84 / 83 / 91, with 1 disappearing and 7 additional switches.

## 5. Gate acceptance criteria (as coded)

All must hold for `PASSED`:

- **rows:** 426,384 rows; 0 missing, 0 extra, 0 duplicate; 0 infeasible.
- **census columns:** 0 rows with any of the 33 census columns differing.
- **switches:** the genuine-switch set is identical to the census's; its count is 84.
- **tie bounds:** production / min / max = 84 / 83 / 91; disappear / additional = 1 / 7.
- **tie sets:** multi-sequence set = pre-flight (123,577); distinct-`R` set = the recorded 8.
- **tie consistency:** the DP's `C*₁` equals the census `k1_cost` on every pair.
  Every anchor `R` lies within `[R_min, R_max]`, and on every pair the
  production verdict lies between the min-anchor and max-anchor verdicts.
- **Gate C:** every residual < 10⁻⁹.
- **integrity:** frozen digests unchanged at the end; production table unchanged.

## 6. Commands

```
python -m tools.robustness.harness gate-g
python -m tools.robustness.harness run --study A --scenario A0 --partition P0 --workers 12
python -m tools.robustness.harness run --study B --scenario A0 --partition P0 --workers 12
```

Outputs go to `results/conference_2026/robustness/{G,A0,P0}/`.
