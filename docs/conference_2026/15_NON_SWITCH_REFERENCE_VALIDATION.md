# 15 — Independent Non-Switch Reference Validation

**Date:** 2026-11-29 / 2026-11-30 (pass A completed on the second day; §6.2)
**Trigger:** r2 limitation 11, in its own words: *"The structurally different Pareto
reference was run on the 84 switches and not on a sample of non-switches, so
agreement is established exactly where it is most likely."* The census's own
preregistration (B8, verification layer 2) asked only for the switches. This is
the complement.

**Nature of the work.** A correctness audit of stored results, not an
experiment. No perturbation is new, no hypothesis is tested, no rate is
re-estimated, and no census output is rewritten. Every configuration validated
here was enumerated by the frozen protocol and is identified by its stored
`config_id`.

**Final classification:** **INDEPENDENT VALIDATION PASSED** — see §9. All
**426,300** non-switch pairs re-solved by an independent search at both penalty-interval
endpoints; **0** disagreements.

---

## 1. The registered definitions, quoted rather than restated

From `03_BOUNDARY_PREREGISTRATION.md` §B8, which is frozen and whose sha256
`d6b78678bd25a11a91c6458b8222a12d19b63d27ac714565dac8ff46a94d72c9` was re-verified
at the start of this work:

> - `route_change` — the relationship-type sequence at `k = 1` differs from that at
>   `k = K`.
> - `certified` — `B₁ + (K−1)R₁` equals the `k = K` optimal cost (tolerance 1e-9),
>   i.e. the `k = 1` optimum is still cost-optimal at `K`.
> - **`genuine_switch` (the primary outcome)** — `route_change` **and** the `k = K`
>   optimum is **strictly** cheaper than the `k = 1` optimum re-priced at `K`.
> - `tie` — `route_change` **and** `certified` […] **Ties are recorded and reported
>   but never counted as boundary crossings.**

**Primary `K` = 2.0**, `k_lo = 1.0`, `max_hops = 20`, view
`with_gpo_expansion()`, allowed set `DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES`.

**The non-switch population is therefore defined as the complement of
`genuine_switch` at `K = 2`**, and nothing else. It is *not* "pairs whose route
never moves at any `k`" — §2.4 shows why that distinction has teeth. No
definition was changed, widened, or substituted for this validation.

---

## 2. The validation population, reconciled against the census

### 2.1 Size

| | pairs |
|---|---|
| experimental units in the census | **426,384** |
| `genuine_switch = 1` (already independently checked, 0/84 disagreements) | **84** |
| **`genuine_switch = 0` — the population validated here** | **426,300** |

Recomputed from `census_pairs.csv.gz` (sha256 `81bea09b…`), not copied from the
summary. It reconciles with `census_summary.json`'s `certified_pairs = 426300` and
with `primary_outcome_genuine_switch.k = 84`.

### 2.2 Internal structure of the population

Every one of these holds for **all 426,300** non-switch pairs, with no exceptions:

| property | value | why it matters here |
|---|---|---|
| feasible at both `k = 1` and `k = 2` | 426,300 / 426,300 | nothing is excluded for infeasibility |
| `route_change` | **0** | the type sequence is identical at both endpoints |
| `tie` | **0** | no co-optimal-but-different route was ever returned |
| `certified` | **426,300** | the `k = 1` optimum is still cost-optimal at `K` |
| `k_star` defined | **0** | `ΔR = 0` on every non-switch pair, so there is no crossover to locate |

The last row is the structural fact that organises this whole audit. Across the
non-switch population the perturbation changes the optimal route's **repeat mass
not at all**; `ΔC(k) = ΔB + (k−1)ΔR` collapses to a constant, so the two endpoint
solves are not merely sufficient by theorem, they are the only places where
anything could differ. The 84 switches are exactly the pairs where `ΔR < 0`.

### 2.3 Distribution across the factors the brief requires coverage of

