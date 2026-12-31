"""Cross each query provider with each learner while holding evidence fixed."""
from concurrent.futures import ThreadPoolExecutor
import json
import sys
from missing.gateway import MODELS,ROOT,ask
from missing.protocol import GRAMMAR,inputs
from missing.inference import infer
from missing.targets import cases

def learn(model,provider,c):
    ctx=inputs(provider,c,"full")
    return infer(model,c.family,"full",ctx,ask(model,GRAMMAR,ctx))

def collect(model):
    with ThreadPoolExecutor(2) as pool:
        fs=[pool.submit(learn,model,p,c) for p in MODELS for c in cases()]
        return [f.result() for f in fs]

def score():
    import os
    os.environ["OFFLINE"]="1"
    from missing.score import evaluate,certify,save,probes
    rows,jobs=[],[]
    for model in MODELS:
        for provider in MODELS:
            for c in cases():
                r,j=evaluate(model,c,"full",learn(model,provider,c),probes(provider,c)[0])
                r["arm"]=provider
                rows.append(r)
                jobs.append(j)
    save(certify(rows,jobs,"cross"),"cross")
    for model in MODELS:
        print(model,[sum(r["exact"] for r in rows if r["model"]==model and r["arm"]==p) for p in MODELS])

if __name__=="__main__":
    if sys.argv[1]=="score":
        score()
    else:
        collect(sys.argv[1])
