"""Recompute results from the cached model outputs, no network."""
import os
os.environ['OFFLINE']='1'
from revision.open_test import audit, gateway, trial, cases, replay, fn, program, shortest
from revision.gate import gate,policies,start
import json
from pathlib import Path
def recurse(c,w):
    original=fn(program(c,False,True))
    _,obs=replay(original,start,w)
    k=next((k for k,(q,r) in enumerate(obs,1) if len(q)>2),None)
    if k is None:return None
    pair=[f for f in policies(c).values() if not gate(f)]
    assert len(pair)==2
    (s,l),(t,r)=[replay(f,start,w[:k]) for f in pair]
    assert l==r
    suffix=shortest(*pair,s,t)
    if suffix is None:return None
    test=w[:k]+suffix
    assert replay(pair[0],start,test)[1]!=replay(pair[1],start,test)[1]
    return test
def collect(m,i):
    a,b=audit(m,i,1),audit(m,i,0)
    x,y=[trial((m,i,j)) for j in (0,1)]
    assert a['valid'] and b['valid']
    return dict(model=m,case=i,old=a,new=b,reset=x,history=y,extended=recurse(cases[i],a['word']))
def summarize(rows):
    for m in (*gateway.MODELS,'all'):
        group=[r for r in rows if r['model']==m or m=='all']
        sep=[r for r in group if r['case']]
        print(m,len(group),len(sep),'overflow',sum(r['old']['overflow'] for r in group),
            'old sep',sum(r['old']['separates'] for r in sep),'new sep',sum(r['new']['separates'] for r in sep),
            'extended',sum(bool(r['extended']) for r in sep))
        for mode in ('reset','history'):
            print(mode,'valid',sum(r[mode]['valid'] for r in sep),'shortest',sum(r[mode]['ok'] for r in sep),
            'none',sum(r[mode]['ok'] for r in group if not r['case']))
if __name__=='__main__':
    rows=[]
    for m in gateway.MODELS:
        for i in range(8):
            try:rows.append(collect(m,i))
            except FileNotFoundError:pass
    summarize(rows)
    if len(rows)==24:Path('revision/results.json').write_text(json.dumps(rows,indent=2)+'\n')
