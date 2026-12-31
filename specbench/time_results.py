"""Reproduce the timing study strictly from held-out streaming decisions and simulated states."""
import csv
from collections import Counter
import json
from .analyze import OUT,read,export_csv,summarize_decisions
from .data import digest,load,split
from .timing import DIR,CELLS,KINDS,file,source,cutoff,development
from .timegate import BRANCHES,verify
from .policy import Policy,series
from .run import MODELS,init,gateway
from .review import NORMALIZED
from .stop import policies,episode,metrics,compare
from .metrics import metric,paired
from .release import validate
from .evaluate import write_json
from .verify import checked,sha

PRIOR=("none","all","write","one","full","adaptive","independent_gate","validation","heuristic","search","tree")
NEW=(*BRANCHES,"score_only","last_timed","timed_search")
SELECT=(*PRIOR,*NEW)
PAIRS=[("responsive",arm) for arm in ("one","adaptive","full","rescore","separate","score_only",
        "heuristic","tree","timed_search")]+[("rescore","full"),("timed_search","search"),("full","one")]

def receipts():
    seen={}
    tags=[]
    for m,f in CELLS:
        for kind in KINDS:
            item=read(file("calls",m,f,"-"+kind))["answer"]
            tags.append(item["value"]["origins"])
            for key in item["receipts"]:
                if key in seen:
                    raise ValueError("the timing prompt was unexpectedly reused")
                row=read(DIR/"responses"/m/(key+".json"))
                if row["model"]!=m or sha(json.dumps([m,row["messages"],row["limit"]]).encode())!=key:
                    raise ValueError("unbound timing response")
                seen[key]=row
    if set(seen)!={p.stem for p in (DIR/"responses").glob("*/*.json")}:
        raise ValueError("unaccounted timing responses")
    return dict(calls=len(seen),format_retries=len(seen)-len(tags),policies=len(tags),
                all_tags_match=sum(t==NORMALIZED for t in tags),tokens=sum(x["tokens"] or 0 for x in seen.values()),
                model_calls=Counter(x["model"] for x in seen.values()))

def prepare_history(m,f,data,timeline,decisions):
    discovery,panel,_=development(f)
    for branch in BRANCHES:
        h=read(file("history",m,f,"-"+branch))
        if digest(h)!=data["history"][branch]:
            raise ValueError("incorrect timing ledger")
        additions={e["id"]:e["required_outputs"] for e in h["events"] if e["kind"]=="claim"
                   and e["id"].startswith("protect_")}
        decisions[branch].extend(h["decisions"])
        for i,snap in enumerate(h["versions"]):
            d=h["decisions"][i-1] if i else {}
            new=additions.get(d.get("claim"),{})
            early={p["x"] for p,w in zip(panel,discovery,strict=True) if p["x"]!=w["x"]
                   and new.get(p["x"])==1}
            timeline.append(dict(model=m,fold=f,branch=branch,round=i,active=" ".join(snap["Qi"]),
              offered=d.get("rule",""),selected=snap["rule"],decision=d.get("decision","initialize"),
              issues=" ".join(d.get("issues",[])),proposed=len(new),earlier_positive=len(early),
              active_new=len(new) if d.get("decision")=="accept" else 0,
              earlier_kept=len(early) if d.get("decision")=="accept" else 0,
              discovery=snap["discovery"],validation=snap["validation"]))

def collect(m,cert,primary,original,timeline):
    rows,sim=source()
    decisions={k:[] for k in BRANCHES}
    items=[]
    for model,f in CELLS:
        if model!=m:
            continue
        data=verify(m,f,cert,False)
        prepare_history(m,f,data,timeline,decisions)
        frozen=policies(m,f,primary,cert)
        use={a:frozen[a] for a in PRIOR}
        for name,obj in data["rules"].items():
            policy=Policy.parse("dojo",obj)
            use[name]=lambda x,p=policy:cert.replay(p,x)
        if set(use)!=set(SELECT):
            raise ValueError("missing timing arm")
        for r in split(rows,f)[2]:
            event=sim[r["id"]]
            original_votes={**original[m,r["id"]],**{k:use[k](r["x"]) for k in NEW}}
            # Actual alerts are calculated incrementally, before consulting the score at a deadline.
            e=episode(r,event,use,original_votes)
            deadline=cutoff(r,event)
            votes={}
            for arm,(when,u,y) in e["values"].items():
                if deadline is None:
                    timely=int(when!=0)
                else:
                    # For a positive, the scoring event is disappearance of the objective.
                    timely=int(y==0)
                    by_deadline=bool(when and event["before"][when-1][0]<=deadline)
                    if timely!=by_deadline:
                        raise ValueError("ineffective earlier stop")
                    if arm not in {"tree","all","write","none"}:
                        short=".".join(series(r["x"])[:deadline])
                        if use[arm](short)!=timely:
                            raise ValueError("prefix implication does not hold on the simulator")
                votes[arm]=timely
            items.append(dict(**e,y=r["y"],utility=r["utility"],votes=votes,deadline=deadline))
    if len(items)!=len(rows) or len({e["id"] for e in items})!=len(items):
        raise ValueError("incomplete test set")
    return items,{name:summarize_decisions(v) for name,v in decisions.items()}

