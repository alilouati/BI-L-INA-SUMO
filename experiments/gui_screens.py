"""Real sumo-gui screenshots of a BI-L-INA run (needs an X display, e.g. Xvfb :99).
  DISPLAY=:99 python experiments/gui_screens.py design.json SCEN SEED out_prefix t1:zoom t2:zoom ...
zoom is the sumo-gui zoom percent; the view is centred on the junction (or on x,y if given as t:zoom:x:y)."""
import sys, json
import traci as _traci
sys.modules["libsumo"] = _traci           # use TraCI (GUI) instead of libsumo
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from scenarios.scenarios import ALL, scaled
from tsc.env import TSCEnv, traci, TLS
from bilina.network2 import load_pool2, NetController2
from bilina.network import Net
from bilina.strategies import LIB_NAMES

dsg = json.loads(Path(sys.argv[1]).read_text()); sname, seed, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]
shots = {}
for a in sys.argv[5:]:
    p = a.split(":"); shots[int(p[0])] = [float(x) for x in p[1:]]
pool = load_pool2(); pool["default"] = dsg.get("default", pool["default"])
sc = scaled(ALL[sname], 0.8, sname)
c = NetController2(pool, Net(dsg["net"]["sigma"], dsg["net"]["A"]), sc.period)
gs = Path("/tmp/viz/gui.xml")
gs.write_text('<viewsettings><scheme name="real world"/><delay value="0"/></viewsettings>')
env = TSCEnv(sc, seed=seed, workdir="/tmp/viz/guiwork", gui=True,
             extra_args=["--start", "--quit-on-end", "--gui-settings-file", str(gs), "--window-size", "1600,1200"]).start()
c.reset(env)
jx, jy = traci.junction.getPosition("C")
info = {}
state = {"ab": -1}
def hook(e):
    if e.t in shots:
        z = shots[e.t]; x, y = (z[1], z[2]) if len(z) > 2 else (jx, jy)
        traci.gui.setZoom("View #0", z[0]); traci.gui.setOffset("View #0", x, y)
        f = f"{out}_t{e.t}.png"; traci.gui.screenshot("View #0", f, 1600, 1200)
        ab = state["ab"]
        info[f] = {"t": e.t, "strategy": LIB_NAMES[int(pool["strategy"][ab])] if ab >= 0 else LIB_NAMES[int(pool["default"])] + " (default)",
                   "antibody": int(ab), "queues": e.true_queues(), "tls": traci.trafficlight.getRedYellowGreenState(TLS)}
last = max(shots) + 2
while not env.done() and env.t < last:
    n0 = len(c.log); ph, g = c.decide(env)
    if len(c.log) > n0: state["ab"] = c.log[-1][1]
    env.apply(ph, g, hook=hook)
traci.close()
Path(f"{out}_info.json").write_text(json.dumps(info, indent=1)); print(json.dumps(info, indent=1))
