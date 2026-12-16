"""Fig. 1 of Paper A (v2 model): bi-level structure, inputs, fidelities."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
OR, GR, BL, INK = "#e8590c", "#2b8a3e", "#1864ab", "#212529"
fig = plt.figure(figsize=(11.3, 6.6)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 113); ax.set_ylim(0, 66); ax.axis("off")
def box(x, y, w, h, c, title, lines, fill="white", ts=12.5, ls=10.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=0.8", ec=c, fc=fill, lw=1.8))
    ax.text(x + 1.5, y + h - 2.2, title, color=c, fontsize=ts, weight="bold", va="top")
    for i, l in enumerate(lines):
        ax.text(x + 1.5, y + h - 6.6 - i * 2.55, l, color=INK, fontsize=ls, va="top")
box(2, 40, 72, 23, OR, "Upper level (leader): network complexity", [
    "Decision u = (K, c1, ..., cK): K antibodies, ci idiotypic links of antibody i",
    "Complexity C(u) = K/N + mean(ci)/(N-1)",
    "Objective: min C(u)  s.t.  D(u) <= (1 + eps) * D_best   (eps = 1 %)",
    "   D(u) = closed-loop delay of the best network for u (from Q* = F2)",
    "Constraints: 2 <= K <= N,  1 <= ci <= K-1;  Gray-coded EA"])
box(2, 3, 72, 25, OR, "Lower level (follower): network structure, one problem per u", [
    "Decision l = (sigma, E): which K antibodies of the pool, and the",
    "   idiotypic adjacency E with out-degree ci and no self-links",
    "Objective: max Q(u, l), the control quality of the immune network",
    "   F1 (every candidate, ms): replay score on 215 saved disturbance states",
    "   F2 (T = 3 elites, SUMO): D_FT / (D_FT + D) over 3 scenarios x 2 seeds",
    "CODBA: 4 sub-populations x 5, shared archive, warm start"])
ax.add_patch(FancyArrowPatch((24, 39.5), (24, 28.6), arrowstyle="-|>", mutation_scale=18, color=OR, lw=2.2))
ax.text(25.5, 34, "u fixed", color=OR, fontsize=10.5)
ax.add_patch(FancyArrowPatch((50, 28.6), (50, 39.5), arrowstyle="-|>", mutation_scale=18, color=OR, lw=2.2))
ax.text(51.5, 34, "best network l*(u), Q*(u)", color=OR, fontsize=10.5)
box(78, 40, 33, 23, GR, "Antibody pool (N = 16)", [
    "Pre-condition: pathogen (QL, QD, P)",
    "Response: a control strategy from a",
    "   library of 17 (fixed time, Max-",
    "   Pressure, LQF, gap-actuated)",
    "Default response when no antibody",
    "   is activated: best library strategy"], fill="#ebfbee", ls=9.6)
box(78, 20.5, 33, 16.5, BL, "Replay table (built once)", [
    "Restore each saved state (saveState)",
    "and run every strategy for 900 s;",
    "cost of eq. (11) incl. entry backlog",
    "=> F1 of any network by lookup"], fill="#e7f5ff", ls=9.6)
box(78, 3, 33, 14.5, BL, "SUMO / libsumo", [
    "Learning scenarios T2-T4, 2 seeds",
    "Delay per generated vehicle of the",
    "   network controller => F2"], fill="#e7f5ff", ls=9.6)
for (x0, y0, x1, y1, c) in [(77.6, 51, 74.6, 51, GR), (77.6, 28, 74.6, 20, BL), (77.6, 10, 74.6, 10, BL)]:
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=15, color=c, lw=1.8))
fig.savefig("fig_bilevel_model.png", dpi=200)
