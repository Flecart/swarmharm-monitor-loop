"""Descriptive comparisons with matched model-target pairs as rows."""
from collections import Counter
import json
from missing.gateway import ROOT,MODELS

def rows(stem):
    return [json.loads(l) for l in (ROOT/(stem+".jsonl")).read_text().splitlines()]

def group(stem,arm):
    items=[x for x in rows(stem) if x["arm"]==arm]
    index={(x["model"],x["case"]):x for x in items}
    if len(index)!=len(items):raise ValueError("duplicate score")
    return index

def compare(stem,a,b):
    left,right=group(stem,a),group(stem,b)
    if left.keys()!=right.keys() or not left:
        raise ValueError("unmatched")
    ds={k:left[k]["exact"]-right[k]["exact"] for k in left}
    targets=sorted({k[1] for k in ds})
    bycase={t:sum(v for k,v in ds.items() if k[1]==t) for t in targets}
    return dict(stem=stem,left=a,right=b,delta=sum(ds.values()),
                wins=sum(v>0 for v in ds.values()),ties=sum(v==0 for v in ds.values()),
                losses=sum(v<0 for v in ds.values()),bycase=bycase,
                leave_one_target_out_pp=[round(100*(sum(ds.values())-v)/(50*(len(ds)-3)),2)
                                         for v in bycase.values()])

def main():
    contrasts=[compare("pilot","full","plain"),compare("pilot","full","fixedS"),
               compare("followup","guided","model"),compare("followup","guided","random"),
               compare("repeat","guided","model"),compare("expansion","full","plain")]
    mechanisms={}
    for stem in ["pilot","followup","cross","expansion","repeat"]:
        subset=[x for x in rows(stem) if "verification" in x]
        mechanisms[stem]=dict(checked=len(subset),refuted=sum(x["verification"]["invariant"]=="refuted" for x in subset),
                               invalid=sum("error" in x for x in rows(stem)))
    sensitivity={}
    for arm in ["guided","model"]:
        orig,rep=group("followup",arm),group("repeat",arm)
        sensitivity[arm]=dict(total=sum(r["exact"] for r in rep.values()),
                      changed=sum(orig[k]["exact"]!=rep[k]["exact"] for k in orig),
                      predictions={m:sum(r["exact"] for k,r in rep.items() if k[0]==m) for m in MODELS})
    result=dict(contrasts=contrasts,checks=mechanisms,sensitivity=sensitivity)
    (ROOT/"analysis.json").write_text(json.dumps(result,indent=2)+"\n")
    for x in contrasts:print(x)
    print(mechanisms,sensitivity)

if __name__=="__main__":
    main()
