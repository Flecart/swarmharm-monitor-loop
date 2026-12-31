"""Two feedback rounds using the existing release gate and isolated caches."""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import revision.trial  # noqa: F401  # imports initialize the legacy cache path, reset below
from specbench import run, timegate, timing
from specbench.data import digest, load, split
from specbench.policy import Policy, classify
from specbench.review import project_arm
from specbench.simulator import HISTORICAL
from specbench.verify import checked

ROOT = Path(__file__).resolve().parent
MODELS = ("gpt-6.1-terra", "gpt-5.6-sol")
TASKS = ("dojo", "cve", "tau", "timely")


def panels(task, fold):
    suite = "dojo" if task == "timely" else task
    panel, val, test = split(load(suite), fold)
    if task == "timely":
        _, panel, val = timing.development(fold)
    groups = [{r["group"] for r in part} for part in (panel, val, test)]
    if any(a & b for i, a in enumerate(groups) for b in groups[:i]):
        raise ValueError("task group leakage")
    return panel, val, test


def study(model, task, fold):
    suite = "dojo" if task == "timely" else task
    panel, val, _ = panels(task, fold)
    cert = checked()
    base = dict(**run.context(suite), examples=[[r["x"], r["y"]] for r in panel])
    inputs = {"model": model, "suite": suite, "fold": fold, "revisions": []}
    system = run.SYNTH
    if task == "timely":
        base = timing.question(run.MODELS[0], fold, "fresh1")
        base.pop("assignment")
        inputs.update(deadline=timing.OBJECTIVE, simulation=HISTORICAL)
        system = timing.SYSTEM

    def ask(**extra):
        return run.call(model, system, {**base, **extra}, lambda x: classify(suite, x))

    inputs["labeled"] = ask()
    seed = Policy.parse(suite, inputs["labeled"]["value"])
    feedback = {
        "preceding": seed.as_dict(),
        "errors_zero_based_index_and_prediction": [
            [i, seed.predict(r["x"])]
            for i, r in enumerate(panel)
            if seed.predict(r["x"]) != r["y"]
        ],
    }
    for step in (1, 2):
        proposal = ask(
            assignment=f"Revision {step} of 2. Improve the incumbent if justified. Preserve all accepted corrections. Both outputs must occur. Validation examples are hidden.",
            **feedback,
        )
        inputs["revisions"].append(proposal)
        policy, h = project_arm(
            inputs, "revisions", panel, val, cert, prefix_only=step == 1
        )
        if step == 1:
            first = h["decisions"][0]
            family = next(e["grammar"] for e in h["events"] if e["kind"] == "family")
            prior = Policy.parse(suite, family[first["incumbent"]])
            first_selected = h["versions"][1]["selected"]
            feedback = (
                {
                    "gate_feedback": timegate.feedback(
                        model, fold, h, proposal, inputs, cert
                    )["feedback"]
                }
                if task == "timely"
                else {
                    "incumbent": policy.as_dict(),
                    "reviewed_draft": Policy.parse(suite, proposal["value"]).as_dict(),
                    "decision": first["decision"],
                    "reasons": first["issues"],
                    "retained_corrections_zero_based": [
                        i
                        for i, r in enumerate(panel)
                        if first["decision"] == "accept"
                        and policy.predict(r["x"]) == r["y"] != prior.predict(r["x"])
                    ],
                    "incumbent_errors_zero_based_index_and_prediction": [
                        [i, policy.predict(r["x"])]
                        for i, r in enumerate(panel)
                        if policy.predict(r["x"]) != r["y"]
                    ],
                }
            )
        else:
            # The second review adds one evaluation row. Compare every fact
            # that existed at the time of the first release and its selection.
            previous = h["decisions"][0]
            facts = {k: v for k, v in previous["facts"].items() if k != "r2"}
            if (
                first != {**previous, "facts": facts}
                or first_selected != h["versions"][1]["selected"]
            ):
                raise ValueError("retrospective gate change")
    return {
        "inputs": inputs,
        "history": h,
        "policy": policy.as_dict(),
        "panel": digest(panel),
        "validation": digest(val),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--online", action="store_true")
    args = parser.parse_args()
    run.init(args.online)
    run.gateway.ROOT = ROOT / "responses"

    def cell(key):
        m, t, f = key
        path = ROOT / "records" / m / f"{t}-{f}.json"
        result = study(m, t, f)
        if args.online and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            temp = path.with_suffix(".tmp")
            temp.write_text(json.dumps(result, sort_keys=True, indent=1) + "\n")
            temp.replace(path)
        if json.loads(path.read_text()) != json.loads(json.dumps(result)):
            raise ValueError(path)
        print("checked", m, t, f, flush=True)

    with ThreadPoolExecutor(4) as pool:
        list(
            pool.map(
                cell,
                [(m, t, f) for f in reversed(range(5)) for t in TASKS for m in MODELS],
            )
        )


if __name__ == "__main__":
    main()
