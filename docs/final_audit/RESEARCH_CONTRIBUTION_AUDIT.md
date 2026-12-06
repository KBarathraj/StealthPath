# Research contribution audit

**Date:** 2026-12-06.
**Inputs:**
- the authoritative manuscript, r4: `docs/conference_2026/paper_r4/main.tex` (`8e2f345d…`). Its working copy, `option1_working/main.tex`, differs by one Related Work sentence and one bibliography entry;
- `option2_benchmark/RELATED_WORK_VERIFICATION.md`;
- the benchmark outputs;
- a targeted literature search on 2026-12-06 (§4).

## Verdict: **DEFENSIBLE CONTRIBUTION WITH LIMITATIONS**

The contribution is a carefully executed **empirical characterisation** of when a history-dependent cost model changes the optimal route on one frozen AD collection, plus a validated certificate and a soundness fix for hop-bounded exact search. It is **not** a new algorithm, and it is **not** a demonstrated practical advantage for detection-aware routing.

The evidence supports the manuscript's own hedged framing. It does not support any stronger framing.

## 1. The precise research problem

Given a directed multigraph of AD principals, static per-relationship detection weights $w$, and a partition of relationship types into technique categories, find a route from a principal to a tier-0 target, within $H$ hops, that minimises

$$C_k(P) = B(P) + (k-1)\,R(P), \qquad k \ge 1,$$

where $R(P)$ is the weight on edges whose category has already appeared. The scientific question is **when** the $C_k$-optimal route differs from the static ($k = 1$) optimum, whether that can be predicted, and whether the answer is an artifact of the weights or the partition.

## 2. Mathematical formulation: verified against the code

| manuscript statement | implementation | status |
|---|---|---|
| step costs $w$ on first category use, $kw$ after | `astar_history.py` L134; `reference.py`; `layered_reference`; `history_cost_fn` | matches |
| $C_k = B + (k-1)R$ | follows from the step rule (a repeat edge costs $w + (k-1)w$) | matches |
| Screen theorem ($R(P^*) = 0$ ⇒ optimal for all $k \ge 1$) | proof is two lines and correct, given a $k$-independent feasible set; the hop cap is $k$-independent | correct |
| Certificate (two solves certify $[1, K]$) | correct because each route's cost is affine in $k$ and a minimum of affine functions is concave; equal endpoint costs imply the $k=1$ route is optimal throughout | correct |
| Pareto (cost, hops) dominance needed under a hop bound | counterexample in §3.3 of r4; regression tests fail 4 / 20 on the cost-only version | correct and verified |
| $\lvert S\rvert = 783 \cdot 2^{10} = 801{,}792$ augmented states | 10 categories in the expansion view | consistent |

## 3. What is new, and what is not

| element | novel? | evidence |
|---|---|---|
| History-dependent detection cost (category-repeat multiplier) on an identity graph | **Plausibly new as a model.** No prior work with this exact model was found, but the search was not exhaustive (§4) | Goel et al. (ESORICS 2024) use per-edge *detection probabilities* and a history-carrying state, but optimise success probability with RL on synthetic graphs. Static detection-risk-weighted path selection exists in the patent and attack-graph literature |
| Exhaustive single-edge perturbation census (426,384 cases), preregistered | **Methodologically distinctive.** Preregistration plus exhaustive enumeration is uncommon in this literature. It is not a new idea in itself | protocol hash `d6b78678…` |
| Affine form, screen and certificate | **Not new mathematics.** It instantiates parametric shortest path (Karp–Orlin; Young–Tarjan–Orlin; Chakraborty et al.), and r4 says so | r4 Related Work |
| Pareto dominance under a hop bound | **Not new.** It is standard RCSP labelling (Feillet 2004; Irnich & Desaulniers). The counterexample and regression tests are useful engineering evidence | — |
| Option 2 benchmark: A\*, label-correcting and layered DP vs label-setting | **Not novel algorithms.** A\*-based exact RCSP is established (Hart 1968; Ahmadi et al. AAAI 2021). Its value is cross-validation of the implementation and a cost profile on this objective | `ALGORITHM_COMPARISON_AUDIT.md` |
| Tabular Q-learning vs exact search | **Not a contribution about RL.** It is a well-controlled negative result on this graph | §6 |

**Contribution beyond implementing existing algorithms.** The contribution is the **question and the measured answer**: a falsifiable, preregistered characterisation of when history-dependence matters, with a mechanism that survived a preregistered robustness study. The mechanism has three parts:
- $\Delta R < 0$;
- $R_1 > 0$;
- the switch falls on a case where the static route moved.

The algorithms are instruments.

## 4. Literature check (2026-12-06; targeted, not systematic)

