# R3 VERIFICATION MATRIX

**Date:** 2026-11-30. Companion to `REVISION_LOG_R3.md`. Every row was checked
against raw data, source code or a recomputed digest in this pass.

---

## 1. Requested changes — completion matrix

| # | Requested | Status | Where in r3 | Evidence |
|---|---|---|---|---|
| 1 | Incorporate the exhaustive validation into C3's evidence table and the validation discussion | **Completed** | §2 C3; §9.6 ten-row table | `validation_summary_exhaustive.json` `a36a1192…`; recount of both shards |
| 2 | State what the independent implementation recomputes | **Completed** | §6.5 "What is independently recomputed, and what is deliberately shared" | source read of `label_correcting_route`, `decompose_route` |
| 3 | Explain why label-correcting FIFO differs from label-setting heap | **Completed** | §6.5 six-row comparison table | source read of both searches |
| 4 | Explain why the immutable parent-label id fix matters | **Completed** | §6.5 "Why route reconstruction needed a specific fix" | the 0/84 → 84/84 control result; regression test |
| 5 | Explain why the positive control is important | **Completed** | §6.5 final paragraph; §2 C3 item 1; §14 | 84/84 re-run |
| 6 | Name the intentionally shared components | **Completed** | §6.5; §2 C3 scope paragraph; §12.11 | import list of the reference module |
| 7 | Do **not** call the implementations completely independent research models | **Completed** | §6.5 states the distinction in those terms | — |
| 8 | Mathematical reconciliation of `ΔR = 0` vs the `k = 3`/`k = 5` switches | **Completed** | **§9.6.1 (new)**; §7.1 | §2 below |
| 9 | Present the central result as endpoint-exhaustive, interval-certified, interior-sampled | **Completed** | §9.6 three-way distinction + explicit non-claim | — |
| 10 | Qualify "non-switching" by penalty interval | **Completed** | §9.6.1 closing rule; §9.6 coverage note | 10 above-interval pairs |
| 11 | Explain the interrupted and resumed execution | **Completed** | §13 dedicated paragraph | `--verify-overlap 30`: 720 pairs, 0 mismatches |
| 12 | Substantiate that the reference was unmodified across the two executions, via its hash | **Completed** | §13 first bullet | `1e063c4b…` recomputed after the resumed run |
| 13 | Update C3 to the three pieces of evidence, with scope | **Completed** | §2 C3 | — |
| 14 | Update limitation 11 | **Completed** | §12.11 | — |
| 15 | Add a compact validation table | **Completed** | §9.6 | labels and counts adjusted per §3 below |
| 16 | Preserve the seven named scientific limitations | **Completed** | §12.1–§12.13 unchanged except 11 | diff of the limitations block |
| 17 | Create r3, `REVISION_LOG_R3.md`, `R3_VERIFICATION_MATRIX.md` | **Completed** | — | files exist |
| 18 | Preserve r0, r1, r2 and all frozen inputs | **Completed** | — | §5 below |
| 19 | Do not rerun the census or launch new experiments | **Completed** | — | no census artifact mtime or digest changed |
| 20 | Do not commit or push | **Completed** | — | `git status` unchanged except new untracked files |

**20 of 20 completed. None partial, none omitted.**

---

## 2. The mathematical reconciliation, in full

**The question.** The validation report says all 426,300 non-switch pairs have
`ΔR = 0`, and also that 6 switch at `k = 3` and 10 at `k = 5`. Under
`ΔC(k) = ΔB + (k−1)ΔR` a crossover between two fixed routes needs `ΔR ≠ 0`, so
the two statements look incompatible.

**They are not, and the resolution is that `ΔR` is indexed by a route pair.**

