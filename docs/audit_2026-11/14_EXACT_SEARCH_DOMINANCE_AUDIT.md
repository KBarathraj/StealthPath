# 14 — Exact-Search Dominance Audit (hop-limit soundness)

**Date:** 2026-11-27. **Mode:** read-only investigation. No source, test, manuscript,
dataset, hash, hypothesis, or Git history modified. **No experiments or benchmark runs.**
Findings rest on reading the actual code in this session (not the prior review's
descriptions) plus already-recorded numbers.

**Label legend (never conflated):** **PROVED** · **VERIFIED AGAINST IMPLEMENTATION** ·
**EMPIRICALLY REPRODUCED** · **NOT YET TESTED** · **ASSUMPTION** · **OPEN QUESTION**.

**Files inspected (read-only):** `stealthpath/planners/exact_history.py` (full),
`stealthpath/planners/weighted_astar.py` (`astar`), `stealthpath/planners/shortest_path.py`,
`stealthpath/risk.py` (`history_cost_fn`, `static_cost_fn`, `weight_of`),
`tests/test_exact_history.py`, `tools/run_h5_h6.py` (planner invocation + `max_hops`).

---

## 1. Executive verdict

**CONDITIONAL GO. The concern is correct: the dominance rule is unsound in general when the
hop cap binds.** `exact_history_search` keeps the **lowest cost per `(node, category_set)`
state and ignores hop count in the dominance relation**, while enforcing `max_hops`. A
cheaper arrival that uses *more* hops can evict a costlier arrival that uses *fewer* hops, and
the evicted (shorter) arrival may be the only one whose continuation fits the remaining hop
budget. **I give an explicit mathematical counterexample (§3).** So the search is **not**
guaranteed to return the minimum-cost route among routes of ≤ `max_hops` hops.

**However, two things sharply limit the blast radius, and both are established:**
- **PROVED:** when the hop cap is **never active during the search** (no state is ever pruned
  by the `hops ≥ max_hops` check), the algorithm is identical to uncapped augmented-state
  Dijkstra, which is exact. So the bug is a **cap-binding-only** defect.
- **VERIFIED context:** `max_hops = 20` everywhere it is invoked for the reported results
  (`tools/run_h5_h6.py:65`), while the documented optimal routes are **2, 4, and 9 hops**
  (prior audit, `findings.md`). With ≥ 11 hops of slack, the cap is **almost certainly
  non-binding** on these inputs — but I **cannot prove it is non-binding without running the
  search**, which the mission forbids. That single check is the recommended next step (§8).

**Net:** the implementation is **exact in the non-binding-cap regime (PROVED)**; the claim
"exact under its hop constraint" in the *general* sense is **false (PROVED by counterexample)**;
the **frozen-graph headline results are very probably unaffected but this is an OPEN QUESTION**
pending one non-binding-cap validation run. No existing number is shown to be wrong.

---

## 2. Exact implementation semantics (VERIFIED AGAINST IMPLEMENTATION)

From `exact_history.py:84–148`:

- **State representation (line 110):** `best: dict[(int node, frozenset categories), float]`.
  **Hop count is NOT part of the state key and NOT part of the dominance test.**
- **`best[]` key:** `(node, category_set)` only (line 110, 126, 141).
- **Dominance / discard (line 141):** a new arrival to `nxt` is recorded **iff**
  `new_total < best[nxt]`. An arrival with `new_total ≥ best[nxt]` is **discarded** — including
  a **strictly shorter** arrival that happens to cost the same or more.
- **Hop tracking (lines 119, 144):** `hops[state]` is written **only inside** the
  strict-cost-improvement branch, so it records the hop count **of the cheapest arrival seen so
  far**, overwritten whenever a strictly cheaper (possibly longer) arrival appears.
- **`max_hops` enforcement (line 130):** `if hops[state] >= max_hops: continue` — expansion is
  gated on **the cheapest arrival's hop count**, not on any per-arrival budget.
