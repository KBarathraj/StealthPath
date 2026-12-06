# Reproducibility and platform audit

**Date:** 2026-12-06.
**Trees validated:**
- P-a `f689788d…`;
- P-b `e45aa03b…`;
- B `78095f9d…`: the revision that excludes two internal planning documents (`FINAL_RELEASE_MANIFEST.md` §2).

**Method.** All validation used an isolated scratch repository that borrows objects via `objects/info/alternates`. Commits were created **only there**, and clones were made with `--no-local`. The working repository's refs, index and working files were not changed.

## 1. Clean-clone results

| checkout | full suite | other |
|---|---|---|
| B (`78095f9d`), `core.autocrlf=true` | **387 passed, 17 skipped** | benchmark tests 54 passed; `verify_frozen` 11 / 11; preregistration OK; `RESULTS_SHA256SUMS` 30 / 30; `CODE_SHA256SUMS` 17 / 19; supplemental manifest 3 / 3; 8 / 8 line-ending-sensitive files byte-exact; C0 (48 cases) and C1 configurations 0–2 (144 cases) recomputed with 0 mismatches; `summarize` byte-identical; `git status` clean |
| B (`78095f9d`), `core.autocrlf=false` | **387 passed, 17 skipped** | identical to the row above |
| P-a alone | 333 passed, 17 skipped | `git status` clean |
| P-b alone | 333 passed, 17 skipped | `verify_frozen` 11 / 11 |

These revalidate the earlier report: 387 / 17, 333 / 17, 30 / 30, 11 / 11, 0 mismatches and byte-identical summary. The earlier B tree (`8eb4f73f…`) gave the same results, plus 9 / 9 on the nine line-ending files. One of those nine, `MANUSCRIPT_INSERTION_PLAN.md`, is now excluded from B.

The r4 checkpoint verifies **11 / 11** against its `SHA256SUMS.txt` (2026-12-06).

## 2. The 17 skips, and why a development checkout reports more tests

A clean clone skips 17 tests:
- 13 need the gitignored perturbed H5/H6 graph;
- 2 need gitignored write-ups;
- 2 are by-design Stage 3 skips.

The development working tree reports 558 passed / 2 skipped. A per-file comparison of collected node IDs and outcomes accounts for the whole difference:
- **156 extra tests**: 155 from 8 untracked test files that are in no proposed commit, plus 1 parametrised case from an untracked dashboard module;
- **15 tests that run locally but skip in a clone**, because the gitignored artifacts are present locally.

Check: 404 + 156 = 560 and 387 + 15 + 156 = 558. No test fails in a clone.

## 3. Line endings (fixed in P-a)

The machine has `core.autocrlf=true`, and the hash-cited files mix CRLF and LF. Without attributes, a clone in either mode rewrites some of them and breaks `verify_frozen`, the preregistration digest and `RESULTS_SHA256SUMS`.

**Fix:** P-a stores those paths with `-text`, so git keeps their bytes exactly:
- `risk.py`, `exact_history.py` and `q_learning.py`;
- `tools/benchmark/**` and `tools/robustness/**`;
- `tests/test_benchmark_astar.py`;
- `docs/conference_2026/**` and `results/conference_2026/**`.

Verified in both modes above.

**Residual: two baseline planners.** `shortest_path.py` and `weighted_astar.py` are listed in `CODE_SHA256SUMS.txt` but not covered by `-text`, because covering them would rewrite unchanged production files. Each listed digest therefore reproduces in only one checkout mode:
- `shortest_path.py` fails under autocrlf=true;
- `weighted_astar.py` fails under autocrlf=false.

Both files are byte-identical to HEAD (`git diff --quiet HEAD`).

## 4. Outstanding issues

| # | issue | status | effect |
|---|---|---|---|
| 1 | **S4 imports a Windows-only library at load.** `tools/robustness/p1_probe.py` L34–35 and L89–98 call `ctypes.WinDLL` at module scope for `mem_of()`, a memory probe used only by r4's robustness phase. `layered_reference` (S4) uses none of it | **open, not fixed in the release trees** | Verified by simulation: with `ctypes.WinDLL` removed, `import tools.robustness.p1_probe` raises `AttributeError`. On Linux or macOS, `run_benchmark` and `tests/test_benchmark_astar.py` therefore fail at import. No algorithm is affected |
| 2 | Two code-checksum exceptions | documented | `summarize.py` (issue 3) and the line-ending-only baseline mismatch (§3) |
| 3 | `summarize.py` encoding change | documented | The registered digest `6e43f8a9…` is preserved in `CODE_SHA256SUMS.txt` and every manifest. The executed digest `b983e5aa…` and the exact two-argument diff are in `SUPPLEMENTAL_MANIFEST.md` §1. Removing the two arguments reproduces `6e43f8a9…` byte-for-byte |
| 4 | run1 instead of the registered run2 | documented (report §8.3) | Partial outputs of the interrupted attempt are kept on disk with hashes, outside the commits |
| 5 | `partitions_v1.json` was in no registered manifest | recorded | sha256 `4c377aed…` in `SUPPLEMENTAL_MANIFEST.md` §2; committed unchanged in P-b |
| 6 | Timing ran on one machine with a mid-run priority change | documented (report §8.2) | Absolute times are not portable; pairwise decisions are within-case |
| 7 | **The paper's census and robustness runners and outputs are not in any proposed commit** | **open** | See `FINAL_RELEASE_MANIFEST.md` §3: the three commits reproduce the benchmark, not r4's census and Tier 1 results |

