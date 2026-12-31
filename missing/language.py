"""Typed expression interpreter. Model output never goes through eval or exec."""
import ast
import operator as op
import re
from missing.protocol import INITIAL,ENCODE

def drop(q,i):
    if i not in q:
        return q
    j=q.index(i)
    return q[:j]+q[j+1:]

FUN={
    "min":((int,int),int,min),"max":((int,int),int,max),
    "head":((list,),int,lambda a:a[0] if a else 0),
    "tail":((list,),list,lambda a:a[1:]),
    "low":((list,),int,lambda a:min(a,default=0)),
    "drop":((list,int),list,drop),"contains":((list,int),bool,lambda a,x:x in a),
    "count":((list,int),int,list.count),"len":((list,),int,len)}
COMPARE={ast.Eq:op.eq,ast.NotEq:op.ne,ast.Lt:op.lt,ast.LtE:op.le,ast.Gt:op.gt,ast.GtE:op.ge}

def require(ok,why):
    if not ok:
        raise ValueError(why)

def bounded(x):
    if type(x)==list:
        require(len(x)<=128,"list size")
    if type(x)==int:
        require(abs(x)<10**12,"integer size")
    return x

def compile_expr(text,env,expected):
    require(type(text)==str and 0<len(text)<=2000,"expression must be a short string")
    root=ast.parse(text.strip(),mode="eval").body
    require(len(list(ast.walk(root)))<500,"expression size")
    def build(t):
        if isinstance(t,ast.Name):
            require(t.id in env,"unknown variable "+t.id)
            return env[t.id],lambda v:v[t.id]
        if isinstance(t,ast.Constant) and type(t.value)==int:
            bounded(t.value)
            return int,lambda v:t.value
        if isinstance(t,ast.UnaryOp):
            a,f=build(t.operand)
            if isinstance(t.op,ast.Not) and a==bool:
                return bool,lambda v:not f(v)
            if isinstance(t.op,ast.USub) and isinstance(t.operand,ast.Constant) and a==int:
                return int,lambda v:-f(v)
        if isinstance(t,ast.List):
            parts=[build(z) for z in t.elts]
            require(all(a==int for a,_ in parts),"integer lists only")
            return list,lambda v:bounded([f(v) for _,f in parts])
        if isinstance(t,ast.Call) and isinstance(t.func,ast.Name) and t.func.id in FUN:
            args,result,fn=FUN[t.func.id]
            parts=[build(z) for z in t.args]
            require(not t.keywords and tuple(a for a,_ in parts)==args,"bad arguments to "+t.func.id)
            return result,lambda v:fn(*(f(v) for _,f in parts))
        if isinstance(t,ast.BinOp):
            a,f=build(t.left)
            b,g=build(t.right)
            if a==b and a in (int,list) and isinstance(t.op,ast.Add):
                return a,lambda v:bounded(f(v)+g(v))
            if a==b==int and isinstance(t.op,ast.Sub):
                return int,lambda v:bounded(f(v)-g(v))
            if a==b==int and isinstance(t.op,ast.Mod) and isinstance(t.right,ast.Constant) and t.right.value>0:
                return int,lambda v:f(v)%g(v)
        if isinstance(t,ast.Compare) and len(t.ops)==1:
            a,f=build(t.left)
            b,g=build(t.comparators[0])
            fn=COMPARE.get(type(t.ops[0]))
            require(fn and a==b and (a==int or fn in (op.eq,op.ne)),"comparison types")
            return bool,lambda v:fn(f(v),g(v))
        if isinstance(t,ast.BoolOp):
            parts=[build(z) for z in t.values]
            require(all(a==bool for a,_ in parts),"explicit boolean conditions required")
            fn=all if isinstance(t.op,ast.And) else any
            return bool,lambda v:fn(f(v) for _,f in parts)
        if isinstance(t,ast.IfExp):
            cond,test=build(t.test)
            a,f=build(t.body)
            b,g=build(t.orelse)
            require(cond==bool and a==b,"conditional types")
            return a,lambda v:f(v) if test(v) else g(v)
        raise ValueError("unsupported operation: "+ast.dump(t)[:100])
    actual,fn=build(root)
    require(expected==actual,"expected "+expected.__name__)
    return fn

class Machine:
    def __init__(self,family,program,prop=None):
        require(type(program)==dict and set(program)=={"init","step"},"program fields")
        self.encoding=ENCODE[family]
        self.init=program["init"]
        step=program["step"]
        require(type(self.init)==type(step)==dict and len(self.init)<=8 and
                set(step)==set(self.init)|{"out"},"step keys")
        for k,v in INITIAL[family]["init"].items():
            require(self.init.get(k)==v,"initial register "+k)
        types={}
        for name,value in self.init.items():
            require(re.fullmatch("[a-z]{1,12}",name) and name not in FUN and name not in ("out","x"),"register name")
            require(type(value)==int or (type(value)==list and all(type(i)==int for i in value)),"register type")
            bounded(value)
            if isinstance(value,list):
                for i in value: bounded(i)
            types[name]=type(value)
        self.step={k:compile_expr(v,dict(types,x=int),types.get(k,int)) for k,v in step.items()}
        self.prop=compile_expr(prop,types,bool) if prop is not None else None

    def trace(self,test):
        state=self.init
        out=[]
        bad="" if self.prop and not self.prop(state) else None
        for i,symbol in enumerate(test):
            v=dict(state,x=self.encoding[symbol])
            state={k:f(v) for k,f in self.step.items()}
            out.append(state.pop("out"))
            if self.prop and bad is None and not self.prop(state):
                bad=test[:i+1]
        return out,bad

    def __call__(self,test):
        return self.trace(test)[0]
