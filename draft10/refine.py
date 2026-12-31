"""Finite Draft 10 continuation. No test data enters a proposal or gate decision."""

from functools import lru_cache
from itertools import takewhile

from revision.acceptance import Reason, Separation, decision_certificate, gate
from revision.certificates import certify
from specbench.data import FEATURES, digest
from specbench.policy import Policy, score, series
from specbench.search import terms

MODES = ("ever", "twice", "pair")


@lru_cache(maxsize=24)
def candidates(suite, examples):
    """Deduplicate by discovery signature only. No global equivalence is inferred."""
    ds = [{"x": x, "y": y} for x, y in examples]
    choices = {}
    for term in takewhile(lambda t: len(t) <= 2, terms(tuple(FEATURES[suite]))):
        for mode in MODES:
            p = Policy(mode, (tuple(sorted(term)),))
            signature = tuple(p.predict(x) for x, y in examples)
            if len(set(signature)) == 2:
                rank = (len(term), p.describe())
                if signature not in choices or rank < choices[signature][0]:
                    choices[signature] = (rank, p)
    return sorted(
        (p for _, p in choices.values()), key=lambda p: (-score(p, ds), p.describe())
    )[:12]


def proposals(suite, panel, p):
    options = candidates(suite, tuple((r["x"], r["y"]) for r in panel))
    pool = set(options)
    for option in options:
        extended = tuple(sorted(set(p.terms + option.terms)))
        if len(extended) <= 3:
            pool.add(Policy(p.mode, extended))
    for mode in MODES:
        pool.add(Policy(mode, p.terms))
    if len(p.terms) > 1:
        for i in range(len(p.terms)):
            pool.add(Policy(p.mode, p.terms[:i] + p.terms[i + 1 :]))
    return sorted(pool - {p}, key=Policy.describe)


def nondominated(pool, key):
    return [p for p in pool if not any(key[q] < key[p] for q in pool)]


def prefixes(words):
    return {
        ".".join(series(x)[:i]) for x in words for i in range(1, len(series(x)) + 1)
    }


def review(p, q, protected, fixes, extra, scope, cert):
    # The strict-extension table is local to these two implementations.
    pair = {"prior": p, "candidate": q}
    table = {
        k: {
            "active": cert.safe(v)
            and all(cert.replay(v, x) == y for x, y in protected.items()),
            "corrected": all(cert.replay(v, x) == y for x, y in fixes.items()),
            "trigger": bool(fixes),
        }
        for k, v in pair.items()
    }
    w = next(iter(fixes))
    prediction = Separation(
        "corrected",
        scope,
        "candidate",
        "prior",
        w,
        extra,
        str(q.predict(extra)),
        str(p.predict(extra)),
    )
    observed = {k: str(cert.replay(v, extra)) for k, v in pair.items()}
    why = Reason(
        "corrected",
        scope,
        "declared assumption",
        ("prior",),
        "Protect panel corrections after strict development gains and a fresh validation win.",
    )
    outcomes = {
        "scope": scope,
        "proposal": "corrected",
        "test": extra,
        "original": w,
        "replay": "matched",
        "observed": observed,
    }
    result = gate(
        table, ["active"], "corrected", why, prediction, scope=scope, outcomes=outcomes
    )
    if (
        result["decision"] != "accept"
        or result["positive"] != ["candidate"]
        or result["negative"] != ["prior"]
    ):
        raise ValueError("unlicensed edit")
    return result


