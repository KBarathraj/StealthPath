# Figure and table provenance index — r1

**Date:** 2026-11-29. Every figure and every table in
`stealthpath_conference_r1.md`, with its generating script, its source artifact, and
the audit verdict. **No figure was regenerated for this revision**; all three were
audited in place against their source data and against the tables they sit beside.

---

## 1. Figures

### C1 — `figC1_switch_rate_vs_K.png` — **KEEP**

| | |
|---|---|
| Script | `tools/figure_boundary_census.py::_fig_switch_rate_vs_k` |
| Source | `census_summary.json → k_sensitivity_pair_level` |
| Cited in | §9.3 |
| Communicates | **the main boundary result**: the K-sensitivity function, 31 → 94 |

**Audit.** Axes labelled with units (`penalty interval top K`; pairs with a
history-vs-static route change). **`ylim` starts at 0** (`set_ylim(0, max(top*1.35,
0.5))`) — no truncated baseline inflating a rare effect. Each point is annotated with
its **raw count**, so numerator and denominator are legible from the figure itself.
Every label is recomputed from the artifact at render time; the script warns if
`is_full_census` is false. Consistent with §9.3's table: 31 / 58 / 84 / 90 / 94.

**Caption requirement.** The figure annotates "model operating point k = 1.2", while
the paper's **preregistered primary interval is K = 2**. The caption must state both
and say which the headline uses, or a reader will take 31 as the headline.

### C2 — `figC2_dB_vs_dR.png` — **KEEP**

| | |
|---|---|
| Script | `tools/figure_boundary_census.py::_fig_db_vs_dr` |
| Source | `census_switches.json` (84 records) |
| Cited in | §9.4 |
| Communicates | **the mechanism**: all 84 switches sit in the `ΔB ≥ 0, ΔR < 0` quadrant |

**Audit.** Axes correctly labelled with the sign convention stated explicitly
(`k=K optimum − k=1 optimum`), which matters because the whole claim is about signs.
Consistent with §9.4: `ΔB ∈ [0.0, 2.5]`, `ΔR ∈ {−4.0, −3.6, −3.5, −0.3}`. This is the
figure that carries the paper's causal claim and it is the one a reviewer will check
hardest, so the quadrant boundaries must be drawn.

**Caption requirement.** State that only the **84 switches** are plotted, not the
426,300 non-switches. A reader could otherwise take the scatter for the whole census.

### C3 — `figC3_switch_rate_by_entry.png` — **KEEP, with the caption below**

| | |
|---|---|
| Script | `tools/figure_boundary_census.py::_fig_switch_rate_by_entry` |
| Source | `census_summary.json → exploratory_breakdowns.by_entry`, plus per-principal `R` and hops recomputed from the frozen graph |
| Cited in | §9.4 |
| Communicates | **concentration**: 19 of 24 bars are zero |

**Audit.** Units verified: `rates = 100.0 * v["rate"]` against an x-label reading
`(%)` — **they match**. Non-zero bars are annotated `k/n` (e.g. `46/17,766`), so the
tiny magnitudes cannot be misread from bar length alone. Each row is labelled with
that principal's unperturbed `R` and hop count, which is exactly the explanatory
variable §11 relies on. Zero-rate entries are drawn in grey rather than omitted —
correct: **the 19 zeros are part of the finding.**

**Caption requirement.** Say that the largest bar is 46 of 17,766 = 0.26 %, so no
reader takes bar length for frequency. This is the one figure where a rare event
could be made to look common, and the `k/n` annotations plus a stated maximum are
what prevent it.

### Deliberately not added

- **A certificate-agreement chart.** Four counts (0, 0, 0, 0 over 426,384 / 2,084 /
  84) do not need a figure. §9.6's table is clearer.
- **A static-vs-history cross-tab chart.** A 2 × 2 of counts is a table (§9.3).
- **Any figure of the synthetic graph generator.** Its edge mix is inverted against
  real AD; a statistic over it describes the generator, not Active Directory, and no
  such number appears in this paper.

### Policy: figures are not digest-pinned, and that is the design

`tools/figure_*.py` strip matplotlib's `<dc:date>`, salt SVG element ids and
normalise line endings, so regeneration is byte-identical and a rebuild is not a
whole-file diff. What is pinned by `tests/test_reported_figures.py` is **the
numbers**. A sha256 assertion over the PNGs would fail on any plotting-library bump
while proving nothing about the claim. The two **graph** artifacts *are* hash-cited,
and the asymmetry is intentional: a graph is evidence, a figure is a rendering of
evidence.

