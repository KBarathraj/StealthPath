# 04 — Boundary experiment: results

**Date:** 2026-11-29
**Experiments reported:** E2a (sample, 240 perturbations, 3 entries) and
**E2b (exhaustive census, 17,766 perturbations, 24 entries)**.
**Base graph:** `data/goad_graph.json`, sha256
`3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2` — unmodified.
**Protocols:** E2a `docs/execution_2026-11/04_BOUNDARY_EXPERIMENT_PREREGISTRATION.md`
(sha256 `32488aab…`); E2b `docs/conference_2026/03_BOUNDARY_PREREGISTRATION.md`
(sha256 `d6b78678bd25a11a91c6458b8222a12d19b63d27ac714565dac8ff46a94d72c9`).
**Both protocol hashes were re-computed at runtime and matched** — recorded in
each run's summary as `protocol_matches_frozen: true`.

**Nothing in either preregistration was edited after execution.** Where a result
contradicts a registered hypothesis it is reported as contradicting it, in §4.3
and §4.4. Where the registered interpretation rules did not anticipate the
outcome that occurred, that is said in §4.4 rather than resolved by choosing the
nearest convenient branch.

---

## 1. What was run

| | E2a (prior session, replicated here) | **E2b (this session)** |
|---|---|---|
| design | random sample, stratified | **exhaustive census** |
| perturbed edge set | 152-edge cone (3 entries) | **658-edge cone (24 entries)** |
| configurations | 240 | **17,766** |
| entries | 3 (documented routes) | **24 (all route-bearing Users)** |
| experimental unit | perturbation (any-entry switch) | **(configuration, entry) pair** |
| pairs | 720 | **426,384** |
| stratum assignment | one stratum per perturbation | **every edge in both strata (paired)** |
| primary test | permutation, unpaired | **exact sign test + cluster bootstrap, paired within edge** |
| seed role | sampling + permutation | **resampling only** (design is deterministic) |
| wall time | 6.9 s | **7,168 s (1.99 h), 395.97 ms/configuration** |

E2b is **not** a re-run of E2a with more draws. It changes the design in three
ways that each remove a specific weakness: the frame is complete rather than
sampled, the entry set is derived by reachability rather than being the three
routes the project had already written about, and the stratum comparison is
paired within the perturbed edge rather than comparing two disjoint samples.

**E2a was reproduced byte-identically before E2b was designed.** Re-running
`tools/boundary_experiment.py` against a redirected output directory produced
`boundary_summary.json` and `boundary_raw.jsonl` identical to the stored
artifacts (`0757ac42…`, `642d6cc9…`). E2a's stored numbers are therefore used
below as reproduced, not as reported.

### 1.1 Frame, and why it is complete

- View `with_gpo_expansion()`; allowed set `DEFAULT_TRAVERSAL_SET |
  GPO_EXPANSION_EDGES`; 8 tier-0 targets; `max_hops = 20`.
- **Entries: 24.** Every `kind == "User"` node, not itself a target, with a route
  to a target at `k = 1`. Derived by reachability; the script asserts the count.
- **Cone: 658 edges.** Edges whose `rel_type ∈ DEFAULT_TRAVERSAL_SET`, whose
  source is reachable from the entry set, and whose target reaches some target.
  An edge outside the cone cannot lie on any entry→tier-0 walk, so retyping it
  cannot change any entry's optimal route. **No route-change event is lost.**
