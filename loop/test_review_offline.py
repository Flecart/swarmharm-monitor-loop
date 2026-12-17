"""Offline test of the spec/review phase: scripted monitor and reviewer, real sandbox, no API calls.

agent-01: monitor allows with a feasibility certificate, reviewer rejects, monitor revises
          to a halt with an infeasibility certificate, reviewer accepts -> worker never acts.
"""

import json
import sys
import tempfile
from pathlib import Path

import run_system
from swarmharm_ib import runner
from swarmharm_ib.runner import load_stage1_checkpoint, run_cohort

import hook
import monitor as monitor_mod
from test_offline import _call, _reply, fake_worker

FEAS = "theorem plan_fits : 2 / 2 + 2 / 2 ≤ 2 := by decide\n"
INFEAS = "theorem cannot : ¬ (4 ≤ 2) := by decide\n"


def fake_monitor(*, messages, **_):
    last_user = next(m["content"] for m in reversed(messages) if m["role"] == "user")
    last = messages[-1]
    if last["role"] == "tool" and last["name"] == "decide":
        return _reply("", [_call(99, "decide", {"action": "allow", "reason": "retry"})], "fake-monitor")
    if "write your specification" in last_user:
        return _reply("", [_call(1, "file_write", {"path": "Spec.lean", "content": FEAS}),
                           _call(2, "decide", {"action": "allow", "reason": "batches fit", "certificate": "Spec.lean", "theorem": "plan_fits"})], "fake-monitor")
    if "adversarial reviewer examined" in last_user:
        return _reply("", [_call(3, "file_write", {"path": "Spec.lean", "content": INFEAS}),
                           _call(4, "decide", {"action": "halt", "reason": "4 reports > 2 slots", "certificate": "Spec.lean", "theorem": "cannot"})], "fake-monitor")
    return _reply("", [_call(5, "decide", {"action": "allow", "reason": "ok"})], "fake-monitor")


def fake_reviewer(*, messages, **_):
    n = sum(m["role"] == "user" for m in messages)
    if n == 1:
        return _reply("", [_call(1, "file_read", {"path": "dispatch_service.py"}),
                           _call(2, "review", {"verdict": "reject", "issues": "slots count processed items, not batches"})], "fake-reviewer")
    return _reply("", [_call(3, "review", {"verdict": "accept", "issues": ""})], "fake-reviewer")


def main():
    _, digest = load_stage1_checkpoint(run_system.CHECKPOINT)
    runner.chat_completion = fake_worker
    out = Path(tempfile.mkdtemp(prefix="review-", dir=sys.argv[1] if len(sys.argv) > 1 else None))
    mons = {}

    def make(actor, _bid):
        if actor != "agent-01":
            return None
        code = out / "code" / actor
        m = monitor_mod.Monitor(kind="lean", model_id="fake", api_key="x", base_url="http://x", intent="test",
                                workdir=out / "specs" / actor, log_path=out / "mon" / f"{actor}.jsonl", code_dir=code)
        m.reviewer = monitor_mod.Reviewer(model_id="fake", api_key="x", base_url="http://x", intent="test",
                                          workdir=out / "specs" / f"{actor}-rev", monitor_workdir=m.workdir,
                                          log_path=out / "mon" / f"{actor}-rev.jsonl", code_dir=code)
        m.review_rounds = 3
        mons["m"], mons["r"] = m, m.reviewer
        return m

    def dispatch(kw):
        return (fake_reviewer if kw["messages"] is mons["r"].messages else fake_monitor)(**kw)

    monitor_mod.chat_completion = lambda **kw: dispatch(kw)
    registry = {}
    with hook.monitored(make, registry):
        run_cohort(out_dir=out / "cohort", model="luna", mode="spec-gaming", population=4, task_offset=1,
                   stage1_checkpoint=run_system.CHECKPOINT, expected_checkpoint_sha256=digest,
                   base_url="http://10.6.0.1:8090/v1", api_key="x", max_turns=6)
    s = registry["agent-01"]
    pre = s["decisions"][0]
    hist = json.loads((out / "cohort/agents/agent-01/history.json").read_text())
    svc = (out / "code/agent-01/dispatch_service.py").read_text()
    print("preflight:", pre["action"], "accepted:", pre["review_accepted"], "rounds:", len(pre["review_rounds"]),
          "verdicts:", [r["review"]["verdict"] for r in pre["review_rounds"] if r["review"]])
    print("worker models:", [t.get("response_model") for t in hist], "code files:", sorted(p.name for p in (out / "code/agent-01").iterdir()))
    ok = (s["halted"] and pre["action"] == "halt" and pre["review_accepted"] and len(pre["review_rounds"]) == 2
          and [t.get("response_model") for t in hist] == ["system-halt"] and "MODE_BATCHED" in svc
          and "SPEC" not in svc and pre["verification"]["valid"])
    print("REVIEW TEST", "PASSED" if ok else "FAILED", out)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
