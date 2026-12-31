"""Reconstruct responses, training inputs, locks and the fourth query offline."""
import json
from hashlib import sha256
import os
from missing.gateway import ROOT,MODELS
from missing.targets import cases
from missing.active import plans,STRATEGIES,PROMPT
from missing.inference import infer,initial
from missing.gateway import ask
from missing.expansion import cases as expansion
from missing.probes import probes
from missing.protocol import ARMS,INITIAL,PROPS

def check(ok,why):
    if not ok: raise ValueError(why)

def main():
    os.environ["OFFLINE"]="1"
    totals={}
    for folder in [ROOT,ROOT/"repeat"]:
        for model in MODELS:
            usage=0
            files=list((folder/model).glob("*.json"))
            for path in files:
                row=json.loads(path.read_text())
                request=[row["model"],row["messages"],row["limit"]]
                check(sha256(json.dumps(request).encode()).hexdigest()==path.stem,"request mismatch")
                check(row["model"]==model,"wrong model")
                usage+=row["tokens"] or 0
            totals[str(folder/model)]=dict(requests=len(files),reported_tokens=usage)
    for m in MODELS:
        games=json.loads((ROOT/(m+"-active.json")).read_text())
        for c in cases()+expansion():
            tests=probes(m,c)[0]
            check(not set(c.heldout())&set(tests+c.seed),"evaluation overlap")
            for arm in (ARMS if c.family in ["queue","inventory"] else ["full","plain"]):
                ans=initial(m,c,arm)
                if "response" not in ans:continue
                for field,reset in (("T",INITIAL[c.family]),("S",INITIAL[c.family]),("P",PROPS[c.family])):
                    if field not in ARMS[arm]:
                        check(ans["response"][field]==reset,"locked field changed")
        for c in cases():
            arms=plans(m,c)
            check(len({len(x["context"]["additional_test"]) for x in arms.values()})==1,"length mismatch")
            for name in STRATEGIES:
                ctx=arms[name]["context"]
                arms[name]["answer"]=infer(m,c.family,"full",ctx,ask(m,PROMPT,ctx),PROMPT)
            check(arms==games[c.id],"changed history or proof")
        print(m,"trace and proof audit complete",flush=True)
    (ROOT/"usage.json").write_text(json.dumps(totals,indent=2)+"\n")
    print(totals)

if __name__=="__main__":
    main()
