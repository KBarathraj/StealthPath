# When Does History-Dependent Detection Cost Change the Optimal Attack Route? An Exhaustive Single-Edge Perturbation Census on an Active Directory Identity Graph

**Revision r2, 2026-11-29.** Supersedes `stealthpath_conference_r1.md`, which is
preserved unchanged in this directory, as is `r0_preserved_draft_2026-11-29.md` (the
r0 draft; the file the revision brief calls `stealthpath_conference_r0.md`). The
original IEEE manuscript `paper/stealthpath_ieee.tex` is untouched. Changes from r1
are listed in `REVISION_LOG_R2.md`; each is verified in `R2_VERIFICATION_MATRIX.md`.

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
first has already primed. **We are not aware of prior work that proposes this cost
model; we propose it here and then test whether it earns its cost.** Each
relationship carries a proposed detection cost, and a route pays a multiplier
`k > 1` on every repeat of a technique category. The cost is then **affine in `k`**:
`C_k(P) = B(P) + (k−1)R(P)`, where `R(P)` is the route's repeat mass — so two
endpoint solves certify that a route stays cost-optimal across an interval of `k`,
and the pairwise crossover is `k* = 1 − ΔB/ΔR` whenever `ΔR ≠ 0`. The certificate is
an **instantiation of parametric shortest path**, not a new result.

We ask when history-dependence actually changes the chosen route, and answer with a
**preregistered exhaustive census** rather than a sample: every single-edge
relationship retype of the complete relevant edge set of one frozen, hash-cited
GOADv2 collection — **17,766 perturbations × 24 route-bearing principals = 426,384
cases**, protocol SHA-256-frozen before execution and re-hashed at run time, 0
infeasible and 0 excluded.

Over the preregistered interval `k ∈ (1, 2]` the history-aware optimum differs from
the static one in **84 of 426,384 cases**. That is an exact count over a complete
enumeration and carries no sampling uncertainty; resampling intervals, which describe
robustness to this graph's composition and not to other organisations, are reported
in §10 where their meaning is defined. The rate **saturates**: 31 at `k = 1.2`, 84 at
`k = 2`, 94 at `k = 5`, the switch sets strictly nested — one monotone penalty-
sensitivity function, not competing estimates of a single rate. **Concentration of
detection weights does not explain the invariance**: the same perturbations moved the
*static* optimum 2,637 times, and under a matched contrast the static and
history-aware planners are equally perturbation-sensitive. What explains it is
path-level: all 84 switches trade base cost for repeat mass (`ΔR < 0` and `ΔB ≥ 0` in
84/84), every crossover lies at `k* ≤ 1.667`, and **all 84 occur among the 2,637
pairs whose static optimum the perturbation had already moved**. A proved screen
follows from the affine form — if the static optimum has zero repeat mass it is
cost-optimal for every `k ≥ 1` — and it fires for 17 of 24 principals and 70.7 % of
census cases, removing the history-aware search entirely in those cases at `O(|P|)`
cost. The certificate is validated on the **whole** population it certifies, not only
on the exceptions: a structurally different label-correcting search re-solved all
**426,300** certified pairs at both interval endpoints with **0** disagreements, after
a positive control confirmed it detects **84 / 84** known switches. The two
implementations share the objective and the graph semantics by design, so this
validates the search and the classification, not the weight table.

We also report a correctness result — under a binding hop bound, cost-only dominance
in the augmented-state search is unsound, with a counterexample under this model's
own weight table — and two registered predictions that did not hold: the primary
stratum hypothesis was **not supported** by a design that, we show, could not have
resolved the effect it tested; and the crossover hypothesis failed literally 83/84 on
a boundary case its own phrasing excluded.

**Scope, including the part that weakens our own best number.** The weights are
proposed detection costs, not measured detection probabilities; 12 of 35 are
unsourced, only 14 of the 23 sourced ones map to an ATT&CK technique, and 18 of 23
have at least one telemetry channel where the check found nothing. A second,
exploratory screen — that a perturbation off the static optimum cannot cause a
switch — holds perfectly (**0 of 423,932**) under the definition we *implemented* but
**fails under the definition we preregistered**, where 20 of 424,440 off-route cases
do switch. We report both and treat neither as a theorem. The census is exhaustive
over one collection's single-edge perturbation space and establishes nothing about
other organisations' directories.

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

### 1.1 Whose hypothesis this is

**It is ours, and we say so rather than letting a reader assume otherwise.** We
searched the literature we could verify at publisher or proceedings level and found
**no prior work proposing that an attacker's detection cost on an identity graph be a
function of the attacker's own route history.** What we did find, and what each does
instead:

| Prior work | What it proposes | What it leaves untested here |
|---|---|---|
| Parametric shortest path [1–3] | machinery for edge weights that are functions of a parameter, judged by a preprocessing/instantiation split | says nothing about *which* instantiations change an answer, and nothing about detection |
| AD attack-graph defence [5], [6] | the **defender's** problem: interdict or remove edges, with hardness results and fixed-parameter algorithms | solves the dual; the attacker's cost is hop count or a static weight |
| Attacker planning under uncertainty [7] | a POMDP over uncertain **state** | uncertainty about what is true, not a deterministic cost that depends on the route taken |
| Stealth-aware path *prediction* [8], technique prioritisation [9] | which route an attacker is **likely** to take; which techniques to emulate first | prediction, not exact minimisation of a history-dependent cost. We make no comparison with [8]: we could not read it at the publisher (§3.3) |

So this paper does not refute a published proposal, and it would be a straw man to
present it as doing so. It does the thing that ought to happen to a plausible
modelling idea before anyone builds on it: **state it precisely, make it exactly
solvable, and measure whether it changes the answer.** "We propose it and we test it"
is the accurate description, and a reader is entitled to weigh the contribution
accordingly — the novelty is the measurement and its completeness, not the model.

### 1.2 Why the question is worth answering

History-dependence carries a real price. It converts shortest path over `|V|` nodes
into a search over an augmented state space of `|V| · 2^C` for `C` technique
categories — here **801,792** states — and it forfeits the reusability of a static
distance computation. Before paying that, someone should establish **when it changes
the answer**. To our knowledge that question has not been answered empirically on a
real directory collection.

**What we do.** We define the model so its cost is affine in the repeat multiplier,
which makes the question tractable in two ways: a two-solve certificate replaces a
`k`-grid, and a closed-form crossover says exactly where any two routes exchange
rank. We then run an exhaustive preregistered census over the complete single-edge
retype space of one frozen collection, against every principal that has a route.

**What we find.** Over the preregistered interval the answer is **84 of 426,384**,
and it saturates by `k = 2`. The result is **not** an artifact of a rigid graph: the
same perturbations move the static optimum far more often, and under a matched
contrast the two planners respond to perturbation equally. It is a path-level
property, and we give both a proved screen for it and the limits of a tempting but
unproved companion claim — a companion that fails in our own data under the
definition we registered.

**What a reader should take away.** Three things. (i) Whether history-dependent
detection cost is worth modelling is **checkable in advance, for free**, from a
quantity the static solve already produces. (ii) On a graph like this one it is
mostly not worth it, and the cases where it is are structurally specific — a group
membership feeding an ACL write. (iii) A negative result of this kind is only worth
anything if its boundary is measured rather than asserted, which is why the census is
exhaustive and the preregistration is frozen by hash.

---

## 2. Research question and contributions

**RQ — one question.** Under what graph and path-cost conditions does
history-dependent detection-cost path planning change the optimal route relative to
static weighted planning, and can those conditions be identified in advance?

### Contributions — three

**C1 — An exhaustive, preregistered boundary census, and its answer.** The complete
single-edge retype space of one frozen collection's relevant edge set, against every
route-bearing principal: 17,766 × 24 = 426,384 cases, 0 infeasible, 0 excluded,
protocol frozen by SHA-256 before execution and re-verified at run time. Not a
sample; a census of a defined finite space. The answer is **84 switches over
`k ∈ (1, 2]`**, rising to 94 at `k = 5` with strictly nested sets, with its mechanism
measured (`ΔR < 0` and `ΔB ≥ 0` in 84/84; every crossover below `k* = 1.667`; all 84
confined to pairs whose static optimum the perturbation had already moved) and with
the control that makes a negative result mean anything: **2,637 static-route changes
under the same perturbations.**

**C2 — A correctness result for history-aware exact search.** Under a binding hop
bound, cost-only dominance per augmented state is unsound; Pareto dominance on
`(cost, hops)` is required. We give the counterexample **in the paper** (§6.3) under
this model's own weight table, state the corrected search's complexity bound, report
the observed label-front sizes, and ship permanent regression tests. We also report
that the bound never bound in the census (max 9 hops of 20), so the fix changed no
number reported here.

**C3 — A certificate validated on the whole population it certifies, with the screen
that follows from it, as one item.** Cost is affine in `k`, so two endpoint solves
certify cost-optimality over an interval and `k* = 1 − ΔB/ΔR` locates any pairwise
crossover. Three kinds of evidence, in increasing order of what they rule out:

1. **A positive control.** The independent search detects **84 / 84** of the known
   switches. A reference that could not find a switch would validate the negative
   cases vacuously, so this is established before the negative cases are touched.
2. **Exhaustive independent re-solution of the certified population.** All **426,300**
   pairs the certificate declares cost-invariant over `[1, 2]` were re-solved at both
   interval endpoints by a structurally different search — **852,600 solves, 0
   disagreements** on cost, feasibility, route classification or the certificate flag,
   and **0** cases where a cheaper route appeared at `k = 2`.
3. **Exact arithmetic, plus targeted interior solves.** The affine reconstruction
   `C_K(P*₁) = B + (K−1)R` agrees with the stored optimum on all 426,300 pairs to
   **7.11 × 10⁻¹⁵** worst case; and **837 solves at interior `k ∈ {1.25, 1.5, 1.75}`
   over 279 pairs spanning 99 strata cells** found the `k = 1` optimum still optimal
   every time. Plus the earlier **0 / 2,084** on the 15-point grid.

Together with **0 false-invariant certifications in 426,384 pairs**, the certificate's
soundness is now established on the pairs where its claim actually lives — the ones it
certifies — and not only on the exceptions, where any correct search would agree.

**Scope, stated so this is not read as more than it is.** C3 validates the *search and
the classification* under this paper's own graph and objective semantics. The two
implementations share graph parsing, `category_of` and `history_cost_fn` by design
(§6.5), so a common modelling error would pass every check above undetected. It
validates neither the weight table nor the category taxonomy, and it establishes no
external validity.

The screen `R(P*) = 0 ⟹` invariance is a **three-line corollary** of the same affinity
and not an independent contribution; what is a contribution is the *measurement* that
it fires on 70.7 % of census cases, which is what makes the question answerable for
free.

