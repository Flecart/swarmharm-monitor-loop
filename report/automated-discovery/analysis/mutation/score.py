"""Score a fixed test file. No tests are synthesized here. Python 3.10+."""
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN = "4529029cec78fc4140c29e1fb72a7660e3c1a37cc3b8b57a01f959e1e3b0fdbf"
RIVALS = ("always", "clear", "disable", "evict", "forget")


def public_trace(case, policy, word):
    """Independent executable model of the six policies, with string contents."""
    queue = ""
    record = None
    outputs = []
    for action in word:
        reply = "fail"
        if action in ("A", "B"):
            if len(queue) != 2:
                queue += action
                reply = "ok"
                if policy == "forget":
                    record = None
        elif action == "P":
            if queue:
                record, queue = queue[0], queue[1:]
                reply = record
        elif action == "E":
            if queue:
                queue, reply = queue[1:], "ok"
                if case < 4:
                    record = None
        elif action == "Q":
            reply = len(queue) if case % 2 == 0 else record is not None
        elif action == "U":
            if policy == "disable":
                pass
            elif record is None:
                if case % 4 >= 2:
                    reply = "empty"
            elif len(queue) == 2 and policy in ("retain", "clear", "forget"):
                if policy == "clear":
                    record = None
            else:
                if len(queue) == 2 and policy == "evict":
                    queue = queue[:-1]
                queue, record, reply = record + queue, None, "ok"
        else:
            raise ValueError(action)
        outputs.append((queue, reply))
    return outputs


def divergences(case, word):
    ref = public_trace(case, "retain", word)
    hits = {}
    for rival in RIVALS:
        other = public_trace(case, rival, word)
        for t, (a, b) in enumerate(zip(ref, other), 1):
            if a != b or type(a[1]) != type(b[1]):
                hits[rival] = dict(step=t, reference=a, rival=b)
                break
    return hits


def score():
    data = (HERE / "tests.json").read_bytes()
    if sha256(data).hexdigest() != FROZEN:
        raise ValueError("Unexpected test file")
    tests = json.loads(data)
    cases = []
    actions = 0
    count = 0
    for row in tests["cases"]:
        i = row["case"]
        seen = set()
        trials = []
        for record in row["selected"]:
            word = record["word"]
            assert 1 <= len(word) <= 12
            hits = divergences(i, word)
            unseen = sorted(set(hits) - seen)
            seen.update(hits)
            trials.append(dict(word=word, first_divergence=hits, new=unseen,
                               cumulative=sorted(seen)))
            count += 1
            actions += len(word)
        cases.append(dict(case=i, trials=trials, separated=sorted(seen)))
    assert (actions, count) == (tests["actions"], tests["words"])
    by_round = []
    for r in range(1, 7):
        total = [row["trials"][:r][-1]["cumulative"] for row in cases]
        by_round.append(dict(round=r, all=sum(map(len, total)),
                             clear=sum("clear" in observed for observed in total)))
    per_rival = {p: [row["case"] for row in cases if p in row["separated"]] for p in RIVALS}
    return dict(test_file_sha256=FROZEN, cases=cases, actions=actions, tests=count,
                by_round=by_round, per_rival=per_rival, all=by_round[-1]["all"],
                clear=by_round[-1]["clear"])


if __name__ == "__main__":
    result = score()
    data = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
    path = HERE / "scores.json"
    if path.exists() and path.read_bytes() != data:
        raise ValueError("Scoring disagrees with prior result")
    if not path.exists():
        path.write_bytes(data)
    print(json.dumps({k: v for k, v in result.items() if k != "cases"}, indent=2))
