# `TrustedBy`: the frozen rule, its context, and the interpretation in force

**Status:** the author accepted this provisionally on 2026-12-01. No frozen document or scenario file was modified.

## 1. Every frozen statement about it, quoted exactly

**v1 `17_ROBUSTNESS_PREREGISTRATION.md`, under `## 4. Study A — weight-value scenarios`** (lines 120–121). It is a free-standing paragraph after the scenario table and after the "Excluded by proof" paragraph:

> **Unresolved type:** `TrustedBy` — no category, so no A2 band. It is held at its
> production value; it is not traversable, so it cannot enter any search.

**The scenario definitions in that same section** (v1 §4 table, lines 98–106):

> | **A1a** | ordinal | preserved, 0 / 378 flips | rank ladder, equal spacing on `[0.1, 10]` |
> | **A4a** | stress | destroyed | every weight 4.0 |

**v1 §8, Gate D** (line 234):

> `cat_of` is defined for every one of the 30 allowed types and raises on any other; `TrustedBy ∉` allowed set is asserted. No category is created for `TrustedBy` or any other uncategorised type.

**v1.1 `17C`, under `## 2. A2 is a category-peer sourced-weight substitution scenario`** (lines 82–84):

> No range is widened by hand, and no additional sourced neighbour is introduced.
> `TrustedBy` remains unresolved (no category) and is held at its production value;
> it is not traversable.

**v1.1 `17C` §9, Gate D:** "`TrustedBy` excluded, no category invented".

**v1.2 `17E`:** no statement about `TrustedBy`.

**The derivation rules in `17A_WEIGHT_BAND_DERIVATION.md` §2** (lines 60–64, 77, 81) are the rules `scenarios_v1.json` was generated from:

> **A2 — unsourced types.** … If `cat(t)` is undefined or `N(t)` is empty → **UNRESOLVED**: no band, value held at production, reported.

> **A1 — order-preserving, all 35 entries.**

> **A4 — stress.** A4a: every entry 4.0 …

**`17A` §3** (lines 136–138):

> **`TrustedBy` is unresolved and stays that way.** It has a weight but no category, so no band exists. It is outside the 30 traversable types, so holding it at production changes nothing that is searched.

**`17A` §7 label table** (line 257): `production_unsourced` — "unsourced, held at production value" — appears in "A0; A3; unresolved `TrustedBy`". `hypothetical_unsourced_scenario` is "combined with the A1/A4 label wherever those transform an unsourced type".

**`scenarios_v1.json` (frozen, `44c02384…`)**, `TrustedBy` entries:

| scenario | value | provenance |
|---|---:|---|
| A0, A2a, A2b, A3 | 1.0 (= production) | `production_unsourced` |
| A1a | 2.08 | `ordinal_reparameterisation`, `hypothetical_unsourced_scenario` |
| A4a | 4.0 | `stress_probe`, `hypothetical_unsourced_scenario` |
| A1b, A1c, A4b (Tier 2) | 0.76, 3.228389, 5.5 | as for A1a / A4a |

## 2. Is there a global production-value hold?

The texts searched were v1, v1.1, v1.2, 17A, 16, 17B, 17D and 17F. The search terms were "TrustedBy", "held at", "production value", "at production" and "hold".

**No text states a hold that covers all scenarios.**

- **17C §2 and the 17A §2 A2 rule:** both statements are explicitly inside the A2 rule.
- **17A §1 and §3:** these define A1 and A4 over "all 35 entries" and "every entry", which includes `TrustedBy`.
- **17A §7 label table:** it assigns the hypothetical label to the A1/A4 transform of unsourced types.

**One residual ambiguity, recorded rather than resolved.** v1 §4's sentence is positioned at the Study A level, not inside an A2-specific subsection. Read in isolation, "It is held at its production value" could be taken to apply to every Study A scenario. Its own stated reason, however, is "no category, so no A2 band", which is an A2 rule. The derivation documents and the frozen file it governs transform `TrustedBy` in A1 and A4. The interpretation adopted is therefore:

- **A2a and A2b:** held at production. The harness raises if not (`scenarios.build_table`; test `test_trustedby_moved_in_an_a2_scenario_is_refused`).
- **A0 and A3:** at production, as the file specifies.
- **A1a and A4a:** the frozen file's values, 2.08 and 4.0, carried with their `hypothetical_unsourced_scenario` label.

## 3. Why the choice cannot affect any outcome

- `TrustedBy ∉ ALLOWED`. This is asserted at every table build and in Gate D, so no search, tie-bound DP or reference ever reads its weight.
- Gate D measures this directly. It runs 48 production-search solves (24 principals × k ∈ {1, 2}) with `TrustedBy` set to 999.0 in a test-only table, and requires routes and costs identical to production.
- **Where it could matter:** a descriptive statistic computed over the whole weight table rather than over walkable edges. The v1 §7.2 statistics are defined over walkable edges, so `TrustedBy` is excluded from them too.
