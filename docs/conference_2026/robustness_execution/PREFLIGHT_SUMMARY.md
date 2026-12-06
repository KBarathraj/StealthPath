# Robustness Preflight: Summary

> **Update 2026-12-01 (later):** gates B, C, D, E and F have also **PASSED**. Gate E's independent reference is built and validated. See `GATES_B_TO_F_RESULTS.md` and `TRUSTEDBY_INTERPRETATION.md`. The 'unresolved' items in §6 below are superseded by that report, except per-worker memory, which is still not measured.

**Date:** 2026-12-01
**Decision: PREFLIGHT PASSED. Gates G, A0 and A all pass on their complete acceptance criteria.**

**Next:** execution stops here for review, as the brief requires. No robustness scenario outcome has been computed.

## 1. Starting state, recorded before any work

| item | value |
|---|---|
| HEAD | `ae96b84f37e14c72e7de807a3d453cebc2138e9f` |
| git status | `results/conference_2026/robustness_execution/pre_git_status.txt` (58 lines, 17 tracked-modified) |
| test suite | 469 passed, 2 skipped (`pre_pytest.txt`) |
| frozen inputs | 11 digests asserted by `frame.verify_frozen()` (graph `3c1bef97…`, `risk.py` `be87516a…`, 03 `d6b78678…`, v1 `defcba1d…`, v1.1 `ff658330…`, v1.2 `b6cca5cc…`, scenarios `44c02384…`, census pairs `81bea09b…`, census summary `06817de0…`, pre-flight pairs `16f5585d…`, tie bounds `6e5cb237…`) |

## 2. Gates

| gate | result | key numbers |
|---|---|---|
| **G** | **PASSED** | 24 names → 24 distinct `User` nodes; CertTemplate nodes 9 and 362 excluded (out-degree 0) |
| **A0** | **PASSED** | 426,384 / 426,384 rows reconciled; 0 cell mismatches across 33 census columns; switches 84, identical set; tie bounds **84 / 83 / 91**; 123,577 multi-sequence pairs; 8 distinct-R pairs; disappear / additional 1 / 7; Gate C max residual 1.4e-14 |
| **A** | **PASSED** | the same figures, through the Study B search and decomposition under P0 |

Details: `GATE_G_RESULTS.md`, `GATE_A0_RESULTS.md`, `GATE_A_RESULTS.md`.
Manifest: `results/conference_2026/robustness_execution/preflight_manifest.json`.

## 3. Integrity at the end

- All 11 frozen digests re-verified unchanged, inside each run and again afterwards.
- r1, r2 and r3 are unchanged (`6ed6ecaa…`, `b78660bb…`, `117a92b9…`).
- The production table was identical before and after each run.
- The set of tracked-modified files is unchanged from the start: the same 17 files.
  - **One exception:** `tests/test_inventory.json` (already modified at start) was regenerated with `tools/snapshot_tests.py`. This is the project's required step when tests are added. The diff is exactly the 22 new test names plus the total (352 → 374), and nothing was removed.
- New untracked paths:
  - `tools/robustness/`
  - `tests/test_robustness_harness.py`
  - `docs/conference_2026/robustness_execution/`
  - `results/conference_2026/robustness/`
  - `results/conference_2026/robustness_execution/`
- Nothing was staged, committed or pushed.

## 4. Tests

- **Targeted:** `tests/test_robustness_harness.py`, 27 tests, all pass.
- **Full suite after the inventory update:** **496 passed, 2 skipped, 0 failed** (`post_pytest_final.txt`). That is the 469 from before plus the 27 new tests.
- **Before the inventory update:** 495 passed, 1 failed, 2 skipped. The failure was the inventory guard flagging the 22 new tests, which is its designed behaviour, not a conflict. No existing test was modified.

## 5. Deviations and interpretations (none affects any gate)

1. **`TrustedBy` in A1a and A4a.** The frozen scenario file assigns non-production values to it (2.08 and 4.0), labelled `hypothetical_unsourced_scenario`.
   - v1 §4's "held at its production value" sits in the A2 rule. The harness enforces it for A2a and A2b, and uses the frozen values elsewhere.
   - This is outcome-neutral: `TrustedBy` is not traversable, which is asserted at every table build. **For your confirmation.**
2. **New file `partitions_v1.json`.** No partition definition file existed. It transcribes v1 §5.1 and 17C §4 and is validated against `EDGE_CATEGORIES`, the protocol's category counts, and `channels`.
3. **Route identity.** The census stores no route sequence, so it was compared through `route_change`, hops, B, R, dB, dR and k\*. Sequences are now recorded for later scenarios.
4. **Environment.** This run used Python 3.13.11; the census used 3.12.10. All compared cells were identical.
5. **Resource usage.** Only wall time was measured: A0 860 s and A 1,057 s, on 12 workers of 24 logical CPUs. **Peak memory per worker was not instrumented.** It needs to be measured before P1, under the v1 §9.6 spirit.

## 6. Unresolved before the remaining Tier 1 gates

| item | status |
|---|---|
| **Gate E independent reference**: label-correcting search generalised to `cat_of` and a table, positive control, interior-k sample | **not yet implemented.** Required for every non-control scenario. |
| Gate B (exact k = 1 invariance per partition, ×10 integer check) | not run (the A0 and A data already satisfy it for P0) |
| Gate C | enforced inside the harness; passed for A0 and P0 |
| Gate D (category coverage) | enforced at partition build; tests pass. Not yet recorded as a standalone gate report. |
| Gate F (determinism, first 100 configurations re-run in a fresh process) | not run |
| per-worker memory measurement | not done |
| `TrustedBy` interpretation (§5.1) | needs confirmation |

**Is the harness ready for the remaining Tier 1 gates?** Yes for B, C, D and F.

**Is it ready for the scenarios?** Not yet: Gate E's independent reference must be built and must pass first.

## 7. Scope confirmation

**No robustness scenario outcome was computed.** A1a, A2a, A2b, A3, A4a/J3, P1, J1, J2a and J2b were not run, and no Tier 2 work was done. The harness refuses any `(study, scenario, partition)` other than the two controls, and a test checks this.

The only executions were the production-table, production-partition controls required by gates A0 and A.
