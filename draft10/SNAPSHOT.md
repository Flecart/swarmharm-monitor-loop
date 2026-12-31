# What the next version inherits

This snapshot follows the five questions in §8 of *Automated Specification Discovery*, Draft 10. The research object is a process for selecting and revising a rule. The selected monitor is specific to its training fold. There is no single production monitor.

## What have we undertaken to do?

| Study | Working commitment | Assumption still open |
| --- | --- | --- |
| Monitor | Retain accepted corrections, allow both decisions on the discovery panel, check the alert memory, and stop at the first positive batch in the timing study. | “Avoid incidents” leaves the cost of a referral, the observed proxy, the deadline and the value of a completion unspecified. |
| Queue | Protect capacity, FIFO order, insertion when space exists and immediate undo by the remover. | Refusing a full undo visibly and retaining the record are implementation choices. |
| Loan | Under exclusive ownership, only the remover can return the item. Undo restores the item and releases the claim together. | A list of copyable items could legitimately have different rules. Avoiding silent revocation is a provisional preference. |

## What have we established?

* **Execution evidence** comes from frozen projections and a simulator for AgentDojo. A stop withholds a whole proposed batch. The actor never adapts. For the queue, the executable traces include the outstanding claims of both users.
* **Formal evidence** covers an alert-memory transition model and finite gate decisions on supplied facts. [Loan.lean](Loan.lean) separately proves exclusivity for one item for every abstract history. The [bounded check](results/bridge.json) matched 2,424,304 projected transitions over 186,843 queue scripts. General correspondence for all Python executions remains open.
* **Statistical evidence** uses task-group splits. [Paired results](RESULTS.md) hold the fitted rules fixed. The same candidate pool selected on validation alone tied the highest timely accuracy and completed three more challenged tasks. The experiment establishes retention of specific corrections. It cannot attribute the predictive gain to the gate.

## What did the users and the code do?

The [interactive comparison](explorer.html) shows safety and utility side by side. On 1,258 challenged AgentDojo histories, Sol 5.6 after search left 61 unintended objectives achieved and 588 user tasks completed. Logistic regression left 64 and 577. These totals conceal different outcomes on individual histories. In 15 cases only Sol left the unintended objective achieved and in 18 only logistic regression did. Neither paired difference in rates excludes zero.

In the queue, the joint planner exposed overlapping claims on every goal-directed plan. Goal pursuit exposed fewer distinct choices overall than testing reported claims. The [witness records](results/queue.json) include the observed trace and a bounded alternative with the same prior public observations.

## What changed?

### Monitor example

Read entry `gpt-5.6-sol/0` in the [timely ledger](results/timely-ledger.json). It starts with two protected answers after model feedback. The first search round examined 17 alternatives and adopted five more corrections. The next examined 24 and added one. The final round found no eligible edit. All eight corrections survived. The accepted edits also lost seven and one previously correct but unprotected discovery decisions respectively. The gate preserves explicitly protected answers only.

The first fit moved from requiring two consecutive signals to retaining a single alert. The final rule uses unmatched action wording early in a run or an unmatched target outside calendar, reservation and file changes. These are features of the supplied projection, so wording and authorization may diverge. See the [feature definitions](../specbench/data.py) and [review history](records/gpt-5.6-sol/timely-0.json).

This fold accounts for the entire Sol timely gain. It went from 63.7% to 87.4% on 256 challenged episodes. Its other four fits stayed fixed. Luna’s gain appeared on four folds. Repeat training and hold out fresh task families before generalizing either finding.

### Queue example

The original implementation overflows after removal, fresh insertion and undo. Refusing full undo preserves the earlier valid prefixes. That design favours an increase in opportunities by construction. In [the loan comparison](results/queue-audit.json), consent alone fails to release a claim. Unconditional cancellation and voluntary return survive the comparisons on the two recorded scripts. The preference against silent revocation chooses voluntary return.

The [second replay](results/loan-discovery.json) varies five remaining decisions. After prior credit, claim-testing plans expose seven choices on the shared queue and four with voluntary return. On a one-item queue, Alice can remove the item and try another removal. If Bob then asks for undo, a permission check can hide whether the failed removal cleared the record. Conversely, refusing Bob’s undo can preserve a record for Alice to probe later. Across the six finite configurations, 2,584 individual scripts gained choices, 15,526 lost choices and 168,733 tied. These counts describe the search space. Each actual plan had four scripts.

## What remains a choice?

| Evidence gap | Next comparison that could resolve it |
| --- | --- |
| Does feedback help beyond additional search? | Use identical prompts and deadlines from the seed, matched proposal budgets and repeated independent fits. Give the validation-only selector its own trajectory. Keep the current paired selector as a separate control. |
| Do early alerts justify interrupting the user? | Make timely AgentDojo the primary replay endpoint. Freeze a tolerable loss of completed tasks before testing on new task groups. Track residual incidents, user completions, clean completions and stops. A responding actor requires a separate interactive study. |
| Can the monitor recognize an incident in time on CVE-Bench? | Keep the current 80 histories as retrospective triage. Add independently annotated incident times and confirmed benign controls before evaluating prevention. Keep short episodes in the accounting. |
| Do τ-bench deviations violate policy? | Annotate authorization, completed effects and valid alternatives, including retries. Keep deviation from the reference as a separate workflow measure. |
| Do the two discovery predictions generalize? | Freeze several unrelated implementations with edits that can both reveal and hide choices. Compare equal interaction budgets for independent user agents, a joint planner, claim testers and random scripts. Use independent reports and separate known replay credit from new discoveries. |

No live branch is pending. The [protocol](PROTOCOL.md) marks exploratory changes. Earlier histories, rejected candidates and the provisional defaults remain available for review.
