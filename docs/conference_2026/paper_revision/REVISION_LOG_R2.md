# Revision log — r1 → r2

**Date:** 2026-11-29
**r1:** `stealthpath_conference_r1.md` — **preserved unchanged.**
**r0:** `r0_preserved_draft_2026-11-29.md` — **preserved unchanged.** (The revision
brief names this file `stealthpath_conference_r0.md`; that path does not exist in the
repository and was not created. The r0 content is byte-preserved under the name above,
as recorded in `REVISION_LOG.md`.)
**Original IEEE manuscript:** `paper/stealthpath_ieee.tex` — **untouched**, mtime
2026-10-13.
**r2:** `stealthpath_conference_r2.md`.

Scope of this pass: the 13 changes specified in `REVISION_LOG.md` §7, which were
derived from the four independent reviews in
[14](../14_INDEPENDENT_REVIEW_REPORT.md). Per-item status, manuscript location and
verification method are in `R2_VERIFICATION_MATRIX.md`. **No experiment was re-run, no
frozen artifact touched, no preregistration edited, and no historical record rewritten.**

---

## 1. The two places where r1 was wrong, not merely under-presented

These are corrections, not presentation changes, and both were found by recomputing
r1's own numbers from source rather than by reading its claims.

### 1.1 The expansion view has 5,608 walkable edges, not 5,728

r1 §8.1 reported the expansion view — the view every result in §9 and §10 is computed
on — as holding **5,728** walkable edges, giving a modal-weight share of 81.826 % and
HHI 0.6964. That 5,728 is the count of edges whose **relationship type** lies in
`DEFAULT_TRAVERSAL_SET ∪ GPO_EXPANSION_EDGES`. The expansion view does not admit edges
by type alone: `GPLink` is walkable only from a GPO and `Contains` only from an OU or
Container, which is the whole point of the scoped exception. Recomputed from
`data/goad_graph.json` (`3c1bef97…`) through `AttackGraph.with_gpo_expansion()`:

| | r1 | **r2 (recomputed)** |
|---|---|---|
| Expansion-view walkable edges | 5,728 | **5,608** |
| `Contains` edges admitted | 729 (all) | **609** of 729 — 120 excluded by source kind |
| `GPLink` edges admitted | 8 | 8 |
| Structural edges re-admitted | "737" | **617** |
| Modal-weight share (4,687 at 4.0) | 81.826 % | **83.577 %** |
| HHI | 0.6964 | **0.7198** |

Consistency check that makes the new figure the right one: `5,608 − 617 = 4,991`,
exactly the default traversal set's count. The two views now reconcile arithmetically,
which they did not under 5,728.

**This conflicts with the revision brief**, which instructed r2 to state
5,728 / 81.826 % / 0.6964 for the expansion view, and with
[09](../09_MANUSCRIPT_EVIDENCE_AUDIT.md) §A4, which recorded 5,728 as verified. The
brief directs that a requested change conflicting with stronger underlying evidence be
flagged and explained rather than implemented silently. It is flagged here, the
correction is implemented, and r2 §8.1 carries a parenthetical stating what r1 reported
and why it moved. **The audit's A4 finding itself still stands** — the paper was quoting
a default-traversal-set concentration beside routes computed on the expansion view; only
the expansion view's own numbers were wrong.

### 1.2 Stale item in `REVISION_LOG.md` §6

That section lists "Reference 10 (Goel et al., GECCO 2022) … a candidate for removal".
Goel et al. was already absent from r1's reference list; r1's entries 10–13 are
`TODO(author)` bibliographic items. r2 records the removal explicitly in the
reference-list note so a reader does not look for it. No historical log was edited.

---

## 2. The 13 specified changes

Each row names the manuscript location in r2. Full verification in
`R2_VERIFICATION_MATRIX.md`.

