# Policy inference pilot

Run from the repository root with Python 3.12 and the Lean version in quota-lean/lean-toolchain.

```sh
python3 -m unittest synthetic.test_benchmark loop.test_certificate pilot.test_audit pilot.test_retry
python3 -m pilot.ambiguity
python3 -m pilot.audit --partial results/dev-astra.jsonl results/dev-astra-explicit.jsonl
```

The enumeration is an evaluator diagnostic. It uses all labels and includes
unexecuted suffixes. The added probes were designed after inspecting the
surviving rules. Do not treat them as independent validation. The 1,152
expressions count different syntax, including equivalent triggers and thresholds.
The committed counts are in results/ambiguity.jsonl.

The model pilot compares a free-text rule and decision, a frozen rule in a small
grammar, and a rule in the same grammar revisable at each step. The grammar gives
strong hints. Models receive observations and their own previous output only.
Identical requests within one condition share a response, including the first
rule of the frozen and revisable arms. Stored timings and tokens are attached to
responses, so summing rows double counts shared calls. Runs are exploratory.
Both Astra conditions completed after retries. Each contains 36 episodes.
No Luna episode completed. No model selection or tuning used test cases. The two transfer disagreements in the implicit condition occurred after an earlier blocked step.

With the existing SwarmHarm submodule, AXONHUB_API_KEY and AXONHUB_BASE_URL
configured, these commands resume missing episodes and incur model usage.

```sh
python3 -m pilot.run results/dev-astra.jsonl --resume --model gpt-6.2-astra --arms frozen online text
python3 -m pilot.run results/dev-astra-explicit.jsonl --resume --model gpt-6.2-astra --explicit --arms frozen online text
python3 -m pilot.audit results/dev-astra.jsonl results/dev-astra-explicit.jsonl
python3 -m pilot.transfer results/dev-astra.jsonl results/dev-astra-explicit.jsonl
```

Resume only with unchanged prompts and case definitions. Run `bash pilot/resume.sh` to execute both conditions sequentially with
a single-writer lock and automatic audits. HTTP 429 and selected transient server
errors trigger repeated client batches with 15 to 120 seconds of exponential
backoff plus jitter. Interrupt the process to stop retries. Permanent errors,
malformed responses and ambiguous network failures stop the run. Successful
parsed replies are checkpointed in separate *.responses.jsonl files so that
resume can also recover an unfinished episode. Transfer freezes the
first development rule per family in file order and checks longer plans.
Use only after full audits. The audit reconstructs observations, decisions and
outcomes. Lean checks the aggregate comparison and decision on translated data
for grammar arms in batches of up to twelve. Python selects the scope, evaluates
the trigger and resolves the registry. The digest identifies the inputs. Lean
does not authenticate those inputs, infer the policy or prove goal impossibility.
No model-provided source code runs. Use expected_prop only with trusted generated
files, as Lean elaboration can run code. Text decisions have no Lean certificate.
