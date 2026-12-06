# r4 verification matrix

Each number in `main.tex` is linked here to its evidence, together with how it was checked in this pass. There are three statuses:

- **RECOMPUTED**: recomputed in this pass from the raw pair files. The script output is in `recomputed_census_checks.json` or `results/conference_2026/robustness_execution/tier1_cross_scenario.json`.
- **READ**: read directly from a frozen summary JSON.
- **CARRIED**: taken over from r3 and verified there, in `../paper_revision/R3_VERIFICATION_MATRIX.md`. It was not recomputed in this pass because recomputing it needs an artifact that r4 does not otherwise read.

These are the sources:

| abbreviation | file |
|---|---|
| CS | `results/conference_2026/census_summary.json` (sha `06817de0…`) |
| CP | `results/conference_2026/census_pairs.csv.gz` (sha `81bea09b…`) |
| RC | `docs/conference_2026/paper_r4/recomputed_census_checks.json` |
| T1 | `results/conference_2026/robustness/<id>/summary.json` |
| XS | `results/conference_2026/robustness_execution/tier1_cross_scenario.json` (`0bad93af…`) |
| T1R | `docs/conference_2026/robustness_execution/TIER1_RESULTS.md` |
| R3 | `docs/conference_2026/paper_revision/stealthpath_conference_r3.md` and its verification matrix |

## Census

| claim in r4 | value | evidence | status |
|---|---|---|---|
| cases | 17,766 × 24 = 426,384 | CS `frame` | READ |
| infeasible, excluded | 0, 0 | CS `infeasible_pairs`, `is_full_census` | READ |
| switches at K = 2 | 84 (0.0197%) | CS `primary_outcome_genuine_switch`; RC | READ + RECOMPUTED |
| switches at 1.2 / 1.5 / 2 / 3 / 5 | 31 / 58 / 84 / 90 / 94 | CS `k_sensitivity_pair_level` | READ |
| static changes | 2,637 | CS `secondary_O1_static_change`; RC | READ + RECOMPUTED |
| unmoved pairs; switches among them | 423,747; 0 | RC | RECOMPUTED |
| matched sensitivity within 3.2% | 2,553–2,637 | R3 §9.3 | CARRIED |
| ΔR < 0 in all switches; ΔB range | 84/84; [0, 2.5] | CS `mechanism`; RC | READ + RECOMPUTED |
| max k* | 1.667 | CS `mechanism.k_star_values`; RC | READ + RECOMPUTED |
| principals and edges with any switch | 5 of 24; 24 of 658 | RC | RECOMPUTED |
| SQL_SVC switches | 46 (54.8%) | RC | RECOMPUTED |
| top edge | 18 of 84 (21.4%) | RC | RECOMPUTED |
| screen fires; switches when R1 = 0 | 301,518 (70.7%); 0 | CS `by_baseline_repeat_mass`; RC | READ + RECOMPUTED |
| R = 0 principals at baseline | 17 of 24 | T1 `baseline_R_zero_principals` (A0 table) | READ |
| off-route, implemented definition | 0 / 423,932 | CS `by_edge_on_baseline_route.off` | READ |
| off-route, preregistered definition | 20 / 424,440 | R3 §9.5.2 | CARRIED |
| maximum hops | 9 | RC | RECOMPUTED |
| ties | 0 | T1 A3 `tie`; R3 §9.3 | READ |
| certified; false-invariant | 426,300; 0 | CS `certified_pairs`, `certificate_accuracy` | READ |
| positive control; earlier defect | 84/84; 0/84 | CS `reference_checked_cases`; R3 §6.5 | READ / CARRIED |
| endpoint solves, disagreements | 852,600; 0 | R3 §9.6 (`validation_summary_exhaustive.json` `a36a1192…`) | CARRIED |
| switches above the interval | 10, at k* = 2.5 and 4.0 | R3 §9.6.1 | CARRIED |
| wall time | 1.99 h (7,168 s) | CS `compute.wall_seconds_total` | READ |
| H-B2 | p = 0.064; 7 vs 17 of 24; CI [−2.8, 26.4] × 10⁻⁵ | CS `primary_test_H_B2` | READ |
| H-B3 literal | 83/84 | CS `mechanism.k_star_inside_interval` | READ |
| edge-clustered CI | [0.0084, 0.0338]% | CS `primary_outcome_genuine_switch.cluster_bootstrap_95` | READ |
| crossed CI | [0.0009, 0.0558]% | R3 §10.1 | CARRIED |

| co-optimal k=1 sequences; those differing in R | 123,577 (29.0%); 8 (all SQL_SVC) | `17C_…` §7.2 (`tools/count_baseline_cooptimal.py` `ac77c1ca…`, output `results/conference_2026/baseline_ties/`) | READ |
| count over all co-optimal anchors | [83, 91]; configuration 7000 is the k* = 1 switch | `17C_…` §7.2 | READ |
| switches with a no-ATT&CK-ID type; with an empty telemetry half | 73 / 84; 66 / 84 | R3 §12 limitation 3 | CARRIED |

## Graph and model

