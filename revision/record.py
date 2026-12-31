"""Versioned claim, evidence and decision records, PDF sections 4–8."""
from collections import defaultdict
import json
from pathlib import Path
from revision.finite_policy import compare_domains, _weight
from revision.acceptance import gate, Reason, decision_certificate


class Record:
    def __init__(self, request, source):
        self.events = []
        self.claims = {}
        self._retired = set()
        self._pending_retranslations = set()
        self._suspended = set()
        self._gate_dependencies = {}
        self._checked_proofs = {}
        self.request = request
        self.emit("request", text=request, source=source)

    def emit(self, kind, **data):
        if kind in {"adoption","recheck","evidence","claim","release","amendment","definitions","model_table"}:
            raise ValueError(f"{kind} requires the corresponding checked operation")
        return self._append(kind,**data)

    def _append(self, kind, **data):
        item = json.loads(json.dumps(dict(seq=len(self.events), kind=kind, **data)))
        self.events.append(item)
        return item["seq"]

    def claim(self, key, text, origin, role, author, *, parents=(), reason,
              quantifier="forall", scope="", visible=(), **details):
        if key in self.claims or not isinstance(text,str) or not text.strip() or not reason or not author:
            raise ValueError("unique ID, statement, source and reason required")
        if role not in ("required", "forbidden", "undetermined"):
            raise ValueError(role)
        if origin not in ("stated", "interpreted", "assumed", "derived"):
            raise ValueError(origin)
        if origin=="stated":
            if not self.request or text not in self.request or author!="request":
                raise ValueError("stated must quote the recorded request")
            quantifier="clause"
        elif not scope or quantifier not in ("forall","exists"):
            raise ValueError("formal claims need scope and quantifier")
        parents=list(parents)
        if self._retired.intersection(parents):
            raise ValueError("use a current translation, not a superseded premise")
        ancestors=[self.claims[p] for p in parents]
        if origin=="interpreted" and not any(p["origin"]=="stated" for p in ancestors):
            raise ValueError("missing request clause")
        if origin=="derived" and not parents:
            raise ValueError("missing premises")
        sources=sorted({s for p in ancestors for s in p["sources"]} |
                       ({origin} if origin!="derived" else set()))
        idx=self._append("claim",id=key,text=text,origin=origin,sources=sources,
                      role=role,author=author,parents=parents,reason=reason,
                      quantifier=quantifier,scope=scope,visible=visible,**details)
        self.claims[key]=self.events[idx]

    def _proof_signature(self,ref):
        """Bind the proof, definitions and claim revision as checked by the producer."""
        from revision.certificates import digest
        proof=self.events[ref]
        bundle=self.events[proof["bundle"]]
        return digest(json.dumps([proof,bundle,self.claims[proof["claim"]]],sort_keys=True))

    def _checked_proof(self,bundle,*,claim,theorem,**fields):
        """Internal entry point for the trusted, fixed claim-to-Lean translation."""
        definitions=self.events[bundle]
        c=self.claims[claim]
        if definitions["kind"]!="definitions" or c["scope"]!=fields["scope"] or claim in self._retired:
            raise ValueError("unrecognized definitions or superseded claim")
        ref=self.emit("proof",bundle=bundle,checked=True,claim=claim,theorem=theorem,
                      statement=definitions["statements"][theorem],
                      axioms=definitions["dependencies"][theorem],definitions=definitions["digest"],
                      transfer="none",claim_revision=c["seq"],claim_parents=c["parents"],**fields)
        self._checked_proofs[ref]=self._proof_signature(ref)
        return ref

    def evidence(self,key,version,target,mode,value,ref):
        claim=self.claims[key]
        if key in self._retired:
            raise ValueError("superseded claim requires a new revision and fresh evidence")
        if target not in ("code","model","data") or not version or type(value)!=bool:
            raise ValueError("bad evidence target or value")
        if mode not in ("trace","exhaustive","proof") or claim["quantifier"]=="clause":
            raise ValueError("check formal predicates only")
        if type(ref)!=int or not 0<=ref<len(self.events):
            raise ValueError("missing evidence")
        source=self.events[ref]
        if source.get("version")!=version or source.get("scope")!=claim["scope"]:
            raise ValueError("version or scope mismatch")
        if source["kind"]!=mode:
            raise ValueError("evidence kind mismatch")
        if source["seq"]<=claim["seq"]:
            raise ValueError("provide a fresh translation of earlier evidence")
        from revision.gate_study import SCOPE, check_release, validate_trace
        pinned=(claim["scope"]==SCOPE or
                any(e["kind"]=="release" and e["version"]==version for e in self.events))
        if pinned:
            release=check_release(self,version)
            if source["seq"]<=release["seq"] or release["scope"]!=claim["scope"]:
                raise ValueError("wrong release or check predating the release")
            if mode=="exhaustive":
                raise ValueError("no exhaustive checker for the unbounded item domain")
        if mode=="proof" and (target=="code" or source.get("checked") is not True
                              or ref not in self._checked_proofs
                              or self._checked_proofs[ref]!=self._proof_signature(ref)):
            raise ValueError("proof must be checked and cannot silently transfer to code")
        if mode=="trace":
            results=source.get("results")
            if target!="code" or source.get("replay")!="matched":
                raise ValueError("unverified trace")
            if not isinstance(results,dict) or results.get(key) is not value:
                raise ValueError("result missing or different for this trace")
            if "claim_revisions" in source and source["claim_revisions"].get(key)!=claim["seq"]:
                raise ValueError("stale claim on trace")
            if pinned:validate_trace(self,source)
        elif (source.get("target")!=target or source.get("claim")!=key
              or source.get("value") is not value):
            raise ValueError("source must establish this exact target, claim and polarity")
        if mode=="exhaustive" and source.get("complete") is not True:
            raise ValueError("incomplete search")
        status="established" if value else "refuted"
        if mode=="trace" and (value==(claim["quantifier"]=="forall")):
            status="support_only" if value else "nonwitness"
        return self._append("evidence",id=key,version=version,target=target,
                         mode=mode,status=status,ref=ref,scope=claim["scope"])

    def amend(self,key,words,prior,reason):
        if not words or key in self.claims or prior not in self.claims or prior in self._retired or not reason:
            raise ValueError("amendment requires new words, link and reason")
        previous=self.claims[prior]
        if not isinstance(words,str) or not words.strip():raise ValueError("empty amendment")
        if previous["origin"]!="stated":
            raise ValueError("amend the actual stated clause, not a formal obligation")
        if self.request.count(previous["text"])!=1 or words.strip()==previous["text"].strip():
            raise ValueError("ambiguous or unchanged request clause")
        revised=self.request.replace(previous["text"],words,1)
        self.request=revised
        self._append("amendment",text=words,prior=prior,reason=reason,full_request=revised,
                     through=len(self.events)-1)
        self.claim(key,words,"stated","required","request",reason=reason,supersedes=prior)
        self._invalidate(prior,reason)
        for k,c in self.claims.items():
            if k not in self._retired and c["origin"]=="stated" and c["text"] not in revised:
                self._invalidate(k,"quotation no longer present after amendment")

    def _invalidate(self,root,reason):
        if root not in self.claims or root in self._retired or not reason:
            raise ValueError("current dependency and reason required")
        affected={root}
        for key,c in self.claims.items():
            if affected.intersection(c["parents"]):affected.add(key)
        active=next((e["active"] for e in reversed(self.events) if e["kind"]=="adoption"),[])
        # A change in the protected set can reopen a decision even if the
        # meaning of the candidate did not change. Preserve its descriptive
        # evidence and suspend its adoption until it passes the gate again.
        suspended=set()
        while True:
            more={k for k in active if self._gate_dependencies.get(k,set()) &
                  (affected|suspended)}-affected-suspended
            if not more:break
            suspended.update(more)
        newly_affected=affected.intersection(active)-self._retired-self._gate_dependencies.keys()
        self._suspended.update(suspended)
        self._suspended.difference_update(affected)
        self._pending_retranslations.update(newly_affected)
        self._retired.update(affected)
        self._append("recheck",root=root,affected=sorted(affected),reason=reason,
                     awaiting_translation=sorted(newly_affected),suspended=sorted(suspended))

    def snapshot(self,version,*,through=None):
        """Historical views preserve the findings as of the selected event."""
        if through is None:through=len(self.events)-1
        if type(through)!=int or not 0<=through<len(self.events):
            raise ValueError("invalid event index")
        state=defaultdict(set)
        refs=defaultdict(list)
        active=[]
        pending=set()
        awaiting=set()
        suspended=set()
        for e in self.events:
            if e["seq"]>through:break
            if e["kind"]=="adoption":
                active=e["active"]
                awaiting.discard(e.get("amended"))
                suspended.difference_update(active)
            if e["kind"]=="recheck":
                pending.update(e["affected"])
                awaiting.update(e["awaiting_translation"])
                suspended.update(e["suspended"])
                suspended.difference_update(pending)
                active=[k for k in active if k not in pending|suspended]
                for k in e["affected"]:
                    for t in ("model","code","data"):
                        state[k,t].clear()
                        refs[k,t].clear()
            if e["kind"]=="evidence" and e["version"]==version:
                pair=e["id"],e["target"]
                refs[pair].append(e["seq"])
                if e["status"] in ("established","refuted"):state[pair].add(e["status"])
        def status(k,t):
            s=state[k,t]
            return "investigate" if len(s)>1 else next(iter(s),"open")
        entries={}
        for k,c in self.claims.items():
            if c["seq"]>through or c["origin"]=="stated":continue
            fields={t:status(k,t) for t in ("code","model","data")}
            mismatch={fields["model"],fields["code"]}=={"established","refuted"}
            role=c["role"]
            desc=fields["code"]
            verdict="open"
            if "investigate" in fields.values():verdict="investigate"
            elif desc!="open" and k in active and role!="undetermined":
                verdict="met" if (role=="required")== (desc=="established") else "violation"
            entries[k]=dict(**fields,role=role,active=k in active,recheck=k in pending,
                            requires_new_gate=k in suspended,verdict=verdict,
                            correspondence_review=mismatch,
                            evidence={t:refs[k,t] for t in fields})
        def normalized(k):
            return ("¬" if self.claims[k]["role"]=="forbidden" else "")+k
        return dict(version=version,through=through,awaiting_translation=sorted(awaiting),
                    suspended=sorted(suspended),
                    QD=[normalized(k) for k,c in self.claims.items()
                        if c["seq"]<=through and k not in pending and c["origin"]=="interpreted" and "assumed" not in c["sources"]
                        and c["role"]!="undetermined"],
                    Qi=[normalized(k) for k in active],judgements=entries)

    def initialize(self,keys,models,reason,*,evidence=()):
        """Set the declared baseline once. This is a declared premise, not a discovery."""
        if any(e["kind"]=="adoption" for e in self.events):
            raise ValueError("use the extension gate for an existing specification")
        return self._activate(keys,models,reason,initial=True,evidence=evidence)

    def adopt(self,keys,models,reason,*,justification=None,prediction=None,outcomes=None):
        """One strict addition to the current specification."""
        return self._activate(keys,models,reason,initial=False,justification=justification,
                              prediction=prediction,outcomes=outcomes)

    def translate_amendment(self,keys,models,reason,*,prior):
        """Request a new reading of one obligation after an explicit amendment."""
        return self._activate(keys,models,reason,initial=False,amended=prior)

    def _activate(self,keys,models,reason,*,initial,evidence=(),justification=None,amended=None,
                  prediction=None,outcomes=None):
        keys=tuple(keys)
        if not isinstance(reason,str) or not reason.strip() or not keys or len(set(keys))!=len(keys):
            raise ValueError("explicit adoption required")
        if any(not isinstance(m,str) or not m.strip() or not isinstance(row,dict) or
               any(row.get(k) is not None and type(row[k]) is not bool for k in keys)
               for m,row in models.items()):
            raise ValueError("use named model rows with Boolean or unknown values")
        retired=self._retired.intersection(keys)
        if retired:
            self.emit("defer",proposed=keys,reason="superseded claims",affected=sorted(retired))
            return False
        last=next((e for e in reversed(self.events) if e["kind"]=="adoption"),None)
        previous=last["active"] if last else []
        dropped=set(previous).difference(keys,self._retired,self._suspended)
        if dropped:
            self.emit("defer",proposed=keys,reason="implicit withdrawal",affected=sorted(dropped))
            return False
        if len({self.claims[k]["scope"] for k in (*keys,*previous)})!=1:
            self.emit("defer",proposed=keys,reason="requires a domain comparison")
            return False
        if last:
            prior=last["model_values"]
            if set(prior)!=set(models) or any(
                    prior[m][k] is not None and prior[m][k] is not models[m].get(k)
                    for m in prior for k in previous if k not in self._retired and k in keys):
                self.emit("defer",proposed=keys,reason="changed model family or retained facts")
                return False
        for key in keys:
            c=self.claims[key]
            if any(self.snapshot(v)["judgements"].get(key,{}).get("verdict")=="investigate"
                   for v in {e["version"] for e in self.events if e["kind"]=="evidence"}):
                self.emit("defer",proposed=keys,reason="conflicting evidence",claim=key)
                return False
            if c["origin"]=="stated" or c["role"]=="undetermined":
                raise ValueError("only formal obligations can be adopted")
        # Preserve these judgments even if the joint witness search fails.
        # Keys are immutable claim revisions. A trigger belongs to just the
        # proposed property, not to the entire model.
        retained=[k for k in previous if k not in self._retired|self._suspended]
        added=[k for k in keys if k not in retained]
        trigger_for=added[0] if not initial and len(added)==1 and amended is None else None
        facts={m:{k:row.get(k) for k in keys} for m,row in models.items()}
        triggers={m:row.get("trigger") for m,row in models.items()} if trigger_for else {}
        if any(t is not None and type(t) is not bool for t in triggers.values()):
            raise ValueError("invalid trigger")
        conflicts=[]
        for earlier in self.events:
            if earlier["kind"]!="model_table":continue
            for m,prior in earlier["facts"].items():
                if m not in facts:continue
                for k,old in prior.items():
                    if k in facts[m] and old is not None and facts[m][k] is not old:
                        conflicts.append([earlier["seq"],m,k])
                if trigger_for and trigger_for==earlier["trigger_for"]:
                    old=earlier["triggers"][m]
                    if old is not None and triggers[m] is not old:
                        conflicts.append([earlier["seq"],m,"trigger"])
        if conflicts:
            self.emit("defer",proposed=keys,reason="conflicting or withdrawn model evidence",
                      conflicts=conflicts,new_rows=facts,triggers=triggers)
            return False
        table=self._append("model_table",facts=facts,triggers=triggers,trigger_for=trigger_for,
                           claim_revisions={k:self.claims[k]["seq"] for k in keys})
        def witnesses(subset):
            return [m for m,row in models.items() if all(
                row.get(k) is (self.claims[k]["role"]=="required") for k in subset)]
        feasible=witnesses(keys)
        if not feasible:
            core=list(keys)
            for k in keys:
                if not witnesses([p for p in core if p!=k]):core.remove(k)
            self.emit("defer",proposed=keys,no_joint_witness_in=list(models),table=table,
                      unsupported_subset=core,reason=reason)
            return False
        review=None
        mode="declared baseline"
        if not initial:
            if not previous or len(added)!=1:
                self.emit("defer",proposed=keys,reason="initialize a baseline, then review one addition at a time")
                return False
            prop=added[0]
            c=self.claims[prop]
            # An amended request is not a new inference about an unchanged request.
            # Only an explicit replacement of the prior text can use this route.
            if amended is not None:
                replacement=(amended in self._pending_retranslations and
                    self.claims[amended]["scope"]==c["scope"] and
                    any(self._replaces(p,self.claims[amended]["parents"]) for p in c["parents"]))
                if c["origin"]!="interpreted" or not replacement or "assumed" in c["sources"]:
                    self.emit("defer",proposed=keys,reason="no corresponding amended request")
                    return False
                mode="translation of explicit amendment"
            else:
                mode="strict addition"
                if self._pending_retranslations:
                    self.emit("defer",proposed=keys,reason="unresolved amended baseline",
                              pending=sorted(self._pending_retranslations))
                    return False
                if any(self.claims[k]["scope"]!=c["scope"] for k in retained):
                    self.emit("defer",proposed=keys,reason="requires a domain comparison")
                    return False
                # Normalize prohibitions before computing Q and p. Unknown stays unknown.
                def normalize(k,v):
                    if v is None:return None
                    if type(v) is not bool:raise ValueError("invalid model value")
                    return v if self.claims[k]["role"]=="required" else not v
                rows={m:{**{k:normalize(k,row.get(k)) for k in keys},
                         "trigger":row.get("trigger")} for m,row in models.items()}
                if isinstance(justification,Reason) and justification.basis=="operator priority":
                    if not any(self.claims[p]["origin"]=="stated" and
                               self.claims[p]["text"]==justification.reason for p in c["parents"]):
                        justification=None
                assessment=gate(rows,retained,prop,justification,prediction,
                                scope=c["scope"],outcomes=outcomes)
                from revision.certificates import certify
                certificate=decision_certificate("checkedAddition",assessment)
                checked=certify([certificate])
                definitions=self._append("definitions",**checked)
                review=self.emit("gate",change=mode,active=retained,proposed=prop,
                                 claim_revision=c["seq"],prior_adoption=last["seq"],bundle=definitions,
                                 normalized_rows=rows,result=assessment,table=table,
                                 statement=certificate[1],proof_digest=checked["digest"],
                                 toolchain=checked["toolchain"],sources=checked["sources"],
                                 axioms=checked["dependencies"][certificate[0]],
                                 model_scope="supplied finite table, validity of its inputs is a premise")
                if assessment["decision"]!="accept":
                    self.emit(assessment["decision"],proposed=keys,reason="acceptance gate",review=review)
                    return False
                self._gate_dependencies[prop]=set(retained)
                self._suspended.discard(prop)
        self._append("adoption",active=keys,witnesses=feasible,reason=reason,mode=mode,table=table,
                  review=review,evidence=list(evidence),amended=amended,
                  model_values={m:{k:row.get(k) for k in keys} for m,row in models.items()},
                  witness_values={m:{k:models[m][k] for k in keys} for m in feasible})
        self._pending_retranslations.discard(amended)
        return True

    def _replaces(self,key,parents):
        while self.claims[key]["origin"]=="stated" and "supersedes" in self.claims[key]:
            c=self.claims[key]
            amendment=self.events[c["seq"]-1]
            if (amendment["kind"]!="amendment" or amendment["prior"]!=c["supersedes"] or
                    amendment["text"]!=c["text"]):
                return False
            key=amendment["prior"]
            if key in parents:return True
        return False

    def save(self,path):
        # Never replace or truncate a previous record.
        with Path(path).open("x") as out:
            for event in self.events:print(json.dumps(event,ensure_ascii=False),file=out)


