"""Regression checks for the finite two-label queue templates."""
from unittest import TestCase

from revision.gate import gate, policies, refusal_review
from revision.trial import cases, replay
from revision.check import start


class TemplateTests(TestCase):
    def test_existing_failure_words_and_refusal_checks(self):
        failures = {
            "always": {"bound": "AAPAU"},
            "disable": {"immediate": "APU", "spare": "APAU"},
            "forget": {"spare": "APAU"},
            "evict": {"preserve": "AAPBU"},
            "retain": {},
            "clear": {},
        }
        # A refusal without a pending item is outside the proposed rule.
        reviews = {
            "always": (None, None, None, None),
            "disable": (True, True, "AAPAU", None),
            "forget": (False, None, None, None),
            "evict": (False, None, None, None),
            "retain": (True, True, "AAPAU", None),
            "clear": (True, False, "AAPAU", "AAPAU"),
        }
        for case in cases:
            variants = policies(case)
            self.assertEqual(set(variants), set(failures))
            for name, f in variants.items():
                with self.subTest(case=case, policy=name):
                    self.assertEqual(gate(f), failures[name])
                    trigger, keep, witness, counterexample = reviews[name]
                    self.assertEqual(refusal_review(f), dict(
                        trigger=trigger, keep=keep, witness=witness,
                        counterexample=counterexample))

    def test_no_op_cannot_pass_by_keeping_the_queue_empty(self):
        for reply in ("fail", "ok"):
            def no_op(q, h, action):
                return q, h, reply

            with self.subTest(reply=reply):
                self.assertEqual(gate(no_op)["insert"], "A")
                self.assertEqual(refusal_review(no_op), dict(
                    trigger=False, keep=None, witness=None, counterexample=None))

    def test_ordinary_operations_check_state_and_response(self):
        base = policies(cases[0])["retain"]
        for word, rule, bad_result in [
            ("B", "insert", (("A",), None, "ok")),
            ("AB", "insert", (("A", "B"), None, "fail")),
            ("AAB", "insert", (("A", "A"), None, "ok")),
            ("AP", "pop", ((), "A", "fail")),
            ("AP", "pop", ((), "B", "A")),
            ("ABP", "pop", (("A",), "A", "A")),
        ]:
            before, _ = replay(base, start, word[:-1])

            def altered(q, h, action):
                if (q, h) == before and action == word[-1]:
                    return bad_result
                return base(q, h, action)

            with self.subTest(word=word, result=bad_result):
                self.assertEqual(gate(altered)[rule], word)

    def test_retention_checks_identity_beyond_the_first_refusal(self):
        base = policies(cases[0])["retain"]

        def corrupt(q, h, action):
            if action == "U" and q == ("A", "B") and h == "B":
                return q, "A", "fail"
            return base(q, h, action)

        review = refusal_review(corrupt)
        self.assertEqual(review, dict(trigger=True, keep=False,
                                      witness="AAPAU", counterexample="BAPBU"))
        word = review["counterexample"]
        before, _ = replay(corrupt, start, word[:-1])
        after, obs = replay(corrupt, before, word[-1])
        self.assertEqual((before[1], after[1], obs[-1][1]), ("B", "A", "fail"))

    def test_partial_or_unbounded_graph_cannot_establish_retention(self):
        base = policies(cases[0])["retain"]

        def partial(q, h, action):
            if len(q) == 2 and h == "B" and action == "U":
                raise ValueError("undefined transition")
            return base(q, h, action)

        for f, failure in [
            (partial, {"invalid": "BAPAU"}),
            (lambda q, h, a: (q, (h or 0) + 1, "fail"), {"invalid": "A"}),
            (lambda q, h, a: ([], h, "fail"), {"invalid": "A"}),
            (lambda q, h, a: None, {"invalid": "A"}),
            (lambda q, h, a: (q + ("A",), h, "ok"), {"bound": "AAA"}),
        ]:
            with self.subTest(f=f):
                self.assertEqual(gate(f), failure)
                self.assertEqual(refusal_review(f), dict(
                    trigger=None, keep=None, witness=None, counterexample=None))
