# 17C — Robustness Protocol Amendment v1.1

**Date:** 2026-11-30
**Amends:** `17_ROBUSTNESS_PREREGISTRATION.md` v1, SHA-256
**`defcba1dfbe3f69582d9d5552989adc8d4a6c6787e1bd939e8759c684c00950a`** — unchanged,
read-only, and not edited by this amendment.
**Scenario values:** `robustness/scenarios_v1.json`, SHA-256
**`44c023843d97e9cdd613c4f62f8c4d68416b979400c68005986b90d66f5b4ef2`** — unchanged.
**This amendment's own SHA-256** is recorded in
`17C_ROBUSTNESS_PROTOCOL_AMENDMENT_V1_1.sha256` and in `17D`.

**Outcomes seen when this was written:** **none.** No robustness scenario,
partition, joint cell or gate has been run. One pre-flight diagnostic was run
under the **production** weights and partition only (§7); it computes no `k > 1`
cost and classifies no switch under any scenario.

The governing statement of v1 applies unchanged:

> This protocol governs secondary, post-hoc robustness analyses designed after
> the primary census outcomes were observed. It does not retroactively
> preregister the original experiment or convert these analyses into
> confirmatory tests of its hypotheses.

**Precedence.** Where this amendment and v1 differ, this amendment governs. Every
v1 provision not named in §0 stands as written.

---

## 0. Provisions clarified or superseded

| v1 provision | effect | section here |
|---|---|---|
| §4 table, class of A2a/A2b ("uncertainty") | **superseded**: renamed | §2 |
| §14 limitation 5 (wording "bands") | **clarified** | §2 |
| §4 provenance discipline | **clarified** (sourcing gate, `.weight` only) | §3 |
| `17A` §4 (A3 rules), cited by v1 §4 | **clarified** (subsumption scope, tie rule, clamp) | §3 |
| §5.1 P1 row | **clarified** (residual group meaning) | §4 |
| §5.2 dropped partitions; `17B` §5 (P5) | **confirmed**; P5 deferred, excluded from Tier 1 | §5 |
| §6 J3 row; §9.1 Tier 1 list; §12 budget row for A4a | **clarified**: J3 is an alias, one run, one piece of evidence | §6 |
| §3 definition of `P*₁` | **clarified and extended**: tie-breaking policy recorded, tie counts reported, anchor-sensitivity reporting added | §7 |
| §9.1 Tier 1 / Tier 2 | **confirmed** with the approved list; Tier 2 not authorised | §8 |
| §8 gates A0, A, B, D, F; §10 | **clarified and strengthened**; no gate weakened | §9 |
| §11 directional expectation | **clarified** (derivation and failure mode) | §10 |

---

## 1. Status of v1

v1 is preserved byte-for-byte and remains the frozen record. This amendment is a
separate file. Neither the scenario file nor any value in it changes.

---

## 2. A2 is a category-peer sourced-weight substitution scenario

**Supersedes** the class label "uncertainty" for A2a and A2b in v1 §4 and every
use of "band" to describe them as uncertainty around the current value.

**A2a and A2b are *category-peer sourced-weight substitution scenarios*.** Each
replaces every unsourced estimate that can be resolved mechanically with a value
taken from the **sourced** weights of its own category's other members: A2a
takes the lowest such sourced weight, A2b the highest. The question A2 answers
is:

> Do the conclusions change when each unsourced estimate is replaced by an
> alternative, evidence-grounded assignment drawn from its sourced category
> peers?

It does **not** answer "do the conclusions survive plausible error in the current
estimates", because the derived values usually do not surround those estimates:

- for **9 of the 11** unsourced types that receive a derived value, the current
  weight lies **outside** the derived range;
- **21 of the 32** census switches whose new type is unsourced involve
  **`CanRDP`** (19) or **`CanPSRemote`** (2). Both belong to `remote_execution`,
  whose only eligible sourced member is `SQLAdmin` (5.0). Their derived range is
  a **single value**, 5.0, so A2a and A2b assign them the same weight;
- for those 21 switches A2 tests **one** alternative value, **not a range**;
- **A2 therefore does not bracket uncertainty** for every switch involving an
  unsourced type, and must never be reported as if it did.

No range is widened by hand, and no additional sourced neighbour is introduced.
`TrustedBy` remains unresolved (no category) and is held at its production value;
it is not traversable.

Reporting rule: A2 outcomes are presented under the heading *category-peer
sourced-weight substitution*, with the 21-of-32 single-value disclosure attached
to any statement about the 32.

---

## 3. A3, the subsumption invariant, and what the cost path reads

**Clarifies** v1 §4 and the A3 rules of `17A` §4.

