# Gates B, C, D, E, F: Results

**Date:** 2026-12-01
**Decision: all five PASSED, on their complete coded criteria.** Gates G, A0 and A had already passed, and their outputs are unchanged (§7).

**Scope:**
- Every run used the production table (A0).
- Partitions were P0, plus P1 at k = 1 only, for Gate B.
- No scenario outcome was computed.

Runner: `python -m tools.robustness.gates {B,C,D,E,F}`. Each gate writes `results/conference_2026/robustness/gate_<X>/summary.json`, with its criteria, tallies, input digests, code digests, environment and wall time.

| gate | result | wall time | summary SHA-256 |
|---|---|---:|---|
| B | PASSED | 201 s | `97cbb9e1…` |
| C | PASSED | 10 s | `bc1e3ae5…` |
| D | PASSED | 0.2 s | `55093b25…` |
| E | PASSED | 3,167 s | `4ad7a3d0…` |
| F | PASSED | 22 s | `eabbb9b7…` |

All runs used 12 workers, except F, which used 3 on purpose (§5).

---

## B: Static-objective invariance at k = 1

For every pair, `search_b` was run at **k = 1** under **P0** and under **P1**. Each run was compared with:

- the census `k1_cost` (6 dp, tolerance 1e-9);
- the exact DP optimum `C*₁` from the A0 run (tolerance 1e-9);
- the ×10 integer check required by 17C §9.

| | P0 | P1 |
|---|---:|---:|
| pairs | 426,384 | 426,384 |
| infeasible | 0 | 0 |
| cost differences | **0** | **0** |
| returned route differs from the anchor (recorded co-optimal tie, not a failure) | 0 | 0 |

**What this shows:** P1 changes no k = 1 cost, so a P1 scenario's anchor and k = 1 costs are the census's. That holds by construction and is now measured.

**What it is not:** a P1 outcome. Nothing at k > 1 was computed under P1.

Output: `gate_B/k1_routes.csv.gz` (`9d784ac3…`).

## C: Cost reconstruction (explicit report)

Two independent checks were run over the A0 and P0 outputs.

1. **The in-run residual.** This is `|B + (k−1)R − cost|` over every route each harness returned: k = 1 plus the five grid points, so 2,558,304 routes per harness. The decomposition is the harness's own: `certificate.decompose` for A0, `decompose_b` for P0.
2. **A re-check from the recorded type sequences** using the reference's `decompose_types`, which does not use edge indices. It recomputes B₁, R₁, B_K, R_K, `k1_cost` and `kK_cost`, and compares them with the stored values.

| | A0 | P0 |
|---|---:|---:|
| rows | 426,384 | 426,384 |
| routes checked in run | 2,558,304 | 2,558,304 |
| in-run violations (> 1e-9) | **0** (max 1.42e-14) | **0** (max 1.42e-14) |
| sequence re-check violations (> 1e-6, stored values are 6 dp) | **0** (max 7.1e-15) | **0** (max 7.1e-15) |

## D: Category coverage and `TrustedBy`

| criterion | result |
|---|---|
| `ALLOWED` has 30 types; `TrustedBy ∉ ALLOWED`; `TrustedBy ∉ EDGE_CATEGORIES` | yes |
| P0 and P1 `cat_of` total over exactly the 30 allowed types | yes |
| both raise on every non-allowed type in the weight table ∪ `EDGE_CATEGORIES` | yes |
| `TrustedBy` lookup raises the explicit "has no category" error, in both partitions | yes |
| no category invented: P0 uses only production categories; P1 adds exactly the three protocol groups | yes |
| `TrustedBy` held at production in A0, A2a, A2b and A3 | yes (1.0) |
| A1a and A4a carry the frozen file's values with the `hypothetical_unsourced_scenario` label | yes (2.08, 4.0) |
| joint cells J1, J2a, J2b and J3 constructible without categorising `TrustedBy` (tables and partitions built, **not run**) | yes |
| production table unchanged | yes |
| `TrustedBy` weight 999 vs 1 in a test-only table: identical routes and costs, 24 principals × k ∈ {1, 2} | yes, 48 / 48 |

