# 02 — Affine Optimality-Invariance Certificate (Stage 2, conference track)

**Date:** 2026-11-29.

**Attribution.** `stealthpath/analysis/certificate.py` and
`tests/test_invariance_certificate.py` were written by a prior session
(2026-11-27, `docs/execution_2026-11/02_AFFINE_CERTIFICATE.md`) and were already
in the working tree. This session **verified the decomposition against the
implementation independently**, **extended the empirical breadth from 3 entries
to all 24 route-bearing entries**, and **added the missing live test of the
certificate's own honesty boundary** (cost-invariance vs route identity).
Nothing was committed; no production source was edited.

---

## 1. The decomposition, traced through the source (not assumed)

`risk.history_cost_fn(table, k)` was read in full this session. Its body is:

```python
base = weight_of(edge.rel_type, table)
seen = {category_of(graph.edges[i].rel_type) for i in path_so_far}
return base * k if category_of(edge.rel_type) in seen else base
```

Three things were checked rather than inferred:

1. **There is no ceiling clamp on the repeat step.** `WEIGHT_CEILING` appears at
   `risk.py:57` (export list), `:65` (definition), `:1071` (a docstring) and
   `:1095` — inside `max_repeat_step`, which serves the P15 property check. It is
   **not** referenced in the cost body. So a repeat step is exactly `base * k`,
   unbounded.
2. **"Repeat" is decided by category-set membership**, the same rule the
   certificate's `repeat_mass` uses, so B and R reconstruct the model's own cost
   rather than an approximation of it.
3. **The feasible set does not depend on `k`.** `exact_history_search` takes
   `allowed_rel_types` and `max_hops` as separate arguments; `k` enters only
   through the cost function. `k` rescales costs; it never gates an edge, a node
   or the hop cap.

Therefore, for an ordered route `P`:

    C_k(P) = Σ_first base + k · Σ_repeat base = B(P) + (k − 1)·R(P)

with `B(P) = Σ_all base = C_1(P)` and `R(P) = Σ_repeat base`. **Exactly affine in
k**, over a `k`-independent feasible set.

Consequences used later:
- pairwise, `ΔC(k) = ΔB + (k − 1)·ΔR`, monotone in `k`;
- the crossover, when `ΔR ≠ 0`, is `k* = 1 − ΔB/ΔR`;
- `R(P) = 0 ⇒ C_k(P)` is **constant in k** — such a route's cost is literally
  `k`-invariant, which is why two of the three documented entries are
  insensitive to `k` by construction rather than by luck.

### The endpoint theorem

> If a route `P*` is globally cost-optimal at `k = k_lo` **and** at `k = k_hi`,
> then `P*` is cost-optimal for every `k ∈ [k_lo, k_hi]`.

Proof sketch: each feasible route's cost is affine in `k`; the pointwise minimum
of finitely many affine functions is concave; a concave function that touches a
particular affine function at both ends of a closed interval coincides with it
throughout. **PROVED**, and standard — see
`06_RELATED_WORK_AND_CONTRIBUTION.md` §1: this is an *instantiation* of
parametric shortest path with edge costs affine in a scalar parameter, not a new
theorem. The term used throughout is **optimality-invariance certificate**.

---

## 2. What the certificate establishes, and what it does not

`certify_invariance(graph, sources, targets, k_lo, k_hi, …)` solves the **same**
`exact_history_search` at both endpoints (identical `allowed` set, identical
`max_hops`, the same `k`-independent tie-break), takes `P*` = the `k_lo`
optimum, computes `(B, R)`, and certifies iff `B + (k_hi − 1)R` equals the
`k_hi` optimum's cost.

It **certifies**: cost-optimality of one route across the closed interval, from
**two** exact solves instead of an `M`-point grid of them.

It **does not**:
- assert `P*` is the *unique* optimum — ties can appear at an endpoint, reported
  separately as `route_identity_stable`;
