# When Does History-Dependent Detection Cost Change an Attack Route? An Exhaustive Boundary Study on an Active Directory Identity Graph

*Venue-neutral conference draft. Written against an 18-page LNCS main-content
budget (see `README.md`). Author block, affiliation and acknowledgements are
placeholders pending the author's decision; the recommended venue is
double-blind, so the submitted version must be anonymised.*

**[AUTHOR BLOCK — placeholder]**

---

## Abstract

Attack-path tools for Active Directory rank routes by length or by a static
per-relationship risk weight. A detection-aware attacker would instead avoid
*repeating* a technique, because the second use of a technique meets telemetry
the first use has already primed. We model that directly: each relationship
carries a detection cost derived from a named ATT&CK technique and the telemetry
that would record it, and a route pays a multiplier `k > 1` on every repeat of a
technique category. The resulting cost is **affine in `k`**:
`C_k(P) = B(P) + (k − 1) R(P)`, where `R(P)` is the route's repeat mass. Two
endpoint solves then **certify** that a route stays cost-optimal across an
interval of `k` — an instantiation of parametric shortest path, not a new
theorem — and the pairwise crossover is `k* = 1 − ΔB/ΔR`.

We ask when history-dependence actually changes the chosen route, and answer it
with a **preregistered exhaustive census** rather than a sample: every
single-edge relationship retype of the complete relevant edge set of one frozen,
hash-cited GOADv2 collection — **17,766 perturbations × 24 route-bearing
principals = 426,384 cases**, with the protocol SHA-256-frozen before execution
and re-hashed at run time. The history-aware optimum differs from the static one
in **84 of 426,384 cases (0.0197 %**, cluster bootstrap 95 % [0.0084 %,
0.0338 %]), while the same perturbations move the *static* optimum **31× more
often** — so the invariance is a property of the history-dependent term, not of
an unresponsive graph. All 84 switches trade base cost for repeat mass
(`ΔR < 0` and `ΔB ≥ 0` in 84/84), all crossovers lie at `k* ≤ 1.667`, and the
switch rate saturates by `k = 2`. Switching is confined to cases where the
static optimum already repeats a category and the perturbation lands on it:
**0 of 423,932** cases with the perturbed edge off the optimum switch. The
certificate produced **0 false-invariant results** in 426,384 cases and agreed
with an independent Pareto reference search on all 84 switches. We also report a
correctness result: under a binding hop bound, cost-only dominance in the
augmented-state search is unsound, and we give a counterexample under this
model's own weight table.

Our registered primary test — whether perturbations that change a technique
category at constant weight switch routes more often than those that change the
weight — was **not supported**, and we report why its two registered summaries
disagree in sign. **Scope:** the weights are proposed detection costs, not
measured detection probabilities, and 12 of 35 are unsourced; the census covers
one collection's single-edge perturbation space and establishes nothing about
other organisations' directories.

**Keywords:** Active Directory, attack graph, attack-path analysis,
detection-aware planning, lateral movement, reproducibility.

---

## 1. Introduction

An Active Directory (AD) domain is, for an attacker, a graph. Principals — users,
computers, groups, group-policy objects, organisational units — are joined by
relationships that confer control: a group membership, an ACL write, a session on
a host, a delegation right. Tools built on that observation changed enterprise
defence: given a collected directory, a few seconds of graph search produces a
path from an ordinary user to Domain Admin. The standard objective is the
**shortest** such path.

Shortest is the wrong objective for an attacker who expects to be watched, and
therefore the wrong objective for a defender reasoning about what a careful
attacker will actually do. Each relationship is exercised by a concrete technique
with concrete observability: a `MemberOf` traversal needs no action at all, while
replicating directory secrets emits a distinctive directory-service access event
on any domain controller with the relevant audit policy enabled. Weighting edges
by expected observability and minimising the total is the natural correction, and
several lines of work do it.

This paper asks what happens when the cost stops being a property of the edge
alone. Repeating a technique is not free: the second time the same tooling,
the same rule, the same event sequence appears, it lands in a queue that has
already seen it. We therefore make the cost of an action depend on the
attacker's **own history** — specifically, on whether the action's *technique
category* has already appeared on the route — and ask the question that then
becomes empirical rather than rhetorical:

> **Does this change the route?**

The honest answer we obtain, on one real collection, is **mostly no**, and the
value of the paper is in the "mostly": in identifying precisely *which* quantity
decides it, proving the decision procedure, and measuring the boundary
exhaustively rather than by example.

Three things make that measurement worth reporting.

**First, the cost is affine in the penalty.** Writing `B(P)` for a route's base
cost and `R(P)` for the total weight of its *repeated* steps, the cost under a
repeat multiplier `k` is exactly `C_k(P) = B(P) + (k−1)R(P)`. This is an
instantiation of classical parametric shortest path, not a new result — but it
has a consequence that is directly useful: a route's **repeat-mass `R(P)` alone**
decides whether raising `k` can ever displace it, and two endpoint solves
*certify* that a route's optimality holds across an entire interval of `k`.
Routes with `R(P) = 0` are literally `k`-invariant. One does not need to sweep
the parameter to know that.

**Second, we verify rather than assert.** Every route reported here is an exact
optimum of the history-dependent objective, computed by uniform-cost search over
an augmented state space with resource-constrained dominance, and cross-checked
against a structurally different reference search. Learned planners appear in
this work only as a *comparison* against that optimum, and their result is
negative; they are not the contribution.

**Third, we measure the boundary exhaustively.** Rather than perturbing a handful
of edges, we enumerate **every** single-edge retype in the complete set of edges
that could possibly matter, against **every** principal that can reach tier-0 at
all, under a protocol frozen and hashed before execution.

**Real versus synthetic, stated here and not in a footnote.** Every claim in this
paper about Active Directory comes from **one frozen collection** of a published
AD lab, cited by SHA-256. A synthetic generator exists in our codebase and is
used only for properties that must hold on any graph; measured against the real
collection its edge mix is *inverted* (the real directory is dominated by ACL
edges, the generator by group memberships), so no distributional claim is drawn
from it. Nothing here establishes that our findings hold in another
organisation's directory. We say where that limit falls rather than leaving a
reader to find it.

