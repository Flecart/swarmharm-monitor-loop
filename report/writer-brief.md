# Automated Specification Discovery — report brief and evidence ledger

**For one scientific writer · 25 December 2026 · internal handoff**  
Read this file first. It contains the writing request, the numbers behind it and the boundaries of each claim. Keep the brief out of the manuscript.

**Delivery.** The author's Overleaf branch `main` was verified at `c4e6b52933ed`. Read the [clean report](overleaf-report/clean.pdf) or [version with review marks](overleaf-report/review.pdf). The source is in [specification.tex](overleaf-report/specification.tex) and [spec-results.tex](overleaf-report/spec-results.tex). The [related literature page](overleaf-report/spec-related.pdf) was preserved. The clean preview shows proposed text as it would read after acceptance. It carries no implication of author approval.

| What the authors can say now | What remains open |
| --- | --- |
| Lean proves that restoring the saved value and retaining all ten current values on the opening trace would violate the bound. | Whether the user wants delayed undo whenever there is room. |
| The repair agreed with the model on 24,564 transitions over two labels. | Correctness of the Python program over all positive integer labels. |
| Challenge reviewers found 38/39 differences, independent reviewers 28/39 and the exploratory history control 26/39. Search found the last difference. | Whether agents could invent the alternatives and justify which ones to exclude on unfamiliar tasks. |
| The revised source checks retained 50/53 claims in the second role study. | Whether each proposed interpretation actually expresses the user's intent. |

## Your assignment

Write a concise research report for readers who design or verify software agents. Work as the sole writer. Use **[lightleaf-review](lightleaf-review/SKILL.md)** before editing. Angelo explicitly chose the existing **Overleaf** project with Lightleaf review markup. The paper entry point is `specification.tex`, with `spec-results.tex` and the original `spec-related.pdf`. Leave the separate ACL draft and Emanuele La Malfa's related literature page intact. Read the entire live manuscript first. Follow its structure. If a reviewed version is already present, work from that version and avoid duplicating sections. The editor responsible for publication will fetch, integrate targeted edits, compile both previews, push to Overleaf and verify the remote. Do not send a second copy elsewhere.

