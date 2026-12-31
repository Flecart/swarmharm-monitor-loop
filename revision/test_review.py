import json
from unittest import TestCase
from revision.record import Record,gate
from revision.review_roles import inputs,normalize
from revision.converge import score,parse

class ReviewTests(TestCase):
    def test_amend_preserves_context(self):
        r=Record("capacity ten. Undo support.","example")
        r.claim("a","capacity ten","stated","required","request",reason="test")
        r.claim("b","capacity ten.","stated","required","request",reason="test")
        r.amend("c","capacity twelve","a","update")
        r.claim("d","Undo support.","stated","required","request",reason="test")
        self.assertIn("b",r._retired)
        self.assertEqual(r.request,"capacity twelve. Undo support.")

    def test_unresolved_trigger(self):
        rows={1:dict(p=True,trigger=True),2:dict(p=False,trigger=True),3:dict(p=None,trigger=False)}
        self.assertEqual(gate(rows,[],"p","reason","input")["decision"],"defer")

    def test_reviewer_visibility(self):
        data=inputs("S1","auditor")
        for action in ("'E'","'Q'"):self.assertNotIn(action,data["code"])
        with self.assertRaises(ValueError):normalize(data,"{}","blind")
        template=dict(text="x",reason="test",origin="interpreted",role="required",quantifier="forall")
        proposals=[dict(template,clause=c) for c in (" ","a","code","wrong","capacity ten")]
        result=normalize(data,json.dumps(dict(claims=proposals,test=[1])),"auditor")
        self.assertEqual(sum(r["kind"]=="quarantine" for r in result),5)
        self.assertFalse(any(r["kind"]=="claim" for r in result))

    def test_oracle(self):
        self.assertIsNone(parse('{"word":"A"*4}'))
        self.assertIsNone(parse('{"word":"AAAAAAAAAAAAA"}'))
        for i in range(8):
            hits=score(i,"APAUPAUQUEU")[1]
            self.assertEqual(len(hits),5 if i else 4)

class CrossChecks(TestCase):
    def test_tamper(self):
        from pathlib import Path
        from revision.independent import verify
        rows=json.loads(Path("report/review-study/comparisons.json").read_text())
        rows[0]["tracks"]["challenge"][0]["hits"]=["clear"]
        with self.assertRaises(ValueError):verify(rows)

    def test_closure(self):
        import os
        from unittest.mock import patch
        from pathlib import Path
        from revision.closure import close
        rows=json.loads(Path("report/review-study/comparisons.json").read_text())
        with patch.dict(os.environ,{"OFFLINE":"1"}):
            result=close(rows)
        self.assertEqual((result["final"],result["solver_tests"]),(39,1))
        self.assertEqual([x["solver_test"] for x in result["checks"] if "solver_test" in x],["AAPAUU"])
