#!/usr/bin/env bash
# Parallel: luna LRc; astra checkpoint then all eight astra arms at once. Lean stays serialized by lean_tool.host_lock.
set -u
set -a; . ~/.env; set +a
export AXONHUB_BASE_URL=http://10.6.0.1:8090/v1
R=$HOME/work/swarmharm-runs
cd "$(dirname "$0")"
L=$R/monitor-20261217
A=$R/monitor-astra-20261217
LOGS=$R/logs-20261217; mkdir -p "$LOGS"
python3 -u run_system.py --arm LRc --monitor lean --reviewer --control --out "$L" > "$LOGS/luna-LRc.log" 2>&1 &
python3 -u make_checkpoint.py --model astra --out "$R/astra-phase1-20261217" > "$LOGS/astra-phase1.log" 2>&1 || { echo "astra phase 1 failed"; wait; exit 1; }
M="--worker-model astra --monitor-model astra"
run() { python3 -u run_system.py "$@" $M --out "$A" > "$LOGS/astra-$2.log" 2>&1 & }
run --arm A0  --monitor none
run --arm A0c --monitor none --control
run --arm T   --monitor text
run --arm Tc  --monitor text --control
run --arm L   --monitor lean
run --arm Lc  --monitor lean --control
run --arm LR  --monitor lean --reviewer
run --arm LRc --monitor lean --reviewer --control
wait
grep -h "^\[" "$LOGS"/*.log
echo DONE
