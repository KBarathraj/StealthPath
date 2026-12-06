# 17E — Robustness Protocol: Pre-Execution Clarification v1.2

**Date:** 2026-11-30
**Clarifies, and does not modify:**

| frozen document | SHA-256 |
|---|---|
| `17_ROBUSTNESS_PREREGISTRATION.md` (**v1**) | `defcba1dfbe3f69582d9d5552989adc8d4a6c6787e1bd939e8759c684c00950a` |
| `17C_ROBUSTNESS_PROTOCOL_AMENDMENT_V1_1.md` (**v1.1**) | `ff6583308feabe6835751ef031b5076536d2ad4d540bd7356bfcfbfede7e08a2` |
| `robustness/scenarios_v1.json` | `44c023843d97e9cdd613c4f62f8c4d68416b979400c68005986b90d66f5b4ef2` |

The protocol in force is **v1 as amended by v1.1 and clarified by this
document**. Where this document and v1.1 differ, this document governs. Neither
frozen document has been edited. This file is frozen after writing; its digest is
in `17E_PRE_EXECUTION_CLARIFICATION_V1_2.sha256` and in `17F`.

## 0. Provisions touched

| provision | change | § |
|---|---|---|
| v1.1 §9 gate list | **Gate G added**; A0, A–F retained unchanged in responsibility | 1, 4 |
| v1.1 §9 Gate D | principal resolution **moved** to Gate G; D keeps category coverage only (the v1.1 strengthening is carried by G, not dropped) | 1 |
| v1 frame / outputs | canonical node IDs recorded beside names in every output | 1 |
| v1.1 §7.3 anchor sensitivity | made a **required output** with seven fields; bound algorithm changed from capped enumeration to an **exact** DP | 2, 3 |
| v1.1 §7.2 | baseline tie interpretation and configuration 7000 recorded | 4 |
| v1.1 §8 execution | ordering of gates, stop rule, segregation of hypothetical values | 5 |

Unchanged: Tier 1 membership, the primary outcome, every scenario value, every
gate tolerance, the directional expectation of v1.1 §10.

---

## 1. Gate G — Principal identity integrity

Gate D keeps exactly its v1 responsibility: **category coverage** (every
relationship type traversed in a scenario has a category under that scenario's
partition). Principal identity is a separate gate.

**Gate G passes only if all of the following hold**, checked before Gate A0 and
again inside each scenario harness at load:

1. Each of the 24 registered entry names (`census_summary.json` →
   `frame.entry_names`) resolves to **exactly one** node with `kind == "User"`
   in `with_gpo_expansion()` of the frozen graph.
2. The 24 resolved node IDs are **pairwise distinct**.
3. The two duplicate-name `CertTemplate` nodes are **explicitly excluded**:
   node **9** (`ADMINISTRATOR@ESSOS.LOCAL`) and node **362**
   (`ADMINISTRATOR@SEVENKINGDOMS.LOCAL`). The harness asserts that neither ID is
   in the source set of any search.
4. The experiment frame written by every harness records, for each principal,
   **both** `entry_name` and `entry_node_id`.
5. Every scenario output row identifies its principal by `entry_node_id`;
   `entry_name` is carried for reading only. Joins between scenario outputs and
   the census are made on `(config_id, entry_node_id)` via the frame's
   name→ID map, which Gate G has proven one-to-one.

The expected resolution, measured in `17F` §2, is fixed here so that a
harness that resolves differently fails:

