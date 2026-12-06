# A fair same-objective algorithm benchmark: proposed design

**Status: DESIGN ONLY. Nothing here has been run.** Execution needs explicit approval. Section 11 sets out the decision rules to freeze before any run.

## 1. The question the benchmark answers

> *For the history-dependent detection-cost objective on the frozen AD graph, which solver finds the optimal route most efficiently? How close does an approximate learned policy get, at what cost, and does it generalise to cases it was not trained on?*

Every algorithm below solves **the same problem**, which is fixed as follows:

| element | value |
|---|---|
| graph | `data/goad_graph.json`, sha `3c1bef97…`, `with_gpo_expansion()` view |
| cost | C_k from `stealthpath/risk.py` (production table, `be87516a…`), partition P0, k ∈ {1.2, 2.0} |
| constraint | hop cap H = 20; a route of at least 1 hop that ends in the 8 tier-0 targets |
| sources | the 24 route-bearing `User` principals, resolved by node index |
| ties | same rule for all: report the minimum cost; equal-cost witnesses count as co-optimal, never as a disagreement |
| ground truth | the optimum agreed by the exhaustive hop-layered DP (no cross-hop dominance) **and** the FIFO label-correcting reference |

## 2. Candidates, and whether each is genuinely distinct

| # | solver | exists? | exact? | distinct from #1? |
|---|---|---|---|---|
| S1 | label-setting (Dijkstra-style) over (node, category-set), with (cost, hops) Pareto dominance; this is production `exact_history_search` | yes | yes | — (the reference point) |
| S2 | **A\* over the augmented space**, with h(v) = static-cost distance from v to T (one reverse Dijkstra over static weights) | **no, to be written** | yes, if h is admissible and consistent (§3) | yes: goal-directed ordering, same state space |
| S3 | FIFO label-correcting with Pareto dominance (`tools/robustness/reference.py`) | yes | yes | yes: different queue discipline, termination and optimum selection. Already shown to agree with S1 (852,600 census solves plus Gate E) |
| S4 | hop-layered dynamic programme, no cross-hop dominance (`tools/robustness/p1_probe.layered_reference`) | yes | yes, by exhaustion | yes: a different state space (node, cats, h) |
| S5 | tabular Q-learning (`planners/q_learning.py`, pre-registered hyperparameters) | yes | **no** (approximate) | yes |
| B1 | unit-cost Dijkstra (`shortest_path.py`) | yes | optimal for **hops** | **different objective**; reported only as a baseline |
| B2 | static risk-weighted A* (`weighted_astar.py`) | yes | optimal for **static** cost | **different objective**; reported only as a baseline |

**B1 and B2 are not entrants.** They are scored only as *objective baselines*: the history cost C_k of the route each one returns, minus the optimum. That measures the price of planning against the wrong objective, which is a legitimate result. It is not a ranking of search algorithms, and the write-up must say so in exactly those terms.

**PPO and SARSA are excluded:**
- PPO's earlier result exists only in a log (see `ORIGINAL_VS_R4_COMPARISON.md`). It is not bit-reproducible and was already shown to be dominated.
- SARSA is the on-policy twin of S5 and adds no distinct question.

## 3. The A* heuristic: why it is admissible and consistent

Let d_s(v) be the minimum **static** cost from v to T. It is computed once, by a reverse Dijkstra over walkable edges, with no hop cap.

- **Admissible.** Every remaining step costs w(e) or k·w(e), and k ≥ 1. So any completion's C_k is at least its static cost, and that is at least d_s(v).
- **Consistent.** For an edge (u → v), step(e) ≥ w(e) ≥ d_s(u) − d_s(v). This holds for any category set, so f is nondecreasing along every label path.
- **Interaction with the hop cap.** With Pareto (cost, hops) labels, A* keeps the same dominance rule as S1. The heuristic changes only the order in which labels are popped, never which labels are kept. A tighter variant is d_s restricted to ≤ H − h hops; it is optional, and it must be measured separately because it costs more to precompute.
- **Pruning.** Nodes with d_s = ∞ cannot reach T and are dropped before the search starts. The precomputation time **is counted** in S2's runtime.

**Expectation, to be registered before the run:** S2 pops no more labels than S1, and returns the same optimal cost on every case. Whether it is also *faster* in wall time is open. The searches here touch about 70 states on average (r3 §6.4), so heuristic overhead may outweigh the savings. Reporting "A* is not faster on this graph" would be a legitimate outcome.

## 4. Case sets

| set | contents | size | used for |
|---|---|---|---|
| C0 | unperturbed graph × 24 principals × k ∈ {1.2, 2} | 48 solves per solver | headline table |
| C1 | **all** census perturbations × 24 principals × k ∈ {1.2, 2} | 852,768 solves per exact solver | correctness (cost agreement) and label counts |
| C2 | stratified timing sample of C1: seed fixed now; strata (entry, R₁ = 0 or > 0, on- or off-route, within- or across-modal) | 5,000 cases | wall time and memory, run single-process |
| C3 | Q-learning *training* set: unperturbed graph × 24 principals | 24 × 5 seeds | S5 training cost and convergence |
| C4 | Q-learning *held-out* set: 200 perturbations drawn from C1 (seed fixed now), × 24 principals | 4,800 cases | generalisation |

**Why C4.** The original 15/15 evaluated each policy on the case it was trained on. A learned policy is worth something only if it **amortises**: train once, then answer many queries more cheaply than solving each one. C4 tests that directly.
- **(a) Replay.** The base-trained policy is replayed without retraining. H5 already showed +53.45% on TYWIN under one added edge.
- **(b) Warm-start retraining.** Retrain from that policy on each held-out case, with a fixed episode budget.

