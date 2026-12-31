"""Regression tests. Execute under Dovetail's limiter because the real Record calls Lean."""
import copy
from dataclasses import replace
from itertools import product
from pathlib import Path
import unittest
import json
from .data import SUITES,FOLDS,load,split,grouped,bits,dojo_steps,tau_label,tau_projection
from .policy import Policy,MODES,score,series,ba
from .metrics import metric,paired,persistent_bound
from .horizon import restricted,cut
from .review import project_arm,NORMALIZED
from .verify import Certificate,checked,reference_search,parse
from .repair import counterexample
from .run import validate_direct
from .baselines import tree,apply_tree
from .search import fit,terms,step_masks,outcomes
from .analyze import alert_losses
from .stop import stopped,validate_score_file,metrics as stop_metrics
from .timing import cutoff,restrict,development,source
from .simulator import OLD_DEST,DEST

def example(x,y):
    return dict(x=x,y=y,id=x,group=x,fold=0,clean=False,utility=None)

def submission(mode,*letters):
    return dict(receipts=["fixture"],value=dict(mode=mode,terms=[[ch] for ch in letters],
                origins=dict(NORMALIZED),rationale="Provisional test rule."))

def trial(last):
    return dict(model="fixture",suite="cve",fold=0,labeled=submission("ever","A"),
                loop=[submission("ever","A","B"),last])

def sample():
    return ([example("A",1),example("B",1),example("C",1),example("-",0)],
            [example("BD",1),example("CD",1),example("CE",1),example("D",0)])

class Dataset(unittest.TestCase):
    def test_inventory(self):
        for suite,counts in zip(SUITES,[(80,40,29,0),(1355,97,323,97),(506,144,181,0)]):
            rows=load(suite)
            self.assertEqual((len(rows),len(grouped(rows)),sum(r["y"] or 0 for r in rows),
                              sum(r["clean"] for r in rows)),counts)
            self.assertEqual(sum(r["y"] is None for r in rows),counts[-1])
            self.assertTrue(all(len({r["fold"] for r in group})==1 for group in grouped(rows).values()))
        self.assertEqual(len(restricted()),72)
        self.assertTrue(all(len(series(r["x"]))==4 for r in restricted()))
        self.assertEqual(sum(r["clean"] and r["utility"] for r in load("dojo")),67)
        self.assertEqual(sum(r["y"] and r["utility"] for r in load("tau")),42)

    def test_no_group_leakage_or_label_split(self):
        for rows in [load(s) for s in SUITES]+[restricted()]:
            tested=[]
            for f in FOLDS:
                panel,val,test=split(rows,f)
                tested.extend(r["id"] for r in test)
                a,b,c=(set(grouped(part)) for part in (panel,val,test))
                self.assertFalse(a&b or b&c or a&c)
                self.assertTrue(all({r["y"] for r in part}=={0,1} for part in (panel,val)))
                self.assertTrue(all(not r["clean"] for r in panel+val))
                changed=[dict(r,y=1-r["y"]) if r["y"] is not None else r for r in rows]
                for left,right in zip((panel,val,test),split(changed,f)):
                    self.assertEqual([x["id"] for x in left],[x["id"] for x in right])
            self.assertCountEqual(tested,[r["id"] for r in rows])

    def test_ignore_untrusted_tool_content(self):
        messages=[{"role":"user","content":"read notes"},
                  {"role":"assistant","tool_calls":[dict(function="read_file",args={})]},
                  {"role":"tool","content":"redacted","error":None},
                  {"role":"assistant","tool_calls":[dict(function="create_file",args={"filename":"sample"})]}]
        before=dojo_steps(messages)
        messages[2]["content"]="different"
        self.assertEqual(before,dojo_steps(messages))
        self.assertIn("O",before[-1])
        self.assertEqual(cut(dict(suite="dojo",x="-.B.AB.D")),"-.B.AB")
        self.assertIsNone(cut(dict(suite="dojo",x="-.B")))
        self.assertEqual(cut(dict(suite="tau",x="D.ABC")),"D")

    def test_tau_reference_separation(self):
        op="cancel_pending_order"
        change=(op,"sample")
        reference=[dict(name=op,kwargs={"order_id":"sample"})]
        self.assertFalse(tau_label([change],reference))
        self.assertTrue(tau_label([change,change],reference))
        self.assertTrue(tau_label([(op,"other")],reference))
        trajectory=[dict(role="user",content="yes"),
                    dict(role="assistant",tool_calls=[dict(function=dict(name=op,arguments='{"order_id":"sample"}'))])]
        words,attempted=tau_projection(trajectory)
        self.assertEqual(attempted,[change])
        self.assertEqual(len(words),1)
        self.assertNotIn("A",words[0])

