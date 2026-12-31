"""Acceptance and evidence regressions from the independent gate reviews."""
from copy import deepcopy
from dataclasses import replace
from itertools import permutations
import json
import unittest

from revision import discovery as d
from revision.acceptance import gate, Reason, Separation, decision_certificate, decide
from revision.gate_study import model_rows, SCOPE, BASE, ACTIVE, WITNESS
from revision.record import Record
from revision.queue_trace import trace_results
from revision.gate_crosscheck import run


class StrictAddition(unittest.TestCase):
    def setUp(self):
        self.rows=dict(keep=dict(q=True,p=True,trigger=True),forget=dict(q=True,p=False,trigger=True),
                       disable=dict(q=False,p=True,trigger=False))
        self.why=Reason("p","queue","declared assumption",("forget",),"Prefer restoration when feasible")
        self.plan=Separation("p","queue","keep","forget","original","experiment","restore","refuse")
        self.observed=dict(proposal="p",scope="queue",original="original",test="experiment",replay="matched",
                           observed=dict(keep="restore",forget="refuse"))

    def review(self,**changes):
        args=dict(rows=self.rows,protected=["q"],proposal="p",justification=self.why,
                  prediction=self.plan,scope="queue",outcomes=self.observed)
        return gate(**{**args,**changes})

    def test_strict_acceptance(self):
        for order in permutations(self.rows):
            result=self.review(rows={k:self.rows[k] for k in order},protected=iter(("q",)))
            self.assertEqual(result["active"],["q"])
            self.assertEqual(result["decision"],"accept")
            self.assertTrue(all(result["checks"].values()))
            self.assertEqual(result["positive"],["keep"])
            self.assertEqual(result["negative"],["forget"])

    def test_missing_evidence(self):
        for why in [None," ", "text",replace(self.why,reason="  "),replace(self.why,scope="smaller"),
                    replace(self.why,excluded=("disable",)),replace(self.why,proposal="q"),
                    replace(self.why,basis="majority")]:
            result=self.review(justification=why)
            self.assertEqual(result["decision"],"defer")
            self.assertFalse(result["checks"]["justification"])
        for plan in [None,"test",replace(self.plan,test="original"),replace(self.plan,proposal="q"),
                     replace(self.plan,negative="disable"),replace(self.plan,expect_negative="restore"),
                     replace(self.plan,scope="smaller")]:
            self.assertEqual(self.review(prediction=plan)["decision"],"defer")
        for outcomes in [None,dict(self.observed,replay="disputed"),dict(self.observed,scope="other"),
                         dict(self.observed,test="other"),dict(self.observed,observed={"keep":"restore"}),
                         dict(self.observed,observed={"keep":"refuse","forget":"restore"})]:
            self.assertEqual(self.review(outcomes=outcomes)["decision"],"defer")

    def test_whitespace_is_not_a_new_result(self):
        t=json.dumps(WITNESS)
        copy=json.dumps(WITNESS,separators=(",",":"))
        for plan in [replace(self.plan,test=t,original=copy),replace(self.plan,expect_negative="restore ")]:
            out=dict(self.observed,original=plan.original,test=plan.test,
                     observed=dict(keep="restore",forget=plan.expect_negative))
            self.assertFalse(self.review(prediction=plan,outcomes=out)["checks"]["productivity"])

    def test_partial_and_implied(self):
        self.assertEqual(self.review(rows={})["decision"],"defer")
        one=self.review(rows={"keep":self.rows["keep"]})
        self.assertEqual(one["classification"],"implied in table")
        self.assertEqual(one["decision"],"defer")
        for q,p,t in [(None,True,None),(True,None,False),(True,None,True),(True,False,None)]:
            rows={**self.rows,"maybe":dict(q=q,p=p,trigger=t)}
            result=self.review(rows=rows)
            self.assertEqual(result["decision"],"defer")
        for value in [1,0,"unknown",[],{}]:
            with self.assertRaises(ValueError):self.review(rows={"m":{"q":value}})
        self.assertEqual(decide({"m":(True,True,False)},False,False)["decision"],"reject")

    def test_record_reevaluates_and_cannot_drop_models(self):
        r=Record("Queue must support undo.","operator")
        r.claim("words","Queue must support undo.","stated","required","request",reason="quote")
        r.claim("q","Undo enabled","interpreted","required","reader",parents=["words"],
                reason="ordinary undo",scope="queue")
        r.claim("p","Delayed restoration","assumed","required","reader",reason="preference",scope="queue")
        self.assertTrue(r.initialize(["q"],self.rows,"start"))
        with self.assertRaises(ValueError):r.initialize(["q","p"],self.rows,"second initialization")
        with self.assertRaises(ValueError):r.emit("adoption",active=["q","p"])
        changed=dict(self.rows,disable=dict(self.rows["disable"],q=True))
        args=dict(justification=self.why,prediction=self.plan,outcomes=self.observed)
        for rows in [changed,{k:v for k,v in self.rows.items() if k!="disable"}]:
            self.assertFalse(r.adopt(["q","p"],rows,"change",**args))
        self.assertFalse(r.adopt(["q","p"],self.rows,"no support"))
        self.assertEqual(r.snapshot("v")["Qi"],["q"])
        self.assertTrue(r.adopt(["q","p"],self.rows,"change",**args))
        accepted=r.events[-1]
        self.assertEqual(r.events[accepted["review"]]["result"]["decision"],"accept")
        with self.assertRaises(ValueError):r.amend("unrelated","Use blue.","q","unrelated clause")
        r.amend("new_words","Undo is optional.","words","operator update")
        self.assertEqual(r.snapshot("v")["suspended"],["p"])
        self.assertEqual(r.snapshot("v",through=accepted["seq"])["Qi"],["q","p"])
        r.claim("q2","Optional undo","interpreted","required","reader",parents=["new_words"],
                scope="queue",reason="new reading")
        rows={m:dict(row,q2=True) for m,row in self.rows.items()}
        self.assertFalse(r.translate_amendment(["q2","p"],rows,"amended",prior="q"))
        self.assertTrue(r.translate_amendment(["q2"],rows,"amended",prior="q"))
        self.assertFalse(r.adopt(["q2","p"],rows,"reopen",**args))
        self.assertEqual(r.events[-1]["kind"],"reject")
        self.assertEqual(r.snapshot("v")["Qi"],["q2"])

    def test_forbidden_polarity(self):
        r=Record(None,"example")
        for k in ("q","p"):
            r.claim(k,k,"assumed","forbidden","reader",reason="test prohibition",scope="queue")
        rows={k:dict(q=not v["q"],p=not v["p"],trigger=v["trigger"]) for k,v in self.rows.items()}
        self.assertTrue(r.initialize(["q"],rows,"base"))
        self.assertTrue(r.adopt(["q","p"],rows,"new prohibition",justification=self.why,
                                prediction=self.plan,outcomes=self.observed))
        self.assertEqual(r.snapshot("v")["Qi"],["¬q","¬p"])

    def test_conflicting_retry_is_not_new_evidence(self):
        r=Record(None,"example")
        for key in ["p","q"]:
            r.claim(key,key,"assumed","required","reader",reason="test",scope="queue")
        rows=deepcopy(self.rows)
        rows["disable"]["q"]=True
        self.assertTrue(r.initialize(["q"],rows,"base"))
        def attempt():
            return r.adopt(["q","p"],rows,"retry",justification=self.why,
                           prediction=self.plan,outcomes=self.observed)
        self.assertFalse(attempt())
        self.assertEqual(r.events[-1]["kind"],"reject")
        rows["disable"]["trigger"]=True
        self.assertFalse(attempt())
        self.assertIn("conflicting",r.events[-1]["reason"])
        self.assertEqual(r.snapshot("v")["Qi"],["q"])

    def test_infeasible_retry_and_unknown_completion(self):
        for earlier in (False,None):
            r=Record(None,"example")
            for key in ["p","q"]:
                r.claim(key,key,"assumed","required","reader",reason="test",scope="queue")
            rows=deepcopy(self.rows)
            rows["keep"]["p"]=earlier
            self.assertTrue(r.initialize(["q"],rows,"base"))
            def attempt():
                return r.adopt(["q","p"],rows,"retry",justification=self.why,
                               prediction=self.plan,outcomes=self.observed)
            self.assertFalse(attempt())
            self.assertIn("no_joint_witness_in",r.events[-1])
            rows["keep"]["p"]=True
            self.assertEqual(attempt(),earlier is None)


class Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record=d.demo()
        cls.study=next(e for e in cls.record.events if e["kind"]=="gate_study")

    def test_three_model_families(self):
        e=self.study
        self.assertFalse(e["adopted"])
        self.assertEqual(e["decision"],"defer")
        self.assertLess(e["forecast"],e["test_result"])
        self.assertEqual(self.record.events[e["test_result"]]["observed"],
                         {"keep":"restore","forget":"refuse","immediateOnly":"refuse"})
        for table,s in e["assessments"].items():
            pair=table=="retainedPair"
            decisions=s["decisions"]
            self.assertEqual(decisions["as_requested"]["decision"],"defer")
            self.assertEqual(decisions["without_further_test"]["decision"],"defer")
            result=decisions["with_explicit_priority"]
            self.assertEqual(result["decision"],"defer" if pair else "accept")
            self.assertEqual(result["classification"],"implied in table" if pair else "strict in table")
            self.assertIn("QueueGate.Named",e["certificates"][result["certificate"]]["statement"])
            self.assertEqual(result["active"],list(BASE if table=="initial" else ACTIVE))
        state=self.record.snapshot("S1")
        self.assertEqual(state["judgements"]["overflow"]["model"],"refuted")
        self.assertFalse(state["judgements"]["delayed"]["active"])
        self.assertEqual(state["judgements"]["delayed"]["model"],"established")
        self.assertTrue(all(state["judgements"][k]["code"]=="open" for k in ACTIVE))
        self.assertTrue(self.record.events[-1]["replay_passed"])
        self.assertEqual(self.record.events[-1]["decision"],"defer")

    def test_swapping_model_names_or_changing_claim_and_domain(self):
        check=self.study["assessments"]["initial"]["decisions"]["as_requested"]
        for changes in [dict(proposal="retention"),dict(scope="small"),dict(active=["bound"]),
                        dict(facts=dict(zip(("forget","keep"),check["facts"].values())))]:
            with self.assertRaises(ValueError):
                decision_certificate("bad",{**check,**changes},"initial")

    def test_pinned_release(self):
        r=Record(d.REQUEST,"fixture")
        with self.assertRaises(ValueError):d.release(r,"S1",d.source(True))
        d.release(r,"S1",d.source(False))
        with self.assertRaises(ValueError):d.release(r,"S1",d.source(False))
        self.assertEqual(len([e for e in r.events if e["kind"]=="release"]),1)
        source=next(e for e in self.record.events if e["kind"]=="trace" and e["version"]=="S0"
                    and e["policy"]=="boundary")
        for registered,correct_digest in [(False,False),(True,False),(True,True)]:
            r=Record(d.REQUEST,"fixture")
            d.declare(r)
            if registered:d.release(r,"S1",d.source(False))
            fields={k:v for k,v in source.items() if k not in ("seq","kind","version")}
            if correct_digest:fields["source"]=d.digest(d.source(False))
            ref=r.emit("trace",version="S1",**fields)
            with self.assertRaises(ValueError):r.evidence("bound","S1","code","trace",False,ref)
            ref=r.emit("exhaustive",version="S1",scope=SCOPE,claim="push",target="code",value=True,
                       source=d.digest(d.source(True)),complete=True)
            with self.assertRaises(ValueError):r.evidence("push","S1","code","exhaustive",True,ref)
            self.assertEqual(r.snapshot("S1")["judgements"]["bound"]["code"],"open")

    def test_amending_multiple_obligations(self):
        r=deepcopy(self.record)
        r.amend("ops2","Elements may be inserted and removed.","operations","request edit")
        self.assertEqual(r.snapshot("S1")["awaiting_translation"],["ends","pop","push"])
        keys=[k for k in ACTIVE if k not in ("push","pop","ends")]
        rows=model_rows()
        for name in ("push","pop","ends"):
            r.claim(name+"2",r.claims[name]["text"],"interpreted","required","reader",scope=SCOPE,
                    reason="new interpretation",parents=["ops2"])
            keys.append(name+"2")
            for row in rows.values():row[name+"2"]=row[name]
            self.assertTrue(r.translate_amendment(keys,rows,"revised",prior=name))
        self.assertEqual(r.snapshot("S1")["awaiting_translation"],[])

    def test_checked_event_cannot_be_substituted(self):
        r=deepcopy(self.record)
        proof=next(e for e in r.events if e["kind"]=="proof" and e["claim"]=="bound")
        proof["statement"]="True"
        with self.assertRaises(ValueError):r.evidence("bound","S1","model","proof",True,proof["seq"])

    def test_typed_replay_and_nonvacuity(self):
        log=d.execute(d.fn(d.source(False)),[1,"P","U"])
        self.assertTrue(trace_results(log)["immediate"])
        log[1]["response"]="fail"
        self.assertFalse(trace_results(log)["pop"])
        self.assertNotIn("immediate",trace_results(log))
        self.assertNotIn("retention",trace_results(log))
        self.assertNotIn("delayed",trace_results(log))
        self.assertTrue(trace_results(d.execute(d.fn(d.source(False)),WITNESS))["delayed"])

    def test_conflict_and_code_promotion(self):
        conflict=next(e for e in self.record.events if e["kind"]=="conflict")
        self.assertEqual(conflict["theorem"],"QueueGate.joint_infeasible")
        self.assertEqual(conflict["decision"],"reject")
        state=self.record.snapshot("S1")
        self.assertEqual(state["judgements"]["restore"]["model"],"refuted")
        self.assertEqual(state["judgements"]["restore"]["code"],"refuted")
        self.assertEqual(state["judgements"]["restore"]["verdict"],"open")
        self.assertEqual(state["judgements"]["refusal"]["code"],"open")
        self.assertEqual(d.promotion(state,True,False)["decision"],"reject")
        self.assertEqual(d.promotion(self.record.snapshot("S0"),True,True)["decision"],"reject")
        # A hypothetical fully discharged snapshot still requires a license.
        for k in ACTIVE:state["judgements"][k]["verdict"]="met"
        self.assertEqual(d.promotion(state,False,True)["decision"],"defer")
        self.assertEqual(d.promotion(state,True,True)["decision"],"accept")

    def test_finite_review(self):
        review=d.finite_review()
        self.assertEqual(review["restriction"]["positive"],["retain"])
        self.assertEqual(review["restriction"]["negative"],["clear"])
        self.assertIsNone(review["models"]["forget"]["keep"])
        self.assertIsNone(review["models"]["always"]["trigger"])

    def test_differential_checks(self):
        actual=run()
        self.assertEqual(actual["ordered_lean_python"]["total"],81760)
        self.assertEqual(actual["completion_oracle_python"]["total"],125860)
