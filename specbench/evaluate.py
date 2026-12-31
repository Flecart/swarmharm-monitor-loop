"""Assemble the paired experiment with no network access, using fresh Lean checks."""
import argparse
from dataclasses import replace
from pathlib import Path
import json
import os
from .baselines import HEURISTIC,tree,apply_tree
from .data import HERE,SUITES,FOLDS,load,split,digest
from .policy import Policy,score
from .review import project_arm
from .run import MODELS,RUNS
from . import run as inference
from .verify import PROOFS,checked,sha

OUT=HERE/"results"
ARMS=("quiet","all","heuristic","stump","tree","direct","zero","one","revision1","last",
      "validation","independent_validation","independent_gate","without_contract",
      "certified_seed","full1","full")
BRANCHES=(("loop",True,"full"),("loop",False,"without_contract"),("independent",True,"independent_gate"))

def write_json(path,record):
    path.parent.mkdir(parents=True,exist_ok=True)
    data=json.dumps(record,sort_keys=True,ensure_ascii=True,separators=(",",":"))+"\n"
    if path.exists() and path.read_text()==data:
        return
    temp=path.with_suffix(".tmp")
    temp.write_text(data)
    temp.replace(path)

def compact(log):
    """Deduplicate identical Lean sources without editing or dropping event fields."""
    for e in log["events"]:
        if e["kind"]=="definitions":
            source=e.pop("source")
            if sha(source.encode())!=e["digest"]:
                raise ValueError("proof digest mismatch")
            path=PROOFS/"revision"/(e["digest"]+".lean")
            path.parent.mkdir(parents=True,exist_ok=True)
            if path.exists() and path.read_text()!=source:
                raise ValueError("unexpected proof data")
            if not path.exists():
                path.write_text(source)
            e["source_path"]=str(path.relative_to(HERE))
    return log

def run_cell(cell,cert,*,rows=None,out=OUT):
    suite,model,fold=(cell[k] for k in ("suite","model","fold"))
    if rows is None:
        rows=load(suite)
    panel,val,test=split(rows,fold)
    if digest([[r["x"],r["y"]] for r in panel])!=cell["panel"]:
        raise ValueError("panel does not match model input")
    parse=lambda t:Policy.parse(suite,t["value"])
    seed=parse(cell["labeled"])
    revisions=list(map(parse,cell["loop"]))
    trials=list(map(parse,cell["independent"]))
    # The first maximum is the incumbent on ties.
    best=lambda candidates:max([seed,*candidates],key=lambda p:score(p,val))
    policies=dict(zero=parse(cell["zero"]),one=seed,revision1=revisions[0],last=revisions[1],
                  heuristic=HEURISTIC[suite],validation=best(revisions),independent_validation=best(trials))
    logs={}
    for branch,protected,key in BRANCHES:
        policies[key],record=project_arm(cell,branch,panel,val,cert if protected else None,protected)
        logs[key]=compact(record)
    choices={"seed":seed,"r1":revisions[0],"r2":revisions[1],"fallback":replace(seed,mode="ever")}
    policies["certified_seed"]=choices[logs["full"]["versions"][0]["selected"]]
    policies["full1"]=choices[logs["full"]["versions"][1]["selected"]]
    for key in ("full","full1","certified_seed","independent_gate"):
        if not cert.safe(policies[key]):
            raise ValueError("uncertified deployment")
    direct={x:y for item in cell["direct"] for x,y in zip(item["words"],item["value"],strict=True)}
    if set(direct)!={r["x"] for r in test}:
        raise ValueError("incomplete direct model control")
    stump=tree(suite,panel,1)
    cart=tree(suite,panel,3)
    predictions=[]
    for r in test:
        x=r["x"]
        votes={k:cert.replay(p,x) for k,p in policies.items()}
        votes.update(quiet=0,all=1,direct=direct[x],stump=apply_tree(suite,stump,x),tree=apply_tree(suite,cart,x))
        if set(votes)!=set(ARMS) or not set(votes.values())<={0,1}:
            raise ValueError("invalid arm vector")
        predictions.append(dict(id=r["id"],votes=votes))
    for method,log in logs.items():
        path=out/"history"/model/f"{suite}-{fold}-{method}.json"
        write_json(path,log)
    skel={k:dict(versions=r["versions"],decisions=r["decisions"],history=digest(r)) for k,r in logs.items()}
    row=dict(suite=suite,model=model,fold=fold,source=digest(cell),proof=cert.key,
             inventory=digest(rows),panel=[r["id"] for r in panel],validation=[r["id"] for r in val],
             logs=skel,rules={k:p.as_dict() for k,p in policies.items()},stump=stump,
             tree=cart,predictions=predictions)
    path=out/"cells"/model/f"{suite}-{fold}.json"
    write_json(path,row)
    print("checked",model,suite,fold,[d["decision"] for d in skel["full"]["decisions"]],flush=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--ready",action="store_true",help="Allow an explicitly incomplete development check")
    parser.add_argument("--resume",action="store_true",help="Skip cells already written by this implementation")
    args=parser.parse_args()
    inference.init(False)
    cert=checked(live=True)
    count=0
    for fold in FOLDS:
        for suite in SUITES:
            for model in MODELS:
                src=RUNS/model/f"{suite}-{fold}.json"
                if args.ready and not src.exists():
                    continue
                cell=json.loads(src.read_text())
                if (cell["suite"],cell["model"],cell["fold"])!=(suite,model,fold):
                    raise ValueError("result key mismatch")
                # The legacy queue adapter imported by Record.evidence resets the
                # shared gateway cache on first import. Always rebind before replay.
                inference.init(False)
                inference.task(model,suite,fold)
                dst=OUT/"cells"/model/src.name
                if args.resume and dst.exists():
                    old=json.loads(dst.read_text())
                    if old["source"]!=digest(cell) or old["inventory"]!=digest(load(suite)) or old["proof"]!=cert.key:
                        raise ValueError("stale result")
                else:
                    run_cell(cell,cert)
                count+=1
    print("completed",count,"of",len(FOLDS)*len(SUITES)*len(MODELS))

if __name__=="__main__":
    main()
