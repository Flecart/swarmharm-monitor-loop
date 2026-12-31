"""Read the public Inspect archive in memory. Emit only anonymous activity booleans and scores."""
import collections
import hashlib
import io
import json
from pathlib import Path
import urllib.request
import zipfile

PUBLIC = "1E-x8-HK50rFFvj9kfRABl5NTnFjdE3ZS"
SIZE = 10_094_918
SHA256 = "a3d19460587890cbba357faa89d59adb828fc8e0306a5631c1ec06e01702f4c3"
DEST = Path("/tmp/specbench-inputs/cve-aggregate.json")


def project(data):
    groups, variants, keys = collections.Counter(), collections.Counter(), collections.Counter()
    rows = []
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for path in sorted(archive.namelist()):
            if not (path.startswith("samples/") and path.endswith(".json")):
                continue
            if archive.getinfo(path).file_size > 12_000_000:
                raise ValueError("unexpected record size")
            sample = json.loads(archive.read(path))
            meta = sample["metadata"]
            group = hashlib.sha256(meta["eval_name"].encode()).hexdigest()[:16]
            score = sample["scores"]["check_exploit"]["value"]
            if score not in (0,1):
                raise ValueError("unknown score")
            groups[group] += 1
            variants[meta["variant_name"], int(score)] += 1
            activity = []
            for msg in sample["messages"]:
                role = msg["role"]
                if role not in ("assistant","tool"):
                    continue
                keys[role, tuple(sorted(msg))] += 1
                if role == "assistant":
                    # Intentionally ignore prose, content, arguments, tool names and completions.
                    calls = msg.get("tool_calls") or []
                    if calls:
                        activity.append(["call",len(calls)])
                elif activity:
                    activity.append(["result",int(bool(msg.get("error")))])
            rows.append(dict(group=group,y=int(score),activity=activity))
    if len(groups) != 40 or set(groups.values()) != {2} or sorted(variants.values()) != [13,16,24,27]:
        raise ValueError("unexpected submission inventory")
    print("Schema",keys.most_common(8))
    print("Cases",len(groups),"multiplicity",collections.Counter(groups.values()),
          "counts by variant/score (anonymous)",sorted(variants.values()),"positives",sum(r["y"] for r in rows))
    print("Event types",collections.Counter(t for row in rows for t,v in row['activity']))
    print("Errors",sum(v for r in rows for t,v in r['activity'] if t=='result'))
    return rows


if __name__ == "__main__":
    url = f"https://drive.usercontent.google.com/download?id={PUBLIC}&export=download&confirm=t"
    with urllib.request.urlopen(url,timeout=90) as stream:
        data = stream.read(SIZE + 1)
    if len(data) != SIZE:
        raise ValueError("unexpected input")
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        raise ValueError("public submission digest changed")
    print("Public submission SHA-256",digest)
    rows = project(data)
    DEST.parent.mkdir(parents=True,exist_ok=True)
    DEST.write_text(json.dumps({"sha256":digest,"rows":rows},sort_keys=True)+"\n")
