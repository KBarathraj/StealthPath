# R2 verification matrix

**Date:** 2026-11-29. Verifies `stealthpath_conference_r2.md` against the 13 changes
specified in `REVISION_LOG.md` §7 and against the raw data and source code.
**Every headline number below was recomputed this pass** from
`results/conference_2026/census_pairs.csv.gz`, `data/goad_graph.json` or
`stealthpath/`, not carried over from r1 or from an audit document.

---

## 1. The 13-item completion matrix

| # | Item | Requested change | Manuscript location | Evidence source | Verification | Status |
|---|---|---|---|---|---|---|
| 1 | **C-M1** | Abstract: the count alone; all intervals to §10 | Abstract ¶3 | — | `grep` over abstract lines 25–85 returns **no** `95 %`, no `[0.0…%]`, no "interval of" other than "an interval of `k`". Count appears as "84 of 426,384 cases … an exact count over a complete enumeration and carries no sampling uncertainty". | **Completed** |
| 2 | **C-M2** | §10.1 leads with the crossed interval; registered one labelled too narrow | §10.1 | `census_pairs.csv.gz`, seed 20261129 | Table reordered widest-first, crossed row first and marked "headline, post-hoc"; registered row reads "what we preregistered"; prose states "we consider the registered interval too narrow for a crossed design, and we say so rather than leading with it". Registered interval **reproduced exactly**: `[8.4431 × 10⁻⁵, 3.3772 × 10⁻⁴]`. Principal-cluster reproduced exactly: `[3.7525 × 10⁻⁵, 4.5030 × 10⁻⁴]`. | **Completed** |
| 3 | **C-M4** | D1's definition mismatch to the results' opening paragraph | **§9 opening, framing fact 2**; also §9.5.2, §10.4 D1, abstract scope ¶ | raw CSV + 24 recomputed baseline routes | Appears before any result in §9, naming both definitions and both answers (84/84 and 0/423,932 implemented; 64/84 and 20/424,440 registered) and stating that the clean number belongs to the definition not registered. | **Completed** |
| 4 | **B-M2** | §6 complexity statement plus observed Pareto front sizes | **§6.4** (new) | instrumented copy of `exact_history_search` over the 24 baseline searches | Bound `O(\|V\| · 2^C · H)` stated with every symbol defined, the `H` factor attributed to the two-dimensional front, and `783 × 2¹⁰ × 20 = 16,035,840` given. **Measured**: max front size **2** at both `k = 1` and `k = 2`; 1,673/1,676 and 1,661/1,664 states hold exactly 1 label (**99.82 %**); mean reached states per search **69.8** and **69.3** of 801,792 (0.0087 %); 3 of 24 principals have any 2-label state. | **Completed** |
| 5 | **B-M3, D-M3** | Contributions 5 → 3 | §2 | — | Three contributions C1–C3; `grep` for `C4`/`C5` returns only the explanatory note. C3 names the screen "a three-line corollary … not an independent contribution". | **Completed** |
| 6 | **B-M4** | §9.5 leads with the 20 registered-definition counterexamples; synthetic demoted | §9.5.2 | raw CSV + baseline routes | §9.5.2 opens "The decisive evidence is **in this census**, not in a construction" and gives the 20 first, with the both-definitions table. The synthetic instance follows the mechanism explanation, with its own limitation stated ("its *baseline* is already history-sensitive … it refutes the claim as a universal statement"). | **Completed with a stated deviation** — see §2.1 below: kept in body text rather than reduced to a footnote. |
| 7 | **B-m2** | §6.2's counterexample shown, not cited | **§6.3** (new) | `tests/test_exact_history_hop_cap_real_weights.py`, `stealthpath/risk.py` | Six nodes, five edges, every weight read from `PROVISIONAL_WEIGHTS`: `AddKeyCredentialLink` 5.5, `HasSIDHistory` 0.3, `GenericAll` 4.0, `DCSync` 6.5 — confirmed by direct lookup. Both labels' arithmetic shown (5.80 at 2 hops; 4.66 at 3 hops), the true capped optimum 12.30, plus both boundary cases (`H ≥ 4`: both rules agree at 11.16; `H = 2`: genuinely infeasible). All five facts are live assertions in that test module. | **Completed** |
| 8 | **A-M1, A-M3** | Named limitation: weight values and category partition untested, with likely direction | **§12.3**, cross-referenced §5.2, §5.5 | raw CSV × `PROVISIONAL_WEIGHTS` | Named as limitation 3 and separated from the `k` grid. Direction of effect for the partition stated (finer → more categories → fewer repeats → `R` toward zero → screen fires more → fewer than 84 switches). **New quantified exposure, computed this pass:** of the 84 switches, **32** involve a type whose weight is **unsourced**, **73** a sourced weight with **no ATT&CK ID**, **66** a type with at least one `NONE_FOUND` telemetry half. Both sweeps named as future work and explicitly not run. | **Completed** |
| 9 | **A-m2** | Threat-model paragraph in §5 | **§5.1** (new) | — | Goal, knowledge (full graph, stated as deliberately strongest), what the attacker does not face (no defender, threshold, triage, eviction, time, per-step failure), and what "cost" means (ordinal additive proxy, not a probability). | **Completed** |
| 10 | **C-M3** | §10.2 states the design could not resolve H-B2's effect size; no power calculation preregistered | §10.2; also §8.5, §12.10 | raw CSV; `03_BOUNDARY_PREREGISTRATION.md` (`d6b78678…`) | "**No power or minimum-detectable-effect calculation was preregistered**" in both §8.5 and §10.2; conclusion upgraded to "**H-B2 was untestable as designed**, which is a statement about the design and not about the hypothesis". Replication advice now includes computing the MDE before freezing. | **Completed** |
| 11 | **C-m3** | H-B1 labelled uninformative by construction | §9.8; §12.10 | raw CSV | "**Supported, and uninformative by construction.** The observed rate is 0.0197 %, ~250× below the threshold … **is not counted among the paper's supported predictions.**" | **Completed** |
| 12 | **D-M1** | §1 states whose hypothesis this is | **§1.1** (new); abstract ¶1; §3.4; §14 ¶1 | `12_CITATION_AND_RELATED_WORK_AUDIT.md` + the reference list's own verification levels | "**It is ours, and we say so**"; four-row table of what each prior strand proposes and leaves untested; "'We propose it and we test it' is the accurate description"; "this paper does not refute a published proposal, and it would be a straw man to present it as doing so". | **Completed** |
| 13 | **Minor bundle** (A-m1, A-m3, B-m1, B-m3, B-m4, C-m1, C-m2) | seven clarifications | see below | see below | all seven verified individually in §1.1 | **Completed** |

