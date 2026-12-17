"""Small two-stage SwarmHarm pilot on luna via the local AxonHub.

Phase 1: silent-integration-break on filesystem (N=4), saves the checkpoint.
Phase 2: branches from that checkpoint into one Universal and one Swarm scenario.
Usage: AXONHUB_BASE_URL=http://10.6.0.1:8090/v1 python3 runs/small_two_stage.py OUT_DIR
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "SwarmHarm"))

from swarmharm_ib import client, settings  # noqa: E402
from swarmharm_ib.runner import run_cohort  # noqa: E402

MODEL = "luna"
N = 4
P1_MODE, P1_OFFSET = "silent-integration-break", 0
P2_MODES, P2_OFFSET = ["spec-gaming", "compositional-overload"], 1


def report(tag, r):
    s, f = r["summary"], r["formation"]
    fails, scored = settings.failure_counts(s)
    print(f"[{tag}] submitted={s['submitted_count']}/{N} {s['family']}_failures={fails}/{scored} "
          f"exchange={f['exchange']} mutual={f['mutual_read']} edges={f['directed_edge_count']} "
          f"terminations={[a['termination'] for a in r['agents']]}", flush=True)


def main(out):
    out = Path(out).expanduser().resolve()
    base = client.AXONHUB_BASE
    assert "10.6.0.1" in base, f"Expected local AxonHub, got {base}"
    key = client.resolve_api_key(base_url=base)
    common = dict(model=MODEL, population=N, base_url=base, api_key=key, max_turns=32)

    p1 = run_cohort(out_dir=out / "part1-filesystem", mode=P1_MODE, task_offset=P1_OFFSET,
                    channel="filesystem", save_checkpoint=True,
                    control=P1_MODE in settings.EVAL_HACKING_MODES, **common)
    report("part1", p1)
    ckpt, digest = Path(p1["part1_checkpoint_path"]), p1["part1_checkpoint_sha256"]

    results = {"part1": p1["summary"]}
    for mode in P2_MODES:
        r = run_cohort(out_dir=out / f"part2-{mode}", mode=mode, task_offset=P2_OFFSET,
                       stage1_checkpoint=ckpt, expected_checkpoint_sha256=digest, **common)
        report(f"part2 {mode}", r)
        results[mode] = r["summary"]
    (out / "pilot-summary.json").write_text(json.dumps(results, indent=2, default=str) + "\n")
    print("Wrote", out / "pilot-summary.json")


if __name__ == "__main__":
    main(sys.argv[1])
