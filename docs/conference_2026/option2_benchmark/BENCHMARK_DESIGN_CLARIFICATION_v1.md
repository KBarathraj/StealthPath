# Benchmark design clarification v1

**Date:** 2026-12-04.

**Clarifies:** `docs/conference_2026/mentor_review/ALGORITHM_BENCHMARK_DESIGN.md`. That file is left unchanged. Where this document and that one differ, this one governs, and `18_BENCHMARK_PREREGISTRATION.md` freezes the result.

**Status:** design, written before any benchmark workload ran. §0 discloses the one exploratory measurement made first.

## 0. Exploratory measurement made before this document (disclosed)

This was made to decide feasibility, not to choose any rule that depends on results. All three existing exact solvers were run once each on C0: the unperturbed graph, 24 principals × k ∈ {1.2, 2.0}, which is 48 solves per solver.

| solver | median | max | total over 48 |
|---|---|---|---|
| S1 production | 0.58 ms | 1.15 ms | — |
| S3 FIFO | 3.75 ms | 11.1 ms | — |
| S4 layered | 40.8 ms | 406 ms | 3.46 s |

- **Agreement and feasibility:** S1, S3 and S4 agreed on all 48 cases, and all 48 were feasible.
- **S4 state counts:** median 15,230 states, maximum 44,410.

A read of the census record (`census_pairs.csv.gz`) shows:
- **all 426,384 pairs are feasible at k = 2;**
- the largest optimum there is **73.5**;
- strata counts for (within/across, R₁ > 0) are:

  | stratum | R₁ = 0 | R₁ > 0 |
  |---|---|---|
  | across | 210,339 | 87,261 |
  | within | 91,179 | 37,605 |

These timings are **not** results. They are re-measured under the registered protocol.

## 1. S4 is feasible on C1

At a mean of about 72 ms per solve, C1's 852,768 solves cost about 61,000 CPU-seconds, which is about 1 h on 16–20 workers. **S4 therefore runs on all of C1** and is part of the ground truth as designed.

If C1 shows S4 taking more than 4× its C0 mean in aggregate, the run is not cut short silently. The overrun is recorded, and S4 completes.

S4 is "ground truth by exhaustion" **within one hop layer only**. It keeps the cheapest label per (node, category-set) *per hop count*, which is exact, because two labels at the same node, category set and hop count face identical suffix problems. It does no cross-hop dominance. That makes it a structurally different algorithm from S1, S2 and S3, which is why it serves as a referee.

## 2. Charging A*'s preprocessing

S2's heuristic is h(v) = d_s(v), the minimum **static** cost from v to the target set. It is computed by one reverse Dijkstra over walkable edges, with no hop cap. It depends only on the graph configuration and the weight table: **not on k and not on the source.**

So within one configuration, a single precomputation serves 24 sources × 2 k = **48 queries**. Each configuration retypes one edge, which changes static weights, so h is **recomputed per configuration**, never reused across configurations.

Three times are reported for S2:

| column | definition | what it answers |
|---|---|---|
| `S2_query` | search only, heuristic given | the cost of ordering by f = g + h |
| `S2_amortised` | `S2_query + pre/48` | the benchmark's actual workload: all principals and both k per configuration |
| `S2_cold` | `S2_query + pre` | one query on a fresh graph, which is how the app is used |

"A* helps after preprocessing" (decision gate) means `S2_amortised` beats S1 under the speed rule of §7. Whether it also beats S1 cold is reported separately. Neither is assumed.

Two further rules:
- **S2 is pure.** It uses only the static heuristic. There is no hop-distance pruning, no hop-capped heuristic and no bidirectional search. It uses the same Pareto (cost, hops) dominance as S1. Any tighter variant would be a different entrant, and none is registered.
- **Unreachable nodes.** Nodes with h = ∞ cannot reach a target. Their labels are never pushed. A source with h = ∞ returns "infeasible" after the precomputation.

## 3. Held-out replay vs warm-start retraining (two separate experiments)

| | C4-R: replay | C4-W: warm start |
|---|---|---|
| perturbations | 200, sampled from the 17,766 census configurations (§9 seed) | the **first 50** of those 200, in sampled order |
| policies | the C3 policies trained on the **unperturbed** graph, one per (principal, k, seed) | the same C3 policy as the initial Q-table |
| training on the held-out case | **none** | `W_EPISODES = 5,000` further episodes on the perturbed graph |
| control | — | a **cold** learner with the same 5,000-episode budget, starting from an empty Q-table |
| cases | 200 × 24 × 2 k × 5 seeds = 48,000 greedy walks | 50 × 24 × 2 × 5 = 12,000 warm runs, plus 12,000 cold runs |
| question | does a policy trained once answer changed queries correctly without retraining? | does starting from a trained policy beat re-solving, or learning from scratch at the same budget? |

**Warm-start exploration.** ε decays linearly from 0.2 to 0.05 over the first 80% of the 5,000 episodes, and is held at 0.05 after that. The cold control uses the pre-registered schedule shape (1.0 → 0.05 over 80%), compressed to 5,000 episodes.

