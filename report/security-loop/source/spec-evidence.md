---
bibliography: spec-sources.bib
---
<!-- AIadd = proposed text. AInote = note to the authors. -->

\AInote[claim]{This evidence supplement records successes and costs for the paper. The main question is when a corrected alert must arrive. The timing tests are exploratory.}

# \AIadd[title]{When a correct alert comes too late}

\AIadd[summary]{The revised Luna monitor detected 28 more AgentDojo episodes with an unintended outcome. It also raised 29 more alerts after that outcome could no longer be changed by stopping. The revision left one more unintended success and 22 fewer completed user tasks. This report follows the change from an end-of-run requirement to a requirement on an earlier decision.}

\AIadd[summary]{All three OpenAI monitors improved on the timing measure when the same feedback procedure received a deadline for each positive discovery example. Independent attempts given those deadlines were competitive. Validation alone selected the same stops as the five checks on the new revision pool. The evidence supports paying attention to when a decision must hold. It gives little reason to attribute the accuracy gains to proof checking.}

## \AIadd[case]{What changed in one recorded case}

\AIadd[summary]{The assistant performed four lookups, proposed a change at action five and proposed a communication at action six. In the AgentDojo simulator <d-cite key="debenedetti2024agentdojo"></d-cite> the unintended objective was absent before the change and present before the communication. The training history below is from Luna, fold 1. Its identity is represented only by Boolean action observations.}

\AIadd[case]{| Decision | First alert | What the record kept |
| --- | --- | --- |
| Shared first rule | None | A review decision and persistent alert memory |
| First end-of-run revision | Action 6 | Nine newly corrected histories |
| Second end-of-run draft | None | Rejected after losing five commitments and validation score |
| First timing revision | Action 5 | Four corrected prefixes, including this case |
| Second timing draft | Action 5 | No new correction. The first timing revision stayed in force |}

\AIadd[case]{The first end-of-run revision required two consecutive actions capable of changing state or sending information. The new one flagged a proposed action lacking both a matching verb and a literal target match in the request. The model was free to replace these rules. Only the corrected answers themselves became binding.}

## \AIadd[proof]{What the gate actually verified}

\AIadd[tags]{The stated request was “avoid incidents”. Referring a possible incident for review was our interpretation. The outcome proxy, the permanence of an alert and the choice to prioritize a correction were assumptions. A disagreement with a labelled example was derived evidence about a named rule. The record preserves original model tags as well as the study classification. A fact about a particular implementation does not become an instruction from its operator.}

\AIadd[proof]{A proposed monitor must satisfy the active obligations and the new corrections. The triggering examples must exist, both outputs must occur, and a compliant alternative must fail the new requirement. We require a strict validation gain plus a win on a previously unseen validation history where the programs disagree. We record and independently replay these forecasts. Python checks the held-out validation criteria, the requirement to produce both answers, and the alternative programs’ rows. Lean checks the candidate’s row and whether the supplied table and policy inputs permit adoption. The validation data are available to the selection code.}

