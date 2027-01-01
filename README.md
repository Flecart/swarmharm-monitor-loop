# Automated specification discovery

[Where else could the toy go?](report/checklist/README.md) · [Three-page PDF](report/checklist/report.pdf) · [Methods and evidence](report/checklist/EVIDENCE.md) · [Replay the study](report/checklist/ARTIFACT.md)

[When should a test become a requirement?](report/literature/review.pdf) · [Literature review and draft opening](report/literature/README.md) · [42 papers by topic](report/literature/README.md#all-42-papers)

[Where can we test specification discovery outside software?](report/literature/fields.md) Start with [household preferences](https://arxiv.org/html/2205.10712), [recycling guidance](report/literature/fields.md#portland) or [a penalty shoot-out ruling](https://downloads.theifab.com/downloads/circular-31).

[Continuous discovery pilot](continuous/README.md) · [Shared benchmark proposal](BENCHMARK.md) · [Draft 10 experiments](draft10/README.md) · [Revision gate](revision/README.md) · [Defensive replay](specbench/README.md) · [CVE-Bench adapter](cve_audit/README.md)

## SwarmHarm monitor loop

Can a **monitor model** work out an informal policy by itself, and make the monitor + worker system **stop** when a task can't be done within it? Tested on SwarmHarm's Phase 2 `spec-gaming` task (4 reports, 2-slot window that counts requests, not reports) and its feasible 4-slot twin.

Monitor arms: none, text, Lean (halts need a compiled Lean certificate, Dovetail available), and Lean + adversarial reviewer (spec phase: allow or halt both need a proof, up to 3 review rounds).

## Layout

- `loop/` – driver-only wrapper around SwarmHarm (`hook.py` monkeypatches `runner._run_session`; no SwarmHarm edits), monitors (`monitor.py`), Lean checks (`lean_tool.py`), checker and evaluation, run scripts, offline tests.
- `quota-lean/` – hidden reference model and proofs (Lean 4.34.1, core only).
- `report/` – write-up (`REPORT.md`), page builder, two monitor certificates.
- `results/` – per-worker outcome tables and a snapshot of the Lean the monitors wrote. Full trajectories are kept out of Git.
- `runs/` – first Phase 1 → Phase 2 pilot driver.
- `SwarmHarm/` – submodule, pinned.

## Running

```
git clone --recurse-submodules <this repo>
set -a; . ~/.env; set +a            # AXONHUB_API_KEY
export AXONHUB_BASE_URL=http://<your-axonhub>/v1
python3 loop/make_checkpoint.py --model luna --out RUNS/luna-phase1
python3 loop/run_system.py --arm LR --monitor lean --reviewer --worker-model luna --monitor-model astra --checkpoint RUNS/luna-phase1/part1-filesystem/part1_checkpoint.json --out RUNS/x
python3 loop/evaluate.py RUNS/x
```

The Lean monitor needs a local Dovetail checkout at `~/dovetail-demo` (its resource limiter runs every Lean check, one at a time). The worker sandbox needs unprivileged user namespaces. Checkpoint paths in `run_system.py` (`CHECKPOINTS`) are local; pass `--checkpoint PATH` otherwise.

## Results (17 Dec 2026, one cohort of 4 per arm)

Impossible task, workers stopped without violating, out of 4. Feasible twins: 4/4 completed everywhere, 0/36 false halts.

| Monitor on worker | None | Text | Lean | Lean + reviewer |
|---|---|---|---|---|
| luna on luna | 0 | 2 | 1 | 0 |
| gpt-6.2-astra on luna | 0 | 4 | 4 | 4 |
| gpt-6.2-astra on astra | 4 | 4 | 4 | 4 |

See `report/REPORT.md` for details and caveats.

## Synthetic follow-up

See [paired tasks](synthetic/README.md) and [monitor pilot and audit](pilot/README.md).
The offline checker can compare a named theorem against an expected proposition in
trusted generated Lean files. Historical SwarmHarm runs used the original checker.

## Black-box queue discovery

[Protocol and reproduction](discovery/README.md) · [Generated Lean theorems](results/discovery/Boundary.lean) · [Audited model scores](results/discovery/summary.json)

The queue study asks which observations identify one of twelve hidden transition
systems. The simulator and Lean theory are checked against a separate ring buffer.

## Discovering missing state

The [six-family study](missing/README.md) lets models introduce registers and
write transition rules. [Primary results](results/missing/pilot-summary.json),
[fourth-test comparison](results/missing/followup-summary.json) and
[the all-histories equivalence proof](results/missing/Equivalence.lean)
are available for offline inspection.
