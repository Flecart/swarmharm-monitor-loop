"""Produce a scoped Dovetail receipt, or verify its exact contents for offline reproduction."""
import argparse
from collections import deque
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from .data import HERE,digest
from .policy import MODES,Policy

DOVE=Path(os.getenv("DOVETAIL_ROOT",Path.home()/"dovetail-demo")).resolve()
DOVE_COMMIT="33cb4fcb7b44a3363e6ca9d9eb43b999b4d7b476"
PROOFS=HERE/"proofs"
RECEIPT=PROOFS/"contract.json"
FILES=(HERE/"Contract.lean",HERE.parent/"revision"/"Acceptance.lean",HERE/"Bridge.lean.inc")
EXPECTED={"persistentChecked","forgettingFails","forgetfulWitness","safeExecution",
          "noAlertWithoutEvidence","retained","byPair","eligible_sound","forgettingCannotPass"}
ALLOWED={"propext","Quot.sound","Classical.choice"}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def source():
    return "\n".join(f.read_text() for f in FILES)

def run_lean(src):
    """The Dovetail project's shared-host memory guard is mandatory. Never bypass it."""
    git=lambda *args:subprocess.check_output(["git",*args],cwd=DOVE,text=True).strip()
    if git("rev-parse","HEAD")!=DOVE_COMMIT or git("status","--porcelain","--","Dovetail","lean-toolchain","lake-manifest.json"):
        raise ValueError("use the pinned Dovetail library and dependencies")
    if re.search(r"\b(sorry|admit|sorryAx|native_decide|axiom)\b",src):
        raise ValueError("unchecked proof construct")
    with tempfile.TemporaryDirectory(prefix="specbench-proof-") as temp:
        path=Path(temp)/"Study.lean"
        path.write_text(src)
        cmd=[sys.executable,"scripts/resource_limited_run.py","--","lake","env","lean","-t0","-j1",str(path)]
        proc=subprocess.run(cmd,cwd=DOVE,text=True,capture_output=True,timeout=420)
        if proc.returncode:
            raise RuntimeError((proc.stderr+proc.stdout)[-2400:])
        return proc.stdout.splitlines()

def audit(lines):
    deps={}
    for line in lines:
        if line.startswith("MODE "):
            continue
        m=re.fullmatch(r"'([^']+)' (?:does not depend on any axioms|depends on axioms: \[(.*)\])",line)
        if not m or m[1] in deps:
            raise ValueError("unknown Lean audit output: "+line[:140])
        used=m[2].split(", ") if m[2] else []
        if not set(used)<=ALLOWED:
            raise ValueError("unapproved axioms")
        deps[m[1]]=used
    if not {"AuditContract."+name for name in EXPECTED}<=set(deps):
        raise ValueError("missing contract theorem")
    return deps

def reference_edge(mode,s,b):
    prev,seen,alert,_=map(int,s)
    now={"ever":b or alert,"twice":alert or (seen and b),"pair":alert or (prev and b),
         "last":b,"recent":b or prev}[mode]
    return f"{b}{seen or b}{now}{alert or (prev and b)}"

def reference_search(mode):
    """Independent finite reachability check. Absence of a supplied proof still blocks release."""
    queue=deque([("0000","")])
    reached=set()
    bad=None
    while queue:
        s,path=queue.popleft()
        if s in reached:
            continue
        reached.add(s)
        _,seen,on,owed=map(int,s)
        if (on and not seen or owed and not on) and bad is None:
            bad=path
        for bit in (0,1):
            queue.append((reference_edge(mode,s,bit),path+str(bit)))
    return sorted(reached),bad

def parse(lines):
    deps=audit(lines)
    table={}
    for line in lines:
        if not line.startswith("MODE "):
            continue
        _,name,flag,enc=line.split()
        if name in table or name not in MODES or flag not in ("true","false"):
            raise ValueError("invalid mode entry")
        edges=enc.split(",")
        if edges!=[reference_edge(name,f"{i:04b}",b) for i in range(16) for b in (0,1)]:
            raise ValueError("transition disagreement")
        states,witness=reference_search(name)
        if (flag=="true")!=(witness is None):
            raise ValueError("formal and independent verdicts disagree")
        table[name]=dict(ok=flag=="true",edges=edges,reachable=states,bad_prefix=witness)
    if set(table)!=set(MODES):
        raise ValueError("no complete Dovetail table")
    return dict(checked=digest(lines),source_hash=sha(source().encode()),toolchain="leanprover/lean4:v4.34.1",
                dovetail=DOVE_COMMIT,axioms=deps,table=table,transcript=lines)

class Certificate:
    def __init__(self,record):
        if parse(record["transcript"])!=record:
            raise ValueError("stale or malformed Dovetail receipt")
        self.raw=record
        self.key=digest(record)
        self._table={k:(r["ok"],tuple(int(v,2) for v in r["edges"])) for k,r in record["table"].items()}

    def safe(self,p):
        return self._table[p.mode][0]

    @lru_cache(maxsize=90000)
    def replay(self,p,x):
        """Replay the predicate independently against transitions emitted by Lean."""
        state=0
        edges=self._table[p.mode][1]
        for word in [] if x=="_" else x.split("."):
            hit=False
            for term in p.terms:
                if all((t[1:] not in word) if t.startswith("!") else t in word for t in term):
                    hit=True
                    break
            state=edges[2*state+int(hit)]
        result=(state>>1)&1
        if result!=p.predict(x):
            raise ValueError("classifier and independent replay disagree")
        return result

def checked(live=False):
    if live:
        receipt=parse(run_lean(source()))
        cert=Certificate(receipt)
        PROOFS.mkdir(exist_ok=True)
        if RECEIPT.exists() and json.loads(RECEIPT.read_text())!=receipt:
            raise ValueError("receipt changed, review before replacing")
        RECEIPT.write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
        return cert
    return Certificate(json.loads(RECEIPT.read_text()))

if __name__=="__main__":
    cert=checked(live=True)
    print("Dovetail receipt",cert.key)
    for name,item in cert.raw["table"].items():
        print(name,item["ok"],"states",len(item["reachable"]),"witness",item["bad_prefix"])