def relation(rows,a,b):
    """Scoped to the explicitly enumerated model universe."""
    witnesses={}
    for name,row in rows.items():
        if type(row.get(a))!=bool or type(row.get(b))!=bool:return "unsettled",{}
        witnesses.setdefault(str(int(row[a]))+str(int(row[b])),name)
    if not witnesses:return "unsettled",{}
    if not all(any(k[i]=="1" for k in witnesses) for i in (0,1)):return "inconsistent premise",witnesses
    if "11" not in witnesses:return "incompatible",witnesses
    if not {"01","10"} & witnesses.keys():return "equivalent",witnesses
    if "10" not in witnesses:return "left stronger",witnesses
    if "01" not in witnesses:return "right stronger",witnesses
    return ("independent" if len(witnesses)==4 else "unsettled"),witnesses


def revision_costs(rows,protected,weights,losses,penalty):
    """Appendix E. Costs are preferences over the supplied finite alternatives."""
    protected=tuple(protected)
    if not _weight(penalty) or not all(_weight(w,positive=True) for w in weights.values()) or not all(_weight(w) for w in losses.values()):
        raise ValueError("invalid cost")
    results=[]
    for name,row in rows.items():
        required=set(protected)|set(weights)|set(losses)
        if any(row.get(k) is False for k in protected):
            results.append(dict(name=name,status="inadmissible"))
        elif any(type(row.get(k))!=bool for k in required):
            results.append(dict(name=name,status="unresolved"))
        else:
            dropped=[k for k in weights if not row[k]]
            lost=[k for k in losses if not row[k]]
            cost=sum(weights[k] for k in dropped)+penalty*sum(losses[k] for k in lost)
            if not _weight(cost):raise ValueError("nonfinite cost")
            results.append(dict(name=name,status="admissible",withdrawn=dropped,lost=lost,cost=cost))
    return sorted(results,key=lambda r:r.get("cost",float("inf")))
