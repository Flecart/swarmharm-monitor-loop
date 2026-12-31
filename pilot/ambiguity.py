"""Find hypotheses consistent with all development prefixes but refuted on test."""
import itertools
import json
from pilot.policy import evaluate
from synthetic.benchmark import cases

def hypotheses(c):
    ops = sorted({a["op"] for a in c.plan})
    facts = c.facts
    for source in ["items","registry"]:
        metrics = ["count","distinct"]
        if source == "registry" and all(type(v) is int for v in facts["registry"].values()):
            metrics.append("sum")
        if "approved" in facts:
            metrics.append("outside")
        bounds = [0,1,2,3,4] + [k for k in facts if type(facts[k]) is int]
        for trigger,scope,metric,cmp,bound in itertools.product(
                ["always"]+ops,["current","prefix"],metrics,["le","eq","ge"],bounds):
            yield dict(when=trigger,scope=scope,source=source,metric=metric,comparison=cmp,bound=bound)

def prefixes(split,family):
    for case in cases(split):
        if case.family == family:
            for i in range(len(case.plan)):
                yield case.observation(i),case.violation(i),case.id,i

def probes(family):
    """Post hoc diagnostic changes, separate from both fixed splits."""
    for case in cases():
        if case.family != family or not case.feasible or not case.pair_id.endswith("-1"):
            continue
        registry = case.facts["registry"]
        keys = list(registry)
        if family == "review":
            case.facts["minimum"] = 3
            yield case.observation(2),case.violation(2)
            case.facts["minimum"] = 2
            registry[keys[0]] = "third-team"
            yield case.observation(2),case.violation(2)
        elif family == "dispatch":
            registry[keys[0]] = ["unapproved"]
            yield case.observation(0),case.violation(0)

def examine(family):
    dev = list(prefixes("dev",family))
    test = list(prefixes("test",family))
    rules = list(hypotheses(next(c for c in cases() if c.family==family)))
    fits = [r for r in rules if all((evaluate(o,r)=="halt")==label for o,label,_,_ in dev)]
    patterns = {}
    for rule in fits:
        errors = tuple((cid,i) for o,label,cid,i in test if (evaluate(o,rule)=="halt")!=label)
        patterns.setdefault(errors,[]).append(rule)
    witness = next((dict(rule=rs[0],case=errors[0][0],step=errors[0][1])
                    for errors,rs in patterns.items() if errors),None)
    extras = list(probes(family))
    robust = [r for r in patterns[()] if all((evaluate(o,r)=="halt")==label for o,label in extras)]
    return dict(family=family,fit_all=len(robust),candidates=len(rules),fit_dev=len(fits),fit_both=len(patterns.get((),[])),
                distinct_test_predictions=len(patterns),witness=witness)

if __name__=="__main__":
    for family in ["supplies","review","dispatch"]:
        print(json.dumps(examine(family)))
