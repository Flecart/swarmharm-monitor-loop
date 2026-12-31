"""Exploratory paired cross-model selection on cached hypotheses.

Both directions of each pair are evaluated. Never select by test-set score.
"""
from itertools import permutations
import json
import os
from missing.gateway import ROOT,MODELS
from missing.targets import cases
from missing.crossover import learn
from missing.probes import probes
from missing.language import Machine
from missing.active import select
from missing.formal import verify_batch,generate
from missing.score import measure


def plans():
    """Use only the original observations and programs to choose probes."""
    rows,jobs=[],[]
    for provider in MODELS:
        for c in cases():
            seen=list(c.seed)+probes(provider,c)[0]
            history={x:c.run(x) for x in seen}
            proposals={m:learn(m,provider,c) for m in MODELS}
            for first,second in permutations(MODELS,2):
                if first!=provider: # one incumbent for each query provider
                    continue
                a,b=(proposals[m]["response"] for m in (first,second))
                machines=[Machine(c.family,a["S"]),Machine(c.family,b["T"])]
                tests=select(c.family,history,b,a)
                for j,(machine,program,prop) in enumerate(zip(machines,[a["S"],b["T"]],
                        [a["P"] if a["S"]==a["T"] else "0 == 0",b["P"]])):
                    jobs.append((program,prop,{x:machine(x) for x in [*history,*tests.values()]},c.family))
                rows.append(dict(case=c.id,first=first,second=second,tests=tests,
                                 observed_errors=[sum(machine(x)!=y for x,y in history.items()) for machine in machines],
                                 predictions={mode:[machine(x) for machine in machines] for mode,x in tests.items()}))
    return rows,jobs

def run():
    os.environ["OFFLINE"]="1"
    rows,jobs=plans()
    checks=verify_batch(jobs)
    if not all(r["valid"] and r["predictions"] for r in checks):
        raise ValueError([r for r in checks if not r["valid"] or not r["predictions"]][:1])
    targets={c.id:c for c in cases()}
    for i,r in enumerate(rows):
        r["hashes"]=[v["source_sha256"] for v in checks[2*i:2*i+2]]
        c=targets[r["case"]]
        errors=r["observed_errors"]
        r["choice"]={"initial":0,"training":int(errors[1]<errors[0])}
        for mode,x in r["tests"].items():
            losses=[e+int(pred!=c.run(x)) for e,pred in zip(errors,r["predictions"][mode])]
            r["choice"][mode]=int(losses[1]<losses[0])
        programs=[jobs[2*i+j][0] for j in range(2)]
        exact=[measure(c,Machine(c.family,p),[])["exact"] for p in programs]
        r["scores"]={k:exact[j] for k,j in r["choice"].items()}
    (ROOT/"paired.json").write_text(json.dumps(rows,indent=2)+"\n")
    (ROOT/"paired.lean").write_text(generate(jobs))
    for k in rows[0]["scores"]:
        print(k,sum(r["scores"][k] for r in rows),sum(r["choice"][k] for r in rows))

if __name__=="__main__":
    run()
