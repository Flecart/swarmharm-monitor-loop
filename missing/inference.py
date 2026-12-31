"""Decode predictions without reading any hidden evaluation strings."""
from missing.language import Machine,require
from missing.protocol import INITIAL,PROPS,ARMS,PLAIN,GRAMMAR,inputs,first
from missing.gateway import parse,ask

def decode(raw,family,arm,visible):
    r=parse(raw)
    require(isinstance(r,dict) and set(ARMS[arm])<=r.keys(),"missing editable field")
    require(isinstance(r.get("hypothesis"),str),"missing hypothesis")
    # Ignore any attempt to update a locked head.
    s=r["S"] if "S" in ARMS[arm] else INITIAL[family]
    t=r["T"] if "T" in ARMS[arm] else INITIAL[family]
    if t=="S": t=s
    prop=r["P"] if "P" in ARMS[arm] else PROPS[family]
    require(type(prop)==str,"P must be a boolean expression string")
    sim=Machine(family,s)
    theory=Machine(family,t,prop)
    for x in visible:
        sim(x)
        theory(x)
    return dict(S=s,T=t,P=prop,hypothesis=r["hypothesis"],test=r.get("test",""))

def infer(model,family,arm,context,request,prompt=None):
    key,raw=request
    history=[]
    for attempt in range(2):
        history.append(key)
        try:
            r=decode(raw,family,arm,{**context["seed"],**context.get("observations",{})})
            return dict(response=r,keys=history)
        except (SyntaxError,ValueError,TypeError,KeyError,RecursionError) as err:
            if attempt:
                return dict(error=str(err)[:160],keys=history)
            repair=dict(context,format_error=str(err)[:180],invalid_response=raw,
                        instruction="Correct the formatting or program syntax. Return the complete JSON object.")
            key,raw=ask(model,prompt or (PLAIN if arm=="plain" else GRAMMAR),repair)
    raise RuntimeError()

def initial(model,c,arm):
    seed=arm=="oneshot"
    if seed: arm="full"
    context=inputs(model,c,arm,seed)
    return infer(model,c.family,arm,context,first(model,c,arm,seed))

ALTERNATIVE=GRAMMAR+"""
Your role is to challenge an existing explanation. Supply a DIFFERENT plausible theory T
that also fits the observations. Look for an untested dependence on history. If the incumbent
already disagrees with some observations, explain them better. Propose a short distinguishing
test. Return only T, hypothesis and test. Give T explicitly as a program."""
def challenge(model,c,incumbent):
    context=inputs(model,c,"full")
    context["editable"]=["T"]
    context["incumbent"]=incumbent
    key,raw=ask(model,ALTERNATIVE,context)
    keys=[]
    for attempt in range(2):
        keys.append(key)
        try:
            r=parse(raw)
            machine=Machine(c.family,r["T"])
            for x in context["observations"]: machine(x)
            return dict(T=r["T"],test=r.get("test",""),keys=keys)
        except (SyntaxError,ValueError,TypeError,KeyError,RecursionError) as err:
            if attempt: return dict(error=str(err)[:160],keys=keys)
            key,raw=ask(model,ALTERNATIVE,dict(context,format_error=str(err)[:180],invalid_response=raw))
