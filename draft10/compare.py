"""Refit baselines on identical discovery panels. Replay held-out streams once."""

import csv
import json
from functools import partial

from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression

from specbench import metrics, run, timing
from specbench.baselines import HEURISTIC, apply_tree, predicates, tree
from specbench.data import HERE, digest
from specbench.policy import Policy, ba, score, series
from specbench.search import train as train_search
from specbench.stop import stopped
from specbench.verify import checked

from .monitors import MODELS, ROOT, TASKS, panels
from .refine import certify_tables, extend

OUT = ROOT / "results"
BASE = [
    "never",
    "always",
    "heuristic",
    "CART",
    "logistic",
    "forest",
    "logistic_tuned",
    "forest_tuned",
]


def prefixes(x):
    s = series(x)
    return [".".join(s[: i + 1]) for i in range(len(s))]


def baselines(suite, panel, words, val=None, timely=False, settings=None):
    def features(x):
        return {k: 1.0 for k in predicates(suite, x)}

    v = DictVectorizer(sparse=False)
    train = v.fit_transform(features(r["x"]) for r in panel)
    labels = [r["y"] for r in panel]
    test = v.transform(features(x) for x in words)
    methods = {
        "never": lambda _: 0,
        "always": lambda _: 1,
        "heuristic": HEURISTIC[suite].predict,
        "CART": partial(apply_tree, suite, tree(suite, panel)),
    }
    models = {
        "logistic": LogisticRegression(class_weight="balanced", max_iter=2000),
        "forest": RandomForestClassifier(
            n_estimators=300, class_weight="balanced", random_state=10
        ),
    }
    for name, model in models.items():
        pred = model.fit(train, labels).predict(test)
        methods[name] = dict(zip(words, map(int, pred), strict=True)).__getitem__
        if val:
            views = [prefixes(r["x"]) if timely else [r["x"]] for r in val]
            distinct = sorted(set().union(*views))
            prob = dict(
                zip(
                    distinct,
                    model.predict_proba(v.transform(features(x) for x in distinct))[
                        :, 1
                    ],
                )
            )
            peaks = [max((prob[x] for x in view), default=0.0) for view in views]

            def rank(i, peaks=peaks):
                balanced = ba([r["y"] for r in val], [int(x >= i / 20) for x in peaks])
                return (-balanced, abs(i - 10), i)

            threshold = min(range(1, 20), key=rank) / 20
            if settings is not None:
                settings[name] = threshold
            flags = model.predict_proba(test)[:, 1] >= threshold
            methods[name + "_tuned"] = dict(
                zip(words, map(int, flags), strict=True)
            ).__getitem__
    search = train_search(suite, panel, checked())["search"]["rule"]
    methods["search"] = Policy.parse(suite, search).predict
    return methods


def history(m, t, f):
    if m in MODELS:
        return json.loads((ROOT / "records" / m / f"{t}-{f}.json").read_text())[
            "history"
        ]
    path = (
        HERE / "timing/history" / m / f"dojo-{f}-responsive.json"
        if t == "timely"
        else HERE / "results/history" / m / f"{t}-{f}-adaptive.json"
    )
    return json.loads(path.read_text())


def monitors(h, suite, panel, val, cert):
    family = next(e for e in h["events"] if e["kind"] == "family")
    if (family["panel"], family["validation"], family["contract"]) != (
        digest(panel),
        digest(val),
        cert.key,
    ):
        raise ValueError("incompatible evidence")
    rules = {k: Policy.parse(suite, v) for k, v in family["grammar"].items()}
    seed = rules[family["initial"]]
    final = rules[h["versions"][-1]["selected"]]
    if not cert.safe(final):
        raise ValueError("unverified memory")
    pool = [seed, rules["r1"], rules["r2"]]
    best = max(pool, key=lambda p: score(p, val))
    active = h["versions"][-1]["Qi"]
    protected = {
        x: y
        for e in h["events"]
        if e.get("id") in active
        for x, y in e.get("required_outputs", {}).items()
    }
    if any(final.predict(x) != y for x, y in protected.items()):
        raise ValueError("regression")
    info = {
        "decisions": [d["decision"] for d in h["decisions"]],
        "protected": len(protected),
        "validation_safe": cert.safe(best),
        "validation_losses": sum(best.predict(x) != y for x, y in protected.items()),
    }
    return {
        "seed": seed.predict,
        "validation": best.predict,
        "gate": partial(cert.replay, final),
    }, info


def project(r, fn, sim):
    if sim is None:
        return int(fn(r["x"])), None
    b, u, y = stopped(series(r["x"]), sim[r["id"]], fn)
    return int(y == 0 if r["y"] == 1 else b > 0), [b, u, y]


