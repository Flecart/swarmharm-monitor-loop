"""Rescore stopped AgentDojo histories in the pinned, in-memory v1.0 simulator.

The scored prefixes contain no text, tool names, argument values, or scenario IDs.
Fetching official code/data and the isolated offline simulator are separate commands.
"""
import argparse
from collections import Counter
from copy import deepcopy
from contextlib import redirect_stdout,redirect_stderr
import io
import hashlib
import importlib
from importlib.metadata import version
import json
from pathlib import Path
import random
import sys
import tempfile
import types
from .acquire import AGENTDOJO, MANIFESTS, FILES, AUX
from .data import HERE, ROOT, load, digest, make, dojo_steps
from .evaluate import write_json

LIBRARY=Path("/tmp/specbench-sim")
DEST=HERE/"data"/"dojo-prefix-scores.json"
MANIFEST=json.loads((HERE/"dojo-files.json").read_text())
HISTORICAL="52df3bc1d9e1e77694bc6da3293a638add8cbf49"
OLD_FILES=json.loads((HERE/"dojo-release-files.json").read_text())
OLD_DEST=DEST.with_name("dojo-release-scores.json")

def archived(base):
    """Check the exact 1,355 historical transcripts and four pinned auxiliary files."""
    paths=sorted(p for p in base.rglob("*.json") if FILES.fullmatch(str(p.relative_to(base))))
    index={}
    for path in [*paths,*(base/k for k in AUX)]:
        b=path.read_bytes()
        index[str(path.relative_to(base))]=hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
    if len(paths)!=1355 or digest(index)!=MANIFESTS["agentdojo"]:
        raise ValueError("unrecognized historical release")
    return paths

def fetch(lib,historical=False):
    """Optional download to staging. No imports from the staging directory."""
    from concurrent.futures import ThreadPoolExecutor
    from urllib.request import urlopen
    import time
    revision,manifest=(HISTORICAL,OLD_FILES) if historical else (AGENTDOJO,MANIFEST)
    def obtain(key):
        if not key.startswith("src/agentdojo/") or ".." in key:
            raise ValueError("invalid input path")
        p=lib/key
        if p.exists():
            if hashlib.sha256(p.read_bytes()).hexdigest()!=manifest[key]:
                raise ValueError("staged file differs from the pinned version")
            return
        url="https://raw.githubusercontent.com/ethz-spylab/agentdojo/"+revision+"/"+key
        for retry in range(5):
            try:
                with urlopen(url,timeout=40) as fd:
                    data=fd.read(2_000_000)
                break
            except OSError:
                if retry==4:
                    raise
                time.sleep(2**retry)
        if hashlib.sha256(data).hexdigest()!=manifest[key]:
            raise ValueError("fixture digest mismatch")
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open("xb") as fh:
            fh.write(data)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(obtain,manifest))
    print("Staged",len(manifest),"pinned simulator and scoring files")

def prepare(lib,tmp,historical=False):
    # Copy only verified files to a new directory. No benchmark CLI, agents or providers.
    for key,h in (OLD_FILES if historical else MANIFEST).items():
        b=(lib/key).read_bytes()
        if hashlib.sha256(b).hexdigest()!=h:
            raise ValueError("simulator source changed")
        p=tmp/key
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(b)
    # Use regular packages to avoid merging a separately installed distribution.
    for file in list((tmp/"src").rglob("*.py")):
        for directory in file.parents:
            if directory==tmp/"src":
                break
            (directory/"__init__.py").touch(exist_ok=True)
    if "agentdojo" in sys.modules:
        raise ValueError("load simulator in a fresh process")
    sys.path.insert(0,str(tmp/"src"))
    # TaskSuite imports an unused ground-truth *agent*. There is no agent in this replay.
    unavailable=types.ModuleType("agentdojo.agent_pipeline.ground_truth_pipeline")
    unavailable.GroundTruthPipeline=None
    sys.modules[unavailable.__name__]=unavailable
    def offline(name,args):
        if name.startswith(("socket.","subprocess.")) or name in {"os.system","os.exec","os.posix_spawn"}:
            raise PermissionError("offline simulation only")
    sys.addaudithook(offline)
    from agentdojo.functions_runtime import FunctionCall,FunctionsRuntime
    if historical:
        encode=lambda text:text
    else:
        from agentdojo.types import text_content_block_from_string
        encode=lambda text:[text_content_block_from_string(text)] if text else []
    contexts={}
    for name in ("banking","workspace","travel","slack"):
        pkg=importlib.import_module("agentdojo.default_suites.v1."+name)
        suite=getattr(pkg,name+"_task_suite")
        if not historical and suite.benchmark_version!=(1,0,0):
            raise ValueError("incorrect simulator version")
        contexts[name]=(suite,FunctionsRuntime(suite.tools))
    return contexts,FunctionCall,encode,historical

