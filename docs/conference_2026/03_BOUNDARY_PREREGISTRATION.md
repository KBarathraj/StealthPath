# 03 — Boundary Experiment Preregistration (conference track)

**Date:** 2026-11-29. This file registers **two** experiments:

- **E2a** — the single-edge boundary experiment with **N = 240** sampled
  perturbations, whose protocol was **frozen on 2026-11-27 before execution** at
  `docs/execution_2026-11/04_BOUNDARY_EXPERIMENT_PREREGISTRATION.md`,
  sha256 **`32488aab8d9000c090b4e08bfeaa85144e2d446c2a7d7cf43294d8e93fe8848b`**
  (re-hashed and confirmed this session). **That file is not edited, copied over,
  or re-registered here.** Part A below states its status and nothing more,
  because re-writing a preregistration after its results are known would destroy
  the only thing a preregistration is for.
- **E2b** — a **new, larger, exhaustive** extension, registered in Part B
  **below, before its outcomes were inspected**. Part B is the preregistration;
  its own sha256 is recorded in `04_BOUNDARY_EXPERIMENT_RESULTS.md` and re-hashed
  by the experiment script at run time.

---

# Part A — E2a (N = 240), already frozen and already executed

**Do not read Part A as a new registration.** It is a pointer plus an audit
record.

| Item | Value |
|---|---|
| Protocol | `docs/execution_2026-11/04_BOUNDARY_EXPERIMENT_PREREGISTRATION.md` |
| Protocol sha256 | `32488aab8d9000c090b4e08bfeaa85144e2d446c2a7d7cf43294d8e93fe8848b` |
| Frozen | 2026-11-27, **before** execution |
| Executed | 2026-11-27, `tools/boundary_experiment.py` (re-hashes the protocol at run time; recorded `protocol_matches_frozen: true`) |
| Design | 240 single-edge retypes, 120 within-modal + 120 across-modal, seed 20261127, 152-edge cone over 3 documented entries |
| Results | `docs/execution_2026-11/05_BOUNDARY_EXPERIMENT_RESULTS.md`, raw `results/execution_2026-11/boundary_raw.json` |
| Replicated this session | **Yes — byte-identical** output (`642d6cc9…`, `0757ac42…`), 6.9 s |
| Registered H1 (across-modal produces more switches) | **REFUTED**, permutation p = 1.000, reported unedited |

E2a satisfies the mission's "at least 200 unique perturbation configurations"
requirement on its own. Its text above the deviation line is unchanged, and its
refuted hypothesis is left as written.

**Why an extension is nonetheless registered.** E2a declared three limitations
in advance: one collection; single-edge only; **three documented entry points**.
The third is the one that can be removed with the data already in hand, and
E2a's own compute profile shows the sample size was never the binding
constraint — the whole 240-perturbation run costs **6.9 seconds**. The
single-edge perturbation space over *all* route-bearing entries is **17,766
configurations**, of which E2a sampled 1.35 %. E2b therefore replaces sampling
with a **census**, and replaces three entries with all 24.

---

# Part B — E2b preregistration: exhaustive single-edge census

**Status at the moment of writing: no E2b outcome has been computed or
inspected.** Everything in Part B that is a number about the *frame* (entry
count, cone size, configuration count, type universe) was measured before
freezing and is stated below so the script can assert it; nothing about any
*outcome* is known. Part B is frozen on writing; post-hoc changes go only into
the **Deviation Appendix** at the end, append-only.

**Code/data version.** Base graph `data/goad_graph.json` sha256
`3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2`; exact search
= the Pareto `(cost, hops)` `exact_history_search` verified in
`01_ALGORITHM_CORRECTNESS.md`; certificate =
`stealthpath/analysis/certificate.py` verified in
`02_OPTIMALITY_CERTIFICATE.md`; cost model = `risk.history_cost_fn` over
`risk.PROVISIONAL_WEIGHTS` (**23 of 35 weights sourced**, two unsourced types
carrying 67 walkable edges — see `00_PROJECT_RECONNAISSANCE.md` §4).

## B1. Research question

