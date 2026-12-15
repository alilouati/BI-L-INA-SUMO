# Paper A results: BI-L-INA in SUMO (run of 15-16 Dec 2026)

Data: `results/paperA/` (raw CSVs, `table_test_delay.tex`, `table_test_delay.md`, `table_design.md`,
`table_test_designs.md`, `stats_bilina_vs_baselines.csv`, `stats.json`, `f1_fidelity_check.json`,
figures `fig_mean_rank.png`, `fig_f1_vs_f2.png`, `fig_complexity_vs_quality.png`).
Design runs: `results/bilina/design_*.json|log`.

## Set-up (what the \fillme{} placeholders should say)
* SUMO 1.29, demand = veh/h per approach x 0.8, turning L/S/R 0.2/0.5/0.3, TS weights w1 = 1, w2 = 0,
  theta1 = 12 veh, theta2 = 200 (confirmed by Ali).
* Pool: N = 16 antibodies re-learned with the IS 2018 procedure (condensation + simulation-optimisation),
  sum(D) <= 240 s, sim-opt objective eq. (11) evaluated with the cycle repeated over 600 s and
  vehicles waiting to enter counted (a one-shot evaluation produced lopsided decisions, see CALIBRATION.md).
* Replay table: M = 215 saved pathogen states x (N + 1) responses, one cycle each.
* Link weights normalised to [0,1]; suppression = P_y * NB(y -> x) (loser suppressed; the draft's
  p_yx = P_x * NB(y -> x) grows when x wins, please align the equation).
* BI-L-INA: N_U = 20, G_U = 15 (draft: 30), lower 4 x 5, G_L = 20, g_s = 5, g_c = 5, T = 3 elites,
  S = 2 F2 seeds on T2-T4. 5 independent runs (draft: 30). About 30 min per run on 4 CPU cores
  (14k F1 evaluations, ~1,500 SUMO runs).
* Comparators: BI-RAND, BI-L-INA-noWS, BI-L-INA-F1, SL-EA (matched F1/F2 budget), 3 runs each.
  NESTED-GA, BLEAQ-type and MANUAL-1..11 were not run.
* Test: S1-S7 (S5 lane closure on A2 900-1500 s, S6 +30 % demand 600-1800 s, S7 failed A1
  shared-lane detector), 30 seeds (100-129). Primary metric: delay per generated vehicle, including
  time waiting to enter (the in-network delay rewards controllers that block entry).
* Baselines: 14 (fixed-time, Webster, Actuated, SOTL, Max-Pressure, Advanced-MP, LQF-MWM; DQN, PressLight,
  FRAP, MPLight with 5 training seeds each, 300 episodes, validation checkpoint; INA-paper, FULL-INA).

## Main results
1. Every design run of every bi-level variant returns K = 2, c = (1, 1).
2. RQ1: BI-L-INA has lower F than SL-EA (0.383 vs 0.412, Mann-Whitney p = 0.03, A12 = 1.0) and than
   BI-L-INA-F1 (0.420, p = 0.03). It is not better than BI-RAND (0.385, p = 1.0). noWS: 0.397 (p = 0.15).
3. RQ2: the best BI-L-INA network (2 antibodies, 2 links) beats FULL-INA (16 antibodies) by 8 % on mean delay
   (515.6 vs 562.9 s) and INA-paper by 8 %. It ties with FX(120) on mean rank (9.2) and is 7-11 % worse than
   Actuated, Max-Pressure, LQF-MWM, Advanced-MP and FX(240). Mean over the 5 runs: 545.5 s.
4. RQ3: F1 is anti-correlated with F2: Spearman rho = -0.27 over 467 networks evaluated in the runs, and
   -0.39 on an independent sample of 80 networks; a 600-s repeated-cycle replay does not fix it (-0.40).
   So the lower level is searching the wrong direction, which explains why BI-RAND equals BI-L-INA and why
   Q = F1 alone gives the worst networks.
5. RQ5 (unseen S5-S7): same ordering as S1-S4; nothing breaks under the detector failure (S7).
6. Size vs quality: the highest-Q network in all 5 runs is also K = 2, so the non-dominated front is a single
   point. Larger networks are worse in closed loop with this pool, not just more complex.
7. DRL baselines are weak under the over-saturated demand and the entry-delay metric (rank 10-14);
   Actuated is best (rank 2.0).

## What this means for the paper
* As it stands, the paper cannot claim BI-L-INA outperforms modern controllers. The defensible claims
  are RQ1 (bi-level > single-level at equal budget) and RQ2 vs FULL-INA / INA-paper.
* The replay fidelity is the weak link. Options: (a) learn a surrogate of F2 instead of F1,
  (b) score F1 on closed-loop rollouts of whole networks rather than per-state outcomes,
  (c) give the lower level more F2 budget (T and S up). Each needs new runs.
* The pool limits everything: the best single antibody is only ~4 % better than fixed time in closed loop.
