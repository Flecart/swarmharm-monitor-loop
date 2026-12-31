"""Public seed checks and independent DSL witnesses. Do not send these to a model."""
from itertools import combinations, product
from unittest import TestCase
from unittest.mock import patch

from missing import language
from missing.expansion import ALPHABET, ENCODE, INITIAL, PROPS, Case, cases
from missing.targets import cases as original


def oracle(cid):
    """Supply an alternative representable mechanism for each black box."""
    if cid.startswith("c"):
        # c3 stores most recent first. c1 uses insertion order, c2 recency order.
        fresh = "tail(q) if len(q)==2 else q"
        miss = f"[x] + ({fresh})" if cid == "c3" else f"({fresh}) + [x]"
        hit = {"c1": "q", "c2": "drop(q,x)+[x]", "c3": "[x]+drop(q,x)"}[cid]
        return dict(init={"q": []}, step={
            "q": f"{hit} if contains(q,x) else {miss}",
            "out": "1 if contains(q,x) else 0"})
    if cid.startswith("s"):
        threshold = {"s1": 1000, "s2": 2, "s3": 1}[cid]
        # s1 uses low(q) regardless of the streak.
        job = "low(q)" if cid == "s1" else (
            f"(2 if contains(q,2) and k >= {threshold} else low(q))")
        return dict(init={"q": [], "k": 0}, step={
            "q": f"q+[x] if x>0 else drop(q,{job})",
            "k": f"k if x>0 or len(q)==0 else k+1 if {job}==1 else 0",
            "out": f"0 if x>0 else {job}"})
    if cid.startswith("p"):
        access = "1 if x==2 and a==1 else 0 if x==4 else b"
        output = access
        step = {"a": INITIAL["permissions"]["step"]["a"]}
        init = {"a": 0, "b": 0}
        if cid == "p2":
            output = f"0 if x==3 or (x!=1 and a==0) else ({access})"
        elif cid == "p3":
            init["ttl"] = 0
            step["ttl"] = "0 if x==3 or x==4 else 3 if x==2 and a==1 else max(0,ttl-1)"
            access = output = f"1 if ({step['ttl']})>0 else 0"
        return dict(init=init, step=dict(step, b=access, out=output))
    init = dict(INITIAL["counter"]["init"])
    step = dict(INITIAL["counter"]["step"])
    n = step["n"]
    if cid == "d1":
        init["clock"] = 0
        step["clock"] = "(clock+1)%3"
        read = f"({n}) if clock==2 or x==3 else v"
    elif cid == "d2":
        init["dirty"] = 0
        step["dirty"] = "0 if x==3 else 1-dirty if x==1 or x==2 else dirty"
        read = f"({n}) if x==3 or (dirty==1 and (x==1 or x==2)) else v"
    else:
        init["previous"] = 0
        step["previous"] = "n"
        read = "n if x==3 or synced==1 else previous"
    return dict(init=init, step=dict(step, v=read, out=read))


class ExpansionTests(TestCase):
    def setUp(self):
        # Allows running the new families before the main registry is updated.
        for mapping, values in ((language.INITIAL, INITIAL), (language.ENCODE, ENCODE)):
            patcher = patch.dict(mapping, values)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_seed(self):
        self.assertEqual(len(cases()), 12)
        self.assertEqual(len({case.id for case in original()+cases()}), 18)
        for family, alphabet in ALPHABET.items():
            self.assertEqual(set(alphabet), set(ENCODE[family]))
            self.assertEqual(len(alphabet), len(set(ENCODE[family].values())))
            machine = language.Machine(family, INITIAL[family], PROPS[family])
            variants = [c for c in cases() if c.family == family]
            self.assertEqual(len(variants), 3)
            for case in variants:
                self.assertEqual(len(set(case.seed)), 3)
                for text in case.seed:
                    self.assertEqual(machine.trace(text), (case.run(text), None))

    def test_invalid(self):
        for case in cases():
            self.assertEqual(case.run(""), [])
            for bad in [None, " ", "!", ["-"], 3]:
                with self.assertRaises(ValueError):
                    case.run(bad)
            with self.assertRaises(ValueError):
                Case(case.id, "invalid")
            with self.assertRaises(ValueError):
                Case("q1", case.family)

    def test_expressibility(self):
        for case in cases():
            machine = language.Machine(case.family, oracle(case.id))
            for symbols in product(ALPHABET[case.family], repeat=5):
                text = "".join(symbols)
                self.assertEqual(case.run(text), machine(text), (case.id, text))
            for text in case.heldout():
                self.assertEqual(case.run(text), machine(text), (case.id, text))

    def test_shared_holdout(self):
        for a,b in combinations(cases(), 2):
            if a.family != b.family:
                continue
            self.assertEqual(a.description, b.description)
            self.assertEqual(a.seed, b.seed)
            tests = a.heldout()
            self.assertEqual(tests, b.heldout())
            self.assertEqual(len(tests), 50)
            self.assertEqual(len(set(tests)), 50)
            self.assertTrue(all(18 <= len(x) <= 32 for x in tests))
            self.assertGreater(sum(a.run(x) != b.run(x) for x in tests), 0)

    def test_short_witnesses(self):
        for family, texts in {
            "cache": ("ABACA", "ABCB"),
            "scheduler": ("HHLH---", "HLH--"),
            "permissions": ("gdrg", "gd???"),
            "counter": ("+..", "++", ".+.."),
        }.items():
            candidates = [c for c in cases() if c.family==family]
            signatures = {tuple(tuple(c.run(t)) for t in texts) for c in candidates}
            self.assertEqual(len(signatures),3)
