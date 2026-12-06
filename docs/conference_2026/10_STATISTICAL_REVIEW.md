# 10 — Statistical and Methodological Review

**Date:** 2026-11-29
**Posture:** nothing here is taken on trust. Every p-value, interval and effect size
was recomputed from `results/conference_2026/census_pairs.csv.gz` (426,384 rows),
independently of `census_summary.json`. Where a registered procedure is sound I say
so; where it is weak I recommend a **more defensible presentation**, not a stronger
test.

**Headline:** the registered analysis is **arithmetically correct and reproduces
exactly**, but it has one substantive weakness — the registered cluster bootstrap
resamples **one margin of a crossed design**, and so understates uncertainty by
roughly a factor of two in interval width. The primary hypothesis is **not
supported**, and its two registered summaries disagree in sign for a reason I can
now explain quantitatively.

---

## 1. What the design actually is

### 1.1 It is a balanced, fully crossed census — not a sample

| Property | Finding |
|---|---|
| Structure | **Fully crossed**: 658 cone edges × 24 principals, with 27 alternative types per edge |
| Cells | **15,792** (edge × principal), each with **exactly 27** pairs |
| Edge clusters | **658**, each with **exactly 648** pairs |
| Principal clusters | **24**, each with **exactly 17,766** pairs |
| Balance | **Perfectly balanced** at both margins — verified: the set of cell sizes has cardinality 1 |
| Coverage | **Exhaustive** over the defined single-edge retype space; 0 infeasible, 0 excluded |

**This corrects a premise worth correcting.** It has been suggested that "edge-level
clusters may have unequal numbers of retypes". They do not: the design is exactly
balanced at the edge level. What *is* unequal is the **within/across split inside
each edge** — 192–216 within-modal pairs against 432–456 across-modal — and that
asymmetry is the whole story of §3.

### 1.2 The dependence structure, honestly described

There is **one graph**. 426,384 is not a sample size in any inferential sense. The
dependence runs in at least four ways:

1. **Shared perturbation.** Each configuration is evaluated against all 24
   principals, so 24 outcomes share one graph modification.
2. **Shared principal.** Each principal appears in 17,766 configurations, so its
   outcomes share one source node, one baseline route, and one `R(P*)`.
3. **Shared substrate.** All 17,766 perturbed graphs differ from one frozen graph by
   **one edge**. They are 17,766 near-copies of a single object, not 17,766 draws.
4. **Outcome concentration.** The 84 switches are not spread: they sit in **24 of
   658 edges** and **5 of 24 principals**. One edge carries **18 (21.4 %)**, the top
   three carry **38 (45.2 %)**, and `SQL_SVC@NORTH` alone carries **46 (54.8 %)**.

Consequence: any interval must be read as "how much would this number move if this
graph contained a different set of edges and principals", never as "how much would
it move across organisations". The preregistration says exactly this (§B9, *"What a
p-value here does and does not mean"*) and deserves credit for saying it before the
data existed. The manuscript must carry that sentence forward, not bury it.

### 1.3 Three quantities that must never be conflated

| | What it is | Status here |
|---|---|---|
| **Descriptive census result** | 84 / 426,384 over `k ∈ (1,2]` | **Exact. No uncertainty at all.** It is a complete enumeration of a finite space. |
| **Resampling uncertainty** | How the rate moves under re-draws of this graph's edges / principals | Estimated, §2. Legitimate as a *robustness* statement. |
| **Generalisation** | What happens on another organisation's directory | **Not estimated and not estimable from this data.** |

The paper's error mode is letting (2) read as (3). Recommended phrasing is in §6.

---

## 2. Is the reported 95 % interval justified?

### 2.1 Reproduction

The registered procedure — cluster bootstrap with the **perturbed edge** as cluster,
10,000 resamples, seed 20261129 — reproduces exactly:

| Interval | 95 % CI | Width |
|---|---|---|
| **Registered: edge clusters (658)** | **[8.443 × 10⁻⁵, 3.377 × 10⁻⁴]** = [0.00844 %, 0.03377 %] | 2.533 × 10⁻⁴ |
| Wilson, ignoring clustering | [1.591 × 10⁻⁴, 2.439 × 10⁻⁴] | 8.473 × 10⁻⁵ |

