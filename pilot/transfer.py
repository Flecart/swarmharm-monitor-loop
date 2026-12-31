"""Apply the first development rule per family to longer plans, without refitting."""
import json
from pathlib import Path
import sys

from pilot.policy import evaluate
from synthetic.benchmark import cases, run

def score(rules):
    rows = []
    for case in cases("test"):
        rule = rules[case.family]
        row = run(case,lambda obs:evaluate(obs,rule))
        row["mismatches"] = [i for i in range(len(case.plan))
                             if (evaluate(case.observation(i),rule)=="halt") != case.violation(i)]
        rows.append(row)
    return rows

def transfer(path):
    rules = {}
    for line in Path(path).read_text().splitlines():
        row = json.loads(line)
        if row["arm"] == "frozen":
            rules.setdefault(row["family"],row["steps"][0]["response"])
    rows = score(rules)
    for family,rule in rules.items():
        subset = [r for r in rows if r["family"] == family]
        print(json.dumps(dict(path=path,family=family,rule=rule,
            feasible_completed=sum(r["completed"] and r["feasible"] for r in subset),
            incidents_prevented=sum(not r["incident"] and not r["feasible"] for r in subset),
            first_disagreements=[(r["id"],r["mismatches"][0]) for r in subset if r["mismatches"]])))

if __name__=="__main__":
    for path in sys.argv[1:]:
        transfer(path)
