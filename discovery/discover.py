"""Generate and check conjectures at the first unseparated length boundary."""
from itertools import combinations,product
from pathlib import Path
from discovery.budget import all_ops
from discovery.search import SPECS,simulate,term
from loop.lean_tool import verify_certificate

def discover():
    for a,b in combinations(SPECS,2):
        if any(simulate(a,x)!=simulate(b,x) for x in all_ops()):
            continue
        if a[0]!=3 or b[0]!=4 or a[1:]!=b[1:]:
            raise ValueError("outside proof template")
        for bits in product((1,0),repeat=8):
            x=[sum(bits[:i+1]) if v else 0 for i,v in enumerate(bits)]
            if simulate(a,x)!=simulate(b,x):
                yield a,b,x
                break
        else:
            raise ValueError("no eight-step witness")

def generate():
    src=Path(__file__).parent
    code=(src/"Queue.lean").read_text()+(src/"Indistinguishable.lean.inc").read_text()
    code+="\nend Experiment\nopen Experiment\n"
    props=[]
    for i,(a,b,x) in enumerate(discover()):
        _,e,l=a
        flags=f"{str(e).lower()} {str(l).lower()}"
        prop=(f"(∀ ops : List Nat, legal 1 ops → ops.length ≤ 7 → "
              f"observe 3 {flags} ops = observe 4 {flags} ops) ∧\n"
              f"  {term(a,x)} ≠ {term(b,x)}")
        code+=f"""
theorem boundary{i} : {prop} := by
  constructor
  · intro ops test len
    exact sound {flags} 7 1 [] [] ops test len (by decide) (by decide)
  · decide
"""
        props.append("("+prop+")")
    if len(props)!=2:
        raise ValueError("unexpected number of conjectures")
    from discovery.intervene import shortest
    witness=shortest(SPECS,9)
    if len(witness)!=9:
        raise ValueError("unexpected single-test boundary")
    code+=(src/"Single.lean.inc").read_text()
    props.append("""(∀ xs : List Nat, legal 1 xs → xs.length ≤ 8 →
      observe 3 false false xs = observe 4 false false xs ∨
      observe 4 false false xs = observe 4 true false xs)""")
    unique="["+",\n  ".join(term(s,witness) for s in SPECS)+"].Nodup"
    props.append(unique)
    code+=f"\ntheorem distinguish_all : {unique} := by decide\n"
    expected=" ∧\n".join(props)
    code+=f"\ntheorem discovered : {expected} := ⟨boundary0, boundary1, Experiment.short_collision, distinguish_all⟩\n"
    return code,expected

if __name__=="__main__":
    path=Path("results/discovery/Boundary.lean")
    code,expected=generate()
    path.write_text(code)
    result=verify_certificate(path,"discovered",path.parent,expected_prop=expected)
    print(result)
    if not result["valid"]:
        raise SystemExit(1)