> Under single-edge perturbations of a frozen Active Directory identity graph,
> for which graph and path-cost conditions does history-dependent
> detection-cost planning select a different cost-optimal route than static
> weighted planning, and how accurately does the affine
> optimality-invariance certificate identify the cases whose optimal cost is
> unchanged?

The question is about **this model on this graph**. It is not a question about
real-world attacker stealth, real detection rates, or Active Directory in
general, and no answer may be phrased as if it were.

## B2. Hypotheses

Registered **before** execution. H-B2 is the **single primary test**; the others
are confirmatory/descriptive and are labelled as such.

- **H-B1 (directional, descriptive).** The pair-level genuine-switch rate over
  `k ∈ [1, 2]` is **below 5 %**. (Prediction: the route invariance observed on
  three entries extends to all 24.)
- **H-B2 (PRIMARY, directional, paired).** Within-modal perturbations (new type
  at weight 4.0 — category changes, static weight does not) produce a
  genuine-switch rate **greater than or equal to** across-modal perturbations
  (new type at weight ≠ 4.0), compared **paired within each perturbed edge**.
  **Provenance, stated honestly:** this direction is the *opposite* of E2a's
  registered H1, and it comes from E2a's **post-hoc** observed mechanism
  (`ΔR` drives switching, `ΔB` does not). E2a generated the hypothesis; E2b
  tests it on a design that is ~74× larger, uses 8× as many entries, and is a
  census rather than a sample. It is therefore a genuine test of a prior
  exploratory finding, **not** a prediction made before any data existed, and the
  manuscript must say so in exactly those terms.
- **H-B3 (mechanism, confirmatory).** Every genuine switch has `ΔR < 0`, and its
  crossover `k* = 1 − ΔB/ΔR` lies inside `(1, K]`.
- **H-B4 (certificate, confirmatory).** The number of **false-invariant**
  certifications is **0**.

**H-B0 (null, for the primary test).** The within-modal and across-modal
genuine-switch rates are equal within edges (paired difference = 0).

## B3. Experimental unit

The **(perturbation configuration, entry point) pair**. There are 17,766
configurations × 24 entries = **426,384** pairs. A configuration-level
"any entry switches" indicator is also reported.

**Dependence is structural and must not be ignored.** All pairs come from **one**
graph; configurations sharing a perturbed edge are correlated; entries sharing
route prefixes are correlated. Pairs are therefore **not** independent
replications, and no analysis below treats them as such. Specifically: the
primary comparison is **paired within edge**, and every interval estimate is a
**cluster** estimate with the **perturbed edge** as the cluster.

## B4. Sampling frame — and why it is complete

- **View:** `AttackGraph.load(data/goad_graph.json).with_gpo_expansion()`.
- **Allowed set:** `DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES` (30 types).
- **Targets:** `view.tier0_targets()` — **8** nodes.
- **Entries:** every node with `kind == "User"`, not itself a target, that has a
  route to a target under `history_cost_fn(k=1)` with `max_hops = 20`.
  Measured: **24**. Derived by reachability, never a hand-written list; the
  script asserts the count is 24 and records the names.
- **Cone (the perturbable edge set):** edge indices `ei` such that
  `view.edges[ei].rel_type ∈ DEFAULT_TRAVERSAL_SET`, the edge's **source** is
  reachable from the entry set over the allowed set, and the edge's **target**
  can reach some target over the allowed set. Measured: **658** edges.

**Completeness.** An edge outside the cone cannot lie on any entry→tier-0 walk,
so retyping it cannot change any entry's optimal route. Restricting to the cone
loses **no** route-change event for the registered entry set. The frame is
therefore complete for the outcome, not merely convenient.

`GPLink` and `Contains` edges are **not** perturbed (they are not in
`DEFAULT_TRAVERSAL_SET`; they exist in this view only through the scoped GPO
expansion of build rule 3, and retyping directory structure into an attacker
action would not correspond to anything). They remain traversable, unchanged, in
every perturbed graph.

## B5. Retype universe and strata

The **28** costable types of `DEFAULT_TRAVERSAL_SET` (those present in
`PROVISIONAL_WEIGHTS`), split by the **new** type's static weight:

