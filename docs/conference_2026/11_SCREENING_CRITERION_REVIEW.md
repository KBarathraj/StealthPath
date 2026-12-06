# 11 — The One-Solve Screening Criterion: What Is Proved and What Is Not

**Date:** 2026-11-29
**Question:** the project's record presents a "one-solve screening criterion" with
two components — `R(P*) = 0`, and the perturbed edge lying off the static optimum.
Are they theorems, sufficient conditions, necessary conditions, or empirical
observations?

**Answer, in one line:** **the first is a theorem; the second is not, and on the
preregistered definition it is false.** The paper must present them separately and
may claim a computational saving only from the first.

---

## 1. The criterion as the evidence supports it

> **Screening criterion (correct statement).**
> Solve the static (`k = 1`) problem once, obtaining `P*₁`, and compute its repeat
> mass `R(P*₁)` from the returned path.
> **If `R(P*₁) = 0`, then `P*₁` is cost-optimal for every `k ≥ 1`** and no
> history-aware search is needed. *(Proved — §2.)*
> **If `R(P*₁) > 0`, nothing is settled** and a history-aware solve is required.
> *(The converse does not hold — §2.3.)*

The second component — "the perturbed edge lies off `P*₁`" — is an **empirical
regularity of this collection under single-edge retypes**, is **definition-sensitive**
(§4), and must not be stated as part of the criterion.

---

## 2. The proved component

### 2.1 Theorem

Let the feasible set `𝒫` of source-to-target paths be **independent of `k`**, let
every path's cost be

> `C_k(P) = B(P) + (k − 1) R(P)`,  with `R(P) ≥ 0` for all `P ∈ 𝒫`,

and let `P* ∈ arg min_{P ∈ 𝒫} B(P)`. **If `R(P*) = 0` then
`P* ∈ arg min_{P ∈ 𝒫} C_k(P)` for every `k ≥ 1`.**

*Proof.* For any `Q ∈ 𝒫` and any `k ≥ 1`,

> `C_k(P*) = B(P*) + (k−1)·0 = B(P*) ≤ B(Q) ≤ B(Q) + (k−1)R(Q) = C_k(Q)`,

the first inequality because `P*` minimises `B`, the second because `k − 1 ≥ 0` and
`R(Q) ≥ 0`. ∎

### 2.2 Assumptions, each checked against the implementation

| # | Assumption | Holds here? |
|---|---|---|
| A1 | Cost is affine in `k`: `C_k = B + (k−1)R` | **Yes.** `risk.history_cost_fn` charges weight on a category's first use and `weight · k` after. Verified: **no ceiling clamp in the cost body** (a `min(·, WEIGHT_CEILING)` would break affinity), and the history summary is a **set of category bits**, so "repeat" depends only on the prefix. Confirmed numerically on 24/24 baseline routes (`C₂ = B + R` to float equality) and on 426,384 census pairs. |
| A2 | `R(P) ≥ 0` for every path | **Yes.** `R` sums static weights of repeat edges; `WEIGHT_FLOOR = 0.1 > 0`. |
| A3 | `k ≥ 1` | **Yes** by construction; `K_LO = 1.0`. |
| A4 | The feasible set does not depend on `k` | **Yes** — and this is not automatic. Feasibility is `hops ≤ max_hops = 20`, and hop count is `k`-independent. **A cost-dependent budget would break the theorem**, because `Q` could be feasible at one `k` and not another. Worth stating in the paper, because the project's own Pareto `(cost, hops)` dominance rule exists precisely because the hop bound interacts with cost. |
| A5 | `P*` is a `k = 1` optimum | **Yes** by construction of the screen. |

### 2.3 Logical status

