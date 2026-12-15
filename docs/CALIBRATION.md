# Step 1 calibration report: IS 2018 in SUMO (15 Dec 2026)

All numbers below are SUMO 1.29, mean of 5 seeds, average delay per vehicle = SUMO time loss
of every vehicle that entered the network (finished or not) over the 40-min test scenario.
VISSIM numbers are quoted only as targets. Raw data: `results/eval_*.csv`.

## 1. What had to be assumed (paper does not report it)
| Item | Choice | Why |
|---|---|---|
| Demand units | Table 1 / Sec. 5.3 counts read as veh/h per approach | matches Table 1 layout and S4 "1800/1200/1000/1400" |
| Demand scale λ | **0.8** (main), 0.4 and 1.0 as sensitivity | λ chosen to fit the *fixed-time* targets only (FX(120), FX(240) delays, 8 numbers): RMS log error 0.077 at 0.8 vs 0.091 at 1.0 and >0.15 at ≤0.6 |
| Turning shares | L/S/R = 0.2/0.5/0.3 | not reported |
| Incident | stopped vehicle at the stop line of each blocked lane, t = 0..block | "approach blocked" |
| Intergreen | 3 s yellow + 2 s all-red | FX(120) = 4 × (25 + 5) |
| LQF-MWM decision interval Δ | 60 s (tuned on learning scenarios T2-T4); Δ = 10 s also reported | with Δ = 60 s LQF-MWM makes 2.2-3.7 stops/veh, matching the paper's ~2-3 (Figs. 13/16/19); Δ = 10 s gives 7-9 |
| INA detection weights | TS = 1·QL + 0·QD, th1 = 12 veh | w1, w2 not reported |
| INA affinity weights | ωQL = 0.5, ωQD = 0.3, ωP = 0.2 | listed weights |
| Empty SubNet / no A > th3 | nearest antibody / highest A | paper silent |

## 2. Did the original INA calibrate? Mostly **no**.
Target (VISSIM): INA beats LQF-MWM by 13.0 / 5.2 / 10.7 / 10.2 % on S1-S4.

