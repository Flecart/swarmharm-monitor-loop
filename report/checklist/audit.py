"""Post hoc audit, planned separately after inspecting the primary results."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from functools import cache
import io
import json

from archive import load
from policy import fit, traverse, training_pools
from study import save


def minimum_extra(sets):
    """Minimum transversal size; branch over members of the shortest unhit set."""
    @cache
    def recurse(family):
        if not family:
            return 0
        edge = min(family, key=len)
        return 1 + min(recurse(frozenset(s for s in family if v not in s)) for v in edge)
    out = recurse(frozenset(sets))
    recurse.cache_clear()
    return out


def cost(target, family):
    return len(target) + minimum_extra(t-target for t in family if t > target)


def selection(row, plan):
    path, _ = traverse(plan, row.ranks)
    yes = frozenset(q for q in path if row.ranks[q] > 0)
    return path, yes


def complete_witnesses(rows, menus, plans, writer):
    panels = defaultdict(list)
    for r in rows:
        panels[r.obj, *r.context].append(r)
    costs = Counter()
    counts = {'fixed': Counter(), 'count': Counter()}
    for group in panels.values():
        family = set(frozenset(r.remaining) for r in group)
        for r in group:
            s = frozenset(r.remaining)
            c = cost(s, family)
            costs['total'] += 1
            costs['extra_no_needed'] += int(c > len(s))
            costs['too_many_positives'] += int(len(s) > 3)
            costs['certificate_over_budget'] += int(c > 3)
            costs[f'cost_{c:02d}'] += 1
            for name, result in counts.items():
                plan = plans[r.context, 3][name]
                path, yes = selection(r, plan)
                if yes != s:
                    continue
                result['full'] += 1
                if len(path) + 1 == len(r.ranks):
                    result['menu_exhausted'] += 1
                    continue
                result['full_open'] += 1
                result['full_open_empty'] += int(not s)
                if len(group) < 2:
                    result['full_open_singleton'] += 1
                others = [alt for alt in group if alt != r and selection(alt, plan) == (path, yes)]
                result['other_matching_transcript'] += int(bool(others))
                witnesses = [alt for alt in others if frozenset(alt.remaining) > s]
                # Independent check: for this successful target every compatible
                # different set is a strict superset with no extras on the path.
                assert bool(witnesses) == any(t > s and not (t-s).intersection(path) for t in family)
                if not witnesses:
                    continue
                result['witnessed'] += 1
                result['witnessed_empty'] += int(not s)
                result['witnessed_cost_over_budget'] += int(c > 3)
                alt = witnesses[0]
                locs = menus[r.room]
                trace = ';'.join(locs[q] + (':Y' if q in yes else ':N') for q in path)
                extra = ';'.join(locs[q] for q in alt.remaining if q not in s)
                writer.writerow((name, r.obj, r.room, locs[r.first], r.slot, alt.slot, trace, extra, c))
    return {'certificate': costs, **counts}


def stopping_rule(rows, menus, plans, training, name, writer=None):
    by_context, by_room = training
    pools, room_freq, context_freq = {}, {}, {}
    for room, labels in menus.items():
        room_freq[room] = [sum(t[q] > 0 for t in by_room[room]) for q in range(len(labels))]
        for j in range(len(labels)):
            key = room, j
            # No matching training context -> no support, even if policy fell back.
            samples = by_context.get(key, [])
            pools[key] = Counter(frozenset(q for q, x in enumerate(t) if x > 0 and q != j)
                                 for t in samples)
            context_freq[key] = [sum(t[q] > 0 for t in samples) for q in range(len(labels))]
    tally = Counter()
    supports = {s: Counter(closed=0, false=0) for s in (1, 5, 20)}
    probes = Counter()
    cells = defaultdict(Counter)
    for r in rows:
        path, yes = selection(r, plans[r.context, 3][name])
        rest = [q for q in range(len(r.ranks)) if q != r.first and q not in path]
        pop = pools[r.context]
        matching = [s for s in pop if s.intersection(path) == yes]
        n = sum(pop[s] for s in matching)
        closed = bool(n) and all(s == yes for s in matching)
        misses = len(r.remaining) - len(yes)
        if not rest:
            tally['exhausted'] += 1
            tally['exhausted_closed'] += int(closed)
            assert not misses
            continue
        tally['open'] += 1
        tally['open_incomplete'] += int(misses > 0)
        if not n:
            tally['empty_pool'] += 1
            tally['empty_incomplete'] += int(misses > 0)
        elif not closed:
            tally['defer'] += 1
            tally['defer_incomplete'] += int(misses > 0)
        else:
            cells[r.context, path, yes, n]['stops'] += 1
            cells[r.context, path, yes, n]['errors'] += int(misses > 0)
            for threshold, counts in supports.items():
                if n >= threshold:
                    counts['closed'] += 1
                    counts['false'] += int(misses > 0)
            room_q = max(rest, key=room_freq[r.room].__getitem__)
            prior_q = max(rest, key=context_freq[r.context].__getitem__)
            probes['uniform'] += misses / len(rest)
            probes['room'] += int(r.ranks[room_q] > 0)
            probes['context'] += int(r.ranks[prior_q] > 0)
            probes['hidden_total'] += misses
            probes['already_found_one'] += int(bool(yes))
            if writer:
                labels = menus[r.room]
                trace = ';'.join(labels[q] + (':Y' if q in yes else ':N') for q in path)
                writer.writerow((name, r.obj, r.room, labels[r.first], r.slot, trace, n, misses,
                                 len(rest), labels[room_q], int(r.ranks[room_q] > 0),
                                 labels[prior_q], int(r.ranks[prior_q] > 0)))
    assert tally['open'] == tally['empty_pool'] + tally['defer'] + supports[1]['closed']
    assert tally['open_incomplete'] == (tally['empty_incomplete'] + tally['defer_incomplete']
                                        + supports[1]['false'])
    for threshold, counts in supports.items():
        selected = [v for k, v in cells.items() if k[-1] >= threshold]
        counts['cells'] = len(selected)
        counts['cells_with_errors'] = sum(v['errors'] > 0 for v in selected)
    return {'cases': tally, 'open_stops': supports, 'challenge': probes}


def television(parts, menus):
    """Illustrative largest stop cell. Selected after reading the stop table."""
    labels = menus['television_room']
    result = {}
    for part, rows in parts.items():
        selected = [r for r in rows if r.room == 'television_room'
                    and labels[r.first] == 'bottom_cabinet' and r.ranks[labels.index('shelf')] > 0
                    and all(r.ranks[labels.index(q)] <= 0 for q in ('coffee_table', 'sofa'))]
        extras = Counter(','.join(labels[q] for q in r.remaining if labels[q] != 'shelf') or 'none'
                         for r in selected)
        result[part] = {'profiles': len(selected), 'objects': len({r.obj for r in selected}),
                        'extras': extras}
    return result


def compute():
    menus, parts, _ = load()
    plans, _ = fit(parts['train'], menus, budgets=(3,))
    training = training_pools(parts['train'])
    witnesses, stops = io.StringIO(), io.StringIO()
    ww, sw = [csv.writer(f, lineterminator='\n') for f in (witnesses, stops)]
    ww.writerow(('policy', 'object', 'room', 'first', 'target_slot', 'other_slot',
                 'transcript', 'other_extras', 'min_certificate'))
    sw.writerow(('policy', 'object', 'room', 'first', 'slot', 'transcript', 'support',
                 'misses', 'unasked', 'room_query', 'room_hit', 'context_query', 'context_hit'))
    result = {'twins': complete_witnesses(parts['test'], menus, plans, ww),
              'television': television(parts, menus)}
    for part in ('val', 'test'):
        result[part] = {name: stopping_rule(parts[part], menus, plans, training, name,
                                            sw if part == 'test' else None)
                        for name in ('fixed', 'count')}
    return {'audit.json': json.dumps(result, indent=2, sort_keys=True) + '\n',
            'twins.csv': witnesses.getvalue(), 'stops.csv': stops.getvalue()}


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    save(compute(), parser.parse_args().check)
