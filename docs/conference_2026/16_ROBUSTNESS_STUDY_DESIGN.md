# 16 — Robustness Study Design: Weight Values and Category Partition

**Date:** 2026-11-30
**Status: DESIGN ONLY. No robustness experiment has been run.** Everything
numbered in §1 and §7 is a measurement of the **existing** model and graph, taken
from source and from the frozen artifacts in this pass. No alternative weight
table and no alternative partition has been evaluated for any outcome.

**What this answers.** r3 limitation 3: *robustness to the weight values and to
the category partition is untested, and the result may be an artifact of either.*
r3's own validation cannot touch it — both implementations share
`history_cost_fn` and `category_of` by design — so this is the one open item that
needs new computation rather than new checking.

**Approval is required before execution.** §10 lists the decisions that are not
mine to make.

---

## 1. Existing model, verified in source

Everything below was read from `stealthpath/risk.py`, `stealthpath/ad_schema.py`,
`stealthpath/planners/exact_history.py`, `stealthpath/analysis/certificate.py`
and recomputed over `data/goad_graph.json` (`3c1bef97…`) and
`census_pairs.csv.gz` (`81bea09b…`) in this pass. Where a figure also appears in
a document, the source value is what is written here.

### 1.1 The weight table

`PROVISIONAL_WEIGHTS`: **35 entries**. `REPEAT_MULTIPLIER = 1.2`.

| provenance field | count |
|---|---:|
| `source` present (sourced) | **23** |
| `source` absent (unsourced) | **12** |
| `technique` present (verified ATT&CK ID) | **14** |
| at least one `*_none_found` channel | **18** |
| `conditional` present | **6** |

**Eleven distinct weight values**, and the distribution is lumpy:

| weight | 0.1 | 0.3 | 1.0 | 2.5 | 3.5 | 4.0 | 4.5 | 5.0 | 5.5 | 6.0 | 6.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| types | 3 | 1 | 1 | 3 | 2 | **9** | 4 | 2 | 3 | 2 | 5 |

The modal value 4.0 holds 9 of 35 types, which is the whole basis of the census's
within-modal / across-modal stratification.

**Two structural anomalies that any scenario code must handle.**

- **`TrustedBy` has a weight (1.0) but no category.** It is in
  `PROVISIONAL_WEIGHTS` and **not** in `EDGE_CATEGORIES`, so `category_of
  ('TrustedBy')` **raises** `KeyError` by design (build rule 4). It is also not
  in `DEFAULT_TRAVERSAL_SET`, so nothing ever costs it today. A partition study
  that iterates the weight table and calls `category_of` will crash on it. This
  is not a defect in the model; it is a tripwire for the study.
- **Four categorised types have no weight**: `CrossForestTrust`,
  `LocalToComputer`, `MemberOfLocalGroup`, `SameForestTrust` — all `structural`,
  none traversable.

### 1.2 The category partition

`EDGE_CATEGORIES`: **38 types → 10 categories.**

| category | types | members |
|---|---:|---|
| `acl_abuse` | **11** | AddKeyCredentialLink, AddMember, AddSelf, GenericAll, GenericWrite, Owns, WriteAccountRestrictions, WriteDacl, WriteGPLink, WriteOwner, WriteSPN |
| `credential_access` | 6 | DumpSMSAPassword, ForceChangePassword, HasSIDHistory, ReadGMSAPassword, ReadLAPSPassword, SyncLAPSPassword |
| `structural` | 6 | Contains, CrossForestTrust, GPLink, LocalToComputer, MemberOfLocalGroup, SameForestTrust |
| `domain_replication` | 4 | DCSync, GetChanges, GetChangesAll, GetChangesInFilteredSet |
| `remote_execution` | 4 | CanPSRemote, CanRDP, ExecuteDCOM, SQLAdmin |
| `delegation` | 3 | AddAllowedToAct, AllowedToAct, AllowedToDelegate |
| `group_membership` | 1 | MemberOf |
| `local_admin` | 1 | AdminTo |
| `session` | 1 | HasSession |
| `trust` | 1 | SpoofSIDHistory |

`DEFAULT_TRAVERSAL_SET` = `TRAVERSABLE_EDGES` = **28** types, spanning **9**
categories (`structural` excluded); `with_gpo_expansion()` re-admits `Contains`
and `GPLink`, giving **10**. `PARTIAL_RIGHT_EDGES` = {GetChanges, GetChangesAll,
GetChangesInFilteredSet, WriteGPLink} is subtracted.

**The partition is extremely unbalanced**: one category holds 11 of 38 types,
four hold one each.

### 1.3 Where the objective reads the partition — and why new code is unavoidable

`history_cost_fn`'s inner function, verbatim from `risk.py`:

```python
seen = {category_of(graph.edges[i].rel_type) for i in path_so_far}
return base * k if category_of(edge.rel_type) in seen else base
```

`category_of` is the **module-level function**, not a parameter. The same is true
in three more places:

