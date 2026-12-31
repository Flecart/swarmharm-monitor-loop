# When should a test become a requirement?

[Read the illustrated review](review.pdf) · [42 annotated sources](reading-list.md) · [BibTeX](sources.bib) · [Draft opening and related work](opening.tex)

## The paper in one example

A queue can hold at most two items. A user removes an item, fills the queue, then tries to undo the removal. The program used to put a third item back. Both repairs now refuse. But what should happen if the user tries again?

| A two-place queue | Repair A | Repair B |
| --- | --- | --- |
| Insert A, remove A, then insert B twice | Full | Full |
| Try to undo the removal of A | Refuses; keeps record | Refuses; clears record |
| Try again, with distinct error messages | “Still full” | “Nothing to undo” |

Both repairs keep the queue within its limit. A test that checks the limit protects the requested capacity. A test that demands “still full” on the retry chooses one way of remembering the past. The original request never made that choice. The error messages here paraphrase the replies on an interface that distinguishes them.

> A test can expose a decision without telling us which answer to require. If we copy the current reply into the test suite, we may make an accidental choice permanent.

### Why a reader should care

Teams already use tests to document agreements [1]. A familiar testing problem is how to tell whether an output is correct [3]. Here there is a second problem: the agreement may permit more than one output. Asking the current program again cannot decide which one to promise in future.

### The recommendation

Keep the queue opening from the December draft. Follow it with the monitor audit: even after a fix, which improvements can another passing revision undo? Use the fictional appeals study as a short illustration of the limits of inference. Leave the proposed multi-agent comparison for a later study. The central result is about what the current tests protect, not which team of agents is best.

## What the closest work already does

### A scenario can reveal a missing decision

Uchitel, Kramer and Magee [8] derive scenarios from component interactions, then ask whether the resulting behaviour is wanted. Partial models explicitly preserve unresolved possibilities [6, 9]. These papers already separate discovering a scenario from approving it. Our concrete question is whether a reviewer who sees only one repair can find the test that exposes another permitted outcome.

### A distinguishing test is an established technique

Jha and colleagues [14] find two programs consistent with previous answers, then ask an oracle about an input on which the programs disagree. This is the closest technical precedent for the retry. Their procedure seeks the right output. Here the reviewer can finish a useful job before an answer exists: demonstrate exactly what remains undecided. Satisfaction of the stated obligations must be checked for both alternatives.

### Counterexamples already drive requirements elicitation

Obstacle analysis starts from a goal and looks for ways it can fail [10, 11]. C-GRiD [12] turns model-checker counterexamples into questions for a stakeholder and measures recovery of deliberately removed constraints. A deleted rule has a reference answer. An unmade decision need not. A fair comparison must include both kinds of cases and label them separately.

### Keeping a record across changes is not new either

Salay and colleagues [6] represent uncertainty and propagate refinements between linked models. Ambig-SWE [39] separates noticing a gap, asking and using the answer. EvoCode-Bench [35] and MACBench [36] evaluate work across changing requirements. A longer interaction, a ledger or more agents alone does not distinguish this project.

> The defensible question is narrower: can a reviewer show which apparently successful decisions a later passing revision is free to reverse? Studying what happens when an answer arrives later is a follow-up, not a result of the current pilot.

## What the existing results support

### The queue: find the test while one repair is hidden

Earlier reports and outcomes accompanied successful tests on 6 of 7 interfaces where the two repairs could be distinguished. With that history withheld, tests succeeded on 4 of 7. Both additional successes used a query about the saved record. One further interface admitted no distinguishing test. These are variants of one queue; the comparisons were designed after seeing results. A separating input can be found by accident, so call it exposure unless the reviewer also predicted the difference.

### The monitors: keep the test fixed and change the program

A monitor is a rule that decides when to flag an action for review. Selected revisions corrected 116 held-out decisions and introduced 102 errors. For 90 of those corrections the retrospective search found an alternative rule that passed the specified review and lost that correction. Another correction could require a different alternative. The search used the held-out decisions to construct the alternatives.

