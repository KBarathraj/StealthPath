# Original IEEE draft vs r4: what each one compares

**Date:** 2026-12-03

**Sources read in full for this document:**
- `paper/stealthpath_ieee.tex` (the original draft; sha `1a7d4fbd…`, unchanged)
- `docs/conference_2026/paper_r4/main.tex` (sha `8e2f345d…`, unchanged since it was packaged)
- the r4 README, `VERIFICATION_MATRIX.md` and `INDEPENDENT_AUDIT.md`
- the r3 manuscript
- `docs/findings.md`, the Tier 2 and RL-comparison entries
- the planner sources in `stealthpath/planners/`
- `results/h5_h6.json`, `results/rl_comparison.{json,log}`
- the census and Tier 1 summaries

## 1. The four planners in the original draft

| | Dijkstra, unit cost | Risk-weighted A* | Exact history-aware search | Tabular Q-learning |
|---|---|---|---|---|
| source | `planners/shortest_path.py` | `planners/weighted_astar.py` | `planners/exact_history.py` | `planners/q_learning.py` |
| objective | number of hops | sum of static weights, Σ w(e) | history cost C_k = B + (k−1)R, with k = 1.2 | the same C_k, as negative reward |
| state | node | node | (node, set of categories used) | (node, set of categories used) |
| static or history objective | static (hop count) | static (weights) | **history** | **history** |
| algorithm | Dijkstra on unit costs | A*, heuristic = cheapest edge × BFS hop distance to the targets | label-setting search with (cost, hops) Pareto dominance and hop cap 20 | ε-greedy Q-learning: α 0.1, γ 1, 50,000 episodes, −100 penalty for a non-goal termination |
| guarantees an optimum? | yes, for hop count | yes, for static cost (admissible heuristic) | yes, for C_k under the hop cap | **no**; its quality is measured as a gap against the exact search |
| cases evaluated | 3 entry points | 3 entry points | 3 entry points | 3 entry points × 5 seeds = 15 runs |
| metrics | hops, static risk | hops, static risk | route, cost, hops, against the static route | optimality gap, convergence episode, success in the first 5,000 episodes |
| reported result | SAMWELL 2 hops / 4.10; SQL_SVC 4 / **20.00**; TYWIN 9 / 39.50 | 2 / 4.10; 4 / **15.10**; 9 / 39.50 | same route as the static optimum on 3/3 entries; TYWIN costs 44.50 | 15/15 runs optimal, +0.00% gap, converging at 11k–38k episodes |
| evidence | `tests/test_reported_figures.py` (plain vs weighted pinned at 20.0 vs 15.1) | same | `tests/test_exact_history*.py`; census | `results/h5_h6.json` (sha `ec090a95…`, working tree); `test_reported_figures` pins seed 0 |

The 11k–38k convergence range applies to the current artifact. The committed artifact gives 11k–37k. `findings.md` dated 2026-11-29 records that the difference comes from re-sourcing the `Owns` weight, not from the Python version.

### Were the four planners solving the same problem? No.

The four planners solve **three different objectives**:
1. Dijkstra minimises hops.
2. A* minimises static detection cost.
3. Exact search and Q-learning minimise the history-dependent cost.

So the draft's comparison table is not one algorithm benchmark. It is two different things placed side by side:

- **An objective comparison.** Hop-optimal, static-optimal and history-optimal routes are each the *correct* answer to a *different* question. Unit-cost Dijkstra "losing" on detection cost to A* (20.00 against 15.10 on SQL_SVC) says that a detection-blind objective picks a louder route. It says nothing about which search algorithm is better.
  - The draft's own A* docstring says as much: **"A* vs Dijkstra is a speed difference, not a quality difference."**
  - Its H2 section also concedes that H2 "could not have failed".
- **One genuine same-objective pair: exact search vs Q-learning.** These two do solve the same MDP, with the same cost, graph view and hop cap. Even here, the comparison has three limits:
  - **The case set is tiny.** There are 3 entry points, and from each one the reachable component is small. The Q-tables hold 11, about 1,090 and 84 entries (`findings.md`, Tier 2 entry).
  - **There is no train/test separation.** Each policy is trained on the entry point and graph it is then evaluated on. "15/15 at +0.00%" therefore means the learner recovered an answer the exact search had already computed, on its own training problem.
  - **There is no cost-of-computation comparison.** The draft reports convergence in episodes, not wall time against the exact solver. In this session's reproduction, training took 0.23 s to 6.8 s per run. The exact solver runs in milliseconds per solve (Tier 1 measured 3.6–6.5 ms per solve, including overheads). Q-learning never produced anything the exact search did not.

### Does the Q-learning 15/15 claim still reproduce? Yes, exactly.

All 15 runs were re-executed in this session from the current code, with output written to the scratchpad only; no repository artifact was written. The script was `scratchpad/repro_q.py`:

| entry | optimum | gap, seeds 0–4 | convergence episodes | seconds per run |
|---|---|---|---|---|
| SAMWELL | 4.10 | 0, 0, 0, 0, 0 | 12k, 11k, 12k, 12k, 12k | 0.23–0.26 |
| SQL_SVC | 15.10 | 0, 0, 0, 0, 0 | 37k, 38k, 37k, 37k, 36k | 1.5–6.8 |
| TYWIN | 44.50 | 0, 0, 0, 0, 0 | 22k, 27k, 24k, 25k, 23k | 3.1–3.3 |

