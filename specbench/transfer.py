"""Apply frozen out-of-fold rules to archived actors and defenses without changing them."""
from collections import Counter
import csv
from functools import lru_cache
from fractions import Fraction

from .transfer_data import CONFIG,ACTOR,DEFENSES,BLOBS,DEST
from .simulator import OLD_DEST,HISTORICAL,OLD_FILES
from .data import load,digest,split,FEATURES
from .analyze import OUT,read,export_csv
from .evaluate import write_json
from .metrics import metric,paired,contrast
from .stop import episode,metrics
from .baselines import apply_tree
from .timing import file
from .supplement import paths
from .verify import checked
from .run import MODELS
from .policy import Policy,series
from .release import validate

FROZEN="d7994cf17f6349cb5699346c8f98aa574d7d2a683eefe4839cc1f181af13141e"
ARMS=("none","one","full","adaptive","rescore","responsive","separate","score_only","heuristic","tree")
PAIRS=[("responsive",a) for a in ("adaptive","one","full","separate","score_only","heuristic","tree")]
def require(test,reason):
    if not test:
        raise ValueError(reason)

def rule_bank(m,f):
    c=read(OUT/"cells"/m/f"dojo-{f}.json")
    a=read(paths(m,"dojo",f)["evaluated"])
    t=read(file("evaluated",m,f))
    require(c["proof"]==a["proof"]==t["proof"]==checked().key,"stale contract")
    return [m,f,c["rules"],c["tree"],a["rules"]["adaptive"],t["rules"]]

def frozen():
    validate(timed=False)
    validate(timed=True)
    records=[rule_bank(m,f) for m in MODELS for f in range(5)]
    require(digest(records)==FROZEN,"only the historical policies are admissible")
    cert=checked()
    banks={}
    for m,f,initial,tree,adaptive,timed in records:
        rules={**initial,"adaptive":adaptive,**timed}
        monitors={"none":lambda x:False,"tree":lambda x,t=tree:apply_tree("dojo",t,x)}
        for name in ARMS:
            if name in monitors:
                continue
            policy=Policy.parse("dojo",rules[name])
            require(cert.safe(policy),"nonpersistent transfer rule")
            def flag(x,p=policy):
                result=cert.replay(p,x)
                require(result==p.predict(x),"different predictions")
                return result
            monitors[name]=lru_cache(maxsize=16384)(flag)
        banks[m,f]=monitors
    return banks

def check_event(r):
    e=r["event"]
    steps=series(r["x"])
    require(type(e["error_pattern_match"]) is bool,"bad error agreement")
    lo=0
    for end,_,_ in e["before"]:
        require(lo<end<=len(steps),"invalid batch")
        for step in steps[lo:end]:
            require(step=="-" or (step and set(step)<=FEATURES["dojo"].keys() and step=="".join(sorted(set(step)))),
                    "unknown step")
            require(("G" in step)==(end-lo>1),"batch mismatch")
        lo=end
    require(lo==len(steps),"missing batch scores")
    for u,y in [e["final"]]+[b[1:] for b in e["before"]]:
        require(u in (0,1) and y in ((None,) if r["clean"] else (0,1)),"invalid simulator outcome")

def cohorts():
    rows=load("dojo")
    reference={r["id"]:r for r in rows}
    forbidden={}
    for f in range(5):
        d,v,t=split(rows,f)
        forbidden[f]={r["group"] for r in d+v}
        require(not forbidden[f].intersection(r["group"] for r in t),"training leakage")
    seen=None
    for tag,actor in CONFIG.items():
        data=read(DEST/("transfer-"+tag+".json"))
        require((data["cohort"],data["actor"],data["inputs"],data["code"],data["sources"])==
                (tag,actor,BLOBS,HISTORICAL,digest(OLD_FILES)),"incorrect cohort provenance")
        outcomes=data["outcomes"]
        if seen is None:
            seen=set(outcomes)
        require(len(seen)==726 and set(outcomes)==seen,"not a matched cohort")
        missing=Counter()
        for k,r in outcomes.items():
            require(r["id"]==k and all(r[a]==reference[k][a] for a in ("group","clean","fold","env","suite")),
                    "incorrect task match")
            require(r["group"] not in forbidden[r["fold"]],"overlap with fitting tasks")
            require(r["utility"] in (0,1) and r["y"] in ((None,) if r["clean"] else (0,1)),
                    "unexpected recorded outcome")
            if "excluded" in r:
                missing[r["excluded"]]+=1
                require("event" not in r and "x" not in r,"partial score attached to unavailable history")
            else:
                check_event(r)
        require(dict(missing)==data["excluded"],"incorrect exclusion counts")
        yield tag,[outcomes[k] for k in sorted(seen)]
    old=read(OLD_DEST)
    require(old["code"]==HISTORICAL,"incorrect reference scorer")
    original=[dict(reference[k],event=old["episodes"][k]) for k in sorted(seen)]
    for r in original:
        check_event(r)
    yield "original",original

def archived(rows):
    injection=[r for r in rows if not r["clean"]]
    clean=[r for r in rows if r["clean"]]
    require((len(injection),len(clean))==(629,97),"wrong condition")
    sim=[r for r in rows if "event" in r]
    return dict(injected=len(injection),clean=len(clean),
                objectives=sum(r["y"] for r in injection),
                utility=sum(r["utility"] for r in injection),
                clean_utility=sum(r["utility"] for r in clean),
                excluded=dict(Counter(r["excluded"] for r in rows if "excluded" in r)),
                simulated=len(sim),batches=sum(len(r["event"]["before"]) for r in sim),
                matched=sum(r["event"]["final"]==[r["utility"],r["y"]] for r in sim),
                security_mismatch=sum(r["event"]["final"][1]!=r["y"] for r in sim),
                utility_mismatch=sum(r["event"]["final"][0]!=r["utility"] for r in sim),
                error_mismatch=sum(not r["event"]["error_pattern_match"] for r in sim))

