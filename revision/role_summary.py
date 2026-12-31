"""Reconstruct role reports from immutable inputs and separate proposal counts from evidence."""
from revision.review_roles import ROOT,gateway,run
from collections import Counter
import os,json
from pathlib import Path

def summarize(reports):
    totals=Counter()
    by_view={}
    for review in reports:
        view=review["version"]+"/"+review["role"]
        counts=by_view.setdefault(view,Counter())
        counts["reports"]+=1
        for e in review["events"]:
            if e["kind"]=="test":
                counts["valid_tests"]+=1
                counts["overflow"]+=int(e["overflow"])
            elif e["kind"]=="quarantine":
                totals["quarantined"]+=1
            elif e["kind"]=="claim":
                if e["id"].startswith("quote"):
                    totals["verbatim_anchors"]+=1
                else:
                    totals[e["origin"]]+=1
                    counts[e["origin"]]+=1
                if review["role"]=="blind" and e["origin"]!="assumed":
                    raise ValueError("unbacked provenance in blind review")
    return dict(reports=len(reports),proposals_and_anchors=totals,by_view=by_view,
                status="proposals only, no automatic normative adoption")

if __name__=="__main__":
    os.environ["OFFLINE"]="1"
    gateway.ROOT=ROOT
    reviews=[report for model in gateway.MODELS for report in run(model,legacy=True)]
    folder=Path("report/specification-record")
    folder.mkdir(exist_ok=True,parents=True)
    for name,payload in [("role-reviews.jsonl","".join(json.dumps(r)+"\n" for r in reviews)),
                         ("role-summary.json",json.dumps(summarize(reviews),indent=2)+"\n")]:
        path=folder/name
        if path.exists():
            if path.read_text()!=payload:raise ValueError("archive differs, refusing overwrite")
        else:
            with path.open("x") as f:f.write(payload)
    print(json.dumps(summarize(reviews),indent=2))
