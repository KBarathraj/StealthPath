# 17A — Mechanical Derivation of the Study A Weight Scenarios

**Date:** 2026-11-30
**Status:** derived values for review. **No robustness outcome has been computed.**
No search was run on any scenario table.

| artifact | identity |
|---|---|
| generator | `tools/derive_robustness_bands.py` |
| output (the scenario values, frozen by digest) | `docs/conference_2026/robustness/scenarios_v1.json`, SHA-256 **`44c023843d97e9cdd613c4f62f8c4d68416b979400c68005986b90d66f5b4ef2`** |
| production weight table | `stealthpath/risk.py`, read-only; **byte-identical before and after** (verified by `sha256sum -c`) |
| production categories | `stealthpath/ad_schema.py`, read-only |

**Isolation.** The production `PROVISIONAL_WEIGHTS` is never mutated. A scenario
table is a separate dict built at run time with `dataclasses.replace(weight=…)`,
which leaves `source`, `technique` and `channels` untouched — so every type that is
unsourced in production is still unsourced in every scenario table, and
**`require_sourced()` raises on a scenario table exactly as it does on production.**
No hypothetical value passes the sourcing gate, and none is promoted.

**What these values are.** Hypothetical model parameters chosen by a stated
mechanical rule, to measure how much the paper's conclusions depend on parameter
choices. **They are not detection probabilities, not calibrated, and not
confidence intervals.**

---

## 1. Source facts the rules depend on, verified before derivation

| fact | value | source |
|---|---|---|
| weight-table entries | 35 (23 sourced, 12 unsourced) | `PROVISIONAL_WEIGHTS` |
| lattice `L` (distinct values) | `0.1, 0.3, 1.0, 2.5, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5` — 11 | same |
| `WEIGHT_FLOOR`, `WEIGHT_CEILING` | 0.1, 10.0 | `risk.py:64–65` |
| what the cost function reads | `table[rel_type].weight` only | `risk.weight_of` |
| `conditional` read by any planner or the certificate | **no** — grep of `planners/` and `certificate.py` returns nothing | source |
| `history_cost_fn` accepts a table | yes: `history_cost_fn(table=…, k=…)` | signature |
| `certificate.decompose` accepts a table | yes | signature |
| subsumption invariant | `test_no_composite_is_quieter_than_a_component_it_subsumes`: for each **sourced** composite in `COMPOSITE_RIGHTS`, `w(composite) ≥ w(component)` | `tests/test_weight_invariants.py:113` |
| `COMPOSITE_RIGHTS` | `DCSync ⊇ {GetChanges, GetChangesAll}`; `SyncLAPSPassword ⊇ {GetChangesInFilteredSet, GetChanges}` — all six sourced, all at 6.5 | `ad_schema.py:192` |

**Consequence of the last two rows:** the subsumption invariant constrains only
those six types. **None of the 12 unsourced types is a composite or a component**,
so the invariant cannot bind in A2; it can bind in A3, and does once (§4).

**Consequence of row 5:** Study A needs no new search code. The production
`exact_history_search` with `history_cost_fn(table=scenario)` evaluates any
weight scenario under the production partition. Only Study B needs new code.

---

## 2. The rules, as fixed in the generator before it was run

Quoted from the generator's header; the generator is the authority.

**Category.** `cat(t) = EDGE_CATEGORIES.get(t)`. A type with no entry has **no
category** and is never assigned one.

**snap(x).** Nearest lattice value; an exact tie goes to the **lower** value.

**A2 — unsourced types.**
`N(t)` = sourced types `s ≠ t` with `cat(s) = cat(t)`, drawn from the whole
weight table (including non-traversable sourced types).
If `cat(t)` is undefined or `N(t)` is empty → **UNRESOLVED**: no band, value held
at production, reported.
Otherwise `lo = min w(N)`, `hi = max w(N)`; `|N| = 1` → **DEGENERATE** (`lo = hi`),
used and flagged. A2a assigns `lo`, A2b assigns `hi`, to every resolved unsourced
type. Sourced weights unchanged.

**A3 — sourced types with at least one `*_none_found` channel.**
`f(t)` = the minimum sourced weight in `cat(t)`, **including `t`**.
Both halves none-found → `f(t)`; one half → `snap((w(t) + f(t)) / 2)`.
**Subsumption repair:** a sourced composite left quieter than a sourced component
it subsumes is clamped to the maximum of its components' A3 values.
Unsourced weights unchanged.