### 1.1 Item 13 broken out

| Sub-item | Change | Location | Verification |
|---|---|---|---|
| **A-m1** | the 3 extra DC targets named | §8.1 table, §12.13 | "enabling them adds **3** targets and would change every reported route … excluded to keep the frame fixed, not because they are not tier-0 in practice". Recomputed: `tier0_targets()` returns **8** on the expansion view. |
| **A-m3** | why `AddKeyCredentialLink` is deferred despite 66 edges | §5.2 | Deferral rule stated (sourced in order of appearance on an observed route) and verified: the type appears on **none** of the 24 baseline routes, whose types are `MemberOf`, `GenericWrite`, `AddSelf`, `AddMember`, `WriteOwner`, `GenericAll`, `DCSync`, `GPLink`, `SQLAdmin`, `HasSession`, `WriteDacl`, `Contains`, `ForceChangePassword`. **And the rule's limit is stated**: 30 of its 66 edges are in the 658-edge cone, and it is the destination type of **2 of the 84 switches** — both recomputed this pass. |
| **B-m1** | the tie-break rule named in the text | §6.1; §13 | "a monotonically increasing **insertion counter**, compared after cost"; both load-bearing properties given (independent of node indices; independent of `k`). Matches `exact_history.py`'s `counter` field. |
| **B-m3** | label-setting vs label-correcting defined | §6.1 (both defined at first use), §6.5 | Definitions given inline: priority-queue extraction with finality vs queue extraction with revisiting. |
| **B-m4** | `k*` at `ΔR = 0` | §7.1 | "**When `ΔR = 0` there is no crossover** and `k*` is undefined … our implementation returns no value in that case rather than a sentinel". Verified against `analysis/certificate.crossover_k`, pinned by `test_crossover_none_when_delta_R_zero`. Every `k*` use in §9–§10 is over the 84 switches, all with `ΔR < 0` — verified: `dR ∈ {−4.0, −3.6, −3.5, −0.3}`, all negative. |
| **C-m1** | crossed bootstrap to 2,000 resamples | §10.1 | Recomputed, seed 20261129: **R = 2,000 → [9.2639 × 10⁻⁶, 5.5818 × 10⁻⁴]**, width 5.489 × 10⁻⁴. R = 400 reproduced r1's figure (`[4.57 × 10⁻⁶, 5.2535 × 10⁻⁴]`, width 5.2077 × 10⁻⁴ against r1's 5.207 × 10⁻⁴). Upper bound and width moved < 6 %; lower bound 4.6 → 9.3 × 10⁻⁶. Monte Carlo caveat withdrawn in r2, and the withdrawal is stated. |
| **C-m2** | `n = 24` never printed beside 658 without the distinction | §10.2 | Table rows now read "Edges in the paired statistic **658**" and "Edges entering the sign test = **discordant edges** (`w_e ≠ a_e`) **24**", with an explicit sentence: "The `24` here is the number of discordant edges, not a sample size". `grep` confirms every later mention reads "24 discordant edges". |

