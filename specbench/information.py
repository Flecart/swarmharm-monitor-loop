"""Matched instruction-only controls. No test cases or individual deadlines go to the model."""
import argparse
from concurrent.futures import ThreadPoolExecutor,as_completed
from .run import init,call,gateway,context
from .timing import CELLS,SYSTEM,OBJECTIVE,development,question
from .evaluate import write_json
from .analyze import read,digest
from .data import HERE
from .policy import classify

DIR=HERE/"information"
CONTROL=OBJECTIVE.replace("are supplied only in discovery","are not supplied")
KINDS=("fresh1","fresh2")

def prompt(m,f,k):
    if k not in KINDS:
        raise ValueError("independent design only")
    examples=development(f)[0]
    body={**context("dojo"),"examples":[[r["x"],r["y"]] for r in examples],
          "assumed_timing_requirement":CONTROL,
          "assignment":f"Independent design {k[-1]} of 2. Propose a strong policy for timely referral on your own."}
    reference=question(m,f,k)
    reference.pop("last_effective_steps_one_based_or_null")
    reference["assumed_timing_requirement"]=CONTROL
    if reference!=body or CONTROL==OBJECTIVE:
        raise ValueError("mismatched supervision control")
    return body

def path(m,f,k):
    return DIR/"calls"/m/f"dojo-{f}-{k}.json"

def request(m,f,k,online):
    body=prompt(m,f,k)
    item=call(m,SYSTEM,body,lambda r:classify("dojo",r))
    row=dict(model=m,suite="dojo",fold=f,kind=k,prompt=digest(body),answer=item)
    location=path(m,f,k)
    if online:
        write_json(location,row)
        print("completed",m,f,k,flush=True)
    elif read(location)!=row:
        raise ValueError("information control reply mismatch")
    return item

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--online",action="store_true")
    parser.add_argument("--workers",type=int,default=3,choices=range(1,5))
    args=parser.parse_args()
    init(args.online)
    gateway.ROOT=DIR/"responses"
    jobs=[(m,f,k) for k in KINDS for m,f in CELLS]
    failures=[]
    with ThreadPoolExecutor(args.workers) as pool:
        pending={pool.submit(request,*job,args.online):job for job in jobs}
        for fut in as_completed(pending):
            try:
                fut.result()
            except Exception as exc:
                print("failure",pending[fut],type(exc).__name__,str(exc)[:108],flush=True)
                failures.append(pending[fut])
    if failures:
        raise SystemExit(f"{len(failures)} incomplete controls")
    print("verified",len(jobs),"responses")

if __name__=="__main__":
    main()