---

## 2. Tables

Every table, with the command or artifact that produced its numbers. All were
recomputed for [09](../09_MANUSCRIPT_EVIDENCE_AUDIT.md) independently of
`census_summary.json`.

| § | Table | Source | Recomputed |
|---|---|---|---|
| 3.4 | Positioning: objective × side × history-dependence | [12](../12_CITATION_AND_RELATED_WORK_AUDIT.md) | n/a (editorial) |
| 5.1 | Weight-model accounting (35 / 23 / 12; 14 ATT&CK; 18 `NONE_FOUND`) | `stealthpath/risk.py::PROVISIONAL_WEIGHTS` | ✅ this session |
| 7.2 | What the certificate certifies / does not | `stealthpath/analysis/certificate.py` | ✅ source read |
| 8.1 | Collection properties, both concentration denominators | `data/goad_graph.json` (`3c1bef97…`) | ✅ both denominators |
| 8.2 | Perturbation design (658 / 27 / 17,766 / 24 / 426,384) | `tools/boundary_census.py` + raw CSV | ✅ row and key counts |
| 8.4 | Registered hypotheses | `03_BOUNDARY_PREREGISTRATION.md` (`d6b78678…`) | ✅ hash matched |
| **9.1** | **24-principal baseline: hops, `C₁`, `B`, `R`, `C₂`** | 48 exact searches on the frozen graph | ✅ **fully recomputed** |
| 9.2 | Census completeness | `census_summary.json` + raw CSV | ✅ |
| **9.3** | **K-sensitivity: 31 / 58 / 84 / 90 / 94** | raw CSV `switch_at_*` columns | ✅ **plus nesting verified, 0 violations** |
| 9.3 | Rate at four units (pair / configuration / edge / principal) | raw CSV | ✅ 84, 76, 24, 5 |
| 9.3 | Static-vs-history contrast, and the 2 × 2 cross-tab | raw CSV `static_change_vs_baseline` × `route_change` | ✅ **new this session** |
| 9.4 | Mechanism: `ΔR`, `ΔB`, `k*` | raw CSV + `census_switches.json` | ✅ |
| 9.5 | Screen properties, both on-route definitions | raw CSV + 24 recomputed baseline routes | ✅ **64/84 vs 84/84 is new** |
| 9.6 | Certificate validation | `census_summary.json → certificate_accuracy` | ✅ |
| 9.8 | Hypothesis outcomes | §10 | ✅ |
| **10.1** | **Four resampling schemes** | raw CSV, seed 20261129 | ✅ **registered reproduced exactly; two schemes new** |
| **10.2** | **H-B2 statistics** | raw CSV, seed 20261129 | ✅ **mean, CI, p, 7/17/634 all reproduced to the last digit** |
| 10.2 | Effect size: risk difference, risk ratio | raw CSV | ✅ **new** |
| 10.4 | Deviations D1–D5 | this audit | n/a |
| 12 | Limitations | — | n/a |
| 13 | Artifacts and hashes | `sha256sum` | ✅ all five re-verified |

### Consistency checks performed between figures and tables

| Check | Result |
|---|---|
| C1's points == §9.3's K table | ✅ 31 / 58 / 84 / 90 / 94 |
| C2's extents == §9.4's `ΔB` / `ΔR` ranges | ✅ |
| C3's bars == §9.4's per-principal counts (46 / 14 / 8 / 8 / 8, 19 zeros) | ✅ |
| C3's units == its axis label | ✅ `100 × rate` against `(%)` |
| Every figure's denominator == 426,384 or 17,766 as labelled | ✅ |
| No figure plots a synthetic-graph statistic | ✅ |

---

## 3. Regeneration

```powershell
python tools/figure_boundary_census.py
```

Reads `results/conference_2026/census_summary.json` and `census_switches.json`, plus
the frozen graph for the per-principal `R` and hop labels; writes C1–C3 to
`results/conference_2026/figures/`. Deterministic. It warns rather than silently
proceeding if `is_full_census` is false, which is the guard that matters: a figure
built from a partial run must not look like one built from the census.
