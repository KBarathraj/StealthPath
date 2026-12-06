# When Does History-Dependent Detection Cost Change the Optimal Attack Route? An Exhaustive Single-Edge Perturbation Census on an Active Directory Identity Graph

**Revision r1, 2026-11-29.** Supersedes
`docs/conference_2026/paper/stealthpath_conference_draft.md`, preserved verbatim at
`r0_preserved_draft_2026-11-29.md`. The original IEEE manuscript
(`paper/stealthpath_ieee.tex`) is untouched. Substantive changes are listed in
`REVISION_LOG.md`.

**[AUTHOR BLOCK — placeholder. Anonymise for double-blind review.]**

---

## Title alternatives considered

| | Title | Verdict |
|---|---|---|
| **T1** | **When Does History-Dependent Detection Cost Change the Optimal Attack Route? An Exhaustive Single-Edge Perturbation Census on an Active Directory Identity Graph** | **Chosen.** States the question, names the method, and the indefinite article in "*an* Active Directory Identity Graph" concedes the single-collection scope in the title itself. |
| T2 | History-Dependent Detection Cost Rarely Changes the Optimal Attack Route | Rejected: "rarely" without a scope qualifier is the overgeneralisation the paper spends its limitations section disclaiming. |
| T3 | A One-Solve Test for When History-Dependent Detection Cost Matters | Rejected: the one-solve test's proved half is a two-line consequence of affinity. Putting it in the title oversells the smallest contribution. |

---

## Abstract

Attack-path tools for Active Directory rank routes by hop count or by a static
per-relationship risk weight. A detection-aware attacker would instead avoid
*repeating* a technique, since the second use of a technique meets telemetry the
first has already primed. We model that directly: each relationship carries a
proposed detection cost, and a route pays a multiplier `k > 1` on every repeat of a
technique category. The cost is then **affine in `k`**: `C_k(P) = B(P) + (k−1)R(P)`,
where `R(P)` is the route's repeat mass — so two endpoint solves certify that a route
stays cost-optimal across an interval of `k`, and the pairwise crossover is
`k* = 1 − ΔB/ΔR`. The certificate is an **instantiation of parametric shortest
path**, not a new result.

We ask when history-dependence actually changes the chosen route, and answer with a
**preregistered exhaustive census** rather than a sample: every single-edge
relationship retype of the complete relevant edge set of one frozen, hash-cited
GOADv2 collection — **17,766 perturbations × 24 route-bearing principals = 426,384
cases**, protocol SHA-256-frozen before execution and re-hashed at run time, 0
infeasible and 0 excluded.

Over the preregistered interval `k ∈ (1, 2]` the history-aware optimum differs from
the static one in **84 of 426,384 cases (0.0197 %)**; resampling this graph's 658
perturbed edges gives a 95 % interval of [0.0084 %, 0.0338 %], and resampling edges
and principals together — the design is crossed — roughly doubles that width. The
rate **saturates**: 31 at `k = 1.2`, 84 at `k = 2`, 94 at `k = 5`, with the switch
sets strictly nested. **Concentration of detection weights does not explain the
invariance**: the same perturbations moved the *static* optimum 2,637 times, and
under a matched contrast static and history-aware planners are equally
perturbation-sensitive. What explains it is path-level: all 84 switches trade base
cost for repeat mass (`ΔR < 0` and `ΔB ≥ 0` in 84/84), every crossover lies at
`k* ≤ 1.667`, and **all 84 occur among the 2,637 pairs whose static optimum the
perturbation had already moved**. A proved screen follows from the affine form — if
the static optimum has zero repeat mass it is cost-optimal for every `k ≥ 1` — and
it fires for 17 of 24 principals and 70.7 % of census cases, removing the
history-aware search entirely in those cases at `O(|P|)` cost.

We also report a correctness result — under a binding hop bound, cost-only dominance
in the augmented-state search is unsound, with a counterexample under this model's
own weight table — and two registered predictions that did not hold: the primary
stratum hypothesis was **not supported** (exact sign test p = 0.064; risk difference
+1.3 × 10⁻⁴, interval including zero), and the crossover hypothesis failed literally
83/84 on a boundary case its phrasing excluded.

**Scope.** The weights are proposed detection costs, not measured detection
probabilities; 12 of 35 are unsourced, only 14 of the 23 sourced ones map to an
ATT&CK technique, and 18 of 23 have at least one telemetry channel where the check
found nothing. The census is exhaustive over one collection's single-edge
perturbation space and establishes nothing about other organisations' directories.

---

## 1. Introduction

Active Directory is the control plane of most enterprise networks, and attack-graph
tools such as BloodHound made its privilege-escalation structure routine to
enumerate. Those tools answer *"is there a path to Domain Admin?"* and usually rank
candidates by length. Length is a poor proxy for an attacker's actual concern, which
is being caught: a two-hop route through heavily audited domain replication is worse
for the attacker than a four-hop route through unmonitored ACL writes.

Weighting relationships by how noisy they are is the obvious fix and has been
explored. But a *static* weight misses something an operator knows well. The first
Kerberoast in a directory is one event in a quiet log; the fifth is a pattern an
analyst will open a ticket about. Detection cost is plausibly **history-dependent**:
what a step costs depends on what the attacker has already done.

That is a modelling choice with a real price. It converts shortest path over `|V|`
nodes into a search over an augmented state space of `|V| · 2^C` for `C` technique
categories — here **801,792** states — and it forfeits the reusability of a static
distance computation. Before paying that, someone should establish **when it changes
the answer**. To our knowledge that question has not been answered empirically on a
real directory collection, and it is the question this paper answers.

**What existing work does not establish.** The parametric-shortest-path literature
gives the machinery for costs that are functions of a parameter, but says nothing
about which instantiations matter. The AD attack-graph literature we can verify is
**defender-side** — removing misconfigurations, interdicting edges — and so solves
the dual problem, not the attacker's routing problem. Work on stealth-aware path
*prediction* in AD exists but addresses a different problem: predicting likely
attacker behaviour, not exactly minimising a history-dependent cost. None of it
reports whether making a detection cost history-dependent changes the optimal route
on a real directory.

**What we do.** We define the model so its cost is affine in the repeat multiplier,
which makes the question tractable in two ways: a two-solve certificate replaces a
`k`-grid, and a closed-form crossover says exactly where any two routes exchange
rank. We then run an exhaustive preregistered census over the complete single-edge
retype space of one frozen collection, against every principal that has a route.

**What we find.** Over the preregistered interval the answer is **84 of 426,384 —
0.0197 %**, and it saturates by `k = 2`. The result is **not** an artifact of a rigid
graph: the same perturbations move the static optimum 31 times more often, and under
a matched contrast the two planners respond to perturbation equally. It is a
path-level property, and we give both a proved screen for it and the limits of a
tempting but unproved companion claim.

**What a reader should take away.** Three things. (i) Whether history-dependent
detection cost is worth modelling is **checkable in advance, for free**, from a
quantity the static solve already produces. (ii) On a graph like this one it is
mostly not worth it, and the cases where it is are structurally specific — a group
membership feeding an ACL write. (iii) A negative result of this kind is only worth
anything if its boundary is measured rather than asserted, which is why the census
is exhaustive and the preregistration is frozen by hash.

---

## 2. Research question and contributions

