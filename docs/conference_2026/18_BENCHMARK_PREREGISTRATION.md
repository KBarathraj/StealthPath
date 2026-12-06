# 18 — Same-objective solver benchmark: preregistration

| | |
|---|---|
| **Frozen** | 2026-12-04, before any benchmark workload (C0–C4) ran |
| **Status** | FROZEN |
| **Digest** | sha256 recorded in `option2_benchmark/PREREG_SHA256.txt`. Every runner step checks it and refuses to start on a mismatch |
| **Amendments** | dated, in a separate file `18A_…`. This file is never edited |

**Governing documents:**
- `mentor_review/ALGORITHM_BENCHMARK_DESIGN.md` (`a09fb94c…`), the design;
- `option2_benchmark/BENCHMARK_DESIGN_CLARIFICATION_v1.md` (`d2e0e5ea…`), which resolves the design's ambiguities.

Where they differ, the clarification governs. Where this file is more specific than either, this file governs.

## 0. Measurements made before freezing (disclosed)

These measurements informed feasibility only. None of them is a result.
1. **C0 timing probe.** S1, S3 and S4 each ran once on C0 (clarification §0). They agreed on all 48 cases. Medians: S1 0.58 ms, S3 3.75 ms, S4 40.8 ms.
2. **Census read.** All 426,384 pairs are feasible at k = 2, and the maximum optimum is 73.5.
3. **Static heuristic.** On the unperturbed view, d_s is finite on **70 of 783** nodes.
4. **Smoke test of the C1 job.** Configurations 0–2 (144 solves) produced no problems, at about 7 s per configuration in one process. The smoke-test output was discarded, and C1 re-runs those configurations.
5. **Unit tests.** `tests/test_benchmark_astar.py` passed, 54 tests.

## 1. Question

For C_k on the frozen GOADv2 graph:
- Which exact solver reaches the optimum with the least time, the least search effort and the least memory?
- Does a tabular Q-learning policy trained once answer held-out perturbed queries well, and cheaply enough to compete?

**Scope.** All conclusions are about this graph, this view and this weight table. Nothing here is about Active Directory in general.

## 2. Problem (fixed for every entrant)

| element | value |
|---|---|
| graph | `data/goad_graph.json`, sha256 `3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2` |
| view | `with_gpo_expansion()`; walkable set `F.ALLOWED` (`DEFAULT_TRAVERSAL_SET ∪ GPO_EXPANSION_EDGES`) |
| weights | `stealthpath/risk.py`, sha256 `be87516a3848be9ad781cc317f51d8cc676b5941230e8eabaa0881b1f3bfd06f`, through scenario `A0` of `robustness/scenarios_v1.json` (`44c02384…`), which equals production by Gate check |
| objective | C_k = Σ w(e), plus (k−1)·w(e) for every edge whose category has already appeared on the route |
| partition | P0 (production categories) |
| k | {1.2, 2.0} |
| hop cap | H = 20; a route has ≥ 1 hop and ends in any of the 8 `tier0_targets()` |
| sources | the 24 `User` principals of the census frame, resolved by Gate G to node ids |
| perturbations | the 17,766 single-edge retypes of the census, `F.perturb` |

All frozen-input digests in `tools/robustness/frame.py: FROZEN` are verified before every step.

## 3. Entrants and frozen implementations

| id | algorithm | implementation (sha256) | role |
|---|---|---|---|
| S1 | label-setting over (node, category set), Pareto (cost, hops) | `stealthpath/planners/exact_history.py` (`cfb82402…`); instrumented copy `tools/benchmark/instrumented.py` (`bd3f19a4…`) | exact |
| S2 | A* over the same state space, h = static reverse-Dijkstra distance | `tools/benchmark/astar_history.py` (`fd9e9bf3…`) | exact |
| S3 | FIFO label-correcting, Pareto | `tools/robustness/reference.py` (`4d9bea78…`); instrumented copy as above | exact |
| S4 | hop-layered DP, no cross-hop dominance | `tools/robustness/p1_probe.py: layered_reference` (`9cd7dc99…`); instrumented copy as above | exact |
| S5 | tabular Q-learning, pre-registered configuration | `stealthpath/planners/q_learning.py` (`4097abc5…`); warm-start transcription `tools/benchmark/warm_q.py` (`b26241e3…`) | approximate |
| B1 | unit-cost Dijkstra | `stealthpath/planners/shortest_path.py` (`81214580…`) | **objective baseline, not an entrant** |
| B2 | static-weight A* | `stealthpath/planners/weighted_astar.py` (`15f7fc0f…`) | **objective baseline, not an entrant** |

