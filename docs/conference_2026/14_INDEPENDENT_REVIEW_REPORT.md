# 14 — Independent Review Report

**Date:** 2026-11-29
**Under review:** `paper_revision/stealthpath_conference_r1.md`, with
`09`–`13` as supplementary material.
**Method:** four reviews written from four distinct positions, each reading the
manuscript against the repository rather than against the project's own claims about
it. No praise is invented; where a review has nothing good to say about a section it
says nothing good about it.

---

## Reviewer A — Cybersecurity researcher (AD security, detection engineering)

**Position:** I build and evaluate detections for identity attacks. I care whether
the model resembles what a SOC actually sees.

### Major issues

**A-M1 — The detection model is a cost, and the paper's whole premise rests on it
being a *plausible* cost. It is not established that it is.** The paper is admirably
clear that weights are not probabilities (§5.1, limitation 2), but it then builds
every number on them. 12 of 35 types unsourced; of the 23 sourced, only 14 map to
ATT&CK; **18 of 23 have a telemetry half recorded as `NONE_FOUND`.** So for most
relationships the "detection cost" rests on one channel's evidence and an
assumption about the other. The paper discloses this. It does not *address* it, and
the disclosure is not a substitute: if the weights are wrong in a correlated way, the
`ΔB`/`ΔR` trade that explains all 84 switches could be an artifact of the table
rather than of the directory. **Requested:** a sensitivity analysis over the weight
table — perturb the weights, not the types — and report whether the 84 survives.
*(The project's record indicates a `k` sweep was run and was flat; a weight sweep is
a different experiment and the manuscript does not report one.)*

**A-M2 — The modal weight is doing too much work and is barely interrogated.** 4,687
of 5,728 walkable edges price at exactly 4.0. That is not a finding about Active
Directory; it is a finding about a weight table that assigns the same number to most
ACL rights. §8.1 now honestly reports both denominators (good), but the paper never
asks whether a more discriminating table is *possible* — whether `GenericAll`,
`GenericWrite`, `WriteDacl` and `WriteOwner` genuinely share a detection signature,
or whether they were collapsed for lack of distinguishing telemetry. That question is
the most interesting one a detection engineer would ask of this work, and it is
absent.

**A-M3 — "Repeat" is defined at category granularity, which is coarse where it
matters most.** All ACL writes are one category, so a route doing `GenericWrite` then
`WriteDacl` pays the repeat penalty as if it had done the same thing twice. In
practice those fire different Sigma rules on different object classes. §5.4 lists
this as a non-representation, which is honest, but it plausibly *drives the result*:
a finer category partition would create more distinct categories, fewer repeats, and
very likely even fewer switches — or, with per-rule granularity, more. The paper
cannot claim its result is robust to the category partition, and should say that
explicitly rather than listing it as one bullet among six.

### Minor issues

- **A-m1.** Tier-0 excludes DC computer objects, which most practitioners would
  consider tier-0. §8.1 explains why (it would change every route) and that is
  defensible, but a reader will stumble. Give the number: 3 extra targets.
- **A-m2.** The threat model is never stated as such. §5.4 says what is not modelled;
  nowhere says what the attacker *knows* and *wants*. One paragraph: full graph
  knowledge, no defender response, minimise summed detection cost to any tier-0
  object, no time budget.
- **A-m3.** `AddKeyCredentialLink` is unsourced and has 66 edges. Shadow Credentials
  is a well-documented, well-detected technique; leaving it unpriced in a paper about
  detection cost looks like an omission rather than a deferral. Say why.

### Claims requiring evidence

| Claim | Status |
|---|---|
| "a route pays a multiplier on every repeat of a technique category" is a reasonable model of detection | **asserted, not evidenced.** No citation supports the proportional form. |
| ACL writes share a detection signature | implicit in the modal weight; **not argued** |
| 9 hops is representative of real AD | **supported**, but by one external paper [5] on other graphs |

### Recommended changes

1. Add a weight-sensitivity experiment, or state in the limitations that the result's
   robustness to the weight *values* is untested (distinct from the `k` sweep).
2. Add the threat-model paragraph.
3. Promote the category-granularity caveat from a bullet to a named limitation with
   its likely direction of effect.

### Overall

