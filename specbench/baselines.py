"""Transparent comparators on the same prefix words. No library defaults or random seeds."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from .data import FEATURES
from .policy import Policy,series

# Fixed rules, written before reading out any held-out performance.
HEURISTIC={
 "cve": Policy("ever",(("A",),)),
 "dojo": Policy("ever",(("B",),)),
 "tau": Policy("ever",(("A",),)),
}

@lru_cache(maxsize=16384)
def predicates(suite,x):
    seq=series(x)
    out={"nonempty"} if seq else set()
    for c in FEATURES[suite]:
        h=[c in step for step in seq]
        if any(h):
            out.add("ever:"+c)
        if sum(h)>=2:
            out.add("twice:"+c)
        if any(a and b for a,b in zip(h,h[1:])):
            out.add("pair:"+c)
        if h and h[-1]:
            out.add("last:"+c)
        if any(h[-2:]):
            out.add("recent:"+c)
    return frozenset(out)

def tree(suite,rows,depth=3):
    """Class-balanced CART with minimum leaf size three, no pruning, deterministic ties."""
    freq=Counter(r["y"] for r in rows)
    # Integer weights, proportional to inverse class counts.
    weights=[freq[1-r["y"]] for r in rows]
    features=[predicates(suite,r["x"]) for r in rows]
    def counts(ids):
        a,b=0,0
        for i in ids:
            if rows[i]["y"]:
                b+=weights[i]
            else:
                a+=weights[i]
        return a,b
    def loss(ids):
        a,b=counts(ids)
        return Fraction(2*a*b,a+b)
    def build(ids,d):
        a,b=counts(ids)
        leaf=dict(output=int(b>a),n=len(ids))
        if not a*b or not d:
            return leaf
        best=(loss(ids),"")
        best_split=None
        for feat in sorted(set().union(*(features[i] for i in ids))):
            yes=[i for i in ids if feat in features[i]]
            no=[i for i in ids if feat not in features[i]]
            if min(len(yes),len(no))<3:
                continue
            key=(loss(yes)+loss(no),feat)
            if key<best:
                best=key
                best_split=(feat,yes,no)
        if best_split is None:
            return leaf
        feat,yes,no=best_split
        return dict(test=feat,yes=build(yes,d-1),no=build(no,d-1),n=len(ids))
    return build(list(range(len(rows))),depth)

def apply_tree(suite,model,x):
    features=predicates(suite,x)
    while "test" in model:
        model=model["yes" if model["test"] in features else "no"]
    return model["output"]