**Contributions.** §2. **Findings.** §9. **What we do not claim.** §12.

---

## 2. Research question and contributions

**RQ.** Under single-edge perturbations of a frozen Active Directory identity
graph, for which graph and path-cost conditions does history-dependent
detection-cost planning select a different cost-optimal route than static
weighted planning — and how accurately does an affine optimality-invariance
certificate identify the cases whose optimal cost is unchanged?

**C1 — A history-dependent, telemetry-sourced detection-cost model for AD
identity graphs, reported with its gaps.** Each relationship type's cost is
derived from a named ATT&CK technique and the telemetry that would record it,
and the derivation records *both* halves of the assumed monitoring baseline
(native directory auditing; endpoint/EDR), including an explicit sentinel for a
half that was checked and found empty. We state how much of the graph this
covers (§8) rather than implying it covers all of it.

**C2 — The affine structure of the history-dependent cost, and an
optimality-invariance certificate built on it.** `C_k(P) = B(P) + (k−1)R(P)`;
`k* = 1 − ΔB/ΔR` for the pairwise crossover; two endpoint solves certify
cost-optimality across `[k_lo, k_hi]`. We present this as an **instantiation of
parametric shortest path** (§3), and we are explicit that it certifies
*cost-optimality*, not route *uniqueness*, and does not avoid adaptive search.

**C3 — An exhaustive, preregistered boundary census.** Every single-edge retype
of the complete relevant edge set, evaluated against every route-bearing
principal, with the protocol frozen and SHA-256-hashed before execution and
re-hashed at run time. The census is **17,766** single-edge retypes of the
complete **658**-edge relevant set, evaluated against all **24** route-bearing
principals: **426,384** (perturbation, principal) pairs, with **0** infeasible
and nothing excluded.

**C4 — Correctness and reproducibility artifacts.** An exact history-aware
search with Pareto `(cost, hops)` dominance, a counterexample showing that
cost-only dominance is unsound under the project's own weight table, agreement
with an independent reference search, and a byte-identical replication of the
earlier sampled experiment. The claim we do *not* make: we report that on 360
generated instances the pre-correction rule was never observed to fail, so the
fix removes a latent unsoundness rather than an observed error.

---

## 3. Related work

**Predicting technique chains is not planning routes.** The nearest neighbour is
Youssef, Badr and Abo-alian (Scientific Reports 16(1):32052, 2026), a cascaded
probabilistic framework for "stealth-aware MITRE ATT&CK path prediction in
active directory adversary emulation": a two-layer LSTM emits a five-candidate
pool, an empirical Markov tactic-transition gate admits only attested
transitions, and a third stage re-ranks survivors against a detection-rule
corpus so that evasive techniques are preferred to merely probable ones. Its own
abstract states that "outputs are technique chains, not instantiated paths". Our
problem is the complementary one: given an *instantiated* directory graph, find
the cost-optimal walk, exactly. Its stealth term is tied to detection-rule
density in a corpus; ours depends on the attacker's own prior actions. The same
group's earlier work (Scientific Reports 15(1):27776, 2025) ranks ATT&CK
techniques by an entropy-weighted multi-criteria score — prioritisation, again
not path optimisation.

**Defender-side hardening is a different optimisation.** Akwo, Zhang, Yu and
Zhang (Computers & Security 173:105206) introduce the VACIR framework for
optimisation-based remediation of AD attack paths; Ngo, Guo and Nguyen (IJCAI-25,
pp. 7661–7669) formulate an Adaptive Path Removal Problem that minimises the
number of interactions an IT administrator needs to remove attack paths, prove it
#P-hard, and give exact, approximate and heuristic solutions — with no detection
cost in the objective. Earlier AD-hardening work (Guo et al., AAAI 2022; Goel et
al., GECCO 2022 and ESORICS 2024) attaches static per-edge detection or failure
rates and then optimises the *defender's* edge removals. All of these choose
which edges to delete; we choose which edges an attacker walks, and our cost
changes as the walk proceeds.

**Stealth as a cost is not new; history-dependence is the delta.** Sarraute,
Buffet and Hoffmann (AAAI 2012) model penetration-test planning as a POMDP with
noise as a cost dimension, on host/vulnerability graphs rather than identity
graphs; their uncertainty is about the environment, not about what the attacker
has already done.

**The parametric result is classical, and we say so.** Shortest paths with edge
costs affine in a scalar parameter are the subject of Karp and Orlin (Discrete
Applied Mathematics 3(1):37–45, 1981) and Young, Tarjan and Orlin (Networks
21(2):205–221, 1991), whose abstract states the problem as costs "of the form
`w_ij + lambda`"; Chakraborty, Fischer, Lachish and Yuster (STACS 2010, LIPIcs
5:167–178) treat general linear functions of the parameter. Our certificate is an
**instantiation** of this theory in a security setting, and we claim no new
optimisation result. Likewise the hop-capped dominance rule we use is the
standard weak-dominance rule of resource-constrained shortest path labelling
(Feillet, Dejax, Gendreau and Gueguen, Networks 44(3):216–229, 2004); we report
it as a correctness requirement, not a contribution.

**What we could not establish.** We are not aware of prior work that computes
attacker-side cost-optimal AD attack paths under a cost that depends on the
attacker's own prior actions. We state that as the limit of our search, not as a
priority claim: two bibliographic queries were rate-limited during our search,
and one candidate paper's full text was unavailable to us.

---

## 4. Problem formulation

**The graph.** A collected directory is a labelled directed **multigraph**
`G = (V, E)`: `V` is the set of AD objects, and each `e ∈ E` carries a
relationship type `τ(e)`. The multigraph is not a technicality — two principals
can be joined by several relationships with different detection profiles, and
collapsing them by endpoint pair would discard exactly the distinction this paper
prices.

**Traversal semantics.** Not every collected relationship is an attacker action.
We admit a type to the traversable set only if exercising it alone yields control
of the target. Two consequences are load-bearing:

