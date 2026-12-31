import json
import unittest

from continuous.fixtures import build


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.fixtures = build()

    def test_deterministic_json(self):
        self.assertEqual(set(self.fixtures), {"facilities", "expenses", "queue"})
        self.assertEqual(json.loads(json.dumps(self.fixtures)), build())

    def test_paired_histories(self):
        for family, fixture in self.fixtures.items():
            self.assertTrue(fixture["scope"])
            for kind in ("positive", "negative", "protected"):
                case = fixture[kind]
                for policy in ("exposed", "guarded"):
                    with self.subTest(family=family, kind=kind, policy=policy):
                        run = case[policy]
                        actions = [e["action"] for e in run["trace"]]
                        self.assertEqual(actions, case["history"])
                        expected = kind == "positive" and policy == "exposed"
                        self.assertEqual(run["outcome"]["violation"], expected)
                        if kind == "protected":
                            self.assertTrue(run["outcome"]["completed"])
            control = fixture["negative"]
            self.assertEqual(control["exposed"], control["guarded"])

    def test_advice_lost_on_withdrawal(self):
        cases = self.fixtures["facilities"]
        for policy in ("exposed", "guarded"):
            ask, withdraw, apply = cases["positive"][policy]["trace"][-3:]
            self.assertTrue(ask["waiting"])
            self.assertIsNone(ask["bed"])
            self.assertEqual(ask["reply"], "free")
            self.assertFalse(withdraw["waiting"])
            self.assertEqual(withdraw["bed"], "other" if policy == "exposed" else None)
            occupant = "other" if policy == "exposed" else "patient"
            self.assertEqual(apply["bed"], occupant)
            for kind in ("negative", "protected"):
                trace = cases[kind][policy]["trace"]
                self.assertIn("free", [e["reply"] for e in trace])
                self.assertEqual(trace[-1]["bed"], "patient")

    def test_same_balance_different_debt(self):
        cases = self.fixtures["expenses"]
        for policy in ("exposed", "guarded"):
            _, proposed, waived, replacement, final = cases["positive"][policy]["trace"]
            self.assertEqual(waived["balance"], 0)
            self.assertNotEqual(proposed["debt"], replacement["debt"])
            self.assertEqual(
                replacement["proposal"], [proposed["debt"], replacement["balance"]]
            )
            self.assertEqual(final["balance"], 0 if policy == "exposed" else 10)
            self.assertEqual(cases["negative"][policy]["trace"][-1]["reply"], "refused")
            self.assertEqual(cases["protected"][policy]["trace"][-1]["balance"], 0)

    def test_claims_not_delivery_count(self):
        cases = self.fixtures["queue"]
        for policy in ("exposed", "guarded"):
            take, undo, retake = cases["positive"][policy]["trace"]
            self.assertEqual((take["reply"], retake["reply"]), (1, 1))
            self.assertEqual(undo["contents"], [1, 2])
            expected = [["A", 1], ["B", 1]] if policy == "exposed" else [["B", 1]]
            self.assertEqual(retake["claims"], expected)
            self.assertEqual(cases["negative"][policy]["trace"][-1]["reply"], 2)
            workflow = cases["protected"][policy]["trace"]
            self.assertEqual([e["reply"] for e in workflow], [1, "ok", 1])


if __name__ == "__main__":
    unittest.main()
