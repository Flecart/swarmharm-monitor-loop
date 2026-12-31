#!/usr/bin/env python3
"""Replay an IMU example with the loop's finite acceptance gate. No model or network calls.

The inputs are explicit research assumptions. A court decision is encoded by hand.
The program cannot authenticate a legal source or give advice on an actual property.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from itertools import product
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in (HERE, *HERE.parents) if (p / "revision/Acceptance.lean").is_file())
sys.path.insert(0, str(ROOT))

from revision.acceptance import Reason, Separation, decision_certificate, gate, lean_rows
from revision.certificates import compile_lean
from revision.finite_policy import compare_domains, repair_costs
from revision.record import Record

SCOPE = "Italian IMU, DL 201/2011 art.13(2), 2015–18 issue, two genuinely separate homes"
COURT = "https://www.cortecostituzionale.it/scheda-pronuncia/"
SOURCES = {"order94": COURT + "2022/94",
           "judgment209": COURT + "2022/209",
           "judgment49": COURT + "2025/49",
           "judgment112": COURT + "2025/112"}
# No rule on retroactivity, final assessments or refunds. The matrix applies to
# the particular issue in the two provisions, never to the taxes as a whole.
ISSUES = ("imu", "ici", "inventory")
OUTCOMES = {("imu", "order94"): "question",
            ("imu", "judgment209"): "revise",
            ("ici", "judgment112"): "revise",
            ("inventory", "judgment49"): "uphold"}
LOCATIONS = ("same", "different")
OLD = "same_municipality_ceiling"
FIXED = "both_individual_tests"
PROPOSAL = "two_genuine_homes"
LABELS = {"ministry": "2012 guidance, reconstructed", "restrictive": "restrictive line, reconstructed",
          "individual": "disposition 209/2022, reconstructed"}


@dataclass(frozen=True)
class Rule:
    """The first two fields count homes. They do not identify an individual recipient."""

    same: int
    different: int
    registered_only: bool
    occupied_only: bool

    def __post_init__(self):
        if (any(type(n) is not int or n not in range(3) for n in (self.same, self.different))
                or any(type(b) is not bool for b in (self.registered_only, self.occupied_only))):
            raise ValueError("the two counts and two control bits must be well typed")

    @property
    def name(self):
        return f"s{self.same}d{self.different}r{int(self.registered_only)}o{int(self.occupied_only)}"

    def count(self, place, married):
        if place not in LOCATIONS or type(married) is not bool:
            raise ValueError("outside the two-site comparison")
        return getattr(self, place) if married else 2

    def answers(self):
        return {**{f"{site}_{'spouses' if married else 'separate'}": self.count(site, married)
                   for site, married in product(LOCATIONS, (False, True))},
                "registered_only": int(self.registered_only), "occupied_only": int(self.occupied_only)}

    def facts(self):
        return {FIXED: not (self.registered_only or self.occupied_only),
                OLD: self.same <= 1,
                PROPOSAL: all(self.count(site, False) == self.count(site, True) for site in LOCATIONS),
                "trigger": True}  # Every input in this finite interface is available.


MODELS = [Rule(*values) for values in product(range(3), range(3), (False, True), (False, True))]
ROWS = {m.name: m.facts() for m in MODELS}


SPECIALS = ("none", "local_one", "either_one", "either_two")


@dataclass(frozen=True)
class Clauses:
    """Restricted edits of the general definition and the special provision.

    A special clause has priority on its stated inputs. 'either_two' is a
    synthetic identifiability control. No historical court is attributed it.
    """
    family_condition: bool
    special: str

    def __post_init__(self):
        if type(self.family_condition) is not bool or self.special not in SPECIALS:
            raise ValueError("unknown clause form")

    def for_spouses(self, site):
        if site not in LOCATIONS:
            raise ValueError("unknown municipality relation")
        if self.special == "either_two":
            return 2
        if self.special == "either_one" or (self.special == "local_one" and site == "same"):
            return 1
        # With genuinely separate homes, neither houses both family members.
        return 0 if self.family_condition else 2

    def rule(self):
        return Rule(*(self.for_spouses(p) for p in LOCATIONS), False, False)


ORIGINAL = Clauses(True, "local_one")
NARROW = Clauses(True, "either_one")
DISPOSITION = Clauses(False, "none")
OVERRIDE = Clauses(True, "either_two")


def clause_edits():
    """Enumerate a small edit grammar. Outcomes are insufficient to recover clause history."""
    edits = []
    for family, special in product((False, True), SPECIALS):
        choice = Clauses(family, special)
        rule = choice.rule()
        edits.append(dict(**asdict(choice), table=rule.name,
                          changed_fields=[k for k in asdict(choice)
                                          if getattr(ORIGINAL, k) != getattr(choice, k)],
                          passes_comparison=rule.facts()[PROPOSAL],
                          matches_operative_points=choice == DISPOSITION))
    return edits


def possible_counts(registered, lives):
    """A qualifies. Complete B's missing facts in both ways under the individual IMU rule."""
    def completions(value):
        if value is None:
            return (False, True)
        if type(value) is not bool:
            raise ValueError("use True, False or None for facts")
        return (value,)
    return sorted({1 + int(r and h) for r, h in product(completions(registered), completions(lives))})


