"""Finite, deterministic checks for Appendices B, C and E.

Each admitted model supplies a whole response function on its declared inputs.
An omitted input in only some rows is missing evidence. A visible refusal is
a real output. None denotes missing information, never a successful response.
These tools do not choose a projection, a guarantee, or a priority for the user.
"""
from itertools import permutations, product
from collections.abc import Mapping
from math import isfinite, log2


def _typed(x):
    """Equality on the declared observation language, with no Boolean coercion."""
    if type(x) in (str,int,bool):return type(x).__name__,x
    if type(x) in (list,tuple):return type(x).__name__,tuple(_typed(v) for v in x)
    if type(x) is dict:return "dict",frozenset((_typed(k),_typed(v)) for k,v in x.items())
    raise ValueError("unavailable or untyped observation")


def _identity(x):
    return x


def _domain(rows):
    if (not isinstance(rows,Mapping) or not rows or None in rows or
            any(not isinstance(row,dict) or not row for row in rows.values())):
        raise ValueError("missing models or empty domain")
    first=next(iter(rows.values()))
    inputs={_typed(w):w for w in first}
    if any({_typed(w) for w in row}!=set(inputs) for row in rows.values()):
        raise ValueError("partial response function")
    for row in rows.values():
        for y in row.values():_typed(y)
    return inputs


def compare_domains(old,new,*,embed=_identity,project=_identity,protected=None):
    """Test joint refinement and the observation map on supplied responses.

    A custom projection needs separately declared old/new readers for each
    protected observation. No guarantee about unseen outputs follows.
    """
    try:
        before,after=_domain(old),_domain(new)
        if protected is None and project is _identity:protected={"public":(_identity,_identity)}
        if not protected:raise ValueError("no named protected observations for the projection")
        images={_typed(embed(w)):w for w in before.values()}
        if len(images)!=len(before):raise ValueError("noninjective input mapping")
        lost=[x for key,x in images.items() if key not in after]
        added=[x for key,x in after.items() if key not in images]
        shared=[(x,after[key]) for key,x in images.items() if key in after]
        mismatch=[]
        projected={}
        for name,row in new.items():
            projected[name]={}
            for w,y in row.items():
                z=project(y)
                projected[name][w]=_typed(z)
                for field,(left,right) in protected.items():
                    if _typed(left(z))!=_typed(right(y)):
                        mismatch.append(dict(model=name,input=w,field=field))
        matches={name:[n for n,prior in old.items()
                       if all(row[w]==_typed(prior[x]) for x,w in shared)]
                 for name,row in projected.items()}
        pointwise=not lost and all(
            any(row[w]==_typed(prior[x]) for prior in old.values())
            for row in projected.values() for x,w in shared)
        joint=not lost and all(matches.values())
        return dict(lost=sorted(lost,key=repr),added=sorted(added,key=repr),counterparts=matches,
                    pointwise=pointwise,joint=joint,projection_losses=mismatch,
                    preservation=joint and not mismatch)
    except (TypeError,KeyError,ValueError,IndexError) as err:
        return dict(decision="defer",preservation=None,reason=str(err))


def expansion(old,new,*,guarantee,excluded,well_typed,**comparison):
    """A fresh attainable input and a typed excluded output at each new case."""
    result=compare_domains(old,new,**comparison)
    if result["preservation"] is not True:
        return dict(**result,strict=result["preservation"])
    try:
        if any(well_typed(y) is not True for row in new.values() for y in row.values()):
            raise ValueError("model supplies an ill-typed response")
        if not result["added"]:return dict(**result,strict=False)
        if not isinstance(excluded,Mapping):raise ValueError("missing excluded responses")
        outside={_typed(x):z for x,z in excluded.items()}
        for x in result["added"]:
            if _typed(x) not in outside:raise ValueError("no certificate of a meaningful gain")
            z=outside[_typed(x)]
            _typed(z)
            if well_typed(z) is not True:raise ValueError("excluded response is outside the interface")
            if guarantee(x,z) is not False:raise ValueError("no excluded response demonstrated")
            for name,row in new.items():
                g=guarantee(x,row[x])
                if g is False:return dict(**result,strict=False,counterexample=dict(input=x,model=name))
                if g is not True:raise ValueError("unresolved guarantee")
        return dict(**result,strict=True,realizer=next(iter(new)),
                    excluded=[(x,outside[_typed(x)]) for x in result["added"]])
    except (TypeError,KeyError,ValueError,IndexError) as err:
        return dict(**result,strict=None,reason=str(err))


def _weight(x,*,positive=False):
    return (type(x) is int or (type(x) is float and isfinite(x))) and (x>0 if positive else x>=0)


