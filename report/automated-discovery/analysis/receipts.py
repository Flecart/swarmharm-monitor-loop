"""Check saved evidence against the archived model, episode histories and program lists.

No fresh kernel call. Recompute the concrete release formulas, not merely counts.
For a fresh build use the top-level reproduce.py --lean.
"""
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace
import json
import re
import sys

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
queue,monitor=(Path(x).resolve() for x in sys.argv[1:3])
here=Path(__file__).resolve().parent
sys.path[:0]=[str(monitor),str(here)]
from specbench import data,policy,review,release,verify
from revision.acceptance import decision_certificate
import next_proposal as screen
from trajectories import extend

screen.FEATURES,screen.digest,screen.load,screen.split=data.FEATURES,data.digest,data.load,data.split
screen.Policy,screen.score=policy.Policy,policy.score
root=monitor/"specbench"
D=here.parent/"data"
def read(name):return json.loads((D/(name+".json")).read_bytes())
def sha(source):return verify.sha(source.encode())
def source(name):return (here/name).read_text()
cert=verify.checked()
prefix=read("lean-check")
assert prefix["dovetail"]==verify.DOVE_COMMIT
assert prefix["source_sha256"]==sha(verify.source()+"\n"+"\n".join(
    [(root/"Release.lean.inc").read_text(),source("Consequence.lean"),source("ReleaseLink.lean.inc")]))
qsrc=(queue/"revision/Undo.lean").read_text()
qsrc=re.sub(r"^#print axioms .*?$","",qsrc,flags=re.MULTILINE)+"\n"+source("Observable.lean.inc")
obs=read("observable")
assert obs["source"]==sha(qsrc)
for record in (prefix,obs):
    assert all(set(deps)<=verify.ALLOWED for deps in record["axioms"].values())

manual=read("manual-counterproposal")
example=read("example")
assert data.digest(manual)==example["branch_hash"]
assert [e["author"] for e in manual["events"] if e.get("id")=="rule_r2"]==["analyst"]
for d in manual["decisions"]:
    d["facts"]={k:d["facts"][k] for k in ("seed","r1","r2")}
memory=SimpleNamespace(read_text=lambda:json.dumps(manual),relative_to=lambda _:Path("analyst"))
goals={r["theorem"]:p for r,p in release.bundle(memory,cert)}
assert goals==example["propositions"]
(src,names),=list(release.chunks(goals))
ep=read("example-proof")
assert ep["source_sha256"]==example["source_sha256"]==sha(src)
assert set(ep["axioms"])==set(names)
assert all(set(v)<={"propext"} for v in ep["axioms"].values())
assert len(example["first_outputs"])==9 and len(example["additional_outputs"])==3
assert len(example["examples"])==2 and all(r["votes"]==[0,1,0] for r in example["examples"])

def audit_batches(record):
    assert cert.key==record["contract"]
    goals=record["statements"]
    for key,stmt in goals.items():
        assert key=="checked_"+sha(stmt)[:24]
    for (src,names),batch in zip(release.chunks(goals),record["batches"],strict=True):
        assert batch["theorems"]==names and batch["source"]==sha(src)
        audit=verify.audit(batch["audit"])
        assert {"AuditContract.release_sound","AuditContract.receipt_accept",*names}<=set(audit)
        assert all(set(audit[n])<={"propext"} for n in names)
    return goals

# Reconstruct the frozen four-row tables in their original order.
def trajectory(item,raw,panel,val,first,last,extra,required,old,proofs,goals):
    s=item["suite"]
    programs={k:policy.Policy.parse(s,v["value"]) for k,v in zip(
        ("seed","r1","r2"),[raw["labeled"],*raw["loop"]],strict=True)}
    programs["r3"]=extra
    assert programs["seed"]==first
    assert len(set(programs))>=2 and all(cert.safe(p) for p in programs.values())
    inc=first
    kept={}
    D={r["x"] for r in panel}
    gate_names=[]
    for i,nominee in enumerate(("r1","r2","r3")):
        p=programs[nominee]
        if i==2:
            assert kept==required and inc==last
        new={r["x"]:r["y"] for r in panel if p.predict(r["x"])==r["y"]!=inc.predict(r["x"])}
        def keep(p,clause):return all(cert.replay(p,x)==y for x,y in clause.items())
        facts={k:[keep(v,kept),keep(v,new),bool(new)] for k,v in programs.items()}
        wins=any(r["x"] not in D and p.predict(r["x"])==r["y"]!=inc.predict(r["x"]) for r in val)
        differs=any(r["x"] not in D and p.predict(r["x"])!=inc.predict(r["x"]) for r in val)
        license_flag=bool(keep(p,kept) and new and len({p.predict(x) for x in D})==2 and
                          wins and policy.score(p,val)>policy.score(inc,val))
        productive=bool(keep(p,kept) and new and differs)
        from revision.acceptance import decide
        gate=decide(facts,license_flag,productive)
        result=gate["decision"] if keep(p,kept) else "reject"
        assert result==item["verdicts"][i]
        if i<2:
            assert result==old["decisions"][i]["decision"]
        else:
            assert result=="accept"
        if gate["positive"]:
            name,stmt,_=decision_certificate("checkedAddition",dict(gate,facts=facts))
            gate_names.append(proofs[stmt])
        accepted=result=="accept"
        receipt=" ".join(["AuditContract.receipt","."+p.mode,release.requirements(p,kept),
            release.requirements(p,new),release.lean_rows(facts),release.lean_rows({nominee:facts[nominee]})[1:-1],
            *(release.literal(v) for v in (license_flag,productive,accepted)),"= true"])
        assert goals[item["receipt_names"][i]]==receipt
        if accepted:
            kept.update(new)
            inc=p
    assert gate_names==item["gate_proofs"]
    return len(gate_names)


