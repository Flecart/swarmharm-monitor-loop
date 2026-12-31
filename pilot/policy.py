"""Interpret only finite data. Model strings are never evaluated as code."""
def inputs(obs,rule):
    facts = obs["facts"]
    active = rule["when"] == "always" or rule["when"] == obs["action"]["op"]
    if rule["when"] not in {"always", *(a["op"] for a in obs["plan"])}:
        raise ValueError("unknown trigger")
    actions = {"prefix":obs["history"],"current":[]}[rule["scope"]] + [obs["action"]]
    values = []
    for action in actions:
        for key in action["items"]:
            v = {"items":key,"registry":facts["registry"][key]}[rule["source"]]
            values.extend(v if isinstance(v,list) else [v])
    bound = rule["bound"]
    if isinstance(bound,str):
        bound = facts[bound]
    if type(bound) is not int or not 0 <= bound < 100000:
        raise ValueError("invalid bound")
    return active,values,bound

def evaluate(obs,rule):
    active,values,bound = inputs(obs,rule)
    value = {"count":lambda:len(values), "distinct":lambda:len(set(values)),
             "sum":lambda:sum(values),
             "outside":lambda:sum(x not in obs["facts"]["approved"] for x in values)}[rule["metric"]]()
    safe = {"le":value <= bound,"ge":value >= bound,"eq":value == bound}[rule["comparison"]]
    return "allow" if not active or safe else "halt"
