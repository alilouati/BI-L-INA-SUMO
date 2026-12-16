import json, glob
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
INK, INK2, GRID, BLUE, GRAY = "#191919", "#666666", "#e5e5e5", "#257de0", "#9c9c9c"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2})
groups = [("bilina-act90", "BI-L-INA, ACT90 default (new)"), ("bilina", "BI-L-INA, FT25 default (v2)"), ("birand", "BI-RAND"),
          ("bif1", "BI-L-INA-F1 (no SUMO check)"), ("slea", "SL-EA (single level)"), ("bilina-ratio", "Ratio upper level (draft eq. 3)")]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.4), gridspec_kw={"width_ratios": [2.2, 1]}, sharey=True)
for i, (k, lab) in enumerate(groups):
    rs = [json.load(open(f)) for f in sorted(glob.glob(f"results/bilina2/design_{k}_s*.json"))]
    D = [601.24 * (1 / r["F2"] - 1) for r in rs]; K = [r["u"][0] for r in rs]
    c = BLUE if k.startswith("bilina") and k != "bilina-ratio" else GRAY
    jit = np.linspace(-0.15, 0.15, len(D)) if len(D) > 1 else [0]
    a1.scatter(D, i + jit, s=36, color=c, edgecolors="white", linewidths=1, zorder=3)
    a2.scatter(K, i + jit, s=36, color=c, edgecolors="white", linewidths=1, zorder=3)
a1.axvline(498.8, color=INK, lw=1, ls="--"); a1.text(499.6, -0.75, "ACT90 alone 498.8 s", fontsize=8, color=INK, ha="left")
a1.set_yticks(range(len(groups))); a1.set_yticklabels([g[1] for g in groups]); a1.invert_yaxis()
a1.set_xlabel("Delay on learning scenarios T2–T4 (s, lower is better)\nfixed time FT25 = 601 s"); a2.set_xlabel("Antibodies K")
for ax in (a1, a2): ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
a1.set_ylim(len(groups) - 0.5, -1.0)
fig.suptitle("All design runs (one dot per run)", x=0.01, ha="left", fontsize=10, color=INK)
fig.tight_layout(); fig.savefig("/mnt/project-files/bi-level-ina/visuals/design_runs_overview.png", dpi=200)
