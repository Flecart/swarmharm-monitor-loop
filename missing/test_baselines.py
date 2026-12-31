"""Run python3 -m unittest missing.test_baselines from the repository root."""
from importlib.util import find_spec
from itertools import product
import unittest

from missing.baselines import fit, fit_aalpy


def parity(word):
    state = 0
    outputs = []
    for symbol in word:
        state ^= int(symbol)
        outputs.append(state)
    return outputs


class BaselineTests(unittest.TestCase):
    learner = staticmethod(fit)

    def test_inference_and_resets(self):
        data = [(''.join(w), parity(w)) for w in product('01', repeat=3)]
        predict = self.learner(data, '01')
        self.assertEqual(predict.n_states, 2)
        for word in ('', '1', '10110100', '11111', '10110100'):
            self.assertEqual(predict(word), parity(word))
            self.assertEqual(predict.coverage(word), 1.0)

    def test_inconsistent_prefix(self):
        with self.assertRaises(ValueError):
            self.learner([('aa', [0, 1]), ('ab', [1, 0])], 'ab')

    def test_deep_conflict(self):
        data = [('axx', [0, 0, 3]), ('bxx', [0, 0, 7])]
        predict = self.learner(data, 'abx')
        for word, outputs in data:
            self.assertEqual(predict(word), outputs)

    def test_permutation_and_repeated_prefixes(self):
        data = [('aa', [0, 1]), ('abb', [0, 1, 0]), ('bbb', [1, 0, 0])]
        predict = self.learner(data, 'ab')
        other = self.learner(data[::-1] + [data[0]], 'ab')
        self.assertEqual(predict.edges, other.edges)
        self.assertEqual(predict.fallback, other.fallback)

    def test_completion_and_coverage(self):
        predict = self.learner([('a', [5]), ('aa', [5, 2])], 'ab')
        self.assertEqual(predict.fallback, {'a': 2, 'b': 0})
        self.assertEqual(predict('aba'), [5, 0, 2])
        self.assertAlmostEqual(predict.coverage('aba'), 2 / 3)
        with self.assertRaises(ValueError):
            predict('z')

    def test_reject_invalid_training_data(self):
        for traces in [[('aa', [1])], [('b', [1])], [('a', ['0'])]]:
            with self.assertRaises(ValueError):
                self.learner(traces, 'a')

    def test_zero_observations(self):
        predict = self.learner([], 'a')
        self.assertEqual(predict('aaa'), [0, 0, 0])
        self.assertEqual(predict.coverage('aaa'), 0.0)


@unittest.skipUnless(find_spec('aalpy'), 'Install aalpy==1.5.2 for external tests')
class AALpyTests(BaselineTests):
    learner = staticmethod(fit_aalpy)