| site | call |
|---|---|
| `risk.history_cost_fn` | `category_of` ×2 per step |
| `planners.exact_history.category_representatives` | `category_of` per edge |
| `planners.exact_history.exact_history_search` | `ncats = cats \| {category_of(...)}` — the augmented **state** |
| `analysis.certificate.repeat_mass` / `decompose` | `category_of` per step |

**There is no partition parameter anywhere in the model.** A partition study
therefore needs a partition-parameterised cost function, state construction and
decomposition. §3.5 says how to get that without touching `stealthpath/`.

**One free invariant falls out of the same code.** At `k = 1.0` the repeat branch
returns `base * 1.0`, which is exact in IEEE 754. So **every partition produces
identical results at `k = 1`**. That is a zero-cost correctness check on any
partition implementation, and it also means a partition can only ever change
`k > 1` outcomes.

### 1.4 The graph, measured

`with_gpo_expansion()`: **783 nodes, 5,608 edges, all 5,608 walkable.**

| by weight | 0.1 | 2.5 | 3.5 | 4.0 | 4.5 | 5.0 | 5.5 | 6.0 | 6.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| edges | 816 | 20 | 2 | **4,687** | 2 | 2 | 66 | 5 | 8 |

Modal-weight share **4,687 / 5,608 = 83.577 %**, weight **HHI 0.7198**
(reproducing r3 §8.1), category **HHI 0.7320** (not previously reported).
`acl_abuse` carries **4,754 of 5,608** edges.

**Exposure to unsourced weights in the graph is small: 67 edges.**
`AddKeyCredentialLink` 66, `ReadGMSAPassword` 1. The other **ten** unsourced
types have **zero** edges in this collection — they matter to the census only as
*retype targets*, never as present structure. That distinction is load-bearing
for Study A and is easy to lose.

### 1.5 Where repeat mass actually comes from

Unperturbed optimal routes, all 24 principals, `k = 1`:

| | |
|---|---|
| principals with `R(P*) > 0` | **7 of 24** (consistent with the screen firing for 17) |
| the repeating category | **`acl_abuse` on 6 of those 7**; `group_membership` on `DROGON` (MemberOf ×3) |
| largest repeat mass | `TYWIN` and `JAIME`, `R = 25.0` (`acl_abuse` ×7) |

**So `R` is, on this collection, almost a single category's statistic.** Any
partition change that does not touch `acl_abuse` cannot move `R` on 6 of the 7
routes that have any. This is the single most useful fact for designing Study B,
and it is why §3 does not propose a broad sweep of partitions.

Category pairs that **co-occur** on a baseline route — these are exactly the
merges that would *create* new repeat mass where there is none today:

| merge candidate | baseline routes it would affect |
|---|---:|
| `acl_abuse` ∪ `group_membership` | **9 of 24** |
| `acl_abuse` ∪ `domain_replication` | **7** |
| `acl_abuse` ∪ `structural`, `domain_replication` ∪ `group_membership` | 2 each |
| 8 further pairs | 1 each |

### 1.6 The 84 switches, and the 32

Recounted from `census_pairs.csv.gz` against the weight table's own provenance
fields:

| | count |
|---|---:|
| genuine switches at `K = 2` | 84 |
| **`new_type` unsourced** | **32** |
| `old_type` unsourced | **0** |
| either type sourced but carrying **no ATT&CK ID** | **73** |
| either type carrying a `*_none_found` half | **66** |
| distinct perturbed edges | 24 |
| distinct configurations | 76 |
| distinct principals | 4 (`SQL_SVC` 46, `VAGRANT` 22, `ROBB.STARK` 8, `CATELYN.STARK` 8) |

The 32 decompose exactly: **`CanRDP` 19, `WriteAccountRestrictions` 7,
`AddKeyCredentialLink` 2, `WriteSPN` 2, `CanPSRemote` 2.** Four of those five
types have **no edge at all** in the collection; they enter only as retype
targets. `AddKeyCredentialLink` is the exception, with 66.

`old_type` composition: `MemberOf` 42, `HasSession` 10, `SQLAdmin` 10,
`WriteDacl` 7, `WriteOwner` 7, `GenericWrite` 6, `DCSync` 1, `Owns` 1.
`ΔR ∈ {−0.3, −3.5, −3.6, −4.0}`, `ΔB ∈ {0, 0.2, 0.4, 0.5, 1.0, 1.5, 2.5}`,
nine distinct `k*`, maximum **1.667**.

### 1.7 One scenario family is provably uninformative, and here is the proof

Under a **global** rescaling `w → c·w`, `c > 0`, every route's cost satisfies

> `C_k(P) = c · (B(P) + (k−1)R(P))`

because `B` and `R` are both linear in the weight vector. Hence for any two
routes `ΔC(k)` scales by `c`, every `argmin` is unchanged, every route-identity
outcome is unchanged, and

> `k* = 1 − ΔB/ΔR = 1 − (cΔB)/(cΔR)`

