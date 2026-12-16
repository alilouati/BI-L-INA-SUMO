"""Record vehicle positions, signal states and the active antibody/strategy of one SUMO run
of a v2 design network, for a visual check (see render_run.py).
  python experiments/record_run.py results/bilina2/design_bilina-act90_s0.json S5 out.pkl"""
import json, pickle, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from scenarios.scenarios import ALL, scaled
from tsc.env import TSCEnv, traci, TLS
from bilina.network2 import load_pool2, NetController2
from bilina.network import Net
from bilina.strategies import LIB_NAMES

dsg = json.loads(Path(sys.argv[1]).read_text()); sname = sys.argv[2]
pool = load_pool2()
if "default" in dsg: pool["default"] = dsg["default"]
sc = scaled(ALL[sname], 0.8, sname)
c = NetController2(pool, Net(dsg["net"]["sigma"], dsg["net"]["A"]), sc.period)
env = TSCEnv(sc, seed=int(sys.argv[4]) if len(sys.argv) > 4 else 100, workdir="/tmp/viz/work").start(); c.reset(env)
shapes = {l: traci.lane.getShape(l) for l in traci.lane.getIDList() if not l.startswith(":")}
links = [l[0][0] if l else None for l in traci.trafficlight.getControlledLinks(TLS)]
frames, ab = [], -1
while not env.done():
    n0 = len(c.log)
    phase, g = c.decide(env)
    if len(c.log) > n0: ab = c.log[-1][1]
    env.apply(phase, g, hook=lambda *a, **k: frames.append({
        "t": env.t, "ab": ab, "strategy": LIB_NAMES[int(pool["strategy"][ab])] if ab >= 0 else LIB_NAMES[int(pool["default"])] + " (default)",
        "veh": [(traci.vehicle.getPosition(v), traci.vehicle.getAngle(v), traci.vehicle.getSpeed(v)) for v in traci.vehicle.getIDList()],
        "tls": traci.trafficlight.getRedYellowGreenState(TLS), "q": env.true_queues(),
        "waiting": traci.simulation.getMinExpectedNumber() - len(traci.vehicle.getIDList())}))
env.close()
m = env.metrics()
pickle.dump({"frames": frames, "shapes": shapes, "links": links, "metrics": m, "design": dsg["algo"] + f"-s{dsg['seed']}",
             "scenario": sname, "sigma": dsg["net"]["sigma"], "strategies": [LIB_NAMES[int(pool['strategy'][i])] for i in dsg["net"]["sigma"]]},
            open(sys.argv[3], "wb"))
print(len(frames), "frames", m["delay_per_generated_veh"])
