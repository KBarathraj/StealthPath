# Manuscript evolution, original IEEE draft → r4, and a response to the mentor

Every reason in this document is labelled by where it comes from:

| label | meaning |
|---|---|
| **[DOC]** | written in a dated project record, which is cited |
| **[DATA]** | follows from a measured result |
| **[INTERP]** | my interpretation; there is no record of the reason |

Version history: the original draft (`paper/stealthpath_ieee.tex`, last modified 2026-10-13) → r0 (2026-11-29, conference-track markdown) → r1 → r2 → r3 (2026-11-30) → r4 (2026-12-03, LaTeX). Every version is preserved unchanged.

## 1. What the original draft set out to establish

- **The question.** Whether history-dependent detection risk is what makes *adaptive* attack planning necessary (H3), on a real AD graph.
- **The design.** Four planners (unit Dijkstra, static A\*, exact history search, tabular Q-learning) on **3 documented entry points**.
- **The headline.** A negative result: no route changes; Q-learning reaches the optimum 15/15; the k sweep is flat.
- **The explanation.** Graph-wide **concentration**: 93.9% modal-weight share, 95.3% in one category.
- **The boundary.** Two hand-placed edges (H5/H6, +53.45%).

The comparison of four planners was a vehicle for testing H3. It was not designed as a benchmark of search algorithms. The draft itself said:
- A\* vs Dijkstra differ only because of the weights;
- H2 "could not have failed";
- Q-learning "found nothing the exact search did not" (`findings.md`).

## 2. What changed, and why

| # | change | reason | source |
|---|---|---|---|
| 1 | An independent Q1-style audit judged the draft "a strong conference paper, not a Q1 journal one" | single graph; 3 entry points; the registered H1–H4 statistics never run as designed; one unread competing paper | **[DOC]** `audit_2026-11/00_EXECUTIVE_VERDICT.md` (2026-11-26) |
| 2 | **Cost-only dominance in the exact search was found unsound under a hop cap**, and replaced by Pareto (cost, hops) | proved with a counterexample; changes no reported number (the cap never binds) | **[DOC]** `audit_2026-11/14_…`, `execution_2026-11/01_…`, `07_EXECUTION_DECISION.md` (2026-11-27) |
| 3 | **The concentration explanation was narrowed** to the path-level C_k = B + (k−1)R; the "concentration explains invariance" causal claim was dropped | the same graph re-routes **statically** 2,637 times under the same perturbations, so a uniform graph is not why history doesn't matter; H5 is itself a counterexample | **[DOC]** `23_FINAL_RESEARCH_DECISION.md` item 4; `audit_2026-11/18_…`; r3 Finding 3 **[DATA]** |
| 4 | A 240-perturbation boundary study (E2a): 5 switches, all on SQL_SVC, ΔR = −4.0 | the audit asked for "≥ 200 perturbations, pre-registered" in place of 2 hand-placed edges | **[DOC]** `execution_2026-11/05_…`, `07_…` |
| 5 | **Expanded to the exhaustive 426,384-case census** (E2b) | E2a declared "three documented entry points" as a limitation; the whole of E2a cost 6.9 s, so sample size was never the constraint; the full single-edge space × all 24 principals is 17,766 × 24 | **[DOC]** `conference_2026/03_BOUNDARY_PREREGISTRATION.md` (Part A rationale) |
| 6 | Headline changed from "no route changes" to **"84 of 426,384"** | with all 24 principals and the full perturbation space, switches exist; the 3-entry "none" was a property of those 3 entries | **[DATA]** census |
| 7 | Affine certificate and R = 0 screen added; independent reference validation (852,600 solves) | the audit's "one formal result inside the model" (`00_…` item 2); a reviewer must be able to check the negative cases | **[DOC]** `audit_2026-11/06_…`, `conference_2026/02_…`, `15_…` |
| 8 | **Q-learning and the four-planner comparison removed from the paper** (r0 already demoted them to "§6.4 Learned planners, and why they are not the contribution"; r1 onwards drops them) | r0's own text: the learner "matches the exact optimum and therefore adds nothing"; the audit: "Q-learning is a confirmation, not a contribution… Do not add PPO/GNN/transfer learning to look advanced"; venue fit: the target venue states it may reject papers whose primary contribution is ML | **[DOC]** r0 §6.4; `00_EXECUTIVE_VERDICT.md` item 7; `05_CONFERENCE_SHORTLIST.md`. **[INTERP]** The r0→r1 revision log does **not** record the removal explicitly. The documented arguments support it, but no single dated decision says "remove" |
| 9 | Unsourced-weight counts corrected (22 → 23 of 35), "every weight traced" withdrawn | the claim was false against the live code | **[DOC]** `23_…` item 4; r1 revision log #1–2 |
| 10 | 31× static/history ratio withdrawn as a robustness claim | it divides two different contrasts; the matched contrast is equal to within 3.2% | **[DOC]** `REVISION_LOG_R2.md`; `10_STATISTICAL_REVIEW.md` |
| 11 | Off-route screen: "0 of 423,932" kept only with the registered-definition result (20 counterexamples) | the clean number belongs to a definition that was not registered | **[DOC]** r1 log #3; `11_SCREENING_CRITERION_REVIEW.md` |
| 12 | Youssef 2026 downgraded and cited for existence only | publisher page unread | **[DOC]** `12_CITATION_AND_RELATED_WORK_AUDIT.md` §3.4. This review re-verifies its metadata and abstract via Crossref (`RELATED_WORK_CANDIDATES.md` §C) |
| 13 | **Tie/anchor disclosure** ([83, 91]) | an independent exact enumeration found 123,577 cases with co-optimal k = 1 routes, 8 of them with differing R; the census's single k\* = 1 switch exists only because of the anchor choice | **[DOC]** `17C_…` §7.2, passed to the author for the r4 decision; added to r4 after the independent audit flagged it as blocking (`paper_r4/INDEPENDENT_AUDIT.md`) |
| 14 | **Tier 1 robustness study**, which changed the headline | r3 limitation 3: "robustness to weight values and partition is UNTESTED, and the result may be an artifact of either". Result: the count is **not** invariant (38–84; P1 removes 25); the mechanism held in 498/498 non-stress switch instances | **[DOC]** `16_…`, `17_ROBUSTNESS_PREREGISTRATION.md`; **[DATA]** `TIER1_RESULTS.md` |
| 15 | Format: markdown r0–r3 → IEEEtran LaTeX r4, about 6 pages | user instruction for an Overleaf project | **[DOC]** session brief |

