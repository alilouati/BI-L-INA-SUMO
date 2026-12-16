"""Fig.: sumo-gui screenshots of the test bed and of the designed controller in action."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
INK = "#111111"
P = [("shots/S1_t180.png", "(a) Junction layout (S1, t = 3 min)"),
     ("shots/S1_t600.png", "(b) Saturated approaches (S1, t = 10 min)"),
     ("shots/S5_t1100.png", "(c) Lane closure on A2 (S5, t = 18 min 20 s)"),
     ("shots/S4_t251.png", "(d) Antibody override, MP45+A1 (S4, t = 4 min 11 s)")]
fig, axs = plt.subplots(2, 2, figsize=(12, 9.4))
for ax, (f, t) in zip(axs.flat, P):
    ax.imshow(Image.open(f)); ax.set_axis_off(); ax.set_title(t, fontsize=12, loc="left", color=INK)
lab = dict(fontsize=12, weight="bold", color="white", bbox=dict(boxstyle="round,pad=0.25", fc="#1f1f1f", ec="none"))
note = dict(fontsize=9.5, color=INK, bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#444444", lw=0.8))
arr = dict(arrowstyle="-|>", color="white", lw=1.6)
a = axs[0, 0]
for x, y, s in [(760, 120, "A1"), (1500, 600, "A2"), (840, 1150, "A3"), (60, 580, "A4")]: a.text(x, y, s, **lab)
a.annotate("right-turn lane", xy=(300, 748), xytext=(140, 900), arrowprops=arr, **note)
a.annotate("shared through/left lane", xy=(300, 712), xytext=(80, 470), arrowprops=arr, **note)
a.annotate("signal of A2 (green)", xy=(935, 655), xytext=(1030, 470), arrowprops=arr, **note)
a.annotate("stop line (red)", xy=(650, 730), xytext=(420, 1000), arrowprops=arr, **note)
b = axs[0, 1]
for x, y, s in [(830, 60, "A1"), (1480, 520, "A2"), (840, 1140, "A3"), (40, 520, "A4")]: b.text(x, y, s, **lab)
b.text(900, 980, "queues of 30-50 veh\non A3 and A4", **note)
c = axs[1, 0]
c.annotate("broken-down vehicle\n(shared lane closed 900-1500 s)", xy=(475, 683), xytext=(560, 860), arrowprops=dict(arrowstyle="-|>", color="#d00000", lw=1.8), **note)
c.text(560, 470, "A2 has green: only its right-turn\nlane can discharge", **note)
for x, y, s in [(320, 120, "A1"), (1480, 600, "A2"), (40, 640, "A4")]: c.text(x, y, s, **lab)
d = axs[1, 1]
d.text(900, 300, "Ab14 won (state closest to its\n\"long queue on A1\" pre-condition):\nmax-pressure with A1 weighted x2;\nA1 has green and discharges", **note)
for x, y, s in [(720, 120, "A1"), (1480, 820, "A2"), (40, 820, "A4")]: d.text(x, y, s, **lab)
fig.tight_layout(); fig.savefig("fig_sumo_screens.png", dpi=170)
