# 17 — Robustness Protocol: Weight-Value and Category-Partition Sensitivity (v1)

**Date frozen:** 2026-11-30
**Version:** v1. This file is never edited after its SHA-256 is recorded. Changes
are made only by separate, versioned amendment files (§13).

> **This protocol governs secondary, post-hoc robustness analyses designed after
> the primary census outcomes were observed. It does not retroactively
> preregister the original experiment or convert these analyses into
> confirmatory tests of its hypotheses.**

Everything here is fixed **before** any robustness outcome is computed. At the
time of freezing, no alternative weight table and no alternative partition has
been evaluated for any route, cost, switch or certificate outcome.

| input, asserted by digest at run time | SHA-256 |
|---|---|
| `data/goad_graph.json` | `3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2` |
| `docs/conference_2026/03_BOUNDARY_PREREGISTRATION.md` (primary protocol, read-only) | `d6b78678bd25a11a91c6458b8222a12d19b63d27ac714565dac8ff46a94d72c9` |
| `results/conference_2026/census_pairs.csv.gz` (primary result, read-only) | `81bea09b577d8ed1dd4ef8088b085ea8976502edc407490d571d8f112d3bdd10` |
| `docs/conference_2026/robustness/scenarios_v1.json` (**all Study A values**) | `44c023843d97e9cdd613c4f62f8c4d68416b979400c68005986b90d66f5b4ef2` |
| this file | recorded in `17_ROBUSTNESS_PREREGISTRATION.sha256` and in `17B` |

Supporting documents: `16_ROBUSTNESS_STUDY_DESIGN.md` (design rationale),
`17A_WEIGHT_BAND_DERIVATION.md` (derived values), `17B_ROBUSTNESS_PROTOCOL_REVIEW.md`
(review and open author decisions).

---

## 1. Question

> Do the paper's census findings — chiefly the count of history-aware route
> switches over `k ∈ (1, 2]` — depend on the particular detection-weight values
> and the particular technique-category partition the model uses?

**Scope of any answer.** This one frozen collection, this cost family
(`C_k = B + (k−1)R`, proportional repeat penalty, set-valued history), and the
finite scenario set below. No answer generalises to other directories, to other
history formulations, or to weight functions or partitions outside the set.

---

## 2. Fixed frame — identical to the primary census

Nothing in the frame varies across scenarios.

| element | value |
|---|---|
| graph view | `AttackGraph.load(goad_graph.json).with_gpo_expansion()` |
| allowed set | `DEFAULT_TRAVERSAL_SET ∪ GPO_EXPANSION_EDGES` — 30 types |
| targets | `view.tier0_targets()` — 8 |
| entry principals | the 24 recorded in `census_summary.json` `frame.entry_names`, by name |
| perturbable cone | the 658 census cone edges, by edge index |
| retype universe | the 28 costable types, as in the census |
| configurations | the 17,766 census configurations, in census enumeration order |
| pairs | **426,384** |
| strata | **production strata**, by the new type's production weight (within-modal 9 types, across-modal 19). Never relabelled by a scenario. |
| `max_hops` | 20 |
| `k` grid | `{1.0, 1.2, 1.5, 2.0, 3.0, 5.0}` for every scenario, except P4 (§5.3) |
| primary `K` | 2.0 |

Entries and cone are determined by reachability, which no weight or partition
changes; they are nonetheless taken from the census record rather than
re-derived, so the frame is provably identical.

---

## 3. Outcome definitions — the census definitions, under the scenario

For a pair under scenario `S` (weight table `T_S`, partition `Π_S`):

- `P*₁` — the `k = 1` optimal route. **Always** solved by the production
  `exact_history_search` with `history_cost_fn(table=T_S, k=1.0)`. At `k = 1` the
  repeat branch charges `w·1.0`, so the partition cannot affect any cost; using
  one search for `P*₁` in every scenario removes the possibility that a partition
  harness picks a different member of the same co-optimal set by tie-break and
  thereby changes `R(P*₁)` — an artifact that would otherwise masquerade as a
  partition effect.
- `P*_K` — the `k = K` optimal route under `T_S` and `Π_S`.
- `B`, `R_Π` — base mass and repeat mass under `T_S` and `Π_S`.
- `route_change` — relationship-type sequence of `P*₁` ≠ that of `P*_K`.
- `certified` — `B(P*₁) + (K−1)R_Π(P*₁)` equals `C_K(P*_K)` within 1e-9.
- **`genuine_switch`** — `route_change` and `C_K(P*_K) < B(P*₁) + (K−1)R_Π(P*₁) − 1e-9`.
- `tie` — `route_change` and `certified`; recorded, never counted as a switch.
- `switch_at_k` — the same test at each `k` in the grid.

