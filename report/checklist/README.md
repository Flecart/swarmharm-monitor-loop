# What three yeses leave out

[Illustrated report](report.pdf) · [Data](#what-a-response-can-tell-us) · [Proof](#when-an-interview-is-a-checklist) · [Main result](#does-branching-find-more-options) · [Witnesses](#the-same-answers-can-hide-another-option) · [Stopping rule](#when-every-remaining-example-agrees) · [Literature](#where-this-fits) · [Replay](#reproduction-notes)

**When can a rule learner stop asking?** · Research report, 1 January 2027

Two people could put a backpack in the same bottom cabinet. Suppose the cabinet is full. Would the top cabinet work? Yes. The shelf? Yes. The chest? Yes. Is that the whole list?

| Backpack in a child's room | Response A | Response B |
|---|---|---|
| First choice | Bottom cabinet | Bottom cabinet |
| Asked about three alternatives | Yes, yes, yes | Yes, yes, yes |
| Counter, not asked | Not tidy | Tidy |
| Any other tidy locations? | No | No |

These are two recorded [Housekeep](https://arxiv.org/html/2205.10712) responses, not an invented disagreement. We replayed questions against the original labels. The cabinet filling up is hypothetical. [Slots 5 and 0](results/twins.csv) show why **finding every option and knowing you found every option are different achievements.**

If the robot needs somewhere to put the backpack now, it has three answers. If it is writing a permanent rule that forbids every other location, the very same evidence is insufficient. We study which follow-up questions help with each job.

### What we tested

On 17,072 responses for 132 held-out object categories, we compared a fixed checklist with a policy that chooses its next question from earlier answers. Each could ask about three more locations. The adaptive policy found **80 more positive labels in total**, or 0.0047 per response. The object-resampling interval crosses zero. This is weak evidence for an adaptive advantage.

### What the comparison missed

A separate, exploratory audit found **606** responses like A among 8,481 apparent successes with something left to ask. In each, another response matched the object, room, first choice and every binary answer but contained at least one further positive. A second audit let the system stop when every matching training example said it was done. **112 of 492** such stops missed an option. The rule stopped on only 3.5% of cases with locations left to ask about.

> A useful specification learner should report what it has confirmed, what could still change the answer and what assumption would justify stopping. A list of successes alone cannot do all three.

## What a response can tell us

[Kant et al.](https://arxiv.org/html/2205.10712#S3) asked annotators to classify locations for an object in a room and rank locations within categories. The [released matrix](https://github.com/yashkant/housekeep/tree/ff57c791412ef11f1b66cafb242426afaf74f0a3/cos_eor/scripts/orm/amt_data) stores ten annotation slots per object and room. A **response** is one slot within that pair. Slot 5 in another room need not be the same person.

The [reader](https://github.com/yashkant/housekeep/blob/ff57c791412ef11f1b66cafb242426afaf74f0a3/cos_eor/scripts/orm/amt_data/read_data.py) uses positive ranks for locations after tidying, negative for misplaced and zero for implausible. We show the position ranked +1. A question reveals whether another position was positive. A richer variant distinguishes the two nonpositive categories. We never infer a placement outside the menu.

For example, the backpack records give ranks +3, +4, +2 for the top cabinet, shelf and chest in A, and +2, +3, +5 in B. Neither interview sees that order. On the counter the ranks are −6 and +4. The example depends on observing **binary answers**, not the full ranking. [Example check](test_study.py)

| Object split | Objects | Raw slots | Rank gaps or repeats | No first choice | Used |
|---|---|---|---|---|---|
| Training | 110 | 18,700 | 14 | 4,530 | 14,156 |
| Validation | 27 | 4,590 | 2 | 1,238 | 3,350 |
| Test | 132 | 22,440 | 6 | 5,362 | 17,072 |

We required contiguous ranks starting at one on each sign separately. Of 45,730 slots, 45,708 passed. That consistency supports treating the columns within a task as a joint ranking. It does not validate participant identities or the reliability of the judgments. A further 11,130 slots lacked a starting choice. **We kept the 4,671 test responses with a first choice but no alternative.**

### How much the first choice hides

There were 8,764 distinct test triples of object, room and first choice. Of these, 4,533 occurred only once. **3,556 of the 4,231 repeated triples** had different sets of alternatives; 1,597 even disagreed on whether any alternative existed. This is disagreement between records, not evidence that a person contradicted themselves.

Give a predictor the test answers in advance but require one output per triple. Its best exact-set score is the sum of the largest set frequency in each group: **12,074/17,072 (70.7%)**. Excluding singleton groups, it is 7,541/12,539 (60.1%). This is a retrospective ceiling for those inputs, not a trained model score. Additional information about an individual could change the ceiling. [Counts and distributions](results/study.json)

## When an interview is a checklist

Suppose we want one fallback. The system asks binary questions about named locations and stops at the first positive. No explanations, timing cues or other observations are available. Both policies see the same initial context. A checklist may depend on that context, and may stop early. It need not ask all three questions.

> **Proposition 1.** For any finite binary interview that stops on success, there is a checklist with exactly the same questions, stopping time and outcome on every fixed response.

**Proof.** Fix the context and any random seed. Simulate the interview by answering no until it stops or reaches its budget. Write down the questions in order. In a real run, a second question is needed only if the first answer was no. More generally, whenever question number j is reached, the entire preceding history consists of the same j minus one refusals as in the simulation. The next question is therefore identical. The first yes or the end of the list terminates both runs. Averaging over seeds preserves equality. No independence assumption on locations is needed.

![First success has one continuation path. Counting more alternatives can use both branches.](figures/branch.png)

### Two small counterexamples to a broader claim

**Keep going after yes.** Suppose equally likely sets of alternatives are A and B together, or C alone. With two questions, ask A, then B on yes and C on no. The average is 1.5 positives. Every two-item list averages 1. This is the [active search](https://arxiv.org/abs/1206.6406) objective.

**Distinguish two kinds of no.** Suppose each of three records has just one positive: A, B or C. Ask A. If the B record calls A misplaced and the C record calls it implausible, the next question can always succeed. Any fixed pair covers only two records. Equal question counts need not mean equal information or effort.

The proposition does **not** make asking useless. We still need the answers to know which candidate works. It says that a study of branch selection cannot demonstrate a benefit where only one branch ever continues. [Executable checks](test_study.py)

## Does branching find more options?

**Planned comparison.** Both policies use training responses from the same room with the same first choice. Neither gets object semantics or a person identifier. The checklist asks about the most frequently positive remaining locations. The tree maximizes total positive answers over all binary branching plans up to the budget. Both continue after yes. Each optimum is for the empirical training pool, not for new objects.

| Budget on test | Uniform, expected | Checklist | Adaptive | Adaptive minus list |
|---|---|---|---|---|
| 1 | 0.2412 | 0.4578 | 0.4578 | 0.0000 |
| 2 | 0.4326 | 0.7583 | 0.7606 | +0.0023 |
| 3 | 0.6167 | 0.9667 | 0.9714 | +0.0047 |

The entries are confirmations per response, not percentages. Policies were fit separately at each budget. At three, both deterministic arms made 45,869 queries because some rooms ran out of candidates. The checklist found 16,503 alternatives, the tree 16,583, out of 27,743 positives. Even knowing the answers in advance, at most 23,724 could be queried within budget.

![Paired gain per 100 responses: training 6.50, validation minus 0.09, test 0.47.](figures/gain.png)

**The tree helped on 1,363 responses, hurt on 1,276 and tied on 14,433.** It covered all alternatives on 11,554 responses versus 11,502 for the list, but found at least one on 42 fewer. The primary paired difference was +0.00469 per response, with a 95% object-bootstrap interval of **−0.00269 to +0.01231**. Neither superiority nor equivalence follows.

Equal weighting of object categories gives +0.00676; 67 categories improved, 58 worsened and 7 tied. Leaving out one room at a time gives +0.00232 to +0.00647. Restricting to 13,999 menus with more than three alternatives to ask about gives +0.00571.

The tree gained 920 confirmations on the same training responses it optimized, lost three on validation and gained 80 on test. This is a comparison of two fitted methods, not an upper bound on the value of all adaptive questioning. [Objects](results/objects.csv) · [Rooms](results/rooms.csv) · [Analysis plan](PROTOCOL.md)

## If one fallback is enough

We refit the policies for **first success**. The coverage list maximizes the number of training responses with a positive anywhere in the list. This can favor a less popular location that helps different people. The frequency list ignores overlap. The tree can exploit the difference between a misplaced and an implausible location after a negative answer. No policy sees the ranks of the alternatives.

| Test policy | Hit by 1 | Hit by 2 | Hit by 3 | Mean calls at cap 3 |
|---|---|---|---|---|
| Uniform order, exact expectation | 24.12% | 38.45% | 49.09% | 2.173 |
| Frequency list | 45.78% | 56.98% | 63.39% | 1.771 |
| Maximum training coverage list | 45.78% | 56.89% | 63.10% | 1.774 |
| Two kinds of no | 45.78% | 57.12% | 63.42% | 1.827 |

The denominator stays 17,072, including the 4,671 with no fallback. Only 12,401 had any, so the attainable rate is 72.64%. The frequency list reached 10,822 of these (87.27%). A hit is an explicit confirmation, not a guess or a successful robot action.

### Did the explanation help?

At cap three, the richer tree found 10,827 fallbacks, **54 more than the coverage list but only five more than the frequency list**. It used 31,196 calls, compared with 30,282 and 30,241 respectively. Against the coverage list the gain was 0.32 percentage points; the descriptive object-resampling interval was −0.10 to +0.72 points. We did not measure the extra burden of classifying a negative.

The richer tree covered 370 more training responses than the coverage list, but only seven more validation responses. The simpler frequency list beat both on validation. More flexible training optima can exploit patterns that fail to transfer. These data do not isolate sampling variability from distribution shift.

> The large improvement here is over random order. Using known placement frequencies and using each new reply to choose the next question are different interventions. An experiment comparing only a smart interview to random queries would conflate them.

[Policy definitions](policy.py) · [All training, validation and test budgets](results/study.json)

## The same answers can hide another option

**Exploratory audit, designed after the primary results.** Take the three-question policies that keep going after a yes. A response is *complete in hindsight* when the questions have reached every positive alternative. We set aside 3,073 responses where the room simply ran out of locations. In each remaining success, we look for a second recorded response that would make the same interview look complete when it was not.

The second response must match the **object, room, first choice and ordered sequence of questions and binary answers**. It must also have a positive outside the questions. This is more demanding than merely finding different opinions about the same object. We count each successful target once, however many witnesses exist.

| Test responses | Checklist | Adaptive |
|---|---|---|
| All alternatives reached, including exhausted menus | 11,502 | 11,554 |
| All reached, some locations unasked | 8,429 | 8,481 |
| Also have a second matching transcript | 3,539 | 3,492 |
| Also have a witness with a hidden positive | 647 | 606 |
| Of these, target had at least one alternative | 328 | 275 |

The adaptive policy has a recorded counterexample on **606/8,481 (7.15%)** of open-menu successes, or **606/3,492 (17.35%)** with another matching transcript. These are different denominators. In 1,923 of the 8,481 cases, not even a second response with the same starting triple exists. Silence in a panel of at most ten is weak evidence.

### A sharp limit inside this archive

Consider a reviewer who can see the triple and the transcript, but not the slot. Require zero false claims of completeness on this panel. Every witnessed target must be left unresolved: the reviewer would make the same claim on the incomplete partner. Conversely, a lookup table can accept every transcript group with no incomplete member. Thus **7,875 of 8,481** is the exact maximum number of adaptive open-menu successes that reviewer can certify without a panel error.

That lookup table is allowed to see the evaluation panel. It is not a deployable reviewer. The 606 witnesses are not 606 mistakes by a system that claimed to be finished. They show what any such claim would have to distinguish. [All 1,253 witness rows across both arms](results/twins.csv) · [Audit plan](AUDIT-PLAN.md)

> A witness is asymmetric. A's answers are compatible with B's extra option, but A is the complete target. Counting both sides as two lost successes would double-count the evidence.

## How many questions would certify the list?

The backpack illustrates the cost of a **negative** answer. In response A the top cabinet, shelf and chest are all positive. Confirming them uses three questions. Response B agrees on all three. Ruling out B requires asking about the counter as well. If the only possible answers were the recorded profiles for this backpack and first choice, four questions would suffice for A.

### Proposition 2 · a target-specific certificate

Let \(S\) be the target set of alternatives and \(F\) a finite family of possible sets, one of which is \(S\). We require **both** a direct yes for each member of \(S\) and enough evidence to exclude every different member of \(F\). The minimum number of binary questions for this target is

\[c(S,F)=|S|+\operatorname{hit}\big(\{T\setminus S:T\in F,\ S\subsetneq T\}\big).\]

The hitting number is the fewest locations needed to touch every displayed difference set, zero for an empty family. One negative can eliminate several rivals if they all include that location.

**Proof.** The direct confirmations force us to ask every member of S. This eliminates every candidate missing a member of S. Each remaining rival is a strict superset T. It agrees until we ask about at least one of its extra locations. Thus our negative questions must hit every difference set. Conversely, ask S and a minimum such hitting set. All positives have been confirmed and no different candidate survives. This proves necessity and sufficiency.

### What the bound costs here

Use all recorded sets with the same test triple as the family. For **4,366 of 17,072** targets, at least one additional negative was needed. Positive count alone makes three questions insufficient on 1,918 targets. Requiring a certificate raises that to 2,030, an additional 112. This count is unrelated to the 112 false stops on the next page.

Of the 606 witnessed adaptive successes, 71 could not have been certified within three questions even with hindsight. For the other 535, a different choice of questions could have certified the individual target in this panel. That does not mean one policy could certify all 535. [Exact counts](results/audit.json)

This is a best path for a **known target**, not one decision tree that achieves all paths. If every subset of the menu is possible, each unasked location can be added alone. Only exhaustion then certifies the list. Conversely, a singleton panel can make a certificate trivially cheap. The requirement for explicit positive evidence is stronger than ordinary identification by a [teaching set](https://doi.org/10.1006/jcss.1995.1003).

## When every remaining example agrees

The previous bound used evaluation responses. Now use **only training examples** to decide when to stop. After three questions, keep the training profiles with the same room and first choice that agree with the entire binary transcript. Stop if at least one survives and **none** lists an unasked positive. Abstain when none survive. The test response is used only to score the decision.

![Of 13,999 open menus, the adaptive policy's stopping rule declares 492 complete. 380 are correct and 112 are wrong.](figures/stops.png)

Among 13,999 open test menus under the adaptive policy, 56 had no match and 13,451 had at least one survivor proposing a further positive. The rule stopped 492 times (3.51%). **112 of those stops were false (22.8%)**, leaving 215 positives undiscovered. This is 0.80% of open menus, not 22.8% of all interviews. The false stops span 41 of the 53 distinct stopping patterns of room, first choice and transcript.

Including exhausted menus would make the rule look much safer: all 3,073 such cases closed correctly by construction, lowering the apparent error rate to 112/3,565 (3.14%). They test no inference about the unasked. This is why the denominator matters.

| Minimum matching training responses | Checklist: wrong / stops | Adaptive: wrong / stops | Adaptive patterns |
|---|---|---|---|
| 1 | 93 / 409 | 112 / 492 | 53 |
| 5 | 30 / 288 | 49 / 386 | 19 |
| 20 | 8 / 178 | 7 / 177 | 2 |

The seemingly attractive 7/177 result rests on **two** patterns. On validation, the corresponding figure was 4/32, and at minimum one it was 31/110. The checklist had 5/33 and 23/83 respectively. Higher support both changes the cases and reduces coverage. We have not calibrated a reliable threshold.

Agreement was informative: 39.8% of the adaptive deferrals with a nonempty pool were incomplete, compared with 22.8% of stops. It still was not a guarantee. A count of 109 matching responses can represent a **single distinct positive set**. [Every open-menu stop](results/stops.csv) · [Validation and test audit](results/audit.json)

## What a fourth question buys

### The strongest-looking stop

In the television room, the first choice is the bottom cabinet. Sofa? No. Shelf? Yes. Coffee table? No. The two locations left are chair and sofa chair. All **109 matching training responses**, across 64 objects, have no further positive. They agree perfectly. Here is what happened on new objects with exactly that answer pattern.

| Split | Matching profiles | Neither | Chair only | Sofa chair only | Both |
|---|---|---|---|---|---|
| Training | 109 | 109 | 0 | 0 | 0 |
| Validation | 31 | 27 | 2 | 2 | 0 |
| Test | 161 | 154 | 3 | 2 | 2 |

This is the largest stopping pattern, selected after inspection. It accounts for all seven adaptive false stops at support 20. The 161 test records come from 89 object categories. The unanimity is real; the assumption that those training examples exhaust new responses is not. [Cell reconstruction](audit.py)

### Ask where the remaining examples all say no

In every open-menu stop, all survivors predict no everywhere left. We tried one more question, using either the most frequent remaining positive across the whole training room or the original room and first-choice pool **before** filtering. We also computed uniform selection exactly. These are challenges to the stopping rule, not questions chosen with knowledge of the hidden answer.

| Test stops challenged | Wrong stops | Uniform, expected refutations | Whole room | Room and first choice |
|---|---|---|---|---|
| Checklist: 409 | 93 | 43.45 | 34 | 45 |
| Adaptive: 492 | 112 | 48.08 | 55 | 52 |

The room question exposed **55 of 112** adaptive false stops at a cost of 492 questions: about nine questions per exposed error. It did worse than random after the checklist. On validation it found 15 of 31 after the tree and 13 of 23 after the list. The groups differ; this is not a randomized comparison of challenge strategies.

> A new yes refutes the claim that the list was complete. A new no does not usually prove it. After the adaptive room challenge, 57 false stops remained among the 437 negative answers. A challenge is not a repair.

## Where this fits

This is a targeted map of adjacent work, not a systematic search or a priority claim. The techniques below predate this audit. Its contribution is a matched comparison and a set of observable counterexamples to a particular stopping argument.

### Household preferences and incomplete labels

[Housekeep, Kant et al.](https://arxiv.org/abs/2205.10712) already allows multiple correct locations. [TidyBot, Wu et al.](https://arxiv.org/abs/2305.05658) generalizes preferences from examples. [PARSEC and ContextSortLM](https://arxiv.org/abs/2505.11108) explicitly handle multiple valid placements. We do not claim to discover that people allow more than one answer. We ask when evidence for a particular response licenses closing the list.

[Cole et al., single-positive multi-label learning](https://arxiv.org/abs/2106.09708) study incomplete labels. Our starting label is the highest-ranked positive rather than a random draw. We count queried confirmations, not an inferred label's accuracy.

### Choosing a question

[Radlinski, Kleinberg and Joachims](https://www.cs.cornell.edu/people/tj/publications/radlinski_etal_08a.pdf) optimize finding a relevant result in a ranked list. [Kveton et al.](https://proceedings.mlr.press/v37/kveton15.html) analyze the first attractive item in a cascade. [Garnett et al.](https://arxiv.org/abs/1206.6406) optimize the number of positives discovered. [Nguyen and Garnett](https://proceedings.mlr.press/v206/nguyen23d.html) consider diversity and diminishing returns. We deliberately compare two simple objectives before asking what is still unknown.

### Identifying a rule and knowing when to abstain

[Goldman and Kearns](https://doi.org/10.1006/jcss.1995.1003) study teaching sets. [Golovin, Krause and Ray](https://arxiv.org/abs/1010.3091) study adaptive identification of a relevant class. [Bessiere et al.](https://arxiv.org/abs/2003.06649) elicit constraints through partial queries. Our certificate adds direct confirmation of every positive and is explicitly relative to a finite family.

[El-Yaniv and Wiener](https://jmlr.org/papers/v11/el-yaniv10a.html) motivate reporting error alongside coverage. [Lakkaraju et al.](https://arxiv.org/abs/1610.09064) seek errors that models make with high confidence. Our stop is logical agreement inside a sampled family, not calibrated confidence.

### Why this is a specification problem

[Jha et al.](https://people.eecs.berkeley.edu/~sseshia/pubdir/synth-icse10.pdf) ask an oracle to separate programs that fit past observations. [Salay et al.](https://www.cs.toronto.edu/~jenhork/Papers/REUncertaintyREJ.pdf) model uncertainty explicitly. Our fourth question targets a harder case for disagreement-based selection: every remaining candidate gives the same answer, yet the family itself may be wrong. [The broader review](../literature/README.md) connects this problem to executable tests and alternative implementations.

## What would change the conclusion?

### A claim to take forward

A review process can protect each confirmed option while leaving other options undecided. Turning the observed list into an exhaustive rule needs separate evidence. In software, testing that undo refuses to overflow a full queue does not say whether the program must keep the undo record. The [queue study](../literature/README.md#the-paper-in-one-example) supplies a second illustration, not an independent replication of the household numbers.

### Where this evidence stops

Housekeep asks about typical tidy placement, not personal permission, physical feasibility or binding requirements. Some rankings are surprising. Disagreement can reflect noise, context, misunderstanding or real preferences. Removing the first choice could change the ranking itself. Asking sequentially could change a person's answer. We replay static labels, so neither effect is measured.

The policies know rooms but ignore object semantics. A stronger learned model might change the comparison. Splitting by object does not hold out people or rooms. Pool size is not an independent sample size. The audit was designed after the primary results. None of these trials tests a language model, robot, persistent revision process or an entire specification language.

### Next experiment · proposed, not run

**Measure agreement again on fresh owners.** After appropriate ethics review and consent, collect a preferred option and separate judgments for at least six locations per item. Allow acceptable, unacceptable and undecided. Ask separately which answers bind future decisions. Repeat a subset to measure instability and ask directly whether the list is exhaustive. Do not equate undecided with no.

**Match the evidence.** Split by participant and task mechanism. Freeze two methods on the [same task](../../BENCHMARK.md): simulated use followed by revision, and explicit probing of alternative rules. Give both the same starting demonstration, active obligations, candidate locations, query budget and later change. Include the frequency checklist. Require a transcript, a proposed rule, a possible way to refute it and a decision to stop or defer.

**Make the claim falsifiable.** At matched cost and coverage, compare false declarations of completeness, retained explicitly allowed alternatives and ordinary successful placements after the change. Reserve a random fourth question as a control. Report owner-level paired uncertainty. If closure errors vanish on stable repeated judgments, or cheap replay preserves the same choices, narrow the thesis rather than crediting more elaborate machinery.

## Reproduction notes

### Source and chronology

The [initial design](https://github.com/Flecart/swarmharm-monitor-loop/blob/7b8bd0565951684464b970b663e725d7ef962926/report/checklist/PROTOCOL.md) preceded policy fits and held-out comparisons. The [audit plan](AUDIT-PLAN.md) followed those comparisons. These are local design records, not external preregistrations. The television example, grouping by transcript, exact panel ceiling and guitar exclusion check are additional descriptive analyses.

The [pinned archive](https://github.com/yashkant/housekeep/tree/ff57c791412ef11f1b66cafb242426afaf74f0a3/cos_eor/scripts/orm/amt_data) has 128 room-location pairs in 17 room types and 269 object strings. The paper reports 268 categories. The [authors' score evaluator](https://github.com/yashkant/housekeep/blob/ff57c791412ef11f1b66cafb242426afaf74f0a3/cos_eor/scripts/orm/evaluate_scores.py) explicitly drops guitar; we use the full split file. Dropping its 120 test responses changes the primary gain to 82/16,952. Requiring only a unique positive rank one and refitting gives 81/17,077. Neither changes the interpretation.

### Estimation and implementation

[The optimizer](policy.py) scores each possible next question by its immediate training positives plus the sum of the best continuation totals in the permitted branches. Remove the question and reduce the budget at each step. An empty branch contributes zero to fit and falls back to the original pool for that context. Ties prefer more immediate hits, then source order. The median matched training pool per test row was 163; the minimum was nine, so no whole-room fallback was needed initially.

Uniform baselines use sampling without replacement. With n options and k positives, the probability of missing through b questions is the fraction of size-b subsets drawn entirely from the n minus k negatives. Sum miss probabilities from zero through b minus one for expected first-hit calls. Cap b at the menu size. [Analysis script](study.py)

The interval resamples 132 whole test object groups with replacement 10,000 times, seed 2027. Each draw uses the pooled paired difference divided by the pooled response count. We take ordered draws 250 and 9,750. This measures sensitivity to the object mix with fitted policies held fixed, not uncertainty over new people or training samples.

### Replay from the repository root

```sh
python3 report/checklist/study.py --check
python3 report/checklist/audit.py --check
python3 -m unittest discover -s report/checklist -v
uv run report/checklist/build.py
```

Python 3.12.3, standard library except PDF production. [Loader and hashes](archive.py) fetch four upstream files on first use and parse data without executing the object pickle. [Tests](test_study.py) include all 1,024 three-location target/family pairs and every published witness and stop. These are executable checks, not machine-verified proofs. [Artifact guide](ARTIFACT.md)