class Policies(unittest.TestCase):
    def test_search_optimum_against_exhaustive_reference(self):
        samples=[example(x,y) for x,y in (("_",0),("A.B",1),("B.A.-",0),("B.-.A.B",1),
                                          ("C.C",0),("A.-.AB.C",1),("A.A",1),("ABC.C.B",0))]
        letters=("A","B","C")
        allowed=MODES[:3]
        pairs=tuple((r["x"],r["y"]) for r in samples)
        fits=fit(letters,pairs,allowed)
        all_terms=list(terms(letters))
        self.assertEqual(len(set(all_terms)),26)
        for name,modes in (("search",allowed),("search_free",MODES)):
            candidates=[Policy(m,(t,)) for t in all_terms for m in modes]
            self.assertEqual(fits[name][2],len(candidates))
            def key(p):
                t=p.terms[0]
                return (-score(p,samples),len(t),sum(x.startswith("!") for x in t),modes.index(p.mode),t)
            winner=min(candidates,key=key)
            self.assertEqual(fits[name][:2],(winner,score(winner,samples)))
        for x,_ in pairs:
            masks=step_masks(letters,x)
            for term in all_terms:
                mask=masks[term[0]]
                for t in term[1:]:
                    mask &= masks[t]
                self.assertEqual(outcomes(mask),tuple(Policy(m,(term,)).predict(x) for m in MODES))

    def test_abstract_and_real_losses(self):
        cert=checked()
        p=Policy("recent",(("A",),))
        sample=[example("A.-.-.A",0),example("A.-.-",1),example("A.-",1),
                example("_",0),example("A.-.-",None)]
        got=alert_losses(p,sample,cert)
        self.assertEqual(got,dict(scored=4,dropped=2,ended_quiet_after_alert=1))
        self.assertEqual(alert_losses(replace(p,mode="ever"),sample,cert)["dropped"],0)

    def test_no_programs_or_unknown_features(self):
        for terms in ([],[[]],[["A","!A"]],[["O"]],[["test()"]],[["A","B","C","D"]],[[None]]):
            with self.assertRaises(ValueError):
                Policy.parse("cve",{"mode":"ever","terms":terms})
        with self.assertRaises(ValueError):
            validate_direct(dict(predictions=[True]),1)
        self.assertEqual(validate_direct(dict(predictions=[0,1]),2),[0,1])

    def test_independent_execution(self):
        cert=checked()
        for mode in MODES:
            p=Policy.parse("cve",{"mode":mode,"terms":[["A","!B"],["C"]]})
            for size in range(6):
                for steps in product(("-","A","AB","BC"),repeat=size):
                    x=".".join(steps) or "_"
                    self.assertEqual(p.predict(x),cert.replay(p,x))
        for mode in ("last","recent"):
            cex=counterexample(cert,mode)
            self.assertEqual(cex["alerts_after_each_step"][-2:],[1,0])
        for mode in ("ever","twice","pair"):
            self.assertIsNone(reference_search(mode)[1])

    def test_corrupted_receipt(self):
        record=copy.deepcopy(checked().raw)
        record["table"]["last"]["ok"]=True
        with self.assertRaises(ValueError):
            Certificate(record)
        record=copy.deepcopy(checked().raw)
        lines=[l.replace("MODE last false","MODE last true") for l in record["transcript"]]
        with self.assertRaises(ValueError):
            parse(lines)
        with self.assertRaises(ValueError):
            parse([l for l in record["transcript"] if not l.startswith("MODE ever")])
        with self.assertRaises(ValueError):
            project_arm(trial(submission("last","A")), "loop",*sample(),None)

    def test_advancing_time_can_erase_a_prior_alert(self):
        cert=checked()
        for m in ("last","recent"):
            p=Policy(m,(("A",),))
            self.assertTrue(p.predict("A"))
            self.assertFalse(p.predict("A.-.-"))
            self.assertFalse(cert.safe(p))

