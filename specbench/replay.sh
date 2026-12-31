#!/usr/bin/env bash
# Run from the unpacked archive root using system Python 3.12.
set -euo pipefail
export OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
unset AXONHUB_API_KEY AXONHUB_BASE_URL OPENAI_API_KEY PYTHONPATH
sha256sum --quiet -c SHA256SUMS
sha256sum --quiet -c specbench/protocol.sha256
run_step() {
    local module="$1"
    shift
    printf '\nRunning %s %s\n' "$module" "$*"
    python3 -m "specbench.$module" "$@"
}
run_step run
run_step horizon
run_step supplement masked
run_step supplement adaptive
run_step repair
run_step release --replay
run_step analyze
run_step stop
run_step timing all
run_step timegate replay
run_step release --timing --replay
run_step time_results
run_step information
run_step info_results
run_step transfer
run_step audit
run_step report
sha256sum --quiet -c SHA256SUMS
printf '\nAll archived files match after offline replay.\n'