**RQ.** Under what graph and path-cost conditions does history-dependent
detection-cost path planning change the optimal route relative to static weighted
planning, and can those conditions be identified in advance by an
optimality-invariance certificate?

### Contributions

**C1 — An exhaustive, preregistered boundary census.** The complete single-edge
retype space of one frozen collection's relevant edge set, against every
route-bearing principal: 17,766 × 24 = 426,384 cases, 0 infeasible, 0 excluded,
protocol frozen by SHA-256 before execution and re-verified at run time. Not a
sample; a census of a defined finite space.

**C2 — A measured answer with its mechanism.** 84 switches over `k ∈ (1,2]`, rising
to 94 at `k = 5` with nested sets; `ΔR < 0` and `ΔB ≥ 0` in 84/84; all crossovers
below `k* = 1.667`; all 84 confined to pairs whose static optimum the perturbation
had already moved. Plus the control that makes the negative result mean something:
2,637 static-route changes under the same perturbations.

**C3 — A proved one-solve screen, and an honest account of its limits.** If the
static optimum has zero repeat mass it is cost-optimal for every `k ≥ 1` (§9.5);
the condition is sufficient, not necessary, costs `O(|P|)` from the static solution,
and fires for 70.7 % of census cases. The tempting companion — "a perturbation off
the static optimum cannot cause a switch", true in 423,932 of 423,932 census
cases — is **not** a theorem, and we give a five-edge counterexample and 20
counterexamples inside our own data under the preregistered definition.

**C4 — A correctness result for history-aware exact search.** Under a binding hop
bound, cost-only dominance per augmented state is unsound; Pareto dominance on
`(cost, hops)` is required. We give a counterexample under this model's own weight
table and permanent regression tests. We also report that the bound never bound in
the census (max 9 hops of 20), so the fix changed no reported number here.

**C5 — Validation of the certificate at scale.** 0 false-invariant certifications in
426,384 pairs; 0 unsound cases on a 15-point grid over 2,084 graded pairs; 0
disagreements with a structurally different FIFO label-correcting Pareto reference
search on all 84 switches.

**Explicitly not claimed.** No new parametric-shortest-path theorem; no calibrated
detection model; no claim about Active Directory in general; no "first to" claim; no
claim that a learned planner beats exact search.

---

## 3. Background and related work

### 3.1 Parametric shortest path — the certificate's prior art

Shortest-path problems whose edge weights are functions of a single parameter have
been studied since Karp and Orlin [1], with faster algorithms following [2]. The
framing this paper borrows is the **preprocessing/instantiation split** of
Chakraborty, Fischer, Lachish and Yuster [3]: an algorithm for parametric weights is
judged by a preprocessing time and a per-instantiation time. Our certificate is
exactly that shape — two endpoint solves as preprocessing, `O(1)` algebra per `k` —
and we therefore describe it as an **instantiation** of a known framework. The
contribution is the application, and the measurement; not the algebra.

### 3.2 Resource-constrained shortest path — the dominance rule

Our exact search labels augmented states and must decide when one label dominates
another. Feillet, Dejax, Gendreau and Gueguen [4] give the standard treatment for
elementary shortest path with resource constraints, where dominance is a Pareto
relation over cost and consumed resources. The relevance is direct: with a hop bound
acting as a resource, **cost-only dominance is unsound** (§8.2).

### 3.3 Active Directory attack graphs

The verifiable AD attack-graph literature is predominantly **defender-side**. Guo,
Li, Neumann, Neumann and Nguyen [5] formalise the defender's problem as shortest-path
**edge interdiction** in a Stackelberg game, prove W[1]-hardness in the defender's
budget even at constant path length, and give fixed-parameter algorithms. Ngo, Guo
and Nguyen [6] build an adaptive wizard for removing cross-tier misconfigurations.
Both solve the **dual** of the problem here: they remove edges, we route over them.

Two points of contact are worth making precise rather than glossing. First, [5]
reports empirically that practical AD attack graphs have **small maximum attack path
length** and are structurally close to trees. Our census independently finds a
**maximum of 9 hops across all 426,384 pairs**, from a different collection and a
different research group — external corroboration of a structural property our
`max_hops = 20` bound relies on. Second, that same shortness is part of *why* our
result comes out as it does: a short route has few opportunities to repeat a
category, so `R(P) = 0` is common (17 of 24 principals).

Attacker-side planning under uncertainty has been modelled as a POMDP [7]; that
models uncertainty about state, not a deterministic history-dependent cost. Recent
work addresses **stealth-aware path prediction** in AD adversary emulation [8], and
technique prioritisation from threat intelligence [9]. Prediction of likely attacker
behaviour and exact minimisation of a history-dependent detection cost are different
problems, and we make no performance comparison with [8]: we were unable to read it
at the publisher and cite it only for the existence of the research direction.

### 3.4 Where this paper sits

| | Objective | Side | History-dependent? |
|---|---|---|---|
| BloodHound-style path finding | hop count | attacker | no |
| Static risk-weighted planning | summed weight | attacker | no |
| [5], [6] | edge removal / interdiction | **defender** | no |
| [7] | expected effort under state uncertainty | attacker | no |
| [8], [9] | likely-path prediction / technique priority | attacker | n/a |
| **This paper** | **summed detection cost with a repeat penalty** | **attacker** | **yes — and we measure whether it matters** |

---

## 4. Formal problem definition

An **identity attack graph** is a directed multigraph `G = (V, E)` whose nodes are AD
objects (users, computers, groups, domains, GPOs, OUs, containers, certificate
templates) and whose edges are relationships an attacker may traverse. It is a
multigraph by necessity: two objects can be joined by several distinct
relationships — `GenericAll` and `AdminTo`, say — with very different detection
profiles, and collapsing them destroys the signal.

Each edge carries a relationship type `τ(e)` from a finite vocabulary. A **traversal
set** `A ⊆ types` fixes which relationships are walkable; a path is a sequence of
edges with `τ(e) ∈ A` for all `e`, starting at a source principal and ending in a
**tier-0 target set** `T ⊆ V`, with at most `H` hops.

Not every relationship is walkable, and two exclusions matter.

- **Structural edges.** `Contains` and `GPLink` express directory layout, not
  attacker action, and admitting them yields short paths corresponding to nothing an
  attacker does (notably `Domain -Contains-> Domain Admins`). They are excluded from
  the default set. One scoped view, `with_gpo_expansion()`, re-admits them **only**
  for the GPO → OU → object chain — controlling a GPO's content really does reach
  every object it applies to — while keeping the shortcut above blocked. **All
  reported results use this view**, so its wider edge set and 10th technique
  category apply throughout (§10.1).
- **Partial rights.** `GetChanges`, `GetChangesAll`, `GetChangesInFilteredSet` and
  `WriteGPLink` are never sufficient alone; each needs a second right held
  simultaneously. Walking one claims a capability the attacker does not have **and
  prices it more cheaply than the real thing**, because one right costs less than
  two. Wrong *and* cheap is what makes them attractive to a cost-minimising planner,
  so they are subtracted from the traversable set.

Unknown relationship types **raise** rather than defaulting to a cost. A silently
uncategorised edge would be assigned a made-up weight and would skew every number
downstream.

---

## 5. Detection cost and the history model

### 5.1 Static weights and where they come from

