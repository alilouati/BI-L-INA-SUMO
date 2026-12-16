"""Tables, statistics and figures for Paper A from results/paperA/eval_main.csv and the design runs.
Outputs to results/paperA/: tables (*.tex, *.md), stats.json, fig_*.png."""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "paperA2"
EVAL = ROOT / "results" / "paperA"
MET = "delay_per_generated_veh"
INK, INK2, GRID = "#191919", "#666666", "#e5e5e5"
BLUE, GRAY, ORANGE = "#257de0", "#9c9c9c", "#f47230"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})


def a12(x, y):
    """Vargha-Delaney A12: P(X < Y) for delays (lower is better for X)."""
    x, y = np.asarray(x), np.asarray(y)
    gt = (x[:, None] < y[None]).sum() + 0.5 * (x[:, None] == y[None]).sum()
    return gt / (len(x) * len(y))


def holm(p):
    p = np.asarray(p); o = np.argsort(p); m = len(p); adj = np.empty(m)
    run = 0
    for r, i in enumerate(o):
        run = max(run, (m - r) * p[i]); adj[i] = min(1.0, run)
    return adj


def designs():
    rows = []
    for f in sorted(glob.glob(str(ROOT / "results" / "bilina2" / "design_*_s*.json"))):
        d = json.loads(Path(f).read_text())
        u = d["u"]
        rows.append({"algo": d["algo"], "seed": d["seed"], "K": u[0], "cbar": float(np.mean(u[1:])),
                     "links": int(np.sum(d["net"]["A"])), "F": d.get("F", np.nan), "Q": d.get("F2", d["Q"]), "F1": d["F1"],
                     "f1_evals": d["f1_evals"], "f2_nets": d.get("f2_nets"), "time_min": d["time_s"] / 60,
                     "name": f'V2-{d["algo"].upper()}-s{d["seed"]}', "file": f,
                     "F_at_F2": (u[0] / 16 + float(np.mean(u[1:])) / 15) / d.get("F2", d["Q"])})
    return pd.DataFrame(rows)


