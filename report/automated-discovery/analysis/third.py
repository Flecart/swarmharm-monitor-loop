"""Independent bitset verification of the full-grammar restoration search.

python3 -IB third.py UNPACKED_MONITOR_STUDY unions.json > third.json
Requires the archived interpreter, a standard C++20 compiler named c++, and the
adjacent third.cpp. No Lean or model calls. The search uses restored predictions
as a post hoc objective. Test labels never determine whether a program qualifies.
"""
import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile

MODES=("ever","twice","pair")


def events(x):
    return () if x=="_" else tuple(x.split("."))


def catalog(suite,symbols):
    # The observed alphabet includes every discovery, validation and target
    # position. Conjunctions identical on this alphabet are interchangeable.
    literals={}
    for c in FEATURES[suite]:
        literals[c]=sum(1<<j for j,t in enumerate(symbols) if c in t)
        literals["!"+c]=((1<<len(symbols))-1)^literals[c]
    groups={}
    for size in (1,2,3):
        for letters in combinations(FEATURES[suite],size):
            for signs in product(("","!"),repeat=size):
                term=tuple(a+b for a,b in zip(signs,letters))
                bits=literals[term[0]]
                for q in term[1:]:
                    bits &= literals[q]
                groups.setdefault(bits,term)
    masks=sorted(groups,key=lambda b:(len(groups[b]),b.bit_count(),groups[b]))
    return masks,[groups[b] for b in masks]


