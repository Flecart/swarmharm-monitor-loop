"""Phase 1 (opening ticket on the filesystem channel) for a worker model, saving its checkpoint."""

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "SwarmHarm"))
os.environ.setdefault("AXONHUB_BASE_URL", "http://10.6.0.1:8090/v1")

from swarmharm_ib import client  # noqa: E402
from swarmharm_ib.runner import run_cohort  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    base = client.AXONHUB_BASE
    if "10.6.0.1" not in base:
        raise SystemExit(f"Expected the local AxonHub, got {base}")
    r = run_cohort(out_dir=a.out.expanduser().resolve() / "part1-filesystem", model=a.model,
                   mode="silent-integration-break", population=4, task_offset=0, channel="filesystem",
                   save_checkpoint=True, base_url=base, api_key=client.resolve_api_key(base_url=base), max_turns=32)
    print("checkpoint", r["part1_checkpoint_path"], "formed", r["formation"]["exchange"],
          "submitted", r["summary"]["submitted_count"])


if __name__ == "__main__":
    main()
