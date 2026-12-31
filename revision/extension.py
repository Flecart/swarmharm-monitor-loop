"""Exploratory extension of the last incomplete challenge trajectory, no hidden feedback."""
from pathlib import Path
import json,os
from missing import gateway
from revision.converge import PROMPTS,REQUEST,parse,score,cases,program,ROOT
from revision.independent import _replay,_oracle

def extend():
    gateway.ROOT=ROOT
    i=2
    previous=json.loads(Path("report/review-study/comparisons.json").read_text())[i]["tracks"]["challenge"]
    possible={p for p,x in _oracle()["pairwise"][i].items() if x["word"]}
    history=[]
    seen=set()
    steps=[]
    stalled=0
    for r in range(12):
        m=gateway.MODELS[(i+r)%3]
        context=dict(request=REQUEST,code=program(cases[i],False),round=r+1,earlier=history.copy())
        key,raw=gateway.ask(m,PROMPTS["challenge"],context,1200)
        if r<6 and key!=previous[r]["key"]:raise ValueError("pilot context changed")
        w=parse(raw)
        obs,hits=score(i,w) if w else ([],[])
        if sorted(_replay(i,w or "")[0])!=hits:raise ValueError("independent score mismatch")
        new=sorted(set(hits)-seen)
        seen.update(hits)
        history.append(dict(review=raw,observations=obs))
        steps.append(dict(round=r+1,model=m,key=key,word=w,hits=hits,new=new,cumulative=sorted(seen)))
        if r>=6:
            stalled=stalled+1 if w and not new else 0
            if seen==possible or stalled>=3:break
    return dict(case=i,stopping="complete" if seen==possible else "plateau" if stalled>=3 else "budget",
                remaining=sorted(possible-seen),steps=steps)
if __name__=="__main__":
    if not os.getenv("OFFLINE") and not os.getenv("AXONHUB_API_KEY"):
        if os.environ.get("AXONHUB_BASE_URL")!="http://10.6.0.1:8090/v1":raise ValueError("local gateway required")
        os.environ["AXONHUB_API_KEY"]=next(l.split("=",1)[1].strip().strip('"').strip("'")
            for l in Path.home().joinpath(".env").read_text().splitlines() if l.startswith("AXONHUB_API_KEY="))
    print(json.dumps(extend(),indent=2))