| question asked by the brief | answer, verified |
|---|---|
| Which two paths define each reported `ΔB`, `ΔR`, `k*`? | `P*₁`, the `k = 1` optimum, against `P*_K`, the `k = K` optimum — **both in the same perturbed graph**, at the registered primary `K = 2`. Source: `tools/boundary_census.py`, `dB, dR = bK - b1, repK - rep1` where `b1, rep1 = decompose(pv, p1.edges)` and `bK, repK = decompose(pv, pK.edges)`. |
| Is `k*` interval-specific, path-pair-specific, or computed for a selected comparison? | **All three, and they coincide here.** It is path-pair-specific by definition; the pair is selected by the two interval endpoints; so the stored `k*` is specific to the `K = 2` comparison. |
| Does `ΔR = 0` concern only the registered interval, a different comparison, or a subset? | Only the `K = 2` comparison. For a non-switch, `route_change = 0` ⇒ identical relationship-type sequence ⇒ identical `B` and `R` ⇒ `ΔB = ΔR = 0` **identically**. It is a tautology and carries no information about the pair's other candidate routes. |
| Verify the 6 at `k = 3` and 10 at `k = 5` directly | **Done.** Re-solved with the independent reference at `k = 1, 2, 3, 5`. Six pairs on `VAGRANT@ESSOS.LOCAL`: `ΔB = +0.3`, `ΔR = −0.2`, `k* = 2.5`. Four more on `VAGRANT@SEVENKINGDOMS.LOCAL`: `ΔB = +0.3`, `ΔR = −0.1`, `k* = 4.0`. |
| Reconcile 84, 90, 94 with the non-switch population | 90 = 84 + 6 (the `k* = 2.5` pairs, since `2.5 < 3`); 94 = 84 + 10 (adding the `k* = 4.0` pairs, since `4.0 ≤ 5`). Switch-set containment verified on all five `switch_at_*` columns: `1.2 ⊆ 1.5 ⊆ 2.0 ⊆ 3.0 ⊆ 5.0`, sizes 31 ⊆ 58 ⊆ 84 ⊆ 90 ⊆ 94. |
| Does the certificate's scope end at `K = 2`, as intended? | **Yes.** `certified = abs(cost_at_k(b1, rep1, K_PRIMARY) - pK.cost) < TOL` with `K_PRIMARY = 2.0`. In all 10 above-interval cases `P*₁` is genuinely optimal throughout `[1, 2]` — the reference returns the same route and the same cost at `k = 2` — and loses optimality only above it. No certification is violated. |

**Mechanism, for the record.** In all 10 cases `P*₁` carries repeat mass from a
repeated `MemberOf` (`R = 0.2` or `0.1`, weight 0.1 each) while the competitor is
a flat `R = 0` route of base cost 4.1. `P*₁` costs `3.8 + 0.2(k−1)` or
`3.8 + 0.1(k−1)`; the lines cross the constant 4.1 at `k = 2.5` and `k = 4.0`.

**Resolved, with nothing left unexplained.** The imprecision was in the
validation report's prose, not in the census, not in the implementation and not
in r2. Recorded in `REVISION_LOG_R3.md` §1 and corrected in r3 §9.6.1.
`15_NON_SWITCH_REFERENCE_VALIDATION.md` was **not** edited.

---

## 3. Labels and counts adjusted from the brief's draft table

The brief's table was adopted with two corrections required by the source data,
both toward a weaker claim:

| brief's wording | r3's wording | why |
|---|---|---|
| "Interior penalty validation — 279 pairs, 99 cells" | **837 solves** (279 pairs × 3 interior `k`), 99 cells | 279 is the pair count; the solve count at genuinely interior `k` is 837. The row also previously risked reading as 279 *checks*, which would understate the work and overstate the coverage per pair. |
| "Independent endpoint search at k=1 and k=2 — 426,300 — 0 disagreements" | same, **plus** a separate row for the **852,600** solves and what each compared (feasibility, cost, route class, certificate flag) | the brief listed endpoint solves as its own row; keeping both makes it explicit that 852,600 is 2 × 426,300 and not an independent population |

No count was adjusted upward. The `R(P*) = 0` / `R(P*) > 0` split
(301,518 / 124,782), the 84/84 control and the 7.11 × 10⁻¹⁵ error are reproduced
as given, each independently recomputed.

---

## 4. Headline numbers re-verified

