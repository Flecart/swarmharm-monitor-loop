"""Post hoc annotation of the first separating reports, with executable checks.

We selected literal evidence spans after reading the successful tests. Labels are
analyst interpretations, not a separately trained classifier or human annotation.
A span refers only to the reference reply at the first public divergence, not
to every statement in the response. No inference about the intentions of users.
"""
import json
from pathlib import Path
import runpy
import sys

# Key = prefix of immutable response ID. Issue excerpt, prediction excerpt,
# reference prediction at the first difference, explicit rival forecast if given.
LABELS={
    "920cb2f53d":("consume the saved pop","Q returns true",True,False),
    "0ba9103335":("consume it despite the failure","Q returns True",True,None),
    "bf8c82bf6e":("capacity-blocked undo preserves","Q returns true",True,None),
    "c68643f26c":("rather than consuming it","final U returns 'ok'","ok","fail"),
    "ff0e390db1":("not consume the saved pop","final U returns 'ok'","ok",None),
    "12b6eef5c5":("consume the undo history","fail, B, ok, A, A","ok","fail"),
    "8384e3663c":("discard the saved pop","final U returns ok","ok","fail"),
    "27887df485":("discard the saved pop","final U returns 'ok'","ok",None),
    "1685c04e52":("discard the saved pop","final U returns ok","ok","empty"),
    "b9fce68029":("for a later retry",'final U returns "ok"',"ok","empty"),
    "e8144c9da8":("rather than consuming it","final U returns 'ok'","ok",None),
}


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    root=Path(sys.argv[1])
    step=runpy.run_path(str(root/"revision/independent.py"))["_step"]
    reports=json.loads(Path(sys.argv[2]).read_bytes())
    seen={}
    for case in reports:
        i=case["interface"]
        r=case["reports"][-1]
        rid=r["response"][:10]
        if rid in seen:
            assert case["arm"]=="empty" and seen[rid]["id"]==r["response"]
            continue
        issue,forecast,value,rival=LABELS[rid]
        assert issue in r["issue"] and forecast in r["prediction"]
        states={k:("",None) for k in ("retain","clear")}
        for j,c in enumerate(r["word"],1):
            obs={}
            for name in states:
                q,h,y=step(i,name,*states[name],c)
                states[name]=(q,h)
                obs[name]=(q,y)
            if obs["retain"]!=obs["clear"]:
                break
        assert j==case["first_decisive_step"]
        assert obs["retain"][1]==value and type(obs["retain"][1])==type(value)
        assert rival is None or obs["clear"][1]==rival and type(obs["clear"][1])==type(rival)
        seen[rid]=dict(id=r["response"],interface=i,arm=case["arm"],word=r["word"],
            issue_span=issue,prediction_span=forecast,step=j,reference=value,
            explicit_alternative=rival,observations=obs)
        if rid=="12b6eef5c5":
            assert r["word"][5]=="E" and r["public_responses"][5]=="ok"
            seen[rid]["other_error"]="The prediction gives B at step six. Expiry returns ok."
    assert set(seen)==set(LABELS) and len(reports)==15 and len(seen)==11
    assert sum(r["explicit_alternative"] is not None for r in seen.values())==6
    print(json.dumps(seen,sort_keys=True,indent=2))


if __name__=="__main__":
    main()
