"""Replay each post hoc proposal as part of a separate fixed family from reset.

The family must be fixed from the start. In each hypothetical record the same
two model revisions are followed by one extra, analyst-enumerated rule. Nothing
is appended to the original records. Reads counterfactual.json for the input list.
With --grammar, use the covering set in unions.json. Use the study's resource
limiter to run, because Record.adopt invokes Lean.
"""
import argparse
from collections import Counter
import copy
from functools import lru_cache
import inspect
import json
from pathlib import Path
import sys
from types import SimpleNamespace


def extend(review, verify):
    # Only the loop bound and the extra item's provenance differ. Do not execute
    # arbitrary model text. The archived Python module is pinned by digest.
    assert verify.sha(Path(review.__file__).read_bytes()) == (
        "fc76058699f2ac13e35e398d7f65d9463ad4523bf0d011103abf0591535822b4")
    src = inspect.getsource(review.project_arm)
    for before, after in [
        ('proposals["r2"]=run[branch][1]',
         'proposals["r2"]=run[branch][1]\n        proposals["r3"]=run[branch][2]'),
        ('else ("r1","r2"),1):','else ("r1","r2","r3"),1):'),
        ('family[k],run["model"],panel,replay)',
         'family[k],"analyst enumeration" if k=="r3" else run["model"],panel,replay)')
    ]:
        assert src.count(before)==1
        src=src.replace(before,after)
    env=vars(review).copy()
    exec(compile(src,"review_with_third_round","exec"),env)
    return env["project_arm"],verify.sha(src.encode())


