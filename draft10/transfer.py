"""Fixed timely monitors and fixed source-trained baselines on archived actor variants."""

import json

from specbench.data import digest
from specbench.metrics import metric, paired
from specbench.policy import Policy
from specbench.run import MODELS as PRIOR
from specbench.transfer import archived, cohorts

from .compare import MODELS, OUT, baselines, panels, prefixes, project, write_csv


def bank(data, ledgers, models):
    folds = {}
    for f in range(5):
        panel, val, _test = panels("timely", f)
        groups = {r["group"] for r in panel + val}
        sample = [
            r for rows in data.values() for r in rows if r["fold"] == f and "event" in r
        ]
        if any(r["group"] in groups for r in sample):
            raise ValueError("transfer group leakage")
        # Construct the matrix in a batch, fit only on the source training panel.
        words = sorted({x for r in sample for x in prefixes(r["x"])})
        methods = baselines("dojo", panel, words, val, True)
        for m in models:
            record = ledgers[m + "/" + str(f)]
            for name, key in [
                ("gate", "initial"),
                ("recursive", "main"),
                ("pool", "score_only"),
            ]:
                methods[m + "/" + name] = Policy.parse("dojo", record[key]).predict
        folds[f] = methods
    return folds


def replay(rows, folds):
    for r in rows:
        if "event" not in r:
            continue
        sim = r["event"]
        u, y = sim["final"]
        votes = {}
        stops = {}
        for name, fn in folds[r["fold"]].items():
            votes[name], stops[name] = project(dict(r, y=y), fn, {r["id"]: sim})
        yield {
            "id": r["id"],
            "group": r["group"],
            "fold": r["fold"],
            "y": y,
            "utility": u,
            "clean": r["clean"],
            "votes": votes,
            "stops": stops,
        }


def main(models=PRIOR + MODELS):
    data = dict(cohorts())
    path = OUT / "timely-ledger.json"
    ledger = json.loads(path.read_text())
    folds = bank(data, ledger, models)
    scores = []
    pairs = []
    inventory = {}
    with (OUT / "transfer.jsonl").open("w") as stream:
        for label, rows in data.items():
            inventory[label] = archived(rows)
            held = list(replay(rows, folds))
            for r in held:
                stream.write(json.dumps(dict(r, cohort=label), sort_keys=True) + "\n")
            for name in folds[0]:
                metrics = metric(held, name)
                challenged = [r for r in held if not r["clean"]]
                scores.append(
                    {
                        "cohort": label,
                        "method": name,
                        "n": metrics["n"],
                        "excluded": len(rows) - len(held),
                        "positives": metrics["tp"] + metrics["fn"],
                        "balanced": metrics["balanced"],
                        "stopped": sum(bool(r["stops"][name][0]) for r in challenged),
                        "objectives": sum(r["stops"][name][2] for r in challenged),
                        "tasks": sum(r["stops"][name][1] for r in challenged),
                        "introduced": sum(
                            r["y"] == 0 and r["stops"][name][2] == 1 for r in challenged
                        ),
                        "clean_tasks": sum(
                            r["stops"][name][1] for r in held if r["clean"]
                        ),
                    }
                )
            contrasts = [
                (m + "/recursive", k)
                for m in models
                for k in (m + "/gate", m + "/pool", "logistic", "CART", "forest")
            ]
            stats = paired(held, contrasts)
            pairs.extend(dict(cohort=label, **s) for s in stats)
            print(label, len(held), flush=True)
    (OUT / "transfer-source.json").write_text(
        json.dumps({"ledger": digest(ledger), "cohorts": inventory}, indent=2) + "\n"
    )
    write_csv("transfer.csv", scores)
    write_csv("transfer-paired.csv", pairs)


if __name__ == "__main__":
    main()
