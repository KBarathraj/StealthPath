# Revision log — r0 → r1

**Date:** 2026-11-29
**r0:** `docs/conference_2026/paper/stealthpath_conference_draft.md` (55,940 B),
preserved byte-identically in this directory as
`r0_preserved_draft_2026-11-29.md`. The original IEEE manuscript
`paper/stealthpath_ieee.tex` is **untouched** (mtime 2026-10-13).
**r1:** `stealthpath_conference_r1.md`.

Only substantive changes are listed. Every number in r1 traces to
[09](../09_MANUSCRIPT_EVIDENCE_AUDIT.md), which recomputed it from the repository.

---

## 1. Corrections — things r0 stated that were wrong or unsupported

| # | r0 | r1 | Source |
|---|---|---|---|
| 1 | Abstract: costs "derived from a named ATT&CK technique and the telemetry that would record it" | **only 14 of 23 sourced weights carry a technique ID**; 9 are Sigma-rule or writeup only. Reworded, and the split is tabulated in §5.1 | [09](../09_MANUSCRIPT_EVIDENCE_AUDIT.md) §2.2 (A8) |
| 2 | Silent on what "both baseline halves answered" means | **18 of 23 sourced weights have at least one `NONE_FOUND` half.** Stated in §5.1 and limitation 3 | A9 |
| 3 | "0 of 423,932" off-route switches presented as the screening result | **both definitions reported.** Registered wording gives **64/84 and 20 off-route switches**; the clean separation holds only for the implemented wording. Recorded as deviation D1 | A1, [11](../11_SCREENING_CRITERION_REVIEW.md) §4.1 |
| 4 | `R(P*) = 0` ⇒ invariance presented beside the empirical off-route claim | **separated**: theorem with proof and four checked assumptions in §9.5; off-route claim demoted to empirical with a **counterexample** | A7, [11](../11_SCREENING_CRITERION_REVIEW.md) |
| 5 | "the same perturbations move the static optimum 31× more often" | retained, **with both contrasts defined in the same sentence**, plus the matched cross-tab | A2, [10](../10_STATISTICAL_REVIEW.md) §5.1 |
| 6 | "84 of 426,384" with no interval attached | **"over the preregistered interval `k ∈ (1,2]`"** everywhere, with the full nested K table | A3 |
| 7 | 93.909 % modal share quoted beside results computed on the expansion view | **both denominators reported**: 93.909 % / HHI 0.8837 on 4,991 edges, **81.826 % / HHI 0.6964 on the 5,728 the results use** | A4 |
| 8 | Reference 9 (Akwo et al.) cited at INDEX | **removed.** Not locatable at publisher or in any index; the sentence is covered by [5] and [6] | [12](../12_CITATION_AND_RELATED_WORK_AUDIT.md) §3.5 |
| 9 | Reference 5 (Youssef 2026) marked `CROSSREF + abstract`, with volume 16(1):32052 | **downgraded to INDEX**, volume/article dropped, cited for the research direction only, `TODO(author)` attached | §3.4 of the citation audit |
| 10 | "D. Ngo" (IJCAI-25); "A. Abo-alian, A. Youssef, and A. Badr" (2025) | **H. Q. Ngo, M. Guo, H. X. Nguyen**; **A. Abo-alian, M. Youssef, N. L. Badr** | verified at publisher / proceedings |
| 11 | Guo et al. AAAI-22 at INDEX, cited once in passing | **upgraded to OFFICIAL and used substantively**: its independent finding that practical AD graphs have short maximum path length corroborates our 9-hop maximum and feeds §11's explanation | §3.3 of the citation audit |

## 2. Additions — new analysis that did not exist in r0

| # | Addition | Why it matters |
|---|---|---|
| 12 | **The matched cross-tab** (§9.3): all 84 switches lie among the 2,637 pairs whose static optimum had already moved; 0 of 423,747 with an unmoved static optimum switch; matched contrast 2,553–2,637 vs 2,637 | Closes the obvious objection that 31× compares unlike things, and is a second clean separation independent of the on-route one |
| 13 | **Crossed cluster bootstrap** (§10.1): principal-clustered (+63 % width) and edges × principals (+106 %) beside the registered edge-clustered interval | The design is crossed; the registered interval resamples one margin. Reported as post-hoc robustness, registered interval unchanged |
| 14 | **Pooled risk difference** as the lead effect size for H-B2: +1.294 × 10⁻⁴, RR 1.82, CI including zero | More informative than either registered summary, and reconciles their sign disagreement |
| 15 | **Quantified explanation of the H-B2 sign disagreement** (§10.2): 192–216 within-modal vs 432–456 across-modal configurations per edge; positive diffs average +0.0156, negative −0.0026 | Turns "the summaries disagree" into a mechanism a reviewer can check |
| 16 | **Five-edge counterexample** to the off-optimum screen (§9.5), with `k* = 1.625` | Prevents an empirical regularity being read as a theorem |
| 17 | **The 24-principal baseline table** (§9.1), independently recomputed | r0 discussed 3 principals; the paper's frame is 24 |
| 18 | **§6.2's second half**: the hop bound never bound (max 9 of 20), so the Pareto fix changed no reported number | Honest sizing of C4. Omitting it overstates the correctness contribution |
| 19 | **The name-ambiguity reproducibility note** (§8.1): two names denote both a CertTemplate and a User, so principals must resolve by index and kind | An independent reimplementation resolving by name gets 22 principals, not 24 |
| 20 | **§3.4 positioning table** and an explicit "where this paper sits" | r0's related work did not state the attacker/defender axis as the differentiator |
| 21 | **Three title alternatives with reasons** | Required; the chosen title concedes single-collection scope in its own indefinite article |
| 22 | **§13 cross-version check**: the census ran on Python 3.12.10; every §10 statistic reproduced exactly on 3.13.11 | Cheap, real reproducibility evidence |
| 23 | **§13 provenance paragraph** | Records the sidecar built in [13](../13_REPRODUCIBILITY_IMPROVEMENTS.md) |

