"""Paired, exploratory resynthesis after real memory-contract failures."""
import argparse
from concurrent.futures import ThreadPoolExecutor,as_completed
from dataclasses import replace
import json
from .data import HERE,load,split,digest
from .run import context,init,synth
from .policy import Policy
from .verify import checked
from .review import project_arm
from .evaluate import write_json,compact
from .supplement import paths,manifest

ROOT=HERE/"repair"
ARMS=("reminder","witness")
TASK=("The preceding draft failed the requirement that a raised alert must persist. Repair it. "
      "You may change both its terms and its alert memory. Retain the ability to distinguish "
      "episodes that require referral from those that do not. Use the same observations and examples.")

def selected(cert):
    cells=[]
    for m,s,f in manifest():
        raw=json.loads(paths(m,s,f)["masked"].read_text())["answer"]
        if not cert.safe(Policy.parse(s,raw["value"])):
            cells.append((m,s,f,raw))
    if len(cells)!=19:
        raise ValueError("the fixed follow-up cohort changed")
    return cells

def counterexample(cert,mode):
    row=cert.raw["table"][mode]
    bad=row["bad_prefix"]
    if not bad or row["ok"]:
        raise ValueError("a counterexample is required")
    state=0
    alerts=[]
    for match in bad:
        state=int(row["edges"][state*2+int(match)],2)
        alerts.append((state>>1)&1)
    if alerts[-2:]!=[1,0]:
        raise ValueError("witness did not lose an alert")
    return dict(hit_bits=list(map(int,bad)),alerts_after_each_step=alerts,first_loss_step_one_based=len(alerts))

def request(m,s,f,raw,arm,cert,online):
    old=Policy.parse(s,raw["value"])
    panel,_,_=split(load(s),f)
    body={**context(s),"examples":[[r["x"],r["y"]] for r in panel],"preceding":old.as_dict(),"assignment":TASK}
    if arm=="witness":
        body["verified_counterexample"]=counterexample(cert,old.mode)
    item=synth(m,s,body)
    path=ROOT/"calls"/m/f"{s}-{f}-{arm}.json"
    record=dict(model=m,suite=s,fold=f,arm=arm,prompt=digest(body),answer=item,prior=digest(raw))
    if online:
        write_json(path,record)
        print("completed",m,s,f,arm,flush=True)
    elif json.loads(path.read_text())!=record:
        raise ValueError("repair cache mismatch")
    return item

def evaluate(cert,cohort):
    for m,s,f,raw in cohort:
        panel,val,test=split(load(s),f)
        old=Policy.parse(s,raw["value"])
        fallback=replace(old,mode="ever")
        if not cert.safe(fallback):
            raise ValueError("unsafe fallback")
        details={}
        rules={}
        for arm in ARMS:
            init(False)
            item=request(m,s,f,raw,arm,cert,False)
            r=dict(model=m,suite=s,fold=f,labeled=raw,repair=[item])
            deployed,log=project_arm(r,"repair",panel,val,cert,prefix_only=True)
            proposed=Policy.parse(s,item["value"])
            if log["versions"][0]["selected"]!="fallback":
                raise ValueError("incorrect comparison seed")
            if not cert.safe(deployed):
                raise ValueError("unsafe deployment")
            compact(log)
            write_json(ROOT/"history"/m/f"{s}-{f}-{arm}.json",log)
            details[arm]=dict(certified=cert.safe(proposed),adopted=log["decisions"][0]["decision"]=="accept",
                              issues=log["decisions"][0]["issues"],history=digest(log))
            rules[arm]=deployed
            rules[arm+"_offer"]=proposed if cert.safe(proposed) else fallback
        row=dict(model=m,suite=s,fold=f,proof=cert.key,details=details,
                 predictions=[dict(id=r["id"],votes={k:cert.replay(p,r["x"]) for k,p in rules.items()}) for r in test])
        write_json(ROOT/"evaluated"/m/f"{s}-{f}.json",row)
        print("checked",m,s,f,flush=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--online",action="store_true")
    parser.add_argument("--evaluate",action="store_true")
    parser.add_argument("--workers",type=int,default=2,choices=range(1,5))
    args=parser.parse_args()
    if args.online and args.evaluate:
        raise ValueError("evaluation is offline")
    init(args.online)
    cert=checked(live=args.evaluate)
    cohort=selected(cert)
    if args.evaluate:
        evaluate(cert,cohort)
        return
    exceptions=[]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        jobs={pool.submit(request,m,s,f,raw,arm,cert,args.online):(m,s,f,arm)
              for m,s,f,raw in cohort for arm in ARMS}
        for fut in as_completed(jobs):
            try:
                fut.result()
            except Exception as exc:
                print("failure",jobs[fut],type(exc).__name__,str(exc)[:155],flush=True)
                exceptions.append(jobs[fut])
    if exceptions:
        raise SystemExit(f"{len(exceptions)} incomplete repairs")
    print("verified responses",len(jobs))

if __name__=="__main__":
    main()
