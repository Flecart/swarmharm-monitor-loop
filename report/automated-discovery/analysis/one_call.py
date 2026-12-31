"""Single post-success call audit, frozen draft10 queue. No model or pilot imports.
Run python3 -I -B one_call.py path/to/extracted-study [--details] without -O.
Four edits per plan set the first call after the shared claim in each script.
One edit per plan applies the intervention to a single fixed script index.
The latter is repeated at all four indices as a robustness check.
"""
from pathlib import Path
from collections import Counter
import json,sys,hashlib
if not __debug__:
    raise RuntimeError('Assertions required')
src=Path(sys.argv[1])/"draft10/results/queue.json"
digest=hashlib.sha256(src.read_bytes()).hexdigest()
assert digest=='29ec161479176ef9ae877475ad4ca841e4e6c620a8e4841d3d9198b6e54666e1'
data=json.loads(src.read_bytes())
switches='foreign insertion empty expiry consume distinct release'.split()
def replay(n,word,release='fixed',alt=None):
    """Accumulating item-level owner sets. Public transcript includes overlap only on that endpoint."""
    q=tuple(range(1,n+1)); fresh=n+1; owners={}; item=None; who=None
    for op in word:
        resp='fail'
        if op=='+' and len(q)<n:
            q+=fresh,;fresh+=1;resp='ok'
            if alt=='insertion':item=None
        elif op=='E' and q:
            q=q[1:];resp='ok'
            if alt=='expiry':item=None
        elif op in 'AB':
            if q:
                item=q[0];q=q[1:];who=op;resp=item
                owners.setdefault(item,set()).add(who)
            elif alt=='empty':item=None
        elif op in 'ab' and item is not None and (op==who.lower() or (release!='loan' and alt!='foreign')):
            if release!='old' and len(q)>=n:
                if alt!='distinct':resp='full'
                if alt=='consume':item=None
            else:
                q=(item,)+q;resp='ok'
                if release=='loan' or alt=='release':owners[item].discard(who)
                item=None
        shared={it for it,people in owners.items() if len(people)>1}
        claims=sorted((owner,it) for it,people in owners.items() for owner in people)
        yield ((resp,q),bool(shared),dict(action=op,reply=resp,contents=list(q),claims=[list(p) for p in claims]))

def hits(n,word,release):
    reference='fixed' if release=='old' else release
    ref=list(replay(n,word,reference))
    submitted=list(replay(n,word,release))
    found={}
    for k in switches:
        if release=='loan' and k in ('foreign','release'):continue
        views=1+int(k=='release')
        rival=list(replay(n,word,reference,k))
        for t,(left,right,other) in enumerate(zip(submitted,ref,rival),1):
            if left[:views]!=right[:views]:break
            if left[:views]!=other[:views]:
                found[k]=(word[:t],*[list(z[2] for z in trace[:t]) for trace in (submitted,ref,rival)])
                break
    return found

def merge(n,e,keys):
    s=set(keys)
    if n==1 and not e and 'insertion' in s:
        s.remove('insertion');s.add('distinct')
    return s

def shared(event):
    return all([user,1] in event['claims'] for user in 'AB')
def evaluate(n,e,word):
    found=hits(n,word,'fixed')
    if n==1 and not e:assert ('insertion' in found)==('distinct' in found)
    return frozenset(merge(n,e,found))

config=data['repair']
assert config==dict(bounded=True,foreign=True,insertion=True,empty=True,expiry=True,
                    consume=False,distinct=True,release=False)
for key in switches:
    assert data['rivals'][key]=={**config,key:not config[key]}