These match `results/h5_h6.json` and `findings.md` (11k–38k). First-target episodes for TYWIN (9,033 / 4,206 / 1,735 / 946 / 6,410) also match the `findings.md` correction of 2026-09-06.

**Verdict.**
- **Reproducible: yes.**
- **Scientifically defensible as a convergence check of an approximate method against an exact optimum on 3 small cases: yes.**
- **Defensible as evidence that Q-learning is a better or competitive planner: no.** It never beats the exact search; it cannot, and `test_never_beats_the_exact_optimum` asserts that. It costs more compute, and it was tested only on its own training cases.

### The SARSA/PPO comparison (2026-10-13): there is an evidence gap

- **What `findings.md` and `CLAUDE.md` report:**
  - Q-learning: +0.00% on every case.
  - SARSA: +0.00% to +32.45% on SQL_SVC.
  - PPO: +32.45% on SQL_SVC and **0/2 runs reaching any route on TYWIN**, at about 160–450 s per seed.
- **What the files on disk hold.** `results/rl_comparison.log` (13 Oct) contains the PPO lines. `results/rl_comparison.json` (2 Nov) was **regenerated without PPO**: `"ppo_seeds": []`.
- **Consequence.** The PPO result survives only in a log file and in prose, and PPO is only seed-reproducible, not bit-reproducible. It should not be cited in a paper without a fresh, recorded run.

## 2. What r4 compares

| question | covered by r4? | where |
|---|---|---|
| A. different algorithms solving the **same** objective, compared on quality or speed | **no** | there is no algorithm benchmark |
| B. different **objectives**: static (k = 1) vs history-aware (k > 1) optimum on the same graph | **yes; this is the paper's subject** | census: 84 of 426,384 cases; k-grid; Tier 1 |
| C. correctness of the exact search through an independent reference | **yes** | FIFO label-correcting reference: 852,600 census solves, plus Gate E in every Tier 1 scenario; a hop-layered DP with no dominance (6,768 solves) |
| D. computational performance (runtime, memory, expansions) | **only incidentally** | wall time per configuration and memory from the P1 probe are reported as resource facts, never as a comparison between methods |

### Direct answers

1. **Does r4 establish which algorithm is better?** **No.** It does not try to. Every route in r4 comes from one exact method, and the second implementation is a check on that method, not a rival.
2. **Does it establish which cost objective selects a different route?** **Yes, and that is its whole result.** The history-aware objective picks a different optimum than the static objective in 84 of 426,384 single-edge cases. The count lies in [83, 91] depending on the anchor, and in 38–84 across the Tier 1 scenarios. The mechanism (ΔR < 0, R₁ > 0, statically moved route) held in all 498 switch instances in the non-stress scenarios.
3. **Is the FIFO reference a performance benchmark or a correctness check?** **A correctness check.** It shares the objective, graph and categories by design. It was run to falsify the production search's answers (0 disagreements), never timed against it.
4. **Is there evidence that history-aware search outperforms static weighted search?** **No, and the question mixes up two things.** They optimise different objectives, so each is optimal for its own. What r4 shows is narrower: under the history objective, the static route stays optimal in 99.98% of cases, and the screen R(P*) = 0 proves this in 70.7% of them.
5. **Can the original Q-learning results be included in r4?** **Only as a clearly labelled side note, and not as an algorithm comparison.**
   - They reproduce, and they were pre-registered.
   - They show that an approximate learner can recover the exact optimum on 3 small training cases.
   - They are on a different case set from r4's census: 3 entry points, unperturbed graph.
   - They have no train/test split and no compute comparison.
   - Placed in r4's results they would suggest a benchmark r4 does not contain. Including them **adds no evidence to r4's question.**
6. **What research question does the current evidence support?** "On a real AD identity graph, when does a history-dependent detection cost change the optimal route relative to static weighted planning, can that be certified cheaply, and how sensitive is the answer to the weight table and category partition?" That is r4's question, and it is an **objective-sensitivity** question, not an algorithm-ranking question.

## 3. Side-by-side summary

| dimension | original IEEE draft | r4 |
|---|---|---|
| headline | "History-dependent cost changes **no** route" (3 entries); concentration is the antecedent | 84 of 426,384 single-edge cases switch, [83, 91] over anchors, 38–84 across scenarios; the mechanism is path-level ΔR |
| unit of evidence | 3 entry points, 1 unperturbed graph, plus 2 hand-placed edges (H5/H6) | 17,766 perturbations × 24 principals = 426,384 cases, plus 9 scenarios |
| planners | 4, presented as a comparison | 1 exact method, plus independent references used as checks |
| RL | central to H3 (15/15) and H5 (+53.45%) | absent |
| explanation | graph-wide concentration (93.9% modal share) | path-level R(P) and ΔR. Concentration was judged not to explain the result, since the same graph re-routes statically 2,637 times |
| correctness | exact search, assumed correct | the dominance bug found and fixed (Pareto), certificate validated, 0 false-invariant across 3.8 M predictions |
| robustness | H4: direction of the SQL_SVC gap holds across 5 weight derivations | Tier 1: 9 preregistered scenarios, and the count is not invariant |