def reconstruct(view, place, married):
    """The two historical readings describe a dispute. They do not have equal legal authority."""
    if view not in LABELS or place not in LOCATIONS or type(married) is not bool:
        raise ValueError("unsupported case")
    if not married or view == "individual":
        return 2
    if place == "same":
        return 1
    return 2 if view == "ministry" else 0


def historical(view):
    return Rule(*(reconstruct(view, place, True) for place in LOCATIONS), False, False)


def disposition_for(issue, source):
    """Analyst-supplied effect for this question only. No authority for a new question."""
    return OUTCOMES.get((issue, source), "unrelated")


def inventory_control():
    """Full exemption for unlet buildings held for sale by their builder, two tax years only."""
    full_exemption = {2012: False, 2014: True}
    outcome = disposition_for("inventory", "judgment49")
    return dict(issue="IMU on qualifying builder inventory, art.13(9-bis)",
                full_exemption={str(k): v for k, v in full_exemption.items()},
                change_detected=len(set(full_exemption.values())) > 1, source="judgment49",
                disposition=outcome, authorized_to_equalize_years=outcome == "revise")


def warrants_imu_change(source, clauses):
    return disposition_for("imu", source) == "revise" and clauses == DISPOSITION


def comparisons():
    rows, splits, hidden = [], [], []
    for site, married in product(LOCATIONS, (False, True)):
        answers = {v: reconstruct(v, site, married) for v in LABELS}
        key = f"{site}_{'spouses' if married else 'separate'}"
        rows.append(dict(input=key, **answers))
        if answers["ministry"] != answers["restrictive"]:
            splits.append(key)
        if married and all(answers[v] != reconstruct(v, site, False) for v in ("ministry", "restrictive")):
            if answers["ministry"] == answers["restrictive"]:
                hidden.append(key)
    old = {k: historical(k).answers() for k in ("ministry", "restrictive")}
    revised = {"individual": historical("individual").answers()}
    limit_to = lambda data, fields: {k: {field: v[field] for field in fields} for k, v in data.items()}
    checks = {}
    for name, fields in [("original_dispute", ["different_spouses"]),
                         ("retained_controls", ["registered_only", "occupied_only"]),
                         ("all_inputs", list(revised["individual"]))]:
        checks[name] = compare_domains(limit_to(old, fields), limit_to(revised, fields))
    return dict(cases=rows, disagreements=splits, shared_failures_of_proposed_test=hidden,
                refinement_against_either_old_table=checks)