## 3. Claims corrected, withdrawn or superseded

| original claim | status in r4 |
|---|---|
| "History-dependent cost changes **no** route" | **superseded.** True for the 3 entry points on the unperturbed graph. Over the full single-edge space it is 84 of 426,384, in [83, 91] by anchor |
| "Concentration is the measurable antecedent" | **withdrawn as causal.** The path-level R(P\*) screen is the proved, operator-computable condition |
| "Q-learning reaches the optimum 15/15" | **not in r4. Still true and reproducible** (re-run this session, 15/15 identical). It does not bear on r4's question |
| "The k sweep is flat" | **narrowed.** Flat for 3 entry points; across the census, switches rise from 31 to 94 over k = 1.2 to 5 |
| H5 "+53.45%" boundary | **not in r4.** Superseded by the census as the boundary evidence |
| "Every weight traced to ATT&CK/Sigma" | **withdrawn.** 23 of 35 sourced, 14 with an ATT&CK ID |
| "22 of 35 sourced" | **corrected** to 23 |

## 4. Response to the mentor

> **Did we drop the algorithm comparison?** Yes. That deserves a straight explanation, because the original draft looked like an algorithm comparison and r4 does not.
>
> **What the original actually compared.** The four planners were not solving one problem. Dijkstra minimised hops, A\* minimised static detection cost, and the exact search and Q-learning minimised the history-dependent cost. So the table that showed unit Dijkstra at 20.00 and A\* at 15.10 on SQL_SVC measured *which objective* picks a quieter route. It did not measure which algorithm searches better.
>
> The one same-objective pair was exact search against Q-learning. There, Q-learning matched the optimum on 15 of 15 runs. Those were its own 3 training cases, it used more compute than the exact solver, and it could not possibly do better than the exact solver. We re-ran it this week and it still reproduces exactly. It shows Q-learning *can* recover an optimum on a small, fully known graph. It does not show Q-learning is a better planner.
>
> **Why the paper changed.** Independent audits (records dated 2026-11-26 to 11-30) found:
> 1. a correctness bug in the exact search, now fixed;
> 2. that the 3-entry-point design hid the effect we were measuring: with all 24 principals and every single-edge change, there are 84 route switches, not none;
> 3. that the original "concentration" explanation did not survive testing.
>
> We therefore rebuilt the study around the question the data could answer rigorously: **when does the history-dependent objective change the optimal route?** That is answered exhaustively (426,384 cases), with a proved screen, an independently validated certificate, and a preregistered robustness study. The robustness study showed the count depends on the weight table, which r4 now states openly.
>
> **What r4 does not do** is say which *algorithm* is better. That would need a fair same-objective benchmark, which we have designed (`ALGORITHM_BENCHMARK_DESIGN.md`) but not run:
> - several exact solvers (label-setting, A\* with an admissible heuristic, label-correcting, exhaustive DP), plus Q-learning as an approximate arm;
> - the same graph, cost, hop cap and cases for all;
> - all checked against one verified optimum;
> - compared on cost, success, time, memory, expansions and, for Q-learning, held-out generalisation.
>
> We recommend adding it to r4 as a secondary section (Option B in `MENTOR_ALIGNMENT_AUDIT.md`) rather than turning the paper into an algorithm comparison.
