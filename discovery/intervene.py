"""Offline diagnostic: ask the target a minimal extra question after two tests."""
import json
from itertools import product
from discovery.model import ROOT
from discovery.search import simulate,proof,survivors,rank
from discovery.target import target

def shortest(specs,limit):
    if len(specs)==1:
        return None
    best=None
    for length in range(1,limit+1):
        for bits in product((1,0),repeat=length):
            if bits[-1]:
                continue
            ops=[sum(bits[:i+1]) if b else 0 for i,b in enumerate(bits)]
            value=rank(specs,ops)
            if value[1]==1:
                return ops
            if best is None or value<best[0]:
                best=value,ops
    return best[1] if best and best[0][1]<len(specs) else None

def intervene(history,spec,limit):
    live=survivors(history)
    ops=shortest(live,limit)
    if ops is None:
        return dict(before=len(live),after=len(live),ops=None)
    cert=proof(live,ops)
    out=target(spec,ops)
    after=survivors(history+[dict(ops=ops,out=out)])
    if spec not in after:
        raise ValueError("target disagrees with all remaining hypotheses")
    return dict(before=len(live),after=len(after),ops=ops,out=out,certificate=cert)

def main():
    report=[]
    for path in sorted(ROOT.glob("gpt-*.jsonl")):
        for line in path.read_text().splitlines():
            row=json.loads(line)
            for limit in [7,8]:
                extra=intervene(row["history"],tuple(row["spec"]),limit)
                report.append(dict(model=row["model"],arm=row["arm"],spec=row["spec"],limit=limit,**extra))
    if len(report)!=144:
        raise ValueError("wait for all runs")
    (ROOT/"extra-test.json").write_text(json.dumps(report,indent=2)+"\n")
    for limit in [7,8]:
        print("limit",limit,"uniquely identified",sum(r["limit"]==limit and r["after"]==1 for r in report),"/72")

if __name__=="__main__":
    main()
