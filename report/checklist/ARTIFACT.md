# Replaying the checklist study

[Short report](README.md) · [PDF](report.pdf) · [Methods and evidence](EVIDENCE.md) · [Technical PDF](evidence.pdf) · [Original analysis plan](PROTOCOL.md) · [Exploratory plan](AUDIT-PLAN.md)

## Run

From the repository root with CPython 3.12.3, assertions enabled. No credentials, models, GPU, robot simulator or nonstandard packages are needed for the analysis.

```sh
python3 report/checklist/study.py --check
python3 report/checklist/audit.py --check
python3 report/checklist/trace.py --check
python3 -m unittest discover -s report/checklist -v
# Optional, a few minutes on one CPU: refit after omitting each training object.
python3 report/checklist/refit.py --check
```

Remove `--check` to regenerate the outputs rather than byte-comparing them. The first run downloads about 2.8 MB of public Housekeep inputs to the ignored `report/checklist/_input/` directory. For offline use, put `data.npy`, `objects.txt`, `room_recep.txt` and `splits.yaml` there from the [pinned collection](https://github.com/yashkant/housekeep/tree/ff57c791412ef11f1b66cafb242426afaf74f0a3/cos_eor/scripts/orm/amt_data). [archive.py](archive.py) verifies the four SHA-256 digests before inspection. The `.npy` wraps an object pickle: we read literal buffers with `pickletools.genops`, do not execute pickle operations, and cross-check both axes against the text files. Nothing in the upstream repository needs to be installed or executed.

`uv run report/checklist/build.py` builds the three-page article, its three figures, and the separate methods PDF from the Markdown and checked JSON outputs. It uses inline pinned dependencies. Add `--preview` to render each page under `_input/preview/` for inspection. PDF links to project files point to `main` on GitHub. Relative links in Markdown work in the repository. No shared manuscript sources are edited.

## Guide to the two toy forms

In [trace.json](results/trace.json), `sorting_toy.records` contains the six signed ranks for each of the two test records in `television_room` with `bottom_cabinet` first. Form A is local slot 4; B is slot 1. The article calls `sofa_chair` the armchair. Both programs inspected the same locations on these forms, in different orders. Look up `sorting_toy,television_room` in [twins.csv](results/twins.csv) for the matching pair and [stops.csv](results/stops.csv) for the declarations. For the adaptive method (`count`), the extra room-based question distinguishes these two forms. This example was selected after the results were known.

## What the outputs mean

- [study.json](results/study.json): split ledger, ambiguity counts, budget-specific totals and sensitivity checks. `n` counts retained responses, `eligible` means at least one further positive, `possible` sums the smaller of the budget and the remaining positive count. `popular`, `cover` and `typed` count responses with a first hit. `fixed` and `count` are the *numbers of positive answers*, not successful respondents. `_full` includes zero-alternative cases; `_any` requires a positive. The `random_` values are exact expectations up to floating-point rounding. `b1`, `b2`, `b3` are independently fitted policies. `difference` is adaptive minus fixed total; `typed_difference` is richer feedback minus coverage list, in hit counts. Divide totals by `n` for response means; intervals and macro differences are already per response. `long_n` is defined by more than three queryable locations, not three positives.
- [objects.csv](results/objects.csv) and [rooms.csv](results/rooms.csv): paired totals for budget three on test. An object denotes a released object string. A room denotes a **room type**. A win or loss compares counts per response, independent of magnitude. The 132 object groups are the resampling units. The validation split was not used for training or selection. The train score is resubstitution, not an estimate of out-of-sample performance.
- [audit.json](results/audit.json): `twins` is a within-test descriptive bound using object, room and first choice. `certificate` counts target-specific minimum proof sizes. `test` and `val` instead use **only training profiles** in the candidate pool, grouped by room and first choice. `count` denotes the adaptive full-budget policy. `open` means at least one location remained unasked after three questions. `open_stops` thresholds use the number of matching training responses, not distinct sets. `cells` counts distinct room, first choice and ordered transcript combinations among stops. The television-room example under `television` was selected after inspection. `challenge` counts detected errors from a single additional question on all open stops at minimum support one.
- [twins.csv](results/twins.csv): one witness per successful, contradicted test target and policy. `target_slot` and `other_slot` are **zero-based, local** to object and room. Select the corresponding room's rows in the source array, column by object string, and depth by slot. A positive signed rank means yes. `other_extras` is semicolon-separated; `min_certificate` refers to the target, not its partner. Multiple targets can share a witness. Do not pool policies as independent observations.
- [stops.csv](results/stops.csv): every open test stop with at least one matching training response. `support` counts these matches. `misses` counts hidden positives. `room_query` and `context_query` name the two alternative fourth questions; `_hit` indicates a positive. Sum `misses/unasked` for the expected number refuted by uniform selection. A negative challenge may still leave hidden positives.

### Additional checks made during revision

These analyses use the same test data. They were not part of the original plan. Neither the fitted policies nor the six original result files changed.

- [trace.py](trace.py) produces [trace.json](results/trace.json). `overlap` compares the locations actually queried. `differences_when_changed` counts score differences when the queried sets differ. `first_yes_at_question` follows the single policy fitted at limit three, rather than combining different fits. `support_before_question` counts matching training forms just before each step, only where the question was reached.
- `by_yes_count` separates incomplete forms from complete forms with a matching incomplete partner. `ceilings` gives the most complete forms a retrospective lookup table could recognize without ever calling an incomplete form complete. It uses either room, first choice and answers, or those plus object name. The counts apply only to this archive.
- `by_unasked` excludes forms with no training match. Within each room type and number of yeses, `matched_random_wrong` multiplies the observed number of declarations by the fraction incomplete, then sums across those groups. It is an expectation for a descriptive comparison at matched coverage. To count lists still incomplete after the fourth question, select `policy=count` in [stops.csv](results/stops.csv) and count `misses > room_hit`.
- [refit.py](refit.py) produces [refit.csv](results/refit.csv). Each row drops one of the 110 training object types, refits both methods, then scores the same 17,072 test forms. It measures sensitivity to one omission, not independent samples.

## Checks and boundaries

[Tests](test_study.py) independently enumerate fixed subsets for every represented training context, compare the optimizer with direct recursion on all nonempty binary families of three items, verify the strict separation examples and uniform baselines, check the certificate formula by exhaustive subset enumeration on all three-location families, and replay both toy forms, the backpack, all saved witnesses and all open stops against the matrix. They also check the matched comparison, first-yes counts, lookup tables, refit summary and fourth-question outcomes. These tests do not independently establish that every annotator followed instructions or confirm that real people would respond in the same way after a change. The two propositions in the report are mathematical arguments, not Lean results.

The raw input is fetched from the authors rather than redistributed. Cite [Kant et al., Housekeep, ECCV 2022](https://arxiv.org/abs/2205.10712); see the source repository's [license notice](https://github.com/yashkant/housekeep/blob/ff57c791412ef11f1b66cafb242426afaf74f0a3/license.txt). The derived tables are not official Housekeep scores. We did not attempt to link respondents across tasks.

### Upstream notice

MIT License

Copyright (c) 2022, Yash Kant and Others.

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
