# Passive automata learning on matched observations

Can a classical learner recover the same behaviour from exactly the traces an agent sees? A resettable sequence of symbols with one integer output per step is a Mealy-machine learning problem. The external comparison uses AALpy 1.5.2's deterministic Mealy RPNI implementation (`run_RPNI`, `algorithm="gsm"`). The [CAV 2025 paper by von Berg and Aichernig](https://doi.org/10.1007/978-3-031-98685-7_6) describes this red-blue state-merging framework and its RPNI configuration. Our local `fit` is a separate implementation for dependency-free checks. Use `fit_aalpy` to report external scores.

## Matched evaluation

Fit one machine per target and query-provider model on its three seed traces plus its three initial probes. Each distinct nonempty input prefix contributes its last observed output. Sort by length then lexical order. The learner merges compatible prefix states, including the successor identifications necessary for determinism. It must replay every training trace using learned transitions. Conflicting observations stop the fit.

Scoring starts from the initial state for each held-out string. An undefined transition leaves the state unchanged and predicts the most common observed output for that symbol across distinct training prefixes. Ties use the smaller integer. A completely unseen symbol gets zero. This completion rule belongs to our evaluator. Report its influence via coverage, the fraction of all steps whose transition was defined before completion.

From the repository root with the initial probe responses cached in `results/missing/`, run

```sh
uv run --no-project --with aalpy==1.5.2 python -m unittest missing.test_baselines
uv run --no-project --with aalpy==1.5.2 python -m missing.baselines
```

The second command forces offline model access. Each JSON line records a probe cache key, state count, exact traces, correct symbol outputs and covered transitions, with denominators. A missing cache entry stops execution.

| Family | Whole traces | Correct outputs | Covered transitions |
|---|---:|---:|---:|
| Queue | 1/450 | 9,088/11,718 | 9,010/11,718 |
| Inventory | 0/450 | 3,586/11,889 | 8,597/11,889 |

These totals pool three query providers across three variants per family and fifty longer strings per variant. Each provider sees the same held-out strings. The 900 scores share cases and do not provide 900 independent replications. Queue insertions always emit zero, which can inflate symbol accuracy. A single wrong removal suffices to fail a whole trace.

## Scope of the comparison

The passive learner receives an alphabet and observations. The agents also have an informal description, an initial program and arithmetic or list registers. An inventory with unbounded replenishment admits outputs above every observed stock level, whereas this fitted finite-state learner has a finite output vocabulary. Large performance differences here could reflect these priors and representation choices. They cannot isolate the effect of Lean.

The probes come from the agent, so this comparison measures prediction conditional on those probes. Evaluating query design would also require an active baseline with the same reset and symbol budget. [Aichernig, Muškardin and Pferscher, FMAS 2022](https://doi.org/10.4204/EPTCS.371.1) discuss the distinction between active and passive learning from a system's input/output behaviour. If an arm gets further answers after its first three probes, refit on the full visible trace set before calling that comparison matched.