def solve(exe,root,s,m,f,panel,val,test,expected):
    path=root/"results"/"history"/m/f"{s}-{f}-full.json"
    doc=json.loads(path.read_bytes())
    family=next(e for e in doc["events"] if e["kind"]=="family")
    assert (family["panel"],family["validation"])==(digest(panel),digest(val))
    seed,prior=[Policy.parse(s,family["grammar"][doc["versions"][i]["selected"]]) for i in (0,-1)]
    active=doc["versions"][-1]["Qi"]
    keep={x:y for c in doc["events"] if c.get("id") in active[2:]
          for x,y in c["required_outputs"].items()}
    assert all(prior.predict(x)==y for x,y in keep.items())
    changed={r["id"]:r for r in test if not r["clean"] and prior.predict(r["x"])!=seed.predict(r["x"])}
    if not changed:
        assert expected is None
        return None
    assert len(changed)==expected["changed"]
    targets=Counter(r["x"] for r in changed.values())
    D={r["x"] for r in panel}
    V={r["x"] for r in val}
    assert set(keep)<=D
    words=sorted(D|V|set(targets))
    symbols=sorted({e for x in words for e in events(x)})
    idx={e:i for i,e in enumerate(symbols)}
    masks,terms=catalog(s,symbols)
    # Corrections and fresh wins require flipping an incorrect incumbent bit.
    bad={r["x"] for r in panel if prior.predict(r["x"])!=r["y"]}
    fresh={r["x"] for r in val if r["x"] not in D and prior.predict(r["x"])!=r["y"]}
    n=Counter(r["y"] for r in val)
    weight=Counter()
    for r in val:
        weight[r["x"]]+=n[0] if r["y"] else -n[1]
    baseline=sum(weight[x] for x in V if prior.predict(x))
    def balanced(value):
        return Fraction(n[0]*n[1]+value,2*n[0]*n[1])
    before=score(prior,val)
    assert balanced(baseline)==before
    # The archive identifies the remaining open row for an additional, separate
    # optimization. The individual/joint pass ignores this index completely.
    residual=expected["unrestored_open"]
    assert len(residual)<=1
    target=words.index(changed[residual[0]]["x"]) if residual else -1
    lines=[f"{len(masks)} {len(words)} {len(symbols)} {baseline} {target}"]
    for x in words:
        seq=events(x)
        row=(len(seq),*(idx[e] for e in seq),int(x in D),int(x in bad),int(x in fresh),
             weight[x],prior.predict(x),keep.get(x,-1),targets[x])
        lines.append(" ".join(map(str,row)))
    lines.extend(format(b,f"0{len(symbols)}b")[::-1] for b in masks)
    out=subprocess.run([str(exe)],input="\n".join(lines)+"\n",text=True,
                       stdout=subprocess.PIPE,check=True).stdout
    restored=set()
    witnesses={}
    joint=0
    joint_rule=None
    bounds=[]
    for line in out.splitlines():
        tag,*values=line.split()
        value,mode,a,b,c=map(int,values)
        if mode<0:
            assert tag=="L" and target>=0
            bounds.append(None)
            continue
        p=Policy.parse(s,dict(mode=MODES[mode],terms=[list(terms[t]) for t in (a,b,c)]))
        assert all(p.predict(x)==y for x,y in keep.items())
        score_now=score(p,val)
        if tag=="L":
            assert target>=0 and mode==len(bounds)
            x=words[target]
            assert p.predict(x)==seed.predict(x)
            assert score_now==balanced(value) and score_now<=before
            bounds.append(dict(validation=str(score_now),rule=p.as_dict()))
            continue
        assert {p.predict(x) for x in D}=={0,1}
        assert any(p.predict(r["x"])==r["y"]!=prior.predict(r["x"]) for r in panel)
        assert any(r["x"] not in D and p.predict(r["x"])==r["y"]!=prior.predict(r["x"]) for r in val)
        assert score_now>before
        ids={i for i,r in changed.items() if p.predict(r["x"])==seed.predict(r["x"])}
        if tag=="I":
            x=words[value]
            assert x in targets and p.predict(x)==seed.predict(x)
            assert x not in witnesses
            witnesses[x]=p.describe()
            restored.update(ids)
        else:
            assert tag=="J" and value==len(ids) and joint==0
            joint,joint_rule=value,p.as_dict()
    assert len(restored)==sum(targets[x] for x in witnesses)
    assert sorted(restored)==sorted(expected["restorable"])
    assert joint==expected["joint_maximum"]
    gains=sum(prior.predict(changed[i]["x"])==changed[i]["y"] for i in restored)
    assert gains==expected["original_gains"]
    result=dict(suite=s,model=m,fold=f,restorable=sorted(restored),original_gains=gains,
                joint_maximum=joint,joint_rule=joint_rule,witnesses=witnesses)
    if residual:
        assert len(bounds)==3 and any(bounds)
        result["residual"]=dict(id=residual[0],word=words[target],incumbent=str(before),
                                best_by_mode=dict(zip(MODES,bounds)))
    print(s,m,f,len(restored),joint,file=sys.stderr,flush=True)
    return result


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study",type=Path)
    parser.add_argument("unions",type=Path)
    args=parser.parse_args()
    base=args.study.resolve()
    sys.path.insert(0,str(base))
    sys.dont_write_bytecode=True
    global FEATURES,digest,Policy,score
    from specbench.data import FEATURES,digest,load,split
    from specbench.policy import Policy,score
    saved=json.loads(args.unions.read_bytes())
    expected={(r["suite"],r["model"],r["fold"]):r for r in saved["records"]}
    root=base/"specbench"
    records=[]
    with tempfile.TemporaryDirectory() as temp:
        exe=Path(temp)/"third"
        subprocess.run(["c++","-std=c++20","-O3",str(Path(__file__).with_suffix(".cpp")),
                        "-o",str(exe)],check=True)
        for s in ("cve","dojo","tau"):
            data=load(s)
            for f in range(5):
                panel,val,test=split(data,f)
                for m in ("gpt-6-luna","gpt-6.2-astra","gpt-6.2-sol"):
                    item=solve(exe,root,s,m,f,panel,val,test,expected.get((s,m,f)))
                    if item:
                        records.append(item)
    counts=dict(changed_records=len(records),individual_reversals=sum(len(r["restorable"]) for r in records),
                original_gains=sum(r["original_gains"] for r in records),
                joint_maximum=sum(r["joint_maximum"] for r in records),
                with_restoration=sum(bool(r["restorable"]) for r in records))
    assert len(records)==len(expected)==len(saved["records"])
    assert all(saved["counts"][key]==v for key,v in counts.items())
    print(json.dumps(dict(counts=counts,records=records),indent=2,sort_keys=True))


if __name__=="__main__":
    main()
