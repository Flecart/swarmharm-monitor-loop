"""Explore the pinned repair, refine a public-state partition and check a summary.

Usage: python3 -IB observable.py EXTRACTED_QUEUE [--lean]
The saved item is visible to the state enumerator only. The refinement routine
receives opaque state indices, actions, visible contents, responses and successors.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys


def refine(visible, graph):
    def group(keys):
        ids = {}
        return [ids.setdefault(k,len(ids)) for k in keys]
    classes=group(visible)
    history=[len(set(classes))]
    while True:
        updated=group((classes[i],tuple((out,classes[to]) for out,to in row))
                      for i,row in enumerate(graph))
        history.append(len(set(updated)))
        if updated == classes:
            return classes,history
        classes=updated


def inspect(keys, partition, paths, graph):
    selected,misses={},{}
    for i,k in enumerate(keys):
        old=selected.setdefault(k,i)
        if partition[old]!=partition[i]:
            misses.setdefault(k,(old,i))
    result=dict(classes=len(selected),ambiguous=len(misses))
    if misses:
        a,b=next(iter(misses.values()))
        assert graph[a][-1][0]!=graph[b][-1][0]  # The continuation undo distinguishes them.
        result.update(example=[dict(prefix=paths[x],undo=graph[x][-1][0]) for x in (a,b)])
    return result


def perform(root, lean):
    sys.path.insert(0,str(root))
    from revision import certificates as cert,discovery,trial
    code=discovery.source(False)
    manifest=json.loads((cert.HERE/"gate_contracts.json").read_bytes())
    assert cert.digest(code)==manifest["programs"]["S1"]
    step=trial.fn(code)
    states=[((),None)]
    ids={states[0]:0}
    paths=[[]]
    graph=[]
    for i,state in enumerate(states):
        row=[]
        for a in (1,2,"P","U"):
            q,h,r=step(*state,a)
            dest=(q,h)
            if dest not in ids:
                ids[dest]=len(states)
                states.append(dest)
                paths.append([*paths[i],a])
            row.append(((q,r),ids[dest]))
        graph.append(row)
    assert len(states)==6141
    contents=[q for q,h in states]
    classes,trace=refine(contents,graph)
    assert trace==[2047,4093,4093]
    projections={"contents":contents,"presence":[(q,h is not None) for q,h in states],
                 "full_state":states,"conditional":[(q,None if len(q)==10 else h) for q,h in states]}
    scores={name:inspect(keys,classes,paths,graph) for name,keys in projections.items()}
    assert scores["contents"]["ambiguous"]==scores["presence"]["ambiguous"]==1023
    assert scores["presence"]["classes"]==4094
    assert scores["conditional"]==dict(classes=4093,ambiguous=0)
    # Check the learned equivalence in both directions independently of class IDs.
    assert len(set(zip(projections["conditional"],classes)))==len(set(classes))
    by_length=Counter()
    for q in set(contents):
        by_length[len(q),len({classes[ids[(q,h)]] for h in (None,1,2)})]+=1
    answer=dict(program=cert.digest(code),states=len(states),submitted_actions=4*len(states),
                class_counts=trace,estimates=scores,depth=max(map(len,paths)),
                partitions=[dict(length=n,future_classes=k,queues=v)
                            for (n,k),v in sorted(by_length.items())])
    if lean:
        undo=(cert.HERE/"Undo.lean").read_text()
        assert cert.digest(undo)==manifest["sources"]["Undo.lean"]
        source=re.sub(r"^#print axioms .*?$","",undo,flags=re.MULTILINE)
        source+="\n"+Path(__file__).with_name("Observable.lean.inc").read_text()
        deps=cert.compile_lean(source)
        assert set(deps)=={"Observable."+s for s in ("singleProbe","iffAvailable","necessary","identityMatters")}
        answer.update(source=cert.digest(source),axioms=deps)
    return answer


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("study",type=Path)
    p.add_argument("--lean",action="store_true")
    args=p.parse_args()
    print(json.dumps(perform(args.study.resolve(),args.lean),sort_keys=True,indent=2))
