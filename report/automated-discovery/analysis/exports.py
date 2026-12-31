"""Produce a plain review preview and tables for inspecting actual and hypothetical versions."""
import csv
from collections import Counter
import json
from pathlib import Path
import re
import sys
import zipfile

src=Path(__file__).resolve().parent
base=src.parent
sys.path.insert(0,str(src))
from build_explorer import monitors,portable_name,load
out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)


def preview():
    text=(base/"results-review.md").read_text()
    # Marks in this document are non-nested. Read to the matching closing brace.
    result=[]
    left=0
    for m in re.finditer(r"\\(AIadd|AInote)\[[a-z0-9-]+\]\{",text):
        assert left<=m.start()
        result.append(text[left:m.start()])
        p=m.end()
        level=1
        while level:
            if text[p]=="\\":
                p+=2
                continue
            if text[p]=="{":level+=1
            if text[p]=="}":level-=1
            p+=1
        if m[1]=="AIadd":result.append(text[m.end():p-1])
        left=p
    result.append(text[left:])
    s="".join(result)
    assert "\\AI" not in s
    s=s.replace("<!-- AIadd = proposed text. AInote = note to the authors. -->",
                "<!-- Preview of proposed text. Author acceptance is pending. -->")
    (out/"results.md").write_text(re.sub("\n{3,}","\n\n",s))