| factor | levels and counts (non-switch pairs) | reconciliation |
|---|---|---|
| **stratum** | within-modal **128,747**, across-modal **297,553** | 128,784 − 37 and 297,600 − 47 switches |
| **principals** | all **24**; 17,766 each, less that entry's switches (`SQL_SVC` 17,720, `VAGRANT@ESSOS` 17,752, `CATELYN.STARK` / `ROBB.STARK` / `VAGRANT@SEVENKINGDOMS` 17,758, the other 19 at 17,766) | per-entry totals in `exploratory_breakdowns.by_entry` |
| **configurations** | all **17,766**; 17,690 contribute all 24 entries, the rest 22 or 23 | the missing ones are that configuration's switches |
| **perturbed edge on the entry's optimal route** | **on 2,368**, off **423,932** | census `by_edge_on_baseline_route` 2,452 / 423,932, all 84 switches on-route |
| **baseline repeat mass `R(P*)`** | `R(P*) = 0` **301,518**, `R(P*) > 0` **124,782** | 124,866 − 84 switches; the 301,518 is the 70.7 % the screen fires on |
| **old category** | 8 categories, `acl_abuse` 380,355 … `remote_execution` 638 | §2.3 of `04_…RESULTS.md` |
| **new category** | all 9, `acl_abuse` 143,772 … `group_membership` 14,856 | ditto |

**One factor pair that must not be conflated, and is not here.** "The perturbed
edge lies on this entry's optimal route" (2,368 non-switch pairs) and
"the perturbed static route differs from the unperturbed baseline", the census's
O1 (2,553 non-switch pairs), are different predicates with different
denominators. All 84 switches satisfy both. The cell definitions in §4 key on the
first, computed from a route, because that is the factor the brief names.

### 2.4 Penalty-interval scope, stated because it bounds the claim

"Non-switch" is a statement about `k ∈ (1, 2]`, not about all `k`. Within this
population:

- **6 pairs** are genuine switches at `K = 3.0`;
- **10 pairs** are genuine switches at `K = 5.0`.

Which is exactly the census's nested k-sensitivity series (84 → 90 → 94). These
pairs are **correctly** classified non-switch at the registered primary `K`, and
this validation checks them at `k ≤ 2` only. Nothing here says their route is
stable at `k = 5`; the census already says it is not.

---

## 3. Decision: exhaustive, with a stratified sample layered on top

The brief's first choice is exhaustive validation if computationally reasonable.
It is, so **both** were run:

| pass | population | penalty values | purpose |
|---|---|---|---|
| **Pass A** | **exhaustive** — all 426,300 non-switch pairs | `k = 1`, `k = 2` (the interval endpoints) | the primary result |
| | *ran in two stages after a session teardown; §6.2* | | |
| **Pass B** | deterministic stratified sample, 279 pairs | `k = 1, 1.25, 1.5, 1.75, 2` | **interior** penalty values, plus coverage of the one factor stored columns cannot key on |
| **Pass C** | **exhaustive**, all 426,300 | — | search-free arithmetic re-derivation of the certificate flag |

Pass B exists for two reasons that pass A cannot cover. First, pass A checks the
endpoints; the endpoint theorem says that suffices, but a validation that assumes
the claim it is validating is worthless, so interior points are solved directly.
Second, the census stored no route for non-switch pairs, so a pair's
*edge-on-route* status is unknowable from stored columns and cannot be used to
stratify a selection — it has to be computed. Pass A sidesteps that by covering
everything; pass B measures it.

**No new perturbation experiment was run.** Every graph solved was rebuilt from a
stored `(edge_index, new_type)` configuration by the frozen perturbation rule.

---

## 4. Selection method and seed, fixed before any outcome was inspected

**Pass A** has no selection: it is the whole population, visited in the census's
own deterministic enumeration order (`config_id` ascending, entries in frame
order). No seed is used.

**Pass B.** Cells are the four-way cross
`(entry, stratum, edge-on-reference-route, R(P*) > 0)` — 24 × 2 × 2 × 2 = 192
nominal cells. Selection procedure, written into
`tools/validate_non_switch_interior.py` before it was first run:

1. seed a `random.Random` with **`VALIDATION_SEED = 20261129`** (the census's own
   resampling seed, reused so no new constant enters the record);
