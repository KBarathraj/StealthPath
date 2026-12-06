# Final release manifest

**Date:** 2026-12-06.

**Base:** `ae96b84` ("Prepare StealthPath for mentor demo"). This release adds five commits, local only. **Nothing was pushed.**

This manifest replaces the three-commit proposal it held before. It lists every path in the final tree, its blob, the commit that last set it, and its purpose (§6). It also lists what was left out, and why (§4).

## 1. The five commits

| # | commit | tree | adds | modifies | bytes written | content |
|---|---|---|---:|---:|---:|---|
| 1 | P-a `baa303176f36` | `f689788d…` | 2 | 9 | 212,359 | `SyncLAPSPassword` sourced; exact search made sound under a hop cap; snapshots, H5/H6 artifact, regression tests, inventory; `.gitattributes` |
| 2 | P-b `1a94996293de` | `e45aa03b…` | 20 | 0 | 2,721,455 | census and robustness frame: preregistrations 03 / 17 / 17C / 17E; `scenarios_v1.json`; `partitions_v1.json` (`4c377aed…`, supplemental provenance entry); census outputs; tie bounds; `certificate.py`; `tools/robustness/` |
| 3 | B `c9d9f9a956b6` | `48f5b244…` | 49 | 1 | 6,610,217 | the preregistered solver benchmark: code, tests, preregistration and clarification, `run1` outputs, logs, manifests, checksums, report, related-work verification, supplemental manifest |
| 4 | P-c `59a45dd08511` | `1a5d5c1d…` | 128 | 2 | 57,440,245 | census and Tier 1: harnesses, raw outputs, summaries, gate records, figures, non-switch validation, tests, `CENSUS_TIER1_SHA256SUMS.txt` (117 digests), verifier and smoke test, reproducibility guide |
| 5 | D | this commit | 67 | 0 | about 1.2 MB | r4 (protected, unedited), r4 checkpoint, r4 working copy, drafts r0–r3, mentor review, r5 candidate and README, paper-version guide, citation and evidence audits, dominance audit, `docs/final_audit/` |

**The final tree has 345 paths, about 71 MB.** The largest file is `results/conference_2026/census_raw.jsonl` at 7.5 MB. Every file is below GitHub's 50 MB warning and 100 MB limit, and no Git LFS is used.

- **Author:** the repository's configured identity.
- **Commit messages:** no AI co-author trailer.
- **Dates:** fixed, 2026-12-06 18:00–18:04 +05:30.
- **D's own hash** cannot appear in its own content; `git log` gives it.

**Deviations preserved, not hidden:**
- `run1` instead of the registered `run2`, with the C3/C4 rerun;
- C2 partly at BelowNormal priority;
- the `summarize.py` UTF-8 fix (registered `6e43f8a9…`, executed `b983e5aa…`, both recorded);
- the post-hoc route-reuse control;
- the paused Tier 1 P1 attempt and the aborted P1 memory probe, both kept.

The registered preregistration hash is unchanged.

## 2. Validation

Each step was run on fresh `--no-local` clones, under both `core.autocrlf=true` and `false`. The commits are byte-identical to those validated: same trees, messages, author and dates.

| gate | result |
|---|---|
| working tree after checkout | clean, both modes |
| full suite at P-c and at D | **497 passed, 17 skipped**, both modes |
| prerequisites alone (P-a; P-a + P-b) | 333 passed, 17 skipped each |
| benchmark tests | 54 passed |
| P-c and hop-cap tests | 130 passed, 3 skipped |
| frozen inputs (`verify_frozen`) | 11 / 11 |
| preregistration digests 18, 17, 17C, 17E | OK |
| benchmark `RESULTS_SHA256SUMS.txt` | 30 / 30 |
| benchmark `CODE_SHA256SUMS.txt` | 17 / 19. The two documented exceptions are `summarize.py` (the registered digest is kept) and one unchanged baseline per mode, by line endings only |
| `SUPPLEMENTAL_MANIFEST.md` | 3 / 3 |
| benchmark recomputation (C0 48 cases, C1 144 cases; summary rerun) | 0 mismatches; `summary.json` and `comparison_tables.md` byte-identical |
| census / Tier 1 (`verify_census_tier1.py`) | 117 / 117 digests; r4's 15 census checks and the Tier 1 cross-scenario table recomputed from the pair files |
| census / Tier 1 prefix re-run (`smoke_census_tier1.py`) | 250 census configurations (6,000 rows, 2 switches) and Gate F's 100 A1a configurations, byte-identical |
| r4 checkpoint | 11 / 11; `main.tex` `8e2f345d…`, zip `25fbf3ac…` |
| r5 lint | 28 begin/end pairs, braces balanced, no control characters, no missing citations or labels. **Not compiled** |
| `git diff --check` (CR at EOL allowed) | clean. The only flags without that allowance are the CRLF line endings preserved in byte-exact, hash-cited files |
| secrets / private paths in all 275 changed paths | no keys, tokens or credential assignments; no home paths, e-mail addresses or AI co-author trailers |

**Why 497/17 here but 558/2 in the working tree.** The working tree collects 46 tests from files outside the release:
- `test_transfer_q.py`, 23;
- `test_provenance.py`, 11;
- `test_synthetic_training.py`, 11;
- one case from the untracked `dashboard/transfer_view.py`.

15 tests skip only in a clone, because their inputs are deliberately unpublished:
- `goad_graph_perturbed.json`: `test_dashboard_numbers` 5, `test_h5_h6_runner` 5, `test_exact_history_hop_cap` 3;
- the gitignored write-ups: `test_reported_figures` 2.

The other 2 skips are by design (`test_stage3_properties`).

**What the checks do not cover.** None of these were re-run in a clean clone:
- the full census;
- the nine Tier 1 scenarios;
- gates B–F;
- the full benchmark.

Their complete outputs are committed and checksummed. The central counts are recomputed from raw rows, and prefixes are re-run byte-identically. So the central claims are **verifiable and partly re-executed**, not fully re-executed.

## 3. Limitations that travel with the release

- One GOADv2 graph (783 nodes); no second organisation.
- The weights are modelled, not calibrated.
- The perturbations are correlated: 99.46% of benchmark optima equal the unperturbed ones.
- The A\* speedup is largely reverse-reachability pruning.
- The Q-learning verdict holds at the registered 200-query amortisation; the break-even is about 600.
- Every solver shares the same modelling assumptions.
- S4 is Windows-only (`ctypes.WinDLL` in `p1_probe.py`, cited by digest, not patched).
- On P-b or B checked out alone under `autocrlf=true`, `stealthpath/analysis/certificate.py` checks out with CRLF; P-c's `.gitattributes` fixes this from P-c on.
- r5 still has open TODOs: authors, affiliation, GOADv2 version, versioned ATT&CK / SigmaHQ / BloodHound references, and full-text verification of citations.

## 4. Excluded, and why