**Disclosure about the inertness check.** The frozen graph contains **0 `TrustedBy` edges**, both in the raw file and in the expansion view. So the 48-solve test passes trivially on this graph. The protection that actually matters is structural:

- `TrustedBy ∉ ALLOWED`, which is asserted at every table build;
- every `cat_of` raises on it.

Either guard prevents its weight from ever being read, on this graph or any other.

The quoted rule and the interpretation are in `TRUSTEDBY_INTERPRETATION.md`.

## E: Independent reference

### Design (`tools/robustness/reference.py`)

**Independent of both searches:**
- **Queue:** a FIFO deque, with no priority queue and no insertion counter. Labels are not settled in cost order, and an improved label is re-expanded.
- **Termination and selection:** the search runs to queue exhaustion, then a final sweep over all target labels picks the optimum. Equal-cost ties go to fewer hops, then to the lowest label id.
- **Step cost:** computed directly from the label's category set. It does not call `history_cost_fn` or `partition_cost_fn`, and it builds no synthesised history.
- **Labels:** immutable label ids in an append-only list.
- **Decomposition:** `decompose_types` works on type sequences.
- **Imports:** a test asserts that the module imports neither search, nor `history_cost_fn`, nor `heapq`.

**Intentionally shared:**
- the graph parser and expansion view;
- `weight_of` and the scenario table;
- `cat_of`;
- the frozen cost semantics: first use of a category costs w, every later use costs w·k;
- Pareto (cost, hops) dominance and the hop cap of 20. These define the hop-capped problem itself.

### How the comparisons are made

| aspect | method |
|---|---|
| feasibility | the reference must find a route at every k in {1, 1.2, 1.5, 2, 3, 5} for every pair |
| minimum hops | the fewest hops over all target labels kept. A minimum-hop label is never dominated, so this is exact and independent of k. It must be identical across all six k values. |
| optimality and cost | the reference optimum at k = 1 and k = 2 must equal the harness and census `k1_cost` / `kK_cost` (within 1e-6; stored values are 6 dp). The reference's own witness must satisfy `B + (k−1)R = cost` (within 1e-9). |
| the harness's routes | the harness's k = 1 and k = 2 type sequences are priced by the reference's decomposition. Each must equal the reference optimum: the harness route must be optimal under an independent implementation. |
| classification | at every grid k, the reference decides `optimum_k < B₁ + (k−1)R₁ − 1e-9`, with the anchor taken from the production route and priced by the reference. This must equal the row's `genuine_switch` / `switch_at_k`. |
| route identity and ties | if the reference's witness sequence differs from the harness's, but the harness route prices to the same optimum, the pair is recorded as a **co-optimal tie**, not a failure. Any cost difference is a failure. |
| A0 vs P0 | for every pair, the two harness outputs must agree on route sequences, B₁, R₁, costs and every classification column |

### Results

| v1 §8 Gate E item | result |
|---|---|
| (i) Gate C | passed (see C above) |
| (ii) feasibility and minimum hops identical across the full grid, **all 426,384 pairs** (2,558,304 reference solves) | **0 differences** |
| (iii) pairs whose `genuine_switch`, `route_change` or `certified` differs from the census | **0** (computed, not assumed), so this mandated re-solve set is empty for the control |
| (iii, extended) every pair re-solved by the reference, checked as above | **0 disagreeing pairs of 426,384** |
| (iv) positive control: reference detects every genuine switch | **84 / 84**; 0 missed, 0 extra |
| (v) interior sample: census cell design, seed 20261129, 3 per cell, k ∈ {1.25, 1.5, 1.75}; anchor re-priced vs reference optimum | 279 pairs, 99 cells, 837 solves (102,752 scanned): **0 certificate violations** |
| reference self-decomposition | 0 violations |
| co-optimal ties (reference witness ≠ harness route, equal cost) | 17,604 pairs. They are the same pairs at k = 1 and k = 2 (408,780 identical at both). **None of them is among the 84 switches.** |

