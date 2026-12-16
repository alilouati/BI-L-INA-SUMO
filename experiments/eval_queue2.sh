#!/bin/sh
# Resumable test evaluation of all v2 design networks, one CSV per network, then merged into eval_v2.csv.
cd "$(dirname "$0")/.."
for algo in bilina slea birand bif1 bilina-ratio; do for f in results/bilina2/design_${algo}_s*.json; do
  n=$(basename $f .json | sed 's/^design_//')
  [ -f results/paperA/eval_v2_${n}.csv ] && continue
  python3 experiments/eval_paperA.py --baselines "" --nets2 "$f" --tag v2_${n} --procs 4 > /tmp/ev2_${n}.out 2>&1
done; done
python3 -c "
import glob, pandas as pd
fs = sorted(glob.glob('results/paperA/eval_v2_*.csv'))
pd.concat([pd.read_csv(f) for f in fs]).to_csv('results/paperA/eval_v2.csv', index=False); print(len(fs), 'files')"
echo EVALDONE