These are the B8 definitions of the primary protocol, applied to `T_S` and `Π_S`.

---

## 4. Study A — weight-value scenarios

All values are those in `scenarios_v1.json` (digest above). Their derivation is
documented in `17A`. Partition: production (`Π = P0`).

| id | class | weak order | content |
|---|---|---|---|
| **A0** | control | — | production table, unchanged |
| **A1a** | ordinal | preserved, 0 / 378 flips | rank ladder, equal spacing on `[0.1, 10]` |
| **A1b** | relative-weight | preserved | rank ladder, convex (`r²`) |
| **A1c** | relative-weight | preserved | rank ladder, concave (`√r`) |
| **A2a** | uncertainty | changed, 120 / 378 | each resolved unsourced type → its category's sourced **floor** |
| **A2b** | uncertainty | changed, 144 / 378 | each resolved unsourced type → its category's sourced **ceiling** |
| **A3** | uncertainty | changed, 32 / 378 | sourced types with a `*_none_found` half moved toward their category's sourced floor |
| **A4a** | stress | destroyed | every weight 4.0 |
| **A4b** | stress | inverted | lattice reversal |

**Provenance discipline.** Every Study A output records, per type, the scenario
value, the production value, production sourcing status, and the provenance
labels from `scenarios_v1.json`, including `hypothetical_unsourced_scenario`
wherever an unsourced type takes a scenario value. Scenario tables are built in
memory by `dataclasses.replace(weight=…)`; `stealthpath/risk.py` is not modified;
`require_sourced()` raises on every scenario table that contains an unsourced
entry, as it does on production. **No scenario value is reported, described or
interpreted as a detection probability.**

**Excluded by proof:** global rescaling, which cannot change any outcome
(`16` §1.7).

**Unresolved type:** `TrustedBy` — no category, so no A2 band. It is held at its
production value; it is not traversable, so it cannot enter any search.

---

## 5. Study B — category partitions

Weight table: production (`T = A0`).

### 5.1 Retained

| id | `C` | mapping | source basis | reachable states † |
|---|---:|---|---|---:|
| **P0** | 10 | production `EDGE_CATEGORIES` | control | 3,786 |
| **P1** | 12 | `acl_abuse` split three ways; every other type unchanged:<br>`acl_sacl_write` = {GenericAll, GenericWrite, Owns, WriteDacl, WriteOwner}<br>`acl_membership_write` = {AddMember, AddSelf}<br>`acl_residual_unsourced` = {AddKeyCredentialLink, WriteAccountRestrictions, WriteSPN, WriteGPLink} | `history_cost_fn`'s own docstring names this deficiency; the split follows the structured `channels` field — the five SACL writes all carry `native_ad_sacl` + `endpoint_named_rule`, AddMember/AddSelf both carry `native_default_channel` + `endpoint_none_found`. **The residual four are all unsourced with empty `channels`**, so they are kept together exactly as production groups them, and **no semantic is claimed for that group**. | 6,895 |
| **P4** | 30 | one category per relationship type | invents no grouping: the zero-grouping limit. **Limiting-case stress probe.** | 184,381 |

† Reachable `(node, category-set)` states within 20 hops, pooled over the 24
entries, by structure-only enumeration — no costs, routes or outcomes computed.

### 5.2 Dropped

| id | reason |
|---|---|
| **P3** (coarse 3-way / ATT&CK tactic) | Only **11 of the 30** traversable types carry a verified ATT&CK technique ID (14 of 35 overall). A tactic-level partition would require inventing mappings for the other 19. Dropped per decision 4. |
| **P2a** (`acl_abuse` ∪ `group_membership`) | Not supported by source semantics, and contradicted by it: `MemberOf`'s rationale states *"No action is taken"* — it is a held token, not an operation — while every `acl_abuse` member is an operation. Merging them asserts that using a membership and writing an ACL are the same technique for repeat purposes. Its design rationale was leverage (co-occurrence on 9 baseline routes), which is not a semantic basis. |
| **P2b** (`acl_abuse` ∪ `domain_replication`) | Same: its rationale was co-occurrence on 7 routes, not a documented semantic relationship. |

**Consequence, stated in advance.** With P2a, P2b and P3 dropped, **v1 contains no
source-supported coarsening** — every retained partition refines or keeps the
production grouping. Since coarsening is the direction that can *raise* repeat
mass (`16` §7.3), v1 cannot answer whether a coarser taxonomy would create new
switches. A source-supported candidate exists (verified-technique regrouping,
`17B` §5) and may be added only by amendment.

