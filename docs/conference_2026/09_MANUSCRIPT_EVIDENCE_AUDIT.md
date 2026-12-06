# 09 — Manuscript Evidence Audit

**Date:** 2026-11-29
**Purpose:** the source-of-truth ledger for the final manuscript revision. Every
number the paper may quote appears here with its recomputed value, the artifact or
command it came from, and a status. **A figure absent from this file does not go in
the paper.**

**Method.** Every value below was recomputed in this session from the repository —
from `data/goad_graph.json`, `stealthpath/`, and the raw census outputs
(`census_pairs.csv.gz`, 426,384 rows, parsed independently of
`census_summary.json`). Where my recomputation agrees with the stored summary, both
are reported. Where it disagrees, or where a stored figure rests on a definition
the preregistration words differently, that is called out and the paper is told
which to use.

**Scope note.** My reanalysis ran on **Python 3.13.11**; the census recorded
**3.12.10** (`census_summary.environment`). Every statistic reproduced exactly
across that version gap. That is incidental evidence of cross-version stability and
is used as such in §13 — not as a claim about the census.

---

## 0. Headline findings of this audit

Nine things a reviewer would find, in descending severity. Each is resolved below.

| # | Finding | Severity | Resolution |
|---|---|---|---|
| **A1** | The **screening criterion's perfect separation (0 / 423,932) depends on a definition the preregistration words differently.** As implemented, "on route" means the perturbed edge lies on the *perturbed* graph's static optimum → 84/84 on-route, 0/423,932 off-route. As §B9 item 8 registered it — "the entry's **baseline** route" — the answer is **64/84 on-route and 20 of 424,440 off-route switches**: the separation fails. | **Critical** | Paper must state the implemented definition, record the deviation, and report the registered version's 64/84. See [11](11_SCREENING_CRITERION_REVIEW.md). |
| **A2** | The **31× claim compares two different contrasts.** 2,637 counts "the perturbation moved the *static* optimum away from the unperturbed baseline"; 84 counts "the *history* term moved the optimum away from the perturbed static optimum". Not symmetric. | **Major** | Report both contrasts explicitly; add the matched contrast (§3.4), which shows static and history-aware planners are **equally** perturbation-sensitive. |
| **A3** | **84 is the count for the preregistered interval (1, 2] only.** At K = 5 it is 94. The counts are nested, not conflicting. | **Major** | Headline must carry its interval. §3.2. |
| **A4** | The **93.909 % / HHI 0.8837 concentration figures use `DEFAULT_TRAVERSAL_SET` (4,991 edges)**, while every reported route runs on `with_gpo_expansion()` (**5,728** edges), where the same modal count gives **81.826 % / HHI 0.6964**. | **Major** | Deliberate and documented in `dashboard/compute.py:81-88`, but the paper must name the denominator and report both. §2.3. |
| **A5** | Two cited references are weaker than the draft claims: **Youssef 2026** is marked `CROSSREF + abstract` but only two secondary sources corroborate it (publisher page unread); **Akwo et al.** could not be located at all. | **Major** | Downgrade and disclose. See [12](12_CITATION_AND_RELATED_WORK_AUDIT.md). |
| **A6** | **Two principals' names are ambiguous in this collection** — `ADMINISTRATOR@ESSOS.LOCAL` and `ADMINISTRATOR@SEVENKINGDOMS.LOCAL` each name both a `CertTemplate` and a `User`. A name-based reimplementation silently gets a different frame. | **Moderate** | Methodology must state that principals resolve by node index and `kind == "User"`. §2.4. |
| **A7** | `R(P*) = 0 ⟹` invariance is a **theorem**; the project's own record presents it alongside the empirical off-route observation without separating them. | **Moderate** | Separated in [11](11_SCREENING_CRITERION_REVIEW.md); paper must label each. |
| **A8** | The draft says costs are "derived from a named ATT&CK technique". **Only 14 of the 23 sourced weights carry a technique ID**; 9 are sourced to a Sigma rule or writeup only. | **Moderate** | Reworded in §2.2. |
| **A9** | **18 of 23 sourced weights have at least one `NONE_FOUND` telemetry half.** "Both baseline halves answered" is not "both halves found telemetry". | **Moderate** | Disclosed in §2.2 and in the paper's limitations. |

---

## 1. Artifacts and their hashes

