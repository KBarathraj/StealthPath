# 17B — Robustness Protocol Review

**Date:** 2026-11-30
**Reviews:** `17_ROBUSTNESS_PREREGISTRATION.md` v1, **frozen**, SHA-256
**`defcba1dfbe3f69582d9d5552989adc8d4a6c6787e1bd939e8759c684c00950a`**
(also in `17_ROBUSTNESS_PREREGISTRATION.sha256`; file set read-only).
**Values:** `robustness/scenarios_v1.json`, SHA-256
**`44c023843d97e9cdd613c4f62f8c4d68416b979400c68005986b90d66f5b4ef2`** (read-only),
derived in `17A`.

**Status: nothing has been executed.** No scenario, partition, joint cell or gate
has been run. The Study A and Study B harnesses do not exist yet; they are
written only after approval, and the protocol's gates are what test them.

---

## 1. Approval matrix — the eight questions of `16` §10

| # | question in `16` §10 | decision received | how v1 applies it | status |
|---|---|---|---|---|
| 1 | bands mechanical or hand-specified? | **D1** mechanical, sourced same-category neighbours; **D2** no hand values unless the method is inapplicable | rule fixed in the generator before running; `17A` §2. **No hand exception was made** — the method applied to every type that has a category and a sourced neighbour | **applied** |
| 2 | may A2 compute numbers from unsourced weights? | **D3** yes, as isolated hypothetical scenarios, never promoted | scenario tables built in memory; `risk.py` byte-identical; `require_sourced()` still raises on them; label `hypothetical_unsourced_scenario` on every such value | **applied** |
| 3 | is P1's split acceptable as documented? | **not explicitly decided** | retained, with a **corrected** basis (§4.1) | **open — confirm** |
| 4 | P3 and ATT&CK? | **D4** drop unless every included type has a verified mapping | P3 dropped. Same principle applied to P2a and P2b (§4.2) | **applied; extension flagged** |
| 5 | primary outcome? | **D5** switch count and rate at `K = 2` over 426,384 pairs | protocol §7.1 | **applied** |
| 6 | scope: minimum or full? | **not explicitly decided**; **D7** retains the three joint cells | scenarios split into Tier 1 and Tier 2 **by authorisation, not by outcome** (protocol §9) | **open — authorise tiers** |
| 7 | where does a finding land? | **D8** r3 untouched; an r4 only after reviewing outcomes | protocol §11 defers the paper effect to the author | **applied** |
| 8 | statistics? | **D6** descriptive only, no tests across a chosen finite set | protocol §7.1 | **applied** |

---

## 2. Final scenario set

### 2.1 Tier 1 — runs on approval of v1

| id | study | class | what it isolates |
|---|---|---|---|
| A0 | A | control | the Study A harness against the census (Gate A0) |
| P0 | B | control | the Study B harness against the census (Gate A) |
| **A1a** | A | **ordinal** | dependence on weight *spacing*, with order held fixed |
| **A2a** | A | **uncertainty** | unsourced weights replaced by their category's sourced floor |
| **A2b** | A | **uncertainty** | … by their category's sourced ceiling |
| **A3** | A | **uncertainty** | one-sided-telemetry weights moved toward their category floor |
| **A4a** = **J3** | A | **stress** | no static signal at all |
| **P1** | B | partition | the lumped `acl_abuse` category, split along documented channel differences |
| **J1** | joint | ordinal × partition | spacing and `acl_abuse` lumping together |
| **J2a**, **J2b** | joint | uncertainty × partition | the 32 unsourced-involving switches under both moves at once |

### 2.2 Tier 2 — requires a separate authorisation, by amendment

| id | class | why it is not Tier 1 |
|---|---|---|
| A1b, A1c | relative-weight | brackets A1a's spacing; adds information mainly if A1a moves |
| A4b | **stress / falsification** | an inverted ordering has no claim to plausibility |
| P4 | partition, **limiting stress** | ≈ 2.7 h and ≈ 49× state cost; memory pilot required |

**Tiers are fixed now.** No Tier 1 result can promote, demote or skip any
scenario (protocol §9.1). If you authorise Tier 2 after seeing Tier 1, the
amendment must say so.

