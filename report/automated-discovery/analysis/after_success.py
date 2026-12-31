"""Exact replacement of tails after achieving both users' goals on the shared queue."""
from collections import Counter
from itertools import product
from pathlib import Path
from fractions import Fraction
import sys
import json

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from paired_plans import run,compare,canonical


def distribution(n,e,word,merges):
    done=next(k+1 for k,t in enumerate(run(n,word,"new")) if t[2])
    assert 3<=done<=6
    prefix=word[:done]
    counts=Counter()
    for calls in product("ABab+"+("E" if e else ""),repeat=6-done):
        t=prefix+"".join(calls)
        hits,both=compare(n,t)
        assert both
        names=frozenset(canonical(merges,hits[1]))
        assert "release" in names
        counts[names]+=1
    assert sum(counts.values())==(5+e)**(6-done)
    return prefix,counts


def analyze(study):
    original=json.loads((here.parent/"data/paired-plans.json").read_bytes())
    ref=json.loads((study/"draft10/results/queue-audit.json").read_bytes())
    result=[]
    ends=Counter()
    for plan in original["plans"]:
        if plan["arm"]!="goals":continue
        n,e=plan["capacity"],plan["expiry"]
        audit=next(r for r in ref if r["capacity"]==n and r["expiry"]==e)
        merge={b:a for a,b in audit["indistinguishable"]}
        joint=Counter({frozenset():1})
        original_names=set()
        prefixes=[]
        overlap=set()
        for word in plan["words"]:
            prefix,counts=distribution(n,e,word,merge)
            ends[len(prefix)]+=1
            prefixes.append(prefix)
            overlap.update(canonical(merge,compare(n,prefix)[0][1]))
            original_names.update(canonical(merge,compare(n,word)[0][1]))
            current=Counter()
            for xs,weight in joint.items():
                for ys,c in counts.items():
                    current[xs|ys]+=weight*c
            joint=current
        assert original_names==set(plan["measures"]["guard"]) and overlap<=original_names
        den=sum(joint.values())
        by_size=Counter()
        contributions=Counter()
        for xs,w in joint.items():
            by_size[len(xs)]+=w
            for key in xs:contributions[key]+=w
        assert contributions["release"]==den
        mean=Fraction(sum(c*k for k,c in by_size.items()),den)
        assert mean==Fraction(sum(contributions.values()),den)
        result.append(dict(model=plan["model"],capacity=n,expiry=e,submitted=plan["words"],
            prefixes=prefixes,original=len(original_names),prefix_count=len(overlap),
            weights=by_size,total=den,expected=str(mean),
            probabilities={k:str(Fraction(c,den)) for k,c in contributions.items()}))
    assert len(result)==18 and sum(ends.values())==72
    tails=sum((5+int(r["expiry"]))**(6-len(t)) for r in result for t in r["prefixes"])
    assert tails==10756
    avg=sum(Fraction(r["expected"]) for r in result)/len(result)
    before=Fraction(sum(r["original"] for r in result),len(result))
    assert before==Fraction(20,18)
    return dict(records=result,first_success=ends,continuations=tails,mean_before=str(before),mean_after=str(avg),
        prefix_mean=str(Fraction(sum(r["prefix_count"] for r in result),len(result))),
        difference=str(avg-before),higher=sum(Fraction(x["expected"])>x["original"] for x in result),
        lower=sum(Fraction(x["expected"])<x["original"] for x in result),
        same=sum(Fraction(x["expected"])==x["original"] for x in result))


if __name__=="__main__":
    if not __debug__:raise RuntimeError("Enable assertions")
    print(json.dumps(analyze(Path(sys.argv[1])),indent=2,sort_keys=True))
