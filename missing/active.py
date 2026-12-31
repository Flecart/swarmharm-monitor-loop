"""One more experiment, chosen without querying the hidden target in search."""
from itertools import product,islice
from random import Random
from hashlib import sha256
from pathlib import Path
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from missing.gateway import ROOT,ask
from missing.probes import ALPHABET,probes
from missing.protocol import GRAMMAR,inputs,PROPS,ARMS
from missing.inference import initial,challenge,infer
from missing.language import Machine
from missing.formal import verify_batch,generate
from missing.targets import cases

STRATEGIES=("model","random","guided")
LOCK=Lock()
PROMPT=GRAMMAR+"""
Revise your three editable heads using the extra observation. The alternative is a conjecture,
not ground truth. Lean independently checked both sets of predictions under their respective
theories before this experiment. 'invariant_failure' is the first tested prefix violating your P
or null when none did. Return your best general explanation even if the data remain ambiguous."""

def legal(test,alphabet):
    return isinstance(test,str) and 1<=len(test)<=12 and set(test)<=set(alphabet)

def select(family,history,rival,response):
    alphabet=ALPHABET[family]
    proposal=response["test"]
    if not legal(proposal,alphabet):
        raise ValueError(f"invalid proposal {proposal!r}")
    n=len(proposal)
    seed=sha256(json.dumps(history,sort_keys=True).encode()).hexdigest()
    rng=Random(seed)
    def draw():
        return "".join(rng.choices(alphabet,k=n))
    random_test=draw()
    pool=[proposal,random_test]
    if legal(rival["test"],alphabet):
        pool.append((rival["test"]+draw())[:n])
    if len(alphabet)**n<=2048:
        pool.extend(map("".join,product(alphabet,repeat=n)))
    else:
        pool.extend(draw() for _ in range(2048))
    a,b=[Machine(family,program) for program in (response["T"],rival["T"])]
    def score(x):
        return sum(i!=j for i,j in zip(a(x),b(x)))
    guided=max(dict.fromkeys(pool),key=score)
    return dict(model=proposal,random=random_test,guided=guided)

def plans(model,c):
    primary=initial(model,c,"full")
    r=primary["response"]
    rival=challenge(model,c,r)
    if "error" in rival:
        raise ValueError(rival)
    ctx=inputs(model,c,"full")
    visible={**ctx["seed"],**ctx["observations"]}
    choices=select(c.family,visible,rival,r)
    a=Machine(c.family,r["T"],r["P"])
    b=Machine(c.family,rival["T"])
    jobs=[]
    # Neither the target nor another strategy's answer is used for these predictions.
    for name,x in choices.items():
        ks=list(visible)+[x]
        jobs.extend([(r["T"],r["P"],{k:a(k) for k in ks},c.family),
                     (rival["T"],PROPS[c.family],{k:b(k) for k in ks},c.family)])
    with LOCK:
        checks=verify_batch(jobs)
    if not all(j["valid"] and j["predictions"] for j in checks):
        raise ValueError(checks)
    result={}
    for i,(name,x) in enumerate(choices.items()):
        pred=[a(x),b(x)]
        context=dict(ctx,prior=r,alternative=rival["T"],predicted=pred,
                     invariant_failure=checks[i*2]["counterexample"])
        context["observations"]=dict(ctx["observations"])
        context["observations"][x]=c.run(x)
        context["additional_test"]=x
        result[name]=dict(context=context,checks=checks[2*i:2*i+2],
                          challenger_keys=rival["keys"],primary_keys=primary["keys"])
    return result

def follow(model,c):
    plan=plans(model,c)
    for name in STRATEGIES:
        context=plan[name]["context"]
        answer=infer(model,c.family,"full",context,ask(model,PROMPT,context),PROMPT)
        plan[name]["answer"]=answer
        print("revised",model,c.id,name,context["additional_test"],flush=True)
    return plan

def run(model):
    with ThreadPoolExecutor(2) as pool:
        futures=[pool.submit(follow,model,c) for c in cases()]
        results={c.id:f.result() for c,f in zip(cases(),futures)}
    (ROOT/(model+"-active.json")).write_text(json.dumps(results,indent=2)+"\n")

if __name__=="__main__":
    run(sys.argv[1])
