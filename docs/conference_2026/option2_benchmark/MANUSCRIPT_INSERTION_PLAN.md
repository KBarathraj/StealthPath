# Manuscript insertion plan and recommendation

**Date:** 2026-12-05.
**Status:** a plan only. **No r5 has been written.** The protected r4 (`checkpoints/option1_r4/`) and the working copy (`option1_working/`) are unchanged by this document.

## Recommendation

**Keep Option 1 (r4) as the paper. If an r5 is made, derive it from the checkpoint and add the benchmark as one short validation subsection, not as a new headline.**

Why:
- **The benchmark's best result strengthens r4; it does not replace it.** Four independently written exact implementations agree on all 852,768 census cases (k ∈ {1.2, 2.0}; 3,411,072 entrant evaluations). That is strong computational cross-validation of r4's contribution C3 ("a correct exact search"), which currently rests on one independent search. It does not validate the modelling assumptions the solvers share (graph view, weights, partition, cost definition, targets, cap); r5 must say so.
- **The A\* result is real but not novel.** On this graph it is 18× faster than S1 with preprocessing shared across 48 queries, and 3.3× with per-query preprocessing, mostly through reverse-reachability pruning. But A\*-based exact RCSP is prior art (Hart 1968; Ahmadi et al. 2021). Framed as an algorithmic contribution, it would invite a fair "known technique" review. As an engineering note, it is useful: certification-scale runs become cheap.
- **The learning result is negative.** Q-learning is dominated, and its replay rate is matched by reusing the old route (post hoc). One honest sentence is worth including; a section is not.
- **The brief's own constraint:** do not discard the r4 contribution to make the paper look like an algorithm comparison. This plan keeps C1–C3 intact.

If page budget is tight, Option 1 as it stands loses nothing essential. The benchmark can go in a supplementary artifact instead.

## Proposed r5 insertions (not applied)

| where in r4 | insertion | size |
|---|---|---|
| §*Exact search and the dominance rule* (`sec:search`), after the hop-cap counterexample | One paragraph: *Independent cross-check.* State that three further exact methods (A\* with a static reverse-Dijkstra lower bound, FIFO label-correcting, hop-layered DP) agree with the planner on all 852,768 cases (426,384 pairs × k ∈ {1.2, 2.0}; 3,411,072 entrant evaluations), with 0 disagreements. Call it cross-validation of the implementation, not of the model. Name the preregistration hash | ~5 lines |
| Same subsection, or Evaluation | A 4-row table (S1–S4: median, p95, labels expanded, memory) plus one sentence: on this graph A\* is fastest largely through reverse-reachability pruning, because only 70 of 783 nodes can reach tier-0. Report shared-preprocessing (18×) and per-query (3.3×) figures separately, and mark both graph-specific | table + 2 lines |
| *Hypotheses and deviations* (`sec:dev`) | One sentence: per-case tabular Q-learning reaches the optimum (240/240) but is dominated by exact search on amortised cost. Its held-out replay rate is matched by reusing the unperturbed route (post hoc) | 2–3 lines |
| Contributions, item C3 | Add "…and cross-checked by three independently written exact methods on all 852,768 census cases" | 1 line |
| Related work | Hart 1968 [A\*], Ahmadi 2021 (abstract-level only), Feillet 2004 (label-correcting); optionally Watkins & Dayan 1992 and Goel 2024 if the Q-learning sentence is kept. Use the wording limits in `RELATED_WORK_VERIFICATION.md` §4 | 2–3 lines + 3–5 refs |

**Do not add:**
- any claim that A\* is a contribution;
- any timing claim beyond this graph and machine;
- the word "generalises" for Q-learning without the post-hoc qualifier;
- B2's near-zero regret as a new finding (r4 already makes that point through the census).

## Before an r5 is started (author decisions)

1. Whether the ~0.3 pages fit the venue limit. r4 has never been compiled, so the page count is an estimate.
2. Whether to cite Ahmadi 2021 at abstract level, or read the full text first (`RELATED_WORK_VERIFICATION.md` §6).
3. The r4 checkpoint's open items (author block, version/access dates, venue) still apply to any r5.
