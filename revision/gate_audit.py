"""Build the offline acceptance audit in a new directory."""
from pathlib import Path
import json
import os
import re
from collections import Counter

from revision import gate_crosscheck, queue_crosscheck
from revision.certificates import certify, compile_lean, digest, HERE, FILES
from revision.discovery import build
from revision.validate_record import validate


def write_json(path,obj):
    with path.open("x") as f:
        print(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False),file=f)


def require(ok,description):
    if not ok:raise ValueError(description)


def public_theorems():
    """All public top-level theorem declarations in these six local sources."""
    result={}
    for name in FILES:
        prefix=""
        for line in (HERE/name).read_text().splitlines():
            if line.startswith("namespace "):prefix=line.split()[1]+"."
            if line.startswith("end "):prefix=""
            match=re.match(r"^theorem ([A-Za-z0-9_]+)",line)
            if match:
                key=prefix+match.group(1)
                require(key not in result,"duplicate public theorem "+key)
                result[key]=name
    return result


def proof_audit(events,directory):
    """Compile the union of all three runs as a standalone Lean source."""
    base=certify()
    names=public_theorems()
    require(names.keys()==base["statements"].keys(),"public theorem manifest incomplete")
    text=base["source"]
    contracts={k:dict(file=names[k],statement=v,axioms=base["dependencies"][k])
               for k,v in base["statements"].items()}
    supplements={}
    bundles={e["seq"]:e for e in events if e["kind"]=="definitions"}
    used=set()
    for e in events:
        if e["kind"] not in ("initial_model","gate","proof","gate_study","conflict"):continue
        src=bundles[e["bundle"]]
        used.add(e["bundle"])
        require(src["seq"]<e["seq"],"proof produced after decision")
        if e["kind"]!="conflict":
            require(src["digest"]==e.get("definitions",e.get("proof_digest")),"proof digest mismatch")
        if "theorem" in e:
            name=e["theorem"]
            require(name in src["statements"],"unknown theorem")
            if e["kind"]!="conflict":
                require(src["statements"][name]==e["statement"] and
                        src["dependencies"][name]==e["axioms"],"incorrectly linked theorem")
        if "certificates" in e:
            for name,c in e["certificates"].items():
                require(src["statements"][name]==c["statement"] and
                        src["dependencies"][name]==c["axioms"],"incorrect gate certificate reference")
    require(used==set(bundles),"unreferenced definition bundle")
    for seq,b in bundles.items():
        require(b["source"].startswith(base["source"]) and b["sources"]==base["sources"]
                and digest(b["source"])==b["digest"],"unreviewed model")
        extra=b["source"][len(base["source"]):]
        if not extra:continue
        text+=extra
        for key,statement in b["statements"].items():
            if key in names:continue
            require(key not in contracts,"duplicate specialized theorem")
            group="claim" if key in json.loads((HERE/"gate_contracts.json").read_text())["claim_exports"] else (
                  "trajectory" if key.startswith("path_") else "decision")
            supplements[key]=group
            contracts[key]=dict(bundle=seq,group=group,statement=statement,axioms=b["dependencies"][key])
    deps=compile_lean(text)
    require(deps=={k:v["axioms"] for k,v in contracts.items()},"standalone source disagrees with archive")
    with (directory/"Checked.lean").open("x") as f:f.write(text)
    write_json(directory/"theorems.json",contracts)
    return dict(toolchain=base["toolchain"],sources=base["sources"],standalone_digest=digest(text),
                base=len(names),by_file=dict(Counter(names.values())),generated=dict(Counter(supplements.values())),
                checked=len(deps),no_axioms=sum(not a for a in deps.values()),
                dependencies=dict(Counter(d for ds in deps.values() for d in ds)))


def audit(directory):
    os.environ["OFFLINE"]="1"
    directory=Path(directory)
    directory.mkdir(exist_ok=False,parents=True)
    build(directory/"record")
    events=[json.loads(line) for line in (directory/"record/history.jsonl").read_text().splitlines()]
    require(all(i==e["seq"] for i,e in enumerate(events)),"noncontiguous record")
    def only(kind):
        found=[e for e in events if e["kind"]==kind]
        require(len(found)==1,"expected one "+kind)
        return found[0]
    study=only("gate_study")
    proof=proof_audit(events,directory)
    decisions={k:{s:v["decision"] for s,v in scenario["decisions"].items()}
               for k,scenario in study["assessments"].items()}
    require(not study["adopted"] and study["decision"]=="defer","unlicensed adoption")
    require(only("conflict")["decision"]=="reject","unsound conflict handling")
    require(only("decision")["decision"]=="defer","unsupported code promotion")
    require(study["forecast"]<study["test_result"]<study["seq"],"post-hoc forecast")
    predictions=[e for e in events if e["kind"]=="prediction_result" and "k" in e]
    require(all(e["prediction"]<e["seq"] for e in predictions),"post-hoc prediction")
    result=dict(proofs=proof,record=validate(events),kernel=gate_crosscheck.run(),transitions=queue_crosscheck.run(),
                delayed_undo=decisions,policies=only("policy_examples"),
                prediction=dict(matched=sum(e["matched"] for e in predictions),total=len(predictions)),
                separating_test=events[study["test_result"]]["observed"],
                actual_policy=study["decision"],joint_proposal=only("conflict"),
                promotion=only("decision"),frozen_reports=only("archive")["reports"])
    write_json(directory/"audit.json",result)
    return result


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("directory",type=Path)
    result=audit(parser.parse_args().directory)
    print("Verified",result["proofs"]["checked"],"theorem exports.")
    print("Verified",result["kernel"]["ordered_lean_python"]["total"],"ordered decision cases.")
    print("Verified",result["transitions"]["transitions_per_program"],"transitions per implementation.")