def write(name,items):
    with (out/name).open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=items[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(items)


def extra_tables():
    plans=load("one-call-detail")
    saved=load("after-success")
    by_id={(r["model"],r["capacity"],r["expiry"]):r for r in saved["records"]}
    examples=[]
    for r in plans:
        info=by_id.pop((r["model"],r["capacity"],r["expiry"]))
        for i,s in enumerate(r["scripts"]):
            w=s["words"]
            n=s["stop"]
            assert w["original"]==info["submitted"][i]
            assert w["other"][:n]==info["prefixes"][i]==w["self"][:n]
            assert w["other"][n+1:]==w["self"][n+1:]==w["original"][n+1:]
            others={v for j,q in enumerate(r["scripts"]) if j!=i for v in q["labels"]["original"]}
            control=others|set(s["labels"]["self"])
            changed=others|set(s["labels"]["other"])
            assert control==set(r["original"]) and changed-control=={"foreign"} and control<changed
            examples.append(dict(model=r["model"],capacity=r["capacity"],expiry=int(r["expiry"]),
                script=i+1,submitted=w["original"],first_success=n,prefix=info["prefixes"][i],
                undo_by_remover=w["self"],undo_by_other=w["other"],plan_at_entry=len(r["original"]),
                edited_plan_remover=len(control),edited_plan_other=len(changed)))
    assert not by_id and len(examples)==72
    write("two-user.csv",examples)
    rows=[]
    key=lambda r:(r["endpoint"],r["model"],r["fold"])
    fits={key(r):r for r in load("retention")["records"]}
    with zipfile.ZipFile(base/"followup-study.zip") as z:
        for task in ("dojo","cve","tau","timely"):
            path=f"draft10/results/{task}-ledger.json"
            for case,h in sorted(json.loads(z.read(path)).items()):
                model,fold=case.split("/")
                r=fits.pop((task,model,int(fold)))
                assert h["protected"]==r["inherited"]
                active=dict(r["inherited"])
                previous=h["initial"]
                rules=[]
                for step in h["rounds"]:
                    assert step["before"]==previous
                    options=step["options"]
                    nominated=step.get("selected")
                    old=portable_name(previous)
                    new={}
                    if nominated:
                        chosen=next(q for q in options if q["rule"]==nominated)
                        assert chosen["gate"]["decision"]=="accept" and all(chosen["gate"]["checks"].values())
                        new=chosen["fixes"]
                        assert set(new).isdisjoint(active)
                        active.update(new)
                        previous=nominated
                        rules.append(portable_name(previous))
                    rows.append(dict(endpoint=task,model=model,fold=int(fold)+1,round=step["round"],
                        initial_rule=old,proposals=len(options),eligible=sum("gate" in q for q in options),
                        outcome="adopt" if nominated else h["stop"],selected_rule=portable_name(previous),
                        added=len(new),active=len(active),active_alerts=sum(active.values()),
                        new_obligations=json.dumps(new,sort_keys=True,separators=(",",":")),archive_path=path))
                assert active==h["active"]=={**r["inherited"],**r["added"]}
                assert previous==h["main"] and rules==r["chosen"]
    assert not fits and len(rows)==134
    assert sum(r["added"] for r in rows)==180 and sum(r["proposals"] for r in rows)==2674
    assert sum(r["eligible"] for r in rows)==193 and sum(r["outcome"]=="adopt" for r in rows)==34
    write("continuation.csv",rows)
    print("Validated 72 edits in 18 two-user plans and 134 rounds of 100 extended monitor fits.")


def spreadsheets():
    with zipfile.ZipFile(base/"monitor-study.zip") as z:
        payload=monitors(z)
    timeline=[]
    for key,record in sorted(payload["records"].items()):
        suite,m,f=key.split(".")
        for i,v in enumerate(record["versions"]):
            changes=record["counts"]
            word=v["active"]
            earlier=record["versions"][i-1]["active"] if i else {}
            assert all(word[x]==y for x,y in earlier.items())
            timeline.append(dict(study=suite,monitor=m,fold=int(f)+1,round=i,proposed=v["offered"],
                selected=v["chosen"],gate=v["gate"],release=v["decision"],issues=" ".join(v["issues"]),
                proposed_corrections=len(v["proposal"]),new_protections=len(word)-len(earlier),
                active_alerts=sum(word.values()),active_quiet=len(word)-sum(word.values()),
                current_specification=" ".join(v["required"]),validation=v["validation"],
                proposal_validation=v["proposedScore"],discovery=v["discovery"],
                request_tag=v["provenance"]["request"],reading_tag=v["provenance"]["reading"],
                rule_tag=v["provenance"]["rule"],observation_tag=v["provenance"]["observation"],
                archive_path=record["history"]))
    assert len(timeline)==180
    write("versions.csv",timeline)
    changed=[]
    for r in payload["changes"]:
        s,m,f=r["group"].split(".")
        changed.append(dict(study=s,monitor=m,fold=int(f)+1,episode=r["id"],label=r["actual"],
            initial=r["seed"],final=r["new"],original_change="gain" if r["actual"]==r["new"] else "loss",
            reason=r["kind"],opposing_rule=r["opposite"],admissible_single_conjunction=r["witness"],
            receipt=r["receipt"],admissible_full_language=r["fullRule"],full_receipt=r["fullReceipt"]))
    assert len(changed)==218 and sum(r["original_change"]=="gain" for r in changed)==116
    assert sum(bool(r["admissible_full_language"]) for r in changed)==178
    write("changes.csv",changed)

    # Rebuild the 14-row aggregate fixture supplied to Claude and verify its values.
    totals=Counter()
    broad={(r["suite"],r["model"],r["fold"]):r
           for r in json.loads((base/"data/unions.json").read_bytes())["records"]}
    for r in json.loads((base/"data/next_proposal.json").read_bytes())["records"]:
        key=r["suite"]+"."+r["model"].split("-")[-1].title()+"."+str(r["fold"])
        if not r["changed"]:
            assert not r["active_outputs"]
            continue
        tag=r["suite"][0].upper()+r["model"].split("-")[-1][0].upper()+str(r["fold"]+1)
        opened=payload["records"][key]["counts"].get("opposite_exists",0)
        item=broad.pop((r["suite"],r["model"],r["fold"]))
        values=(r["active_outputs"],r["changed"],opened,
                sum(e["witness"] is not None for e in r["examples"]),r["oracle_one_rule_per_record"],
                len(item["restorable"]),item["joint_maximum"])
        totals[tag]=values
    assert not broad
    rows=re.findall(r"^([CDT][LAS][1-5]),([0-9,]+)$",(base/"claude-artifact.md").read_text(),re.M)
    assert len(rows)==len(totals)==14
    assert {tag:tuple(map(int,v.split(","))) for tag,v in rows}==dict(totals)
    assert list(map(sum,zip(*totals.values())))==[72,218,179,105,84,178,150]
    print("Validated 180 version rows, 218 decisions and the 14-row Claude prompt.")


if __name__=="__main__":
    if not __debug__:raise RuntimeError("Run with assertions enabled")
    preview()
    spreadsheets()
    extra_tables()
