from unittest import TestCase
from tempfile import TemporaryDirectory
from pathlib import Path
from revision.record import Record, relation, compare_domains, revision_costs, gate
from revision.discovery import demo,predictions,explore,finite_review,audit_replay,coverage
from cve_audit.provenance import journal

class TestRecord(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record=demo()

    def test_example(self):
        r=self.record
        a,b=[r.snapshot(v) for v in ("S0","S1")]
        self.assertEqual(a["Qi"],b["Qi"])
        self.assertEqual(a["QD"],["bound","¬overflow","push","pop","immediate","ends"])
        self.assertIn("retention",a["Qi"])
        for k in ("overflow","bound"):
            self.assertEqual(a["judgements"][k]["verdict"],"violation")
            self.assertEqual(b["judgements"][k]["code"],"open")
        self.assertEqual(b["judgements"]["bound"]["model"],"established")
        self.assertEqual(a["judgements"]["last11"]["data"],"established")
        self.assertEqual(a["judgements"]["last11"]["code"],"open")
        self.assertEqual(r.claims["combined"]["sources"],["assumed","interpreted","stated"])
        self.assertNotIn("refusal",b["Qi"])

    def test_literal(self):
        r=Record("capacity ten","test")
        with self.assertRaises(ValueError):
            r.claim("x","capacity 10","stated","required","request",reason="wrong")
        with self.assertRaises(ValueError):
            r.claim("x","anything","interpreted","required","review",reason="guess",scope="s")

    def test_dependencies(self):
        import copy
        r=copy.deepcopy(self.record)
        r.amend("words2","capacity twelve","words","changed bound")
        b=r.snapshot("S1")
        self.assertTrue(b["judgements"]["combined"]["recheck"])
        self.assertEqual(b["judgements"]["bound"]["model"],"open")
        self.assertEqual(b["judgements"]["retention"]["model"],"established")
        self.assertEqual(r.claims["words"]["text"],"capacity ten")

    def test_disputed(self):
        r=Record(None,"test")
        r.claim("p","example","assumed","required","test",scope="s",reason="test")
        for value in (True,False):
            ref=r.emit("exhaustive",version="v",scope="s",complete=True,claim="p",target="code",value=value)
            r.evidence("p","v","code","exhaustive",value,ref)
        self.assertEqual(r.snapshot("v")["judgements"]["p"]["verdict"],"investigate")
        self.assertFalse(r.adopt(["p"],{"m":{"p":True}},"test"))
        with self.assertRaises(ValueError):r.evidence("p","v2","code","exhaustive",False,ref)
        ref=r.emit("trace",version="v",scope="s",replay="disputed")
        with self.assertRaises(ValueError):r.evidence("p","v","code","trace",False,ref)

    def test_joint(self):
        r=Record(None,"test")
        for k in "abc":
            r.claim(k,k,"assumed","required","test",scope="s",reason="test")
        rows={k:{i:i!=k for i in "abc"} for k in "abc"}
        self.assertTrue(r.initialize(["a","b"],rows,"pair"))
        self.assertFalse(r.adopt(["a","b","c"],rows,"joint"))
        self.assertEqual(r.snapshot("v")["Qi"],["a","b"])
        self.assertEqual(r.events[-1]["unsupported_subset"],list("abc"))

    def test_relations(self):
        for bits,expect in [(["11"],"equivalent"),(["00","11","01"],"left stronger"),
                            (["00","01","10","11"],"independent"),(["01","10"],"incompatible"),
                            (["00","01"],"inconsistent premise")]:
            rows={s:dict(a=s[0]=="1",b=s[1]=="1") for s in bits}
            self.assertEqual(relation(rows,"a","b")[0],expect)

    def test_cross_history(self):
        old={"a":{"x":1,"y":1},"b":{"x":0,"y":0}}
        self.assertFalse(compare_domains(old,{"c":{"x":1,"y":0}})["preservation"])
        self.assertEqual(compare_domains(old,{"c":{"x":1}})["lost"],["y"])

    def test_cost(self):
        rows={"refuse":dict(R=False,K=True,item=True),"discard":dict(R=True,K=False,item=False)}
        def best(p,protected=()):
            return revision_costs(rows,protected,{"R":2,"K":1},{"item":1},p)[0]["name"]
        self.assertEqual(best(3),"refuse")
        self.assertEqual(best(.5),"discard")
        self.assertEqual(best(.5,["K"]),"refuse")

    def test_trace_search(self):
        x=explore()
        self.assertEqual(len(x["shortest"]),16)
        self.assertTrue(x["interaction_dependent"])
        self.assertEqual(len(x["collisions"]),2)
        self.assertTrue(all(c["unvisited"] for c in coverage()))
        r=Record(None,"test")
        predictions(r)
        self.assertEqual([e["matched"] for e in r.events if e["kind"]=="prediction_result"],[True]*6)
        self.assertEqual(len(audit_replay()),96)

    def test_gate(self):
        self.assertEqual(finite_review()["restriction"]["decision"],"defer")
        rows={"a":dict(prop=True,trigger=True),"b":dict(prop=False,trigger=True)}
        self.assertEqual(gate(rows,[],"prop","reason","test")["decision"],"defer")
        rows["a"]["trigger"]=False
        self.assertEqual(gate(rows,[],"prop","reason","test")["decision"],"reject")

    def test_monitor(self):
        r=journal({"a":("c",1),"b":("d",0)},[dict(key="a",word="GRF",incident_step=3),
                                             dict(key="b",word="P")])
        self.assertFalse(r.snapshot("ever/test")["QD"])
        self.assertEqual(r.snapshot("ever/test")["judgements"]["detect"]["code"],"refuted")
        self.assertEqual(r.snapshot("current/test")["judgements"]["detect"]["code"],"open")
        self.assertEqual(r.snapshot("deny/test")["judgements"]["block_safe"]["code"],"open")
        self.assertTrue(all(c["origin"]=="assumed" for c in r.claims.values()))
        with TemporaryDirectory() as d:
            p=Path(d)/"events"
            r.save(p)
            with self.assertRaises(FileExistsError):r.save(p)

class TestIsolation(TestCase):
    def test_isolation(self):
        from revision.review_roles import inputs,normalize
        import json
        self.assertEqual(list(inputs("S1","blind")),["code"])
        self.assertEqual(set(inputs("S1","auditor",["secret"])),{"request","code"})
        self.assertIn("previous",inputs("S1","maintainer",[]))
        claim=dict(text="capacity ten",clause="capacity ten",origin="stated",
                   reason="verbatim",role="required",quantifier="forall")
        raw=json.dumps(dict(claims=[claim],test=["P"]))
        blind=normalize(inputs("S0","blind"),raw,"blind")
        self.assertEqual(blind[1]["kind"],"quarantine")
        visible=normalize(inputs("S0","auditor"),raw,"auditor")
        self.assertEqual(visible[1]["origin"],"stated")
        self.assertFalse(visible[-1]["overflow"])
