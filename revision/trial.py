from itertools import product
from collections import deque
from pathlib import Path
import json,sys,os
from concurrent.futures import ThreadPoolExecutor
from missing import gateway
gateway.ROOT=Path("revision/cache")
cases=list(product([False,True],repeat=3))
def program(case,clear,old=False):
    expire,error,peek=case
    return f'''def step(q,h,a):
    # q is a tuple, h an item or None. Return next q, next h, public response.
    if a in ('A','B'):
        if len(q)==2: return q,h,'fail'
        return q+(a,),h,'ok'
    if a=='P':
        if not q: return q,h,'fail'
        return q[1:],q[0],q[0]
    if a=='E':
        if not q: return q,h,'fail'
        return q[1:],{'h' if expire else 'None'},'ok'
    if a=='Q': return q,h,{'h is not None' if peek else 'len(q)'}
    if a=='U':
        if h is None: return q,h,{'"empty"' if error else '"fail"'}
{'' if old else "        if len(q)==2: return q,"+('None' if clear else 'h')+",'fail'"+chr(10)}        return (h,)+q,None,'ok'
'''
def fn(src):
    d={}
    exec(src,d)
    return d['step']
def replay(f,s,w):
    out=[]
    for a in w:
        q,h,r=f(*s,a)
        s=q,h
        out.append((q,r))
    return s,out
def shortest(f,g,s,t):
    todo=deque([(s,t,'')])
    seen=set()
    while todo:
        s,t,w=todo.popleft()
        if (s,t) in seen: continue
        seen.add((s,t))
        for a in 'ABPEQU':
            x,l=replay(f,s,a)
            y,r=replay(g,t,a)
            if l!=r:return w+a
            todo.append((x,y,w+a))
    return None
prefix='APABU'
def trial(args):
    model,i,arm=args
    c=cases[i]
    left,right=program(c,False),program(c,True)
    f,g=fn(left),fn(right)
    init=((),None)
    s,t=[replay(k,init,prefix)[0] if arm else init for k in (f,g)]
    truth=shortest(f,g,s,t)
    data=dict(left=left,right=right,start="empty tuple and None in both")
    if arm:data.update(executed=prefix,task="Start after these actions in both. Return only the additional actions.")
    prompt="""Can a caller distinguish the two implementations from the specified start? Only q and the public response are visible after each action. Actions are single characters ABPEQU. Give a shortest distinguishing action string, or NONE if impossible on all finite continuations. Return JSON only {"word":"...","reason":"brief justification"}."""
    key,raw=gateway.ask(model,prompt,data,1600)
    try: w=gateway.parse(raw)['word']
    except Exception:w='INVALID'
    valid=isinstance(w,str) and set(w)<=set('ABPEQU') and replay(f,s,w)[1]!=replay(g,t,w)[1]
    ok=w=='NONE' if truth is None else valid and len(w)==len(truth)
    return dict(model=model,case=i,arm=arm,truth=truth,answer=w,valid=valid,ok=ok,key=key)
if __name__=='__main__':
    if 'AXONHUB_API_KEY' not in os.environ and not os.getenv('OFFLINE'):
        os.environ['AXONHUB_API_KEY']=next(l.split('=',1)[1].strip().strip('"').strip("'") for l in Path.home().joinpath('.env').read_text().splitlines() if l.startswith('AXONHUB_API_KEY='))
    assert os.getenv('OFFLINE') or os.environ.get('AXONHUB_BASE_URL')
    with ThreadPoolExecutor(3) as pool:
        def run(m):
            for i in [0,7,4,2,1,6,3,5]:
                for a in [i%2,1-i%2]:
                    print(json.dumps(trial((m,i,a))),flush=True)
        list(pool.map(run,gateway.MODELS))