Supporting code:

| file | sha256 |
|---|---|
| `tools/benchmark/__init__.py` | `6cb1fe40…` |
| `cases.py` | `2c0ab322…` |
| `exact_cost.py` | `a83c8502…` |
| `run_benchmark.py` | `0bd2e97c…` |
| `summarize.py` | `6e43f8a9…` |
| `tests/test_benchmark_astar.py` | `1d8d2c8a…` |
| `tools/robustness/frame.py` | `3b62253a…` |
| `tools/robustness/scenarios.py` | `17bdbe49…` |

Full digests are listed in `option2_benchmark/CODE_SHA256SUMS.txt`, and each step's manifest re-records them.

**S5 configuration** (pre-registered in `findings.md`, used unchanged): α 0.1, γ 1.0, 50,000 episodes, ε 1.0 → 0.05 linear over 80%, failure penalty −100, hop cap 20, checkpoint every 1,000, convergence = 10 stable checkpoints, seeds 0–4.

**New for C4-W (engineering choices, registered here, not tuned):**
- `W_EPISODES = 5,000`.
- **Warm:** ε 0.2 → 0.05 over 80%, Q-table initialised from the C3 policy of the same (principal, k, seed).
- **Cold control:** ε 1.0 → 0.05 over 80%, empty Q-table.
- Both use the run's seed.

## 4. Ground truth and tie handling

- **Exact cost.** Exact costs are integers at SCALE = 100 (`exact_cost.py`). The runner asserts that every walkable weight is a multiple of 0.1 and that k·SCALE/10 is an integer, and cross-checks every cost against `fractions.Fraction`.
- **Ground truth.** For each case, the ground truth is the common integer cost of the S3 and S4 witnesses. S1 and S2 must equal it.
- **What counts as a disagreement:**
  - any difference in feasibility or integer cost among S1–S4;
  - an invalid witness (not contiguous from the source, not walkable, more than 20 hops, does not end in T, or empty);
  - a claimed cost differing from the exact cost by more than 1e-9;
  - at k = 2, S1 differing from the census `kK_cost` by more than 1e-6;
  - an instrumented copy of S1 or S3 returning a different route or cost from its original.
- **Witnesses.** Different witnesses at equal integer cost are **co-optimal**, not a disagreement. `same_witness_*` is recorded for information.
- **S4 identity.** S4's instrumented copy is checked against the original on C0 and on every C2 case. In C1, the original S4 is used as the referee.
- **Cap binding.** `cap_binds` is recorded per C1 case: S1's integer optimum at H = 20 against S1 at H = 783.

## 5. Case sets

| set | contents | solvers |
|---|---|---|
| C0 | unperturbed view × 24 × 2 k = 48 | S1–S4 (and instrumented copies), B1, B2 |
| C1 | 17,766 configurations × 24 × 2 k = **852,768** | S1, S1-instr, S2, S3, S3-instr, S4; S1 at H = 783 |
| C2 | 5,000 (configuration, entry) pairs × 2 k = 10,000 solves, drawn by `cases.c2_sample` (seed 20261204; strata, allocation and shuffle as in clarification §9) | timing: S1, S2-query, S2-pre, S3, S4; counts: S4-instr, B1, B2 |
| memory | the first 1,000 C2 cases | each timed call once under `tracemalloc` |
| C3 | unperturbed view × 24 × 2 k × seeds 0–4 = **240** training runs | S5 |
| C4-R | 200 configurations, `random.Random(20261205).sample(range(17766), 200)`, × 24 × 2 k × 5 seeds = **48,000** replays | S5 (C3 policies, no retraining) |
| C4-W | the first 50 of the C4 configurations × 24 × 2 × 5 = **12,000 warm + 12,000 cold** | S5 |

## 6. Metrics

**Search effort.** Labels `generated`, `popped`, `stale`, `expanded` and `kept`, plus `max_queue`. Definitions are in `instrumented.py`. For S1, S2 and S3 they cover C1. For S4 (layer states, a different unit) they cover C2.

**Time.** On C2, each per-case value is the median of 5 repetitions. For each solver the report gives the median, p95 and mean in ms.
- **S2 accounting:**

  | variant | per-solve time |
  |---|---|
  | `S2_query` | the A* search only |
  | `S2_amortised` | query + pre/48 |
  | `S2_cold` | query + pre |
- **Percentiles** are nearest-rank, with no interpolation.

**Memory.** tracemalloc peak in KiB, net of the traced baseline at call start. The report gives the median and p95.

