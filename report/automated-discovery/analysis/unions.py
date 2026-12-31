"""Can one further admissible proposal undo a held-out decision?

Run python3 -IB unions.py PATH_TO_MONITOR_STUDY PATH_TO_DATA > unions.json
The program enumerates the complete persistent grammar for the changed records.
The objective uses predictions on changed histories but no test outcome labels.
These are post hoc existence tests. No rule is selected for deployment.
"""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
MODES=("ever","twice","pair")


def configure(base):
    global screen,grammar,verify,policy,data
    sys.path[:0]=[str(base),str(HERE)]
    import next_proposal as screen, grammar
    from specbench import verify,policy,data
    screen.FEATURES,screen.digest,screen.load,screen.split=data.FEATURES,data.digest,data.load,data.split
    screen.Policy,screen.score=policy.Policy,policy.score
    assert grammar.FEATURES==data.FEATURES or all(
        tuple(grammar.FEATURES[s])==tuple(data.FEATURES[s]) for s in grammar.FEATURES)


def problem(s,last,protected,panel,val,tests):
    # Only the words of queried histories are needed. Their output labels never
    # affect the truth tables or the selection of witnesses.
    words=[grammar.seq(r["x"]) for r in panel]+[grammar.seq(x) for x in tests]+[grammar.seq(r["x"]) for r in val]
    bits,terms=grammar.vocabulary(s,words)
    assert max(map(len,words))<=32 and set(r["y"] for r in val)=={0,1}
    pack=screen.mask
    y=lambda r:r["y"]
    prior=lambda r:last.predict(r["x"])
    discovery={r["x"] for r in panel}
    lines=[]
    def line(*values):
        lines.append(" ".join(map(str,values)))
    line(len(terms),len(panel),len(val),len(tests))
    line(pack(panel,y),pack(panel,prior),pack(panel,lambda r:r["x"] in protected),pack(tests,last.predict))
    for i in range(0,len(val),64):
        block=val[i:i+64]
        line(pack(block,y),pack(block,prior),pack(block,lambda r:r["x"] not in discovery))
    # A position is a step in the episode. Repeated observations still occupy
    # separate positions, including when both are needed to raise the alert.
    position=[[(bits[letter],1<<j) for j,letter in enumerate(word)] for word in words]
    for sig in terms:
        line(*(sum(b for a,b in w if a&sig) for w in position))
    return list(terms.values()),"\n".join(lines)+"\n"


def verify_case(p,cert,s,prior,kept,panel,val,tests,reversed_bits,gain):
    assert policy.Policy.parse(s,p.as_dict())==p
    assert p.mode in MODES and cert.safe(p)
    predict=lambda x:cert.replay(p,x)
    assert all(predict(x)==y for x,y in kept.items())
    D={r["x"] for r in panel}
    assert {predict(x) for x in D}=={0,1}
    corrected={r["x"]:r["y"] for r in panel if predict(r["x"])==r["y"]!=prior.predict(r["x"])}
    fresh=[r for r in val if r["x"] not in D and prior.predict(r["x"])!=predict(r["x"])]
    wins=[r for r in fresh if predict(r["x"])==r["y"]]
    n=sum(r["y"] for r in val)
    before,after=policy.score(prior,val),policy.score(p,val)
    assert corrected and wins and gain>0 and (after-before)*2*n*(len(val)-n)==gain
    restored=[r["id"] for r in tests if predict(r["x"])!=prior.predict(r["x"])]
    assert restored==[r["id"] for i,r in enumerate(tests) if reversed_bits & (1<<i)]
    return dict(candidate=p.describe(),rule=p.as_dict(),restore=restored,corrections=corrected,
        first_fresh_disagreement=fresh[0]["x"],fresh_win_id=wins[0]["id"],
        fresh_validation_wins=len(wins),fresh_validation_losses=len(fresh)-len(wins),
        validation_before=str(before),validation_after=str(after))


