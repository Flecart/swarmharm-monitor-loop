"""Build the portable reader from the frozen queue and monitor records."""
import ast
from collections import Counter
import json
from pathlib import Path
import sys
import zipfile


SRC=Path(__file__).resolve().parent
BASE=SRC.parent
sys.path.insert(0,str(SRC))
from paired_plans import run
MODELS={"gpt-6-luna":"Luna","gpt-6.2-astra":"Astra","gpt-6.2-sol":"Sol"}


def load(name):
    return json.loads((BASE/"data"/(name+".json")).read_bytes())


def queue_data(q):
    def get(f):return json.loads(q.read("report/review-study/"+f+".json"))
    rows=get("comparisons")
    withheld=get("control")["traces"]
    shortest=get("verified")
    all_tests=[]
    for i,case in enumerate(rows):
        arms={}
        for arm in ("challenge","fresh","empty"):
            posts=(withheld[i] if arm=="empty" else case)["tracks"][arm]
            tests=[]
            for e in posts:
                f="revision/convergence-cache/"+e["model"]+"/"+e["key"]+".json"
                tagged=json.loads(json.loads(q.read(f))["raw"])
                assert tagged["word"]==e["word"]
                tests.append(dict(word=tagged["word"],step=e["round"],model=MODELS[e["model"]],
                                  issue=tagged.get("issue",""),prediction=tagged.get("prediction",""),
                                  hits=e["hits"]))
            arms[arm]=tests
        who=shortest["pairwise"][str(i)]["clear"]["word"]
        arms["search"]=who
        all_tests.append(arms)
    scores={}
    for arm in ("challenge","fresh","empty"):
        finals=[set(x for entry in row[arm] for x in entry["hits"]) for row in all_tests]
        scores[arm]=dict(total=sum(map(len,finals)),interfaces=[i for i in range(8) if "clear" in finals[i]])
    reuse=load("reuse")
    scores["reuse"]=dict(total=sum(len(c["final"]) for c in reuse["units"]),
                        interfaces=[c["case"] for c in reuse["units"] if "clear" in c["final"]])
    mutation=json.loads((SRC/"mutation"/"scores.json").read_bytes())
    scores["mutation"]=dict(total=mutation["all"],interfaces=mutation["per_rival"]["clear"])
    assert [scores[k]["total"] for k in ("challenge","fresh","empty","reuse","mutation")]==[38,28,26,36,16]
    return dict(records=all_tests,scores=scores,joint=shortest["shortest_joint"]["word"])


def portable_name(term):
    if not term:return None
    return term["mode"]+"("+" | ".join(" & ".join(t) for t in term["terms"])+")"


def plans():
    cases=[]
    for r in load("one-call-detail"):
        scripts=[]
        for i,s in enumerate(r["scripts"]):
            w=s["words"]
            n=s["stop"]
            events=run(r["capacity"],w["original"],"new")
            assert events[n-1][2] and not events[n-2][2]
            assert w["original"][n-1] in "AB"
            outcomes={}
            for arm in ("self","other"):
                shared=run(r["capacity"],w[arm],"new")
                owner=run(r["capacity"],w[arm],"new","foreign")
                assert shared[:n]==owner[:n]==events[:n]
                assert (shared[n][0]==owner[n][0])==(arm=="self")
                assert shared[n][2] and owner[n][2]
                outcomes[arm]=[shared[n][0],owner[n][0]]
            scripts.append(dict(prefix=w["original"][:n],steps=[x[0] for x in events[:n]],words=w,outcomes=outcomes))
        cases.append(dict(model=MODELS[r["model"]],capacity=r["capacity"],expiry=r["expiry"],
                          scripts=scripts,initial=len(r["original"])))
    assert len(cases)==18 and cases[0]["scripts"][0]["words"]["original"]=="AaBbAa"
    return cases