- **Retype universe: 27 per edge** (the 28 costable types minus the edge's own),
  giving 658 × 27 = **17,766** configurations and 17,766 × 24 = **426,384** pairs.
- **Infeasible pairs: 0.** Every pair had a route at both `k = 1` and `k = 2`.

---

## 2. Baseline: the unperturbed graph

Recomputed here from the frozen graph, not quoted from prior documents.

| entry | hops | C(1) = B | R | route changes between k = 1 and k = 2 |
|---|---|---|---|---|
| TYWIN.LANNISTER@SEVENKINGDOMS | 9 | 39.50 | 25.0 | no |
| JAIME.LANNISTER@SEVENKINGDOMS | 8 | 35.50 | 25.0 | no |
| JOFFREY.BARATHEON@SEVENKINGDOMS | 7 | 31.50 | 21.0 | no |
| TYRON.LANNISTER@SEVENKINGDOMS | 6 | 27.50 | 16.5 | no |
| MAESTER.PYCELLE@SEVENKINGDOMS | 6 | 23.10 | 12.0 | no |
| PETYER.BAELISH@SEVENKINGDOMS | 6 | 23.10 | 12.0 | no |
| DROGON@ESSOS | 3 | 0.30 | 0.2 | no |
| SQL_SVC@NORTH | 4 | 15.10 | 0.0 | no |
| STANNIS.BARATHEON@SEVENKINGDOMS | 2 | 10.50 | 0.0 | no |
| LORD.VARYS@SEVENKINGDOMS | 1 | 4.00 | 0.0 | no |
| RENLY.BARATHEON@SEVENKINGDOMS | 3 | 4.20 | 0.0 | no |
| CATELYN.STARK, ROBB.STARK, SAMWELL.TARLY @NORTH; VAGRANT@{ESSOS, NORTH, SEVENKINGDOMS} | 2 | 4.10 | 0.0 | no |
| ADMINISTRATOR@{ESSOS, NORTH, SEVENKINGDOMS}; CERSEI, ROBERT @SEVENKINGDOMS; DAENERYS@ESSOS; EDDARD@NORTH | 1 | 0.10 | 0.0 | no |

**0 of 24 entries change route between `k = 1` and `k = 2` on the unperturbed
graph**, and **7 of 24 carry non-zero repeat mass**. The three previously
documented routes reproduce exactly: 4.10/2 hops, 15.10/4 hops, 44.50/9 hops at
`k = 1.2`, with B/R of 4.10/0, 15.10/0 and 39.50/25.

So the question E2b asks is well posed: on this graph, history-aware routing
changes nothing at the operating point, and the experiment measures **how far the
graph has to be moved before it does**.

---

## 3. E2b primary results

### 3.1 Route change over k ∈ [1, 2]

| outcome | numerator / denominator | rate | cluster bootstrap 95 % | Wilson 95 % (ignores clustering) |
|---|---|---|---|---|
| **genuine switch** | **84 / 426,384** | **0.0197 %** | [0.0084 %, 0.0338 %] | [0.0159 %, 0.0244 %] |
| any route change | 84 / 426,384 | 0.0197 % | [0.0084 %, 0.0338 %] | [0.0159 %, 0.0244 %] |
| **tie (route changed, cost did not)** | **0 / 426,384** | **0 %** | [0 %, 0 %] | [0 %, 0.0009 %] |
| static route moved vs baseline (O1) | 2,637 / 426,384 | 0.6185 % | [0.4271 %, 0.8464 %] | [0.5954 %, 0.6424 %] |
| configurations with ≥ 1 switching entry | 76 / 17,766 | 0.4278 % | — | — |

Three things in that table matter more than the headline rate.

**The tie count is zero.** Every one of the 84 route changes was a strict cost
improvement at `k = 2` (`C(P_K) < C(P*)` beyond tolerance). The preregistration
reserved a `tie` category precisely so that a deterministic tie-break could not
be mistaken for a substantive route switch; **no such case occurred**, so none of
the 84 is a tie-breaking artifact. Equally, no route change was *missed* by being
classified as a tie.

**The graph is not inert — the history dependence is.** Perturbations moved the
**static** optimum 2,637 times, 31× more often than they moved the history-aware
route away from the static one. The invariance is a property of the
history-dependent term, not of a graph too rigid to respond to anything.

**All 84 switches lie inside those 2,637.**

| | genuine switch | no switch | total |
|---|---|---|---|
| static route moved | **84** | 2,553 | 2,637 |
| static route unchanged | **0** | 423,747 | 423,747 |

Conditional rate given the static route moved: **84 / 2,637 = 3.185 %**
(Wilson 95 % [2.580 %, 3.927 %]). In 423,747 pairs where the perturbation left
the static route alone, it never flipped the history-aware route. This is an
**empirical** regularity, not a theorem — a perturbation off the static optimum
could in principle create a route that is dearer at `k = 1` and cheaper at
`k = 2` — and it held without exception.

### 3.2 K-sensitivity

| K | genuine switches / 426,384 | rate |
|---|---|---|
| **1.2 (the model's operating point)** | **31** | 0.00727 % |
| 1.5 | 58 | 0.01360 % |
| 2.0 (primary) | 84 | 0.01970 % |
| 3.0 | 90 | 0.02111 % |
| 5.0 | 94 | 0.02205 % |

The curve **saturates**. Every crossover found lies at `k* ≤ 1.667` (§3.4), so
widening the interval past ~1.7 admits almost nothing new: going from `K = 2` to
`K = 5` adds 10 pairs out of 426,384. Raising the repeat penalty does not
progressively unlock route diversity on this graph; there is a small fixed set of
routes that history-awareness can reach, and `K ≈ 2` already reaches almost all
of it. This is the census-scale version of the project's earlier finding that the
`k` sweep up to 10.0 changed no reported route, and it is consistent with it.

### 3.3 The stratum comparison — the registered primary test

| stratum | switches / pairs | rate | cluster bootstrap 95 % | Wilson 95 % |
|---|---|---|---|---|
| within-modal (9 types, weight 4.0) | **37 / 128,784** | 0.02873 % | [0.00778 %, 0.05580 %] | [0.02085 %, 0.03960 %] |
| across-modal (19 types, weight ≠ 4.0) | **47 / 297,600** | 0.01579 % | [0.00840 %, 0.02485 %] | [0.01188 %, 0.02100 %] |

Registered statistic: the mean over the 658 cone edges of
(within-modal rate − across-modal rate), paired within edge.

| quantity | value |
|---|---|
| mean paired difference | **+0.0000996** (within higher) |
| cluster bootstrap 95 % CI (10,000 resamples, seed 20261129) | **[−0.0000281, +0.0002638]** — **includes 0** |
| exact two-sided sign test | **p = 0.0639** |
| edges with within > across | **7** |
| edges with across > within | **17** |
| edges tied (almost all at 0 vs 0) | 634 |
| non-tied edges | 24 |

**H-B2 is not supported at the registered level.** The confidence interval for
the registered statistic contains zero and the registered test does not reach
0.05.

**And the two registered summaries disagree in sign, which must be said
plainly.** The mean paired difference favours within-modal; the sign count
favours across-modal, 17 edges to 7. That is not a contradiction in the data, it
is a consequence of the stratum sizes, and the anatomy is this:

| | n edges | mean difference on those edges | sum |
|---|---|---|---|
| within > across | 7 | **+0.015642** | +0.1095 |
| across > within | 17 | −0.002587 | −0.0440 |

Only **24 of 658 cone edges** ever produce a switch at all. On the 7 edges where
within-modal retypes switch, they switch *many* times and are divided by a
smaller denominator (192–216 within-modal pairs per edge against 432–456
across-modal), so each positive difference is ~6× the size of a negative one. The
17 negative edges each contribute a single across-modal switch and no within-modal
one. The mean is therefore driven by magnitude and the sign test by count, and
they point opposite ways.

**This is a design limitation of the registered statistic, declared here rather
than worked around.** Pairing within edge was the right call — it is what makes
the comparison defensible at all — but dividing an unequal number of
opportunities per stratum by its own denominator makes the per-edge difference
scale-sensitive. A future design should either equalise the retype universe per
stratum or register a count-based paired statistic. **The preregistered statistic
and test are reported as registered; this note does not replace them.**

### 3.4 Mechanism (confirmatory, H-B3)

For all 84 genuine switches:

| quantity | value |
|---|---|
| switches with **ΔR < 0** | **84 / 84** |
| switches with ΔR ≥ 0 | **0 / 84** |
| distinct ΔR values | −4.0, −3.6, −3.5, −0.3 |
| ΔB range | [0.0, **2.5**] — never negative |
| k* = 1 − ΔB/ΔR, distinct values | 1.0, 1.111, 1.114, 1.125, 1.143, 1.25, 1.429, 1.625, 1.667 |
| **k\* strictly inside (1, 2]** | **83 / 84** |

Every switch works the same way: the history-aware route **pays more base cost**
(ΔB ≥ 0, up to +2.5) **to buy less repeat mass** (ΔR ≤ −0.3). The crossover is
where the trade turns favourable. Nothing switches because its base cost fell —
`ΔB < 0` never occurred, which it cannot, since `P*` is the `k = 1` optimum.

**H-B3 fails literally, 83 of 84, and the one exception is reported rather than
absorbed.** Configuration 7000 (`GenericWrite → CanPSRemote` on
`ADMINISTRATORS@NORTH → DOMAIN ADMINS@NORTH`, entry `SQL_SVC@NORTH`) has
`ΔB = 0.0`, `ΔR = −4.0`, hence `k* = 1 − 0/(−4) = 1.0` exactly — which is *not*
inside the open-left interval `(1, 2]` as registered. The two routes tie at
`k = 1` (both 15.10) and the history-aware one is strictly cheaper for **every**
`k > 1`. So the exception is a case where the switch holds on *more* of the
interval than H-B3 anticipated, not less: the hypothesis's phrasing excluded its
own strongest case. The substantive mechanism claim (`ΔR < 0` on every switch)
is **84 / 84**.

### 3.5 Where switching happens

**By entry — 5 of 24 entries account for all 84 switches:**

| entry | switches / 17,766 | rate | baseline R |
|---|---|---|---|
| SQL_SVC@NORTH | **46** | 0.2589 % | 0.0 |
| VAGRANT@ESSOS | 14 | 0.0788 % | 0.0 |
| CATELYN.STARK@NORTH | 8 | 0.0450 % | 0.0 |
| ROBB.STARK@NORTH | 8 | 0.0450 % | 0.0 |
| VAGRANT@SEVENKINGDOMS | 8 | 0.0450 % | 0.0 |
| the other 19 entries | **0** each | 0 % | — |

Note that **the 7 entries with non-zero baseline repeat mass never switch**, and
the 5 that do all have `R = 0` unperturbed. Those are not in tension: switching
requires the *perturbed* graph's `k = 1` optimum to carry repeat mass, and the
perturbation is what creates it. The high-R entries (TYWIN, JAIME, JOFFREY,
TYRON, MAESTER.PYCELLE, PETYER.BAELISH, DROGON) are repeat-heavy because their
routes are long and have no cheaper repeat-free alternative at any `k ≤ 5` — the
very reason they were invariant to begin with.

**By the perturbed graph's own baseline:**

| condition | switches / pairs |
|---|---|
| `R(P*) = 0` | **0 / 301,518** |
| `R(P*) > 0` | 84 / 124,866 (0.0673 %) |
| perturbed edge **on** `P*` | **84 / 2,452** (3.426 %) |
| perturbed edge **off** `P*` | **0 / 423,932** |

**The first of these is a theorem, not a discovery, and must not be presented as
one.** If `R(P*) = 0` then `C_{P*}(k) = B_{P*}` is constant, while any other
route `Q` has `C_Q(k) = B_Q + (k−1)R_Q` with `B_Q ≥ B_{P*}` (because `P*` is
`k = 1`-optimal) and `R_Q ≥ 0`, so `C_Q(k) ≥ B_{P*}` for all `k ≥ 1`. No switch
is possible. The 0 / 301,518 is a **correctness check on the implementation over
301,518 instances**, which is worth having and is worth exactly that.

**The second is empirical.** A perturbation off `P*` could create a route dearer
at `k = 1` and cheaper at `k = 2`; it never did, in 423,932 pairs.

**By category of the retyped edge:**

| old category | switches / pairs | rate |
|---|---|---|
| remote_execution | 10 / 648 | **1.543 %** |
| session | 10 / 1,944 | 0.514 % |
| group_membership | **42 / 25,272** | 0.166 % |
| domain_replication | 1 / 3,888 | 0.026 % |
| acl_abuse | 21 / 380,376 | 0.006 % |
| credential_access, local_admin, trust | 0 | 0 % |

| new category | switches / pairs | rate |
|---|---|---|
| acl_abuse | 60 / 143,832 | 0.042 % |
| remote_execution | 21 / 63,144 | 0.033 % |
| trust | 3 / 15,744 | 0.019 % |
| the other 6 categories | 0 | 0 % |

**The 24 switching edges, named.** All 84 switches come from 24 of the 658 cone
edges, and they are structurally alike — the first hop out of a low-privilege
user into a privileged group, the SQL_SVC service chain, or a write right held
*by* a privileged group:

| edge | within / across switches |
|---|---|
| `ROBB.STARK@NORTH —MemberOf→ ADMINISTRATORS@NORTH` | 11 / 7 |
| `CASTELBLACK.NORTH —HasSession→ ROBB.STARK@NORTH` | 5 / 5 |
| `SQL_SVC@NORTH —SQLAdmin→ CASTELBLACK.NORTH` | 5 / 5 |
| `VAGRANT@ESSOS —MemberOf→ ADMINISTRATORS@ESSOS` | 5 / 3 |
| `CATELYN.STARK@NORTH —MemberOf→ ADMINISTRATORS@NORTH` | 5 / 3 |
| `VAGRANT@SEVENKINGDOMS —MemberOf→ ADMINISTRATORS@SEVENKINGDOMS` | 5 / 3 |
| `ADMINISTRATORS@NORTH —GenericWrite→ DOMAIN ADMINS@NORTH` | 1 / 1 |
| 17 further `ADMINISTRATORS@{ESSOS,NORTH} —{GenericWrite, WriteDacl, WriteOwner, DCSync, Owns}→ …` edges | 0 / 1 each |

That gives the mechanism a concrete reading. These short routes are
`MemberOf` (group_membership) followed by an ACL write (acl_abuse) — two hops in
**different** categories, so `R = 0`. Retyping the `MemberOf` into an ACL type
collapses both hops into one category, creating repeat mass, and the
history-aware search then pays a little more base cost for a route that does not
repeat. Switching needs the perturbation to land on a route's **category
diversity**, which is why it concentrates on so few edges.

**These breakdowns are exploratory**, as registered in B9.8. No p-value is
attached to any of them and no model was fitted to select among them.

### 3.6 Hop counts of the switched routes

| (k = 1 hops → k = 2 hops) | switches |
|---|---|
| 2 → 2 | 32 |
| 4 → 4 | 38 |
| 5 → 4 | 8 |
| 5 → 2 | 6 |

The history-aware route is **never longer in hops**: same length in 70 of 84
cases and shorter in 14. The repeat penalty does not buy quietness with extra
steps here; it picks a different, equally short or shorter route. The longest
route observed anywhere in the census is 9 hops, so the `max_hops = 20` cap was
never binding and the Pareto dominance rule of
`01_ALGORITHM_CORRECTNESS.md` returns the same answer a cost-only rule would
have on every pair.

---

## 4. Hypothesis outcomes

### 4.1 H-B1 (descriptive) — **supported**

Registered: pair-level genuine-switch rate over `k ∈ [1, 2]` **below 5 %**.
Observed: **84 / 426,384 = 0.0197 %**, cluster bootstrap 95 % upper bound
0.0338 %. The rate is ~250× below the threshold. The invariance seen on three
entries extends to all 24 and to the whole single-edge perturbation space.

### 4.2 H-B4 (certificate) — **supported; no halt condition fired**

| check | result |
|---|---|
| **false-invariant certifications** | **0 / 426,384** |
| certified pairs | 426,300 / 426,384 |
| grid-unsound cases (15-point grid) | **0 / 2,084** graded pairs |
| independent Pareto reference disagreements | **0 / 84** switches |
| infeasible pairs | 0 |

Every one of the 84 switches was additionally re-solved by a structurally
different FIFO label-correcting Pareto search; all 84 agreed. No pair was
certified cost-invariant and then found to switch. Neither B11 halt condition
fired, so the certificate claim stands on this evidence.

### 4.3 H-B3 (mechanism) — **supported substantively, 83/84 literally**

`ΔR < 0` on **84 / 84** switches. `k* ∈ (1, 2]` on **83 / 84**; the exception has
`k* = 1.0` exactly and switches throughout the interval (§3.4). Reported as a
literal miss on the registered phrasing.

### 4.4 H-B2 (PRIMARY) — **not supported**

Registered: within-modal genuine-switch rate **≥** across-modal, paired within
edge. Observed: mean paired difference +0.0000996 with cluster bootstrap 95 % CI
**[−0.0000281, +0.0002638]** (includes 0) and exact two-sided sign test
**p = 0.0639**.

**B14 did not anticipate this outcome.** Its two branches were "within-modal ≥
across-modal, sign test significant" and "across-modal > within-modal". What
occurred is neither: the aggregate stratum rates favour within-modal (0.0287 %
vs 0.0158 %) and the within-modal count per *opportunity* is higher on every one
of the 7 hot edges, while the per-edge sign count favours across-modal 17 to 7
and the registered test is not significant. Rather than pick the nearest
convenient branch, the conservative reading is applied:

- **The stratum comparison is reported as inconclusive.** No claim is made in
  either direction from it.
- **E2a's post-hoc mechanism is not confirmed by the stratum contrast**, and
  E2a's exploratory stratum finding (3/120 vs 2/120, permutation p = 1.000)
  remains what it was: an observation on 240 sampled perturbations.
- **The mechanism claim rests on H-B3 instead, where the evidence is direct.**
  `ΔR < 0` on 84 of 84 switches, with ΔB ≥ 0 on all of them, is a stronger and
  less indirect statement about the mechanism than any stratum rate difference,
  because it measures the quantity in the cost decomposition rather than a proxy
  for it. The stratum split was a proxy; it was registered as the primary test
  and it returned inconclusive, and that is what is reported.

**E2a's registered H1 remains refuted and is not revisited.** E2a predicted
across-modal > within-modal and found the opposite direction at a rate
indistinguishable from equal. E2b now finds the stratum contrast inconclusive at
~74× the scale. Two registered stratum predictions have now failed to be borne
out, which is the evidence that the registrations were real.

---

## 5. E2a vs E2b: why the sampled rate was ~5× too high

E2a's configuration-level any-switch rate was **5 / 240 = 2.083 %** at `K = 2`.
E2b's is **76 / 17,766 = 0.428 %**. E2a over-stated it by 4.9×, for two reasons
that are both design artifacts, not disagreements:

1. **The entry set.** E2a used the 3 entries the project had already written
   about, two of which (`SQL_SVC`, `TYWIN`) are the ones with unusual route
   structure. E2b derives 24 entries by reachability and finds that **19 of them
   never switch under any single-edge perturbation**. Choosing entries because
   they had interesting routes concentrated the outcome.
2. **The cone.** E2a's 152-edge cone was the union of those 3 entries' cones, so
   nearly every edge in it was close to a route that could move. E2b's 658-edge
   cone includes the 634 edges that do nothing.

E2a is consistent with E2b and is not withdrawn — its 5 switches all occurred on
`SQL_SVC` with `ΔR = −4.0` and `k* ∈ {1.125, 1.25, 1.625}`, all of which reappear
in E2b's mechanism table. What changes is the **denominator**, and with it any
rate quoted as a property of the graph. **The census rate is the one to quote;
E2a's rate describes E2a's frame.**

---

## 6. What may and may not be concluded

**May be stated.**

- On this collection, over the **complete** single-edge perturbation space and
  **all 24** route-bearing entries, history-aware optimal routing changes the
  optimal route in **84 of 426,384** (configuration, entry) pairs — 0.0197 %,
  cluster bootstrap 95 % [0.0084 %, 0.0338 %].
- The same perturbations move the **static** optimum in 2,637 pairs, 31× more
  often, so the invariance is specific to the history-dependent term.
- All 84 switches occur inside those 2,637, and none occurs when the perturbed
  edge lies off the static optimum (0 / 423,932).
- Every switch trades base cost for repeat mass: `ΔR < 0` on 84/84, `ΔB ≥ 0` on
  84/84, with all crossovers at `k* ≤ 1.667`. The switch rate **saturates** by
  `K ≈ 2`.
- No route change was a tie (0 / 426,384), so none is a tie-breaking artifact.
- The optimality-invariance certificate produced **0 false-invariant
  certifications** in 426,384 pairs, was grid-sound on 2,084 graded pairs, and
  agreed with an independent Pareto reference search on all 84 switches.
- Switching is concentrated: **24 of 658** edges and **5 of 24** entries account
  for all of it, and the implicated edges share a structure — the hop that gives
  a short route its category diversity.

**May not be stated, and is not stated anywhere above.**

- That this generalises beyond GOADv2. It is one collection. **Cross-organisation
  generality is untested and remains the open item.**
- That the weights measure real detection probability. They are **proposed
  detection costs**, 12 of 35 unsourced, 2 of those carrying 67 walkable edges.
  Every rate here is a statement about this cost model.
- That the weight concentration (93.9 % of walkable edges at 4.0) *causes* the
  invariance. The census contains the material for a mechanism claim and it
  points at path-level `ΔR`, not at the global weight distribution; and the
  stratum test designed to separate those two explanations came back
  **inconclusive**.
- That within-modal and across-modal perturbations differ. H-B2 was not
  supported.
- That multi-edge perturbations behave like single-edge ones. **Untested.**
- That the certificate is a new theorem. It is an instantiation of parametric
  shortest path (see `06_RELATED_WORK_AND_CONTRIBUTION.md`).
- That a route-identity change implies a cost improvement in general. Here it
  did in all 84 cases because `genuine_switch` was *defined* as a strict cost
  improvement; the `tie` category existed to catch the other kind and was empty.

**What a p-value means here.** The design is a census of one graph's single-edge
perturbation space. There is no sampling from a superpopulation of
perturbations, so the sign test and the cluster bootstrap quantify robustness
**to which edges this particular graph contains** — nothing more. They say
nothing about other directories. 17,766 perturbations of one graph are not
17,766 independent environments, and every interval above is a cluster interval
with the perturbed edge as the cluster, interpreted that way.

---

## 7. Figures

Written by `tools/figure_boundary_census.py`; every label is computed from the
artifacts, so a figure cannot drift from the data. Per build rule 10 the figures
are deterministic but not digest-pinned; the authoritative numbers are in this
document.

| file | content |
|---|---|
| `results/conference_2026/figures/figC1_switch_rate_vs_K.png` | switch rate vs K, with counts; the saturation in §3.2 |
| `results/conference_2026/figures/figC2_dB_vs_dR.png` | all feasible pairs' (ΔB, ΔR) with the 84 switches by stratum; §3.4 |
| `results/conference_2026/figures/figC3_switch_rate_by_entry.png` | per-entry rate with each entry's baseline R and hops; §3.5 |

## 8. Artifacts and reproduction

| file | content |
|---|---|
| `results/conference_2026/census_summary.json` | every aggregate quoted above |
| `results/conference_2026/census_pairs.csv.gz` | all 426,384 pairs, one row each |
| `results/conference_2026/census_raw.jsonl` | one record per configuration |
| `results/conference_2026/census_switches.json` | full detail for all 84 switches |
| `results/conference_2026/census_run.log` | the run, with progress and halt checks |

```bash
python tools/boundary_census.py            # ~2.0 h, deterministic
python tools/figure_boundary_census.py
```

The run asserts the base graph's sha256, re-hashes the frozen protocol and
compares it to `d6b78678…`, and asserts the frame sizes (24 entries, 658 cone
edges, 17,766 configurations) before computing anything. The seed 20261129 is
used **only** for bootstrap resampling; the enumeration is deterministic, so a
re-run reproduces every count exactly and only the bootstrap interval endpoints
depend on the seed. Environment: Python 3.12.10, Windows 11, AMD64.

## 9. Deviations from the frozen protocol

**None in design, frame, outcome definitions, strata, statistics or stopping
rule.** The census ran all 17,766 configurations with no interim analysis.

Two matters of reporting, recorded here because B14 requires a result that
contradicts a registered hypothesis to be reported as such:

1. **H-B3's interval phrasing excludes one of its own cases.** `k* ∈ (1, K]` was
   registered; one switch has `k* = 1.0` exactly. Reported as 83/84 literal,
   84/84 substantive (§3.4). The hypothesis text was **not** edited.
2. **B14 has no branch for the outcome that occurred on H-B2.** The aggregate
   stratum rates and the per-edge sign count point opposite ways and the
   registered test is not significant. The conservative branch was applied — no
   mechanism claim is drawn from the stratum contrast — and the reason the two
   summaries disagree is diagnosed in §3.3 as a denominator asymmetry in the
   registered statistic. The hypothesis and the interpretation rules were **not**
   edited.