2. shuffle the non-switch population once in that order;
3. scan in shuffled order, solving each pair at `k = 1` to obtain its route and
   hence its cell;
4. admit the pair iff its cell holds fewer than `--per-cell = 3` members;
5. stop at a scan bound of 100,000 pairs.

A scan bound is needed because on-route pairs are 2,368 of 426,300 (0.56 %), so
the on-route cells fill slowly; 102,752 pairs were scanned to admit 279 across 99
cells. **The sample is an audit, not an estimator.** No rate, interval, or
confidence statement is computed from it, and its size supports no claim about
the population — pass A does that.

---

## 5. The independent algorithm

`tools/validate_non_switch_reference.py::label_correcting_route`, sha256
**`1e063c4b6554463e677710e455423bde1d13dba3be4fe2437302eb7142dd098b`**.

### 5.1 What is deliberately shared, and why

The frozen graph bytes, `AttackGraph` parsing and `out_edge_indices`, the
perturbation rule, `ad_schema.category_of`, and `risk.history_cost_fn` — that is,
**the data and the objective**. Substituting either would validate a different
experiment rather than the census. The brief's instruction is explicit: *"Reuse
graph parsing where appropriate, but preserve algorithmic independence."*

### 5.2 What is not shared

| | production `exact_history_search` | this reference |
|---|---|---|
| paradigm | **label-setting** | **label-correcting** |
| queue | binary heap, ordered by cost | **FIFO deque**, no ordering |
| tie-break | insertion counter (k-independent, deliberate) | **none** — no ordering to break |
| termination | stops when a target label is popped | runs to **queue exhaustion** |
| optimum selection | the first settled target label | final sweep over **every** target label |
| route | returned by the planner | reconstructed from **parent pointers** |

Both maintain a Pareto front on `(cost, hops)` per augmented state
`(node, category-set)`, because under a binding hop bound cost-only dominance is
unsound — that is the paper's C2 and is not in dispute between the two.

It is a *route-returning* reference, which the existing
`boundary_census.pareto_reference_cost` is not. That matters: a cost-only
reference can confirm an optimal value but cannot say anything about a route, and
route identity is half of what `route_change` means.

### 5.3 The decomposition is re-derived, not imported

`decompose_route` computes `B` and `R` directly from the route rather than calling
`analysis.certificate.decompose`, so the arithmetic the certificate rests on is
reproduced independently. It is checked by the identity `B(P) = C_1(P)` against
the reference's own `k = 1` optimum on every pair.

### 5.4 A positive control, run before the population

**A validator that cannot fail is not a validator.** Before any non-switch pair
was touched, the reference was run on all **84 known genuine switches**: it must
report the `k = 1` optimum as strictly beaten at `k = 2` in every case.

Result: **84 / 84 detected**, with the stored `k = 1` and `k = 2` optimal costs
reproduced exactly on all 84.

The first draft of the reference **failed this control 0 / 84** while agreeing on
every cost. The cause: parents were recorded as a *position* in the parent state's
label list, and Pareto pruning shifts those positions, so a child's recorded slot
could come to name a different label. The costs were right and the reconstructed
routes were not. It surfaced because `B(route)` stopped equalling the `k = 1`
optimum. Labels now carry immutable ids. Pinned by
`tests/test_non_switch_reference.py::test_the_returned_route_is_a_walk_that_prices_to_the_returned_optimum`,
whose docstring records why it exists.

Had the control been skipped, that bug would have produced a clean sweep of
"agreements" across the whole population and a confident, worthless report.

### 5.5 What each pass actually compares

Per pair, pass A checks all of:

1. feasibility at `k = 1` and at `k = 2`, against the stored flags;
2. the **optimal cost** at `k = 1` against stored `k1_cost` (tolerance 1e-6);
3. the **optimal cost** at `k = 2` against stored `kK_cost`;
4. `B` and `R` of the reference's own `k = 1` route, and whether that route
   re-priced at `K` still attains the reference's `k = 2` optimum — i.e. **no
   genuine switch**, derived without reference to the production's route and so
   insensitive to tie-breaking;