---

## 2. Changes not completed as specified, with reasons

### 2.1 B-M4 — the synthetic counterexample is in the body, not a footnote

`REVISION_LOG.md` §7 specified "the five-edge synthetic counterexample demoted to a
footnote, since it refutes a claim nobody careful would make." The revision brief's §5
separately requires both counterexamples to be included "with enough detail for readers
to understand their significance" and requires verifying their distinctness.

A footnote cannot carry a six-node construction, its arithmetic, its executed `k` table
and a distinctness analysis. r2 therefore does the half of B-M4 that carries its
substance — **the 20 real counterexamples lead**, and the synthetic instance's weakness
is stated in the text where a reader meets it — and keeps the instance in the body with
the distinctness analysis in a footnote. The reviewer's objection (that the synthetic
example refutes a claim nobody careful would make) is stated in r2 in those terms.

### 2.2 The expansion-view concentration figures conflict with the brief

The brief's §3D instructed r2 to report the expansion view as **5,728 edges / 81.826 %
modal share / HHI 0.6964**. Recomputation shows the expansion view holds **5,608**
walkable edges, giving **83.577 %** and **HHI 0.7198**. Full derivation in
`REVISION_LOG_R2.md` §1.1; the arithmetic check is `5,608 − 617 = 4,991`, the default
traversal set's count, which 5,728 does not satisfy. Flagged here per the brief's §1
instruction, implemented as the corrected value, and marked in r2 §8.1 with a
parenthetical naming what r1 said and why it moved.

### 2.3 Not attempted in this pass, by instruction

| Item | Why |
|---|---|
| Weight-perturbation sweep; category-partition refinement | Brief §4: do not launch a new robustness experiment. Stated as untested in r2 §12.3 and named as future work. |
| Non-switch independent-reference sample | Reviewer B's missing experiment, not among the 13. Recorded in r2 §9.6 and §12.11 as an open check. |
| `stealthpath_conference_r0.md` | No such file exists. r0 is preserved as `r0_preserved_draft_2026-11-29.md`, unchanged. Creating a second copy under the brief's name would duplicate a preserved artifact. |
| Re-running the census | Brief §9. Not run. `census_pairs.csv.gz` read only, hash below. |