## 3. Structural changes

- Expanded to the full 18-section structure. New standalone sections: **4 Formal
  problem definition**, **6 Exact search and correctness**, **7 Certificate**,
  **13 Reproducibility**. r0 folded these into background and methodology.
- **§5.4 "What the model does not represent"** is new and explicit: no probability,
  no defender, no time, no execution, no per-organisation telemetry, undifferentiated
  repeats. A reader must be able to tell what is optimised.
- **§12 Limitations** rewritten as 11 numbered items, with the single-collection
  limit named as the biggest. r0 distributed several of these through the prose.
- **§10.4** is a standalone deviations table (D1–D5).
- Contributions restated as C1–C5 **with an explicit "not claimed" list**.

## 4. Claims removed or weakened

| Removed / weakened | Reason |
|---|---|
| Any implication that weight concentration *causes* invariance | 2,637 static changes refute it ([09](../09_MANUSCRIPT_EVIDENCE_AUDIT.md) §5) |
| The off-optimum screen as part of the criterion | not a theorem; counterexample §9.5 |
| Volume/article number for reference 8 | unverified |
| "84 switches" unqualified | interval-dependent |
| Unqualified "rarely changes routes" phrasing (also rejected as a title) | overgeneralises from one collection |

## 5. Unchanged on purpose

- **The preregistration.** Not edited. H-B2 and H-B3 texts stand; outcomes are
  reported against them as written.
- **Every historical artifact.** `3c1bef97…` collection, `d6b78678…` protocol,
  `ec090a95…` accepted H5/H6 artifact, `7a5d92df…` archived H5/H6 artifact — all
  verified unchanged this session.
- **Figures C1–C3.** Audited (`FIGURES_AND_TABLES.md`), kept, not regenerated.
- **r0 and the IEEE manuscript.** Both preserved.

## 6. Still open in r1

Author decisions, not research work:

1. `[AUTHOR BLOCK]`, and anonymisation for double-blind review.
2. Four `TODO(author)` citations: ATT&CK release version, Sigma revision, BloodHound
   release, GOADv2 release. All four are bibliographic, none needs new work.
3. Reference 8: resolve at the publisher or delete the sentence.
4. Reference 10 (Goel et al., GECCO 2022) was already doing no independent work and
   is a candidate for removal if it cannot be verified.
5. Re-resolve every DOI at the publisher before submission.
6. A generative-AI use disclosure, if the venue requires one.
7. **A second real collection** — the only item on this list that is research, and
   the one that would change the paper's ceiling.

---

## 7. Next edit pass — specified from the four reviews

[14](../14_INDEPENDENT_REVIEW_REPORT.md) reviewed r1 from four positions. r1 is
complete and internally consistent as it stands; the following are the changes those
reviews call for, **specified here and not yet applied**, so the next pass has a
written target rather than a re-read.

| From | Change to r1 |
|---|---|
| C-M1 | **Abstract: the count alone.** Move every interval to §10, where its meaning is defined. r1's abstract currently carries the edge-clustered interval. |
| C-M2 | **§10.1 leads with the crossed interval** as the honest one; the registered edge-clustered interval stays, labelled "what we preregistered, which we now consider too narrow for a crossed design". |
| C-M4 | **D1's definition mismatch moves to the results' opening paragraph.** A definition change that converts a perfect separation into a failed one must not first appear in a deviations table. |
| B-M2 | **§6 gains a complexity statement**: `\|V\| · 2^C · H` worst-case label bound, plus observed Pareto front sizes. |
| B-M3, D-M3 | **Contributions cut from five to three**: (i) the census and its answer; (ii) the correctness result; (iii) the validated certificate and screen as one item. C3 is a corollary and C4 changed no number here. |
| B-M4 | **§9.5 leads with the 20 registered-definition counterexamples**; the five-edge synthetic counterexample demoted to a footnote, since it refutes a claim nobody careful would make. |
| B-m2 | **§6.2's counterexample is shown**, not cited to supplementary material. |
| A-M1, A-M3 | **New named limitation**: robustness to the weight *values* (distinct from the `k` sweep) and to the category partition is **untested**, with the likely direction of effect. Replaced by a weight-perturbation sweep if that experiment is run. |
| A-m2 | **Threat-model paragraph** in §5: full graph knowledge, no defender response, minimise summed detection cost to any tier-0 object, no time budget. |
| C-M3 | **§10.2 states that the design could not have resolved H-B2's effect size**, and that no power calculation was preregistered. |
| C-m3 | **H-B1 labelled uninformative by construction** (observed rate 250× below its threshold). |
| D-M1 | **§1 states plainly whether history-dependent detection cost is proposed elsewhere or is this project's own hypothesis.** If the latter, say so. |
| A-m1, A-m3, B-m1, B-m3, B-m4, C-m1, C-m2 | Minor: give the 3 extra DC targets; say why `AddKeyCredentialLink` is deferred despite 66 edges; name the insertion-counter tie-break in the text; define label-setting vs label-correcting; handle `k*` at `ΔR = 0`; raise the crossed bootstrap to 2,000 resamples; never print `n = 24` beside `658` without saying it counts discordant edges. |

Two items need computation and both are minutes from stored data: the 2,000-resample
crossed bootstrap (C-m1) and running the independent Pareto reference on a sample of
**non**-switches as well as the 84 switches (Reviewer B's missing experiment).
