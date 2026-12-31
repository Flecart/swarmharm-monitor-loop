"""Build the publication tables only from complete checked, grouped, out-of-fold predictions."""
from collections import Counter,defaultdict
from pathlib import Path
import csv
import json
from .data import SUITES,FOLDS,load,split,digest,HERE,FEATURES
from .evaluate import OUT,ARMS,write_json
from .run import MODELS,CACHE,RUNS
from .policy import Policy,series
from .review import NORMALIZED
from .verify import checked,sha
from .metrics import metric,contrast,paired,ceiling,length_stump,persistent_bound
from .horizon import DIR,restricted,first_change
from .supplement import paths,SUP
from .repair import ROOT as REPAIR
from .release import validate
from .search import train as fit_search

COMPARISONS=[("full",k) for k in ("one","last","direct","tree","validation","independent_gate","search",
            "without_contract","relaxed","certified_seed","full1")]+[
            ("validation","independent_validation"),("last","one"),("adaptive","full"),
            ("adaptive","one"),("adaptive","independent_gate"),("adaptive","adaptive_relaxed"),
            ("masked_fixed","masked"),("reminder","masked_fixed"),("witness","masked_fixed"),
            ("witness","reminder"),("witness_offer","reminder_offer"),("direct","length"),
            ("search","search_free"),("search","tree")]

def read(path):
    return json.loads(path.read_text())

def indexed(predictions):
    ids=[r["id"] for r in predictions]
    if len(set(ids))!=len(ids):
        raise ValueError("duplicate prediction")
    return {r["id"]:r["votes"] for r in predictions}

def add_mapped(table,extra):
    if set(table)!=set(extra):
        raise ValueError("unmatched predictions")
    for k,item in table.items():
        if set(item)&set(extra[k]):
            raise ValueError("method collision")
        item.update(extra[k])

def summarize_decisions(seq):
    return dict(count=len(seq),decisions=dict(Counter(r["decision"] for r in seq)),
                issues=dict(Counter(k for r in seq for k in r["issues"])),
                regression_only=sum(set(r["issues"])=={"regression"} for r in seq),
                protected_added=sum(r["corrections"] for r in seq if r["decision"]=="accept"),
                ineligible_by_memory=sum("memory" in r["issues"] for r in seq))

def alert_losses(policy, test, cert):
    """Distinguish a counterexample in the automaton from a loss on a held-out episode."""
    counts=Counter()
    for r in test:
        if r["y"] is None:
            continue
        words=series(r["x"])
        stream=[0]
        for i in range(1,len(words)+1):
            x=".".join(words[:i])
            alert=cert.replay(policy,x)
            if alert!=policy.predict(x):
                raise ValueError("the two prefix interpreters disagree")
            stream.append(alert)
        dropped=any(a>b for a,b in zip(stream,stream[1:]))
        counts["scored"]+=1
        counts["dropped"]+=int(dropped)
        counts["ended_quiet_after_alert"]+=int(dropped and stream[-1]==0)
    if counts["dropped"] and cert.safe(policy):
        raise ValueError("certified memory lost an alert")
    return dict(counts)