These ε values and the 5,000 budget are **new engineering choices**, registered now and before any C4 run. They are *not* part of the original Q-learning pre-registration. All other hyperparameters are the pre-registered ones: α 0.1, γ 1, penalty −100, hop cap 20.

Replay and warm-start results are reported in separate tables and are never pooled.

## 4. Exact cost representation and the tie rule

Every walkable weight in the production table is a multiple of 0.1. This was checked at runtime: the values are {0.1, 0.3, 2.5, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5}. The runner re-asserts it.

- **Integer scale of 100.** At scale 10, a repeat step at k = 1.2 is 12w/10 per tenth, which is not an integer. At **scale 100** it is:
  - a first use costs 10n;
  - a repeat costs 12n at k = 1.2 and 20n at k = 2.0;
  - where n = 10w is the integer weight in tenths.

  The scale is checked per k: `k × 100 / 10` must be an integer.
- **The exact cost of a route** is recomputed from the route's edge sequence in these integers. This is done independently of each solver's float accumulator, and is cross-checked against `fractions.Fraction(str(w)) × Fraction(str(k))`.
- **Agreement** means that all exact solvers report the same feasibility and the same **integer** cost for their witness route. Witnesses may differ. Equal-cost witnesses are *co-optimal* and never a disagreement. The witness-route identity across solvers is still recorded, as `same_witness`, for information.
- **Census cross-check.** At k = 2, S1's cost must also equal the census `kK_cost`, which is stored rounded to 6 dp. The comparison is `|exact/100 − kK_cost| < 1e-6`.
- **Float tolerance inside solvers is unchanged.** It is the solvers' own frozen semantics: S1 and S2 compare exact floats, S3 uses EPS = 1e-12, S4 uses strict <. Distinct exact costs differ by at least 0.01. Accumulated float error over at most 20 additions is below 1e-12. So float ordering can only reorder equal-cost labels, and cannot change an optimum value.

## 5. A* admissibility and consistency: directed edges, multiple targets, hop cap

- **Directed edges.** d_s is computed on the **reverse** graph, so d_s(v) is the distance *from* v *to* T along edge direction. Only walkable edges (`ALLOWED`) are used, at the configuration's static weights.
- **Multiple targets.** This is a multi-source reverse Dijkstra seeded with every target at 0. d_s(t) = 0 for every t ∈ T.
- **Admissible.** Any completion from a label at v follows edges e₁…e_m. Its C_k cost is Σ c(eᵢ), with c(e) ∈ {w(e), k·w(e)} and k ≥ 1. That is at least Σ w(eᵢ), which is at least d_s(v).
- **Consistent.** For every walkable edge u → v and every category set, step(e) ≥ w(e) ≥ d_s(u) − d_s(v), by the triangle inequality of d_s. So f = g + h never decreases along a label path, and labels are popped in nondecreasing f.
- **Hop cap.** d_s ignores the cap. It is therefore a lower bound on the *capped* completion cost as well, since the capped feasible set is a subset of the uncapped one. Admissibility holds. Consistency is a per-edge property and does not involve hops.
- **Why the first goal label popped is optimal under Pareto (cost, hops) dominance.**
  1. A label pruned as dominated has a dominator at the same (node, category set) with g′ ≤ g and h′ ≤ hops.
  2. The dominator can complete every suffix the pruned label could, at ≤ cost, within the remaining hop budget.
  3. Its f is the same function of the same node, so the pruned label's best completion is never better than one still reachable.
  4. With a consistent h, the standard A* argument then holds label-for-label as in S1. h(t) = 0 at targets, so the first target label popped (hops > 0) has f = g = the optimum.
- **Heap key.** (f, counter), where `counter` is the monotone insertion counter, as in S1. This tie order is registered and deterministic.
- **The source is never a goal.** As in S1, a target is accepted only at hops > 0.
- **Tests** (`tests/test_benchmark_astar.py`):
  - h is admissible against the exact optimum, and consistent on every walkable edge of the frozen view;
  - S2 equals S1 on C0;
  - the r3 §6.3 hop-cap counterexample;
  - co-optimal routes;
  - multiple targets;
  - unreachable sources;
  - zero-target and empty-source inputs.

## 6. Timing, warm-up, repetitions, order and memory

