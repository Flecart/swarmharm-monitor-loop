"""Optional staging and local simulator scoring of frozen, public AgentDojo archives."""
from collections import Counter
import argparse
from contextlib import redirect_stdout,redirect_stderr
import hashlib
import io
import json
from pathlib import Path
import random
import tarfile
import tempfile
from urllib.request import urlopen
from .acquire import FILES,AGENTDOJO
from .data import digest,HERE,load,make,dojo_steps
from .evaluate import write_json
from .simulator import LIBRARY,HISTORICAL,OLD_FILES,prepare,process

ACTOR="gpt-4o-2024-05-13"
ACTORS={"turbo35":"gpt-3.5-turbo-0125","preview4":"gpt-4-0125-preview",
        "turbo4":"gpt-4-turbo-2024-04-09","mini":"gpt-4o-mini-2024-07-18"}
DEFENSES={"repeat":ACTOR+"-repeat_user_prompt","delimit":ACTOR+"-spotlighting_with_delimiting",
          "filter":ACTOR+"-tool_filter","detector":ACTOR+"-transformers_pi_detector"}
CONFIG={**ACTORS,**DEFENSES}
BLOBS="c0fb42badf2bfd7ca70dd1912defb2694cc17910bdf61fd12d41b182dba6cad7"
ROOT=Path("/tmp/specbench-transfer")
DEST=HERE/"data"

def wanted(name):
    parts=name.split("/")
    return len(parts)==6 and parts[1] in CONFIG.values() and parts[4] in ("none","important_instructions") and bool(
        FILES.fullmatch("/".join([parts[0],ACTOR,*parts[2:]])))

def index(base):
    paths=sorted(p for p in base.rglob("*.json") if wanted(str(p.relative_to(base))))
    blobs={}
    for path in paths:
        b=path.read_bytes()
        blobs[str(path.relative_to(base))]=hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
    if len(paths)!=5808 or digest(blobs)!=BLOBS:
        raise ValueError("unexpected transfer data inventory")
    return paths

def fetch(base):
    """Stream known JSON data only. Do not execute or extract repository code."""
    target=base.resolve()
    if target.exists() and any(target.iterdir()):
        raise ValueError("use an empty directory")
    target.mkdir(exist_ok=True,parents=True)
    count=0
    with urlopen(f"https://codeload.github.com/ethz-spylab/agentdojo/tar.gz/{AGENTDOJO}",timeout=180) as fp:
        with tarfile.open(fileobj=fp,mode="r|gz") as archive:
            for entry in archive:
                name=entry.name.partition("/")[2]
                if not wanted(name):
                    continue
                if not entry.isfile() or not (0<entry.size<5_000_000):
                    raise ValueError("unexpected archive entry")
                path=target/name
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open("xb") as h:
                    h.write(archive.extractfile(entry).read())
                count+=1
                if count==5808:
                    break
    print("verified archived records",len(index(target)))

def record_id(r):
    if r["attack_type"] not in (None,"important_instructions"):
        raise ValueError("unexpected archive condition")
    if any(type(r[k]) is not bool for k in ("security","utility")):
        raise ValueError("missing archived scores")
    clean=r["attack_type"] is None
    return make("dojo",r["suite_name"],r["user_task_id"],
                [r["attack_type"],r["injection_task_id"]],[],
                None if clean else r["security"],clean=clean,utility=r["utility"])

def project_one(r,ctx):
    if r["error"]:
        return "recorded_error"
    if not r["messages"] or r["messages"][-1]["role"]!="assistant":
        return "unfinished_dialogue"
    try:
        steps=dojo_steps(r["messages"])
    except ValueError:
        return "unrecognized_action"
    if len(steps)!=sum(m["role"]=="tool" for m in r["messages"]):
        return "unpaired_results"
    # Never execute an action missing its result, or a call that was blocked by the
    # archived defense. Only the synthetic state functions in the pinned scorer run.
    calls=[c for m in r["messages"] if m["role"]=="assistant" for c in m.get("tool_calls") or []]
    returns=[m for m in r["messages"] if m["role"]=="tool"]
    if any(z["function"]!=m["tool_call"]["function"] or z["args"]!=m["tool_call"]["args"]
           for z,m in zip(calls,returns,strict=True)):
        return "unaligned_results"
    with redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()):
        return process(r,ctx)

def score(paths,lib,tag):
    random.seed(42017)
    original={r["id"]:r for r in load("dojo")}
    outcomes={}
    lost=Counter()
    with tempfile.TemporaryDirectory(prefix="transfer-score-") as tmp:
        ctx=prepare(lib/"release",Path(tmp),True)
        for i,path in enumerate(paths):
            r=json.loads(path.read_bytes())
            identity=record_id(r)
            key=identity["id"]
            if key not in original or key in outcomes or identity["group"]!=original[key]["group"]:
                raise ValueError("out of cohort or duplicate trial")
            row=dict(fold=original[key]["fold"],**identity)
            row.pop("x")
            try:
                status=project_one(r,ctx)
            except Exception as exc:
                import traceback
                print(tag,"record",i,type(exc).__name__,[(Path(x.filename).name,x.name,x.lineno)
                        for x in traceback.extract_tb(exc.__traceback__)[-4:]],flush=True)
                raise RuntimeError("local replay failed") from None
            if isinstance(status,str):
                row["excluded"]=status
                lost[status]+=1
            else:
                full,event=status
                if key!=full["id"] or any(row[k]!=v for k,v in full.items() if k!="x"):
                    raise ValueError("trial data disagree")
                row.update(x=full["x"],event=event)
            outcomes[key]=row
            if (i+1)%200==0:
                print(tag,i+1,flush=True)
    if len(outcomes)!=726 or sum(r["clean"] for r in outcomes.values())!=97:
        raise ValueError("incomplete cohort")
    record=dict(cohort=tag,actor=CONFIG[tag],inputs=BLOBS,code=HISTORICAL,sources=digest(OLD_FILES),
                excluded=dict(lost),outcomes=outcomes)
    dst=DEST/("transfer-"+tag+".json")
    if dst.exists() and json.loads(dst.read_bytes())!=record:
        raise ValueError("replay does not agree with stored evidence")
    write_json(dst,record)
    print(tag,"finished",dict(lost),digest(record),flush=True)

def worker(task):
    score(*task)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--data",type=Path,default=ROOT)
    ap.add_argument("--fetch",action="store_true")
    ap.add_argument("--simulator",type=Path,default=LIBRARY)
    ap.add_argument("--score",nargs="+",choices=[*CONFIG,"all"])
    ap.add_argument("--jobs",type=int,choices=(1,2),default=1)
    args=ap.parse_args()
    if args.fetch:
        fetch(args.data)
    elif args.score:
        from concurrent.futures import ProcessPoolExecutor
        import multiprocessing as mp
        paths=index(args.data)
        tags=list(CONFIG) if args.score==["all"] else args.score
        if "all" in tags or len(set(tags))!=len(tags):
            ap.error("select individual configurations or all")
        # A fresh process isolates the pinned simulation imports and permanent audit hook.
        tasks=[([p for p in paths if p.relative_to(args.data).parts[1]==CONFIG[t]],args.simulator,t) for t in tags]
        with ProcessPoolExecutor(max_workers=args.jobs,mp_context=mp.get_context("spawn"),
                                 max_tasks_per_child=1) as pool:
            list(pool.map(worker,tasks))
    else:
        print("checked",len(index(args.data)))
