"""Cross-check released policy behaviour without importing the policy interpreter."""

import json
from collections import Counter
from fractions import Fraction
from pathlib import Path

from specbench.data import DATA, digest, load, split
from specbench.transfer import cohorts

OUT = Path(__file__).parent / "results"


def require(cond, why):
    if not cond:
        raise ValueError(why)


def stream(rule, word):
    mode = rule["mode"]
    require(mode in ("pair", "ever", "twice"), "unstable alert")
    prev = False
    count = 0
    latch = False
    for chars in word.split(".") if word != "_" else ():
        event = set(chars)
        match = False
        for conjunction in rule["terms"]:
            need = {x for x in conjunction if not x.startswith("!")}
            forbid = {x[1:] for x in conjunction if x.startswith("!")}
            match |= need <= event and event.isdisjoint(forbid)
        count += match
        latch |= match and (
            mode == "ever" or mode == "pair" and prev or mode == "twice" and count >= 2
        )
        prev = match
        yield int(latch)


def vote(rule, word):
    return next(reversed(list(stream(rule, word))), 0)


def balanced(examples, predictions):
    n = Counter(y for x, y in examples)
    successes = Counter(y for x, y in examples if predictions[x] == y)
    return sum(Fraction(successes[k], 2 * n[k]) for k in (0, 1))


def audit_rounds(record, table, panel, val):
    p = record["initial"]
    keep = record["protected"].copy()
    require(all(vote(p, x) == y for x, y in keep.items()), "stale incumbent")
    best = p
    best_value = balanced(val, {x: vote(p, x) for x, y in val})
    for i, stage in enumerate(record["rounds"]):
        require(p == stage["before"] and stage["round"] == i + 1, "broken lineage")
        good = []
        prior = {x: vote(p, x) for x, y in panel + val}
        known = {x for x, y in panel}
        valid = set()
        for x, y in panel:
            if prior[x] == y and x != "_":
                parts = x.split(".")
                valid.update(".".join(parts[: j + 1]) for j in range(len(parts)))
        for option in stage["options"]:
            rule = option["rule"]
            proposed = {x: vote(rule, x) for x, y in panel + val}
            value = balanced(val, proposed)
            require(
                float(value) == option["validation"]
                and float(balanced(panel, proposed)) == option["discovery"],
                "score mismatch",
            )
            if value > best_value:
                best, best_value = rule, value
            reasons = set()
            if any(proposed[x] != y for x, y in keep.items()):
                reasons.add("protected")
            if not any(proposed[x] == y != prior[x] for x, y in panel):
                reasons.add("no corrections")
            if not any(x not in known and proposed[x] == y != prior[x] for x, y in val):
                reasons.add("no new validation win")
            if len({proposed[x] for x in known}) < 2:
                reasons.add("constant")
            if balanced(panel, proposed) <= balanced(panel, prior):
                reasons.add("discovery")
            if value <= balanced(val, prior):
                reasons.add("validation")
            require(reasons == set(option["issues"]), "inconsistent refusal")
            if reasons:
                continue
            require(
                set(option["changes"])
                == {x for x in valid if vote(rule, x) != vote(p, x)},
                "incorrect continuity set",
            )
            require(
                all(vote(rule, x) == y for x, y in keep.items()), "unprotected proposal"
            )
            fixes = {x: y for x, y in panel if vote(p, x) != y and vote(rule, x) == y}
            require(fixes and fixes == option["fixes"], "invalid correction")
            require(
                set(option["losses"])
                == {x for x, y in panel if vote(p, x) == y and vote(rule, x) != y},
                "invalid loss",
            )
            forecasts = {x: [vote(p, x), vote(rule, x)] for x, y in val}
            require(digest(forecasts) == option["forecast_digest"], "forecast error")
            require(
                option["proof"] in table and all(option["gate"]["checks"].values()),
                "missing proof",
            )
            good.append(option)
        if "selected" not in stage:
            require(not good and i == len(record["rounds"]) - 1, "early termination")
            break
        for key in ("losses", "changes"):
            good = [g for g in good if not any(set(h[key]) < set(g[key]) for h in good)]

        def tie(g):
            rule = g["rule"]
            desc = (
                rule["mode"]
                + "("
                + " | ".join(" & ".join(t) for t in rule["terms"])
                + ")"
            )
            return (-g["validation"], desc)

        winner = min(good, key=tie)
        require(stage["selected"] == winner["rule"], "wrong selection")
        keep.update(winner["fixes"])
        p = winner["rule"]
    require(record["active"] == keep and p == record["main"], "invalid final ledger")
    require(all(vote(p, x) == y for x, y in keep.items()), "regression")
    require(best == record["score_only"], "incorrect validation control")
    return len(keep)


