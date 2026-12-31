"""Independent, advisory claim proposals. Run only on the local synthetic queue."""
import json
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from missing import gateway
from revision.discovery import REQUEST,source,archived_source,execute,fn,digest
from revision.record import Record

PROMPT="""Review the supplied queue code. State up to four precise claims. Input actions are positive JSON integers for insertion, "P" for pop, "U" for undo. Reset is ((),None). Return JSON only {"claims":[{"text":"...","origin":"stated|interpreted|assumed","clause":"...","role":"required|forbidden|undetermined","reason":"...","quantifier":"forall|exists"}],"test":[1,"P","U"]}. Replace alternatives by one choice. Stated means exact words copied from a visible request, with text equal to clause. Interpreted means a formal reading with an exact supporting clause. Assumed means a default or code observation without user backing and must have empty clause. A missing request allows only assumed claims. A forbidden role prohibits the expressed proposition. Include a short test for the most important question. Never infer user approval from implementation behaviour."""
ROOT=Path("revision/role-cache")

def inputs(v,role,prior=None,*,legacy=False):
    data={"code":(archived_source if legacy else source)(v=="S0")}
    if role!="blind":data["request"]=REQUEST
    if role=="maintainer":
        if v!="S1" or prior is None:raise ValueError("maintainer needs prior evidence")
        data["previous"]=prior
        data["change"]="Refuse undo when full after a capacity violation."
    elif role not in ("blind","auditor"):raise ValueError(role)
    return data

def normalize(data,raw,role,*,legacy=False):
    allowed={"blind":{"code"},"auditor":{"code","request"},
             "maintainer":{"code","request","previous","change"}}
    if set(data)!=allowed[role] or data.get("request",REQUEST)!=REQUEST:
        raise ValueError("review context violates visibility rules")
    rec=Record(data.get("request"),"visible review input")
    parsed=gateway.parse(raw)
    for i,c in enumerate(parsed["claims"]):
        if i>=4:
            rec.emit("quarantine",index=i,error="too many claims")
            continue
        try:
            if not isinstance(c,dict) or not all(isinstance(c.get(k),str) and c[k].strip()
                    for k in ("text","reason","origin","role","quantifier")):
                raise ValueError("malformed fields")
            if c["role"] not in ("required","forbidden","undetermined") or c["quantifier"] not in ("forall","exists"):
                raise ValueError("malformed role or quantifier")
            origin=c["origin"]
            clause=c["clause"]
            if origin not in ("stated","interpreted","assumed") or not isinstance(clause,str):
                raise ValueError("invalid origin")
            if origin=="stated" and c["text"]!=clause:raise ValueError("not verbatim")
            if origin=="assumed" and clause:raise ValueError("unbacked clause")
            if not legacy and origin!="assumed" and clause not in (
                    "Implement a queue of capacity ten.","Elements can be added and removed.",
                    "The queue should also support undoing the last removal.","capacity ten"):
                raise ValueError("unrecognized request clause")
            parents=[]
            if origin=="interpreted":
                rec.claim(f"quote{i}",clause,"stated","undetermined","request",
                          reason="verbatim anchor",visible=["request"])
                parents=[f"quote{i}"]
            rec.claim(f"proposal{i}",c["text"],origin,c["role"],"request" if origin=="stated" else role,
                      parents=parents,reason=c["reason"],quantifier=c["quantifier"],
                      scope="proposed reading of ten-item queue",visible=list(data),proposer=role)
        except (KeyError,ValueError,TypeError) as err:
            rec.emit("quarantine",index=i,error=str(err))
    actions=parsed.get("test")
    if isinstance(actions,list) and 0<len(actions)<=60 and all(
            (type(a)==int and 0<a<=10000) or a in ("P","U") for a in actions):
        src=archived_source if legacy else source
        if data["code"] not in (src(True),src(False)):raise ValueError("unrecognized code")
        events=execute(fn(data["code"]),actions)
        rec.emit("test",inputs=actions,events=events,overflow=any(len(e["public"])>10 for e in events))
    else:rec.emit("quarantine",error="invalid test")
    return rec.events

def run(model,*,legacy=False):
    results=[]
    for v in ("S0","S1"):
        for role in (["auditor","blind"] if v=="S0" else ["auditor","blind","maintainer"]):
            data=inputs(v,role,[r for r in results if r["version"]=="S0"],legacy=legacy)
            key,raw=gateway.ask(model,PROMPT,data,2400)
            events=normalize(data,raw,role,legacy=legacy)
            results.append(dict(version=v,code=digest(data["code"]),role=role,model=model,key=key,
                                visible=list(data),events=events,adoption="proposed only"))
    return results

if __name__=="__main__":
    gateway.ROOT=Path("revision/scoped-role-cache")
    if not os.getenv("OFFLINE") and not os.getenv("AXONHUB_API_KEY"):
        if os.environ.get("AXONHUB_BASE_URL")!="http://10.6.0.1:8090/v1":raise ValueError("local gateway required")
        os.environ["AXONHUB_API_KEY"]=next(l.split("=",1)[1].strip().strip('"').strip("'")
            for l in Path.home().joinpath(".env").read_text().splitlines() if l.startswith("AXONHUB_API_KEY="))
    with ThreadPoolExecutor(3) as pool:
        for batch in pool.map(run,gateway.MODELS):
            for r in batch:print(json.dumps(r))
