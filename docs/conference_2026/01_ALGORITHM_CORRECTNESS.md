# 01 — Algorithm Correctness (Stage 1, conference track)

**Date:** 2026-11-29. Approval A (Pareto dominance on `(cost, hops)` plus
permanent regression tests).

**Attribution, stated plainly.** The production change itself was made by a
prior session on 2026-11-27 and is documented at
`docs/execution_2026-11/01_EXACT_SEARCH_CORRECTNESS.md`; it was already present
in the working tree when this session began. This session's contribution to
Stage 1 is therefore:

1. **independent verification** of the corrected search against the
   pre-correction implementation taken from `git show HEAD`, against a
   brute-force optimum, and on the frozen collection;
2. **a new permanent regression module** that closes a gap the prior work left
   open — whether the defect can fire under the project's *own* weight table
   rather than only under a hand-supplied cost function. It can, and it is now
   pinned.

Nothing was committed. `data/` is untouched.

---

## 1. The defect and the rule that replaces it

`exact_history_search` solves a least-cost route over the augmented state
`(node, category_set)` with a hop cap (`max_hops`, default 20). Before the
correction a relaxation was kept iff

    new_total < best[(node, category_set)]          # cost-only dominance

with the hop count stored alongside the cheapest arrival. A **cheaper but
longer** arrival therefore evicted a **costlier but shorter** one — and when the
cap binds, the evicted label may be the only one with enough hop budget left to
reach a target. The search then reports *no route* (or a worse one) where a
feasible optimum exists.

The corrected rule keeps, per augmented state, a **Pareto front of
`(cost, hops)` labels**:

    A dominates B  ⇔  cost_A ≤ cost_B  AND  hops_A ≤ hops_B

This is the standard weak-dominance rule of **resource-constrained shortest
path** labelling, with hops as the single consumed resource. It is **not a
contribution of this work** — see `06_RELATED_WORK_AND_CONTRIBUTION.md` §2 — it
is a correctness fix.

### Why Pareto on exactly these two coordinates is exact here

The step cost out of an augmented state depends only on that state's
`category_set`: `history_cost_fn` re-derives "already seen" from the set, and
`exact_history_search` feeds it a synthesised representative history
(`category_representatives`, `synth`). So **two arrivals at the same
`(node, category_set)` price every identical suffix identically.** The only other
thing a label carries that can affect feasibility is its hop count, which is
compared against a single scalar cap. Cost and hops are therefore a complete
dominance pair, and retaining the Pareto front retains exactly the labels that
can lead to an optimum. Where the cap never binds the rule collapses to the
uncapped augmented Dijkstra, so non-binding instances are unchanged **by
construction** — which is why no reported route moves (§3).

Implementation detail checked in the source this session: the min-heap carries
`(cost, counter, node, cats, hops)`; the staleness test is membership of
`(cost, hops)` in the state's current front, so a label dropped by a later
dominating label is skipped when popped; back-pointers are keyed
`(node, cats, hops)` because one state can sit on the front at several hop
counts; and `counter` is an insertion counter, giving a **`k`-independent**
deterministic tie-break.

---

## 2. New regression module (this session)

`tests/test_exact_history_hop_cap_real_weights.py` — **7 tests, all passing.**

The existing module `tests/test_exact_history_hop_cap.py` (prior session, 16
cases) proves cost-only dominance unsound using a **hand-supplied per-edge cost
function**. That is sufficient to condemn the rule, but a reviewer can ask
whether the instance is reachable under `risk.PROVISIONAL_WEIGHTS` and
`risk.history_cost_fn`, where an edge's price is fixed by its relationship type.

**It is.** Built only from real relationship types and the real weight table, at
`k = 1.2`:

| Arrival at `(m, {acl_abuse, credential_access})` | Route | Cost | Hops |
|---|---|---|---|
| **B** — costly, short | `s –AddKeyCredentialLink(5.5)→ u –HasSIDHistory(0.3)→ m` | **5.80** | **2** |
| **A** — cheap, long | `s –HasSIDHistory(0.3)→ v –GenericAll(4.0)→ w –HasSIDHistory(0.3·1.2 = 0.36)→ m` | **4.66** | **3** |

The only exit from `m` is `DCSync` (1 hop). Under `max_hops = 3` only **B** can
finish.

| Search rule | `max_hops = 3` result |
|---|---|
| cost-only dominance (pre-correction) | **`None` — no route reported** |
| Pareto `(cost, hops)` (corrected) | **12.30**, 3 hops, `AddKeyCredentialLink, HasSIDHistory, DCSync` |

The reported cost re-prices to 12.30 under `risk_properties.route_cost`, i.e. the
model itself agrees. The repeat penalty is load-bearing: A's third edge is a
*second* `credential_access` step, which is exactly what the history model
charges `k` for. The instance is specific to this cost model, not a generic
shortest-path artefact.

The module also pins the two boundaries that matter:
- at `max_hops ∈ {4, 5, 20}` the cap stops binding, the cheap-long arrival wins
  at **11.16**, and **both rules agree** — the correction is a no-op precisely
  where the cap does not bind;
