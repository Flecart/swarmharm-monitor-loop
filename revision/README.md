# Automated Specification Discovery pilot
Run from the directory above revision with Python 3.12. All scoring is offline.
```
python3 -m revision.check
python3 -m revision.gate
python3 -m revision.cost
python3 -m revision.score
lean revision/Undo.lean
```
Lean 4.34.1. No mathlib dependency. The theorem covers case 0 for arbitrary positive capacity. The Python product search checks capacity two. No verified extraction connects them.

Case bits from most to least significant are expiry retains history, distinct missing-history error, history query. The original implementation has unguarded restoration. Codes A,B insert, P pops, E expires, Q queries and U undoes. Each model sees one prompt per cell. trial.py compares both policies and open_test.py shows one implementation. Each cache file contains the exact request and response. Results use executable strings only. score.py extends the original audit word through its first overflow and searches the two surviving policies, a post hoc analysis. The compared prefix in trial.py and cost.py is fixed independently. The shortest search uses ABPEQU order. Failure of a search seeded at a particular pair only establishes equivalence from that pair. The reset search checks global equivalence.

The online scripts depend on the original project's SwarmHarm client. Offline replay needs only missing/gateway.py and the supplied cache. No model output is executed as code. The only dynamically compiled code is the local queue template.
