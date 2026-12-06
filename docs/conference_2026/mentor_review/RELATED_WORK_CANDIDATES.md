# Related-work candidates: verification and insertion map

**Date:** 2026-12-03. **Nothing here has been inserted into r4.** `main.tex` and `references.bib` are unchanged.

## How each candidate was verified

1. Publisher landing pages were tried first. Nature, ScienceDirect, Wiley and AAAI-OJS all blocked automated access: login redirect, HTTP 403, or a bot wall.
2. The record was then taken from **Crossref**, the DOI registry's own metadata (`api.crossref.org`). For Cody 2022 it was taken from **arXiv**.
3. Some Crossref requests hit rate limits (HTTP 429). Those are marked **not read**, not "not found".

### Verification levels

| level | meaning |
|---|---|
| **META** | bibliographic metadata confirmed in Crossref |
| **ABS** | the abstract text was read, via Crossref or arXiv |
| **FULL** | the full text was read |

No new candidate reached FULL this session. Each "supports" column below is therefore limited to what the title, venue and abstract allow. **The content-level claims must be confirmed against the full text before the paper relies on them.**

## A. The six candidates the mentor named

| # | work (as recorded in Crossref or arXiv) | level | type | what StealthPath would cite it for | real algorithm comparison? |
|---|---|---|---|---|---|
| 1 | K. Zenitani, "Attack graph analysis: An explanatory guide," *Computers & Security*, vol. 126, art. 103081, 2023. DOI 10.1016/j.cose.2022.103081 | META | journal, peer-reviewed | background on the attack-graph analysis landscape, as a survey entry point to Related Work | adjacent background (survey) |
| 2 | J. Liu, Y. Zhang, S. Zhou, J. Yang, Y. Lu, X. Zhong, "Autonomous penetration testing using reinforcement learning: A review and perspectives," *Expert Systems with Applications*, vol. 300, art. 130219, 2026. DOI 10.1016/j.eswa.2025.130219 | META | journal review | context for RL in automated pentesting; supports why a fair RL arm needs an exact reference, *once the text is read* | review; whether it compares RL with classical planning is **not verified** |
| 3 | H. P. T. Nguyen, K. Hasegawa, K. Fukushima, R. Beuran, "PenGym: Realistic training environment for reinforcement learning pentesting agents," *Computers & Security*, vol. 148, art. 104140, 2025. DOI 10.1016/j.cose.2024.104140 | META | journal | an example of RL pentesting agents trained in realistic or emulated environments; contrast with our deterministic, fully known graph | RL environment; adjacent |
| 3b | T. Nguyen, Z. Chen, K. Hasegawa, K. Fukushima, R. Beuran, "PenGym: Pentesting training framework for reinforcement learning agents," *Proc. ICISSP 2024*, SCITEPRESS, pp. 498–509. DOI 10.5220/0012367300003648 | META | conference | the earlier version of #3. Cite #3 only, unless the conference version is specifically needed | — |
| 4 | S. Ahmadi, G. Tack, D. D. Harabor, P. Kilby, "A fast exact algorithm for the resource constrained shortest path problem," *Proc. AAAI*, vol. 35, no. 14, pp. 12217–12224, 2021. DOI 10.1609/aaai.v35i14.17450 | META | peer-reviewed proceedings | modern exact RCSP solving; the natural prior art for an A*-style exact solver in our benchmark (S2). **Its method (reported elsewhere as bidirectional A* with dominance) is not verified here** | yes, within RCSP; adjacent to AD |
| 5 | L. Di Puglia Pugliese, F. Guerriero, "A survey of resource constrained shortest path problems: Exact solution approaches," *Networks*, vol. 62, no. 3, pp. 183–200, 2013. DOI 10.1002/net.21511 | META | journal survey | the taxonomy of exact RCSP methods (label-setting, label-correcting and others); grounds the Pareto (cost, hops) dominance rule beside Feillet et al. 2004 | survey |
| 6 | T. Cody, "A layered reference model for penetration testing with reinforcement learning and attack graphs," arXiv:2206.06934, 2022 | **ABS** (arXiv) | **preprint**; an IEEE venue is reported elsewhere but **not verified** | framing: the challenges of combining RL with attack graphs. Its abstract sets out systems-level challenges and a reference model. It does **not** state when RL should be preferred over planning | conceptual; no comparison |

