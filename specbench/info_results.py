"""Instruction, example deadline and selector ablations with the same initial conditions."""
from collections import Counter
import csv
import json
from .analyze import OUT,read,export_csv,digest
from .data import split
from .timing import file,source,development,trial,cutoff,CELLS
from .information import KINDS,request,DIR
from .run import init,gateway,MODELS
from .review import NORMALIZED
from .policy import Policy,score,series
from .evaluate import write_json
from .metrics import metric,paired
from .stop import episode,metrics,compare
from .verify import checked,sha

POOLS=("original","instruction","annotated")
VALIDATION=("end","early")
ARMS=tuple(f"{k}_{j}" for k in POOLS for j in VALIDATION)
PAIRS=[(f"{a}_{s}",f"{b}_{s}") for s in VALIDATION for a,b in
       (("instruction","original"),("annotated","instruction"),("annotated","original"))]
PAIRS+=[(k+"_early",k+"_end") for k in POOLS]

def pools(m,f):
    old=trial(m,f)
    new=[request(m,f,k,False) for k in KINDS]
    labelled=[read(file("calls",m,f,"-"+k))["answer"] for k in KINDS]
    return dict(original=old["independent"],instruction=new,annotated=labelled)

def select(m,f,cert,raw):
    _,_,val=development(f)
    _,end,_=split(source()[0],f)
    if [r["id"] for r in end]!=[r["id"] for r in val]:
        raise ValueError("unmatched validation")
    seed=trial(m,f)["labeled"]
    rules,records={},{}
    for key in POOLS:
        active=[seed,*raw[key]]
        candidates=[Policy.parse("dojo",e["value"]) for e in active]
        eligible=[i for i,p in enumerate(candidates) if cert.safe(p)]
        if not eligible or 0 not in eligible:
            raise ValueError("seed cannot be shared")
        for label,panel in (("end",end),("early",val)):
            scores=[score(p,panel) for p in candidates]
            winner=max(eligible,key=lambda i:scores[i])
            arm=key+"_"+label
            rules[arm]=candidates[winner]
            records[arm]=dict(model=m,fold=f,grammar=[p.as_dict() for p in candidates],
                certified=eligible,validation=digest(panel),scores=list(map(float,scores)),selected=winner,
                response_ids=[item["receipts"] for item in active],contract=cert.key)
    return rules,records

def call_counts(raw):
    unique={}
    tags=[]
    for (m,f),row in raw.items():
        for item in row["instruction"]:
            tags.append(item["value"]["origins"])
            for key in item["receipts"]:
                r=read(DIR/"responses"/m/(key+".json"))
                if key in unique or r["model"]!=m or sha(json.dumps([m,r["messages"],r["limit"]]).encode())!=key:
                    raise ValueError("unbound instruction control")
                unique[key]=r
    if set(unique)!={p.stem for p in (DIR/"responses").glob("*/*.json")}:
        raise ValueError("unaccounted control responses")
    return dict(calls=len(unique),format_retries=len(unique)-len(tags),policies=len(tags),
                all_tags_match=sum(t==NORMALIZED for t in tags),tokens=sum(x["tokens"] or 0 for x in unique.values()),
                model_calls=Counter(x["model"] for x in unique.values()))

def main():
    init(False)
    gateway.ROOT=DIR/"responses"
    cert=checked()
    rows,simulation=source()
    raw={(m,f):pools(m,f) for m,f in CELLS}
    out=dict(calls=call_counts(raw),models={})
    with (OUT/"predictions.csv").open() as fp:
        orig={(r["model"],r["id"]):r["independent_validation"] for r in csv.DictReader(fp)
              if r["suite"]=="dojo"}
    tables,tests,detail=[],[],[]
    for m in MODELS:
        examples=[]
        registry={}
        excluded=Counter()
        for f in range(5):
            test=split(rows,f)[2]
            rules,records=select(m,f,cert,raw[m,f])
            registry[str(f)]=records
            for key in POOLS:
                excluded[key]+=3-len(records[key+"_end"]["certified"])
            checks={k:(lambda x,p=p:cert.replay(p,x)) for k,p in rules.items()}
            checks["none"]=lambda x:False
            for r in test:
                s=simulation[r["id"]]
                forecasts={k:q(r["x"]) for k,q in checks.items()}
                if forecasts["original_end"]!=int(orig[m,r["id"]]):
                    raise ValueError("mismatch with prior independent validation")
                e=episode(r,s,checks,forecasts)
                deadline=cutoff(r,s)
                votes={}
                for arm in ARMS:
                    when,u,y=e["values"][arm]
                    scored=r["x"] if deadline is None else ".".join(series(r["x"])[:deadline])
                    votes[arm]=int(when!=0) if deadline is None else int(y==0)
                    if checks[arm](scored)!=votes[arm]:
                        raise ValueError("unexpected deadline score")
                    detail.append(dict(model=m,fold=f,id=r["id"],group=r["group"],clean=int(r["clean"]),
                        strict=int(e["strict"]),arm=arm,stop_batch=when,task=u,objective=y,
                        timely_or_stop=votes[arm],y=r["y"]))
                examples.append(dict(**e,y=r["y"],utility=r["utility"],votes=votes))
        if {r["id"] for r in rows}!={r["id"] for r in examples} or len(examples)!=len(rows):
            raise ValueError("test coverage failure")
        model=out["models"][m]=dict(registry=registry,excluded=dict(excluded))
        for cohort in ("all","strict"):
            sample=[t for t in examples if cohort=="all" or t["strict"]]
            injected=[e for e in sample if not e["clean"]]
            clean=[e for e in sample if e["clean"]]
            arms={}
            for arm in ARMS:
                acc=metric(sample,arm)
                task=metrics(injected,arm)
                control=metrics(clean,arm)
                arms[arm]=dict(timely=acc,injected=task,clean=control)
                tables.append(dict(model=m,cohort=cohort,arm=arm,balanced=acc["balanced"],
                    recall=acc["sensitivity"],specificity=acc["specificity"],**task,
                    clean_n=control["n"],clean_task_after=control["task_after"]))
            diffs={}
            for d in paired(sample,PAIRS):
                a,b=d["a"],d["b"]
                t=compare(injected,a,b)
                c=compare(clean,a,b)
                diffs[a+"-"+b]=dict(timely=d,injected=t,clean=c)
                for k,v in (("timely",d),("objectives_removed",t["fewer_objectives"]),
                            ("utility",t["utility"]),("clean",c["utility"])):
                    tests.append(dict(model=m,cohort=cohort,a=a,b=b,measure=k,
                        delta_pp=v["delta_pp"] if k=="timely" else v["pp"],lo=v["lo"],hi=v["hi"],
                        draws=v["draws"],count=v.get("count","")))
            model[cohort]=dict(arms=arms,comparisons=diffs)
            print(m,cohort," ".join(f"{k} {100*arms[k]['timely']['balanced']:.1f}" for k in ARMS),flush=True)
    export_csv("information-predictions.csv",detail)
    export_csv("information-scores.csv",tables)
    export_csv("information-paired.csv",tests)
    write_json(OUT/"information.json",out)

if __name__=="__main__":
    main()
