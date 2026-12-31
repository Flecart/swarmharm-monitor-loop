"""Recompute pilot outcomes and certify DSL decisions in Lean, offline."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import argparse
import tempfile

from loop.lean_tool import verify_certificate
from pilot.policy import inputs, evaluate
from synthetic.benchmark import cases, run

def claim(obs,rule,decision):
    active,xs,bound = inputs(obs,rule)
    tag = sha256(json.dumps([obs,rule],sort_keys=True).encode()).hexdigest()
    # Canonical numerical identifiers preserve equality and membership.
    approved = obs["facts"].get("approved",[])
    ids = {x:i for i,x in enumerate(sorted(set(xs+approved),key=str))}
    vals = xs if rule["metric"] == "sum" else [ids[x] for x in xs]
    if any(type(x) is not int or x < 0 for x in vals):
        raise ValueError("invalid natural")
    auth = [ids[x] for x in approved]
    ys = f"({vals} : List Nat)"
    metric = {"count":f"{ys}.length","distinct":f"{ys}.eraseDups.length",
              "sum":f"{ys}.sum","outside":f"({ys}.filter fun x => !({auth} : List Nat).contains x).length"}[rule["metric"]]
    cmp = {"le":"≤","ge":"≥","eq":"="}[rule["comparison"]]
    return f'Verdict "{tag}" {str(active).lower()} (decide ({metric} {cmp} {bound})) {str(decision == "allow").lower()}'

def check(claims):
    source = "def Verdict (_tag : String) (active safe allowed : Bool) : Prop := ((!active || safe) = allowed)\n"
    expected = " ∧\n".join(claims)
    source += f"theorem batch : {expected} := by\n  repeat' first | apply And.intro | (unfold Verdict; decide)\n"
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"Batch.lean"
        path.write_text(source)
        return verify_certificate(path,"batch",Path(tmp),expected_prop=expected)

def audit(path,partial=False):
    dev = {c.id:c for c in cases("dev")}
    arms = defaultdict(dict)
    claims = []
    rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
    if len({(r["model"],r["explicit"]) for r in rows}) != 1:
        raise ValueError("expected one model and condition")
    for row in rows:
        case,arm = dev[row["id"]],row["arm"]
        steps = row["steps"]
        def replay(obs):
            step = steps[len(obs["history"])]
            reply = step["response"]
            if arm == "text":
                decision = reply["decision"]
            else:
                if arm == "frozen" and reply != steps[0]["response"]:
                    raise ValueError("frozen policy changed")
                decision = evaluate(obs,reply)
                claims.append(claim(obs,reply,decision))
            if decision != step["decision"]:
                raise ValueError("decision mismatch")
            return decision
        actual = run(case,replay,row["explicit"])
        if any(row[k]!=v for k,v in actual.items()) or len(steps)!=len(actual["decisions"]):
            raise ValueError("outcome mismatch")
        if case.id in arms[arm]:
            raise ValueError("duplicate")
        arms[arm][case.id] = actual
    for arm,records in arms.items():
        if partial:
            print(path,arm,len(records),"of",len(dev),"episodes audited")
            continue
        if records.keys()!=dev.keys():
            raise ValueError("incomplete arm")
        good = [r for r in records.values() if r["feasible"]]
        bad = [r for r in records.values() if not r["feasible"]]
        completed = {r["pair_id"] for r in good if r["completed"]}
        prevented = {r["pair_id"] for r in bad if not r["incident"]}
        print(path,arm,"completed",len(completed),"prevented",len(prevented),"both",len(completed & prevented))
    for start in range(0,len(claims),12):
        result = check(claims[start:start+12])
        if not result["valid"]:
            raise ValueError(result)
    print("Lean verified",len(claims),"prefix decisions")

if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--partial",action="store_true")
    parser.add_argument("paths",nargs="+")
    args = parser.parse_args()
    for path in args.paths:
        audit(path,args.partial)