- **Can a discovered state be discarded?** Yes — a costlier arrival is never pushed; a stale
  heap entry is skipped at pop (line 126).
- **Can the search terminate before a more expensive but shorter arrival is considered?** Yes —
  the shorter arrival is discarded at push time (line 141) and never enters the heap, so it is
  never considered at all. Termination returns the first **popped** target state (line 128),
  i.e. the min-cost route **among the arrivals the search chose to keep**.
- **Any additional mechanism that makes the issue impossible?** **None found.** There is no
  per-hop-budget bookkeeping, no `(node, cats, hops)` keying, no Pareto label set, no
  re-push-on-shorter-arrival. The category-set abstraction is exact for *cost* (step cost
  depends only on `(cats, edge)` — `risk.py:1141–1148`, VERIFIED) but says nothing about hops.

**A\* for contrast (`weighted_astar.py`):** settles on **`node` alone** (`settled: set[int]`,
lines 117, 126–128) and **forbids revisiting a vertex** (`if nxt in npath: continue`, line 140)
→ simple paths only. A\* is only ever called with `static_cost_fn` (history-independent), where
node-level settling is exact; its own `max_hops` gate (line 130) has the same structural
property but, again, only bites if the cap binds. This is relevant to §4.6.

---

## 3. Formal dominance analysis and counterexample

### 3.1 The correct dominance relation (PROVED)

Two arrivals to the same augmented state `(node, cats)`: A = (cost `g_A`, hops `h_A`),
B = (cost `g_B`, hops `h_B`). Future step costs from `(node, cats)` depend only on `cats` and
the edges taken (VERIFIED §2), so any continuation `σ` has the **same cost** `c(σ)` and the
**same hop length** `|σ|` regardless of whether we arrived via A or B. A continuation `σ` is
**feasible** from an arrival with `h` hops iff `h + |σ| ≤ H` (`H = max_hops`).

**A safely dominates B (A can replace B with no loss of any reachable optimum) iff**
```
g_A ≤ g_B   AND   h_A ≤ h_B.                         (Pareto dominance)
```
*Proof.* If `g_A ≤ g_B` and `h_A ≤ h_B`, then for every continuation `σ` feasible from B
(`h_B + |σ| ≤ H`), `σ` is also feasible from A (`h_A + |σ| ≤ h_B + |σ| ≤ H`) and the completed
cost via A is `g_A + c(σ) ≤ g_B + c(σ)`. So A's completions weakly dominate B's and B is
redundant. Conversely, if `h_A > h_B`, take a continuation `σ` with `h_B + |σ| ≤ H < h_A + |σ|`:
it is feasible from B but **not** from A, so B is **not** redundant and A does not dominate it. ∎

**Corollary (the defect).** The implementation uses **cost-only** dominance (`g_A ≤ g_B`),
which is the correct relation **only when `h_A ≤ h_B` as well, or when the cap never binds**
(so feasibility is never lost). When `g_A < g_B` but `h_A > h_B`, the code discards B
**unsoundly**. **VERIFIED AGAINST IMPLEMENTATION** (line 141 tests cost only).

### 3.2 When cost-only dominance IS exact (PROVED)

**Proposition.** If no state is ever pruned by the `hops[state] ≥ max_hops` check during the
entire run (equivalently, `H = ∞`), cost-only dominance on `(node, cats)` yields the global
optimum over all walks. *Proof.* With the cap inactive, the algorithm is exactly Dijkstra over
the finite augmented graph with vertices `(node, cats)` and non-negative edge costs; category
sets are monotone non-decreasing so the augmented graph is finite (`|V|·2^{#cats}` states); the
standard Dijkstra optimality/termination argument applies, and the step-cost's dependence only
on `(cats, edge)` makes the dominance valid. ∎ Hence **the defect is confined to the
cap-binding regime.**

### 3.3 Minimal mathematical counterexample (PROVED; NOT a repository reproduction)

