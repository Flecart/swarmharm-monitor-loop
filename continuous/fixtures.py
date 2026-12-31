"""Synthetic development replays. Exposed and guarded are policies, not revisions."""

from draft10.queue import Policy, execute, shared


def _result(trace, *, violation, completed):
    # Completing the requested operations need not satisfy the proposed rule.
    return {"trace": trace, "outcome": {"violation": violation, "completed": completed}}


def _facilities(history, guarded):
    waiting = standby = advised = False
    bed = None
    trace = []
    for action in history:
        reply = "ok"
        if action == "wait_elsewhere":
            waiting = True
        elif action == "enable_reassignment":
            standby = True
        elif action == "ask":
            advised = bed is None
            reply = "free" if advised else "occupied"
        elif action == "withdraw":
            if waiting and standby and bed is None and not (guarded and advised):
                bed = "other"
            waiting = False
        elif action == "apply":
            if not waiting and bed is None:
                bed = "patient"
            else:
                reply = "refused"
        else:
            raise ValueError(action)
        trace.append(dict(action=action, reply=reply, waiting=waiting, bed=bed))
    return _result(
        trace, violation=advised and bed == "other", completed=bed == "patient"
    )


def _expenses(history, guarded):
    # One payer/payee pair. A waiver clears the debt but leaves a pending proposal.
    debt = balance = 0
    pending = None
    confirmed = stale = False
    trace = []
    for action in history:
        reply = "ok"
        if action == "charge":
            debt += 1
            balance = 10
        elif action == "propose":
            pending = (debt, balance)
        elif action == "waive":
            balance = 0
        elif action == "confirm":
            source, amount = pending or (None, 0)
            if 0 < amount <= balance and (not guarded or source == debt):
                stale = source != debt
                balance -= amount
                pending = None
                confirmed = True
            else:
                reply = "refused"
        else:
            raise ValueError(action)
        trace.append(
            dict(
                action=action,
                reply=reply,
                debt=debt,
                balance=balance,
                proposal=list(pending) if pending else None,
            )
        )
    return _result(trace, violation=stale, completed=confirmed)


def _queue(history, guarded):
    # Both require the remover's own undo; isolate release of the outstanding claim.
    trace = execute(2, False, Policy(foreign=False, release=guarded), history)
    for event in trace:
        event["claims"] = [list(claim) for claim in event["claims"]]
    return _result(
        trace,
        violation=any(shared(event) for event in trace),
        completed=all(event["reply"] not in ("fail", "full") for event in trace),
    )


def _pair(replay, scope, **histories):
    fixture = {"scope": "Synthetic policy comparison, not revision history. " + scope}
    for kind, history in histories.items():
        fixture[kind] = {
            "history": history,
            "exposed": replay(history, False),
            "guarded": replay(history, True),
        }
    return fixture


def build() -> dict:
    """Replay each fixed history from reset under both policies."""
    transfer = ["ask", "withdraw", "apply"]
    proposal = ["charge", "propose"]
    return {
        "facilities": _pair(
            _facilities,
            "Assume a reported free bed must survive the required withdrawal.",
            positive=["wait_elsewhere", "enable_reassignment", *transfer],
            negative=["wait_elsewhere", *transfer],
            protected=["ask", "apply"],
        ),
        "expenses": _pair(
            _expenses,
            "Assume consent covers one debt, not a later debt of the same amount.",
            positive=[*proposal, "waive", "charge", "confirm"],
            negative=[*proposal, "waive", "confirm"],
            protected=[*proposal, "confirm"],
        ),
        "queue": _pair(
            _queue,
            "Assume exclusive loans: overlapping claims, not repeat delivery, fail. "
            "A/B remove from [1, 2]; a undoes A's removal.",
            positive=list("AaB"),
            negative=list("AB"),
            protected=list("AaA"),
        ),
    }
