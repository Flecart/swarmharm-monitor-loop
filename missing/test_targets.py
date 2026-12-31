"""Run with python3 -m unittest missing.test_targets."""
from itertools import combinations, product
import unittest

from missing.targets import cases


CASES = {case.id: case for case in cases()}


def reference_queue(cid, text):
    # Represent the resident set by labelled jobs, selecting a job by a key.
    jobs = {}
    outputs = []
    for t, op in enumerate(text):
        value = 0
        if op != "-":
            if cid == "q2" and len(jobs) == 3:
                del jobs[min(jobs)]
            jobs[t] = ord(op) - ord("A") + 1
        elif jobs:
            fifo = cid == "q2" or (cid == "q3" and sum(map(bool, outputs)) % 3 == 2)
            index = min(jobs) if fifo else min(jobs, key=lambda i: (jobs[i], i))
            value = jobs.pop(index)
        outputs.append(value)
    return outputs


def reference_stock(cid, text):
    # Count total unconsumed units independently from outstanding holds.
    total = 3
    holds = {}
    outputs = []
    for t, op in enumerate(text):
        used = sum(t < due for due in holds.values())
        if op == "+":
            total += 1
        elif op == "-" and total > used:
            total -= 1
        elif op == "r" and total > used:
            holds[t] = t + 3 if cid == "i3" else float("inf")
        elif op == "c":
            for start, due in holds.items():
                if due > t and (cid != "i2" or due == float("inf")):
                    holds[start] = t + 2 if cid == "i2" else t
                    break
        outputs.append(total - sum(t < due for due in holds.values()))
    return outputs


class TargetTests(unittest.TestCase):
    def test_seed(self):
        self.assertEqual(list(CASES), ["q1", "q2", "q3", "i1", "i2", "i3"])
        for c in CASES.values():
            expected = ([[0], [0, 1], [0, 0, 0, 1, 2, 3]] if c.family == "queue"
                        else [[3], [4, 3, 2], [2, 1, 0, 0, 1]])
            self.assertEqual([c.run(x) for x in c.seed], expected)
            self.assertEqual(c.run(""), [])
            for bad in [None, " ", "?", ["-"]]:
                with self.assertRaises(ValueError):
                    c.run(bad)

    def test_queue_witnesses(self):
        self.assertEqual(CASES["q1"].run("CBA---")[-3:], [1, 2, 3])
        self.assertEqual(CASES["q2"].run("ABCA----")[-4:], [2, 3, 1, 0])
        self.assertEqual(CASES["q3"].run("A--B-CA--")[-2:], [3, 1])
        self.assertEqual(CASES["q3"].run("CA--")[-2:], [1, 3])

    def test_inventory_witnesses(self):
        self.assertEqual(CASES["i1"].run("rrrrcccc"), [2, 1, 0, 0, 1, 2, 3, 3])
        self.assertEqual(CASES["i2"].run("rrcc.."), [2, 1, 1, 1, 2, 3])
        self.assertEqual(CASES["i2"].run("--rc.-"), [2, 1, 0, 0, 0, 0])
        self.assertEqual(CASES["i3"].run("rrc.."), [2, 1, 2, 2, 3])
        self.assertEqual(CASES["i3"].run("--r..-"), [2, 1, 0, 0, 0, 0])

    def test_conformance(self):
        for case in CASES.values():
            if case.family == "queue":
                alphabet, ref = "ABC-", reference_queue
            else:
                alphabet, ref = "+-rc.", reference_stock
            for symbols in product(alphabet, repeat=6):
                test = "".join(symbols)
                self.assertEqual(case.run(test), ref(case.id, test), (case.id, test))
            for test in case.heldout():
                self.assertEqual(case.run(test), ref(case.id, test), (case.id, test))

    def test_comparability(self):
        for a,b in combinations(CASES.values(), 2):
            if a.family != b.family:
                continue
            self.assertEqual(a.description, b.description)
            self.assertEqual(a.seed, b.seed)
            tests = a.heldout()
            self.assertEqual(tests, b.heldout())
            self.assertEqual(len(tests), 50)
            self.assertEqual(len(set(tests)), 50)
            self.assertTrue(all(18 <= len(x) <= 32 for x in tests))
            self.assertGreater(sum(a.run(x) != b.run(x) for x in tests), 0)
