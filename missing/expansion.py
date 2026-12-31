"""Additional missing-state tasks. Only export descriptions and observed traces to models."""
from collections import OrderedDict, deque
from dataclasses import dataclass
from random import Random


ALPHABET = {"cache": "ABCD", "scheduler": "HL-", "permissions": "gdrx?", "counter": "+-s."}
ENCODE = {
    "cache": {"A": 1, "B": 2, "C": 3, "D": 4},
    "scheduler": {"H": 1, "L": 2, "-": 0},
    "permissions": {"g": 1, "d": 2, "r": 3, "x": 4, "?": 0},
    "counter": {"+": 1, "-": 2, "s": 3, ".": 0},
}

# The initial model is public, shared by all variants of its family. All DSL
# expressions on one step evaluate in the old state, including the output.
_initial_access = "0 if x == 3 or x == 4 else 1 if x == 2 and a == 1 else b"
_initial_read = "n if x == 3 else v"
INITIAL = {
    "cache": dict(init={"q": []}, step={
        "q": "q if contains(q,x) else q + [x]",
        "out": "1 if contains(q,x) else 0"}),
    "scheduler": dict(init={"q": []}, step={
        "q": "q + [x] if x > 0 else tail(q)",
        "out": "0 if x > 0 else head(q)"}),
    "permissions": dict(init={"a": 0, "b": 0}, step={
        "a": "1 if x == 1 else 0 if x == 3 else a",
        "b": _initial_access, "out": _initial_access}),
    "counter": dict(init={"n": 0, "v": 0, "synced": 1}, step={
        "synced": "1 if x == 3 else 0",
        "n": "n + 1 if x == 1 else n - 1 if x == 2 else n",
        "v": _initial_read, "out": _initial_read}),
}
PROPS = {
    "cache": "len(q) <= 4",
    "scheduler": "len(q) >= 0",
    "permissions": "a >= b",
    "counter": "synced == 0 or n == v",
}

_DESCRIPTION = {
    "cache": (
        "Each test starts with an empty cache. A, B, C and D access the "
        "corresponding keys. Return 1 on a hit and 0 on a miss. Initial model: "
        "each access inserts the key if absent and all entries remain cached."
    ),
    "scheduler": (
        "Each test starts with no waiting jobs. H and L enqueue jobs of types "
        "1 and 2, respectively, and return 0. The - operation serves a waiting "
        "job and returns its type, or 0 if empty. Initial model: arrival order."
    ),
    "permissions": (
        "Each test starts with no permissions. g grants owner access, d asks "
        "the owner to delegate, r revokes owner access, x revokes the delegate "
        "and ? inspects access. Each operation reports whether the delegate "
        "has access afterwards (1 yes, 0 no). Initial model: only an owner "
        "with access can delegate. Revoking the owner also clears delegation."
    ),
    "counter": (
        "Each test starts with a leader and a replica both at zero. + and - "
        "change the leader by one up or down (negative values allowed), s "
        "synchronises the replica and . idles. Report the replica value after "
        "each operation. Initial model: only s makes updates visible."
    ),
}

_SEEDS = {
    "cache": ("A", "AA", "ABBA"),
    "scheduler": ("-", "L-", "HL--"),
    "permissions": ("?", "d?", "gd?x"),
    "counter": (".s.", "+s", "-s"),
}


def _cache(variant, text):
    entries = OrderedDict()
    for key in text:
        hit = key in entries
        if not hit and len(entries) == 2:
            entries.popitem(last=variant == "c3")
        entries[key] = None
        if variant != "c1":
            entries.move_to_end(key)
        yield int(hit)


def _scheduler(variant, text):
    waiting = {"H": 0, "L": 0}
    streak = 0
    for op in text:
        if op != "-":
            waiting[op] += 1
            yield 0
        elif not any(waiting.values()):
            yield 0
        else:
            # Consecutive services span idle periods. A failed service counts
            # as neither a successful service nor a change of preference.
            mandatory_low = ((variant == "s2" and streak >= 2)
                             or (variant == "s3" and streak > 0))
            if waiting["L"] and (mandatory_low or not waiting["H"]):
                waiting["L"] -= 1
                streak = 0
                yield 2
            else:
                waiting["H"] -= 1
                streak += 1
                yield 1


def _permissions(variant, text):
    owner = False
    grant = None
    for t, op in enumerate(text):
        if variant == "p3" and grant is not None and t >= grant + 3:
            grant = None
        if op == "g":
            owner = True
        elif op == "d" and owner:
            grant = t
        elif op == "r":
            owner = False
            if variant == "p3":
                grant = None
        elif op == "x":
            grant = None
        yield int(grant is not None and (owner or variant == "p1"))


def _counter(variant, text):
    leader = replica = writes = 0
    pending = deque()
    for t, op in enumerate(text):
        if op in "+-":
            leader += 1 if op == "+" else -1
            writes += 1
            if variant == "d3":
                pending.append((t + 2, leader))
        if (op == "s" or (variant == "d1" and t % 3 == 2)
                or (variant == "d2" and writes == 2)):
            replica = leader
            pending.clear()
            writes = 0
        elif pending and pending[0][0] == t:
            _, replica = pending.popleft()
        yield replica


_RUNNERS = {"cache": _cache, "scheduler": _scheduler,
            "permissions": _permissions, "counter": _counter}
_PREFIX = {"cache": "c", "scheduler": "s", "permissions": "p", "counter": "d"}
_MIXES = {
    "cache": ("ABCD", "AAAABCD", "AABBCC", "ABCCCCDD", "ABBBCCCD"),
    "scheduler": ("HL--", "HHHL---", "HL----", "HLLL---", "HHL--"),
    "permissions": ("gdrx?", "ggdddr?", "gddr???", "ggdrrx?", "ggddrx???"),
    "counter": ("+-s.", "+++--s.", "++---s.", "+-s....", "+-.."),
}


@dataclass(frozen=True)
class Case:
    id: str
    family: str

    def __post_init__(self):
        if self.family not in _PREFIX or self.id not in [_PREFIX[self.family] + n for n in "123"]:
            raise ValueError("Unknown task or variant")

    @property
    def description(self):
        return _DESCRIPTION[self.family]

    @property
    def seed(self):
        return list(_SEEDS[self.family])

    def run(self, test: str) -> list[int]:
        if not isinstance(test, str) or set(test).difference(ALPHABET[self.family]):
            raise ValueError("Invalid input for " + self.family)
        return list(_RUNNERS[self.family](self.id, test))

    def heldout(self) -> list[str]:
        # Condition only on the operation mix. Variant selection and outputs
        # never affect the generation of test strings.
        rng = Random("missing-state-20261223-" + self.family)
        tests = []
        for mix in _MIXES[self.family]:
            obtained = 0
            while obtained < 10:
                test = "".join(rng.choices(mix, k=rng.randint(18, 32)))
                if not set(mix).issubset(test) or test in tests:
                    continue
                tests.append(test)
                obtained += 1
        return tests


def cases() -> list[Case]:
    return [Case(prefix + n, family) for family, prefix in _PREFIX.items() for n in "123"]