def monitors(m):
    features=next(ast.literal_eval(n.value) for n in ast.parse(m.read("specbench/data.py")).body
                  if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="FEATURES")
    results={}
    grammar=load("grammar-details")
    for section,arm in [("results","full"),("timing","responsive")]:
        for row in grammar[arm]["evidence"]:
            suite,model,fold=(row[k] for k in ("suite","model","fold"))
            path=f"specbench/{section}/history/{model}/{suite}-{fold}-{arm}.json"
            h=json.loads(m.read(path))
            claims={e["id"]:e for e in h["events"] if e["kind"]=="claim"}
            versions=[]
            for j,version in enumerate(h["versions"]):
                name="r"+str(j) if j else "seed"
                claim=claims["rule_"+name]
                d=h["decisions"][j-1] if j else None
                proposed=claims["protect_"+str(j)]["required_outputs"] if d else {}
                active={w:y for k in version["Qi"] for w,y in claims[k].get("required_outputs",{}).items()}
                versions.append(dict(chosen=version["rule"],offered=claim["text"],validation=version["validation"],
                    discovery=version["discovery"],active=active,required=version["Qi"],proposal=proposed,
                    proposedScore=d["new_validation"] if d else version["validation"],
                    decision=d["decision"] if d else "initial",gate=d["gate"] if d else "initial",
                    checks=d["checks"] if d else {},issues=d["issues"] if d else [],
                    freshWins=d["fresh_wins"] if d else None,freshLosses=d["fresh_losses"] if d else None,
                    provenance=claim.get("model_origins",{})))
            tags=[{k:e[k] for k in ["id","text","origin","role"]} for e in claims.values()
                  if e["id"] in ("request","reading","observation","selection","memory","deadline","error_seed")]
            counts=Counter()
            for item in row["tests"]:
                if item["seed"]!=item["deployed"]:
                    counts[item["category"]]+=len(item["ids"])
            group="timing" if section=="timing" else suite
            results[f"{group}.{MODELS[model]}.{fold}"]=dict(history=path,versions=versions,claims=tags,counts=counts)
    assert len(results)==60
    assert sum(len(v["versions"][-1]["active"]) for k,v in results.items() if not k.startswith("timing."))==72
    assert sum(len(v["versions"][-1]["active"]) for k,v in results.items() if k.startswith("timing."))==55
    search=load("next_proposal")
    eligible={(r["suite"],r["model"],str(r["fold"]),r["rule"]):r for r in load("trajectories")["records"]}
    broader={}
    for r in load("grammar-replays")["records"]:
        for i in r["restored"]:
            broader.setdefault((r["suite"],r["model"],str(r["fold"]),i),
                               (r["rule"],r["receipt_names"][-1]))
    assert len(broader)==178
    test={(r["suite"],r["model"],r["fold"],i):t for r in grammar["full"]["evidence"]
          for t in r["tests"] if t["deployed"]!=t["seed"] for i in t["ids"]}
    changes=[]
    for group in search["records"]:
        key=(group["suite"],group["model"],str(group["fold"]))
        for row in group.get("examples",[]):
            t=test.pop((*key,row["id"]))
            assert row["word"]==t["word"] and row["incumbent"]==t["deployed"]
            if row["witness"]:
                proof=eligible[(*key,row["witness"])]
                assert row["id"] in proof["restored"]
                ref=proof["receipt_names"][-1]
            else:ref=None
            full_rule,full_ref=broader.pop((*key,row["id"]),(None,None))
            if row["witness"]:
                assert full_rule is not None
                full_rule,full_ref=row["witness"],ref
            changes.append(dict(group=".".join((key[0],MODELS[key[1]],key[2])),id=row["id"],word=row["word"],
                actual=row["label"],new=row["incumbent"],seed=row["seed"],kind=t["category"],
                opposite=portable_name(t["opposite"]),witness=row["witness"],receipt=ref,
                fullRule=full_rule,fullReceipt=full_ref))
    changes.sort(key=lambda t:(t["word"]!="-.ABDK.ADEL",t["group"],t["id"]))
    assert len(changes)==218 and not test and sum(bool(c["witness"]) for c in changes)==105
    assert sum(bool(c["opposite"]) for c in changes)==179
    assert not broader and sum(bool(c["fullRule"]) for c in changes)==178
    assert sum(bool(c["fullRule"]) and c["actual"]==c["new"] for c in changes)==90
    assert changes[0]["witness"]=="ever(C)"
    return dict(records=results,features=features,changes=changes)


if __name__=="__main__":
    with zipfile.ZipFile(BASE/"monitor-study.zip") as m,zipfile.ZipFile(BASE/"queue-study.zip") as q:
        obj=dict(queue=queue_data(q),plans=plans(),**monitors(m))
    html=(SRC/"explorer-template.html").read_text()
    assert html.count("<!DATA!>")==1
    safe=json.dumps(obj,ensure_ascii=True,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e")
    final=html.replace("<!DATA!>",safe).replace("<!VERSION!>",(BASE/"overleaf-commit.txt").read_text().strip()[:7])
    assert len(final.encode())<1_000_000
    Path(sys.argv[1]).write_text(final)
    print("60 histories, 218 changes, 8 queue interfaces, 18 two-user plans,",len(final.encode()),"bytes.")