Each walkable type `τ` has a static weight `w(τ) ∈ [0.1, 10.0]` standing for how
loudly exercising it registers. A weight is **sourced** only if it carries a real
citation — an ATT&CK technique ID, a named SigmaHQ rule file, or a named published
detection writeup — **and** names both halves of a telemetry baseline: native
directory auditing, and endpoint/EDR. Where a half was checked and nothing was
found, it is recorded as `NONE_FOUND` rather than left blank.

The honest accounting, which the paper's claims must respect:

| | Count |
|---|---|
| Types with a weight | **35** |
| Sourced | **23** |
| Unsourced | **12** |
| Unsourced types **with edges in this collection** | **2** — `AddKeyCredentialLink` (66 edges), `ReadGMSAPassword` (1) |
| Sourced weights carrying an **ATT&CK technique ID** | **14 of 23** |
| Sourced weights with a named Sigma rule / writeup but no technique ID | **9 of 23** |
| Sourced weights with at least one `NONE_FOUND` telemetry half | **18 of 23** |

Three consequences we state rather than bury. **These are proposed costs, not
measured detection probabilities** — no calibration against observed SOC detection
exists. **Not every sourced weight maps to ATT&CK.** And "both halves answered" is
not "both halves found telemetry": for most sourced weights the evidential basis is
**one-sided**, which is a limitation of this model and, separately, a finding about
AD telemetry coverage worth someone's attention.

### 5.2 Technique categories and the repeat penalty

Each type maps to a **technique category** — ACL abuse, group membership, domain
replication, delegation, session, trust, structural, and so on; **10** under the
expansion view. The attacker's history is summarised as the **set of categories
already used**, one bit each. An edge costs

> `w(τ(e))` on its category's **first** appearance on the path, and
> `k · w(τ(e))` on every appearance **after** the first, for a multiplier `k ≥ 1`.

A set of bits, not a count: the summary must be finite for the augmented search to
terminate, and it must be a function of the prefix only.

### 5.3 The affine form

Write `B(P)` for the sum of static weights along `P` and `R(P)` for the sum of
static weights of its **repeat** edges. Then

> **`C_k(P) = B(P) + (k − 1) · R(P)`**,  `R(P) ≥ 0`, `C_1(P) = B(P)`.

Cost is **affine in `k`** with slope `R(P)`. Two conditions are required and both
hold in our implementation: the cost body applies **no ceiling clamp** (a
`min(·, ceiling)` would break affinity), and the history summary is the set of bits
above. We verified the identity numerically on all 24 baseline routes to float
equality, and implicitly on all 426,384 census pairs.

**This is a modelling choice, not a law.** A per-technique *count*, a saturating
penalty, or a per-category multiplier destroys affinity and with it everything in
§9.5 and §9.6.

### 5.4 What the model does not represent

Stated plainly, because a reader must be able to tell what is being optimised.

- No probability. `C_k` is a cost, not a likelihood of being caught.
- No defender response, no alerting threshold, no analyst triage, no time.
- No attacker uncertainty: the graph is fully known to the planner.
- No execution. The model plans over an abstraction; it does not run techniques.
- No per-organisation telemetry. One weight per relationship type, globally.
- Within a category, repeats are undifferentiated: the fifth ACL write costs the
  same multiple as the second.

---

## 6. Exact history-aware search and its correctness

### 6.1 The algorithm

Label-setting search over augmented states `(node, category-set)`, costs from §5.2,
feasibility `hops ≤ H = 20`. The state space is `|V| · 2^C`; here
**783 × 2¹⁰ = 801,792** under the expansion view. Tie-breaking is deterministic by
insertion counter, and **independent of `k`**, so a route change between two `k`
values is never a tie-break artefact. Determinism is required for the
`k`-comparisons the whole paper rests on.

### 6.2 Dominance must be Pareto on `(cost, hops)`

The natural optimisation — keep only the cheapest arrival per augmented state — is
**unsound when the hop bound binds**. A cheaper-but-longer label can be discarded in
favour of a label that is cheaper yet cannot be extended within the remaining hop
budget, and the search then returns a suboptimal route or none at all.

We give a counterexample under **this model's own weight table** (not a contrived
one) in which the two rules disagree. Dominance is therefore the Pareto relation:
a new label at `(node, category-set)` is dropped only if an existing label is **no
more expensive and no longer in hops**. This is the standard RCSP treatment [4],
specialised to a one-dimensional resource.

**And we report the other half.** The longest route anywhere in the census is **9
hops** against a bound of 20, so **the bound never bound** and the Pareto rule
returns the same answer a cost-only rule would on every one of the 426,384 pairs.
The fix is necessary in general and changed no number reported here. Saying only the
first half would overstate it; saying only the second would invite the bug back.

### 6.3 Independent reference

For validation we also implement a structurally different search: **FIFO
label-correcting** with Pareto dominance, rather than a priority-queue label-setting
search. It shares no traversal code with the production planner. On all 84 census
switches the two agree exactly (§9.6).

---

## 7. The optimality-invariance certificate

### 7.1 Construction

Let `P*₁` and `P*_K` be exact optima at `k = 1` and `k = K`. Since cost is affine,
carrying `P*₁` forward costs `C_K(P*₁) = B(P*₁) + (K−1)R(P*₁)`, computable in
`O(|P*₁|)`. If

> `C_K(P*_K) = C_K(P*₁)`,

then no route beats `P*₁` at `K`, and by affinity none beats it anywhere in `[1, K]`
either: the cost function of every candidate is a straight line in `k`, so a
candidate that is not below `P*₁`'s line at either endpoint is not below it between
them. **Two exact solves certify cost-optimality over the whole interval.**

For any two routes, `ΔC(k) = ΔB + (k−1)ΔR`, so when `ΔR ≠ 0` they exchange rank at

> **`k* = 1 − ΔB/ΔR`**.

### 7.2 What it certifies — and does not

| Certifies | Does not certify |
|---|---|
| **Cost**-optimality of `P*₁` over `[1, K]` | **Route identity.** Another route may tie; cost-invariant is weaker than route-stable. |
| Replaces an `M`-point `k`-grid with 2 solves | **Does not avoid adaptive search.** Each endpoint is a full augmented search. |
| | **Nothing beyond `[1, K]`.** |

It is an instantiation of parametric shortest path [1, 3], and we claim no
theoretical novelty for it. Its value in this paper is that it makes the census
affordable and gives a falsifiable prediction at every one of 426,384 pairs — which
is how §9.6 becomes evidence rather than assertion.

---

## 8. Experimental methodology

### 8.1 Collection

One frozen, sanitized GOADv2 collection, committed and cited by SHA-256
`3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2`. Re-running
collection would move the substrate under results already generated, so the graph is
frozen to JSON and never loaded live mid-experiment.

| Property | Value |
|---|---|
| Nodes | 783 |
| Relationships | 5,825 |
| Walkable, default traversal set | 4,991 |
| **Walkable, expansion view (used throughout)** | **5,728** |
| Tier-0 targets | 8 (three domain objects; `DOMAIN ADMINS` and `ENTERPRISE ADMINS` per domain). DC computer objects are derivable but **opt-in and off**, since enabling them adds 3 targets and would change every reported route. |
| Route-bearing `User` principals | **24** |
| Technique categories (expansion view) | 10 |
| Augmented state space | 783 × 2¹⁰ = **801,792** |

