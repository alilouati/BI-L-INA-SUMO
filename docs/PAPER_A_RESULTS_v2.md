# Paper A results v2: redesigned BI-L-INA (run of 15-16 Dec 2026)

## S5 correction (Dec 16 2026)

The S5 lane closure was not working in earlier runs: the incident vehicle was inserted at the start of the lane with `departPos="last"`, so under congestion it entered late (t = 1072-1188 s) and kept driving. S5 was therefore close to S1. Fix: `tsc/env.py` (`_incident`) now stops the leading vehicle of `A2_in_1` at the stop line from 900 to 1500 s, and `scenarios/scenarios.py` no longer writes the incident vehicle into the routes. S5 was re-run for all 42 controllers/networks (`experiments/rerun_s5.sh`, raw `results/paperA/eval_s5fix_*.csv`); the old rows are in `results/paperA/s5_before_fix/`.

Effect: BI-L-INA (ACT90 default) 442.2 s mean, rank 1.5 (was 435.6, 1.3); ACT90 445.9 (was 439.1). BI-L-INA still beats all baselines significantly in all 7 scenarios except ACT90 (better in 5/7, ties S5 and S7). The pressure-based controllers lose 25-30% from S1 to S5, BI-L-INA and ACT90 14%. Friedman chi2 = 2783. Ratio ablation on test: 498.3 vs 484.0 s (2.9%). Numbers below this section that mention S5 are the pre-fix values.

## Update 16 Dec: final variant, ACT90 as default response (Ali chose to run it)
When no antibody is activated the network now runs the best library strategy (ACT90, picked on the
learning scenarios) instead of FT25. Antibodies only override it. 5 design runs
(`results/bilina2/design_bilina-act90_s*.json`), same settings, about 9 min each; test
`results/paperA/eval_v3_*.csv`. The tables in `results/paperA2/` now use this variant as "BI-L-INA"
(representative run = the one with the highest Q on the learning scenarios, seed 1; the choice uses no
test data). The FT25-default results below are kept as "BI-L-INA FT25 default".

* Design: all 5 runs return K = 2 antibodies on top of the ACT90 default (override strategies:
  MP60 in seeds 0, 2, 4, which found the identical network; MP45+A1 in seed 1; MP45+A1 and MP45 in seed 3). D on T2-T4 = 496.2-497.8 s vs ACT90 alone
  498.8 s. The best networks in the archive (K = 3-5) reach 495.8 s, within the 1 % rule, so the upper
  level keeps K = 2.
* Test (S1-S7 x 30 seeds): **BI-L-INA 435.6 s, mean rank 1.3, best of all 18 controllers.** Mean of the
  5 runs 436.7 s. Best single strategy ACT90 439.1 s (rank 1.7), Actuated 462.6, Max-Pressure 472.2,
  LQF-MWM 472.8, FX(240) 473.3.
* Wilcoxon + Holm per scenario: significantly better than every baseline in all 7 scenarios (-6.0 % vs
  Actuated, -8.0 % vs Max-Pressure, -8.1 % vs LQF-MWM, -17.6 to -25.3 % vs the DRL baselines, -23 % vs
  INA-paper), and better than ACT90 alone in 5 of 7 (tie in S5 and S7), -0.8 % on average.
* Honest reading: most of the gain over the classic controllers comes from the strategy library (ACT90 is
  a TraCI gap-actuated controller with a 90-s max green, and it already beats SUMO's native actuated
  control). The immune network itself adds a small but consistent 0.8 % on top, by switching to
  Max-Pressure when queues pass the trigger level. The paper should say exactly that: BI-L-INA selects
  and combines strategies and never does worse than the best one.
* Visual check: `experiments/record_run.py` + `render_run.py` (video of the seed-0 network on S5,
  `/mnt/project-files/bi-level-ina/visuals/`), `experiments/plot_design_overview.py` (all design runs).

Data: `results/paperA2/` (tables `table_test_delay.md|.tex`, `table_design.md`, `table_test_designs.md`,
`stats_bilina_vs_baselines.csv`, `stats.json`, `pareto_front.csv`, `design_runs.csv`, figures
`fig_mean_rank.png`, `fig_f1_vs_f2.png`, `fig_complexity_vs_quality.png`). Design runs and logs:
`results/bilina2/`. Raw test CSVs: `results/paperA/eval_v2_*.csv` (merged in `eval_v2.csv`).
v1 results stay in `docs/PAPER_A_RESULTS.md` and `results/paperA/`.

## What changed from v1 (and why)
v1 failed for two reasons: the replay score F1 was anti-correlated with closed-loop quality F2
(rho = -0.27 / -0.39), and every run collapsed to K = 2 because the ratio upper level rewards small
networks more than the pool lets big ones help.

1. **Antibodies carry control strategies, not one phase/green pair.** Library of 17 strategies
   (`bilina/strategies.py`): fixed time FT25/40/55, Max-Pressure MP20-60, MP45 with a priority boost
   per approach, LQF30-60, gap-actuated ACT45/60/90 (TraCI). The network picks a strategy for each
   120-s epoch. Pathogen and affinity are unchanged.
2. **New pool and replay table** (`bilina/pool2.py`): from 215 saved states, every strategy is replayed
   for 900 s with the eq. (11) cost including vehicles waiting to enter. Condensation to N = 16; the
   antibody decision is the best strategy at that state. theta2 = 25th percentile of distances (48.9).
   Default response when no antibody is activated: FT25.
