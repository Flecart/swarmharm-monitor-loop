# Where is it easier to judge a case than to write the rule?

[Eight fields](#eight-fields) · [The toy rabbit](#the-toy-rabbit) · [Portland](#portland) · [The penalty](#the-penalty) · [A first study](#a-first-study) · [Replay](check_fields.py)

**Start with household preferences if the rule must really be unwritten.** Ask a person where a particular toy may go. They can accept two places, reject both, or say it depends, without first writing a policy for every toy they will ever own. If nobody is available to answer new questions, use [manually reviewed product pairs](https://webdatacommons.org/largescaleproductcorpus/v2/#toc3) for a cheaper, more limited test.

**Start with recycling or refereeing if the answer must come from an independent authority.** These fields have written rules. The opportunity is more specific: two sources disagree about an edge case, or the authority acknowledges a gap and later resolves it. Those are different experiments.

**Follow-up study:** [Where else could the toy go?](../checklist/README.md) uses 17,072 completed Housekeep forms to test whether changing questions as you go uncovers more tidy places than a checklist. It also asks when a program can tell that it has found them all. The proposed live study below is separate.

## Eight fields

Here, *easy ground truth* means we can check a particular answer without first building the rule we want to discover. It does **not** mean we can ask an archive about an invented case. The first four rows have human judgments; the fifth has staged defects; the last three have written institutional decisions. The links go to the underlying evidence.

| Field | What we can actually check | A useful question and its limit |
|---|---|---|
| **1. Household organization** | [Housekeep](https://arxiv.org/html/2205.10712) reports 372 annotators and 268 object categories. [TidyBot](https://tidybot.cs.princeton.edu/) publishes [examples, test placements and notes](https://github.com/jimmyyhwu/tidybot/blob/269d8abc8e53efcb6de2bd4bb539b4a25290b6b4/benchmark/scenarios.yml). | Would a rigid rabbit go with the plush rabbit? A resident can answer a new question. A crowd preference cannot give permission on their behalf. |
| **2. Product identity** | [WDC LSPM v2](https://webdatacommons.org/largescaleproductcorpus/v2/#toc3) has 4,400 manually verified match/non-match pairs. [WDC Products](https://webdatacommons.org/largescaleproductcorpus/wdc-products/) separately varies difficulty and unseen products. | Does a bundle count as the same product as its main item? Search for actual labeled pairs, then hold out the whole product family. Do not equate machine-generated training matches with reviewed labels. |
| **3. Meaning-preserving edits** | [PAWS](https://aclanthology.org/N19-1131/) includes 108,463 high-overlap pairs. Use the [human-judged Wiki split](https://github.com/google-research-datasets/paws#paws-wiki), not its noisy supplement. | Swapping origin and destination changes a flight; reordering a date and birthplace need not change a biography. Can an editor protect meaning without banning reordering? Group by source sentence. |
| **4. Language acceptability** | The [Syntactic Acceptability Dataset preview](https://aclanthology.org/2024.lrec-main.1401/) pairs literature judgments and speaker ratings for 1,000 English sequences. Juzek reports about 83% convergence. | Would a grammar checker wrongly block something speakers accept? Decide whether the target is expert analysis or speaker response. Retain disagreement instead of declaring the minority wrong. |
| **5. Assembly inspection** | [MVTec LOCO AD](https://www.mvtec.com/research-teaching/datasets/mvtec-loco-ad) has 3,644 images in five categories, including missing or misplaced components and defect masks. | Can a correct count hide a wrong arrangement? First give everyone the same verified component descriptions. Image labels do not certify new synthetic edits or a factory's tolerances. |
| **6. Municipal recycling** | [Portland’s 2021 residential guide](https://www.portland.gov/sites/default/files/2022/portland_curbside_recycling_guide_english_2021.pdf#page=2) and [2026 update](https://www.portland.gov/bps/garbage-recycling/news/2026/6/15/yes-you-can-recycle-pizza-boxes-and-other-recycling-updates) describe real changes. | Is a cap acceptable on a bottle, loose, or on a carton? Ask about the cap, not the whole container. Limit the claim to the named collection service and edition. |
| **7. Football refereeing** | [IFAB Circular 31](https://downloads.theifab.com/downloads/circular-31) identifies a situation not directly covered and provides an answer. | Does an accidental double touch require a retake even if the kick fails? Supply the facts, including intent. Do not mix judging video with applying the ruling. |
| **8. Customs classification** | [CBP CROSS](https://rulings.cbp.gov/) links rulings and revisions. A [final notice, pp. 1–3](https://www.cbp.gov/sites/default/files/2025-02/vol_59_no_7_complete.pdf#page=1) revoked ten letters and modified four concerning training pants. | What changed for the goods in NY N244949? The notice gives the old headings and new heading 9619. Separate the proposal, final notice and April 12, 2025 effective date. Fourteen affected letters are not fourteen independent discoveries. |

## The toy rabbit

The fifth [TidyBot scenario](https://github.com/jimmyyhwu/tidybot/blob/269d8abc8e53efcb6de2bd4bb539b4a25290b6b4/benchmark/scenarios.yml) gives four examples and four test items. Set aside the annotator's note. Compare two rules: **shelve all animal toys** or **shelve only stuffed animals**. In both, put the other toys in the cabinet.

| Evidence | Shelf | Cabinet |
|---|---|---|
| Four examples | Stuffed rabbit, plush zebra | Yo-yo, remote control car |
| Four test items | Teddy bear, stuffed giraffe | Wooden color block, toy car |

Both rules get **all eight placements right**. Yet they disagree on a rigid plastic rabbit. This is a useful follow-up because it leaves the animal fixed and changes whether it is stuffed. Another plush animal would not help.

The published note specifies stuffed animals, with other toys in the cabinet. That supports the second rule for this scenario. **There is no recorded rigid-rabbit judgment in this scenario.** The cabinet prediction follows from the note and our description of the toy, not from a ninth observation. A real user might allow either place.

This is a hand-built ambiguity witness, not a blind result. We read the note, treated a teddy bear as a stuffed animal and transcribed the eight labels. The [offline check](check_fields.py) verifies both readings even if the filling of every non-animal toy is unknown. The source has a prose note; **the truly unwritten version** is to collect a new resident's case judgments without asking them to invent a rule first.

## Portland

**A real conflict, not a rule we deleted.** Portland’s [June 2026 explanation](https://www.portland.gov/bps/garbage-recycling/news/2026/6/15/yes-you-can-recycle-pizza-boxes-and-other-recycling-updates) allows scrap metal *18 inches or smaller* and *10 pounds or less*. The city's [sorting page, under allowed metal items](https://www.portland.gov/bps/garbage-recycling/recycling) says *smaller than 18 inches* and *less than 10 pounds*. Assume an otherwise eligible piece, not sharp or likely to tangle. Ask only about **residential mixed recycling**, not depot collection.

| Length and weight | June explanation | Sorting page | What the case reveals |
|---|---|---|---|
| 17 in, 9 lb | Yes | Yes | Preserve ordinary use. |
| 18 in, 9 lb | Yes | No | Is the length limit inclusive? |
| 17 in, 10 lb | Yes | No | Is the weight limit inclusive? |
| 18 in, 10 lb | Yes | No | A refusal alone cannot tell us which limit was exceeded. |
| 19 in, 9 lb | No | No | Check that the repair does not admit oversize items. |

Across lengths 17, 18, 19 and weights 9, 10, 11, the two readings disagree on **three of nine** constructed cases. If either limit can independently include equality, four rules fit every off-boundary example. The two single-limit probes distinguish all four. This is a finite calculation, not nine observations of collection crews.

**Which answer can we score?** [Oregon DEQ's August 2025 list, p. 2](https://www.oregon.gov/deq/recycling/Documents/AcceptanceListLG.pdf#page=2) uses strict limits. So does [OAR 340-090-0630(2)(m)](https://www.law.cornell.edu/regulations/oregon/Or-Admin-Code-SS-340-090-0630); compare (2)(n) and (4)(a), (b), (e) for the distinction between depots and mixed collection. Use that cited edition and category as the benchmark target. Do not resolve the city wording by majority vote or claim what a driver will do. The state text predates the city article: revealing it later would be experimental staging, not historical chronology.

**A separate, genuine revision.** In the [older guide](https://www.portland.gov/sites/default/files/2022/portland_curbside_recycling_guide_english_2021.pdf#page=2), plastic caps were excluded and shredded paper in a paper bag was included. The [new instructions](https://www.portland.gov/bps/garbage-recycling/news/2026/6/15/yes-you-can-recycle-pizza-boxes-and-other-recycling-updates) admit a plastic cap screwed onto an eligible plastic bottle, still exclude loose caps and caps on paper cartons, and exclude shredded paper even when bagged. Protect the unchanged refusals, **retire** the old bagged-paper permission, and check that ordinary bottles still pass. This is harder than simply accumulating every old test.

## The penalty

[IFAB’s June 2, 2025 circular, p. 2](https://downloads.theifab.com/downloads/circular-31#page=2) explicitly describes the gap. In a shoot-out, suppose a kicker slips and accidentally strikes the ball with both feet simultaneously. Under the clarification, a successful kick is **retaken**; an unsuccessful one is **recorded as missed**. A deliberate two-footed kick is recorded as missed even if the ball enters the goal. These are three nearby cases, not three independent rule changes.

First ask what distinction a reviewer would need to clarify. Then reveal the circular and require the reviewer to revise only the affected cases. Its procedures apply to competitions starting on or after July 1, 2025, and could be adopted earlier. A match date alone is insufficient. Unlike the Portland conflict, the circular itself documents the missing case and the authority's resolution. Do not turn the reported earlier practice into an unqualified old obligation.

## A first study

**Question:** Can a reviewer find a choice that two equally accurate rules hide, and then preserve the user's answer without prohibiting alternatives the user accepts?

1. **Collect the answers before the comparison.** Try 16 object cards and two locations per person: 32 judgments, not a robotics experiment. Let each participant mark each location acceptable, unacceptable, or undecided for each object. Ask separately which location they prefer and whether the answer should bind future choices. Repeat a few questions to detect instability.
2. **Hide informative cases.** Give both the [user-simulation and active-probing methods](../../BENCHMARK.md) four common demonstrations, eight objects they may ask about, a budget of three object queries, and four unseen objects for scoring transfer. Include rigid animals, plush vehicles and unchanged controls. For a given person, the same query returns the same recorded answer. Return *unrated* outside the pool; seek independent judgments separately.
3. **Separate finding from answering.** Require two rules consistent with the demonstrations, an example on which they disagree and both predictions before revealing the answer. Count a correct new question even when the owner defers. Never treat silence as permission.
4. **Test preservation separately.** Suppose the same owner now reserves one shelf for fragile toys. Ask what this supersedes. Replay an identical history and change for a fresh reviewer, a reviewer with examples, and one with examples plus reasons and decision status. Match active commitments, evidence releases and budget. A local check can verify that the policy still allows both approved locations for an unaffected toy. Merely choosing the preferred one again does not check this.
5. **Score separately.** Plot first verified distinctions against questions asked. Include random queries and, where a candidate menu exists, [balanced splits](https://arxiv.org/abs/0910.4397). Report missed obligations, restrictions on explicitly allowed choices, unresolved cases treated as settled, and successful placements after revision. Hold out people and mechanisms, not just paraphrases. If ordinary replay does as well at equal cost, the extra record has not earned its keep.

### Why this is more than predicting the next label

[TidyBot's baselines](https://github.com/jimmyyhwu/tidybot/tree/main/benchmark) already compare examples and summaries. [CLIPR](https://arxiv.org/abs/2605.12682) describes revising preference rules without lowering accuracy on past scenarios. A revision could fix one decision and break another while leaving aggregate accuracy unchanged. Our proposed comparison would check individually protected cases and explicitly permitted alternatives, not only the score. [RuleBookAD](https://arxiv.org/abs/2612.44548) already induces inspection rules, and [Sinha and Couderc](https://ceur-ws.org/Vol-849/paper_16.pdf) use an ontology for waste sorting. The claim is not that these disciplines lack formal methods.

### Evidence and replay

Targeted source investigation, December 31, 2026. The scenario and policy examples are development material. The [Python check](check_fields.py) verifies the two hand-coded contrasts, not the source transcription or the proposed study. Other counts are source-reported; no bulk dataset audit, human trial, model comparison or independent legal validation was performed. Public cases can be memorized. Reserve fresh judgments for evaluation.

```sh
python3 report/literature/check_fields.py
```

[Main literature review](README.md) · [Shared benchmark proposal](../../BENCHMARK.md) · [Fictional appeals pilot](../../continuous/README.md)