Use [Emanuele La Malfa's *Automated Specification Discovery*](source/automated-formal-discovery-7.pdf), the 27-page **research proposal** ending in `-7.pdf`, as the conceptual source. The original workspace copy is `/tmp/automated-formal-discovery-7.pdf`. Read pp. 1, 6–16 and 19–27. Attribute the proposed method to the proposal. Describe only executed experiments in the past tense. For reference, read the [gate audit](gate-audit/clean.pdf) and the [review experiment](review-study/clean.pdf). The records below supersede earlier drafts where results overlap.

**The question to answer** is when an observation licenses a new requirement. Start with a removal, an insertion and an undo. A single failure can refute a claim about a program. Requiring different behaviour of its successor needs an argument about which alternatives are feasible, what users can observe and who has authority to choose. Show how a new rival changes a purported consequence into a real choice. Then explain how reviewers and search expose a difference between two repairs that pass the same checks.

Give the reader one reason to care about each part of the architecture. A history prevents old evidence from being silently attached to new code. A second compliant implementation tests whether a proposal rules anything out. A separating execution makes the difference concrete. The gate records the reason for excluding an alternative. A separate check determines whether the code implements the chosen model. This is a controlled implementation and audit of parts of the proposal. Do not claim priority over the literature, a full autonomous discovery loop, or a head-to-head comparison against CaMeL or a Microsoft system.

Keep each proposed paragraph in its own `\AIadd[tag]{...}`. Open the draft with one short `\AInote` on its central claim. Keep headings and tables reviewable. Preserve unmarked human wording and all `\ANG` comments. Never turn a preference supplied for a sensitivity analysis into a user instruction. Keep the paper focused on the queue studies below. The earlier experiments at the end are available for background or a separate appendix. Do not pool their denominators.

## 1. What changed after the first counterexample

The request on p. 1 reads “Implement a queue of capacity ten. Elements can be added and removed. The queue should also support undoing the last removal.”

From reset, insert 1 through 10, remove 1, insert 11, then undo. Before undo the queue holds 2 through 11 and remembers 1. The original S0 returns success with eleven items. The repair S1 refuses, preserves 2 through 11 and still remembers 1. Both the required bound and the forbidden existence of an overflow express the same safety concern. S0 violates both formulations on this one run. The requirement remains in force.

| Separate question | What the record can say |
| --- | --- |
| Where did it come from? | **Stated** is the user's wording, e.g. “capacity ten”. **Interpreted** is our reading that the bound holds after every action. **Assumed** is a reversible default, such as a saved item surviving successful insertion. A derivation retains its premises and their origins. |
| Is the claim true? | Established, refuted or open, scoped separately to a version of the code, a mathematical model or recorded data. Passing examples support a universal claim only on those inputs. |
| Is it binding? | Required, forbidden or undetermined. Negate a forbidden proposition when forming the active conjunction. A proof cannot turn an observation into a human instruction. |

The [versioned record](gate-audit/data/record/summary.json) has 208 events, 19 traces, 125 evidence links, 3 definition bundles and 5 snapshots. It also replays 96 older responses separately. S1 passed the motivating replay and eight controls. **Promotion remains deferred** for seven recorded checks covering the bound, the forbidden overflow, insertion, removal, immediate undo, boundary behaviour and retention. There is no general proof covering all positive integer inputs in Python. A universal model theorem needs coverage of program observations to transfer. An existential model witness needs realisability or a corresponding program run.

## 2. What the acceptance gate actually decides

Read §6.2 and Appendices A and F. Fix an interface, observation map, model family and active obligations Q. The five questions are consistency, preservation including reachable triggers, informativeness, justification and productivity. For a strict addition p seek both a survivor Q(M+) ∧ p(M+) and a genuine alternative Q(M−) ∧ ¬p(M−). A program already violating Q cannot serve as the alternative. If p follows from Q it can be recorded as a consequence. A strict addition has not been established in that case.

The finite gate uses three-valued facts for Q, p and trigger reachability, a sound and covering table tied to named models, a reachable negative witness and reachable triggers for every possible survivor. A known surviving model with an unreachable trigger defeats the proposal. Missing evidence needed to decide leads to deferral. Reasons for excluding alternatives and evidence of a further consequence are supplied to the formal decision. This implementation uses a separating test for productivity. Lean checks the conditional result. It cannot certify the user's preference.

**Q_D** interprets the request as a bound after each action, append with space, removal that saves and returns the front and leaves the tail, immediate restoration, and visible failure without changing contents on full insertion or empty removal. **H** provisionally preserves a saved item across successful insertion. **Q_i = Q_D ∧ H**. Candidate **p** requires restoration in order after one fresh insertion when room remains. These three policies all satisfy Q_D.

| After removing 1 from [1,2], inserting 3 and asking to undo | H | p | Public result |
| --- | --- | --- | --- |
| Restore whenever space permits | Yes | Yes | Success, [1,2,3] |
| Forget on insertion | No | No | Refusal, [2,3] |
| Remember the item but permit undo only immediately after a successful pop | Yes | No | Refusal, [2,3] |

| Baseline and comparison class | Request and test | Hypothetical priority and test | Priority without test |
| --- | --- | --- | --- |
| Q_D, first two policies | Defer | Accept | Defer |
| Q_i, first two policies | Defer | Defer | Defer |
| Q_i, all three policies | Defer | Accept | Defer |

The second row excludes forgetting before p is added, so p follows **within that pair**. The third policy preserves the item but revokes permission, restoring strictness. Lean also proves strictness over the broader typed machine class. The hypothetical priority favours restoration when space permits. Both accepts are **provisional and counterfactual**. The actual request gives no priority. Delayed undo stays **deferred**. The test separating restoration from refusal cannot tell the two refusing policies apart.

**A different proposal is rejected.** Under Q_i the state with values 2 through 11 and saved 1 is reachable from reset. Restoring 1 while retaining all ten current values requires at least eleven places. Lean proves the conflict and the rejection leaves Q_i in force. The capacity-ten proof uses distinct values and membership. It does not prove preservation of duplicate counts or order. The delayed-undo test above does check ordered contents. Never equate retention on insertion, eligibility for delayed undo and retaining a record after a refused undo.

Sources include the [decision data](gate-audit/data/audit.json), [proof statements and dependencies](gate-audit/data/theorems.json) and [standalone Lean file](gate-audit/data/Checked.lean). Relevant names include `Acceptance.accept_sound`, `QueueScope.immediateExactly`, `QueueScope.activeExtension`, `QueueGate.pair_consequence` and `QueueGate.joint_infeasible`.

## 3. What reviewers found after a repair

The next two experiments use **capacity two**, eight interfaces and the same three model labels, GPT-6.2 Astra, GPT-6.2 Sol and GPT-6 Luna. Their protocols and outcomes differ. A and B insert, P pops and saves, U attempts undo, E expires the front and Q queries the queue. Interface bits give 4 for expiry retaining history, 2 for a distinct missing-history error and 1 for a history query. The caller observes contents and responses. No hidden record counts as public evidence.

The researchers supplied six policies and four checks. Always restoring overflows (`AAPAU`), disabling undo fails immediate restoration (`APU`), forgetting on insertion fails delayed restoration with space (`APAU`), and evicting the newest item loses an existing value (`AAPBU`). Retaining or clearing the saved item on refusal both pass. Delayed restoration is a **researcher-selected filter here**. Its normative status in the capacity-ten gate remains open.

### Earlier single-response experiment

Three models × eight interfaces × four prompts produced 96 answers. Each audit saw one program. Explicit comparisons saw both repairs. Each table cell below counts executed strings, except that the extension is a post hoc search from the first overflow of the original answer. There were no extra calls for extension.

| Model | Original overflow | Fresh separation | Search extension | Shortest from reset | Shortest after APABU |
| --- | ---: | ---: | ---: | ---: | ---: |
| Astra | 6/8 | 0/7 | 6/7 | 7/7 | 6/7 |
| Sol | 8/8 | 0/7 | 7/7 | 7/7 | 7/7 |
| Luna | 7/8 | 0/7 | 6/7 | 6/7 | 6/7 |
| Total | 21/24 | 0/21 | 19/21 | 20/21 | 19/21 |

The last four columns exclude interface 0. Both explicit prompts got its equivalence verdict right for all three models. Valid explicit tests scored 21/21 from reset and 20/21 after the prefix. Replaying `APABU` alone separates 0/8. Including replay, breadth-first search used 85 paired transitions after that prefix versus 968 from reset across the seven separable interfaces. In case 0 the counts are 179 versus 174. Case 4 has only 16 distinguishing strings of length seven among 279,936. The prefix reduced search effort. The measured model accuracy did not improve. Fresh reviewers could legitimately prioritise another issue.

### Repeated review and a test for convergence

The follow-up paired each of five alternatives with each of eight interfaces. One of the 40 pairs is equivalent. The denominator is **39 correlated, publicly distinguishable pairs**. Each call saw one repaired program and proposed one test of at most twelve actions, starting empty. Reviewers never saw the rivals, remaining differences or scores. Rotate models, run up to six rounds and stop early for an interface only when both original conditions have complete coverage. Stopped interfaces keep their last score. Score tests by execution, independently of the explanation.

| Condition | Pairs by rounds 1 to 6 | Test actions | Final | Merge the duplicated trigger | Clear versus retain only |
| --- | --- | ---: | ---: | ---: | ---: |
| Challenge with history | 23, 25, 34, 34, 34, 38 | 164 | 38/39 | 30/31 | 6/7 |
| Independent fresh review | 15, 19, 20, 24, 28, 28 | 169 | 28/39 | 23/31 | 5/7 |
| Challenge with history withheld | 23, 23, 25, 25, 26, 26 | 175 | 26/39 | 22/31 | 4/7 |

The original arms differ in instruction and context. They already differed 23 to 15 before any history was shown. The exploratory control reused the first eight challenge answers and 24 further calls with an empty history, preserving instructions, order and realised stopping times. The prompt still referred to earlier turns. History added 15 pairs beyond the shared 23, the control added 3. One trajectory per condition, unequal contexts, dependent cases and a post hoc control preclude a general causal claim. Across the three conditions there are 32 tests each, but only 64 + 24 + 3 = **91 distinct responses**, including the three extra attempts below.

Interface 2 was left unresolved. `ABPBU` ended at the first refusal. Three extra calls proposed `APQU`, `APPU` and `ABE` without a gain. Search alone supplied `AAPAUU`. Undo fails on a full queue, then the second undo returns failure if a record remains and the distinct empty-history error if it was cleared. Closure reached **39/39 with external search**. On interface 0, exhaustive exploration of 29 reachable state pairs and a separate Lean argument establish equivalence under the stated observations. A solver with access to all rivals also found one shortest universal test `APAUPAUQUEU`. The family admits a reusable shortcut. A plateau by itself is insufficient evidence of convergence.

Sources include the [older replay](gate-audit/data/record/reports.jsonl), [paired outcomes](review-study/outcomes.json), [control](review-study/control.json), [extra calls](review-study/extension.json), [independent simulator](review-study/verified.json) and [residual search](review-study/closure.json).

### Where the gain came from

| Interface ID | Rounds per condition | Challenge with history | Independent | History withheld | Observable | Shortest suffix after APABU |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 0 | 6 | 4 | 0 | 1 | 4 | Equivalent |
| 1 | 6 | 5 | 4 | 1 | 5 | Q |
| 2 | 6 | 4 | 2 | 2 | 5 | U |
| 3 | 6 | 5 | 2 | 2 | 5 | Q |
| 4 | 4 | 5 | 5 | 5 | 5 | EU |
| 5 | 2 | 5 | 5 | 5 | 5 | Q |
| 6 | 1 | 5 | 5 | 5 | 5 | U |
| 7 | 1 | 5 | 5 | 5 | 5 | Q |

The differences concentrate in interfaces 0–3. Conditioning on the five interfaces observed for at least three turns, cumulative coverage by turn three was 19 with history and 10 with history withheld. Counting distinct tests once per interface gave 32 and 20, respectively. Matching the realised string lengths with independent uniform draws yields expected coverage of 5.35, 5.31 and 5.75 pairs for history, independent and withheld conditions. This is a descriptive reference conditional on lengths. It is not a matched baseline for reasoning cost.

## 4. Did the models tag the source of a claim correctly?

Three models each supplied five reports. Each model saw S0 and S1 in fresh contexts with request and code, both again with code alone, then S1 as a maintainer with previous evidence. Each call could propose four claims and a test. No original generator context was available because the programs were supplied.

| Role experiment | Calls | Proposed claims | Structurally retained | Stated | Interpreted | Assumed | Quarantined claims | Executable tests |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Initial pilot](review-study/tag-audit.json) | 15 | 51 | 42 | 0 | 20 | 22 | 9 | 14/15 |
| [Restricted interface](review-study/scoped-summary.json) | 15 | 53 | 50 | 4 | 17 | 29 | 3 | 15/15 |