is unchanged. **Global scaling cannot change a single reported outcome**, and it
is excluded from the scenario set as a matter of proof rather than judgement.
Only changes to *relative* weights can be informative.

The same linearity yields the exact local analysis in §2.2, which is the cheapest
useful instrument in this whole design.

---

## 2. Study A — weight-value sensitivity

### 2.1 Epistemic classes, kept separate

The brief's four categories map onto four things that must never be aggregated
into one "robustness" verdict, because they answer different questions:

| class | question | status of the alternative values |
|---|---|---|
| **Ordinal** | do conclusions depend only on the *ordering* of loudness? | order-preserving by construction |
| **Relative-weight** | do they depend on the *spacing* between ranks? | order-preserving, spacing varied |
| **Uncertainty** | do they survive the weights we admit we do not know? | bounded by documented reasoning |
| **Stress** | can the finding be broken at all, and by what? | order-changing, deliberately implausible |

Every scenario below declares its class and whether it preserves the weak order.

### 2.2 A-analytic — exact local stability radii, no census required

**Run this first; it is minutes of compute and it is exact.**

For a fixed pair of routes `(P, Q)`, `ΔC(k) = ΔB + (k−1)ΔR` is **linear in the
weight vector `w`**. Each of the 84 switches is certified by one strict
inequality, `C_K(P*_K) < C_K(P*₁)`. So for each switch and each relationship type
`t` appearing on either route we can solve for the exact value of `w_t` at which
that inequality becomes an equality — the **breakeven weight** — by division,
with no search.

Outputs, per switch, per involved type: the breakeven `w_t`, the signed margin,
and the multiplicative radius `|w_t^breakeven / w_t − 1|`.

**Precisely what this does and does not establish.** It is a *local* certificate,
exactly analogous to the paper's `k`-certificate: it holds **while the same two
routes remain the optimum pair**. Moving `w_t` far enough changes which routes are
optimal, and past that point the linear form describes nothing. So:

- a **small** radius is conclusive evidence of fragility — the switch is one
  modest weight change from vanishing;
- a **large** radius is *not* evidence of robustness, because a third route may
  take over first.

The honest deliverable is therefore a table of fragility, plus a statement that
radii above the nearest route-change boundary are not interpreted. Scenarios in
§2.3 are what test the global question.

This instrument is the sharpest available answer to *"how much do the 32 matter?"*
It gives, for `CanRDP`, `WriteAccountRestrictions`, `AddKeyCredentialLink`,
`WriteSPN` and `CanPSRemote`, the exact weight at which each of their 32 switches
disappears.

### 2.3 Scenario set

`A0` is the control and is not optional.

| id | class | order | definition | documented rationale |
|---|---|---|---|---|
| **A0** | control | — | `PROVISIONAL_WEIGHTS` unchanged | must reproduce the census **exactly** — 84 switches, same configurations, same `k*` values. If it does not, the scenario harness is wrong and nothing else is interpretable. |
| **A1a** | ordinal | preserved | replace the 11 distinct values by their **ranks** 1…11 | the table was derived as a coarse ordering of relative loudness, not as a measurement (`RiskWeight.rationale` is explicitly *"reasoning, not a citation"*). If conclusions survive any strictly monotone reparameterisation they rest on the order alone. |
| **A1b** | relative | preserved | rank ladder with **convex** spacing (`rank²`, renormalised) | widens the gaps between high ranks; tests whether the result needs the *near-equality* of the 4.0 bucket with its neighbours. |
| **A1c** | relative | preserved | rank ladder with **concave** spacing (`√rank`) | compresses the high end — the opposite perturbation to A1b, so the two bracket the spacing question. |
| **A2a** | uncertainty | may change | all **12 unsourced** weights moved to the **floor** of their documented band | these are the values the project itself refuses to report (`require_sourced` raises on them). The floor/ceiling pair brackets what is admitted to be unknown. |
| **A2b** | uncertainty | may change | all 12 unsourced weights moved to the **ceiling** of their band | as A2a. |
| **A3** | uncertainty | may change | the **18** weights with a `*_none_found` half moved toward the floor of their band in proportion to the missing half | `RiskWeight.channels`' own docstring records the precedent: the Shape D edges were first derived from native auditing alone and were wrong *because* a half was omitted. A one-sided weight is a known failure mode in this table, not a hypothetical. |
| **A4a** | stress | destroyed | **all costable weights flat** at one value | removes every static distinction, so any remaining route selection is attributable to the history term alone. The cleanest isolation of the mechanism, and a deliberate non-model. |
| **A4b** | stress | inverted | reverse the ordering | has **no** claim to plausibility and is labelled a falsification probe: it answers "is the result order-dependent at all?" and nothing else. |
| **excluded** | — | — | global scaling `w → c·w` | **provably** cannot change any outcome (§1.7). |

**The bands in A2 and A3 are the design's weakest point and must be fixed before
execution, not during.** They must be derived, in writing, from constraints that
already exist in the repository rather than invented:

- the **component-subsumption invariant** already enforced by
  `test_no_composite_is_quieter_than_a_component_it_subsumes` — a composite may
  not be quieter than a component it subsumes (the known pending case is
  `SyncLAPSPassword` at 2.5 against components at 6.5);
- the **sourced neighbours** of each unsourced type in its own category;
- the table's existing 11-value lattice, so bands are chosen on that lattice
  rather than as free reals.

**No alternative value in this study is an empirical detection probability, and
no band is a confidence interval.** They are bounds on a modelling choice.

### 2.4 Outcomes, with denominators

Per scenario, reported as numerator / denominator with no bare percentages:

| outcome | denominator |
|---|---|
| baseline route identity changed vs A0 | 24 principals |
| baseline optimal cost changed; signed delta | 24 |
| `R(P*) = 0` screen fire rate | 24 principals, and 426,384 pairs |
| genuine switches at `K = 2` | 426,384 pairs |
| switch count at each `k ∈ {1.2, 1.5, 2, 3, 5}`; is the nesting preserved | 426,384 each |
| **of the original 84: persisted / vanished** | 84 |
| **new switches not among the 84** | count, with configurations listed |
| of the **32** unsourced-involving switches: persisted / vanished | 32 |
| false-invariant certifications | feasible pairs |
| modal-weight share, weight HHI, category HHI | 5,608 walkable edges |
| which r3 claims the scenario would alter, named individually | — |

**Two of those rows are not evidence and must be labelled so.** The
concentration statistics are *functions of the weight vector*: under a weight
scenario they move **by construction**, and reporting a moved HHI as a finding
would be circular. They are recomputed only so that a reader can see which
graph-level description accompanies each scenario.

---

## 3. Study B — category-partition sensitivity

### 3.1 Why this study is small and targeted

§1.5 measured it: repeat mass on this collection is `acl_abuse` on 6 of the 7
routes that have any. A partition sweep that does not touch `acl_abuse` would be
expensive and uninformative. The design therefore proposes **five** partitions,
each chosen because a specific mechanism predicts it will move a specific number.

### 3.2 The partitions

| id | `C` (expansion view) | rule | semantic basis |
|---|---:|---|---|
| **P0** | **10** | current `EDGE_CATEGORIES` | control; must reproduce the census exactly |
| **P1** | **12** | split `acl_abuse` four ways: `acl_dacl_sacl` = {GenericAll, GenericWrite, WriteDacl, WriteOwner, Owns}; `acl_group_write` = {AddMember, AddSelf}; `acl_cred_object` = {AddKeyCredentialLink, WriteSPN, WriteAccountRestrictions, WriteGPLink}; remainder unchanged | **named in the model's own source.** `history_cost_fn`'s docstring states the deficiency verbatim: *"`acl_abuse` holds both the Shape D writes (SACL + a script-block rule) and `AddMember`/`AddSelf` (default channel, no endpoint rule) — different events, different baseline halves, different severities, no shared rule."* The split follows the `channels` field, which is structured data, not prose: the five SACL-dependent writes all carry `native_ad_sacl` + `endpoint_named_rule`; AddMember/AddSelf carry `native_default_channel` + `endpoint_none_found`. |
| **P2a** | **9** | merge `acl_abuse` ∪ `group_membership` | the pair co-occurring on **9 of 24** baseline routes — the coarsening with the most power to *create* repeat mass. Defensible reading: writing a DACL and writing a group membership both end in "modify an object's authorisation data", and `AddMember`/`AddSelf` are already inside `acl_abuse` while `MemberOf` is not. |
| **P2b** | **9** | merge `acl_abuse` ∪ `domain_replication` | co-occurs on **7 of 24**, and every one of those is a route that terminates in `DCSync`. Tests whether the terminal replication step is "another ACL abuse" for repeat-penalty purposes. |
| **P3** | **3** | coarse grouping: `manipulate` = acl_abuse ∪ group_membership ∪ delegation ∪ structural; `credentials` = credential_access ∪ domain_replication ∪ session ∪ trust; `execute` = remote_execution ∪ local_admin | the limiting coarse case. **Labelled as our grouping, not ATT&CK's**: only **14 of 35** weights carry a verified ATT&CK ID, so a genuine tactic-level partition is not constructible from this table without inventing 21 mappings. §10 Q4. |
| **P4** | **30** | one category per relationship type | the limiting fine case: `R` then counts only exact-type repeats. Mechanically predicts the largest drop in `R`, since `acl_abuse` ×7 becomes `GenericAll` ×2 plus five singletons. |

**Unmapped and anomalous types.** `TrustedBy` (weight, no category) must be
excluded explicitly or it raises. The four categorised-but-unweighted structural
types are untraversable and unaffected. Types without a verified ATT&CK ID keep
their current category under P1, P2a, P2b and P4; under P3 they are grouped by
our stated rule, which is exactly why P3 needs approval.

### 3.3 State-space implications — measured, not estimated

Reachable augmented states `(node, category-set)` within `max_hops = 20`, pooled
over all 24 entry principals, enumerated by pure reachability with **no costs and
no routes computed**, so this probe yields no robustness outcome:

| partition | `C` | nominal `\|V\|·2^C` | **reachable states** | ratio to nominal |
|---|---:|---:|---:|---:|
| P0 current | 10 | 801,792 | **3,786** | 0.47 % |
| P1 split `acl_abuse` | 12 | 3,207,168 | **6,895** | 0.21 % |
| P2a merge acl+group | 9 | 400,896 | **2,679** | 0.67 % |
| P3 coarse 3-way | 3 | 6,264 | **1,080** | 17 % |
| P4 per relationship type | 30 | 840,739,848,192 | **184,381** | 2 × 10⁻⁵ % |

**The `2^C` blow-up does not happen on this graph.** Even the finest partition
reaches 184,381 states — 49× P0 and entirely tractable. The nominal bound is
irrelevant because the implementation keys states on `frozenset`, so only
reachable combinations materialise, and a route of ≤ 20 hops can hold at most 20
distinct categories. **P4 is feasible**, which was the main open question in this
study and the reason r3 named the partition sweep as unrun rather than
impossible.

Per-solve cost scales roughly with explored states, so P4 should be budgeted at
≈ 50× P0 (§7).

### 3.4 Does a partition change the objective, and does the certificate survive?

**The objective's *form* is unchanged; its *value* is not.** For any partition,
cost is still "static weight on first use of the group, `w·k` on later uses", so

> `C_k(P) = B(P) + (k−1)R_Π(P)`

remains **affine in `k`**, with only `R_Π` depending on the partition `Π`. `B` is
partition-independent. Therefore:

- the **endpoint theorem** of §7.1 of the manuscript holds under every partition
  — it needs only affinity in `k` and a `k`-independent feasible set, neither of
  which involves `Π`;
- `cost_at_k` and `crossover_k` are partition-agnostic as written;
- **but `repeat_mass` and `decompose` call `category_of`**, so running them
  against a non-production partition would compute the wrong `R` **silently** and
  every certification would be void.

**So each partition requires a newly verified decomposition, not a new theorem.**
The verification is mechanical and must be a hard gate: for every route solved,
assert `B + (k−1)R_Π` equals the search's own returned cost to 1e-9. That check is
already implemented and already validated at scale — it is what
`validate_non_switch_reference.decompose_route` does, and it ran clean on 426,300
routes.

### 3.5 Implementation route, chosen to leave the model untouched

Two options were considered:

1. **Monkeypatch `ad_schema.category_of`.** Rejected: it mutates process-global
   state shared with the dashboard, the production planner and the test suite,
   and a leaked patch would corrupt a baseline run in a way no assertion would
   catch.
2. **A partition-parameterised study module** that takes `cat_of: Callable[[str],
   str]` and threads it through cost, state construction and decomposition.
   **Recommended.** `stealthpath/` is not modified at all.

The starting point already exists and is validated:
`tools/validate_non_switch_reference.py::label_correcting_route` is a complete
history-aware Pareto search that agreed with the production planner on **426,300
pairs / 852,600 solves**. Generalising it from `category_of` to an injected
`cat_of` is a small, reviewable change, and under the identity partition it must
continue to reproduce the production planner — a control that is already measured.

**Three correctness gates before any Study B outcome is read:**

| gate | why it is strong |
|---|---|
| identity partition reproduces the census's 84 switches exactly | catches any error in the threading |
| **every** partition agrees with P0 at `k = 1.0` | §1.3 — the repeat branch cannot fire, so disagreement proves a bug, with no reference to the expected answer |
| `B + (k−1)R_Π` equals the returned cost on every route | catches a decomposition that was not re-parameterised |

### 3.6 Outcomes

As §2.4, plus two partition-specific rows:

- `R_Π(P*)` per principal, against P0's `R` — the direct mechanism measurement,
  and the one with a predicted sign: finer partitions push `R` toward 0, coarser
  partitions raise it;
- the screen's fire rate under `Π`, since `R_Π(P*) = 0` is what the screen tests;
- reachable-state count and wall time per solve, for the complexity claim in
  manuscript §6.4.

**A predicted direction is pre-committed here, so the study can be wrong.** r3
limitation 3 already states it: a finer partition creates fewer repeats per
route, pushing `R` toward zero, making the screen fire more often and reducing
the switch count below 84; a coarser partition does the reverse. **If P1 or P4
raises the switch count, or P2a/P2b lowers it, the stated mechanism is wrong and
that is the finding.**

---

## 4. Joint sensitivity

**No Cartesian grid.** 10 weight scenarios × 6 partitions = 60 cells, most of
them uninterpretable, and the multiplicity would make any single striking cell
meaningless.

Weights and partition interact through exactly one quantity: **`R`**. A weight
scenario changes the *size* of each repeat charge; a partition changes *which*
steps are charged. So the informative joint cells are the ones where both act on
the same edges — and §1.5 says those edges are `acl_abuse`.

