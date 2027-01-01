"""Independent small enumerations, example checks and full archive consistency tests."""
from collections import Counter, defaultdict
import csv
from itertools import combinations, permutations, product
import json
from statistics import mean
import unittest

from archive import BASE, load, coherent
from audit import cost
from policy import fit, optimize, traverse, uniform


def subsets(items):
    for i in range(len(items)+1):
        yield from map(frozenset, combinations(items, i))


def brute(rows, menu, b, mode):
    """Direct split over lists of observations (no masks, fallback or memoization)."""
    if not b or not rows or not menu:
        return 0
    values = []
    for j in menu:
        branches = defaultdict(list)
        n = 0
        for row in rows:
            if row[j] > 0:
                n += 1
                if mode == 'count':
                    branches['yes'].append(row)
            elif mode == 'typed' and row[j] == 0:
                branches['zero'].append(row)
            else:
                branches['no'].append(row)
        values.append(n + sum(brute(kids, menu-{j}, b-1, mode) for kids in branches.values()))
    return max(values)


class MathChecks(unittest.TestCase):
    def test_strict_separations(self):
        for rows, mode in [([(1, 1, 0), (0, 0, 1)], 'count'),
                           ([(1, 0, 0), (-1, 1, 0), (0, 0, 1)], 'typed')]:
            value, tree = optimize(rows, range(3), 2, mode)
            self.assertEqual(value, 3)
            self.assertEqual(sum(traverse(tree, x)[1] for x in rows), 3)
            cap = 2 if mode == 'count' else 1
            fixed = max(sum(min(cap, sum(row[j] > 0 for j in order)) for row in rows)
                        for order in combinations(range(3), 2))
            self.assertEqual(fixed, 2)

    def test_optimizer_exact_for_every_three_item_binary_family(self):
        space = list(product((0, 1), repeat=3))
        for rows in subsets(space):
            if not rows:
                continue
            for b in (1, 2, 3):
                for kind in ('cover', 'count'):
                    v, tree = optimize(rows, range(3), b, kind)
                    self.assertEqual(v, brute(rows, set(range(3)), b, kind))
                    self.assertEqual(v, sum(traverse(tree, r)[1] for r in rows))
                    if kind == 'cover':
                        # Every possible hidden assignment including ones absent at fit.
                        order, _ = traverse(tree, (0, 0, 0))
                        for r in space:
                            prefix = order[:next((i+1 for i, j in enumerate(order) if r[j]), b)]
                            self.assertEqual(traverse(tree, r), (prefix, int(any(r[j] for j in order))))

    def test_typed_and_weighted(self):
        grid = list(product((-1, 0, 1), repeat=4))
        for i in range(7):
            rows = grid[i::7] + grid[i:i+2]*3
            for mode in ('cover', 'typed', 'count'):
                v, tree = optimize(rows, range(4), 3, mode)
                self.assertEqual(v, brute(rows, set(range(4)), 3, mode))
                self.assertEqual(v, sum(traverse(tree, r)[1] for r in rows))

    def test_uniform_exact(self):
        for n in range(6):
            for k in range(n+1):
                for b in range(1, 4):
                    samples = []
                    for order in permutations(range(n), min(b, n)):
                        hits = [j < k for j in order]
                        calls = hits.index(True)+1 if any(hits) else len(hits)
                        samples.append((any(hits), calls, sum(hits), sum(hits) == k))
                    for got, expected in zip(uniform(n, k, b), map(mean, zip(*samples))):
                        self.assertAlmostEqual(got, expected)

    def test_certificate_exact_for_every_three_item_family(self):
        menus = list(subsets(range(3)))
        checked = 0
        for family in subsets(menus):
            for s in family:
                best = min(len(q) for q in menus if s <= q and
                           all(t == s or (t & q) != s for t in family))
                self.assertEqual(cost(s, family), best)
                checked += 1
        self.assertEqual(checked, 1024)

    def test_rank_gaps(self):
        self.assertTrue(coherent((0, -2, 2, 1, -1)))
        for row in ((2, 0), (1, 1), (0, -1, -3), (0, -1, -1)):
            self.assertFalse(coherent(row))


class ArchiveChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.menus, cls.parts, cls.audit = load()
        cls.plans, _ = fit(cls.parts['train'], cls.menus, (3,))
        cls.data = {(r.obj, r.room, r.slot): r for r in cls.parts['test']}
        cls.results = BASE / 'results'

    def test_split_and_counts(self):
        groups = [set(r.obj for r in part) for part in self.parts.values()]
        self.assertEqual(len(set.union(*groups)), 269)
        self.assertEqual(sum(map(len, groups)), 269)
        self.assertEqual(len(self.data), 17072)
        self.assertEqual(sum(p['raw'] for p in self.audit.values()), 45730)
        self.assertEqual(sum(p['incoherent'] for p in self.audit.values()), 22)
        self.assertEqual(sum(p['no_positive'] for p in self.audit.values()), 11130)

    def test_all_training_fixed_optima_by_subset_enumeration(self):
        pools = defaultdict(list)
        for row in self.parts['train']:
            pools[row.context].append(row)
        for key, rows in pools.items():
            n = len(rows[0].ranks) - 1
            menu = [j for j in range(n+1) if j != key[1]]
            bits = {j: sum(1 << i for i,r in enumerate(rows) if j in r.remaining) for j in menu}
            best_count = best_cover = 0
            for qs in combinations(menu, min(n, 3)):
                covered = count = 0
                for q in qs:
                    count += bits[q].bit_count()
                    covered |= bits[q]
                best_count = max(best_count, count)
                best_cover = max(best_cover, covered.bit_count())
            for kind, expected in [('cover', best_cover), ('fixed', best_count)]:
                plan = self.plans[key, 3][kind]
                self.assertEqual(sum(traverse(plan, r.ranks)[1] for r in rows), expected)

    def test_backpack_example(self):
        for k, extra in [(5, ()), (0, ('counter',))]:
            row = self.data['backpack', 'childs_room', k]
            labels = self.menus[row.room]
            self.assertEqual(labels[row.first], 'bottom_cabinet')
            queries = ['top_cabinet', 'shelf', 'chest', 'counter']
            self.assertEqual([row.ranks[labels.index(q)] for q in queries],
                             [3, 4, 2, -6] if k == 5 else [2, 3, 5, 4])
            for arm in ('fixed', 'count'):
                path, n = traverse(self.plans[row.context, 3][arm], row.ranks)
                self.assertEqual([labels[q] for q in path], ['top_cabinet', 'shelf', 'chest'])
                self.assertEqual(n, 3)
                self.assertEqual(tuple(labels[q] for q in row.remaining if q not in path), extra)

    def test_panel_bound_by_indistinguishable_transcript_groups(self):
        # No false closures: accept exactly the groups with only complete members.
        for name, expected in [('count', 7875), ('fixed', 7782)]:
            grouped = defaultdict(list)
            for row in self.parts['test']:
                path, hits = traverse(self.plans[row.context, 3][name], row.ranks)
                if len(path)+1 < len(row.ranks):
                    trace = tuple((q, row.ranks[q] > 0) for q in path)
                    grouped[row.obj, row.context, trace].append(len(row.remaining) == hits)
            self.assertEqual(sum(len(g) for g in grouped.values() if all(g)), expected)

    def test_every_witness_against_data(self):
        counts = Counter()
        with (self.results / 'twins.csv').open() as f:
            for line in csv.DictReader(f):
                name = line['policy']
                r, w = [self.data[line['object'], line['room'], int(line[key])]
                        for key in ('target_slot', 'other_slot')]
                self.assertEqual(r.first, w.first)
                plan = self.plans[r.context, 3][name]
                path, hits = traverse(plan, r.ranks)
                self.assertEqual(traverse(plan, w.ranks), (path, hits))
                self.assertEqual(hits, len(r.remaining))
                self.assertTrue(set(w.remaining) > set(r.remaining))
                self.assertTrue(all((r.ranks[j] > 0) == (w.ranks[j] > 0) for j in path))
                counts[name] += 1
        self.assertEqual(counts, {'fixed': 647, 'count': 606})

    def test_reconstruct_every_stop_by_direct_profile_filter(self):
        pools = defaultdict(list)
        for r in self.parts['train']:
            pools[r.context].append(frozenset(r.remaining))
        counts = Counter()
        with (self.results / 'stops.csv').open() as f:
            for line in csv.DictReader(f):
                arm = line['policy']
                row = self.data[line['object'], line['room'], int(line['slot'])]
                labels = self.menus[row.room]
                path, hits = traverse(self.plans[row.context, 3][arm], row.ranks)
                self.assertEqual(len(path), 3)
                ys = set(path).intersection(row.remaining)
                matches = [s for s in pools[row.context] if ys == s.intersection(path)]
                self.assertTrue(matches and all(s == ys for s in matches))
                self.assertEqual(len(matches), int(line['support']))
                self.assertEqual(len(row.remaining) - hits, int(line['misses']))
                for kind in ('context', 'room'):
                    j = labels.index(line[kind+'_query'])
                    self.assertNotIn(j, (*path, row.first))
                    self.assertEqual(int(row.ranks[j]>0), int(line[kind+'_hit']))
                counts[arm] += 1
        self.assertEqual(counts, {'fixed': 409, 'count': 492})

    def test_television_cell_and_replay_challenge(self):
        # Reconstruct the largest cell without using the optimizer or stop tables.
        labels = self.menus['television_room']
        for split, expected in [('train', (109, 0, 0, 0)), ('val', (27, 2, 2, 0)),
                                ('test', (154, 3, 2, 2))]:
            totals = [0]*4
            for row in self.parts[split]:
                if row.room != 'television_room' or labels[row.first] != 'bottom_cabinet':
                    continue
                options = {labels[i] for i in row.remaining}
                if 'shelf' in options and not options.intersection({'sofa', 'coffee_table'}):
                    totals[int('chair' in options) + 2*int('sofa_chair' in options)] += 1
            self.assertEqual(tuple(totals), expected)

    def test_totals_match_all_subgroup_files(self):
        t = json.loads((self.results / 'study.json').read_text())['test']['b3']
        for file in ('objects.csv', 'rooms.csv'):
            with (self.results / file).open() as f:
                table = list(csv.DictReader(f))
            for field in list(table[0])[1:]:
                self.assertEqual(t[field], sum(int(r[field]) for r in table))


if __name__ == '__main__':
    unittest.main()
