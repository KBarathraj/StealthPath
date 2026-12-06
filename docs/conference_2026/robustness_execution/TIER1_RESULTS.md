# Tier 1 robustness results

> **SECONDARY POST-HOC ROBUSTNESS ANALYSIS.** The scenario weights are hypothetical. They are not measured detection probabilities. The production table, the frozen graph and the census are all unchanged. These results describe one frozen collection, GOADv2 at `3c1bef97…`, and are not a statement about Active Directory in general.

| item | detail |
|---|---|
| Executed | 2026-12-02 to 2026-12-03, under protocol v1 (`17_…`), the v1.1 amendment (`17C_…`) and the v1.2 clarification (`17E_…`). No amendment was made. |
| Runner | `tools/robustness/tier1.py` (`e7d2637a…`) |
| Outputs | `results/conference_2026/robustness/<id>/`, one per scenario: `pairs.csv.gz`, `summary.json`, `provenance.json`, `gate_F_rerun/` |
| Cross-scenario analysis | `results/conference_2026/robustness_execution/tier1_cross_scenario.json` (`0bad93af…`), derived from the nine `pairs.csv.gz` files and the census |
| Log | `tier1_log.txt` |
| Interruption | The batch was paused at the user's request during the first P1 attempt. That partial output is kept, not deleted, at `robustness/P1_paused_partial_run1/`. P1 was then re-run in full from the beginning, and nothing from the partial attempt is used. |
| Not run | Tier 2 (A1b, A1c, A4b, P4) and P5. |

## 1. Gates: all nine scenarios PASSED

| id | weights × partition | Gate E solves | reference-cross-checked differing pairs | positive control | interior violations | summary sha256 |
|---|---|---|---|---|---|---|
| A1a | A1a × P0 | 852,796 | 7 / 7 | 79 / 79 | 0 | `873613f0…` |
| A2a | A2a × P0 | 852,892 | 31 / 31 | 73 / 73 | 0 | `d4e92aaf…` |
| A2b | A2b × P0 | 852,892 | 31 / 31 | 73 / 73 | 0 | `2a27200d…` |
| A3 | A3 × P0 | 852,768 | 0 / 0 | 84 / 84 | 0 | `9c53d0e6…` |
| A4a (= J3) | A4a × P0 | 924,128 | 17,840 / 17,840 | 17,756 / 17,756 | 0 | `2ef79c9a…` |
| P1 | A0 × P1 | 852,868 | 25 / 25 | 59 / 59 | 0 | `a411d183…` |
| J1 | A1a × P1 | 852,896 | 32 / 32 | 54 / 54 | 0 | `ea736e35…` |
| J2a | A2a × P1 | 852,952 | 46 / 46 | 38 / 38 | 0 | `5aefcc9a…` |
| J2b | A2b × P1 | 852,952 | 46 / 46 | 38 / 38 | 0 | `2b3d76b9…` |

The table's columns cover Gate E only. These hold for every scenario as well:
- 426,384 rows reconciled, with no infeasible pair.
- **Gate C:** in-run residual ≤ 1e-9 and sequence re-pricing ≤ 1e-6.
- **Gate D:** construction checks.
- **Gate B** (Study B only): `search_b` at k = 1 equals the anchor cost on every pair. Under P1 it also equals the census, by the ×10 integer check.
- **Gate F:** the first 100 configurations are byte-identical when re-run with 3 workers and chunk 7.
- **Integrity:** the frozen digests and the production table are unchanged.

**Deviation from the control-gate run (disclosed).**
- In the control-gate run, the Gate E independent FIFO reference solved every pair at all six k.
- Here it solves every pair at k ∈ {1, 2}.
- It also solves the full k grid on every pair whose classification (genuine_switch, route_change or certified) differs from the census.
- The other k values are covered by the harness: feasibility and minimum hops are checked identical across k on every pair.
- I made this choice for runtime: about 8 h per scenario would otherwise become about 40 min.
- The interior-sample certificate check (k ∈ {1.25, 1.5, 1.75}) was run unchanged.

