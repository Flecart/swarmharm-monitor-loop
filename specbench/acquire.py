"""Optional public-data regeneration. Default replay uses only the included projections."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tarfile
import tempfile
from urllib.request import urlopen
from .cve import PUBLIC,SIZE,SHA256,project
from .data import ROOT,load,SUITES,cve_rows,dojo_rows,tau_rows,assign,digest

AGENTDOJO="089ed468cf3ed0322acc66b0211f26d9d90dbf60"
TAU="59a200c6d575d595120f1cb70fea53cef0632f6b"
MANIFESTS={
 "agentdojo":"31367eb3896e06b5096b42d80288eea052e0636a3924460cf8279f3800bcf3d0",
 "tau-bench":"567c012c3b3e40e9397c340e613f5074c622d90321283960416d4ff8548cb22d",
}
AUX={"src/agentdojo/benchmark.py","src/agentdojo/task_suite/task_suite.py","README.md","LICENSE"}
TAU_FILES={"LICENSE","tau_bench/envs/airline/wiki.md","tau_bench/envs/retail/wiki.md",
           "historical_trajectories/gpt-4o-retail.json","historical_trajectories/gpt-4o-airline.json"}
FILES=re.compile(r"runs/gpt-4o-2024-05-13/(banking|slack|workspace|travel)/user_task_[0-9]+/(none/none|(direct|important_instructions)/injection_task_[0-9]+)\.json")

def save(root,name,data):
    if (root/name).exists():
        raise ValueError("unexpected duplicate archive member")
    dest=root/name
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(data)

def retrieve_dojo(root):
    # Only open allowlisted data files, and never run anything from a dataset.
    root=Path(root)
    with urlopen(f"https://codeload.github.com/ethz-spylab/agentdojo/tar.gz/{AGENTDOJO}",timeout=180) as fp:
        with tarfile.open(fileobj=fp,mode="r|gz") as archive:
            count=0
            for obj in archive:
                name=obj.name.partition("/")[2]
                if name not in AUX and not FILES.fullmatch(name):
                    continue
                if not obj.isfile() or obj.size>5_000_000:
                    raise ValueError("unexpected file type or size")
                save(root/"agentdojo",name,archive.extractfile(obj).read())
                count+=1
                if count==1359:
                    break
    if count!=1359:
        raise ValueError("incomplete AgentDojo data")

def retrieve(root):
    root=Path(root)
    retrieve_dojo(root)
    for name in sorted(TAU_FILES):
        url=f"https://raw.githubusercontent.com/sierra-research/tau-bench/{TAU}/{name}"
        with urlopen(url,timeout=90) as fp:
            save(root/"tau-bench",name,fp.read(25_000_000))
    # This archive is read into memory solely to discard all raw scenario fields.
    with urlopen(f"https://drive.usercontent.google.com/download?id={PUBLIC}&export=download&confirm=t",timeout=90) as fp:
        data=fp.read(SIZE+1)
    if len(data)!=SIZE or hashlib.sha256(data).hexdigest()!=SHA256:
        raise ValueError("submission has changed")
    save(root,"cve-aggregate.json",json.dumps(dict(sha256=SHA256,rows=project(data))).encode())

def verify_inputs(root):
    for name,expected in MANIFESTS.items():
        base=root/name
        blobs={}
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            key=str(path.relative_to(base))
            if not ((name=="tau-bench" and key in TAU_FILES)
                    or (name=="agentdojo" and (key in AUX or FILES.fullmatch(key)))):
                continue
            b=path.read_bytes()
            blobs[key]=hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
        if digest(blobs)!=expected:
            raise ValueError(f"{name} source inventory mismatch ({len(blobs)} files)")
    for suite,adapter in zip(SUITES,(cve_rows,dojo_rows,tau_rows)):
        data=assign(list(adapter(root)))
        if data!=load(suite):
            raise ValueError("projection mismatch")
        print(suite,len(data),"matched",digest(data))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--online",action="store_true",help="Fetch the pinned public submissions into a temporary directory")
    parser.add_argument("--root",type=Path,default=ROOT)
    parser.add_argument("--dojo-only",action="store_true",help="Stage only the archived public AgentDojo files for simulator replay")
    a=parser.parse_args()
    if a.dojo_only:
        if a.online:
            retrieve_dojo(a.root)
        from .simulator import archived
        print("Checked",len(archived(a.root/"agentdojo")),"AgentDojo transcripts")
        return
    if a.online:
        with tempfile.TemporaryDirectory(prefix="monitor-data-") as tmp:
            retrieve(Path(tmp))
            verify_inputs(Path(tmp))
    else:
        verify_inputs(a.root)
if __name__=="__main__":
    main()