**What the production search and certificate consume.** The cost function reads
`table[rel_type].weight` and nothing else. `exact_history_search` takes weights
only through that cost function, and `certificate.decompose` reads `.weight` via
the same `weight_of`. The **`.conditional` field is not consumed** anywhere on the
cost or search path. Conditionals are therefore not transformed in any scenario,
and an informational conditional-invariant failure in a scenario table (`17A`
§6) has no effect on any route or certificate.

**Scope of the subsumption invariant.** The invariant —
`test_no_composite_is_quieter_than_a_component_it_subsumes` — applies to
**sourced** composite–component pairs in `COMPOSITE_RIGHTS`: `DCSync ⊇
{GetChanges, GetChangesAll}` and `SyncLAPSPassword ⊇ {GetChangesInFilteredSet,
GetChanges}`. It **constrains A3**, which moves sourced weights. It is **not
applied to A2**: no unsourced type is a composite or a component, so it could not
bind, and A2 changes no sourced weight.

**The A3 rule.** For each sourced type with at least one `*_none_found` channel:
`f` = the lowest sourced weight in its category, including itself; both halves
none-found → `f`; one half → the lattice value nearest `(w + f)/2`, **an exact tie
rounding to the lower value**. Result: 4 of 18 eligible types change.

| type | production | A3 | how |
|---|---:|---:|---|
| AddAllowedToAct | 5.0 | 4.5 | midpoint 4.5 is a lattice point |
| AllowedToAct | 4.5 | 4.0 | midpoint 4.25, **tie → lower** |
| AddMember | 4.5 | 4.0 | midpoint 4.25, **tie → lower** |
| AddSelf | 4.5 | 4.0 | midpoint 4.25, **tie → lower** |
| SyncLAPSPassword | 6.5 | **6.5** | midpoint 5.25, tie → 5.0, which would leave it quieter than its sourced components at 6.5; **clamped to 6.5** by the subsumption repair |

**Three of A3's four changes are produced by the tie rule.** With ties rounded
upward, only `AddAllowedToAct` would change. A3 outcomes must carry that
disclosure.

**A3 is not a telemetry calibration.** It encodes a single modelling choice —
"weights resting on one telemetry half may be over-credited, so move them toward
the category's sourced floor" — and nothing in it is an empirically measured
detection probability or an estimate of one.

---

## 4. P1: the `acl_residual_unsourced` group

**Clarifies** v1 §5.1.

P1 splits `acl_abuse` into three groups and leaves every other type in its
production category. The four types in **`acl_residual_unsourced`** —
`AddKeyCredentialLink`, `WriteAccountRestrictions`, `WriteSPN`, `WriteGPLink` —
**have no source and empty `channels`**.

- The label denotes **residual types that lack sufficient source semantics to be
  placed in either documented group**. It is a container, not a class.
- It **does not claim** that the four share any verified operational meaning.
  They remain together only because production groups them together.
- P1 as a whole is an **experimental partition** for studying sensitivity to the
  history-category definition. It is not a proposed replacement taxonomy.

The name `acl_cred_object`, used in the design document, is **withdrawn**;
nothing in the protocol, outputs or reports may imply credential-object
semantics for this group.

---

## 5. P2, P3, P5

**Confirms** v1 §5.2.

- **P2a** and **P2b** remain **dropped**.
- **P3** remains **dropped**. No ATT&CK mapping is inferred for a relationship
  type without a verified `technique` ID.
- **P5 is deferred and excluded from Tier 1.** Where it is mentioned it is
  described as a **mixed merge-and-split grouping over verified ATT&CK technique
  IDs**: it removes `AddMember`/`AddSelf` from `acl_abuse` (a split) and joins
  them with `ForceChangePassword` and `AddAllowedToAct` across three production
  categories (a merge). It is **not** a pure coarsening.
- **No Tier 2 scenario is authorised.**

---

## 6. J3 and A4a are one scenario

**Clarifies** v1 §6, §9.1 and §12.

J3 (flat weights × production partition) and A4a (flat weights, production
partition) are **the same scenario**. It is computed **once**. Both labels are
kept only as aliases for traceability, in one output directory, `A4a` with a
recorded alias `J3`. It is **one experimental run and one piece of evidence**:
it is never counted twice, never presented as an independent joint confirmation,
and the joint design therefore contains **two** distinct joint configurations
(J1, and J2 with its a/b variants), plus the alias.

The v1 §12 budget is reduced accordingly; J3 adds no compute.

---

## 7. Baseline tie handling

**Clarifies and extends** v1 §3.

### 7.1 Policy, recorded