*(r1 listed five contributions. The screen was a corollary of C3 and the correctness
fix changed no number reported here, so enumerating them separately overstated the
work. Three is what the evidence supports.)*

**Explicitly not claimed.** No new parametric-shortest-path theorem; no calibrated
detection model; no claim about Active Directory in general; no "first to" claim; no
claim that a learned planner beats exact search; and no claim that the off-optimum
screen is a theorem — it is not, and §9.5 gives the counterexamples, ours included.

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
acting as a resource, **cost-only dominance is unsound** (§6.2–6.3).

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
problems. **We make no performance comparison with [8], we assert nothing about its
method, and we cite it only for the existence of this research direction:** we were
unable to read it at the publisher, and a reference we have not read may not be
described.

### 3.4 Where this paper sits

| | Objective | Side | History-dependent? |
|---|---|---|---|
| BloodHound-style path finding | hop count | attacker | no |
| Static risk-weighted planning | summed weight | attacker | no |
| [5], [6] | edge removal / interdiction | **defender** | no |
| [7] | expected effort under state uncertainty | attacker | no |
| [8], [9] | likely-path prediction / technique priority | attacker | n/a |
| **This paper** | **summed detection cost with a repeat penalty** | **attacker** | **yes — our own proposal (§1.1), and we measure whether it matters** |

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
  the **default traversal set**. One scoped view — the **expansion view** — re-admits
  them **only** for the GPO → OU → object chain: `GPLink` walkable solely from a GPO,
  `Contains` solely from an OU or Container, because controlling a GPO's content
  really does reach every object it applies to. The `Domain -Contains->` shortcut
  stays blocked there too. **All reported results use the expansion view**, so its
  wider edge set and 10th technique category apply throughout. §8.1 gives both views'
  edge counts explicitly, because they are routinely confused and only one of them is
  the right denominator for anything in §9.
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

### 5.1 Threat model

Stated as such, because what follows is a cost function and a cost function is not a
threat model.

- **Goal.** Reach any object in the tier-0 target set `T` from one compromised
  principal, at minimum summed detection cost.
- **Knowledge.** The whole graph — every node, every relationship, every weight. This
  is the strongest possible knowledge assumption and it is deliberate: the result is
  a *bound* on what a perfectly informed detection-aware attacker would do, which is
  what a defender should plan against.
- **What the attacker does not face.** No defender response, no alerting threshold,
  no analyst triage, no eviction, no time budget, no per-step probability of failure.
  Steps succeed.
- **What "cost" means.** An ordinal, additive proxy for how loudly a route registers.
  It is **not** a probability of being caught, and nothing in this paper converts it
  into one.

### 5.2 Static weights and where they come from

Each walkable type `τ` has a static weight `w(τ) ∈ [0.1, 10.0]` standing for how
loudly exercising it registers. A weight is **sourced** only if it carries a real
citation — an ATT&CK technique ID, a named SigmaHQ rule file, or a named published
detection writeup — **and** names both halves of a telemetry baseline: native
directory auditing, and endpoint/EDR. Where a half was checked and nothing was found,
it is recorded as `NONE_FOUND` rather than left blank.

The honest accounting, which the paper's claims must respect:

| | Count |
|---|---|
| Types with a weight | **35** |
| Sourced | **23** |
| Unsourced | **12** |
| Unsourced types **with edges in this collection** | **2** — `AddKeyCredentialLink` (66 edges), `ReadGMSAPassword` (1) |
| Sourced weights carrying an **ATT&CK technique ID** | **14 of 23** |
| Sourced weights with a named Sigma rule or writeup but no technique ID | **9 of 23** |
| Sourced weights with at least one `NONE_FOUND` telemetry half | **18 of 23** |

Three consequences we state rather than bury. **These are proposed costs, not
measured detection probabilities** — no calibration against observed SOC detection
exists, and nothing in this paper measures how likely an attacker is to be caught.
**Not every sourced weight maps to ATT&CK.** And **"both halves answered" is not
"both halves found telemetry"**: for 18 of the 23 sourced weights at least one
channel was checked and came back empty, so the evidential basis for most of the
table is **one-sided**. What the telemetry provenance establishes is that a specific
channel was *looked for* and what was *found*; it establishes nothing about detection
rates in any real environment. §12.3 quantifies how far the headline result rests on
the weakest of these weights.

**Why `AddKeyCredentialLink` is unpriced, since a detection engineer will ask.**
Shadow Credentials is well documented and well detected, so leaving it unsourced in a
paper about detection cost looks like an omission. It is a deferral with a stated
rule — weights were sourced in order of appearance on an observed route, and
`AddKeyCredentialLink` appears on **none of the 24 baseline routes**. The rule is
nevertheless **not** a guarantee of irrelevance, and we say so: 30 of its 66 edges
lie inside the perturbation cone, it is one of the 27 alternative types every
configuration draws from, and it is the destination type of **2 of the 84 switches**.
Its value of 5.5 is therefore load-bearing on a citation we do not have.

### 5.3 Technique categories and the repeat penalty

Each type maps to a **technique category** — ACL abuse, group membership, domain
replication, delegation, session, trust, structural, and so on; **10** under the
expansion view. The attacker's history is summarised as the **set of categories
already used**, one bit each. An edge costs

> `w(τ(e))` on its category's **first** appearance on the path, and
> `k · w(τ(e))` on every appearance **after** the first, for a multiplier `k ≥ 1`.

A set of bits, not a count: the summary must be finite for the augmented search to
terminate, and it must be a function of the prefix only.

### 5.4 The affine form

Write `B(P)` for the sum of static weights along `P` and `R(P)` for the sum of static
weights of its **repeat** edges. Then

> **`C_k(P) = B(P) + (k − 1) · R(P)`**,  `R(P) ≥ 0`, `C_1(P) = B(P)`.

Cost is **affine in `k`** with slope `R(P)`. Two conditions are required and both hold
in our implementation: the cost body applies **no ceiling clamp** (a
`min(·, ceiling)` would break affinity), and the history summary is the set of bits
above. We verified the identity numerically on all 24 baseline routes to float
equality, and implicitly on all 426,384 census pairs.

**This is a modelling choice, not a law.** A per-technique *count*, a saturating
penalty, or a per-category multiplier destroys affinity and with it everything in §7
and §9.5.

### 5.5 What the model does not represent

Stated plainly, because a reader must be able to tell what is being optimised.

- No probability. `C_k` is a cost, not a likelihood of being caught.
- No defender response, no alerting threshold, no analyst triage, no time.
- No attacker uncertainty: the graph is fully known to the planner (§5.1).
- No execution. The model plans over an abstraction; it does not run techniques.
- No per-organisation telemetry. One weight per relationship type, globally.
- Within a category, repeats are undifferentiated: the fifth ACL write costs the same
  multiple as the second. §12.3 treats the granularity of that partition as a named
  limitation rather than a bullet, because it plausibly drives the result.

---

## 6. Exact history-aware search, its correctness and its cost

### 6.1 The algorithm

**Label-setting** search over augmented states `(node, category-set)`, costs from
§5.3, feasibility `hops ≤ H = 20`. *Label-setting* means labels are extracted in
nondecreasing cost order from a priority queue, so a label is final the moment it is
extracted; *label-correcting* (§6.4) means labels are extracted in an order that does
not guarantee finality, so a label may be revisited and improved. The state space is
`|V| · 2^C`; here **783 × 2¹⁰ = 801,792** under the expansion view.

**The tie-break rule is a monotonically increasing insertion counter**, compared after
cost: among labels of equal cost the one pushed first is extracted first. Two
properties matter. It depends on *push order*, not on node indices, so it is stable
under renumbering; and it is **independent of `k`**, so a route change between two `k`
values can never be a tie-break artefact. Determinism is required for every
`k`-comparison the paper rests on, so this is a correctness property rather than a
convenience.

### 6.2 Dominance must be Pareto on `(cost, hops)`

The natural optimisation — keep only the cheapest arrival per augmented state — is
**unsound when the hop bound binds**. A cheaper-but-longer label can evict a
costlier-but-shorter one whose remaining hop budget was the only way to complete a
feasible route, and the search then returns a suboptimal route or none at all.

Dominance is therefore the Pareto relation: a new label at `(node, category-set)` is
dropped only if an existing label there is **no more expensive and no longer in
hops**. This is the standard RCSP treatment [4], specialised to a one-dimensional
resource. It is exact under the cap because the suffix cost from an augmented state
depends only on its category set — the model re-derives "already seen" from that set
alone — so two labels sharing a category set price every identical suffix
identically, and a one-dimensional `(cost, hops)` front per state suffices.

### 6.3 The counterexample, shown

Six nodes, five edges, `k = 1.2`, cap `H = 3`, **every relationship type and every
weight taken from this paper's own table** — not a contrived cost function.

| Edge | Relationship | Static weight | Category |
|---|---|---|---|
| `s → u` | `AddKeyCredentialLink` | 5.5 | ACL abuse |
| `u → m` | `HasSIDHistory` | 0.3 | credential access |
| `s → v` | `HasSIDHistory` | 0.3 | credential access |
| `v → w` | `GenericAll` | 4.0 | ACL abuse |
| `w → m` | `HasSIDHistory` | 0.3 | credential access (**repeat**) |
| `m → t` | `DCSync` | 6.5 | domain replication |

Two labels arrive at the same augmented state `(m, {ACL abuse, credential access})`:

- **B, short and costly:** `s → u → m`, cost `5.5 + 0.3 = 5.80`, **2 hops**.
- **A, long and cheap:** `s → v → w → m`, cost `0.3 + 4.0 + 0.3 × 1.2 = 4.66`,
  **3 hops**. Its third edge is a *second* credential-access step, which is exactly
  what the history model charges `k` for — so the instance is specific to this cost
  model, not a generic shortest-path artefact.

Cost-only dominance keeps A (`4.66 < 5.80`) and discards B. The only exit from `m` is
`DCSync`, one hop. From A at 3 hops the cap is already reached, so the target is never
expanded and the search **returns no route**. From B at 2 hops the route
`s → u → m → t` finishes within the cap at cost `5.5 + 0.3 + 6.5 = 12.30`, which is
the true capped optimum. Pareto dominance keeps both labels and finds it.

Two complementary facts pin the boundary of the defect, and both are regression
tests: at `H ≥ 4` the cap stops binding, the cheap-long arrival wins, and the two
rules **agree** at cost 11.16 — the correction is a no-op exactly where the cap does
not bind; and at `H = 2` no route exists and the corrected search correctly returns
none rather than exceeding the cap.

**And we report the other half.** The longest route anywhere in the census is **9
hops** against a bound of 20, so **the bound never bound** and the Pareto rule returns
the same answer a cost-only rule would on every one of the 426,384 pairs. The fix is
necessary in general and changed no number reported here. Saying only the first half
would overstate it; saying only the second would invite the bug back.

### 6.4 Complexity, and what the labels actually cost

