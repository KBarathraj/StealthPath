"""Figures for the single-edge boundary experiment (Stage 4B / E2).

    python tools/figure_boundary_experiment.py

Reads results/execution_2026-11/boundary_{raw,summary}.json (nothing typed in)
and writes two PNGs to results/execution_2026-11/figures/. For later manuscript
use; the authoritative numbers live in 05_BOUNDARY_EXPERIMENT_RESULTS.md.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.hashsalt"] = "stealthpath"
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results" / "execution_2026-11"
OUT = RES / "figures"
INK = "#1a1a1a"
MUTED = "#b8b8b8"
ACCENT = "#c1440e"
BLUE = "#2b6cb0"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    raw = json.loads((RES / "boundary_raw.json").read_text(encoding="utf-8"))
    summ = json.loads((RES / "boundary_summary.json").read_text(encoding="utf-8"))

    # ---- Figure A: O2 route-change rate vs K --------------------------------- #
    ks = sorted(float(k) for k in summ["k_sensitivity_any_switch_rate"])
    rates = [summ["k_sensitivity_any_switch_rate"][str(k) if str(k) in
             summ["k_sensitivity_any_switch_rate"] else f"{k}"]["k"] / 240 for k in ks]
    # include the primary K=2.0 point
    allk = sorted(set(ks) | {summ["k_primary"]})
    allr = []
    for k in allk:
        key = str(k)
        if key in summ["k_sensitivity_any_switch_rate"]:
            allr.append(summ["k_sensitivity_any_switch_rate"][key]["k"] / 240)
        else:  # K_primary
            allr.append(summ["primary_O2_genuine_switch_rate"]["within"]["k"] / 240
                        + summ["primary_O2_genuine_switch_rate"]["across"]["k"] / 240)
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    ax.plot(allk, [r * 100 for r in allr], "-o", color=ACCENT, lw=2, ms=6)
    ax.axvline(1.2, color=MUTED, ls="--", lw=1)
    ax.annotate("model k = 1.2", (1.2, max(allr) * 100), color=MUTED,
                fontsize=8, ha="left", va="top", xytext=(4, -4),
                textcoords="offset points")
    ax.set_xlabel("penalty interval top  K  (route change over [1, K])")
    ax.set_ylabel("perturbations with a history-vs-static\nroute change (%)  of 240")
    ax.set_title("Boundary is narrow and widens with K\n"
                 "single-edge perturbations of the frozen GOADv2 graph", color=INK)
    ax.set_ylim(0, max(2.5, max(allr) * 100 + 0.5))
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "figA_O2_rate_vs_K.png", dpi=150)
    plt.close(fig)

    # ---- Figure B: dB vs dR scatter for genuine switches --------------------- #
    pts = []
    for r in raw:
        for e, d in r["entries"].items():
            if d.get("genuine_switch"):
                pts.append((d["dB"], d["dR"], d["k_star"], r["stratum"]))
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    for dB, dR, kstar, stratum in pts:
        c = ACCENT if stratum == "within" else BLUE
        ax.scatter(dB, dR, color=c, s=70, zorder=3, edgecolor="white", lw=0.8)
        ax.annotate(f"k*={kstar:g}", (dB, dR), fontsize=8, color=INK,
                    xytext=(6, 4), textcoords="offset points")
    ax.axhline(0, color=MUTED, lw=1)
    ax.axvline(0, color=MUTED, lw=1)
    ax.set_xlabel("ΔB  (base-cost change, k=K route − k=1 route)")
    ax.set_ylabel("ΔR  (repeat-mass change)")
    ax.set_title("Route switches are driven by repeat-mass (ΔR), not weight (ΔB)\n"
                 "all genuine switches: ΔR = −4.0, small ΔB", color=INK)
    ax.scatter([], [], color=ACCENT, label="within-modal", s=70)
    ax.scatter([], [], color=BLUE, label="across-modal", s=70)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "figB_dB_vs_dR_switches.png", dpi=150)
    plt.close(fig)

    print(f"wrote {OUT/'figA_O2_rate_vs_K.png'}")
    print(f"wrote {OUT/'figB_dB_vs_dR_switches.png'}  ({len(pts)} switch points)")


if __name__ == "__main__":
    sys.exit(main())