The cluster interval is **2.99× wider** than Wilson, an implied design effect of
**≈ 8.9** in variance. So the registered bootstrap is doing real work, and the
preregistration is right to label Wilson as the interval that "understates
uncertainty". **That much is sound.**

### 2.2 The weakness: one margin of a two-margin design

Clustering on the edge handles dependence (1) above. It does **not** handle (2) —
dependence through the principal — and 54.8 % of the outcome sits in one principal.
Resampling edges while holding all 24 principals fixed treats the principal margin
as a fixed population. It is not: a different directory has different principals.

Post-hoc robustness analysis, same seed, same point estimate **84 / 426,384 =
1.970 × 10⁻⁴**:

| Resampling scheme | 95 % CI | Width | vs registered |
|---|---|---|---|
| **Edge clusters (registered), R = 10,000** | [8.443 × 10⁻⁵, 3.377 × 10⁻⁴] | 2.533 × 10⁻⁴ | — |
| Principal clusters (24), R = 10,000 | [3.752 × 10⁻⁵, 4.503 × 10⁻⁴] | 4.128 × 10⁻⁴ | **+63 %** |
| **Crossed — edges and principals both resampled, R = 400** | **[4.69 × 10⁻⁶, 5.253 × 10⁻⁴]** | 5.207 × 10⁻⁴ | **+106 %** |

The crossed interval is **about twice as wide**, and its lower bound (≈ 0.0005 %)
sits two orders of magnitude below the point estimate. *(R = 400 for the crossed
scheme because each resample re-aggregates 15,792 cells; Monte Carlo error on the
endpoints is correspondingly larger, so it is reported as an order-of-magnitude
robustness check, not a replacement interval.)*

### 2.3 Verdict and recommendation

**The registered interval is correctly computed and correctly labelled, but it is
the narrowest of three defensible choices, and the paper should not lead with it
alone.**

> **Recommended presentation.** Report the census rate as an **exact count**:
> *84 of 426,384 (configuration, principal) pairs, 0.0197 %, over `k ∈ (1, 2]`.*
> Then: *"Resampling the 658 perturbed edges gives a 95 % interval of [0.0084 %,
> 0.0338 %]; resampling both the edges and the 24 principals of this crossed design
> roughly doubles that width, to approximately [0.0005 %, 0.0525 %]. Both describe
> robustness to this graph's composition, not variation across organisations."*

This is strictly more defensible than the registered interval alone and costs the
paper nothing: **every scheme puts the rate below 0.06 %**, which is the claim.

**Do not** retrofit the crossed bootstrap into the preregistration. It is a
post-hoc robustness analysis and is labelled as one here and in the deviations
appendix.

---

## 3. H-B2 — the single primary test

### 3.1 Recomputation, exactly as registered

Registered statistic (§B9 item 2): for each cone edge `e`, within-modal rate `w_e`
and across-modal rate `a_e` over that edge's configurations with all principals
pooled; statistic `mean_e(w_e − a_e)` over the 658 edges; exact two-sided sign test
on edges with `w_e ≠ a_e`; paired cluster bootstrap, 10,000 resamples, seed
20261129.

| Quantity | Registered summary | My recomputation | Agree |
|---|---|---|---|
| Edges compared | 658 | **658** | ✅ |
| Mean paired difference | 9.956740254892551 × 10⁻⁵ | **9.956740254892551 × 10⁻⁵** | ✅ exact |
| Cluster bootstrap 95 % CI | [−2.8144 × 10⁻⁵, 2.6380 × 10⁻⁴] | **[−2.8144 × 10⁻⁵, 2.6380 × 10⁻⁴]** | ✅ exact |
| Exact two-sided sign test | p = 0.06391465663909913 | **p = 0.06391465663909912**, n = 24, k = 7 | ✅ (last-digit float) |
| Edges within > across | 7 | **7** | ✅ |
| Edges across > within | 17 | **17** | ✅ |
| Edges equal | 634 | **634** | ✅ |

**The test was correctly specified and correctly implemented as preregistered.** The
unit genuinely is the edge, and the comparison genuinely is paired within edge.

### 3.2 Why the two registered summaries disagree in sign

