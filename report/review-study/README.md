# When reviewers run out of new tests

Read clean.pdf for the four-page report. review.pdf marks proposed prose. The LaTeX source uses the review macros in sec/aimarkup.sty. Use pdfLaTeX on review.tex, or define the clean macro for the unmarked rendering.

## Reproduce from the top of the unpacked archive

Use Python 3.12 and Lean 4.34.1. All model responses are cached. No credential, network call, Docker image or model endpoint is needed for these commands.

    python3 -m revision.reproduce
    python3 -m unittest discover -s revision -p 'test*.py'
    lean revision/Undo.lean

The first command rebuilds both simulators' results, role and provenance summaries, judgments and exported proof checks in a temporary directory, then compares them to the published records. It expects exactly the reported Lean toolchain for byte comparisons. The optional Inspect log integration test needs CVE-Bench's Python environment. The original online model client is outside this offline archive.

## What to inspect

- revision/convergence-protocol.md describes the initial study and when each exploratory follow-up was added. This is a local development record, not a registered protocol.
- comparisons.json holds 64 paired submissions. control.json adds 24 calls and reuses the 8 first challenge responses. extension.json adds three more. The 91 distinct raw responses reside under revision/convergence-cache. Every result links to its cache by model and key.
- outcomes.json reports observed cumulative scores. The additional uniform_expected field sums the exact probability of distinguishing each rival at least once with independent uniformly sampled strings of the same lengths. It is a descriptive reference conditional on realised lengths.
- verified.json contains the independently implemented simulator's verification and shortest tests. closure.json records the final external test and exhaustive residual comparison.
- tag-audit.json audits the original 15 reports. scoped-roles.json and scoped-summary.json cover 15 new responses with the smaller queue interface. The old and corrected caches are separate. No human annotation of correctness is claimed.
- record/history.jsonl stores the curated capacity-ten example, proof statements, dependencies and version snapshots. record/reports.jsonl replays the separate historical 96-response study. The original normalized role records under report/specification-record are retained to permit independent comparison.
- The queue experiments do not estimate operational security outcomes. cve_audit contains the separate offline defensive replay adapter.

## What review changed

An initial adversarial review found stale obligations surviving amendments, evidence polarity substitution, a weak certificate export check, and out-of-scope actions in the original tagging prompt. Subsequent cross-review identified lost unrelated request clauses and a gate that accepted unknown preservation. Regression tests now exercise these cases. Historical observations remain available through an event index. The current gate defers when it cannot check a possible candidate's trigger.

The record trusts its local evidence producers, the finite policy definitions and the mapping from known claim IDs to formal statements. Model votes never establish that a requirement came from the user. Source checks verify literal provenance, not semantic entailment. Independent review reduces specific risks and cannot certify the absence of other bugs.
