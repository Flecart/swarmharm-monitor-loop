"""Direct text-only prediction on one evaluation input per operation mix."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import sys
from missing.probes import probes,data
from missing.gateway import ask,parse,ROOT,MODELS
from missing.inference import initial
from missing.language import Machine
from missing.targets import cases

PROMPT="""Infer the behavior of a resettable deterministic system from its input-output
examples. The initial explanation may omit hidden state and rules. Reason in natural language.
Predict every output in each new test, one integer per character. Give JSON only with keys
'hypothesis' (one sentence), 'outputs' (a list of five lists of integers in test order).
No code, markup, or other fields. All tests begin at reset."""

def direct(m,c):
    words=c.heldout()[::10]
    d=dict(data(c),observations={x:c.run(x) for x in probes(m,c)[0]},tests=words)
    key,raw=ask(m,PROMPT,d,4096)
    keys=[key]
    for i in range(2):
        try:
            predictions=parse(raw)["outputs"]
            if (isinstance(predictions,list) and len(predictions)==len(words) and
                all(type(p)==list and len(p)==len(x) and all(type(n)==int for n in p)
                    for x,p in zip(words,predictions))):
                return keys,predictions
        except (ValueError,TypeError,KeyError):
            pass
        if not i:
            key,raw=ask(m,PROMPT,dict(d,invalid_response=raw,
                expected_lengths=list(map(len,words)),error="Correct JSON and lengths."),4096)
            keys.append(key)
    return keys,None

def score():
    os.environ["OFFLINE"]="1"
    rows=[]
    for m in MODELS:
        for c in cases():
            keys,preds=direct(m,c)
            words=c.heldout()[::10]
            truth=[c.run(x) for x in words]
            row=dict(model=m,case=c.id,keys=keys,valid=preds is not None,
                     direct=sum(y==z for y,z in zip(truth,preds or [])))
            for arm in ("full","plain"):
                a=initial(m,c,arm)
                if "response" in a:
                    machine=Machine(c.family,a["response"]["S"])
                    row[arm]=sum(machine(x)==y for x,y in zip(words,truth))
                else:row[arm]=0
            rows.append(row)
    (ROOT/"direct.json").write_text(json.dumps(rows,indent=2)+"\n")
    for m in MODELS:
        print(m,{a:sum(r[a] for r in rows if r["model"]==m) for a in ("valid","direct","plain","full")})

if __name__=="__main__":
    if sys.argv[1]=="score":
        score()
    else:
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(lambda c:direct(sys.argv[1],c),cases()))
