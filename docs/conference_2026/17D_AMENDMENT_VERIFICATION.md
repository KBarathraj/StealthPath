# 17D — Amendment v1.1 Verification

**Date:** 2026-11-30

## 1. Identities

| artifact | SHA-256 | state |
|---|---|---|
| `17_ROBUSTNESS_PREREGISTRATION.md` (**v1**) | **`defcba1dfbe3f69582d9d5552989adc8d4a6c6787e1bd939e8759c684c00950a`** | unchanged, read-only, verified by `sha256sum -c` after the amendment was written |
| `17C_ROBUSTNESS_PROTOCOL_AMENDMENT_V1_1.md` (**v1.1**) | **`ff6583308feabe6835751ef031b5076536d2ad4d540bd7356bfcfbfede7e08a2`** | frozen, read-only, sidecar `.sha256` |
| `robustness/scenarios_v1.json` | **`44c023843d97e9cdd613c4f62f8c4d68416b979400c68005986b90d66f5b4ef2`** | unchanged, read-only |
| `tools/count_baseline_cooptimal.py` (pre-flight) | `ac77c1ca958bbce433d50369e9573f35dc663df6b49fab514bee1df9cc9c3fba` | new |
| `results/conference_2026/baseline_ties/cooptimal_summary.json` | `07a7205412aa6fd0a4bb32a352dfb2b5b0b4d0e90eb25ce306aceba4b1efbbf3` | new |
| `results/conference_2026/baseline_ties/cooptimal_type_sequence_pairs.jsonl.gz` | `16f5585daff7597e594e8aa0e1442ad6279879df55ed170a7f8dc438b96dc4e2` | new, 123,577 rows |

## 2. Approval matrix

| # | instruction | where applied in 17C | status |
|---|---|---|---|
| 1 | preserve v1 and the scenario file; separate amendment citing the v1 hash and naming every provision touched | header; §0 provision table; §1 | **done** — both digests re-verified unchanged |
| 2 | A2 renamed *category-peer sourced-weight substitution scenario*; 9/11 outside range; 21 of 32 on `CanRDP`/`CanPSRemote` single-value bands; no bracketing; no widening; no invented neighbours | §2 | **done** |
| 3 | subsumption applies to sourced pairs, constrains A3 not A2; `.weight` consumed, `.conditional` not; tie rule, three tie-driven changes, `SyncLAPSPassword` clamp; not calibrated | §3 | **done** |
| 4 | keep `acl_residual_unsourced`; four types unsourced with empty channels; no verified shared meaning; experimental partition; withdraw `acl_cred_object` | §4 | **done** |
| 5 | P2a, P2b, P3 dropped; no invented mappings; P5 deferred, out of Tier 1, described as mixed merge-and-split; no Tier 2 | §5 | **done** |
| 6 | J3 ≡ A4a, computed once, aliases only, not independent evidence | §6 | **done** |
| 7 | production `k = 1` anchor retained; policy recorded; tie count established before execution; no policy change between partitions; tie-break changes not counted as sensitivity | §7 | **done** — and the count surfaced §4 below |
| 8 | Tier 1 list; primary outcome; descriptive secondaries; no tests; Tier 2 not authorised | §8 | **done** |
| 9 | all seven gates retained and clarified, none weakened; failed gate stops the scenario | §9 | **done** — Gates A0/A gain explicit reconciliation; D is strengthened (§3 below) |
| 10 | directional expectation kept as falsifiable, not a theorem; derivation and failure mode; > 84 = mechanism incomplete | §10 | **done** — the per-route inequality `R_P1(P) ≤ R_P0(P)` *is* a theorem and is labelled so; the count bound is not |

## 3. Finding: a principal-resolution defect in the r3 non-switch validator — no effect on its results

While specifying Gate D, I found that the validation scripts behind `15_…md` and
r3 §9.6 (`validate_non_switch_reference.py`, `…_interior.py`, `…_resume.py`)
resolve each census principal **by name**. Two principal names also denote
`CertTemplate` nodes:

| name | `User` node | `CertTemplate` node |
|---|---:|---:|
| `ADMINISTRATOR@ESSOS.LOCAL` | 268 | 9 |
| `ADMINISTRATOR@SEVENKINGDOMS.LOCAL` | 672 | 362 |

So for those two principals — 35,532 of the 426,300 validated pairs — the
reference searched from two source nodes, where the census used the `User` node
only. This is the object-identity collapse r2 §3H warned against, reintroduced in
my own code.

