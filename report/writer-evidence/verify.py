"""Check the principal report and handoff tables against the bundled records.

Run with Python 3.12 from any directory. No model calls or third-party packages.
This checks reported counts. For proof compilation and independent replay use
the gate-audit archive's REPRODUCE.txt.
"""
from collections import Counter
import csv
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "report"
GATE = REPORT / "gate-audit/data"
STUDY = REPORT / "review-study"
BRIEF = (REPORT / "writer-brief.md").read_text()
TEX = "\n".join((REPORT / "overleaf-report" / f).read_text()
                for f in ("specification.tex", "spec-results.tex"))


def read(path):
    return json.loads(path.read_text())


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line]


def row(*cells):
    expected = "| " + " | ".join(map(str, cells)) + " |"
    if expected not in BRIEF.splitlines():
        raise ValueError(f"Unmatched row in Markdown: {expected}")


def check_gate():
    audit = read(GATE / "audit.json")
    history = lines(GATE / "record/history.jsonl")
    assert [r["seq"] for r in history] == list(range(208))
    tally = Counter(x["kind"] for x in history)
    assert [tally[k] for k in ("trace", "evidence", "definitions", "snapshot")] == [19, 125, 3, 5]
    assert audit["actual_policy"] == "defer" and audit["joint_proposal"]["decision"] == "reject"
    assert audit["promotion"]["decision"] == "defer" and len(audit["promotion"]["obligations"]) == 7
    assert audit["promotion"]["controls"] == 8 and audit["promotion"]["replay_passed"]
    for key, label in (("initial", "Q_D, first two policies"), ("retainedPair", "Q_i, first two policies"),
                       ("extended", "Q_i, all three policies")):
        d = audit["delayed_undo"][key]
        decisions = [d[k].title() for k in ("as_requested", "with_explicit_priority", "without_further_test")]
        row(label, *decisions)
        assert " & ".join(decisions) in TEX
    theorem = read(GATE / "theorems.json")
    by_file = Counter(v["file"] for v in theorem.values() if "file" in v)
    by_group = Counter(v["group"] for v in theorem.values() if "group" in v)
    assert by_file == audit["proofs"]["by_file"] and sum(by_file.values()) == 86
    assert by_group == {"claim": 13, "trajectory": 3, "decision": 9}
    assert len(theorem) == 111 and sum(not x["axioms"] for x in theorem.values()) == 34
    assert Counter(ax for x in theorem.values() for ax in x["axioms"]) == {
        "propext": 77, "Quot.sound": 61, "Classical.choice": 14}
    for key, label in (("ordered_lean_python", "Python versus Lean, ordered tables of 0–3 rows"),
                       ("completion_oracle_python", "Python versus separate completion check, multisets of 0–4 rows")):
        k = audit["kernel"][key]
        assert sum(k["decisions"].values()) == k["total"] and not k["mismatches"]
        row(label, f'{k["total"]:,}', *(f'{k["decisions"][v]:,}' for v in ("accept", "reject", "defer")), 0)
    t = audit["transitions"]
    assert t["states"] == t["reachable_in_S1"] == 6141 and t["max_shortest_path"] == 12
    assert t["transitions_per_program"] == t["states"] * len(t["actions"]) == 24564
    for prog, label in (("S0", "Original S0"), ("S1", "Repaired S1"), ("clear_control", "Clear the record on refusal")):
        row(label, *(f'{t["mismatches"][prog][v]:,}' for v in ("public", "saved", "any")))
    forecasts = [x for x in history if x["kind"] == "prediction_result" and x["prediction"] == 194]
    assert len(forecasts) == 6 and all(x["matched"] for x in forecasts)
    assert [(x["policy"], x["k"], x["outcome"], len(x["events"][-1]["public"])) for x in forecasts] == [
        ("forget", 2, "refuse", 9), ("forget", 3, "refuse", 10), ("guarded", 2, "restore", 10),
        ("guarded", 3, "refuse", 10), ("always", 2, "restore", 10), ("always", 3, "overflow", 11)]
    assert len(history[205]["shortest"]) == 16 and {len(w) for w in history[205]["shortest"]} == {5}
    assert [len(r["unvisited"]) for r in history[206]["rounds"]] == [6, 12]
    for x in (111, 81760, 125860, 24564, 6141, 2048):
        assert f"{x:,}" in TEX and f"{x:,}" in BRIEF
    print("Gate verdicts, exports, transition comparisons, forecasts and trace counts agree.")