**A1 — order-preserving, all 35 entries.** `r` = rank of `w` in `L` (1…11, ties
share a rank); `v = 0.1 + 9.9·(g(r) − g(1)) / (g(11) − g(1))`, spanning
`[0.1, 10]`. A1a `g(r) = r`; A1b `g(r) = r²`; A1c `g(r) = √r`.

**A4 — stress.** A4a: every entry 4.0 (any constant is outcome-equivalent, since
global scaling is provably neutral — design doc 16 §1.7). A4b: lattice reversal,
`L[i] → L[10 − i]`.

---

## 3. A2 — the unsourced types

| type | production | category | traversable | eligible sourced neighbours | **lo** (A2a) | **hi** (A2b) | status | production inside own band? |
|---|---:|---|:---:|---|---:|---:|---|:---:|
| AddKeyCredentialLink | 5.5 | acl_abuse | ✓ | AddMember 4.5, AddSelf 4.5, GenericAll 4.0, GenericWrite 4.0, Owns 4.0, WriteDacl 4.0, WriteOwner 4.0 | **4.0** | **4.5** | resolved | **no** |
| WriteAccountRestrictions | 4.5 | acl_abuse | ✓ | as above | **4.0** | **4.5** | resolved | yes |
| WriteSPN | 5.5 | acl_abuse | ✓ | as above | **4.0** | **4.5** | resolved | **no** |
| WriteGPLink | 6.0 | acl_abuse | — | as above | **4.0** | **4.5** | resolved, **non-traversable** | **no** |
| DumpSMSAPassword | 4.0 | credential_access | ✓ | ForceChangePassword 4.0, SyncLAPSPassword 6.5 | **4.0** | **6.5** | resolved | yes |
| HasSIDHistory | 0.3 | credential_access | ✓ | as above | **4.0** | **6.5** | resolved | **no** |
| ReadGMSAPassword | 2.5 | credential_access | ✓ | as above | **4.0** | **6.5** | resolved | **no** |
| ReadLAPSPassword | 2.5 | credential_access | ✓ | as above | **4.0** | **6.5** | resolved | **no** |
| CanRDP | 3.5 | remote_execution | ✓ | **SQLAdmin 5.0 only** | **5.0** | **5.0** | **DEGENERATE** | **no** |
| CanPSRemote | 4.0 | remote_execution | ✓ | **SQLAdmin 5.0 only** | **5.0** | **5.0** | **DEGENERATE** | **no** |
| ExecuteDCOM | 5.5 | remote_execution | ✓ | **SQLAdmin 5.0 only** | **5.0** | **5.0** | **DEGENERATE** | **no** |
| TrustedBy | 1.0 | **none** | — | — | — | — | **UNRESOLVED** | — |

All `lo`/`hi` values are lattice points by construction, so snapping is the
identity for A2. The subsumption invariant holds in both A2a and A2b (§6).

### 3.1 Findings the rule produced, stated plainly

**The mechanical bands are not uncertainty intervals around the current values.**
For **9 of the 11** resolved types the production weight lies **outside** the
type's own band. A2 therefore asks *"what if each unsourced weight took the value
its sourced category-mates carry?"* — a category-anchored replacement — and not
*"what if each guess were somewhat off?"*. Both are legitimate questions; only
the first is what this rule answers, and the results must be described that way.

**"Floor" and "ceiling" are category floor and ceiling, not "quieter" and
"louder".** A2a **raises** five types (HasSIDHistory 0.3 → 4.0, ReadGMSAPassword
and ReadLAPSPassword 2.5 → 4.0, CanRDP 3.5 → 5.0, CanPSRemote 4.0 → 5.0) while
lowering five others. Neither scenario is uniformly conservative.

**The `credential_access` band is wide for a structural reason.** Its only two
sourced members are `ForceChangePassword` (4.0, an active password reset) and
`SyncLAPSPassword` (6.5, a replication composite). Neither resembles
`HasSIDHistory`, whose production rationale calls it passive. The rule applies
as approved; the heterogeneity is a property of the category, and it is why
`HasSIDHistory` moves 13-fold.

**The degenerate `remote_execution` band matters most.** `SQLAdmin` is the
category's only sourced member, so `CanRDP`, `CanPSRemote` and `ExecuteDCOM` get
a point band at 5.0, identical in A2a and A2b. **`CanRDP` is the new type in 19 of
the 32 unsourced-involving switches; `CanPSRemote` in 2 more.** So for 21 of the
32, A2a and A2b do **not** bracket anything — they are one scenario run twice.
The mechanical method is applicable here (one neighbour is a neighbour), so per
decision 2 it is **not** overridden; it is flagged for the author in 17B.

