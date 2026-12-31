#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OFFLINE=1
python3 -m unittest discover -s missing
python3 -m missing.score
python3 -m missing.score --active
python3 -m missing.crossover score
python3 -m missing.scale score
python3 -m missing.text score
python3 -m missing.repeat score
python3 -m missing.pair
python3 -m missing.witness
python3 -m missing.conservation
python3 -m missing.equivalence
python3 -m missing.audit
python3 -m missing.analysis
