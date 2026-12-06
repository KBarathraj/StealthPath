# 13 — Reproducibility Improvements: Run Provenance

**Date:** 2026-11-29
**Trigger:** [08](08_H5_H6_ARTIFACT_PROVENANCE.md). Establishing when
`results/h5_h6.json` was regenerated, from which code, and why it differed took
filesystem archaeology, git history, a cross-tab of two artifacts' 923 leaves, and a
controlled isolation experiment. A UTC timestamp and a commit hash would have
answered the first two in one `cat`.

**Delivered:** `stealthpath/provenance.py`, wired into `tools/run_h5_h6.py` as a
**sidecar**, with 11 tests. **No artifact was regenerated, no experiment re-run, no
training semantics touched, and no existing provenance record rewritten.**

---

## 1. What the existing runner recorded — inspected before writing anything

`tools/run_h5_h6.py` as it stood wrote, in the artifact payload:

| Recorded | Not recorded |
|---|---|
| `python`: `platform.python_version()` (`run_h5_h6.py:342`) | **UTC timestamp** |
| `graphs.base.sha256`, `graphs.perturbed.sha256` | **Git commit, and whether the tree was dirty** |
| `rl_config` (18 fields incl. seeds, episodes, α, γ, ε schedule, checkpoint interval) | **Operating system** |
| `planner_config` (allowed types, entries, `max_hops`, tie-break, traversal view) | **Dependency versions** |
| `risk_model` incl. `weights_sourced` / `weights_unsourced` **by name** | **Command-line arguments** |
| | **Output hash** |

Credit where due: the config capture is unusually complete, and — decisively for
[08](08_H5_H6_ARTIFACT_PROVENANCE.md) — **`risk_model.weights_sourced` is what
identified the cause.** The 21 → 23 change in that list is what pointed at the
`Owns` repricing. The gap was never the experiment's parameters; it was the *run's*
circumstances.

For contrast, `tools/boundary_census.py` already does better: `census_summary.json`
carries `environment: {machine, platform, python}` and re-hashes the frozen protocol
at run time. The new module generalises that habit and adds the five fields even the
census lacks.

---

## 2. Design: a sidecar, not a payload field

**This is the load-bearing decision.** `results/h5_h6.json` is cited by SHA-256 and
is compared field-for-field against earlier runs — that comparison is exactly what
[08](08_H5_H6_ARTIFACT_PROVENANCE.md) performed. Putting a timestamp or a dirty flag
inside it would make **every** re-run differ from **every** other re-run for reasons
that have nothing to do with the experiment, and would destroy the one analysis the
project actually runs on that file.

So:

```
results/h5_h6.json                  <- payload, byte-identical across identical runs
results/h5_h6.provenance.json       <- circumstances, different every run by design
```

| Property | How it is achieved |
|---|---|
| **Backward compatible** | The payload is unchanged. Every existing test, including the field-for-field artifact comparisons, passes untouched. |
| **Future runs only** | The sidecar is written by `main()` after the artifact. No existing artifact is read, rewritten or hashed into a new form. |
| **Cannot fail a run** | `sha256_of` returns `None` for a missing file; `git_state` returns `{"available": False}` outside a checkout; `dependency_versions` returns `None` per absent package. No code path raises. |
| **Output digest is of the real bytes** | The sidecar is written *after* the artifact, so `outputs.artifact.sha256` is the published digest. |

### 2.1 Fields

| Field | Content |
|---|---|
| `manifest_version` | `1`; readers tolerate added keys |
| `provenance_caveat` | the sentence in §2.2 |
| `experiment`, `generated_by` | `"H5/H6"`, `"tools/run_h5_h6.py"` |
| `utc_timestamp` | `%Y-%m-%dT%H:%M:%SZ` |
| `git` | `commit`, `branch`, `dirty`, `dirty_file_count`, `dirty_files` (capped at 64 — a provenance file is not a diff) |
| `python` | `version`, `implementation`, `build`, `hash_seed_env` (`PYTHONHASHSEED`) |
| `platform` | `system`, `release`, `machine` |
| `argv` | **basename of argv[0]** plus arguments |
| `seeds`, `config` | episodes, `max_hops`, entry points, `k`, weight floor/ceiling, `p15_declared_fraction` |
| `dependencies` | numpy, scipy, pandas, matplotlib, networkx, torch, gymnasium, stable-baselines3, sb3-contrib — version or `None` |
| `inputs` | both graph paths + SHA-256 |
| `outputs` | artifact path + SHA-256 |
| `weight_model` | sourced / unsourced / total counts **and the sourced list by name** |

### 2.2 The one sentence that matters most

> `git.commit` records the checkout, not the code that ran: if `git.dirty` is true
> the working tree differed from that commit. Inclusion of an artifact in a commit
> likewise does not establish that it was generated from that commit's code.

This is not boilerplate. **It is the exact error
[08](08_H5_H6_ARTIFACT_PROVENANCE.md) had to disprove.** The 2026-11-01
regeneration ran against an *uncommitted* `SyncLAPSPassword` change, so a bare
commit hash would have pointed at the wrong code; and `HEAD`'s artifact sits in a
commit whose `risk.py` cannot reproduce it. A reader holding only a sidecar must be
told both things, so the file says them.

### 2.3 What is deliberately NOT recorded

No username, hostname, absolute paths, environment variables beyond
`PYTHONHASHSEED`, or network identity. `argv[0]` is reduced to a basename. An
experiment artifact is a thing people publish; it should not carry the author's
machine around with it. **`test_no_personal_or_machine_identity_is_recorded`
enforces this** by searching the serialised manifest for the current username,
hostname and working directory.

