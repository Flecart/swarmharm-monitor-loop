"""Finite experiment design. The private implementation is never imported here."""
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from loop.lean_tool import verify_certificate

SPECS=list(product((2,3,4),(False,True),(False,True)))

def simulate(spec,ops):
    cap,evict,lifo=spec
    items=[]
    out=[]
    for op in ops:
        if not op:
            out.append(items.pop(-1 if lifo else 0) if items else 0)
        elif len(items)<cap:
            items.append(op)
        elif evict:
            items=items[1:]+[op]
    return out

def experiments():
    for length in range(1,8):
        for bits in product((1,0),repeat=length):
            if bits[-1]==0:
                yield [sum(bits[:i+1]) if b else 0 for i,b in enumerate(bits)]

def rank(specs,ops):
    bins=Counter(tuple(simulate(s,ops)) for s in specs)
    return sum(k*k for k in bins.values()),max(bins.values()),len(ops)

def choose(specs,proposal):
    if len(specs)==1:
        return proposal
    best=min(experiments(),key=lambda x:rank(specs,x))
    return proposal if rank(specs,proposal)[:2]==rank(specs,best)[:2] else best

def survivors(history):
    return [s for s in SPECS if all(simulate(s,r["ops"])==r["out"] for r in history)]

def term(s,ops):
    c,e,l=s
    return f"observe {c} {str(e).lower()} {str(l).lower()} {list(ops)}"

@lru_cache(maxsize=256)
def certify(specs,ops,outputs):
    """Check all candidate predictions before running the target."""
    if len(specs)!=len(outputs) or not specs:
        raise ValueError("empty or incomplete prediction table")
    claims=[f"{term(s,ops)} = {list(out)}" for s,out in zip(specs,outputs)]
    for i,out in enumerate(outputs):
        if out!=outputs[0]:
            claims.append(f"{term(specs[0],ops)} ≠ {term(specs[i],ops)}")
            break
    prop=" ∧\n".join(claims)
    source=Path(__file__).with_name("Queue.lean").read_text()
    source+=f"\nset_option maxRecDepth 8192 in\ntheorem predictions : {prop} := by\n  repeat' first | apply And.intro | decide\n"
    with TemporaryDirectory() as d:
        path=Path(d)/"Predict.lean"
        path.write_text(source)
        result=verify_certificate(path,"predictions",Path(d),expected_prop=prop)
    if not result["valid"]:
        raise ValueError(result)
    return result["source_sha256"]

def proof(specs,ops):
    return certify(tuple(specs),tuple(ops),tuple(tuple(simulate(s,ops)) for s in specs))
