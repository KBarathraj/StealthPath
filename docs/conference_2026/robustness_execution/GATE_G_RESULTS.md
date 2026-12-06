# Gate G: Principal Identity Integrity

**Result: PASSED**, 2026-12-01. This is a **newly reproduced** result. The identities were first measured in 17F §3.1, and 17E §1 fixed the expected table.

Output: `results/conference_2026/robustness/G/gate_g.json` (SHA-256 `514e557f…`). Gate G also runs in the parent process and inside every worker initialiser of the A0 and A runs, and it passed there each time.

| criterion (17E §1) | result |
|---|---|
| 24 registered names (`census_summary.json` → `frame.entry_names`) | yes |
| names distinct | yes |
| each resolves to exactly one `kind == User` node | yes, 24 of 24 |
| 24 resolved IDs pairwise distinct | yes |
| resolution equals the 17E §1 table | yes |
| CertTemplate collisions exactly as recorded | `ADMINISTRATOR@ESSOS.LOCAL` → node 9; `ADMINISTRATOR@SEVENKINGDOMS.LOCAL` → node 362. No others. |
| CertTemplate IDs excluded from every source set | yes (also asserted in every worker) |
| out-degree of nodes 9 and 362 in the expansion view | 0 and 0 |
| every output row carries `entry_node_id` | yes: the A0 and P0 `pairs.csv.gz` files |

**Resolved IDs:**

| name | node | name | node |
|---|---|---|---|
| DROGON@ESSOS.LOCAL | 261 | VAGRANT@SEVENKINGDOMS.LOCAL | 671 |
| DAENERYS.TARGARYEN@ESSOS.LOCAL | 265 | ADMINISTRATOR@SEVENKINGDOMS.LOCAL | 672 |
| VAGRANT@ESSOS.LOCAL | 267 | CERSEI.LANNISTER@SEVENKINGDOMS.LOCAL | 673 |
| ADMINISTRATOR@ESSOS.LOCAL | 268 | ROBERT.BARATHEON@SEVENKINGDOMS.LOCAL | 674 |
| TYRON.LANNISTER@SEVENKINGDOMS.LOCAL | 336 | RENLY.BARATHEON@SEVENKINGDOMS.LOCAL | 675 |
| ROBB.STARK@NORTH.SEVENKINGDOMS.LOCAL | 381 | TYWIN.LANNISTER@SEVENKINGDOMS.LOCAL | 676 |
| VAGRANT@NORTH.SEVENKINGDOMS.LOCAL | 382 | JAIME.LANNISTER@SEVENKINGDOMS.LOCAL | 677 |
| CATELYN.STARK@NORTH.SEVENKINGDOMS.LOCAL | 383 | JOFFREY.BARATHEON@SEVENKINGDOMS.LOCAL | 678 |
| EDDARD.STARK@NORTH.SEVENKINGDOMS.LOCAL | 384 | MAESTER.PYCELLE@SEVENKINGDOMS.LOCAL | 679 |
| ADMINISTRATOR@NORTH.SEVENKINGDOMS.LOCAL | 388 | LORD.VARYS@SEVENKINGDOMS.LOCAL | 680 |
| SAMWELL.TARLY@NORTH.SEVENKINGDOMS.LOCAL | 389 | PETYER.BAELISH@SEVENKINGDOMS.LOCAL | 681 |
| SQL_SVC@NORTH.SEVENKINGDOMS.LOCAL | 395 | STANNIS.BARATHEON@SEVENKINGDOMS.LOCAL | 682 |

**Tests:** five targeted tests cover this gate:

- the real resolution;
- that a name-only lookup would have picked up node 9;
- a missing principal;
- a duplicated frame name;
- two `User` nodes sharing one name.

**Historical note (previously verified, unchanged):** the r3 validators' name-only resolution was a validation defect with no effect on any result (17D §3, 17E §1.1). r3 and those validators were not edited.