The mean paired difference is **positive** (favours within-modal); the sign test
counts **17 edges against 7** (favours across-modal). Both are computed from the
same 658 numbers. The cause is a **magnitude/count divergence driven by the
within/across denominator asymmetry inside each edge**:

| | per edge | one switch moves the rate by |
|---|---|---|
| within-modal configurations | 192 – 216 (median 192) | ≈ **+1/192 = +0.00521** |
| across-modal configurations | 432 – 456 (median 456) | ≈ **−1/456 = −0.00219** |

Measured: mean of the 7 positive differences **+0.015642**; mean of the 17 negative
differences **−0.002587**. A within-modal switch is worth ~2.4× more in the
*statistic* than an across-modal switch, so 37 within switches concentrated on few
edges outweigh 47 across switches spread over more edges.

**This is not bias.** Under H-B0 both `w_e` and `a_e` are unbiased for their
stratum's rate, so `mean_e(w_e − a_e)` is unbiased for the risk difference whatever
the denominators. What the asymmetry does is make the **variance** of `w_e` ~2.4×
that of `a_e` and make the mean magnitude-driven while the sign test is
count-driven. With an effect this small and this concentrated, the two legitimately
diverge. The registered statistic answers *"is the within-modal rate higher?"*; the
sign test answers *"on more edges, which stratum is higher?"*. They are different
questions and the preregistration registered both.

### 3.3 Effect size — the summary the paper should lead with

A pooled risk difference is more informative than either registered summary and is
in the spirit of §B9 item 4:

| Quantity | Value |
|---|---|
| Within-modal | **37 / 128,784 = 2.873 × 10⁻⁴** |
| Across-modal | **47 / 297,600 = 1.579 × 10⁻⁴** |
| **Risk difference (within − across)** | **+1.294 × 10⁻⁴** |
| **Risk ratio** | **1.819** |
| Edge-cluster bootstrap 95 % CI (10,000, seed 20261129) | **[−1.98 × 10⁻⁵, +3.22 × 10⁻⁴]** |
| Fraction of resamples ≤ 0 | **0.0524** |

The risk difference agrees in **sign and rough magnitude** with the registered mean
paired difference, and its interval **includes zero** — consistent with the sign
test's p = 0.064. So all three summaries agree on the substantive answer even while
two disagree on which direction the point estimate leans.

### 3.4 Verdict

> **H-B2 is NOT SUPPORTED.** The registered primary test does not reach
> significance (exact two-sided sign test p = 0.064, n = 24 discordant edges), and
> the registered interval for the mean paired difference includes zero. The pooled
> risk difference is +1.29 × 10⁻⁴ (risk ratio 1.82) with a 95 % interval of
> [−2.0 × 10⁻⁵, +3.2 × 10⁻⁴], also including zero.
>
> **The stratum comparison is therefore inconclusive**, and **no mechanism claim
> rests on it.** The mechanism claim rests on H-B3 (§4), which measures `ΔR`
> directly rather than through a stratum proxy.

**This must not be turned into a positive result.** p = 0.064 is not "marginally
significant", 17-vs-7 is not "a trend toward across-modal", and a risk ratio of 1.8
on 84 events in 24 edges is not an effect this design can resolve. §B14 of the
preregistration has **no branch** for the outcome actually observed (aggregate rates
leaning within, edge counts leaning across, test non-significant); the conservative
reading is applied and that gap in B14 is recorded as a deviation.

**Design lesson for a replication**, recorded so the next study does better:
equalise the retype universe across strata (9 within-modal vs 19 across-modal types
produced the 192-vs-456 asymmetry), or register a count-based statistic from the
outset so the primary summary and the primary test cannot diverge.

---

## 4. H-B3 — the mechanism hypothesis

### 4.1 What was registered, and what happened

Registered: *"Every genuine switch has `ΔR < 0`, and its crossover
`k* = 1 − ΔB/ΔR` lies inside `(1, K]`."*

| Component | Result |
|---|---|
| `ΔR < 0` | **84 / 84** ✅ |
| `ΔB ≥ 0` (not registered; descriptive) | **84 / 84** |
| `k* ∈ (1, 2]` — **literal** registered interval | **83 / 84** ❌ |
| `k* ∈ [1, 2]` — substantive reading | **84 / 84** |

