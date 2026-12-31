"""Check explicit hypothetical successors with the archived gate and release contract.

This post hoc sensitivity analysis never edits the saved study. Starting from the
final Q in each changed record, compare its frozen family plus one new proposal.
The proposal list depends only on discovery and validation. Test rows determine
which records need checks, then which of those frozen proposals reverse an answer.
Run with --lean to issue fresh kernel calls. Otherwise replay a saved transcript.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys


def candidate(k, policies, selected, active, protections, panel, val, cand, cert):
    prior = policies[selected]
    suite, model, fold = k
    family = {**policies, "extra":cand}
    assert len(family) == len(policies)+1 and cand not in {prior}
    scope = f"{suite}/{model}/fold{fold}/sensitivity/{data.digest([panel,val])[:16]}"
    # The candidate list already used validation. Recreate the protocol's paired forecasts.
    D = {r["x"] for r in panel}
    forecasts = {r["x"]:[cand.predict(r["x"]), prior.predict(r["x"])] for r in val}
    observed = {x:[cert.replay(cand,x),cert.replay(prior,x)] for x in forecasts}
    assert observed == forecasts
    fresh = {x for x,(a,b) in forecasts.items() if x not in D and a!=b}
    sep = next(x for x in forecasts if x in fresh)
    correct = {r["x"]:r["y"] for r in panel
               if cert.replay(cand,r["x"])==r["y"]!=cert.replay(prior,r["x"])}
    original = next(iter(correct))
    wins = [r["id"] for r in val if r["x"] in fresh and observed[r["x"]][0]==r["y"]]
    gain = policy.score(cand,val)-policy.score(prior,val)
    assert wins and gain>0 and {cert.replay(cand,x) for x in D}=={0,1}
    name = "protect_extra"
    clauses = {**protections,name:correct}
    rows = {m:dict(reading=True, memory=cert.safe(p), trigger=bool(correct),
                   **{c:all(cert.replay(p,x)==y for x,y in a.items())
                      for c,a in clauses.items()}) for m,p in family.items()}
    assert all(rows["extra"][c] for c in active) and all(rows[selected][c] for c in active)
    plan = review.Separation(name,scope,"extra",selected,original,sep,
                             *(str(i) for i in forecasts[sep]))
    out = dict(scope=scope,proposal=name,test=sep,original=original,replay="matched",
               observed={"extra":str(observed[sep][0]),selected:str(observed[sep][1])})
    draft = review.gate(rows,active,name,None,plan,scope=scope,outcomes=out)
    reason = review.Reason(name,scope,"declared assumption",
                           tuple(draft["potential_exclusions"]),review.PREFERENCE)
    judgement = review.gate(rows,active,name,reason,plan,scope=scope,outcomes=out)
    assert judgement["decision"]=="accept" and all(judgement["checks"].values())
    assert "extra" in judgement["positive"] and selected in judgement["negative"]
    old = {x:y for c in protections.values() for x,y in c.items()}
    assert not set(old)&set(correct)
    flags = judgement["checks"]
    facts = judgement["facts"]
    # Same serialization as specbench.release.bundle, here with all three original
    # rivals and one hypothetical successor. No other counterproposal is assumed.
    statement = " ".join(["AuditContract.receipt","."+cand.mode,release.requirements(cand,old),
        release.requirements(cand,correct),release.lean_rows(facts),
        release.lean_rows({"extra":facts["extra"]})[1:-1],
        release.literal(flags["justification"]),release.literal(flags["productivity"]),
        release.literal(judgement["decision"]=="accept"),"= true"])
    theorem = "checked_"+verify.sha(statement.encode())[:24]
    return dict(candidate=cand.describe(),theorem=theorem,old=len(old),corrections=correct,
                score_gain=str(gain),first_fresh_disagreement=sep,first_fresh_win=wins[0],
                gate_digest=data.digest(judgement)),statement


def generate(study, cert, screen):
    records = screen.freeze(study)
    changes = screen.collect(study,records)
    results,goals=[],{}
    summary = Counter()
    for key, items in changes.items():
        s,m,f = key
        first,last,prior,panel,val,_,_,eligible = records[key]
        doc = json.loads((study/"results"/"history"/m/f"{s}-{f}-full.json").read_bytes())
        family = next(e for e in doc["events"] if e["kind"]=="family")
        assert family["contract"]==cert.key and doc["protected"]
        policies={k:policy.Policy.parse(s,d) for k,d in family["grammar"].items()}
        end=doc["versions"][-1]
        assert policies[end["selected"]]==last and len(policies)==3
        active=end["Qi"]
        protections={c:next(e["required_outputs"] for e in doc["events"] if e.get("id")==c)
                     for c in active[2:]}
        assert prior=={x:v for a in protections.values() for x,v in a.items()}
        cases=[]
        for mode,term in eligible:
            p=policy.Policy(mode,(term,))
            assert policy.Policy.parse(s,p.as_dict())==p
            entry,proposition=candidate(key,policies,end["selected"],active,
                                        protections,panel,val,p,cert)
            saved=goals.setdefault(entry["theorem"],proposition)
            assert saved==proposition
            restored=[r["id"] for r in items if cert.replay(p,r["x"])==first.predict(r["x"])]
            entry["restore"]=restored
            cases.append(entry)
        ids={i for e in cases for i in e["restore"]}
        summary["changed_records"]+=1
        summary["checked"]+=len(cases)
        summary["with_successor"]+=bool(cases)
        summary["original_gains"]+=sum(r["id"] in ids and r["y"]==last.predict(r["x"]) for r in items)
        summary["original_losses"]+=sum(r["id"] in ids and r["y"]!=last.predict(r["x"]) for r in items)
        summary["reversible"]+=len(ids)
        summary["one_per_record"]+=max((len(e["restore"]) for e in cases),default=0)
        results.append(dict(suite=s,model=m,fold=f,incumbent=last.describe(),
                            eligibility_digest=data.digest(eligible),cases=cases))
        print(s,m,f,":",len(cases),"admissible successors,",len(ids),"changes reversible",flush=True)
    assert summary == dict(changed_records=14,checked=1227,with_successor=11,
                           original_gains=48,original_losses=57,reversible=105,one_per_record=84)
    return dict(summary=dict(summary),contract=cert.key,records=results,statements=goals)


def main():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study",type=Path)
    parser.add_argument("receipt",type=Path)
    parser.add_argument("--lean",action="store_true",help="Recompile and write a checked receipt.")
    args=parser.parse_args()
    base=args.study.resolve()
    sys.path[:0]=[str(base),str(Path(__file__).resolve().parent)]
    global data,policy,review,verify,release
    from specbench import data,policy,review,verify,release
    import next_proposal as screen
    screen.FEATURES,screen.digest,screen.load,screen.split=data.FEATURES,data.digest,data.load,data.split
    screen.Policy,screen.score=policy.Policy,policy.score
    checked=generate(base/"specbench",verify.checked(),screen)
    goals=checked["statements"]
    print(len(goals),"distinct Lean computations",flush=True)
    saved=None if args.lean else json.loads(args.receipt.read_bytes())
    batches=[]
    for i,(src,names) in enumerate(release.chunks(goals)):
        lines=verify.run_lean(src) if args.lean else saved["batches"][i]["audit"]
        deps=verify.audit(lines)
        assert {"AuditContract.release_sound","AuditContract.receipt_accept",*names}<=set(deps)
        assert all(set(deps[n])<={"propext"} for n in names)
        batches.append(dict(source=verify.sha(src.encode()),theorems=names,audit=lines))
        print("Checked batch",i+1,len(names),flush=True)
    checked["batches"]=batches
    if args.lean:
        args.receipt.write_text(json.dumps(checked,sort_keys=True,indent=2)+"\n")
    else:
        assert saved==checked
    print(checked["summary"])


if __name__=="__main__":
    main()
