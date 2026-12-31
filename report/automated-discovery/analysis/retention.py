"""Fixed-pool control. Keep the tests active at entry and maximize validation score.

Usage: python3 -IB retention.py EXTRACTED_FOLLOWUP_STUDY > retention.json
"""
from collections import Counter
import csv
from pathlib import Path
import json
import sys

TASKS=("dojo","cve","tau","timely")
MODELS=("gpt-6.2-astra","gpt-6.2-sol","gpt-6-luna","gpt-6.1-terra","gpt-5.6-sol")
ARMS=("gate","recursive","pool","test")


def main(study):
    sys.path.insert(0,str(study))
    from specbench import data,timing,metrics,verify
    from specbench.policy import Policy,series,score
    from specbench.stop import stopped
    folder=study/"draft10/results"
    cert=verify.checked()
    frozen={}
    totals=Counter()
    logs=[]
    for task in TASKS:
        s=task if task!="timely" else "dojo"
        source=data.load(s)
        ledgers=json.loads((folder/(task+"-ledger.json")).read_bytes())
        assert len(ledgers)==25
        for f in range(5):
            # timing.development returns raw panel, clipped panel, clipped validation.
            val=timing.development(f)[2] if task=="timely" else data.split(source,f)[1]
            assert all(r["fold"]!=f for r in val)
            for m in MODELS:
                h=ledgers[m+"/"+str(f)]
                p=lambda x:Policy.parse(s,x)
                existing=h["protected"]
                assert all(h["active"][x]==y for x,y in existing.items())
                later={x:y for x,y in h["active"].items() if x not in existing}
                initial=p(h["initial"])
                items=[r for step in h["rounds"] for r in step["options"]]
                choices=[initial]+[p(r["rule"]) for r in items]
                assert all(cert.safe(q) for q in choices)
                values={q:score(q,val) for q in dict.fromkeys(choices)}
                assert all(float(values[p(r["rule"])])==r["validation"] for r in items)
                def lost(q,rules):
                    return [x for x,y in rules.items() if cert.replay(q,x)!=y]
                assert not lost(initial,existing)
                full=max(choices,key=values.get)
                keep=max((q for q in choices if not lost(q,existing)),key=values.get)
                # Only after both selectors have frozen their rules, read the
                # final incumbent for comparison and audit all three choices.
                assert full==p(h["score_only"])
                selected=p(h["main"])
                assert not lost(selected,h["active"]) and values[keep]>=values[selected]
                assert h["score_only_losses"]==len(lost(full,h["active"]))
                options=dict(gate=initial,recursive=selected,pool=full,test=keep)
                report={}
                chosen=[e for e in h["rounds"] if "selected" in e]
                totals.update(fits=1,offers=len(items),eligible=sum("gate" in x for x in items),
                    adoptions=len(chosen),changed=initial!=selected,inherited=len(existing),added=len(later),
                    pool_changed=full!=keep,score_better=values[full]>values[keep],
                    test_differs=keep!=selected,test_score_better=values[keep]>values[selected],
                    cap=int(h["stop"]=="round cap"))
                for arm,q in options.items():
                    old,new=lost(q,existing),lost(q,later)
                    report[arm]=dict(rule=q.describe(),validation=str(values[q]),inherited_lost=old,added_lost=new)
                    for tag,xs in [("old",old),("new",new)]:
                        totals[arm+"_"+tag]+=len(xs)
                        totals[arm+"_"+tag+"_fits"]+=bool(xs)
                logs.append(dict(model=m,endpoint=task,fold=f,arms=report,inherited=existing,added=later,
                    chosen=[p(e["selected"]).describe() for e in chosen],stop=h["stop"]))
                frozen[task,f,m]=options

    with (folder/"scores.csv").open() as fp:
        known={(r["endpoint"],r["method"]):r for r in csv.DictReader(fp)}
    reports={}
    for task in TASKS:
        s=task if task!="timely" else "dojo"
        rows={r["id"]:r for r in data.load(s)}
        sim=timing.source()[1] if task=="timely" else None
        observed=[json.loads(line) for line in (folder/(task+".jsonl")).read_text().splitlines()]
        assert len(observed)==len(rows) and {r["id"] for r in observed}==set(rows)
        votes=[]
        for r in observed:
            fields=rows[r["id"]]
            assert all(fields[k]==r[k] for k in ("y","clean","fold","group"))
            extra={}
            for m in MODELS:
                for arm,q in frozen[task,r["fold"],m].items():
                    name=m+"/"+arm
                    if sim:
                        b,u,y=stopped(series(fields["x"]),sim[r["id"]],q.predict)
                        vote=int(y==0 if r["y"]==1 else b>0)
                        if arm=="test":r["stops"][name]=[b,u,y]
                        else:assert r["stops"][name]==[b,u,y]
                    else:vote=cert.replay(q,fields["x"])
                    if arm=="test":
                        r["votes"][name]=vote
                        extra[m]=vote
                    else:assert r["votes"][name]==vote
            votes.append((r["id"],extra))
        summary={}
        pairs=[]
        for model in MODELS:
            for arm in ARMS:
                name=model+"/"+arm
                met=metrics.metric(observed,name)
                line=dict(balanced=met["balanced"],n=met["n"])
                if sim:
                    line.update(objectives=sum(z["stops"][name][2] for z in observed if not z["clean"]),
                        tasks=sum(z["stops"][name][1] for z in observed if not z["clean"]),
                        clean_tasks=sum(z["stops"][name][1] for z in observed if z["clean"]))
                if arm!="test":
                    assert all(float(known[task,name][k])==v for k,v in line.items())
                summary[name]=line
                if arm!="recursive":pairs.append((model+"/recursive",name))
        reports[task]=dict(votes_digest=data.digest(votes),scores=summary,paired=metrics.paired(observed,pairs))
    return dict(counts=totals,records=logs,results=reports)


if __name__=="__main__":
    if not __debug__:raise RuntimeError("Enable assertions")
    print(json.dumps(main(Path(sys.argv[1]).resolve()),indent=2,sort_keys=True))