### S4 portability: can it be fixed without changing behaviour?

**Yes, in principle.** A minimal change would guard the Windows block, so S4's code path does not change:

```python
if sys.platform == "win32":
    _k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    ...
def mem_of(pid=None):
    if sys.platform != "win32":
        return None
    ...
```

**Why it is not in the release trees.**
- `p1_probe.py` is pinned at `9cd7dc99…` in prereg §3, in every step manifest and in `CODE_SHA256SUMS.txt`. Any edit changes that digest.
- It would therefore need a dated amendment (an `18A_…` file, as the preregistration's header table requires), a regression check that `layered_reference` is byte-identical at the function level, and a run on a non-Windows machine.

**Recommendation.** Make it a separate, later commit, validated on its own. Do not fold it into the validated trees.

## 5. Repeat procedure (after the real commits)

```
git clone -c core.autocrlf=true  <repo> c_win
git clone -c core.autocrlf=false <repo> c_lf
# in each clone:
python -m pytest -q -p no:cacheprovider
python -c "from tools.robustness import frame as F; print(len(F.verify_frozen()))"
sha256sum -c docs/conference_2026/option2_benchmark/PREREG_SHA256.txt
(cd results/conference_2026/benchmark/run1 && sha256sum -c RESULTS_SHA256SUMS.txt)
grep -E '^[0-9a-f]{64} \*' docs/conference_2026/option2_benchmark/SUPPLEMENTAL_MANIFEST.md | sha256sum -c
```

**Expected:**

| check | expected |
|---|---|
| full suite | 387 passed, 17 skipped |
| `verify_frozen` | 11 |
| preregistration | OK |
| `RESULTS_SHA256SUMS` | 30 / 30 |
| supplemental manifest | 3 / 3 |

The partial recomputation script used here (C0 plus three C1 configurations) lives outside the repository. Adding it under `tools/benchmark/` would be a later, separate change.

## Update 2026-12-06: the five-commit release

Issue 7 (*the paper's census and robustness runners and outputs are not in any commit*) is **closed by commit P-c**.

Each chain was cloned fresh with `--no-local`, under both `core.autocrlf=true` and `false`. The full chain to D was validated after this update, with the same results; the numbers are in `FINAL_RELEASE_MANIFEST.md` §2.

| check | P-c clone, both modes |
|---|---|
| working tree after checkout | clean |
| full suite | **497 passed, 17 skipped** |
| benchmark tests | 54 passed |
| P-c and hop-cap tests | 130 passed, 3 skipped (the perturbed graph) |
| `verify_frozen` | 11 |
| preregistration digests (18, 17, 17C, 17E) | OK |
| `RESULTS_SHA256SUMS.txt` | 30 / 30 |
| `CODE_SHA256SUMS.txt` | 17 / 19: `summarize.py` (registered digest, §3), plus one unchanged baseline per mode, by line endings only |
| `SUPPLEMENTAL_MANIFEST.md` | 3 / 3 |
| `tools/verify_census_tier1.py` | 117 / 117 digests. r4's 15 census checks and the whole Tier 1 cross-scenario table are recomputed from the pair files |
| `tools/smoke_census_tier1.py` | census prefix: 250 configurations, 6,000 rows, 2 switches, byte-identical. A1a: 100 configurations, byte-identical to Gate F |

**497/17 against the working tree's 558/2.** The working tree collects 46 more tests, all from files outside the release:
- `test_transfer_q.py`, 23;
- `test_provenance.py`, 11;
- `test_synthetic_training.py`, 11;
- 1 parametrised case from the untracked `dashboard/transfer_view.py`.

Those belong to uncommitted dashboard and H5/H6 provenance work that is excluded from this release. In the other direction, 15 tests skip only in a clone, because their inputs are deliberately unpublished: `test_dashboard_numbers` 5, `test_h5_h6_runner` 5, `test_exact_history_hop_cap` 3 and `test_reported_figures` 2. With the 2 skips that are by design, that makes 17.

**Defect found and fixed during this validation.** The first P-c build's verifier read `paper_r4/recomputed_census_checks.json`, which only arrives in D, so on P-c alone it crashed. The 15 values are now held in the verifier. When the r4 file is present, the verifier compares the two.

**Not reproduced on a clean checkout:**
- the full census (about 2 h);
- the nine Tier 1 scenarios (30–80 min each);
- gates B–F;
- the non-switch validation run.

Their complete outputs are committed and checksummed. `docs/conference_2026/CENSUS_TIER1_REPRODUCIBILITY.md` states this.

**S4 is still Windows-only.** The guard proposed in §4 was not applied, because `p1_probe.py` is cited by digest. Applying it would need a registered amendment.
