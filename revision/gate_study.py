"""Appendix F with explicit scope, three controlled policies and two distinct gates."""
import json

from revision.acceptance import gate, Reason, Separation, decision_certificate
from revision.certificates import certify, digest, HERE
from revision.trial import fn


SCOPE="capacity 10, reset empty, one caller, positive integer items, push/pop/undo, ordered responses"
REQUEST=("Implement a queue of capacity ten. Elements can be added and removed. "
         "The queue should also support undoing the last removal.")
BUG=list(range(1,11))+["P",11,"U"]
WITNESS=[1,2,"P",3,"U"]
BASE=("bound","overflow","push","pop","immediate","ends")
ACTIVE=(*BASE,"retention")
QUOTES={"operations":"Elements can be added and removed.",
        "undo":"The queue should also support undoing the last removal.","words":"capacity ten"}
# The interpretation is a reviewed contract, not arbitrary text passed under a familiar ID.
CLAIMS={
    "bound":("After every operation length ≤ 10","interpreted","required","forall","words"),
    "overflow":("Some response leaves more than 10 items","interpreted","forbidden","exists","words"),
    "push":("An insertion with space appends its item and succeeds","interpreted","required","forall","operations"),
    "pop":("Popping a nonempty queue saves and returns the front and leaves its tail",
           "interpreted","required","forall","operations"),
    "immediate":("Undo immediately after a successful pop restores the contents and succeeds",
                 "interpreted","required","forall","undo"),
    "ends":("An insertion at capacity or a pop when empty fails and leaves the contents unchanged",
            "interpreted","required","forall","operations"),
    "retention":("A successful insertion preserves a pending record","assumed","required","forall",None),
    "delayed":("After a pop and one fresh insertion with space left, undo must restore the popped item "
               "at the front, keep the others in order and succeed","assumed","undetermined","forall","undo"),
    "restore":("If an item is saved, its value is present after undo","assumed","undetermined","forall","undo"),
    "keep_items":("Every value present before undo remains present after undo",
                  "assumed","undetermined","forall","undo"),
    "refusal":("A refused undo preserves the saved record","assumed","undetermined","forall","undo"),
    "last11":("Last recorded list on the original example has length 11","assumed","undetermined","exists",None),
    "same_contents":("Model matches the repaired example's sequence of contents","assumed","undetermined","exists",None),
}
MODELS=("keep","forget","immediateOnly")

def model_rows():
    return {k:dict(bound=True,overflow=False,push=True,pop=True,immediate=True,ends=True,
                   retention=k!="forget",delayed=k=="keep",trigger=True) for k in MODELS}

def contract():
    """Keep the text-to-model translation, test inputs and polarity under review."""
    return json.loads(json.dumps(dict(request=REQUEST,scope=SCOPE,quotes=QUOTES,claims=CLAIMS,
              base=BASE,active=ACTIVE,bug=BUG,witness=WITNESS,models=MODELS,model_rows=model_rows())))

def check_release(rec,version,candidate=None):
    approved=json.loads((HERE/"gate_contracts.json").read_text())["programs"]
    versions=[e for e in rec.events if e["kind"]=="release" and e["version"]==version]
    if candidate is not None:versions.append(candidate)
    if len(versions)!=1 or version not in approved:raise ValueError("ambiguous or missing release")
    v=versions[0]
    if (v["scope"]!=SCOPE or approved[version]!=digest(v["source"]) or
            v["digest"]!=approved[version] or v["initial"]!=[[],None] or
            v["deterministic"] is not True or v["observations"]!=["public","response"]
            or v["internal"]!=["saved"]):
        raise ValueError("unrecognized release, environment or observations")
    return v

def validate_trace(rec,e):
    """Recompute a registered release's raw observations and their interpretation."""
    from revision.queue_trace import execute, trace_results, _same
    check_bindings(rec)
    v=check_release(rec,e["version"])
    inputs=e.get("inputs")
    if not (e["kind"]=="trace" and e.get("replay")=="matched" and e.get("scope")==SCOPE and
            v["seq"]<e["seq"] and e.get("source")==v["digest"] and
            _same(e.get("initial"),v["initial"]) and isinstance(inputs,list) and
            all((type(a) is int and a>0) or a in ("P","U") for a in inputs)):
        raise ValueError("trace does not match the reviewed release or domain")
    expected=execute(fn(v["source"]),inputs)
    results=trace_results(expected)
    if not (_same(e.get("events"),expected) and _same(e.get("results"),results) and
            _same(e.get("claim_revisions"),{k:rec.claims[k]["seq"] for k in results})):
        raise ValueError("raw observations, replay, or claim revisions disagree")

