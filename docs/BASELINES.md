# Choice of baselines

Criteria: (1) widely cited and used as a baseline in recent TSC papers, (2) has an open
reference implementation that runs on SUMO (LibSignal, RESCO, sumo-rl), (3) meaningful on an
isolated intersection (Paper A); network-level methods are kept for Paper B.

| Controller | Family | Why it is in | Reference implementation followed |
|---|---|---|---|
| FX(120), FX(240) | fixed time | the IS 2018 baselines (continuity, calibration) | IS 2018 Sec. 5.2.1 |
| Webster | fixed time, optimised | textbook optimal fixed-time plan (oracle demand) | Webster 1958 |
| Actuated | vehicle-actuated | what is deployed in practice; standard SUMO baseline | SUMO `type="actuated"` (gap-based) |
| SOTL | self-organising | classic adaptive rule, in LibSignal | LibSignal `sotl.py` (same thresholds) |
| Max-Pressure | adaptive, throughput-optimal | the reference adaptive baseline in nearly every DRL-TSC paper | Varaiya 2013; LibSignal `maxpressure.py` |
| Advanced-MP | adaptive, recent | ICML 2022 rule shown to match/beat many DRL methods | Zhang et al. 2022 (Advanced-XLight) |
| LQF-MWM | adaptive | the IS 2018 adaptive baseline (continuity, calibration) | Wunderlich 2008 / Wu 2010 |
| DQN | deep RL | generic DQN baseline (IntelliLight-style state) | LibSignal `dqn` |
| PressLight | deep RL | KDD 2019, pressure-based reward; heavily cited | Wei et al. 2019; LibSignal `presslight` |
| FRAP | deep RL | CIKM 2019, phase-competition network, designed for single intersections | Zheng et al. 2019; LibSignal `frap` |
| MPLight | deep RL | AAAI 2020, FRAP + pressure; strongest classic DRL baseline in LibSignal | Chen et al. 2020; LibSignal `mplight` |

Deferred to Paper B (multi-intersection): CoLight (graph attention over neighbours; on one
intersection it degenerates to a DQN), MA2C / FMA2C and IPPO (RESCO), Advanced-CoLight /
Advanced-MPLight.

Not included for now: LLM-based controllers (e.g. LLMLight, 2024) need a 7B+ LLM per decision
on GPU and are not reproducible on a CPU set-up; transformer-based transfer models (X-Light,
2024) likewise need GPU training. They can be added later for Paper B if a GPU is available.

Implementation note: LibSignal pins Python 3.7-era packages (numpy 1.21, gym 0.21) and ships
no licence file, so the agents were re-implemented in PyTorch on our own TraCI environment,
following LibSignal's state/reward definitions, network architecture (FRAP) and defaults
(Δ = 10 s, replay buffer, target network, Huber loss). FRAP/MPLight are generalised to arbitrary
phases as in the MPLight paper; with split phasing no two phases share a movement.

Fair-tuning protocol: the decision interval Δ of Max-Pressure, Advanced-MP and LQF-MWM is chosen
from {10, 20, 30, 45, 60} s on the learning scenarios T2-T4 (never on S1-S4); the Δ = 10 s
versions are also reported. DRL agents are trained on the same learning scenarios as INA
(150 episodes each, single training seed).