5. route classification: the reference's own `k = 1` and `k = 2` type sequences,
   against stored `route_change`;
6. the stored certificate arithmetic, `B₁ + (K−1)R₁ = kK_cost`.

Check 4 is the substantive one. Checks 2, 3 and 4 together are tie-break-robust:
they do not care which of several co-optimal routes either implementation picked.
Check 5 does, which is why a mismatch there is first tested for co-optimality
(`reprice = optimum`) and recorded as a co-optimal route-identity difference —
**never** counted as a switch — before being treated as a disagreement.

---

## 6. Results

### 6.1 Pass C — exhaustive, search-free

An arithmetic re-derivation over all 426,300 non-switch rows, independent of any
search:

| check | result |
|---|---|
| `B₁ = k1_cost` | **426,300 / 426,300** exact |
| `\|B₁ + (K−1)R₁ − kK_cost\|` | max **7.11 × 10⁻¹⁵** over 426,300 rows |
| rows flagged `certified` | **426,300 / 426,300** |
| failures at tolerance 1e-6 | **0** |

This establishes that the stored certificate flag is arithmetically faithful to
the stored costs on the entire population. It says nothing about whether those
costs are the true optima — that is passes A and B.

### 6.2 Pass A — exhaustive endpoint validation

`results/conference_2026/non_switch_validation/validation_summary_exhaustive.json`
(sha256 `a36a1192…`), `exhaustive_complete: true`.

| | |
|---|---|
| non-switch pairs in the population | **426,300** |
| **pairs re-solved by the independent search** | **426,300 — the whole population** |
| independent search solves (`k = 1` and `k = 2` per pair) | **852,600** |
| configurations rebuilt from stored `(edge_index, new_type)` | **17,766** |
| optimal-cost comparisons against stored values | **852,600** |
| **cost disagreements** | **0** |
| **feasibility disagreements** | **0** |
| **`genuine_switch` found where the census recorded none** | **0** |
| route-classification agreement (`route_change`) | **426,300 / 426,300** |
| co-optimal routes of differing identity at equal cost | **0** |
| stored certificate-arithmetic failures | **0** |
| **disagreements of any kind** | **0** |

So on every one of the 426,300 pairs the independent search returned the same
optimal cost at both endpoints, and the `k = 1` optimum it found of its own
accord, re-priced at `K = 2`, still attained the `k = 2` optimum. The census's
non-switch classification is reproduced in full by a search that shares none of
the production planner's ordering, termination or tie-break logic.

**It also found no ambiguity to resolve.** The co-optimal count being 0 is worth
stating, because it was the one outcome that would have made route-level
agreement a weaker form of evidence than cost-level agreement: on this
population the two implementations did not merely agree on cost while picking
different witnesses, they returned type-identical routes throughout.

**Execution, stated plainly because it was not one clean run.** The pass ran in
two stages. The first was single-process and was killed by a session teardown
after **178,333** pairs (≈ 8,700 s, 0 disagreements), leaving a truncated gzip
tail but no unparsable row. The remaining **247,967** pairs were completed by
`tools/validate_non_switch_resume.py` on 12 worker processes in **783.9 s**.
Neither total is a clean timing measurement, and no performance claim is made
from them.

Two things were done to keep the restart from weakening the result:

- The reference search was **imported unchanged** rather than edited, so
  `validate_non_switch_reference.py` keeps the sha256
  `1e063c4b…` under which the first 178,333 rows were produced.
- The resume driver's per-pair comparison was checked against the first run's
  own output on **720 overlapping pairs over 30 configurations**: optimal costs,
  `B`, `R`, route classification and problem list, **0 mismatches**. That is the
  guard against the two drivers having silently diverged, and it is why the two
  shards can be counted as one population.

Parallelism changes no result here: each pair is an independent solve over its
own in-memory graph, work is submitted in deterministic chunk order, and no
worker shares state.

### 6.3 Pass B — interior penalty values and computed-factor coverage

`results/conference_2026/non_switch_validation/validation_summary_interior.json`.