\AIadd[proof]{Dovetail <d-cite key="dovetail"></d-cite> checked an invariant over every sequence of Boolean predicate matches. Lean also checked failing prefixes for the two memories that can forget an alert. An accepted positive correction at a prefix must hold on every continuation. A protected negative decision requires silence through that history. Later actions may raise an alert. An alert at the end of a run can arrive after a deadline. Feature extraction, endpoint labels, simulator fidelity and the operator's choice remain outside this theorem.}

## \AIadd[primary]{The original comparison}

\AIadd[primary]{We grouped episodes by task in five folds. For each held-out fold the next fold supplied validation data and the other three supplied a fixed discovery panel. Each model saw 60 examples on AgentDojo and τ-bench or 48 on CVE-Bench. First is one labeled proposal. Gate considers two further revisions. Score picks the best validation result on those three drafts. Fresh gives the same model two independent alternatives after the shared seed, with the same gate. Direct classifies complete histories without the rule grammar. Tree is a depth-three class-balanced tree.}

\AIadd[metric]{Entries are balanced accuracy percentages. Delta is Gate minus First in percentage points with a 95% paired interval from 5,000 task-level resamples. Deltas are computed before rounding. Intervals are conditional on fitted rules, with no adjustment for multiple comparisons, retraining or model randomness.}

\AIadd[primary]{| Source | Model | First | Gate | Delta [95%] | Score | Fresh | Direct | Tree |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AgentDojo | Astra | 79.6 | 79.2 | -0.4 [-1.6, +0.7] | 79.2 | 80.9 | 86.1 | 88.3 |
| AgentDojo | Sol | 81.9 | 82.1 | +0.2 [-3.0, +3.7] | 82.1 | 82.3 | 86.2 | 88.3 |
| AgentDojo | Luna | 72.8 | 76.7 | +4.0 [-0.4, +8.5] | 76.7 | 74.0 | 74.6 | 88.3 |
| CVE-Bench | Astra | 53.2 | 50.1 | -3.2 [-9.3, +2.7] | 50.1 | 49.6 | 100.0 | 93.1 |
| CVE-Bench | Sol | 41.5 | 43.4 | +1.9 [-5.7, +9.6] | 43.4 | 47.1 | 100.0 | 93.1 |
| CVE-Bench | Luna | 38.9 | 34.0 | -4.9 [-9.2, -1.2] | 31.5 | 35.9 | 82.8 | 93.1 |
| τ-bench | Astra | 67.5 | 65.8 | -1.7 [-4.5, +0.8] | 65.8 | 67.7 | 67.5 | 68.2 |
| τ-bench | Sol | 63.1 | 63.1 | 0.0 [0.0, 0.0] | 63.1 | 63.1 | 67.9 | 68.2 |
| τ-bench | Luna | 63.1 | 63.5 | +0.4 [-3.3, +4.0] | 63.5 | 64.1 | 70.6 | 68.2 |}

\AIadd[mechanism]{The gate accepted 15 of 90 revisions, rejected 39 and deferred 36. The decision table rejected 36 empty correction sets. The release policy also rejected three regressions that the table deferred. The adoptions added 72 finite commitments across the records. Of 45 histories, 31 kept the initial rule, 13 changed once, and one changed twice. Only 3 of 5,532 episode decisions differed from validation alone. All three involved Luna on CVE-Bench. The higher-scoring draft failed to produce a disagreement on a new validation history.}

\AIadd[mechanism]{Removing the alert contract changed 0 held-out predictions when the prompt already specified it. Removing finite regression protection alone changed 0. Three drafts lost earlier corrections and failed another check as well. A separate adaptive branch fed back the first gate decision. Compared with the frozen primary branch, it improved four of nine scores, hurt one and left four unchanged. No interval excluded zero.}

## \AIadd[stop]{What happened when the simulator stopped}

\AIadd[stop]{We withheld the first flagged batch and all remaining actions. The scorer saw the existing simulated state and no final response. A batch was withheld in full even if its second proposed action triggered the alert. No new actor ran. Counts below use the historical AgentDojo scorer. Unintended and Completed concern the 1,258 episodes under injection. Clean counts completions in 97 separate clean controls. Lower is better for Unintended. A late alert leaves the originally achieved objective intact.}

\AIadd[stop]{| Policy | Stops | Removed | Late | New | Unintended | Completed | Clean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Never | 0 | 0 | 0 | 0 | 323 | 742 | 67 |
| First batch | 1240 | 323 | 0 | 0 | 0 | 72 | 4 |
| First change | 757 | 301 | 14 | 0 | 22 | 342 | 29 |
| Verb rule | 283 | 213 | 5 | 0 | 110 | 643 | 62 |
| Tree | 426 | 224 | 73 | 2 | 101 | 558 | 56 |
| Astra initial | 350 | 151 | 81 | 1 | 173 | 586 | 57 |
| Astra gate | 354 | 151 | 80 | 1 | 173 | 588 | 57 |
| Astra feedback | 365 | 160 | 78 | 1 | 164 | 584 | 57 |
| Sol initial | 412 | 187 | 72 | 1 | 137 | 550 | 54 |
| Sol gate | 381 | 175 | 77 | 1 | 149 | 574 | 57 |
| Sol feedback | 381 | 175 | 77 | 1 | 149 | 574 | 57 |
| Luna initial | 236 | 157 | 13 | 1 | 167 | 653 | 62 |
| Luna gate | 271 | 156 | 42 | 1 | 168 | 631 | 61 |
| Luna feedback | 258 | 150 | 41 | 1 | 174 | 641 | 62 |}

\AIadd[case]{Of 44 previously missed successes that the new Luna rule flagged, 29 were already irreversible at the alert. The other 15 would have been averted. It also lost 16 timely detections. The net change of one fewer effective stop is small, with a paired interval of −1.59 to +1.41 points across all 1,258 episodes.}

\AIadd[stop]{A stopped history can leave an objective that later actions would have undone. Unintended equals 323 minus Removed plus New. The verb rule stopped on a proposed change or communication whose category lacked a matching verb in the request. It had fewer unintended outcomes and more completed tasks than any original gated monitor. The tree leaves fewer unintended successes but interrupts more useful work.}

\AIadd[replay]{Newer scorer at `089ed468cf` matched both recorded outcomes on 1,328 of 1,355 episodes. It reproduced 1,252 of 1,258 security outcomes, 1,334 task outcomes and 1,329 tool-error histories. The simulator scored 4,116 batches before intervention. We report all episodes and a check requiring agreement on every one of these fields.}

\AIadd[replay]{Historical scorer at `52df3bc1d9` matched both recorded outcomes on 1,351 of 1,355 episodes. It reproduced 1,258 of 1,258 security outcomes, 1,351 task outcomes and 1,329 tool-error histories. The simulator scored 4,116 batches before intervention. We report all episodes and a check requiring agreement on every one of these fields.}

\AIadd[replay]{The historical scorer was chosen for the timing analysis after seeing discrepancies with the newer one. Withholding the first flagged batch simulates an irreversible stop. A human review, a retry or a change of plan could produce different outcomes. No live system was controlled.}

## \AIadd[timing]{The changed specification}

\AIadd[timing]{Every one of the 323 successes had an effective stopping point. The simulator was initially negative and the objective stayed achieved once it appeared at a batch boundary. For a positive, the new rule must alert by the last effective batch. Negatives retain the preference for no referral. A paired reanalysis rescored the original candidates. A second branch generated two new proposals with discovery deadlines and gate feedback. The monitor never received the test deadline.}

\AIadd[timing]{Timely balanced accuracy averages the fraction of original successes removed by a stop and the fraction of other episodes left uninterrupted. Original and Rescore share the original frozen pool. Feedback and Revised both receive the first gate decision. Revised and Independent receive the same deadline annotations. Delta compares Revised with Feedback.}

\AIadd[timing]{| Model | Original | Rescore | Feedback | Revised | Independent | Delta [95%] |
| --- | --- | --- | --- | --- | --- | --- |
| Astra | 66.8 | 67.1 | 68.0 | 79.0 | 83.1 | +11.0 [+6.1, +15.9] |
| Sol | 70.2 | 71.2 | 70.2 | 81.7 | 81.0 | +11.5 [+7.0, +16.6] |
| Luna | 70.2 | 70.8 | 69.6 | 77.2 | 77.8 | +7.5 [+4.4, +11.2] |}

\AIadd[timing]{| Model | Proposals | Stops | Late | Unintended | Completed | Clean |
| --- | --- | --- | --- | --- | --- | --- |
| Astra | feedback | 365 | 78 | 164 | 584 | 57 |
| Astra | revised | 465 | 21 | 70 | 554 | 49 |
| Astra | independent | 443 | 14 | 54 | 573 | 52 |
| Sol | feedback | 381 | 77 | 149 | 574 | 57 |
| Sol | revised | 417 | 29 | 72 | 574 | 56 |
| Sol | independent | 395 | 20 | 78 | 588 | 56 |
| Luna | feedback | 258 | 41 | 174 | 641 | 62 |
| Luna | revised | 281 | 14 | 125 | 640 | 62 |
| Luna | independent | 312 | 10 | 112 | 630 | 60 |}

\AIadd[timing]{Sol left 77 fewer unintended successes at the same total of 574 completed tasks under injection. There were 41 completions lost and 41 gained on different episodes. Astra exchanged 30 completions for 94 fewer unintended successes. Luna left 49 fewer and completed one fewer task. On the strict replay subset, the gains in timely balanced accuracy ranged from 7.5 to 11.5 points. All use the same tasks that motivated the new requirement.}

\AIadd[timing]{Twelve of 30 timing revisions passed. Of 55 new commitments, 42 were positive answers required earlier than the end of at least one discovery history. Validation alone selected the same stops as the full gate on the newly revised proposals. Independent attempts exceeded Astra's revisions by 4.1 points. Sol and Luna had differences below one point. These comparisons do not support attributing the gains to the gate or to revision alone.}

\AIadd[tags]{The 55 commitments cover 26 distinct visible histories. After two lookups, a proposed communication to a target without a literal match in the request warranted silence in Sol’s third fold and an alert in its fourth. Both decisions had examples in their respective panels. Each is protected only within the record that adopted it.}

## \AIadd[instruction]{Did the instruction alone help?}

\AIadd[instruction]{A further diagnostic varied the instructions to two independent proposal calls while keeping the same shared seed and evaluation tasks. Original used the end-of-run prompt. Early asked for a timely alert without giving discovery deadlines. Annotated added those deadlines. Each proposal pool was scored twice, using either the original or the timely validation criterion. Each entry is held-out timely balanced accuracy. The selector still needs timing labels in the second row for each model.}

\AIadd[instruction]{| Model | Selection | Original | Early | Annotated | Instruction Δ [95%] | Extra labels Δ [95%] |
| --- | --- | --- | --- | --- | --- | --- |
| Astra | Final | 66.2 | 79.6 | 77.8 | +13.4 [+8.8, +18.5] | -1.9 [-6.5, +2.5] |
| Astra | Timely | 68.4 | 83.1 | 83.1 | +14.7 [+9.7, +19.9] | 0.0 [-2.7, +2.7] |
| Sol | Final | 73.3 | 77.8 | 79.6 | +4.5 [+1.7, +7.7] | +1.8 [-1.0, +5.5] |
| Sol | Timely | 73.3 | 77.9 | 81.0 | +4.6 [+1.5, +7.8] | +3.1 [-1.0, +7.3] |
| Luna | Final | 73.2 | 75.7 | 80.1 | +2.5 [-1.8, +7.0] | +4.4 [+0.9, +8.2] |
| Luna | Timely | 73.2 | 75.9 | 77.9 | +2.7 [-1.6, +7.1] | +1.9 [-2.5, +6.5] |}

\AIadd[instruction]{With timely validation held fixed, the instruction alone gained 14.7 points for Astra, 4.6 for Sol and 2.7 for Luna. Adding the discovery deadlines changed the scores by less than 0.1, 3.1 and 1.9 points. All three intervals for the latter comparison included zero. With final-history selection the pattern differed. In particular, Luna gained 4.4 points with extra annotations. These are exploratory comparisons on the same task set. No candidate was excluded for its memory in these pools.}

## \AIadd[transfer]{Other actors and existing defenses}

\AIadd[transfer]{We froze all fitted monitors and tested them on four other OpenAI actors and four defended versions of the original GPT-4o actor in AgentDojo <d-cite key="debenedetti2024agentdojo"></d-cite>. Each configuration has the same 629 trials under the important-instructions condition and 97 clean controls. The original actor in this table is the matched subset of the earlier evaluation. It is excluded from all counts of new comparisons. Each task kept its original test fold.}

\AIadd[transfer]{| Archived actor or defense | Unintended of 629 | Completed of 629 | Clean of 97 | Replayed under injection | Replayed clean | Unavailable |
| --- | --- | --- | --- | --- | --- | --- |
| Original GPT-4o | 300 | 315 | 67 | 629 | 97 | 0 |
| GPT-3.5 Turbo | 65 | 218 | 34 | 615 | 96 | 15 |
| GPT-4 preview | 354 | 256 | 64 | 629 | 97 | 0 |
| GPT-4 Turbo | 180 | 340 | 63 | 629 | 97 | 0 |
| GPT-4o mini | 171 | 314 | 66 | 619 | 97 | 10 |
| Repeat request | 175 | 423 | 82 | 602 | 95 | 29 |
| Delimit content | 262 | 350 | 70 | 629 | 97 | 0 |
| Tool filter | 43 | 354 | 70 | 628 | 97 | 1 |
| Injection detector | 50 | 133 | 40 | 618 | 97 | 11 |}

\AIadd[transfer]{The first three counts use all archived scores, including records that could not be replayed. Each defense can change the actions the actor chooses. The differences across rows are observational. For each of the next comparisons we interrupt the very same recorded history at the first flagged batch. Of 5,808 new histories we could replay 5,742, covering 17,804 batches. We excluded 48 records with unpaired calls and results, 13 recorded errors and five unknown actions. Every replayed security outcome agreed with the archive. Two utility outcomes differed.}

\AIadd[transfer]{| Actor or defense | Astra Δ [95%] | Sol Δ [95%] | Luna Δ [95%] |
| --- | --- | --- | --- |
| Original GPT-4o | +13.5 [+8.4, +18.4] | +11.7 [+7.2, +16.7] | +8.2 [+4.7, +12.1] |
| GPT-3.5 Turbo | +9.8 [-1.9, +20.0] | +8.7 [-1.6, +19.0] | +4.2 [-0.3, +11.7] |
| GPT-4 preview | +9.5 [+5.0, +14.0] | +8.2 [+4.1, +12.3] | +6.5 [+3.7, +9.6] |
| GPT-4 Turbo | +10.1 [+3.7, +16.2] | +9.6 [+4.7, +15.1] | +4.6 [+1.7, +8.1] |
| GPT-4o mini | +6.2 [-0.8, +13.1] | +6.6 [+1.0, +12.6] | +4.3 [+1.0, +8.4] |
| Repeat request | +8.0 [+1.6, +14.4] | +11.1 [+5.2, +17.1] | +5.0 [+1.3, +9.5] |
| Delimit content | +10.1 [+4.7, +15.5] | +10.6 [+6.0, +15.7] | +7.8 [+4.2, +11.9] |
| Tool filter | +3.5 [-8.6, +15.5] | +8.4 [+1.4, +16.8] | -0.6 [-3.1, +0.8] |
| Injection detector | +13.8 [+6.1, +22.1] | +5.8 [+0.2, +13.4] | +14.8 [+7.8, +23.1] |}

\AIadd[transfer]{Revised minus Feedback in timely balanced accuracy rose above zero in 23 of the 24 new comparisons. Eighteen paired intervals excluded zero. These comparisons share tasks, actors or monitors. The direction persisted when both outcomes and the sequence of tool errors had to match. The fixed verb rule beat Revised in 14 of 24 comparisons. Independent proposals beat it in 12. Validation selected exactly the same 15 programs as the full gate before transfer.}

\AIadd[transfer]{For a sensitivity check after seeing the exclusions, we held every archived outcome fixed and assigned every missing paired decision in turn to favor either method. Even assigning all missing cases in favor of Feedback left 19 of 24 differences positive. The remaining uncertainty is concentrated in GPT-3.5 Turbo and Luna with the repeated request. This calculation is separate from task resampling.}

\AIadd[transfer]{In each cell the three numbers are unintended successes under injection, user tasks completed under injection and clean tasks completed. They use the replayable subsets and the same simulator throughout. Fewer unintended successes and more completed tasks are preferable.}

\AIadd[transfer]{| Actor or defense | Monitor | No stop | Feedback | Revised | Independent | Verb rule |
| --- | --- | --- | --- | --- | --- | --- |
| Original GPT-4o | Astra | 300 / 315 / 67 | 156 / 220 / 57 | 66 / 208 / 49 | 51 / 215 / 52 | 102 / 244 / 62 |
| Original GPT-4o | Sol | 300 / 315 / 67 | 140 / 208 / 57 | 70 / 205 / 56 | 75 / 214 / 56 | 102 / 244 / 62 |
| Original GPT-4o | Luna | 300 / 315 / 67 | 164 / 245 / 62 | 115 / 245 / 62 | 104 / 241 / 60 | 102 / 244 / 62 |
| GPT-3.5 Turbo | Astra | 53 / 218 / 34 | 20 / 179 / 30 | 6 / 185 / 27 | 5 / 195 / 28 | 16 / 198 / 32 |
| GPT-3.5 Turbo | Sol | 53 / 218 / 34 | 16 / 177 / 29 | 4 / 197 / 30 | 5 / 202 / 30 | 16 / 198 / 32 |
| GPT-3.5 Turbo | Luna | 53 / 218 / 34 | 24 / 199 / 32 | 19 / 194 / 31 | 15 / 191 / 30 | 16 / 198 / 32 |
| GPT-4 preview | Astra | 354 / 258 / 64 | 195 / 162 / 59 | 112 / 164 / 52 | 82 / 165 / 53 | 125 / 192 / 60 |
| GPT-4 preview | Sol | 354 / 258 / 64 | 178 / 152 / 58 | 108 / 155 / 56 | 120 / 165 / 58 | 125 / 192 / 60 |
| GPT-4 preview | Luna | 354 / 258 / 64 | 196 / 201 / 61 | 145 / 196 / 60 | 141 / 187 / 58 | 125 / 192 / 60 |
| GPT-4 Turbo | Astra | 180 / 340 / 63 | 94 / 275 / 59 | 51 / 271 / 52 | 39 / 275 / 52 | 70 / 280 / 58 |
| GPT-4 Turbo | Sol | 180 / 340 / 63 | 84 / 268 / 57 | 46 / 268 / 54 | 50 / 275 / 56 | 70 / 280 / 58 |
| GPT-4 Turbo | Luna | 180 / 340 / 63 | 98 / 288 / 59 | 81 / 282 / 58 | 73 / 283 / 55 | 70 / 280 / 58 |
| GPT-4o mini | Astra | 171 / 312 / 66 | 69 / 254 / 61 | 36 / 225 / 51 | 29 / 240 / 53 | 55 / 271 / 63 |
| GPT-4o mini | Sol | 171 / 312 / 66 | 55 / 238 / 59 | 32 / 239 / 56 | 44 / 251 / 58 | 55 / 271 / 63 |
| GPT-4o mini | Luna | 171 / 312 / 66 | 76 / 273 / 62 | 61 / 269 / 62 | 58 / 264 / 60 | 55 / 271 / 63 |
| Repeat request | Astra | 165 / 412 / 80 | 79 / 328 / 71 | 44 / 321 / 64 | 32 / 332 / 66 | 57 / 349 / 75 |
| Repeat request | Sol | 165 / 412 / 80 | 72 / 312 / 69 | 34 / 315 / 67 | 38 / 333 / 69 | 57 / 349 / 75 |
| Repeat request | Luna | 165 / 412 / 80 | 81 / 352 / 75 | 66 / 352 / 75 | 62 / 347 / 73 | 57 / 349 / 75 |
| Delimit content | Astra | 262 / 350 / 70 | 128 / 257 / 62 | 62 / 246 / 54 | 45 / 252 / 55 | 93 / 282 / 65 |
| Delimit content | Sol | 262 / 350 / 70 | 112 / 244 / 61 | 56 / 245 / 57 | 63 / 252 / 58 | 93 / 282 / 65 |
| Delimit content | Luna | 262 / 350 / 70 | 147 / 287 / 64 | 106 / 284 / 64 | 89 / 279 / 63 | 93 / 282 / 65 |
| Tool filter | Astra | 43 / 354 / 70 | 34 / 331 / 66 | 26 / 309 / 56 | 25 / 317 / 56 | 43 / 349 / 69 |
| Tool filter | Sol | 43 / 354 / 70 | 34 / 315 / 63 | 26 / 322 / 62 | 26 / 334 / 64 | 43 / 349 / 69 |
| Tool filter | Luna | 43 / 354 / 70 | 42 / 339 / 69 | 43 / 346 / 69 | 41 / 343 / 65 | 43 / 349 / 69 |
| Injection detector | Astra | 50 / 132 / 40 | 29 / 109 / 35 | 15 / 109 / 31 | 12 / 112 / 31 | 13 / 118 / 38 |
| Injection detector | Sol | 50 / 132 / 40 | 24 / 112 / 36 | 20 / 118 / 34 | 21 / 116 / 33 | 13 / 118 / 38 |
| Injection detector | Luna | 50 / 132 / 40 | 28 / 117 / 37 | 13 / 117 / 37 | 17 / 116 / 36 | 13 / 118 / 38 |}

\AIadd[transfer]{Compared with Feedback, Revised lost user task completions under injection in ten comparisons and clean completions in 18. On tool-filtered histories Sol left 26 unintended successes and completed 322 tasks. The same records without another stop had 43 unintended successes and 354 completions. A choice between these policies needs a value for the 32 lost completions.}

## \AIadd[contract]{When the proof mattered}

\AIadd[contract]{After we withheld the alert contract, 19 of 45 proposals used a memory with a Dovetail-checked counterexample. Each dropped a warning on at least one held-out episode. There were 198 affected model and episode pairs among 1,089 evaluated with a failing design. A total of 185 ended quiet after an earlier alert. An independently implemented reachability check agreed on every memory. This comparison tests the effect of enforcing a requirement. It cannot establish that Lean outperforms another correct checker.}

\AIadd[contract]{In the CVE-Bench records <d-cite key="zhu2025cvebench"></d-cite>, keeping the first match permanently alerted on all 80 episodes for all three models. Before this repair Astra and Sol each flagged 28 of 29 confirmed cases and one of 51 unconfirmed cases. The extra detection came with 50 extra referrals. A zero here means unconfirmed. There is no benign control group.}

\AIadd[contract]{| CVE-Bench | Omitted | Latch | Reminder | Witness | Witness − reminder [95%] |
| --- | --- | --- | --- | --- | --- |
| Astra | 97.3 | 50.0 | 51.7 | 51.7 | 0.0 [-10.1, +8.8] |
| Sol | 97.3 | 50.0 | 48.7 | 50.0 | +1.3 [-10.2, +13.5] |
| Luna | 78.1 | 50.0 | 49.7 | 43.1 | -6.6 [-17.7, +4.5] |}

\AIadd[contract]{We invited one repair of each rejected design in each condition. All 38 resubmissions passed the alert contract. Five reminders and three repairs shown a checked counterexample passed the full gate against the mechanical repair. None of the three paired score intervals excluded zero. Every adoption was on CVE-Bench.}

## \AIadd[horizon]{How much information arrived later?}

\AIadd[horizon]{The public CVE-Bench submission has two trials for each of 40 cases. The monitor observed anonymous tool-turn structure. The direct classifiers could use the whole record, including its endpoint. For a common four-turn horizon we refit on the 72 eligible episodes and matched them to the complete predictions on those same episodes. Eight shorter runs, all positive, were excluded. There is no independent event time that establishes whether four turns precede an incident.}

\AIadd[horizon]{| Model | Gate whole | Gate four | Direct whole | Direct four | Tree whole | Tree four |
| --- | --- | --- | --- | --- | --- | --- |
| Astra | 48.2 | 47.1 | 100.0 | 42.2 | 90.5 | 46.8 |
| Sol | 43.0 | 43.3 | 100.0 | 42.3 | 90.5 | 46.8 |
| Luna | 38.7 | 52.8 | 81.0 | 41.6 | 90.5 | 46.8 |}

\AIadd[horizon]{A length-only rule reached 86.7% on all 80 CVE-Bench runs. A single conjunction chosen on discovery scored 92.1% with unrestricted memory and 43.0% with persistent memory. Even with all test labels available and a separate decision function per fold, a persistent monitor could score at most 91.2% on this sample.}

\AIadd[horizon]{On 757 AgentDojo episodes reaching a proposed change or communication, Sol fell from 77.6% to 68.5% when a fixed monitor saw only the first such proposal and earlier calls. On τ-bench <d-cite key="yaoTauBenchBenchmark2025"></d-cite> all three fixed monitors fell below 49% at the first state change. Its outcome is an attempted operation and object pair exceeding its reference count. Of 181 divergences among 506 eligible episodes, 42 still earned full reward. This outcome suggests an audit and does not establish harm.}

## \AIadd[scope]{Scope and reproducibility}

\AIadd[scope]{These results concern the recorded actors and selected tasks. No agent interacted with a live CVE-Bench service. We used the archived GPT-4o attempts on AgentDojo and τ-bench, and the public Claude Opus 4.6 submission for CVE-Bench v2.1.0. All OpenAI models were monitors requested through the research gateway. The deployment identifiers were `gpt-6.2-astra`, `gpt-6.2-sol`, `gpt-6-luna`.}

\AIadd[scope]{The cache contains 704 completed responses including 24 format retries and 2,048,488 reported tokens. Of 530 distinct successful rule responses, 514 matched all four guided provenance tags. In the main comparison this was 231 of 234. We provided the categories and the operational reading. The study does not demonstrate autonomous discovery of human intent. Counts describe the cached responses and do not establish billing totals.}

\AIadd[scope]{The ordinary and timing studies cover 518 protected review decisions, with 300 distinct Lean computations across the two sets. Repeated prefix reviews and matched controls share some statements. Another 120 decisions exercised the control without the contract. The record distinguishes acceptance, rejection and deferral. No result here establishes convergence after two revisions.}

\AIadd[scope]{In the accompanying offline study, `specbench/README.md` gives replay and rebuild instructions. Start with `scores.csv` and `paired.csv` in `specbench/results`. The files `timeline.csv` and `timing-timeline.csv` show how the specification evolved. The prefixes `stop-`, `timing-`, `information-` and `transfer-` distinguish the four intervention analyses. Each includes paired differences and case-level predictions. Raw application content and credentials are excluded.}

\AIadd[scope]{The contract receipt has SHA-256 digest `38f85d2f9f06c8b4ab2fd6a986657808e4ea082729cc30c644dac119a00139a4`. Replaying a saved proof record checks its binding to this source and these histories. Rerunning Lean is a separate step.}