| Property | Status |
|---|---|
| **Sufficient** for cost-invariance over all `k ≥ 1` | **Yes — proved.** |
| **Necessary** | **No.** All 7 principals with `R(P*) > 0` on the unperturbed graph nevertheless have identical routes at `k = 1` and `k = 2` (and the project's `k` sweep is flat to `k = 10`). `R(P*) > 0` is a *trigger to check*, not a prediction of a switch. |
| Certifies **route identity** | **No.** It certifies *cost*-optimality. A different route may tie; the census's `tie` outcome exists to catch that and is empty here (0 / 426,384), which is a measurement, not a consequence. |
| Depends on the perturbation class | **No.** The theorem is a statement about one graph and one cost form. It is why the census's `R(P*₁) = 0` stratum is **0 / 301,518** — that zero is *entailed*, not discovered. |

### 2.4 So what does the census's 0 / 301,518 actually tell us?

**It is a correctness check at scale, not a finding.** It confirms that over 301,518
independent instances the implemented search never contradicts the theorem — which
is real evidence about the *implementation* (a search bug would show up here) and no
evidence at all about Active Directory. The paper must label it as such. Presenting
it as an empirical discovery would be the single easiest way for an algorithms
reviewer to lose confidence in the rest.

---

## 3. What it saves computationally

### 3.1 The accounting

`R(P*₁)` is computed from the path `P*₁` already in hand, in `O(|P*₁|)` time — at
most 9 edges here. It requires **no additional search**: not one static solve beyond
the one a static planner performs anyway, and **zero** history-aware solves.

| Regime | Exact searches needed |
|---|---|
| Naïve: always answer "does history matter?" | **2** (one at `k = 1`, one at `k = K`) |
| With the screen, when `R(P*₁) = 0` | **1** — the `k = 1` solve, which a static planner runs regardless |
| With the screen, when `R(P*₁) > 0` | **2** — no saving |

On this census the screen fires in **301,518 of 426,384 pairs = 70.72 %**. So the
honest claim is:

> On the reference collection, the marginal cost of answering the
> history-dependence question is eliminated in **70.7 %** of instances, at
> `O(|P|)` cost, with **no risk of a wrong answer** because the condition is
> proved sufficient.

On the **unperturbed** graph the screen fires for **17 of 24 principals (70.8 %)** —
coincidentally the same fraction.

### 3.2 What it does not save

- It does not avoid the static solve.
- It does not speed up the `R > 0` cases at all; those still need the full augmented
  search over `|V| · 2^{10} = 801,792` states.
- It is **not** a substitute for the endpoint certificate. The certificate handles
  the `R > 0` cases by replacing an `M`-point `k`-grid with two endpoint solves; the
  screen removes the second solve entirely but only when `R = 0`. They compose:
  screen first, certify second.

---

## 4. The unproved component — and it is worse than unproved

### 4.1 Two definitions, two different answers

| Definition of "the perturbed edge lies on the route" | On-route switches | Off-route switches |
|---|---|---|
| **As implemented** — edge ∈ edges of the **perturbed** graph's `k=1` optimum `P*₁` | **84 / 2,452** | **0 / 423,932** |
| **As preregistered** (§B9 item 8: *"the entry's **baseline** route"*) — edge ∈ edges of the **unperturbed** baseline route | **64 / 1,944** | **20 / 424,440** |

Both recomputed this session from the raw pairs plus the 24 recomputed baseline
routes.

**The perfect separation exists only under the implemented definition.** Under the
registered one, **20 switches occur with the perturbed edge off the route** — so the
registered screen is not a screen at all. This is deviation **D1** in
[10](10_STATISTICAL_REVIEW.md) §7, and it is the most consequential finding of this
review, because the "0 of 423,932" figure is the most quotable number in the
project's record and it is attached to the wrong definition.

### 4.2 The implemented version is not a theorem either

A counterexample, constructed and executed this session (6 nodes, 5 edges, the
project's own weight table and cost function):

```
P (static optimum) :  N0 --GenericWrite--> N1 --GenericWrite--> N2    B = 8.0,  R = 4.0
Q (alternative)    :  N0 --GenericWrite--> N3 --DCSync------->  N2    B = 10.5, R = 0.0
D (retyped edge)   :  N4 --MemberOf------> N5        — off both routes
```

| `k` | optimal route | cost |
|---|---|---|
| 1.000 | `GenericWrite, GenericWrite` | 8.000 |
| 1.500 | `GenericWrite, GenericWrite` | 10.000 |
| 1.625 | `GenericWrite, GenericWrite` | 10.500 *(tie; incumbent kept by the deterministic tie-break)* |
| 1.700 | **`GenericWrite, DCSync`** | 10.500 |
| 2.000 | **`GenericWrite, DCSync`** | 10.500 |

The retyped edge (index 4) is **not** on `P*₁` (whose edges are {0, 1}), yet the
history-aware optimum at `k = 2` differs from the static optimum. `ΔB = +2.5`,
`ΔR = −4.0`, `k* = 1 − 2.5/(−4.0) = 1.625` — exactly where the algebra puts it.

So: **"retyped edge off the static optimum ⟹ no history switch" is false in
general.**

### 4.3 Why the census nevertheless sees 0 / 423,932

The explanation is specific and worth stating, because it is the actual scientific
content:

> On this collection the **unperturbed** optimum is already history-invariant for
> all 24 principals over `k ∈ (1, 2]` — indeed over a wide `k` range. A switch must
> therefore be **created** by the perturbation. Creating one requires the
> perturbation to change the relative `(B, R)` profile of the incumbent route
> against a competitor, and on this graph the only perturbations that do so are ones
> that touch the incumbent.

The counterexample is the case the census structurally cannot contain: a graph whose
*baseline* is already history-sensitive, where an irrelevant perturbation leaves the
sensitivity in place. The cross-tabulation in
[09](09_MANUSCRIPT_EVIDENCE_AUDIT.md) §3.4 says the same thing from the other side —
**all 84 switches occur among the 2,637 pairs whose static optimum the perturbation
had already moved; 0 of 423,747 pairs with an unmoved static optimum switch.**

---

## 5. Answers to the eight questions, directly

| # | Question | Answer |
|---|---|---|
| 1 | What exactly is the criterion? | §1. Solve `k = 1`; if `R(P*₁) = 0`, invariance over all `k ≥ 1` is proved and no history solve is needed. |
| 2 | Theorem, sufficient, necessary, or empirical? | **`R(P*) = 0`: a theorem, and a sufficient (not necessary) condition.** **Off-static-optimum: empirical only**, definition-sensitive, and false in general (§4.2) and under the registered definition (§4.1). |
| 3 | Assumptions required? | Affinity, `R ≥ 0`, `k ≥ 1`, **a `k`-independent feasible set**, and `P*` a `k=1` optimum. All five checked (§2.2). A4 is the non-obvious one. |
| 4 | All feasible paths, or only the evaluated perturbation class? | The **theorem** is independent of any perturbation class — it is a property of the graph and cost form. The **empirical** component is specific to single-edge retypes on this collection. |
| 5 | Does an off-optimum perturbation necessarily leave the history-aware optimum unchanged? | **No.** Counterexample in §4.2; and 20 real counterexamples under the registered definition (§4.1). |
| 6 | Are there counterexamples? | **Yes, both synthetic (§4.2) and within the census itself under the registered definition (§4.1).** None exist for the `R(P*) = 0` theorem — there cannot be. |
| 7 | What does it actually save? | One exact augmented search, in 70.7 % of census instances and 17/24 unperturbed principals, at `O(\|P\|)` cost. Nothing on the `R > 0` cases. |
| 8 | One static solve, one history solve, or extra computation? | **One static solve and no extra computation.** `R` comes free from the returned path. No history-aware solve at all when the screen fires. |

---

## 6. What the manuscript may say

**Permitted:**

- "If the static optimum has zero repeat mass, it remains cost-optimal for every
  `k ≥ 1`; this follows directly from the affine form and is proved in §[X]."
- "The condition is checked in `O(|P|)` from the static solution, and on the
  reference collection it fires for 17 of 24 principals and 70.7 % of census
  instances, removing the history-aware search entirely in those cases."
- "It is sufficient, not necessary: 7 principals have positive repeat mass and still
  show no route change over the measured interval."
- "Over the census it is also true that no switch occurred when the retyped edge lay
  off the perturbed static optimum (0 of 423,932). **We report this as an empirical
  regularity of this collection, not a theorem; a five-edge counterexample is given
  in §[Y], and under the preregistered definition — the edge on the *unperturbed*
  baseline route — 20 of 424,440 off-route cases do switch.**"

**Forbidden:**

- Calling either component "a new theorem" or "a new general result". The proved
  half is a two-line consequence of affinity; affinity in `k` and its use in
  parametric shortest path is prior art (Karp–Orlin 1981 and successors).
- Stating the 0 / 423,932 figure without its definition and its counterexample.
- Claiming the criterion avoids adaptive search in general. It avoids it exactly
  when `R(P*₁) = 0`.
- Claiming any saving for the off-optimum component. It needs `P*₁` to evaluate, so
  it saves nothing beyond what `R(P*₁) = 0` already saves.

---

## 7. Permanent regression coverage

`tests/test_screening_criterion.py` (added with this review) pins all of the above
so none of it can silently drift:

1. The theorem on the reference graph: every principal with `R(P*) = 0` has an
   identical route at `k = 1, 1.2, 2, 5, 10` — **17 of 24**.
2. The theorem's proof obligation directly: for all 24 principals,
   `R(P*) = 0 ⟹ C_k(P*) == B(P*)` for a grid of `k`.
3. Sufficiency is **not** necessity: at least one principal has `R(P*) > 0` and an
   unchanged route.
4. The §4.2 counterexample: an off-optimum retyped edge with a genuine switch at
   `k = 2`, `k* = 1.625`.
5. `C_k = B + (k−1)R` to float equality on all 24 baseline routes — the affinity
   assumption A1.
6. `R ≥ 0` on every baseline route — assumption A2.