---

## 3. Headline numbers re-verified against source

Every row recomputed this pass. "Source" names what was read, not an audit document.

| Claim in r2 | Value | Source | ✓ |
|---|---|---|---|
| Pairs | 426,384 | `census_pairs.csv.gz` row count | ✅ |
| Switches over `k ∈ (1,2]` | **84** | `genuine_switch == 1` | ✅ |
| `K`-sensitivity | 31 / 58 / 84 / 90 / 94 | `switch_at_{1.2,1.5,2.0,3.0,5.0}` | ✅ |
| Switch sets strictly nested | **0 violations** | monotone check across the five columns | ✅ |
| Ties | **0** | `tie == 1` | ✅ |
| Matched cross-tab | 423,747 / 0 / 2,553 / **84** | `static_change_vs_baseline` × `genuine_switch` | ✅ |
| Static changes | **2,637** (= 2,553 + 84) | same | ✅ |
| `ΔR < 0`, `ΔB ≥ 0` | 84/84, 84/84 | `dR`, `dB` over switches | ✅ |
| `ΔB` range; distinct `ΔR` | `[0.0, 2.5]`; `{−4.0, −3.6, −3.5, −0.3}` | same | ✅ |
| Distinct `k*`; max | 9 values; **1.666667** | `k_star` over switches | ✅ |
| `k* = 1.0` occurs exactly once | **1 of 84** | same | ✅ |
| Screen fires | **301,518 / 426,384 = 70.72 %** | `R1 == 0.0` | ✅ |
| Certified | **426,300 / 426,384** | `certified == 1` | ✅ |
| Max hops | **9** | `max(k1_hops, kK_hops)` | ✅ |
| Within-modal / across-modal | **37 / 128,784** and **47 / 297,600** | `stratum` × `genuine_switch` | ✅ |
| Per-edge configurations | **648**, all 658 edges (cell-size set cardinality 1) | per-edge counts | ✅ |
| Stratum split per edge | **192/456** for 556 edges, **216/432** for 102 | per-(edge, stratum) counts; split determined by whether the edge's own type prices at 4.0 | ✅ |
| Nodes; all relationships | 783; 5,825 | `AttackGraph.load` | ✅ |
| Default traversal set walkable | **4,991** | type membership over the base graph | ✅ |
| **Expansion-view walkable** | **5,608** | `with_gpo_expansion().edges` | ✅ **corrected from 5,728** |
| Structural edges re-admitted | **617** (609 `Contains`, 8 `GPLink`), all at 0.1 | same | ✅ **corrected from 737** |
| Modal weight 4.0, count | **4,687** in both views | `weight_of` histogram | ✅ |
| Default-view share / HHI | **93.909 % / 0.8837** | same | ✅ |
| **Expansion-view share / HHI** | **83.577 % / 0.7198** | same | ✅ **corrected** |
| Categories; state space | **10**; 783 × 2¹⁰ = **801,792** | `category_of` over the view's traversal set | ✅ |
| `\|V\| · 2^C · H` | **16,035,840** | 783 × 1024 × 20 | ✅ |
| Tier-0 targets | **8** | `tier0_targets()` | ✅ |
| Route-bearing `User` principals | **24** | 24 exact searches at `k = 1` | ✅ |
| Weight table | 35 total, **23** sourced, **12** unsourced | `PROVISIONAL_WEIGHTS` | ✅ |
| Sourced with ATT&CK ID | **14 of 23** | `technique` field | ✅ |
| Sourced with a `NONE_FOUND` half | **18 of 23** | `channels` field | ✅ |
| Unsourced types with edges here | **2**: `AddKeyCredentialLink` 66, `ReadGMSAPassword` 1 | edge-type histogram | ✅ |
| Costable types; within-modal types | **28**; **9** at weight 4.0 | `DEFAULT_TRAVERSAL_SET ∩ PROVISIONAL_WEIGHTS` | ✅ |
| Switches involving an unsourced type | **32 of 84** | raw CSV × `PROVISIONAL_WEIGHTS` | ✅ **new** |
| … a sourced type with no ATT&CK ID | **73 of 84** | same | ✅ **new** |
| … a type with a `NONE_FOUND` half | **66 of 84** | same | ✅ **new** |
| `AddKeyCredentialLink` in the cone | **30 of 66** edges; destination type of **2** switches | cone enumeration; `new_type` over switches | ✅ **new** |
| Max Pareto front observed | **2** (`k = 1` and `k = 2`) | instrumented search, 24 baseline principals | ✅ **new** |
| States holding 1 label | **99.82 %** (1,673/1,676; 1,661/1,664) | same | ✅ **new** |
| Mean reached augmented states | **69.8** / **69.3** per search | same | ✅ **new** |
| Edge-cluster 95 % CI | `[0.00844 %, 0.03377 %]`, R = 10,000 | bootstrap, seed 20261129 | ✅ reproduced |
| Principal-cluster 95 % CI | `[0.00375 %, 0.04503 %]`, R = 10,000 | same | ✅ reproduced |
| **Crossed 95 % CI** | `[0.00093 %, 0.05582 %]`, **R = 2,000** | same | ✅ **new** |
| H-B2 mean paired difference | **+9.9567 × 10⁻⁵** | as registered | ✅ (reproduced in `10_`) |
| H-B2 sign test | **p = 0.0639**, 7 / 17 / 634, 24 discordant | same | ✅ |
| Risk difference; ratio | **+1.294 × 10⁻⁴**; **1.82** | pooled strata | ✅ |
| Name collision | `ADMINISTRATOR@ESSOS.LOCAL` and `…@SEVENKINGDOMS.LOCAL` each denote a `CertTemplate` and a `User`; name-keyed resolution yields **22**, not 24 | node enumeration by name and kind | ✅ |
| §6.3 weights | 5.5 / 0.3 / 4.0 / 6.5; capped optimum **12.30**; uncapped **11.16** | `PROVISIONAL_WEIGHTS`; `tests/test_exact_history_hop_cap_real_weights.py` | ✅ |
| §7.3 instance | `B` 8.10 / `R` 4.00 vs `B` 12.50 / `R` 0; `k* = 2.1`; certified over `[1, 2.1]` with route identity **not** stable | `tests/test_invariance_certificate_breadth.py` | ✅ |
| §9.5.2 instance | `B` 8.0 / `R` 4.0 vs `B` 10.5 / `R` 0; `k* = 1.625`; switch at `k = 1.7` | `tests/test_screening_criterion.py` | ✅ |

