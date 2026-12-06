# 12 — Citation and Related-Work Audit

**Date:** 2026-11-29
**Rule applied:** a reference may be cited only at the verification level actually
reached, and only for a statement the source actually supports. Where a source could
not be reached, the **exact unresolved claim** is named and nothing is inferred.

**Verification levels.** `OFFICIAL` = official proceedings or publisher record read.
`CROSSREF` = DOI/Crossref record read. `PREPRINT` = author preprint read. `INDEX` =
confirmed only through a secondary index or aggregator. `UNRESOLVED` = could not be
located.

**Net result of this audit: two downgrades, three upgrades, three corrected author
or title strings, and one reference that must be dropped or re-sourced.** The draft's
reference list is **not** safe to ship as written.

---

## 0. Changes required to the draft's reference list

| # | Entry | Draft said | Audit finds | Action |
|---|---|---|---|---|
| 5 | Youssef et al. 2026 | `CROSSREF + abstract` | **INDEX** — corroborated by two *secondary* sources only; publisher page unread | **downgrade**; do not cite its method in detail |
| 9 | Akwo et al. | `INDEX` | **UNRESOLVED** — not locatable | **drop, or re-source** (§3.5) |
| 6 | Abo-alian et al. 2025 | "A. Abo-alian, A. Youssef, and A. Badr" | **A. Abo-alian, M. Youssef, N. L. Badr** | **fix initials** |
| 8 | Ngo et al. IJCAI-25 | "**D.** Ngo" | **H. Ngo** (Huy Q. Ngo) | **fix initial** |
| 8 | — | "Cross-tier" | official title: "Cross-**T**ier" | fix case |
| 11 | Guo et al. AAAI-22 | `INDEX` | **OFFICIAL** — proceedings record read | **upgrade** |
| 1 | Karp & Orlin | `CROSSREF` | **CROSSREF**, confirmed by two independent catalogues | confirm |
| 3 | Chakraborty et al. | `OFFICIAL` | **OFFICIAL**, confirmed | confirm |
| 4 | Feillet et al. | `CROSSREF` | **CROSSREF**, confirmed; title subtitle is lowercase "application" | minor fix |
| 12–15 | ATT&CK, Sigma, BloodHound, GOADv2 | `TODO(author)` | still **unresolved**; §4 gives the exact blocking facts | resolve before submission |

---

## 1. Previously corrected errors — none reintroduced

Checked explicitly against the current draft and this audit's findings:

| Known error | Status in the revised reference list |
|---|---|
| Akwo et al. title is *"Detecting and preventing lateral movement…"*; **VACIR is the framework, not the title** | ✅ not reintroduced — and the entry is now marked UNRESOLVED, which is stronger |
| STACS 2010 author list is Chakraborty, Fischer, Lachish, Yuster | ✅ verified correct (§2.2) |
| Youssef 2026 **does not use beam search** | ✅ no method claim is made about it at all (§3.4) |
| Karp–Orlin DOI is `10.1016/0166-218X(81)90026-3` | ✅ verified correct (§2.1) |

---

## 2. Parametric shortest path — the certificate's prior art

This is the group that matters most, because it is what prevents the certificate
being mistaken for a new theorem.

### 2.1 Karp & Orlin 1981 — **CROSSREF, verified**

> R. M. Karp and J. B. Orlin. *Parametric shortest path algorithms with an
> application to cyclic staffing.* Discrete Applied Mathematics, **3**(1):37–45,
> 1981. DOI `10.1016/0166-218X(81)90026-3`.

Confirmed by two independent catalogue records, which agree on the DOI, the 1981
date, the journal, the volume/issue/pages, and both authors; zbMATH 0453.68032. An
earlier MIT Operations Research Center working paper exists (OR-103-80, October
1980) under the variant title *"Parameter Shortest Path Algorithms…"* — **do not cite
the working-paper title**.

**Supports:** that shortest-path problems whose edge weights are functions of a
single parameter are a long-established subject with established algorithms.
**Does not support:** anything about Active Directory, detection cost, or repeat
penalties.

### 2.2 Chakraborty, Fischer, Lachish & Yuster 2010 — **OFFICIAL, verified**

> S. Chakraborty, E. Fischer, O. Lachish, and R. Yuster. *Two-phase algorithms for
> the parametric shortest path problem.* STACS 2010, LIPIcs vol. 5, pp. 167–178.
> DOI `10.4230/LIPIcs.STACS.2010.2452`. Preprint arXiv:1001.3749.