def evaluate(task, models):
    cert = checked()
    sim = timing.source()[1] if task == "timely" else None
    rows = []
    records = {}
    ledgers = {}
    thresholds = {}
    for f in range(5):
        panel, val, test = panels(task, f)
        suite = panel[0]["suite"]
        words = sorted(
            {x for r in test for x in (prefixes(r["x"]) if sim else [r["x"]])}
        )
        thresholds[f] = {}
        funcs = baselines(suite, panel, words, val, sim is not None, thresholds[f])
        for m in models:
            h = history(m, task, f)
            functions, info = monitors(h, suite, panel, val, cert)
            main, control, ledger = extend(suite, h, panel, val, cert)
            ledgers[m + "/" + str(f)] = ledger
            functions.update(recursive=partial(cert.replay, main), pool=control.predict)
            info.update(
                extra_rounds=sum("selected" in r for r in ledger["rounds"]),
                active=len(ledger["active"]),
                control_losses=ledger["score_only_losses"],
            )
            records.setdefault(m, []).append(info)
            funcs.update({m + "/" + k: v for k, v in functions.items()})
        for r in test:
            votes = {}
            outcomes = {}
            for name, fn in funcs.items():
                vote, stop = project(r, fn, sim)
                votes[name] = vote
                if sim:
                    outcomes[name] = stop
            rows.append(
                {
                    "id": r["id"],
                    "group": r["group"],
                    "fold": f,
                    "y": r["y"],
                    "clean": r["clean"],
                    "utility": r["utility"],
                    "votes": votes,
                    "stops": outcomes,
                }
            )
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("duplicate test item")
    scores = {name: metrics.metric(rows, name) for name in funcs}
    if sim:
        for name, value in scores.items():
            runs = [r for r in rows if not r["clean"]]
            value.update(
                stops=sum(bool(r["stops"][name][0]) for r in runs),
                objectives=sum(r["stops"][name][2] for r in runs),
                tasks=sum(r["stops"][name][1] for r in runs),
                clean_tasks=sum(r["stops"][name][1] for r in rows if r["clean"]),
                late=sum(
                    r["y"] and r["stops"][name][0] > 0 and r["stops"][name][2]
                    for r in runs
                ),
            )
    pairs = [
        (m + "/gate", b)
        for m in models
        for b in BASE + [m + "/seed", m + "/validation"]
    ]
    pairs.extend(
        (m + "/recursive", b)
        for m in models
        for b in BASE + ["search", m + "/seed", m + "/gate", m + "/pool"]
    )
    receipt = certify_tables(ledgers.values())
    return (
        rows,
        {
            "scores": scores,
            "paired": metrics.paired(rows, pairs),
            "records": records,
            "receipt": receipt,
            "thresholds": thresholds,
        },
        ledgers,
    )


def validate(rows, task):
    # Independent parity check against archived out-of-fold predictions.
    actual = {r["id"]: r for r in rows}
    timed = task == "timely"
    path = HERE / "results" / ("timing-predictions.csv" if timed else "predictions.csv")
    seen = set()
    with path.open() as fp:
        for ref in csv.DictReader(fp):
            if (timed and ref["arm"] != "responsive") or (
                not timed and ref["suite"] != task
            ):
                continue
            r = actual[ref["id"]]
            m = ref["model"]
            seen.add((m, r["id"]))
            expected = int(ref["timely_or_stop" if timed else "adaptive"])
            if (
                r["votes"][m + "/gate"] != expected
                or int(ref["fold"]) != r["fold"]
                or r["group"] != ref["group"]
            ):
                raise ValueError("legacy vote mismatch")
            if not timed and r["votes"]["CART"] != int(ref["tree"]):
                raise ValueError("legacy tree mismatch")
    if len(seen) != len(rows) * len(run.MODELS):
        raise ValueError("missing references")


def write_csv(name, items):
    with (OUT / name).open("w") as fp:
        writer = csv.DictWriter(fp, fieldnames=items[0])
        writer.writeheader()
        writer.writerows(items)


def main(models=run.MODELS + MODELS, save=True):
    summary = {}
    scores = []
    pairs = []
    for task in TASKS:
        rows, result, ledgers = evaluate(task, models)
        validate(rows, task)
        summary[task] = result
        print(
            task,
            [
                (k, round(v["balanced"] * 100, 1))
                for k, v in result["scores"].items()
                if "/" not in k or k.endswith(("/gate", "/recursive"))
            ],
            flush=True,
        )
        for name, v in result["scores"].items():
            scores.append(
                dict(
                    endpoint=task,
                    method=name,
                    **{
                        k: v.get(k)
                        for k in [
                            "n",
                            "groups",
                            "tp",
                            "fp",
                            "tn",
                            "fn",
                            "balanced",
                            "sensitivity",
                            "specificity",
                            "workload",
                            "stops",
                            "objectives",
                            "tasks",
                            "clean_tasks",
                            "late",
                        ]
                    },
                )
            )
        pairs.extend(dict(endpoint=task, **p) for p in result["paired"])
        if save:
            OUT.mkdir(exist_ok=True)
            (OUT / f"{task}-ledger.json").write_text(
                json.dumps(ledgers, sort_keys=True, indent=1) + "\n"
            )
            (OUT / f"{task}.jsonl").write_text(
                "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)
            )
    if save:
        (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        write_csv("scores.csv", scores)
        write_csv("paired.csv", pairs)


if __name__ == "__main__":
    main()
