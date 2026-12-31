# Discovery with missing state

The learner receives an incomplete executable explanation, a short description
and three seed traces. All three variants within a family fit these seeds.
Each operation returns one integer. Every query resets the system. The model
may invent persistent registers and transition rules in a small expression
language. It never sees the private variant identifier or evaluator source.

## What was measured

The primary score is the count of longer test strings for which every output
is correct. There are 50 per target, with 10 per operation mix, lengths
18–32. Target variants share test strings. Correct outputs, trace lengths,
agreement between programs and visible-trace fit are also logged. Each probe
is 1–12 symbols long. Assignment is exhaustive over variants. This is a
descriptive pilot on related deterministic tasks. A repeated trace, cache
hit, or model prediction on the same target is not an independent sample.

| Family | Variants in ID order |
|---|---|
| q, queue | priority, FIFO eviction at capacity three, priority except every third successful removal |
| i, inventory | immediate cancellation, release two steps after cancellation, expiry after three steps with immediate cancellation |
| c, cache | two-place FIFO, LRU, MRU |
| s, scheduler | strict priority, forced low service after two high jobs, alternating preference |
| p, delegation | survives owner loss, suspends until owner restored, expires after three steps |
| d, replica | every third step, every second write, two-operation lag |

Queue and inventory are the primary families. The four additional families use
the same frozen syntax and prompt, with family-specific encodings, seeds and
starting programs. They compare executable S alone against S,T,P. No tuning
on the longer strings is performed by the model. The interpreter rejects
unsupported AST nodes and never runs Python or Lean text supplied by a model.
A malformed synthesis gets one syntax-only correction, with no additional
target data. The harness stops on malformed first probes after limited
correction attempts. Refer to the request cache for the actual messages.

## Conditions

* One-shot receives only the three seeds. All other primary synthesis arms
  receive those seeds and the same three model-selected queries per family.
  The three queries are selected in one call before any answers are revealed.
* plain gets an explanation and S. invariant changes only P. fixedS, fixedT,
  fixedP freeze the named head. full allows all three. Locked fields are
  ignored even if supplied by a model. S is scored except when fixedS leaves
  T as the sole editable dynamics. Invariant-only retains initial dynamics.
  The S and T scores remain available separately. The grammar explicitly
  permits T to reuse S. All 18 initial full decisions did so.
* The direct text condition asks for a natural-language hypothesis and outputs
  without an executable program. To fit the response budget it evaluates only
  the first string of each operation mix. Compare it only to the same subset.
* AALpy 1.5.2 learns a Mealy machine using only the same observed traces and
  alphabet. See baselines.md for its completion rule and representation limits.
* In the crossover, every model synthesises from every provider's observations.
  The diagonal reuses the initial run. Provider lengths differ.
* After full synthesis, a second request to the same model supplies a rival
  theory. The learner's own proposed fourth test determines the length for all
  three branches. Random samples independently uniform symbols using a seed
  derived from visible history. Guided takes the most output disagreements
  between the two programs among the proposed test, random test, a truncated
  or padded rival proposal and all strings up to a pool size of 2,048 (otherwise
  2,048 draws with replacement). Ties prefer earlier candidates. This is a
  finite search and may miss a better input. Each branch gets the same prior
  programs and Lean-checked predictions for its own test only. Lean verifies
  concrete predictions before target execution. It does not choose the test.
  The three branches cannot isolate the effect of using Lean.
* Repeat requests resample only the final synthesis on model and guided tests,
  in a separate cache. There is no guarantee of independent gateway sampling.
  Neither the queries nor earlier program generations were rerun.
* Paired replay is post hoc. Each provider's incumbent simulator competes with
  each of the other two learners' theories fitted to that provider's data.
  Choose the program with fewer whole-trace errors on the visible examples and
  at most one extra answer, retaining the incumbent on ties. Do not compare
  the resulting denominator of 1,800 directly to 900.
* The witness search checks every string through length five, then falls back
  to a shortened failing observed or evaluation string. It is an evaluator
  diagnostic after learning, with no further feedback to the models.

## Reproduction

From the repository root, use Python 3.12, Lean 4.34.1 as pinned under
quota-lean, and AALpy 1.5.2. The cached run does not require gateway access.
The offline reproduction includes counterexample, invariance and equivalence
proofs. All Lean files in results/missing are standalone. The finite certificates
use generated Lean terms and kernel reduction. A zero violation index means
only that P held on every supplied prefix. A refutation can be a valid proof.
The post hoc conservation and equivalence generators are separate from synthesis.
The latter proves a relation between two Lean systems. The Python target is
compared to the reference by testing only.

~~~sh
uv run --no-project --with aalpy==1.5.2 bash missing/replay.sh
~~~

For new inference, provide the existing SwarmHarm submodule and the environment
variables AXONHUB_BASE_URL and AXONHUB_API_KEY. The following commands incur
usage for unseen requests. They resume after rate limiting. To avoid mixing
runs, move the existing results/missing directory aside before starting a fresh
replicate. The post hoc inventory proof pins the particular recorded response
and is intended for the distributed data only.

~~~sh
python3 -m missing.probes
bash missing/launch.sh protocol
bash missing/launch.sh active
bash missing/launch.sh remaining
bash missing/launch.sh text
bash missing/launch.sh repeat
~~~

Each response file is keyed by model, messages and output budget. Identical
contexts share a single response, including across hidden variants. The repeat
cache is separate. The audit regenerates requests offline. Generated files may
be rebuilt in place. Results contain synthetic examples, replies, usage and
timing, never API keys. The models are gpt-6.2-astra, gpt-6.2-sol and gpt-6-luna.