### 2.3 Classification required by the brief

| uncertainty analyses | ordinal / relative-weight analyses | stress or falsification probes | controls |
|---|---|---|---|
| A2a, A2b, A3, J2a, J2b | A1a, A1b, A1c, J1 | **A4a (= J3), A4b, P4** | A0, P0 |

P4 is a stress probe for a specific reason: it invents no grouping, but it
assumes every relationship type is its own technique, which is the opposite
extreme of the production taxonomy rather than a plausible alternative to it.

---

## 3. Why each scenario is defensible

| id | defensible because | what it cannot show |
|---|---|---|
| A1a | the weights were derived as a coarse ordering (`RiskWeight.rationale`: *"reasoning, not a citation"*); a rank ladder keeps exactly that information and discards the spacing | anything about the absolute values |
| A2a / A2b | the only values the table can supply for an unsourced type without inventing one are those its sourced category-mates carry | a bracket: for 9 of 11 types the production value lies outside its own band, and for 21 of the 32 switches the band is a single point |
| A3 | `RiskWeight.channels` documents the precedent — the Shape D weights were wrong because one telemetry half was omitted | much at all: 4 types change, 3 of them decided by the tie rule |
| A4a | removes the static table entirely, so any switch is attributable to the repeat term | anything about any real defender |
| P1 | the deficiency is named in `history_cost_fn`'s own docstring, and the split follows the structured `channels` field | the effect of grouping the four unsourced residual types differently |
| J1, J2 | each tests one named confound (`acl_abuse` is both the modal-weight bucket and the only repeating category on 6 of 7 baseline routes with `R > 0`) | interactions in other cells |

---

## 4. Partitions retained and dropped

### 4.1 P1 — retained, with one correction to the design

`16` §3.2 grouped `AddKeyCredentialLink`, `WriteSPN`, `WriteAccountRestrictions`
and `WriteGPLink` as **`acl_cred_object`**. Inspecting the source shows all four
are **unsourced with empty `channels`**. That label asserted a shared semantic
— "credential-object writes" — which nothing in the repository records.

v1 renames the group **`acl_residual_unsourced`** and claims no semantic for it.
The four stay together because production groups them together; P1 separates
only what the source documents as different:

| group | members | source evidence |
|---|---|---|
| `acl_sacl_write` | GenericAll, GenericWrite, Owns, WriteDacl, WriteOwner | all five: `native_ad_sacl` + `endpoint_named_rule` |
| `acl_membership_write` | AddMember, AddSelf | both: `native_default_channel` + `endpoint_none_found` |
| `acl_residual_unsourced` | AddKeyCredentialLink, WriteAccountRestrictions, WriteSPN, WriteGPLink | **none** — unsourced, no channels; production grouping kept |

The mapping and state count (`C = 12`, 6,895 reachable states) are unchanged from
the design; only the label and the claimed basis were wrong.

### 4.2 Dropped

| partition | reason |
|---|---|
| P3 | decision 4: only 11 of the 30 traversable types carry a verified ATT&CK ID |
| **P2a** | **my application of decision 4's principle**, flagged for you: merging `MemberOf` into `acl_abuse` contradicts `MemberOf`'s own rationale (*"No action is taken"*); its design rationale was co-occurrence, which is leverage, not semantics |
| **P2b** | same: co-occurrence on 7 routes is not a documented relationship |

**Cost of dropping them, stated plainly:** v1 has **no source-supported
coarsening**, and coarsening is the direction that can raise repeat mass and so
create switches. v1 cannot answer that question. §5 is the only candidate I found
that is source-supported.

---

## 5. A candidate for amendment: verified-technique regrouping (P5)

Not in v1. Offered because it is the only cross-category grouping the repository
supports without inventing a mapping.

**Rule.** A traversable type with a **verified** `technique` ID takes that
technique as its history group; every other type keeps its production category.
No mapping is invented: the 19 types without a verified ID are untouched.

