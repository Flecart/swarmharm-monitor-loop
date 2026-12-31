"""Post hoc. Which answers follow from the finite obligations and certified grammar?
python3 -I grammar.py PATH_TO_OFFLINE_STUDY_ZIP_OR_ROOT [--details] > grammar.json
Only sanitized records are read. There is no model call or selection of a new policy.
"""
import argparse
from collections import Counter, defaultdict
import csv
from functools import lru_cache, reduce
from itertools import combinations, product
import json
from operator import or_
from pathlib import Path
import zipfile

MODES = ("ever", "twice", "pair")
FEATURES = {"cve": "ABCDEFGHIJKLMN", "dojo": "ABCDEFGHIJKLMNO", "tau": "ABCDEFGHIJKLMNO"}


def seq(s):
    return () if s == "_" else tuple(s.split("."))


def text(w):
    return ".".join(w) or "_"


def predict(rule, word):
    hits = [any(all((q[-1] in event) == (len(q) == 1) for q in t)
                for t in rule["terms"]) for event in word]
    assert rule["mode"] in MODES
    if rule["mode"] == "ever":
        return int(any(hits))
    if rule["mode"] == "twice":
        return int(sum(hits) >= 2)
    return int(any(a and b for a,b in zip(hits, hits[1:])))


def vocabulary(suite, words):
    # A bit for each different observed event, including "-" (all features false).
    symbols = sorted({x for w in words for x in w})
    bits = {x: 1 << i for i,x in enumerate(symbols)}
    all_bits = (1 << len(bits))-1
    literals = {}
    for c in FEATURES[suite]:
        literals[c] = sum(b for x,b in bits.items() if c in x)
        literals["!"+c] = all_bits ^ literals[c]
    terms = {}
    for size in (1, 2, 3):
        for names in combinations(FEATURES[suite], size):
            for signs in product(("", "!"), repeat=size):
                t = tuple(a+b for a,b in zip(signs, names))
                mask = all_bits
                for q in t:
                    mask &= literals[q]
                terms.setdefault(mask, t)
    return bits, terms


def triggers(word, mode, bits):
    # Indices are paired before taking unions. Two identical observations can
    # satisfy "twice" or "pair" and give a one-bit mask.
    x = [bits[c] for c in word]
    if mode == "ever":
        return set(x)
    pairs = zip(x,x[1:]) if mode == "pair" else combinations(x,2)
    return {a | b for a,b in pairs}


def solve(yes, no, bits, catalog):
    """Return one grammar witness for these outputs, or None after exhaustive search."""
    relevant = reduce(or_, (bits[x] for w in (*yes,*no) for x in w), 0)
    terms = {}
    for mask, t in catalog.items():
        terms.setdefault(mask & relevant, t)

    for mode in MODES:
        required = [triggers(w,mode,bits) for w in yes]
        banned = set().union(*(triggers(w,mode,bits) for w in no))

        def legal(hits):
            return all(hits & b != b for b in banned)

        # A disjunction can only add hits. Illegal terms cannot be rescued.
        allowed = [t for t in terms if legal(t)]
        if not allowed:
            continue
        if not required:
            return dict(mode=mode, terms=[terms[allowed[0]]])
        useful = reduce(or_, (e for group in required for e in group), 0)
        allowed = sorted((t for t in allowed if t & useful),
                         key=lambda t: -(t & useful).bit_count())

        @lru_cache(None)
        def search(hits, left):
            # For each unmet history, keep triggers that can still legally fire.
            # Any successful extension adds a term touching the missing bits
            # of at least one such trigger for the selected history.
            pending = []
            for group in required:
                if any(hits & e == e for e in group):
                    continue
                need = reduce(or_, (e & ~hits for e in group if legal(hits | e)), 0)
                if not need or not left:
                    return None
                pending.append(need)
            if not pending:
                return ()
            focus = min(pending, key=int.bit_count)
            for t in allowed:
                if t & focus and legal(hits | t):
                    tail = search(hits | t, left-1)
                    if tail is not None:
                        return (terms[t],) + tail
            return None

        found = search(0,3)
        if found is not None:
            return dict(mode=mode, terms=found)
    return None


def read(path):
    return json.loads(path.read_bytes())


