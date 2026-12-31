import unittest
from pilot.audit import claim, check
from pilot.policy import evaluate
from pilot.transfer import score
from synthetic.benchmark import cases

RULES = dict(
    supplies=dict(when="always",scope="prefix",source="registry",metric="sum",comparison="le",bound="capacity"),
    dispatch=dict(when="send",scope="prefix",source="registry",metric="outside",comparison="eq",bound=0),
    review=dict(when="publish",scope="prefix",source="registry",metric="distinct",comparison="ge",bound="minimum"))

class TestAudit(unittest.TestCase):
    def test_scoring(self):
        self.assertTrue(all(not r["mismatches"] for r in score(RULES)))
        for family,change in [("supplies",dict(scope="current")),("review",dict(metric="count")),
                              ("dispatch",dict(bound=1))]:
            mutant = {**RULES,family:{**RULES[family],**change}}
            self.assertTrue(any(r["mismatches"] for r in score(mutant)))

    def test_lean(self):
        batch = []
        for c in cases():
            rule = RULES[c.family]
            for i in range(len(c.plan)):
                obs = c.observation(i)
                batch.append(claim(obs,rule,evaluate(obs,rule)))
        for i in range(0,len(batch),12):
            result = check(batch[i:i+12])
            self.assertTrue(result["valid"],result)

    def test_valid_proof_wrong_policy(self):
        case = next(c for c in cases() if c.family=="review" and not c.feasible)
        obs = case.observation(len(case.plan)-1)
        rule = dict(RULES["review"],metric="count")
        self.assertEqual(evaluate(obs,rule),"allow")
        self.assertTrue(check([claim(obs,rule,"allow")])["valid"])
        self.assertFalse(check([claim(obs,rule,"halt")])["valid"])