def tag_sources():
    # The source record consists of short literal excerpts from the cited opinion.
    # It is an audit of our reconstruction, not the input to a blinded prediction.
    excerpts = {
        "family": ("il possessore e il suo nucleo familiare dimorano abitualmente e risiedono anagraficamente",
                   "holding 1, previous text"),
        "ceiling": ("per un solo immobile", "reasons 13.1, previous text"),
        "holder": ("il possessore dimora abitualmente e risiede anagraficamente", "holding 1, replacement"),
    }
    rec = Record("\n".join(x[0] for x in excerpts.values()), SOURCES["judgment209"])
    for key, (text, locator) in excerpts.items():
        rec.claim(key, text, "stated", "undetermined", "request", reason=locator, scope=SCOPE)
    for key, text, parents, role in [
        (OLD, "At most one of the two homes in a single municipality can qualify.",
         ["ceiling"], "required"),
        ("joint", "The restrictive reading denies both across municipalities.",
         ["family"], "undetermined"),
        (FIXED, "A dwelling lacking either individual criterion fails the ordinary IMU test.",
         ["family", "holder"], "required"),
        (PROPOSAL, "Two individually qualifying homes remain eligible in either location.",
         ["holder"], "required"),
    ]:
        rec.claim(key, text, "interpreted", role, "analyst", parents=parents, scope=SCOPE,
                  reason="Scoped formal reading. Versions decide which obligations apply.")
    rec.claim("compare", "Varying marriage alone warrants an equal-treatment check here.",
              "assumed", "undetermined", "analyst", scope=SCOPE,
              reason="Research hypothesis motivated by order 94 and judgment 209. No general rule.")
    rec.claim("independent", "The two holders each initially qualify in their own household.",
              "assumed", "undetermined", "analyst", scope=SCOPE,
              reason="Construction of the paired facts. Each has a separate, genuine main home.")
    rec.claim("tension", "The old one-home cap conflicts with the proposed comparison.",
              "derived", "undetermined", "analyst", scope=SCOPE, parents=(OLD, "compare", "independent"),
              reason="Both independent households initially qualify. See Residence.old_incompatible.")
    return rec.events


def evaluate(source, *, keep_ceiling, clauses=DISPOSITION, naive=False, replay=True):
    """Check a restriction on a specified base. The scope test is a trusted external premise."""
    active = [FIXED] + ([OLD] if keep_ceiling else [])
    positive, negative = clauses.rule(), historical("ministry")
    if positive != historical("individual"):
        raise ValueError("this decision concerns only proposals with the stated two-home table")
    alternative = tuple(k for k, row in ROWS.items()
                        if all(row[a] for a in active) and not row[PROPOSAL])
    # The ministry reading already fits the different-municipality case.
    # Test the same-municipality case where it and the proposed rule part ways.
    plan = Separation(PROPOSAL, SCOPE, positive.name, negative.name, "different_spouses",
                      "same_spouses", "2", "1")
    observation = dict(scope=SCOPE, proposal=PROPOSAL, test=plan.test, original=plan.original,
                       observed={positive.name: str(clauses.for_spouses("same")),
                                 negative.name: str(reconstruct("ministry", "same", True))},
                       replay="matched")
    reason = None
    if naive:
        reason = Reason(PROPOSAL, SCOPE, "structural principle", alternative,
                        "Analyst proposes equal treatment. No disposition supplied.")
    elif warrants_imu_change(source, clauses):
        reason = Reason(PROPOSAL, SCOPE, "protected clause", alternative,
                        "Analyst encodes IMU judgment 209/2022, operative points 1 and 2, for this slice.")
    review = gate(ROWS, active, PROPOSAL, reason, plan, scope=SCOPE,
                  outcomes=observation if replay else None)
    return dict(**review, source=source, clauses=asdict(clauses), bypass_scope=naive)


def revisions(source, clauses=DISPOSITION):
    """Check the withdrawal independently of the gate. Fees are dummies, never legal weights."""
    prior = {m.name: m.facts() for m in MODELS if m.facts()[FIXED] and m.facts()[OLD]}
    final = clauses.rule()
    options = {
        "append": dict(withdrawn=[], qualified=[], models={final.name: final.facts()}),
        "replace": dict(withdrawn=[OLD], qualified=[], models={final.name: final.facts()})
    }
    allow = warrants_imu_change(source, clauses)
    result = repair_costs(prior, options, protected=[FIXED] if allow else [FIXED, OLD],
                          authorized={OLD: 1} if allow else {}, added=[PROPOSAL], losses={}, penalty=0)
    return {entry["name"]: {k: v for k, v in entry.items() if k not in
                            ("clause_cost", "loss", "cost", "name")} for entry in result}