| name | node | | name | node |
|---|---:|---|---|---:|
| DROGON@ESSOS.LOCAL | 261 | | ADMINISTRATOR@SEVENKINGDOMS.LOCAL | 672 |
| DAENERYS.TARGARYEN@ESSOS.LOCAL | 265 | | CERSEI.LANNISTER@SEVENKINGDOMS.LOCAL | 673 |
| VAGRANT@ESSOS.LOCAL | 267 | | ROBERT.BARATHEON@SEVENKINGDOMS.LOCAL | 674 |
| ADMINISTRATOR@ESSOS.LOCAL | 268 | | RENLY.BARATHEON@SEVENKINGDOMS.LOCAL | 675 |
| TYRON.LANNISTER@SEVENKINGDOMS.LOCAL | 336 | | TYWIN.LANNISTER@SEVENKINGDOMS.LOCAL | 676 |
| ROBB.STARK@NORTH.SEVENKINGDOMS.LOCAL | 381 | | JAIME.LANNISTER@SEVENKINGDOMS.LOCAL | 677 |
| VAGRANT@NORTH.SEVENKINGDOMS.LOCAL | 382 | | JOFFREY.BARATHEON@SEVENKINGDOMS.LOCAL | 678 |
| CATELYN.STARK@NORTH.SEVENKINGDOMS.LOCAL | 383 | | MAESTER.PYCELLE@SEVENKINGDOMS.LOCAL | 679 |
| EDDARD.STARK@NORTH.SEVENKINGDOMS.LOCAL | 384 | | LORD.VARYS@SEVENKINGDOMS.LOCAL | 680 |
| ADMINISTRATOR@NORTH.SEVENKINGDOMS.LOCAL | 388 | | PETYER.BAELISH@SEVENKINGDOMS.LOCAL | 681 |
| SAMWELL.TARLY@NORTH.SEVENKINGDOMS.LOCAL | 389 | | STANNIS.BARATHEON@SEVENKINGDOMS.LOCAL | 682 |
| SQL_SVC@NORTH.SEVENKINGDOMS.LOCAL | 395 | | VAGRANT@SEVENKINGDOMS.LOCAL | 671 |

### 1.1 Disclosure — historical validation defect, non-impacting

The r3 non-switch validation scripts (`validate_non_switch_reference.py`,
`…_interior.py`, `…_resume.py`) resolved principals by name alone, so for
`ADMINISTRATOR@ESSOS.LOCAL` and `ADMINISTRATOR@SEVENKINGDOMS.LOCAL` (35,532 of
426,300 validated pairs) the reference also seeded nodes 9 and 362. **This is a
validation defect that did not affect any validated result**: both nodes have
zero outgoing edges in the expansion view, a perturbation only retypes an existing
edge, so they have zero outgoing edges in all 17,766 perturbed graphs, and a
source with no outgoing edge can never begin a route. r3, `15_…md` and the
validator scripts are **not** rewritten; this disclosure and `17D` §3 are the
record, and an r4 should carry one line saying so.

---

## 2. Tie sensitivity is a required output

The **production-selected `k = 1` route remains the registered primary anchor**
(v1.1 §7.1). For **every** Tier 1 scenario `S` (including the controls A0 and
P0), the scenario report must contain all seven of:

| # | field | definition |
|---|---|---|
| 1 | `switches_production` | genuine switches at `K = 2`, production anchor — **the primary outcome** |
| 2 | `switches_min` | switches if every pair were anchored on its co-optimal `k = 1` route of **least** repeat mass |
| 3 | `switches_max` | … of **greatest** repeat mass |
| 4 | `pairs_multi_seq` | pairs with ≥ 2 distinct co-optimal `k = 1` relationship-type sequences under `S` |
| 5 | `pairs_distinct_R` | pairs whose co-optimal `k = 1` routes differ in repeat mass under `S` (`R_min ≠ R_max`) |
| 6 | `switches_disappear` | production-anchored switches that are not switches under the `R_min` anchor |
| 7 | `switches_additional` | production-anchored non-switches that are switches under the `R_max` anchor |

with the per-pair rows behind 2, 3, 5, 6, 7 listed in the scenario output by
`(config_id, entry_node_id)`. Fields 2 and 3 are **sensitivity analyses**; they
never replace field 1 and are never described as the result.

Field 4 requires counting distinct sequences, not their extrema. It is computed
with the pre-flight enumeration (`count_baseline_cooptimal.py` method, generalised
to `T_S` and `Π_S`); **if its retention cap is reached on any pair, field 4 is
reported as a lower bound with the number of capped pairs**, never as an exact
count. Fields 2, 3, 5, 6, 7 do not depend on that cap (§3).

---

## 3. The bound algorithm — exact, no sampling

### 3.1 Definitions

Fix a scenario `S` with weight table `T_S` (weights `w`, integer-scaled ×10 so
ties are exact) and partition `Π_S`, a pair (configuration `c`, principal node
`s`), and the perturbed graph `G_c`. Let `𝒯` be the set of `k = 1`-optimal
routes from `s` to the tier-0 target set within the census hop cap `H = 20`.
For a route `P = (e₁ … e_h)`:

- `B(P) = Σᵢ w(eᵢ)` — at `k = 1` the cost **is** `B`, so `B(P) = C*₁` for all
  `P ∈ 𝒯`;