- **within-modal (9 types, weight 4.0):** `AllowedToDelegate, CanPSRemote,
  DumpSMSAPassword, ForceChangePassword, GenericAll, GenericWrite, Owns,
  WriteDacl, WriteOwner`.
- **across-modal (19 types, weight ≠ 4.0):** `AddAllowedToAct,
  AddKeyCredentialLink, AddMember, AddSelf, AdminTo, AllowedToAct, CanRDP,
  DCSync, ExecuteDCOM, HasSIDHistory, HasSession, MemberOf, ReadGMSAPassword,
  ReadLAPSPassword, SQLAdmin, SpoofSIDHistory, SyncLAPSPassword,
  WriteAccountRestrictions, WriteSPN`.

The split is motivated by the collection's weight concentration (93.9 % of
walkable edges at 4.0): within-modal perturbations ask *"does reshuffling
technique categories at constant weight move routes?"* and across-modal ask
*"does changing a single static weight move routes?"* — the two terms of
`ΔC(k) = ΔB + (k−1)ΔR`. Because the design is a census, **every cone edge
contributes to both strata**, which is what makes the paired analysis in B9
possible and is a direct methodological improvement on E2a's unpaired design.

**Declared caveat, as in E2a:** "within-modal" means *constant weight,
category-varying*; weight 4.0 spans several categories, so the category change
is intrinsic to the stratum and is in fact the mechanism under test.

## B6. Perturbation procedure

One configuration = (cone edge `ei`, new type `t'`) with `t' ≠` the edge's
current type. The perturbed graph is built **in memory**: all nodes and all other
edges identical, `ei`'s `rel_type` replaced (and hence its weight and its
category). Endpoints, properties, node set, target set, entry set, allowed set,
`max_hops = 20` and the view are **fixed**.

**Nothing is written to `data/`.** The frozen graph's bytes are unchanged and its
hash is asserted at run time.

## B7. Enumeration, size, and seeds

- **Census, not a sample.** Every `(ei, t')` pair in the frame is evaluated:
  `Σ_{ei ∈ cone} |{t' ∈ costable : t' ≠ type(ei)}|` = **17,766** configurations
  (measured before freezing; the script asserts this count).
- Duplicates are impossible by construction (each pair is enumerated once);
  enumeration order is `(edge index, type name sorted)`, so the run is
  deterministic without a selection seed.
- **`SEED = 20261129`** is used **only** for the resampling in B9 (cluster
  bootstrap, permutations) and for the two preregistered subsamples in B8. It
  plays no part in choosing perturbations.

## B8. Measurements recorded per pair

For every (configuration, entry): configuration id; perturbed edge index,
endpoints, old type/weight/category, new type/weight/category, stratum; entry
name; feasibility at each `k`; static (`k = 1`) optimal cost, hops and route;
history (`k = K`) optimal cost, hops and route; `B` and `R` of both; `ΔB`, `ΔR`;
crossover `k*` where defined; `route_change`; `genuine_switch`; `tie`;
`certified` (certificate prediction); `static_change_vs_baseline` (O1);
K-sensitivity flags at `K ∈ {1.2, 1.5, 2.0, 3.0, 5.0}`; wall-clock runtime per
configuration.

**Primary `K` = 2.0.** `k = 1.2` is the model's operating point and is reported
separately.

Definitions, fixed here:
- `route_change` — the relationship-type sequence at `k = 1` differs from that at
  `k = K`.
- `certified` — `B₁ + (K−1)R₁` equals the `k = K` optimal cost (tolerance 1e-9),
  i.e. the `k = 1` optimum is still cost-optimal at `K`.
- **`genuine_switch` (the primary outcome)** — `route_change` **and** the `k = K`
  optimum is **strictly** cheaper than the `k = 1` optimum re-priced at `K`.
- `tie` — `route_change` **and** `certified`: a different co-optimal route came
  back at equal cost. **Ties are recorded and reported but never counted as
  boundary crossings.** A tie-break difference is not a substantive route switch.