1. **Directory structure is excluded by default.** `Contains` and `GPLink`
   describe where an object sits, not something an attacker does; admitting them
   yields shorter paths that correspond to nothing. One scoped exception is
   needed and is used for every route we report: controlling a GPO's content
   really does reach every object the policy applies to, so a **GPO-expansion
   view** re-admits `GPLink` from a GPO and `Contains` from an OU or Container
   only. The shortcut this rule exists to block — domain *contains* Domain Admins
   — stays blocked in that view.
2. **Rights that are never sufficient alone are not traversable.** Replication
   sub-rights such as `GetChanges` require a second right held simultaneously.
   Walking one claims a capability the attacker does not have *and* prices it
   more cheaply than the real composite, which makes it actively attractive to a
   cost-minimising planner. We subtract such partial rights from the traversable
   set.

**Technique categories.** Each traversable type maps to exactly one of a small
set of technique categories (ACL abuse, credential access, group membership,
delegation, domain replication, local admin, remote execution, session, trust,
and — in the GPO-expansion view — structural). An unknown relationship type
**raises** rather than defaulting: a silently uncategorised edge would be given a
fabricated cost downstream.

**State and objective.** Because the cost of a step depends on which categories
have already been used, the planning state is augmented:

    s = (v, C)  with  v ∈ V,  C ⊆ Categories

so the state space has size `|V| · 2^{|Categories|}`. A **route** is a walk from
a source to any target under the admitted type set, of at most `H` hops. Its cost
is the sum of its step costs under the model of §5. The problem is to find a
minimum-cost route; we solve it **exactly**, so that any learned planner can be
reported as an optimality *gap* rather than as a training curve.

Note what the augmentation does and does not allow. A route may revisit a node —
the objective is over walks, not simple paths — but revisiting after acquiring new
categories is a genuinely different state, which is why a simple-path formulation
(as a weighted A* over `V` gives) optimises over a *different feasible set* and
cannot be substituted for one endpoint of the certificate in §6.

---

## 5. Detection-cost model

### 5.1 What a weight is

Each relationship type carries a static weight on a 0–10 scale together with the
record of where the number came from: an ATT&CK technique ID, a **citation**
(a named detection rule or writeup), and the **channels** the number rests on.

The channel field exists because of a specific, documented failure. One family of
ACL writes was first priced low from native directory auditing alone — the
relevant audit events require a SACL, so an ACL write on an ordinary object emits
nothing — while the assumed monitoring baseline *also* includes endpoint
telemetry, which needs no SACL and does record it. The derivation was internally
consistent and simply omitted half the evidence, and nothing in prose made the
omission visible. Recording one entry per baseline half makes "which halves were
considered?" a structural field that a test can require an answer for, with
explicit sentinels for a half that was checked and came back **empty** — silence
and absence must be distinguishable.

What this discipline does **not** do: it forces the question and catches an
*unanswered* one. It cannot catch a *wrong* answer. A weight asserting that no
endpoint rule exists looks identical to one where none does. That is a
literature-search failure, and only review catches it.

### 5.2 What a weight is not

**These are proposed detection costs, not measured detection probabilities.**
There is no empirical calibration behind any number here, and we make no claim
that a cost of 6.5 corresponds to any particular probability of being caught.
A route's cost is a statement about this model, and a route-change rate is a
statement about this model's behaviour.

### 5.3 Coverage is not calibration

Two distinct gaps must not be conflated, and the distinction belongs in the
paper because it bounds different things:

- **Coverage.** Relationship types we drop at ingest, or price as untraversable,
  can only make a reported route *more* expensive than an attacker's true
  cheapest option. A reported cost is therefore an **upper bound** under the
  model. This gap is bounded and we report its size (§8).
- **Calibration.** A weight that is simply *wrong* bounds nothing. If a type's
  true loudness is lower than we price it, routes through it are undervalued and
  the optimum may genuinely be elsewhere. We therefore report how many weights
  are sourced and how many are not, and which unsourced types carry edges (§8).

### 5.4 The history-dependent cost

Summarise the attacker's history as **the set of technique categories used so
far** — one bit per category. An action costs its static weight the first time
its category appears on the route and `weight · k` on every appearance after
that:

    cost(e | C) = w(τ(e)) · k   if  cat(τ(e)) ∈ C
                  w(τ(e))       otherwise

Three properties of this choice are worth stating because each was a decision:

**It is proportional, not additive, and that is a result rather than a
preference.** A fixed additive step would charge the same increment for repeating
a group-membership traversal as for repeating directory replication. But the
group-membership weight sits at the floor with *both* baseline halves recorded as
empty — the sourcing pass established that there is nothing to detect. A fixed
step would manufacture loudness there, overturning a sourced negative result on
exactly the hop that decides one of our documented routes. Scaling by the edge's
own weight leaves it at the floor.

**It is non-decreasing after the first repeat, by construction.** The state
carries one bit per category, so the second and third uses of a category are
indistinguishable and must cost the same.

**`k = 1` disables the history term exactly**, reducing the model to the static
one — which is what makes "static versus history-aware" a comparison between two
points of one model rather than between two different models.

**Known limitation, demonstrated rather than hypothetical.** The categories do
not all group edges that share a detection rule. ACL abuse holds both the writes
that depend on a SACL plus an endpoint script-block rule, and the membership
writes that go to a default channel with no endpoint rule — different events,
different severities, no shared rule. Repeating across that boundary asserts a
transfer the baseline does not support. The proportional form bounds how far that
error travels, since the step is computed from the edge actually being taken, but
it does not remove it.

**`k` is a declared parameter, not a derived one.** Nothing in the telemetry
baseline fixes its value. We use `k = 1.2` as an operating point and then treat
`k` as something to be *swept and certified over* rather than defended — which is
precisely what §6.3 and §7 are for.

### 5.5 The affine decomposition

Let `B(P) = Σ_{e ∈ P} w(τ(e))` and let `R(P)` be the total static weight of the
steps in `P` whose category had already appeared earlier in `P`. Since a repeat
step is exactly `w · k`, with no clamp,

    C_k(P) = B(P) + (k − 1) · R(P).                                        (1)

`B(P) = C_1(P)` is the static cost. Two facts follow immediately and are used
throughout:

- The **feasible set does not depend on `k`**: `k` rescales costs, it never gates
  an edge or the hop cap.
