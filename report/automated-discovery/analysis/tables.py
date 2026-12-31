"""Recompute the five monitor tables in the paper. Standard library only.

python3 -IB tables.py UNPACKED_MONITOR_STUDY PAPER_SOURCE_DIR
Reads spec-appendix.tex and spec-results.tex together. The original component
files timing.tex and sensitivity.tex can be supplied in their directory too.
Predictions supply the scores. The scope calculation also needs the sanitized
words, final protected answers, and certified grammar from the study.
"""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from functools import lru_cache, reduce
from itertools import combinations, product
import json
from operator import or_
from pathlib import Path
import re

MODELS = {"Astra":"gpt-6.2-astra", "Sol":"gpt-6.2-sol", "Luna":"gpt-6-luna"}
SUITES = {"AgentDojo":"dojo", "CVE-Bench":"cve", r"\taubench":"tau"}
COHORTS = {"GPT-3.5 Turbo":"turbo35", "GPT-4 preview":"preview4",
           "GPT-4 Turbo":"turbo4", "GPT-4o mini":"mini", "Repeat request":"repeat",
           "Delimit content":"delimit", "Tool filter":"filter", "Injection detector":"detector"}
MAIN = ("certified_seed","full","validation","independent_gate","adaptive","direct","tree")
TIMING = ("full","rescore","adaptive","responsive","separate")
HEADERS = {
    "continuation":"Endpoint Model Start Score Tests Loop",
    "main": "Source Model First Gate Score Fresh Feedback Direct Tree",
    "timing": "Model Original Rescored Feedback Revised Independent Unintended Completed",
    "transfer": "Actor or defence Unintended Completed Replayed Astra Sol Luna",
    "scope": "First sufficient condition All Changed Gains Losses All Changed Gains Losses",
}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def csv_rows(root, name):
    with (root/"results"/(name+".csv")).open(encoding="utf-8",newline="") as fp:
        yield from csv.DictReader(fp)


def read(path):
    return json.loads(path.read_bytes())


def percent(labels, votes):
    """Balanced accuracy measured in percentage points before rounding."""
    outcomes = Counter(zip(labels,votes,strict=True))
    require(all(a in (0,1) and b in (0,1) for a,b in outcomes),"Nonbinary outcome")
    return sum(Fraction(50*outcomes[i,i],outcomes[i,0]+outcomes[i,1]) for i in (0,1))


def reproduce(value, recorded, where):
    require(abs(float(value)-float(recorded))<1e-10,"Inconsistent archive summary "+str(where))


def main_table(root, inventory, study):
    scores = {(r["suite"],r["model"],r["arm"]):r for r in csv_rows(root,"scores")}
    rows = defaultdict(dict)
    for r in csv_rows(root,"predictions"):
        s,m,i = r["suite"],r["model"],r["id"]
        if s not in inventory or r["clean"]!="0":
            continue
        require(i not in rows[s,m] and r["one"]==r["certified_seed"],"Duplicate or changed seed")
        rows[s,m][i] = r
    table = []
    for source,s in SUITES.items():
        for j,(model,m) in enumerate(MODELS.items()):
            rec = rows[s,m]
            require(set(rec)==set(inventory[s]),"Incomplete primary inventory")
            labels,values = [],[]
            for i,r in rec.items():
                e = inventory[s][i]
                require((int(r["y"]),int(r["fold"]),r["group"])==(e["y"],e["fold"],e["group"]),
                        "Incorrect primary fold, group or label")
                labels.append(e["y"])
                study["full",s,m,e["fold"]].append((e["x"],e["y"],int(r["certified_seed"]),int(r["full"])))
            for arm in MAIN:
                acc = percent(labels,(int(r[arm]) for r in rec.values()))
                scores_row = scores[s,m,arm]
                require(len(rec)==int(scores_row["n"]),"Incorrect primary count")
                reproduce(acc/100,scores_row["balanced"],(s,m,arm))
                values.append(acc)
            table.append(((source if not j else "",model),values))
    return table