## B. Foundational sources for a benchmark section

| work | level | use |
|---|---|---|
| E. W. Dijkstra, "A note on two problems in connexion with graphs," *Numerische Mathematik*, 1(1):269–271, 1959. DOI 10.1007/BF01386390 | META | the label-setting origin of S1 and of the unit-cost baseline |
| S. Irnich, G. Desaulniers, "Shortest path problems with resource constraints," in *Column Generation*, Springer, pp. 33–65. DOI 10.1007/0-387-25486-2_2 | META. Crossref records **no year**; the book is commonly dated 2005, but this was **not verified** | the standard chapter on RCSP labelling and dominance |
| P. E. Hart, N. J. Nilsson, B. Raphael (1968), the A* paper, DOI 10.1109/TSSC.1968.300136 | **not read** (HTTP 429) | needed if S2 is added. Verify before citing |
| C. J. C. H. Watkins, P. Dayan (1992), Q-learning, DOI 10.1007/BF00992698 | **not read** (HTTP 429) | needed if S5 is reported. Verify before citing |

## C. Re-assessment of `youssef2026` (current r4 reference)

Crossref now confirms the metadata, so it can be upgraded from INDEX to **META + ABS**:

| field | value |
|---|---|
| title | "A cascaded probabilistic framework for stealth-aware MITRE ATT&CK path prediction in active directory adversary emulation" |
| authors | Mahmoud Youssef, Nagwa L. Badr, Alshaimaa Abo-alian |
| venue | *Scientific Reports*, vol. 16, no. 1, art. 32052, published online 2026-10-13 |
| DOI | 10.1038/s41598-026-71934-z |

**Abstract (Crossref), in summary.** A three-stage cascade predicts ATT&CK **technique chains** in AD:
- an LSTM proposes candidates;
- a Markov tactic-transition gate filters them;
- a detection-rule-density re-ranker favours evasive techniques.

The abstract states that its outputs are technique chains, **not instantiated paths**.

**What this changes:**
- **Keep the citation.** The publisher page itself is still unread (login redirect), but the registry record and abstract are now verified. So `TODO(author)` can become "volume 16, article 32052".
- **The sentence in r4 Related Work can now be made precise.** It is "prediction of technique chains, not cost-optimal planning over an instantiated graph", and that statement is grounded in the abstract.
- **Not supported by the abstract:** whether its stealth score depends on history. Make no claim about it either way.
- **Correct an internal record.** `docs/execution_2026-11/03_PRIOR_ART_AND_NOVELTY.md` marks this paper FULLTEXT; `12_CITATION_AND_RELATED_WORK_AUDIT.md` later downgraded it to INDEX. Neither is right now. The correct level is ABS.

## D. Earlier-draft references (original IEEE `thebibliography`)

The original draft cited the Adelaide AD-hardening line (Goel 2022/2023/2024/2025; Guo 2023), CyberBattleSim, NASim, NASimEmu, Terranova 2024/2025 and EPPTA. r3/r4 dropped most of them:
- r3's citation audit kept only entries verified at OFFICIAL or CROSSREF level;
- Goel GECCO 2022 was INDEX-only and judged redundant with Guo AAAI-22 (`12_CITATION_AND_RELATED_WORK_AUDIT.md` §3.7).

They become relevant again **only if** r4 gains an RL/benchmark section (§E). Each must then be re-verified before use; none was re-verified this session.

## E. Proposed insertion map (not applied)

