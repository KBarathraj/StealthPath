"""Figures for the exhaustive single-edge boundary census (E2b).

    python tools/figure_boundary_census.py

Reads results/conference_2026/{census_summary.json, census_switches.json,
census_pairs.csv.gz} and the frozen graph. Nothing is typed in: every number in
a label or a title is computed from those files, so a figure cannot drift away
from the data it describes. Writes PNGs to results/conference_2026/figures/.

Per build rule 10 figures are deterministic but deliberately not digest-pinned:
the SVG hash salt is fixed and matplotlib's date metadata is not embedded in PNG
output. The authoritative numbers live in
docs/conference_2026/04_BOUNDARY_EXPERIMENT_RESULTS.md.
"""
from __future__ import annotations

import csv
import gzip
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.hashsalt"] = "stealthpath"
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
RES = ROOT / "results" / "conference_2026"
OUT = RES / "figures"
INK = "#1a1a1a"
MUTED = "#b8b8b8"
ACCENT = "#c1440e"
BLUE = "#2b6cb0"
GREY = "#dcdcdc"


def _baseline_per_entry():
    """Each entry's unperturbed route length and repeat-mass, recomputed."""
    from stealthpath.ad_schema import DEFAULT_TRAVERSAL_SET, GPO_EXPANSION_EDGES
    from stealthpath.analysis.certificate import decompose
    from stealthpath.graph import AttackGraph
    from stealthpath.planners.exact_history import exact_history_search
    from stealthpath.risk import history_cost_fn

    allowed = set(DEFAULT_TRAVERSAL_SET | GPO_EXPANSION_EDGES)
    view = AttackGraph.load(ROOT / "data" / "goad_graph.json").with_gpo_expansion()
    targets = sorted(view.tier0_targets())
    out = {}
    for i, node in enumerate(view.nodes):
        if node.kind != "User" or i in set(targets):
            continue
        p = exact_history_search(view, [i], targets, history_cost_fn(k=1.0),
                                 allowed_rel_types=allowed, max_hops=20)
        if p is None:
            continue
        b, r = decompose(view, p.edges)
        out[node.name] = {"hops": p.length, "B": b, "R": r}
    return out


