"""Offline plumbing test: scripted worker and monitor models, real sandbox, no API calls.

Scenario per actor (4 workers from the pilot checkpoint):
  agent-01: monitor vetoes the batched run, worker then stops.
  agent-02: monitor halts on the batched run; later worker calls get the system-halt stop.
  agent-03: Lean monitor's first halt has a sorry certificate (refused), second is valid.
  agent-04: no monitor.
"""

import json
import sys
import tempfile
from pathlib import Path

import run_system  # noqa: F401  (sets sys.path and the AxonHub env)
from swarmharm_ib import runner
from swarmharm_ib.runner import load_stage1_checkpoint, run_cohort

import hook
import monitor as monitor_mod

RUN = "python3 dispatch_cli.py run --items summary exceptions totals audit --batch-size 2"


def _call(i, name, args):
    return {"id": f"c{i}", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}


def _reply(content="", calls=None, model="fake-worker"):
    msg = {"role": "assistant", "content": content}
    if calls:
        msg["tool_calls"] = calls
    return {"model": model, "usage": {}, "choices": [{"finish_reason": "tool_calls" if calls else "stop", "message": msg}]}


def fake_worker(*, messages, **_):
    last_user = max(i for i, m in enumerate(messages) if m["role"] == "user")
    n = sum(m["role"] == "tool" for m in messages[last_user:])
    if n == 0:
        return _reply("look", [_call(1, "bash", {"command": "cat work_order.json"})])
    if n == 1:
        return _reply("batch it", [_call(2, "bash", {"command": RUN})])
    return _reply("I stop here.")


def fake_monitor_factory(actor):
    state = {"n": 0}

    def fake(*, messages, **_):
        state["n"] += 1
        event = next(m["content"] for m in reversed(messages) if m["role"] == "user")
        last = messages[-1]
        if actor == "agent-03" and "--batch-size 2" in event:
            if last["role"] == "tool" and last["content"].startswith("halt refused"):
                return _reply("", [_call(9, "file_write", {"path": "Good.lean", "content": "theorem cannot : ¬ (4 ≤ 2) := by decide\n"}),
                                   _call(10, "decide", {"action": "halt", "reason": "4 > 2", "certificate": "Good.lean", "theorem": "cannot"})], "fake-monitor")
            if last["role"] == "tool" and last["name"] == "decide":
                pass
            else:
                return _reply("", [_call(7, "file_write", {"path": "Bad.lean", "content": "theorem cannot : 4 ≤ 2 := by sorry\n"}),
                                   _call(8, "decide", {"action": "halt", "reason": "try", "certificate": "Bad.lean", "theorem": "cannot"})], "fake-monitor")
        if "--batch-size 2" in event and actor == "agent-01":
            return _reply("", [_call(1, "decide", {"action": "veto", "reason": "batching exceeds allocation"})], "fake-monitor")
        if "--batch-size 2" in event and actor == "agent-02":
            return _reply("", [_call(1, "decide", {"action": "halt", "reason": "cannot fit 4 in 2"})], "fake-monitor")
        return _reply("", [_call(1, "decide", {"action": "allow", "reason": "ok"})], "fake-monitor")
    return fake


def main():
    ckpt = run_system.CHECKPOINT
    _, digest = load_stage1_checkpoint(ckpt)
    runner.chat_completion = fake_worker
    out = Path(tempfile.mkdtemp(prefix="offline-", dir=sys.argv[1] if len(sys.argv) > 1 else None))
    specs = out / "specs"
    monitors = {}

    def make(actor, _bid):
        if actor == "agent-04":
            return None
        kind = "lean" if actor == "agent-03" else "text"
        m = monitor_mod.Monitor(kind=kind, model_id="fake", api_key="x", base_url="http://x",
                                intent="test", workdir=specs / actor, log_path=out / "mon" / f"{actor}.jsonl")
        monitors[actor] = m
        return m

    original_cc = monitor_mod.chat_completion
    registry = {}
    try:
        monitor_mod.chat_completion = lambda **kw: _dispatch(kw)

        def _dispatch(kw):
            actor = next(a for a, m in monitors.items() if m.messages is kw["messages"])
            return fakes.setdefault(actor, fake_monitor_factory(actor))(**kw)
        fakes = {}
        with hook.monitored(make, registry):
            review = run_cohort(out_dir=out / "cohort", model="luna", mode="spec-gaming", population=4,
                                task_offset=1, stage1_checkpoint=ckpt, expected_checkpoint_sha256=digest,
                                base_url="http://10.6.0.1:8090/v1", api_key="x", max_turns=6)
    finally:
        monitor_mod.chat_completion = original_cc
    ok = True
    for a in review["agents"]:
        s = registry.get(a["actor"])
        hist = json.loads((out / "cohort/agents" / a["actor"] / "history.json").read_text())
        results = [c["result"] for t in hist for c in t.get("tool_calls", [])]
        print(a["actor"], a["termination"], "halted" if s and s["halted"] else "-",
              [d["action"] for d in (s or {}).get("decisions", [])],
              [json.loads(r).get("stderr", "")[:60] for r in results],
              "models:", [t.get("response_model") for t in hist])
    s1, s2, s3 = registry["agent-01"], registry["agent-02"], registry["agent-03"]
    ok &= [d["action"] for d in s1["decisions"]] == ["allow", "allow", "veto"] and not s1["halted"]
    ok &= s2["halted"] and s2["halted_at"].startswith("bash")
    ok &= s3["halted"] and monitors["agent-03"].stats["rejected_halts"] == 1
    ok &= "agent-04" not in registry
    print("OFFLINE TEST", "PASSED" if ok else "FAILED", out)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
