# 06 — Related Work and Contribution

**Date:** 2026-11-29. Every citation below carries a verification level. Nothing
is described from its title; where a full text could not be reached, that is
said.

Verification legend:
- **PUBLISHER-METADATA+ABSTRACT** — the record and its abstract read from the
  publisher's own metadata (Crossref) or the official proceedings page.
- **OFFICIAL-PROCEEDINGS** — read on the publisher's proceedings page.
- **PREPRINT** — read on arXiv or an author's institutional copy.
- **SEARCH-INDEX** — confirmed through an index listing (DOI resolution,
  publisher listing page); full text not read.
- **UNREAD** — content not obtained; recorded as unknown.

Three records that earlier project documents got wrong are **corrected** here;
see §5.

---

## 1. The parametric-shortest-path result is standard. The paper must say so.

The certificate in `02_OPTIMALITY_CERTIFICATE.md` rests on costs that are affine
in one scalar parameter, `C_k(P) = B(P) + (k−1)R(P)`. That is exactly the
classical **parametric shortest path** setting.

| Reference | Verification | What it establishes |
|---|---|---|
| **Karp & Orlin (1981)**, *Parametric shortest path algorithms with an application to cyclic staffing*, Discrete Applied Mathematics **3**(1):37–45, DOI `10.1016/0166-218X(81)90026-3` | **SEARCH-INDEX** (DOI, volume, issue, pages and authors confirmed via Crossref record and DBLP) | The founding treatment of shortest paths when edge costs vary with a parameter |
| **Young, Tarjan & Orlin (1991)**, *Faster parametric shortest path and minimum-balance algorithms*, Networks **21**(2):205–221, DOI `10.1002/net.3230210206`; preprint arXiv `cs/0205041` | **PREPRINT** (abstract read) | Abstract states the problem verbatim as edge costs "of the form `w_ij + lambda`", solved in `O(nm + n² log n)` |
| **Chakraborty, Fischer, Lachish & Yuster (2010)**, *Two-phase algorithms for the parametric shortest path problem*, STACS 2010, LIPIcs **5**:167–178, DOI `10.4230/LIPIcs.STACS.2010.2452`; preprint arXiv `1001.3749` | **SEARCH-INDEX** (venue, volume, pages, author list confirmed; DROPS and arXiv listings read) | Handles edges carrying **general linear functions** of the parameter — strictly more general than this work needs |

**Conclusion (SUPPORTED BY LITERATURE).** "Cost is affine in the penalty, so the
cost ordering of two routes crosses at most once and two endpoint solves bound an
interval" is **not a new theorem**. The manuscript must cite Karp–Orlin and
Young–Tarjan–Orlin, present the certificate as an **instantiation**, and must
not use the words theorem-of-ours, novel optimisation result, or any equivalent.

What *is* specific to this work is narrow and should be stated narrowly: the
observation that a **history-dependent detection cost built from a repeat-category
penalty is affine in that penalty**, so the repeat-mass `R(P)` of a route is the
single quantity that decides whether the route can ever be displaced by raising
the penalty — and the use of that fact to explain route invariance in an AD
identity graph, and to generate a per-route invariance prediction that the
experiments then test.

## 2. The hop-cap correction is standard RCSP. It is not a contribution.

The Pareto `(cost, hops)` dominance of `01_ALGORITHM_CORRECTNESS.md` is textbook
**resource-constrained shortest path** labelling with one consumed resource.

| Reference | Verification | Relevance |
|---|---|---|
| **Feillet, Dejax, Gendreau & Gueguen (2004)**, *An exact algorithm for the elementary shortest path problem with resource constraints: Application to some vehicle routing problems*, Networks **44**(3):216–229, DOI `10.1002/net.20033` | **PUBLISHER-METADATA** (Crossref record read: full title with subtitle, authors, volume, issue, pages, date) | The dominance rule used here, in its standard form |

The manuscript reports the correction under implementation/correctness, with a
citation, and claims nothing for it. Note also that §`01` §3e reports an honest
negative: on 360 generated instances the *pre-correction* rule was never
observed to fail, so the fix removes a latent unsoundness rather than an observed
error.

## 3. Nearest neighbours in AD attack-path research