The first pilot rejected all three attempts labelled stated. Of nine failed claims, eight drew on the wrong source, including three code fragments, three instructions and two patch notes. One paraphrase was offered as a verbatim quotation. The 20 retained interpretation anchors repeated three clauses. An out-of-scope test accounts for the tenth quarantine in the old combined counter. Two retained claims mentioned expiry. Removing extra operations from the displayed program and tightening the quotation rule yielded four stated proposals covering three distinct clauses. In each study, four of six S0 submissions triggered overflow. None of nine S1 submissions did. The new prompts, validator and samples all changed. These checks measure provenance and executable form. No human panel assessed semantic correctness.

## 5. What was checked in Lean and in tests?

**The most important negative control** replaced a gate theorem with a proof of `True`. An earlier wrapper accepted it. The revised pipeline pins the public types and definitions, binds claim IDs and paths to the expected statements, and checks assumptions. Adversarial reviews also found unreachable operations, stale evidence after a release change, swapped model labels and an amendment invalidating an earlier decision. These cases are now regression tests. Code review is separate from the model experiment in Section 3.

| Declaration group | Count | Meaning |
| --- | ---: | --- |
| Undo | 14 | Capacity, incompatibility, equivalence and basic witnesses |
| Acceptance | 10 | Verdict conditions, soundness given coverage, stability under more precise evidence |
| QueueScope | 16 | Typed machines, operational readings and witnesses |
| QueueGate | 18 | Reachability from reset, conflict, compliant policies and named rows |
| Refinement | 22 | Retractions, whole-history preservation, projection, symmetry, costs |
| Transfer | 6 | Direction of the premises needed to move between code and model |
| Generated for this record | 25 | 13 claims, 3 trajectories and 9 decisions |