- For two routes, `ΔC(k) = ΔB + (k−1)ΔR`, monotone in `k`, so their cost order
  changes at most once, at

      k* = 1 − ΔB / ΔR     (undefined when ΔR = 0).                        (2)

In particular a route with `R(P) = 0` has a cost that is **constant** in `k`, and
no increase in the repeat penalty can ever displace it on its own account.

---

## 6. Algorithms and correctness

### 6.1 Exact history-aware search

A uniform-cost (label-setting) search over the augmented state `(v, C)`: states
are popped in non-decreasing cost order, so the first goal state popped is
optimal. Ties break on an **insertion counter**, which makes the result
deterministic without reference to node indices and — importantly for §6.3 —
**independent of `k`**.

### 6.2 The hop cap requires Pareto dominance

With a hop cap `H`, keeping only the *cheapest* arrival per augmented state is
**unsound**: a cheaper-but-longer arrival can evict a costlier-but-shorter one
whose remaining hop budget was the only way to finish. The correct rule keeps a
Pareto front of `(cost, hops)` labels per state:

    A dominates B  ⇔  cost_A ≤ cost_B  ∧  hops_A ≤ hops_B.

This is exact here because the step cost out of a state depends **only** on that
state's category set, so two arrivals sharing `(v, C)` price every identical
suffix identically; the only other quantity affecting feasibility is the hop
count, compared against one scalar. Where the cap does not bind the rule collapses
to the uncapped augmented Dijkstra.

We exhibit a counterexample built **entirely from real relationship types and the
model's own weight table**: two arrivals at one augmented state, at cost 5.80 in
2 hops and cost 4.66 in 3 hops, where the only exit needs one more hop. Under a
3-hop cap the cost-only rule reports **no route**; the Pareto rule returns the
true optimum, 12.30. The repeat penalty is load-bearing in the instance — the
cheap-long arrival's third step is a category *repeat* — so this is not a generic
shortest-path artefact. **Reported honestly:** across 360 generated instances
with binding caps, the pre-correction rule was never observed to fail, and every
route this paper reports is unchanged by the correction because the cap never
binds on them. The fix removes a latent unsoundness; it does not change a number.

### 6.3 The optimality-invariance certificate

By (1) every feasible route's cost is affine in `k`, so the optimal cost — a
pointwise minimum of finitely many affine functions over a `k`-independent
feasible set — is concave in `k`. A concave function that touches one of its
affine constituents at both ends of a closed interval coincides with it
throughout. Hence:

> **Endpoint invariance.** If a route `P*` is cost-optimal at `k = k_lo` and at
> `k = k_hi`, then `P*` is cost-optimal for every `k ∈ [k_lo, k_hi]`.

Operationally: solve the **same** exact search at both endpoints (identical
admitted type set, identical hop cap, the same `k`-independent tie-break), take
`P*` from the lower endpoint, compute `(B, R)` by (1), and certify iff
`B + (k_hi − 1)R` equals the upper endpoint's optimal cost. `M` exact solves
become **two**, and the result holds over the continuum rather than at grid
points.

**What it does not do**, stated with the result wherever it is reported:
it certifies the *cost-optimality* of one route, not that the route is the
*unique* optimum (ties may appear at an endpoint — we report route-identity
stability separately); and it does **not** avoid adaptive search, since each
endpoint is a full exact solve over an augmented space of up to 801,792 states.

### 6.4 Learned planners, and why they are not the contribution

Tabular and linear-feature Q-learning, SARSA and a masked PPO agent exist in our
codebase and are measured the same way: as an optimality gap against the exact
search on the same graph, view and cost. Their result is **negative as a method
claim** — the tabular learner matches the exact optimum and therefore adds
nothing to it, and the policy-gradient agent is both slower and worse. They
appear in this paper only to answer the question "could a learner be used
instead?", and the answer on graphs of this size is "it would not help".

---

## 7. Experimental methodology

Two experiments, both preregistered, both on the one frozen collection.

### 7.1 Baseline: is the optimum `k`-invariant at all?

For every principal that can reach a tier-0 object, we compute the exact optimum
at a dense grid of `k` values and ask the certificate for a verdict over `[1, 2]`
and over `[1, 50]`, checking every certificate against the grid. This tests
whether route invariance is a property of the collection or an artefact of the
few entry points that happen to be documented.

### 7.2 E2a: sampled single-edge perturbations (N = 240)

A protocol frozen and SHA-256-hashed before execution: 240 single-edge retypes,
balanced 120/120 between perturbations whose new type carries the collection's
**modal** detection weight (category changes, weight does not) and those whose
new type carries a different weight (weight changes); sampled with a fixed seed
from the edge set that could possibly matter; three documented entry points;
primary outcome a *genuine* route switch between `k = 1` and `k = 2`.

Its registered directional hypothesis — that weight-changing perturbations
produce **more** switches — was **refuted**. We report that, unedited, and E2a's
own post-hoc observation (that repeat-mass, not weight, drives switching) is
reported as what it is: exploratory.

### 7.3 E2b: the exhaustive census

E2a declared three limitations in advance: one collection; single-edge only;
**three entry points**. The third is removable with the data in hand, and E2a's
compute profile shows sample size was never the binding constraint — the whole
240-perturbation run costs under seven seconds. E2b therefore replaces sampling
with a **census**.

- **Frame.** The GPO-expansion view of the frozen graph. Entries: every `User`
  principal with a route to tier-0 under the static cost. Perturbable edges: those
  whose source is reachable from the entry set and whose target can reach a
  target. **This frame is complete for the outcome**: an edge outside it cannot
  lie on any entry→tier-0 walk, so retyping it cannot change any entry's optimum.
- **Perturbation.** Replace exactly one edge's relationship type with a different
  costable type, in memory; node set, all other edges, entries, targets, admitted
  type set, hop cap and view are fixed. Nothing is written to the dataset.
- **Census.** Every (edge, new type) pair, enumerated deterministically. No
  selection seed exists, because nothing is sampled.