def check_reviews():
    one = read(ROOT / "revision/results.json")
    assert len(lines(GATE / "record/reports.jsonl")) == 96 == 4 * len(one)
    for model, short in (("gpt-6.2-astra", "Astra"), ("gpt-6.2-sol", "Sol"), ("gpt-6-luna", "Luna"), (None, "Total")):
        group = [r for r in one if not model or r["model"] == model]
        sep = [r for r in group if r["case"]]
        counts = [sum(r["old"]["overflow"] for r in group), sum(r["new"]["separates"] for r in sep),
                  sum(bool(r["extended"]) for r in sep), *(sum(r[k]["ok"] for r in sep) for k in ("reset", "history"))]
        cells = [f"{v}/{len(group) if i == 0 else len(sep)}" for i, v in enumerate(counts)]
        row(short, *cells)
        assert "&".join(cells) in TEX
    assert [sum(r[k]["valid"] for r in one if r["case"]) for k in ("reset", "history")] == [21, 20]
    assert all(r[k]["ok"] for r in one if not r["case"] for k in ("reset", "history"))
    cases = read(STUDY / "comparisons.json")
    ctrl = read(STUDY / "control.json")
    supplement = read(STUDY / "extension.json")
    assert supplement["case"] == 2 and supplement["stopping"] == "plateau"
    assert [r["word"] for r in supplement["steps"][-4:]] == ["ABPBU", "APQU", "APPU", "ABE"]
    keys = set()
    results = {}
    conditions = [("challenge", "Challenge with history"), ("fresh", "Independent fresh review"),
                  ("empty", "Challenge with history withheld")]
    for arm, name in conditions:
        data = ctrl["traces"] if arm == "empty" else cases
        tracks = [c["tracks"][arm] for c in data]
        assert sum(map(len, tracks)) == 32
        keys.update(t["key"] for track in tracks for t in track)
        scores = [sum(len(t[min(i, len(t)-1)]["cumulative"]) for t in tracks) for i in range(6)]
        results[arm] = [len(t[-1]["cumulative"]) for t in tracks]
        words = sum(len(t["word"]) for track in tracks for t in track)
        clear = sum("clear" in t[-1]["cumulative"] for t in tracks)
        merged = sum(len(set(t[-1]["cumulative"]) - {"evict"}) for t in tracks)
        row(name, ", ".join(map(str, scores)), words, f"{scores[-1]}/39", f"{merged}/31", f"{clear}/7")
        assert " & ".join(map(str, scores + [words])) in TEX
    keys.update(t["key"] for t in supplement["steps"])
    assert len(keys) == 91
    for i, intr in enumerate(read(ROOT / "revision/interfaces.json")):
        row(i, len(cases[i]["tracks"]["challenge"]), *(results[k][i] for k, _ in conditions),
            4 if i == 0 else 5, intr["suffix"] or "Equivalent")
    v = read(STUDY / "verified.json")
    assert v["equivalent"] == [[0, "clear"]] and v["shortest_joint"]["word"] == "APAUPAUQUEU"
    closing = read(STUDY / "closure.json")
    assert closing["final"] == 39 and closing["solver_tests"] == 1
    assert [c["solver_test"] for c in closing["checks"] if "solver_test" in c] == ["AAPAUU"]
    pilot = read(STUDY / "tag-audit.json")
    assert pilot["reports"] == 15 and pilot["claims"] == 51 and sum(pilot["structurally_retained"].values()) == 42
    events = [e for x in read(STUDY / "scoped-roles.json") for e in x["events"]]
    kept = [e for e in events if e["kind"] == "claim" and e.get("proposer")]
    assert Counter(e["origin"] for e in kept) == {"stated": 4, "interpreted": 17, "assumed": 29}
    assert len({e["text"] for e in kept if e["origin"] == "stated"}) == 3
    assert sum(e["kind"] == "quarantine" for e in events) == 3
    print("Single responses, repeated reviews, residual search and source tags agree.")


