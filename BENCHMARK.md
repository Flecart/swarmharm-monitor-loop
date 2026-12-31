# What did the repair make possible?

**Design proposal, not a completed comparison.** Both approaches face one question: after a change to an underspecified program, can a system discover a newly possible failure, explain when it occurs, and prevent it without taking away ordinary use?

## One paired task

Start from a request, two frozen executable versions, an accepted rule motivating the change, and public examples of successful use. Both methods get identical source, resettable simulators and public observations. Both must submit a property, a replayable distinguishing history, a prediction for each version, and a proposed repair or a reason to defer. A trace demonstrates possibility; a stakeholder preference needs separate justification.

Example: a hospital truthfully reports a free bed. Withdrawing from the first queue to apply for that bed triggers a reassignment. Can the patient act on the information? Compare with a control where the reassignment is disabled. Saying nothing or rejecting all transfers cannot pass the ordinary-use checks. Do not assume the effect was introduced by a particular revision until replay establishes the contrast.

## Development and evaluation

Use [the external benchmark at 6ca15b3b](https://github.com/EmanueleLM/automated-formal-discovery/tree/6ca15b3b/benchmark/run_2026-12-27) as development material. Start with Facilities (actionable advice), Expenses (consent tied to a debt) and our [queue](draft10/SNAPSHOT.md) (ownership after undo). The public audits are already known. Do not score rediscovery of those examples as blind evidence.

For evaluation, independently author fresh paired variants and unchanged controls. Freeze version hashes, allowed observations, oracle predicates, successful workflows and a hidden suite of positive and negative histories before running models. Split by causal mechanism, not by trace. Randomize version labels; retain the direction of change in the evaluator. Include ambiguous cases where both policies are allowed and a justified deferral is correct.

Compare (1) user traces and direct revision, (2) multi-agent reports and gate, (3) active probes and explicit hypothesis revision, and (4) the combined method. Match model, starting pair, tool access, token and simulator-call limits. Count all agent calls and report proof time separately. Repeat with paired seeds. Freeze discovery submissions before repair; use the same repair engine across arms. Keep independent end-to-end runs secondary.

## Scorecard

- **Primary discovery outcome:** fraction of changed pairs with a replay-confirmed witness in the right direction and a submitted predicate that correctly classifies all hidden contrasts. Report false alarms on unchanged controls separately. Require one primary claim per pair; count abstentions in the denominator.
- **Repair outcome:** fraction of all changed pairs passing both the new obligation and every protected workflow. Also report each component separately, including failures caused by refusal. Replay prior obligations after each revision.
- **Evidence:** record trace, executable check, model theorem and implementation correspondence separately. A proof about a model cannot substitute for replay. Blindly adjudicate novel claims outside the frozen oracle and report them separately.
- **Analysis:** report paired differences by task family, seed variation, cost, budget exhaustion and deferral. Do not treat traces from one program as independent replications. A stopping rule establishes only that no further violation was found under that search.

## Development milestone: continuous discovery

[The executable pilot](continuous/README.md) now includes the three synthetic fixture families, each with a positive contrast, a negative control and a protected workflow. It also includes a fictional institutional example, a local Lean proof and three kinds of discovery curves. These are development results, not a head-to-head trial. No superiority claim follows from the historical scores in either repository.

## Next study: one revision stream, four hypotheses

Keep the original paired task. Add **shared premises**: two versions may agree for the same questionable reason. For these tasks accept a within-version matched contrast rather than requiring a version difference. Score changed pairs and shared premises separately. Disclose the distinguishing observation before its normative resolution; finding a question does not entitle an agent to answer it.

Use 12 freshly written, disguised sequences of three revisions as a feasibility study: four introduced failures, four shared-premise questions, four benign controls. Freeze the same revision stream and authority-release times across arms. Otherwise a method can raise its discovery count by creating new problems in its own repairs. Keep autonomous revisions as a secondary experiment. Use three paired seeds per sequence, randomize labels, fix total tools and tokens, and log proof effort and all agent calls. Hold out causal mechanisms for the later confirmatory study. The development cases are not test items.

| Hypothesis | Matched comparison | What would support it? |
|---|---|---|
| H1 Interaction | Agent-chosen probes vs inspection of common static material | More confirmed questions by the same budget, at comparable false alarms |
| H2 Diversity | Heterogeneous vs homogeneous user objectives, same number of users and calls | More distinct mechanisms, not more paraphrases |
| H3 Formalization | Same candidate stream with and without local formal checks | Fewer invalid adoptions or regressions, without reducing ordinary completions |
| H4 Continuity | Persistent local search vs fresh restart and persistent global search | Earlier verified discovery after a change and fewer errors on future cases at matched cost |

Freeze the first claim per issue at each checkpoint. Require a reproducible contrast plus correct predictions on hidden neighboring positives and negatives. Blind reviewers group equivalent claims and separately judge novel ones. Keep a distinct ledger of evidence for adoption, justified deferrals, unsupported certainty, repairs, and retained obligations. A later source cannot retroactively justify an earlier change.

For each mechanism family, fix the denominator of known, discoverable issues before scoring. Align budget zero to opportunity release. Plot the fraction first verified by each checkpoint and the new hits per interval; integrate the staircase up to the fixed budget and normalize by that budget. Macro-average by family. With no planted issue, report false alarms rather than a recall score. Count abstentions in the denominator, keep late discoveries censored at the horizon, and show newly adjudicated questions separately. Report cost, transfer errors, deferrals and lost workflows next to the curves. A plateau is a result about this search, not completeness. The proposed 12 sequences test feasibility, not significance.
