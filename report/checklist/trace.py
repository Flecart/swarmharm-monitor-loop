"""Post hoc descriptions for the revised report; no model selection.

Read full test answers only after fitting the original three-question methods.
Counts refer to responses, not people. The matched draws and two lookup tables
use the test panel in hindsight. Neither is a policy one could deploy.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
import json
from statistics import median

from archive import load
from policy import fit, traverse, training_pools
from study import save


def describe():
    menus, parts, _ = load()
    plans, _ = fit(parts['train'], menus, budgets=(3,))
    pools, _ = training_pools(parts['train'])
    overlap, gains = Counter(), Counter()
    toy = {}
    room, first = 'television_room', 'bottom_cabinet'
    labels = menus[room]
    key = room, labels.index(first)
    by_answer = defaultdict(Counter)
    decisions = defaultdict(Counter)
    support = defaultdict(list)
    prefixes = defaultdict(Counter)
    groups = {name: defaultdict(Counter) for name in ('with_object', 'without_object')}
    for r in parts['test']:
        arms = plans[r.context, 3]
        a, x = traverse(arms['fixed'], r.ranks)
        b, y = traverse(arms['count'], r.ranks)
        if set(a) == set(b):
            assert x == y
            overlap['same_order' if a == b else 'reordered'] += 1
        else:
            overlap['changed_locations'] += 1
            gains[y-x] += 1
        if r.obj == 'sorting_toy' and r.context == key:
            toy[r.slot] = {
                'ranks': dict(zip(labels, r.ranks, strict=True)),
                'checklist': [labels[j] for j in a],
                'adaptive': [labels[j] for j in b],
            }
        for name in ('popular', 'cover', 'typed'):
            path, hit = traverse(arms[name], r.ranks)
            if hit:
                prefixes[name][len(path)] += 1

        pool = pools[r.context]
        trace = tuple((q, r.ranks[q] > 0) for q in b)
        for i, (q, yes) in enumerate(trace, 1):
            support[i].append(len(pool))
            pool = [row for row in pool if (row[q] > 0) == yes]
        remaining = len(r.ranks) - 1 - len(b)
        if not remaining:
            continue
        missed = y < len(r.remaining)
        by_answer[y]['responses'] += 1
        by_answer[y]['complete'] += int(not missed)
        for name, table in groups.items():
            obj = r.obj if name == 'with_object' else None
            table[obj, r.context, trace][missed] += 1

        # All rows in the filtered pool agree on y positives plus the first.
        if pool:
            stop = all(sum(v > 0 for v in row) == y+1 for row in pool)
            cell = decisions[remaining, r.room, y]
            cell['stops' if stop else 'deferred'] += 1
            cell['wrong' if stop else 'missed_deferred'] += int(missed)

    ceilings = {}
    for name, table in groups.items():
        totals = Counter(groups=len(table))
        for (_, _, trace), counts in table.items():
            complete, missed = counts[False], counts[True]
            if counts.total() == 1:
                totals['singletons'] += 1
                totals['complete_singletons'] += complete
            if not missed:
                totals['safe_groups'] += 1
                totals['certifiable'] += complete
            elif complete and name == 'with_object':
                by_answer[sum(yes for _, yes in trace)]['witnessed'] += complete
        ceilings[name] = totals

    # Select the same number of declarations at random within each room and
    # number of yeses. This preserves the distribution of remaining menu sizes.
    stratified = defaultdict(Counter)
    expected = defaultdict(Fraction)
    for (n, _, _), cell in decisions.items():
        band = '2-3' if n <= 3 else '4+'
        assert n >= 2
        for group in (band, 'all'):
            stratified[group].update(cell)
            expected[group] += Fraction(cell['stops'] * (cell['wrong'] + cell['missed_deferred']),
                                        cell['stops'] + cell['deferred'])
    for group, value in expected.items():
        stratified[group]['matched_random_wrong'] = float(value)
    node = plans[key, 3]['count']
    return {
        'overlap': overlap, 'differences_when_changed': gains,
        'sorting_toy': {'room': room, 'first': first, 'records': toy,
                        'ask': labels[node.ask], 'if_no': labels[node.edges[0].ask],
                        'if_yes': labels[node.edges[1].ask]},
        'support_before_question': {i: {'n': len(s), 'median': median(s), 'empty': s.count(0),
                                        'below_10': sum(v < 10 for v in s)}
                                    for i, s in support.items()},
        'first_yes_at_question': prefixes, 'by_yes_count': by_answer,
        'ceilings': ceilings, 'by_unasked': stratified,
    }


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    save({'trace.json': json.dumps(describe(), indent=2, sort_keys=True) + '\n'},
         parser.parse_args().check)
