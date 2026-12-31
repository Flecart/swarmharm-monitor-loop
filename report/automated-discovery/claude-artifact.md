Build one working interactive Claude Artifact titled **Automated Specification Discovery by Comparing Compliant Programs**. Return the artifact itself. Use a single self-contained React component with inline styles and SVG, no network, external assets or uploads. Everything needed is below. Design a compact, responsive research explainer with generous spacing, readable type, keyboard controls, clear focus indicators and direct labels alongside colour.

Open by adapting Emanuele La Malfa’s proposal into a challenge for the reader. “Can two programs meet the same requirements and still disagree?” Explain that the original queue held ten items. Removing one, inserting another and undoing the removal produced eleven. That refuted the program’s capacity claim. The requirement remained binding. Two supplied repairs now refuse that undo. Can the caller tell which one remembers the item?

## 1. Find a distinguishing test

Use the study’s smaller capacity-two queue. Show **Keep** and **Clear** side by side, front on the left. Start on interface 1 immediately after running `APBBU` from empty. Both show [B,B] and failure. Invite the reader to predict the next query, then press Q. Highlight the first public divergence in a scrollable paired trace. Offer six labelled action buttons, editable test strings up to twelve actions, step, back, reset and replay. Hide saved records behind “Inspect private state”. Revealing them never counts as a public difference.

Simulate each policy independently. Start empty without a record. Every action reveals contents and reply.

- A or B appends that item and reports success if space permits. Full insertion fails. Neither changes the record.
- P removes, returns and saves the front, replacing any record. E removes the front and returns success. On empty, both fail without changing state.
- U without a record reports failure or a distinct missing-record error. With a record and room, prepend the saved item, clear the record and report success. With a record and no room, fail. Only Clear erases the record on refusal.
- Use three toggles. Add 4 if successful E preserves the record, otherwise E clears it. Add 2 for the distinct error. Add 1 if Q reports record presence, otherwise Q returns length. Replay the same input after any toggle.

Provide presets 1 with `APBBUQ`, 2 with `AAPAUU`, 4 with `AAPAUEU`. Offer “Find shortest test” using breadth-first search of paired states from reset in ABPEQU order. Visit each pair once. Only interface 0 is equivalent. Explain how freeing space there destroys the distinction.

Report that reviewers seeing one repair and earlier tests exposed this choice on 6/7 observable interfaces. Fresh review found 5/7 and first-test reuse 4/7. One ambiguity spans seven interfaces. These tests reveal no user preference.

## 2. Keep the success and change one call

Offer a separate, smaller example. A queue of capacity one starts with item 1. Alice removes it, Alice undoes the removal, and Bob removes it. Undo restores the item without cancelling its earlier claim in this example. The reader can choose who asks to undo Bob’s removal. If Bob asks, both queues accept. If Alice asks, the shared queue accepts and the remover-only queue refuses. The successful prefix and the user claims stay fixed in both replays. Use plain names on screen.

In a post hoc test on 18 model plans, we set the call right after both users got a claim to undo in just one of four scripts per plan. Asking the remover left the total at 20 exposed choices across plans. Asking the other user raised it to 38 without losing any earlier discoveries. The evaluator knew which choice to probe. In a separate calculation, replacing all calls after success by uniform choices raised coverage from 1.1 observed to 2.9 expected choices per plan. Use one comparison at a time. Never present these controls as actions selected by the models.

## 3. Fix the test and vary the program

A monitor decides whether to refer a recorded episode for review. Researchers supplied the adoption policy. Across 45 separate records, 15 of 90 revisions were adopted. Protecting 72 corrected discovery outputs, 37 alerts and 35 quiet answers, binds successors within their own records. Keep these separate from held-out decisions.

Build a selectable comparison chart from the following measured rows. Columns give record, protected outputs, changed decisions, open decisions, then individual and joint maxima for one conjunction, followed by individual and joint maxima for up to three conjunctions. Decode the first letter as CVE-Bench, AgentDojo or τ-bench for C, D or T, the second as Luna, Astra or Sol for L, A or S, and the digit as fold. The remaining 31 records contribute zeros.

```
CL2,4,3,0,0,0,0,0
CA3,7,6,1,1,1,1,1
CL4,3,2,1,1,1,1,1
CS4,14,10,8,4,2,8,5
CS5,10,3,2,0,0,2,2
DL1,9,52,52,39,22,52,40
DA1,1,3,3,3,2,3,3
DL2,4,17,14,3,3,13,12
DA3,3,2,2,0,0,2,2
DS3,5,53,37,25,25,37,30
DA4,1,7,7,0,0,7,7
TL1,6,42,40,23,22,40,35
TA1,4,12,7,1,1,7,7
TA5,1,6,5,5,5,5,5
```

Default to the full language across all records. Highlight the 90 of 116 gains that could each be lost. Show a separate control for the single-conjunction search. Let readers select DL1 to see why 52 individual reversals can yield at most 40 together. Compute totals and forced = changed − open. Show one question per view with direct labels. Never stack overlapping counts or infer per-record gains from the aggregate.

- Three models evaluated 1,844 episodes, giving 5,532 decisions. Revisions changed 218. Protection and persistent alerts forced 21 changes. The permitted rule language forced 18 more.
- Each of 179 open changes admits an opposite rule respecting every obligation, ignoring validation.
- A post hoc search restricted successors to one conjunction of up to three signed features. They had to preserve obligations, correct a discovery error, use both outputs, improve validation balanced accuracy and win a fresh validation disagreement. Different qualifying successors could reverse 105 changes individually, undoing 48 gains or repairing 57 losses.
- The full search allowed up to three conjunctions under the same checks. Of 218 changes, 178 could be reversed individually. That includes 90 of 116 gains and 88 of 102 losses. For the other open case, restoring the old answer could reach only 72.9% on validation, below the incumbent’s 75.4%. Choosing at most one successor per record with hindsight yields up to 150 reversals together, compared with 84 when limited to one conjunction. These bounds describe possible revisions. Avoid claiming improved prediction. Never invent individual episodes or present these aggregate results as live verification.
