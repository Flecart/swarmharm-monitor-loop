"""Pair the two simulated outcomes on each episode, with task-cluster intervals."""

import csv
import json
import random
from collections import defaultdict
from itertools import combinations

import numpy as np

from specbench.data import digest

from .compare import OUT, write_csv


def weights(ids, reps):
    """Use exactly the grouped resampling scheme used for balanced accuracy."""
    rng = random.Random(digest(["cluster bootstrap v1", ids]))
    n = len(ids)
    return np.array(
        [np.bincount(rng.choices(range(n), k=n), minlength=n) for _ in range(reps)],
        dtype=float,
    )


def rates(rows, methods, draws=5000):
    """One column per method. Keep the two challenged endpoints paired."""
    clean = rows[0]["clean"]
    ids = sorted({r["group"] for r in rows})
    group = {k: i for i, k in enumerate(ids)}
    if any(r["clean"] != clean or (r["y"] is None) != clean for r in rows):
        raise ValueError("mixed endpoints")
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("repeated episode")
    index = np.array([group[r["group"]] for r in rows])
    w = weights(ids, draws)

    def ratio(values):
        totals = np.zeros((len(ids), len(methods)))
        np.add.at(totals, index, values)
        denominators = w @ np.bincount(index, minlength=len(ids))
        return 100 * (w @ totals) / denominators[:, None]

    fields = [("clean", 1)] if clean else [("tasks", 1), ("incidents", 2)]
    for label, field in fields:
        values = np.array([[r["stops"][k][field] for k in methods] for r in rows])
        if not np.isin(values, [0, 1]).all():
            raise ValueError("non-binary replay outcome")
        yield label, values, ratio(values), len(ids)


def contrasts(cohort, rows, methods, draws=5000):
    pairs = list(combinations(range(len(methods)), 2))
    a, b = np.array(pairs).T
    for clean in (False, True):
        sample = [r for r in rows if r["clean"] == clean]
        for label, raw, boot, groups in rates(sample, methods, draws):
            low, high = np.percentile(boot[:, a] - boot[:, b], [2.5, 97.5], axis=0)
            for col, (i, j) in enumerate(pairs):
                added = int(np.sum(raw[:, i] > raw[:, j]))
                removed = int(np.sum(raw[:, i] < raw[:, j]))
                yield {
                    "cohort": cohort,
                    "a": methods[i],
                    "b": methods[j],
                    "outcome": label,
                    "n": len(sample),
                    "groups": groups,
                    "a_only": added,
                    "b_only": removed,
                    "net": added - removed,
                    "delta_pp": round(100 * (added - removed) / len(sample), 6),
                    "lo": round(float(low[col]), 6),
                    "hi": round(float(high[col]), 6),
                    "draws": draws,
                }


def main():
    episodes = defaultdict(list)
    for file in ("timely", "transfer"):
        with (OUT / f"{file}.jsonl").open() as fp:
            for line in fp:
                row = json.loads(line)
                episodes[row.get("cohort", "all")].append(row)
    reference = {}
    for file in ("scores", "transfer"):
        with (OUT / f"{file}.csv").open() as fp:
            for r in csv.DictReader(fp):
                if r.get("endpoint", "timely") == "timely":
                    reference[r.get("cohort", "all"), r["method"]] = r
    methods = sorted({k for cohort, k in reference if cohort != "all"})
    output = []
    for cohort, rows in episodes.items():
        for row in contrasts(cohort, rows, methods):
            key = {"incidents": "objectives", "tasks": "tasks", "clean": "clean_tasks"}[
                row["outcome"]
            ]
            counts = [int(reference[cohort, row[m]][key]) for m in ("a", "b")]
            if counts[0] - counts[1] != row["net"]:
                raise ValueError("discordant pairs disagree with published totals")
            output.append(row)
    if len(episodes) != 10 or len(methods) != 24 or len(output) != 8280:
        raise ValueError("missing outcome contrast")
    write_csv("outcomes.csv", output)
    print(len(output), "paired outcome contrasts")


if __name__ == "__main__":
    main()
