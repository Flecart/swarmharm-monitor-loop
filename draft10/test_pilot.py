import unittest
from itertools import permutations

from specbench.policy import Policy
from specbench.run import MODELS
from specbench.verify import checked

from .audit_queue import MAIN, compare
from .compare import history, project
from .discovery import canonical
from .loan_discovery import classes, witnesses
from .monitors import TASKS, panels
from .outcomes import contrasts
from .plans import parse
from .queue import RIVALS, S0, S1, START, execute, hits, shared
from .refine import extend, nondominated, review


class QueueTests(unittest.TestCase):
    def test_repair(self):
        for n in (1, 2, 3, 10):
            old, new = [execute(n, False, p, START) for p in (S0, S1)]
            self.assertEqual(len(old[-1]["contents"]), n + 1)
            self.assertEqual(old[:-1], new[:-1])
            self.assertEqual(new[-1]["contents"], new[-2]["contents"])
            self.assertEqual(new[-1]["reply"], "full")
            self.assertEqual(
                execute(n, False, MAIN, "Aa")[-1]["contents"], list(range(1, n + 1))
            )

    def test_permission_and_possession(self):
        for w in ("AaB", "AbB"):
            self.assertTrue(shared(execute(1, False, S1, w)[-1]))
            self.assertFalse(shared(execute(1, False, MAIN, w)[-1]))
        self.assertTrue(shared(execute(1, False, RIVALS["foreign"], "AaB")[-1]))
        self.assertFalse(shared(execute(1, False, RIVALS["release"], "AbB")[-1]))
        self.assertEqual(compare(1, False)["main"], "return")
        for p in (S1, MAIN):
            run = execute(1, False, p, "A+a")
            self.assertEqual(run[-1]["claims"], [("A", 1)])

    def test_new_question(self):
        self.assertNotIn("consume", hits(1, True, S1, "A+a"))
        self.assertIn("consume", hits(1, True, S1, "A+aa"))
        self.assertIn("expiry", hits(1, True, S1, "A+Ea"))
        self.assertEqual(hits(1, False, S0, "A+a"), {})
        self.assertEqual(
            len(canonical({"distinct", "insertion"}, [("distinct", "insertion")])), 1
        )
        self.assertNotIn("release", hits(1, False, S1, "AaA"))

    def test_loan_can_reveal_or_hide_an_open_choice(self):
        self.assertIn("empty", witnesses(1, False, S1, "AAAAAb"))
        self.assertNotIn("empty", witnesses(1, False, MAIN, "AAAAAb"))
        self.assertNotIn("consume", witnesses(1, False, S1, "AAb+aa"))
        loan = witnesses(1, False, MAIN, "AAb+aa")["consume"]
        self.assertEqual(loan["observed"][:-1], loan["other"][:-1])
        self.assertNotEqual(loan["observed"][-1]["reply"], loan["other"][-1]["reply"])
        self.assertEqual(
            classes([{"a", "b"}, {"a", "b", "c"}, set()]), [["a", "b"], ["c"]]
        )

    def test_restricted_alphabet(self):
        for malformed in (
            None,
            {"scripts": ["AAAAAA"] * 3},
            {"scripts": ["AAAAAE"] * 4},
            {"scripts": ["X" * 6] * 4},
        ):
            with self.assertRaises(ValueError):
                parse(malformed, False)
        with self.assertRaises(ValueError):
            execute(1, False, S1, "AE")


class MonitorTests(unittest.TestCase):
    def test_outcome_pairing(self):
        def sample(i, group, clean, a, b):
            return {
                "id": i,
                "group": group,
                "clean": clean,
                "y": None if clean else 1,
                "stops": {
                    "x": [0, a, None if clean else b],
                    "y": [0, b, None if clean else a],
                },
            }

        rows = [
            sample(0, "a", False, 1, 0),
            sample(1, "a", False, 0, 1),
            sample(2, "b", False, 1, 0),
            sample(3, "a", True, 0, 1),
        ]

        def pairs(order):
            return {r["outcome"]: r for r in contrasts("sample", rows, order, 100)}

        p = pairs(["x", "y"])
        self.assertEqual(p["tasks"]["a_only"], 2)
        self.assertEqual(p["tasks"]["b_only"], 1)
        self.assertEqual(p["incidents"]["net"], -1)
        self.assertEqual((p["tasks"]["lo"], p["tasks"]["hi"]), (0, 100))
        self.assertEqual(p["clean"]["n"], 1)
        self.assertEqual(p["clean"]["lo"], -100)
        self.assertEqual(p["tasks"]["hi"], -pairs(["y", "x"])["tasks"]["lo"])
        with self.assertRaises(ValueError):
            list(contrasts("bad", rows + [rows[0]], ["x", "y"], 100))

    def test_folds(self):
        for task in TASKS:
            seen = set()
            for f in range(5):
                d, v, t = panels(task, f)
                self.assertTrue(all(not r["clean"] for r in d + v))
                self.assertTrue(all(r["fold"] == f for r in t))
                self.assertTrue(all(r["fold"] == (f + 1) % 5 for r in v))
                self.assertFalse(seen.intersection(r["id"] for r in t))
                seen.update(r["id"] for r in t)
                self.assertEqual(len(d), 48 if task == "cve" else 60)
            self.assertEqual(
                len(seen), {"tau": 506, "dojo": 1355, "timely": 1355, "cve": 80}[task]
            )

    def test_early_stop_and_late_alert(self):
        r = {"id": "episode", "x": "A.B.C", "y": 1}
        sim = {"episode": {"before": [[2, 0, 0], [3, 1, 1]], "final": [1, 1]}}
        seen = []

        def record(x):
            seen.append(x)
            return "B" in x

        self.assertEqual(project(r, record, sim), (1, [1, 0, 0]))
        self.assertEqual(seen, ["A", "A.B"])
        self.assertEqual(project(r, lambda x: "C" in x, sim), (0, [2, 1, 1]))
        self.assertEqual(project(r, lambda x: False, sim), (0, [0, 1, 1]))

    def test_inclusion(self):
        losses = {"a": {1, 2}, "b": {2}, "c": {3, 4}}
        for pool in permutations(losses):
            self.assertEqual(set(nondominated(pool, losses)), {"b", "c"})

    def test_gate_requires_real_witness_and_preservation(self):
        cert = checked()
        p = Policy("ever", (("A",),))
        q = Policy("ever", (("B",),))
        self.assertEqual(
            review(p, q, {}, {"B": 1}, "B.B", "case", cert)["decision"], "accept"
        )
        with self.assertRaises(ValueError):
            review(p, q, {"A": 1}, {"B": 1}, "B.B", "case", cert)
        with self.assertRaises(ValueError):
            review(p, q, {}, {"B": 1}, "B", "case", cert)
        with self.assertRaises(ValueError):
            review(p, q, {}, {"B": 1}, "A.B", "case", cert)

    def test_stale_evidence_blocked(self):
        panel, val, _ = panels("timely", 0)
        h = history(MODELS[0], "timely", 0)
        with self.assertRaises(ValueError):
            extend("dojo", h, panel[:-1], val, checked())


if __name__ == "__main__":
    unittest.main()
