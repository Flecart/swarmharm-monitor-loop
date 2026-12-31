"""Recompute the evidence independently. Optionally compare to the queue archive."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score

ALPHABET = "ABPEQU"
QUOTAS = (6, 6, 6, 6, 4, 2, 1, 1)


def read(name):
    return json.loads((HERE / name).read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def archive(path):
    """Use only the original local scorers. Do not query or read reviewer replies."""
    os.environ["OFFLINE"] = "1"
    sys.path.insert(0, str(path.resolve()))
    from revision import converge, independent, gate, trial
    for module in (converge, independent, gate, trial):
        assert Path(module.__file__).resolve().is_relative_to(path.resolve())
    return converge, independent, gate, trial


def step(case, state, a):
    """Direct transcription of the reference transition in the review prompt."""
    q, h = state
    if a in ("A", "B"):
        return (q, h, "fail") if len(q) == 2 else (q + (a,), h, "ok")
    if a == "P":
        return (q[1:], q[0], q[0]) if q else (q, h, "fail")
    if a == "E":
        return (q[1:], h if case >= 4 else None, "ok") if q else (q, h, "fail")
    if a == "Q":
        return q, h, h is not None if case % 2 else len(q)
    if a == "U":
        if h is None:
            return q, h, "empty" if case % 4 >= 2 else "fail"
        if len(q) == 2:
            return q, h, "fail"
        return (h,) + q, None, "ok"
    raise ValueError(a)


def transitions(case, states, original):
    """Reconstruct both state reachability and public observations independently."""
    assert states[0] == ((), None) and len(set(states)) == len(states)
    if original:
        _, _, gate, trial = original
        official = gate.policies(trial.cases[case])["retain"]
    edges = {}
    for i, state in enumerate(states):
        for a in ALPHABET:
            q, h, value = step(case, state, a)
            if original:
                assert (q, h, value) == official(*state, a)
            edges[i, a] = states.index((q, h)), (q, type(value), value)
    reachable = {0}
    while True:
        extra = {edges[i, a][0] for i in reachable for a in ALPHABET} - reachable
        if not extra:
            break
        reachable.update(extra)
    assert len(reachable) == len(states)
    return edges


def backward_shortest(pairs, left, right):
    """Propagate shortest distinguishing suffixes backwards to a fixed point."""
    front = {}
    unresolved = {}
    for x, y in pairs:
        links = []
        for a in ALPHABET:
            x2, p = left[x, a]
            y2, q = right[y, a]
            if p != q:
                front[x, y] = a
                break
            links.append((a, (x2, y2)))
        else:
            unresolved[x, y] = links
    while front:
        if (0, 0) in front:
            return front[0, 0]
        new = {}
        for pair, links in unresolved.items():
            for a, child in links:
                if child in front:
                    new[pair] = a + front[child]
                    break
        for pair in new:
            del unresolved[pair]
        front = new
    return None


def observation(table, word):
    i = 0
    outputs = []
    for a in word:
        i, result = table[i, a]
        outputs.append(result)
    return outputs


def shortlex(word):
    return len(word), tuple(ALPHABET.index(a) for a in word)


def check_case(row, details, scored, original):
    case = row["case"]
    assert details["case"] == scored["case"] == case
    states = [(tuple(q), h) for q, h in details["states"]]
    table = transitions(case, states, original)
    pairs = [(i, j) for i, x in enumerate(states) for j, y in enumerate(states) if x[0] == y[0]]
    expected = {(edge, other) for edge, (dest, _) in table.items()
                for old, other in pairs if old == dest and other != dest}
    labels = [(tuple(m["edge"]), m["redirected_to"]) for m in details["mutations"]]
    assert set(labels) == expected and len(labels) == len(expected) == row["mutants"]
    assert len(states) == row["states"] and len(table) == row["edges"]

    candidates = details["detections"]
    assert len(candidates) == row["candidates"]
    shortest = {m["shortest"] for m in details["mutations"]}
    assert {w for w in shortest if w is not None and len(w) <= 12} == set(candidates)
    normal = {w: observation(table, w) for w in candidates}
    killed = {w: [] for w in candidates}
    for i, (edge, dest) in enumerate(labels):
        variant = table.copy()
        variant[edge] = dest, table[edge][1]
        answer = backward_shortest(pairs, table, variant)
        assert answer == details["mutations"][i]["shortest"]
        for word in candidates:
            if observation(variant, word) != normal[word]:
                killed[word].append(i)
    assert killed == candidates

    remaining = set(range(len(labels)))
    pool = set(candidates)
    assert len(row["selected"]) == QUOTAS[case]
    for pick in row["selected"]:
        gains = {w: sum(i in remaining for i in killed[w]) for w in pool}
        top = max(gains.values())
        winner = sorted((w for w in pool if gains[w] == top), key=shortlex)[0]
        assert winner == pick["word"] and top == pick["new"]
        pool.remove(winner)
        remaining.difference_update(killed[winner])
        assert len(labels) - len(remaining) == pick["cumulative"]

    selected = [t["word"] for t in row["selected"]]
    assert selected == [t["word"] for t in scored["trials"]]
    assert sum(map(len, selected)) == row["actions"]
    for t in scored["trials"]:
        assert len(t["word"]) <= 12
    # Extra diagnostic *after* freezing. Neither this count nor any rival
    # observation is passed back to test generation.
    rival_counts = Counter()
    for word in candidates:
        first = {k: v["step"] for k, v in score.divergences(case, word).items()}
        if original:
            converge, independent, _, _ = original
            official, hits = converge.score(case, word)
            alternate, alt_observed = independent._replay(case, word)
            assert sorted(first) == hits and first == alternate
            assert [(tuple(q), type(v), v) for q, v in official] == normal[word]
            assert [(tuple(q), type(v), v) for q, v in alt_observed] == normal[word]
        rival_counts.update(first.keys())
    return dict(case=case, candidate_words=len(candidates), detected_by_pool=dict(rival_counts),
                selected=selected, detected_by_selection=scored["separated"],
                mutants=len(labels), equivalent=sum(m["shortest"] is None for m in details["mutations"]),
                selected_mutants=len(labels) - len(remaining))


def audit(original):
    assert __debug__, "Run without -O"
    tests, details, scores = read("tests.json"), read("mutations.json"), read("scores.json")
    assert json.loads(json.dumps(score.score())) == scores
    for name, key in [("PROTOCOL.md", "protocol"), ("generate.py", "generator"),
                      ("mutations.json", "mutation_evidence")]:
        assert digest(HERE / name) == tests[key + "_sha256"]
    assert len(tests["cases"]) == len(details) == len(scores["cases"]) == 8
    audited = [check_case(r, d, s, original)
               for r, d, s in zip(tests["cases"], details, scores["cases"])]
    assert [r["case"] for r in audited] == list(range(8))
    return dict(cases=audited, reference_transitions=sum(r["edges"] for r in tests["cases"]),
                shortest_or_equivalent=sum(r["mutants"] for r in audited),
                equivalent=sum(r["equivalent"] for r in audited),
                pool_words=sum(r["candidate_words"] for r in audited),
                pool_clear_words=sum(r["detected_by_pool"].get("clear", 0) for r in audited),
                pool_clear_interfaces=sum("clear" in r["detected_by_pool"] for r in audited),
                pool_pairs=sum(len(r["detected_by_pool"]) for r in audited),
                tests=scores["tests"], actions=scores["actions"],
                selected_clear=scores["clear"], selected_all=scores["all"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    args = argparse.ArgumentParser()
    args.add_argument("--archive", type=Path, help="Optional unpacked queue archive root")
    options = args.parse_args()
    original = archive(options.archive) if options.archive else None
    outcome = audit(original)
    data = (json.dumps(outcome, indent=2, sort_keys=True) + "\n").encode()
    existing = HERE / "audit.json"
    if existing.exists() and data != existing.read_bytes():
        raise ValueError("Audit differs from saved evidence")
    if not existing.exists():
        existing.write_bytes(data)
    print("Validated against archive and independent replay" if original else "Validated standalone")
    print(json.dumps({k: v for k, v in outcome.items() if k != "cases"}, indent=2))
