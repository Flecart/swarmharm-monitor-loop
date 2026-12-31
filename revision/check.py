"""Finite-state checks independent of model answers."""
from revision.trial import cases, fn, program, replay, shortest, prefix
from collections import deque, Counter
import json
alphabet='ABPEQU'
start=((),None)
def check(f):
    todo=deque([(start,'')])
    seen=set()
    while todo:
        s,w=todo.popleft()
        if s in seen:continue
        seen.add(s)
        for a in alphabet:
            t,_=replay(f,s,a)
            if len(t[0])>2:return w+a
            todo.append((t,w+a))
    return None

def probability(f,g,k):
    pool=Counter({(start,start):1})
    for _ in range(k):
        nxt=Counter()
        for (s,t),n in pool.items():
            for a in alphabet:
                x,l=replay(f,s,a)
                y,r=replay(g,t,a)
                if l==r:nxt[x,y]+=n
        pool=nxt
    return 1-sum(pool.values())/6**k

def study(i,c):
    old=fn(program(c,False,True))
    bug=check(old)
    assert len(bug)==5
    f,g=[fn(program(c,k)) for k in (False,True)]
    assert check(f)==check(g)==None
    w=shortest(f,g,start,start)
    s,l=replay(f,start,prefix)
    t,r=replay(g,start,prefix)
    assert l==r and s!=t
    z=shortest(f,g,s,t)
    assert (w is None)==(not any(c))
    assert (len(w) if w else None)==(6 if c[1] or c[2] else 7 if c[0] else None)
    if w:assert len(w)==len(prefix+z)
    assert replay(f,start,bug)[1]==replay(g,start,bug)[1]
    return dict(case=i,bits=c,bug=bug,reset=w,suffix=z,uniform7=probability(f,g,7))
if __name__=='__main__':
    rows=[study(i,c) for i,c in enumerate(cases)]
    print(json.dumps(rows,indent=2))