| | |
|---|---|
| pairs checked | **279** |
| cells represented | **99** of 192 nominal |
| penalty values per pair | **5** (`k = 1, 1.25, 1.5, 1.75, 2`) |
| reference search solves | **1,395** |
| pairs where the `k = 1` route stayed optimal at every `k` | **279 / 279** |
| `k = 2` optimum vs stored `kK_cost` | **279 / 279** agree |
| **disagreements** | **0** |
| runtime | 2,638.6 s (overlapped with pass A, so not a clean timing) |

Coverage achieved:

| factor | levels covered |
|---|---|
| principals | **24 / 24** (6 to 15 pairs each) |
| stratum | within **127**, across **152** |
| perturbed edge on the reference route | **on 135**, off **144** |
| certificate condition | `R(P*) = 0` **175**, `R(P*) > 0` **104** |

The 93 nominal cells not represented are a mix of cells that are empty in the
population and cells the 100,000-pair scan bound did not reach; the run does not
distinguish them, and pass A covers both either way. Both certificate conditions
the brief names are present in quantity, and the `R(P*) > 0` half — the only half
where the endpoint theorem does any work — carries 104 pairs × 3 interior points
= 312 interior solves.

### 6.4 Counterexamples

**None.** No pair in any pass produced a result inconsistent with its stored
census classification, so there is no counterexample to report, and none is
manufactured. The only defect this work found is in the validator itself (§5.4),
not in the census.

---

## 7. Limitations of this validation

Stated at the same level of care as the result.

1. **The objective and the data are shared by construction.** This validates the
   *search and classification*, not the cost model, the weight table, the category
   taxonomy, the traversal set, or the collection. A systematic error in
   `history_cost_fn` or in `category_of` would be reproduced identically by both
   implementations and would pass every check here. The weights remain proposed
   detection costs, not measured detection probabilities.
2. **Route identity is validated more weakly than cost.** Cost agreement is
   tie-break-robust; route-sequence agreement is not, because co-optimal routes
   can exist and two implementations may legitimately return different ones. The
   audit handles this by classifying such a case as a co-optimal difference rather
   than a disagreement — which is the honest treatment, but it means route
   identity is corroborated, not proved, pair by pair. What *is* established per
   pair is the registered outcome: no genuine switch.
3. **Non-switch is a `k ≤ 2` statement.** §2.4: 6 of these pairs switch at
   `k = 3` and 10 at `k = 5`. The validation covers `[1, 2]`.
4. **Interior penalty values are sampled, not exhaustive.** Pass A solves the two
   endpoints on everything; interior points are solved on 279 pairs here and on
   the census's own 15-point grid over 2,084 graded pairs. Exhaustive interior
   coverage was not attempted and is not needed if the endpoint theorem holds —
   but that conditional is the point, so it is written down rather than relied on
   silently.
5. **One collection, single-edge perturbations.** Unchanged from the census's own
   B15. Nothing here speaks to another directory or to multi-edge perturbations.
6. **The reference reuses `category_representatives`** from the production module
   to synthesise the history tuple the cost function reads. That is objective
   plumbing rather than search logic, but it is shared code and is named here
   rather than glossed.
7. **Pass B's cell coverage is partial** (99 of 192), and the run does not
   separate empty cells from unreached ones.
8. **The on/off-route tally for pass A is partial, though its coverage is not.**
   The first stage did not record each pair's edge-on-route status, so the tally
   in `validation_summary_exhaustive.json` (**on 1,526**, off 246,441) covers the
   247,967 resumed pairs only. The population figure, **2,368 on-route
   non-switch pairs**, is the census's own derivation (§2.3). Coverage of the
   factor is complete regardless, because pass A is exhaustive — it is the
   counter that is partial, not the checking.
9. **Pass A was not one clean run**, and its two stages used different process
   counts. §6.2 gives the overlap check that justifies treating the two shards
   as one population; without that check the restart would have been a real
   weakness rather than a bookkeeping note.
10. **A different interpreter, which cuts both ways.** The census ran on CPython
   3.12.10; this validation ran on 3.13.11, same machine and platform. Agreement
   across interpreter versions is mild extra evidence; it also means the two runs
   are not byte-for-byte comparable environments, and no claim is made that they
   are.