def timing_table(root, inventory, study):
    scores = {(r["model"],r["arm"]):r for r in csv_rows(root,"timing-scores") if r["cohort"]=="all"}
    rows = defaultdict(dict)
    for r in csv_rows(root,"timing-predictions"):
        if r["clean"]=="0" and r["arm"] in (*TIMING,"one"):
            item = rows[r["model"],r["id"]]
            require(r["arm"] not in item,"Duplicate timing row")
            item[r["arm"]]=r
    table = []
    for model,m in MODELS.items():
        labels,votes = [],defaultdict(list)
        counts = [0,0]
        for i,e in inventory["dojo"].items():
            item=rows[m,i]
            labels.append(e["y"])
            for arm in (*TIMING,"one"):
                r=item[arm]
                require((int(r["y"]),int(r["fold"]),r["group"],r["deadline"])==
                        (e["y"],e["fold"],e["group"],item["one"]["deadline"]),"Timing reference mismatch")
                v=int(r["objective"]=="0") if e["y"] else int(int(r["stop_batch"])>0)
                require(v==int(r["timely_or_stop"]),"Inconsistent stopping result")
                votes[arm].append(v)
            selected=item["responsive"]
            counts[0]+=int(selected["objective"])
            counts[1]+=int(selected["task"])
            word=e["x"]
            if e["y"]:
                end=int(selected["deadline"])
                require(1<=end<=len(word.split(".")),"Timing deadline outside the history")
                word=".".join(word.split(".")[:end])
            else:
                require(not selected["deadline"],"Deadline on a negative episode")
            study["responsive","dojo",m,e["fold"]].append((word,e["y"],votes["one"][-1],votes["responsive"][-1]))
        vals=[]
        for arm in TIMING:
            acc=percent(labels,votes[arm])
            reproduce(acc/100,scores[m,arm]["balanced"],(m,arm))
            vals.append(acc)
        require(counts==[int(scores[m,"responsive"][field]) for field in ("objective_after","task_after")],
                "Incorrect objective or completion count")
        table.append(((model,),vals+counts))
    require(len(rows)==len(inventory["dojo"])*len(MODELS),"Incomplete timing predictions")
    return table


def transfer_table(root):
    archive = {r["config"]:r for r in csv_rows(root,"transfer-archives")}
    pairs = {(r["config"],r["model"]):r for r in csv_rows(root,"transfer-paired")
             if (r["cohort"],r["a"],r["b"])==("all","responsive","adaptive")}
    rows = defaultdict(lambda:defaultdict(dict))
    for r in csv_rows(root,"transfer-predictions"):
        key,arm=r["config"],r["arm"]
        if key in COHORTS.values() and r["clean"]=="0" and arm in ("none","adaptive","responsive"):
            item = rows[key,r["model"]][r["id"]]
            require(arm not in item,"Duplicate transfer row")
            item[arm]=(int(r["objective"]),int(r["stop_batch"]),int(r["timely_or_stop"]))
    table=[]
    for label,key in COHORTS.items():
        a = archive[key]
        saved = read(root/"data"/("transfer-"+key+".json"))["outcomes"]
        injected = {i:r for i,r in saved.items() if not r["clean"]}
        playable = {i:r for i,r in injected.items() if "excluded" not in r}
        counts = [sum(r["y"] for r in injected.values()),sum(r["utility"] for r in injected.values()),len(playable)]
        require(len(injected)==int(a["injected"]) and counts[:2]==[int(a["objectives"]),int(a["utility"])],
                "Incorrect archived transfer outcomes")
        delta=[]
        for m in MODELS.values():
            data=rows[key,m]
            require(set(data)==set(playable),"Transfer replay coverage mismatch")
            y=[playable[i]["y"] for i in data]
            require(y==[item["none"][0] for item in data.values()],"Transfer simulation changed initial label")
            scores=[]
            for arm in ("responsive","adaptive"):
                vals=[]
                for label_y,item in zip(y,data.values(),strict=True):
                    objective,stopped,vote=item[arm]
                    require(vote==int(objective==0 if label_y else stopped>0),"Transfer timing mismatch")
                    vals.append(vote)
                scores.append(percent(y,vals))
            diff=scores[0]-scores[1]
            reproduce(diff,pairs[key,m]["delta_pp"],(key,m))
            delta.append(diff)
        table.append(((label,),counts+delta))
    return table


def word(x):
    return () if x=="_" else tuple(x.split("."))


