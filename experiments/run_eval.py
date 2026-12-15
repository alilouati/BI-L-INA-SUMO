"""Evaluate every controller on the IS 2018 test scenarios S1-S4 (40 min) over several seeds.
usage: python experiments/run_eval.py --scale 0.8 --seeds 5"""
import argparse, json, sys, collections
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from scenarios.scenarios import TEST, scaled
from tsc.runner import run
from tsc.controllers.classic import FixedTime, Webster, Actuated, SOTL, MaxPressure, AdvancedMP, LQFMWM
from ina.ina import INA, ImmuneNetwork

PAPER = {  # IS 2018 Fig. 10, average total delay per vehicle (s), VISSIM 7
    "INA": [232.8204, 278.5339, 246.6158, 253.5212], "LQF-MWM": [267.6645, 293.8041, 276.1069, 282.3854],
    "FX(120)": [297.7117, 329.6815, 315.0001, 295.3237], "FX(240)": [316.4364, 341.9565, 323.1708, 316.3128]}


def make(name, sc, a):
    d = a.delta
    if name == "FX(120)": return FixedTime((25,) * 4)
    if name == "FX(240)": return FixedTime((55,) * 4)
    if name == "Webster": return Webster(sc)
    if name == "Actuated": return Actuated()
    if name == "SOTL": return SOTL()
    if name == "MaxPressure": return MaxPressure(d["MaxPressure"])
    if name == "MaxPressure(Δ10)": c = MaxPressure(10); c.name = name; return c
    if name == "Advanced-MP": return AdvancedMP(d["Advanced-MP"])
    if name == "LQF-MWM": return LQFMWM(d["LQF-MWM"])
    if name == "LQF-MWM(Δ10)": c = LQFMWM(10); c.name = name; return c
    if name == "INA-paper": return INA(ImmuneNetwork.from_paper(), sc.period, name=name)
    if name.startswith("INA-SUMO"):
        net = ImmuneNetwork.from_json(a.ina_net)
        mode = {"INA-SUMO": "paper", "INA-SUMO-inv": "inverse", "INA-SUMO-NN": "nearest"}[name]
        return INA(net, sc.period, name=name, affinity_mode=mode)
    if name in ("DQN", "PressLight", "FRAP", "MPLight"):
        from tsc.drl.agents import DRLAgent
        import torch
        ag = DRLAgent(name)
        ck = torch.load(Path(a.drl_dir) / f"{name}_seed0.pt")
        n_in = {"DQN": 12, "PressLight": 36, "FRAP": 13, "MPLight": 13}[name]
        ag._build(n_in); ag.q.load_state_dict(ck["state"])
        return ag
    raise KeyError(name)


def job(args):
    name, s, seed, a = args
    sc = scaled(TEST[s], a.scale, s)
    c = make(name, sc, a)
    m = run(c, sc, seed, f"/tmp/eval/{a.scale}/{name}/{s}{seed}")
    if hasattr(c, "log"):
        m["antibody_use"] = dict(collections.Counter(int(x[1]) for x in c.log))
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", type=float, default=0.8)
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--controllers", default="FX(120),FX(240),Webster,Actuated,SOTL,MaxPressure,MaxPressure(Δ10),Advanced-MP,LQF-MWM,LQF-MWM(Δ10),DQN,PressLight,FRAP,MPLight,INA-paper,INA-SUMO,INA-SUMO-inv,INA-SUMO-NN")
    ap.add_argument("--ina-net", default=str(ROOT / "results" / "ina_sumo" / "network_dmax120_seed0.json"))
    ap.add_argument("--drl-dir", default=str(ROOT / "results" / "drl"))
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    dpath = ROOT / "results" / f"tuned_delta_scale{a.scale}.json"
    a.delta = json.loads(dpath.read_text()) if dpath.exists() else {"MaxPressure": 10, "Advanced-MP": 10, "LQF-MWM": 10}
    names = a.controllers.split(",")
    jobs = [(n, s, sd, a) for n in names for s in TEST for sd in range(a.seeds)]
    with Pool(a.procs) as p:
        rows = p.map(job, jobs, chunksize=1)
    df = pd.DataFrame(rows)
    tag = a.tag or f"scale{a.scale}"
    out = ROOT / "results" / f"eval_{tag}.csv"
    df.to_csv(out, index=False)
    piv = df.pivot_table(index="controller", columns="scenario", values="avg_delay", aggfunc="mean").reindex(names)
    sd = df.pivot_table(index="controller", columns="scenario", values="avg_delay", aggfunc="std").reindex(names)
    print(piv.round(1).to_string())
    print("\nstd\n", sd.round(1).to_string())
    print("\nstops\n", df.pivot_table(index="controller", columns="scenario", values="avg_stops").reindex(names).round(2).to_string())
    print("wrote", out)


if __name__ == "__main__":
    main()
