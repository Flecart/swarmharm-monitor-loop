# What was on the two forms?

[Short report](README.md) · [PDF of these notes](evidence.pdf) · [Comparison](#how-did-the-programs-pick-their-questions) · [Uncertainty](#how-much-did-the-object-mix-matter) · [First yes](#what-if-one-alternative-is-enough) · [Proof of completeness](#what-would-it-take-to-prove-the-list-complete) · [Stopping rule](#how-often-did-the-rule-miss-a-place) · [Fourth question](#what-did-a-fourth-question-catch) · [Related work](#what-does-this-add-to-housekeep) · [Reproduction](ARTIFACT.md)

[Housekeep](https://arxiv.org/html/2205.10712#S3) asked people to classify and rank places for an object in a room. We call one such record a *form*. The authors report 372 annotators. A form is not a unique person, and we never connect records across rooms or objects by respondent number.

### Sorting toy, TV room

These are all six locations in the [two records](results/trace.json) from the short report. We call the archive’s “sofa chair” an armchair to distinguish it from the sofa and the ordinary chair. The [archive reader](https://github.com/yashkant/housekeep/blob/ff57c791412ef11f1b66cafb242426afaf74f0a3/cos_eor/scripts/orm/amt_data/read_data.py) uses positive ranks for tidy places, negative ranks for misplaced items and zero for implausible locations.

| Place | Form A | Form B | What the program saw |
|---|---|---|---|
| Bottom cabinet | +1 | +1 | First choice on both |
| Sofa | −1 | −1 | No on both |
| Shelf | +2 | +3 | Yes on both |
| Coffee table | −4 | −3 | No on both |
| Ordinary chair | −3 | −2 | Hidden |
| Armchair | −2 | +2 | Hidden |

Asking for the shelf’s **rank** would have distinguished these forms. We asked only whether the shelf counted as tidy. We read that answer from the archive. We never asked anyone to reconsider their choices after the cabinet filled up.

### What we can learn from the first choice

In the test data, 4,231 combinations of object, room and first choice appeared more than once. For 3,556 of them, the forms disagreed about the alternatives. In 1,597 they even disagreed about whether there was an alternative.

Imagine giving the same answer every time a combination recurs. Even if we could read the test data first and choose the most common set for each combination, we would match [12,074 of 17,072 forms](results/study.json) exactly (70.7%). Excluding combinations seen once, we would match 7,541 of 12,539 (60.1%). Extra information about the individual could change that limit.

## How did the programs pick their questions?

We planned to count how many alternatives each method confirmed, not how often it could guess the whole list. We trained both on forms with the same room and first choice, pooling objects. The [analysis plan](PROTOCOL.md) preceded fitting and scoring. We kept both the validation and test objects out of training.

### Picking the questions

**Checklist.** Count how often each remaining place was marked tidy. Pick the most frequent places. This maximizes the total number of yes answers on the training forms because each place contributes its own count, even if the same forms say yes to several places.

**Adaptive program.** Try each possible first question. Count its yes answers. Split the forms into those that say yes and those that say no. For each group separately, find the best use of the remaining questions by repeating the process. Add up the three counts and choose the best first question. After a tie, prefer more immediate yes answers, then the archive’s location order. [Implementation](policy.py)

### What the programs found

Each row uses programs trained separately for that limit. The entries count yes answers per 100 test forms. They are not percentages of forms with an answer. Random choice draws different locations without replacement; we calculated its expectation exactly.

| Question limit | Random | Checklist | Adaptive | Difference |
|---|---|---|---|---|
| 1 | 24.12 | 45.78 | 45.78 | 0.00 |
| 2 | 43.26 | 75.83 | 76.06 | +0.23 |
| 3 | 61.67 | 96.67 | 97.14 | +0.47 |

With a limit of three, each method asked 45,869 questions. Some rooms had fewer places to ask about. Of 27,743 alternatives, the checklist reached 16,503 and the adaptive program 16,583. Even with the answers in advance, three questions per form could reach at most 23,724.

On [9,846 forms](results/trace.json), including both toy forms, the methods asked about the same places. They asked about different places on 7,226 forms but still tied on 4,587 of those. The adaptive program won on 1,363 forms and lost on 1,276. Some wins and losses involved more than one place, so the net gain is 80, not 87.

## How much did the object mix matter?

The adaptive program did much better on the forms we used to design it. That advantage shrank on objects it had never encountered. The planned measure gives each form the same weight.

| Data | Forms | Checklist | Adaptive | Extra yeses |
|---|---|---|---|---|
| Training | 14,156 | 13,922 | 14,842 | +920 |
| Validation | 3,350 | 3,005 | 3,002 | −3 |
| Test | 17,072 | 16,503 | 16,583 | +80 |

### Varying the test objects

We drew 132 object types with replacement, keeping every form for each drawn type and scoring both methods on the same draw. We repeated this 10,000 times with the two programs fixed. The difference was **+0.47 yes answers per 100 forms**, with a 95% bootstrap interval from **−0.27 to +1.23**. The comparison leaves room for a small advantage in either direction. It does not show the two methods are equivalent.

We used Housekeep’s existing object split rather than drawing a random sample. The room types stayed fixed, and a person may have filled in several forms. This interval describes how much the result depends on the archived mix of objects. It does not measure uncertainty about new households or respondents.

[Across object types](results/objects.csv), 67 favored the adaptive program, 58 favored the checklist and seven tied. Weighting object types equally gave +0.68 per 100 forms. [Leaving out one room type](results/rooms.csv) at a time gave +0.23 to +0.65. Restricting the comparison to rooms with more than three other locations gave +0.57.

### How many training examples guided each choice?

We checked this after the planned comparison. Among forms that reached each question, the median number of matching training forms fell from 164 at question one to 74 at question two and 37 at question three. In 1,104 of the 13,999 third questions, fewer than ten training forms still matched. In seven, none did. The program then reused the original room and first-choice group, excluding places already asked about. [Counts](results/trace.json)

What if we change the training data instead? We [refitted both methods](results/refit.csv) after removing each training object type in turn. In all 110 runs the adaptive program stayed ahead on the original test forms, by 40 to 135 yeses (median 83). This checks the influence of one training type at a time. It does not simulate independent training samples or new participants.

## What if one alternative is enough?

If the first yes ends the search, can earlier replies help choose the next question? With only yes and no, the answer is no. If you have reached the third question, you already know the first two answers: no and no.

**Proposition 1.** With fixed starting information and no other feedback, every finite yes/no interview that stops at the first yes has a checklist that asks exactly the same questions and stops at the same time on every form.

**Proof.** Fix any random choices in advance. Run the interview once, always answering no. Write down its questions until it stops. Whenever the interview needs another question, every answer so far has been no. That is exactly the history we used when we wrote down the next question on the list. A yes ends both runs; otherwise they reach the same end of the list. The argument works for each random seed separately.

The list can still depend on the room and first choice. And the result changes if a no tells us *why*, or if we continue after yes. For example, suppose half the forms accept only the two chairs and the other half accept only the shelf. Ask about one chair. On yes, ask about the other chair; on no, ask about the shelf. This finds 1.5 places per form. No fixed pair averages more than one. [Example checks](test_study.py)

### What did richer answers cost?

Here each method stops on the first yes. The coverage list maximizes the number of training forms with at least one yes. The last method also learns whether a no means misplaced or implausible. Each row follows **one** program with a limit of three. Columns 1 to 3 count the forms whose first yes came at that question.

| Method | 1 | 2 | 3 | Any yes | Questions |
|---|---|---|---|---|---|
| Frequency list | 7,815 | 1,912 | 1,095 | 10,822 | 30,241 |
| Coverage list | 7,797 | 1,907 | 1,069 | 10,773 | 30,282 |
| Two kinds of no | 7,146 | 2,295 | 1,386 | 10,827 | 31,196 |

Only 12,401 forms had an alternative. Choosing places at random without replacement would average 8,380 successes and 37,101 questions, rounded to whole numbers. Richer answers yielded five more successes than the frequency list for 955 extra questions. Against the coverage list, the difference was 54 successes, or +0.32 percentage points (descriptive 95% interval: −0.10 to +0.72). [Costs](results/study.json) · [First yes by question](results/trace.json)

## When do identical answers hide a difference?

This section and the next three explore questions we asked **after** the planned comparison. First we looked at forms like the toy pair. For form A, the adaptive program found everything. For B, it missed the armchair. We count A once as a complete form with a misleadingly similar partner. We do not count A as an error.

### What the full forms revealed

Of 17,072 forms, 3,073 had no unasked places left. Here are the other 13,999. “Complete” means we checked the full form and found no hidden yes. A partner had to match the object, room, first choice and every question and answer, yet have at least one more tidy place.

| Yes answers | Forms | Complete | Complete with such a partner |
|---|---|---|---|
| 0 | 4,283 | 2,662 | 331 |
| 1 | 5,198 | 3,064 | 116 |
| 2 | 3,269 | 2,029 | 103 |
| 3 | 1,249 | 726 | 56 |
| Total | 13,999 | 8,481 | 606 |

Even among the 1,249 forms with three yeses, **523 still had another yes**. This differs from asking whether we could recognize the 726 complete forms. For at least 56 of those we could not, because of a matching partner. The [checklist](results/twins.csv) had 647 such cases among its 8,429 complete forms with places left to ask about.

### Could a perfect record keeper tell?

Give a reviewer access to every test form in hindsight. Group forms by the information the reviewer sees. To make no mistakes in this archive, the reviewer can mark a group complete exactly when **every** form in it is complete. One incomplete form rules out the whole group. Conversely, a lookup table can accept all remaining groups.

| Group by room, first choice and answers | Groups | One form only | Complete forms identifiable |
|---|---|---|---|
| Also use object name | 11,417 | 9,678 | 7,875 of 8,481 |
| Ignore object name | 922 | 80 | 168 of 8,481 |

The apparent advantage of naming the object owes much to sparse data. Of the 7,875 identifiable forms, 4,989 stood alone. The program in our study ignored object names and never had access to this [lookup table](trace.py).

## What would it take to prove the list complete?

A second pair of forms shows why we sometimes need to hear a no. Both put a backpack in the bottom cabinet in a child’s room. Both also accept the top cabinet, shelf and chest. Only one accepts the counter. Both methods asked about the three places the forms agreed on. [Check the two records](test_study.py)

Suppose we know that only the archived answers for this backpack, room and first choice are possible. For the shorter list, three yeses confirm all the alternatives. A fourth question about the counter earns a no. It rules out the longer list. This conclusion depends on the assumption about which answers are possible.

### Proposition 2: the fewest questions for one known form

Let \(S\) be the actual set of alternatives and \(F\) a finite family of possible sets containing \(S\) as a member. Require an explicit yes for each member of \(S\) and enough evidence to exclude every other set in \(F\). The minimum number of questions for this particular target is

\[c(S,F)=|S|+\operatorname{hit}\big(\{T\setminus S:T\in F,\ S\subsetneq T\}\big).\]

Here “hit” means the fewest places needed to touch each displayed set of extras. If there are no larger sets, this number is zero.

**Proof.** We must ask about every member of S. Those yeses eliminate each rival missing a member of S. Every remaining rival T contains all of S plus some extras. To rule T out we must ask about at least one of its extras. A single no can rule out several rivals. Asking about S and a smallest collection that touches every rival’s extras therefore suffices, and fewer questions cannot work.

### How restrictive is the assumption?

If any subset of places is possible, each unasked place could be the only missing yes. We must ask about them all. At the opposite extreme a family with one set needs no negative answers.

Using the recorded forms for each object, room and first choice, [4,366 of 17,072 forms](results/audit.json) needed at least one no. Three questions could not cover all the yeses on 1,918 forms. Requiring proof raised that number to 2,030. Of the 606 complete forms with a partner, 71 required more than three questions even with hindsight. A shortest route for a known answer does not give one strategy that finds every such route.

## How often did the rule miss a place?

Now set the test forms aside when deciding whether to say “complete.” Start with training forms from the same room with the same first choice. Keep only those that agree on every answer to the program’s three questions. Require at least one match. Say “complete” only if no match lists a further tidy place. [Exploratory plan](AUDIT-PLAN.md)

Of the 13,999 test forms with places still hidden, the adaptive program had 56 with no match. In 13,451 cases at least one match listed another place. The rule withheld judgment in both situations. It declared **492 lists complete (3.51%)**. Of these, **112 were incomplete (22.8%)**, hiding 215 places in all. The 3,073 forms with no places left to ask about would have required no guess.

### Does demanding more matches help?

| Minimum matches | Checklist: wrong / declared | Adaptive: wrong / declared | Adaptive patterns |
|---|---|---|---|
| 1 | 93 / 409 | 112 / 492 | 53 |
| 5 | 30 / 288 | 49 / 386 | 19 |
| 20 | 8 / 178 | 7 / 177 | 2 |

We found 53 distinct combinations of room, first choice and answers among the 492 declarations. Just two survived the strictest cutoff for the adaptive program. The TV room accounts for 161 of those 177 cases and all seven mistakes. On validation, the rule missed a place in 4 of 32 declarations at this cutoff and 31 of 110 at the loosest one. We have no reliable threshold for a new setting. [Every declaration](results/stops.csv)

### Why the size of the room’s list matters

In a later check we excluded the 56 forms with no match. We compared the adaptive rule with choosing the same number of forms at random **within each room type and number of yeses**. The last column gives the expected number of wrong declarations under that comparison.

| Places still hidden | Wrong / declared | Incomplete / deferred | Expected wrong |
|---|---|---|---|
| 2 or 3 | 57 / 413 | 1,592 / 6,122 | 82.6 |
| 4 or more | 55 / 79 | 3,762 / 7,329 | 49.3 |

The rule made fewer mistakes than this comparison in the first group but more in the second. It selected very few forms in the second group. Treat that contrast as [exploratory](trace.py), not as a rule for choosing a cutoff.

## What did a fourth question catch?

We chose the toy example after seeing the results. It illustrates the most common of 53 patterns among the adaptive program’s declarations. It starts with the bottom cabinet in the TV room. The sofa gets a no, the shelf a yes, and the coffee table a no. Only the two chairs remain hidden.

| Forms matching this pattern | Neither chair | Chair only | Armchair only | Both |
|---|---|---|---|---|
| Training: 109 | 109 | 0 | 0 | 0 |
| Validation: 31 | 27 | 2 | 2 | 0 |
| Test: 161 | 154 | 3 | 2 | 2 |

The training forms cover 64 object types, the test forms 89. These are counts of records, not independent votes from 109 people about one toy. The seven exceptions in the test data include a lunch bag, which one response placed on either chair. [Reconstruct the counts](audit.py)

### Choosing a place when every match predicts no

We tried one extra question each time the rule declared a list complete. We could not use the matching forms to pick a promising location: they all said no to everything left. Instead we counted how often each remaining location appeared as tidy on **all training forms for the room**. We picked the most frequent. For the toy, that was the armchair.

We also counted frequencies in the smaller group that shared the room and first choice, before filtering by the three answers. For comparison, a uniform draw would expose a mistake with probability equal to the fraction of unasked places marked tidy.

| After which method? | Extra questions | Mistakes | Random, expected | Whole room | Room and first choice |
|---|---|---|---|---|---|
| Checklist | 409 | 93 | 43.45 | 34 | 45 |
| Adaptive | 492 | 112 | 48.08 | 55 | 52 |

The last three columns count mistakes caught. The whole-room choice beat random in one group and fell short in the other. The groups differ. On validation it found 13 of 23 after the checklist and 15 of 31 after the adaptive program. [All counts](results/audit.json)

The extra question exposed 55 errors after the adaptive program. Only **23 lists became complete**. On the other 32, the new yes still left at least one place undiscovered. Another 57 errors went undetected. In all, 89 of the original 112 lists remained incomplete. To check this in the [records](results/stops.csv), select the adaptive rows and subtract the fourth answer (1 for yes, 0 for no) from the number of missed places.

## What does this add to Housekeep?

### From choosing one place to writing a rule

[Housekeep](https://arxiv.org/abs/2205.10712) already allows multiple correct places. [TidyBot](https://arxiv.org/abs/2305.05658) learns household preferences from examples. [PARSEC and ContextSortLM](https://arxiv.org/abs/2505.11108) explicitly handle multiple valid placements. Our question is narrower: if a program has found a place that works, what evidence would justify treating its list as exhaustive?

A related problem arises in [learning from a single positive label](https://arxiv.org/abs/2106.09708). Missing labels need not be wrong. Here we start with the highest-ranked place, then spend questions to confirm others. We score these confirmations rather than the accuracy of predictions.

### Why the goal changes which questions help

[Ranked retrieval](https://www.cs.cornell.edu/people/tj/publications/radlinski_etal_08a.pdf) and [cascade models](https://proceedings.mlr.press/v37/kveton15.html) describe tasks where one useful result can end the search. [Active search](https://arxiv.org/abs/1206.6406) rewards finding many results. [Other objectives](https://proceedings.mlr.press/v206/nguyen23d.html) give less credit for similar discoveries. In our comparison the adaptive program found more places overall but found at least one on 42 fewer forms. The choice of goal changes even the sign of that comparison.

### What would justify “only”?

[Teaching sets](https://doi.org/10.1006/jcss.1995.1003), [adaptive identification](https://arxiv.org/abs/1010.3091) and [constraint acquisition](https://arxiv.org/abs/2003.06649) study how observations narrow a set of possible rules. Our proof adds the requirement to confirm each tidy place directly. [Oracle-guided synthesis](https://people.eecs.berkeley.edu/~sseshia/pubdir/synth-icse10.pdf) asks questions that separate competing programs. The 109 forms agree on both chairs, so no question about either chair would separate them. Asking about the armchair instead exposed a [confident error](https://arxiv.org/abs/1610.09064) in the program’s prediction for a new form.

[Selective classification](https://jmlr.org/papers/v11/el-yaniv10a.html) explains why we report how often the rule answered as well as how often it was wrong. [Requirements uncertainty](https://www.cs.toronto.edu/~jenhork/Papers/REUncertaintyREJ.pdf) gives a way to preserve unresolved choices. Our [wider review](../literature/README.md) covers the software setting. These are selected connections, not a systematic review.

### The test we still need

A person might change their mind when the cabinet fills up. A live study should ask consenting owners which places they would accept, reject or leave undecided and whether their list is exhaustive. Repeat some judgments, split by owner, and compare the [proposed approaches](../../BENCHMARK.md) with a checklist at matched cost and frequency of declaring a list complete. Include a random fourth question. This archive cannot establish how well any method would work in that study.

## How to check the numbers

The [design record](https://github.com/Flecart/swarmharm-monitor-loop/blob/7b8bd0565951684464b970b663e725d7ef962926/report/checklist/PROTOCOL.md) preceded the primary comparison. The [audit plan](AUDIT-PLAN.md) followed it. Neither was an external preregistration. The examples, grouping checks, first-yes breakdown, training sensitivity and matched comparison were added after seeing results. They use the same test data, not a fresh replication.

### Which records did we use?

The [release](https://github.com/yashkant/housekeep/tree/ff57c791412ef11f1b66cafb242426afaf74f0a3/cos_eor/scripts/orm/amt_data) contains 128 room-location pairs in 17 room types. It provides ten possible entries per object and room. We required consecutive ranks from one on each sign separately and a tidy first choice. For the toy, A and B are slots 4 and 1, counting from zero within that task.

| Split | Objects | Entries | Rank errors | No first choice | Kept |
|---|---|---|---|---|---|
| Training | 110 | 18,700 | 14 | 4,530 | 14,156 |
| Validation | 27 | 4,590 | 2 | 1,238 | 3,350 |
| Test | 132 | 22,440 | 6 | 5,362 | 17,072 |

We retained the 4,671 test forms with a first choice but no alternatives. The paper reports 268 categories; the archive has 269 names. The [authors’ evaluator](https://github.com/yashkant/housekeep/blob/ff57c791412ef11f1b66cafb242426afaf74f0a3/cos_eor/scripts/orm/evaluate_scores.py) omits guitar. Removing its 120 forms changes the main gain to 82 in 16,952. Requiring only a unique positive rank one and refitting gives 81 in 17,077.

### Reproduce from the repository root

```sh
python3 report/checklist/study.py --check
python3 report/checklist/audit.py --check
python3 report/checklist/trace.py --check
python3 report/checklist/refit.py --check
python3 -m unittest discover -s report/checklist -v
uv run report/checklist/build.py
```

[Study code](study.py) uses Python 3.12.3, seed 2027, and ordered resamples 250 and 9,750 for the interval. Each resample divides the paired total difference by the number of forms drawn. The [data loader](archive.py) verifies the four source files. The [tests](test_study.py) include exhaustive checks for small examples and replay the recorded pairs and declarations. The proofs are mathematical arguments, not Lean results. See the [artifact guide](ARTIFACT.md) for definitions and offline use.
