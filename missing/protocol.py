"""Public instruments. No per-variant code or answers in model-visible state."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from missing.gateway import ask,MODELS
from missing.probes import probes,data
from missing.targets import cases

INITIAL={
    "queue":dict(init={"q":[]},step={"q":"q + [x] if x > 0 else tail(q)","out":"0 if x > 0 else head(q)"}),
    "inventory":dict(init={"n":3},step={"n":"n+1 if x==1 else max(0,n-1) if x==0 else n",
                                        "out":"n+1 if x==1 else max(0,n-1) if x==0 else n"})}
PROPS={"queue":"len(q) >= 0","inventory":"n >= 0"}
ENCODE={"queue":{"A":1,"B":2,"C":3,"-":0},"inventory":{"+":1,"-":0,"r":2,"c":3,".":4}}
from missing import expansion
INITIAL.update(expansion.INITIAL)
PROPS.update(expansion.PROPS)
ENCODE.update(expansion.ENCODE)
ARMS={"full":"STP","fixedS":"TP","fixedT":"SP","fixedP":"ST","invariant":"P","plain":"S"}
GRAMMAR="""You infer a deterministic transition system. The initial explanation may omit hidden
variables or operations. Use every observed input-output pair. Infer the simplest plausible
mechanism that also generalizes to longer tests. You can invent new persistent integer or
list-of-integers registers; no menu of candidate behaviors is provided. Keep all initial register
names, types and reset values. The test resets once, before its first symbol.
S is a simulator. T is a theory with the SAME executable syntax, compiled to Lean.
Each program is {"init":{"n":3,...},"step":{"n":"...","out":"...",...}}.
Use every register exactly once in step plus out (an integer). All expressions are strings
in a restricted Python syntax; every update and out reads OLD registers and current integer x.
Register names are 1-12 lowercase letters (not x, out, or function names), at most 8 registers.
Only: integer literals, list literals [x,1], + (ints or concatenate lists), integer -, % with
positive literal modulus, comparisons == != < > <= >= (no chains), boolean and/or/not,
conditional 'a if condition else b', len(q), head(q) (0 if empty), tail(q) ([] if empty),
low(q) (minimum or 0 if empty), drop(q,i) removes first occurrence of i if present,
count(q,i), contains(q,i), min(a,b) and max(a,b) for two integers. No indexing, slicing,
comprehensions, multiplication, assignments, functions or other syntax. Use explicit boolean
conditions. No intermediate names. All list elements integers. Avoid unnecessary registers.
P is a boolean invariant expression string about T registers, including the initial state.
Use a meaningful specific constraint that could be falsified. P cannot use x or out.
Provide only the editable fields. Frozen heads must stay unchanged, even if they are wrong.
Optimize the editable heads to predict the target even when that conflicts with a frozen head.
If S and T both editable and identical, give T as the string "S".
Return a JSON object ONLY with the requested keys plus 'hypothesis' (one short sentence)
and 'test' (one new experiment string of 1-12 legal symbols to distinguish plausible alternatives).
No markdown."""
PLAIN=GRAMMAR.split("S is a simulator.")[0]+"""Propose a natural language hypothesis and express it as a simulator S for scoring.
"""+GRAMMAR[GRAMMAR.index("Each program"):GRAMMAR.index("P is a boolean")]+"""Return a JSON object ONLY with keys 'hypothesis' (a short natural language description),
'S' (the program) and 'test' (one new experiment string of 1-12 legal symbols to distinguish
plausible alternatives). No markdown."""

def inputs(model,c,arm,seed_only=False):
    d=data(c)
    f=c.family
    d.update(encoding=ENCODE[f],initial={"S":INITIAL[f]},editable=list(ARMS[arm]))
    if arm!="plain":
        d["initial"].update(T=INITIAL[f],P=PROPS[f])
    if not seed_only:
        tests,_=probes(model,c)
        d.update(observations={x:c.run(x) for x in tests})
    return d

def first(model,c,arm,seed_only=False):
    return ask(model,PLAIN if arm=="plain" else GRAMMAR,inputs(model,c,arm,seed_only))

def collect(model):
    tasks=[(c,"full",True) for c in cases()[::3]]
    tasks.extend((c,arm,False) for arm in ARMS for c in cases())
    with ThreadPoolExecutor(2) as pool:
        futures=[pool.submit(first,model,c,arm,seed) for c,arm,seed in tasks]
        for fut in as_completed(futures):
            fut.result()

if __name__=="__main__":
    import sys
    collect(sys.argv[1])