### 5.3 State and objective consequences

- A partition changes `R_Π` and therefore `C_k` for `k > 1`. It does **not** change
  the cost function's form: cost remains static weight on a group's first use and
  `w·k` thereafter, so `C_k = B + (k−1)R_Π` stays affine in `k` and the endpoint
  theorem applies unchanged. `B` is partition-independent.
- A partition does **not** change the feasible set: feasibility depends on edges,
  hop limit and allowed types only. Asserted (Gate E), not assumed.
- **At `k = 1` every partition yields identical optimal costs.** (Gate B.)
- P4 is budgeted at **endpoints only** (`k ∈ {1, 2}`) because its state space is
  ≈ 49× P0's; its nesting outcome is therefore not reported.

---

## 6. Joint cells

Three cells, as approved. Each exists to resolve one named confound.

| id | weights × partition | confound |
|---|---|---|
| **J1** | A1a × P1 | does the result depend jointly on the arbitrary weight spacing **and** the lumped `acl_abuse` category — the modal-weight bucket and the only repeating category on 6 of 7 baseline routes with `R > 0`? |
| **J2a**, **J2b** | A2a × P1, A2b × P1 | do the 32 unsourced-involving switches survive when the unknown weights move **and** `acl_abuse` is split? |
| **J3** | A4a × P0 | flat weights under the production partition. **J3 is identical to scenario A4a**; it is computed once and reported under both labels. Flagged in `17B`. |

No other cell is run.

---

## 7. Outcomes

### 7.1 Primary

> **The number and rate of genuine switches at `K = 2` over the 426,384 frame
> pairs**, per scenario, reported as `N / 426,384` with the difference from the
> census's 84.

Descriptive. No significance test is applied across scenarios: the set is chosen,
finite, and not a sample of anything.

### 7.2 Secondary, descriptive

Every row carries its denominator; no bare percentages.

| outcome | denominator |
|---|---|
| decomposition against the census: **persisted** of the 84, **vanished** of the 84, **new** (not among the 84, listed by configuration and principal) | 84; new is a count |
| of the **32** unsourced-involving census switches: persisted, vanished | 32 |
| of the 32: how many involve a type whose A2 band is degenerate | 32 (fixed at 21 by `17A` §3.1) |
| switch count at each `k ∈ {1.2, 1.5, 2, 3, 5}`, and whether the sets are nested | 426,384 each |
| route-change count, tie count | 426,384 |
| false-invariant certifications | 426,384 feasible pairs |
| baseline (unperturbed) static route changed vs production; signed cost delta | 24 principals |
| `R(P*₁) = 0` on the unperturbed graph | 24 principals |
| `R(P*₁) = 0` over the frame | 426,384 pairs |
| Study B: `R_Π(P*₁)` per principal against `R_{P0}` | 24 |
| modal-weight share, weight HHI | 5,608 walkable edges (expansion view) and 4,991 (default set) |
| category HHI | 5,608 walkable edges |
| reachable-state count and wall time per solve | per partition |
| r3 statements the scenario bears on, named individually | — |

**Circularity rule.** Under a weight scenario the concentration statistics are
functions of the scenario's own weights, so they change **by construction**. They
are reported only as descriptors of the scenario table, labelled as such, and
never as evidence about the finding.

---

## 8. Validation gates

A gate failure **halts that scenario**. It is reported as `FAILED` with the gate,
the first failing pair and the cause. It is not rerun with changed code except
under a versioned amendment.