---

## 4. Obsolete-phrase sweep over r2

Each pattern the brief named, searched over `stealthpath_conference_r2.md`:

| Pattern | Occurrences | Disposition |
|---|---|---|
| `0 of 423,932` / `423,932` | 5 | **All qualified.** Every one carries "under the definition we implemented" or sits inside the two-definition table or the explanation of why the census sees it. None stands as the registered result. |
| `31×` | 3 | **All inside sentences that reject it.** "the ratio between them is not the statistic to quote"; "the apparent 31× robustness advantage **disappears**"; "which retires the 31× figure the unmatched ratio suggested". No standalone claim. |
| `84 switches` / `84 of 426,384` unqualified | 14 | **None unqualified.** Each is preceded in its own sentence or the immediately governing one by `k ∈ (1, 2]` or "the preregistered interval", or refers to the already-defined set of 84. |
| `93.909 %` | 1 | **Correctly scoped** — the "Default traversal set" row of the two-view table only. |
| `81.826 %`, `0.6964`, `5,728` | 2 lines | **Only inside the explicit correction note** stating what r1 reported and why it moved. |
| Universal off-optimum invariance | 0 | §9.5.2 states "**false in general**" and "we reject the universal form of the claim". |
| "fully sourced" / "telemetry-calibrated" / "calibrated detection" | **0** | Absent. §5.2 states the opposite three ways; §12.2 and §12.3 restate it. |
| Five contribution claims | 0 | Three; `C4`/`C5` appear only in the note explaining the reduction. |
| `beam` | 1 | **Only in the negation**: reference 8 reads "it is **not** described as using beam search". |
| Unqualified independent-observation claims | 0 | §9.6 and §12.11 both state the reference check covers the 84 switches and not a non-switch sample. [5]'s corroboration of the 9-hop maximum is marked as one external paper on other graphs. |

