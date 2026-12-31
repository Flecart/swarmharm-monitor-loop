# Supplementary comparisons

Written after inspecting first-fold gate decisions and the distribution of proposed memories in early calls, before computing held-out performance and before making the supplementary calls. In the first seven completed model by suite by fold cells, the first gate sometimes retained a seed and sometimes adopted the first draft. Early calls overwhelmingly chose persistent memories when explicitly instructed. These observations motivate two extra questions. They do not replace the primary comparison.

## Does feeding an actual gate decision back help?

Use the same labeled seed, first revision and first gate as in the main loop. Before a new second revision, return the currently accepted rule, the gate's decision and reason categories, protected development examples, and errors of the currently accepted rule on the same panel. Provide the Dovetail memory judgment and, for an unsafe proposal, its Boolean counterexample. Do not send validation labels or histories, counts, held-out results or draft two from the original study. The decision can reveal whether the first proposal passed validation. This is one bit of adaptive feedback about a development fold. The final test fold remains untouched.

Ask once for a revised rule. The comparison has the same number of proposal calls as the main study. Require that the first decision is unchanged when the new second candidate enters the finite family. Check this against a separate prefix decision without either second proposal. Reapply the same gate to the new second revision. Contrast the deployed decision with the main full loop, its matched independent alternatives and one-shot. Record proposed and adopted changes. A two-revision horizon is a fixed budget. It is not a convergence test.

## What if the model was never told to retain a raised alert?

Remove just the additional stream obligation from the one-shot synthesis prompt. Keep the same grammar, examples, outcome and model. This estimates sensitivity to an omitted policy, not an operator endorsement of permanent alerts. Measure how often Dovetail finds a violating prefix. For those cases switch only the memory to the predeclared persistent fallback, check it, and compare held-out workload and errors before and after the change. Verify the decision again using the independently written reachability checker. The checker and Dovetail should agree. For a positive control also submit the two forgetting memories deliberately, clearly separated from natural model outputs.

## Additional checks

Calculate a counterfactual ignoring the preservation of already accepted finite corrections while retaining the other selection criteria. Record how often regression protection alone blocks an otherwise admissible change. This counterfactual does not produce a valid record of strict extensions. Separate the effect of the protected property from the value of having a machine-checked proof. The code checks agreement between closed-grammar execution and the transition table exported by Lean.
