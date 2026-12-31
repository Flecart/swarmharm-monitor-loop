"""Finite transition differential against the checked Lean model of S1.

Use every state in the declared finite slice, including syntactically valid
states that might be unreachable. This is a test of code/model agreement,
never a claimed proof about arbitrary programs or all natural-number items.
"""
import itertools as it
import json
import re
import subprocess
from collections import deque

from revision.certificates import HERE, certify, digest
from revision.discovery import source
from revision.trial import fn


# Lean prints each complete input and output to guard against disagreements
# about enumeration order. The grammar uses only 1, 2 and a missing-value 0.
HARNESS = """
namespace TransitionTest
def items : Nat → List (List Nat)
  | 0 => [[]]
  | n+1 => [1,2].flatMap fun x => (items n).map (x :: ·)
def encode (q : List Nat) := String.join (q.map toString)
def showReply : Reply → String
  | .ok => "ok"
  | .fail => "fail"
  | .item x => toString x
  | .size _ => "invalid"
def check : IO Unit := do
  for n in List.range 11 do
    for q in items n do
      for h in ([none, some 1, some 2] : List (Option Nat)) do
        for (a, label) in ([(.push 1,"1"),(.push 2,"2"),(.pop,"P"),(.undo,"U")] : List (Action × String)) do
          let ((r,k),reply) := step 10 false (q,h) a
          IO.println (String.intercalate "," [encode q, toString (h.getD 0), label,
                          encode r, toString (k.getD 0), showReply reply])
#eval check
end TransitionTest
"""


def lean_outputs():
    bundle=certify()
    text=(HERE/"Undo.lean").read_text()
    if digest(text)!=bundle["sources"]["Undo.lean"]:raise ValueError("model version changed")
    src=re.sub(r"^#print axioms .*?$","",text,flags=re.MULTILINE)+HARNESS
    result=subprocess.run(["lean","--stdin"],text=True,input=src,capture_output=True,timeout=90)
    if result.returncode:
        raise ValueError("Lean evaluation failed: "+(result.stdout+result.stderr)[:2000])
    table={}
    for line in result.stdout.splitlines():
        if not re.fullmatch(r"[12]{0,10},[012],[12PU],[12]{0,10},[012],(1|2|ok|fail)",line):
            raise ValueError("unexpected transition "+line[:200])
        q,h,a,r,k,reply=line.split(",")
        key=(tuple(map(int,q)),int(h) or None,int(a) if a.isdigit() else a)
        if key in table:raise ValueError("duplicate input")
        table[key]=(tuple(map(int,r)),int(k) or None,int(reply) if reply.isdigit() else reply)
    return table


def run():
    table=lean_outputs()
    programs={"S0":source(True),"S1":source(False)}
    approved=json.loads((HERE/"gate_contracts.json").read_text())["programs"]
    if {k:digest(v) for k,v in programs.items()}!=approved:raise ValueError("unknown versions")
    s0,s1=map(fn,programs.values())
    depth={((),None):0}
    todo=deque(depth)
    while todo:
        state=todo.popleft()
        for action in (1,2,"P","U"):
            after=s1(*state,action)[:2]
            if after not in depth:
                if (*after,action) not in table:raise ValueError("S1 exited the state space")
                depth[after]=depth[state]+1
                todo.append(after)
    def clear(q,h,a):
        r,k,reply=s1(q,h,a)
        if a=="U" and len(q)==10 and reply=="fail":k=None
        return r,k,reply
    simulators={"S0":s0,"S1":s1,"clear_control":clear}
    results={k:dict(any=0,public=0,saved=0,first=None) for k in simulators}
    seen=0
    for n in range(11):
        for q in it.product((1,2),repeat=n):
            for h,a in it.product((None,1,2),(1,2,"P","U")):
                target=table.pop((q,h,a))
                seen+=1
                for name,step in simulators.items():
                    value=step(q,h,a)
                    if type(value) is not tuple or len(value)!=3 or type(value[0]) is not tuple:
                        raise ValueError("unexpected simulator result")
                    public=json.dumps(value[::2])!=json.dumps(target[::2])
                    saved=json.dumps(value[1])!=json.dumps(target[1])
                    if public or saved:
                        counter=results[name]
                        counter["any"]+=1
                        counter["public"]+=public
                        counter["saved"]+=saved
                        if counter["first"] is None:
                            counter["first"]=dict(input=[list(q),h,a],model=target,program=value)
    if table or seen!=24564:raise ValueError("missing or unused transitions")
    return dict(capacity=10,labels=[1,2],actions=[1,2,"P","U"],states=seen//4,
                reachable_in_S1=len(depth),max_shortest_path=max(depth.values()),
                transitions_per_program=seen,mismatches=results,programs=approved,
                model="step 10 false",harness=digest(HARNESS),
                scope="All typed states in this slice. No general source-to-model transfer.")

if __name__=="__main__":
    print(json.dumps(run(),indent=2))