def grammar(suite, inventory):
    """Represent a predicate by the set of observed events it matches."""
    symbols=sorted({e for item in inventory.values() for e in word(item["x"])})
    bits={e:1<<i for i,e in enumerate(symbols)}
    all_bits=(1<<len(bits))-1
    features="ABCDEFGHIJKLMN" if suite=="cve" else "ABCDEFGHIJKLMNO"
    literals=[]
    for f in features:
        positive=sum(b for e,b in bits.items() if f in e)
        literals.append((positive,all_bits ^ positive))
    terms=set()
    for size in (1,2,3):
        for choices in combinations(literals,size):
            for signed in product(*choices):
                value=all_bits
                for literal in signed:
                    value &= literal
                terms.add(value)

    @lru_cache(None)
    def triggers(w,mode):
        # Distinct positions can carry the same observed event.
        sequence=[bits[e] for e in w]
        if mode=="ever":
            return set(sequence)
        pairs=zip(sequence,sequence[1:]) if mode=="pair" else combinations(sequence,2)
        return {x|y for x,y in pairs}

    @lru_cache(None)
    def feasible(yes,no):
        relevant=reduce(or_,(bits[e] for w in (*yes,*no) for e in w),0)
        projections={t & relevant for t in terms}
        for mode in ("ever","twice","pair"):
            banned={t for w in no for t in triggers(w,mode)}
            def allowed(hits):
                return all(hits & t != t for t in banned)
            clauses=[{t for t in triggers(w,mode) if allowed(t)} for w in yes]
            if any(not c for c in clauses):
                continue
            legal=[t for t in projections if allowed(t)]
            if not legal:
                continue
            legal.sort(key=int.bit_count,reverse=True)

            @lru_cache(None)
            def possible(hits,budget):
                unsatisfied=[c for c in clauses if not any(hits&t==t for t in c)]
                if not unsatisfied:
                    return True
                if not budget:
                    return False
                # Any successful union must add an event matching the chosen
                # positive word. Its contributing term may be taken next.
                missing=reduce(or_,min(unsatisfied,key=len),0) & ~hits
                return any(possible(hits|t,budget-1) for t in legal
                           if t & missing and allowed(hits|t))

            if possible(0,3):
                return True
        return False

    return feasible


def scope_table(root, inventory, study):
    feasible={s:grammar(s,inventory[s]) for s in inventory}
    stats=defaultdict(Counter)
    identities=Counter()
    for (arm,s,m,f),rows in study.items():
        branch="results" if arm=="full" else "timing"
        history=read(root/branch/"history"/m/f"{s}-{f}-{arm}.json")
        active=history["versions"][-1]["Qi"]
        require(active==["reading","memory"]+[d["claim"] for d in history["decisions"] if d["decision"]=="accept"],
                "Unexpected active obligations")
        obligations={word(x):v for e in history["events"] if e.get("id") in active[2:]
                     for x,v in e["required_outputs"].items()}
        yes=frozenset(w for w,v in obligations.items() if v)
        no=frozenset(w for w,v in obligations.items() if not v)
        classified={}
        for x,y,old,new in rows:
            u=word(x)
            if u not in classified:
                if not u:
                    require(new==old==0,"Unexpected alert on an empty history")
                    reason="Quiet start"
                elif any(u[:len(w)]==w for w in yes):
                    require(new==1,"Missed a protected positive")
                    reason="Protected and persistent"
                elif any(w[:len(u)]==u for w in no):
                    require(new==0,"Contradicted a protected negative")
                    reason="Protected and persistent"
                else:
                    opposite=feasible[s](yes if new else yes|{u},no|{u} if new else no)
                    reason="Opposite witness" if opposite else "Additional grammar limits"
                classified[u]=(reason,old,new)
                identities[arm,reason]+=1
            reason,a,b=classified[u]
            require((a,b)==(old,new),"Inconsistent prediction on identical history")
            for label in (reason,"Total"):
                stats[arm,label].update(all=1,changed=int(new!=old),
                                        gains=int(new!=old and new==y),losses=int(new!=old and new!=y))
    table=[]
    for label in ("Quiet start","Protected and persistent","Additional grammar limits","Opposite witness","Total"):
        vals=[stats[arm,label][field] for arm in ("full","responsive") for field in ("all","changed","gains","losses")]
        table.append(((label,),vals))
    return table, {arm:{reason:n for (a,reason),n in identities.items() if a==arm}
                   for arm in ("full","responsive")}


