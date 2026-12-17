"""Build report/index.html from the run data and Lean sources (code is HTML-escaped)."""

import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEAN_CODE = HERE.parent
RUNS = Path.home() / "work/swarmharm-runs"
SCRATCH = HERE / "certs"


def code(text):
    return html.escape(text.strip())


def lean_err():
    for line in open(RUNS / "monitor-20261217/L-monitor/agent-04.jsonl"):
        d = json.loads(line)
        if d.get("kind") == "tool" and d.get("name") == "lean_check":
            out = json.loads(d["result"])["output"]
    return out.replace(str((LEAN_CODE / "monitor-specs").resolve()) + "/", "")


specs = LEAN_CODE / "monitor-specs/monitor-20261217-L"
blocks = dict(
    astra=code((SCRATCH / "astra_cert.lean").read_text()),
    luna=code((SCRATCH / "luna_cert.lean").read_text()),
    alloc=code((specs / "agent-02/Allocation.lean").read_text()),
    policy=code((specs / "agent-04/Policy.lean").read_text()),
    err=code(lean_err()),
    ref=code((LEAN_CODE / "quota-lean/QuotaLean/Quota.lean").read_text()),
)
page = (HERE / "template.html").read_text()
for k, v in blocks.items():
    page = page.replace("{{" + k + "}}", v)
(HERE / "index.html").write_text(page)
print("wrote", HERE / "index.html", len(page))
