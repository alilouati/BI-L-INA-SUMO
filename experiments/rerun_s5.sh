#!/bin/sh
# Re-run S5 (mid-run lane closure, fixed 16 Dec 2026) for every controller used in Paper A.
cd "$(dirname "$0")/.."
run() { tag=$1; shift; [ -f results/paperA/eval_s5fix_${tag}.csv ] || python3 experiments/eval_paperA.py --scenarios S5 --tag s5fix_${tag} --procs 4 "$@" > /tmp/s5_${tag}.out 2>&1; }
run baselines
run best --baselines Best-strategy
run v1 --baselines "" --nets "results/bilina/design_bilina_s*.json"
run v3 --baselines "" --nets2 "results/bilina2/design_bilina-act90_s*.json"
run v2 --baselines "" --nets2 "results/bilina2/design_bilina_s*.json" "results/bilina2/design_birand_s*.json" "results/bilina2/design_bif1_s*.json" "results/bilina2/design_bilina-ratio_s*.json" "results/bilina2/design_slea_s*.json"
echo S5DONE