def repair_costs(old,revisions,*,protected,authorized,added,losses,penalty):
    """Appendix E for explicitly enumerated finite alternatives.

    Each revision lists the withdrawn clauses, their replacements, and all
    admitted model rows. Rows store clause truths and selected trace guarantees.
    A lost entailment requires a countermodel. Incomplete evidence is unpriced.
    """
    protected,added=frozenset(protected),frozenset(added)
    if (protected&set(authorized) or not all(_weight(v,positive=True) for v in authorized.values())
            or not all(_weight(v) for v in losses.values()) or not _weight(penalty)):
        raise ValueError("invalid withdrawal policy or cost")
    if not old or None in old or any(row.get(c) is not True for row in old.values()
                      for c in set(protected)|set(authorized)):
        raise ValueError("need a nonempty family of admissible old models")
    results=[]
    for name,change in revisions.items():
        drop=set(change["withdrawn"])
        models=change["models"]
        if None in models:raise ValueError("a model needs a non-null identifier")
        kept=(protected|set(authorized))-drop
        required=kept|set(change["qualified"])|added
        row=dict(name=name,withdrawn=sorted(drop),retained=sorted(kept),required=sorted(required))
        if not drop<=set(authorized):
            results.append(dict(**row,status="inadmissible",unauthorized=sorted(drop-set(authorized))))
            continue
        bad=[(m,c) for m,r in models.items() for c in sorted(required) if r.get(c) is False]
        if bad:
            results.append(dict(**row,status="inadmissible",violations=bad))
            continue
        unknown=[(m,c) for m,r in models.items() for c in sorted(required) if r.get(c) is not True]
        witness=next((m for m,r in models.items() if all(r.get(c) is True for c in required)),None)
        lost,optional,not_entailed={},{},{}
        for key in losses:
            prior=[m for m,r in old.items() if r.get(key) is False]
            if prior:
                not_entailed[key]=prior
                if any(r.get(key) is True for r in old.values()):optional[key]=prior
                continue
            if any(r.get(key) is not True for r in old.values()):
                unknown.append(("prior",key))
                continue
            witnesses=[m for m,r in models.items() if r.get(key) is False]
            if witnesses:lost[key]=witnesses
            elif any(r.get(key) is not True for r in models.values()):unknown.append(("revised",key))
        row.update(lost=lost,previously_optional=optional,not_entailed=not_entailed,
                   witness=witness,feasible=True if witness is not None else None)
        if not models or unknown:
            results.append(dict(**row,status="unresolved",missing=unknown))
            continue
        clause_cost=sum(authorized[k] for k in sorted(drop))
        loss=sum(losses[k] for k in lost)
        total=clause_cost+penalty*loss
        if not all(_weight(w) for w in (clause_cost,loss,total)):raise ValueError("nonfinite cost")
        results.append(dict(**row,status="admissible",loss=loss,clause_cost=clause_cost,cost=total))
    return sorted(results,key=lambda r:r.get("cost",float("inf")))


def examples():
    # The eight rows are distinct observable success functions, not source strings.
    labels=("a","b","42")
    all_policies={"".join(map(str,map(int,values))):dict(zip(labels,values))
                  for values in product((False,True),repeat=3)}
    def symmetric(row):
        return all(all(row[x]==row[y] for x,y in zip(labels,renamed)) for renamed in permutations(labels))
    uniform={k:r for k,r in all_policies.items() if symmetric(r)}
    rules={"restore_a":lambda r:r["a"],"symmetry":symmetric,
           "restore_all":lambda r:all(r.values()),
           "except_42":lambda r:r==dict(zip(labels,(True,True,False)))}
    scores={}
    for name,rule in rules.items():
        models=[k for k,r in all_policies.items() if rule(r)]
        scores[name]=dict(models=models,bits=log2(len(all_policies)/len(models)))
    # These are insert-only histories. The new response adds a success bit.
    old={"ten":{k:min(10,k) for k in range(13)}}
    new={"positive":{(c,k):(min(c,k),k<=c) for c in (1,2,9,10,11) for k in range(13)}}
    valid=lambda z:(type(z) is tuple and len(z)==2 and type(z[0]) is int and z[0]>=0 and type(z[1]) is bool)
    capacities=expansion(old,new,embed=lambda k:(10,k),project=lambda y:y[0],
            protected={"length":(_identity,lambda z:z[0])},well_typed=valid,
            excluded={w:(w[0]+1,False) for w in new["positive"]},guarantee=lambda x,y:y[0]<=x[0])
    erased=compare_domains({"before":{"old":True}},{"after":{"old":False,"new":False}},
                           project=lambda _:True,protected={"item retained":(_identity,_identity)})
    # Explicit hypotheses for the appendix's isolated comparison of two repairs.
    baseline=dict(C=True,I=True,immediate=True,K=True,R=True,item=True)
    refuse=dict(baseline,H=True,R=False,conditional_R=True)
    discard=dict(baseline,H=True,K=False,item=False,qualified_K=True)
    alternatives=dict(refuse=dict(withdrawn=["R"],qualified=["conditional_R"],models={"refusal":refuse}),
                      discard=dict(withdrawn=["K"],qualified=["qualified_K"],models={"discard":discard}))
    def candidates(penalty,protect_k):
        return repair_costs({"original":baseline},alternatives,protected=["C","I","immediate"]+
                        (["K"] if protect_k else []),authorized={"R":2} if protect_k else {"R":2,"K":1},
                        added=["H"],losses={"item":1},penalty=penalty)
    return dict(symmetry=scores,uniform_to_label_dependent=compare_domains(uniform,all_policies),
                erased_projection=erased,capacities=capacities,
                cost_assumptions=dict(initial=baseline,alternatives=alternatives),
                rankings=[dict(penalty=p,protect_K=k,revisions=candidates(p,k))
                          for k in (False,True) for p in (0.5,1,3)])