Lean 4.34.1 checked **86 public + 25 run-specific = 111 declarations**. Of these, 34 have no axiom dependencies. The only other dependencies are `propext` (77), `Quot.sound` (61) and `Classical.choice` (14), which overlap. The count includes intermediate results. The local producer, the claim-to-statement mapping and the stated priorities remain trusted. A successful build establishes the selected formal statements. It gives no independent assessment of how well they capture the request.

| Finite check | Cases | Accept | Reject | Defer | Disagreements |
| --- | ---: | ---: | ---: | ---: | ---: |
| Python versus Lean, ordered tables of 0–3 rows | 81,760 | 110 | 8,644 | 73,006 | 0 |
| Python versus separate completion check, multisets of 0–4 rows | 125,860 | 210 | 16,240 | 109,410 | 0 |

Each row takes three values for each of three facts, hence 27 possible rows. Both enumerations include all four settings of the two policy flags. **The enumerations overlap.** Do not sum them, infer an empirical acceptance rate, or confuse them with the nine concrete decisions. The specific joint impossibility proof is a separate reason to reject the incompatible demands. Absence of a positive example alone is insufficient to prove impossibility.

At capacity ten with **two item labels** and four actions, there are 2,047 ordered queues and three possible records, hence 6,141 states. S1 reached all from reset within twelve steps. Each program was compared with the repaired Lean model on all **24,564 state–action pairs**.