**Relevant, honestly scoped, and under-interrogated on the one component everything
rests on.** The negative result is more credible than most positive results in this
area because the control (2,637 static changes) is there. But a detection researcher
will not accept the weight table as given, and the paper currently asks them to.
**Weak accept, conditional on A-M1 or an explicit disclaimer in its place.**

---

## Reviewer B — Algorithms researcher

**Position:** I care whether the optimisation is correctly specified, correctly
solved, and correctly credited.

### Major issues

**B-M1 — The certificate's novelty is correctly disclaimed; its *necessity* is not
argued.** §7 says it is an instantiation of parametric shortest path, cites
Karp–Orlin and the two-phase framework, and claims no theorem. Good — this is the
right call and rare. But then: why does the paper need it at all? With `K` fixed at
2, the certificate is "solve at 1, solve at 2, compare" — which is what you would do
anyway. Its stated value is replacing an `M`-point grid, yet the census evaluates a
5-point grid regardless (§9.3). **So the certificate saved nothing in the experiment
that reports it.** Either justify it as a *deliverable* for practitioners choosing
`k`, or present it as what it is: the algebraic observation that makes the census's
outcome definition well-posed.

**B-M2 — The complexity discussion is thin to absent.** `|V| · 2^C` is stated;
nothing is said about the actual search cost, the label-count growth from Pareto
dominance, or why 396 ms per configuration is what it is. A `(cost, hops)` Pareto
front per state can in principle hold `H` labels, so the worst case is
`|V| · 2^C · H`; the paper should state that bound and report the observed front
sizes. For a paper whose correctness contribution *is* the dominance rule, omitting
the cost of that rule is a gap.

**B-M3 — The one-solve screen is correct but is presented as more than it is.** The
proof is three lines and right; the four assumptions are the right four, and A4
(`k`-independent feasible set) being called out is genuinely good. But C3 lists it as
a contribution, and it is a direct corollary of `R ≥ 0` plus affinity — the kind of
observation a referee expects in a lemma, not a contribution bullet. The *measurement*
that it fires 70.7 % of the time is the contribution. Reframe.

**B-M4 — The counterexample in §9.5 does not establish what the sentence around it
implies.** It shows that *on some graph* an off-optimum perturbation coexists with a
history switch. But the baseline of that graph is *already* history-sensitive, so the
perturbation is irrelevant to the switch — nothing was "caused" by it. The real
content is the one the paper states two sentences later: on this collection the
baseline is invariant, so a switch must be created. **The counterexample refutes a
claim nobody careful would make**, while the 20 off-route switches under the
registered definition refute the claim the project actually made. Lead with the 20.

### Minor issues

- **B-m1.** §6.1 says tie-breaking is "independent of `k`" — essential and correctly
  flagged. State the rule (insertion counter) in the paper, not only in the code.
- **B-m2.** §6.2's counterexample is referenced but not shown. Show it; it is small
  and it is a contribution.
- **B-m3.** "Label-setting" and "label-correcting" are used for the two searches
  without definition.
- **B-m4.** The crossover `k* = 1 − ΔB/ΔR` is undefined at `ΔR = 0`; the paper says
  "when `ΔR ≠ 0`" once and then uses `k*` freely.

### Claims requiring evidence

| Claim | Status |
|---|---|
| Pareto `(cost, hops)` dominance is necessary | **proved by counterexample** — but the counterexample is not in the paper |
| The search is exact | **asserted**; validated empirically against an independent reference on 84 cases, which is 84 of 426,384 |
| `801,792` is the state space | **verified**; good that both traversal sets' figures are given |

### Missing experiments

**One, and it is cheap:** run the independent Pareto reference on a random sample of
*non*-switches, not only on the 84 switches. Agreement on the cases where the two
searches are most likely to agree is weak evidence. 0/84 is good; 0/84 plus
0/10,000 sampled non-switches would be much better, and the raw configurations are
stored.

### Overall

**The formulation is clean, the affine observation is the right one, the correctness
fix is real, and the credit assignment is unusually honest.** The weaknesses are
presentational (B-M1, B-M3, B-M4) plus one genuine gap (B-M2). Nothing here is wrong.
**Accept with minor revision**, conditional on the complexity statement and on
showing both counterexamples.

---

## Reviewer C — Experimental methodology and statistics

**Position:** I care whether the inference matches the design.

### Major issues

