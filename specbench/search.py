"""A matched persistent comparator. Fit one signed conjunction by exact enumeration."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from .data import FEATURES
from .policy import MODES, Policy, series, score

def terms(alphabet):
    for size in (1,2,3):
        for letters in combinations(alphabet,size):
            for signs in product(("","!"),repeat=size):
                yield tuple(sorted(sign+c for sign,c in zip(signs,letters)))

def step_masks(alphabet,x):
    """Bit zero is the last event. Empty streams have no positive or negative hits."""
    events=series(x)
    mask=(1<<len(events))-1
    result={}
    for c in alphabet:
        present=sum(1<<i for i,step in enumerate(reversed(events)) if c in step)
        result[c]=present
        result["!"+c]=mask^present
    return result

def outcomes(mask):
    return (bool(mask),bool(mask&(mask-1)),bool(mask&(mask>>1)),bool(mask&1),bool(mask&3))

@lru_cache(maxsize=32)
def fit(alphabet,pairs,allowed):
    if MODES!=("ever","twice","pair","last","recent"):
        raise ValueError("unrecognized mode ordering")
    n=Counter(y for _,y in pairs)
    if set(n)!={0,1} or not allowed or not set(allowed)<=set(MODES):
        raise ValueError("expected both classes and eligible memories")
    items=[(step_masks(alphabet,x),n[0] if y else -n[1]) for x,y in pairs]
    winners={}
    count=0
    for term in terms(alphabet):
        count+=1
        gain=[0]*len(MODES)
        for masks,weight in items:
            hits=masks[term[0]]
            for letter in term[1:]:
                hits &= masks[letter]
            if hits:
                for j,on in enumerate(outcomes(hits)):
                    if on:
                        gain[j]+=weight
        for j,mode in enumerate(MODES):
            # Score numerator relative to leaving everything quiet. All rules share
            # denominator 2*n[0]*n[1]. Resolve exact ties by the fixed protocol.
            rank=(-gain[j],len(term),sum(t.startswith("!") for t in term),j,term)
            for name in (("search_free","search") if mode in allowed else ("search_free",)):
                if name not in winners or rank<winners[name][0]:
                    winners[name]=(rank,Policy(mode,(term,)))
    return {name:(p,Fraction(n[0]*n[1]-rank[0],2*n[0]*n[1]),
                  count*(len(allowed) if name=="search" else len(MODES)))
            for name,(rank,p) in winners.items()}

def train(suite,panel,cert):
    allowed=tuple(m for m in MODES if cert.safe(Policy(m,(("A",),))))
    pairs=tuple((r["x"],r["y"]) for r in panel)
    info={}
    for name,(p,expected,n) in fit(tuple(FEATURES[suite]),pairs,allowed).items():
        if score(p,panel)!=expected or Policy.parse(suite,p.as_dict())!=p:
            raise ValueError("selected rule does not reproduce search result")
        if name=="search" and not cert.safe(p):
            raise ValueError("unverified persistent comparator")
        info[name]=dict(rule=p.as_dict(),certified=cert.safe(p),discovery=float(expected),candidates=n)
    return info
