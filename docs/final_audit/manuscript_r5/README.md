# r5 manuscript: uncompiled candidate draft

**Status: candidate draft. It has not been compiled, and it is not submission-ready.** No LaTeX engine was available on the development machine. The source has only been linted:
- 28 `\begin` / `\end` pairs balanced;
- braces balanced;
- no control characters;
- every `\cite` has a bib entry;
- every `\ref` has a label.

No PDF exists and none is claimed.

**The protected version is r4**, at `docs/conference_2026/paper_r4/`. r4 is the fallback and is unchanged by this release. A byte-identical copy and its `SHA256SUMS.txt` are at `docs/conference_2026/checkpoints/option1_r4/`. See `docs/conference_2026/PAPER_VERSIONS.md`.

## What r5 is

r5 is r4's working copy (`docs/conference_2026/option1_working/main.tex`) with the separately preregistered solver benchmark added. Every change, with the source of every new number, is listed in `docs/final_audit/MANUSCRIPT_AUDIT.md`.

The benchmark evidence it cites:
- `docs/conference_2026/option2_benchmark/BENCHMARK_REPORT.md`;
- the preregistration `docs/conference_2026/18_BENCHMARK_PREREGISTRATION.md`;
- the raw outputs, manifests and checksums under `results/conference_2026/benchmark/run1/`.

The census and Tier 1 evidence it inherits from r4 is checked by `tools/verify_census_tier1.py`. See `docs/conference_2026/CENSUS_TIER1_REPRODUCIBILITY.md`.

| file | role |
|---|---|
| `main.tex` | IEEEtran conference source |
| `references.bib` | r4's 13 entries plus 4 added (`hart1968astar`, `ahmadi2021`, `watkins1992q`, `goel2024esorics`) |
| `figures/fig_switches_vs_k.pdf`, `figures/fig_strata.pdf` | unchanged copies of r4's figures |

## Limitations the paper states (§Limitations)

- One GOADv2 graph (783 nodes) and no second organisation.
- The weights are modelled, not calibrated against SOC detection.
- The perturbations are correlated. The 426,384 census pairs are not a sample size, and in 99.46% of the 852,768 benchmark cases the optimum equals the unperturbed one.
- The A\* speedup (18× with shared preprocessing, 3.3× per query) is largely reverse-reachability pruning. S1 with the same pruning was not measured.
- The Q-learning verdict ("dominated") holds at the registered 200-query amortisation. The break-even is about 600 queries, and replay accuracy is matched by reusing the old route.
- All exact solvers, and the reference, share the graph parsing, weights, partition and cost form. Their agreement is cross-validation of implementations, not validation of the model.
- The benchmark covers one machine and one platform, and S4 imports a Windows-only library.

## Outstanding before submission

| item | where |
|---|---|
| author names, affiliations, email | `main.tex` lines 31–32, `TODO(author)` |
| GOADv2 collection upstream version and retrieval date | `main.tex` Reproducibility, `TODO(dataset)`; `references.bib` `goad` |
| versioned ATT&CK release, SigmaHQ revision, BloodHound release | `references.bib` `attack`, `sigma`, `bloodhound`, `TODO(author)` |
| access to the full text of the references below that are cited from metadata or abstract only | this table |
| a compiled PDF, checked for layout, page limit and figure placement | — |

## Citation verification levels

Levels:
- **metadata**: bibliographic record confirmed (Crossref, publisher or proceedings record, or arXiv page);
- **abstract**: the abstract was read;
- **partial full text**: named sections were read;
- **full text**: the whole text was read.

The sources are:
- `docs/conference_2026/12_CITATION_AND_RELATED_WORK_AUDIT.md` §6, for r4's entries;
- `docs/conference_2026/option2_benchmark/RELATED_WORK_VERIFICATION.md` and `docs/final_audit/RESEARCH_CONTRIBUTION_AUDIT.md`, for the four added entries.

**No reference was verified at full text.**

| key | level | note |
|---|---|---|
| `karp1981` | metadata | Crossref, two catalogues |
| `young1991` | abstract | author preprint; cited only for what its abstract supports |
| `chakraborty2010` | metadata | official proceedings record |
| `feillet2004` | metadata | Crossref |
| `guo2022` | metadata | official proceedings record |
| `ngo2025` | metadata | official proceedings record |
| `sarraute2013` | abstract | arXiv preprint; cited for framing only |
| `youssef2026` | metadata, secondary index only | below metadata strength: publisher page unread; one sentence only |
| `aboalian2025` | metadata | Crossref |
| `hart1968astar` | metadata | Crossref |
| `ahmadi2021` | abstract | cited only for what its abstract says |
| `watkins1992q` | metadata | Crossref |
| `goel2024esorics` | metadata | Crossref (LNCS, pp. 332–352) |
| `attack`, `sigma`, `bloodhound`, `goad` | resource named, version unresolved | see the outstanding table |
