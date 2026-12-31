# Automated Specification Discovery evidence record

Run from the lean-code workspace. Use a new destination for each run. Cached reviews and local Lean checks require no model calls.

```bash
python3 -m revision.discovery /tmp/my-new-queue-record
OFFLINE=1 python3 -m revision.review_roles
python3 -m cve_audit.adapter --fixture --record /tmp/my-new-monitor-record.jsonl
python3 -m unittest revision.test_record
lean revision/Undo.lean
```

For reviewed CVE-Bench logs use the adapter's existing pair of --log and --audit options with --record instead of --fixture. Synthetic histories are independent of benchmark scores.

## Reading the record

The example request is quoted from page 1. Its ten-item scope differs from the earlier two-item benchmark. history.jsonl retains claim IDs, sources, observations, decisions and successive snapshots. summary.json shows the latest judgments for each release. reports.jsonl holds the earlier 96 responses and their replayed inputs under the actual earlier prompts. A reported issue may be correct even when the submitted test misses it.

| Proposal | Implementation and limits |
|---|---|
| §§3–4 | Each role receives an explicit view. A fresh reviewer sees request and code. A blind reviewer sees code alone. A maintainer sees earlier evidence. The queue programs were supplied, so there is no original model-author context. Model tags are proposals. A valid quotation establishes textual origin only. |
| §4.1 | A stated clause must be a verbatim substring. An interpretation has a stated parent. Assumptions are labelled separately. Derived entries inherit sources. QD lists formal user readings. Qi adds explicit defaults and negates prohibitions. The ten-item example uses a declared policy witness. The record distinguishes that design assumption from checked evidence. |
| §4.2 | Finite relations include witnesses, vacuity checks and a joint search. The inconsistent subset is relative to supplied models. Missing evidence defers adoption. The last active set survives. No general theorem prover translates arbitrary natural-language claims. |
| §5 | Coverage splits by saved history, with distinct input strings, a quota of one, double weight for full undo, and one exploratory run per round. Unvisited cases stay unvisited. Trace comparisons retain public results and internal fields separately. The search enumerates all shortest overflow witnesses on the two-item interface. |
| §§6–7 | The five checks operate on supplied finite facts for same-domain restrictions. Justification and productivity require supplied evidence and remain human-reviewable. For the ten-item repair, model evidence and data evidence do not certify the code. Replay includes earlier successful controls. |
| §8 and Appendices A–I | The record includes deferred choices, versioned decisions, dependencies, domain comparisons, illustrative withdrawal costs, boundary predictions and Lean witnesses. The finite helpers do not automate general model correspondence, arbitrary environment mappings or human priorities. No empirical preference frequencies are inferred from hand-written alternatives. |

The saved record supports three descriptive targets per version. A trace can disprove a universal or establish an existential. Passing a universal test supplies support only. Opposite decisive findings on one target trigger investigation. Opposite findings across model and code request correspondence review. The evidence API relies on trusted local producers. It does not authenticate external records.

The defensive adapter receives no operator clause from a benchmark score. Its monitor objectives are evaluation assumptions. Replaying a reviewed projection tests a decision on that input. It establishes neither the causal effect of intervening nor the original service's state.

## Replaying the tagging experiment

Run `python3 -m revision.role_summary` from the workspace root to validate the 15 cached views. The cache includes the prompts, responses and visible inputs. The summary counts exact supporting quotes separately from directly proposed claims. Embedded anchors can repeat. The three roles were run separately for each model, with the maintainer only on the repaired version. The maintainer receives its own model's two earlier role reports. The test runner executes validated input symbols on the local queue. A syntactically valid claim can still be a bad interpretation. No proposal is adopted by a vote.

Role reviews are separate from the hand-specified ten-item record. They test role isolation and tagging under a supplied schema. Agents did not invent the protected predicates or write the Lean proofs. The earlier preliminary study and this experiment have different prompts, denominators and scopes.
