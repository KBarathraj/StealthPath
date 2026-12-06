"""Mechanical derivation of the robustness-study weight scenarios (Study A).

Reads the production weight table **read-only** and writes an isolated scenario
file. `stealthpath/risk.py` is not modified, `PROVISIONAL_WEIGHTS` is never
mutated, and `require_sourced()` keeps its behaviour: a scenario table built from
this file keeps every unsourced entry's `source = None`, so the gate still raises
on it. No search is run and no outcome is computed.

THE RULES, fixed here before any value was computed
===================================================

Lattice.  L = the sorted set of distinct `weight` values in PROVISIONAL_WEIGHTS.

Category. cat(t) = EDGE_CATEGORIES.get(t). A type with no entry has NO category.
          It is never assigned one (Gate D); any band for it is UNRESOLVED.

snap(x).  The lattice value nearest x; an exact tie goes to the LOWER value.
          (Every min/max of table values is already on L, so snap is the
          identity there; it only acts on A3 midpoints.)

A2 -- unsourced types (`source is None`):
  N(t)  = { s in table : s sourced, s != t, cat(s) == cat(t) }
  if cat(t) is None or N(t) is empty  -> UNRESOLVED, value held at production,
                                         and the type is reported, not banded
  lo(t) = min w(N(t)),  hi(t) = max w(N(t))     (both on L by construction)
  |N(t)| == 1 -> DEGENERATE band (lo == hi); used, and flagged
  A2a assigns lo(t) to every resolved unsourced t ("category floor")
  A2b assigns hi(t) to every resolved unsourced t ("category ceiling")
  Sourced weights are unchanged in A2.

A3 -- sourced types with at least one `*_none_found` channel:
  f(t)  = min w(s) over sourced s with cat(s) == cat(t), INCLUDING t
  both halves none_found -> A3(t) = f(t)
  one half none_found    -> A3(t) = snap((w(t) + f(t)) / 2)
  Subsumption repair: if a sourced composite in COMPOSITE_RIGHTS ends up
  quieter than any sourced component it subsumes, the composite is clamped to
  the maximum of its components' A3 values. Reported whenever it fires.
  Unsourced weights are unchanged in A3.

A1 -- order-preserving reparameterisation of ALL 35 entries:
  r(t)  = 1-based rank of w(t) in L (ties share a rank; 11 ranks)
  v(t)  = 0.1 + 9.9 * (g(r) - g(1)) / (g(11) - g(1)),  so v spans [0.1, 10]
  A1a g(r) = r      (equal spacing)
  A1b g(r) = r**2   (convex: widens the high end)
  A1c g(r) = sqrt r (concave: compresses the high end)
  Rounded to 6 decimals. Not lattice values, by design.

A4 -- stress probes, order not preserved, labelled as non-models:
  A4a every entry = 4.0   (any constant is equivalent: global scaling is
                           provably outcome-neutral, design doc 16 section 1.7)
  A4b every entry w -> L[len(L) - 1 - index(w)]   (lattice reversal)

Provenance labels, one per (scenario, type), recorded in the output:
  production_sourced              value and sourcing exactly as in production
  production_unsourced            unsourced, value held at production
  hypothetical_unsourced_scenario unsourced, value assigned by this scenario
  hypothetical_sourced_perturbation  sourced, value moved by this scenario
  ordinal_reparameterisation      A1 transform (combined with the unsourced
                                  label where the type is unsourced)
  stress_probe                    A4 transform (likewise)

    python tools/derive_robustness_bands.py
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from stealthpath.ad_schema import (  # noqa: E402
    COMPOSITE_RIGHTS, DEFAULT_TRAVERSAL_SET, EDGE_CATEGORIES,
)
from stealthpath.risk import (  # noqa: E402
    PROVISIONAL_WEIGHTS, WEIGHT_CEILING, WEIGHT_FLOOR,
)

OUT = ROOT / "docs" / "conference_2026" / "robustness" / "scenarios_v1.json"


def lattice() -> list[float]:
    return sorted({w.weight for w in PROVISIONAL_WEIGHTS.values()})


def snap(x: float, L: list[float]) -> float:
    best = min(L, key=lambda v: (abs(v - x), v))   # tie -> lower value
    return best


def is_sourced(t: str) -> bool:
    return PROVISIONAL_WEIGHTS[t].source is not None


def none_found_halves(t: str) -> int:
    return sum(1 for c in PROVISIONAL_WEIGHTS[t].channels if "none_found" in c)


def derive_a2():
    rows = {}
    for t in sorted(PROVISIONAL_WEIGHTS):
        if is_sourced(t):
            continue
        cat = EDGE_CATEGORIES.get(t)
        nbrs = [] if cat is None else sorted(
            s for s in PROVISIONAL_WEIGHTS
            if s != t and is_sourced(s) and EDGE_CATEGORIES.get(s) == cat)
        row = {"type": t, "production": PROVISIONAL_WEIGHTS[t].weight,
               "category": cat, "sourced": False,
               "neighbours": {s: PROVISIONAL_WEIGHTS[s].weight for s in nbrs},
               "traversable": t in DEFAULT_TRAVERSAL_SET}
        if cat is None:
            row.update(status="UNRESOLVED", reason="no category in EDGE_CATEGORIES")
        elif not nbrs:
            row.update(status="UNRESOLVED", reason="no sourced neighbour in category")
        else:
            ws = [PROVISIONAL_WEIGHTS[s].weight for s in nbrs]
            row.update(lo=min(ws), hi=max(ws),
                       status="DEGENERATE" if len(nbrs) == 1 else "RESOLVED")
        rows[t] = row
    return rows


def derive_a3(L):
    rows = {}
    for t in sorted(PROVISIONAL_WEIGHTS):
        if not is_sourced(t) or none_found_halves(t) == 0:
            continue
        cat = EDGE_CATEGORIES.get(t)
        fam = sorted(s for s in PROVISIONAL_WEIGHTS
                     if is_sourced(s) and EDGE_CATEGORIES.get(s) == cat)
        f = min(PROVISIONAL_WEIGHTS[s].weight for s in fam)
        w = PROVISIONAL_WEIGHTS[t].weight
        nf = none_found_halves(t)
        if nf >= 2:
            v, how = f, "both halves none_found -> floor"
        else:
            mid = (w + f) / 2
            v = snap(mid, L)
            tie = abs(abs(v - mid) - min(abs(x - mid) for x in L if x != v)) < 1e-12 \
                if len(L) > 1 else False
            how = f"midpoint {mid:g} -> snap {v:g}" + (" (TIE, went lower)" if tie and v != mid else "")
        rows[t] = {"type": t, "production": w, "category": cat,
                   "channels": list(PROVISIONAL_WEIGHTS[t].channels),
                   "none_found_halves": nf,
                   "category_sourced_family": {s: PROVISIONAL_WEIGHTS[s].weight for s in fam},
                   "floor": f, "a3_value": v, "rule": how,
                   "traversable": t in DEFAULT_TRAVERSAL_SET}
    # subsumption repair over sourced composites
    vals = {t: r["a3_value"] for t, r in rows.items()}
    eff = lambda t: vals.get(t, PROVISIONAL_WEIGHTS[t].weight)
    repairs = []
    for comp, parts in sorted(COMPOSITE_RIGHTS.items()):
        if not is_sourced(comp):
            continue
        need = max(eff(p) for p in parts if is_sourced(p))
        if eff(comp) < need:
            repairs.append({"composite": comp, "before": eff(comp),
                            "clamped_to": need, "components": {p: eff(p) for p in sorted(parts)}})
            if comp in rows:
                rows[comp]["a3_value"] = need
                rows[comp]["rule"] += f"; SUBSUMPTION CLAMP {eff(comp):g} -> {need:g}"
            vals[comp] = need
    return rows, repairs


def build_tables(L, a2, a3):
    prod = {t: w.weight for t, w in PROVISIONAL_WEIGHTS.items()}
    rank = {v: i + 1 for i, v in enumerate(L)}
    n = len(L)

    def affine(g):
        lo, hi = g(1), g(n)
        return {t: round(0.1 + 9.9 * (g(rank[w]) - lo) / (hi - lo), 6)
                for t, w in prod.items()}

    tables = {
        "A0": dict(prod),
        "A1a": affine(lambda r: r),
        "A1b": affine(lambda r: r * r),
        "A1c": affine(lambda r: math.sqrt(r)),
        "A2a": {t: (a2[t]["lo"] if t in a2 and "lo" in a2[t] else prod[t]) for t in prod},
        "A2b": {t: (a2[t]["hi"] if t in a2 and "hi" in a2[t] else prod[t]) for t in prod},
        "A3": {t: (a3[t]["a3_value"] if t in a3 else prod[t]) for t in prod},
        "A4a": {t: 4.0 for t in prod},
        "A4b": {t: L[n - 1 - L.index(w)] for t, w in prod.items()},
    }
    meta = {
        "A0": ("control", "preserved"), "A1a": ("ordinal", "preserved"),
        "A1b": ("relative-weight", "preserved"), "A1c": ("relative-weight", "preserved"),
        "A2a": ("uncertainty", "may change"), "A2b": ("uncertainty", "may change"),
        "A3": ("uncertainty", "may change"), "A4a": ("stress", "destroyed"),
        "A4b": ("stress", "inverted"),
    }
    return tables, meta, prod


def label(sid, t, val, prod):
    src = is_sourced(t)
    changed = abs(val - prod[t]) > 1e-12
    if sid.startswith("A1"):
        base = ["ordinal_reparameterisation"]
    elif sid.startswith("A4"):
        base = ["stress_probe"]
    else:
        base = []
    if not src:
        base.append("hypothetical_unsourced_scenario" if changed else "production_unsourced")
    else:
        if not base:
            base.append("hypothetical_sourced_perturbation" if changed else "production_sourced")
    return base


def order_report(tbl, prod):
    """Pairs of traversable types whose strict weak order differs from production."""
    trav = sorted(t for t in DEFAULT_TRAVERSAL_SET if t in prod)
    flips = 0
    total = 0
    for i, a in enumerate(trav):
        for b in trav[i + 1:]:
            total += 1
            s0 = (prod[a] > prod[b]) - (prod[a] < prod[b])
            s1 = (tbl[a] > tbl[b]) - (tbl[a] < tbl[b])
            if s0 != s1:
                flips += 1
    return flips, total


def invariants(tbl):
    out = {}
    out["floor_ceiling_ok"] = all(WEIGHT_FLOOR - 1e-12 <= v <= WEIGHT_CEILING + 1e-12
                                  for v in tbl.values())
    bad = []
    for comp, parts in COMPOSITE_RIGHTS.items():
        if not is_sourced(comp):
            continue
        for p in parts:
            if tbl[comp] < tbl[p] - 1e-12:
                bad.append(f"{comp}<{p}")
    out["subsumption_ok"] = not bad
    out["subsumption_violations"] = bad
    tz = []
    tl = []
    for t, w in PROVISIONAL_WEIGHTS.items():
        c = w.conditional or {}
        if "target_is_tier_zero" in c and c["target_is_tier_zero"] < tbl[t] - 1e-12:
            tz.append(t)
        if "tooling_is_native_ldap" in c and c["tooling_is_native_ldap"] > tbl[t] + 1e-12:
            tl.append(t)
    out["tier_zero_conditional_ge_base_ok"] = not tz
    out["tier_zero_violations"] = tz
    out["tooling_conditional_le_base_ok"] = not tl
    out["tooling_violations"] = tl
    out["note"] = ("conditionals are not read by any planner or by the "
                   "certificate; these two checks are informational")
    return out


def main():
    L = lattice()
    a2 = derive_a2()
    a3, repairs = derive_a3(L)
    tables, meta, prod = build_tables(L, a2, a3)

    scen = {}
    for sid, tbl in tables.items():
        flips, total = order_report(tbl, prod)
        scen[sid] = {
            "class": meta[sid][0], "order": meta[sid][1],
            "order_flips_among_traversable_pairs": [flips, total],
            "invariants": invariants(tbl),
            "weights": {t: {"value": tbl[t], "production": prod[t],
                            "sourced_in_production": is_sourced(t),
                            "provenance": label(sid, t, tbl[t], prod)}
                        for t in sorted(tbl)},
            "changed_types": sorted(t for t in tbl if abs(tbl[t] - prod[t]) > 1e-12),
        }

    doc = {
        "artifact": "robustness weight scenarios, Study A",
        "status": "SECONDARY POST-HOC ROBUSTNESS ANALYSIS -- hypothetical values, "
                  "not measured detection probabilities; production table unchanged",
        "generated_by": "tools/derive_robustness_bands.py",
        "generator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "production_risk_py_sha256": hashlib.sha256(
            (ROOT / "stealthpath" / "risk.py").read_bytes()).hexdigest(),
        "production_ad_schema_sha256": hashlib.sha256(
            (ROOT / "stealthpath" / "ad_schema.py").read_bytes()).hexdigest(),
        "lattice": L,
        "a2_derivation": a2,
        "a3_derivation": a3,
        "a3_subsumption_repairs": repairs,
        "scenarios": scen,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(doc, indent=2, sort_keys=True) + "\n"
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT).as_posix()}  sha256 "
          f"{hashlib.sha256(text.encode('utf-8')).hexdigest()}")

    print("\nLATTICE", L)
    print("\nA2 (unsourced):")
    for t, r in a2.items():
        print(f"  {t:26} prod={r['production']:<4} cat={str(r['category']):18} "
              f"trav={str(r['traversable']):5} {r['status']:10} "
              f"band={[r.get('lo'), r.get('hi')]} nbrs={r['neighbours']} "
              f"{r.get('reason','')}")
    print("\nA3 (sourced, >=1 none_found half):")
    for t, r in a3.items():
        print(f"  {t:26} prod={r['production']:<4} cat={r['category']:18} "
              f"nf={r['none_found_halves']} floor={r['floor']:<4} "
              f"-> {r['a3_value']:<4} | {r['rule']}")
    print("\nA3 subsumption repairs:", repairs)
    print("\nSCENARIOS:")
    for sid, s in scen.items():
        inv = s["invariants"]
        print(f"  {sid:4} {s['class']:16} order={s['order']:10} "
              f"flips={s['order_flips_among_traversable_pairs']} "
              f"changed={len(s['changed_types'])} "
              f"floor/ceil={inv['floor_ceiling_ok']} subsump={inv['subsumption_ok']} "
              f"tier0={inv['tier_zero_conditional_ge_base_ok']} "
              f"tooling={inv['tooling_conditional_le_base_ok']}")


if __name__ == "__main__":
    main()
