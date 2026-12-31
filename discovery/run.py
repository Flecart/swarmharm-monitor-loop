"""Run one model per process. Each distinct conversation is checkpointed."""
import json
import sys
from discovery.model import ROOT, SEED, REF, ask
from discovery.search import SPECS, choose, proof, simulate, survivors
from discovery.target import target

def episode(model,spec,arm):
    history=[SEED]
    prev=feedback=None
    steps=[]
    for turn in range(3):
        live=survivors(history)
        reply,key=ask(model,history,prev,feedback)
        step=dict(key=key,response=reply,candidates=len(live))
        steps.append(step)
        if turn==2:
            break
        ops=reply["ops"]
        if arm=="guided":
            ops=choose(live,ops)
            step["certificate"]=proof(live,ops)
            predictions=[dict(spec=s,out=simulate(s,ops)) for s in live]
            feedback=dict(test=ops,predictions=predictions)
        else:
            feedback=None
        history.append(dict(ops=ops,out=target(spec,ops)))
        prev=reply
    return dict(model=model,spec=spec,arm=arm,history=history,steps=steps)

def main(model):
    path=ROOT/(model+".jsonl")
    done=set()
    if path.exists():
        for line in path.read_text().splitlines():
            row=json.loads(line)
            done.add((row["arm"],tuple(row["spec"])))
    with path.open("a") as out:
        for i in [0,11,5,6,1,10,4,7,2,9,3,8]:
            spec=SPECS[i]
            for arm in ("text","guided"):
                if (arm,spec) in done:
                    continue
                row=episode(model,spec,arm)
                print(json.dumps(row),file=out,flush=True)
                print(model,spec,arm,"complete",flush=True)

if __name__=="__main__":
    main(sys.argv[1])
