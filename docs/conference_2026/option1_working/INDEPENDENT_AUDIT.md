# Independent audit of `paper_r4/main.tex`

Auditor scope: read-only, static. No file other than this one was created or changed. Numbers
were recomputed from `census_pairs.csv.gz` and every `robustness/<id>/pairs.csv.gz`, which is
426,384 rows each, using Python 3.13 with csv and gzip. They were also read from
`census_summary.json`, `tier1_cross_scenario.json`, the per-scenario `summary.json`,
`TIER1_RESULTS.md`, `P1_MEMORY_PROBE_RESULTS.md`, `17C` and r3.

## 1. Summary verdict

**The numbers are sound. Disclosure and wording are not yet acceptable. Blocking issues: 1.**

- Every recomputable number in `main.tex` matches the raw evidence. The census numbers
  check out: 84, 2,637, 423,747, 301,518 (70.7 %), the strata 47/37, the k-grid
  31/58/84/90/94, 5 principals, 24 edges, SQL_SVC 46, and the 18-switch edge (21.4 %). So do
  all nine Tier 1 rows (N, persisted, new, mechanism, certified = 426,384 − N), 35 in all
  eight, 498 instances, and 21/32/11.
- No numeric discrepancy was found. The one blocking issue is a missing disclosure that
  contradicts a sentence in the paper.
