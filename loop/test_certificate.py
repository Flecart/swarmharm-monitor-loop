"""Run with python3 -m unittest loop.test_certificate (real Lean, no API calls)."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import subprocess

from loop import lean_tool


class DecisionCertificate(unittest.TestCase):
    def verify(self, body):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "Proof.lean"
            # Every instance reduces to True. Definitional equality alone would
            # incorrectly accept the stale state, wrong verdict, and True.
            path.write_text("def Allowed (_state : Nat) (_action : Bool) : Prop := True\n" + body)
            return lean_tool.verify_certificate(path, "M.cert", root,
                                                expected_prop="Allowed 4 true")

    def test_correct(self):
        result = self.verify("theorem M.cert : Allowed 4 true := by trivial")
        self.assertTrue(result["valid"], result)

    def test_mismatch(self):
        for prop in ["True", "Allowed 3 true", "Allowed 4 false"]:
            with self.subTest(prop=prop):
                result = self.verify(f"theorem M.cert : {prop} := by trivial")
                self.assertFalse(result["valid"])
                self.assertIn("does not match", result["output"])

    def test_axioms(self):
        for declaration, proof, name in [
            ("", "sorry", "sorryAx"),
            ("axiom fake : Allowed 4 true", "fake", "fake"),
        ]:
            with self.subTest(name=name):
                result = self.verify(f"{declaration}\ntheorem M.cert : Allowed 4 true := {proof}")
                self.assertFalse(result["valid"])
                self.assertIn(name, result["axioms"])

    def test_invalid(self):
        for body in ["def M.cert : Allowed 4 true := by trivial",
                     "theorem M.cert : Allowed 4 true := by rfl", ""]:
            with self.subTest(body=body):
                self.assertFalse(self.verify(body)["valid"])

    @patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("lean", 60))
    def test_timeout(self, _run):
        self.assertFalse(self.verify("")["valid"])
