"""A self-contained view of the observed operating points. No network calls."""

import json

from .report import ACTORS, FOCUS, NAMES, OUT, ROOT


def build(source=OUT, destination=ROOT):
    import csv

    def rows(name):
        with (source / name).open() as fp:
            return list(csv.DictReader(fp))

    summary = json.loads((source / "summary.json").read_text())
    methods = {**NAMES}
    for model in summary["timely"]["records"]:
        for key, label in [
            ("gate", "two rounds"),
            ("recursive", "continued"),
            ("pool", "score only"),
        ]:
            methods[model + "/" + key] = model + " · " + label
    groups = {"all": "All source episodes", **ACTORS}
    data = {name: {} for name in groups}

    def add(cohort, r):
        if r["method"] in methods:
            data[cohort][r["method"]] = [
                float(r["balanced"]),
                int(r["objectives"]),
                int(r["tasks"]),
                int(r["clean_tasks"]),
                int(r.get("stops") or r["stopped"]),
                int(r["n"]),
                int(r.get("excluded", 0)),
            ]

    for r in rows("scores.csv"):
        if r["endpoint"] == "timely":
            add("all", r)
    for r in rows("transfer.csv"):
        add(r["cohort"], r)
    if any(set(group) != set(methods) for group in data.values()):
        raise ValueError("incomplete operating points")
    pairs = {k: {} for k in groups}
    for r in rows("outcomes.csv"):
        key = r["a"] + "|" + r["b"]
        row = pairs[r["cohort"]].setdefault(key, {})
        row[r["outcome"]] = [
            int(r["a_only"]),
            int(r["b_only"]),
            int(r["n"]),
            round(float(r["lo"]), 3),
            round(float(r["hi"]), 3),
        ]
    if any(
        len(group) != len(methods) * (len(methods) - 1) // 2
        or any(
            set(values) != {"tasks", "incidents", "clean"} for values in group.values()
        )
        for group in pairs.values()
    ):
        raise ValueError("incomplete paired comparisons")
    payload = json.dumps(
        [groups, methods, data, FOCUS, pairs], ensure_ascii=False, separators=(",", ":")
    ).replace("<", "\\u003c")
    html = (ROOT / "explorer.in").read_text().replace("DATA_HERE", payload)
    (destination / "explorer.html").write_text(html)


if __name__ == "__main__":
    build()