Dagstuhl/DROPS record read: 27th STACS, Nancy, 4–6 March 2010; LIPIcs volume 5;
pages 167–178; all four authors confirmed in the given order. Official title case is
*"Two-phase Algorithms…"*.

**Supports** — and this is the sentence the paper needs it for — the
preprocessing/instantiation split: an algorithm for parametric weights is judged by
a preprocessing time and an instantiation time. StealthPath's certificate is exactly
this shape (two endpoint solves as preprocessing, `O(1)` algebra per `k`), which is
why the paper must describe it as an **instantiation** of a known framework rather
than a contribution.
**Does not support:** that this particular affine detection-cost instantiation had
been done before. No claim either way is made.

### 2.3 Young, Tarjan & Orlin 1991 — **PREPRINT**

> N. E. Young, R. E. Tarjan, and J. B. Orlin. *Faster parametric shortest path and
> minimum-balance algorithms.* Networks, **21**(2):205–221, 1991.
> DOI `10.1002/net.3230210206`; preprint arXiv:cs/0205041.

Not re-verified against the publisher record in this pass. Cited only for "faster
algorithms followed", a claim the preprint's own abstract supports. **Leave at
PREPRINT; do not attribute a specific bound to it in the paper.**

---

## 3. Attack-path and AD security literature

### 3.1 Feillet, Dejax, Gendreau & Gueguen 2004 — **CROSSREF, verified**

> D. Feillet, P. Dejax, M. Gendreau, and C. Gueguen. *An exact algorithm for the
> elementary shortest path problem with resource constraints: application to some
> vehicle routing problems.* Networks, **44**(3):216–229, 2004.
> DOI `10.1002/net.20033`.

Verified: authors, journal, volume 44, issue 3, pages 216–229, 2004, DOI. Indexed
with the subtitle included; the subtitle's first word is lowercase **"application"**
(the draft capitalised it).

**Supports** the label-correcting / dominance framing for resource-constrained
shortest path, and hence the paper's statement that **Pareto dominance on
`(cost, resource)` is the standard rule and cost-only dominance is unsound under a
binding resource bound.** This is the right citation for the correctness
contribution's context and it is correctly used.
**Does not support:** that the specific `(cost, hops)` counterexample under
StealthPath's weight table is in the literature. That counterexample is the paper's
own and is in [01](01_ALGORITHM_CORRECTNESS.md).

### 3.2 Ngo, Guo & Nguyen, IJCAI-25 — **OFFICIAL, verified, with a corrected author initial**

> H. Q. Ngo, M. Guo, and H. X. Nguyen. *Adaptive Wizard for Removing Cross-Tier
> Misconfigurations in Active Directory.* IJCAI-25, Main Track, pp. 7661–7669, 2025.
> DOI `10.24963/ijcai.2025/852`. Extended version arXiv:2505.01028.

IJCAI proceedings page and BibTeX read; pages and DOI confirmed; PDF header shows
7661. **The draft's "D. Ngo" is wrong — the first author is Huy Q. Ngo.** Note a
minor source discrepancy: the IJCAI BibTeX gives the third author as "Nguyen, Hung
X." while the arXiv version gives "Hung Nguyen". Use the proceedings form.

**Supports:** that the defender-side AD attack-graph literature is active and works
on *removing* misconfigurations. **Does not support** any claim about attacker-side
cost-minimising route choice, and must not be cited as solving the same optimisation
problem.

### 3.3 Guo, Li, Neumann, Neumann & Nguyen, AAAI-22 — **upgraded to OFFICIAL**

> M. Guo, J. Li, A. Neumann, F. Neumann, and H. Nguyen. *Practical Fixed-Parameter
> Algorithms for Defending Active Directory Style Attack Graphs.* AAAI-22,
> **36**(9):9360–9367. DOI `10.1609/aaai.v36i9.21167`. Preprint arXiv:2112.13175.

Proceedings record read: volume 36, issue 9, pages 9360–9367, five authors as listed
(Aneta and Frank Neumann, Adelaide). The paper formulates **shortest-path edge
interdiction** as a Stackelberg game, proves W[1]-hardness in the defender's budget
even at constant path length, and gives FPT algorithms plus a GCN heuristic.

**Supports** two statements the paper genuinely needs:
1. The defender's AD problem is **edge interdiction**, i.e. the *dual* of the
   attacker's routing problem StealthPath studies — the cleanest available
   differentiation sentence.
