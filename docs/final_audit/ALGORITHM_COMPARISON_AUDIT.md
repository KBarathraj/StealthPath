# Algorithm comparison audit: Option 2 same-objective benchmark

**Date:** 2026-12-06.
**Scope:** the five entrants S1–S5 and the two objective baselines B1 and B2, as preregistered in `docs/conference_2026/18_BENCHMARK_PREREGISTRATION.md` (sha256 `0a8fb38c…`).
**Method:** checked independently, by reading:
- the solver source;
- the runner, `tools/benchmark/run_benchmark.py`;
- the raw run1 outputs.

Where a number appears below, it was recomputed from the raw files in this audit unless marked otherwise. Verified numbers carry the tag **[V]**. Numbers taken from a committed summary without recomputation carry **[S]**.

## 1. Verdict

**Yes, the five algorithms were compared on the same mathematical problem, under the same constraints, on the same instances.** No algorithm received problem information that another lacked, with two disclosed exceptions, both properties of the method rather than defects:
- **S2's heuristic.** S2 receives a heuristic computed from the instance. Its cost is charged, and reported three ways.
- **S5's training.** S5 is trained on the unperturbed graph, and then queried on perturbed graphs without retraining. That is the registered question.

**Four qualifications** limit what the comparison establishes. None is hidden in the existing report, but they should travel with any claim made from it:
1. **The C1 cases are highly correlated.** In 848,129 of 852,768 C1 cases (99.46%), the optimum equals the unperturbed optimum for the same (principal, k) **[V]**. The 852,768 agreements are broad coverage of one graph's single-edge neighbourhood, not 852,768 independent tests.
2. **The agreement checks the implementations, not the model.** All four exact solvers share:
   - the graph view;
   - the weight table;
   - the category partition;
   - the cost definition;
   - the target set and the hop cap.

   A shared modelling error would pass. And "independently written" means separate code paths within one project, not separate authors.
3. **The A\* advantage is mostly reverse-reachability pruning, not heuristic guidance.**
   - Only 70 of 783 nodes have a finite heuristic (prereg §0).
   - S2 never pushes a label at a node that cannot reach a target.
   - S1 was not given the same reachability filter, so the comparison does not separate the two effects.
4. **The "dominated" verdict for Q-learning depends on a registered accounting choice.**
   - Training cost is spread over 200 queries per trained policy. With that denominator, the median amortised time is 3.496 ms against S1's 1.288 ms.
   - Spread over 600 or more queries it would be 1.24 ms, below S1 **[V]**. The registered rule is what it is, and the verdict under it stands.
   - But the conclusion "Q-learning is slower" is conditional on that denominator. The post-hoc route-reuse control (§7) is the stronger argument against S5.

## 2. Mathematical problem (identical for every entrant)

Graph:
- `data/goad_graph.json` (sha256 `3c1bef97…`), with 783 nodes and 5,825 relationships;
- the GPO-expansion view, which has 5,608 edges, all walkable under `F.ALLOWED`, with 30 walkable types **[V]**.

For a route $P = (e_1,\dots,e_m)$ with $1 \le m \le H = 20$, from source $s$ to any of the 8 tier-0 targets:

$$C_k(P) = \sum_{i} w(e_i)\cdot\big(1 + (k-1)\,[\,c(e_i) \in \{c(e_1),\dots,c(e_{i-1})\}\,]\big)$$

Here $w$ is the static weight (scenario A0 = production `risk.py`, `be87516a…`), $c$ is partition P0 (10 categories), and $k \in \{1.2, 2.0\}$. Equivalently, $C_k = B + (k-1)R$.

**How each implementation computes the step cost:**

| entrant | step cost | evidence |
|---|---|---|
| S1 | `history_cost_fn(table, k)`, the production cost function | `run_benchmark.solve_all` |
| S2 | `w * k if c in cats else w` | `astar_history.py` L134 |
| S3 | same expression | `reference.py`, `step = …` |
| S4 | same expression | `p1_probe.layered_reference`, `ng = g + (…)` |
| S5 | the production `history_cost_fn(table, k)` as the reward, negated | `warm_q.py` and `q_learning.train` |
| ground truth | integer arithmetic at SCALE = 100, cross-checked against `fractions.Fraction` on every witness | `exact_cost.py` |

**Partition identity.** Partition P0, which S2–S4 receive, equals the production `category_of` used by S1 and S5 on all 30 walkable types **[V]**.

**Hop cap and feasibility.** Every exact solver enforces $H = 20$:
- S1 and S2 with Pareto (cost, hops) labels;
- S3 with Pareto labels;
- S4 by explicit hop layers with no cross-hop dominance.

S5's episodes and greedy extraction are capped at the same `max_hops`. The cap never binds in C1: on 0 of 852,768 cases does the H = 783 optimum differ **[V]**.

## 3. The entrants