| path | reason |
|---|---|
| `CLAUDE.md`, `AGENTS.md`, `.claude/settings.local.json`, `graphify-out/` | local AI working notes and tool state; not research material |
| the session scratchpad, agent hand-off material, release-planning drafts (`docs/conference_2026/option2_benchmark/DEPENDENCY_AUDIT_AND_COMMIT_PLAN.md`) | internal release mechanics; references local paths and the unpublished `CLAUDE.md` |
| `results/conference_2026/census_run.log`, `robustness/P1_MEMORY_PROBE_aborted_run1/stdout_traceback.txt`, `robustness_execution/{pre,post}_pytest*.txt`, `*_git_status*.txt` | machine logs with local paths; digests listed in `CENSUS_TIER1_REPRODUCIBILITY.md` |
| `results/conference_2026/benchmark/run1/interrupted_c34_20261205/` | incomplete outputs of the interrupted C3/C4 attempt; digests in the benchmark report §8 |
| `docs/conference_2026/00_`, `05_`, `07_`, `08_` | project reconnaissance, venue shortlist, readiness planning and the H5/H6 provenance work log. Internal planning that directs edits to the unpublished `CLAUDE.md`; not needed to reproduce anything |
| `docs/audit_2026-11/` except `14_EXACT_SEARCH_DOMINANCE_AUDIT.md` | earlier review series, outside this release's scope. File 14 is included because `exact_history.py` cites it |
| `data/goad_graph_perturbed.json`, the gitignored write-ups (`abstract.md`, `findings.md`, `stage*` docs) | gitignored by the project's 2026-09-27 decision; the tests that need them skip |
| `stealthpath/provenance.py`, `tests/test_provenance.py`, `tests/test_transfer_q.py`, `tests/test_synthetic_training.py`, `dashboard/transfer_view.py` | uncommitted app and H5/H6-provenance work, unrelated to the paper |
| **user edits, unstaged and untouched:** `DEMO_READINESS.md`, `DEMO_SCRIPT.md`, `README.md`, `dashboard/app.py`, `dashboard/compute.py`, `dashboard/rl_upload.py`, `docs/handoff.md`, `docs/scope_minimum.md`, `tools/run_h5_h6.py` | unrelated web-app and demo changes; left exactly as they were |

## 5. Already published in `ae96b84`, flagged, not changed

Rewriting published history is out of scope, so these stay as they are:
- `.claude/launch.json`: AI coding-tool launch config.
- `docs/handoff.md`: hand-off note pointing to the unpublished `CLAUDE.md`. It has uncommitted user edits.
- `DEMO_READINESS.md`: contains a home-directory path. It has uncommitted user edits.
- `DEMO_SCRIPT.md`.

A later cleanup commit by the author can remove or redact them.

Several published audit documents, including r4's own `INDEPENDENT_AUDIT.md`, mention `CLAUDE.md` by name. These are references only, and r4's files are kept byte-identical.

## 6. Every path in the final tree

"set by" is the commit that last wrote the path. `.gitattributes` and `tests/test_inventory.json` are written by more than one commit, so each shows its last writer. Blobs are abbreviated to 12 hex digits; `git ls-tree -r HEAD` gives them in full.

