"""Checked Lean exports for the queue study. The manifest is a reviewed input.

This verifies a fixed local model, never untrusted user-supplied Lean programs.
Each exported term is elaborated against a separately frozen type, *and* the
reviewed definitions are versioned. Changing the model needs a new review.
"""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE=Path(__file__).parent
FILES=("Undo.lean","Acceptance.lean","QueueScope.lean.inc","QueueGate.lean.inc","Refinement.lean","Transfer.lean")
PERMITTED={"propext","Classical.choice","Quot.sound"}

def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()

def compile_lean(src):
    if re.search(r"\b(sorry|admit|sorryAx)\b",src):
        raise ValueError("unfinished proof")
    try:
        out=subprocess.run(["lean","--stdin"],text=True,input=src,capture_output=True,
                           check=True,timeout=90).stdout
    except subprocess.CalledProcessError as e:
        e.add_note((e.stdout+e.stderr)[-3000:])
        raise
    deps={}
    for line in out.splitlines():
        match=re.fullmatch(r"'([^']+)' (?:does not depend on any axioms|depends on axioms: \[(.*)\])",line)
        if not match or match[1] in deps:
            raise ValueError(f"unrecognized Lean audit output: {line}")
        used=match[2].split(", ") if match[2] else []
        if not set(used)<=PERMITTED:
            raise ValueError(f"unapproved axioms for {match[1]}: {used}")
        deps[match[1]]=used
    return deps

def inputs(undo_root=HERE):
    # Some negative controls substitute only the original queue file.
    texts=tuple(((undo_root if f=="Undo.lean" else HERE)/f).read_text() for f in FILES)
    return texts,(HERE/"gate_contracts.json").read_text()

@lru_cache(maxsize=3)
def _check(texts,manifest_text,extra,version):
    manifest=json.loads(manifest_text)
    exports=manifest["exports"]
    body="\n".join(texts)
    # The original sources can be checked on their own. Redo every axiom
    # audit here, including exported intermediates without a print directive.
    body=re.sub(r"^#print axioms .*?$","",body,flags=re.MULTILINE)
    for name,statement in exports.items():
        body+=f"\nexample : {statement} := @{name}\n#print axioms {name}\n"
    extra_names=set()
    for name,statement,proof in extra:
        if name in extra_names or name in exports:raise ValueError("duplicate export")
        extra_names.add(name)
        body+=f"\ntheorem {name} : {statement} := {proof}\n#print axioms {name}\n"
    deps=compile_lean(body)
    if set(deps)!=set(exports)|extra_names:
        raise ValueError("missing or unexpected Lean exports")
    fingerprints={f:digest(t) for f,t in zip(FILES,texts)}
    if fingerprints!=manifest["sources"]:
        raise ValueError("model changed: review the changed definitions before reusing certificates")
    return json.dumps(dict(digest=digest(body),toolchain=version,sources=fingerprints,
                           dependencies=deps,statements={**exports,**{n:s for n,s,_ in extra}},
                           source=body))

def certify(extra=(),undo_root=HERE):
    tool=subprocess.check_output(["lean","--version"],text=True).strip()
    return json.loads(_check(*inputs(undo_root),tuple(extra),tool))
