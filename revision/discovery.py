"""Reproduce the proposal's queue record and replay the existing independent reports."""
from pathlib import Path
from itertools import combinations, product
from collections import Counter
import hashlib
import json

from revision.record import Record, relation, gate
from revision.trial import cases, fn, program, replay, shortest
from revision.gate import policies, gate as violations, refusal_review
from revision.certificates import certify, HERE as CONTRACT_ROOT
from revision.gate_study import (SCOPE, REQUEST, BUG, ACTIVE, declare, initialize, exercise, check_bindings, check_release)
from revision.check import start
from revision.queue_trace import execute, trace_results, _same

HERE=Path(__file__).parent

def digest(src):
    return hashlib.sha256(src.encode()).hexdigest()

def archived_source(old):
    return program(cases[0],False,old).replace("a in ('A','B')","type(a) is int and a>0").replace("==2","==10")

def source(old):
    src=archived_source(old)
    return src[:src.index("    if a=='E'")]+src[src.index("    if a=='U'"):]

def release(rec,version,src):
    if any(e["kind"]=="evidence" and e["version"]==version for e in rec.events):
        raise ValueError("cannot register a release against preexisting evidence")
    candidate=dict(version=version,scope=SCOPE,source=src,digest=digest(src),initial=[[],None],
                   deterministic=True,observations=["public","response"],internal=["saved"])
    check_release(rec,version,candidate)
    return rec._append("release",**candidate)

def trace(rec,version,src,actions,policy):
    check_bindings(rec)
    if check_release(rec,version)["source"]!=src:raise ValueError("unknown release")
    events=execute(fn(src),actions)
    matched=_same(events,execute(fn(src),actions))
    results=trace_results(events)
    ref=rec.emit("trace",version=version,scope=SCOPE,initial=[[],None],policy=policy,
                 inputs=actions,events=events,source=digest(src),results=results,
                 claim_revisions={k:rec.claims[k]["seq"] for k in results},
                 replay="matched" if matched else "disputed")
    if matched:
        for k,value in results.items():rec.evidence(k,version,"code","trace",value,ref)
    return events

