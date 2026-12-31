# Reference-only transition mutation for the queue

This protocol was fixed before calculating the performance of this baseline. It is an exploratory control devised after the reviewer experiment, whose aggregate results and examples were already known to the designers. It is not a blind or preregistered study. No model is called.

The generator uses the reference program, reset, interface, alphabet in the prompt's order ABPEQU and per-interface test budgets 6, 6, 6, 6, 4, 2, 1, 1, copied from the original early stops. It sees neither the scoring implementations nor reviewer words, predictions or scores. Test generation is independent across interfaces. There is no policy-specific trigger or preselected suffix.

1. Enumerate the finite reference transition graph reachable from reset, observing its full concrete states. The public output per transition is the queue contents and operation response.
2. For each reachable (state, action), independently redirect its successor to each other reachable state with identical public contents. Preserve the immediate response. A mutant changes that single table entry on every visit. This tests state-update errors that can only be seen on a continuation.
3. For each mutant, breadth-first search pairs of reference and mutant states from reset in alphabet order. Keep the first distinguishing word, discarding words longer than 12 actions. Record impossible mutants by exhausting the reachable product graph. Merge identical words.
4. Greedily choose distinct words maximizing the number of as-yet undetected mutants revealed by their public traces. Break ties by shorter length, then alphabetical order ABPEQU. Use the exact number of tests above with no repeats. The limit is 12 actions per test as in review. Do not fit to reviewers' realized action counts. Report the total.
5. Freeze all tests to a separate file before scoring the original five hidden rivals. Score a pair once if any test in that interface makes its public trace differ from the reference. Report all reachable differences out of 39, and separately the record-clearing rival out of seven. Report totals by round retaining the last score for a stopped interface. Check against the archive's scoring semantics independently.

This is white-box, computationally unrestricted generation on a small finite implementation. The testing budget applies to submitted words, not to the exploratory executions used by the generator. The original reviewer stopping schedule conveys task-dependent information. No general method ranking or estimate of user preferences follows.