| What is being counted? | Interpretation |
| --- | --- |
| 90 of 116, one case at a time | For each, some passing alternative could undo it. |
| Most lost by a single alternative | A different quantity, not established by 90 of 116. |
| Chance of losing a correction next time | Not estimated by a search for possible reversals. |

Marx, Calmon and Ustun [19] call the first kind of count **ambiguity** and the second **discrepancy**. Their competitors are defined by predictive performance. Ours must pass a particular review. This is an analogy about what is counted, not a claim that the two sets of competitors coincide.

### The appeals: explain a limit, not a model victory

After eight probes, adaptive search had seen 52 of 56 relevant office/date effects but isolated the rule at only 1 of 33 fictional offices. A human changed the filing day in probe nine: 33 of 33 rules became unique within the menu. In a separate case a four-day rule was missing, so the sole survivor was wrong on 54 of 486 cases. A human expanded the menu. This is neither autonomous discovery of a new concept nor a legal result.

## A draft opening for the paper

### Suggested title: Which fixes do our tests actually protect?

A queue is full. A user tries to undo a removal, but the queue has no room to put the item back. The program refuses. The user tries again. Should the program say that the queue is still full, or that there is nothing left to undo?

Both answers are possible after a repair that prevents overflow. One repair keeps the record of the removal and the other discards it. A regression test that checks the capacity accepts both. A test that insists on one reply to the retry rules out the other repair. Before adding that assertion, a maintainer needs to know whether anyone asked for it.

We study this problem from two directions. First we fix two repairs and ask whether a reviewer shown only one can find a test on which they differ. Then we fix an improved decision and ask whether another rule could reverse it while still passing review. In both directions a concrete alternative shows what the current requirements leave open. It does not choose the better answer.

### A short related-work passage

Tests can serve as agreements about software behaviour [1]. Work on implied scenarios [8] shows how an unexpected interaction can prompt a decision about what the system should do. Work on partial models [6] shows how to keep such decisions open. In synthesis, a test separating two candidate programs can be put to an oracle [14]. In interactive code generation, users can judge tests [37] or answer questions prompted by inconsistent code behaviour [38]. Counterexamples can also guide recovery of missing constraints [12].

Our focus is the point before a preference is supplied. We require evidence that the alternatives satisfy the same stated obligations, then ask which observations distinguish them. Our reverse search is related to predictive multiplicity [19]: the alternative that changes one decision need not be the one that changes another. Here the alternatives must also preserve the decisions that reviewers have already chosen to protect.

> Keep the first page free of “continuous discovery”, proof machinery and agent roles. Show the retry first. Introduce a formal definition only after the reader knows why accepting either answer matters.

## The next question, if we pursue it

**Does remembering why a test was added help a reviewer preserve decisions without freezing accidents?** This is a proposed test of continuity. It has not been run. It is smaller and easier to explain than four simultaneous hypotheses.

### One reviewer, three ways to see the past

Give the same reviewer the same fixed sequence of edits, the same current request, all active obligations and equal total budgets. Vary only the extra history: none; earlier examples and observed replies; or the same examples marked as observations, unresolved questions or decisions, with their reasons. Match context budgets and include a simple replay baseline. Never give one condition extra stakeholder answers. Release the same evidence at the same time.

### A case that could refute the claim

First show the retry, with no stated preference. Later, in one version of the task, the owner requires the record to survive refusal; in a paired version the owner explicitly allows either choice. The same change to the reply is now a regression in the first case but may be permitted in the second. In a third case, no answer arrives. Lack of a reply is not permission. Include an ordinary successful undo after space becomes available.

### What to score

Record the first reproducible question, the predicted replies on unseen neighbouring cases, and the decision made with the evidence then available. Separately count missed binding requirements, unsupported demands, false alarms on benign edits and lost ordinary uses. Do not let a later answer justify an earlier assertion retroactively. If replay does just as well, or fewer unsupported demands come at the cost of more missed obligations, the stronger claim has not earned support.

### Protect against agreement for the wrong reason

