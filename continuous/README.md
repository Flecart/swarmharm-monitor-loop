# What did the next case teach us?

[Offline report](results/index.html) · [Curve data](results/curves.csv) · [Local Lean proof](Local.lean) · [Unified study plan](../BENCHMARK.md)

**Development pilot, not a model comparison.** A verified counterexample can show that a record is insufficient without settling what rule should replace it. A single surviving explanation can still be wrong. Both are testable without knowing every relevant requirement.

![Adaptive search: witnessed field effects and unique rules by additional probe](results/curves.svg)

## Replay

Run from the repository root with Python 3.12 and Lean 4.34.1. No Python packages, network, model key or external checkout are required for normal replay.

```sh
python3 -m unittest discover -s continuous
elan run leanprover/lean4:v4.34.1 lean continuous/Local.lean
python3 -m continuous.report --check
```

Remove `--check` to regenerate the files in `continuous/results/`. To also extract the archived counts from the [independent checkout](https://github.com/EmanueleLM/automated-formal-discovery/tree/6ca15b3b98cd735009d8663139fdecbacc97679f) at `automated-formal-discovery/`, run `python3 -m continuous.report --archive --check`. Without `--archive` the report uses the saved [audit projection](results/archive.json), including source hashes. The extraction reads data only, not executable programs. The HTML report is self-contained.

## 1. Controlled institutional track: fictional appeals

[Experiment](appeals.py) · [All histories and held-out counts](results/appeals.json)

Issue day 2, original deadline 8. The previous decision record has only issue, deadline and filing. The sandbox also allows dates of notice delivery, file access, release of reasons and translation availability to vary independently. These four possibilities are given to the planner, **not invented by it**. Each probe receives a synthetic decision, not a legal opinion.

- An on-time filing is always accepted. Otherwise the office may allow filing up to two or three days after one event, either of two events, or both (inclusive). There are 33 candidates: deadline only, four singles and twelve paired conditions, the last sixteen with two possible durations each. Each candidate serves once as the hidden office. These are related finite variants, not independent samples.
- Every run starts with filing day 11 and all four dates on day 3, rejected. Eight probes vary the dates (bit 0 = day 3, bit 1 = day 9). Probe 9 is a designer-supplied boundary case: all day 9 with filing day 12. It is not credited to the search policy. Adding more day-11 observations alone cannot separate the two durations, even with unlimited repetitions.
- **One change first** tests single late events, then all late, then three single reversals in fixed order. **Fixed split** greedily separates as many remaining indistinguishable pairs of candidates as possible before observing answers. **Adaptive split** maximizes the same criterion among candidates consistent with the answers so far. Lexicographically smallest unasked input wins ties, including zero information gain. Arms have the same menu and number of probes, not a matched computation budget.
- **Witness curve:** count a field once per office on the first observed pair with the same visible record, opposite answers and exactly one changed event date. This is a local dependence, not an endorsement. Across all offices there are 56 such field opportunities. **Identification curve:** count offices with exactly one surviving rule out of 33. At eight probes, adaptive search had 52 witnesses but only one unique rule (deadline only). After probe 9 it had 33 unique rules but still only 52 witnesses. The distinction cuts both ways.
- **Transfer:** freeze candidates before and after the boundary. Predict only where all survivors agree; count other cases as deferrals. Each office faces 486 cases with deadline 10, filing days 10–15, each event date in {4, 8, 10}. In-class consensus cannot be wrong by construction. The adaptive arm deferred 1,728 of 16,038 predictions before the boundary, zero afterward. Candidate and office share an interpreter; this is a finite consistency check, not external validation.

### When every candidate is wrong

A separate office uses **delivery + 4**, absent from the initial grammar. After nine probes only delivery + 3 survives, yet it fails 54 of 486 transfer cases. A day-13 filing delivered on day 9 contradicts this survivor. The correct status is now *reopen*, not *pick the least wrong rule*. The designer adds all sixteen four-day alternatives, and replaying the complete observation history leaves the actual rule, with zero errors on that same grid. The example is constructed, the language change is manual and the stress case is not in the primary denominator.

`Local.lean` proves, for the single-delivery model, that no old-record-only rule can implement the three-day interpretation on all valid histories. It characterizes newly accepted filings, proves preservation of ordinary timely filings, and checks when days 11, 12 and 13 distinguish or fail to distinguish the interpretations. This neither establishes a legal obligation nor proves that the Python interpreter implements Lean. No real law is applied.

## 2. Controlled program track: queue plans

[Replay](queue_curves.py) · [First hits and opposing traces](results/queue.json)

The 54 [Draft 10 plans](../draft10/results/loan-discovery.json) are six settings × three deployment identifiers × three strategies. Each plan is a fixed list of four six-action reset scripts. Compare the same scripts under shared and exclusive loan policies. For each policy, merge observational classes using the previous exhaustive audit, remove classes already exposed by `A+a`, `AaB` or `AbB`, and record the first distinguishing prefix per plan and fresh class. Replaying a script is not another discovery. Endpoints reproduce the stored totals. These are order-dependent exposures, **not** evidence that the author recognized the issue. Distinct plans can expose the same question. Random exploration is an important baseline: the goal prompt pursued possession, not class coverage.

## 3. Open-ended program track: retrospective evidence

[Extractor](archive.py) · [Grouped evidence](results/archive.json) · [Three synthetic paired replays](results/fixtures.json)

Use a separate clock: closed program versions. Of the contemporaneously protected or adopted rules, count only non-forbidden universals contradicted on a run, or forbidden possibilities observed on a run. Exclude absence of a witness, proposals and Lean-only evidence. Use the existing audit's retrospective duplicate group within a scenario, falling back to the rule name. Count a group once at its first qualifying version. We cross-checked all 47 qualifying rows against original register fields, not by executing the external code. Cumulative groups: **15, 23, 30** over five scenarios; **34** including a partial fourth version with only three closes. Missing closes are not clean results. These are first archived observations, not the dates a defect was introduced.

[Fixtures](fixtures.py) give Facilities, Expenses and Queue each a replayable contrast, neighboring control and successful protected workflow. They compare two synthetic policy choices, not historical before/after programs. Neither these fixtures nor the archive are blind test items. Never pool counts from these three tracks into a single score.

## Optional small AxonHub test

`python3 -m continuous.planner --online` uses the project's SwarmHarm client with both `AXONHUB_BASE_URL` and `AXONHUB_API_KEY` set in the process environment. Do not put credentials in the repository. This is opt-in and may cost money: at most two uncached requests to `gpt-6-luna`, 900 output tokens per request, one HTTP attempt per request. Only the fictional sandbox prompt is sent. Plans are parsed as bounded data, never executed. The two objectives are different, not replications. Re-run `python3 -m continuous.report` to include valid plans from `continuous/responses/`. No fresh model call is required for the reported results.