- **Unit.** The (perturbation, entry) pair.
- **Outcome definitions, fixed in advance.** *route change*: the relationship-type
  sequence differs between `k = 1` and `k = K`. *certified*: the `k = 1` optimum,
  re-priced at `K` by (1), equals the `K` optimum. **genuine switch** (primary):
  route change **and** the `K` optimum is strictly cheaper than the `k = 1`
  optimum re-priced at `K`. *tie*: route change **and** certified — recorded,
  reported, and **never counted as a boundary crossing**, because a tie-break
  difference is not a substantive route switch.
- **Verification layers.** A 15-point interior grid of exact solves on every
  genuine switch plus a seeded subsample of non-trivial pairs; and an independent
  FIFO label-correcting Pareto search — a structurally different algorithm — on
  the genuine switches.
- **Halt conditions.** Any false-invariant certification withdraws the
  certificate claim; any reference disagreement marks the affected numbers
  unverified.

### 7.4 Statistical treatment, and its limits

The census is a **census of one graph's single-edge perturbation space**. There is
no sampling from a superpopulation of perturbations, so a p-value here cannot
speak to other organisations' directories, and we do not ask it to.

Dependence is structural: all pairs come from one graph, configurations sharing a
perturbed edge are correlated, and entries sharing route prefixes are correlated.
Accordingly: the stratum comparison is **paired within each perturbed edge** (the
census gives every edge a result in both strata, which the sampled design could
not), tested with an exact two-sided sign test; every rate carries a **cluster
bootstrap** interval with the perturbed edge as the cluster; and a Wilson interval
is reported alongside, labelled as the one that *ignores* clustering and therefore
understates uncertainty. Numerators and denominators are given everywhere;
percentages never appear alone. One test is primary; everything else is labelled
secondary or exploratory and carries no correction.

---

## 8. Dataset and experimental setup

**The collection.** A published, sanitised AD lab collection, **frozen to JSON
and cited by SHA-256** (`3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2`):
**783 objects**, **5,825 relationships**, of which **4,991** are traversable under
§4. The GPO-expansion view used for every reported route has 5,608 edges and
yields **8** tier-0 targets and an augmented state space of
**783 · 2¹⁰ = 801,792**. Re-running the collector would change the ground truth
under results already computed, so the graph is frozen and never loaded live
mid-experiment.

**Ingest fidelity.** Our parser is validated against vendor-collected exports
triple-for-triple: all route-bearing relationship types reproduce the reference
ingest, and the parsed graph's 5,825 relationship triples are identical to the
frozen graph's.

**Cost-model state, reported because §5.3 demands it.** The weight table holds
**35** relationship types, of which **23 are sourced** and **12 are not**.
**4,924 of 4,991 traversable edges (98.66 %)** carry a sourced type. Two unsourced
types do carry edges — one with 66 and one with a single edge — and we state the
verified consequence rather than a convenient one: both lie **off every reported
route**, established by enumerating those routes' relationship types. We do not
claim that every weight is sourced, and we do not claim that every unsourced
weight carries no edge; both statements would be false.

**Concentration.** Detection cost in this collection is extremely concentrated:
**4,687 of 4,991** traversable edges (**93.9 %**) carry the same derived weight,
and the weight distribution's Herfindahl–Hirschman index is **0.884**. This is a
property of **this collection**, and §9 shows it is *not* the right explanation
for route invariance — a point we would have got wrong without the path-level
analysis.

**Determinism and environment.** Seeded RNG throughout, deterministic
tie-breaking in every planner, no network, no database and no live directory in
any experiment. Both experiment protocols are re-hashed at run time and the hash
is recorded in the output. The implementation is covered by a suite of 433 tests;
no number in this paper is quoted that a test or a hash-cited artifact does not
pin.

---

## 9. Results

### 9.1 The unperturbed optimum is `k`-invariant for every route-bearing principal

Of the 24 principals with a route to tier-0, **0 change route between `k = 1` and
`k = 2`**, and 7 carry non-zero repeat mass `R(P) > 0` (up to 25.0 on a 9-hop
route). The three routes the project had previously documented reproduce exactly
— costs 4.10, 15.10 and 44.50 at `k = 1.2` over 2, 4 and 9 hops, with `(B, R)`
of `(4.10, 0)`, `(15.10, 0)` and `(39.50, 25)`.

The baseline is therefore not a near miss that a slightly different `k` would
flip. The experiment's question is how far the graph must be moved before the
history-dependent term changes anything.

### 9.2 Replication of the sampled experiment