---

## 8. Implications for C3, and for r2

### 8.1 What C3 claimed before

> **0** false-invariant certifications in 426,384 pairs; **0** unsound cases on a
> 15-point grid over 2,084 graded pairs; **0** disagreements with a structurally
> different FIFO label-correcting Pareto reference search **on all 84 switches**.

r2's limitation 11 identified the weakness precisely: the independent check sat
where disagreement was least likely. The certificate's substantive claim is about
the pairs it *certifies invariant* — the 426,300 — and those were exactly the ones
no independent search had re-solved.

### 8.2 What it can claim now

With the non-switch population now covered, the certificate's evidence reads:

| check | denominator | result |
|---|---|---|
| false-invariant certifications | 426,384 pairs | **0** |
| grid-unsound cases, 15-point interior grid | 2,084 graded pairs | **0** |
| independent-search disagreements, **switches** | 84 | **0** |
| **independent-search disagreements, non-switches** | **426,300** | **0** *(new)* |
| **interior-penalty disagreements, non-switches** | 279 pairs × 3 interior points | **0** *(new)* |
| **certificate arithmetic, re-derived search-free** | 426,300 | **0 failures** *(new)* |

The last three lines are what this document adds. Their significance is not the
extra zeros; it is **where** they are. The earlier 0/84 established agreement on
the pairs where the two searches were most likely to agree in the uninteresting
direction — a switch is a large, structural difference that any correct search
finds. The certificate's actual claim is the negative one: *these 426,300 pairs
do not switch.* That claim had never been checked by a second implementation, and
a false negative in the production search — a missed cheaper route at `k = 2` —
would have shown up as a spurious certification and nowhere else.

**What C3 may now say, stated so it does not overreach.** The certificate's
soundness on this collection is verified against an independent search on the
entire population it certifies, not only on the exceptions. **It remains a claim
about this cost model on this one collection.** Nothing here makes the weights
calibrated, the taxonomy validated, or the result general across directories; and
§7.1 is explicit that a shared error in the objective would pass every check in
this table.

### 8.3 Effect on r2's claims

**No r2 claim is contradicted and none needs weakening.** Every number r2 reports
about the census is reproduced here where this audit touches it. The changes are
additions, and r2 is not edited by this work:

| r2 location | status after this validation |
|---|---|
| §2, C3's evidence list | **strengthenable**: a fourth line can be added for the non-switch population |
| §12, limitation 11 ("the independent reference check is partial") | **addressable** — r2 called it "a cheap open check rather than a new experiment", which is what it turned out to be |
| §9/§10 rates, intervals, mechanism, H-B1…H-B4 verdicts | **unchanged**; this work re-estimates nothing |
| §8.1 graph-view and concentration figures | **untouched** |

Any such edit belongs to a future r3. Per the brief, **r2 was not overwritten**,
and no historical record was edited to agree with this document.

---

## 9. Final classification

### INDEPENDENT VALIDATION PASSED

Exhaustive, not sampled. The decision rule is the preregistration's own B11 halt
condition, which did not fire.

| | |
|---|---|
| non-switch pairs in the population | **426,300** |
| pairs checked by an independent search (pass A) | **426,300 — all of them** |
| pairs checked at interior penalty values (pass B) | **279** |
| pairs checked by search-free arithmetic (pass C) | **426,300** |
| independent search solves performed | **852,600** (pass A) **+ 1,395** (pass B) |
| **disagreements, all passes** | **0** |
| positive control on known switches | **84 / 84 detected** |

---

## 10. Reproducibility

