"""Paper A test protocol: every controller on S1-S7, 30 test seeds (100..129) never used in design.
Controllers: rule-based and DRL baselines, INA-paper, FULL-INA (pool), designed networks (json).
  python experiments/eval_paperA.py --nets results/bilina/design_bilina_s*.json --tag main"""
import argparse, glob, json, sys, collections
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from scenarios.scenarios import TEST, UNSEEN, scaled
from tsc.runner import run
from tsc.controllers.classic import FixedTime, Webster, Actuated, SOTL, MaxPressure, AdvancedMP, LQFMWM
from ina.ina import INA, ImmuneNetwork
from bilina.pool import load_pool
from bilina.network import NetController, Net, full_network

SCEN = {**TEST, **UNSEEN}
BASELINES = ["FX(120)", "FX(240)", "Webster", "Actuated", "SOTL", "MaxPressure", "Advanced-MP", "LQF-MWM",
             "DQN", "PressLight", "FRAP", "MPLight", "INA-paper", "FULL-INA"]
POOL_JSON = ROOT / "results" / "ina_sumo" / "memory_dmax240_repeat_seed0.json"


def make(spec, sc, seed, a):
    d = a.delta
    if spec == "FX(120)": return FixedTime((25,) * 4)
    if spec == "FX(240)": return FixedTime((55,) * 4)
    if spec == "Webster": return Webster(sc)
    if spec == "Actuated": return Actuated()
    if spec == "SOTL": return SOTL()
    if spec == "MaxPressure": return MaxPressure(d["MaxPressure"])
    if spec == "Advanced-MP": return AdvancedMP(d["Advanced-MP"])
    if spec == "LQF-MWM": return LQFMWM(d["LQF-MWM"])
    if spec == "INA-paper": return INA(ImmuneNetwork.from_paper(), sc.period, name=spec)
    if spec == "FULL-INA":
        return NetController(load_pool(a.pool), full_network(load_pool(a.pool)), sc.period, name=spec)
    if spec in ("DQN", "PressLight", "FRAP", "MPLight"):
        import torch
        from tsc.drl.agents import DRLAgent
        ag = DRLAgent(spec)
        ck = torch.load(Path(a.drl_dir) / f"{spec}_seed{seed % 5}.pt")
        ag._build({"DQN": 12, "PressLight": 36, "FRAP": 13, "MPLight": 13}[spec]); ag.q.load_state_dict(ck["state"])
        return ag
    if spec == "Best-strategy":
        from experiments.best_strategy import StrategyController
        b = json.loads((ROOT / "results" / "bilina2" / "best_strategy.json").read_text())
        return StrategyController(b["index"])
    if spec.startswith("NET2:"):
        from bilina.network2 import load_pool2, NetController2
        dsg = json.loads(Path(spec[5:]).read_text())
        name = f'V2-{dsg["algo"].upper()}-s{dsg["seed"]}'
        pool = load_pool2()
        if "default" in dsg: pool["default"] = dsg["default"]
        return NetController2(pool, Net(dsg["net"]["sigma"], dsg["net"]["A"]), sc.period, name=name)
    if spec.startswith("NET:"):
        path = spec[4:]
        dsg = json.loads(Path(path).read_text())
        name = f'{dsg["algo"].upper()}-s{dsg["seed"]}'
        return NetController(load_pool(a.pool), Net(dsg["net"]["sigma"], dsg["net"]["A"]), sc.period, name=name)
    raise KeyError(spec)


def job(args):
    spec, s, seed, a = args
    sc = scaled(SCEN[s], a.scale, s)
    c = make(spec, sc, seed, a)
    m = run(c, sc, seed, f"/tmp/evalA/{s}{seed}")
    m["controller"] = c.name
    if hasattr(c, "log"):
        m["fallback_share"] = float(np.mean([x[1] < 0 for x in c.log])) if c.log else 0.0
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--baselines", default=",".join(BASELINES))
    ap.add_argument("--nets", nargs="*", default=[])
    ap.add_argument("--nets2", nargs="*", default=[])
    ap.add_argument("--scenarios", default="S1,S2,S3,S4,S5,S6,S7")
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--scale", type=float, default=0.8)
    ap.add_argument("--pool", default=str(POOL_JSON))
    ap.add_argument("--drl-dir", default=str(ROOT / "results" / "drl5"))
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--tag", default="main")
    a = ap.parse_args()
    a.delta = json.loads((ROOT / "results" / f"tuned_delta_scale{a.scale}.json").read_text())
    specs = [b for b in a.baselines.split(",") if b] + [f"NET:{p}" for n in a.nets for p in sorted(glob.glob(n))] \
        + [f"NET2:{p}" for n in a.nets2 for p in sorted(glob.glob(n))]
    jobs = [(sp, s, 100 + k, a) for sp in specs for s in a.scenarios.split(",") for k in range(a.seeds)]
    print(len(jobs), "runs", flush=True)
    with Pool(a.procs) as p:
        rows = p.map(job, jobs, chunksize=2)
    df = pd.DataFrame(rows)
    out = ROOT / "results" / "paperA" / f"eval_{a.tag}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(df.pivot_table(index="controller", columns="scenario", values="delay_per_generated_veh").round(1).to_string())
    print("wrote", out)


if __name__ == "__main__":
    main()
