"""Pick the best single library strategy on the learning scenarios (T2-T4, design seeds), so the
designed networks are compared with their best component (never selected on test data)."""
import json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from scenarios.scenarios import TRAIN, scaled
from tsc.runner import run
from tsc.controllers.classic import Controller
from bilina.strategies import library, LIB_NAMES, EPOCH


class StrategyController(Controller):
    def __init__(self, idx):
        self.s = library()[idx]; self.name = f"Best-strategy({self.s.name})"
    def reset(self, env):
        self.s.start(env)
    def decide(self, env):
        return self.s.decide(env)


def job(a):
    i, scen, k = a
    return a, run(StrategyController(i), scaled(TRAIN[scen], 0.8, scen), 1000 + k, f"/tmp/bs/{scen}")["delay_per_generated_veh"]


if __name__ == "__main__":
    jobs = [(i, s, k) for i in range(len(LIB_NAMES)) for s in ("T2", "T3", "T4") for k in range(2)]
    with Pool(4) as p:
        R = p.map(job, jobs)
    d = {LIB_NAMES[i]: float(np.mean([r for (j, s, k), r in R if j == i])) for i in range(len(LIB_NAMES))}
    best = min(d, key=d.get)
    print(json.dumps(d, indent=1)); print("best:", best)
    (ROOT / "results" / "bilina2" / "best_strategy.json").write_text(json.dumps({"scores": d, "best": best, "index": LIB_NAMES.index(best)}))
