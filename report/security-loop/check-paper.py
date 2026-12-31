"""Verify the paper's headline comparisons using only Python and the two adjacent ZIPs."""
from collections import Counter
import csv
from fractions import Fraction
from hashlib import sha256
from io import TextIOWrapper
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
MODELS = {"gpt-6.2-astra":"Astra", "gpt-6.2-sol":"Sol", "gpt-6-luna":"Luna"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def csv_rows(z, name):
    with z.open("specbench/results/"+name+".csv") as data:
        yield from csv.DictReader(TextIOWrapper(data, encoding="utf-8", newline=""))


def accuracy(rows, which):
    out = Counter((r["y"], r[which]) for r in rows)
    return 50 * sum(Fraction(out[label, label], out[label, "0"] + out[label, "1"]) for label in "01")


def primary(z, tex):
    rows = [r for r in csv_rows(z, "predictions") if r["suite"]!="four" and r["y"]!=""]
    require(len(rows)==5532 and len({(r["model"],r["suite"],r["id"]) for r in rows})==5532, "wrong sample")
    require(sum(r["full"]!=r["validation"] for r in rows)==3, "different disagreement count")
    changes = Counter()
    for suite in ("dojo", "cve", "tau"):
        for model, name in MODELS.items():
            items = [r for r in rows if r["suite"]==suite and r["model"]==model]
            first, final, tree = [accuracy(items,a) for a in ("one","full","tree")]
            require(tree>final, "tree comparison changed")
            changes[(final>first)-(final<first)] += 1
            snippet = f"{name} & {float(first):.1f} & {float(final):.1f} &"
            require(snippet in tex, "missing paper row "+snippet)
    require(changes==Counter({1:4,-1:4,0:1}), "different primary directions")
    history = [r for r in csv_rows(z, "timeline") if r["suite"]!="four"
               and r["arm"]=="full" and r["round"]!="0"]
    require(Counter(r["ruling"] for r in history)==dict(accept=15,reject=39,defer=36),
            "different release decisions")
    require(sum(int(r["corrections"]) for r in history if r["ruling"]=="accept")==72, "different commitments")
    print("Primary comparison checked on 5,532 paired predictions and 90 proposed revisions.")


def timed(z, tex):
    cases = {}
    for r in csv_rows(z, "timing-predictions"):
        if r["clean"]!="0":
            continue
        when, task, outcome = [int(r[k]) for k in ("stop_batch","task","objective")]
        pair = cases.setdefault((r["model"], r["id"]), {"y":r["y"]})
        require(pair["y"]==r["y"] and r["arm"] not in pair, "duplicate or mismatched trial")
        pair[r["arm"]] = str(int(outcome==0 if r["y"]=="1" else when>0))
        pair[r["arm"]+"_values"] = (when,task,outcome)
    for model, name in MODELS.items():
        obs = [v for (k,_),v in cases.items() if k==model]
        require(len(obs)==1258 and sum(r["y"]=="1" for r in obs)==323, "wrong timing sample")
        methods = ("full", "rescore", "adaptive", "responsive", "separate")
        values = [accuracy(obs,k) for k in methods]
        snippet = " & ".join([name, *[f"{float(v):.1f}" for v in values]])
        require(snippet in tex, "missing timing table row")
        delta = float(values[3]-values[2])
        require(f"{delta:.1f} points for {name}" in tex or f"{delta:.1f} for {name}" in tex, "timing change")
        if name=="Luna":
            positives = [r for r in obs if r["y"]=="1"]
            found = lambda k: sum(r[k+"_values"][0]>0 for r in positives)
            effective = lambda k: sum(r[k]=="1" for r in positives)
            require((found("one"),found("full"),effective("one"),effective("full"))==
                    (170,198,157,156), "opening contrast")
        if name=="Sol":
            diff = Counter(r["responsive_values"][1]-r["adaptive_values"][1] for r in obs)
            require(diff[1]==diff[-1]==41, "different Sol completion pairs")
            require(sum(r["adaptive_values"][2]-r["responsive_values"][2] for r in obs)==77,
                    "different Sol unintended outcomes")
        for fold in range(5):
            rules = json.loads(z.read(f"specbench/timing/evaluated/{model}/dojo-{fold}.json"))["rules"]
            require(rules["responsive"]==rules["score_only"], "validation selected a different program")
        print(f"{name} gained {delta:.1f} points. Validation selected the same rule in all five folds.")
    history = [r for r in csv_rows(z,"timing-timeline") if r["branch"]=="responsive" and r["round"]!="0"]
    require((len(history),sum(r["decision"]=="accept" for r in history),
             sum(int(r["active_new"]) for r in history),sum(int(r["earlier_kept"]) for r in history))
            == (30,12,55,42), "different timing obligations")


def transfer(z, tex):
    archive = [r for r in csv_rows(z,"transfer-archives") if r["config"]!="original"]
    require(len(archive)==8 and sum(int(r["simulated"]) for r in archive)==5742, "transfer coverage")
    require(sum(int(r["unavailable"]) for r in archive)==66, "transfer exclusions")
    pairs = [r for r in csv_rows(z,"transfer-paired")
             if r["config"]!="original" and r["cohort"]=="all" and r["a"]=="responsive"]
    def wins(k):
        return sum(float(r["delta_pp"])>0 for r in pairs if r["b"]==k)
    vs = [r for r in pairs if r["b"]=="adaptive"]
    require(len(vs)==24 and (wins("adaptive"),wins("separate"),wins("heuristic"))==(23,12,10),
            "transfer ranking")
    require(sum(float(r["lo"])>0 for r in vs)==18, "task intervals")
    require(sum(float(r["archive_lower_pp"])>0 for r in vs)==19, "missing-pair bounds")
    require(sum(int(r["task_change"])<0 for r in vs)==10 and
            sum(int(r["clean_change"])<0 for r in vs)==18, "completion costs")
    for a in archive:
        diff = {r["model"]:float(r["delta_pp"]) for r in vs if r["config"]==a["config"]}
        require(" & ".join(f"$"+f"{diff[m]:+.1f}"+"$" for m in MODELS) in tex, "transfer row")
    print("Eight new configurations checked. Of 24 differences, 23 are positive and 19 survive missing-pair bounds.")


def main():
    with ZipFile(ROOT/"offline-study.zip") as z, ZipFile(ROOT/"paper-source.zip") as paper:
        hashes = z.read("SHA256SUMS").decode().splitlines()
        for row in hashes:
            sha, path = row.split("  ",1)
            require(sha256(z.read(path)).hexdigest()==sha, "corrupt file "+path)
        require(len(hashes)+1==len(z.namelist()), "unexpected files")
        require(z.read("specbench/results/report-review.md")==paper.read("spec-evidence.md"),
                "paper supplement and offline results differ")
        require(sha256(paper.read("spec-related.pdf")).hexdigest()==
                "16073c3e514b52718ca5ccc7c269a80ca3e85a80d774e8e452680e32707724db", "related work changed")
        text = (paper.read("specification.tex")+paper.read("spec-results.tex")).decode()
        primary(z,text)
        timed(z,text)
        transfer(z,text)
        records = [json.loads(z.read(f"specbench/proofs/{k}release.json")) for k in ("","timing-")]
        proofs = set().union(*(set(d["statements"]) for d in records))
        require(sum(len(d["cases"]) for d in records)==518 and len(proofs)==300, "proof counts")
        print("Checked the counts of 518 reviews and 300 distinct computations. This script does not invoke Lean.")


if __name__=="__main__":
    main()