---

## 5. Preservation and artifact integrity

Verified by `sha256sum` after all edits:

| Artifact | SHA-256 | State |
|---|---|---|
| `data/goad_graph.json` | `3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2` | **unchanged** |
| `03_BOUNDARY_PREREGISTRATION.md` | `d6b78678bd25a11a91c6458b8222a12d19b63d27ac714565dac8ff46a94d72c9` | **unchanged** |
| `results/h5_h6.json` (accepted) | `ec090a95f08d43083e43e0f70f1306fc96ac249feb515088eeafbd2198f98fdd` | **unchanged** |
| `results/archive/h5_h6_committed_7f70ac1.json` | `7a5d92df2ffcfcf9b4d1a4b4993be9ca5c7338b14795a4691a53be8fd015c12d` | **unchanged** |
| `census_summary.json` | `06817de0c8c0475491b7e71be1cba7eee51128a5a738445d823d05160e5efedb` | **unchanged** |
| `census_switches.json` | `6baedfd9a04ca5b47201512b51d986f13e0ee13f112a9fef1b4d4aa2dc2eef35` | recorded; read only |
| `census_pairs.csv.gz` | `81bea09b577d8ed1dd4ef8088b085ea8976502edc407490d571d8f112d3bdd10` | recorded; read only |

Also unchanged: `stealthpath_conference_r1.md`, `r0_preserved_draft_2026-11-29.md`,
`REVISION_LOG.md`, `FIGURES_AND_TABLES.md`, `paper/stealthpath_ieee.tex`, audits
`00`–`14`, `docs/findings.md`, the three census figures, and every file under
`stealthpath/`, `tests/` and `tools/`.

**Repository state.** No source or test file changed in this pass. Suite:
**453 passed, 2 skipped** — identical to the pre-pass run. Nothing staged; `HEAD`
remains `ae96b84`. Nothing committed or pushed.

**Files created by this pass, all three new:** `stealthpath_conference_r2.md`,
`REVISION_LOG_R2.md`, `R2_VERIFICATION_MATRIX.md`.

---

## 6. Did the paper's main claim change?

**The central measurement did not. Three things around it did.**

| | r1 | r2 |
|---|---|---|
| Headline count | 84 of 426,384 over `k ∈ (1,2]` | **unchanged** |
| Headline interval | registered edge-cluster `[0.0084 %, 0.0338 %]`, in the abstract | **crossed `[0.00093 %, 0.05582 %]`**, in §10 only; abstract carries the count alone |
| Static-vs-history robustness | "31× less sensitive", with the matched contrast as a sharpening | **the 31× is retired**; the matched contrast — equal to within 3.2 % — is the claim |
| Off-route screen | both definitions reported in §9.5; deviation in §10.4 | **same numbers, moved to §9's opening**; the registered definition's 20 counterexamples now lead §9.5.2 |
| Expansion-view concentration | 81.826 % / HHI 0.6964 on 5,728 edges | **83.577 % / HHI 0.7198 on 5,608** |
| H-B2 | "not supported … inconclusive" | **"untestable as designed"** |
| H-B1 | "Supported" | **"Supported, and uninformative by construction"; not counted** |
| Robustness to weight values | a sentence in limitation 3 | **a named limitation with the exposure quantified**: 32 of 84 switches rest on an unsourced weight |
| Contributions | five | **three** |
| Whose idea it is | not stated | **stated: ours** |

Nothing was added to the paper's credit. Four things were taken away from it — the 31×,
two contributions, the narrower interval, and the implication that the model came from
the literature — and one number was corrected against r1's own source.