| item | value |
|---|---|
| validation script (pass A, and the reference itself) | `tools/validate_non_switch_reference.py` |
| sha256 | `1e063c4b6554463e677710e455423bde1d13dba3be4fe2437302eb7142dd098b` |
| validation driver (pass B) | `tools/validate_non_switch_interior.py` |
| sha256 | `b3cba248b14d062d8f1ef1d945b0af7a5ed02ad12f2e9f5fb045a82bc541a157` |
| resume/parallel driver (pass A, stage 2) | `tools/validate_non_switch_resume.py` |
| sha256 | `94954be4afe74773f03ee19dceac9ec146fab21309ed81dae7ae198f81fc042e` |
| tests | `tests/test_non_switch_reference.py`, 16 passing |
| commands | `python tools/validate_non_switch_reference.py --mode exhaustive`<br>`python tools/validate_non_switch_resume.py --repair`<br>`python tools/validate_non_switch_resume.py --verify-overlap 30`<br>`python tools/validate_non_switch_resume.py --workers 12 --chunk 8`<br>`python tools/validate_non_switch_interior.py --per-cell 3` |
| selection seed (pass B only) | **20261129** |
| raw output | `.../validation_rows_exhaustive_part1.jsonl.gz` (178,333 rows, sha256 `e37d05b7…`)<br>`.../validation_rows_exhaustive_part2.jsonl.gz` (247,967 rows, sha256 `aee4d407…`)<br>`.../validation_rows_interior.jsonl.gz` (279 rows, sha256 `32070ea3…`) |
| summaries | `.../validation_summary_exhaustive.json` (sha256 `a36a1192…`)<br>`.../validation_summary_interior.json` (sha256 `c6f2b5b8…`) |
| row-set integrity | the two exhaustive shards hold **426,300 distinct `(config_id, entry)` keys** and **0** rows carrying a problem |
| environment | CPython 3.13.11, Windows-11-10.0.26200-SP0, AMD64 |
| runtime | pass A ≈ 8,700 s single-process (178,333 pairs) **+** 783.9 s on 12 workers (247,967 pairs); pass B 2,638.6 s; pass C ≈ 40 s |

### Inputs, by digest — all verified unchanged after the run

| artifact | sha256 |
|---|---|
| `data/goad_graph.json` | `3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2` |
| `docs/conference_2026/03_BOUNDARY_PREREGISTRATION.md` | `d6b78678bd25a11a91c6458b8222a12d19b63d27ac714565dac8ff46a94d72c9` |
| `results/conference_2026/census_pairs.csv.gz` | `81bea09b577d8ed1dd4ef8088b085ea8976502edc407490d571d8f112d3bdd10` |
| `results/conference_2026/census_summary.json` | `06817de0c8c0475491b7e71be1cba7eee51128a5a738445d823d05160e5efedb` |
| `results/conference_2026/census_switches.json` | `6baedfd9a04ca5b47201512b51d986f13e0ee13f112a9fef1b4d4aa2dc2eef35` |
| `results/conference_2026/census_raw.jsonl` | `c555be62bf798e3df53613d8b69524a2c2307621f62600a3dc40e286287cd35a` |

### Scope held

| constraint | status |
|---|---|
| modify the frozen graph | **No** |
| modify the preregistration | **No** |
| modify census output | **No** — all four digests above re-verified after the run |
| modify historical artifacts or H5/H6 | **No** |
| overwrite r2 or any earlier manuscript version | **No** |
| start a new perturbation experiment | **No** — every configuration is a stored census configuration |
| rerun the census | **No** |
| redefine switch or non-switch | **No** — §1 quotes the frozen definitions |
| commit or push | **No** |

Files added: `tools/validate_non_switch_reference.py`,
`tools/validate_non_switch_interior.py`, `tools/validate_non_switch_resume.py`,
`tests/test_non_switch_reference.py`,
`results/conference_2026/non_switch_validation/`, and this document.
`tests/test_inventory.json` was regenerated with `tools/snapshot_tests.py` and the
diff read as a report, per the project's gate procedure: **348 → 352 test
functions, 4 added, none removed** (16 collected with parametrisation). Suite:
**469 collected, 2 skipped**.

One file of this validation's **own** output was removed: the stage-1 shard
`validation_rows_exhaustive.jsonl.gz`, whose gzip tail was truncated by the
teardown. Its 178,333 rows are preserved byte-for-byte as JSON in
`validation_rows_exhaustive_part1.jsonl.gz`, written by
`validate_non_switch_resume.py --repair`. No census or historical artifact was
touched.
