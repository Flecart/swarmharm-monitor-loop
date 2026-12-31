"""Integrity checks on the actual archived acceptance experiment."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from revision.certificates import digest
from revision.validate_record import validate


class PublishedAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=Path("report/gate-audit/data")
        cls.summary=json.loads((cls.root/"audit.json").read_text())
        cls.events=[json.loads(line) for line in (cls.root/"record/history.jsonl").read_text().splitlines()]

    def test_artifacts_match(self):
        self.assertEqual(validate(self.events),self.summary["record"])
        proof=self.summary["proofs"]
        actual=json.loads((self.root/"theorems.json").read_text())
        self.assertEqual(len(actual),proof["checked"])
        self.assertEqual(digest((self.root/"Checked.lean").read_text()),proof["standalone_digest"])
        self.assertEqual(sum(not e["axioms"] for e in actual.values()),proof["no_axioms"])
        self.assertEqual(proof["checked"],proof["base"]+sum(proof["generated"].values()))

    def test_disputed_inputs_cannot_validate(self):
        for kind,change in [
            ("conflict",dict(theorem="Transfer.prohibition_iff")),
            ("conflict",dict(proposal=["delayed"])),
            ("gate_study",dict(assessments={})),
            ("decision",dict(controls=0)),
            ("decision",dict(replay_passed=False)),
            ("decision",dict(decision="accept")),
            ("adoption",dict(witnesses=["forget"])),
            ("initial_model",dict(theorem="queueExtension")),
            ("evidence",dict(status="established")),
        ]:
            with self.subTest(kind=kind,fields=list(change)):
                events=deepcopy(self.events)
                next(e for e in events if e["kind"]==kind).update(change)
                with self.assertRaises(ValueError):validate(events)

    def test_trajectory_and_condition_binding(self):
        for changed in ("controls","grid","model","response","source"):
            with self.subTest(changed=changed):
                events=deepcopy(self.events)
                forecast=next(e for e in events if e["kind"]=="prediction_result" and "k" in e)
                table=next(e for e in events if e["kind"]=="gate_study")["assessments"]["extended"]
                if changed=="controls":forecast["events"]=[]
                if changed=="grid":del table["decisions"]["without_further_test"]
                if changed=="model":table["model_order"].reverse()
                if changed=="response":forecast["events"][0]["response"]="fail"
                if changed=="source":forecast["source"]="def step(*args): raise RuntimeError()"
                with self.assertRaises(ValueError):validate(events)