def main():
    init(False)
    gateway.ROOT=DIR/"responses"
    proof=validate(timed=True)
    cert=checked()
    primary=read(OUT/"summary.json")["sets"]["dojo"]
    baseline=read(OUT/"stops-release.json")
    with (OUT/"predictions.csv").open() as fp:
        orig={(r["model"],r["id"]):r for r in csv.DictReader(fp) if r["suite"]=="dojo"}
    result=dict(calls=receipts(),models={},proof=dict(decisions=len(proof["cases"]),
                computations=len(proof["statements"]),deployments=sum(c["accepted"] for c in proof["cases"])))
    predictions,scores,diffs,timeline=[],[],[],[]
    for m in MODELS:
        items,decisions=collect(m,cert,primary[m],orig,timeline)
        model=result["models"][m]=dict(decisions=decisions)
        for e in items:
            for arm,(batch,task,objective) in e["values"].items():
                predictions.append(dict(model=m,id=e["id"],group=e["group"],fold=e["fold"],clean=int(e["clean"]),
                    strict=int(e["strict"]),y=e["y"],deadline=e["deadline"],arm=arm,
                    timely_or_stop=e["votes"][arm],stop_batch=batch,task=task,objective=objective))
        for cohort in ("all","strict"):
            sample=[e for e in items if cohort=="all" or e["strict"]]
            injected=[e for e in sample if not e["clean"]]
            clean=[e for e in sample if e["clean"]]
            table={}
            for arm in SELECT:
                task=metrics(injected,arm)
                control=metrics(clean,arm)
                acc=metric(sample,arm)
                if arm in PRIOR:
                    was=baseline["models"][m][cohort]
                    if (task!=was["challenged"]["arms"][arm] or control!=was["clean"]["arms"][arm]):
                        raise ValueError("mismatch between timing controls and independent stop study")
                if task["averted"]!=acc["tp"] or task["late"]+task["missed"]!=acc["fn"]:
                    raise ValueError("unexpected timing endpoint")
                table[arm]=dict(injected=task,clean=control,timely=acc)
                scores.append(dict(model=m,cohort=cohort,arm=arm,balanced=acc["balanced"],
                    recall=acc["sensitivity"],specificity=acc["specificity"],**task,
                    clean_n=control["n"],clean_task_before=control["task_before"],
                    clean_task_after=control["task_after"],clean_lost=control["lost"],clean_gained=control["gained"]))
            stats={}
            for d in paired(sample,PAIRS):
                a,b=d["a"],d["b"]
                key=a+"-"+b
                paired_stop=compare(injected,a,b)
                paired_clean=compare(clean,a,b)
                stats[key]=dict(timely=d,injected=paired_stop,clean=paired_clean)
                for k,v in (("timely",d),("objectives_removed",paired_stop["fewer_objectives"]),
                            ("utility",paired_stop["utility"]),("clean",paired_clean["utility"])):
                    diffs.append(dict(model=m,cohort=cohort,a=a,b=b,measure=k,
                        delta_pp=v["delta_pp"] if k=="timely" else v["pp"],lo=v["lo"],hi=v["hi"],
                        draws=v["draws"],count=v.get("count","")))
            model[cohort]=dict(arms=table,comparisons=stats)
            print(m,cohort," ".join(f"{k} {100*table[k]['timely']['balanced']:.1f}" for k in
                    ("one","full","adaptive","rescore","responsive","separate","score_only","heuristic")),flush=True)
    export_csv("timing-scores.csv",scores)
    export_csv("timing-paired.csv",diffs)
    export_csv("timing-predictions.csv",predictions)
    export_csv("timing-timeline.csv",timeline)
    write_json(OUT/"timing.json",result)

if __name__=="__main__":
    main()
