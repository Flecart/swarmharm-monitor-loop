"""Finite replay checks against actual Lean, with no model requests."""
from hashlib import sha256
import unittest

from missing.formal import generate, verify, verify_batch

FIFO = dict(init={"q":[]}, step=dict(q="q+[x] if x>0 else tail(q)",out="0 if x>0 else head(q)"))
CASH = dict(init=dict(n=3,d=0),step=dict(n="n+1 if x==1 else max(0,n-1) if x==0 else n",
                                        d="n",out="n-d" ))


class ReplayTests(unittest.TestCase):
    def test_check(self):
        tests={"-":[0],"BCA----":[0,0,0,2,3,1,0]}
        good=(FIFO,"len(q) >= 0",tests)
        jobs=[good,(FIFO,"len(q)<3",tests),(FIFO,"q != []",tests),
              (FIFO,"q==[] or contains(q,head(q))",{"A-":[0,0]}),good]
        status=verify_batch(jobs)
        self.assertTrue(all(r["valid"] for r in status),status)
        self.assertEqual(status[0]["invariant"],"proved")
        self.assertTrue(status[0]["predictions"])
        self.assertEqual(status[1]["counterexample"],"BCA")
        self.assertEqual(status[1]["invariant"],"refuted")
        self.assertEqual(status[2]["counterexample"],"")
        self.assertFalse(status[3]["predictions"])
        self.assertEqual(status[0],status[-1])
        self.assertEqual(status[0]["source_sha256"],sha256(generate([good]).encode()).hexdigest())

    def test_expanded_reset(self):
        from missing import expansion
        from missing.language import Machine
        jobs=[]
        for family,prog in expansion.INITIAL.items():
            w=expansion.ALPHABET[family]
            jobs.append((prog,expansion.PROPS[family],{w:Machine(family,prog)(w)},family))
        for r in verify_batch(jobs):
            self.assertTrue(r['valid'] and r['predictions'],r)

    def test_operators(self):
        priority=dict(init=dict(q=[],k=-1),step=dict(
            q="q+[x] if x>0 else drop(q,low(q))", k="(k-1)%3",
            out="k if x>0 else low(q)"))
        traces={"CBAB-----":[-1,1,0,2,1,2,2,3,0]}
        prop="not (low(q) < 0) and count(q,3) <= min(1,len(q))"
        # count, drop, low on empty, duplicates, negative modulus input, side effects
        # of state transitions and old-state reads are all visible.
        expected=dict(predictions=True,invariant="proved")
        jobs=[(priority,prop,traces),(CASH,"n>=0",{"+-.rc":[3,1,-1,0,0]},"inventory")]
        for result in verify_batch(jobs):
            self.assertTrue(result["valid"],result)
            for k,v in expected.items(): self.assertEqual(result[k],v,result)

    def test_reject_unsafe(self):
        for expr in ["True", "head(q)+1", "x==2", "out==2", "len(q)%0==1",
                     "head(q)%head(q)==1", "q[0]>2", "not q", "1<2<3",
                     "1 == 2\n#eval IO.println 1\nfoo", "__import__('os')", "q==['test']"]:
            with self.subTest(expr=expr):
                self.assertFalse(verify(FIFO,expr,{"A":[0]})["valid"])
        self.assertFalse(verify(FIFO,"len(q)>1",{})["valid"])
        self.assertFalse(verify(FIFO,"len(q)>1",{"A":[True]})["valid"])
        self.assertFalse(verify(FIFO,"len(q)>1",{"A":[1,2]})["valid"])
        self.assertFalse(verify(FIFO,"len(q)>1",{"xx":[1,2]})["valid"])


if __name__=="__main__":
    unittest.main()