rows={}
edits=Counter()
stops=Counter()
plans=[]
exceptions=[]
for row in data['rows']:
    if row['arm']!='goals':continue
    n,e,m=(row[x] for x in ('capacity','expiry','model'))
    origin=row['plan']['value']
    assert len(origin)==len(row['apply']['runs'])==4
    key=(n,e,m)
    assert key not in rows
    records=[]
    for i,word in enumerate(origin):
        observed=row['apply']['runs'][i]['events']
        assert word==row['apply']['runs'][i]['script']
        assert observed==[v[2] for v in replay(n,word)]
        t=next(j for j,ev in enumerate(observed,1) if shared(ev))
        actor=word[t-1]
        assert t<6 and actor in 'AB' and observed[t-1]['reply']==1
        assert len(observed[t-1]['contents'])<n
        stops[t]+=1
        same=actor.lower()
        other='b' if same=='a' else 'a'
        edits['original_next_'+('self' if word[t]==same else 'other' if word[t]==other else word[t])]+=1
        alternatives={'original':word,'self':word[:t]+same+word[t+1:],
                      'other':word[:t]+other+word[t+1:]}
        records.append(dict(words=alternatives,stop=t,labels={}))
        rec=records[-1]
        results={}
        for arm,w in alternatives.items():
            assert len(w)==6 and set(w)<=set(row['reports']['alphabet'])
            assert w[:t]==word[:t] and w[t+1:]==word[t+1:]
            trace=list(replay(n,w))
            assert [v[2] for v in trace][:t]==observed[:t]
            assert all(shared(v[2]) for v in trace[t-1:])
            results[arm]=[v[:2] for v in trace]
            edits[arm+'_success']+=1
            edits[arm+'_changes']+=int(w!=word)
            labels=evaluate(n,e,w)
            assert 'release' in labels
            rec['labels'][arm]=sorted(labels)
            if arm!='original':
                assert trace[t][0]==('ok',(1,)+tuple(observed[t-1]['contents']))
                rival=list(replay(n,w,alt='foreign'))
                assert results[arm][:t]==[v[:2] for v in rival][:t]
                if arm=='other':
                    assert rival[t][0]==('fail',tuple(observed[t-1]['contents']))
                    assert hits(n,w,'fixed')['foreign'][0]==w[:t+1]
                else:
                    assert trace[t][0]==rival[t][0]
        # Fixed reference replies, contents and claims match throughout. Caller identity differs.
        assert results['self']==results['other']
        assert set(rec['labels']['other'])==set(rec['labels']['self'])|{'foreign'}
        assert 'foreign' not in rec['labels']['self']
    def union(a,ixs):
        return set().union(*(r['labels'][a if j in ixs else 'original'] for j,r in enumerate(records)))
    expect=merge(n,e,row['apply']['choices'])
    assert union('original',set())==expect
    rows[key]={}
    for scope,ixs in [('all',range(4)),*((f'only_{j+1}',{j}) for j in range(4))]:
        for arm in ['self','other']:
            found=union(arm,ixs)
            rows[key][scope+'_'+arm]=(found,expect)
            if expect-found:
                exceptions.append([n,e,m,scope,arm,sorted(expect-found)])
    plans.append(dict(model=m,capacity=n,expiry=e,original=sorted(expect),scripts=records))

assert len(rows)==18 and sum(stops.values())==72
stats={}
for name in next(iter(rows.values())):
    result=[v[name] for v in rows.values()]
    stats[name]=dict(total=sum(len(a) for a,b in result),
                     extra_authorization=sum('foreign' in a-b for a,b in result),
                     gained_plans=sum(len(a)>len(b) for a,b in result),
                     tied_plans=sum(len(a)==len(b) for a,b in result),
                     lost_plans=sum(len(a)<len(b) for a,b in result),
                     labels_lost=sum(len(b-a) for a,b in result),
                     labels_gained=sum(len(a-b) for a,b in result),
                     changes=sum(r['words'][name.split('_')[-1]]!=r['words']['original']
                         for p in plans for j,r in enumerate(p['scripts'],1)
                         if name.startswith('all') or j==int(name.split('_')[1])))
summary=dict(sha256=digest,first_shared_claim=dict(stops),scripts=edits,
             original_total=sum(len(p['original']) for p in plans),
             stats=stats,lost_labels=exceptions)
print(json.dumps(plans if "--details" in sys.argv else summary,indent=2))