- assert any particular solver returns `P*` at every interior `k` (that needs a
  `k`-independent tie-break as well, which this search has);
- avoid adaptive search — each endpoint is a full exact search over an augmented
  state space of up to 801,792 states. The saving is `M → 2` solves plus a
  *proof* over the continuum instead of grid evidence.

All five of these are emitted in every `CertificateResult.assumptions`, so a
consumer of the result cannot read it without them.

---

## 3. Verification performed this session

### 3a. Affine reconstruction — independent of the module

B and R were recomputed from scratch (weight lookup + category map only, no
certificate code) for the route the exact search returns, on **all 24
route-bearing User entries × k ∈ {1, 1.2, 1.5, 2, 5, 10, 50}**:

| Check | Result |
|---|---|
| `decompose` vs independent (B, R) | **0 mismatches** (24 entries) |
| `cost_at_k(B, R, k)` vs independently recomputed `C_k` | **0 mismatches** (168 cases) |
| `cost_at_k(B, R, k)` vs the **search's own reported cost** at that `k` | **0 mismatches** (168 solves) |

Tolerance 1e-9 throughout.

### 3b. Documented values confirmed

| Entry | B(P) | R(P) |
|---|---|---|
| `SAMWELL.TARLY@NORTH` | 4.10 | **0.00** |
| `SQL_SVC@NORTH` | 15.10 | **0.00** |
| `TYWIN.LANNISTER@SEVENKINGDOMS` | 39.50 | **25.00** |

The historical values in the mission brief are **reproduced**. They live in
tests, never in production logic.

### 3c. Breadth — the new result

Dense-grid validation (`validate_against_grid`, every point a full exact solve)
on **all 24** route-bearing User entries of the frozen collection:

| Interval | Grid points | Certified | `NOT_INVARIANT` | Grid-unsound |
|---|---|---|---|---|
| `[1, 2]` | 41 | **24 / 24** | 0 | **0** |
| `[1, 50]` | 99 | **24 / 24** | 0 | **0** |

`route_identity_stable` was **True for all 24 at both intervals**.

This matters for the paper: the prior evidence for route invariance on this
collection rested on three documented entries. It now rests on **every User
principal that can reach tier-0 at all**, over a 50-fold range of the repeat
penalty, checked against 41- and 99-point grids of exact solves. The invariance
is a property of the collection, not of the three entries that happened to be
written down.

### 3d. Random graphs

18 certificates (`synthetic.random_ad` seeds {0,1,2,3,5,7,11,17,42} ×
intervals `[1,2]`, `[1,10]`), 25-point grids: **0 unsound**.

### 3e. Crossover algebra

| ΔB | ΔR | `crossover_k` | Expected |
|---|---|---|---|
| 3.0 | 0.0 | `None` | `None` (order never flips) |
| −2.0 | 5.0 | 1.4 | 1.4 |
| +1.0 | −4.0 | 1.25 | 1.25 |
| +2.5 | −4.0 | 1.625 | 1.625 |
| +0.5 | −4.0 | 1.125 | 1.125 |

The last three are exactly the crossovers observed in the boundary experiment
(§`04`), so the algebra and the measurements meet.

### 3f. Infeasible endpoints

A two-node graph with no edges, and an empty target set, both return
`status = INFEASIBLE`, `certified = False`, with an explanatory note and **no
exception**.

---

## 4. The gap this session closed: the tie case is now a live test

The prior module's test named
`test_distinguishes_cost_invariance_from_route_identity` uses `SAMWELL`, where
`R = 0`; it asserts `route_identity_stable is True`. So the certificate's central
honesty boundary — *certifies cost, not identity* — was asserted in prose and in
the `assumptions` tuple but **never exercised**. On the frozen collection it
cannot be: §3c shows all 24 entries are route-stable, so no real case exhibits
it.

An instance was therefore constructed from **real relationship types and real
weights**:

| Route | Composition | B | R | `C_k` |
|---|---|---|---|---|
| `P*` | `s –GenericAll(4.0)→ a –WriteDacl(4.0·k)→ b –MemberOf(0.1)→ t` | 8.10 | **4.00** | `8.1 + 4(k−1)` |
| `Q` | `s –HasSession(6.0)→ c –DCSync(6.5)→ t` | 12.50 | 0.00 | `12.5` (constant) |

`P*` is cheaper at `k = 1`; they cross at
`k* = 1 − (12.5 − 8.1)/(0 − 4.0) = **2.1**`, where both cost 12.50.

| Interval | `status` | `certified` | `route_identity_stable` | Grid sound |
|---|---|---|---|---|
| `[1, 2.1]` | `CERTIFIED_COST_INVARIANT` | **True** | **False** | True |
| `[1, 2.5]` | `NOT_INVARIANT` | False | False | True |

At the tie the search returns `Q`, not `P*`, because the tie-break is an
insertion counter and `Q`'s penultimate node is reached at 6.00 while `P*`'s is
reached at `4 + 4·2.1 = 12.40`, so `Q`'s goal label is pushed first. `P*` remains
cost-optimal, so the certificate certifies **and says the route identity did
not hold** — which is exactly the behaviour the `assumptions` tuple promises.
Past `k*` the certificate correctly refuses.

**Why this is worth a test rather than a footnote:** a reader of the results must
be able to tell "the cost did not change" from "the same route came back". On
this collection the two coincide everywhere; the certificate does not rely on
that coincidence, and now a test proves it does not.

### New test module

`tests/test_invariance_certificate_breadth.py` — **18 cases, all passing**
(0.9 s):

| Test | Checks |
|---|---|
| `test_the_frozen_collection_has_24_route_bearing_user_entries` | the breadth fixture is derived, and pinned |
| `test_affine_form_equals_the_searchs_own_cost_for_every_entry` (×7 k) | affine form == search cost, B,R recomputed independently |
| `test_every_entry_is_certified_and_grid_sound` (×2 intervals) | 24/24 certified, grid-sound, over `[1,2]` and `[1,50]` |
| `test_the_tie_instance_crossover_is_where_the_algebra_says` | `k* = 2.1` from the decomposition |
| `test_certified_cost_invariant_with_route_identity_not_stable` | **the tie case, live** |
| `test_the_same_instance_is_not_invariant_past_the_crossover` | the boundary at `k*` |
| `test_crossover_algebra` (×5) | `ΔR = 0 → None`; the three observed switch crossovers |

Inventory regenerated: `tests/test_inventory.json` **316 → 328**, the diff being
exactly the 12 new test-function names across this module and the Stage-1 one.
**Full suite: 433 passed, 2 skipped.**

---

## 5. How the certificate is used in the experiments, and how it is judged

In the boundary experiment (§`03`, `04`) the certificate is not decoration: it
produces a **prediction per (perturbation, entry) pair** — *this route's
cost-optimality is invariant over `[1, K]`* — and the experiment records whether
an exact search at interior grid points ever contradicts it. The pre-registered
failure condition is explicit: **any** false-invariant certification halts the
claim. That is how a reader can judge the certificate rather than take it on
trust.

---

## 6. Labels

- Affine decomposition: **PROVED** from the source + **VERIFIED COMPUTATIONALLY**
  (0 mismatches in 168 independent reconstructions).
- Endpoint theorem: **PROVED**; not novel — an instantiation of parametric
  shortest path (§`06`).
- Certificate soundness on this collection: **VERIFIED COMPUTATIONALLY** —
  24/24 entries, `[1,2]` and `[1,50]`, 41- and 99-point grids, 0 unsound;
  plus 18 random-graph certificates, 0 unsound; plus 720 perturbed pairs with 0
  false certifications (§`04`).
- Cost-invariance ≠ route identity: **PROVED by construction and now pinned by a
  live test**. On this collection the two never diverge, which is itself
  reported rather than assumed.