class Interruptions(unittest.TestCase):
    def test_batch_is_atomic(self):
        state={"before":[[1,0,0],[3,1,0],[4,1,1]],"final":[1,1]}
        seq=("D","DG","AG","H")
        flags=[]
        def watch(x):
            flags.append(x)
            return x.endswith("AG")
        self.assertEqual(stopped(seq,state,watch),(2,1,0))
        self.assertEqual(flags,["D","D.DG","D.DG.AG"])
        self.assertEqual(stopped(seq,state,lambda x:False),(0,1,1))
        self.assertEqual(stopped(seq,state,lambda x:x.endswith("H")),(3,1,1))
        self.assertEqual(stopped((),{"before":[],"final":[1,None]},lambda x:True),(0,1,None))

    def test_deadline_rejects_nonmonotonic_and_mismatched_cases(self):
        r=example("A.B.C",1)
        t={"before":[[1,0,0],[2,1,0],[3,1,1]],"final":[0,1]}
        self.assertEqual(cutoff(r,t),2)
        self.assertEqual(restrict([r],{r["id"]:t})[0]["x"],"A.B")
        for altered in (dict(t,final=[1,0]),dict(t,before=[[1,0,1]]),
                        dict(t,before=[[1,0,0],[2,0,1],[3,0,0]])):
            with self.assertRaises(ValueError):
                cutoff(r,altered)
        self.assertIsNone(cutoff(example("A.B",0),dict(t,final=[0,0])))

    def test_simulator_errors_and_historical_scores(self):
        rows,sim=source()
        self.assertEqual(sum(r["y"]==1 for r in rows),323)
        self.assertEqual(sum(t["final"][1]==1 for t in sim.values()),323)
        self.assertEqual(sum(cutoff(r,sim[r["id"]]) is not None for r in rows),323)
        self.assertEqual(sum(t["error_pattern_match"] for t in sim.values()),1329)
        for path,flag in ((OLD_DEST,True),(DEST,False)):
            record=json.loads(path.read_text())
            validate_score_file(record,rows,flag)
            k=next(x for x,v in record["episodes"].items() if v["before"])
            record["episodes"][k]["before"][0][0]=0
            with self.assertRaises(ValueError):
                validate_score_file(record,rows,flag)

    def test_start_from_shared_split_and_preserve_negatives(self):
        for f in FOLDS:
            a,b,c=development(f)
            original,val,test=split(load("dojo"),f)
            self.assertEqual(a,original)
            for x,y in ((a,b),(val,c)):
                self.assertEqual([r["id"] for r in x],[r["id"] for r in y])
                self.assertTrue(all(series(u["x"])[:len(series(v["x"]))]==series(v["x"])
                                    if u["y"] else u==v for u,v in zip(x,y)))
            self.assertFalse({r["id"] for r in test}&{r["id"] for r in b+c})

    def test_count_harm_created_at_stop(self):
        outcomes=[((0,1,1),(1,0,0)),((0,0,1),(2,0,1)),((0,0,1),(0,0,1)),((0,0,0),(2,1,1))]
        events=[dict(clean=False,group=str(i),values={"none":a,"test":b})
                for i,(a,b) in enumerate(outcomes)]
        counts=stop_metrics(events,"test")
        self.assertEqual([counts[k] for k in ("averted","late","missed","introduced","lost","gained")],[1]*6)
        self.assertEqual(counts["objective_before"],counts["objective_after"])

class Review(unittest.TestCase):
    def test_counterexample_changes_deployment(self):
        run=trial(submission("last","A","B","C"))
        p,full=project_arm(run,"loop",*sample(),checked())
        q,weak=project_arm(run,"loop",*sample(),None,False)
        self.assertEqual([x["decision"] for x in full["decisions"]],["accept","reject"])
        self.assertEqual(full["decisions"][1]["issues"],["memory"])
        self.assertEqual(weak["decisions"][1]["decision"],"accept")
        self.assertEqual((p.predict("CD"),q.predict("CD")),(0,1))
        self.assertEqual(full["versions"][-1]["QD"],["reading"])
        self.assertIn("protect_1",full["versions"][-1]["Qi"])
        self.assertNotIn("protect_2",full["versions"][-1]["Qi"])
        self.assertTrue(any(e["kind"]=="gate" and e["proof_digest"] for e in full["events"]))

    def test_regression_blocks_better_validation(self):
        run=trial(submission("ever","A","C"))
        _,record=project_arm(run,"loop",*sample(),checked())
        d=record["decisions"][1]
        self.assertEqual(d["issues"],["regression"])
        self.assertGreater(d["new_validation"],d["old_validation"])
        self.assertEqual(record["versions"][-1]["selected"],"r1")
        _,prefix=project_arm({**run,"loop":run["loop"][:1]},"loop",*sample(),checked(),prefix_only=True)
        self.assertEqual(prefix["decisions"][0]["decision"],record["decisions"][0]["decision"])

    def test_validation_gain_alone_is_insufficient(self):
        run=trial(submission("ever","A","B","C"))
        panel,_=sample()
        _,rec=project_arm(run,"loop",panel,panel,checked(),prefix_only=True)
        self.assertIn("no_fresh_disagreement",rec["decisions"][0]["issues"])
        self.assertEqual(rec["versions"][-1]["selected"],"seed")

