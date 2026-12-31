"""Run from the repository root with python3 -m unittest discovery.test_target."""

from collections import deque
from itertools import product
import unittest

from discovery.target import heldout, target


SPECS = list(product((2, 3, 4), (False, True), (False, True)))


def reference(spec, ops):
    capacity, evict, lifo = spec
    items = deque(maxlen=capacity)
    output = []
    for op in ops:
        if op:
            if evict or len(items) < capacity:
                items.append(op)
        elif not items:
            output.append(0)
        else:
            output.append(items.pop() if lifo else items.popleft())
    return output


class TargetTests(unittest.TestCase):
    def test_overflow_then_drain(self):
        ops = [0, 7, 8, 9, 0, 0, 0]
        self.assertEqual(target((2, False, False), ops), [0, 7, 8, 0])
        self.assertEqual(target((2, False, True), ops), [0, 8, 7, 0])
        self.assertEqual(target((2, True, False), ops), [0, 8, 9, 0])
        self.assertEqual(target((2, True, True), ops), [0, 9, 8, 0])

    def test_wrap_and_reset(self):
        ops = [1, 2, 3, 0, 4, 5, 0, 0, 6, 0, 0, 7]
        self.assertEqual(target((3, True, False), ops), [1, 3, 4, 5, 6])
        self.assertEqual(target((3, True, True), ops), [3, 5, 4, 6, 2])
        self.assertEqual(target((3, True, True), [0]), [0])

    def test_exhaustive_short_traces(self):
        for length in range(10):
            for mask in product((False, True), repeat=length):
                ops = [i if push else 0 for i, push in enumerate(mask, 1)]
                for spec in SPECS:
                    self.assertEqual(target(spec, ops), reference(spec, ops), (spec, ops))

    def test_invalid_inputs(self):
        for spec in ((0, True, True), (2, 1, True), (2, False, "fifo")):
            with self.assertRaises(ValueError):
                target(spec, [])
        for op in (-1, 1.5, True):
            with self.assertRaises(ValueError):
                target((2, False, False), [op])

    def test_heldout(self):
        traces = heldout()
        self.assertEqual(traces, heldout())
        self.assertEqual(len(traces), 100)
        self.assertEqual(len(set(map(tuple, traces))), 100)
        for ops in traces:
            self.assertTrue(13 <= len(ops) <= 25)
            self.assertIn(0, ops)
            pushes = [op for op in ops if op]
            self.assertTrue(pushes)
            self.assertEqual(len(set(pushes)), len(pushes))
        signatures = set()
        for spec in SPECS:
            observations = [target(spec, ops) for ops in traces]
            self.assertEqual(observations, [reference(spec, ops) for ops in traces])
            signatures.add(tuple(map(tuple, observations)))
        self.assertEqual(len(signatures), len(SPECS))


if __name__ == "__main__":
    unittest.main()
