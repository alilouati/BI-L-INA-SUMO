"""One design run of BI-L-INA or a comparator.
  python experiments/run_design.py bilina --seed 0
  algos: bilina | birand (random lower level) | bif1 (Q = F1) | bilina-nows (no warm start) | slea"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bilina.pool import load_pool
from bilina.network import ReplayScorer
from bilina.fidelity import F2Evaluator
from bilina.algorithms import run_bilevel, run_single_level, complexity

OUT = ROOT / "results" / "bilina"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("algo")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--NU", type=int, default=20)
    ap.add_argument("--GU", type=int, default=20)
    ap.add_argument("--f2-seeds", type=int, default=2)
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    pool = load_pool(ROOT / "results" / "ina_sumo" / "memory_dmax240_repeat_seed0.json")
    table = dict(np.load(OUT / "replay_table.npz"))
    sc = ReplayScorer(pool, table)
    f2 = F2Evaluator(pool, seeds=a.f2_seeds, procs=a.procs)
    logf = open(OUT / f"design_{a.algo}_s{a.seed}.log", "w")
    def log(m):
        print(m, flush=True); logf.write(m + "\n"); logf.flush()
    log(f"D_FT (learning scenarios) = {f2.d_ft:.1f}")
    if a.algo == "slea":
        ref = json.loads((OUT / f"design_bilina_s{a.seed}.json").read_text())
        res = run_single_level(sc, f2, a.seed, ref["f1_evals"], ref["f2_nets"], log=log)
        best = res["best"]
        out = {"algo": a.algo, "seed": a.seed, "u": list(best["u"]), "net": best["net"].to_dict(), "Q": best["Q"],
               "F1": best["F1"], "F": best["F"], "f1_evals": res["f1_evals"], "f2_nets": res["f2_nets"],
               "time_s": res["time_s"], "d_ft": f2.d_ft}
    else:
        kw = {"bilina": ({}, True, "F2"), "birand": ({"mode": "random"}, True, "F2"),
              "bif1": ({}, True, "F1"), "bilina-nows": ({}, False, "F2")}[a.algo]
        res = run_bilevel(sc, f2, a.seed, a.NU, a.GU, lower_kw=kw[0], warm_start=kw[1], q=kw[2], log=log)
        b = res["best"]
        Q2 = f2.evaluate([b["net"]])[0]          # report F2 of the returned network for every variant
        # highest-quality network seen in the run (for the complexity/quality trade-off analysis)
        mq = max(res["cache"].values(), key=lambda v: f2.cache.get(v["net"].canonical(), -1))
        out = {"algo": a.algo, "seed": a.seed, "u": list(b["u"]), "net": b["net"].to_dict(), "Q": b["Q"], "F2": Q2,
               "F1": b["F1"], "F": b["F"], "f1_evals": res["f1_evals"], "f2_sims": f2.n_sims,
               "f2_nets": len(f2.cache), "time_s": res["time_s"], "d_ft": f2.d_ft, "history": res["history"],
               "maxQ": {"u": list(mq["u"]), "net": mq["net"].to_dict(), "Q": f2.cache.get(mq["net"].canonical()),
                        "F": mq["F"]},
               "f1_vs_f2": [[v["F1"], f2.cache[v["net"].canonical()]] for v in res["cache"].values()
                            if v["net"].canonical() in f2.cache]}
    (OUT / f"design_{a.algo}_s{a.seed}.json").write_text(json.dumps(out, indent=1, default=float))
    log(f"done: u={out['u']} F={out['F']:.4f} Q={out['Q']:.4f} time={out['time_s']:.0f}s")
    f2.close()


if __name__ == "__main__":
    main()
