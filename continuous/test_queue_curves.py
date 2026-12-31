import json
import unittest

from continuous import queue_curves
from draft10 import loan_discovery as loan


class QueueCurveTests(unittest.TestCase):
    def setUp(self):
        self.archive = json.loads(queue_curves.ARCHIVE.read_text(encoding="utf-8"))
        self.case = self.archive["cases"][0]

    def test_cumulative_totals(self):
        result = queue_curves.build()
        self.assertEqual(json.loads(json.dumps(result)), result)
        self.assertEqual(result["budgets"], [0, 1, 2, 3, 4])
        curves = result["curves"]
        self.assertEqual(len(curves), 6)
        self.assertTrue(all(c["plans"] == 18 for c in curves))
        self.assertEqual(
            {(c["arm"], c["policy"]): c["counts"] for c in curves},
            {
                ("claims", "shared"): [0, 2, 3, 6, 7],
                ("claims", "loan"): [0, 1, 2, 4, 4],
                ("goals", "shared"): [0, 0, 0, 1, 1],
                ("goals", "loan"): [0, 0, 0, 1, 1],
                ("random", "shared"): [0, 3, 6, 8, 10],
                ("random", "loan"): [0, 3, 4, 6, 7],
            },
        )

    def test_one_first_public_witness_per_fresh_title(self):
        expected = {}
        for case in self.archive["cases"]:
            n, expiry = case["capacity"], case["expiry"]
            for plan in case["plans"]:
                for name in loan.VERSIONS:
                    for title in plan[name]["fresh"]:
                        self.assertNotIn(title, case["credited"])
                        key = (n, expiry, plan["model"], plan["arm"], name, title)
                        expected[key] = (plan["scripts"], case["classes"])

        fields = ("capacity", "expiry", "model", "arm", "policy", "title")
        for hit in queue_curves.build()["hits"]:
            key = tuple(hit[k] for k in fields)
            self.assertIn(key, expected)
            scripts, classes = expected.pop(key)
            n, expiry, _, _, name, title = key
            policy = loan.VERSIONS[name]
            budget = hit["budget"]
            self.assertIn(budget, range(1, 5))
            for script in scripts[: budget - 1]:
                earlier = loan.witnesses(n, expiry, policy, script)
                self.assertNotIn(title, loan.merge(earlier, classes))
            self.assertEqual(hit["script"], scripts[budget - 1])
            self.assertTrue(hit["script"].startswith(hit["prefix"]))
            self.assertEqual(loan.merge([hit["switch"]], classes), {title})
            trace = loan.witnesses(n, expiry, policy, hit["script"])[hit["switch"]]
            self.assertEqual(hit["prefix"], trace["prefix"])
            self.assertEqual(hit["observed"][:-1], hit["other"][:-1])
            self.assertNotEqual(hit["observed"][-1], hit["other"][-1])
            for side in ("observed", "other"):
                self.assertEqual("".join(e["action"] for e in hit[side]), hit["prefix"])
                self.assertTrue(all("claims" not in e for e in hit[side]))
        self.assertFalse(expected)

    def test_merged_title_and_first_not_shortest_across_scripts(self):
        first = queue_curves._first_witnesses(
            1,
            False,
            loan.VERSIONS["shared"],
            ["++A+aA", "A+aAAA", "++ABaA", "ABaAAA"],
            self.case["classes"],
        )
        self.assertEqual(
            {k: (v["budget"], v["prefix"]) for k, v in first.items()},
            {"distinct": (1, "++A+a"), "empty": (3, "++ABa")},
        )

    def test_missing_case(self):
        self.archive["cases"].pop()
        with self.assertRaisesRegex(ValueError, "missing"):
            queue_curves._replay(self.archive)

    def test_duplicate_replacing_another_plan(self):
        plans = self.case["plans"]
        plans[-1] = plans[0]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            queue_curves._replay(self.archive)

    def test_missing_plan(self):
        self.case["plans"].pop()
        with self.assertRaisesRegex(ValueError, "missing"):
            queue_curves._replay(self.archive)

    def test_missing_policy(self):
        del self.case["plans"][0]["loan"]
        with self.assertRaisesRegex(ValueError, "missing paired policy"):
            queue_curves._replay(self.archive)

    def test_incomplete_script_budget(self):
        self.case["plans"][0]["scripts"].pop()
        with self.assertRaisesRegex(ValueError, "bad script"):
            queue_curves._replay(self.archive)

    def test_wrong_title_same_count(self):
        self.case["plans"][0]["shared"]["fresh"] = ["consume"]
        with self.assertRaisesRegex(ValueError, "titles"):
            queue_curves._replay(self.archive)

    def test_wrong_credit(self):
        self.case["credited"] = []
        with self.assertRaisesRegex(ValueError, "credited"):
            queue_curves._replay(self.archive)

    def test_wrong_total(self):
        self.archive["summary"]["random"]["loan_fresh"] += 1
        with self.assertRaisesRegex(ValueError, "totals"):
            queue_curves._replay(self.archive)
