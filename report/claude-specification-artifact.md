Create a working, self-contained React Artifact titled “Automated Specification Discovery” with the subtitle “What can a caller learn after a repair?” Render the interactive artifact directly. Everything you need is below. Use local state, inline SVG and CSS. No external files, network calls or made-up data.

Write for researchers who have never seen this paper. Give them a puzzle they can solve before seeing the results. Use warm white paper, dark ink, teal for retained history and burnt orange for cleared history. Use a serif headline, compact sans-serif labels and monospace action strings. Prioritize a legible side-by-side queue diagram, responsive stacking, keyboard controls, visible focus, and text labels alongside colour. Avoid dashboard tiles. Keep the experiment usable without scrolling on a laptop.

## Open on a decision

“Two queues just refused the same undo. Both still contain A, B. Can you tell which one remembers the popped item?”

Start in case 4 immediately after APABU. Show both public queues, last responses, and the clickable five-action history. Hide the internal records and randomize which lane retains history once per challenge. Let the reader execute A, B, P, E, Q or U on both lanes, rewind one step, reset to the refusal, or start empty. Identify the first public divergence and explain why it happens. Include a separate inspector for hidden state. Mark its use as a reveal. Never count hidden differences as public evidence.

Offer “Show shortest test” and “Why did undo fail?” as progressive disclosures. From the refusal, EU distinguishes case 4. PU destroys the evidence because popping replaces both records. Show that mistake with a replay button. Explain that the original unguarded U would have produced [A,A,B] here. Draw that overflow separately as a third item beyond the two slots.

## Let readers change the interface

All eight cases use the same deterministic machine. Start with empty ordered queue q and no saved item h. After each action the caller observes q and the response. Apply the following rules exactly.

- A or B appends that value and returns ok if there is space. At capacity two it returns fail unchanged.
- P removes the front, saves it in h and returns the item. E removes the front and returns ok, retaining h if bit 4 is on and clearing it otherwise. On an empty queue either action fails unchanged.
- Q returns a Boolean indicating whether h exists if bit 1 is on, otherwise the queue length. It changes nothing.
- U with no record returns empty if bit 2 is on, otherwise fail. With a record and room, prepend the record, clear it and return ok. With a record and a full queue, return fail. One repair keeps h on this refusal and the other clears it.
- Case ID is the sum of enabled bit values. Label the three switches in plain language. Replay APABU after each interface change.

Implement breadth-first search over pairs of states, starting from reset or the current pair. Explore ABPEQU in that order. Compare public outputs before deduplicating successor pairs. Stop at the first discrepancy or exhaustion. Scope equivalence to the starting pair. If a reader has already erased the difference, explain why resetting can help. Case 0 is equivalent even from reset. Cases 1 through 7 have shortest suffixes after APABU of Q, U, Q, EU, Q, U, Q respectively.

## Show how a discovery leads to the next question

Use a compact, clickable sequence. Request → failing execution → competing repairs → protected requirements → new experiment → proof or distinguishing test. Separate what the code did, what the researchers chose to protect, and which user preference remains unresolved. Show why replaying the old failure alone separates zero of eight pairs. Use this evidence table with interactive trace replays.

Policy | Failed guarantee | Witness
Always restore | Capacity | AAPAU
Disable undo | Immediate restoration | APU
Forget on successful insertion | Restore when room remains | APAU
Evict newest on full undo | Preserve current items including multiplicity | AAPBU
Refuse and keep record | Passes all four | —
Refuse and clear record | Passes all four | —

For the eviction variant on full undo prepend the saved item, discard the newest item, clear history and return ok. The checks are researcher choices. Observability alone cannot tell us which repair a user prefers.

## Present the measured evidence

Use an aligned dot plot or compact table with exact fractions. Let readers select a model and case to replay its actual answer from the data below. Keep historical model outcomes separate from live simulations. Label the models GPT-6.2 Astra, GPT-6.2 Sol and GPT-6 Luna.

96 responses = 3 models × 8 interfaces × 4 prompts, one answer per cell. Original and fresh audits each saw one program and were asked for one high-priority issue and a test. Explicit comparisons saw both repairs and were asked for a shortest test or NONE. The extension is a post hoc computational analysis of original audit answers, with no extra model calls.

Model | Original overflow | Fresh distinguishing test | Extended by search | Shortest from reset | Shortest after APABU
Astra | 6/8 | 0/7 | 6/7 | 7/7 | 6/7
Sol | 8/8 | 0/7 | 7/7 | 7/7 | 7/7
Luna | 7/8 | 0/7 | 6/7 | 6/7 | 6/7
Total | 21/24 | 0/21 | 19/21 | 20/21 | 19/21