| INA variant (λ = 0.8) | vs LQF-MWM (Δ tuned, matches paper's stop counts) | vs LQF-MWM (Δ = 10 s) |
|---|---|---|
| INA-paper: published memory + network (Fig. 8, Table 2) | −17.9 / −15.8 / −17.9 / −19.6 % | **+6.9 / +5.2 / +9.6 / +8.0 %** |
| INA-SUMO: memory + network re-learned in SUMO, eq. (10) as printed | −10.3 / −8.5 / −8.6 / −14.5 % | +12.9 / +11.1 / +16.7 / +12.0 % |
| INA-SUMO-inv: same, affinity enters eq. (10) with a minus sign | −8.2 / −7.4 / −7.0 / −10.5 % | +14.6 / +12.1 / +17.9 / +15.1 % |
| INA-SUMO-inv, Dmax = 240 s | −6.3 / −4.7 / −5.0 / −6.8 % | +16.1 / +14.2 / +19.5 / +17.9 % |
| INA-SUMO-NN: memory only, nearest antibody (no network) | −8.6 / −6.6 / −11.2 / −13.3 % | +14.3 / +12.7 / +14.7 / +12.9 % |

(+ = INA has lower delay.) Same picture at λ = 1.0 (INA 10-23 % worse than tuned LQF-MWM,
3-11 % better than Δ = 10 s LQF-MWM) and at λ = 0.4 (INA much worse than every adaptive rule).

Reading:
* The paper's gains reproduce only against a short-interval LQF-MWM (Δ = 10 s). INA-paper vs that
  LQF-MWM gives 6.9 / 5.2 / 9.6 / 8.0 %, close to 13.0 / 5.2 / 10.7 / 10.2 %. But that LQF-MWM
  stops vehicles 7-9 times, not the ~2-3 times the paper reports, so it is probably not the
  LQF-MWM the paper ran. Against the LQF-MWM that matches the paper's stop counts, INA loses.
* The published network always selects Ab2. Its received stimulation (2,598) dwarfs every
  affinity value, so concentration (eq. 10) picks Ab2 for any pathogen (verified on S1-S4:
  Ab2 chosen in 100 % of disturbed decisions). INA-paper is therefore a fixed 97 s cycle.
* As printed, eq. (10) adds the affinity m_y, which is a distance, so worse matches gain
  concentration. Flipping its sign helps in every scenario (INA-SUMO-inv).
* The network adds nothing over nearest-antibody retrieval (INA-SUMO-NN ≈ INA-SUMO-inv).
* Under the over-saturated demand of the paper, long greens win (less lost time). The INA
  decision space (Σ D ≤ 120 s) and the 240-s sim-optimisation horizon favour short cycles.

What calibrated:
* Absolute delay magnitudes: SUMO FX(120)/FX(240) 281-355 s vs VISSIM 295-342 s.
* Stops per vehicle: FX(120) 5.1-6.8 (paper ~5), FX(240) 2.5-3.8 (paper ~2-3),
  LQF-MWM 2.2-3.7 (paper ~2-3).

What did not calibrate:
* FX(240) is slightly better than FX(120) in SUMO at every λ ≥ 0.6 (ratio 0.91-0.99); in VISSIM it
  is 3-7 % worse. At comparable delay levels SUMO rewards long cycles more than VISSIM did.
* INA's advantage over LQF-MWM (see above).

## 3. Full baseline table (λ = 0.8, mean delay s, 5 seeds)
| Controller | S1 | S2 | S3 | S4 | mean |
|---|---|---|---|---|---|
| PressLight | 283.7 | 310.9 | 291.1 | 281.5 | 291.8 |
| Actuated (SUMO) | 271.3 | 318.2 | 299.6 | 279.5 | 292.1 |
| Max-Pressure (Δ 60) | 276.9 | 319.8 | 296.6 | 278.2 | 292.9 |
| LQF-MWM (Δ 60) | 275.6 | 320.5 | 299.5 | 278.5 | 293.5 |
| Advanced-MP (Δ 60) | 276.9 | 320.8 | 298.8 | 284.5 | 295.3 |
| FX(240) | 278.9 | 323.1 | 300.3 | 289.1 | 297.9 |
| SOTL | 282.5 | 324.2 | 305.5 | 292.7 | 301.2 |
| Webster | 283.4 | 332.2 | 308.7 | 288.5 | 303.2 |
| MPLight | 303.1 | 317.1 | 305.4 | 296.0 | 305.4 |
| INA-SUMO-inv (Dmax 240) | 292.9 | 335.6 | 314.4 | 297.4 | 310.1 |
| FX(120) | 280.8 | 355.3 | 312.4 | 308.9 | 314.3 |
| INA-SUMO | 304.1 | 347.7 | 325.3 | 318.8 | 324.0 |
| FRAP | 309.1 | 348.7 | 333.5 | 307.3 | 324.6 |
| INA-paper | 324.9 | 371.1 | 353.2 | 333.2 | 345.6 |
| DQN | 338.8 | 390.7 | 342.8 | 335.8 | 352.0 |
| LQF-MWM (Δ 10) | 349.1 | 391.3 | 390.5 | 362.3 | 373.3 |
| Max-Pressure (Δ 10) | 363.4 | 446.0 | 409.4 | 394.2 | 403.3 |

Seed std is 2-14 s for most controllers (PressLight up to 27 s on S1). DRL agents: one training
seed, 150 episodes on T2-T4; FRAP and DQN look under-trained and should get more episodes/seeds
before Paper A numbers are final.

## 4. Consequences for BI-L-INA
1. The fair reference for Paper A is the tuned set (Actuated, Max-Pressure, LQF-MWM, PressLight
   all within 1 %); the original INA sits 6-18 % behind it in SUMO.
2. The two structural weaknesses found here (concentration dominated by link weights; affinity
   sign in eq. 10) are exactly what the lower-level quality Q should fix: score networks by replay
   fidelity instead of trusting concentration.
3. The INA decision space should allow longer greens (Dmax 240 already helps), and the
   simulation-optimisation horizon should cover several cycles.