def main():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study",type=Path)
    parser.add_argument("data",type=Path)
    parser.add_argument("--grammar",action="store_true")
    args=parser.parse_args()
    base=args.study.resolve()
    sys.path[:0]=[str(base),str(Path(__file__).resolve().parent)]
    from specbench import review,verify,data,policy,release
    from revision import certificates
    import next_proposal as screen
    screen.FEATURES,screen.digest,screen.load,screen.split=data.FEATURES,data.digest,data.load,data.split
    screen.Policy,screen.score=policy.Policy,policy.score
    project,adapter=extend(review,verify)
    cert=verify.checked()
    # Cache identical, already checked certificates for this single run. Only
    # generated finite rows are passed to the archived certificate producer.
    checked=certificates.certify
    @lru_cache(maxsize=None)
    def cache(terms):
        return checked(terms)
    certificates.certify=lambda extra:copy.deepcopy(cache(tuple(extra)))
    root=base/"specbench"
    source="unions.json" if args.grammar else "counterfactual.json"
    comparison=json.loads((args.data/source).read_bytes())
    frozen=screen.freeze(root)
    groups=screen.collect(root,frozen)
    summary=Counter()
    log=[]
    gates={}
    goals={}
    for result in comparison["records"]:
        key=s,m,f=result["suite"],result["model"],result["fold"]
        seed,incumbent,kept,panel,val,_,_,eligible=frozen[key]
        assert result["eligibility_digest"]==data.digest(eligible)
        old=json.loads((root/"results"/"history"/m/f"{s}-{f}-full.json").read_bytes())
        raw=json.loads((root/"runs"/m/f"{s}-{f}.json").read_bytes())
        if args.grammar:
            rules=[policy.Policy.parse(s,c["rule"]) for c in result["cases"]]
            reason="Post hoc full-grammar search, no model response."
        else:
            rules=[policy.Policy(mode,(term,)) for mode,term in eligible]
            reason="Post hoc single-conjunction search, no model response."
        assert len(rules)==len(result["cases"])
        group=set()
        maximum=0
        for extra,case in zip(rules,result["cases"],strict=True):
            assert extra.describe()==case["candidate"]
            analyst=dict(receipts=[],value=dict(**extra.as_dict(),origins=dict(review.NORMALIZED),
                rationale=reason))
            run=dict(raw,hypothesis=[*raw["loop"],analyst])
            selected,branch=project(run,"hypothesis",panel,val,cert)
            assert selected==extra
            author=next(e["author"] for e in branch["events"] if e.get("id")=="rule_r3")
            assert author=="analyst enumeration"
            ds=branch["decisions"]
            for a,b in zip(old["decisions"],ds[:2]):
                for k in ("incumbent","nominee","rule","decision","gate","issues","corrections",
                          "old_validation","new_validation","fresh_wins","fresh_losses"):
                    assert a[k]==b[k],(key,k,a[k],b[k])
            for a,b in zip(old["versions"],branch["versions"][:3]):
                for k in ("selected","Qi","QD","rule","validation","discovery"):
                    assert a[k]==b[k]
            assert ds[2]["decision"]=="accept" and ds[2]["witness"] and not ds[2]["issues"]
            assert branch["versions"][-1]["Qi"]==[*old["versions"][-1]["Qi"],"protect_3"]
            protected={}
            for clause in branch["versions"][-1]["Qi"][2:]:
                claim=next(e for e in branch["events"] if e.get("id")==clause)
                assert claim["origin"]=="assumed" and claim["role"]=="required"
                new=claim["required_outputs"]
                if clause=="protect_3":
                    assert protected==kept and new==case["corrections"]
                assert all(cert.replay(extra,x)==v for x,v in new.items())
                protected.update(new)
            for e in branch["events"]:
                if e["kind"]=="definitions":
                    assert verify.sha(e["source"].encode())==e["digest"]
                    stub={k:e[k] for k in ("statements","dependencies","sources","toolchain")}
                    retained=gates.setdefault(e["digest"],stub)
                    assert retained==stub
            # Reuse the archived bundler and facts verbatim. Each family has four
            # rows, so also recompute releases for the first two decisions.
            memory=SimpleNamespace(read_text=lambda:json.dumps(branch),
                                   relative_to=lambda _:Path("analyst/extra.json"))
            receipts=list(release.bundle(memory,cert))
            assert len(receipts)==3 and receipts[-1][0]["accepted"]
            for receipt,statement in receipts:
                retained=goals.setdefault(receipt["theorem"],statement)
                assert retained==statement
            restored=[r["id"] for r in groups[key] if cert.replay(extra,r["x"])==seed.predict(r["x"])]
            assert case["restore"]==restored
            group.update(restored)
            maximum=max(maximum,len(restored))
            log.append(dict(suite=s,model=m,fold=f,rule=extra.describe(),record=data.digest(branch),
                            verdicts=[d["decision"] for d in ds],
                            gate_proofs=[e["proof_digest"] for e in branch["events"] if e["kind"]=="gate"],
                            receipt_names=[t["theorem"] for t,_ in receipts],restored=restored))
        if args.grammar:
            assert group==set(result["restorable"]) and maximum==result["joint_maximum"]
        print("Fixed families",key,len(rules),"reversals",len(group),flush=True)
        summary["changed_records"]+=1
        summary["reviewed_families"]+=len(rules)
        summary["with_restoration"]+=bool(group)
        summary["individual_reversals"]+=len(group)
        summary["joint_maximum"]+=maximum
        summary["original_gains"]+=sum(r["id"] in group and incumbent.predict(r["x"])==r["y"] for r in groups[key])
    if args.grammar:
        assert summary==dict(changed_records=14,reviewed_families=26,with_restoration=13,
                            individual_reversals=178,joint_maximum=150,original_gains=90)
    else:
        assert summary==dict(changed_records=14,reviewed_families=1227,with_restoration=10,
                             individual_reversals=105,joint_maximum=84,original_gains=48)
    print("New family proof obligations",len(gates),len(goals),flush=True)
    batches=[]
    for i,(src,names) in enumerate(release.chunks(goals)):
        lines=verify.run_lean(src)
        deps=verify.audit(lines)
        assert {"AuditContract.release_sound","AuditContract.receipt_accept",*names}<=set(deps)
        assert all(set(deps[n])<={"propext"} for n in names)
        batches.append(dict(source=verify.sha(src.encode()),theorems=names,audit=lines))
        print("Kernel-checked batch",i+1,len(names),flush=True)
    obj=dict(summary=dict(summary),contract=cert.key,adapter=adapter,records=log,
             certificates=gates,statements=goals,batches=batches)
    target="grammar-replays.json" if args.grammar else "trajectories.json"
    (args.data/target).write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
    print(summary,flush=True)


if __name__=="__main__":
    main()