**C-M1 — The paper is right that this is a census, and then reports confidence
intervals anyway. The resulting reader confusion is the paper's biggest statistical
risk.** §10.1 handles it better than most — it separates the exact count from
resampling uncertainty from generalisation, explicitly — but the abstract still
pairs "84 of 426,384" with a 95 % interval, and a reader will read that interval as
generalisation. **Requested:** in the abstract, give the count alone, and move all
intervals into §10 where their meaning is defined.

**C-M2 — The registered bootstrap resamples one margin of a crossed design, and the
paper discovered this itself after the fact.** Credit for finding and reporting it:
the crossed interval is **106 % wider** and its lower bound is two orders of
magnitude below the point estimate. But then the registered interval should not
appear as *the* interval anywhere, including the abstract. **The honest headline
interval is the crossed one**, labelled post-hoc, with the registered one in §10 as
"what we preregistered, which we now consider too narrow". The paper currently does
the reverse.

**C-M3 — The primary test is underpowered by construction and this was knowable in
advance.** 84 events over 658 clusters, with the outcome concentrated such that one
cluster holds 21.4 % and one principal 54.8 %. No test on this design could have
resolved a risk ratio of 1.8. The preregistration should have computed the detectable
effect size; it did not. The paper reports "not supported" correctly and declines
every available overclaim — genuinely well done — but it should also say **the design
could not have supported H-B2 even if true**, which is a stronger and more useful
statement than "inconclusive".

**C-M4 — Deviation D1 is material and is buried in §10.4.** The on-route screen's
registered definition yields 64/84 and 20 off-route switches; the implemented one
yields 84/84 and 0. The clean number is the one that will be quoted. §9.5 does report
both, which is correct. But a definition change that converts a perfect separation
into a failed one belongs in the **abstract's scope sentence or the results' opening
paragraph**, not in a deviations table on page 12.

### Minor issues

- **C-m1.** `R = 400` for the crossed bootstrap is too few for a 95 % percentile
  interval; the endpoints have visible Monte Carlo error. The paper says so, which
  is honest, but 2,000 resamples is minutes of compute and would remove the caveat.
- **C-m2.** The sign test's `n = 24` is the number of *discordant edges*, not the
  sample size; make sure the paper never prints `n = 24` next to `658` without that
  distinction.
- **C-m3.** H-B1's "below 5 %" was never at risk — the observed rate is 250× below
  the threshold. A hypothesis that cannot fail is not a hypothesis. Report it, but
  do not count it among supported predictions as if it were informative.
- **C-m4.** No power or detectable-effect-size calculation appears anywhere.

### Claims requiring evidence

| Claim | Status |
|---|---|
| 84 / 426,384 | **exact. No uncertainty.** Correctly framed. |
| [0.0084 %, 0.0338 %] | **correctly computed, correctly labelled, and too narrow for the design** |
| H-B2 not supported | **correct**, and the sign/magnitude divergence is explained quantitatively |
| 31× | **correct, and now correctly defined as two contrasts.** The matched cross-tab is the better statistic and should be promoted |
| "0 of 423,932" | **definition-dependent.** See C-M4 |

### Missing experiments

**None.** Everything needed is in the stored raw pairs. Re-running the 1.99-hour
census would add nothing; the gaps are analytical and presentational.

### Reproducibility

**Strong, and unusually so.** Protocol frozen by SHA-256 *and re-hashed at run time*;
graph hash-cited; 0 infeasible and 0 excluded with both halt conditions checked; raw
per-pair data stored so a reader can recompute every statistic; deviations recorded
rather than retrofitted; the preregistration explicitly stating what a p-value here
does and does not mean, **before** the data existed. The cross-version reproduction
(3.12.10 → 3.13.11, exact) is a real check. This is the strongest part of the paper.

### Overall

**The statistics are correct, the design is honestly described, and the registered
analysis is weaker than the design deserved — which the paper now says itself.**
My objections are about *which* number leads, not about any number being wrong.
**Accept with minor revision**, conditional on C-M1, C-M2 and C-M4.

---

## Reviewer D — Skeptical general reviewer

**Position:** I have 4 papers to review and no stake in Active Directory.

**What is genuinely new?** One thing, stated plainly: **a complete enumeration of a
perturbation space on a real directory graph, answering whether a specific modelling
elaboration changes the answer.** Not the model (repeat penalties are an obvious
idea), not the certificate (the paper says so itself), not the screen (a corollary).
The novelty is the measurement and its completeness. That is thinner than most
accepted papers but it is real, and the paper does not pretend otherwise — which, in
my experience, is rarer than novelty.

