"""Tune the decision interval Δ of the acyclic rule-based baselines on the LEARNING scenarios
(T2-T4, Table 1) — never on the test scenarios. Also reports LQF-MWM stops per vehicle, the
KPI used to check the LQF-MWM set-up against IS 2018 (Figs. 13/16/19: ~2-3 stops)."""
import sys, json
from multiprocessing import Pool
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from scenarios.scenarios import TRAIN, TEST, scaled
from tsc.runner import run
from tsc.controllers.classic import MaxPressure, AdvancedMP, LQFMWM

SCALE = float(sys.argv[1]) if len(sys.argv) > 1 else 0.8
CTRL = {"MaxPressure": MaxPressure, "Advanced-MP": AdvancedMP, "LQF-MWM": LQFMWM}
DELTAS = (10, 20, 30, 45, 60)

def job(a):
    c, d, s, seed = a
    m = run(CTRL[c](d), scaled(TRAIN[s], SCALE, s), seed, f"/tmp/tune/{c}{d}{s}{seed}")
    return a, m["avg_delay"], m["avg_stops"]

if __name__ == "__main__":
    jobs = [(c, d, s, sd) for c in CTRL for d in DELTAS for s in ("T2", "T3", "T4") for sd in (0, 1)]
    with Pool(4) as p:
        R = p.map(job, jobs)
    best = {}
    for c in CTRL:
        rows = []
        for d in DELTAS:
            dl = np.mean([r[1] for r in R if r[0][0] == c and r[0][1] == d])
            st = np.mean([r[2] for r in R if r[0][0] == c and r[0][1] == d])
            rows.append((d, round(dl, 1), round(st, 2)))
        best[c] = min(rows, key=lambda x: x[1])[0]
        print(c, rows)
    print("best", best)
    (ROOT / "results" / f"tuned_delta_scale{SCALE}.json").write_text(json.dumps(best))
