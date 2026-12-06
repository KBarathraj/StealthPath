# Mentor alignment audit: final report

**Date:** 2026-12-03. **This is an audit and plan only.**
- Not modified: `main.tex`, `references.bib`, the r4 ZIP, frozen data, protocols, `risk.py`, planners, and r0–r3.
- No Tier 1 or Tier 2 runs were made.
- No Git operations were made.
- The one computation run was a read-only **reproduction** of the original 15 Q-learning runs. Its output went to the scratchpad, and no repository artifact was written.

**Companion documents:**

| document | contents |
|---|---|
| `ORIGINAL_VS_R4_COMPARISON.md` | the four-planner reconstruction, the comparison matrix and the Q-learning reproduction |
| `MANUSCRIPT_EVOLUTION_AND_MENTOR_RESPONSE.md` | why the paper changed, with sources, and a draft reply to the mentor |
| `ALGORITHM_BENCHMARK_DESIGN.md` | the fair benchmark, not executed |
| `RELATED_WORK_CANDIDATES.md` | verified references, BibTeX and the insertion map |

## The seven required answers

**1. Does r4 satisfy the mentor's algorithm-comparison expectation? — No.**
- r4 compares two *objectives* (static vs history-aware) and validates *one* exact algorithm with independent references.
- It contains no comparison of algorithms solving the same objective, and no performance comparison.
- The original draft did not truly satisfy the expectation either. Its four planners solved three different objectives, and its one same-objective pair (exact search vs Q-learning) had no train/test split and no compute comparison.

**2. What did the original paper compare?** Three objectives on 3 entry points:

| planner | objective |
|---|---|
| unit Dijkstra | hops |
| static A* | static detection cost |
| exact search | history-aware cost |
| Q-learning | history-aware cost (approximate) |

The genuine result was an **objective comparison**: static-cost planning avoids DCSync on SQL_SVC (20.00 → 15.10) at equal hops, and history-dependence changed no route on those 3 entries. There was also a **convergence check** of Q-learning against the exact optimum: 15/15 at +0.00%, re-run this session and still exact.

**3. What does r4 actually establish?** Over all 17,766 single-edge retypes × 24 principals of one frozen GOADv2 graph:
- the history-aware optimum differs from the static one in **84 of 426,384** cases over k ∈ (1, 2], or [83, 91] depending on how equal-cost routes are tie-broken;
- every switch occurs where the static route already repeats a category and the perturbation moved it;
- the R(P\*) = 0 screen proves invariance for 70.7% of cases;
- the certificate made 0 false-invariant calls in 3.84 M predictions;
- the count is **not** robust to the weight table or partition (38–84 across 8 scenarios), but the switching mechanism held in all 498 non-stress switch instances.

**4. Why did the paper change?** Dated audit records document the reasons:
- a correctness bug in the exact search;
- the 3-entry design missing the effect;
- the concentration explanation failing;
- the audit's judgement that Q-learning is "a confirmation, not a contribution";
- the need to test robustness.

The removal of Q-learning between r0 and r1 is supported by these documents but **not recorded as an explicit decision**. I flag that as interpretation, not fact. Full table: `MANUSCRIPT_EVOLUTION_AND_MENTOR_RESPONSE.md` §2.

**5. Which references should be added and why?** All of these are verified at metadata level via Crossref, or arXiv for Cody. None was read in full.

| reference | why |
|---|---|
| Zenitani 2023 (C&S 126:103081) | attack-graph background |
| Di Puglia Pugliese & Guerriero 2013 (Networks 62(3):183–200) | RCSP survey, grounding the Pareto rule |
| Ahmadi et al. 2021 (AAAI 35(14):12217–12224) | modern exact RCSP; prior art for an A\* arm |
| Liu et al. 2026 (ESWA 300:130219) | RL-pentesting review |
| Nguyen et al. 2025 PenGym (C&S 148:104140) | RL-pentesting review |
| Cody 2022 (arXiv preprint) | RL plus attack-graphs framing |
| Dijkstra 1959; Irnich & Desaulniers | foundations, if a benchmark section is added |