- The `k = 1` anchor `P*₁` for every pair, in every scenario and every
  partition, is **the route returned by the production `exact_history_search`**
  with `history_cost_fn(table = T_S, k = 1.0)`.
- That search breaks ties by a **monotone insertion counter** on its priority
  queue: among labels of equal cost, the one pushed first is popped first.
  Insertion order is determined by graph order and sorted sources, so the
  selection is **deterministic** and **independent of `k`**, `K`, and the
  partition (the partition is not consulted at `k = 1`).
- **The selection policy is identical across all partitions and never changed
  between scenarios.**

### 7.2 How often the anchor is a tie-break choice — measured

Measured before execution under the **production** weights and partition, over
all 426,384 census pairs, by `tools/count_baseline_cooptimal.py` (SHA-256
`ac77c1ca958bbce433d50369e9573f35dc663df6b49fab514bee1df9cc9c3fba`). The method is
independent of both searches: at `k = 1` the cost is static, so every optimal
route is enumerated by a layered backward dynamic programme over
`(node, hops ≤ 20)`, with weights scaled by 10 to integers so ties are exact.
It reproduced **every** stored `k = 1` optimum (0 mismatches of 426,384) and
found 0 infeasible pairs. Principals were resolved as `User` nodes (§9, Gate D).
Output: `results/conference_2026/baseline_ties/`.

| `k = 1` optimum structure | pairs |
|---|---:|
| a single optimal edge path | **231,889** |
| several optimal edge paths, one relationship-type sequence | **70,918** |
| **several distinct optimal relationship-type sequences** | **123,577** (29.0 %) |
| … of which the co-optimal sequences differ in repeat mass `R` | **8** |
| … of which are census genuine switches | 63 of the 84 |
| retention cap reached | 0 |

**What follows.**

- **Route-identity comparisons are conditional on the anchor for 123,577 pairs.**
  Census route identity is the type sequence, and on those pairs another,
  equally optimal sequence exists.
- **Under production weights and partition the switch test is anchor-free for
  all but 8 of them.** The test re-prices the anchor as `B + (K−1)R`; every
  `k = 1` co-optimum has the same `B`, so when co-optima share `R` the
  re-priced cost, and therefore `genuine_switch`, cannot depend on which one is
  chosen. (Their `route_change` flag can still depend on it; `genuine_switch` is
  the primary outcome.)
- **On the 8 pairs whose co-optima differ in `R`, the census classification is a
  tie-break choice.** All 8 are `SQL_SVC`, with co-optimal `R ∈ {0, 4.0}` (seven)
  or `{0, 5.0}` (one). Their stored `k = 2` optimum equals their `k = 1` optimum,
  so an `R = 0` route is optimal at both endpoints. Arithmetic on the stored
  costs:
  - **One census switch exists only because of the anchor:** configuration
    **7000**, `SQL_SVC`, `GenericWrite → CanPSRemote`, `k₁ = k_K = 15.1`, stored
    `R₁ = 4.0`. Production anchored on the `R = 4.0` co-optimum, re-priced to 19.1
    and beaten at `k = 2`. Anchored on the `R = 0` co-optimum it re-prices to
    15.1 and is not beaten. **This is the census's single `k* = 1.0` switch** —
    the one reported as H-B3's literal miss and described as switching
    "throughout the interval". It is a pair of routes **tied at `k = 1`**.
  - The other **seven** were anchored on `R = 0` and are non-switches; anchored
    on their `R = 4.0`/`5.0` co-optimum they would be switches.
  - Hence the census's primary count, **84 under its registered definition**, would
    lie in **[83, 91]** over all choices of co-optimal anchor.

This is a property of the **primary census**, found by the pre-flight. It is
recorded here because the brief requires the count; it is reported to the author
in `17D` §4 for the r4 decision and changes nothing in r3, the census record, or
any frozen artifact.

### 7.3 Execution rule: anchor sensitivity is reported, never counted as substance

For every scenario `S`, alongside the primary production-anchored count, the
runner reports for each pair the co-optimal `k = 1` type-sequence set `𝒮` under
`T_S` (by the integer method of §7.2, cap raised and reported if reached), and:

- **min-anchor switch:** `C_K(P*_K) < min_{s∈𝒮} [B + (K−1)R_Π(s)] − 1e-9`
- **max-anchor switch:** `C_K(P*_K) < max_{s∈𝒮} [B + (K−1)R_Π(s)] − 1e-9`

and three counts: **production-anchored (primary)**, **min-anchor**, **max-anchor**.