| verified technique | traversable members | production categories joined |
|---|---|---|
| T1098 | AddAllowedToAct, AddMember, AddSelf, ForceChangePassword | delegation, acl_abuse, credential_access |
| T1003.006 | DCSync, SyncLAPSPassword | domain_replication, credential_access |
| T1484.001 | Contains, GPLink | structural |
| T1003.001 | HasSession | session |
| T1134.005 | SpoofSIDHistory | trust |
| T1505.003 | SQLAdmin | remote_execution |

`C = 12`; **3,883** reachable states (structure-only count, no outcomes).

**Honest characterisation:** P5 is **not a pure coarsening**. It pulls
`AddMember`/`AddSelf` out of `acl_abuse` (a refinement there) while joining them
with `ForceChangePassword` and `AddAllowedToAct` (a merge across three
categories). It tests "does a technique-level taxonomy, where one exists, behave
like ours?" — useful, but not a clean answer to the coarsening question.

---

## 6. Gates, and what does not exist yet

The protocol fixes seven gates (A0, A–F). Two facts matter for review:

1. **Study A needs no new search code.** `history_cost_fn(table=…)` and
   `certificate.decompose(table=…)` already accept a table. Its harness is a
   driver.
2. **Study B needs a new partition-parameterised search**, because
   `category_of` is called as a module function in four places. It will be a
   label-setting copy of the production algorithm; the independent check is the
   label-correcting reference already validated on 426,300 pairs, generalised to
   take `cat_of` and a table. **Gate A is the test that the new code is right**,
   and Gate B tests it again without reference to any expected answer.

One design correction was made while specifying the gates. Co-optimal `k = 1`
routes can carry different repeat mass, and a partition harness could pick a
different member of the same co-optimal set by tie-break. Since the switch test
re-prices `P*₁`, that would show up as a "partition effect" caused by nothing but
tie-breaking. Protocol §3 therefore fixes `P*₁` to the production search's route
in every scenario. This is safe because at `k = 1` the partition cannot change
any cost.

---

## 7. Author decisions remaining

None blocks freezing; each either confirms v1 or becomes an amendment.

| # | decision | v1 setting | if you disagree |
|---|---|---|---|
| 1 | confirm **P1** with the corrected basis (§4.1) | retained | amendment dropping P1, J1, J2 |
| 2 | **degenerate `remote_execution` band** — `SQLAdmin` is its only sourced member, so `CanRDP`, `CanPSRemote`, `ExecuteDCOM` get a point band at 5.0, and A2a = A2b for **21 of the 32** unsourced-involving switches | used as derived (the method applies; per D2 no override) | amendment holding these three at production, labelled as a documented exception |
| 3 | report A2 as **category-anchored replacement**, not as a bracket | as frozen | — this is a reporting rule, not a value |
| 4 | **A3 tie rule** "lower" decides 3 of its 4 changes | lower | amendment with "higher": A3 then changes only `AddAllowedToAct` |
| 5 | **J3 is the same run as A4a** (flat weights, production partition) | kept as approved, computed once, reported under both labels | amendment redefining J3 as **A4a × P1**, which would isolate the partition effect with no static signal — a genuinely joint cell |
| 6 | **P2a and P2b dropped** by the semantic principle | dropped | amendment reinstating either as a labelled stress probe |
| 7 | add **P5** (§5) | absent | amendment adding P5, Tier 1 or Tier 2 |
| 8 | authorise **Tier 2** (A1b, A1c, A4b, P4) | not authorised | amendment authorising some or all |

---

## 8. Scope held

| | |
|---|---|
| robustness sweeps, partition sweeps, joint runs, censuses, training | **none run** |
| computation performed | the band derivation (arithmetic on the weight table) and two structure-only reachability counts (P2b, P5) — no costs, routes or outcomes |
| `stealthpath/risk.py`, production weight table | **unchanged**, verified by digest |
| r3, census outputs, frozen graph, primary preregistration, historical artifacts, hypotheses | **unchanged** |
| committed or pushed | no |

Files added: `tools/derive_robustness_bands.py`,
`docs/conference_2026/robustness/scenarios_v1.json`, `17A_…`, `17_…`,
`17_ROBUSTNESS_PREREGISTRATION.sha256`, and this document.
