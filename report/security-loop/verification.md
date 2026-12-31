# Verification record

Checked 25 December 2026 UTC. This record identifies the exact archives used for the checks.

| Item | Identifier |
| --- | --- |
| Overleaf main | `3d472d3011468f72746a0b444620daa13725c461` |
| Offline study SHA-256 | `d0e283867b65b890ef02bab323a9a77c3c498938b7f8f5af835d8521a5915928` |
| Paper archive SHA-256 | `a5cc1349ba744c1b90373fd126f79218bc43d52b8b22f0df95583719ab1f77d7` |
| Lean | 4.34.1 |
| Dovetail | `33cb4fcb7b44a3363e6ca9d9eb43b999b4d7b476` |
| Alert contract receipt | `38f85d2f9f06c8b4ab2fd6a986657808e4ea082729cc30c644dac119a00139a4` |

## Completed checks

- Confirmed the published branch via a fresh Git fetch and a separate remote ref lookup. The six manuscript source files in the ZIP agree with the published commit. The Overleaf change touched two proposed TeX files and added a bibliography and evidence supplement.
- Rebuilt both 12-page PDFs from the checkout and again from the standalone source ZIP. The extracted text agrees between builds. All seven bibliography keys resolve. The related literature page renders identically to its counterpart in the previous paper. The 155 review marks and notes across the manuscript and Markdown are balanced.
- Used four independent extractions of the offline ZIP. The archived checksums passed before and after the replay, proof and simulator checks. Model credentials were unset. The study has 1,687 files plus its checksum inventory.
- Ran all 26 tests and rebuilt the Dovetail contract and all 11 batches of concrete release checks under the 2 GiB limiter. The ordinary and timing runs cover 413 and 105 reviews. They share seven computations, giving 300 distinct checks.
- Reconstructed the saved model prompts, scores and specification histories. An independent implementation recounted 6,039 prediction rows and 363 method summaries. It checked the ordinary and timing decisions, 48,780 interruption decisions per simulator, 69,105 timing decisions, 24,390 instruction comparisons and 194,040 transfer decisions. These are repeated decisions across policies on shared records.
- Reconstructed the scores of 1,355 original AgentDojo histories in each of two pinned simulator revisions. The historical evaluator reproduced all security labels and differed on four task outcomes. Reconstructed the eight additional archived configurations, including 5,742 replayable histories and 66 exclusions. Every regenerated projection and simulator score file matched the stored file.

## What this establishes

The checks verify that the released artifacts reproduce the measured results. The archived model responses are the inputs to replay. New model sampling could give different results. The proof assumes the supplied Boolean observations and policy inputs. The simulator tests truncating recorded histories, with no replanning or human review. CVE-Bench supplies final labels and projected counts only.

## Standalone arithmetic check

```text
Primary comparison checked on 5,532 paired predictions and 90 proposed revisions.
Astra gained 11.0 points. Validation selected the same rule in all five folds.
Sol gained 11.5 points. Validation selected the same rule in all five folds.
Luna gained 7.5 points. Validation selected the same rule in all five folds.
Eight new configurations checked. Of 24 differences, 23 are positive and 19 survive missing-pair bounds.
Checked the counts of 518 reviews and 300 distinct computations. This script does not invoke Lean.
```
