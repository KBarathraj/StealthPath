# REVISION LOG — r2 → r3

**Date:** 2026-11-30
**Scope:** integrate the completed exhaustive independent non-switch validation
(`15_NON_SWITCH_REFERENCE_VALIDATION.md`), finalise C3, and close r2's
limitation 11. Evidence integration and scoping only — **no new experiment, no
re-estimated rate, no changed census number.**

**Deliverable:** `stealthpath_conference_r3.md`.
r0, r1 and r2 are preserved byte-for-byte; digests in §6.

---

## 1. One correction to the validation report's own wording

**This is the substantive finding of the revision pass**, and it corrects a
document written in the previous pass rather than the manuscript.

`15_NON_SWITCH_REFERENCE_VALIDATION.md` §2.2 states that `ΔR = 0` on every
non-switch pair and then glosses it as *"Across the non-switch population the
perturbation changes the optimal route's repeat mass not at all"*, treating the
two endpoint solves as *"the only places where anything could differ"*. Both
halves of that gloss are wrong, in two different ways:

1. **`ΔR` is not a property of the perturbation.** In the census it is
   `R(P*_K) − R(P*₁)` — the difference between the `k = K` optimum and the
   `k = 1` optimum **of the same perturbed graph**. It says nothing about the
   unperturbed graph.
2. **For a non-switch, `ΔB = ΔR = 0` is forced, not observed.**
   `route_change = 0` means the two endpoint optima share a relationship-type
   sequence, and `B` and `R` are functions of that sequence alone. The value
   carries no information, and in particular it is **not** evidence that these
   pairs have no `k`-sensitive alternative route.

Verified from the raw pairs: `dB` and `dR` take the single value `0.0` across all
426,300 non-switch rows, with no other value present — which is what a tautology
looks like in data.

**The counterexamples to the wrong reading are already in the census.** 10
non-switch pairs switch above the registered interval — 6 at `k = 3`, 10 at
`k = 5`, the nested 84 → 90 → 94 series. Re-solved here with the independent
reference against the *correct* route pair (`P*₁` against the optimum at that
`k`, not against `P*₂`):

| pairs | principal | `P*₁` | `ΔB` | `ΔR` | `k*` |
|---:|---|---|---:|---:|---:|
| 6 | `VAGRANT@ESSOS.LOCAL` | `MemberOf, CanRDP\|SpoofSIDHistory, MemberOf, MemberOf`, `B = 3.8`, `R = 0.2` | +0.3 | −0.2 | **2.5** |
| 4 | `VAGRANT@SEVENKINGDOMS.LOCAL` | `MemberOf, CanRDP\|SpoofSIDHistory, Contains, MemberOf`, `B = 3.8`, `R = 0.1` | +0.3 | −0.1 | **4.0** |

Both crossovers lie **strictly above** `K = 2`, so the certificate is not
contradicted — its scope ends at 2 by construction, and the independent reference
confirms the same route and cost at `k = 2` in all 10 cases. The 6/10 split is
not an independent fact: it follows from the two crossovers, since `2.5 < 3` and
`3 < 4.0 ≤ 5`.

