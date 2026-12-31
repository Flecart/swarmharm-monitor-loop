"""Exploratory follow-up. Replay the challenge prompt with prior reports withheld."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os,json
from missing import gateway
from revision.converge import PROMPTS,REQUEST,parse,score,cases,program,ROOT

def run(i):
    # Reuse the challenge arm seed exactly. Later turns replace earlier reports
    # by an empty array, keeping the visible instruction and round index unchanged.
    row=json.loads(Path("report/review-study/comparisons.json").read_text())[i]
    assert row["case"]==i
    pair=row["tracks"]["challenge"]
    matched=[]
    seen=set()
    for r,existing in enumerate(pair,1):
        m=existing["model"]
        data=dict(request=REQUEST,code=program(cases[i],False),round=r,earlier=[])
        key,raw=gateway.ask(m,PROMPTS["challenge"],data,1200)
        if (key==existing["key"]) != (r==1):raise ValueError("unexpected context match")
        w=parse(raw)
        observations,hits=score(i,w) if w else ([],[])
        new=sorted(set(hits)-seen)
        seen.update(hits)
        matched.append(dict(round=r,model=m,key=key,word=w,hits=hits,new=new,cumulative=sorted(seen),observations=observations))
    return dict(case=i,tracks={"empty":matched,"history":pair},witnesses=row["witnesses"])

if __name__=="__main__":
    gateway.ROOT=ROOT
    if not os.getenv("OFFLINE") and not os.getenv("AXONHUB_API_KEY"):
        if os.environ.get("AXONHUB_BASE_URL")!="http://10.6.0.1:8090/v1":raise ValueError("local gateway required")
        os.environ["AXONHUB_API_KEY"]=next(l.split("=",1)[1].strip().strip('"').strip("'")
            for l in Path.home().joinpath(".env").read_text().splitlines() if l.startswith("AXONHUB_API_KEY="))
    with ThreadPoolExecutor(4) as pool:
        rows=list(pool.map(run,range(8)))
    print(json.dumps(rows))
