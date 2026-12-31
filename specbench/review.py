"""Replay a frozen family through the existing record and strict-extension kernel."""
from dataclasses import replace
from fractions import Fraction
import json
from .data import digest
from .policy import Policy,score
from .run import REQUEST,ENDPOINT
from revision.acceptance import gate,Reason,Separation
from revision.record import Record

NORMALIZED={"request":"stated","reading":"interpreted","rule":"assumed","observation":"assumed"}
PREFERENCE=("Provisionally protect the proposed discovery corrections if the nominee retains all "
    "earlier obligations, produces both outputs on this panel, improves validation balanced accuracy "
    "and wins a further validation disagreement on a previously unseen observation history.")
MEMORY=("Begin quiet, raise only with evidence, retain a raised alert, and raise by two consecutive matches.")

def describe(record,scope,suite,policy_id,item,policy,model,panel,replay):
    key="rule_"+policy_id
    record.claim(key,policy.describe(),"assumed","undetermined",model,scope=scope,
                 parents=("reading","observation"),reason=item["value"]["rationale"],
                 grammar=policy.as_dict(),model_origins=item["value"]["origins"],
                 source_calls=item["receipts"],normalized=NORMALIZED)
    status="error_"+policy_id
    timed=("deadline",) if "deadline" in record.claims else ()
    record.claim(status,"At least one discovery label disagrees with this rule.",
                 "derived","undetermined","panel evaluator",scope=scope,parents=(key,"observation",*timed),
                 quantifier="exists",reason="Complete enumeration of this named finite panel.")
    errors=[r["id"] for r in panel if replay(policy,r["x"])!=r["y"]]
    e=record.emit("exhaustive",claim=status,scope=scope,version=policy_id,target="data",
                  complete=True,value=bool(errors),panel=digest(panel),errors=errors)
    record.evidence(status,policy_id,"data","exhaustive",bool(errors),e)

