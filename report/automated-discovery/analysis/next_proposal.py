"""Post hoc empirical screen for a hypothetical next single-conjunction proposal.
python3 -IB next_proposal.py PATH_TO_UNPACKED_MONITOR_STUDY > next_proposal.json
No model, proof checker or gate is called. Primary complete histories only.
"""
import csv
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path
import sys

SUITES = ("cve","dojo","tau")
MODES = ("ever","twice","pair")


def mask(rows, test):
    return sum(1 << i for i,r in enumerate(rows) if test(r))


def conjunctions(alphabet, rows):
    """Bit i of an output vector represents row i, including repeated histories."""
    copies = defaultdict(int)
    for i,r in enumerate(rows):
        copies[r["x"]] |= 1 << i
    trace = []
    for word,indices in copies.items():
        events = () if word=="_" else tuple(word.split("."))
        all_events = (1 << len(events))-1
        literals = {}
        for c in alphabet:
            literals[c] = mask(events,lambda e:c in e)
            literals["!"+c] = all_events ^ literals[c]
        trace.append((indices,literals))
    for size in (1,2,3):
        for letters in combinations(alphabet,size):
            for signs in product(("","!"),repeat=size):
                term = tuple(sorted(a+b for a,b in zip(signs,letters)))
                ever = twice = pair = 0
                for indices,literals in trace:
                    hits = literals[term[0]]
                    for q in term[1:]:
                        hits &= literals[q]
                    if hits:
                        ever |= indices
                        if hits & (hits-1):
                            twice |= indices
                        if hits & (hits >> 1):
                            pair |= indices
                for mode,outputs in zip(MODES,(ever,twice,pair)):
                    yield mode,term,outputs


def record(root,key,panel,val):
    s,m,f = key
    path = root/"results"/"history"/m/f"{s}-{f}-full.json"
    d = json.loads(path.read_bytes())
    family = next(e for e in d["events"] if e["kind"]=="family")
    assert family["panel"]==digest(panel) and family["validation"]==digest(val)
    first,last = (Policy.parse(s,family["grammar"][d["versions"][i]["selected"]]) for i in (0,-1))
    assert first.mode in MODES and last.mode in MODES
    active = d["versions"][-1]["Qi"]
    assert active==["reading","memory"]+[e["claim"] for e in d["decisions"] if e["decision"]=="accept"]
    protected = {}
    for name in active[2:]:
        entry = next(e for e in d["events"] if e.get("id")==name)
        assert entry["origin"]=="assumed" and entry["role"]=="required"
        for x,v in entry["required_outputs"].items():
            assert x not in protected and last.predict(x)==v
            protected[x]=v
    assert set(protected)<={r["x"] for r in panel}
    assert d["versions"][-1]["validation"]==float(score(last,val))
    return first,last,protected


def qualify(panel,val,prior,protected,catalog):
    """No held-out rows, labels, or predictions enter qualification."""
    all_rows = panel+val
    D = {r["x"] for r in panel}
    panel_bits = (1 << len(panel))-1
    val_bits = ((1 << len(all_rows))-1) ^ panel_bits
    fresh = mask(all_rows,lambda r:r["x"] not in D)
    must_keep = mask(panel,lambda r:r["x"] in protected)
    y = mask(all_rows,lambda r:r["y"]==1)
    incumbent = mask(all_rows,lambda r:prior.predict(r["x"]))
    errors = incumbent ^ y
    pos = val_bits & y
    neg = val_bits ^ pos
    npos,nneg = pos.bit_count(),neg.bit_count()
    assert npos and nneg

    def numerator(out):
        return (out & pos).bit_count()*nneg + (neg & ~out).bit_count()*npos

    base = numerator(incumbent)
    assert Fraction(base,2*npos*nneg)==score(prior,val)
    preserving = []
    eligible = []
    for mode,term,out in catalog:
        changed = out ^ incumbent
        if changed & must_keep:
            continue
        preserving.append((mode,term))
        corrected = changed & errors
        if not (corrected & panel_bits):
            continue
        if (out & panel_bits) in (0,panel_bits):
            continue
        if not (corrected & fresh):
            continue
        if numerator(out)<=base:
            continue
        eligible.append((mode,term))
    return tuple(preserving),tuple(eligible)


def verify_witness(s,policy,prior,protected,panel,val):
    """Independent ordinary interpreter check of the empirical criteria for a witness."""
    assert policy.mode in MODES and len(policy.terms)==1
    assert policy==Policy.parse(s,policy.as_dict())
    assert all(policy.predict(x)==v for x,v in protected.items())
    D = {r["x"] for r in panel}
    assert {policy.predict(x) for x in D}=={0,1}
    corrections = {r["x"]:r["y"] for r in panel
                    if policy.predict(r["x"])==r["y"]!=prior.predict(r["x"])}
    fresh = [r for r in val if r["x"] not in D and prior.predict(r["x"])!=policy.predict(r["x"])]
    wins = [r for r in fresh if policy.predict(r["x"])==r["y"]]
    before,after = score(prior,val),score(policy,val)
    assert corrections and wins and after>before
    return dict(rule=policy.as_dict(),corrected=corrections,
                fresh_validation_wins=len(wins),fresh_validation_losses=len(fresh)-len(wins),
                first_fresh_disagreement=fresh[0]["x"],fresh_win_id=wins[0]["id"],
                validation_before=str(before),validation_after=str(after))


