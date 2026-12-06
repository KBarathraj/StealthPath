# Related-work verification for the Option 2 benchmark (B6)

**Date:** 2026-12-04.

**Separate from r4.** The protected r4 `references.bib` is unchanged. Nothing here is inserted into any manuscript. This document supersedes the verification *levels* in `mentor_review/RELATED_WORK_CANDIDATES.md` where it upgrades them; that file is left as written.

## How each source was checked

**Verification levels:**

| level | meaning |
|---|---|
| **META** | bibliographic record confirmed in Crossref (`api.crossref.org/works/<doi>`) or on the arXiv abstract page |
| **ABS** | the abstract was read (Crossref `abstract` field or arXiv abstract page) |
| **PART** | part of the full text was read: named sections, verbatim |
| **FULL** | the whole text was read |

**What was tried:**
- Publisher pages (Elsevier, Wiley, Nature, AAAI OJS) block automated reads, as recorded on 2026-12-03.
- This session the PDFs of Ahmadi 2021, Cody 2022, Goel 2024 and Schwartz 2019 were downloaded. The fetch tool returned compressed bytes, and no PDF text extractor is installed on this machine. Nothing was installed. **No content claim below rests on those PDFs.**
- The arXiv API returned HTTP 429.
- ar5iv returned HTTP 500 for Cody and redirected for Schwartz.
- The arXiv HTML of Goel 2024 was readable in part.

**Source types used below:**

| type | meaning |
|---|---|
| **PR** | peer-reviewed journal or proceedings |
| **PP** | preprint |
| **SV** | survey or review |
| **ADJ** | adjacent domain, not attack graphs or AD |

## 1. Exact RCSP and labelling methods

| # | work | level | type | supports (only what the level allows) |
|---|---|---|---|---|
| 1 | P. E. Hart, N. J. Nilsson, B. Raphael, "A formal basis for the heuristic determination of minimum cost paths," *IEEE Trans. Syst. Sci. Cybern.*, 4(2):100–107, 1968. doi 10.1109/TSSC.1968.300136 | META | PR | the origin of A\* (S2). The admissibility and consistency argument used is our own (clarification v1 §5), not quoted from the paper |
| 2 | E. W. Dijkstra, "A note on two problems in connexion with graphs," *Numer. Math.*, 1(1):269–271, 1959. doi 10.1007/BF01386390 | META (2026-12-03) | PR | label-setting origin of S1, and of baselines B1/B2 |
| 3 | E. Q. V. Martins, "On a multicriteria shortest path problem," *EJOR*, 16(2):236–245, 1984. doi 10.1016/0377-2217(84)90077-8 | META | PR | the multicriteria (Pareto-label) shortest-path line behind (cost, hops) labels. **Method not verified beyond the title** |
| 4 | D. Feillet, P. Dejax, M. Gendreau, C. Gueguen, "An exact algorithm for the elementary shortest path problem with resource constraints: application to some vehicle routing problems," *Networks*, 44(3):216–229, 2004. doi 10.1002/net.20033 | **ABS** | PR, ADJ (vehicle routing) | abstract: an exact procedure that "extends the classical label correcting algorithm". It supports describing S3 as the label-correcting family |
| 5 | S. Irnich, G. Desaulniers, "Shortest path problems with resource constraints," in *Column Generation*, Springer, pp. 33–65. doi 10.1007/0-387-25486-2_2 | META (Crossref records **no year**) | SV chapter | standard RCSP labelling and dominance reference. Cite the year only once it is verified |
| 6 | L. Di Puglia Pugliese, F. Guerriero, "A survey of resource constrained shortest path problems: exact solution approaches," *Networks*, 62(3):183–200, 2013. doi 10.1002/net.21511 | META (2026-12-03) | SV | exact RCSP taxonomy |
| 7 | S. Ahmadi, G. Tack, D. D. Harabor, P. Kilby, "A fast exact algorithm for the resource constrained shortest path problem," *Proc. AAAI*, 35(14):12217–12224, 2021. doi 10.1609/aaai.v35i14.17450 | **ABS** (upgraded from META) | PR | abstract: heuristics "on top of a bidirectional A\* algorithm", solving all benchmark instances to optimality, with runtimes improved "by up to four orders of magnitude" on large networks. **Supports:** exact A\*-based RCSP solvers are established prior art, so S2 is not an algorithmic contribution. **Not verified:** the number of resources, the heuristic construction, the instance family |

