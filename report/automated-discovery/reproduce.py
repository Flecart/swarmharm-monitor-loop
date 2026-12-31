#!/usr/bin/env python3
"""Offline verification and optional fresh Lean and figure builds. No model calls."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile


HERE=Path(__file__).resolve().parent
S=HERE/"analysis"
D=HERE/"data"
PY=sys.executable
ARCHIVES={
    "queue-study.zip":"8fc67e71c9e036b2418cb70f09a65b076926e69d3427a47aa1b68f5688d9db89",
    "monitor-study.zip":"d0e283867b65b890ef02bab323a9a77c3c498938b7f8f5af835d8521a5915928",
    "followup-study.zip":"1efa1821100beb4478a5606463179d55433ca27c6404ef48e952964a22a5e8fb",
    "paper-source.zip":"69ea69c155dd4189438f55ca80b4735f440ee2c6827b798472cfc0dd1c88df5d"}
ENV={k:v for k,v in os.environ.items() if not k.endswith(("_API_KEY","_TOKEN","_SECRET"))
     and k not in ("AXONHUB_BASE_URL","PYTHONPATH","PYTHONOPTIMIZE")}
ENV.update(PYTHONDONTWRITEBYTECODE="1",OFFLINE="1")


def run(argv,cwd=None,env=None,collect=False):
    return subprocess.run([str(x) for x in argv],cwd=cwd or HERE,env=env or ENV,
                          stdout=subprocess.PIPE if collect else None,check=True).stdout


def identical(actual,expected):
    if actual.read_bytes()!=expected.read_bytes():
        raise ValueError(f"Reproduction differs from {expected}")


def verify_json(path,raw):
    if json.loads(raw)!=json.loads(path.read_bytes()):
        raise ValueError(f"Reproduction differs from {path}")


def extract(name,dest):
    archive=HERE/name
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=ARCHIVES[name]:
        raise ValueError("Unrecognized study archive "+name)
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:raise ValueError("Corrupt archive "+name)
        z.extractall(dest)


def stage(name):
    print("\n"+name,flush=True)


def checks(tmp,queue,monitor,pilot,paper,search):
    stage("Check the paper, its table values and study manifests")
    run([PY,"-IB",S/"markup.py",paper])
    for p in paper.rglob("*"):
        if p.is_file():identical(p,HERE/"paper"/p.relative_to(paper))
    identical(paper/"spec-evidence.md",HERE/"results-review.md")
    for path in (queue,monitor):
        run(["sha256sum","--quiet","-c","SHA256SUMS"],cwd=path)
    run(["sha256sum","--quiet","-c","draft10/SHA256SUMS"],cwd=pilot)
    def check(script,dest,*args):
        verify_json(D/dest,run([PY,"-IB",S/script,*args],collect=True))
        print("Matched",dest,flush=True)
    check("retention.py","retention.json",pilot)
    check("tables.py","tables.json",monitor,paper)
    check("timing_example.py","timing-example.json",monitor)
    stage("Compare the single-call intervention and every suffix after both users succeed")
    check("paired_plans.py","paired-plans.json",pilot)
    check("after_success.py","after-success.json",pilot)
    check("one_call.py","one-call.json",pilot)
    check("one_call.py","one-call-detail.json",pilot,"--details")
    run([PY,"-IB",S/"check-appendix.py"])
    check("hidden.py","hidden.json")
    stage("Check the reviewer controls and state partition")
    check("reuse.py","reuse.json",queue)
    output=tmp/"refusal-examples.json"
    run([PY,"-IB",S/"refusal_examples.py",queue,output])
    identical(output,D/output.name)
    check("forecast.py","forecasts.json",queue,output)
    computed=json.loads(run([PY,"-IB",S/"observable.py",queue],collect=True))
    saved=json.loads((D/"observable.json").read_bytes())
    assert computed=={k:v for k,v in saved.items() if k not in ("axioms","source")}
    mutation=tmp/"mutation"
    mutation.mkdir()
    shutil.copyfile(S/"mutation"/"PROTOCOL.md",mutation/"PROTOCOL.md")
    for module in (S/"mutation").glob("*.py"):
        shutil.copyfile(module,mutation/module.name)
    for module,extra in (("generate",[]),("score",[]),("verify",["--archive",queue])):
        run([PY,"-IB",mutation/(module+".py"),*extra],collect=True)
    for name in ("mutations","audit","scores","tests"):
        identical(mutation/(name+".json"),S/"mutation"/(name+".json"))
    print("Matched state partition, candidate tests, counts and forecasts",flush=True)
    stage("Recompute forced answers and independently evaluate the opposing rules")
    check("obligations.py","obligations.json",monitor)
    check("grammar.py","grammar.json",monitor)
    check("grammar.py","grammar-details.json",monitor,"--details")
    check("verify_grammar.py","verified.json",monitor,D/"grammar-details.json")
    stage("Reconstruct the search, local sensitivity checks and fixed families")
    check("next_proposal.py","next_proposal.json",monitor)
    if search:
        stage("Check all eligible reversals with two independent C++20 searches")
        check("unions.py","unions.json",monitor,D)
        check("third.py","third.json",monitor,D/"unions.json")
    run([PY,"-IB",S/"counterfactual.py",monitor,D/"counterfactual.json"],collect=True)
    run([PY,"-IB",S/"receipts.py",queue,monitor])
    stage("Compare the notebook, Markdown preview, four CSV files and Claude prompt")
    run([PY,"-IB",S/"exports.py",tmp])
    run([PY,"-IB",S/"build_explorer.py",tmp/"explore.html"])
    for name in ("results.md","versions.csv","changes.csv","two-user.csv","continuation.csv","explore.html"):
        identical(tmp/name,HERE/name)


def plots(tmp,paper,fonts):
    stage("Regenerate four vector figures")
    env=dict(ENV)
    if os.getenv("PYTHONPATH"):env["PYTHONPATH"]=os.environ["PYTHONPATH"]
    out=tmp/"plots"
    run([PY,"-B",S/"paper_figures.py",D,out,"--fonts",fonts],env=env)
    pdfs=list(out.glob("*.pdf"))
    assert len(pdfs)==4
    for p in pdfs:identical(p,paper/p.name)
    print("Matched all four PDF files byte for byte.")


def guarded(argv,cwd=None,collect=False,env=None):
    guard=Path(ENV.get("DOVETAIL_ROOT",Path.home()/"dovetail-demo"))/"scripts/resource_limited_run.py"
    if not guard.exists():raise RuntimeError("Set DOVETAIL_ROOT to the checked Dovetail project")
    return run([PY,guard,"--",*argv],cwd=cwd,collect=collect,env=env)


def fresh(tmp,queue,monitor,original):
    stage("Recheck the finite state generalization and persistence proofs with Lean")
    verify_json(D/"hidden.json",guarded([PY,"-IB",S/"hidden.py","--lean"],collect=True))
    verify_json(D/"observable.json",guarded([PY,"-IB",S/"observable.py",queue,"--lean"],collect=True))
    verify_json(D/"lean-check.json",guarded([PY,"-IB",S/"check_lean.py",monitor],collect=True))
    dest=tmp/"rechecked"
    dest.mkdir()
    guarded([PY,"-IB",S/"example.py",monitor,dest,"--lean"])
    stage("Check local and complete counterfactuals under the pinned Dovetail library")
    guarded([PY,"-IB",S/"counterfactual.py",monitor,dest/"counterfactual.json","--lean"])
    guarded([PY,"-IB",S/"trajectories.py",monitor,dest])
    shutil.copyfile(D/"unions.json",dest/"unions.json")
    guarded([PY,"-IB",S/"trajectories.py",monitor,dest,"--grammar"])
    for stem in ("manual-counterproposal","example","example-proof","counterfactual","trajectories","grammar-replays"):
        name=stem+".json"
        verify_json(D/name,(dest/name).read_bytes())
        print("Fresh proof evidence matched",name)
    if original:
        stage("Rebuild the original Dovetail contract and all 518 archived release receipts")
        guarded([PY,"-B","-m","specbench.verify"],cwd=monitor)
        for args in ([],["--timing"]):
            guarded([PY,"-B","-m","specbench.release",*args],cwd=monitor)
        run(["sha256sum","--quiet","-c","SHA256SUMS"],cwd=monitor)


def main():
    if not __debug__:raise RuntimeError("Run with Python assertions enabled")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plots",action="store_true",help="Needs ReportLab 4.5.1 and DejaVu Sans.")
    p.add_argument("--fonts",type=Path,default=Path("/usr/share/fonts/truetype/dejavu"))
    p.add_argument("--lean",action="store_true",help="Rebuild the added proofs with guarded Lean and Dovetail.")
    p.add_argument("--search",action="store_true",help="Run both full successor searches. Needs C++20.")
    p.add_argument("--followup",action="store_true",help="Rebuild the archived five-deployment pilot with its Python dependencies and Lean.")
    p.add_argument("--original",action="store_true",help="Also rerun the original model and queue replays. Requires Lean.")
    args=p.parse_args()
    with tempfile.TemporaryDirectory(prefix="discovery-audit-") as work:
        tmp=Path(work)
        queue,monitor,pilot,paper=(tmp/x for x in ["queue","monitor","pilot","paper"])
        for src,target in zip(ARCHIVES,(queue,monitor,pilot,paper),strict=True):extract(src,target)
        checks(tmp,queue,monitor,pilot,paper,args.search)
        if args.plots:plots(tmp,paper,args.fonts.resolve())
        if args.followup:
            stage("Rebuild the two-user and five-deployment pilot from archived inputs")
            env=dict(ENV)
            if os.getenv("PYTHONPATH"):env["PYTHONPATH"]=os.environ["PYTHONPATH"]
            guarded(["bash","draft10/replay.sh"],cwd=pilot,env=env)
        if args.original:
            stage("Rebuild the archived monitor results from frozen, anonymous inputs")
            guarded(["bash","specbench/replay.sh"],cwd=monitor)
            stage("Run the archived queue tests and cross-checks")
            guarded([PY,"-B","-m","unittest","discover","-s","revision","-p","test*.py"],cwd=queue)
            guarded([PY,"-B","-m","revision.reproduce"],cwd=queue)
            run(["sha256sum","--quiet","-c","SHA256SUMS"],cwd=queue)
        if args.lean:fresh(tmp,queue,monitor,args.original)
    stage("All requested checks passed.")


if __name__=="__main__":
    main()
