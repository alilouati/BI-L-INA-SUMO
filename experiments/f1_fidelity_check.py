"""RQ3 diagnostic: rank correlation between replay scores and closed-loop F2 on a common sample
of networks (random sizes/wirings + the 16 single-antibody networks)."""
import json, random, sys
from pathlib import Path
import numpy as np
from scipy import stats
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bilina.pool import load_pool
from bilina.network import ReplayScorer, Net
from bilina.fidelity import F2Evaluator
from bilina.algorithms import random_net

pool = load_pool(ROOT / "results" / "ina_sumo" / "memory_dmax240_repeat_seed0.json")
tabs = {"one-cycle": ROOT / "results" / "bilina" / "replay_table.npz",
        "repeat-600s": ROOT / "results" / "bilina" / "replay_table_h600.npz"}
scorers = {k: ReplayScorer(pool, dict(np.load(v))) for k, v in tabs.items() if v.exists()}
rng = random.Random(7)
nets = [Net([y], np.zeros((1, 1), np.int8)) for y in range(16)]
for _ in range(64):
    K = rng.randint(2, 16)
    nets.append(random_net((K,) + tuple(rng.randint(1, K - 1) for _ in range(K)), 16, rng))
f2 = F2Evaluator(pool, seeds=2, procs=int(sys.argv[1]) if len(sys.argv) > 1 else 4)
F2 = np.array(f2.evaluate(nets)); f2.close()
out = {"n": len(nets)}
for k, sc in scorers.items():
    F1 = np.array([sc.f1(n) for n in nets])
    r = stats.spearmanr(F1, F2)
    out[k] = {"spearman": float(r.statistic), "p": float(r.pvalue)}
out["F2_range"] = [float(F2.min()), float(F2.max())]
print(json.dumps(out, indent=1))
(ROOT / "results" / "paperA" / "f1_fidelity_check.json").write_text(json.dumps(out, indent=1))
