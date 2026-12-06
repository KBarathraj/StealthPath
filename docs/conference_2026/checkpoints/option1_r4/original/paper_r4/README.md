# StealthPath, conference manuscript r4 (Overleaf project)

**Status: draft.** The manuscript is a working draft and has not been submitted anywhere.

**Format: provisional.** It uses a generic IEEE-style two-column conference layout, `\documentclass[conference]{IEEEtran}`, as a working format. No venue has been chosen, and nothing in this project claims to comply with any particular venue's template.

## Contents

| path | what it is |
|---|---|
| `main.tex` | the manuscript |
| `references.bib` | bibliography (BibTeX, `IEEEtran` style). Every `TODO(author)` note in it must be resolved before submission. |
| `figures/fig_switches_vs_k.pdf` | Fig. 1: switches against k, for the census and the Tier 1 scenarios |
| `figures/fig_strata.pdf` | Fig. 2: switches by stratum, per scenario |
| `figures/figure_numbers.json` | every value plotted in the figures |
| `scripts/make_figures.py` | regenerates the figures from the frozen outputs. Run it from the repository root; it is not needed on Overleaf. |
| `VERIFICATION_MATRIX.md` | links every number in the paper to its evidence |
| `recomputed_census_checks.json` | census figures recomputed from the raw pairs during the r4 audit |
| `INDEPENDENT_AUDIT.md` | the independent audit of this draft |

## Importing into Overleaf

1. In Overleaf, choose **New Project → Upload Project** and upload `stealthpath_r4_overleaf.zip`. The ZIP sits next to this folder, in `docs/conference_2026/`.
2. Under **Menu → Settings**, set **Compiler** to **pdfLaTeX** and **Main document** to `main.tex`.
3. Click **Recompile**. Overleaf runs pdfLaTeX, then BibTeX, then pdfLaTeX twice.

The project needs only packages that ship with TeX Live: `IEEEtran`, `amsmath`, `amssymb`, `amsthm`, `graphicx`, `booktabs`, `url` and `hyperref`.

## Compiling locally

```
pdflatex main
bibtex main
pdflatex main
pdflatex main
```

## Page count

The target is six pages including references. This draft has **not been compiled**: the machine it was prepared on has no LaTeX installation, and none was installed. A static estimate puts it at about six pages:

- about 4,500 words of body text;
- two single-column figures and one table;
- 13 references.

Check the page count on the first Overleaf compile. If it runs over six pages, cut the Discussion first, not the Limitations.

## Before submission (author TODOs)

- **Authors and affiliation.** The `\author` block in `main.tex` holds placeholders.
- **Reference `youssef2026`.** Resolve it at the publisher page, or delete it together with the sentence that cites it. Today it is cited only to note that the research direction exists, and that is all it may be used for.
- **ATT&CK, SigmaHQ, BloodHound and GOAD.** Add the versioned release or commit, and the access date, for each one.
- **DOIs.** Re-resolve every DOI immediately before submission.
- **Venue.** Once one is chosen, switch to its template and check its page and anonymity rules.
