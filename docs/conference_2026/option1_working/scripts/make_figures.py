"""Regenerate r4 figures from the frozen census and Tier 1 outputs.

Run from the repository root:  python docs/conference_2026/paper_r4/scripts/make_figures.py
Reads only results/conference_2026/{census_summary.json, robustness/<id>/summary.json,
robustness_execution/tier1_cross_scenario.json}. Writes PDF figures and a
figure_numbers.json listing every plotted value, so the numbers (not the bytes)
can be checked against the verification matrix.
"""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams.update({"font.family": "serif", "font.size": 8,
                            "pdf.fonttype": 42, "svg.hashsalt": "r4"})
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parents[4]
OUT = pathlib.Path(__file__).resolve().parents[1] / "figures"
R = ROOT / "results/conference_2026"
KS = ["1.2", "1.5", "2.0", "3.0", "5.0"]
SC = ["A1a", "A2a", "A2b", "A3", "P1", "J1", "J2a", "J2b"]

census = json.loads((R / "census_summary.json").read_text())
def census_k():
    return {str(float(k)): v["k"] for k, v in census["k_sensitivity_pair_level"].items()}
ck = census_k()
series = {"census": [ck[k] for k in KS]}
for s in SC + ["A4a"]:
    o = json.loads((R / f"robustness/{s}/summary.json").read_text())["outcomes"]
    series[s] = [o["switches_at_k"][k] for k in KS]
x = [float(k) for k in KS]

fig, ax = plt.subplots(figsize=(3.4, 2.1))
ax.plot(x, series["census"], "k-o", lw=1.6, ms=3, label="census (A0, P0)")
styles = {"A1a": "--", "A2a": ":", "A2b": ":", "A3": "-.", "P1": "-", "J1": "--", "J2a": ":", "J2b": ":"}
# A2a/A2b and J2a/J2b coincide at K>=1.5; plot each pair once, say so in the label.
for s, lab in [("A1a","A1a"),("A2a","A2a"),("A2b","A2b"),("A3","A3"),("P1","P1"),("J1","J1"),("J2a","J2a = J2b")]:
    ax.plot(x, series[s], styles[s], lw=0.9, marker=".", ms=3, label=lab)
ax.set_xscale("log"); ax.set_xticks(x); ax.set_xticklabels(KS); ax.minorticks_off()
ax.set_xlabel("repeat multiplier $k$ (top of interval)")
ax.set_ylabel("switches / 426,384")
ax.axvline(2.0, color="0.6", lw=0.6)
ax.legend(fontsize=5.5, ncol=3, frameon=False, loc="lower right")
ax.set_ylim(0, 100)
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "fig_switches_vs_k.pdf")

cross = json.loads((R / "robustness_execution/tier1_cross_scenario.json").read_text())
labels = ["census"] + SC
within = [cross[s]["strata"].get("within", 0) for s in labels]
across = [cross[s]["strata"].get("across", 0) for s in labels]
fig, ax = plt.subplots(figsize=(3.4, 1.7))
ax.bar(labels, within, color="0.35", label="within-modal")
ax.bar(labels, across, bottom=within, color="0.75", label="across-modal")
ax.set_ylabel("switches at $K=2$")
ax.tick_params(axis="x", labelsize=6.5)
ax.legend(fontsize=6, frameon=False)
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "fig_strata.pdf")

json.dump({"switches_at_k": series, "k": KS, "within": dict(zip(labels, within)),
           "across": dict(zip(labels, across))},
          open(OUT / "figure_numbers.json", "w"), indent=1)
print(json.dumps(series))
