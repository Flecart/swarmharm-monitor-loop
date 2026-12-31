"""Recheck the prefix result and its connection to the frozen release checker."""
import json
from pathlib import Path
import sys
import hashlib

here = Path(__file__).resolve().parent
study = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(study))
from specbench import verify

base = verify.source()
extra = [(study/"specbench"/"Release.lean.inc"), here/"Consequence.lean", here/"ReleaseLink.lean.inc"]
combined = base + "\n" + "\n".join(f.read_text() for f in extra)
audit = verify.audit(verify.run_lean(combined))
expected = {"Obligation."+k for k in ("bounds","least","greatest","disagreement")}
expected.add("AuditContract.releasedAdmissible")
assert expected <= set(audit), set(audit)
assert verify.DOVE_COMMIT == "33cb4fcb7b44a3363e6ca9d9eb43b999b4d7b476"
assert verify.sha(base.encode()) == verify.checked().raw["source_hash"]
print(json.dumps(dict(dovetail=verify.DOVE_COMMIT,
                      source_sha256=hashlib.sha256(combined.encode()).hexdigest(),
                      axioms=audit),sort_keys=True,indent=2))
