"""Second check for grammar.py --details, using an unpacked study and its parser.
python3 -IB verify_grammar.py PATH_TO_UNPACKED_STUDY grammar-details.json
"""
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import sys


def events(x):
    return () if x=="_" else tuple(x.split("."))


def verify_impossible(features, obligations, query, deployed):
    """Enumerate sets of matching events by one-, two-, and three-term unions."""
    tests = [(events(x),v) for x,v in obligations.items()]+[(events(query),1-deployed)]
    alphabet = {e for w,_ in tests for e in w}
    terms = set()
    for n in (1,2,3):
        for letters in combinations(features,n):
            for signs in product((False,True),repeat=n):
                terms.add(frozenset(e for e in alphabet if tuple(c in e for c in letters)==signs))
    positive = [w for w,y in tests if y]
    negative = [w for w,y in tests if not y]
    for mode in ("ever","twice","pair"):
        def fires(hit_set, word):
            trace = [e in hit_set for e in word]
            if mode=="ever":
                return any(trace)
            if mode=="twice":
                return sum(trace)>=2
            return any(trace[i-1] and trace[i] for i in range(1,len(trace)))

        def permitted(hit_set):
            return not any(fires(hit_set,w) for w in negative)

        # The three aggregators are monotone in the set of matching events.
        # A partial union violating a negative cannot be repaired by another term.
        base = {hits for hits in terms if permitted(hits)}
        reachable = base
        for _ in range(2):
            unions = {a|b for a in reachable for b in base}
            reachable = {hits for hits in unions if permitted(hits)}
        # A repeated term pads every shorter disjunction without changing its hits.
        assert not any(all(fires(hits,w) for w in positive) for hits in reachable)


def main(root, details):
    sys.dont_write_bytecode = True
    sys.path.insert(0,str(root))
    from specbench.data import FEATURES
    from specbench.policy import Policy

    totals = {}
    for arm,report in json.loads(details.read_bytes()).items():
        checked = Counter()
        rows = set()
        for rec in report["evidence"]:
            s,m,f = rec["suite"],rec["model"],rec["fold"]
            folder = "results" if arm=="full" else "timing"
            path = root/"specbench"/folder/"history"/m/f"{s}-{f}-{arm}.json"
            doc = json.loads(path.read_bytes())
            family = next(e["grammar"] for e in doc["events"] if e["kind"]=="family")
            policy = Policy.parse(s,family[doc["versions"][-1]["selected"]])
            active = doc["versions"][-1]["Qi"][2:]
            protected = {w:v for claim in doc["events"] if claim.get("id") in active
                         for w,v in claim["required_outputs"].items()}
            assert all(policy.predict(w)==v for w,v in protected.items())
            for test in rec["tests"]:
                for item in test["ids"]:
                    assert (s,m,item) not in rows
                    rows.add((s,m,item))
                x,v = test["word"],test["deployed"]
                assert policy.predict(x)==v
                u = events(x)
                prefix = any((u[:len(events(w))]==events(w) if y else events(w)[:len(u)]==u)
                             for w,y in protected.items())
                tag = test["category"]
                if not u:
                    assert tag=="empty" and v==0
                elif prefix:
                    assert tag=="prefix"
                elif tag=="grammar_only":
                    verify_impossible(FEATURES[s],protected,x,v)
                else:
                    assert tag=="opposite_exists"
                    opposite = Policy.parse(s,test["opposite"])
                    assert opposite.mode in ("ever","pair","twice")
                    assert opposite.predict(x)!=v
                    assert all(opposite.predict(w)==y for w,y in protected.items())
                checked[tag]+=1
        assert len(rows)==report["predictions"]
        assert dict(checked)==report["unique_record_words"]
        totals[arm] = checked
    print(json.dumps(totals,sort_keys=True,indent=2))


if __name__=="__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