def main():
    D = designs()
    D.to_csv(OUT / "design_runs.csv", index=False)
    # ---------------------------------------------------------------- RQ1/RQ3 design table
    g = D.groupby("algo").agg(runs=("seed", "count"), F_mean=("F_at_F2", "mean"), F_sd=("F_at_F2", "std"), Q_mean=("Q", "mean"),
                              Q_sd=("Q", "std"), K=("K", "mean"), cbar=("cbar", "mean"), F1=("F1", "mean"),
                              f1_evals=("f1_evals", "mean"), time_min=("time_min", "mean"))
    (OUT / "table_design.md").write_text(g.round(4).to_markdown())
    print(g.round(4).to_string())
    st = {}
    if "bilina" in D.algo.values:
        for alg in D.algo.unique():
            if alg == "bilina": continue
            x, y = D[D.algo == "bilina"].F_at_F2.values, D[D.algo == alg].F_at_F2.values
            if len(y) > 1:
                st[f"F bilina vs {alg}"] = {"mannwhitney_p": float(stats.mannwhitneyu(x, y).pvalue), "A12": float(a12(x, y))}
    # ---------------------------------------------------------------- test evaluation
    ev = pd.concat([pd.read_csv(EVAL / f) for f in ("eval_baselines.csv", "eval_beststrategy.csv", "eval_bilina.csv", "eval_v2.csv")
                    if (EVAL / f).exists()] + [pd.read_csv(f) for f in sorted(glob.glob(str(EVAL / "eval_v3_*.csv")))])
    ev.loc[ev.controller == "BILINA-s1", "controller"] = "BI-L-INA v1 (best run)"
    ev = ev[~ev.controller.str.match(r"^BILINA-s\d")]
    ev["controller"] = ev.controller.str.replace("Best-strategy(ACT90)", "Best strategy (gap-actuated 90)")
    bil = D[D.algo == "bilina"].sort_values(["F", "Q"], ascending=[True, False])
    rep_ft = bil.iloc[0]["name"] if len(bil) else None
    act = D[D.algo == "bilina-act90"].sort_values(["F", "Q"], ascending=[True, False])
    rep = act.iloc[0]["name"] if len(act) else None      # final method: ACT90 default response
    names = [n for n in ev.controller.unique()]
    # mean over all BI-L-INA runs per (scenario, seed)
    runs = [n for n in names if n.startswith("V2-BILINA-s")]
    runs_act = [n for n in names if n.startswith("V2-BILINA-ACT90-s")]
    if runs_act:
        m = ev[ev.controller.isin(runs_act)].groupby(["scenario", "seed"])[MET].mean().reset_index()
        m["controller"] = "BI-L-INA (mean of runs)"
        ev = pd.concat([ev, m])
    if runs:
        m = ev[ev.controller.isin(runs)].groupby(["scenario", "seed"])[MET].mean().reset_index()
        m["controller"] = "BI-L-INA FT25 default (mean of runs)"
        ev = pd.concat([ev, m])
    other = [n for n in ev.controller.unique() if n.startswith("V2-") and not n.startswith("V2-BILINA-s")
             and not n.startswith("V2-BILINA-ACT90-s")]
    # comparator designs (RQ1/RQ3) get their own table: mean over their runs
    cmp_ev = ev[ev.controller.isin(other + runs)].copy()
    cmp_ev["algo"] = cmp_ev.controller.str.rsplit("-s", n=1).str[0].str.replace("V2-", "")
    ct = cmp_ev.pivot_table(index="algo", columns="scenario", values=MET, aggfunc="mean")
    ct["mean"] = ct.mean(axis=1)
    (OUT / "table_test_designs.md").write_text(ct.round(1).to_markdown())
    print(ct.round(1).to_string())
    ev.loc[ev.controller == rep, "controller"] = "BI-L-INA"
    ev.loc[ev.controller == rep_ft, "controller"] = "BI-L-INA FT25 default"
    base = ["Best strategy (gap-actuated 90)", "BI-L-INA v1 (best run)", "FX(120)", "FX(240)", "Webster", "Actuated", "SOTL", "MaxPressure", "Advanced-MP", "LQF-MWM",
            "DQN", "PressLight", "FRAP", "MPLight", "INA-paper", "FULL-INA"]
    order = ["BI-L-INA", "BI-L-INA (mean of runs)", "BI-L-INA FT25 default", "BI-L-INA FT25 default (mean of runs)"] \
        + [b for b in base if b in ev.controller.unique()]
    ev = ev[~ev.controller.isin(other)]
    ev = ev[~ev.controller.str.startswith("V2-BILINA")]
    piv = ev.pivot_table(index="controller", columns="scenario", values=MET, aggfunc="mean").reindex(order)
    sd = ev.pivot_table(index="controller", columns="scenario", values=MET, aggfunc="std").reindex(order)
    piv["mean"] = piv.mean(axis=1)
    # ranks per (scenario, seed) block for Friedman
    blocks = ev[ev.controller.isin([o for o in order if "mean of runs" not in o])]
    W = blocks.pivot_table(index=["scenario", "seed"], columns="controller", values=MET)
    W = W.dropna(axis=1)
    fr = stats.friedmanchisquare(*[W[c].values for c in W.columns])
    ranks = W.rank(axis=1).mean().sort_values()
    piv["avg_rank"] = ranks.reindex(piv.index)
    st["friedman"] = {"chi2": float(fr.statistic), "p": float(fr.pvalue), "blocks": int(len(W))}
    # BI-L-INA vs each controller, per scenario: Wilcoxon paired by seed, Holm across controllers
    comp = []
    for s in sorted(ev.scenario.unique()):
        x = ev[(ev.controller == "BI-L-INA") & (ev.scenario == s)].sort_values("seed")
        ps, rows = [], []
        for c in [o for o in order[1:] if "mean of runs" not in o]:
            y = ev[(ev.controller == c) & (ev.scenario == s)].sort_values("seed")
            if len(y) != len(x) or len(x) == 0: continue
            p = stats.wilcoxon(x[MET].values, y[MET].values).pvalue
            rows.append({"scenario": s, "vs": c, "delta_pct": 100 * (x[MET].mean() / y[MET].mean() - 1),
                         "A12": a12(x[MET].values, y[MET].values), "p": p}); ps.append(p)
        if rows:
            for r, pa in zip(rows, holm(ps)): r["p_holm"] = pa; r["sig"] = "+" if pa < 0.05 and r["delta_pct"] < 0 else ("-" if pa < 0.05 else "=")
            comp += rows
    comp = pd.DataFrame(comp)
    comp.to_csv(OUT / "stats_bilina_vs_baselines.csv", index=False)
    (OUT / "stats.json").write_text(json.dumps(st, indent=1))
    # ---------------------------------------------------------------- tables
    cols = [c for c in ["S1", "S2", "S3", "S4", "S5", "S6", "S7"] if c in piv.columns]
    md = piv[cols + ["mean", "avg_rank"]].round(1)
    (OUT / "table_test_delay.md").write_text(md.to_markdown())
    print(md.to_string())
    sig = comp.pivot_table(index="vs", columns="scenario", values="sig", aggfunc="first") if len(comp) else None
    lines = [r"\begin{table}[t]\centering\scriptsize", r"\caption{Average delay per generated vehicle (s), incl. waiting to enter, mean of 30 test seeds. $+$/$-$/$=$: BI-L-INA significantly better/worse/no difference (Wilcoxon, Holm, 5\%).}",
             r"\label{tab:test}", r"\begin{tabular}{l" + "r" * (len(cols) + 2) + "}", r"\toprule",
             "Controller & " + " & ".join(cols) + r" & Mean & Rank\\", r"\midrule"]
    for c in md.index:
        cells = []
        for s in cols:
            v = f"{md.loc[c, s]:.1f}"
            if sig is not None and c in sig.index and s in sig.columns and isinstance(sig.loc[c, s], str):
                v += r"$^{" + sig.loc[c, s] + "}$"
            cells.append(v)
        rk = "" if pd.isna(md.loc[c, "avg_rank"]) else f"{md.loc[c, 'avg_rank']:.1f}"
        lines.append(f"{c} & " + " & ".join(cells) + f" & {md.loc[c, 'mean']:.1f} & {rk}" + r"\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    (OUT / "table_test_delay.tex").write_text("\n".join(lines) + "\n")
    # ---------------------------------------------------------------- figures
    # 1. mean rank (Friedman) - horizontal bars, BI-L-INA highlighted
    fig, ax = plt.subplots(figsize=(5.2, 0.24 * len(ranks) + 0.8))
    rr = ranks.iloc[::-1]
    ax.barh(range(len(rr)), rr.values, color=[BLUE if n == "BI-L-INA" else GRAY for n in rr.index], height=0.6)
    ax.set_yticks(range(len(rr))); ax.set_yticklabels(rr.index)
    for i, v in enumerate(rr.values): ax.text(v + 0.1, i, f"{v:.1f}", va="center", color=INK, fontsize=8)
    ax.set_xlabel("Mean rank over S1-S7 x 30 seeds (lower is better)"); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(OUT / "fig_mean_rank.png", dpi=200); plt.close(fig)
    # 2. F1 vs F2 (all bilina runs)
    xs, ys = [], []
    for f in D[D.algo == "bilina"].file:
        d = json.loads(Path(f).read_text()); xs += [p[0] for p in d.get("f1_vs_f2", [])]; ys += [p[1] for p in d.get("f1_vs_f2", [])]
    if xs:
        rho = stats.spearmanr(xs, ys)
        st["F1_F2_spearman"] = {"rho": float(rho.statistic), "p": float(rho.pvalue), "n": len(xs)}
        fig, ax = plt.subplots(figsize=(4, 3.2))
        ax.scatter(xs, ys, s=12, color=BLUE, alpha=0.6, edgecolors="none")
        ax.axhline(0.5, color=INK2, lw=1, ls="--"); ax.text(min(xs), 0.5, " fixed-time level", va="bottom", color=INK2, fontsize=8)
        ax.set_xlabel("F1 (replay score)"); ax.set_ylabel("F2 (closed-loop quality)")
        ax.set_title(f"Spearman rho = {rho.statistic:.2f} (n = {len(xs)})", fontsize=9, color=INK)
        ax.grid(True, color=GRID); ax.set_axisbelow(True)
        fig.tight_layout(); fig.savefig(OUT / "fig_f1_vs_f2.png", dpi=200); plt.close(fig)
        (OUT / "stats.json").write_text(json.dumps(st, indent=1))
    # 3. complexity vs quality of every upper decision evaluated in the BI-L-INA runs + its front
    Hs = []
    for f in D[D.algo == "bilina"].file:
        Hs.append(pd.DataFrame(json.loads(Path(f).read_text())["history"]))
    if Hs:
        H = pd.concat(Hs); N = 16
        H["cx"] = H.K / N + H.cbar / (N - 1)
        H = H.sort_values(["cx", "Q"], ascending=[True, False])
        front, best_q = [], -1
        for _, r in H.iterrows():
            if r.Q > best_q: front.append(r); best_q = r.Q
        front = pd.DataFrame(front)
        front[["K", "cbar", "cx", "Q", "F"]].to_csv(OUT / "pareto_front.csv", index=False)
        fig, ax = plt.subplots(figsize=(4.6, 3.3))
        ax.scatter(H.cx, H.Q, s=8, color=GRAY, edgecolors="none", alpha=0.6, label="evaluated u (5 runs)")
        ax.plot(front.cx, front.Q, color=BLUE, lw=2, marker="o", ms=4, label="non-dominated front")
        ax.axhline(0.5, color=INK2, lw=1, ls="--"); ax.text(H.cx.min(), 0.5, " fixed-time level", ha="left", va="bottom", color=INK2, fontsize=8)
        ax.set_xlabel("Complexity K/N + mean c/(N-1)"); ax.set_ylabel("Q = F2 (learning scenarios)")
        ax.legend(frameon=False, fontsize=8, loc="lower right"); ax.grid(True, color=GRID); ax.set_axisbelow(True)
        fig.tight_layout(); fig.savefig(OUT / "fig_complexity_vs_quality.png", dpi=200); plt.close(fig)
    print(json.dumps(st, indent=1))


if __name__ == "__main__":
    main()
