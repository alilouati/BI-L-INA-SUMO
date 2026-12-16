"""Design run with the v2 model (strategy antibodies, fixed-horizon replay F1, eps-constrained upper level).
  python experiments/run_design2.py bilina --seed 0
  algos: bilina | birand | bif1 | slea | bilina-ratio (draft eq. 3 upper level)"""
import argparse, json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bilina.network2 import load_pool2, Scorer2, F2Eval2
from bilina.algorithms import run_bilevel, run_single_level

OUT = ROOT / "results" / "bilina2"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("algo"); ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--NU", type=int, default=20); ap.add_argument("--GU", type=int, default=15)
    ap.add_argument("--f2-seeds", type=int, default=2); ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--eps", type=float, default=0.01)
    ap.add_argument("--default", default=None, help="strategy used when no antibody is activated (e.g. ACT90); default from pool.json (FT25)")
    a = ap.parse_args()
    pool = load_pool2()
    if a.default:
        from bilina.strategies import LIB_NAMES
        pool["default"] = LIB_NAMES.index(a.default)
    name = a.algo + (f"-{a.default.lower()}" if a.default else "")
    sc = Scorer2(pool, dict(np.load(OUT / "replay_strategies.npz")))
    f2 = F2Eval2(pool, seeds=a.f2_seeds, procs=a.procs)
    loss_f2 = lambda Q: f2.delay(Q)                     # delay on the learning scenarios
    logf = open(OUT / f"design_{name}_s{a.seed}.log", "w")
    def log(m):
        print(m, flush=True); logf.write(m + "\n"); logf.flush()
    log(f"D_FT = {f2.d_ft:.1f}")
    if a.algo == "slea":
        ref = json.loads((OUT / f"design_bilina_s{a.seed}.json").read_text())
        res = run_single_level(sc, f2, a.seed, ref["f1_evals"], ref["f2_nets"], log=log, upper="eps", eps=a.eps, loss_of=loss_f2)
        b = res["best"]
        out = {"algo": name, "default": int(pool["default"]), "seed": a.seed, "u": list(b["u"]), "net": b["net"].to_dict(), "Q": b["Q"], "F2": b["Q"],
               "F1": b["F1"], "F": b["F"], "f2_sims": f2.n_sims, "f1_evals": res["f1_evals"], "f2_nets": res["f2_nets"], "time_s": res["time_s"], "d_ft": f2.d_ft}
    else:
        kw, ws, q, upper = {"bilina": ({}, True, "F2", "eps"), "birand": ({"mode": "random"}, True, "F2", "eps"),
                            "bif1": ({}, True, "F1", "eps"), "bilina-ratio": ({}, True, "F2", "ratio")}[a.algo]
        res = run_bilevel(sc, f2, a.seed, a.NU, a.GU, lower_kw=kw, warm_start=ws, q=q, log=log, upper=upper,
                          eps=a.eps, loss_of=(loss_f2 if q == "F2" else (lambda Q: 1 - Q)))
        b = res["best"]
        Q2 = f2.evaluate([b["net"]])[0]
        out = {"algo": name, "default": int(pool["default"]), "seed": a.seed, "u": list(b["u"]), "net": b["net"].to_dict(), "Q": b["Q"], "F2": Q2,
               "F1": b["F1"], "F": b["F"], "f1_evals": res["f1_evals"], "f2_sims": f2.n_sims, "f2_nets": len(f2.cache),
               "time_s": res["time_s"], "d_ft": f2.d_ft, "history": res["history"],
               "archive": [{"u": list(v["u"]), "net": v["net"].to_dict(), "Q": f2.cache.get(v["net"].canonical()), "F1": v["F1"]}
                           for v in res["cache"].values()],
               "f1_vs_f2": [[v["F1"], f2.cache[v["net"].canonical()]] for v in res["cache"].values() if v["net"].canonical() in f2.cache]}
    (OUT / f"design_{name}_s{a.seed}.json").write_text(json.dumps(out, indent=1, default=float))
    log(f"done: u={out['u']} F2={out['F2']:.4f} D={f2.delay(out['F2']):.1f} (FT {f2.d_ft:.1f})")
    f2.close()


if __name__ == "__main__":
    main()