- at `max_hops = 2` the corrected search still returns `None`, so it has not
  been made permissive about the cap.

**Inventory:** `tools/snapshot_tests.py` re-run; `tests/test_inventory.json`
total **316 → 321**, and the diff is **exactly** the five new test-function
names — nothing removed, nothing renamed. (That file was already dirty before
this session; the delta attributable here is only those five entries.)

---

## 3. Independent verification performed this session

A verification script loaded the **pre-correction implementation straight from
`git show HEAD:stealthpath/planners/exact_history.py`** and ran it side by side
with the working tree's corrected search.

### 3a. Documented routes — unchanged, before vs after

Frozen graph `3c1bef97…`, `with_gpo_expansion()`,
`allowed = DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES`, `history_cost_fn`
(`k = 1.2`), `max_hops = 20`, targets `tier0_targets()`:

| Entry | HEAD (cost-only) | Working tree (Pareto) | Same route? | Re-scored | B / R |
|---|---|---|---|---|---|
| `SAMWELL.TARLY@NORTH` | 4.10 / 2 hops | **4.10 / 2** | yes | 4.10 | 4.10 / 0.00 |
| `SQL_SVC@NORTH` | 15.10 / 4 hops | **15.10 / 4** | yes | 15.10 | 15.10 / 0.00 |
| `TYWIN.LANNISTER@SEVENKINGDOMS` | 44.50 / 9 hops | **44.50 / 9** | yes | 44.50 | 39.50 / 25.00 |

**No reported route, cost, hop count or re-scored cost changed.**

### 3b. The cap does not bind on the documented cases

`max_hops = 20` and `max_hops = 1000` return identical `(edges, cost)` for all
three entries. `cap_prunes = 0` in the prior session's phrasing is therefore
**independently confirmed**: the correction cannot have moved these results.

### 3c. Determinism

Five repeated solves per entry produced **one** distinct `(edges, cost)` each.

### 3d. Agreement with the pre-correction search on random graphs

`synthetic.random_ad` seeds `{0,1,2,3,5,7,11,17,42,99}` × caps `{3,4,5,6,8,20}`
× `k ∈ {1.0, 1.2, 2.0}` — **180 instances**: the two implementations differed on
**0**. Every corrected route re-scored to its reported cost, and the corrected
cost was never worse than HEAD's.

### 3e. Brute-force optimality under a binding cap

Small generated graphs (`random_ad(8, 3, 3)`, seeds 0–29) × caps `{2,3,4}` ×
`k ∈ {1.0, 2.0}` — **180 instances** solved by exhaustive depth-limited
enumeration of walks under the same cost model:

| Searcher | Instances wrong |
|---|---|
| HEAD (cost-only dominance) | **0 / 180** |
| Working tree (Pareto dominance) | **0 / 180** |

**This is an honest negative and it must be reported as one.** On randomly
generated instances of these graph families the defect **never fired**. It is
real — §2 exhibits it under the project's own weights, and the prior session's
module exhibits it under a custom cost — but it requires a specific
configuration (two arrivals at one augmented state ordered oppositely in cost
and hops, with the cap falling between them) that random generation did not
produce in 360 tried instances. The correct conclusion is: **the correction
removes a latent unsoundness, not an observed error in any reported result.**
Claiming it fixed the project's numbers would be false; the numbers are
identical.

### 3f. Test-suite state

| Scope | Result |
|---|---|
| `tests/test_exact_history_hop_cap.py` + `tests/test_invariance_certificate.py` | 48 passed |
| `tests/test_exact_history_hop_cap_real_weights.py` (new) | 7 passed |
| **Full suite, after the new module and inventory regeneration** | **415 passed, 2 skipped** |

(408 passed before this session's additions; +7 is exactly the new module. The 2
skips are pre-existing optional-dependency guards.)

---

## 4. Scope and limitations

- **PROVED:** the Pareto `(cost, hops)` rule is exact for the hop-capped
  history-aware problem, because the suffix cost depends only on the augmented
  state's category set and feasibility depends only on the hop count.
- **VERIFIED COMPUTATIONALLY:** every documented route is unchanged; the cap is
  non-binding there; determinism holds; the corrected search matches a
  brute-force optimum on 180 capped instances and the pre-correction search on
  180 more.
- **NOT a contribution.** Standard RCSP dominance. It appears in the manuscript
  under correctness/implementation, never as a result.
- **The defect is unobserved in practice on this graph family.** Reported as
  such in §3e rather than dressed up.
- The independent reference in the prior session's module shares the
  *problem-definition* helpers (`category_representatives`, `category_of`, the
  cost function) by necessity; the **search algorithm** is independent (FIFO
  label-correcting vs heap label-setting). This session's brute-force check in
  §3e shares nothing but the weight lookup and the category map, so it is a
  stronger independence argument for small instances.
- Files this session added or changed for Stage 1:
  `tests/test_exact_history_hop_cap_real_weights.py` (new),
  `tests/test_inventory.json` (regenerated, +5 names). No production source was
  edited by this session.