| claim | value | evidence | status |
|---|---|---|---|
| graph sha | `3c1bef97…` | T1 `input_digests`, re-verified in every scenario | READ |
| nodes, relationships | 783, 5,825 | R3 §8.1 | CARRIED |
| expansion-view walkable edges; modal share | 5,608; 4,687 (83.6%) | R3 §8.1; 4,687 / 5,608 = 0.8358 | CARRIED + arithmetic |
| state space | 783 × 2¹⁰ = 801,792 | arithmetic; R3 §6.1 | CARRIED |
| weights: sourced; with ATT&CK ID; with an empty telemetry half | 23 of 35; 14 of 23; 18 of 23 | R3 §5.2 | CARRIED |
| 24 principals by node index, 22 if resolved by name | 24, 22 | R3 §8.1 | CARRIED |
| counterexample costs | 5.80, 4.66, 12.30 | R3 §6.3. Arithmetic: 5.5 + 0.3 = 5.80; 0.3 + 4.0 + 0.36 = 4.66; 5.5 + 0.3 + 6.5 = 12.30 | CARRIED + arithmetic |
| preregistration sha | `d6b78678…` | CS `protocol_sha256_runtime` | READ |

## Tier 1 (new in r4)

| claim | value | evidence | status |
|---|---|---|---|
| all 9 scenarios passed every gate | PASSED | T1 `status`, `criteria` (all true) | READ |
| N per scenario | 79, 73, 73, 84, 17,756, 59, 54, 38, 38 | T1 `outcomes.primary.switches_K2`; XS | READ + RECOMPUTED |
| persisted / new | Table I | T1 `decomposition_vs_census`. For A2a and A2b, persisted = 73 − 10 = 63 | READ + arithmetic |
| switches at each k | Fig. 1 | T1 `switches_at_k`; `figures/figure_numbers.json` | READ |
| nested in all 9 | yes | T1 `switch_sets_nested` | READ |
| class: 8 changed, A3 identical | — | T1 `primary.class` | READ |
| range of N over non-stress scenarios; maximum rate | 38–84; ≤ 1.97 × 10⁻⁴ | XS; 84 / 426,384 | RECOMPUTED |
| P1 ≤ 84 held; excess anchor-sensitive | 59; 0 | T1 P1 `directional_expectation_P1_le_84` | READ |
| P1 removes 25 | vanished 25 | T1 P1 `decomposition_vs_census` | READ |
| unsourced 32: degenerate 21 survive A2; persisted under A2 | 0; 11 | T1 A2a/A2b `unsourced_32` | READ |
| mechanism holds in 498 of 498 | sum of the 8 non-stress N | XS (`all_dR_neg`, `R1_zero` = 0, `static_changed` = N) | RECOMPUTED |
| A4a: statically moved | 44 / 17,756 | XS A4a `static_changed` | RECOMPUTED |
| A4a: anchor-sensitive, substantive | 17,826, 14 | T1 A4a outcomes | READ |
| within 35–37; across 47 → 3 | Fig. 2 | XS `strata`; `figure_numbers.json` | RECOMPUTED |
| persistent core | 35 | XS `core_in_census_and_all_8_nonstress` | RECOMPUTED |
| false-invariant 0 over 3,837,456 | 9 × 426,384. In every scenario, certified = n − N | XS `certified`; T1 `false_invariant_certifications` | RECOMPUTED + READ |
| P1 probe | 6,768 solves, 0 lost | `P1_MEMORY_PROBE_RESULTS.md` | READ |
| reference-coverage deviation | k ∈ {1, 2} on every pair, full grid on pairs that differ | T1R §1; T1 `gate_E` | READ |

## Claims deliberately not made

- The count is not called "robust" or "invariant".
- No scenario value is called a probability.
- Nothing is generalised beyond this one graph.
- No result is claimed for Tier 2.
- [youssef2026] is cited only to note that the research direction exists.

## Audit response (`INDEPENDENT_AUDIT.md`)

**Blocking item: anchor and tie disclosure. Fixed.**
- The new paragraph "The anchor is a tie-break choice on 8 cases" carries the disclosure.
- The abstract, the screen paragraph, Section III-C, H-B3 and the Limitations are all qualified to match.

**Should-fix items. All fixed.**
- A4a anchor sensitivity.
- The Discussion generalisation, made conditional.
- The "only when" sentence, now stated as necessary conditions.
- The dropped 73/84 and 66/84 figures, restored in limitation 4.

**Nits.**

| nit | outcome |
|---|---|
| Python versions | fixed |
| H-B2 direction | fixed |
| "47 to 3" wording | fixed |
| A4a table row | fixed: now shows 0 / 17,756 |
| Title wording | changed to "Sensitivity Study" |
| `TODO(author)` text printing in the PDF | kept on purpose, so that it cannot be missed before submission |
| `risk.py` digest | `be87516a…`. It matches the digest that every Tier 1 run recorded and re-verified, and the file was not edited in this work. |
| The CLAUDE.md "22 of 35 sourced" note | outside r4's scope; reported to the author |