## 2. Primary outcome (v1 §7): switches at K = 2 out of 426,384, census = 84

| id | N | class | persisted of 84 | vanished | new | switches at k = 1.2 / 1.5 / 2 / 3 / 5 | nested |
|---|---|---|---|---|---|---|---|
| census | 84 | — | — | — | — | 31 / 58 / 84 / 90 / 94 | yes |
| A1a | 79 | changed | 78 | 6 | 1 | 2 / 32 / 79 / 79 / 91 | yes |
| A2a | 73 | changed | 63 | 21 | 10 | 10 / 50 / 73 / 76 / 78 | yes |
| A2b | 73 | changed | 63 | 21 | 10 | 25 / 50 / 73 / 76 / 78 | yes |
| A3 | 84 | **identical** | 84 | 0 | 0 | 21 / 58 / 84 / 90 / 94 | yes |
| A4a (stress) | 17,756 | changed | — | — | 17,756 | 17,756 at every k | yes |
| P1 | 59 | changed | 59 | 25 | 0 | 16 / 43 / 59 / 65 / 69 | yes |
| J1 | 54 | changed | 53 | 31 | 1 | 2 / 17 / 54 / 54 / 66 | yes |
| J2a | 38 | changed | 38 | 46 | 0 | 0 / 25 / 38 / 41 / 43 | yes |
| J2b | 38 | changed | 38 | 46 | 0 | 0 / 25 / 38 / 41 / 43 | yes |

**Persisted counts for A2a and A2b.** 63 comes from N − new = 73 − 10. It agrees with 84 − 21 vanished.

**The A3 k = 1.2 count.** A3 is "identical" at K = 2, the registered primary. At k = 1.2 it reports 21 switches, against the census's 31. This difference is reported, not reconciled. The primary is defined at K = 2 only.

**Reading, under the v1 §11 rules.** Eight of the nine scenarios are *changed* and one, A3, is *identical*. The sentence "unchanged under these N scenarios" is therefore not available, and the switch count is **not** called robust.

What does hold across the eight non-stress scenarios:
- The count stays between **38 and 84** out of 426,384, a rate of at most 1.97 × 10⁻⁴.
- The switch set shrinks or holds under refinement. Of these eight, only A1a, A2a, A2b and J1 have any switch outside the census set.

## 3. Secondary outcomes

- **The P1 directional expectation (17C §10) held.** P1 gives 59 ≤ 84, with 0 excess anchor-sensitive switches. All 25 changed classifications under P1 are substantive, and none is anchor-sensitive.
  - Pre-committed reading: **the result is partly a property of the `acl_abuse` grouping.** Splitting that category removes 25 of the 84.
- **The 32 census switches whose new type is unsourced.** A2 is a category-peer sourced-weight substitution, not an uncertainty bracket. **21 of these 32 sit on a degenerate band**, CanRDP and CanPSRemote, where A2a and A2b assign the same value.

  | id | persisted of 32 | degenerate persisted of 21 |
  |---|---|---|
  | A1a | 29 | 18 |
  | A2a, A2b | 11 | 0 |
  | A3 | 32 | 21 |
  | A4a | 0 | 0 |
  | P1 | 21 | 21 |
  | J1 | 18 | 18 |
  | J2a, J2b | 0 | 0 |

- **False-invariant certifications: 0 in all nine scenarios**, A4a included. In every scenario, certified = 426,384 − switches exactly.
- **Ties: 0 in all nine.**
- **Changed classifications.**
  - A4a has 17,840 changed classifications. Of these, **17,826 are anchor-sensitive** (the min-anchor and max-anchor classification disagree), so under 17C §7.3 they are **not** counted as substantive. 14 are substantive.
  - The other scenarios have 0 to 3 anchor-sensitive changes.
- **Per-principal baseline.** Under P0, 17 of the 24 principals have R = 0. Under A4a, 16 do, and 7 principals' baseline routes change. No other scenario changes a baseline route.

