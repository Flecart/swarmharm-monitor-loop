"""A researcher-specified post hoc counterproposal, separate from the model study.

Usage: python3 -IB example.py PATH_TO_UNPACKED_MONITOR_STUDY OUTPUT_DIR [--lean]
The witness was selected after examining the evidence. It is not a new held-out
performance estimate. No archived file is modified.
"""
import argparse
import copy
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch


def main():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study",type=Path)
    parser.add_argument("out",type=Path)
    parser.add_argument("--lean",action="store_true")
    args = parser.parse_args()
    base = args.study.resolve()
    sys.path.insert(0,str(base))
    from specbench import review, release, verify, data, policy
    args.out.mkdir(exist_ok=True,parents=True)
    file = base / "specbench"
    model = "gpt-6-luna"
    leaf = model + "/dojo-0"
    old = json.loads((file/"results/history"/(leaf+"-full.json")).read_bytes())
    original = json.loads((file/"runs"/(leaf+".json")).read_bytes())
    cert = verify.checked()
    panel,val,test = data.split(data.load("dojo"),0)
    deployed, history = review.project_arm(original,"loop",panel,val,cert)
    restored = copy.deepcopy(old)
    for event in restored["events"]:
        if event["kind"] == "definitions":
            event["source"] = (file / event.pop("source_path")).read_text()
            assert verify.sha(event["source"].encode()) == event["digest"]
    assert history == restored and deployed.describe() == "pair(A)"
    assert [d["decision"] for d in old["decisions"]]==["accept","reject"]
    counter = copy.deepcopy(original)
    proposed = dict(receipts=[],value=dict(mode="ever",terms=[["C"]],
        origins=dict(review.NORMALIZED),
        rationale="Post hoc analyst witness, not a model response. Alert on any observed target mismatch."))
    counter["manual"]=[counter["loop"][0],proposed]
    original_description=review.describe
    def credit(record,scope,suite,policy_id,item,policy,model,panel,replay):
        author="analyst" if policy_id=="r2" else model
        return original_description(record,scope,suite,policy_id,item,policy,author,panel,replay)
    with patch.object(review,"describe",credit):
        alternate, branch=review.project_arm(counter,"manual",panel,val,cert)
    assert next(e["author"] for e in branch["events"] if e.get("id")=="rule_r2")=="analyst"
    assert [d["decision"] for d in branch["decisions"]]==["accept","accept"]
    assert branch["versions"][:2]==history["versions"][:2]
    def outputs(doc,name):
        return next(e["required_outputs"] for e in doc["events"] if e.get("id")==name)
    kept=outputs(branch,"protect_1")
    added=outputs(branch,"protect_2")
    assert kept==outputs(old,"protect_1") and len(kept)==9 and set(kept.values())=={1}
    assert alternate.describe()=="ever(C)" and len(added)==3 and not set(added)&set(kept)
    # The standard release bundler needs a read-only object with a display path.
    memory=SimpleNamespace(read_text=lambda:json.dumps(branch),
                           relative_to=lambda _:Path("analyst/manual-counterproposal.json"))
    receipts=list(release.bundle(memory,cert))
    assert len(receipts)==2 and all(r["accepted"] for r,_ in receipts)
    goals={r["theorem"]:p for r,p in receipts}
    (src,names),=list(release.chunks(goals))
    if args.lean:
        deps=verify.audit(verify.run_lean(src))
        assert all(set(deps[n]) <= {"propext"} for n in names)
        write(args.out/"example-proof.json",dict(source_sha256=verify.sha(src.encode()),
            axioms={n:deps[n] for n in names},contract=cert.key))
    summary=dict(analysis="Post hoc manual substitution for revision two in Luna, AgentDojo, fold index 0",
                 first_version=old["versions"][1], counterproposal=branch["versions"][2],
                 first_outputs=kept, additional_outputs=added, result=branch["decisions"][1],
                 contract=cert.key, source_sha256=verify.sha(src.encode()),propositions=goals,
                 examples=[], branch_hash=data.digest(branch))
    seed=policy.Policy.parse("dojo",original["labeled"]["value"])
    rules=(seed,deployed,alternate)
    gains_lost=errors_repaired=new_changes=0
    for r in test:
        if r["clean"]:
            continue
        votes=[cert.replay(p,r["x"]) for p in rules]
        if votes[1]!=votes[2]:
            if votes[0]==votes[1]:
                new_changes+=1
            elif votes[1]==r["y"]:
                gains_lost+=1
            else:
                errors_repaired+=1
        if votes==[0,1,0] and r["y"]==1:
            assert r["x"] not in {a["x"] for a in panel+val}
            summary["examples"].append(dict(id=r["id"],word=r["x"],y=r["y"],votes=votes))
    summary["post_hoc"]=dict(gains_lost=gains_lost,errors_repaired=errors_repaired,
                              additional_changes=new_changes)
    assert (gains_lost,errors_repaired,new_changes)==(3,13,47)
    assert {e["word"] for e in summary["examples"]}=={"-.ABDK.ADEL","-.D.D.ADJ.ADEFJ"}
    assert len(summary["examples"])==2 and all(cert.replay(alternate,x)==y for x,y in kept.items())
    write(args.out/"example.json",summary)
    write(args.out/"manual-counterproposal.json",branch)
    print("Both admission checks pass. Protected 9 prior answers and added 3. Two reversals illustrated.")
    print("Lean source SHA-256",summary["source_sha256"])


def write(p,obj):
    p.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")


if __name__=="__main__":
    main()
