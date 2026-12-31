"""Replay a post hoc, model-order-matched first-test reuse baseline.

Usage: python3 -I reuse.py PATH_TO_UNPACKED_QUEUE_STUDY > reuse.json
There are no model calls. Neither labels nor rival identities enter the allocation.
"""
import json
import sys
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path


def assignments(used, scheduled, seeds):
    if not scheduled:
        yield used
        return
    for source, seed in enumerate(seeds):
        if source not in used and seed["model"] == scheduled[0]:
            yield from assignments(used + (source,), scheduled[1:], seeds)


def main(root):
    sys.path.insert(0, str(root))
    from revision.independent import _replay
    from revision.trial import cases, replay
    from revision.gate import policies, start
    rows = json.loads((root / "report/review-study/comparisons.json").read_bytes())
    assert [r["case"] for r in rows] == list(range(8))
    tracks = [r["tracks"]["challenge"] for r in rows]
    seeds = [t[0] for t in tracks]
    assert all(1 <= len(s["word"]) <= 12 for s in seeds)
    # Precompute all assignments using only target, stopping times and model IDs.
    plans = [list(assignments((i,), [t["model"] for t in track[1:]], seeds))
             for i, track in enumerate(tracks)]
    assert all(plans) and sum(map(len, tracks)) == 32
    mean = [Fraction() for _ in range(6)]
    minimum = [0]*6
    maximum = [0]*6
    history = set()
    total_actions = Fraction()
    reused = set()
    units = []
    for i, track in enumerate(tracks):
        by_source = []
        rivals = policies(cases[i])
        reference = rivals.pop("retain")
        for s in seeds:
            w = s["word"]
            trace = replay(reference, start, w)[1]
            hits = {p for p, f in rivals.items() if replay(f, start, w)[1] != trace}
            assert hits == set(_replay(i, w)[0])
            by_source.append(hits)
        for t in track:
            hits = set(_replay(i, t["word"])[0])
            assert hits == set(t["hits"])
            history.update((i, r) for r in hits)
        series = [Counter() for _ in range(6)]
        finals = set()
        actions = []
        for plan in plans[i]:
            assert len(plan) == len(set(plan)) == len(track)
            assert all(seeds[j]["model"] == t["model"] for j,t in zip(plan, track))
            actions.append(sum(len(seeds[j]["word"]) for j in plan))
            observed = set()
            for rnd in range(6):
                if rnd < len(plan):
                    observed.update(by_source[plan[rnd]])
                series[rnd][len(observed)] += 1
            finals.add(tuple(sorted(observed)))
        # Every admissible assignment has the same final set on these data.
        assert len(finals) == 1
        final = sorted(next(iter(finals)))
        reused.update((i, r) for r in final)
        for j,c in enumerate(series):
            mean[j] += Fraction(sum(k*v for k,v in c.items()),c.total())
            minimum[j] += min(c)
            maximum[j] += max(c)
        total_actions += Fraction(sum(actions),len(actions))
        units.append(dict(case=i, turns=len(track), assignments=len(plans[i]),
                          final=final, cumulative_histograms=series,
                          actions=dict(sorted(Counter(actions).items()))))
    assert reused <= history
    result = dict(mean=list(map(float,mean)), exact=list(map(str,mean)),
                  minimum=minimum, maximum=maximum, units=units,
                  clear=sum(k=="clear" for i,k in reused),
                  mean_actions=float(total_actions), tests=sum(map(len, tracks)),
                  first_tests=[s["word"] for s in seeds],
                  history_only=sorted(history-reused), reuse_only=sorted(reused-history))
    assert len(history)==38 and len(reused)==36
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