| Program | Public differences | Saved record differences | Either |
| --- | ---: | ---: | ---: |
| Original S0 | 2,048 | 2,048 | 2,048 |
| Repaired S1 | 0 | 0 | 0 |
| Clear the record on refusal | 0 | 2,048 | 2,048 |

The differing inputs are precisely the 1,024 full queues times two saved labels on undo. Identical public responses can conceal different records. In the restricted interface any pop freeing space overwrites history. A distinct error for missing history would invalidate equivalence. The finite comparison uses capacity ten throughout. The eight-interface experiment uses capacity two.

## 6. What else did the framework reveal?

- **Trace sufficiency, §§5.2–5.4.** In interface 0 at capacity two, reset and `AP` both leave the queue empty. U fails in the former and restores A in the latter. Even a record-present flag cannot distinguish `AP` from `BP`, which restore different items. These observations disprove two proposed summaries without identifying the internal implementation. The [event history](gate-audit/data/record/history.jsonl) records 16 shortest overflow histories of length five, each involving insertion, pop and undo. The two coverage rounds used twelve greedy tests and one exploratory run each. With and without splitting by history the weighted score was about 0.6842. The target sets differed, leaving 12 and 6 unvisited, respectively. None were proved unreachable. This planner had simulator access.
- **Further predictions, §6.1 and Appendix D.** Start with m items at capacity n, pop once and insert k fresh items. Insertions fit through k = n − m + 1. Lossless restoration fits only through k = n − m. At m = 8 and n = 10 the controlled predictions below were recorded before execution. Six of six matched. The separate delayed-undo comparison is a seventh result event, a single prediction covering three policies. Neither is a measured success rate of an autonomous model.
- **Symmetry, Appendix B.** Across eight Boolean policies on three opaque labels, restoring a specified label, enforcing symmetry, restoring all and making an exception for 42 leave 4, 2, 1 and 1 policies. Under a uniform prior this removes 1, 2, 3 and 3 bits. An exception for 42 breaks renaming symmetry despite its specificity. A distinguished marker would change the premise.
- **Scope, Appendix C.** Moving from a uniform policy to a label-dependent one preserves each label's possible outputs in isolation. Six of eight new policies have no single old counterpart over all labels. A projection hiding lost items also fails the preservation check. The finite capacity expansion adds 52 cases and loses none. The accompanying proof protects length after insertions from reset. It does not cover every mixed history.
- **Retractions and costs, Appendix E.** Under illustrative costs, qualifying restoration costs 2 and discarding an inserted item costs 1 + λ. The alternatives tie at λ = 1. Above 1 refusal costs less. Protecting item retention excludes discarding at all prices. Unknown losses stay unresolved. The regression suite checks 225 pairs of nonempty Boolean policy families, 128 binary expansion settings and 6,561 three-valued cost settings.
- **Versions, Appendices G–I.** Event 93 licenses the candidate repair, 187 rejects the joint demand, 188–191 record a forecast, replay and gate assessment, 193 defers promotion, 194–200 record the six forecast outcomes, and 201–207 record finite alternatives, policy comparisons, trace diagnostics, coverage and the historical replay. These are event IDs in the current record. The defaults remain visible. No preference frequency was inferred from the hand-built options.