**Worst-case label bound.** A `(cost, hops)` Pareto front at one augmented state can
hold at most one label per feasible hop count, so at most `H + 1`; summed over states
the label count is bounded by

> `O(|V| · 2^C · H)`,

with `|V|` the node count, `C` the number of technique categories and `H` the hop cap.
Each symbol is a parameter of the model, not of the instance: `2^C` is the set-of-bits
history summary (§5.3), and `H` enters **only** because the Pareto front is
two-dimensional — under cost-only dominance the bound would be `O(|V| · 2^C)`, which
is precisely the saving that makes cost-only dominance tempting and unsound. Here
`783 × 2¹⁰ × 20 = 16,035,840`. With a binary heap the time bound carries the usual
logarithmic factor in the number of labels, plus the `O(F)` front scan per generated
label where `F` is the front size at the destination state.

**This is an upper bound on labels, not a measurement of the search, and the two are
far apart.** Instrumenting the 24 baseline searches on the frozen collection under the
expansion view, at `k = 1` and `k = 2`:

| | `k = 1` | `k = 2` |
|---|---|---|
| Augmented states reached, mean per search | **69.8** | **69.3** |
| … as a fraction of the 801,792 possible | 0.0087 % | 0.0086 % |
| **Maximum Pareto front size at any state** | **2** | **2** |
| States holding exactly 1 label | 1,673 of 1,676 (**99.82 %**) | 1,661 of 1,664 (**99.82 %**) |
| States holding 2 labels | 3 (0.18 %) | 3 (0.18 %) |
| Principals with any 2-label state | 3 of 24 | 3 of 24 |

So the `H`-fold factor the bound allows for is **never realised on this collection**:
the observed maximum front is 2 against a permitted 21, and the reachable augmented
space is four orders of magnitude smaller than `|V| · 2^C`. The Pareto correction is
therefore essentially free here — which is a fact about this graph's shortness
(§3.3), not a general property, and is why the correction is justified by the
counterexample in §6.3 rather than by its cost. The 395.97 ms mean per configuration
reported in §9.2 covers **two** full searches plus the grid and reference work, not a
single search over 801,792 states.

### 6.5 Independent reference

For validation we also implement a structurally different search: **FIFO
label-correcting** with Pareto dominance on `(cost, hops)`, extracting labels from a
queue in insertion order and re-examining them when improved, rather than a
priority-queue label-setting search.

| | Production planner | Reference |
|---|---|---|
| paradigm | label-**setting** | label-**correcting** |
| queue | binary heap ordered by cost | FIFO deque, unordered |
| tie-break | `k`-independent insertion counter | none — there is no ordering to break |
| termination | first popped target label | queue exhaustion |
| optimum | the first settled target label | final sweep over **every** target label |
| route | returned by the planner | rebuilt from parent pointers |

**What is independently recomputed, and what is deliberately shared.** The reference
recomputes the *search*: which augmented states are reachable, which labels survive
dominance, what the optimum is, and which route attains it. It also re-derives `B` and
`R` from the route rather than calling the certificate module. It **shares** the frozen
graph bytes, graph parsing, `ad_schema.category_of` and `risk.history_cost_fn` — the
data and the objective. That sharing is intended: substituting either would validate a
different experiment rather than this one. **These are therefore two independent
implementations of the search over one shared objective and graph semantics, not two
independent research models**, and §12.11 states the consequence.

**Why route reconstruction needed a specific fix, and why we report it.** The first
version of the reference recorded each label's parent as a *position* in the parent
state's Pareto front. Pruning removes dominated labels, which shifts those positions,
so a child's recorded slot could come to name a different label. Optimal **costs** were
unaffected and agreed with the production planner everywhere; the reconstructed
**routes** were wrong. Labels now carry immutable ids. The defect was caught by the
positive control below, not by any cost comparison, and it is pinned by a regression
test.

**The positive control, and why it comes first.** Before the reference was pointed at
the pairs the census classifies as non-switching, it was required to *detect* all 84
known switches — to report the `k = 1` optimum as strictly beaten at `k = 2` in each.
Result **84 / 84**, with every stored endpoint cost reproduced. Under the parent-slot
defect this control returned **0 / 84** while still agreeing on every cost. A
validation run without it would have produced a clean sweep of agreements across the
whole population and told us nothing: a reference that cannot find a switch cannot
certify the absence of one.

---

## 7. The optimality-invariance certificate

### 7.1 Construction

Let `P*₁` and `P*_K` be exact optima at `k = 1` and `k = K`. Since cost is affine,
carrying `P*₁` forward costs `C_K(P*₁) = B(P*₁) + (K−1)R(P*₁)`, computable in
`O(|P*₁|)`. If

> `C_K(P*_K) = C_K(P*₁)`,

then no route beats `P*₁` at `K`, and by affinity none beats it anywhere in `[1, K]`
either: the cost function of every candidate is a straight line in `k`, so a candidate
that is not below `P*₁`'s line at either endpoint is not below it between them. **Two
exact solves certify cost-optimality over the whole interval.**

For any two routes, `ΔC(k) = ΔB + (k−1)ΔR`. When `ΔR ≠ 0` they exchange rank at

> **`k* = 1 − ΔB/ΔR`**.

**When `ΔR = 0` there is no crossover** and `k*` is undefined: `ΔC` is the constant
`ΔB`, so one route dominates the other at every `k` (or they tie at every `k`). Our
implementation returns no value in that case rather than a sentinel, and every use of
`k*` in §9 and §10 is over the 84 switches, all of which have `ΔR < 0`.

**`ΔB`, `ΔR` and `k*` are indexed by a route *pair*, and the pair matters.** Throughout
§9 and §10 that pair is `P*₁` against `P*_K` at the registered `K = 2`. A different `K`
is a different pair and so a different `ΔR`: for the pairs whose two endpoint optima
coincide, `ΔB = ΔR = 0` identically — a tautology, not a property of the graph — while
the *same* pair may still have a `k`-sensitive competitor whose crossover lies above
`K`. §9.6.1 measures that case rather than leaving it implicit.

### 7.2 What it certifies — and does not

| Certifies | Does not certify |
|---|---|
| **Cost**-optimality of `P*₁` over `[1, K]` | **Route identity.** Another route may tie; cost-invariant is strictly weaker than route-stable. |
| Replaces an `M`-point `k`-grid with 2 solves | **Does not avoid adaptive search.** Each endpoint is a full augmented search. |
| | **Nothing beyond `[1, K]`.** Measured, not just asserted: 10 certified pairs switch above `K = 2`, at `k* = 2.5` and `k* = 4.0` (§9.6.1). |

### 7.3 Certified cost-optimality is not route stability — an instance

The distinction in the first row is not hypothetical, and on this collection it cannot
be demonstrated from the data: route change and cost change coincide in all 426,384
pairs, and the reserved tie outcome is empty (§9.3). So we construct it, again from
real relationship types and real weights:

| Route | Composition | `B` | `R` | `C_k` |
|---|---|---|---|---|
| `P*` | `s –GenericAll(4.0)→ a –WriteDacl(4.0·k)→ b –MemberOf(0.1)→ t` | 8.10 | **4.00** | `8.1 + 4(k−1)` |
| `Q` | `s –HasSession(6.0)→ c –DCSync(6.5)→ t` | 12.50 | 0.00 | `12.5`, constant |

`P*` is cheaper at `k = 1`; the lines cross at
`k* = 1 − (12.5 − 8.1)/(0 − 4.0) = 2.1`, where both cost exactly 12.50.

| Interval | Certificate status | Cost-invariant | Route identity stable | Grid-sound |
|---|---|---|---|---|
| `[1, 2.1]` | `CERTIFIED_COST_INVARIANT` | **yes** | **no** | yes |
| `[1, 2.5]` | `NOT_INVARIANT` | no | no | yes |

At `k = 2.1` the search returns `Q`, not `P*`, because the insertion-counter tie-break
reaches `Q`'s penultimate node at cost 6.00 while `P*`'s is reached at
`4.0 + 4.0 × 2.1 = 12.40`, so `Q`'s goal label is pushed first. `P*` is still
cost-optimal, so the certificate correctly certifies **and correctly reports that
route identity did not hold**. Past `k*` it refuses. A reader of §9 must be able to
tell "the cost did not change" from "the same route came back"; the certificate does
not rely on the coincidence that on this collection they are the same thing, and this
instance is a live regression test proving it does not.

It is an instantiation of parametric shortest path [1], [3], and we claim no
theoretical novelty for it. Its value in this paper is that it makes the census
affordable and gives a falsifiable prediction at every one of 426,384 pairs — which is
how §9.6 becomes evidence rather than assertion. We note the honest limit of its value
*within this experiment*: with `K` fixed at 2 the certificate reduces to "solve at 1,
solve at 2, compare", which is what the census does anyway, and the census evaluates a
five-point `k` grid regardless. Its saving is a deliverable for a practitioner
choosing `k`, not a saving we banked here.

---

## 8. Experimental methodology

### 8.1 Collection, and which graph view each number belongs to

One frozen, sanitized GOADv2 collection, committed and cited by SHA-256
`3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2`. Re-running
collection would move the substrate under results already generated, so the graph is
frozen to JSON and never loaded live mid-experiment.

| Property | Value |
|---|---|
| Nodes | 783 |
| Relationships, all types | 5,825 |
| Walkable, **default traversal set** | **4,991** |
| Walkable, **expansion view — used for every number in §9 and §10** | **5,608** |
| Of which structural edges re-admitted by the expansion view | **617** (609 `Contains`, 8 `GPLink`), all at the weight floor 0.1 |
| Tier-0 targets | **8** — three domain objects, plus `DOMAIN ADMINS` and `ENTERPRISE ADMINS` per domain. DC computer objects are derivable from `isdc` but are **opt-in and off**: enabling them adds **3** targets and would change every reported route, so they are excluded to keep the frame fixed, not because they are not tier-0 in practice. |
| Route-bearing `User` principals | **24** |
| Technique categories, expansion view | **10** (9 under the default set) |
| Augmented state space | 783 × 2¹⁰ = **801,792** |

**Weight concentration, with the denominator it belongs to.** 4,687 walkable edges
carry the modal weight 4.0. The numerator is the same in both views; only the
denominator moves:

| View | Walkable edges | Modal-weight edges | Modal share | HHI |
|---|---|---|---|---|
| Default traversal set | 4,991 | 4,687 | **93.909 %** | **0.8837** |
| **Expansion view — the one every result uses** | **5,608** | 4,687 | **83.577 %** | **0.7198** |

Only the second row may be set beside a route in this paper. The first describes a
graph no reported route was computed on, and quoting it about the expansion view
overstates the concentration by more than ten percentage points. *(r1 reported 5,728 /
81.826 % / 0.6964 for the expansion view. That 5,728 counts edges whose **type** is in
`default ∪ GPO-expansion`, but the expansion view admits `Contains` only from an OU or
Container and so excludes 120 of the 729 `Contains` edges; the view the planners
actually traverse holds 5,608. Recomputed and corrected here; see
`R2_VERIFICATION_MATRIX.md` item D.)*