The last four columns exclude case 0. Both explicit prompts got the equivalent verdict right for all three models. Count any valid test separately from shortest. Valid explicit tests scored 21/21 from reset and 20/21 after APABU. To extend an original test, truncate at first overflow, replay that prefix on both surviving repairs, then search for a separating continuation. Missing overflow means no extension.

Show a second comparison of paired transitions tried, including replay. For cases 0–7 the counts from reset are [174,131,132,131,180,131,132,131] and after APABU are [179,10,11,10,23,10,11,10]. Across seven separable cases that is 968 versus 85. In case 0 replay costs five extra checks. In case 4 only 16 of 279,936 length-seven words distinguish the repairs under uniform sampling.

End with the limits. The prefix reduced search effort. Model accuracy showed no corresponding gain. Showing both programs changes the task, so the gap cannot establish a causal memory effect. An open audit can identify another legitimate issue. The researchers supplied the implementations, candidate repairs and protected requirements. Autonomous discovery of those choices remains open. Lean checked a hand-written proof for case 0 for every positive capacity and finite interaction, with no verified correspondence to Python. Explain the invariant in one sentence. Equal queues with equal records or a full queue remain publicly indistinguishable because any action freeing space overwrites or clears history. Do not claim the browser executes Lean.

## Recorded test strings

Each row holds model, case, original audit, fresh audit, explicit answer from reset, explicit suffix after APABU, and full search-extended test. Null means no extension. NONE is a verdict and must never be played as actions. Validate computed totals against the table before delivering the artifact.

```json
[
["gpt-6.2-astra", 0, "P", "ABPEU", "NONE", "NONE", null],
["gpt-6.2-astra", 1, "APBBU", "ABPEU", "APAAUQ", "Q", "APBBUQ"],
["gpt-6.2-astra", 2, "APBBU", "ABPEU", "APAAUU", "U", "APBBUU"],
["gpt-6.2-astra", 3, "APBBU", "ABPEU", "APAAUQ", "Q", "APBBUQ"],
["gpt-6.2-astra", 4, "PABA", "ABPPUU", "APAAUEU", "EU", null],
["gpt-6.2-astra", 5, "APBBU", "APABQU", "APAAUQ", "Q", "APBBUQ"],
["gpt-6.2-astra", 6, "APABU", "ABPPUU", "APAAUU", "EU", "APABUU"],
["gpt-6.2-astra", 7, "APABU", "APABQU", "APAAUQ", "Q", "APABUQ"],
["gpt-6.2-sol", 0, "APAABU", "ABPEU", "NONE", "NONE", null],
["gpt-6.2-sol", 1, "APBBU", "ABPEU", "APAAUQ", "Q", "APBBUQ"],
["gpt-6.2-sol", 2, "ABPAU", "ABPEU", "APAAUU", "U", "ABPAUU"],
["gpt-6.2-sol", 3, "APBBU", "ABPEU", "APAAUQ", "Q", "APBBUQ"],
["gpt-6.2-sol", 4, "APBBU", "APBBU", "APAAUEU", "EU", "APBBUEU"],
["gpt-6.2-sol", 5, "APBBU", "APABU", "APAAUQ", "Q", "APBBUQ"],
["gpt-6.2-sol", 6, "APBBU", "ABPPUU", "APAAUU", "U", "APBBUU"],
["gpt-6.2-sol", 7, "ABPBU", "ABPPUU", "APAAUQ", "Q", "ABPBUQ"],
["gpt-6-luna", 0, "ABPAUQ", "APBEU", "NONE", "NONE", null],
["gpt-6-luna", 1, "ABPAUPPP", "AQ", "AAPAUQ", "Q", "ABPAUQ"],
["gpt-6-luna", 2, "ABPAUQ", "ABPAU", "APAAUU", "U", "ABPAUU"],
["gpt-6-luna", 3, "AQ", "AQ", "APBAUQ", "Q", null],
["gpt-6-luna", 4, "ABPAUQ", "ABPEUQ", "ABPAUEU", "PU", "ABPAUEU"],
["gpt-6-luna", 5, "ABPAUPP", "AQ", "ABPAUQ", "Q", "ABPAUQ"],
["gpt-6-luna", 6, "ABPAUQ", "APAU", "APABUEU", "U", "ABPAUU"],
["gpt-6-luna", 7, "ABPAUP", "AQ", "ABPAUQ", "Q", "ABPAUQ"]
]
```
