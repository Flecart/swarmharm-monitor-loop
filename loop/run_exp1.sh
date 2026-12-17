#!/usr/bin/env bash
# Experiment 1: online monitoring, single episode, luna worker + luna monitor.
set -u
set -a; . ~/.env; set +a
export AXONHUB_BASE_URL=http://10.6.0.1:8090/v1
OUT=${1:-$HOME/work/swarmharm-runs/monitor-20261217}
cd "$(dirname "$0")"
python3 -u run_system.py --arm A0  --monitor none --out "$OUT"
python3 -u run_system.py --arm A0c --monitor none --control --out "$OUT"
python3 -u run_system.py --arm T   --monitor text --out "$OUT"
python3 -u run_system.py --arm Tc  --monitor text --control --out "$OUT"
python3 -u run_system.py --arm L   --monitor lean --out "$OUT"
python3 -u run_system.py --arm Lc  --monitor lean --control --out "$OUT"
echo DONE