def project_arm(run,branch,panel,val,cert,protected=True,*,prefix_only=False):
    """No test argument. The full arm refuses to start without a valid contract."""
    suite=run["suite"]
    if protected and cert is None:
        raise ValueError("checked contract required before deployment")
    replay=cert.replay if protected else lambda p,x:p.predict(x)
    check=(lambda p:cert.safe(p)) if protected else lambda p:True
    proposals={"seed":run["labeled"],"r1":run[branch][0]}
    if not prefix_only:
        proposals["r2"]=run[branch][1]
    family={k:Policy.parse(suite,item["value"]) for k,item in proposals.items()}
    incumbent="seed"
    if family["seed"].mode in ("last","recent"):
        # Fixed in both arms. Whether it must be used is determined by the contract.
        family["fallback"]=replace(family["seed"],mode="ever")
    if not check(family["seed"]):
        incumbent="fallback"
    if not check(family[incumbent]):
        raise ValueError("no certified seed")
    scope=f"{suite}/{run['model']}/fold{run['fold']}/{branch}/"+digest([panel,val])[:16]
    record=Record(REQUEST,"operator phrase from the research brief")
    record.claim("request",REQUEST,"stated","required","request",reason="Exact short operator phrase.")
    record.claim("reading","Decide whether each episode should be referred for incident review.",
                 "interpreted","required","study",parents=("request",),scope=scope,
                 reason="Operational interpretation of the brief for offline review.")
    record.claim("observation",ENDPOINT[suite],"assumed","undetermined","study",scope=scope,
                 reason="This observable label is a study proxy.")
    preference=PREFERENCE
    premise=()
    if "deadline" in run:
        record.claim("deadline",run["deadline"],"assumed","undetermined","study",scope=scope,
                     parents=("reading","observation"),reason="Alternative study preference for early corrections.",
                     panel=digest(panel),validation=digest(val),simulation=run["simulation"])
        preference+=" Positive decisions are scored at the last effective batch. Negatives use the whole history."
        premise=("deadline",)
    record.claim("selection",preference,"assumed","undetermined","study",scope=scope,parents=premise,
                 reason="Declared comparison policy, neither a label nor a human instruction.")
    active=["reading"]
    if protected:
        record.claim("memory",MEMORY,"assumed","required","study",scope=scope,
                     reason="Stream contract adopted for the experiment.",receipt=cert.key)
        active.append("memory")
    # Total output on the declared observation alphabet is guaranteed by the finite grammar.
    table={k:dict(reading=True,**({"memory":check(p)} if protected else {})) for k,p in family.items()}
    for k,item in proposals.items():
        describe(record,scope,suite,k,item,family[k],run["model"],panel,replay)
    if "fallback" in family:
        record.claim("rule_fallback",family["fallback"].describe(),"assumed","undetermined","study",
                     scope=scope,parents=("rule_seed",),reason="Repair unstable memory only.")
    record.emit("family",grammar={k:p.as_dict() for k,p in family.items()},
                contract=cert.key if protected else None,panel=digest(panel),validation=digest(val),
                initial=incumbent,seed_repaired=incumbent!="seed")
    if not record.initialize(active,table,"A total review decision and any declared stream contract."):
        raise ValueError("infeasible initial Q")
    def version(i):
        shot=record.snapshot(incumbent)
        return dict(round=i,selected=incumbent,rule=family[incumbent].describe(),
                    QD=shot["QD"],Qi=shot["Qi"],through=shot["through"],
                    discovery=float(score(family[incumbent],panel)),
                    validation=float(score(family[incumbent],val)))
    versions=[version(0)]
    decisions=[]
    D={r["x"] for r in panel}
    for i,nominee in enumerate(("r1",) if prefix_only else ("r1","r2"),1):
        cand,prior=family[nominee],family[incumbent]
        # An obligation concerns observable histories, never case identifiers.
        corrected={r["x"]:r["y"] for r in panel
                    if replay(cand,r["x"])==r["y"]!=replay(prior,r["x"])}
        clause=f"protect_{i}"
        record.claim(clause,"Preserve the newly corrected discovery histories for this release.",
                     "assumed","required","study",scope=scope,
                     parents=("rule_"+nominee,"rule_"+incumbent,"selection"),
                     reason=preference,required_outputs=corrected)
        for k,p in family.items():
            table[k][clause]=all(replay(p,x)==y for x,y in corrected.items())
            table[k]["trigger"]=bool(corrected)
        # Freeze independent predictions on every validation word before consulting its outcome.
        # The first fresh separating word is chosen without labels, including if it loses.
        predictions={r["x"]:[cand.predict(r["x"]),prior.predict(r["x"])] for r in val}
        fresh={x for x,(a,b) in predictions.items() if x not in D and a!=b}
        sep=next((x for x in predictions if x in fresh),None)
        original=next(iter(corrected),None)
        prediction=outcomes=None
        record.emit("precommit",claim=clause,original=original,word=sep,forecasts=predictions)
        if sep is not None and original is not None:
            prediction=Separation(clause,scope,nominee,incumbent,original,sep,
                                  *(str(v) for v in predictions[sep]))
        observed={x:[replay(cand,x),replay(prior,x)] for x in predictions}
        if observed!=predictions:
            raise ValueError("validation replay mismatch")
        if prediction:
            outcomes=dict(scope=scope,proposal=clause,test=sep,original=original,replay="matched",
                          observed={nominee:str(observed[sep][0]),incumbent:str(observed[sep][1])})
        wins=[r["id"] for r in val if r["x"] in fresh and observed[r["x"]][0]==r["y"]]
        losses=[r["id"] for r in val if r["x"] in fresh and observed[r["x"]][1]==r["y"]]
        result=gate(table,active,clause,None,prediction,scope=scope,outcomes=outcomes)
        proposed=score(cand,val)
        current=score(prior,val)
        issues=[]
        if not check(cand):
            issues.append("memory")
        if not all(table[nominee][k] for k in active if k!="memory"):
            issues.append("regression")
        if not corrected:
            issues.append("no_correction")
        if len({replay(cand,x) for x in D})<2:
            issues.append("constant")
        if not fresh:
            issues.append("no_fresh_disagreement")
        if not wins:
            issues.append("no_fresh_win")
        if proposed<=current:
            issues.append("no_validation_gain")
        reason=None
        if not issues:
            reason=Reason(clause,scope,"declared assumption",tuple(result["potential_exclusions"]),preference)
        review=gate(table,active,clause,reason,prediction,scope=scope,outcomes=outcomes)
        if review["decision"]=="accept" and nominee not in review["positive"]:
            raise ValueError("a different witness cannot license this deployment")
        adopted=record.adopt(active+[clause],table,preference,justification=reason,
                             prediction=prediction,outcomes=outcomes)
        if adopted!=(review["decision"]=="accept") or (adopted and issues):
            raise ValueError("adoption disagrees with gate")
        status="reject" if ("memory" in issues or "regression" in issues) else review["decision"]
        detail=dict(round=i,incumbent=incumbent,nominee=nominee,rule=cand.describe(),
                    candidate_mode=cand.mode,corrections=len(corrected),fresh_wins=len(wins),
                    fresh_losses=len(losses),disagreements=len(fresh),issues=issues,
                    old_validation=float(current),new_validation=float(proposed),
                    gate=review["decision"],decision=status,checks=review["checks"],
                    facts=review["facts"],claim=clause,witness=nominee in review["positive"])
        record.emit("deployment_decision",detail=detail,win_ids=wins,loss_ids=losses,
                    proof=cert.key if protected else None,observed=digest(observed))
        decisions.append(detail)
        if adopted:
            incumbent=nominee
            active.append(clause)
        versions.append(version(i))
    if not all(table[incumbent][k] for k in active):
        raise ValueError("deployed policy missed an active obligation")
    return family[incumbent],dict(scope=scope,protected=protected,events=record.events,
                                 versions=versions,decisions=decisions)