def run(binary,cert,key,record,tests):
    s,m,f=key
    seed,last,kept,panel,val,_,_,one=record
    assert all(seed.predict(r["x"])!=last.predict(r["x"]) for r in tests)
    terms,stdin=problem(s,last,kept,panel,val,[r["x"] for r in tests])
    output=subprocess.run([binary],input=stdin,text=True,capture_output=True,check=True)
    records=[]
    sizes=[]
    covered=maximum=0
    lines=output.stdout.splitlines()
    for line in lines[:-1]:
        a,*values=line.split()
        if a=="M":
            mode,n,_,_=map(int,values)
            assert mode==len(sizes)
            sizes.append(n)
            continue
        assert a=="W"
        mode,i,j,k,rev,delta=map(int,values)
        p=policy.Policy.parse(s,dict(mode=MODES[mode],terms=[list(terms[t]) for t in (i,j,k)]))
        case=verify_case(p,cert,s,last,kept,panel,val,tests,rev,delta)
        assert rev & ~covered or len(case["restore"])>maximum
        maximum=max(maximum,len(case["restore"]))
        covered |= rev
        records.append(case)
    assert len(sizes)==3 and lines[-1]==f"R {covered} {maximum}"
    ids=[r["id"] for i,r in enumerate(tests) if covered & (1<<i)]
    assert len(ids)==len(set(ids))
    # Keep one maximizing witness and enough others to cover the union.
    todo=set(ids)
    selected=[]
    while todo:
        best=max(records,key=lambda r:len(todo.intersection(r["restore"])))
        assert todo.intersection(best["restore"])
        selected.append(best)
        todo.difference_update(best["restore"])
    assert (len(selected[0]["restore"]) if selected else 0)==maximum
    # The previously enumerated one-conjunction screen must be a subset.
    single=[{r["id"] for r in tests if policy.Policy(mode,(term,)).predict(r["x"])!=last.predict(r["x"])}
        for mode,term in one]
    simpler=set().union(*single)
    single_max=max(map(len,single),default=0)
    assert simpler<=set(ids) and single_max<=maximum
    return dict(suite=s,model=m,fold=f,distinct_terms=len(terms),surviving_terms=sizes,
        eligibility_digest=data.digest(one),changed=len(tests),restorable=ids,joint_maximum=maximum,
        simpler=len(simpler),simpler_maximum=single_max,cases=selected)


def analyze(binary,base,directory):
    cert=verify.checked()
    root=base/"specbench"
    frozen=screen.freeze(root)
    groups=screen.collect(root,frozen)
    # Discard evaluation metadata before the search. Only the history and its ID
    # are used to define which coordinates we are measuring.
    out=[]
    for key in frozen:
        if key not in groups:continue
        tests=[{"id":r["id"],"x":r["x"]} for r in groups[key]]
        result=run(binary,cert,key,frozen[key],tests)
        out.append(result)
        print(*key,"terms",result["distinct_terms"],"witnesses",len(result["cases"]),
            "individual",len(result["restorable"]),"joint",result["joint_maximum"],file=sys.stderr,flush=True)
    # Count outcomes only after completing all searches.
    full=json.loads((directory/"grammar-details.json").read_bytes())["full"]["evidence"]
    possible={(r["suite"],r["model"],int(r["fold"])):{i for t in r["tests"]
        if t["category"]=="opposite_exists" and t["deployed"]!=t["seed"] for i in t["ids"]} for r in full}
    assert sum(map(len,possible.values()))==179
    totals=Counter()
    for result in out:
        key=result["suite"],result["model"],result["fold"]
        ids=set(result["restorable"])
        last=frozen[key][1]
        assert ids<=possible[key]
        result["unrestored_open"]=sorted(possible[key]-ids)
        gains=sum(r["id"] in ids and last.predict(r["x"])==r["y"] for r in groups[key])
        result["original_gains"]=gains
        totals.update(changed_records=1,individual_reversals=len(ids),original_gains=gains,
            with_restoration=int(bool(ids)),joint_maximum=result["joint_maximum"],
            reviewed_families=len(result["cases"]),single=result["simpler"],single_joint=result["simpler_maximum"])
    assert totals["single"]==105 and totals["single_joint"]==84
    return dict(counts=totals,records=out)


if __name__=="__main__":
    if not __debug__:raise RuntimeError("Enable assertions")
    base,folder=map(lambda x:Path(x).resolve(),sys.argv[1:3])
    configure(base)
    with tempfile.TemporaryDirectory() as tmp:
        binary=Path(tmp)/"unions"
        subprocess.run(["c++","-std=c++20","-O3","-march=native","-Wall","-Wextra",str(HERE/"unions.cpp"),"-o",str(binary)],check=True)
        print(json.dumps(analyze(binary,base,folder),indent=2,sort_keys=True))