**Where the benchmark sits.** Our problem has one *resource* (hops ≤ 20) plus a state-dependent cost (the category set). S1–S4 are textbook members of the label-setting, A\*, label-correcting and DP families. **No novelty is claimed for any solver.** The benchmark's contribution is the measurement on this objective and graph.

## 2. RL for penetration testing

| # | work | level | type | supports |
|---|---|---|---|---|
| 8 | C. J. C. H. Watkins, P. Dayan, "Q-learning," *Machine Learning*, 8(3–4):279–292, 1992. doi 10.1007/BF00992698 | META | PR | the origin of S5 |
| 9 | J. Schwartz, H. Kurniawati, "Autonomous penetration testing using reinforcement learning," arXiv:1905.05965, 2019 | **ABS** (arXiv page) | **PP** (no venue field) | abstract: tabular and neural Q-learning; "only practical for smaller networks and numbers of actions". It contrasts model-free RL with model-based planning. **Not verified:** whether it compares against an exact or planning solver (body unread) |
| 10 | T. Cody, "A layered reference model for penetration testing with reinforcement learning and attack graphs," arXiv:2206.06934, 2022 | ABS | **PP** (abs page shows no venue; any published version **not verified**) | framing: no consensus on network representation for RL. **Do not cite** for when RL is preferable to planning; the abstract does not say |
| 11 | J. Liu et al., "Autonomous penetration testing using reinforcement learning: A review and perspectives," *ESWA*, 300:130219, 2026. doi 10.1016/j.eswa.2025.130219 | META | SV | existence of an RL-pentesting review. **Content unread; no arXiv version found by web search** |
| 12 | H. P. T. Nguyen et al., "PenGym," *Computers & Security*, 148:104140, 2025. doi 10.1016/j.cose.2024.104140 | META | PR | RL agents trained in realistic environments. Content unread |

## 3. Attack-graph and Active Directory planning

| # | work | level | type | supports |
|---|---|---|---|---|
| 13 | D. Goel, K. Moore, M. Guo, D. Wang, M. Kim, S. Camtepe, "Optimizing cyber defense in dynamic Active Directories through reinforcement learning," arXiv:2406.19596; accepted at **ESORICS 2024** (arXiv Comments field) | **PART**: §1, §3, §4.2–4.3 read verbatim; §4.4 partly | PR (ESORICS acceptance per arXiv; proceedings DOI **not verified**) | **The closest AD prior art.** The attacker maximises the *probability* of reaching DA over dynamic graph snapshots, and is trained with PPO (reward 1 at DA, else 0). §3 gives each edge a detection probability that ends the attack. Graphs are synthetic, from DBCreator. **Contrast with StealthPath:** a deterministic, frozen real collection; an additive history-dependent cost minimised exactly; an RL arm benchmarked against an exact optimum. Do not claim they lack history: their state carries a checkpoint set and failed attempts |
| 14 | K. Zenitani, "Attack graph analysis: an explanatory guide," *Computers & Security*, 126:103081, 2023 | META (2026-12-03) | SV | attack-graph background |
| 15 | M. Youssef, N. L. Badr, A. Abo-alian, *Sci. Rep.* 16:32052, 2026 | ABS (2026-12-03) | PR | technique-chain prediction, not instantiated paths. Already in r4, upgraded in `option1_working` only |
| — | Guo et al. (AAAI 2022/2023 AD edge-blocking) | as recorded in r4's audit (OFFICIAL/CROSSREF) | PR | already in r4 as `guo2022`. Not re-verified here |

**Searched, not adopted:** "Practical graph optimisation and AI-driven models for AD security hardening" (arXiv 2607.22009). The search engine could not confirm its date or nature, so it is not cited.