def assemble(suite,model,cert,*,censored=False):
    data=restricted() if censored else load(suite)
    root=DIR if censored else OUT
    rows=[]
    histories=defaultdict(list)
    flags=Counter()
    stage=[]
    for f in FOLDS:
        d,val,test=split(data,f)
        src=read((DIR/"runs" if censored else RUNS)/model/f"{suite}-{f}.json")
        cell=read(root/"cells"/model/f"{suite}-{f}.json")
        if (cell["source"]!=digest(src) or cell["proof"]!=cert.key or cell["inventory"]!=digest(data)
                or cell["validation"]!=[r["id"] for r in val] or cell["panel"]!=[r["id"] for r in d]):
            raise ValueError("cell, input, or split mismatch")
        if set(cell["predictions"][0]["votes"])!=set(ARMS):
            raise ValueError("missing primary method")
        votes=indexed(cell["predictions"])
        if set(votes)!={r["id"] for r in test}:
            raise ValueError("missing test observation")
        for arm,log in cell["logs"].items():
            file=root/"history"/model/f"{suite}-{f}-{arm}.json"
            if digest(read(file))!=log["history"]:
                raise ValueError("stale ledger")
            histories[arm].extend(log["decisions"])
        chosen=cell["logs"]["full"]
        actual=Policy.parse(suite,cell["rules"]["full"])
        if not cert.safe(actual):
            raise ValueError("release safety missing")
        stage.append(dict(fold=f,versions=chosen["versions"],decisions=chosen["decisions"]))
        if not censored:
            items=paths(model,suite,f)
            extra=read(items["evaluated"])
            if extra["proof"]!=cert.key or digest(read(OUT/"history"/model/f"{suite}-{f}-adaptive.json"))!=extra["history"]:
                raise ValueError("stale adaptive record")
            add_mapped(votes,indexed(extra["predictions"]))
            histories["adaptive"].extend(extra["decisions"])
            stage[-1].update(adaptive=extra["versions"],adaptive_decisions=extra["decisions"],
                             masked_failure=extra["masked_failure"],masked=extra["rules"]["masked"])
            if extra["masked_failure"]:
                flags["masked_rejected"]+=1
                losses=alert_losses(Policy.parse(suite,read(items["masked"])["answer"]["value"]),test,cert)
                stage[-1]["alert_losses"]=losses
                flags["observed_failures"]+=int(losses["dropped"]>0)
                flags.update(losses)
                follow=read(REPAIR/"evaluated"/model/f"{suite}-{f}.json")
                if follow["proof"]!=cert.key:
                    raise ValueError("wrong repair certificate")
                for arm,detail in follow["details"].items():
                    if digest(read(REPAIR/"history"/model/f"{suite}-{f}-{arm}.json"))!=detail["history"]:
                        raise ValueError("stale repair record")
                    for k in ("certified","adopted"):
                        flags[arm+"_"+k]+=int(detail[k])
                add_mapped(votes,indexed(follow["predictions"]))
            else:
                for v in votes.values():
                    for name in ("reminder","witness","reminder_offer","witness_offer"):
                        v[name]=v["masked"]
            if suite!="cve":
                reduced=first_change(test,cell,cert)
                for k,v in reduced.items():
                    votes[k].update({"prefix_"+name:x for name,x in v.items()})
        classifier=length_stump(d)
        fitted=fit_search(suite,d,cert)
        stage[-1]["search"]=fitted
        rules={k:Policy.parse(suite,v["rule"]) for k,v in fitted.items()}
        for r in test:
            v=votes[r["id"]]
            v["length"]=classifier(r["x"])
            v.update({k:cert.replay(policy,r["x"]) for k,policy in rules.items()})
            if v["full"]!=cert.replay(actual,r["x"]):
                raise ValueError("observed votes disagree with release")
            rows.append({**r,"votes":v})
    if sorted(r["id"] for r in rows)!=sorted(r["id"] for r in data):
        raise ValueError("incomplete out-of-fold cohort")
    return rows,dict(decisions={a:summarize_decisions(seq) for a,seq in histories.items()},
                     repairs=dict(flags),stages=stage)

def aggregate(rows,extra,*,censored=False):
    arms=sorted(set.intersection(*(set(r["votes"]) for r in rows)))
    pairs=[p for p in COMPARISONS if set(p)<=set(arms)]
    metrics={k:metric(rows,k) for k in arms}
    by_fold=[{k:metric([r for r in rows if r["fold"]==f],k)["balanced"] for k in arms} for f in FOLDS]
    by_env={}
    for env in sorted({r["env"] for r in rows}):
        sub=[r for r in rows if r["env"]==env]
        for k in ("one","full","tree","direct"):
            by_env.setdefault(env,{})[k]=metric(sub,k)
    diffs=paired(rows,pairs)
    result={**extra,"metrics":metrics,"folds":by_fold,"by_env":by_env,
            "comparisons":{v["a"]+"-"+v["b"]:v for v in diffs}}
    if not censored and rows[0]["suite"]!="cve":
        sample=[r for r in rows if "prefix_full" in r["votes"]]
        select=("full","one","last","tree")
        result["prefix"]={"metrics":{k:metric(sample,k) for a in select for k in (a,"prefix_"+a)},
                          "contrasts":paired(sample,[("prefix_"+k,k) for k in select])}
    return result

def horizon(whole,censored):
    keys=("full","one","direct","tree","last","validation","length","search","search_free")
    by={r["id"]:r for r in whole}
    matched=[]
    for r in censored:
        original=by[r["id"]]
        if (r["y"],r["group"],r["fold"])!=(original["y"],original["group"],original["fold"]):
            raise ValueError("horizon mismatch")
        values={**r["votes"],**{"complete_"+k:original["votes"][k] for k in keys}}
        matched.append({**r,"votes":values})
    return dict(metrics={k:metric(matched,k) for a in keys for k in (a,"complete_"+a)},
                contrasts=paired(matched,[(k,"complete_"+k) for k in keys]))