| cell | pair | the confound it resolves |
|---|---|---|
| **J1** | A1a × P1 | is the result an artifact of **both** the arbitrary values **and** the lumped `acl_abuse` category? The single most likely joint explanation, since `acl_abuse` is both the modal-weight bucket and the only repeating category. |
| **J2** | A2a/A2b × P1 | do the 32 unsourced-involving switches survive when the unknown weights move **and** their category is split? `CanRDP` and `CanPSRemote` are `remote_execution`; `WriteAccountRestrictions`, `AddKeyCredentialLink`, `WriteSPN` all move into `acl_cred_object` under P1 — so P1 is the partition that most changes their repeat behaviour. |
| **J3** | A4a × P0 | flat weights under the current partition: isolates the history term with no static signal at all. Not a model; a mechanism probe. |

**Three cells, each with a written reason.** No cell is included to fill a grid.

---

## 5. Experimental discipline

These analyses are designed **after** the primary census was observed and
analysed. Accordingly:

| commitment | mechanism |
|---|---|
| labelled **secondary, post-hoc robustness analyses** | stated in the new protocol's title and in every output artifact's `experiment` field; never described as preregistered confirmatory tests |
| a **new protocol frozen before any sensitivity outcome is computed** | a new `docs/conference_2026/17_ROBUSTNESS_PREREGISTRATION.md`, SHA-256 recorded in the runner and re-hashed at run time, exactly as `boundary_census.py` does with `03_…md` |
| the original preregistration and primary results **immutable** | `03_BOUNDARY_PREREGISTRATION.md` and all `census_*` artifacts are read-only inputs; their digests are asserted at run time and re-verified afterwards |
| outputs stored **separately** | `results/conference_2026/robustness/` only |
| the baseline model unchanged | `stealthpath/` not modified; §3.5 |
| r3 and earlier revisions unchanged | a finding would go into an r4, not into r3 |
| deviations documented | append-only deviation appendix in the new protocol |

**Descriptive comparison, not hypothesis testing.** The scenario set is finite,
chosen, and not a sample from any population; the graph is fixed. A p-value over
scenarios would be answering a question nobody asked. The protocol should
therefore commit to **tables of counts with denominators** and to the
pre-committed directional prediction in §3.6, and to **no significance test at
all** unless a specific comparison is both paired and over a population — which
none of these is.

**One primary outcome, declared in advance.** Recommended:
**the genuine-switch count at `K = 2` over all 426,384 pairs**, because it is the
paper's headline and every other row is secondary to it. Everything else is
descriptive, and all scenarios are reported whatever they show.

---

## 6. Computational estimates

### 6.1 Measured unit costs

| measurement | value | how obtained |
|---|---|---|
| census mean per configuration (24 principals × 6 `k`) | **395.97 ms** | `census_summary.json`, the real run |
| ⇒ per solve, census-realistic | **2.75 ms** | 395.97 / 144 |
| per solve, unperturbed graph, production search | **0.59–0.60 ms** | measured this pass, 24 principals at `k = 1` and `k = 2` |
| `perturb()` | **0.43 ms** | measured this pass |
| parallel scaling achieved | **12× on 12 workers** | the r3 validation: 247,967 pairs in 783.9 s |
| memory per worker | **≈ 250 MB** | observed in the r3 validation |

The 4.6× gap between the two per-solve figures is per-pair bookkeeping and
heavier perturbed graphs. **All budgets below use the census-realistic
2.75 ms/solve**, which is the conservative choice.

### 6.2 Cost of one scenario

| design | solves | 1 process | 12 workers |
|---|---:|---:|---:|
| full census, 6 `k` values (census replication) | 2,559,  | ≈ 2.0 h | **≈ 10 min** |
| full census, endpoints only (`k = 1, 2`) | 852,768 | ≈ 39 min | **≈ 3.5 min** |
| full census, 5-point `k` grid | 2,131,920 | ≈ 1.6 h | ≈ 8 min |
| targeted: the 76 switch configurations × 24 principals × 2 `k` | 3,648 | **≈ 10 s** | — |
| P4 partition (≈ 50× state cost), endpoints only | 852,768 | ≈ 33 h | **≈ 2.7 h** |

