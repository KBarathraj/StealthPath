# Manuscript versions: where each one is and what state it is in

| version | location | status |
|---|---|---|
| **r4** (Option 1) | `docs/conference_2026/paper_r4/` and `docs/conference_2026/stealthpath_r4_overleaf.zip` | **Protected fallback.** Never edited after it was checkpointed. Not compiled, not submission-ready (outstanding items in `checkpoints/option1_r4/OPTION1_CHECKPOINT.md`) |
| r4 checkpoint | `docs/conference_2026/checkpoints/option1_r4/` | Byte-identical copies of r4 under `original/`, with `SHA256SUMS.txt` (11 files) |
| r4 working copy | `docs/conference_2026/option1_working/` | Editorial fixes on r4 (`WORKING_CHANGES.md`); the base r5 was built from |
| **r5** (Option 2) | `docs/final_audit/manuscript_r5/` | **Uncompiled candidate draft**: r4 plus the preregistered solver benchmark. See its `README.md` |
| earlier drafts r0–r3 | `docs/conference_2026/paper_revision/` | Markdown drafts with revision logs and verification matrices. r4 cites r3 as its full-length source |

## Verify r4 is unchanged

From `docs/conference_2026/checkpoints/option1_r4/original/`:

```
sha256sum -c ../SHA256SUMS.txt
```

All 11 lines should read `OK`.

The live r4 files should match the copies:
- `paper_r4/main.tex` = `8e2f345dfc284356f99a9950ed14af48f307bbf2ab174685e226df70551066ee`;
- `stealthpath_r4_overleaf.zip` = `25fbf3ac66239a05b79fda243f2b2f6c2dfed223eb083bd55a52722ddea070e3`.

Line-ending translation cannot change these on checkout, because `docs/conference_2026/**` is marked `-text`.

## What r4 rests on

| r4 element | evidence | check |
|---|---|---|
| frozen graph and weights | `data/goad_graph.json` `3c1bef97…`; `stealthpath/risk.py` `be87516a…` | `CENSUS_TIER1_SHA256SUMS.txt`; the `risk.py` digest is the one in r4's checkpoint |
| census (C1) | `results/conference_2026/census_*` | `python tools/verify_census_tier1.py` recomputes r4's census numbers |
| Tier 1 robustness (C2) | `results/conference_2026/robustness/`, `robustness_execution/` | the same script recomputes the cross-scenario table |
| certificate and exact search (C3) | `stealthpath/analysis/certificate.py`, `stealthpath/planners/exact_history.py` and tests | `pytest` |
| claim-by-claim evidence | `paper_r4/VERIFICATION_MATRIX.md`, `paper_r4/INDEPENDENT_AUDIT.md` | read |

How far this is reproducible, and what was not re-run: `CENSUS_TIER1_REPRODUCIBILITY.md`.

## What r5 adds

The benchmark is in `option2_benchmark/BENCHMARK_REPORT.md`, with:
- its preregistration, `18_BENCHMARK_PREREGISTRATION.md` (registered hash in `option2_benchmark/PREREG_SHA256.txt`);
- results and checksums under `results/conference_2026/benchmark/run1/`.

How the paper changed across versions, and why:
- `mentor_review/MANUSCRIPT_EVOLUTION_AND_MENTOR_RESPONSE.md`;
- `mentor_review/ORIGINAL_VS_R4_COMPARISON.md`;
- `option2_benchmark/MANUSCRIPT_INSERTION_PLAN.md`;
- `docs/final_audit/MANUSCRIPT_AUDIT.md`.

The final audits are in `docs/final_audit/`:
- algorithm comparison;
- research contribution;
- manuscript;
- reproducibility;
- publication readiness;
- the release manifest.

## Notes for a reader

- Several audit documents mention `CLAUDE.md`. That is the project's local working-notes file. It is not part of this repository, and nothing published depends on it.
- The r4 audit documents are published byte-identical to the checkpoint, so they keep those mentions.