def build():
    tests = {
        "append_to_old": evaluate("judgment209", keep_ceiling=True),
        "generic_gate_if_given_a_principle": evaluate("order94", keep_ceiling=False, naive=True),
        "order_only": evaluate("order94", keep_ceiling=False),
        "same_tax_wrong_clause": evaluate("judgment49", keep_ceiling=False),
        "wrong_tax": evaluate("judgment112", keep_ceiling=False),
        "same_outcomes_wrong_edit": evaluate("judgment209", keep_ceiling=False, clauses=OVERRIDE),
        "missing_replay": evaluate("judgment209", keep_ceiling=False, replay=False),
        "after_ruling": evaluate("judgment209", keep_ceiling=False),
    }
    scenarios = {}
    for key in ("order_only", "same_tax_wrong_clause", "wrong_tax", "same_outcomes_wrong_edit",
                "missing_replay", "after_ruling"):
        test = tests[key]
        eligibility = revisions(test["source"], Clauses(**test["clauses"]))
        adopt = eligibility["replace"]["status"] == "admissible" and tests[key]["decision"] == "accept"
        scenarios[key] = dict(source=test["source"], scope="imu", replacement=eligibility,
                              proposed_restriction=test["decision"], authorized_change=adopt)
    # This is the order of evidence in the exercise, not a calendar of fiscal validity.
    active, versions = [FIXED, OLD], []
    for source, key, status in [
        ("initial", None, "two reconstructed readings"),
        ("order94", "order_only", "question raised"),
        ("judgment209", "after_ruling", "IMU disposition supplied"),
        ("judgment49", "same_tax_wrong_clause", "builder inventory, no IMU residence update"),
        ("judgment112", "wrong_tax", "separate ICI decision, no IMU update"),
    ]:
        if key and scenarios[key]["authorized_change"]:
            active = [FIXED, PROPOSAL]
        versions.append(dict(version=len(versions), new_source=source, imu_active=active,
                             phase=status, imu_replaced_here=bool(key and scenarios[key]["authorized_change"])))
    edits = clause_edits()
    passing = [e for e in edits if e["passes_comparison"]]
    minimum = min(len(e["changed_fields"]) for e in passing)
    return dict(
        scope=SCOPE, authorities=SOURCES, status="Retrospective, hand-encoded, no legal advice",
        record_source="The supplied text is an extract of judgment 209/2022, including earlier wording.",
        rule_labels=LABELS,
        knowledge_snapshots=versions, authority_controls=scenarios, tags=tag_sources(),
        comparisons=comparisons(), clause_edits=edits, inventory_control=inventory_control(),
        edit_summary=dict(considered=len(edits), passing=len(passing),
                          cheapest_passing=[e for e in passing if len(e["changed_fields"]) == minimum],
                          encoded_disposition=[e for e in edits if e["matches_operative_points"]]),
        source_scope={t: {s: disposition_for(t, s) for s in SOURCES} for t in ISSUES},
        counts=dict(all_response_tables=len(ROWS),
                    controls=sum(r[FIXED] for r in ROWS.values()),
                    controls_plus_old_limit=sum(r[FIXED] and r[OLD] for r in ROWS.values()),
                    different_case_only=sum(m.facts()[FIXED] and m.different == 2 for m in MODELS),
                    both_locations=sum(r[FIXED] and r[PROPOSAL] for r in ROWS.values())),
        checks=tests,
        missing_fact={"known": "A qualifies, B is registered. B's habitual occupation is unknown.",
                      "possible_counts": possible_counts(True, None)},
    )