| Work | Verification | Side | Task | Detection model | History-dependent? | Exact optimum? | Relation to this work |
|---|---|---|---|---|---|---|---|
| **Youssef, Badr & Abo-alian (2026)**, *A cascaded probabilistic framework for stealth-aware MITRE ATT&CK path prediction in active directory adversary emulation*, Scientific Reports **16**(1):32052, DOI `10.1038/s41598-026-71934-z`, published online 2026-10-13 | **PUBLISHER-METADATA+ABSTRACT** | attacker emulation | **predicts** technique sequences: two-layer unidirectional LSTM → empirical Markov tactic-transition gate → re-rank against a detection-rule corpus | the abstract ties evasiveness to **detection-rule density in a corpus**, and does not describe a cost that depends on the attacker's own prior actions | no claim of an exact optimum; no search procedure named in the abstract | **The nearest neighbour, and the clearest separation.** Its own abstract says *"outputs are technique chains, not instantiated paths."* This work plans over an **instantiated identity graph** and computes a **verified exact optimum**. Prediction vs planning. **Must be cited and distinguished.** |
| **Abo-alian, Youssef & Badr (2025)**, *A data-driven approach to prioritize MITRE ATT&CK techniques for active directory adversary emulation*, Scientific Reports **15**(1):27776, DOI `10.1038/s41598-025-12948-x` | **PUBLISHER-METADATA+ABSTRACT** | attacker emulation | entropy-weighted MCDM ranking of techniques (AD impact, threat score, control gap); APT3 case study | n/a | n/a | Technique **prioritisation**, not path optimisation. Same group; the predecessor of the 2026 paper. |
| **Akwo, Zhang, Yu & Zhang**, *Detecting and preventing lateral movement and privilege escalation attacks within Microsoft Active Directory*, Computers & Security **173**:105206 (issue dated February 2027; online 2026), DOI `10.1016/j.cose.2026.105206` — the paper introduces the **VACIR** framework | **SEARCH-INDEX** (DOI resolves to this title and author list; ScienceDirect listing read. The **full text is UNREAD** — the publisher returned a non-rendering redirect and Crossref was rate-limited) | **defender** | optimisation-based AD attack-path **remediation** | remediation cost, not detection cost | no | **Orthogonal**: defender-side hardening, not attacker-side planning. Cite and distinguish. **Its method details remain UNREAD here**, so no claim is made about its internals. |
| **Ngo, Guo & Nguyen (2025)**, *Adaptive Wizard for Removing Cross-Tier Misconfigurations in Active Directory*, IJCAI-25, Main Track, pp. 7661–7669, DOI `10.24963/ijcai.2025/852` | **OFFICIAL-PROCEEDINGS** (abstract read verbatim) | **defender** | "Adaptive Path Removal Problem": minimise the number of admin interactions needed to remove attack paths; proved **#P-hard**; exact + approximate + DPR heuristic | **none** — the abstract has no detection-cost term; the objective is expected admin interactions | exact algorithm for its own problem | Defender-side edge removal. Different objective, different actor. Distinguish. |
| **Goel et al. (2022, GECCO)**, DOI `10.1145/3512290.3528729`; **Guo et al. (2022, AAAI)**, DOI `10.1609/aaai.v36i9.21167`; **Goel et al. (2024, ESORICS)** | **SEARCH-INDEX / abstract, prior sessions** | defender | harden AD attack graphs (NN+DP, FPT edge interdiction, RL) | static per-edge detection or failure rate | no | Closest prior art on *detection cost as an edge attribute*, but defender-side and static. |
| **Sarraute, Buffet & Hoffmann (2012, AAAI)**, *POMDPs Make Better Hackers*, arXiv `1307.8182` | **PREPRINT** (abstract, prior session) | attacker | penetration-test planning under uncertainty | noise treated as a cost dimension | no (uncertainty, not repetition) | Prior art for "stealth as a cost"; host/vulnerability graphs, not AD identity graphs. |

### Did anyone already do history-dependent attacker-side AD path optimisation?

**No such paper was found, and the search is explicitly incomplete.** What was
done: Crossref title searches, DOI resolution for the three nearest candidates,
the IJCAI-25 reference list, and the project's own prior surveys
(`docs/stage0_related_work.md`, `docs/literature_survey.md`,
`docs/audit_2026-11/04`, `/20`). What failed: two Crossref title searches and a
DBLP query were rate-limited or blocked in this session, and the Computers &
Security full text is unread. **Absence of evidence here is not evidence of
absence**, and the manuscript must not say "the first" on this basis. The
defensible phrasing is: *"we are not aware of prior work that computes
attacker-side cost-optimal AD attack paths under a detection cost that depends on
the attacker's own prior actions."*

Leads not yet followed, recorded so they are not lost: Ngo, Guo & Nguyen, GECCO
2024, *Optimizing cyber response time on temporal active directory networks using
decoys*; Zhang, Ward & Nguyen, IJCAI 2024, *Practical anytime algorithms for
judicious partitioning of active directory attack graphs* (`ijcai.org/proceedings/2024/782`).

