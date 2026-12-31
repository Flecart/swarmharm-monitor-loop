"""Use the same prompt and grammar, unchanged, on four further families."""
from concurrent.futures import ThreadPoolExecutor
import os
import sys
from missing.expansion import cases
from missing.gateway import MODELS
from missing.inference import initial

def collect_expansion(model):
    with ThreadPoolExecutor(2) as pool:
        futures=[pool.submit(initial,model,c,arm) for arm in ("full","plain") for c in cases()]
        for future in futures:
            future.result()

def score():
    os.environ["OFFLINE"]="1"
    from missing.score import collect,certify,save
    rows,jobs=[],[]
    for model in MODELS:
        r,j=collect(model,cases(),["full","plain"])
        rows+=r
        jobs+=j
    save(certify(rows,jobs,"expansion"),"expansion")

if __name__=="__main__":
    if sys.argv[1]=="score":
        score()
    else:
        collect_expansion(sys.argv[1])