- **The disclosure.** `17C` §7.2 measured that the census's single k* = 1 switch
  (configuration 7000, SQL_SVC) exists only because of the k = 1 tie-break anchor. Over all
  co-optimal anchors, the census count lies in **[83, 91]**. `main.tex` never mentions this.
  It also asserts the opposite (L181–182, "a route change can never be a tie-break
  artifact").

## 2. Numeric claims

R = recomputed from pairs CSV; S = read from summary/cross-scenario JSON; C = carried from r3 or its matrix (not recomputable from these files).

| Line(s) | Claim | Status | Evidence |
|---|---|---|---|
| 37, 53, 212 | 17,766 × 24 = 426,384; none infeasible | VERIFIED (R) | 17,766 configs, 24 entries, 0 infeasible |
| 39, 84, 282 | 84 switches over k∈(1,2]; 0.0197 % | VERIFIED (R) | 84/426,384 = 1.970e-4 |
| 39, 86, 287 | static optimum moves in 2,637 | VERIFIED (R) | `static_change_vs_baseline` = 2,637 |
| 40, 288 | all 84 among the 2,637; 423,747 unmoved, none switch | VERIFIED (R) | 84/84; 426,384 − 2,637 = 423,747 |
| 40–41, 294 | every switch ΔR<0 | VERIFIED (R) | max dR = −0.3 |
| 41–42 | none where static optimum has R=0 | VERIFIED as stored; **wording problem** | R1 = 0 on 0 switches, but config 7000 has an R = 0 co-optimum (`17C` §7.2). See W1. |
| 42, 306 | screen fires 70.7 % (301,518), 0 switch | VERIFIED (R) | R1 = 0 on 301,518 |
| 44, 370, 521 | count 38–84 across eight scenarios | VERIFIED (R) | J2a/J2b 38 … A3 84 |
| 45, 376 | P1 removes 25 of 84 | VERIFIED (R) | P1 = 59, persisted 59, new 0 |
| 46, 90, 384 | mechanism in 498/498 instances | VERIFIED (R) | 79+73+73+84+59+54+38+38 = 498, all three parts hold |
| 48, 94, 402, 525 | 0 false-invariant over 3,837,456 | VERIFIED (R,S) | 9 × 426,384; certified + N = 426,384 in every scenario; reference 0 disagreements |
| 49–50, 363, 392–394 | A4a 17,756 switches; 44 on moved static | VERIFIED (R,S) | mech(1,2) = 17,756; static-moved = 44 |
| 71 | 801,792 states | VERIFIED (C) | r3 §8, 783 × 2¹⁰ |
| 114, 197 | max 9 hops | VERIFIED (R) | max k1_hops = kK_hops = 9 |
| 145–146, 479–482 | 35 weights, 23 sourced, 14 ATT&CK, 18 one-half empty; 12 unsourced, 2 with edges | VERIFIED (C + code) | `risk.unsourced()` returns 12 of 35 on the current working tree; 14 and 18 from r3. Note: `risk.py` has uncommitted edits and project CLAUDE.md still says "22 of 35". |
| 149 | 10 categories | VERIFIED (C) | r3 |
| 188–195 | 5.80 / 4.66 / 12.30 counterexample | VERIFIED (C, arithmetic) | 5.5+0.3; 0.3+4.0+0.36; 5.5+0.3+6.5 |
| 203–207 | 783 nodes, 5,825 rels, 5,608 walkable, 4,687 (83.6 %), 8 targets, 24 vs 22 | VERIFIED (C) | r3 §8; 4,687/5,608 = 83.58 %. The 93.9 % used by the dashboard is a different view (4,991 edges), so the two do not conflict. |
| 210–211 | 658 frame edges, 27 other types | VERIFIED (R,S) | 658 edges, 28 costable types |
| 225 | protocol hash d6b78678… | VERIFIED (C) | r3 §13 |
| 271–272 | 6,768-solve probe, no route lost | VERIFIED (S) | `P1_MEMORY_PROBE_RESULTS.md` §2 |
| 277 | 17 of 24 R = 0 | VERIFIED (S) | TIER1 §3 |
| 279 | 1.99 h | VERIFIED (S) | 7,168.02 s |
| 283 | 94 at k = 5; nested | VERIFIED (R) | 0 non-nested rows in census |
| 284 | no ties | VERIFIED (R); **wording problem** | tie = 0 in all 10 runs, but 123,577 pairs have co-optimal type sequences. See W1. |
| 292 | equally sensitive within 3.2 % | UNVERIFIABLE-HERE | carried from r3 §9.3 (2,553 vs 2,637); not in the pair CSV columns |
| 295–296 | ΔB ∈ [0, 2.5]; k* ≤ 1.667 | VERIFIED (R) | dB 0.0–2.5; k* max 1.666667 |
| 299–300 | 5/24 principals, 24/658 edges, SQL_SVC 46 | VERIFIED (R) | |
| 313–314 | 0 of 423,932 (implemented); 20 of 424,440 (preregistered) | 423,932 VERIFIED (S); 20/424,440 VERIFIED (C) | `by_edge_on_baseline_route`; r3 §9.5 |
| 318–325 | positive control 84/84; 426,300 × 2 = 852,600; 10 certified switch above at k* 2.5/4.0 | VERIFIED (R + C) | 10 certified rows switch at k = 3 or 5 (6 at both, 4 at 5 only). The k* values cannot be recomputed from the CSV (dB = dR = 0 at K = 2); they come from the R3 matrix L51. |
| 321 | earlier reference detected 0/84 | UNVERIFIABLE-HERE | r3 narrative only |
| Table L353–363 | all rows | VERIFIED (R) | class strings match `summary.json` |
| 332–333 | A2a = A2b for k ≥ 1.5; J2a = J2b at every k | VERIFIED (R) | A2a 10 vs A2b 25 at 1.2, equal afterwards |
| 371 | ≤ 1.97 × 10⁻⁴; nested in every scenario | VERIFIED (R; nesting S) | census nesting recomputed; other scenarios from the TIER1 "nested" column |
| 373–374 | excess anchor-sensitive 0 | VERIFIED (S) | `P1/summary.json` |
| 378–380 | 32 unsourced, 21 degenerate, 0 survive A2, 11 persist | VERIFIED (R) | unsourced new types: CanRDP 19, CanPSRemote 2, WriteAccountRestrictions 7, AddKeyCredentialLink 2, WriteSPN 2 = 32. The 21 lost under A2a/A2b are exactly the CanRDP and CanPSRemote cases. |
| 389–390 | within 35–37; across 47 → 3; 35 persist in all eight | VERIFIED (R) | "fall from 47 to 3" is a range, not monotone (see N3) |
| 396–397 | A4a 17,840 changed, 17,826 anchor-sensitive | VERIFIED (S) | gate_E 17,840; TIER1 §3 |
| 419–421 | p = 0.064, 24 discordant (7/17), CI [−2.8, +26.4] × 10⁻⁵ | VERIFIED (S) | p = 0.0639; CI [−2.81e-5, 2.64e-4] |
| 424–425 | H-B3 83/84; one k* = 1 | VERIFIED (R,S) | `k_star_inside_interval` 83 |
| 428–430 | [0.0084, 0.0338] %; crossed [0.0009, 0.0558] % | VERIFIED (S); crossed (C) | cluster_bootstrap_95; r3 §10 |
| 489–490 | 54.8 %, 21.4 % | VERIFIED (R) | 46/84, 18/84 |
| 499–500 | DC objects add 3 targets | VERIFIED (C) | r3 §8 |
| 513 | Python 3.13.11, Windows 11 | VERIFIED for Tier 1 (S); **not for the census** | census env is Python 3.12.10 (`census_summary.json`). See N4. |

## 3. Wording findings (protocol §11 and 17C)

- **W1 (blocking): tie-break and anchor dependence is undisclosed and contradicted.**
  - `17C` §7.2 measured three things:
    - 123,577 pairs (29.0 %) have several distinct co-optimal k = 1 type sequences;
    - on 8 of them the co-optima differ in R;
    - the census switch at configuration 7000 (SQL_SVC, k* = 1.0, H-B3's literal miss) is
      an artifact of the anchor, which puts the primary count in [83, 91] over all anchor
      choices.
  - `17C` says this was referred "for the r4 decision". `main.tex` does not report it, and
    three places contradict or omit it:
    - L181–182: "a route change can never be a tie-break artifact".
    - L284: "There are no ties, so … a route change and a cost change coincide."
    - Abstract L41 and Finding 3: "none occurs where the static optimum has R = 0". This
      holds only for the *production-anchored* optimum, because config 7000 has an R = 0
      co-optimum.
  - L424–425 present the k* = 1 case as a boundary technicality without saying it is a
    k = 1 tie.
- **W2 (should-fix): Finding 7 / A4a.** The permitted reading is used (L395–396), and the
  framing correctly says "not a model of any defender". However, 17,826 of 17,840 A4a changed
  classifications are anchor-sensitive. The "history term selects the route by itself"
  sentence should say that under flat weights these are largely selections among
  co-optimal static routes.
- **W3 (should-fix): Discussion L459–460 overreaches.** "a property of weights that carry a
  static signal, not a property of the graph" generalises from a single stress scenario on
  one graph. Make it conditional ("in A4a, …").
- **W4 (should-fix): L448–449 says "when, essentially only when".** This is ungrammatical and
  claims sufficiency. The three conditions are observed *necessary* conditions: 124,866 cases
  have R > 0, 2,637 static moves occur, and only 84 switches. Rephrase as "only when … (the
  three conditions are necessary in this census, not sufficient)".
- **Compliant:**
  - "robust" appears only as a disclaimer (L99, L369).
  - "not invariant" is stated (L44, L368, L520).
  - The mechanism claim is qualified "under these scenarios and partitions" (L386) and "every
    non-stress scenario" (L457, L522).
  - Weights are never called probabilities (L51, L146–147).
  - One-collection scope appears at L52, L464 and L525.
  - A2 is named a category-peer sourced-weight substitution (L244–245).
  - The 21-of-32 degenerate-band disclosure is present (L378–380).
  - The robustness deviation (reference at k ∈ {1, 2}) is disclosed (L442–445).
- **N1 (nit): title.** "with Weight and Partition Robustness" names a study, but a reader may
  read it as a claim. Consider "Robustness Study" or "Sensitivity to Weights and Partition".
- **N2 (nit): L420.** "(7 against 17)" is ambiguous. Specify: 7 edges within > across, 17
  across > within.

## 4. Limitations (r3 §12 vs r4 L469–501)

All 13 r3 limitations have a counterpart. Limitation 3 is legitimately rewritten for Tier 1
and correctly names the unrun Tier 2 scenarios (A1b, A1c, A4b, P4). These are the substantive
losses:

- **L-a (should-fix).** r3 lim. 3 quantified the switches' dependence on weakly evidenced
  types: **73 of 84 involve a type with no ATT&CK ID and 66 of 84 a type with a NONE_FOUND
  half**. A3 (identical) partly speaks to the NONE_FOUND exposure. Nothing in Tier 1 tests the
  73/84 no-ATT&CK exposure, and r4 dropped it. One clause restores it.
- **L-b (should-fix).** The anchor-dependence limitation from `17C` §7.2 (W1) belongs here as
  well.
- **L-c (nit).**
  - r3 lim. 11's quantification of interior-k coverage (837 solves, 279 pairs) is reduced to
    "sampled". That is acceptable.
  - r3 lim. 13's "would change every route" is dropped.
  - r3 lim. 1's "could differ on a 50,000-object directory" is dropped.
  - None of these losses is material.

## 5. Bibliography

- All 13 entries match r3's reference list in authors, titles, venue, volume, pages and DOI.
  No entry was added.
- `youssef2026` is correctly flagged INDEX-only, and L119–121 attribute no method to it.
- Four `@misc` entries carry `TODO(author)` notes that will print in the bibliography. They
  must be resolved before submission, as r3 requires.
- **Citation support.** L113–114 ("Guo et al. report that practical AD attack paths are
  short") is supported by r3 L1380. The phrase "Our census independently finds a maximum of
  9 hops" is fine as long as it is not read as confirming Guo's claim beyond this graph (nit).
  `sarraute2013` is used for framing only, which is consistent with r3.
- Nit: `sarraute2013` is `@misc` with an arXiv note. Under IEEEtran.bst it renders acceptably.
  `young1991` could add its arXiv preprint, as r3 does. Neither is required.

## 6. LaTeX (static)

- Braces are balanced (241/241). `\begin`/`\end` are balanced (23/23).
- All five `\ref` targets have a matching `\label`: sec:search, sec:dev, fig:k, fig:strata,
  tab:t1.
- All `\cite` keys exist in references.bib.
- Both figure files exist (`figures/fig_switches_vs_k.pdf`, `figures/fig_strata.pdf`).
- No unescaped `_` appears outside math. `SQL\_SVC` and `acl\_abuse` are escaped inside
  `\ttt`.
- Nit: `amsthm` with IEEEtran can warn about `\proof` redefinition. It is harmless, but
  IEEEtran's `IEEEproof` is the house option.
- Nit: the `TODO(author)` author block and bib notes will compile and print.
- No compile-breaking error was found.

## 7. Required fixes, ranked

| # | Severity | Location | Fix |
|---|---|---|---|
| 1 | **Blocking** | L181–182, L284, abstract L41, Finding 3/screen, L424–425, Limitations | Disclose `17C` §7.2. 123,577 pairs have co-optimal k = 1 sequences; on 8 they differ in R; config 7000 (the k* = 1 case) is an anchor artifact; the census count is 84 under the registered anchor and lies in [83, 91] over anchors. Delete or qualify "can never be a tie-break artifact". Say "production-anchored static optimum" where R = 0 is invoked empirically. |
| 2 | Should-fix | L392–397 | State that 17,826 of the 17,840 A4a changes are anchor-sensitive, i.e. largely selection among flat-weight co-optima. |
| 3 | Should-fix | L459–460 | Make the "property of weights, not of the graph" sentence conditional on A4a and this graph. |
| 4 | Should-fix | L448–449 | Fix "when, essentially only when". Frame the three conditions as necessary, not sufficient. |
| 5 | Should-fix | Limitation 4 or 3 | Restore "73/84 switches involve a type without an ATT&CK ID; 66/84 a type with a NONE_FOUND half (the latter partly addressed by A3)". |
| 6 | Nit | L513 | The census ran on Python 3.12.10 and Tier 1 on 3.13.11. Say so. |
| 7 | Nit | L420 | Clarify the direction in "7 against 17". |
| 8 | Nit | L389 | "Across-modal switches range from 3 to 47", not "fall". |
| 9 | Nit | Table L363 | A4a "pers./new" could read 0 / 17,756 rather than "--", since both are computed. |
| 10 | Nit | Title | Consider "Robustness Study" to avoid reading as a claim. |
| 11 | Nit | bib/author | Resolve all `TODO(author)` entries before submission. |
| 12 | Nit | process | `stealthpath/risk.py` has uncommitted edits. Confirm that the weight table digest cited in the reproducibility section matches what the runs verified. Project CLAUDE.md says 22/35 sourced, while the code and paper say 23/35, so update CLAUDE.md. |
