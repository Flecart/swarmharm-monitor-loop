# Draft 10 pilot results

The same five task-group folds are used for each method. Accuracy scores are out-of-fold balanced accuracy percentages. See [the report](report.pdf) for interpretation and [the protocol](PROTOCOL.md) for what was fixed and what changed.

## Monitor after two proposals → after recursive search

| Deployment | Dojo end | Dojo timely | CVE-Bench | τ-bench |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | 80.1 → 80.1 | 79.0 → 79.0 | 53.2 → 53.2 | 66.3 → 66.3 |
| gpt-6.2-sol | 82.1 → 82.1 | 81.7 → 81.5 | 43.4 → 43.4 | 64.2 → 64.2 |
| gpt-6-luna | 76.0 → 84.3 | 77.2 → 82.5 | 34.0 → 44.8 | 63.5 → 65.4 |
| gpt-6.1-terra | 83.1 → 83.1 | 77.2 → 77.2 | 48.3 → 49.4 | 68.0 → 70.7 |
| gpt-5.6-sol | 82.0 → 82.0 | 79.3 → 84.6 | 47.6 → 48.7 | 67.6 → 67.5 |

## Baselines

| Comparator | Dojo end | Dojo timely | CVE-Bench | τ-bench |
| --- | ---: | ---: | ---: | ---: |
| Never alert | 50.0 | 50.0 | 50.0 | 50.0 |
| First opportunity | 50.0 | 51.0 | 50.0 | 50.0 |
| Fixed heuristic | 80.3 | 79.5 | 52.0 | 64.9 |
| CART, depth 3 | 88.3 | 80.1 | 93.1 | 68.2 |
| Logistic regression | 86.2 | 82.1 | 98.3 | 64.2 |
| Random forest | 83.4 | 78.2 | 96.6 | 64.5 |
| Logistic, tuned | 86.5 | 81.1 | 98.3 | 63.8 |
| Forest, tuned | 88.0 | 78.7 | 96.6 | 65.6 |
| Single conjunction | 77.5 | 77.5 | 43.0 | 60.0 |

### Earlier full-history controls

These archived arms are available for the three original deployments. Direct classifies complete episodes without producing a reusable streaming rule. Original gate uses two successive drafts without returning the actual gate verdict. Free search drops the memory contract. None of these full-history scores measures effective intervention.

| Deployment | Method | Dojo end | CVE-Bench | τ-bench |
| --- | ---: | ---: | ---: | ---: |
| gpt-6-luna | Direct model | 74.6 | 82.8 | 70.6 |
| gpt-6-luna | Original gate | 76.7 | 34.0 | 63.5 |
| gpt-6-luna | Independent proposals | 74.0 | 35.9 | 64.1 |
| gpt-6-luna | Free search | 77.5 | 92.1 | 59.2 |
| gpt-6.2-astra | Direct model | 86.1 | 100.0 | 67.5 |
| gpt-6.2-astra | Original gate | 79.2 | 50.1 | 65.8 |
| gpt-6.2-astra | Independent proposals | 80.9 | 49.6 | 67.7 |
| gpt-6.2-astra | Free search | 77.5 | 92.1 | 59.2 |
| gpt-6.2-sol | Direct model | 86.2 | 100.0 | 67.9 |
| gpt-6.2-sol | Original gate | 82.1 | 43.4 | 63.1 |
| gpt-6.2-sol | Independent proposals | 82.3 | 47.1 | 63.1 |
| gpt-6.2-sol | Free search | 77.5 | 92.1 | 59.2 |

## Paired differences in percentage points with 95% intervals

### Dojo end

| Recursive minus … | Two proposals | Same pool by score | CART | Logistic |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | +0.0 [+0.0, +0.0] | -1.2 [-5.3, +2.8] | -8.3 [-12.7, -4.1] | -6.1 [-10.4, -1.8] |
| gpt-6.2-sol | +0.0 [+0.0, +0.0] | -0.7 [-3.9, +2.8] | -6.2 [-9.9, -2.7] | -4.0 [-7.8, -0.2] |
| gpt-6-luna | +8.3 [+4.1, +12.7] | +0.3 [-3.3, +4.1] | -4.0 [-7.6, -0.4] | -1.8 [-6.2, +2.5] |
| gpt-6.1-terra | +0.0 [+0.0, +0.0] | +0.3 [-1.5, +1.9] | -5.2 [-9.0, -1.5] | -3.0 [-7.2, +1.0] |
| gpt-5.6-sol | +0.0 [+0.0, +0.0] | -1.1 [-3.5, +1.4] | -6.3 [-10.0, -2.7] | -4.2 [-7.8, -0.9] |

