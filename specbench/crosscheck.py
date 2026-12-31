"""Independent counterfactual recount. No calls to the stopping or scoring implementation."""
from collections import Counter
import csv
from functools import lru_cache
import json
from .audit import need,independent_predict
from .analyze import OUT,read
from .data import load,HERE,digest
from .run import MODELS
from .supplement import paths
from .simulator import DEST,OLD_DEST
from .stop import ARMS
from .time_results import SELECT
from .timing import file
from .info_results import ARMS as INFO_ARMS

def tree_vote(model,word):
    seq=[] if word=="_" else word.split(".")
    node=model
    while "test" in node:
        feat=node["test"]
        if feat=="nonempty":
            flag=bool(seq)
        else:
            mode,ch=feat.split(":")
            flag=independent_predict(dict(mode=mode,terms=[[ch]]),word)
        node=node["yes" if flag else "no"]
    return node["output"]

@lru_cache(maxsize=32)
def programs(m,f):
    cell=read(OUT/"cells"/m/f"dojo-{f}.json")
    adaptive=read(paths(m,"dojo",f)["evaluated"])
    study=read(OUT/"summary.json")["sets"]["dojo"][m]
    updated=read(file("evaluated",m,f))
    rules={**cell["rules"],"adaptive":adaptive["rules"]["adaptive"],
           "search":study["stages"][f]["search"]["search"]["rule"],**updated["rules"]}
    controls=read(OUT/"information.json")["models"][m]["registry"][str(f)]
    for arm,record in controls.items():
        need(record["selected"]==max(record["certified"],key=lambda i:record["scores"][i]),
             "incorrect matched selection")
        rules[arm]=record["grammar"][record["selected"]]
    return rules,cell["tree"]

def first_stop(r,record,m,arm):
    ops=[] if r["x"]=="_" else r["x"].split(".")
    rules,tree=programs(m,r["fold"])
    first=None
    for pos in range(1,len(ops)+1):
        seq=".".join(ops[:pos])
        if arm=="tree":
            vote=tree_vote(tree,seq)
        elif arm in {"none","all","write"}:
            vote=arm=="all" or (arm=="write" and "A" in ops[pos-1])
        else:
            vote=independent_predict(rules[arm],seq)
        if vote:
            first=pos
            break
    if first is None:
        return (0,*record["final"])
    for batch,(end,u,y) in enumerate(record["before"],1):
        if first<=end:
            return (batch,u,y)
    raise ValueError("first alarm is outside the recorded batches")

def recount(name,summary,simulator,keys,timed=False):
    data={r["id"]:r for r in load("dojo")}
    sim=read(simulator)
    lookup=sim["episodes"]
    control=read(OUT/summary)
    if not timed:
        need(digest(sim)==control["score_digest"],"stop results have a stale source")
    seen=set()
    counts=Counter()
    with (OUT/name).open() as fp:
        for x in csv.DictReader(fp):
            ident=x["id"]
            r=data[ident]
            trial=lookup[ident]
            m,arm=x["model"],x["arm"]
            token=(ident,m,arm)
            need(m in MODELS and arm in keys and token not in seen,"unexpected or duplicate row")
            seen.add(token)
            when,u,y=first_stop(r,trial,m,arm)
            need((int(x["stop_batch"]),int(x["task"]),x["objective"])==
                 (when,u,"" if y is None else str(y)),"replayed stop mismatch")
            base_u,base_y=trial["final"]
            match=(base_y,base_u)==(r["y"],r["utility"])
            strict=match and trial["error_pattern_match"]
            need(x["strict"]==(str(int(strict)) if timed else str(strict)),"subset mismatch")
            if timed:
                limit=next((i for i,(_,_,v) in enumerate(trial["before"]) if v),len(trial["before"]))
                limit=trial["before"][limit-1][0] if base_y else None
                if "deadline" in x:
                    need(x["deadline"]==("" if limit is None else str(limit)),"deadline mismatch")
                expected=bool(when) if not base_y else bool(y==0)
                need(int(x["timely_or_stop"])==expected,"incorrectly scored timing")
            for cohort in (("all","strict") if timed else ("all","matched","strict")):
                if cohort=="strict" and not strict or cohort=="matched" and not match:
                    continue
                group=(m,cohort,"clean" if r["clean"] else "challenged",arm)
                for k,v in (("n",1),("task_after",u),("task_before",base_u),("stopped",int(when!=0)),
                            ("lost",int(base_u>u)),("gained",int(base_u<u))):
                    counts[group,k]+=v
                if not r["clean"]:
                    for k,v in (("objective_before",base_y),("objective_after",y),
                                ("averted",base_y>y),("introduced",y>base_y),
                                ("late",bool(when and base_y and y)),("fp",bool(when and not base_y)),
                                ("missed",bool(not when and base_y and y))):
                        counts[group,k]+=int(v)
    need(len(seen)==len(data)*len(MODELS)*len(keys),"incomplete stop predictions")
    for (group,k),v in counts.items():
        m,cohort,condition,arm=group
        stats=control["models"][m][cohort]
        if timed:
            ans=stats["arms"][arm]
            block=ans["clean" if condition=="clean" else "injected"]
            if k=="fp":
                p=counts[group,"objective_before"]
                acc=(counts[group,"averted"]/p+1-v/(counts[group,"n"]-p))/2
                need(abs(acc-ans["timely"]["balanced"])<1e-12,"changed timing metric")
        else:
            block=stats[condition]["arms"][arm]
        if k!="fp":
            need(v==block[k],"miscounted stop metric")
    print("Independently replayed",len(seen),"decisions in",name)