def declare(rec):
    for k,text in QUOTES.items():
        rec.claim(k,text,"stated","required","request",reason="verbatim")
    for k,(text,origin,role,quantifier,parent) in CLAIMS.items():
        if origin=="interpreted":
            author,reason,visible="reconciler","Appendix F formal reading of the request",["request"]
            if k=="ends":
                reason="explicit interpretation of normal operations at the boundaries, not stated verbatim"
        elif k=="retention":
            author,reason,visible="maintainer","provisional default from the insertion branch",["S0"]
        elif k=="delayed":
            author,reason,visible="reconciler","stronger interpretation still requires a choice",["request"]
        elif k in {"restore","keep_items","refusal"}:
            author,reason,visible="curated example","candidate supplied by sections 6.1 and 7.2",["proposal"]
        else:
            author,reason,visible="checker","check a projection of the recorded example",[]
        rec.claim(k,text,origin,role,author,parents=[parent] if parent else [],
                  scope=SCOPE,quantifier=quantifier,reason=reason,visible=visible)

def check_bindings(rec):
    if contract()!=json.loads((HERE/"gate_contracts.json").read_text())["contract"]:
        raise ValueError("unreviewed translation")
    if rec.request!=REQUEST:raise ValueError("unexpected request revision")
    for key,text in QUOTES.items():
        c=rec.claims.get(key,{})
        if (key in rec._retired or (c.get("text"),c.get("origin"),c.get("role"),
                   c.get("author"),c.get("parents"))!=(text,"stated","required","request",[])):
            raise ValueError(f"unrecognized request clause {key}")
    for key,(text,origin,role,q,parent) in CLAIMS.items():
        c=rec.claims.get(key,{})
        if (key in rec._retired or
                tuple(c.get(x) for x in ("text","origin","role","quantifier","scope","parents"))
                !=(text,origin,role,q,SCOPE,[parent] if parent else [])):
            raise ValueError(f"unrecognized claim revision {key}")

def initialize(rec,observation,root):
    """The fixed starting contract is separate from candidate extensions."""
    check_bindings(rec)
    e=rec.events[observation]
    validate_trace(rec,e)
    if not (e["version"]=="S0" and e["inputs"]==[1,"P",2] and
            e["results"].get("retention") is True):
        raise ValueError("no compatible observation for provisional retention")
    proof=certify(undo_root=root)
    key="QueueScope.keepActive"
    definitions=rec._append("definitions",**proof)
    ref=rec.emit("initial_model",scope=SCOPE,model="keep",theorem=key,checked=True,bundle=definitions,
                 statement=proof["statements"][key],axioms=proof["dependencies"][key],
                 definitions=proof["digest"],toolchain=proof["toolchain"],
                 family=MODELS,coverage="QueueGate.extended_covered",ordering="QueueGate.extended_named",
                 scope_note="Lean natural items include the required positive items. A model witnesses feasibility only.",
                 default=dict(key="retention",observation=observation,reversible=True,source="assumed"))
    if not rec.initialize(ACTIVE,model_rows(),
                          "Appendix F clauses with provisional insertion retention",evidence=[ref]):
        raise ValueError("inconsistent starting contract")

def _trajectory(step,immediate):
    q,h,bit=(),None,False
    history=[]
    for a in WITNESS:
        if immediate and a=="U" and not bit:
            reply="fail"
        else:
            q,h,reply=step(q,h,a)
            bit=immediate and a=="P" and type(reply) is int
        history.append((list(q),h,bit,reply))
    return history

def _lean_path(history):
    states=[]
    for q,h,flag,reply in history:
        if not all(type(x) is int and x>0 for x in q+([] if h is None else [h])):
            raise ValueError("unexpected queue data")
        saved="none" if h is None else f"some {h}"
        response=f".item {reply}" if type(reply) is int else {"ok":".ok","fail":".fail"}[reply]
        states.append(f"((({q}, {saved}), {str(flag).lower()}), {response})")
    return "["+", ".join(states)+"]"

