"""Validate the curated capacity-ten record independently of its writer.

This verifies a local reconstruction, not arbitrary logs or programs. Replays
use only the two source texts frozen by the reviewed queue contract.
"""
from collections import Counter
import json

from revision.record import Record
from revision.acceptance import gate, Reason, Separation, decision_certificate
from revision.gate_study import check_bindings, validate_trace, model_rows, ACTIVE, SCOPE, BUG, WITNESS
from revision.certificates import HERE, digest
from revision.queue_trace import _same, execute
from revision.trial import fn


def validate(events):
    from revision.discovery import source, promotion
    def require(ok,message):
        if not ok:raise ValueError(message)
    first=events[0]
    require(first["kind"]=="request","missing request")
    r=Record(first["text"],first["source"])
    r.events=events
    r.claims={e["id"]:e for e in events if e["kind"]=="claim"}
    check_bindings(r)
    counts=Counter(e["kind"] for e in events)
    require(counts["claim"]==len(r.claims),"claim reused")
    require(all(counts[k]==1 for k in ("request","adoption","decision","gate_study","revision",
                                        "initial_model","conflict","model_table")),"missing or duplicate decision")
    require(counts["prediction"]==2 and counts["prediction_result"]==7,"missing predictions")
    coverage={"initial":"QueueGate.initial_covered","retainedPair":"QueueGate.retained_covered",
              "extended":"QueueGate.extended_covered"}
    observations={"keep":"restore","forget":"refuse","immediateOnly":"refuse"}
    expected_D={"guarded":["restore","refuse"],"forget":["refuse","refuse"],"always":["restore","overflow"]}
    remaining={(k,n) for k in expected_D for n in (2,3)}
    evidence=set()
    traces={"S0":{},"S1":{}}
    manifest=json.loads((HERE/"gate_contracts.json").read_text())
    actual={}
    for i,e in enumerate(events):
        require(type(e["seq"]) is int and e["seq"]==i,"event order")
        def link(n,expected):
            require(type(n) is int and 0<=n<i and events[n]["kind"]==expected,
                    f"broken {expected} reference at {i}")
            return events[n]
        kind=e["kind"]
        if kind=="definitions":
            require(digest(e["source"])==e["digest"] and e["sources"]==manifest["sources"],
                    "stale proof definitions")
        if "bundle" in e:
            bundle=link(e["bundle"],"definitions")
            require(e.get("definitions",bundle["digest"])==bundle["digest"],"proof digest")
            if "theorem" in e:
                name=e["theorem"]
                require(name in bundle["statements"],"missing export")
                if "statement" in e:
                    require(bundle["statements"][name]==e["statement"] and
                            bundle["dependencies"][name]==e["axioms"],"theorem mismatch")
        if "claim_revision" in e:
            claim=link(e["claim_revision"],"claim")
            require(claim["id"]==e["claim"] and claim["scope"]==e["scope"],"claim mismatch")
        if kind=="proof":
            require(e["checked"] is True and e["transfer"]=="none","unverified proof")
            require(e["theorem"] not in actual,"duplicate claim theorem")
            actual[e["theorem"]]={k:e[k] for k in ("claim","version","value","target","statement","premises")}
        elif kind=="trace":
            validate_trace(r,e)
            key=(e["policy"],tuple(e["inputs"]))
            require(key not in traces[e["version"]],"duplicate control")
            traces[e["version"]][key]=e["events"]
        elif kind=="initial_model":
            default=e["default"]
            trace=link(default["observation"],"trace")
            require(default["reversible"] is True and default["source"]=="assumed"
                    and default["key"]=="retention" and e["theorem"]=="QueueScope.keepActive"
                    and e["coverage"]==coverage["extended"] and e["ordering"]=="QueueGate.extended_named"
                    and trace["version"]=="S0" and trace["results"][default["key"]] is True
                    and e["coverage"] in bundle["statements"] and e["ordering"] in bundle["statements"],
                    "bad initial default")
        elif kind=="adoption":
            table=link(e["table"],"model_table")
            require(e["active"]==list(ACTIVE) and _same(table["facts"],e["model_values"]) and
                    _same(e["model_values"],{m:{k:row[k] for k in ACTIVE} for m,row in model_rows().items()}),
                    "changed initial model judgments")
            require(e["witnesses"]==["keep","immediateOnly"] and
                    len(e["evidence"])==1 and link(e["evidence"][0],"initial_model")["model"]=="keep",
                    "bad joint witness")
        elif kind=="evidence":
            src=link(e["ref"],e["mode"])
            require(e["scope"]==src["scope"] and e["version"]==src["version"],"evidence mismatch")
            if e["mode"]=="proof":
                require(src["claim"]==e["id"] and e["target"]==src["target"],"proof substitution")
                correct="established" if src["value"] else "refuted"
            elif e["mode"]=="trace":
                require(e["target"]=="code","trace target")
                value=src["results"][e["id"]]
                correct={"forall":("refuted","support_only"),"exists":("nonwitness","established")}[
                            r.claims[e["id"]]["quantifier"]][value]
            else:raise ValueError("unexpected evidence method")
            require(e["status"]==correct,"evidence polarity")
            pair=(src["seq"],e["id"])
            require(pair not in evidence,"duplicated evidence")
            evidence.add(pair)
        elif kind=="snapshot":
            state={k:v for k,v in e.items() if k not in ("seq","kind")}
            require(_same(state,r.snapshot(e["version"],through=i-1)),"incorrect snapshot")
        elif kind=="revision":
            refs=[link(n,"evidence") for n in e["evidence"]]
            require((e["from_version"],e["to_version"],e["license"])==("S0","S1","bound")
                    and e["licensed"] is True and
                    all(ref["version"]==e["from_version"] and ref["id"]==e["license"] for ref in refs)
                    and any(ref["status"]=="refuted" for ref in refs),"unlicensed repair")
        elif kind=="conflict":
            require(e["scope"]==SCOPE and e["proposal"]==["restore","keep_items"] and
                    e["active"]==list(ACTIVE) and e["theorem"]=="QueueGate.joint_infeasible" and
                    e["decision"]=="reject" and e["retained"] is True and e["code_transfer"]=="none",
                    "unverified conflict decision")
        elif kind=="decision":
            require(e["licensed"] is link(e["revision"],"revision")["licensed"],"repair license changed")
            old,new=traces["S0"],traces["S1"]
            require(old.keys()-new.keys()=={("initial default evidence",(1,"P",2))} and
                    new.keys()<=old.keys(),"control history omitted")
            controls=[key for key in new if key[0]=="control"]
            boundary=("boundary",tuple(BUG))
            require(len(controls)==e["controls"]==8 and len(new)==9 and boundary in new,"control count")
            reply=new[boundary][-1]
            replayed=(all(_same(old[k],new[k]) for k in controls) and
                      _same(old[boundary][:-1],new[boundary][:-1]) and reply["response"]=="fail" and
                      _same(reply["public"],list(range(2,12))) and _same(reply["saved"],1))
            verdict=promotion(r.snapshot("S1",through=i-1),e["licensed"],replayed)
            require(_same(verdict,{k:e[k] for k in verdict}),"wrong promotion decision")
        elif kind=="prediction_result":
            forecast=link(e["prediction"],"prediction")
            if "k" in e:
                policy,k=e["policy"],e["k"]
                require((policy,k) in remaining and forecast["alternatives"]==expected_D and
                        forecast["initial_size"]==8 and forecast["insertions"]==[2,3] and
                        forecast["theorem"]=="boundary","unknown or repeated continuation")
                remaining.remove((policy,k))
                code=source(policy=="always")
                if policy=="forget":code=code.replace("q+(a,),h","q+(a,),None")
                inputs=list(range(1,9))+["P"]+list(range(9,9+k))+["U"]
                path=execute(fn(code),inputs)
                require(_same(path,e["events"]) and _same(inputs,e["inputs"]) and code==e["source"],
                        "wrong policy, inputs or prediction replay")
                observed=("overflow" if len(path[-1]["public"])>10 else
                          "restore" if path[-1]["response"]=="ok" else "refuse")
                require(e["outcome"]==observed,"wrong boundary outcome")
                index=forecast["insertions"].index(e["k"])
                expected=forecast["alternatives"][e["policy"]][index]
                require(e["matched"] is (expected==e["outcome"]),"changed prediction")
        elif kind=="gate_study":
            result=link(e["test_result"],"prediction_result")
            forecast=link(e["forecast"],"prediction")
            require(result["prediction"]==forecast["seq"] and forecast["expected"]==result["observed"]==observations
                    and result["original"]==forecast["original"]==json.dumps(BUG)
                    and result["test"]==forecast["test"]==json.dumps(WITNESS)
                    and result["scope"]==forecast["scope"]==SCOPE
                    and result["proposal"]==forecast["proposal"]==e["claim"]=="delayed"
                    and result["matched"] is True,"separating experiment missing or disputed")
            require(set(e["assessments"])==set(coverage),"missing model family")
            require(link(e["active_specification"],"adoption")["active"]==list(ACTIVE),"stale obligations")
            raw=model_rows()
            codes={"keep":"(QueueScope.lift false)","forget":"(QueueScope.lift true)",
                   "immediateOnly":"QueueScope.immediateOnly"}
            from revision.gate_study import _lean_path
            for m,code in codes.items():
                path=result["paths"][m]
                statement=f"QueueScope.examplePath {code} = {_lean_path(path)}"
                require(statement==bundle["statements"]["path_"+m],"trajectory mismatch")
                expected=([1,2,3],"ok") if result["observed"][m]=="restore" else ([2,3],"fail")
                require(_same((path[-1][0],path[-1][3]),expected),"observation projection")
            for table,scenario in e["assessments"].items():
                require(scenario["proof"]==coverage[table] and scenario["proof"] in e["certificates"],
                        "missing coverage proof")
                require(set(scenario["decisions"])=={"as_requested","with_explicit_priority","without_further_test"},
                        "missing policy condition")
                rows={m:dict(raw[m],overflow=not raw[m]["overflow"]) for m in scenario["model_order"]}
                for label,check in scenario["decisions"].items():
                    rationale=check["justification"]
                    plan=check["prediction"]
                    why=Reason(**dict(rationale,excluded=tuple(rationale["excluded"]))) if rationale else None
                    test=Separation(**plan) if plan else None
                    require((why is None)==(label=="as_requested") and
                            (test is None)==(label=="without_further_test"),"mislabelled policy condition")
                    require(_same(check["outcomes"],{k:result[k] for k in
                              ("proposal","scope","original","test","replay","observed")}),
                            "outcomes not from the recorded experiment")
                    rebuilt=gate(rows,scenario["base"],"delayed",why,test,scope=SCOPE,outcomes=check["outcomes"])
                    require(_same(dict(rebuilt,certificate=check["certificate"]),check),"changed gate assessment")
                    name,expected,_=decision_certificate(check["certificate"],rebuilt,table)
                    require(name==f"gate_{table}_{label}" and expected==bundle["statements"][name],
                            "different certified decision")
    require(not remaining,"missing continuation")
    required={(e["seq"],key) for e in events if e["kind"]=="trace" for key in e["results"]}
    required.update((e["seq"],e["claim"]) for e in events if e["kind"]=="proof")
    require(required==evidence,"missing evidence")
    require(_same(actual,manifest["claim_exports"]),"claim export inventory changed")
    return dict(events=len(events),evidence=counts["evidence"],traces=counts["trace"],
                bundles=counts["definitions"],snapshots=counts["snapshot"])
