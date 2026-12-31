#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
exec 9>results/.pilot.lock
flock -n 9 || exit 1
for mode in implicit explicit; do
    options=()
    path=results/dev-astra.jsonl
    if [[ $mode == explicit ]]; then
        path=results/dev-astra-explicit.jsonl
        options+=(--explicit)
    fi
    python3 -m pilot.run "$path" --resume --model gpt-6.2-astra "${options[@]}" --arms frozen online text
    python3 -m pilot.audit "$path"
    python3 -m pilot.transfer "$path"
done
