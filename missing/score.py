"""Offline-only held-out scoring. No scoring information enters the prompts."""
from collections import defaultdict
import json
import os
from missing.gateway import ROOT,MODELS
from missing.probes import probes,ALPHABET
from missing.protocol import ARMS,INITIAL
from missing.inference import initial
from missing.targets import cases
from missing.language import Machine
from missing.baselines import fit_aalpy
from missing.formal import verify_batch,generate

def measure(c,machine,visible):
    suite=c.heldout()
    correct=symbols=total=0
    for word in suite:
        pred=machine(word)
        truth=c.run(word)
        if len(pred)!=len(truth):
            raise ValueError("invalid output length")
        correct+=pred==truth
        symbols+=sum(a==b for a,b in zip(pred,truth))
        total+=len(word)
    return dict(exact=correct,correct=symbols,total=total,tests=len(suite),
                fitted=all(machine(x)==c.run(x) for x in visible))

def evaluate(model,c,arm,answer,tests):
    if "error" in answer:
        return dict(model=model,case=c.id,family=c.family,arm=arm,**answer,
                    exact=0,correct=0,total=sum(map(len,c.heldout())),tests=len(c.heldout()),
                    fitted=False,operations=sum(map(len,tests))),None
    r=answer["response"]
    s=Machine(c.family,r["S"])
    t=Machine(c.family,r["T"],r["P"])
    visible=list(c.seed)+tests
    left=measure(c,s,visible)
    right=measure(c,t,visible)
    # Score the editable simulator, or theory if only T is editable.
    # Always retain separate scores for both programs.
    main=right if arm=="fixedS" else left
    row=dict(model=model,case=c.id,family=c.family,arm=arm,keys=answer["keys"],
             operations=sum(map(len,tests)),S_score=left,T_score=right,
             new_S=sorted(set(r["S"]["init"])-set(INITIAL[c.family]["init"])),
             new_T=sorted(set(r["T"]["init"])-set(INITIAL[c.family]["init"])),
             agree=sum(s(x)==t(x) for x in c.heldout()),
             P_failed=sum(t.trace(x)[1] is not None for x in c.heldout()),**main)
    # Prove predictions and P only over the visible histories. Evaluate
    # held-out labels separately in Python. Never substitute target labels
    # for a theory's own predictions in the certificate.
    job=None if arm=="plain" else (r["T"],r["P"],{x:t(x) for x in visible},c.family)
    return row,job

def external(model,c,tag,tests):
    visible=list(c.seed)+tests
    machine=fit_aalpy([(x,c.run(x)) for x in visible],ALPHABET[c.family])
    return dict(model=model,case=c.id,family=c.family,arm=tag,
                states=machine.n_states,operations=sum(map(len,tests)),
                covered=sum(machine._run(x)[1] for x in c.heldout()),
                **measure(c,machine,visible))

def aggregate(rows):
    groups=defaultdict(list)
    for r in rows:
        for model in ("all",r["model"]):
            for family in ("all",r["family"]):
                groups[model,family,r["arm"]].append(r)
    results=[]
    for (model,family,arm),rs in sorted(groups.items()):
        results.append(dict(model=model,family=family,arm=arm,n=len(rs),
                      invalid=sum("error" in r for r in rs),
                      perfect=sum(r["exact"]==r["tests"] for r in rs),
                      **{k:sum(r[k] for r in rs) for k in ("exact","tests","correct","total","operations","fitted")}))
    return results

def certify(rows,jobs,stem):
    idx=[i for i,j in enumerate(jobs) if j]
    chosen=[jobs[i] for i in idx]
    results=verify_batch(chosen)
    for i,job,check in zip(idx,chosen,results,strict=True):
        if not (check["valid"] and check["predictions"]):
            raise ValueError((rows[i],check))
        t=Machine(job[3],job[0],job[1])
        bad=next((k for x in job[2] if (k:=t.trace(x)[1]) is not None),None)
        if check["counterexample"]!=bad:
            raise ValueError("Lean and Python disagree on P")
        rows[i]["verification"]=check
    (ROOT/(stem+".lean")).write_text(generate(chosen))
    return rows

def save(rows,stem):
    (ROOT/(stem+".jsonl")).write_text("".join(json.dumps(r)+"\n" for r in rows))
    stats=aggregate(rows)
    (ROOT/(stem+"-summary.json")).write_text(json.dumps(stats,indent=2)+"\n")
    for r in stats:
        if r["family"]==r["model"]=="all":
            print(r["arm"],r["exact"],"/",r["tests"],"perfect",r["perfect"],"invalid",r["invalid"])

def collect(model,cs,arms,active=False):
    rows,jobs=[],[]
    if active:
        games=json.loads((ROOT/(model+"-active.json")).read_text())
    for c in cs:
        tests=probes(model,c)[0]
        if not active:
            rows.append(external(model,c,"aalpy",tests))
            jobs.append(None)
            for arm in arms:
                r,j=evaluate(model,c,arm,initial(model,c,arm),[] if arm=="oneshot" else tests)
                rows.append(r)
                jobs.append(j)
        else:
            for name,plan in games[c.id].items():
                ctx=plan["context"]
                x=ctx["additional_test"]
                if ctx["observations"]!={w:c.run(w) for w in tests+[x]}:
                    raise ValueError("wrong history")
                r,j=evaluate(model,c,name,plan["answer"],tests+[x])
                r["disagreement"]=ctx["predicted"][0]!=ctx["predicted"][1]
                r["novel"]=x not in tests+list(c.seed)
                rows.extend([r,external(model,c,"aalpy-"+name,tests+[x])])
                jobs.extend([j,None])
    return rows,jobs

def main(active):
    os.environ["OFFLINE"]="1"
    rows,jobs=[],[]
    for model in MODELS:
        r,j=collect(model,cases(),["oneshot",*ARMS],active)
        rows+=r
        jobs+=j
    stem="followup" if active else "pilot"
    save(certify(rows,jobs,stem),stem)

if __name__=="__main__":
    import sys
    main("--active" in sys.argv)
