"""Private evaluation targets for the missing-state pilot.

Expose the description, seed traces and requested observations to the agent.
Keep the case ID, transition code and evaluation strings on the evaluator side.
The same input suite is used for all variants in each family.
"""
from collections import deque
from dataclasses import dataclass
from random import Random


_DESCRIPTIONS = {
    "queue": (
        "Each test starts with an empty queue. A, B and C insert items of "
        "types 1, 2 and 3 respectively and return 0. The - operation removes "
        "one item and returns its type, or 0 if empty. Initial model: FIFO "
        "with no size limit."
    ),
    "inventory": (
        "Each test starts with 3 units available. + restocks one, - orders "
        "one if available, r requests one, c cancels a request and . idles. "
        "Each operation reports available stock afterwards. Initial model: "
        "+ increments, - decrements to a minimum of zero, r, c and . do nothing."
    ),
}
_SEEDS = {"queue": ("-", "A-", "ABC---"), "inventory": (".", "+--", "----+")}
_ALPHABETS = {"queue": "ABC-", "inventory": "+-rc."}


def _queue(case_id: str, test: str) -> list[int]:
    items = deque(maxlen=3 if case_id == "q2" else None)
    outputs = []
    removed = 0
    for op in test:
        if op != "-":
            items.append("ABC".index(op) + 1)
            outputs.append(0)
        elif not items:
            outputs.append(0)
        else:
            removed += 1
            if case_id == "q2" or (case_id == "q3" and removed % 3 == 0):
                # Successful removals count across empty periods within a test.
                value = items.popleft()
            else:
                value = min(items)
                items.remove(value)
            outputs.append(value)
    return outputs


def _inventory(case_id: str, test: str) -> list[int]:
    available = 3
    requests = deque()
    releases = deque()
    outputs = []
    for step, op in enumerate(test):
        # A release at t precedes the action at t, even if it is an order.
        if case_id == "i3" and requests and requests[0] + 3 == step:
            requests.popleft()
            available += 1
        if releases and releases[0] == step:
            releases.popleft()
            available += 1
        if op == "+":
            available += 1
        elif op == "-" and available:
            available -= 1
        elif op == "r" and available:
            available -= 1
            requests.append(step)
        elif op == "c" and requests:
            requests.popleft()
            if case_id == "i2":
                releases.append(step + 2)
            else:
                available += 1
        outputs.append(available)
    return outputs


def _suite(family: str) -> list[str]:
    """Ten traces per operation mix, all longer than the initial traces."""
    rng = Random({"queue": 2026122301, "inventory": 2026122302}[family])
    # Each string is a multiset of equally likely symbols. Give one family
    # multiple load profiles while keeping generation independent of labels.
    mixes = {
        "queue": ("ABC---", "ABC-", "ABC-----", "AAACCC----", "ABCCC----"),
        "inventory": ("+-rc.", "++-rrrc.", "+---rrc.", "+-rrccc.", "+-rrc...."),
    }
    tests = []
    for mix in mixes[family]:
        obtained = 0
        while obtained < 10:
            test = "".join(rng.choices(mix, k=rng.randint(18, 32)))
            if test in tests:
                continue
            if family == "queue" and (test.count("-") < 4 or len(set(test) - {"-"}) < 2):
                continue
            if family == "inventory" and (test.count("r") < 2 or "c" not in test):
                continue
            tests.append(test)
            obtained += 1
    return tests


@dataclass(frozen=True)
class Case:
    id: str
    family: str

    @property
    def description(self) -> str:
        return _DESCRIPTIONS[self.family]

    @property
    def seed(self) -> list[str]:
        return list(_SEEDS[self.family])

    def run(self, test: str) -> list[int]:
        if not isinstance(test, str) or set(test).difference(_ALPHABETS[self.family]):
            raise ValueError(f"Expected a string over {_ALPHABETS[self.family]!r}")
        return (_queue if self.family == "queue" else _inventory)(self.id, test)

    def heldout(self) -> list[str]:
        return _suite(self.family)


def cases() -> list[Case]:
    return [Case(f"{family[0]}{variant}", family)
            for family in ("queue", "inventory") for variant in (1, 2, 3)]