| id | method | role | optimality argument | tie-breaking |
|---|---|---|---|---|
| S1 | label-setting (Dijkstra order) over (node, category set), Pareto (cost, hops) | production planner; exact | label-setting with non-negative steps; Pareto dominance is exact because continuation cost depends only on the category set | insertion counter, independent of k |
| S2 | A\* over the same state space | exact | $h(v)$ = static reverse-Dijkstra distance to T: admissible ($k \ge 1$ ⇒ step ≥ w) and consistent; $h(t) = 0$; dominance never consults $h$ (`astar_history.py` docstring, checked) | insertion counter |
| S3 | FIFO label-correcting, Pareto, EPS-tolerant | exact referee | full label correction, then min over target labels | (cost, hops, label id) |
| S4 | hop-layered DP, best cost per (node, set) per layer | exact referee | exhaustive over layers 1..H; no cross-hop pruning | first strict improvement |
| S5 | tabular Q-learning, ε-greedy, α 0.1, γ 1.0, 50k episodes, failure penalty −100 | approximate | none; scored against S1's exact optimum | first maximal action |
| B1 | unit-cost Dijkstra | objective baseline only | — | — |
| B2 | static-weight A\* | objective baseline only | — | — |

**One structural note on S5.** Its Q-table is keyed `(node, mask, edge index)`. A single-edge retype keeps edge indices, so a policy trained on the base graph can be replayed on a perturbed one. The value it learned for the retyped edge reflects that edge's old cost. That is the registered generalisation question, not an error.

## 4. Evaluation protocol and fairness

| question | finding |
|---|---|
| Same instances? | Yes. C0 and C1 run all of S1–S4 on each (view, source, k) inside one call (`solve_all`). C2 times every solver on the same perturbed view in a shuffled order per repetition. C4 times S1 on exactly the replay cases |
| Same success criterion? | Yes. The exact cost of the returned witness, by `exact_cost`, against the common integer optimum. A different witness at equal cost is co-optimal, not a disagreement |
| Extra information? | S2 receives $h$, computed from the instance graph only (no source, no k), and its cost is reported as `S2_pre`. S5 receives the base graph at training time. No entrant sees the optimum |
| Equivalent operations timed? | Mostly. Graph load, view and perturbation are excluded for all. S2's `pre` is charged three ways (query, query + pre/48, query + pre). S5's amortised time includes training (÷200) and the per-configuration action-table build (÷48), mirroring S2. **Asymmetry, disclosed:** S5 replay is timed once per case, while S1 in C4 is the median of 3 calls; S1 in C2 is the median of 5 |
| Training vs inference separated? | Yes. `train_ns`, `replay_ns` and `ctx_ns` are recorded separately per case; replay-only is reported (median 0.0222 ms) **[V]** |
| Run conditions | Single process, `perf_counter_ns`, 50 warm-up cases, GC collected per case. **Disclosed deviation:** about 13% of the C2 run (by wall time) ran before the process was moved to BelowNormal priority on 12 cores, and the machine was in interactive use. All C4 timing ran under the later setting. Pairwise comparisons are within-case and order-shuffled, so they are robust to this. Absolute milliseconds are not portable |
| Post hoc vs registered | The route-reuse control is the only post-hoc analysis. It is labelled post hoc in its code docstring, in its output's `status` field and in report §6. No registered rule or hyperparameter was changed after results were seen |

## 5. Results (on this graph, this machine, Python 3.13.11)

### 5.1 Correctness (rule 1): passed

| set | cases | entrant evaluations | disagreements |
|---|---|---|---|
| C0 | 48 | 192 | 0 |
| C1 | 852,768 | 3,411,072 | 0 **[V]**, all feasible, cap binds 0 |

### 5.2 Time (C2: 10,000 solves; per case, the median of 5 repetitions) [S]

| solver | median ms | p95 ms |
|---|---|---|
| S2_amortised (query + pre/48) | 0.069 | 0.222 |
| S2_query | 0.062 | 0.213 |
| S2_cold (query + pre) | 0.378 | 0.624 |
| S1 | 1.246 | 2.219 |
| S3 | 6.828 | 23.343 |
| S4 | 68.440 | 258.188 |

- **Rule 2:** fastest exact solver = S2 under both amortised and cold accounting.
- **Ratios** (median S1 / median S2), recomputed **[V]**: 18.0× (amortised) and 3.30× (cold).
- **E4 held:** S1 is faster than S3, and S3 is faster than S4.

### 5.3 Search effort (C1) [S]

| solver | expanded labels (mean) | median |
|---|---|---|
| S2 | 3.17 | 2 |
| S1 | 28.20 | 35 |
| S3 | 991.76 | 1,022 |

S2 expanded no more labels than S1 on 100% of cases (E2 held). S4 counts layer states, a different unit; on C2 its median is 14,248.

### 5.4 Memory (tracemalloc, first 1,000 C2 cases; median KiB) [S]