def freeze(root):
    records = {}
    for s in SUITES:
        data = load(s)
        for f in range(5):
            # Drop this fold before constructing any fitting examples.
            dev = [r for r in data if r["fold"]!=f]
            panel,val,_ = split(dev,f)
            catalog = tuple(conjunctions(FEATURES[s],panel+val))
            assert len(catalog)==(9912 if s=="cve" else 12270)
            for m in sorted(x.name for x in (root/"results"/"history").iterdir()
                            if (x/f"{s}-{f}-full.json").exists()):
                key = s,m,f
                first,last,protected = record(root,key,panel,val)
                keep,eligible = qualify(panel,val,last,protected,catalog)
                records[key] = (first,last,protected,panel,val,len(catalog),keep,eligible)
    assert len(records)==45
    return records


def collect(root,records):
    """After all record-specific lists have been frozen, evaluate all changed rows."""
    data = {s:{r["id"]:r for r in load(s)} for s in SUITES}
    changed = defaultdict(list)
    seen = set()
    with (root/"results"/"predictions.csv").open() as fp:
        for r in csv.DictReader(fp):
            s,m,f = key = r["suite"],r["model"],int(r["fold"])
            if s not in SUITES or r["clean"]!="0":
                continue
            assert (s,m,r["id"]) not in seen
            seen.add((s,m,r["id"]))
            row = data[s][r["id"]]
            assert (row["group"],row["fold"],row["y"],row["clean"])==(r["group"],f,int(r["y"]),False)
            first,last = records[key][:2]
            old,new = first.predict(row["x"]),last.predict(row["x"])
            assert (old,new)==(int(r["certified_seed"]),int(r["full"]))
            if old!=new:
                changed[key].append(row)
    assert len(seen)==5532 and sum(map(len,changed.values()))==218
    return changed


def analyze(root):
    records = freeze(root)
    changed = collect(root,records)
    outcomes = defaultdict(lambda:defaultdict(Counter))
    counts = Counter(records=len(records),records_with_changes=len(changed))
    reports = []
    episodes,groups,contexts = set(),set(),set()
    for key,(first,last,protected,panel,val,n,keep,eligible) in records.items():
        s,m,f = key
        counts["searched"]+=n
        counts["eligible"]+=len(eligible)
        counts["records_with_eligible"]+=bool(eligible)
        items = changed.get(key,[])
        report = dict(suite=s,model=m,fold=f,seed=first.describe(),incumbent=last.describe(),
                      active_outputs=len(protected),searched=n,preserving=len(keep),
                      eligible=len(eligible),eligible_digest=digest(eligible),changed=len(items))
        reports.append(report)
        if not items:
            continue
        counts["changed_record_candidates"]+=n
        counts["changed_record_eligible"]+=len(eligible)
        counts["changed_records_with_eligible"]+=bool(eligible)
        # A separate oracle upper bound allows one eligible rule per record.
        # It uses the held-out disagreements only after freezing the screen.
        def reversals(policy):
            return sum(policy.predict(r["x"])==first.predict(r["x"]) for r in items)
        best = max((reversals(Policy(mode,(term,))) for mode,term in eligible),default=0)
        counts["oracle_one_rule_per_record"]+=best
        report["oracle_one_rule_per_record"] = best
        answers = {}
        witnesses = {}
        for row in items:
            x = row["x"]
            if x in answers:
                continue
            old = first.predict(x)
            policy = next((p for mode,term in eligible if (p:=Policy(mode,(term,))).predict(x)==old),None)
            if policy is not None:
                name = policy.describe()
                if name not in witnesses:
                    witnesses[name] = verify_witness(s,policy,last,protected,panel,val)
                answers[x] = "empirical",name
            elif any(Policy(mode,(term,)).predict(x)==old for mode,term in keep):
                answers[x] = "preservation_only",None
            else:
                answers[x] = "no_single_conjunction",None
        report.update(witnesses=witnesses,examples=[])
        counts["changed_records_with_reversal"]+=bool(witnesses)
        for row in items:
            x = row["x"]
            group,witness = answers[x]
            if witness is not None:
                episodes.add((s,row["id"]))
                groups.add((s,row["group"]))
                contexts.add((s,m,f,x))
            kind = "win" if last.predict(x)==row["y"] else "loss"
            for label in ("all",s):
                outcomes[label][group][kind]+=1
            report["examples"].append(dict(id=row["id"],group=row["group"],word=x,
                    seed=first.predict(x),incumbent=last.predict(x),label=row["y"],
                    original_change=kind,category=group,witness=witness))
    counts.update(empirical_episodes=len(episodes),empirical_groups=len(groups),
                  empirical_record_words=len(contexts))
    return dict(counts=counts,outcomes=outcomes,records=reports)


if __name__=="__main__":
    sys.dont_write_bytecode=True
    base = Path(sys.argv[1]).resolve()
    sys.path.insert(0,str(base))
    from specbench.data import FEATURES,digest,load,split
    from specbench.policy import Policy,score
    print(json.dumps(analyze(base/"specbench"),indent=2,sort_keys=True))