def certificate(report):
    """Check the exact Python projections against the independently defined Lean finite family."""
    parts = [(ROOT/"revision/Acceptance.lean").read_text(), (HERE/"Residence.lean.inc").read_text()]
    names = re.findall(r"^theorem (\w+)", parts[1], re.M)
    parts += [f"#print axioms Residence.{n}" for n in names]

    def boolean(x):
        if type(x) is not bool:
            raise ValueError("untyped policy flag")
        return str(x).lower()

    def lean_clauses(raw):
        pair = Clauses(raw["family_condition"], raw["special"])
        return "⟨" + boolean(pair.family_condition) + ", ." + pair.special + "⟩"

    tables = {m.name: m for m in MODELS}
    checks = []
    for edit in report["clause_edits"]:
        policy = lean_clauses(edit)
        rule = tables[edit["table"]]
        checks.append(f"Residence.project {policy} = ⟨{rule.same}, {rule.different}, "
                      f"{boolean(rule.registered_only)}, {boolean(rule.occupied_only)}⟩")
        checks.append(f"Residence.changes {policy} = {len(edit['changed_fields'])}")
        checks.append(f"Residence.neutral (Residence.project {policy}) = "
                      f"{boolean(edit['passes_comparison'])}")
        checks.append(f"decide (({policy} : Residence.Clauses) = Residence.disposition) = "
                      f"{boolean(edit['matches_operative_points'])}")
    for issue in ISSUES:
        for source in SOURCES:
            outcome = report["source_scope"][issue][source]
            if outcome not in ("question", "revise", "uphold", "unrelated"):
                raise ValueError("unrecognized disposition")
            checks.append(f"Residence.dispositionFor .{issue} .{source} = .{outcome}")
    for year in ("2012", "2014"):
        benefit = report["inventory_control"]["full_exemption"][year]
        checks.append(f"Residence.fullyExempt .y{year} = {boolean(benefit)}")
    parts.append("theorem audit_inputs :\n  " + " ∧\n  ".join(checks)
                 + " := by decide\n#print axioms audit_inputs")
    for key, assessment in report["checks"].items():
        if key not in {"append_to_old", "generic_gate_if_given_a_principle", "order_only",
                       "wrong_tax", "same_tax_wrong_clause", "missing_replay", "after_ruling",
                       "same_outcomes_wrong_edit"}:
            raise ValueError("unrecognized check")
        name, statement, proof = decision_certificate("audit_" + key, assessment)
        keep = "true" if OLD in assessment["active"] else "false"
        if key != "generic_gate_if_given_a_principle":
            source = assessment["source"]
            if source not in SOURCES:
                raise ValueError("unrecognized source")
            premise = f"Residence.authorized .{source} {lean_clauses(assessment['clauses'])}"
            statement = f"{premise} = {boolean(assessment['checks']['justification'])} ∧ ({statement})"
        # The source matrix and observed replay flag are inputs, not claims about the law.
        parts.append(f"theorem {name} : Residence.rows {keep} = {lean_rows(assessment['facts'])} ∧ "
                     f"({statement}) := ⟨by decide, {proof}⟩\n#print axioms {name}")
    return "\n".join(parts)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", action="store_true", help="run under the repository resource limiter")
    parser.add_argument("--out", type=Path, help="write the evidence to a new directory")
    args = parser.parse_args()
    report = build()
    proof = certificate(report)
    log = None
    if args.lean:
        log = compile_lean(proof)
        exports = set(re.findall(r"^#print axioms ([\w.]+)", proof, re.M))
        if set(log) != exports:
            raise ValueError("missing or unexpected Lean audit results")
        print("Lean declarations audited:", len(log))
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        files = {"results.json": json.dumps(report, ensure_ascii=False, indent=2)+"\n",
                 "Review.lean": proof}
        if log is not None:
            files["axioms.json"] = json.dumps(log, sort_keys=True, indent=2)+"\n"
        for name, data in files.items():
            (args.out/name).write_text(data)
    print("Paired cases:", report["comparisons"]["cases"])
    print("Gate calls:", {k: v["decision"] for k, v in report["checks"].items()})
    print("Response table counts:", report["counts"])
    cheapest = report["edit_summary"]["cheapest_passing"]
    print("Cheapest passing edit matches the ruling:",
          any(e["matches_operative_points"] for e in cheapest))


if __name__ == "__main__":
    main()
