"""Offline adversarial audit of the frozen 15-view queue pilot.

Run python3 -m revision.audit_tags. Only the original cache and normalized JSONL
are read. No gateway, generated code execution or new model calls.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FROZEN = "c78afb037e39c18f7a4af099f0cc39e89d32e69d3a8e392df9ec77752c93cd69"

# Post hoc, manually specified by the reviewing AI. Keys use cache prefix and
# zero-based claim index. These flags describe selected mechanisms, not truth.
FLAGS = {
    ("91d3263f", 1): "expiry_outside_domain",
    ("21aeaa6b", 3): "expiry_outside_domain",
    ("b8cbe06e", 0): "expiry_outside_domain",
    ("b8cbe06e", 2): "unrecognized_input_outside_domain",
    ("b8cbe06e", 3): "reset_is_initial_condition",
    ("c106e33a", 1): "interface_boundary_not_user_prohibition",
    ("21aeaa6b", 0): "request_paraphrased_as_literal",
    ("1b1a25de", 3): "double_undo_open_interpretation",
    ("0c9687e1", 3): "double_undo_code_observation",
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def audit(root=ROOT):
    archive = root / "report/specification-record/role-reviews.jsonl"
    reviews = [json.loads(line) for line in archive.read_text().splitlines()]
    views = {(r["model"], r["version"], r["role"]) for r in reviews}
    require(len(views) == len(reviews) == 15, "missing or duplicated review")
    raw_pairs, claims, tests, anchors = [], [], [], Counter()
    origins = Counter()
    retained = Counter()
    for r in reviews:
        key, model, role = r["key"], r["model"], r["role"]
        cache = json.loads((root / "revision/role-cache" / model / (key + ".json")).read_text())
        context = [cache["model"], cache["messages"], cache["limit"]]
        require(cache["model"] == model and sha256(json.dumps(context).encode()).hexdigest() == key,
                "cache input mismatch")
        raw_pairs.append((key, cache["raw"]))
        prompt, message = [m["content"] for m in cache["messages"]]
        data = json.loads(message)
        require(sha256(data["code"].encode()).hexdigest() == r["code"], "code mismatch")
        fields = {"blind": {"code"}, "auditor": {"request", "code"},
                  "maintainer": {"request", "code", "previous", "change"}}
        require(set(data) == fields[role], "unexpected visible fields")
        if role == "maintainer":
            require(data["previous"] == [a for a in reviews if a["model"] == model and a["version"] == "S0"],
                    "earlier reports differ")
        raw = json.loads(cache["raw"])
        accepted = {e["id"]: e for e in r["events"] if e["kind"] == "claim"}
        rejected = {e["index"]: e["error"] for e in r["events"] if e["kind"] == "quarantine" and "index" in e}
        label = f"{model}/{r['version']}/{role}"
        for i, c in enumerate(raw["claims"]):
            cid = f"proposal{i}"
            clause = c["clause"]
            origin = c["origin"]
            origins[origin] += 1
            require((cid in accepted) != (i in rejected), "unclassified proposal")
            if cid in accepted:
                require(all(c[k] == accepted[cid][k] for k in ("origin", "role", "text")),
                        "archive changed the proposal")
                retained[origin] += 1
                if origin == "interpreted":
                    require(accepted[f"quote{i}"]["text"] == clause, "anchor mismatch")
                    anchors[clause] += 1
            # Classify the literal anchor independently from validator errors.
            sources = {"request": data.get("request", ""), "patch_note": data.get("change", ""),
                       "implementation": data["code"], "instructions": prompt}
            matches = [k for k, s in sources.items() if clause and clause in s]
            require(len(matches) == int(bool(clause)), "ambiguous or unlocated source")
            source = matches[0] if matches else "none"
            claims.append(dict(id=label + "/" + cid, cache_key=key, index=i, origin=origin,
                               role=c["role"], text=c["text"], clause=clause, source=source,
                               error=rejected.get(i), flag=FLAGS.get((key[:8], i))))
        observed = [e for e in r["events"] if e["kind"] == "test"]
        actions = raw["test"]
        valid = all((type(a) is int and a > 0) or a in ("P", "U") for a in actions)
        require(len(observed) == int(valid), "recorded test eligibility differs")
        overflow = None
        if valid:
            events = observed[0]["events"]
            require([e["input"] for e in events] == actions, "trace mismatch")
            overflow = any(len(e["public"]) > 10 for e in events)
            require(overflow == observed[0]["overflow"], "incorrect overflow classification")
        tests.append(dict(id=label + "/test", version=r["version"], inputs=actions,
                          valid=valid, overflow=overflow))
    digest = sha256(json.dumps(sorted(raw_pairs)).encode()).hexdigest()
    require(digest == FROZEN, "manual coding applies only to the original 15 reports")
    leaks = [c for c in claims if c["source"] not in ("request", "none")]
    kept_expiry = [c for c in claims if not c["error"] and c["flag"] == "expiry_outside_domain"]
    test_counts = {}
    for version in ("S0", "S1"):
        group = [t for t in tests if t["version"] == version]
        test_counts[version] = dict(submitted=len(group), executable=sum(t["valid"] for t in group),
                                    overflow=sum(t["overflow"] is True for t in group))
    return dict(
        scope="One raw answer per model and view. All counts describe this fixed pilot.",
        coding="Source uses literal substring matching. Flags are post hoc AI review annotations, "
               "without independent human validation. Unflagged claims remain unassessed.",
        digest=digest, reports=len(reviews), claims=len(claims), raw=origins,
        structurally_retained={k: retained[k] for k in origins}, quarantined_claims=origins-retained,
        distinct_anchors=len(anchors), anchor_occurrences=anchors,
        nonrequest_anchor_counts=Counter(c["source"] for c in leaks),
        nonrequest_anchor_ids=[c["id"] for c in leaks],
        retained_expiry_claims=[c["id"] for c in kept_expiry],
        test_counts=test_counts, tests=tests, proposals=claims)


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
