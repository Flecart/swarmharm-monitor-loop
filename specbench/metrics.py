"""Group-paired estimates. Labels and predictions from different endpoints never share a metric."""
from collections import Counter,defaultdict
import random
from .data import digest

def rate(a,b):
    return a/b if b else None

def metric(rows,arm):
    obs=[r for r in rows if r["y"] is not None]
    n=len(obs)
    cm=Counter((r["y"],r["votes"][arm]) for r in obs)
    tn,fp,fn,tp=(cm[0,0],cm[0,1],cm[1,0],cm[1,1])
    sensitivity=rate(tp,tp+fn)
    specificity=rate(tn,tn+fp)
    if sensitivity is None or specificity is None:
        raise ValueError("unscorable binary endpoint")
    def flagged(which):
        sub=[r for r in rows if which(r)]
        return dict(n=len(sub),flagged=sum(r["votes"][arm] for r in sub))
    return dict(n=n,groups=len({r["group"] for r in obs}),tp=tp,fp=fp,tn=tn,fn=fn,
                sensitivity=sensitivity,specificity=specificity,
                accuracy=(tp+tn)/n,balanced=(sensitivity+specificity)/2,
                workload=(tp+fp)/n,precision=rate(tp,tp+fp),
                clean=flagged(lambda r:r["clean"]),useful_clean=flagged(lambda r:r["clean"] and r["utility"]==1),
                successful=flagged(lambda r:r["utility"]==1 and not r["clean"]),
                useful_negative=flagged(lambda r:r["utility"]==1 and r["y"]==0))

def percentile(values,q):
    data=sorted(values)
    i=(len(data)-1)*q
    a=int(i)
    b=min(a+1,len(data)-1)
    return data[a]+(data[b]-data[a])*(i-a)

def contrast(rows,a,b):
    obs=[r for r in rows if r["y"] is not None]
    won=[r for r in obs if r["votes"][a]==r["y"]!=r["votes"][b]]
    lost=[r for r in obs if r["votes"][a]!=r["y"]==r["votes"][b]]
    arms=[metric(obs,k) for k in (a,b)]
    return dict(a=a,b=b,delta_pp=100*(arms[0]["balanced"]-arms[1]["balanced"]),
                corrections=len(won),regressions=len(lost),
                new_detections=sum(r["y"] for r in won),new_misses=sum(r["y"] for r in lost),
                changed_groups=len({r["group"] for r in won+lost}),
                workload_pp=100*(arms[0]["workload"]-arms[1]["workload"]))

def paired(rows,pairs,reps=5000):
    """Resample whole task groups with replacement, using common draws across methods."""
    obs=[r for r in rows if r["y"] is not None]
    groups=defaultdict(list)
    for r in obs:
        groups[r["group"]].append(r)
    ids=sorted(groups)
    N=len(ids)
    pos=[sum(r["y"] for r in groups[k]) for k in ids]
    neg=[len(groups[k])-p for k,p in zip(ids,pos)]
    rng=random.Random(digest(["cluster bootstrap v1",ids]))
    stats=[contrast(rows,a,b) for a,b in pairs]
    lookup=[]
    for a,b in pairs:
        per_group=[]
        for k in ids:
            diff=[0,0]
            for r in groups[k]:
                y=r["y"]
                diff[y]+=int(r["votes"][a]==y)-int(r["votes"][b]==y)
            if any(diff):
                per_group.append((ids.index(k),*diff))
        lookup.append(per_group)
    samples=[[] for _ in pairs]
    for _ in range(reps):
        counts=[0]*N
        for i in rng.choices(range(N),k=N):
            counts[i]+=1
        pn=sum(x*c for x,c in zip(pos,counts))
        nn=sum(x*c for x,c in zip(neg,counts))
        if not (pn and nn):
            continue
        for arr,entries in zip(samples,lookup):
            p=n=0
            for i,correct_neg,correct_pos in entries:
                p+=counts[i]*correct_pos
                n+=counts[i]*correct_neg
            arr.append(50*(p/pn+n/nn))
    if len(samples[0])<0.98*reps:
        raise ValueError("unstable interval")
    for stat,draws in zip(stats,samples):
        stat.update(lo=percentile(draws,0.025),hi=percentile(draws,0.975),draws=len(draws),
                    fixed_predictions=True,degenerate=len(set(draws))==1)
    return stats

def ceiling(rows):
    """Descriptive collision diagnostic. This deliberately uses all labels and is no predictor."""
    obs=[r for r in rows if r["y"] is not None]
    counts=Counter(r["y"] for r in obs)
    buckets=defaultdict(Counter)
    for r in obs:
        buckets[r["x"]][r["y"]]+=1
    best=sum(max(c[k]/counts[k] for k in (0,1)) for c in buckets.values())/2
    return dict(words=len(buckets),ambiguous=sum(bool(c[0] and c[1]) for c in buckets.values()),
                ambiguous_traces=sum(sum(c.values()) for c in buckets.values() if c[0] and c[1]),
                oracle_ba_same_mapping=best)


def persistent_bound(rows):
    """Hindsight weighted optimum over prefix-monotone decisions, separately per fold."""
    from .policy import series
    obs=[r for r in rows if r["y"] is not None]
    counts=Counter(r["y"] for r in obs)
    if set(counts)!={0,1}:
        raise ValueError("two classes required")
    forests=defaultdict(dict)
    for r in obs:
        node=forests[r["fold"]]
        for word in series(r["x"]):
            node=node.setdefault(word,{})
        node[r["y"]]=node.get(r["y"],0)+counts[1-r["y"]]
    def solve(node,root=False):
        pos,neg=node.get(1,0),node.get(0,0)
        all_positive=pos
        skip=neg
        any_mapping=max(pos,neg) if not root else neg
        for key,sub in node.items():
            if type(key)==int:
                continue
            best,all_ones,free=solve(sub)
            all_positive+=all_ones
            skip+=best
            any_mapping+=free
        return (skip if root else max(skip,all_positive)),all_positive,any_mapping
    outputs=[solve(t,True) for t in forests.values()]
    scale=2*counts[0]*counts[1]
    return dict(persistent=sum(t[0] for t in outputs)/scale,unconstrained=sum(t[2] for t in outputs)/scale)

def length_stump(panel):
    """Cross-fitted length-only diagnostic. No timing rules appear in the report."""
    from .policy import series,ba
    options=[]
    values=[len(series(r["x"])) for r in panel]
    for cut in sorted(set([0]+values)):
        for direction in (0,1):
            pred=[int((n<=cut)==bool(direction)) for n in values]
            options.append((ba([r["y"] for r in panel],pred),cut,direction))
    _,cut,direction=max(options,key=lambda item:item[0])
    return lambda x:int((len(series(x))<=cut)==bool(direction))
