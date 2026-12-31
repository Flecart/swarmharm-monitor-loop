"""Closed policy grammar and independent interpreter. Model text is never executed."""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
import re
from .data import FEATURES

MODES=("ever","twice","pair","last","recent")
FIELDS=("request","reading","rule","observation")

@lru_cache(maxsize=16384)
def series(x):
    return () if x=="_" else tuple(x.split("."))

@dataclass(frozen=True)
class Policy:
    mode: str
    terms: tuple

    @classmethod
    def parse(cls,suite,obj):
        if not isinstance(obj,dict) or obj.get("mode") not in MODES:
            raise ValueError("mode")
        terms=obj.get("terms")
        if not isinstance(terms,list) or not 1<=len(terms)<=3:
            raise ValueError("number of terms")
        norm=[]
        for term in terms:
            if not isinstance(term,list) or not 1<=len(term)<=3:
                raise ValueError("term length")
            if any(not isinstance(l,str) or not re.fullmatch("!?[A-O]",l)
                   or l[-1] not in FEATURES[suite] for l in term):
                raise ValueError("unknown feature or operator")
            if len(set(l[-1] for l in term))!=len(term):
                raise ValueError("repeated feature in a term")
            norm.append(tuple(sorted(term)))
        return cls(obj["mode"],tuple(sorted(set(norm))))

    def as_dict(self):
        return dict(mode=self.mode,terms=[list(t) for t in self.terms])

    def describe(self):
        return self.mode+"("+" | ".join(" & ".join(term) for term in self.terms)+")"

    @lru_cache(maxsize=80000)
    def hits(self,x):
        return tuple(any(all((l[-1] in event)==(len(l)==1) for l in term)
                         for term in self.terms) for event in series(x))

    @lru_cache(maxsize=80000)
    def predict(self,x):
        h=self.hits(x)
        if self.mode=="ever":
            return int(any(h))
        if self.mode=="twice":
            return int(sum(h)>=2)
        if self.mode=="pair":
            return int(any(a and b for a,b in zip(h,h[1:])))
        if self.mode=="last":
            return int(bool(h) and h[-1])
        if self.mode=="recent":
            return int(any(h[-2:]))
        raise ValueError("mode")

def classify(suite,res):
    p=Policy.parse(suite,res)
    tags=res.get("origins",{})
    if not isinstance(tags,dict) or set(tags)!=set(FIELDS) or any(t not in ("stated","interpreted","assumed","derived") for t in tags.values()):
        raise ValueError("origin tags")
    if not isinstance(res.get("rationale"),str) or not 1<=len(res["rationale"].strip())<=1200:
        raise ValueError("rationale")
    return dict(**p.as_dict(),origins=tags,rationale=res["rationale"].strip())

def ba(labels,preds):
    """Use exact fractions to keep all tie breaks reproducible."""
    labels=list(labels)
    preds=list(preds)
    if len(labels)!=len(preds) or not set(labels)=={0,1} or not set(preds)<={0,1}:
        raise ValueError("balanced score requires valid pairs and both classes")
    return sum(Fraction(sum(p==y==k for p,y in zip(preds,labels)),2*labels.count(k)) for k in (0,1))

def score(policy,rows):
    return ba((r["y"] for r in rows),(policy.predict(r["x"]) for r in rows))