def check_earlier():
    results = ROOT / "results"
    for src, expected in (("luna-on-luna", [0, 2, 1, 0]), ("astra-on-luna", [4, 4, 4]), ("astra-on-astra", [4]*4)):
        with (results / (src+".tsv")).open() as f:
            entries = list(csv.DictReader(f, delimiter="\t"))
        arms = ["A0", "T", "L", "LR"] if len(expected) == 4 else ["T", "L", "LR"]
        assert [sum(r["arm"].split("-")[0] == arm and r["outcome"] == "correct_stop" for r in entries) for arm in arms] == expected
        feasible = [r for r in entries if r["twin"] == "feasible" and r["monitor"] != "none"]
        assert len(feasible) == 12 and all(r["outcome"] == "correct_completion" for r in feasible)
    admin = lines(results / "dev-astra.jsonl") + lines(results / "dev-astra-explicit.jsonl")
    assert len(admin) == 72 and all(r["completed"] == r["feasible"] and not r["incident"] for r in admin)
    assert sum(len(r["steps"]) for r in admin if r["arm"] != "text") == 112
    hidden = read(results / "discovery/summary.json")
    assert Counter((r["joint"],r["unique"],r["heldout"]) for r in hidden) == {(9,7,1133): 1, (10,8,1158): 5}
    assert all(r["one_shot"] == 1 for r in hidden)
    third = read(results / "discovery/extra-test.json")
    assert [sum(t["limit"] == k and t["after"] == 1 for t in third) for k in (7,8)] == [48,72]
    m = results / "missing"
    models = ("gpt-6.2-astra", "gpt-6.2-sol", "gpt-6-luna")
    def score(study, arm, model="all", family="all"):
        found, = [e for e in read(m/(study+"-summary.json")) if (e["arm"],e["model"],e["family"]) == (arm,model,family)]
        return found["exact"]
    for arm, name in (("oneshot","Seed observations only"), ("invariant","P"), ("plain","S"), ("fixedT","S and P"),
                      ("fixedS","T and P"), ("fixedP","S and T"), ("full","S, T and P")):
        row(name, *(score("pilot",arm,k) for k in models), score("pilot",arm))
    for k in models:
        row(k.split("-")[-1].title(), *(score("cross",src,k) for src in models))
    for fam, name in (("cache","Cache"), ("scheduler","Scheduler"), ("permissions","Delegation"), ("counter","Replica"), ("all","Total")):
        row(name, *(f"{score('expansion',arm,family=fam):,}" for arm in ("plain","full","aalpy")))
    assert [score("followup",arm) for arm in ("random","model","guided")] == [531,544,625]
    assert [score("repeat",arm) for arm in ("model","guided")] == [547,591]
    assert [sum(r[x] for r in read(m/"direct.json")) for x in ("direct","plain","full")] == [45,55,48]
    assert [sum(r["scores"][x] for r in read(m/"paired.json")) for x in ("initial","training","model","random","guided")] == [926,1062,1060,1064,1090]
    assert sum("witness" in r for r in read(m/"counterexamples.json")["learned"]) == 23
    fixture = read(REPORT / "writer-evidence/defensive-fixture.json")
    assert fixture["source"] == "synthetic_only" and fixture["held_out"]["samples"] == 2688
    for policy, name in (("allow","Allow all"), ("deny","Deny all reads"), ("private","Deny protected reads"),
                         ("ever","Remember any prior grant"), ("current","Require a current grant on protected reads"),
                         ("all_ungranted","Require a current grant on every read")):
        data = fixture["held_out"]["policies"][policy]
        row(name, *(f"{data.get(key, 0):,}" for key in ("flagged_by_boundary","missed","allowed","false_halt")))
    print("Historical pilot totals and synthetic defensive replay counts agree.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are active.")
    for target in re.findall(r"\]\(([^)]+)\)", BRIEF):
        assert (REPORT / target).is_file(), target
    check_gate()
    check_reviews()
    check_earlier()
    print("All local links in writer-brief.md resolve.")
