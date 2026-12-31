"""Independent finite-state replay and exact matched budgets on the two-user queue.
python3 -IB paired_plans.py EXTRACTED_FOLLOWUP_STUDY > paired-plans.json
No import of either study's transition function or counting routine.
"""
import json
from itertools import product
from pathlib import Path
from collections import Counter
from fractions import Fraction
import sys

SWITCHES=("foreign","insertion","empty","expiry","consume","distinct","release")
OPEN=tuple(k for k in SWITCHES if k not in ("foreign","release"))
PREVIOUS=("A+a","AaB","AbB")


def run(n,word,version,change=""):
    """Owners are encoded with two bits per item. An item has a unique ID.
    No observation includes these bits except the test for simultaneous claims.
    """
    foreign=(version!="loan")^(change=="foreign")
    release=(version=="loan")^(change=="release")
    q=tuple(range(1,n+1))
    new=n+1
    owners=[0]*(n+8)
    last=None
    shared=False
    out=[]
    for op in word:
        reply="fail"
        if op in "AB":
            if q:
                reply=q[0]
                q=q[1:]
                last=op.lower(),reply
                owners[reply] |= (1 if op=="A" else 2)
                if owners[reply]==3:shared=True
            elif change=="empty":
                last=None
        elif op=="+":
            if len(q)<n:
                reply="ok"
                q+=(new,)
                new+=1
                if change=="insertion":last=None
        elif op=="E":
            if q:
                q=q[1:]
                reply="ok"
                if change=="expiry":last=None
        elif last and (foreign or last[0]==op):
            if version!="old" and len(q)==n:
                if change!="distinct":reply="full"
                if change=="consume":last=None
            else:
                reply="ok"
                actor,item=last
                if release:
                    owners[item] &= ~(1 if actor=="a" else 2)
                    shared=3 in owners
                q=(item,)+q
                last=None
        out.append(((q,reply),shared,owners[1]==3))
    return out


def first_diff(left,right,joint=False):
    for i,(a,b) in enumerate(zip(left,right,strict=True)):
        if a[0]!=b[0] or (joint and a[1]!=b[1]):return i
    return len(left)


def compare(n,word):
    old=run(n,word,"old")
    new=run(n,word,"new")
    loan=run(n,word,"loan")
    assert not any(e[1] for e in loan)
    old_hits,new_hits,loan_hits={},{},{}
    until=first_diff(old,new)
    for k in SWITCHES:
        differs=first_diff(new,run(n,word,"new",k),k=="release")
        if differs<len(word):
            new_hits[k]=word[:differs+1]
            if differs<until:
                # The only change between the two releases is the overflow guard.
                assert differs<first_diff(old,new,k=="release")
                old_hits[k]=word[:differs+1]
        if k in OPEN:
            differs=first_diff(loan,run(n,word,"loan",k))
            if differs<len(word):loan_hits[k]=word[:differs+1]
    return (old_hits,new_hits,loan_hits),new[-1][2]


def canonical(merges,found):
    return {merges.get(k,k) for k in found}


def measures(triple,both,merges,known):
    old,new,loan=(canonical(merges,t) for t in triple)
    assert old<=new
    before,after,loan_known=known
    both_known=before|after
    return dict(record=old,guard=new,record_fresh=old-before,guard_fresh=new-after,
        record_common=old-both_known,guard_common=new-both_known,
        shared_fresh=(new&set(OPEN))-loan_known,loan_fresh=loan-loan_known,
        shared_items={"release"}&new,item_one={"1"} if both else set(),
        other=new-{"release"})


def exact(freq,total):
    # E distinct choices after four independent words, even if an individual
    # word distinguishes several policies at once.
    assert total>0
    return {name:sum((1-Fraction(total-count,total)**4 for count in hits.values()),Fraction())
        for name,hits in freq.items()}