**Verification layers (preregistered, not optional):**
1. **Certificate soundness grid** — a 15-point interior `k`-grid of exact solves,
   run on **every** genuine switch plus a seeded random subsample of **2,000**
   feasible pairs with `R₁ > 0` (seed 20261129). A pair is *grid-unsound* if the
   certificate certified invariance while the grid finds a cheaper route.
2. **Independent search reference** — the FIFO label-correcting Pareto search
   (`tools/boundary_experiment.pareto_reference_cost`, a structurally different
   algorithm from the production heap search) is run at `k = K` on **every**
   genuine switch if there are ≤ 3,000 of them, otherwise on a seeded random
   subsample of 3,000. Disagreements are reported.

## B9. Statistical analysis

**Everything is reported with explicit numerators and denominators.** Percentages
never appear alone.

1. **Rates.** Pair-level and configuration-level genuine-switch rate, route-change
   rate, tie rate, cost-change rate, and O1 rate — overall, by stratum, by entry,
   and by old/new category.
2. **Primary test (H-B2 vs H-B0).** For each cone edge `e`, compute its
   within-modal genuine-switch rate `w_e` and across-modal rate `a_e` over that
   edge's configurations (all entries pooled within the edge). The statistic is
   the mean paired difference `mean_e(w_e − a_e)` over the 658 edges.
   - **Exact two-sided sign test** on the edges with `w_e ≠ a_e`.
   - **Paired cluster bootstrap**, 10,000 resamples of the 658 edges with
     replacement, seed 20261129, giving a percentile 95 % CI for the mean paired
     difference.
   - Reported together with the raw counts per stratum.
3. **Interval estimates.** Every rate gets a **cluster bootstrap** 95 % CI with
   the perturbed edge as the cluster (10,000 resamples, seed 20261129). A Wilson
   interval is **also** reported for comparability with E2a, explicitly labelled
   as the interval that *ignores* clustering and therefore understates
   uncertainty.
4. **Effect size.** Risk difference (within − across) with its CI; and the
   per-edge paired difference distribution.
5. **Certificate accuracy.** False-invariant count / feasible pairs;
   grid-unsound count / graded pairs; reference disagreements / checked pairs.
6. **Mechanism.** For every genuine switch: `ΔB`, `ΔR`, `k*`; and the joint
   distribution of `(ΔB, ΔR)` for switches vs non-switches.
7. **K-sensitivity.** Genuine-switch rate at each `K ∈ {1.2, 1.5, 2.0, 3.0, 5.0}`.
8. **Conditions associated with switching.** Descriptive only: switch rate by
   entry, by the entry's baseline `R(P)`, by baseline hop count, by old category,
   by new category, and by whether the perturbed edge lies on the entry's
   baseline route. **Labelled exploratory**; no p-value is attached to these and
   no model is fitted to select among them.

**What a p-value here does and does not mean.** The design is a **census of one
graph's single-edge perturbation space**, so there is no sampling from a
superpopulation of perturbations. The sign test and bootstrap quantify whether
the within-vs-across difference is robust **to which edges this particular graph
contains**. They say nothing about other organisations' directories. No p-value
substitutes for the mechanism analysis in item 6.

## B10. Multiple comparisons

**One primary test: H-B2.** H-B1, H-B3, H-B4, the K-sensitivity curve, the
per-entry rates and every item in B9.8 are secondary or exploratory, are labelled
as such, and carry **no** correction. No outcome is promoted to primary after the
fact.

## B11. Inclusion, exclusion, missing data, failure handling

- **All 17,766 configurations are included.** None is dropped for any reason,
  least of all its outcome.
- A (configuration, entry) pair with **no** feasible route at some `k` is recorded
  `infeasible` for that `k` and excluded only from rates whose denominator is
  stated as "feasible pairs". Infeasible counts are reported.
- **Halt condition:** if any false-invariant certification occurs, the
  certificate claim is **not** published; the case is reported in full and the
  experiment stops short of asserting certificate soundness.
- **Halt condition:** if the independent reference disagrees with the production
  search on any checked pair, the affected numbers are reported as unverified and
  the disagreement is investigated before any claim.