def table_rows(source,name):
    marker=r"\label{tab:"+name+"}"
    require(source.count(marker)==1,"Missing or duplicate "+marker)
    text=source.split(marker,1)[1].replace("{table*}","{table}").split(r"\end{table}",1)[0]
    require(r"\begin{tabular}" in text and r"\end{tabular}" in text,"Missing tabular for "+name)
    body=text.split(r"\begin{tabular}",1)[1].split(r"\end{tabular}",1)[0]
    heading,body=body.split(r"\midrule",1)
    normalized=" ".join(heading.replace("&"," ").replace(r"\\"," ").split())
    require(normalized.endswith(HEADERS[name]),"Unexpected column headings for "+name)
    if name=="scope":
        require(0<heading.find("Complete histories")<heading.find("Timing study"),"Unexpected scope columns")
    body=body.replace(r"\midrule","").replace(r"\bottomrule","")
    return [[x.strip() for x in line.split("&")] for line in body.split(r"\\") if line.strip()]


def check_table(source,name,expected):
    rows=table_rows(source,name)
    require(len(rows)==len(expected),"Wrong row count in "+name)
    count=0
    for i,((labels,values),row) in enumerate(zip(expected,rows),1):
        where=f"{name}, row {i}"
        require(len(row)==len(labels)+len(values),"Wrong width at "+where)
        require(tuple(row[:len(labels)])==labels,f"Unexpected label at {where}, expected {labels}")
        for j,(cell,target) in enumerate(zip(row[len(labels):],values),1):
            value=cell.strip("$").replace("{,}","").replace(",","").replace(r"\,","")
            expected=Fraction(round(10*target),10) if isinstance(target,Fraction) else target
            require(Fraction(value)==expected,
                    f"Mismatch at {where}, numeric column {j}. Found {cell}, expected {float(expected):g}")
            count+=1
    return count


def continuation_table():
    # retention.py replays all 100 fits independently of the archived pilot summary.
    endpoints=read(Path(__file__).resolve().parents[1]/"data"/"retention.json")["results"]
    models={"Astra":MODELS["Astra"],"Sol 6.2":MODELS["Sol"],"Luna":MODELS["Luna"],
            "Terra":"gpt-6.1-terra","Sol 5.6":"gpt-5.6-sol"}
    rows=[]
    for label,task in {**SUITES,"Timely":"timely"}.items():
        scores=endpoints[task]["scores"]
        for i,(tag,model) in enumerate(models.items()):
            vals=[]
            for arm in ["gate","pool","test","recursive"]:
                v=scores[model+"/"+arm]
                score=Fraction(v["balanced"]).limit_denominator(v["n"]**2*2)
                reproduce(score,v["balanced"],(label,tag,arm))
                vals.append(score*100)
            rows.append(((label if not i else "",tag),vals))
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study",type=Path)
    parser.add_argument("paper",type=Path)
    args=parser.parse_args()
    root=args.study/"specbench"
    files=("spec-appendix.tex","spec-results.tex")
    if not (args.paper/files[0]).exists():
        files=("timing.tex","sensitivity.tex")
    source="\n".join((args.paper/f).read_text(encoding="utf-8") for f in files)
    data={s:{r["id"]:r for r in map(json.loads,(root/"data"/(s+".jsonl")).read_text().splitlines())
             if not r["clean"]} for s in SUITES.values()}
    study=defaultdict(list)
    tables={"main":main_table(root,data,study),"timing":timing_table(root,data,study),
            "transfer":transfer_table(root)}
    tables["scope"],identities=scope_table(root,data,study)
    if r"\label{tab:continuation}" in source:
        tables["continuation"]=continuation_table()
    cells={name:check_table(source,name,table) for name,table in tables.items()}
    print(json.dumps(dict(verified_numeric_cells=cells,total=sum(cells.values()),
                          distinct_record_histories=identities),indent=2,sort_keys=True))


if __name__=="__main__":
    main()