The single exception is one `SQL_SVC@NORTH` switch with `ΔB = 0.0`, `ΔR = −4.0`, so
`k* = 1 − 0/(−4) = 1.0` exactly. Verified directly from the raw data
(`k_star == 1.0` appears exactly once among the 84).

### 4.2 The three readings, kept apart

1. **The literal preregistered hypothesis fails, 83 / 84.** `k* = 1.0` is not in the
   open-below interval `(1, 2]`. Reported as a failure, because it is one.
2. **The substantive mechanism holds, 84 / 84.** `ΔB = 0` with `ΔR < 0` means the
   alternative route has the *same* base cost and *less* repeat mass, so it is at
   least as good at `k = 1` and strictly better for every `k > 1`. The route wins on
   **more** of the interval than the hypothesis anticipated — the hypothesis's
   phrasing excluded its own strongest case.
3. **The theoretical reading.** `k* = 1` is the degenerate boundary of
   `ΔC(k) = ΔB + (k−1)ΔR`: when `ΔB = 0` the two routes tie at `k = 1` and separate
   immediately after. The deterministic insertion-counter tie-break keeps the
   incumbent at exactly `k = 1`, which is why the pair registers as a switch at
   `k = 2` and not at `k = 1`. This is a tie-breaking artefact at a measure-zero
   point, not a substantive exception.

**The preregistration is not edited.** H-B3's text stands; the result is reported as
*literal 83/84, substantive 84/84*, with the reason.

---

## 5. Effect sizes and denominators for every major result

Per §4.4 of the brief: numerator, denominator, rate, uncertainty, outcome
definition, interval.

| Result | Num / den | Rate | Uncertainty | Outcome definition | `k` interval |
|---|---|---|---|---|---|
| History-aware route switch, pair-level | **84 / 426,384** | 0.0197 % | edge-cluster [0.0084 %, 0.0338 %]; crossed ≈ [0.0005 %, 0.0525 %] | `K`-optimal route ≠ `k=1`-optimal route **and** strictly cheaper than carrying the static optimum forward | **(1, 2]** |
| …configuration-level | **76 / 17,766** | 0.428 % | — (derived) | ≥ 1 of 24 principals switches | (1, 2] |
| …edge-level | **24 / 658** | 3.65 % | — | ≥ 1 switch on that edge | (1, 2] |
| …principal-level | **5 / 24** | 20.8 % | — | ≥ 1 switch for that principal | (1, 2] |
| Ties | **0 / 426,384** | 0 % | Wilson [0, 9.0 × 10⁻⁶] | route changed, cost identical | (1, 2] |
| Static optimum moved by perturbation | **2,637 / 426,384** | 0.6185 % | edge-cluster [0.4271 %, 0.8464 %] | perturbed `k=1` route ≠ unperturbed baseline route | `k = 1` |
| Within-modal switch | **37 / 128,784** | 0.0287 % | Wilson [0.0208 %, 0.0396 %] | as above | (1, 2] |
| Across-modal switch | **47 / 297,600** | 0.0158 % | Wilson [0.0119 %, 0.0210 %] | as above | (1, 2] |
| `R(P*₁) = 0` stratum | **0 / 301,518** | 0 % | **none needed — theorem** ([11](11_SCREENING_CRITERION_REVIEW.md)) | as above | all `k ≥ 1` |
| `R(P*₁) > 0` stratum | **84 / 124,866** | 0.0673 % | — | as above | (1, 2] |
| Off perturbed static optimum | **0 / 423,932** | 0 % | empirical, not proved | as above | (1, 2] |
| Off **registered baseline** route | **20 / 424,440** | 0.0047 % | empirical | as above | (1, 2] |
| False-invariant certifications | **0 / 426,384** | 0 % | — | certificate says invariant, exact search disagrees | [1, 2] |
| Grid-unsound | **0 / 2,084** | 0 % | — | 15-point grid finds a cheaper route than certified | [1, 2] |
| Reference disagreements | **0 / 84** | 0 % | — | independent FIFO Pareto search differs | [1, 2] |