`PYTHONHASHSEED` is recorded even though it is provably irrelevant to the Q-learner
(int-keyed dicts; every set of strings sorted before use — see
[08](08_H5_H6_ARTIFACT_PROVENANCE.md) §3.3). Cheap to record, expensive to
reconstruct.

---

## 3. Tests — `tests/test_provenance.py`, 11 passing

| Test | Pins |
|---|---|
| `test_sha256_of_matches_hashlib` | digest correctness |
| `test_sha256_of_a_missing_file_is_none_not_an_exception` | provenance never fails a run |
| `test_sidecar_path_rules` | `x.json` → `x.provenance.json`, beside the artifact |
| `test_git_state_reports_dirtiness_and_parses_paths_whole` | the porcelain parse — see §4 |
| `test_dependency_versions_distinguishes_absent_from_unrecorded` | `None` means "not installed", and there is no key meaning "not looked at" |
| `test_manifest_records_everything_the_h5_h6_audit_had_to_reconstruct` | all 14 required keys, input/output digests |
| `test_the_caveat_is_present_and_says_a_commit_does_not_establish_the_code` | §2.2 cannot be deleted silently |
| `test_no_personal_or_machine_identity_is_recorded` | §2.3 |
| `test_write_sidecar_round_trips` | file written, LF-terminated, parses |
| `test_the_runner_writes_a_sidecar_and_leaves_the_payload_alone` | **the integration guarantee**: `set(payload)` unchanged, no `utc_timestamp`/`git`/`argv` in the payload, sidecar complete, `outputs.artifact.sha256` matches the file |
| `test_the_accepted_artifact_is_not_touched_by_any_of_this` | both H5/H6 digests, `ec090a95…` and `7a5d92df…` |

**No experiment is run by any of them.** The integration test monkeypatches `build`
with a stub dict and writes to `tmp_path`, so the wiring is exercised without a
single exact search. Verified afterwards: both real artifacts retain their digests
and no sidecar was created in `results/`.

---

## 4. A bug found and fixed while building this

The first implementation parsed `git status --porcelain` by slicing each line at
index 3 (`XY<space>PATH`). Correct per the format — except the helper `.strip()`ed
the whole of git's stdout first, which removed the **leading space of the first
line**, so that one path lost its first character:
`DEMO_READINESS.md` was recorded as `EMO_READINESS.md`.

A silently truncated filename in a provenance record is exactly the class of defect
this module exists to prevent, and it survived a first read of the output. Fixed by
not stripping `status` output and slicing at index 2 with a `.strip()`, which is
correct either way; `test_git_state_reports_dirtiness_and_parses_paths_whole` pins
it and its docstring records why it exists.

---

## 5. Scope held

| Constraint | Status |
|---|---|
| Change the experiment objective | **No** |
| Alter training semantics | **No** — `q_learning.py`, `risk.py` and `exact_history.py` untouched |
| Regenerate the historical H5/H6 artifact | **No** — `7a5d92df…` intact, and it is read-only in the archive |
| Change the accepted working artifact | **No** — `ec090a95…` intact, mtime 2026-11-01 22:47:28 |
| Rewrite old provenance records | **No** — the manual sidecar at `results/archive/h5_h6_committed_7f70ac1.provenance.md` is unchanged; the new machine-readable format applies to future runs only |
| Change existing result formats | **No** — payload schema identical; pinned by the integration test |
| Commit or push | **No** |

Files added: `stealthpath/provenance.py`, `tests/test_provenance.py`.
File modified: `tools/run_h5_h6.py` — one import and one post-write block in
`main()`. `build()` and every computation function are untouched.

**Suite:** **453 passed, 2 skipped** (was 433 passed, 2 skipped). The 20 added tests
are the 11 here plus the 9 in `tests/test_screening_criterion.py`
([11](11_SCREENING_CRITERION_REVIEW.md) §7). `tests/test_inventory.json` was
regenerated with `tools/snapshot_tests.py` and the diff read as a report, per the
project's own gate procedure: **total 328 → 348, 20 added, none removed.** The first
full run failed exactly one test — `test_no_tests_were_silently_deleted`, the guard
whose job is to notice new tests — which is the guard working, not a defect.

---

## 6. Recommended follow-on, not done here

Deliberately left, because each is a change to a working experiment and none is
needed for the manuscript:

1. **Extend the sidecar to `tools/boundary_census.py`.** It already records
   `environment` and re-hashes the protocol; adding the manifest would give it the
   commit, dirty flag, argv and output digests too. Low risk, but it touches the
   script that produced the paper's main result, and that script should not change
   between now and submission.
2. **Pin dependencies.** `requirements.txt` is `>=`-only and there is no lockfile,
   so "which dependency versions produced the committed artifact" is permanently
   unanswerable for anything before today. A lockfile fixes it going forward. The
   H5/H6 path imports no third-party module at all (verified by AST in
   [08](08_H5_H6_ARTIFACT_PROVENANCE.md) §3.1), so this matters more for the
   learned planners than for the reported results.
3. **A test asserting the H5/H6 import closure stays third-party-free.** Proposal
   P2 of [08](08_H5_H6_ARTIFACT_PROVENANCE.md) §9. It converts "dependency versions
   cannot be established" from a gap into a non-question, and fails loudly if a
   framework is later put on that path.
4. **Same-commit atomicity, enforced.** The real failure in
   [08](08_H5_H6_ARTIFACT_PROVENANCE.md) was not a missing field; it was 28 days of
   an uncommitted regenerated artifact. A pre-commit check that `results/*.json` and
   `tests/weight_snapshot.json` move together with `stealthpath/risk.py` would have
   caught it. Process, not code — and the sidecar's `dirty: true` now makes the
   condition visible at the moment it arises.
