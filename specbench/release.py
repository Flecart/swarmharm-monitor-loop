"""Check concrete nominees and their correction obligations. Inputs are Boolean match words only."""
import argparse
import json
from itertools import islice
from pathlib import Path
from revision.acceptance import lean_rows
from .data import HERE,digest
from .policy import Policy
from .evaluate import OUT,write_json
from .verify import PROOFS,checked,source,run_lean,audit,sha
from .supplement import SUP
from .horizon import DIR

CHUNK=32

def logs(complete,timed=False):
    if timed:
        files=sorted((HERE/"timing"/"history").glob("*/*.json"))
        if complete and len(files)!=60:
            raise ValueError(f"{len(files)} timing histories, expected 60")
        return files
    files=sorted(p for root in (OUT/"history",DIR/"history",SUP/"prefix",HERE/"repair/history")
                 for p in root.glob("*/*.json") if "without_contract" not in p.name)
    if complete and len(files)!=45*3+15*2+45+38:
        raise ValueError(f"{len(files)} histories, expected 248")
    return files

def literal(b):
    if type(b)!=bool:
        raise ValueError("Boolean required")
    return str(b).lower()

def lean_list(items):
    return "["+",".join(items)+"]"

def requirements(p,mapping):
    rows=[]
    for word,y in sorted(mapping.items()):
        if type(y)!=int or y not in (0,1):
            raise ValueError("binary correction required")
        hits=lean_list(map(literal,p.hits(word)))
        rows.append(f"({hits},{literal(bool(y))})")
    return lean_list(rows)

def bundle(file,cert):
    log=json.loads(file.read_text())
    scope=log["scope"]
    suite=scope.split("/")[0]
    events=log["events"]
    family=next(e for e in events if e["kind"]=="family")
    if family["contract"]!=cert.key or log["protected"] is not True:
        raise ValueError("wrong release contract")
    policies={k:Policy.parse(suite,item) for k,item in family["grammar"].items()}
    kept={}
    for step in log["decisions"]:
        nominee=step["nominee"]
        p=policies[nominee]
        corrected=next(e["required_outputs"] for e in events if e["kind"]=="claim" and e["id"]==step["claim"])
        # Check every alternative against the finite obligation domain before Lean verifies the nominee.
        facts=step["facts"]
        if set(policies)!=set(facts):
            raise ValueError("model family mismatch")
        for k,rival in policies.items():
            ok=cert.safe(rival) and all(cert.replay(rival,x)==y for x,y in kept.items())
            new=all(cert.replay(rival,x)==y for x,y in corrected.items())
            if facts[k]!=[ok,new,bool(corrected)]:
                raise ValueError("obligation replay mismatch")
        accepted=(step["decision"]=="accept")
        vals=[step["checks"]["justification"],step["checks"]["productivity"],accepted]
        proposition=" ".join(["AuditContract.receipt","."+p.mode,requirements(p,kept),
            requirements(p,corrected),lean_rows(facts),lean_rows({nominee:facts[nominee]})[1:-1],
            *(literal(v) for v in vals),"= true"])
        instance=dict(history=str(file.relative_to(HERE)),digest=digest(log),round=step["round"],
            accepted=accepted,nominee=nominee,mode=p.mode,kept=len(kept),added=len(corrected),
            theorem="checked_"+sha(proposition.encode())[:24])
        yield instance,proposition
        if accepted:
            kept.update(corrected)

def collect(complete,timed=False):
    cert=checked()
    cases=[]
    obligations={}
    for path in logs(complete,timed):
        for case,statement in bundle(path,cert):
            cases.append(case)
            if obligations.setdefault(case["theorem"],statement)!=statement:
                raise ValueError("theorem name collision")
    if complete and len(cases)!=(105 if timed else 413):
        raise ValueError("missing decisions")
    if not cases:
        raise ValueError("no release receipts")
    return cases,obligations

def chunks(obligations,timed=False):
    base=source()+"\n"+(HERE/"Release.lean.inc").read_text()+"\n"
    if timed:
        base+=(HERE/"Deadline.lean.inc").read_text()+"\n"
    it=iter(sorted(obligations.items()))
    while entries:=list(islice(it,CHUNK)):
        extra="\n".join(f"theorem {name} : {stmt} := by decide\n#print axioms {name}" for name,stmt in entries)
        yield base+extra+"\n",[k for k,v in entries]

def validate(complete=True,live=False,timed=False):
    cases,goals=collect(complete,timed)
    batches=[]
    name="timing-release.json" if timed else "release.json"
    path=PROOFS/(name if complete else "pilot-"+name)
    saved=[] if live else json.loads(path.read_text())["batches"]
    for i,(src,names) in enumerate(chunks(goals,timed)):
        if live:
            lines=run_lean(src)
        else:
            lines=saved[i]["audit"]
        deps=audit(lines)
        if not {"AuditContract.release_sound","AuditContract.receipt_accept",*names}<=set(deps):
            raise ValueError("missing concrete theorem")
        if timed and not {"AuditContract.alertedBy_iff","AuditContract.timely_release",
                          "AuditContract.finalAnswerInsufficient"}<=set(deps):
            raise ValueError("missing prefix theorem")
        # Decidable membership of a row in the family uses propositional extensionality.
        if any(set(deps[name])-{"propext"} for name in names):
            raise ValueError("unexpected dependency of a concrete computation")
        batches.append(dict(source=sha(src.encode()),theorems=names,audit=lines))
        if live:
            print("kernel-checked batch",i+1,len(names),flush=True)
    record=dict(contract=checked().key,cases=cases,statements=goals,batches=batches)
    if live:
        write_json(path,record)
    elif json.loads(path.read_text())!=record:
        raise ValueError("stale proof transcript")
    return record

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--partial",action="store_true")
    parser.add_argument("--replay",action="store_true")
    parser.add_argument("--timing",action="store_true")
    args=parser.parse_args()
    record=validate(not args.partial,not args.replay,args.timing)
    print(len(record["cases"]),"reviewed deployments",len(record["statements"]),"distinct computations")