**Weight concentration, with its denominator.** 4,687 walkable edges carry the modal
weight 4.0. As a share of the **default** traversal set that is **93.909 %**
(HHI 0.8837); as a share of the **expansion view the results actually use** it is
**81.826 %** (HHI 0.6964), because the 737 structural edges re-admitted by that view
sit at the floor 0.1. The numerator is the same; only the denominator moves. We
report both, because quoting the first beside a route computed on the second would
be a mismatch.

**A reproducibility detail that bites.** Principals are resolved by **node index and
`kind == "User"`, never by name.** Two names in this collection —
`ADMINISTRATOR@ESSOS.LOCAL` and `ADMINISTRATOR@SEVENKINGDOMS.LOCAL` — each denote
*both* a certificate template and a user. A name-based lookup silently yields a frame
of 22 instead of 24.

### 8.2 Perturbation design

The treatment is a **single-edge relationship retype**: one edge's type is replaced
by another costable type, leaving the topology untouched. This isolates the cost
model from the graph structure — the question is about costs, so the perturbation
moves costs and categories and nothing else.

| Element | Value |
|---|---|
| Frame | the **reachable cone**: every walkable edge on some source→target path for some principal |
| Cone edges | **658** |
| Alternative types per edge | **27** (28 costable types minus the edge's own) |
| Configurations | **658 × 27 = 17,766** |
| Principals per configuration | **24** |
| (configuration, principal) pairs | **426,384** |
| Strata | **within-modal** (new type's static weight = 4.0: the category changes, the weight does not; 9 types) and **across-modal** (weight ≠ 4.0; 19 types) |
| Primary interval | `k ∈ (1, K]`, **K = 2** |
| `K`-sensitivity grid | 1.2, 1.5, 2.0, 3.0, 5.0 |

The strata are the design's attempt to separate *what changes the category* from
*what changes the weight* — the two ways a retype can move cost.

### 8.3 Outcome definitions

Fixed before execution, and kept distinct on purpose:

- **Route change** — the `K`-optimal route differs from the `k=1`-optimal route.
- **Genuine switch** — a route change **and** `C_K(P*_K) < C_K(P*₁)`: the
  history-aware planner does strictly better than carrying the static optimum
  forward.
- **Tie** — a route change with identical cost. Reserved **so that a tie-break could
  not masquerade as a switch.**
- **O1 (static change)** — the perturbed graph's `k=1` optimum differs from the
  **unperturbed** baseline route.

Note what the first three hold fixed: they compare two values of `k` on the *same*
perturbed graph. O1 compares two graphs at the *same* `k`. We return to this in §9.3,
because the headline comparison between them is between two different contrasts.

### 8.4 Preregistration

The protocol — hypotheses, frame, strata, outcome definitions, statistical plan,
stopping rule and halt conditions — was frozen and **SHA-256-hashed before
execution** (`d6b78678bd25a11a91c6458b8222a12d19b63d27ac714565dac8ff46a94d72c9`) and
**re-hashed at run time**; the run records the match. Registered hypotheses:

| | Statement |
|---|---|
| **H-B1** (descriptive) | pair-level genuine-switch rate over `k ∈ [1,2]` is below 5 % |
| **H-B2** (**PRIMARY**, paired within edge) | within-modal genuine-switch rate ≥ across-modal |
| **H-B3** (mechanism) | every genuine switch has `ΔR < 0` and `k* ∈ (1, K]` |
| **H-B4** (certificate) | zero false-invariant certifications |

**H-B2's provenance, stated as registered.** Its direction is the *opposite* of the
earlier pilot's registered hypothesis and comes from that pilot's **post-hoc**
observed mechanism. It is therefore a genuine test of a prior exploratory finding on
a design ~74× larger with 8× the principals, and **not** a prediction made before any
data existed. The preregistration required the manuscript to say so in exactly those
terms, and this is that sentence.

### 8.5 Statistics

Every rate is reported with numerator and denominator. Intervals come from a
**cluster bootstrap with the perturbed edge as cluster** (10,000 resamples, seed
20261129); a Wilson interval is also given, explicitly labelled as the one that
*ignores* clustering. The primary test is an exact two-sided sign test on edges whose
two stratum rates differ, plus a paired cluster bootstrap of the mean paired
difference. Multiple comparisons are controlled by designating **one** primary test;
everything else is confirmatory or labelled exploratory, with no p-values attached
to exploratory breakdowns and no model fitted to select among them.

**What a p-value here does and does not mean** (registered, and repeated here because
it governs how §13 may be read): this is a **census of one graph's single-edge
perturbation space**, so there is no sampling from a superpopulation of
perturbations. The tests quantify robustness **to which edges and principals this
particular graph contains**. They say nothing about other organisations.

---

## 9. Results

### 9.1 Baseline — the unperturbed graph

All 24 route-bearing principals, exact history-aware search at `k = 1` and `k = 2`:

| Principal | hops | `C₁` | `B` | `R` | `C₂` |
|---|---|---|---|---|---|
| `TYWIN.LANNISTER@SEVENKINGDOMS` | 9 | 39.50 | 39.50 | **25.00** | 64.50 |
| `JAIME.LANNISTER@SEVENKINGDOMS` | 8 | 35.50 | 35.50 | **25.00** | 60.50 |
| `JOFFREY.BARATHEON@SEVENKINGDOMS` | 7 | 31.50 | 31.50 | **21.00** | 52.50 |
| `TYRON.LANNISTER@SEVENKINGDOMS` | 6 | 27.50 | 27.50 | **16.50** | 44.00 |
| `MAESTER.PYCELLE@SEVENKINGDOMS` | 6 | 23.10 | 23.10 | **12.00** | 35.10 |
| `PETYER.BAELISH@SEVENKINGDOMS` | 6 | 23.10 | 23.10 | **12.00** | 35.10 |
| `DROGON@ESSOS` | 3 | 0.30 | 0.30 | **0.20** | 0.50 |
| `SQL_SVC@NORTH` | 4 | 15.10 | 15.10 | 0.00 | 15.10 |
| `STANNIS.BARATHEON@SEVENKINGDOMS` | 2 | 10.50 | 10.50 | 0.00 | 10.50 |
| `RENLY.BARATHEON@SEVENKINGDOMS` | 3 | 4.20 | 4.20 | 0.00 | 4.20 |
| 6 principals at 2 hops (`SAMWELL.TARLY@NORTH`, `CATELYN.STARK@NORTH`, `ROBB.STARK@NORTH`, `VAGRANT@{ESSOS, NORTH, SEVENKINGDOMS}`) | 2 | 4.10 | 4.10 | 0.00 | 4.10 |
| `LORD.VARYS@SEVENKINGDOMS` | 1 | 4.00 | 4.00 | 0.00 | 4.00 |
| 7 principals at 1 hop | 1 | 0.10 | 0.10 | 0.00 | 0.10 |

> **Finding 1 — baseline invariance.** **0 of 24** principals change route between
> `k = 1` and `k = 2`. **7 of 24** have `R(P*) > 0`; **17 of 24** have `R(P*) = 0`.
> `C₂ = B + R` holds to float equality for all 24. Hops range 1–9.

The 17 with `R = 0` are invariant **by theorem** (§9.5). The interesting cases are
the 7 with positive repeat mass that *still* do not move: for them, invariance is a
fact about the competing routes, not a triviality. That is what the census is for.

### 9.2 The census: completeness

| | |
|---|---|
| Configurations completed | **17,766 / 17,766** |
| Pairs | **426,384** |
| Infeasible | **0** |
| Excluded | **0** |
| Frame assertions (24 principals, 658 edges, 17,766 configurations) | all held before computation |
| Protocol hash re-verified at run time | **match** |
| Halt conditions (preregistered) | **checked; neither fired** |
| Wall time | **1.991 h**; 395.97 ms mean, 554.0 ms max per configuration |

### 9.3 Main result

> **Finding 3 — the controlled boundary.** Over the preregistered interval
> `k ∈ (1, 2]`, the history-aware optimum differs from the static one in
> **84 of 426,384 pairs = 0.0197 %**.

**It is a bounded effect, not merely a small one.** Same definition, same
denominator, at every `K`:

| `K` | switches | / 426,384 | rate |
|---|---|---|---|
| 1.2 | 31 | 426,384 | 0.00727 % |
| 1.5 | 58 | 426,384 | 0.01360 % |
| **2.0 (primary)** | **84** | **426,384** | **0.01970 %** |
| 3.0 | 90 | 426,384 | 0.02111 % |
| 5.0 | 94 | 426,384 | 0.02205 % |

The switch **sets are strictly nested** (verified; 0 violations), as affinity with
`ΔR < 0` requires: once `ΔC(k)` turns negative it stays negative. So this is a
monotone `K`-sensitivity function, and 84 is **the count for `(1,2]`** — not a total
across all intervals. Quadrupling `K` from 1.2 to 5 only triples the count.
**[Figure C1]**

**The rate at four different units**, because a percentage without its denominator is
not a result:

| Unit | numerator / denominator | rate |
|---|---|---|
| (configuration, principal) pair | 84 / 426,384 | **0.0197 %** |
| configuration (any principal switches) | 76 / 17,766 | 0.428 % |
| cone edge | 24 / 658 | 3.65 % |
| principal | 5 / 24 | 20.8 % |

**Zero ties.** The protocol reserved a tie outcome so a deterministic tie-break could
not be reported as a switch. It is **empty**: 0 of 426,384. All 84 are strict cost
improvements. Route-identity change and cost change coincide here — measured, not
assumed.

#### Finding 2 — concentration is not the explanation

The obvious alternative story is that the graph is too uniform to respond to
anything: 81.8 % of walkable edges share one weight. The census refutes it.

| Contrast | Definition | count / 426,384 |
|---|---|---|
| **Static sensitivity** | perturbed `k=1` optimum ≠ **unperturbed** baseline route | **2,637** (0.6185 %) |
| **History sensitivity** | perturbed `k=2` optimum ≠ perturbed `k=1` optimum | **84** (0.0197 %) |

The same perturbations move the static optimum **31.4× more often**. The graph is
responsive; the history term is what is not.

**These are two different contrasts, and we say so rather than leaving the ratio to
imply otherwise.** One varies the graph at fixed `k`; the other varies `k` on a fixed
graph. A matched contrast is available, and sharpens the finding:

| | route unchanged by `k` | route changed by `k` |
|---|---|---|
| static optimum **unmoved** by the perturbation | 423,747 | **0** |
| static optimum **moved** by the perturbation | 2,553 | **84** |

- **All 84 history switches occur among the 2,637 pairs whose static optimum the
  perturbation had already moved.** Zero of 423,747 pairs with an unmoved static
  optimum switch.
- Under the matched contrast the perturbation moves the static optimum in 2,637 pairs
  and the history-aware optimum in **2,553–2,637**: the two planners are **equally
  perturbation-sensitive, to within 3.2 %**. The repeat penalty barely changes
  *which* perturbations matter. It changes *which route is chosen* in 84 of them.

### 9.4 Mechanism

> All 84 switches trade base cost for repeat mass.

| | |
|---|---|
| `ΔR < 0` | **84 / 84** |
| `ΔB ≥ 0` | **84 / 84** |
| `ΔB` range | **[0.0, 2.5]** |
| distinct `ΔR` | **{−4.0, −3.6, −3.5, −0.3}** |
| distinct `k*` | 1.0, 1.111, 1.114, 1.125, 1.143, 1.25, 1.429, 1.625, 1.667 |
| max `k*` | **1.667** — which is why the rate saturates by `K = 2` |

Every switch moves to a route that costs **the same or more** statically and repeats
**less**. That is the model's intended behaviour, observed without exception.
**[Figure C2]**

**Where it happens.** 24 of 658 edges and 5 of 24 principals; `SQL_SVC@NORTH` alone
accounts for 46 of 84. **19 of 24 principals and 634 of 658 edges never switch at any
`K ≤ 5`.** The implicated edges are structurally alike: a user's `MemberOf` into a
privileged group, immediately followed by an ACL write. Retyping the `MemberOf` into
an ACL type collapses two hops into one category and **creates repeat mass where
there was none**, which is precisely the `ΔR < 0` trade read backwards.
**[Figure C3]**

### 9.5 The one-solve screen — and the limit of its companion

**Theorem.** Let the feasible set be independent of `k`, let `C_k(P) = B(P) +
(k−1)R(P)` with `R(P) ≥ 0`, and let `P*` minimise `B`. **If `R(P*) = 0` then `P*`
minimises `C_k` for every `k ≥ 1`.**

*Proof.* For any feasible `Q` and `k ≥ 1`:
`C_k(P*) = B(P*) ≤ B(Q) ≤ B(Q) + (k−1)R(Q) = C_k(Q)`. ∎

Four assumptions, all checked in implementation: affinity (§5.3); `R ≥ 0`;
`k ≥ 1`; and — the non-obvious one — a **`k`-independent feasible set**, which holds
because feasibility is a hop bound and hop count does not depend on `k`. A
cost-dependent budget would break the proof.

| Property | Status |
|---|---|
| Sufficient for cost-invariance over all `k ≥ 1` | **proved** |
| Necessary | **no** — all 7 principals with `R(P*) > 0` are nonetheless invariant over the measured interval |
| Certifies route *identity* | **no** — cost only |
| Cost to evaluate | **`O(\|P\|)` from the static solution. No extra search.** |
| Fires on the unperturbed graph | **17 of 24 principals (70.8 %)** |
| Fires across the census | **301,518 of 426,384 pairs (70.72 %)** |

So the marginal cost of answering "does history matter here?" is **eliminated in
70.7 % of instances at no risk**, because the condition is proved sufficient. On the
other 29.3 % there is no saving and the full augmented search is required.

**The census's 0 / 301,518 in the `R = 0` stratum is a correctness check at scale,
not a discovery.** It is entailed by the theorem. Its value is that a search bug
would have shown up in 301,518 independent opportunities and did not.

**The companion claim, and why we do not make it.** It is also true that **0 of
423,932** pairs switched when the retyped edge lay off the perturbed graph's static
optimum. That is tempting to state as a second screen. It is **not a theorem**:

> *Counterexample (5 edges, this model's own weights).* `P: N0 -GenericWrite->
> N1 -GenericWrite-> N2` has `B = 8.0`, `R = 4.0`; `Q: N0 -GenericWrite-> N3
> -DCSync-> N2` has `B = 10.5`, `R = 0`. Then `k* = 1 − 2.5/(−4.0) = 1.625`, so `P`
> is optimal below it and `Q` above — while the retyped edge sits on neither route.

And under the **preregistered** wording of this screen — the edge on the
*unperturbed baseline* route rather than the perturbed static optimum — the
separation **fails in our own data: 64 of 84 switches are on-route, and 20 of
424,440 off-route cases do switch.** We report both definitions, record the
deviation, and treat the perfect separation as an **empirical regularity of this
collection** with a stated explanation: on this graph the unperturbed optimum is
already history-invariant, so a switch must be *created* by the perturbation, and
creating one here requires touching the incumbent route.

### 9.6 Certificate validation

| | |
|---|---|
| False-invariant certifications | **0 / 426,384** |
| Pairs certified cost-invariant over `[1,2]` | 426,300 / 426,384 (complement = the 84) |
| Grid-unsound cases, 15-point grid | **0 / 2,084** graded pairs |
| Disagreements with the independent FIFO Pareto reference | **0 / 84** |

> **Finding 4.** The certificate made 426,384 falsifiable predictions and was wrong
> none of the time, agreed with a 15-point `k`-grid on every graded pair, and agreed
> with a structurally different reference search on every switch. **H-B4 supported.**

### 9.7 Hop bound and the dominance rule

Maximum route length across the census: **9 hops at `k = 1` and 9 at `k = 2`**, against
`H = 20`. **The bound never bound**, so Pareto `(cost, hops)` dominance and cost-only
dominance return identical answers on all 426,384 pairs. The Pareto rule remains
necessary in general — §6.2's counterexample stands — and the census is evidence
about this graph, not about the rule.

### 9.8 Hypothesis outcomes

| | Statement | Result |
|---|---|---|
| **H-B1** | pair-level rate < 5 % | **Supported.** 0.0197 % ≪ 5 %, by a factor of ~250. |
| **H-B2** (primary) | within-modal ≥ across-modal | **NOT SUPPORTED.** §10.2. |
| **H-B3** | `ΔR < 0` and `k* ∈ (1,K]` for every switch | **`ΔR < 0`: 84/84.** `k*`: **literal 83/84**, substantive 84/84. §10.3. |
| **H-B4** | 0 false-invariant | **Supported.** 0 / 426,384. |

---

## 10. Statistical analysis

### 10.1 The census is exhaustive; the inference is not

**84 / 426,384 is an exact count over a complete enumeration of a finite space.** It
carries no sampling uncertainty. What *is* uncertain is how it would move if this
graph contained different edges and principals, and that is all our intervals
estimate.

The design is **fully crossed and exactly balanced**: 658 edges × 24 principals, 27
pairs per cell, 648 pairs per edge, 17,766 per principal — verified, the set of cell
sizes has cardinality one. Dependence runs four ways: shared perturbation (24
outcomes per configuration), shared principal (17,766 per principal), shared
substrate (17,766 graphs each one edge from one original), and **outcome
concentration** — one edge carries 18 of 84 switches (21.4 %), the top three carry
45.2 %, and one principal carries 54.8 %.

| Resampling scheme | 95 % interval for the pair-level rate | width |
|---|---|---|
| **Edge clusters (registered), R = 10,000** | **[0.00844 %, 0.03377 %]** | 2.53 × 10⁻⁴ |
| Principal clusters (24), R = 10,000 | [0.00375 %, 0.04503 %] | 4.13 × 10⁻⁴ (+63 %) |
| **Crossed — edges and principals, R = 400** | **[0.00047 %, 0.05253 %]** | 5.21 × 10⁻⁴ (+106 %) |
| Wilson (ignores clustering) | [0.01591 %, 0.02439 %] | 8.47 × 10⁻⁵ |

The registered interval is correctly computed and correctly labelled, and it is
**2.99× wider than Wilson** (design effect ≈ 8.9), so clustering is doing real work.
But it resamples **one margin of a two-margin design**, and resampling both roughly
**doubles** the width. We therefore report the registered interval as registered and
the crossed interval as a **post-hoc robustness analysis**. *(R = 400 for the crossed
scheme; its endpoints carry visible Monte Carlo error and it is offered as an
order-of-magnitude check.)*

**Every scheme puts the rate below 0.06 %**, which is the claim. None of them licenses
a statement about another organisation's directory.

### 10.2 The primary test

Registered statistic: per edge `e`, within-modal rate `w_e` and across-modal rate
`a_e`, all principals pooled; statistic `mean_e(w_e − a_e)` over 658 edges; exact
two-sided sign test on discordant edges; paired cluster bootstrap.

| | |
|---|---|
| Edges compared | 658 |
| Mean paired difference | **+9.9567 × 10⁻⁵** |
| Paired cluster bootstrap 95 % CI | **[−2.81 × 10⁻⁵, +2.638 × 10⁻⁴]** — includes 0 |
| Exact two-sided sign test | **p = 0.0639**, n = 24 discordant, k = 7 |
| Edges within > across | **7** |
| Edges across > within | **17** |
| Edges equal | **634** |

**The two registered summaries disagree in sign**, and the reason is structural. Each
edge has 192–216 within-modal configurations but 432–456 across-modal, so one
within-modal switch moves `w_e` by ≈ +0.0052 while one across-modal switch moves
`a_e` by ≈ −0.0022. Measured: the 7 positive differences average **+0.0156**, the 17
negative ones **−0.0026**. The **mean** is magnitude-driven and leans within-modal;
the **sign test** is count-driven and leans across-modal. This is not bias — both
rates are unbiased for their stratum — but with an effect this small and this
concentrated the two summaries legitimately diverge.

**Effect size**, which is more informative than either:

| | |
|---|---|
| Within-modal | **37 / 128,784 = 2.873 × 10⁻⁴** |
| Across-modal | **47 / 297,600 = 1.579 × 10⁻⁴** |
| **Risk difference** | **+1.294 × 10⁻⁴**, 95 % CI **[−1.98 × 10⁻⁵, +3.22 × 10⁻⁴]** |
| Risk ratio | 1.82 |

> **H-B2 is NOT SUPPORTED.** The registered test does not reach significance, and
> the registered and post-hoc intervals both include zero. **The stratum comparison
> is inconclusive and no mechanism claim rests on it.** The mechanism claim rests on
> §9.4, which measures `ΔR` directly rather than through a stratum proxy.

We decline the available overclaims: p = 0.064 is not "marginally significant",
17-vs-7 is not "a trend", and a risk ratio of 1.8 on 84 events in 24 edges is not an
effect this design resolves. The preregistration's interpretation table has **no
branch** for the outcome observed, and we apply the conservative reading and record
that gap rather than choosing the nearest convenient branch.

**For a replication**: equalise the retype universe across strata (9 within-modal vs
19 across-modal types produced the 192-vs-456 asymmetry), or register a count-based
statistic so the primary summary and the primary test cannot diverge.

### 10.3 H-B3's boundary case

One switch has `ΔB = 0.0`, `ΔR = −4.0`, hence `k* = 1.0` exactly — outside the
registered **open**-below interval `(1, 2]`. Verified directly: `k* = 1.0` appears
exactly once among the 84.

- **Literal:** the hypothesis fails, 83/84.
- **Substantive:** `ΔB = 0` with `ΔR < 0` means the alternative is no worse at
  `k = 1` and strictly better for every `k > 1` — it wins on **more** of the interval
  than the hypothesis anticipated. The hypothesis's phrasing excluded its own
  strongest case.
- **Theoretical:** `k* = 1` is the degenerate boundary of `ΔC(k) = ΔB + (k−1)ΔR`; the
  deterministic tie-break keeps the incumbent at exactly `k = 1`, which is why the
  pair registers at `k = 2`. A measure-zero tie-breaking artefact, not a substantive
  exception.

The preregistration is **not edited**. The result is reported as literal 83/84 and
substantive 84/84, with the reason.

### 10.4 Deviations from the registered protocol

| | Deviation | Effect |
|---|---|---|
| D1 | The exploratory on-route screen was registered against the *baseline* route and implemented against the *perturbed* static optimum. | **Material.** Both reported (§9.5): 64/84 vs 84/84, and 20 off-route switches under the registered reading. |
| D2 | The interpretation table has no branch for the observed H-B2 outcome. | Conservative reading applied; no mechanism claim drawn. |
| D3 | A crossed bootstrap was added post-hoc. | Robustness only; registered interval unchanged. |
| D4 | A pooled risk difference was added as the lead effect size. | Within the registered plan's effect-size item. |
| D5 | H-B3 reported as literal 83/84 and substantive 84/84. | Hypothesis text unchanged. |

---

## 11. Discussion

**The research question, answered directly.** History-dependent detection cost
changes the optimal route when, and essentially only when, the static optimum
already repeats a technique category **and** the change in the graph touches that
optimum — and even then only when the alternative trades base cost for repeat mass
(`ΔB ≥ 0`, `ΔR < 0`) with a crossover below the operating `k`. On this collection
those conditions co-occur in 84 of 426,384 single-edge cases, and the conditions are
checkable: the first is a `O(|P|)` test on the static solution and is **proved
sufficient** for invariance when it fails to hold.

**Why static route changes are so much more frequent.** A retype changes an edge's
weight directly, and the static optimum is a sum of weights, so a perturbation on or
near the optimum perturbs the objective immediately — 2,637 times. The history term
is a *second-order* effect: it changes only the pricing of *repeats*, so it can only
move the answer where the route structure already creates repetition. With a maximum
route length of 9 hops over 10 categories, most optima simply have no repeats. This
is also where our result connects to [5]'s independent observation that practical AD
attack graphs have short maximum path length: **short routes starve the history term
of the repetition it needs to matter.** That is a structural reason to expect the
finding to recur on other short-path directories — a hypothesis, not a result.

**Why switching is concentrated.** 54.8 % of switches belong to one principal and
45.2 % to three edges. The implicated structure is a `MemberOf` into a privileged
group followed by an ACL write; retyping the membership into an ACL type fuses two
categories into one and manufactures repeat mass. So the regions where history
matters are identifiable **by structure**, not only by statistics — which is the
practically useful part of a negative result.

**What path-level quantities explain that graph-level ones do not.** Graph-wide
concentration (81.8 % modal share, HHI 0.70) is an aggregate and predicts nothing
here: the same graph that looks uniform responds 2,637 times to the same
perturbations. `B(P)`, `R(P)`, `ΔB` and `ΔR` are the quantities with explanatory
power, and `R(P*)` in particular is the one a practitioner can compute for free.
**A reader who wants to know whether this applies to their directory should compute
`R` of their static optima — not their weight histogram.**

**What the certificate provides.** Not a theorem; a cheap and falsifiable
prediction. Two solves replace an `M`-point grid, and 426,384 opportunities to be
wrong produced zero false-invariant results. That is what makes the negative finding
auditable rather than asserted: a reader can check any pair.

**What this means for adaptive planning.** On a graph of this shape, a static
weighted planner is a very good approximation to a history-aware one, and the
screen tells you in advance when it is exactly right. The engineering
recommendation is therefore **conditional, which is the honest form**: compute the
static optimum, check `R`; if it is zero you are done; if it is positive, and the
directory is one where short privileged-group→ACL chains are common, the
history-aware search may repay its `2^C` state blow-up.

**Why it may come out differently elsewhere.** Longer routes give more chance to
repeat; a flatter weight distribution changes which alternatives are close enough for
`ΔB` to be small; a directory with more delegation or certificate paths has more
categories in play; and a larger `k`, representing a defender who correlates
aggressively, moves more cases — though here the effect saturates by `k = 2`, and
`k = 5` adds only 10 cases to 84. We cannot resolve which of these dominates from one
collection, and we do not try.

---

## 12. Limitations

Stated here, in full, rather than distributed through the prose.

1. **One collection.** One sanitized GOADv2 lab graph: 783 nodes, 5,825
   relationships. Every number is a property of it. We have **no second
   organisation and no second graph**, and that is the single biggest limitation of
   this paper.
2. **The detection weights are modelled, not calibrated.** They are proposed costs
   traced to a named technique or detection rule. **No calibration against observed
   SOC detection probability exists.** Nothing here measures how likely an attacker
   is to be caught.
3. **The weight table is incomplete and unevenly evidenced.** 12 of 35 types are
   unsourced, and two of those carry edges here (`AddKeyCredentialLink` 66,
   `ReadGMSAPassword` 1). Of the 23 sourced, only **14** map to an ATT&CK technique,
   and **18** have at least one telemetry half recorded as `NONE_FOUND`. For most
   sourced weights the evidential basis is **one-sided**.
4. **Single-edge retypes are not real graph evolution.** Directories change by
   adding and removing principals, group memberships and ACLs — not by relabelling
   one edge. The perturbation isolates the cost model deliberately, and the price is
   that it does not model how directories actually drift.
5. **The result is specific to this history model and penalty form.** A set-of-bits
   summary and a proportional repeat multiplier. A per-technique count or a
   saturating penalty breaks affinity and invalidates both the certificate and the
   screen.
6. **Pairs are statistically dependent.** 426,384 is not a sample size. The design is
   crossed over 658 edges and 24 principals, and the registered interval resamples
   one margin; resampling both roughly doubles it (§10.1).
7. **Outcome concentration.** One principal accounts for 54.8 % of switches and one
   edge for 21.4 %. The aggregate rate is driven by a handful of structures.
8. **The findings say nothing about whether real attackers would evade detection.**
   The model has no defender, no alert threshold, no analyst and no time.
9. **Registered predictions that were not supported remain disclosed.** H-B2 not
   supported; H-B3 literally 83/84; D1's definition mismatch materially changes the
   on-route screening claim; the interpretation table had no branch for the observed
   primary outcome.
10. **`k` is a free parameter.** We report a sensitivity grid rather than a justified
    value. There is no empirical basis for any particular `k`, and the paper's claims
    are stated over intervals for that reason.
11. **Tier-0 is a choice.** 8 targets by well-known RID; DC computer objects are
    derivable and deliberately excluded, which would add 3 targets and change every
    route.

---

## 13. Reproducibility and data availability

| Artifact | Identity |
|---|---|
| Frozen collection | `data/goad_graph.json`, SHA-256 `3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2` |
| Frozen protocol | `03_BOUNDARY_PREREGISTRATION.md`, SHA-256 `d6b78678bd25a11a91c6458b8222a12d19b63d27ac714565dac8ff46a94d72c9`, **re-hashed and matched at run time** |
| Census runner | `tools/boundary_census.py` |
| Raw outputs | `census_raw.jsonl` (17,766 records), `census_pairs.csv.gz` (426,384 rows), `census_switches.json` (84), `census_summary.json`, `census_run.log` |
| Figures | `tools/figure_boundary_census.py` → C1, C2, C3 |
| Resampling seed | 20261129 (resampling only; the census itself is deterministic) |
| Recorded environment | Python 3.12.10, Windows 11, AMD64 |

**Determinism.** Seeded RNG throughout; deterministic, `k`-independent tie-breaking
in every planner; the graph is frozen to JSON and never loaded live mid-experiment;
tests run with no network, no database and no lab. Figures are byte-reproducible but
deliberately **not** digest-pinned — what is pinned is the **numbers**, since a
figure whose numbers are right is right, and a byte assertion would fail on a
plotting-library bump while proving nothing.

**Cross-version check, incidental but worth recording.** The census ran under Python
3.12.10. Every statistic in §10 was recomputed from the raw pairs under Python
3.13.11 and reproduced **exactly**, including the bootstrap intervals at the
registered seed. The analysis path imports no third-party numerical library.

**Provenance.** Experiment outputs now carry a machine-readable sidecar — UTC
timestamp, git commit and dirty flag, Python and OS, dependency versions, argv,
input and output SHA-256s, and the weight-table identity — written **beside** the
artifact so the payload stays byte-comparable across runs. The sidecar records
explicitly that a commit hash does not establish which code ran if the tree was
dirty; this exists because an earlier regenerated artifact recorded one environment
field and reconstructing its provenance took a full forensic audit.

**What a reader cannot reproduce.** The perturbed graph used by an earlier
experiment is local-only and not distributed. Dependency versions for artifacts
produced before the sidecar existed are unrecoverable: the repository has no
lockfile and `requirements.txt` is minimum-pinned only.

---

## 14. Conclusion

History-dependent detection cost is a well-posed and cheaply characterised
objective. Written with a proportional repeat penalty over a set-valued history
summary, it is **affine in the multiplier**, so two solves certify optimality over an
interval and a closed form says where any two routes exchange rank.

On the collection we can freeze and hash, it also changes almost nothing. Over the
**complete** single-edge retype space and **every** route-bearing principal —
426,384 cases — the history-aware optimum differs from the static one **84 times**
over `k ∈ (1,2]`, and 94 times at `k = 5`. The same perturbations re-selected the
static optimum 2,637 times, so this is a statement about the history term and not
about a rigid graph; and under a matched contrast the two planners are equally
sensitive to perturbation. Every switch trades base cost for repeat mass, every
crossover lies below `k* = 1.667`, and all 84 occur where the perturbation had
already moved the static optimum.

That yields one concrete thing a practitioner can use before committing to any of
this machinery: **compute `R` of the static optimum; if it is zero, no repeat penalty
can change the route** — proved, `O(|P|)`, and true for 17 of 24 principals here.

We report the result as negative, name the registered hypothesis it failed to
support and the one whose phrasing excluded its own strongest case, give a
counterexample against the screening claim we were tempted to make, and leave the
thing that would decide generality — a second real collection — as the open item it
is.

---

## References

Each entry carries the verification level at which it was confirmed; see
`12_CITATION_AND_RELATED_WORK_AUDIT.md`. **OFFICIAL** = official proceedings or
publisher record read; **CROSSREF** = Crossref/DOI record read; **PREPRINT** = author
preprint read; **INDEX** = secondary index only.
**[TODO(author): re-resolve every DOI at the publisher immediately before
submission.]**

1. R. M. Karp and J. B. Orlin. Parametric shortest path algorithms with an
   application to cyclic staffing. *Discrete Applied Mathematics*, 3(1):37–45, 1981.
   DOI `10.1016/0166-218X(81)90026-3`. [CROSSREF, two independent catalogues]
2. N. E. Young, R. E. Tarjan, and J. B. Orlin. Faster parametric shortest path and
   minimum-balance algorithms. *Networks*, 21(2):205–221, 1991.
   DOI `10.1002/net.3230210206`; preprint arXiv:cs/0205041. [PREPRINT]
3. S. Chakraborty, E. Fischer, O. Lachish, and R. Yuster. Two-phase algorithms for
   the parametric shortest path problem. In *STACS 2010*, LIPIcs vol. 5,
   pp. 167–178. DOI `10.4230/LIPIcs.STACS.2010.2452`; preprint arXiv:1001.3749.
   [OFFICIAL]
4. D. Feillet, P. Dejax, M. Gendreau, and C. Gueguen. An exact algorithm for the
   elementary shortest path problem with resource constraints: application to some
   vehicle routing problems. *Networks*, 44(3):216–229, 2004.
   DOI `10.1002/net.20033`. [CROSSREF]
5. M. Guo, J. Li, A. Neumann, F. Neumann, and H. Nguyen. Practical fixed-parameter
   algorithms for defending Active Directory style attack graphs. In *AAAI 2022*,
   36(9):9360–9367. DOI `10.1609/aaai.v36i9.21167`; preprint arXiv:2112.13175.
   [OFFICIAL]
6. H. Q. Ngo, M. Guo, and H. X. Nguyen. Adaptive wizard for removing cross-tier
   misconfigurations in Active Directory. In *IJCAI-25*, Main Track, pp. 7661–7669,
   2025. DOI `10.24963/ijcai.2025/852`; extended version arXiv:2505.01028.
   [OFFICIAL]
7. C. Sarraute, O. Buffet, and J. Hoffmann. POMDPs make better hackers: accounting
   for uncertainty in penetration testing. arXiv:1307.8182. [PREPRINT]
8. M. Youssef, N. L. Badr, and A. Abo-alian. A cascaded probabilistic framework for
   stealth-aware MITRE ATT&CK path prediction in Active Directory adversary
   emulation. *Scientific Reports*, 2026. DOI `10.1038/s41598-026-71934-z`.
   [INDEX — **publisher page unread**; cited only for the existence of this research
   direction. No method, volume or article number is asserted.
   **TODO(author): resolve at the publisher or remove.**]
9. A. Abo-alian, M. Youssef, and N. L. Badr. A data-driven approach to prioritize
   MITRE ATT&CK techniques for Active Directory adversary emulation. *Scientific
   Reports*, 15(1):27776, 2025. DOI `10.1038/s41598-025-12948-x`. [CROSSREF]
10. **[TODO(author): MITRE ATT&CK — cite the specific versioned release and access
    date. The technique IDs used are stable; no version is recorded anywhere in the
    repository and one must be chosen and stated.]**
11. **[TODO(author): SigmaHQ — cite the repository revision (commit SHA or release
    tag) the rules were read at. Individual rule file paths are recorded per weight
    in the artifact; the revision is not.]**
12. **[TODO(author): BloodHound — cite a versioned, archived release, or the
    published paper if citing the tool's design. A bare repository URL must not
    ship.]**
13. **[TODO(author): GOADv2 (Game of Active Directory) — cite by versioned release
    and access date. The collection used here is additionally cited by SHA-256.]**

*(An entry for Akwo et al., Computers & Security 173:105206, appeared in the previous
draft. It could not be located at the publisher or in any index and has been
**removed**; the sentence it supported is covered by [5] and [6]. See
`12_CITATION_AND_RELATED_WORK_AUDIT.md` §3.5.)*
