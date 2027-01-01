"""Run from the repo root: python3 report/checklist/study.py [--check]."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
import io
import json
from random import Random
from statistics import mean, median

from archive import BASE, load
from policy import fit, traverse, uniform

OUT = BASE / 'results'
ARMS = ('popular', 'cover', 'typed', 'fixed', 'count')


def ambiguity(rows):
    groups = defaultdict(Counter)
    for r in rows:
        groups[r.obj, *r.context][r.remaining] += 1
    values = list(groups.values())
    sizes = [c.total() for c in values]
    return {
        'keys': len(groups),
        'singleton_keys': sizes.count(1),
        'conflicting_keys': sum(len(c) > 1 for c in values),
        'rows_with_conflict': sum(c.total() for c in values if len(c) > 1),
        'fallback_status_conflict_keys': sum(() in c and len(c) > 1 for c in values),
        'modal_exact_correct': sum(max(c.values()) for c in values),
        'modal_status_correct': sum(max(c[()], c.total() - c[()]) for c in values),
        'fallback_sizes': dict(sorted(Counter(len(r.remaining) for r in rows).items())),
    }


def differences(groups, field, seed=2027):
    # One row in `groups` = a whole object category, with paired totals.
    pairs = [(g[field], g['n']) for g in groups]
    rng = Random(seed)
    boot = []
    for _ in range(10_000):
        a, b = zip(*rng.choices(pairs, k=len(pairs)))
        boot.append(sum(a) / sum(b))
    boot.sort()
    return {'interval': [boot[249], boot[9749]], 'macro': mean(a/b for a, b in pairs),
            'objects_plus_equal_minus': [sum((a > 0) - (a < 0) == v for a, _ in pairs)
                                        for v in (1, 0, -1)]}


def evaluate(rows, plans, support, b, detailed=False):
    totals = Counter()
    rooms, objects = defaultdict(Counter), defaultdict(Counter)
    supports = []
    for row in rows:
        n, k = len(row.ranks)-1, len(row.remaining)
        plans_here = plans[row.context, b]
        supports.append(support.get(row.context, 0))
        rand_hit, rand_calls, rand_count, rand_full = uniform(n, k, b)
        counts = dict(n=1, eligible=int(k > 0), possible=min(k, b), alternatives=k,
                      calls=min(n, b), random_hit=rand_hit, random_calls=rand_calls,
                      random_count=rand_count, random_full=rand_full)
        for name in ARMS:
            path, hits = traverse(plans_here[name], row.ranks)
            assert row.first not in path and len(set(path)) == len(path) <= min(b, n)
            counts[name] = hits
            if name in ('fixed', 'count'):
                assert len(path) == min(b, n)
                counts[name + '_full'] = int(hits == k)
                counts[name + '_any'] = int(hits > 0)
            else:
                assert hits <= 1 and (hits == 1 or len(path) == min(b, n))
                counts[name + '_calls'] = len(path)
        counts['difference'] = d = counts['count'] - counts['fixed']
        counts['typed_difference'] = counts['typed'] - counts['cover']
        counts['wins'] = int(d > 0)
        counts['losses'] = int(d < 0)
        counts['long_n'] = int(n > 3)
        counts['long_diff'] = d if n > 3 else 0
        totals.update(counts)
        if detailed:
            paired = {x: counts[x] for x in ('n', 'eligible', 'calls', *ARMS, 'difference',
                                             'wins', 'losses', 'typed_difference')}
            rooms[row.room].update(paired)
            objects[row.obj].update(paired)
    t = dict(totals)
    t['training_support'] = {'median': median(supports), 'min': min(supports),
                             'max': max(supports), 'backoff_rows': supports.count(0),
                             'fewer_than_10': sum(s < 10 for s in supports)}
    if detailed:
        for field in ('difference', 'typed_difference'):
            stats = differences(list(objects.values()), field)
            remove = [(t[field] - r[field]) / (t['n'] - r['n']) for r in rooms.values()]
            stats['omit_one_room'] = [min(remove), max(remove)]
            t[field + '_stats'] = stats
    return t, objects, rooms


def tabulate(groups, unit):
    file = io.StringIO()
    writer = csv.writer(file, lineterminator='\n')
    fields = list(next(iter(groups.values())))
    writer.writerow([unit] + fields)
    for name in sorted(groups):
        writer.writerow([name] + [groups[name][key] for key in fields])
    return file.getvalue()


def summarize(data):
    for split in ('train', 'val', 'test'):
        for b, r in data[split].items():
            if b == 'ambiguity':
                continue
            n = r['n']
            print(f"{split:5s} {b}: first (pop / cover / typed) = "
                  f"{r['popular']/n:.5f} / {r['cover']/n:.5f} / {r['typed']/n:.5f}; "
                  f"total (fixed / adaptive) = {r['fixed']/n:.5f} / {r['count']/n:.5f}; "
                  f"gain = {r['difference']/n:+.5f}")


def compute():
    menus, parts, audit = load()
    plans, support = fit(parts['train'], menus)
    data, files = {'audit': audit}, {}
    for split, rows in parts.items():
        data[split] = {'ambiguity': ambiguity(rows)}
        for b in (1, 2, 3):
            detailed = split == 'test' and b == 3
            result, objects, rooms = evaluate(rows, plans, support, b, detailed)
            data[split][f'b{b}'] = result
            if detailed:
                files['objects.csv'] = tabulate(objects, 'object')
                files['rooms.csv'] = tabulate(rooms, 'room')
    menus, parts, audit = load(relaxed=True)
    plans, support = fit(parts['train'], menus, budgets=(3,))
    data['relaxed'] = {'audit': audit, 'test': evaluate(parts['test'], plans, support, 3)[0]}
    files['study.json'] = json.dumps(data, indent=2, sort_keys=True) + '\n'
    summarize(data)
    return files


def save(files, check):
    for name, text in files.items():
        path = OUT / name
        if check:
            if path.read_text() != text:
                raise SystemExit(f'Output changed: {name}')
        else:
            OUT.mkdir(exist_ok=True)
            path.write_text(text)
    print(('Checked' if check else 'Wrote') + ': ' + ', '.join(files))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='fail on any output difference')
    save(compute(), parser.parse_args().check)
