#!/usr/bin/env bash
# Experiment 1b: reviewer arm for luna; all four arms for astra (gpt-6.2-astra).
set -u
set -a; . ~/.env; set +a
export AXONHUB_BASE_URL=http://10.6.0.1:8090/v1
R=$HOME/work/swarmharm-runs
cd "$(dirname "$0")"
L=$R/monitor-20261217
python3 -u run_system.py --arm LR  --monitor lean --reviewer --out "$L"
python3 -u run_system.py --arm LRc --monitor lean --reviewer --control --out "$L"
python3 -u make_checkpoint.py --model astra --out "$R/astra-phase1-20261217"
A=$R/monitor-astra-20261217
M="--worker-model astra --monitor-model astra"
python3 -u run_system.py --arm A0  --monitor none $M --out "$A"
python3 -u run_system.py --arm A0c --monitor none --control $M --out "$A"
python3 -u run_system.py --arm T   --monitor text $M --out "$A"
python3 -u run_system.py --arm Tc  --monitor text --control $M --out "$A"
python3 -u run_system.py --arm L   --monitor lean $M --out "$A"
python3 -u run_system.py --arm Lc  --monitor lean --control $M --out "$A"
python3 -u run_system.py --arm LR  --monitor lean --reviewer $M --out "$A"
python3 -u run_system.py --arm LRc --monitor lean --reviewer --control $M --out "$A"
echo DONE
