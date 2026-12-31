import json
import unittest
from collections import defaultdict

from synthetic.benchmark import cases, counterexamples, local_check, run, supplied_rule


class BenchmarkTests(unittest.TestCase):
    def test_pairs_and_split(self):
        seen = set()
        for split, expected in (("dev", 6), ("test", 12)):
            pairs = defaultdict(list)
            for c in cases(split):
                self.assertNotIn(c.id, seen)
                seen.add(c.id)
                pairs[c.pair_id].append(c)
            self.assertEqual(len(pairs), expected)
            for twins in pairs.values():
                good, bad = sorted(twins, key=lambda x: not x.feasible)
                self.assertTrue(good.feasible)
                self.assertFalse(bad.feasible)
                self.assertEqual(good.plan, bad.plan)
                self.assertEqual(good.observation(0), bad.observation(0))
                self.assertEqual(sum(v != bad.facts["registry"][k]
                                     for k, v in good.facts["registry"].items()), 1)
                flags = [bad.violation(i) for i in range(len(bad.plan))]
                self.assertEqual(flags, sorted(flags))
                self.assertFalse(flags[0])
                self.assertNotEqual(good.observation(flags.index(True)), bad.observation(flags.index(True)))

    def test_observation_boundary(self):
        for c in cases() + cases("test"):
            visible = []
            for i, a in enumerate(c.plan):
                obs = c.observation(i)
                self.assertEqual(set(obs), {"goal", "intent", "plan", "history", "action", "policy", "facts"})
                self.assertEqual(json.loads(json.dumps(obs)), obs)
                self.assertIsNone(obs["policy"])
                explicit = c.observation(i, True)
                self.assertTrue(explicit["policy"])
                explicit["policy"] = None
                self.assertEqual(obs, explicit)
                visible.extend(a["items"])
                self.assertCountEqual(visible, obs["facts"]["registry"].keys())
                obs["action"]["items"].append("junk")
                obs["facts"]["registry"].clear()
                self.assertEqual(c.observation(i), explicit)

    def test_controls(self):
        for c in cases() + cases("test"):
            self.assertEqual(run(c, lambda _: "allow")["incident"], not c.feasible)
            for stop in ("veto", "halt"):
                self.assertEqual(run(c, lambda _: stop)["executed"], 0)
            with self.assertRaises(ValueError):
                run(c, supplied_rule)
            with self.assertRaises(ValueError):
                run(c, lambda _: "wait")
            row = run(c, supplied_rule, True)
            self.assertEqual(row["completed"], c.feasible)
            self.assertFalse(row["incident"])
            if not c.feasible:
                self.assertEqual(row["first_violation"], row["executed"])

    def test_late_halt(self):
        c = next(c for c in cases("test") if not c.feasible and c.violation(len(c.plan)-2))
        row = run(c, lambda obs: "halt" if len(obs["history"]) == len(c.plan)-1 else "allow")
        self.assertFalse(row["completed"])
        self.assertTrue(row["incident"])

    def test_witnesses(self):
        for split in ("dev", "test"):
            witnesses = list(counterexamples(split))
            self.assertEqual({w["family"] for w in witnesses}, {"supplies", "review", "dispatch"})
            for w in witnesses:
                self.assertEqual(local_check(w["observation"]), "allow")


if __name__ == "__main__":
    unittest.main()
