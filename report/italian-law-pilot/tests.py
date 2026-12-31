"""Offline checks for the pilot, including source, fact and revision controls."""
import json
from itertools import product
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import replay as p

CHECK_LEAN = "--lean-negative" in sys.argv
if CHECK_LEAN:
    sys.argv.remove("--lean-negative")


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = p.build()

    def test_population(self):
        self.assertEqual(self.report["counts"], dict(
            all_response_tables=36, controls=9, controls_plus_old_limit=6,
            different_case_only=3, both_locations=1))
        self.assertEqual(len(set(p.MODELS)), len(p.ROWS))
        self.assertFalse(any(f[p.OLD] and f[p.PROPOSAL] for f in p.ROWS.values()))

    def test_separation_and_shared_limit(self):
        result = self.report["comparisons"]
        self.assertEqual(result["disagreements"], ["different_spouses"])
        self.assertEqual(result["shared_failures_of_proposed_test"], ["same_spouses"])
        refinement = result["refinement_against_either_old_table"]
        self.assertTrue(refinement["original_dispute"]["preservation"])
        self.assertTrue(refinement["retained_controls"]["preservation"])
        self.assertFalse(refinement["all_inputs"]["preservation"])

    def test_structural_nonidentification(self):
        self.assertEqual(p.ORIGINAL.rule(), p.historical("restrictive"))
        self.assertEqual(p.NARROW.rule(), p.Rule(1, 1, False, False))
        self.assertEqual(p.DISPOSITION.rule(), p.historical("individual"))
        self.assertEqual(p.DISPOSITION.rule().answers(), p.OVERRIDE.rule().answers())
        edits = self.report["clause_edits"]
        self.assertEqual(len(edits), 8)
        matches = [e for e in edits if e["passes_comparison"]]
        self.assertEqual(len(matches), 3)
        self.assertEqual([e for e in matches if e["special"] != "either_two"],
                         [e for e in matches if e["matches_operative_points"]])
        self.assertEqual(sum(e["matches_operative_points"] for e in edits), 1)
        self.assertEqual(min(len(e["changed_fields"]) for e in matches), 1)
        self.assertEqual(next(len(e["changed_fields"]) for e in matches
                              if e["matches_operative_points"]), 2)

    def test_reason_is_an_external_premise(self):
        checks = self.report["checks"]
        self.assertEqual({name for name, result in checks.items() if result["decision"] == "accept"},
                         {"after_ruling", "generic_gate_if_given_a_principle"})
        self.assertEqual(checks["after_ruling"]["facts"], checks["same_outcomes_wrong_edit"]["facts"])
        self.assertEqual(checks["after_ruling"]["outcomes"], checks["same_outcomes_wrong_edit"]["outcomes"])
        self.assertEqual(checks["same_outcomes_wrong_edit"]["checks"],
                         {**checks["after_ruling"]["checks"], "justification": False})
        self.assertFalse(checks["missing_replay"]["checks"]["productivity"])
        self.assertFalse(checks["append_to_old"]["checks"]["consistency"])

    def test_all_authority_and_replay_combinations(self):
        for source, edit, cap, replay in product((*p.SOURCES, None, "unknown"),
                                                (p.OVERRIDE, p.DISPOSITION), (True, False), (True, False)):
            test = p.evaluate(source, clauses=edit, keep_ceiling=cap, replay=replay)
            valid = source == "judgment209" and edit == p.DISPOSITION
            self.assertEqual(test["decision"], "accept" if valid and not cap and replay else "defer")
            self.assertEqual(p.revisions(source, edit)["replace"]["status"] == "admissible", valid)
        self.assertEqual([k for k, v in self.report["authority_controls"].items()
                          if v["authorized_change"]], ["after_ruling"])

    def test_update_does_not_spread(self):
        versions = self.report["knowledge_snapshots"]
        self.assertEqual([v["imu_replaced_here"] for v in versions], [False, False, True, False, False])
        self.assertEqual([v["imu_active"] for v in versions],
                         [[p.FIXED, p.OLD]] * 2 + [[p.FIXED, p.PROPOSAL]] * 3)
        self.assertEqual(p.disposition_for("ici", "judgment209"), "unrelated")
        self.assertEqual(p.disposition_for("ici", "judgment112"), "revise")
        self.assertEqual(p.disposition_for("imu", "order94"), "question")
        inventory = self.report["inventory_control"]
        self.assertTrue(inventory["change_detected"])
        self.assertEqual(inventory["disposition"], "uphold")
        self.assertFalse(inventory["authorized_to_equalize_years"])

    def test_unknown_fact_is_not_a_denial(self):
        self.assertEqual(p.possible_counts(True, None), [1, 2])
        self.assertEqual(p.possible_counts(False, None), [1])
        self.assertEqual(p.possible_counts(True, True), [2])
        self.assertEqual(p.possible_counts(None, False), [1])
        self.assertEqual(p.possible_counts(None, None), [1, 2])

    def test_tags_do_not_launder_a_principle(self):
        events = self.report["tags"]
        claims = {e["id"]: e for e in events if e["kind"] == "claim"}
        for claim in claims.values():
            if claim["origin"] == "stated":
                self.assertIn(claim["text"], events[0]["text"])
        self.assertEqual(claims["compare"]["role"], "undetermined")
        self.assertEqual(claims["tension"]["origin"], "derived")
        self.assertIn("assumed", claims["tension"]["sources"])
        self.assertEqual(claims[p.PROPOSAL]["origin"], "interpreted")

    def test_unsupported_inputs_fail(self):
        for operation in (lambda: p.possible_counts("unknown", False),
                          lambda: p.Rule(True, 2, False, False),
                          lambda: p.Rule(-1, 1, False, False),
                          lambda: p.reconstruct("unseen", "same", True),
                          lambda: p.Clauses(False, "invented"),
                          lambda: p.evaluate("judgment209", keep_ceiling=False, clauses=p.NARROW)):
            with self.assertRaises(ValueError):
                operation()

    def test_card_has_no_explicit_answer_or_court_identifiers(self):
        card = json.loads((HERE / "discovery_input.json").read_text())
        self.assertEqual(len(card["material"]), 3)
        text = json.dumps(card, ensure_ascii=False).lower()
        for word in ("209/2022", "94/2022", "corte", "napoli", "coniug", "matrimonio", "sentenza"):
            self.assertNotIn(word, text)

    def test_evidence_if_bundled(self):
        folder = HERE / "evidence"
        if folder.is_dir():
            self.assertEqual(json.loads((folder/"results.json").read_text()),
                             json.loads(json.dumps(self.report)))
            self.assertEqual((folder/"Review.lean").read_text(), p.certificate(self.report))
            self.assertIn("Residence.authorize_edit", json.loads((folder/"axioms.json").read_text()))

    @unittest.skipUnless(CHECK_LEAN, "optional countercheck, requires Lean under the build limiter")
    def test_lean_refuses_a_mislabeled_order(self):
        # Flip the order's label and report a matching decision. The Lean policy stays fixed.
        bad = p.build()
        bad["source_scope"]["imu"]["order94"] = "revise"
        case = bad["checks"]["order_only"]
        case["checks"]["justification"] = True
        case["decision"] = "accept"
        with self.assertRaises(subprocess.CalledProcessError) as error:
            p.compile_lean(p.certificate(bad))
        compiler_output = error.exception.stdout + error.exception.stderr
        self.assertIn("error:", compiler_output)
        self.assertIn("decide", compiler_output)
        self.assertIn("false", compiler_output)


if __name__ == "__main__":
    unittest.main(verbosity=2)
