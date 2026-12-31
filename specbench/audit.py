"""Independent arithmetic and state-history audit of supplied artifacts, without a network or prover."""
from collections import Counter
import csv
from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path
from .data import load,HERE,SUITES,FOLDS,split,digest
from .run import MODELS,REQUEST
from .verify import sha,checked
from .horizon import DIR,restricted
from .evaluate import OUT
from .release import logs,validate
from .analyze import read

def need(ok,message):
    if not ok:
        raise ValueError(message)

def independent_predict(rule,x):
    bits=[]
    for step in [] if x=="_" else x.split("."):
        found=False
        for conjunction in rule["terms"]:
            present={v for v in conjunction if not v.startswith("!")}
            absent={v[1:] for v in conjunction if v.startswith("!")}
            found |= present.issubset(set(step)) and absent.isdisjoint(set(step))
        bits.append("1" if found else "0")
    sequence="".join(bits)
    return int({"ever":"1" in sequence,"pair":"11" in sequence,"twice":sequence.count("1")>1,
                "last":sequence.endswith("1"),"recent":"1" in sequence[-2:]}[rule["mode"]])

def weighted(rows,predict):
    n=Counter(r["y"] for r in rows)
    hit=Counter(r["y"] for r in rows if predict(r["x"])==r["y"])
    return (Fraction(hit[1],n[1])+Fraction(hit[0],n[0]))/2

@lru_cache(maxsize=30)
def split_at(suite,f,horizon):
    return split(restricted() if horizon else load(suite),f)

def ledger(path,cert):
    h=read(path)
    events=h["events"]
    suite,model,which,_,_=h["scope"].split("/")
    f=int(which[4:])
    panel,val,_=split_at(suite,f,DIR in path.parents)
    timed=HERE/"timing" in path.parents
    if timed:
        from .timing import development
        _,panel,val=development(f)
    need([e["seq"] for e in events]==list(range(len(events))),"sequence gap")
    claims={e["id"]:e for e in events if e["kind"]=="claim"}
    need(("deadline" in claims)==timed,"wrong timing premise")
    if timed:
        from .simulator import HISTORICAL,OLD_FILES
        from .timing import OBJECTIVE
        c=claims["deadline"]
        need(c["text"]==OBJECTIVE and c["origin"]=="assumed" and c["role"]=="undetermined",
             "timing preference promoted to operator authority")
        need(c["simulation"]==dict(source=HISTORICAL,library=digest(OLD_FILES)) and
             c["panel"]==digest(panel) and c["validation"]==digest(val),"stale timing evidence")
        need("deadline" in claims["selection"]["parents"],"lost provenance of prefix preference")
    need(events[0]["text"]==REQUEST==claims["request"]["text"],"wrong stated request")
    need({k for k,c in claims.items() if c["origin"]=="stated"}=={"request"},"spurious authority")
    need({k for k,c in claims.items() if c["origin"]=="interpreted"}=={"reading"},"unexpected interpretation")
    need(all(c["origin"]=="assumed" for k,c in claims.items() if k.startswith(("protect_","rule_"))),"assumption promotion")
    for k,c in claims.items():
        parents=[claims[a] for a in c["parents"]]
        need(all(p["seq"]<c["seq"] for p in parents),"later premise")
        sources={s for p in parents for s in p["sources"]}
        if c["origin"]!="derived":
            sources.add(c["origin"])
        need(c["sources"]==sorted(sources),"lost provenance")
    family=next(e for e in events if e["kind"]=="family")
    need(family["panel"]==digest(panel) and family["validation"]==digest(val),"scope mismatch")
    protected=h["protected"]
    need(family["contract"]==(cert.key if protected else None),"stale proof")
    rules=family["grammar"]
    @lru_cache(maxsize=None)
    def pred(k,x):
        return independent_predict(rules[k],x)
    active=["reading"]+(["memory"] if protected else [])
    keep={}
    current="seed"
    if protected and rules[current]["mode"] in ("last","recent"):
        current="fallback"
    need(family["initial"]==current,"wrong initial release")
    for e in events:
        if e["kind"]=="definitions":
            need(sha((HERE/e["source_path"]).read_bytes())==e["digest"],"unbound ordinary gate proof")
        if e["kind"]=="exhaustive":
            actual=[r["id"] for r in panel if pred(e["version"],r["x"])!=r["y"]]
            need(actual==e["errors"] and bool(actual)==e["value"],"bad descriptive evidence")
    decisions=[e for e in events if e["kind"]=="deployment_decision"]
    need([e["detail"] for e in decisions]==h["decisions"],"mismatched decision record")
    need(len(h["versions"])==len(decisions)+1,"bad version sequence")
    seen=set(r["x"] for r in panel)
    for i,version in enumerate(h["versions"]):
        if i:
            event=decisions[i-1]
            d=event["detail"]
            k="r"+str(i)
            need(d["incumbent"]==current and d["nominee"]==k,"wrong transition")
            new={r["x"]:r["y"] for r in panel if pred(current,r["x"])!=r["y"]==pred(k,r["x"])}
            need(new==claims[d["claim"]]["required_outputs"],"incorrect protected word")
            plans=[e for e in events if e["kind"]=="precommit" and e["claim"]==d["claim"]]
            need(len(plans)==1 and plans[0]["seq"]<event["seq"],"uncommitted separator")
            forecast={r["x"]:[pred(k,r["x"]),pred(current,r["x"])] for r in val}
            need(forecast==plans[0]["forecasts"] and digest(forecast)==event["observed"],"replay mismatch")
            wins,losses=[],[]
            for r in val:
                x=r["x"]
                a,b=forecast[x]
                if a!=b and x not in seen:
                    (wins if a==r["y"] else losses).append(r["id"])
            need(event["win_ids"]==wins and event["loss_ids"]==losses,"fresh validation evidence mismatch")
            # Directly reconstruct the stipulated admission policy, without using the gate kernel.
            ok=(bool(new) and bool(wins) and {pred(k,x) for x in seen}=={0,1}
                and (not protected or rules[k]["mode"] in ("ever","twice","pair"))
                and all(pred(k,x)==y for x,y in keep.items())
                and weighted(val,lambda x:pred(k,x))>weighted(val,lambda x:pred(current,x)))
            need(ok==(d["decision"]=="accept"),"independent admission mismatch")
            if ok:
                need(all(d["checks"].values()) and d["witness"],"acceptance without witness")
                keep.update(new)
                current=k
                active.append(d["claim"])
        need(version["selected"]==current and version["Qi"]==active,"corrupt active set")
        need(version["QD"]==["reading"],"assumptions leaked into reading")
        need(all(pred(current,x)==y for x,y in keep.items()),"lost correction")
        expected=float(weighted(val,lambda x:pred(current,x)))
        need(abs(version["validation"]-expected)<1e-12,"validation score mismatch")
    need([e["active"] for e in events if e["kind"]=="adoption"][-1]==active,"inconsistent adoption")
    return len(decisions)