def check_lean(rec,old,new):
    """Check specialized export types before linking them to the frozen queue claims."""
    check_bindings(rec)
    for events,original in ((old,True),(new,False)):
        v=check_release(rec,"S0" if original else "S1")
        if (v["source"]!=source(original) or not _same(events,execute(fn(v["source"]),BUG)) or
                not all(type(e["public"]) is list and
                        all(type(x) is int and x>0 for x in e["public"]) for e in events)):
            raise ValueError("unexpected recorded queue trace")
    # Extra exports connect the fixed model to the particular recorded claims.
    certificates=[
        ("S0","data","last11","recordedSize",
         f"({old[-1]['public']} : List Nat).length = 11", "by decide",
         ["last recorded contents of original example"]),
        ("S1","model","bound","checkedBound",
         "∀ w : List Action, ∀ o ∈ run 10 false ([], none) w, o.1.length ≤ 10",
         "fun w => capacityRun 10 false ([], none) w (by decide)",
         ["empty reset","all finite model histories","retain on refusal","visible length"]),
        ("S1","model","retention","checkedRetention",
         "∀ (s : State) (x : Nat), (step 10 false s (.push x)).1.2 = s.2",
         "fun s x => retained 10 false s x",
         ["all model states and inserted natural numbers","internal saved record"]),
        ("S1","model","same_contents","repairedReplay",
         "(run 10 false ([], none) (((List.range 10).map fun i => Action.push (i+1)) ++ "
         "[.pop, .push 11, .undo])).map Prod.fst = "+repr([e["public"] for e in new]),
         "by decide",["empty reset","fixed example input","contents only"]),
        ("S1","model","overflow","checkedNoOverflow",
         "¬ ∃ w : List Action, ∃ o ∈ run 10 false ([], none) w, o.1.length > 10",
         "by intro h; obtain ⟨w,o,ho,hgt⟩ := h; exact Nat.not_lt_of_ge (checkedBound w o ho) hgt",
         ["empty reset","all finite model histories","retain on refusal","visible length"]),
        ("S1","model","push","checkedPush",
         "∀ (s : QueueScope.Memory) (y : Nat), s.1.1.length < 10 → "
         "((QueueScope.lift false) s (.push y)).1.1.1 = s.1.1 ++ [y] ∧ "
         "((QueueScope.lift false) s (.push y)).2 = .ok",
         "QueueScope.keepActive.1.2.1",["valid model state with space","insert natural number"]),
        ("S1","model","pop","checkedPop",
         "∀ (x : Nat) (xs : List Nat) (h : Option Nat) (b : Bool), xs.length < 10 → "
         "let p := (QueueScope.lift false) ((x::xs,h),b) .pop; p.1.1 = (xs,some x) ∧ p.2 = .item x",
         "QueueScope.keepActive.1.2.2.1",["valid nonempty model state","save and return front"]),
        ("S1","model","immediate","checkedImmediate",
         "∀ (x : Nat) (xs : List Nat) (h : Option Nat) (b : Bool), xs.length < 10 → "
         "let u := (QueueScope.lift false) ((QueueScope.lift false) ((x::xs,h),b) .pop).1 .undo; "
         "u.1.1.1 = x::xs ∧ u.2 = .ok",
         "QueueScope.keepActive.1.2.2.2.1",["valid nonempty model state","undo directly after pop"]),
        ("S1","model","ends","checkedEnds","QueueScope.Ends (QueueScope.lift false)",
         "QueueScope.keepActive.1.2.2.2.2",["full push or empty pop","public contents and failure"]),
        ("S1","model","delayed","checkedDelayed","QueueScope.Delayed (QueueScope.lift false)",
         "QueueScope.keepDelayed",["one fresh insertion after pop","space remains","conditional restoration"]),
        ("S1","model","restore","checkedNotRestore","¬ QueueGate.Restore (QueueScope.lift false)",
         "QueueGate.conditionalNotRestore",["valid model state","one saved item","membership of its value"]),
        ("S1","model","keep_items","checkedKeeps","QueueGate.Keeps (QueueScope.lift false)",
         "QueueGate.conditionalKeeps",["valid model state","membership of every prior value"]),
        ("S1","model","refusal","checkedRefusal","QueueGate.Refusal (QueueScope.lift false)",
         "QueueGate.refusalKeeps",["all failed undo responses","internal saved record"]),
    ]
    bindings={name:dict(claim=k,version=v,value=k not in ("overflow","restore"),statement=stmt,target=t,premises=premises)
              for v,t,k,name,stmt,_,premises in certificates}
    if bindings!=json.loads((CONTRACT_ROOT/"gate_contracts.json").read_text())["claim_exports"]:
        raise ValueError("unreviewed theorem-to-claim binding")
    bundle=certify([(name,statement,proof) for _,_,_,name,statement,proof,_ in certificates],
                   undo_root=HERE)
    definitions=rec._append("definitions",**bundle)
    for v,target,key,name,_,_,premises in certificates:
        value=bindings[name]["value"]
        ref=rec._checked_proof(definitions,version=v,scope=SCOPE,claim=key,theorem=name,
                               value=value,target=target,premises=premises)
        rec.evidence(key,v,target,"proof",value,ref)

def promotion(snapshot,licensed,replay_passed):
    """Appendix A, for code changes. Replayed tests alone cannot discharge a proof."""
    if type(licensed) is not bool or type(replay_passed) is not bool:
        raise ValueError("need explicit review outcomes")
    pending=[k for k in ACTIVE if snapshot["judgements"][k]["verdict"]!="met"]
    failures=[k for k in pending if snapshot["judgements"][k]["verdict"]=="violation"]
    current=["¬overflow" if k=="overflow" else k for k in ACTIVE]
    changed=snapshot["Qi"]!=current or snapshot["awaiting_translation"] or snapshot["suspended"]
    if not replay_passed or failures:
        verdict,reason="reject","failed replay or protected guarantee"
    elif not licensed or changed:
        verdict,reason="defer","missing license or changed obligations"
    elif pending:
        verdict,reason="defer","no general proof connecting model to code"
    else:
        verdict,reason="accept","licensed, replayed and revalidated for this release"
    return dict(decision=verdict,reason=reason,obligations=pending,violations=failures,
                licensed=licensed,replay_passed=replay_passed)