| Artifact | SHA-256 | Status |
|---|---|---|
| `data/goad_graph.json` | `3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2` | **cite by hash**; recomputed today |
| `data/goad_graph_perturbed.json` | `7f80e6dc02ba3aed4896a5f201fbccd447dfe893ba6f16de2dd5b99ab88ed172` | gitignored, local only; recomputed today |
| `results/h5_h6.json` (accepted) | `ec090a95f08d43083e43e0f70f1306fc96ac249feb515088eeafbd2198f98fdd` | accepted working artifact |
| `results/archive/h5_h6_committed_7f70ac1.json` | `7a5d92df2ffcfcf9b4d1a4b4993be9ca5c7338b14795a4691a53be8fd015c12d` | **preserved historical artifact**, byte-identical to `7f70ac1:results/h5_h6.json`; verified today |
| `03_BOUNDARY_PREREGISTRATION.md` | `d6b78678bd25a11a91c6458b8222a12d19b63d27ac714565dac8ff46a94d72c9` | frozen before execution; `census_summary.protocol_matches_frozen: true` |

**Preservation verified this session**: archive exists, sidecar exists
(`h5_h6_committed_7f70ac1.provenance.md`), archive bytes `==` git object bytes,
working artifact unchanged (mtime 2026-11-01 22:47:28 intact), nothing staged or
committed, no experimental output regenerated. The two artifacts are kept distinct
throughout this audit: **no figure below is drawn from the archive**, which is
cited only where the historical convergence range is discussed.

---

## 2. Graph and model facts

### 2.1 Structure — all recomputed from `3c1bef97…`

| Quantity | Value | Status |
|---|---|---|
| Nodes | **783** | ✅ verified |
| Relationships, total | **5,825** | ✅ verified |
| Walkable under `DEFAULT_TRAVERSAL_SET` | **4,991** | ✅ verified |
| Walkable under `DEFAULT_TRAVERSAL_SET ∪ GPO_EXPANSION_EDGES` | **5,728** | ✅ verified — **this is the set the planners use** |
| Tier-0 targets | **8** (`ESSOS.LOCAL`, `SEVENKINGDOMS.LOCAL`, `NORTH.SEVENKINGDOMS.LOCAL`, and `DOMAIN ADMINS` / `ENTERPRISE ADMINS` of each) | ✅ verified; DC computer objects remain opt-in and off |
| Route-bearing `User` principals | **24** | ✅ verified (§2.4) |
| Technique categories, default set | **9** | ✅ verified |
| Technique categories, expansion view | **10** | ✅ verified |
| Augmented state space, expansion view | **783 × 2¹⁰ = 801,792** | ✅ verified |
| Augmented state space, default set | 783 × 2⁹ = 400,896 | ✅ verified — **not** the figure for any reported route |

### 2.2 Weight model

| Quantity | Value | Status |
|---|---|---|
| Relationship types with a `RiskWeight` | **35** | ✅ |
| Sourced | **23** | ✅ |
| Unsourced | **12** | ✅ |
| Unsourced types **with edges in this collection** | `AddKeyCredentialLink` **66**, `ReadGMSAPassword` **1** | ✅ exactly two |
| Weight floor / ceiling | 0.1 / 10.0 | ✅ |
| Repeat multiplier used throughout | `k`, primary interval `[1, 2]` | ✅ |
| Sourced weights carrying an **ATT&CK technique ID** | **14 of 23** | ✅ **A8** |
| Sourced weights with **no** technique ID (named Sigma rule or writeup only) | **9 of 23** — `AdminTo`, `AllowedToAct`, `AllowedToDelegate`, `GenericAll`, `GenericWrite`, `MemberOf`, `Owns`, `WriteDacl`, `WriteOwner` | ✅ |
| Sourced weights with at least one `NONE_FOUND` telemetry half | **18 of 23** (5 native, 16 endpoint) | ✅ **A9** |
| ATT&CK release version / Sigma repository revision | **recorded nowhere in the repository** | ❌ |

**Mandatory wording — and A8/A9 tighten it further.** The weights are **proposed
detection costs**. They are **not calibrated detection probabilities**, and **12 of
35 are unsourced**. Two further corrections, both of which the current draft
overstates:

- **A8.** The draft abstract says each relationship's cost is "derived from a named
  ATT&CK technique and the telemetry that would record it". **Only 14 of the 23
  sourced weights carry an ATT&CK technique ID**; the other 9 are sourced to a named
  SigmaHQ rule file or a published detection writeup with no technique mapping.
  Correct form: *"traced to a named ATT&CK technique (14 of 23) or a named SigmaHQ
  rule or published detection writeup (the remaining 9)"*.