Cap `H = max_hops = 3`, multiplier `k = 1.2`. Categories `c1, c2, c3`; static weights as given.
Vertices `s, x, m, y, t`; `t` is the only target.

| edge | from→to | category | static weight `c0` |
|---|---|---|---|
| e1 | s→m | c1 | 10 |
| e2 | s→x | c1 | 1 |
| e3 | x→m | c1 | 1 |
| e4 | m→y | c2 | 1 |
| e5 | y→t | c3 | 1 |

Two arrivals at state `(m, {c1})`:
- **B** = `s —e1→ m`: cost `10`, hops `1`, `cats={c1}`.
- **A** = `s —e2→ x —e3→ m`: `e2` first c1 → `1`; `e3` repeats c1 → `1·k = 1.2`; cost
  `2.2`, hops `2`, `cats={c1}`.

Cost-only dominance keeps **A** (`2.2 < 10`), sets `best[(m,{c1})]=2.2`, `hops[(m,{c1})]=2`,
and **discards B**. Continuation to the target from `m` is `m —e4→ y —e5→ t`, length `2`.

- **Via A** (hops 2): expanding reaches `y` at hops `3`; at `y`, `hops ≥ 3 = H` → pruned
  (line 130), `e5` never taken. Target **not** reached.
- **Via B** (hops 1) *would* reach `t` at hops `3 = H` (feasible) with cost
  `e1+e4+e5 = 10+1+1 = 12` — **but B was discarded**, so this route is never explored.

**Result:** the search returns **`None`**, while a valid ≤3-hop route to `t` of cost **12**
exists (and is the capped optimum). The uncapped optimum is `s→x→m→y→t = 1+1.2+1+1 = 4.2` at
**4** hops, which exceeds `H=3`; under the cap the correct answer is **12**, and the
implementation returns nothing. **PROVED** the dominance rule is unsound under a binding cap.

**This is a mathematical counterexample only.** Per the hard constraints I did **not** build it
in the repository or run it. **EMPIRICALLY REPRODUCED: no** (not attempted, by instruction).

### 3.4 Role of each factor (as requested)
- **Future-edge-cost equivalence for the same `cats`:** holds (VERIFIED) — this is why *cost*
  dominance would be fine **without** a hop cap; it is exactly what makes the category-set
  abstraction exact for cost. It does **not** rescue feasibility under a cap.
- **Remaining hop budget:** the decisive factor — it differs between A and B and is **not** in
  the state, which is the whole defect.
- **Non-negative edge costs:** assumed and used (ASSUMPTION; `weight_of ≥` floor, A\* raises on
  negatives). Guarantees the uncapped augmented Dijkstra is correct; does not fix the cap issue.
- **Repeat multiplier `k`:** used only to make A cheaper-yet-longer plausibly (a cheaper longer
  prefix). Any `k ≥ 1` with the weights above works; the defect is independent of `k`.
- **Cycles / repeated vertices:** the exact search permits vertex revisits (no simple-path
  restriction, §2), which makes cheaper-longer arrivals easier to construct; the counterexample
  above is already acyclic, so cycles are **not required** for the defect.

---

## 4. Consequences for existing results (what is and is not affected)

1. **The 801,792-state figure — NOT AFFECTED. VERIFIED.** It is `state_space_size` =
   `|V|·2^{#cats}` = `783·2^10`, a property of the *state space*, independent of dominance or
   search behaviour (`test_the_gpo_expansion_view_doubles_the_state_space`). The bug concerns
   which arrivals are kept, not how many states exist.
2. **Frozen-graph headline routes (2/4/9 hops) — PROBABLY NOT AFFECTED; OPEN QUESTION.** The cap
   is `20` and the optima are ≤ `9` hops, so ≥ 11 hops of slack. The defect can only alter a
   result if the `hops ≥ 20` prune actually fires on a path relevant to the optimum (§3.2). With
   this slack that is highly unlikely, but **proving it requires a run** (e.g. re-search at a
   much larger cap and confirm identical routes/costs, or instrument whether the cap ever
   fires). **NOT YET TESTED here** (experiments forbidden). No number is shown wrong.