def demo():
    r=Record(REQUEST,"Automated Specification Discovery p.1, example request")
    release(r,"S0",source(True))
    declare(r)
    r.claim("combined","Capacity and insertion retention hold together","derived","undetermined","reconciler",
            parents=["bound","retention"],reason="conjunction, pending verification",scope=SCOPE)
    observation=len(r.events)
    trace(r,"S0",source(True),[1,"P",2],"initial default evidence")
    initialize(r,observation,HERE)
    runs=[BUG,[1,"P","U"],[1,"P",2,"U"],[1,"P",2,3,"U"],["P"],["U"],[1,"P",2],
          list(range(1,10))+["P",10,"U"],list(range(1,12))]
    for v,old in [("S0",True),("S1",False)]:
        src=source(old)
        if not old:release(r,v,src)
        r.emit("snapshot",**r.snapshot(v))
        results=[trace(r,v,src,w,"boundary" if w==BUG else "control") for w in runs]
        r.emit("snapshot",**r.snapshot(v))
        if old:
            first,controls=results[0],results[1:]
            old_claim=r.snapshot(v)["judgements"]["bound"]
            licensed=old_claim["active"] and old_claim["verdict"]=="violation"
            revision=r.emit("revision",from_version="S0",to_version="S1",license="bound",cause="overflow",
                   licensed=licensed,evidence=old_claim["evidence"]["code"],
                   alternatives=["clear","retain"],change="refuse undo at capacity, retain record provisionally",
                   status="candidate",residual=["code correspondence","preference on refusal"])
        else:
            check_lean(r,first,results[0])
            definitions=next(e for e in reversed(r.events) if e["kind"]=="definitions")
            r.emit("conflict",decision="reject",scope=SCOPE,proposal=["restore","keep_items"],
                   active=list(ACTIVE),theorem="QueueGate.joint_infeasible",bundle=definitions["seq"],
                   reason="inconsistent with the active specification on a reachable full queue",
                   consequence="reopen a revisable premise before reconsidering the joint proposal",
                   retained=True,code_transfer="none")
            exercise(r,src,HERE)
            snapshot=r.snapshot(v)
            r.emit("snapshot",**snapshot)
            boundary=results[0][-1]
            replay_passed=(_same(controls,results[1:]) and _same(first[:-1],results[0][:-1]) and
                           boundary["response"]=="fail" and _same(boundary["public"],first[-2]["public"])
                           and len(boundary["public"])==10 and _same(boundary["saved"],1))
            r.emit("decision",change="promote S1",revision=revision,controls=len(controls),
                   **promotion(snapshot,licensed,replay_passed))
    return r

def finite_review():
    rows={}
    traces={}
    protected=["bound","insert","pop","immediate","spare","preserve"]
    for name,f in policies(cases[0]).items():
        bad=violations(f)
        review=refusal_review(f)
        traces[name]=dict(witness=review["witness"],counterexample=review["counterexample"],violations=bad)
        complete="bound" not in bad and "invalid" not in bad
        rows[name]=dict(bound=None if "invalid" in bad else "bound" not in bad,
                        trigger=review["trigger"],keep=review["keep"],
                        **{k:(k not in bad if complete else None) for k in protected[1:]})
    scope="six policies, capacity two, interface 0"
    return dict(scope=scope,models=rows,traces=traces,
                relations={a+"/"+b:relation(rows,a,b) for a,b in combinations(protected+["keep"],2)},
                restriction=gate(rows,protected,"keep",None,None,scope=scope),
                unresolved="No user preference. Internal difference only on this interface.")

