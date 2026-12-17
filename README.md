# SwarmHarm monitor loop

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