## 5. Metrics

| metric | S1–S4 | S5 | B1 / B2 |
|---|---|---|---|
| optimal cost found; optimality gap | gap must be 0 | gap per seed | C_k regret of their route |
| route validity (walkable, ≤ H, ends in T) | ✓ | ✓ | ✓ |
| goal-reaching success rate | ✓ | ✓ (per seed) | ✓ |
| wall time per solve: median and p95, `time.perf_counter`, single process, 5 repeats | ✓ | inference time per query | ✓ |
| training time | — | wall time and episodes to convergence (pre-registered definition) | — |
| peak memory per solve | `tracemalloc` peak | Q-table entries and `tracemalloc` peak | ✓ |
| search effort | labels generated, popped and kept; maximum front size | episodes, environment steps | nodes expanded |
| variance across seeds | — (deterministic) | mean, SD and range over 5 seeds; fraction of seeds optimal | — |

## 6. Fairness controls

- Same machine and the same Python (3.13.11) for every timed run. Timing is single-process, with the worker count recorded. **Correctness** runs may be parallel; **timing** runs may not.
- Graph load, view construction and the weight table are prepared **once** and excluded from per-solve time for all solvers. Per-query precomputation (S2's reverse Dijkstra; S5's training) is **included** and reported as its own column.
- Instrumentation counters go into **transcribed copies** (as `tools/robustness/search_b.py` already does), so production code is not edited. A Gate-A-style check shows each instrumented copy returns byte-identical results to its uninstrumented original.
- Same tie rule, same ε for float comparisons (1e-9), and integer ×10 cost comparison where exact equality is claimed.
- Every solver is checked against the C1 ground truth before any timing number is reported. An exact solver that disagrees on even one case **halts** the benchmark, as Gate E does.

## 7. Is Q-learning justified here? Assessment

**As a planner for this problem: no.**
- The graph is deterministic and fully known.
- An exact solver returns the optimum in milliseconds.
- The reachable augmented space from any principal holds about 70 states (r3 §6.4).

RL is designed for unknown dynamics or for spaces too large to search. Neither applies.

**As an experimental arm: only for one narrow question.** Can a policy trained once answer many perturbed queries more cheaply, and to what gap, than re-solving each one? That is the amortisation question, and C4 tests it.

**Expected outcome, stated so it can fail.** Exact re-solving at about 5 ms per query beats training at 0.2–7 s per case, and replay without retraining degrades on cases the perturbation reaches. If S5 wins on held-out amortised cost at gap ≤ 1%, that is reported as a positive finding.

**Its honest role in a paper.** A negative control showing that learning adds nothing on a fully known, small augmented MDP. That is consistent with the 2026 RL-pentesting review's framing of RL as aimed at uncertain or large environments (see `RELATED_WORK_CANDIDATES.md`; that review is metadata-verified only, and its content has not been read).

## 8. Code required (all new files; nothing in `stealthpath/` or `risk.py` changes)

| file | purpose |
|---|---|
| `tools/benchmark/astar_history.py` | S2: A* over (node, cats) with Pareto labels and an instrumented counter |
| `tools/benchmark/instrumented.py` | transcribed copies of S1 and S3 with counters; Gate-A identity check against the originals |
| `tools/benchmark/run_benchmark.py` | builds C0–C4, runs solvers, writes `results/conference_2026/benchmark/<run>/` with provenance and digests |
| `tests/test_benchmark_astar.py` | heuristic admissibility and consistency on the frozen graph; S2 = S1 cost on C0 and on hand-built hop-cap cases (the r3 §6.3 counterexample) |
| `docs/conference_2026/18_BENCHMARK_PREREGISTRATION.md` | sets, metrics, expectations and decision rules, hashed before the first run |

## 9. Feasibility estimate

These figures are estimates from Tier 1's measured 3.6–6.5 ms per solve and this session's Q-learning timings.

| part | work | estimate |
|---|---|---|
| code, tests, preregistration | S2, instrumentation, runner | about 1 working day |
| C1 correctness, S1–S3 (12 workers) | about 2.6 M solves | about 30–60 min |
| C1 for S4 (heavier: up to about 165k states per solve under P1) | full census | several hours. Alternative: run S4 on C2 only, since it is already validated on 6,768 cases |
| C2 timing, single process | 5,000 × 5 solvers × 5 repeats | about 1–2 h |
| C3 Q-learning training | 24 × 5 seeds × 0.2–7 s | about 15 min |
| C4 replay | 4,800 cases × 5 seeds, greedy replay | minutes |
| C4 warm-start retrain | 4,800 × 5 seeds × about 3 s | about 20 h. **Cut to 50 perturbations (1,200 cases), about 5 h** |

## 10. Evidence this would produce

- One table where **every row optimises the same C_k**. It gives cost, gap, success, time, memory and labels per solver; the exact rows are verified identical on 852,768 solves.
- One separate, clearly labelled table of **objective baselines** (B1, B2): C_k regret of hop-optimal and static-optimal routes.
- One table on **learning vs solving**: S5 training cost, inference cost, held-out gap and seed variance, against S1's per-query cost.
- None of these is a result about Active Directory in general. All of them are about this graph.

## 11. Decision rules to freeze before running

1. An exact solver disagreeing with ground truth on any case → halt, and report it as a bug, not a ranking.
2. "Faster" requires a lower median **and** a lower p95 across C2. Otherwise report "no measurable difference".
3. S5 is "competitive" only if its held-out gap is ≤ 1% on ≥ 95% of C4 cases **and** its amortised per-query time is below S1's. Otherwise report it as dominated.
4. No hyperparameter of S5 may be tuned after viewing any C4 result.
