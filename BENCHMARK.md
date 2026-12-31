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

The first milestone is a replay fixture for each development family with one positive contrast, one negative control and one protected workflow. No superiority claim follows from the historical scores in either repository.
