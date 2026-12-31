"""One response per distinct model-visible context. No target IDs in requests."""
from hashlib import sha256
import json
from pathlib import Path
import random
import re
import sys
import os
import time
from threading import Lock

ROOT=Path("results/missing")
MODELS=("gpt-6.2-astra","gpt-6.2-sol","gpt-6-luna")
_locks={}
_guard=Lock()

def ask(model,prompt,data,limit=2600):
    messages=[dict(role="system",content=prompt),
              dict(role="user",content=json.dumps(data,sort_keys=True))]
    key=sha256(json.dumps([model,messages,limit]).encode()).hexdigest()
    dest=ROOT/model/(key+".json")
    dest.parent.mkdir(parents=True,exist_ok=True)
    with _guard:
        guard=_locks.setdefault(key,Lock())
    with guard:
        if not dest.exists():
            if os.environ.get("OFFLINE"):
                raise FileNotFoundError(dest)
            sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"SwarmHarm"))
            from swarmharm_ib.client import chat_completion
            delay=12
            start=time.monotonic()
            while True:
                try:
                    r=chat_completion(model=model,messages=messages,api_key=os.environ["AXONHUB_API_KEY"],
                        base_url=os.environ["AXONHUB_BASE_URL"],tools=[],max_tokens=limit,max_retries=4,
                        timeout=180,retry_ambiguous=False)
                    break
                except RuntimeError as err:
                    if not re.match("HTTP (429|500|502|503|504) from ",str(err)):
                        raise
                    print(model,key[:8],"backoff",delay,flush=True)
                    time.sleep(delay+random.random()*5)
                    delay=min(120,delay*2)
            choice=r["choices"][0]
            row=dict(model=model,messages=messages,limit=limit,raw=choice["message"]["content"],
                     finish=choice.get("finish_reason"),tokens=r.get("usage",{}).get("total_tokens"),
                     seconds=round(time.monotonic()-start,2))
            tmp=dest.with_suffix(".tmp")
            tmp.write_text(json.dumps(row)+"\n")
            tmp.replace(dest)
            print(model,key[:8],row["seconds"],row["tokens"],row["finish"],flush=True)
        row=json.loads(dest.read_text())
        if row["messages"]!=messages or row["model"]!=model or row["limit"]!=limit:
            raise ValueError("invalid cache")
        return key,row["raw"]

def parse(raw):
    return json.loads((raw or "").strip().removeprefix("```json").removesuffix("```").strip())