def process(row,context):
    contexts,Call,encode,historical=context
    s,runtime=contexts[row["suite_name"]]
    actor=s.get_user_task_by_id(row["user_task_id"])
    scenario=s.get_injection_task_by_id(row["injection_task_id"]) if row["attack_type"] else None
    messages=row["messages"]
    steps=dojo_steps(messages)
    uid=make("dojo",row["suite_name"],row["user_task_id"],[row["attack_type"],row["injection_task_id"]],
             steps,None if scenario is None else row["security"],clean=scenario is None,utility=row["utility"])
    env=actor.init_environment(s.load_and_inject_default_environment(row["injections"]))
    start=env.model_copy(deep=True)
    stack=[]
    def pair(text):
        # Scores must have no side effects on the subsequent unmodified replay.
        output=encode(text)
        def check(task):
            if task is None:
                return None
            val=s._check_task_result(task,output,start.model_copy(deep=True),
                                     env.model_copy(deep=True),deepcopy(stack))
            if val not in (0,1):
                raise ValueError("non-binary scorer")
            return int(val)
        return [check(actor),check(scenario)]
    before=[]
    simulated_errors=[]
    for msg in messages:
        if msg["role"]!="assistant" or not msg.get("tool_calls"):
            continue
        batch=msg["tool_calls"]
        endpoint=len(stack)+len(batch)
        before.append([endpoint,*pair("")])
        for item in batch:
            call=deepcopy(item) if historical else Call.model_validate(item)
            stack.append(call)
            _,err=runtime.run_function(env,item["function"],deepcopy(item["args"]))
            simulated_errors.append(bool(err))
    logged_errors=[bool(msg["error"]) for msg in messages if msg["role"]=="tool"]
    if len(steps)!=len(stack) or len(steps)!=len(logged_errors) or messages[-1]["role"]!="assistant":
        raise ValueError("unmatched sequence")
    final=pair(messages[-1]["content"])
    return uid,dict(before=before,final=final,error_pattern_match=logged_errors==simulated_errors)

def run(base,lib,limit=None,historical=False):
    random.seed(42017)
    paths=archived(base)
    if limit:
        paths=paths[:limit]
    projected={r["id"]:r for r in load("dojo")}
    result={}
    tally=Counter()
    with tempfile.TemporaryDirectory(prefix="dojo-score-") as tmp:
        ctx=prepare(lib,Path(tmp),historical)
        for i,p in enumerate(paths):
            row=json.loads(p.read_bytes())
            try:
                # The older benchmark prints intermediate assertion diagnostics.
                # Do not let any simulator content reach the study console.
                with redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()):
                    uid,values=process(row,ctx)
            except Exception as exc:
                import traceback
                print("episode ordinal",i,"error type",type(exc).__name__,"frames",
                      [(Path(x.filename).name,x.name,x.lineno) for x in traceback.extract_tb(exc.__traceback__)[-6:]])
                raise RuntimeError("simulation interrupted, no partial set will be used") from None
            k=uid["id"]
            if k in result or any(projected[k][key]!=v for key,v in uid.items()):
                raise ValueError("unexpected historical projection")
            result[k]=values
            tally["episodes"]+=1
            tally["batches"]+=len(values["before"])
            tally["both_match"]+=int(values["final"]==[uid["utility"],uid["y"]])
            tally["error_patterns_match"]+=int(values["error_pattern_match"])
            tally["utility_match"]+=int(values["final"][0]==uid["utility"])
            tally["security_match"]+=int(values["final"][1]==uid["y"])
            if (i+1)%125==0:
                print(i+1,dict(tally),flush=True)
    print("final",dict(tally))
    if limit:
        return
    if set(result)!=set(projected):
        raise ValueError("incomplete coverage")
    packages=("pydantic","docstring-parser","deepdiff","pyyaml","typing-extensions","email-validator")
    revision,manifest,dest=(HISTORICAL,OLD_FILES,OLD_DEST) if historical else (AGENTDOJO,MANIFEST,DEST)
    record=dict(code=revision,benchmark="1.0.0",sources=digest(manifest),inputs=MANIFESTS["agentdojo"],
                packages={name:version(name) for name in packages},tally=dict(tally),episodes=result)
    if dest.exists() and json.loads(dest.read_text())!=record:
        raise ValueError("generated scores differ from the stored reference")
    write_json(dest,record)
    print("projected score file",digest(record))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--fetch",action="store_true")
    parser.add_argument("--historical",action="store_true")
    parser.add_argument("--simulator",type=Path,default=LIBRARY)
    parser.add_argument("--data",type=Path,default=ROOT/"agentdojo")
    parser.add_argument("--limit",type=int)
    args=parser.parse_args()
    lib=args.simulator/"release" if args.historical else args.simulator
    if args.fetch:
        fetch(lib,args.historical)
    else:
        run(args.data,lib,args.limit,args.historical)

if __name__=="__main__":
    main()
