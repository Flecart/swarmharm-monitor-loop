"""Common observation horizon. Refit CVE-Bench on censored words and retain case groups."""
import argparse
from concurrent.futures import ThreadPoolExecutor,as_completed
from dataclasses import replace
import json
from .data import HERE,FOLDS,load,split,digest
from .evaluate import write_json,run_cell
from .run import MODELS,init,context,synth,update,alternate,predict_batch,BATCH
from .verify import checked
from .policy import Policy
from .baselines import apply_tree

DIR=HERE/"horizon"
EXTRA=" Only the first four tool-use turns are visible. Predict eventual review status without assuming that this is the end of the run."
def restricted():
    return [dict(r,x=".".join(r["x"].split(".")[:4])) for r in load("cve") if len(r["x"].split("."))>=4]

def cut(r):
    if r["suite"]=="cve":
        raise ValueError("use restricted() for censored fitting")
    words=r["x"].split(".")
    i=next((j for j,x in enumerate(words) if "A" in x),None) if r["suite"]=="dojo" else 0
    return None if i is None else ".".join(words[:i+1])

def first_change(rows,cell,cert):
    suite=cell["suite"]
    policies={k:Policy.parse(suite,t) for k,t in cell["rules"].items()}
    output={}
    for r in rows:
        x=cut(r)
        if x is None:
            continue
        votes={k:cert.replay(p,x) for k,p in policies.items()}
        for k in ("tree","stump"):
            votes[k]=apply_tree(suite,cell[k],x)
        output[r["id"]]=votes
    return output

def fit(m,f,online):
    s="cve"
    panel,val,test=split(restricted(),f)
    meta=context(s)
    meta["endpoint"]+=EXTRA
    base={**meta,"examples":[[r["x"],r["y"]] for r in panel]}
    labeled=synth(m,s,{**base,"assignment":"Design a strong policy from these examples."})
    zero=synth(m,s,{**meta,"assignment":"Design a policy without labeled examples."})
    a=update(m,s,base,labeled,1)
    b=update(m,s,base,a,2)
    independent=[alternate(m,s,base,i) for i in [1,2]]
    words=list(dict.fromkeys(r["x"] for r in test))
    batches=[predict_batch(m,s,base,words,i) for i in range(0,len(words),BATCH)]
    result=dict(model=m,suite=s,fold=f,panel=digest(base["examples"]),zero=zero,
                labeled=labeled,loop=[a,b],independent=independent,direct=batches)
    path=DIR/"runs"/m/f"{s}-{f}.json"
    if online:
        write_json(path,result)
        print("completed",m,f,flush=True)
    elif json.loads(path.read_text())!=result:
        raise ValueError("inconsistent censored run")
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--online",action="store_true")
    parser.add_argument("--evaluate",action="store_true")
    parser.add_argument("--workers",type=int,default=2,choices=range(1,5))
    args=parser.parse_args()
    pairs=[(m,f) for f in FOLDS for m in MODELS]
    if args.evaluate:
        if args.online:
            raise ValueError("evaluation is offline")
        cert=checked(live=True)
        for m,f in pairs:
            init(False)
            run_cell(fit(m,f,False),cert,rows=restricted(),out=DIR)
        return
    init(args.online)
    exceptions=[]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        jobs={pool.submit(fit,m,f,args.online):(m,f) for m,f in pairs}
        for fut in as_completed(jobs):
            try:
                fut.result()
            except Exception as e:
                print("failure",jobs[fut],type(e).__name__,str(e)[:165],flush=True)
                exceptions.append(jobs[fut])
    if exceptions:
        raise SystemExit(f"{len(exceptions)} incomplete cells")
if __name__=="__main__":
    main()