2. Its own empirical observation that practical AD attack graphs have **small maximum
   attack path length** and are structurally close to trees. StealthPath's census
   independently finds a **maximum of 9 hops** across all 426,384 pairs, so this is
   external corroboration of a structural property the paper relies on, from a
   different research group on different graphs. **Use it.** It is the strongest
   external support in the bibliography and the draft does not exploit it.

**Does not support:** anything about history-dependent cost or detection weighting.

### 3.4 Youssef, Badr & Abo-alian 2026 — **downgraded to INDEX**

> *A cascaded probabilistic framework for stealth-aware MITRE ATT&CK path prediction
> in active directory adversary emulation.* Scientific Reports, 2026.
> DOI `10.1038/s41598-026-71934-z`.

The DOI resolves in secondary indexes to that title, with authors Youssef, Badr and
Abo-alian and an online date of 13 October 2026. **But both corroborating sources
are secondary** — an ACM "cited-by" entry and an automated literature-scan log — and
the publisher page was **not read**. Volume/article numbering could not be confirmed
and the draft's "16(1):32052" is **unverified**.

**Action.** Downgrade to INDEX. Cite it **only** for the existence of
stealth-aware AD path *prediction* work, in one sentence, with no method
description, no volume/article number, and no comparison of results.
**Specifically do not claim** it uses beam search (a previously corrected error), and
**do not claim** it solves the same optimisation problem — prediction of likely
attacker paths and exact minimisation of a history-dependent detection cost are
different problems, and asserting otherwise from an unread paper is exactly the
overclaim this audit exists to prevent.

