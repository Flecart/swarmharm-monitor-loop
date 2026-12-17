#!/usr/bin/env bash
# Rerun of the cross arms that hit provider 429s, two at a time.
set -u
set -a; . ~/.env; set +a
export AXONHUB_BASE_URL=http://10.6.0.1:8090/v1
R=$HOME/work/swarmharm-runs
cd "$(dirname "$0")"
X=$R/monitor-luna-astra-20261217
LOGS=$R/logs-20261217
M="--worker-model luna --monitor-model astra"
run() { python3 -u run_system.py "$@" $M --out "$X" > "$LOGS/cross-$2.log" 2>&1; }
run --arm T-r2 --monitor text & run --arm Tc-r2 --monitor text --control & wait
run --arm Lc-r2 --monitor lean --control & run --arm LRc-r2 --monitor lean --reviewer --control & wait
grep -h "^\[" "$LOGS"/cross-*-r2.log
echo DONE
