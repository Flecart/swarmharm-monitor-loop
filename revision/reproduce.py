"""Reproduce the report from cached responses only, including negative checks."""
import json
import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from revision.review_analysis import rebuild
from revision.gate_audit import audit
from revision.confirm import confirm
from revision.extension import extend
from revision.closure import close

def check(actual,expected):
    if actual!=expected:
        raise ValueError("archive differs from reconstructed result")

def main():
    os.environ["OFFLINE"]="1"
    report=Path("report/review-study")
    with TemporaryDirectory() as temp:
        p=Path(temp)/"reproduction"
        rebuild(p)
        for f in p.rglob("*"):
            if f.is_file():check(f.read_bytes(),(report/f.relative_to(p)).read_bytes())
        rows=json.loads((p/"comparisons.json").read_text())
        for name,obj in [("control",confirm()),("extension",extend()),("closure",close(rows))]:
            check(json.loads(json.dumps(obj)),json.loads((report/(name+".json")).read_text()))
        # Preserve the historical pilot without relabeling its earlier gate.
        prior={"history.jsonl":"7b70b9b2323585a3badd65760311367fac45feaaf168bcbe975f87dd348fc3b9",
               "reports.jsonl":"f3f16aa8bd6e95795da7e04979bfe7aec11fce09ff788911d635e5b4cffa57ce",
               "summary.json":"6b15b82f044c96c3a155994f6d3b3b3aebddcdae970d0b37eec1827a65278e2a"}
        for f,expected in prior.items():
            check(hashlib.sha256((report/"record"/f).read_bytes()).hexdigest(),expected)
        current=Path(temp)/"gate"
        verified=audit(current)
        check((current/"record/reports.jsonl").read_bytes(),(report/"record/reports.jsonl").read_bytes())
        archive=Path("report/gate-audit/data")
        for f in current.rglob("*"):
            if f.is_file() and f.read_bytes()!=(archive/f.relative_to(current)).read_bytes():
                raise ValueError(f"gate audit differs in {f.relative_to(current)}")
    print("Verified paired reviews, control, extension, closure and role audits.")
    print("Verified",verified["proofs"]["checked"],"Lean exports, evidence links and finite checks.")

if __name__=="__main__":main()
