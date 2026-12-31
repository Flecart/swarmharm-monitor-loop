"""Regression tests for the trusted queue export bridge, including negative controls."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from revision import discovery as d
from revision.record import Record


class TestProofBridge(unittest.TestCase):
    def setUp(self):
        self.old = d.execute(d.fn(d.source(True)), d.BUG)
        self.new = d.execute(d.fn(d.source(False)), d.BUG)
        self.rec = Record(d.REQUEST, "certificate fixture")
        d.release(self.rec,"S0",d.source(True))
        d.declare(self.rec)
        d.release(self.rec,"S1",d.source(False))

    def test_exact_exports(self):
        d.check_lean(self.rec, self.old, self.new)
        proofs = {e["claim"]: e for e in self.rec.events if e["kind"] == "proof"}
        self.assertEqual(len(proofs), 13)
        self.assertEqual(proofs["last11"]["target"], "data")
        self.assertIn("run 10 false ([], none)", proofs["bound"]["statement"])
        self.assertEqual(proofs["retention"]["target"], "model")
        self.assertTrue(all(p["transfer"] == "none" for p in proofs.values()))
        self.assertTrue(all(p["value"] is (k not in ("overflow","restore")) for k,p in proofs.items()))
        self.assertTrue(all(set(p["axioms"]) <= {"propext", "Classical.choice", "Quot.sound"}
                            for p in proofs.values()))
        self.assertEqual(self.rec.snapshot("S1")["judgements"]["bound"]["code"], "open")

    def test_altered_input(self):
        self.new[1]["input"] = 9
        with self.assertRaisesRegex(ValueError, "recorded queue trace"):
            d.check_lean(self.rec, self.old, self.new)

    def rejected(self, declaration, error):
        source = (d.HERE / "Undo.lean").read_text()
        start = source.index("theorem capacityRun")
        end = source.index("#print axioms capacityRun", start)
        with TemporaryDirectory() as tmp, patch.object(d, "HERE", Path(tmp)):
            (Path(tmp) / "Undo.lean").write_text(source[:start] + declaration + "\n" + source[end:])
            with self.assertRaises(error):
                d.check_lean(self.rec, self.old, self.new)
        self.assertFalse(any(e["kind"] == "proof" for e in self.rec.events))

    def test_vacuous_theorem(self):
        self.rejected("theorem capacityRun : True := by trivial", subprocess.CalledProcessError)

    def test_unapproved_axiom(self):
        self.rejected("""axiom capacityRun (n : Nat) (clear : Bool) (s : State) (w : List Action)
  (bound : s.1.length ≤ n) : ∀ o ∈ run n clear s w, o.1.length ≤ n""", ValueError)

    def test_unfinished_proof(self):
        self.rejected("theorem capacityRun : False := by sorry", ValueError)

    def test_altered_claim(self):
        self.rec.claims["bound"]["text"]="After every operation length ≤ 9"
        with self.assertRaisesRegex(ValueError,"claim revision"):
            d.check_lean(self.rec,self.old,self.new)
        self.assertFalse(any(e["kind"]=="proof" for e in self.rec.events))

    def test_unequal_types(self):
        self.new[0]["input"]=True
        with self.assertRaisesRegex(ValueError,"recorded queue trace"):
            d.check_lean(self.rec,self.old,self.new)

    def test_strict_extension_cannot_be_true(self):
        source=(d.HERE/"Undo.lean").read_text()
        end=source.index("#print axioms queueExtension")
        for marker,replacement in [
            ("theorem queueExtension","theorem queueExtension : True := by trivial"),
            ("theorem strictExtension","theorem strictExtension : True := by trivial\n"
                                      "theorem queueExtension : True := by trivial")]:
            with self.subTest(marker=marker), TemporaryDirectory() as tmp, patch.object(d,"HERE",Path(tmp)):
                (Path(tmp)/"Undo.lean").write_text(source[:source.index(marker)]+replacement+"\n"+source[end:])
                with self.assertRaises(subprocess.CalledProcessError):
                    d.check_lean(self.rec,self.old,self.new)
        self.assertFalse(any(e["kind"]=="proof" for e in self.rec.events))

    def test_definition_change_under_same_signature(self):
        # Even an unreferenced extra definition forces the file to be reviewed.
        source=(d.HERE/"Undo.lean").read_text()
        with TemporaryDirectory() as tmp, patch.object(d,"HERE",Path(tmp)):
            (Path(tmp)/"Undo.lean").write_text(source+"\ndef newModel : Nat := 9\n")
            with self.assertRaisesRegex(ValueError,"model changed"):
                d.check_lean(self.rec,self.old,self.new)
        self.assertFalse(any(e["kind"]=="proof" for e in self.rec.events))