*(The 6-`k` row's solve count is 426,384 × 6 = 2,558,304.)*

### 6.3 Does every scenario need all 426,384 pairs?

**No — but what the cheap option can answer is strictly limited, and that limit
decides the design.**

| question | cheapest sound instrument |
|---|---|
| do the **84** survive? which of the **32** survive? | the **targeted** 76 configurations, ≈ 10 s — plus A-analytic, which is exact |
| does the **switch rate** change? do **new** switches appear? | **the full census.** Nothing less can find a switch where the baseline had none, and a scenario's whole point is that it may create one. |
| does the **screen's** fire rate change? | 24 principals, ≈ 30 ms — `R(P*)` on the unperturbed graph |
| do **baseline routes** change? | 24 principals, ≈ 30 ms |
| does the **certificate** stay sound? | full census, since certification is per pair |

**This is the trade the brief warns against, so it is resolved explicitly: any
scenario whose reported outcome includes a switch *rate* gets the full census.**
The targeted run is used only for persistence questions, and never reported as a
rate.

### 6.4 Total budget for the recommended minimum (§9)

| item | solves | 12 workers |
|---|---:|---:|
| A-analytic | 0 (closed form) | < 1 min |
| A0 control, full census, 6 `k` | 2,558,304 | ≈ 10 min |
| A1a, A2a, A2b, endpoints only | 3 × 852,768 | ≈ 11 min |
| P1, P2a, endpoints only (P1 ≈ 1.8× state cost) | 2 × 852,768 | ≈ 12 min |
| J1, endpoints only | 852,768 | ≈ 6 min |
| headline scenario, 5-point `k` grid | 2,131,920 | ≈ 8 min |
| independent-reference validation of every classification change | ≪ 1 % of the above | ≈ 5 min |
| **total** | **≈ 12.6 M solves** | **≈ 55 min** |

Memory ≈ 3 GB at 12 workers. Disk: one `pairs.csv.gz` per scenario at ≈ 2 MB,
plus summaries — under 50 MB for the whole programme.

**P4 is excluded from the minimum** at ≈ 2.7 h, and proposed as a single
follow-on run if P1 shows an effect.

### 6.5 Independent validation inside the study

Per r3's practice, the independent Pareto reference is applied to **every pair
whose classification changes** under any scenario, plus a positive control that
the reference still detects the scenario's own switches. Classification changes
are expected to number in the hundreds, so this is a rounding error on the
budget and is **not** optional: a scenario that *creates* switches is exactly
where a search bug would masquerade as a finding.

---

## 7. Risks and limitations

### 7.1 What this programme cannot establish

- **Not calibration.** No alternative value is a measured detection probability;
  no band is a confidence interval. Every scenario is a modelling choice, and the
  study measures sensitivity to choices, not agreement with reality.
- **Not invariance.** A finite scenario set can show the finding *survives these
  scenarios*. It can never show invariance across all weight functions or all
  partitions. The word "invariant" must not appear in the results.
- **Not generality.** One collection, before and after. A robustness result on
  one graph is still a result about one graph.
- **Not a repair of the shared-objective limitation.** This study varies the
  objective, which is more than r3's validation could do — but it varies it
  within one family (`B + (k−1)R`, proportional repeat, set-valued history). A
  different history formulation is a different paper.

### 7.2 Risks to the study's own validity

| risk | mitigation |
|---|---|
| **New code is wrong and the "robustness" is an artifact of the harness.** The single largest risk, because Study B needs a partition-parameterised search that does not exist today. | three hard gates in §3.5: identity partition reproduces the 84; every partition agrees with P0 at `k = 1`; the decomposition identity holds on every route. All three are cheap, and the first two need no expected answer. |
| **Band choice drives the A2/A3 result.** | bands fixed in the frozen protocol, derived from the subsumption invariant, sourced neighbours and the existing 11-value lattice; both directions (floor and ceiling) always reported. |
| **Multiplicity and cherry-picking.** 10 weight scenarios × ~12 outcomes invites a striking cell. | frozen scenario list; one declared primary outcome; **every** scenario reported whatever it shows; no significance testing. |
| **Circular statistics.** Concentration measures are functions of the weights. | labelled as recomputed descriptors, never as evidence (§2.4). |
| **`TrustedBy` raises `KeyError`.** | explicit exclusion in the harness, with a test. |
| **Silent wrong `R`** if `decompose` is used with a non-production partition. | the decomposition identity gate; and the study module never imports `certificate.decompose`. |
| **A partition that changes the *feasible set*.** | none proposed does — partitions touch only cost. Asserted, not assumed: hop counts and feasibility must match P0 at every `k`. |
| **Interpreting a large A-analytic radius as robustness.** | §2.2 states the boundary; radii beyond the nearest route change are not interpreted. |
| **Scope creep into a new experiment programme.** | the minimum in §9 is six census-scale runs; anything beyond needs its own approval. |

### 7.3 Known asymmetry worth stating in advance

A finer partition can only **reduce** `R` (splitting a group cannot create a
repeat); a coarser partition can only **increase** it. Since the screen fires
when `R(P*) = 0` and switches require `ΔR < 0`, the mechanism predicts that
**coarsening is the direction that can produce new switches** and refinement the
direction that removes them. P2a and P2b are therefore the scenarios most likely
to move the headline count upward, and they deserve the same scrutiny a positive
result always does.

---

## 8. Recommended minimum experiment

Ordered so that each step can stop the programme if it answers the question.

| # | step | cost | what it decides |
|---|---|---|---|
| **1** | **A-analytic**: exact breakeven weight and stability radius for all 84 switches, every involved relationship type | minutes, closed form | if the 32 unsourced-involving switches have tiny radii, fragility is established immediately and cheaply, and the rest of Study A becomes confirmation rather than discovery |
| **2** | **Build the partition-parameterised harness and pass all three gates** (§3.5) | ≈ 15 min including the A0/P0 control census | nothing is interpretable before this; the control census is also scenario A0 |
| **3** | **P1** (split `acl_abuse`) and **P2a** (merge acl ∪ group), full census, endpoints | ≈ 12 min | the two highest-leverage partitions, one in each direction. If both leave the count at 84, partition sensitivity is not the explanation. |
| **4** | **A1a** (rank), **A2a**/**A2b** (unsourced floor/ceiling), full census, endpoints | ≈ 11 min | ordinal dependence, and the unsourced-weight exposure that r3 names |
| **5** | **J1** (A1a × P1), full census, endpoints | ≈ 6 min | the one joint confound worth a cell |
| **6** | **5-point `k` grid** on whichever single scenario moved the count most | ≈ 8 min | whether the 31 → 58 → 84 → 90 → 94 nesting is scenario-dependent |
| **7** | **Independent-reference validation** of every classification change, with positive control | ≈ 5 min | a created switch is where a bug would look like a finding |

**Total ≈ 1 hour on 12 workers.** Deferred unless step 3 shows an effect: P2b,
P3, P4, A1b, A1c, A3, A4a, A4b, J2, J3.

Deliverables: `17_ROBUSTNESS_PREREGISTRATION.md` (frozen first),
`18_ROBUSTNESS_RESULTS.md`, `results/conference_2026/robustness/` with one
summary and one pairs file per scenario, and a scenario-by-claim table saying
which r3 statements each result bears on.

---

## 9. What would change the paper, and what would not

Stated now, before any outcome, so the interpretation is not chosen afterwards.

| observation | consequence for r3 |
|---|---|
| all scenarios keep the count at 84 and the 24 baseline routes | limitation 3 is **narrowed, not removed**: "robust across these 9 scenarios and 3 partitions" — never "robust" unqualified |
| a partition changes the count materially | the central negative result is **partly an artifact of the taxonomy**, and the paper must say so in the abstract, not only in limitations |
| the 32 unsourced-involving switches vanish under A2a or A2b | the headline 84 becomes **84 of which 32 are weight-dependent**, which strengthens the paper by sharpening it |
| A4a (flat weights) still produces switches | the history term does real work independent of the static table — a positive result the paper does not currently have |
| A1a (rank) changes nothing | the conclusions depend only on the weight **ordering**, which is the strongest defensible claim available from this table and worth stating plainly |

---

## 10. Questions requiring approval before execution

1. **Bands for A2/A3.** Do you want the unsourced-weight bands derived
   mechanically — min and max of the sourced weights in the same category,
   snapped to the existing 11-value lattice, subject to the subsumption
   invariant — or hand-specified per type with a written rationale each? The
   mechanical rule is reproducible and defensible; the hand rule is more
   faithful and slower, and it reopens the sourcing method the project closed.
2. **Does A2 cross the sourcing gate?** `require_sourced()` exists to stop
   unsourced weights backing a reported number, and A2 reports numbers computed
   *from* unsourced weights on purpose. I read that as legitimate — the whole
   point is to quantify the exposure — but it is a deliberate step past a
   standing project rule and should be your call, with the result labelled
   accordingly.
3. **Is P1's split acceptable as "documented", given its basis is the
   `channels` field plus the `history_cost_fn` docstring** rather than an
   external taxonomy? I believe it is the strongest in-repository basis
   available, but it is our own grouping.
4. **P3 and ATT&CK.** Only 14 of 35 weights carry a verified ATT&CK ID, so a
   genuine tactic-level partition is not constructible without inventing 21
   mappings. Options: (a) drop P3; (b) keep it, labelled explicitly as our
   grouping and not ATT&CK's; (c) restrict it to the 14 mapped types and treat
   the other 21 as singletons. I recommend (b) with the label, or (a) if you
   would rather not defend a grouping at all.
5. **Primary outcome.** Confirm the genuine-switch count at `K = 2` over
   426,384 pairs as the single declared primary, with everything else
   descriptive.
6. **Scope.** Confirm the §8 minimum (≈ 1 h) rather than the full set
   (≈ 4 h including P4), and confirm that P4 runs only if P1 shows an effect.
7. **Where a finding lands.** If a scenario materially changes the headline,
   should that go into an **r4**, or into a separate robustness appendix with r3
   left as the record? r3 is untouched either way.
8. **Statistics.** Confirm descriptive tables only, with no significance test
   over scenarios, per §5.

---

## 11. Scope held in producing this design

| | |
|---|---|
| robustness experiments run | **None.** No alternative weight table or partition was evaluated for any outcome. |
| the only computation performed | measurements of the existing model and graph (§1), and a reachability-only state-space probe (§3.3) that computes no costs and no routes |
| `r3`, `r2`, `r1`, `r0` | **unchanged** |
| `stealthpath/` source | **unchanged** |
| preregistration, census outputs, frozen graph, audits `00`–`15` | **unchanged**, digests re-verified |
| results regenerated | none |
| committed or pushed | no |