| figure | r3 location | verified against | result |
|---|---|---|---|
| 426,384 pairs; 84 switches; 426,300 non-switch | abstract, §9.6 | `census_pairs.csv.gz` row scan | ✓ |
| 426,300 pairs independently re-solved | abstract, C3, §9.6 | shard recount, 426,300 distinct keys | ✓ |
| 852,600 endpoint solves | C3, §9.6 | 426,300 rows × matched `k=1`/`k=2` comparisons | ✓ |
| 0 disagreements | abstract, C3, §9.6, §12.11, §14 | 0 rows with a non-empty `problems` list in either shard | ✓ |
| 0 co-optimal route-identity differences | §9.6 | field tally | ✓ |
| 426,300 with `ref_route_change = 0` | §9.6 | field tally | ✓ |
| 84 / 84 positive control | C3, §6.5, §9.6, §14 | reference re-run on `census_switches.json` | ✓ |
| 0 / 84 under the parent-slot defect | §6.5, §14 | recorded result of the first implementation | ✓ |
| 837 interior solves, 279 pairs, 99 cells | C3, §9.6, §12.11 | `validation_rows_interior.jsonl.gz`, 279 per interior `k` | ✓ |
| 175 / 104 interior split by `R(P*)` | §9.6 | interior summary coverage block | ✓ |
| 7.11 × 10⁻¹⁵ max affine error | C3, §9.6 | search-free recomputation over 426,300 rows | ✓ |
| 0 / 2,084 grid-unsound | §9.6 | `census_summary.json` | ✓ |
| 0 / 426,384 false-invariant | §9.6, §9.8 | `census_summary.json` | ✓ |
| 128,747 within / 297,553 across | §9.6 | row scan; 128,784 − 37, 297,600 − 47 | ✓ |
| 2,368 on-route / 423,932 off-route | §9.6 | `census_summary.json` 2,452 / 423,932 less the 84 | ✓ |
| 301,518 / 124,782 by `R(P*)` | §9.6 | row scan; 124,866 − 84 | ✓ |
| 17,766 configurations; 24 principals | §9.6 | `census_summary.json` frame | ✓ |
| 31 / 58 / 84 / 90 / 94 nested | abstract, §9.6.1 | set containment on five columns | ✓ |
| `k* = 2.5` (6 pairs), `k* = 4.0` (4 pairs) | §7.2, §9.6.1, §14 | independent re-solve at `k = 1, 2, 3, 5` | ✓ |
| `dB = dR = 0.0`, single value, 426,300 rows | §7.1, §9.6.1 | value-set tally | ✓ |
| 178,333 + 247,967 = 426,300 | §13 | shard row counts | ✓ |
| 720 overlapping pairs, 30 configurations, 0 mismatches | §13 | `--verify-overlap 30` output | ✓ |
| reference SHA-256 `1e063c4b…` | §13 | recomputed after the resumed run | ✓ |
| 70.7 % screen fire rate; 17 of 24 principals | abstract, C3 | 301,518 / 426,384 = 0.70715 | ✓ |
| 2,637 static-route changes | abstract, C1 | `census_summary.json` | ✓ unchanged from r2 |

**No numerical inconsistency was found between r3, r2, the census artifacts and
the validation output.**

---

## 5. Preservation and artifact integrity

Checked after all r3 edits. Digests in `REVISION_LOG_R3.md` §6.

| | status |
|---|---|
| `stealthpath_conference_r1.md`, `r2.md`, `r0_preserved_draft_2026-11-29.md` | **unchanged**, digests match |
| `REVISION_LOG.md`, `REVISION_LOG_R2.md`, `R2_VERIFICATION_MATRIX.md`, `FIGURES_AND_TABLES.md` | **unchanged**, digests match |
| `paper/stealthpath_ieee.tex` (original IEEE manuscript) | **unchanged** |
| audits `00`–`15` | **unchanged**, including `15_NON_SWITCH_REFERENCE_VALIDATION.md` |
| `data/goad_graph.json` | **unchanged**, `3c1bef97…` |
| `03_BOUNDARY_PREREGISTRATION.md` | **unchanged**, `d6b78678…` |
| `census_{summary.json, switches.json, pairs.csv.gz, raw.jsonl}` | **unchanged**, all four digests match |
| `results/h5_h6.json` and the historical archive | **not opened** |
| figures `results/conference_2026/figures/` | **not regenerated** |
| git | nothing staged, committed or pushed |

---

## 6. Did the main claim change?

**No.** The census result is identical: **84 of 426,384** over `k ∈ (1, 2]`,
nested to 94 at `k = 5`, with 2,637 static-route changes as the control, the
`ΔR < 0` mechanism on 84/84, and H-B1…H-B4 verdicts as r2 reported them.

What changed is the strength and the scoping of **C3 only**:

| | r2 | r3 |
|---|---|---|
| independent-search coverage | 84 switches | 84 switches **+ all 426,300 certified pairs**, both endpoints |
| positive control | not reported | **84/84**, and the earlier 0/84 failure disclosed |
| interior `k` | 15-point grid, 2,084 pairs | **+ 837 solves over 279 pairs, 99 cells** |
| affine arithmetic | asserted from the model | **re-derived search-free on 426,300**, max error 7.11 × 10⁻¹⁵ |
| scope of the certificate above `K` | caveat ("nothing beyond `[1, K]`") | **measured**: 10 pairs, `k* = 2.5` and `4.0` |
| what the validation does *not* cover | implied | **stated**: shared objective and taxonomy, one collection |
| limitation 11 | "partial … a cheap open check" | settled at the endpoints; three residual bounds named |

---

## 7. Unresolved issues

**None arising from this pass.** The one mathematical question the brief raised
was resolved from raw data (§2) and required no qualification of a manuscript
claim.

Open items carried forward, all pre-existing: a second real collection; the
weight-value and category-partition robustness sweeps; exhaustive interior-`k`
verification; `[AUTHOR BLOCK]` and anonymisation; four `TODO(author)` citations;
reference 8; DOI re-resolution; an AI-use disclosure if required.