| path | blob | bytes | set by | purpose |
|---|---|---:|---|---|
| `.claude/launch.json` | `6d0a11135af6` | 359 | base `ae96b84` | project file (unchanged from base) |
| `.gitattributes` | `7af36a149ef0` | 3,400 | P-c (modified) | byte-exact storage rules for every hash-cited file |
| `.gitignore` | `b67d402272bc` | 2,505 | base `ae96b84` | project file (unchanged from base) |
| `.streamlit/config.toml` | `efc41fe76417` | 218 | base `ae96b84` | project file (unchanged from base) |
| `DEMO_READINESS.md` | `0c5c5901b117` | 7,168 | base `ae96b84` | project file (unchanged from base) |
| `DEMO_SCRIPT.md` | `b31ec78ea4be` | 4,300 | base `ae96b84` | project file (unchanged from base) |
| `README.md` | `539ece7f480e` | 10,067 | base `ae96b84` | project file (unchanged from base) |
| `dashboard/__init__.py` | `a00ef177d475` | 83 | base `ae96b84` | web app |
| `dashboard/app.py` | `56cd44cd6240` | 40,679 | base `ae96b84` | web app |
| `dashboard/bloodhound_parser.py` | `9d6b5be69f63` | 28,014 | base `ae96b84` | web app |
| `dashboard/compute.py` | `02485247cd29` | 31,529 | base `ae96b84` | web app |
| `dashboard/figures.py` | `da82f8d87cd9` | 10,760 | base `ae96b84` | web app |
| `dashboard/ingest.py` | `1d6e194267cd` | 6,172 | base `ae96b84` | web app |
| `dashboard/rl_upload.py` | `6ce8fe4692ef` | 11,752 | base `ae96b84` | web app |
| `dashboard/rl_view.py` | `45abb9542746` | 11,368 | base `ae96b84` | web app |
| `data/collection_provenance.json` | `5c0a104aa96e` | 9,835 | base `ae96b84` | frozen collection / collector ground truth (hash-cited) |
| `data/goad_graph.json` | `283739b3778f` | 1,994,456 | base `ae96b84` | frozen collection / collector ground truth (hash-cited) |
| `data/raw_collection/ESSOS_20240410083816_BloodHound-2.3.3.zip` | `45df02bfc24a` | 32,272 | base `ae96b84` | frozen collection / collector ground truth (hash-cited) |
| `data/raw_collection/NORTH_20240410083414_BloodHound-2.3.3.zip` | `f65d8cf8102c` | 31,595 | base `ae96b84` | frozen collection / collector ground truth (hash-cited) |
| `data/raw_collection/SEVENKINGDOMS_20240410083609_BloodHound-2.3.3.zip` | `f4e0aba42646` | 32,150 | base `ae96b84` | frozen collection / collector ground truth (hash-cited) |
| `docs/audit_2026-11/14_EXACT_SEARCH_DOMINANCE_AUDIT.md` | `8e7e249aa63a` | 19,218 | D (added) | dominance audit cited by exact_history.py |
| `docs/conference_2026/01_ALGORITHM_CORRECTNESS.md` | `e9089e126097` | 10,293 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/02_OPTIMALITY_CERTIFICATE.md` | `4de46772f087` | 11,164 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/03_BOUNDARY_PREREGISTRATION.md` | `d1da6d1be061` | 20,944 | P-b (added) | preregistration / protocol / review |
| `docs/conference_2026/04_BOUNDARY_EXPERIMENT_RESULTS.md` | `9890743cd03c` | 27,681 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/06_RELATED_WORK_AND_CONTRIBUTION.md` | `f968d2dbd072` | 14,253 | D (added) | preregistration / protocol / review |
| `docs/conference_2026/09_MANUSCRIPT_EVIDENCE_AUDIT.md` | `1bb934fc199c` | 25,641 | D (added) | preregistration / protocol / review |
| `docs/conference_2026/10_STATISTICAL_REVIEW.md` | `ddfec59df770` | 20,138 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/11_SCREENING_CRITERION_REVIEW.md` | `d6d11cdac739` | 13,451 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/12_CITATION_AND_RELATED_WORK_AUDIT.md` | `1f92ffef9ff8` | 17,575 | D (added) | preregistration / protocol / review |
| `docs/conference_2026/13_REPRODUCIBILITY_IMPROVEMENTS.md` | `d10571bff4ab` | 11,375 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/14_INDEPENDENT_REVIEW_REPORT.md` | `478af71f51e0` | 24,511 | D (added) | preregistration / protocol / review |
| `docs/conference_2026/15_NON_SWITCH_REFERENCE_VALIDATION.md` | `924382f405ae` | 30,038 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/16_ROBUSTNESS_STUDY_DESIGN.md` | `0200fd099ac3` | 40,726 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/17A_WEIGHT_BAND_DERIVATION.md` | `ca636d3597b0` | 15,918 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/17B_ROBUSTNESS_PROTOCOL_REVIEW.md` | `3ddca86d066e` | 12,480 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/17C_ROBUSTNESS_PROTOCOL_AMENDMENT_V1_1.md` | `8305bc2c706b` | 18,929 | P-b (added) | preregistration / protocol / review |
| `docs/conference_2026/17C_ROBUSTNESS_PROTOCOL_AMENDMENT_V1_1.sha256` | `74366f9671f1` | 108 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/17D_AMENDMENT_VERIFICATION.md` | `ce5a695336fd` | 8,416 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/17E_PRE_EXECUTION_CLARIFICATION_V1_2.md` | `511601a7503f` | 15,161 | P-b (added) | preregistration / protocol / review |
| `docs/conference_2026/17E_PRE_EXECUTION_CLARIFICATION_V1_2.sha256` | `e493f8de7770` | 106 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/17F_PRE_EXECUTION_VERIFICATION.md` | `ef07d2b0b560` | 4,657 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/17_ROBUSTNESS_PREREGISTRATION.md` | `051f57e9492d` | 23,137 | P-b (added) | preregistration / protocol / review |
| `docs/conference_2026/17_ROBUSTNESS_PREREGISTRATION.sha256` | `f7b7cce717b9` | 99 | P-c (added) | preregistration / protocol / review |
| `docs/conference_2026/18_BENCHMARK_PREREGISTRATION.md` | `0ba9c252ed28` | 12,663 | B (added) | preregistration / protocol / review |
| `docs/conference_2026/CENSUS_TIER1_REPRODUCIBILITY.md` | `9188d9d6eb5e` | 6,557 | P-c (added) | paper-area documentation |
| `docs/conference_2026/PAPER_VERSIONS.md` | `d444423b21dd` | 3,381 | D (added) | paper-area documentation |
| `docs/conference_2026/checkpoints/option1_r4/OPTION1_CHECKPOINT.md` | `6b6a0df2d9c4` | 5,112 | D (added) | r4 checkpoint copy and SHA256SUMS |
| `docs/conference_2026/checkpoints/option1_r4/SHA256SUMS.txt` | `e913930ea52d` | 1,079 | D (added) | r4 checkpoint copy and SHA256SUMS |
| `docs/conference_2026/checkpoints/option1_r4/original/paper_r4/INDEPENDENT_AUDIT.md` | `64d982018720` | 14,257 | D (added) | r4 checkpoint copy and SHA256SUMS |
| `docs/conference_2026/checkpoints/option1_r4/original/paper_r4/README.md` | `7554145069d2` | 2,936 | D (added) | r4 checkpoint copy and SHA256SUMS |
| `docs/conference_2026/checkpoints/option1_r4/original/paper_r4/VERIFICATION_MATRIX.md` | `8b1b493756fc` | 8,219 | D (added) | r4 checkpoint copy and SHA256SUMS |
| `docs/conference_2026/checkpoints/option1_r4/original/paper_r4/figures/fig_strata.pdf` | `3aff1a925269` | 18,250 | D (added) | r4 checkpoint copy and SHA256SUMS |
| `docs/conference_2026/checkpoints/option1_r4/original/paper_r4/figures/fig_switches_vs_k.pdf` | `16204538fa0f` | 20,480 | D (added) | r4 checkpoint copy and SHA256SUMS |
| `docs/conference_2026/checkpoints/option1_r4/original/paper_r4/figures/figure_numbers.json` | `b5038ddd04a7` | 958 | D (added) | r4 checkpoint copy and SHA256SUMS |
| `docs/conference_2026/checkpoints/option1_r4/original/paper_r4/main.tex` | `d054f96b4490` | 31,752 | D (added) | r4 checkpoint copy and SHA256SUMS |
| `docs/conference_2026/checkpoints/option1_r4/original/paper_r4/recomputed_census_checks.json` | `e164d035c17c` | 443 | D (added) | r4 checkpoint copy and SHA256SUMS |
| `docs/conference_2026/checkpoints/option1_r4/original/paper_r4/references.bib` | `c30f19ca9c2d` | 4,912 | D (added) | r4 checkpoint copy and SHA256SUMS |
| `docs/conference_2026/checkpoints/option1_r4/original/paper_r4/scripts/make_figures.py` | `5e8ee75f8809` | 3,082 | D (added) | r4 checkpoint copy and SHA256SUMS |
| `docs/conference_2026/checkpoints/option1_r4/original/stealthpath_r4_overleaf.zip` | `84e681c43d47` | 61,452 | D (added) | r4 checkpoint copy and SHA256SUMS |
| `docs/conference_2026/mentor_review/ALGORITHM_BENCHMARK_DESIGN.md` | `09f2f1515296` | 11,723 | B (added) | manuscript evolution and mentor review |
| `docs/conference_2026/mentor_review/MANUSCRIPT_EVOLUTION_AND_MENTOR_RESPONSE.md` | `e20210d73aa4` | 9,754 | D (added) | manuscript evolution and mentor review |
| `docs/conference_2026/mentor_review/MENTOR_ALIGNMENT_AUDIT.md` | `f48f95188dd0` | 8,499 | D (added) | manuscript evolution and mentor review |
| `docs/conference_2026/mentor_review/ORIGINAL_VS_R4_COMPARISON.md` | `7205bc4ac244` | 10,741 | D (added) | manuscript evolution and mentor review |
| `docs/conference_2026/mentor_review/RELATED_WORK_CANDIDATES.md` | `c96b95e98d70` | 11,682 | D (added) | manuscript evolution and mentor review |
| `docs/conference_2026/option1_working/INDEPENDENT_AUDIT.md` | `64d982018720` | 14,257 | D (added) | r4 working copy (base of r5) |
| `docs/conference_2026/option1_working/README.md` | `7554145069d2` | 2,936 | D (added) | r4 working copy (base of r5) |
| `docs/conference_2026/option1_working/VERIFICATION_MATRIX.md` | `8b1b493756fc` | 8,219 | D (added) | r4 working copy (base of r5) |
| `docs/conference_2026/option1_working/WORKING_CHANGES.md` | `660f8c064c5b` | 1,149 | D (added) | r4 working copy (base of r5) |
| `docs/conference_2026/option1_working/figures/fig_strata.pdf` | `3aff1a925269` | 18,250 | D (added) | r4 working copy (base of r5) |
| `docs/conference_2026/option1_working/figures/fig_switches_vs_k.pdf` | `16204538fa0f` | 20,480 | D (added) | r4 working copy (base of r5) |
| `docs/conference_2026/option1_working/figures/figure_numbers.json` | `b5038ddd04a7` | 958 | D (added) | r4 working copy (base of r5) |
| `docs/conference_2026/option1_working/main.tex` | `1b6b3b66261a` | 31,262 | D (added) | r4 working copy (base of r5) |
| `docs/conference_2026/option1_working/recomputed_census_checks.json` | `e164d035c17c` | 443 | D (added) | r4 working copy (base of r5) |
| `docs/conference_2026/option1_working/references.bib` | `ea6dceb988db` | 4,660 | D (added) | r4 working copy (base of r5) |
| `docs/conference_2026/option1_working/scripts/make_figures.py` | `5e8ee75f8809` | 3,082 | D (added) | r4 working copy (base of r5) |
| `docs/conference_2026/option2_benchmark/BENCHMARK_DESIGN_CLARIFICATION_v1.md` | `1ee129d5bc5e` | 15,298 | B (added) | benchmark report / checksums / provenance |
| `docs/conference_2026/option2_benchmark/BENCHMARK_REPORT.md` | `bc48cf27edce` | 24,616 | B (added) | benchmark report / checksums / provenance |
| `docs/conference_2026/option2_benchmark/CODE_SHA256SUMS.txt` | `4124229c5fd9` | 1,926 | B (added) | benchmark report / checksums / provenance |
| `docs/conference_2026/option2_benchmark/MANUSCRIPT_INSERTION_PLAN.md` | `2487a3aebaef` | 4,178 | D (added) | benchmark report / checksums / provenance |
| `docs/conference_2026/option2_benchmark/PREREG_SHA256.txt` | `be714ff3d9a4` | 119 | B (added) | benchmark report / checksums / provenance |
| `docs/conference_2026/option2_benchmark/RELATED_WORK_VERIFICATION.md` | `7272a3545168` | 11,108 | B (added) | benchmark report / checksums / provenance |
| `docs/conference_2026/option2_benchmark/SUPPLEMENTAL_MANIFEST.md` | `e4f103f39724` | 3,574 | B (added) | benchmark report / checksums / provenance |
| `docs/conference_2026/paper_r4/INDEPENDENT_AUDIT.md` | `64d982018720` | 14,257 | D (added) | r4 manuscript, protected (unedited) |
| `docs/conference_2026/paper_r4/README.md` | `7554145069d2` | 2,936 | D (added) | r4 manuscript, protected (unedited) |
| `docs/conference_2026/paper_r4/VERIFICATION_MATRIX.md` | `8b1b493756fc` | 8,219 | D (added) | r4 manuscript, protected (unedited) |
| `docs/conference_2026/paper_r4/figures/fig_strata.pdf` | `3aff1a925269` | 18,250 | D (added) | r4 manuscript, protected (unedited) |
| `docs/conference_2026/paper_r4/figures/fig_switches_vs_k.pdf` | `16204538fa0f` | 20,480 | D (added) | r4 manuscript, protected (unedited) |
| `docs/conference_2026/paper_r4/figures/figure_numbers.json` | `b5038ddd04a7` | 958 | D (added) | r4 manuscript, protected (unedited) |
| `docs/conference_2026/paper_r4/main.tex` | `d054f96b4490` | 31,752 | D (added) | r4 manuscript, protected (unedited) |
| `docs/conference_2026/paper_r4/recomputed_census_checks.json` | `e164d035c17c` | 443 | D (added) | r4 manuscript, protected (unedited) |
| `docs/conference_2026/paper_r4/references.bib` | `c30f19ca9c2d` | 4,912 | D (added) | r4 manuscript, protected (unedited) |
| `docs/conference_2026/paper_r4/scripts/make_figures.py` | `5e8ee75f8809` | 3,082 | D (added) | r4 manuscript, protected (unedited) |
| `docs/conference_2026/paper_revision/FIGURES_AND_TABLES.md` | `dc1e83920eee` | 7,797 | D (added) | drafts r0-r3 and revision logs |
| `docs/conference_2026/paper_revision/R2_VERIFICATION_MATRIX.md` | `19452e060a39` | 21,540 | D (added) | drafts r0-r3 and revision logs |
| `docs/conference_2026/paper_revision/R3_VERIFICATION_MATRIX.md` | `7bbf3c092a16` | 12,471 | D (added) | drafts r0-r3 and revision logs |
| `docs/conference_2026/paper_revision/REVISION_LOG.md` | `f67c853281ea` | 11,257 | D (added) | drafts r0-r3 and revision logs |
| `docs/conference_2026/paper_revision/REVISION_LOG_R2.md` | `9f76e1eee842` | 15,511 | D (added) | drafts r0-r3 and revision logs |
| `docs/conference_2026/paper_revision/REVISION_LOG_R3.md` | `a6fe0ae9d3a4` | 11,371 | D (added) | drafts r0-r3 and revision logs |
| `docs/conference_2026/paper_revision/r0_preserved_draft_2026-11-29.md` | `75c2029fd535` | 55,940 | D (added) | drafts r0-r3 and revision logs |
| `docs/conference_2026/paper_revision/stealthpath_conference_r1.md` | `fb3dc6d8ff54` | 60,595 | D (added) | drafts r0-r3 and revision logs |
| `docs/conference_2026/paper_revision/stealthpath_conference_r2.md` | `8494a8871a6e` | 90,105 | D (added) | drafts r0-r3 and revision logs |
| `docs/conference_2026/paper_revision/stealthpath_conference_r3.md` | `54bba4c8987b` | 106,259 | D (added) | drafts r0-r3 and revision logs |
| `docs/conference_2026/robustness/scenarios_v1.json` | `5314efb37ae7` | 91,444 | P-b (added) | robustness scenario definitions |
| `docs/conference_2026/robustness_execution/GATES_B_TO_F_RESULTS.md` | `7a5096882cfa` | 11,237 | P-c (added) | Tier 1 gate and result reports |
| `docs/conference_2026/robustness_execution/GATE_A0_RESULTS.md` | `70fb7dc709d9` | 2,831 | P-c (added) | Tier 1 gate and result reports |
| `docs/conference_2026/robustness_execution/GATE_A_RESULTS.md` | `8ed03ac46865` | 2,651 | P-c (added) | Tier 1 gate and result reports |
| `docs/conference_2026/robustness_execution/GATE_G_RESULTS.md` | `443422de6a45` | 2,639 | P-c (added) | Tier 1 gate and result reports |
| `docs/conference_2026/robustness_execution/HARNESS_IMPLEMENTATION.md` | `9cb64f242831` | 7,818 | P-c (added) | Tier 1 gate and result reports |
| `docs/conference_2026/robustness_execution/P1_MEMORY_PROBE_RESULTS.md` | `e864b7fc64ac` | 6,045 | P-c (added) | Tier 1 gate and result reports |
| `docs/conference_2026/robustness_execution/PREFLIGHT_SUMMARY.md` | `d6612530a55c` | 5,918 | P-c (added) | Tier 1 gate and result reports |
| `docs/conference_2026/robustness_execution/TIER1_RESULTS.md` | `85910fd4c412` | 10,333 | P-c (added) | Tier 1 gate and result reports |
| `docs/conference_2026/robustness_execution/TRUSTEDBY_INTERPRETATION.md` | `9cb213a1ed51` | 4,801 | P-c (added) | Tier 1 gate and result reports |
| `docs/conference_2026/robustness_execution/partitions_v1.json` | `87f7e544efb4` | 1,277 | P-b (added) | Tier 1 gate and result reports |
| `docs/conference_2026/stealthpath_r4_overleaf.zip` | `84e681c43d47` | 61,452 | D (added) | r4 Overleaf bundle, protected |
| `docs/final_audit/ALGORITHM_COMPARISON_AUDIT.md` | `e53d8a5ef412` | 14,064 | D (added) | final audit |
| `docs/final_audit/FINAL_RELEASE_MANIFEST.md` | (this file) | — | D (added) | final audit |
| `docs/final_audit/MANUSCRIPT_AUDIT.md` | `e01223359311` | 9,510 | D (added) | final audit |
| `docs/final_audit/PUBLICATION_READINESS_REPORT.md` | `4bd3dabc1be5` | 6,680 | D (added) | final audit |
| `docs/final_audit/REPRODUCIBILITY_AUDIT.md` | `9d80f1e0b6cc` | 9,519 | D (added) | final audit |
| `docs/final_audit/RESEARCH_CONTRIBUTION_AUDIT.md` | `4bcd83357753` | 11,333 | D (added) | final audit |
| `docs/final_audit/manuscript_r5/README.md` | `73a95e905619` | 4,722 | D (added) | r5 candidate manuscript (uncompiled) |
| `docs/final_audit/manuscript_r5/figures/fig_strata.pdf` | `3aff1a925269` | 18,250 | D (added) | r5 candidate manuscript (uncompiled) |
| `docs/final_audit/manuscript_r5/figures/fig_switches_vs_k.pdf` | `16204538fa0f` | 20,480 | D (added) | r5 candidate manuscript (uncompiled) |
| `docs/final_audit/manuscript_r5/main.tex` | `e1c1d4a021d0` | 39,581 | D (added) | r5 candidate manuscript (uncompiled) |
| `docs/final_audit/manuscript_r5/references.bib` | `2b679fdf0773` | 6,297 | D (added) | r5 candidate manuscript (uncompiled) |
| `docs/handoff.md` | `f869ef91e872` | 22,799 | base `ae96b84` | project documentation |
| `docs/scope_minimum.md` | `da171682b975` | 2,388 | base `ae96b84` | project documentation |
| `pyproject.toml` | `6791d31ad424` | 282 | base `ae96b84` | project file (unchanged from base) |
| `requirements-dashboard.txt` | `dfa174f71227` | 1,420 | base `ae96b84` | project file (unchanged from base) |
| `requirements-figures.txt` | `4adee4ebe1a6` | 505 | base `ae96b84` | project file (unchanged from base) |
| `requirements.txt` | `a18f552d1dc7` | 680 | base `ae96b84` | project file (unchanged from base) |
| `results/conference_2026/CENSUS_TIER1_SHA256SUMS.txt` | `c88fe6e8578e` | 14,302 | P-c (added) | census and Tier 1 checksum list |
| `results/conference_2026/baseline_ties/cooptimal_summary.json` | `1f8e43cadd80` | 7,156 | P-c (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/baseline_ties/cooptimal_type_sequence_pairs.jsonl.gz` | `8978e585898e` | 364,549 | P-b (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/baseline_ties/tie_bounds_exact.json` | `772a9e61bd9b` | 4,330 | P-b (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/benchmark/run1/RESULTS_SHA256SUMS.txt` | `817e4be068b6` | 2,586 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/c0.json` | `aca8deccd945` | 42,569 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/c1_cases.csv.gz` | `45da3437630f` | 3,382,578 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/c1_heuristic_pre_ns.json` | `41d301a47ee6` | 292,342 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/c1_summary.json` | `990360759a3c` | 103 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/c2_cases.json` | `65e2c0082a8c` | 938,779 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/c2_counts.jsonl.gz` | `c4e83866026d` | 75,562 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/c2_timing.jsonl.gz` | `f5444c3e3223` | 750,432 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/c3_memory.json` | `69d87573b60a` | 4,428 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/c3_training.jsonl.gz` | `ffe516b41f18` | 4,349 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/c4_replay.jsonl.gz` | `b3483cd9545c` | 623,090 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/c4_warmstart.jsonl.gz` | `2a0b5c3f4b3f` | 210,436 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/comparison_tables.md` | `96441c776a39` | 1,687 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/logs/OPERATOR_NOTES.txt` | `525f8bf62b1c` | 1,509 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/logs/c1.log` | `3423ac6fec63` | 1,096 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/logs/c2.log` | `7648b45c9ac1` | 393 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/logs/c2counts.log` | `897d12c96810` | 41 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/logs/c34.log` | `d086ad44d875` | 556 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/logs/c34_run2.log` | `ac39cc47e2c8` | 2,538 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/logs/memory.log` | `e69de29bb2d1` | 0 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/logs/summarize.log` | `e69de29bb2d1` | 0 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/logs/summary.first_attempt.json` | `c663974b37b8` | 27,288 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/manifest_c0.json` | `a335ac1993b9` | 3,640 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/manifest_c1.json` | `ebdaeeb38c17` | 3,861 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/manifest_c2.json` | `2d967c4a68bd` | 3,779 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/manifest_c2counts.json` | `0e53f334a861` | 3,688 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/manifest_c34.json` | `9ca6c84bea51` | 6,328 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/manifest_memory.json` | `3835f5b18af2` | 3,672 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/memory.jsonl.gz` | `29d854b3223f` | 12,465 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/posthoc/route_reuse.json` | `98abeb8af321` | 1,573 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/benchmark/run1/summary.json` | `c663974b37b8` | 27,288 | B (added) | benchmark run1 output, log or manifest (checksummed) |
| `results/conference_2026/census_pairs.csv.gz` | `713c67333c32` | 2,087,434 | P-b (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/census_raw.jsonl` | `685e619eacbc` | 7,529,354 | P-c (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/census_summary.json` | `6388ad228c0c` | 10,348 | P-b (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/census_switches.json` | `44f5cf207bdd` | 51,501 | P-c (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/figures/figC1_switch_rate_vs_K.png` | `0aef52a160c5` | 56,014 | P-c (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/figures/figC2_dB_vs_dR.png` | `2aaab697f453` | 46,876 | P-c (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/figures/figC3_switch_rate_by_entry.png` | `d7796d503a4b` | 105,389 | P-c (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/non_switch_validation/validation_rows_exhaustive_part1.jsonl.gz` | `ef337248c68f` | 1,436,645 | P-c (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/non_switch_validation/validation_rows_exhaustive_part2.jsonl.gz` | `9dd44d45c7e6` | 2,062,734 | P-c (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/non_switch_validation/validation_rows_interior.jsonl.gz` | `12e06f99e489` | 9,364 | P-c (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/non_switch_validation/validation_summary_exhaustive.json` | `13f0f4a3bd19` | 1,769 | P-c (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/non_switch_validation/validation_summary_interior.json` | `48481c4dc79d` | 2,654 | P-c (added) | census / tie / validation output (checksummed) |
| `results/conference_2026/robustness/A0/pairs.csv.gz` | `9f1f4e332ca1` | 3,066,825 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A0/summary.json` | `35d689c7455e` | 6,579 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A1a/gate_F_rerun/pairs.csv.gz` | `22a920c14422` | 19,909 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A1a/pairs.csv.gz` | `304e47e25dc7` | 3,259,908 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A1a/provenance.json` | `71255cafb57b` | 2,667 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A1a/summary.json` | `0cb547443447` | 29,757 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A2a/gate_F_rerun/pairs.csv.gz` | `f2512ed0beee` | 18,035 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A2a/pairs.csv.gz` | `af88f710711e` | 2,941,577 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A2a/provenance.json` | `87b7354965f3` | 2,667 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A2a/summary.json` | `fd13223ee9ac` | 27,316 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A2b/gate_F_rerun/pairs.csv.gz` | `5703d8de2bfa` | 18,373 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A2b/pairs.csv.gz` | `214b20be742d` | 2,990,821 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A2b/provenance.json` | `08ccea201926` | 2,667 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A2b/summary.json` | `20e5106448e9` | 27,313 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A3/gate_F_rerun/pairs.csv.gz` | `45d7578b888f` | 18,673 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A3/pairs.csv.gz` | `ef10f6086bcd` | 3,045,234 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A3/provenance.json` | `f768f5a12c7e` | 2,665 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A3/summary.json` | `57f86d5ab025` | 27,939 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A4a/gate_F_rerun/pairs.csv.gz` | `553e70dd0a91` | 15,905 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A4a/pairs.csv.gz` | `0099355fa5f5` | 2,517,681 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A4a/provenance.json` | `9e7982c165f6` | 2,667 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/A4a/summary.json` | `7e152072e671` | 4,157,030 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/G/gate_g.json` | `1b2fa4054745` | 3,370 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/J1/gate_F_rerun/pairs.csv.gz` | `418b2c7717fa` | 19,972 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/J1/pairs.csv.gz` | `09858f4f4416` | 3,262,221 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/J1/provenance.json` | `b4e47d186265` | 2,665 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/J1/summary.json` | `7691ac34f47d` | 26,056 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/J2a/gate_F_rerun/pairs.csv.gz` | `a6aa71351663` | 18,146 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/J2a/pairs.csv.gz` | `16cb2a57d39d` | 2,944,379 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/J2a/provenance.json` | `33f90a75e9ab` | 2,667 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/J2a/summary.json` | `9c4714a1a269` | 23,221 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/J2b/gate_F_rerun/pairs.csv.gz` | `544fe161d916` | 18,499 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/J2b/pairs.csv.gz` | `87ec97a56c7f` | 2,992,277 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/J2b/provenance.json` | `2fd8ef1638cd` | 2,667 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/J2b/summary.json` | `cc275573519d` | 23,217 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/P0/pairs.csv.gz` | `eb8579a8fcf3` | 3,066,824 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/P0/summary.json` | `62a111bbc3b1` | 6,580 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/P1/gate_F_rerun/pairs.csv.gz` | `4946e166bf4f` | 19,009 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/P1/pairs.csv.gz` | `db389fc08365` | 3,097,896 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/P1/provenance.json` | `dd29356269f2` | 2,665 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/P1/summary.json` | `86a3dacba4d3` | 25,747 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/P1_MEMORY_PROBE/manifest.json` | `f6971d2b5423` | 3,486 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/P1_MEMORY_PROBE/memory.json` | `9260e7a91389` | 5,356 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/P1_MEMORY_PROBE/pareto.json` | `8c90bdb763c4` | 1,498 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/P1_MEMORY_PROBE/pareto_solves.jsonl.gz` | `26cb469d862d` | 92,105 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/P1_MEMORY_PROBE/sample.json` | `564ddbda2c9f` | 5,895 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/P1_MEMORY_PROBE_aborted_run1/sample.json` | `564ddbda2c9f` | 5,895 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/P1_paused_partial_run1/pairs.csv.gz` | `8be55f1e06b2` | 3,097,896 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/gate_B/k1_routes.csv.gz` | `c484e4b18ca7` | 2,722,543 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/gate_B/summary.json` | `0bbe4ac5e0d8` | 3,367 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/gate_C/summary.json` | `0823945c7e02` | 3,624 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/gate_D/summary.json` | `304945523d4e` | 7,422 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/gate_E/interior_sample.jsonl.gz` | `63878835f223` | 5,104 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/gate_E/reference_pairs.csv.gz` | `6f56e5448f31` | 1,783,676 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/gate_E/summary.json` | `ecd69df67ec2` | 4,091 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/gate_F/A0_limit100/pairs.csv.gz` | `3442fb08f058` | 18,676 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/gate_F/A0_limit100/summary.json` | `62ba23409ad1` | 6,175 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/gate_F/P0_limit100/pairs.csv.gz` | `765093087694` | 18,677 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/gate_F/P0_limit100/summary.json` | `d4eee10d1cd5` | 6,176 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness/gate_F/summary.json` | `4ab8105207d2` | 3,708 | P-c (added) | Tier 1 scenario output (checksummed) |
| `results/conference_2026/robustness_execution/gate_B_stdout.txt` | `0b0be8d2a4bb` | 291 | P-c (added) | Tier 1 gate record / cross-scenario analysis |
| `results/conference_2026/robustness_execution/gate_C_stdout.txt` | `8c73c87265af` | 359 | P-c (added) | Tier 1 gate record / cross-scenario analysis |
| `results/conference_2026/robustness_execution/gate_D_stdout.txt` | `3a7b0d3ea86f` | 922 | P-c (added) | Tier 1 gate record / cross-scenario analysis |
| `results/conference_2026/robustness_execution/gate_E_stdout.txt` | `94d91f0bf324` | 486 | P-c (added) | Tier 1 gate record / cross-scenario analysis |
| `results/conference_2026/robustness_execution/gate_F_stdout.txt` | `7a3ff5485aeb` | 206 | P-c (added) | Tier 1 gate record / cross-scenario analysis |
| `results/conference_2026/robustness_execution/gate_a0_stdout.txt` | `bc8c0dfe883f` | 1,219 | P-c (added) | Tier 1 gate record / cross-scenario analysis |
| `results/conference_2026/robustness_execution/gate_a_stdout.txt` | `843f6b6c7b8f` | 1,220 | P-c (added) | Tier 1 gate record / cross-scenario analysis |
| `results/conference_2026/robustness_execution/gate_g_stdout.txt` | `18ab679a44a2` | 263 | P-c (added) | Tier 1 gate record / cross-scenario analysis |
| `results/conference_2026/robustness_execution/p1_probe_stdout.txt` | `67e9907942af` | 2,217 | P-c (added) | Tier 1 gate record / cross-scenario analysis |
| `results/conference_2026/robustness_execution/preflight_manifest.json` | `49b10030ee83` | 3,987 | P-c (added) | Tier 1 gate record / cross-scenario analysis |
| `results/conference_2026/robustness_execution/tier1_cross_scenario.json` | `e27a0e0f2c69` | 2,252 | P-c (added) | Tier 1 gate record / cross-scenario analysis |
| `results/conference_2026/robustness_execution/tier1_log.txt` | `acd0112ee6c8` | 2,908 | P-c (added) | Tier 1 gate record / cross-scenario analysis |
| `results/h5_h6.json` | `84ea624a906e` | 36,772 | P-a (modified) | frozen result (hash-cited) |
| `stealthpath/__init__.py` | `cd7b044f8b17` | 351 | base `ae96b84` | library / planners |
| `stealthpath/ad_schema.py` | `a16ad34d6ba6` | 16,047 | base `ae96b84` | library / planners |
| `stealthpath/analysis/__init__.py` | `1c78a12cf61b` | 323 | P-b (added) | invariance certificate |
| `stealthpath/analysis/certificate.py` | `712c0c80fd78` | 10,465 | P-b (added) | invariance certificate |
| `stealthpath/cli.py` | `2a544a15f6e7` | 17,422 | base `ae96b84` | library / planners |
| `stealthpath/custom_schema.py` | `f01493e7d935` | 6,787 | base `ae96b84` | library / planners |
| `stealthpath/defend.py` | `997272c3b005` | 18,930 | base `ae96b84` | library / planners |
| `stealthpath/graph.py` | `80e4855d719e` | 21,514 | base `ae96b84` | library / planners |
| `stealthpath/loader_neo4j.py` | `567e6f122388` | 9,934 | base `ae96b84` | library / planners |
| `stealthpath/planners/__init__.py` | `20ae78e45ce8` | 72 | base `ae96b84` | library / planners |
| `stealthpath/planners/base.py` | `069778508f3f` | 3,461 | base `ae96b84` | library / planners |
| `stealthpath/planners/exact_history.py` | `6f203beca2f4` | 9,305 | P-a (modified) | exact history-aware search (Pareto (cost, hops) dominance) |
| `stealthpath/planners/linear_q.py` | `786a96af6e83` | 19,920 | base `ae96b84` | library / planners |
| `stealthpath/planners/ppo.py` | `13afd975e417` | 12,598 | base `ae96b84` | library / planners |
| `stealthpath/planners/q_learning.py` | `c5791fb4753f` | 13,538 | base `ae96b84` | library / planners |
| `stealthpath/planners/sarsa.py` | `e7a0383d82a4` | 9,597 | base `ae96b84` | library / planners |
| `stealthpath/planners/shortest_path.py` | `a7ce3e367cdd` | 4,502 | base `ae96b84` | library / planners |
| `stealthpath/planners/weighted_astar.py` | `4313fe7061d9` | 6,880 | base `ae96b84` | library / planners |
| `stealthpath/risk.py` | `0c9f814b5151` | 66,742 | P-a (modified) | risk weight table (SyncLAPSPassword sourced; sha256 be87516a) |
| `stealthpath/risk_properties.py` | `42ba63b6ea6e` | 23,753 | base `ae96b84` | library / planners |
| `stealthpath/synthetic.py` | `4d61b722cf44` | 18,915 | base `ae96b84` | library / planners |
| `stealthpath/targets.py` | `49eca87f4d18` | 9,244 | base `ae96b84` | library / planners |
| `tests/test_benchmark_astar.py` | `5722610b46ce` | 12,509 | B (added) | test suite |
| `tests/test_bloodhound_parser.py` | `7f2f45a72ce5` | 6,974 | base `ae96b84` | test suite |
| `tests/test_custom_schema.py` | `efe9225e2753` | 3,940 | base `ae96b84` | test suite |
| `tests/test_dashboard_ingest.py` | `3b4fd1fc3c4b` | 5,679 | base `ae96b84` | test suite |
| `tests/test_dashboard_numbers.py` | `9ebb16d8a1c1` | 22,473 | P-a (modified) | test suite |
| `tests/test_dashboard_optional_dependency.py` | `1ec6073ad87b` | 6,154 | base `ae96b84` | test suite |
| `tests/test_defend.py` | `3459763353bd` | 8,365 | base `ae96b84` | test suite |
| `tests/test_exact_history.py` | `0f11f255c178` | 6,672 | base `ae96b84` | test suite |
| `tests/test_exact_history_hop_cap.py` | `35edef97bf64` | 13,247 | P-a (added) | test suite |
| `tests/test_exact_history_hop_cap_real_weights.py` | `abc5eaeba792` | 6,856 | P-a (added) | test suite |
| `tests/test_h5_h6_runner.py` | `71e0e22aebab` | 8,358 | P-a (modified) | test suite |
| `tests/test_invariance_certificate.py` | `1ee26a2af055` | 5,890 | P-c (added) | test suite |
| `tests/test_invariance_certificate_breadth.py` | `9ffb2637abdb` | 9,586 | P-c (added) | test suite |
| `tests/test_inventory.json` | `9506cbf2bf4e` | 22,439 | P-c (modified) | test inventory (regenerated by tools/snapshot_tests.py) |
| `tests/test_non_switch_reference.py` | `4b4f444b172e` | 6,711 | P-c (added) | test suite |
| `tests/test_ppo.py` | `28f46afab6b3` | 4,135 | base `ae96b84` | test suite |
| `tests/test_q_learning.py` | `eba54e8a62e2` | 8,567 | base `ae96b84` | test suite |
| `tests/test_reported_figures.py` | `db0bd6309cf5` | 19,991 | P-a (modified) | test suite |
| `tests/test_rl_view.py` | `3341d27f80dc` | 6,238 | base `ae96b84` | test suite |
| `tests/test_robustness_harness.py` | `0352e6f84a6b` | 15,186 | P-c (added) | test suite |
| `tests/test_sarsa.py` | `21fe424fd790` | 4,555 | base `ae96b84` | test suite |
| `tests/test_screening_criterion.py` | `2a04b79a3275` | 9,381 | P-c (added) | test suite |
| `tests/test_stage1.py` | `2ec96f324fd6` | 14,967 | base `ae96b84` | test suite |
| `tests/test_stage2.py` | `b08c3140834b` | 30,381 | base `ae96b84` | test suite |
| `tests/test_stage3_properties.py` | `95344f9e44fc` | 11,832 | base `ae96b84` | test suite |
| `tests/test_targets_and_scaling.py` | `9c2e7c223aa0` | 13,584 | base `ae96b84` | test suite |
| `tests/test_validate_parser.py` | `3e106eef3af1` | 14,723 | base `ae96b84` | test suite |
| `tests/test_weight_invariants.py` | `0b62a8fcbd0e` | 7,340 | base `ae96b84` | test suite |
| `tests/test_weight_snapshot.py` | `e8af0deab030` | 3,229 | base `ae96b84` | test suite |
| `tests/weight_snapshot.json` | `82b04c36bb23` | 7,908 | P-a (modified) | test suite |
| `tools/__init__.py` | `e69de29bb2d1` | 0 | base `ae96b84` | generator / validator / figure script |
| `tools/benchmark/__init__.py` | `7420669b254b` | 212 | B (added) | solver benchmark implementation |
| `tools/benchmark/astar_history.py` | `23dc6ddd3f6a` | 5,519 | B (added) | solver benchmark implementation |
| `tools/benchmark/cases.py` | `ac80995f0777` | 3,074 | B (added) | solver benchmark implementation |
| `tools/benchmark/exact_cost.py` | `ec1ae3989b19` | 2,535 | B (added) | solver benchmark implementation |
| `tools/benchmark/instrumented.py` | `64375c8188f7` | 9,672 | B (added) | solver benchmark implementation |
| `tools/benchmark/posthoc_route_reuse.py` | `820aac20a678` | 3,849 | B (added) | solver benchmark implementation |
| `tools/benchmark/run_benchmark.py` | `ed2bcb583dcd` | 27,361 | B (added) | solver benchmark implementation |
| `tools/benchmark/summarize.py` | `0101cd9644ec` | 12,312 | B (added) | solver benchmark implementation |
| `tools/benchmark/warm_q.py` | `ffd7ba859934` | 4,693 | B (added) | solver benchmark implementation |
| `tools/boundary_census.py` | `60cd54b83643` | 31,680 | P-c (added) | census harness |
| `tools/boundary_experiment.py` | `084614b1d24d` | 15,855 | P-c (added) | census harness |
| `tools/compare_rl_algorithms.py` | `d76d7dfb054f` | 9,309 | base `ae96b84` | generator / validator / figure script |
| `tools/count_baseline_cooptimal.py` | `0c4600bf8cf6` | 10,392 | P-c (added) | generator / validator / figure script |
| `tools/derive_robustness_bands.py` | `d45b5fbef64b` | 13,846 | P-c (added) | generator / validator / figure script |
| `tools/figure_boundary_census.py` | `6f8ef419474a` | 7,935 | P-c (added) | census figure script |
| `tools/figure_boundary_experiment.py` | `98334ef57cd5` | 4,129 | P-c (added) | census figure script |
| `tools/figure_consequence_spine.py` | `990a86a76280` | 11,353 | base `ae96b84` | generator / validator / figure script |
| `tools/figure_rl_trajectory.py` | `57702a2f2086` | 2,296 | base `ae96b84` | generator / validator / figure script |
| `tools/figure_route_comparison.py` | `a64107feb31c` | 2,444 | base `ae96b84` | generator / validator / figure script |
| `tools/figure_weight_distribution.py` | `be93df11aa78` | 5,970 | base `ae96b84` | generator / validator / figure script |
| `tools/robustness/__init__.py` | `518b44f5ef94` | 162 | P-b (added) | census / robustness harness |
| `tools/robustness/frame.py` | `bb3bab082ebd` | 8,592 | P-b (added) | census / robustness harness |
| `tools/robustness/gates.py` | `cc7ad3c1465e` | 26,655 | P-c (added) | census / robustness harness |
| `tools/robustness/harness.py` | `c361f0fdbe3e` | 19,298 | P-b (added) | census / robustness harness |
| `tools/robustness/p1_probe.py` | `1a3464ec0257` | 23,530 | P-b (added) | census / robustness harness |
| `tools/robustness/reference.py` | `bbfabe705932` | 5,085 | P-b (added) | census / robustness harness |
| `tools/robustness/scenarios.py` | `452e6178c38d` | 6,667 | P-b (added) | census / robustness harness |
| `tools/robustness/search_b.py` | `8aade3a69ed0` | 4,707 | P-b (added) | census / robustness harness |
| `tools/robustness/tie_bounds.py` | `c114de429614` | 5,073 | P-b (added) | census / robustness harness |
| `tools/robustness/tier1.py` | `1c28c25d9042` | 28,534 | P-c (added) | census / robustness harness |
| `tools/run_h5_h6.py` | `03ba3291daa7` | 17,067 | base `ae96b84` | generator / validator / figure script |
| `tools/smoke_census_tier1.py` | `d8f2b53eb2c9` | 3,769 | P-c (added) | re-runs census and Tier 1 prefixes byte-identically |
| `tools/snapshot_tests.py` | `e593e1a34b06` | 2,554 | base `ae96b84` | generator / validator / figure script |
| `tools/snapshot_weights.py` | `dcfe79bf096d` | 3,351 | base `ae96b84` | generator / validator / figure script |
| `tools/tie_bounds_exact.py` | `053c7c5eff96` | 10,173 | P-c (added) | generator / validator / figure script |
| `tools/validate_non_switch_interior.py` | `64f47df7c7fe` | 8,922 | P-c (added) | non-switch reference validation |
| `tools/validate_non_switch_reference.py` | `c827a66da92f` | 19,077 | P-c (added) | non-switch reference validation |
| `tools/validate_non_switch_resume.py` | `cc9d42b0a690` | 14,657 | P-c (added) | non-switch reference validation |
| `tools/validate_parser.py` | `2319a575deb3` | 13,846 | base `ae96b84` | generator / validator / figure script |
| `tools/verify_census_tier1.py` | `cbe20dbf6bd6` | 8,804 | P-c (added) | recomputes census and Tier 1 numbers; checks 117 digests |