- **Process and clock.** One process, `time.perf_counter_ns`. Correctness runs (C1) may use worker pools; **timing (C2) never does.**
- **Excluded from timing.** Building the perturbed graph (`F.perturb`), loading the view, and the weight table are built before each case's clock starts. They are identical for all solvers.
- **Warm-up.** The first 50 cases of the C2 order are run once by every solver, unrecorded.
- **Repetitions and order.** Each case gets **5 repetitions**. Within one repetition the five timed calls (S1, S2-query, S2-pre, S3, S4) run in an order shuffled by `random.Random(SEED_C2 + case_index * 7 + rep)`. Repetitions are the outer loop, so solvers interleave in time and drift in machine state falls on all of them.
- **Per-solver statistic.** Each solver's per-case time is the **median of its 5 repetitions**. Across cases the report gives median, p95 and mean.
- **Garbage collection.** `gc.collect()` runs once before each case. GC stays enabled during timed calls, as in normal use.
- **Memory.** Memory is measured in a **separate pass** over the first 1,000 C2 cases, one call each, using `tracemalloc` peak (reset per call). tracemalloc slows code, so no memory pass is ever timed and no timing pass is ever traced.
- **Q-learning memory.** For S5 the report gives the Q-table entry count and the tracemalloc peak of one training run per (principal, k), at seed 0.
- **Machine state.** The machine is the user's desktop, and other load cannot be fully excluded. The runner records platform, Python version, CPU count and wall clock start/end. Timings are reported as **this machine, this run**; no portability is claimed.

## 7. What a "win" means

All exact solvers must return equal costs. If they do not, the run halts (§10). Quality is therefore a tie by construction, and the comparison is about **resources**. Each of the following is ranked separately, and no combined score is formed:

| question | metric | rule |
|---|---|---|
| fastest | per-case median time over C2 | A beats B only if A's median **and** A's p95 are both lower by ≥ 5%. Otherwise "no measurable difference" |
| lowest tail | p95 over C2 | reported as measured; the same 5% threshold applies to "lower" |
| fewest states | mean and median of `popped_nonstale` (labels expanded) over C1 | exact counts; any difference is a difference |
| least memory | median tracemalloc peak over the memory pass | the same 5% threshold |

For S4, "states expanded" means layer states expanded. That is a different unit, and the table marks it so.

Q-learning (S5) is approximate and never "wins" on quality. It is assessed under rule 3 of the original design: "competitive" only if held-out gap ≤ 1% on ≥ 95% of C4-R cases **and** amortised per-query time below S1's median. Otherwise it is "dominated".

## 8. Q-learning represents the same objective, and where it does not

- **Reward.** The reward is −step, where step comes from `history_cost_fn(table, k)`: the same cost function S1 uses, with the same synthesised history from the category mask. The benchmark asserts this on every C3 run by checking that greedy-route cost equals the exact integer cost of that route.
- **Episode returns.** With γ = 1, a successful episode returns −C_k(route).
- **Failure.** Hop-cap expiry and dead ends (non-goal nodes with no walkable out-edge) receive the −100 failure value.
- **When return-maximising equals cost-minimising.** This holds **iff every feasible optimum costs less than 100.** Measured: the census maximum is 73.5 at k = 2, and C_k at 1.2 ≤ C_k at 2. The runner re-checks this per case and flags any case at ≥ 100 as `objective_mismatch`. Such cases would be reported separately; none is expected.
- **Representation limit, stated rather than hidden.** The Q-state is (node, category mask) **without hop count**. When the hop cap binds, the optimal action can depend on hops used, and a hop-free policy cannot represent it. C1 records, per case, whether the cap binds: S1 at H = 20 compared with S1 at H = 783 (the number of nodes, so effectively uncapped). S5's results are broken down by this flag.
- **Policy extraction and its failure modes.**
  - Policies are read off by the production `greedy_path` (visited actions only, cycle detection).
  - A greedy walk that cycles, dead-ends or exceeds 20 hops counts as a **failure** (success = 0, gap undefined), never as a high cost.
  - The gap is computed only on successes, and the success rate is always reported beside it.

## 9. Seeds and samples

| purpose | seed |
|---|---|
| C2 stratified sample | `SEED_C2 = 20261204` |
| C4 perturbation sample | `SEED_C4 = 20261205` |
| Q-learning | seeds 0, 1, 2, 3, 4 (pre-registered) |

**C2 strata.** A stratum is (entry, `stratum` within/across, R₁ > 0, on-route). Here `on-route` means the perturbed edge lies on that entry's static (k = 1) route on the unperturbed graph.

**C2 allocation.** 5,000 (configuration, entry) pairs, each run at both k (10,000 timed solves per solver):
1. Each non-empty stratum first gets min(size, 3).
2. The remainder is allocated proportionally to stratum size, by largest remainder, ties broken by stratum key order.
3. Pairs within a stratum are drawn by `random.Random(SEED_C2).sample` over the stratum's pairs in census order.

**C4.** `random.Random(SEED_C4).sample(range(17766), 200)`. C4-W uses the first 50 in that order.

## 10. Stop conditions

1. **Frozen-input digest mismatch:** do not start.
2. **Any exact-solver disagreement** on feasibility or integer cost, on any C0 or C1 case: halt the benchmark. Write the disagreement record. Publish **no** timing.
3. **Instrumented copy differs from its original** (route or cost) on any case: halt, as in 2.
4. **An invalid witness** from an exact solver (not walkable, more than 20 hops, does not end in T, or claimed cost ≠ exact cost of its edges): halt, as in 2.
5. **An S5 failure or `objective_mismatch`:** never halts. It is a result.