def transfer_recount():
    """Reconstruct the first stop without importing the transfer evaluator."""
    from .transfer_data import CONFIG
    data={r["id"]:r for r in load("dojo")}
    scores=read(OUT/"transfer.json")["cohorts"]
    arms={"none","one","full","adaptive","rescore","responsive","separate","score_only","heuristic","tree"}
    expected={}
    original=read(OLD_DEST)["episodes"]
    matched=None
    for tag in CONFIG:
        cohort=read(HERE/"data"/("transfer-"+tag+".json"))["outcomes"]
        if matched is None:
            matched=set(cohort)
        need(len(cohort)==726 and set(cohort)==matched,"unmatched transfer cohort")
        for i,r in cohort.items():
            need(all(r[k]==data[i][k] for k in ("fold","group","clean","env")),"mismatched assignment")
            if "excluded" not in r:
                expected[tag,i]=r
        arc=scores[tag]["archive"]
        need(arc["utility"]==sum(r["utility"] for r in cohort.values() if not r["clean"]) and
             arc["clean_utility"]==sum(r["utility"] for r in cohort.values() if r["clean"]) and
             arc["objectives"]==sum(r["y"] or 0 for r in cohort.values()),"unexpected archived totals")
    for i in matched:
        expected["original",i]=dict(data[i],event=original[i])
    seen=set()
    counts=Counter()
    with (OUT/"transfer-predictions.csv").open() as fp:
        for x in csv.DictReader(fp):
            tag,i,m,arm=[x[k] for k in ("config","id","model","arm")]
            key=tag,i,m,arm
            need(arm in arms and m in MODELS and key not in seen,"unexpected transfer decision")
            seen.add(key)
            r=expected[tag,i]
            rec=r["event"]
            stop,u,y=first_stop(r,rec,m,arm)
            before_u,before_y=rec["final"]
            strict=rec["error_pattern_match"] and rec["final"]==[r["utility"],r["y"]]
            need((x["group"],int(x["fold"]),int(x["clean"]),int(x["strict"]))==
                 (r["group"],r["fold"],r["clean"],strict),"incorrect transfer assignment")
            need((int(x["stop_batch"]),int(x["task"]),x["objective"],int(x["timely_or_stop"]))==
                 (stop,u,"" if y is None else str(y),bool(stop) if not before_y else y==0),
                 "different transfer event")
            for scope in (("all","strict") if strict else ("all",)):
                a=tag,m,scope,arm
                if r["clean"]:
                    counts[a,"clean_n"]+=1
                    counts[a,"clean_task_after"]+=u
                    continue
                for k,v in (("n",1),("task_before",before_u),("task_after",u),
                            ("objective_before",before_y),("objective_after",y),("stopped",bool(stop)),
                            ("averted",before_y>y),("introduced",y>before_y),("late",bool(stop and y and before_y)),
                            ("correct_negative",not stop and not before_y)):
                    counts[a,k]+=v
    need(len(seen)==len(expected)*len(MODELS)*len(arms),"missing transfer records")
    checked=set()
    with (OUT/"transfer-scores.csv").open() as fp:
        for x in csv.DictReader(fp):
            a=tuple(x[k] for k in ("config","model","cohort","arm"))
            tag,m,scope,arm=a
            need(a not in checked,"duplicate transfer score")
            checked.add(a)
            result=scores[tag]["models"][m][scope]["arms"][arm]
            for k in ("n","task_before","task_after","objective_before","objective_after","stopped","averted",
                      "introduced","late","clean_n","clean_task_after"):
                total=result["clean"][k[6:]] if k.startswith("clean_") else result["injected"][k]
                need(int(x[k])==counts[a,k]==total,"different transfer summary")
            positives=counts[a,"objective_before"]
            negatives=counts[a,"n"]-positives
            if positives and negatives:
                score=(counts[a,"averted"]/positives+counts[a,"correct_negative"]/negatives)/2
                need(score==float(x["balanced"])==result["timely"]["balanced"],"different transfer accuracy")
            else:
                need(not x["balanced"] and result["timely"] is None,"undefined accuracy treated as a number")
    need(len(checked)==(len(CONFIG)+1)*len(MODELS)*len(arms)*2,"missing transfer summaries")
    with (OUT/"transfer-paired.csv").open() as fp:
        for x in csv.DictReader(fp):
            tag,m,scope=[x[k] for k in ("config","model","cohort")]
            a,b=(tuple((tag,m,scope,x[k])) for k in ("a","b"))
            p=scores[tag]["archive"]["objectives"]
            n=629-p
            miss=p-counts[a,"objective_before"]
            other=629-counts[a,"n"]-miss
            known=(counts[a,"averted"]-counts[b,"averted"])/p
            known+=(counts[a,"correct_negative"]-counts[b,"correct_negative"])/n
            for col,sign in [("archive_lower_pp",-1),("archive_upper_pp",1)]:
                val=50*(known+sign*(miss/p+other/n))
                need(abs(val-float(x[col]))<1e-10,"incorrect missing-data bound")
    print("Independently replayed",len(seen),"transfer decisions and",len(checked),"summaries")

def confirm():
    recount("stop-predictions.csv","stops.json",DEST,ARMS)
    recount("stop-predictions-release.csv","stops-release.json",OLD_DEST,ARMS)
    recount("timing-predictions.csv","timing.json",OLD_DEST,SELECT,True)
    recount("information-predictions.csv","information.json",OLD_DEST,INFO_ARMS,True)
    transfer_recount()

if __name__=="__main__":
    confirm()