**r2 was already precise on this point** (§7.1: *"every use of `k*` in §9 and
§10 is over the 84 switches, all of which have `ΔR < 0`"*; §7.2: *"Nothing beyond
`[1, K]`"*). So nothing in r2 had to be retracted. r3 turns the caveat into a
measurement in a new **§9.6.1**, and `15_…md` is **not edited** — it stands as the
dated record of the validation, with its imprecision documented here and
superseded by §9.6.1.

---

## 2. Changes to the manuscript

| # | Section | Change |
|---|---|---|
| 1 | Abstract | Added four sentences: the certificate is validated on the whole population it certifies (426,300 pairs, both endpoints, 0 disagreements), after a 84/84 positive control; and the explicit note that the two implementations share the objective, so this validates the search and not the weight table. |
| 2 | §2, **C3** | Rewritten as three ordered pieces of evidence — positive control, exhaustive endpoint re-solution, exact arithmetic plus sampled interior solves — with an explicit scope paragraph. |
| 3 | §6.5 | Expanded from a paragraph to a full account: a six-row comparison table of the two searches; what is independently recomputed vs deliberately shared; the immutable-parent-id fix and why it mattered; the positive control and why it runs first. |
| 4 | §7.1 | Added that `ΔB`, `ΔR` and `k*` are indexed by a route *pair*, that coincident endpoint optima give `ΔB = ΔR = 0` as a tautology, and that the same pair may still have a competitor crossing above `K`. |
| 5 | §7.2 | The "nothing beyond `[1, K]`" cell now cites the measurement (`k* = 2.5`, `4.0`). |
| 6 | §9.6 | Replaced the four-row table with a ten-row validation table, and added the explicit three-way distinction between exhaustive endpoint verification, mathematical interval certification and sampled interior checks, with a sentence stating what is *not* claimed. Coverage by principal, stratum, on/off-route and certificate condition. The 0 co-optimal-difference result and why it matters. |
| 7 | **§9.6.1 (new)** | The `ΔR` reconciliation and the 10 above-interval switches, per §1 above. |
| 8 | §9.8 | H-B4 row records the new evidence. |
| 9 | §12.11 | Rewritten: what is settled, and three specific residual bounds. Ends by saying the completed check strengthens C3 and nothing else. |
| 10 | §12 future work | Re-ordered: the weight/partition sweeps are now the largest open item; exhaustive interior-`k` verification is named as the smallest. |
| 11 | §13 | Three script digests, five output digests, the validation seed and environment; and a full paragraph on the interrupted-and-resumed execution with the three facts that make the two shards countable as one population. |
| 12 | §14 | Three sentences on the validation, including that an earlier version of the reference failed the positive control, and what the validation does not cover. |

---

## 3. What was deliberately **not** changed

| | |
|---|---|
| Every census count, rate, interval and hypothesis verdict | unchanged — this pass re-estimates nothing |
| H-B1…H-B4 outcomes, D1's definition mismatch, the 20 registered-definition counterexamples, the five-edge counterexample | unchanged |
| The three-contribution structure | unchanged; C3's *evidence* grew, its *claim* did not |
| Limitations 1–10, 12, 13 | unchanged. A passing validation is not a reason to drop an unrelated limitation |
| Limitation 3 (weight values / category partition untested) | unchanged, and now explicitly identified in §12.11 as the same exposure the validation cannot see |
| Figures C1, C2, C3 | not regenerated; no figure encodes a validation statistic |
| `FIGURES_AND_TABLES.md` | left as the r1-era index; the table delta is here |
| `15_NON_SWITCH_REFERENCE_VALIDATION.md` and all audits `00`–`14` | not edited |

---

## 4. Claims tightened rather than added

- **"Independent" is qualified everywhere it appears.** r3 says in §6.5 and in
  C3 that these are *two independent implementations of the search over one
  shared objective and graph semantics*, **not** two independent research
  models. The shared components are named: graph parsing, `category_of`,
  `history_cost_fn`.
- **No claim of exhaustive interior coverage.** §9.6 states explicitly that not
  every non-switch pair was solved at every intermediate `k`, and labels the
  interior evidence as sampled.
- **"Non-switching" is always scoped to its interval.** §9.6.1 closes with that
  rule, and the 10 above-interval switches are the reason it is stated.
- **The positive control is reported as having failed once.** The first version
  of the reference scored 0/84 while agreeing on every cost. r3 says so in §6.5
  and §14, because the alternative — reporting only the final 84/84 — would hide
  the one fact that makes the 426,300 zeros meaningful.

---

## 5. Independently verified before being written

Every count in r3's new material was recomputed from raw data in this pass, not
copied from the validation report's prose:

| figure | source | method |
|---|---|---|
| 426,300 non-switch pairs | `census_pairs.csv.gz` | row scan |
| 426,300 rows, 426,300 distinct `(config, principal)` keys, 0 problems | both exhaustive shards | recount, set cardinality |
| 852,600 cost comparisons | shards | 426,300 rows each carrying a matched `k = 1` and `k = 2` comparison |
| 0 co-optimal route-identity differences; 426,300 `route_change = 0` | shards | field tally |
| 279 pairs, 99 cells, 837 interior solves (1,395 total) | `validation_rows_interior.jsonl.gz` | per-`k` tally: 279 × {1.25, 1.5, 1.75} |
| max affine reconstruction error 7.11 × 10⁻¹⁵ | `census_pairs.csv.gz` | search-free recomputation of `B₁ + (K−1)R₁` |
| `dB = dR = 0.0` on all 426,300, no other value | `census_pairs.csv.gz` | value-set tally |
| 84 / 90 / 94 nested switch sets | `census_pairs.csv.gz` | set containment check on the five `switch_at_*` columns |
| 10 above-interval pairs, `k* = 2.5` and `4.0` | independent reference, re-solved at `k = 1, 2, 3, 5` | route pair identified, `ΔB`/`ΔR`/`k*` computed |
| 84/84 positive control | independent reference on `census_switches.json` | re-solve |
| 2,368 on-route / 423,932 off-route | `census_summary.json` + the 84 | 2,452 − 84 |
| 301,518 / 124,782 by `R(P*)` | `census_pairs.csv.gz` | row scan; 124,866 − 84 |
| all script and artifact digests in §13 | `sha256sum` | recomputed this pass |

---

## 6. Preservation

Verified **after** all r3 edits:

| file | SHA-256 |
|---|---|
| `stealthpath_conference_r1.md` | `6ed6ecaa66fcf5c146bc234994c6980699381adb057838ec10fe7f02f26ed038` |
| `stealthpath_conference_r2.md` | `b78660bbdb28c526eb1d1a62960d7ceaed0fbe66b37085108b0dee3833b3a620` |
| `r0_preserved_draft_2026-11-29.md` | `d6a4548251e2fb0046f4773244ff2c04f0e29330527a25435d29fe09fe2a865d` |
| `REVISION_LOG.md` | `21e000e6e69fdc2a5d81a70e54bb6d7de2dbdd50160700ad54024405e98abf99` |
| `REVISION_LOG_R2.md` | `2be6c7fd96b9cc5cfa87c456e703294df26c4645361dddc0d0ae88ea9afd8b16` |
| `R2_VERIFICATION_MATRIX.md` | `b091f283de5e5c8b33528485a1f2e0c8b2ca6f590c30ed939b1c284da6bfc7fe` |
| `FIGURES_AND_TABLES.md` | `a82ccf1dd4db84ba17a406e37bf78e190172946d0e755506365f17084dc37d59` |
| `data/goad_graph.json` | `3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2` |
| `03_BOUNDARY_PREREGISTRATION.md` | `d6b78678bd25a11a91c6458b8222a12d19b63d27ac714565dac8ff46a94d72c9` |
| `census_summary.json` | `06817de0c8c0475491b7e71be1cba7eee51128a5a738445d823d05160e5efedb` |
| `census_switches.json` | `6baedfd9a04ca5b47201512b51d986f13e0ee13f112a9fef1b4d4aa2dc2eef35` |
| `census_pairs.csv.gz` | `81bea09b577d8ed1dd4ef8088b085ea8976502edc407490d571d8f112d3bdd10` |
| `census_raw.jsonl` | `c555be62bf798e3df53613d8b69524a2c2307621f62600a3dc40e286287cd35a` |

Nothing committed, nothing pushed, no census rerun, no new experiment.

---

## 7. Still open after r3

Unchanged from r2 except where noted:

1. **A second real collection.** The only item that changes what can be claimed.
2. **Weight-value and category-partition robustness sweeps** (limitation 3) —
   now the largest *runnable* open item, and the exposure the validation
   structurally cannot cover.
3. **Exhaustive rather than sampled interior-`k` verification.** New, small, and
   the least likely to change anything.
4. `[AUTHOR BLOCK]`, double-blind anonymisation.
5. Four `TODO(author)` citations; resolve or delete reference 8; re-resolve every
   DOI before submission; a generative-AI use disclosure if required.
