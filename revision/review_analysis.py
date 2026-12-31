"""Offline-only reconstruction, independent verification and challenge closure."""
import os
import json
from pathlib import Path
from functools import lru_cache
from collections import Counter
from math import prod
from revision import converge,review_roles,role_summary
from revision.audit_tags import audit
from revision.trial import cases
from revision.gate import policies
from revision.check import probability
from missing import gateway

@lru_cache(None)
def chance(i,k,n):
    fs=policies(cases[i])
    return probability(fs["retain"],fs[k],n)

def analyses(rows):
    summaries=converge.summarize(rows)
    for arm,s in summaries.items():
        bycase=[]
        for row in rows:
            i=row["case"]
            universe={k for k,w in row["witnesses"].items() if w}
            ts=row["tracks"][arm]
            seen=set(ts[-1]["cumulative"])
            lengths=[len(t["word"] or "") for t in ts]
            random=sum(1-prod(1-chance(i,k,n) for n in lengths) for k in universe)
            steps=[]
            for key,word in row["witnesses"].items():
                if key not in universe-seen:continue
                _,hits=converge.score(i,word)
                if key not in hits:raise ValueError("unverified witness")
                steps.append(dict(target=key,word=word,hits=hits))
                seen.update(hits)
            if seen!=universe:raise ValueError("unresolved")
            bycase.append(dict(case=i,lengths=lengths,uniform_expected=random,
                covered=ts[-1]["cumulative"],residual=sorted(universe-set(ts[-1]["cumulative"])),
                external_tests=steps,verified_after=len(seen)))
        s.update(bycase=bycase,actions=sum(sum(r["lengths"]) for r in bycase),
                 uniform_expected=sum(r["uniform_expected"] for r in bycase),
                 mechanisms=sum(len(set(r["covered"])-{"evict"}) for r in bycase),
                 external_tests=sum(len(r["external_tests"]) for r in bycase),
                 plateau_incomplete=sorted(set(s["plateau"])-set(s["complete"])))
    return summaries

def rebuild(path):
    os.environ["OFFLINE"]="1"
    path.mkdir(exist_ok=False,parents=True)
    gateway.ROOT=converge.ROOT
    rows=[converge.run(i) for i in range(8)]
    from revision.independent import verify
    verified=verify(rows)
    results=analyses(rows)
    gateway.ROOT=Path("revision/scoped-role-cache")
    roles=[r for m in gateway.MODELS for r in review_roles.run(m)]
    scoped=role_summary.summarize(roles)
    for file,obj in [("tag-audit",audit()),("scoped-roles",roles),("scoped-summary",scoped),
                     ("comparisons",rows),("verified",verified),("outcomes",results)]:
        (path/(file+".json")).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n")
    for a,s in results.items():
        print(a,{k:v for k,v in s.items() if k!="bycase"})
    print(scoped)

if __name__=="__main__":
    import sys
    rebuild(Path(sys.argv[1]))
