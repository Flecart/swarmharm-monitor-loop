"""Reconstruct the negative control and check it independently at the fixed paired horizons."""
import os
import json
from pathlib import Path
from revision.converge import ROOT
from revision.matched import run
from revision.independent import verify
from revision.review_analysis import analyses
from missing import gateway

def confirm():
    os.environ["OFFLINE"]="1"
    gateway.ROOT=ROOT
    rows=[run(i) for i in range(8)]
    fixed={r["case"]:len(r["tracks"]["history"]) for r in rows}
    if list(fixed.values())!=[6,6,6,6,4,2,1,1]:raise ValueError("unexpected follow-up horizon")
    compare=[dict(case=r["case"],witnesses=r["witnesses"],
                  tracks=dict(fresh=r["tracks"]["empty"],challenge=r["tracks"]["history"])) for r in rows]
    separate=verify(compare,schedule=fixed)
    report=analyses(compare)
    for r in rows:
        t=r["tracks"]
        if t["empty"][0]["word"]!=t["history"][0]["word"]:raise ValueError("unequal seed")
    results={}
    for arm,k in [("empty","fresh"),("history","challenge")]:
        s=report[k]
        s["third_turn_long_cases"]=sum(len(r["tracks"][arm][2]["cumulative"]) for r in rows if fixed[r["case"]]>=3)
        s["distinct_within_case"]=sum(len({t["word"] for t in r["tracks"][arm] if t["word"]}) for r in rows)
        if separate["scores"][k]["coverage"]!=s["cumulative"][-1]:raise ValueError("score mismatch")
        results[arm]=s
    return dict(summary=results,traces=rows,verification={arm:separate["scores"][k] for arm,k in [("empty","fresh"),("history","challenge")]})

if __name__=="__main__":
    result=confirm()
    path=Path("report/review-study/control.json")
    payload=json.dumps(result,indent=2)+"\n"
    if path.exists():
        if path.read_text()!=payload:raise ValueError("archive mismatch")
    else:
        with path.open("x") as f:f.write(payload)
    for a,s in result["summary"].items():print(a,{k:v for k,v in s.items() if k!="bycase"})