- `R_Π(P) = Σᵢ w(eᵢ) · [Π(eᵢ) ∈ {Π(e₁) … Π(eᵢ₋₁)}]`;
- `C_K(P) = B(P) + (K − 1) R_Π(P)`; `C*_K` = the `k = K` optimum, computed by the
  scenario harness and **independent of which anchor is chosen**.

The registered switch test, anchored on `P`, is

  `switch(P) ⇔ C*_K < C_K(P) − 10⁻⁹ = C*₁ + (K − 1) R_Π(P) − 10⁻⁹`.

### 3.2 Why the extrema are exact bounds

For `P ∈ 𝒯`, `C*₁` and `C*_K` are fixed, so `switch(P)` depends on `P` only
through `R_Π(P)` and is **monotone non-decreasing** in it (`K − 1 > 0`). Hence,
with `R_min = min_{P∈𝒯} R_Π(P)` and `R_max = max_{P∈𝒯} R_Π(P)`:

- some co-optimal anchor gives a switch **iff** the `R_max` anchor does;
- every co-optimal anchor gives a switch **iff** the `R_min` anchor does;
- the production anchor `P*₁ ∈ 𝒯`, so `R_min ≤ R_Π(P*₁) ≤ R_max` and
  `switch(R_min) ≤ switch(P*₁) ≤ switch(R_max)` pairwise.

Summing over pairs, `switches_min ≤ switches_production ≤ switches_max`, and
both bounds are **attained** (choose the extremal anchor on every pair
independently, which is allowed because the anchor choice on one pair does not
constrain another). They are therefore the exact minimum and maximum over all
co-optimal anchor choices, not estimates. Fields 6 and 7 follow:
`switches_disappear = #{switch(P*₁) ∧ ¬switch(R_min)}`,
`switches_additional = #{¬switch(P*₁) ∧ switch(R_max)}`, and
`switches_min = production − disappear`, `switches_max = production + additional`.

### 3.3 Computing `R_min` and `R_max` without enumerating `𝒯`

1. **Layered static distances.** `e[0, v] = 0` for targets, `∞` otherwise;
   `e[j, v] = min over edges v→u of w + e[j−1, u]`, for `j = 1 … H`, in exact
   integers. `C*₁ = min_{1≤j≤H} e[j, s]`.
2. **Tight DAG.** An edge `v→u` is tight at layer `j` iff
   `w + e[j−1, u] = e[j, v]`. Every route in `𝒯` is a walk from `(s, j)` with
   `e[j, s] = C*₁` along tight edges to a target at layer 0, and every such walk is
   in `𝒯`.
3. **Mask DP.** Over states `(v, j, M)`, `M` = the set of `Π_S` categories already
   used:
   `F(v, 0, M) = (0, 0)` if `v` is a target, else undefined;
   `F(v, j, M) = (min, max)` over tight `v→u` at layer `j` of
   `w · [Π(e) ∈ M] + F(u, j−1, M ∪ {Π(e)})`.
   `(R_min, R_max)` = the min/max of `F(s, j, ∅)` over the optimal layers `j`.

The DP is over a finite acyclic state space (layer strictly decreases), uses only
integer arithmetic, and enumerates no route, so it is exact for any tie-set size,
including the very large tie sets a flat-weight scenario (A4a) can create. The
number of distinct masks is bounded by the category count (`2^10` under P0,
`2^12` under P1).

**Where it cannot be computed.** If any scenario's harness cannot complete the DP
for a pair within its resource limit, that pair's fields 2–7 are reported as
**not computed**, the pair is listed, and `switches_min` / `switches_max` are
reported with that caveat. No value is imputed.

### 3.4 Verification on the production model

`tools/tie_bounds_exact.py` implements §3.3 and was run once, under production
weights and partition only, over all 426,384 census pairs (`17F` §3). It
reproduced every stored `k = 1` optimum, every stored `genuine_switch` from the
stored anchor `R`, placed every stored anchor `R` inside `[R_min, R_max]`, and
agreed with the pre-flight enumeration's extrema on every pair. The scenario
harnesses reuse this function with `T_S` and `Π_S` passed in; Gate A0 and Gate A
require it to reproduce these production numbers before any scenario runs.

---

## 4. Baseline tie interpretation (production model)

Recorded for the original census, under production weights and partition:

| quantity | value |
|---|---:|
| pairs | 426,384 |
| pairs with ≥ 2 optimal `k = 1` type sequences | **123,577** |
| production-anchored switches involving co-optimal baseline sequences | **63 of 84** |
| pairs whose co-optimal baseline routes differ in repeat mass | **8** |
| **production-anchored count (registered primary)** | **84** |
| min / max over co-optimal anchor choice | **83 / 91** |
| switches that disappear / additional switches possible | 1 / 7 |

Of those 63, **62** are anchor-free: their co-optimal sequences share `R`, so §3.2
gives the same verdict for every anchor. The 63rd is configuration 7000 (§4.1).

### 4.1 Configuration 7000

`SQL_SVC@NORTH.SEVENKINGDOMS.LOCAL` (node 395), edge retyped
`GenericWrite → CanPSRemote`. Stored census row: `k1_cost = kK_cost = 15.1`,
`B1 = BK = 15.1`, `R1 = 4.0`, `RK = 0`, `ΔB = 0`, `ΔR = −4.0`,
`k* = 1.0`, `genuine_switch = 1`. The exact DP gives `R_min = 0`, `R_max = 4.0`.

**Why it is classified as a route change.** Two 4-hop routes reach tier-0 at the
same static cost 15.1. One repeats a category (`R = 4.0`); the other does not
(`R = 0`). At `k = 1` they are indistinguishable, and the production search's
insertion-counter tie-break happened to return the `R = 4.0` one. The registered
test re-prices that anchor at `K = 2` to `15.1 + 4.0 = 19.1`; the `k = 2` optimum
is the `R = 0` route at 15.1; `15.1 < 19.1`, so the row is a genuine switch with
`ΔB = 0` and therefore `k* = 1 − ΔB/ΔR = 1.0`.

**Correct description.** `k* = 1.0` here is the signature of a tie, not of a
boundary crossed: `ΔB = 0` means the "new" route was already optimal at `k = 1`.
**No unique baseline optimum was displaced.** The classification is
**tie-selection-dependent**: under the `R = 0` anchor the pair is not a switch.
This is the census's single `k* = 1.0` case, reported in `04_…md` §4.3 as H-B3's
literal exception; that record is unchanged, and this is its interpretation.

The other seven distinct-`R` pairs (configurations listed in
`results/conference_2026/baseline_ties/tie_bounds_exact.json`) are the reverse:
production anchored on `R = 0`, and they become switches only under the higher-`R`
co-optimum.

---

## 5. Gates — all eight

| gate | responsibility | status in v1.2 |
|---|---|---|
| **A0** | Study A harness reproduces the census | retained (v1.1 §9); additionally must reproduce §4's 84 / 83 / 91 and the 8 pairs |
| **A** | identity-partition (P0) reproduction | retained; same additional reproduction |
| **B** | static-objective invariance at `k = 1` | retained |
| **C** | cost reconstruction | retained |
| **D** | category coverage | retained; principal resolution moved to G |
| **E** | certificate correctness | retained |
| **F** | determinism | retained, now covering `entry_node_id` and fields 1–7 |
| **G** | principal identity integrity | **new**, §1 |

**All eight must pass before any robustness scenario's outcome is computed.**

## 6. Execution discipline

- **Tier 1, exactly:** A0, A1a, A2a, A2b, A3, A4a/J3 (computed once), P0, P1,
  J1, J2a, J2b. **Tier 2 (A1b, A1c, A4b, P4) and P5 are not authorised.**
- **Order:** Gate G → Gate A0 → Gate A → remaining gates (B–F) → scenarios. Any
  gate failure **stops execution**; the failure is reported, and no scenario
  outcome computed after or around it is reported.
- **Not modified by execution:** v1, v1.1, this document, `scenarios_v1.json`,
  the frozen graph, the primary census, `stealthpath/risk.py` (including
  sourcing metadata), and all production code. `require_sourced()` is unchanged
  and still raises on any scenario table containing hypothetical values.
- **Segregation:** scenario tables are built in memory from `scenarios_v1.json`;
  every value that is not a production sourced weight carries its provenance label
  (`hypothetical_unsourced_scenario`, etc.) into every output row that used it,
  and no scenario output is written where production results live.
- No commit or push.

## 7. Authorisation boundary

Once this document is frozen and `17F` records all pre-execution checks as
passing, **Tier 1 execution is authorised** under v1 + v1.1 + v1.2. Nothing in
this step executed a Tier 1 scenario.