def intersection_report(root):
    results=root/"draft10/results"
    get=lambda name:json.loads((results/(name+".json")).read_bytes())
    raw=get("queue")["rows"]
    ref=get("discovery")
    refs={(r["capacity"],r["expiry"],r["model"],r["arm"]):r for r in ref["by_case"]}
    second=get("loan-discovery")
    assert len(raw)==54==len(refs)
    cases=[]
    plans=[]
    uniform=[]
    strategy=[]
    def case_id(r):return r["capacity"],r["expiry"]
    def hit_summary(name):return {k:Counter() for k in name}
    for audit in get("queue-audit"):
        n,e=case_id(audit)
        abc="ABab+"+("E" if e else "")
        merges={b:a for a,b in audit["indistinguishable"]}
        extra=next(c for c in second["cases"] if case_id(c)==(n,e))
        known=[canonical(merges,z) for z in compare(n,"A+a")[0][:2]]
        c1,c2=[canonical(merges,set().union(*(compare(n,w)[0][i].keys() for w in PREVIOUS)))&set(OPEN)
            for i in [1,2]]
        assert c1==c2==set(extra["credited"])
        known.append(c1)
        fields=measures(({}, {}, {}),False,merges,known)
        frequencies=hit_summary(fields)
        constrained=hit_summary(fields)
        total=prefixed=0
        patterns=set()
        actual=Counter()
        for symbols in product(abc,repeat=6):
            word="".join(symbols)
            triple,succeed=compare(n,word)
            patterns.add(frozenset(triple[1]))
            actual.update(triple[1].keys())
            score=measures(triple,succeed,merges,known)
            control=word[:3] in ("AaB","BbA")
            if control:assert succeed
            total+=1
            prefixed+=int(control)
            for k,labels in score.items():
                frequencies[k].update(labels)
                if control:constrained[k].update(labels)
        assert prefixed==2*len(abc)**3 and total==len(abc)**6
        assert dict(actual)==audit["frequencies"]
        equivalent={(a,b) for a,b in product(actual,repeat=2) if a<b and
            all((a in pattern)==(b in pattern) for pattern in patterns)}
        assert equivalent==set(map(tuple,audit["indistinguishable"]))
        full=exact(frequencies,total)
        fixed=exact(constrained,prefixed)
        assert abs(float(full["guard"])-audit["random_expectation"])<1e-12
        uniform.append(full)
        strategy.append(fixed)
        cases.append(dict(capacity=n,expiry=e,words=total,prefix_words=prefixed,
            prior=[sorted(ks) for ks in known],uniform=frequencies,prefix=constrained))
        for row in raw:
            if case_id(row)!=(n,e):continue
            arm,model=row["arm"],row["model"]
            refrow=refs[n,e,model,arm]
            refloan=next(q for q in extra["plans"] if q["model"]==model and q["arm"]==arm)
            words=row["plan"]["value"]
            assert len(words)==4 and words==refloan["scripts"]
            assert all(len(w)==6 and set(w)<=set(abc) for w in words)
            all_hits=[{}, {}, {}]
            goals=0
            for i,word in enumerate(words):
                found,both=compare(n,word)
                goals+=int(both)
                for j,hits in enumerate(found):
                    for key,prefix in hits.items():
                        if key not in all_hits[j] or len(prefix)<len(all_hits[j][key]):
                            all_hits[j][key]=prefix
                    if j<2:
                        version=("record","apply")[j]
                        path=run(n,word,("old","new")[j])
                        actions=row[version]["runs"][i]
                        assert word==actions["script"]
                        for event,(observation,overlap,item) in zip(actions["events"],path,strict=True):
                            assert observation==(tuple(event["contents"]),event["reply"])
                            claims=event["claims"]
                            assert overlap==(len(claims)>len({id for _,id in claims}))
                            assert item==all([a,1] in claims for a in "AB")
            for j,name in enumerate(("record","apply")):
                assert all_hits[j]=={k:v["prefix"] for k,v in row[name]["choices"].items()}
            scored=measures(all_hits,bool(goals),merges,known)
            assert scored["record"]==set(refrow["record"]) and scored["guard"]==set(refrow["apply"])
            assert scored["shared_fresh"]==set(refloan["shared"]["fresh"])
            assert scored["loan_fresh"]==set(refloan["loan"]["fresh"])
            plans.append(dict(capacity=n,expiry=e,model=model,arm=arm,words=words,successes=goals,
                measures={k:sorted(v) for k,v in scored.items()},witnesses=all_hits))
    assert len(cases)==6 and len(plans)==54
    names=list(uniform[0])
    result={}
    for arm in ("claims","goals","random"):
        pool=[p for p in plans if p["arm"]==arm]
        counts={k:sum(len(p["measures"][k]) for p in pool) for k in names}
        counts["goal_scripts"]=sum(p["successes"] for p in pool)
        for k,r in (("guard","apply"),("record","record"),("guard_fresh","apply_after_replay"),
                    ("record_fresh","record_after_replay"),("shared_items","apply_overlap"),("item_one","apply_both")):
            assert counts[k]==ref[arm][r]
        for k in ("shared_fresh","loan_fresh"):assert counts[k]==second["summary"][arm][k]
        result[arm]=counts
    def aggregate(by_case):
        return {k:str(sum(p[k] for p in by_case)/len(by_case)) for k in names}
    return dict(means=dict(uniform=aggregate(uniform),prefix=aggregate(strategy)),
                cases=cases,plans=plans,totals=result)


if __name__=="__main__":
    if not __debug__:raise RuntimeError("Enable assertions")
    print(json.dumps(intersection_report(Path(sys.argv[1])),indent=2,sort_keys=True))
