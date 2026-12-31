import os
import unittest
from unittest.mock import patch
import json
from missing.gateway import MODELS
from missing.inference import decode
from missing.language import Machine
from missing.protocol import INITIAL,PROPS,ARMS,inputs
from missing.targets import cases
from missing.expansion import cases as extra
from missing.active import select
from missing.witness import first_difference
from missing.probes import ALPHABET

class Tests(unittest.TestCase):
    def test_strict_language(self):
        for bad in ["open('x')","().__class__","a[0]","1/0","1 if n else 0",
                    "True","x%0","x%-2","n*2","[1]+1","low([[]])","n < 2 < x","0 or n"]:
            p=dict(init=dict(n=3),step=dict(n="n",out=bad))
            with self.subTest(bad=bad), self.assertRaises((ValueError,SyntaxError)):
                Machine("inventory",p)

    def test_lock(self):
        proposed=dict(init=dict(q=[],k=0),step=dict(q="q",k="k+1",out="k"))
        raw=json.dumps(dict(S=proposed,T=proposed,P="len(q)<4",hypothesis="example"))
        for arm,fields in ARMS.items():
            r=decode(raw,"queue",arm,["A-"])
            for k in ("S","T"):
                self.assertEqual(r[k],proposed if k in fields else INITIAL["queue"])
            self.assertEqual(r["P"],"len(q)<4" if "P" in fields else PROPS["queue"])

    def test_output_before_update(self):
        prog=dict(init=dict(q=[]),step=dict(q="q+[x]",out="head(q)"))
        self.assertEqual(Machine("queue",prog,"len(q)<2").trace("ABC"),([0,1,1],"AB"))

    def test_repeated_inputs_equal(self):
        for c in cases()+extra():
            machine=Machine(c.family,INITIAL[c.family],PROPS[c.family])
            for w in c.seed:
                self.assertEqual(machine.trace(w),(c.run(w),None))
            self.assertEqual(len(set(c.heldout())),50)
            self.assertGreater(min(map(len,c.heldout())),12)

    def test_selection(self):
        a,b=cases()[:2]
        first=dict(T=INITIAL[a.family],test="AAAA")
        other=dict(T=dict(init=dict(q=[]),step=dict(q="q",out="0")),test="ABC-")
        selected=select(a.family,{},other,first)
        self.assertTrue(all(len(x)==4 for x in selected.values()))
        self.assertNotEqual(Machine(a.family,first["T"])(selected["guided"]),[0]*4)
        w=first_difference(a.run,b.run,ALPHABET[a.family],4)
        self.assertNotEqual(a.run(w),b.run(w))

    @patch.dict(os.environ,{"OFFLINE":"1"})
    def test_blind(self):
        for m in MODELS:
            for c in cases():
                data=inputs(m,c,"full")
                self.assertEqual(set(data),{"observations","alphabet","description","encoding","editable","initial","seed"})
                self.assertEqual(len(data["observations"]),3)
                for x,y in data["observations"].items():
                    self.assertLessEqual(len(x),12)
                    self.assertEqual(y,c.run(x))