| r4 location | add | sentence it would support (limited to verified content) |
|---|---|---|
| Related Work, first sentence | Zenitani 2023 | attack-graph analysis is a mature area, surveyed in [Zenitani] |
| Related Work, RCSP paragraph | Di Puglia Pugliese & Guerriero 2013; Irnich & Desaulniers | exact RCSP methods are surveyed in [..]; our Pareto (cost, hops) labels are the standard treatment |
| Related Work, RCSP paragraph, and any benchmark | Ahmadi et al. 2021 | modern exact RCSP solvers exist [Ahmadi]; we do not claim algorithmic novelty |
| Related Work, attacker-planning paragraph | Liu et al. 2026; Nguyen et al. 2025 (PenGym); Cody 2022 | RL for automated pentesting is an active line [Liu, PenGym], and integrating RL with attack graphs raises systems-level challenges [Cody]. Our setting (a deterministic, fully known graph with an exact solver) is one where an exact method is available |
| Related Work, Youssef sentence | upgrade youssef2026 | it predicts likely technique chains rather than planning a cost-optimal instantiated path |
| Benchmark section, if Option B | Dijkstra 1959, Hart 1968*, Watkins & Dayan 1992* | names and origins of S1, S2 and S5. *Verify first |

**Not to add:** anything that would imply an adjacent-domain result proves something about AD. Specifically, no claim that PenGym's or the RL review's findings transfer to identity graphs.

## F. BibTeX (metadata as recorded in Crossref or arXiv)

```bibtex
@article{zenitani2023,
  author = {Zenitani, Kengo}, title = {Attack graph analysis: An explanatory guide},
  journal = {Computers \& Security}, volume = {126}, pages = {103081}, year = {2023},
  doi = {10.1016/j.cose.2022.103081}}
@article{liu2026review,
  author = {Liu, Jingju and Zhang, Yue and Zhou, Shicheng and Yang, Jiahai and Lu, Yuliang and Zhong, Xiaofeng},
  title = {Autonomous penetration testing using reinforcement learning: A review and perspectives},
  journal = {Expert Systems with Applications}, volume = {300}, pages = {130219}, year = {2026},
  doi = {10.1016/j.eswa.2025.130219}}
@article{nguyen2025pengym,
  author = {Nguyen, Huynh Phuong Thanh and Hasegawa, Kento and Fukushima, Kazuhide and Beuran, Razvan},
  title = {{PenGym}: Realistic training environment for reinforcement learning pentesting agents},
  journal = {Computers \& Security}, volume = {148}, pages = {104140}, year = {2025},
  doi = {10.1016/j.cose.2024.104140}}
@inproceedings{ahmadi2021rcsp,
  author = {Ahmadi, Saman and Tack, Guido and Harabor, Daniel D. and Kilby, Philip},
  title = {A fast exact algorithm for the resource constrained shortest path problem},
  booktitle = {Proc. AAAI Conference on Artificial Intelligence}, volume = {35}, number = {14},
  pages = {12217--12224}, year = {2021}, doi = {10.1609/aaai.v35i14.17450}}
@article{dipuglia2013survey,
  author = {Di Puglia Pugliese, Luigi and Guerriero, Francesca},
  title = {A survey of resource constrained shortest path problems: Exact solution approaches},
  journal = {Networks}, volume = {62}, number = {3}, pages = {183--200}, year = {2013},
  doi = {10.1002/net.21511}}
@misc{cody2022layered,
  author = {Cody, Tyler},
  title = {A layered reference model for penetration testing with reinforcement learning and attack graphs},
  howpublished = {arXiv:2206.06934}, year = {2022}, doi = {10.48550/arXiv.2206.06934},
  note = {Preprint; any published venue not verified}}
@article{dijkstra1959,
  author = {Dijkstra, E. W.}, title = {A note on two problems in connexion with graphs},
  journal = {Numerische Mathematik}, volume = {1}, number = {1}, pages = {269--271}, year = {1959},
  doi = {10.1007/BF01386390}}
@incollection{irnich2005spprc,
  author = {Irnich, Stefan and Desaulniers, Guy}, title = {Shortest path problems with resource constraints},
  booktitle = {Column Generation}, publisher = {Springer}, pages = {33--65},
  year = {TODO-verify}, doi = {10.1007/0-387-25486-2_2}}
% youssef2026 upgrade, replacing the r4 entry if approved:
@article{youssef2026,
  author = {Youssef, Mahmoud and Badr, Nagwa L. and Abo-alian, Alshaimaa},
  title = {A cascaded probabilistic framework for stealth-aware {MITRE ATT\&CK} path prediction in active directory adversary emulation},
  journal = {Scientific Reports}, volume = {16}, number = {1}, pages = {32052}, year = {2026},
  doi = {10.1038/s41598-026-71934-z}}
```
