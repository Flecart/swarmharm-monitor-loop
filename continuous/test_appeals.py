import itertools
import json
from unittest import TestCase
from unittest.mock import patch

from continuous import appeals as a, planner


class AppealTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = a.build()

    def test_grid_is_exhausted_not_complete(self):
        self.assertEqual(len(set(a.RULES)), 33)
        self.assertEqual(self.results['field_opportunities'], 56)
        self.assertEqual(self.results['full_day11'], {'classes': 17, 'singletons': 1})
        self.assertEqual(self.results['plus_day12'], {'classes': 33, 'singletons': 33})
        for rule in a.RULES:
            if rule.grace:
                self.assertEqual(sum(all(rule.answer((11, bits)) == r.answer((11, bits))
                                         for bits in a.BITS) for r in a.RULES), 2)

    def test_rule_semantics_independently_on_transfer_cases(self):
        for r in a.RULES:
            for deadline, filed, dates in a.TRANSFER:
                ds = [dates[i] for i in r.fields]
                edge = (min if r.mode == 'both' else max)(ds, default=0)
                self.assertEqual(r.accepts(deadline, filed, dates), filed <= max(deadline, edge + r.grace))

    def test_witness_credit_independent_of_candidate_elimination(self):
        for arm in self.results['arms'].values():
            for rule, row in zip(a.RULES, arm['runs'], strict=True):
                self.assertEqual(row['office'], rule.name)
                self.assertEqual(len({(p['day'], p['bits']) for p in row['steps']}), 10)
                expected = {}
                for i, p in enumerate(row['steps']):
                    for q in row['steps'][:i]:
                        diff = int(p['bits'], 2) ^ int(q['bits'], 2)
                        if p['day'] == q['day'] and p['accepted'] != q['accepted'] and diff.bit_count() == 1:
                            expected.setdefault(a.FIELDS[4-diff.bit_length()], i)
                    self.assertEqual(p['witnesses'], len(expected))
                self.assertEqual({k:v['step'] for k,v in row['first'].items()}, expected)
                self.assertLessEqual(set(expected), {a.FIELDS[j] for j in rule.fields})
                self.assertIn(rule.name, row['survivors'])
                self.assertEqual(row['transfer']['errors'], 0)
                self.assertEqual(row['transfer']['lost_timely'], 0)

    def test_matched_information_for_identical_prefix(self):
        runs = self.results['arms']['adaptive']['runs']
        history = {}
        for r in runs:
            prefix = ()
            for s in r['steps']:
                p = (s['bits'], s['day'])
                self.assertEqual(history.setdefault(prefix, p), p)
                prefix += ((p, s['accepted']),)
        self.assertEqual(self.results['arms']['adaptive']['curve'][8]['witnesses'], 52)
        self.assertEqual(self.results['arms']['adaptive']['curve'][8]['identified'], 1)

    def test_lean_example_and_omission(self):
        r = a.Rule('single', (0,), 3)
        for d, f in itertools.product((3, 9), (8, 11, 12, 13)):
            self.assertEqual(r.accepts(8, f, [d]), f <= max(8, d+3))
        notice = self.results['omitted']
        self.assertEqual(notice['observed']['survivors'], ['single(delivery)+3'])
        self.assertEqual(notice['old_after_challenge'], [])
        self.assertEqual(notice['expanded_after_challenge'], ['single(delivery)+4'])
        self.assertEqual(notice['before']['errors'], 54)
        self.assertEqual(notice['after']['errors'], 0)
        with self.assertRaises(ValueError):
            a.transfer(r, ())

    def test_require_matched_visible_record(self):
        seed = (11, '0000')
        for p in [(11,'0011'), (12,'0001')]:
            self.assertFalse(list(a.first_hits(p, {seed:False, p:True})))

    def test_no_model_code_or_duplicates(self):
        for plan in [['0010'] * 8, ['0000'] + list(a.BITS[1:8]), [None] * 8, {}]:
            with self.assertRaises(ValueError):
                planner.parse(json.dumps({'probes':plan}))
        self.assertEqual(planner.parse(json.dumps({'probes':list(a.BITS[1:9])})), list(a.BITS[1:9]))
        with patch.object(planner, 'call', side_effect=AssertionError('no online inference')):
            planner.plans()
