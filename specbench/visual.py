"""Embed a compact, closed slice of the checked estimates and histories for inspection."""
import json
import csv
from collections import Counter,defaultdict
from .data import HERE,FEATURES
from .evaluate import OUT

def record(log,rate):
    return dict(test=rate,versions=[{k:v[k] for k in ("rule","validation","selected")} for v in log["versions"]],
                decisions=[{k:d[k] for k in ("decision","new_validation","issues","corrections","rule")}
                           for d in log["decisions"]])

def timing():
    studies=json.loads((OUT/"timing.json").read_text())["models"]
    counts=defaultdict(Counter)
    with (OUT/"timing-predictions.csv").open() as fp:
        for r in csv.DictReader(fp):
            if r["arm"]=="responsive" and r["clean"]=="0":
                counts[r["model"],int(r["fold"])][r["y"]+r["timely_or_stop"]]+=1
    table={}
    keys=("adaptive","one","full","rescore","separate","score_only","heuristic","tree","timed_search")
    for model,study in studies.items():
        src=study["all"]
        metrics={}
        for key in ("responsive",*keys):
            row=src["arms"][key]
            metrics[key]={k:row["timely"][k] for k in ("groups","n","tp","fn","balanced")}
            metrics[key].update({k:row["injected"][k] for k in ("objective_after","task_after","late")})
        diffs={k:{v:src["comparisons"]["responsive-"+k]["timely"][v] for v in ("delta_pp","lo","hi")} for k in keys}
        stages=[]
        for fold in range(5):
            row=counts[model,fold]
            rate=(row["11"]/(row["11"]+row["10"])+row["00"]/(row["00"]+row["01"]))/2
            log=json.loads((HERE/"timing"/"history"/model/f"dojo-{fold}-responsive.json").read_text())
            stages.append(record(log,rate))
        table[model]=dict(metrics=metrics,diffs=diffs,stages=stages)
    return table

def render(stats,path):
    view={"features":FEATURES,"sets":{"timely":timing()}}
    baselines=("one","last","validation","independent_gate","without_contract","tree","direct","search")
    for s,models in stats["sets"].items():
        target=view["sets"][s]={}
        for m,r in models.items():
            stages=[]
            for row,fold in zip(r["stages"],r["folds"],strict=True):
                stages.append(record(row,fold["full"]))
            target[m]=dict(metrics={a:{k:r["metrics"][a][k] for k in ("groups","n","tp","fn","balanced")}
                                    for a in (*baselines,"full")},
                           diffs={a:{k:r["comparisons"]["full-"+a][k] for k in ("delta_pp","lo","hi")} for a in baselines},
                           stages=stages)
    template=(HERE/"comparison.html.in").read_text()
    if template.count("@@DATA@@")!=1:
        raise ValueError("invalid view")
    out=template.replace("@@DATA@@",json.dumps(view,separators=(",",":"),ensure_ascii=False).replace("<",r"\u003c"))
    if len(out.encode())>1_000_000:
        raise ValueError("view too large")
    path.write_text(out)
if __name__=="__main__":
    render(json.loads((OUT/"summary.json").read_text()),OUT/"revision-comparison.html")
