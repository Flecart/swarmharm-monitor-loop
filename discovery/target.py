"""Private queue implementation and evaluation inputs for discovery experiments.

Keep the spec and held-out traces on the evaluator side of the model boundary.
Each call starts a fresh queue. Only the results of pops are observable.
"""

from random import Random


def target(spec: tuple[int, bool, bool], ops: list[int]) -> list[int]:
    """Run a bounded ring buffer. Zero denotes pop or an empty pop result."""
    capacity, evict, lifo = spec
    if type(capacity) is not int or capacity < 1:
        raise ValueError("capacity must be a positive integer")
    if type(evict) is not bool or type(lifo) is not bool:
        raise ValueError("evict and lifo must be booleans")

    slots = [0] * capacity
    head = 0  # oldest resident item, regardless of removal order
    size = 0
    observations = []
    for op in ops:
        if type(op) is not int or op < 0:
            raise ValueError("operations must be nonnegative integers")
        if op == 0:
            if size == 0:
                observations.append(0)
            elif lifo:
                size -= 1
                observations.append(slots[(head + size) % capacity])
            else:
                observations.append(slots[head])
                head = (head + 1) % capacity
                size -= 1
        elif size < capacity:
            slots[(head + size) % capacity] = op
            size += 1
        elif evict:
            # At capacity the replacement occupies the old head, now the tail.
            slots[head] = op
            head = (head + 1) % capacity
        # A full rejecting queue leaves all state unchanged.
    return observations


def heldout() -> list[list[int]]:
    """Return 100 reproducible, distinct longer traces with different push rates."""
    rng = Random(20261223)
    traces = []
    for push_rate in (0.35, 0.50, 0.65, 0.80):
        kept = 0
        while kept < 25:
            length = rng.randrange(13, 26)
            ids = iter(range(1, length + 1))
            ops = [next(ids) if rng.random() < push_rate else 0 for _ in range(length)]
            if 0 in ops and 1 in ops and ops not in traces:
                traces.append(ops)
                kept += 1
    return traces