Any change in a pair's classification against the census that occurs on a pair
where min-anchor ≠ max-anchor under `S` — or under the census — is reported as
**anchor-sensitive** and is **not** counted as substantive weight or partition
sensitivity. Under a partition this matters more than under production: co-optima
that share `R` under P0 can differ in `R_Π` under P1, and the anchor is held fixed
precisely so that such a difference cannot masquerade as a partition effect.

The **primary outcome is unchanged** (§8): the production-anchored count under the
registered census definition. The bounds are secondary and descriptive.

---

## 8. Tier 1 boundary

**Confirms** v1 §9.1 with the approved list.

Tier 1, approved in principle and **not executed until this amendment has been
reviewed**: **A0, A1a, A2a, A2b, A3, A4a/J3, P0, P1, J1, J2a, J2b.**

Tier 2 — **A1b, A1c, A4b, P4** — is **not authorised**.

**Primary outcome:** the genuine-switch **count and rate at `K = 2` over the
426,384 census configuration–principal pairs**, production-anchored, under the
registered census definitions. All other measurements are descriptive secondary
outcomes. **No significance test** is applied across the finite scenario set.

---

## 9. Gates — all seven retained, clarified, none weakened

| gate | v1 requirement | clarification |
|---|---|---|
| **A0** | Study A harness with a copy of the production table reproduces every census row | **Full denominator and configuration reconciliation is part of this gate**: 17,766 configurations × 24 principals = 426,384 rows, keyed by `(config_id, principal)`, each matched exactly once, 0 missing, 0 extra, 0 infeasible. Reproducing all rows reproduces **all 84 switches** with identical configurations and principals. |
| **A** | Study B harness under the identity partition reproduces every census row | the same reconciliation as A0, applied to the Study B harness. |
| **B** | every partition at `k = 1`: feasibility and optimal cost identical to the census | **exact** at `k = 1`: costs compared within 1e-9, and additionally compared as integers ×10 against the §7.2 pre-flight values, which are exact. A returned `k = 1` route that differs at equal cost is a recorded co-optimal tie — expected on up to 123,577 pairs — and is not a failure, because §7.1 fixes the anchor. |
| **C** | `B + (k−1)R_Π` equals the returned cost on every route | unchanged. |
| **D** | `cat_of` total over the 30 allowed types; `TrustedBy` excluded, no category invented | **strengthened**: every principal is resolved by **(name, kind = `User`) with exactly one match asserted**, never by name alone. Two principal names also denote `CertTemplate` nodes (`ADMINISTRATOR@ESSOS.LOCAL`, `ADMINISTRATOR@SEVENKINGDOMS.LOCAL`); resolving by name would silently add them as sources. See `17D` §3. |
| **E** | certificate validation against the independent reference, with positive control and interior-`k` sample | unchanged; the reference uses the same `User`-node resolution. |
| **F** | determinism | **clarified** to include **deterministic route selection**: the re-run of the first 100 configurations must reproduce byte-identical rows, including every anchor and every `k = K` route. |

**A failed gate stops the affected scenario**, which is reported as `FAILED` with
the gate, the first failing pair and the cause.

---

## 10. The directional expectation

**Clarifies** v1 §11.

> **Falsifiable directional expectation — not a theorem:** under P1, the
> production-anchored genuine-switch count at `K = 2` is **at most 84**.

**Why the split predicts it.** P1 only separates types that P0 groups together. So
for any fixed route, a step that P1 counts as a repeat is also a repeat under P0,
and therefore **`R_P1(P) ≤ R_P0(P)` for every route** — this part *is* a theorem.
Re-pricing at `K` charges `(K−1)R`, so every route gets weakly cheaper at `K`.
Census switches arise when a competitor's lower `R` beats the anchor's
re-priced cost; the anchors with the most repeat mass are exactly the routes with
repeated `acl_abuse` steps, which lose the most under the split. Their re-priced
costs fall, the margin a competitor needs grows, and switches should disappear
rather than appear.

**Why monotonicity can nevertheless fail.** The reduction is not uniform. A
competitor whose repeats P1 removes can become cheaper at `K` while the anchor's
repeats lie inside one P1 group and do not fall; the `K`-optimal route can then
change to a route that was not optimal under P0, and a **new** switch appears.
Optimal-path substitution at `K` is therefore not monotone in refinement, and the
count can rise.

**A count above 84 under P1 is reported as evidence that the proposed mechanism
is incomplete.** The comparison uses the production-anchored count; any excess
confined to anchor-sensitive pairs (§7.3) is reported as such and separately.

---

## 11. What this amendment does not change

Scenario values; the fixed frame; outcome definitions other than the §7.3
reporting addition; the seven gates' requirements; failure and exclusion rules;
interpretation classes; the prohibited statements; the limitations of v1 §14,
to which §2, §3 and §7 add disclosures and remove none.
