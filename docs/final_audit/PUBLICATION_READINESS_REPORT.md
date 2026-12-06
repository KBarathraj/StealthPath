# Publication readiness report

**Date:** 2026-12-06.
**Reviewed:**
- the r4 manuscript, authoritative;
- the r5 draft (`manuscript_r5/`);
- the Option 2 benchmark;
- the proposed release commits.

**Reviewer stance:** a reviewer for an IEEE or Springer security or AI venue. **No acceptance is predicted and no venue tier is claimed.**

## A. Is the research technically complete?

**Verdict: CONDITIONALLY READY**

Completed and verified:
- the census (426,384 cases), with its mechanism and certificate;
- the Tier 1 robustness study (8 scenarios plus a stress scenario);
- the Option 2 benchmark (852,768 cases, 0 disagreements; S5 measured);
- every registered rule answered, and failed predictions reported (H-B2; E5 half; the companion claim).

**Conditions:**
1. **Release the artifacts the paper's main results rest on** (P-c in `FINAL_RELEASE_MANIFEST.md` §3). Without them the census and robustness results are verifiable only on the author's machine.
2. **S4 portability fix**, if a cross-platform artifact is claimed (`REPRODUCIBILITY_AUDIT.md` §4).
3. **Optional, but a reviewer will ask for it:** time S1 with the same reverse-reachability filter A\* gets. That would separate pruning from guidance before any "A\* is faster" sentence goes beyond "on this graph".

Nothing technical is missing for the **claims the paper actually makes**. The open items concern verifiability and scope, not correctness.

## B. Is the manuscript suitable for journal submission?

**Verdict: MAJOR REVISION REQUIRED** for a journal. For a conference or workshop track that values characterisation and negative results, **CONDITIONALLY READY** once the §B.3 items are done.

### B.1 Assessment by criterion

| criterion | assessment |
|---|---|
| Novelty | **Limited.** The model (category-repeat multiplier) appears new, as far as a targeted search found. The mathematics (affine cost, screen, certificate) and all algorithms are known, and the paper says so. The contribution is an empirical characterisation, not a method |
| Technical depth | Adequate for a conference paper. Exhaustive enumeration, an exact search with a soundness fix, a certificate, and preregistered robustness. A journal would expect a second dataset or a theoretical result beyond the two-line screen |
| Mathematical correctness | **Verified.** The equations match the implementation, and the screen and certificate proofs are correct (`RESEARCH_CONTRIBUTION_AUDIT.md` §2) |
| Experimental fairness | **Sound** (`ALGORITHM_COMPARISON_AUDIT.md`). Same objective, instances, cap and ground truth. Qualifications: correlated cases; A\*'s pruning not separated; the S5 verdict depends on the registered amortisation |
| Baseline selection | Appropriate for the question. B1 (hop count, as in BloodHound) and B2 (static weights) are the right contrasts. No external tool is compared, but none solves this objective |
| Reproducibility | Strong for the benchmark: hash-pinned, clean-clone validated in both line-ending modes. **Weak for the census and robustness results until P-c is released.** Windows-only for S4 |
| Literature coverage | Thin for a journal: 13 references in r4, 17 in r5. A systematic search on stealth- and detection-aware attack paths and RL for AD is still owed |
| Results interpretation | Careful. Negative results are reported as negative; no generalisation is made beyond one collection |
| Limitations | Thorough (14 items in r4, 15 in r5) |
| Writing quality | Clear and precise, but dense. The abstract (358 words in r5) is long for most venues. Never compiled, so layout is unknown |
| Research significance | **Modest.** One lab collection (GOADv2, 783 nodes); weights proposed rather than calibrated; a small effect (0.02% of cases). Its practical message is actionable: check $R$ on the static route, and if $R = 0$ the static route is provably optimal. Its significance hinges on generality, which it cannot show |

### B.2 Why "major revision" for a journal

1. **One graph.** Every result describes one lab collection. A journal reviewer will ask for at least one more directory, or synthetic families whose edge mix is validated against real AD. The project's own `random_ad` generator is documented as inverted against real AD, so it cannot stand in.
2. **Uncalibrated weights.** 12 of 35 weights are unsourced, 18 of 23 sourced weights rest on one-sided telemetry, and 83.6% of walkable edges share one weight. The data cannot show that detection-aware routing helps in practice, and the paper correctly does not claim that it does.
3. **Literature:** see B.1.
4. **Never compiled; author and venue metadata missing.**

### B.3 Minimum before any submission

1. Compile r4 or r5 on Overleaf; fix layout; measure pages against the venue limit.
2. Author block, availability statement, and versioned tool and data citations.
3. Release P-c, or narrow the Reproducibility section.
4. Systematic related-work search; keep the novelty sentence hedged.
5. Decide r4 (benchmark as a supplementary artifact) or r5 (benchmark as a short subsection). Both are defensible; r5 strengthens C3.

## C. What the evidence does and does not support

**Supported:**
- the census count with its anchor range;
- the mechanism under the tested scenarios;
- the non-robust count;
- 0 false-invariant certifications;
- four-way exact agreement on 852,768 cases;
- A\* fastest on this graph;
- tabular Q-learning dominated on this graph, with replay matched by route reuse (post hoc).

**Not supported, and not claimed by r4 or r5:**
- any claim about AD in general;
- calibrated detection;
- a practical advantage of detection-aware routing;
- RL inferiority in general;
- algorithmic novelty.

## Update 2026-12-06: after the five-commit release

- **Condition A1 is met.** The census and Tier 1 artifacts are released (P-c) and checked on a clean clone. Their counts are recomputed from raw per-pair rows, and a prefix of each is re-run byte-identically. The full runs were not repeated.
- **Condition A2 still stands.** S4 imports a Windows-only library.
- **Condition A3 still stands.** S1 with the same reachability filter is not measured. r5 now states this as limitation 16.
- **Manuscript.** r5 has 17 limitations. Its README lists the remaining pre-submission items:
  - authors and affiliation;
  - the GOADv2 version and retrieval date;
  - versioned ATT&CK, SigmaHQ and BloodHound references;
  - full-text access to references verified only from metadata or abstract;
  - compilation.
- **The verdicts are unchanged.** A: CONDITIONALLY READY. B: MAJOR REVISION REQUIRED for a journal; CONDITIONALLY READY for a conference or workshop, once compiled and the TODOs are resolved.
