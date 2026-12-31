# When should a test become a requirement?

[Read the illustrated review](review.pdf) · [All 42 papers](#all-42-papers) · [Annotated reading list](reading-list.md) · [BibTeX](sources.bib) · [Draft opening](opening.tex)

**New investigation:** [Eight fields with checkable cases](#where-to-test-this-outside-software) · [Worked examples and proposed study](fields.md)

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

Teams already [use tests to document agreements][1]. A familiar testing problem is [how to tell whether an output is correct][3]. Here there is a second problem: the agreement may permit more than one output. Asking the current program again cannot decide which one to promise in future.

### The recommendation

Keep the queue opening from the December draft. Follow it with the monitor audit: even after a fix, which improvements can another passing revision undo? Use the fictional appeals study as a short illustration of the limits of inference. Leave the proposed multi-agent comparison for a later study. The central result is about what the current tests protect, not which team of agents is best.

## What the closest work already does

### A scenario can reveal a missing decision

[Uchitel, Kramer and Magee][8] derive scenarios from component interactions, then ask whether the resulting behaviour is wanted. [Partial models][6] can preserve unresolved possibilities as [behaviour models evolve][9]. These papers already separate discovering a scenario from approving it. Our concrete question is whether a reviewer who sees only one repair can find the test that exposes another permitted outcome.

### A distinguishing test is an established technique

[Jha and colleagues][14] find two programs consistent with previous answers, then ask an oracle about an input on which the programs disagree. This is the closest technical precedent for the retry. Their procedure seeks the right output. Here the reviewer can finish a useful job before an answer exists: demonstrate exactly what remains undecided. Satisfaction of the stated obligations must be checked for both alternatives.

### Counterexamples already drive requirements elicitation

[Obstacle analysis][10] starts from a goal and [looks for ways it can fail][11]. [C-GRiD][12] turns model-checker counterexamples into questions for a stakeholder and measures recovery of deliberately removed constraints. A deleted rule has a reference answer. An unmade decision need not. A fair comparison must include both kinds of cases and label them separately.

### Keeping a record across changes is not new either

[Salay and colleagues][6] represent uncertainty and propagate refinements between linked models. [Ambig-SWE][39] separates noticing a gap, asking and using the answer. [EvoCode-Bench][35] and [MACBench][36] evaluate work across changing requirements. A longer interaction, a ledger or more agents alone does not distinguish this project.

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

[Marx, Calmon and Ustun][19] call the first kind of count **ambiguity** and the second **discrepancy**. Their competitors are defined by predictive performance. Ours must pass a particular review. This is an analogy about what is counted, not a claim that the two sets of competitors coincide.

### The appeals: explain a limit, not a model victory

After eight probes, adaptive search had seen 52 of 56 relevant office/date effects but isolated the rule at only 1 of 33 fictional offices. A human changed the filing day in probe nine: 33 of 33 rules became unique within the menu. In a separate case a four-day rule was missing, so the sole survivor was wrong on 54 of 486 cases. A human expanded the menu. This is neither autonomous discovery of a new concept nor a legal result.

## A draft opening for the paper

### Suggested title: Which fixes do our tests actually protect?

A queue is full. A user tries to undo a removal, but the queue has no room to put the item back. The program refuses. The user tries again. Should the program say that the queue is still full, or that there is nothing left to undo?

Both answers are possible after a repair that prevents overflow. One repair keeps the record of the removal and the other discards it. A regression test that checks the capacity accepts both. A test that insists on one reply to the retry rules out the other repair. Before adding that assertion, a maintainer needs to know whether anyone asked for it.

We study this problem from two directions. First we fix two repairs and ask whether a reviewer shown only one can find a test on which they differ. Then we fix an improved decision and ask whether another rule could reverse it while still passing review. In both directions a concrete alternative shows what the current requirements leave open. It does not choose the better answer.

### A short related-work passage

Tests can serve as [agreements about software behaviour][1]. Work on [implied scenarios][8] shows how an unexpected interaction can prompt a decision about what the system should do. Work on [partial models][6] shows how to keep such decisions open. In synthesis, a test separating two candidate programs can be [put to an oracle][14]. In interactive code generation, users can [judge tests][37] or [answer questions prompted by inconsistent code behaviour][38]. Counterexamples can also guide [recovery of missing constraints][12].

Our focus is the point before a preference is supplied. We require evidence that the alternatives satisfy the same stated obligations, then ask which observations distinguish them. Our reverse search is related to [predictive multiplicity][19]: the alternative that changes one decision need not be the one that changes another. Here the alternatives must also preserve the decisions that reviewers have already chosen to protect.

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

Comparing versions cannot reveal an assumption they share. This risk applies to [independent programmers][22] and [coding models][24]. Also [vary one fact within a version][23], as in the appeals example. That shows sensitivity, not automatically a missing requirement. To call it a violation, identify the goal or decision it contradicts. Keep these questions separate from changes introduced by a repair.

## What to keep from the four hypotheses

### Interaction: compare against a strong way to ask

[Asking a user for an answer][37] and [running a program to see what it does][25] provide different information. Keep user access identical across methods. In the appeals pilot, a probe dividing the remaining rules into groups of sizes a and b separates a × b pairs. At fixed total size this is largest at the most even split. That is [generalized binary search][15], not a new algorithm. [ARTEMIS][30] uses balanced traces for semantic validation. Compare against such a strategy where the candidates are known, not only against a static prompt.

### Diversity: test the value of a viewpoint

[Basili and colleagues][7] already tested assigning readers different perspectives. The question here is whether people pursuing different goals in a running system expose different decisions. One model scripting both sides does not test independent users. Count distinct issues at equal effort. Keep random exploration as a baseline: a script can stumble on the right distinction without recognizing it.

### Formal checks: identify which error the proof could prevent

[Testing specifications][27], [generating validation cases][28] and [checking partial specifications][29] suggest a practical comparison. For identical candidate changes, compare replay alone with replay plus a local proof. Can the proof protect more than the examples? Report separately whether the actual program matches the model. A correct proof that timely filings remain accepted does not say whether the office ought to allow four days.

### Continuity: record when a decision became binding

Compare [reuse and restart][18] on the same edits. A curve of first discoveries belongs to the family of [early fault detection measures][34], but the unit here is a distinct, verified question. Plot false alarms separately. Count a second hit on an old question as a retest. Distinguish the day a question could first be asked from the day anybody authorized an answer.

> For this paper, report the observations we already have. For a follow-up, test continuity first. It is the one comparison that directly asks whether carrying a reason forward changes a later decision.

## How to read and check this review

### Scope and limits · 31 December 2026

A targeted narrative search, not a systematic review or a priority claim. I started from the existing draft and its related-work page, then searched for other names for the same operations. I used web searches, publisher and conference records, author manuscripts, ACL Anthology, PMLR, arXiv, Crossref and the C-GRiD replication description. I looked for predecessors as well as counterexamples to the proposed novelty. No additional agents or model experiments were used.

### Search terms and selection

Representative searches included “implied scenarios” and “partial models requirements uncertainty”; “counterexample guided requirements elicitation”; “distinguishing inputs program synthesis”; “adaptive model learning evolving systems”; “predictive multiplicity ambiguity discrepancy”; “patch overfitting test generation”; “clarification underspecified SWE”; and “multi-turn evolving requirements coding agents”. I retained sources that changed a claim, a baseline, a measure or the explanation. The list is deliberately selective. Search failures and inaccessible publisher pages mean that absence from this list is not evidence of novelty.

### Reading order and evidence labels

Start with [tests as agreements][1], [implied scenarios][8], [distinguishing inputs][14], [predictive multiplicity][19], [partial models][6] and [C-GRiD][12]. For coding benchmarks add [Ambig-SWE][39] and [EvoCode-Bench][35]. In the reading list, **Text** means selected passages of the paper, not necessarily a full reading. **Abstract** means an abstract or abstract excerpt. **Record** means a bibliographic record or indexed description; check the full text before citing fine methodological details. Project and artifact descriptions are marked separately. Preprints are labeled by the version cited. Each title links to a source. The comments after each title are our interpretation.

### Project evidence, not independent literature

Pages 1–2, 4 and 7–8 of the December 29 author-review draft supply the queue and monitor results. The queue example comes from Emanuele La Malfa’s proposal. The continuous pilot README and curves supply the appeals counts. The benchmark plan supplies the proposed study, not its results. The archived multi-agent exercises are development material, not blind replication. These records are outside the 42 references. The suggested prose is an editorial draft, not an approved change to the manuscript.

---

[Author-review draft](../guidebook-2026-12-29/clean.pdf) · [Prior related work](../automated-discovery/paper/spec-related.pdf) · [Appeals pilot](../../continuous/README.md) · [Study proposal](../../BENCHMARK.md) · [Rebuild the PDF and reading list](build.py)

## Where to test this outside software

**If the rule must be unwritten, start with a person who can judge concrete cases.** [Housekeep](https://arxiv.org/html/2205.10712) collected judgments about where household items belong. In the fifth [TidyBot scenario](https://github.com/jimmyyhwu/tidybot/blob/269d8abc8e53efcb6de2bd4bb539b4a25290b6b4/benchmark/scenarios.yml), two rules we tried fit all eight placements: shelve every animal toy, or shelve only stuffed animals. Ask where a rigid plastic rabbit goes. The scenario's note supports the second rule, but the file contains no such ninth judgment. A new resident could accept either place.

**If only an archive is available, choose the label carefully.** [Product identity](https://webdatacommons.org/largescaleproductcorpus/v2/#toc3), [meaning-preserving edits](https://aclanthology.org/N19-1131/) and [sentence acceptability](https://aclanthology.org/2024.lrec-main.1401/) have human judgments. [Assembly inspection](https://www.mvtec.com/research-teaching/datasets/mvtec-loco-ad) has labeled defects. These sources let us test predictions on existing cases, not decide new ones by analogy.

**If the answer must come from an authority, look for a documented gap or a change.** Portland's [recycling announcement](https://www.portland.gov/bps/garbage-recycling/news/2026/6/15/yes-you-can-recycle-pizza-boxes-and-other-recycling-updates) and [sorting guide](https://www.portland.gov/bps/garbage-recycling/recycling) disagree about scrap metal exactly 18 inches long. [Oregon's published list](https://www.oregon.gov/deq/recycling/Documents/AcceptanceListLG.pdf#page=2) gives a strict boundary. [Football's double-touch clarification](https://downloads.theifab.com/downloads/circular-31) and [a customs reclassification](https://www.cbp.gov/sites/default/files/2025-02/vol_59_no_7_complete.pdf#page=1) let us test when a previous decision should change.

[Eight-field comparison](fields.md#eight-fields) · [Check the two examples](check_fields.py) · [Proposed study](fields.md#a-first-study). This investigation is separate from the 42-source review and its PDF.

## All 42 papers

The linked phrases in the review open the sources directly. For evidence labels and notes on each paper, see the [annotated reading list](reading-list.md).

<!-- BEGIN paper links generated from sources.bib -->

### How tests become agreements

1. [A multi-case study of agile requirements engineering and the use of test cases as requirements][1] — Bjarnason et al. (2016)
2. [Four dark corners of requirements engineering][2] — Zave and Jackson (1997)
3. [The Oracle Problem in Software Testing: A Survey][3] — Barr et al. (2015)
4. [Requirements elicitation: Towards the unknown unknowns][4] — Sutcliffe and Sawyer (2013)
5. [Questions, Options, and Criteria: Elements of Design Space Analysis][5] — MacLean et al. (1991)
6. [Managing requirements uncertainty with partial models][6] — Salay et al. (2013)

### How a missing decision comes to light

7. [The empirical investigation of Perspective-Based Reading][7] — Basili et al. (1996)
8. [Incremental elaboration of scenario-based specifications and behavior models using implied scenarios][8] — Uchitel et al. (2004)
9. [Supporting incremental behaviour model elaboration][9] — Uchitel et al. (2013)
10. [Handling obstacles in goal-oriented requirements engineering][10] — van Lamsweerde and Letier (2000)
11. [Generating obstacle conditions for requirements completeness][11] — Alrajeh et al. (2012)
12. [Neuro-symbolic Requirements Elicitation: Utilizing Formal Verification Counterexamples as Contextual Prompts][12] — Tibermacine and Tibermacine (2026)

### How to choose the next example

13. [Learning regular sets from queries and counterexamples][13] — Angluin (1987)
14. [Oracle-guided component-based program synthesis][14] — Jha et al. (2010)
15. [The Geometry of Generalized Binary Search][15] — Nowak (2011)
16. [Counterexample-Guided Abstraction Refinement][16] — Clarke et al. (2000)
17. [Feature Expansive Reward Learning: Rethinking Human Input][17] — Bobu et al. (2021)
18. [Learning to Reuse: Adaptive Model Learning for Evolving Systems][18] — Damasceno et al. (2019)

### When several answers fit

19. [Predictive Multiplicity in Classification][19] — Marx et al. (2020)
20. [Underspecification Presents Challenges for Credibility in Modern Machine Learning][20] — D'Amour et al. (2022)
21. [On the Foundations of Noise-free Selective Classification][21] — El-Yaniv and Wiener (2010)
22. [An experimental evaluation of the assumption of independence in multiversion programming][22] — Knight and Leveson (1986)
23. [Fairness Testing: Testing Software for Discrimination][23] — Galhotra et al. (2017)
24. [Underspecification does not imply Incoherence: The Risks of Semantic Collapse in Coding Models][24] — Richter and Papadakis (2026)

### How to check a specification

25. [Dynamically discovering likely program invariants to support program evolution][25] — Ernst et al. (2001)
26. [Feedback-driven dynamic invariant discovery][26] — Zhang et al. (2014)
27. [IronSpec: Increasing the Reliability of Formal Specifications][27] — Goldweber et al. (2024)
28. [Validating Formal Specifications with LLM-Generated Test Cases][28] — Cunha and Macedo (2026)
29. [Expecto: Extracting Formal Specifications from Natural Language Description for Trustworthy Oracles][29] — Lee and Heo (2026)
30. [Automating Requirements Formalization: Using LLMs and Low-Complexity Distinguishing Traces for Semantic Validation][30] — Mendoza et al. (2026)

### What changes after a repair

31. [A Manifesto for Semantic Model Differencing][31] — Maoz et al. (2010)
32. [Identifying Test-Suite-Overfitted Patches through Test Case Generation][32] — Xin and Reiss (2017)
33. [Human-in-the-Loop Automatic Program Repair][33] — Geethal et al. (2023)
34. [Prioritizing test cases for regression testing][34] — Rothermel et al. (2001)
35. [EvoCode-Bench: Evaluating Coding Agents in Multi-Turn Iterative Interactions][35] — Shen et al. (2026)
36. [MACBench: Benchmarking Multi-turn Agentic Coding with Evolving Requirements in Frontend Web Development][36] — Gui et al. (2026)

### How coding assistants clarify intent

37. [LLM-Based Test-Driven Interactive Code Generation: User Study and Empirical Evaluation][37] — Fakhoury et al. (2024)
38. [ClarifyGPT: A Framework for Enhancing LLM-Based Code Generation via Requirements Clarification][38] — Mu et al. (2024)
39. [Ambig-SWE: Interactive Agents to Overcome Underspecificity in Software Engineering][39] — Vijayvargiya et al. (2026)
40. [Ask or Assume? Uncertainty-Aware Clarification-Seeking in Coding Agents][40] — Edwards and Schuster (2026)
41. [ClarifyCodeBench: Evaluating LLMs on Clarifying Ambiguous Requirements for Code Generation][41] — Fang et al. (2026)
42. [Automated Software Requirements Elicitation: A Systematic Mapping Study][42] — Eltahier et al. (2026)

[1]: https://arxiv.org/abs/2308.11747
[2]: https://doi.org/10.1145/237432.237434
[3]: https://doi.org/10.1109/TSE.2014.2372785
[4]: https://doi.org/10.1109/RE.2013.6636709
[5]: https://doi.org/10.1207/s15327051hci0603&4_2
[6]: https://www.cs.toronto.edu/~jenhork/Papers/REUncertaintyREJ.pdf
[7]: https://www.cs.umd.edu/~mvz/handouts/emp_pbr.pdf
[8]: https://doi.org/10.1145/1005561.1005563
[9]: https://doi.org/10.1007/s00450-012-0233-1
[10]: https://users.ece.utexas.edu/~perry/education/SE-Intro/TSE-Obstacles.pdf
[11]: https://www.doc.ic.ac.uk/~da04/publications/2012_generating.pdf
[12]: https://zenodo.org/records/19222714
[13]: https://doi.org/10.1016/0890-5401(87)90052-6
[14]: https://people.eecs.berkeley.edu/~sseshia/pubdir/synth-icse10.pdf
[15]: https://arxiv.org/abs/0910.4397
[16]: https://doi.org/10.1007/10722167_15
[17]: https://arxiv.org/abs/2006.13208
[18]: https://doi.org/10.1007/978-3-030-34968-4_8
[19]: https://proceedings.mlr.press/v119/marx20a.html
[20]: https://jmlr.org/papers/v23/20-1335.html
[21]: https://jmlr.org/papers/v11/el-yaniv10a.html
[22]: https://doi.org/10.1109/TSE.1986.6312924
[23]: https://arxiv.org/abs/1709.03221
[24]: https://arxiv.org/abs/2607.01953
[25]: https://homes.cs.washington.edu/~mernst/pubs/invariants-tse2001-abstract.html
[26]: https://lingming.cs.illinois.edu/publications/issta2014.pdf
[27]: https://www.usenix.org/conference/osdi24/presentation/goldweber
[28]: https://arxiv.org/abs/2510.23350
[29]: https://prosys.kaist.ac.kr/expecto/
[30]: https://cs.stanford.edu/~trippel/pubs/mendoza_ICSE26.pdf
[31]: https://arxiv.org/abs/1409.2485
[32]: https://cs.brown.edu/people/qxin/papers/testgen_issta17.pdf
[33]: https://boehme-lab.github.io/papers/TSE24-learn2fix.pdf
[34]: https://doi.org/10.1109/32.962562
[35]: https://arxiv.org/abs/2605.24110
[36]: https://aclanthology.org/2026.emnlp-main.2172/
[37]: https://arxiv.org/abs/2404.10100
[38]: https://arxiv.org/abs/2310.10996
[39]: https://arxiv.org/abs/2502.13069
[40]: https://aclanthology.org/2026.findings-emnlp.15/
[41]: https://arxiv.org/abs/2607.00711
[42]: https://doi.org/10.3390/info17080777

<!-- END paper links -->
