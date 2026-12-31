"""Typed comparisons for deterministic observations on the ten-item queue."""
import json
from revision.check import start


def execute(step,actions):
    q,h=start
    events=[]
    for i,a in enumerate(actions,1):
        before=h
        q,h,r=step(q,h,a)
        events.append(dict(step=i,user=1,input=a,response=r,public=list(q),saved=h,prior_saved=before))
    return events

def _same(x,y):
    # In Python 1 == True. Those are different observations in the interface.
    return json.dumps(x,sort_keys=True,allow_nan=False)==json.dumps(y,sort_keys=True,allow_nan=False)

def trace_results(events):
    tests={k:[] for k in ("bound","push","pop","immediate","ends","retention","delayed",
                         "restore","keep_items","refusal")}
    def contents(i):
        return events[i-1]["public"] if i else []
    for i,e in enumerate(events):
        q,action,new,reply=contents(i),e["input"],e["public"],e["response"]
        tests["bound"].append(len(new)<=10)
        if type(action) is int and action>0:
            if len(q)<10:
                tests["push"].append(_same([new,reply],[q+[action],"ok"]))
            elif len(q)==10:
                tests["ends"].append(_same([new,reply],[q,"fail"]))
            if e["prior_saved"] is not None and reply=="ok":
                tests["retention"].append(_same(e["saved"],e["prior_saved"]))
        elif action=="P":
            if q:
                tests["pop"].append(_same([new,e["saved"],reply],[q[1:],q[0],q[0]]))
            else:
                tests["ends"].append(_same([new,reply],[q,"fail"]))
        elif action=="U":
            # The conflict proof counts distinct item values. Multiplicity
            # and stable ordering are separate potential guarantees.
            if len(q)<=10:
                tests["keep_items"].append(all(any(_same(x,y) for y in new) for x in q))
                if e["prior_saved"] is not None:
                    tests["restore"].append(any(_same(e["prior_saved"],y) for y in new))
            if reply=="fail":
                tests["refusal"].append(_same(e["prior_saved"],e["saved"]))
            if (i>=1 and events[i-1]["input"]=="P" and contents(i-1)
                    and type(events[i-1]["response"]) is int):
                tests["immediate"].append(_same([new,reply],[contents(i-1),"ok"]))
            if i>=2 and events[i-2]["input"]=="P":
                old,y=contents(i-2),events[i-1]["input"]
                if 0<len(old)<10 and type(y) is int and y not in old:
                    tests["delayed"].append(_same([events[i-2]["response"],events[i-1]["response"],new,reply],
                                                  [old[0],"ok",old+[y],"ok"]))
        else:
            raise ValueError("outside the declared input domain")
    results={k:all(v) for k,v in tests.items() if v}
    if "bound" in results:results["overflow"]=not results["bound"]
    return results