| From | Change | Where in r2 |
|---|---|---|
| **D-M1** | §1 states plainly that history-dependent detection cost is **this project's own proposal**, with a table of what each strand of prior work does instead and what it leaves untested. The phrase "we propose it and we test it" appears, and the straw-man risk is named and disclaimed. | **§1.1** (new), abstract ¶1, §3.4 table row, §14 ¶1 |
| **C-M1** | Abstract gives the **count alone**. Every confidence interval removed from it; replaced by "an exact count over a complete enumeration … resampling intervals are reported in §10 where their meaning is defined". | Abstract ¶3 |
| **C-M2** | §10.1 **leads with the crossed interval** as the headline; the registered edge-clustered interval is retained, reported, and labelled "what we preregistered … too narrow for a crossed design". Table reordered widest-first. | **§10.1** |
| **C-M4** | D1's definition mismatch moved to the **results' opening paragraph**, as framing fact 2 of 3, before any result. Still in §10.4 as D1 and in §9.5.2 in full. | **§9 opening**, §9.5.2, §10.4 |
| **B-M2** | New **§6.4 Complexity**: the `O(\|V\| · 2^C · H)` label bound with every symbol defined and the assumption that produces the `H` factor named (two-dimensional Pareto front; cost-only dominance would give `O(\|V\| · 2^C)`). Plus **measured** front sizes from instrumenting the 24 baseline searches. | **§6.4** (new) |
| **B-M3, D-M3** | Contributions **5 → 3**. C1 = census + answer + control; C2 = the correctness result; C3 = certificate and screen as one item, with the screen named a three-line corollary. A note states why five overstated the work. | **§2** |
| **B-M4** | §9.5.2 **leads with the 20 registered-definition counterexamples** and says why real counterexamples are the strongest form of refutation. The synthetic five-edge instance follows, with its limitation stated. | **§9.5.2** |
| **B-m2** | §6.2's counterexample is **shown in full** — six nodes, five edges, every weight from the paper's own table, both labels' arithmetic, why cost-only returns nothing, plus the two boundary cases (`H ≥ 4` the rules agree; `H = 2` genuinely infeasible). | **§6.3** (new) |
| **A-M1, A-M3** | New **named limitation 3**: robustness to the weight *values* and to the category *partition* is untested, distinct from the `k` grid, with the likely direction of effect for the partition, and with new evidence quantifying the exposure — 32 of 84 switches involve an unsourced weight; 73 of 84 a weight with no ATT&CK ID; 66 of 84 a weight with a `NONE_FOUND` telemetry half. | **§12.3**, cross-referenced from §5.2 and §5.5 |
| **A-m2** | **Threat model** paragraph: goal, knowledge (full graph), what the attacker does not face, and what "cost" means. | **§5.1** (new) |
| **C-M3** | §10.2 states that the **design could not have resolved** H-B2's effect and that **no power or minimum-detectable-effect calculation was preregistered**; the conclusion is upgraded from "inconclusive" to "untestable as designed", which is a statement about the design. | **§10.2**, §8.5, §12.10 |
| **C-m3** | H-B1 labelled **uninformative by construction** and explicitly **not counted** among supported predictions. | **§9.8**, §12.10 |
| **Minor bundle** (A-m1, A-m3, B-m1, B-m3, B-m4, C-m1, C-m2) | 3 extra DC targets given in §8.1 and §12.13; `AddKeyCredentialLink`'s deferral explained **and its exposure quantified** (30 of 66 edges in the cone, destination type of 2 of 84 switches); the insertion-counter tie-break stated in the text with both properties that matter; label-setting and label-correcting defined where first used; `k*` at `ΔR = 0` handled explicitly; crossed bootstrap raised to **R = 2,000** and the Monte Carlo caveat withdrawn; the sign test's `n = 24` labelled "discordant edges" wherever it appears and never printed beside 658 without that distinction. | §8.1, §5.2, §6.1, §6.1/§6.5, §7.1, §10.1, §10.2 |

---

## 3. Additions beyond the 13, required by the brief

| Addition | Why |
|---|---|
| **The certificate's route-identity instance, shown** (§7.3) | Brief §5 item 2. Cost-invariance and route stability must be distinguishable by a reader. The instance (`k* = 2.1`, certified cost-invariant over `[1, 2.1]` with `route_identity_stable = False`) is a live regression test. It cannot be shown from the census data, where route change and cost change coincide in all 426,384 pairs, so it is constructed — and that is stated. |
| **An explicit distinctness analysis of the counterexamples** (§9.5.2 footnote) | Brief §5 requires verifying the examples are genuinely distinct before presenting them as multiple. They are **not** independent: §7.3 and the five-edge instance are the same algebra (two routes, one with repeat mass, crossing at the `k*` the affine form predicts) instantiated at different weights for different claims. r2 says so and presents them as two instances of one mechanism. The 20 census counterexamples are independent of both. |
| **The H-B2 balance reconciliation** (§10.2) | Brief §3F. "Fully crossed and exactly balanced, 648 per edge" and "192–216 within-modal vs 432–456 across-modal per edge" are **both true and not in conflict**: 648 is the per-edge total; the stratum split inside it is 192/456 for the 556 edges whose own type prices at the modal 4.0 and 216/432 for the other 102, because the retype universe has 9 within-modal and 19 across-modal types and an edge's own type is excluded from its alternatives. Verified exactly. r2 states both and why they coexist. |
| **The four-unit rate table marked non-interchangeable** (§9.3) | Brief §3C and §6. The four rates differ by three orders of magnitude because their denominators count different things; r2 says any comparison must match the unit first. |
| **Scope note on the independent reference** (§9.6, §12.11) | Reviewer B's missing experiment. Agreement is established on the 84 switches, where it is most likely; r2 records the non-switch sample as an open check rather than implying the evidence is broader than it is. |

---

## 4. Claims weakened or removed in r2

| Removed / weakened | Reason |
|---|---|
| The unmatched **31×** ratio as a robustness claim | Two different contrasts. r2 states the ratio only inside sentences that reject it as a measurement, and gives the matched contrast (equal to within 3.2 %) instead. The converse — that the planners are equivalent in general — is also explicitly not claimed. |
| Five contributions | C3 was a corollary, C4 changed no number here. |
| 81.826 % / HHI 0.6964 / 5,728 for the expansion view | Recomputed; §1.1 above. |
| The registered interval as *the* interval | Resamples one margin of a two-margin design. |
| "H-B1 supported" counted as a supported prediction | Could not have failed. |
| Any implication that the off-optimum screen is part of the criterion | Not a theorem; 20 real counterexamples under the registered definition. |

