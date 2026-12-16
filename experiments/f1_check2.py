"""F1 (v2) vs F2 rank correlation on singles + random networks."""
import json, random, sys
from pathlib import Path
import numpy as np
from scipy import stats
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bilina.network import Net
from bilina.network2 import load_pool2, Scorer2, F2Eval2
from bilina.algorithms import random_net
pool = load_pool2()
sc = Scorer2(pool, dict(np.load(ROOT / "results" / "bilina2" / "replay_strategies.npz")))
rng = random.Random(7)
nets = [Net([y], np.zeros((1, 1), np.int8)) for y in range(16)]
for _ in range(64):
    K = rng.randint(2, 16)
    nets.append(random_net((K,) + tuple(rng.randint(1, K - 1) for _ in range(K)), 16, rng))
f2 = F2Eval2(pool, seeds=2, procs=4)
F2 = np.array(f2.evaluate(nets)); f2.close()
F1 = np.array([sc.f1(n) for n in nets])
r = stats.spearmanr(F1, F2)
out = {"n": len(nets), "spearman": float(r.statistic), "p": float(r.pvalue), "F2_range": [float(F2.min()), float(F2.max())],
       "d_ft": f2.d_ft, "K": [int(n.K) for n in nets], "F1": F1.tolist(), "F2": F2.tolist()}
print({k: v for k, v in out.items() if k not in ("K", "F1", "F2")})
Ks = np.array(out["K"]); print("F2 by K: singles", F2[Ks == 1].mean().round(4), "K>=2", F2[Ks > 1].mean().round(4), "max", F2.max().round(4), "K of max", Ks[F2.argmax()])
(ROOT / "results" / "bilina2" / "f1_check.json").write_text(json.dumps(out))
