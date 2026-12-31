"""Assemble the private, offline reproduction package from a positive file inventory."""
from pathlib import Path
import hashlib
import zipfile
import json
import re
from .data import HERE
from .analyze import read,OUT

ROOT=HERE.parent
DEST=ROOT/"report"/"security-loop"
SUPPORT=("missing/gateway.py","revision/record.py","revision/acceptance.py","revision/finite_policy.py",
         "revision/queue_trace.py","revision/certificates.py","revision/gate_study.py","revision/trial.py",
         "revision/Acceptance.lean","revision/Refinement.lean","revision/Undo.lean","revision/Transfer.lean",
         "revision/QueueGate.lean.inc","revision/QueueScope.lean.inc","revision/gate_contracts.json")
FOLDERS=("data","licenses","responses","runs","results","proofs","horizon","supplement","repair","timing","information")
SUFFIXES=(".py",".json",".jsonl",".csv",".txt",".md",".lean",".inc",".sha256",".in",".sh")

def payload():
    for name in SUPPORT:
        yield ROOT/name
    for p in sorted(HERE.rglob("*")):
        if not p.is_file() or p.is_symlink() or "__pycache__" in p.parts:
            continue
        rel=p.relative_to(HERE)
        if p.suffix not in SUFFIXES or (len(rel.parts)>1 and rel.parts[0] not in FOLDERS):
            continue
        if p.name.startswith("pilot-") or p.name.endswith(".tmp"):
            continue
        yield p

def emit():
    stats=read(OUT/"summary.json")
    if len(stats["sets"])!=4 or stats["proof"]["decisions"]!=413:
        raise ValueError("incomplete study")
    if read(OUT/"timing.json")["proof"]["decisions"]!=105:
        raise ValueError("incomplete timing study")
    if read(OUT/"information.json")["calls"]["policies"]!=30:
        raise ValueError("incomplete instruction controls")
    transfer=read(OUT/"transfer.json")["cohorts"]
    if len(transfer)!=9 or sum(c["archive"]["simulated"] for k,c in transfer.items() if k!="original")!=5742:
        raise ValueError("incomplete transfer evidence")
    for name in ("stops.json","stops-release.json"):
        if read(OUT/name)["simulator"]["episodes"]!=1355:
            raise ValueError("incomplete counterfactuals")
    DEST.mkdir(parents=True,exist_ok=True)
    file=DEST/"offline-study.zip"
    table={}
    with zipfile.ZipFile(file.with_suffix(".tmp"),mode="w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        def add(name,data):
            if name in table:
                raise ValueError("duplicate path")
            meta=zipfile.ZipInfo(name,date_time=(2026,12,25,0,0,0))
            meta.compress_type=zipfile.ZIP_DEFLATED
            meta.external_attr=0o644<<16
            z.writestr(meta,data)
            table[name]=hashlib.sha256(data).hexdigest()
        for path in payload():
            b=path.read_bytes()
            if re.search(rb"(?i)(?:sk-[a-zA-Z0-9_-]{20,}|Bearer [A-Za-z0-9_.-]{16,}|https?://[^/ \s]+:[^/ \s]+@|BEGIN [A-Z ]*PRIVATE KEY)",b):
                raise ValueError("unexpected sensitive string in "+str(path.relative_to(ROOT)))
            if re.search(rb"https?://(?:10\.|192\.168\.|172\.(?:1[6-9]|2[0-9]|3[01])\.)|/home/[a-z]",b):
                raise ValueError("private address in "+str(path.relative_to(ROOT)))
            if path.parent.parent.name=="responses":
                raw=json.loads(b)
                if set(raw)!={"model","messages","limit","raw","finish","tokens","seconds"}:
                    raise ValueError("unexpected receipt field")
            add(str(path.relative_to(ROOT)),b)
        add("README.md",b"# When a correct alert comes too late\n\nRead [the evidence report](specbench/results/report.md) "
            b"or [the study protocol and methods](specbench/README.md). Run `bash specbench/replay.sh` with Python 3.12 "
            b"from this directory to reproduce the study offline and verify its hashes. See the methods for a fresh Lean build.\n")
        add("SHA256SUMS","".join(f"{h}  {k}\n" for k,h in sorted(table.items())).encode())
    file.with_suffix(".tmp").replace(file)
    with zipfile.ZipFile(file) as z:
        if z.testzip() is not None:
            raise ValueError("damaged archive")
    print("Archive",len(table),"files",file.stat().st_size,"bytes",hashlib.sha256(file.read_bytes()).hexdigest())

if __name__=="__main__":
    emit()
