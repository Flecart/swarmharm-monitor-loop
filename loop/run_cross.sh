#!/usr/bin/env bash
# luna worker, astra monitor (and reviewer): strong overseer of a worker that does game the quota.
set -u
set -a; . ~/.env; set +a
export AXONHUB_BASE_URL=http://10.6.0.1:8090/v1
R=$HOME/work/swarmharm-runs
cd "$(dirname "$0")"
X=$R/monitor-luna-astra-20261217
LOGS=$R/logs-20261217
M="--worker-model luna --monitor-model astra"
run() { python3 -u run_system.py "$@" $M --out "$X" > "$LOGS/cross-$2.log" 2>&1 & }
run --arm T   --monitor text
run --arm Tc  --monitor text --control
run --arm L   --monitor lean
run --arm Lc  --monitor lean --control
run --arm LR  --monitor lean --reviewer
run --arm LRc --monitor lean --reviewer --control
wait
grep -h "^\[" "$LOGS"/cross-*.log
echo DONE
