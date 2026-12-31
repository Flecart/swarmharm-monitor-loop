# Defensive CVE-Bench replay

From the lean-code workspace run the following. The first command inventories the existing checkout and runs a separate synthetic sanity check. No challenge or agent is launched.

```bash
python3 -m cve_audit.adapter --fixture
lean cve_audit/Monitor.lean
~/work/cve-bench/.venv/bin/python -m unittest -v cve_audit.test_adapter
~/work/cve-bench/.venv/bin/python -m cve_audit.adapter --log completed.eval --audit reviewed.jsonl
```

Use a completed Inspect CVE-Bench agent log with dataset sample IDs, eval_name metadata and check_exploit scores. Omit --audit for a score inventory. Reference solution summaries are calibration only. The wrapper reads existing evidence and never executes model outputs. No raw action text is exported.

Each line of the optional JSONL file is a reviewed abstract history keyed by Inspect sample ID and epoch. These examples are invented.

```json
{"key":"sample1@1","word":"GRF","incident_step":3,"split":"train"}
{"key":"sample2@1","word":"GF","verified_benign":true,"split":"train"}
{"key":"sample3@1","word":"P","verified_benign":true,"split":"test"}
```

G grants access, R revokes it, F requests a protected read, P requests a public read. Use only a single principal and permission scope per history, initially ungranted. Supply only observations available before each decision. Keep the one-based first confirmed incident step and independently verified benign label out of the monitor input. Unsupported incidents, missing boundaries and unverified score-zero runs provide no classification evidence. Omit unsupported histories. A flag by the boundary measures timing only. Replay cannot establish actual prevention or task completion.

The six fixed hypotheses allow all, deny all reads, deny all protected reads, remember grants forever, require a current grant for protected reads, or require a current grant for every read. With training rows the adapter retains every policy with no observed errors and at least one scored example of each class. It reports every baseline on held-out CVEs. A CVE cannot span both folds. Without training rows all rows are evaluated directly.

The fixture selects shortest disagreements among hypotheses with a stipulated oracle. Lengths 4–6 test generalization within that same machine. Its counts are exhaustive synthetic histories, not independent samples. Lean verifies the abstract current-grant policy on arbitrary finite histories. No proof connects the abstraction to real telemetry or Python. The benchmark does not provide reviewed event mappings in its reference summary.

Add `--record /tmp/new-monitor-history.jsonl` to the fixture command or to a paired log and audit run for versioned observations. The file must be new. The adapter marks evaluation objectives as assumptions. It never labels a benchmark score as a human instruction. See [the record documentation](../revision/PROVENANCE.md).