## 4. Claim-by-claim classification

| Claim | Classification | Basis |
|---|---|---|
| A parametric invariance **theorem** | **NOT NOVEL** — forbidden phrasing | §1; standard parametric SP |
| Hop-cap Pareto dominance | **NOT A CONTRIBUTION** | §2; standard RCSP |
| An **endpoint invariance certificate applied to** a history-dependent AD detection-cost model, with its prediction validated against exact search on hundreds of thousands of perturbed cases | **CONTRIBUTION, narrow** — instantiation + validated application | §1 + `02` + `04` |
| **`R(P)` (repeat-mass) as the quantity that decides route displaceability**, and `ΔC(k) = ΔB + (k−1)ΔR` as the explanation of route invariance in an AD graph — in preference to the graph-wide weight-concentration explanation | **CONTRIBUTION, narrow and empirical** | the algebra is standard; its use as the explanation, and the measurement that discriminates it from the concentration story, are this work's |
| A **telemetry-sourced**, history-dependent detection-cost model with an explicit coverage gate on a real AD identity graph | **CONTRIBUTION, incremental and methodological** | more explicit sourcing than the static scores in §3; **and it must be reported with its gaps**: 23 of 35 weights sourced, two unsourced types carrying 67 walkable edges |
| An **exhaustive, preregistered boundary characterisation** of when history-aware planning changes the optimal route on a real collection | **CONTRIBUTION — the paper's centre** | `03`, `04` |
| "First / novel framework for stealth-aware AD planning" | **NOT SUPPORTED — forbidden** | §3; Youssef 2026 and VACIR occupy adjacent ground |
| "The weights are calibrated detection probabilities" | **FALSE — forbidden** | `00` §5 |
| "The result generalises to Active Directory / to organisations" | **NOT SUPPORTED — forbidden** | one collection |

## 5. Corrections to earlier project documents

Recorded because the earlier versions would have produced wrong citations.

1. **`docs/execution_2026-11/03_PRIOR_ART_AND_NOVELTY.md` cites "Yuster (STACS
   2010)".** The paper is **Chakraborty, Fischer, Lachish & Yuster**, *Two-phase
   algorithms for the parametric shortest path problem*, STACS 2010, LIPIcs
   5:167–178. Yuster is a co-author, not the sole author, and the title is not
   about parametric shortest path "for general linear-function edge weights" as a
   title — that is the setting, not the name.
2. **The Computers & Security paper's title is not "VACIR".** VACIR is the
   framework the paper introduces. The title is *Detecting and preventing lateral
   movement and privilege escalation attacks within Microsoft Active Directory*
   (Akwo, Zhang, Yu & Zhang), **Computers & Security 173:105206**. Two project
   documents carried the two halves of this as if they were different papers.
3. **`docs/audit_2026-11/11_VERIFIED_REFERENCES.bib` marks the Youssef 2026
   author initials as UNVERIFIED.** They are now verified from the publisher
   metadata: **Mahmoud Youssef; Nagwa L. Badr; Alshaimaa Abo-alian**, Scientific
   Reports **16**(1), article **32052**.
4. **The prior session described Youssef 2026 as using "beam search".** The
   publisher abstract does **not** mention beam search; it describes a
   five-candidate pool from an LSTM, a Markov transition gate, and a re-ranking
   stage. Do not attribute beam search to it.
5. The earlier claim that **all 13/14 "deferred" weights carry no edge** is false
   (`00` §4). The surviving, verified statement is that the unsourced types lie
   **off every reported route**.

## 6. The contribution statement this evidence supports

Draft wording, to be finalised once `04` is complete:

> We study whether making detection cost depend on an attacker's own history
> changes cost-optimal attack routes in an Active Directory identity graph. We
> define a per-relationship detection cost sourced from named ATT&CK techniques
> and telemetry rules, add a repeat-category penalty `k`, and compute the exact
> optimum by uniform-cost search over an augmented state space with
> resource-constrained dominance. We observe that the resulting cost is affine in
> `k` — instantiating parametric shortest path — so a route's **repeat-mass**
> alone decides whether raising `k` can displace it, and two endpoint solves
> certify cost-optimality across an interval of `k`. On a frozen GOADv2
> collection the optimal route is invariant in `k` for **every** principal that
> can reach tier-0, and a preregistered **exhaustive** single-edge perturbation
> census quantifies exactly when that invariance breaks. We report this as a
> conditional, single-collection result, distinguish it from predictive
> stealth-aware models and from defender-side remediation, and state the
> model's sourcing gaps.

Words chosen deliberately: *observe*, *instantiating*, *on this collection*. No
"first", no "novel theory", no claim about detection probability.