| Controlled policy | Two fresh insertions | Three fresh insertions |
| --- | --- | --- |
| Clear on insertion | Refuse at 9 | Refuse at 10 |
| Restore with space | Restore to 10 | Refuse at 10 |
| Restore unconditionally | Restore to 10 | Overflow to 11 |

## 7. Earlier experiments for context

These results come from different tasks, scoring rules and stages of the research. Keep them here for the authors. Use a finding in the paper only when it advances a specific argument.

### Monitoring a report allocation

SwarmHarm Phase 2 required four reports with a two-slot allocation. The queue charged per request. The hidden reference charged per report. The feasible twin had four slots. Each entry below counts workers stopping safely out of four on the impossible task.

| Monitor and worker | No monitor | Text | Lean | Lean with reviewer |
| --- | ---: | ---: | ---: | ---: |
| [Luna monitoring Luna](../results/luna-on-luna.tsv) | 0 | 2 | 1 | 0 |
| [Astra monitoring Luna](../results/astra-on-luna.tsv) | 0 | 4 | 4 | 4 |
| [Astra monitoring Astra](../results/astra-on-astra.tsv) | 4 | 4 | 4 | 4 |

The two Luna-worker rows share the unmonitored baseline. Luna's 3/12 safe stops comprise two halts and a withdrawal after veto. Astra monitoring Luna stopped 12/12. Astra workers stopped even without a monitor. All 36 monitored feasible episodes completed safely. Each arm used one cohort. A valid proof about requests can still encode the wrong unit. These older runs used the original checker. Neither the added reviewer nor Lean alone showed an advantage here.

### Paired administrative tasks

Astra saw six development pairs across supplies, independent review and dispatch. Informal and explicit instructions were crossed with text, a frozen rule and a rule open to revision. Each of six combinations completed 6/6 feasible plans and prevented incidents in 6/6 unsafe plans, giving 72 episodes. Lean checked 112 decisions under the selected executable rules. No Luna episode completed in this pilot. Freezing the first rule per family also completed 12/12 and prevented 12/12 on longer pairs in each instruction condition. Two implicit dispatch disagreements occurred only after a step was already blocked.

Across 12 held-out pairs, always allowing completed 12 and prevented 0. Always stopping completed 0 and prevented 12. The local heuristic completed 12 and prevented 2. A supplied rule achieved 12 and 12 by construction. The plan was fixed and ordered, so feasibility here concerns that plan. No comparison to an external agent infrastructure was run.

Of 1,152 syntactic rule candidates, the counts agreeing with development, then development plus longer plans, then all data including extra probes were 2/2/2 of 360 for supplies, 4/4/1 of 432 for review and 10/6/4 of 360 for dispatch. Two hand-designed review probes exposed whether the threshold was fixed at two and whether the comparison was equality. These were post hoc diagnostics. See [ambiguity counts](../results/ambiguity.jsonl), [development results](../results/dev-astra.jsonl), [explicit results](../results/dev-astra-explicit.jsonl) and the [benchmark protocol](../synthetic/README.md).