---

## 5. Figures and tables — audit for this pass

**No figure was regenerated, and none needed to be.** Each was checked against the
corrections:

| Figure | Affected by a correction? | Action |
|---|---|---|
| **C1** `figC1_switch_rate_vs_K.png` — switch count vs `K` | **No.** Its x-axis is already "penalty interval top `K` (route change over `[1, K]`)", so the `k`-intervals are separated by construction; each point is annotated with its raw count; `ylim` starts at 0. | Keep. **Caption must state** that the figure annotates the model operating point `k = 1.2` while the preregistered primary interval is `K = 2`, or a reader takes 31 for the headline. |
| **C2** `figC2_dB_vs_dR.png` — `ΔB` vs `ΔR` | **No.** Plots the 84 switches with the sign convention stated on the axes. | Keep. **Caption must state** that only the 84 switches are plotted, not the 426,300 non-switches, and that the legend's within-modal / across-modal `n` are switch counts, not sample sizes. |
| **C3** `figC3_switch_rate_by_entry.png` — per-principal rate | **No.** Units verified (`100 × rate` against a `(%)` axis); non-zero bars annotated `k/n`; zero-rate entries drawn in grey rather than omitted, because the 19 zeros are part of the finding. | Keep. **Caption must state** that the largest bar is 46 of 17,766 = 0.26 %, so bar length is not read as frequency. |
| *Weight-concentration figure* | — | **None exists**, so the 5,728 → 5,608 correction reaches no figure. Had one existed it would have required the view in its caption. |
| *Statistical-uncertainty figure* | — | **None exists.** The four resampling schemes are a table (§10.1) with each scheme's margin named in the row. |
| *Screening diagram* | — | **None exists.** §9.5 separates theorem (§9.5.1) from empirical regularity (§9.5.2) in prose and headings; a diagram that put them side by side would blur exactly the distinction the section exists to draw. |

Generation script (`tools/figure_boundary_census.py`) and source-data references
(`census_summary.json`, `census_switches.json`, the frozen graph) are unchanged.
`FIGURES_AND_TABLES.md` remains the r1 index and is **not** edited; this section is the
r2 delta. The policy that figures are deterministic but not digest-pinned — numbers are
pinned, bytes are not — is unchanged and restated in r2 §13.

**Tables changed in r2:** §8.1 collection properties (two-view concentration table,
corrected); §2 contributions (5 → 3); §9.3 `K`-sensitivity (unchanged numbers, new
statement that the sets are nested and the rates non-interchangeable); §9.3 matched
cross-tab (unchanged numbers, reframed); §9.5.1 screen properties (five assumptions
instead of four narrated); §10.1 resampling schemes (reordered, crossed row now
R = 2,000); §10.2 primary test (discordant-edge labelling, stratum-split
reconciliation); §12 limitations (11 → 13 items); §6.4 complexity and front sizes
(new); §6.3 counterexample (new); §7.3 certificate instance (new); §1.1 prior-work
positioning (new).

---

## 6. Unchanged on purpose

- **The preregistration.** Not edited. H-B1 through H-B4 texts stand; outcomes are
  reported against them as written, including the two that failed.
- **Every frozen artifact.** `3c1bef97…` collection, `d6b78678…` protocol, `ec090a95…`
  accepted H5/H6 artifact, `7a5d92df…` archived H5/H6 artifact — all re-verified this
  pass (`R2_VERIFICATION_MATRIX.md` §3).
- **Raw census outputs.** `census_raw.jsonl`, `census_pairs.csv.gz`,
  `census_switches.json`, `census_summary.json`, `census_run.log` — read only.
- **r0, r1, the IEEE manuscript, `REVISION_LOG.md`, `FIGURES_AND_TABLES.md`, and audits
  08–14.** None edited.
- **Repository code and tests.** No source file changed in this pass; the suite is
  unchanged at **453 passed, 2 skipped**.

---

## 7. Still open after r2

Author decisions and future work, not revision work:

1. `[AUTHOR BLOCK]`, and anonymisation for double-blind review.
2. Four `TODO(author)` citations: ATT&CK release version, SigmaHQ revision, BloodHound
   release, GOADv2 release. All bibliographic.
3. Reference 8 (Youssef 2026): resolve at the publisher or delete the sentence. r2
   asserts no method of it.
4. Re-resolve every DOI at the publisher before submission.
5. A generative-AI use disclosure, if the venue requires one.
6. **The non-switch independent-reference sample** (§12.11). Minutes from stored
   configurations; strengthens C3; not run here because the brief restricts this pass to
   the manuscript.
7. **The weight-perturbation sweep and the category-partition refinement** (§12.3).
   Real experiments, labelled future work, explicitly not run in this pass. r2 states
   the robustness as untested rather than claiming it.
8. **A second real collection** — the only open item that changes what the paper can
   claim rather than how confidently it claims it.
