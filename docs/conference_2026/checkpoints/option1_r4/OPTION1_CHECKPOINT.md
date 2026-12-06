# Option 1 checkpoint: r4 conference manuscript (protected fallback)

| | |
|---|---|
| Created | 2026-12-04 |
| Status | **PROTECTED DRAFT — NOT SUBMISSION-READY.** The outstanding items are listed in §3–§5. |
| Rule | The files under `original/` are byte-identical copies of the r4 deliverables and must never be edited. Editorial work belongs in `docs/conference_2026/option1_working/`. |

## 1. Contents and SHA-256

The live originals are still at their source paths: `docs/conference_2026/paper_r4/` and `docs/conference_2026/stealthpath_r4_overleaf.zip`. The copies here were verified identical by hash comparison when they were made. Every copied file is hashed in `SHA256SUMS.txt`. The principal files are:

| file | path (checkpoint copy) | SHA-256 |
|---|---|---|
| Overleaf ZIP | `original/stealthpath_r4_overleaf.zip` | `25fbf3ac66239a05b79fda243f2b2f6c2dfed223eb083bd55a52722ddea070e3` |
| manuscript | `original/paper_r4/main.tex` | `8e2f345dfc284356f99a9950ed14af48f307bbf2ab174685e226df70551066ee` |
| bibliography | `original/paper_r4/references.bib` | `2a8d4b353e1503169fc229e79a3b076617cbdf632c4e34c621f49d9b0a3f23ba` |
| Fig. 1 | `original/paper_r4/figures/fig_switches_vs_k.pdf` | `3305b2ea3725733c32b6e6585ffafc64009e9fdae3208c00af733083fa6bb0e8` |
| Fig. 2 | `original/paper_r4/figures/fig_strata.pdf` | `3b31b34bdfbaf809d5891749c842bde6a12796cf660c50040b581a562260973a` |
| figure values | `original/paper_r4/figures/figure_numbers.json` | `45b20b3e3259c922595ef05e8b2784a4a975fd08143bfa870452506306975134` |
| figure script | `original/paper_r4/scripts/make_figures.py` | `317fc9fa26966baf9ee7e9cc16df45776fc26cb36397deb23bdfffb40f3289b7` |
| verification matrix | `original/paper_r4/VERIFICATION_MATRIX.md` | `a13f399137eeb9a7e66edae6a7083d293ddc4f6e204566fb56c7039f81c82eb2` |
| independent audit | `original/paper_r4/INDEPENDENT_AUDIT.md` | `5835952fe393720fbf6865334a6dccb00240656553bc605ebbd68383cd5e2691` |
| README | `original/paper_r4/README.md` | `991e955da420d27655009886e36dc10a27f430029e00cd4171d07b9644f77d4c` |
| census checks | `original/paper_r4/recomputed_census_checks.json` | `c03a9f970b0be6334563e43e029a250dc3336b3269faacd3d7a33b539e52a165` |

**Compiled PDF: none exists.** r4 has never been compiled, because no LaTeX engine is installed on the development machine. No PDF is included and none is claimed.

### Frozen experimental inputs r4 rests on (not copied; hashes recorded)

| input | SHA-256 |
|---|---|
| `data/goad_graph.json` | `3c1bef97f75df7d224a1e35767cdb3bdf0cb3348b8dd8bbff0d777f924a65ba2` |
| `stealthpath/risk.py` | `be87516a3848be9ad781cc317f51d8cc676b5941230e8eabaa0881b1f3bfd06f` |
| `docs/conference_2026/03_BOUNDARY_PREREGISTRATION.md` | `d6b78678bd25a11a91c6458b8222a12d19b63d27ac714565dac8ff46a94d72c9` |
| `docs/conference_2026/17_ROBUSTNESS_PREREGISTRATION.md` | `defcba1dfbe3f69582d9d5552989adc8d4a6c6787e1bd939e8759c684c00950a` |
| `results/conference_2026/census_pairs.csv.gz` | `81bea09b577d8ed1dd4ef8088b085ea8976502edc407490d571d8f112d3bdd10` |
| `results/conference_2026/census_summary.json` | `06817de0c8c0475491b7e71be1cba7eee51128a5a738445d823d05160e5efedb` |

The Tier 1 per-scenario summary digests are listed in `docs/conference_2026/robustness_execution/TIER1_RESULTS.md` §1.

## 2. Compilation status and page count

- **Not compiled.** The page count is an *estimate*: about 6 pages in IEEEtran two-column. That rests on about 4,880 words, 2 figures, 1 table and 13 references. It must be measured on the first Overleaf compile.
- A static LaTeX review (independent audit) found no compile-breaking errors: braces, environments, labels, cites and figure paths were all checked.

## 3. Author information still required

- `\author` block: names, affiliation and e-mail are placeholders (`TODO(author)`, `main.tex` lines 24–25).
- Acknowledgements, an availability statement and an anonymisation decision all depend on the venue.

## 4. Reference verification still required

| ref | status | needed |
|---|---|---|
| `youssef2026` | Metadata and abstract verified via Crossref (2026-12-03): vol. 16, art. 32052. The r4 bib still carries the older INDEX entry and a TODO. Publisher page unread. | Apply the upgrade in the working copy only. |
| `attack`, `sigma`, `bloodhound`, `goad` | Resource named, no version | Versioned release or commit, plus access date, for each. |
| all DOIs | Verified in earlier audits | Re-resolve immediately before submission. |
| `sarraute2013` | Preprint | Keep it labelled as a preprint. |

## 5. Venue-specific checks still required

- No venue has been chosen. IEEEtran is a *provisional* layout and compliance with any venue is not claimed.
- Once a venue is chosen, the following must be checked: page limit, and whether references count towards it; anonymity rules; template class options; copyright notice; the paper-size and font-embedding (PDF/A) rules.

## 6. Working copy

`docs/conference_2026/option1_working/` is a copy of `paper_r4/` taken at the same moment. All editorial and reference corrections for Option 1 go there. The protected originals are not touched.
