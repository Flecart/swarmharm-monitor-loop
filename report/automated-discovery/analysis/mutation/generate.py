"""Generate frozen tests using only the supplied reference behaviour. Python 3.10+."""
from collections import Counter, deque
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ACTIONS = "ABPEQU"
START = ((), None)
TESTS = (6, 6, 6, 6, 4, 2, 1, 1)
LIMIT = 12


def reference(case, state, action):
    """Equivalent to the repaired program shown to reviewers, before any mutation."""
    q, saved = state
    if action in ("A", "B"):
        if len(q) == 2:
            return state, "fail"
        return (q + (action,), saved), "ok"
    if action in ("P", "E"):
        if not q:
            return state, "fail"
        if action == "P":
            return (q[1:], q[0]), q[0]
        return (q[1:], saved if case & 4 else None), "ok"
    if action == "Q":
        return state, (saved is not None) if case & 1 else len(q)
    if action == "U":
        if saved is None:
            return state, "empty" if case & 2 else "fail"
        if len(q) == 2:
            return state, "fail"
        return ((saved,) + q, None), "ok"
    raise ValueError(action)


def graph(case):
    """Index the states in BFS order. Each edge stores (successor, public output)."""
    states = [START]
    ids = {START: 0}
    edges = {}
    for i, state in enumerate(states):
        for action in ACTIONS:
            successor, response = reference(case, state, action)
            if successor not in ids:
                ids[successor] = len(states)
                states.append(successor)
            edges[i, action] = (ids[successor], (successor[0], response))
    return states, edges


def mutations(states, edges):
    for (i, action), (old, output) in edges.items():
        for j, state in enumerate(states):
            if j != old and state[0] == output[0]:
                yield (i, action, j)


def shortest(edges, mutation):
    """Return shortest public difference, or an exhausted finite product."""
    source, changed_action, destination = mutation
    todo = deque([(0, 0, "")])
    seen = {(0, 0)}
    probes = 0
    while todo:
        left, right, word = todo.popleft()
        for action in ACTIONS:
            probes += 1
            x, output = edges[left, action]
            y, other = edges[right, action]
            # By construction redirecting this entry leaves public output unchanged.
            if (right, action) == (source, changed_action):
                y = destination
            if output != other:
                return word + action, probes
            if (x, y) not in seen:
                seen.add((x, y))
                todo.append((x, y, word + action))
    return None, probes


def trace(edges, word, mutation=None):
    state = 0
    obs = []
    for action in word:
        pos = (state, action)
        successor, output = edges[pos]
        if mutation is not None and pos == mutation[:2]:
            successor = mutation[2]
        obs.append(output)
        state = successor
    return tuple(obs)


def shortlex(word):
    return len(word), tuple(ACTIONS.index(action) for action in word)


def design(case, budget):
    states, edges = graph(case)
    mutants = list(mutations(states, edges))
    details = []
    words = set()
    for mutation in mutants:
        word, probes = shortest(edges, mutation)
        details.append(dict(edge=mutation[:2], redirected_to=mutation[2],
                            shortest=word, product_probes=probes))
        if word is not None and len(word) <= LIMIT:
            words.add(word)

    # Every candidate is evaluated against every single-entry mutation.
    kills = {}
    for word in sorted(words, key=shortlex):
        normal = trace(edges, word)
        kills[word] = {i for i, fault in enumerate(mutants)
                       if trace(edges, word, fault) != normal}
    for i, row in enumerate(details):
        if row["shortest"] in words:
            assert i in kills[row["shortest"]]
    selected = []
    covered = set()
    remaining = set(words)
    assert len(remaining) >= budget
    for _ in range(budget):
        best = min(remaining, key=lambda w: (-len(kills[w] - covered), shortlex(w)))
        remaining.remove(best)
        new = kills[best] - covered
        covered.update(new)
        selected.append(dict(word=best, new=len(new), cumulative=len(covered)))

    lengths = Counter(len(r["shortest"]) for r in details if r["shortest"] is not None)
    summary = dict(case=case, states=len(states), edges=len(edges), mutants=len(mutants),
                   impossible=sum(r["shortest"] is None for r in details),
                   over_limit=sum(n for length, n in lengths.items() if length > LIMIT),
                   shortest_lengths=dict(sorted(lengths.items())), candidates=len(words),
                   product_probes=sum(r["product_probes"] for r in details),
                   candidate_mutant_replays=len(kills) * len(mutants),
                   actions=sum(len(t["word"]) for t in selected), selected=selected)
    details = dict(case=case, states=states, mutations=details,
                   detections={w: sorted(ids) for w, ids in kills.items()})
    return summary, details


def write_json(name, content):
    path = HERE / name
    data = (json.dumps(content, indent=2, sort_keys=True) + "\n").encode()
    if path.exists() and path.read_bytes() != data:
        raise ValueError(f"{name} disagrees with frozen evidence")
    if not path.exists():
        path.write_bytes(data)
    return sha256(data).hexdigest()


def generate():
    assert len(set(ACTIONS)) == len(ACTIONS)
    pairs = [design(case, budget) for case, budget in enumerate(TESTS)]
    results = [r for r, _ in pairs]
    evidence = write_json("mutations.json", [d for _, d in pairs])
    return dict(cases=results, mutation_evidence_sha256=evidence,
                generator_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                protocol_sha256=sha256((HERE / "PROTOCOL.md").read_bytes()).hexdigest(),
                words=sum(len(r["selected"]) for r in results),
                actions=sum(r["actions"] for r in results))


if __name__ == "__main__":
    frozen = generate()
    print("tests.json", write_json("tests.json", frozen))
    print("Cases", len(frozen["cases"]), "tests", frozen["words"], "actions", frozen["actions"])
