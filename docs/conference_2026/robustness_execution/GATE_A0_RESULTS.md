# Gate A0: Study A Control Reproduction

**Result: PASSED**, 2026-12-01.

- **Run:** Study A harness, scenario **A0**: the production table as an in-memory copy built from `scenarios_v1.json`, partition P0.
- **Output:** `results/conference_2026/robustness/A0/`
  - `pairs.csv.gz`, SHA-256 `7b20ca41bbde89aa5f13d559c0e215d77a64ca22954218761bd5680692fa3e1b`
  - `summary.json`, `691c7b90…`
- **Wall time:** 860 s on 12 workers.

## Acceptance criteria (v1 §8; 17C §9; 17E §2, §5)

| criterion | required | result |
|---|---|---|
| rows | 426,384 = 17,766 × 24, keyed `(config_id, principal)` | **426,384**; missing 0, extra 0, duplicate 0 |
| infeasible pairs | 0 | **0** |
| census columns (all 33: costs, hops, B/R at both endpoints, dB, dR, k*, route_change, genuine_switch, tie, certified, static_change_vs_baseline, five switch_at_k, frame columns) | identical on every row | **0 mismatched rows, 0 mismatched cells** |
| genuine-switch set | identical to the census's 84 (configuration and principal) | **identical**; 0 only-harness, 0 only-census |
| tie field 1: production-anchored switches | 84 | **84** |
| tie field 2: min-anchor | 83 | **83** |
| tie field 3: max-anchor | 91 | **91** |
| tie field 4: pairs with ≥ 2 co-optimal type sequences | equal to the pre-flight set (123,577) | **123,577, same set** |
| tie field 5: pairs whose co-optimal routes differ in R | equal to the recorded 8 | **8, same set** (all SQL_SVC, node 395) |
| tie field 6: switches that disappear | 1 | **1** (config 7000) |
| tie field 7: additional switches | 7 | **7** |
| DP `C*₁` vs census `k1_cost` | equal on every pair | **0 mismatches** |
| anchor R within [R_min, R_max] | every pair | **0 outside** |
| min ≤ production ≤ max per pair | every pair | **0 violations** |
| Gate C residual `|B + (k−1)R − cost|` | < 1e-9 on every route (k = 1, 1.2, 1.5, 2, 3, 5) | **max 1.42e-14, 0 violations** |
| frozen digests at end | unchanged | **unchanged** (11 inputs) |
| production weight table | unchanged | **unchanged** |

## What is new and what was already known

- **Previously verified:** the census's 84 switches (`04_…`); the 123,577 multi-sequence pairs and the 84 / 83 / 91 bounds (17F §3.2, from the standalone pre-flight scripts).
- **Newly reproduced:** all of the above, by the Study A harness itself, through the same code path that Tier 1 scenarios will use.
- **New implementation decision:** route identity is checked through `route_change`, hops, B/R, dB, dR and k* (see `HARNESS_IMPLEMENTATION.md` §4.4). The census CSV stores no sequence, so the harness now records `r1_seq`/`rK_seq` itself.
- **Failures or deviations:** none in this gate. One environment difference: the census ran on Python 3.12.10, this run on 3.13.11 (numpy 2.5.4). Every compared cell is identical, so it had no effect.