| gate | applies to | requirement |
|---|---|---|
| **A0 — Study A control reproduction** | Study A harness | production search with an in-memory **copy** of the production table reproduces `census_pairs.csv.gz` on all 426,384 rows: `feasible_k1`, `feasible_kK`, `k1_cost`, `kK_cost`, `route_change`, `genuine_switch`, `tie`, `certified`, and all five `switch_at_*` columns identical. |
| **A — Identity-partition reproduction** | Study B harness | the partition-parameterised harness, given `cat_of = EDGE_CATEGORIES.__getitem__`, reproduces the same columns on all 426,384 rows — and therefore the **84** switches at `K = 2`, with identical configurations and principals. |
| **B — Static-objective invariance** | every partition | at `k = 1`, feasibility and optimal cost identical to the census on all 426,384 pairs (cost within 1e-9). A different returned `k = 1` route at equal cost is recorded as a co-optimal tie and is not a failure; it cannot affect any outcome because §3 fixes `P*₁` to the production route. Any cost or feasibility difference is a failure. |
| **C — Cost reconstruction** | every scenario, every route | `B(P) + (k−1)R_Π(P)`, computed by the study's own decomposition under `T_S` and `Π_S`, equals the search's returned cost within 1e-9. The study harness **must not import** `analysis.certificate.decompose` or `repeat_mass` for any non-P0 partition, since both call the production `category_of`. |
| **D — Category coverage** | every partition | `cat_of` is defined for every one of the 30 allowed types and raises on any other; `TrustedBy ∉` allowed set is asserted. No category is created for `TrustedBy` or any other uncategorised type. |
| **E — Certificate correctness** | every partition, and every weight scenario | (i) Gate C; (ii) feasibility and minimum hop count identical across the whole `k` grid for every pair; (iii) the **independent reference** — `label_correcting_route` generalised to take `cat_of` and a table, a structurally different implementation from the Study B harness — re-solves every pair whose `genuine_switch`, `route_change` or `certified` value differs from the census, with 0 disagreements; (iv) **positive control**: the reference detects every genuine switch the scenario reports; (v) a deterministic stratified sample — the `validate_non_switch_interior.py` cell design, seed 20261129, 3 per cell — solved by the reference at `k ∈ {1.25, 1.5, 1.75}`, with 0 certificate violations. |
| **F — Determinism** | every scenario | the first 100 configurations, re-run in a fresh process, reproduce byte-identical output rows. |

Study B's harness is a **label-setting** copy of the production algorithm with the
partition injected; the reference is **label-correcting**. The two-implementation
discipline of the r3 validation is therefore preserved inside the study.

---

## 9. Execution rules

1. **Tiers are set by authorisation, never by outcomes.**
   - **Tier 1** — authorised for execution once the author approves this protocol:
     gates, **A0, A1a, A2a, A2b, A3, A4a (= J3), P0, P1, J1, J2a, J2b**.
   - **Tier 2** — requires a separate, explicit authorisation, recorded in an
     amendment: **A1b, A1c, A4b, P4**.

   No scenario is promoted from Tier 2 to Tier 1, or skipped, on the basis of any
   Tier 1 result. All authorised scenarios are reported whatever they show.
2. **Order:** gates A0 and A before any scenario; within a tier, the order above.
3. **Isolation:** `stealthpath/` is not modified. Outputs go only to
   `results/conference_2026/robustness/<scenario-id>/`. The census files, the
   primary protocol and the frozen graph are opened read-only, and their digests
   are asserted at start and re-verified at end.
4. **Per scenario output:** a `pairs.csv.gz` with the census columns plus scenario
   id; a `summary.json` with every §7 outcome, the gate results, the input
   digests, the scenario value table with provenance labels, environment and wall
   time; and a provenance sidecar per `13_REPRODUCIBILITY_IMPROVEMENTS.md`.
5. **Parallelism** is permitted on the pattern validated in the r3 validation:
   independent pairs, deterministic chunk order, no shared state.
6. **P4 pilot:** before the full P4 run, 10 configurations are run to measure
   memory per worker. If it exceeds 1.5 GB, P4 is halted and reported as
   computationally infeasible at this scale.

---

## 10. Failure and exclusion rules

- **No configuration or pair is excluded** for any reason.
- **Infeasible pairs must be 0** in every scenario (weights and partitions do not
  gate traversal). Any infeasible pair halts the scenario.
- A **gate failure** halts the scenario (§8).
- A **disagreement with the independent reference** halts the scenario; affected
  numbers are reported as unverified; the cause is investigated before any claim;
  no result is silently corrected.
- **Nondeterminism** (Gate F) halts the scenario.
- A scenario that cannot complete reports its completion fraction over the
  census enumeration order, prominently, and its outcomes are labelled partial.
- **No scenario is added, dropped, or altered after any outcome is seen**, except
  by amendment (§13), and an amendment written after outcomes are seen says so.

---

## 11. Interpretation rules, fixed now

Each scenario's primary outcome is placed in one of three descriptive classes:

| class | definition |
|---|---|
| **identical** | 84 switches, the same 84 (configuration, principal) pairs |
| **same count, different set** | 84 switches, but persisted < 84 |
| **changed** | `N ≠ 84` |

No threshold of "material" change is defined; counts are reported, and the
author decides their effect on the paper (decision 8). The following readings are
committed in advance:

| observation | permitted statement |
|---|---|
| all Tier 1 scenarios **identical** | "the switch count and switch set were unchanged under these N weight scenarios and partitions" — never "robust" or "invariant" without that qualifier |
| A1a/A1b/A1c **identical** | the census outcome depends on the **ordering** of the weights and not on their spacing, **within** the tested spacings |
| A2a/A2b vanish any of the 32 | report the count; state that **21 of the 32** sit on a degenerate band where A2a and A2b are the same scenario |
| A4a produces switches | the history term selects routes with no static signal at all — a mechanism observation, not a model of any real defender |
| P1 changes the count | the result is partly a property of the `acl_abuse` grouping |

**Directional expectation, pre-committed so that it can fail.** Under P1 and P4,
refinement can only lower or keep each route's `R`, so the mechanism *expects*
the switch count to be **≤ 84**. This is an expectation, not a theorem: `ΔR`
between two routes can move either way when both routes' `R` change, so the count
is not provably monotone in refinement. **A count above 84 under P1 or P4 would
mean the stated mechanism is incomplete, and would be reported as that.**

**Prohibited statements** in any report produced under this protocol:
that a scenario value is a measured or calibrated detection probability; that
surviving these scenarios establishes real-world calibration; that the result is
invariant across weight functions or partitions generally; that one graph
represents other organisations.

---

## 12. Compute and memory budget

From measured unit costs (`16` §6): 2.75 ms per solve census-realistic for the
production search; 12× scaling on 12 workers achieved in the r3 validation;
≈ 250 MB per worker.

| item | runs | `k` values | per run, 12 workers | total |
|---|---:|---:|---:|---:|
| Gate A0 = A0 | 1 | 6 | ≈ 10 min | 10 min |
| A1a, A2a, A2b, A3, A4a | 5 | 6 | ≈ 10 min | 50 min |
| Gate A = P0 (Study B harness) | 1 | 6 | ≈ 10–12 min | 12 min |
| P1 (≈ 1.8× state cost) | 1 | 6 | ≈ 18 min | 18 min |
| J1, J2a, J2b (P1 cost) | 3 | 6 | ≈ 18 min | 54 min |
| Gate E reference checks, Gate F | — | — | — | ≈ 20 min |
| **Tier 1 total** | | | | **≈ 2.7 h** |
| Tier 2: A1b, A1c, A4b | 3 | 6 | ≈ 10 min | 30 min |
| Tier 2: P4 | 1 | 2 | ≈ 2.7 h | 2.7 h |

Memory ≈ 3 GB at 12 workers for Tier 1; P4 bounded by the §9.6 pilot. Disk
≈ 2 MB per scenario `pairs.csv.gz`; under 100 MB in total. **These are estimates
from the primary census's measured cost; actual times are reported.**

---

## 13. Amendments

- This file is **never edited**. Its SHA-256 is recorded in
  `17_ROBUSTNESS_PREREGISTRATION.sha256` and in `17B`, and is re-hashed by the
  study runner at start.
- Any change — an author decision from `17B`, a Tier 2 authorisation, a gate
  redefinition, a new partition — is made in
  `17_ROBUSTNESS_PREREGISTRATION_AMENDMENT_<NN>.md`, which states what changes,
  why, whether any outcome had been seen when it was written, and its own SHA-256.
- No deviation appendix exists inside this file, because appending to it would
  change the digest that freezes it.

---

## 14. Limitations, stated before any result

1. **One collection.** Unchanged by any scenario.
2. **One cost family.** All scenarios keep `B + (k−1)R`, a proportional penalty
   and a set-valued history. Other history formulations are not tested.
3. **Finite, chosen scenario set.** Survival here is survival here.
4. **No source-supported coarsening in v1** (§5.2). The direction most able to
   create new switches is untested unless amended in.
5. **The A2 bands are category-anchored replacements, not uncertainty intervals.**
   9 of 11 resolved unsourced types lie outside their own band; `credential_access`
   is heterogeneous; `remote_execution` has one sourced member, so A2a and A2b do
   not bracket 21 of the 32 unsourced-involving switches.
6. **A3 is small and tie-rule-determined**: 4 types change, 3 of them by the
   "ties go lower" rule.
7. **Hypothetical values are not evidence about detection.** Every scenario
   changes a modelling choice; none measures a defender.
8. **Conditionals are not transformed**, because nothing reads them. A scenario
   table is a parameter set for this study, not a coherent replacement weight
   table.
9. **The frame is the census frame.** Entries, cone and strata are the
   production ones; a scenario that would make other principals route-bearing,
   or other edges relevant, is not explored.
10. **Shared graph semantics.** Both the Study B harness and the reference share
    graph parsing and the frozen bytes; an error there is outside what any gate
    can see.