**S5:**
- per run: success; gap = (exact cost − optimum)/optimum, computed on successes only; optimal (gap = 0); training time; convergence episode; Q-table size; traced peak (seed 0);
- per (principal, k): mean, SD and maximum gap over the seeds;
- per seed: the fraction of C4-R cases with gap ≤ 1%;
- **amortised per-query time:** `train_ns/200 + replay_ns + ctx_ns/48`. `ctx_ns` is the per-configuration action-table build;
- **S1 comparator:** S1 is timed on the identical C4 cases, as the median of 3 calls.

**Objective baselines B1 and B2.** Regret = exact C_k of the route − optimum, reported on C0 and C2, with the zero-regret fraction. **They are never ranked against the entrants.**

## 7. Timing methodology

- **Process and clock.** Single process for C2, memory and C3/C4. `time.perf_counter_ns`. GC is collected before each case and left enabled.
- **Warm-up.** 50 cases, not recorded.
- **Order.** Repetitions are the outer loop. The call order within a repetition is shuffled by `Random(20261204 + 7·idx + rep)`.
- **Excluded from timing.** Graph load, view and perturbation construction.
- **Sequencing.** C1 runs in a worker pool (20 workers) and is never timed. No other benchmark step runs concurrently with a timed step.
- **Portability.** None is claimed. Machine, Python and wall-clock times are recorded in each manifest.

## 8. Decision rules (frozen)

1. **Correctness.** Any disagreement in §4 on any C0 or C1 case halts the benchmark. The disagreement is published, and **no timing result is published.** The runner refuses C2, memory and C3/C4 unless `c1_summary.json` has `passed: true`.
2. **Faster.** A is faster than B only if A's median **and** p95 are both ≤ 95% of B's. Otherwise: "no measurable difference". *Fastest exact solver* = one that is faster than every other exact solver. If none is, the answer is "none". This is evaluated separately under amortised and cold S2 accounting.
3. **Lowest p95.** The exact solver with the minimum p95, reported together with whether that difference passes rule 2.
4. **Fewest states expanded.** Reported on `expanded` (C1 mean and median). Any difference counts, since these are exact counts.
5. **Least memory.** Median tracemalloc peak. The ≥ 5% threshold applies.
6. **A* helps after preprocessing** if and only if S2_amortised is faster than S1 under rule 2. Whether S2_cold is also faster is reported separately.
7. **Q-learning is competitive** if and only if:
   - its C4-R gap is ≤ 1% on ≥ 95% of C4-R cases, where failures count as > 1%; **and**
   - its median amortised per-query time is below S1's median on the same cases.

   Otherwise it is **dominated**.
8. **Q-learning generalises** (replay) if its C4-R gap is ≤ 1% on ≥ 95% of cases. The rate is reported per seed and per k.
9. **Warm-start helps** if warm beats cold at equal budget on the gap ≤ 1% fraction **by ≥ 5 percentage points**.
10. **No tuning after viewing results.** No hyperparameter or rule may be changed after any C2–C4 result is seen. Any change goes in an amendment, marked post hoc.

## 9. Registered expectations (each may fail; failures are reported as failures)

| # | expectation |
|---|---|
| E1 | All exact solvers agree on all 852,768 C1 cases |
| E2 | S2 expands ≤ S1 labels on every C1 case (`S2_expanded_le_S1_fraction` = 1.0) |
| E3 | S2_amortised is faster than S1. **No prediction** for cold |
| E4 | S1 is faster than S3, and S3 is faster than S4 |
| E5 | S5 replay does **not** generalise under rule 8. S5 is **dominated** under rule 7 |
| E6 | The hop cap binds on 0 C1 cases |

## 10. Stop conditions

1. A frozen-input or preregistration digest mismatch: do not start.
2. Rule 8.1 fires: halt.
3. A C2 S4 identity failure: halt before reporting C2.
4. An S5 failure, or an `objective_mismatch` (optimum ≥ 100): **never halts.** It is a result.
5. A machine interruption: the step is re-run into a new run directory (`run2`, …). Partial outputs are preserved and reported.

## 11. Reporting

- Outputs go to `results/conference_2026/benchmark/run1/`, with a manifest per step carrying output, code and input digests.
- Tables are generated by `summarize.py`; no number is typed by hand.
- Exact-solver tables and objective-baseline tables are kept separate.
- The report says "on this graph" wherever a result is stated.
- **Success definition for the benchmark:**
  - C0 and C1 pass rule 8.1;
  - every registered step completes, or its failure is reported;
  - every decision question in §8 receives an answer computed from the outputs.

  A neutral or negative result is a success.
