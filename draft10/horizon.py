"""Refit on the same eligible population to isolate end-of-run signals."""

import json

from specbench.data import load, split
from specbench.horizon import restricted
from specbench.metrics import ceiling, metric, paired
from specbench.policy import ba, series

from .compare import OUT, baselines


def fit(data):
    pred = {}
    for f in range(5):
        panel, _, test = split(data, f)
        funcs = baselines("cve", panel, [r["x"] for r in test])

        # Comparison using one split of episode length alone.
        def learner(threshold, sign):
            return lambda x: int((len(series(x)) >= threshold) == sign)

        funcs["length"] = max(
            (
                learner(n, s)
                for n in sorted({len(series(r["x"])) for r in panel})
                for s in (True, False)
            ),
            key=lambda fn: ba([r["y"] for r in panel], [fn(r["x"]) for r in panel]),
        )
        for r in test:
            pred[r["id"]] = {k: fn(r["x"]) for k, fn in funcs.items()}
    return pred


def main():
    all_rows = load("cve")
    short = restricted()
    ids = {r["id"] for r in short}
    eligible = [r for r in all_rows if r["id"] in ids]
    if len(short) != 72 or any(not r["y"] for r in all_rows if r["id"] not in ids):
        raise ValueError("cohort changed")
    methods = {
        "full80": fit(all_rows),
        "matched72": fit(eligible),
        "first4": fit(short),
    }
    rows = [
        dict(
            r,
            votes={
                a + "/" + k: v
                for a, pred in methods.items()
                for k, v in pred[r["id"]].items()
            },
        )
        for r in short
    ]
    scores = {name: metric(rows, name) for name in rows[0]["votes"]}
    pairs = paired(
        rows,
        [
            ("first4/" + k, "matched72/" + k)
            for k in ("length", "CART", "logistic", "forest", "heuristic")
        ],
    )
    OUT.mkdir(exist_ok=True)
    (OUT / "horizon.json").write_text(
        json.dumps(
            {
                "scores": scores,
                "paired": pairs,
                "ceiling": ceiling(short),
                "rows": rows,
            },
            indent=1,
        )
        + "\n"
    )
    print([(a, round(x["balanced"] * 100, 1)) for a, x in scores.items()])
    print(
        [(p["a"], *(round(p[k], 1) for k in ("delta_pp", "lo", "hi"))) for p in pairs]
    )


if __name__ == "__main__":
    main()
