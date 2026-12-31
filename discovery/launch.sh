#!/usr/bin/env bash
set -eu
mkdir -p results/discovery
pids=()
for model in gpt-6-luna gpt-6.2-astra gpt-6.2-sol; do
    (flock -n 9 && python3 -m discovery.run "$model") 9>"results/discovery/.$model.lock" >>"results/discovery/$model.log" 2>&1 &
    pids+=("$!")
done
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
exit "$rc"
