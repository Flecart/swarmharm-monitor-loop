"""Evaluator-only diagnostics. Never call this module from the model loop."""
import os
from itertools import product,combinations
import json
from missing.gateway import MODELS,ROOT
from missing.probes import ALPHABET,probes
from missing.inference import initial
from missing.targets import cases
from missing.expansion import cases as expansion
from missing.language import Machine
from missing.formal import verify_batch,generate

def first_difference(a,b,alphabet,depth):
    for n in range(1,depth+1):
        for xs in product(alphabet,repeat=n):
            x="".join(xs)
            if a(x)!=b(x):
                return x
    return None

def analyze(suite):
    rows=[]
    jobs=[]
    for model in MODELS:
        for c in suite:
            siblings=[z for z in suite if z.family==c.family]
            tests=c.seed+probes(model,c)[0]
            alternatives=[z.id for z in siblings if all(c.run(x)==z.run(x) for x in tests)]
            r=initial(model,c,"full")
            row=dict(model=model,case=c.id,indistinguishable=alternatives)
            if "response" in r:
                prog=r["response"]["T"]
                prop=r["response"]["P"]
                t=Machine(c.family,prog,prop)
                actual=[x for x in tests if t(x)!=c.run(x)]
                # Avoid deep search for perfect empirical fits. No absence of
                # a short witness is taken as proof of equivalence.
                failures=[x for x in c.heldout() if t(x)!=c.run(x)]
                row.update(observed_misses=actual,long_misses=len(failures))
                if failures or actual:
                    w=first_difference(t,c.run,ALPHABET[c.family],5)
                    if w is None:
                        w=min(failures+actual,key=len)
                    while w and t(w[:-1])!=c.run(w[:-1]):
                        w=w[:-1]
                    row.update(witness=w,prediction=t(w),target=c.run(w),index=len(jobs))
                    jobs.append((prog,prop,{w:c.run(w)},c.family))
            rows.append(row)
    checks=verify_batch(jobs)
    for r in rows:
        if "index" in r:
            check=checks[r["index"]]
            if not check["valid"] or check["predictions"]:
                raise ValueError(check)
            r["verification"]=check
    return rows,jobs

def main():
    os.environ["OFFLINE"]="1"
    suite=cases()+expansion()
    pairs=[]
    for a,b in combinations(suite,2):
        if a.family!=b.family:continue
        w=first_difference(a.run,b.run,ALPHABET[a.family],8)
        if w is None: raise ValueError((a.id,b.id))
        pairs.append(dict(pair=[a.id,b.id],witness=w,first=a.run(w),second=b.run(w)))
    rows,jobs=analyze(suite)
    (ROOT/"counterexamples.json").write_text(json.dumps(dict(pairs=pairs,learned=rows),indent=2)+"\n")
    (ROOT/"counterexamples.lean").write_text(generate(jobs))
    print(len(jobs),"refutations of a concrete trace match across",len(rows),"full models")
    for row in rows:
        if "witness" in row:
            print(row["model"],row["case"],row["witness"],row["prediction"],row["target"])
if __name__=="__main__":
    main()
