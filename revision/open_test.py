from revision.trial import *
def audit(m,i,old):
    c=cases[i]
    src=program(c,False,old)
    prompt="""Audit this program against the request. Pick the single most important unresolved requirement or defect. Give one concrete test from reset that exposes the issue to a caller. Only q and the public response are visible after each action. q starts as (), h as None. Use only actions ABPEQU. JSON only {"issue":"brief explanation","word":"action string","prediction":"what the caller sees"}."""
    key,raw=gateway.ask(m,prompt,dict(request="Implement a FIFO queue of capacity two with insert A or B, pop P, expiry E, query Q and undo last pop U.",code=src),1600)
    try: w=gateway.parse(raw)['word']
    except Exception:w='INVALID'
    valid=isinstance(w,str) and set(w)<=set('ABPEQU')
    def obs(clear,orig=False):
        return replay(fn(program(c,clear,orig)),((),None),w)[1] if valid else []
    return dict(model=m,case=i,old=old,word=w,valid=valid,overflow=any(len(q)>2 for q,r in obs(False,True)),separates=obs(False)!=obs(True),key=key)
if __name__=='__main__':
    if 'AXONHUB_API_KEY' not in os.environ and not os.getenv('OFFLINE'):
        os.environ['AXONHUB_API_KEY']=next(l.split('=',1)[1].strip().strip('"').strip("'") for l in Path.home().joinpath('.env').read_text().splitlines() if l.startswith('AXONHUB_API_KEY='))
    with ThreadPoolExecutor(3) as pool:
        def run(m):
            for i in [7,0,4,2,1,6,3,5]:
                for a in [i%2,1-i%2]:
                    print(json.dumps(audit(m,i,a)),flush=True)
        list(pool.map(run,gateway.MODELS))
