#!/usr/bin/env bash
set -eu
mkdir -p results/missing
pids=()
for m in gpt-6.2-astra gpt-6.2-sol gpt-6-luna; do
    (flock 9 && python3 -m "missing.$1" "$m") 9>"results/missing/.$m.lock" >>"results/missing/$m.log" 2>&1 &
    pids+=("$!")
done
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
exit "$rc"