| work | verification level | relevance |
|---|---|---|
| D. Goel et al., "Optimizing Cyber Defense in Dynamic Active Directories Through Reinforcement Learning," ESORICS 2024, LNCS, pp. 332–352, doi 10.1007/978-3-031-70879-4_17 | **META (Crossref, 2026-12-06)**. Part of the arXiv text was read earlier | Closest AD prior art. RL attacker; per-edge detection probability; synthetic graphs. **Upgrade the r5 citation from arXiv to this LNCS record** |
| D. Goel, A. Neumann, F. Neumann, H. Nguyen, M. Guo, "Evolving RL environment to minimize learner's achievable reward: an application on hardening AD systems," arXiv:2304.03998 | META (arXiv abstract page) | RL attacker vs defender on AD graphs. Defender-side; not yet cited |
| H. Q. Ngo, M. Guo, H. Nguyen, "Adaptive wizard for removing cross-tier misconfigurations in AD," arXiv:2505.01028 (2025-05-02) | META (arXiv) | Probably the r4 `ngo2025` entry. Confirm that the bib entry matches this record |
| Guo et al., AD edge blocking (AAAI 2022/2023) | already in r4 (`guo2022`) | Defender's dual problem; BloodHound-style shortest paths are short |
| Hart 1968; Ahmadi et al. 2021; Feillet 2004; Watkins & Dayan 1992; Schwartz & Kurniawati 2019 | as recorded in `RELATED_WORK_VERIFICATION.md` | Needed only if the benchmark subsection is added |
| Static detection-risk-weighted attack-path selection | search results include patents and game-theoretic stealth papers. **None verified to the abstract level here** | r4's novelty sentence must stay hedged ("we do not know of prior work"); it must not become "first" |

**Gap.** A systematic search of the attack-graph literature (Scopus or IEEE Xplore) for "stealth", "detection cost" and "evasion-aware path" was not done. It should be done before submission.

## 5. Does the benchmark strengthen the contribution?

**Yes, modestly, and only for C3** (correctness of the exact search):
- r4's C3 rests on one structurally different reference (S3).
- The benchmark adds two more method families (A\*; layered DP with no dominance).
- All four agree on 852,768 cases, with all witnesses validated and exact integer costs.

**What that strengthens:**
- correctness of the implementation, which matters because every census number depends on it.

**What it does not strengthen:**
- the model's validity, since the solvers share it;
- novelty;
- the case that detection-aware routing helps.

B2's zero-regret rate (99.4–99.8%) is consistent with r4's finding that history rarely changes the route. It is not new evidence for C1.

## 6. What the negative RL findings establish

**Established:**
- On this graph, under single-edge retypes, a tabular Q-policy trained once per (principal, k) replays to the optimum 99.79% of the time.
- So does reusing the old route without any learning (post hoc).
- Under the registered accounting, Q-learning is dominated by exact search.

**This is a finding about the graph and the perturbation family:**
- optima move in only 0.54% of C1 cases;
- the state space is small enough (801,792 augmented states, 70 nodes that can reach tier-0) for exact search to take about 1 ms.

**It is not evidence that RL is inferior for attack-path analysis in general.** RL's usual motivations are partial observability, stochastic success, and graphs too large for exact search. None of them is present here.

The project's own linear-Q work (`planners/linear_q.py`) exists precisely for graphs where exact search does not finish. That regime is not tested by this benchmark.

## 7. The detection-weight concentration

**Use the figure that matches the denominator:**
- In the expansion view every census and benchmark result uses, 4,687 of 5,608 walkable edges (**83.6%**) carry the modal weight 4.0 **[recomputed 2026-12-06]**.
- Over `DEFAULT_TRAVERSAL_SET` the figure is 4,687 / 4,991 = **93.9%**.

Both are correct. The manuscript correctly uses 83.6% for its view. It must not be "corrected" to 93.9%.

**Consequence:** the graph offers little static weight variation, so **the data cannot demonstrate that detection-aware routing is a practical advantage.** r4 does not claim it does. Three things are consistent with that:
- B2 (static weights) is within 0 regret on 99%+ of cases;
- the census finds 84 switches in 426,384 cases;
- the flat-weight stress scenario (A4a) shows the history term alone can dominate when static signal is absent.

Any sentence implying that detection-aware routing *helps attackers or defenders in practice* is unsupported.

## 8. Claims: keep, weaken, remove

| claim | status |
|---|---|
| 84 / 426,384 switches over $k \in (1, 2]$, for the production anchor; [83, 91] over anchors | **supported** (pinned by r4's verification matrix) |
| mechanism held in 498 / 498 non-stress switch instances | **supported**, with the scope "under these scenarios and partitions" (r4 already says this) |
| count is not robust (38–84) | **supported**; r4 reports it as a failure of invariance |
| 0 false-invariant certifications over 3,837,456 predictions | **supported** |
| "we do not know of prior work that proposes this model" | **keep hedged.** Do not strengthen it to "first" |
| four exact methods agree on 852,768 cases | **supported**, if r5 adds it. Must say "implementation cross-check, not model validation" and "cases are correlated" |
| A\* is fastest on this graph | **supported**, with "on this graph" and the reachability caveat |
| Q-learning dominated; replay matched by route reuse | **supported**, with "post hoc" on the reuse control and "registered amortisation over 200 queries" |
| any generalisation to AD, to other graphs, or to RL in general | **remove** if it appears; r4 does not make one |
| detection-aware routing as a practical advantage | **unsupported**; r4 does not claim it |

## 9. Verdict reasoning

- **Not "strong contribution":** one collection, modelled (not calibrated) weights, a small effect, and no algorithmic novelty.
- **Not "insufficiently differentiated":** the question (when does history-dependence change the optimum?) is not answered elsewhere, as far as the targeted search found. The preregistered census with a robustness study is a distinctive and honest design.
- **Not "unsupported claims":** every r4 headline is pinned to an artifact, and the paper already reports its failed predictions (H-B2, E5 in the benchmark).
- **Therefore: defensible with limitations.**
  - The limitations are the single graph, the weight provenance and the concentrated weights.
  - They bound where it can be published (a workshop or conference track that values negative and characterisation results) more than whether it is honest.