**It provably changed no validation result.** Both `CertTemplate` nodes have **0
out-edges** in the expansion view. A perturbation only retypes an existing edge,
so they have 0 out-edges in all 17,766 perturbed graphs too. As an extra source,
each contributes one label at hop 0 that is never expanded and can never be
selected, since selection requires a target and `h > 0`. The reference's answer
on those pairs is identical to a `User`-only search. In addition, the cost check
was logically sound regardless: an extra source can only lower the reference's
optimum, so agreement with the stored cost still certifies the production
optimum.

**Disposition:** v1.1 Gate D now requires resolution by `(name, kind = User)` with
exactly one match asserted. The pre-flight script already does this. The three
r3 validator scripts are left **unchanged**, because they are the record of what
produced the r3 numbers and their hashes are cited in r3 §13. A future r4 should
carry a one-line disclosure.

## 4. Finding: the census's primary count is anchor-dependent on 8 pairs — and its H-B3 exception is one of them

The tie count required by instruction 7 found something about the **primary
census**, not the robustness study.

- 123,577 of 426,384 pairs have several distinct optimal type sequences at `k = 1`.
- On **8** of them the co-optimal sequences differ in repeat mass, so the
  registered switch test, which re-prices the anchor, depends on which one the
  production tie-break picked. All 8 are `SQL_SVC`.
- **Configuration 7000** (`GenericWrite → CanPSRemote`) is a census switch only
  because production anchored on the `R = 4.0` co-optimum; the `R = 0` co-optimum
  is optimal at both endpoints (`k₁ = k_K = 15.1`). **It is the census's single
  `k* = 1.0` switch** — the H-B3 "literal 83/84" exception, which `04_…md` §4.3
  describes as switching "throughout the interval". It is in fact two routes
  **tied at `k = 1`**.
- The other 7 would become switches under their higher-`R` co-optimum.
- Over all choices of co-optimal anchor, the registered count of **84** lies in
  **[83, 91]**.

Every number here comes from arithmetic on stored census costs plus the exact
integer enumeration, which reproduced all 426,384 stored `k = 1` optima.

**What this does and does not change.** The registered definition anchors on the
route the production search returns, so **84 is the correct count under the
registered definition**, and the census record is not wrong. What changes is the
interpretation of two r3 statements: H-B3's literal exception is a tie-break
artifact rather than an interval-wide switch, and one of the 84 — one of the 32
unsourced-involving ones, since `CanPSRemote` is unsourced — is not a
substantive route change. Nothing in r3, `04_…md` or any frozen artifact has been
edited. This is for the author's r4 decision (decision 8).

## 5. Remaining unresolved decisions

| # | decision | current setting |
|---|---|---|
| 1 | how r4 reports §4: keep 84 as the registered count and add the [83, 91] anchor range and the H-B3 reinterpretation, or also report an anchor-free count | **open** — author |
| 2 | add the §3 validator disclosure to r4 | **open** — author; recommended |
| 3 | P5 | deferred, out of Tier 1 |
| 4 | Tier 2 (A1b, A1c, A4b, P4) | not authorised |
| 5 | the A2 single-value remote-execution bands | used as derived and disclosed (17C §2) — no further decision needed unless you want them held at production as a documented exception |
| 6 | review of v1.1, after which Tier 1 may run | **open** — author |

## 6. Confirmation of scope

**No robustness experiment has run.** No scenario, partition, joint cell or gate
was executed; no alternative weight table or partition was used to compute any
cost, route, switch or certificate outcome; and no `k > 1` quantity was computed
for any purpose.

The only computation in this pass was the pre-flight of 17C §7.2: an enumeration
of co-optimal **`k = 1`** routes under the **production** weights and partition
(18 s on 12 workers), plus read-only arithmetic on stored census costs.

| not modified | verified |
|---|---|
| r3 (`stealthpath_conference_r3.md`) | `117a92b9…` unchanged |
| production weight table (`stealthpath/risk.py`) | `be87516a…` unchanged |
| frozen graph | `3c1bef97…` unchanged |
| original census outputs | `census_pairs.csv.gz` `81bea09b…`, `census_summary.json` `06817de0…` unchanged |
| original preregistration | `d6b78678…` unchanged |
| v1 protocol, scenario file | §1 |
| historical artifacts, hypotheses, the r3 validator scripts | unchanged |
| git | nothing committed or pushed |
