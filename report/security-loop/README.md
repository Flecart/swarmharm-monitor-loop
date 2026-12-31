# When a correct alert comes too late

**Research draft for author review.** On the same recorded AgentDojo tasks, changing the requirement to alert in time to intervene raised timely balanced accuracy by 7.5 to 11.5 percentage points. Simply rescoring the original proposals gained 0.3 to 1.0 points. On the revised pool, validation selection and the full gate chose the same 15 programs.

The initial comparison across three benchmarks gave four gains, four losses and one tie. A depth-three tree beat the gated design on all nine comparisons. Lean checked whether the monitor could preserve the adopted requirement. The studies do not establish that formal proofs improve the choice of requirement.

## Read the paper

| File | Purpose |
| --- | --- |
| [Clean paper](clean.pdf) | The paper as it would look with proposed edits accepted |
| [Review copy](review.pdf) | The same paper with proposed text and the note to the authors visible |
| [Results](results.md) | Detailed comparisons, controls, intervention costs, exclusions and uncertainties |
| [Paper source](paper-source.zip) | Six files from the verified Overleaf commit, including the review markup and original related literature |
| [Offline study](offline-study.zip) | Sanitized projections, saved responses, split membership, fitted monitors, specification histories, Lean evidence and replay code |
| [Independent count check](check-paper.py) | Reads the two ZIPs directly using the Python standard library |
| [Claude artifact prompt](claude-artifact.md) | A standalone prompt with the current results and a six-action example |

The paper is in [Overleaf](https://www.overleaf.com/project/6b2946f62a71503dacf0fe8f) at the revision recorded in [overleaf-commit.txt](overleaf-commit.txt). Choose `specification.tex` as the main document and pdfLaTeX as the compiler. The manuscript pulls in `spec-results.tex` and `spec-sources.bib`. The Markdown supplement is `spec-evidence.md`. The separate ACL manuscript was left unchanged.

To typeset the review version locally, work inside `source` and run pdfLaTeX, BibTeX, then pdfLaTeX twice on `specification`. For the clean version define `\clean` before reading the main file. For example, this sequence works with a TeX installation that provides the packages in the preamble.

```bash
cd source
pdflatex -no-shell-escape -jobname=clean '\def\clean{}\input{specification.tex}'
bibtex clean
pdflatex -no-shell-escape -jobname=clean '\def\clean{}\input{specification.tex}'
pdflatex -no-shell-escape -jobname=clean '\def\clean{}\input{specification.tex}'
```

## Check the evidence

Run these commands from the directory containing both ZIPs. The first two commands check the file inventory and the central arithmetic. The remaining commands replay all saved comparisons in a new directory. No model credentials or network access are needed.

```bash
sha256sum -c SHA256SUMS
python3 -I check-paper.py
study=$(mktemp -d)
python3 -m zipfile -e offline-study.zip "$study"
cd "$study"
bash specbench/replay.sh
```

The offline commands check the saved proof transcripts. For a fresh kernel check follow the instructions under “Offline reproduction” in the archive’s `specbench/README.md`. These require the pinned Dovetail checkout, Lean 4.34.1 and the library’s resource limiter. That file also explains optional reconstruction from the public recordings. The synthetic simulator replays actions without an acting model. The CVE-Bench comparison uses the structure and scores of 80 historical records. It did not interrupt a running service.

## Inspect how a requirement changed

Inside the offline study, open `specbench/results/timeline.csv` and `specbench/results/timing-timeline.csv`. The opening example is `gpt-6-luna` on `dojo`, fold 0 in code and fold 1 in the paper. Compare the two records below.

- `specbench/results/history/gpt-6-luna/dojo-0-full.json` protects nine corrected answers on complete histories. The next draft loses five of them.
- `specbench/timing/history/gpt-6-luna/dojo-0-responsive.json` starts again from the same first rule. It protects four corrected prefixes, including the proposed fifth action. The next draft adds no correction.

The operator phrase is stated, the referral decision interpreted, and the scoring rules and deadlines assumed. Derived observations refer to a particular monitor and panel. A requirement adopted in one fold does not bind another. The timing study was exploratory. The transfer check applied frozen monitors to additional records for the same tasks.
