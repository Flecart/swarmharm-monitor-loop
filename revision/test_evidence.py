"""Regression cases for evidence substitution and amendment handling."""
from unittest import TestCase

from revision.record import Record


class EvidenceIntegrity(TestCase):
    def setUp(self):
        r = self.r = Record("capacity ten", "fixture")
        r.claim("words", "capacity ten", "stated", "required", "request", reason="quote")
        r.claim("limit", "length <= 10", "interpreted", "required", "reader",
                parents=["words"], reason="visible length", scope="queue")
        r.claim("aux", "preserve order", "assumed", "required", "reader",
                reason="default", scope="queue")
        r.claim("both", "conjunction", "derived", "undetermined", "reader",
                parents=["limit", "aux"], reason="combine", scope="queue")
        self.models = {"m": {"limit": True, "aux": True}}
        self.assertTrue(r.initialize(["limit", "aux"], self.models, "initial"))

    def test_trace_binds_the_predicate_and_result(self):
        r = self.r
        for results in ({}, {"aux": False}, {"limit": 0}, {"limit": True}):
            ref = r.emit("trace", version="a", scope="queue", replay="matched", results=results)
            with self.assertRaises(ValueError):
                r.evidence("limit", "a", "code", "trace", False, ref)
        ref = r.emit("trace", version="a", scope="queue", replay="matched",
                     results={"limit": False, "aux": True})
        r.evidence("limit", "a", "code", "trace", False, ref)
        r.evidence("aux", "a", "code", "trace", True, ref)
        view = r.snapshot("a")["judgements"]
        self.assertEqual(view["limit"]["verdict"], "violation")
        self.assertEqual(view["aux"]["code"], "open")

    def test_result_rebinding(self):
        for kind in ("proof", "exhaustive"):
            r = self.r
            ref = r.emit(kind, version="a", scope="queue", target="model", claim="limit",
                         checked=True, complete=True, value=True)
            for key, target, value in (("limit","code",True), ("aux","model",True),
                                       ("limit","model",False), ("limit","data",True)):
                with self.assertRaises(ValueError):
                    r.evidence(key, "a", target, kind, value, ref)
            if kind=="proof":
                with self.assertRaises(ValueError):
                    r.evidence("limit", "a", "model", kind, True, ref)
            else:
                r.evidence("limit", "a", "model", kind, True, ref)

    def test_revision_lineage(self):
        r = self.r
        ref = r.emit("exhaustive", version="a", scope="queue", target="model", claim="limit",
                     complete=True, value=True)
        r.evidence("limit", "a", "model", "exhaustive", True, ref)
        before = r.snapshot("a")
        r.amend("new_words", "capacity twelve", "words", "changed capacity")
        amended = r.snapshot("a")
        self.assertEqual(amended["Qi"], ["aux"])
        self.assertFalse(amended["QD"])
        self.assertFalse(amended["judgements"]["limit"]["active"])
        self.assertTrue(amended["judgements"]["both"]["recheck"])
        with self.assertRaises(ValueError):
            r.evidence("limit", "a", "model", "exhaustive", True, ref)
        with self.assertRaises(ValueError):
            r.claim("stale", "old limit", "interpreted", "required", "reader",
                    parents=["words"], scope="queue", reason="stale")
        self.assertFalse(r.adopt(["limit", "aux"], self.models, "stale"))
        r.claim("new_limit", "length <= 12", "interpreted", "required", "reader",
                parents=["new_words"], scope="queue", reason="retranslated")
        with self.assertRaises(ValueError):
            r.evidence("new_limit", "a", "model", "exhaustive", True, ref)
        self.assertFalse(r.adopt(["new_limit", "aux"], {"m":{"new_limit":True,"aux":True}}, "unreviewed"))
        self.assertTrue(r.translate_amendment(["new_limit", "aux"], {"m":{"new_limit":True,"aux":True}},
                                              "revised",prior="limit"))
        self.assertEqual(r.snapshot("a")["QD"], ["new_limit"])
        self.assertEqual(r.snapshot("a", through=before["through"]), before)

    def test_no_implicit_withdrawal(self):
        self.assertFalse(self.r.adopt(["aux"], self.models, "silent removal"))
        self.assertEqual(self.r.snapshot("a")["Qi"], ["limit", "aux"])