def scores():
    table=read(OUT/"summary.json")
    with (OUT/"predictions.csv").open() as fp:
        rows=list(csv.DictReader(fp))
    n=0
    for s,models in table["sets"].items():
        expected={r["id"]:r for r in (restricted() if s=="four" else load(s))}
        for model,study in models.items():
            items=[r for r in rows if r["suite"]==s and r["model"]==model]
            need(len(expected)==len(items) and set(expected)==set(r["id"] for r in items),"test inventory mismatch")
            for r in items:
                e=expected[r["id"]]
                need(r["group"]==e["group"] and int(r["fold"])==e["fold"],"group mismatch")
                need(r["y"]==("" if e["clean"] else str(e["y"])),"wrong target")
            test=[r for r in items if r["y"]]
            for arm,metrics in study["metrics"].items():
                n+=1
                counts=Counter((r["y"]+r[arm]) for r in test)
                for k,v in (("tn","00"),("tp","11"),("fn","10"),("fp","01")):
                    need(counts[v]==metrics[k],"confusion matrix mismatch")
                ba=0.5*(counts["00"]/(counts["00"]+counts["01"])+counts["11"]/(counts["11"]+counts["10"]))
                need(abs(ba-metrics["balanced"])<1e-12,"score mismatch")
            for delta in study["comparisons"].values():
                a,b=delta["a"],delta["b"]
                w=sum(r[a]==r["y"]!=r[b] for r in test)
                l=sum(r[b]==r["y"]!=r[a] for r in test)
                need(w==delta["corrections"] and l==delta["regressions"],"paired change mismatch")
                diff=100*(study["metrics"][a]["balanced"]-study["metrics"][b]["balanced"])
                need(abs(diff-delta["delta_pp"])<1e-9,"paired score mismatch")
    return len(rows),n

def main(partial=False):
    cert=checked()
    files=logs(not partial)
    controls=[p for root in (OUT,DIR) for p in (root/"history").glob("*/*-without_contract.json")]
    count=sum(ledger(path,cert) for path in files+controls)
    print("Independently checked",len(files),"protected histories and",len(controls),"control histories,",count,"decisions")
    if not partial:
        need(len(controls)==60,"missing controls")
        validate(live=False)
        n,t=scores()
        print("Recounted",n,"prediction rows and",t,"arm metrics")
        timed=logs(True,True)
        validate(live=False,timed=True)
        steps=sum(ledger(path,cert) for path in timed)
        print("Timing study",len(timed),"histories and",steps,"decisions")
        from .crosscheck import confirm
        confirm()

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--partial",action="store_true")
    main(parser.parse_args().partial)