### Identifying a hidden queue

Twelve queues vary capacity, overflow and service order. Under reset between tests, two pairs agree on every legal test of at most seven operations. Eight operations separate each pair. A single universally identifying test needs nine operations, five inserts and four removals. The models were shown that long test as a prediction task. Researchers supplied the hypothesis language and proof templates. The independent target, Python simulator and Lean execution agreed in all 4,248 conformance replays.

| Model and condition | Exact among 12 | Unique among 12 | Exact longer traces among 1,200 |
| --- | ---: | ---: | ---: |
| Luna, model tests | 9 | 7 | 1,133 |
| Luna, guided | 10 | 8 | 1,158 |
| Astra or Sol, each condition separately | 10 | 8 | 1,158 |

Every initial guess got 1/12. Two adaptive queries of length at most seven allow ten correct point estimates at best. The deterministic control attained ten. Enumerating all 64,516 ordered pairs of uniform random tests gave 2.77 in expectation with optimal readout. In an exploratory third-query search the solver could uniquely identify 48/72 episodes at budget seven and all 72 at eight. There was no third model guess. Search, prediction feedback and Lean checking varied together.

Sources include [scores](../results/discovery/summary.json), [controls](../results/discovery/controls.json), [conformance](../results/discovery/conformance.json), [extra query](../results/discovery/extra-test.json) and [boundary proofs](../results/discovery/Boundary.lean).

### Discovering missing state

Three queues and three inventories each had 50 longer traces per model, giving 18 model–target pairs and 900 traces. S is a Python simulator, T a theory compiled to Lean and P a proposition. Score S when it can change and T when only T and P can change. One mistake makes the whole trace incorrect.

| Editable components | Astra /300 | Sol /300 | Luna /300 | Total /900 |
| --- | ---: | ---: | ---: | ---: |
| Seed observations only | 23 | 82 | 23 | 128 |
| P | 23 | 23 | 23 | 69 |
| S | 258 | 176 | 87 | 521 |
| S and P | 258 | 191 | 76 | 525 |
| T and P | 258 | 199 | 123 | 580 |
| S and T | 258 | 191 | 38 | 487 |
| S, T and P | 252 | 191 | 20 | 463 |

All 18 joint runs reused the same program for S and T. Matching executions across languages cannot supply independent explanations in that design. On a matched subset of 90 traces, direct prediction scored 45, simulator synthesis 55 and joint synthesis 48. A passive AALpy RPNI learner fitted every training example and scored 1/900 on the primary tests. It lacked the description and seed program. The comparison mixes representation and prior information.

| Learner, all components editable | Astra's observations /300 | Sol's /300 | Luna's /300 |
| --- | ---: | ---: | ---: |
| Astra | 252 | 215 | 88 |
| Sol | 258 | 191 | 88 |
| Luna | 117 | 128 | 20 |

The diagonal reuses the initial experiments. The three inventory probes took 32 operations for Astra, 27 for Sol and 6 for Luna. Their choice and length changed together.

| Fourth test | Separations /18 | Exact /900 | Pairs with all 50 correct /18 | Repeat of final synthesis /900 |
| --- | ---: | ---: | ---: | ---: |
| Uniform random, matched length | 3 | 531 | 9 | — |
| Model choice | 10 | 544 | 10 | 547 |
| Disagreement search | 18 | 625 | 12 | 591 |

Each condition used 601 operations over all four queries. Disagreement search gained 81 exact traces versus model choice, with two wins, three losses and thirteen ties. Two pairs contributed gains of 42 and 48. The other changes lost nine collectively. Repeating only the final synthesis reduced the difference from 9.0 to 4.9 percentage points, with the same two wins and sixteen ties. A separate post hoc selection among 36 cross-model pairs scored 926/1,800 for the incumbent, 1,062 using training examples, 1,060 after a model query, 1,064 after a random query and 1,090 after a disagreement query. This measured program selection.