The interior sample has the same size as r3's interior pass (279 pairs, 837 solves). The cell design and seed are the same.

Outputs:
- `gate_E/reference_pairs.csv.gz` (`c58faf74…`)
- `gate_E/interior_sample.jsonl.gz` (`ebd50b7b…`)

## F: Determinism

The first 100 configurations (2,400 rows) were re-run in a **fresh process** for each harness. The re-run deliberately used **3 workers and chunk 7**, against the original's 12 workers and chunk 10, so that any dependence on the parallel schedule would show.

| | rows compared | byte-identical to the original A0/P0 rows |
|---|---:|---|
| Study A (A0) | 2,400 | **yes**, 0 differing lines |
| Study B (P0) | 2,400 | **yes**, 0 differing lines |

The comparison covers every column. That includes the anchor and k = K route sequences, `entry_node_id`, all seven tie fields and the Gate C residual floats.

---

## 6. Tests

- **Targeted:** `tests/test_robustness_harness.py`, 31 tests, all pass. That is the 27 from before plus 4 for the reference:
  - it imports neither search;
  - it agrees with the production search on cost at k ∈ {1, 1.5, 2, 5};
  - it detects config 7000's switch;
  - it gets minimum hops and infeasibility right on a hand-built graph.
- **Full suite:** **500 passed, 2 skipped, 0 failed** (`post_pytest_BF.txt`).
- `tests/test_inventory.json` was regenerated by `tools/snapshot_tests.py`. The diff is exactly the 4 new tests (374 → 378), and nothing was removed.

## 7. Integrity

| item | state |
|---|---|
| 11 frozen inputs (`frame.FROZEN`) | verified unchanged inside every gate and again after the suite |
| r1 / r2 / r3 | `6ed6ecaa…` / `b78660bb…` / `117a92b9…`, unchanged |
| G, A0, A outputs | `gate_g.json` `514e557f…`, A0 pairs `7b20ca41…` and summary `691c7b90…`, P0 pairs `1e470fde…` and summary `9f531d5d…`, unchanged. Every gate asserts the control rows' digests before it reads them. |
| production table | unchanged |
| git | HEAD `ae96b84f…`. Tracked-modified set identical to session start. Nothing staged, committed or pushed. New untracked: `tools/robustness/`, `tests/test_robustness_harness.py`, plus the results and docs folders. |

## 8. Deviations and notes

1. **`TrustedBy`.** The provisional interpretation is applied as accepted. The evidence is in `TRUSTEDBY_INTERPRETATION.md`, including the one residual ambiguity in v1 §4's placement.
2. **Gate E (iii) is empty for a control by design.** I extended it to every pair rather than report a vacuous pass.
3. **Gate E (ii)** was run on all pairs across the full grid. The protocol requires this, and it was not cut down to a sample.
4. **Gate D's inertness test is trivially true on this graph**, which has no `TrustedBy` edges. The structural guards are what carry the claim.
5. **Gate B under P1** is a k = 1 computation, so it is partition-independent by theorem. No P1 quantity at k > 1 exists anywhere in these outputs.
6. **Not instrumented:** peak memory per worker. Measure it on a short P1 run, before P1's full execution, once execution is authorised.

## 9. Readiness

All eight gates have passed for the controls: G, A0, A, B, C, D, E and F.

**The harness and reference are ready for Tier 1 execution**, subject to your review. When each scenario runs, it re-applies G, B, C, D, E and F to itself, as v1 §8 requires. The runner currently **refuses** every non-control scenario; lifting that refusal is the step that awaits authorisation.