- **A9.** The sourcing gate requires **both** telemetry halves — native directory
  auditing and endpoint/EDR — to be *answered*, using `NONE_FOUND` where a half was
  checked and came back empty. **18 of 23 sourced weights carry at least one
  `NONE_FOUND` half.** "Both halves answered" must therefore never be paraphrased as
  "both halves found telemetry": for most sourced weights the detection basis is
  **one-sided**. That is a limitation of the model and simultaneously a finding about
  AD telemetry coverage, and the paper should present it as both.

The paper must never state or imply that every weight is sourced, that every sourced
weight maps to ATT&CK, or that any weight measures a real detection probability. All
three have appeared in project prose and all three are false.

### 2.3 Concentration — **A4**, state the denominator

| Denominator | Walkable | Modal weight | Modal count | Modal share | HHI (weights) |
|---|---|---|---|---|---|
| `DEFAULT_TRAVERSAL_SET` | 4,991 | 4.0 | 4,687 | **93.909 %** | **0.8837** |
| `… ∪ GPO_EXPANSION_EDGES` (**the planners' set**) | 5,728 | 4.0 | 4,687 | **81.826 %** | **0.6964** |

The numerator is the same 4,687; only the denominator moves. The 737 extra edges
are `Contains` (729) and `GPLink` (8), both priced at the floor 0.1 — so the
expansion view is bimodal (4,687 at 4.0, 737 at 0.1) rather than less concentrated
in a loose sense.

Choosing the narrower denominator is **deliberate and documented**
(`dashboard/compute.py:81-88`: widening it "would silently move … both HHIs onto a
different denominator"). It is defensible — structural edges are not attacker
techniques — but the paper reports results computed on the *wider* set, so it must
give the denominator with the number and report both. Quoting 93.909 % beside a
route computed on 5,728 edges, without saying so, is the kind of mismatch a careful
reviewer catches.

### 2.4 Frame definition — **A6**

The 24 principals are `view.nodes[i].kind == "User"`, `i` not itself a target, and
`exact_history_search` feasible at `k = 1`. **Resolution is by node index, not by
name.** `v.find(name="ADMINISTRATOR@ESSOS.LOCAL")` returns **two** nodes — a
`CertTemplate` (index 9) and a `User` (index 268); likewise
`ADMINISTRATOR@SEVENKINGDOMS.LOCAL` (362 `CertTemplate`, 672 `User`). Taking the
first match yields a node with no route and a frame of 22. The methodology section
must say this, or an independent reimplementation will not reproduce the frame.

---

## 3. The boundary census

### 3.1 Design and completeness — recomputed from the raw CSV

| Quantity | Stored summary | My recomputation | Status |
|---|---|---|---|
| Configurations | 17,766 | **17,766** | ✅ |
| Principals | 24 | **24** | ✅ |
| (configuration, principal) pairs | 426,384 | **426,384** rows | ✅ |
| Infeasible pairs | 0 | **0** | ✅ |
| Excluded | 0 | **0** | ✅ |
| Cone edges | 658 | **658** distinct `edge_index` | ✅ |
| Costable types | 28 | 28 (9 within-modal, 19 across-modal) | ✅ |
| `is_full_census` | `true` | — | ✅ |
| `protocol_matches_frozen` | `true` | — | ✅ |
| Wall time | 7,168.02 s = **1.991 h** | — | ✅ |
| Mean / max per configuration | 395.97 ms / 554.045 ms | — | ✅ |
| Resampling seed | 20261129 | reproduced H-B2 exactly with it | ✅ |

17,766 = 658 edges × 27 alternative types (28 costable types minus the edge's own).
Both of §B11's halt conditions were checked and neither fired.

### 3.2 The outcome, at every K — **A3 resolved**

The outcome definition is **identical at every K** and the denominator is **always
426,384**. From `tools/boundary_census.py:362-385`, a *genuine switch* at `K` is

> the `K`-optimal route differs from the `k = 1`-optimal route **and** its cost at
> `K` is strictly below `C_K(P*₁) = B₁ + (K − 1)R₁` — i.e. the history-aware
> planner does strictly better than carrying the static optimum forward.

| K | switches | n | rate |
|---|---|---|---|
| 1.2 | 31 | 426,384 | 0.00727 % |
| 1.5 | 58 | 426,384 | 0.01360 % |
| **2.0 (preregistered primary)** | **84** | **426,384** | **0.01970 %** |
| 3.0 | 90 | 426,384 | 0.02111 % |
| 5.0 | 94 | 426,384 | 0.02205 % |

**Verified: the switch *sets* are strictly nested** (0 violations; set inclusion
holds at every consecutive pair). This is what the affine model predicts — with
`ΔR < 0`, once `ΔC(k) = ΔB + (k−1)ΔR` goes negative it stays negative — so the
table is a **monotone K-sensitivity function**, not five competing estimates.

**Required wording.** The headline is *"84 of 426,384 pairs (0.0197 %) over the
preregistered interval `k ∈ (1, 2]`"*. It is **wrong** to write "84 switches" with
no interval, and **wrong** to treat 94 as a correction to 84. The paper should
present the whole table, because saturation — 84 → 90 → 94 as K triples then
doubles again — is itself a finding: the effect is bounded, not merely small.

### 3.3 Rates at three different units — the percentages reconciled

All three published percentages are correct for their own unit. They are **not**
interchangeable, and the paper must never set them side by side without their
denominators.

| Statistic | Unit | Numerator / denominator | Rate |
|---|---|---|---|
| Census, pair-level | (configuration, principal) | **84 / 426,384** | **0.0197 %** |
| Census, configuration-level ("any principal switches") | configuration | **76 / 17,766** | **0.4278 %** |
| Census, edge-level | cone edge | **24 / 658** | 3.65 % |
| Census, principal-level | principal | **5 / 24** | 20.8 % |
| **E2a (historical sample), configuration-level** | configuration | **5 / 240** | **2.083 %** |

The **only legitimate comparison with E2a is configuration-level against
configuration-level: 2.083 % vs 0.4278 %, a 4.9× over-statement by the sample.**
Comparing E2a's 2.083 % with the census's 0.0197 % is comparing a configuration
rate with a pair rate and is meaningless. E2a's own artifact confirms the unit:
`boundary_summary.k_sensitivity_any_switch_rate` has `n = 240` — configurations,
"any switch" pooled over its 3 entries.

Why the sample over-stated: E2a drew its 3 entries from the principals the project
had already written about, and its 152-edge cone around only those. The census finds
**19 of 24 principals and 634 of 658 edges never switch at any K ≤ 5**.

### 3.4 Static vs history sensitivity — **A2 resolved**

The two quantities compared in the 31× claim are different contrasts:

| Contrast | Definition | Count / 426,384 |
|---|---|---|
| **Static sensitivity** (`static_change_vs_baseline`) | perturbed graph's `k=1` optimum ≠ **unperturbed** baseline route | **2,637** (0.6185 %) |
| **History sensitivity** (`genuine_switch`) | perturbed graph's `k=2` optimum ≠ perturbed graph's `k=1` optimum | **84** (0.0197 %) |

2,637 / 84 = **31.4×**. The claim is *true and meaningful* — "the same perturbations
move the static optimum 31 times more often than the repeat penalty re-selects it" —
but it holds **one factor fixed in each case that the other varies**, and the paper
must say so in the sentence that reports it.

**A matched contrast is available and strengthens the paper.** Because all 24
principals have identical routes at `k = 1` and `k = 2` on the unperturbed graph
(§4.1), "the perturbation changes the history-aware optimum" is computable from the
cross-tabulation:

| | `route_change` = 0 | `route_change` = 1 |
|---|---|---|
| static optimum unmoved (`o1 = 0`) | 423,747 | **0** |
| static optimum moved (`o1 = 1`) | 2,553 | **84** |

- **All 84 history switches occur in pairs where the perturbation had already moved
  the static optimum.** Zero of the 423,747 pairs with an unmoved static optimum
  show a history switch. This is a second clean separation, independent of the
  on-route one, and it is **new in this audit**.
- Matched contrast: the perturbation moves the static optimum in **2,637** pairs and
  the history-aware optimum in **2,553 to 2,637** pairs (exact value not recoverable
  from stored data; the 84 ambiguous cases are those where both contrasts fire).
  **Under a matched contrast the two planners are equally perturbation-sensitive,
  to within 3.2 %.** The history term barely changes *which* perturbations matter;
  it changes *which route is chosen* in 84 of them.

That is a sharper statement of the paper's finding than 31× alone, and it closes the
obvious reviewer objection that 31× compares unlike things.

### 3.5 Ties, certification, hops

| Quantity | Value | Note |
|---|---|---|
| `route_change` total | **84** | equals genuine + tie |
| **Ties** (route changed, cost identical) | **0** | the protocol reserved this outcome so a tie-break could not masquerade as a switch; it is empty |
| Pairs certified cost-invariant over `[1, 2]` | **426,300 / 426,384** | the complement is exactly the 84 |
| **False-invariant certifications** | **0 / 426,384** | |
| Grid-unsound cases (15-point grid) | **0 / 2,084** graded pairs | |
| Independent Pareto reference disagreements | **0 / 84** | |
| Max hops, `k = 1` / `k = 2` | **9 / 9** | so `max_hops = 20` **never bound** in the census |

The last row matters for the correctness contribution: the Pareto `(cost, hops)`
dominance rule of [01](01_ALGORITHM_CORRECTNESS.md) returns the same answer a
cost-only rule would on every census pair. The rule is necessary *in general* —
[01](01_ALGORITHM_CORRECTNESS.md) gives a counterexample under this weight table —
but the census is not evidence that it changed any reported number. **The paper must
say both halves.**

### 3.6 Mechanism — all 84, recomputed

| Quantity | Value |
|---|---|
| `ΔR < 0` | **84 / 84** |
| `ΔB ≥ 0` | **84 / 84** |
| `ΔB` range | **[0.0, 2.5]** |
| Distinct `ΔR` | **{−4.0, −3.6, −3.5, −0.3}** |
| Distinct `k* = 1 − ΔB/ΔR` | {1.0, 1.1111, 1.1143, 1.125, 1.1429, 1.25, 1.4286, 1.625, 1.6667} |
| `k*` in the registered open interval `(1, 2]` | **83 / 84** |
| `k* = 1.0` exactly | **1** |
| Max `k*` | **1.6667** — every crossover is below 1.67, which is why the rate saturates by K = 2 |

### 3.7 Where switching happens

| Breakdown | Numerator / denominator |
|---|---|
| Within-modal stratum | **37 / 128,784** = 0.02873 % |
| Across-modal stratum | **47 / 297,600** = 0.01579 % |
| `R(P*₁) = 0` | **0 / 301,518** — *theorem*, see [11](11_SCREENING_CRITERION_REVIEW.md) |
| `R(P*₁) > 0` | **84 / 124,866** = 0.0673 % |
| Perturbed edge on perturbed static optimum (**as implemented**) | **84 / 2,452**; off-route **0 / 423,932** |
| Perturbed edge on the **unperturbed baseline** route (**as registered**) | **64 / 1,944**; off-route **20 / 424,440** ← **A1** |
| Principals that ever switch | `SQL_SVC@NORTH` 46, `VAGRANT@ESSOS` 14, `ROBB.STARK@NORTH` 8, `CATELYN.STARK@NORTH` 8, `VAGRANT@SEVENKINGDOMS` 8; **other 19: zero** |

---

## 4. Baseline results — independently recomputed for all 24

### 4.1 The baseline table

Recomputed with `exact_history_search` on `with_gpo_expansion()` at `k = 1` and
`k = 2`, `max_hops = 20`:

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
| `SAMWELL.TARLY@NORTH`, `CATELYN.STARK@NORTH`, `ROBB.STARK@NORTH`, `VAGRANT@ESSOS`, `VAGRANT@NORTH`, `VAGRANT@SEVENKINGDOMS` | 2 | 4.10 | 4.10 | 0.00 | 4.10 |
| `LORD.VARYS@SEVENKINGDOMS` | 1 | 4.00 | 4.00 | 0.00 | 4.00 |
| `ADMINISTRATOR@ESSOS`, `ADMINISTRATOR@NORTH`, `ADMINISTRATOR@SEVENKINGDOMS`, `CERSEI.LANNISTER@SEVENKINGDOMS`, `DAENERYS.TARGARYEN@ESSOS`, `EDDARD.STARK@NORTH`, `ROBERT.BARATHEON@SEVENKINGDOMS` | 1 | 0.10 | 0.10 | 0.00 | 0.10 |

| Claim | Verified value |
|---|---|
| Documented `R(P)`: SAMWELL 0, SQL_SVC 0, TYWIN 25 | ✅ **0, 0, 25.00** |
| Routes unchanged between `k = 1` and `k = 2` | ✅ **24 / 24** |
| `R(P*) > 0` | ✅ **7 / 24** |
| `R(P*) = 0` | ✅ **17 / 24** |
| `C₂ = B + R` exactly | ✅ **24 / 24**, to float equality |
| Hop range | **1 – 9** |

### 4.2 The affine model

`C_k(P) = B(P) + (k − 1) R(P)` holds **by construction** of
`risk.history_cost_fn`, which charges an edge its weight on its category's first
appearance and `weight · k` thereafter; `B` is the sum of static weights and `R` the
weight of the repeat edges. Two conditions are required and both were checked in
source: **no ceiling clamp inside the cost body** (a `min(…, WEIGHT_CEILING)` would
break affinity), and the **category summary is a set of bits**, so "repeat" is a
function of the prefix only. The identity was confirmed numerically on all 24
baseline routes (§4.1) and on 426,384 census pairs via
`certified = |C_K(P*₁) − cost(P*_K)| < TOL`, which is exactly an affinity check when
the route is unchanged.

**Limit to state.** Affinity is a property of **this** history summary and penalty
form. A per-technique count instead of a set bit, or a non-linear penalty, destroys
it and with it the two-solve certificate.

---

## 5. Claims the paper must NOT make

Each has appeared in project prose or is an easy slip from the evidence.

| Forbidden claim | Why |
|---|---|
| "Detection weights measure detection probability." | They are proposed costs from technique + telemetry. No calibration exists. |
| "Every weight is sourced." | 23 of 35. Two unsourced types carry edges (66 + 1). |
| "The certificate is a new theorem." | It is an **instantiation of parametric shortest path** (Karp–Orlin 1981 and successors). Verified in [12](12_CITATION_AND_RELATED_WORK_AUDIT.md). |
| "Concentrated weights cause route invariance." | §3.4: the same perturbations move the static optimum 2,637 times. Concentration alone does not explain it; path-level `R`, `ΔB`, `ΔR` do. |
| "History-aware planning is unnecessary." | Unnecessary **on this graph, over `k ≤ 5`**. 84 counterexamples exist inside the census itself. |
| "A route-identity change implies a cost improvement." | Here they coincide (0 ties), but that is measured, not implied. The protocol separates them for this reason. |
| "The screening criterion is a theorem." | Only the `R(P*) = 0` half is. See [11](11_SCREENING_CRITERION_REVIEW.md) and its counterexample. |
| "Q-learning is superior to exact optimisation." | It matches the exact optimum and cannot beat it; `test_never_beats_the_exact_optimum` asserts so. |
| "First to …" | No exhaustive prior-art search was performed. |
| One graph generalises to Active Directory. | One sanitized lab collection, 783 nodes. |

---

## 6. Figures and tables — provenance index

| ID | File | Script | Source data | Verdict |
|---|---|---|---|---|
| C1 | `results/conference_2026/figures/figC1_switch_rate_vs_K.png` | `tools/figure_boundary_census.py` | `census_summary.k_sensitivity_pair_level` | **keep** — it is the K-sensitivity function of §3.2, the figure that makes A3 unmissable. Axis must be labelled with the 426,384 denominator. |
| C2 | `figC2_dB_vs_dR.png` | same | `census_switches.json` (84 records) | **keep** — the mechanism (`ΔR < 0`, `ΔB ≥ 0`) is the paper's causal claim. |
| C3 | `figC3_switch_rate_by_entry.png` | same | `census_summary.exploratory_breakdowns.by_entry` | **keep, with care** — 19 of 24 bars are zero; must not use a scale that makes 46/17,766 look common. |
| **new** | certificate-agreement table | — | §3.5 | **add as a table, not a figure** — four counts do not need a chart. |
| **new** | static-vs-history cross-tab | — | §3.4 | **add as a table** — it carries A2 and the new separation. |

`tools/figure_boundary_census.py` recomputes every label from the artifacts and
warns if `is_full_census` is false. Figures are deterministic but deliberately not
digest-pinned (build rule 10); the **numbers** are pinned by
`tests/test_reported_figures.py`.

---

## 7. What remains unverified

| Item | Status |
|---|---|
| `Akwo et al.`, *Computers & Security* 173:105206 | **not located** by search; cited claim must be dropped or re-sourced ([12](12_CITATION_AND_RELATED_WORK_AUDIT.md)) |
| `Youssef et al.` 2026, `10.1038/s41598-026-71934-z` | title/authors/date corroborated by **two secondary sources only**; publisher page unread → downgrade to INDEX |
| ATT&CK release version, Sigma revision | **not recorded anywhere** in the repo; the per-weight rule names are stored, the corpus version is not |
| BloodHound, GOADv2 | no citable versioned reference in the repo |
| The exact value of the matched contrast in §3.4 | bounded to [2,553, 2,637]; exact value needs route strings the census did not store |
| Generalisation beyond this collection | **unaddressed, and not addressable from this data** |
