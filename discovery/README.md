# Which queue did we observe?

A fresh deterministic queue accepts items named 1, 2, … in insertion order. Each
zero requests a removal. The observer sees the removed identifier or zero on an
empty removal. Insertion has no observable return. Hidden parameters are capacity
(2, 3 or 4), overflow (reject or evict the oldest resident), and removal (oldest
or newest first). In particular, a newest-first queue still evicts its oldest
item on overflow. The evaluator's ring buffer lives in target.py. Search uses
a separate Python list simulator and a Lean transition system.

## Protocol

Each model sees the same seed trace [1, 0] → [1] and the hypothesis language.
The prompt in model.py requests three outputs before the first query and after
each of two queries.

* S chooses parameters of the Python simulator.
* T independently chooses parameters for the Lean theory.
* P conjectures the four removal results following five insertions. The
  nine-operation experiment is disclosed as a prediction task and cannot be
  queried. It uniquely identifies a specification. It may prime the model to
  try runs of insertions.

Each request can use at most seven operations from a fresh reset. In the text
arm the harness executes the model's experiment directly. In the guided arm
Python enumerates tests on the surviving hypotheses and minimises the expected
number left under a uniform prior. For output groups of sizes n_i this is
sum(n_i²) divided by the number of hypotheses. Ties prefer a smaller worst
group. We keep the original proposal when it ties both criteria. Trailing
pushes can be dropped because they have no observations. Before execution
Lean checks every predicted output and, when there is a split, an explicit
inequality between two predictions. The model receives the prediction table
and observed result. A failed proof stops that run. The two arms have equal
target budgets and maximum response lengths, but guided runs have extra
computation and input tokens. This comparison combines search, verification and
feedback. It does not isolate a causal benefit of proof checking.

All twelve configurations are evaluated under each model and arm. Cache keys
cover model, prompt, observation history, prior answer and supplied feedback.
Identical information states share a response, including the first response
across arms. This prevents a model from guessing differently on two
indistinguishable targets and makes the twelve episodes statistically dependent.
Do not treat these as independent samples. Responses contain no executable
model code. The evaluator is trusted, and its target parameters, test inputs
and scoring labels stay out of the model context.

## Interpretation

In summary.json, S and T count exact parameter recovery. P compares the
conjecture with the independent target. Joint requires all three. Consistent
means T fits both queried traces plus the seed. Unique counts histories with
only one remaining hypothesis, regardless of the model guess. A correct guess
can be non-unique. Heldout counts whole traces predicted exactly by S among
100 fixed longer traces per target. Coherent tests T against P. Replacements
count proposed queries changed by search. One-shot evaluates the shared initial
guess. The freeze fields substitute one initial output into the final joint
score. These are replay diagnostics with unchanged queries. They cannot tell
us how an agent would change its strategy if forbidden to revise a component.
The two parameter triples and a fixed proposition schema make this a restricted
test of discovery. The model does not write arbitrary Lean or invent its own
language. The general theorems use hand-written proof templates.

## Reproduce offline from the repository root

Use Python 3.12 and the Lean version in quota-lean/lean-toolchain.

~~~sh
python3 -m unittest discovery.test_target discovery.test_search
python3 -m discovery.budget
python3 -m discovery.discover
(cd quota-lean && lean ../results/discovery/Boundary.lean)
python3 -m discovery.audit
python3 -m discovery.intervene
~~~

The audit checks complete runs, model response keys, observations, search
choices and Lean certificate hashes. Use --partial to inspect ongoing runs
without recompiling. The intervention uses an independent solver for a third
query capped at seven or eight operations. It tests identifiability after the
new observation, without asking the model for another answer. It is a post hoc
diagnostic separate from the model scores.

The finite search in budget.py enumerates every nonempty legal push/pop pattern
of length at most seven. Its decision-tree recurrence maximises the sum of child
leaf counts over queries. Equal partitions can be merged because they induce
equal partitions on every subset. A leaf permits at most one correct point
estimate. The depth-two optimum is ten. The Lean file Boundary.lean is generated
from Queue.lean and two proof templates by discover.py. It checks the two
indistinguishable pairs found by enumeration, their eight-operation witnesses,
a collision for every single test of at most eight operations, and a nine-step
test with twelve distinct outputs. These results concern this formal model.
Conformance of the independent target is checked separately by testing.

## Collect additional responses

With the existing AxonHub variables and SwarmHarm submodule configured, run
`bash discovery/launch.sh`. Missing calls incur model usage. A lock excludes
duplicate writers per model. The launcher resumes from checkpointed JSON and
completed JSONL rows. Use a fresh results directory for a new independent
replicate. The runner imports the existing pilot retry policy. Rate-limit
responses back off until success. A malformed response stops the model's run
and stays on disk for inspection. Never share credentials in logs or prompts.

## Additional checks

* `python3 -m discovery.conformance` runs the actual Lean executable on every
  test, independently of theorem checking, and compares all three outputs.
* `python3 -m discovery.controls` computes the optimal readout of two uniformly
  random tests over every ordered pair, and an adaptive deterministic control.
* `python3 -m discovery.table` regenerates the table in report/queue-scores.tex
  from the audited summary. Include it from the report directory.

The exact nine-step bound is relative to fresh resets, consecutive positive
labels, pop-only observations and the specified twelve transition systems.
The lower bound uses two possible collisions among three oldest-first queues.
The upper bound checks twelve distinct output vectors. The hand-written
templates supply the lower-bound argument, and the enumerator finds the
witnesses. The model pilot does not establish that an LLM invented the proof.