**A reproducibility detail that bites.** Principals are resolved by **node index and
`kind == "User"`, never by name.** Two names in this collection —
`ADMINISTRATOR@ESSOS.LOCAL` and `ADMINISTRATOR@SEVENKINGDOMS.LOCAL` — each denote
*both* a certificate template and a user, so a name keyed dictionary collapses two
distinct objects into one entry and a name-based lookup silently yields a frame of
**22 instead of 24**. Every principal-level denominator in this paper — the 24, the
`5 / 24` switching principals, the `17 / 24` screened — is over unique object
identities. An independent reimplementation that resolves by name will not reproduce
them.

### 8.2 Perturbation design

The treatment is a **single-edge relationship retype**: one edge's type is replaced by
another costable type, leaving the topology untouched. This isolates the cost model
from the graph structure — the question is about costs, so the perturbation moves costs
and categories and nothing else.

| Element | Value |
|---|---|
| Frame | the **reachable cone**: every walkable edge on some source→target path for some principal |
| Cone edges | **658** |
| Alternative types per edge | **27** (28 costable types minus the edge's own) |
| Configurations | **658 × 27 = 17,766** |
| Principals per configuration | **24** |
| (configuration, principal) pairs | **426,384** |
| Strata | **within-modal** (new type's static weight = 4.0: the category changes, the weight does not; 9 such types) and **across-modal** (weight ≠ 4.0; 19 types) |
| Primary interval | `k ∈ (1, K]`, **K = 2** |
| `K`-sensitivity grid | 1.2, 1.5, 2.0, 3.0, 5.0 |

The strata are the design's attempt to separate *what changes the category* from *what
changes the weight* — the two ways a retype can move cost. §10.2 reports what that
split cost the primary test.

### 8.3 Outcome definitions

Fixed before execution, and kept distinct on purpose. Three distinctions in this list
are load-bearing and are easy to blur: baseline route versus perturbed route,
route-identity change versus cost change, and the two `k` values versus the two
graphs.

- **Route change** — the `K`-optimal route differs from the `k=1`-optimal route **on
  the same perturbed graph**.
- **Genuine switch** — a route change **and** `C_K(P*_K) < C_K(P*₁)`: the
  history-aware planner does strictly better than carrying the static optimum forward.
  So a switch is a change in route identity *and* in optimal cost.
- **Tie** — a route change with identical cost. Reserved **so that a tie-break could
  not masquerade as a switch**, and so that route-identity change could be told from
  cost change rather than assumed equal to it.
- **O1 (static change)** — the perturbed graph's `k=1` optimum differs from the
  **unperturbed baseline** route.

Note what the first three hold fixed: they compare two values of `k` on the *same*
perturbed graph. O1 compares two graphs at the *same* `k`. We return to this in §9.3,
because the comparison between them is a comparison of two different contrasts and the
unmatched ratio is not the statistic a reader should take away.

### 8.4 Preregistration

The protocol — hypotheses, frame, strata, outcome definitions, statistical plan,
stopping rule and halt conditions — was frozen and **SHA-256-hashed before execution**
(`d6b78678bd25a11a91c6458b8222a12d19b63d27ac714565dac8ff46a94d72c9`) and **re-hashed
at run time**; the run records the match. The preregistration is **not edited
anywhere in this paper**; where we depart from it we report the departure (§10.4).

| | Statement |
|---|---|
| **H-B1** (descriptive) | pair-level genuine-switch rate over `k ∈ [1,2]` is below 5 % |
| **H-B2** (**PRIMARY**, paired within edge) | within-modal genuine-switch rate ≥ across-modal |
| **H-B3** (mechanism) | every genuine switch has `ΔR < 0` and `k* ∈ (1, K]` |
| **H-B4** (certificate) | zero false-invariant certifications |

**H-B2's provenance, stated as registered.** Its direction is the *opposite* of the
earlier pilot's registered hypothesis and comes from that pilot's **post-hoc** observed
mechanism. It is therefore a genuine test of a prior exploratory finding on a design
~74× larger with 8× the principals, and **not** a prediction made before any data
existed. The preregistration required the manuscript to say so in exactly those terms,
and this is that sentence.

### 8.5 Statistics

Every rate is reported with numerator and denominator. Intervals come from a **cluster
bootstrap with the perturbed edge as cluster** (10,000 resamples, seed 20261129); a
Wilson interval is also given, explicitly labelled as the one that *ignores*
clustering. The primary test is an exact two-sided sign test on edges whose two stratum
rates differ, plus a paired cluster bootstrap of the mean paired difference. Multiple
comparisons are controlled by designating **one** primary test; everything else is
confirmatory or labelled exploratory, with no p-values attached to exploratory
breakdowns and no model fitted to select among them. **No power or
detectable-effect-size calculation was preregistered** (§10.2).

**What a p-value here does and does not mean** (registered, and repeated here because
it governs how §10 may be read): this is a **census of one graph's single-edge
perturbation space**, so there is no sampling from a superpopulation of perturbations.
The tests quantify robustness **to which edges and principals this particular graph
contains**. They say nothing about other organisations, and no interval in this paper
may be read as a generalisation guarantee.

---

## 9. Results

**Read this paragraph before the numbers.** Three framing facts, two of which cut
against us, belong here rather than in an appendix.

1. **84 of 426,384 is an exact count**, not an estimate. Resampling intervals appear
   in §10 and describe robustness to this graph's composition only.
2. **One of our screens is definition-dependent, and the clean version is not the
   registered one.** The exploratory screen "a perturbation off the static optimum
   cannot cause a switch" is perfect — **0 of 423,932** — under the definition we
   *implemented*, which reads "off the **perturbed** graph's static optimum". The
   preregistration words it against **the entry's baseline route** (§B9 item 8), and
   under that wording the separation **fails**: 64 of 84 switches are on-route and
   **20 of 424,440 off-route cases do switch**. Both are reported in §9.5; the
   deviation is D1 in §10.4. The clean number is the one most likely to be quoted, so
   we state here that it is attached to the definition we did not register.
3. **The primary registered hypothesis was not supported, by a design that could not
   have resolved the effect it tested** (§10.2).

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

The 17 with `R = 0` are invariant **by theorem** (§9.5). The interesting cases are the
7 with positive repeat mass that *still* do not move: for them, invariance is a fact
about the competing routes, not a triviality. That is what the census is for.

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
| Wall time | **1.991 h**; 395.97 ms mean, 554.0 ms max per configuration (two full searches plus grid and reference work — not one search; §6.4) |

### 9.3 Main result

> **Finding 2 — the controlled boundary.** Over the preregistered interval
> `k ∈ (1, 2]`, the history-aware optimum differs from the static one in
> **84 of 426,384 pairs**, an exact count over a complete enumeration.

**It is a bounded effect, not merely a small one.** Same definition, same denominator,
at every `K`:

| `K` | switches | / 426,384 | rate |
|---|---|---|---|
| 1.2 | 31 | 426,384 | 0.00727 % |
| 1.5 | 58 | 426,384 | 0.01360 % |
| **2.0 (primary)** | **84** | **426,384** | **0.01970 %** |
| 3.0 | 90 | 426,384 | 0.02111 % |
| 5.0 | 94 | 426,384 | 0.02205 % |

Every row uses the identical switch definition and the identical 426,384 denominator;
the only thing that varies is the top of the penalty interval. The switch **sets are
strictly nested** — verified, **0 violations** — as affinity with `ΔR < 0` requires:
once `ΔC(k)` turns negative it stays negative. **So this is one monotone
penalty-sensitivity function and not two competing estimates of one rate**, and 84 is
**the count for `(1, 2]`** rather than a total over all intervals. Quadrupling `K` from
1.2 to 5 only triples the count. **[Figure C1]**

**The rate at four different units**, because a percentage without its denominator is
not a result:

| Unit | numerator / denominator | rate |
|---|---|---|
| (configuration, principal) pair | 84 / 426,384 | **0.0197 %** |
| configuration (any principal switches) | 76 / 17,766 | 0.428 % |
| cone edge | 24 / 658 | 3.65 % |
| principal | 5 / 24 | 20.8 % |

These four are **not interchangeable**. They differ by up to three orders of magnitude
because their denominators count different things, and any comparison between a rate
in this paper and a rate elsewhere must match the unit first.

**Zero ties.** The protocol reserved a tie outcome so a deterministic tie-break could
not be reported as a switch. It is **empty**: 0 of 426,384. All 84 are strict cost
improvements, so on this collection route-identity change and optimal-cost change
coincide — **measured, not assumed**, and the certificate does not depend on it
(§7.3).

#### Finding 3 — concentration is not the explanation

The obvious alternative story is that the graph is too uniform to respond to anything:
83.6 % of the expansion view's walkable edges share one weight. The census refutes it.

| Contrast | Definition | count / 426,384 |
|---|---|---|
| **Static sensitivity** | perturbed `k=1` optimum ≠ **unperturbed** baseline route | **2,637** (0.6185 %) |
| **History sensitivity** | perturbed `k=2` optimum ≠ perturbed `k=1` optimum | **84** (0.0197 %) |

The graph is responsive; the history term is what is not.

**These are two different contrasts and the ratio between them is not the statistic to
quote.** The static contrast varies the *graph* at fixed `k`; the history contrast
varies `k` on a fixed *graph*. Dividing one by the other gives 31.4, and that number
compares unlike things: it is **not** a measurement that the history-aware planner is
31× less perturbation-sensitive. The matched contrast is available, and it both
corrects the ratio and sharpens the finding:

| | route unchanged by `k` | route changed by `k` |
|---|---|---|
| static optimum **unmoved** by the perturbation | 423,747 | **0** |
| static optimum **moved** by the perturbation | 2,553 | **84** |

- **All 84 history switches occur among the 2,637 pairs whose static optimum the
  perturbation had already moved.** **Zero of 423,747** pairs with an unmoved static
  optimum switch.
- Holding the contrast fixed — "did this perturbation move *this* planner's route?" —
  the perturbation moves the static optimum in **2,637** pairs and the history-aware
  optimum in **2,553 to 2,637** of the same pairs, depending on whether a pair whose
  route moved only because the static route moved is counted. **The two planners are
  therefore equally perturbation-sensitive, to within 3.2 %.** The repeat penalty
  barely changes *which* perturbations matter. It changes *which route is chosen* in
  84 of them.

**What changes between the two contrasts, precisely.** The unmatched ratio asks two
different questions and attributes the difference in answers to the planner. The
matched contrast asks one question of both planners. Under the matched contrast the
apparent 31× robustness advantage **disappears** — and we do not claim the converse
either: equal sensitivity on *this* perturbation class and *this* collection is not
evidence that the two planners behave equivalently in general, and nothing here
licenses that reading.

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
privileged group, immediately followed by an ACL write. Retyping the `MemberOf` into an
ACL type collapses two hops into one category and **creates repeat mass where there was
none**, which is precisely the `ΔR < 0` trade read backwards. **[Figure C3]**

### 9.5 The one-solve screen, and the companion claim that fails

#### 9.5.1 The proved screen

**Theorem.** Let the feasible set be independent of `k`, let
`C_k(P) = B(P) + (k−1)R(P)` with `R(P) ≥ 0`, and let `P*` minimise `B`. **If
`R(P*) = 0` then `P*` minimises `C_k` for every `k ≥ 1`.**

*Proof.* For any feasible `Q` and any `k ≥ 1`:
`C_k(P*) = B(P*) ≤ B(Q) ≤ B(Q) + (k−1)R(Q) = C_k(Q)`, the first inequality because
`P*` minimises `B`, the second because `k − 1 ≥ 0` and `R(Q) ≥ 0`. ∎

Five assumptions, each checked against the implementation rather than assumed:

| | Assumption | Holds here |
|---|---|---|
| A1 | cost is affine in `k` | **yes** — §5.4, no ceiling clamp, set-of-bits summary; verified numerically on 24/24 routes and 426,384 pairs |
| A2 | `R(P) ≥ 0` for every path | **yes** — `R` sums static weights of repeat edges and the weight floor is 0.1 > 0 |
| A3 | `k ≥ 1` | **yes** by construction |
| A4 | the feasible set does not depend on `k` | **yes, and not automatically** — feasibility is a hop bound and hop count is `k`-independent. A cost-dependent budget would break the proof, because a route could be feasible at one `k` and not another. This is the non-obvious assumption and it is the one a reader should check first when porting the screen. |
| A5 | `P*` is a `k = 1` optimum | **yes** by construction of the screen |

**Scope.** The theorem is a statement about one graph and one cost form. It is
independent of any perturbation class, so it holds for every pair in the census and for
any other graph satisfying A1–A5.

| Property | Status |
|---|---|
| Sufficient for cost-invariance over all `k ≥ 1` | **proved** |
| Necessary | **no** — all 7 principals with `R(P*) > 0` are nonetheless invariant over the measured interval |
| Certifies route *identity* | **no** — cost only (§7.3) |
| Cost to evaluate | **`O(\|P\|)` from the static solution. No extra search.** |
| Fires on the unperturbed graph | **17 of 24 principals (70.8 %)** |
| Fires across the census | **301,518 of 426,384 pairs (70.72 %)** |

**What it saves, exactly.** Answering "does history matter here?" naïvely needs **two**
exact augmented searches, at `k = 1` and `k = K`. When the screen fires it needs
**one** — the `k = 1` solve a static planner runs anyway — so the *marginal* cost of
the question is **eliminated**, at `O(|P|)` for computing `R` from a path already in
hand (at most 9 edges here). When it does not fire there is **no saving at all** and
the full `|V| · 2^C · H` search stands. On this census that is a saving in 70.7 % of
instances with **no risk of a wrong answer**, because the condition is proved
sufficient and not merely observed.

**The census's 0 / 301,518 in the `R = 0` stratum is a correctness check at scale, not
a discovery.** It is **entailed** by the theorem. Its value is that a search bug would
have had 301,518 independent opportunities to show up and did not.

#### 9.5.2 The companion claim is not a theorem, and it fails in our own data first

It is tempting to add a second screen: *a perturbation off the static optimum cannot
cause a switch.* We do not make that claim. The decisive evidence is **in this
census**, not in a construction.

**Twenty real counterexamples.** Under the **preregistered** wording — the retyped edge
on the *entry's unperturbed baseline route* — the separation fails:

| Definition of "the retyped edge lies on the route" | On-route switches | Off-route switches |
|---|---|---|
| **As implemented** — edge ∈ the **perturbed** graph's `k=1` optimum | **84 / 2,452** | **0 / 423,932** |
| **As preregistered** — edge ∈ the **unperturbed baseline** route | **64 / 1,944** | **20 / 424,440** |

Under the registered reading, **20 switches occur with the retyped edge off the route**,
so the registered screen is not a screen at all. These 20 are counterexamples drawn
from the experiment the hypothesis was registered against, which is the strongest form
such a refutation can take; a synthetic instance could only show the claim is not
*necessarily* true. This is deviation **D1** (§10.4), and it is stated in §9's opening
paragraph because the clean "0 of 423,932" is the most quotable number here and it
belongs to the definition we did not register.

**Why the census nevertheless sees 0 / 423,932 under the implemented definition.** The
explanation is specific, and it is the actual scientific content: on this collection
the **unperturbed** optimum is already history-invariant for all 24 principals over
`k ∈ (1, 2]` and well beyond. A switch must therefore be *created* by the perturbation,
and creating one requires changing the relative `(B, R)` profile of the incumbent route
against a competitor — which on this graph only happens when the perturbation touches
the incumbent. The cross-tabulation in §9.3 says the same thing from the other side.
So the perfect separation is an **empirical regularity of this collection under
single-edge retypes**, with a stated mechanism, and not a property of the model.

**And it is not a theorem even under the implemented definition.**[^ce] Six nodes, five
edges, this paper's own weights and cost function:

```
P (static optimum):  N0 --GenericWrite--> N1 --GenericWrite--> N2     B = 8.0,  R = 4.0
Q (alternative)   :  N0 --GenericWrite--> N3 --DCSync-------->  N2    B = 10.5, R = 0.0
D (retyped edge)  :  N4 --MemberOf------> N5        — on neither route
```

`ΔB = +2.5`, `ΔR = −4.0`, so `k* = 1 − 2.5/(−4.0) = 1.625`. Executed: the optimum is
`(GenericWrite, GenericWrite)` at `k = 1.0`, `1.5` and `1.625` (a tie at `k*`, where the
deterministic tie-break keeps the incumbent) and `(GenericWrite, DCSync)` at `k = 1.7`
and `k = 2.0` — while the retyped edge is on neither compared route. **So "retyped edge
off the static optimum ⟹ no history switch" is false in general**, and we reject the
universal form of the claim.

The instance's limit is worth stating, because it is why it is a footnote and the 20
are the headline: its *baseline* is already history-sensitive, so the perturbation is
incidental to the switch rather than its cause. It refutes the claim as a universal
statement. It does not refute the claim a careful reader would actually make, and the
20 registered-definition counterexamples do.

[^ce]: This instance and the certificate instance in §7.3 share a construction
pattern — two routes, one carrying repeat mass and one not, crossing at a `k*` the
affine form predicts — because that is the only way to make either point under an
affine cost. They are **not independent evidence**: they are the same algebra
instantiated at different weights for different claims (§7.3: `k* = 2.1`, cost-invariant
but route-unstable; here: `k* = 1.625`, a switch caused by nothing on either route). We
present them as two instances of one mechanism, which is what they are. The 20
counterexamples in §9.5.2 are independent of both, being real census outcomes.

### 9.6 Certificate validation

| Component | Population | Verification | Outcome |
|---|---:|---|---|
| Certificate predictions | 426,384 | false-invariant certifications | **0** |
| Pairs certified cost-invariant over `[1,2]` | 426,300 | — (complement = the 84 switches) | — |
| Positive control | 84 | independent reference must detect known switches | **84 / 84** |
| Interior `k`-grid, 15 points | 2,084 graded pairs | grid-unsound cases | **0** |
| Independent search, **switches** | 84 | disagreement with the production optimum | **0** |
| **Independent search, non-switch endpoints** | **426,300** | search at `k = 1` **and** `k = 2` | **0 disagreements** |
| **Endpoint solves behind that row** | **852,600** | feasibility, optimal cost, route class, certificate flag | **0 disagreements** |
| **Interior solves, sampled** | **837** (279 pairs × 3 `k`, 99 cells) | search at `k ∈ {1.25, 1.5, 1.75}` | **0 disagreements** |
| **Affine reconstruction, search-free** | **426,300** | `B + (K−1)R` against the stored optimum | max error **7.11 × 10⁻¹⁵** |

> **Finding 4.** The certificate made 426,384 falsifiable predictions and was wrong
> none of the time; it agreed with a 15-point `k`-grid on every graded pair, with a
> structurally different reference search on every switch, and — **new in this
> revision** — with that same reference on **every one of the 426,300 pairs it
> certifies**, at both interval endpoints. **H-B4 supported.**

**Three different kinds of claim sit in that table, and conflating them would
overstate the result.** They are, in order of strength of coverage:

1. **Exhaustive independent endpoint verification.** Every certified pair, re-solved
   at `k = 1` and `k = 2`. This is complete: 426,300 of 426,300.
2. **Mathematical interval certification.** That the `k = 1` optimum is also optimal
   *between* the endpoints is a consequence of the affine form (§7.1) under its stated
   assumptions, not a measurement.
3. **Sampled interior numerical checks.** 837 solves at interior `k` over 279 pairs,
   which test (2) empirically where it does work, on a deterministic stratified
   selection covering all 24 principals, both strata, on- and off-route perturbed
   edges, and both `R(P*) = 0` (175) and `R(P*) > 0` (104) pairs.

**We do not claim that every non-switch pair was independently solved at every
intermediate `k`.** It was not, and nothing here requires it to have been.

Coverage of the exhaustive row, for completeness: all **17,766** configurations, all
**24** principals, both strata (within-modal 128,747, across-modal 297,553),
on-route **2,368** and off-route **423,932** perturbed edges, and both certificate
conditions — `R(P*) = 0` on **301,518** pairs and `R(P*) > 0` on **124,782**.

**One result worth stating because the opposite would have weakened the route-level
claim.** On all 426,300 pairs the two implementations did not merely agree on cost
while choosing different witnesses: **0** pairs returned co-optimal routes of
differing relationship-type sequence. Had that count been large, route-level agreement
would have been much weaker evidence than cost-level agreement, since two correct
searches may legitimately disagree about which of several equal-cost routes to return.

#### 9.6.1 What `ΔR = 0` does and does not mean, and the pairs that switch above the interval

`ΔB`, `ΔR` and `k*` are properties of a **specific pair of routes**, and in the census
that pair is fixed: the `k = 1` optimum `P*₁` against the `k = K` optimum `P*_K` **of
the same perturbed graph**, at the registered primary `K = 2`. Two consequences, both
verified directly from the raw pairs:

- For every one of the 426,300 non-switch pairs, `ΔB = ΔR = 0` **exactly, and
  identically zero with no other value present**. This is *forced*, not observed:
  `route_change = 0` means the two endpoint optima have the same relationship-type
  sequence, and `B` and `R` are functions of that sequence alone. It is a tautology and
  carries no information about the graph. **It is emphatically not** a finding that
  these pairs have no `k`-sensitive alternative route.
- Taking `ΔR = 0` to mean the latter would be wrong, and the census already contains
  the counterexamples. **10 of the 426,300 pairs switch at a higher penalty**: 6 at
  `k = 3` and 10 at `k = 5`, which is exactly the nested series 84 → 90 → 94. We
  re-solved all 10 with the independent reference and computed the crossover against
  the correct route pair — `P*₁` against the optimum at that `k`, not against `P*_2`:

  | pairs | entries | `ΔB` | `ΔR` | `k*` | switches at |
  |---:|---|---:|---:|---:|---|
  | 6 | `VAGRANT@ESSOS.LOCAL` | +0.3 | −0.2 | **2.5** | `k = 3`, `k = 5` |
  | 4 | `VAGRANT@SEVENKINGDOMS.LOCAL` | +0.3 | −0.1 | **4.0** | `k = 5` only |

  In each case `P*₁` carries repeat mass (`R = 0.2` and `R = 0.1` respectively, from a
  repeated `MemberOf`) and the competitor is a flat `R = 0` route of base cost 4.1. The
  two lines cross at `k* = 1 − ΔB/ΔR`, which is **2.5** and **4.0** — both **strictly
  above the registered interval's top**. The 6/10 split is not an extra fact: it
  follows from the two crossovers, since `2.5 < 3` and `3 < 4.0 ≤ 5`.

**So the certificate is not contradicted; its scope simply ends where it says it ends.**
`certified` is evaluated at `K = 2` and certifies `[1, 2]`. In all 10 cases `P*₁` is
genuinely optimal throughout `[1, 2]` — the independent reference confirms the same
route and the same cost at `k = 2` — and loses optimality only above it. This is §7.2's
"nothing beyond `[1, K]`" turned from a caveat into a measurement.

**Therefore "non-switching" is never stated in this paper without its penalty
interval.** Every count in §9.3 and every certification in this section is scoped to
`k ∈ (1, 2]`.

### 9.7 Hop bound and the dominance rule

Maximum route length across the census: **9 hops at `k = 1` and 9 at `k = 2`**, against
`H = 20`. **The bound never bound**, so Pareto `(cost, hops)` dominance and cost-only
dominance return identical answers on all 426,384 pairs, and the observed Pareto fronts
never exceeded 2 labels (§6.4). The Pareto rule remains necessary in general — §6.3's
counterexample stands — and the census is evidence about this graph, not about the
rule.

### 9.8 Hypothesis outcomes

| | Statement | Result |
|---|---|---|
| **H-B1** | pair-level rate < 5 % | **Supported, and uninformative by construction.** The observed rate is 0.0197 %, ~250× below the threshold, which no plausible outcome of this design would have exceeded. It is reported for completeness and **is not counted among the paper's supported predictions.** |
| **H-B2** (primary) | within-modal ≥ across-modal | **NOT SUPPORTED**, by a design that could not have resolved the effect. §10.2. |
| **H-B3** | `ΔR < 0` and `k* ∈ (1,K]` for every switch | **`ΔR < 0`: 84/84.** `k*`: **literal 83/84**, substantive 84/84. §10.3. |
| **H-B4** | 0 false-invariant | **Supported.** 0 / 426,384, and in this revision the certified population itself — all 426,300 pairs — was independently re-solved at both interval endpoints with 0 disagreements. §9.6. |

---

## 10. Statistical analysis

### 10.1 The census is exhaustive; the inference is not

**84 / 426,384 is an exact count over a complete enumeration of a finite space.** It
carries no sampling uncertainty. What *is* uncertain is how it would move if this graph
contained different edges and principals, and that is all our intervals estimate. None
of them is a statement about another organisation's directory.

The design is **fully crossed and exactly balanced**: 658 edges × 24 principals, 27
pairs per cell, **648 pairs per edge** for all 658 edges, 17,766 per principal —
verified, the set of cell sizes has cardinality one. Dependence runs four ways: shared
perturbation (24 outcomes per configuration), shared principal (17,766 per principal),
shared substrate (17,766 graphs each one edge from one original), and **outcome
concentration** — one edge carries 18 of 84 switches (21.4 %), the top three carry
45.2 %, and one principal carries 54.8 %.

**The headline interval is the crossed one.** We lead with it because the design has two
margins and the registered scheme resamples one:

| Resampling scheme | 95 % interval for the pair-level rate | width |
|---|---|---|
| **Crossed — edges and principals, R = 2,000 (headline, post-hoc)** | **[0.00093 %, 0.05582 %]** | **5.489 × 10⁻⁴** |
| Principal clusters (24), R = 10,000 | [0.00375 %, 0.04503 %] | 4.128 × 10⁻⁴ |
| **Edge clusters — what we preregistered, R = 10,000** | **[0.00844 %, 0.03377 %]** | 2.533 × 10⁻⁴ |
| Wilson (ignores clustering) | [0.01591 %, 0.02439 %] | 8.473 × 10⁻⁵ |

**All four describe the same exact count under four different resampling schemes, and
their widths differ because the schemes treat different margins as random.** Wilson
treats every pair as independent, which this design is not. The registered
edge-clustered interval treats the 24 principals as a fixed population, which they are
not — a different directory has different principals, and 54.8 % of the outcome sits in
one of them. The crossed scheme resamples both margins, which matches the design, and
is **2.17× wider** than the registered interval, with a lower bound two orders of
magnitude below the point estimate.

**So we consider the registered interval too narrow for a crossed design, and we say so
rather than leading with it.** It is correctly computed and correctly labelled, and it
is **2.99× wider than Wilson** (implied design effect ≈ 8.9), so clustering is doing
real work — it simply is not doing all of it. The registered interval remains the
registered one and the preregistration is not retrofitted (D3, §10.4); the crossed
interval is **post-hoc robustness** and is labelled as such everywhere it appears.
*(r1 reported the crossed interval at R = 400 as an order-of-magnitude check with
visible Monte Carlo error. Raised to R = 2,000 here; the upper bound and width moved by
under 6 %, the lower bound from 4.6 × 10⁻⁶ to 9.3 × 10⁻⁶, and the caveat is withdrawn.)*

**Every scheme puts the rate below 0.06 %**, which is the claim, and no scheme licenses
a statement about another organisation's directory.

### 10.2 The primary test

Registered statistic: per edge `e`, within-modal rate `w_e` and across-modal rate
`a_e`, all principals pooled; statistic `mean_e(w_e − a_e)` over all **658 edges**;
exact two-sided sign test on the subset of edges where `w_e ≠ a_e`; paired cluster
bootstrap.

| | |
|---|---|
| Edges in the paired statistic | **658** |
| Mean paired difference | **+9.9567 × 10⁻⁵** |
| Paired cluster bootstrap 95 % CI | **[−2.81 × 10⁻⁵, +2.638 × 10⁻⁴]** — includes 0 |
| Exact two-sided sign test | **p = 0.0639** |
| Edges entering the sign test = **discordant edges** (`w_e ≠ a_e`) | **24** |
| … of which within > across | **7** |
| … of which across > within | **17** |
| Edges with `w_e = a_e`, excluded from the sign test | **634** |

**The `24` here is the number of discordant edges, not a sample size**, and it must
never be read beside the 658 as though the design had 24 units. 658 edges are compared;
634 of them produce no difference to sign; 24 are informative for the sign test, of
which 7 point one way and 17 the other.

**The two registered summaries disagree in sign, and the reason is a stratum-size
asymmetry that does not contradict the design's balance.** Both statements are true and
both are verified:

- **Every edge has exactly 648 configurations.** The design is balanced.
- **The within/across split *inside* each edge is not 1:1, and cannot be**, because the
  retype universe has 9 within-modal and 19 across-modal types, and the edge's own type
  is excluded from its own alternatives. Verified exactly: the **556** cone edges whose
  own type prices at the modal 4.0 have `8 × 24 = 192` within-modal and `19 × 24 = 456`
  across-modal configurations; the **102** whose own type does not have
  `9 × 24 = 216` and `18 × 24 = 432`. Both split 648.

So one within-modal switch moves `w_e` by ≈ +0.0052 while one across-modal switch moves
`a_e` by ≈ −0.0022. Measured: the 7 positive differences average **+0.0156**, the 17
negative ones **−0.0026**. The **mean** is magnitude-driven and leans within-modal; the
**sign test** is count-driven and leans across-modal. This is not bias — both rates are
unbiased for their stratum — but with an effect this small and this concentrated the
two summaries legitimately diverge. There is no contradiction between "balanced,
648 per edge" and "192 vs 456 per edge": the first is the total, the second the stratum
split within it.

**Effect size**, which is more informative than either summary:

| | |
|---|---|
| Within-modal | **37 / 128,784 = 2.873 × 10⁻⁴** |
| Across-modal | **47 / 297,600 = 1.579 × 10⁻⁴** |
| **Risk difference** | **+1.294 × 10⁻⁴**, 95 % CI **[−1.98 × 10⁻⁵, +3.22 × 10⁻⁴]** |
| Risk ratio | 1.82 |

> **H-B2 is NOT SUPPORTED.** The registered test does not reach significance, and the
> registered and post-hoc intervals both include zero. **The stratum comparison is
> inconclusive and no mechanism claim rests on it.** The mechanism claim rests on §9.4,
> which measures `ΔR` directly rather than through a stratum proxy.

**And the stronger, more useful statement: this design could not have resolved the
effect it was registered to test.** 84 events spread over 658 clusters, with one
cluster holding 21.4 % of them and one principal 54.8 %, leaves the sign test with 24
informative units. **No power or minimum-detectable-effect calculation was
preregistered**, and had one been computed it would have shown that a risk ratio of
1.8 at these event counts was out of reach. "Not supported" is therefore the correct
report, but "inconclusive" understates it: the appropriate conclusion is that **H-B2
was untestable as designed**, which is a statement about the design and not about the
hypothesis.

We decline the available overclaims: p = 0.064 is not "marginally significant",
17-vs-7 is not "a trend", and a risk ratio of 1.8 on 84 events in 24 discordant edges
is not an effect this design resolves. The preregistration's interpretation table has
**no branch** for the outcome observed, and we apply the conservative reading and
record that gap (D2) rather than choosing the nearest convenient branch.

**For a replication**: equalise the retype universe across strata (9 within-modal vs 19
across-modal types produced the 192-vs-456 asymmetry), register a count-based statistic
so the primary summary and the primary test cannot diverge, and compute the
minimum detectable effect before freezing the protocol.

### 10.3 H-B3's boundary case

One switch has `ΔB = 0.0`, `ΔR = −4.0`, hence `k* = 1.0` exactly — outside the
registered **open**-below interval `(1, 2]`. Verified directly: `k* = 1.0` appears
exactly once among the 84.

- **Literal:** the hypothesis fails, 83/84.
- **Substantive:** `ΔB = 0` with `ΔR < 0` means the alternative is no worse at `k = 1`
  and strictly better for every `k > 1` — it wins on **more** of the interval than the
  hypothesis anticipated. The hypothesis's phrasing excluded its own strongest case.
- **Theoretical:** `k* = 1` is the degenerate boundary of `ΔC(k) = ΔB + (k−1)ΔR`; the
  deterministic tie-break keeps the incumbent at exactly `k = 1`, which is why the pair
  registers at `k = 2`. A measure-zero tie-breaking artefact, not a substantive
  exception.

The preregistration is **not edited**. The result is reported as literal 83/84 and
substantive 84/84, with the reason.

### 10.4 Deviations from the registered protocol

| | Deviation | Effect |
|---|---|---|
| D1 | The exploratory on-route screen was registered against the *baseline* route and implemented against the *perturbed* static optimum. | **Material.** Both reported (§9, opening; §9.5.2): 64/84 vs 84/84, and 20 off-route switches under the registered reading. |
| D2 | The interpretation table has no branch for the observed H-B2 outcome. | Conservative reading applied; no mechanism claim drawn. |
| D3 | A crossed bootstrap was added post-hoc and is now the paper's headline interval. | Robustness only; **registered interval unchanged and still reported**. The preregistration is not retrofitted. |
| D4 | A pooled risk difference was added as the lead effect size. | Within the registered plan's effect-size item. |
| D5 | H-B3 reported as literal 83/84 and substantive 84/84. | Hypothesis text unchanged. |

---

## 11. Discussion

**The research question, answered directly.** History-dependent detection cost changes
the optimal route when, and essentially only when, the static optimum already repeats a
technique category **and** the change in the graph touches that optimum — and even then
only when the alternative trades base cost for repeat mass (`ΔB ≥ 0`, `ΔR < 0`) with a
crossover below the operating `k`. On this collection those conditions co-occur in 84 of
426,384 single-edge cases, and the first of them is checkable: an `O(|P|)` test on the
static solution, **proved sufficient** for invariance when it holds.

**Why static route changes are so much more frequent.** A retype changes an edge's
weight directly, and the static optimum is a sum of weights, so a perturbation on or
near the optimum perturbs the objective immediately — 2,637 times. The history term is a
*second-order* effect: it changes only the pricing of *repeats*, so it can only move the
answer where the route structure already creates repetition. With a maximum route length
of 9 hops over 10 categories, most optima simply have no repeats. This is also where our
result connects to [5]'s independent observation that practical AD attack graphs have
short maximum path length: **short routes starve the history term of the repetition it
needs to matter.** That is a structural reason to expect the finding to recur on other
short-path directories — a hypothesis, not a result.

**Why switching is concentrated.** 54.8 % of switches belong to one principal and 45.2 %
to three edges. The implicated structure is a `MemberOf` into a privileged group followed
by an ACL write; retyping the membership into an ACL type fuses two categories into one
and manufactures repeat mass. So the regions where history matters are identifiable **by
structure**, not only by statistics — which is the practically useful part of a negative
result.

**What path-level quantities explain that graph-level ones do not.** Graph-wide
concentration (83.6 % modal share, HHI 0.72 on the expansion view) is an aggregate and
predicts nothing here: the same graph that looks uniform responds 2,637 times to the same
perturbations. `B(P)`, `R(P)`, `ΔB` and `ΔR` are the quantities with explanatory power,
and `R(P*)` in particular is the one a practitioner can compute for free. **A reader who
wants to know whether this applies to their directory should compute `R` of their static
optima — not their weight histogram.**

**What the certificate provides.** Not a theorem; a cheap and falsifiable prediction. Two
solves replace an `M`-point grid, and 426,384 opportunities to be wrong produced zero
false-invariant results. That is what makes the negative finding auditable rather than
asserted: a reader can check any pair. Within this experiment it banked no saving
(§7.3); its value is to a practitioner choosing `k`.

**What this means for adaptive planning.** On a graph of this shape, a static weighted
planner is a very good approximation to a history-aware one, and the screen tells you in
advance when it is exactly right. The engineering recommendation is therefore
**conditional, which is the honest form**: compute the static optimum, check `R`; if it is
zero you are done, provably; if it is positive, and the directory is one where short
privileged-group→ACL chains are common, the history-aware search may repay its `2^C`
state blow-up.

**Why it may come out differently elsewhere.** Longer routes give more chance to repeat;
a flatter weight distribution changes which alternatives are close enough for `ΔB` to be
small; a finer technique partition creates fewer repeats per route; a directory with more
delegation or certificate paths has more categories in play; and a larger `k`,
representing a defender who correlates aggressively, moves more cases — though here the
effect saturates by `k = 2`, and `k = 5` adds only 10 cases to 84. We cannot resolve which
of these dominates from one collection, and we do not try.

---

## 12. Limitations

Stated here, in full, rather than distributed through the prose. The first is the
biggest; the third is new in this revision and is the one a detection engineer should
read first.

1. **One collection.** One sanitized GOADv2 lab graph: 783 nodes, 5,825 relationships.
   Every number is a property of it. We have **no second organisation and no second
   graph**, and that is the single biggest limitation of this paper. Everything here
   could differ on a 50,000-object production directory and we cannot say otherwise.
2. **The detection weights are modelled, not calibrated.** They are proposed costs
   traced to a named technique or detection rule. **No calibration against observed SOC
   detection probability exists.** Nothing here measures how likely an attacker is to be
   caught, and no number in this paper describes the performance of any real SOC.
3. **Robustness to the weight *values* and to the category partition is UNTESTED, and
   the result may be an artifact of either.** This is distinct from the `k` sensitivity
   grid in §9.3, which varies the penalty multiplier while holding the table fixed. Two
   specific exposures, quantified rather than asserted:
   - **Weight values.** 4,687 of the expansion view's 5,608 walkable edges price at
     exactly 4.0. Whether `GenericAll`, `GenericWrite`, `WriteDacl` and `WriteOwner`
     genuinely share a detection signature, or were collapsed for lack of
     distinguishing telemetry, is not established here — and it is the most interesting
     question a detection engineer would ask of this work. Worse for us: **32 of the 84
     switches involve a relationship type whose weight is unsourced**, 73 of 84 involve
     a type whose sourced weight carries no ATT&CK technique ID, and 66 of 84 involve a
     type with at least one `NONE_FOUND` telemetry half. The `ΔB`/`ΔR` trade that
     explains all 84 could therefore be a property of the table rather than of the
     directory.
   - **Category partition.** All ACL writes are one category, so a route doing
     `GenericWrite` then `WriteDacl` pays the repeat penalty as though it had done the
     same thing twice — while in practice those fire different Sigma rules on different
     object classes. **Likely direction of effect:** a finer partition creates more
     distinct categories and therefore *fewer* repeats per route, which would push `R`
     toward zero, make the proved screen fire more often, and reduce the switch count
     below 84. A coarser partition would do the reverse. The sign is predictable; the
     magnitude is not, and the ceiling on the state space (`2^C`) moves with it.

   **A weight-perturbation sweep and a partition-refinement sweep are the two
   experiments that would settle this. Neither was run, and we do not claim robustness
   we have not measured.** Both are named as future work in §12.12.
4. **The weight table is incomplete and unevenly evidenced.** 12 of 35 types are
   unsourced, and two of those carry edges here (`AddKeyCredentialLink` 66,
   `ReadGMSAPassword` 1). Of the 23 sourced, only **14** map to an ATT&CK technique,
   and **18** have at least one telemetry half recorded as `NONE_FOUND`. For most
   sourced weights the evidential basis is **one-sided** (§5.2).
5. **Single-edge retypes are not real graph evolution.** Directories change by adding
   and removing principals, group memberships and ACLs — not by relabelling one edge.
   The perturbation isolates the cost model deliberately, and the price is that it does
   not model how directories actually drift.
6. **The result is specific to this history model and penalty form.** A set-of-bits
   summary and a proportional repeat multiplier. A per-technique count or a saturating
   penalty breaks affinity and invalidates both the certificate and the screen.
7. **Pairs are statistically dependent.** 426,384 is not a sample size. The design is
   crossed over 658 edges and 24 principals, and the registered interval resamples one
   margin; resampling both roughly doubles it (§10.1).
8. **Outcome concentration.** One principal accounts for 54.8 % of switches and one edge
   for 21.4 %. The aggregate rate is driven by a handful of structures.
9. **The findings say nothing about whether real attackers would evade detection.** The
   model has no defender, no alert threshold, no analyst and no time (§5.1).
10. **Registered predictions that were not supported remain disclosed.** H-B2 not
    supported, and the design could not have resolved it; H-B3 literally 83/84; D1's
    definition mismatch materially changes the on-route screening claim; the
    interpretation table had no branch for the observed primary outcome; H-B1 could not
    have failed.
11. **The independent reference check is now complete at the interval endpoints, and
    bounded in three specific ways.** r2 recorded this as an open check; it has been
    done (§6.5, §9.6). What is settled: **all 426,300** certified pairs were re-solved
    by the structurally different search at `k = 1` and `k = 2`, 852,600 solves, 0
    disagreements, with a positive control establishing the reference detects 84/84
    known switches. What remains bounded:
    - **Interior `k` coverage is a sample, not a census** — 837 solves over 279 pairs
      and 99 strata cells, plus the earlier 15-point grid over 2,084 pairs. Interior
      optimality elsewhere rests on the affine argument of §7.1, not on a solve.
    - **The objective and the taxonomy are shared** by both implementations
      (graph parsing, `category_of`, `history_cost_fn`). A common error in the cost
      model or the category partition would be reproduced identically and would pass
      every check. This limitation is *not* reduced by the validation passing; it is
      precisely what the validation cannot see, and it is the same exposure as
      limitation 3.
    - **One collection.** Unchanged. Agreement between two searches on one graph says
      nothing about another directory.

    The completed check strengthens C3 and **nothing else**. No other limitation in
    this list is weakened by it.
12. **`k` is a free parameter.** We report a sensitivity grid rather than a justified
    value. There is no empirical basis for any particular `k`, and the paper's claims
    are stated over intervals for that reason.
13. **Tier-0 is a choice.** 8 targets by well-known RID; DC computer objects are
    derivable and deliberately excluded, which would add 3 targets and change every
    route.

**Future work, in the order it would raise the paper's ceiling.** A **second real
collection** — the only item that changes what can be claimed rather than how
confidently. Then the **weight-perturbation sweep** and the **category-partition
refinement** of limitation 3 — now the largest open item, since the non-switch
reference check of r2's limitation 11 is done. Then exhaustive rather than sampled
interior-`k` verification, which is the smallest of the three and the least likely to
change anything.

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
| Independent reference search | `tools/validate_non_switch_reference.py`, SHA-256 `1e063c4b6554463e677710e455423bde1d13dba3be4fe2437302eb7142dd098b` |
| Interior-`k` driver | `tools/validate_non_switch_interior.py`, SHA-256 `b3cba248b14d062d8f1ef1d945b0af7a5ed02ad12f2e9f5fb045a82bc541a157` |
| Resume/parallel driver | `tools/validate_non_switch_resume.py`, SHA-256 `94954be4afe74773f03ee19dceac9ec146fab21309ed81dae7ae198f81fc042e` |
| Validation raw output | `validation_rows_exhaustive_part1.jsonl.gz` (178,333 rows, SHA-256 `e37d05b7…`), `…_part2.jsonl.gz` (247,967 rows, `aee4d407…`), `validation_rows_interior.jsonl.gz` (279 rows, `32070ea3…`) |
| Validation summaries | `validation_summary_exhaustive.json` (`a36a1192…`), `validation_summary_interior.json` (`c6f2b5b8…`) |
| Validation selection seed | 20261129 (interior-`k` stratified selection only; the exhaustive pass has no selection) |
| Validation environment | Python 3.13.11, Windows 11, AMD64 |
| Full validation record | `15_NON_SWITCH_REFERENCE_VALIDATION.md` |

**The non-switch validation was not one uninterrupted run, and the record says so.**
Its first execution was single-process and was interrupted after **178,333** of the
426,300 pairs, leaving a truncated gzip tail but no unparsable row. The remaining
**247,967** pairs were completed by a separate resume driver on 12 worker processes.
Three facts make the two shards countable as one population:

- **The reference search itself was not modified between the two executions.** It was
  *imported* by the resume driver rather than edited, so
  `validate_non_switch_reference.py` still carries the SHA-256
  `1e063c4b6554463e677710e455423bde1d13dba3be4fe2437302eb7142dd098b` under which the
  first 178,333 rows were produced. Had resume logic been added to that file, its
  digest would no longer identify the code behind those rows.
- **The resume driver was checked against the first execution's own output** on **720
  overlapping pairs across 30 configurations**, comparing optimal costs, `B`, `R`,
  route classification and the problem list: **0 mismatches**. Without this the
  restart would be a methodological weakness rather than a bookkeeping note.
- **The two shards hold 426,300 distinct `(configuration, principal)` keys** and 0 rows
  carrying a problem, verified by recount rather than by addition.

Parallelism changes no result: each pair is an independent solve over its own in-memory
perturbed graph, work is submitted in deterministic chunk order, and no worker shares
state. Neither elapsed time (≈ 8,700 s single-process; 783.9 s on 12 workers) is a
clean timing measurement and no performance claim is made from them.

**Determinism.** Seeded RNG throughout; deterministic, `k`-independent insertion-counter
tie-breaking in every planner (§6.1); the graph is frozen to JSON and never loaded live
mid-experiment; tests run with no network, no database and no lab. Figures are
byte-reproducible but deliberately **not** digest-pinned — what is pinned is the
**numbers**, since a figure whose numbers are right is right, and a byte assertion would
fail on a plotting-library bump while proving nothing.

**Cross-version check, incidental but worth recording.** The census ran under Python
3.12.10. Every statistic in §10 was recomputed from the raw pairs under Python 3.13.11
and reproduced **exactly**, including the bootstrap intervals at the registered seed. The
analysis path imports no third-party numerical library.

**Provenance.** Experiment outputs carry a machine-readable sidecar — UTC timestamp, git
commit and dirty flag, Python and OS, dependency versions, argv, input and output
SHA-256s, and the weight-table identity — written **beside** the artifact so the payload
stays byte-comparable across runs. The sidecar records explicitly that a commit hash does
not establish which code ran if the tree was dirty; this exists because an earlier
regenerated artifact recorded one environment field and reconstructing its provenance
took a full forensic audit.

**What a reader cannot reproduce.** The perturbed graph used by an earlier experiment is
local-only and not distributed. Dependency versions for artifacts produced before the
sidecar existed are unrecoverable: the repository has no lockfile and `requirements.txt`
is minimum-pinned only.

---

## 14. Conclusion

History-dependent detection cost is **our own modelling proposal** (§1.1), and it is a
well-posed and cheaply characterised objective. Written with a proportional repeat penalty
over a set-valued history summary, it is **affine in the multiplier**, so two solves
certify optimality over an interval and a closed form says where any two routes exchange
rank.

On the collection we can freeze and hash, it also changes almost nothing. Over the
**complete** single-edge retype space and **every** route-bearing principal — 426,384
cases — the history-aware optimum differs from the static one **84 times** over
`k ∈ (1, 2]`, and 94 times at `k = 5`, with the switch sets strictly nested. The same
perturbations re-selected the static optimum 2,637 times, so this is a statement about the
history term and not about a rigid graph; and under a matched contrast the two planners
are equally sensitive to perturbation, which retires the 31× figure the unmatched ratio
suggested. Every switch trades base cost for repeat mass, every crossover lies below
`k* = 1.667`, and all 84 occur where the perturbation had already moved the static
optimum.

That yields one concrete thing a practitioner can use before committing to any of this
machinery: **compute `R` of the static optimum; if it is zero, no repeat penalty can
change the route** — proved, `O(|P|)`, and true for 17 of 24 principals here.

The certificate behind that claim is now checked where its claim lives. A structurally
different search re-solved **all 426,300** pairs the certificate declares cost-invariant
over `[1, 2]`, at both endpoints, with **0** disagreements — after a positive control
confirmed the same search detects **84 / 84** of the known switches, which an earlier
version of it did not. Its scope is also measured rather than asserted: 10 of those
pairs do switch above the interval, at `k* = 2.5` and `k* = 4.0`. What this does **not**
do is validate the weight table or the category partition, because both
implementations share them.

We report the result as negative; name the registered hypothesis it failed to support and
the design limitation that made that hypothesis untestable; name the one whose phrasing
excluded its own strongest case; report that our most quotable number is attached to a
definition we did not register, and give the 20 counterexamples in our own data that
refute the one we did; state that robustness to the weight values and to the technique
partition is untested, with 32 of the 84 switches resting on an unsourced weight; and
leave the thing that would decide generality — a second real collection — as the open item
it is.

---

## References

Each entry carries the verification level at which it was confirmed; see
`12_CITATION_AND_RELATED_WORK_AUDIT.md`. **OFFICIAL** = official proceedings or publisher
record read; **CROSSREF** = Crossref/DOI record read; **PREPRINT** = author preprint read;
**INDEX** = secondary index only. An entry at INDEX is cited for the existence of a
research direction and nothing more; no method, result or metadata beyond the index record
is asserted of it.
**[TODO(author): re-resolve every DOI at the publisher immediately before submission.]**

1. R. M. Karp and J. B. Orlin. Parametric shortest path algorithms with an application to
   cyclic staffing. *Discrete Applied Mathematics*, 3(1):37–45, 1981.
   DOI `10.1016/0166-218X(81)90026-3`. [CROSSREF, two independent catalogues]
2. N. E. Young, R. E. Tarjan, and J. B. Orlin. Faster parametric shortest path and
   minimum-balance algorithms. *Networks*, 21(2):205–221, 1991.
   DOI `10.1002/net.3230210206`; preprint arXiv:cs/0205041. [PREPRINT — no specific bound
   is attributed to it here.]
3. S. Chakraborty, E. Fischer, O. Lachish, and R. Yuster. Two-phase algorithms for the
   parametric shortest path problem. In *STACS 2010*, LIPIcs vol. 5, pp. 167–178.
   DOI `10.4230/LIPIcs.STACS.2010.2452`; preprint arXiv:1001.3749. [OFFICIAL]
4. D. Feillet, P. Dejax, M. Gendreau, and C. Gueguen. An exact algorithm for the
   elementary shortest path problem with resource constraints: application to some
   vehicle routing problems. *Networks*, 44(3):216–229, 2004. DOI `10.1002/net.20033`.
   [CROSSREF]
5. M. Guo, J. Li, A. Neumann, F. Neumann, and H. Nguyen. Practical fixed-parameter
   algorithms for defending Active Directory style attack graphs. In *AAAI 2022*,
   36(9):9360–9367. DOI `10.1609/aaai.v36i9.21167`; preprint arXiv:2112.13175. [OFFICIAL]
6. H. Q. Ngo, M. Guo, and H. X. Nguyen. Adaptive wizard for removing cross-tier
   misconfigurations in Active Directory. In *IJCAI-25*, Main Track, pp. 7661–7669, 2025.
   DOI `10.24963/ijcai.2025/852`; extended version arXiv:2505.01028. [OFFICIAL]
7. C. Sarraute, O. Buffet, and J. Hoffmann. POMDPs make better hackers: accounting for
   uncertainty in penetration testing. arXiv:1307.8182. [PREPRINT — cited for framing
   only.]
8. M. Youssef, N. L. Badr, and A. Abo-alian. A cascaded probabilistic framework for
   stealth-aware MITRE ATT&CK path prediction in Active Directory adversary emulation.
   *Scientific Reports*, 2026. DOI `10.1038/s41598-026-71934-z`.
   [INDEX — **publisher page unread**; corroborated by two secondary indexes only. Cited
   only for the existence of this research direction. **No method is asserted of it — in
   particular it is not described as using beam search** — and no volume or article
   number is given. **TODO(author): resolve at the publisher or remove the sentence.**]
9. A. Abo-alian, M. Youssef, and N. L. Badr. A data-driven approach to prioritize MITRE
   ATT&CK techniques for Active Directory adversary emulation. *Scientific Reports*,
   15(1):27776, 2025. DOI `10.1038/s41598-025-12948-x`. [CROSSREF]
10. **[TODO(author): MITRE ATT&CK — cite the specific versioned release and access date.
    The technique IDs used are stable; no version is recorded anywhere in the repository
    and one must be chosen and stated.]**
11. **[TODO(author): SigmaHQ — cite the repository revision (commit SHA or release tag)
    the rules were read at. Individual rule file paths are recorded per weight in the
    artifact; the revision is not.]**
12. **[TODO(author): BloodHound — cite a versioned, archived release, or the published
    paper if citing the tool's design. A bare repository URL must not ship.]**
13. **[TODO(author): GOADv2 (Game of Active Directory) — cite by versioned release and
    access date. The collection used here is additionally cited by SHA-256.]**

*(Two entries from earlier drafts are deliberately absent. An entry for Akwo et al.,
Computers & Security 173:105206, could not be located at the publisher or in any index and
was **removed**; the sentence it supported is covered by [5] and [6]. An entry for Goel et
al., GECCO 2022, verified only at INDEX, was doing no work that [5] does not do at OFFICIAL
level and was **removed** rather than carried unverified. Neither will be reintroduced
without a reliable primary source. See `12_CITATION_AND_RELATED_WORK_AUDIT.md` §3.5,
§3.7.)*