## 4. Citation map for a possible r5 benchmark section (not applied)

| sentence it would support | cite | permitted wording limit |
|---|---|---|
| S1 is label-setting [Dijkstra], with Pareto (cost, hops) labels as in multicriteria/RCSP labelling [Martins; Irnich & Desaulniers; Di Puglia Pugliese & Guerriero] | 2, 3, 5, 6 | "as in", not "following the method of" |
| S2 is A\* [Hart] with an admissible, consistent static lower bound; exact A\*-based RCSP solvers are established [Ahmadi] | 1, 7 | no claim about Ahmadi's heuristic |
| S3 is label-correcting [Feillet et al.] | 4 | "label-correcting family" only |
| S5 is tabular Q-learning [Watkins & Dayan]; earlier pentesting work found tabular Q-learning practical only for small networks [Schwartz & Kurniawati] | 8, 9 | abstract-level claim, cited as a preprint |
| RL for AD attack/defence has been studied with probabilistic success and detection on synthetic graphs [Goel et al.] | 13 | as in §3 of this document |

## 5. BibTeX (new entries only; as recorded at the stated level)

```bibtex
@article{hart1968astar,
  author = {Hart, Peter E. and Nilsson, Nils J. and Raphael, Bertram},
  title = {A Formal Basis for the Heuristic Determination of Minimum Cost Paths},
  journal = {IEEE Transactions on Systems Science and Cybernetics},
  volume = {4}, number = {2}, pages = {100--107}, year = {1968},
  doi = {10.1109/TSSC.1968.300136}}
@article{watkins1992q,
  author = {Watkins, Christopher J. C. H. and Dayan, Peter},
  title = {Q-learning}, journal = {Machine Learning},
  volume = {8}, number = {3--4}, pages = {279--292}, year = {1992},
  doi = {10.1007/BF00992698}}
@article{martins1984,
  author = {Martins, Ernesto Queir{\'o}s Vieira},
  title = {On a multicriteria shortest path problem},
  journal = {European Journal of Operational Research},
  volume = {16}, number = {2}, pages = {236--245}, year = {1984},
  doi = {10.1016/0377-2217(84)90077-8}}
@article{feillet2004,
  author = {Feillet, Dominique and Dejax, Pierre and Gendreau, Michel and Gueguen, Cyrille},
  title = {An exact algorithm for the elementary shortest path problem with resource constraints: Application to some vehicle routing problems},
  journal = {Networks}, volume = {44}, number = {3}, pages = {216--229}, year = {2004},
  doi = {10.1002/net.20033}}
@misc{schwartz2019,
  author = {Schwartz, Jonathon and Kurniawati, Hanna},
  title = {Autonomous Penetration Testing using Reinforcement Learning},
  howpublished = {arXiv:1905.05965}, year = {2019}, note = {Preprint}}
@misc{goel2024esorics,
  author = {Goel, Diksha and Moore, Kristen and Guo, Mingyu and Wang, Derui and Kim, Minjune and Camtepe, Seyit},
  title = {Optimizing Cyber Defense in Dynamic Active Directories through Reinforcement Learning},
  howpublished = {arXiv:2406.19596}, year = {2024},
  note = {Accepted at ESORICS 2024 per arXiv; proceedings DOI and pages to verify before citing as proceedings}}
```

Entries from 2026-12-03 (Ahmadi, Di Puglia Pugliese, Dijkstra, Irnich, Zenitani, Liu, PenGym, Cody, Youssef) are in `mentor_review/RELATED_WORK_CANDIDATES.md` §F and are not repeated here.

## 6. Still to do before any of this is cited

1. Read Ahmadi 2021 in full, from a text-extractable PDF, if its heuristic is to be described.
2. Find the Goel ESORICS 2024 LNCS DOI.
3. Find the year for Irnich & Desaulniers (the book is commonly dated 2005; unverified).
4. Read the Schwartz body for any planner comparison.
5. Find the Cody venue.