**`TrustedBy` is unresolved and stays that way.** It has a weight but no
category, so no band exists. It is outside the 30 traversable types, so holding it
at production changes nothing that is searched. No category was invented for it.

**Two of the 12 are not traversable** (`WriteGPLink`, a partial right, and
`TrustedBy`), so their scenario values are recorded for completeness and cannot
affect any route.

---

## 4. A3 — sourced types with incomplete telemetry

| type | production | category | none-found halves | category sourced floor `f` | rule | **A3** | changed |
|---|---:|---|:---:|---:|---|---:|:---:|
| AddAllowedToAct | 5.0 | delegation | 1 | 4.0 | midpoint 4.5 | **4.5** | ✓ |
| AllowedToAct | 4.5 | delegation | 1 | 4.0 | midpoint 4.25 → **tie, lower** | **4.0** | ✓ |
| AllowedToDelegate | 4.0 | delegation | 1 | 4.0 | midpoint 4.0 | 4.0 | |
| AddMember | 4.5 | acl_abuse | 1 | 4.0 | midpoint 4.25 → **tie, lower** | **4.0** | ✓ |
| AddSelf | 4.5 | acl_abuse | 1 | 4.0 | midpoint 4.25 → **tie, lower** | **4.0** | ✓ |
| ForceChangePassword | 4.0 | credential_access | 1 | 4.0 | midpoint 4.0 | 4.0 | |
| SyncLAPSPassword | 6.5 | credential_access | 1 | 4.0 | midpoint 5.25 → tie, lower 5.0 → **subsumption clamp → 6.5** | 6.5 | |
| DCSync, GetChanges, GetChangesAll, GetChangesInFilteredSet | 6.5 | domain_replication | 1 | 6.5 | midpoint 6.5 | 6.5 | |
| AdminTo | 2.5 | local_admin | 1 | 2.5 (sole member) | midpoint 2.5 | 2.5 | |
| HasSession | 6.0 | session | 1 | 6.0 (sole member) | midpoint 6.0 | 6.0 | |
| SpoofSIDHistory | 3.5 | trust | 1 | 3.5 (sole member) | midpoint 3.5 | 3.5 | |
| SQLAdmin | 5.0 | remote_execution | 1 | 5.0 (sole sourced) | midpoint 5.0 | 5.0 | |
| MemberOf | 0.1 | group_membership | **2** | 0.1 | floor | 0.1 | |
| Contains, GPLink | 0.1 | structural | **2** | 0.1 | floor | 0.1 | |

18 types eligible; **4 change**. The subsumption repair fired once:
`SyncLAPSPassword` would have fallen to 5.0, below its sourced components
`GetChanges` and `GetChangesInFilteredSet` at 6.5, and was clamped back to 6.5.

### 4.1 Findings the rule produced

**A3 is a small scenario, and mostly decided by the tie rule.** Three of its four
changes (`AllowedToAct`, `AddMember`, `AddSelf`) land on an exact midpoint between
two lattice values, so the tie rule — fixed in advance as "lower" — decides them.
Under "ties go higher" they would stay at 4.5 and **A3 would change only
`AddAllowedToAct`**. Disclosed so that no reader takes A3's outcome as a property
of the telemetry evidence alone.

**Single-sourced categories cannot move.** Where a type is its category's only
sourced member, `f(t) = w(t)` and A3 is the identity — `AdminTo`, `HasSession`,
`SpoofSIDHistory`, `SQLAdmin`, `MemberOf`: **5** of the 18 eligible types. A
further **8** already sit at their category's sourced floor (the four
`domain_replication` types, `ForceChangePassword`, `AllowedToDelegate`,
`Contains`, `GPLink`). With the 4 that move and the 1 clamped back, that accounts
for all 18. Being frozen is a limit of the category-anchored rule, not a finding
about telemetry.

**`AddMember` and `AddSelf` move into the modal 4.0 bucket**, which the census
used to define its within-modal stratum. Strata in every scenario remain the
**production** strata (frozen in the protocol), so this changes the weights the
search sees without relabelling any configuration.

---

## 5. A1 and A4 — the lattice maps

Every type takes the value of its lattice point:

| production | A1a (equal) | A1b (convex) | A1c (concave) | A4a (flat) | A4b (reversed) |
|---:|---:|---:|---:|---:|---:|
| 0.1 | 0.1 | 0.1 | 0.1 | 4.0 | 6.5 |
| 0.3 | 1.09 | 0.3475 | 1.870124 | 4.0 | 6.0 |
| 1.0 | 2.08 | 0.76 | 3.228389 | 4.0 | 5.5 |
| 2.5 | 3.07 | 1.3375 | 4.373459 | 4.0 | 5.0 |
| 3.5 | 4.06 | 2.08 | 5.382285 | 4.0 | 4.5 |
| 4.0 | 5.05 | 2.9875 | 6.294334 | 4.0 | 4.0 |
| 4.5 | 6.04 | 4.06 | 7.13305 | 4.0 | 3.5 |
| 5.0 | 7.03 | 5.2975 | 7.913708 | 4.0 | 2.5 |
| 5.5 | 8.02 | 6.7 | 8.646917 | 4.0 | 1.0 |
| 6.0 | 9.01 | 8.2675 | 9.340404 | 4.0 | 0.3 |
| 6.5 | 10.0 | 10.0 | 10.0 | 4.0 | 0.1 |

A1 changes 32 of 35 entries (the three at 0.1 map to 0.1). A1 values are off the
production lattice by design — A1 replaces the lattice.

---

## 6. Scenario summary and invariant status

Order flips counted over the 378 unordered pairs of the 28 costable traversable
types, comparing the sign of `w(a) − w(b)` with production (a tie that becomes
strict, or the reverse, counts as a flip).

| scenario | class | order | entries changed | order flips / 378 | floor–ceiling | subsumption | tier-zero ≥ base † | tooling ≤ base † |
|---|---|---|---:|---:|:---:|:---:|:---:|:---:|
| A0 | control | — | 0 | 0 | ✓ | ✓ | ✓ | ✓ |
| A1a | ordinal | **preserved** | 32 | **0** | ✓ | ✓ | ✗ (2) | ✓ |
| A1b | relative | **preserved** | 32 | **0** | ✓ | ✓ | ✓ | ✓ |
| A1c | relative | **preserved** | 32 | **0** | ✓ | ✓ | ✗ (6) | ✓ |
| A2a | uncertainty | changes | 10 | **120** | ✓ | ✓ | ✓ | ✓ |
| A2b | uncertainty | changes | 10 | **144** | ✓ | ✓ | ✓ | ✓ |
| A3 | uncertainty | changes | 4 | **32** | ✓ | ✓ (after 1 clamp) | ✓ | ✓ |
| A4a | stress | destroyed | 26 | **327** | ✓ | ✓ | ✓ | ✓ |
| A4b | stress | inverted | 26 | **327** | ✓ | ✓ | ✓ | ✓ |

† **Informational only.** Conditionals are not transformed in any scenario,
because nothing in the planners or the certificate reads them (§1). A1a and A1c
raise some base weights above their unchanged tier-zero conditionals; that cannot
affect any route or any certificate, and it is reported so that nobody later
mistakes a scenario table for a coherent replacement weight table.

**A2's reordering is large: 120 and 144 of 378 pairs.** These are not small
perturbations. The justification for an order-changing uncertainty scenario is
the approved mechanical rule itself; the size of the change is a consequence of
heterogeneous categories (§3.1) and is reported rather than tuned.

---

## 7. Every value carries its provenance

`scenarios_v1.json` records, for every (scenario, type): the scenario value, the
production value, `sourced_in_production`, and a provenance label list. Labels in
use:

| label | meaning | where it appears |
|---|---|---|
| `production_sourced` | value and sourcing exactly as production | A0; unchanged sourced types in A2/A3 |
| `production_unsourced` | unsourced, held at production value | A0; A3; unresolved `TrustedBy` |
| **`hypothetical_unsourced_scenario`** | unsourced type assigned a scenario value | **A2a, A2b** (10 each); combined with the A1/A4 label wherever those transform an unsourced type |
| `hypothetical_sourced_perturbation` | sourced type moved by the scenario | A3 (4) |
| `ordinal_reparameterisation` | A1 transform | A1a/b/c |
| `stress_probe` | A4 transform | A4a/b |

The file's own `status` field reads: *"SECONDARY POST-HOC ROBUSTNESS ANALYSIS —
hypothetical values, not measured detection probabilities; production table
unchanged."* It also records the SHA-256 of `risk.py` and `ad_schema.py` it was
derived from, so a later change to either is detectable.

---

## 8. Items for the author (carried into 17B)

1. **The degenerate `remote_execution` band** makes A2a and A2b identical for 21
   of the 32 unsourced-involving switches. Accept as mechanical (current setting),
   or state that A2 cannot bracket `CanRDP`/`CanPSRemote`.
2. **A2 is a category-anchored replacement, not a bracket.** 9 of 11 production
   values fall outside their own band. Accept that framing for reporting.
3. **A3's tie rule decides 3 of its 4 changes.** "Lower" is frozen; "higher"
   would reduce A3 to one change.
