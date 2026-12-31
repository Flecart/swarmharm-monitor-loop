"""Append external witnesses and rerun the independent search until no unmet pair remains."""
from pathlib import Path
import json
from revision.converge import score
from revision.independent import _search,_replay,RIVALS
from revision.extension import extend

def close(rows):
    extension=extend()
    if extension["case"]!=2 or extension["stopping"]!="plateau":
        raise ValueError("unexpected extension")
    log=[]
    total=0
    for row in rows:
        i=row["case"]
        tracks=row["tracks"]["challenge"] if i!=2 else extension["steps"]
        words=[t["word"] for t in tracks if t["word"]]
        covered=set()
        for word in words:
            covered.update(_replay(i,word)[0])
        while True:
            pending=[k for k in RIVALS if k not in covered]
            candidates={p:_search((i,),{i:(p,)}) for p in pending}
            search=[(len(v["word"]),v["word"],k) for k,v in candidates.items() if v["word"]]
            event=dict(case=i,covered=sorted(covered),residual_search=candidates)
            log.append(event)
            if not search:
                total+=len(covered)
                break
            _,word,k=min(search)
            hits=set(_replay(i,word)[0])
            if k not in hits or hits!=set(score(i,word)[1]):raise ValueError("replay mismatch")
            event["solver_test"]=word
            covered.update(hits)
    return dict(final=total,solver_tests=sum("solver_test" in e for e in log),checks=log)

if __name__=="__main__":
    import os
    os.environ["OFFLINE"]="1"
    rows=json.loads(Path("report/review-study/comparisons.json").read_text())
    print(json.dumps(close(rows),indent=2))