| solver | median KiB |
|---|---|
| S2 query | 10.6 |
| S2 pre | 11.05 |
| S1 | 47.0 / 45.6 (k = 1.2 / 2.0) |
| S3 | 682.5 |
| S4 | 8,013 |

### 5.5 Q-learning (S5)

| measure | result |
|---|---|
| C3: training on the unperturbed view, 240 runs | **240 / 240 optimal**, 240 converged, median training 0.673 s **[V]** |
| C4-R: replay without retraining, 48,000 cases | 47,900 with gap ≤ 1% (99.79%) **[V]**. 40 found no route; 60 succeeded with gap > 1%. All 5 seeds were identical (9,580 / 9,600 each) |
| amortised per-query time | median 3.496 ms vs S1 1.288 ms on the same cases **[V]** |
| replay alone | median 0.0222 ms |
| rule 7 | **dominated** (the accuracy condition holds; the time condition fails) |
| rule 8 (generalises) | **passes** (99.79% ≥ 95%). This **contradicts registered expectation E5**, and is reported as a failed prediction |
| rule 9 (warm start helps) | **no**. Warm: 11,998 / 12,000 at 82.5 ms median. Cold: 12,000 / 12,000 at 70.1 ms [S] |

### 5.6 Objective baselines (not ranked) [S]

Zero-regret fractions on C2:

| baseline | k = 1.2 | k = 2.0 |
|---|---|---|
| B1 (hop count) | 0.699 | 0.702 |
| B2 (static weights) | 0.998 | 0.994 |

The static planner almost always finds the history-aware optimum on this graph. This is consistent with r4's census result (84 switches in 426,384 cases).

## 6. Registered expectations

| # | expectation | outcome |
|---|---|---|
| E1 | all exact solvers agree on C1 | held |
| E2 | S2 expands ≤ S1 everywhere | held |
| E3 | S2_amortised faster than S1 | held |
| E4 | S1 < S3 < S4 in time | held |
| E5 | S5 does not generalise; S5 dominated | **half failed**: S5 generalises under rule 8; "dominated" held |
| E6 | cap binds on 0 cases | held |

## 7. Post-hoc control (not preregistered)

Reusing the **unperturbed** S1 route verbatim on each perturbed case, on seed 0's 9,600 C4 cases:
- reuse is within 1% of the optimum on 9,588;
- replay is within 1% on 9,580;
- replay is never right where reuse is wrong (replay-only 0; reuse-only 8; neither 12) **[S, `posthoc/route_reuse.json` `07f58234…`]**.

**Reading:** the C4-R "generalisation" rate measures how rarely a single-edge retype moves the optimum on this graph. The 99.46% invariance of C1 optima (§1) shows the same property. It does not measure what the policy learned. This is the decisive finding about S5, and it is post hoc.

## 8. Scientific interpretation

1. **Established (on this graph):**
   - four exact methods of different families return the same optimal cost on every one of 852,768 cases;
   - A\* with a static lower bound is the fastest of them, under both registered accountings;
   - tabular Q-learning reaches the exact optimum when trained per query (240 / 240), but is dominated under the registered rule.
2. **Not established:**
   - any claim about other graphs or Active Directory in general;
   - any claim that A\*'s guidance (rather than its reachability pruning) is what makes it fast;
   - any claim that Q-learning is inferior in general. One tabular configuration, on one small graph whose optima barely move under the perturbation family, is not a test of RL as a method.
3. **The RL result is a property of the graph and the perturbation family.**
   - Here the optimum rarely moves, so a stale route is almost always right, and a learner adds nothing over route reuse.
   - On a graph or perturbation family where optima move often, the comparison could come out differently. This benchmark does not test that.

## 9. Reproducibility evidence

**Clean-clone validation, 2026-12-05/06.** The proposed commits were made in an isolated scratch repository, then cloned fresh in both `core.autocrlf` modes:
- the full suite gives 387 passed / 17 skipped;
- 54 benchmark tests pass;
- `verify_frozen` reports 11 / 11;
- the preregistration digest is OK;
- `RESULTS_SHA256SUMS` matches 30 / 30;
- C0 (48 cases) and C1 configurations 0–2 (144 cases) were recomputed with 0 mismatches;
- `summarize` re-runs byte-identically.

Details: `REPRODUCIBILITY_AUDIT.md`.

## 10. Still requiring evidence

| claim | what would establish it |
|---|---|
| A\*'s speedup comes from guidance beyond reachability | time S1 with the same reverse-reachability pre-filter (a new, post-hoc entrant) |
| S5 behaviour where optima move | a perturbation family with a materially lower invariance rate than 99.46% |
| platform independence | run on Linux or macOS after the S4 import fix (`REPRODUCIBILITY_AUDIT.md` §4) |
| timing stability | a repeat of C2 on an idle machine. The registered rules use ≥ 5% margins, and every reported "faster" decision clears them by a wide margin, but no repeat was run |