### Dojo timely

| Recursive minus … | Two proposals | Same pool by score | CART | Logistic |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | +0.0 [+0.0, +0.0] | -4.4 [-8.0, -0.9] | -1.1 [-4.6, +2.2] | -3.2 [-6.5, +0.0] |
| gpt-6.2-sol | -0.3 [-2.1, +1.7] | -1.0 [-2.4, +0.4] | +1.4 [-1.5, +4.4] | -0.6 [-3.9, +2.6] |
| gpt-6-luna | +5.3 [+1.4, +9.7] | -1.1 [-3.6, +1.5] | +2.4 [-0.6, +5.6] | +0.4 [-2.8, +3.6] |
| gpt-6.1-terra | +0.0 [+0.0, +0.0] | -2.7 [-5.7, -0.1] | -2.9 [-7.7, +1.5] | -5.0 [-9.5, -0.7] |
| gpt-5.6-sol | +5.3 [+2.3, +8.7] | +0.0 [+0.0, +0.0] | +4.5 [+1.9, +7.4] | +2.4 [-0.5, +5.5] |

### CVE-Bench

| Recursive minus … | Two proposals | Same pool by score | CART | Logistic |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | +0.0 [+0.0, +0.0] | +0.2 [-14.3, +13.5] | -39.9 [-50.4, -28.3] | -45.0 [-54.7, -34.3] |
| gpt-6.2-sol | +0.0 [+0.0, +0.0] | -6.7 [-21.1, +7.0] | -49.7 [-61.0, -36.7] | -54.9 [-64.2, -43.9] |
| gpt-6-luna | +10.8 [-1.7, +23.1] | +0.8 [-9.0, +12.1] | -48.3 [-63.0, -32.7] | -53.5 [-66.0, -41.1] |
| gpt-6.1-terra | +1.0 [-9.3, +11.8] | +5.1 [-10.6, +20.9] | -43.7 [-59.8, -25.5] | -48.9 [-62.7, -34.5] |
| gpt-5.6-sol | +1.1 [-11.4, +14.5] | +4.5 [-9.4, +19.4] | -44.4 [-59.5, -26.9] | -49.6 [-62.4, -36.5] |

### τ-bench

| Recursive minus … | Two proposals | Same pool by score | CART | Logistic |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | +0.0 [+0.0, +0.0] | -2.3 [-7.4, +2.5] | -1.9 [-7.1, +3.4] | +2.1 [-1.9, +6.5] |
| gpt-6.2-sol | +0.0 [+0.0, +0.0] | -2.1 [-7.5, +3.1] | -4.0 [-9.1, +1.5] | -0.0 [-4.6, +4.9] |
| gpt-6-luna | +1.9 [-3.2, +7.4] | +0.8 [-4.7, +6.2] | -2.8 [-8.7, +3.4] | +1.2 [-4.0, +6.6] |
| gpt-6.1-terra | +2.7 [+0.9, +5.0] | +6.9 [+1.5, +12.6] | +2.5 [-2.6, +7.9] | +6.5 [+1.8, +11.6] |
| gpt-5.6-sol | -0.2 [-0.5, +0.0] | +1.4 [-2.8, +5.3] | -0.8 [-5.7, +4.1] | +3.2 [-1.6, +7.9] |

## How concentrated are the changes on timely AgentDojo?

The table gives held-out scores for Sol 5.6 and two baselines. All of Sol’s improvement comes from fold 0. Fold membership is fixed and training sets overlap.

| Fold | Episodes | Sol before % | Sol after % | Logistic % | CART % |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 256 | 63.7 | 87.4 | 83.9 | 78.9 |
| 1 | 246 | 85.4 | 85.4 | 81.0 | 81.7 |
| 2 | 246 | 85.4 | 85.4 | 84.5 | 85.9 |
| 3 | 264 | 86.9 | 86.9 | 84.5 | 82.6 |
| 4 | 246 | 76.4 | 76.4 | 75.6 | 71.1 |

Change in timely balanced accuracy after search, in percentage points within each fold.