**`youssef2026` should stay and be upgraded.** Crossref confirms vol. 16, art. 32052, and its abstract says it predicts technique *chains*, "not instantiated paths". The publisher page itself remains unread. Hart et al. 1968 (A\*) and Watkins & Dayan 1992 (Q-learning) still need verification; Crossref rate-limited this session.

**6. What would it take to determine which algorithm is actually better?** A preregistered benchmark (`ALGORITHM_BENCHMARK_DESIGN.md`). Its contents:
- **Exact solvers on one fixed history-cost problem**, all checked against a verified optimum:
  - label-setting;
  - **new** A\* over (node, category-set), with h = static-cost distance (admissible and consistent);
  - FIFO label-correcting;
  - exhaustive hop-layered DP.
- **Q-learning** as an approximate arm, tested on **held-out** perturbed cases for amortisation.
- **Unit Dijkstra and static A\*** reported only as different-objective baselines (C_k regret).
- **Metrics:** cost and gap, success, median/p95 time, peak memory, labels expanded, training and inference cost, seed variance.
- **Effort:** about 1 day of code, then about 2–8 h of compute.

Expectations, to be registered:
- All exact solvers agree.
- A\* pops fewer labels; it may *not* be faster in wall time, since searches touch about 70 states.
- Q-learning is dominated as a planner on a deterministic, fully known graph with a millisecond exact solver.

**7. Which research direction do I recommend? — Option B.**

## Options assessed

| | A: keep r4 as is | **B: r4 plus a same-objective benchmark** | C: reframe as an algorithm study |
|---|---|---|---|
| novelty | the census, certificate and robustness study, which are the paper's defensible core | the same core, plus a correctly framed benchmark | low. Exact RCSP solving and A\* are established (Ahmadi 2021, the survey); RL losing to exact search on a small known MDP is expected |
| evidence | complete and audited | complete for the core; the benchmark adds a new verified table | would need all the benchmark evidence, **and** would demote the 426k-case result to background |
| meets the mentor's expectation | no | **yes**: "which algorithm is better" answered fairly, alongside "which objective changes the route" | yes on the surface |
| feasibility | ready now (page-count check pending) | about 1 day of code, ≤ 8 h of compute; about 0.75 page in the 6–8 page budget | weeks; new framing, new related work, and the strongest results cut |
| scientific risk | the mentor's concern stays unanswered | low, if preregistered with the decision rules in §11 of the design | high. A benchmark on one small graph where every exact solver agrees in milliseconds is a thin algorithm paper, and it discards the contribution that survived four audits |

**Why B.**
- It answers the mentor's actual question honestly. The answer will most likely be "exact solvers tie on quality; A\* reduces expansions; Q-learning adds no value here". That is a legitimate, citable finding, and it is already pointed to by r3/r4's 852,600-solve agreement and the reproduced 15/15.
- It keeps r4's verified contribution as the headline.
- It costs little, because the reference solvers already exist and are validated.

C would trade a strong, exhaustive result for a weak benchmark. A leaves the supervisor's concern unaddressed.

**If B is approved, the order of work is:**
1. Write and hash `18_BENCHMARK_PREREGISTRATION.md`.
2. Implement A\* and the instrumentation, with tests.
3. Run C0–C4.
4. Add an r5 section: "Same-objective solver comparison", with the objective baselines in a separate table.
5. Apply the reference additions.
6. Re-audit.

**Nothing in r4 changes until you approve.**

## Integrity notes found during this audit

1. **The PPO evidence is incomplete.** `results/rl_comparison.json` was regenerated on 2026-11-02 without PPO (`ppo_seeds: []`). The PPO result exists only in `rl_comparison.log` (2026-10-13) and in prose. Do not cite PPO without a fresh recorded run.
2. **`youssef2026`'s verification level is recorded inconsistently.** `execution_2026-11/03_…` says FULLTEXT and `12_…` says INDEX. This review finds abstract level via Crossref (META + ABS).
3. **Project `CLAUDE.md` still says "22 of 35" sourced weights.** The code and the paper say 23. This was flagged by the r4 audit and has not been changed.
4. **r4 `main.tex` and the ZIP are unchanged since packaging.** sha256 `8e2f345d…` and `25fbf3ac…` respectively.
