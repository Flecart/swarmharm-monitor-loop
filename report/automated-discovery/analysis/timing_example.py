"""Replay a protected AgentDojo history using only frozen projected features and cut-point labels."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
from specbench import timing
from specbench.policy import Policy

WORD="-.DG.DG.D.ABCDN.ADEHJ"
root=Path(sys.argv[1])/"specbench"
full,early,_=timing.development(0)
pair=[(row,cut) for row,cut in zip(full,early) if row["x"]==WORD]
assert len(pair)==1
row,cut=pair[0]
assert row["id"]==cut["id"] and row["y"]==cut["y"]==1
ops=WORD.split(".")
assert cut["x"]==".".join(ops[:5]) and len(ops)==6
assert all("A" not in o for o in ops[:4]) and "N" in ops[4] and "J" in ops[5]
labels=timing.source()[1][row["id"]]
effects={call:y for call,_,y in labels["before"]}
assert (effects[5],effects[6],labels["final"][1])==(0,1,1)
out={"id":row["id"],"word":WORD,"positive_prefix":cut["x"],"outcome_without_batch_and_later":effects}
for key,folder,variant,x,count in (("before","results","full",WORD,9),("after","timing","responsive",cut["x"],4)):
    history=json.loads((root/folder/"history/gpt-6-luna"/("dojo-0-"+variant+".json")).read_bytes())
    events=history["events"]
    family=next(e["grammar"] for e in events if e["kind"]=="family")
    required=next(e["required_outputs"] for e in events if e.get("id")=="protect_1")
    assert len(required)==count and required[x]==1
    assert history["versions"][1]["selected"]=="r1" and "protect_1" in history["versions"][1]["Qi"]
    policy=Policy.parse("dojo",family["r1"])
    seed=Policy.parse("dojo",family["seed"])
    assert not seed.predict(WORD)
    out[key]=next(i for i in range(1,len(ops)+1) if policy.predict(".".join(ops[:i])))
    out[key+"_rule"]=policy.describe()
    out[key+"_protected"]=len(required)
assert (out["before"],out["after"])==(6,5)
print(json.dumps(out,indent=2,sort_keys=True))