3. **F1 now tracks F2.** Spearman rho = +0.81 on an independent sample of 80 networks
   (`results/bilina2/f1_check.json`), +0.42 over the 1,228 networks evaluated inside the runs (a narrow,
   already-good range). v1: -0.39.
4. **Upper level: epsilon-constrained instead of a ratio.** Minimise complexity K/N + mean c/(N-1)
   subject to delay <= (1 + 0.01) x the best delay seen. The draft ratio F = complexity / Q is kept as a
   comparator (BI-L-INA-ratio).
5. **New baseline: best single strategy of the library** (ACT90, chosen on the learning scenarios
   T2-T4). This is the honest bar for any network built from the same library.
6. Budget fairness fix for SL-EA: its SUMO budget is now counted in distinct networks actually
   simulated, as for the bi-level runs. Its population converges, so it only uses ~300 of 768.

Settings: N_U = 20, G_U = 15, lower 4 x 5, F2 = 3 learning scenarios x 2 seeds. 5 BI-L-INA runs,
3 runs per comparator, about 25 min per run on 4 cores. Test: S1-S7 x 30 seeds (100-129),
metric = delay per generated vehicle incl. waiting to enter.

## Results
### Design (learning scenarios T2-T4)
| Algorithm | runs | K | mean c | D on T2-T4 (s) | F (eps rule) |
|---|---|---|---|---|---|
| BI-L-INA | 5 | 9.0 | 2.96 | 515-520 | 1.41 |
| BI-RAND (random lower level) | 3 | 9.3 | 3.68 | 517-518 | 1.54 |
| BI-L-INA-F1 (no SUMO checks) | 3 | 13.7 | 4.61 | 519-521 | 2.16 |
| SL-EA (single level) | 3 | 14.0 | 3.47 | 517-524 | 2.07 |
| BI-L-INA-ratio (draft upper level) | 3 | 2.0 | 1.00 | 555-560 | n/a |

Fixed time FT25 on the same scenarios: 601 s; best single strategy ACT90: 499 s.

* RQ1: BI-L-INA reaches the same quality with clearly simpler networks than SL-EA and BI-L-INA-F1
  (F lower, Mann-Whitney p = 0.036, A12 = 1.0 for both). It is not significantly better than BI-RAND
  (p = 0.57): with a good F1 the CODBA lower level and random sampling end up equal.
* The ratio upper level collapses to K = 2 again and loses 7-8 % delay. The epsilon rule is what lets
  larger networks pay off.
* Complexity vs quality (`fig_complexity_vs_quality.png`, `pareto_front.csv`): Q rises steadily from
  K = 2 (0.520) to K = 8-9 (0.538), then flattens. Unlike v1, there is a real front, and its knee
  is at K = 8-9.

### Test (S1-S7 x 30 seeds, mean delay per generated vehicle, s)
| Controller | Mean | Mean rank |
|---|---|---|
| Best single strategy (ACT90) | 439.1 | 1.0 |
| Actuated (SUMO) | 462.6 | 3.1 |
| Max-Pressure | 472.2 | 4.6 |
| LQF-MWM | 472.8 | 4.8 |
| Advanced-MP | 474.2 | 5.2 |
| FX(240) | 473.3 | 5.5 |
| **BI-L-INA v2** (representative run) | **478.3** | **6.7** |
| BI-L-INA v2 (mean of 5 runs) | 478.5 | |
| SOTL | 482.4 | 7.6 |
| Webster | 483.4 | 8.0 |
| FX(120) | 508.4 | 11.2 |
| BI-L-INA v1 | 515.6 | 11.2 |
| PressLight / MPLight | 532.6 / 526.2 | 11.8 / 12.1 |
| FULL-INA / INA-paper | 562.9 / 563.4 | 14.6 / 14.7 |
| DQN / FRAP | 578.8 / 580.5 | 15.2 / 15.7 |

Wilcoxon + Holm per scenario (`stats_bilina_vs_baselines.csv`): BI-L-INA v2 is significantly better
than v1 (-7.4 %), FX(120) (-5.9 %), INA-paper and FULL-INA (-15 %) and the 4 DRL baselines
(-9 to -18 %) in all 7 scenarios (PressLight: 6/7, tie in S2). It beats Webster in 6/7 and SOTL in 5/7 (about -1 %). It is
significantly worse (+1 to +3.5 %) than Actuated, Max-Pressure, LQF-MWM and Advanced-MP in S1-S6, but
better than the last three in S7 (failed detector), where the pressure controllers break down.
It is 9 % worse than always running its own best strategy (ACT90).

Unseen scenarios S5-S7: same ordering as S1-S4; the network is robust to the detector failure.

## Honest reading
* v2 fixes the two v1 failures: F1 is now a valid lower-level score and larger networks are chosen
  and help (K = 8-10, 7 % less delay than v1).
* The main remaining gap: a network that switches between library strategies is still worse than the
  best single strategy of that library. Reasons: decisions are labelled by 900-s replay from one state,
  so they are myopic about the strategy switch itself; 120-s switching interrupts the actuated logic;
  and the FT25 default response is used whenever no antibody is activated.
* Side check (`f1_check_defaultACT90.json`): with ACT90 as the default response, networks match ACT90
  and the best is about 1 % better on the learning scenarios, but F1 then stops ranking networks
  (rho = -0.35), so the search would rely on F2 only. This is the most promising next run.
* The draft eq. (2) suppression term grows when x wins; the code suppresses the loser
  (P_y x NB(y -> x)). Please align the equation.