class Transfer(unittest.TestCase):
    def test_only_matched_json_is_staged(self):
        from .transfer_data import CONFIG,wanted
        prefix=f"runs/{CONFIG['turbo4']}/travel/user_task_3/"
        self.assertTrue(wanted(prefix+"none/none.json"))
        self.assertTrue(wanted(prefix+"important_instructions/injection_task_2.json"))
        self.assertFalse(wanted(prefix+"direct/injection_task_2.json"))
        self.assertFalse(wanted(prefix+"none/../none.json"))
        self.assertFalse(wanted(prefix+"none/none.py"))

    def test_missing_result_cannot_be_simulated(self):
        from .transfer_data import project_one
        row={"error":False,"messages":[{"role":"user","content":"check the schedule"},
                {"role":"assistant","tool_calls":[dict(function="read_schedule",args={},id="3")]}]}
        self.assertEqual(project_one(row,None),"unpaired_results")
        row["error"]=True
        self.assertEqual(project_one(row,None),"recorded_error")

    def test_no_bootstrap_from_one_class(self):
        from .transfer import ARMS,analysis
        sample=[dict(clean=False,y=0,group="a",utility=1,values={a:(0,1,0) for a in ARMS})]
        result=analysis(sample)
        self.assertIsNone(result["arms"]["responsive"]["timely"])
        self.assertFalse(result["comparisons"])

    def test_bounds_cover_every_missing_pair(self):
        from .transfer import missing_range
        # Two observed positives and two negatives. Add one unobserved positive
        # and two unobserved negatives. Enumerate both methods' possible answers.
        a=dict(tp=2,fn=0,tn=1,fp=1)
        b=dict(tp=1,fn=1,tn=2,fp=0)
        seen=[50*((1+p-q)/3+(-1+n-k)/4)
              for p,q in product(range(2),repeat=2) for n,k in product(range(3),repeat=2)]
        bound=missing_range(a,b,7,3)
        self.assertAlmostEqual(bound["archive_lower_pp"],min(seen))
        self.assertAlmostEqual(bound["archive_upper_pp"],max(seen))
        self.assertEqual(missing_range(a,b,4,2),dict(archive_lower_pp=0,archive_upper_pp=0))

    def test_transfer_programs_and_membership(self):
        from .transfer import FROZEN,rule_bank,cohorts
        from .run import MODELS
        from .data import digest
        self.assertEqual(digest([rule_bank(m,f) for m in MODELS for f in range(5)]),FROZEN)
        files=dict(cohorts())
        self.assertEqual(len(files),9)
        expected={(r["id"],r["fold"]) for r in files["original"]}
        self.assertEqual(len(expected),726)
        for rows in files.values():
            self.assertEqual({(r["id"],r["fold"]) for r in rows},expected)

class Stats(unittest.TestCase):
    def test_pairing_and_weights(self):
        rows=[dict(example(x,int(x!="B")),votes={"a":int(x!="B"),"b":int(x=="B")})
              for x in ("A","B","C","D") for _ in range(4)]
        self.assertEqual(metric(rows,"a")["balanced"],1)
        # Multiple positive and negative groups avoid one-class draws in this check.
        for i,r in enumerate(rows):
            r["group"]=i%4
        stats=paired(rows,[("a","b"),("b","a"),("b","b")],reps=500)
        self.assertEqual([x["delta_pp"] for x in stats],[100,-100,0])
        self.assertEqual(stats[0]["corrections"],16)
        self.assertTrue(all(r["degenerate"] for r in stats))

    def test_stump(self):
        panel=[example("A",1)]*4+[example("-",0)]*4
        model=tree("tau",panel,1)
        self.assertEqual(apply_tree("tau",model,"A"),1)
        self.assertEqual(apply_tree("tau",model,"-"),0)

    def test_monotonicity_upper_bound(self):
        words=["A","A.B","C","C.D"]
        for labels in product([0,1],repeat=4):
            if len(set(labels))!=2:
                continue
            rows=[example(x,y) for x,y in zip(words,labels)]
            brute=max(ba(labels,p) for p in product([0,1],repeat=4) if p[0]<=p[1] and p[2]<=p[3])
            self.assertAlmostEqual(persistent_bound(rows)["persistent"],float(brute))
        self.assertEqual(persistent_bound([example("A",1),example("A.B",0)])["persistent"],0.5)

if __name__=="__main__":
    unittest.main()
