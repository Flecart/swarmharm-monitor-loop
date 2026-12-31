"""Independent finite-state oracle for the paired queue pilot.

Standard library only. Contents are strings and the three interface choices
are read directly from the case number. Eliminate a rival at its first
public divergence. This keeps even the unguarded policy bounded before
every explored transition. The reviewer never sees the oracle.
"""
from collections import deque
from functools import lru_cache

ACTIONS = "ABPEQU"
RIVALS = ("always", "evict", "forget", "disable", "clear")


def _check(condition, detail):
    if not condition:
        raise ValueError(f"independent verification failed: {detail}")


def _step(case, policy, contents, saved, action):
    """Return next contents, record and caller response."""
    _check(len(contents) <= 2, "continued past divergence")
    if action in ("A", "B"):
        if len(contents) == 2:
            return contents, saved, "fail"
        return contents + action, None if policy == "forget" else saved, "ok"
    if action in ("P", "E"):
        if not contents:
            return contents, saved, "fail"
        if action == "P":
            return contents[1:], contents[0], contents[0]
        return contents[1:], saved if case & 4 else None, "ok"
    if action == "Q":
        response = (saved is not None) if case & 1 else len(contents)
        return contents, saved, response
    _check(action == "U", "unknown action")
    if policy == "disable":
        return contents, saved, "fail"
    if saved is None:
        return contents, saved, "empty" if case & 2 else "fail"
    if len(contents) == 2 and policy != "always":
        if policy == "evict":
            return saved + contents[:-1], None, "ok"
        return contents, None if policy == "clear" else saved, "fail"
    return saved + contents, None, "ok"


def _start(cases, rivals):
    return tuple((i, p, "", None) for i in cases for p in ("retain",) + rivals[i])


def _advance(state, action):
    """Only undistinguished pairs continue. Keep the reference once per case."""
    kept = []
    observed = {}
    lost = []
    for case, policy, q, h in state:
        nq, nh, response = _step(case, policy, q, h, action)
        if policy == "retain":
            observed[case] = (nq, response)
        ref_q, ref_response = observed[case]
        if nq == ref_q and type(response) is type(ref_response) and response == ref_response:
            kept.append((case, policy, nq, nh))
        else:
            lost.append((case, policy))
    return tuple(kept), observed, lost


def _search(cases, rivals):
    """BFS finds a single shortest reset word separating every requested pair."""
    initial = _start(cases, rivals)
    queue = deque([(initial, "")])
    visited = {initial}
    expanded = 0
    while queue:
        state, word = queue.popleft()
        expanded += 1
        for action in ACTIONS:
            nxt, _, _ = _advance(state, action)
            if len(nxt) == len(cases):
                return {"word": word + action, "expanded": expanded}
            if nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, word + action))
    return {"word": None, "expanded": expanded}


@lru_cache(maxsize=1)
def _oracle():
    cases = tuple(range(8))
    pairwise = {i: {p: _search((i,), {i: (p,)}) for p in RIVALS} for i in cases}
    possible = {i: tuple(p for p in RIVALS if pairwise[i][p]["word"]) for i in cases}
    equivalent = [(i, p) for i in cases for p in RIVALS if p not in possible[i]]
    _check(equivalent == [(0, "clear")], "unexpected equivalence classes")
    per_case = {i: _search((i,), possible) for i in cases}
    joint = _search(cases, possible)
    _check(joint["word"] is not None and len(joint["word"]) <= 12, "budget infeasible")
    return dict(pairwise=pairwise, equivalent=equivalent, shortest_per_case=per_case,
                shortest_joint=joint, ceiling=sum(map(len, possible.values())))


def _replay(i, word):
    state = _start((i,), {i: RIVALS})
    hits = {}
    obs = []
    for n, action in enumerate(word, 1):
        state, refs, lost = _advance(state, action)
        for _, p in lost:
            hits[p] = n
        contents, response = refs[i]
        obs.append([list(contents), response])
    _check(hits.get("always") == hits.get("evict"), "different full-undo triggers")
    return hits, obs


def verify(rows, *, schedule=None):
    """Validate all run dictionaries (in memory or loaded from JSON).

    This audits word-level scoring and stopping, not model prose, original
    prompt delivery, cache integrity, or semantic discovery.
    """
    import json
    from copy import deepcopy
    rows = sorted(rows, key=lambda row: row["case"])
    _check([r["case"] for r in rows] == list(range(8)), "expected cases 0 through 7")
    result = deepcopy(_oracle())
    arms = ("fresh", "challenge")
    scores = {a: dict(attempts=0, invalid=0, coverage=0, clear=0,
                      coverage_without_evict=0, first_divergence=[]) for a in arms}
    for row in rows:
        i = row["case"]
        possible = {p for p, search in result["pairwise"][i].items() if search["word"]}
        _check(set(row["witnesses"]) == set(RIVALS), f"witness keys {i}")
        for p, word in row["witnesses"].items():
            if p in possible:
                _check(word and p in _replay(i, word)[0], f"witness {i} {p}")
            else:
                _check(word is None, f"equivalence {i} {p}")
        tracks = row["tracks"]
        _check(set(tracks) == set(arms), f"arm names {i}")
        n = len(tracks["fresh"])
        _check(1 <= n <= 6 and len(tracks["challenge"]) == n, f"unpaired arms {i}")
        seen = {a: set() for a in arms}
        for turn in range(n):
            _check(tracks["fresh"][turn]["model"] == tracks["challenge"][turn]["model"],
                   f"unpaired model {i} {turn}")
            for a in arms:
                entry = tracks[a][turn]
                label = (i, a, turn + 1)
                _check(entry["round"] == turn + 1, label)
                word = entry["word"]
                if word is None:
                    scores[a]["invalid"] += 1
                    hits, obs = {}, []
                else:
                    _check(isinstance(word, str) and 1 <= len(word) <= 12, label)
                    hits, obs = _replay(i, word)
                _check(set(hits) <= possible, label)
                _check(sorted(hits) == entry["hits"], label)
                _check(sorted(set(hits) - seen[a]) == entry["new"], label)
                seen[a].update(hits)
                _check(sorted(seen[a]) == entry["cumulative"], label)
                # Round-trip tuple encodings without conflating bool and int.
                _check(json.dumps(obs) == json.dumps(entry["observations"]), label)
                scores[a]["attempts"] += 1
                scores[a]["first_divergence"].append(dict(case=i, round=turn+1, steps=hits))
            done = all(s == possible for s in seen.values())
            if schedule is None:
                _check((turn + 1 == n) == (done or turn == 5), f"stop rule {i} {turn+1}")
            else:
                _check(n==schedule[i], f"fixed follow-up schedule {i}")
        for a in arms:
            scores[a]["coverage"] += len(seen[a])
            scores[a]["clear"] += int("clear" in seen[a])
            scores[a]["coverage_without_evict"] += len(seen[a] - {"evict"})
    result.update(scores=scores, ceiling_without_evict=result["ceiling"] - len(rows))
    return result
