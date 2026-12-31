"""Finite counterexamples and paired positive controls from Appendices B–E."""
from itertools import product,combinations
from unittest import TestCase

from revision.finite_policy import examples, compare_domains, expansion, repair_costs
from revision.queue_crosscheck import run
from revision.record import Record, revision_costs
from revision.discovery import predictions


class PolicyComparisons(TestCase):
    def test_symmetry_costs_and_domain(self):
        facts=examples()
        self.assertEqual({k:(len(v["models"]),v["bits"]) for k,v in facts["symmetry"].items()},
                         dict(restore_a=(4,1),symmetry=(2,2),restore_all=(1,3),except_42=(1,3)))
        self.assertTrue(facts["uniform_to_label_dependent"]["pointwise"])
        self.assertFalse(facts["uniform_to_label_dependent"]["joint"])
        self.assertTrue(facts["erased_projection"]["joint"])
        self.assertFalse(facts["erased_projection"]["preservation"])
        self.assertTrue(facts["capacities"]["strict"])
        self.assertEqual(len(facts["capacities"]["added"]),52)
        for setting in facts["rankings"]:
            by_name={v["name"]:v for v in setting["revisions"]}
            self.assertEqual(by_name["refuse"]["cost"],2)
            if setting["protect_K"]:
                self.assertEqual(by_name["discard"]["status"],"inadmissible")
            else:
                self.assertEqual(by_name["discard"]["cost"],1+setting["penalty"])
                self.assertEqual(by_name["discard"]["lost"],{"item":["discard"]})

    def test_all_pairs_of_nonempty_binary_families(self):
        possible=list(product((True,False),repeat=2))
        families=[family for n in range(1,5) for family in combinations(possible,n)]
        def rows(family):
            return {i:dict(enumerate(row)) for i,row in enumerate(family)}
        n=0
        for old,new in product(families,repeat=2):
            r=compare_domains(rows(old),rows(new))
            self.assertEqual(r["joint"],set(new)<=set(old))
            self.assertEqual(r["pointwise"],all(set(yn)<=set(yo) for yn,yo in zip(zip(*new),zip(*old))))
            self.assertEqual(r["preservation"],r["joint"])
            n+=1
        self.assertEqual(n,225)

    def test_typed_observations_and_unrealized_models(self):
        for a,b in [(False,0),([True],[1]),({"x":True},{"x":1}),([0],(0,))]:
            self.assertIs(compare_domains({"a":{"w":a}},{"b":{"w":b}})["preservation"],False)
        for new in [{},{"x":{}},{"x":{"w":None}},{"x":{"w":1},"y":{"p":1}}]:
            self.assertIsNone(compare_domains({"a":{"w":0}},new)["preservation"])
        self.assertIsNone(compare_domains({"a":{"w":0}},{"b":{"w":1}},project=lambda _:0)["preservation"])
        self.assertIsNone(compare_domains({"a":{"w":0,"p":1}},{"b":{"w":0}},embed=lambda _:"w")["preservation"])

    def test_expansion_requires_good_observations_and_typed_exclusion(self):
        old={"a":{0:7}}
        new={"b":{0:7,1:3}}
        def check(**kw):
            args=dict(well_typed=lambda x:type(x) is int,excluded={1:4},guarantee=lambda x,y:y==3)
            return expansion(old,new,**{**args,**kw})["strict"]
        self.assertTrue(check())
        for opts in [dict(excluded={}),dict(excluded={True:4}),dict(excluded={1:None},well_typed=lambda _:True),
                     dict(guarantee=lambda *_:True),dict(excluded={1:3})]:
            self.assertIsNone(check(**opts))
        self.assertFalse(check(guarantee=lambda *_:False))
        new["b"]={0:(7,"bad"),1:(1,False)}
        self.assertIsNone(check(project=lambda z:z[0],protected={"n":(lambda n:n,lambda z:z[0])},
             well_typed=lambda y:type(y) is tuple and len(y)==2 and type(y[0]) is int and type(y[1]) is bool,
             excluded={1:(2,False)},guarantee=lambda x,y:y[0]<=x))

    def test_authority_and_unresolved_losses(self):
        def change(**clauses):
            return dict(withdrawn=[],qualified=[],models=dict(m=clauses))
        def evaluate(old,**alternatives):
            return {r["name"]:r for r in repair_costs(old,alternatives,protected=iter(["K"]),
                     authorized={},added=iter(["H"]),losses={"item":1},penalty=3)}
        old=dict(a=dict(K=True,item=True))
        result=evaluate(old,missing=change(K=True,H=True),broken=change(K=True,H=False,item=True),
                        lost=change(K=True,H=True,item=False),bad=change(K=False,H=True,item=True),
                        empty=dict(withdrawn=[],qualified=[],models={}))
        self.assertEqual(result["bad"]["status"],"inadmissible")
        self.assertEqual(result["broken"]["status"],"inadmissible")
        self.assertEqual(result["lost"]["lost"],{"item":["m"]})
        self.assertEqual(result["missing"]["status"],"unresolved")
        self.assertTrue(result["missing"]["feasible"])
        self.assertIsNone(result["empty"]["feasible"])
        self.assertNotIn("cost",result["missing"])
        forbidden=dict(b=dict(K=True,item=False))
        self.assertFalse(evaluate(forbidden,v=change(K=True,H=True,item=True))["v"]["previously_optional"])
        self.assertIn("item",evaluate({**old,**forbidden},v=change(K=True,H=True,item=True))["v"]["previously_optional"])
        for bad in [True,float("nan"),float("inf"),-1]:
            with self.assertRaises(ValueError):revision_costs({},[],{}, {},bad)

    def test_prediction_before_experiment(self):
        r=Record(None,"Appendix D")
        predictions(r)
        self.assertEqual(len(r.events),8)
        for event in r.events[2:]:
            self.assertLess(event["prediction"],event["seq"])
            self.assertTrue(event["matched"])
            k=event["k"]
            restores=event["policy"]=="always" or (event["policy"]=="guarded" and k==2)
            final=event["events"][-1]
            self.assertEqual(final["public"],list(range(1 if restores else 2,9+k)))
            self.assertEqual(final["response"],"ok" if restores else "fail")
            self.assertEqual(final["saved"],1 if event["policy"]=="guarded" and k==3 else None)

    def test_lean_transition_agreement(self):
        result=run()
        self.assertEqual((result["states"],result["reachable_in_S1"],result["max_shortest_path"]),(6141,6141,12))
        self.assertEqual(result["transitions_per_program"],24564)
        self.assertEqual({k:(v["public"],v["saved"]) for k,v in result["mismatches"].items()},
                         {"S0":(2048,2048),"S1":(0,0),"clear_control":(0,2048)})

    def test_expansion_binary_grid(self):
        for o0,o1,a0,a1,b0,b1,exclude in product((False,True),repeat=7):
            old={"o0":{0:o0},"o1":{0:o1}}
            new={"a":{0:a0,1:a1},"b":{0:b0,1:b1}}
            actual=expansion(old,new,guarantee=lambda x,y:y,well_typed=lambda y:type(y) is bool,
                             excluded={1:exclude})
            expected=False if not {a0,b0}<={o0,o1} else None if exclude else a1 and b1
            self.assertIs(actual["strict"],expected)
        self.assertIsNone(compare_domains(old,{None:{0:7,1:3}})["preservation"])

    def test_three_valued_price_grid(self):
        for a,b,h1,h2,c1,c2,v1,v2 in product((None,True,False),repeat=8):
            old={"a":dict(R=True,C=True,item=a),"b":dict(R=True,C=True,item=b)}
            change=dict(withdrawn=["R"],qualified=[],models=dict(m1=dict(H=h1,C=c1,item=v1),
                                                                 m2=dict(H=h2,C=c2,item=v2)))
            result=repair_costs(old,{"candidate":change},protected=iter(["C"]),added=iter(["H"]),
                                losses={"item":1},authorized={"R":2},penalty=3)[0]
            required=[h1,h2,c1,c2]
            newly_lost=a is b is True and False in (v1,v2)
            priceable=False in (a,b) or newly_lost or a is b is v1 is v2 is True
            status=("inadmissible" if False in required else
                    "admissible" if all(required) and priceable else "unresolved")
            self.assertEqual(result["status"],status)
            if status=="admissible":self.assertEqual(result["cost"],2+3*int(newly_lost))
            else:self.assertNotIn("cost",result)