The earlier 240-perturbation experiment reproduces **byte-identically** from its
seed and the graph hash: both of its output artifacts match the stored files.
Its registered hypothesis — that across-modal perturbations (changing a
relationship's static weight) would switch routes more often than within-modal
ones (changing only its technique category) — was **refuted**: 2/120 against
3/120, permutation `p = 1.000`. We report that as refuted and do not revisit it.

Its sampled rate, however, over-states the census by 4.9× (5/240 = 2.08 % of
perturbations against 76/17,766 = 0.43 %), for two reasons that are both
artifacts of its frame rather than disagreements with it: it used the three
principals the project had already written about, two of which have atypical
route structure, and its 152-edge cone was the union of only those three
principals' cones. The census finds that **19 of 24 principals never switch
under any single-edge perturbation** and that **634 of 658 relevant edges never
produce a switch**. Those are the denominators the sample did not have.

### 9.3 The census

| outcome | count / pairs | rate | cluster bootstrap 95 % | Wilson 95 % |
|---|---|---|---|---|
| **genuine route switch** | **84 / 426,384** | **0.0197 %** | [0.0084 %, 0.0338 %] | [0.0159 %, 0.0244 %] |
| tie (route changed, cost did not) | **0 / 426,384** | 0 % | [0 %, 0 %] | [0 %, 0.0009 %] |
| static optimum moved | 2,637 / 426,384 | 0.619 % | [0.427 %, 0.846 %] | [0.595 %, 0.642 %] |
| infeasible | 0 / 426,384 | — | — | — |

Over the complete single-edge perturbation space and every route-bearing
principal, history-aware optimal routing selects a different route in **84 of
426,384** cases.

Three features of that table carry more information than the rate.

**No route change was a tie.** The protocol reserved a `tie` outcome so that a
deterministic tie-break could not be counted as a substantive switch. It is
**empty**: all 84 route changes are strict cost improvements at `k = 2`. None of
the 84 is a tie-breaking artifact, and none was hidden by being called one.

**The graph is not inert; the history dependence is.** The same perturbations
moved the **static** optimum 2,637 times — **31× more often**. Invariance is a
property of the history-dependent term specifically, not of a graph too rigid to
respond.

**Every switch lies inside those 2,637.**

| | switch | no switch |
|---|---|---|
| static optimum moved | **84** | 2,553 |
| static optimum unchanged | **0** | 423,747 |

Conditional on the perturbation having moved the static optimum, the switch rate
is **84 / 2,637 = 3.19 %** (Wilson [2.58 %, 3.93 %]); conditional on it not
having done so, **0 / 423,747**. This is empirical, not definitional — a
perturbation off the static optimum could create a route dearer at `k = 1` and
cheaper at `k = 2` — and it held without exception. Equivalently, switching
required the perturbed edge to lie **on** the static optimum: **84 / 2,452** when
it did, **0 / 423,932** when it did not.

### 9.4 The primary test: no stratum difference

| stratum | switches / pairs | rate | cluster bootstrap 95 % |
|---|---|---|---|
| within-modal (9 types at weight 4.0) | 37 / 128,784 | 0.0287 % | [0.0078 %, 0.0558 %] |
| across-modal (19 types at weight ≠ 4.0) | 47 / 297,600 | 0.0158 % | [0.0084 %, 0.0249 %] |

The registered primary statistic is the mean, over the 658 relevant edges, of
(within-modal rate − across-modal rate), paired within edge: **+0.0000996**,
cluster bootstrap 95 % CI **[−0.0000281, +0.0002638]**, exact two-sided sign test
**p = 0.0639** on the 24 non-tied edges.

**The hypothesis is not supported**, and the two registered summaries of the same
data **point in opposite directions**, which we report rather than resolve by
choosing one. The mean favours within-modal; the sign count favours across-modal,
17 edges to 7. The cause is a denominator asymmetry we had not foreseen when
registering the statistic: within-modal contributes 192–216 pairs per edge and
across-modal 432–456, so on the 7 edges where within-modal retypes do switch,
each switch is divided by less than half as much, and the resulting per-edge
difference averages +0.0156 against −0.0026 on the 17 edges that contribute a
single across-modal switch each. The mean is driven by magnitude, the sign test
by count.

We therefore report the stratum comparison as **inconclusive**, draw no mechanism
claim from it in either direction, and recommend that a replication either
equalise the retype universe across strata or register a count-based paired
statistic. **The registered statistic and test are reported as registered**; this
diagnosis does not replace them.

### 9.5 Mechanism: every switch trades base cost for repeat mass

For all 84 switches, `ΔR < 0` and `ΔB ≥ 0`:

| quantity | value |
|---|---|
| `ΔR < 0` | **84 / 84** |
| `ΔB ≥ 0` (never negative) | 84 / 84, range [0.0, 2.5] |
| distinct `ΔR` | −4.0, −3.6, −3.5, −0.3 |
| distinct `k* = 1 − ΔB/ΔR` | 1.0, 1.111, 1.114, 1.125, 1.143, 1.25, 1.429, 1.625, **1.667 (max)** |
| `k*` strictly inside `(1, 2]` | 83 / 84 |

The history-aware route always pays *more* base cost — up to +2.5 — to buy *less*
repeat mass. `ΔB < 0` cannot occur, since the `k = 1` route is already base-cost
optimal, and it did not.

One switch misses the registered interval literally: `ΔB = 0`, `ΔR = −4.0`, hence
`k* = 1.0` exactly, which is not in the open-left interval `(1, 2]`. The two
routes tie at `k = 1` and the history-aware one is strictly cheaper for **every**
`k > 1`, so the exception holds on *more* of the interval than the hypothesis
anticipated, not less. We report it as a literal 83/84 and a substantive 84/84.

**Switching is concentrated and structurally alike.** All 84 switches come from
**24 of 658** edges and **5 of 24** principals (one principal accounts for 46).
The implicated edges are overwhelmingly the hop that gives a *short* route its
category diversity: a user's `MemberOf` into a privileged group, followed by an
ACL write. Retyping the `MemberOf` into an ACL type collapses two hops into one
category, creates repeat mass where there was none, and the history-aware search
then pays a little more base cost for a route that does not repeat. This is why
switching requires the perturbation to land on the optimum (§9.3) and why it
concentrates on so few edges.

A corollary worth stating because it is a theorem rather than a finding: when the
static optimum carries `R(P*) = 0`, its cost is constant in `k`, while any other
route has `B_Q ≥ B(P*)` and `R_Q ≥ 0` and so can never undercut it. No switch is
possible. Observed: **0 switches in 301,518 such pairs** — a correctness check on
the implementation at that scale, and not an empirical discovery.

The switched routes are never longer: the same hop count in 70 of 84 cases and
*shorter* in 14. The longest route anywhere in the census is 9 hops, so the
20-hop search bound was never binding.

### 9.6 Certificate accuracy

| check | result |
|---|---|
| **false-invariant certifications** | **0 / 426,384** |
| pairs certified cost-invariant | 426,300 / 426,384 |
| grid-unsound cases (15-point grids) | **0 / 2,084** graded pairs |
| disagreements with an independent reference search | **0 / 84** switches |

No pair was certified cost-invariant and then found to switch. Every one of the
84 switches was independently re-solved by a structurally different FIFO
label-correcting Pareto search and all 84 agreed. Both preregistered halt
conditions — any false-invariant certification, any reference disagreement —
were checked and neither fired.

### 9.7 K-sensitivity: the boundary saturates

| `K` | switches / 426,384 | rate |
|---|---|---|
| **1.2 (the model's operating point)** | **31** | 0.0073 % |
| 1.5 | 58 | 0.0136 % |
| 2.0 | 84 | 0.0197 % |
| 3.0 | 90 | 0.0211 % |
| 5.0 | 94 | 0.0221 % |

Because every crossover found lies at `k* ≤ 1.667`, widening the interval beyond
~1.7 admits almost nothing: `K = 2` to `K = 5` adds 10 pairs out of 426,384.
Raising the repeat penalty does not progressively unlock route diversity on this
graph. There is a small, fixed set of routes that history-awareness can reach,
and `K ≈ 2` already reaches nearly all of it.

## 10. Statistical analysis

**The design is a census of one graph's single-edge perturbation space, and the
inference is scoped to that.** There is no sampling from a superpopulation of
perturbations, so the sign test and the bootstrap quantify robustness **to which
edges this particular graph contains** — not to other directories. 17,766
perturbations of one graph are not 17,766 independent environments.

**Dependence is structural and is not ignored.** All pairs come from one graph;
configurations sharing a perturbed edge are correlated, and principals sharing
route prefixes are correlated. Accordingly: the primary comparison is **paired
within the perturbed edge**; every interval is a **cluster bootstrap** interval
with the perturbed edge as the cluster (10,000 resamples, fixed seed); and a
Wilson interval is reported alongside, **explicitly labelled as the interval that
ignores clustering and therefore understates uncertainty**. The clustering
penalty is large and visible — for the primary rate the cluster interval
[0.0084 %, 0.0338 %] is roughly twice the width of the Wilson interval
[0.0159 %, 0.0244 %] — which is precisely why the Wilson interval is not the one
we interpret.

**One primary test.** H-B2 was registered as the single primary hypothesis; the
descriptive rate, the mechanism check, the certificate check, the K-sensitivity
curve and every breakdown in §9.5 were registered as secondary or exploratory,
are labelled as such, and carry no correction. No outcome was promoted to primary
after the fact, and the primary test returned inconclusive (§9.4).

**Effect size over significance.** The quantity that matters is not whether the
stratum difference clears a threshold but that the switch rate is **0.0197 %
with a cluster upper bound of 0.0338 %** — two to three orders of magnitude below
the 5 % the protocol registered as the threshold for calling the baseline
invariance a general property of this graph. No p-value substitutes for the
mechanism analysis in §9.5, which is a statement about the terms of the cost
decomposition rather than about a proxy for them.

**The seed does not touch the design.** The enumeration is deterministic and
exhaustive; the seed governs only bootstrap resampling. A re-run reproduces every
count exactly, and only the interval endpoints depend on the seed.

## 11. Discussion

**For a practitioner: on a directory shaped like this one, detection-aware
routing is not where the leverage is.** Not because the idea is unsound, but
because the graph does not offer the attacker a choice. 19 of 24 principals have
a single cost-optimal route that no single-edge change to the directory
redirects, and the five that do switch need the change to land on the one hop
that gives their route its technique diversity. A defender reading a
"detection-aware optimal path" on a graph like this is reading the shortest path
with extra steps — which is worth knowing before buying the capability. The more
actionable output of the same model is the projection described in §8: the
per-hop telemetry attribution, and in particular the hops where **both** halves
of the monitoring baseline were checked and neither would record anything.

**For a researcher: the interesting quantity is not the rate, it is `R(P*)`.**
The census localises the entire effect. History-dependence can only matter where
the static optimum already repeats a technique category, and on this collection
that is rare: short routes alternate categories naturally, and the long
repeat-heavy routes have no repeat-free alternative at any `k ≤ 5`. This gives a
testable, graph-level screening criterion — compute `R` of the static optimum,
and if it is zero the history-aware route provably cannot differ. It costs one
solve, and it says in advance whether the expensive augmented-state search can
pay for itself. We expect directories with heavier ACL monoculture along routes
to behave differently, and that is the natural next experiment.

**On the strength of a negative result.** This is a negative finding reported as
one. Its force comes from its denominators and from the things that did *not*
happen: zero ties, so no finding rests on a tie-break; zero false-invariant
certifications in 426,384 pairs; zero disagreements with an independent search on
every switch; and a 31× higher rate of *static* route movement under the same
perturbations, which rules out the obvious alternative explanation that the graph
simply does not respond to anything. The finding that history-awareness changes
little here is not the finding that the model is inert.

**What would change the conclusion.** A second real collection with different
relationship-type composition; multi-edge perturbations, which can create repeat
mass in ways a single retype cannot; and sourced values for the 12 unsourced
weights, two of which carry edges. Each is named in §12 as an open item rather
than as a caveat we have already discounted.

## 12. Limitations

- **One collection.** Every claim about Active Directory in this paper is about
  one frozen graph of a published lab. Cross-organisation generality is **not**
  established, and a census of one graph's perturbation space is not a census of
  directories.
- **Single-edge perturbations only.** Multi-edge interactions are untested.
- **Proposed detection costs, not detection probabilities**, with 12 of 35
  weights unsourced (two of which carry edges).
- **One category taxonomy.** `R(P)` is defined relative to our categories; a
  different taxonomy would change it, and §5.4 names a boundary inside one
  category where the model asserts a transfer the baseline does not support.
- **`k` is declared, not calibrated.** We sweep and certify over it; we do not
  claim a value.
- **The certificate certifies cost, not uniqueness**, and does not avoid adaptive
  search.
- **Pre-registration deviations, disclosed.** Our Stage-0 registered analysis plan
  for the original hypotheses specified a cumulative-detection-probability metric,
  500 episodes per condition, a 10,000-resample bootstrap, an equivalence test and
  a policy-gradient agent. **That apparatus was not executed**: the result turned
  out deterministic, and we report an exact optimality comparison instead, which
  is a stronger result but *not the registered test*. Separately, one later
  hypothesis's base statement is a **reconstruction** rather than an original
  registration, as our repository records. We state both rather than letting a
  reader discover them.

## 13. Conclusion

History-dependent detection cost is a well-posed and cheaply characterised
objective: it is affine in the repeat multiplier, so two solves certify
optimality over an interval and a closed-form crossover says where any pair of
routes exchanges rank. On the collection we can hash and ship, it also changes
almost nothing. Over the **complete** single-edge perturbation space and
**every** route-bearing principal — 426,384 cases — the history-aware optimum
differs from the static one **84 times**, and only where the static optimum
already repeats a technique category and the perturbation lands on that route.
The same perturbations move the static optimum 31× more often, so this is a
statement about the history term rather than about a rigid graph.

That gives a concrete, one-solve screening criterion for anyone considering the
machinery: compute `R` of the static optimum, and if it is zero, no repeat
penalty can change the route. We report the result as negative, name the one
registered hypothesis it failed to support and the one whose phrasing excluded
its own strongest case, and leave a second real collection — the thing that
would decide generality — as the open item it is.

## Reproducibility statement

The frozen graph is cited by SHA-256 and committed. Both experiment protocols are
frozen documents whose SHA-256 is recorded, re-computed at run time, and compared
— the run records whether the protocol it executed is the one that was frozen.
The sampled experiment reproduces **byte-identically** from its seed and the
graph hash. The census has no selection randomness; its resampling is seeded, and
its summary records the environment, the frame sizes, the per-configuration
runtime and the completion state. Analysis scripts, the exact search, the
independent reference search and the certificate module are released with the
artifact, as is the test suite that pins every number quoted here.

**Known reproducibility gap, stated rather than omitted:** in the current
repository the perturbed graph used by two earlier experiments and the generated
figures are excluded from version control, so a fresh clone skips the tests that
would reproduce them. **[TODO(author): either include those artifacts or state
the limitation in the submitted version.]**

## References

Each entry carries the verification level at which it was confirmed, recorded in
`../06_RELATED_WORK_AND_CONTRIBUTION.md`. **OFFICIAL** = official proceedings or
publisher page read; **CROSSREF** = Crossref/DOI record read; **PREPRINT** =
author preprint read; **INDEX** = confirmed through an index listing only.
**[TODO(author): re-resolve every DOI against the publisher page immediately
before submission, and resolve the two INDEX entries to a higher level or drop
the detail they support.]**

**Parametric shortest path (the certificate's prior art).**

1. R. M. Karp and J. B. Orlin. Parametric shortest path algorithms with an
   application to cyclic staffing. *Discrete Applied Mathematics*,
   3(1):37–45, 1981. DOI `10.1016/0166-218X(81)90026-3`. [CROSSREF]
2. N. E. Young, R. E. Tarjan, and J. B. Orlin. Faster parametric shortest path
   and minimum-balance algorithms. *Networks*, 21(2):205–221, 1991.
   DOI `10.1002/net.3230210206`; preprint arXiv:cs/0205041. [PREPRINT]
3. S. Chakraborty, E. Fischer, O. Lachish, and R. Yuster. Two-phase algorithms
   for the parametric shortest path problem. In *STACS 2010*, LIPIcs vol. 5,
   pp. 167–178. DOI `10.4230/LIPIcs.STACS.2010.2452`; preprint
   arXiv:1001.3749. [OFFICIAL]

**Resource-constrained shortest path (the dominance rule).**

4. D. Feillet, P. Dejax, M. Gendreau, and C. Gueguen. An exact algorithm for the
   elementary shortest path problem with resource constraints: Application to
   some vehicle routing problems. *Networks*, 44(3):216–229, 2004.
   DOI `10.1002/net.20033`. [CROSSREF]

**Attacker-side path analysis and prediction in Active Directory.**

5. A. Youssef, A. Badr, and A. Abo-alian. A cascaded probabilistic framework for
   stealth-aware MITRE ATT&CK path prediction in active directory adversary
   emulation. *Scientific Reports*, 16(1):32052, 2026.
   DOI `10.1038/s41598-026-71934-z`. [CROSSREF + abstract]
6. A. Abo-alian, A. Youssef, and A. Badr. A data-driven approach to prioritize
   MITRE ATT&CK techniques for active directory adversary emulation.
   *Scientific Reports*, 15(1):27776, 2025.
   DOI `10.1038/s41598-025-12948-x`. [CROSSREF + abstract]
7. C. Sarraute, O. Buffet, and J. Hoffmann. POMDPs make better hackers:
   Accounting for uncertainty in penetration testing. arXiv:1307.8182, 2012.
   [PREPRINT]

**Defender-side hardening of Active Directory attack graphs.**

8. D. Ngo, M. Guo, and H. Nguyen. Adaptive wizard for removing cross-tier
   misconfigurations in Active Directory. In *IJCAI-25*, Main Track,
   pp. 7661–7669, 2025. DOI `10.24963/ijcai.2025/852`. [OFFICIAL]
9. E. T. Akwo, X. Zhang, S. Yu, and Y. Zhang. Detecting and preventing lateral
   movement and privilege escalation attacks within Microsoft Active Directory.
   *Computers & Security*, 173:105206, 2027 (online 2026).
   DOI `10.1016/j.cose.2026.105206`. [INDEX — **full text unread**; cited only
   for its stated scope, which is remediation rather than attacker-side
   planning. The paper introduces the *VACIR* framework; *VACIR* is not its
   title.]
10. D. Goel, M. H. Ward-Graham, A. Neumann, F. Neumann, H. Nguyen, and M. Guo.
    Defending active directory by combining neural network based dynamic program
    and evolutionary diversity optimisation. In *GECCO 2022*.
    DOI `10.1145/3512290.3528729`. [INDEX]
11. M. Guo, J. Li, A. Neumann, F. Neumann, and H. Nguyen. Practical fixed-parameter
    algorithms for defending active directory style attack graphs. In *AAAI 2022*,
    36(9):9360–9367. DOI `10.1609/aaai.v36i9.21167`. [INDEX]

**Adversary knowledge bases and detection content.**

12. MITRE. *MITRE ATT&CK* Enterprise matrix. **[TODO(author): cite the specific
    versioned release used, by version number and access date.]**
13. SigmaHQ. *Sigma* detection rules. **[TODO(author): cite the specific
    repository revision used; the per-weight rule names are recorded in the
    artifact.]**
14. **[TODO(author): BloodHound — replace the bare repository URL the earlier
    manuscript used with a citable source (the published paper or a versioned,
    archived release). This citation is currently unverified and must not ship
    as a URL.]**
15. **[TODO(author): GOADv2 (Game of Active Directory) — cite the lab by
    versioned release and access date; the collection used here is additionally
    cited by SHA-256.]**
