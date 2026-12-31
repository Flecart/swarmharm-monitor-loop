"""Cross-check Lean, Python simulator and ring buffer on short and long traces."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from discovery.budget import all_ops
from discovery.model import ROOT
from discovery.search import SPECS,simulate
from discovery.target import heldout,target

def check():
    tests=[list(x) for x in all_ops()]+heldout()
    specs=", ".join(f"({c},{str(e).lower()},{str(l).lower()})" for c,e,l in SPECS)
    src=Path(__file__).with_name("Queue.lean")
    program=src.read_text()+f"""
def main : IO Unit := do
  let input ← IO.getStdin
  let configurations : List (Nat × Bool × Bool) := [{specs}]
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let ops := (line.trimAscii.toString.splitOn " ").map String.toNat!
    for (cap,evict,lifo) in configurations do
      IO.println (observe cap evict lifo ops)
"""
    with TemporaryDirectory() as d:
        path=Path(d)/"Replay.lean"
        path.write_text(program)
        result=subprocess.run(["lean","--run",str(path)],text=True,capture_output=True,
            cwd=src.resolve().parents[1]/"quota-lean",timeout=120,
            input="".join(" ".join(map(str,x))+"\n" for x in tests))
        if result.returncode:
            raise RuntimeError(result.stderr+result.stdout[:500])
    lines=result.stdout.splitlines()
    if len(lines)!=len(tests)*len(SPECS):
        raise ValueError(len(lines))
    for (x,s),line in zip(((x,s) for x in tests for s in SPECS),lines):
        if not (json.loads(line)==simulate(s,x)==target(s,x)):
            raise ValueError((s,x,line))
    return dict(configurations=len(SPECS),short=len(list(all_ops())),heldout=len(heldout()),matched=len(lines))

if __name__=="__main__":
    data=check()
    print(data)
    (ROOT/"conformance.json").write_text(json.dumps(data)+"\n")
