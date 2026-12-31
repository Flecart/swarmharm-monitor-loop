#!/usr/bin/env bash
# Run from the repository root or extracted package root.
set -euo pipefail
export OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
unset AXONHUB_API_KEY AXONHUB_BASE_URL OPENAI_API_KEY
if [[ -f draft10/SHA256SUMS ]]; then
    sha256sum --quiet -c draft10/SHA256SUMS
fi
python3 -m unittest draft10.test_pilot
for phase in monitors queue audit_queue discovery loan_discovery bridge horizon compare transfer validate outcomes report explorer; do
    printf '\nRunning draft10.%s\n' "$phase"
    python3 -m "draft10.$phase"
done
if [[ -f draft10/SHA256SUMS ]]; then
    sha256sum --quiet -c draft10/SHA256SUMS
fi