def audit_replay():
    # Keep the actual request and report contents isolated from the PDF's ten-item example.
    results=json.loads((HERE/"results.json").read_text())
    from missing import gateway
    if len(results)!=24 or {(r["model"],r["case"]) for r in results}!=set(product(gateway.MODELS,range(8))):
        raise ValueError("incomplete audit grid")
    reports=[]
    for row in results:
        i=row["case"]
        c=cases[i]
        for mode in ("old","new","reset","history"):
            entry=row[mode]
            key=entry["key"]
            cache=json.loads((HERE/"cache"/row["model"]/(key+".json")).read_text())
            if (cache["model"]!=row["model"] or
                digest(json.dumps([cache["model"],cache["messages"],cache["limit"]]))!=key):
                raise ValueError("cache metadata mismatch")
            data=json.loads(cache["messages"][1]["content"])
            field="word" if mode in ("old","new") else "answer"
            if gateway.parse(cache["raw"])["word"]!=entry[field]:
                raise ValueError("submitted word differs from cached response")
            if field=="answer" and data.get("executed","")!=("APABU" if mode=="history" else ""):
                raise ValueError("starting context mismatch")
            record=dict(case=i,author=row["model"],mode=mode,key=key,visible=list(data),
                        raw=cache["raw"],request=data.get("request"))
            if mode in ("old","new"):
                src=data["code"]
                if src!=program(c,False,mode=="old"):raise ValueError("unexpected audit source")
                word=entry["word"]
                events=execute(fn(src),word)
                record.update(version=digest(src),word=word,events=events,
                              clause="capacity two",origin="stated",role="required",
                              predicate=dict(text="length ≤ 2 after each action",origin="interpreted",
                                  role="required",status="refuted" if any(len(e["public"])>2 for e in events)
                                  else "support_only"))
                assert record["clause"] in data["request"]
                if mode=="old":
                    record["recheck_on_repair"]=execute(fn(program(c,False)),word)
            else:
                left,right=program(c,False),program(c,True)
                if data["left"]!=left or data["right"]!=right:raise ValueError("unexpected comparison source")
                f,g=fn(left),fn(right)
                w=entry["answer"]
                prefix=data.get("executed","")
                s,l=replay(f,start,prefix)
                t,r=replay(g,start,prefix)
                assert l==r
                best=shortest(f,g,s,t)
                assert best==entry["truth"]
                record.update(prefix=prefix,answer=w,shortest=best,scope="specified starting pair",
                              origin="assumed",role="undetermined",equivalent=best is None)
                if w!="NONE":
                    assert set(w)<=set("ABPEQU")
                    record.update(left=execute(f,prefix+w),right=execute(g,prefix+w))
                    assert (replay(f,s,w)[1]!=replay(g,t,w)[1])==entry["valid"]
            reports.append(record)
    return reports

def predictions(r):
    # Appendix D. Record all predictions before observing any of their outcomes.
    variants={"forget":source(False).replace("q+(a,),h","q+(a,),None"),
              "guarded":source(False),"always":source(True)}
    expected={"forget":["refuse","refuse"],"guarded":["restore","refuse"],
              "always":["restore","overflow"]}
    ref=r.emit("prediction",premises=["retention for guarded and always","one saved item","preserve current items"],
               theorem="boundary",initial_size=8,insertions=[2,3],alternatives=expected)
    for name,src in variants.items():
        for j,k in enumerate([2,3]):
            word=list(range(1,9))+["P"]+list(range(9,9+k))+["U"]
            events=execute(fn(src),word)
            last=events[-1]
            outcome="overflow" if len(last["public"])>10 else "restore" if last["response"]=="ok" else "refuse"
            r.emit("prediction_result",prediction=ref,policy=name,k=k,source=src,inputs=word,
                   events=events,outcome=outcome,matched=outcome==expected[name][j])

def explore():
    """Equal visible prefixes, different continuations and all shortest overflow witnesses."""
    f=fn(program(cases[0],False,True))
    groups={}
    collisions={}
    minimal=[]
    for n in range(6):
        for w in map("".join,product("ABPEQU",repeat=n)):
            (q,h),obs=replay(f,start,w)
            if len(q)>2:
                minimal.append(w)
                continue
            probe=replay(f,(q,h),"U")[1]
            for label,summary in [("contents",q),("contents_and_flag",(q,h is not None))]:
                other,prior=groups.setdefault((label,summary),(w,probe))
                if prior!=probe and label not in collisions:
                    collisions[label]=dict(histories=[other,w],summary=summary,probe="U",
                                            observations=[prior,probe])
        if minimal:break
    def interaction(w):
        # Exclude initial insertions and queries from rule counts.
        return sorted({"insert" if a in "AB" else a for a in w[w.index("P"):] if a!="Q"})
    return dict(scope="case 0, unguarded, reset, all ABPEQU histories through first overflow depth",
                collisions=collisions,shortest=minimal,rule_sets=[interaction(w) for w in minimal],
                interaction_dependent=bool(minimal) and all(len(interaction(w))>=2 for w in minimal))