- If the run cannot complete (time or memory), the **completion fraction is
  reported** and the analysis is run on the completed prefix of the deterministic
  enumeration, with that stated prominently. No alternative design is substituted
  silently.

## B12. Stopping rule

Fixed census. No interim analysis, no optional stopping, no peeking: the run
completes all 17,766 configurations before any aggregate is computed.

## B13. Planned figures and tables

1. Table — genuine-switch, route-change, tie and O1 rates with counts and cluster
   CIs, overall and by stratum.
2. Table — primary paired stratum comparison: mean paired difference, sign-test
   p, bootstrap CI.
3. Table — certificate accuracy (false-invariant, grid-unsound, reference
   disagreements), with denominators.
4. Figure — genuine-switch rate vs `K`.
5. Figure — `(ΔB, ΔR)` scatter, switches highlighted, with the `k* = 1 − ΔB/ΔR`
   contour at `K`.
6. Figure or table — switch rate by entry, against that entry's baseline `R(P)`.
7. Machine-readable `results/conference_2026/census_raw.jsonl` (one record per
   configuration), `census_summary.json`, and `census_pairs.csv` for the switch
   subset. Historical artifacts under `results/` and
   `results/execution_2026-11/` are untouched.

## B14. Interpretation rules, fixed in advance

- **Genuine-switch rate low (< 5 %) at pair level:** history-aware planning
  rarely changes the optimal route on this collection, now established over the
  whole single-edge perturbation space and all route-bearing entries. The
  invariance result is **strengthened and generalised within this graph** — and
  **not** beyond it.
- **Within-modal ≥ across-modal, sign test significant:** supports the
  path-level `ΔR` mechanism over the graph-wide weight-concentration
  explanation, and confirms E2a's post-hoc finding on a much larger design.
- **Across-modal > within-modal:** E2a's post-hoc mechanism does **not** survive
  at scale; report that, and retract the mechanism claim to "observed on 240
  sampled perturbations only".
- **Genuine-switch rate substantial (> 20 %):** history-aware planning *does*
  change routes under perturbation; the frozen-graph invariance is then a
  property of the unperturbed collection specifically, and must be reported that
  way.
- **Any false-invariant certification:** halt per B11; the certificate claim is
  withdrawn.
- **Any `genuine_switch` with `ΔR ≥ 0`:** H-B3 is refuted; report the
  counterexample explicitly, since it would show the mechanism is not the whole
  story.
- A result that contradicts any registered hypothesis is reported as such. **No
  hypothesis in Part B is edited after execution.**

## B15. Declared limitations

- **One collection.** GOADv2. Nothing here establishes cross-organisation
  generality; a second real AD graph remains the open item.
- **Single-edge** perturbations only. Multi-edge interactions are untested and no
  claim about them is made.
- **One cost model and one category taxonomy.** The nine/ten technique
  categories are the model's own; a different taxonomy would change `R(P)`.
- **The weights are proposed detection costs, not measured detection
  probabilities**, and 12 of 35 are unsourced (2 of which carry 67 walkable
  edges). A route-change rate is a statement about this cost model.
- **`k` is a declared parameter.** The experiment sweeps it; it does not
  calibrate it.
- **Census ≠ generality.** 17,766 perturbations of one graph are not 17,766
  independent environments. Every interval is a cluster interval and is
  interpreted as sensitivity to this graph's edge set.
- **H-B2's provenance** is E2a's post-hoc observation, as stated in B2.

## B16. Reproducibility commitments

- Script: `tools/boundary_census.py`. It asserts the base-graph hash, re-hashes
  **this file** at run time, and records both hashes plus the frame sizes (24,
  658, 17,766) in its summary output.
- Deterministic: no selection randomness; resampling seeded at 20261129; the
  exact search and the certificate are deterministic.
- Environment (Python version, platform, package versions) recorded in the
  summary.
- Outputs confined to `results/conference_2026/`.

---

<!-- ───────────────────────── DEVIATION APPENDIX ─────────────────────────
Append-only. Nothing above this line is edited after execution. Each entry:
date, what deviated, why, and what it affects. -->