frozen=screen.freeze(root)
changes=screen.collect(root,frozen)
def check_families(fixed,counts,records=None):
    assert fixed["adapter"]==extend(review,verify)[1]
    goals=audit_batches(fixed)
    families,releases,additions,expected_joint,expected_union,gains=counts
    assert len(goals)==releases
    assert set(goals)=={v for item in fixed["records"] for v in item["receipt_names"]}
    proofs={}
    for k,m in fixed["certificates"].items():
        assert all(set(deps)<=verify.ALLOWED for deps in m["dependencies"].values())
        for fname,digest in m["sources"].items():
            assert sha((monitor/"revision"/fname).read_text())==digest
        proofs[m["statements"]["checkedAddition"]]=k
    assert len(proofs)==len(fixed["certificates"])==14
    branches={(t["suite"],t["model"],t["fold"],t["rule"]):t for t in fixed["records"]}
    assert len(branches)==len(fixed["records"])==families
    totals=Counter()
    for key,rows in changes.items():
        s,m,f=key
        raw=json.loads((root/"runs"/m/f"{s}-{f}.json").read_bytes())
        original=json.loads((root/"results/history"/m/f"{s}-{f}-full.json").read_bytes())
        first,last,required,panel,val,_,_,eligible=frozen[key]
        restored=set()
        maximum=0
        if records is not None:
            result=records[key]
            assert result["eligibility_digest"]==data.digest(eligible)
            rules=[policy.Policy.parse(s,c["rule"]) for c in result["cases"]]
        else:
            rules=[policy.Policy(mode,(term,)) for mode,term in eligible]
        for j,extra in enumerate(rules):
            t=branches.pop((*key,extra.describe()))
            totals["gate_certificates"]+=trajectory(t,raw,panel,val,first,last,extra,required,original,proofs,goals)
            ids=[r["id"] for r in rows if cert.replay(extra,r["x"])==first.predict(r["x"])]
            assert ids==t["restored"]
            if records is not None:
                case=result["cases"][j]
                assert ids==case["restore"] and case["candidate"]==extra.describe()
                assert case["corrections"]=={r["x"]:r["y"] for r in panel
                    if extra.predict(r["x"])==r["y"]!=last.predict(r["x"])}
                assert case["validation_before"]==str(policy.score(last,val))
                assert case["validation_after"]==str(policy.score(extra,val))
            restored.update(ids)
            maximum=max(maximum,len(ids))
        if records is not None:
            assert maximum==result["joint_maximum"]
            assert restored==set(result["restorable"])
            assert not maximum or maximum==len(result["cases"][0]["restore"])
        totals["maximum"]+=maximum
        totals["individual"]+=len(restored)
        totals["gains"]+=sum(r["id"] in restored and r["y"]==last.predict(r["x"]) for r in rows)
    assert not branches
    assert totals==dict(gate_certificates=additions,maximum=expected_joint,individual=expected_union,gains=gains)
    assert fixed["summary"]["original_gains"]==gains and fixed["summary"]["joint_maximum"]==expected_joint
    print(f"Reconstructed {families:,} fixed families, {3*families:,} release decisions and {additions:,} gate certificates.")
    print(f"{expected_union} individual reversals including {gains} gains. Joint witness {expected_joint}. "
          f"Checked {releases} distinct release propositions.")

check_families(read("trajectories"),(1227,368,2960,84,105,48))
records={(r["suite"],r["model"],r["fold"]):r for r in read("unions")["records"]}
assert set(records)==set(changes)
check_families(read("grammar-replays"),(26,49,68,150,178,90),records)