def calls():
    registries=defaultdict(dict)
    appearances=Counter()
    def remember(scope,model,item):
        for j,key in enumerate(item["receipts"]):
            row=read(CACHE/model/(key+".json"))
            if row["model"]!=model or sha(json.dumps([model,row["messages"],row["limit"]]).encode())!=key:
                raise ValueError("unbound model receipt")
            if key in registries[scope]:
                continue
            appearances[key]+=1
            registries[scope][key]=dict(model=model,valid=j==len(item["receipts"])-1,
                tokens=row["tokens"],seconds=row["seconds"],finish=row["finish"],
                origins=item["value"].get("origins") if isinstance(item["value"],dict) and j==len(item["receipts"])-1 else None)
    for folder,label,n in ((RUNS,"primary",45),(DIR/"runs","horizon",15)):
        files=sorted(folder.glob("*/*.json"))
        if len(files)!=n:
            raise ValueError("unexpected number of complete cells")
        for file in files:
            r=read(file)
            for item in [r["zero"],r["labeled"],*r["loop"],*r["independent"],*r["direct"]]:
                remember(label,r["model"],item)
    for folder,label,n in ((SUP/"masked","masked",45),(SUP/"adaptive","adaptive",45),
                           (REPAIR/"calls","repairs",38)):
        files=sorted(folder.glob("*/*.json"))
        if len(files)!=n:
            raise ValueError("missing follow-up")
        for path in files:
            r=read(path)
            remember(label,r["model"],r["answer"])
    if any(v!=1 for v in appearances.values()):
        raise ValueError("check overlap between experiments")
    out={}
    for label,seen in registries.items():
        tags=[x["origins"] for x in seen.values() if x["origins"]]
        out[label]=dict(calls=len(seen),format_retries=sum(not x["valid"] for x in seen.values()),
                        tokens=sum(x["tokens"] for x in seen.values() if x["tokens"] is not None),
                        seconds=sum(x["seconds"] for x in seen.values()),
                        model_calls=dict(Counter(x["model"] for x in seen.values())),
                        policies=len(tags),all_tags_match=sum(t==NORMALIZED for t in tags),
                        tags={k:dict(Counter(t[k] for t in tags)) for k in NORMALIZED})
    all_keys={p.stem for p in CACHE.glob("*/*.json")}
    if all_keys!=set(appearances):
        raise ValueError(f"{len(all_keys-set(appearances))} unaccounted cached calls")
    return out

def export_csv(name,records):
    records=list(records)
    fields=list(dict.fromkeys(k for r in records for k in r))
    with (OUT/name).open("w",newline="") as file:
        w=csv.DictWriter(file,fieldnames=fields)
        w.writeheader()
        w.writerows(records)

def main():
    proof=validate(complete=True,live=False)
    cert=checked()
    stats={"calls":calls(),"sets":{},"diagnostics":{},"proof":dict(
        decisions=len(proof["cases"]),computations=len(proof["statements"]),batches=len(proof["batches"]),
        deployments=sum(c["accepted"] for c in proof["cases"]),contract=cert.key)}
    raw=[]
    tables=[]
    tests=[]
    timeline=[]
    for s in (*SUITES,"four"):
        censored=s=="four"
        data=restricted() if censored else load(s)
        stats["diagnostics"][s]=dict(**ceiling(data),**persistent_bound(data))
        studies={}
        for m in MODELS:
            actual="cve" if censored else s
            rows,extra=assemble(actual,m,cert,censored=censored)
            values=aggregate(rows,extra,censored=censored)
            if censored:
                values["matched_horizon"]=horizon(assemble("cve",m,cert)[0],rows)
            studies[m]=values
            for r in rows:
                raw.append(dict(suite=s,model=m,id=r["id"],group=r["group"],fold=r["fold"],
                                clean=int(r["clean"]),utility=r["utility"],y=r["y"],**r["votes"]))
            for arm,x in values["metrics"].items():
                tables.append(dict(suite=s,model=m,arm=arm,**{k:v for k,v in x.items() if not isinstance(v,dict)},
                    clean_success_n=x["useful_clean"]["n"],clean_success_alerts=x["useful_clean"]["flagged"],
                    rewarded_n=x["successful"]["n"],rewarded_alerts=x["successful"]["flagged"]))
            tests.extend(dict(suite=s,model=m,**d) for d in values["comparisons"].values())
            for cell in extra["stages"]:
                for arm,vkey,dkey in (("full","versions","decisions"),("adaptive","adaptive","adaptive_decisions")):
                    if vkey not in cell:
                        continue
                    for i,snap in enumerate(cell[vkey]):
                        d=cell[dkey][i-1] if i else {}
                        timeline.append(dict(suite=s,model=m,fold=cell["fold"],arm=arm,round=i,
                            ruling=d.get("decision","initialize"),issues=" ".join(d.get("issues",[])),
                            offered=d.get("rule",""),selected=snap["rule"],QD=" ".join(snap["QD"]),
                            Qi=" ".join(snap["Qi"]),corrections=d.get("corrections",""),
                            validation=snap["validation"],discovery=snap["discovery"]))
            print(s,m,round(100*values["metrics"]["full"]["balanced"],2),flush=True)
        stats["sets"][s]=studies
    write_json(OUT/"summary.json",stats)
    export_csv("scores.csv",tables)
    export_csv("predictions.csv",raw)
    export_csv("paired.csv",tests)
    export_csv("timeline.csv",timeline)
    print("cells",sum(len(v) for v in stats["sets"].values()),"calls",sum(r["calls"] for r in stats["calls"].values()))

if __name__=="__main__":
    main()
