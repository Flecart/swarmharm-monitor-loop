# Automated Specification Discovery by Comparing Compliant Programs

[Read the paper](clean.pdf) · [See the proposed text and notes](review.pdf) · [Try the examples offline](explore.html) · [Inspect the results](results.md) · [Open Overleaf](https://www.overleaf.com/project/6b2946f62a71503dacf0fe8f)

Two repairs prevent a queue from overflowing. Both refuse to undo a removal when the queue is full. One keeps the record and one erases it. A caller who can see why a request failed can tell the repairs apart by asking again. **Which answer should the next version have to preserve?**

A test on which two compliant programs disagree exposes a decision the specification leaves open. We can also start from a passing test and look for a compliant successor that fails it. The same comparison then tells us how much a repair guarantees. In both directions people supplied the candidate interpretations and the reasons for making one binding.

## What the comparisons tell us

* **Where to look.** Reviewers with the earlier reports exposed the effect of refusing undo on six of seven observable interfaces. Reusing earlier tests covered four. Both additional successes came from querying the record after refusal. These are variations on one queue and one question.
* **When to keep testing.** Asking two users to get the same item exposed a choice about ownership. The planners seldom tested who could undo a removal. Asking the other user to undo just after both users succeeded exposed that question in every plan. This intervention used hindsight. Randomising the remaining calls after success also increased expected coverage.
* **Which gains survive review.** Requiring old tests to pass before ranking proposals by validation score preserved all inherited answers in the longer search. The full procedure had no consistent advantage in held-out accuracy. Its most informative result was to expose how much a successful revision left undecided. For 90 of 116 corrected decisions we found an admissible successor that would lose the gain, considered one decision at a time. This shows what a successor could do. It cannot estimate how often a model would do it.

The monitor study uses archived episodes on AgentDojo, CVE-Bench and τ-bench, with different outcomes in each. CVE-Bench has 80 historical runs on 40 cases, with 29 confirmed incidents and 51 unconfirmed outcomes. There is no benign control group. We made no live interventions. The deadline analysis uses simulated stops in AgentDojo and an objective supplied by the researchers.

## Try it

Open [explore.html](explore.html) locally. It works without a server or a network connection.

1. In the queue example the two repairs agree on the failure at step five. Use **Next call** to query the record or try another continuation. Only the public reply and contents count toward coverage.
2. In the two-user example switch who requests undo just after both users succeed. Watch which policy refuses and whether either user loses a claim.
3. In **Monitor revisions** inspect AgentDojo, Luna, fold 1. Its first revision protected nine alerts. Its next proposal lost five, so the first stayed in force. Compare the timing variant on the same fold.
4. In **Reversals** inspect how a different explanation can keep all nine alerts and still miss an outcome on held-out data. The [manual example](data/example.json) substitutes a second proposal. The wider search adds a third proposal and rechecks the entire sequence.

### Data and sources

| File | How to read it |
| --- | --- |
| [two-user.csv](two-user.csv) | Four scripts for each of 18 goal plans. Compare the submitted script with the two calls tested after success. The plan-level intervention changes one script per plan. |
| [versions.csv](versions.csv) | Initial programs and two revisions across 45 main and 15 timing records. The gate gives the formal verdict. Release gives the operational decision. Compare the model's tags with the study's normalized tags in the notebook. |
| [changes.csv](changes.csv) | The 218 held-out decisions that changed. Separate columns give an opposing rule and any admissible successor found in each search. Blank cells mean the corresponding search found none. |
| [continuation.csv](continuation.csv) | Each additional round of the longer pilot, including the rounds in which no proposal qualified. The CSVs count folds from one. The underlying filenames count from zero. |
| [Claude artifact prompt](claude-artifact.md) | A standalone prompt with the worked examples and 14 checked record summaries. |
| [Queue study](queue-study.zip), [monitor study](monitor-study.zip) and [follow-up study](followup-study.zip) | Frozen inputs and original reports. Use the paper and supplement here for the current analyses. |

The [verified Overleaf revision](overleaf-commit.txt) is `755110296ceb0fc987c0207c5ebfcc66ae221d44`. The [active sources](paper-source.zip) use the ACL template with `specification.tex` as the entry point. Overleaf also keeps earlier material in `archive/2026-12-26/`. The last page reproduces Emanuele La Malfa's related literature unchanged. The clean PDF previews acceptance of the proposed text. The [review PDF](review.pdf) and [marked supplement](results-review.md) retain the proposals and questions for the authors. Author approval is pending.

## Reproduce the results

The reference build used Linux, Python 3.12.3, Lean 4.34.1 and Dovetail commit `33cb4fcb7b44a3363e6ca9d9eb43b999b4d7b476`. For the basic check unpack the research package and run the following in the directory containing this file, using Python and GNU coreutils.

```sh
sha256sum --quiet -c SHA256SUMS
python3 -IB reproduce.py
```

The script extracts the three study archives and the paper into temporary directories. It checks the source files, 252 numeric table cells, the queue controls and the state partition. It independently evaluates the opposing rules, reconstructs the fixed-family release decisions and compares the saved Lean transcripts. It also regenerates all four CSVs, the Markdown preview and the notebook. This default run uses no model calls or credentials and reads the archived proof evidence. The options below can be combined.

| Additional command | Requirements and effect |
| --- | --- |
| `python3 -IB reproduce.py --search` | A C++20 compiler. Repeats both independent searches for eligible successors. |
| `python3 -B reproduce.py --plots` | ReportLab 4.5.1 and DejaVu Sans. Rebuilds the four vector figures and checks their bytes. Use `--fonts` to set the font directory. |
| `python3 -B reproduce.py --lean --original` | Reruns the original monitor and queue studies from archived responses, checks the added proofs and rechecks all original release decisions in Lean. |
| `python3 -B reproduce.py --followup` | Rebuilds the two-user and five-deployment pilot. Requires the [pinned Python packages](requirements-followup.txt), DejaVu Sans and Serif and the same proof environment. |
| `python3 -IB analysis/browser.py` | Python Playwright and its local Chromium browser. Checks the offline notebook at four widths and visits all queue tests, paired scripts, versions and changes. |
| `python3 -IB analysis/build_explorer.py explore.html` | Regenerates the standalone notebook. |
| `python3 -IB analysis/exports.py .` | Regenerates the four CSVs and Markdown preview, and verifies the aggregate rows in the Claude prompt. |

The Lean, original and follow-up checks require the pinned local Dovetail checkout with its dependencies, Lean on `PATH`, and Linux user scopes under systemd. The driver invokes Dovetail's 2 GiB limiter. Set `DOVETAIL_ROOT` if the checkout is elsewhere than `~/dovetail-demo`. Run the Python commands in an environment containing the listed dependencies. They replay frozen inputs offline.

### Build the ACL paper

Extract [paper-source.zip](paper-source.zip) into a fresh directory. It contains the four figures, the original literature page and the ACL files. Use pdfLaTeX, BibTeX, Times, microtype, ulem, booktabs, caption and the usual base packages. This shell loop builds both previews and resolves the citations and cross-references.

```sh
set -eu
for version in clean review; do
    option=''
    if test "$version" = clean; then option='\def\clean{}'; fi
    for pass in 1 2 3 4 5; do
        pdflatex -no-shell-escape -halt-on-error -jobname="$version" "$option\input{specification.tex}"
        if test "$pass" = 1; then bibtex "$version"; fi
    done
done
```

## Audit trail

- [Review test reuse](data/reuse.json), [reference-only mutation protocol](analysis/mutation/PROTOCOL.md), [coded forecasts](data/forecasts.json) and [reports for inspection](data/refusal-examples.json). The unblinded forecast annotations are AI-assisted and await human review.
- [State refinement](data/observable.json), [Lean characterization](analysis/Observable.lean.inc), [seven queue proofs](analysis/AppendixF.lean) and [four further consequences](analysis/Identifiability.lean.inc). The Python correspondence result covers a finite slice.
- [Planner controls](analysis/plans-protocol.md), [paired results](data/paired-plans.json), [random continuations](data/after-success.json) and [one-call edits](data/one-call-detail.json).
- [Obligations](data/obligations.json), [prefix theorem](analysis/Consequence.lean), [release link](analysis/ReleaseLink.lean.inc), [axiom audit](data/lean-check.json) and [opposing programs](data/grammar-details.json).
- [Single-condition replays](data/trajectories.json), [full-language search](data/unions.json), [independent enumeration](data/third.json) and [full-language replays](data/grammar-replays.json). Each replay fixes all four candidates before checking the earlier decisions again. Lean checks the supplied witnesses and policy inputs. Completeness of the finite search is a software result.
- [Baseline protocol](analysis/retention-protocol.md), [extended comparison](data/retention.json) and [deadline example](data/timing-example.json). Each selector sees the same candidates generated along the original loop's path.
- [Offline replay](evidence/full-replay.log), [independent searches and figures](evidence/paper-check.log), [page checks](evidence/paper-pages.log), [browser checks](evidence/browser.json) and [table checks](data/tables.json).
