import unittest
from discovery.budget import all_ops,optimum
from discovery.discover import discover
from discovery.model import validate,REF
from discovery.search import SPECS,simulate,certify,choose,rank,proof
from discovery.target import target,heldout
from discovery.intervene import shortest

class SearchTests(unittest.TestCase):
    def test_alignment(self):
        for x in list(all_ops())+heldout()+[REF]:
            for s in SPECS:
                self.assertEqual(simulate(s,x),target(s,x))
        self.assertEqual(len({tuple(simulate(s,REF)) for s in SPECS}),12)

    def test_bound(self):
        self.assertEqual(len(list(all_ops())),254)
        self.assertEqual([optimum(tuple(SPECS),d)[0] for d in range(4)],[1,8,10,10])
        pairs=list(discover())
        self.assertEqual(len(pairs),2)
        for a,b,w in pairs:
            self.assertIsNone(shortest([a,b],7))
            self.assertEqual(shortest([a,b],8),w)
            self.assertNotEqual(target(a,w),target(b,w))

    def test_selection(self):
        best=choose(SPECS,[1,0])
        self.assertEqual(rank(SPECS,best)[:2],(24,3))
        self.assertEqual(choose(SPECS,best),best)
        self.assertTrue(proof(SPECS,best))

    def test_wrong_prediction(self):
        with self.assertRaises(ValueError):
            certify((SPECS[0],),(1,0),((2,),))

    def test_malformed(self):
        for ops in [[2,0],[1,1],[1,-1],[1]*8,[],[True]]:
            with self.assertRaises(ValueError):
                validate(dict(S=[3,False,True],T=[2,False,False],P=[1,2,0,0],ops=ops),2)