def rows(root, arm):
    if arm == "full":
        path = root/"results"/"predictions.csv"
        with path.open("r") as fp:
            for r in csv.DictReader(fp):
                if r["clean"]=="0" and r["suite"] in FEATURES:
                    yield r, None, int(r["certified_seed"]), int(r["full"])
    else:
        path = root/"results"/"timing-predictions.csv"
        pool = defaultdict(dict)
        with path.open("r") as fp:
            for r in csv.DictReader(fp):
                if r["clean"]=="0" and r["arm"] in ("one", arm):
                    item = pool[r["model"],r["id"]]
                    assert r["arm"] not in item
                    item[r["arm"]] = r
        for item in pool.values():
            a,b = item["one"], item[arm]
            assert all(a[k]==b[k] for k in ("deadline","fold","y","group"))
            assert bool(b["deadline"]) == bool(int(b["y"]))
            yield dict(b,suite="dojo"), int(b["deadline"] or 0) or None, int(a["timely_or_stop"]), int(b["timely_or_stop"])


def ledger(root, arm, suite, model, fold):
    folder = "results" if arm=="full" else "timing"
    d = read(root/folder/"history"/model/f"{suite}-{fold}-{arm}.json")
    active = d["versions"][-1]["Qi"]
    assert active == ["reading","memory"]+[e["claim"] for e in d["decisions"] if e["decision"]=="accept"]
    obligations = {}
    for e in d["events"]:
        if e["kind"]=="claim" and e["id"] in active[2:]:
            assert e["origin"]=="assumed" and e["role"]=="required"
            for x,y in e["required_outputs"].items():
                assert seq(x) not in obligations
                obligations[seq(x)] = y
    rules = next(e["grammar"] for e in d["events"] if e["kind"]=="family")
    first,last = (rules[d["versions"][i]["selected"]] for i in (0,-1))
    assert all(predict(last,w)==v for w,v in obligations.items())
    return first,last,obligations


def analyze(root, arm, details):
    grouped = defaultdict(list)
    for r,limit,old,new in rows(root,arm):
        grouped[r["suite"],r["model"],r["fold"]].append((r,limit,old,new))
    suites = sorted({s for s,_,_ in grouped})
    assert len(grouped)==len(suites)*15
    tables = defaultdict(lambda: defaultdict(Counter))
    counts = Counter()
    seen = set()
    evidence = []
    for suite in suites:
        data = {r["id"]:r for r in map(json.loads,(root/"data"/(suite+".jsonl")).read_text().splitlines())}
        bits,terms = vocabulary(suite,(seq(r["x"]) for r in data.values() if not r["clean"]))
        for s,m,f in sorted(grouped):
            if s!=suite:
                continue
            first,last,obligations = ledger(root,arm,s,m,f)
            yes = [x for x,v in obligations.items() if v==1]
            no = [x for x,v in obligations.items() if v==0]
            tests = {}
            for r,limit,old,new in grouped[s,m,f]:
                key = s,m,r["id"]
                assert key not in seen
                seen.add(key)
                e = data[r["id"]]
                y = int(r["y"])
                assert (e["fold"],e["group"],e["y"],e["clean"]) == (int(f),r["group"],y,False)
                u = seq(e["x"])[:limit]
                assert old==predict(first,u) and new==predict(last,u)
                if u not in tests:
                    witness = None
                    if not u:
                        category = "empty"
                        assert new==0
                    elif any(u[:len(x)]==x for x in yes):
                        category = "prefix"
                        assert new==1
                    elif any(x[:len(u)]==u for x in no):
                        category = "prefix"
                        assert new==0
                    else:
                        pos = yes if new else [*yes,u]
                        neg = [*no,u] if new else no
                        witness = solve(pos,neg,bits,terms)
                        if witness is None:
                            category = "grammar_only"
                        else:
                            category = "opposite_exists"
                            assert all(predict(witness,w)==v for w,v in obligations.items())
                            assert predict(witness,u)!=new
                    counts[category] += 1
                    tests[u] = dict(word=text(u),seed=old,deployed=new,category=category,
                                    opposite=witness,ids=[])
                result = tests[u]
                result["ids"].append(r["id"])
                outcome = (("win" if new==y else "loss") if old!=new
                           else ("unchanged correct" if new==y else "unchanged wrong"))
                for label in (s,"all"):
                    tables[label][result["category"]][outcome] += 1
            if details:
                evidence.append(dict(suite=s,model=m,fold=f,tests=list(tests.values())))
    assert len(seen)==(5532 if arm=="full" else 3774)
    output = dict(records=len(grouped),predictions=len(seen),unique_record_words=counts,
                  outcomes=tables)
    if details:
        output["evidence"] = evidence
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study",type=Path)
    parser.add_argument("--details",action="store_true",help="Include all test IDs and opposite witnesses.")
    args = parser.parse_args()
    base = args.study if args.study.is_dir() else zipfile.Path(args.study)
    root = base/"specbench"
    result = {arm:analyze(root,arm,args.details) for arm in ("full","responsive")}
    print(json.dumps(result,sort_keys=True,indent=None if args.details else 2))


if __name__=="__main__":
    main()