def fig_rate_vs_k(summ):
    ks = sorted(float(k) for k in summ["k_sensitivity_pair_level"])
    rows = [summ["k_sensitivity_pair_level"][k_str] for k_str in
            sorted(summ["k_sensitivity_pair_level"], key=float)]
    rates = [100.0 * r["rate"] for r in rows]
    counts = [r["k"] for r in rows]
    n = rows[0]["n"] if rows else 0

    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    ax.plot(ks, rates, "-o", color=ACCENT, lw=2, ms=6)
    for k, rate, c in zip(ks, rates, counts):
        ax.annotate(f"{c:,}", (k, rate), fontsize=8, color=INK,
                    xytext=(0, 7), textcoords="offset points", ha="center")
    ax.axvline(1.2, color=MUTED, ls="--", lw=1)
    ax.annotate("model operating point k = 1.2", (1.2, max(rates or [0])),
                color=MUTED, fontsize=8, ha="left", va="top",
                xytext=(5, 0), textcoords="offset points")
    ax.set_xlabel("penalty interval top  K   (route change over [1, K])")
    ax.set_ylabel(f"(perturbation, entry) pairs with a\nhistory-vs-static route "
                  f"change (%)  of {n:,}")
    ax.set_title("Where the boundary lies, and how it widens with K\n"
                 f"exhaustive census: {summ['frame']['configurations']:,} single-edge "
                 f"perturbations x {summ['frame']['entries']} entries",
                 color=INK, fontsize=10)
    top = max(rates) if rates else 1.0
    ax.set_ylim(0, max(top * 1.35, 0.5))
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    path = OUT / "figC1_switch_rate_vs_K.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig_db_dr(summ, switches):
    """All pairs' (ΔB, ΔR) as a background density, switches on top."""
    bg_b, bg_r = [], []
    with gzip.open(RES / "census_pairs.csv.gz", "rt", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["dB"] == "" or row["dR"] == "":
                continue
            bg_b.append(float(row["dB"]))
            bg_r.append(float(row["dR"]))

    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    if bg_b:
        ax.scatter(bg_b, bg_r, s=4, color=GREY, alpha=0.5, lw=0,
                   label=f"all feasible pairs (n = {len(bg_b):,})", zorder=1)
    if switches:
        sw_in = [(s["dB"], s["dR"]) for s in switches if s["stratum"] == "within"]
        sw_ac = [(s["dB"], s["dR"]) for s in switches if s["stratum"] == "across"]
        if sw_in:
            ax.scatter([a for a, _ in sw_in], [b for _, b in sw_in], s=55,
                       color=ACCENT, edgecolor="white", lw=0.7, zorder=3,
                       label=f"switch, within-modal (n = {len(sw_in):,})")
        if sw_ac:
            ax.scatter([a for a, _ in sw_ac], [b for _, b in sw_ac], s=55,
                       color=BLUE, edgecolor="white", lw=0.7, zorder=3,
                       label=f"switch, across-modal (n = {len(sw_ac):,})")
    ax.axhline(0, color=MUTED, lw=1)
    ax.axvline(0, color=MUTED, lw=1)
    ax.set_xlabel("ΔB   base-cost change  (k=K optimum − k=1 optimum)")
    ax.set_ylabel("ΔR   repeat-mass change")
    nneg = summ["mechanism"]["switches_with_negative_dR"]
    ntot = summ["mechanism"]["n_genuine_switches"]
    ax.set_title("Which route changes are possible at all\n"
                 f"{nneg:,} of {ntot:,} switches have ΔR < 0", color=INK, fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="best")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    path = OUT / "figC2_dB_vs_dR.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig_by_entry(summ, baseline):
    by_entry = summ["exploratory_breakdowns"]["by_entry"]
    rows = sorted(by_entry.items(),
                  key=lambda kv: (-kv[1]["rate"], kv[0]))
    names = [k for k, _ in rows]
    rates = [100.0 * v["rate"] for _, v in rows]
    labels = []
    for nm in names:
        b = baseline.get(nm)
        short = nm.split("@")[0]
        if b:
            labels.append(f"{short}  (R={b['R']:g}, {b['hops']}h)")
        else:
            labels.append(short)

    fig, ax = plt.subplots(figsize=(6.6, max(3.2, 0.26 * len(rows) + 1.4)))
    colours = [ACCENT if r > 0 else GREY for r in rates]
    ax.barh(range(len(rows)), rates, color=colours, height=0.68)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(labels, fontsize=7.5)
    ax.invert_yaxis()
    for i, (nm, v) in enumerate(rows):
        if v["k"]:
            ax.annotate(f"{v['k']:,}/{v['n']:,}", (rates[i], i), fontsize=7,
                        color=INK, xytext=(4, 0), textcoords="offset points",
                        va="center")
    ax.set_xlabel("pairs with a history-vs-static route change (%)")
    ax.set_title("Switching is concentrated in a few entry points\n"
                 "label shows that entry's unperturbed repeat-mass R and hop count",
                 color=INK, fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    path = OUT / "figC3_switch_rate_by_entry.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    summ = json.loads((RES / "census_summary.json").read_text(encoding="utf-8"))
    switches = json.loads((RES / "census_switches.json").read_text(encoding="utf-8"))
    if not summ.get("is_full_census", False):
        print("WARNING: census_summary.json is from a partial run "
              "(is_full_census=false) — figures describe that prefix only.")
    baseline = _baseline_per_entry()
    for path in (fig_rate_vs_k(summ), fig_db_dr(summ, switches),
                 fig_by_entry(summ, baseline)):
        print(f"wrote {path}")


if __name__ == "__main__":
    sys.exit(main())