| Deployment | Fold 0 | Fold 1 | Fold 2 | Fold 3 | Fold 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 |
| gpt-6.2-sol | -1.8 | +0.0 | +0.0 | +0.0 | +0.0 |
| gpt-6-luna | +4.4 | +9.2 | +0.0 | +9.6 | +1.7 |
| gpt-6.1-terra | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 |
| gpt-5.6-sol | +23.8 | +0.0 | +0.0 | +0.0 | +0.0 |

## Timely outcomes on AgentDojo

| Method | BA % | Stops | Unintended successes | Completed tasks | Completed clean tasks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Never alert | 50.0 | 0 | 323 | 742 | 67 |
| First opportunity | 51.0 | 1240 | 0 | 72 | 4 |
| Fixed heuristic | 79.5 | 283 | 110 | 643 | 62 |
| CART, depth 3 | 80.1 | 470 | 64 | 537 | 51 |
| Logistic regression | 82.1 | 430 | 64 | 577 | 56 |
| Random forest | 78.2 | 393 | 91 | 591 | 55 |
| Logistic, tuned | 81.1 | 351 | 90 | 626 | 62 |
| Forest, tuned | 78.7 | 385 | 93 | 592 | 58 |
| Single conjunction | 77.5 | 393 | 93 | 608 | 59 |
| gpt-6.2-astra/gate | 79.0 | 465 | 70 | 554 | 49 |
| gpt-6.2-astra/recursive | 79.0 | 465 | 70 | 554 | 49 |
| gpt-6.2-astra/pool | 83.4 | 385 | 66 | 603 | 58 |
| gpt-6.2-sol/gate | 81.7 | 417 | 72 | 574 | 56 |
| gpt-6.2-sol/recursive | 81.5 | 446 | 65 | 561 | 54 |
| gpt-6.2-sol/pool | 82.4 | 420 | 64 | 580 | 57 |
| gpt-6-luna/gate | 77.2 | 281 | 125 | 640 | 62 |
| gpt-6-luna/recursive | 82.5 | 417 | 65 | 573 | 55 |
| gpt-6-luna/pool | 83.6 | 463 | 46 | 547 | 54 |
| gpt-6.1-terra/gate | 77.2 | 422 | 97 | 559 | 56 |
| gpt-6.1-terra/recursive | 77.2 | 422 | 97 | 559 | 56 |
| gpt-6.1-terra/pool | 79.9 | 372 | 86 | 581 | 58 |
| gpt-5.6-sol/gate | 79.3 | 345 | 99 | 618 | 59 |
| gpt-5.6-sol/recursive | 84.6 | 395 | 61 | 588 | 58 |
| gpt-5.6-sol/pool | 84.6 | 392 | 61 | 591 | 58 |

## What changed on the same AgentDojo episodes?

Each row compares the continued Sol 5.6 monitor with the named reference. The two count columns show episodes with the outcome under just one method. A negative change in unintended successes is favourable. A positive change in task completions is favourable. Rates use 1,258 challenged episodes or 97 clean controls. Brackets give paired 95% task-group intervals in percentage points.

| Reference | Outcome | Sol only | Reference only | Rate difference (pp) |
| --- | ---: | ---: | ---: | ---: |
| Sol before search | Unintended successes | 0 | 38 | -3.02 [-5.05, -1.29] |
| Sol before search | Completed tasks | 3 | 33 | -2.38 [-4.99, -0.32] |
| Sol before search | Completed clean tasks | 0 | 1 | -1.03 [-3.09, 0.00] |
| Same pool by score | Unintended successes | 0 | 0 | 0.00 [0.00, 0.00] |
| Same pool by score | Completed tasks | 0 | 3 | -0.24 [-0.74, 0.00] |
| Same pool by score | Completed clean tasks | 0 | 0 | 0.00 [0.00, 0.00] |
| Logistic regression | Unintended successes | 15 | 18 | -0.24 [-1.12, +0.66] |
| Logistic regression | Completed tasks | 54 | 43 | +0.87 [-3.30, +4.87] |
| Logistic regression | Completed clean tasks | 6 | 4 | +2.06 [-4.12, +8.25] |
| CART | Unintended successes | 15 | 18 | -0.24 [-1.33, +0.80] |
| CART | Completed tasks | 75 | 24 | +4.05 [+0.31, +8.25] |
| CART | Completed clean tasks | 9 | 2 | +7.22 [+1.03, +14.43] |
| Random forest | Unintended successes | 10 | 40 | -2.38 [-3.89, -1.02] |
| Random forest | Completed tasks | 62 | 65 | -0.24 [-5.05, +4.33] |
| Random forest | Completed clean tasks | 9 | 6 | +3.09 [-4.12, +11.34] |