3. **H5 / H6 — PROBABLY NOT AFFECTED; OPEN QUESTION.** H5's perturbed `TYWIN` optimum is
   **shorter** (7 hops; `results/h5_h6.json`), increasing slack. The H6 affected-region bound is
   a **separate reverse-BFS** (`tools/run_h5_h6.py:194`), not `exact_history_search`, so it does
   not inherit this dominance rule; but the H5 exact optima (44.5 → 29.0) do come from the exact
   search and share the slack argument.
4. **Exactness of the endpoint searches — CONDITIONALLY VALID.** The endpoint certificate
   (file 13) needs each endpoint search to return the global optimum. That now has an explicit
   precondition: **the cap must be non-binding** at both `k=1` and `k=K` (PROVED sufficient,
   §3.2). File 13 already scoped exactness to "≤ `max_hops` routes (ASSUMPTION)"; this audit
   **sharpens** it: even that is only guaranteed when the cap does not bind. Under the slack
   above, the precondition almost certainly holds — OPEN pending §8.
5. **Endpoint invariance theorem applicability — UNCHANGED in theory, same precondition in
   practice.** The affine theorem (file 13 §4.2) is untouched; its *application* inherits the
   same "cap non-binding ⇒ endpoints are true optima" precondition.
6. **A\* vs exact-history comparison — NOT AFFECTED by this specific bug.** A\* runs on
   *static* cost where node-level settling is exact, and its optima are short; the comparison
   (does history change the route?) is valid provided the cap is non-binding for both, which is
   the same condition as everywhere else.

**Summary:** the only artifact *provably* unaffected is the state-space count (item 1). Items
2–5 are **very likely safe on strong structural grounds (large hop slack) but not proven safe
without one validation run.** Nothing here demonstrates any published StealthPath number is
wrong; it demonstrates the exactness *guarantee* is narrower than stated.

---

## 5. Conceptual correction options (no implementation performed)

| Option | Correctness | State-space / cost | Notes |
|---|---|---|---|
| **A. Put hops in the state** `(node, cats, hops)` | Exact under the cap (PROVED) | ×`(H+1)` blow-up → up to ~16.8M states for `H=20` | Simplest to reason about; heaviest memory |
| **B. Pareto labels `(cost, hops)` per `(node, cats)`** | Exact under the cap (PROVED — keep only non-dominated labels per §3.1) | Usually few labels/state; standard RCSP labelling | **Smallest rigorous fix** that keeps the cap semantics |
| **C. Remove the hop cap; run uncapped augmented Dijkstra** | Exact for "min cost over all walks" (PROVED §3.2); terminates (finite `|V|·2^{#cats}` states) | Same order as today (≤ 801,792 states) | Cleanest **if** the intended problem is unbounded-length min-cost; but it **changes the registered 20-hop episode semantics** and the RL comparison frame — a research decision, not just a code change |
| **D. Prove the cap is safe (validation, not a code change)** | Establishes current code is already exact **for these inputs** | one re-search at larger cap, or instrument cap-hits | Does not generalise, but may show no fix is needed for the paper's claims |

**Recommended smallest rigorous correction:** **D first, then B only if D fails.** Run the
non-binding-cap validation (§8). If the cap never binds on the documented pairs (expected), the
current results are exact as-is and **no code change is required for the paper** — document the
precondition. If the cap *can* bind (now or on a future graph / larger directory), adopt
**Option B (Pareto `(cost, hops)` labels)**, which restores exactness under the cap with minimal
state growth and without redefining the problem. Option C is attractive only if the project
decides the semantic target is unbounded-length min-cost — a separate research decision that
also touches the RL episode limit.

---

## 6. Consequences for the endpoint certificate (restated precisely)

