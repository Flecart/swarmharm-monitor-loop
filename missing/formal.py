"""Generate kernel-checked finite replay theorems for the register language.

The Lean compiler receives generated syntax only. A model cannot supply Lean
names, tactics, numeric strings, command fragments or code for execution.
The model's property is evaluated at reset and after every prefix. A proof
about those states is not an induction proof over unobserved executions.
"""
import ast
from hashlib import sha256
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

ENCODE = {"queue": {"A": 1, "B": 2, "C": 3, "-": 0},
          "inventory": {"+": 1, "-": 0, "r": 2, "c": 3, ".": 4}}
from missing import expansion
ENCODE.update(expansion.ENCODE)
PROJECT = Path(__file__).resolve().parents[1] / "quota-lean"
INT, LIST, BOOL = "Int", "List Int", "Bool"
# arguments, result, generated Lean application (its arguments are always typed)
FUNCTIONS = {
    "len": ((LIST,), INT, "(Int.ofNat {0}.length)"),
    "head": ((LIST,), INT, "({0}.headD 0)"),
    "tail": ((LIST,), LIST, "{0}.tail"),
    "low": ((LIST,), INT, "({0}.min?.getD 0)"),
    "drop": ((LIST, INT), LIST, "({0}.erase {1})"),
    "count": ((LIST, INT), INT, "(Int.ofNat ({0}.count {1}))"),
    "contains": ((LIST, INT), BOOL, "({0}.contains {1})"),
    "min": ((INT, INT), INT, "(min {0} {1})"),
    "max": ((INT, INT), INT, "(max {0} {1})"),
}
CMP = {ast.Lt:"<", ast.LtE:"≤", ast.Gt:">", ast.GtE:"≥", ast.Eq:"=", ast.NotEq:"≠"}


def require(ok, message="unsupported expression or operand types"):
    if not ok:
        raise ValueError(message)


def number(n):
    require(type(n) is int and abs(n)<10**12, "expected bounded integer")
    return f"({n} : Int)"


def literal(v):
    if type(v) is list:
        require(len(v)<=128, "list size")
        return LIST, "([" + ",".join(number(i) for i in v) + "] : List Int)"
    return INT, number(v)


def emit(node, env):
    """Return Lean type and parenthesized code. Never paste the input text."""
    if isinstance(node, ast.Name):
        require(node.id in env, "unknown register")
        return env[node.id]
    if isinstance(node, ast.Constant):
        return literal(node.value)
    if isinstance(node, ast.List):
        args = [emit(v, env) for v in node.elts]
        require(all(t == INT for t, _ in args))
        return LIST, "([" + ",".join(s for _,s in args) + "] : List Int)"
    if isinstance(node, ast.UnaryOp):
        t, a = emit(node.operand, env)
        if isinstance(node.op, ast.Not) and t == BOOL:
            return BOOL, f"(!{a})"
        require(isinstance(node.op, ast.USub) and isinstance(node.operand, ast.Constant) and t == INT)
        return INT, f"(-{a})"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        require(node.func.id in FUNCTIONS and not node.keywords)
        types, ret, source = FUNCTIONS[node.func.id]
        args = [emit(v, env) for v in node.args]
        require(tuple(t for t,_ in args) == types)
        return ret, source.format(*(a for _,a in args))
    if isinstance(node, ast.IfExp):
        tc, cond = emit(node.test, env)
        t, a = emit(node.body, env)
        u, b = emit(node.orelse, env)
        require(tc == BOOL and t == u)
        return t, f"(if {cond} then {a} else {b})"
    if isinstance(node, ast.BoolOp):
        args = [emit(v, env) for v in node.values]
        require(all(t == BOOL for t,_ in args))
        op = " && " if isinstance(node.op, ast.And) else " || "
        return BOOL, "(" + op.join(a for _,a in args) + ")"
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        t, a = emit(node.left, env)
        u, b = emit(node.comparators[0], env)
        op = CMP.get(type(node.ops[0]))
        require(t == u and op and (op in ("=", "≠") or t == INT))
        return BOOL, f"(decide ({a} {op} {b}))"
    if isinstance(node, ast.BinOp):
        t, a = emit(node.left, env)
        u, b = emit(node.right, env)
        if t == u == LIST and isinstance(node.op, ast.Add):
            return LIST, f"({a} ++ {b})"
        op = {ast.Add:"+", ast.Sub:"-", ast.Mod:"%"}.get(type(node.op))
        require(t == u == INT and op)
        if op == "%":
            require(isinstance(node.right, ast.Constant) and node.right.value > 0)
        return INT, f"({a} {op} {b})"
    raise ValueError("unsupported syntax")


def expr(text, env, expected):
    require(type(text) is str and 0<len(text)<=2000)
    tree = ast.parse(text.strip(), mode="eval").body
    require(len(list(ast.walk(tree)))<500, "expression size")
    t, result = emit(tree, env)
    require(t == expected, "wrong result type")
    return result


HEADER = """import Lean
set_option autoImplicit false
set_option maxRecDepth 8192
set_option maxHeartbeats 4000000
set_option format.width 220
set_option linter.unusedVariables false
"""