def exercise(rec,src,root):
    """Record predictions before executing the controlled policy comparison.

    The third implementation has an independent eligibility bit. Its simulated
    path here is only the five-action experiment, not a proof of correspondence.
    """
    check_bindings(rec)
    if check_release(rec,"S1")["source"]!=src:
        raise ValueError("unexpected repaired source")
    snapshot=rec.snapshot("S1")
    if snapshot["Qi"]!=["¬overflow" if k=="overflow" else k for k in ACTIVE]:
        raise ValueError("changed active contract")
    baseline=next(e for e in reversed(rec.events) if e["kind"]=="adoption")
    if baseline["model_values"]!={m:{k:r[k] for k in ACTIVE} for m,r in model_rows().items()}:
        raise ValueError("changed model family")
    original,test=json.dumps(BUG),json.dumps(WITNESS)
    expected={"keep":"restore","forget":"refuse","immediateOnly":"refuse"}
    forecast=rec.emit("prediction",proposal="delayed",scope=SCOPE,original=original,
                      test=test,expected=expected,source="Appendix F, plus the eligibility variant")
    forget=src.replace("q+(a,),h","q+(a,),None")
    if forget==src:raise ValueError("unexpected insertion implementation")
    programs={"keep":src,"forget":forget,"immediateOnly":src}
    traces={k:_trajectory(fn(code),k=="immediateOnly") for k,code in programs.items()}
    for k,code in programs.items():
        if traces[k]!=_trajectory(fn(code),k=="immediateOnly"):raise ValueError("disputed projection")
    observed={}
    for k,t in traces.items():
        q,_,_,response=t[-1]
        observed[k]="restore" if (q,response)==([1,2,3],"ok") else (
            "refuse" if (q,response)==([2,3],"fail") else "unexpected")
    outcomes=dict(proposal="delayed",scope=SCOPE,original=original,test=test,replay="matched",observed=observed)
    event=rec.emit("prediction_result",prediction=forecast,matched=observed==expected,
                   paths=traces,**outcomes)
    # The Lean certificate checks the full trace of all three policies from reset.
    expressions={"keep":"(QueueScope.lift false)","forget":"(QueueScope.lift true)",
                 "immediateOnly":"QueueScope.immediateOnly"}
    extra=[(f"path_{k}",f"QueueScope.examplePath {expressions[k]} = {_lean_path(t)}","rfl")
           for k,t in traces.items()]
    rows=model_rows()
    # These are finite judgments about the Lean models, not estimates from the trace.
    # Row truth and coverage are checked against QueueGate.*_covered below.
    normalized={k:dict(row,overflow=not row["overflow"]) for k,row in rows.items()}
    result={}
    for table,base,names,alternative,coverage in [
        ("initial",BASE,("keep","forget"),"forget","initial_covered"),
        ("retainedPair",ACTIVE,("keep","forget"),"forget","retained_covered"),
        ("extended",ACTIVE,tuple(rows),"immediateOnly","extended_covered")]:
        plan=Separation("delayed",SCOPE,"keep",alternative,original,test,"restore","refuse")
        premise=Reason("delayed",SCOPE,"declared assumption",(alternative,),
                       "Prefer preserving successful delayed restoration where space permits.")
        subset={k:normalized[k] for k in names}
        decisions={}
        for scenario,why,forecast_plan in [
            ("as_requested",None,plan),
            ("with_explicit_priority",premise,plan),
            ("without_further_test",premise,None)]:
            check=gate(subset,base,"delayed",why,forecast_plan,scope=SCOPE,outcomes=outcomes)
            declaration=f"gate_{table}_{scenario}"
            extra.append(decision_certificate(declaration,check,table))
            decisions[scenario]=dict(**check,certificate=declaration)
        result[table]=dict(base=list(base),model_order=list(names),proof="QueueGate."+coverage,
                           decisions=decisions)
    proof=certify(extra,root)
    definitions=rec._append("definitions",**proof)
    rec.emit("gate_study",scope=SCOPE,claim="delayed",claim_revision=rec.claims["delayed"]["seq"],
             active_specification=baseline["seq"],bundle=definitions,
             test_result=event,forecast=forecast,assessments=result,
             definitions=proof["digest"],toolchain=proof["toolchain"],
             certificates={n:dict(statement=proof["statements"][n],axioms=proof["dependencies"][n])
                           for n in [e[0] for e in extra]+[r["proof"] for r in result.values()]},
             decision=result["extended"]["decisions"]["as_requested"]["decision"],
             adopted=False,scope_note="Explicit priorities are counterfactual inputs only.")
    return result