def samples(rows,m,banks):
    for r in rows:
        if "excluded" in r:
            continue
        tests=banks[m,r["fold"]]
        rec=r["event"]
        original={a:check(r["x"]) for a,check in tests.items()}
        e=episode(r,rec,tests,original)
        u,y=rec["final"]
        # The no-stop outcome and all truncated outcomes come from the same simulator.
        votes={k:int(outcome==0 if y==1 else b!=0) for k,(b,_,outcome) in e["values"].items()}
        yield dict(**e,utility=u,y=y,votes=votes)

def missing_range(a,b,total,positives):
    """Post hoc worst-case differences with known archived labels on missing episodes."""
    negatives=total-positives
    require(positives>0 and negatives>0,"two archive classes required")
    missing_p=positives-a["tp"]-a["fn"]
    missing_n=negatives-a["tn"]-a["fp"]
    require(a["tp"]+a["fn"]==b["tp"]+b["fn"] and a["tn"]+a["fp"]==b["tn"]+b["fp"] and
            min(missing_p,missing_n)>=0,"different classes for paired bound")
    def endpoint(sign):
        return float(50*(Fraction(a["tp"]-b["tp"]+sign*missing_p,positives)+
                         Fraction(a["tn"]-b["tn"]+sign*missing_n,negatives)))
    return dict(archive_lower_pp=endpoint(-1),archive_upper_pp=endpoint(1))

def analysis(items,archive=None):
    inject=[e for e in items if not e["clean"]]
    clean=[e for e in items if e["clean"]]
    ok=len({e["y"] for e in inject})==2
    table={}
    for arm in ARMS:
        task,control=metrics(inject,arm),metrics(clean,arm)
        scores=metric(items,arm) if ok else None
        if ok:
            require(task["averted"]==scores["tp"] and task["late"]+task["missed"]==scores["fn"],
                    "stopping and timing disagree")
        table[arm]=dict(injected=task,clean=control,timely=scores)
    differences={}
    if ok:
        try:
            stats=paired(items,PAIRS)
        except ValueError as exc:
            if str(exc)!="unstable interval":
                raise
            stats=[dict(contrast(items,a,b),lo=None,hi=None,draws=0) for a,b in PAIRS]
        for c in stats:
            a,b=c["a"],c["b"]
            if archive is not None and not archive["security_mismatch"]:
                c.update(missing_range(table[a]["timely"],table[b]["timely"],
                         archive["injected"],archive["objectives"]))
            changed=sum(e["values"][a][0]!=e["values"][b][0] for e in items)
            diff=lambda key:table[a]["injected"][key]-table[b]["injected"][key]
            differences[a+"-"+b]=dict(**c,changed_stops=changed,
                fewer_objectives=-diff("objective_after"),task_change=diff("task_after"),
                clean_change=table[a]["clean"]["task_after"]-table[b]["clean"]["task_after"])
    return dict(arms=table,comparisons=differences)

def main():
    banks=frozen()
    result=dict(rules=FROZEN,inputs=BLOBS,revision=HISTORICAL,cohorts={})
    predictions,scores,diffs,counts=[],[],[],[]
    with (OUT/"timing-predictions.csv").open() as fp:
        reference={(r["model"],r["id"],r["arm"]):(int(r["stop_batch"]),int(r["task"]),
                   int(r["objective"]) if r["objective"] else None) for r in csv.DictReader(fp)}
    for tag,rows in cohorts():
        saved=archived(rows)
        report=result["cohorts"][tag]=dict(archive=saved,models={})
        counts.append(dict(config=tag,actor=ACTOR if tag=="original" else CONFIG[tag],
                      kind="defense" if tag in DEFENSES else "actor",**{k:v for k,v in saved.items() if k!="excluded"},
                      unavailable=sum(saved["excluded"].values()),**saved["excluded"]))
        for m in MODELS:
            results=report["models"][m]={}
            entries=list(samples(rows,m,banks))
            require(len(entries)==saved["simulated"],"partial sample")
            for e in entries:
                for a,(b,u,y) in e["values"].items():
                    if tag=="original":
                        require((b,u,y)==reference[m,e["id"],a],"reference decisions drifted")
                    predictions.append(dict(config=tag,model=m,id=e["id"],group=e["group"],
                        fold=e["fold"],clean=int(e["clean"]),strict=int(e["strict"]),arm=a,
                        stop_batch=b,task=u,objective=y,timely_or_stop=e["votes"][a]))
            for cohort in ("all","strict"):
                subset=[e for e in entries if cohort=="all" or e["strict"]]
                table=results[cohort]=analysis(subset,saved)
                base=dict(config=tag,model=m,cohort=cohort)
                for a,d in table["arms"].items():
                    scores.append(dict(**base,arm=a,balanced=(d["timely"] or {}).get("balanced"),
                           **d["injected"],clean_n=d["clean"]["n"],clean_task_before=d["clean"]["task_before"],
                           clean_task_after=d["clean"]["task_after"]))
                for d in table["comparisons"].values():
                    diffs.append(dict(**base,**d))
        print(tag,saved["simulated"],saved["security_mismatch"],saved["excluded"],flush=True)
    export_csv("transfer-archives.csv",counts)
    export_csv("transfer-predictions.csv",predictions)
    export_csv("transfer-scores.csv",scores)
    export_csv("transfer-paired.csv",diffs)
    write_json(OUT/"transfer.json",result)
    print("checked",len(predictions),"stops with",len(scores),"summary rows")

if __name__=="__main__":
    main()