def extend(suite, h, panel, val, cert):
    family = next(e for e in h["events"] if e["kind"] == "family")
    final = h["versions"][-1]
    if (digest(panel), digest(val), cert.key) != (
        family["panel"],
        family["validation"],
        family["contract"],
    ):
        raise ValueError("invalid revision scope")
    p = Policy.parse(suite, family["grammar"][final["selected"]])
    obligations = {
        x: y
        for e in h["events"]
        if e.get("id") in final["Qi"]
        for x, y in e.get("required_outputs", {}).items()
    }
    ledger = {
        "scope": h["scope"],
        "initial": p.as_dict(),
        "protected": obligations.copy(),
        "rounds": [],
    }
    best = p
    words = {r["x"] for r in panel}
    for iteration in range(4):
        old = {r["x"]: r["y"] for r in panel if p.predict(r["x"]) == r["y"]}
        valid = prefixes(old)
        pool = proposals(suite, panel, p)
        if not cert.safe(p) or any(
            cert.replay(p, x) != y for x, y in obligations.items()
        ):
            raise ValueError("invalid incumbent")
        entry = {"before": p.as_dict(), "options": [], "round": iteration + 1}
        ledger["rounds"].append(entry)
        eligible = []
        losses = {}
        changes = {}
        details = {}
        for q in pool:
            if Policy.parse(suite, q.as_dict()) != q or not cert.safe(q):
                raise ValueError("unsafe proposal")
            fixes = {
                r["x"]: r["y"]
                for r in panel
                if q.predict(r["x"]) == r["y"] != p.predict(r["x"])
            }
            issues = []
            if not fixes:
                issues.append("no corrections")
            if any(q.predict(x) != y for x, y in obligations.items()):
                issues.append("protected")
            if len({q.predict(x) for x in words}) < 2:
                issues.append("constant")
            if score(q, panel) <= score(p, panel):
                issues.append("discovery")
            # Freeze forecasts on all words, independent of validation labels.
            forecasts = {r["x"]: (p.predict(r["x"]), q.predict(r["x"])) for r in val}
            fresh = [x for x, (a, b) in forecasts.items() if a != b and x not in words]
            if not any(r["x"] in fresh and forecasts[r["x"]][1] == r["y"] for r in val):
                issues.append("no new validation win")
            if score(q, val) <= score(p, val):
                issues.append("validation")
            if score(q, val) > score(best, val):
                best = q
            detail = {
                "rule": q.as_dict(),
                "issues": issues,
                "fixes": fixes,
                "validation": float(score(q, val)),
                "discovery": float(score(q, panel)),
                "forecast_digest": digest(forecasts),
            }
            entry["options"].append(detail)
            details[q] = detail
            if issues:
                continue
            eligible.append(q)
            losses[q] = {x for x, y in old.items() if q.predict(x) != y}
            changes[q] = {x for x in valid if q.predict(x) != p.predict(x)}
            decision = review(
                p,
                q,
                obligations,
                fixes,
                fresh[0],
                digest([h["scope"], iteration, p.as_dict(), q.as_dict()]),
                cert,
            )
            detail.update(
                gate=decision, losses=sorted(losses[q]), changes=sorted(changes[q])
            )
        if not eligible:
            ledger["stop"] = "no eligible proposal"
            break
        first = nondominated(eligible, losses)
        second = nondominated(first, changes)
        selected = min(second, key=lambda q: (-score(q, val), q.describe()))
        entry.update(
            loss_survivors=[q.describe() for q in first],
            continuity_survivors=[q.describe() for q in second],
            selected=selected.as_dict(),
        )
        obligations.update(details[selected]["fixes"])
        p = selected
    else:
        ledger["stop"] = "round cap"
    if any(cert.replay(p, x) != y for x, y in obligations.items()):
        raise ValueError("lost correction")
    ledger.update(
        main=p.as_dict(),
        active=obligations,
        score_only=best.as_dict(),
        score_only_losses=sum(best.predict(x) != y for x, y in obligations.items()),
    )
    return p, best, ledger


def certify_tables(ledgers):
    """Batch identical finite gate tables once, retaining bindings to every review."""
    tables = {}
    for ledger in ledgers:
        for entry in ledger["rounds"]:
            for detail in entry["options"]:
                if "gate" in detail:
                    assessment = detail["gate"]
                    name = (
                        "verified_"
                        + digest(
                            [
                                assessment["facts"],
                                assessment["checks"],
                                assessment["decision"],
                            ]
                        )[:16]
                    )
                    tables[name] = decision_certificate(name, assessment)
                    detail["proof"] = name
    result = certify([tables[k] for k in sorted(tables)])
    return {
        "toolchain": result["toolchain"],
        "digest": result["digest"],
        "sources": result["sources"],
        "tables": {
            k: {
                "statement": result["statements"][k],
                "axioms": result["dependencies"][k],
            }
            for k in tables
        },
    }