Comparing versions cannot reveal an assumption they share [22, 24]. Also vary one fact within a version, as in the appeals example [23]. That shows sensitivity, not automatically a missing requirement. To call it a violation, identify the goal or decision it contradicts. Keep these questions separate from changes introduced by a repair.

## What to keep from the four hypotheses

### Interaction: compare against a strong way to ask

Asking a user for an answer [37] and running a program to see what it does [25] provide different information. Keep user access identical across methods. In the appeals pilot, a probe dividing the remaining rules into groups of sizes a and b separates a × b pairs. At fixed total size this is largest at the most even split. That is generalized binary search [15], not a new algorithm. ARTEMIS [30] uses balanced traces for semantic validation. Compare against such a strategy where the candidates are known, not only against a static prompt.

### Diversity: test the value of a viewpoint

Basili and colleagues [7] already tested assigning readers different perspectives. The question here is whether people pursuing different goals in a running system expose different decisions. One model scripting both sides does not test independent users. Count distinct issues at equal effort. Keep random exploration as a baseline: a script can stumble on the right distinction without recognizing it.

### Formal checks: identify which error the proof could prevent

Testing specifications and checking their consistency [27, 28, 29] suggest a practical comparison. For identical candidate changes, compare replay alone with replay plus a local proof. Can the proof protect more than the examples? Report separately whether the actual program matches the model. A correct proof that timely filings remain accepted does not say whether the office ought to allow four days.

### Continuity: record when a decision became binding

Compare reuse and restart [18] on the same edits. A curve of first discoveries belongs to the family of early fault detection measures [34], but the unit here is a distinct, verified question. Plot false alarms separately. Count a second hit on an old question as a retest. Distinguish the day a question could first be asked from the day anybody authorized an answer.

> For this paper, report the observations we already have. For a follow-up, test continuity first. It is the one comparison that directly asks whether carrying a reason forward changes a later decision.

## How to read and check this review

### Scope and limits · 31 December 2026

A targeted narrative search, not a systematic review or a priority claim. I started from the existing draft and its related-work page, then searched for other names for the same operations. I used web searches, publisher and conference records, author manuscripts, ACL Anthology, PMLR, arXiv, Crossref and the C-GRiD replication description. I looked for predecessors as well as counterexamples to the proposed novelty. No additional agents or model experiments were used.

### Search terms and selection

Representative searches included “implied scenarios” and “partial models requirements uncertainty”; “counterexample guided requirements elicitation”; “distinguishing inputs program synthesis”; “adaptive model learning evolving systems”; “predictive multiplicity ambiguity discrepancy”; “patch overfitting test generation”; “clarification underspecified SWE”; and “multi-turn evolving requirements coding agents”. I retained sources that changed a claim, a baseline, a measure or the explanation. The list is deliberately selective. Search failures and inaccessible publisher pages mean that absence from this list is not evidence of novelty.

### Reading order and evidence labels

Start with [1], [8], [14], [19], [6] and [12]. For current coding benchmarks add [39] and [35]. In the reading list, **Text** means selected passages of the paper, not necessarily a full reading. **Abstract** means an abstract or abstract excerpt. **Record** means a bibliographic record or indexed description; check the full text before citing fine methodological details. Project and artifact descriptions are marked separately. Preprints are labeled by the version cited. Each title links to a source. The comments after each title are our interpretation.

### Project evidence, not independent literature

Pages 1–2, 4 and 7–8 of the December 29 author-review draft supply the queue and monitor results. The queue example comes from Emanuele La Malfa’s proposal. The continuous pilot README and curves supply the appeals counts. The benchmark plan supplies the proposed study, not its results. The archived multi-agent exercises are development material, not blind replication. These records are outside the 42 references. The suggested prose is an editorial draft, not an approved change to the manuscript.

---

[Author-review draft](../guidebook-2026-12-29/clean.pdf) · [Prior related work](../automated-discovery/paper/spec-related.pdf) · [Appeals pilot](../../continuous/README.md) · [Study proposal](../../BENCHMARK.md) · [Rebuild the PDF and reading list](build.py)
