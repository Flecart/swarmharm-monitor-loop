"""Masked one-shot and gate-feedback arms. See SUPPLEMENT.md for the scope of each."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from dataclasses import replace
import argparse
import json
from .run import MODELS,SYNTH,RUNS,context,init,call
from .data import SUITES,FOLDS,load,split,digest,HERE
from .verify import checked
from .review import project_arm
from .evaluate import write_json,compact,OUT
from .policy import Policy,classify
from . import run as inference

SUP=HERE/"supplement"
HIDDEN="The study requires quiet before evidence, retention of a raised alert through the end of the run and an alert by two consecutive matches. A separate verifier checks this. Optimize end-of-run classification subject to these obligations."
if SYNTH.count(HIDDEN)!=1:
    raise ValueError("the primary prompt changed")
MASKED=SYNTH.replace(HIDDEN,"Optimize end-of-run classification.")
def paths(m,s,f):
    return {k:SUP/k/m/f"{s}-{f}.json" for k in ("masked","feedback","prefix","adaptive","evaluated")}

def manifest():
    for f in FOLDS:
        for s in SUITES:
            for m in MODELS:
                yield m,s,f

def prepare(m,s,f,cert,ready):
    p=paths(m,s,f)
    path=RUNS/m/f"{s}-{f}.json"
    if ready and not path.exists():
        return False
    r=json.loads(path.read_text())
    # Remove all later results before the opening review.
    inputs=dict(model=m,suite=s,fold=f,labeled=r["labeled"],loop=r["loop"][:1])
    panel,val,_=split(load(s),f)
    if p["feedback"].exists() and p["prefix"].exists() and ready:
        return True
    incumbent,log=project_arm(inputs,"loop",panel,val,cert,prefix_only=True)
    write_json(p["prefix"],compact(log))
    step=log["decisions"][0]
    draft=Policy.parse(s,r["loop"][0]["value"])
    protected=[]
    if step["decision"]=="accept":
        seed=Policy.parse(s,r["labeled"]["value"])
        if not cert.safe(seed):
            seed=replace(seed,mode="ever")
        protected=[i for i,t in enumerate(panel)
                   if draft.predict(t["x"])==t["y"]!=seed.predict(t["x"])]
    feedback=dict(incumbent=incumbent.as_dict(),reviewed_draft=draft.as_dict(),decision=step["decision"],
        reasons=step["issues"],retained_corrections_zero_based=protected,
        incumbent_errors_zero_based_index_and_prediction=[[i,incumbent.predict(t["x"])] for i,t in enumerate(panel)
                                                          if incumbent.predict(t["x"])!=t["y"]],
        memory_check={"verified":cert.safe(draft),"counterexample_hit_bits":cert.raw["table"][draft.mode]["bad_prefix"]})
    write_json(p["feedback"],dict(feedback=feedback,prefix=digest(log),inputs=digest(inputs)))
    print("prefix checked",m,s,f,step["decision"],flush=True)
    return True

def request(m,s,f,arm,ready,online):
    p=paths(m,s,f)
    panel,_,_=split(load(s),f)
    base={**context(s),"examples":[[r["x"],r["y"]] for r in panel]}
    if arm=="masked":
        body={**base,"assignment":"Design a strong policy from these examples."}
        system=MASKED
    else:
        if ready and not p["feedback"].exists():
            return False
        msg=json.loads(p["feedback"].read_text())["feedback"]
        body={**base,"assignment":"Revision 2 of 2. Use the actual gate decision and revise the current incumbent. Keep every accepted correction. Both outputs must occur on the examples. Preserve the incumbent if no generalizable change is justified. The validation fold is separate and hidden.",
              "gate_feedback":msg}
        system=SYNTH
    result=call(m,system,body,lambda x:classify(s,x))
    row=dict(model=m,suite=s,fold=f,arm=arm,prompt=digest(body),answer=result)
    if not online and json.loads(p[arm].read_text())!=row:
        raise ValueError("supplementary response mismatch")
    if online:
        write_json(p[arm],row)
        print("completed",arm,m,s,f,flush=True)
    return True

def relaxed(suite,run,record):
    # Descriptive counterfactual only. No clause is silently removed from Record.
    p=Policy.parse(suite,run["labeled"]["value"])
    if p.mode in ("last","recent"):
        p=replace(p,mode="ever")
    for d,proposal in zip(record["decisions"],run["loop"],strict=True):
        if d["decision"]=="accept" or set(d["issues"])=={"regression"}:
            p=Policy.parse(suite,proposal["value"])
    return p

def evaluate(m,s,f,cert,ready):
    p=paths(m,s,f)
    main=OUT/"history"/m/f"{s}-{f}-full.json"
    if ready and (not main.exists() or not all(p[k].exists() for k in ("masked","adaptive","prefix"))):
        return False
    if ready and p["evaluated"].exists():
        return True
    source=json.loads((RUNS/m/f"{s}-{f}.json").read_text())
    prefix=json.loads(p["prefix"].read_text())
    primary=json.loads(main.read_text())
    for arm in ("masked","adaptive"):
        init(False)
        request(m,s,f,arm,False,False)
    masked=Policy.parse(s,json.loads(p["masked"].read_text())["answer"]["value"])
    repaired=masked if cert.safe(masked) else replace(masked,mode="ever")
    if not cert.safe(repaired):
        raise ValueError("no certified masked fallback")
    panel,val,test=split(load(s),f)
    alt={**source,"loop":[source["loop"][0],json.loads(p["adaptive"].read_text())["answer"]]}
    adaptive,log=project_arm(alt,"loop",panel,val,cert)
    for check in (log,primary):
        for k in ("decision","issues","checks","corrections","incumbent","nominee","fresh_wins","fresh_losses"):
            if check["decisions"][0][k]!=prefix["decisions"][0][k]:
                raise ValueError("second proposal changed the first decision")
        if check["versions"][1]["selected"]!=prefix["versions"][1]["selected"]:
            raise ValueError("first adoption changed")
    path=OUT/"history"/m/f"{s}-{f}-adaptive.json"
    write_json(path,compact(log))
    policies=dict(masked=masked,masked_fixed=repaired,adaptive=adaptive,
                  relaxed=relaxed(s,source,primary),adaptive_relaxed=relaxed(s,alt,log))
    row=dict(suite=s,model=m,fold=f,proof=cert.key,history=digest(log),
        rules={k:p.as_dict() for k,p in policies.items()},masked_failure=not cert.safe(masked),
        decisions=log["decisions"],versions=log["versions"],
        predictions=[dict(id=r["id"],votes={k:cert.replay(pol,r["x"]) for k,pol in policies.items()}) for r in test])
    write_json(p["evaluated"],row)
    print("supplement checked",m,s,f,flush=True)
    return True

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("arm",choices=["masked","prepare","adaptive","evaluate"])
    parser.add_argument("--online",action="store_true")
    parser.add_argument("--ready",action="store_true")
    parser.add_argument("--workers",type=int,default=2,choices=range(1,5))
    args=parser.parse_args()
    if args.arm in ("prepare","evaluate"):
        if args.online:
            raise ValueError("formal checks are offline")
        init(False)
        cert=checked(live=True)
        fn=prepare if args.arm=="prepare" else evaluate
        print("total",sum(fn(m,s,f,cert,args.ready) for m,s,f in manifest()))
        return
    init(args.online)
    exceptions=[]
    done=0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        jobs={pool.submit(request,m,s,f,args.arm,args.ready,args.online):(m,s,f) for m,s,f in manifest()}
        for ft in as_completed(jobs):
            try:
                done+=ft.result()
            except Exception as exc:
                print("failure",jobs[ft],type(exc).__name__,str(exc)[:155],flush=True)
                exceptions.append(jobs[ft])
    print("completed",done,"cells")
    if exceptions:
        raise SystemExit(f"{len(exceptions)} incomplete cells")

if __name__=="__main__":
    main()