# The VM proposes a result for each job. The generated theorem proves exactly
# that result by kernel reduction. A wrong proposal gives a compilation error.
CHECK = """
def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified
"""


def block(program, prop, traces, family="queue"):
    require(type(program) is dict and set(program)=={"init","step"}, "invalid program fields")
    init, step = program["init"], program["step"]
    require(type(init) is dict and type(step) is dict and 1 <= len(init) <= 8)
    require(all(type(k) is str and re.fullmatch("[a-z]{1,12}",k)
                and k not in FUNCTIONS and k not in ("out","x") for k in init))
    require(set(step)==set(init)|{"out"}, "incomplete step")
    require(type(traces) is dict and traces and family in ENCODE, "invalid family or traces")
    reset = expansion.INITIAL[family]["init"] if family in expansion.INITIAL else (
        {"q":[]} if family=="queue" else {"n":3})
    require(all(init.get(k)==v for k,v in reset.items()), "missing reset register")
    env, fields, values = {}, [], []
    for i,k in enumerate(sorted(init)):
        t, v = literal(init[k])
        env[k] = t,f"s.r{i}"
        fields.append(f"  r{i} : {t}")
        values.append(v)
    inv = expr(prop,env,BOOL)
    bindings = dict(env,x=(INT,"x"))
    updates = [expr(step[k],bindings,t) for k,(t,_) in env.items()]
    out = expr(step["out"],bindings,INT)
    trials = []
    for x,y in traces.items():
        require(type(x) is str and all(c in ENCODE[family] for c in x))
        require(type(y) is list and len(x)==len(y) and all(type(n) is int for n in y))
        trials.append(f"({[ENCODE[family][c] for c in x]}, {y})")
    code = ("structure State where\n" + "\n".join(fields)
            + "\ndef initial : State := ⟨" + ",".join(values) + "⟩"
            + "\ndef update (s : State) (x : Int) : State × Int :=\n  (⟨"
            + ",".join(updates) + "⟩, " + out + ")"
            + "\ndef invariant (s : State) : Bool := " + inv
            + "\ndef trials : List (List Int × List Int) := [\n" + ",\n".join(trials) + "]\n" + CHECK)
    key = "J" + sha256(code.encode()).hexdigest()[:20]
    return key, f"namespace {key}\n{code}\nend {key}\n"


def generate(jobs):
    """Source with one theorem per distinct job, suitable for standalone Lean."""
    return HEADER + "".join(dict(block(*j) for j in jobs).values())


def failure(reason):
    return dict(valid=False,predictions=False,invariant="unknown",counterexample=None,reason=reason)


def execute(blocks):
    source = HEADER + "".join(blocks.values())
    with TemporaryDirectory() as d:
        path = Path(d)/"Replay.lean"
        path.write_text(source)
        try:
            p = subprocess.run(["lean","-j1","-M2048",str(path)],cwd=PROJECT,
                               capture_output=True,text=True,timeout=120)
        except (OSError,subprocess.TimeoutExpired) as exc:
            return {k:failure(str(exc)) for k in blocks}
    if p.returncode:
        # A rare elaborator failure in one job must not invalidate its peers.
        if len(blocks)>1:
            items=list(blocks.items())
            n=len(items)//2
            return execute(dict(items[:n])) | execute(dict(items[n:]))
        return {k:failure((p.stdout+p.stderr)[-1500:]) for k in blocks}
    results={}
    for key,code in blocks.items():
        match = re.search(rf"^{key}\.verified : summary = \((true|false), (\d+), (\d+)\)$", p.stdout, re.M)
        if match is None or f"'{key}.verified' does not depend on any axioms" not in p.stdout:
            results[key]=failure("missing theorem or nonempty axioms: "+p.stdout[-500:])
            continue
        predictions,row,col = match.groups()
        results[key]=dict(valid=True,predictions=predictions=="true",
                      invariant="proved" if row=="0" else "refuted",
                      witness=(int(row),int(col)),source_sha256=sha256((HEADER+code).encode()).hexdigest())
    return results


def verify_batch(jobs):
    """Ordered jobs are (program, property, {test: outputs}, family='queue')."""
    jobs=list(jobs)
    outputs=[None]*len(jobs)
    blocks={}
    indices={}
    for i,job in enumerate(jobs):
        try:
            key,code=block(*job)
        except (SyntaxError, ValueError, RecursionError, TypeError, KeyError) as exc:
            outputs[i]=failure(str(exc))
            continue
        blocks[key]=code
        indices.setdefault(key,[]).append(i)
    keys=list(blocks)
    for start in range(0,len(keys),12):
        batch={k:blocks[k] for k in keys[start:start+12]}
        for k,r in execute(batch).items():
            for i in indices[k]:
                out=r.copy()
                row,col=out.pop("witness",(0,0))
                out["counterexample"]=list(jobs[i][2])[row-1][:col] if row else None
                outputs[i]=out
    return outputs


def verify(program, prop, traces, family="queue"):
    return verify_batch([(program,prop,traces,family)])[0]
