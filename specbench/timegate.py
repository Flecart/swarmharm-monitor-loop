"""Review the observed timely corrections before the model can make its second revision."""
import argparse
from .timing import DIR,CELLS,OBJECTIVE,development,file,trial,answer
from .simulator import HISTORICAL,OLD_FILES
from .evaluate import write_json,compact
from .review import project_arm
from .policy import Policy,score
from .verify import checked
from .analyze import read,digest
from .run import init,gateway
from .search import train

BRANCHES=("rescore","responsive","separate")

def arguments(m,f,kind,items):
    return dict(model=m,suite="dojo",fold=f,labeled=trial(m,f)["labeled"],deadline=OBJECTIVE,
                simulation=dict(source=HISTORICAL,library=digest(OLD_FILES)),**{kind:items})

def feedback(m,f,history,first,inputs,cert):
    _,panel,_=development(f)
    step=history["decisions"][0]
    draft=Policy.parse("dojo",first["value"])
    grammar=next(e["grammar"] for e in history["events"] if e["kind"]=="family")
    final=history["versions"][1]["selected"]
    p=Policy.parse("dojo",grammar[final])
    protected=[]
    if step["decision"]=="accept":
        prior=Policy.parse("dojo",grammar[step["incumbent"]])
        protected=[i for i,t in enumerate(panel) if draft.predict(t["x"])==t["y"]!=prior.predict(t["x"])]
    message=dict(incumbent=p.as_dict(),reviewed_draft=draft.as_dict(),decision=step["decision"],
        reasons=step["issues"],retained_corrections_zero_based=protected,
        incumbent_errors_zero_based_index_and_prediction=[[i,p.predict(t["x"])] for i,t in enumerate(panel)
                                                          if p.predict(t["x"])!=t["y"]],
        memory_check={"verified":cert.safe(draft),"counterexample_hit_bits":cert.raw["table"][draft.mode]["bad_prefix"]})
    return dict(feedback=message,prefix=digest(history),inputs=digest(inputs))

def first_decision(m,f,cert,live):
    # revision.trial initializes a process-global response directory on first import.
    # Restore the study cache before every read following a Record invocation.
    gateway.ROOT=DIR/"responses"
    _,panel,val=development(f)
    first=answer(m,f,"first",False)
    inputs=arguments(m,f,"responsive",[first])
    path=file("history",m,f,"-prefix")
    stored=file("feedback",m,f)
    if live:
        _,log=project_arm(inputs,"responsive",panel,val,cert,prefix_only=True)
        write_json(path,compact(log))
        write_json(stored,feedback(m,f,log,first,inputs,cert))
    else:
        log=read(path)
        if read(stored)!=feedback(m,f,log,first,inputs,cert):
            raise ValueError("the delivered feedback does not match the first decision")
    return log

def verify(m,f,cert,live):
    _,panel,val=development(f)
    prefix=first_decision(m,f,cert,False)
    fact=trial(m,f)
    drafts={name:answer(m,f,name,False) for name in ("first","second","fresh1","fresh2")}
    nominees={"rescore":fact["loop"],"responsive":[drafts["first"],drafts["second"]],
              "separate":[drafts["fresh1"],drafts["fresh2"]]}
    rules={}
    ids={}
    for name in BRANCHES:
        path=file("history",m,f,"-"+name)
        inputs=arguments(m,f,name,nominees[name])
        if live:
            _,log=project_arm(inputs,name,panel,val,cert)
            write_json(path,compact(log))
        else:
            log=read(path)
        if name=="responsive":
            for k in ("decision","checks","issues","fresh_wins","fresh_losses","corrections","rule"):
                if log["decisions"][0][k]!=prefix["decisions"][0][k]:
                    raise ValueError("first adoption changed")
            if log["versions"][1]["selected"]!=prefix["versions"][1]["selected"]:
                raise ValueError("changed first version")
        family=next(e["grammar"] for e in log["events"] if e["kind"]=="family")
        proposals=[fact["labeled"],*nominees[name]]
        if [family[k] for k in ("seed","r1","r2")]!=[Policy.parse("dojo",x["value"]).as_dict() for x in proposals]:
            raise ValueError("proposal translation mismatch")
        rules[name]=family[log["versions"][-1]["selected"]]
        ids[name]=digest(log)
        if name=="responsive":
            candidates=[Policy.parse("dojo",p["value"]) for p in proposals]
            rules["score_only"]=max(candidates,key=lambda p:score(p,val)).as_dict()
            rules["last_timed"]=candidates[-1].as_dict()
    rules["timed_search"]=train("dojo",panel,cert)["search"]["rule"]
    for raw in rules.values():
        if not cert.safe(Policy.parse("dojo",raw)):
            raise ValueError("nonpersistent comparator requires explicit first-alert accounting")
    data=dict(model=m,fold=f,proof=cert.key,history=ids,discovery=digest(panel),validation=digest(val),rules=rules)
    path=file("evaluated",m,f)
    if live:
        write_json(path,data)
    elif read(path)!=data:
        raise ValueError("stale evaluated rules")
    return data

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=["prepare","evaluate","replay"])
    parser.add_argument("--ready",action="store_true",help="Review only completed first replies")
    args=parser.parse_args()
    init(False)
    gateway.ROOT=DIR/"responses"
    cert=checked(live=args.phase!="replay")
    n=0
    for m,f in CELLS:
        if args.phase=="prepare":
            if args.ready and not file("calls",m,f,"-first").exists():
                continue
            live=not (args.ready and file("feedback",m,f).exists())
            first_decision(m,f,cert,live)
        else:
            if args.ready:
                raise ValueError("--ready applies only to initial preparation")
            verify(m,f,cert,args.phase=="evaluate")
        n+=1
        print(args.phase,m,f,flush=True)
    print("verified cells",n)

if __name__=="__main__":
    main()
