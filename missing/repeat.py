"""One more synthesis call on each fixed model-selected and guided context.

No new observations or challenger samples. Cache isolated from the primary run.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import sys
from missing import gateway
from missing.gateway import ROOT,MODELS,ask
from missing.active import PROMPT
from missing.inference import infer
from missing.targets import cases

def repeat(m,c,mode):
    game=json.loads((ROOT/(m+"-active.json")).read_text())[c.id][mode]
    context=game["context"]
    return infer(m,c.family,"full",context,ask(m,PROMPT,context),PROMPT)

def score():
    gateway.ROOT=ROOT
    os.environ["OFFLINE"]="1"
    from missing.score import evaluate,certify,save
    from missing.probes import probes
    rows,jobs=[],[]
    for model in MODELS:
        games=json.loads((ROOT/(model+"-active.json")).read_text())
        for c in cases():
            gateway.ROOT=ROOT
            tests=probes(model,c)[0]
            gateway.ROOT=ROOT/"repeat"
            for mode in ("model","guided"):
                x=games[c.id][mode]["context"]["additional_test"]
                answer=repeat(model,c,mode)
                if answer["keys"][0]!=games[c.id][mode]["answer"]["keys"][0]:
                    raise ValueError("changed request")
                r,j=evaluate(model,c,mode,answer,tests+[x])
                rows.append(r)
                jobs.append(j)
    save(certify(rows,jobs,"repeat"),"repeat")

if __name__=="__main__":
    gateway.ROOT=ROOT/"repeat"
    if sys.argv[1]=="score":
        score()
    else:
        with ThreadPoolExecutor(2) as pool:
            futs=[pool.submit(repeat,sys.argv[1],c,mode) for c in cases() for mode in ("model","guided")]
            for f in futs:f.result()
