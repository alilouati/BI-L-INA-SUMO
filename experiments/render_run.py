"""Render a recording from record_run.py to MP4 (top view of the intersection).
  python experiments/render_run.py in.pkl out.mp4 --t0 450 --t1 1050 --fps 20"""
import argparse, pickle, subprocess
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ap = argparse.ArgumentParser(); ap.add_argument("pkl"); ap.add_argument("out")
ap.add_argument("--t0", type=int, default=0); ap.add_argument("--t1", type=int, default=600); ap.add_argument("--fps", type=int, default=20)
a = ap.parse_args()
d = pickle.load(open(a.pkl, "rb"))
INK, INK2, ROAD, BLUE, ORANGE = "#191919", "#666666", "#d9d9d9", "#257de0", "#f47230"
SIG = {"G": "#2e9e44", "g": "#2e9e44", "y": "#f2b705", "r": "#d63a3a", "s": "#d63a3a", "o": "#999999"}
fig = plt.figure(figsize=(9.6, 7.2), dpi=100)
ax = fig.add_axes([0.0, 0.0, 0.75, 1.0]); ax.set_aspect("equal"); ax.axis("off")
for l, sh in d["shapes"].items():
    sh = np.array(sh); ax.plot(sh[:, 0], sh[:, 1], color=ROAD, lw=3.2, solid_capstyle="butt", zorder=1)
allp = np.vstack([np.array(s) for s in d["shapes"].values()])
cx, cy = allp.mean(0)
ax.set_xlim(cx - 450, cx + 450); ax.set_ylim(cy - 440, cy + 440)
# stop-line markers: one per controlled in-lane (end point of the lane shape)
in_lanes = sorted({l for l in d["links"] if l})
sl_xy = np.array([d["shapes"][l][-1] for l in in_lanes])
sl_idx = [[i for i, l in enumerate(d["links"]) if l == lane] for lane in in_lanes]
stop = ax.scatter(sl_xy[:, 0], sl_xy[:, 1], s=60, marker="s", c="#999999", zorder=4, edgecolors="white", linewidths=0.8)
veh = ax.scatter([], [], s=9, marker="s", zorder=3, linewidths=0)
for l in in_lanes:
    if l.endswith("_in_1"):
        p = np.array(d["shapes"][l][0]); ax.text(*(p + (p - [cx, cy]) * 0.03), l[:2], ha="center", va="center", color=INK2, fontsize=10)
side = fig.add_axes([0.75, 0.0, 0.25, 1.0]); side.axis("off")
side.text(0.02, 0.96, "BI-L-INA (ACT90 default)", fontsize=12, weight="bold", color=INK, transform=side.transAxes)
net_txt = "Network: " + ", ".join(f"Ab{s}→{st}" for s, st in zip(d["sigma"], d["strategies"]))
side.text(0.02, 0.92, f"Scenario {d['scenario']}, seed 100", fontsize=9, color=INK2, transform=side.transAxes)
side.text(0.02, 0.89, net_txt, fontsize=9, color=INK2, transform=side.transAxes, wrap=True)
t_txt = side.text(0.02, 0.80, "", fontsize=20, color=INK, transform=side.transAxes, family="monospace")
s_lab = side.text(0.02, 0.74, "Active strategy", fontsize=9, color=INK2, transform=side.transAxes)
s_txt = side.text(0.02, 0.69, "", fontsize=14, weight="bold", transform=side.transAxes)
e_txt = side.text(0.02, 0.64, "", fontsize=9, color=INK2, transform=side.transAxes)
side.text(0.02, 0.56, "Queue (veh, halting)", fontsize=9, color=INK2, transform=side.transAxes)
qax = fig.add_axes([0.78, 0.34, 0.19, 0.2]); qax.set_xlim(0, 70); qax.set_yticks(range(4)); qax.set_yticklabels(["A1", "A2", "A3", "A4"])
for s in ("top", "right"): qax.spines[s].set_visible(False)
qax.tick_params(colors=INK2, labelsize=8); qax.invert_yaxis()
bars = qax.barh(range(4), [0] * 4, color="#9c9c9c", height=0.6)
side.text(0.02, 0.24, "■ moving   ", color=BLUE, fontsize=9, transform=side.transAxes)
side.text(0.40, 0.24, "■ stopped", color=ORANGE, fontsize=9, transform=side.transAxes)
side.text(0.02, 0.20, "Stop lines: signal state per lane", fontsize=9, color=INK2, transform=side.transAxes)
if d["scenario"] == "S5":
    side.text(0.02, 0.14, "S5: A2 shared lane blocked\n900–1500 s (incident)", fontsize=9, color=INK2, transform=side.transAxes)
side.text(0.02, 0.04, "Real SUMO 1.29 run, 1 s per frame", fontsize=8, color=INK2, transform=side.transAxes)
fr = [f for f in d["frames"] if a.t0 <= f["t"] < a.t1]
W, H = fig.canvas.get_width_height()
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(a.fps),
                       "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", a.out], stdin=subprocess.PIPE)
for f in fr:
    v = f["veh"]
    if v:
        xy = np.array([p for p, _, _ in v]); sp = np.array([s for _, _, s in v])
        veh.set_offsets(xy); veh.set_color(np.where(sp < 0.1, ORANGE, BLUE))
    else:
        veh.set_offsets(np.empty((0, 2)))
    stop.set_color([SIG.get(f["tls"][ix[0]], "#999") if ix else "#999" for ix in sl_idx])
    m, s = divmod(f["t"], 60); t_txt.set_text(f"t = {m:02d}:{s:02d}")
    s_txt.set_text(f["strategy"]); s_txt.set_color(INK if "default" in f["strategy"] else BLUE)
    e_txt.set_text("no antibody activated" if f["ab"] < 0 else f"antibody Ab{f['ab']} won (120-s epoch)")
    for b, q in zip(bars, f["q"]): b.set_width(q)
    fig.canvas.draw(); ff.stdin.write(fig.canvas.buffer_rgba().tobytes())
ff.stdin.close(); ff.wait(); print("frames", len(fr))
