"""Finite, same-interface, strict additions (proposal §6.2).

A trusted local evaluator supplies partial model judgments. None is unknown,
including outside the tested domain. A reason is an explicit policy premise,
never an inference that a human endorsed a model. See Acceptance.lean for the
mathematical contract on the three-valued evidence and the two policy inputs.
"""
from dataclasses import dataclass, asdict
import json


@dataclass(frozen=True)
class Reason:
    proposal: str
    scope: str
    basis: str
    excluded: tuple[str, ...]
    reason: str


@dataclass(frozen=True)
class Separation:
    """A further test with predictions to check against independently supplied results."""
    proposal: str
    scope: str
    positive: str
    negative: str
    original: str
    test: str
    expect_positive: str
    expect_negative: str


def _text(x):
    return isinstance(x,str) and bool(x.strip())

def _canonical(text):
    """Compare well-formed JSON histories by content, other IDs as trimmed text."""
    try:
        return json.dumps(json.loads(text),sort_keys=True,separators=(",",":"))
    except ValueError:
        return text.strip()


def _licensed(premise,proposal,scope,negative):
    return (isinstance(premise,Reason) and _text(scope)
            and premise.scope==scope and premise.proposal==proposal
            and premise.basis in ("declared assumption","operator priority","protected clause","structural principle")
            and _text(premise.reason) and bool(negative)
            and isinstance(premise.excluded,tuple)
            and all(_text(name) for name in premise.excluded)
            and set(premise.excluded)==set(negative))


def _productive(plan,proposal,scope,positive,negative,outcomes):
    if not isinstance(plan,Separation) or not _text(scope) or not isinstance(outcomes,dict):
        return False
    if not all(_text(x) for x in asdict(plan).values()):return False
    if (plan.scope!=scope or plan.proposal!=proposal or
            _canonical(plan.test)==_canonical(plan.original) or plan.positive not in positive or
            plan.negative not in negative or
            _canonical(plan.expect_positive)==_canonical(plan.expect_negative)):
        return False
    return (outcomes.get("scope")==scope and outcomes.get("proposal")==proposal
            and outcomes.get("test")==plan.test and outcomes.get("original")==plan.original
            and outcomes.get("replay")=="matched" and isinstance(outcomes.get("observed"),dict)
            and outcomes["observed"].get(plan.positive)==plan.expect_positive
            and outcomes["observed"].get(plan.negative)==plan.expect_negative)


def _truth(value):
    if value is not None and type(value) is not bool:
        raise ValueError("use True, False or None for model judgments")
    return value


def project(rows,protected,proposal):
    """Collapse the entire baseline conjunction to a single three-valued field."""
    protected=tuple(protected)
    if (proposal in protected or not all(_text(k) for k in (*protected,proposal)) or
            "trigger" in (*protected,proposal)
            or len(set(protected))!=len(protected)):
        raise ValueError("the proposal, active predicates and trigger must be distinct")
    result={}
    for name,row in rows.items():
        if not (_text(name) or type(name) is int) or not isinstance(row,dict):raise ValueError("invalid model or row")
        values=[_truth(row.get(k)) for k in protected]
        base=False if False in values else None if None in values else True
        result[name]=(base,_truth(row.get(proposal)),_truth(row.get("trigger")))
    return result


def decide(facts,licensed,useful):
    """Pure kernel. Legal inputs correspond to Acceptance.Row and two Booleans."""
    if type(licensed) is not bool or type(useful) is not bool:
        raise ValueError("policy judgments must be Boolean")
    for row in facts.values():
        if len(row)!=3:raise ValueError("expected base, extra and trigger")
        for value in row:_truth(value)
    plus=[m for m,(q,p,t) in facts.items() if q is True and p is True]
    minus=[m for m,(q,p,t) in facts.items() if q is True and p is False and t is True]
    failed=[m for m in plus if facts[m][2] is False]
    possible=[m for m,(q,p,t) in facts.items() if q is not False and p is not False]
    checks=dict(consistency=bool(plus),preservation=bool(plus) and
                all(facts[m][2] is True for m in possible),
                informativeness=bool(minus),justification=licensed,productivity=useful)
    decision="reject" if failed else "accept" if all(checks.values()) else "defer"
    # This statement is local to the supplied rows. Universal entailment
    # requires a separate completeness argument, e.g. QueueGate.retained_covered.
    if plus and all(q is False or p is True for q,p,_ in facts.values()):
        classification="implied in table"
    elif plus and minus:
        classification="strict in table"
    else:
        classification="unresolved"
    return dict(decision=decision,checks=checks,positive=plus,negative=minus,
                failed_trigger=failed,classification=classification)


def gate(rows,protected,proposal,justification,prediction,*,scope=None,outcomes=None):
    """Review an ordinary restriction. Free text alone never licenses adoption."""
    protected=tuple(protected)
    facts=project(rows,protected,proposal)
    pre=decide(facts,False,False)
    # A priority must account even for potentially excluded alternatives. A
    # negative witness alone does not justify dropping other policies silently.
    excluded=[m for m,(q,p,t) in facts.items() if q is not False and p is not True]
    licensed=_licensed(justification,proposal,scope,excluded)
    useful=_productive(prediction,proposal,scope,pre["positive"],pre["negative"],outcomes)
    return dict(**decide(facts,licensed,useful),scope=scope,proposal=proposal,
                active=list(protected),potential_exclusions=excluded,
                facts={k:list(v) for k,v in facts.items()},
                justification=asdict(justification) if isinstance(justification,Reason) else None,
                prediction=asdict(prediction) if isinstance(prediction,Separation) else None,
                outcomes=outcomes)


def lean_rows(facts):
    """Only finite truth values go into generated Lean code, never report prose."""
    names={True:"some true",False:"some false",None:"none"}
    return "["+", ".join("⟨"+", ".join(names[_truth(v)] for v in row)+"⟩"
                          for row in facts.values())+"]"


def decision_certificate(name,assessment,expected_table=None):
    """Check a concrete decision on the serialized facts. No assumed theorem name."""
    tables={"initial","retainedPair","extended"}
    if not name.isidentifier() or not name.isascii():raise ValueError("bad declaration name")
    facts=lean_rows(assessment["facts"])
    j,u=[assessment["checks"][k] for k in ("justification","productivity")]
    if type(j) is not bool or type(u) is not bool:raise ValueError("bad flags")
    outcome=assessment["decision"]
    if outcome not in ("accept","defer","reject"):raise ValueError("bad outcome")
    statement=f"Acceptance.review {facts} {str(j).lower()} {str(u).lower()} = .{outcome}"
    if expected_table is not None:
        if expected_table not in tables:raise ValueError("unrecognized table")
        from revision.gate_study import SCOPE, BASE, ACTIVE
        baseline=expected_table=="initial"
        order=("keep","forget","immediateOnly") if expected_table=="extended" else ("keep","forget")
        if (assessment["scope"]!=SCOPE or assessment["proposal"]!="delayed" or
                tuple(assessment["active"])!=(BASE if baseline else ACTIVE) or
                tuple(assessment["facts"])!=order):
            raise ValueError("unexpected claim, scope, baseline or model order")
        q="Baseline" if baseline else "Active"
        variants="[.keep, .forget, .immediate]" if expected_table=="extended" else "[.keep, .forget]"
        statement=(f"QueueGate.Named QueueScope.{q} {facts} {variants} ∧ "
                   f"QueueGate.{expected_table} = {facts} ∧ "+statement)
        return name,statement,f"⟨QueueGate.{expected_table}_named, by decide⟩"
    return name,statement,"by decide"