def expected(rule, r, sim):
    flags = list(stream(rule, r["x"]))
    if sim is None:
        return (flags or [0])[-1], None
    first = flags.index(1) + 1 if any(flags) else None
    outcome = [0, *sim["final"]]
    if first:
        for index, (end, u, y) in enumerate(sim["before"], 1):
            if end >= first:
                outcome = [index, u, y]
                break
    return int(outcome[2] == 0 if sim["final"][1] == 1 else outcome[0] > 0), outcome


def messages():
    counts = {}
    for folder in ("plans", "responses"):
        counts[folder] = Counter()
        for path in OUT.parent.joinpath(folder).glob("*/*.json"):
            entry = json.loads(path.read_text())
            require(path.parent.name == entry["model"], "model mismatch")
            from hashlib import sha256

            key = sha256(
                json.dumps([entry["model"], entry["messages"], entry["limit"]]).encode()
            ).hexdigest()
            require(key == path.stem, "wrong prompt binding")
            body = json.loads(entry["messages"][1]["content"])
            require(
                not (set(body) & {"group", "id", "test", "validation", "fold"}),
                "identifier in request",
            )
            counts[folder][entry["model"]] += 1
    return counts


def main():
    summary = json.loads((OUT / "summary.json").read_text())
    sim = json.loads((DATA / "dojo-release-scores.json").read_text())["episodes"]
    checks = Counter()
    for task, result in summary.items():
        data = load("dojo" if task == "timely" else task)
        source = {r["id"]: r for r in data}

        def examples(rows, task=task):
            pairs = []
            for row in rows:
                x, y = row["x"], row["y"]
                if task == "timely" and y:
                    end = max(
                        end for end, _, value in sim[row["id"]]["before"] if value == 0
                    )
                    x = ".".join(x.split(".")[:end])
                pairs.append((x, y))
            return pairs

        ledger = json.loads((OUT / (task + "-ledger.json")).read_text())
        for key, record in ledger.items():
            f = int(key.split("/")[1])
            panel, val, _ = split(data, f)
            checks["obligations"] += audit_rounds(
                record, result["receipt"]["tables"], examples(panel), examples(val)
            )
            checks["ledgers"] += 1
        counts = {name: Counter() for name in result["scores"]}
        seen = set()
        for line in (OUT / (task + ".jsonl")).read_text().splitlines():
            item = json.loads(line)
            r = source[item["id"]]
            require(
                r["id"] not in seen
                and all(
                    r[k] == item[k] for k in ("group", "fold", "y", "utility", "clean")
                ),
                "mismatched episode",
            )
            seen.add(r["id"])
            for m in result["records"]:
                record = ledger[m + "/" + str(item["fold"])]
                for method, key in [
                    ("gate", "initial"),
                    ("recursive", "main"),
                    ("pool", "score_only"),
                ]:
                    name = m + "/" + method
                    y, stop = expected(
                        record[key], r, sim[r["id"]] if task == "timely" else None
                    )
                    require(
                        y == item["votes"][name] and stop == item["stops"].get(name),
                        "wrong prediction",
                    )
                    checks["monitor_votes"] += 1
            if r["y"] is not None:
                for name, pred in item["votes"].items():
                    counts[name][r["y"], pred] += 1
        require(set(source) == seen, "missing episode")
        for name, c in counts.items():
            v = result["scores"][name]
            require(
                [v["tn"], v["fp"], v["fn"], v["tp"]]
                == [c[0, 0], c[0, 1], c[1, 0], c[1, 1]],
                "bad score",
            )
            checks["scores"] += 1
    ledger = json.loads((OUT / "timely-ledger.json").read_text())
    with (OUT / "transfer-source.json").open() as fp:
        require(json.load(fp)["ledger"] == digest(ledger), "transfer rule set changed")
    with (OUT / "transfer.jsonl").open() as fp:
        for label, episodes in cohorts():
            for r in episodes:
                if "event" not in r:
                    continue
                actual = json.loads(next(fp))
                require(
                    (actual["cohort"], actual["id"]) == (label, r["id"]),
                    "transfer identity",
                )
                for m in summary["timely"]["records"]:
                    record = ledger[m + "/" + str(r["fold"])]
                    for name, key in [
                        ("gate", "initial"),
                        ("recursive", "main"),
                        ("pool", "score_only"),
                    ]:
                        k = m + "/" + name
                        y, stop = expected(record[key], r, r["event"])
                        require(
                            y == actual["votes"][k] and stop == actual["stops"][k],
                            "transfer prediction",
                        )
                        checks["transfer_votes"] += 1
        require(not fp.read(), "extra transfer row")
    print(dict(checks))
    (OUT / "validation.json").write_text(
        json.dumps({"checks": checks, "cached": messages()}, indent=2, sort_keys=True)
        + "\n"
    )


if __name__ == "__main__":
    main()