**`TODO(author), blocking:** read the publisher page at
`doi.org/10.1038/s41598-026-71934-z`, confirm title, authors, volume and article
number, and either upgrade the entry or remove the differentiation sentence that
depends on it.*

### 3.5 Akwo, Zhang, Yu & Zhang — **UNRESOLVED; must be dropped or re-sourced**

> *Detecting and preventing lateral movement and privilege escalation attacks within
> Microsoft Active Directory.* Computers & Security, 173:105206.
> DOI `10.1016/j.cose.2026.105206`.

**Could not be located.** A targeted search returned no publisher page, no abstract,
no index record — only unrelated vendor material. The full text was already unread
when the entry was created, and now even the bibliographic record is unconfirmed.

**The exact unresolved claim:** that there exists a peer-reviewed article with this
title, in *Computers & Security* volume 173, article 105206, by these four authors,
whose scope is **remediation rather than attacker-side planning**, and which
introduces a framework named **VACIR**.

**Action — one of:**
1. Resolve the DOI at the publisher and reinstate with the verified record; or
2. **remove the entry and the sentence it supports.** The related-work paragraph
   does not depend on it: §3.2 and §3.3 already establish the defender-side /
   remediation strand with two OFFICIAL-level references.

Option 2 is recommended. An unverifiable citation in a paper about reproducibility is
a disproportionate risk for a sentence that two verified references already cover.

### 3.6 Sarraute, Buffet & Hoffmann — **PREPRINT**

> *POMDPs make better hackers: accounting for uncertainty in penetration testing.*
> arXiv:1307.8182.

Preprint only; the draft's "2012" should be checked against the AAAI-12 version if
that is the intended citation. Cited for the framing that attacker planning under
uncertainty is a decision problem — which the preprint supports. **Do not cite it as
solving StealthPath's problem**: it models uncertainty about state, not a
history-dependent deterministic cost.

### 3.7 Goel, Ward-Graham, Neumann, Neumann, Nguyen & Guo, GECCO 2022 — **INDEX**

Not re-verified in this pass. Cited only as part of the defender-side strand, which
§3.3 already carries at OFFICIAL level. **Either verify or drop** — it is doing no
independent work in the argument.

---

## 4. Non-paper sources — the four that are still blocking

These are the references a reviewer in this area will know by heart, and all four are
unresolved. Each needs a specific, small action.

| Source | What the repo actually has | What is missing | Action |
|---|---|---|---|
| **MITRE ATT&CK** | 14 of 23 sourced weights carry a technique ID (e.g. `T1003.006`) | **No release version anywhere in the repository.** Verified by search across `stealthpath/`, `docs/` and `tools/`: no version string, no `ATTACK_VERSION` constant, nothing in the weight records. | Cite a **specific versioned release** with an access date. The technique IDs used are stable, so this is a bibliographic fix, not a re-sourcing exercise. |
| **SigmaHQ** | `source` fields name **exact rule file paths**, e.g. `rules/windows/builtin/security/win_security_ad_replication_non_machine_account.yml` | **No repository revision.** Rule paths and selection logic change between revisions, so a named rule without a revision is not reproducible. | Record the commit SHA or release tag the rules were read at and cite it. Rule *names* are already pinned in the artifact, which is more than most papers do — the revision is the only gap. |
| **BloodHound** | The parser (`dashboard/bloodhound_parser.py`) is validated against vendored CE collector exports by `tools/validate_parser.py` | No citable reference. The earlier manuscript used a bare repository URL. | Cite a **versioned, archived release** (or the published paper if citing the tool's design). A bare URL must not ship. |
| **GOADv2** | The collection is cited by **SHA-256** (`3c1bef97…`), which is stronger than a version string | No citation for the lab itself. | Cite the lab by **versioned release and access date**, keeping the SHA-256 alongside. |

---

## 5. Differentiation — what the paper may and may not claim

The aim is accurate differentiation, not novelty inflation. Based only on what is
verified above:

**May claim.**

- The parametric-shortest-path literature (§2) establishes that affine-in-a-parameter
  shortest path is a solved framework. **StealthPath's certificate is an
  instantiation of it**, and its contribution is the *application* to a
  history-dependent detection cost on an identity graph plus the empirical study —
  not the algebra.
- The RCSP literature (§3.1) establishes the dominance rule. StealthPath's
  contribution there is narrow and concrete: a **counterexample under its own weight
  table** showing cost-only dominance is unsound when the hop bound binds, plus
  regression tests. That is a correctness fix, and should be presented at that size.
- The AD attack-graph literature it can verify (§3.2, §3.3) is **defender-side**:
  removing misconfigurations, interdicting edges. StealthPath is **attacker-side
  routing under a detection cost**. This is the honest differentiation and it rests
  on two OFFICIAL references.
- Guo et al. independently report that practical AD attack graphs have small maximum
  path length; the census's **9-hop maximum over 426,384 pairs** corroborates it.

**May not claim.**

- "First to …" anything. No exhaustive prior-art search was done, and this audit was
  not one.
- That the stealth-aware prediction work (§3.4) solves the same problem, or that
  StealthPath outperforms it. The paper is unread; the problems differ; no comparison
  is possible.
- That the certificate is a new theorem or a general contribution to parametric
  shortest path.
- Anything resting on §3.5, which is unresolved.
- That the detection model is validated against real SOC data. Nothing in the
  bibliography supports that, and §2.2 of [09](09_MANUSCRIPT_EVIDENCE_AUDIT.md)
  shows 18 of 23 sourced weights have a `NONE_FOUND` telemetry half.

---

## 6. Final reference list status

| # | Entry | Level | Ship? |
|---|---|---|---|
| 1 | Karp & Orlin 1981 | CROSSREF ×2 catalogues | ✅ |
| 2 | Young, Tarjan & Orlin 1991 | PREPRINT | ✅ (no specific bound attributed) |
| 3 | Chakraborty, Fischer, Lachish & Yuster 2010 | **OFFICIAL** | ✅ |
| 4 | Feillet, Dejax, Gendreau & Gueguen 2004 | CROSSREF | ✅ (fix subtitle case) |
| 5 | Youssef, Badr & Abo-alian 2026 | **INDEX** (downgraded) | ⚠️ one sentence only, no vol/article |
| 6 | Abo-alian, Youssef & Badr 2025 | CROSSREF | ✅ (fix initials) |
| 7 | Sarraute, Buffet & Hoffmann | PREPRINT | ✅ (framing only) |
| 8 | Ngo, Guo & Nguyen IJCAI-25 | **OFFICIAL** | ✅ (fix "D." → "H. Q.") |
| 9 | Akwo, Zhang, Yu & Zhang | **UNRESOLVED** | ❌ **drop or re-source** |
| 10 | Goel et al. GECCO 2022 | INDEX | ⚠️ verify or drop |
| 11 | Guo et al. AAAI-22 | **OFFICIAL** (upgraded) | ✅ **and use it more** |
| 12 | MITRE ATT&CK | unresolved version | ❌ `TODO(author)` |
| 13 | SigmaHQ | unresolved revision | ❌ `TODO(author)` |
| 14 | BloodHound | no citable release | ❌ `TODO(author)` |
| 15 | GOADv2 | no citable release | ❌ `TODO(author)` |

**Six of fifteen entries are not yet shippable.** Five are small bibliographic
actions; one (#9) is a decision to drop a sentence. None requires new research.
