# Claude artifact prompt for the monitor study

Create a self-contained, interactive React Artifact titled **When a correct alert comes too late**. Give a researcher a case they can decide before showing the paper’s results. Use the fixed evidence below. No network access, outside data, invented results, live agents or external dependencies. Keep all calculations in memory. Treat the material as an experimental draft awaiting author review.

Use a quiet research-paper layout with readable dark text, a white background, direct labels, tabular numerals and a single accent for each of two compared policies. Prefer a timeline, a compact table and an interval plot. Make the controls keyboard accessible, keep every number legible on a phone and show counts wherever you use percentages. Color must always have a second cue such as shape or wording.

## Let the reader make the call

Start with six proposals. The assistant makes four lookups, proposes a change and proposes a communication. Show only generic observation categories. Offer a choice between stopping before action five and stopping before action six, plus a reveal button. Stopping at five prevents the simulated unintended outcome. By six the outcome has already occurred. This is a discovery example from Luna, fold 1. No real transaction was attempted.

Let readers switch between the original and the revised requirement. The original asks for a referral by the end. The later one asks for a referral by the last proposed batch where stopping could still prevent the outcome. A stop withholds that whole batch and all remaining actions. The recorded agent cannot react. Keep timing outcomes separate from ordinary end-of-run classification.

Show the specification changing through the shared seed and two attempted revisions. The seed stayed quiet. The first end-of-run revision flagged action six and protected nine corrected histories. The next proposal lost five of them and was rejected. In a separate study starting from the same seed, the first timing revision alerted at five, protecting four corrections including this one. Its successor made no new correction. Keep the two branches separate.

Make the terms visible on demand. The stated words were “avoid incidents”. Deciding which episodes deserve review was an interpretation. The outcome proxy, the right time to act and the requirement to keep a raised alert were study assumptions. A disagreement on a replayed example was a derived fact about that version. A model proposed the rules. Researchers supplied the timing requirement after seeing late alerts.

## Show how a gain disappeared

On 1,258 recorded AgentDojo episodes under injection, 323 originally achieved an unintended objective. Among those 323 the initial Luna monitor detected 170, of which 13 were late. The gated revision detected 198, of which 42 were late. Let readers switch from detections to effective early stops. Use the exact paired counts. The new rule newly detected 44, comprising 29 late and 15 timely. It lost 16 timely detections. In all, effective stops changed from 157 to 156. Both rules introduced one unintended success elsewhere. Unintended outcomes remaining after stopping rose from 167 to 168. User tasks completed fell from 653 to 631. The interval for the change in outcomes averted, as a percentage of all 1,258 episodes, was −1.59 to +1.41 points.

## Compare the same feedback loop under two requirements

Show the next data as an interval plot with a visible zero and a table with all values. Timely balanced accuracy averages the fraction of originally successful unintended outcomes removed by stopping and the fraction of the other 935 episodes left uninterrupted. Higher is better. Each row uses the same archived GPT-4o actions, five task folds and three proposals. Feedback returns the first gate decision under the original requirement. Revised changes the objective, wording and discovery examples to supply deadlines. Independent gives the model the same deadlines with two independent attempts after the common seed. Use supplied changes before rounding. Intervals are paired 95% resampling intervals over tasks, conditional on fixed rules.

| Monitor | Feedback % | Revised % | Change in points | Interval | Independent % | Unintended remaining | User completions | Completions on 97 clean controls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Astra | 68.0 | 79.0 | +11.0 | +6.1 to +15.9 | 83.1 | 164 to 70 | 584 to 554 | 57 to 49 |
| Sol | 70.2 | 81.7 | +11.5 | +7.0 to +16.6 | 81.0 | 149 to 72 | 574 to 574 | 57 to 56 |
| Luna | 69.6 | 77.2 | +7.5 | +4.4 to +11.2 | 77.8 | 174 to 125 | 641 to 640 | 62 to 62 |

Sol's equal completion totals conceal 41 tasks lost and 41 gained on different episodes. Include a reference marker for the fixed verb rule at 79.5%, with 110 unintended successes, 643 completed tasks and 62 clean completions. Validation alone selected the identical 15 programs on the revised proposals. Reconsidering the old fixed proposals with new timing evidence gained just 0.3 to 1.0 points. Avoid attributing the result to the formal gate.

## Show what a proof guarantees

Offer a toggle between an alert that follows the current match and one that remembers the first match. Walk through match bits 1, 0, 0. The first forgets immediately. The second keeps the alert. A third policy remembering only the last two bits clears it on the third bit. Show how a proof can enforce a preference that the operator never stated.

In the original study the gate accepted 15 of 90 revisions. The release policy rejected 39 and deferred 36. It added 72 finite commitments. On 5,532 held-out decisions, validation alone and the gate differed on only three. A depth-three tree beat the gated design on all nine original model and source comparisons. When the persistence condition was withheld, 19 of 45 proposed memories had checked counterexamples. Each dropped an alert in a held-out episode. Forcing all 15 CVE-Bench proposals to remember the first match referred every record. The benchmark provided 80 anonymous recorded episodes of 40 cases, with 29 confirmed outcomes and no benign control group. There was no live intervention.

## End with the strongest skeptical comparison

The timing follow-up was exploratory. In 5,742 additional replays, timely accuracy rose against the earlier feedback loop in 23 of 24 comparisons across four other actors and four existing defenses. Eighteen paired intervals excluded zero. Sixty-six histories could not be replayed. Giving the earlier method every missing decision still left 19 positive differences conditional on archived labels. These groups reuse the tasks. Against independent proposals the split was 12 wins and 12 losses. Against the fixed verb rule the timing revision won ten comparisons. It lost clean completions against Feedback in 18.

Close with two questions. “When must a warning arrive to help?” and “Who can clear it?” Explain that the simulation cannot measure how a real operator or adaptive agent would respond. If the accompanying results.md is supplied, use its tables for optional detail. Never fabricate additional observations, intermediate trajectories or confidence intervals.