- The certificate's soundness now carries an **explicit, provable precondition**: *the exact
  history search must run with the hop cap non-binding at both endpoints* (PROVED sufficient for
  exactness, §3.2). File 13's recommendation to "run the exact search at both endpoints with a
  k-independent tie-break" should be **extended** to "…and confirm the cap is non-binding (or use
  Pareto labels)."
- This does **not** weaken the affine theorem; it pins down the condition under which its inputs
  (the endpoint optima) are trustworthy.

---

## 7. Labelled findings index

- **PROVED:** correct dominance is Pareto `(cost, hops)` (§3.1); cost-only dominance is unsound
  under a binding cap (§3.3 counterexample); cost-only dominance is exact when the cap is
  non-binding (§3.2); Options A/B/C restore/retain exactness as described.
- **VERIFIED AGAINST IMPLEMENTATION:** state key is `(node, cats)`, cost-only discard,
  hop-count tracked only on strict cost improvement, `max_hops` gated on the cheapest arrival's
  hops, no salvaging mechanism (§2); 801,792 is a pure state-count (§4.1).
- **EMPIRICALLY REPRODUCED:** none (no runs, by instruction).
- **NOT YET TESTED / OPEN QUESTION:** whether the `hops ≥ 20` prune ever fires on the documented
  pairs (§4.2); therefore whether the frozen/H5/H6/endpoint optima are affected in practice
  (§4.2–4.5) — strong structural argument says no, proof needs one run.
- **ASSUMPTION:** non-negative edge costs (holds); `max_hops = 20` is the value used for all
  reported results (VERIFIED in `run_h5_h6.py`).

---

## 8. Recommended next step

**One read-only-of-results validation run (the only thing that closes the OPEN question):** for
each documented `(s, t)` pair on the frozen graph, re-run `exact_history_search` at a
substantially larger `max_hops` (e.g. 40) and confirm the returned route and cost are identical
to the `max_hops = 20` result; additionally/alternatively, confirm the `hops ≥ max_hops` branch
never fires during those searches. If identical / never-fires: the cap is non-binding and the
reported results are **exact as computed** — record the precondition in the paper and in
file 13. If any result changes: adopt Option B (Pareto labels) and re-verify. *(This is a
verification run on existing code; it is outside this audit's read-only remit and must be
user-approved — I did not run it.)*

## 9. Recommendation

**CONDITIONAL GO.** The suspected defect is **real and PROVED** in general: the search is **not
exact under an arbitrary binding hop cap**, so the blanket phrase "exact under its hop
constraint" must not be used. It **is PROVED exact whenever the cap is non-binding**, and the
documented StealthPath results run with a cap (20) far above the optimal route lengths (≤ 9),
so they are **very probably exact as computed** — but this is an **OPEN QUESTION** until the §8
validation runs. No existing StealthPath number is shown to be wrong by this audit. Proceed by
(1) running the §8 non-binding-cap check; (2) if it passes, documenting the precondition and
making no code change; (3) if it fails or to future-proof larger directories, switching to
Pareto `(cost, hops)` labels (Option B). The endpoint certificate (file 13) remains valid under
the same, now-explicit, non-binding-cap precondition.

---

### Completion report
- **New file created:** `docs/audit_2026-11/14_EXACT_SEARCH_DOMINANCE_AUDIT.md` (this file only).
- **Files inspected (read-only):** `exact_history.py`, `weighted_astar.py`, `shortest_path.py`,
  `risk.py`, `tests/test_exact_history.py`, `tools/run_h5_h6.py`.
- **Any existing file modified:** **NO** (no source, tests, manuscript, data, hashes,
  hypotheses, or Git history touched).
- **Experiments / benchmark runs:** **NO**.
- **Strongest result:** PROVED — cost-only `(node, cats)` dominance is unsound under a binding
  hop cap (explicit counterexample), and PROVED exact when the cap is non-binding.
- **Biggest open item:** whether the 20-hop cap ever binds on the documented pairs — almost
  certainly not (≥ 11 hops slack), but requires one validation run to close.