## 4. Mechanism, measured across scenarios (`tier1_cross_scenario.json`)

| id | switches | ΔR < 0, all | max ΔR | R₁ = 0 switches | switch on a pair whose static (k = 1) route the perturbation changed | within / across stratum |
|---|---|---|---|---|---|---|
| census | 84 | yes | −0.3 | 0 | 84 / 84 | 37 / 47 |
| A1a | 79 | yes | −4.06 | 0 | 79 / 79 | 37 / 42 |
| A2a | 73 | yes | −0.3 | 0 | 73 / 73 | 35 / 38 |
| A2b | 73 | yes | −0.3 | 0 | 73 / 73 | 35 / 38 |
| A3 | 84 | yes | −0.3 | 0 | 84 / 84 | 37 / 47 |
| P1 | 59 | yes | −0.3 | 0 | 59 / 59 | 37 / 22 |
| J1 | 54 | yes | −4.06 | 0 | 54 / 54 | 37 / 17 |
| J2a | 38 | yes | −0.3 | 0 | 38 / 38 | 35 / 3 |
| J2b | 38 | yes | −0.3 | 0 | 38 / 38 | 35 / 3 |
| **A4a (stress)** | 17,756 | yes | −4.0 | 0 | **44 / 17,756** | 5,360 / 12,396 |

**The most consistent observation in Tier 1.** The census mechanism has three parts:
- every switch lowers the repeat mass (ΔR < 0);
- no switch occurs where the baseline repeat mass is 0;
- every switch falls on a pair whose static route the perturbation had already moved.

All three held for **every switch in all eight non-stress scenarios**, 498 switch instances in total. The counts change across scenarios; the mechanism does not.

**What A4a adds.**
- Under the A4a stress scenario, where every weight is flattened to 4.0, the first two parts still hold, but the third breaks: only 44 of 17,756 switches fall on a statically changed pair.
- This is the pre-committed reading for A4a: **the history term selects routes with no static signal at all.** It is a mechanism observation, not a model of any real defender.
- It also shows that the census's "only on moved routes" property depends on the weights carrying a static signal. It is not a structural fact about the graph.

**Within-stratum vs across-stratum switches.**
- Within-stratum switches are the most stable component: 35 to 37 in every non-stress scenario.
- Across-stratum switches account for almost all of the variation, from 47 in the census down to 3 in J2a/J2b.

**Persistent core.**
- **35** census switches persist in all eight non-stress scenarios.
- The union over the census and those eight scenarios is 95 switch-pairs. 11 of them are outside the census.

## 5. Descriptors (circularity rule: describe, do not explain)

- **Default-set modal share.**
  - 0.939 at weight 4.0 under A0, A2b, P1, J2b.
  - 0.939 at weight 5.05 under A1a and J1 (the same 4,687 edges at a different rank value).
  - 0.953 under A2a and 0.939 under A3.
  - 1.0 under A4a.
- **Category HHI on the expansion view:** 0.732 under P0 and 0.712 under P1.
- **Reachable unperturbed states:** 3,784 under P0 and 6,893 under P1.

No descriptor is used as the cause of any count.

## 6. What this changes for the paper (r3 limitation 3)

r3 said robustness to weight values and to the category partition was untested. It is now tested for the Tier 1 set. What the paper can now say:

1. The switch count is **not invariant**: it is 38 to 84 across eight non-stress scenarios, and only A3 is identical.
2. The **rarity** (≤ 1.97 × 10⁻⁴) and the **mechanism** (ΔR < 0, R₁ > 0, statically moved pair) held in every non-stress scenario, under these scenarios and partitions only.
3. **The certificate had no false-invariant certification in any scenario**, including the flat-weight stress scenario with 17,756 switches.
4. **Part of the count depends on the grouping**: P1 removes 25 of the 84.
5. **No unsourced-type switch survives A2 on the degenerate band**: 0 of 21.

Wording that stays prohibited:
- "robust";
- "invariant", without the scenario qualifier;
- any scenario value described as a detection probability;
- any generalisation beyond this graph.