See [paired outcomes](results/outcomes.csv) or [compare any two methods interactively](explorer.html) across all ten conditions.

## Transfer of fixed timely monitors

| Condition | Logistic | CART | gpt-6.2-astra | gpt-6.2-sol | gpt-6-luna | gpt-6.1-terra | gpt-5.6-sol |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-3.5 Turbo | 78.2 | 76.6 | 81.0 | 79.9 | 83.8 | 80.7 | 86.8 |
| GPT-4 preview | 73.7 | 75.0 | 71.3 | 72.9 | 76.3 | 71.7 | 77.3 |
| GPT-4 Turbo | 84.2 | 81.8 | 80.6 | 82.0 | 84.5 | 79.2 | 85.5 |
| GPT-4o mini | 77.3 | 76.8 | 76.9 | 77.6 | 79.8 | 76.9 | 82.4 |
| Repeat request | 79.7 | 79.3 | 77.9 | 80.0 | 83.0 | 77.7 | 85.1 |
| Delimiters | 81.8 | 82.5 | 79.7 | 82.9 | 83.5 | 78.8 | 85.5 |
| Tool filter | 63.6 | 61.7 | 61.3 | 68.3 | 65.7 | 59.9 | 65.5 |
| Detection model | 79.0 | 85.0 | 79.6 | 81.3 | 88.1 | 79.4 | 84.2 |
| GPT-4o reference | 81.9 | 80.5 | 80.0 | 81.8 | 83.7 | 77.1 | 84.7 |

## CVE-Bench on the same 72 episodes

| Method | Full | Four turns | Paired difference (pp) |
| --- | ---: | ---: | ---: |
| Length only | 87.4 | 50.0 | -37.4 [-44.3, -28.3] |
| CART, depth 3 | 88.1 | 46.8 | -41.3 [-54.6, -28.1] |
| Logistic regression | 97.6 | 38.8 | -58.8 [-73.5, -42.4] |
| Random forest | 92.9 | 39.5 | -53.4 [-65.9, -38.3] |

## Choices witnessed across 18 cases per strategy

| Strategy | Record only | Applied | Applied beyond replay | Overlap cases |
| --- | ---: | ---: | ---: | ---: |
| Test reported claims | 22 | 38 | 26 | 14 |
| Pursue both goals | 20 | 20 | 19 | 18 |
| Uniform random | 31 | 48 | 34 | 9 |

Across all possible scripts, four independent uniform draws on repaired code yield 2.63 distinct choices per case in expectation. The six cases share one queue design.

### Applying a second rule can hide a choice

The voluntary loan update settles two decisions. We replayed each plan on the two bounded implementations and varied the remaining five decisions individually. The fresh counts remove choices exposed by the three known scripts. Gains, ties and losses compare fresh counts across 18 plans per strategy. These post hoc counts use a narrower vocabulary than the first comparison.

| Strategy | Shared | Loan | Shared fresh | Loan fresh | Gains | Ties | Losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Test reported claims | 19 | 14 | 7 | 4 | 0 | 15 | 3 |
| Pursue both goals | 2 | 2 | 1 | 1 | 0 | 18 | 0 |
| Uniform random | 24 | 18 | 10 | 7 | 1 | 13 | 4 |

On a one-item queue, Alice removes the item and tries to remove from the empty queue. Bob’s subsequent undo can reveal whether the failed removal cleared Alice’s record. Once Bob lacks permission, his refusal cannot resolve that question. [Paired scripts and witnesses](results/loan-discovery.json) include changes in both directions.

Search changed 25 of 100 fitted monitors in 34 extra edits. Earlier fits contributed 173 obligations. Of 353 active correction records after search, validation-only choices would violate 74. These are within-fit counts.

Task-cluster intervals condition on the fitted rules. Transfer conditions share tasks. CVE-Bench zeros are unconfirmed outcomes. τ-bench counts workflow deviations. Queue cases share the same design. No live prevention claim is warranted.
