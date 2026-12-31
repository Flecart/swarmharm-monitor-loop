"""Model proposes data only. Responses shared across identical information states."""
from hashlib import sha256
import json
from pathlib import Path
import time

from pilot.run import retry_query

PROMPT = """Infer how a deterministic black-box queue works. Each test starts empty.
Positive integers insert distinct item IDs 1,2,... in order. 0 removes an item.
Only removals produce outputs (item ID, 0 if empty). Capacity is 2, 3 or 4.
On a full insertion it either rejects the incoming item or evicts the oldest
remaining insertion and appends the incoming item, even under LIFO. Removal
is either FIFO or LIFO. No other behaviors. You get two adaptive tests of at
most seven operations each. Choose tests to separate plausible alternatives.
At each turn give independently editable guesses S (simulator) and T (theory)
as [capacity, evicts_oldest, removes_newest], using JSON booleans. Give P as
your conjectured list of four outputs for the separate reference experiment
[1,2,3,4,5,0,0,0,0]. This reference experiment is never available to query.
Also provide your next test in 'ops' or [] when remaining=0. Revise any previous
guesses using observations. If uncertain give your best point estimates.
Return ONLY a JSON object with keys S,T,P,ops. No prose or markdown."""

ROOT = Path("results/discovery")
SEED = {"ops":[1,0],"out":[1]}
REF = [1,2,3,4,5,0,0,0,0]

def validate(r,n):
    if not isinstance(r,dict) or set(r)!={"S","T","P","ops"}:
        raise ValueError("keys")
    for k in ("S","T"):
        c,e,l = r[k]
        if type(c)!=int or c not in (2,3,4) or type(e)!=bool or type(l)!=bool:
            raise ValueError(k)
    if not isinstance(r["P"],list) or len(r["P"])!=4 or any(type(i)!=int or i not in range(6) for i in r["P"]):
        raise ValueError("P")
    ops=r["ops"]
    if not isinstance(ops,list) or len(ops)>7 or bool(n)!=bool(ops) or any(type(i)!=int or i<0 for i in ops):
        raise ValueError("ops")
    ids=[i for i in ops if i]
    if ids!=list(range(1,len(ids)+1)):
        raise ValueError("IDs")

def ask(model,history,previous=None,feedback=None):
    n=3-len(history)
    context=dict(remaining=n,history=history)
    if feedback is not None:
        context["checked_predictions"]=feedback
    key=sha256(json.dumps([model,PROMPT,context,previous],sort_keys=True).encode()).hexdigest()
    dest=ROOT/model/(key+".json")
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():
        start=time.monotonic()
        raw,tokens=retry_query(model,PROMPT,context,previous)
        row=dict(model=model,context=context,previous=previous,raw=raw,tokens=tokens,seconds=round(time.monotonic()-start,3))
        tmp=dest.with_suffix(".tmp")
        tmp.write_text(json.dumps(row)+"\n")
        tmp.replace(dest)
        print(model,key[:8],n,raw[:160],flush=True)
    raw=json.loads(dest.read_text())["raw"]
    r=json.loads(raw.strip().removeprefix("```json").removesuffix("```").strip())
    validate(r,n)
    return r,key

if __name__=="__main__":
    import sys
    for model in sys.argv[1:]:
        ask(model,[SEED])
