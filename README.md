# BI-L-INA · Step 1: SUMO rebuild of the IS 2018 intersection and baselines

Everything runs in SUMO 1.29 through libsumo (TraCI API). No VISSIM.
VISSIM numbers from Louati et al. (2018) are used **only as calibration targets** and are
never ranked together with SUMO numbers.

```
network/            build_network.py -> is2018.net.xml (4 x 400 m approaches, 2 in-lanes:
                    right-only + shared straight/left, split phasing, 3 s yellow + 2 s all-red)
scenarios/          scenarios.py: learning scenarios T1-T4 (Table 1) and test scenarios S1-S4
                    (Sec. 5.3), Poisson arrivals, incident blocking, demand scale factor
tsc/env.py          shared TraCI environment: decide(env) -> (phase, green), intergreen handling,
                    IS 2018 pathogen features, movement counts/pressure, metrics from tripinfo
tsc/runner.py       run(controller, scenario, seed) -> metrics dict
tsc/controllers/    classic.py: FX(120), FX(240), Webster, Actuated (SUMO native), SOTL,
                    Max-Pressure, Advanced-MP, LQF-MWM
tsc/drl/            agents.py: DQN, PressLight, FRAP, MPLight (PyTorch); train.py
ina/                ina.py: immune network + INA controller (Fig. 6/7, eqs. 2, 6, 10)
                    learn.py: re-learning of memory + network in SUMO (Sec. 4.1-4.2)
                    data/: published memory (Fig. 8) and network (Table 2), transcribed
experiments/        tune_delta.py (Δ of acyclic baselines, learning scenarios only),
                    run_eval.py (S1-S4 x seeds)
results/            CSV/JSON outputs, trained DRL models, learned immune networks, logs
docs/               BASELINES.md (choice of baselines), CALIBRATION.md (what matched)
```

## Reproduce
```bash
pip install -r requirements.txt
python network/build_network.py
python experiments/tune_delta.py 0.8
python ina/learn.py --scale 0.8 --dmax 120            # ~5 min on 4 cores
for k in DQN PressLight FRAP MPLight; do python tsc/drl/train.py $k --episodes 150; done
python experiments/run_eval.py --scale 0.8 --seeds 5   # 18 controllers x 4 scenarios x 5 seeds
```
A 40-min scenario runs in 2-5 s, so the full evaluation takes about 10 minutes on 4 cores.

## Step 3: BI-L-INA v2 (strategy antibodies) — results in docs/PAPER_A_RESULTS_v2.md
```
python bilina/pool2.py && python bilina/finalise_pool2.py      # 17-strategy replay table + pool
python experiments/best_strategy.py                              # best single strategy baseline
experiments/design_queue2.sh                                     # 17 design runs (resumable, ~6 h)
experiments/eval_queue2.sh                                       # S1-S7 x 30 seeds per network (resumable)
python experiments/analyse_paperA2.py                            # tables, stats, figures -> results/paperA2
```