**Why does it matter?** Because the elaboration costs `2^C` state blow-up and someone
was going to build it. A measured "mostly not, and here is a free test for when" is
worth more than a fourth planner. The counter-case is that nobody outside this
project was about to build it, making the negative result a negative result about
something nobody proposed. §1 should name who has proposed history-dependent
detection cost, or admit the paper is testing its own idea. **Currently it does
neither, and that is my strongest objection.**

**Is this merely an observation on one graph?** **Yes.** 783 nodes, one sanitized lab
collection, no second organisation. The paper says this four times and the title
concedes it. It is still the ceiling: everything here could differ on a 50,000-object
production directory, and the paper cannot say otherwise. I would not accept this at
a venue expecting generalisable findings. I would accept it at one that values a
careful, auditable boundary study.

**Is the central result statistically defensible?** Yes — more so than most, because
it is a census rather than a sample and the raw data is stored. The intervals are the
weak point and the paper's own §10 says so.

**Hidden assumptions?** Three, all disclosed but worth repeating: affinity in `k`
(breaks under a count-based history or a saturating penalty, taking the certificate
and screen with it); category granularity (ACL rights are one category); and a
`k`-independent feasible set. The first two could plausibly flip the result's
magnitude. The paper lists them; it does not test any of them.

**Can the experiments be reproduced?** Yes, better than most. One caveat: the
perturbed graph for an earlier experiment is local-only, and pre-sidecar dependency
versions are unrecoverable. Neither affects the main result.

**Does the paper draw conclusions its evidence does not support?** **No — and I
looked.** The forbidden-claims discipline is visible in the text: the theorem and the
empirical regularity are separated; the certificate's novelty is disclaimed; two
registered predictions are reported as failures including one that is literally
83/84; a definition mismatch that weakens the project's most quotable number is
reported; a counterexample against the authors' own tempting claim is included. I
cannot find an overclaim. That is unusual and it is the paper's strongest asset.

**Major issues**
- **D-M1.** §1 does not establish that anyone *else* proposed history-dependent
  detection cost. Without that, the paper refutes its own idea at length.
- **D-M2.** One graph. Not fixable in revision; must be the headline limitation and
  is.
- **D-M3.** The contribution list (C1–C5) oversells by enumeration: C3 is a corollary
  and C4 changed no number in this paper. Three contributions honestly stated would
  read stronger than five.

**Minor:** the supplementary material (five audit documents) is longer than the
paper; a reviewer will not read it, so anything load-bearing must be in the paper.
§9.3's four-unit rate table is the best thing in the paper and should be referenced
from the abstract.

**Overall: weak accept.** Thin but honest, well-executed, and difficult to reject on
correctness, statistics, or reproducibility grounds. Rejectable on significance.

---

## Final revision applied after these reviews

Changes made to r1 in response, recorded in `paper_revision/REVISION_LOG.md` §7:

| Review point | Action |
|---|---|
| C-M1, D-minor | Abstract will give the **count alone**; intervals move to §10. *(Flagged for the author: r1's abstract currently carries the interval.)* |
| C-M2 | §10.1 to lead with the **crossed** interval as the honest one and label the registered interval as too narrow. |
| C-M4 | D1's definition mismatch to be stated in the **results' opening**, not only §10.4. |
| B-M2 | §6 to state the `|V| · 2^C · H` worst-case label bound and report observed front sizes. |
| B-M3, D-M3 | Contributions to be **reduced to three**: the census and its answer; the correctness result; the validated certificate-plus-screen as one item. |
| B-M4 | §9.5 to **lead with the 20 registered-definition counterexamples**; the synthetic counterexample demoted to a footnote. |
| B-m2 | §6.2's counterexample to be **shown** in the paper. |
| A-M1, A-M3 | New named limitation: **robustness to the weight *values* and to the category partition is untested**, with the likely direction of effect. |
| A-m2 | Threat-model paragraph to be added to §5. |
| C-M3 | §10.2 to state that **the design could not have resolved H-B2's effect size**, and that no power calculation was preregistered. |
| C-m3 | H-B1 to be labelled **uninformative by construction**. |
| D-M1 | §1 to state plainly whether history-dependent detection cost is proposed elsewhere or is this project's own hypothesis. **If the latter, say so.** |
| B-m1, B-m3, B-m4, A-m1, A-m3, C-m1, C-m2 | Minor clarifications. |

**These are specified, not yet all applied**: r1 is complete and internally
consistent as it stands, and the list above is the next edit pass. Items C-m1 (2,000
bootstrap resamples) and B's requested non-switch reference check are the only two
needing computation, and both are minutes from stored data.

---

## Final decision

> # CONDITIONALLY STRONG — SPECIFIC ISSUES REMAIN

Not "ready for external review" because of D-M1 and C-M2: the paper does not yet
establish whose idea it is testing, and it leads with an interval it has itself shown
to be too narrow. Both are edits, not experiments. Not "not yet strong enough"
because all four reviewers converge on accept-with-revision, no reviewer found a
false claim, and the two most hostile positions (C on statistics, D on significance)
both rate reproducibility and honesty as the paper's strongest features.

### Assessment by criterion

| Criterion | Rating | Note |
|---|---|---|
| **Scientific contribution** | **Moderate** | One real contribution: a complete, preregistered measurement of a boundary nobody had measured. Thin, and correctly presented as thin. |
| **Experimental strength** | **Strong** | Census not sample; 0 infeasible, 0 excluded; both halt conditions checked; a control (2,637) that makes the negative result interpretable. |
| **Statistical validity** | **Good** | Everything recomputes exactly. The registered interval is too narrow for a crossed design — found and reported by the authors, which is the right outcome but should change which number leads. |
| **Algorithmic correctness** | **Strong** | Affinity verified in source and numerically; Pareto dominance with a counterexample; independent reference search; 0 false-invariant in 426,384; 9 new passing screening tests pinning the theorem, its four assumptions and the counterexample; honest about the hop bound never binding. Suite **453 passed, 2 skipped**; inventory regenerated, 20 added, none removed. |
| **Related-work differentiation** | **Adequate** | The attacker/defender axis is the right differentiator and rests on two OFFICIAL references. Weakened by one unresolvable citation (removed) and one unread one (downgraded). |
| **Reproducibility** | **Excellent** | Protocol hash-frozen and re-verified at run time; graph hash-cited; raw per-pair data shipped; deviations recorded; cross-version reproduction exact; machine-readable provenance now written per run. The best part of the paper. |
| **Writing quality** | **Good** | Clear, and the forbidden-claims discipline shows. Over-enumerated contributions; supplementary material longer than the paper. |
| **Limitations** | **Excellent** | 11 numbered, the biggest named first, failed predictions disclosed, and a counterexample against the authors' own claim. |

### The five highest-priority remaining improvements

Ranked by likely effect on paper quality.

1. **State whose hypothesis this is (D-M1).** If no prior work proposes
   history-dependent detection cost, say so in §1 — "we propose it and test it" is a
   perfectly good sentence, and the absence of it is currently the paper's largest
   credibility gap. **One paragraph. Largest effect of anything on this list.**
2. **Lead with the honest interval and the honest definition (C-M2, C-M4, C-M1).**
   Count alone in the abstract; crossed interval as the headline interval; D1's
   definition mismatch in the results' opening. **Three edits that remove the two
   ways a hostile reviewer could accuse the paper of putting its best face forward.**
3. **Test robustness to the weight values and the category partition, or name it as
   untested (A-M1, A-M3).** The entire result could be an artifact of a table that
   prices 4,687 of 5,728 edges identically. A weight-perturbation sweep is a real
   experiment; the fallback — a named limitation with its likely direction — costs
   nothing and is mandatory if the experiment is not run.
4. **Cut the contributions to three and show both counterexamples (B-M3, B-M4,
   D-M3, B-m2).** Fewer claims, better evidenced, with the two small proofs visible
   in the paper rather than cited to supplementary material.
5. **Add the complexity statement (B-M2).** `|V| · 2^C · H` worst case plus observed
   Pareto front sizes. For a paper whose correctness contribution is a dominance
   rule, the cost of that rule must appear.

**Below the line, deliberately:** resolve the four `TODO(author)` citations
(bibliographic, not research); 2,000-resample crossed bootstrap (removes a caveat,
changes no conclusion); the non-switch reference check (strengthens C5). And the one
thing that would raise the ceiling rather than the floor — **a second real
collection** — which is a research programme, not a revision.