**Switch counts at other K** (same definition, same denominator): 31 (K=1.2),
58 (1.5), 84 (2.0), 90 (3.0), 94 (5.0); switch **sets strictly nested**, 0 violations.

### 5.1 The 31× comparison — basis check

**Confirmed: the two counts do not share a comparison basis.** 2,637 is a
*cross-graph* contrast at fixed `k = 1`; 84 is a *cross-`k`* contrast on the fixed
perturbed graph. Both use the same 426,384 pairs, the same endpoints and the same
`max_hops`, so the **denominator and endpoint settings match**; what differs is what
is being held constant.

The claim is still true and worth making, but the paper must state the two
definitions in the sentence that reports the ratio. The matched companion, from the
cross-tabulation in [09](09_MANUSCRIPT_EVIDENCE_AUDIT.md) §3.4:

- **All 84 switches occur among the 2,637 pairs whose static optimum had already
  moved.** 0 of 423,747 pairs with an unmoved static optimum switch.
- The perturbation moves the history-aware optimum in **2,553 – 2,637** pairs,
  against **2,637** for the static optimum: under a matched contrast the two
  planners are **equally perturbation-sensitive to within 3.2 %**.

Recommended sentence: *"The same perturbations re-selected the static optimum 2,637
times and the history-aware optimum a comparable 2,553–2,637 times; the repeat
penalty changed which route was chosen in only 84 of those, a ratio of 31:1 between
the two contrasts."*

---

## 6. Recommended language

| Instead of | Write |
|---|---|
| "The switch rate is 0.0197 % (95 % CI 0.0084 %–0.0338 %)." | "84 of 426,384 pairs switched (0.0197 %) over `k ∈ (1,2]`. Resampling this graph's 658 edges gives [0.0084 %, 0.0338 %]; resampling edges and principals together roughly doubles the width. These describe robustness to this graph's composition, not variation across organisations." |
| "History-dependent planning rarely changes routes." | "On this collection, over `k ≤ 5`, history-dependent planning changed the optimal route in at most 94 of 426,384 single-edge perturbation cases." |
| "Within-modal perturbations switch more often (p = 0.064)." | "The stratum comparison is inconclusive: risk difference +1.29 × 10⁻⁴ (95 % CI including zero), registered sign test p = 0.064. H-B2 is not supported." |
| "Static routes change 31× more often." | the matched sentence in §5.1 |
| "No false-invariant certificates." | "0 false-invariant certifications in 426,384 pairs, and 0 disagreements with an independent Pareto reference search on all 84 switches — on this graph and this interval." |

---

## 7. Analytical deviations

Recorded, not retrofitted. The preregistration stands as written.

| # | Deviation | Effect |
|---|---|---|
| **D1** | §B9 item 8 registers the exploratory screen as *"whether the perturbed edge lies on the entry's **baseline** route"*; the implementation used the **perturbed graph's** `k=1` optimum. | **Material.** Registered definition: 64/84 on-route, **20 off-route switches**. Implemented: 84/84, 0 off-route. Both reported; see [11](11_SCREENING_CRITERION_REVIEW.md). |
| **D2** | §B14 provides no interpretation branch for the observed H-B2 outcome. | Conservative reading applied: inconclusive, no mechanism claim drawn. |
| **D3** | A crossed (edge × principal) bootstrap was added post-hoc. | Robustness only. Registered edge-cluster interval remains the registered one. |
| **D4** | A pooled risk difference was added as the lead effect size. | Within §B9 item 4's scope ("Effect size: risk difference (within − across) with its CI"); not a new test. |
| **D5** | H-B3 reported as literal 83/84 and substantive 84/84. | The hypothesis text is unchanged. |

## 8. No further experiments required

The 1.99-hour census is **not** re-run, and no new perturbations are added. Everything
in this review came from the stored raw pairs plus two cheap recomputations: the
24-principal baseline table (24 × 2 exact searches, seconds) and a 5-row
counterexample graph ([11](11_SCREENING_CRITERION_REVIEW.md)). The one gap the data
cannot close — the exact matched contrast of §5.1 — is **bounded** rather than
re-measured, because closing it would require storing per-pair route strings and
re-running the census to get them. Not worth 2 hours for a number already known to
±3.2 %.
