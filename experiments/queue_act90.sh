#!/bin/sh
# Resumable: BI-L-INA with ACT90 as default response (5 design runs), then S1-S7 x 30 test evaluation.
cd "$(dirname "$0")/.."
for seed in 0 1 2 3 4; do
  [ -f results/bilina2/design_bilina-act90_s${seed}.json ] || \
    python3 experiments/run_design2.py bilina --default ACT90 --seed $seed --procs 4 > /tmp/d2_act90_${seed}.out 2>&1
done
for f in results/bilina2/design_bilina-act90_s*.json; do
  n=$(basename $f .json | sed 's/^design_//')
  [ -f results/paperA/eval_v3_${n}.csv ] || \
    python3 experiments/eval_paperA.py --baselines "" --nets2 "$f" --tag v3_${n} --procs 4 > /tmp/ev3_${n}.out 2>&1
done
echo ACTDONE
