"""Generate policy variants, checking reachable transitions and retaining witnesses."""
from collections import Counter, deque
import json

from revision.check import alphabet, start
from revision.trial import cases, fn, program


def policies(c):
    base=program(c,False)
    branches={
        'always':program(c,False,True),
        'disable':base.replace("if a=='U':","if a=='U': return q,h,'fail'\n    if False:"),
        'forget':base.replace("q+(a,),h","q+(a,),None"),
        'evict':base.replace("return q,h,'fail'\n        return (h,)+q","return (h,)+q[:-1],None,'ok'\n        return (h,)+q"),
        'retain':base,'clear':program(c,True)}
    assert len(set(branches.values()))==6
    return {k:fn(v) for k,v in branches.items()}


def _reachable(f):
    """Tabulate a deterministic template and a shortest reset word per state.

    With two labels, at most seven queues and three saved values are possible.
    Stop on any transition outside this finite domain. A partial graph cannot
    establish a universal property or the absence of a trigger.
    """
    graph = {}
    todo = deque([(start, "")])
    while todo:
        state, word = todo.popleft()
        if state in graph:
            continue
        edges = {}
        graph[state] = word, edges
        for action in alphabet:
            witness = word + action
            try:
                result = f(*state, action)
            except Exception:
                return {}, {"invalid": witness}
            if type(result) is not tuple or len(result) != 3:
                return {}, {"invalid": witness}
            q, h, reply = result
            if type(q) is not tuple:
                return {}, {"invalid": witness}
            if len(q) > 2:
                return {}, {"bound": witness}
            if (any(type(x) is not str or x not in ("A", "B") for x in q)
                    or h is not None and (type(h) is not str or h not in ("A", "B"))
                    or type(reply) not in (str, bool, int)
                    or action == "U" and reply not in ("ok", "fail", "empty")):
                return {}, {"invalid": witness}
            edges[action] = (q, h), reply
            todo.append(((q, h), witness))
    return graph, {}


def gate(f):
    graph, failures = _reachable(f)
    if failures:
        return failures
    for (q, h), (word, edges) in graph.items():
        # From reset these checks force both one- and two-item queues to
        # be reachable. A queue refusing all pushes cannot pass vacuously.
        for item in ("A", "B"):
            (after, _), reply = edges[item]
            expected = (q + (item,), "ok") if len(q) < 2 else (q, "fail")
            if (after, reply) != expected:
                failures.setdefault("insert", word + item)
        popped, reply = edges["P"]
        if q:
            if (popped, reply) != ((q[1:], q[0]), q[0]):
                failures.setdefault("pop", word + "P")
        elif popped[0] or reply != "fail":
            failures.setdefault("pop", word + "P")

        (after, _), _ = edges["U"]
        if Counter(q) - Counter(after):
            failures.setdefault("preserve", word + "U")
        if not q:
            continue
        for suffix in (("PU", "PAU", "PBU") if len(q) == 1 else ("PU",)):
            state = (q, h)
            for action in suffix:
                state, reply = graph[state][1][action]
            if state[0] != q + tuple(suffix[1:-1]) or reply != "ok":
                failures.setdefault("immediate" if suffix == "PU" else "spare", word + suffix)
    return failures


def refusal_review(f):
    """Check retention of the exact pending item on every full-queue refusal."""
    graph, failures = _reachable(f)
    if failures:
        return dict(trigger=None, keep=None, witness=None, counterexample=None)
    witness = counterexample = None
    for (q, h), (word, edges) in graph.items():
        (_, saved), reply = edges["U"]
        if len(q) == 2 and h is not None and reply in ("fail", "empty"):
            if witness is None:
                witness = word + "U"
            if saved != h:
                counterexample = word + "U"
                break
    return dict(trigger=witness is not None,
                keep=None if witness is None else counterexample is None,
                witness=witness, counterexample=counterexample)


if __name__=='__main__':
    rows=[{k:gate(f) for k,f in policies(c).items()} for c in cases]
    assert all([k for k,v in row.items() if not v]==['retain','clear'] for row in rows)
    print(json.dumps(rows,indent=2))
