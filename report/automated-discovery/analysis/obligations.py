"""Post hoc. Which held-out answers follow from finite obligations and persistence?
Usage: python3 -I obligations.py PATH_TO_UNPACKED_MONITOR_STUDY > obligations.json
No score is used to form a new rule. End-of-run and timely records stay separate.
"""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import json
import sys


def seq(s):
    return () if s == "_" else tuple(s.split("."))


def prefix(p, q):
    return p == q[:len(p)]


def read(path):
    return json.loads(path.read_bytes())


def protected(root, suite, model, fold, arm):
    d = "timing" if arm == "responsive" else "results"
    doc = read(root / d / "history" / model / f"{suite}-{fold}-{arm}.json")
    clauses = {e["id"]:e for e in doc["events"]
               if e["kind"] == "claim" and "required_outputs" in e}
    active = doc["versions"][-1]["Qi"]
    assert active[:2] == ["reading","memory"]
    assert active[2:] == [d["claim"] for d in doc["decisions"] if d["decision"] == "accept"]
    constraints = {}
    for key in active[2:]:
        e = clauses[key]
        assert e["origin"] == "assumed" and e["role"] == "required"
        for x,y in e["required_outputs"].items():
            assert seq(x) not in constraints
            constraints[seq(x)] = y
    for p,y in constraints.items():
        assert y in (0,1)
        if y:
            assert p and not any(prefix(p,q) and not v for q,v in constraints.items())
    return constraints


def rows(root, arm):
    path = root / "results"
    if arm == "full":
        with (path / "predictions.csv").open() as f:
            for r in csv.DictReader(f):
                if r["clean"]=="0" and r["suite"] in ("cve","tau","dojo"):
                    yield r,None,int(r["certified_seed"]),int(r["full"])
    else:
        assert arm == "responsive"
        saved = {}
        with (path / "timing-predictions.csv").open() as f:
            for r in csv.DictReader(f):
                if r["clean"]=="0" and r["arm"] in ("one",arm):
                    k = r["model"],r["id"]
                    saved.setdefault(k,{})[r["arm"]] = r
        for d in saved.values():
            r = d[arm]
            assert all(d["one"][k]==r[k] for k in ("deadline","fold","y","group"))
            assert bool(r["deadline"]) == bool(int(r["y"]))
            yield dict(r,suite="dojo"),int(r["deadline"] or 0) or None, int(d["one"]["timely_or_stop"]),int(r["timely_or_stop"])


def analyze(root, arm):
    suites = ("dojo","tau","cve") if arm=="full" else ("dojo",)
    data = {s:{r["id"]:r for r in map(json.loads,(root/"data"/(s+".jsonl")).read_text().splitlines())}
            for s in suites}
    info = {}
    tally = defaultdict(lambda:defaultdict(Counter))
    touched = set()
    exact = set()
    seen = set()
    labels = defaultdict(set)
    collisions = defaultdict(list)
    for r,end,old,new in rows(root,arm):
        s,m,f = r["suite"],r["model"],r["fold"]
        k = s,m,f
        if k not in info:
            info[k] = protected(root,s,m,f,arm)
            for x,v in info[k].items():
                labels[s,x].add(v)
        protected_here = info[k]
        assert (s,m,r["id"]) not in seen
        seen.add((s,m,r["id"]))
        e = data[s][r["id"]]
        y = int(r["y"])
        assert (int(f),r["group"],y,False) == (e["fold"],e["group"],e["y"],e["clean"])
        u = seq(e["x"])[:end]
        matches = [(x,v) for x,v in protected_here.items()
                   if (prefix(x,u) if v else prefix(u,x))]
        # Quiet initialization already fixes the empty history under both
        # specifications. Do not count it as a new consequence of adoption.
        if not u:
            assert new == old == 0
            category = "empty"
            matches = []
        elif u in protected_here:
            category = "exact"
            exact.add((k,u))
        elif matches:
            category = "positive extension" if matches[0][1] else "negative prefix"
        else:
            category = "other"
        for x,v in matches:
            touched.add((k,x))
            assert v == new, (r,x,v,new)
            if new != y:
                collisions[s].append(dict(model=m,fold=f,example=r["id"],group=r["group"],
                    observed=".".join(u),protected=".".join(x),obligation=v,label=y,changed=new!=old))
        kind = ("unchanged correct" if new==y else "unchanged wrong") if new==old else ("win" if new==y else "loss")
        for group in (s,"all"):
            tally[group][category][kind] += 1
    assert len(seen)==(5532 if arm=="full" else 3774)
    assert len(info)==3*5*len(suites)
    if arm == "full":
        assert all(len(v)==1 for v in labels.values())
    stats = {}
    for s in (*suites,"all"):
        filter_k = lambda k:s=="all" or k[0]==s
        c = Counter(v for k,h in info.items() if filter_k(k) for v in h.values())
        redundant = Counter(y for k,h in info.items() if filter_k(k)
                            for x,y in h.items() if not x or any(
                                (prefix(z,x) if y else prefix(x,z))
                                for z,v in h.items() if y==v and x!=z))
        forced = sum((tally[s][a] for a in ("exact","positive extension","negative prefix")), Counter())
        stats[s] = dict(requirements=sum(c.values()), positive=c[1], negative=c[0],
                        redundant_positive=redundant[1],redundant_negative=redundant[0],
                        nonempty_forced=sum(forced.values()), forced_wrong=forced["unchanged wrong"]+forced["loss"],
                        forced_win=forced["win"],forced_loss=forced["loss"],
                        unique_observations=sum(1 for k in labels if filter_k(k)),
                        cross_record_disagreements=sum(len(v)==2 for k,v in labels.items() if filter_k(k)),
                        exact_reappearing=sum(filter_k(k) for k,x in exact),
                        matched_by_prefix_or_exact=sum(filter_k(k) for k,x in touched),
                        outcomes=tally[s])
    return dict(records=len(info), predictions=len(seen), stats=stats, collisions=collisions)


if __name__=="__main__":
    root = Path(sys.argv[1]) / "specbench"
    print(json.dumps({arm:analyze(root,arm) for arm in ("full","responsive")},indent=2,sort_keys=True))
