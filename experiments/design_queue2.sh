#!/bin/sh
# Resumable v2 design queue: skips runs whose result json already exists.
cd "$(dirname "$0")/.."
while read algo seed; do
  [ -f results/bilina2/design_${algo}_s${seed}.json ] && continue
  python3 experiments/run_design2.py $algo --seed $seed --procs 4 > /tmp/d2_${algo}_${seed}.out 2>&1
done <<LIST
bilina 0
bilina 1
bilina 2
bilina 3
bilina 4
birand 0
birand 1
birand 2
bif1 0
bif1 1
bif1 2
bilina-ratio 0
bilina-ratio 1
bilina-ratio 2
slea 0
slea 1
slea 2
LIST
echo ALLDONE > /tmp/dq2_done
