"""Non-LLM baselines. Accuracy is optimal readout given an observation class."""
from collections import Counter
import json
from itertools import product
from discovery.budget import all_ops,partition,optimum
from discovery.model import ROOT
from discovery.search import SPECS,simulate,choose,proof
from discovery.target import target

def control():
    ops=list(all_ops())
    # Choose two independent, uniformly random legal operation strings.
    # Conditional on any two tests, a best point guess wins once per cell
    # of their common refinement under the uniform prior.
    labels=[[tuple(simulate(s,x)) for s in SPECS] for x in ops]
    hist=Counter(len(set(zip(a,b))) for a,b in product(labels,repeat=2))
    first=choose(SPECS,[1,0])
    proof(SPECS,first)
    cells=[]
    for group in partition(SPECS,first):
        second=choose(group,[1,0])
        proof(group,second)
        for cell in partition(group,second):
            for spec in cell:
                for x in (first,second):
                    if target(spec,x)!=simulate(spec,x):
                        raise ValueError("target mismatch")
            cells.append(dict(queries=[first,second],members=cell))
    return dict(random_ordered_pairs=len(ops)**2,random_leaf_counts=dict(sorted(hist.items())),
                mean_random_correct=sum(k*v for k,v in hist.items())/len(ops)**2,
                greedy_correct=len(cells),greedy_unique=sum(len(c["members"])==1 for c in cells),
                optimal_correct=optimum(tuple(SPECS),2)[0],cells=cells)

if __name__=="__main__":
    result=control()
    (ROOT/"controls.json").write_text(json.dumps(result,indent=2)+"\n")
    print({k:v for k,v in result.items() if k!="cells"})
