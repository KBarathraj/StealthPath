# Census and Tier 1 robustness: how to reproduce and check them

This commit (P-c) publishes the single-edge boundary census and the Tier 1 robustness study that r4 reports. That covers the harnesses, raw outputs, summaries, gate records and checksums. Their frozen inputs and preregistrations came earlier, in P-b. This page says what is here, what each check proves, and what it does not.

## What is reproducible, and how far

| claim in r4 | evidence in the repository | how it is checked here |
|---|---|---|
| 84 genuine switches in 426,384 pairs, 0 among the 423,747 unmoved pairs, 0 among the 301,518 R = 0 pairs, SQL_SVC 46 of 84, max 9 hops | `results/conference_2026/census_pairs.csv.gz`, one row per pair | **recomputed** from the raw rows by `tools/verify_census_tier1.py`. All 15 fields of `paper_r4/recomputed_census_checks.json` match |
| the census is deterministic | `tools/boundary_census.py` and the frozen graph | **re-run** on a prefix by `tools/smoke_census_tier1.py`: the first 250 configurations (6,000 pairs, 2 switches) are byte-identical to the committed rows |
| Tier 1: switch counts per scenario, ΔR < 0 for every switch, strata, and the 35 / 95 / 11 core/union counts | the nine `robustness/<id>/pairs.csv.gz` and `robustness_execution/tier1_cross_scenario.json` | **recomputed** field for field from the nine pair files and the census |
| the Tier 1 runner is deterministic | `tools/robustness/tier1.py` | **re-run**: `tier1 rows --scenario A1a --limit 100 --workers 3 --chunk 7` reproduces `A1a/gate_F_rerun/pairs.csv.gz`, the same check Gate F ran |
| inputs and outputs are the ones the docs cite | `results/conference_2026/CENSUS_TIER1_SHA256SUMS.txt` (117 files) | sha256 of every listed file |

**Not re-run here.** These need a full re-run, which the checks above do not do:
- the full census, about 2 hours on 12 cores;
- the nine Tier 1 scenarios, about 30–80 minutes each (`summary.json` `wall_seconds`);
- gates B–F;
- the non-switch reference validation.

Their complete outputs are committed and checksummed, and their recorded gate results are in `docs/conference_2026/robustness_execution/`. The prefix re-runs show that the code reproduces those outputs where it was re-run. They do not show it for the rest.

## Commands (from the repository root)

```
python tools/verify_census_tier1.py     # checksums + recomputation, about 30 s
python tools/smoke_census_tier1.py      # census prefix + Tier 1 prefix re-run, about 1 min
python -m pytest -q tests/test_invariance_certificate.py tests/test_invariance_certificate_breadth.py tests/test_non_switch_reference.py tests/test_robustness_harness.py tests/test_screening_criterion.py
```

Full re-runs (these write under `results/conference_2026/`, and the Tier 1 runner refuses to overwrite an existing scenario directory):

```
python tools/boundary_census.py                          # full census
python -m tools.robustness.tier1 run --scenario A1a      # one scenario; registered order A1a, A2a, A2b, A3, A4a, P1, J1, J2a, J2b
python -m tools.robustness.gates B --workers 12          # gates B, C, D, E, F likewise
```

`tools/robustness/p1_probe.py` reads process memory through `ctypes.WinDLL`, so it and the modules that import it run on Windows only. This is the same limitation the benchmark report records for S4. The census and the Tier 1 runner do not import it.

## Line endings

Every file in the checksum list is stored without line-ending translation. `docs/conference_2026/**`, `results/conference_2026/**` and `tools/robustness/**` were covered from P-a. This commit adds:
- `stealthpath/analysis/**`;
- the census and validation tools in `tools/`.

On P-b or B checked out alone, `stealthpath/analysis/certificate.py` checks out with CRLF under `core.autocrlf=true`, so its sha256 differs from the `4b39f4b1…` recorded in the benchmark report §11. The code is the same; only the line endings differ. From this commit on, it checks out byte-exact on every platform.

## Deviations and records kept

- **Tier 1, P1.** The first P1 attempt was paused at the user's request. Its partial output is committed at `robustness/P1_paused_partial_run1/` and is not used. P1 was re-run in full (`TIER1_RESULTS.md`).
- **P1 memory probe.** The first attempt aborted on a `ctypes` argument error. Its `sample.json` is committed under `robustness/P1_MEMORY_PROBE_aborted_run1/`. Its traceback is not committed; see below.
- **Not run:** Tier 2 (A1b, A1c, A4b, P4) and P5.

## Kept on disk, not committed

These are machine logs that record local absolute paths or the developer's installed-package paths. The results do not depend on them. Their digests are recorded so the local copies can be matched to this release.

| file | sha256 | why not committed |
|---|---|---|
| `results/conference_2026/census_run.log` | `f800134b42b8081b07f9a97d70ec53b2f48e633a3a9a3ce0f3afbcef8fc2e14a` | records the local output path |
| `results/conference_2026/robustness/P1_MEMORY_PROBE_aborted_run1/stdout_traceback.txt` | `1b33961e676911503eca2935d102e69ce7bbcc5719a41bab582f69ff2d88dfdd` | traceback with local paths |
| `results/conference_2026/robustness_execution/pre_git_status.txt` | `6ec0dcafb4a706f20a0d9a84c655c7a8c6c5bef1d61efb6a2574a8f67ff91963` | git-status capture of the developer's working tree |
| `results/conference_2026/robustness_execution/post_git_status.txt` | `45f09c98d7cba08634d088bf53ed1e92851aa10fb2d0bd488e19c98817691380` | as above |
| `results/conference_2026/robustness_execution/post_git_status_BF.txt` | `45f09c98d7cba08634d088bf53ed1e92851aa10fb2d0bd488e19c98817691380` | as above (identical to the previous file) |
| `results/conference_2026/robustness_execution/pre_pytest.txt` | `ade3c9057b53fec9f3d90fc036606f52e43bbbe7d2b743e953af6f64683e3080` | pytest capture with local package paths |
| `results/conference_2026/robustness_execution/post_pytest.txt` | `72a8b20538faa2ae93b3e6cb60f0a1f04b837e0920af57094cbbbd69f6afcda5` | as above |
| `results/conference_2026/robustness_execution/post_pytest_BF.txt` | `58c23aa427f7293efa68016faa1d0ceacb9c7b0861c0e13b6f14f429dcb87805` | as above |
| `results/conference_2026/robustness_execution/post_pytest_P1probe.txt` | `b39bf93d451a3b9adf583699df2a8609c86196f97ded35e996e7de4b88dca7b6` | as above |
| `results/conference_2026/robustness_execution/post_pytest_final.txt` | `9328de08c1d49c9c885cd507420548d6f445f8d4f8384d349eff015e9a30de07` | as above |

The gate stdout files (`gate_*_stdout.txt`, `p1_probe_stdout.txt`) and `tier1_log.txt` contain no local paths and are committed.