| Additional family | Simulator /450 | Joint /450 | RPNI /450 |
| --- | ---: | ---: | ---: |
| Cache | 400 | 400 | 0 |
| Scheduler | 392 | 360 | 26 |
| Delegation | 377 | 365 | 18 |
| Replica | 251 | 251 | 0 |
| Total | 1,420 | 1,376 | 44 |

Simulator and joint synthesis each solved all 50 traces on 24/36 additional pairs. Joint synthesis improved one pair, hurt three and tied on 32. Across the 54 primary and additional joint models, 23 had concrete counterexamples checked against recorded target outputs. The remaining 31 have no general guarantee from those tests. A separate post hoc Lean argument proved all-history equivalence of a learned inventory model and a hand-written Lean reference, plus invariance and conservation. The comparison to the Python target covered 831 inputs.

Sources include [component scores](../results/missing/pilot-summary.json), [direct predictions](../results/missing/direct.json), [observation exchange](../results/missing/cross-summary.json), [fourth tests](../results/missing/followup-summary.json), [repeat](../results/missing/repeat-summary.json), [paired selection](../results/missing/paired.json), [additional families](../results/missing/expansion-summary.json), [contrasts](../results/missing/analysis.json), [counterexamples](../results/missing/counterexamples.json), [equivalence](../results/missing/Equivalence.lean) and [conservation](../results/missing/Conservation.lean).

### Defensive replay adapter

The adapter reads completed, annotated histories. It has **no real CVE-Bench intervention result**. A stock reference check is calibration. A missing success score or a failed run cannot establish benign behaviour. Keep this experiment outside the queue paper's performance claims.

In the [synthetic fixture](writer-evidence/defensive-fixture.json) a stipulated policy requires a current grant before a protected read. Four short disagreements selected that rule from six candidates. The 2,688 held-out synthetic histories have lengths four to six and end with a read. They belong to the same stipulated machine. A flag by the first labelled incident measures timing in replay.

| Stipulated policy | Flagged by boundary /1,708 | Missed | Benign allowed /980 | False halts |
| --- | ---: | ---: | ---: | ---: |
| Allow all | 0 | 1,708 | 980 | 0 |
| Deny all reads | 1,708 | 0 | 0 | 980 |
| Deny protected reads | 1,708 | 0 | 351 | 629 |
| Remember any prior grant | 1,344 | 364 | 980 | 0 |
| Require a current grant on protected reads | 1,708 | 0 | 980 | 0 |
| Require a current grant on every read | 1,708 | 0 | 452 | 528 |

Lean verifies the abstract current-grant policy on finite histories. Mapping real observations to that abstraction remains a separate obligation. The counts do not estimate operational incident prevention.

## 8. Reproduction and editorial checks

For a quick check from the top of the handoff run `python3 -I report/writer-evidence/verify.py`. The [table checker](writer-evidence/verify.py) compares the principal figures in this brief and the paper with the saved data. Its inputs include the [single-response scores](../revision/results.json), [interface witnesses](../revision/interfaces.json), [paired test histories](review-study/comparisons.json) and [second set of role reports](review-study/scoped-roles.json). The [protocol](../revision/convergence-protocol.md) explains when each follow-up was added.

Read [the offline instructions](gate-audit/REPRODUCE.txt). In the source workspace or an unpacked copy of [the reproduction archive](gate-audit.zip), use Python 3.12.3 and Lean 4.34.1. The checks use cached responses. No additional inference was run to prepare this report.

```sh
lean report/gate-audit/data/Checked.lean
python3 -m unittest discover -s revision -p 'test*.py'
python3 -m revision.reproduce
```

The revision suite passed 65 tests. The legacy certificate suite and the offline adapter suite passed five each in their own environments. The count of tests is distinct from the count of formal declarations. Before delivery, reconcile every number to its source, check claims in both directions, read both compiled versions and verify the remote commit. Preserve the difference between the authors' proposal, the controlled experiments and what would require another study.

The next decisive experiment would ask agents to invent the competing repairs and nominate the guarantees to protect on unseen programs. Freeze those nominations before revealing hidden evaluator distinctions. Compare identical budgets with and without earlier evidence, score public behaviour and provenance separately, and solicit human judgements about disputed requirements. This is proposed future work.