def coverage():
    f=fn(program(cases[0],False))
    def tags(word,split):
        q,h=replay(f,start,word[:-1])[0]
        return (word[-1],len(q),bool(h) if split else None)
    pool=["".join(w) for n in range(1,6) for w in product("ABPEQU",repeat=n)]
    prior=[]
    rounds=[]
    for split in (False,True):
        targets=list(product("ABPEQU",range(3),(False,True) if split else (None,)))
        hits=Counter(tags(w,split) for w in prior)
        # One distinct input per target. Give double weight to full-queue undo.
        weights={t:2 if t[:2]==("U",2) else 1 for t in targets}
        chosen=[]
        for _ in range(12):
            w=max((w for w in pool if w not in prior),
                  key=lambda w:weights[tags(w,split)] if not hits[tags(w,split)] else 0)
            hits[tags(w,split)]+=1
            prior.append(w)
            chosen.append(w)
        extra=next(w for w in reversed(pool) if w not in prior)
        prior.append(extra)
        hits[tags(extra,split)]+=1
        rounds.append(dict(split_by_history=split,greedy=chosen,exploration=extra,
                           observed=[execute(f,w) for w in chosen+[extra]],
                           score=sum(weights[t] for t in targets if hits[t])/sum(weights.values()),
                           unvisited=[t for t in targets if not hits[t]],proved_unreachable=[]))
    return rounds

def compare_interfaces():
    choices=[]
    for i,c in enumerate(cases):
        f,g=[fn(program(c,clear)) for clear in (False,True)]
        test=shortest(f,g,start,start)
        choices.append(dict(case=i,default="retain",alternatives=["retain","clear"],
                            witness=test,public_effect="distinguishable" if test else "equivalent",
                            reason="paired search from reset",sample_split=None))
    return dict(choices=sorted(choices,key=lambda e:e["witness"] is None),
                scope="capacity two, ordered responses and contents, no preference inferred")

def build(path):
    path.mkdir(parents=True,exist_ok=False)
    r=demo()
    predictions(r)
    r.emit("finite_review",**finite_review())
    r.emit("proof_index",scopes={
        "Acceptance.accept_sound":"sound and covering table, reachable trigger and two external policy premises",
        "QueueScope.activeExtension":"all typed machines at ten, including provisional insertion retention",
        "QueueGate.pair_consequence":"two policies after requiring saved-item retention",
        "QueueGate.extended_covered":"three policies at ten with retention in the baseline",
        "QueueGate.joint_infeasible":"the reachable full queue excludes combined restoration and retention of every value",
        "Transfer.universal_to_code":"requires inclusion of projected program histories in the model",
        "Transfer.existential_to_code":"requires realizability of the relevant model witness",
        "Refinement.joint_preserves_observations":"one old counterpart per new model and a faithful projection",
        "queueExtension":"immediate and delayed contracts for two insertion policies",
        "forget_example":"concrete insertion model, capacity three",
        "boundary":"natural-number occupancy under the stated length assumptions",
        "noLosslessUndoAtBoundary":"arithmetic when insertions fill the final slot",
        "fiveRuleConflict":"arbitrary insertion and undo functions given a full distinct queue and a fresh item",
        "equivalent":"two model refusal policies with identical failures and length-only query"},
        transfer="none")
    r.emit("policy_comparison",**compare_interfaces())
    from revision.finite_policy import examples
    r.emit("policy_examples",premises="Appendices B, C and E. Declared finite examples and illustrative preferences.",
           **examples())
    r.emit("analysis",**explore())
    r.emit("coverage",planning="known simulator with oracle access to all candidate prefixes",rounds=coverage())
    reports=audit_replay()
    r.emit("archive",reports=len(reports),scope="separate two-item benchmark",file="reports.jsonl")
    r.save(path/"history.jsonl")
    (path/"reports.jsonl").write_text("".join(json.dumps(row)+"\n" for row in reports))
    summary=dict(versions=[r.snapshot(v) for v in ("S0","S1")],reports=len(reports),
                 gate=next(e["assessments"] for e in r.events if e["kind"]=="gate_study"),
                 conflict=next(e for e in r.events if e["kind"]=="conflict"),
                 promotion=next(e for e in r.events if e["kind"]=="decision"),
                 predictions=[e["matched"] for e in r.events if e["kind"]=="prediction_result"],
                 open_choices=[dict(id="refusal",default="retain",alternatives=["clear","retain"],
                    public_difference="none under case 0",reason="no preference supplied"),
                    dict(id="delayed",default="restore with space",alternatives=["immediate only","restore with space"],
                    reason="strict with the eligibility variant, no stated priority")])
    (path/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("directory",type=Path)
    build(parser.parse_args().directory)
