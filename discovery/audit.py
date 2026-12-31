"""Reconstruct every trajectory without making any network calls."""
import json
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import sys
from discovery.model import ROOT,REF,SEED,PROMPT,validate
from discovery.search import SPECS,simulate,proof,choose,survivors
from discovery.target import target,heldout

TESTS=heldout()

@lru_cache(None)
def score(sim,spec):
    return sum(simulate(sim,x)==target(spec,x) for x in TESTS)

def check(ok):
    if not ok:
        raise ValueError("trajectory mismatch")

def audit(row,certificates=True):
    model,arm,spec=row["model"],row["arm"],tuple(row["spec"])
    check(spec in SPECS and arm in ("text","guided") and len(row["steps"])==3)
    h=[SEED]
    prev=feedback=None
    changed=0
    for i,step in enumerate(row["steps"]):
        live=survivors(h)
        check(spec in live and len(live)==step["candidates"])
        context=dict(remaining=2-i,history=h)
        if feedback is not None:
            context["checked_predictions"]=feedback
        key=sha256(json.dumps([model,PROMPT,context,prev],sort_keys=True).encode()).hexdigest()
        check(key==step["key"])
        data=json.loads((ROOT/model/(key+".json")).read_text())
        r=step["response"]
        check(json.loads(data["raw"].strip().removeprefix("```json").removesuffix("```").strip())==r)
        validate(r,2-i)
        if i==2:
            break
        ops=r["ops"]
        if arm=="guided":
            ops=choose(live,ops)
            changed+=ops!=r["ops"]
            if certificates:
                check(proof(live,ops)==step["certificate"])
            feedback=dict(test=ops,predictions=[dict(spec=s,out=simulate(s,ops)) for s in live])
        h.append(dict(ops=ops,out=target(spec,ops)))
        prev=r
    check(row["history"]==h)
    first=row["steps"][0]["response"]
    s,t=tuple(r["S"]),tuple(r["T"])
    claims=target(spec,REF)
    correct=[s==spec,t==spec,r["P"]==claims]
    initial=[tuple(first["S"])==spec,tuple(first["T"])==spec,first["P"]==claims]
    return dict(S=correct[0],T=correct[1],P=correct[2],joint=all(correct),
                one_shot=all(initial),consistent=t in live,unique=len(live)==1,
                identifiable_error=len(live)==1 and t!=spec,
                heldout=score(s,spec),coherent=simulate(t,REF)==r["P"],
                replacements=changed,**{"freeze_"+k:all(initial[j] if j==i else correct[j] for j in range(3))
                    for i,k in enumerate("STP")})

def summary(partial=False):
    totals=[]
    for path in sorted(ROOT.glob("gpt-*.jsonl")):
        groups=defaultdict(dict)
        for line in path.read_text().splitlines():
            row=json.loads(line)
            spec=tuple(row["spec"])
            group=groups[row["arm"]]
            check(path.stem==row["model"] and spec not in group)
            group[spec]=audit(row,not partial)
        if not partial:
            check(set(groups)=={"text","guided"} and all(len(g)==12 for g in groups.values()))
        for arm,group in groups.items():
            total={k:sum(r[k] for r in group.values()) for k in next(iter(group.values()))}
            totals.append(dict(model=path.stem,arm=arm,n=len(group),**total))
    return totals

if __name__=="__main__":
    partial="--partial" in sys.argv
    totals=summary(partial)
    for t in totals:
        print(t)
    if not partial:
        check(len(totals)==6)
        proof(SPECS,REF)
        (ROOT/"summary.json").write_text(json.dumps(totals,indent=2)+"\n")
